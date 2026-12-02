"""Experimental navigation resolves once for a real response and data export."""

import importlib
import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.http import HttpResponse
from django.template import Context, Template
from django.urls import reverse
from django.utils.safestring import mark_safe
from lxml import html

from crud_views.lib import link_access
from crud_views.lib.views import DetailView, DetailViewPermissionRequired
from crud_views.lib.viewset import ViewSet
from tests.test1.app.models import Publisher
from tests.test1.test_ancestor_authorization import _user, isolated_routes


def navigation_api():
    """Report the new public API as an assertion until the package exists."""
    try:
        api = importlib.import_module("crud_views_experimental.navigation")
    except ModuleNotFoundError as exc:
        if exc.name not in {"crud_views_experimental", "crud_views_experimental.navigation"}:
            raise
        api = None
    assert api is not None, "The experimental shared navigation resolver must be available"
    return api


@pytest.mark.django_db
def test_registered_destination_tracer(client, monkeypatch):
    api = navigation_api()
    provider_calls = []
    retained = []

    def build(suffix):
        vs = ViewSet(model=Publisher, name=f"navtracer{suffix}")

        class Destination(DetailViewPermissionRequired):
            cv_viewset = vs
            cv_context_actions = []

        def provider(context):
            provider_calls.append(context)
            return [api.NavNode(id="publisher", viewset=vs, key="detail", obj=context.view.object)]

        navigation = api.Navigation(items=provider, template="crud_views_experimental/navigation/tree.html")

        class Host(DetailView):
            cv_viewset = vs
            cv_key = "host"
            cv_path = "host"
            cv_context_actions = []

            def render_to_response(self, context, **kwargs):
                result = navigation.resolve(api.NavigationContext(request=self.request, view=self), name="tracer")
                retained.append(result)
                markup = Template(
                    "{% load crud_views_experimental_navigation %}{% render_navigation result %}"
                    '{{ exported|json_script:"navigation-data" }}'
                ).render(Context({**context, "result": result, "exported": result.to_data()}))
                return HttpResponse(markup)

        return SimpleNamespace(vs=vs, target=Destination, navigation=navigation), [vs]

    with isolated_routes(build) as routes:
        publisher = Publisher.objects.create(name='<script>alert("caption")</script>')
        allowed = _user("nav_allowed", (Publisher, "view"))
        client.force_login(allowed)
        checker = Mock(wraps=link_access.check_link_access)
        monkeypatch.setattr(link_access, "check_link_access", checker)
        response = client.get(reverse(routes.vs.get_router_name("host"), kwargs={"pk": publisher.pk}))
        assert response.status_code == 200
        document = html.fromstring(response.content)
        anchors = document.xpath("//a")
        url = reverse(routes.vs.get_router_name("detail"), kwargs={"pk": publisher.pk})
        assert [(anchor.text.strip(), anchor.get("href")) for anchor in anchors] == [(publisher.name, url)]
        assert [suffix.text_content().strip() for suffix in anchors[0].xpath("./span")] == ["Current item"]
        assert not document.xpath("//script[not(@type='application/json')]")
        exported = json.loads(document.xpath("//script[@id='navigation-data']/text()")[0])
        assert exported == retained[-1].to_data()
        assert exported[0]["url"] == url
        assert len(provider_calls) == checker.call_count == 1
        checker.assert_called_once_with(
            routes.target, provider_calls[0].request.user, obj=provider_calls[0].view.object, known_ancestors=()
        )
        retained[-1].render()
        retained[-1].to_data()
        assert len(provider_calls) == checker.call_count == 1

        denied = _user("nav_denied")
        client.force_login(denied)
        response = client.get(reverse(routes.vs.get_router_name("host"), kwargs={"pk": publisher.pk}))
        assert response.status_code == 200
        assert not html.fromstring(response.content).xpath("//a")
        assert retained[-1].to_data() == []
        assert len(provider_calls) == checker.call_count == 2
        assert client.get(url).status_code == 403


def test_declarations_preserve_values_until_resolution():
    api = navigation_api()
    provider = Mock(side_effect=AssertionError("eager provider"))
    caption = mark_safe("<b>caption</b>")
    node = api.NavNode(id="later", label=caption, children=provider, progress={"count": 3})
    navigation = api.Navigation(items=provider)
    assert node.label is caption
    assert node.children is provider
    assert navigation.items is provider
    provider.assert_not_called()


def context_for_tree():
    api = navigation_api()
    return api.NavigationContext(request=SimpleNamespace(user=Mock(), path_info="/elsewhere/"))


def test_provider_tree_metadata_snapshot_and_fresh_resolution():
    api = navigation_api()
    calls = []
    data = {"nested": [mark_safe("<b>original</b>")], "unchanged": True}
    hook_data = {"count": 4}

    def hook(context, node):
        calls.append(("hook", node.id))
        return {"progress": hook_data, "caption": mark_safe("<i>hook</i>")}

    leaf = api.NavNode(id="leaf", label="Leaf", url="/leaf/", metadata_hook=hook, progress=data, nullable=None)

    def children(context):
        calls.append("children")
        yield leaf
        calls.append("children exhausted")

    def provider(context):
        calls.append("provider")
        yield api.NavNode(id="root", label="Root", children=children, progress=data)
        yield api.NavNode(id="last", label="Last", url="/last/")
        calls.append("provider exhausted")

    navigation = api.Navigation(items=provider, template="crud_views_experimental/navigation/tree.html")
    result = navigation.resolve(context_for_tree())
    assert [node.id for node in result.nodes] == ["root", "last"]
    root = result.nodes[0]
    assert root.metadata == {"progress": data}
    assert root.children[0].metadata == {"progress": {"count": 4}, "caption": "<i>hook</i>", "nullable": None}
    assert type(root.metadata["progress"]["nested"][0]) is str
    assert type(root.children[0].metadata["caption"]) is str
    assert leaf.node_attrs == {"progress": data, "nullable": None}
    expected_calls = ["provider", "children", ("hook", "leaf"), "children exhausted", "provider exhausted"]
    assert calls == expected_calls
    data["nested"].append("later")
    hook_data["count"] = 8
    exported = result.to_data()
    exported[0]["metadata"]["progress"]["nested"].append("consumer")
    exported[0]["children"][0]["metadata"]["progress"]["count"] = 99
    result.render()
    assert root.metadata["progress"]["nested"] == ["<b>original</b>"]
    assert result.to_data()[0]["children"][0]["metadata"]["progress"] == {"count": 4}
    assert calls == expected_calls
    fresh = navigation.resolve(context_for_tree())
    assert fresh.nodes[0].metadata["progress"]["nested"] == ["<b>original</b>", "later"]
    assert fresh.nodes[0].children[0].metadata["progress"] == {"count": 8}
    assert calls == expected_calls * 2


@pytest.mark.parametrize("prune", [False, True])
def test_denied_branches_and_empty_groups_only_hook_retained_nodes(prune):
    api = navigation_api()
    hook = Mock(return_value={"aggregate": 9})
    child_provider = Mock(
        return_value=[api.NavNode(id="allowed", label="Allowed", url="/allowed/", metadata_hook=hook)]
    )
    nodes = [
        api.NavNode(
            id="denied",
            label="Denied",
            url="/secret/",
            permission="secret",
            children=child_provider,
            metadata_hook=hook,
        ),
        api.NavNode(id="leaf", label="Denied leaf", url="/hidden/", permission="secret", metadata_hook=hook),
        api.NavNode(id="empty", label="Empty", metadata_hook=hook),
        api.NavNode(
            id="empty-parent",
            label="Empty parent",
            children=[api.NavNode(id="empty-child", label="Empty")],
            metadata_hook=hook,
        ),
    ]
    context = context_for_tree()
    context.request.user.has_perm.return_value = False
    result = api.Navigation(items=nodes, hide_denied_branches=prune).resolve(context)
    if prune:
        assert result.nodes == []
        child_provider.assert_not_called()
        hook.assert_not_called()
    else:
        assert [node.id for node in result.nodes] == ["denied"]
        assert result.nodes[0].url is None
        assert result.nodes[0].metadata == {"aggregate": 9}
        assert [call.args[1].id for call in hook.call_args_list] == ["allowed", "denied"]
        exported = json.dumps(result.to_data())
        assert "/allowed/" in exported
        assert "/secret/" not in exported
        assert "/hidden/" not in exported


@pytest.mark.parametrize(
    "value",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
        {1: "bad"},
        (1, 2),
        {1, 2},
        object(),
        lambda: None,
        Publisher(name="unsaved"),
        Publisher.objects.all(),
    ],
)
def test_metadata_rejects_non_json_values_without_evaluation(value):
    api = navigation_api()
    node = api.NavNode(id="invalid", label="Invalid", url="/ok/", value=value)
    navigation = api.Navigation(items=[node])
    context = context_for_tree()
    with pytest.raises(ImproperlyConfigured, match="metadata"):
        navigation.resolve(context)


@pytest.mark.parametrize("hook_result", [None, [], "bad"])
def test_metadata_hook_requires_mapping(hook_result):
    api = navigation_api()
    node = api.NavNode(id="invalid", label="Invalid", url="/ok/", metadata_hook=lambda context, node: hook_result)
    navigation = api.Navigation(items=[node])
    context = context_for_tree()
    with pytest.raises(ImproperlyConfigured, match="mapping"):
        navigation.resolve(context)


def test_metadata_cycles_fail_but_shared_containers_are_snapshotted():
    api = navigation_api()
    shared = [None, True, 3, 1.5, "text", {"key": []}]
    node = api.NavNode(id="shared", label="Shared", url="/ok/", a=shared, b=shared)
    result = api.Navigation(items=[node]).resolve(context_for_tree())
    assert result.nodes[0].metadata == {"a": shared, "b": shared}
    result.nodes[0].metadata["a"].append("new")
    assert result.nodes[0].metadata["b"] == shared
    shared.append(shared)
    navigation = api.Navigation(items=[node])
    context = context_for_tree()
    with pytest.raises(ImproperlyConfigured, match=r"(?i)cycl.*metadata|metadata.*cycl"):
        navigation.resolve(context)


@pytest.mark.parametrize("cycle", [False, True])
def test_evaluated_tree_rejects_repeated_ids_and_cycles(cycle):
    api = navigation_api()
    parent = api.NavNode(id="parent", label="Parent")
    parent.children = [parent if cycle else api.NavNode(id="parent", label="Duplicate", url="/ok/")]
    navigation = api.Navigation(items=[parent])
    context = context_for_tree()
    with pytest.raises(ImproperlyConfigured, match=r"duplicate|cycl"):
        navigation.resolve(context)


def test_pruned_branch_does_not_evaluate_children_or_metadata():
    api = navigation_api()
    forbidden = Mock(side_effect=AssertionError("Pruned work executed"))
    context = context_for_tree()
    context.request.user.has_perm.return_value = False
    node = api.NavNode(
        id="denied",
        label="Denied",
        url="/secret/",
        permission="secret",
        children=forbidden,
        metadata_hook=forbidden,
        invalid=object(),
    )
    assert api.Navigation(items=[node], hide_denied_branches=True).resolve(context).nodes == []
    forbidden.assert_not_called()


def test_duplicate_id_on_removed_node_still_fails_for_full_evaluated_tree():
    api = navigation_api()
    context = context_for_tree()
    context.request.user.has_perm.return_value = False
    nodes = [
        api.NavNode(id="repeat", label="Denied", url="/denied/", permission="secret"),
        api.NavNode(id="repeat", label="Allowed", url="/allowed/"),
    ]
    navigation = api.Navigation(items=nodes)
    with pytest.raises(ImproperlyConfigured, match="duplicate"):
        navigation.resolve(context)
