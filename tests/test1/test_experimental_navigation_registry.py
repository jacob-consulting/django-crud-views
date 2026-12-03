"""Explicit name lookup, inert attachment and loaded owner context."""

import os
import subprocess
import sys
import textwrap
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.http import HttpResponse
from django.template import Context, Template
from django.test import override_settings

from crud_views_experimental import navigation as api


def test_registry_named_override_and_restore():
    assert callable(getattr(api, "register_navigation", None)), "Named declarations need a registration API"
    first = api.Navigation(items=())
    second = api.Navigation(items=())
    from crud_views_experimental.navigation import _integration

    snapshot = dict(_integration._REGISTRY)
    try:
        api.register_navigation("registry-test", first)
        api.register_navigation("registry-test", first)
        assert api.get_navigation("registry-test") is first
        with pytest.raises(ImproperlyConfigured, match="already registered"):
            api.register_navigation("registry-test", second)
        with override_settings(CRUD_VIEWS_NAVS={"registry-test": second}):
            assert api.get_navigation("registry-test") is second
        assert api.get_navigation("registry-test") is first
    finally:
        _integration._REGISTRY.clear()
        _integration._REGISTRY.update(snapshot)


@pytest.fixture
def registry(monkeypatch):
    from crud_views_experimental.navigation import _integration

    monkeypatch.setattr(_integration, "_REGISTRY", {})
    with override_settings(CRUD_VIEWS_NAVS={}):
        yield


@pytest.mark.parametrize("name", ["", "  ", None, 3])
def test_registry_rejects_invalid_names(registry, name):
    with pytest.raises(ImproperlyConfigured, match="name"):
        api.register_navigation(name, api.Navigation(items=()))
    with pytest.raises(ImproperlyConfigured, match="name"):
        api.get_navigation(name)


def test_registry_rejects_invalid_declarations_and_unknown_names(registry):
    with pytest.raises(ImproperlyConfigured, match="Navigation"):
        api.register_navigation("bad", [])
    with pytest.raises(ImproperlyConfigured, match="unknown"):
        api.get_navigation("unknown")
    for mapping in (None, [], {"bad": 3}):
        with override_settings(CRUD_VIEWS_NAVS=mapping), pytest.raises(ImproperlyConfigured):
            api.get_navigation("bad")


def test_registry_dotted_overrides_are_fresh_and_unused_names_are_inert(registry, monkeypatch):
    from crud_views.lib import link_access

    forbidden = Mock(side_effect=AssertionError("unused navigation work"))
    monkeypatch.setattr(link_access, "check_link_access", forbidden)
    original = api.Navigation(items=forbidden)
    module = ModuleType("navigation_test_declarations")
    module.first = api.Navigation(items=())
    module.second = api.Navigation(items=())
    monkeypatch.setitem(sys.modules, module.__name__, module)
    api.register_navigation("main", original)
    for selected in ("first", "second"):
        with override_settings(
            CRUD_VIEWS_NAVS={
                "main": f"{module.__name__}.{selected}",
                "unused": "must_not_import.declaration",
            }
        ):
            assert api.get_navigation("main") is getattr(module, selected)
            assert "must_not_import" not in sys.modules
        assert api.get_navigation("main") is original
    module.bad = 42
    with (
        override_settings(CRUD_VIEWS_NAVS={"bad": f"{module.__name__}.bad"}),
        pytest.raises(ImproperlyConfigured, match="Navigation"),
    ):
        api.get_navigation("bad")
    forbidden.assert_not_called()


@pytest.mark.django_db
def test_registry_provider_top_five_scopes_and_orders_before_building(registry, django_assert_num_queries):
    from tests.test1.app.models import Book, Publisher

    tenant = Publisher.objects.create(name="Tenant")
    other = Publisher.objects.create(name="Other tenant")
    for number in range(8):
        Book.objects.create(publisher=tenant, title=f"Manager A {number}")
        Book.objects.create(publisher=other, title=f"Manager A {number}")
    Book.objects.create(publisher=tenant, title="Manager B 9")
    forbidden = Mock(side_effect=AssertionError("unused provider/hook"))
    api.register_navigation("unused", api.Navigation(items=forbidden))

    def provider(context):
        rows = Book.objects.filter(publisher_id=context.request.tenant_id, title__startswith=context.request.manager)
        return [
            api.NavNode(id=str(row.pk), label=row.title, url=f"/books/{row.pk}/") for row in rows.order_by("-title")[:5]
        ]

    api.register_navigation("selected", api.Navigation(items=provider))
    request = SimpleNamespace(user=Mock(), path_info="/", tenant_id=tenant.pk, manager="Manager A")
    with django_assert_num_queries(0):
        assert api.get_navigation("selected").items is provider
    with django_assert_num_queries(1):
        result = api.resolve_navigation("selected", api.NavigationContext(request=request))
    assert [node.label for node in result.nodes] == [f"Manager A {number}" for number in (7, 6, 5, 4, 3)]
    forbidden.assert_not_called()


@pytest.mark.django_db
def test_registry_forward_targets_resolve_after_url_registration(registry, django_assert_num_queries):
    from django.contrib.auth.models import AnonymousUser
    from django.test import RequestFactory
    from django.urls import reverse

    from crud_views.lib.views import DetailView
    from crud_views.lib.viewset import ViewSet
    from tests.test1.app.models import Publisher
    from tests.test1.test_ancestor_authorization import isolated_routes

    owner = Publisher.objects.create(name="Forward owner")
    hook = Mock(return_value={})
    declaration = api.Navigation(
        items=[api.NavNode(id="owner", viewset="navforward", key="detail", obj=owner, metadata_hook=hook)]
    )
    with django_assert_num_queries(0):
        api.register_navigation("forward", declaration)
        assert api.get_navigation("forward") is declaration
    hook.assert_not_called()

    def build(suffix):
        vs = ViewSet(name="navforward", model=Publisher)

        class Detail(DetailView):
            cv_viewset = vs

        return vs, [vs]

    with isolated_routes(build) as vs:
        request = RequestFactory().get("/")
        request.user = AnonymousUser()
        with django_assert_num_queries(0):
            result = api.resolve_navigation("forward", api.NavigationContext(request=request))
        assert result.nodes[0].url == reverse(vs.get_router_name("detail"), kwargs={"pk": owner.pk})
        hook.assert_called_once()


def test_registry_fresh_process_settings_startup(tmp_path):
    """Direct settings declarations must not freeze the partially executed settings module."""
    source = Path(__file__).resolve().parents[2] / "src"
    env = {**os.environ, "PYTHONPATH": os.pathsep.join((str(source), str(tmp_path)))}
    env.pop("DJANGO_SETTINGS_MODULE", None)

    def child(code, marker, child_env):
        result = subprocess.run(
            [sys.executable, "-c", textwrap.dedent(code)],
            env=child_env,
            capture_output=True,
            text=True,
            timeout=20,
        )
        assert result.returncode == 0, result.stdout + result.stderr
        assert marker in result.stdout

    child(
        f"""
        import sys
        import crud_views
        from pathlib import Path
        assert Path(crud_views.__file__).resolve() == Path({str(source / "crud_views/__init__.py")!r})
        from django.conf import settings
        from django.utils.functional import lazy
        from crud_views_experimental.navigation import (
            NavNode, Navigation, NavigationContext, ResolvedNavigation, ResolvedNode,
            register_navigation, get_navigation, resolve_navigation, CrudViewNavigationMixin,
        )
        def forbidden(*args):
            raise AssertionError('eager application execution')
        node = NavNode(id='forward', label=lazy(forbidden, str)(), viewset='later', key='detail',
                       children=forbidden, metadata_hook=forbidden)
        nav = Navigation(items=[node], label=lazy(forbidden, str)())
        register_navigation('early', nav)
        assert not settings.configured
        for name in ('_resolver', '_routes', '_identity', '_render', '_diagnostics'):
            assert 'crud_views_experimental.navigation.' + name not in sys.modules
        for name in ('settings', 'ancestors', 'viewset'):
            assert 'crud_views.lib.' + name not in sys.modules
        print('IMPORT-STAGE-OK')
        """,
        "IMPORT-STAGE-OK",
        env,
    )
    (tmp_path / "nav_settings.py").write_text(
        textwrap.dedent("""
        from crud_views_experimental.navigation import Navigation, NavNode
        calls = []
        def hook(context, node):
            calls.append('hook')
            return {'kept': True}
        def provider(context):
            calls.append('provider')
            return [NavNode(id='direct', label='Direct', url='/direct/', metadata_hook=hook)]
        CRUD_VIEWS_NAVS = {
            'direct': Navigation(items=provider),
            'requested': 'nav_requested.declaration',
            'unused': 'nav_unused.declaration',
        }
        SECRET_KEY = 'isolated-navigation-startup'
        INSTALLED_APPS = ['django.contrib.contenttypes', 'django.contrib.auth', 'crud_views', 'crud_views_experimental']
        ROOT_URLCONF = 'nav_urls'
        TEMPLATES = [{'BACKEND': 'django.template.backends.django.DjangoTemplates', 'APP_DIRS': True}]
        CRUD_VIEWS_MANAGE_GROUP = 'NAV-FINAL-SETTING-SENTINEL'
    """)
    )
    (tmp_path / "nav_urls.py").write_text("urlpatterns = []\n")
    (tmp_path / "nav_requested.py").write_text(
        textwrap.dedent("""
        from django.contrib.auth.models import User
        from crud_views_experimental.navigation import Navigation, NavNode
        from nav_settings import calls
        def provider(context):
            calls.append('requested-provider')
            return [NavNode(id='requested', label='Requested', url='/requested/')]
        declaration = Navigation(items=provider)
    """)
    )
    (tmp_path / "nav_unused.py").write_text("raise AssertionError('unused dotted import')\n")
    child(
        f"""
        import sys
        import django
        import crud_views
        from pathlib import Path
        assert Path(crud_views.__file__).resolve() == Path({str(source / "crud_views/__init__.py")!r})
        django.setup()
        import nav_settings
        from crud_views.lib.settings import crud_views_settings
        assert crud_views_settings.manage_group == 'NAV-FINAL-SETTING-SENTINEL'
        assert nav_settings.calls == []
        assert 'nav_requested' not in sys.modules and 'nav_unused' not in sys.modules
        from django.urls import get_resolver
        get_resolver().url_patterns
        from django.test import RequestFactory
        from django.contrib.auth.models import AnonymousUser
        from crud_views.lib import link_access
        def forbidden(*args, **kwargs):
            raise AssertionError('ordinary navigation called CRUD checker')
        link_access.check_link_access = forbidden
        from crud_views_experimental.navigation import NavigationContext, get_navigation, resolve_navigation
        request = RequestFactory().get('/')
        request.user = AnonymousUser()
        context = NavigationContext(request=request)
        assert get_navigation('direct') is nav_settings.CRUD_VIEWS_NAVS['direct']
        assert nav_settings.calls == []
        direct = resolve_navigation('direct', context).to_data()
        requested = resolve_navigation('requested', context).to_data()
        assert (direct[0]['id'], direct[0]['url']) == ('direct', '/direct/')
        assert (requested[0]['id'], requested[0]['url']) == ('requested', '/requested/')
        assert nav_settings.calls == ['provider', 'hook', 'requested-provider']
        assert 'nav_unused' not in sys.modules
        print('SETTINGS-STARTUP-OK')
        """,
        "SETTINGS-STARTUP-OK",
        {**env, "DJANGO_SETTINGS_MODULE": "nav_settings"},
    )


def test_attachment_context_is_cooperative_and_performs_no_navigation_work(registry):
    forbidden = Mock(side_effect=AssertionError("eager navigation"))

    class Parent:
        def get_context_data(self, **kwargs):
            return {**kwargs, "cooperative": True}

    class View(api.CrudViewNavigationMixin, Parent):
        cv_navigations = {"unused": api.Navigation(viewset="not-yet-registered", items=forbidden)}

    view = View()
    context = view.get_context_data(supplied=42)
    assert context == {"supplied": 42, "cooperative": True, "cv_navigations": view.cv_navigations}
    forbidden.assert_not_called()


@pytest.mark.django_db
@pytest.mark.parametrize("page", ["owner-detail", "detail", "update", "review"])
def test_owner_attachment_real_descendants_reuse_loaded_identity(registry, client, monkeypatch, page):
    from django import forms
    from django.db import connection
    from django.test.utils import CaptureQueriesContext
    from django.urls import reverse

    from crud_views.lib import link_access
    from crud_views.lib.ancestors import _resolved_ancestor
    from crud_views.lib.views import DetailView, UpdateView
    from crud_views.lib.viewset import AncestorPolicy, ParentViewSet, ViewSet
    from tests.test1.app.models import Book, BookNote, Publisher
    from tests.test1.test_ancestor_authorization import isolated_routes

    providers = []
    hooks = []
    responses = []
    forbidden = Mock(side_effect=AssertionError("unused sibling"))

    def build(suffix):
        tenant = ViewSet(name=f"navtenant{suffix}", model=Publisher, ancestor_policy=AncestorPolicy(provider="none"))
        owner = ViewSet(
            name=f"navowner{suffix}",
            model=Book,
            parent=ParentViewSet(name=tenant.name, attribute="publisher"),
            ancestor_policy=AncestorPolicy(provider="none"),
        )
        leaf = ViewSet(
            name=f"navleaf{suffix}",
            model=BookNote,
            parent=ParentViewSet(name=owner.name, attribute="book"),
            ancestor_policy=AncestorPolicy(provider="none"),
        )

        def metadata(context, node):
            hooks.append((context.root, node.obj))
            return {"seen": len(hooks)}

        def provider(context):
            providers.append(context)
            return [
                api.NavNode(
                    id="owner",
                    label="Owner",
                    viewset=owner,
                    key="detail",
                    obj=context.root,
                    known_ancestors=context.known_ancestors,
                    metadata_hook=metadata,
                )
            ]

        direct = api.Navigation(
            viewset=owner.name, items=provider, template="crud_views_experimental/navigation/tree.html"
        )
        api.register_navigation("shared-owner", direct)
        api.register_navigation(
            "main",
            api.Navigation(
                items=[api.NavNode(id="help", label="Help", url="/help/")],
                template="crud_views_experimental/navigation/tree.html",
            ),
        )

        class Attached(api.CrudViewNavigationMixin):
            cv_navigations = {
                "questionnaire": "shared-owner",
                "direct": direct,
                "unused": api.Navigation(viewset="outside", items=forbidden),
            }

            def render_to_response(self, context, **kwargs):
                # Capture the existing guard's objects independently of navigation.
                expected_root = self.object if self.cv_viewset is owner else _resolved_ancestor(self, owner.name)
                expected_tenant = _resolved_ancestor(self, tenant.name)
                with CaptureQueriesContext(connection) as queries:
                    result = self.cv_resolve_navigation("questionnaire")
                    before_reuse = len(providers), len(hooks)
                    result.to_data()
                    result.render()
                    result.to_data()
                    assert (len(providers), len(hooks)) == before_reuse
                    direct_result = self.cv_resolve_navigation("direct")
                    html = Template(
                        "{% load crud_views_experimental_navigation %}"
                        '{% resolve_navigation "questionnaire" as tree %}{% render_navigation tree %}'
                        '{% resolve_navigation "main" as main %}{% render_navigation main %}'
                    ).render(Context(context))
                responses.append((self, expected_root, expected_tenant, result, direct_result, len(queries)))
                return HttpResponse(html)

        class OwnerDetail(Attached, DetailView):
            cv_viewset = owner
            cv_context_actions = []

        class LeafDetail(Attached, DetailView):
            cv_viewset = leaf
            cv_context_actions = []

        class NoteForm(forms.ModelForm):
            class Meta:
                model = BookNote
                fields = ["note"]

        class LeafUpdate(Attached, UpdateView):
            cv_viewset = leaf
            cv_context_actions = []
            form_class = NoteForm

        class LeafReview(LeafDetail):
            cv_viewset = leaf
            cv_key = "review"
            cv_path = "review"

        return SimpleNamespace(tenant=tenant, owner=owner, leaf=leaf, target=OwnerDetail), [tenant, owner, leaf]

    with isolated_routes(build) as routes:
        publisher = Publisher.objects.create(name="Tenant")
        book = Book.objects.create(title="Owner", publisher=publisher)
        note = BookNote.objects.create(note="Leaf", book=book)
        checker = Mock(wraps=link_access.check_link_access)
        monkeypatch.setattr(link_access, "check_link_access", checker)
        target_vs, key = (routes.owner, "detail") if page == "owner-detail" else (routes.leaf, page)
        kwargs = {routes.owner.parent.get_pk_name(): publisher.pk, "pk": book.pk if page == "owner-detail" else note.pk}
        if page != "owner-detail":
            kwargs[routes.leaf.parent.get_pk_name()] = book.pk
        response = client.get(reverse(target_vs.get_router_name(key), kwargs=kwargs))
        assert response.status_code == 200
        assert b"/help/" in response.content
        view, root, higher, result, direct_result, query_count = responses[-1]
        assert len(providers) == len(hooks) == checker.call_count == 3
        assert query_count == 0
        assert result is not direct_result
        assert result.nodes[0].metadata == {"seen": 1}
        assert direct_result.nodes[0].metadata == {"seen": 2}
        assert root.pk == book.pk
        assert higher.pk == publisher.pk
        assert all(
            ctx.root is root
            and ctx.known_ancestors == (higher,)
            and ctx.known_ancestors[0] is higher
            and ctx.view is view
            and ctx.request is view.request
            for ctx in providers
        )
        for call in checker.call_args_list:
            assert call.args == (routes.target, view.request.user)
            assert call.kwargs["obj"] is root
            assert call.kwargs["known_ancestors"][0] is higher
            assert "rendering_view" not in call.kwargs
        forbidden.assert_not_called()


@pytest.mark.django_db
def test_owner_missing_outside_and_explicit_off_page_context(registry, django_assert_num_queries):
    from django.test import RequestFactory

    from crud_views.lib.views import DetailView, ListView
    from crud_views.lib.viewset import ViewSet
    from tests.test1.app.models import Publisher
    from tests.test1.test_ancestor_authorization import isolated_routes

    def build(suffix):
        owner = ViewSet(name=f"requiredroot{suffix}", model=Publisher)
        outside = ViewSet(name=f"outside{suffix}", model=Publisher)
        return SimpleNamespace(owner=owner, outside=outside), [owner, outside]

    with isolated_routes(build) as routes:
        calls = []

        def provider(context):
            calls.append(context)
            return [api.NavNode(id="root", label=context.root.name, url="/owner/")]

        declaration = api.Navigation(viewset=routes.owner, items=provider)
        api.register_navigation("owner", declaration)
        request = RequestFactory().get("/")
        request.user = Mock()
        for current_vs, base, obj, message in (
            (routes.owner, DetailView, None, "not resolved"),
            (routes.outside, DetailView, Publisher(name="Other"), "outside"),
            (routes.owner, ListView, Publisher(name="Invalid list root"), "object"),
        ):
            view_cls = type(
                "Attached",
                (api.CrudViewNavigationMixin, base),
                {"cv_viewset": current_vs, "cv_navigations": {"owner": declaration}},
            )
            view = view_cls()
            view.setup(request)
            view.object = obj
            with django_assert_num_queries(0), pytest.raises(ImproperlyConfigured, match=message):
                view.cv_resolve_navigation("owner")
        assert calls == []
        root = Publisher(name="Explicit root")
        context = api.NavigationContext(request=request, root=root)
        with django_assert_num_queries(0):
            result = api.resolve_navigation("owner", context)
        assert result.nodes[0].label == "Explicit root"
        assert calls[0].root is root
        assert calls[0].view is None
        with pytest.raises(ImproperlyConfigured, match="not resolved"):
            api.resolve_navigation("owner", api.NavigationContext(request=request))


def test_template_explicit_root_global_lookup_and_saved_result_reuse(registry):
    provider_calls = []

    def provider(context):
        provider_calls.append(context)
        return [api.NavNode(id="root", label=context.root, url="/root/")]

    api.register_navigation(
        "off-page", api.Navigation(items=provider, template="crud_views_experimental/navigation/tree.html")
    )
    request = SimpleNamespace(user=Mock(), path_info="/")
    context = Context({"request": request, "root": "Explicit caption", "off_page": None})
    html = Template(
        "{% load crud_views_experimental_navigation %}"
        '{% resolve_navigation "off-page" root=root view=off_page as tree %}'
        "{% render_navigation tree %}{% render_navigation tree %}"
    ).render(context)
    assert html.count('href="/root/"') == 2
    assert len(provider_calls) == 1
    assert provider_calls[0].root == "Explicit caption"
    assert provider_calls[0].view is None
    assert context["tree"].to_data()[0]["id"] == "root"
    assert len(provider_calls) == 1


def test_attachment_direct_declaration_ignores_global_override_and_custom_context_is_used(registry):
    request = SimpleNamespace(user=Mock(), path_info="/")

    class View(api.CrudViewNavigationMixin):
        cv_navigations = {
            "main": api.Navigation(items=lambda context: [api.NavNode(id="local", label=context.root, url="/local/")])
        }

        def cv_get_navigation_context(self, name):
            context = super().cv_get_navigation_context(name)
            context.root = "Application context"
            return context

    view = View()
    view.request = request
    forbidden = Mock(side_effect=AssertionError("direct declaration replaced by a project name"))
    with override_settings(CRUD_VIEWS_NAVS={"main": api.Navigation(items=forbidden)}):
        result = view.cv_resolve_navigation("main")
    assert [(node.id, node.label, node.url) for node in result.nodes] == [("local", "Application context", "/local/")]
    forbidden.assert_not_called()
