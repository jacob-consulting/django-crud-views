# Settings

## Basic settings

All keys below are flat, module-level Django settings (set them in `settings.py`), each
named exactly as shown — there is no `CRUD_VIEWS = {...}` dict.

| Key                  | Description                                              | Type  | Default      |
|----------------------|----------------------------------------------------------|-------|--------------|
| CRUD_VIEWS_EXTENDS              | Base template that crud_views templates extend (required; can be overridden per ViewSet/view — see [Base template](templates.md))     | `str` | `None`       |
| CRUD_VIEWS_MANAGE_VIEWS_ENABLED | Manage diagnostics mode: `yes` requires active, authenticated group membership; `no` denies everyone; `debug_only` additionally requires `DEBUG=True`. | `str` | `yes` |
| CRUD_VIEWS_MANAGE_GROUP | Django group whose membership is required for manage diagnostics when the mode allows access. | `str` | `CRUD_VIEWS_MANAGE` |
| CRUD_VIEWS_MANAGE_SHOW_USERS | Show direct-user rows and active-superuser names in the manage Permissions matrix; rows after the first 20 fold into a disclosure. | `bool` | `False` |
| CRUD_VIEWS_MANAGE_ACCESS_TRACE | Enable the [Access check](manage.md#access-check) card for admitted manage viewers; allows tracing any user/path and discloses existence/access outcomes. Does not affect `cv_access`. | `bool` | `False` |
| CRUD_VIEWS_MANAGE_VIEW_CLASS | Dotted import path to a custom `ManageView` subclass used as the base for auto-registered manage views. When `None`, uses `ManageView`. | `str \| None` | `None` |
| CRUD_VIEWS_GUARDIAN_MANAGE_VIEW_CLASS | Dotted import path to a custom `GuardianManageView` subclass used as the base for auto-registered guardian manage views. When `None`, uses `GuardianManageView`. | `str \| None` | `None` |
| CRUD_VIEWS_BREADCRUMB_PREFIX | List of dicts with `title`, `url_name`, optional `args`/`kwargs` prepended to every breadcrumb (see [Breadcrumb](breadcrumb.md)); malformed entries fail system check `crud_views.E102`. | `list` | `[]` |
| CRUD_VIEWS_STRICT | Strict mode: misconfigurations that are otherwise logged and skipped raise instead (an unregistered key in a button tag, an icon-only button without an icon, an invalid [`cv_inaccessible_actions`](inaccessible_actions.md#asking-for-the-mode) value on a refused control). pytest-django runs tests with `DEBUG=False`, so set it to `True` in your test settings to make such mistakes fail the tests. | `bool` | `DEBUG` |

## Experimental navigation settings

These settings belong to the opt-in [experimental navigation API](../experimental/navigation.md).
Enable `crud_views_experimental` in `INSTALLED_APPS`; the same distribution includes it.
Its `CrudViewsExperimentalConfig` contributes 18 experimental class defaults independently of workflow:
core-only has 142 effective default keys, core + workflow has 160 effective default keys,
core + experimental has 160 effective default keys, and core + workflow + experimental has 178 effective default keys.
They use raw Django settings at call-time and are not captured at startup by `CrudViewsSettings`.
They are separate from the stable settings table above.

### CRUD_VIEWS_NAVS (experimental)

**Experimental.** A mapping of navigation names to `Navigation` declarations or a dotted import path to a
declaration, defaulting to `{}` when absent. At call-time, a project entry is a whole-name replacement for
the corresponding app/theme registration; nodes and declaration fields are not merged. Names absent from
this mapping fall back to `register_navigation()` registrations. An invalid mapping, unresolved name or
entry that does not resolve to a `Navigation` raises a configuration error.

Declaring a name does not build it. Explicit resolution builds a fresh result, and callers may deliberately
reuse that result. See [Experimental navigation](../experimental/navigation.md) for registration, resolution
and the experimental compatibility policy.

### CRUD_VIEWS_NAVIGATION_DIAGNOSTICS (experimental)

**Experimental.** Selects navigation query-count diagnostics at call-time: `"off"`, `"log"`, `"comment"`
or `"both"`. When absent or `None`, the mode is `"log"` with `DEBUG=True` and `"off"` with `DEBUG=False`.
Explicit modes override this default. Other values raise a configuration error.

`"off"` installs no collector. `"log"` logs named build/render/export counts, `"comment"` adds a diagnostic
HTML comment when rendering nonempty output, and `"both"` enables both channels. Diagnostics count database
executions without retaining SQL or parameters; exported node data does not include them. See
[Experimental navigation](../experimental/navigation.md) for operation boundaries and the experimental
compatibility policy.

## Manage diagnostics

Core and Guardian manage pages are developer diagnostics. Both the manage action and direct URL require an
authenticated, active member of `CRUD_VIEWS_MANAGE_GROUP`. Staff and superusers also need this membership.
Denied manage actions are hidden, even when ordinary inaccessible application actions are configured to appear
disabled. Manage URLs stay registered; disabling diagnostics still denies direct requests.

| `CRUD_VIEWS_MANAGE_VIEWS_ENABLED` | Local access rule |
|---|---|
| `"yes"` (default) | Active, authenticated group membership, with either value of `DEBUG`. |
| `"no"` | Unconditional hard off, including group members and superusers. |
| `"debug_only"` | Active, authenticated group membership **and** `DEBUG=True`. |

`DEBUG=True` alone never grants access. The default `"yes"` permits authorized developers to diagnose production
behavior with `DEBUG=False`.

### Set up the manage group

After migrations, explicitly create the configured group:

```bash
python manage.py migrate
python manage.py cv_manage_group
```

The command reports the actual group name and whether it was created or already present. It works with
`DEBUG=False` and in every enable mode, including `"no"`; creating the group does not enable diagnostics.
Repeated runs preserve existing memberships and permissions. It creates no users and assigns no memberships
or permissions. Assign real account membership through Django admin or your application's account setup.

To use another group name, configure it before running the command:

```python
CRUD_VIEWS_MANAGE_GROUP = "Project developers"
```

Membership grants diagnostics only. Ordinary model/object permissions and nested ancestor authorization remain
independent. A nested manage page is a Read endpoint and must also pass its ancestor policy; the group is no
ancestor-permission bypass. Existing custom subclasses of `ManageView` or `GuardianManageView` inherit these
defaults. Applications overriding authorization methods remain responsible for enforcing their intended policy.

### Diagnose the signed-in account

The Permissions matrix's **Access for: username (you)** row describes the signed-in user's effective model
permissions, including groups and active-superuser status. Guardian adds strict object counts, including group
grants and its active-superuser all-object shortcut. Group and optional User rows show direct grants instead.
See [Permissions](manage.md#permissions) for the distinction and default visibility.

To diagnose Alice's results, first use [cv_access](manage.md#cv_access), or opt in to the
[Access check](manage.md#access-check) card with `CRUD_VIEWS_MANAGE_ACCESS_TRACE = True` and select Alice.
The switch is off by default: disabled trace GET parameters are ignored. Enabling it lets any admitted manage
viewer inspect another user's access and object existence on any CRUD path, including under parents the viewer
cannot open. No additional target permission is required. Hosting-page authorization remains unchanged, and
exception class/messages may disclose project information. The shell command is always available.

If tracing cannot reproduce a project-specific request context, signing in as Alice remains a fallback: temporarily
add Alice to the configured manage group, inspect while signed in as Alice, then remove that membership. Alice
herself can open diagnostics during that interval, subject to the mode and ancestor policy. Selecting Alice in
the diagnostic form never changes the developer's signed-in identity or session.

## Delete preview

| Key | Description | Type | Default |
|---|---|---|---|
| CRUD_VIEWS_DELETE_PREVIEW_LIMIT | Shared maximum displayed protected/cascade occurrences after visibility filtering; explicit `None` means unlimited. | positive `int` or `None` | `50` |

An unset `cv_delete_preview_limit` inherits the project value. Ordinary base-view inheritance applies, including
an inherited explicit `None`; `None` never means inherit. Like the other package settings, the project value is
captured at startup, not hot-reloaded on requests. Only raw positive integers or `None` are valid: booleans, strings,
floats, zero, negative values and containers are rejected without coercion.
`crud_views.E109` always diagnoses an invalid project value, even when a valid explicit view override remains usable.
`viewset.E265` diagnoses invalid explicit/inherited view values. An invalid effective value raises
`ImproperlyConfigured` before GET/POST context preparation, including preview-off and non-strict operation.

The cap applies protected-first, then depth-first to visible cascade occurrences, including repeats and the root.
It leaves full summaries, inspection and deletion enforcement unchanged. Unlimited mode renders every permitted
occurrence and may increase label/URL/rendering costs; neither policy bounds total graph memory, filtering cost or
total queries. See [Delete preview display limit](delete_view.md#display-limit) and the
[copied-template migration](../migrating-1.0.md#copied-delete-templates-with-incomplete-previews).

## Session

Session settings.

| Key              | Description                                                | Type  | Default   |
|------------------|------------------------------------------------------------|-------|-----------|
| CRUD_VIEWS_SESSION_DATA_KEY | The session key used to store data for `django-crud-views` | `str` | `viewset` |

## Origin parameter

| Key              | Description                                                | Type  | Default   |
|------------------|------------------------------------------------------------|-------|-----------|
| CRUD_VIEWS_ORIGIN_PARAM | Query-string parameter that carries the origin view key for views with `cv_cancel_keys` or `cv_success_keys` (see [Dynamic cancel target](update_view.md#dynamic-cancel-target) and [Dynamic success target](update_view.md#dynamic-success-target)). Must match `^[a-z][a-z0-9_]*$`; otherwise system check `crud_views.E103` fails. Renamed from `CRUD_VIEWS_CANCEL_ORIGIN_PARAM` in 0.26.0. | `str` | `cv_from` |

The derived reserved names are `<origin>_cancel` for signed captured query state and `<origin>_restore`
for a returned list's restoration marker. Defaults are `cv_from`, `cv_from_cancel`, `cv_from_restore`.
For `CRUD_VIEWS_ORIGIN_PARAM = "back"`, they become `back`, `back_cancel`, `back_restore`; there
are no separate cancel/restore naming settings. These fields are removed before list filtering,
ordering, pagination, hidden controls, session storage and subsequent capture.

Standard form views default to `cv_cancel_keys="auto"`; explicit `None` or `[]` disables origin selection.
The signed capture preserves actual URL query values, including repeated values (in per-key order)
and blanks. It is bound to the same ViewSet and parent coordinates. It does not capture browser-only
state, unsaved fields, scroll position or a history stack, and does not enable cross-ViewSet returns.
Query data remains visible in URLs: signatures authenticate data; they do not encrypt it.

When `cv_filter_persistence` is enabled, following Cancel to a list stores the restored query for later
bare-list visits. Explicit empty capture clears only that list's remembered query. Disabled persistence
renders the restored state without writing or clearing session memory. Rendering a form alone does
not update memory. Independently open forms retain their own captures even when another tab changes memory.
Signed `query=null` means legacy origin without captured query: it does not clear session state.
Signed `query=""` means explicit-empty restoration. Old unsigned key-only origins likewise have no capture.

Parser limits are 16,384 ASCII bytes for a token, 12,288 bytes for decoded serialized JSON, 8,192 UTF-8
bytes for the query and 128 query pairs. Tokens are uncompressed. Oversized/malformed input received by
Django safely uses the configured fallback (subject to its availability and configuration).
These bounds are not a guarantee that the full percent-encoded request line fits a browser, proxy or
server limit: an upstream 414/400 may occur before Django receives the request and can choose fallback.

After `SECRET_KEY` rotation, old signed links fail validation and use the configured fallback unless
the old key remains in Django's `SECRET_KEY_FALLBACKS`. Removing it retires those links again.
Signatures never bypass destination permissions; there is no package-specific key-management setting.

Invalid submissions retain the capture in the existing full-path form action. Polymorphic selectors
forward cancel-only signed state into the concrete create form, without expanding `cv_success_keys`.
Save and successful deletion keep their existing redirects and do not restore Cancel query state.
For permission omission, fallback errors and the required copied-template migration, see
[Dynamic cancel navigation](../migrating-1.0.md#dynamic-cancel-navigation).

## Filter

Settings for filter.

| Key                           | Description                                     | Type   | Default            |
|-------------------------------|-------------------------------------------------|--------|--------------------|
| CRUD_VIEWS_FILTER_PERSISTENCE            | Store filter in Django session                  | `bool` | True               |
| CRUD_VIEWS_FILTER_PINNED                 | When `True`, list/card filters render always-open and the filter toggle button is hidden. Per-view override via `cv_filter_pinned`. | `bool` | False |

## View Context Actions

Default context actions for CRUD views.

| Key                           | Description   | Type        | Default                  |
|-------------------------------|---------------|-------------|--------------------------|
| CRUD_VIEWS_LIST_CONTEXT_ACTIONS          | Global switch | `List[str]` | `parent, list, filter, create` |
| CRUD_VIEWS_DETAIL_CONTEXT_ACTIONS        | Global switch | `List[str]` | `home, detail, update, delete` |
| CRUD_VIEWS_CREATE_CONTEXT_ACTIONS        | Global switch | `List[str]` | `home, create`                 |
| CRUD_VIEWS_UPDATE_CONTEXT_ACTIONS        | Global switch | `List[str]` | `home, detail, update, delete` |
| CRUD_VIEWS_DELETE_CONTEXT_ACTIONS        | Global switch | `List[str]` | `home, detail, update, delete` |
| CRUD_VIEWS_MANAGE_CONTEXT_ACTIONS        | Global switch | `List[str]` | `home`                         |
| CRUD_VIEWS_CREATE_SELECT_CONTEXT_ACTIONS | Global switch | `List[str]` | `home, create_select`          |
| CRUD_VIEWS_POLYMORPHIC_CREATE_CONTEXT_ACTIONS | Global switch | `List[str]` | `home`                    |

### Context-button template

| Key | Description | Type | Default |
| --- | --- | --- | --- |
| CRUD_VIEWS_CONTEXT_BUTTON_TEMPLATE | Default template for context buttons without a button-specific template. | `str` | `crud_views/tags/context_action.html` |

The default follows the theme template path: `<theme_path>/tags/context_action.html`, normally
`crud_views/tags/context_action.html`. A button's `template_code` takes precedence over its `template`,
and either takes precedence over this setting. See [Context buttons](context_buttons.md).

## List Actions

Default list actions for list view.

| Key          | Description   | Type        | Default                  |
|--------------|---------------|-------------|--------------------------|
| CRUD_VIEWS_LIST_ACTIONS | Global switch | `List[str]` | `detail, update, delete` |

## Inaccessible actions

| Key | Description | Type | Default |
|-----|-------------|------|---------|
| CRUD_VIEWS_INACCESSIBLE_ACTIONS | `"hide"`, `"disable"` or a mapping with the keys `"permission"` and `"state"`, each `"hide"` or `"disable"`: how actions the user may not use are rendered. Overridable per ViewSet (`inaccessible_actions`) and per view (`cv_inaccessible_actions`). See [Hide or disable inaccessible actions](inaccessible_actions.md) and [A mode for each reason](inaccessible_actions.md#a-mode-for-each-reason). Invalid values raise `crud_views.E104`. | `str` or `dict` | `hide` |

## Action menus

| Key | Description | Type | Default |
|-----|-------------|------|---------|
| CRUD_VIEWS_LIST_ACTIONS_INLINE | List row actions kept as buttons; the rest go into a `⋯` menu. `None`: no menu. See [Action menus](action_menus.md). Invalid values raise `crud_views.E105`. | `list[str] \| None` | `None` |
| CRUD_VIEWS_CONTEXT_ACTIONS_INLINE | The same for the context toolbar. | `list[str] \| None` | `None` |
| CRUD_VIEWS_CARD_ACTIONS_INLINE | The same for card actions. | `list[str] \| None` | `None` |
| CRUD_VIEWS_LABEL_MODE_DEFAULTS | Label-mode floor per button location (`"context"`, `"list"`, `"card"`, `"form"`, `"bulk"`), merged per location over theme registrations and package defaults: omitted locations retain their theme value, else package default. Read at call time. See [Label-mode configuration](#label-mode-configuration). Invalid values raise `crud_views.E108`. | `dict[str, str]` | `{"context": "icon", "list": "icon", "card": "both", "form": "label", "bulk": "both"}` |
| CRUD_VIEWS_CONTEXT_ACTIONS_LABEL_MODE | Label mode per context toolbar action key (`"label"`, `"icon"`, `"both"`), used whole when neither the view nor its ViewSet sets a map. A key not named falls through to the target view's `cv_context_action_label_mode`, then to the `"context"` entry of `CRUD_VIEWS_LABEL_MODE_DEFAULTS` (package default `"icon"`). See [Label-mode configuration](#label-mode-configuration). Invalid values raise `crud_views.E106`. | `dict[str, str]` | `{}` |
| CRUD_VIEWS_LIST_ACTIONS_LABEL_MODE | Label mode per list row action key, used whole when neither the view nor its ViewSet sets a map. A key not named takes the `"list"` entry of `CRUD_VIEWS_LABEL_MODE_DEFAULTS` (package default `"icon"`). See [Label-mode configuration](#label-mode-configuration). Invalid values raise `crud_views.E106`. | `dict[str, str]` | `{}` |
| CRUD_VIEWS_FORM_ACTIONS_LABEL_MODE | Label mode per crispy form-button kind (`submit`, `cancel`, `delete`, `filter-submit`, `filter-reset`), used whole when the owning view and its ViewSet set no map, and by forms without a crud_views owner. A kind not named takes the `"form"` entry of `CRUD_VIEWS_LABEL_MODE_DEFAULTS` (package default `"label"`). Read at startup. See [Label-mode configuration](#label-mode-configuration). Invalid values, unknown kinds included, raise `crud_views.E106`. | `dict[str, str]` | `{}` |

### Label-mode configuration

!!! example "Try it live"
    The [Label Modes & Icons example](https://django-crud-views-demo.onrender.com/label-modes/gadget/) in the live demo
    sets a list and a toolbar map to label, both and icon — log in as `alice` / `alice`. See
    [Live demo](../getting_started/demo.md) for data resets and wake-up time.

A button shows its label as text only (`"label"`), as an icon with a visually hidden label and a tooltip (`"icon"`) or
as both (`"both"`). Several knobs choose the mode, and they do not combine the same way: the defaults setting is
merged per location, every per-action map replaces the layer below it whole.

| Knob | merge or replace | layer | keys |
|---|---|---|---|
| `CRUD_VIEWS_LABEL_MODE_DEFAULTS` | merged per location over theme registrations, then package defaults `{"context": "icon", "list": "icon", "card": "both", "form": "label", "bulk": "both"}` | project floor (setting) | button location: `"context"`, `"list"`, `"card"`, `"form"` (the crispy form buttons), `"bulk"` (the bulk toolbar buttons) |
| `CRUD_VIEWS_CONTEXT_ACTIONS_LABEL_MODE` | replace: used whole when no ViewSet or view map is set | setting | context toolbar action key |
| `CRUD_VIEWS_LIST_ACTIONS_LABEL_MODE` | replace: used whole when no ViewSet or view map is set | setting | list row action key |
| `CRUD_VIEWS_FORM_ACTIONS_LABEL_MODE` | replace: used whole when no ViewSet or view map is set, and for forms without a crud_views owner | setting | form kind |
| `ViewSet` `context_actions_label_mode` / `list_actions_label_mode` | replace the setting whole; `None` inherits, `{}` selects an empty map | ViewSet | action key |
| `CrudView` `cv_context_actions_label_mode` / `cv_list_actions_label_mode` | replace the ViewSet and the setting whole; `None` inherits, `{}` selects an empty map | view rendering the group | action key |
| `ViewSet` `form_actions_label_mode` | replace the setting whole; `None` inherits, `{}` selects an empty map | ViewSet | form kind |
| `CrudView` `cv_form_actions_label_mode` | replace the ViewSet and the setting whole; `None` inherits, `{}` selects an empty map | view owning the form | form kind |
| `cv_context_action_label_mode` | scalar override, nothing merged; `None` means unset | target view (the view a toolbar button opens) | none: one string |
| `cv_card_actions_label_mode` | scalar override, nothing merged; `None` means the `"card"` floor | card view | none: one string |

Existing per-action maps keep whole-dict replacement semantics. The floor layers merge per location, not per
action key: package → theme registration → `CRUD_VIEWS_LABEL_MODE_DEFAULTS`. The singular `cv_context_action_label_mode` (a string, set on the view a
button opens) is not the plural `cv_context_actions_label_mode` (a dict, set on the page showing the toolbar); see
[Target-view default](action_menus.md#target-view-default). In which order the knobs apply is described once per
location: [context](action_menus.md#context-label-mode-resolution),
[list](action_menus.md#list-label-mode-resolution), [card](action_menus.md#card-label-mode-resolution) and
[form](action_menus.md#form-label-mode-resolution). A form button selects its owning view first and only then a map.

To get the 0.29 label-only card buttons back on every card view of the project:

```python
# settings.py
CRUD_VIEWS_LABEL_MODE_DEFAULTS = {"card": "label"}
```

Independently of that, to show icon and text on every toolbar button that no map, button or target view decides:

```python
# settings.py
CRUD_VIEWS_LABEL_MODE_DEFAULTS = {"context": "both"}
```

To give the save button of every form its icon and make cancel icon-only, while the other kinds keep the `"form"`
floor:

```python
# settings.py
CRUD_VIEWS_FORM_ACTIONS_LABEL_MODE = {"submit": "both", "cancel": "icon"}
```

The two kinds of knob are read at different times. `CRUD_VIEWS_LABEL_MODE_DEFAULTS` is read on every call, so a
change applies at once. `CRUD_VIEWS_FORM_ACTIONS_LABEL_MODE` behaves like `CRUD_VIEWS_CONTEXT_ACTIONS_LABEL_MODE` and
`CRUD_VIEWS_LIST_ACTIONS_LABEL_MODE`: it is read once at startup into the `crud_views_settings` object
(`crud_views.lib.settings`) and not refreshed afterwards. An `override_settings` of one of these maps in a test does
not change rendering; set the attribute on `crud_views_settings` instead (pytest: `monkeypatch.setattr`), or
configure the map in the test settings. `override_settings(CRUD_VIEWS_LABEL_MODE_DEFAULTS=...)` does change the
floor, for the kinds the selected map does not name.

The resolved values are available in Python:

- `crud_views.lib.view.label_mode.default_label_mode(location)` returns the floor of `"context"`, `"list"`, `"card"`, `"form"`
  or `"bulk"`: the setting's entry for it, else the theme registration, else the package default. It reads the setting on every call, so
  `override_settings` in tests applies without a reset. An unknown `location` is a caller bug and raises `ValueError`
  in every mode.
- `crud_views.lib.view.label_mode.LABEL_MODE_DEFAULTS` is the read-only package default map (a `MappingProxyType`);
  change the floor with the setting or theme registration, not by assigning to it.
- `crud_views.lib.view.label_mode.register_label_mode_defaults(defaults)` registers a validated theme dict,
  merging per location with later calls winning. Invalid registration always raises before any update; see
  [the executable theme recipe](theme.md#register-theme-defaults).
- `CardListView.cv_get_card_actions_label_mode()` returns the mode a card action without its own `label_mode` gets:
  `cv_card_actions_label_mode` when set, else `default_label_mode("card")`.
- `CrudView.cv_get_form_actions_label_mode()` returns the selected form map, `cv_get_action_label_mode("form", kind)`
  the mode of one form kind.

System check `crud_views.E108` (error) reports a setting that is not a dict, a key that is not a button location and a
mode that is not exactly `"label"`, `"icon"` or `"both"`. At render an unknown key is ignored. A setting that is not a
dict, or an invalid mode for the location being rendered, raises `ValueError` in strict mode
([`CRUD_VIEWS_STRICT`](#basic-settings), default `DEBUG`); otherwise it logs one warning per location and value and
the location falls back to its theme registration, else its package default.

## Icons

| Key | Description | Type | Default |
|-----|-------------|------|---------|
| CRUD_VIEWS_ICONS | Semantic icon name to icon value; merged per key over the defaults. Includes `actions-menu` and `filter`, which replace the removed `CRUD_VIEWS_ACTIONS_MENU_ICON` and `CRUD_VIEWS_FILTER_ICON`. See [Icons](icons.md). | `dict[str, str]` | `{}` |
| CRUD_VIEWS_ICON_LIBRARIES | Library prefix to library config (renderer, class, ...); merged per prefix over the built-ins `far`, `fas`, `bi`. See [Icons](icons.md#libraries). | `dict[str, dict]` | `{}` |

## Headings

| Key | Description | Type | Default |
|-----|-------------|------|---------|
| CRUD_VIEWS_HEADER_LEVEL | The level of your `{% cv_header %}` in the base template (1–5). The package's own headings (card titles, workflow sections, object-detail groups, the accordion) render one level below it and keep their look; the modal title renders at it. `None` leaves every heading at its stock level. See [Heading levels](templates.md#heading-levels). Invalid values raise `crud_views.E107`. | `int \| None` | `None` |

## Buttons

| Key | Description | Type | Default |
|-----|-------------|------|---------|
| CRUD_VIEWS_BUTTON_CLASSES | `location:slot` key to the CSS classes of a button; merged per key over the defaults, `None` switches the classes off. Replaces the removed `CRUD_VIEWS_FILTER_RESET_BUTTON_CSS_CLASS` (`form:filter-reset`). See [Buttons](buttons.md). | `dict[str, str \| None]` | `{}` |

## Content Security Policy (CSP)

django-crud-views is compatible with strict Content Security Policy headers. The package does not use inline scripts, inline event handlers, inline styles, or `javascript:` URIs.

Projects can enforce a CSP without `unsafe-inline` for both `script-src` and `style-src` directives. For nonce-based strict CSP (`'strict-dynamic'`), the asset tags emit nonces automatically — see [Nonce support](#nonce-support).

### Template tags

The `{% cv_config %}` template tag renders server-side request data as `data-*` attributes on a hidden DOM element. Place it in your base template where `{% cv_const_js %}` was previously used:

```html
{% load crud_views %}

{% cv_config %}
{% cv_css %}
{% cv_js %}
```

The `{% cv_const_js %}` tag still works as a backwards-compatible alias but renders the same CSP-safe output as `{% cv_config %}`.

!!! warning "Upgrading from < 0.4.0: `{% cv_csrf_token %}` was removed"

    The `{% cv_csrf_token %}` template tag was removed in the 0.4.0 CSP refactor. If you upgrade from
    an earlier version you will get `TemplateSyntaxError: Invalid block tag 'cv_csrf_token'`. Remove the
    tag from your templates — CSRF/config data is now provided by `{% cv_config %}` (or its alias
    `{% cv_const_js %}`) in your base template, as shown above.

### JavaScript architecture

All interactive behavior is handled via event delegation in external static files: list action form submissions, cancel button navigation and alert dismissal in `viewset.js`, the filter toggle in `list.filter.js`, modals in `modal.js`. Calls into Bootstrap go through `cv.adapters`, see [JavaScript](javascript.md). Dynamic data is passed from Django to JavaScript through `data-*` attributes:

- `#cv-config` element carries `data-request-path` and `data-query-string`
- `[data-cv-action="submit-form"]` elements trigger form submission
- `[data-cv-cancel-url]` elements trigger navigation
- `[data-cv-alert-dismiss]` elements close their nearest `role="alert"` frame through `cv.adapters.alert`, see [Dismissible alerts](javascript.md#dismissible-alerts)

For host-allowlist policies (`script-src 'self'`) no nonces or hashes are required. Nonce-based policies are supported automatically — see below.

### Nonce support

Under a strict CSP (`script-src 'nonce-…' 'strict-dynamic'`), browsers ignore host allowlists, so every `<script>` tag needs a `nonce` attribute. `{% cv_js %}` and `{% cv_css %}` detect the request's CSP nonce automatically and render it on every tag — no configuration needed:

- **Django 6.0+ built-in CSP**: enable `django.middleware.csp.ContentSecurityPolicyMiddleware` and include the `CSP.NONCE` sentinel in `SECURE_CSP`. The tags use `django.middleware.csp.get_nonce()`.
- **Django 4.2/5.2 with [django-csp](https://django-csp.readthedocs.io/)**: the tags read the `request.csp_nonce` attribute set by `CSPMiddleware`.
- **Custom setups**: store the nonce on the request under the attribute named by `CRUD_VIEWS_CSP_NONCE_ATTR` (default `csp_nonce`), or expose it as a `csp_nonce` template context variable.

Without CSP middleware the output is unchanged — no nonce attributes are rendered. The tags need the `django.template.context_processors.request` context processor (part of Django's default template configuration).

!!! warning "Nonces and cached HTML"

    A nonce is generated per request. If rendered pages are cached (Django's cache
    middleware, a reverse proxy, or a CDN), the cached HTML keeps the nonce it was
    rendered with while each new response carries a fresh header nonce — and the
    browser then blocks the assets. Exclude nonce-bearing pages from HTML caching,
    or use a host-allowlist policy instead of a nonce-based one.

| Key                        | Description                                                        | Type  | Default     |
|----------------------------|--------------------------------------------------------------------|-------|-------------|
| CRUD_VIEWS_CSP_NONCE_ATTR  | Request attribute the asset tags read the CSP nonce from           | `str` | `csp_nonce` |

### Subresource integrity (SRI)

Asset bundles registered via `register_assets()` accept `Asset` instances alongside plain path strings, carrying `integrity` and `crossorigin` attributes for external URLs:

```python
from crud_views.lib.assets import Asset, register_assets

register_assets(
    key="my_widget",
    js=[
        "my_widget/widget.js",  # own static file — no SRI needed
        Asset(
            path="https://cdn.example.com/lib.min.js",
            integrity="sha384-…",  # crossorigin="anonymous" is added automatically
        ),
    ],
)
```

System checks validate SRI metadata at startup: `crud_views.E330` rejects integrity values without a `sha256-`/`sha384-`/`sha512-` prefix, and `crud_views.W332` warns when integrity is set on a same-origin static path (SRI there breaks on every asset edit and adds no security value).

## Asset bundling

| Key                       | Description                                                                                       | Type   | Default |
|---------------------------|---------------------------------------------------------------------------------------------------|--------|---------|
| CRUD_VIEWS_ASSETS_BUNDLED | `{% cv_js %}`/`{% cv_css %}` emit only external (CDN) entries; a bundler such as django-pipeline delivers all local assets. See [Bundling with django-pipeline](assets.md#bundling-with-django-pipeline). | `bool` | `False` |

## django-tables2 compatibility

The list view table template `crud_views/table/bootstrap5.html` works with **both django-tables2 2.x and 3.x**.

django-tables2 3.0 renamed the `{% querystring %}` template tag to `{% querystring_replace %}` (to avoid shadowing Django 5.1's built-in `querystring` tag). To stay compatible across versions, the crud_views template uses the `{% cv_querystring %}` template tag, which delegates to whichever tag the installed django-tables2 version provides. No manual `DJANGO_TABLES2_TEMPLATE` switching is needed — just point it at the template:

```python
DJANGO_TABLES2_TEMPLATE = "crud_views/table/bootstrap5.html"
```

If you write your own table template, use `{% cv_querystring %}` (after `{% load crud_views %}`) in place of django-tables2's `{% querystring %}` / `{% querystring_replace %}` to keep it version-agnostic.

## crud_views_object_detail

Settings for the rich property-display [ObjectDetailView](object_detail_view.md), shipped
in-tree as the optional `crud_views_object_detail` app. These are prefixed with
`CRUD_VIEWS_OBJECT_DETAIL_` — see [ObjectDetailView settings](object_detail_settings.md) for
the full reference.

## Ancestor authorization

Defaults for the ancestor checks of nested ViewSets; see
[Ancestor authorization](nested.md#ancestor-authorization).

| Key | Description | Type | Default |
|---|---|---|---|
| CRUD_VIEWS_ANCESTOR_PERMISSION_CASCADE | `True`: a nested request checks every protected ancestor. `False`: only the nearest protected one | `bool` | `True` |
| CRUD_VIEWS_ANCESTOR_READ_PERMISSIONS | Pair for Read endpoints (list, card, detail, child redirect, manage) | `dict` with `nearest`, `higher` | `{"nearest": "view", "higher": "view"}` |
| CRUD_VIEWS_ANCESTOR_WRITE_PERMISSIONS | Pair for Write endpoints (create, update, delete, ordered up/down, polymorphic create and type selection) | `dict` with `nearest`, `higher` | `{"nearest": "change", "higher": "view"}` |

The values are permission-map keys, looked up in the map of each ancestor being checked. A mapping must name
both `nearest` and `higher`, as non-empty strings without surrounding whitespace, and nothing else. The cascade
value must be a real boolean. An invalid value fails with a Pydantic `ValidationError` at startup; there is no
partial merge with the defaults. Like the other settings, they are read once at startup.

A requested ViewSet's own `AncestorPolicy(cascade=..., read=..., write=...)` replaces these values for requests
to that ViewSet, and its `actions` entries replace them per endpoint. There is no global provider, ancestor
fallback or action map.

For example, to require `change` on every checked ancestor for writes:

```python
# settings.py
CRUD_VIEWS_ANCESTOR_PERMISSION_CASCADE = True
CRUD_VIEWS_ANCESTOR_READ_PERMISSIONS = {"nearest": "view", "higher": "view"}
CRUD_VIEWS_ANCESTOR_WRITE_PERMISSIONS = {"nearest": "change", "higher": "change"}
```

## Permission caching

For model-backed views, `ViewSet.default_permissions` derives the permission vocabulary (`view`, `add`,
`change`, `delete`, plus custom model permissions) from the model's `ContentType` and `Permission` rows.
It is a property backed by `_default_permissions`, initially `None`. The first **nonempty** result is
cached per `ViewSet` instance; later accesses reuse it without database queries. An **empty** result is
not cached, so later accesses retry the lookup.

Consequences:

- After a nonempty vocabulary has been cached, permissions added or renamed at runtime (e.g. via the
  admin) are not picked up by that instance. Normally, restarting the process creates fresh ViewSets.
- If the tables exist but permission rows have not yet been created, a later access can find those rows
  after they are created; the empty result does not persist until restart.
- The first access requires migrations to have run (the `Permission` and `ContentType` tables must exist).

This vocabulary cache stores permission names, not per-resource permission decisions for a user or
object. Those access checks remain separate. Resource-backed ViewSets use their explicit
`resource_permissions` mapping instead of this model vocabulary lookup.
