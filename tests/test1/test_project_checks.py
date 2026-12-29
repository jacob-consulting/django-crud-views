"""Check declarations imported only through a lazy included URLconf."""

import inspect
import sys
from importlib import import_module
from types import SimpleNamespace
from typing import get_type_hints
from uuid import uuid4

import pytest
from django.core.checks import Error, run_checks
from django.core.checks import Warning as DjangoWarning
from django.core.checks.registry import registry
from django.test import override_settings
from django.test.utils import override_system_checks
from django.urls import clear_url_caches, get_resolver
from django.urls.resolvers import RoutePattern, URLResolver
from django.utils.translation import override

from crud_views import checks
from crud_views.checks import url_configuration_loaded
from crud_views.lib.views import ListView, ManageView
from crud_views.lib.viewset import ViewSet
from crud_views_guardian import checks as guardian
from tests.test1.app.models import Publisher
from tests.test1.changelog import current_release_section
from tests.test1.test_ancestor_docs import _fence
from tests.test1.test_label_mode_docs import DOCS, _bullets, _section
from tests.test1.test_viewset_registry import isolated_registry as isolated_registry

REFERENCE = DOCS / "reference"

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

BULK = """
from crud_views.lib.bulk import BulkFormViewPermissionRequired
from crud_views_guardian.lib.viewset import GuardianViewSet
from tests.test1.app.models import Publisher

bulk_vs = GuardianViewSet(model=Publisher, name="bulk_publisher")

class BulkAction(BulkFormViewPermissionRequired):
    cv_viewset = bulk_vs
    cv_key = "bulk"
    cv_path = "bulk"
    cv_permission = "change"
    cv_action_label_template_code = "Process records"
    cv_action_short_label_template_code = "Process"

    def cv_form_valid(self, form):
        raise AssertionError("Checks must not execute a bulk action")

urlpatterns = bulk_vs.urlpatterns
"""

BROKEN = """
from pathlib import Path

Path(__file__).with_suffix(".failed").touch()
raise ImportError("intentional child URLconf failure")
"""


@pytest.fixture
def project_urls(tmp_path, monkeypatch, isolated_registry):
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

    try:
        with override_settings(ROOT_URLCONF=root):
            clear_url_caches()
            yield install
    finally:
        for name in tuple(sys.modules):
            if name == package or name.startswith(f"{package}."):
                del sys.modules[name]
        clear_url_caches()


def test_discovery(project_urls):
    assert hasattr(checks, "url_configuration_loaded")
    assert not inspect.signature(checks.url_configuration_loaded).parameters
    with pytest.raises(TypeError):
        checks.url_configuration_loaded(load=False)

    publisher = ViewSet(model=Publisher, name="project_publisher")
    urls = project_urls(COMPOSITION)
    (before,) = ViewSet.registered()
    assert before is publisher
    assert checks._url_configuration_loaded(load=False) is False
    assert urls.root not in sys.modules and urls.child not in sys.modules

    assert checks.url_configuration_loaded() is True
    root = sys.modules[urls.root]
    child = sys.modules[urls.child]
    assert checks._url_configuration_loaded(load=False) is True
    assert checks.url_configuration_loaded() is True
    assert sys.modules[urls.root] is root and sys.modules[urls.child] is child
    first, second = ViewSet.registered()
    assert first is publisher and second is child.book_vs
    assert second.get_all_views()["list"] is child.UnsafeChild


def test_discovery_passive_child(project_urls):
    urls = project_urls("urlpatterns = []")
    (included,) = get_resolver().url_patterns
    assert urls.root in sys.modules and urls.child not in sys.modules
    assert checks._url_configuration_loaded(load=False) is False
    assert "url_patterns" not in included.__dict__ and urls.child not in sys.modules
    assert checks.url_configuration_loaded() is True
    assert urls.child in sys.modules
    assert checks._url_configuration_loaded(load=False) is True


def test_discovery_shared_resolver(project_urls):
    project_urls("urlpatterns = []")
    visits = []

    class SharedResolver(URLResolver):
        @property
        def url_patterns(self):
            visits.append(self)
            return []

    shared = SharedResolver(RoutePattern("shared/"), [])
    get_resolver().url_patterns.extend([shared, shared])
    assert checks.url_configuration_loaded() is True
    assert visits == [shared]
    assert checks.url_configuration_loaded() is True
    assert visits == [shared, shared]


def test_discovery_missing_root(settings):
    del settings.ROOT_URLCONF
    assert checks.url_configuration_loaded() is False


def test_discovery_failed_child(project_urls):
    urls = project_urls(BROKEN)
    assert not urls.marker.exists()
    assert checks.url_configuration_loaded() is False
    assert urls.marker.exists()
    assert urls.root in sys.modules and urls.child not in sys.modules


def test_discovery_after_failed_reentrant_import(project_urls):
    child = """
from crud_views.checks import url_configuration_loaded

urlpatterns = []
assert url_configuration_loaded() is True
"""
    urls = project_urls(child + BROKEN)
    assert not urls.marker.exists()
    assert url_configuration_loaded() is False
    assert urls.marker.exists() and urls.child not in sys.modules
    # A later check must not mistake the cached, partially imported child for a successful import.
    assert url_configuration_loaded() is False


def test_discovery_reentrant(project_urls):
    urls = project_urls("""
from crud_views.checks import url_configuration_loaded
from crud_views.lib.views import ListView
from crud_views.lib.viewset import ViewSet
from tests.test1.app.models import Publisher

urlpatterns = []
loaded = url_configuration_loaded()
before = ViewSet.registered()
publisher_vs = ViewSet(model=Publisher, name="late")

class LateList(ListView):
    cv_viewset = publisher_vs

urlpatterns.extend(publisher_vs.urlpatterns)
""")
    assert checks.url_configuration_loaded() is True
    child = sys.modules[urls.child]
    assert child.loaded is True and child.before == ()
    (publisher,) = ViewSet.registered()
    assert publisher is child.publisher_vs
    assert publisher.get_all_views()["list"] is child.LateList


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

    assert [name for name, _ in calls] == ["discover", "snapshot", "collect"]
    discovered, captured, supplied = (value for _, value in calls)
    assert discovered is loaded
    assert captured is supplied
    assert messages == collector(captured)
    return messages


def test_guardian_composition_first(project_urls, monkeypatch):
    ViewSet(model=Publisher, name="project_publisher")
    urls = project_urls(COMPOSITION)
    check = guardian.check_guardian_composition
    collector = guardian.collect_guardian_composition_checks
    messages = _guardian_result(monkeypatch, check, collector, loaded=True)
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
    assert _guardian_result(monkeypatch, check, collector, loaded=True) == messages


@override("en")
def test_guardian_bulk_first(project_urls, monkeypatch):
    urls = project_urls(BULK)
    check = guardian.check_guardian_bulk
    collector = guardian.collect_guardian_bulk_checks
    messages = _guardian_result(monkeypatch, check, collector, loaded=True)
    assert [message.id for message in messages] == ["crud_views_guardian.W002"]
    assert urls.root in sys.modules
    action = sys.modules[urls.child].BulkAction
    assert messages[0].obj is action
    assert messages == [
        DjangoWarning(
            "Bulk action in a GuardianViewSet does not override cv_bulk_has_permission: "
            "every record its queryset shows is treated as permitted.",
            hint="Implement cv_bulk_has_permission with the object permission check, "
            "or narrow get_queryset() and silence crud_views_guardian.W002.",
            obj=action,
            id="crud_views_guardian.W002",
        )
    ]
    assert _guardian_result(monkeypatch, check, collector, loaded=True) == messages


@pytest.mark.parametrize(
    ("check", "collector"),
    [
        (guardian.check_guardian_composition, guardian.collect_guardian_composition_checks),
        (guardian.check_guardian_bulk, guardian.collect_guardian_bulk_checks),
    ],
)
def test_guardian_public_order(project_urls, monkeypatch, check, collector):
    project_urls("urlpatterns = []")
    assert ViewSet.registered() == ()
    assert _guardian_result(monkeypatch, check, collector, loaded=True) == []


@pytest.mark.parametrize(
    ("check", "collector", "source", "offender", "code"),
    [
        (
            guardian.check_guardian_composition,
            guardian.collect_guardian_composition_checks,
            COMPOSITION,
            "UnsafeChild",
            "crud_views_guardian.E001",
        ),
        (
            guardian.check_guardian_bulk,
            guardian.collect_guardian_bulk_checks,
            BULK,
            "BulkAction",
            "crud_views_guardian.W002",
        ),
    ],
    ids=["composition", "bulk"],
)
@override("en")
def test_guardian_failure(project_urls, monkeypatch, check, collector, source, offender, code):
    ViewSet(model=Publisher, name="project_publisher")
    urls = project_urls(BROKEN, existing=source)
    existing = import_module(f"{urls.package}.existing")
    assert not urls.marker.exists()
    messages = _guardian_result(monkeypatch, check, collector, loaded=False)
    assert urls.marker.exists()
    assert [message.id for message in messages] == [code]
    assert messages[0].obj is getattr(existing, offender)
    # An unhashable root fails while constructing the resolver, before traversal starts.
    with override_settings(ROOT_URLCONF=["invalid"]):
        assert _guardian_result(monkeypatch, check, collector, loaded=False) == messages


def _example_urls(project_urls, child):
    source = _fence(REFERENCE / "check_ids.md", "## Writing a project check")
    return project_urls(child, checks=source, access="class ProjectAccessMixin:\n    pass\n")


def _run_example(urls, django_assert_num_queries):
    original = set(registry.get_checks())
    with override_system_checks([]):
        project = import_module(f"{urls.package}.checks")
        assert set(registry.get_checks()) == {project.check_project_access}
        assert urls.root not in sys.modules and urls.child not in sys.modules
        with django_assert_num_queries(0):
            messages = run_checks()
    assert set(registry.get_checks()) == original
    return messages


@pytest.mark.django_db
def test_example_access(project_urls, django_assert_num_queries):
    publisher = ViewSet(model=Publisher, name="project_publisher")
    before = ViewSet.registered()
    assert len(before) == 1 and before[0] is publisher
    assert "list" not in before[0].get_all_views()
    urls = _example_urls(
        project_urls,
        """
from crud_views.lib.views import ListView
from crud_views.lib.viewset import ViewSet
from tests.test1.app.models import Publisher
from .access import ProjectAccessMixin

class ProtectedList(ProjectAccessMixin, ListView):
    cv_viewset = ViewSet.get_viewset("project_publisher")

unlisted = ViewSet(model=Publisher, name="unlisted")

class PlainList(ListView):
    cv_viewset = unlisted

urlpatterns = ProtectedList.cv_viewset.urlpatterns + unlisted.urlpatterns
""",
    )
    messages = _run_example(urls, django_assert_num_queries)
    child = sys.modules[urls.child]
    assert len(before) == 1 and before[0].get_all_views()["list"] is child.ProtectedList
    first, second = ViewSet.registered()
    assert first is publisher and second is child.unlisted
    assert second.get_all_views()["list"] is child.PlainList
    for viewset in (first, second):
        assert issubclass(viewset.get_all_views()["manage"], ManageView)
    assert messages == [Error("unlisted.list is missing ProjectAccessMixin.", obj=child.PlainList, id="myproject.E001")]
    assert messages[0].obj is child.PlainList


@pytest.mark.django_db
def test_example_failure(project_urls, django_assert_num_queries):
    publisher = ViewSet(model=Publisher, name="project_publisher")

    class ExistingList(ListView):
        cv_viewset = publisher

    assert publisher.get_all_views()["list"] is ExistingList
    urls = _example_urls(project_urls, BROKEN)
    assert not urls.marker.exists()
    messages = _run_example(urls, django_assert_num_queries)
    assert urls.marker.exists()
    assert messages == [Error("Could not load the URL configuration to check view access.", id="myproject.E002")]


def test_published_contract():
    assert isinstance(inspect.getattr_static(ViewSet, "registered"), staticmethod)
    assert not inspect.signature(ViewSet.registered).parameters
    assert not inspect.signature(url_configuration_loaded).parameters
    assert get_type_hints(ViewSet.registered)["return"] == tuple[ViewSet, ...]
    assert get_type_hints(url_configuration_loaded)["return"] is bool

    policy = (DOCS / "development" / "stability.md").read_text()
    core = _section(policy, "### `crud_views` (core)")
    assert "stable since 1.0.0rc2" in core
    assert '`crud_views.lib.viewset.ViewSet.registered() -> tuple["ViewSet", ...]`' in core
    assert "`crud_views.checks.url_configuration_loaded() -> bool`" in core

    target = "check_ids.md#writing-a-project-check"
    assert f"[Writing a project check]({target})" in (REFERENCE / "index.md").read_text()
    example = _section((REFERENCE / "check_ids.md").read_text(), "## Writing a project check")
    assert "](permissions_and_access.md#request-authorization)" in example

    release = current_release_section()
    added = [item for item in _bullets(_section(release, "### Added")) if "(#492)" in item]
    fixed = [item for item in _bullets(_section(release, "### Fixed")) if "(#492)" in item]
    assert len(added) == len(fixed) == 1
    assert f"](docs/reference/{target})" in added[0]
    assert added[0].index("url_configuration_loaded()") < added[0].index("ViewSet.registered()")
    assert "crud_views_guardian.E001" in fixed[0]
    assert "crud_views_guardian.W002" in fixed[0]
