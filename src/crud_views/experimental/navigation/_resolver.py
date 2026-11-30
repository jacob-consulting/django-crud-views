"""Build the explicitly requested tree and export its retained result."""

from dataclasses import asdict

from django.core.exceptions import ImproperlyConfigured
from django.utils.text import capfirst
from django.utils.translation import gettext

from crud_views.lib import link_access

from . import NavNode, ResolvedNavigation, ResolvedNode
from ._routes import crud_destination, crud_url, destination_kind, ordinary_url


def _plain(value):
    """Resolve lazy text, dropping upstream SafeString trust."""
    return str.__str__(str(value))


def _provided(items, context, where):
    try:
        yield from items(context) if callable(items) else items
    except Exception as exc:
        exc.add_note(where)
        raise


def resolve_navigation(navigation, context, *, name):
    seen = set()

    def build(items, parent="items"):
        result = []
        for node in _provided(items, context, f"Navigation {name!r}, {parent}"):
            where = f"Navigation {name!r}, node {getattr(node, 'id', None)!r}"
            if not isinstance(node, NavNode) or not isinstance(node.id, str) or not node.id.strip():
                raise ImproperlyConfigured(f"{where}: expected a NavNode with a nonempty string id.")
            if node.id in seen:
                raise ImproperlyConfigured(f"{where}: duplicate node id or cyclic children.")
            seen.add(node.id)
            try:
                kind = destination_kind(node)
                vs, target = crud_destination(node) if kind == "crud" else (None, None)
                active = False
                url = None
                if kind == "crud":
                    allowed = bool(
                        link_access.check_link_access(
                            target, context.request.user, obj=node.obj, known_ancestors=node.known_ancestors
                        )
                    )
                    if allowed:
                        url = crud_url(node, vs, target)
                elif kind in {"named", "literal"}:
                    url, active = ordinary_url(node, context.request, kind)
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
            children = build(node.children, f"node {node.id!r} children")
            if not allowed and not children:
                continue
            label = node.label
            if label is None:
                if vs is None:
                    raise ImproperlyConfigured(f"{where}: ordinary URL and group labels are required.")
                label = (
                    node.obj
                    if target.cv_object
                    else gettext(
                        capfirst(
                            vs.verbose_name_plural
                            if vs.verbose_name_plural is not None
                            else vs.model._meta.verbose_name_plural
                        )
                    )
                )
            icon = node.icon if node.icon is not None else vs.icon_header if vs is not None else None
            result.append(
                ResolvedNode(
                    id=_plain(node.id),
                    label=_plain(label),
                    icon=_plain(icon) if icon is not None else None,
                    url=url,
                    active=active,
                    current_page=active,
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
    return [asdict(node) for node in result.nodes]
