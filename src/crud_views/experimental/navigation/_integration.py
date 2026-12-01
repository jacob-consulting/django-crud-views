"""Inert declarations and explicit, call-time name lookup.

This module is imported by settings modules. Keep operational dependencies inside
the functions that need them; registration never reads Django settings.
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from inspect import isasyncgenfunction, iscoroutinefunction, signature
from typing import ClassVar

from django.core.exceptions import ImproperlyConfigured

from . import Navigation, NavigationContext, NavNode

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

    @classmethod
    def checks(cls):
        yield from super().checks()
        yield _AttachedNavigationCheck(cls)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cv_navigations"] = self.cv_navigations
        return context

    def cv_get_navigation_context(self, name):
        return _navigation_context(_view_navigation(self, name), NavigationContext(request=self.request, view=self))

    def cv_resolve_navigation(self, name):
        declaration = _view_navigation(self, name)
        return declaration.resolve(self.cv_get_navigation_context(name), name=name)


def _error(code, where, message):
    from django.core.checks import Error

    return Error(f"{where}: {message}", id=f"experimental_navigation.{code}")


def _callable_messages(value, count, where):
    if not callable(value) or iscoroutinefunction(value) or isasyncgenfunction(value):
        yield _error("E001", where, "must be a synchronous callable")
        return
    try:
        parameters = signature(value)
    except (TypeError, ValueError):
        return  # Some extension callables have no signature; runtime remains authoritative.
    try:
        parameters.bind(*([None] * count))
    except TypeError:
        yield _error("E001", where, f"must accept {count} positional argument(s)")


def _declaration_messages(declaration, where, *, completed, view=None):
    """Inspect explicit list/tuple branches only; never consume application iterables."""
    from django.template import TemplateDoesNotExist
    from django.template.loader import get_template

    from ._routes import crud_destination, destination_kind, literal_url

    if not isinstance(declaration, Navigation):
        yield _error("E001", where, "must be a Navigation declaration")
        return
    if type(declaration.hide_denied_branches) is not bool:
        yield _error("E001", where, "hide_denied_branches must be a boolean")
    for field in ("template", "node_content_template"):
        value = getattr(declaration, field)
        if not isinstance(value, str) or not value.strip():
            yield _error("E004", where, f"{field} must be a nonempty template name")
            continue
        try:
            get_template(value)
        except TemplateDoesNotExist:
            yield _error("E004", where, f"{field} {value!r} does not exist")
    if declaration.viewset is not None and completed:
        try:
            owner = _owner_viewset(declaration)
            if view is not None:
                _validate_attachment(owner, view)
        except ImproperlyConfigured as exc:
            yield _error("E003", where, str(exc))

    seen, stack = set(), set()

    def inspect_items(items, location):
        if callable(items):
            yield from _callable_messages(items, 1, location)
            return
        if isinstance(items, (str, bytes, Mapping)) or not isinstance(items, Iterable):
            yield _error("E001", location, "must be a finite node iterable or callable(context)")
            return
        if not isinstance(items, (list, tuple)):
            return  # Generator/QuerySet/custom iterable: evaluation belongs to resolution.
        for index, node in enumerate(items):
            node_where = f"{location}[{index}]"
            if not isinstance(node, NavNode) or not isinstance(node.id, str) or not node.id.strip():
                yield _error("E001", node_where, "expected a NavNode with a nonempty string id")
                continue
            node_where += f" ({node.id!r})"
            if id(node) in stack:
                yield _error("E001", node_where, "cyclic children")
                continue
            if node.id in seen:
                yield _error("E001", node_where, "duplicate node id")
            seen.add(node.id)
            if node.metadata_hook is not None:
                yield from _callable_messages(node.metadata_hook, 2, f"{node_where} metadata_hook")
            try:
                # Reject containers before destination_kind can truth-test them.
                if not isinstance(node.known_ancestors, (list, tuple)):
                    raise ImproperlyConfigured("known_ancestors must be a list or tuple")
                if node.permission is not None and (
                    not isinstance(node.permission, str) or not node.permission.strip()
                ):
                    raise ImproperlyConfigured("permission must be a nonempty Django permission name")
                kind = destination_kind(node)
                if kind == "literal":
                    literal_url(node.url)
                elif kind == "crud" and completed:
                    _, target = crud_destination(node)
                    if bool(target.cv_object) != (node.obj is not None):
                        raise ImproperlyConfigured("object presence must match the selected target's cv_object")
            except ImproperlyConfigured as exc:
                yield _error("E002", node_where, str(exc))
            stack.add(id(node))
            yield from inspect_items(node.children, f"{node_where} children")
            stack.remove(id(node))

    yield from inspect_items(declaration.items, f"{where} items")


def _setting_messages(overrides):
    if not isinstance(overrides, Mapping):
        yield _error("E001", "CRUD_VIEWS_NAVS", "must be a mapping of names to Navigation values or dotted paths")
        return
    for name, value in overrides.items():
        if not isinstance(name, str) or not name.strip():
            yield _error("E001", "CRUD_VIEWS_NAVS", "names must be nonempty strings")
        elif not isinstance(value, (Navigation, str)):
            yield _error("E001", f"CRUD_VIEWS_NAVS[{name!r}]", "must be a Navigation value or dotted path")
        elif isinstance(value, str):
            module, separator, attribute = value.rpartition(".")
            if not separator or not module or not attribute:
                yield _error("E001", f"CRUD_VIEWS_NAVS[{name!r}]", "must be a nonempty dotted declaration path")


def check_navigations(app_configs=None, **kwargs):
    """AppConfig registers this function; only a later explicit check inspects settings."""
    from crud_views.checks import _url_configuration_loaded

    from ._diagnostics import get_mode

    overrides = _raw_navigations()
    messages = list(_setting_messages(overrides))
    try:
        get_mode()
    except ImproperlyConfigured as exc:
        messages.append(_error("E005", "Navigation diagnostics", str(exc)))
    declarations = {**_REGISTRY, **(overrides if isinstance(overrides, Mapping) else {})}
    if not declarations:
        return messages
    completed = _url_configuration_loaded()
    for name, declaration in declarations.items():
        # Dotted values are deliberately not imported by checks, even if selected.
        if isinstance(declaration, Navigation) and isinstance(name, str) and name.strip():
            messages.extend(_declaration_messages(declaration, f"Navigation {name!r}", completed=completed))
    return messages


@dataclass
class _AttachedNavigationCheck:
    """The cooperative CrudView check protocol needs only messages()."""

    context: type

    def messages(self):
        from crud_views.checks import _url_configuration_loaded

        cls = self.context
        mapping = cls.cv_navigations
        if not isinstance(mapping, Mapping):
            yield _error("E001", cls.__name__, "cv_navigations must be a mapping")
            return
        completed = _url_configuration_loaded(load=False)
        overrides = _raw_navigations()
        for name, declaration in mapping.items():
            where = f"{cls.__name__} navigation"
            if not isinstance(name, str) or not name.strip():
                yield _error("E001", where, "local names must be nonempty strings")
                continue
            where += f" {name!r}"
            if isinstance(declaration, str):
                reference = declaration
                declaration = (
                    overrides.get(reference)
                    if isinstance(overrides, Mapping) and reference in overrides
                    else _REGISTRY.get(reference)
                )
                if declaration is None:
                    yield _error("E001", where, f"registry name {reference!r} is unknown")
                    continue
                if isinstance(declaration, str):
                    continue  # Never import a dotted setting just to inspect an unused attachment.
            yield from _declaration_messages(declaration, where, completed=completed, view=cls)
