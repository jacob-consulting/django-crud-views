"""Explicit navigation coordinates, destination-owned checks and ordinary URLs."""

import json
from collections import Counter
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock
from urllib.parse import quote
from uuid import uuid4

import pytest
from django.contrib.auth.models import AnonymousUser, User
from django.core.exceptions import ImproperlyConfigured
from django.db import connection
from django.http import HttpResponse
from django.test import RequestFactory, override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import NoReverseMatch, get_script_prefix, include, path, resolve, reverse, set_script_prefix
from django.utils.safestring import mark_safe
from lxml import html

from crud_views.lib import link_access
from crud_views.lib.resource import ResourceViewMixin
from crud_views.lib.views import CardListView, DetailView, DetailViewPermissionRequired, ListView
from crud_views.lib.viewset import ParentViewSet, ViewSet
from crud_views_experimental.navigation import Navigation, NavigationContext, NavNode
from crud_views_guardian.lib.views import GuardianDetailViewPermissionRequired, GuardianListViewPermissionRequired
from crud_views_guardian.lib.viewset import GuardianViewSet
from tests.test1.app.models import Author, Book, BookNote, Publisher, PublisherProxy
from tests.test1.test_ancestor_authorization import _user, isolated_routes
from tests.test1.test_ancestor_resources import TopFile
from tests.test1.test_guardian_checker_costs import list_sql_category
from tests.test1.test_navbar_costs import cache_conditions


def context(*, user=None, url="/elsewhere/", view=None):
    request = RequestFactory().get(url)
    request.user = user if user is not None else User(is_active=True, is_superuser=True)
    request.resolver_match = None
    return NavigationContext(request=request, view=view)


def resolved(node, ctx=None):
    return Navigation(items=[node]).resolve(ctx or context(), name="access").to_data()


@pytest.fixture
def routes(db):
    def build(suffix):
        publisher = ViewSet(model=Publisher, name=f"navpub{suffix}", pk_name="publisher_id")
        proxy = ViewSet(model=PublisherProxy, name=f"navproxy{suffix}")
        author = ViewSet(model=Author, name=f"navauthor{suffix}")
        book = ViewSet(
            model=Book,
            name=f"navbook{suffix}",
            parent=ParentViewSet(name=publisher.name, attribute="publisher", pk_name="publisher_pk"),
        )
        note = ViewSet(
            model=BookNote,
            name=f"navnote{suffix}",
            parent=ParentViewSet(name=book.name, attribute="book", pk_name="book_pk"),
        )
        resource = ViewSet(
            model=TopFile,
            name=f"navresource{suffix}",
            parent=ParentViewSet(name=note.name, pk_name="note_pk"),
        )
        proxy_book = ViewSet(
            model=Book,
            name=f"navproxybook{suffix}",
            parent=ParentViewSet(name=proxy.name, attribute="publisher"),
        )
        card = ViewSet(model=Publisher, name=f"navcard{suffix}")
        guardian = GuardianViewSet(model=Publisher, name=f"navguardian{suffix}")
        for vs in (publisher, proxy, author, book, note, proxy_book):
            type("Detail", (DetailViewPermissionRequired,), {"cv_viewset": vs, "cv_context_actions": []})
            type("List", (ListView,), {"cv_viewset": vs, "cv_context_actions": [], "cv_list_actions": []})
        type("ResourceDetail", (ResourceViewMixin, DetailView), {"cv_viewset": resource})
        type("Card", (CardListView,), {"cv_viewset": card})
        type("GuardianList", (GuardianListViewPermissionRequired,), {"cv_viewset": guardian})
        custom = type("Custom", (publisher.get_view_class("detail"),), {"cv_path": "custom"})
        publisher.register_view_class("inspect", custom)
        post = type(
            "PostOnly", (DetailView,), {"cv_viewset": publisher, "cv_key": "post", "http_method_names": ["post"]}
        )
        ns = SimpleNamespace(
            publisher=publisher,
            proxy=proxy,
            author=author,
            book=book,
            note=note,
            resource=resource,
            proxy_book=proxy_book,
            card=card,
            guardian=guardian,
            custom=custom,
            post=post,
        )
        routed = [publisher, proxy, author, book, note, resource, proxy_book, card, guardian]
        for vs in routed:
            # Separate vocabulary setup from measured destination/object work.
            _ = vs.permissions
        return ns, routed

    with isolated_routes(build) as ns:
        yield ns


@pytest.mark.parametrize("source", ["node", "target", "both"])
def test_conflicting_own_coordinate_is_rejected(routes, monkeypatch, source):
    target = routes.publisher.get_view_class("detail")
    if source in {"target", "both"}:
        monkeypatch.setattr(target, "cv_get_url_extra_kwargs", lambda: {"publisher_id": 99})
    extras = {"publisher_id": 99 if source == "node" else 7} if source in {"node", "both"} else None
    with pytest.raises(ImproperlyConfigured, match=r"access.*entry.*publisher_id"):
        resolved(NavNode(id="entry", viewset=routes.publisher, key="detail", obj=Publisher(pk=7), url_kwargs=extras))


@pytest.mark.parametrize("kind", ["int", "uuid", "custom", "card", "collection", "proxy", "three-ancestors"])
def test_explicit_coordinates_no_relationship_reads(routes, kind, monkeypatch):
    publisher = Publisher(pk=3, name="Publisher")
    book = Book(pk=5, title="Book", publisher_id=3)
    note = BookNote(pk=9, note="Note", book_id=5)
    author = Author(pk=uuid4(), first_name="Author")
    cases = {
        "int": (routes.publisher, "detail", publisher, (), {"publisher_id": 3}),
        "uuid": (routes.author, "detail", author, (), {"pk": author.pk}),
        "custom": (routes.publisher, "inspect", publisher, (), {"publisher_id": 3}),
        "card": (routes.card, "list", None, (), {}),
        "collection": (routes.book, "list", None, (publisher,), {"publisher_pk": 3}),
        "proxy": (
            routes.proxy_book,
            "detail",
            book,
            (publisher,),
            {routes.proxy_book.parent.get_pk_name(): 3, "pk": 5},
        ),
        "three-ancestors": (
            routes.resource,
            "detail",
            TopFile(key="leaf"),
            (note, book, publisher),
            {"pk": "leaf", "note_pk": 9, "book_pk": 5, "publisher_pk": 3},
        ),
    }
    vs, key, obj, known, kwargs = cases[kind]
    checker = Mock(wraps=link_access.check_link_access)
    monkeypatch.setattr(link_access, "check_link_access", checker)
    expected = reverse(vs.get_router_name(key), kwargs=kwargs)
    with CaptureQueriesContext(connection) as queries:
        result = resolved(NavNode(id="entry", label="Entry", viewset=vs, key=key, obj=obj, known_ancestors=known))
    assert result[0]["url"] == expected
    assert len(queries) == 0
    assert not book._state.fields_cache
    assert not note._state.fields_cache
    assert checker.call_count == 1
    assert checker.call_args.args[0] is vs.get_view_class(key)
    assert checker.call_args.kwargs == {"obj": obj, "known_ancestors": known}


def test_missing_immediate_parent_denies_before_state_or_reverse(routes, monkeypatch):
    target = routes.book.get_view_class("detail")
    state = Mock(side_effect=AssertionError("state reached"))
    extras = Mock(side_effect=AssertionError("reversal reached"))
    monkeypatch.setattr(target, "cv_action_enabled", state)
    monkeypatch.setattr(target, "cv_get_url_extra_kwargs", extras)
    assert resolved(NavNode(id="entry", viewset=routes.book, key="detail", obj=Book(pk=4))) == []
    state.assert_not_called()
    extras.assert_not_called()


def test_missing_higher_coordinate_does_not_use_request_kwargs(routes):
    ctx = context(view=SimpleNamespace(kwargs={"publisher_pk": 3}))
    node = NavNode(id="entry", viewset=routes.note, key="detail", obj=BookNote(pk=9), known_ancestors=(Book(pk=5),))
    with pytest.raises(ImproperlyConfigured, match="publisher_pk"):
        resolved(node, ctx)


def test_explicit_missing_higher_coordinate_and_identical_extras(routes, monkeypatch):
    extras = {"publisher_pk": 3, "book_pk": "5"}
    target = routes.note.get_view_class("detail")
    monkeypatch.setattr(target, "cv_get_url_extra_kwargs", lambda: extras)
    result = resolved(
        NavNode(
            id="entry",
            label="Note",
            viewset=routes.note,
            key="detail",
            obj=BookNote(pk=9),
            known_ancestors=(Book(pk=5), None),
            url_kwargs={"publisher_pk": "3"},
        )
    )
    assert result[0]["url"] == reverse(
        routes.note.get_router_name("detail"), kwargs={"pk": 9, "book_pk": 5, "publisher_pk": 3}
    )
    assert extras == {"publisher_pk": 3, "book_pk": "5"}


def test_conflicting_ancestor_coordinate(routes):
    node = NavNode(
        id="entry",
        viewset=routes.book,
        key="list",
        known_ancestors=(Publisher(pk=3),),
        url_kwargs={"publisher_pk": 4},
    )
    with pytest.raises(ImproperlyConfigured, match="publisher_pk"):
        resolved(node)


@pytest.mark.parametrize(
    "kind",
    [
        "post-only",
        "non-callable-get",
        "unregistered",
        "wrong-own-object",
        "unexpected-own-object",
        "wrong-ancestor",
        "ancestor-generator",
    ],
)
def test_invalid_crud_destinations_fail_visibly(routes, monkeypatch, kind):
    kwargs = {"id": "entry", "viewset": routes.publisher, "key": "detail", "obj": Publisher(pk=3)}
    if kind == "post-only":
        kwargs["key"] = "post"
    elif kind == "non-callable-get":
        monkeypatch.setattr(routes.publisher.get_view_class("detail"), "get", None)
    elif kind == "unregistered":
        kwargs["key"] = "missing"
    elif kind == "wrong-own-object":
        kwargs["obj"] = Book(pk=3)
    elif kind == "unexpected-own-object":
        kwargs["key"] = "list"
    else:
        kwargs.update(
            viewset=routes.book,
            obj=Book(pk=3),
            known_ancestors=(Book(pk=4),) if kind == "wrong-ancestor" else iter([Publisher(pk=3)]),
        )
    with pytest.raises(ImproperlyConfigured, match=r"access.*entry"):
        resolved(NavNode(**kwargs))


@pytest.mark.django_db
def test_permission_denial_precedes_state_and_denied_destination_request(routes, client, monkeypatch):
    actor = _user("navigation-denied")
    publisher = Publisher.objects.create(name="Publisher")
    state = Mock(return_value=True)
    monkeypatch.setattr(routes.publisher.get_view_class("detail"), "cv_action_enabled", state)
    node = NavNode(id="entry", viewset=routes.publisher, key="detail", obj=publisher)
    assert resolved(node, context(user=actor)) == []
    state.assert_not_called()
    client.force_login(actor)
    assert (
        client.get(
            reverse(routes.publisher.get_router_name("detail"), kwargs={"publisher_id": publisher.pk})
        ).status_code
        == 403
    )
    state.assert_not_called()


@pytest.mark.django_db
def test_supplied_objects_do_not_authorize_mismatched_destination(routes, client):
    actor = _user("navigation-membership", (Publisher, "view"), (Book, "view"))
    owner = Publisher.objects.create(name="Owner")
    wrong = Publisher.objects.create(name="Other")
    book = Book.objects.create(title="Owned", publisher=owner)
    data = resolved(
        NavNode(id="entry", viewset=routes.book, key="detail", obj=book, known_ancestors=(wrong,)), context(user=actor)
    )
    assert data[0]["url"]
    client.force_login(actor)
    assert client.get(data[0]["url"]).status_code == 404


@pytest.mark.django_db
@pytest.mark.parametrize("anonymous_name", [None, "AnonymousUser"])
def test_guardian_anonymous_top_level_list_preserves_checker_result(routes, anonymous_name):
    actor = AnonymousUser()
    target = routes.guardian.get_view_class("list")
    with override_settings(ANONYMOUS_USER_NAME=anonymous_name):
        expected = link_access.check_link_access(target, actor)
        result = resolved(NavNode(id="entry", viewset=routes.guardian, key="list"), context(user=actor))
    assert bool(result) is bool(expected)
    assert expected is link_access.LinkAccess.ALLOWED


def test_provider_checker_and_reversal_errors_propagate(routes, monkeypatch):
    error = RuntimeError("provider failed")

    def provider(ctx):
        raise error

    navigation = Navigation(items=provider)
    ctx = context()
    with pytest.raises(RuntimeError) as raised:
        navigation.resolve(ctx, name="failing")
    assert raised.value is error
    assert any("failing" in note for note in error.__notes__)
    node = NavNode(id="entry", viewset=routes.publisher, key="detail", obj=Publisher(pk=3))
    with monkeypatch.context() as patch:
        patch.setattr(link_access, "check_link_access", Mock(side_effect=error))
        with pytest.raises(RuntimeError) as raised:
            resolved(node)
        assert raised.value is error
    node.url_kwargs = {"unexpected": 4}
    with pytest.raises(NoReverseMatch):
        resolved(node)


def test_namespaced_crud_preserves_selected_key_and_extra_kwargs(routes, monkeypatch):
    target = routes.custom
    extra = {"section": "summary"}
    monkeypatch.setattr(target, "cv_get_url_extra_kwargs", lambda: extra)
    monkeypatch.setattr(routes.publisher, "app", "reports")
    patterns = [
        path("publishers/<int:publisher_id>/<slug:section>/", target.as_view(), name=f"{routes.publisher.name}-inspect")
    ]
    module = ModuleType("navigation_namespaced_crud")
    module.urlpatterns = [path("reports/", include((patterns, "reports"), namespace="reports"))]
    with override_settings(ROOT_URLCONF=module):
        data = resolved(
            NavNode(
                id="entry",
                viewset=routes.publisher.name,
                key="inspect",
                obj=Publisher(pk=3),
                url_kwargs={"section": "summary"},
            )
        )
        assert data[0]["url"] == "/reports/publishers/3/summary/"
        assert resolve(data[0]["url"]).func.view_class is target
        with pytest.raises(ImproperlyConfigured, match="section"):
            resolved(
                NavNode(
                    id="entry",
                    viewset=routes.publisher,
                    key="inspect",
                    obj=Publisher(pk=3),
                    url_kwargs={"section": "other"},
                )
            )
    assert extra == {"section": "summary"}


def test_state_denied_target_has_no_fallback_or_reversal(routes, monkeypatch):
    state = Mock(return_value=False)
    extra = Mock(side_effect=AssertionError("denied destination reversed"))
    monkeypatch.setattr(routes.custom, "cv_action_enabled", state)
    monkeypatch.setattr(routes.custom, "cv_get_url_extra_kwargs", extra)
    obj = Publisher(pk=3)
    ctx = context()
    assert resolved(NavNode(id="entry", viewset=routes.publisher, key="inspect", obj=obj), ctx) == []
    state.assert_called_once_with(ctx.request.user, obj)
    extra.assert_not_called()


def test_safe_labels_are_plain_and_export_is_independent(routes):
    label = mark_safe("<b>Publisher</b>")
    node = NavNode(id="entry", label=label, viewset=routes.publisher, key="detail", obj=Publisher(pk=3))
    result = Navigation(items=[node], template="crud_views_experimental/navigation/tree.html").resolve(context())
    assert type(result.nodes[0].label) is str
    assert "&lt;b&gt;Publisher&lt;/b&gt;" in result.render()
    data = result.to_data()
    data[0]["children"].append({"label": "changed"})
    assert result.to_data()[0]["children"] == []


def _ok(request, **kwargs):
    return HttpResponse("ok")


@pytest.fixture
def script_prefix(request):
    original = get_script_prefix()
    set_script_prefix(request.param)
    try:
        yield request.param
    finally:
        set_script_prefix(original)


@pytest.mark.parametrize("script_prefix", ["/", "/mounted/", "/café space/%2F/"], indirect=True)
@pytest.mark.parametrize("current", ["same", "other-object", "other-action"])
def test_crud_urls_under_script_prefix_keep_exact_current_page(routes, script_prefix, current):
    vs = routes.publisher
    key = "list" if current == "other-action" else "detail"
    kwargs = {} if key == "list" else {"publisher_id": 8 if current == "other-object" else 7}
    current_url = reverse(vs.get_router_name(key), kwargs=kwargs)
    path_info = current_url.removeprefix(quote(script_prefix[:-1]))
    ctx = context(url=path_info)
    ctx.request.resolver_match = resolve(path_info)
    node = NavNode(id="entry", label="Publisher", viewset=vs, key="detail", obj=Publisher(pk=7))
    result = Navigation(items=[node]).resolve(ctx)
    expected = reverse(vs.get_router_name("detail"), kwargs={"publisher_id": 7})
    assert expected.startswith(quote(script_prefix))
    assert result.to_data()[0]["url"] == expected
    assert result.nodes[0].current_page is (current == "same")
    anchor = html.fromstring(result.render()).xpath("//a")[0]
    assert anchor.get("href") == expected
    assert (anchor.get("aria-current") == "page") is (current == "same")


@pytest.fixture
def ordinary_routes():
    patterns = [
        path("help/", _ok, name="help"),
        path("help/faq/", _ok, name="faq"),
        path("items/<int:pk>/", _ok, name="item"),
        path("authors/<uuid:pk>/", _ok, name="author"),
        path("labels/<str:label>/", _ok, name="label"),
    ]
    module = ModuleType("navigation_ordinary_routes")
    module.urlpatterns = [
        path("one/", include((patterns, "one"), namespace="one")),
        path("two/", include((patterns, "two"), namespace="two")),
    ]
    with override_settings(ROOT_URLCONF=module):
        yield


@pytest.mark.parametrize(
    "kind",
    [
        "exact",
        "string-int",
        "uuid",
        "percent-argument",
        "different-argument",
        "different-namespace",
        "descendant",
        "no-match",
    ],
)
@pytest.mark.parametrize("script_prefix", ["/", "/mounted/", "/café space/%2F/"], indirect=True)
def test_named_urls_match_exact_normalized_route(ordinary_routes, kind, script_prefix):
    url_name, kwargs, current = "one:item", {"pk": "7"}, "/one/items/7/"
    if kind == "uuid":
        pk = uuid4()
        url_name, kwargs, current = "one:author", {"pk": str(pk)}, f"/one/authors/{pk}/"
    elif kind == "percent-argument":
        url_name, kwargs, current = "one:label", {"label": "café%2F"}, "/one/labels/café%2F/"
    elif kind == "different-argument":
        current = "/one/items/8/"
    elif kind == "different-namespace":
        current = "/two/items/7/"
    elif kind == "descendant":
        url_name, kwargs, current = "one:help", {}, "/one/help/faq/"
    ctx = context(url=current)
    if kind != "no-match":
        ctx.request.resolver_match = resolve(current)
    node = NavNode(id="entry", label="Entry", url_name=url_name, url_kwargs=kwargs)
    result = Navigation(items=[node]).resolve(ctx)
    item = result.to_data()[0]
    assert item["active"] is (kind in {"exact", "string-int", "uuid", "percent-argument"})
    assert item["current_page"] is item["active"]
    assert item["url"] == reverse(url_name, kwargs=kwargs)
    assert item["url"].startswith(quote(script_prefix))
    anchor = html.fromstring(result.render()).xpath("//a")[0]
    assert anchor.get("href") == item["url"]
    assert (anchor.get("aria-current") == "page") is item["current_page"]


@pytest.mark.parametrize("script_prefix", ["/", "/mounted/", "/café space/%2F/"], indirect=True)
def test_named_positional_args_and_optional_permission(ordinary_routes, script_prefix):
    actor = Mock()
    actor.has_perm.return_value = True
    ctx = context(user=actor, url="/one/items/7/")
    ctx.request.resolver_match = resolve(ctx.request.path)
    node = NavNode(id="entry", label="Item", url_name="one:item", url_args=["7"], permission="app.view_book")
    assert resolved(node, ctx)[0]["active"] is True
    actor.has_perm.assert_called_once_with("app.view_book")
    actor.has_perm.return_value = False
    assert resolved(node, ctx) == []


@pytest.mark.parametrize(
    "url,expected",
    [
        ("/help/", True),
        ("/help/?tab=2#notes", True),
        ("/help/faq/", False),
        ("https://example.com/help/", False),
        ("http://example.com/help/", False),
    ],
)
def test_literal_urls_use_exact_local_path_only(url, expected):
    item = resolved(NavNode(id="entry", label="Help", url=url), context(url="/help/"))[0]
    assert item["active"] is item["current_page"] is expected
    assert item["url"] == url


@pytest.mark.parametrize(
    "url",
    [
        "javascript:alert(1)",
        "data:text/html,test",
        "//example.com/",
        "/\\evil/",
        "https://example.com/\nother",
        "help/",
        "ftp://example.com/",
        "https:///missing-host",
        " /help/",
        "/help/\x7f",
        "/help/\x85",
    ],
)
def test_unsafe_literal_urls_rejected(url):
    with pytest.raises(ImproperlyConfigured, match=r"access.*entry"):
        resolved(NavNode(id="entry", label="Unsafe", url=url))


@pytest.mark.parametrize(
    "kwargs",
    [
        {"url": "/a/", "url_name": "one:help"},
        {"url_name": "one:item", "url_args": [7], "url_kwargs": {"pk": 7}},
        {"url": "/a/", "key": "detail"},
        {"viewset": "missing", "key": "detail", "url": "/a/"},
        {"url": "/a/", "obj": Publisher(pk=3)},
        {"url": "/a/", "known_ancestors": (Publisher(pk=3),)},
        {"url": "/a/", "url_kwargs": {"pk": 3}},
    ],
)
def test_contradictory_declarations_rejected(kwargs):
    with pytest.raises(ImproperlyConfigured, match=r"access.*entry"):
        resolved(NavNode(id="entry", label="Entry", **kwargs))


def guardian_diagnostic_routes(suffix):
    vs = GuardianViewSet(model=Publisher, name=f"navdiagnostic{suffix}")

    class Detail(GuardianDetailViewPermissionRequired):
        cv_viewset = vs
        cv_context_actions = []

    class Preview(GuardianDetailViewPermissionRequired):
        cv_viewset = vs
        cv_key = "preview"
        cv_path = "preview"
        cv_permission = "view"
        cv_context_actions = []

    return SimpleNamespace(vs=vs, detail=Detail, preview=Preview), [vs]


@pytest.mark.django_db
@pytest.mark.parametrize("vocabulary", ["cold", "warm"])
@pytest.mark.parametrize("actor_cache", ["cold", "warm"])
def test_diagnostics_guardian_reuses_grants_but_rechecks_destinations(
    vocabulary, actor_cache, settings, monkeypatch, record_property
):
    settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = "comment"
    with isolated_routes(guardian_diagnostic_routes) as ns:
        publisher = Publisher.objects.create(name="Measured publisher")
        actor = _user("navigation-grants")
        ns.vs.assign_perm("view", actor, publisher)
        ctx = context(user=actor)
        calls = []
        enabled = {"value": True}

        def state(user, obj):
            assert user is actor
            assert obj is publisher
            calls.append("state")
            return enabled["value"]

        def hook(context, node):
            calls.append("metadata")
            with connection.cursor() as cursor:
                cursor.execute("SELECT %s", ["private-hook-value"])
            return {"kept": True}

        def provider(context):
            calls.append("provider")
            for key in ("detail", "preview"):
                yield NavNode(id=key, viewset=ns.vs, key=key, obj=publisher, metadata_hook=hook)

        monkeypatch.setattr(ns.detail, "cv_action_enabled", state)
        monkeypatch.setattr(ns.preview, "cv_action_enabled", state)
        checks = Mock(wraps=link_access.check_link_access)
        monkeypatch.setattr(link_access, "check_link_access", checks)
        navigation = Navigation(items=provider)
        with cache_conditions([ns.vs], actor, vocabulary=vocabulary, actor_cache=actor_cache):
            assert not hasattr(actor, "_cv_guardian_checker")
            with CaptureQueriesContext(connection) as first_queries:
                first = navigation.resolve(ctx, name="guardian")
            checker = actor._cv_guardian_checker
            first_categories = dict(Counter(list_sql_category(row["sql"]) for row in first_queries))
            assert first_categories.get("checker_user_grants", 0) == 1
            assert first_categories.get("checker_group_grants", 0) == 1
            assert first_categories.get("content_type", 0) == (1 if vocabulary == "cold" else 0)
            assert first_categories.get("model_or_vocabulary_permissions", 0) == (1 if vocabulary == "cold" else 0)
            assert first_categories.get("other", 0) == 2  # Two deliberately querying metadata hooks.
            assert first_categories.get("list_filter", 0) == 0  # No Publisher fetch just to reverse.
            assert len(first_queries) == (6 if vocabulary == "cold" else 4)
            assert first.diagnostics["build"]["queries"] == len(first_queries)
            assert calls == ["provider", "state", "metadata", "state", "metadata"]
            assert checks.call_count == 2
            assert all(call.args[1] is actor and call.kwargs["obj"] is publisher for call in checks.call_args_list)
            calls.clear()
            checks.reset_mock()
            with CaptureQueriesContext(connection) as consumption:
                first.render()
                first.to_data()
                first.render()
            assert len(consumption) == 0
            assert calls == []
            assert checks.call_count == 0
            with CaptureQueriesContext(connection) as second_queries:
                second = navigation.resolve(ctx, name="guardian-again")
            assert second.to_data() == first.to_data()
            assert actor._cv_guardian_checker is checker
            assert len(second_queries) == 2
            assert calls == ["provider", "state", "metadata", "state", "metadata"]
            assert checks.call_count == 2
            calls.clear()
            enabled["value"] = False
            with CaptureQueriesContext(connection) as state_denial:
                assert navigation.resolve(ctx).to_data() == []
            assert len(state_denial) == 0
            assert calls == ["provider", "state", "state"]
            calls.clear()
            actor.is_active = False
            with CaptureQueriesContext(connection) as inactive_denial:
                assert navigation.resolve(ctx).to_data() == []
            assert len(inactive_denial) == 0
            assert calls == ["provider"]
            assert checks.call_count == 6
            assert actor._cv_guardian_checker is checker
            record_property(
                "navigation_costs",
                json.dumps(
                    {
                        "vocabulary": vocabulary,
                        "actor_cache": actor_cache,
                        "first_queries": len(first_queries),
                        "first_categories": first_categories,
                        "second_queries": len(second_queries),
                        "second_hook_queries": 2,
                        "consumption_queries": 0,
                        "reversal_domain_queries": 0,
                        "state_denial_queries": 0,
                        "inactive_denial_queries": 0,
                    },
                    sort_keys=True,
                ),
            )


@pytest.mark.django_db
def test_diagnostics_guardian_permission_denial_precedes_state_and_real_get(client, monkeypatch, settings):
    settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = "both"
    with isolated_routes(guardian_diagnostic_routes) as ns:
        publisher = Publisher.objects.create(name="Denied publisher")
        actor = _user("navigation-no-grants")
        state = Mock(side_effect=AssertionError("denied state evaluated"))
        monkeypatch.setattr(ns.detail, "cv_action_enabled", state)
        result = Navigation(items=[NavNode(id="denied", viewset=ns.vs, key="detail", obj=publisher)]).resolve(
            context(user=actor)
        )
        assert result.to_data() == []
        assert result.render() == ""
        state.assert_not_called()
        client.force_login(actor)
        assert client.get(reverse(ns.vs.get_router_name("detail"), kwargs={"pk": publisher.pk})).status_code == 403
        state.assert_not_called()


@pytest.mark.django_db
@pytest.mark.parametrize("anonymous_name", [None, "AnonymousUser"])
def test_diagnostics_guardian_anonymous_link_does_not_bypass_request_gate(routes, client, settings, anonymous_name):
    settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = "comment"
    settings.ANONYMOUS_USER_NAME = anonymous_name
    result = Navigation(items=[NavNode(id="list", viewset=routes.guardian, key="list")]).resolve(
        context(user=AnonymousUser())
    )
    data = result.to_data()
    assert len(data) == 1
    assert data[0]["url"] == reverse(routes.guardian.get_router_name("list"))
    response = client.get(data[0]["url"])
    assert response.status_code == 302
    assert "next=" in response.url
