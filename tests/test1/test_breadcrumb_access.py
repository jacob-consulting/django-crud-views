"""Generated breadcrumbs decide each registered destination before URL resolution."""

import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from django.contrib.auth.models import AnonymousUser, Permission, User
from django.core.exceptions import ImproperlyConfigured
from django.db import connection
from django.test import Client
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from guardian.conf import settings as guardian_settings
from guardian.core import ObjectPermissionChecker
from guardian.shortcuts import assign_perm
from lxml import html

from crud_views.lib import breadcrumb as breadcrumb_module
from crud_views.lib.ancestors import _resolved_ancestor
from crud_views.lib.breadcrumb import BreadcrumbItem, CrudViewBreadcrumbMixin
from crud_views.lib.link_access import _link_access
from crud_views.lib.settings import crud_views_settings
from crud_views.lib.views import (
    ActionViewPermissionRequired,
    CardListViewPermissionRequired,
    CreateViewPermissionRequired,
    DetailView,
    DetailViewPermissionRequired,
    ListView,
    ListViewPermissionRequired,
    UpdateViewPermissionRequired,
)
from crud_views.lib.viewset import AncestorPermissions, AncestorPolicy, ParentViewSet, ViewSet
from crud_views_guardian.lib import mixins as guardian_mixins
from crud_views_guardian.lib.permissions import _get_guardian_checker
from crud_views_guardian.lib.views import (
    GuardianDetailViewPermissionRequired,
    GuardianListViewPermissionRequired,
    GuardianUpdateViewPermissionRequired,
)
from crud_views_guardian.lib.viewset import GuardianViewSet
from tests.test1.app.models import Book, BookNote, Publisher
from tests.test1.app.views import cv_publisher
from tests.test1.test_ancestor_authorization import isolated_routes
from tests.test1.test_breadcrumb import make_view, render_breadcrumb_tag


def nested_breadcrumb_routes(suffix, composition="core"):
    """Small permission-required chain, shared by request and builder regressions."""
    viewset_class = GuardianViewSet if composition == "guardian" else ViewSet
    list_base, detail_base, update_base = (
        (GuardianListViewPermissionRequired, GuardianDetailViewPermissionRequired, GuardianUpdateViewPermissionRequired)
        if composition == "guardian"
        else (ListViewPermissionRequired, DetailViewPermissionRequired, UpdateViewPermissionRequired)
    )
    pub = viewset_class(model=Publisher, name=f"bcaccesspub{suffix}")
    book = viewset_class(
        model=Book, name=f"bcaccessbook{suffix}", parent=ParentViewSet(name=pub.name, attribute="publisher")
    )
    note = viewset_class(
        model=BookNote, name=f"bcaccessnote{suffix}", parent=ParentViewSet(name=book.name, attribute="book")
    )

    class PublisherList(CrudViewBreadcrumbMixin, list_base):
        cv_viewset = pub
        cv_list_actions = []
        cv_context_actions = []

    class PublisherDetail(CrudViewBreadcrumbMixin, detail_base):
        cv_viewset = pub
        cv_context_actions = []

    class BookList(CrudViewBreadcrumbMixin, list_base):
        cv_viewset = book
        cv_list_actions = []
        cv_context_actions = []

    class BookDetail(CrudViewBreadcrumbMixin, detail_base):
        cv_viewset = book
        cv_context_actions = []

    class NoteList(CrudViewBreadcrumbMixin, list_base):
        cv_viewset = note
        cv_list_actions = []
        cv_context_actions = []

    class NoteDetail(CrudViewBreadcrumbMixin, detail_base):
        cv_viewset = note
        cv_context_actions = []

    class NoteUpdate(CrudViewBreadcrumbMixin, update_base):
        cv_viewset = note
        cv_context_actions = []
        cv_breadcrumb_label_template_code = "Edit"
        fields = ["note"]

    return SimpleNamespace(
        pub=pub,
        book=book,
        note=note,
        PublisherList=PublisherList,
        PublisherDetail=PublisherDetail,
        BookList=BookList,
        BookDetail=BookDetail,
        NoteList=NoteList,
        NoteDetail=NoteDetail,
        NoteUpdate=NoteUpdate,
    ), [pub, book, note]


@pytest.fixture
def breadcrumb_world(db):
    pub = Publisher.objects.create(name="Penguin")
    book = Book.objects.create(title="A Wizard of Earthsea", publisher=pub)
    note = BookNote.objects.create(book=book, note="First note")
    actor = User.objects.create_user(username="breadcrumb-reader")
    actor.user_permissions.add(
        *Permission.objects.filter(codename__in=("view_publisher", "view_book", "view_booknote"))
    )
    return SimpleNamespace(pub=pub, book=book, note=note, actor=actor)


def note_kwargs(ns, world):
    return {
        ns.book.parent.get_pk_name(): world.pub.pk,
        ns.note.parent.get_pk_name(): world.book.pk,
        "pk": world.note.pk,
    }


def library_routes(suffix):
    """The approved Library trail has a top-level Book destination family."""
    books = ViewSet(model=Book, name=f"bclibrary{suffix}")

    class LibraryListView(CrudViewBreadcrumbMixin, ListViewPermissionRequired):
        cv_viewset = books
        cv_list_actions = []
        cv_context_actions = []

    class LibraryDetailView(CrudViewBreadcrumbMixin, DetailViewPermissionRequired):
        cv_viewset = books
        cv_context_actions = []

    class LibraryUpdateView(CrudViewBreadcrumbMixin, UpdateViewPermissionRequired):
        cv_viewset = books
        cv_context_actions = []
        cv_breadcrumb_label_template_code = "Edit"
        fields = ["title"]

    return SimpleNamespace(
        books=books,
        LibraryListView=LibraryListView,
        LibraryDetailView=LibraryDetailView,
        LibraryUpdateView=LibraryUpdateView,
    ), [books]


def _assert_library_trail(response, ns, book):
    trail = response.context["cv_breadcrumb"]
    expected_titles = ["Home", "Books", "A Wizard of Earthsea", "Edit"]
    assert [item.title for item in trail.items] == expected_titles
    home_url = reverse(cv_publisher.get_router_name("list"))
    list_url = reverse(ns.books.get_router_name("list"))
    edit_url = reverse(ns.books.get_router_name("update"), kwargs={"pk": book.pk})
    denied = trail.items[2]
    assert denied.url_name is None
    assert denied.args == ()
    assert denied.kwargs == {}
    assert [item["url"] for item in trail.resolve_items()] == [home_url, list_url, None, edit_url]
    assert trail.items[3].url_name == ns.books.get_router_name("update")
    assert trail.items[3].kwargs == {"pk": book.pk}
    nav = html.fromstring(response.content).xpath('//nav[@aria-label="breadcrumb"]')[0]
    items = nav.xpath(".//li")
    assert [item.text_content().strip() for item in items] == expected_titles
    assert nav.xpath(".//a/@href") == [home_url, list_url]
    assert not items[2].xpath(".//a | .//*[@aria-current]")
    assert items[2].get("aria-current") is None
    assert nav.xpath('.//*[@aria-current="page"]') == [items[3]]
    assert not items[3].xpath(".//a")
    assert not nav.xpath('.//*[@aria-disabled] | .//*[contains(concat(" ", @class, " "), " disabled ")]')


def _library_denial_page(world, monkeypatch, *, permission_denied):
    world.actor.user_permissions.add(Permission.objects.get(codename="change_book"))
    assert not world.actor.is_superuser
    assert not world.actor.has_perm("app.delete_book")
    with isolated_routes(library_routes) as ns:
        monkeypatch.setattr(
            crud_views_settings,
            "breadcrumb_prefix",
            [{"title": "Home", "url_name": cv_publisher.get_router_name("list")}],
        )
        target = ns.LibraryDetailView
        if permission_denied:
            monkeypatch.setattr(target, "cv_permission", "delete")
        state = Mock(return_value=permission_denied)
        monkeypatch.setattr(target, "cv_action_enabled", state)
        build_calls = []
        original = ns.LibraryUpdateView.cv_breadcrumb_get

        def build(view):
            assert not hasattr(view, "_cv_breadcrumb_cache")
            state.reset_mock()
            trail = original(view)
            build_calls.append(list(state.call_args_list))
            return trail

        monkeypatch.setattr(ns.LibraryUpdateView, "cv_breadcrumb_get", build)
        client = Client()
        client.force_login(world.actor)
        assert client.get(reverse(ns.books.get_router_name("list"))).status_code == 200
        response = client.get(reverse(ns.books.get_router_name("update"), kwargs={"pk": world.book.pk}))
        assert response.status_code == 200
        _assert_library_trail(response, ns, world.book)
        assert len(build_calls) == 1
        assert len(build_calls[0]) == (0 if permission_denied else 1)
        if not permission_denied:
            assert build_calls[0][0].args[0] is response.context["view"].request.user
            assert build_calls[0][0].args[1] is response.context["view"].object
        state.reset_mock()
        assert client.get(reverse(ns.books.get_router_name("detail"), kwargs={"pk": world.book.pk})).status_code == 403
        assert state.call_count == (0 if permission_denied else 1)


@pytest.mark.django_db
def test_library_state_denial_page(breadcrumb_world, monkeypatch):
    _library_denial_page(breadcrumb_world, monkeypatch, permission_denied=False)


@pytest.mark.django_db
def test_library_permission_denial_page(breadcrumb_world, monkeypatch):
    _library_denial_page(breadcrumb_world, monkeypatch, permission_denied=True)


def _guardian_breadcrumb_grants(ns, world, *, update=False):
    for viewset, obj in ((ns.pub, world.pub), (ns.book, world.book), (ns.note, world.note)):
        viewset.assign_perm("view", world.actor, obj)
    if update:
        ns.book.assign_perm("change", world.actor, world.book)
        ns.note.assign_perm("change", world.actor, world.note)


@pytest.mark.django_db
@pytest.mark.parametrize("composition", ["core", "guardian"])
def test_nested_target_inputs(breadcrumb_world, monkeypatch, composition):
    world = breadcrumb_world
    with isolated_routes(lambda suffix: nested_breadcrumb_routes(suffix, composition)) as ns:
        if composition == "guardian":
            _guardian_breadcrumb_grants(ns, world, update=True)
        else:
            world.actor.user_permissions.add(
                *Permission.objects.filter(codename__in=("change_book", "change_booknote"))
            )
        check = Mock(wraps=_link_access)
        monkeypatch.setattr(breadcrumb_module, "_link_access", check)
        labels, builds = [], []
        original_label = ns.NoteUpdate.cv_breadcrumb_object_label
        original_build = ns.NoteUpdate.cv_breadcrumb_get

        def label(view, obj):
            labels.append(obj)
            return original_label(view, obj)

        def build(view):
            assert not hasattr(view, "_cv_breadcrumb_cache")
            check.reset_mock()
            labels.clear()
            trail = original_build(view)
            builds.append((list(check.call_args_list), list(labels)))
            return trail

        monkeypatch.setattr(ns.NoteUpdate, "cv_breadcrumb_object_label", label)
        monkeypatch.setattr(ns.NoteUpdate, "cv_breadcrumb_get", build)
        client = Client()
        client.force_login(world.actor)
        response = client.get(reverse(ns.note.get_router_name("update"), kwargs=note_kwargs(ns, world)))
        assert response.status_code == 200
        view = response.context["view"]
        book, pub = _resolved_ancestor(view, ns.book.name), _resolved_ancestor(view, ns.pub.name)
        assert len(builds) == 1
        calls, label_objects = builds[0]
        expected = [
            (ns.NoteDetail, view.object, (book, pub), view),
            (ns.NoteList, None, (book, pub), view),
            (ns.BookDetail, book, (pub,), None),
            (ns.BookList, None, (pub,), None),
            (ns.PublisherDetail, pub, (), None),
            (ns.PublisherList, None, (), None),
        ]
        assert len(calls) == len(expected)
        for call, (target, own, known, rendering_view) in zip(calls, expected, strict=True):
            assert call.args[0] is target
            assert target.cv_viewset.get_view_class(target.cv_key) is target
            assert call.args[1] is view.request.user
            assert call.args[2] is own
            assert len(call.args[3]) == len(known)
            assert all(actual is wanted for actual, wanted in zip(call.args[3], known, strict=True))
            assert call.kwargs["rendering_view"] is rendering_view
        assert len(label_objects) == 3
        assert all(actual is wanted for actual, wanted in zip(label_objects, (view.object, book, pub), strict=True))
        assert all(call.args[0] is not ns.NoteUpdate for call in calls)
        assert all(item.url_name for item in response.context["cv_breadcrumb"].items)


@pytest.mark.django_db
@pytest.mark.parametrize("target_key,host_key,index", [("list", "detail", 4), ("detail", "update", 5)])
def test_guardian_higher_ancestor_denial(breadcrumb_world, monkeypatch, target_key, host_key, index):
    world = breadcrumb_world
    with isolated_routes(lambda suffix: nested_breadcrumb_routes(suffix, "guardian")) as ns:
        _guardian_breadcrumb_grants(ns, world, update=host_key == "update")
        target = ns.note.get_view_class(target_key)
        target.cv_viewset.ancestor_policy = AncestorPolicy(
            cascade=True, actions={target_key: AncestorPermissions(nearest="view", higher="change")}
        )
        assert target.cv_viewset is ns.note
        assert ns.pub.permissions["change"] == "app.change_publisher"
        assert not _get_guardian_checker(world.actor).has_perm("change_publisher", world.pub)
        assert _get_guardian_checker(world.actor).has_perm("view_book", world.book)
        events, checks = [], []
        original_gate = GuardianViewSet._ancestor_has_permission
        own, state = Mock(wraps=target.cv_has_access), Mock(wraps=target.cv_action_enabled)
        monkeypatch.setattr(target, "cv_has_access", own)
        monkeypatch.setattr(target, "cv_action_enabled", state)

        def gate(vs, user, permission, obj, *, view):
            events.append((vs, obj, permission))
            return original_gate(vs, user, permission, obj, view=view)

        def check(destination, *args, **kwargs):
            if destination is not target:
                return _link_access(destination, *args, **kwargs)
            start, own_count, state_count = len(events), own.call_count, state.call_count
            result = _link_access(destination, *args, **kwargs)
            checks.append((events[start:], own.call_count - own_count, state.call_count - state_count))
            return result

        monkeypatch.setattr(GuardianViewSet, "_ancestor_has_permission", gate)
        monkeypatch.setattr(breadcrumb_module, "_link_access", check)
        client = Client()
        client.force_login(world.actor)
        host = reverse(ns.note.get_router_name(host_key), kwargs=note_kwargs(ns, world))
        kwargs = note_kwargs(ns, world)
        if target_key == "list":
            kwargs.pop("pk")
        destination = reverse(ns.note.get_router_name(target_key), kwargs=kwargs)
        response = client.get(host)
        assert response.status_code == 200
        view = response.context["view"]
        far = _resolved_ancestor(view, ns.pub.name)
        assert len(checks) == 1
        provider_events, own_count, state_count = checks[0]
        assert len(provider_events) == 1
        assert provider_events[0][0] is ns.pub
        assert provider_events[0][1] is far
        assert provider_events[0][2] == ns.pub.permissions["change"]
        assert own_count == state_count == 0
        trail = response.context["cv_breadcrumb"]
        title = "Book notes" if target_key == "list" else world.note.note
        assert trail.items[index].title == title
        assert trail.items[index].url_name is None
        assert trail.items[index].args == ()
        assert trail.items[index].kwargs == {}
        assert trail.resolve_items()[index] == {"title": title, "url": None}
        nav = html.fromstring(response.content).xpath('//nav[@aria-label="breadcrumb"]')[0]
        assert nav.xpath(".//li")[index].text_content().strip() == title
        assert not nav.xpath(".//li")[index].xpath(".//a")
        state.reset_mock()
        assert client.get(destination).status_code == 403
        state.assert_not_called()

        ns.pub.assign_perm("change", world.actor, world.pub)
        fresh = User.objects.get(pk=world.actor.pk)
        assert fresh is not world.actor
        client.force_login(fresh)
        response = client.get(host)
        assert response.status_code == 200
        assert response.context["cv_breadcrumb"].resolve_items()[index] == {"title": title, "url": destination}
        nav = html.fromstring(response.content).xpath('//nav[@aria-label="breadcrumb"]')[0]
        assert nav.xpath(".//li")[index].xpath(".//a/@href") == [destination]
        assert client.get(destination).status_code == 200


@pytest.mark.django_db
def test_guardian_grants_reused_but_decisions_independent(breadcrumb_world, monkeypatch, record_property):
    world = breadcrumb_world
    with isolated_routes(lambda suffix: nested_breadcrumb_routes(suffix, "guardian")) as ns:
        _guardian_breadcrumb_grants(ns, world, update=True)
        client = Client()
        client.force_login(world.actor)
        with CaptureQueriesContext(connection) as request_queries:
            response = client.get(reverse(ns.note.get_router_name("update"), kwargs=note_kwargs(ns, world)))
        assert response.status_code == 200
        view = response.context["view"]
        actor = view.request.user
        checker = _get_guardian_checker(actor)
        own_spies, state_spies = [], []
        targets = [ns.NoteDetail, ns.NoteList, ns.BookDetail, ns.BookList, ns.PublisherDetail, ns.PublisherList]
        for target in targets:
            own, state = Mock(wraps=target.cv_has_access), Mock(wraps=target.cv_action_enabled)
            monkeypatch.setattr(target, "cv_has_access", own)
            monkeypatch.setattr(target, "cv_action_enabled", state)
            own_spies.append(own)
            state_spies.append(state)
        with CaptureQueriesContext(connection) as first_queries:
            first = view.cv_breadcrumb_get()
        assert first.items[3].url_name == ns.book.get_router_name("detail")
        assert all(spy.call_count == 1 for spy in [*own_spies, *state_spies])
        state_spies[2].return_value = False
        with CaptureQueriesContext(connection) as second_queries:
            second = view.cv_breadcrumb_get()
        assert second is not first
        assert second.items[3].url_name is None
        assert second.resolve_items()[3]["url"] is None
        assert _get_guardian_checker(actor) is checker
        assert all(spy.call_count == 2 for spy in [*own_spies, *state_spies])
        # These fresh builds use the exact guard instances whose grants the real request loaded.
        for obj in (view.object, _resolved_ancestor(view, ns.book.name), _resolved_ancestor(view, ns.pub.name)):
            assert checker.get_local_cache_key(obj) in checker._obj_perms_cache
        grant_counts = []
        for queries in (request_queries, first_queries, second_queries):
            grant_selects = [
                query["sql"]
                for query in queries
                if query["sql"].lstrip().upper().startswith("SELECT")
                and any(table in query["sql"].lower() for table in ("auth_permission", "guardian_"))
            ]
            grant_counts.append(len(grant_selects))
        assert grant_counts[0] > 0  # The request, including its first build, actually loaded grants.
        assert grant_counts[1:] == [0, 0]
        cached = response.context["cv_breadcrumb"]
        with CaptureQueriesContext(connection) as repeat_queries:
            assert view.cv_breadcrumb() is cached
        assert len(repeat_queries) == 0
        assert all(spy.call_count == 2 for spy in [*own_spies, *state_spies])
        record_property(
            "grant_reuse",
            json.dumps(
                {
                    "request_permission_selects": grant_counts[0],
                    "fresh_build_permission_selects": grant_counts[1:],
                    "fresh_build_own_calls": [spy.call_count for spy in own_spies],
                    "fresh_build_state_calls": [spy.call_count for spy in state_spies],
                    "book_detail_urls": [first.items[3].url_name is not None, second.items[3].url_name is not None],
                    "memoized_repeat_queries": len(repeat_queries),
                    "checker_identity_reused": _get_guardian_checker(actor) is checker,
                },
                sort_keys=True,
            ),
        )


@pytest.mark.django_db
def test_guarded_ancestor_destination_tracer(breadcrumb_world, monkeypatch):
    world = breadcrumb_world
    with isolated_routes(nested_breadcrumb_routes) as ns:
        state = Mock(return_value=False)
        monkeypatch.setattr(ns.BookDetail, "cv_action_enabled", state)
        check = Mock(wraps=_link_access)
        # Before the builder adopts the checker this spy is deliberately unused.
        monkeypatch.setattr(breadcrumb_module, "_link_access", check, raising=False)
        labels = []
        original_label = CrudViewBreadcrumbMixin.cv_breadcrumb_object_label

        def label(view, obj):
            labels.append(obj)
            return original_label(view, obj)

        monkeypatch.setattr(ns.NoteDetail, "cv_breadcrumb_object_label", label)
        client = Client()
        client.force_login(world.actor)
        response = client.get(reverse(ns.note.get_router_name("detail"), kwargs=note_kwargs(ns, world)))
        assert response.status_code == 200
        view = response.context["view"]
        trail = response.context["cv_breadcrumb"]
        destination = reverse(
            ns.book.get_router_name("detail"),
            kwargs={ns.book.parent.get_pk_name(): world.pub.pk, "pk": world.book.pk},
        )
        assert client.get(destination).status_code == 403
        item = trail.items[3]
        assert item.title == world.book.title
        assert item.url_name is None
        assert item.args == ()
        assert item.kwargs == {}
        assert trail.resolve_items()[3] == {"title": world.book.title, "url": None}
        nav = html.fromstring(response.content).xpath('//nav[@aria-label="breadcrumb"]')[0]
        assert not nav.xpath(".//a[@href=$url]", url=destination)
        assert [node.text_content().strip() for node in nav.xpath(".//li")] == [
            "Publishers",
            "Penguin",
            "Books",
            world.book.title,
            "Book notes",
            "First note",
        ]
        assert len(nav.xpath('.//*[@aria-current="page"]')) == 1
        assert nav.xpath('.//*[@aria-current="page"]')[0].text_content().strip() == "First note"
        book = _resolved_ancestor(view, ns.book.name)
        pub = _resolved_ancestor(view, ns.pub.name)
        assert any(obj is book for obj in labels)
        assert any(obj is pub for obj in labels)
        calls = [call for call in check.call_args_list if call.args[0] is ns.BookDetail]
        assert len(calls) == 1
        call = calls[0]
        assert call.args[1] is view.request.user
        assert call.args[2] is book
        assert len(call.args[3]) == 1
        assert call.args[3][0] is pub
        assert call.kwargs == {"rendering_view": None}


@pytest.mark.django_db
def test_parent_link_permission_container(breadcrumb_world, monkeypatch):
    world = breadcrumb_world
    with isolated_routes(nested_breadcrumb_routes) as ns:
        permission = Mock(return_value=False)
        state = Mock(return_value=True)
        monkeypatch.setattr(ns.BookList, "cv_has_access_for_parent", permission)
        monkeypatch.setattr(ns.BookList, "cv_action_enabled", state)
        view = make_view(ns.NoteUpdate, "/note/edit/", world.note, user=world.actor, **note_kwargs(ns, world))
        trail = view.cv_breadcrumb()
        index = 2
        item = trail.items[index]
        assert item.title == "Books"
        assert item.url_name is None
        resolved = trail.resolve_items()
        assert resolved[index] == {"title": item.title, "url": None}
        assert all(row["url"] for i, row in enumerate(resolved) if i != index)
        permission.assert_called_once_with(world.actor, world.pub)
        state.assert_not_called()


@pytest.mark.django_db
@pytest.mark.parametrize("location", ["current", "ancestor"])
@pytest.mark.parametrize("shape", ["object", "container"])
@pytest.mark.parametrize("denial", ["permission", "state"])
def test_generated_denials_strip_url(breadcrumb_world, monkeypatch, location, shape, denial):
    world = breadcrumb_world
    with isolated_routes(nested_breadcrumb_routes) as ns:
        target_vs = ns.note if location == "current" else ns.book
        target_key = "detail" if shape == "object" else "list"
        target = target_vs.get_view_class(target_key)
        if denial == "permission":
            # Real inherited permission hook; this actor has only view grants.
            monkeypatch.setattr(target, "cv_permission", "delete")
        else:
            monkeypatch.setattr(target, "cv_action_enabled", lambda user, obj: False)
        destinations = [ns.NoteDetail, ns.NoteList, ns.BookDetail, ns.BookList, ns.PublisherDetail, ns.PublisherList]
        own_spies, state_spies = {}, {}
        for destination in destinations:
            own_spies[destination] = Mock(wraps=destination.cv_has_access)
            state_spies[destination] = Mock(wraps=destination.cv_action_enabled)
            monkeypatch.setattr(destination, "cv_has_access", own_spies[destination])
            monkeypatch.setattr(destination, "cv_action_enabled", state_spies[destination])
        labels = []

        def label(view, obj):
            labels.append(obj)
            return str(obj)

        monkeypatch.setattr(ns.NoteUpdate, "cv_breadcrumb_object_label", label)
        check = Mock(wraps=_link_access)
        monkeypatch.setattr(breadcrumb_module, "_link_access", check)
        reverse_spy = Mock(wraps=breadcrumb_module.reverse)
        monkeypatch.setattr(breadcrumb_module, "reverse", reverse_spy)
        view = make_view(ns.NoteUpdate, "/note/edit/", world.note, user=world.actor, **note_kwargs(ns, world))
        trail = view.cv_breadcrumb()
        reverse_spy.assert_not_called()  # Allowed URLs continue to reverse late.
        assert [item.title for item in trail.items] == [
            "Publishers",
            "Penguin",
            "Books",
            world.book.title,
            "Book notes",
            "First note",
            "Edit",
        ]
        index = {
            ("current", "object"): 5,
            ("current", "container"): 4,
            ("ancestor", "object"): 3,
            ("ancestor", "container"): 2,
        }[location, shape]
        item = trail.items[index]
        assert item.url_name is None
        assert item.args == ()
        assert item.kwargs == {}
        resolved = trail.resolve_items()
        assert resolved[index] == {"title": item.title, "url": None}
        assert all(row["url"] for i, row in enumerate(resolved) if i != index)
        assert all(other.url_name for i, other in enumerate(trail.items) if i != index)
        own_spies[target].assert_called_once()
        if denial == "permission":
            state_spies[target].assert_not_called()
        else:
            state_spies[target].assert_called_once()
        book = next(obj for obj in labels if isinstance(obj, Book))
        pub = next(obj for obj in labels if isinstance(obj, Publisher))
        assert len(check.call_args_list) == 6
        for destination in destinations:
            calls = [call for call in check.call_args_list if call.args[0] is destination]
            assert len(calls) == 1
            call = calls[0]
            assert call.args[1] is world.actor
            expected_own = {ns.note.name: world.note, ns.book.name: book, ns.pub.name: pub}[destination.cv_viewset.name]
            assert call.args[2] is (expected_own if destination.cv_object else None)
            expected_ancestors = {ns.note.name: (book, pub), ns.book.name: (pub,), ns.pub.name: ()}[
                destination.cv_viewset.name
            ]
            assert len(call.args[3]) == len(expected_ancestors)
            assert all(actual is expected for actual, expected in zip(call.args[3], expected_ancestors, strict=True))
            assert call.kwargs["rendering_view"] is (view if destination.cv_viewset is ns.note else None)
            own_spies[destination].assert_called_once()
            if destination is not target:
                state_spies[destination].assert_called_once()
            if destination is not target or denial == "state":
                action_obj = (
                    expected_own if destination.cv_object else (expected_ancestors[0] if expected_ancestors else None)
                )
                assert state_spies[destination].call_args.args[1] is action_obj


@pytest.mark.django_db
@pytest.mark.parametrize("source", ["setting", "method"])
@pytest.mark.parametrize("arguments", ["args", "kwargs"])
def test_prefixes_are_project_owned(breadcrumb_world, monkeypatch, source, arguments):
    world = breadcrumb_world
    with isolated_routes(nested_breadcrumb_routes) as ns:
        state = Mock(return_value=False)
        monkeypatch.setattr(ns.NoteDetail, "cv_action_enabled", state)
        route_kwargs = note_kwargs(ns, world)
        prefix = BreadcrumbItem(
            title="Project detail",
            url_name=ns.note.get_router_name("detail"),
            **{
                arguments: (world.pub.pk, world.book.pk, world.note.pk) if arguments == "args" else route_kwargs,
            },
        )
        original = prefix.model_dump()
        if source == "setting":
            monkeypatch.setattr(crud_views_settings, "breadcrumb_prefix", [original])
        else:
            monkeypatch.setattr(ns.NoteUpdate, "cv_breadcrumb_prefix", lambda self: [prefix])
        check = Mock(wraps=_link_access)
        monkeypatch.setattr(breadcrumb_module, "_link_access", check)
        view = make_view(ns.NoteUpdate, "/note/edit/", world.note, user=world.actor, **route_kwargs)
        trail = view.cv_breadcrumb()
        assert trail.items[0].model_dump() == original
        assert prefix.model_dump() == original
        assert trail.items[6].title == "First note"
        assert trail.items[6].url_name is None
        assert trail.items[6].args == ()
        assert trail.items[6].kwargs == {}
        assert trail.resolve_items()[6]["url"] is None
        assert trail.resolve_items()[0]["url"] == reverse(ns.note.get_router_name("detail"), kwargs=route_kwargs)
        assert len([call for call in check.call_args_list if call.args[0] is ns.NoteDetail]) == 1
        state.assert_called_once_with(world.actor, world.note)


def active_breadcrumb_routes(suffix, page):
    ns, routes = nested_breadcrumb_routes(suffix)
    if page == "card":
        del ns.note._views["list"]

        class NoteCard(CrudViewBreadcrumbMixin, CardListViewPermissionRequired):
            cv_viewset = ns.note

    elif page == "create":

        class NoteCreate(CrudViewBreadcrumbMixin, CreateViewPermissionRequired):
            cv_viewset = ns.note
            fields = ["note"]

    elif page == "action":

        class NoteAction(CrudViewBreadcrumbMixin, ActionViewPermissionRequired):
            cv_viewset = ns.note
            cv_key = "action"
            cv_path = "action"
            cv_object = False
            cv_pk = False
            cv_breadcrumb_label_template_code = "Run"

    return ns, routes


@pytest.mark.django_db
@pytest.mark.parametrize("page", ["detail", "update", "list", "card", "create", "action"])
def test_active_items_keep_self_url_without_checks(breadcrumb_world, monkeypatch, page):
    world = breadcrumb_world
    with isolated_routes(lambda suffix: active_breadcrumb_routes(suffix, page)) as ns:
        active = ns.note.get_view_class(page)
        own = Mock(side_effect=AssertionError("active permission must not be checked by breadcrumbs"))
        state = Mock(side_effect=AssertionError("active state must not be checked by breadcrumbs"))
        monkeypatch.setattr(active, "cv_has_access", own)
        monkeypatch.setattr(active, "cv_action_enabled", state)
        check = Mock(wraps=_link_access)
        monkeypatch.setattr(breadcrumb_module, "_link_access", check)
        kwargs = note_kwargs(ns, world)
        if not active.cv_object:
            kwargs.pop("pk")
        view = make_view(active, "/active/", world.note if active.cv_object else None, user=world.actor, **kwargs)
        trail = view.cv_breadcrumb()
        item = trail.items[-1]
        expected_name = ns.note.get_router_name(page) if page in {"detail", "update", "list", "card"} else None
        assert item.url_name == expected_name
        assert item.args == ()
        assert item.kwargs == (kwargs if expected_name else {})
        assert item.resolve()["url"] == (reverse(expected_name, kwargs=kwargs) if expected_name else None)
        own.assert_not_called()
        state.assert_not_called()
        assert all(call.args[0] is not active for call in check.call_args_list)
        tree = html.fromstring(render_breadcrumb_tag({"cv_breadcrumb": trail}))
        items = tree.xpath(".//li")
        assert [i for i, node in enumerate(items) if node.get("aria-current")] == [len(items) - 1]
        assert not items[-1].xpath(".//a")
        assert all(node.xpath(".//a") for node in items[:-1])


@pytest.mark.django_db
@pytest.mark.parametrize(
    "variant", ["inherited-host", "custom-key", "missing-current", "missing-ancestor", "card-only"]
)
def test_registered_routing_variants(breadcrumb_world, monkeypatch, variant):
    world = breadcrumb_world

    def routes(suffix):
        ns, routed = nested_breadcrumb_routes(suffix)
        if variant == "custom-key":

            class NoteInspect(ns.NoteDetail):
                cv_viewset = ns.note
                cv_key = "inspect"
                cv_path = "inspect"

            ns.NoteUpdate.cv_breadcrumb_key_object = "inspect"
        elif variant == "missing-current":
            del ns.note._views["detail"]
        elif variant == "missing-ancestor":
            del ns.book._views["detail"]
        elif variant == "card-only":
            del ns.note._views["list"]

            class NoteCard(CrudViewBreadcrumbMixin, CardListViewPermissionRequired):
                cv_viewset = ns.note

        return ns, routed

    with isolated_routes(routes) as ns:

        class Host(ns.NoteUpdate):
            @classmethod
            def cv_has_access(cls, user, obj=None):
                raise AssertionError("inherited rendering class is not a registered destination")

        check = Mock(wraps=_link_access)
        monkeypatch.setattr(breadcrumb_module, "_link_access", check)
        view = make_view(Host, "/note/edit/", world.note, user=world.actor, **note_kwargs(ns, world))
        trail = view.cv_breadcrumb()
        resolved = trail.resolve_items()
        assert [item.title for item in trail.items] == [
            "Publishers",
            "Penguin",
            "Books",
            world.book.title,
            "Book notes",
            "First note",
            "Edit",
        ]
        assert all(call.args[0] is not Host for call in check.call_args_list)
        assert all(
            any(call.args[0] is cls for cls in call.args[0].cv_viewset.get_all_views().values())
            for call in check.call_args_list
        )
        if variant.startswith("missing"):
            index = 5 if variant == "missing-current" else 3
            assert trail.items[index].url_name is None
            assert trail.items[index].args == ()
            assert trail.items[index].kwargs == {}
            assert resolved[index]["url"] is None
            assert all(
                call.args[0] is not (ns.NoteDetail if variant == "missing-current" else ns.BookDetail)
                for call in check.call_args_list
            )
        else:
            key = "inspect" if variant == "custom-key" else "card" if variant == "card-only" else "detail"
            target = ns.note.get_view_class(key)
            index = 4 if variant == "card-only" else 5
            kwargs = note_kwargs(ns, world)
            if variant == "card-only":
                kwargs.pop("pk")
            assert trail.items[index].url_name == ns.note.get_router_name(key)
            assert trail.items[index].kwargs == kwargs
            assert resolved[index]["url"] == reverse(ns.note.get_router_name(key), kwargs=kwargs)
            calls = [call for call in check.call_args_list if call.args[0] is target]
            assert len(calls) == 1
            assert calls[0].args[2] is (None if variant == "card-only" else world.note)
            assert calls[0].kwargs["rendering_view"] is view


@pytest.mark.django_db
@pytest.mark.parametrize("hook", ["cv_has_access", "cv_action_enabled"])
def test_reached_access_error_propagates(breadcrumb_world, monkeypatch, hook):
    world = breadcrumb_world
    with isolated_routes(nested_breadcrumb_routes) as ns:
        error = ImproperlyConfigured("project breadcrumb destination rule failed")
        reached = Mock(side_effect=error)
        monkeypatch.setattr(ns.NoteDetail, hook, reached)
        view = make_view(ns.NoteUpdate, "/note/edit/", world.note, user=world.actor, **note_kwargs(ns, world))
        with pytest.raises(ImproperlyConfigured) as caught:
            view.cv_breadcrumb()
        assert caught.value is error
        reached.assert_called_once_with(world.actor, world.note)
        assert not hasattr(view, "_cv_breadcrumb_cache")


def public_child_guardian_breadcrumb_routes(suffix):
    """Public child pages under an explicitly unprotected Guardian ancestor."""
    pub = GuardianViewSet(
        model=Publisher, name=f"bcanonymouspub{suffix}", ancestor_policy=AncestorPolicy(provider="none")
    )
    book = ViewSet(
        model=Book, name=f"bcanonymousbook{suffix}", parent=ParentViewSet(name=pub.name, attribute="publisher")
    )

    class PublisherList(CrudViewBreadcrumbMixin, GuardianListViewPermissionRequired):
        cv_viewset = pub
        cv_list_actions = []
        cv_context_actions = []

    class PublisherDetail(CrudViewBreadcrumbMixin, GuardianDetailViewPermissionRequired):
        cv_viewset = pub
        cv_context_actions = []

    class BookList(CrudViewBreadcrumbMixin, ListView):
        cv_viewset = book
        cv_list_actions = []
        cv_context_actions = []

    class BookDetail(CrudViewBreadcrumbMixin, DetailView):
        cv_viewset = book
        cv_context_actions = []

    return SimpleNamespace(pub=pub, book=book, PublisherList=PublisherList, PublisherDetail=PublisherDetail), [
        pub,
        book,
    ]


@pytest.mark.django_db
@pytest.mark.parametrize("page", ["list", "detail"])
@pytest.mark.parametrize("behavior,status", [("redirect", 302), ("403", 403), ("404", 404)])
def test_anonymous_public_host_denies_disabled_guardian_identity(breadcrumb_world, monkeypatch, page, behavior, status):
    world = breadcrumb_world
    monkeypatch.setattr(guardian_settings, "ANONYMOUS_USER_NAME", None)
    with isolated_routes(public_child_guardian_breadcrumb_routes) as ns:
        monkeypatch.setattr(ns.PublisherDetail, "cv_guardian_anonymous_behavior", behavior)
        state = Mock(return_value=True)
        checker = Mock(wraps=_get_guardian_checker)
        monkeypatch.setattr(ns.PublisherDetail, "cv_action_enabled", state)
        monkeypatch.setattr(guardian_mixins, "_get_guardian_checker", checker)
        client = Client(raise_request_exception=False)
        target_url = reverse(ns.pub.get_router_name("detail"), kwargs={"pk": world.pub.pk})
        assert client.get(target_url).status_code == status
        kwargs = {ns.book.parent.get_pk_name(): world.pub.pk}
        if page == "detail":
            kwargs["pk"] = world.book.pk
        response = client.get(reverse(ns.book.get_router_name(page), kwargs=kwargs))
        assert response.status_code == 200
        trail = response.context["cv_breadcrumb"]
        denied = trail.items[1]
        assert denied.title == "Penguin"
        assert denied.url_name is None
        assert denied.args == ()
        assert denied.kwargs == {}
        assert trail.resolve_items()[1]["url"] is None
        list_url = reverse(ns.pub.get_router_name("list"))
        assert trail.resolve_items()[0]["url"] == list_url
        nav = html.fromstring(response.content).xpath('//nav[@aria-label="breadcrumb"]')[0]
        assert nav.xpath(".//li")[1].text_content().strip() == "Penguin"
        assert not nav.xpath(".//li")[1].xpath(".//a")
        assert target_url not in nav.xpath(".//a/@href")
        assert list_url in nav.xpath(".//a/@href")
        assert ns.PublisherDetail.cv_has_access(AnonymousUser(), world.pub) is False
        assert ns.PublisherList.cv_has_access(AnonymousUser()) is True
        checker.assert_not_called()
        state.assert_not_called()


@pytest.mark.django_db
@pytest.mark.parametrize("granted", [False, True])
def test_anonymous_public_host_uses_configured_guardian_identity(breadcrumb_world, monkeypatch, granted):
    world = breadcrumb_world
    backing_user = User.objects.create_user(username="breadcrumb-anonymous")
    monkeypatch.setattr(guardian_settings, "ANONYMOUS_USER_NAME", backing_user.username)
    if granted:
        assign_perm("view_publisher", backing_user, world.pub)
    with isolated_routes(public_child_guardian_breadcrumb_routes) as ns:
        client = Client()
        target_url = reverse(ns.pub.get_router_name("detail"), kwargs={"pk": world.pub.pk})
        assert client.get(target_url).status_code == 302
        response = client.get(
            reverse(ns.book.get_router_name("list"), kwargs={ns.book.parent.get_pk_name(): world.pub.pk})
        )
        assert response.status_code == 200
        assert response.context["cv_breadcrumb"].resolve_items()[1]["url"] == (target_url if granted else None)
        assert ns.PublisherDetail.cv_has_access(AnonymousUser(), world.pub) is granted


@pytest.mark.django_db
@pytest.mark.parametrize("fallback,granted", [(False, True), (True, False), (True, True)])
def test_anonymous_guardian_global_fallback_precedes_disabled_identity(
    breadcrumb_world, monkeypatch, fallback, granted
):
    world = breadcrumb_world
    monkeypatch.setattr(guardian_settings, "ANONYMOUS_USER_NAME", None)
    with isolated_routes(public_child_guardian_breadcrumb_routes) as ns:
        monkeypatch.setattr(ns.PublisherDetail, "cv_guardian_accept_global_perms", fallback)
        actor = AnonymousUser()
        model_permission = Mock(return_value=granted)
        monkeypatch.setattr(actor, "has_perm", model_permission)
        checker = Mock(wraps=_get_guardian_checker)
        monkeypatch.setattr(guardian_mixins, "_get_guardian_checker", checker)
        assert ns.PublisherDetail.cv_has_access(actor, world.pub) is (fallback and granted)
        if fallback:
            model_permission.assert_called_once_with("app.view_publisher")
        else:
            model_permission.assert_not_called()
        checker.assert_not_called()


@pytest.mark.django_db
@pytest.mark.parametrize("granted", [False, True])
def test_authenticated_guardian_object_check_ignores_disabled_anonymous_identity(
    breadcrumb_world, monkeypatch, granted
):
    world = breadcrumb_world
    monkeypatch.setattr(guardian_settings, "ANONYMOUS_USER_NAME", None)
    if granted:
        assign_perm("view_publisher", world.actor, world.pub)
    with isolated_routes(public_child_guardian_breadcrumb_routes) as ns:
        assert ns.PublisherDetail.cv_has_access(world.actor, world.pub) is granted


@pytest.mark.django_db
def test_anonymous_public_host_follows_guardian_for_missing_configured_identity(breadcrumb_world, monkeypatch):
    world = breadcrumb_world
    monkeypatch.setattr(guardian_settings, "ANONYMOUS_USER_NAME", "missing-breadcrumb-anonymous")
    with isolated_routes(public_child_guardian_breadcrumb_routes) as ns:
        url = reverse(ns.book.get_router_name("list"), kwargs={ns.book.parent.get_pk_name(): world.pub.pk})
        # Guardian 3.5.4 changed a missing anonymous user from an error to a denial.
        try:
            checker = ObjectPermissionChecker(AnonymousUser())
        except User.DoesNotExist:
            with pytest.raises(User.DoesNotExist):
                Client().get(url)
        else:
            assert checker.has_perm("view_publisher", world.pub) is False
            assert ns.PublisherDetail.cv_has_access(AnonymousUser(), world.pub) is False
            response = Client().get(url)
            assert response.status_code == 200
            trail = response.context["cv_breadcrumb"]
            assert trail.items[1].title == "Penguin"
            assert trail.resolve_items()[1]["url"] is None


@pytest.mark.django_db
@pytest.mark.parametrize("hook", ["cv_has_access", "cv_action_enabled"])
def test_anonymous_public_host_propagates_project_hook_errors(breadcrumb_world, monkeypatch, hook):
    world = breadcrumb_world
    monkeypatch.setattr(guardian_settings, "ANONYMOUS_USER_NAME", None)
    with isolated_routes(public_child_guardian_breadcrumb_routes) as ns:
        error = ImproperlyConfigured("anonymous breadcrumb destination rule failed")
        if hook == "cv_action_enabled":
            monkeypatch.setattr(ns.PublisherDetail, "cv_has_access", Mock(return_value=True))
        reached = Mock(side_effect=error)
        monkeypatch.setattr(ns.PublisherDetail, hook, reached)
        url = reverse(ns.book.get_router_name("list"), kwargs={ns.book.parent.get_pk_name(): world.pub.pk})
        with pytest.raises(ImproperlyConfigured) as caught:
            Client().get(url)
        assert caught.value is error
        reached.assert_called_once()
        actor, obj = reached.call_args.args
        assert actor.is_anonymous
        assert obj == world.pub
