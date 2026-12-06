# Custom themes (bring your own theme)

crud_views ships one theme, **bootstrap5** (the `crud_views` app). The look and feel is
defined entirely by templates under the `crud_views/` template namespace, and you can replace
any of them by shipping a **theme app** of your own. There is no theme *setting* — theming is
template override by name, resolved through Django's app template loader.

!!! note "Two different mechanisms"
    This page is about replacing crud_views' **own** templates (buttons, list/detail/form
    partials) to restyle the framework. To choose which **base template** your CRUD pages
    extend (your site chrome), use `cv_extends` instead — see
    [Base template](templates.md).

!!! example "Try it live"
    The [Theme example](https://django-crud-views-demo.onrender.com/theming/) in the live demo points from here and, once it is live, to the
    Tabler theme demo — log in as `alice` / `alice`. See [Live demo](../getting_started/demo.md) for data resets and wake-up time.

See [what a theme may rely on](../development/stability.md#theme-and-extension-api) for compatibility tiers
and the canonical inventories. Registration does not promote experimental or private implementation details.

## Public theme API

These startup registrations are stable at the supported behavior and limits described below.

**Browser integration (stable)** — `crud_views.lib`:
`register_js_namespace`, `register_tooltip_placements`, `register_data_prefix`

**Label-mode floors (stable)** — `crud_views.lib.view.label_mode`:
`register_label_mode_defaults`

## How resolution works

Every crud_views template lives under a `crud_views/` directory, e.g.
`crud_views/view_list_table.html`, `crud_views/tags/button/action.html`. Django's
`app_directories` template loader searches each app in `INSTALLED_APPS` **in order** and
returns the first template matching a given name.

This assumes Django's default template configuration (`APP_DIRS: True`, or an explicit
`django.template.loaders.app_directories.Loader`); a project with a custom `loaders` list
resolves templates however that list dictates.

So to override a template, an app earlier in `INSTALLED_APPS` ships a template with the
**same name** under its own `templates/crud_views/` directory. That copy wins; crud_views'
own copy is the fallback for every template the theme app does not override.

## What a theme app must provide

A theme app is an ordinary Django app:

1. An `AppConfig` (so it can appear in `INSTALLED_APPS`).
2. A `templates/crud_views/` directory containing the same-named templates you want to
   override. You only need to ship the templates you actually change — anything you omit
   falls through to bootstrap5.
3. Optionally, static assets under `static/` (register JS/CSS via the asset registry — see
   [Assets](assets.md) — if your theme needs its own).

## CSS tokens

The six token names and their token → Bootstrap property → literal fallback behavior are **stable**.
Literal fallback values are **presentation**: they may change in a minor release with a changelog note.
This distinction preserves theme-root ownership and the fallback order; it does not permit removing a token
or bypassing its Bootstrap fallback in a minor release. See [API stability](../development/stability.md#theme-and-extension-api).

Manage pages and formsets consume these six tokens without declaring them upstream,
including on `:root`. Each use retains its Bootstrap property and literal fallback:

| Token | Required fallback chain |
|---|---|
| `--cv-secondary-color` | `var(--cv-secondary-color, var(--bs-secondary-color, #6c757d))` |
| `--cv-secondary-text-emphasis` | `var(--cv-secondary-text-emphasis, var(--bs-secondary-text-emphasis, #495057))` |
| `--cv-body-bg` | `var(--cv-body-bg, var(--bs-body-bg, #fff))` |
| `--cv-border-color` | `var(--cv-border-color, var(--bs-border-color, #dee2e6))` |
| `--cv-border-radius` | `var(--cv-border-radius, var(--bs-border-radius, .375rem))` |
| `--cv-tertiary-bg` | `var(--cv-tertiary-bg, var(--bs-tertiary-bg, #f8f9fa))` |

A theme maps all six on its theme roots. For example, a hypothetical library named
**Demo** with `--demo-*` properties and `data-demo-theme` uses:

```css
:root, [data-demo-theme] {
    --cv-secondary-color: var(--demo-secondary-color);
    --cv-secondary-text-emphasis: var(--demo-secondary-text-emphasis);
    --cv-body-bg: var(--demo-body-bg);
    --cv-border-color: var(--demo-border-color);
    --cv-border-radius: var(--demo-border-radius);
    --cv-tertiary-bg: var(--demo-tertiary-bg);
}
```

Custom-property references resolve at computed-value time **before inheritance**.
Mapping only on `:root` freezes the aliases to that root's colour mode: a nested
`data-demo-theme="dark"` section inherits the already resolved outer values.
Declaring the aliases on every theme root lets them resolve against that root's
library properties. Upstream keeps its fallbacks at each use site so stock nested
`data-bs-theme="dark"` sections continue working without a token mapping.
Existing themes that map Bootstrap properties on upstream elements remain supported
through the fallback chains and can migrate at their convenience.

The stock help button retains
`[data-cv-manage] [data-cv-manage-help].btn-outline-secondary` and its contrast
adjustment to `--bs-btn-color`, using the secondary-text-emphasis chain above.
A theme retaining that stock class must hand the token-derived value to its own
button variable; for the hypothetical Demo library, that bridge could be:

```css
[data-cv-manage] [data-cv-manage-help].btn-outline-secondary {
    --demo-btn-color: var(--cv-secondary-text-emphasis, var(--bs-secondary-text-emphasis, #495057));
}
```

Alternatively, replace the existing `manage:help` class through
[class registration](#buttons). No additional class key is needed.
Both compact heading and field grids use `gx-3` with their existing component
hooks. Its equivalence to the previous `1rem` gutter assumes Bootstrap's standard
spacing scale; arbitrary customized Sass spacing scales are not covered by that
equivalence.

## JavaScript

ViewSet Navigation needs no JavaScript; its ordinary full-page links use the
[navbar template contract](#viewset-navigation-templates).

The scripts call the UI library through replaceable adapters (`cv.adapters`). A Bootstrap-compatible theme can use
[startup registration](#javascript-namespace-and-tooltip-placements) for its global namespace and tooltip placements.
Custom behavior and non-Bootstrap libraries can still supply adapters from a registered asset; see [JavaScript](javascript.md).

### Data-attribute prefix

For a compatible fork whose native data API differs only in its attribute prefix, register that prefix in
your theme's `apps.py` instead of copying the component templates:

```python
from django.apps import AppConfig

from crud_views.lib import register_data_prefix


class PrefixThemeConfig(AppConfig):
    name = "prefix_theme"

    def ready(self):
        register_data_prefix("coreui")
```

Replace `prefix_theme` with your theme app's module and use its `PrefixThemeConfig` in `INSTALLED_APPS`.
The default is `bs`. The prefix must be a string matching `^[a-z][a-z0-9]*(-[a-z0-9]+)*$` exactly;
invalid input raises `ValueError` before changing the current registration. The last valid call wins,
including repeated startup calls. This is startup-owned configuration, not concurrent runtime theme switching
or a project override setting.

The `{% cv_data_prefix %}` tag in the `crud_views` library supplies native attribute names for four components:
the actions-menu toggle, language selector, vertical object-detail tabs and accordion groups. Their toggle,
target, parent and Popper-config attributes follow the registration. The shipped object-detail `tabs.js`
selector follows it too, within `data-cv-od-tabs` tablists. Registration does not choose an adapter namespace:
register that independently using [JavaScript namespace and tooltip placements](#javascript-namespace-and-tooltip-placements).
The stock modal adapter does follow the prefix: it observes `hide.{prefix}.modal` and `hidden.{prefix}.modal`.
Registration does not change host-app markup, CSS custom properties, crispy templates or add a dropdown adapter.
Class customization remains in the
[class table](buttons.md); a different DOM structure still needs [template overrides](#templates-that-follow-bootstraps-dom).

If your theme overrides `crud_views/tags/cv_config.html`, retain the shipped unconditional
`data-data-prefix="{{ data_prefix }}"` attribute on `#cv-config`, using the current `data_prefix` inclusion context
supplied by both `cv_config` and `cv_const_js`. Keep its other attributes and modal-shell content too.
An older copy without the attribute intentionally falls back to `bs`, so custom-prefix triggers such as
`data-coreui-toggle` will not be discovered until the copy carries the registered prefix. The stock modal adapter
then also waits for `*.bs.modal` events, so a library that dispatches `*.coreui.modal` closes its modal unobserved
(no focus return). See the
[JavaScript config and fallback contract](javascript.md#object-detail-tabs).

After adopting the released change, a downstream theme can remove its four prefix-only template copies,
dedicated tabs script and initialization wrapper, and associated app-order check. Keep any overrides needed
for other markup differences.

### JavaScript namespace and tooltip placements

For a library with Bootstrap-compatible component APIs under another global, register the namespace and tooltip
defaults in your theme's `apps.py`. This native-prefix example also registers its independent data prefix:

```python
from django.apps import AppConfig

from crud_views.lib import register_data_prefix, register_js_namespace, register_tooltip_placements


class JsThemeConfig(AppConfig):
    name = "js_theme"

    def ready(self):
        register_data_prefix("coreui")
        register_js_namespace("coreui")
        register_tooltip_placements({"context": "bottom"})
```

Replace `js_theme` with your theme app's module and select its `JsThemeConfig` in `INSTALLED_APPS`.
These calls are repeat-safe and owned by `AppConfig.ready()` startup ordering: a later valid registration wins.
They do not provide request-scoped themes or concurrent runtime reconfiguration. Namespace and prefix are independent:
Bootstrap uses `bootstrap` and `bs`; registering one never infers or changes the other.

- `register_js_namespace(name)` defaults to `bootstrap`. Accepts a string matching
  `^[A-Za-z_$][A-Za-z0-9_$]*$` exactly: one global identifier, not a dotted path. The last valid call wins.
- `register_tooltip_placements(placements)` defaults to `{}`, leaving the library's default placement in force.
  Pass a dict whose locations are `context`, `list`, `card`, `card-order`, `formset`, `object-detail`, `form`,
  or `""` for a bare `data-cv-tooltip` marker. Placements are `top`, `bottom`, `left`, `right`, or `auto`.
  The input is copied. Each valid call replaces the **whole mapping**, without merging: registering
  `{"list": "right"}` after the example removes the `context` default. Register `{}` to reset all placements.
- Invalid types, namespace names, locations or placements raise `ValueError` without changing the previous
  registration; a mapping with any invalid entry is rejected in full.

Both `{% cv_config %}` and its alias `{% cv_const_js %}` always emit all three registration attributes on
`#cv-config`. If you copy `crud_views/tags/cv_config.html`, retain these lines, including escaped JSON:

```django
data-data-prefix="{{ data_prefix }}"
data-js-namespace="{{ js_namespace }}"
data-tooltip-placements="{{ tooltip_placements_json|escape }}"
```

The shared inclusion context supplies `data_prefix`, `js_namespace` and `tooltip_placements_json` at render time.
Keep the existing request-path, query-string, CSRF, hidden config element and modal-shell content as well.
The namespace and placements are two additional default config attributes beyond the earlier prefix attribute;
default component markup and Bootstrap behavior remain unchanged.

Old copied markup without the namespace or placements attributes uses `bootstrap` / `{}`; missing `data-data-prefix`
uses `bs`. Missing or malformed placements JSON, including a non-object value, means `{}`. Namespace/prefix defaults
apply only when the config element or respective attribute is absent. Present empty namespace/prefix values are not
valid registration outputs and do not request defaults. A selected namespace whose bundle is missing does **not**
fall back to Bootstrap: modal and collapse throw an error naming the missing component.

The stock tooltip initializer applies a registered location only when `data-{prefix}-placement` is absent on the
trigger. An explicit placement attribute wins even when empty; without a matching default the existing one-argument
library call is unchanged. The stock initializer keeps its transition guard and `hide` / `dispose` methods.
An explicit `cv.bootstrapAdapters(namespaceOrProvider)` still chooses its own provider while using the registered
placement defaults; custom `cv.adapters` entries retain ownership of their behavior.

Load the rendered config and selected library before initialization. Call-time lookup allows late config or bundles
on a subsequent existing call, but schedules no retries and does not recreate or reconfigure existing library instances.
See [script ordering and adapter ownership](javascript.md#what-the-scripts-need).

The stock modal adapter observes `hide.{prefix}.modal` and `hidden.{prefix}.modal` with the registered data prefix
(`bs` by default, `coreui` in the example above), read once per modal element at its first use. A library whose
event names differ from its data prefix must assign its own [`cv.adapters.modal`](javascript.md#cvadapters).

After release, CoreUI and Tabler themes can remove their namespace/placement adapter script
(`coreui-adapters.js` or `tabler-adapters.js`) and its asset-bundle registration, then add the two new startup calls.
Tabler can register `tabler` with `{"context": "bottom"}` while keeping its own independent prefix choice.
Retain overrides for other behavior. This is downstream adoption guidance; no downstream theme source is changed here.

## Experimental navigation overrides

[Experimental navigation](../experimental/navigation.md) has its own opt-in template, context, class and asset
contract. These names are experimental even though they use the ordinary Django loader and existing class
registry. Minor releases may change them with changelog/migration guidance; patches preserve compatibility;
stable promotion needs a separate explicit decision. Stable ViewSet Navigation remains independent.

### Templates and render context

| Template path | Responsibility |
| --- | --- |
| `crud_views_experimental/navigation/navbar.html` | Stock Bootstrap top menu, one dropdown level |
| `crud_views_experimental/navigation/tree.html` | Complete recursive tree landmark and root list |
| `crud_views_experimental/navigation/children.html` | One tree node, optional disclosure and recursive children |
| `crud_views_experimental/navigation/node_content.html` | Escaped icon/label content inside the structural link or group |

Enable `crud_views_experimental` in `INSTALLED_APPS` first. Override **either stock template**
by placing the same path in a theme app before `crud_views_experimental` in
`INSTALLED_APPS`, or in a project template directory searched first. Normal Django loader precedence applies;
a custom loader configuration owns its own order. A declaration's `template` or render-time `template=` can
select another path. A declaration's `node_content_template` changes only the content inside each link/group.

| Context | Meaning |
| --- | --- |
| `navigation` | Saved `ResolvedNavigation`, including landmark `label` |
| `nodes` | Presentation dictionaries for the selected renderer; stock top-menu projection can flatten them |
| `render_id` | Unique per-render DOM identifier, independent of application node IDs |
| `node_content_template` | Selected content-template path |
| `node` | Current presentation dictionary in child/content templates |
| `depth`, `panel_id`, `initial_open` | Tree child include context, also available on its `node` |
| Caller context / `request` | Preserved, except the reserved render keys above are supplied by the renderer |

Each display `node` carries `id`, `label`, `icon`, `url`, `active`, `active_ancestor`, `current_page`, `metadata`,
`children`, plus `depth`, `panel_id`, `initial_open`, translated `expand_label`/`collapse_label` and escaped
JSON `toggle_labels`. Top projection can add `heading=True` for a flattened group. Presentation fields do not
enter `to_data()`. Templates consume retained nodes, never rerun access checks, providers or business rules.

For application metadata, create `myapp/navigation_content.html` and select that path with
`node_content_template="myapp/navigation_content.html"`:

<!-- recipe: navigation-content -->
```django
<span>{{ node.label }}</span>
{% if node.metadata.completed %}<span class="badge text-bg-success">Completed</span>{% endif %}
```

The structural template owns `<a>`, unlinked groups, children and disclosure buttons. Keep content overrides
free of nested links or duplicate access checks; escape metadata and translate application captions. There is
no package badge schema. The reference example's richer content and progress labels belong to its application.

### Finite class slots

These are complete class strings. Installed `CrudViewsExperimentalConfig` defaults → theme `register_button_classes()` →
project `CRUD_VIEWS_BUTTON_CLASSES` applies per key. `None` or `""` clears classes. The registered defaults do
not opt a page into rendering, and an arbitrary experimental prefix or mode suffix does not bypass unknown-key
enforcement (`crud_views.W362`). See the canonical [button inventory](buttons.md#experimental-navigation-defaults).

| Key | Default |
| --- | --- |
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

Top-level links and dropdown entries have separate slots so a dark navbar does not
override text colors inside its light dropdown menus.

The shared `link-section` slot applies to top links, containing toggles, dropdown
links and unlinked group spans. Its `active` default gives a closed containing
toggle Bootstrap active text without an underline; an opened containing dropdown
link gets Bootstrap's `dropdown-item active` appearance. Hidden Current section
text remains, and containment never adds `aria-current="page"`. The tree's
separate section slot is unchanged.

Core-only has 142 effective default keys; core + workflow has 160 effective
default keys; core + experimental has 160 effective default keys; core + workflow
+ experimental has 178 effective default keys. The optional apps each contribute 18.

In a theme's `AppConfig.ready()`:

<!-- recipe: navigation-classes -->
```python
from crud_views.lib.button_classes import register_button_classes

register_button_classes({"experimental-navigation-tree:link": "theme-tree-link"})
```

Projects can then set `CRUD_VIEWS_BUTTON_CLASSES = {"experimental-navigation-tree:link": "project-tree-link"}`.
This changes presentation only. The stock templates also reuse stable `context:hidden-label` for accessible
current-item/section text; that existing key keeps its stable contract.

For compact stock trees, replace the **whole slot value**, including stock Bootstrap utility tokens.
Appending a class while retaining `text-decoration-underline` or `p-2` keeps those utilities in force.
Ordinary theme classes can override the stock visual defaults even when the theme stylesheet loads before
`navigation.css`; the stock visual selectors use whole-selector `:where(...)`.

```python
register_button_classes(
    {
        "experimental-navigation-tree:wrapper": "compact-tree",
        "experimental-navigation-tree:link": "compact-tree-row",
        "experimental-navigation-tree:group": "compact-tree-row",
        "experimental-navigation-tree:item": "compact-tree-item",
        "experimental-navigation-tree:toggle": "btn btn-outline-secondary compact-tree-toggle",
    }
)
```

Load these ordinary class rules in the theme stylesheet, before the stock tree CSS:

```css
.compact-tree { font-size: .875rem; font-weight: 300; line-height: 1.25; }
.compact-tree-row { min-block-size: 2rem; padding: .25rem .5rem; text-decoration: none; font-weight: 400; }
.compact-tree-item { grid-template-columns: 1.75rem minmax(0, 1fr); column-gap: .25rem; align-items: center; }
.compact-tree-toggle { min-inline-size: 1.75rem; min-block-size: 1.75rem; padding: .125rem; font-size: .875rem; line-height: 1.25; }
```

The item and toggle slots coordinate the gutter and button dimensions. These measurements are examples,
not density settings. Stock classes retain the 2.5rem minimum toggle target, 8px button padding and zero
root-list bottom margin; `mb-0` leaves nested indentation intact. The group slot owns ordinary group weight
and underline. The independent `link-section` slot still decorates current ancestors and retains their
accessible “Current section” text. Colors and hover presentation remain theme choices. Grid placement,
wrapping, visible focus and disclosure behavior remain stock responsibilities.

### Stock renderer and browser boundaries

The top menu depends on Bootstrap-compatible dropdown CSS/JavaScript and the application's navbar shell.
Its dropdown toggle uses the registered native data prefix (`bs` by default), independently of JS namespace.
A deeper hierarchy is flattened only for this stock top display: group headings and every retained own/descendant
link remain, with a `RuntimeWarning` saying the display was flattened and recommending the tree renderer.
The saved result and export keep their original hierarchy. Use the tree for visibly nested levels.

The tree is a complete readable nested list before enhancement. Include the opt-in
`crud_views_experimental/navigation/navigation.css` and `crud_views_experimental/navigation/tree.js` paths.
Stock enhancement needs callable `cv.adapters.collapse.toggle` **and** a Bootstrap-compatible `Collapse` on
the namespace configured by `#cv-config` `data-js-namespace` (default `bootstrap`). Its initial `collapse`/`show`
classes belong to this bounded stock renderer. A custom collapse adapter alone, without that compatible
`Collapse`, leaves all branches readable and controls hidden. To enhance another structure/library, use the
experimental tree-template and script override route: provide your own tree markup and opted-in script, retaining
the saved result's access filtering. Replacing only the shared adapter does not make the stock enhancer compatible.
The shared `cv.adapters` contract is unchanged. See [assets, initializer and DOM markers](javascript.md#experimental-navigation).

The root and current path open initially; unrelated branches collapse locally with no network/provider work.
Current page links use `aria-current="page"`; another action of the same entity uses `aria-current="true"` and
hidden “Current item” text. Section/ancestor highlighting adds “Current section” and never claims the exact page.
Landmarks are labelled; links and buttons are separate native controls with normal Tab/Enter/Space behavior.
Disclosure has descriptive translated names, unique `aria-controls`, synchronized `aria-expanded` and focus return
before an accepted collapse hides a focused descendant. Missing scripts/dependencies or enhancement failure leave
readable links. Scoped tree CSS wraps long text, retains visible focus and natural height, and gives toggles 40px
targets. The top menu uses the host Bootstrap navbar's normal positioning, sizing, nowrap labels and document
scrolling. Unusually long menu labels/lists may need application-owned styles or the tree renderer; the stock
top menu does not guarantee viewport containment for arbitrary content. Translatable source does not itself
certify a translated catalogue.

## INSTALLED_APPS ordering (the one rule that matters)

Your theme app **must be listed before `crud_views`** so its templates are found first:

```python
INSTALLED_APPS = [
    # ...
    "myapp_theme.apps.MyAppThemeConfig",  # <-- before crud_views
    "crud_views.apps.CrudViewsConfig",
    # ...
]
```

If it is listed *after* `crud_views`, crud_views' own templates are found first and your
overrides never render.

!!! warning "`CRUD_VIEWS_THEME` is not a setting"
    There is no theme setting. If `CRUD_VIEWS_THEME` is set, crud_views' system checks emit
    `crud_views.W110` and ignore it. Do theming with a template-override app as described
    here.

## Icons

A theme registers its icon library and default icons from `AppConfig.ready()`, so projects need no
configuration. Project settings (`CRUD_VIEWS_ICONS`, `CRUD_VIEWS_ICON_LIBRARIES`) still win over a theme:

```python
def ready(self):
    from crud_views.lib.icons import register_icon_library, register_icons

    register_icon_library("tabler", renderer="myapp_theme.icons.render")
    register_icons({"detail": "tabler:eye", "delete": "tabler:trash"})
```

If two theme apps register the same key, the one later in `INSTALLED_APPS` wins. See [Icons](icons.md#registering-icons-from-a-theme).

A design system that paints icons as a class on the button itself (`<a class="btn icon-edit">`) registers its library
with `placement: "host"` and, where a kind of button needs a base class next to the name class, the
`*:icon-host` button classes. The stock leaves then put the class on the button; no leaf is copied
([Host placement](icons.md#host-placement)):

```python
def ready(self):
    from crud_views.lib.button_classes import register_button_classes
    from crud_views.lib.icons import register_icon_library

    register_icon_library("ui", placement="host", **{"class": "icon-{name}", "standalone": "icon {name_class}"})
    register_button_classes({"context:secondary:icon": "btn btn-icon-only", "menu:icon-host": "link-icon {name_class}"})
```

## Buttons

Button classes live in one table, so a theme registers them from `AppConfig.ready()` — per-label-mode keys such as
`card:tertiary:icon` included, see [Buttons](buttons.md#the-class-table) — and overrides a template only where the
markup differs. Project settings (`CRUD_VIEWS_BUTTON_CLASSES`) still win over a theme, key by key:

```python
def ready(self):
    from crud_views.lib.button_classes import register_button_classes

    register_button_classes(
        {
            "card:primary": "button is-primary is-outlined is-small",
            "form:submit": "button is-primary",
            "bulk:primary": "button is-primary",
            "bulk:secondary": "button is-secondary",
            "bulk:tertiary": "button is-light",
            "bulk:danger": "button is-danger",
        }
    )
```

See [Buttons](buttons.md#registering-classes-from-a-theme).

Bulk toolbar buttons use destination variants independently of `form:submit`; effective mode keys such as
`bulk:danger:icon` override their base key when present. For changed markup, copy the complete
[bulk button leaf](buttons.md#bulk-button-leaf) with its nine-field contract. It shares `form:hidden-label`,
`form:icon-host` and `data-cv-tooltip="form"` with form controls. Downstream themes (including CoreUI, Tabler and
AdminLTE) can register their four classes and mark destructive demo destinations with `cv_action_variant = "danger"`;
those downstream changes are a theme/demo handoff, separate from this package's Bootstrap defaults.

A design system that builds a button row as a list, and drops the row for a single button, needs no template either:

```python
register_button_classes(
    {
        **{f"{loc}:container": "btn-row" for loc in ("context", "list", "card")},
        **{f"{loc}:container-list": "" for loc in ("context", "list", "card")},
        **{f"{loc}:container-single": "bare" for loc in ("context", "list", "card")},
    }
)
```

See [Button row as a list](buttons.md#button-row-as-a-list).

## Themeable column helpers

`Column1` through `Column12` keep their existing imports and field/layout API. Their Bootstrap defaults are
`col-md-N`; themes and projects can replace each width's **complete class string**, including responsive strings,
through the existing class registry. See the canonical [column utility inventory](buttons.md#the-class-table)
and [column contract](buttons.md#numbered-column-classes). These utility keys have no label-mode suffix.

### Column theme registration

Register only the widths your theme changes in its `AppConfig.ready()`:

```python
from django.apps import AppConfig


class MyAppThemeConfig(AppConfig):
    name = "myapp_theme"

    def ready(self):
        from crud_views.lib.button_classes import register_button_classes

        register_button_classes(
            {
                "form:column-6": "col-12 col-lg-6",
                "form:column-4": "col-12 col-lg-4",
            }
        )
```

With this app installed, `Column6("name", css_class="extra")` renders `col-12 col-lg-6 extra`, while an
unconfigured `Column2` keeps `col-md-2`. Classes resolve at each render, so layouts constructed before
registration also use the theme. Repeated rendering reads current configuration without accumulating classes
or mutating the layout. Later registration calls replace earlier values per key.

### Column project overrides

In project settings, override just the selected keys; all other widths retain their theme or package defaults:

```python
CRUD_VIEWS_BUTTON_CLASSES = {
    "form:column-4": "col-12 col-xl-4",
    "form:column-6": "",
    "form:column-12": None,
}
```

Precedence is package defaults → theme registration → project settings, independently for each key.
Here `Column4` uses `col-12 col-xl-4` instead of the theme string. Both `""` and `None` suppress the configured
width classes: `Column6("name", css_class="extra")` and `Column12("name", css_class="extra")` each retain only
`extra`. Constructor `css_class` adds caller classes to the resolved width; it does not replace that width.

### Column ownership boundaries

An explicitly authored subclass `css_class` default takes precedence over registry defaults, including inherited
custom defaults and explicit empty/`None` values. Direct instance assignment to `css_class` owns the whole class
string, replacing any previously assembled caller extras. These ordinary customization paths remain supported;
arbitrary metaprogramming is outside this contract.

For the audited installed Bootstrap 5 column template, the numbered helpers suppress its implicit `col-md`
fallback, so empty values and non-Bootstrap class strings stay intact. Current crispy 2.7 / crispy-bootstrap5
2026.9 and the declared crispy 2.0 / crispy-bootstrap5 2023.10 floor are tested. Intentional custom templates,
subclass templates, template-name hooks, same-name project overrides, alternate packs and changed stock source
retain ownership of their markup and any classes they emit. They must consume the column's `css_class` to show
the configured value; future pack compatibility is not assumed. Plain crispy `Column` is unchanged.

The active crispy pack's `Row`, surrounding layout templates and the theme's CSS/assets still determine the rest
of the grid. These twelve keys configure column classes; they do not provide a complete alternate-framework grid
or guarantee its visual layout.

## Theme label defaults

Themes may set per-location label floors without a project setting. Effective defaults merge **package → theme →
project**, per key. Package values remain context/list `"icon"`, card `"both"`, form `"label"`, bulk `"both"`.
Explicit button/view modes and selected owner maps still take precedence over this floor; owner maps are selected
whole, not merged. See the existing [resolution steps](action_menus.md#label-mode).

### Register theme defaults

Call the public registrations from your theme's `AppConfig.ready()`:

```python
def ready(self):
    from crud_views.lib.button_classes import register_button_classes
    from crud_views.lib.view.label_mode import register_label_mode_defaults

    register_label_mode_defaults({"form": "both"})
    register_button_classes(
        {
            "form:actions": "d-flex flex-wrap gap-2",
            "form:filter-actions": "d-flex flex-wrap gap-1",
            "alert:dismissible": "notice-dismissible",
            "alert:close": "notice-close",
        }
    )
```

Supply CSS for the example notice classes. Later registration calls win per key; app `ready()` order follows
`INSTALLED_APPS`. This differs from template lookup, where the first matching app wins. Registration copies the
input and validates the entire dict before changing anything: unknown locations or modes, non-string entries,
or a non-dict raise `ValueError` in every mode, without partial registration.

`register_label_mode_defaults()` accepts only `context`, `list`, `card`, `form`, `bulk` and the modes `label`, `icon`, `both`.
`default_label_mode(location)` reads project settings on every call: `override_settings` and restoration work
without resetting a cache. Invalid project values raise `ValueError` in strict mode; otherwise they log once per
location/value and fall back to the theme, then the package. E108 still reports malformed project configuration.
An explicit valid owner mode wins without consulting an invalid lower floor. Registration does not rename
`cv_context_action_label_mode` or the distinct plural owner-map APIs.

## Heading presentation

Heading semantic levels follow `CRUD_VIEWS_HEADER_LEVEL`; visual sizing and icon presentation use the same
class registration/settings layers as buttons. Use the [heading tag and migration recipes](templates.md#heading-levels)
to change sizes without copying templates. Keep utility classes supplied by the application separate from
`size=` and `icon_class=`. The supported `cv_header` body block can still override visible title content.

### Native heading class table

This executable project-settings example replaces all six Bootstrap sizes and both shared icon slots.
The corresponding CSS is supplied by your theme; the example establishes class/escaping behavior, not a full
non-Bootstrap visual theme or screen-reader certification:

```python
CRUD_VIEWS_BUTTON_CLASSES = {
    "heading:size-1": "native-size-1",
    "heading:size-2": "native-size-2",
    "heading:size-3": "native-size-3",
    "heading:size-4": "native-size-4",
    "heading:size-5": "native-size-5",
    "heading:size-6": "native-size-6",
    "heading:icon-host": "native-icon {name_class}",
    "heading:icon-inline": "native-inline",
}
```

A theme registers this mapping with `register_button_classes()` from `AppConfig.ready()` instead. Project
settings still win. Replace any size value with `None` or `""` to omit that sizing class; semantic level,
visible text and caller utility classes survive. An explicit `size=3` always consults its key, while an omitted
size only adds the original level's class when the semantic level changes.

Icon lookup is **layer first**: project location, project shared, theme location, theme shared, builtin location,
builtin shared. Thus a project-wide `heading:icon-inline` replaces even a theme's group-specific value.
Explicit empty/None ends inheritance; empty host styling suppresses the host icon, while empty inline styling
does not suppress the element itself. See [the complete icon key list](icons.md#heading-icons).

## Worked example: restyle the buttons

Register the classes as above — the `*:active` and `*:hidden-label` keys included when your framework spells those
utilities differently — and override nothing for looks (the worked registration is in
[Buttons](buttons.md#a-theme-recipe)). Override a leaf only where the markup itself differs: give your theme app a
template at `myapp_theme/templates/crud_views/tags/button/action.html`, and with `myapp_theme` listed before
`crud_views` in `INSTALLED_APPS` every action button renders your leaf with the registered classes, while all other
templates keep the bootstrap5 defaults.

The thin templates `tags/context_action.html`, `tags/list_action.html`, `tags/card_action.html` and
`tags/actions_menu_item.html` are logic templates: do not copy them, override the leaves instead.

## Custom form-button templates

A crispy form button in a layout renders through the leaf `crud_views/tags/button/form.html` (see
[Forms](buttons.md#forms)). A theme app that ships a template under that name restyles every form button. A single
button class, or a single button, can use its own template instead; the first that is set wins:

1. a `template=` argument: `Submit("submit", "Save", template="myapp/buttons/save.html")` (an empty string counts as
   not set);
2. the `template` attribute of your subclass of `Submit`, `Button` or `Reset`;
3. the bundled `crud_views/tags/button/form.html`.

`%s` in the name is replaced with the active crispy template pack, as crispy does: `"%s/buttons/pill.html"` loads
`bootstrap5/buttons/pill.html`.

Every one of these templates receives exactly [the form leaf contract](buttons.md#the-form-leaf-contract) and nothing
else: no crispy `input` object, no `form` and no variable of the surrounding page. A template written for crispy's
`baseinput.html` migrates its variables:

| crispy `input` | Form leaf contract |
|---|---|
| `input.value` | `cv_value` (the submitted value), `cv_label` (the text) |
| `input.name` | `cv_name` |
| `input.id` | `cv_id` |
| `input.input_type` | `cv_type` |
| `input.field_classes` | `{% cv_button_class "form" cv_key cv_label_mode %}`, then `cv_css_class` and `cv_icon_class` |
| `input.flat_attrs` | `cv_flat_attrs` |
| the cancel URL attribute | `cv_cancel_url` |

`cv_value`, `cv_label` and the other text keys are plain strings: output them with `{{ }}` and let autoescaping do
its work, never with `|safe`. `cv_flat_attrs` is already escaped and is output as it is. A value is never rendered as
template code. This recipe makes the submit buttons of a theme pill-shaped and keeps the label modes:

```python
from crud_views.lib.crispy import Submit


class PillSubmit(Submit):
    template = "%s/buttons/pill.html"
```

```django
{% load crud_views %}
<button type="{{ cv_type }}" name="{{ cv_name }}" value="{{ cv_value }}" id="{{ cv_id }}"
        class="{% cv_button_class 'form' cv_key cv_label_mode %} rounded-pill{% if cv_css_class %} {{ cv_css_class }}{% endif %}{% if cv_icon_class %} {{ cv_icon_class }}{% endif %}"
        {% if cv_cancel_url is not None %}data-cv-cancel-url="{{ cv_cancel_url }}"{% endif %}
        {% if cv_title %}title="{{ cv_title }}" data-cv-tooltip="form"{% endif %}{{ cv_flat_attrs }}>
    {% if cv_label_mode != "label" and cv_icon and cv_icon_inline is not False %}{% cv_icon cv_icon %}{% endif %}
    <span{% if cv_label_mode == "icon" %} class="{% cv_button_class 'form' 'hidden-label' %}"{% endif %}>{{ cv_label }}</span>
</button>
```

Save it as `myapp_theme/templates/bootstrap5/buttons/pill.html`. Keep `data-cv-cancel-url` on cancel buttons, where
`viewset.js` reads it, and `title` with `data-cv-tooltip="form"` in `"icon"` mode. A button added with
`helper.add_input()` is still rendered by the template pack's `baseinput.html`, never by these templates.

## Cancel links in custom form-button templates

A cancel can render as a native `<a href>` link: through its `tag=` keyword, or through the class-table key
`form:cancel-tag` (see [Cancel links](buttons.md#cancel-links)). The bundled leaf does that by itself. A custom
template decides its own markup: the package never forces a link over it. It receives the effective element as
`cv_tag`, `"a"` or `"button"`, after every fallback.

A template written before `cv_tag` existed, such as the pill template above, keeps working. On a cancel it renders
its `<button>`, and `data-cv-cancel-url` with `viewset.js` still navigate. Only the link's attribute set reaches it as
`cv_flat_attrs`, so button-only extras such as `form` or `formaction` are missing there while the option selects
`"a"`. To render the native link, the template consults `cv_tag`:

```python
from crud_views.lib.crispy import Button


class PillCancel(Button):
    template = "%s/buttons/pill_cancel.html"
```

```django
{% load crud_views %}
{% if cv_tag == "a" %}
<a href="{{ cv_cancel_url }}" id="{{ cv_id }}"
   class="{% cv_button_class 'form' cv_key cv_label_mode %} rounded-pill{% if cv_css_class %} {{ cv_css_class }}{% endif %}{% if cv_icon_class %} {{ cv_icon_class }}{% endif %}"
   {% if cv_title %}title="{{ cv_title }}" data-cv-tooltip="form"{% endif %}{{ cv_flat_attrs }}>
{% else %}
<button type="{{ cv_type }}" name="{{ cv_name }}" value="{{ cv_value }}" id="{{ cv_id }}"
        class="{% cv_button_class 'form' cv_key cv_label_mode %} rounded-pill{% if cv_css_class %} {{ cv_css_class }}{% endif %}{% if cv_icon_class %} {{ cv_icon_class }}{% endif %}"
        {% if cv_cancel_url is not None %}data-cv-cancel-url="{{ cv_cancel_url }}"{% endif %}
        {% if cv_title %}title="{{ cv_title }}" data-cv-tooltip="form"{% endif %}{{ cv_flat_attrs }}>
{% endif %}
    {% if cv_label_mode != "label" and cv_icon and cv_icon_inline is not False %}{% cv_icon cv_icon %}{% endif %}
    <span{% if cv_label_mode == "icon" %} class="{% cv_button_class 'form' 'hidden-label' %}"{% endif %}>{{ cv_label }}</span>
{% if cv_tag == "a" %}</a>{% else %}</button>{% endif %}
```

Save it as `myapp_theme/templates/bootstrap5/buttons/pill_cancel.html`. On the link branch, `cv_cancel_url` is the
only `href`. Never add `type`, `name`, `value` or `data-cv-cancel-url` there, so that `viewset.js` leaves the link to
the browser. `cv_flat_attrs` holds the link's filtered attributes, with `target` and `rel` as the caller gave them.
The button branch is the pill template unchanged. `cv_type`, `cv_name`, `cv_value` and `cv_cancel_url` keep their
values under a link, so one template serves both elements. Template precedence (`template=`, the subclass attribute,
the bundled leaf), `%s` pack substitution and literal-text escaping work as in
[Custom form-button templates](#custom-form-button-templates).

## Framing the form pages

The create, update, custom-form, delete and full-page workflow actions share one frame,
`crud_views/snippets/form_frame.html`:

```django
{% block cv_form_frame %}{% block cv_form_body %}{% endblock %}{% endblock %}
```

Their content templates extend it and fill `cv_form_body` with the `<form>`, so a theme that only wants to frame the
form overrides the frame and nothing else. The form's `enctype`, its `action` (which keeps `cv_from`) and the media
handling stay upstream's. A modal request carries the `X-CV-Modal: true` header; read it to leave the modal bare:

```django
{% block cv_form_frame %}
{% if request.headers.x_cv_modal != "true" %}<div class="card"><div class="card-body">{% endif %}
{% block cv_form_body %}{% endblock %}
{% if request.headers.x_cv_modal != "true" %}</div></div>{% endif %}
{% endblock %}
```

Workflow fills `cv_form_body` around its complete choices/empty branch: both the “Workflow Action” heading and
actionable form are inside the frame. With no choices, the frame contains only the existing no-transitions
message, without a heading, form, CSRF input or controls. The workflow form keeps its implicit current-page
target. History stays before and outside the action frame; only its table is wrapped for local scrolling.
An empty history omits the whole history section. Wrapper and table classes are independent registry keys.

### Workflow transition widget

`cv_transition_presentation="buttons"` opts a WorkflowView into the public template override
`crud_views_workflow/widgets/transitions.html`. Its **`actions`** block encloses the ordered action loop.
The widget renders inside the existing shared page/modal form: it must not add a form, CSRF token, hidden/radio
transition input or generic submit. The page/helper keeps ownership; the no-choice page and generic modal branches
remain as documented above. The default radio presentation and its submit customization remain available.

| Context | Contract |
| --- | --- |
| `widget.name` | Actual submitted field name, including a form prefix |
| `widget.attrs` | Group ID, classes, invalid marker and composed description references; preserve these attributes |
| `widget.label` | Escaped final configured label; render normally as the group's `aria-label`, without a second force-escape |
| `widget.help_text`, `widget.help_id` | Optional raw general guidance and unique description ID; render once before actions, with literal escaping |
| `widget.comment_required` | Whether any offered action requires a comment; controls the one translated legend |
| `widget.actions` | Ordered offered actions, excluding state/condition/permission-unavailable actions |
| `action.name`, `action.id` | Exact submitted transition method and unique control ID |
| `action.label` | Full literal caption; force-escape, never interpret as HTML/templates |
| `action.variant`, `action.icon` | Raw transition `custom` metadata, or `None` when absent; do not interpolate variants into class names |
| `action.button_class` | Complete registry-resolved classes for a supported variant or the submit-label fallback; `""` is intentional suppression |
| `action.icon_class` | Resolved form host-icon classes; append to the button when nonempty |
| `action.icon_inline` | `False` for a host icon (including a suppressed host slot); otherwise render a truthy `action.icon` once through `cv_icon` |
| `action.help_text`, `action.help_id` | Optional literal guidance and unique target ID |
| `action.blockers`, `action.blockers_id` | Every ordered literal business message and its unique list ID |
| `action.comment_required` | Requires a comment when this action is submitted, independent of preview availability |
| `action.describedby` | Preserved external IDs plus general guidance, field errors and this action's help/blockers |

Keep native `button type="submit"`, `name=widget.name`, `value=action.name` and disable for blockers or a disabled
widget. Empty required comments do not disable actions. Preserve `role="group"`, its configured translated escaped
`aria-label`, and the visible crispy field label **without an activating `for`**. A group label must never focus or
activate a submit button. Preserve `is-invalid` without adding text-input `form-control`/`form-select` styling.

The field-label asterisk means an action must be selected. Only a REQUIRED action has its own visible asterisk
(hidden from assistive technology), the translated accessible **Comment required** suffix, and the conditional
**\* Comment required** legend. OPTIONAL/NONE actions can accept empty comments while the transition field stays
required. Absent help renders nothing; nonempty help and blockers are literal escaped text, not tooltips or HTML.

Buttons use eight base keys: `workflow:transition-primary`, `workflow:transition-secondary`,
`workflow:transition-success`, `workflow:transition-danger`, `workflow:transition-warning`,
`workflow:transition-info`, `workflow:transition-light`, and `workflow:transition-dark`. Their defaults are
`btn btn-<variant>`; see the [complete inventory](buttons.md#optional-workflow-defaults). The workflow app supplies
defaults, theme registration overrides them, and project settings override the theme. An explicit `""` or `None`
suppresses the selected classes. Missing, empty, non-string and unsupported variants use `form:submit:label`,
including its normal mode/base lookup and overrides, regardless of icon presence. There are no workflow mode-suffixed keys.

Append `action.icon_class` for host placement. For a truthy `action.icon` whose `action.icon_inline` is not `False`,
render `{% cv_icon action.icon %}` once, followed by a separating space and the force-escaped full `action.label`.
The existing `form:icon-host` slot controls host classes; empty/null values suppress the host icon without inline
fallback. Missing/unavailable icons retain the caption; a truthy unusable icon may leave harmless edge whitespace.
Use `form:hidden-label` for the accessible comment suffix and `form:cancel` for navigation Cancel. Generic form
label modes must not hide transition captions. Preserve full visible/accessibility captions and local wrapping, with ordinary page/modal
scrolling. The stock layout wraps transition/comment columns in button mode; custom layouts own equivalent wrapping.
All offered policies NONE removes the visible comment wrapper/label/help in both presentations; a hidden comment
input may remain. Button-mode controls/descriptions and Cancel use an instance namespace even with unprefixed forms.
Preserve generated IDs and reference crispy's explicit error paragraphs, not version-specific wrapper IDs. Django
4.2/crispy-bootstrap5 2026.3 can emit duplicate unreferenced `_error` wrappers; owned IDs and every full-document
description target must still be unique. This is not permission to duplicate control/error paragraph IDs.

Custom `get_layout_fields()` implementations can keep extra fields alongside `"transition"` and `"comment"`; see the
[workflow custom-form recipe](workflow_view.md#custom-forms-and-native-keyboard-behavior). Radio mode retains
`get_submit_button()` customization. Replacing `get_form_actions()` or the whole helper means adopting the no-generic-submit
contract and eligible Cancel yourself. Previously cached/rendered HTML bypasses normal refresh; arbitrary rewritten
markup is not automatically repaired. Python `_TransitionButtons`, private execution/refusal helpers and `_workflow_*`
members are implementation details, not public extension APIs. The template path, `actions` block and context above
are public theme surfaces for the stability freeze. Copied templates adopt the five added action fields above
(`variant`, `icon`, `button_class`, `icon_class`, `icon_inline`) to show transition metadata; existing copies retain
their own rendering until updated. Preserve the `actions` block, native submits, description targets and escaping.

Native Enter in a single-line input can activate the **first submit control in tree order when enabled**, sending its
valid transition name. Browsers do not skip a disabled first submit to find another enabled action. Enter in the stock
comment Textarea inserts a newline. Keep these native semantics: no hidden sentinel/default transition or workflow
JavaScript. Missing/invalid-name rejection still applies, but cannot distinguish valid implicit activation from a click.

### Optional workflow classes

In a theme's `AppConfig.ready`, check app availability after discovery. Keep ordinary theme registrations in
either case, and omit all workflow keys when workflow is absent to avoid W362. This complete recipe uses the
existing registration API; use it as the theme config's `ready` method:

```python
from django.apps import apps
from crud_views.lib.button_classes import register_button_classes


def ready(self):
    register_button_classes({"form:actions": "d-flex flex-wrap gap-2"})
    if apps.is_installed("crud_views_workflow"):
        register_button_classes(
            {
                "workflow:badge-primary": "badge bg-primary-lt",
                "workflow:badge-secondary": "badge bg-secondary-lt",
                "workflow:badge-success": "badge bg-success-lt",
                "workflow:badge-danger": "badge bg-danger-lt",
                "workflow:badge-warning": "badge bg-warning-lt",
                "workflow:badge-info": "badge bg-info-lt",
                "workflow:badge-light": "badge bg-light-lt",
                "workflow:badge-dark": "badge bg-dark-lt",
                "workflow:badge-purple": "badge custom-purple",
                "workflow:history-wrapper": "table-responsive",
                "workflow:history-table": "table table-hover",
                "workflow:transition-success": "btn btn-success-lt",
                "workflow:transition-danger": "btn btn-danger-lt",
            }
        )
```

The conditional belongs inside `ready`, not at module import. Workflow's app-owned defaults are a lower layer;
theme authors do not change that declaration or call private cache getters. Supply complete classes without
template evaluation or colour formatting. A custom colour is recognized only with workflow installed.
See [project overrides and disabled values](workflow_view.md#project-workflow-classes).

## Page-owned form helpers

Within an actionable CRUD content region, the page owns one outer form and one CSRF input. Auxiliary sibling forms
keep their independent tokens; no nested form is valid, including an unclassed form. Protected deletion and
full-page workflows with no available choices intentionally omit their confirmation form. Supported workflow
modals retain the inherited custom-form body, including its form when no choices remain. Create/update, including
parent formsets, remain outside modal HTTP support; opting in still fails E251.

Library helpers now set `form_tag=False`. For application helpers this is mandatory when using `cv_render_form`:
`form_tag=True` raises `ImproperlyConfigured` even when strict mode is off. The page owns method, action, id,
enctype and other outer attributes. The renderer never transfers helper wrapper attributes to it.

### Computed helper recipe

Computed properties may return a fresh helper. Keep layout/field settings here and wrapper settings on the page:

```python
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout
from django import forms
from crud_views.lib.crispy import Submit


class ContactForm(forms.Form):
    name = forms.CharField()

    @property
    def helper(self):
        helper = FormHelper()
        helper.form_tag = False
        helper.layout = Layout("name", Submit("submit", "Send", icon="save"))
        return helper
```

`cv_render_form` selects `form.helper` once, including falsey helper objects, and exposes its render-local
adaptation as `cv_form_helper`. An absent/None helper gets a nonwrapping default. The source helper and layout
are not mutated: inner CSRF suppression applies only at this boundary, preserving custom helper hooks.

### Page-owned form recipe

In a copied content template, keep the enclosing page's attributes and token. For a custom endpoint, supply
`form_id` in context and retain the request, form and normal Django CSRF context:

```django
{% load crud_views %}
<form class="cv-form" id="{{ form_id }}" method="post" action="{{ request.get_full_path }}" enctype="multipart/form-data" novalidate>
    {% csrf_token %}
    {{ form.non_field_errors }}
    {% cv_render_form %}
</form>
```

Do not add `safe` to caller-controlled attribute or field values. The stock create/update/custom forms retain
multipart and their explicit current-page action; deletion keeps its existing attributes. Overriding only
`snippets/form_frame.html` remains sufficient when the theme only changes surrounding decoration.

### Copied inner form template

If your theme copied `crud_views/tags/form.html`, replace its helper lookup with this complete inner template:

```django
{% load crispy_forms_tags %}
{% crispy form cv_form_helper %}
```

Do not resolve `form.helper` again or use the implicit `{% crispy form %}` path here. A legacy copy ignoring
`cv_form_helper` bypasses token suppression, may emit duplicate tokens, and cannot be automatically diagnosed.
No rendered-HTML rewriting or global crispy-template override repairs such copies.

### Copied workflow action template

Migrate a copied `crud_views_workflow/view_workflow.action.html` from direct crispy to the same boundary, retaining
the full-page branch and implicit current-page target. Extend the shared frame around both branches and remove
its unused `crispy_forms_tags` load:

```django
{% extends "crud_views/snippets/form_frame.html" %}
{% load i18n crud_views %}
{% block cv_form_body %}
{% if has_workflow_choices %}
    {% cv_heading level=5 %}{% translate "Workflow Action" %}{% endcv_heading %}
    <form class="cv-form" method="post" novalidate>
        {% csrf_token %}
        {{ form.non_form_errors }}
        {% cv_render_form %}
    </form>
{% else %}
    {% translate "There are no workflow steps available from the current state." %}
{% endif %}
{% endblock %}
```

This recipe does not change `WorkflowView.cv_content_template`: its supported modal response still uses
`crud_views/view_custom_form.content.html`, not this full-page workflow branch.

### Wrapper diagnostics

With `form_tag=False`, nonempty raw `form_action`, `form_id`, `attrs`, `form_class`, and `form_method` other than
`"post"` are detectable unused outer configuration. Rendering logs a warning in non-strict mode and raises
`ImproperlyConfigured` in strict mode. Move the intended attributes to the page template. Ordinary defaults
are quiet; explicitly assigning a default value is not promised detectable. The action is checked without
resolving its URL. Helper method/classes may still affect pack internals; field/label/media/layout options are
outside these wrapper diagnostics. These are render-time diagnostics, not a new startup form-construction check.

A redundant parent-form `helper` override used only to set `form_tag=False` can be removed when inheriting the
library helper. Inherited library providers recover static W292 missing-icon inspection. Intentional custom
helper/provider overrides keep the existing non-instantiating diagnostic boundary.

### Standalone library form recipe

Standalone `{% crispy form %}` for a library `CrispyModelForm` now emits fields and its existing token, without
the former helper-owned form wrapper. Add a caller-owned wrapper, but **do not add another CSRF tag**:

```django
{% load crispy_forms_tags %}
<form class="cv-form" method="post" action="{{ request.get_full_path }}" enctype="multipart/form-data" novalidate>
    {% crispy form form.helper %}
</form>
```

Use a normal request/CSRF context and retain the helper's token behavior on this standalone POST path. This differs
from `cv_render_form`, where the page emits the token and the inner renderer suppresses it. Standalone custom
helpers and GET filters keep their own policy. The ownership correction intentionally changes DOM: the reviewed
create/update/custom/delete frames lose their inner form and duplicate token; standalone library forms lose only
their helper wrapper. Field/control attributes and the outer page form remain intact. See
[immediate migration](../migrating-1.0.md#page-owned-forms-and-helpers).

## Action-group classes

`form:actions` styles the default ordinary/delete action group; `form:filter-actions` independently styles the
default filter group. Both package defaults are empty strings. They are base-only utility keys, not form kinds
or label-mode keys. See the [complete class inventory](buttons.md#the-class-table).

Classes are resolved each render and added alongside the active pack's own wrapper classes. Empty defaults
preserve that pack's bytes. Current crispy 2.7 / crispy-bootstrap5 2026.9 and the declared crispy 2.0 /
crispy-bootstrap5 2023.10 floor have been tested separately. The latter uses a library-local bridge only for
the exact audited source resolved from the installed Bootstrap pack. Different origins, modified templates
and custom packs keep their own rendering; they must consume `formactions.css_class` to display the utility.
There is no generic pack fallback, global template replacement or dependency-floor increase.

### Custom action-group opt-in

Retain the library group through `super()` and add your own class without importing private bridge machinery:

```python
class SpacedActions:
    def get_form_actions(self):
        group = super().get_form_actions()
        group.css_class = " ".join(value for value in (group.css_class, "theme-actions") if value)
        return group
```

Place this mixin before your library form or `ListViewFilterFormHelper` base. A custom hook returning a separate
layout, `None` or an empty group retains ownership and does not automatically consume these keys. The existing
[replacement/removal recipes](list_view.md#custom-filter-helpers) and tutorial guidance remain valid; retain the filter's
separate hidden sort/order/direction inputs. Pack layout and custom CSS remain the theme's responsibility.

## Alerts

Every alert in the package (flash messages, the delete page's protection and related-objects alerts, the guardian
manage page) renders through one frame, `tags/alert.html`. A theme restyles alerts in three independent places:

- **The frame**, `tags/alert.html`: box, icon, heading, close button. It includes `alert.body_template`.
- **The list body**, `snippets/alert/list.html`: every alert with `items` follows it. The text body is
  `snippets/alert/text.html`.
- **The colours**, the class keys `alert:error`, `alert:warning`, `alert:success`, `alert:info` and `alert:debug`
  (defaults `alert alert-danger` … `alert alert-secondary`).

`tags/messages.html` is a loop, and the delete snippets (`snippets/delete/protection_errors.html`,
`snippets/delete/related_objects.html`) only decide which alerts the page shows by calling
`{% cv_alert %}`; none of them needs a theme override. See [Flash messages](messages.md) for the tag and the
frame's context.

### Custom alert frame

The default frame consumes `alert:dismissible` (default `alert-dismissible fade show`) and `alert:close`
(default `btn-close`). Register replacements, or use `None`/`""` to omit those contributions, without copying
the frame. Level classes, role, translated accessible name, conditional close control and dismissal hooks remain.
To change markup itself, ship `templates/crud_views/tags/alert.html`. A complete replacement with `notice` classes:

```django
{% load crud_views i18n %}
<div class="notice {% cv_button_class "alert" alert.level %}{% if alert.dismissible %} notice-dismissible{% endif %}{% if alert.extra_tags %} {{ alert.extra_tags }}{% endif %}"
     role="alert">
    {% cv_icon alert.icon_name "notice-icon" %}{% if alert.heading %}<strong>{{ alert.heading }}</strong>{% if alert.text %} {% endif %}{% endif %}{% include alert.body_template %}
    {% if alert.dismissible %}<button type="button" class="notice-close" data-cv-alert-dismiss aria-label="{% translate 'Close' %}"><span aria-hidden="true">&times;</span></button>{% endif %}
</div>
```

The `notice` names are examples; the class names are yours. What closing and accessibility rely on stays:

- `role="alert"` on the frame and `data-cv-alert-dismiss` on the close control. These two hooks are all
  [dismissal](javascript.md#dismissible-alerts) needs, also for alerts inserted after page load; keep only the new
  hook, not `data-bs-dismiss="alert"` next to it.
- The `{% if alert.dismissible %}` condition, so non-dismissible alerts render no control, and a `type="button"`
  control with the translated `aria-label`.
- `{% cv_button_class "alert" alert.level %}`, so the level colours keep following the `alert:*` class keys, and
  `alert.extra_tags`.
- The icon, the heading and `{% include alert.body_template %}`; the values are escaped already.

## Templates that follow Bootstrap's DOM

A dropdown is more than a set of classes: the nesting, the element types and the opening script differ between
frameworks, so the class table does not configure that structure. These templates retain the stock Bootstrap 5
DOM (`dropdown-toggle`, `dropdown-menu`, `dropdown-item`) and default `bs` native attribute prefix. Override them
when your framework builds a different DOM; a compatible fork that only changes the native attribute prefix
uses [prefix registration](#data-attribute-prefix):

- `tags/actions_menu.html` — the menu wrapper and its `<ul>`
- `tags/actions_menu_toggle.html` — the toggle button
- `snippets/language_selector.html` — the language dropdown

The button classes they use (`*:menu-wrapper`, `*:menu-toggle`, `*:hidden-label`) still come from the table, so an
override can keep calling `{% cv_button_class %}` for them.

The actions toggle and language selector use the registered prefix for their native data attributes.
The alert frame stays separate: its close control uses `data-cv-alert-dismiss` and the alert adapter, see
[Dismissible alerts](javascript.md#dismissible-alerts). The `crud_views_object_detail` layouts
`layouts/accordion/group.html` and `layouts/tabs-vertical/object_detail.html` likewise keep Bootstrap-compatible
collapse and tab DOM while using the registered native prefix. These four components need no prefix-only
copies; structural changes still require overrides, and their class keys remain in the class table.

## Disabled actions in overridden templates

The leaves `tags/button/action.html` and `tags/button/menu_item.html` receive `cv_disabled` and
`cv_disabled_reason`. If you override one of them, keep the `disabled data-cv-disabled` handling to support
`CRUD_VIEWS_INACCESSIBLE_ACTIONS = "disable"`; without it a disabled action looks enabled. The logic templates no
longer carry a branch of their own. See [Hide or disable inaccessible actions](inaccessible_actions.md).

## Authorized data in overridden templates

For permission-filtered action/menu leaves, the library decides which actions a user may see before the leaf
renders. Render that supplied context rather than fetching or recomputing it. The bulk toolbar is filtered too: it
checks known immediate and higher ancestor gates before own permission (`cv_has_access`) and state
(`cv_action_enabled`); an earlier denial skips later hooks. Admission is evaluated once per configured action
and request, with no record checks during source rendering (see
[Which actions a user sees](bulk_actions.md#which-actions-a-user-sees)). A copied card template guards its selection
cell with `view.cv_bulk_buttons`, as the stock one does. The destination POST enforces permissions and admission.
Styling or hiding a bulk button grants no authority. Every request is checked on the server, whatever the page showed.

| Template | What it receives |
|---|---|
| List and card templates | Only the rows the view's queryset permits. Do not query the model again in the template. |
| Button leaves (`tags/button/action.html`, `tags/button/menu_item.html`) | Only actions the user may see. A denied action never reaches the leaf, and a disabled one arrives with `cv_disabled`. |
| Bulk leaf (`tags/button/bulk.html`) | Only admitted bulk destinations: known immediate and higher ancestor gates precede own permission and state; an earlier denial skips later hooks. No record checks during source rendering; destination POST owns authorization and admission. |
| `crud_views/view_delete.content.html`, `snippets/delete/related_objects.html` | Every delete page has independent `has_protected_objects`; omit the whole form while true. Detailed context has selected `protected_objects` and `related_objects`, independent full `related_summary` and `delete_preview_truncated`; these are absent when previews are off. |
| `crud_views/snippets/delete/protected_objects.html` | Independent body inside the shared alert frame, consuming caller-context `items` with model instance `obj` and always `url=None`. Render escaped plain text; model fields use `item.obj.field`. |
| `crud_views/view_guardian_manage.html` | Shared `manage_*` cards, including each `manage_views` row's `guardian_policy` and `manage_guardian.get_objects_for_user`; legacy dictionaries remain available. See [manage contracts](#structured-manage-contracts). |
| Formset templates | The editor's rows and choices, only on a page or row request the user passed the editor's gates for. |

The blocked-deletion notice is the one place where the list and the state differ. Decide whether to show the notice
from the flag and list the filtered labels, so the notice stays when every label is hidden:

```django
{% load crud_views i18n %}
{% if delete_preview_truncated %}
    {% cv_alert "warning" text=_("This preview is shortened. Additional objects are not shown.") %}
{% endif %}
{% if has_protected_objects %}
    {% if protected_objects %}
        {% with items=protected_objects %}
            {% cv_alert "error" heading=_("Deletion is blocked by protected relationships:") body_template="crud_views/snippets/delete/protected_objects.html" %}
        {% endwith %}
    {% else %}
        {% cv_alert "error" heading=_("Deletion is blocked by protected relationships") text=_("Other objects still reference this one; remove or reassign them before deleting it.") %}
    {% endif %}
{% endif %}
{% if related_summary %}
    {% if delete_preview_incomplete %}
        {% cv_alert "warning" heading=_("Some related objects that will also be deleted (partial counts):") items=related_summary_items %}
    {% else %}
        {% cv_alert "warning" heading=_("The following related objects will also be deleted:") items=related_summary_items %}
    {% endif %}
{% endif %}
{% if related_objects %}
    {% with items=related_objects %}
        {% cv_alert "warning" heading=_("Details about the related objects to be deleted:") body_template="crud_views/snippets/delete/related_objects_tree.html" %}
    {% endwith %}
{% endif %}
```

The protected body explicitly enables autoescape for labels. Do not pass these dictionaries through generic alert
`items=` normalization. The shared frame still owns heading, icon, role and dismissal. Protected URLs are always
`None`; existing `if item.url`/`else` bodies remain compatible and take the text branch. Selected cascade links keep
ordinary full-page navigation from a delete modal and their existing hook behavior; actual requests enforce access.
See [cascade linking and preview cost](delete_view.md#linking-related-objects).
Wrap the include of this snippet in
`{% if related_summary or has_protected_objects or related_objects or delete_preview_truncated %}`.
Keep summary and detail guards independent: a selected solo root renders even with an empty summary, and the root
counts toward the shared limit. Root alone at limit one is exact-at-cap; root plus a visible child overflows.
Application-redacted summaries do not suppress selected details; empty details omit their heading and list.
The shortening notice appears once above the lists on actual visible overflow; preserve the separate incomplete
warning in the content template. A copy that tests `protected_objects` instead loses the notice
for a user who may view none of the protected objects. The flag is present even with previews disabled. Render the
confirmation form only inside `{% if not has_protected_objects %}` (and retain the custom-protection branch); this
also removes the form-contained cancel control. A copied alert leaf must render `alert.text` or
`alert.body_template` as well as heading/items to show the generic sentence. See
[Protected objects](delete_view.md#protected-objects).

<a id="object-navbar-templates"></a>

## ViewSet Navigation templates

The opt-in [ViewSet Navigation](navbar.md) feature adds three independently overridable templates, all receiving the same
lazy `cv_navbar` value. Override them using the normal loader order above. Class-only customization uses
the six ordinary [navbar class keys and defaults](buttons.md#viewset-navigation-classes), with no template copy.

| Template | Purpose |
|---|---|
| `crud_views/tags/navbar.html` | Default layout B wrapper: identity above links. |
| `crud_views/tags/navbar_identity.html` | Plain, unlinked owner caption and header icon. |
| `crud_views/tags/navbar_items.html` | Translated named navigation landmark, wrapping list and ordinary anchors. |

The stable [context fields](templates.md#viewset-navigation-context) are already resolved and access/state filtered.
Preserve each template's independent empty guard (including no whitespace), escaping and visible labels.
Keep active links clickable with `aria-current="true"`, decorative icons and visible keyboard focus.
Wrap long captions/labels without horizontal page scrolling, truncation or a collapsed menu. The stock
identity remains plain text above the ordinary view header. Themes may instead compose an
[owner-as-page-heading layout](navbar.md#owner-as-page-heading) using escaped `cv_navbar.label`, the existing
icon renderer and `cv_navbar_items`. Retain the view title/subtitle, actions and extension blocks, including
an ordinary header when navigation is absent. The theme owns the heading hierarchy and its integration
with global `CRUD_VIEWS_HEADER_LEVEL` policy; no heading inference or duplicate-title suppression is supplied.
Split placement remains valid because the items leaf supplies its own translated accessible name,
independent of the identity element.

`NavBar(template=...)` selects only the full `cv_navbar` wrapper for that declaration. The stock wrapper
composes `cv_navbar_identity` and `cv_navbar_items` from the `crud_views` tag library. Each component resolves
its corresponding leaf under the current theme path using normal template-loader precedence and preserves
the full caller context/request and same lazy value. Components ignore the per-bar wrapper, including when
called from a custom wrapper. Direct partial includes keep their selected public paths and normal loader
behavior. See [independent and split placement](navbar.md#split-placement). Layout A is an application
[wrapper example](navbar.md#global-wrapper), not an additional package layout setting.

### Navbar class registration

Add these entries to your theme's `AppConfig.ready()` registration:

```python
def ready(self):
    from crud_views.lib.button_classes import register_button_classes

    register_button_classes(
        {
            "navbar:nav": "nav nav-tabs flex-wrap gap-1",
            "navbar:link": "nav-link d-flex flex-wrap align-items-center mw-100 text-break gap-2",
            "navbar:link-active": "active",
        }
    )
```

`navbar:nav` styles the `ul` within the navigation landmark. This recipe selects tabs and spacing; `d-flex` makes the link gap effective, and `flex-wrap` allows its contents to wrap.
The links remain ordinary page links, with clickable active anchors and `aria-current="true"` independent
of classes. `navbar:wrapper`, `navbar:identity` and `navbar:item` retain their defaults unless separately
overridden. Wrapper/identity keys apply only when those stock leaves render, not to a theme's custom owner
heading markup. All six keys are ordinary registry entries without label-mode variants.

`CRUD_VIEWS_BUTTON_CLASSES` wins per key over these theme registrations. `None` or `""` clears that key's
class contribution, including active styling, without restoring its default or changing link semantics.
These are suggested consumer values, not already-shipped Tabler code or a promise of pixel-identical output.
Validate spacing, wrapping and keyboard focus in your own theme. No additional settings or per-bar leaf
configuration are needed.

### Breadcrumb class registration

The stock breadcrumb uses these three ordinary class keys, next to the navbar keys:

| Key | Default |
|---|---|
| `breadcrumb:list` | `breadcrumb` |
| `breadcrumb:item` | `breadcrumb-item` |
| `breadcrumb:item-active` | `active` |

`breadcrumb:list` applies to the `ol`, `breadcrumb:item` to each `li`, and `breadcrumb:item-active`
only to the final item. Add this to your theme's `AppConfig.ready()`:

```python
def ready(self):
    from crud_views.lib.button_classes import register_button_classes

    register_button_classes({"breadcrumb:list": "breadcrumb my-0"})
```

Defaults yield to theme registrations, then `CRUD_VIEWS_BUTTON_CLASSES` wins per key.
`None`, `""` or another non-string value clears that contribution. Current-page semantics
(`aria-current="page"`) do not depend on active classes. Item content, links and the nav label
are unchanged. See [breadcrumb classes](buttons.md#breadcrumb-classes) for the registry contract.

## Structured manage contracts

Core `crud_views/view_manage.html` owns the shared page; Guardian's
`crud_views/view_guardian_manage.html` extends it. The [manage reference](manage.md) explains the visible
semantics. This inventory is the public theme surface before the 1.0 freeze, including the default-off
[Access check](manage.md#access-check) card and [cv_access](manage.md#cv_access) command (#370).
[The delivered `cv_manage_view` command](manage.md#cv_manage_view) (#371) provides catalogue, configuration
inspection and generated schema output through these same configured builders.

### Manage blocks

Each block replaces its whole card/strip at the stated position. Existing overrides keep their own markup;
they do not acquire actor/superuser enhancements until migrated. `cv_content` remains the enclosing page block.

| Block | Position and prepared context |
|---|---|
| `manage_checks` | Main-column issues from `manage_checks` |
| `permission_holders` | Main Permissions card from `manage_permissions` |
| `manage_access_trace` | Main Access check card below Permissions and above Views, only when `manage_access_trace` is not `None` |
| `manage_views` | Main Views card from `manage_views` |
| `manage_presentation` | Main collapsed Presentation from `manage_presentation` |
| `manage_checks_clean` | Side-column clean strip from `manage_checks` |
| `manage_viewset` | Side ViewSet card from `manage_facts` |
| `manage_hierarchy` | Side Hierarchy card from `manage_hierarchy` |
| `manage_urls` | Side URL names card from `manage_routes` |
| `ancestor_policy` | Side Ancestor policy from `manage_ancestor_policy`; anchor `cv-ancestor-policy` |
| `guardian_config` | Side Guardian card from `manage_guardian`, when present |

Keep both checks blocks when relocating checks: failures and clean results occupy different columns.

### Prepared manage context

Strings are plain data for Django autoescaping, not trusted HTML. Do not mark labels, class representations,
check messages or route text safe. Keep visibility policy intact, including omitting user names when disabled.

| Context key | Shape |
|---|---|
| `manage_permissions` | Dict: `columns`, `actor`, `groups`, `users`, `users_overflow`, `show_users`, `superusers` |
| `manage_access_trace` | `None` with tracing disabled; enabled mapping described below, shared by core and Guardian |
| `manage_views` | Ordered list of view dicts: `key`, `class_path`, `route_name`, `route`, `route_error`, `requirement`, `permission`, `parent_requirement`, `requirement_metadata_error`, `guardian_policy`, `sections`; Guardian also adds `parent_only_requirement` |
| `manage_checks` | Dict: `count`, `messages`; each message has `id`, `severity`, `message`, `hint` |
| `manage_facts` | Ordered list of field rows: `key`, `value`, `source`, `is_default`; the icon row also has `icon` |
| `manage_hierarchy` | Dict: `parents`, `children`, `route_error`; entries have `name`, `model`, `resource`, `route_name`, `route`, `route_error`, `url` (links upwards only) |
| `manage_routes` | Ordered list of `key`, `name`, `route`, `route_error` dicts |
| `manage_ancestor_policy` | Dict: `as_ancestor`, `requests`; the same structure as the legacy ancestor key below |
| `manage_presentation` | Dict: `sections`, `set_count`, `default_count`; section dicts have `key`, `label`, `entries`, `default_count` |
| `manage_guardian` | Guardian-only dict: `get_objects_for_user` with `policy`, `accept_global_perms`, `use_groups` |
| `manage_docs_base_url` | One URL string, supplied by the manage class attribute, for every help link |

Permission columns have `key`, `permission` (full Django string) and `codename`. Actor/holder rows have `id`,
`label`, `member_count`, `cells`; cells have `key`, `model` (boolean), `object_count` (integer or `None`).
`superusers` has `count` and `names`; users are split at 20 rows. Core object counts are `None`.
Guardian actor counts use strict effective access, while direct holder counts use configured grant tables.
The actor defaults to the viewer. Only a successful this-ViewSet trace selection replaces it with the supplied
user's row, marked `(checked below)`; path mode, invalid submissions and disabled tracing retain `(you)`.
The selected user never replaces `request.user`, the session or the holder rows. Guardian inherits this adapter
and uses its own `get_manage_actor_row` override, preserving strict counts independently of endpoint fallback.

View sections have `key`, `label`, `entries`, `default_count`; ordinary entries have `key`, `value`, `source`,
`is_default`, `unknown`. Configuration source and default classification are separate. Presentation rows use
the field-row shape, with button-specific metadata for context-button entries. Explicit empty `extends` keeps
its effective setting fallback and an additional `declared_value` of `"''"`. Normal ViewSet constructor keys
are recorded before validators infer defaults. Pydantic `model_construct` bypasses that record and is unsupported
for declaration provenance; this is not a general guarantee about other Pydantic construction paths.

### Manage identity fields

`manage_facts` has eleven shared rows, plus three rows only for Resources. Every row retains the shape above;
the Resource branch adds no context key or block. The backing `model` row contains the dotted Resource class
and is labeled Resource. Model and Guardian facts retain their existing eleven fields.

| Field | Scope | Meaning |
|---|---|---|
| `name` | shared | ViewSet registration name |
| `prefix` | shared | Relative URL prefix |
| `pk` | shared | Effective URL PK pattern |
| `pk_name` | shared | URL PK keyword |
| `app` | shared | ViewSet URL namespace |
| `model` | shared | Dotted model or Resource class |
| `parent` | shared | Declared parent configuration |
| `verbose_name` | shared | Effective singular name |
| `verbose_name_plural` | shared | Effective plural name |
| `ordering` | shared | Effective ordering |
| `icon_header` | shared | Icon name/value plus the extra `icon` rendering value |
| `app_label` | Resource only | Resource metadata namespace, distinct from URL namespace `app` |
| `pk_field` | Resource only | Resource metadata field used as the item identifier |
| `pk_type` | Resource only | Resource metadata PK converter/pattern, distinct from the effective URL `pk` |

The three Resource-only rows have source `Resource metadata` and `is_default=True`. Effective names, ordering
and inferred PK use that source too when inherited from Resource metadata. Constructor overrides retain the
existing set/default classification; metadata is not inferred by loading a sample item.

### Manage Presentation fields

The same four sections exist for model, Guardian and Resource ViewSets. Section and entry shapes stay as above.

| Section | Entries |
|---|---|
| `context-buttons` | Declared button projections; an empty list produces the existing `context_buttons` row with `empty_buttons=True` |
| `templates-and-actions` | `extends`, `inaccessible_actions`, `context_actions_inline`, `list_actions_inline`, `card_actions_inline` |
| `label-modes` | `context_actions_label_mode`, `list_actions_label_mode`, `form_actions_label_mode` |
| `other` | `manage_view_class`; Resources only also add `resource_permissions` |

The Other section has one entry for model/Guardian ViewSets, two for Resources. The Resource mapping uses the
ordinary field-row shape and records constructor provenance: omitted `None` is default, explicit `None`/`{}`
is set, and populated mappings retain their displayed value. It introduces no new section or alias.
Permission cells keep the `model` boolean and `object_count=None` for Resources; the Resource badge changes
the label, not the cell schema or trace provider. The matrix reads the explicit mapping through `viewset.permissions`.

### Access trace mapping

The enabled context always contains the eight base fields below. The web adapter adds the optional `error_field`
only for user/path validation failures. Data remains escaped text; exception messages are deliberately disclosed
by this opt-in feature. The direct builder returns only the base fields for valid inputs, using the supplied
username; the web adapter preserves the user's typed selector.

| Field | Meaning |
|---|---|
| `mode` | `viewset` or `path` for a valid selection; raw/empty mode before validation. |
| `user_input` | Typed username/PK selector; the direct builder uses the supplied user's username. |
| `pk_input` | Optional object PK, or empty string. |
| `path_input` | Typed path/full URL, or empty string. |
| `error` | Validation/unknown-user message, or `None`. |
| `actor` | Selected user identity: string `pk`, string `username`, boolean `active` and `anonymous`; `None` before a valid selection. |
| `rows` | All registered view rows in ViewSet mode; empty otherwise. |
| `trace` | Version-1 scalar trace dictionary in path mode; `None` otherwise. |
| `error_field` | Optional web-adapter field: `user` for an empty/unknown selector, or `path` for an empty/invalid path. It is absent before submission, on valid input, for invalid-mode errors, and from the direct builder. Use it with `mode` to associate `error` with the submitted form's input. |

### Access trace rows

| Field | Meaning |
|---|---|
| `key` | Registered view key, including backend-only and POST-only views. |
| `path` | Reversed path using supplied parent coordinates and optional own PK, or `None`. |
| `instruction` | `needs an object pk`, `use the path field`, or `None` when a trace exists. |
| `trace` | Version-1 scalar trace dictionary, or `None` when coordinates cannot be supplied. |

There is no per-row HTTP-method selector. Parent coordinates come from the hosting URL in web mode;
extra contributed arguments require the path form. See [trace limits](manage.md#diagnostic-limits).

### Request-free manage builders

Every method below takes explicit `(viewset, user)` and does not read `self.request`:

| Method | Result |
|---|---|
| `get_manage_actor_row` | The supplied actor row |
| `get_manage_permissions` | Permission matrix |
| `get_manage_access_trace` | Explicit-user path or ViewSet trace mapping; keyword-only `mode`, `object_pk=None`, `path=None`, `route_kwargs=None` |
| `get_manage_views` | View inventory and requirement metadata |
| `get_manage_checks` | Scoped check results |
| `get_manage_facts` | Identity rows |
| `get_manage_hierarchy` | Hierarchy; optional keyword-only `route_kwargs=None` supplies current URL coordinates |
| `get_manage_routes` | Generated relative routes |
| `get_manage_ancestor_policy` | Ancestor configuration |
| `get_manage_presentation` | Shared presentation configuration |
| `get_manage_guardian` | Guardian-only helper policy |

The trace builder's full signature is
`(self, viewset, user, *, mode, object_pk=None, path=None, route_kwargs=None)`.
Call it on a manage instance without `request`, supplying a resolved user, `mode="path"` with `path`, or
`mode="viewset"` with optional object PK and parent route kwargs. It delegates actual authorization to
`crud_views.lib.access_trace.trace_access(path, user)` and returns the scalar `AccessTrace.to_dict()` projection;
`resolve_trace_user(identifier)` selects fresh users. `AccessTrace` and `AccessStep` and their complete
[version-1 fields](manage.md#version-1-document) are public. The request adapter, recorder observations,
queryset captures and runner helpers are internal implementation details, not theme APIs.

Configuration/matrix builders describe policy; the trace builder runs the bounded diagnostic gates. None
authorizes the hosting request. The web adapter remains responsible for admission,
active-account/group/mode checks and actual ancestor authorization. Auth-reading builders use the **supplied**
ViewSet's registered manage class for the existing nested database/auth guard before diagnostic reads. If that
class is absent, they raise the fixed exception before any diagnostic query:
`ImproperlyConfigured("Manage diagnostics require a registered manage view")`. A deliberately incomplete
registration is an actual absence example. `manage_views_enabled="no"` still registers both model and Resource
AutoManageView/URLs and controls availability/context actions. Pure configuration/route projections have no
auth-read dependency. View metadata that needs permission maps, and Guardian's enriched inventory, also use
the auth guard. Pass `route_kwargs` explicitly for hierarchy links instead of inventing an object or request.
For traces, pass those coordinates explicitly to the trace builder too. It does not enforce the web opt-in setting
or host admission itself, matching the always-available command; callers own their exposure policy.

### Configuration export customization

The [configuration command](manage.md#cv_manage_view) uses the registered manage class selected by
`manage_view_class` (or the core/Guardian global setting). Preserve `super()` and its complete rows to retain
bounded `_export` metadata. For example, put this class in `myapp/manage.py`:

<!-- cv-manage-export-recipe -->
```python
from crud_views.lib.views import ManageView


class ProjectManageView(ManageView):
    def get_manage_facts(self, viewset, user):
        rows = super().get_manage_facts(viewset, user)
        rows.append(self._manage_field(viewset, "project_note", "Supported by the project team"))
        return rows
```

Select `manage_view_class="myapp.manage.ProjectManageView"` when constructing the ViewSet, before automatic
registration. For Guardian, subclass `GuardianManageView` to retain its policy/count builders. Then
`python manage.py cv_manage_view author --as-json` includes the additional complete fact. The helper follows
page/export mode; prefer it to parsing display text or recreating metadata.

The command enters `manage.manage_export()` on one instance. Previous mode is restored on success and exception,
including nested calls; the class and ordinary page dictionaries remain unchanged. A request-free caller can use
the same context around existing builders. Permissions accepts `user=None` for no actor; the trace builder still
requires its explicit actor and is not called by configuration export.

Full replacements keep ordinary row `key`, `value`, `source`, `is_default` and section-specific fields. Export mode
additionally supplies `_export` with `value` (complete value record), `source` (source record) and `declared_value`
(null or complete declaration record). Its plain mapping shape is:

```json
{
  "value": {"kind": "native", "value": "complete text", "python_type": null, "normalizations": []},
  "source": {"code": "set", "setting": null, "declaring_class": null},
  "declared_value": null
}
```

Shipped helpers also use equivalent typed records internally. Their Python names/imports are not an SDK;
the [versioned JSON/schema](manage.md#versioned-configuration-contract) defines the consumer contract. Keep raw
values and provenance together during collection. Replacements must satisfy the complete section shape, including
machine check levels/severity or Guardian policy metadata where applicable.

Legacy replacements without full metadata retain their ordinary page behavior, but the affected export section
becomes unavailable (`status="error"`, `output_validation_failed`), preserving other sections. The adapter never
reconstructs complete values from shortened display strings. Static helpers
`_manage_view_entry(view, name, value, declarations, unknown, missing)` and `_manage_check_messages(messages)`
retain their signatures and ordinary shapes. Export uses shipped metadata-aware workers only when those helpers
are unchanged; legacy replacements still receive their original arguments, and missing metadata makes only their
affected section unavailable. Public `super()` builder overrides preserve participation.

### Requirement descriptions

The public `CrudView.cv_get_requirement()` classmethod returns a small dictionary:

```python
{"kind": "permission", "value": "change", "ancestor_applies": True}
```

`kind` is `permission`, `group`, `none` or `custom`. `value` is a permission-map key for `permission`, a group
name for `group`, and `None` for `none`/`custom`. `ancestor_applies` says whether the ancestor policy contributes
to the description; it is not an opt-out from enforcement. The manage page derives the parent badge from
the policy rather than duplicating it in this method. This describes configuration, not a user's access result.

Shipped owning gates describe themselves. If a project overrides `has_permission()`, override
`cv_get_requirement()` alongside it to describe the actual gate; otherwise it is reported as custom. Arbitrary
project `dispatch()`/`get_object()` changes cannot be inferred from metadata. Use the separate bounded trace
for observed access; changing the requirement description does not grant access.

### Shared access trace partial

Both the path result and expanded ViewSet rows include `crud_views/includes/access_trace.html` with `trace`
set to a version-1 dictionary. It also accepts `step` for a plan/step facts row or `result` for a status badge;
nonempty `result` takes precedence, then `step`, then the full `trace`. Pass only the relevant input using
Django's `only` include option. `unavailable` reuses the `manage:trace-not-evaluated` class.
Core and Guardian use the same partial and `manage_access_trace` block. Override
the shared partial rather than copying Guardian's page; for example, a theme-owned minimal textual projection
can use this template at that path (theme CSS supplies the class):

```django
{% if result %}
  <span class="theme-trace-result">{{ result }}</span>
{% elif step %}
  <span>{{ step.n }} {{ step.kind }} {{ step.result }} {{ step.message }}</span>
  {% if step.exception %}<span>{{ step.exception.class }}: {{ step.exception.message }}</span>{% endif %}
{% else %}
<section class="theme-access-trace">
  <p>{{ trace.path }} — {{ trace.outcome }}</p>
  {% for step in trace.steps %}
    <p>{{ step.n }}. {{ step.kind }}: {{ step.result }} {{ step.message }}
      {% if step.exception %}{{ step.exception.class }}: {{ step.exception.message }}{% endif %}
    </p>
  {% endfor %}
  {% for limitation in trace.untraced %}<p>{{ limitation }}</p>{% endfor %}
</section>
{% endif %}
```

For the full stock presentation, retain planned/reached provenance, deciding step, counts and limitations from
the shared partial. Whole-card overrides own both GET forms and their feedback; preserve the enabled/disabled
guard, labels, help link, escaping and actor/viewer separation. Do not call permission gates from templates.

### Legacy manage context and includes

The following keys remain for existing overrides. Stock templates do not evaluate the lazy legacy getters.
Overriding `get_view_data()` or `get_permission_holders()` affects only the old keys, not the new card builders.

| Context key | Preserved shape and evaluation |
|---|---|
| `cv` | ViewSet instance |
| `data` | Lazy list of `viewset` (key), `django` (permission string), `has_permission` rows |
| `views` | Lazy ordered mapping keyed by view key, containing `base`, `templates`, `icons` mappings; Guardian adds `base.guardian_mixin` and `guardian_policy` |
| `permission_holders` | Lazy list of `group`, `permission`, `has_model_perm`, `object_count`, `users` dicts; legacy Guardian counts still use generic `GroupObjectPermission` |
| `show_users` | Existing boolean setting value |
| `ancestor_policy` | Dict: `as_ancestor` has `provider`, `effective_provider`, `accept_global_perms`; `requests` is `None` at top level, otherwise `cascade`, `read`, `write` declared/effective dicts and exact `actions` pairs |
| `guardian_config` | Guardian-only dict: `parent_viewset` (description or `None`), `ancestor_policy` (`provider`, `accept_global_perms`), `get_objects_for_user` (strict helper policy) |

Legacy `views.<key>.guardian_policy` retains `global_fallback_applicable`, `cv_guardian_accept_global_perms`
(`None` if inapplicable) and `effective_policy`. New rows instead use `guardian_policy.applicable`,
`accept_global_perms`, `effective_policy`, `tooltip`. The removed ViewSet-level
`guardian_config.cv_guardian_accept_global_perms` is not restored.

The legacy `crud_views/snippets/guardian/config_table.html` remains unchanged for explicit project includes,
fed by the preserved `guardian_config` shape. This compatibility example is for an existing override;
new themes should use the prepared cards:

```django
{% extends "crud_views/view_guardian_manage.html" %}
{% block guardian_config %}
    <div class="table-responsive">
        {% include "crud_views/snippets/guardian/config_table.html" %}
    </div>
{% endblock guardian_config %}
```

Manage additions require no optional app in core. Guardian behavior remains in its extension. Review the
[paired migration](../migrating-1.0.md#structured-manage-cards) when replacing complete cards or copying markup.

### Manage class registration

Use the existing registry in your theme's `AppConfig.ready()`. These example class names are supplied by the
theme's own CSS; all unmentioned keys retain their defaults:

```python
def ready(self):
    from crud_views.lib.button_classes import register_button_classes

    register_button_classes({"manage:help": "theme-help", "manage:row-default": "theme-default"})
```

All twenty keys are inventoried with exact defaults in [Buttons](buttons.md#the-class-table): `manage:badge-model`,
`manage:badge-resource`,
`manage:badge-objects`, `manage:badge-permission`, `manage:badge-group`, `manage:badge-policy-global`,
`manage:badge-policy-strict`, `manage:badge-policy-na`, `manage:row-default`, `manage:help`,
`manage:trace-allowed`, `manage:trace-denied`, `manage:trace-not-found`, `manage:trace-login-redirect`,
`manage:trace-error`, `manage:trace-no-such-route`, `manage:trace-passed`, `manage:trace-skipped`,
`manage:trace-not-reached`, `manage:trace-not-evaluated`.
Project `CRUD_VIEWS_BUTTON_CLASSES` entries override theme registrations per key; `""` or `None` clears classes.
`manage:badge-resource` defaults to `badge bg-info text-dark`. It labels explicitly mapped Django permissions
across Resource actor/group/user/overflow cells, never per-item grants. Empty class overrides retain the label;
model/Guardian badges and trace provider names remain unchanged. See the [canonical class inventory](buttons.md#the-class-table) for the current core and workflow totals.
Replacing the default-row class also replaces its CSS muting without affecting the switch's data markers.

Retain the [external manage assets](javascript.md#manage-defaults) through the existing asset loader.
`data-cv-manage` scopes the page; one `data-cv-show-defaults` control in `data-cv-defaults-control` handles both
Views and Presentation. `data-cv-config-row`, `data-cv-default-row`, `data-cv-section` and
`data-cv-default-count` connect rows and server-translated hidden counts. Start with all rows visible and hide
the control until initialization succeeds. `data-cv-manage-help` identifies documentation links;
`data-cv-tooltip` delegates badge tooltip behavior to the existing adapter. No JS persistence or inline assets
are introduced, and native disclosures work without JavaScript.

German translation sources are `src/crud_views/locale/de/LC_MESSAGES/django.po` and
`src/crud_views_guardian/locale/de/LC_MESSAGES/django.po`. Keep both catalogs in translation verification when
changing shared or Guardian-only diagnostics copy. This inventory names their ownership; browser/translation
acceptance must verify the rendered locale rather than infer it from a catalog filename.
