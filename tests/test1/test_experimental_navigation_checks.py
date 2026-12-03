"""Navigation checks inspect static metadata without executing application trees."""

import sys
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock

import pytest
from django.core.checks import run_checks
from django.test import override_settings
from django.urls import clear_url_caches
from django.utils.functional import lazy

from crud_views.lib.views import DetailView, ListView
from crud_views.lib.viewset import ViewSet
from crud_views_experimental import navigation as api
from crud_views_experimental.navigation import _integration
from tests.test1.app.models import Publisher
from tests.test1.test_ancestor_authorization import isolated_routes

TREE = "crud_views_experimental/navigation/tree.html"


@pytest.fixture(autouse=True)
def isolated_registry(monkeypatch):
    monkeypatch.setattr(_integration, "_REGISTRY", {})
    with override_settings(CRUD_VIEWS_NAVS={}):
        yield


def declaration(**kwargs):
    return api.Navigation(**{"items": (), "template": TREE, "node_content_template": TREE, **kwargs})


def nav_checks():
    return [
        message
        for message in run_checks(tags=["experimental_navigation"])
        if message.id.startswith("experimental_navigation.")
    ]


def attached_checks(cls):
    return [
        message
        for check in cls.checks()
        for message in check.messages()
        if message.id.startswith("experimental_navigation.")
    ]


def test_settings_check_reads_invalid_override_and_restores_live_mapping():
    assert nav_checks() == []
    with override_settings(CRUD_VIEWS_NAVS=[]):
        errors = nav_checks()
        assert [error.id for error in errors] == ["experimental_navigation.E001"]
        assert "CRUD_VIEWS_NAVS" in errors[0].msg
    assert nav_checks() == []


@pytest.mark.parametrize(
    "mapping",
    [
        None,
        "bad",
        {"": declaration()},
        {3: declaration()},
        {"bad": object()},
        {"bad": "no_dot"},
        {"bad": ".attribute"},
        {"bad": "module."},
    ],
)
def test_malformed_setting_shapes_are_actionable_without_loading_values(mapping):
    with override_settings(CRUD_VIEWS_NAVS=mapping):
        errors = nav_checks()
    assert errors
    assert all(error.id == "experimental_navigation.E001" for error in errors)


@pytest.mark.django_db
def test_checks_never_execute_providers_hooks_labels_iterables_or_queries(monkeypatch, django_assert_num_queries):
    from crud_views.lib import link_access

    forbidden = Mock(side_effect=AssertionError("static check executed application code"))
    monkeypatch.setattr(link_access, "check_link_access", forbidden)
    text = lazy(forbidden, str)()

    def provider(context):
        return forbidden(context)

    def hook(context, node):
        return forbidden(context, node)

    def iterable():
        forbidden()
        yield api.NavNode(id="never", label="Never", url="/never/")

    queryset = Publisher.objects.all()
    navs = {
        "dynamic": declaration(items=provider, label=text),
        "children": declaration(items=[api.NavNode(id="group", label=text, children=provider, metadata_hook=hook)]),
        "generator": declaration(items=iterable()),
        "queryset": declaration(items=queryset),
        "unused-dotted": "must_never_import_navigation.declaration",
    }
    with override_settings(CRUD_VIEWS_NAVS=navs), django_assert_num_queries(0):
        assert nav_checks() == []
    assert queryset._result_cache is None
    assert "must_never_import_navigation" not in sys.modules
    forbidden.assert_not_called()


@pytest.mark.parametrize(
    "case",
    [
        "item-type",
        "items-type",
        "id",
        "duplicate",
        "cycle",
        "provider-signature",
        "children-signature",
        "hook-signature",
        "hook-type",
        "boolean",
    ],
)
def test_static_tree_shape_ids_cycles_and_callable_signatures(case):
    node = api.NavNode(id="root", label="Root", url="/root/")
    nav = declaration(items=[node])
    if case == "item-type":
        nav.items = [object()]
    elif case == "items-type":
        nav.items = 42
    elif case == "id":
        node.id = ""
    elif case == "duplicate":
        node.children = [api.NavNode(id="root", label="Duplicate", url="/duplicate/")]
    elif case == "cycle":
        node.children = [node]
    elif case == "provider-signature":
        nav.items = lambda: ()
    elif case == "children-signature":
        node.children = lambda context, required: ()
    elif case == "hook-signature":
        node.metadata_hook = lambda context: {}
    elif case == "hook-type":
        node.metadata_hook = {}
    elif case == "boolean":
        nav.hide_denied_branches = "yes"
    api.register_navigation("broken-tree", nav)
    errors = nav_checks()
    assert errors
    assert all(error.id == "experimental_navigation.E001" for error in errors)
    assert all("broken-tree" in error.msg for error in errors)


@pytest.mark.parametrize("field", ["template", "node_content_template"])
@pytest.mark.parametrize("value", ["missing/navigation.html", None, 17])
def test_template_existence_and_shape(field, value):
    api.register_navigation("template", declaration(**{field: value}))
    errors = nav_checks()
    assert [message.id for message in errors] == ["experimental_navigation.E004"]
    assert field in errors[0].msg


@pytest.mark.parametrize(
    "fields",
    [
        {"viewset": "missing", "key": "detail", "url": "/mixed/"},
        {"viewset": "missing", "key": "detail"},
        {"viewset": "missing"},
        {"url_name": "route", "url_args": [1], "url_kwargs": {"pk": 1}},
        {"url_name": "route", "url_args": "not-a-sequence"},
        {"url_name": "route", "url_kwargs": []},
        {"url_name": ""},
        {"url": "javascript:alert(1)"},
        {"url": "/help/", "permission": 3},
        {"url": "/help/", "known_ancestors": Publisher.objects.all()},
    ],
)
def test_static_destination_and_coordinate_forms(fields):
    api.register_navigation("target", declaration(items=[api.NavNode(id="target", label="Target", **fields)]))
    errors = nav_checks()
    assert errors
    assert all(error.id == "experimental_navigation.E002" for error in errors)


@pytest.mark.django_db
@pytest.mark.parametrize("case", ["missing-key", "post-only", "no-get", "no-object", "collection-object"])
def test_registered_target_form_without_access_or_coordinate_queries(case, django_assert_num_queries):
    def build(suffix):
        vs = ViewSet(model=Publisher, name=f"checktarget{suffix}")

        class Detail(DetailView):
            cv_viewset = vs

        class List(ListView):
            cv_viewset = vs

        return SimpleNamespace(vs=vs, detail=Detail, list=List), [vs]

    with isolated_routes(build) as routes:
        key = "missing" if case == "missing-key" else "list" if case == "collection-object" else "detail"
        node = api.NavNode(
            id="target",
            label="Target",
            viewset=routes.vs,
            key=key,
            obj=None if case == "no-object" else Publisher(pk=1, name="Explicit"),
        )
        if case == "post-only":
            routes.detail.http_method_names = ["post"]
        elif case == "no-get":
            routes.detail.get = None
        api.register_navigation("target", declaration(items=[node]))
        with django_assert_num_queries(0):
            errors = nav_checks()
        assert [message.id for message in errors] == ["experimental_navigation.E002"]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "case",
    [
        "outside",
        "owner-list",
        "unknown-owner",
        "owner-type",
        "mapping",
        "value",
        "name",
        "missing-reference",
        "valid",
        "dotted",
    ],
)
def test_cooperative_attachment_checks(case, django_assert_num_queries):
    from crud_views.checks import _url_configuration_loaded

    def build(suffix):
        owner = ViewSet(model=Publisher, name=f"checkowner{suffix}")
        current = ViewSet(model=Publisher, name=f"checkoutside{suffix}") if case == "outside" else owner
        nav = declaration(viewset="missing" if case == "unknown-owner" else 123 if case == "owner-type" else owner)
        mapping = {"local": nav}
        if case == "mapping":
            mapping = []
        elif case == "value":
            mapping = {"local": 42}
        elif case == "name":
            mapping = {"": nav}
        elif case == "missing-reference":
            mapping = {"local": "missing"}
        elif case == "dotted":
            mapping = {"local": "dotted"}
        view = type(
            "Attached",
            (api.CrudViewNavigationMixin, ListView if case == "owner-list" else DetailView),
            {"cv_viewset": current, "cv_navigations": mapping, "cv_modal_size": "invalid"},
        )
        return view, [owner] if current is owner else [owner, current]

    with isolated_routes(build) as cls, override_settings(CRUD_VIEWS_NAVS={"dotted": "must_not_import.declaration"}):
        assert _url_configuration_loaded()
        with django_assert_num_queries(0):
            errors = attached_checks(cls)
            all_messages = [message for check in cls.checks() for message in check.messages()]
        if case in {"valid", "dotted"}:
            assert errors == []
        else:
            expected = "E003" if case in {"outside", "owner-list", "unknown-owner", "owner-type"} else "E001"
            assert [message.id for message in errors] == [f"experimental_navigation.{expected}"]
            assert "Attached" in errors[0].msg
        assert any("cv_modal_size" in message.msg for message in all_messages)
        assert "must_not_import" not in sys.modules


def test_static_target_checks_defer_without_url_readiness(monkeypatch):
    from django.urls import URLResolver
    from django.urls.resolvers import RoutePattern

    root = URLResolver(RoutePattern(""), "must_not_import_urls")
    monkeypatch.setattr("django.urls.get_resolver", lambda *args: root)
    nav = declaration(items=[api.NavNode(id="forward", label="Forward", viewset="later", key="detail")])

    class Parent:
        @classmethod
        def checks(cls):
            return ()

    class Attached(api.CrudViewNavigationMixin, Parent):
        cv_navigations = {"local": nav}

    assert attached_checks(Attached) == []
    assert "urlconf_module" not in root.__dict__
    assert "must_not_import_urls" not in sys.modules


def test_check_does_not_retry_failed_url_import_during_live_registry_iteration(tmp_path, monkeypatch):
    control = ModuleType("navigation_check_control")
    control.attempts = 0
    monkeypatch.setitem(sys.modules, control.__name__, control)
    monkeypatch.syspath_prepend(str(tmp_path))
    (tmp_path / "navigation_failed_urls.py").write_text(
        "import navigation_check_control as control\ncontrol.attempts += 1\nraise RuntimeError('incomplete URLs')\n"
    )
    api.register_navigation(
        "forward", declaration(items=[api.NavNode(id="forward", label="Forward", viewset="later", key="detail")])
    )
    try:
        with override_settings(ROOT_URLCONF="navigation_failed_urls"):
            clear_url_caches()
            assert nav_checks() == []
            assert control.attempts == 1
    finally:
        clear_url_caches()
