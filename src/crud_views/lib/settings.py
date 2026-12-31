from functools import cached_property
from typing import Any, ClassVar

from box import Box
from django.conf import settings
from django.core.checks import CheckMessage, Error
from django.core.checks import Warning as CheckWarning
from django.template import Context, TemplateDoesNotExist, TemplateSyntaxError
from django.template.backends.django import Template as DjangoBackendTemplate
from django.template.loader import get_template
from django.template.loader_tags import BlockNode, ExtendsNode
from pydantic import BaseModel, Field, StrictBool

from crud_views.lib.ancestor_policy import (
    DEFAULT_CASCADE,
    DEFAULT_READ_PERMISSIONS,
    DEFAULT_WRITE_PERMISSIONS,
    AncestorPermissions,
)


def from_settings(name, default=None) -> Any:
    return getattr(settings, name, default)


def _layout_definitely_lacks_content(template) -> bool:
    """Prove block absence in a readable literal Django inheritance chain, without rendering."""
    context = Context()
    with context.bind_template(template):
        while True:
            if any(block.name == "cv_content" for block in template.nodelist.get_nodes_by_type(BlockNode)):
                return False
            parents = template.nodelist.get_nodes_by_type(ExtendsNode)
            if not parents:
                return True
            parent = parents[0]
            expression = parent.parent_name
            if expression.is_var or expression.filters or not isinstance(expression.var, str) or not expression.var:
                return False
            try:
                # Django keeps the selected engine and origin skip history, including same-name overrides.
                template = parent.find_template(expression.var, context)
            except (TemplateDoesNotExist, TemplateSyntaxError):
                return False


# Experimental CRUD_VIEWS_NAVS is deliberately not a field of this startup
# singleton. crud_views_experimental.navigation._integration owns the raw mapping at every lookup/check,
# like the call-time label-mode floor below. Direct Navigation values may be built
# inside a settings module; public navigation imports must not import this module
# and capture settings before that module has finished executing.
# CRUD_VIEWS_NAVIGATION_DIAGNOSTICS follows the same call-time convention in
# crud_views_experimental.navigation._diagnostics: absent/None selects log under DEBUG, otherwise off;
# explicit off/log/comment/both is independent of DEBUG. No singleton field.


class CrudViewsSettings(BaseModel):
    MANAGE_VIEWS_ENABLED_VALUES: ClassVar[tuple[str, ...]] = ("no", "yes", "debug_only")
    # kept for compatibility and no longer read by the package: the two modes, not every accepted value. The
    # setting also accepts a mapping with a mode for each refusal reason (#494), which this tuple does not list
    INACCESSIBLE_ACTIONS_VALUES: ClassVar[tuple[str, ...]] = ("hide", "disable")
    # the package's headings render one below the header, and h6 is the deepest
    HEADER_LEVEL_MAX: ClassVar[int] = 5

    # basic
    extends: str | None = from_settings(
        "CRUD_VIEWS_EXTENDS",
    )
    manage_views_enabled: str = from_settings("CRUD_VIEWS_MANAGE_VIEWS_ENABLED", default="yes")
    manage_group: str = from_settings("CRUD_VIEWS_MANAGE_GROUP", default="CRUD_VIEWS_MANAGE")
    manage_show_users: bool = from_settings("CRUD_VIEWS_MANAGE_SHOW_USERS", default=False)
    manage_access_trace: bool = from_settings("CRUD_VIEWS_MANAGE_ACCESS_TRACE", default=False)
    manage_view_class: str | None = from_settings("CRUD_VIEWS_MANAGE_VIEW_CLASS", default=None)
    guardian_manage_view_class: str | None = from_settings("CRUD_VIEWS_GUARDIAN_MANAGE_VIEW_CLASS", default=None)
    # not a supported setting; only read to warn consumers who set it (see check_messages)
    theme: str | None = from_settings("CRUD_VIEWS_THEME", default=None)

    # session
    session_data_key: str = from_settings("CRUD_VIEWS_SESSION_DATA_KEY", "viewset")

    # origin of cancel button and success redirect (cv_cancel_keys / cv_success_keys)
    origin_param: str = from_settings("CRUD_VIEWS_ORIGIN_PARAM", default="cv_from")

    # csp
    csp_nonce_attr: str = from_settings("CRUD_VIEWS_CSP_NONCE_ATTR", default="csp_nonce")

    # asset bundling (django-pipeline): tags emit only external entries, a bundler delivers the rest
    assets_bundled: bool = from_settings("CRUD_VIEWS_ASSETS_BUNDLED", default=False)

    # actions the user may not use: "hide" (default), "disable" (rendered greyed out) or a dict with a mode for each
    # refusal reason, "permission" and "state" (#494); see ViewSet / CrudView overrides (cv_get_inaccessible_actions).
    # Typed Any so check_messages sees the raw value. This one field has a default factory: pydantic deep-copies a
    # plain default that is not a primitive, so a dict from the Django settings would arrive as a copy, and a
    # MappingProxyType cannot be copied, which would stop the import before crud_views.E104 runs. The factory reads
    # the Django setting each time a CrudViewsSettings is built; the singleton is still built once, at import
    inaccessible_actions: Any = Field(
        default_factory=lambda: from_settings("CRUD_VIEWS_INACCESSIBLE_ACTIONS", default="hide")
    )

    # level of the host's {% cv_header %} (#251): 1-5; the package's headings render one below and keep their look.
    # None = every template keeps its own level. Typed Any so check_messages sees the raw value
    header_level: Any = from_settings("CRUD_VIEWS_HEADER_LEVEL", default=None)

    # Raw startup value: None is unlimited; validation must reject coercible non-integers.
    delete_preview_limit: Any = from_settings("CRUD_VIEWS_DELETE_PREVIEW_LIMIT", default=50)

    # overflow menu (#174): keys that stay inline buttons; None = no menu. Overridable per ViewSet
    # (*_actions_inline) and per view (cv_*_actions_inline), resolved on the rendering view
    list_actions_inline: Any = from_settings("CRUD_VIEWS_LIST_ACTIONS_INLINE", default=None)
    context_actions_inline: Any = from_settings("CRUD_VIEWS_CONTEXT_ACTIONS_INLINE", default=None)
    card_actions_inline: Any = from_settings("CRUD_VIEWS_CARD_ACTIONS_INLINE", default=None)

    # label mode of context / list actions (#216): action key -> "label" | "icon" | "both". Each layer is selected
    # whole, never merged: the view's map (cv_*_actions_label_mode) if not None, else the ViewSet's
    # (*_actions_label_mode), else this setting, resolved on the rendering view. Keys not named take the
    # configurable location floor default_label_mode() (live CRUD_VIEWS_LABEL_MODE_DEFAULTS over theme over package; in
    # the toolbar the target view's cv_context_action_label_mode first, #269). The floor setting is not a field:
    # it is read raw at call time (override_settings applies) and validated by E108
    context_actions_label_mode: Any = from_settings("CRUD_VIEWS_CONTEXT_ACTIONS_LABEL_MODE", default={})
    list_actions_label_mode: Any = from_settings("CRUD_VIEWS_LIST_ACTIONS_LABEL_MODE", default={})
    # label mode of crispy form buttons (Phase 6): form kind (submit, cancel, delete, filter-submit, filter-reset) ->
    # mode, selected whole like the maps above on the view that owns the form (cv_form_actions_label_mode, then the
    # ViewSet's form_actions_label_mode, then this setting); a form without a crud_views owner uses this setting.
    # Captured at startup like the other maps; kinds not named take the lazy "form" floor (package default "label")
    form_actions_label_mode: Any = from_settings("CRUD_VIEWS_FORM_ACTIONS_LABEL_MODE", default={})

    # ancestor authorization of nested ViewSets (phase 06.18). Captured at startup and validated strictly here
    # (validate_default): a non-boolean cascade or an incomplete/padded pair fails when the singleton is built.
    # A ViewSet's AncestorPolicy(cascade/read/write) replaces these for requests targeting it, never merged
    ancestor_permission_cascade: StrictBool = Field(
        default=from_settings("CRUD_VIEWS_ANCESTOR_PERMISSION_CASCADE", default=DEFAULT_CASCADE),
        validate_default=True,
    )
    ancestor_read_permissions: AncestorPermissions = Field(
        default=from_settings("CRUD_VIEWS_ANCESTOR_READ_PERMISSIONS", default=dict(DEFAULT_READ_PERMISSIONS)),
        validate_default=True,
    )
    ancestor_write_permissions: AncestorPermissions = Field(
        default=from_settings("CRUD_VIEWS_ANCESTOR_WRITE_PERMISSIONS", default=dict(DEFAULT_WRITE_PERMISSIONS)),
        validate_default=True,
    )

    # breadcrumb
    breadcrumb_prefix: list[dict[str, Any]] = from_settings("CRUD_VIEWS_BREADCRUMB_PREFIX", default=[])

    # filter
    filter_persistence: bool = from_settings("CRUD_VIEWS_FILTER_PERSISTENCE", default=True)
    filter_pinned: bool = from_settings("CRUD_VIEWS_FILTER_PINNED", default=False)

    # view defaults
    list_actions: list[str] = from_settings("CRUD_VIEWS_LIST_ACTIONS", default=["detail", "update", "delete"])
    list_context_actions: list[str] = from_settings(
        "CRUD_VIEWS_LIST_CONTEXT_ACTIONS", default=["parent", "list", "filter", "create"]
    )
    detail_context_actions: list[str] = from_settings(
        "CRUD_VIEWS_DETAIL_CONTEXT_ACTIONS", default=["home", "detail", "update", "delete"]
    )
    create_context_actions: list[str] = from_settings("CRUD_VIEWS_CREATE_CONTEXT_ACTIONS", default=["home", "create"])
    update_context_actions: list[str] = from_settings(
        "CRUD_VIEWS_UPDATE_CONTEXT_ACTIONS", default=["home", "detail", "update", "delete"]
    )
    delete_context_actions: list[str] = from_settings(
        "CRUD_VIEWS_DELETE_CONTEXT_ACTIONS", default=["home", "detail", "update", "delete"]
    )
    manage_context_actions: list[str] = from_settings("CRUD_VIEWS_MANAGE_CONTEXT_ACTIONS", default=["home"])
    create_select_context_actions: list[str] = from_settings(
        "CRUD_VIEWS_CREATE_SELECT_CONTEXT_ACTIONS", default=["home", "create_select"]
    )
    polymorphic_create_context_actions: list[str] = from_settings(
        "CRUD_VIEWS_POLYMORPHIC_CREATE_CONTEXT_ACTIONS", default=["home"]
    )

    def _action_settings_messages(self) -> list[CheckMessage]:
        """E105 / E106 / E108: the shape of the inline-keys lists (#174), the label-mode maps (#216, and the form map
        of Phase 6) and the label-mode floor CRUD_VIEWS_LABEL_MODE_DEFAULTS."""
        # deferred imports: settings.py must not import the view package at module level
        from crud_views.lib.button_classes import FORM_KINDS
        from crud_views.lib.view.action_menu import cv_is_form_label_mode_map, cv_is_inline_keys
        from crud_views.lib.view.label_mode import LABEL_MODES, is_label_mode_map

        messages: list[CheckMessage] = []
        for setting, value in (
            ("CRUD_VIEWS_LIST_ACTIONS_INLINE", self.list_actions_inline),
            ("CRUD_VIEWS_CONTEXT_ACTIONS_INLINE", self.context_actions_inline),
            ("CRUD_VIEWS_CARD_ACTIONS_INLINE", self.card_actions_inline),
        ):
            if not cv_is_inline_keys(value):
                messages.append(
                    Error(
                        id="crud_views.E105",
                        msg=f"setting {setting} must be None or a list of strings, got {value!r}",
                    )
                )
        # the setting is the floor of the chain, so None is not allowed here
        for setting, value in (
            ("CRUD_VIEWS_CONTEXT_ACTIONS_LABEL_MODE", self.context_actions_label_mode),
            ("CRUD_VIEWS_LIST_ACTIONS_LABEL_MODE", self.list_actions_label_mode),
        ):
            if not isinstance(value, dict) or not is_label_mode_map(value):
                messages.append(
                    Error(
                        id="crud_views.E106",
                        msg=(
                            f"setting {setting} must be a dict of action key -> one of {sorted(LABEL_MODES)}, "
                            f"got {value!r}"
                        ),
                    )
                )
        # the form map (Phase 6) names finite form kinds: an unknown kind is an error here too, never a W291
        if not cv_is_form_label_mode_map(self.form_actions_label_mode):
            messages.append(
                Error(
                    id="crud_views.E106",
                    msg=(
                        "setting CRUD_VIEWS_FORM_ACTIONS_LABEL_MODE must be a dict of form kind (one of "
                        f"{sorted(FORM_KINDS)}) -> one of {sorted(LABEL_MODES)}, got {self.form_actions_label_mode!r}"
                    ),
                )
            )
        messages.extend(self._label_mode_default_messages())
        return messages

    def _label_mode_default_messages(self) -> list[CheckMessage]:
        """Validate the live location floor independently of the startup action maps."""
        from crud_views.lib.view.button_data import LOCATIONS
        from crud_views.lib.view.label_mode import _UNSET, LABEL_MODES, _raw_label_mode_defaults, is_label_mode

        messages: list[CheckMessage] = []
        # The project floor, read raw on every check: absent uses theme/package defaults, anything else must be a
        # dict; one Error per bad entry, an unknown location before its mode. Themes never mask bad project settings.
        defaults = _raw_label_mode_defaults()
        if defaults is not _UNSET:
            if not isinstance(defaults, dict):
                messages.append(
                    Error(
                        id="crud_views.E108",
                        msg=(
                            "setting CRUD_VIEWS_LABEL_MODE_DEFAULTS must be a dict of location -> one of "
                            f"{sorted(LABEL_MODES)}, got {defaults!r}"
                        ),
                    )
                )
            else:
                for location, mode in defaults.items():
                    if location not in LOCATIONS:
                        allowed = sorted(LOCATIONS)
                    elif not is_label_mode(mode):
                        allowed = sorted(LABEL_MODES)
                    else:
                        continue
                    messages.append(
                        Error(
                            id="crud_views.E108",
                            msg=(
                                f"setting CRUD_VIEWS_LABEL_MODE_DEFAULTS key {location!r} must be one of "
                                f"{allowed}, got {mode!r}"
                            ),
                        )
                    )
        return messages

    @property
    def check_messages(self) -> list[CheckMessage]:
        messages: list[CheckMessage] = []

        if not self.extends:
            messages.append(Error(id="crud_views.E100", msg="setting CRUD_VIEWS_EXTENDS is not set"))
        else:
            try:
                template = get_template(self.extends)
            except TemplateDoesNotExist:
                messages.append(Error(id="crud_views.E100", msg=f"template {self.extends} not found"))
            else:
                if isinstance(template, DjangoBackendTemplate) and _layout_definitely_lacks_content(template.template):
                    messages.append(
                        CheckWarning(
                            id="crud_views.W111",
                            msg=(
                                f"CRUD_VIEWS_EXTENDS template {self.extends!r} defines no block cv_content "
                                "in its inheritance chain; views will render empty."
                            ),
                            hint=(
                                "Define layout blocks cv_content, cv_filter, cv_header, cv_context, cv_paragraph, "
                                "cv_breadcrumb and cv_navbar (see docs/reference/templates.md)."
                            ),
                        )
                    )

        if self.theme is not None:
            messages.append(
                CheckWarning(
                    id="crud_views.W110",
                    msg="setting CRUD_VIEWS_THEME has no effect and is ignored",
                    hint=(
                        "Theming is done by overriding templates, not via a setting. Ship templates "
                        "under the crud_views/ namespace and list your theme app (e.g. myapp_theme) "
                        "before crud_views in INSTALLED_APPS (see docs/reference/theme.md). "
                        "Remove CRUD_VIEWS_THEME."
                    ),
                )
            )

        if self.manage_views_enabled not in self.MANAGE_VIEWS_ENABLED_VALUES:
            messages.append(
                Error(
                    id="crud_views.E101",
                    msg=(
                        f"setting CRUD_VIEWS_MANAGE_VIEWS_ENABLED must be one of "
                        f"{self.MANAGE_VIEWS_ENABLED_VALUES}, got {self.manage_views_enabled!r}"
                    ),
                )
            )

        # deferred import: settings.py must not import the view package at module level
        from crud_views.lib.view.visibility import _inaccessible_actions_problem

        # None is a problem on this layer: the setting is the last one and has to name a value
        problem = _inaccessible_actions_problem(self.inaccessible_actions)
        if problem is not None:
            messages.append(
                Error(
                    id="crud_views.E104",
                    msg=f"setting CRUD_VIEWS_INACCESSIBLE_ACTIONS: {problem}; got {self.inaccessible_actions!r}",
                )
            )

        if self.header_level is not None and (
            type(self.header_level) is not int or not 1 <= self.header_level <= self.HEADER_LEVEL_MAX
        ):
            messages.append(
                Error(
                    id="crud_views.E107",
                    msg=(
                        f"setting CRUD_VIEWS_HEADER_LEVEL must be None or an int from 1 to {self.HEADER_LEVEL_MAX}, "
                        f"got {self.header_level!r}"
                    ),
                )
            )

        if self.delete_preview_limit is not None and (
            type(self.delete_preview_limit) is not int or self.delete_preview_limit <= 0
        ):
            messages.append(
                Error(
                    id="crud_views.E109",
                    msg="setting CRUD_VIEWS_DELETE_PREVIEW_LIMIT must be None or a positive integer",
                )
            )

        messages.extend(self._action_settings_messages())

        # deferred import: settings.py must not import check.py at module level
        from crud_views.lib.check import REGS

        if not REGS["name"]["reg"].match(self.origin_param):
            messages.append(
                Error(
                    id="crud_views.E103",
                    msg=(f"setting CRUD_VIEWS_ORIGIN_PARAM {REGS['name']['msg']}, got {self.origin_param!r}"),
                )
            )

        messages.extend(self._breadcrumb_settings_messages())
        return messages

    def _breadcrumb_settings_messages(self) -> list[CheckMessage]:
        messages: list[CheckMessage] = []
        # deferred import: settings.py must not import breadcrumb.py at module level
        # (breadcrumb.py imports crud_views_settings)
        from pydantic import ValidationError as PydanticValidationError

        from crud_views.lib.breadcrumb import BreadcrumbItem

        for i, entry in enumerate(self.breadcrumb_prefix):
            try:
                BreadcrumbItem.model_validate(entry)
            except PydanticValidationError as exc:
                messages.append(
                    Error(
                        id="crud_views.E102",
                        msg=f"setting CRUD_VIEWS_BREADCRUMB_PREFIX entry {i} is invalid: {exc}",
                    )
                )

        return messages

    @property
    def theme_path(self) -> str:
        return "crud_views"

    @property
    def context_button_template(self) -> str:
        return from_settings(
            "CRUD_VIEWS_CONTEXT_BUTTON_TEMPLATE",
            default=f"{self.theme_path}/tags/context_action.html",
        )

    def get_js(self, path: str) -> str:
        return f"{self.theme_path}/js/{path}"

    def get_css(self, path: str) -> str:
        return f"{self.theme_path}/css/{path}"

    def javascript(self) -> dict:
        return Box(
            {
                "adapters": self.get_js("adapters.js"),
                "viewset": self.get_js("viewset.js"),
                "formset": self.get_js("formset.js"),
                "list_filter": self.get_js("list.filter.js"),
                "modal": self.get_js("modal.js"),
                "toggle": self.get_js("toggle.js"),
                "tooltip": self.get_js("tooltip.js"),
                "manage": self.get_js("manage.js"),
                "bulk": self.get_js("bulk.js"),
            }
        )

    @cached_property
    def css(self) -> dict:
        return Box(
            {
                "property": self.get_css("property.css"),
                "table": self.get_css("table.css"),
                "formset": self.get_css("formset.css"),
                "icons": self.get_css("icons.css"),
                "manage": self.get_css("manage.css"),
            }
        )

    @cached_property
    def as_dict(self) -> dict:
        return {
            "viewset": {
                "extends": self.extends,
                "javascript": self.javascript,
                "css": self.css,
            }
        }


crud_views_settings = CrudViewsSettings()
