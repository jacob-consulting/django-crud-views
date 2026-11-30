"""Build the explicitly requested tree and export its retained result."""

from dataclasses import asdict

from django.core.exceptions import ImproperlyConfigured
from django.urls import reverse
from django.utils.text import capfirst
from django.utils.translation import gettext

from crud_views.lib import link_access
from crud_views.lib.viewset import ViewSet

from . import NavNode, ResolvedNavigation, ResolvedNode


def _plain(value):
    """Resolve lazy text, dropping upstream SafeString trust."""
    return str.__str__(str(value))


def resolve_navigation(navigation, context, *, name):
    seen = set()

    def build(items):
        items = items(context) if callable(items) else items
        result = []
        for node in items:
            where = f"Navigation {name!r}, node {getattr(node, 'id', None)!r}"
            if not isinstance(node, NavNode) or not isinstance(node.id, str) or not node.id.strip():
                raise ImproperlyConfigured(f"{where}: expected a NavNode with a nonempty string id.")
            if node.id in seen:
                raise ImproperlyConfigured(f"{where}: duplicate node id or cyclic children.")
            seen.add(node.id)
            vs = ViewSet.get_viewset(node.viewset) if isinstance(node.viewset, str) else node.viewset
            target = vs.get_view_class(node.key)
            allowed = link_access.check_link_access(
                target, context.request.user, obj=node.obj, known_ancestors=node.known_ancestors
            )
            if not allowed and navigation.hide_denied_branches:
                continue
            children = build(node.children)
            if not allowed and not children:
                continue
            kwargs = dict(target.cv_get_url_extra_kwargs())
            if target.cv_object:
                kwargs[vs.pk_name] = node.obj.pk
            url = reverse(vs.get_router_name(node.key), kwargs=kwargs) if allowed else None
            label = node.label
            if label is None:
                label = (
                    node.obj
                    if target.cv_object
                    else capfirst(vs.verbose_name_plural or vs.model._meta.verbose_name_plural)
                )
            result.append(
                ResolvedNode(
                    id=_plain(node.id),
                    label=_plain(label),
                    icon=_plain(node.icon if node.icon is not None else vs.icon_header)
                    if (node.icon is not None or vs.icon_header is not None)
                    else None,
                    url=url,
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
