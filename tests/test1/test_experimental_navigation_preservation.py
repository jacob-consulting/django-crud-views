"""Real stable pages remain byte/query identical with unused experimental names."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from django.contrib.contenttypes.models import ContentType
from django.db import connection
from django.test import override_settings
from django.test.utils import CaptureQueriesContext
from guardian.shortcuts import clear_ct_cache

from crud_views.lib.breadcrumb import CrudViewBreadcrumbMixin
from crud_views.lib.link_access import LinkAccess, check_link_access
from crud_views_experimental.navigation import (
    CrudViewNavigationMixin,
    Navigation,
    NavNode,
    _diagnostics,
    _render,
    _resolver,
)
from tests.test1.app.models import Publisher
from tests.test1.test_navbar import get_owner, navbar_routes, owner_routes


@pytest.mark.django_db
@pytest.mark.parametrize("stable_navbar", [False, True])
@pytest.mark.parametrize("diagnostics", ["off", "both"])
def test_unused_experiment_preserves_complete_response_and_work(monkeypatch, stable_navbar, diagnostics):
    monkeypatch.setattr("django.middleware.csrf._get_new_csrf_string", lambda: "a" * 32)
    forbidden = Mock(side_effect=AssertionError("non-opt-in navigation work"))
    declaration = Navigation(items=lambda context: [NavNode(id="unused", url="/", metadata_hook=forbidden)])
    provider = Mock(wraps=declaration.items)
    declaration.items = provider
    for module, name in ((_resolver, "resolve_navigation"), (_render, "render_result"), (_diagnostics, "collect")):
        monkeypatch.setattr(module, name, forbidden)
    monkeypatch.setattr(_resolver, "link_access", SimpleNamespace(check_link_access=forbidden))
    owner = Publisher.objects.create(name="Preserved owner")
    with navbar_routes(lambda sfx: owner_routes(sfx, participating=stable_navbar)) as ns:
        # This fixture-local class is removed from the registry on context exit.
        ns.view.__bases__ = (CrudViewBreadcrumbMixin, *ns.view.__bases__)
        bases = ns.view.__bases__
        responses = []
        for attachment in ("plain", "attribute-only", "empty-mixin", "unused-mixin"):
            ns.view.__bases__ = (CrudViewNavigationMixin, *bases) if attachment.endswith("mixin") else bases
            with monkeypatch.context() as change:
                if attachment != "plain":
                    change.setattr(
                        ns.view,
                        "cv_navigations",
                        {} if attachment == "empty-mixin" else {"unused": declaration},
                        raising=False,
                    )
                with override_settings(
                    CRUD_VIEWS_NAVS={"unused": "not_importable.unused"}, CRUD_VIEWS_NAVIGATION_DIAGNOSTICS=diagnostics
                ):
                    ContentType.objects.clear_cache()
                    clear_ct_cache()
                    with CaptureQueriesContext(connection) as queries:
                        response = get_owner(ns, owner)
                    assert response.status_code == 200
                    assert b"Preserved owner" in response.content
                    assert response.context["cv_breadcrumb"].items
                    assert (b"cv-navbar " in response.content) is stable_navbar
                    for marker in (
                        b"experimental-navigation",
                        b"crud_views_experimental/navigation",
                        b"<!-- navigation",
                    ):
                        assert marker not in response.content
                    view = response.context["view"]
                    assert check_link_access(ns.view, view.request.user, obj=view.object) is LinkAccess.ALLOWED
                    responses.append((response.content, [item["sql"] for item in queries.captured_queries]))
        assert all(result == responses[0] for result in responses[1:])
    provider.assert_not_called()
    forbidden.assert_not_called()
