"""Registration, snapshot membership and the lifetime of the registry lock."""

import inspect
from collections import OrderedDict

import pytest

from crud_views.lib import check as check_module
from crud_views.lib import viewset as registry
from crud_views.lib.exceptions import ViewSetError
from crud_views.lib.views import ListView
from crud_views.lib.viewset import ViewSet
from tests.test1.app.models import Publisher


@pytest.fixture
def isolated_registry():
    # The vocabulary cache uses the number of registered view classes as its key.
    vocabulary = check_module._VOCAB_CACHE.copy()
    check_module._VOCAB_CACHE.clear()
    with registry._REGISTRY_LOCK:
        # A monkeypatched registry can still be active when this fixture tears down.
        original = registry._REGISTRY
        saved = original.copy()
        original.clear()
    try:
        yield
    finally:
        with registry._REGISTRY_LOCK:
            original.clear()
            original.update(saved)
        check_module._VOCAB_CACHE.clear()
        check_module._VOCAB_CACHE.update(vocabulary)


def test_duplicate_viewset_name_raises(isolated_registry):
    name = "registry_dup_probe"
    first = ViewSet(model=Publisher, name=name)
    with pytest.raises(ViewSetError, match=name):
        ViewSet(model=Publisher, name=name)
    (remaining,) = ViewSet.registered()
    assert remaining is first


def test_registered_snapshot(isolated_registry, monkeypatch):
    assert isinstance(inspect.getattr_static(ViewSet, "registered", None), staticmethod)
    assert not inspect.signature(ViewSet.registered).parameters
    lock_states = []

    class ObservedRegistry(OrderedDict):
        def values(self):
            lock_states.append(registry._REGISTRY_LOCK.locked())
            yield from super().values()

    class CustomViewSet(ViewSet):
        pass

    monkeypatch.setattr(registry, "_REGISTRY", ObservedRegistry())
    assert ViewSet.registered() == ()
    first = ViewSet(model=Publisher, name="zulu")
    previous = ViewSet.registered()
    assert isinstance(previous, tuple)
    assert previous[0] is first
    assert "list" not in previous[0].get_all_views()
    second = CustomViewSet(model=Publisher, name="alpha")

    class LateList(ListView):
        cv_viewset = first

    assert len(previous) == 1
    assert previous[0].get_all_views()["list"] is LateList
    current = ViewSet.registered()
    assert isinstance(current, tuple)
    assert len(current) == 2 and current[0] is first and current[1] is second
    assert lock_states == [True, True, True]
    assert not registry._REGISTRY_LOCK.locked()


def test_checks_all_snapshot(isolated_registry, monkeypatch):
    registered = ViewSet.registered
    snapshots = []

    def snapshot():
        snapshots.append(registered())
        return snapshots[-1]

    class CheckedViewSet(ViewSet):
        def checks(self):
            assert not registry._REGISTRY_LOCK.locked()
            yield self.name
            yield self.name + "_next"

    monkeypatch.setattr(ViewSet, "registered", staticmethod(snapshot))
    CheckedViewSet(model=Publisher, name="zulu")
    checks = ViewSet.checks_all()
    assert snapshots == []
    CheckedViewSet(model=Publisher, name="alpha")
    assert next(checks) == "zulu"
    assert not registry._REGISTRY_LOCK.locked()
    CheckedViewSet(model=Publisher, name="late")
    assert list(checks) == ["zulu_next", "alpha", "alpha_next"]
    assert len(snapshots) == 1
    assert list(ViewSet.checks_all()) == ["zulu", "zulu_next", "alpha", "alpha_next", "late", "late_next"]
    assert len(snapshots) == 2
