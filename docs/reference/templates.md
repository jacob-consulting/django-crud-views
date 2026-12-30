# Base template

Every crud_views frontend template renders `{% extends cv_extends %}`, where
`cv_extends` is resolved per view. This lets you control which base template
your CRUD pages extend — globally, per ViewSet, or per view.

!!! example "Try it live"
    Compare real CoreUI and Tabler order screens in the [Acme Roasters showcase](theme.md#acme-roasters-showcase),
    with full-size screenshots, live demos and source links. The public
    [Theming example](https://django-crud-views-demo.onrender.com/theming/) shows the same captures without signing in.
    The showcase explains the separate downstream demo accounts, data resets and wake-up time.

## What to put in it

The base template is yours; crud_views only extends it. A few of its features are rendered by
tags *you* place, so they stay silent until you do:

| Tag | Put it | For |
|---|---|---|
| `{% cv_css %}` / `{% cv_js %}` | in `<head>` / before `</body>` | the [registered CSS and JS bundles](assets.md) |
| `{% cv_config %}` | in `<body>`, before `{% cv_js %}` | the [JavaScript config and modal shell](javascript.md) |
| `{% cv_messages %}` | top of the content area | [flash messages](messages.md), including the ones create, update, delete and action views emit themselves |
| `{% cv_breadcrumb %}` | above the content | the [breadcrumb trail](breadcrumb.md) |
| `{% cv_navbar %}` | before the existing view header/card | full opt-in [ViewSet Navigation](navbar.md) wrapper |
| `{% cv_navbar_identity %}` | wherever owner identity belongs | independent [identity component](navbar.md#placement-and-overrides) |
| `{% cv_navbar_items %}` | wherever section links belong | independent [items component](navbar.md#split-placement) |

These tags use `{% load crud_views %}` and render nothing when they have nothing to show, so they are
safe to place unconditionally. Bootstrap's own CSS and JavaScript are not a Python dependency —
load them in this template from a CDN or your own static files.

Use two project-owned templates: a site base for the HTML document and assets, and a CRUD layout for the
view's heading, actions and content. Save the recipes below in your project template directory under the
loader names `project/base.html` and `project/crud_views.html`. Configure the global fallback to the CRUD layout:

```python
CRUD_VIEWS_EXTENDS = "project/crud_views.html"
```

### Site base template

Save as `project/base.html`. Bootstrap provides the page styles and browser components; Font Awesome makes
the default icons visible, including actions configured to show only an icon. See [assets](assets.md) for
optional integrations and their extra dependencies, and [JavaScript setup](javascript.md) for configuration.

```django
{% load crud_views %}
{% load i18n %}
<!DOCTYPE html>
{% get_current_language as LANGUAGE_CODE %}
<html lang="{{ LANGUAGE_CODE }}">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{% block title %}My site{% endblock title %}</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css"
          integrity="sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH"
          crossorigin="anonymous">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.7.2/css/all.min.css"
          integrity="sha512-Evv84Mr4kqVGRNSgIGL/F/aIDqQb7xQ2vcrdIwxfjThSH8CSR7PBEakCr51Ck+w+/U6swU2Im1vVX0SVk9ABhg=="
          crossorigin="anonymous" referrerpolicy="no-referrer">
    {% cv_css %}
</head>
<body>
    <main class="container py-3">
        {% cv_messages %}
        {% block content %}{% endblock content %}
    </main>
    {% cv_config %}
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"
            integrity="sha384-YvpcrYf0tY3lHB60NNkmXc5s9fDVZLESaAA55NDzOxhy9GkcIdslK1eN7N6jIeHz"
            crossorigin="anonymous"></script>
    {% cv_js %}
</body>
</html>
```

### CRUD layout template

Save as `project/crud_views.html`. This layout fills the site's `content` block and supplies the blocks that
stock CRUD templates override. The [page title recipe](#page-title-recipe) keeps the visible title overridable
through `cv_header`, with context actions beside the heading.

```django
{% extends "project/base.html" %}
{% load crud_views %}

{% block content %}
    {% block cv_breadcrumb %}{% cv_breadcrumb %}{% endblock cv_breadcrumb %}
    {% block cv_navbar %}{% cv_navbar %}{% endblock cv_navbar %}
    <div class="card">
        <div class="card-header">
            <div class="d-flex justify-content-between align-items-center mb-2">
                {% cv_heading_icon view.cv_get_header_icon location="page" as title_icon %}
                {% cv_heading "header" level=1 size=3 class="mb-0" icon_class=title_icon.host_class %}
                    {{ title_icon.inline_html }}
                    {% block cv_header %}{% cv_header %}{% endblock cv_header %}
                {% endcv_heading %}
                {% block cv_context %}{% cv_context_actions object %}{% endblock cv_context %}
            </div>
            {% block cv_paragraph %}{% cv_paragraph %}{% endblock cv_paragraph %}
        </div>
        <div class="card-body">
            {% block cv_filter %}{% endblock cv_filter %}
            {% block cv_content %}{% endblock cv_content %}
        </div>
    </div>
{% endblock content %}
```

Stock views fill `cv_content`; without that block in the layout's inheritance chain, the surrounding page
can render while the view's table, form or detail content disappears. The other blocks give projects and
views separate places to customize the layout:

| Block | Purpose |
|---|---|
| `cv_content` | Main view content, such as a list table, form or object detail |
| `cv_filter` | List filter area |
| `cv_header` | Visible view title inside the heading |
| `cv_context` | Context actions beside the heading |
| `cv_paragraph` | Supporting text below the title |
| `cv_breadcrumb` | Breadcrumb trail above the card |
| `cv_navbar` | Optional ViewSet Navigation above the card |

These declarations can be inherited. A project layout containing only
`{% extends "crud_views_tabler/page.html" %}` or `{% extends "crud_views_coreui/page.html" %}` is valid
when that theme page or one of its literal parents defines `cv_content`.

## Heading levels

The base template renders the view title (`{% cv_header %}`) in whatever element you choose. Tell crud_views which
level that is, and its own headings fit under it:

```python
CRUD_VIEWS_HEADER_LEVEL = 1  # my {% cv_header %} is the page h1
```

| Your view title is… | Setting | crud_views headings |
|---|---|---|
| the page `h1` | `1` | `h2` |
| an `h2` under a site `h1` | `2` | `h3` |
| not set | `None` | unchanged (`h5`; the object-detail accordion `h2`) |

This covers card titles in a card list, the workflow page's "Workflow Action" and "Workflow History", and the group
headings of every object-detail layout. By default a heading that moves to another level gets the size class of
its stock level, e.g. `<h2 class="h5 card-title">`. Themes can replace or clear that size class. In a
[modal](modals.md) the modal title is the view header, so it renders at the setting's level and the content one
below, the same outline as the full page.

Render the view title with `{% cv_heading "header" level=1 %}` and it follows the same setting. Semantic level and
visual size are independent:

`{% cv_heading ["header"] level=N [size=N] [class=…] [icon_class=…] %}…{% endcv_heading %}`

- `level` is a required literal integer 1–6, used while `CRUD_VIEWS_HEADER_LEVEL` is unset.
  It must still be supplied when that setting is configured; there is no implicit default.
- Without `"header"` it renders at `CRUD_VIEWS_HEADER_LEVEL + 1`; with `"header"`, at the configured level.
- Explicit `size` is a literal integer 1–6 and always resolves `heading:size-N`. Without it, the tag uses
  `heading:size-{level}` only when the semantic level differs from `level`, preserving the original default markup.
- The six class-table keys are `heading:size-1`, `heading:size-2`, `heading:size-3`, `heading:size-4`,
  `heading:size-5` and `heading:size-6`, defaulting to `h1` through `h6`. Project
  `CRUD_VIEWS_BUTTON_CLASSES` overrides theme registration, which overrides builtins. `None` or `""` removes only
  that size contribution; caller utility classes and semantic level remain intact.
- `class` and `icon_class` each take a literal or variable. The size, caller and icon contributions are
  independently escaped and joined in that order, with no separator for an empty contribution. Django's usual
  explicit safe-value behavior still applies; never mark untrusted classes or title text safe.
- The body retains the template context and overridable blocks. A theme's own headings can use the same tag.

### Page title recipe

Use a non-heading wrapper around this title and any context actions. Resolve the icon once, place host classes
on the heading with `icon_class`, and render only the projection's `inline_html` inside it:

```django
{% load crud_views %}
{% cv_heading_icon view.cv_get_header_icon location="page" as title_icon %}
{% cv_heading "header" level=1 size=3 class="mb-0" icon_class=title_icon.host_class %}
    {{ title_icon.inline_html }}
    {% block cv_header %}{% cv_header %}{% endblock cv_header %}
{% endcv_heading %}
```

The visible-title `cv_header` body block remains supported. Override it with ordinary escaped template content.
Keep any `{% cv_context_actions object %}` alongside the heading in the surrounding flex container.

### Modal title recipe

The modal uses the same projection at its own location. Preserve the literal space between the inline icon and
title, including when the icon is empty:

```django
{% load crud_views %}
{% cv_heading_icon view.cv_get_header_icon location="modal" as title_icon %}
{% cv_heading "header" level=5 class="modal-title" icon_class=title_icon.host_class %}{{ title_icon.inline_html }} {{ view.cv_header }}{% endcv_heading %}
```

### Migrating copied heading templates

Migrate incompatible copies immediately before 1.0: replace literal sizing such as `class="h3 mb-0"` with
`size=3 class="mb-0"`, remove nested heading wrappers, and replace standalone title icons with the projection
shown above. Keep application utility classes; the tag does not strip classes by prefix.

`cv_header_icon` still renders an icon, but it is a standalone renderer and cannot put a host-library icon on
the title-bearing heading. The old separate `cv_header_icon` block placement is replaced by this contract;
customize the icon through `view.cv_get_header_icon`, the registry and heading class slots. Preserve the
`cv_header` block for visible-title overrides. Empty/disabled icons must leave the title visible.

See [heading icon placement](icons.md#heading-icons) and the [native class table](theme.md#native-heading-class-table).
These recipes exercise markup, semantics and escaping; they do not certify screen-reader behavior or the visual
appearance of a complete non-Bootstrap theme.

## Resolution order

`cv_extends` is resolved from the first of these that is set:

1. **View** — `cv_extends_template` on the `CrudView` subclass
2. **ViewSet** — `extends` on the `ViewSet`
3. **Global** — the `CRUD_VIEWS_EXTENDS` setting (required; final fallback)

### Per ViewSet

Set it once and every view in the ViewSet inherits it:

```python
cv_author = ViewSet(
    model=Author,
    name="author",
    extends="myapp/author_base.html",
)
```

### Per view

```python
class AuthorListView(ListViewTableMixin, ListViewPermissionRequired):
    cv_viewset = cv_author
    cv_extends_template = "myapp/author_list_base.html"
```

### Shared base via a mixin

To share a base across several ViewSets (or vary it within one), put it on a
mixin and inherit:

```python
class MySpecialBase(CrudView):
    cv_extends_template = "myapp/special_base.html"


class FooListView(MySpecialBase, ListView): ...
```

!!! warning "The override template must be a real base template"
    The template named by `cv_extends_template` / ViewSet `extends` is itself
    the base that crud_views extends. It **MUST NOT** contain
    `{% extends cv_extends %}` (nor otherwise re-extend `cv_extends`) — that
    makes the template extend itself and raises
    `django.template.exceptions.TemplateDoesNotExist`.

    Point the override at a normal base template — one that extends your own
    site base (e.g. `{% extends "base.html" %}`) or none at all.

## Stable theme template contexts

These loader names and their documented contexts are **stable at 1.0** under the
[theme compatibility policy](../development/stability.md#theme-and-extension-api).
Override them through Django's normal template loaders. The entry point matters: a tag may preserve
the caller's context, build a fresh request context, or pass only its own fragment data.

| Template | Entry point | Supplied context |
|---|---|---|
| `crud_views/modal/shell.html` | `cv_config` includes the shell | No required variables; see [Modal shell](#modal-shell). |
| `crud_views/snippets/form_frame.html` | Inherited by stock form content | No required variables; see [Form frame](#form-frame). |
| `crud_views/table/bootstrap5.html` | django-tables2 `render_table` | `table` and caller `request`; see [Table](#table). |
| `crud_views/tags/alert.html` | `cv_alert`; also used for messages and deletion feedback | `alert` mapping; see [Alert](#alert). |
| `crud_views/tags/card.html` | `cv_card object` | `object`, `view`, `request` and request context processors; see [Card](#card). |
| `crud_views/tags/list_filter.html` | `cv_render_filter` on a filter-enabled view | `cv_filter_pinned`, `cv_filter_expanded`, inherited `filter` and `view`; see [Filter panel](#filter-panel). |
| `crud_views/tags/list_filter.inner.html` | Included by the filter panel | `filter.form`, optional `filter.form.helper`, `view`; see [Filter form](#filter-form) for stock requirements. |
| `crud_views/view_card.content.html` | Card-list view content | `object_list`, `view`, `request`, pagination inputs; see [Card list](#card-list). |
| `crud_views/tags/breadcrumb.html` | `cv_breadcrumb` | Resolved `items`; see [Breadcrumb](#breadcrumb). |

The [base/layout blocks](#what-to-put-in-it), [ViewSet Navigation context](#viewset-navigation-context)
and [bulk template contracts](bulk_actions.md#template-integration) retain their existing promises separately.
Other leaf-template contexts are provisional unless explicitly covered by an existing stable contract;
minor changes require changelog and migration notes, and patch releases preserve compatibility. Stable
filenames and inputs do not freeze default CSS values or icon glyphs, or publish private Python producers.

### Modal shell

The stock shell needs no context variables. It supplies the three stable IDs `cv-modal`,
`cv-modal-dialog` and `cv-modal-content`; the content container starts empty and modal content is inserted
later. Preserve these targets in an override and follow the [modal adapter contract](javascript.md#a-non-bootstrap-modal).
The shell does not supply a view, form or request.

### Form frame

The stock frame needs no variables. Its `cv_form_frame` block contains `cv_form_body`; an extending
template supplies the body, while a theme can wrap `{{ block.super }}` in the outer block. Inheritance
retains the enclosing view context. The frame itself supplies no form, helper or CSRF token and renders
nothing with an empty body. Keep [page-owned forms and selected helpers](theme.md#page-owned-form-helpers)
under their existing ownership rules when adding wrappers.

### Alert

The frame receives one `alert` mapping. Through `cv_alert`, all of these fields are supplied:

| Field | Meaning and optionality |
|---|---|
| `level` | Normalized `debug`, `info`, `success`, `warning` or `error`; unknown input becomes `info`. |
| `icon_name` | Semantic message icon name derived from the normalized level. |
| `heading` | Optional heading; empty by default. |
| `text` | Optional body text; empty by default. |
| `items` | Optional list body; an empty list by default. |
| `body_template` | Body loader name; a supplied template takes precedence, otherwise nonempty items select the list body and empty items select the text body. |
| `dismissible` | Boolean, false by default; enables the dismiss control. |
| `extra_tags` | Extra frame classes, empty by default; escaped unconditionally. |

The real `cv_alert` tag preserves caller context, so a custom body template can read application keys as
well as `alert`. It restores any previous caller `alert` value afterward. Plain heading/text/items remain
escaped even when the caller disables autoescaping; explicitly trusted Django safe values retain their
usual meaning. Do not mark untrusted values safe. The frame includes `alert.body_template`, so an override
must keep that body composition or deliberately replace it. Dismiss controls use the documented
[alert adapter hook](javascript.md#dismissible-alerts). Other entry points, such as flash messages, supply
their own context; they do not imply that arbitrary page keys are available. The mapping is a template
contract, not a public alert-data constructor. See [messages](messages.md) for application usage.

### Table

The normal django-tables2 `render_table` entry point supplies `table`. Its bound columns, rows, attributes,
cell rendering and ordering follow [django-tables2's table semantics](https://django-tables2.readthedocs.io/en/latest/pages/api-reference.html#django_tables2.tables.Table),
not a separate package-owned schema. The caller's `request` is required for sorting and pagination query
links, which retain unrelated GET parameters. Configure ordering/pagination through the existing table/view
APIs; rendering this template does not configure them itself.

Header and footer rendering are conditional on the table's settings and footer data. An empty table uses
its optional `empty_text`. Pagination renders only when the table has a page and more than one page;
`table.page` and `table.paginator` are therefore conditional inputs. Existing django-tables2 block names
remain available. Preserve the guards inside `pagination.previous` and `pagination.next` when overriding
them: those blocks also run at unavailable ends. See [list views](list_view.md).

### Card

`cv_card object` selects the owning view's `cv_card_template` and supplies the rendered `object`, the
owning `view` and its `request`. It renders with that request so configured context processors run,
including CSRF support for POST forms in the card. Arbitrary caller keys are not forwarded. A direct
include must arrange its own context and cannot assume the tag ran those processors.

The stock card locally resolves `group` through the card-action-group tag, then renders its `inline`
buttons and `menu` actions. Overrides can retain this composition and the existing card blocks without
constructing groups themselves. The filename/context promise does not expose a public action-group
constructor or waive destination permission checks. See [card views](card-list-view.md) and
[action menus](action_menus.md) for the existing action declarations and rendering behavior.

### Filter panel

The filter mixin supplies `cv_filter_pinned` and `cv_filter_expanded`. A pinned panel is always expanded;
otherwise expansion follows the view's current filter state. `cv_render_filter` passes the flattened
caller context, including `filter` and `view`, into the panel and its inner include. It does not create
a new request context; request-dependent keys must already be present in the caller.

The stock pinned branch uses `filter-pinned`. The unpinned branch uses `filter-collapse` and shows or
hides that panel according to `cv_filter_expanded`. Preserve the existing
[filter toggle contract](javascript.md#the-filter-toggle-contract) when changing its markup.

### Filter form

The inner fragment uses `filter.form` and the owning `view` for its filter heading, inheriting the panel's
caller context. `filter.form.helper` is optional at the producer boundary: the mixin attaches one when
`formhelper_class` is configured, and the form may supply its own. **The stock inner template explicitly
passes that helper to crispy**, so rendering fields with the stock inner template requires a compatible
helper; it does not supply a missing one. Without that attribute, rendering may raise a missing-variable
error or produce no fields, depending on the crispy-forms version. A helper-free theme override can render
`{{ filter.form }}` using Django's native fields.

The fragment owns an independent `<form id="filter-form" method="get">`. Keep it outside page POST forms
and use a non-wrapping GET helper (`form_tag=False`), such as the documented `ListViewFilterFormHelper`,
with stock rendering. This helper belongs to the filter; it is not the page-owned `cv_form_helper` selected
by `cv_render_form`. The page form/helper/CSRF contract does not transfer ownership to the filter or remove
the GET wrapper. See [filter setup](list_view.md) and [page-owned helpers](theme.md#page-owned-form-helpers).

### Card list

A card-list view supplies `object_list`, its owning `view` and `request`. The fragment loops over the
current page's objects, calling `cv_card` for each one; an empty list renders the translated empty-state
message. The view's `cv_card_container_class` controls each card's column wrapper.

`is_paginated` controls pagination. When true, `page_obj` and `paginator` describe the current page and
available pages; links retain unrelated GET parameters from `request`. With pagination disabled those
objects can be absent or `None`, and no pagination controls render. These are Django list-view objects,
not a new pagination record format.

The stock fragment delegates [ordering](card-list-view.md#ordering) and
[bulk selection](bulk_actions.md#template-integration) to their existing contracts. Its bulk integration
plumbing remains internal; the stable filename/context does not make every accessed view attribute public
or let rendering authorize bulk submissions. Overrides that replace those integrations must retain their
documented form ownership, controls and request checks.

### Breadcrumb

`cv_breadcrumb` supplies `items`, an ordered sequence of resolved entries with `title` and optional
`url` (normally `None` for a title-only entry). Missing/empty breadcrumbs supply an empty sequence and
the stock fragment renders nothing. Earlier entries link only when a URL is present. The final entry
always renders as current-page text with `aria-current="page"`, even if it has a URL; titles retain
Django escaping.

The inclusion tag supplies only this fragment data, with no promise of caller `request`, `view` or
arbitrary application keys. It does not resolve permissions in the template. The existing
[breadcrumb declarations and destination checks](breadcrumb.md) remain responsible for producing the
trail; documenting resolved items does not publish private ancestry or permission helpers.

<a id="object-navbar-context"></a>

## ViewSet Navigation context

The optional `CrudViewNavBarMixin` supplies `cv_navbar` as one lazy result per view/request. It is absent or
`None` without participation, `None` in modals, and evaluates to `None` when no items are visible. This is
**view context**, separate from the snippet variables below. Consume it only where the bar should render.

| Expression | Meaning |
|---|---|
| `cv_navbar.object` | The owner object, reused from the current page or resolved ancestry. |
| `cv_navbar.label` | Plain `str(owner)` caption, escaped by the template. |
| `cv_navbar.icon` | Owner ViewSet header icon, or no icon. |
| `cv_navbar.items` | Ordered visible items, with permissions/state already checked and URLs resolved. |
| `cv_navbar.template` | Optional per-bar wrapper path, or `None` for the default wrapper. |
| `item.label` | Plain destination label; lazy translations resolve at rendering. |
| `item.icon` | Destination default or explicit item icon; an empty value suppresses it. |
| `item.url` | Registered destination URL preserving owner and higher ancestor coordinates. |
| `item.active` | Boolean section match; active links remain clickable. |

| Template | Contract |
|---|---|
| `crud_views/tags/navbar.html` | Wrapper used by the tag unless `NavBar(template=...)` selects another. |
| `crud_views/tags/navbar_identity.html` | Owner icon and plain caption. |
| `crud_views/tags/navbar_items.html` | Named navigation landmark and ordinary section links. |

Each template independently guards `cv_navbar` before emitting HTML or whitespace. Both leaves take the same
named context and work independently for split placement. The no-argument `cv_navbar_identity` and
`cv_navbar_items` tags select those theme leaves with the full caller context and request; the stock wrapper
composes both tags. `NavBar(template=...)` selects only the full `cv_navbar` wrapper. Direct includes retain
normal loader behavior and remain supported. Retain escaping, wrapping, readable labels and the
items leaf's translated landmark name. Templates do not call permission hooks. The first consumer builds once;
later consumers reuse the result. No consumer means no navbar work. See the executable
[global, leaf, split and per-bar examples](navbar.md#placement-and-overrides).

The stock identity is plain text. Themes may compose an
[owner-as-page-heading layout](navbar.md#owner-as-page-heading) from these same context fields and the
items component, retaining escaped labels, registered icons, view title/subtitle, actions and inherited
blocks. The theme owns the heading hierarchy and useful absent-navbar/modal fallback; the package does
not infer levels or suppress equal titles. The six ordinary navbar keys support
[class registration](theme.md#navbar-class-registration) without copying templates; wrapper and identity
keys affect only layouts that render their corresponding stock leaves.

## Snippet variables

Header content and its icon are independent: a custom header template or template-code snippet keeps the usual
ViewSet icon inheritance. Set `cv_icon_header = Icon.NONE` to suppress it while retaining the content; use `None`
or `Icon.VIEWSET_DEFAULT` to inherit. See [view header icons](icons.md#view-header-icons) for the public import,
complete selection table and custom-header example.

The texts a view renders for its own page — `cv_header_template[_code]`, `cv_paragraph_template[_code]`,
`cv_message_template[_code]`, `cv_message_template_error[_code]` and the list/card `cv_filter_header_template[_code]`
— are Django templates rendered with this context:

| Variable | Value |
|---|---|
| `object` | the view's object, or `None` when the view has none (create form, list and card pages) |
| `view` | the view instance, as in a page template (`{{ view.request.user }}`, `{{ view.my_attr }}`) |
| `parent_object` | on a child ViewSet, the immediate parent, resolved lazily (see below); absent at top level |
| `verbose_name` | `capfirst` of the ViewSet override when set, otherwise the model's `verbose_name` |
| `verbose_name_plural` | `capfirst` of the ViewSet override when set, otherwise the model's `verbose_name_plural` |
| `verbose_name_translate` | the translated `verbose_name` |
| `verbose_name_plural_translate` | the translated `verbose_name_plural` |
| `viewset` | the ViewSet (also available as `cv`) |

`parent_object` is the parent one level up only; there is no `ancestors` list. It is lazy, so a snippet that never
mentions it never resolves it. It resolves as `cv_get_parent_object()` does: on the dispatched request it reuses the
resolved immediate parent the ancestor guard kept for that request and costs no query. Without that guard state (a
direct `cv_get_meta()` call, or a mixin rendering before dispatch) each snippet that references it performs its own
lookup, and a bad URL raises 404 rather than rendering an empty string. On a top-level ViewSet the key is absent, so
`{{ parent_object }}` renders as Django's `string_if_invalid` (empty by default). On a create view the form page's
header and paragraph see `object` as `None`, and a success message rendered by `MessageMixin` after the save sees
the created instance.

Action labels (`cv_action_label_template[_code]`, `cv_action_short_label_template[_code]`) and breadcrumb labels
(`cv_breadcrumb_label_template[_code]`) are rendered *for* a target view *from* another page, including action
labels used by context, row and card buttons. They get the same variables **except** `view` and `parent_object`,
because the hosting page's view is not the labelled view.

Two related templates have their own context:

- A context button's own `label_template[_code]` gets the button data (the `cv_*` keys, such as `cv_key`), rather
  than the snippet variables above; see [Context buttons](context_buttons.md).
- A `LinkChildColumn` template gets the child ViewSet's variables on top of the hosting list page's context.
  With `{% render_table table %}`, `view` is the hosting list view, `object` is `None` on the list and
  `parent_object` is inherited only if the page supplies it. The row is `record`. The child supplies
  `viewset` and its metadata, including `verbose_name_plural`.

By default a denied child cell skips the normal template, including custom `template_code` or
`template_name`. The child destination's `hide` mode renders no template. In `disable` mode you can
override `crud_views/columns/child_disabled.html` through the usual project or theme loader order.
The disabled override receives `url=""` to mask any ambient destination, the same child and row
context, and `cv_disabled_reason` set to `permission` or `state`. This override and its context are
provisional. The stock template autoescapes the label.
With a mapping, the cell follows the entry for the refusal reason: it is empty when that entry is `hide`
and disabled when it is `disable`. See
[A mode for each reason](inaccessible_actions.md#a-mode-for-each-reason).

```html
<span data-cv-disabled="{{ cv_disabled_reason }}">{{ verbose_name_plural }}</span>
```

Existing `[data-cv-disabled]` selectors also match these spans. To keep the label at its normal
contrast, scope [button-specific styles](inaccessible_actions.md) such as reduced opacity to
`button[data-cv-disabled="state"]`.
Pass a mapping for `extra_context`. Callable extras are unsupported. On versions that provide
`get_context_data`, a project override can reintroduce a URL and owns any links it adds.
Use [`check_access=False` on the column](list_view.md#column-types) to keep rendering the normal
template for every row.

`view` exposes the same attributes and argument-less methods as in a page template, where Django already provides
it. Snippet texts are developer-set class attributes, and variable output stays autoescaped.

There is no `request` or `user` key: both are reachable as `view.request` and `view.request.user`.

## Validation

An unset `CRUD_VIEWS_EXTENDS`, or a configured global template that cannot be found, produces
`crud_views.E100`. If the loaded Django template and its inspectable inheritance chain define no
`{% block cv_content %}`, checks report **Warning `crud_views.W111`**: views will render empty. The hint
lists `cv_content`, `cv_filter`, `cv_header`, `cv_context`, `cv_paragraph`, `cv_breadcrumb` and `cv_navbar`.
Only `cv_content` absence triggers this warning; it does not require every other block to be declared.

The check inspects compiled block declarations and follows unfiltered string-literal `{% extends %}`
parents using the selected Django engine and its normal loader origins. A declaration anywhere in that
chain counts, including inherited theme blocks. A block supplied only by `{% include %}` does not count
as inheritance, nor does the block name in text or a template comment.

Inspection is inconclusive for non-Django backends, dynamic, filtered or non-string parent expressions,
and ancestors that cannot be loaded or compiled. Those cases do not emit W111; the check never renders
templates or evaluates parent expressions. Initial syntax errors keep Django's normal error behavior.
Ordinary cyclic inheritance stops through Django's origin history; custom loaders generating an unlimited
sequence of distinct origins are outside this inspection contract.

No W111 warning does not prove that the declared block is reachable in the rendered page, or that all
assets and layout regions are present. This check covers the global `CRUD_VIEWS_EXTENDS` only; it does
not audit per-view or per-ViewSet layouts.

If a ViewSet `extends` or a view `cv_extends_template` names a template that
cannot be loaded, Django's system checks report it at startup
(`crud_views.viewset.E111`).
