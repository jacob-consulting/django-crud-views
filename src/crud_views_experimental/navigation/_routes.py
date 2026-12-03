"""Explicit destinations: no model loading, relationship traversal or request-kwarg fallback."""

from collections.abc import Mapping
from urllib.parse import unquote, urlsplit

from django.core.exceptions import ImproperlyConfigured
from django.urls import get_script_prefix, resolve, reverse

from crud_views.lib.ancestors import _walk_ancestors
from crud_views.lib.exceptions import ViewSetKeyFoundError, ViewSetNotFoundError
from crud_views.lib.viewset import ViewSet


def destination_kind(node):
    """Validate destination fields before checking permissions or reversing anything."""
    crud = node.viewset is not None or node.key is not None
    named, literal = node.url_name is not None, node.url is not None
    if sum((crud, named, literal)) > 1:
        raise ImproperlyConfigured("CRUD, named URL and literal URL destinations are mutually exclusive.")
    _validate_url_arguments(node)
    if crud:
        if node.viewset is None or not isinstance(node.key, str) or not node.key.strip():
            raise ImproperlyConfigured("A CRUD destination requires a ViewSet and a registered key.")
        if node.permission is not None or node.url_args:
            raise ImproperlyConfigured("CRUD uses its target's permission and explicit keyword coordinates.")
        return "crud"
    return _ordinary_destination_kind(node, named, literal)


def _validate_url_arguments(node):
    """Validate shared URL argument containers before destination-specific fields."""
    if node.url_kwargs is not None and not isinstance(node.url_kwargs, Mapping):
        raise ImproperlyConfigured("url_kwargs must be a mapping.")
    if not isinstance(node.url_args, (list, tuple)):
        raise ImproperlyConfigured("url_args must be a list or tuple.")
    if node.url_args and node.url_kwargs:
        raise ImproperlyConfigured("Supply URL arguments or keyword arguments, not both.")


def _ordinary_destination_kind(node, named, literal):
    """Reject CRUD-only fields before classifying a named URL, literal or group."""
    if node.obj is not None or node.known_ancestors:
        raise ImproperlyConfigured("Only CRUD destinations accept objects and ancestors.")
    if not named and (node.url_args or node.url_kwargs):
        raise ImproperlyConfigured("URL arguments require a named URL or CRUD destination.")
    if not (named or literal) and node.permission is not None:
        raise ImproperlyConfigured("permission is supported only on ordinary URL destinations.")
    if named and (not isinstance(node.url_name, str) or not node.url_name.strip()):
        raise ImproperlyConfigured("url_name must be a nonempty route name.")
    if named:
        return "named"
    if literal:
        return "literal"
    return "group"


def crud_destination(node):
    """Keep the selected registration key, including the existing list→card alias."""
    try:
        viewset = ViewSet.get_viewset(node.viewset) if isinstance(node.viewset, str) else node.viewset
        if not isinstance(viewset, ViewSet):
            raise ImproperlyConfigured("viewset must be a ViewSet name or instance.")
        target = viewset.get_view_class(node.key)
    except (ViewSetNotFoundError, ViewSetKeyFoundError) as exc:
        raise ImproperlyConfigured(str(exc)) from exc
    if target.cv_viewset is not viewset:
        raise ImproperlyConfigured("A destination must be registered with its own ViewSet.")
    if "get" not in target.http_method_names or not callable(getattr(target, "get", None)):
        raise ImproperlyConfigured(f"Destination {node.key!r} cannot handle GET.")
    return viewset, target


def _merge_coordinates(kwargs, values):
    """Merge explicit coordinates, retaining compatible string/integer spellings."""
    for key, value in values.items():
        if key in kwargs and str(kwargs[key]) != str(value):
            raise ImproperlyConfigured(f"Conflicting URL coordinate {key!r}.")
        kwargs[key] = value


def crud_url(node, viewset, target):
    """Reverse allowed targets from explicit coordinates; supplied objects are authoritative."""
    kwargs = dict(target.cv_get_url_extra_kwargs())
    _merge_coordinates(kwargs, node.url_kwargs or {})
    required = []
    if target.cv_object:
        required.append(viewset.pk_name)
        _merge_coordinates(kwargs, {viewset.pk_name: node.obj.pk})
    for index, (edge, _) in enumerate(_walk_ancestors(viewset)):
        key = edge.get_pk_name()
        required.append(key)
        ancestor = node.known_ancestors[index] if index < len(node.known_ancestors) else None
        if ancestor is not None:
            _merge_coordinates(kwargs, {key: ancestor.pk})
    for key in required:
        if key not in kwargs or kwargs[key] is None:
            raise ImproperlyConfigured(f"Missing explicit URL coordinate {key!r}.")
    return reverse(viewset.get_router_name(node.key), kwargs=kwargs)


def literal_url(value):
    """Support root-relative paths and absolute HTTP(S), excluding browser URL ambiguities."""
    if not isinstance(value, str) or not value or value != value.strip():
        raise ImproperlyConfigured("A literal URL must be a nonempty local path or absolute HTTP(S) URL.")
    if "\\" in value or any(ord(char) < 32 or 127 <= ord(char) < 160 for char in value) or value.startswith("//"):
        raise ImproperlyConfigured("Unsafe literal URL.")
    try:
        parts = urlsplit(value)
    except ValueError as exc:
        raise ImproperlyConfigured("Malformed literal URL.") from exc
    if not value.startswith("/") and (parts.scheme.lower() not in {"http", "https"} or not parts.netloc):
        raise ImproperlyConfigured("A literal URL must be a local path or absolute HTTP(S) URL.")
    return str.__str__(value)


def named_route_matches(url, request):
    """Normalize the destination through its converters; never manufacture current route metadata."""
    current = getattr(request, "resolver_match", None)
    if current is None:
        return False
    # reverse() quotes the script prefix too; resolve() needs decoded path_info.
    path_info = unquote(urlsplit(url).path).removeprefix(get_script_prefix())
    destination = resolve("/" + path_info)
    return (
        current.view_name == destination.view_name
        and current.args == destination.args
        and current.kwargs == destination.kwargs
    )


def ordinary_url(node, request, kind):
    """Return an allowed ordinary URL and its exact current-page state."""
    url = literal_url(node.url) if kind == "literal" else None
    if node.permission is not None and not request.user.has_perm(node.permission):
        return None, False
    if kind == "named":
        url = reverse(node.url_name, args=node.url_args or None, kwargs=node.url_kwargs or None)
        return url, named_route_matches(url, request)
    return url, url.startswith("/") and urlsplit(url).path == request.path_info
