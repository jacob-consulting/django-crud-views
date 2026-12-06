# Icons

django-crud-views refers to every icon it renders by a **semantic name** (`detail`, `delete`, `filter`, ...), never by a
library class. What a name looks like comes from a layered table (package defaults, then theme, then your settings), and
how an icon becomes HTML is decided by a renderer registered per **library prefix**. Everything renders through one
template tag, `{% cv_icon %}`.

The public module is `crud_views.lib.icons`.

!!! example "Try it live"
    The [Label Modes & Icons example](https://django-crud-views-demo.onrender.com/label-modes/gadget/) in the live demo
    shows the default action icons in every label mode — log in as `alice` / `alice`. See
    [Live demo](../getting_started/demo.md) for data resets and wake-up time.
    The [Theme example](https://django-crud-views-demo.onrender.com/theming/) points to how a theme restyles them.

## Public theme API

These declarations are stable under the [API stability policy](../development/stability.md).

**Icons (stable)** — `crud_views.lib.icons`:
`Icon`, `BOOTSTRAP_ICONS`, `register_icons`, `register_icon_library`,
`get_icons`, `get_libraries`, `resolve_icon`, `get_icon_renderer`.

## Icon values

Wherever the package accepts an icon (`cv_icon_action`, `cv_icon_header`, `ViewSet(icon_header=...)`, the `icon` of an
object detail group, the `CRUD_VIEWS_ICONS` table) the value is a string in one of three forms. They are tried in this
order:

1. **Semantic name** - no colon and present in the resolved icon table (`"detail"`, `"person"`). The table value is
   looked up and then read as either a `prefix:name` value or, when it has no colon, a raw CSS class. Only one lookup
   step is made: a table entry pointing to
   another semantic name is not followed (system check `crud_views.W357` flags it).
2. **`prefix:name`** - `prefix` is looked up in the library registry and its renderer receives `name`
   (`far:eye`, `bi:person`, `xy:rocket`).
3. **Raw CSS class** - anything else without a colon (`"fa-solid fa-truck"`) renders as `<i class="...">`.

Once an icon value is resolved, an empty, whitespace-only or `None` value renders nothing; surrounding whitespace
is ignored. The same holds for a table value, so `CRUD_VIEWS_ICONS = {"field-marker": None}` (or `""`) switches that
icon off. A view's `cv_icon_header=None` first inherits its ViewSet icon, as described below. Any other non-string
value renders nothing and is reported by `crud_views.E356`.

!!! warning "Colons and raw classes"
    A value containing a colon is always read as `prefix:name`. A raw CSS class that contains a colon (for example a
    Tailwind variant such as `hover:text-red-500`) therefore does not work as a raw class: the part before the colon
    is taken as a library prefix. This also applies to a `CRUD_VIEWS_ICONS` value, so `"x": "hover:text-red-500"` does
    not work either. The only route is a registered library, for example
    `{"tw": {"renderer": "font", "class": "{name}"}}` used as `tw:hover:text-red-500`, or a custom renderer. A value
    with an unknown prefix renders nothing, and the system checks `crud_views.W352` / `crud_views.W353` warn about it.

Icons are rendered with `aria-hidden="true"`; labels are provided as visually hidden text where needed.

## View header icons

Import the readable constants with `from crud_views.lib.icons import Icon`. They are plain primitive values:
`Icon.VIEWSET_DEFAULT is None` and `Icon.NONE == ""`. On `cv_icon_header`, the view value wins whenever it is not
`None`; only `None` falls back to `view.cv_viewset.icon_header`. This selection applies to page headers and
supported modal/theme headers using the shared header API.

| `cv_icon_header` | Behavior |
|---|---|
| Omitted (default) | Inherit the ViewSet header icon |
| `None` | Inherit the ViewSet header icon |
| `Icon.VIEWSET_DEFAULT` | Inherit the ViewSet header icon (literally `None`) |
| `""` | Suppress the header icon |
| `Icon.NONE` | Suppress the header icon (literally `""`) |
| Explicit icon, e.g. `"bi:person"` | Override the ViewSet header icon |

All five explicit forms are supported on a view:

```python
cv_icon_header = Icon.VIEWSET_DEFAULT  # Inherit the ViewSet icon.
cv_icon_header = None  # Same behavior; existing default preserved.

cv_icon_header = Icon.NONE  # Explicitly suppress the header icon.
cv_icon_header = ""  # Same behavior; this literal changes meaning.

cv_icon_header = "bi:person"  # Explicit per-view icon override.
```

Explicit values retain all [supported icon formats](#icon-values): semantic names such as `"detail"`, registered
prefix values such as `"bi:person"`, and raw CSS classes such as `"fa-solid fa-truck"`.
`Icon.VIEWSET_DEFAULT` means inheritance only on `cv_icon_header`. In object-detail group icons and the general
icon registry, `None` still means no icon; neither context gains inheritance behavior.

### Custom header suppression recipe

Given the application's existing `cv_customer` ViewSet, keep the custom header content and suppress its inherited
icon explicitly:

```python
from crud_views.lib.icons import Icon
from crud_views_object_detail.lib import ObjectDetailViewPermissionRequired


class CustomerDetailView(ObjectDetailViewPermissionRequired):
    cv_viewset = cv_customer  # Existing application ViewSet.
    cv_property_display = [{"title": "Customer", "properties": ["name"]}]
    cv_header_template = "sales/customer_header.html"
    cv_icon_header = Icon.NONE  # Custom header contains an avatar; no inherited icon.
```

The template `sales/customer_header.html` supplies the visible content, for example an avatar beside
`{{ object.name }}`. Configuring `cv_header_template` or `cv_header_template_code` alone keeps normal icon
inheritance; custom content and icon selection are independent. Use `Icon.VIEWSET_DEFAULT` (or `None`) to keep
the inherited icon alongside that content. See [snippet variables](templates.md#snippet-variables) and the
[page title recipe](templates.md#page-title-recipe).

### Dynamic header icon decisions

For request/object-dependent decisions, the existing method override remains supported. Returning `None` from
the getter suppresses the resolved icon; it does not trigger the attribute's ViewSet fallback:

```python
def cv_get_header_icon(self):
    return None  # Existing supported way to suppress the icon dynamically.
```

## Default table

The defaults use free Font Awesome 6 only (the `far` and `fas` prefixes). Load Font Awesome in your base template
yourself.

| Name | Default | Used for |
|---|---|---|
| `list` | `far:rectangle-list` | list view action |
| `card` | `fas:rectangle-list` | card list view action |
| `detail` | `far:eye` | detail view action |
| `create` | `far:square-plus` | create view action |
| `update` | `far:pen-to-square` | update view action |
| `delete` | `far:trash-can` | delete view action |
| `order-up` | `far:circle-up` | ordered view, move up |
| `order-down` | `far:circle-down` | ordered view, move down |
| `manage` | `fas:gear` | manage view action and header |
| `workflow` | `fas:diagram-project` | workflow view action and header |
| `actions-menu` | `fas:ellipsis` | toggle of the [action menu](action_menus.md) |
| `filter` | `fas:filter` | filter button, panel closed |
| `filter-close` | `fas:filter-circle-xmark` | filter button, panel open |
| `save` | `far:floppy-disk` | [form](#form-buttons) submit button |
| `cancel` | `fas:xmark` | [form](#form-buttons) cancel button |
| `filter-reset` | `fas:rotate-left` | [form](#form-buttons) filter reset button (not the `filter-close` panel toggle) |
| `language` | `fas:language` | language selector |
| `sort-asc` / `sort-desc` | `fas:arrow-up-short-wide` / `fas:arrow-down-wide-short` | card list ordering |
| `table-sort-asc` / `table-sort-desc` | `fas:angles-up` / `fas:angles-down` | sortable table headers |
| `page-previous` / `page-next` | `fas:chevron-left` / `fas:chevron-right` | table and card list [pagination](list_view.md#pagination) |
| `formset-up` / `formset-down` | `fas:caret-up` / `fas:caret-down` | formset row controls |
| `formset-add` / `formset-delete` | `fas:plus` / `fas:square-xmark` | formset row controls |
| `field-marker` | `fas:angles-right` | no built-in consumer, available to project templates |
| `boolean-true` / `boolean-false` | `fas:circle-check` / `fas:circle-xmark` | boolean values in object detail |
| `property-detail` | `fas:circle-info` | object detail, card-rows layout |
| `text-icon` | `far:file-lines` | object detail, list-group-3col layout |
| `message-success` / `message-info` | `fas:circle-check` / `fas:circle-info` | [flash messages](messages.md) |
| `message-warning` / `message-error` | `fas:triangle-exclamation` / `fas:circle-exclamation` | [flash messages](messages.md) |
| `message-debug` | `fas:bug` | [flash messages](messages.md) |

The filter button renders both `filter` and `filter-close` and toggles which one is visible, so the icon reflects the
state of the filter panel (`filter` = closed, click to open; `filter-close` = open, click to close). On reload the
icon matches the panel state stored in the session.

## `CRUD_VIEWS_ICONS`

A dict of semantic name to icon value. It is merged per key over the package defaults (and over theme registrations),
so list only what you change or add:

```python
CRUD_VIEWS_ICONS = {
    "detail": "fas:magnifying-glass",  # override a default
    "person": "far:user",  # your own name, usable anywhere an icon value is accepted
}
```

```python
class AuthorDetailView(DetailViewPermissionRequired):
    cv_icon_action = "person"
```

Project entries always win. If a later release of the package introduces a name you already defined yourself, your
entry keeps winning; there is no conflict detection.

In templates use the tag, which resolves any icon value:

```html+django
{% load crud_views %}
{% cv_icon "detail" %}
{% cv_icon cv_icon_action css="me-2" %}
```

`css` adds extra classes (spacing, colour, size). The tag is also available as `{% load crud_views_object_detail %}`.

`get_icons()` and `get_libraries()` return the resolved, cached dicts. Do not mutate them.

## Libraries

A library maps a prefix to a renderer. `CRUD_VIEWS_ICON_LIBRARIES` is a dict of prefix to library config, merged per
prefix over the built-ins. The unit is the whole entry: a project entry for `far` replaces the built-in `far` config,
it is not merged field by field.

Built-in libraries:

| Prefix | Config |
|---|---|
| `far` | `{"renderer": "font", "class": "fa-regular fa-{name}"}` |
| `fas` | `{"renderer": "font", "class": "fa-solid fa-{name}"}` |
| `bi` | `{"renderer": "font", "class": "bi bi-{name}"}` |

### Font renderer

`"renderer": "font"` is the built-in CSS-class renderer. `class` is a format string with `{name}`; extra `css` classes
are appended: `far:eye` with `css="me-2"` renders `<i class="fa-regular fa-eye me-2" aria-hidden="true"></i>`. A
`class` that is missing or not a valid format string renders nothing (`crud_views.E354` reports it). Add more Font
Awesome styles or another font library as more entries:

```python
CRUD_VIEWS_ICON_LIBRARIES = {
    "fal": {"renderer": "font", "class": "fa-light fa-{name}"},
}
```

### Host placement

Some design systems draw an icon as a class on the element that holds it, painted by `::before`, with no markup inside
the element: `<a class="btn btn-icon-only icon-edit">`. A `font` library declares that with `placement: "host"`:

```python
CRUD_VIEWS_ICON_LIBRARIES = {
    "ui": {
        "renderer": "font",
        "class": "icon-{name}",  # the bare name class
        "placement": "host",  # default "element": an <i> inside the button
        "standalone": "icon {name_class}",  # default "{name_class}"
    },
}
CRUD_VIEWS_ICONS = {"update": "ui:edit", "create": "ui:plus"}
```

- **On a button** (context, list and card buttons, the "More actions" toggle, menu items, the filter toggle and
  [form buttons](#form-buttons)) the button gets the class and renders no icon element. Which class it gets comes
  from the button class table: the `context:icon-host`, `list:icon-host`, `card:icon-host`, `menu:icon-host` and
  `form:icon-host` slots, each `"{name_class}"` by default, where `{name_class}` is the formatted `class`. A theme that needs a base class next to the name class on
  one kind of host writes e.g. `"menu:icon-host": "link-icon {name_class}"`; `None` switches the icon off there. The
  mode markers (`btn-with-icon`, `btn-icon-only`) belong in the `location:variant:mode` keys
  ([Buttons](buttons.md#the-class-table)).
- **On headings and title buttons**, use the [heading projection](#heading-icons) to place host classes on the
  heading or its title-bearing button, or render one child icon for element libraries.
- **Standalone sites** (`{% cv_icon %}`: alerts, pagination, formset controls, table sort, ...) render the
  icon is a standalone element. `standalone` is a format string with `{name_class}`; it gives the classes of that
  element.

```html
<!-- context button, icon mode: hidden label and title as for any icon-only button -->
<a href="..." class="btn btn-icon-only icon-edit" title="Edit" data-cv-tooltip="context" cv-key="update"><span class="visually-hidden">Edit</span></a>
<!-- card button, both mode -->
<a href="..." class="btn btn-with-icon icon-plus" cv-key="create"><span>New item</span></a>
<!-- standalone -->
<i class="icon icon-check me-2" aria-hidden="true"></i>
```

Placement is decided per icon: on the same page a `fas:` icon or a raw class still renders inline. A button in `label`
mode shows no icon either way. The filter toggle shows its two icons, `filter` and `filter-close`, only in its
icon-bearing modes (`"icon"` and `"both"`). It uses host placement only when both resolve to usable host classes at
`context`; it then carries `data-cv-filter-icon-open` / `data-cv-filter-icon-close` and `list.filter.js` swaps the
two classes on the button ([JavaScript](javascript.md#the-filter-toggle-contract)). A mixed pair, or
`context:icon-host` switched off, renders the two icons as standalone elements instead. In `"label"` mode it renders
no host classes, no icon elements and no icon-swap attributes ([The filter toggle](context_buttons.md#the-filter-toggle)).

For your own templates, `{% cv_icon_class value location %}` returns the class a host icon adds at `location`
(`""` for any other icon), and supports `as`:

```django
{% cv_icon_class "update" "context" as icon_class %}
<a class="btn{% if icon_class %} {{ icon_class }}{% endif %}">{% if not icon_class %}{% cv_icon "update" %}{% endif %}Edit</a>
```

Host placement needs the `font` renderer; a custom renderer returns markup for inside the element.

## Heading icons

`{% cv_heading_icon value location="page" as title_icon %}` resolves one icon into two fields:
`host_class` is the escaped-by-the-consumer class contribution for a host library, and `inline_html` is the
already escaped renderer output for an element library. Only one is populated. Locations are `page`, `modal`
and `group`; `page` is the default. Mixed libraries work per icon. Empty or disabled icon values yield neither
field, preserving the visible title. A suppressed host icon never falls back to a standalone element.

Styling uses shared defaults and optional location overrides. The builtin registry contains these values;
an absent override inherits the shared styling, while an explicit empty string stops that fallback:

| Key | Builtin value |
|---|---|
| `heading:icon-host` | `"{name_class}"` |
| `heading:icon-inline` | `"me-2"` |
| `heading-page:icon-host` | Absent (inherits shared styling) |
| `heading-page:icon-inline` | `""` |
| `heading-modal:icon-host` | Absent (inherits shared styling) |
| `heading-modal:icon-inline` | `""` |
| `heading-group:icon-host` | Absent (inherits shared styling) |
| `heading-group:icon-inline` | Absent (inherits shared styling) |

Resolve by configuration layer first: **project location → project shared → theme location → theme shared →
builtin location → builtin shared**. An explicit `None` or `""` stops fallback. For `icon-host` it suppresses the
host icon; for `icon-inline` it removes only added styling, so the element icon still renders. Disable the icon
itself in `CRUD_VIEWS_ICONS` with `None` or `""` when neither placement should appear.

### Plain group title recipe

`title_classes` is the application's ordinary class string. `icon_class` independently escapes and appends the
host contribution after it, adding no whitespace for an empty host:

```django
{% load crud_views %}
{% cv_heading_icon group.icon location="group" as title_icon %}
{% cv_heading level=5 class=title_classes icon_class=title_icon.host_class %}{{ title_icon.inline_html }}{{ group.title }}{% endcv_heading %}
```

The stock split-card and striped-rows icons now live on or inside their title heading, with no sibling icon.
Split-card's old literal `text-default fs-5 me-2` icon styling is replaced by the group slot above; use a location
override to restore that styling if your theme needs it. Existing title/container classes and property output
remain; layouts without an icon site retain their structure.

### Title-button recipe

When a button holds the title (for example a tab or accordion trigger), put the projection on that button,
not its outer heading. Keep the widget's IDs, ARIA relationships and behavior attributes around this title
fragment. This minimal fragment demonstrates class composition only; it is not a complete interactive widget:

```django
{% load crud_views %}
{% cv_heading_icon group.icon location="group" as title_icon %}
<button type="button" class="{{ title_classes }}{% if title_icon.host_class %} {{ title_icon.host_class }}{% endif %}">{{ title_icon.inline_html }}{{ group.title }}</button>
```

Unlike `cv_heading`'s `icon_class` argument, a button attribute appends the autoescaped `host_class` explicitly,
with exactly one preceding space only when nonempty. Do not add `|safe` or render `cv_icon` again. Keep the
visible title for either placement and for empty icons. See the [page and modal recipes](templates.md#page-title-recipe)
for the immediate migration of old standalone heading-icon copies.

## Custom renderer

A renderer is a callable with this contract and returns a `SafeString`:

```python
renderer(name: str, *, css: str, config: dict) -> SafeString
```

`name` is the part after the colon, `css` the extra classes (possibly empty) and `config` the library's config dict.
A renderer is the only place markup is produced, so it must escape what it embeds. The `renderer` value may be
`"font"`, a dotted path to a callable, or (via `register_icon_library`) the callable itself.

```python
# myproject/icons.py
from django.utils.html import format_html


def render_svg(name, *, css, config):
    return format_html(
        '<svg class="icon {}" aria-hidden="true"><use href="{}#{}"/></svg>',
        css,
        config["sprite"],
        name,
    )
```

```python
CRUD_VIEWS_ICON_LIBRARIES = {
    "svg": {"renderer": "myproject.icons.render_svg", "sprite": "/static/icons.svg"},
}
CRUD_VIEWS_ICONS = {"detail": "svg:eye"}
```

Extra keys in the library config (here `sprite`) are passed to the renderer in `config`.

## Looking up a renderer

Theme checks can parse an icon value and look up its registered renderer without rendering markup:

```python
from crud_views.lib.icons import get_icon_renderer, resolve_icon

resolved = resolve_icon("detail")
renderer = None
if resolved is not None:
    prefix, name = resolved
    if prefix:
        renderer = get_icon_renderer(prefix)
```

`resolve_icon(value)` returns `None` for empty values, `("", raw_class)` for raw classes, and
`(prefix, name)` for prefixed values after one semantic lookup. It splits only on the first colon.
Raw classes do not use a registered prefix; an unknown prefix still parses but has no renderer.

`get_icon_renderer(prefix)` returns the resolved callable or `None`, and never calls the renderer.
It returns `None` for an unknown prefix, a library entry that is not a dict, a noncallable renderer,
or a renderer whose dotted-path import fails. An omitted `renderer` selects the built-in font callable,
just like an explicit `"font"`; direct callables and imported callables retain their identity.
A callable result does not validate the library's class configuration: even an invalid font-class
format can resolve to the font renderer. Keep the existing system checks for configuration diagnostics.

Lookup follows the same package → theme → project precedence as the library registry, with project
settings replacing a whole library entry. Resolved renderers are cached, so a dotted path is imported
once until that cache is refreshed. Registering icons or libraries refreshes the cache, as do Django
`setting_changed` notifications for `CRUD_VIEWS_ICONS` or `CRUD_VIEWS_ICON_LIBRARIES` (including
`override_settings` in tests). Register theme defaults during startup and treat returned registry dicts
as read-only; mutating a dict does not send those notifications.

## Form buttons

A crispy form button in a layout shows an icon in the `"icon"` and `"both"` [label modes](action_menus.md#form-label-mode-resolution);
the package floor `"label"` shows none. Each form kind has a semantic icon, so a project restyles every form at once
through `CRUD_VIEWS_ICONS` (or `BOOTSTRAP_ICONS`):

| Form kind | Icon |
|---|---|
| `submit` | `save` |
| `cancel` | `cancel` |
| `delete` | `delete` |
| `filter-submit` | `filter` |
| `filter-reset` | `filter-reset` |

The first setting that applies wins:

1. an `icon=` keyword on the button: `Submit("submit", "Send", icon="fas:paper-plane")`; `icon=None` or `icon=""`
   means no icon;
2. the form's own attribute, passed as `icon=` by its hooks: `CrispyFormMixin.submit_icon` (default `"save"`) for the
   submit button, `CrispyDeleteForm.delete_icon` (default `"delete"`) for the delete button. The workflow form sets
   `submit_icon = "workflow"`; a subclass of it that sets its own `submit_icon` wins. An `icon` returned by
   `get_submit_button_kwargs()` or `get_delete_button_kwargs()` wins over the attribute;
3. the icon of the slot's kind, from the table above. The kind comes from the slot, not the submitted name.

```python
class SendForm(CrispyForm):
    submit_icon = "fas:paper-plane"  # this form's submit button only
```

A button you add to a layout yourself follows the same order: its `icon=`, else the icon of its slot's kind. An
icon is placed like on any other button: a host library puts the `form:icon-host` class on the button and renders
nothing inside it.

An icon-only form button needs an icon that can render. The icon is not available when it is `None` or `""`, when
`CRUD_VIEWS_ICONS` maps its name to `None` or `""`, when its prefix names no registered library
(`submit_icon="unknown:save"`), or when the built-in font renderer's `class` is not a usable format string. Such a
button raises `ValueError` under [`CRUD_VIEWS_STRICT`](settings.md#basic-settings); otherwise it logs a warning on
each render and shows its label, without `title`, tooltip or host class. `viewset.W292` reports the forms it can see
at startup, see [Form checks](action_menus.md#form-checks).

## Bootstrap Icons preset

`crud_views.lib.icons.BOOTSTRAP_ICONS` maps **every** name of the default table to a `bi:` value. Load Bootstrap
Icons in your base template and use it as the table:

```python
from crud_views.lib.icons import BOOTSTRAP_ICONS

CRUD_VIEWS_ICONS = {**BOOTSTRAP_ICONS, "detail": "bi:search"}
```

A test keeps `BOOTSTRAP_ICONS` and the default table in sync, so a new semantic name always comes with a Bootstrap
equivalent.

## Registering icons from a theme

A theme app registers its libraries and default icons from `AppConfig.ready()`, so projects need no configuration:

```python
# myapp_theme/apps.py
from django.apps import AppConfig


class MyAppThemeConfig(AppConfig):
    name = "myapp_theme"

    def ready(self):
        from crud_views.lib.icons import register_icon_library, register_icons

        register_icon_library("tabler", renderer="myapp_theme.icons.render")
        register_icons({"detail": "tabler:eye", "delete": "tabler:trash"})
```

`register_icon_library(prefix, renderer="font", **config)` takes `"font"`, a dotted path or a callable;
`register_icons(icons)` takes a dict of name to icon value. Both reset the resolved cache. `class` is a Python
keyword, so pass it with the dict form: `register_icon_library("ti", **{"class": "ti ti-{name}"})`. A host library
the same way: `register_icon_library("ui", placement="host", **{"class": "icon-{name}", "standalone": "icon {name_class}"})`.

### Precedence

```
icons     = package defaults  + theme registrations + CRUD_VIEWS_ICONS
libraries = package built-ins + theme registrations + CRUD_VIEWS_ICON_LIBRARIES
```

Later wins per key, so project settings always win over a theme, and a theme wins over the package. If two theme apps
register the same key, the one whose `ready()` runs later wins, which is the one later in `INSTALLED_APPS`.

## System checks

| ID | Level | Meaning |
|---|---|---|
| `crud_views.E350` | error | a removed setting is still defined (see the changelog); the hint names the replacement |
| `crud_views.E351` | error | the `renderer` dotted path of a library cannot be imported |
| `crud_views.E354` | error | a library with the `font` renderer has no `class` entry, or its `class` is not a valid format string, or a host library's `standalone` is not a valid format string with `{name_class}` |
| `crud_views.E355` | error | a library config is not a dict, its `renderer` is neither `font`, a dotted path nor a callable, its `placement` is neither `element` nor `host`, or `host` is used without the `font` renderer |
| `crud_views.E356` | error | a `CRUD_VIEWS_ICONS` value, `cv_icon_action` or `cv_icon_header` is neither a str nor `None` |
| `crud_views.W352` | warning | a `CRUD_VIEWS_ICONS` entry uses an unregistered library prefix |
| `crud_views.W357` | warning | a `CRUD_VIEWS_ICONS` entry points to another semantic name; alias chaining is unsupported |
| `crud_views.W353` | warning | `cv_icon_action`, `cv_icon_header` or `ViewSet.icon_header` uses an unregistered library prefix |
| `viewset.W246` | warning | an object detail group `icon` uses an unregistered library prefix |

Bare values that are neither a known name nor contain a colon are raw CSS classes and are not flagged.

## CSS

The package ships `crud_views/css/icons.css` with `.cv-icon-fw`, a library-neutral fixed-width helper used for icons in
action menus.
