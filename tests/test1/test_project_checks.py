"""Check declarations imported only through a lazy included URLconf."""

import sys
from types import SimpleNamespace
from uuid import uuid4

import pytest
from django.core.checks import Error
from django.test import override_settings
from django.urls import clear_url_caches

from crud_views.lib import check as check_module
from crud_views.lib import viewset as registry
from crud_views.lib.viewset import ViewSet
from crud_views_guardian import checks as guardian
from tests.test1.app.models import Publisher

COMPOSITION = """
from crud_views.lib.views import ListViewPermissionRequired
from crud_views.lib.viewset import ParentViewSet, ViewSet
from crud_views_guardian.lib.mixins import GuardianParentPermissionMixin
from tests.test1.app.models import Book

publisher_vs = ViewSet.get_viewset("project_publisher")
book_vs = ViewSet(model=Book, name="project_book", parent=ParentViewSet(name=publisher_vs.name, attribute="publisher"))

class UnsafeChild(GuardianParentPermissionMixin, ListViewPermissionRequired):
    cv_viewset = book_vs

urlpatterns = book_vs.urlpatterns
"""

BROKEN = """
from pathlib import Path

Path(__file__).with_suffix(".failed").touch()
raise ImportError("intentional child URLconf failure")
"""


@pytest.fixture
def project_urls(tmp_path, monkeypatch):
    """Install a fresh URL package without importing it or modifying shared ViewSets."""
    package = f"project_{uuid4().hex}"
    directory = tmp_path / package
    directory.mkdir()
    root = f"{package}.urls"
    child = f"{package}.child"

    def install(source, **modules):
        (directory / "__init__.py").touch()
        # include(str) would import the child while importing the root.
        (directory / "urls.py").write_text(
            "from django.urls.resolvers import RoutePattern, URLResolver\n"
            f'urlpatterns = [URLResolver(RoutePattern("included/"), "{child}")]\n'
        )
        (directory / "child.py").write_text(source)
        for name, code in modules.items():
            (directory / f"{name}.py").write_text(code)
        monkeypatch.syspath_prepend(str(tmp_path))
        assert root not in sys.modules and child not in sys.modules
        return SimpleNamespace(package=package, root=root, child=child, marker=directory / "child.failed")

    vocabulary = check_module._VOCAB_CACHE.copy()
    check_module._VOCAB_CACHE.clear()
    with registry._REGISTRY_LOCK:
        saved = registry._REGISTRY.copy()
        registry._REGISTRY.clear()
    try:
        with override_settings(ROOT_URLCONF=root):
            clear_url_caches()
            yield install
    finally:
        for name in tuple(sys.modules):
            if name == package or name.startswith(f"{package}."):
                del sys.modules[name]
        clear_url_caches()
        with registry._REGISTRY_LOCK:
            registry._REGISTRY.clear()
            registry._REGISTRY.update(saved)
        check_module._VOCAB_CACHE.clear()
        check_module._VOCAB_CACHE.update(vocabulary)


def _guardian_result(monkeypatch, check, collector, *, loaded):
    """Forward each call and check the exact snapshot passed to the collector."""
    discover = guardian.url_configuration_loaded
    registered = ViewSet.registered
    calls = []

    def discover_urls():
        result = discover()
        calls.append(("discover", result))
        return result

    def snapshot():
        viewsets = registered()
        calls.append(("snapshot", viewsets))
        return viewsets

    def collect(viewsets):
        calls.append(("collect", viewsets))
        return collector(viewsets)

    with monkeypatch.context() as patch:
        patch.setattr(guardian, "url_configuration_loaded", discover_urls)
        patch.setattr(ViewSet, "registered", staticmethod(snapshot))
        patch.setattr(guardian, collector.__name__, collect)
        messages = check()

    assert [name for name, value in calls] == ["discover", "snapshot", "collect"]
    assert calls[0][1] is loaded
    assert calls[1][1] is calls[2][1]
    assert messages == collector(calls[1][1])
    return messages


def test_guardian_composition_first(project_urls, monkeypatch):
    ViewSet(model=Publisher, name="project_publisher")
    urls = project_urls(COMPOSITION)
    messages = _guardian_result(
        monkeypatch, guardian.check_guardian_composition, guardian.collect_guardian_composition_checks, loaded=True
    )
    assert [message.id for message in messages] == ["crud_views_guardian.E001"]
    assert urls.root in sys.modules
    unsafe = sys.modules[urls.child].UnsafeChild
    assert messages[0].obj is unsafe
    assert messages == [
        Error(
            "List child views using GuardianParentPermissionMixin require GuardianQuerysetMixin.",
            hint="Use the corresponding shipped Guardian view, or add the required "
            "GuardianObjectPermissionMixin / GuardianQuerysetMixin before the core view class.",
            obj=unsafe,
            id="crud_views_guardian.E001",
        )
    ]
