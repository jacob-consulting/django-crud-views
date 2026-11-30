"""Inert declarations and explicit, call-time name lookup.

This module is imported by settings modules. Keep operational dependencies inside
the functions that need them; registration never reads Django settings.
"""

from collections.abc import Mapping
from typing import ClassVar

from django.core.exceptions import ImproperlyConfigured

from . import Navigation, NavigationContext

_REGISTRY = {}


def _validate_name(name):
    if not isinstance(name, str) or not name.strip():
        raise ImproperlyConfigured("Navigation name must be a nonempty string.")


def _raw_navigations():
    from django.conf import settings

    return getattr(settings, "CRUD_VIEWS_NAVS", {})


def register_navigation(name, navigation):
    """Register an app/theme declaration; repeating the same object is harmless."""
    _validate_name(name)
    if not isinstance(navigation, Navigation):
        raise ImproperlyConfigured(f"Navigation {name!r} must be a Navigation declaration.")
    if name in _REGISTRY and _REGISTRY[name] is not navigation:
        raise ImproperlyConfigured(f"Navigation {name!r} is already registered.")
    _REGISTRY[name] = navigation


def get_navigation(name):
    """Select one whole declaration from the current project overrides or registry."""
    from django.utils.module_loading import import_string

    _validate_name(name)
    overrides = _raw_navigations()
    if not isinstance(overrides, Mapping):
        raise ImproperlyConfigured("CRUD_VIEWS_NAVS must be a mapping of names to Navigation declarations.")
    if name in overrides:
        declaration = overrides[name]
    elif name in _REGISTRY:
        declaration = _REGISTRY[name]
    else:
        raise ImproperlyConfigured(f"Navigation {name!r} is unknown.")
    if isinstance(declaration, str):
        declaration = import_string(declaration)
    if not isinstance(declaration, Navigation):
        raise ImproperlyConfigured(f"Navigation {name!r} must resolve to a Navigation declaration.")
    return declaration


def resolve_navigation(name, context):
    """Build one registered name freshly; callers may reuse the returned result."""
    declaration = get_navigation(name)
    return declaration.resolve(_navigation_context(declaration, context), name=name)


def _owner_viewset(declaration):
    from crud_views.lib.exceptions import ViewSetNotFoundError
    from crud_views.lib.viewset import ViewSet

    owner = declaration.viewset
    try:
        owner = ViewSet.get_viewset(owner) if isinstance(owner, str) else owner
    except ViewSetNotFoundError as exc:
        raise ImproperlyConfigured(f"Navigation owner {owner!r} is not registered.") from exc
    if not isinstance(owner, ViewSet):
        raise ImproperlyConfigured("Navigation owner must be a ViewSet name or instance.")
    return owner


def _validate_attachment(owner, view):
    from crud_views.lib.ancestors import _walk_ancestors

    current = getattr(view, "cv_viewset", None)
    if current is owner:
        if not view.cv_object:
            raise ImproperlyConfigured(f"Navigation owner {owner.name!r} attachment must require an object.")
    elif current is None or not any(ancestor is owner for _, ancestor in _walk_ancestors(current)):
        raise ImproperlyConfigured(f"View is outside navigation owner {owner.name!r} ancestry.")


def _navigation_context(declaration, context):
    """Reuse guard objects; never infer relationships or load a missing root."""
    if declaration.viewset is None:
        return context
    from crud_views.lib.ancestors import _resolved_ancestor, _walk_ancestors

    owner = _owner_viewset(declaration)
    root, known = context.root, context.known_ancestors
    if context.view is not None:
        view = context.view
        _validate_attachment(owner, view)
        if root is None:
            root = getattr(view, "object", None) if view.cv_viewset is owner else _resolved_ancestor(view, owner.name)
            known = tuple(_resolved_ancestor(view, ancestor.name) for _, ancestor in _walk_ancestors(owner))
    if root is None:
        raise ImproperlyConfigured(f"Navigation owner {owner.name!r} is not resolved; supply an explicit root.")
    expected = owner.model if owner.is_resource else owner.model._meta.concrete_model
    if not isinstance(root, expected):
        raise ImproperlyConfigured(
            f"Navigation owner {owner.name!r} requires a root compatible with {expected.__name__}."
        )
    return NavigationContext(request=context.request, view=context.view, root=root, known_ancestors=known)


def _view_navigation(view, name):
    _validate_name(name)
    if not isinstance(view.cv_navigations, Mapping):
        raise ImproperlyConfigured("cv_navigations must be a mapping of local names to declarations or registry names.")
    if name not in view.cv_navigations:
        raise ImproperlyConfigured(f"Navigation {name!r} is not attached to this view.")
    declaration = view.cv_navigations[name]
    if isinstance(declaration, str):
        return get_navigation(declaration)
    if not isinstance(declaration, Navigation):
        raise ImproperlyConfigured(f"Navigation {name!r} must be a Navigation declaration or registry name.")
    return declaration


class CrudViewNavigationMixin:
    """Declare availability; only an explicit resolution runs navigation work."""

    cv_navigations: ClassVar[Mapping] = {}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cv_navigations"] = self.cv_navigations
        return context

    def cv_get_navigation_context(self, name):
        return _navigation_context(_view_navigation(self, name), NavigationContext(request=self.request, view=self))

    def cv_resolve_navigation(self, name):
        declaration = _view_navigation(self, name)
        return declaration.resolve(self.cv_get_navigation_context(name), name=name)
