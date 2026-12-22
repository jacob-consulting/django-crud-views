# CardListView

Render objects as cards instead of table rows. Each card shows the object name
and configurable action buttons. The card body template is overridable per view.

!!! example "Try it live"
    The [Card View example](https://django-crud-views-demo.onrender.com/card-view/author_card/) in the live demo
    shows this in action — log in as `alice` / `alice`. See [Live demo](../getting_started/demo.md) for data resets and wake-up time.

## Quick Reference

| View class | Use for |
|---|---|
| `CardListView` | Card grid (no permission check) |
| `CardListViewPermissionRequired` | Card grid with model-level permission check |
| `GuardianCardListViewPermissionRequired` | Card grid with per-object permissions (django-guardian) |

## Minimal Pattern

```python
from crud_views.lib.view import CardAction
from crud_views.lib.views import CardListViewPermissionRequired


class AuthorCardListView(CardListViewPermissionRequired):
    cv_viewset = cv_author
    cv_card_actions = [
        CardAction(key="detail", label="Details", variant="primary", flex=True),
        CardAction(key="update", label="Edit"),
        CardAction(key="delete", label_mode="icon", variant="tertiary"),
    ]
```

URLs auto-register at `/<prefix>/card/`.

Actions are rendered to match their target view automatically, exactly as table-list actions are:

- A `key` pointing at a **GET** view (detail, update) renders a plain link.
- A `key` pointing at a **POST-only** view — ordered up/down or any custom `ActionView` — renders a hidden POST form plus a submit-form trigger button (no bare GET link, so no `405 Method Not Allowed`).
- A `key` pointing at a **modal-enabled** view (`cv_modal = True`) renders a modal trigger.

You do not configure this on `CardAction`; the method and modal behaviour derive from the target view.

## Bulk selection

Opt a card view into current-page selection with `BulkSelectionMixin` before the card view base and
set `cv_bulk_actions` to its registered action-form keys. The grid wrapper adds the checkbox using
`bulk:card-cell` and `bulk:card-select`, so custom card templates need no selection markup.
See [Bulk actions](bulk_actions.md) for destination permissions and confirmation.

## Cards first with a secondary table

Register the card presentation as `list` at the ViewSet root, and a second table presentation as `table`.
This complete example belongs in your application's `views.py`. It assumes an existing `Author` model with
a UUID `id` and editable `first_name`, `last_name`, and `pseudonym` fields.

<!-- card-recipe: cards-first -->
```python
import django_tables2 as tables
from crispy_forms.layout import Layout
from django.utils.translation import gettext_noop

from crud_views.lib.breadcrumb import CrudViewBreadcrumbMixin
from crud_views.lib.crispy import CrispyModelForm, CrispyViewMixin
from crud_views.lib.table import Table, UUIDLinkDetailColumn
from crud_views.lib.view import CardAction
from crud_views.lib.views import (
    CardListViewPermissionRequired,
    CreateViewPermissionRequired,
    DetailViewPermissionRequired,
    ListViewPermissionRequired,
    ListViewTableMixin,
    UpdateViewPermissionRequired,
)
from crud_views.lib.viewset import ViewSet

from .models import Author

# makemessages does not scan inline Python strings as templates.
gettext_noop("Cards")
gettext_noop("Table")

cv_author_cards_first = ViewSet(model=Author, name="authors_cards_first")


class AuthorTable(Table):
    id = UUIDLinkDetailColumn()
    first_name = tables.Column()
    last_name = tables.Column()
    pseudonym = tables.Column()


class AuthorForm(CrispyModelForm):
    class Meta:
        model = Author
        fields = ["first_name", "last_name", "pseudonym"]

    def get_layout_fields(self):
        return Layout("first_name", "last_name", "pseudonym")


class AuthorCardListView(CrudViewBreadcrumbMixin, CardListViewPermissionRequired):
    cv_viewset = cv_author_cards_first
    cv_key = "list"
    cv_path = ""
    cv_context_actions = ["create", "table"]
    cv_card_actions = [CardAction(key="detail"), CardAction(key="update")]
    cv_action_label_template = None
    cv_action_short_label_template = None
    cv_action_label_template_code = '{% load i18n %}{% translate "Cards" %}'
    cv_action_short_label_template_code = '{% load i18n %}{% translate "Cards" %}'
    cv_icon_action = "card"
    cv_context_action_label_mode = "both"


class AuthorTableListView(CrudViewBreadcrumbMixin, ListViewTableMixin, ListViewPermissionRequired):
    cv_viewset = cv_author_cards_first
    table_class = AuthorTable
    cv_key = "table"
    cv_path = "table"
    cv_home_key = "list"
    cv_context_actions = ["home", "create", "list"]
    cv_list_actions = ["detail", "update"]
    cv_action_label_template = None
    cv_action_short_label_template = None
    cv_action_label_template_code = '{% load i18n %}{% translate "Table" %}'
    cv_action_short_label_template_code = '{% load i18n %}{% translate "Table" %}'
    cv_icon_action = "list"
    cv_context_action_label_mode = "both"


class AuthorDetailView(CrudViewBreadcrumbMixin, DetailViewPermissionRequired):
    cv_viewset = cv_author_cards_first
    cv_context_actions = ["home", "create", "update"]


class AuthorCreateView(CrudViewBreadcrumbMixin, CrispyViewMixin, CreateViewPermissionRequired):
    cv_viewset = cv_author_cards_first
    form_class = AuthorForm
    cv_context_actions = ["home"]
    cv_cancel_keys = ["list", "table"]


class AuthorUpdateView(CrudViewBreadcrumbMixin, CrispyViewMixin, UpdateViewPermissionRequired):
    cv_viewset = cv_author_cards_first
    form_class = AuthorForm
    cv_context_actions = ["home", "detail"]
    cv_cancel_keys = ["list", "table", "detail"]


# Collect URLs only after every sibling view has registered.
urlpatterns = cv_author_cards_first.urlpatterns
```

Import these `urlpatterns` into your application's URLconf (or append them to its existing patterns), then
include that URLconf in the project's root URLconf. With no additional mount prefix, cards are at
`/authors_cards_first/` and the table is at `/authors_cards_first/table/`.

The existing context actions provide the **Table** and **Cards** switches. Both use translated full and short
captions and the existing `list`/`card` [semantic icons](icons.md). The file-template attributes are explicitly
`None` in this example; valid file templates can coexist with template code, which takes precedence.
`cv_context_action_label_mode = "both"` makes these destinations show text and icons in toolbars, subject to
the existing [label-mode precedence](action_menus.md#context-label-mode-resolution).
The `gettext_noop` markers expose both captions to `makemessages`; translate them in your application's own catalogs.

The explicit form `cv_cancel_keys` allow returning to the custom `table` origin; automatic defaults accept
the conventional `list`/`card` origins (and `detail` for object forms), not `table`. The update allow-list
retains detail-origin support. Successful-save settings remain at their defaults.

### Navigation targets

These mechanisms are independent; setting `cv_home_key = "list"` does not configure all of them.

| Navigation | Mechanism and destination in this recipe |
|---|---|
| Home context action | The default `ContextButton(key="home", key_target="list")` targets the cards root. It does not consult `cv_home_key`; its caption and icon come from the Cards destination. |
| Container breadcrumb | `CrudViewBreadcrumbMixin` prefers a registered `list`, so the container links to cards. The secondary table is a separate, unlinked current item. Render the trail with `{% load crud_views %}{% cv_breadcrumb %}` in your base template. |
| Successful create/update Save | Default `cv_success_key = "list"` and `cv_success_keys = None` redirect to cards, including after a form opened from the table. |
| Direct form visit or static Cancel | Without an admitted origin, Cancel uses the accessible `cv_cancel_key = "list"` fallback. Explicit `cv_cancel_keys = None` or `[]` keeps this static behavior. |
| Origin-aware Cancel | The explicit form allow-lists admit the table. Cancel returns there with its signed captured query, including repeated/blank values and an empty query. A later table visit cannot replace an earlier form's capture. |

Cancel checks current destination access: a denied table origin falls back to accessible cards; when no allowed
origin or static fallback is accessible, Cancel is omitted. Switching actions respect destination access too,
and the permission-required views enforce access on direct requests. Successful Save remains a separate redirect
policy, not a permission-filtered navigation link. See [dynamic Cancel](update_view.md#dynamic-cancel-target),
[dynamic success](update_view.md#dynamic-success-target), and [origin/query settings](settings.md#origin-parameter).

Ordinary **Cards**/**Table** switching does not transfer the source filters, ordering or page. Each destination
uses its own request state; if you add filter integration with persistence, its remembered query is scoped by
view key. This unfiltered recipe adds no persistence mechanism. See [filter integration](#filter-integration)
and [filter settings](settings.md#filter).

This configuration opts into cards as `list`; it changes no class defaults or conventional table-first
registrations. The [card-only fallback](#list-key-fallback) below is a different configuration.

## CardAction Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `key` | `str` | (required) | View key in the ViewSet (`"detail"`, `"update"`, `"delete"`, etc.) |
| `label` | `str \| None` | `None` | Explicit button label. If None, falls back to the target view's short label. |
| `label_mode` | `str \| None` | `None` | `"label"`, `"icon"` or `"both"`. If None, the button uses the effective view mode, including instance choices and the class-level `cv_get_card_actions_label_mode()` fallback. The action's `cv_label_mode` records the result. See [Card label-mode resolution](action_menus.md#card-label-mode-resolution). |
| `variant` | `str \| None` | `None` | Button style: `"primary"`, `"secondary"`, `"tertiary"`, `"danger"`. If None, falls back to the target view's `cv_action_variant` (`primary` for create, `danger` for delete, else `secondary`). See [Buttons](buttons.md#variants). |
| `flex` | `bool` | `False` | If True, the button gets the `card:flex` classes (`flex-grow-1` by default) |
| `child_name` | `str \| None` | `None` | Child viewset name for cross-viewset links (like `LinkChildColumn`). When set, `key` is ignored for URL resolution. |
| `child_key` | `str` | `"list"` | View key within the child viewset (e.g., `"list"`, `"card"`) |

## Label mode

`label_mode` decides how an inline card button shows its label:

| Mode | Renders |
|---|---|
| `"label"` | the text only |
| `"icon"` | the icon only; the label becomes a visually hidden text and the `title` tooltip |
| `"both"` | the icon followed by the text |

To set one look for every card page of the project, use the setting; the package card floor is `"both"`:

```python
# settings.py
CRUD_VIEWS_LABEL_MODE_DEFAULTS = {"card": "label"}
```

See [Label-mode configuration](settings.md#label-mode-configuration) for the setting. A view attribute overrides
it for one view, and `CardAction.label_mode` overrides both for one button:

| Attribute | Type | Default | Description |
|---|---|---|---|
| `cv_card_actions_label_mode` | `str \| None` | `None` | Label mode of every card action without its own `label_mode`. None uses the `"card"` entry of `CRUD_VIEWS_LABEL_MODE_DEFAULTS`, else `"both"` |

The raw attribute stays `None` unless a view sets it. The public classmethod `cv_get_card_actions_label_mode()`
resolves class-level configuration and stays callable on the class. Calling it through an instance still reads
class configuration; it does not incorporate instance or per-action choices. Read the effective per-action
`cv_label_mode` returned by `cv_get_card_action_data()` or stamped on the button context in a template.

Django's `as_view()` can select a mode for one URL configuration:

```python
card_view = ProjectCardListView.as_view(cv_card_actions_label_mode="label")
```

For a per-request choice, assign `self.cv_card_actions_label_mode` in `setup`, `dispatch` or `get_queryset`.
Assigning `None` opts that instance into the project floor even when the class sets a mode. Each request keeps its
own choice; the class attribute is unchanged. Subclass resolver overrides remain fallback hooks for instances
without their own value.

How explicit choices and defaults combine is described in
[Card label-mode resolution](action_menus.md#card-label-mode-resolution). An action
with an empty label is always rendered `"icon"`, and a `"both"` button whose view has no icon renders like `"label"`.
`viewset.E210` rejects an unknown `label_mode`, or a `cv_card_actions_label_mode` that is set but not exactly
`"label"`, `"icon"` or `"both"`.

`CardAction.no_label` has been removed. Supplying the exact `no_label` key raises a validation error, including
`False` or `None`, whether or not `label_mode` is also supplied. Constructor, `model_validate()` and
`model_validate_json()` inputs follow the same rule. Use `CardAction(key="delete", label_mode="icon")` for an
icon-only action, or omit `label_mode` to inherit the effective view mode. This targeted rejection leaves
unrelated extra inputs under the existing Pydantic policy; it does not reject all unknown fields.

Toolbar and row buttons have their own, key-based knob — a map of action key to mode in settings, on the ViewSet or
on the view; see [Action menus](action_menus.md#label-mode).

## Card Container Class

Control the Bootstrap grid class on each card's wrapper `<div>`. Defaults to `col-md-6` (two cards per row).

```python
class ProjectCardListView(CardListViewPermissionRequired):
    cv_viewset = cv_project
    cv_card_container_class = "col-md-12"  # full-width cards
    cv_card_actions = [...]
```

| Value | Layout |
|---|---|
| `col-md-4` | Three cards per row |
| `col-md-6` | Two cards per row (default) |
| `col-md-12` | One card per row |

## Child ViewSet Actions

Link to a child viewset from a card button — the card equivalent of `LinkChildColumn` in tables.

```python
from crud_views.lib.view import CardAction


class PublisherCardListView(CardListViewPermissionRequired):
    cv_viewset = cv_publisher
    cv_card_actions = [
        CardAction(key="detail", label="Details", variant="primary", flex=True),
        CardAction(child_name="book", child_key="card", label="Books"),
    ]
```

Each child action checks the link once, using the card's row as the URL parent and known higher ancestors
aligned to the target's declared ancestry. After actor and ancestor checks pass, the child collection
calls `cv_has_access(user, None)` by default, including any custom override. The destination can replace
that check with `cv_has_access_for_parent(user, parent_obj)`. Only after permission passes does
`cv_action_enabled` receive the same row. See [Permission by parent](link_access.md#permission-by-parent)
for the Documents example and its separate request check.

For example, a user may see Publisher A's card through `view` permission, but its Books action requires `change`
when that is the child ViewSet's nearest Read key. Without it the action is hidden or disabled and the
destination returns 403; granting
it restores a usable action and a 200 response, even for an empty authorized Books collection.

The parent's provider and `AncestorPolicy(accept_global_perms=True)` own parent fallback; the target's
`cv_guardian_accept_global_perms` does not. Core parents use model permission, Guardian parents object/group
grants with model fallback only when the parent allows it. `provider="none"` skips only that level's gate.
Nested Guardian collection links deny anonymous/inactive actors; this adds no actor rule to plain custom views.
The parent gate runs even for an actor whose own access is denied; state runs only after permission passes.
A child create action to a nested Guardian create is decided by `cv_create_has_access`. The real rendering
view is supplied only when it belongs to the target's own ViewSet; otherwise `rendering_view` is `None`.
This same rule covers own card actions, object pages, row actions and navbar items.
Guardian create runs declared parent gates before the hook; the default hook deliberately repeats its bounded
immediate-parent check. Every nested Guardian link requires a signed-in, active actor before any create override.
Queryset-only Guardian compositions without the parent helper check their declared immediate-parent policy
and known higher ancestors. Guardian lists that delegate to core use the same parent hook and its default.
Row filtering remains unchanged.

For the same registered child destination, user and row, [`LinkChildColumn`](list_view.md#column-types)
now follows the child action by default. State receives the row as parent and the target chooses
whether to hide or disable a refused link. The destination still authorizes each request.

If a child URL reverses but its view key is unregistered, direct calls to `ChildContextButton.get_context`
and `cv_get_card_action_data` raise `ViewSetKeyFoundError`. The toolbar catches the lookup error and
omits the button. A checked column also raises. Setting `check_access=False` on that column keeps
the rc1 link.

Ordinary denial follows [Hide or disable inaccessible actions](inaccessible_actions.md): disabled actions have
no usable URL. Read the [Guardian collection-link limits and configuration failures](guardian.md#parent-to-child-collection-links)
for direct-hook and parent-only limitations, unknown ancestry and missing parent declarations that
can fail the host page during rendering.

Eligible child links invoke the selected known ancestor gates before own access, with cache-dependent SQL;
an actor whose own access is denied may pay for those gates as well. The supplied parent is reused without a
parent-row fetch. Subsequent links on the same Python user reuse that parent's loaded grants; distinct parents
need separate loads, and each destination still applies its permission/state rules. Normal requests get fresh
users/checkers; a warm Django model-permission cache does not itself load Guardian object grants. Gate counts
are not fixed SQL counts or latency promises: backend, provider and cache state affect actual costs. See
[permission cost and configuration guidance](context_buttons.md#permission-cost-and-configuration-failures) and
[Guardian grant lifetime](guardian.md#object-grant-lifetime) for normal fresh requests and retained-user guidance.

A missing required parent permission key, a nested operation without requirements, or reached authorization
records routed away from `default` raises `ImproperlyConfigured` while rendering, rather than producing a
hidden/disabled action. Custom-hook exceptions also propagate. Malformed parent policy raises also for an actor
whose own access is denied;
`provider="none"` preserves the helper's early bypass.

Own card actions, sibling links and ordinary row actions also check target-aligned known ancestors before
own permission and state. An earlier denial skips later hooks. Object targets receive their own object for
permission and state. By default, non-object targets receive `None` for own permission and the URL parent for state.
For a nested collection in the card's own ViewSet, `cv_has_access_for_parent` receives the URL parent from guard state.
Unknown higher levels stay unknown without shifting objects or fetching rows. A missing immediate parent
denies a nested link, including on a view without guard state. Own card create actions use the resolved URL
parent; child card actions use the row their URL is built from. Both check all known declared higher gates
before the create hook, including M2M pages with an explicit route parent, without following child relations.
Navbar child items use this aligned ancestry. Each action follows its actual target without key-based
correction. Guardian Cancel also checks known higher gates. Its parent-only non-create branch skips both
`cv_has_access` and `cv_has_access_for_parent`, retaining actor, ancestor and state checks. See
[the parent-only limitation](guardian.md#parent-only-non-create-limitation),
[Link consumer migration](../migrating-1.0.md#link-access-hooks) and
[the narrowed hook meaning](../migrating-1.0.md#link-access-hooks). URL construction is not an access proof;
[full request authorization](nested.md#visible-links-and-buttons) remains authoritative.

| Field | Required | Description |
|---|---|---|
| `child_name` | Yes | The child viewset's `name` |
| `child_key` | No (default `"list"`) | Which view in the child viewset to link to |
| `label` | Yes (for child actions) | Button text — no auto-label for child actions |

## Custom Card Template

Override `cv_card_template` to render model-specific content:

```python
class ProjektCardListView(CardListViewPermissionRequired):
    cv_viewset = cv_projekt
    cv_card_template = "myapp/tags/projekt_card.html"
    cv_card_actions = [...]
```

The template receives `object`, `view`, and `request` in its context. Extend the stock card and fill only the blocks
you need; the card's actions (inline buttons and overflow menu) keep rendering without being repeated:

```html
{% extends "crud_views/tags/card.html" %}

{% block card_title %}{{ object.name }}{% endblock card_title %}

{% block card_content %}
    <p>{{ object.description|truncatewords:20 }}</p>
{% endblock card_content %}
```

| Block | Default | Location and purpose |
|---|---|---|
| `card_root` | empty | first child of the card root, before the card body; for a status stripe or other root content |
| `card_header` | empty | inside the card body, before and outside the heading; for badges or introductory content |
| `card_title` | `{{ object }}` | the text of the `<h5>` heading |
| `card_content` | empty | anything between the heading and the actions, inside the card body |
| `card_actions` | the menu's hidden action forms and the actions container | override only to move or drop the actions |

For an Author with a `pseudonym` field, this template fills both insertion points while inheriting the title and
actions. Save it as the template named by your view's `cv_card_template`. Model values use Django's normal HTML
escaping; leaving either new block unused adds no output.

<!-- card-recipe: insertion-blocks -->
```html
{% extends "crud_views/tags/card.html" %}

{% block card_root %}<div class="author-card-status">{{ object.pseudonym }}</div>{% endblock card_root %}
{% block card_header %}<p class="author-card-intro">{{ object.pseudonym }}</p>{% endblock card_header %}
```

The card's own classes are keys in the [button class table](buttons.md): `card:root` (`card mb-3`), `card:body`
(`card-body`) and `card:title` (`card-title`); the actions container is `card:container`. A theme that puts the actions
in a footer overrides `crud_views/tags/card.html` with its own structure and keeps all five block names:
`card_root`, `card_header`, `card_title`, `card_content`, and `card_actions`. Replacement templates must explicitly
expose the two new blocks at the locations above so inherited project templates can use them. Upstream template
changes cannot update a theme's shadowing copy automatically; the theme owns that adaptation and its action plumbing.

## Filter Integration

Add `ListViewTableFilterMixin` for django-filter support (same pattern as table list views):

```python
from crud_views.lib.views import CardListViewPermissionRequired, ListViewTableFilterMixin


class AuthorCardListView(ListViewTableFilterMixin, CardListViewPermissionRequired):
    cv_viewset = cv_author
    filterset_class = AuthorFilter
    formhelper_class = AuthorFilterFormHelper
    cv_card_actions = [...]
```

### Pinned filter

`CardListView` shares `ListViewTableFilterMixin` with `ListView`, so `cv_filter_pinned = True`
works the same way: the filter renders always-open and the toggle button is hidden. See
[ListView → Always-visible (pinned) filter](list_view.md).

## Ordering

Declare orderable fields with `cv_order_fields`. Depending on how the entries are
written, the card view renders one of two toolbars above the grid.

### Signed choices (single combo, no buttons)

Prefix a field name with `-` (descending) or `+` (ascending) and the direction becomes
part of the choice. The toolbar is then a single "Order by" combo that submits as soon
as a choice is picked. No ascending/descending buttons are rendered.

```python
from crud_views.lib.views import CardListViewPermissionRequired


class BookCardListView(CardListViewPermissionRequired):
    cv_viewset = cv_book
    cv_order_fields = [
        ("-created", "Newest first"),
        ("+created", "Oldest first"),
        ("title", "Title A-Z"),  # plain name in signed mode == ascending
        "-title",  # auto-labelled "Title (descending)"
    ]
    cv_order_default = "-created"
    cv_card_actions = [...]
```

- A list is in **signed mode** as soon as one entry starts with `+` or `-`. Plain names
  in a signed list mean ascending.
- The URL carries the direction in the value: `?order=-created`. Ascending is always
  emitted as the bare name (`?order=created`), never `+created`, because a literal `+`
  in a query string decodes to a space. The `dir` parameter is ignored in signed mode.
- The whitelist is exact: with only `-created` declared, `?order=created` is rejected and
  the default ordering applies.
- The combo preselects the active choice, including the `cv_order_default` when no
  `order` parameter is present.
- Auto-labels for bare signed strings are built from the field's verbose name plus a
  translated "(ascending)" / "(descending)" suffix.
- The auto-submit is wired by `viewset.js` through `data-cv-action="submit-on-change"`,
  so it works under a strict CSP without inline handlers.

### Field plus direction buttons

Plain names keep the classic toolbar: an "Order by" combo plus an ascending/descending
button pair. To apply a sort, pick a field and click the ↑ or ↓ button.

```python
class BookCardListView(CardListViewPermissionRequired):
    cv_viewset = cv_book
    cv_order_fields = ["title", ("price", "Price")]  # str or (name, label)
    cv_order_default = "title"  # leading "-" => descending
    cv_card_actions = [...]
```

### Attributes

| Attribute | Type | Default | Description |
|---|---|---|---|
| `cv_order_fields` | `list[str \| tuple[str, str]]` | `[]` | Orderable fields. A string uses the model field's verbose name as the label; a `(name, label)` tuple sets an explicit label. A `+`/`-` prefix on the name encodes the direction and switches the view to signed mode. The combo is hidden when empty. |
| `cv_order_default` | `str \| None` | `None` | Ordering applied when no valid `order` parameter is present. Leading `-` means descending (e.g. `"-created"`). |
| `cv_order_param` | `str` | `"order"` | GET parameter name for the field (signed mode: the signed value). Change it if a model field is literally named `order`. |
| `cv_order_dir_param` | `str` | `"dir"` | GET parameter name for the direction (`asc`/`desc`). Only used with plain names. |

The selected value is **whitelisted** against `cv_order_fields`, so an arbitrary
`?order=` value can never reach `order_by()`.

## Paging

Set Django's `paginate_by` to enable pagination. A Bootstrap pagination control renders
below the grid; its links preserve the active filter and order.

The previous and next arrows are the `page-previous` and `page-next` [icons](icons.md), so a theme swaps them through
`CRUD_VIEWS_ICONS` or `register_icons()` without overriding the template. Each arrow carries a visually hidden,
translated label; the current page has `aria-current="page"`, and a disabled end is a link without `href` and with
`aria-disabled="true"`. The label's class is the `pagination:hidden-label` key of the
[class table](buttons.md#the-class-table) (default `visually-hidden`), shared with the
[table pagination](list_view.md#pagination).

```python
class BookCardListView(CardListViewPermissionRequired):
    cv_viewset = cv_book
    paginate_by = 12
    cv_card_actions = [...]
```

## Filter, Order & Paging Coexistence

Filter, order, and page all live in the URL query string and never clobber each other:

- The order toolbar carries the active filter as hidden inputs.
- The filter form carries the active order/direction as hidden inputs.
- Pagination links carry both the filter and the order.

When `cv_filter_persistence` is enabled (the default), the whole query string — filter
**and** order — is stored in the session and restored on the next visit. Resetting the
filter keeps the active order.

## List Key Fallback

When a ViewSet has a registered `"card"` view but no registered `"list"` view, keys that reference `"list"`
(such as `cv_success_key`, `cv_success_keys`, `cv_cancel_key`, `cv_cancel_keys`, and the default "home"
context button) automatically fall back to `"card"`. No manual overrides needed. Standard forms use
`cv_cancel_keys="auto"`, accepting registered list/card origins. Card actions carry the eligible origin
and signed query capture (including filters, ordering, page, repeated and empty values). An explicit
allowed `"list"` key also accepts the card origin when no list exists; explicit `None` or `[]` keeps
static cancellation. Cancel restores the captured query and, when persistence is enabled, remembers
that restored state. An explicit empty capture clears that list's memory. Destination access is checked;
if neither origin nor fallback is accessible, Cancel is omitted. See
[Dynamic cancel target](update_view.md#dynamic-cancel-target) and [query settings](settings.md#origin-parameter).
`cv_success_keys` stays independently configured and successful redirects do not restore Cancel query state.

This means a ViewSet with only a `CardListView` works out of the box — CreateView,
UpdateView, and DeleteView all redirect to the card view after success.
The cards-first recipe above already registers cards as `"list"`, so it does not use this fallback.

## Guardian (Per-Object Permissions)

```python
from crud_views_guardian.lib.views import GuardianCardListViewPermissionRequired


class AuthorCardListView(GuardianCardListViewPermissionRequired):
    cv_viewset = cv_author  # must be a GuardianViewSet
    cv_card_actions = [...]
```

The queryset is automatically filtered to objects the user has per-object view permission on.

!!! tip "Many actions?"
    Fold the less common actions into a `⋯` dropdown: see [Action menus](action_menus.md).
