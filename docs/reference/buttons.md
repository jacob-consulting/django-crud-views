# Buttons

django-crud-views gives every action button a **semantic variant** (`primary`, `secondary`, `tertiary`, `danger`) and
resolves the CSS classes of every button from one layered table keyed `location:slot`. A theme restyles all buttons by
registering classes, and only needs a template when the markup itself differs. The button templates are split into
one-line **logic templates** and presentation-only **leaves**.

The public module is `crud_views.lib.button_classes`.

!!! example "Try it live"
    The [Label Modes & Icons example](https://django-crud-views-demo.onrender.com/label-modes/gadget/) in the live demo
    shows label, icon and both modes side by side — log in as `alice` / `alice`. See
    [Live demo](../getting_started/demo.md) for data resets and wake-up time.
    The [Theme example](https://django-crud-views-demo.onrender.com/theming/) points to how a theme restyles them.

## Public theme API

These declarations are stable under the [API stability policy](../development/stability.md#theme-and-extension-api).
Core and workflow key names in the tables below are stable; default CSS class strings are presentation.
Structural values retain their documented semantics. Experimental navigation defaults keep their separate tier.

**Button classes (stable)** — `crud_views.lib.button_classes`:
`register_button_classes`, `get_button_classes`, `get_button_class`

## Variants

A variant says how prominent or dangerous an action is, independent of the theme. The four values are the members of
`crud_views.lib.view.variant.Variant`:

| Value | Meaning |
|---|---|
| `primary` | the main action of a page or row |
| `secondary` | an ordinary action |
| `tertiary` | a low-key action |
| `danger` | an action that destroys data |

The variant of an action button comes from the view the button targets, through the class attribute
`cv_action_variant`:

| View | Default `cv_action_variant` |
|---|---|
| `CreateView` (key `create`) | `primary` |
| `PolymorphicCreateSelectView` (key `create_select`) | `primary` |
| `DeleteView` (key `delete`) | `danger` |
| every other view | `secondary` |

```python
class AuthorDetailView(DetailViewPermissionRequired):
    cv_action_variant = "tertiary"  # every button that targets this view
```

A single button can override the variant of its target:

- `ContextButton.variant` is `str | None`, default `None` (the target view's variant). See
  [Context buttons](context_buttons.md).
- `CardAction.variant` is `str | None`, default `None` (the target view's variant). See
  [Card list view](card-list-view.md#cardaction-fields).

A value other than the four variants fails the system check `viewset.E209`.

### Emphasis

Variants remain semantic; the class table determines their visual emphasis by location. Repeated list and card
actions are unfilled at rest. Keep `variant="primary"` for the lead action: stock cards give it a primary outline so that
Details remains distinct from an ordinary action such as Edit. A container declares at most one primary action;
declaring none is allowed. Native Bootstrap hover, focus and active states may fill outline buttons.

Buttons filled at rest belong to page-level regions, including form submits and toolbars where a theme fills
`context:primary`. The stock bulk toolbar is a deliberate exception: all its action variants use filled buttons.
See [Bulk actions](bulk_actions.md).

This is Presentation-tier guidance under the [API stability policy](../development/stability.md#theme-and-extension-api).
The emphasis rule is not checked today.

## The class table

The classes of a button are looked up by a `location:slot` key. The **location** says where the button sits; the
**slot** is an action variant, a form kind, or a structural/utility part, according to this grammar:

| Family | Locations | Second segment | Accepted shape |
|---|---|---|---|
| Action variants | `context`, `list`, `card`, `bulk` | `primary`, `secondary`, `tertiary`, `danger` | `location:variant` or `location:variant:mode` |
| Form kinds | `form` | `submit`, `cancel`, `delete`, `filter-submit`, `filter-reset` | `form:kind` or `form:kind:mode` |
| Structural and utility slots | locations in the default table below | the listed slot, such as `container`, `active`, or `icon-host` | `location:slot`, with no mode suffix |

The modes are `icon`, `both`, and `label`. Every form kind accepts all three, so `form:submit:icon`,
`form:cancel:both`, and `form:filter-reset:label` are valid keys in both theme registrations and
`CRUD_VIEWS_BUTTON_CLASSES`. A class key does not require an icon to be configured. `form:submitt:icon` has an
unknown kind, `form:container:icon` uses `container`, which is not a form kind, and `form:primary:icon` puts an action
variant where a form kind is required: all receive the unknown-key W362 warning. `form:submit:iconn` has a known
kind but an unknown mode, so W362 names that mode and lists the valid modes instead.
Bulk variant keys follow the same grammar: `bulk:danger:icon` is valid; `bulk:unknown:icon`,
`bulk:danger:unknown` and utility mode keys such as `bulk:toolbar:icon` receive W362.

For how a card button gets its mode, see [Card list view](card-list-view.md); toolbar and row buttons follow
[Context label-mode resolution](action_menus.md#context-label-mode-resolution) and
[List label-mode resolution](action_menus.md#list-label-mode-resolution), with `icon` as the package floor when nothing
is configured. Lookup reads `location:slot:mode` when that key is present and falls back to `location:slot`
otherwise, in one step. A present mode entry of `None` or `""` suppresses classes for that mode; it does not fall
through to the base. No default defines a mode key: a theme defines only the modes that differ from its base entry.

For example, a caller supplying a form mode can use this settings override:

```python
CRUD_VIEWS_BUTTON_CLASSES = {
    "form:submit": "btn-submit",
    "form:submit:icon": "btn-submit-icon",
}
# get_button_class("form", "submit", "icon") -> "btn-submit-icon"
# get_button_class("form", "submit", "both") -> "btn-submit"
```

Removing `form:submit:icon` makes the icon lookup use `form:submit` too; setting it to `None` or `""` returns
no classes for that mode. Settings override theme values at the same exact key, while a theme mode entry still
wins over a settings base entry. A crispy form button in a layout (such as `FormActions`) renders through the
form-button leaf and looks up `form:<kind>:<mode>` with its resolved mode, the `"form"` floor of
[`CRUD_VIEWS_LABEL_MODE_DEFAULTS`](settings.md#label-mode-configuration) (package default `"label"`); its `slot=` picks
the kind. A button added with `helper.add_input()` stays a crispy input and reads only `form:<kind>`.

A `context:<variant>:<mode>` or `list:<variant>:<mode>` key applies to every toolbar or row button whose mode resolves
to that mode. Without label-mode configuration every toolbar and row button resolves to the package floor `icon`, so
registering `context:<variant>:icon` and `list:<variant>:icon` restyles all of them, while `:label` and `:both` keys
apply to the buttons a map, a context button, a target view or `CRUD_VIEWS_LABEL_MODE_DEFAULTS` gives that mode.

| Key | Default |
|---|---|
| `context:primary` / `context:secondary` / `context:tertiary` / `context:danger` | `btn btn-outline-primary btn-lg` |
| `list:primary` / `list:secondary` / `list:tertiary` / `list:danger` | `btn btn-outline-primary btn-xs` |
| `card:primary` | `btn btn-outline-primary btn-sm` |
| `card:secondary` | `btn btn-outline-secondary btn-sm` |
| `card:tertiary` | `btn btn-outline-secondary btn-sm` |
| `card:danger` | `btn btn-outline-secondary btn-sm` |
| `context:container` | `btn-group btn-group-lg` |
| `list:container` | `btn-group btn-group-xs` |
| `card:container` | `d-flex gap-2` |
| `context:container-list` / `list:container-list` / `card:container-list` | `None` |
| `context:container-item` / `list:container-item` / `card:container-item` | `""` |
| `context:container-single` / `list:container-single` / `card:container-single` | `"container"` |
| `context:container-tag` / `list:container-tag` | `"fieldset"` |
| `card:container-tag` | `"div"` |
| `context:container-label` / `list:container-label` | `"Actions"` (translated) |
| `card:container-label` | `None` |
| `context:menu-toggle` | `btn btn-outline-primary btn-lg` |
| `list:menu-toggle` | `btn btn-outline-primary btn-xs` |
| `card:menu-toggle` | `btn btn-outline-secondary btn-sm` |
| `context:menu-wrapper` / `list:menu-wrapper` | `btn-group` |
| `card:menu-wrapper` | `dropdown` |
| `menu:item` | `dropdown-item` |
| `form:submit` | `btn btn-primary` |
| `form:cancel` | `btn btn-secondary` |
| `form:delete` | `btn btn-primary` |
| `form:filter-submit` | `btn btn-primary` |
| `form:filter-reset` | `btn btn-secondary` |
| `form:actions` / `form:filter-actions` | `""` |
| `form:column-1` | `col-md-1` |
| `form:column-2` | `col-md-2` |
| `form:column-3` | `col-md-3` |
| `form:column-4` | `col-md-4` |
| `form:column-5` | `col-md-5` |
| `form:column-6` | `col-md-6` |
| `form:column-7` | `col-md-7` |
| `form:column-8` | `col-md-8` |
| `form:column-9` | `col-md-9` |
| `form:column-10` | `col-md-10` |
| `form:column-11` | `col-md-11` |
| `form:column-12` | `col-md-12` |
| `form:cancel-tag` | `"button"` (`"a"`: an eligible cancel renders as a native link, see [Forms](#forms)) |
| `conditional:legend` | `""` |
| `formset:legend` | `""` |
| `formset:control` | `btn btn-light` |
| `formset:container` | `btn-group` |
| `formset:control-danger` | `btn btn-danger` |
| `card-order:toggle` | `btn btn-outline-secondary` |
| `card-order:container` | `btn-group btn-group-sm` |
| `language:toggle` | `btn btn-outline-secondary` |
| `object-detail:property-detail` | `btn btn-link p-0 ms-1 align-baseline text-muted` |
| `context:active` / `list:active` / `card:active` | `active` |
| `menu:active` | `active` |
| `card-order:active` | `active` |
| `card:flex` | `flex-grow-1` |
| `context:hidden-label` / `list:hidden-label` / `card:hidden-label` / `form:hidden-label` | `visually-hidden` |
| `pagination:hidden-label` | `visually-hidden` |
| `card:root` | `card mb-3` |
| `card:body` | `card-body` |
| `card:title` | `card-title` |
| `alert:error` | `alert alert-danger` |
| `alert:warning` | `alert alert-warning` |
| `alert:success` | `alert alert-success` |
| `alert:info` | `alert alert-info` |
| `alert:debug` | `alert alert-secondary` |
| `alert:dismissible` | `alert-dismissible fade show` |
| `alert:close` | `btn-close` |
| `context:icon-host` / `list:icon-host` / `card:icon-host` / `menu:icon-host` / `form:icon-host` | `{name_class}` |
| `heading:size-1` / `heading:size-2` / `heading:size-3` / `heading:size-4` / `heading:size-5` / `heading:size-6` | `h1` / `h2` / `h3` / `h4` / `h5` / `h6`, respectively |
| `heading:icon-host` | `{name_class}` |
| `heading:icon-inline` | `me-2` |
| `heading-page:icon-inline` / `heading-modal:icon-inline` | `""` |
| `manage:badge-model` | `badge bg-secondary` |
| `manage:badge-resource` | `badge bg-info text-dark` |
| `manage:badge-objects` | `badge bg-light text-dark border` |
| `manage:badge-permission` | `badge bg-primary` |
| `manage:badge-group` | `badge cv-manage-badge-group` |
| `manage:badge-policy-global` | `badge bg-success` |
| `manage:badge-policy-strict` | `badge bg-success` |
| `manage:badge-policy-na` | `badge bg-secondary` |
| `manage:row-default` | `cv-manage-default` |
| `manage:help` | `btn btn-sm btn-outline-secondary` |
| `manage:trace-allowed` | `badge bg-success` |
| `manage:trace-denied` | `badge bg-danger` |
| `manage:trace-not-found` | `badge bg-warning text-dark` |
| `manage:trace-login-redirect` | `badge bg-warning text-dark` |
| `manage:trace-error` | `badge bg-warning text-dark` |
| `manage:trace-no-such-route` | `badge bg-warning text-dark` |
| `manage:trace-passed` | `badge bg-success` |
| `manage:trace-skipped` | `badge bg-secondary` |
| `manage:trace-not-reached` | `badge bg-secondary` |
| `manage:trace-not-evaluated` | `badge bg-warning text-dark` |

The default table has 142 keys: the rows with four variants stand for four keys each, the rows with three locations
for three, the `*:hidden-label` row of the button locations for four and the button `*:icon-host` row for five.
Heading styling adds six size keys, two shared icon keys and two location defaults. Alert styling has five level
keys and two dismissal utilities; the two form-group utilities each contribute one key, numbered columns contribute
twelve width keys, ViewSet Navigation contributes six keys, bulk selection contributes eleven keys, breadcrumbs
contribute three keys, and manage diagnostics contribute twenty keys. Manage values replace complete class strings;
theme registrations override defaults and project settings override the theme. The `context` and `list` buttons
look the same for every variant by default, the `card` buttons distinguish them. Mode keys such as
`card:tertiary:icon` and `form:submit:icon` are addressable but not shipped; their possible combinations are excluded
from the default-table count.

### Breadcrumb classes

These ordinary keys style the existing breadcrumb without copying its template.

| Key | Default |
|---|---|
| `breadcrumb:list` | `breadcrumb` |
| `breadcrumb:item` | `breadcrumb-item` |
| `breadcrumb:item-active` | `active` |

`breadcrumb:list` styles the `ol`; `breadcrumb:item` styles every `li`; `breadcrumb:item-active`
adds a class contribution only to the final `li`. Defaults are overridden by theme registrations,
then by `CRUD_VIEWS_BUTTON_CLASSES` per key. Empty strings, `None` and other non-string values
produce an empty contribution. The final item's `aria-current="page"` remains independent of styling.
See the [breadcrumb registration example](theme.md#breadcrumb-class-registration) and
[breadcrumb reference](breadcrumb.md#styling).

### ViewSet Navigation classes

These six ordinary utility keys replace the complete class strings in the stock navbar leaves.
They do not accept label-mode suffixes.

| Key | Complete default classes |
|---|---|
| `navbar:wrapper` | `cv-navbar mb-3` |
| `navbar:identity` | `cv-navbar-identity mb-2 fw-medium mw-100 text-break` |
| `navbar:nav` | `nav nav-pills flex-wrap gap-1` |
| `navbar:item` | `nav-item mw-100` |
| `navbar:link` | `nav-link mw-100 text-break` |
| `navbar:link-active` | `active` |

`navbar:nav` styles the `ul` inside the navigation landmark; `navbar:item` styles each `li`.
`navbar:link-active` adds classes only to current links, independently of their `aria-current="true"`
and clickable `href`. The wrapper and identity keys apply when their corresponding stock leaves render.

The existing precedence applies per key: core defaults + installed-app defaults + theme registrations +
`CRUD_VIEWS_BUTTON_CLASSES`. Theme values registered with `register_button_classes()` replace defaults;
project settings override the theme. An explicit `None` or `""` removes that key's class contribution,
without restoring default classes. Clearing or replacing the active classes preserves current-link semantics.
See [ViewSet Navigation](navbar.md) for the full wrapper and independent component templates.

### Bulk selection classes

The eleven bulk keys replace complete class strings. The seven utility keys take no label-mode suffix;
the four variant keys accept `:label`, `:icon` and `:both`.

| Key | Complete default classes |
|---|---|
| `bulk:toolbar` | `mb-3` |
| `bulk:controls` | `d-flex align-items-center gap-3 mb-2` |
| `bulk:select-all` | `form-check mb-0` |
| `bulk:checkbox` | `form-check-input` |
| `bulk:actions` | `d-flex flex-wrap gap-2` |
| `bulk:card-cell` | `position-relative` |
| `bulk:card-select` | `form-check-input position-absolute top-0 start-0 translate-middle z-1` |
| `bulk:primary` | `btn btn-primary` |
| `bulk:secondary` | `btn btn-primary` |
| `bulk:tertiary` | `btn btn-primary` |
| `bulk:danger` | `btn btn-primary` |

`bulk:toolbar` styles the toolbar form; `bulk:controls` styles the row containing "Select this page" and the count.
`bulk:select-all` styles the label around the page checkbox, while `bulk:checkbox` styles that checkbox and each
table row checkbox. `bulk:actions` styles the row of action buttons. `bulk:card-cell` provides the positioning
context around one card; `bulk:card-select` styles the checkbox at the card's top-left corner.

Theme registrations override defaults and `CRUD_VIEWS_BUTTON_CLASSES` overrides the theme per key; `None` or
`""` removes the class contribution. The toolbar's native submit buttons use the destination's existing
`cv_action_variant` (inherited `secondary` by default), through `bulk:<variant>`. Their label mode comes from
the `bulk` location floor of `CRUD_VIEWS_LABEL_MODE_DEFAULTS` (default `both`), with unavailable icons falling
back to `label`. A present `bulk:danger:icon` overrides `bulk:danger` in effective icon mode, including an empty
string or `None` that suppresses classes. Unknown variants/modes and utility mode suffixes remain invalid.
Bulk buttons no longer inherit `form:submit` overrides; real form controls, review Confirm and all-blocked
Cancel retain their existing form styling. The four stock bulk defaults deliberately remain identical.

See [Bulk actions](bulk_actions.md#toolbar-buttons) for toolbar labels, selection and review templates.

### Manage diagnostic classes

The twenty `manage:*` entries above are complete utility class strings, without label-mode variants.
`manage:badge-model`, `manage:badge-resource` and `manage:badge-objects` label matrix facts; `manage:badge-permission` and
`manage:badge-group` describe gates; `manage:badge-policy-global`, `manage:badge-policy-strict` and
`manage:badge-policy-na` describe Guardian policy. `manage:row-default` owns default-value muting (keys remain
stronger), and `manage:help` styles the card/section documentation links. Default rows are not dimmed by opacity.
The ten `manage:trace-*` entries style outcomes and step results in the shared Access check partial. Their
visible translated words remain necessary: color alone must not convey authorization. These keys are available
even when `CRUD_VIEWS_MANAGE_ACCESS_TRACE` is off; that setting controls web exposure, not registry contents.

The **resource** badge means an explicitly mapped Django permission from `resource_permissions`, not a model
ContentType or a per-item grant. It replaces the **model** label for Resource actor/group/user/overflow cells;
model and Guardian labels stay unchanged. `manage:badge-resource` follows the same default → theme → project
precedence as every key. An explicit `""` or `None` override clears its classes while keeping the visible label.

The stock `cv-manage-badge-group` and `cv-manage-default` styles live in external `manage.css`. Replacing their
registry strings lets a theme own their appearance; the default-state JS uses data attributes, not those classes.
Keep textual labels and focus/help behavior when restyling. The one Show defaults switch hides default rows in
Views and Presentation only after successful JS setup; without JavaScript all rows are readable. See the
[theme registration recipe](theme.md#manage-class-registration) and [external asset contract](javascript.md#manage-defaults).
The stable inventories are 142 core keys and 18 optional workflow keys (160 together), including all twenty
manage keys. Installed totals also include the separate [experimental navigation defaults](#experimental-navigation-defaults).

### Numbered column classes

`Column1` through `Column12` read `form:column-1` through `form:column-12` at each render, including layouts
constructed before theme registration. Each value replaces the complete default class string: responsive strings
such as `col-12 col-lg-6` and other vocabularies such as `span-6` are supported. Theme values registered with
`register_button_classes()` override defaults; `CRUD_VIEWS_BUTTON_CLASSES` overrides the theme per key.
Unconfigured widths retain `col-md-N`. These utility keys do not accept label-mode suffixes.

`Column6("name", css_class="extra")` adds `extra` to the resolved classes. An empty string or `None` suppresses
the configured width classes while retaining caller extras. Repeated renders resolve the current configuration
without accumulating classes or mutating the layout. Explicit subclass `css_class` defaults remain authored
defaults; direct instance assignment to `css_class` replaces the assembled string, including prior extras.

The helpers preserve field rendering, IDs and additional attributes. For the audited installed Bootstrap 5 column
template, their local wrapper omits the pack's implicit `col-md` fallback. Explicit templates (including subclass
and template-name hooks), project overrides of the same template name, alternate packs and changed stock source
retain their own markup and any classes they deliberately emit. Plain crispy `Column` is unchanged. Rows and
the rest of a theme's grid remain the active template pack's responsibility; these keys alone do not implement
an alternate framework's grid.

### Experimental navigation defaults

These 18 keys are **experimental**, installed by `CrudViewsExperimentalConfig` only when
`crud_views_experimental` is enabled in `INSTALLED_APPS`;
feature use remains opt-in. They are separate from the stable 142-key core table and 18-key workflow inventory.
The optional apps contribute independently: core-only has **142 effective default keys**,
core + workflow has **160 effective default keys**, core + experimental has **160 effective default keys**,
and core + workflow + experimental has **178 effective default keys**, before other extension contributions.
Registration does not grant these slots stable status: minor releases may change them with changelog and
migration guidance, patch releases preserve compatibility, and stable promotion requires a separate maintainer decision.
See [Experimental navigation](../experimental/navigation.md) for the API and compatibility policy.

| Key | Complete default classes |
|---|---|
| `experimental-navigation-top:wrapper` | `cv-experimental-navigation-top` |
| `experimental-navigation-top:list` | `navbar-nav` |
| `experimental-navigation-top:item` | `nav-item dropdown` |
| `experimental-navigation-top:link` | `nav-link` |
| `experimental-navigation-top:dropdown-link` | `dropdown-item` |
| `experimental-navigation-top:link-active` | `active` |
| `experimental-navigation-top:link-section` | `active` |
| `experimental-navigation-top:toggle` | `nav-link dropdown-toggle` |
| `experimental-navigation-top:group` | `dropdown-header` |
| `experimental-navigation-top:dropdown` | `dropdown-menu` |
| `experimental-navigation-tree:wrapper` | `cv-experimental-navigation-tree mb-3` |
| `experimental-navigation-tree:list` | `list-unstyled mb-0` |
| `experimental-navigation-tree:item` | `position-relative` |
| `experimental-navigation-tree:link` | `text-decoration-none` |
| `experimental-navigation-tree:link-active` | `bg-primary text-white` |
| `experimental-navigation-tree:link-section` | `fw-medium text-decoration-underline` |
| `experimental-navigation-tree:toggle` | `btn btn-outline-secondary p-2` |
| `experimental-navigation-tree:group` | `fw-medium text-decoration-underline` |

Each slot follows defaults → theme registration → project `CRUD_VIEWS_BUTTON_CLASSES` precedence.
`None` or `""` suppresses that slot's classes. Only these exact keys are recognized; an arbitrary
`experimental-navigation-` prefix or a label-mode suffix does not bypass unknown-key checks.

Values replace the entire slot string, including Bootstrap utility tokens. For compact/plain rows, replace
the link and ordinary group values with `compact-tree-row`; do not append it to the stock underline utility.
Replace the toggle value to omit `p-2` when changing its padding, and coordinate its dimensions with the item
slot's gutter. The list's `mb-0` preserves the stock bottom margin without removing nested indentation.
The independent `link-section` slot continues to style current ancestors. See the
[earlier-theme class example](theme.md#finite-class-slots), which uses ordinary CSS without increased selector
specificity or important declarations. These slots remain experimental and opt-in.

### Optional workflow defaults

The 142-key table above is the stable core inventory. Installing `crud_views_workflow` adds these eighteen
app-owned defaults, making a stable core + workflow subset of 160 keys. Core-only has
142 effective default keys; core + workflow has 160 effective default keys. Only enabling
`crud_views_experimental` adds its 18 keys from `CrudViewsExperimentalConfig`:
core + experimental has 160 effective default keys, and core + workflow + experimental has
178 effective default keys. Other installed extensions may add more.

| Key | Complete default classes |
|---|---|
| `workflow:badge-primary` | `badge rounded-pill text-bg-primary` |
| `workflow:badge-secondary` | `badge rounded-pill text-bg-secondary` |
| `workflow:badge-success` | `badge rounded-pill text-bg-success` |
| `workflow:badge-danger` | `badge rounded-pill text-bg-danger` |
| `workflow:badge-warning` | `badge rounded-pill text-bg-warning` |
| `workflow:badge-info` | `badge rounded-pill text-bg-info` |
| `workflow:badge-light` | `badge rounded-pill text-bg-light` |
| `workflow:badge-dark` | `badge rounded-pill text-bg-dark` |
| `workflow:history-wrapper` | `table-responsive` |
| `workflow:history-table` | `table` |
| `workflow:transition-primary` | `btn btn-primary` |
| `workflow:transition-secondary` | `btn btn-secondary` |
| `workflow:transition-success` | `btn btn-success` |
| `workflow:transition-danger` | `btn btn-danger` |
| `workflow:transition-warning` | `btn btn-warning` |
| `workflow:transition-info` | `btn btn-info` |
| `workflow:transition-light` | `btn btn-light` |
| `workflow:transition-dark` | `btn btn-dark` |

Custom badge colours need not occur in this table. With workflow installed, `workflow:badge-colour` accepts one
nonempty colour segment without whitespace or colon, for example `workflow:badge-purple`. None of these keys
accepts a label-mode suffix. Workflow keys supplied by a theme or settings warn with W362 when workflow is absent.
Transition variants are limited to the eight base keys above; unsupported variants use `form:submit:label`.
See the [conditional theme recipe](theme.md#optional-workflow-classes) and
[badge rendering contract](workflow_view.md#themeable-state-badges).

### Alert dismissal classes

For dismissible alerts, `alert:dismissible` supplies classes on the alert frame and `alert:close` supplies
classes on its close button. Theme registrations and project settings follow the same per-key precedence as
the rest of the table. Setting either to `None` or `""` omits those classes: an omitted dismissal value adds no
separator to the level classes, and an omitted close value leaves `class=""` on the button. Nonempty strings
retain their supplied whitespace. Neither utility accepts a mode suffix, so `alert:close:icon` and
`alert:dismissible:both` receive W362. These settings preserve the alert role, native button type, translated
Close name and `data-cv-alert-dismiss` hook; they do not add a close control to nondismissible alerts.

The table holds what a theme restyles: classes. What the markup needs to work stays in the templates and is not
configurable here: the element, `href`, `type`, `disabled`, the `data-cv-*` attributes, `aria-*`, `cv-key`,
`dropdown-toggle`, native toggle attributes and the like. For compatible native data APIs, use
[theme data-attribute prefix registration](theme.md#data-attribute-prefix) separately from this class table;
genuinely different markup still needs template overrides. The one exception for an element is the exact key
`form:cancel-tag`: `"button"` (the default, also for `None`) or `"a"`, which renders an enabled cancel form button
with a destination as a native `<a href>` link. It selects the element of that one control only, has no mode keys,
and does not configure its `href`, its native `type` or `disabled`: a disabled cancel or one without a destination
stays the native button, and submit, delete and the filter actions are never links. A value other than these is
check error `crud_views.E365` (a non-str value is `crud_views.E361`). The presentational words the leaves used to hard-code are keys:
`<location>:active` for the button that points at the current page, `card:flex` for a stretched card action and
`<location>:hidden-label` for the screen-reader text of an icon-only button. A theme on another framework registers
its own words there (`is-active`, `is-sr-only`, `sr-only`) and overrides no leaf. `None` on a `hidden-label` key
makes that text visible; set the key to your framework's screen-reader-only utility instead.

`pagination:hidden-label` is the same utility for pagination rather than for an action button: it styles the
screen-reader text ("previous", "next") of the arrows in both the table and the card pagination, so one override
restyles both components. It defaults to `visually-hidden`, resolves per key like every other key (default, then
theme, then project), and `None` or `""` render the label without a class, so the text shows. It is not a button
location and has no mode keys. Pagination itself is described in [ListView](list_view.md#pagination).

Three keys style the stock card itself rather than a button: `card:root` is the outer `<div>`, `card:body` the
`<div>` inside it, and `card:title` the `<h5>` heading. The actions inside the card keep `card:container`. Where the
actions sit (in the body or in a footer) is structure, not classes: see
[Custom Card Template](card-list-view.md#custom-card-template).

### Button row as a list

Three keys per container location (`context`, `list`, `card`) set the structure of the button container, for design
systems that build a button row as a list and leave the row out for a single button:

| Key | Default | Meaning |
|---|---|---|
| `<location>:container` | see above | class of the outer element (unchanged) |
| `<location>:container-list` | `None` | `None`: the buttons are direct children of the container. A str: they sit in a `<ul>` with that class inside the container; `""` renders `<ul>` without a `class` attribute |
| `<location>:container-item` | `""` | class of each `<li>`; read only when `container-list` is a str |
| `<location>:container-single` | `"container"` | `"container"`: a single item renders inside the container as usual. `"bare"`: a single item renders on its own, with no container and no list |

With `container-list` set, two buttons and a menu render as:

```html
<fieldset class="btn-row" aria-label="Actions" cv-context-container="true">
    <ul class="btn-row-list">
        <li class="btn-row-item"><a class="btn …" cv-key="update">…</a></li>
        <li class="btn-row-item"><a class="btn …" cv-key="delete">…</a></li>
        <li class="btn-row-item"><div class="btn-group">… the "More actions" menu …</div></li>
    </ul>
</fieldset>
```

An item is an inline button or the [action menu](action_menus.md) toggle, which gets its own `<li>` only when the
group has menu items. "Single" means one *rendered* item: inaccessible actions that are hidden don't count, and one
inline button plus a menu are two items and keep the container. A group whose only item is the menu renders the
menu bare. A group with no items renders nothing: no container, no list (#265). A bare item carries no `cv-<location>-container` attribute.

The `<li>` comes from the container leaf, never from a button leaf, so a button rendered on its own with
`{% cv_context_button %}` never gets one. A `container-single` value other than `"container"` or `"bare"` is the
system check error `crud_views.E364`. These keys have no label-mode variants.

### Container element and label

Two more keys per container location set the container's element and its accessible name (#266):

| Key | Default | Meaning |
|---|---|---|
| `<location>:container-tag` | `"fieldset"` for `context` and `list`, `"div"` for `card` | element of the container; `None`, `""` or a non-str renders `div` |
| `<location>:container-label` | `"Actions"` for `context` and `list`, `None` for `card` | `aria-label` of the container; `None` or `""` renders none |

The label is passed through `gettext` when the container renders, so the default reads "Aktionen" on a German page,
and a label of your own is translated when your catalogue has it as a msgid: mark it with `gettext_noop("…")` so
`makemessages` finds it (a `gettext_lazy` value is not a str and fails check `crud_views.E361`). The label renders
whatever the tag: a theme that switches a location to `div` sets its label to `None` too, since `aria-label` on a
plain `div` has no role to name.

```python
CRUD_VIEWS_BUTTON_CLASSES = {"list:container-tag": "div", "list:container-label": None}
```

The five `alert:*` keys colour the one alert frame, `tags/alert.html`, which renders every alert in the package:
the slot is the alert's level (`error`, `warning`, `success`, `info`, `debug`). See [Flash messages](messages.md).

The five button `*:icon-host` keys are format strings: the class a [host-placed icon](icons.md#host-placement) adds to
its button, with `{name_class}` standing for the icon library's name class. `"card:icon-host": "icon {name_class}"`
adds a base class on card buttons only; `None` or `""` switches host icons off at that location (no class and
nothing inline). The filter toggle is the exception in its icon-bearing modes (`"icon"` and `"both"`): with
`context:icon-host` off it falls back to its two icon spans, which show the standalone icons. In `"label"` mode it
renders no icons at all, whatever the host keys say, `None` and `""` included. The keys have no effect for an icon
library without `placement: "host"`.

### Heading styling

`cv_heading` resolves visual sizing through `heading:size-1` through `heading:size-6`. Without an explicit
`size=N`, it uses the template's `level` size only when the semantic heading level changes. Explicit `size=N`
applies even when the semantic level stays the same. `None` or `""` removes only that size contribution;
caller classes such as `modal-title` and `mb-0` remain. `class=` and `icon_class=` are independent template
expressions; the resulting classes are escaped separately and joined in size, caller, icon order.

`{% cv_heading_icon value location="modal" as title_icon %}` projects a host icon into
`title_icon.host_class` or renders one element into `title_icon.inline_html`. Place the host classes on the
title-bearing heading (or interactive title button) and render the inline HTML before the visible title.
Suppressing a host slot never falls back to an inline icon and never removes the title text.

The shared slots are `heading:icon-host` and `heading:icon-inline`. Optional location keys are
`heading-page:icon-host`, `heading-modal:icon-host`, `heading-group:icon-host` and their `:icon-inline`
counterparts. Only page/modal inline overrides ship as defaults; the other four are addressable keys without
default entries and are excluded from the count above. Group inline icons use the shared `me-2` spacing;
the shared slot replaces group-specific hardcoded icon styling when group templates adopt this projection.

Heading icon lookup checks project location, project shared, theme location, theme shared, builtin location,
then builtin shared. Presence wins, including `None` or `""`. Thus a project shared override beats a theme
location override. This heading-specific fallback leaves existing button mode lookup unchanged.

## `CRUD_VIEWS_BUTTON_CLASSES`

A dict of `location:slot` key to a string of CSS classes. It is merged per key over the package defaults (and over theme
registrations), so list only what you change:

```python
CRUD_VIEWS_BUTTON_CLASSES = {
    "form:filter-reset": "btn btn-outline-secondary",  # override a default
    "card:primary": "btn btn-outline-success btn-sm",
    "list:danger": "btn btn-outline-danger btn-xs",
    "form:cancel": None,  # no classes at all
}
```

`None` (or `""`) switches the classes of that key off. Any other non-string value renders nothing and is reported by
`crud_views.E361`. A key that is neither in the table above nor a valid mode key from
[the class-table grammar](#the-class-table) (`location:variant:mode` or `form:kind:mode`) is reported by
`crud_views.W362` (a typo, or an unknown label mode).

A mode key set to `None` switches that mode off; it does not fall back to the base key.

Layers merge per key before the mode fallback runs, so key specificity beats layer order. Given a
theme that registers `card:tertiary:icon`, a project setting `"card:tertiary": "btn btn-sm btn-outline-success"` recolours the
labelled tertiary card buttons and **not** the icon-only one — override `card:tertiary:icon` as well.

Project entries win per key. `CRUD_VIEWS_FILTER_RESET_BUTTON_CSS_CLASS` was replaced by
`CRUD_VIEWS_BUTTON_CLASSES["form:filter-reset"]`; while the old setting is defined the system check
`crud_views.E360` fails.

`get_button_classes()` returns the resolved, cached dict; do not mutate it. `get_button_class(location, slot, mode=None)`
returns one resolved string (`""` for `None`, an unknown key or a non-string value), reading `location:slot:mode` when
`mode` is given and that key is present.

## Registering classes from a theme

A theme app registers its default classes from `AppConfig.ready()`, so projects need no configuration:

```python
# myapp_theme/apps.py
from django.apps import AppConfig


class MyAppThemeConfig(AppConfig):
    name = "myapp_theme"

    def ready(self):
        from crud_views.lib.button_classes import register_button_classes

        register_button_classes(
            {
                "card:primary": "button is-primary is-outlined is-small",
                "card:secondary": "button is-dark is-outlined is-small",
                "form:submit": "button is-primary",
            }
        )
```

`register_button_classes(classes)` takes a dict of key to classes and resets the resolved cache.

### Legend classes

`conditional:legend` styles a [`ToggleGroup(legend=...)`](conditional.md#togglegroup-layout) legend;
`formset:legend` styles [formset title legends](formsets.md#compact-layout), including full nested formsets
in classic and compact layouts. Both default to `""`, preserving the default appearance. A group without a
legend stays a div. Row-only formset fragments omit their own outer legend; full children inside them keep theirs.

A theme can give both legends the same classes in `AppConfig.ready()`:

```python
from django.apps import AppConfig


class MyLegendThemeConfig(AppConfig):
    name = "my_legend_theme"

    def ready(self):
        from crud_views.lib.button_classes import register_button_classes

        register_button_classes(
            {
                "conditional:legend": "theme-section-legend",
                "formset:legend": "theme-section-legend",
            }
        )
```

The keys are independent, and project settings win over theme registration per key:

```python
CRUD_VIEWS_BUTTON_CLASSES = {
    "conditional:legend": "project-section-legend",
    "formset:legend": "",  # suppress the theme's formset legend classes
}
```

Overriding only one leaves the other's resolved classes unchanged. An explicit empty value suppresses
that key's theme classes while keeping the legend and its text.

### Precedence

```
button classes = core defaults + installed-app defaults + theme registrations + CRUD_VIEWS_BUTTON_CLASSES
```

Later wins per key, so project settings always win over a theme, and a theme wins over the package. If two theme apps
register the same key, the one whose `ready()` runs later wins, which is the one later in `INSTALLED_APPS`.
App defaults are static `AppConfig.crud_views_button_class_defaults` declarations, not theme registrations:
collisions with core or another app's defaults are rejected. Themes override through `register_button_classes()`.
A present `None` or empty string stops fallback and disables classes, including for workflow badges.

## Rendering

`{% cv_button_class location slot [mode] %}` renders the resolved classes of one key (autoescaped). It is available in
`{% load crud_views %}` and in `{% load crud_views_object_detail %}`:

```html+django
{% load crud_views %}
<button type="button" class="{% cv_button_class 'card' 'primary' %}">...</button>
<a href="{{ url }}" class="{% cv_button_class cv_location cv_variant %}">...</a>
<a href="{{ url }}" class="{% cv_button_class cv_location cv_variant cv_label_mode %}">...</a>
```

The bundled action leaf passes `cv_label_mode` as the third argument, and so does the filter toggle
(`crud_views/tags/context_action_filter.html`): it follows the resolved mode of its key, so
`context:<variant>:<mode>` reaches it like any other context button. A malformed resolved `cv_label_mode` raises
`ValueError` in strict mode (`CRUD_VIEWS_STRICT`); otherwise it logs one warning per location and value and uses
the configured context floor, just like the stock action leaf. A hand-built context without a mode keeps the icon
form. See [The filter toggle](context_buttons.md#the-filter-toggle).

Use it in templates you write or override instead of a literal class, and the button follows the table. A literal
class in a `template_code` keeps working; it is simply not themed.

## Logic templates and leaves

The action buttons are rendered in two layers.

**Logic templates** are one-line templates that call a tag. **Do not copy them**; override a leaf instead. They stay
in the package so that a change to the logic reaches every theme:

| Template | Renders |
|---|---|
| `crud_views/tags/context_action.html` | one context toolbar button |
| `crud_views/tags/list_action.html` | one list row button |
| `crud_views/tags/card_action.html` | one card button (and its POST form) |
| `crud_views/tags/actions_menu_item.html` | one [action menu](action_menus.md) item |
| `crud_views/tags/context_actions.html` | the context toolbar container |
| `crud_views/columns/actions.html` | the list row container |
| `crud_views/tags/card.html` | the card |

**Leaves** are the presentation-only templates a theme overrides. They receive a flat contract (below), never raw
view data:

| Leaf | Renders |
|---|---|
| `crud_views/tags/button/action.html` | one action button (`<a>` or `<button>`) |
| `crud_views/tags/button/menu_item.html` | one dropdown item |
| `crud_views/tags/button/container.html` | the group of buttons plus the menu; receives `cv_buttons`, `cv_group` and `cv_location`, and reads its structure, element and label with `{% cv_container_layout cv_location cv_buttons cv_group %}` (see [Button row as a list](#button-row-as-a-list) and [Container element and label](#container-element-and-label)) |
| `crud_views/tags/button/menu_item_label.html` | icon and label of a menu item, included by `menu_item.html`; reads `cv_icon` and `cv_short_label` |
| `crud_views/tags/button/form.html` | one crispy form button in a layout; receives [the form leaf contract](#the-form-leaf-contract), not `LEAF_KEYS` |
| `crud_views/tags/button/bulk.html` | one native bulk review submit button; receives [the bulk leaf contract](#bulk-button-leaf) |

`crud_views/tags/actions_menu_item_label.html` is kept with its 0.30 body (raw keys `cv_icon_action`,
`cv_action_short_label`, `cv_action_label`, `cv_label`), minus the `d-inline-block` on its icon placeholder that
`.cv-icon-fw` already provides, only for 0.30 overrides of `tags/actions_menu_item.html` that include it. The stock
menu item does not use it, so an override of it no longer changes the stock menu; override
`tags/button/menu_item_label.html` instead.

### Bulk button leaf

Copy this complete template to `crud_views/tags/button/bulk.html` in your theme. It consumes exactly these nine
flat fields from the bulk source renderer; the data-building helper remains internal. Bulk is not a supported
location for the generic action-button tag or normalizer. Keep autoescaping enabled and preserve native submission
identity: `type="submit"`, `name="cv_bulk_stage"`, `value="review"`, plus the normalized `formaction`.

| Field | Meaning |
|---|---|
| `cv_id` | Normalized control ID. |
| `cv_variant` | Destination semantic variant: primary, secondary, tertiary or danger. A falsy value (`None`, `""`) arrives as secondary. A value outside the four is passed through unchanged and normally resolves to no class. `viewset.E209` reports every value outside the four, including an unset one. |
| `cv_label_mode` | Effective label, icon or both mode, after unavailable-icon fallback. |
| `cv_label` | Literal short caption text for visible and hidden labels; the full caption stays in the review header. |
| `cv_icon` | Normalized destination icon string (semantic name, library-prefixed name or raw classes), or `None` for blank/non-string input. The string can remain nonempty when unavailable. |
| `cv_icon_class` | Host-icon classes to add to the button, or an empty string. |
| `cv_icon_inline` | May be False for host icons; do not render an extra inline icon then. |
| `cv_title` | Optional literal short caption text for the icon-only tooltip; absent in other modes. |
| `cv_flat_attrs` | Already normalized/escaped attribute output containing formaction and the action marker data-cv-bulk-action. |

```django
{% load crud_views %}<button type="submit" name="cv_bulk_stage" value="review" id="{{ cv_id }}"
    class="{% cv_button_class 'bulk' cv_variant cv_label_mode %}{% if cv_icon_class %} {{ cv_icon_class }}{% endif %}"{% if cv_title %} title="{{ cv_title }}" data-cv-tooltip="form"{% endif %}{{ cv_flat_attrs }}>{% if cv_label_mode == "icon" %}{% if cv_icon and cv_icon_inline is not False %}{% cv_icon cv_icon %}{% endif %}<span class="{% cv_button_class 'form' 'hidden-label' %}">{{ cv_label }}</span>{% elif cv_label_mode == "both" %}{% if cv_icon and cv_icon_inline is not False %}{% cv_icon cv_icon %} {% endif %}<span>{{ cv_label }}</span>{% else %}<span>{{ cv_label }}</span>{% endif %}</button>
```

Honor the effective `cv_label_mode` and render icons through the `cv_icon` tag; do not infer availability from
`cv_icon` truthiness.

Keep the shared `form:hidden-label`, `form:icon-host` and `data-cv-tooltip="form"` conventions. The form tooltip
adapter handles these buttons too. Do not mark labels or titles safe, escape the already normalized attribute
output a second time, or replace the native POST controls with links. This dedicated leaf changes bulk styling;
the action/form leaves and real form controls retain their own contracts.

### The leaf contract

`crud_views.lib.view.button_data.cv_button_data(ctx, location, kind="action")` (`kind` is `"action"` or
`"menu-item"`) turns a resolved action into the flat dict the leaves
receive. Every decision (element, disabled, form post or modal, label mode, title) is taken there once. The
keys are `LEAF_KEYS`:

| Key | Meaning |
|---|---|
| `cv_location` | `"context"`, `"list"` or `"card"` (a form button gets [`FORM_LEAF_KEYS`](#the-form-leaf-contract) instead) |
| `cv_disabled` | the action is rendered disabled (see [Hide or disable inaccessible actions](inaccessible_actions.md)) |
| `cv_disabled_reason` | the text for `data-cv-disabled` when the button is disabled, else `""` |
| `cv_tag` | `"a"` for a link or modal trigger, `"button"` for a POST action or a disabled action |
| `cv_href` | the target URL; present only when `cv_tag` is `"a"` |
| `cv_submit_target` | the id of the form the button submits (`cv_form_<oid>`); present only for an enabled POST action |
| `cv_modal` | the button opens a modal; never true for a disabled button |
| `cv_modal_size` | the semantic modal size (`""`, `"sm"`, `"lg"`, `"xl"`) |
| `cv_active` | the target is the current view; the leaf adds the `<location>:active` classes; never true for a disabled button |
| `cv_key` | the action key, rendered as `cv-key` |
| `cv_label` | the label the leaf prints: on cards the explicit `label`, else the short caption, else the full caption, else the key; on `context` and `list` the full hidden caption in `icon` mode and the resolved short caption in `label` / `both` (visible text) |
| `cv_short_label` | the resolved short caption with full-caption fallback, used for icon titles and menu text; on cards it is the resolved card caption, including an explicit `label` |
| `cv_label_mode` | how the label shows: `"label"` (text only), `"icon"` (icon with a hidden label, classes `<location>:hidden-label`) or `"both"` (icon and text); always present. On `"context"` it is the view's resolved mode for the key, see [Context label-mode resolution](action_menus.md#context-label-mode-resolution); on `"list"` see [List label-mode resolution](action_menus.md#list-label-mode-resolution); on cards it is the resolved [card action label mode](card-list-view.md#label-mode), and an empty label forces `"icon"`. An `"icon"` mode with an empty icon (`None` or `""`) raises `ValueError` under [`CRUD_VIEWS_STRICT`](settings.md#basic-settings), otherwise it becomes `"label"` and a warning is logged (menu items always show their label and are not affected) |
| `cv_title` | the resolved short caption with full fallback (the resolved card caption on cards); present only in effective `"icon"` mode. Emit `title` and `data-cv-tooltip="<cv_location>"` only when nonempty. Menu leaves ignore this field and emit neither attribute |
| `cv_icon` | the icon value (see [Icons](icons.md)) |
| `cv_variant` | the resolved variant; falls back to `"secondary"` |
| `cv_flex` | the leaf adds the `card:flex` classes; true only on cards |
| `cv_icon_class` | the class a [host-placed icon](icons.md#host-placement) adds to the button (the `<location>:icon-host` slot, `menu:icon-host` for a menu item), else `""`; `""` for an action button in `"label"` mode |
| `cv_icon_inline` | render `{% cv_icon cv_icon %}` inside the button; `False` for a host-placed icon. The leaves test `is not False`, so a dict without the key renders the icon as before |

A renderer registered through the icon library config must emit `aria-hidden="true"` on the icon, as `render_icon()` does.
The `"both"` branch of the bundled leaf relies on it: the visible `<span>` must be the button's only accessible name.
Use `cv_label_mode` in the context passed to `cv_button_data()`. A stray `cv_no_label` key is ignored and remains
absent from the projected leaf data; it does not change the effective mode.

`cv_key` is the key of the view a button targets, not the button's own key: `ContextButton(key="home",
key_target="list")` renders `cv-key="list"`. The filter toggle is the exception — it toggles the filter of the page the
user is already on and has no target view, so it renders its own key, `cv-key="filter"` (a `FilterContextButton`
subclass with another `key` renders that key).

### `cv_button` and `cv_render_button`

`{% cv_button "context" %}` renders the action data in the template context as one button through the leaf
`tags/button/action.html`. `{% cv_button cv_location kind="menu-item" %}` renders a dropdown item through
`tags/button/menu_item.html`. A hidden (inaccessible) action renders nothing. The logic templates are exactly these
calls. `{% cv_button "form" %}` raises `ValueError`: form buttons render only through the crispy adapters, see
[Forms](#forms).

`{% cv_render_button ctx location %}` renders already resolved action data the way the logic templates do (a context
button with its own `template` or `template_code` keeps rendering that); it renders nothing for empty data. The
container leaf uses it in its loop.

## Forms

The crispy form buttons take their classes from the table. `crud_views.lib.crispy` provides `Submit`, `Button` and
`Reset`, drop-in subclasses of the crispy layout objects:

| Class | Default `slot` | Native `type` |
|---|---|---|
| `Submit` | `form:submit` | `submit` |
| `Button` | `form:cancel` | `button` |
| `Reset` | `form:filter-reset` | `reset` |

The `slot` keyword picks another key, `Submit(name="delete", value="Delete", slot="form:delete")`; a `css_class` you
pass is appended to the table classes. The slot also names the button's **form kind**, one of the five
`FORM_KINDS`: `submit`, `cancel`, `delete`, `filter-submit` and `filter-reset`. The kind, not the submitted name,
decides classes, icon and label mode: the cancel button and the filter reset both submit `name="reset"`.

How a button renders depends on where it is placed:

- **In a layout** (`Layout(...)`, typically inside `FormActions`) it renders one `<button>` through the form-button
  leaf `crud_views/tags/button/form.html`, with its resolved [label mode](action_menus.md#form-label-mode-resolution),
  its icon and the `form:<kind>:<mode>` classes. A cancel can opt into one native `<a href>` link instead, see
  [Cancel links](#cancel-links); by default every form button is a `<button>`. This is the path of every package form: `CrispyFormMixin`,
  `CrispyDeleteForm`, the workflow form and the [list filter](list_view.md#filtering-with-django-filter). A layout
  button needs a slot `form:<kind>` with one of the five kinds; any other slot (`formset:control`, `form:unknown`)
  raises `ValueError` when it renders.
- **Added with `helper.add_input()`** it stays a crispy input, rendered by the template pack's `inputs.html` with
  its old markup and only the `form:<kind>` classes. No label mode, no icon, no warning; the slot is not checked. To
  give such a control the leaf, move it into a layout `FormActions`, see
  [Migrating to 1.0.0](../migrating-1.0.md#form-buttons).

`CrispyFormMixin` builds its buttons through hooks you can override: `get_submit_button_kwargs()` /
`get_submit_button()` and `get_cancel_button_kwargs()` / `get_cancel_button()`. `CrispyDeleteForm` adds
`get_delete_button_kwargs()` / `get_delete_button()` (slot `form:delete`); see [Delete view](delete_view.md).
`get_form_actions()` returns the whole `FormActions` group. The filter helper has the same hook, see
[Custom filter helpers](list_view.md#custom-filter-helpers).

For view-owned forms, `get_cancel_button()` returns `Button | None`: when neither the allowed
origin nor configured fallback is accessible, Cancel is omitted. `get_cancel_button_kwargs()`
still returns a dict and customizes accessible controls. Custom groups/helpers must remove `None`
before layout construction while keeping their submit control and page-owned form. See the executable
[custom form action group recipe](update_view.md#custom-form-action-groups) and
[guarded template recipe](update_view.md#custom-cancel-templates). Standard forms use
`cv_cancel_keys="auto"`; explicit `None` or `[]` selects static cancellation. All stock control
styles resolve `cv_get_cancel_url(obj=None, user=None, request=None)` and share its URL-or-None result.
This omission contract does not change standalone URL-less `Button` rendering described below.

Library ordinary and delete groups consume `form:actions`; default filter groups consume
`form:filter-actions`. Both default to empty strings and add classes alongside the pack's own classes.
Theme registrations and project settings apply on every render, including prepared filter helpers.
Neither key accepts a label-mode suffix. Hidden filter inputs remain in the pack's separate trailing wrapper.

A replacement `get_form_actions()` retains ownership, including `None` and empty groups. To keep the library's
class lookup while customizing its group, call `super()`; no private adapter import is needed:

```python
class ActionClassesMixin:
    def get_form_actions(self):
        group = super().get_form_actions()
        group.css_class = "my-actions"
        return group
```

Place this mixin before your `CrispyForm`/`CrispyModelForm` or `ListViewFilterFormHelper` subclass in the bases.
The returned group keeps its buttons and native submit/reset/cancel behavior. Current Bootstrap and the exact
supported Bootstrap 2023.10 template support these classes. Custom packs retain their own templates and must
consume `formactions.css_class` to opt in; core never replaces arbitrary class-dropping templates.

The removed tags `cv_submit_button`, `cv_cancel_button` and `cv_delete_button` and their templates are replaced by
these classes.

### Cancel links

By default the cancel button navigates with JavaScript: it is a `<button type="button">` whose `data-cv-cancel-url`
`viewset.js` follows on a click. A theme, a project or a single form can render it as a native `<a href>` link
instead. A link navigates without JavaScript, and the browser's own gestures (middle click, the context menu) open it
in another tab while the form stays open. Nothing changes until you opt in.

The option takes `"button"` (the default), `"a"` or `None`, which inherits. The first value that is set wins:

1. the `tag=` keyword of the `Button`, for example `Button("reset", "Back", tag="a")`; `None`, the default, inherits;
2. the class-table key `form:cancel-tag`, from a theme registration or `CRUD_VIEWS_BUTTON_CLASSES` (settings win, see
   [Precedence](#precedence)); when the key is absent or `None`, the cancel stays a `"button"`.

A theme registers the key from `AppConfig.ready()`:

```python
# myapp_theme/apps.py
def ready(self):
    from crud_views.lib.button_classes import register_button_classes

    register_button_classes({"form:cancel-tag": "a"})
```

A project sets it for every form:

```python
# settings.py
CRUD_VIEWS_BUTTON_CLASSES = {"form:cancel-tag": "a"}
```

A form picks its own element through `get_cancel_button_kwargs()`, and its explicit `tag=` wins over the table
either way. Subclass these forms like `CrispyModelForm`, with your own `Meta`:

```python
# forms.py
from crud_views.lib.crispy import CrispyModelForm


class CancelLinkForm(CrispyModelForm):
    """The cancel is a link on this form, whatever the theme selects."""

    def get_cancel_button_kwargs(self) -> dict:
        return {**super().get_cancel_button_kwargs(), "tag": "a"}


class CancelButtonForm(CrispyModelForm):
    """The cancel stays the native button on this form, even when the theme or the project selects links."""

    def get_cancel_button_kwargs(self) -> dict:
        return {**super().get_cancel_button_kwargs(), "tag": "button"}
```

In a layout of your own, pass `tag=` to the `Button`:

```python
# a layout of your own
from crispy_forms.bootstrap import FormActions

from crud_views.lib.crispy import Button, Submit

actions = FormActions(
    Submit("submit", "Save"),
    Button("reset", "Back", tag="a", data_cv_cancel_url="/authors/"),
)

# a plain click opens a new tab: set target and rel yourself
new_tab = Button("reset", "Back", tag="a", data_cv_cancel_url="/authors/", target="_blank", rel="noopener")
```

**Which control can be a link.** Only a cancel can: form kind `cancel` (the slot `form:cancel`, the default of
`Button`) with the native type `button`. A subclass of `Button` qualifies too. `tag="a"` on a `Submit`, a `Reset` or a
`Button` with another slot raises `ValueError` when it is built, while `tag="button"` is accepted on every control.
Submit, delete and the filter actions never become links, and they never read the key.

**Validation.** `tag=` accepts exactly `None`, `"button"` and `"a"`. Any other value (`""`, `"A"`, `" a"`, a
non-str) raises `ValueError` when the button is built, even for a button added with `helper.add_input()`. A
configured `form:cancel-tag` str other than `"button"` or `"a"` is the check error `crud_views.E365`; a non-str value
is `crud_views.E361`. If such a value is selected at render, it raises `ValueError` under `CRUD_VIEWS_STRICT` and
otherwise logs a warning and renders the button. The value is checked before the fallback below, so it is reported
even for a cancel without a destination or a disabled one. An explicit valid `tag=` never reads the key, but the check
still reports an invalid key.

**Fallback.** A selected `"a"` renders a link only for an enabled cancel with a destination. When the destination is
missing (`data_cv_cancel_url` absent, `None` or `""`), or the cancel carries a `disabled` attribute (any value except
`False` and `None`, in any letter case), the cancel renders exactly the native button it renders without the option,
because a link cannot be disabled. `cv_tag` in [the form leaf contract](#the-form-leaf-contract) is the resulting
element.

**The link.** It is `<a href id class>` with the classes, label-mode body, icon, `title` and tooltip of the button.
Its only `href` is the cancel destination, escaped once. It drops what has no meaning on a link: `type`, `name`,
`value`, `data-cv-cancel-url` and an extra `href`, plus the button-only attributes `command`, `commandfor`,
`disabled`, `form`, `formaction`, `formenctype`, `formmethod`, `formnovalidate`, `formtarget`, `popovertarget` and
`popovertargetaction`, each in any letter case. The other extras stay: `target`, `rel`, `aria-*`, other `data-*`,
`autofocus`, and `title` outside `"icon"` mode. In the leaf contract `cv_tag` is `"a"`, while `cv_type`, `cv_name`,
`cv_value` and `cv_cancel_url` keep their values, so a custom template can still read them. Like the cancel button,
the link submits nothing.

**Navigation.** The link navigates without JavaScript. `viewset.js` only follows elements that carry
`data-cv-cancel-url`, and a link carries none, so the script never intercepts it. Opening the link in another tab
needs no option. If a plain click should open a new tab, set `target="_blank"` and `rel="noopener"` yourself, as in
the example above. The link keeps `target` and `rel` exactly as given, and never adds or rewrites `rel`.

**Trusted destinations.** The `href` is the destination the cancel hooks return: the view's
`get_cancel_button_context()` (a URL of the ViewSet by default) or the `data_cv_cancel_url` you pass. Escaping keeps
the value inside its attribute. It is HTML escaping, not URL validation, so a `javascript:` URL renders as given.
Build destinations with `reverse()` from your own URL patterns, never from unchecked request input.

**Helper inputs.** A button added with `helper.add_input()` stays the template pack's input: its `tag=` is checked as
above, but it never reads `form:cancel-tag` and never renders a link. An input without `tag=` or with
`tag="button"` stays quiet. To get a link, move the cancel into a layout `FormActions`; inputs are not migrated
automatically. A custom button template chooses its own markup, see
[Cancel links in custom form-button templates](theme.md#cancel-links-in-custom-form-button-templates).

### Literal text

The value, the label, the name, the id and every extra attribute of a form button are literal text. They are escaped
once, by Django's autoescaping in the leaf (attributes once into `cv_flat_attrs`), and never rendered as template
code: `Submit("submit", "{{ request.user }}")` shows `{{ request.user }}`. A lazy translation is resolved under the
active language. A label of `None` renders as `""`; other values are converted (`0` becomes `"0"`).

The visible label is the value, so a button submits the text it shows. A name of several words is slugified on
output exactly as crispy did (`"Search the Site"` is emitted as `name="search-the-site"`); a one-word name stays as
written. The generated id is crispy's `<type>-id-<slugified name>`.

Each reserved attribute is resolved once and rendered once:

- `type` comes from the class, `name` and `value` from the positional arguments; extra `type`, `name` and `value`
  keywords are dropped.
- `id`: `css_id` wins over an extra `id`, an extra `id` over the generated id.
- `class`: the table classes of `form:<kind>[:<mode>]`, then `css_class`, then an extra `class`, then the host icon
  class; nothing is deduplicated.
- Underscores in keyword names become hyphens (`data_x` is `data-x`); when both spellings are given the hyphenated one
  wins. `True` renders a bare attribute, `False` and `None` omit it.
- `data_cv_cancel_url` (or `data-cv-cancel-url`) of a `cancel` button becomes `cv_cancel_url` and renders once as
  `data-cv-cancel-url` (as the `href` of a [cancel link](#cancel-links)); on any other kind it stays an ordinary
  attribute.
- `tag` is never an attribute: it selects the element of a cancel, see [Cancel links](#cancel-links).
- In `"icon"` mode the generated `title` and `data-cv-tooltip="form"` win over an extra `title` or `data-cv-tooltip`;
  in `"label"` and `"both"` mode those stay ordinary attributes.

Attribute names are code you write; attribute values may be untrusted text.

### The form leaf contract

The leaf receives the flat dict `FORM_LEAF_KEYS` (`crud_views.lib.view.button_data`), a separate set from the
action `LEAF_KEYS`. None of the action-only keys (`cv_href`, `cv_submit_target`, `cv_modal`, `cv_disabled`,
`cv_variant`, ...) appear in it, and neither does crispy's `input` object. `cv_tag` is shared by name only: in a form
it is the effective element of the form button, never an action's link or POST decision:

| Key | Meaning |
|---|---|
| `cv_location` | always `"form"` |
| `cv_key` | the form kind (`submit`, `cancel`, `delete`, `filter-submit`, `filter-reset`) |
| `cv_type` | the native button type: `"submit"`, `"button"` or `"reset"` |
| `cv_name` | the emitted `name` |
| `cv_value` | the submitted `value`, a plain `str` |
| `cv_label` | the button text, a plain `str`; the same text as `cv_value` |
| `cv_id` | the element id |
| `cv_label_mode` | `"label"`, `"icon"` or `"both"`, see [Form label-mode resolution](action_menus.md#form-label-mode-resolution) |
| `cv_icon` | the resolved icon value or `None`, see [Icons](icons.md#form-buttons) |
| `cv_icon_class` | the `form:icon-host` class of a [host-placed icon](icons.md#host-placement), else `""`; `""` in `"label"` mode |
| `cv_icon_inline` | render `{% cv_icon cv_icon %}` inside the button; `False` for a host-placed icon |
| `cv_css_class` | the `css_class` and extra `class` that follow the table classes, else `""` |
| `cv_flat_attrs` | the other attributes, already escaped and serialized (`SafeString`), output as is |
| `cv_title` | the generated `title` (the label); present only in `"icon"` mode |
| `cv_cancel_url` | the navigation URL of the cancel button (`None` without one); present only for kind `cancel` |
| `cv_tag` | the effective element, after every fallback: `"a"` only for an enabled cancel (kind `cancel`, native type `"button"`) whose selected tag is `"a"` (its `tag=` keyword, else [`form:cancel-tag`](#the-class-table)) and whose `cv_cancel_url` is not empty; `"button"` otherwise, including a disabled cancel and one without a destination. Present on every form button; `cv_type`, `cv_name`, `cv_value` and `cv_cancel_url` keep their values when it is `"a"` |

The bundled leaf renders `<button type name value id class>` with `{% cv_button_class "form" cv_key cv_label_mode %}`,
then `cv_css_class` and `cv_icon_class`, then `data-cv-cancel-url` when `cv_cancel_url` is present, `title` with
`data-cv-tooltip="form"` in `"icon"` mode, and `cv_flat_attrs`. When `cv_tag` is `"a"` it renders a native
`<a href id class>` instead, with `cv_cancel_url` as its `href` and the same classes, `title`, tooltip and body, but
without `type`, `name`, `value` and `data-cv-cancel-url`. Its body follows the action leaf:

| Mode | Body |
|---|---|
| `"label"` (package floor) | the label only; no icon, no host class |
| `"both"` | the inline icon, then the visible label; no generated `title` or tooltip |
| `"icon"` | the inline icon and the label in a `<span class="{% cv_button_class 'form' 'hidden-label' %}">`, plus `title` and `data-cv-tooltip="form"` |

An icon-only button needs an icon. When the icon of an `"icon"` mode button is `None`, `""` or not available, it
raises `ValueError` under [`CRUD_VIEWS_STRICT`](settings.md#basic-settings); otherwise it logs a warning and renders as
`"label"` with its literal text, without `title`, tooltip or host class. See [Icons](icons.md#form-buttons).

A custom button template receives the same dict, see [Custom form-button templates](theme.md#custom-form-button-templates).

## Formsets

The row controls of [formsets](formsets.md) use `formset:control`, `formset:control-danger` and `formset:container`.
`formsets/control.html` writes the two delete-toggle classes into data attributes of the delete button:

- `data-cv-class` - the classes of the normal state (`formset:control`),
- `data-cv-class-danger` - the classes of the row marked for deletion (`formset:control-danger`).

`formset.js` reads them in `set_delete` and swaps the classes; it contains no class literals. A project override of
`formsets/control.html` that omits the attributes no longer recolours the delete toggle.

## A theme recipe

Register the classes; override a leaf only where the markup itself differs. Classes that differ by label mode need
no override at all — register `card:tertiary:icon` and the like instead. Which toolbar and row buttons show text is not
a theme decision either: the project names them in a [label mode map](action_menus.md#label-mode). This example
restyles the buttons for a framework that wants `button is-*` classes, with a square variant for the icon-only
toolbar buttons and the label shown on the primary action:

```python
# settings.py
CRUD_VIEWS_CONTEXT_ACTIONS_LABEL_MODE = {"create": "both"}
```

```python
# myapp_theme/apps.py
def ready(self):
    from crud_views.lib.button_classes import register_button_classes

    register_button_classes(
        {
            "context:primary": "button is-primary",
            "context:primary:icon": "button is-primary is-square",
            "context:secondary": "button is-link is-light is-square",
            "context:tertiary": "button is-text is-square",
            "context:danger": "button is-danger is-square",
            "context:active": "is-active",
            "context:hidden-label": "is-sr-only",
        }
    )
```

Nothing is overridden: the active state and the hidden label come from the two extra keys. Showing a label is not a
reason to override either: a card shows icon and text by default, because the package card floor in
`CRUD_VIEWS_LABEL_MODE_DEFAULTS` is `"both"` (the raw `CardListView.cv_card_actions_label_mode` is `None` unless a view
sets it; `cv_get_card_actions_label_mode()` returns the resolved mode, see
[Card label-mode resolution](action_menus.md#card-label-mode-resolution)), and a toolbar or row button shows a label
with its key in the label mode map.

When you do override the leaf, for markup that differs, remember it is shared by the context toolbar, list rows and
cards: branch on `cv_label_mode` (`"icon"`, `"both"` and `"label"`; the bundled leaf treats `"label"` as the fallback
branch and shows the icon in `"both"` only when `cv_icon` is set), and keep `cv_active` and `cv_flex` through their
table keys and `cv_title`, as the bundled `crud_views/tags/button/action.html` does. `cv_title` is the resolved short
caption in effective `"icon"` mode, with full-caption fallback; emit its attributes only when nonempty. Keep the
full hidden `cv_label` independent of this short tooltip; the visible label is the accessible name otherwise. Keep the
`data-cv-*` attributes and `cv-key`: the bundled scripts use them; `data-cv-tooltip="{{ cv_location }}"` next to
`title` is what gives the button a tooltip through `cv.adapters.tooltip`, see [JavaScript](javascript.md#tooltips). Keep the `cv_disabled` handling when you
override the leaf, otherwise an action disabled by `CRUD_VIEWS_INACCESSIBLE_ACTIONS = "disable"` looks enabled.

### Copied action leaf

Copy this complete leaf to your theme's `tags/button/action.html` override. It consumes the flat
[leaf contract](#the-leaf-contract) after permission/state and effective-mode resolution. It preserves full hidden
captions, short nonempty icon titles, active/disabled state, host icons and link/POST/modal hooks. Effective visible
modes, including a missing-icon fallback to visible text, have no generated title or tooltip marker.

<!-- tooltip-recipe: action-leaf -->
```django
{% load crud_views %}<{{ cv_tag }}{% if cv_tag == "a" %} href="{{ cv_href }}"{% else %} type="button"{% endif %}
    class="{% cv_button_class cv_location cv_variant cv_label_mode %}{% if cv_active %} {% cv_button_class cv_location 'active' %}{% endif %}{% if cv_flex %} {% cv_button_class 'card' 'flex' %}{% endif %}{% if cv_icon_class %} {{ cv_icon_class }}{% endif %}"
    {% if cv_disabled %}disabled data-cv-disabled="{{ cv_disabled_reason }}"{% endif %}
    {% if cv_submit_target %}data-cv-action="submit-form" data-cv-target="{{ cv_submit_target }}"{% endif %}
    {% if cv_modal %}data-cv-modal="true" data-cv-modal-size="{{ cv_modal_size }}"{% endif %}
    {% if cv_active %}aria-current="page"{% endif %}
    {% if cv_title %}title="{{ cv_title }}" data-cv-tooltip="{{ cv_location }}"{% endif %}
    data-tooltip-recipe="action-leaf" cv-key="{{ cv_key }}">{% if cv_label_mode == "icon" %}{% if cv_icon_inline is not False %}{% cv_icon cv_icon %}{% endif %}<span class="{% cv_button_class cv_location 'hidden-label' %}">{{ cv_label }}</span>{% elif cv_label_mode == "both" %}{% if cv_icon and cv_icon_inline is not False %}{% cv_icon cv_icon %} {% endif %}<span>{{ cv_label }}</span>{% else %}<span>{{ cv_label }}</span>{% endif %}</{{ cv_tag }}>
```

### Copied menu leaf

Copy this complete leaf to your theme's `tags/button/menu_item.html` override. Every menu location shows the resolved
short caption, regardless of inline label mode; remove any native-title branch from an older copy. The shared label
fragment uses `cv_short_label` and the resolved icon. The overflow toggle and its interactions remain unchanged.

<!-- tooltip-recipe: menu-leaf -->
```django
{% load crud_views %}<{{ cv_tag }}{% if cv_tag == "a" %} href="{{ cv_href }}"{% else %} type="button"{% endif %}
    class="{% cv_button_class 'menu' 'item' %}{% if cv_active %} {% cv_button_class 'menu' 'active' %}{% endif %}{% if cv_icon_class %} {{ cv_icon_class }}{% endif %}"
    {% if cv_disabled %}disabled data-cv-disabled="{{ cv_disabled_reason }}"{% endif %}
    {% if cv_submit_target %}data-cv-action="submit-form" data-cv-target="{{ cv_submit_target }}"{% endif %}
    {% if cv_modal %}data-cv-modal="true" data-cv-modal-size="{{ cv_modal_size }}"{% endif %}
    {% if cv_active %}aria-current="page"{% endif %}
    data-tooltip-recipe="menu-leaf" cv-key="{{ cv_key }}">{% include "crud_views/tags/button/menu_item_label.html" %}</{{ cv_tag }}>
```

The `data-tooltip-recipe` attributes identify these example copies for tests; they are optional theme metadata,
not package APIs. Both complete leaves render their own root elements and rely on Django autoescaping for caption
text and quoted attributes. Do not mark untrusted labels safe or interpolate them into template source.

### Raw ContextButton template

A `ContextButton(template=...)` or `template_code` receives raw action data, including `cv_label_mode`, rather than
the flat leaf fields. Use this as the complete custom template to reach the existing permission/state resolver and
normalizer. Do not directly include a flat leaf or expect `cv_title`, `cv_tag` or `cv_href` to exist yet.

<!-- tooltip-recipe: raw-context -->
```django
{% load crud_views %}<div data-app-action="custom">{% cv_button "context" %}</div>
```

The application owns the wrapper's attributes. The tag emits no control for hidden actions, preserves disabled
controls without POST/modal hooks, and uses the custom `label_template` / `label_template_code` caption when set.
Custom templates still own any attributes they emit themselves; core does not strip application-owned tooltips.
Full-caption APIs and unrelated template helpers remain available. Form buttons keep their separate
[resolved-caption and extra-attribute contract](#the-form-leaf-contract).

## System checks

| ID | Level | Meaning |
|---|---|---|
| `crud_views.E360` | error | a removed setting is still defined (`CRUD_VIEWS_FILTER_RESET_BUTTON_CSS_CLASS`); the hint names the replacement |
| `crud_views.E361` | error | a `CRUD_VIEWS_BUTTON_CLASSES` value or registered theme value is neither a str nor `None` |
| `crud_views.E363` | error | an `*:icon-host` value is not a valid format string with `{name_class}` as its only placeholder |
| `crud_views.E364` | error | a `*:container-single` value is neither `"container"` nor `"bare"` (`None` and `""` mean `"container"`) |
| `crud_views.E365` | error | a `form:cancel-tag` str value is neither `"button"` nor `"a"` (`""`, whitespace and other letter cases included); the hint names `'button'`, `'a'` and `None`. A non-str value is `crud_views.E361` only. Reported even when every cancel overrides it with an explicit `tag=` |
| `crud_views.W362` | warning | a `CRUD_VIEWS_BUTTON_CLASSES` or theme key is not in effective core/installed-app defaults, a supported `heading-page`/`heading-modal`/`heading-group` icon slot, a valid `location:variant:mode` at `context`/`list`/`card`/`bulk`, or `form:kind:mode`. With workflow installed, `workflow:badge-colour` also accepts one nonempty colour segment without whitespace or colon; custom colours need not occur in the default table. Workflow keys warn when workflow is absent. Unknown action modes retain their specific mode warning. |
| `viewset.E209` | error | a `cv_action_variant`, `ContextButton.variant` or `CardAction.variant` is not one of the four variants |
| `crud_views.E106` | error | a `CRUD_VIEWS_CONTEXT_ACTIONS_LABEL_MODE` or `CRUD_VIEWS_LIST_ACTIONS_LABEL_MODE` setting is not a dict of action key → `"label"` / `"icon"` / `"both"`; `CRUD_VIEWS_FORM_ACTIONS_LABEL_MODE` is not a dict of form kind → mode (an unknown form kind is an error here, not a W291) |
| `crud_views.E108` | error | `CRUD_VIEWS_LABEL_MODE_DEFAULTS` is not a dict, names a key that is not a button location (`"context"`, `"list"`, `"card"`, `"form"`, `"bulk"`), or maps one to a mode that is not exactly `"label"`, `"icon"` or `"both"` |
| `viewset.E210` | error | a `CardAction.label_mode`, `cv_card_actions_label_mode`, `ContextButton.label_mode` or `cv_context_action_label_mode` is set to a value other than `"label"`, `"icon"`, `"both"`; these are optional, and `None` is accepted as unset (for `cv_card_actions_label_mode` too). For forms: one error per form kind of a view's own `cv_form_actions_label_mode` (a dict with string keys) whose mode is invalid, in map order |
| `viewset.E211` | error | a `cv_context_actions_label_mode` or `cv_list_actions_label_mode` is not `None` or a dict of action key → label mode (`cv_card_actions_label_mode` is the string or None default of card views, `cv_context_action_label_mode` the string or None target-view default; both are scalars, checked by E210). For forms: a view's own `cv_form_actions_label_mode` that is not `None` or a dict, or has a key that is not a string; reported once, its modes are then not checked |
| `viewset.W291` | warning | a view's own `cv_*_actions_label_mode` names a key that is not among that location's actions; for `cv_form_actions_label_mode`, a key with a valid mode that is not one of the five form kinds (a ViewSet form map raises at construction and the setting fails E106 instead) |
| `viewset.W292` | warning | a context toolbar key resolves to `"icon"` while its target view has no `cv_icon_action` (keys folded into the menu, buttons with their own template or `get_context()` and unregistered targets are not checked; the render-time rule covers them). For forms: a form kind that resolves to `"icon"` while its icon is not available, on the package forms and filter helper the view selects without a request (see [Form checks](action_menus.md#form-checks)) |
