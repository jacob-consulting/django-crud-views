"""Build the explicitly requested tree and export its retained result."""

from collections.abc import Mapping
from dataclasses import asdict
from math import isfinite

from django.core.exceptions import ImproperlyConfigured
from django.utils.text import capfirst
from django.utils.translation import gettext

from crud_views.lib import link_access

from . import NavNode, ResolvedNavigation, ResolvedNode
from ._diagnostics import collect, get_mode
from ._identity import crud_activity, current_location
from ._routes import crud_destination, crud_url, destination_kind, named_route_matches, ordinary_url


def _plain(value):
    """Resolve lazy text, dropping upstream SafeString trust."""
    return str.__str__(str(value))


def _provided(items, context, where):
    try:
        yield from items(context) if callable(items) else items
    except Exception as exc:
        exc.add_note(where)
        raise


def _json_snapshot(value, stack=None):
    """Copy strict JSON values without evaluating or stringifying application objects."""
    if value is None or isinstance(value, (bool, int)):
        return value
    if isinstance(value, str):
        return _plain(value)
    if isinstance(value, float) and isfinite(value):
        return value
    if not isinstance(value, (list, dict)):
        raise ImproperlyConfigured("Navigation metadata must contain only finite JSON values.")
    stack = set() if stack is None else stack
    if id(value) in stack:
        raise ImproperlyConfigured("Cyclic navigation metadata is unsupported.")
    stack.add(id(value))
    try:
        if isinstance(value, list):
            return [_json_snapshot(item, stack) for item in value]
        if any(not isinstance(key, str) for key in value):
            raise ImproperlyConfigured("Navigation metadata mappings require string keys.")
        return {_plain(key): _json_snapshot(item, stack) for key, item in value.items()}
    finally:
        stack.remove(id(value))


def _metadata(node, context, where):
    try:
        values = dict(node.node_attrs)
        if node.metadata_hook is not None:
            overrides = node.metadata_hook(context, node)
            if not isinstance(overrides, Mapping):
                raise ImproperlyConfigured("metadata_hook must return a mapping.")
            values.update(overrides)
        return _json_snapshot(values)
    except ImproperlyConfigured as exc:
        raise ImproperlyConfigured(f"{where}: {exc}") from exc
    except Exception as exc:
        exc.add_note(where)
        raise


def resolve_navigation(navigation, context, *, name):
    mode = get_mode()
    if mode == "off":
        return _resolve_navigation(navigation, context, name=name)
    with collect(name, "build", mode) as record:
        result = _resolve_navigation(navigation, context, name=name)
    result.diagnostics["build"] = record
    return result


def _resolve_navigation(navigation, context, *, name):
    seen = set()
    stack = set()
    location = current_location(context)

    def build(items, parent="items"):
        result = []
        for node in _provided(items, context, f"Navigation {name!r}, {parent}"):
            where = f"Navigation {name!r}, node {getattr(node, 'id', None)!r}"
            if not isinstance(node, NavNode) or not isinstance(node.id, str) or not node.id.strip():
                raise ImproperlyConfigured(f"{where}: expected a NavNode with a nonempty string id.")
            if id(node) in stack:
                raise ImproperlyConfigured(f"{where}: cyclic children.")
            if node.id in seen:
                raise ImproperlyConfigured(f"{where}: duplicate node id.")
            seen.add(node.id)
            try:
                kind = destination_kind(node)
                vs, target = crud_destination(node) if kind == "crud" else (None, None)
                active = False
                section = False
                current_page = False
                url = None
                if kind == "crud":
                    allowed = bool(
                        link_access.check_link_access(
                            target, context.request.user, obj=node.obj, known_ancestors=node.known_ancestors
                        )
                    )
                    if allowed:
                        url = crud_url(node, vs, target)
                        active, section = crud_activity(node, vs, target, location)
                        current_page = named_route_matches(url, context.request)
                elif kind in {"named", "literal"}:
                    url, active = ordinary_url(node, context.request, kind)
                    current_page = active
                    allowed = url is not None
                else:
                    allowed = True
            except ImproperlyConfigured as exc:
                raise ImproperlyConfigured(f"{where}: {exc}") from exc
            except Exception as exc:
                exc.add_note(where)
                raise
            if not allowed and navigation.hide_denied_branches:
                continue
            stack.add(id(node))
            try:
                children = build(node.children, f"node {node.id!r} children")
            finally:
                stack.remove(id(node))
            if (not allowed or kind == "group") and not children:
                continue
            label = node.label
            if label is None:
                if vs is None:
                    raise ImproperlyConfigured(f"{where}: ordinary URL and group labels are required.")
                if target.cv_object:
                    label = node.obj
                else:
                    if vs.verbose_name_plural is not None:
                        label = vs.verbose_name_plural
                    else:
                        label = vs.model._meta.verbose_name_plural
                    label = gettext(capfirst(label))
            if node.icon is not None:
                icon = node.icon
            elif vs is not None:
                icon = vs.icon_header
            else:
                icon = None
            result.append(
                ResolvedNode(
                    id=_plain(node.id),
                    label=_plain(label),
                    icon=_plain(icon) if icon is not None else None,
                    url=url,
                    active=active,
                    active_ancestor=section
                    or any(child.active or child.active_ancestor or child.current_page for child in children),
                    current_page=current_page,
                    metadata=_metadata(node, context, where),
                    children=children,
                )
            )
        return result

    label = navigation.label
    if label is None:
        label = (
            gettext("Navigation for %(object)s") % {"object": _plain(context.root)}
            if context.root is not None
            else name
        )
    return ResolvedNavigation(
        name=name,
        label=_plain(label),
        nodes=build(navigation.items),
        template=navigation.template,
        node_content_template=navigation.node_content_template,
    )


def navigation_data(result):
    mode = get_mode()
    if mode == "off":
        return [asdict(node) for node in result.nodes]
    with collect(result.name, "export", mode) as record:
        data = [asdict(node) for node in result.nodes]
    result.diagnostics["export"] = record
    return data
