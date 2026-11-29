# Breadcrumb

For persistent owner identity and sibling sections across descendant pages, see [ViewSet Navigation](navbar.md).
Breadcrumbs and navbars are independent and may be placed together.

`CrudViewBreadcrumbMixin` adds a Bootstrap 5.3 breadcrumb to any CrudView. The trail follows
the ViewSet hierarchy — `[prefix] › (ancestors …) › container › object › action` — and
respects nested ViewSets: for a chain Company › Department › Employee, an employee's update
page shows `Companies › ACME › Departments › Sales › Employees › Jane Doe › Edit`.

!!! example "Try it live"
    The [Breadcrumbs example](https://django-crud-views-demo.onrender.com/breadcrumbs/workspace/) in the live demo shows this in
    action — log in as `alice` / `alice`. See [Live demo](../getting_started/demo.md) for data resets and wake-up time.

## Usage

```python
from crud_views.lib.breadcrumb import CrudViewBreadcrumbMixin
from crud_views.lib.views import DetailViewPermissionRequired


class EmployeeDetailView(CrudViewBreadcrumbMixin, DetailViewPermissionRequired):
    cv_viewset = cv_employee
```

Render it in your `CRUD_VIEWS_EXTENDS` template:

```html
{% load crud_views %}
{% cv_breadcrumb %}
```

The tag renders nothing when the current view does not use the mixin, so it is safe to place
unconditionally. The last item is always rendered as the active, unlinked current page
(Bootstrap/ARIA convention).

## Hooking into your site navigation

The breadcrumb covers the crud-views hierarchy only; leading items for your host
application come from either:

**Setting** (global default):

```python
CRUD_VIEWS_BREADCRUMB_PREFIX = [
    {"title": "Home", "url_name": "home"},
    {"title": "Admin area", "url_name": "admin-dashboard"},
]
```

**Method override** (dynamic, e.g. per request):

```python
from crud_views.lib.breadcrumb import BreadcrumbItem, CrudViewBreadcrumbMixin


class MyBreadcrumbMixin(CrudViewBreadcrumbMixin):
    def cv_breadcrumb_prefix(self):
        return super().cv_breadcrumb_prefix() + [
            BreadcrumbItem(title=self.request.user.team.name, url_name="team-home"),
        ]
```

## Current-page label

The last item of an action page (create, update, delete, …) is the view's short action label, the same text as
every button that opens the view. When the breadcrumb should read differently, set a breadcrumb label on the view:

```python
class NoteCreateView(CrudViewBreadcrumbMixin, CreateView):
    cv_viewset = cv_note
    cv_action_short_label_template_code = "New note"  # every button pointing here
    cv_breadcrumb_label_template_code = "Create"  # Notes › Create
```

The template gets the same variables as the short label: `verbose_name`, `verbose_name_plural` (and their
`*_translate` variants), which are the ViewSet's names — the `verbose_name` / `verbose_name_plural` override when set,
the model's otherwise (see [Labels](nested.md#labels)) — plus `viewset`, and `object` on object views
(`"Edit {{ object }}"`), but not `view` or `parent_object`; see [Snippet variables](templates.md#snippet-variables).
It labels the view's own item only, so it has no effect on the view `cv_breadcrumb_key_object` names (`detail`
by default) or on the viewset's container view (list, or card without a list), which have none.

## Reference

| Member | Default | Description |
|---|---|---|
| `cv_breadcrumb_key_object` | `"detail"` | View key object items link to. A typo'd override triggers check `viewset.W270`. |
| `cv_breadcrumb_container_label` | `None` | Overrides the container (list/card) label; set it on the container view — it also applies where the viewset appears as an ancestor. |
| `cv_breadcrumb_label_template` / `cv_breadcrumb_label_template_code` | `None` | Label of the view's own current-page item, as a template snippet or template code (code wins). Unset, the view's short action label is used. A missing template triggers check `viewset.E111`. |
| `cv_get_breadcrumb_label(context)` | short label | Classmethod rendering the current-page label. |
| `cv_breadcrumb_prefix()` | reads setting | Returns the leading `BreadcrumbItem` list. |
| `cv_breadcrumb_object_label(obj)` | `str(obj)` | Label for object items. |
| `cv_breadcrumb_get()` | — | Builds the `Breadcrumb`. Replacing it without `super()` makes access checks project-owned; `super().cv_breadcrumb_get()` returns already-decided library items. |

`BreadcrumbItem(title, url_name=None, args=(), kwargs={})` resolves its URL lazily via
`reverse()`; `title` accepts `gettext_lazy` strings. Pass `args` or `kwargs`, not both.

## Generated link access

The library builder checks each generated non-active container and object destination for the current
ViewSet and every ancestor. It obtains the exact registered target from that destination's ViewSet and
key, using the same private full check (`_link_access`) as the navbar: **parent gates → own permission →
state**. Permission denial skips the state hook. Reached configuration errors and project hook exceptions
propagate; they are not converted to an unavailable link.

Both permission denial and state denial keep the label in place as a title-only `BreadcrumbItem` with
`url_name=None`; its resolved `url` is `None`. This applies to the stock tag and custom renderers consuming
`Breadcrumb.resolve_items()`: neither receives a denied URL. Allowed items keep late URL reversal and
existing routing. Containers prefer list, falling back to card; `cv_breadcrumb_key_object` selects the
object target, including a registered custom key. A missing object target leaves an unlinked object label.

### Prefixes, active items and overrides

Projects own items from `CRUD_VIEWS_BREADCRUMB_PREFIX` and `cv_breadcrumb_prefix()`. They pass through
unchanged, even when a prefix points to the same denied destination as a generated item. The active item
is also exempt: its existing URL data, including a self URL where present, is retained without invoking
its target's access hooks. The stock template still renders only the final item as text with
`aria-current="page"`; other denied labels are plain text without becoming active.

Replacing `cv_breadcrumb_get()` without delegating to `super()` replaces the library builder and bypasses
its generated-item checks. The project owns checks for the replacement trail. An override consuming
`super().cv_breadcrumb_get()` receives already-decided library items; project-added or rewritten items
remain project-owned. Customizing only the renderer and consuming those decided `resolve_items()` results
retains the denied-URL guarantee. No second checking pass is needed.

### Objects and ancestry

Checks receive the request user and the target's own object for an object destination, or `None` for a
collection. Ancestors are nearest first and aligned to the destination, not the rendering page. On a
Publisher → Book → BookNote page:

| Destination | Own object | Nearest-first ancestors |
| --- | --- | --- |
| BookNote detail | BookNote | Book, Publisher |
| BookNote list | `None` | Book, Publisher |
| Book detail | Book | Publisher |
| Book list | `None` | Publisher |
| Publisher detail | Publisher | None |
| Publisher list | `None` | None |

The real rendering view is supplied only when `rendering_view.cv_viewset is target.cv_viewset`; otherwise
it is `None`. Each destination decides independently. Reusing Guardian grants does not cache the
permission/state answer; see [Object grant lifetime](guardian.md#object-grant-lifetime).

Guarded construction reuses the exact ancestor instances for labels and checks, with zero additional
ancestor-row reads. A direct builder without guard state retains one parent-scoped read per required
label ancestor and supplies those same objects to the checker. A mismatched Book/Publisher chain still
raises 404 before labels are rendered. No ancestor lookup is added solely for an access check. Permission
SQL and project hooks or labels have separate costs; zero ancestor reads is not a zero-query promise.

This is presentation only. Request authorization and membership checks remain authoritative. The
[parent-only non-create Guardian limitation](guardian.md#parent-only-non-create-limitation) still applies:
an ordinary link can be denied even when the request would allow it. No public ancestor accessor is added.

### Context construction and memoization

`get_context_data()` eagerly obtains `cv_breadcrumb`, so context construction can invoke destination
checks even when a modal/content fragment omits breadcrumb markup. Normal `cv_breadcrumb()` calls retain
per-view memoization: the trail is built once per view instance, and a repeated call returns it without
additional reads or checks. Explicit `cv_breadcrumb_get()` calls rebuild the trail. Rendering a different
fragment does not suppress checks or change this lifecycle.

## Styling

Use `breadcrumb:list`, `breadcrumb:item` and `breadcrumb:item-active` to style the list,
every item and the final item respectively, without copying the leaf template.
See [defaults and precedence](buttons.md#breadcrumb-classes) and the
[theme registration example](theme.md#breadcrumb-class-registration), which sets
`breadcrumb:list` to `breadcrumb my-0`. Empty contributions leave the current item's
`aria-current="page"` intact.
