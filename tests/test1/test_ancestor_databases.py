"""
Phase 06.18 plan 06 — the reached default-database boundary of nested ViewSet requests (ANCE-06).

Wave one supports only ``default`` for a nested request's ORM data: its ancestor lookups, the child's own
querysets and objects, and its writes. A nondefault selection is a configuration error *where it is reached* —
an explicit ``.using()`` (which wins over any router), a router answer, an instance hint or a view's alias
override — and nothing strips the selection, forces ``default`` or retries on another database. An explicit
``.using("default")`` is valid. Top-level ViewSets keep their routed behaviour.

Rows collide on purpose: ``default`` and ``shard`` hold the same primary keys with different contents, so a
wrong-copy read or write is visible instead of silently "working". Query captures on both aliases prove that a
refused consumer issued no SQL, and that an earlier actor/ancestor denial never reaches a later invalid route.

The router below is module-local and hint-aware: ``routes.read[Model]`` / ``routes.write[Model]`` map a model to
an alias or to ``callable(hints) -> alias``; unmapped models (auth, sessions, content types) get no answer, which
is Django's default routing.

Fixtures build fresh, uniquely named ViewSets behind a temporary ROOT_URLCONF and restore registry, URL and
ContentType caches afterwards (``isolated_routes``; the project URLconf is imported first).
"""

from __future__ import annotations

from contextlib import contextmanager
from types import SimpleNamespace

import django_filters
import pytest
from django import forms
from django.contrib.auth.models import User
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ImproperlyConfigured
from django.db import connections, router
from django.test import override_settings
from django.test.utils import CaptureQueriesContext
from django.views.generic.detail import SingleObjectMixin
from django.views.generic.list import MultipleObjectMixin

from crud_views.lib.viewset import AncestorPermissions, AncestorPolicy, ParentViewSet, ViewSet
from crud_views_workflow.lib.forms import WorkflowForm
from tests.test1.app.models import Book, BookNote, FolderTask, Genre, Publisher, TaskFolder
from tests.test1.test_ancestor_authorization import _client, _url, _user, isolated_routes
from tests.test1.test_ancestor_resolution import _register_project_viewsets

pytestmark = pytest.mark.django_db(transaction=True, databases=["default", "shard"])
ALIASES = ("default", "shard")
REFUSED = r"nested ViewSets support only the 'default' database"
WRITE = AncestorPermissions(nearest="change", higher="view")


# ── routing, rows and captures ──────────────────────────────────────────────


@pytest.fixture(autouse=True)
def _no_admin_email_report(monkeypatch):
    """Keep Django's error *report* out of the SQL captures.

    A refusal is an ``ImproperlyConfigured`` 500, which ``django.request`` logs. Django 4.2's ``AdminEmailHandler``
    renders an ``ExceptionReporter`` even without ``ADMINS`` (5.x returns early), and the report's frame-local
    ``repr()`` evaluates the refused querysets after the refusal. The "no shard SQL" assertions are about the
    package's own work, so the handler is a no-op here, as it already is on Django 5.x without ``ADMINS``.
    """
    from django.utils.log import AdminEmailHandler

    monkeypatch.setattr(AdminEmailHandler, "emit", lambda self, record: None)


@pytest.fixture
def routes(monkeypatch):
    """Module-local hint-aware router; every consulted (operation, model) is recorded in ``calls``."""
    table = SimpleNamespace(read={}, write={}, calls=[])

    def pick(mapping, operation, model, hints):
        table.calls.append((operation, model))
        choice = mapping.get(model)
        return choice(hints) if callable(choice) else choice

    class Router:
        def db_for_read(self, model, **hints):
            return pick(table.read, "read", model, hints)

        def db_for_write(self, model, **hints):
            return pick(table.write, "write", model, hints)

    monkeypatch.setattr(router, "routers", [Router()])
    ContentType.objects.clear_cache()
    yield table
    ContentType.objects.clear_cache()


def _hinted(alias):
    """A write route that answers ``alias`` only when Django passes an instance hint."""
    return lambda hints: alias if hints.get("instance") is not None else None


def _rows(using):
    """Colliding identities: the same primary keys on both aliases, contents naming their database."""
    publisher = Publisher.objects.using(using).create(pk=41, name=f"{using} publisher")
    book = Book.objects.using(using).create(pk=71, publisher_id=publisher.pk, title=f"{using} child")
    note = BookNote.objects.using(using).create(pk=91, book_id=book.pk, note=f"{using} note")
    folder = TaskFolder.objects.using(using).create(pk=61, name=f"{using} folder")
    first = FolderTask.objects.using(using).create(pk=81, folder_id=folder.pk, name=f"{using} first", order=0)
    second = FolderTask.objects.using(using).create(pk=82, folder_id=folder.pk, name=f"{using} second", order=1)
    return SimpleNamespace(publisher=publisher, book=book, note=note, folder=folder, first=first, second=second)


@pytest.fixture
def worlds():
    return {alias: _rows(alias) for alias in ALIASES}


@contextmanager
def captured():
    with CaptureQueriesContext(connections["default"]) as default, CaptureQueriesContext(connections["shard"]) as shard:
        yield SimpleNamespace(default=default, shard=shard)


def _sql(capture, table=None) -> list[str]:
    return [q["sql"] for q in capture.captured_queries if table is None or f'"{table}"' in q["sql"]]


def _superclient(name="ad_super"):
    return _client(User.objects.create_superuser(username=name, password="pw"))


# ── dynamic ViewSets ─────────────────────────────────────────────────────────


class BookFilter(django_filters.FilterSet):
    class Meta:
        model = Book
        fields = ["title"]


class EmptyForm(forms.Form):
    """A custom form without fields: always valid."""


class FolderTaskWorkflowForm(WorkflowForm):
    class Meta(WorkflowForm.Meta):
        model = FolderTask


def _touch(self, context):
    self.object.title = "touched"
    self.object.save()
    return True


def _rename(self, context):
    self.object.title = "renamed"
    self.object.save()


def _bulk(self, context):
    Book.objects.create(title="bulk", publisher=self.cv_get_parent_object())


class DefaultUsingViewSet(ViewSet):
    """An ancestor ViewSet whose queryset carries an explicit ``.using("default")`` selection."""

    def get_queryset(self, view):
        return super().get_queryset(view).using("default")


class ShardUsingViewSet(ViewSet):
    """An ancestor ViewSet whose queryset carries an explicit ``.using("shard")`` selection."""

    def get_queryset(self, view):
        return super().get_queryset(view).using("shard")


def _using_queryset(alias):
    def get_queryset(self):
        return self.cv_viewset.get_queryset(view=self).using(alias)

    return get_queryset


def _selection_attrs(style, alias):
    """A child view whose own queryset selects ``alias``: an override, or Django's ``queryset`` attribute path."""
    if style == "override":
        return {"get_queryset": _using_queryset(alias)}
    return {"queryset": Book.objects.using(alias), "get_queryset": SingleObjectMixin.get_queryset}


SELECTION_STYLES = ["override", "queryset-attribute"]


@pytest.fixture
def dbv():
    from crud_views.lib.crispy import CrispyViewMixin
    from crud_views.lib.views import (
        CreateView,
        CreateViewParentMixin,
        DeleteView,
        DetailView,
        ListView,
        ListViewTableFilterMixin,
        UpdateView,
    )
    from crud_views.lib.views.action import ActionView
    from crud_views.lib.views.action_ordered import OrderedDownView, OrderedUpView
    from crud_views.lib.views.form import CustomFormNoObjectView, CustomFormView
    from crud_views_workflow.lib.views import WorkflowView

    def view(base, vs, **attrs):
        return type(base.__name__, (base,), {"cv_viewset": vs, "cv_context_actions": [], **attrs})

    def lst(vs, **attrs):
        return view(ListView, vs, cv_list_actions=[], **attrs)

    def workflow(vs):
        attrs = {"cv_viewset": vs, "cv_context_actions": [], "form_class": FolderTaskWorkflowForm}
        return type("Workflow", (CrispyViewMixin, WorkflowView), attrs)

    def create(vs, fields, **attrs):
        return type(
            "Create",
            (CreateViewParentMixin, CreateView),
            {"cv_viewset": vs, "cv_context_actions": [], "fields": fields, **attrs},
        )

    def build(sfx):
        ns = SimpleNamespace()
        edge = {"attribute": "publisher"}

        # top-level Publisher (also the routed top-level control) -> Book -> BookNote
        ns.pub = ViewSet(model=Publisher, name=f"adpub{sfx}")
        ns.PubList, ns.PubDetail = lst(ns.pub), view(DetailView, ns.pub)
        ns.PubDelete = view(DeleteView, ns.pub, cv_show_related_objects=True)
        ns.book = ViewSet(model=Book, name=f"adbook{sfx}", parent=ParentViewSet(name=ns.pub.name, **edge))
        ns.BookList, ns.BookDetail = lst(ns.book), view(DetailView, ns.book)
        # a filtered list: django-filter hands its collection to get_context_data as ``object_list``
        ns.fbook = ViewSet(model=Book, name=f"adfbook{sfx}", parent=ParentViewSet(name=ns.pub.name, **edge))
        ns.FBookList = type(
            "FilterList",
            (ListViewTableFilterMixin, ListView),
            {"cv_viewset": ns.fbook, "cv_list_actions": [], "cv_context_actions": [], "filterset_class": BookFilter},
        )
        ns.BookUpdate = view(UpdateView, ns.book, fields=["title"])
        ns.BookDelete = view(DeleteView, ns.book, cv_show_related_objects=True)
        ns.note = ViewSet(
            model=BookNote, name=f"adnote{sfx}", parent=ParentViewSet(name=ns.book.name, attribute="book")
        )
        ns.NoteList, ns.NoteDetail = lst(ns.note), view(DetailView, ns.note)

        # child views whose own querysets select an alias explicitly
        ns.sel = {}
        for style in SELECTION_STYLES:
            for alias in ALIASES:
                vs = ViewSet(
                    model=Book,
                    name=f"ad{style.replace('-', '')}{alias}{sfx}",
                    parent=ParentViewSet(name=ns.pub.name, **edge),
                )
                attrs = _selection_attrs(style, alias)
                list_attrs = (
                    attrs if style == "override" else {**attrs, "get_queryset": MultipleObjectMixin.get_queryset}
                )
                ns.sel[style, alias] = SimpleNamespace(
                    vs=vs, Detail=view(DetailView, vs, **attrs), List=lst(vs, **list_attrs)
                )

        # ancestors whose ViewSet queryset selects an alias explicitly; provider none (all-none ancestry)
        ns.dpub = DefaultUsingViewSet(model=Publisher, name=f"addpub{sfx}")
        ns.dbook = ViewSet(model=Book, name=f"addbook{sfx}", parent=ParentViewSet(name=ns.dpub.name, **edge))
        ns.DBookDetail = view(DetailView, ns.dbook, get_queryset=_using_queryset("default"))
        ns.spub = ShardUsingViewSet(model=Publisher, name=f"adspub{sfx}")
        ns.sbook = ViewSet(model=Book, name=f"adsbook{sfx}", parent=ParentViewSet(name=ns.spub.name, **edge))
        ns.SBookDetail = view(DetailView, ns.sbook)
        ns.npub = ViewSet(model=Publisher, name=f"adnpub{sfx}", ancestor_policy=AncestorPolicy(provider="none"))
        ns.nbook = ViewSet(model=Book, name=f"adnbook{sfx}", parent=ParentViewSet(name=ns.npub.name, **edge))
        ns.NBookDetail, ns.NBookList = view(DetailView, ns.nbook), lst(ns.nbook)

        # delete views with an alias override (custom delete database)
        ns.adel = {}
        for alias in ALIASES:
            vs = ViewSet(model=Book, name=f"addel{alias}{sfx}", parent=ParentViewSet(name=ns.pub.name, **edge))
            view(ListView, vs, cv_list_actions=[])
            ns.adel[alias] = SimpleNamespace(
                vs=vs,
                Delete=view(DeleteView, vs, cv_show_related_objects=True, cv_get_db_alias=lambda self, a=alias: a),
            )

        # ── writes (Task 2) ──
        ns.PubCreate, ns.PubUpdate = (
            view(CreateView, ns.pub, fields=["name"]),
            view(UpdateView, ns.pub, fields=["name"]),
        )
        ns.BookCreate = create(ns.book, ["title"])
        m2m = ParentViewSet(name=ns.pub.name, attribute="publishers", many_to_many_through_attribute="genres")
        ns.genre = ViewSet(model=Genre, name=f"adgenre{sfx}", parent=m2m)
        ns.GenreList, ns.GenreCreate = lst(ns.genre), create(ns.genre, ["name"])
        # custom forms are outside the built-in families: exact actions entries
        ns.cbook = ViewSet(
            model=Book,
            name=f"adcbook{sfx}",
            parent=ParentViewSet(name=ns.pub.name, **edge),
            ancestor_policy=AncestorPolicy(actions={"rename": WRITE, "bulk": WRITE}),
        )
        ns.CBookList = lst(ns.cbook)
        ns.Rename = view(
            CustomFormView, ns.cbook, cv_key="rename", cv_path="rename", form_class=EmptyForm, cv_form_valid=_rename
        )
        ns.Bulk = view(
            CustomFormNoObjectView, ns.cbook, cv_key="bulk", cv_path="bulk", form_class=EmptyForm, cv_form_valid=_bulk
        )
        # create/update views with a custom transaction alias
        ns.aform = {}
        for alias in ALIASES:
            vs = ViewSet(model=Book, name=f"adform{alias}{sfx}", parent=ParentViewSet(name=ns.pub.name, **edge))
            lst(vs)
            pinned = {"cv_get_db_alias": lambda self, a=alias: a}
            ns.aform[alias] = SimpleNamespace(
                vs=vs, Create=create(vs, ["title"], **pinned), Update=view(UpdateView, vs, fields=["title"], **pinned)
            )

        # ── action, ordered and workflow writes (Task 3) ──
        ns.abook = ViewSet(
            model=Book,
            name=f"adabook{sfx}",
            parent=ParentViewSet(name=ns.pub.name, **edge),
            ancestor_policy=AncestorPolicy(actions={"touch": WRITE}),
        )
        ns.ABookList = lst(ns.abook)
        ns.Touch = view(ActionView, ns.abook, cv_key="touch", cv_path="touch", action=_touch)
        ns.folder = ViewSet(model=TaskFolder, name=f"adfolder{sfx}")
        ns.task = ViewSet(
            model=FolderTask,
            name=f"adtask{sfx}",
            parent=ParentViewSet(name=ns.folder.name, attribute="folder"),
            ancestor_policy=AncestorPolicy(actions={"workflow": WRITE}),
        )
        ns.TaskList, ns.Up, ns.Down = lst(ns.task), view(OrderedUpView, ns.task), view(OrderedDownView, ns.task)
        ns.Workflow = workflow(ns.task)
        # top-level controls of the same families
        ns.tbook = ViewSet(model=Book, name=f"adtbook{sfx}")
        ns.TBookList = lst(ns.tbook)
        ns.TTouch = view(ActionView, ns.tbook, cv_key="touch", cv_path="touch", action=_touch)
        ns.ttask = ViewSet(model=FolderTask, name=f"adttask{sfx}")
        ns.TTaskList, ns.TUp, ns.TDown = lst(ns.ttask), view(OrderedUpView, ns.ttask), view(OrderedDownView, ns.ttask)
        ns.TWorkflow = workflow(ns.ttask)

        routed = [
            ns.pub,
            ns.book,
            ns.fbook,
            ns.genre,
            ns.cbook,
            ns.abook,
            ns.folder,
            ns.task,
            ns.tbook,
            ns.ttask,
            *(entry.vs for entry in ns.aform.values()),
            ns.note,
            *(entry.vs for entry in ns.sel.values()),
            ns.dpub,
            ns.dbook,
            ns.spub,
            ns.sbook,
            ns.npub,
            ns.nbook,
            *(entry.vs for entry in ns.adel.values()),
        ]
        return ns, routed

    _register_project_viewsets()
    with isolated_routes(build) as ns:
        yield ns


def _book_kwargs(ns_vs, parent_vs, world, *, pk=True):
    kwargs = {f"{parent_vs.name}_pk": world.publisher.pk}
    if pk:
        kwargs["pk"] = world.book.pk
    return kwargs


# ── Task 1: reached ancestor and child querysets ────────────────────────────


def test_nested_reads_on_default_succeed(dbv, worlds, routes):
    client = _superclient()
    world = worlds["default"]
    with captured() as sql:
        detail = client.get(_url(dbv.book, "detail", **_book_kwargs(dbv.book, dbv.pub, world)))
        listing = client.get(_url(dbv.book, "list", **_book_kwargs(dbv.book, dbv.pub, world, pk=False)))
    assert detail.status_code == 200
    assert detail.context["object"].title == "default child"
    assert listing.status_code == 200
    assert [b.title for b in listing.context["object_list"]] == ["default child"]
    assert _sql(sql.shard) == []


def test_missing_rows_keep_their_404_on_default(dbv, worlds, routes):
    client = _superclient()
    missing_book = {f"{dbv.pub.name}_pk": 41, "pk": 999}
    missing_publisher = {f"{dbv.pub.name}_pk": 999, "pk": 71}
    with captured() as sql:
        assert client.get(_url(dbv.book, "detail", **missing_book)).status_code == 404
        assert client.get(_url(dbv.book, "detail", **missing_publisher)).status_code == 404
    assert _sql(sql.shard) == []


def test_missing_ancestor_is_404_before_a_later_invalid_child_route(dbv, worlds, routes):
    """The ancestor lookup on default fails first: the child's shard route is never reached."""
    routes.read[Book] = "shard"
    client = _superclient()
    with captured() as sql:
        response = client.get(_url(dbv.book, "detail", **{f"{dbv.pub.name}_pk": 999, "pk": 71}))
    assert response.status_code == 404
    assert ("read", Book) not in routes.calls
    assert _sql(sql.shard) == []


def test_explicit_default_wins_over_a_shard_router(dbv, worlds, routes):
    """An explicit ``.using("default")`` on the ancestor and child querysets beats a router answering shard."""
    routes.read[Publisher] = routes.read[Book] = "shard"
    client = _superclient()
    kwargs = {f"{dbv.dpub.name}_pk": 41, "pk": 71}
    with captured() as sql:
        response = client.get(_url(dbv.dbook, "detail", **kwargs))
    assert response.status_code == 200
    obj = response.context["object"]
    assert (obj.title, obj._state.db) == ("default child", "default")
    assert _sql(sql.shard) == []


@pytest.mark.parametrize("kind", ["detail", "list"])
def test_router_selected_shard_ancestor_is_refused_before_it_is_read(dbv, worlds, routes, kind):
    routes.read[Publisher] = "shard"
    client = _superclient()
    with captured() as sql:
        url = _url(dbv.book, kind, **_book_kwargs(dbv.book, dbv.pub, worlds["default"], pk=kind == "detail"))
        with pytest.raises(ImproperlyConfigured, match=REFUSED) as caught:
            client.get(url)
    assert dbv.book.name in str(caught.value)
    assert f"ancestor ViewSet {dbv.pub.name!r}" in str(caught.value)
    assert "'shard'" in str(caught.value)
    assert _sql(sql.shard) == []
    assert _sql(sql.default, "app_publisher") == []
    assert _sql(sql.default, "app_book") == []


def test_filtered_list_collection_is_checked_where_it_is_consumed(dbv, worlds, routes):
    """django-filter passes its collection to get_context_data directly; that collection is still checked."""
    client = _superclient()
    kwargs = {f"{dbv.pub.name}_pk": 41}
    response = client.get(_url(dbv.fbook, "list", **kwargs))
    assert response.status_code == 200
    assert [b.title for b in response.context["object_list"]] == ["default child"]
    routes.read[Book] = "shard"
    with captured() as sql, pytest.raises(ImproperlyConfigured, match=REFUSED):
        client.get(_url(dbv.fbook, "list", **kwargs))
    assert _sql(sql.shard) == []
    assert _sql(sql.default, "app_book") == []


def test_explicit_shard_ancestor_queryset_is_refused(dbv, worlds, routes):
    client = _superclient()
    with captured() as sql, pytest.raises(ImproperlyConfigured, match=REFUSED):
        client.get(_url(dbv.sbook, "detail", **{f"{dbv.spub.name}_pk": 41, "pk": 71}))
    assert _sql(sql.shard) == []
    assert _sql(sql.default, "app_book") == []


@pytest.mark.parametrize("kind", ["detail", "list", "update", "delete"])
def test_router_selected_shard_child_is_refused(dbv, worlds, routes, kind):
    """The ancestor resolves on default; the child's routed read is refused before any Book SQL."""
    routes.read[Book] = "shard"
    client = _superclient()
    with captured() as sql:
        url = _url(dbv.book, kind, **_book_kwargs(dbv.book, dbv.pub, worlds["default"], pk=kind != "list"))
        with pytest.raises(ImproperlyConfigured, match=REFUSED) as caught:
            client.get(url)
    assert "Book queryset" in str(caught.value)
    assert _sql(sql.shard) == []
    assert _sql(sql.default, "app_book") == []
    assert len(_sql(sql.default, "app_publisher")) == 1  # the ancestor itself was read once, on default


@pytest.mark.parametrize("style", SELECTION_STYLES)
@pytest.mark.parametrize("kind", ["Detail", "List"])
def test_explicit_child_selections(dbv, worlds, routes, style, kind):
    """A child view's own ``.using("shard")`` cannot bypass the guard; its ``.using("default")`` works even when
    the router answers shard."""
    routes.read[Book] = "shard"
    client = _superclient()
    shard, default = dbv.sel[style, "shard"], dbv.sel[style, "default"]
    key = kind.lower()
    with captured() as sql:
        url = _url(shard.vs, key, **_book_kwargs(shard.vs, dbv.pub, worlds["default"], pk=kind == "Detail"))
        with pytest.raises(ImproperlyConfigured, match=REFUSED):
            client.get(url)
    assert _sql(sql.shard) == []
    with captured() as sql:
        response = client.get(
            _url(default.vs, key, **_book_kwargs(default.vs, dbv.pub, worlds["default"], pk=kind == "Detail"))
        )
    assert response.status_code == 200
    rows = [response.context["object"]] if kind == "Detail" else list(response.context["object_list"])
    assert [(row.title, row._state.db) for row in rows] == [("default child", "default")]
    assert _sql(sql.shard) == []


def test_colliding_rows_expose_a_wrong_copy_without_the_boundary(dbv, worlds, routes, monkeypatch):
    """Mutation check: with the boundary disabled the same request serves the shard copy of the same PKs, so
    the refusal above is what keeps the wrong row out."""
    routes.read[Book] = "shard"
    monkeypatch.setattr("crud_views.lib.ancestor_db._require_default_alias", lambda alias, **kw: None)
    response = _superclient().get(_url(dbv.book, "detail", **_book_kwargs(dbv.book, dbv.pub, worlds["default"])))
    assert response.status_code == 200
    assert (response.context["object"].title, response.context["object"]._state.db) == ("shard child", "shard")


def test_all_none_ancestry_still_validates_data_aliases(dbv, worlds, routes):
    routes.read[Book] = "shard"
    client = _client(None)  # all-none: a plain endpoint admits everybody, the data path is still checked
    for kind in ("detail", "list"):
        kwargs = {f"{dbv.npub.name}_pk": 41, **({"pk": 71} if kind == "detail" else {})}
        with captured() as sql, pytest.raises(ImproperlyConfigured, match=REFUSED):
            client.get(_url(dbv.nbook, kind, **kwargs))
        assert _sql(sql.shard) == []


@pytest.mark.parametrize("actor", ["anonymous", "inactive"])
def test_prior_actor_denial_hides_a_later_invalid_route(dbv, worlds, routes, actor):
    routes.read[Publisher] = routes.read[Book] = "shard"
    allow_inactive = "django.contrib.auth.backends.AllowAllUsersModelBackend"
    client = _client(None)
    with override_settings(AUTHENTICATION_BACKENDS=[allow_inactive]), captured() as sql:
        if actor == "inactive":
            user = _user("ad_inactive", superuser=True)
            user.is_active = False
            user.save()
            client.force_login(user, backend=allow_inactive)
        response = client.get(_url(dbv.book, "detail", **_book_kwargs(dbv.book, dbv.pub, worlds["default"])))
    assert response.status_code == (302 if actor == "anonymous" else 403)
    assert ("read", Publisher) not in routes.calls
    assert ("read", Book) not in routes.calls
    assert _sql(sql.shard) == []


def test_outer_denial_hides_a_deeper_invalid_route(dbv, worlds, routes):
    """Publisher -> Book -> BookNote with Book reads routed to shard: a denied Publisher gate stops before the
    Book queryset is built; once the Publisher gate passes, the Book lookup is refused."""
    routes.read[Book] = "shard"
    kwargs = {f"{dbv.pub.name}_pk": 41, f"{dbv.book.name}_pk": 71, "pk": 91}
    denied = _client(_user("ad_denied", (Book, "view"), (BookNote, "view")))
    with captured() as sql:
        assert denied.get(_url(dbv.note, "detail", **kwargs)).status_code == 403
    assert ("read", Book) not in routes.calls
    assert _sql(sql.shard) == []
    reader = _client(_user("ad_reader", (Publisher, "view"), (Book, "view"), (BookNote, "view")))
    with captured() as sql, pytest.raises(ImproperlyConfigured, match=f"ancestor ViewSet {dbv.book.name!r}"):
        reader.get(_url(dbv.note, "detail", **kwargs))
    assert _sql(sql.shard) == []


def test_top_level_routed_reads_are_unchanged(dbv, worlds, routes):
    routes.read[Publisher] = "shard"
    client = _superclient()
    detail = client.get(_url(dbv.pub, "detail", pk=41))
    listing = client.get(_url(dbv.pub, "list"))
    assert detail.status_code == 200
    assert detail.context["object"].name == "shard publisher"
    assert [p.name for p in listing.context["object_list"]] == ["shard publisher"]


# ── Task 1: delete preview alias ─────────────────────────────────────────────


@pytest.fixture
def collector(monkeypatch):
    """Poison every preview-collection step of DeleteView."""
    from crud_views.lib.views import delete as delete_module

    def poison(*args, **kwargs):
        raise AssertionError("delete preview collection reached")

    monkeypatch.setattr(delete_module, "inspect_deletion", poison)
    monkeypatch.setattr(delete_module, "merge_delete_preview", poison)
    return poison


def test_nested_delete_preview_refuses_a_shard_delete_alias_before_collection(dbv, worlds, routes, collector):
    """A default-loaded target whose instance-aware delete alias selects shard (colliding related rows exist on
    both aliases) is refused before protection hooks, preview contributions or related-object queries."""
    routes.write[Book] = _hinted("shard")
    for hook in ("cv_check_delete_protection", "cv_get_delete_preview", "cv_filter_related_objects"):
        setattr(dbv.BookDelete, hook, collector)
    client = _superclient()
    with captured() as sql:
        url = _url(dbv.book, "delete", **_book_kwargs(dbv.book, dbv.pub, worlds["default"]))
        with pytest.raises(ImproperlyConfigured, match=REFUSED) as caught:
            client.get(url)
    assert "delete" in str(caught.value)
    assert "'shard'" in str(caught.value)
    assert _sql(sql.shard) == []
    assert _sql(sql.default, "app_booknote") == []
    assert ("write", Book) in routes.calls  # the existing instance-aware selector was consulted, not replaced


def test_nested_delete_preview_custom_alias(dbv, worlds, routes):
    """A delete alias override is validated as selected: shard refused, explicit default previews default rows
    even when the router answers shard."""
    routes.write[Book] = _hinted("shard")
    client = _superclient()
    shard, default = dbv.adel["shard"], dbv.adel["default"]
    with captured() as sql:
        url = _url(shard.vs, "delete", **_book_kwargs(shard.vs, dbv.pub, worlds["default"]))
        with pytest.raises(ImproperlyConfigured, match=REFUSED):
            client.get(url)
    assert _sql(sql.shard) == []
    with captured() as sql:
        response = client.get(_url(default.vs, "delete", **_book_kwargs(default.vs, dbv.pub, worlds["default"])))
    assert response.status_code == 200
    assert response.context["related_summary"]
    assert _sql(sql.shard) == []


def test_pinned_delete_alias_is_refused_when_consumed(dbv, worlds, routes, collector, rf):
    """The refusal applies to a cached (pinned) alias too, not only to a newly selected one."""
    view = dbv.BookDelete()
    request = rf.get("/")
    request.user = User.objects.create_superuser(username="ad_pinned", password="pw")
    view.setup(request, **_book_kwargs(dbv.book, dbv.pub, worlds["default"]))
    view.object = Book.objects.get(pk=71)
    view._cv_delete_db_alias = "shard"
    with captured() as sql, pytest.raises(ImproperlyConfigured, match=REFUSED):
        view._cv_inspect_deletion()
    assert _sql(sql.shard) == []
    assert _sql(sql.default) == []


def test_delete_preview_after_an_ancestor_denial_selects_no_alias(dbv, worlds, routes, collector, monkeypatch):
    routes.write[Book] = _hinted("shard")
    monkeypatch.setattr(dbv.BookDelete, "cv_get_db_alias", lambda self: pytest.fail("delete alias selected"))
    client = _client(_user("ad_viewer", (Publisher, "view"), (Book, "delete")))  # write needs Publisher change
    response = client.get(_url(dbv.book, "delete", **_book_kwargs(dbv.book, dbv.pub, worlds["default"])))
    assert response.status_code == 403


def test_top_level_shard_delete_preview_is_unchanged(dbv, worlds, routes):
    routes.read[Publisher] = routes.write[Publisher] = "shard"
    routes.read[Book] = routes.write[Book] = "shard"
    response = _superclient().get(_url(dbv.pub, "delete", pk=41))
    assert response.status_code == 200
    assert response.context["object"].name == "shard publisher"
    assert response.context["related_summary"]


# ── Task 2: form and delete write routes and attachments ────────────────────

WRITE_SQL = ("INSERT", "UPDATE", "DELETE")
HOOKS = ("cv_post_hook", "cv_form_valid", "cv_form_valid_hook", "cv_on_commit")


@pytest.fixture
def effects(monkeypatch):
    """Write-side events of the test data on any alias: saves/deletes, M2M changes and scheduled commit callbacks."""
    from django.db import transaction
    from django.db.models.signals import m2m_changed, pre_delete, pre_save

    recorded = []

    def receiver(name):
        def record(sender, **kwargs):
            if sender._meta.app_label in ("app", "cvw"):  # test data + workflow history; not logins/sessions
                recorded.append((name, sender, kwargs.get("using")))

        return record

    connected = [(signal, receiver(name)) for signal, name in ((pre_save, "save"), (pre_delete, "delete"))]
    connected.append((m2m_changed, receiver("m2m")))
    for signal, handler in connected:
        signal.connect(handler, weak=False)
    original = transaction.on_commit

    def on_commit(func, using=None, robust=False):
        recorded.append(("on_commit", None, using))
        return original(func, using=using, robust=robust)

    monkeypatch.setattr(transaction, "on_commit", on_commit)
    yield recorded
    for signal, handler in connected:
        signal.disconnect(handler)


def _poison(monkeypatch, cls, *names):
    for name in names:
        monkeypatch.setattr(cls, name, lambda self, *a, _n=name, **kw: pytest.fail(f"{_n} reached"))


def _write_sql(sql) -> list[str]:
    """Data writes on either alias (test-data tables only; logins and sessions are not under test here)."""
    statements = [q for capture in (sql.default, sql.shard) for q in _sql(capture)]
    return [q for q in statements if q.lstrip().upper().startswith(WRITE_SQL) and ('"app_' in q or '"cvw_' in q)]


ATOMIC = pytest.mark.parametrize("atomic", [True, False], ids=["atomic", "autocommit"])

# (view attribute, URL key, ViewSet attribute, kwargs builder, POST data)
FORM_WRITES = {
    "create": ("BookCreate", "create", "book", lambda ns: {f"{ns.pub.name}_pk": 41}, {"title": "new"}),
    "update": ("BookUpdate", "update", "book", lambda ns: {f"{ns.pub.name}_pk": 41, "pk": 71}, {"title": "changed"}),
    "delete": ("BookDelete", "delete", "book", lambda ns: {f"{ns.pub.name}_pk": 41, "pk": 71}, {}),
    "m2m-create": ("GenreCreate", "create", "genre", lambda ns: {f"{ns.pub.name}_pk": 41}, {"name": "Essays"}),
    "custom-object": ("Rename", "rename", "cbook", lambda ns: {f"{ns.pub.name}_pk": 41, "pk": 71}, {}),
    "custom-no-object": ("Bulk", "bulk", "cbook", lambda ns: {f"{ns.pub.name}_pk": 41}, {}),
}


def _post(ns, client, kind):
    _attr, key, vs_attr, kwargs, data = FORM_WRITES[kind]
    return client.post(_url(getattr(ns, vs_attr), key, **kwargs(ns)), data)


def _default_state():
    return (
        sorted(Book.objects.using("default").values_list("pk", "title")),
        sorted(Genre.objects.using("default").values_list("name", flat=True)),
    )


def _shard_state():
    return (
        sorted(Book.objects.using("shard").values_list("pk", "title")),
        sorted(Genre.objects.using("shard").values_list("name", flat=True)),
    )


@ATOMIC
@pytest.mark.parametrize("kind", list(FORM_WRITES))
def test_nested_form_writes_on_default_succeed_and_commit_once(dbv, worlds, routes, effects, monkeypatch, kind, atomic):
    view_class = getattr(dbv, FORM_WRITES[kind][0])
    monkeypatch.setattr(view_class, "cv_atomic", atomic)
    committed = []
    monkeypatch.setattr(view_class, "cv_on_commit", lambda self, context: committed.append(type(self)))
    shard_before = _shard_state()
    with captured() as sql:
        response = _post(dbv, _superclient(), kind)
    assert response.status_code == 302
    assert committed == [view_class]
    assert [using for name, _, using in effects if name == "on_commit"] == ["default"]
    assert {using for name, _, using in effects if name != "on_commit"} <= {"default"}
    assert _sql(sql.shard) == []
    assert _shard_state() == shard_before
    books, _genres = _default_state()
    expected = {
        "create": lambda: Book.objects.using("default").get(title="new").publisher_id == 41,
        "update": lambda: (71, "changed") in books,
        "delete": lambda: 71 not in [pk for pk, _ in books],
        "m2m-create": lambda: Genre.objects.get(name="Essays").publishers.get().pk == 41,
        "custom-object": lambda: (71, "renamed") in books,
        "custom-no-object": lambda: "bulk" in [title for _, title in books],
    }
    assert expected[kind]()


def _refused(dbv, kind, monkeypatch, effects, client=None):
    view_class = getattr(dbv, FORM_WRITES[kind][0])
    _poison(monkeypatch, view_class, *HOOKS)
    before = (_default_state(), _shard_state())
    client = client or _superclient()
    with captured() as sql, pytest.raises(ImproperlyConfigured, match=REFUSED) as caught:
        _post(dbv, client, kind)
    assert effects == []
    assert _write_sql(sql) == []
    assert (_default_state(), _shard_state()) == before
    return caught.value


@ATOMIC
@pytest.mark.parametrize("kind", list(FORM_WRITES))
def test_router_only_shard_write_is_refused_before_hooks(dbv, worlds, routes, effects, monkeypatch, kind, atomic):
    """Reads stay on default; the router sends every Book/Genre write (with or without hints) to shard."""
    monkeypatch.setattr(getattr(dbv, FORM_WRITES[kind][0]), "cv_atomic", atomic)
    routes.write[Book] = routes.write[Genre] = "shard"
    _refused(dbv, kind, monkeypatch, effects)


@ATOMIC
@pytest.mark.parametrize("kind", [kind for kind in FORM_WRITES if kind != "custom-no-object"])
def test_instance_hinted_shard_write_is_refused_before_hooks(dbv, worlds, routes, effects, monkeypatch, kind, atomic):
    """Only an instance hint selects shard: the colliding default row is not written on either alias. (The
    no-object custom form writes no instance of its own: the router-only case covers it.)"""
    monkeypatch.setattr(getattr(dbv, FORM_WRITES[kind][0]), "cv_atomic", atomic)
    routes.write[Book] = routes.write[Genre] = _hinted("shard")
    _refused(dbv, kind, monkeypatch, effects)


@ATOMIC
@pytest.mark.parametrize("kind", ["create", "m2m-create"])
def test_parent_attachment_route_is_refused_before_save(dbv, worlds, routes, effects, monkeypatch, kind, atomic):
    """Only the attachment selects shard: the FK assignment (hinted by the parent) or the M2M through write."""
    monkeypatch.setattr(getattr(dbv, FORM_WRITES[kind][0]), "cv_atomic", atomic)
    if kind == "create":
        routes.write[Book] = lambda hints: "shard" if isinstance(hints.get("instance"), Publisher) else None
    else:
        routes.write[Genre.publishers.through] = _hinted("shard")
    message = str(_refused(dbv, kind, monkeypatch, effects))
    assert ("Book" if kind == "create" else "Genre_publishers") in message


@ATOMIC
@pytest.mark.parametrize("kind", ["Create", "Update"])
def test_custom_transaction_alias_is_validated_not_replaced(dbv, worlds, routes, effects, monkeypatch, kind, atomic):
    shard, default = dbv.aform["shard"], dbv.aform["default"]
    kwargs = {f"{dbv.pub.name}_pk": 41, **({"pk": 71} if kind == "Update" else {})}
    key = kind.lower()
    client = _superclient()
    for cls in (shard, default):
        monkeypatch.setattr(getattr(cls, kind), "cv_atomic", atomic)
    _poison(monkeypatch, getattr(shard, kind), *HOOKS)
    with (
        captured() as sql,
        pytest.raises(ImproperlyConfigured, match="write transaction alias selected database 'shard'"),
    ):
        client.post(_url(shard.vs, key, **kwargs), {"title": "via shard"})
    assert effects == []
    assert _write_sql(sql) == []
    response = client.post(_url(default.vs, key, **kwargs), {"title": "via default"})
    assert response.status_code == 302
    assert Book.objects.using("default").filter(title="via default").exists()
    assert not Book.objects.using("shard").filter(title__startswith="via").exists()


def test_direct_write_wrapper_callers_are_guarded(dbv, worlds, routes, effects, monkeypatch, rf):
    """A subclass driving ``cv_form_valid_process`` itself still meets the boundary before any write."""
    routes.write[Book] = _hinted("shard")
    _poison(monkeypatch, dbv.BookUpdate, "cv_form_valid", "cv_form_valid_hook", "cv_on_commit")
    view = dbv.BookUpdate()
    request = rf.post("/", {"title": "direct"})
    request.user = User.objects.create_superuser(username="ad_direct", password="pw")
    view.setup(request, **{f"{dbv.pub.name}_pk": 41, "pk": 71})
    view.object = Book.objects.get(pk=71)
    form = view.get_form()
    assert form.is_valid()
    for atomic in (True, False):
        view.cv_atomic = atomic
        with pytest.raises(ImproperlyConfigured, match=REFUSED):
            view.cv_form_valid_process({"form": form})
    assert effects == []


def test_write_after_an_ancestor_denial_selects_no_write_route(dbv, worlds, routes, effects, monkeypatch):
    routes.write[Book] = "shard"
    client = _client(_user("ad_writer", (Publisher, "view"), (Book, "add"), (Book, "change")))
    for kind in ("create", "update", "delete"):
        _poison(monkeypatch, getattr(dbv, FORM_WRITES[kind][0]), *HOOKS)
        assert _post(dbv, client, kind).status_code == 403  # nested writes need Publisher change
    assert ("write", Book) not in routes.calls
    assert effects == []


@ATOMIC
@pytest.mark.parametrize("kind", ["create", "update", "delete"])
def test_top_level_routed_writes_are_unchanged(dbv, worlds, routes, effects, monkeypatch, kind, atomic):
    routes.read[Publisher] = routes.write[Publisher] = "shard"
    routes.read[Book] = routes.write[Book] = "shard"
    view_class = {"create": dbv.PubCreate, "update": dbv.PubUpdate, "delete": dbv.PubDelete}[kind]
    monkeypatch.setattr(view_class, "cv_atomic", atomic)
    url = _url(dbv.pub, kind) if kind == "create" else _url(dbv.pub, kind, pk=41)
    response = _superclient().post(url, {"name": "shard edit"})
    assert response.status_code == 302
    names = sorted(Publisher.objects.using("shard").values_list("name", flat=True))
    assert names == {"create": ["shard edit", "shard publisher"], "update": ["shard edit"], "delete": []}[kind]
    assert list(Publisher.objects.using("default").values_list("name", flat=True)) == ["default publisher"]
    assert [using for name, _, using in effects if name == "on_commit"] == ["shard"]


# ── Task 3: action, ordered and workflow write boundaries ────────────────────

# Every shipped nested write family with its actual POST wrapper, its alias source, its earliest side-effect
# hook (the first hook the boundary must precede) and the atomic settings proven below. Ordered up/down have no
# wrapper of their own: they inherit ActionView's (action_ordered.py is unchanged).
WRITE_INVENTORY = {
    "create": ("CrudViewProcessFormMixin.post / cv_form_valid_process", "cv_get_db_alias", "cv_post_hook"),
    "update": ("CrudViewProcessFormMixin.post / cv_form_valid_process", "cv_get_db_alias", "cv_post_hook"),
    "m2m-create": ("CrudViewProcessFormMixin.post / cv_form_valid_process", "cv_get_db_alias", "cv_post_hook"),
    "custom-object": ("CrudViewProcessFormMixin.post / cv_form_valid_process", "cv_get_db_alias", "cv_post_hook"),
    "custom-no-object": ("CrudViewProcessFormMixin.post / cv_form_valid_process", "cv_get_db_alias", "cv_post_hook"),
    "delete": ("DeleteView.post / cv_form_valid_process", "cv_get_delete_db_alias", "cv_check_delete_protection"),
    "action": ("ActionView.post / cv_action_process", "cv_get_db_alias", "get_context_data"),
    "up": ("ActionView.post / cv_action_process (inherited)", "cv_get_db_alias", "get_context_data"),
    "down": ("ActionView.post / cv_action_process (inherited)", "cv_get_db_alias", "get_context_data"),
    "workflow": ("WorkflowView.post / cv_form_valid_process", "_cv_get_workflow_db_alias", "get_context_data"),
}

# (view attribute, URL key, ViewSet attribute, kwargs builder, POST data, poisoned view hooks)
ACTION_HOOKS = ("get_context_data", "action", "cv_action_success", "cv_action_error", "cv_on_commit")
ACTION_WRITES = {
    "action": ("Touch", "touch", "abook", lambda ns: {f"{ns.pub.name}_pk": 41, "pk": 71}, {}, ACTION_HOOKS),
    "up": ("Up", "up", "task", lambda ns: {f"{ns.folder.name}_pk": 61, "pk": 82}, {}, (*ACTION_HOOKS, "up")),
    "down": ("Down", "down", "task", lambda ns: {f"{ns.folder.name}_pk": 61, "pk": 81}, {}, (*ACTION_HOOKS, "down")),
    "workflow": (
        "Workflow",
        "workflow",
        "task",
        lambda ns: {f"{ns.folder.name}_pk": 61, "pk": 81},
        {"transition": "wf_activate", "comment": ""},
        ("get_context_data", *HOOKS, "on_transition"),
    ),
}


def test_write_inventory_covers_every_shipped_nested_write_family(dbv):
    from crud_views.lib.ancestors import _WRITE, _family_table

    families = {base.__name__ for base, family in _family_table() if family == _WRITE}
    covered = {
        "CreateView": "create",
        "UpdateView": "update",
        "DeleteView": "delete",
        "OrderedUpView": "up",
        "OrderedDownView": "down",
    }
    assert families == set(covered)
    assert set(WRITE_INVENTORY) == set(FORM_WRITES) | set(ACTION_WRITES)
    for kind, (attr, *_rest) in {**FORM_WRITES, **ACTION_WRITES}.items():
        view_class = getattr(dbv, attr)
        wrapper, alias_source, first_hook = WRITE_INVENTORY[kind]
        for method in ("post", "cv_form_valid_process" if "cv_form_valid_process" in wrapper else "cv_action_process"):
            assert callable(getattr(view_class, method))
        assert callable(getattr(view_class, alias_source))
        assert callable(getattr(view_class, first_hook))


def _action_view(dbv, kind):
    return getattr(dbv, ACTION_WRITES[kind][0])


def _action_post(ns, client, kind):
    _attr, key, vs_attr, kwargs, data, _hooks = ACTION_WRITES[kind]
    return client.post(_url(getattr(ns, vs_attr), key, **kwargs(ns)), data)


def _task_state(using):
    return sorted(FolderTask.objects.using(using).values_list("pk", "order", "state"))


def _action_state():
    from crud_views_workflow.models import WorkflowInfo

    return tuple(
        (
            sorted(Book.objects.using(alias).values_list("pk", "title")),
            _task_state(alias),
            WorkflowInfo.objects.using(alias).count(),
        )
        for alias in ALIASES
    )


def _poison_models(monkeypatch):
    for model in (Book, FolderTask):
        monkeypatch.setattr(model, "save", lambda self, *a, **kw: pytest.fail(f"{type(self).__name__}.save reached"))
    for name in ("up", "down", "wf_activate"):
        monkeypatch.setattr(FolderTask, name, lambda self, *a, _n=name, **kw: pytest.fail(f"FolderTask.{_n} reached"))


def _refused_action(dbv, kind, monkeypatch, effects, match=REFUSED):
    view_class = _action_view(dbv, kind)
    _poison(monkeypatch, view_class, *ACTION_WRITES[kind][5])
    client = _superclient()
    before = _action_state()
    _poison_models(monkeypatch)
    with captured() as sql, pytest.raises(ImproperlyConfigured, match=match) as caught:
        _action_post(dbv, client, kind)
    assert effects == []
    assert _write_sql(sql) == []
    assert _action_state() == before
    return caught.value


@ATOMIC
@pytest.mark.parametrize("kind", list(ACTION_WRITES))
def test_nested_action_family_writes_on_default_and_commit_once(
    dbv, worlds, routes, effects, monkeypatch, kind, atomic
):
    from crud_views_workflow.models import WorkflowInfo

    view_class = _action_view(dbv, kind)
    monkeypatch.setattr(view_class, "cv_atomic", atomic)
    committed, selected = [], []
    monkeypatch.setattr(view_class, "cv_on_commit", lambda self, context: committed.append(kind))
    original_selector = view_class.cv_get_db_alias

    def selector(self):
        selected.append(kind)
        return original_selector(self)

    monkeypatch.setattr(view_class, "cv_get_db_alias", selector)
    shard_before = _action_state()[1]
    with captured() as sql:
        response = _action_post(dbv, _superclient(), kind)
    assert response.status_code == 302
    assert committed == [kind]
    assert [using for name, _, using in effects if name == "on_commit"] == ["default"]
    assert {using for name, _, using in effects if name != "on_commit"} == {"default"}
    assert _sql(sql.shard) == []
    assert _action_state()[1] == shard_before
    if kind == "workflow":
        assert selected == [kind]  # the workflow alias is still selected once and pinned
        assert FolderTask.objects.get(pk=81).state == "active"
        assert WorkflowInfo.objects.using("default").get().transition == "wf_activate"
    elif kind == "action":
        assert Book.objects.get(pk=71).title == "touched"
    else:
        assert [(pk, order) for pk, order, _ in _task_state("default")] == [(81, 1), (82, 0)]


@ATOMIC
@pytest.mark.parametrize("kind", list(ACTION_WRITES))
def test_router_only_shard_action_write_is_refused_before_effects(
    dbv, worlds, routes, effects, monkeypatch, kind, atomic
):
    """Reads stay on default (the object resolves there); the router sends every write to shard."""
    monkeypatch.setattr(_action_view(dbv, kind), "cv_atomic", atomic)
    routes.write[Book] = routes.write[FolderTask] = "shard"
    _refused_action(dbv, kind, monkeypatch, effects)


@ATOMIC
@pytest.mark.parametrize("kind", list(ACTION_WRITES))
def test_instance_hinted_shard_action_write_is_refused_before_effects(
    dbv, worlds, routes, effects, monkeypatch, kind, atomic
):
    """Only the instance hint selects shard. The selectors consult it (core: nested instance-hinted
    ``cv_get_db_alias``; workflow: its existing pinned selector), so the write alias itself is refused."""
    monkeypatch.setattr(_action_view(dbv, kind), "cv_atomic", atomic)
    routes.write[Book] = routes.write[FolderTask] = _hinted("shard")
    _refused_action(dbv, kind, monkeypatch, effects, match="write transaction alias selected database 'shard'")


@ATOMIC
@pytest.mark.parametrize("kind", list(ACTION_WRITES))
def test_custom_nondefault_action_alias_is_refused(dbv, worlds, routes, effects, monkeypatch, kind, atomic):
    view_class = _action_view(dbv, kind)
    monkeypatch.setattr(view_class, "cv_atomic", atomic)
    monkeypatch.setattr(view_class, "cv_get_db_alias", lambda self: "shard")
    _refused_action(dbv, kind, monkeypatch, effects, match="write transaction alias selected database 'shard'")


def test_core_write_selector_consults_the_instance_hint_only_when_nested(dbv, worlds, routes, rf):
    routes.write[Book] = _hinted("shard")
    request = rf.post("/")
    nested, top = dbv.Touch(), dbv.TTouch()
    nested.setup(request, **{f"{dbv.pub.name}_pk": 41, "pk": 71})
    top.setup(request, pk=71)
    nested.object = top.object = Book.objects.get(pk=71)
    assert nested.cv_get_db_alias() == "shard"  # what the object's own save() would route to
    assert top.cv_get_db_alias() == "default"  # top-level selection unchanged: model only, no hint


@pytest.mark.parametrize("kind", ["action", "workflow"])
def test_direct_action_and_workflow_wrappers_are_guarded(dbv, worlds, routes, effects, monkeypatch, rf, kind):
    """Callers driving ``cv_action_process`` / ``cv_form_valid_process`` themselves meet the boundary too."""
    routes.write[Book] = routes.write[FolderTask] = _hinted("shard")
    view_class = _action_view(dbv, kind)
    _poison(monkeypatch, view_class, *(h for h in ACTION_WRITES[kind][5] if h != "get_context_data"))
    request = rf.post("/")
    request.user = User.objects.create_superuser(username=f"ad_direct_{kind}", password="pw")
    for atomic in (True, False):
        view = view_class()
        view.setup(request, **ACTION_WRITES[kind][3](dbv))
        view.object = (Book if kind == "action" else FolderTask).objects.get(pk=view.kwargs["pk"])
        view.cv_atomic = atomic
        process = view.cv_action_process if kind == "action" else view.cv_form_valid_process
        with pytest.raises(ImproperlyConfigured, match=REFUSED):
            process({"form": None, "object": view.object})
    assert effects == []


def test_action_family_after_an_ancestor_denial_selects_no_write_route(dbv, worlds, routes, effects, monkeypatch):
    routes.write[Book] = routes.write[FolderTask] = "shard"
    client = _client(
        _user("ad_actor", (Publisher, "view"), (TaskFolder, "view"), (Book, "change"), (FolderTask, "change"))
    )
    for kind in ACTION_WRITES:
        _poison(monkeypatch, _action_view(dbv, kind), *ACTION_WRITES[kind][5])
        assert _action_post(dbv, client, kind).status_code == 403  # nested writes need the parent's change
    assert ("write", Book) not in routes.calls
    assert ("write", FolderTask) not in routes.calls
    assert effects == []


@ATOMIC
@pytest.mark.parametrize("kind", ["action", "up", "down", "workflow"])
def test_top_level_routed_action_family_is_unchanged(dbv, worlds, routes, effects, monkeypatch, kind, atomic):
    from crud_views_workflow.models import WorkflowInfo

    routes.read[Book] = routes.write[Book] = routes.read[FolderTask] = routes.write[FolderTask] = "shard"
    view_class, vs, pk, data = {
        "action": (dbv.TTouch, dbv.tbook, 71, {}),
        "up": (dbv.TUp, dbv.ttask, 82, {}),
        "down": (dbv.TDown, dbv.ttask, 81, {}),
        "workflow": (dbv.TWorkflow, dbv.ttask, 81, {"transition": "wf_activate", "comment": ""}),
    }[kind]
    monkeypatch.setattr(view_class, "cv_atomic", atomic)
    if kind == "workflow":  # existing contract: the workflow actor is saved on the selected database
        routes.read[User] = routes.write[User] = "shard"
    response = _superclient().post(_url(vs, view_class.cv_key, pk=pk), data)
    assert response.status_code == 302
    assert [using for name, _, using in effects if name == "on_commit"] == ["shard"]
    assert _action_state()[0] == (
        [(71, "default child")],
        [(81, 0, "new"), (82, 1, "new")],
        0,
    )
    if kind == "action":
        assert Book.objects.using("shard").get(pk=71).title == "touched"
    elif kind == "workflow":
        assert FolderTask.objects.using("shard").get(pk=81).state == "active"
        assert WorkflowInfo.objects.using("shard").count() == 1
    else:
        assert [(p, o) for p, o, _ in _task_state("shard")] == [(81, 1), (82, 0)]
