# Migrating to 1.0.0

1.0.0 collects the breaking changes and theme-compatibility work of 0.30.0 and of the releases since. This page is
the route from **0.29.x or 0.30.x** to 1.0.0. Start with Who this is for, run the checks, then review the silent-break
checklist. The remaining changes are grouped by the area you need to update, with experimental navigation last.
The [CHANGELOG](https://github.com/jacob-consulting/django-crud-views/blob/main/CHANGELOG.md) stays the complete record,
ordered by release and issue.

- [Who this is for](#who-this-is-for)
- [Step zero: run the checks](#step-zero-run-the-checks)
- [Silent breaks](#silent-breaks)

**Base template and settings**

- [An app on the stock bootstrap5 theme](#an-app-on-the-stock-bootstrap5-theme)
    - [Base template and your own templates](#base-template-and-your-own-templates)
    - [Settings](#settings)
    - [Views and Python code](#views-and-python-code)
- [Developer-only manage diagnostics](#developer-only-manage-diagnostics)
- [System check identifiers](#system-check-identifiers)

**Views and Python code**

- [Request checks and action state](#request-checks-and-action-state)
- [Link access hooks](#link-access-hooks)
    - [Generated breadcrumb links](#generated-breadcrumb-links)
    - [Built-in table links](#built-in-table-links)
    - [Link-consumer changes](#link-consumer-changes)
- [Child-link parent permissions](#child-link-parent-permissions)
- [Default model managers](#default-model-managers)
- [Resource manage registration](#resource-manage-registration)
- [Numbered column custom renderers](#numbered-column-custom-renderers)
- [Workflow validation and database alignment](#workflow-validation-and-database-alignment)
- [Dynamic Cancel navigation](#dynamic-cancel-navigation)
- [Conditional groups and formset lifecycle](#conditional-groups-and-formset-lifecycle)
- [Request authorization and Guardian configuration](#request-authorization-and-guardian-configuration)
    - [Ancestor authorization for nested ViewSets](#ancestor-authorization-for-nested-viewsets)
    - [Copied delete templates with incomplete previews](#copied-delete-templates-with-incomplete-previews)
- [Ordered-view permission class rename](#ordered-view-permission-class-rename)

**Templates and markup**

- [Ordinary formset row cards](#ordinary-formset-row-cards)
- [Structured manage cards](#structured-manage-cards)
- [Explicit header-icon suppression](#explicit-header-icon-suppression)
- [Object-detail values and help](#object-detail-values-and-help)
- [Action tooltips](#action-tooltips)
- [Presentation contracts](#presentation-contracts)
    - [Removed card label keyword](#removed-card-label-keyword)
- [Form ownership and theme adoption](#form-ownership-and-theme-adoption)
- [Form buttons](#form-buttons)

**JavaScript**

- [Modal adapter completed-hide lifecycle](#modal-adapter-completed-hide-lifecycle)

**Downstream themes**

- [A downstream theme](#a-downstream-theme)

**Experimental**

- [Experimental navigation adoption](#experimental-navigation-adoption)

## Who this is for

- **An app on the stock bootstrap5 theme.** You override no crud_views template, but you have a base template,
  settings, views, maybe a Python override or some JavaScript, and CSS or tests that select on the markup. Read
  [Step zero](#step-zero-run-the-checks), [An app on the stock bootstrap5 theme](#an-app-on-the-stock-bootstrap5-theme)
  and [Silent breaks](#silent-breaks).
- **A downstream theme**, such as `crud_views_tabler`, that ships its own copies of crud_views templates. Read all of
  it: a theme is also an app.
- **An app on django-guardian**, one that shows delete previews with `cv_show_related_objects`, or one whose clients
  send HTTP `DELETE`: also read
  [Request authorization and Guardian configuration](#request-authorization-and-guardian-configuration).

Each step says what changed between 0.29.x and 1.0.0, not the route through 0.30.0. Steps marked **[0.30]** came
with the icon registry in 0.30.0: if you are already on 0.30.0, skip them.

## Step zero: run the checks

**Refresh dependency constraints first** ([#448](https://github.com/jacob-consulting/django-crud-views/issues/448)).
Update pinned requirements or lock files to satisfy these raised minimum versions:

| Dependency | Previous minimum | New minimum | Applies to |
|---|---|---|---|
| Django | 4.2.0 | 4.2.8 | Core |
| Pydantic | 2.2.1 | 2.9.0 | Core |
| typing-extensions | 4.7.1 | 4.12.0 | Core; required by the tested Guardian version on Python 3.12 |
| django-polymorphic | 3.1.0 | 4.6.0 | `polymorphic` extra |
| django-guardian | 2.4 | 3.3.1 | `guardian` extra |

Keep your selected extras when regenerating the lock file and reinstalling. The changes address migration
diagnostics, lazy-label JSON schemas, polymorphic import/deletion behavior and Guardian permissions/query
budgets; they add no upper bounds. The manual `manage_report_floor` command now uses Pydantic 2.9.0 and
still requires a fresh `CV_MANAGE_SCHEMA_EXPORT_DIR` on Django 5.2.

Upgrade, then run

```shell
python manage.py check
```

and fix everything it reports. Most removed settings and renamed values fail a system check with the replacement in
the message:

| Code | Raised when | Do this |
|---|---|---|
| `crud_views.E350` **[0.30]** | a removed icon setting is still defined: `CRUD_VIEWS_ACTIONS_MENU_ICON`, `CRUD_VIEWS_FILTER_ICON`, `CRUD_VIEWS_OBJECT_DETAIL_ICONS_LIBRARY`, `_ICONS_CLASS`, `_ICONS_TYPE`, `_ICONS_PREFIX`, `CRUD_VIEWS_OBJECT_DETAIL_NAMED_ICONS` | move the value into `CRUD_VIEWS_ICONS`, see [Settings](#settings) |
| `crud_views.E360` | `CRUD_VIEWS_FILTER_RESET_BUTTON_CSS_CLASS` is still defined | `CRUD_VIEWS_BUTTON_CLASSES = {"form:filter-reset": "..."}` |
| `viewset.E250` | `cv_modal_size` is a Bootstrap class such as `"modal-lg"` | use the token: `""`, `"sm"`, `"lg"` or `"xl"` |
| `viewset.E263` | an effective `cv_get_related_objects()` override remains | use the [safe provider and display filter](#safe-deletion-preview-overrides); runtime rejects it without invocation |
| `viewset.E264` | an inspectable model `delete` cannot bind keyword `using` | accept/forward `using` or `**kwargs`; [opaque methods fail at runtime](#delete-method-signatures-and-database-selection) |
| `crud_views.E109` | invalid raw `CRUD_VIEWS_DELETE_PREVIEW_LIMIT`, even with a valid view override | use a positive integer or explicit `None`; project value is startup-captured |
| `viewset.E265` | invalid explicit/inherited `cv_delete_preview_limit` | use a positive integer, explicit `None`, or omit to inherit project; invalid effective values also raise `ImproperlyConfigured` on GET/POST |
| `viewset.W246` **[0.30]** | an object detail group `icon` uses a `prefix:` that is not registered | register the library in `CRUD_VIEWS_ICON_LIBRARIES`, or fix the prefix |

Two removals raise at runtime instead, the first time the page renders:

- `TypeError` from a `cv_get_context()` override with the old signature: see
  [Views and Python code](#views-and-python-code).
- A validation error for removed `CardAction.no_label`: see [Removed card label keyword](#removed-card-label-keyword).

A `GuardianViewSet(..., cv_guardian_accept_global_perms=...)` fails earlier still, with a Pydantic `ValidationError`
when the module that builds it is imported: see
[The GuardianViewSet global-permission key](#the-guardianviewset-global-permission-key).

The new features bring their own checks. They only fire on a misconfigured new setting or attribute, so an upgraded
project that uses none of them never sees them: `crud_views.E351`, `E354`, `E355`, `E356`, `W352`, `W353`, `W357`
([icon libraries](reference/icons.md)), `crud_views.E361`, `W362` ([button classes](reference/buttons.md)),
`viewset.E209` ([variants](reference/buttons.md)), `viewset.E210` ([card label mode](reference/card-list-view.md)),
`crud_views.E106`, `viewset.E211`, `W291` ([toolbar and row label modes](reference/action_menus.md)),
`crud_views.E108` ([label-mode defaults](reference/settings.md#label-mode-configuration)). The form label-mode maps
reuse `crud_views.E106`, `viewset.E210`, `E211`, `W291` and `W292` ([Form checks](reference/action_menus.md#form-checks)).

`crud_views.E108` reports a `CRUD_VIEWS_LABEL_MODE_DEFAULTS` that is not a dict, a key that is not a button location
(`"context"`, `"list"`, `"card"`, `"form"`, `"bulk"`) and a mode that is not exactly `"label"`, `"icon"` or `"both"`. At render an
unknown key is ignored. An invalid mode raises `ValueError` in strict mode (`CRUD_VIEWS_STRICT`, which defaults to
`DEBUG`); otherwise it logs one warning and the location falls back to its theme registration, then its package floor.

A clean `check` is not the end: some changes render differently and raise nothing. They are collected under
[Silent breaks](#silent-breaks).

System checks also miss old [workflow conflict handlers](#concurrent-workflow-saves),
[calls to `state_increment()`](#removed-state-increment) and [copied workflow templates](#workflow-action-body).

## Silent breaks

- [ ] Short action titles replace full context/list icon titles, and context-menu native titles are removed;
  migrate copied button/menu leaves and title assertions immediately ([Action tooltips](#action-tooltips)).

Review these changes to rendering and request behavior even when `manage.py check` reports no issues.

**In your project:**

- [ ] **[0.30]** Object detail group icons with a bare name (`icon="truck"`) render an invisible `<i class="truck">`:
  use `"fas:truck"` ([Views and Python code](#views-and-python-code)).
- [ ] `cv.cvModalOpen(url, "modal-lg")` and `data-cv-modal-size="modal-lg"` open the default size: use `"lg"`
  ([JavaScript](#javascript)).
- [ ] Hand-listed static files without `crud_views/js/adapters.js` lose the modal, filter and tooltip behaviour and
  alert dismissal ([Base template and your own templates](#base-template-and-your-own-templates)).
- [ ] A script that replaces the whole `cv.adapters` map after core loads without an `alert` entry makes every alert
  close button throw ([Hooks instead of copies](#hooks-instead-of-copies)).
- [ ] **[0.30]** Hand-listed static files without `crud_views/css/icons.css` lose the menu icon width.
- [ ] **[0.30]** An overridden `cv_get_filter_icon()` is no longer called ([Views and Python code](#views-and-python-code)).
- [ ] CSS, JavaScript selectors and tests that match the old markup: sort icons, pagination
  (`.disabled > span.page-link`, `&laquo;` / `&raquo;`), `d-none`, button attribute order and class strings,
  formset control titles, empty button containers that no longer render, the alert close control's
  `data-bs-dismiss="alert"` ([CSS and tests that select on markup](#css-and-tests-that-select-on-markup)).
- [ ] Card buttons show their icon next to the label, and card actions without a `variant` take the target view's
  variant ([Views and Python code](#views-and-python-code)).
- [ ] Form buttons are `<button>` elements: selectors and tests on `input[type="submit"]` or `input[name="reset"]` find
  nothing ([Markup and submitted data](#markup-and-submitted-data)).
- [ ] A form button value or label written as template code (`{{ request.user }}`) shows that text
  ([Values are literal text](#values-are-literal-text)).
- [ ] `helper.inputs = []` on a filter helper no longer hides Apply and Reset and drops the hidden sort inputs
  ([Filter helpers](#filter-helpers)).
- [ ] Check whether a `cv_action_enabled` override now causes a 403 on a direct URL or form submission.
  Review any existing `cv_check_request` methods ([Request checks and action state](#request-checks-and-action-state)).
- [ ] Review overrides that read the parent or page object from `obj`, `cv_has_access` overrides on a nested
  Guardian create or queryset-only Guardian composition, and `cv_get_parent_object()` overrides on a nested
  Guardian child list view ([Link access hooks](#link-access-hooks)).
- [ ] Check tables with a restricted user. Refused detail links become text and refused child cells can
  skip a custom template ([Built-in table links](#built-in-table-links)).
- [ ] On a nested Guardian create, `cv_has_access` denies every argument; use `cv_create_has_access` for an
  explicit concrete-compatible parent first, or a declared-model foreign-key own child fitting solely as a child.
  Pass `folder.parent` explicitly for a Folder's containing row. Package controls use the request-resolved URL parent, and the
  documented filter and object-only denials remain ([Nested Guardian create access](#nested-guardian-create-access)).
- [ ] A model whose filtered `objects` manager is not its default manager shows the rows that `objects` hid, in
  lists and at object URLs ([Default model managers](#default-model-managers)).
- [ ] A custom `cv_filter_related_objects` that returns `related.protected` unfiltered shows labels the user may not
  view ([Delete previews and protected objects](#delete-previews-and-protected-objects)).

**In a theme, or in project template overrides:**

- [ ] An older `view_workflow.action.html` copy can hide a save conflict when no steps remain.
  Update the [workflow action body](#workflow-action-body).
- [ ] A `tags/messages.html` copy renders `class="alert alert-"` with an empty body
  ([Templates to delete](#templates-to-delete)).
- [ ] A `tags/alert.html` copy with `data-bs-dismiss="alert"` closes only through Bootstrap's JavaScript and ignores
  `cv.adapters.alert` ([Contract changes](#contract-changes-in-templates-you-still-override)).
- [ ] A copy of a form page's content template uploads no files on create and custom-form pages
  ([Templates to delete](#templates-to-delete)).
- [ ] Copies of `tags/button_submit.html`, `tags/button_cancel.html`, `tags/button_delete.html` and `tags/icon.html`
  are no longer rendered ([Templates to delete](#templates-to-delete)).
- [ ] A `tags/button/container.html` copy that reads `cv_container_tag` renders `<>`, and a logic-template copy that
  passes `cv_container_tag` loses its tag ([Contract changes](#contract-changes-in-templates-you-still-override)).
- [ ] A `tags/card_action.html` copy that branches on `cv_no_label` shows the label on icon-only buttons
  ([Templates to move](#templates-to-move)).
- [ ] Markup moved into a leaf with its 0.29 keys renders `href=""` and no icon ([Templates to move](#templates-to-move)).
- [ ] A `tags/actions_menu_item_label.html` copy no longer changes the stock menu
  ([Templates to move](#templates-to-move)).
- [ ] **[0.30]** `<i class="{{ cv_icon_action }}">` (or `cv_icon_header`, `cv_menu_icon`) renders an invisible icon
  ([Contract changes](#contract-changes-in-templates-you-still-override)).
- [ ] `tags/actions_menu.html` and `tags/actions_menu_toggle.html` copies that read `cv_menu_wrapper_class` or
  `cv_toggle_class` render an empty `class` ([Contract changes](#contract-changes-in-templates-you-still-override)).
- [ ] A `tags/context_action_filter.html` copy shows no icon (0.29) or the wrong icon after the first click (0.30),
  and a copy that still ignores `cv_label_mode` stays icon-only where the project configures `"both"` or `"label"`
  for the toggle ([Contract changes](#contract-changes-in-templates-you-still-override),
  [The filter toggle](reference/context_buttons.md#the-filter-toggle)).
- [ ] A `formsets/control.html` copy without `data-cv-class` / `data-cv-class-danger` no longer recolours the delete
  toggle ([Contract changes](#contract-changes-in-templates-you-still-override)).
- [ ] A custom form-button template that reads `input.value` renders empty attributes, and an override of crispy's
  `layout/baseinput.html` no longer styles the package form buttons ([Custom button templates](#custom-button-templates)).
- [ ] A `view_card.content.html` copy keeps the untranslated "No items found." ([Hooks instead of copies](#hooks-instead-of-copies)).
- [ ] A `view_delete.content.html` or `snippets/delete/related_objects.html` copy that tests `protected_objects`
  hides the blocked-deletion notice when the user may view no protected object
  ([Delete previews and protected objects](#delete-previews-and-protected-objects)).
- [ ] A copied protected list that treats entries as model instances, or passes them as generic alert `items=`,
  must use `node.obj`/`node.url` and an independent `body_template` inside the shared alert
  ([complete copied-template migration](#copied-delete-templates-with-incomplete-previews)).
- [ ] A Guardian manage template that reads `guardian_config.cv_guardian_accept_global_perms` renders an empty cell
  ([The Guardian manage page](#the-guardian-manage-page)).

## An app on the stock bootstrap5 theme

Your base template, settings, views, JavaScript, and the CSS and tests that select on markup.

### Base template and your own templates

- **If your base template uses `django_bootstrap5`:** crud_views no longer depends on `django-bootstrap5`, so it is
  no longer installed for you. Replace `{% bootstrap_messages %}` with `{% cv_messages %}` from the `crud_views` tag
  library; it renders the same `django.contrib.messages` queue as Bootstrap 5 alerts
  ([Flash messages](reference/messages.md), [#221](https://github.com/jacob-consulting/django-crud-views/issues/221)). If you keep other tags such as `{% bootstrap_css %}` or
  `{% bootstrap_javascript %}`, add `django-bootstrap5` to your own dependencies and keep `django_bootstrap5` in
  `INSTALLED_APPS`. Without either, `{% load django_bootstrap5 %}` raises `TemplateSyntaxError`.
- **If you list crud_views' static files by hand** instead of rendering `{% cv_css %}` / `{% cv_js %}` or using
  `cv_sources()`: add `crud_views/css/icons.css` **[0.30]** (it provides `.cv-icon-fw` for the menu icons) and put
  `crud_views/js/adapters.js` before every other crud_views script ([JavaScript](reference/javascript.md#what-the-scripts-need)).
- **If your templates use `{% cv_submit_button %}`, `{% cv_cancel_button %}` or `{% cv_delete_button %}`:** the tags
  and their templates are gone. The crispy forms build their buttons with `Submit`, `Button` and `Reset` from
  `crud_views.lib.crispy` ([Forms](reference/buttons.md#forms)).
- **If your templates use `{% cv_filter_icon %}`, `{% cv_header_icon_class %}` or `{% cv_filter_icon_class %}`,
  or `{% include "crud_views/tags/icon.html" %}` [0.30]:** render the icon with `{% cv_icon "filter" %}`, or
  `{% cv_icon value css="me-2" %}` for any icon value ([Icons](reference/icons.md)).
- **If your templates use the `cv_is_true`, `cv_is_false` or `cv_is_list` filters:** they are removed together with
  the unused `crud_views/detail/` templates ([#217](https://github.com/jacob-consulting/django-crud-views/issues/217)).

### Settings

**Icon settings [0.30]** (`crud_views.E350`). The icons now come from one table, `CRUD_VIEWS_ICONS`
([Icons](reference/icons.md#crud_views_icons)). Before, in 0.29:

```python
CRUD_VIEWS_ACTIONS_MENU_ICON = "fa-solid fa-bars"
CRUD_VIEWS_FILTER_ICON = "fa-solid fa-magnifying-glass"
```

After, in 1.0:

```python
CRUD_VIEWS_ICONS = {"actions-menu": "fas:bars", "filter": "fas:magnifying-glass"}
```

The `CRUD_VIEWS_OBJECT_DETAIL_ICONS_*` settings and `CRUD_VIEWS_OBJECT_DETAIL_NAMED_ICONS` are gone too. Object
detail now uses Font Awesome like the rest of the package. To keep Bootstrap Icons there:

```python
from crud_views.lib.icons import BOOTSTRAP_ICONS

CRUD_VIEWS_ICONS = {k: BOOTSTRAP_ICONS[k] for k in ("boolean-true", "boolean-false", "property-detail", "text-icon")}
```

`CRUD_VIEWS_ICONS = BOOTSTRAP_ICONS` switches every icon of the package to Bootstrap Icons
([Bootstrap Icons preset](reference/icons.md#bootstrap-icons-preset)).

**`CRUD_VIEWS_FILTER_RESET_BUTTON_CSS_CLASS`** (`crud_views.E360`) moves into the button class table:
  `CRUD_VIEWS_BUTTON_CLASSES = {"form:filter-reset": "btn btn-secondary"}` ([Buttons](reference/buttons.md#crud_views_button_classes)).

### Views and Python code

**If you override `cv_get_context()`:** it takes a keyword-only `location`, and every button path passes it. An
override with the old signature raises `TypeError` on the first toolbar. Accept it and pass it on ([#216](https://github.com/jacob-consulting/django-crud-views/issues/216)):

```python
def cv_get_context(self, key=None, obj=None, user=None, request=None, *, location=None):
    context = super().cv_get_context(key, obj, user, request, location=location)
    ...
    return context
```

The other changes to views:

- **`cv_modal_size`** (`viewset.E250`) takes the tokens `""`, `"sm"`, `"lg"` and `"xl"`: `cv_modal_size = "modal-lg"`
  becomes `cv_modal_size = "lg"` ([Modals](reference/modals.md)).
- **Remove obsolete `cv_no_label` template context** from overrides and use `cv_label_mode`
  (`"label"`, `"icon"` or `"both"`). Stray legacy context is harmless and unprojected; the obsolete guard is gone.
  Python `CardAction.no_label` is rejected on presence, including `False`; see the
  [replacement recipe](#removed-card-label-keyword).
- **Card buttons show their icon next to their label** ([#213](https://github.com/jacob-consulting/django-crud-views/issues/213)). To get the 0.29 label-only buttons back on every card
  view of the project, set `CRUD_VIEWS_LABEL_MODE_DEFAULTS = {"card": "label"}` in your settings. For one view, set
  `cv_card_actions_label_mode = "label"` on the card view; for one button, `CardAction(label_mode="label")`
  ([Label mode](reference/card-list-view.md#label-mode)). An unknown value fails `viewset.E210`, an unknown setting
  entry `crud_views.E108`.
- **Card label-mode attribute:** `CardListView.cv_card_actions_label_mode` now reads `None` by default instead of
  the resolved string `"both"`; `None` means the `"card"` entry of `CRUD_VIEWS_LABEL_MODE_DEFAULTS`
  ([setting](reference/settings.md#label-mode-configuration),
  [resolution](reference/action_menus.md#card-label-mode-resolution)). Without
  configuration cards still resolve to `"both"` and render as before, but this is a Python-level change: a subclass,
  override or template that reads the raw attribute as a mode now gets `None`.
  `cv_get_card_actions_label_mode()` resolves class-level defaults and stays callable on the class; calling it
  through an instance still reads class configuration. Read the effective per-action `cv_label_mode` stamped on
  the button context or returned by `cv_get_card_action_data()`. A view that assigns the attribute on a class or
  instance keeps its choice, including `as_view()` and per-request assignment. `CardAction(label_mode="icon")`
  renders icon-only.
- **`CardAction.variant` defaults to the target view's variant.** A card action pointing at a create view without an
  explicit `variant` now renders `btn-primary`; set `variant="secondary"` to keep the 0.29 look
  ([Variants](reference/buttons.md#variants)).
- **Object detail group icons [0.30] are no longer prefixed for you.** `icon="truck"` must become
  `icon="fas:truck"` (or `"bi:truck"`), or `"truck"` must be added to `CRUD_VIEWS_ICONS`. Nothing flags a bare name:
  it is read as a raw CSS class and renders an invisible `<i class="truck">`
  ([Groups](reference/object_detail_configuration.md#groups)).
- **If you override `cv_get_filter_icon()` on a list or card view [0.30]:** nothing calls it any more, and nothing
  says so. The filter toggle and the filter panel header both use the `filter` icon; set
  `CRUD_VIEWS_ICONS["filter"]` instead.
- `cv_icon_action` and `cv_icon_header` on your views need no change: a raw CSS class such as
  `"fa-solid fa-truck"` still renders as before. Semantic names (`"detail"`) and `prefix:name` values
  (`"fas:truck"`) work too ([Icon values](reference/icons.md#icon-values)).

## Developer-only manage diagnostics

Issue [#361](https://github.com/jacob-consulting/django-crud-views/issues/361) changes who may open core and Guardian manage pages.
Previously the setting could admit users without membership, and group membership could override `"no"`.
Now every manage request requires an active, authenticated member of `CRUD_VIEWS_MANAGE_GROUP`
(default `CRUD_VIEWS_MANAGE`). Staff and superusers must also join explicitly; DEBUG alone grants no access.

| `CRUD_VIEWS_MANAGE_VIEWS_ENABLED` | Current behavior |
|---|---|
| `"yes"` (new default, previously `"debug_only"`) | Active authenticated configured-group member, with either DEBUG value |
| `"debug_only"` | The same membership/actor requirements AND `DEBUG=True` |
| `"no"` | Hard off for everyone, including members and superusers |

Denied manage controls are hidden even where ordinary denied actions are configured to be disabled. The URLs
remain registered and enforce the same denial on direct requests. Ordinary CRUD permissions, Guardian object
grants and nested ancestor checks remain independent: membership grants diagnostics, not application reads or
writes, and does not bypass a protected ancestor. Custom manage subclasses should retain the inherited policy;
review any overrides of permission or access methods.

After upgrading, run:

```shell
python manage.py migrate
python manage.py cv_manage_group
```

The repeat-safe command creates only the configured group and reports whether it was created or already present.
It respects a custom `CRUD_VIEWS_MANAGE_GROUP`, works with `DEBUG=False`, and preserves existing memberships and
permissions. It creates no users and assigns no membership or grants. Use Django admin or your application's
setup to add the intended active developer users to that group and grant their required application reads
separately. Select `"no"` to disable diagnostics entirely, or `"debug_only"` to restrict members to debug mode.
See [manage settings](reference/settings.md#manage-diagnostics).

Current-user permission results describe the signed-in account. There is no impersonation: developer's results
are not Alice's results. To diagnose Alice, temporarily add Alice to the configured group, sign in as Alice,
inspect her results, and remove the membership afterwards. Alice herself can open diagnostics during that interval.

The example seed now publishes `developer/developer` alongside Alice/Bob. It creates an active, nonstaff,
nonsuperuser member with explicit model/resource reads and Guardian object reads for the seeded Documents,
Notes, Projects, Tasks and Milestones, including protected ancestors. These are bounded seeded grants, not
automatic permissions for future production objects. Repeated seeds reuse accounts/data and restore demo
passwords. Conflicting customized developer flags or user/group/object grants raise an actionable error. The full
seed command rolls back its database changes, including new accounts, password resets, memberships, and grants,
while preserving pre-existing credentials and grants for deliberate operator resolution; see the
[full seed/conflict contract](getting_started/demo.md#developer-account-and-seeded-reads).
Public demo credentials belong only to the examples. Consumer membership setup is separate; no deployed
application has been automatically upgraded or provisioned by this change.

Example actions also now choose write permissions explicitly: Contact reminder requires
`custom_form.change_contact`, invitation requires `custom_form.add_contact`, and flash notification composer
requires `flash_messages.add_notice`. Both GET and POST are gated. Alice/Bob retain their abilities; developer
may read permitted surfaces and inspect diagnostics but cannot execute these actions or open the composer.
The reusable custom-form defaults are unchanged; copied example declarations should carry their explicit
`cv_permission` values. See [custom forms](reference/custom_form_view.md).

## System check identifiers

Issue [#447](https://github.com/jacob-consulting/django-crud-views/issues/447) separates two icon warnings so
each condition can be silenced independently. The checks keep their existing messages, severity and behavior.

| Condition | Old ID | New ID |
|---|---|---|
| A `CRUD_VIEWS_ICONS` entry points to another semantic name (unsupported alias chaining) | `crud_views.W352` | `crud_views.W357` |

Update `SILENCED_SYSTEM_CHECKS` according to the condition you intended to silence:

- **Aliases only:** replace `crud_views.W352` with `crud_views.W357`.
- **Unknown prefixes only:** keep `crud_views.W352`.
- **Both conditions:** retain `crud_views.W352` and add `crud_views.W357`.

For example, silencing both now uses `SILENCED_SYSTEM_CHECKS = ["crud_views.W352", "crud_views.W357"]`.
To fix an alias, give the entry a concrete `prefix:name` value or raw CSS class; to fix an unknown prefix,
correct the prefix or register its library. See [icon values and checks](reference/icons.md).

## Request checks and action state

After rc1, a request that used to succeed can return **403** when `cv_action_enabled(user, obj)`
returns `False`. This affects plain views, top-level Guardian lists and nested queryset-only Guardian lists,
including card lists. For example, an editor can open a draft and then lose the right to submit it
when another user publishes it.

The new state check runs on supported action methods, including GET and POST where available.
Earlier denials, redirects and 404s keep their precedence. The project hook can still stop `OPTIONS`
and unsupported methods. If it continues, both skip the new state check and keep the usual `Allow`
header. An unsupported method returns 405.

1. **Review state overrides**, including inherited ones. Move presentation-only choices to the
   controls that render the action. Keep rules that should block the request in `cv_action_enabled`.
   Test the direct URL and resubmit a form after changing the object's state.
2. **Check for name collisions.** If a view or mixin already defines `cv_check_request`, rename
   unrelated methods or adapt the signature and return value to the new
   [request hook](reference/permissions_and_access.md#request-authorization).
   `cv_check_request(self) -> HttpResponse | None` runs once when reached, after ancestor admission and
   before the handler. Return `None` to continue or an HTTP response to stop. A Boolean is invalid.
   Raise `PermissionDenied` for 403 or `Http404` for 404. In a cooperative mixin return
   `super().cv_check_request()` on success.
3. **Move project authorization into the hook.** Replace private guard calls and repeated handler checks.
   Use `self.cv_get_parent_object()` for the admitted parent or `self.cv_get_action_object()` for the
   action target. Apply the same rule on links and direct requests. Keep the link check in
   `cv_has_access` or `cv_has_access_for_parent` as appropriate. The request never calls them automatically.
4. **Preserve existing permission checks.** Overriding core `has_permission()` without delegating to
   `super()` skips its model permission and state checks. Bypassing Guardian `get_object()` skips its
   object permission and state checks. Keep those paths intact and remove redundant manual state checks
   where the framework already enforces the rule.

On a plain Resource object view, an overridden state check can add a remote loader read before the
handler loads the item again. On `ManageView`, project checks and overridden state follow the existing
settings and group gate.

Review static policy descriptions if you add a project check. A plain view can still report
`kind="none"`, and opaque redirects can produce a trace error. See the
[diagnostic limits](reference/manage.md#diagnostic-limits) and the earlier
[request authorization and Guardian configuration changes](#request-authorization-and-guardian-configuration).

## Link access hooks

Issue [#407](https://github.com/jacob-consulting/django-crud-views/issues/407) narrows the object passed to the two public hooks before 1.0 freezes their contracts. Issue [#412](https://github.com/jacob-consulting/django-crud-views/issues/412)
moves the remaining package link consumers to the same private check; [#413](https://github.com/jacob-consulting/django-crud-views/issues/413) removes the Guardian create,
queryset-only and higher-ancestor Cancel exceptions described below. Issue [#414](https://github.com/jacob-consulting/django-crud-views/issues/414) publishes
[check_link_access](reference/link_access.md) for a complete direct link decision with validated caller inputs.
Issue [#419](https://github.com/jacob-consulting/django-crud-views/issues/419) checks generated breadcrumb destinations as described below.
There is no public accessor for resolved ancestors; callers supply the objects they have.

For #407 overrides, move parent-based permission for nested collections from `cv_has_access` to
`cv_has_access_for_parent`. Nested Guardian creates keep their separate `cv_create_has_access` hook.
See [Permission by parent](reference/link_access.md#permission-by-parent) for a project example.
The destination must enforce the same rule independently on every request.

`cv_has_access(user, obj)` still receives only the target view's own object or `None` for a collection.
`cv_action_enabled(user, obj)` receives the object the destination request uses: its own object for an object
view, its immediate parent for a nested list or create, and `None` for a top-level list or create.

The table shows the default behavior after #407. For nested collections, the default
`cv_has_access_for_parent(user, parent_obj)` calls `cv_has_access(user, None)` once. An override replaces
that check unless you call `super()` to retain it. **Own** means the target's own object, **parent**
its immediate parent, and **page/row** the
object on the page hosting the control. **Request object** means own, parent or `None` by the rule above.
The Guardian create hook, parent-only limitation and case without a resolved parent are explained below.

| Control | `cv_has_access` receives: before → now | `cv_action_enabled` receives: before → now | State evaluation now |
|---------|---------------------------------------|-------------------------------------------|----------------------|
| Child context button and child card action | Parent → `None` | Parent → parent | After permission |
| Object navbar child item | Parent → `None` | Parent → parent | After permission |
| Context button and row action | Page/row → own or `None` | Page/row (parent for nested create) → request object | After permission |
| Parent button | Parent → own or `None` | Parent → request object | After permission |
| Sibling button | `None` → `None` | `None` → shared parent | After permission |
| Non-child card action | Row → own or `None` | Row (parent for nested create) → request object | After permission |
| `cv_context_has_permission` filter | Page → own or `None` | Not called → not called | Permission only |

### Generated breadcrumb links

Generated non-active container and object destinations now invoke the exact registered target's permission
and state hooks through the private full check. This covers the current ViewSet and every ancestor.
Parent gates precede own permission, and permission denial skips state. Either denial keeps the label in
place with `url_name=None` and resolved `url=None`, so stock and custom renderers consuming
`Breadcrumb.resolve_items()` receive no denied URL. For example, an editor can open the Book list and edit
page while Book detail denies: **Home / Books / A Wizard of Earthsea / Edit** keeps the title as text and
Home/Books as links. Existing list/card routing, custom object keys and missing-target behavior are retained.

Projects own prefixes from `CRUD_VIEWS_BREADCRUMB_PREFIX` and `cv_breadcrumb_prefix()`, even a prefix pointing
to the same denied destination. The active item retains its URL data and self URL where present without
invoking its target's access hooks. Only the final item has `aria-current="page"` in stock markup.
Request authorization and membership checks remain authoritative; no request policy changes. The
[parent-only Guardian limitation](#parent-only-guardian-limitation) also applies to these ordinary links.

Guarded builds reuse the exact ancestor instances for labels and checks, with zero additional ancestor-row
reads. Direct builder calls without guard state retain one parent-scoped read per required label ancestor
and supply those same objects to the check; a mismatched Book/Publisher chain still raises 404. This is
separate from ordinary link consumers' guard ancestry and Cancel's retained parent-hook path; Cancel's
higher ancestors still come only from guard state. No ancestor is loaded solely to check a link.
Permission SQL and project hooks/labels have separate costs; cached Guardian grants are reused while
each destination's decision remains independent.

For labels, use `cv_breadcrumb_object_label(obj)` or the existing container/current-page label settings.
Put shared ancestor annotations, eager loading or scope in the parent ViewSet's `get_queryset()`, which
supplies both guard and direct scoped label lookups. A parent view's queryset or a Cancel-specific
`cv_get_parent_object()` override does not customize the guard-reused breadcrumb objects.

Replacing `cv_breadcrumb_get()` without delegating to `super()` bypasses library generation and checks;
the project owns checks for its replacement trail. `super().cv_breadcrumb_get()` returns already-decided
library items. Project-added or rewritten items remain project-owned. A custom renderer that consumes
those decided `resolve_items()` results retains the denied-URL guarantee without another checking pass.

`get_context_data()` eagerly obtains `cv_breadcrumb`, so constructing context can invoke destination hooks
even when a modal/content fragment omits breadcrumb markup. Account for these hook costs and reached
configuration/hook exceptions, which propagate. Normal `cv_breadcrumb()` calls retain per-view memoization;
explicit `cv_breadcrumb_get()` calls rebuild. There is no fragment-dependent suppression or new decision cache.

See [Generated link access](reference/breadcrumb.md#generated-link-access) for target-aligned inputs,
rendering-view ownership and the read budgets. Independent table columns and project link callbacks,
DataPanel/DataView, site menus and general direct `cv_has_access` callers remain opt-in. Public checker
arguments are unchanged, and there is still no public accessor for resolved ancestors.

### Built-in table links

After rc1, `LinkChildColumn`, `LinkDetailColumn` and `UUIDLinkDetailColumn` default to the keyword-only
`check_access=True`. Bind `table.view` to a request with `request.user`. Check two rows with different
permissions or states, even if the table has no actions column.

- A refused detail keeps the ID or short UUID as text, with the full UUID in its title. Subclasses
  inheriting `LinkDetailColumnMixin.get_url` also inherit the check. Preserve a `None` result when
  wrapping it. Projects own independent `linkify` callbacks.
- A refused child skips your normal `template_code` or `template_name`. The child target chooses an
  empty cell (`hide`) or an unlinked plural label (`disable`). To customize that label, override
  [`crud_views/columns/child_disabled.html`](reference/templates.md#snippet-variables).

To restore rc1 rendering, set `check_access=False` on the affected column, for example
`LinkChildColumn("book", check_access=False)`. This skips the column's checks and their queries.
If a child URL reverses but its view key has no registration, the checked column raises
`ViewSetKeyFoundError` in either strict setting. The opt-out keeps the rc1 link. Direct calls to
`ChildContextButton.get_context` and `cv_get_card_action_data` also raise `ViewSetKeyFoundError`.
The toolbar catches the lookup error and omits the button. Register the target to enable checked links.

Each destination checks known ancestors and its own permission before state. A nested detail outside a
guarded request lacks a resolved immediate parent. URL arguments alone cannot supply that object, so the
ID stays unlinked and rendering makes no parent lookup. The [parent-only Guardian limitation](#parent-only-guardian-limitation)
still applies. The destination still authorizes each request, even with the opt-out. For nested ORM
rows, the framework checks parent membership. For a nested Resource, your
[Resource loader](reference/resources.md#ancestor-authorization-of-a-resource-leaf) must restrict
results to the URL parent.

**Query cost.** With two preloaded Publishers and warm metadata, we measured Django 6.1.2 with
django-tables2 3.0.1 and Django 4.2.30 with django-tables2 2.5.3, both using Guardian 3.5.2.
Warm core permissions added zero extra queries. Cold Guardian grants added one user and one group
query per distinct Publisher, including the refused row. Both columns shared those four reads in
either order. After a matching action loaded grants for the same Python user and rows, the columns
added zero extra queries. Filtering with `get_objects_for_user` does not populate that user's
`ObjectPermissionChecker`. These figures exclude setup, filtering and project hooks.
See [Guardian table costs](reference/guardian.md#built-in-table-links) and
[column examples](reference/list_view.md#column-types).

### Link-consumer changes

1. **Permission denial skips state.** Context/parent/sibling buttons, actions by view key (including table rows)
   and card own actions now follow parent gates, own permission, then state. Cancel, bulk and navbar owner
   items already used permission-first order. A denied context carries `cv_action_enabled=True`, meaning
   **not evaluated**. The permission-only filter never calls state, even when permission passes.
2. **Nested targets check known ancestors.** Core and Guardian object/list targets check the immediate parent
   and known higher ancestors under the destination's policy. This now includes every known-parent create
   control and Guardian Cancel, preserving only the parent-only Cancel own-hook omission described below.
   With default policies, parent `view` without `change` removes child update/delete/create links and the bulk
   toolbar; the corresponding destination requests already return 403. Child controls start with their URL's
   object/row parent. For these controls, higher objects come only from the ancestor guard, aligned to the actual target; an unknown
   level stays `None`, unchecked, and never shifts another object into its place. No ancestor or membership lookup
   is added to decide an ordinary link. Generated breadcrumbs additionally use their existing scoped label-loaded ancestors.
3. **Missing guard state denies nested links.** For these controls, a nested target without a resolved parent is unavailable,
   including on unguarded create/form pages, Resource leaves, non-CRUD views and direct calls. Nested list/object
   requests without guard state already raise before rendering. Among these controls, Cancel alone retains its
   hook-based parent lookup. Direct breadcrumb builders retain their scoped label-loaded ancestors.
4. **Bulk toolbar eligibility uses the check directly.** It checks the same-ViewSet destination using guard state;
   it no longer calls the Cancel helper or a project parent hook to admit an action.
5. **Bulk returns follow Cancel eligibility.** GET, warning-POST and the all-blocked page's Cancel can choose a
   different URL. The order stays **origin, fallback, success URL**; authorization responses and login redirects
   do not change. Test both denied and allowed returns in custom bulk flows.
6. **Create hooks receive the matching rendering view.** Every consumer passes the real rendering view only when
   `rendering_view.cv_viewset is target.cv_viewset`; otherwise `rendering_view is None`. This now includes own
   ViewSet object pages and row/card actions. Cancel uses its existing request-bound owner copy. An override must
   accept `None` and must not assume that a supplied view is a list view.
7. **Nested-object Cancel asks for the parent.** Like collection Cancel, it uses `cv_get_parent_object()` through
   the existing resolver. Guarded requests reuse the resolved parent with no query; without guard state the
   existing lookup performs one parent query. Only a missing row from the built-in lookup means unavailable.
   Exceptions from a custom parent hook propagate, including its `Http404`; higher ancestors still come only
   from guard state. Object-target own permission and state continue to receive the target's own object.
8. **Core create state and parent-button objects use guard state.** An override of `cv_get_parent_object()` no
   longer annotates or rescopes these inputs. Move shared parent customization to the **parent ViewSet's
   `get_queryset()`**, which the ancestor guard uses, rather than a parent view's queryset. For example, return
   the scoped/annotated queryset from a `ViewSet` subclass's `get_queryset()` and use that subclass for the parent.
   Keep Cancel-specific hook overrides only for Cancel's retained hook path.

Malformed ancestor policy raises `ImproperlyConfigured` on the hosting page, including when own access would
deny. A missing own permission key still denies in the default permission-enforcing checks.
Gate counts and SQL can both change. See the attributed
[link-consumer measurements](reference/context_buttons.md#permission-cost-and-configuration-failures). Earlier
measurements from before the shared link checks remain historical evidence, not a guarantee of unchanged cost.

### Direct calls must supply the actor

For a permission-gated view-key target, pass the actor explicitly:

```python
context = view.cv_get_context(key, obj=obj, user=request.user)
```

An omitted `user` or explicit `user=None` is unsupported when nested gates need an actor and may raise even
when `view.request.user` exists: the view-key API does not infer it. This actor `None` is separate from the valid
own-object `None` passed to list/create hooks. A `ContextButton` uses its request-bound path; normal package
rendering already supplies the actor. Do not bypass a gate to preserve an old direct-call fixture.

### Overrides that read another object

**An override that read the parent from `obj`** can now decide a nested collection link in
`cv_has_access_for_parent(user, parent_obj)` after actor and ancestor checks. For a nested Guardian create,
use only `cv_create_has_access(user, rendering_view, parent_obj)`. For a state rule on any nested list or create, use
`cv_action_enabled`, which receives the immediate parent. For example, a nested Books list can refuse a locked
Publisher in its state hook:

```python
@classmethod
def cv_action_enabled(cls, user, obj=None):
    return super().cv_action_enabled(user, obj) and obj is not None and not obj.is_locked
```

The package checks known ancestors through the destination's ancestor policy. A queryset-only Guardian
composition, built from `GuardianQuerysetMixin` without `GuardianParentPermissionMixin`, now checks its
declared immediate-parent policy as well as known higher ancestors, for links and Cancel to its list.
By default, its `cv_has_access` override receives `None` at the child context button, card child action and
object navbar child item, where it previously received the parent. Delegated Guardian lists can override
`cv_has_access_for_parent` for a per-parent link decision. Row filtering remains independent.

**An override that read the page object from `obj`:** a list or create target now receives `None` in
`cv_has_access`. Put a parent state rule in `cv_action_enabled`; a rule needing another object belongs on the
action's own page. For example, a Books list linked from a Book detail page receives the Publisher in its
state hook, not that Book. A rule about that Book's publication state belongs on the Book action's own page.

### Nested Guardian create controls

`cv_has_access` on a nested Guardian create denies every argument, including a parent instance, an own child
and `None`. Its replacement for parent-based permission is `cv_create_has_access(user, rendering_view, parent_obj)`,
which gives a concrete-compatible supplied parent priority, including a proxy-declared parent. Only an
instance of the create view's declared model fitting solely as a child uses the single-foreign-key fallback.
An override of `cv_has_access` on a nested
Guardian create no longer affects package links: their own-permission step asks `cv_create_has_access` only.

After actor admission and declared parent gates pass, the hook decides these controls:

- `ChildContextButton`, child `CardAction` and the object navbar child item targeting create.
- A create context action or a button with `key_target="create"` on a child object page (detail, update or delete).
- A create card action on a child card row.
- `ParentContextButton` and `SiblingContextButton` to their actual create targets.
- `cv_context_has_permission` for create on a child object page or child list page; this asks permission only.
- The create control of the child list page, the create page itself, and the Cancel target.
- Create controls on a `ManyToMany` child page with a known route parent.

At all these sites, the hook receives the real rendering view only when it belongs to the target's own ViewSet;
cross-ViewSet calls supply `None`. The child list page still supplies its list view. Object pages and row/card
actions on that same ViewSet now supply their view too; an override must handle both those views and `None`.

On pages of the create's own ViewSet, the parent comes from the URL parent the request resolved. It no longer
comes from the page object's foreign key or from `cv_get_parent_object()`. An override of `cv_get_parent_object()`
on a child list view therefore no longer decides the list page's create control. Passing a parent instance as
`obj` to `cv_get_context` on a child page no longer substitutes for that URL parent.

On a view without a resolved parent because it did not run the ancestor guard (a custom or non-CRUD view),
the nested Guardian create control is hidden and its state hook is not called. Core nested targets are also
unavailable without a parent; Cancel retains its parent-hook exception.

The former sibling, create-page, child-list filter and `ManyToMany` page denials end wherever the route's
parent is known. Every consumer gates the known higher ancestors and immediate parent before the create hook.
Unknown higher levels remain unchecked; no relation is followed or ancestor loaded solely to decide a link.

Guardian permission mixins require a signed-in, active actor for nested links, including under `provider="none"` ancestry.
Anonymous backend grants, Guardian anonymous-user object grants and inactive superusers cannot admit it.
Actor admission and declared parent gates run before `cv_create_has_access`, even for an override returning
`True` without `super()`. A denied gate skips the override; a false override still denies after the gates pass.
The default hook deliberately repeats its bounded immediate-parent check; there is no bypass flag.

`GuardianManageView` inherits the core Manage checks. On a nested Manage view, call
`super().cv_has_access_for_parent(user, parent_obj)` to retain the link's actor, enabled-mode and group checks.

A direct call to the default `cv_create_has_access` also checks the actor, but checks only the immediate parent's provider,
fallback and nearest Write key. It does not discover or check higher ancestors and never evaluates state.
The concrete-compatible supplied parent takes priority. An own child of a single-FK nesting remains accepted
only when it fits the create view's declared model solely as a child; its resolved parent must fit the same
concrete model. An ambiguous M2M own child
denies. An explicit route-known M2M parent is accepted. These direct inputs do not authorize inferring a
package link's ancestry from the child.

In a self-referential Folder hierarchy with a different containing row, supplying `folder` checks that
Folder's own PK. Pass `folder.parent` explicitly to check the containing row. The resolver preserves the
supplied parent instance, including concrete/proxy representations, instead of following its parent FK.
This costs zero ancestor-row lookups for an already supplied parent, not zero permission queries. Guardian's
configured content-type resolver still determines which representation's grants apply; supply the declared
parent representation when it uses proxy-specific grants. See the
[input rules below](#nested-guardian-create-access) and the
[content-type limit](reference/guardian.md#what-the-create-access-helpers-accept).

The public `check_link_access` target must be the exact registered class by identity in its own ViewSet.
An inherited `cv_viewset` and `cv_key` alone do not register a subclass. Explicitly registered subclasses and
custom-key registrations qualify independently of `cv_key`; the list-to-card alias still resolves to the
registered card class. Unregistered targets raise `ImproperlyConfigured` with the `check_link_access` prefix
after class and missing-ViewSet checks, before permission or state hooks. An allowed link still does not
authorize a request or establish child-parent membership.

Review your overrides:

1. If an override read the parent from `obj`, move nested collection link permission to
   `cv_has_access_for_parent`, nested Guardian create permission to `cv_create_has_access` and state
   to `cv_action_enabled`.
2. If it read the page object from `obj`, use the parent in the state hook or move the rule to the action's own page.
3. If a queryset-only Guardian composition overrides `cv_has_access`, handle `None` and review its now-enforced
   declared immediate-parent policy.
4. If a child list overrides `cv_get_parent_object()`, check its create control against the request-resolved URL
   parent; that override no longer supplies the parent to the control.

5. Review any true create override that previously bypassed actor or parent admission: those gates are mandatory.
6. Review a custom `ContextButton.get_context` implementation whose result was corrected by the old list-page
   rewrite, including `key_target="create"` or an action key `create`. Its output is no longer corrected by key
   and can now remain hidden. Move custom create permission logic to `cv_create_has_access` on the actual target;
   use [check_link_access](reference/link_access.md) for a complete direct link decision with the ancestors
   you already have, or the standard button path for the page's known gates and state. Calling the hook directly supplies
   only the bounded permission check described above, not the complete package link decision.

Each parent, sibling or custom button now retains its actual target's result. The ordinary permitted nested
list create button keeps its real list-view argument. Navbar child items already used aligned ancestors on
every page; page create controls now apply those same known higher gates. This is not a second navbar
migration. Guardian object/list/create Cancel also checks known higher ancestors, with its existing actor rule
and composition validation intact; its parent source remains the Cancel hook described above.

### Parent-only Guardian limitation

For a nested parent-only non-create view, ordinary links ask `cv_has_access` by default. On a
`PermissionRequired` base this checks a child model permission the request does not require, so the
link can be hidden when the request allows. A plain base follows its ordinary own hook and has no
inherited child-model permission gate. A nested collection can override `cv_has_access_for_parent`.
Cancel does not ask `cv_has_access` for this shape, whether inherited or overridden.
It also skips `cv_has_access_for_parent`. Cancel still checks actor, known higher ancestors, immediate
parent and state. No explicit-versus-inherited override distinction is supported. Unknown higher ancestors can
still leave a visible link whose request denies; the destination request remains authoritative.
See [action state](reference/action_enabled.md), [context buttons](reference/context_buttons.md) and
[the create access helpers](reference/guardian.md#what-the-create-access-helpers-accept).

## Child-link parent permissions

Issue [#380](https://github.com/jacob-consulting/django-crud-views/issues/380) changes existing plain nested pages: `ChildContextButton` and child `CardAction` now honor the
destination's immediate-parent permission policy and then its own access result. Controls previously visible
can disappear or become disabled, following the target's existing hide/disable preference. Disabled controls
have no usable URL. Guardian collections, including queryset-only compositions, check their declared parent
policy. For creates the gates run before the hook, and the default hook deliberately repeats its bounded
immediate-parent check; see [Guardian collection links](reference/guardian.md#parent-to-child-collection-links).

For example, a user with Book `view` and Publisher `change`, but no Publisher `view`, can open Publisher update
while the default Books list returns 403. Its Books control now hides or disables. If that user should browse
Books, granting Publisher `view` makes the same parent's link and empty Books collection accessible.

Review affected pages as follows:

1. Check the destination operation's nearest permission key and the intended parent grants. Read defaults to
   `view`; Write defaults to nearest `change`. Exact action declarations can select another key.
2. Check the **parent's** provider policy. Core parents use model grants; Guardian parents use object/group
   grants, with model fallback only under the parent's `AncestorPolicy(accept_global_perms=True)`.
   A target's `cv_guardian_accept_global_perms` does not relax its parent. Preserve the intended policy and
   grant only the access the user should have; no compatibility switch is introduced.
3. Correct malformed policy if the host now raises `ImproperlyConfigured` while rendering: a required parent
   permission key may be missing from its map, a nested operation may lack requirements, or reached
   authorization records may route away from `default`. These failures propagate instead of hiding a control.
   The parent gate runs even for an actor whose own access is denied; an intentionally configured `provider="none"`
   retains its early
   helper bypass, but does not waive full request validation or other gates.
4. Retain the target's hide/disable preference and test both the rendered control and direct destination GET
   for denied and allowed users, including an empty collection. Independent custom access and action state
   still apply.

The shared link check also checks known higher ancestors, including with immediate `provider="none"`, and applies the same
permission-first check to sibling links and ordinary row actions. Unknown higher levels are not looked up;
the Guardian gates and bounded parent-only limitation are detailed in [Link access hooks](#link-access-hooks).
Each eligible plain child link invokes its immediate-parent policy and reuses known objects without another row fetch.
SQL depends on Django model-permission/vocabulary caches and provider. A first Guardian check loads the parent's
grants on the Python user; later links for that same parent reuse them, while distinct parents need separate
loads. Every destination keeps its own permission/state checks. Normal requests get fresh users; code retaining
a user also retains loaded grants and should re-fetch the user after permission changes to start a new lifetime.
See [measured costs and configuration failures](reference/context_buttons.md#permission-cost-and-configuration-failures)
for the current and historical runtime/cache conditions,
[Guardian grant lifetime](reference/guardian.md#object-grant-lifetime) and
[the request boundary](reference/nested.md#visible-links-and-buttons).

## Default model managers

Issue [#481](https://github.com/jacob-consulting/django-crud-views/issues/481) changes the manager every ViewSet
queryset starts from: `ViewSet.get_queryset()` reads the model's default manager, `Model._default_manager`, where it
read `Model.objects` before. `GuardianViewSet.get_objects_for_user()` does the same when no `qs` is passed. Django
picks the default manager as the one named by `Meta.default_manager_name`, otherwise the first manager declared on
the model, otherwise the automatic `objects`.

For most models `objects` is the default manager and nothing changes. Where the two differ, the views show different
rows and raise nothing:

| The model has | Before | Now |
|---|---|---|
| A filtered `objects` and an unfiltered default manager | Only the rows of `objects` | Every row of the default manager: rows that `objects` hid are listed, and their detail, update, delete and action URLs resolve |
| An unfiltered `objects` and a filtered default manager | Every row | Only the rows of the default manager; the URL of a hidden row answers 404 |
| No manager named `objects` | `AttributeError` | The rows of the default manager |

The first row needs a review before you upgrade, because it can expose rows such as soft-deleted records. It arises
without `Meta.default_manager_name` too: a manager declared on the model class itself comes before the managers it
inherits from an abstract base class. Here `all_objects` is the default manager of `Book`:

```python
from django.db import models


class ActiveManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(deleted_at__isnull=True)


class SoftDeleteModel(models.Model):
    deleted_at = models.DateTimeField(null=True, blank=True)

    objects = ActiveManager()

    class Meta:
        abstract = True


class Book(SoftDeleteModel):
    title = models.CharField(max_length=200)

    all_objects = models.Manager()
```

To list the models whose default manager is not `objects`, run this in `manage.py shell`:

```python
from django.apps import apps

for model in apps.get_models():
    if model._default_manager.name != "objects":
        print(model._meta.label, model._default_manager.name)
```

For each listed model that has a ViewSet, decide which rows its views should show:

- **Keep the rows of `objects` everywhere:** make it the default manager with `default_manager_name = "objects"` in
  the model's `Meta`. Django itself then uses that manager wherever it reads the default manager.
- **Keep them in the views only:** override `get_queryset` on a `ViewSet` subclass and build the queryset from
  `objects`. That queryset carries neither the parent filter nor the ViewSet ordering; see
  [Reading through another manager](reference/querysets.md#reading-through-another-manager). For the Guardian helper,
  pass the queryset as `qs`; see
  [Starting queryset of the helper](reference/guardian.md#starting-queryset-of-the-helper).
- **Accept the rows of the default manager:** change nothing.

## Resource manage registration

Issue [#372](https://github.com/jacob-consulting/django-crud-views/issues/372) automatically registers the shared `ManageView` for Resource ViewSets. A Resource ViewSet that
previously registered a later class with `cv_key="manage"` now hits the existing duplicate-key error: automatic
registration owns that key. Remove the later duplicate registration and select an importable `ManageView`
subclass through `manage_view_class` **before constructing** the Resource ViewSet. Keep the inherited developer
and ancestor gates; overriding diagnostic output must not bypass them.

For example, define `ProjectManageView(ManageView)` in `myapp/manage.py` without a `cv_viewset` declaration,
then select that class when constructing the ViewSet:

```python
from crud_views.lib.viewset import ViewSet
from myapp.resources import ProjectResource
from myapp.manage import ProjectManageView

cv_resource = ViewSet(
    model=ProjectResource,
    name="projectresource",
    manage_view_class="myapp.manage.ProjectManageView",
)
```

Use a separate, non-reserved key for an unrelated custom endpoint. No compatibility shim preserves a second
`manage` registration. Resource routes/actions now follow the same settings as model ViewSets, including
registration in `manage_views_enabled="no"` mode with admission denied and automatic manage actions omitted.
See [Resource manage guidance](reference/manage.md#resource-manage-pages) for the no-implicit-loader boundary
and explicit access tracing; Resource write, leaf-only and Guardian-item limitations remain.

## Numbered column custom renderers

The default Bootstrap 5 template bridge for `Column1`–`Column12` now respects Django's autoescaping.
Normal crispy field rendering already returns safe HTML and is unchanged. If you override
`get_rendered_fields()` and return a plain HTML string, that string now renders as text.
Build intended markup with `format_html()` so interpolated values remain escaped:

```python
from django.utils.html import format_html
from crud_views.lib.crispy import Column6


class SummaryColumn(Column6):
    def get_rendered_fields(self, form, context, template_pack, **kwargs):
        return format_html("<span>{}</span>", form["name"].value())
```

Do not mark untrusted input safe. Explicit custom templates and other template packs retain their own
escaping behavior; audit those templates separately if they use `fields|safe`.

## Workflow validation and database alignment

Workflow validation/execution ([#322](https://github.com/jacob-consulting/django-crud-views/issues/322)) adds `workflow_check_transition(self, name, *, user)`, public
`run_transition(object, name, *, user, comment=None)` and opt-in `cv_transition_presentation="buttons"`.
The [complete adoption recipe](reference/workflow_view.md#business-validation-and-native-transition-buttons)
keeps existing form subclasses and the default page permission. These additive APIs do not require switching
an existing radio view to buttons. `WorkflowForm.clean()` now returns the cleaned mapping for subclasses.

### Align workflow reads, actor identity and writes

**Before:** workflow operations used unbound managers and could follow separate object read/write, history and
content-type router choices. Suitable split-read/write setups could work, without a general cross-database atomicity
guarantee.

**After:** the selected workflow write database must contain the required object, authenticated actor, `WorkflowInfo`
and `ContentType` tables/rows. Both actual inputs must already be saved and loaded from that alias. Object save,
history/content-type operations and the execution transaction bind explicitly to it; history readback follows the
persisted object's alias. Separate history/content-type routers cannot redirect these operations. Replica-loaded
inputs with a different write alias are rejected with `ImproperlyConfigured`, even when PKs match.

For workflow requests, align the application's authenticated-actor resolution and scoped object queryset with
that database, retaining every existing authorization, tenant, parent and object gate. The view's instance-hinted
`cv_get_db_alias()` selection is pinned once for the valid write path; overriding it alone does not reload or align
previously loaded inputs. DeleteView's separate support for a differently loaded target is unchanged and does not
apply to workflow.

With `ConcurrentTransitionMixin`, load every FSM field on both the initial lookup and the scoped reload.
Include those fields in `only()` and keep them out of `defer()`. Deferring them on a guarded multi-database
queryset is unsupported because the guard can read state from the wrong database during construction.

For programmatic use, establish both saved inputs on the intended write database through application-authorized
queries before calling the helper:

```python
from crud_views_workflow.lib import run_transition

# These application-scoped querysets have already enforced actor/object identity and access.
actor = authorized_actors.using(write_alias).get(pk=authenticated_actor_pk)
order = authorized_orders.using(write_alias).get(pk=order_pk)
info = run_transition(order, "wf_confirm", user=actor, comment="Reviewed")
```

The helper still selects the write alias with `router.db_for_write(type(order), instance=order)`; the router must
agree with these inputs. It has no alias argument and does not establish request-level queryset/parent policy.
Do not mutate `_state.db`, copy a model to another alias, or substitute a same-PK actor: matching PKs do not prove
identity equivalence. Applications retaining replica-loaded workflow inputs or separate history storage remain
unsupported. No router-topology inspection, automatic split-storage diagnosis or cross-database transaction is added.

### Adopt literal help and shared comment visibility

**Before:** view-supplied workflow help could be interpreted as HTML by crispy templates, and an all-NONE comment
could leave a visible label/wrapper around a hidden field. **After:** `cv_transition_help_text` and
`cv_comment_help_text` are escaped literal text in both presentations; all offered policies NONE omits the visible
comment wrapper, label and help. A hidden input may remain. One OPTIONAL/REQUIRED action keeps one shared textarea;
only the chosen action determines comment requiredness.

Replace HTML help values with plain translated guidance. If an application needs authored HTML, place trusted
static markup in an application-owned template instead of passing it through workflow help or marking user text
safe. Update copied layouts/tests that depended on the empty comment wrapper; retain fields and bound errors when
the comment is visible. Button-mode field labels are literal too.

### Optional buttons and custom renderers

Radio remains the default. Ordinary `WorkflowForm` constructors, fields, `clean()`, `get_layout_fields()` and radio
`get_submit_button()` customization continue to work. When opting into buttons, retain the chosen transition widget
and remove a generic submit from any replacement `get_form_actions()`/helper; preserve eligible navigation Cancel.
Follow the [widget template contract](reference/theme.md#workflow-transition-widget) for copied renderers. Do not
replace the entire layout just to suppress the default submit. Pre-rendered/cached HTML bypasses normal bound refresh.

Button-mode IDs, including Cancel, are instance-namespaced. Use the provided IDs/description tokens rather than
hard-coded selectors. Keep a non-activating group label, full captions, per-action comment markers and the conditional
translated legend. The widget owns no form/CSRF token. Native Enter on a single-line field can submit the first
submit control in tree order when enabled; it does not skip a disabled first control. The stock textarea uses Enter
for a newline.

If a business rule blocks a step, a required comment is missing or the save detects a conflict during
execution, the write blocks unwind. The view adds field errors on a successful scoped reload. An object
that has left the scoped queryset yields a 404. The attempt leaves no history, success message, redirect
or success callback. Only `ConcurrentTransition` escaping the engine's `object.save()`
becomes a conflict refusal.
Other save errors propagate. Exceptions from transition methods, history writes and `on_transition` also
propagate, including their own `ValidationError` or `ConcurrentTransition`. Use the selected database for
follow-up writes and defer external effects until commit. Direct decorated calls still bypass the helper's
validation, save and history contract.

### Concurrent workflow saves

If you caught `django_fsm.ConcurrentTransition` around the provisional `run_transition` helper, change the
save-conflict handler to catch `django.core.exceptions.ValidationError`. Handle the refusal only when
`getattr(error, "code", None) == "concurrent_transition"` and re-raise unrelated errors. A list of
validation errors may lack a top-level code. Ordinary saves outside the engine still expose the original
`ConcurrentTransition`.

To detect competing transitions, opt into `ConcurrentTransitionMixin` on your model. It compares the
loaded state at save time. A full save can still overwrite edits when the state stays the same. See
[Concurrent transitions](reference/workflow_view.md#concurrent-transitions) for the limits, helper example
and full-page update handler. If you copied the [workflow action body](#workflow-action-body), update
its empty branch so the refusal stays visible.

### Removed state increment

Projects that supplied a `state_version` field could call `WorkflowModelMixin.state_increment()`.
The package never supplied that field and has removed the method. Remove calls to `state_increment()`
or implement the increment in your own project if you still need a counter. The optional state comparison
uses the existing workflow state and neither reads nor increments a project-specific counter.

## Dynamic Cancel navigation

Standard create/update/delete/custom forms now default to `cv_cancel_keys="auto"`. Cancel accepts
registered usable list/card origins and, for object forms, same-object detail. Detail → Create is
excluded. Explicit lists may allow custom registered keys. Set `cv_cancel_keys=None` (or `[]`) to
retain static cancellation to `cv_cancel_key`, default `"list"` with card fallback. Singular
`cv_cancel_key=None` instead means the current view as fallback.

Copied templates must migrate immediately. **Before — unsupported key-only Cancel integration:**

```django
{% cv_context_url view.cv_get_cancel_key as url %}
<a href="{{ url }}">Cancel</a>
```

**After — resolve the URL and omit inaccessible Cancel:**

<!-- cancel-recipe: guarded-template -->
```django
{% load crud_views i18n %}
{% cv_cancel_url as url %}
{% if url %}<a href="{{ url }}" class="btn btn-secondary">{% translate "Cancel" %}</a>{% endif %}
```

Keep your translated label and theme classes, preserve autoescaping, and do not apply `safe`.
`cv_get_cancel_url(obj=None, user=None, request=None)` uses the bound object's/request's context by
default and returns a URL or `None`. The context-taking tag `cv_cancel_url(context, obj=None)` uses
the template's `view` and `request`. The retained `cv_get_cancel_key()` is a key helper for other
callers, not a supported reduced-function Cancel integration.

`get_cancel_button()` now returns `Button | None`; `get_cancel_button_kwargs()` remains a dict hook.
Filter `None` before constructing custom `FormActions`/layouts, retain Submit/Delete, and keep the
page-owned form (`helper.form_tag=False`). Execute the
[custom group and delete-helper recipes](reference/update_view.md#custom-form-action-groups) in your integration.

An allowed accessible origin takes priority, then the accessible configured fallback. If neither is
accessible, omit Cancel while retaining authorized form submission. A needed fallback with no usable
registered route is a configuration error: startup `viewset.E256`, runtime `ImproperlyConfigured`.
Configure an existing usable destination, including when neither list nor card exists. `viewset.E255`
continues to diagnose context buttons; it is not the Cancel fallback code.

Generated links now include signed captured query state alongside the origin key. Their default href
bytes intentionally change. Action-menu comparisons validate route/origin/signature/capture first,
then normalize only reserved navigation fields in comparison copies; existing golden files stay intact.
Applications asserting exact old links should follow the emitted links and check decoded state.

Cancel restores filters, sorting, page, repeated and empty values. A returned list remembers that query
when persistence is enabled; explicit empty clears memory, disabled persistence leaves memory untouched,
and other open forms retain independent captures. Signed `query=null` is legacy uncaptured state;
`query=""` explicitly restores an empty query. See [settings](reference/settings.md#origin-parameter)
for derived/renamed parameter names, token/JSON/query/pair bounds, visible URL data and signing-key rotation.
Parser bounds do not guarantee a portable full request-line size; upstream 414/400 rejection can happen
before Django receives a request, so fallback cannot be promised for those requests.

Save, successful deletion, `cv_success_keys` and modal redirect headers retain their existing behavior.
Save does not restore Cancel's capture. Invalid submissions retain capture; polymorphic selectors forward
cancel-only state. Supported delete/custom/workflow modal paths remain supported; create/update modal
opt-in remains unsupported (`viewset.E251`). No new protected-delete Cancel control, cross-ViewSet return,
history, scroll, browser-only state or unsaved-input restoration is introduced.

## Conditional groups and formset lifecycle

### Conditional bound markers and lifecycle

Update copied `crud_views/conditional/toggle_group.html` and `crud_views/formsets/formsets.html` overrides to render
`cv_toggle_field` and `x_formset.cv_toggle_field` directly. Their value is now the complete bound checkbox name
(`editor-0-active`, for example), not the unprefixed declaration name. Remove hand-added prefixes and suffix-based
checkbox selectors. Use the executable [copied-wrapper recipe](reference/conditional.md#copied-conditional-wrapper),
which preserves escaping, inner content and the optional legend.

For custom DOM insertion, call `cv.initConditional(root)` and `cv.initFormsets(root)` as in the
[initialization recipe](reference/javascript.md#conditional-and-formset-initialization). They accept Document,
Element and DocumentFragment roots and are repeat-safe, including late checkbox retries. Page load, modal loaded/422
replacement and outer row-added events initialize automatically. Duplicate exact checkboxes in one owning form log
the local ambiguity diagnostic; separate forms with repeated names remain independent. An initially unresolved group
leaves its own presentation unmanaged; a previously bound group retains its last owned state while missing or
ambiguous, composed with ancestor and independent disabled ownership. Restore exactly one matching checkbox and
reinitialize to apply its current state. Keep native `button type="button"`
row controls, their [semantic hooks and projection](reference/formsets.md#template-projection-and-native-controls),
management inputs and balanced fragment wrappers. Internal controller constructors are not an insertion API.

In copied row controls, use the executable [native capability recipe](reference/formsets.md#native-row-capability-recipe):
`'DELETE' in form.fields` determines deletion eligibility, including `can_delete_extra=False`. Do not require a DELETE
field for permitted Add/Move or submit, or infer initial/extra eligibility from the row's current visual order.
The original bound index remains authoritative after insertion or movement. `edit_only` and `can_order` remain
independent capabilities; browser controls do not grant write authority.

Deploy the updated templates and static assets using your normal static-file process, refresh caches as appropriate,
and reload already-open pages so markup and scripts agree. No deployment-specific rollout policy is required.
Conditional visibility is immediate; disabled state composes independent reasons and all bound ancestors, while native
reset respects cancellation and owning-form scope. This does not settle final dynamic-row reset policy (A8).
Existing form leaf/label/escaping, Cancel links and modal completed-hide/focus contracts remain in force.

For contributor acceptance, run ordinary Node-only `npm test` **and** the required explicit-runtime
[`npm run test:integration` command](reference/javascript.md#javascript-test-commands), with `CV_FRAGMENT_PYTHON`
pointing to the prepared interpreter and checkout `PYTHONPATH`. Missing integration runtime is a failure, not a skip.
These executable documentation checks do not establish human visual or application storage-policy approval.

### Conditional clearing and E312

Replace assumptions that every off field becomes `None` with the exact
[clearing matrix](reference/conditional.md#clearing-matrix). Supported native text/Boolean/nullable scalar/relation,
file/image and many-to-many pairs each use their native empty value, including omitted/defaulted and unchanged inline
fields. Unsupported automatic pairs now produce Error `crud_views.E312`, replacing Warning W320. Request-added
unsupported fields raise group/field-specific `ImproperlyConfigured` during `clean()`, including active submissions.
Keep E310/E311/W321 handling; supply and test explicit `empty_values` for unsupported pairs.

The executable [file-reference recipe](reference/conditional.md#explicit-file-reference-recipe) demonstrates explicit
`False`/`""` to clear and `None` to retain a reference. Stored bytes are retained; no cleanup policy is added.
Server-side `Field.disabled=True` retains Django's trusted initial and validation, ahead of any explicit off override.
Inherited clean nonfield errors and model/uniqueness/database invariants remain authoritative. Remove descriptions
that off groups are "never validated"; only ordinary errors on editable off fields are suppressed.

ImageField reference clearing is supported with reference-only evidence: False/None/disabled/unchanged-inline cases
do not exercise image-byte decoding. Actual discarded multipart uploads use FileField. Consuming applications keep
Django's existing Pillow prerequisite for ImageField upload decoding; no image-validation or new dependency claim
is made here. The documentation tests execute the actual recipe for both stored-reference field types.

### Formset row validation before saving

Review custom inline cleaning and callers that relied on silently ignored edit-only additions or untrusted existing
IDs. Active collections now reject these submissions before any main/sibling/nested save hook: `cv_additions_not_allowed`
for nonempty edit-only extras; generic `cv_invalid_row` for missing, malformed, foreign, filtered or mismatched retained
identities. Removing an Add button does not establish server policy. Keep nonform errors and management fields in
copied templates; invalid pages render HTTP 200 and invalid modals HTTP 422. See the
[validation contract](reference/formsets.md#validation-before-saves), the executable
[integer/UUID projection recipes](reference/formsets.md#exact-json-projections) and their actual runtime comparisons
in `tests/test1/test_conditional_migration_docs.py`; server rejection/zero-save cases live in `test_formsets_policy.py`.

Mandatory policy is reapplied after native `full_clean()` replaces cached errors, including when a later custom
clean recleans an earlier collection. See the executed
[repeated-validation regression recipe](reference/formsets.md#repeated-validation-regression-recipe): prohibited
extras and invalid identities remain rejected across repeated validation, for package and accepted native/custom
adapters, before any save. This does not make internal tree constructors/methods or an A8 `commit=False` policy public.

Conditional formsets that are off retain default skip (rows untouched) and explicit purge (managed queryset deleted),
with the existing parent-change permission and routed transaction. Native/custom validation and rollback remain
authoritative. Second/deeper sibling fragments now retain declaration indices and nested modal editor paths; remove
workarounds for the former first-child limitation. Request keys and `{html, rows}` responses are unchanged, and request
`pk` remains the actual authorized parent identity or unsaved `None`, distinct from projected PK grammar/enum metadata.
Integer/UUID-only prefixes, authorized ancestry and application-owned ModelChoice querysets remain the boundary.

## Request authorization and Guardian configuration

1.0 closes several request paths that reached data or writes past the documented permission checks, and settles
how django-guardian's global-permission fallback is configured. Apps with nested ViewSets start with the ancestor
section below. Otherwise most apps need no change. The other steps are for code that relied on the old behavior,
and for copied templates and Python overrides.

### Ancestor authorization for nested ViewSets

Every nested request now checks the ancestors named in its URL before the endpoint does any work of its own. This
covers plain and `*PermissionRequired` views, Guardian views and manage pages, and one shared mechanism does it for
all of them. Before, a plain nested view checked no ancestor, and a Guardian child checked its parent through
fields on its own ViewSet. Top-level ViewSets do no ancestor work. The endpoint's own gates stay independent:
its permission, Guardian object grant or list filter, actor rules, action state,
forms and create attachment. An ancestor grant never replaces them, and they never replace an ancestor grant. The
full contract is [Ancestor authorization](reference/nested.md#ancestor-authorization). Earlier claims that all
local gates were unchanged are superseded for manage by
[developer-only diagnostics](#developer-only-manage-diagnostics).

Under the default settings a nested endpoint needs:

| Endpoint | Nearest protected ancestor | Higher protected ancestors |
|---|---|---|
| Read: list, card list, detail, `ObjectDetailView`, polymorphic detail, `RedirectChildView`, manage | `view` | `view` |
| Write: create, update and delete (also their GET form), polymorphic create, update, delete and type selection, ordered up/down | `change` | `view` |
| formset fragment requests | the pair of their editor | the pair of their editor |
| generic `ActionView`, custom form views, workflow views, other custom endpoints | an exact `actions` entry | an exact `actions` entry |

The defaults come from `CRUD_VIEWS_ANCESTOR_PERMISSION_CASCADE` (`True`), `CRUD_VIEWS_ANCESTOR_READ_PERMISSIONS`
and `CRUD_VIEWS_ANCESTOR_WRITE_PERMISSIONS`; see [Settings](reference/settings.md#ancestor-authorization). Users who
create, edit or delete children therefore usually need `change` on the parent now. Deleting a Book needs Publisher
`change`, not Publisher `delete`. `cascade=False` on the requested ViewSet checks only the nearest protected ancestor.
It is not a switch back to the old behavior: every ancestor is still looked up, and the nearest protected one is
still checked.

#### Removed Guardian parent fields

`cv_guardian_parent_permission` and `cv_guardian_parent_create_permission` are removed from `GuardianViewSet`. A
declaration of either one fails with a Pydantic `ValidationError` naming the replacement when the ViewSet is
constructed, and nothing is registered. That holds for a constructor keyword and a subclass attribute, also for
`None` and the old default value. Nothing is translated automatically. Before, a typical Guardian child was:

`GuardianViewSet(model=Book, name="book", parent=ParentViewSet(name="publisher"), cv_guardian_parent_permission="view")`

Remove the keyword, then decide each of these deliberately:

- **The parent key.** The old key applied to list, detail, update and delete alike, and create inherited it while
  its own field was `None`. Now list and detail are Read (parent `view`), and create, update and delete are Write
  (parent `change`). To keep another key, declare `read=`, `write=` or `actions` pairs on the **child** ViewSet's
  `AncestorPolicy`.
- **Skipping the parent check.** The old `cv_guardian_parent_permission=None` skipped the permission check. The new
  equivalent is `AncestorPolicy(provider="none")` on the **parent** ViewSet. It skips that gate for every descendant,
  while the parent is still resolved and its state checks still run. The old create field's `None` meant "inherit
  the parent key", not provider `"none"`.
- **The parent's class.** The parent's own ViewSet class now decides how it is checked. A core `ViewSet` parent needs
  a model permission and a `GuardianViewSet` parent needs an object grant on the resolved parent (strict by default).
  A Guardian child under a core parent used to check object grants on it. A user with only an object grant then
  loses access, and a user with only a model grant gains it. To keep object-based parent protection, make the parent
  a `GuardianViewSet`. `provider="guardian"` on a core `ViewSet` is rejected.

Nested Guardian create gains no model-level `add_<model>` requirement. The full before/after table is
[Migrating from the removed parent fields](reference/guardian.md#migrating-from-the-removed-parent-fields).

#### Global-permission fallback for ancestors

A Guardian child view's `cv_guardian_accept_global_perms` used to relax its parent check too. It now covers only
that view's own object gate or list filter. If model permissions should satisfy a Guardian **ancestor**, declare
`AncestorPolicy(accept_global_perms=True)` on that ancestor's ViewSet. That is a shared choice: it applies to every
descendant request that checks the ancestor. Do not copy a child flag across automatically. The two settings never
affect each other: ancestor fallback does not relax a strict child gate, and a child view's fallback does not relax
a strict ancestor. See [Ancestor fallback and view fallback](reference/guardian.md#ancestor-fallback-and-view-fallback).

#### Custom endpoints need an exact entry

Only the classified built-in endpoints in the table above choose their pair automatically. A nested generic
`ActionView`, custom form view, workflow view or other custom endpoint needs an exact `actions` entry on its
ViewSet: its literally registered view key mapped to a complete `AncestorPermissions` pair. Without the entry,
system check `viewset.E268` reports it, and the request raises `ImproperlyConfigured`. This also applies with
`cascade=False` and with an all-`"none"` ancestry. A key that names no registered endpoint fails `viewset.E267`.
Top-level custom endpoints need no entry, and a top-level ViewSet rejects a nonempty `actions`. A migrated Guardian
Book ViewSet with an `approve` action:

```python
from crud_views.lib.viewset import AncestorPermissions, AncestorPolicy, ParentViewSet
from crud_views_guardian.lib.viewset import GuardianViewSet
from crud_views_guardian.lib.views import (
    GuardianActionViewPermissionRequired,
    GuardianListViewPermissionRequired,
    GuardianUpdateViewPermissionRequired,
)

from myapp.models import Book, Publisher

cv_publisher = GuardianViewSet(model=Publisher, name="publisher")  # as an ancestor: object grants, strict

cv_book = GuardianViewSet(
    model=Book,
    name="book",
    parent=ParentViewSet(name="publisher"),  # cv_guardian_parent_permission="view" removed
    ancestor_policy=AncestorPolicy(
        # a deliberate choice: update and delete keep the old Publisher view instead of the default change
        write=AncestorPermissions(nearest="view", higher="view"),
        # the generic approve action: its exact registered key and a complete pair
        actions={"approve": AncestorPermissions(nearest="change", higher="view")},
    ),
)


class BookListView(GuardianListViewPermissionRequired):  # Read: view on this Publisher object
    cv_viewset = cv_book


class BookUpdateView(GuardianUpdateViewPermissionRequired):  # the write pair above: view on this Publisher object
    cv_viewset = cv_book
    fields = ["title"]


class BookApproveView(GuardianActionViewPermissionRequired):  # actions["approve"]: change on this Publisher object
    cv_viewset = cv_book
    cv_key = "approve"
    cv_path = "approve"
    cv_permission = "change"
    cv_icon_action = "fa-solid fa-check"
    cv_action_label_template_code = "Approve"
    cv_action_short_label_template_code = "Approve"

    def action(self, context) -> bool:
        # record the approval of self.object here
        return True
```

Each view keeps its own Book object gate as well: `change` on the Book for both the update and the approve view.

#### Nested manage pages

A nested manage page is Read: it requires normal ancestry AND an enabled manage mode AND active, authenticated
membership in the configured manage group. There is no public setting-only path, and membership does not bypass
ancestors or Guardian object grants. The page shows the declared ancestor policy, not whether another user can
pass it. The earlier setting-or-group policy is superseded; follow
[developer-only diagnostics](#developer-only-manage-diagnostics) and
[GuardianManageView](reference/guardian.md#guardianmanageview).

That legacy dictionary remains supported. Stock output now uses the shared cards and `manage_*` context;
see [Structured manage cards](#structured-manage-cards) before updating a copied template.

#### Nested write database selection

The core `cv_get_db_alias()` of a nested ORM write now consults the router with the resolved object as the
`instance` hint, `db_for_write(model, instance=obj)`, whenever one is available. Before, it asked with the model
only. A router that answers `default` (or nothing) for the model-only lookup, but another alias for one instance,
used to get a `default` transaction around that write. Now it selects the nondefault alias for that instance, and
the nested ViewSet refuses it: `ImproperlyConfigured` is raised before the first hook or write. That includes
`cv_atomic = False`, where no transaction selects an alias at all.

Review the routers and `cv_get_db_alias()` overrides behind nested ViewSets against the supported boundary: nested
ViewSets use only the `default` database. Do not silence the error by forcing `default` in a selector, discarding
the hint or stripping a `.using()`. The row's routed home is then not `default`, and nested ViewSets do not support
it. Keep nested data on `default`, or serve that data through top-level ViewSets. The executed router example is in
[Nested ViewSets: instance-hinted write routing](reference/request_lifecycle.md#nested-viewsets-instance-hinted-write-routing).

Unchanged: top-level ViewSets keep the model-only selection. Delete and workflow views keep their own
instance-hinted, pinned selectors; on a nested ViewSet those selections must be `default` too. A Resource leaf's own
data loading stays application-owned.

#### Boundaries that remain the application's

- **Ancestor querysets.** Each ancestor is loaded through its **ViewSet's** `get_queryset()`. A `get_queryset()`
  override on one of the ancestor's views is not used. Move shared visibility rules there, such as soft deletion or
  tenant scope. See [Ancestor querysets and the resolved parent](reference/nested.md#ancestor-querysets-and-the-resolved-parent).
- **Databases.** Nested ancestor lookups, querysets, writes and authorization records use only `default`; see
  [Databases](reference/nested.md#databases).
- **Resource leaves.** Their ORM ancestors are authorized before `cv_get_items()` / `cv_get_item()`. Restricting the
  rows to the URL parent stays the job of those loaders; see
  [Ancestor authorization of a Resource leaf](reference/resources.md#ancestor-authorization-of-a-resource-leaf).
- **Mutations.** Ancestor checks authorize the URL path, not every effect: shared rows, an editable parent field and
  other objects an action changes are not checked. See
  [What URL-path authorization does not cover](reference/nested.md#what-url-path-authorization-does-not-cover).
- **Visible links.** Buttons and links check the immediate parent and known higher ancestors. Parent-only Guardian
  Cancel omits the own-access hook. Unknown levels are not looked up, so a visible link can still lead to a request 403.
  See [Visible links and buttons](reference/nested.md#visible-links-and-buttons).

### HTTP DELETE on delete views

Before 1.0 every delete view inherited Django's `DeletionMixin.delete()`. An HTTP `DELETE` request deleted the object
without the confirmation form, without `cv_check_delete_protection()` and without the form hooks. That inherited route
was never a documented package API, and it is closed: `DELETE` now gets 405 on the core, Guardian and polymorphic
delete views.

- **Clients and tests** that send `DELETE` must post the confirmation form instead, as the bundled form does, for
  example `client.post(url, {"confirm": True})`. The POST runs validation, the protection check, the hooks and the
  transaction.
- **A subclass that adds `"delete"` back to `http_method_names`** does not reopen the route: the request still gets
  405, and `Allow` and `OPTIONS` still leave `DELETE` out. There is no opt-in for a `DELETE` lifecycle.
- The earlier gates are unchanged, so an anonymous user is still redirected to the login page. A user without the
  permission still gets 403, a missing object on a core view 404, and an inactive Guardian user 403. See
  [HTTP methods](reference/delete_view.md#http-methods).

### Custom Guardian child-view compositions

A custom child view that omits its Guardian child mixin or places it after the core object/list view can
bypass child authorization. Such compositions now produce `crud_views_guardian.E001` during system checks and
raise `ImproperlyConfigured` before request processing, including when system checks were not run.
Use the corresponding shipped `Guardian*ViewPermissionRequired` class, or add `GuardianObjectPermissionMixin`
for object views / `GuardianQuerysetMixin` for list and card views before the core view class. Preserve cooperative
`super()` calls in overrides. The shipped Guardian views, parent-only create gate and top-level behavior are unchanged.
See [Custom child-view compositions](reference/guardian.md#custom-child-view-compositions).

### The GuardianViewSet global-permission key

`GuardianViewSet(cv_guardian_accept_global_perms=...)` never changed access: every view read its own attribute. The
key is removed and now fails with a `ValidationError` naming the replacement. Before:

```python
cv_author = GuardianViewSet(model=Author, name="author", cv_guardian_accept_global_perms=True)


class AuthorListView(ListViewTableMixin, GuardianListViewPermissionRequired):
    cv_viewset = cv_author
```

After, on each view that should accept global model permissions:

```python
cv_author = GuardianViewSet(model=Author, name="author")


class AuthorListView(ListViewTableMixin, GuardianListViewPermissionRequired):
    cv_viewset = cv_author
    cv_guardian_accept_global_perms = True
```

If you passed `False`, drop the key: strict is the default. Views you leave alone keep their policy, because the key
never reached them. `GuardianViewSet.get_objects_for_user()` stays strict whatever the views say. It has no
global-permission option, so code that needs global fallback for a query calls guardian's own `get_objects_for_user`
with `accept_global_perms=True`. See [Strict Mode](reference/guardian.md#strict-mode-default).

### Delete previews and protected objects

With `cv_show_related_objects`, `protected_objects` now holds ordered `obj`/`url` entries for protected objects the
user may view, selected within the display budget. `obj` is the model instance; `url` is always `None`. Preview
labels, tree and summary keys still depend on that option. `has_protected_objects` is now present on every delete
GET/POST context regardless of the option, and combines native and provider blockers before permission filtering.
`delete_preview_incomplete` is also always present. Inspection reads supported metadata without executing deletion
handlers, factories or model deletion. Unknown/custom effects leave boundaries and partial counts, including on
ordinary ordered-model Author and polymorphic Car pages. The aggregate disclosure policy is unchanged; incomplete
summaries qualify their integer counts in the heading. See the [provider contract](reference/delete_view.md#inspection-and-provider-api).

The shared `CRUD_VIEWS_DELETE_PREVIEW_LIMIT` now defaults to **50**. An unset `cv_delete_preview_limit` inherits the
project setting; ordinary base-view inheritance preserves explicit values. Set a positive integer or explicit
`None` for unlimited, which never means inherit. The project value is startup-captured. Raw booleans, strings,
floats, zero, negative integers and containers are invalid: `crud_views.E109` always reports invalid project
configuration, while a valid explicit view override remains usable. `viewset.E265` reports invalid view values;
an invalid effective value raises `ImproperlyConfigured` before GET/POST context preparation even with previews
off or non-strict operation.

Visibility filtering precedes protected-first selection and depth-first cascades. Every displayed occurrence,
including repeated objects and the root, consumes a slot. Hidden rows have no placeholder and their permitted
children are promoted in order. Full summaries and application redaction remain independent of selected details.
Only selected cascade entries call the existing optional URL hook. Protected navigation is removed; selected
cascade links retain ordinary full-page navigation. `delete_preview_truncated` is detailed-preview-only and emits
one translated "This preview is shortened. Additional objects are not shown." notice for actual visible overflow,
not an exact cap or hidden-only tail. Unlimited mode never emits it. Keep the independent incomplete warning.
Selected solo-root details render with an empty summary: root alone at limit one fills the cap, while root plus a
visible child exceeds it. Omit the detail frame when no cascade occurrence is selected.

The cap reduces selected presentation work; it does not bound total graph memory, filtering cost or total queries.
Full inspection and visibility filtering still run. Unlimited mode restores all permitted labels and optional URL
work. See [component costs and overrides](reference/delete_view.md#collection-cost-and-overrides) for attributed
core/Guardian measurements and application-hook limits. Deletion authority and complete blocking remain unchanged.

- **A copied `crud_views/view_delete.content.html`**: include the snippet on the new flag as well. A copy that still
  tests `related_summary or protected_objects` drops the whole snippet when the user may view no protected object.
  Use `related_summary or has_protected_objects or related_objects or delete_preview_truncated` and keep the
  incomplete warning independent of that include.

- **A copied `crud_views/snippets/delete/related_objects.html`**: show the blocked notice on the flag and list only
  `protected_objects`, which is already filtered. Bind it as caller-context `items` and use the dedicated body
  template; generic alert `items=protected_objects` rendering no longer accepts this item shape. Use the complete recipe in
  [Copied delete templates](#copied-delete-templates-with-incomplete-previews) so hidden labels still get explanatory text. Do not fetch protected objects
  another way.

- **A custom `cv_filter_related_objects`** now has to filter `related.protected` as well as the tree. Return only
  protected objects the user may view, never the raw `related.protected`. Start from
  `super().cv_filter_related_objects(user, related)`, which is the core model-level filter on a core view and the
  Guardian object-grant filter on a Guardian view, and narrow its result. On a Guardian view, do not also run the core
  model-level filter: it hides labels that an object grant permits. Leave `has_protected_objects` and the summary
  alone: the flag is computed before your hook runs. See
  [Custom related-object filters](reference/delete_view.md#custom-related-object-filters).
- **Guardian delete views:** the delete view's own `cv_guardian_accept_global_perms` decides whether a global
  `<ct.app_label>.view_<ct.model>` permission, resolved through guardian's content type, shows related/protected
  labels, not only whether it opens the page. An object grant shows a label without any global permission. Under
  the default concrete resolver `PublisherProxy` uses `app.view_publisher`, never a proxy-only
  `app.view_publisherproxy` grant; `Car` under a polymorphic base resolver uses `app.view_vehicle`. Strict mode
  ignores global fallback. See [Guardian cascading deletes](reference/guardian.md#cascading-deletes-with-per-object-permissions).

### Blocked deletions

Every delete page now has `has_protected_objects`, derived from native plus provider blockers even with
`cv_show_related_objects = False`. The stock content template omits the entire confirmation form while blocked,
including its checkbox, submit and form-contained cancel control, matching the custom-protection page. In a copied
`crud_views/view_delete.content.html`, keep the custom-protection branch and snippet include guard
`{% if related_summary or has_protected_objects or related_objects or delete_preview_truncated %}`, and wrap the entire form in
`{% if not has_protected_objects %}`. The complete content/snippet recipe below also retains the independent
incomplete warning, custom-protection branch and hidden-label notice.

A copied alert leaf must render `alert.text` or `alert.body_template` as well as heading/items; otherwise the generic
sentence disappears. Labels remain escaped and permission-filtered, and summary counts keep their existing policy.

A confirmed POST stopped by the early check returns **200** full page / **422** modal with storage intact.
The fresh-write race backstop applies only to exact Django `Model.delete`: adapted native collection emits a private
marker when native protection is observed before any custom collection callback has been entered. `post` translates
that marker after the atomic block unwinds. It does not infer origin from graph certification or traceback frames.
Native `PROTECT` stops immediately; `RESTRICT` reconciles the supported native closure. Provider-deleted rows do not
clear a native restricted row outside that closure.

Other actual model methods receive `delete(using=...)` once, retaining ordered sibling reordering and polymorphic
parent semantics. Their stale protection errors propagate. Custom callbacks, factories, private collectors, loaders,
signals and lifecycle hooks also retain their errors. A custom callback that returns before a later native block
makes that later native error propagate too: its effects may already have happened. With `cv_atomic=False`, database
effects can survive that failure; external I/O cannot be rolled back even with an atomic block. Commit callback
failure leaves committed deletion intact. Friendly native markers do not certify external rollback.
Delegate custom `post` to the standard path for HTTP handling; direct `cv_form_valid_process` callers own the gates.

Inspection uses full display rows, not `NestedObjects` or executable collection. Large cascades still materialize;
there is no large-graph bound. ORM reads can run application converters/managers/read signals. Providers and filters
must be read-only trusted application code, not a sandbox. Read/provider/render failures propagate.

### Safe deletion preview overrides

Remove every `cv_get_related_objects()` override immediately. Startup check **`viewset.E263`** and runtime
`ImproperlyConfigured` name `cv_get_delete_preview` and `cv_filter_related_objects` as replacements; the legacy method
is never invoked. Its base implementation remains a read-only accessor, and the old `RelatedObjects` import works.

This example assumes your existing `Document.delete(*, using)` deletes `PreviewNote` rows whose integer
`document_key` equals the document PK, then delegates to Django. That method's only extra deletion effect is these
notes. Move the old preview's extra rows into a boundary contribution; narrow only already-permitted display data.
Import your existing ViewSet from a module that does not import this view. The example deliberately leaves other
boundaries unresolved. Do not attest this contract for an arbitrary model or library override.

```python
from crud_views.lib.crispy import CrispyDeleteForm, CrispyViewMixin
from crud_views.lib.deletion import DeletePreviewContribution
from crud_views.lib.views import DeleteViewPermissionRequired
from myapp.models import Document, PreviewNote
from myapp.viewsets import cv_document


class DocumentDeleteView(CrispyViewMixin, DeleteViewPermissionRequired):
    cv_viewset = cv_document
    form_class = CrispyDeleteForm
    cv_show_related_objects = True

    def cv_get_delete_preview(self, boundaries, *, using):
        contributions = list(super().cv_get_delete_preview(boundaries, using=using))
        for boundary in boundaries:
            if boundary.kind == "model_delete" and boundary.model is Document:
                notes = tuple(PreviewNote.objects.using(using).filter(document_key__in=boundary.source_pks))
                contributions.append(DeletePreviewContribution(boundary, deleted=notes, complete=True))
        return contributions

    def cv_filter_related_objects(self, user, related):
        related = super().cv_filter_related_objects(user, related)
        # Additional business redaction after core/Guardian authorization, never raw protected rows.
        return related._replace(protected=[row for row in related.protected if not getattr(row, "is_archived", False)])
```

Use the corresponding Guardian base class in a Guardian project. Its `super()` supplies the Guardian projection;
do not reapply the core model-permission filter afterward. The filter runs only with display enabled. The provider
runs even with display disabled, before the unfiltered blocked flag is computed. Never call deletion to simulate a
preview. Each boundary must match all six fields of the current supplied descriptor: `kind`, `model`, `field_name`,
`using`, **ordered** `source_pks` and `field_model`. Model-delete boundaries retain `field_model=None`.
Saved same-alias model tuples are required; invalid, duplicate, stale or cross-alias contributions raise `ValueError`.
`complete=True` attests only this boundary, not purity or completeness of other effects.

### Describing custom deletion effects

Suppose `Attachment.document` uses your custom `delete_attachments(collector, field, sub_objs, using)` handler,
whose complete effect is to cascade-delete those Attachment rows, with no further attachment relations or effects.
Describe that effect with reads on `using`; do not call the handler. Keep `complete=False` until you can attest the
whole effect. This standalone view is an alternative to the preceding one; combine their provider loops if you
need both descriptions. Any custom root-model method remains a separate unresolved boundary here.

**Immediate provider migration:** `DeletePreviewBoundary` appends the immutable `field_model` identity field.
Select supplied field descriptors by their declaring owner as well as source model and field name, as below.
Old copied **ownerless** `on_delete` or `private_relation` descriptors now raise `ValueError` before confirmation;
there is no grace period. Do not reconstruct an ambiguous source/name descriptor. A reconstructed descriptor must
equal a supplied descriptor in all six fields, including owner, alias and the exact ordered source batch.
Model-delete descriptors keep `field_model=None` and their existing construction remains valid.

Here `model is Document` and `source_pks` identify the inspected Document rows; `field_model is Attachment`
identifies who declares `document`, not those source rows. Each reverse relation, unsupported parent link and
private relation retains its declaring field model. A newly added `OtherAttachment.document` has a separate
boundary, including when it has no rows. The provider below must leave that boundary incomplete until another
explicit description attests it. One owner's contribution cannot complete another owner's effects.

```python
from crud_views.lib.crispy import CrispyDeleteForm, CrispyViewMixin
from crud_views.lib.deletion import DeletePreviewContribution
from crud_views.lib.views import DeleteViewPermissionRequired
from myapp.models import Attachment, Document
from myapp.viewsets import cv_document


class DocumentEffectsDeleteView(CrispyViewMixin, DeleteViewPermissionRequired):
    cv_viewset = cv_document
    form_class = CrispyDeleteForm
    cv_show_related_objects = True

    def cv_get_delete_preview(self, boundaries, *, using):
        contributions = list(super().cv_get_delete_preview(boundaries, using=using))
        for boundary in boundaries:
            if (
                boundary.kind == "on_delete"
                and boundary.model is Document
                and boundary.field_model is Attachment
                and boundary.field_name == "document"
            ):
                rows = tuple(Attachment.objects.using(using).filter(document_id__in=boundary.source_pks))
                contributions.append(DeletePreviewContribution(boundary, deleted=rows, complete=True))
        return contributions
```

If your read-only policy also finds protected rows, return them as `protected=(row, ...)`: this is an additive veto
even without native protection. Contributions cannot remove native blockers or expand native `RESTRICT` closure.
Do not use `complete=True` merely to remove a warning. Full API fields and limits are in
[Inspection and provider API](reference/delete_view.md#inspection-and-provider-api).

### Copied delete templates with incomplete previews

Save this complete content override as `myapp/delete.content.html` and set your delete view's
`cv_content_template` to that path. It uses the package form frame and your copied snippet. The independent warning
survives previews disabled, hidden labels and custom protection. No extra acknowledgement replaces the ordinary
confirmation.

<!-- protected-delete-recipe: content -->
```django
{% extends "crud_views/snippets/form_frame.html" %}
{% load crud_views i18n %}
{% block cv_form_body %}
    {% if delete_preview_incomplete %}
        {% cv_alert "warning" text=_("This preview is incomplete. Custom deletion behavior may affect additional objects.") %}
    {% endif %}
    {% if delete_protection_errors %}
        {% include "crud_views/snippets/delete/protection_errors.html" %}
    {% else %}
        {% if related_summary or has_protected_objects or related_objects or delete_preview_truncated %}
            {% include "myapp/delete_related.html" %}
        {% endif %}
        {% if not has_protected_objects %}
            <form class="cv-form" method="post" action="{{ request.get_full_path }}" novalidate>
                {% csrf_token %}
                {{ form.non_form_errors }}
                {% cv_render_form %}
            </form>
        {% endif %}
    {% endif %}
{% endblock %}
```

Save the companion snippet as `myapp/delete_related.html`. Keep both notice branches; use only the filtered labels.
Partial counts stay numeric, qualified by the heading. A copied alert leaf must render body/text too.

<!-- protected-delete-recipe: related -->
```django
{% load crud_views i18n %}
<div class="cv-related-objects mb-3">
    {% if delete_preview_truncated %}
        {% cv_alert "warning" text=_("This preview is shortened. Additional objects are not shown.") %}
    {% endif %}
    {% if has_protected_objects %}
        {% if protected_objects %}
            {% with items=protected_objects %}
                {% cv_alert "error" heading=_("Deletion is blocked by protected relationships:") body_template="myapp/delete_protected.html" %}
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
</div>
```

Save the independent protected-list body as `myapp/delete_protected.html`. This body is included inside the shared
alert frame; it owns neither the heading, icon, role nor dismissal. Its marker makes the custom recipe observable.
Keep explicit autoescape even when an outer template disables it (trusted Django safe strings retain their usual
semantics). Each entry has exactly `obj` and `url`; model fields are accessed as `node.obj.field`. Protected entries
always have `url=None` and render plain text, even with linking enabled. The old `if node.url`/`else` body remains
shape-compatible and always takes the text branch. There is no parallel legacy collection of model instances in context.

<!-- protected-delete-recipe: body -->
```django
{% autoescape on %}<ul data-protected-delete-recipe="body">{% for node in items %}<li>{% if node.url %}<a href="{{ node.url }}">{{ node.obj }}</a>{% else %}{{ node.obj }}{% endif %}</li>{% endfor %}</ul>{% endautoescape %}
```

The three marked fences above are the complete content/snippet/body chain. Recipe consumers capture exact UTF-8/LF
bytes after the opening fence through the final body newline, without trimming or dedenting. Each marker must be
unique and immediately precede its `django` fence; missing, duplicate, separated or wrong-language markers fail
validation. Tests and browser evidence use those same bytes and SHA-256 identities.

`cv_show_related_objects` enables detailed context; `cv_link_related_objects` enables optional **cascade** links.
Visibility filtering and display selection happen before cascade URL generation. Anchors perform ordinary full-page
navigation, including from a delete modal; the actual destination request remains authoritative. Protected labels
never become links. See [cascade linking](reference/delete_view.md#linking-related-objects).
Outer copied templates need the new `delete_preview_truncated` notice and independent summary/detail guards even
when their protected body remains compatible. Show exactly one translated shortening notice above all object lists
only when a further visible occurrence is omitted. Keep `delete_preview_incomplete` separate: both warnings can
appear together. Render a selected solo root even when `related_summary` is empty; that root consumes a slot.
With a limit of one, root alone is exact-at-cap, while root plus one visible child is overflow. Application-redacted
summaries must not hide retained details, and empty cascade details must not render a heading or empty list.
Collector/provider `protected` values and `cv_filter_related_objects(user, related)` inputs remain model instances;
only the filtered template context changes. Keep the independent `has_protected_objects` guard even if the list is
empty or absent with previews disabled. Migrate copied generic alert-items snippets immediately.

### Delete method signatures and database selection

Custom and library model methods execute once as `delete(using=...)`, preserving their real semantics. A method
without keyword `using` (including a positional-only parameter) fails startup check **`viewset.E264`** and raises
`ImproperlyConfigured` before invocation. Opaque signatures fail at runtime and require an inspectable adapter.
For your own model, accept and forward `using`; for example:

```python
def delete(self, *, using=None, keep_parents=False):
    return super().delete(using=using, keep_parents=keep_parents)
```

An inspectable `def delete(self, **kwargs): return super().delete(**kwargs)` adapter also works. Do not catch a
`TypeError` from inside deletion and retry, or bypass ordered/polymorphic overrides through `Model.delete`.

`cv_get_delete_db_alias()` is the new pinned accessor. After authorized saved-object resolution it calls the
`cv_get_db_alias()` selection hook once, validates the configured alias and shares it across inspection, deletion,
default atomic and `on_commit`. Its delete default uses `router.db_for_write(type(self.object), instance=self.object)`.
Before a saved target exists it raises `ImproperlyConfigured`. Direct process callers must supply one and own
authorization/confirmation. A selector may intentionally choose another alias: native execution reloads the same
model/PK there immediately before collection, using current non-PK and actual parent-link values rather than cached
parent descriptors. Custom methods still execute on the original authorized instance with `using` and own their
relation routing and external effects. Request inputs do not select the alias. See
[Execution order](reference/delete_view.md#execution-order) for native origin/PK state, missing-selected-row
propagation, null-join semantics and concurrency limits.

Migrate custom delete atomic overrides from repeated `cv_get_db_alias()` calls to the accessor:

```python
from django.db import transaction


def cv_get_atomic(self):
    return transaction.atomic(using=self.cv_get_delete_db_alias(), savepoint=False)
```

Preserve your `cv_atomic` policy when needed, or call `super().cv_get_atomic()`. Application hook queries must use
the intended alias explicitly. Atomic overrides and routers remain trusted; no cross-database transaction or
rollback of external effects is supplied. Generic create/update/resource lifecycle remains unchanged.

### Guardian permission keys

`GuardianViewSet.assign_perm`, `remove_perm` and `get_objects_for_user` now raise **`ValueError`**, rather than
`KeyError`, for an unknown key. Replace downstream `except KeyError` expectations with `ValueError` where handling
an invalid application selection is appropriate. Empty strings and **all non-string inputs** (`None`, integers,
bytes, lists, dicts) are programming errors with the same diagnostic, not silent denial. Validation precedes the
inactive-user shortcut, target queryset access and Guardian calls/writes. A valid key for an inactive user still
returns an empty queryset. No case, whitespace or Unicode normalization is performed.

For a `GuardianViewSet` with configured keys `zebra`, `réviser`, `alpha`, requesting `view` produces exactly:

```text
Invalid permission key 'view'. Valid keys: 'alpha', 'réviser', 'zebra'.
```

The message uses `repr` of the supplied value and the actual sorted configured keys:
`ValueError(f"Invalid permission key {perm!r}. Valid keys: {', '.join(repr(key) for key in sorted(self.permissions))}.")`.
Use the configured key exactly, and let programming errors propagate. Here `cv_document` is your existing
**GuardianViewSet**, and a valid `permission_key` is a string from its `permissions` mapping:

```python
from myapp.viewsets import cv_document


def visible_documents(user, permission_key):
    return cv_document.get_objects_for_user(user, permission_key)
```

The helper remains strict and reads an immutable `MappingProxyType` policy; per-view global fallback is independent.
Manage dictionaries are detached display copies, not mutable authority. Supported delete-preview database topology
requires actor/auth/grant/content-type routes co-located with candidate rows; unsupported topology hides labels
without clearing protection or aggregates. See [Guardian database topology](reference/guardian.md#delete-preview-database-topology).
The configured Car helper/list mismatch is repaired as described below. That bounded repair does not settle the
separate unclassified AUTH-06 residual or unspecified custom-PK/database-cast/collation precision backstop.

### Guardian configured content-type permissions

`GuardianViewSet` now discovers default permissions through Guardian's configured `GUARDIAN_GET_CONTENT_TYPE`
resolver. Previously a Car ViewSet inferred `app.view_car` even when Guardian selected Vehicle, so a valid
`view_vehicle` grant could raise `MixedContentTypeError` in the helper or list. Under a polymorphic-base resolver,
`GuardianViewSet(model=Car)` now infers `app.view_vehicle`; its queryset still contains Car instances.
With the default concrete resolver, Car retains `app.view_car`, while PublisherProxy uses `app.view_publisher`.

Set `GUARDIAN_GET_CONTENT_TYPE = "polymorphic.contrib.guardian.get_polymorphic_base_content_type"` in Django settings
before starting the application. After migrations have created Vehicle's permissions, put the following in your
ViewSet module. Here `myapp.models.Car` inherits from `Vehicle`. Include `cv_car.urlpatterns` in your project's URL
configuration as for other ViewSets. The functions accept an existing user/group and select a saved Car by PK.
Call `grant_car_view(user, car.pk)`, query `visible_cars(user)`, and use
`revoke_car_view(user, car)` to remove that grant. The registered strict list uses the same permission mapping.

```python
from crud_views_guardian.lib.views import GuardianListViewPermissionRequired
from crud_views_guardian.lib.viewset import GuardianViewSet
from myapp.models import Car

cv_car = GuardianViewSet(model=Car, name="configured_car")


class CarListView(GuardianListViewPermissionRequired):
    cv_viewset = cv_car


def grant_car_view(user_or_group, car_pk):
    car = Car.objects.get(pk=car_pk)
    cv_car.assign_perm("view", user_or_group, car)
    return car


def visible_cars(user, queryset=None):
    return cv_car.get_objects_for_user(user, "view", qs=queryset)


def revoke_car_view(user_or_group, car):
    cv_car.remove_perm("view", user_or_group, car)
```

Audit existing grants against the selected content type before deploying; this discovery correction does not copy
or convert stored permission rows. Defaults include only Permission rows on that selected type. For example,
Vehicle's `inspect_status_vehicle` becomes key `inspect_status` with value `app.inspect_status_vehicle`.
Only the exact terminal `_<selected_type.model>` suffix is removed. Child-only `child_only_car` is no longer an
inferred key when the selected type is Vehicle; move the intended permission/grants to Vehicle or deliberately
choose a compatible resolver and mapping. There is no compatibility grace period or child/base permission union.

An application's explicit `permissions` property override remains authoritative: exact string keys and qualified
values are forwarded unchanged. No trimming, normalization or automatic child-to-base translation occurs.
An explicit `app.view_car` mapping under a Vehicle resolver remains incompatible and raises Guardian's original
`MixedContentTypeError`; fix the configuration rather than catching it as empty access. Invalid keys still raise
`ValueError` with the actual sorted available keys, including selected-type custom keys.

Nonempty discovered defaults are cached on the ViewSet for its process lifetime; empty discovery retries.
Configure the resolver before startup. Changes to permissions or the resolver after discovery need a fresh
ViewSet or process restart; runtime setting hot reload is not promised. The strict helper, per-view global
fallback, object/group grants, active-superuser behavior and inactive denial remain unchanged for ordinary views.
Earlier unchanged-manage-policy guidance is superseded by
[developer-only diagnostics](#developer-only-manage-diagnostics).

### The Guardian manage page

The context of `GuardianManageView` no longer has `guardian_config.cv_guardian_accept_global_perms`; a template that
reads it renders an empty cell. Read the strict helper policy from `guardian_config.get_objects_for_user`, and each
view's own policy from `views.<key>.guardian_policy`:

```django
{% for view_key, view in views.items %}
    {{ view_key }}: {{ view.guardian_policy.effective_policy }}
{% endfor %}
```

`effective_policy` is `"strict"`, `"global fallback"` or `"not applicable"`. `global_fallback_applicable` and the view's
`cv_guardian_accept_global_perms` (`None` when not applicable) sit next to it. The earlier claim that page access
was unchanged is superseded by [developer-only diagnostics](#developer-only-manage-diagnostics). See
[GuardianManageView](reference/guardian.md#guardianmanageview).

### Nested Guardian create access

`cv_has_access(user, obj)` on a nested `GuardianCreateViewPermissionRequired` denies every argument, including
a parent instance and an own child. The replacement for a parent-based permission check is
`cv_create_has_access(user, rendering_view, parent_obj)`:

- **A concrete-compatible supplied parent takes priority**, including a proxy-declared parent. The supplied
  instance is preserved and checked against the parent's permission policy.
- **An own child with a `ForeignKey` parent** uses the fallback only when it fits the create view's declared
  model solely as a child. `cv_create_has_access` resolves its parent through `ParentViewSet.get_attribute()`
  and checks the result against the same concrete model. Package create controls on child pages use the URL parent
  the request resolved, not the page object's foreign key or `cv_get_parent_object()`.
- **An unrelated object, an own child without its parent, or `None`** denies, superusers included. Pass the parent
  instance to `cv_create_has_access` for an explicit parent permission check.
- **An own child with a `ManyToMany` parent** (`many_to_many_through_attribute`) denies as a direct hook input;
  do not select the first or only related parent. An explicit parent instance is accepted. Package controls
  and `cv_context_has_permission:"create"` on child object/list/create pages use their known URL parent,
  including M2M nesting, and check all known declared ancestor gates before the hook.

For a self-referential Folder whose containing folder is a different row, supplying `folder` checks that
Folder's own PK. Pass `folder.parent` explicitly to check the containing row; matching both roles never
selects the FK fallback. See the adjacent [link-hook migration guidance](#nested-guardian-create-controls)
for zero ancestor-row lookups, configured content types and exact registered public targets.

The create helper checks permission only. A rendered create control also needs its action state: on a child page
`cv_action_enabled` receives the request-resolved parent (the Publisher), while its label template still sees the
page object (the Book). So `cv_context_has_permission` can be `True` while the control renders nothing. A page
that did not run the ancestor guard has no resolved parent, so its nested Guardian create control is hidden.
The recipes in
[Context Buttons](reference/context_buttons.md#cv_context_has_permission-gate-surrounding-markup) and the
[FAQ](faq.md#gate-surrounding-markup-by-permission) show what to use where. On a child **list** page the URL-bound
control and filter both use that parent. Sibling buttons and create-page controls now ask the create hook
after actor admission and declared parent gates pass. The default direct hook checks the signed-in, active
actor and immediate parent only, deliberately repeating that bounded parent check when package gates already
passed; it does not discover or check higher ancestors. A true override cannot bypass package actor or parent
denial, and a false override still denies. Custom `ContextButton.get_context` output is no longer corrected
by key, including `key_target="create"`; use the actual target's `cv_create_has_access` for custom create
permission logic, with the [direct-hook bounds and parent-only limitation](#link-access-hooks) above.
Use [check_link_access](reference/link_access.md) for a complete direct link decision from supplied ancestors;
its reference explains unknown higher levels and the absent rendering view.

Skipping the parent check changed with it. The old `cv_guardian_parent_permission = None` (or the create key) is
removed; see [Removed Guardian parent fields](#removed-guardian-parent-fields). Its replacement,
`AncestorPolicy(provider="none")` on the parent ViewSet, skips only the permission check. A missing URL parent is a
404, a create under a parent whose `cv_action_enabled` is `False` is a 403, and `cv_create_has_access` gives a
concrete-compatible supplied parent priority for an active actor without any grant. Its `ForeignKey` fallback
accepts only an instance of the create view's declared model fitting solely as a child, with a resolved parent
compatible with the same concrete model. `cv_has_access` still denies every
argument on a nested create. Top-level create still needs the model-level `add_<model>`
permission. See
[What the create access helpers accept](reference/guardian.md#what-the-create-access-helpers-accept).

### Inactive users and formset row requests

These are fixes and need no change unless your app relied on the old behavior:

- **Inactive users** (logged in through a backend such as `AllowAllUsersModelBackend` with `is_active = False`) get
  403 from every Guardian view and nothing from the Guardian helpers, superusers included. There is no setting to
  restore their access. See [Inactive users](reference/guardian.md#inactive-users).
- **Formset row requests** run the editor page's gates first: 403 or 404 for users who may not open the editor.
  Their coordinates are then checked against the declaration and the stored ancestry, and a malformed or forged
  request gets 400. `formset.js` sends valid requests. Custom JavaScript or tests that build `template`, `pk`, `num`
  and `formset_parent_prefix_key` by hand must send the values the page renders: `None` for the root of a create
  page and for unsaved rows (also with UUID keys), `0` as the top-level index, and the declared child index at each
  nesting level. Second/deeper child declarations now retain the same index in page and fragment rendering,
  including nested actions in newly inserted modal rows. Integer/UUID-only prefixes remain the supported boundary; see
  [The AJAX template endpoint](reference/formsets.md#the-ajax-template-endpoint).

## Ordered-view permission class rename

`OrderedUpDownPermissionRequired` is now `OrderedDownViewPermissionRequired`, matching the ordered-down
action it provides. This is a direct pre-1.0 rename with no compatibility alias or error shim.

Before:

```python
from crud_views.lib.views import OrderedUpDownPermissionRequired
```

After:

```python
from crud_views.lib.views import OrderedDownViewPermissionRequired
```

Update subclasses and other references to use `OrderedDownViewPermissionRequired`. Ordering behavior and
the required `change` permission remain unchanged.

## Ordinary formset row cards

Ordinary formset rows now have a card-style fieldset and a singular model-name legend by
default, whether or not the form uses conditional fields. Previously these rows were
unframed. Compact rows are borderless by default: `CompactLayout.row_border` is a keyword-only
strict boolean defaulting to `False`. Set `row_border=True` on each layout to restore the previous
border unless complete-frame suppression is requested. Border-off retains the existing padding,
margin, background and radius; section frames are unchanged. This amends the unreleased compact feature.

To retain plain rows, add `row_legend=False` to **each affected `FormSet` declaration**, including
each child level you want to suppress. For example, with your existing inline formset classes:

```python
from crud_views.lib.formsets import FormSet

questions = FormSet(
    title="Questions",
    klass=QuestionFormSet,
    # Questions keep their default cards.
    children={
        "choices": FormSet(title="Choices", klass=ChoiceFormSet, row_legend=False),
    },
)
```

`False` and `""` remove the **whole row frame, legend, border, background and card padding**
in ordinary and compact layouts, including nested compact padding. They preserve fields,
validation, controls and saving. A parent's choice does not propagate to its children, and
leaf rows require an explicit declaration. `title` and the section frame remain. Ordinary
custom strings retain their capitalization; lazy translations resolve when rendered, with
empty translations suppressing the frame. Compact `None` and non-empty custom/lazy strings leave
the `row_border` choice intact, preserving shared headings without adding individual legends.
Explicit suppression wins over `row_border=True`. Border choices are independent at each level.

Checklist explicitly sets `row_border=True`; compact Request Batches omit it for borderless rows.
Their list/create/update pages explain these choices. Ordinary/compact Questionnaire Choices and
ordinary conference Speakers (localized as Referenten) still suppress the complete frame. Ordinary
Questions and Sessions keep their cards. The conference's `on_off="purge"` policy is unchanged. See the
[Checklist and Sessions/Speakers recipes](reference/formsets.md#row-cards-and-legends).

If you override `crud_views/formsets/formset.html`, review the optional
`fieldset.cv-formset-row-card` and `legend.cv-formset-row-legend` inside the existing
`div.cv-formset-row`. Preserve that functional wrapper and its `cv-data-*` attributes, keep
child formsets inside the owning row, and apply the same condition to opening and closing
fieldsets. CSS selectors that assumed `.cv-formset-form` was always an immediate child of the
row may need to account for the new fieldset. Do not apply ordinary card rules to compact
rows. Compact overrides must first emit `cv-formset-row-plain` on the functional row wrapper
when `row_legend is False` or `row_legend == ''`, including lazy empty text. Only otherwise emit
`cv-formset-row-bordered` for `compact_layout.row_border=True`; omitted/False adds no marker.
Do not replace the exact suppression comparison with a truthiness test. Copied/theme CSS must move
any unconditional border from `.cv-formset-row-compact` to
`.cv-formset-row-compact.cv-formset-row-bordered`, with base border `0` and other properties unchanged.
The higher-priority plain rules must still clear border, radius,
background and all padding, including nested `.cv-formset-compact-child` padding, while
preserving headings, grid alignment, labels, focus indicators and controls. Check initial,
invalid and AJAX fragment rendering in your theme.

No database migration is required. See the complete
[row legend API and synchronized nested example](reference/formsets.md#row-cards-and-legends).

## Structured manage cards

Core and Guardian manage pages now use the [structured manage reference](reference/manage.md). This is a visible
output and template-contract **breaking change**, even though existing block names and legacy context shapes
remain compatible. Update CSS, DOM selectors and copied templates expecting the old flat tables.

`permission_holders`, `guardian_config` and `ancestor_policy` blocks replace entire cards at their original
positions. A project override still renders its own output; it does not automatically acquire the signed-in
actor row, active-superuser summary, new matrix or other card enhancements. Preserve or migrate that override
deliberately. Both `manage_checks` (main-column messages) and `manage_checks_clean` (side-column clean strip)
are independently overridable.

Stock templates consume prepared `manage_*` structures. Legacy `data`, `views` and `permission_holders` are
lazy, retain their old shapes, and evaluate their old getter only when used. Overriding `get_view_data()` or
`get_permission_holders()` affects those old keys only; migrate stock-card customizations to the explicit
`get_manage_*(viewset, user)` builders. `ancestor_policy`, `guardian_config`, `cv` and `show_users` also remain.
See the complete [block/context/builder inventory](reference/theme.md#structured-manage-contracts).

The unchanged `crud_views/snippets/guardian/config_table.html` remains usable by an explicit legacy include
with `guardian_config`; stock cards no longer include it. The theme reference provides the compatibility recipe.
Keep Django escaping enabled for prepared strings and supplied labels. Custom output must preserve visibility
policy and access boundaries; a template or data builder does not authorize a request.

Auth-reading builders require the supplied ViewSet's registered manage class and raise
`ImproperlyConfigured("Manage diagnostics require a registered manage view")` before diagnostic reads if it
is truly absent, for example in a deliberately incomplete registration. `manage_views_enabled="no"` is not
absence: both model and Resource ViewSets still register AutoManageView and its URL; the mode controls
availability and context actions.
Pure configuration/route projections have no auth-read dependency. Hierarchy takes URL coordinates explicitly
as `route_kwargs`. Normal constructor provenance is supported; Pydantic `model_construct` bypasses that record
and is unsupported for provenance. No broader Pydantic construction guarantee is introduced.

The new `cv_get_requirement()` classmethod describes configuration, not a user's access. Describe custom
`has_permission()` gates with the same method; arbitrary `dispatch()`/`get_object()` changes cannot be inferred.
The existing manage admission, nested guards and optional-app boundaries remain unchanged. Resource support
is described above; the opt-in another-user evaluator ([#370](https://github.com/jacob-consulting/django-crud-views/issues/370)) is documented in
[Access check](reference/manage.md#access-check). The delivered `cv_manage_view` command ([#371](https://github.com/jacob-consulting/django-crud-views/issues/371)) provides
catalogue discovery, configuration inspection and generated schema output; see the
[command reference](reference/manage.md#cv_manage_view). This additive command preserves page and access-trace
contracts. Custom manage builders should preserve `super()` and complete export metadata as described in the
[customization recipe](reference/theme.md#configuration-export-customization); legacy replacements lacking that
metadata leave the affected export section unavailable rather than reconstructing truncated values.

## Explicit header-icon suppression

Previously, `cv_icon_header=""` inherited the ViewSet's header icon. It now suppresses that icon, just like
`Icon.NONE`. If your view used the empty string to inherit, replace it with `None` or `Icon.VIEWSET_DEFAULT`.

Before, inside a view class:

```python
cv_icon_header = ""  # Previously inherited the ViewSet icon.
```

After, to preserve inheritance, use either form inside that class:

```python
cv_icon_header = None  # Inherit the ViewSet icon.
```

Or import the readable constant in the module and use it on the view:

```python
from crud_views.lib.icons import Icon
from crud_views_object_detail.lib import ObjectDetailViewPermissionRequired


class CustomerDetailView(ObjectDetailViewPermissionRequired):
    cv_viewset = cv_customer  # Existing application ViewSet.
    cv_property_display = [{"title": "Customer", "properties": ["name"]}]
    cv_icon_header = Icon.VIEWSET_DEFAULT  # Inherit the ViewSet icon.
```

For intentional suppression, keep `cv_icon_header=""` or use `cv_icon_header = Icon.NONE` with the same import.
Omitting the attribute still inherits. Custom `cv_header_template` and `cv_header_template_code` content does not
automatically suppress icons: choose inheritance or suppression independently. A `cv_get_header_icon()` override
returning `None` still suppresses the icon dynamically. In the general registry and object-detail group icons,
`None` continues to mean no icon; the inheritance rule belongs only to the view attribute.

This change has no deprecation cycle or compatibility switch. See the complete
[selection table and custom-header recipe](reference/icons.md#view-header-icons).

## Object-detail values and help

Object-detail presentation ([#327](https://github.com/jacob-consulting/django-crud-views/issues/327)) changes three defaults: scalar model choices show readable
labels instead of stored codes; automatic model help is hidden; and stock char/text/default
leaves show the muted em dash for `""` as well as `None`. Rows, titles and explicit detail
remain. Zero, False and whitespace-only strings are still values. No data migration is needed.

Restore automatic terminal-field help project-wide in Django settings:

<!-- object-detail-value-recipe: restore-project-help -->
```python
CRUD_VIEWS_OBJECT_DETAIL_SHOW_HELP_TEXT = True
```

Or opt in for one view using an existing Book `cv_book` ViewSet:

<!-- object-detail-value-recipe: restore-view-help -->
```python
from crud_views_object_detail.lib import ObjectDetailViewPermissionRequired


class BookDetailView(ObjectDetailViewPermissionRequired):
    cv_viewset = cv_book
    cv_object_detail_show_help_text = True
    cv_property_display = [{"title": "Book", "properties": ["title", "publisher__name"]}]
```

Use `cv_object_detail_show_help_text=False` to hide automatic help on one view, or `None`
to inherit the project setting. Property `detail=True` forces terminal help;
`detail=False` or `detail=""` suppresses it. Omitted/None inherits and explicit nonempty/lazy
text wins. See the [exact precedence and cached setting lifetime](reference/object_detail_settings.md#help-text-precedence).
Intermediate relationship help is no longer a fallback for missing terminal help.

Restore stored-code presentation per property; explicit `type` alone does not opt out:

<!-- object-detail-value-recipe: restore-raw-choice -->
```python
from crud_views_object_detail.lib import x

process_property = x("process", choices_display=False)
```

There is no project/view choice-display switch. Scalar string/integer/boolean choices and
terminal scalar choices across FK/O2O paths are supported; collection choice mapping remains
unsupported. See [raw/display ownership and missing-owner semantics](reference/object_detail_configuration.md#choice-labels-and-raw-values).

### Copied value templates

Update copied `char.html`, `text.html` and `default.html` leaves to use `display_value` for
output and the exact `is None or == ""` check. Keep `text.html`'s existing newline filter
branch. Execute/adapt the [copied text leaf](reference/object_detail_configuration.md#copied-text-value-template).
For badges use the updated [native badge recipe](reference/object_detail_badges.md#native-semantic-badge-template):
retain the raw `value is None` guard and truthy `prop.badge_label` override, then fall back
to `display_value`. Do not apply the text empty-string marker to badges.

`value` and `prop.value` stay raw for custom templates, badge maps/functions and links;
`prop.choice_label` and `display_value` are separate presentation data. Explicit property
templates still own their output (after resolved badges). Keep autoescaping enabled and do
not mark model labels/help safe. Consumer-owned templates and group filtering are not removed
automatically. Subclass complete object-detail views directly; see the adjacent
[composition warning and core/Guardian/polymorphic examples](reference/object_detail_view.md#compose-pattern-guardian-polymorphic).

## Action tooltips

Context/list icon-only actions now use the existing nonempty short caption as `cv_title`, with full-caption
fallback. Their full hidden `cv_label` stays unchanged; shortening the tooltip does not shorten the accessible
caption. Effective `label` / `both` modes and missing-icon fallbacks to visible text have no generated title or
tooltip marker. Empty tooltip text emits neither attribute. All visibly labelled context/list/card overflow items
omit automatic titles and tooltip markers, regardless of the action's inline mode. The overflow toggle is unchanged.

**Copied button and menu leaves must migrate immediately.** Use the complete, executable
[action leaf](reference/buttons.md#copied-action-leaf) and
[menu leaf](reference/buttons.md#copied-menu-leaf) recipes. An existing action copy that already consumes guarded
`cv_title` and full hidden `cv_label` needs no markup edit, but must adopt the changed field semantics in its
documentation and tests. A copied menu must remove its native-title branch; preserving that historical output is
not a supported migration path. Keep autoescaping, the hidden full caption, classes and active/disabled handling,
plus the link, POST and modal hooks shown in the recipes.

Cards retain their caption precedence: explicit card label, short caption, full caption, then key. Form buttons
retain their separate resolved-caption and extra-attribute ownership: generated icon titles use the form label;
application-supplied tooltip attributes in visible form modes remain application-owned. A raw custom
`ContextButton` template must normalize through the existing tag, as in the
[raw-context recipe](reference/buttons.md#raw-contextbutton-template), before expecting flat leaf fields.
Custom button labels and application-owned attributes are preserved. Full-caption/helper APIs remain available;
there is no new tooltip setting or runtime diagnostic.

The confirmed defect was the long tooltip on icon-only list actions. A separate visible-label defect was not
established; their existing no-generated-tooltip behavior is preserved. The caption changes do not change
hover/focus behavior, initialization, hide/dispose, adapter opt-out or application-owned tooltips; see
[Tooltips](reference/javascript.md#tooltips). Filter toggles, property-detail tooltips, formsets and card-order
controls are outside this action-caption change.

## Presentation contracts

### Heading hosts and sizing

Update copied page, modal and group title templates now. Use the executable
[page and modal recipes](reference/templates.md#page-title-recipe),
[plain group recipe](reference/icons.md#plain-group-title-recipe) and
[title-button recipe](reference/icons.md#title-button-recipe). Each calls
`cv_heading_icon` and consumes `host_class` on the title-bearing element plus
`inline_html` exactly once. For interactive titles the button owns the host class,
not the enclosing heading. Empty/disabled icons leave visible text intact.

`cv_heading` keeps semantic heading levels; `size` selects `heading:size-1` through
`heading:size-6`, independently of the semantic level. Map or suppress these classes
using the [native heading class table](reference/theme.md#native-heading-class-table).
Style shared `heading:icon-host` / `heading:icon-inline` slots or their
`heading-page`, `heading-modal`, and `heading-group` overrides.

The old page `cv_header_icon` body block placement is superseded by the projection:
override `cv_get_header_icon()` or registry/classes instead. Keep `cv_header` for
visible-title customization. The **tag** `cv_header_icon` remains callable for standalone
icon rendering; it is not the host-aware heading recipe. Split-card group icons now
use heading-group slots; copied `text-default fs-5` styling must move there if desired.
Intentional markup changes remove nested page heading wrappers, put host icons on titles,
and render element-library icons once. Redeploy copied templates with these changes.

### Interactive object-detail templates and targets

Replace copied object and group templates together using the executed
[tabs and accordion recipes](reference/object_detail_layout_packs.md#copied-interactive-templates).
Use `component.groups` and forward `presentation` / `component` to `render_group`.
Both triggers and panels read the same `presentation.selected` flag; the first tab and panel are active,
and the first accordion group starts open. Keep the stock marker and panel reading/focus stop,
or follow the reference's theme qualification and verify your own focus sequence.

Old title-slug selectors and fixed accordion root IDs are obsolete. Supply
`cv_object_detail_id` / `cv_get_object_detail_id()` (or tag `component_id`) and explicit
group `id` keys, then update links, Selenium selectors and scripts to the
[length-prefixed formula](reference/object_detail_layout_packs.md#template-projection-and-stable-targets).
Use the executable [page/modal hook](reference/object_detail_configuration.md#page-and-modal-identity)
to distinguish actual modal requests; additional instances require distinct tokens.
Generated IDs intentionally change across renders; explicit group keys preserve targets
through translation and reordering. Stable IDs do not add fragment-driven activation or persistence.

Applications own unique namespaces for independently fetched modal content and fresh
backend renders without scope transport whose output is later assembled into one page.
Includes/inheritance and explicitly transported library rendering still detect collisions;
see the precise [collision detection boundary](reference/object_detail_layout_packs.md#collision-detection-boundary).
Redeploy templates and collected/bundled static assets together. The additive semantic badge
fields do not require a template migration: default Bootstrap output remains unchanged.
Native themes can use the tested [badge recipe](reference/object_detail_badges.md#native-semantic-badge-template)
and [minimal native layout](reference/object_detail_layout_packs.md#minimal-native-layout).

### Object-detail accordion defaults and tab adapters

The first accordion group now starts open on full pages and fresh modal loads. Put the most useful group first;
opening another closes the previous one, and users may close all. Standalone `render_group` starts open too.
There is no configurable selection, start-collapsed/open-all mode or persistence across reloads.

The projection source is unchanged: forward `component.groups` entries as `presentation`, and use
`presentation.selected` in all three copied group-template state conditions: omit the button's `collapsed`
class when selected, set `aria-expanded` to true only when selected, and add the panel's `show` class only
when selected. Preserve scoped IDs, reciprocal ARIA references and the conditional shared parent. Replace
copied object/group files together from the [executable recipes](reference/object_detail_layout_packs.md#copied-interactive-templates).
Do not derive selection from an inner loop or add selection to group configuration.

`cv.bootstrapAdapters(namespaceOrProvider)` now returns tab operations alongside its existing entries.
A complete custom adapter map must supply both callable `tab.init(el)` and `tab.dispose(el)` methods,
or obtain the tab entry from the factory. Use the [executed namespace and complete-map examples](reference/javascript.md#cvadapters)
and [load-order guidance](reference/assets.md#object-detail-tab-initialization-order). Missing Tab/entry is a no-op;
malformed present entries and provider/component errors propagate. No missing-library keyboard fallback is promised.
The existing `cv.initObjectDetailTabs(root=document)` custom-insertion API remains repeat-safe and does not
activate or focus tabs; the UI library owns keyboard behavior. A late provider needs an explicit initializer call.

### Filtered object-detail assets

The installed object-detail extension registers `crud_views_object_detail/js/tabs.js`.
Default `cv_sources("js")` (`keys=None`) already includes the registered extension.
An explicit core-only filter, `keys=["crud_views"]`, omits it. Replace that filter
with both bundle keys; this does not change pipeline filtering semantics:

```python
from crud_views.lib.pipeline import cv_sources

sources = cv_sources("js", keys=["crud_views", "crud_views_object_detail"])
```

Use `sources` as the pipeline package's `source_filenames`; keep it lazy in settings.
Do not add a duplicate direct script when your bundle already includes it. Load core `adapters.js` before the
object-detail extension and finish selected-theme wiring and library loading before initialization. On an
already-ready document the extension initializes immediately, so wiring must precede the extension itself.
Apply this deadline to custom bundles too; late provider resolution does not schedule a retry. Call
`cv.initObjectDetailTabs(root)` after late library availability or custom insertion. Rebuild/redeploy static
bundles along with copied templates; see [asset order](reference/assets.md#object-detail-tab-initialization-order).

### Removed card label keyword

Before migration, `CardAction(key="detail", no_label=True)` requested icon-only output.
That keyword is removed: **every supplied value**, including `False`, `None`, and use
alongside `label_mode`, now raises a Pydantic validation error naming `label_mode`.
Omit it to inherit, or choose the supported explicit mode:

```python
from crud_views.lib.view import CardAction

action = CardAction(key="detail", label_mode="icon")
inherited = CardAction(key="detail")
```

The template-leaf flag `cv_label_visible` is replaced by `cv_label_mode`, with the supported values
`"label"`, `"icon"` and `"both"`. Copied action leaves such as `crud_views/tags/button/action.html`
must branch on `cv_label_mode` to choose visible text, an icon with a hidden label, or both. This is a
template-leaf migration, separate from Python's rejected `no_label` keyword and the ignored
`cv_no_label` context variable below.

Before migration, copied leaves read `cv_no_label`. Use `cv_label_mode` in replacement
leaves; within an existing action context (including its resolved access permission,
URL, label and icon), forward the mode to the real renderer:

```django
{% load crud_views %}
{% with cv_label_mode="icon" %}{% cv_button "card" %}{% endwith %}
```

A stray legacy template `cv_no_label` variable is ignored, never projected, and no longer
raises through an obsolete guard. This differs from Python's presence-based rejection.
The accepted `cv_context_actions_label_mode` and `cv_context_action_label_mode` APIs both
remain unchanged; their plural/singular names have distinct meanings and are not aliases
being removed. Existing card/action mode precedence remains intact.

### JavaScript

- **`cv.cvModalOpen(url, size)` and hand-written `data-cv-modal-size`** take the same tokens as `cv_modal_size`:
  `cv.cvModalOpen(url, "lg")`, `data-cv-modal-size="lg"`. No check can see these; an old `"modal-lg"` silently opens
  the default size.
- **jQuery** is only needed on pages with formsets and by jQuery-based extensions
  ([jQuery](reference/javascript.md#jquery)). The core scripts use the DOM API and talk to Bootstrap through
  `cv.adapters` ([`cv.adapters`](reference/javascript.md#cvadapters)).
- **Tooltips.** Icon-only buttons, the filter toggle, the card-order toggles and the formset controls carry
  `data-cv-tooltip`. With Bootstrap's JavaScript loaded they now show Bootstrap tooltips instead of the browser's
  `title` tooltip ([#202](https://github.com/jacob-consulting/django-crud-views/issues/202)). To keep the browser tooltip: `cv.adapters.tooltip = {init() {}}`
  ([Tooltips](reference/javascript.md#tooltips)).
- **Dismissible alerts** close through `cv.adapters.alert`, called by `viewset.js` after `adapters.js`; with
  `{% cv_js %}` there is nothing to do. A script of yours that replaces the whole `cv.adapters` map after core loads
  must provide `alert` as well ([Hooks instead of copies](#hooks-instead-of-copies)), and a copied alert frame
  needs the new close hook ([Contract changes](#contract-changes-in-templates-you-still-override)).

### CSS and tests that select on markup

None of these raise anything. Check your stylesheets, your JavaScript selectors and any test that asserts on HTML:

- **Table sort icons [0.30]** are Font Awesome 6 (`table-sort-asc` = `fas:angles-up`, `table-sort-desc` =
  `fas:angles-down`), and ascending now points up.
- **Icons [0.30]** render with `aria-hidden="true"`; the menu icons use `cv-icon-fw` instead of `fa-fw`.
- **Card list pagination** ([#241](https://github.com/jacob-consulting/django-crud-views/issues/241)): the arrows are the `page-previous` / `page-next` icons followed or preceded by a
  visually hidden "previous" / "next", not `&laquo;` / `&raquo;`. A disabled end is
  `<a class="page-link" aria-disabled="true">` without `href`, not a `<span>`. The current page carries
  `aria-current="page"`.
- **Table pagination**: the stock django-tables2 template uses the same markup. The visible "previous" / "next"
  text with `&laquo;` / `&raquo;` becomes the icons with hidden labels. The current page is a
  `<span class="page-link">` in `li.active[aria-current="page"]` instead of a link. The missing direction is now
  rendered as a disabled `li` instead of being left out, and the `<nav>`'s label is the translated "pagination"
  instead of "Table navigation" ([Table pagination overrides](#table-pagination-overrides)).
- **`hidden` instead of `d-none`** ([#232](https://github.com/jacob-consulting/django-crud-views/issues/232)): the filter toggle's icon spans and the hidden POST forms behind list and
  card actions use the `hidden` attribute. The filter toggle carries `aria-expanded`, `aria-controls="filter-collapse"`
  and `cv-key="filter"`.
- **Buttons:** one attribute order for every button; card buttons carry `cv-key`; card POST actions render
  `<button type="button">`; the active toolbar action carries `aria-current="page"`; a list or card button whose
  target is the current view renders `active`; the card row carries `cv-card-container`; card menu forms render
  before the row.
- **Form buttons:** the crispy form buttons are `<button>` elements instead of `<input>`
  ([Form buttons](#form-buttons)). The cancel button renders `btn btn-secondary` (was `btn btn btn-secondary`), the
  filter reset `btn btn-secondary` (was `btn btn-inverse btn btn-secondary`), and the Delete label is translated.
- **Tooltip markup** ([#202](https://github.com/jacob-consulting/django-crud-views/issues/202)): the formset controls' `title` is the translated text of their `aria-label` ("Move up",
  "Move down", "Add row", "Delete row"), no longer `up` / `down` / `add` / `delete`. The object-detail
  property-detail button uses `title` instead of `data-bs-title`.
- **Action tooltips** ([#304](https://github.com/jacob-consulting/django-crud-views/issues/304)): context/list icon titles use short captions, while full hidden captions remain;
  context-menu native titles are removed. Update copied leaves and title assertions ([Action tooltips](#action-tooltips)).
- **Alerts** ([#250](https://github.com/jacob-consulting/django-crud-views/issues/250)): the delete page's protection and related-objects alerts and the guardian manage page's config
  alert gain `role="alert"` and an icon before the heading.
- **Alert close control:** the dismissible alert's close button carries `data-cv-alert-dismiss` instead of
  `data-bs-dismiss="alert"` ([Contract changes](#contract-changes-in-templates-you-still-override)).
- **Empty button containers** ([#265](https://github.com/jacob-consulting/django-crud-views/issues/265)): a toolbar, list row or card whose actions are all hidden for the user renders
  no container at all, so `[cv-list-container]` (or `cv-context-container`, `cv-card-container`) is not in every row
  any more. Selectors that expect it must handle its absence.
- **Container label** ([#266](https://github.com/jacob-consulting/django-crud-views/issues/266)): the toolbar and list row `aria-label` is translated ("Aktionen" on a German page).

## Form ownership and theme adoption

Migrate application helpers and copied form templates immediately when upgrading. There is no compatibility
period for nested helper-owned forms. The DOM fix and the helper/template policy changes are distinct:
stock create/update/custom/delete frames remove the inner form and second CSRF input while preserving the
outer attributes and controls; workflow now uses the same boundary. Only the target content owns this one
form/token; auxiliary sibling forms retain their independent tokens. All nested forms, including unclassed ones,
are invalid. No form/button golden changes beyond the reviewed ownership correction are required.

### Page-owned forms and helpers

Library helpers already use `form_tag=False`. Set it on your custom helper too; `cv_render_form` rejects
`form_tag=True` with `ImproperlyConfigured` in both strict and non-strict modes. A computed helper remains valid:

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

Move intended method/action/id/enctype/other outer attributes to the page template. They are never transferred
from the helper. Supply `form_id` in context; retain the normal request and CSRF context:

```django
{% load crud_views %}
<form class="cv-form" id="{{ form_id }}" method="post" action="{{ request.get_full_path }}" enctype="multipart/form-data" novalidate>
    {% csrf_token %}
    {{ form.non_field_errors }}
    {% cv_render_form %}
</form>
```

Nonempty raw `form_action`, `form_id`, `attrs`, `form_class`, and a `form_method` other than `"post"` warn when
strict mode is off and raise `ImproperlyConfigured` when it is on. Ordinary defaults are quiet; an explicit
assignment equal to a default is not promised detectable. Helper method/classes may still affect pack internals;
field/label/media/layout settings remain separate. `cv_render_form` selects the helper once and suppresses only
its inner token without mutating the caller's helper/layout. Do not put `safe` on caller-controlled attributes.
Redundant parent helper overrides that only set `form_tag=False` may be removed; inherited library providers
recover W292 inspection without form construction. Custom overrides retain their existing diagnostic boundary.

### Copied form and workflow templates

Update both kinds of copies below. A legacy template resolving `form.helper` again, or calling implicit crispy,
can emit duplicate tokens even though the page calls `cv_render_form`. Such bypasses cannot be automatically
diagnosed. The fix is to migrate the copy, not to strip HTML or override global crispy templates.

### Selected inner helper

Replace a copied `crud_views/tags/form.html` with this inner body. The selected render-local helper is provided by
`cv_render_form`; do not reselect it:

```django
{% load crispy_forms_tags %}
{% crispy form cv_form_helper %}
```

### Workflow action body

In a copied `crud_views_workflow/view_workflow.action.html`, remove the unused `crispy_forms_tags` load and retain
the heading, non-form errors, branch and outer token while replacing the direct crispy call. Extend the shared
frame and fill `cv_form_body` around the entire choices/empty branch to receive theme framing.

An older empty branch showing only the no-steps notice hides the conflict when another user takes the
last available step. Include the bound transition error after the notice for this case. An ordinary
empty page still shows just the notice.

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
    {% if form.is_bound and form.transition.errors and form.transition.errors.as_data.0.code == "concurrent_transition" %}
        {% include "crud_views_workflow/transition_conflict.html" with field=form.transition only %}
    {% endif %}
{% endif %}
{% endblock %}
```

History remains before and outside this action frame. In a copied history template, wrap only the table with a
div using `workflow:history-wrapper`; put `workflow:history-table` on the table itself. Keep the heading outside
the scrolling wrapper and omit the entire history section when empty. The stock defaults are `table-responsive`
and `table`; broad overflow styling on the whole workflow content can be removed after adopting this structure.

A copied `crud_views_workflow/badge.html` continues to own its chosen markup and receives the existing `state`,
`name` and `class` plus additive `badge_class`. Remove a redundant badge copy and use the
[conditional class-registration recipe](reference/theme.md#optional-workflow-classes), or explicitly consume
`badge_class` with the documented [missing/disabled distinction](reference/workflow_view.md#themeable-state-badges).
`BadgeEnum`, `STATE_BADGES` and `STATE_BADGE_DEFAULT` remain unchanged.

Protected delete and full-page no-choice workflow still omit their own forms. Workflow modals deliberately retain
the inherited `crud_views/view_custom_form.content.html`, including the generic no-choice form, and reject
unavailable transitions. Do not replace their `cv_content_template` with this full-page workflow body.
Create/update and parent formsets remain unsupported modal types; E251 still rejects opt-in.

### Standalone library form wrappers

Standalone crispy rendering of a library `CrispyModelForm` now produces fields and its token without its former
helper-owned outer form. Add your own wrapper. Keep the crispy token and **do not add another CSRF tag**:

```django
{% load crispy_forms_tags %}
<form class="cv-form" method="post" action="{{ request.get_full_path }}" enctype="multipart/form-data" novalidate>
    {% crispy form form.helper %}
</form>
```

This standalone POST recipe needs the normal request/CSRF context. It differs from the page-owned renderer above,
where the page emits a token and the inner render suppresses it. Standalone custom helpers and GET filters retain
their own wrapper/token policy. See the [complete ownership reference](reference/theme.md#page-owned-form-helpers).

### Theme defaults and additive utilities

Use [the registration recipe](reference/theme.md#register-theme-defaults) to register label defaults. Per-location
precedence is package → theme → project; explicit view/button modes remain above it, and whole-owner-map selection
is unchanged. Later theme calls win per key; invalid registration raises atomically. Invalid project values use
the theme/package fallback in non-strict mode. No accepted singular/plural API is renamed.

`form:actions` and `form:filter-actions` have empty defaults and add classes to the selected pack's wrapper.
Custom action providers opt in through [the public super-based recipe](reference/theme.md#custom-action-group-opt-in).
`alert:dismissible` and `alert:close` preserve Bootstrap defaults; replace/omit their values while retaining
`role="alert"`, the conditional close control, translated accessible name and `data-cv-alert-dismiss`.

The current crispy 2.7 / crispy-bootstrap5 2026.9 and crispy 2.0 / crispy-bootstrap5 2023.10 floor were tested
separately. Only the installed floor pack's exact audited source uses the local compatibility bridge; custom
origins/sources keep their own rendering and must consume the class value. There is no generic pack rewrite.
General theme adoption is covered by executable recipes and isolated browser/replay evidence; that evidence
does not claim a fully green downstream suite or live companion delivery. No downstream-specific configuration
is required by these public contracts.

## Form buttons

The `Submit`, `Button` and `Reset` of `crud_views.lib.crispy` render through the form-button leaf
`crud_views/tags/button/form.html` when they sit in a crispy layout ([Forms](reference/buttons.md#forms)). Every
package form does that: create, update, custom form, delete, workflow and the list filter. Nothing raises for the
changes below unless noted.

### Markup and submitted data

- Each button is a `<button>` instead of an `<input>`, with its text in a `<span>`:

    ```html
    <!-- before -->
    <input type="submit" name="submit" value="Create" class="btn btn-primary" id="submit-id-submit"/>
    <!-- after -->
    <button type="submit" name="submit" value="Create" id="submit-id-submit" class="btn btn-primary"><span>Create</span></button>
    ```

    The names, values, ids, classes and the cancel button's `data-cv-cancel-url` stay as they were, and so do the
    filter's `filter-button` and `filter-button-reset` ids. Selectors and tests that match `input[type="submit"]`,
    `input[name="reset"]`, `input#filter-button` or the attribute order must match `button` instead.
    Extra attributes passed to a button (`Submit("submit", "Go", data_b="1", data_a="2")`) render after `type`,
    `name`, `value`, `id` and `class` (and the cancel URL and icon-only title, when present) in sorted order, as
    Django's `flatatt` emits them, with boolean attributes last; crispy kept the keyword order. The example renders
    `data-a` before `data-b`.
- A click posts the clicked button's `name=value`, as the input did, and in the modal `modal.js` sends the same
  submitter. The delete view still needs only its confirmation field: a click posts `confirm` and `delete=Delete`,
  and a test that posts `{"confirm": True}` alone keeps working.
- A name of several words is still submitted slugified, as crispy did (`"Search the Site"` becomes
  `search-the-site`); a one-word name is submitted as written. The generated ids keep crispy's `<type>-id-<name>`.
- The filter's Apply and Reset now render in their own `FormActions` group (`<div class="mb-3">`) after the fields.
  The template pack's inputs wrapper follows it with only the hidden `sort`, order and direction inputs, with
  unchanged names and values and its own `mb-3` margin. No global crispy template override is needed or shipped.

### Values are literal text

Crispy rendered the value of a layout button as a Django template. The leaf does not: values, labels, names, ids and
attribute values are escaped once and shown as written. `Submit("submit", "{{ request.user }}")` used to show the
user's name and now shows `{{ request.user }}`. Compute such a label in Python instead, for example in
`get_submit_button_kwargs()`, where the form's view and its request are at hand (`self.cv_view.request`).

Each reserved attribute is set once ([Literal text](reference/buttons.md#literal-text)): an extra `type`, `name` or
`value` keyword is dropped, `css_id` wins over an extra `id`, and an extra `class` is appended after the table
classes and `css_class`. In `"icon"` mode the generated `title` and `data-cv-tooltip="form"` win over yours.
A `tag` keyword is no longer rendered as an attribute: it accepts only `None`, `"button"` and `"a"`, which selects a
[cancel link](reference/buttons.md#cancel-links), and any other value raises `ValueError` when the button is built.
If you passed `tag` as a plain HTML attribute, for example from `get_cancel_button_kwargs()`, rename it to a
`data_` keyword (`data_tag="..."` renders `data-tag`).

### Custom button templates

A `template=` argument and a `template` attribute on your subclass keep working, `%s` pack names included, in this
order: `template=`, the subclass attribute, the bundled leaf. The template now receives the form leaf contract
instead of crispy's `input` object, and nothing of the surrounding page:

| Before | After |
|---|---|
| `{{ input.value }}` | `{{ cv_value }}` (submitted), `{{ cv_label }}` (shown) |
| `{{ input.name }}` | `{{ cv_name }}` |
| `{{ input.id }}` | `{{ cv_id }}` |
| `{{ input.input_type }}` | `{{ cv_type }}` |
| `{{ input.field_classes }}` | `{% cv_button_class "form" cv_key cv_label_mode %}` and `{{ cv_css_class }}` |
| `{{ input.flat_attrs }}` | `{{ cv_flat_attrs }}` |

A template that still reads `input.*` renders empty attributes and raises nothing. The full recipe is
[Custom form-button templates](reference/theme.md#custom-form-button-templates). A theme that restyled the package
buttons by overriding crispy's `layout/baseinput.html` no longer reaches them: register `form:*` classes or override
`crud_views/tags/button/form.html`.

### Cancel links

Optional: the cancel button stays a `<button>` with `data-cv-cancel-url` unless you opt in, so a project on the
defaults needs no action. To render it as a native `<a href>` link, set the class-table key `form:cancel-tag` to
`"a"` in a theme registration or `CRUD_VIEWS_BUTTON_CLASSES`, or pass `tag="a"` to one cancel
([Cancel links](reference/buttons.md#cancel-links)). A disabled cancel and one without a destination stay buttons.

A custom button template keeps rendering what it renders: a template that knows nothing of `cv_tag` keeps its
`<button>` and its `data-cv-cancel-url` navigation even when links are selected. To render the link, branch on the
new `cv_tag` field: emit `<a href="{{ cv_cancel_url }}">` without `type`, `name`, `value` and `data-cv-cancel-url`
when it is `"a"`, and the button otherwise. See
[Cancel links in custom form-button templates](reference/theme.md#cancel-links-in-custom-form-button-templates).
JavaScript or tests that select the cancel as `button[name="reset"]` must also accept `a#button-id-reset` once links
are on.

### Slots

A button in a layout needs `slot="form:<kind>"` with one of the five form kinds `submit`, `cancel`, `delete`,
`filter-submit` and `filter-reset`; any other slot (`"formset:control"`, `"form:primary"`) raises `ValueError` when
the button renders. Pick the kind that matches what the button does and restyle it with `css_class`, or for every
button of that kind with a `form:<kind>` or `form:<kind>:<mode>` key in `CRUD_VIEWS_BUTTON_CLASSES`. There are no
other kinds or variants. Buttons added with `helper.add_input()` are not checked.

### Filter helpers

A `ListViewFilterFormHelper` subclass that declares only its fields keeps working: Apply and Reset are appended once
after them ([Custom filter helpers](reference/list_view.md#custom-filter-helpers)).

- **If you cleared `helper.inputs = []` (or `self.inputs = []`) to hide Apply and Reset:** that no longer hides them,
  it only drops the hidden sort, order and direction inputs. Nothing warns. Override `get_form_actions()` to return
  `None` and leave the inputs alone, see
  [Removing the filter buttons](reference/list_view.md#removing-the-filter-buttons).
- **If you added your own buttons with `add_input(Submit(...))`:** they keep rendering as crispy inputs with their old
  markup, in the inputs wrapper after the visible actions, without label mode or icon and without a warning. To give
  them the new leaf, return them from `get_form_actions()` in a `FormActions`; keep hidden inputs as inputs.

### Label modes and icons

Form buttons show their text by default: the `"form"` floor of `CRUD_VIEWS_LABEL_MODE_DEFAULTS` is `"label"`, so
nothing gains an icon until a project asks for one with the floor or a form map
([Form label-mode resolution](reference/action_menus.md#form-label-mode-resolution)). In `"icon"` mode a button
without a usable icon raises `ValueError` under `CRUD_VIEWS_STRICT` and otherwise logs a warning and keeps its label;
see [Form buttons](reference/icons.md#form-buttons) for the icons and their order.

## Modal adapter completed-hide lifecycle

Hand-written `cv.adapters.modal` objects must now provide `onHidden(modalEl, callback)` alongside
`show`, `hide` and `setSize`. There is no compatibility grace period. The method subscribes to completed
hiding and returns an idempotent unsubscribe function; it must not invoke the callback during subscription.
Notify after the modal is hidden and its focus trap/inertness is released, for Close, Escape, backdrop and
API dismissal alike. A prevented hide must not notify. Core consumes the callback once per open session
and unsubscribes on completed hide, failed open or replacement by a new session.

`cv.bootstrapAdapters(ns)` supplies this automatically, including Bootstrap and Tabler consumers.
Custom asynchronous adapters must await their completed-hide event; calling the callback immediately after
starting a hide animation is too early. Synchronous adapters may notify after completing hide and trap release.
Missing hooks and hooks that do not return a function log a descriptive error and navigate to the full page
before injecting/showing a modal. See the complete [native-dialog recipe](reference/javascript.md#a-non-bootstrap-modal).

The modal recovers focus lost during a 422 replacement and restores the opener after completed dismissal.
If the opener is removed, disabled or hidden, a usable main landmark is preferred, then an external focusable
control; the body is the last resort. Initial-show focus remains the adapter's responsibility.

## A downstream theme

Templates to delete or move, the hooks that replace copied templates, and contract changes in templates you still override.

Most of 1.0's theme work replaces copied templates with registered values and small leaves: the
[button class table](reference/buttons.md#the-class-table), the [icon registry](reference/icons.md#registering-icons-from-a-theme),
the [form frame](reference/theme.md#framing-the-form-pages), the [alert frame](reference/theme.md#alerts) and the
[card blocks](reference/card-list-view.md#custom-card-template). Upgrading a theme is mostly deleting copies.
`crud_views_tabler` ships its own update for 1.0.

### Templates to delete

Go through your theme's `templates/crud_views/` directory. Delete each of these copies:

- **`tags/messages.html`** ([#250](https://github.com/jacob-consulting/django-crud-views/issues/250)). It is a loop over `tags/alert.html` now, and the dicts it receives have `level`
  and `text` instead of `css_class` and `message`. A copy that reads the old keys renders `class="alert alert-"` with
  an empty body. Override `tags/alert.html` (box, icon, heading, close button), `snippets/alert/text.html` or
  `snippets/alert/list.html`, and register the colours as `alert:error`, `alert:warning`, `alert:success`,
  `alert:info` and `alert:debug` ([Alerts](reference/theme.md#alerts)). A `tags/alert.html` override uses the new close
  hook ([Contract changes](#contract-changes-in-templates-you-still-override)). Python code that imports
  `ALERT_CLASSES` or `ICON_NAMES` from `crud_views.lib.messages` uses `LEVELS` and the `message-<level>` icon names
  instead.
- **`tags/button_submit.html`, `tags/button_cancel.html`, `tags/button_delete.html`.** Nothing renders them any more;
  the form buttons come from crispy's `Submit`, `Button` and `Reset` and take their classes from the `form:*` keys
  ([Forms](reference/buttons.md#forms)).
- **`tags/icon.html` [0.30]** and **`crud_views/detail/`** ([#217](https://github.com/jacob-consulting/django-crud-views/issues/217)). Nothing renders them.
- **`view_create.content.html`, `view_update.content.html`, `view_custom_form.content.html`,
  `view_delete.content.html`**, if you copied them to wrap the form in a card or similar ([#239](https://github.com/jacob-consulting/django-crud-views/issues/239)). They extend
  `snippets/form_frame.html` now: override its `cv_form_frame` block instead
  ([Framing the form pages](reference/theme.md#framing-the-form-pages)). A 0.29 copy also misses two fixes: its
  `<form>` has no `enctype="multipart/form-data"`, so file fields upload nothing on create and custom-form pages
  ([#236](https://github.com/jacob-consulting/django-crud-views/issues/236)), and the create copy renders `{{ form.media }}` twice ([#191](https://github.com/jacob-consulting/django-crud-views/issues/191)). The delete page's protection alert moved to
  `snippets/delete/protection_errors.html`.
- **Copies made only to change a heading level** ([#251](https://github.com/jacob-consulting/django-crud-views/issues/251)): `tags/card.html`, `modal/content.html`,
  `crud_views_workflow/view_workflow.action.html` and `view_workflow.history.html`, and the object-detail
  `crud_views_object_detail/layouts/*/group.html`. Set `CRUD_VIEWS_HEADER_LEVEL` to the level of your
  `{% cv_header %}` instead. These headings then render one level below it and keep their look
  ([Heading levels](reference/templates.md#heading-levels)).
- **Copies of `tags/button/action.html`, `tags/button/menu_item.html`, `tags/actions_menu_toggle.html` or
  `tags/context_action_filter.html` made only to put the icon class on the button itself** (an icon library that
  paints `::before` on the button, [#258](https://github.com/jacob-consulting/django-crud-views/issues/258)). Register the library with `placement: "host"` instead; the stock leaves
  then add the icon's class to the button, and the `*:icon-host` button classes add a base class where a kind of
  button needs one ([Host placement](reference/icons.md#host-placement)).
- **`snippets/pagination.html`**, if you overrode it only for the arrows ([#241](https://github.com/jacob-consulting/django-crud-views/issues/241)). Register the `page-previous` and
  `page-next` icons instead. If you keep it for other markup, take over the accessible markup described under
  [CSS and tests](#css-and-tests-that-select-on-markup).

### Templates to move

The 0.29 templates that rendered one button are **logic templates** now: one line that calls a tag. Old copies still
render, but they bypass the leaf contract, so new options (label modes, variants, disabled actions) don't reach
them. Move the markup into the leaves and delete the copies
([Logic templates and leaves](reference/buttons.md#logic-templates-and-leaves)).

The leaves receive the flat [leaf contract](reference/buttons.md#the-leaf-contract), not the keys your 0.29 copy
reads. Markup moved over unchanged renders `href=""` and no icon, and raises nothing. Rename as you move:

| 0.29 key | Leaf key |
|---|---|
| `cv_url` | `cv_href` (present only when `cv_tag` is `"a"`) |
| `cv_icon_action` | `cv_icon`, rendered with `{% cv_icon cv_icon %}` |
| `cv_action_label`, `cv_label` | `cv_label` |
| `cv_action_short_label` | `cv_short_label` |
| `cv_is_active` | `cv_active` |
| `cv_form_{{ cv_oid }}`, `cv_list_action_method` | `cv_submit_target` (present only for a POST action) |
| `cv_access`, `cv_action_enabled` | gone: an action the user may not see never reaches the leaf; `cv_disabled` and `cv_disabled_reason` mark a disabled one |
| `cv_no_label` | `cv_label_mode` |

Which template takes the markup:

| 0.29 copy | Move the markup to |
|---|---|
| `tags/context_action.html`, `tags/list_action.html`, `tags/card_action.html` | `tags/button/action.html`, one leaf for all three locations (`cv_location`) |
| `tags/actions_menu_item.html` | `tags/button/menu_item.html` |
| `tags/actions_menu_item_label.html` | `tags/button/menu_item_label.html`; the stock menu no longer includes the old one |
| `tags/context_actions.html`, `columns/actions.html` | `tags/button/container.html` (receives `cv_buttons`, `cv_group`, `cv_location`; the element is the `<location>:container-tag` key) |

- **`tags/card_action.html` copies that branch on `cv_no_label`** break silently. The card action context no longer
  carries `cv_no_label`; it carries `cv_label_mode`. So a copy renders the label on every button, including
  supported icon-only actions (`CardAction(label_mode="icon")`). Removed Python `no_label` inputs fail validation
  before rendering; see [Removed card label keyword](#removed-card-label-keyword).
  The leaf branches on `cv_label_mode` (`"label"`, `"icon"`, `"both"`)
  ([The leaf contract](reference/buttons.md#the-leaf-contract)).

### Hooks instead of copies

Register these from your theme's `AppConfig.ready()`; a project's own settings still win over them.

- **Button classes:** `register_button_classes({...})` with `location:slot` keys, optionally
  `location:variant:mode` ([The class table](reference/buttons.md#the-class-table)). 1.0 adds the utility slots
  `*:active`, `card:flex` and `*:hidden-label` ([#227](https://github.com/jacob-consulting/django-crud-views/issues/227)), the card keys `card:root`, `card:body`, `card:title` ([#243](https://github.com/jacob-consulting/django-crud-views/issues/243)),
  the alert keys `alert:*` ([#250](https://github.com/jacob-consulting/django-crud-views/issues/250)), the `*:icon-host` keys for host-placed icons ([#258](https://github.com/jacob-consulting/django-crud-views/issues/258)), and the `form:*` keys for the
  crispy buttons. A theme on a framework that spells
  `active` or `visually-hidden` differently registers its own words and overrides no leaf
  ([A theme recipe](reference/buttons.md#a-theme-recipe)).
- **Icons [0.30]:** `register_icon_library(prefix, renderer=..., **config)` and `register_icons({...})`
  ([Registering icons from a theme](reference/icons.md#registering-icons-from-a-theme)). 1.0 adds the names
  `page-previous`, `page-next` and `message-success`, `message-info`, `message-warning`, `message-error`,
  `message-debug` ([Default table](reference/icons.md#default-table)), and the library keys `placement` and
  `standalone` for an icon library that puts the icon class on the button itself ([#258](https://github.com/jacob-consulting/django-crud-views/issues/258),
  [Host placement](reference/icons.md#host-placement)).
- **The form frame:** `snippets/form_frame.html`, block `cv_form_frame` ([#239](https://github.com/jacob-consulting/django-crud-views/issues/239)).
- **The card:** extend `tags/card.html` and fill `card_title`, `card_content` and `card_actions` ([#243](https://github.com/jacob-consulting/django-crud-views/issues/243)). A copy of
  `view_card.content.html` misses the translated empty state, "No items found." ([#246](https://github.com/jacob-consulting/django-crud-views/issues/246)).
- **The alert frame:** `tags/alert.html` and its two bodies ([#250](https://github.com/jacob-consulting/django-crud-views/issues/250)). Its close control carries
  `data-cv-alert-dismiss` ([Contract changes](#contract-changes-in-templates-you-still-override)); a styled copy
  starts from the [Custom alert frame](reference/theme.md#custom-alert-frame) recipe.
- **Heading levels:** `CRUD_VIEWS_HEADER_LEVEL`, plus `{% cv_heading %}` for the headings in your theme's own
  templates, so they follow the same setting ([#251](https://github.com/jacob-consulting/django-crud-views/issues/251), [Heading levels](reference/templates.md#heading-levels)).
- **JavaScript:** `cv.adapters.modal`, `cv.adapters.tooltip`, `cv.adapters.collapse`, `cv.adapters.alert` and `cv.adapters.tab` replace
  Bootstrap's API for a theme on another framework ([`cv.adapters`](reference/javascript.md#cvadapters)).
  `alert.close(el)` is new: it closes a dismissible alert
  ([Dismissible alerts](reference/javascript.md#dismissible-alerts)). How the theme assigns its adapters matters:
    - A partial map assigned **before** `adapters.js` loads needs nothing: every entry it leaves out, `alert` and `tab`
      included, gets its default while `adapters.js` loads.
    - A theme that replaces the **whole map after** core loads (`cv.adapters = {...}`) discards the defaults, and
      core does not fill them in again. Its map must provide `alert` with `close(el)`, or every alert close button
      throws a `TypeError` and the alert stays. Replace single entries (`cv.adapters.modal = {...}`) or merge into
      the existing map (`Object.assign(cv.adapters, {...})`) instead; a map for a Bootstrap-compatible namespace
      takes the entries from the factory, including `alert: cv.bootstrapAdapters(ns).alert` and
      `tab: cv.bootstrapAdapters(ns).tab`. A complete custom tab entry needs both callable `init(el)` and
      `dispose(el)` methods. Unlike alert, an absent tab entry is a no-op; a malformed present entry throws.
      Wire the selected theme before initialization; see the [executable adapter recipes](reference/javascript.md#cvadapters).

### Contract changes in templates you still override

- **Icon values [0.30].** `cv_icon_action`, `cv_icon_header` and `cv_menu_icon` hold icon values (`"detail"`,
  `"fas:truck"`), not CSS classes. Render them with `{% cv_icon cv_icon_action %}`; `<i class="{{ cv_icon_action }}">`
  renders an invisible icon for every stock action. The object-detail filters `icon_class` and `named_icon_class`
  are gone: an old copy of an object-detail layout or type template fails with `TemplateSyntaxError`. Use
  `{% cv_icon group.icon css="me-2" %}` and `{% cv_icon "boolean-true" %}`.
- **`fa-fw` [0.30]** in menu icons becomes `cv-icon-fw` from `crud_views/css/icons.css`.
- **Host-placed icons** ([#258](https://github.com/jacob-consulting/django-crud-views/issues/258)). A leaf you still override renders today's markup for every library without
  `placement: "host"`. To support a host library too, take over what the stock leaves do: append
  `{{ cv_icon_class }}` to the button's `class` when it is set, and render `{% cv_icon cv_icon %}` only when
  `cv_icon_inline` is true ([The leaf contract](reference/buttons.md#the-leaf-contract)). The menu toggle reads
  `cv_menu_icon_class` / `cv_menu_icon_inline`. A filter-toggle copy renders, for a host library and in the
  icon-bearing modes, the current state's class on the button plus `data-cv-filter-icon-open` /
  `data-cv-filter-icon-close` instead of the two spans
  ([The filter toggle contract](reference/javascript.md#the-filter-toggle-contract)).
- **Action menus:** `cv_menu_wrapper_class` and `cv_toggle_class` are no longer in the context of
  `tags/actions_menu.html` and `tags/actions_menu_toggle.html`; use `{% cv_button_class cv_location "menu-wrapper" %}`
  and `"menu-toggle"`. These two templates are still the ones to override for a framework with a different dropdown
  ([Templates that follow Bootstrap's DOM](reference/theme.md#templates-that-follow-bootstraps-dom)).
- **The filter toggle** (`tags/context_action_filter.html`). Its context carries the resolved `cv_label_mode`
  ([#262](https://github.com/jacob-consulting/django-crud-views/issues/262)), which decides whether the toggle has icons; a copy that ignores it renders the icon form in every mode.
  The icon instructions below apply to the icon-bearing modes, `"icon"` and `"both"`. A 0.29 copy renders one
  `<i class="{{ cv_icon_action }}">`, and 0.29's `list.filter.js` swapped its Font Awesome classes. In 1.0
  `cv_icon_action` is the icon name `"filter"`, so that `<i>` is invisible, and the script toggles two marked spans
  instead: render `<span data-cv-filter-icon="open">{% cv_icon "filter" %}</span>` and
  `<span data-cv-filter-icon="close">{% cv_icon "filter-close" %}</span>`, and hide the inactive one with the
  `hidden` attribute ([#232](https://github.com/jacob-consulting/django-crud-views/issues/232)). A 0.30 copy already has the two spans but hides them with `class="d-none"`: switch to
  `hidden`. In `"label"` mode the stock toggle renders its constant visible label without icon spans, host icon
  classes or `data-cv-filter-icon-*` attributes. In every mode render `aria-expanded` and
  `aria-controls="filter-collapse"`; the `#filter-collapse` id is a contract
  ([The filter toggle contract](reference/javascript.md#the-filter-toggle-contract)). For adopting the resolved modes,
  constant labels and optional icon hooks, see [The filter toggle](reference/context_buttons.md#the-filter-toggle).
- **The alert frame** (`tags/alert.html`). The close control carries `data-cv-alert-dismiss` instead of Bootstrap's
  `data-bs-dismiss="alert"`; `viewset.js` hands its nearest `role="alert"` frame to `cv.adapters.alert.close`.
  Replace the attribute completely, so the control carries only the new hook:

    ```django
    {# before #}
    <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="{% translate 'Close' %}"></button>
    {# after #}
    <button type="button" class="btn-close" data-cv-alert-dismiss aria-label="{% translate 'Close' %}"></button>
    ```

    Keep `role="alert"` on the frame. Closing needs the core scripts `adapters.js` and then `viewset.js`, which
    `{% cv_js %}` renders in that order ([What the scripts need](reference/javascript.md#what-the-scripts-need)). The
    default adapter uses Bootstrap's `Alert` when its JavaScript is loaded and otherwise removes the alert
    ([Dismissible alerts](reference/javascript.md#dismissible-alerts), [Flash messages](reference/messages.md)).
    Migrate even if you keep Bootstrap. A copy that keeps only `data-bs-dismiss="alert"` still closes through
    Bootstrap's own data API, as long as it keeps Bootstrap's frame markup (the `alert` class) and Bootstrap's
    JavaScript is loaded; it never reaches `cv.adapters.alert`, so it gains neither a theme's adapter nor the removal
    without Bootstrap's `Alert` until you switch it. Do not keep both attributes: such a control is dismissed by
    Bootstrap and by core. The frame's `alert-dismissible fade show` and `btn-close` classes are still literal
    Bootstrap CSS; to style them your way, start from the tested
    [Custom alert frame](reference/theme.md#custom-alert-frame) recipe.

- **The modal:** the close button in `modal/content.html` uses `data-cv-modal-dismiss`. A copy with `data-bs-dismiss`
  keeps working under the Bootstrap adapter only. `{% cv_config %}` renders the modal shell from `modal/shell.html`,
  which you can override on its own ([Theming the modal](reference/modals.md#theming-the-modal)).
- **Formset controls** (`formsets/control.html`): add `data-cv-class` and `data-cv-class-danger` to the delete
  toggle (`formset.js` reads the classes from them), or it is no longer recoloured. Add `data-cv-tooltip="formset"`
  and the translated `title`s.
- **Object detail property-detail button:** `title` and `data-cv-tooltip="object-detail"` instead of `data-bs-title`,
  classes from the `object-detail:property-detail` key.
- **Table sort icons [0.30]** in `table/bootstrap5.html`: `{% cv_icon "table-sort-asc" %}` and
  `{% cv_icon "table-sort-desc" %}` instead of Font Awesome 4 classes.
- **Button container** (`tags/button/container.html`, [#266](https://github.com/jacob-consulting/django-crud-views/issues/266)): `cv_container_tag` is gone; the three logic templates
  no longer pass it. A copy of the container leaf that reads it renders `<>`: read `cv_layout.tag` and
  `cv_layout.label` from `{% cv_container_layout %}`, and render nothing when `cv_layout.empty`. A copy of
  `context_actions.html`, `columns/actions.html` or `card.html` that passed another tag sets
  `<location>:container-tag` instead ([Container element and label](reference/buttons.md#container-element-and-label)).
- **Active state:** `snippets/card_order.html` and the leaves take `active` from the `*:active` keys ([#227](https://github.com/jacob-consulting/django-crud-views/issues/227)). A copy
  with a hard-coded `active` keeps working.

### Table pagination overrides

`crud_views/table/bootstrap5.html` keeps the django-tables2 block names `pagination`, `pagination.previous`,
`pagination.range` and `pagination.next`. What changed is when `pagination.previous` and `pagination.next` run. Before
1.0 each block sat inside an availability test, so it rendered only when the page existed. In 1.0 it runs on every
paginated page, available direction or not, and holds the test itself, so a theme can restyle the disabled end in
the same block. A copied override that calls `table.page.previous_page_number` or `table.page.next_page_number`
without a test now raises `django.core.paginator.EmptyPage` on the first or the last page. Test
`table.page.has_previous` before calling `previous_page_number`, and `table.page.has_next` before calling
`next_page_number`.

If you overrode the blocks only to swap the `&laquo;` / `&raquo;` arrows, delete the override instead. Map the
`page-previous` and `page-next` icons in `CRUD_VIEWS_ICONS` and style the hidden labels with the
`pagination:hidden-label` key. This works for table and card pagination alike ([Pagination](reference/list_view.md#pagination)).
A structural copy that you keep has to adopt the shared key and the accessible structure:

- The `<nav>` label is the translated msgid `pagination`, which the stock `pagination` block already renders.
- An available direction is an `li` with the classes `previous page-item` or `next page-item` and a link. A missing
  direction is an `li` with `previous page-item disabled` or `next page-item disabled` and
  `<a class="page-link" aria-disabled="true">` without `href` or `tabindex`.
- Both states render `{% cv_icon "page-previous" %}` before the translated hidden `previous` label, and the hidden
  `next` label before `{% cv_icon "page-next" %}`. The label's class comes from
  `{% cv_button_class "pagination" "hidden-label" %}`; `cv_icon` supplies the decorative `aria-hidden` icon.
- The current page in `pagination.range` is a `<span class="page-link">` in an `li` with `aria-current="page"`. Leave
  the range block alone unless you need a different range; an override of `pagination.range` works as before.

Save the override as a child template under its own name, for example
`myproject/templates/myproject/table.html`. It extends `crud_views/table/bootstrap5.html`. A copy saved at
`crud_views/table/bootstrap5.html` in your project's `DIRS` also works, because Django resolves `{% extends %}` to the
package's template, but it then replaces the stock template for every table that uses it. Select your own template at
startup in your settings:

```python
DJANGO_TABLES2_TEMPLATE = "myproject/table.html"
```

django-tables2 reads that setting when a table class is created, so changing it later does not retarget an existing
class. A `Meta.template_name` on a table class, or a `template_name` passed to the table, takes precedence; if you
set one, it must name the same child. This copy overrides both direction blocks, adds `rel` to the available links,
and keeps every hook of the stock markup:

```django
{% extends "crud_views/table/bootstrap5.html" %}
{% load crud_views i18n %}

{% block pagination.previous %}
{% if table.page.has_previous %}
    <li class="previous page-item">
        <a href="{% cv_querystring table.prefixed_page_field=table.page.previous_page_number %}" class="page-link" rel="prev">{% cv_icon "page-previous" %}<span class="{% cv_button_class 'pagination' 'hidden-label' %}">{% translate 'previous' %}</span></a>
    </li>
{% else %}
    <li class="previous page-item disabled">
        <a class="page-link" aria-disabled="true">{% cv_icon "page-previous" %}<span class="{% cv_button_class 'pagination' 'hidden-label' %}">{% translate 'previous' %}</span></a>
    </li>
{% endif %}
{% endblock pagination.previous %}

{% block pagination.next %}
{% if table.page.has_next %}
    <li class="next page-item">
        <a href="{% cv_querystring table.prefixed_page_field=table.page.next_page_number %}" class="page-link" rel="next"><span class="{% cv_button_class 'pagination' 'hidden-label' %}">{% translate 'next' %}</span>{% cv_icon "page-next" %}</a>
    </li>
{% else %}
    <li class="next page-item disabled">
        <a class="page-link" aria-disabled="true"><span class="{% cv_button_class 'pagination' 'hidden-label' %}">{% translate 'next' %}</span>{% cv_icon "page-next" %}</a>
    </li>
{% endif %}
{% endblock pagination.next %}
```

The card pagination (`crud_views/snippets/pagination.html`) has no blocks, and its default markup is unchanged by
this; its earlier migration is under [CSS and tests that select on markup](#css-and-tests-that-select-on-markup).

## Experimental navigation adoption

Issue [#423](https://github.com/jacob-consulting/django-crud-views/issues/423) ships **opt-in experimental navigation in 1.0.0**. Projects that have not adopted it need no navigation migration;
the stable `NavBar`, `check_link_access` and destination request gates keep their contracts. The example project
deliberately adopts named `main` from its feature catalogue and a separate QuestionnaireAnswer → PageAnswer →
QuestionAnswer tree. Its navbar shell, language/authentication controls and existing formsets demo remain.

To adopt the [experimental API](experimental/navigation.md), first add `"crud_views_experimental"` alongside
`"crud_views"` in `INSTALLED_APPS`. It is bundled in the same `django-crud-views` wheel, with no extra dependencies
and no separate experimental extra. Import declarations from `crud_views_experimental.navigation`.

1. Define static nodes or a synchronous finite provider. Own tenant/role selection, ordering and aggregates;
   supply exact registered GET targets, objects and nearest-first ancestors. A visible link does not guarantee
   queryset membership or request success.
2. Register a name or attach a direct declaration using `CrudViewNavigationMixin.cv_navigations`. Use string
   ViewSet names and import-safe callables in settings; defer model imports and operations until Django setup
   (and CRUD resolution until URL registration). `CRUD_VIEWS_NAVS` replaces whole names at call time.
3. Explicitly resolve each wanted navigation once; reuse its result for rendering and `to_data()`/`json_script`.
   Attachments alone do no provider work and repeated resolution is fresh.
4. Choose the top/tree template and content override; review the finite experimental
   [class/context contract](reference/theme.md#experimental-navigation-overrides). Include the experimental
   [CSS/JavaScript assets](reference/javascript.md#experimental-navigation) only where wanted. The stock tree
   needs both the existing collapse adapter and a Bootstrap-compatible Collapse in the configured namespace;
   other libraries use the tree-template/script override route, with readable fallback.
5. Configure `CRUD_VIEWS_NAVIGATION_DIAGNOSTICS` and application logging if needed. Measure provider, permission,
   hook and rendering costs separately; no constant total-query guarantee is made.

The experimental compatibility exception covers **Python declarations/results/mixin, settings, template tags,
templates, contexts, class slots, static CSS/JavaScript assets, JavaScript API/DOM markers and system-check IDs**.
The Python namespace alone does not classify settings or theme surfaces. Review the explicit
[stability inventory](development/stability.md) and [experimental surface table](experimental/navigation.md#experimental-compatibility)
when maintaining overrides. Experimental breaking API changes may occur in minor releases, with changelog and
migration guidance. Patch releases preserve compatibility. Promotion to stable requires a separate explicit
maintainer decision; shipping in 1.0.0 or adding a recognized class key is not automatic graduation.

### Stock experimental tree style overrides

Issue [#430](https://github.com/jacob-consulting/django-crud-views/issues/430) lets ordinary theme classes control the stock tree's visual defaults even when the theme
stylesheet loads before `navigation.css`. The whole visual selectors use `:where(...)`; the ordinary
unlinked group's weight and underline now come from its class slot rather than a `li > span` CSS rule.

Three existing defaults change:

| Class key | Previous value | Complete default value |
| --- | --- | --- |
| `experimental-navigation-tree:group` | `fw-medium` | `fw-medium text-decoration-underline` |
| `experimental-navigation-tree:list` | `list-unstyled` | `list-unstyled mb-0` |
| `experimental-navigation-tree:toggle` | `btn btn-outline-secondary` | `btn btn-outline-secondary p-2` |

The stock Bootstrap appearance is preserved: `p-2` retains 8px toggle padding at a 16px root size,
and `mb-0` retains zero root-list bottom margin without removing nested indentation. The toggle keeps
its 2.5rem minimum dimensions (40px wide and 42px high when rendered at that root size). Existing overrides
that intend to keep stock spacing should adopt the new list and toggle values.

Theme registration and project `CRUD_VIEWS_BUTTON_CLASSES` replace the **whole slot value**. For compact/plain
rows, replace both the link and ordinary group values with the theme's row class. Omit
`text-decoration-underline` when the theme owns group decoration, and omit `p-2` from the toggle value when
the theme owns button padding: appending a class leaves those Bootstrap utilities in force. If overriding
list margins, choose the complete list value too; an all-side reset would also remove nested indentation.
The separate `experimental-navigation-tree:link-section` slot still styles current ancestors independently
and retains their accessible “Current section” text.

Use the [ordinary-class compact-tree recipe](reference/theme.md#finite-class-slots) to coordinate row,
toggle and gutter sizes without `!important`. Remove earlier DOM-specific workaround selectors where
these classes now suffice. Grid placement, wrapping, visible focus and keyboard disclosure remain intact.
Run the normal `collectstatic` deployment step and refresh collected static assets and their CDN/browser
caches so the updated CSS is served. The experimental minor-release, patch-compatibility and separate
stable-promotion policy above continues to apply.

### Experimental navigation app move

Issue [#425](https://github.com/jacob-consulting/django-crud-views/issues/425) directly moves the pre-1.0 experimental surface. Existing experimental consumers must update every
import, named template override and static include; no aliases or compatibility shims retain the former paths.
Core-only projects may continue to omit the app. Installing the distribution places its files on disk;
`INSTALLED_APPS` activation enables the navigation checks, class defaults, tag discovery and German catalogue.

| Surface | Before | After |
| --- | --- | --- |
| Django apps | `"crud_views"` | `"crud_views", "crud_views_experimental"` |
| Python imports | `crud_views.experimental.navigation` | `crud_views_experimental.navigation` |
| Templates and override directory | `crud_views/experimental/navigation/` | `crud_views_experimental/navigation/` |
| Static asset directory | `crud_views/experimental/navigation/` | `crud_views_experimental/navigation/` |
| Guide | `reference/experimental_navigation.md` | [Experimental navigation](experimental/navigation.md) |

Move overrides for `navbar.html`, `tree.html`, `children.html` and `node_content.html` to the new template
directory. Update any explicit `Navigation.template`, `node_content_template`, `{% include %}` and template-loader
paths. Update `{% static %}` includes for `navigation.css` and `tree.js` to the new static directory. The tag load name
`crud_views_experimental_navigation`, settings, class-slot keys and JavaScript API remain unchanged.
The logger identifier **`crud_views.experimental.navigation` remains unchanged**; keep that string in `LOGGING`.
It is a logger name, not a supported Python import namespace.

After deploying these changes, restart Django processes so the app registry and theme defaults are rebuilt,
run your normal `collectstatic` deployment step, and refresh collected static assets and their CDN/browser caches.
Review [theme overrides](reference/theme.md#experimental-navigation-overrides) and
[JavaScript integration](reference/javascript.md#experimental-navigation) for the complete current contracts.
These are migration instructions; no downstream deployed configuration has been inspected.
