"""Count actual navigation work independently of earlier queries and explicit reuse."""

import json
import logging
from itertools import permutations

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.db import connections
from django.test import override_settings
from django.test.utils import CaptureQueriesContext
from lxml import html

from crud_views_experimental.navigation import Navigation, NavNode
from tests.test1.app.models import Publisher
from tests.test1.test_experimental_navigation_access import context
from tests.test1.test_experimental_navigation_rendering import render_tag, templates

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
    assert "SELECT" not in caplog.text
    assert "private-query-parameter" not in caplog.text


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
    assert "diagnostics" not in json.dumps(data)
    assert "<!--" not in json.dumps(data)


@pytest.mark.django_db
def test_disabled_diagnostics_never_installs_or_constructs_collector(monkeypatch, settings):
    # Import the lazy consumers before patching, so neither captures a temporary
    # collector spy in its module globals and leaks it to subsequent tests.
    from crud_views_experimental.navigation import _diagnostics, _render, _resolver

    def forbidden(*args, **kwargs):
        pytest.fail("disabled diagnostics constructed a collector")

    settings.DEBUG = True
    settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = "off"
    for module in (_diagnostics, _render, _resolver):
        monkeypatch.setattr(module, "collect", forbidden)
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
@pytest.mark.parametrize("count", [1, 4])
def test_build_domain_provider_cost_is_separate_from_per_node_hooks(count, settings, record_property):
    settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = "comment"
    for index in range(count):
        Publisher.objects.create(name=f"Provided {index}")
    queryset = Publisher.objects.order_by("pk")
    assert queryset._result_cache is None

    def metadata(ctx, node):
        query(value="hook-only")
        return {"kept": True}

    def provider(ctx):
        for publisher in queryset:
            yield NavNode(id=str(publisher.pk), label=publisher.name, url="/publishers/", metadata_hook=metadata)

    with CaptureQueriesContext(connections["default"]) as capture:
        result = Navigation(items=provider).resolve(context(), name="provider-and-hooks")
    domain = sum('FROM "app_publisher"' in row["sql"] for row in capture)
    hooks = sum("hook-only" in row["sql"] for row in capture)
    assert domain == 1
    assert hooks == count
    assert len(capture) == 1 + count
    assert result.diagnostics["build"]["queries"] == 1 + count
    assert len(result.to_data()) == count
    record_property(
        "provider_costs",
        json.dumps({"nodes": count, "domain": domain, "hooks": hooks, "build": 1 + count, "export": 0}),
    )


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

    navigation = Navigation(items=forbidden)
    ctx = context()
    with pytest.raises(ImproperlyConfigured, match="CRUD_VIEWS_NAVIGATION_DIAGNOSTICS"):
        navigation.resolve(ctx)


@pytest.mark.django_db
def test_diagnostics_exception_removes_all_wrappers(settings):
    settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = "comment"
    before = {connection.alias: list(connection.execute_wrappers) for connection in connections.all()}

    def broken(ctx):
        query()
        raise ValueError("provider failed")

    navigation = Navigation(items=broken)
    ctx = context()
    with pytest.raises(ValueError, match="provider failed"):
        navigation.resolve(ctx)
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


def comment_record(markup):
    comments = html.fragment_fromstring(markup, create_parent="div").xpath(".//comment()")
    assert len(comments) == 1
    assert comments[0].text.startswith(" navigation ")
    return json.loads(comments[0].text.removeprefix(" navigation "))


@pytest.mark.django_db
def test_render_diagnostics_count_custom_template_separately(settings):
    settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = "comment"
    result = declaration().resolve(context(), name="custom")
    with templates({"query.html": "<p>{{ fetch }}</p>"}):
        markup = result.render(template="query.html", context={"fetch": lambda: query(value="Custom output")})
    summary = comment_record(markup)
    assert summary == {
        "name": "custom",
        "operation": "render",
        "queries": 1,
        "databases": {"default": 1},
        "original_build_queries": 1,
    }
    assert result.diagnostics["render"] == {
        "name": "custom",
        "operation": "render",
        "queries": 1,
        "databases": {"default": 1},
    }
    assert "<p>Custom output</p>" in markup


@pytest.mark.django_db
@pytest.mark.parametrize("mode", ["off", "log", "comment", "both"])
@pytest.mark.parametrize("order", list(permutations(("render", "render_tag", "to_data"))))
def test_diagnostics_result_consumption_orders_never_rebuild(mode, order, settings, caplog):
    settings.DEBUG = False
    settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = mode
    caplog.set_level(logging.INFO, logger=LOGGER)
    calls = []

    def hook(ctx, node):
        calls.append("hook")
        query()
        return {"progress": {"done": 1}}

    def provider(ctx):
        calls.append("provider")
        query()
        yield NavNode(id="help", label="Help", url="/help/", metadata_hook=hook)

    result = Navigation(items=provider).resolve(context(), name="reused")
    for operation in (*order, *order):
        value = render_tag(result) if operation == "render_tag" else getattr(result, operation)()
        if operation == "to_data":
            assert value[0]["metadata"] == {"progress": {"done": 1}}
            assert "diagnostics" not in json.dumps(value)
            assert "<!--" not in json.dumps(value)
        else:
            assert html.fragment_fromstring(value, create_parent="div").xpath(".//a/@href") == ["/help/"]
            if mode in ("comment", "both"):
                assert comment_record(value)["queries"] == 0
                assert comment_record(value)["original_build_queries"] == 2
            else:
                assert "<!-- navigation" not in value
    assert calls == ["provider", "hook"]
    if mode == "off":
        assert result.diagnostics == {}
    else:
        assert set(result.diagnostics) == {"build", "render", "export"}
        assert result.diagnostics["build"]["queries"] == 2
        assert result.diagnostics["render"]["queries"] == result.diagnostics["export"]["queries"] == 0
    logs = records(caplog)
    assert len(logs) == (7 if mode in ("log", "both") else 0)
    if logs:
        assert logs[0]["operation"] == "build"
        assert logs[0]["queries"] == 2
        assert all(record["queries"] == 0 for record in logs[1:])
        assert [record["operation"] for record in logs[1:]] == [
            "export" if op == "to_data" else "render" for op in (*order, *order)
        ]


@pytest.mark.parametrize("mode", ["off", "log", "comment", "both"])
def test_diagnostics_empty_result_is_exactly_empty_with_requested_logs(mode, settings, caplog):
    settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = mode
    caplog.set_level(logging.INFO, logger=LOGGER)
    result = Navigation(items=[NavNode(id="empty", label="Pruned group")]).resolve(context(), name="empty")
    for _ in range(2):
        assert result.render() == ""
        assert render_tag(result) == ""
        assert result.to_data() == []
    assert len(records(caplog)) == (7 if mode in ("log", "both") else 0)
    if mode != "off":
        assert result.diagnostics["render"]["queries"] == 0


@pytest.mark.django_db
def test_diagnostics_names_and_labels_cannot_inject_comments_or_log_lines(settings, caplog):
    settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = "both"
    caplog.set_level(logging.INFO, logger=LOGGER)
    name = "main--><script>leak()</script>\r\nforged\x00\u2028"
    label = "<!-- --><script>caption()</script>"
    result = Navigation(items=[NavNode(id="safe", label=label, url="/safe/")], label="Safe navigation").resolve(
        context(), name=name
    )
    markup = render_tag(result)
    assert comment_record(markup)["name"] == name
    document = html.fragment_fromstring(markup, create_parent="div")
    assert not document.xpath(".//script")
    assert document.xpath(".//a/text()")[0].strip() == label
    assert "--" not in document.xpath(".//comment()")[0].text
    assert ">" not in document.xpath(".//comment()")[0].text
    assert "\n" not in document.xpath(".//comment()")[0].text
    for captured in caplog.records:
        if captured.name == LOGGER:
            assert "\n" not in captured.getMessage()
            assert "\r" not in captured.getMessage()
            assert "\x00" not in captured.getMessage()
            assert "\u2028" not in captured.getMessage()
    assert [record["name"] for record in records(caplog)] == [name, name]


@pytest.mark.django_db
def test_diagnostics_multiple_names_and_unmeasured_original_build(settings, caplog):
    settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = "off"
    unmeasured = declaration().resolve(context(), name="earlier")
    settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = "both"
    caplog.set_level(logging.INFO, logger=LOGGER)
    current = declaration().resolve(context(), name="current")
    assert comment_record(unmeasured.render())["original_build_queries"] is None
    assert comment_record(current.render())["original_build_queries"] == 1
    assert [(record["name"], record["operation"], record["queries"]) for record in records(caplog)] == [
        ("current", "build", 1),
        ("earlier", "render", 0),
        ("current", "render", 0),
    ]


@pytest.mark.parametrize("mode", [True, False, 0, "", "LOG", " log ", [], {}])
def test_diagnostics_mode_check_is_metadata_only(mode, settings, monkeypatch):
    from crud_views_experimental.navigation import _integration

    def forbidden(ctx):
        pytest.fail("system check ran a provider")

    monkeypatch.setattr(_integration, "_REGISTRY", {})
    settings.CRUD_VIEWS_NAVS = {"safe": Navigation(items=forbidden), "unused": "absent.module.declaration"}
    settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = mode
    messages = _integration.check_navigations()
    assert [message.id for message in messages] == ["experimental_navigation.E005"]
    assert "CRUD_VIEWS_NAVIGATION_DIAGNOSTICS" in str(messages[0])
    settings.CRUD_VIEWS_NAVS = {}
    assert [message.id for message in _integration.check_navigations()] == ["experimental_navigation.E005"]


@pytest.mark.parametrize("mode", [None, "off", "log", "comment", "both"])
def test_diagnostics_mode_check_accepts_supported_settings(mode, settings, monkeypatch):
    from crud_views_experimental.navigation import _integration

    monkeypatch.setattr(_integration, "_REGISTRY", {})
    settings.CRUD_VIEWS_NAVS = {}
    settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = mode
    assert _integration.check_navigations() == []
