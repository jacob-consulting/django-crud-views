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
    template: str = "crud_views_experimental/navigation/navbar.html"
    node_content_template: str = "crud_views_experimental/navigation/node_content.html"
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
    # Latest measurement per operation: bounded bookkeeping, never node data.
    # An absent build record means it was unmeasured, not that it cost zero.
    diagnostics: dict = field(default_factory=dict)

    def to_data(self):
        """Return independent recursive copies without rerunning providers or hooks."""
        from ._resolver import navigation_data

        return navigation_data(self)

    def render(self, *, context=None, template=None, instance_id=None):
        from ._render import render_result

        return render_result(self, context=context, template=template, instance_id=instance_id)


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
