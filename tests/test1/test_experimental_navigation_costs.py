"""Count actual navigation work independently of earlier queries and explicit reuse."""

import json
import logging

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.db import connections
from django.test import override_settings

from crud_views.experimental.navigation import Navigation, NavNode
from tests.test1.test_experimental_navigation_access import context

LOGGER = "crud_views.experimental.navigation"


def query(alias="default", value="private-query-parameter"):
    with connections[alias].cursor() as cursor:
        cursor.execute("SELECT %s", [value])
        return cursor.fetchone()[0]


def records(caplog):
    captured = [record for record in caplog.records if record.name == LOGGER]
    assert all(record.levelno == logging.INFO for record in captured)
    return [json.loads(record.getMessage()) for record in captured]


def declaration():
    def provider(ctx):
        query()
        yield NavNode(id="help", label="Help", url="/help/")

    return Navigation(items=provider)


@pytest.mark.django_db
def test_diagnostics_build_logs_count_only_at_info(caplog):
    caplog.set_level(logging.INFO, logger=LOGGER)
    with override_settings(DEBUG=False, CRUD_VIEWS_NAVIGATION_DIAGNOSTICS="log"):
        result = declaration().resolve(context(), name="main")
    assert records(caplog) == [{"name": "main", "operation": "build", "queries": 1, "databases": {"default": 1}}]
    assert result.diagnostics["build"] == records(caplog)[0]
    assert "SELECT" not in caplog.text and "private-query-parameter" not in caplog.text


@pytest.mark.django_db
@pytest.mark.parametrize("debug", [False, True])
@pytest.mark.parametrize("mode", ["absent", None, "off", "log", "comment", "both"])
def test_diagnostics_defaults_and_explicit_modes(debug, mode, settings, caplog):
    settings.DEBUG = debug
    if mode == "absent":
        if hasattr(settings, "CRUD_VIEWS_NAVIGATION_DIAGNOSTICS"):
            del settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS
    else:
        settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = mode
    caplog.set_level(logging.INFO, logger=LOGGER)
    result = declaration().resolve(context(), name="main")
    data = result.to_data()
    effective = ("log" if debug else "off") if mode in ("absent", None) else mode
    expected = [
        {"name": "main", "operation": "build", "queries": 1, "databases": {"default": 1}},
        {"name": "main", "operation": "export", "queries": 0, "databases": {}},
    ]
    assert records(caplog) == (expected if effective in ("log", "both") else [])
    assert getattr(result, "diagnostics", None) == (
        {record["operation"]: record for record in expected} if effective != "off" else {}
    )
    assert data[0]["label"] == "Help"
    assert "diagnostics" not in json.dumps(data) and "<!--" not in json.dumps(data)


@pytest.mark.django_db
def test_disabled_diagnostics_never_installs_or_constructs_collector(monkeypatch, settings):
    from crud_views.experimental.navigation import _diagnostics

    def forbidden(*args, **kwargs):
        pytest.fail("disabled diagnostics constructed a collector")

    settings.DEBUG = True
    settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = "off"
    monkeypatch.setattr(_diagnostics, "collect", forbidden)
    for connection in connections.all():
        monkeypatch.setattr(connection, "execute_wrapper", forbidden)
    result = declaration().resolve(context())
    assert result.to_data()[0]["url"] == "/help/"
    assert result.render()
    assert result.diagnostics == {}


@pytest.mark.django_db(databases=["default", "shard"])
def test_build_includes_lazy_iteration_access_labels_hooks_and_snapshot(settings, monkeypatch):
    settings.DEBUG = False
    settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = "comment"
    calls = []

    class Label:
        def __str__(self):
            calls.append("label")
            query("shard")
            return "Counted label"

    class SnapshotText(str):
        def __str__(self):
            calls.append("snapshot")
            query()
            return super().__str__()

    def hook(ctx, node):
        calls.append("hook")
        query()
        return {"caption": SnapshotText("Detached")}

    def children(ctx):
        calls.append("children")
        query()
        yield NavNode(id="child", label="Child", url="/child/")

    def provider(ctx):
        calls.append("provider")
        query()
        yield NavNode(
            id="root",
            label=Label(),
            url="/root/",
            permission="app.view_publisher",
            metadata_hook=hook,
            children=children,
        )
        calls.append("exhausted")
        query("shard")

    ctx = context()

    def permission(value):
        calls.append("permission")
        query()
        return True

    monkeypatch.setattr(ctx.request.user, "has_perm", permission)
    query()  # Work before the operation must not appear in its record.
    result = Navigation(items=provider).resolve(ctx, name="counted")
    assert result.diagnostics["build"] == {
        "name": "counted",
        "operation": "build",
        "queries": 7,
        "databases": {"default": 5, "shard": 2},
    }
    assert calls == ["provider", "permission", "children", "label", "hook", "snapshot", "exhausted"]
    result.to_data()
    assert result.diagnostics["export"]["queries"] == 0
    assert len(calls) == 7


@pytest.mark.django_db
def test_export_scope_counts_conversion_but_not_earlier_build(settings):
    settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = "comment"
    result = declaration().resolve(context(), name="exporting")

    class QueryingList(list):
        def __iter__(self):
            query()
            return super().__iter__()

    result.nodes = QueryingList(result.nodes)
    assert result.to_data()[0]["id"] == "help"
    assert result.diagnostics["export"] == {
        "name": "exporting",
        "operation": "export",
        "queries": 1,
        "databases": {"default": 1},
    }
    assert result.diagnostics["build"]["queries"] == 1


@pytest.mark.django_db
def test_diagnostics_settings_are_read_at_each_operation(settings, caplog):
    settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = "off"
    result = declaration().resolve(context())
    caplog.set_level(logging.INFO, logger=LOGGER)
    settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = "log"
    result.to_data()
    assert records(caplog) == [{"name": "navigation", "operation": "export", "queries": 0, "databases": {}}]
    assert "build" not in result.diagnostics


@pytest.mark.parametrize("mode", [True, False, 1, "", "LOG", " log ", [], {}])
def test_diagnostics_malformed_modes_fail_before_provider(mode, settings):
    settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = mode

    def forbidden(ctx):
        pytest.fail("invalid diagnostic mode executed provider")

    with pytest.raises(ImproperlyConfigured, match="CRUD_VIEWS_NAVIGATION_DIAGNOSTICS"):
        Navigation(items=forbidden).resolve(context())


@pytest.mark.django_db
def test_diagnostics_exception_removes_all_wrappers(settings):
    settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = "comment"
    before = {connection.alias: list(connection.execute_wrappers) for connection in connections.all()}

    def broken(ctx):
        query()
        raise ValueError("provider failed")

    with pytest.raises(ValueError, match="provider failed"):
        Navigation(items=broken).resolve(context())
    assert {connection.alias: list(connection.execute_wrappers) for connection in connections.all()} == before
    assert declaration().resolve(context()).diagnostics["build"]["queries"] == 1


@pytest.mark.django_db
def test_nested_build_diagnostics_attribute_each_scope(settings, caplog):
    settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = "log"
    caplog.set_level(logging.INFO, logger=LOGGER)

    def outer(ctx):
        query()
        declaration().resolve(ctx, name="inner")
        yield NavNode(id="outer", label="Outer", url="/outer/")

    result = Navigation(items=outer).resolve(context(), name="outer")
    assert records(caplog) == [
        {"name": "inner", "operation": "build", "queries": 1, "databases": {"default": 1}},
        {"name": "outer", "operation": "build", "queries": 2, "databases": {"default": 2}},
    ]
    assert result.diagnostics["build"]["queries"] == 2
