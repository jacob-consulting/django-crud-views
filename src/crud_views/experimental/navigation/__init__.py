"""Opt-in experimental navigation declarations and explicitly reusable results.

Importing and constructing these records requires no Django settings or app setup.
Providers, lazy labels and ViewSet names are evaluated only by ``resolve()``.
"""

from dataclasses import dataclass, field
from typing import Any


class NavNode:
    """One explicit destination or group; extra keyword arguments are metadata."""

    def __init__(
        self,
        *,
        id,
        label=None,
        icon=None,
        viewset=None,
        key=None,
        obj=None,
        known_ancestors=(),
        url_name=None,
        url_args=(),
        url_kwargs=None,
        url=None,
        permission=None,
        children=(),
        metadata_hook=None,
        **node_attrs,
    ):
        self.id = id
        self.label = label
        self.icon = icon
        self.viewset = viewset
        self.key = key
        self.obj = obj
        self.known_ancestors = known_ancestors
        self.url_name = url_name
        self.url_args = url_args
        self.url_kwargs = url_kwargs
        self.url = url
        self.permission = permission
        self.children = children
        self.metadata_hook = metadata_hook
        self.node_attrs = node_attrs


@dataclass(kw_only=True)
class NavigationContext:
    request: Any
    view: Any = None
    root: Any = None
    known_ancestors: Any = ()


@dataclass(kw_only=True)
class Navigation:
    items: Any
    viewset: Any = None
    hide_denied_branches: bool = False
    template: str = "crud_views/experimental/navigation/navbar.html"
    node_content_template: str = "crud_views/experimental/navigation/node_content.html"
    label: Any = None

    def resolve(self, context, *, name="navigation"):
        from ._resolver import resolve_navigation

        return resolve_navigation(self, context, name=name)


@dataclass(kw_only=True)
class ResolvedNode:
    """One retained node: plain display strings and a detached JSON metadata snapshot."""

    id: str
    label: str
    icon: str | None = None
    url: str | None = None
    active: bool = False
    active_ancestor: bool = False
    current_page: bool = False
    metadata: dict = field(default_factory=dict)
    children: list = field(default_factory=list)


@dataclass(kw_only=True)
class ResolvedNavigation:
    name: str
    label: str
    nodes: list
    template: str
    node_content_template: str

    def to_data(self):
        """Return independent recursive copies without rerunning providers or hooks."""
        from ._resolver import navigation_data

        return navigation_data(self)

    def render(self, *, context=None, template=None, instance_id=None):
        from uuid import uuid4

        from django.core.exceptions import ImproperlyConfigured
        from django.template.loader import render_to_string

        if instance_id is not None and (not isinstance(instance_id, str) or not instance_id.strip()):
            raise ImproperlyConfigured("Navigation instance_id must be a nonempty string.")
        data = context.flatten() if hasattr(context, "flatten") else dict(context or {})
        request = data.get("request", getattr(context, "request", None))
        data.update(navigation=self, nodes=self.nodes, instance_id=instance_id or f"navigation-{uuid4().hex}")
        return render_to_string(template or self.template, data, request=request)


# Integration definitions are settings-safe too; operational imports stay local.
from ._integration import CrudViewNavigationMixin, get_navigation, register_navigation, resolve_navigation  # noqa: E402

__all__ = [
    "CrudViewNavigationMixin",
    "NavNode",
    "Navigation",
    "NavigationContext",
    "ResolvedNavigation",
    "ResolvedNode",
    "get_navigation",
    "register_navigation",
    "resolve_navigation",
]
