"""Layered button class table: defaults, theme layer and ``CRUD_VIEWS_BUTTON_CLASSES``, keyed ``location:slot[:mode]``.

A mode key (``card:tertiary:icon``) is read in preference to its base key when it is present; see get_button_class.
"""

from collections.abc import Mapping
from dataclasses import dataclass

from django.apps import apps
from django.conf import settings
from django.core.checks import CheckMessage, Error
from django.core.checks import Warning as DjangoWarning
from django.core.exceptions import ImproperlyConfigured
from django.core.signals import setting_changed
from django.dispatch import receiver
from django.utils.translation import gettext, gettext_noop

_CONTEXT_BUTTON_CLASSES = "btn btn-outline-primary btn-lg"
_LIST_BUTTON_CLASSES = "btn btn-outline-primary btn-xs"
_ICON_HOST_TEMPLATE = "{name_class}"

DEFAULT_BUTTON_CLASSES: dict[str, str | None] = {
    "heading:size-1": "h1",
    "heading:size-2": "h2",
    "heading:size-3": "h3",
    "heading:size-4": "h4",
    "heading:size-5": "h5",
    "heading:size-6": "h6",
    "heading:icon-host": _ICON_HOST_TEMPLATE,
    "heading:icon-inline": "me-2",
    "heading-page:icon-inline": "",
    "heading-modal:icon-inline": "",
    "context:primary": _CONTEXT_BUTTON_CLASSES,
    "context:secondary": _CONTEXT_BUTTON_CLASSES,
    "context:tertiary": _CONTEXT_BUTTON_CLASSES,
    "context:danger": _CONTEXT_BUTTON_CLASSES,
    "list:primary": _LIST_BUTTON_CLASSES,
    "list:secondary": _LIST_BUTTON_CLASSES,
    "list:tertiary": _LIST_BUTTON_CLASSES,
    "list:danger": _LIST_BUTTON_CLASSES,
    "card:primary": "btn btn-primary btn-sm",
    "card:secondary": "btn btn-secondary btn-sm",
    "card:tertiary": "btn btn-outline-secondary btn-sm",
    "card:danger": "btn btn-secondary btn-sm",
    "context:container-canary-broken": "btn-group btn-group-lg",
    "list:container": "btn-group btn-group-xs",
    "card:container": "d-flex gap-2",
    # container structure (#261): the items in a <ul class=container-list> (None: no list), each in an
    # <li class=container-item>; container-single "bare" renders a lone item without container and list
    "context:container-list": None,
    "list:container-list": None,
    "card:container-list": None,
    "context:container-item": "",
    "list:container-item": "",
    "card:container-item": "",
    "context:container-single": "container",
    "list:container-single": "container",
    "card:container-single": "container",
    # container element and its aria-label (#266); the label is translated at render
    "context:container-tag": "fieldset",
    "list:container-tag": "fieldset",
    "card:container-tag": "div",
    "context:container-label": gettext_noop("Actions"),
    "list:container-label": gettext_noop("Actions"),
    "card:container-label": None,
    "context:menu-toggle": _CONTEXT_BUTTON_CLASSES,
    "list:menu-toggle": _LIST_BUTTON_CLASSES,
    "card:menu-toggle": "btn btn-secondary btn-sm",
    "context:menu-wrapper": "btn-group",
    "list:menu-wrapper": "btn-group",
    "card:menu-wrapper": "dropdown",
    "menu:item": "dropdown-item",
    "form:submit": "btn btn-primary",
    "form:cancel": "btn btn-secondary",
    "form:delete": "btn btn-primary",
    "form:filter-submit": "btn btn-primary",
    "form:filter-reset": "btn btn-secondary",
    # Library action groups add these utilities to the active pack's own wrapper classes.
    "form:actions": "",
    "form:filter-actions": "",
    # Complete width classes for the numbered crispy column helpers.
    "form:column-1": "col-md-1",
    "form:column-2": "col-md-2",
    "form:column-3": "col-md-3",
    "form:column-4": "col-md-4",
    "form:column-5": "col-md-5",
    "form:column-6": "col-md-6",
    "form:column-7": "col-md-7",
    "form:column-8": "col-md-8",
    "form:column-9": "col-md-9",
    "form:column-10": "col-md-10",
    "form:column-11": "col-md-11",
    "form:column-12": "col-md-12",
    # the element of an eligible cancel (Phase 6.1): "button" or "a" (a native link), None means "button"; a
    # structural value like container-tag, never classes, and without mode keys
    "form:cancel-tag": "button",
    "conditional:legend": "",
    "formset:legend": "",
    "formset:control": "btn btn-light",
    "formset:container": "btn-group",
    "formset:control-danger": "btn btn-danger",
    "card-order:toggle": "btn btn-outline-secondary",
    "card-order:container": "btn-group btn-group-sm",
    "breadcrumb:list": "breadcrumb",
    "breadcrumb:item": "breadcrumb-item",
    "breadcrumb:item-active": "active",
    "navbar:wrapper": "cv-navbar mb-3",
    "navbar:identity": "cv-navbar-identity mb-2 fw-medium mw-100 text-break",
    "navbar:nav": "nav nav-pills flex-wrap gap-1",
    "navbar:item": "nav-item mw-100",
    "navbar:link": "nav-link mw-100 text-break",
    "navbar:link-active": "active",
    # Bulk selection toolbar and checkbox utilities.
    "bulk:primary": "btn btn-primary",
    "bulk:secondary": "btn btn-primary",
    "bulk:tertiary": "btn btn-primary",
    "bulk:danger": "btn btn-primary",
    "bulk:toolbar": "mb-3",
    "bulk:controls": "d-flex align-items-center gap-3 mb-2",
    "bulk:select-all": "form-check mb-0",
    "bulk:checkbox": "form-check-input",
    "bulk:actions": "d-flex flex-wrap gap-2",
    "bulk:card-cell": "position-relative",
    "bulk:card-select": "form-check-input position-absolute top-0 start-0 translate-middle z-1",
    # utility slots the leaves used to hard-code (#227): the current page's button, a stretched card action and
    # the screen-reader text of an icon-only button; a theme registers its framework's words here
    "context:active": "active",
    "list:active": "active",
    "card:active": "active",
    "menu:active": "active",
    "card-order:active": "active",
    "card:flex": "flex-grow-1",
    # the stock card's own parts (#243); the actions inside it are styled by card:container
    "card:root": "card mb-3",
    "card:body": "card-body",
    "card:title": "card-title",
    # alert frames (#250); the level is the slot
    "alert:error": "alert alert-danger",
    "alert:warning": "alert alert-warning",
    "alert:success": "alert alert-success",
    "alert:info": "alert alert-info",
    "alert:debug": "alert alert-secondary",
    "alert:dismissible": "alert-dismissible fade show",
    "alert:close": "btn-close",
    "context:hidden-label": "visually-hidden",
    "list:hidden-label": "visually-hidden",
    "card:hidden-label": "visually-hidden",
    # the screen-reader text of an icon-only form button (Phase 6); like every utility key, no mode suffix
    "form:hidden-label": "visually-hidden",
    # the screen-reader text of the table and card pagination arrows: one key styles both components
    "pagination:hidden-label": "visually-hidden",
    # the class a host-placed icon (#258) adds to its button: {name_class} is the icon library's name class; a theme
    # that needs a base class next to it writes e.g. "icon {name_class}", None switches the icon off there
    "context:icon-host": _ICON_HOST_TEMPLATE,
    "list:icon-host": _ICON_HOST_TEMPLATE,
    "card:icon-host": _ICON_HOST_TEMPLATE,
    "menu:icon-host": _ICON_HOST_TEMPLATE,
    "form:icon-host": _ICON_HOST_TEMPLATE,
    "language:toggle": "btn btn-outline-secondary",
    "object-detail:property-detail": "btn btn-link p-0 ms-1 align-baseline text-muted",
    "manage:badge-model": "badge bg-secondary",
    "manage:badge-resource": "badge bg-info text-dark",
    "manage:badge-objects": "badge bg-light text-dark border",
    "manage:badge-permission": "badge bg-primary",
    "manage:badge-group": "badge cv-manage-badge-group",
    "manage:badge-policy-global": "badge bg-success",
    "manage:badge-policy-strict": "badge bg-success",
    "manage:badge-policy-na": "badge bg-secondary",
    "manage:row-default": "cv-manage-default",
    "manage:help": "btn btn-sm btn-outline-secondary",
    "manage:trace-allowed": "badge bg-success",
    "manage:trace-denied": "badge bg-danger",
    "manage:trace-not-found": "badge bg-warning text-dark",
    "manage:trace-login-redirect": "badge bg-warning text-dark",
    "manage:trace-error": "badge bg-warning text-dark",
    "manage:trace-no-such-route": "badge bg-warning text-dark",
    "manage:trace-passed": "badge bg-success",
    "manage:trace-skipped": "badge bg-secondary",
    "manage:trace-not-reached": "badge bg-secondary",
    "manage:trace-not-evaluated": "badge bg-warning text-dark",
}

REMOVED_SETTINGS: dict[str, str] = {
    "CRUD_VIEWS_FILTER_RESET_BUTTON_CSS_CLASS": 'CRUD_VIEWS_BUTTON_CLASSES["form:filter-reset"]',
}

_THEME_BUTTON_CLASSES: dict[str, str | None] = {}

_button_classes_cache: dict[str, str | None] | None = None
_default_button_classes_cache: dict[str, str | None] | None = None
_default_app_configs = None


def reset_button_classes_cache() -> None:
    global _button_classes_cache, _default_button_classes_cache, _default_app_configs
    _button_classes_cache = None
    _default_button_classes_cache = None
    _default_app_configs = None


def _get_default_button_classes() -> dict[str, str | None]:
    """Core plus active app declarations, cached only after app configuration is ready.

    Declarations are immutable by convention. Invalid mappings and duplicate keys raise at
    the first lookup; value validation remains in the normal system checks.
    """
    global _button_classes_cache, _default_button_classes_cache, _default_app_configs
    if not apps.apps_ready:
        return DEFAULT_BUTTON_CLASSES
    if _default_app_configs is not apps.app_configs:
        _button_classes_cache = None
        _default_button_classes_cache = None
        _default_app_configs = apps.app_configs
    if _default_button_classes_cache is None:
        defaults = dict(DEFAULT_BUTTON_CLASSES)
        for config in apps.get_app_configs():
            _add_app_button_class_defaults(defaults, config)
        _default_button_classes_cache = defaults
    return _default_button_classes_cache


def _add_app_button_class_defaults(defaults, config) -> None:
    """Validate and append one active app's declaration, retaining insertion and first-error order."""
    declaration = getattr(config, "crud_views_button_class_defaults", {})
    if not isinstance(declaration, Mapping):
        raise ImproperlyConfigured(f"{config.name}.crud_views_button_class_defaults must be a mapping.")
    for key, value in declaration.items():
        if not isinstance(key, str):
            raise ImproperlyConfigured(f"{config.name}: button class default key {key!r} must be a str.")
        if key in defaults:
            raise ImproperlyConfigured(f"{config.name}: duplicate button class default key {key!r}.")
        defaults[key] = value


@receiver(setting_changed)
def _on_setting_changed(sender, setting, **kwargs):
    if setting == "CRUD_VIEWS_BUTTON_CLASSES":
        reset_button_classes_cache()


def register_button_classes(classes: dict[str, str | None]) -> None:
    """Theme API: merge ``classes`` into the theme layer (settings still win)."""
    _THEME_BUTTON_CLASSES.update(classes)
    reset_button_classes_cache()


def _settings_layer() -> dict[str, str | None]:
    return getattr(settings, "CRUD_VIEWS_BUTTON_CLASSES", None) or {}


def get_button_classes() -> dict[str, str | None]:
    global _button_classes_cache
    defaults = _get_default_button_classes()
    classes = _button_classes_cache
    if classes is None or not apps.apps_ready:
        classes = {**defaults, **_THEME_BUTTON_CLASSES, **_settings_layer()}
        if apps.apps_ready:
            _button_classes_cache = classes
    return classes


def get_button_class(location: str, slot: str, mode: str | None = None) -> str:
    """Resolved classes for ``location:slot``, preferring ``location:slot:mode`` when that key is present.

    "" for None, "", an unknown key or a non-str value. Presence decides the fallback, not the value: a mode
    key set to None switches that mode off instead of falling through to ``location:slot``.
    """
    classes = get_button_classes()
    key = f"{location}:{slot}"
    if mode and f"{key}:{mode}" in classes:
        key = f"{key}:{mode}"
    value = classes.get(key)
    return value if isinstance(value, str) else ""


def get_icon_host_class(location: str, value: str | None) -> str:
    """The ``location:icon-host`` slot formatted with the name class of a host-placed icon (#258).

    "" when ``value`` is not a host icon, or the slot is None, "", not a str or not a valid format string.
    """
    from .icons import resolve_icon_name_class

    name_class = resolve_icon_name_class(value)
    if name_class is None:
        return ""
    try:
        return get_button_class(location, "icon-host").format(name_class=name_class)
    except Exception:
        return ""


def _heading_class(location: str, slot: str) -> str:
    """Resolve heading styling by configuration layer first, then location specificity.

    Presence (including None/empty) stops fallback. Read project settings at render time;
    the merged button cache cannot preserve these layer boundaries.
    """
    for layer in (_settings_layer(), _THEME_BUTTON_CLASSES, _get_default_button_classes()):
        for key in (f"heading-{location}:{slot}", f"heading:{slot}"):
            if key in layer:
                value = layer[key]
                return value if isinstance(value, str) else ""
    return ""


CONTAINER_SINGLE_MODES: tuple[str, ...] = ("container", "bare")


@dataclass(frozen=True)
class ContainerLayout:
    """Structure of one button container (#261): list class (None: no list), item class, lone item bare.

    #265/#266: no items at all (render nothing), the container element and its aria-label ("": none).
    """

    list_class: str | None
    item_class: str
    bare: bool
    empty: bool
    tag: str
    label: str


def get_container_layout(location: str, item_count: int) -> ContainerLayout:
    """The ``location:container-*`` keys for a container of ``item_count`` rendered items (#261).

    Reads the raw values: unlike get_button_class(), ``container-list`` keeps "" (a list without class) apart from
    None (no list). Non-str values fall back to the defaults' meaning. ``bare`` only ever applies to one item, and an
    empty container gets no list: zero items render as without the keys. ``container-tag`` falls back to "div" and
    ``container-label`` to "" (no aria-label) for None, "" or a non-str; a label is passed through gettext().
    """
    classes = get_button_classes()
    list_class = classes.get(f"{location}:container-list")
    item_class = classes.get(f"{location}:container-item")
    tag = classes.get(f"{location}:container-tag")
    label = classes.get(f"{location}:container-label")
    return ContainerLayout(
        list_class=list_class if isinstance(list_class, str) and item_count > 0 else None,
        item_class=item_class if isinstance(item_class, str) else "",
        bare=item_count == 1 and classes.get(f"{location}:container-single") == "bare",
        empty=item_count == 0,
        tag=tag if isinstance(tag, str) and tag else "div",
        label=gettext(label) if isinstance(label, str) and label else "",
    )


VARIANT_LOCATIONS: frozenset[str] = frozenset({"context", "list", "card", "bulk"})
FORM_KINDS: frozenset[str] = frozenset({"submit", "cancel", "delete", "filter-submit", "filter-reset"})

# the elements a form button may render as (Phase 6.1): exactly these strings, never stripped or case-folded
FORM_TAGS: frozenset[str] = frozenset({"button", "a"})
HEADING_LOCATION_KEYS: frozenset[str] = frozenset(
    f"heading-{location}:{slot}" for location in ("page", "modal", "group") for slot in ("icon-host", "icon-inline")
)
# the class-table key selecting the element of an eligible cancel; a value of None means "button"
CANCEL_TAG_KEY = "form:cancel-tag"


def _action_key_parts(key: str) -> tuple[str, str, str] | None:
    """``(location, variant-or-kind, mode)`` for a known three-segment button key, else None.

    The imports are local on purpose: ``lib.view`` needs the app registry, and this module stays importable with
    bare settings (the checks run after ``django.setup()``).
    """
    from .view.variant import VARIANTS

    if not isinstance(key, str):
        return None
    parts = key.split(":")
    if len(parts) == 3 and (
        (parts[0] in VARIANT_LOCATIONS and parts[1] in VARIANTS) or (parts[0] == "form" and parts[1] in FORM_KINDS)
    ):
        return parts[0], parts[1], parts[2]
    return None


def _is_action_mode_key(key: str) -> bool:
    """True for a valid ``location:variant-or-kind:mode`` key (#209)."""
    from .view.label_mode import LABEL_MODES

    parts = _action_key_parts(key)
    return parts is not None and parts[2] in LABEL_MODES


def button_class_check_messages() -> list[CheckMessage]:
    messages: list[CheckMessage] = []
    defaults = _get_default_button_classes()

    for name, hint in REMOVED_SETTINGS.items():
        if hasattr(settings, name):
            messages.append(
                Error(f"Setting {name} has been removed.", hint=f"Use {hint} instead.", id="crud_views.E360")
            )

    for key, value in get_button_classes().items():
        messages.extend(_button_class_value_messages(key, value))
    messages.extend(_button_class_key_messages(defaults))
    return messages


def _button_class_value_messages(key, value) -> list[CheckMessage]:
    """Validate one effective slot; type errors take precedence over structural-value checks."""
    messages: list[CheckMessage] = []
    if value is not None and not isinstance(value, str):
        messages.append(
            Error(
                f"Button class {key!r} = {value!r} is not a str.",
                hint="Use a str of CSS classes, or None / '' for no classes.",
                id="crud_views.E361",
            )
        )
    elif isinstance(key, str) and isinstance(value, str) and key.endswith(":icon-host"):
        try:
            value.format(name_class="x")
        except Exception as exc:
            messages.append(
                Error(
                    f"Button class {key!r} = {value!r} is not a valid format string: {exc}",
                    hint="The only placeholder is {name_class}, e.g. 'icon {name_class}'.",
                    id="crud_views.E363",
                )
            )
    elif isinstance(key, str) and key.endswith(":container-single") and value and value not in CONTAINER_SINGLE_MODES:
        messages.append(
            Error(
                f"Button class {key!r} = {value!r} is not a container mode.",
                hint=f"Use one of {list(CONTAINER_SINGLE_MODES)}.",
                id="crud_views.E364",
            )
        )
    elif key == CANCEL_TAG_KEY and isinstance(value, str) and value not in FORM_TAGS:
        # a non-str value is E361 above; "" is no default here, it is invalid (D-02)
        messages.append(
            Error(
                f"Button class {key!r} = {value!r} is not a form button tag.",
                hint="Use 'button', 'a' (a native link for an enabled cancel with a destination) or None.",
                id="crud_views.E365",
            )
        )

    return messages


def _button_class_key_messages(defaults) -> list[CheckMessage]:
    """Warn about theme/project keys after all effective values have been checked."""
    messages: list[CheckMessage] = []
    from .view.label_mode import LABEL_MODES

    for key in (*_THEME_BUTTON_CLASSES, *_settings_layer()):
        workflow_colour = (
            key.removeprefix("workflow:badge-") if isinstance(key, str) and key.startswith("workflow:badge-") else ""
        )
        if (
            key in defaults
            or key in HEADING_LOCATION_KEYS
            or _is_action_mode_key(key)
            or (
                "workflow:badge-info" in defaults
                and workflow_colour
                and ":" not in workflow_colour
                and not any(char.isspace() for char in workflow_colour)
            )
        ):
            continue
        if (parts := _action_key_parts(key)) is not None:
            messages.append(
                DjangoWarning(
                    f"Button class {key!r} has an unknown label mode {parts[2]!r}.",
                    hint=f"Use one of {sorted(LABEL_MODES)}.",
                    id="crud_views.W362",
                )
            )
        else:
            messages.append(
                DjangoWarning(
                    f"Button class {key!r} is not a known key (typo?).",
                    hint="See the buttons documentation page for the list of keys.",
                    id="crud_views.W362",
                )
            )

    return messages


# Temporary downstream canary acceptance: harmless source-path trigger.
