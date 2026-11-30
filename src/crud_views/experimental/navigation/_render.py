"""Presentation-only copies of an explicitly resolved navigation."""

import json
import warnings
from uuid import uuid4

from django.core.exceptions import ImproperlyConfigured
from django.template.loader import render_to_string
from django.utils.safestring import mark_safe
from django.utils.translation import gettext

from ._diagnostics import collect, get_mode, render_comment
from ._resolver import _json_snapshot, _plain

_TOP_TEMPLATE = "crud_views/experimental/navigation/navbar.html"


def _display_nodes(nodes, render_id, depth=0):
    """Drop upstream HTML trust and add DOM coordinates without changing exported records."""
    return [
        {
            "id": _plain(node.id),
            "label": _plain(node.label),
            "icon": _plain(node.icon) if node.icon else None,
            "url": _plain(node.url) if node.url else None,
            "active": node.active,
            "active_ancestor": node.active_ancestor,
            "current_page": node.current_page,
            "metadata": _json_snapshot(node.metadata),
            "depth": depth,
            "panel_id": f"{render_id}-panel-{node.id.encode('utf-8').hex()}",
            "initial_open": depth == 0 or node.active or node.active_ancestor or node.current_page,
            "expand_label": gettext("Expand %(label)s") % {"label": _plain(node.label)},
            "collapse_label": gettext("Collapse %(label)s") % {"label": _plain(node.label)},
            "toggle_labels": json.dumps(
                {
                    "expand": gettext("Expand %(label)s") % {"label": _plain(node.label)},
                    "collapse": gettext("Collapse %(label)s") % {"label": _plain(node.label)},
                }
            ),
            "children": _display_nodes(node.children, render_id, depth + 1),
        }
        for node in nodes
    ]


def _top_projection(nodes, name):
    """Flatten only dropdown contents, keeping group destinations as separate links."""
    flattened = False

    def entries(children):
        nonlocal flattened
        for node in children:
            if node["children"]:
                flattened = True
                yield {**node, "children": [], "url": None, "heading": True}
                if node["url"]:
                    yield {**node, "children": []}
                yield from entries(node["children"])
            else:
                yield node

    projected = [{**node, "children": list(entries(node["children"]))} for node in nodes]
    if flattened:
        warnings.warn(
            f"Navigation '{name}' exceeds one dropdown level; the top menu display was flattened. "
            "Use the tree renderer to retain visible nesting.",
            RuntimeWarning,
            stacklevel=3,
        )
    return projected


def render_result(result, *, context=None, template=None, instance_id=None):
    """Render retained content; never resolve destinations or execute application hooks."""
    mode = get_mode()
    if mode == "off":
        return _render_result(result, context=context, template=template, instance_id=instance_id)
    with collect(result.name, "render", mode) as record:
        rendered = _render_result(result, context=context, template=template, instance_id=instance_id)
    result.diagnostics["render"] = record
    if result.nodes and mode in ("comment", "both"):
        # Django rendered the body; render_comment encodes every comment delimiter.
        return mark_safe(rendered + render_comment(record, result.diagnostics.get("build")))
    return rendered


def _render_result(result, *, context=None, template=None, instance_id=None):
    if instance_id is not None and (not isinstance(instance_id, str) or not instance_id.strip()):
        raise ImproperlyConfigured("Navigation instance_id must be a nonempty string.")
    if not result.nodes:
        return ""
    # Hex encoding is injective and safe in IDs/selectors, including arbitrary Unicode node IDs.
    render_id = f"cv-navigation-{(instance_id or uuid4().hex).encode('utf-8').hex()}"
    selected_template = template or result.template
    nodes = _display_nodes(result.nodes, render_id)
    if selected_template == _TOP_TEMPLATE:
        nodes = _top_projection(nodes, result.name)
    data = context.flatten() if hasattr(context, "flatten") else dict(context or {})
    request = data.get("request", getattr(context, "request", None))
    data.update(
        navigation=result,
        nodes=nodes,
        render_id=render_id,
        node_content_template=result.node_content_template,
    )
    if request is not None:
        data["request"] = request
    return render_to_string(selected_template, data, request=request)
