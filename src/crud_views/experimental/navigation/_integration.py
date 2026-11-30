"""Inert declarations and explicit, call-time name lookup.

This module is imported by settings modules. Keep operational dependencies inside
the functions that need them; registration never reads Django settings.
"""

from collections.abc import Mapping
from typing import ClassVar

from django.core.exceptions import ImproperlyConfigured

from . import Navigation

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
    return get_navigation(name).resolve(context, name=name)


class CrudViewNavigationMixin:
    """Opt-in availability for named declarations (operations are defined below)."""

    cv_navigations: ClassVar[Mapping] = {}
