# FAQ

## How to template context buttons

Every [context button](reference/context_buttons.md) is rendered through a Django template.
By default that template is the theme's `crud_views/tags/context_action.html`, configurable
project-wide via the `CRUD_VIEWS_CONTEXT_BUTTON_TEMPLATE` setting.

A `ContextButton` can override the template *for that button only* with two fields:

| Field           | Type          | Description                                              |
|-----------------|---------------|----------------------------------------------------------|
| `template`      | `str \| None` | Path to a Django template for the whole button           |
| `template_code` | `str \| None` | Inline Django template string for the whole button       |

`template_code` takes precedence over `template`; if neither is set, the
`CRUD_VIEWS_CONTEXT_BUTTON_TEMPLATE` default is used.

A button template is only rendered when the user may access the target and the action is
enabled, so your template needs no `cv_access` check of its own.

!!! note
    These template the **whole button**. The existing `label_template` /
    `label_template_code` fields only template the button's **label** inside the default
    button markup.

The button template is rendered with the resolved button context, which includes:

- `cv_url` — the target URL
- `cv_key` — the action key
- `cv_action_label` — the rendered label
- `cv_icon_action` — the icon value (render with `{% cv_icon %}`)
- `cv_access` — `True` when the user may access the target
- `cv_action_enabled` — `False` hides the button
- `cv_is_active` — `True` when the button points at the current view

### Give a button a different shape in one view

Define a variant button in the viewset with its own template, then reference it only from
the view that needs the different shape:

```python
from crud_views.lib.viewset import ViewSet, context_buttons_default
from crud_views.lib.view import ContextButton
from crud_views.lib.views import DetailViewPermissionRequired, ListViewPermissionRequired

cv_author = ViewSet(
    model=Author,
    name="author",
    context_buttons=context_buttons_default()
    + [
        # the standard edit button, plus a variant with a custom template
        ContextButton(key="edit", key_target="update"),
        ContextButton(
            key="edit_detail",
            key_target="update",
            template_code=(
                '<a href="{{ cv_url }}" class="btn btn-primary btn-lg" cv-key="{{ cv_key }}">'
                "{% load crud_views %}{% cv_icon cv_icon_action %} {{ cv_action_label }}</a>"
            ),
        ),
    ],
)


class AuthorListView(ListViewPermissionRequired):
    cv_viewset = cv_author
    cv_context_actions = ["edit", "delete"]  # default-shaped edit button


class AuthorDetailView(DetailViewPermissionRequired):
    cv_viewset = cv_author
    cv_context_actions = ["edit_detail", "delete"]  # custom-shaped edit button
```

To change the layout of *all* context buttons project-wide, override
`crud_views/tags/context_action.html` in your project's templates, or point
`CRUD_VIEWS_CONTEXT_BUTTON_TEMPLATE` at your own template.

*See it running: [`examples/bootstrap5/context_buttons/`](https://github.com/jacob-consulting/django-crud-views/tree/main/examples/bootstrap5/context_buttons) ·
Full docs: [Context Buttons](reference/context_buttons.md).*

## I need to render a context button manually in a template

Use the `cv_context_button` tag to place a single button anywhere in your own layout,
referenced by its key:

```django
{% load crud_views %}

<div class="my-toolbar">
    {% cv_context_button "update" %}
    {% cv_context_button "delete" %}
</div>
```

The object defaults to the view's current object, so you don't normally pass it. To target
a different object explicitly:

```django
{% cv_context_button "update" some_object %}
```

!!! note "Hidden or disabled?"
    The stock `update` button follows the same rule as the toolbar. With
    `{"permission": "hide", "state": "disable"}` on the target, a user without permission sees no
    button. A user with permission sees a disabled button when `cv_action_enabled` returns `False`.
    See [A mode for each reason](reference/inaccessible_actions.md#a-mode-for-each-reason).

    The earlier `edit_detail` template assumes both refusals hide the button. If either can disable it,
    [handle `cv_disabled`](reference/inaccessible_actions.md#custom-button-templates) and render an
    anchor only in the enabled branch.

### Get the target URL only (no markup)

Use `cv_context_url` to build your own link. It returns `None` if permission or state prevents the action,
even when the toolbar shows a disabled button. The `if` below skips the link in either case.

```django
{% load crud_views %}

{% cv_context_url "update" as edit_url %}
{% if edit_url %}
    <a href="{{ edit_url }}" class="my-tile">Edit</a>
{% endif %}
```

Like `cv_context_button`, the object defaults to the view's current object; pass a
second argument to target a different object. Unknown keys return `None`.

### Gate surrounding markup by permission

Use the `cv_context_has_permission` filter to render wrappers, headings, or separators only
when the user may access a key:

```django
{% load crud_views %}

{% if view|cv_context_has_permission:"update" %}
    <h3>Edit</h3>
    {% cv_context_button "update" %}
{% endif %}
```

The filter returns `False` for unknown keys. It checks the immediate parent and known higher ancestors.
A missing immediate parent denies nested targets. The filter leaves unknown higher levels unchecked
without loading them.

By default, `cv_has_access` receives the target's own object for an object target and `None` for a collection,
including create. After actor and ancestor checks pass, a nested collection can replace that permission
check with `cv_has_access_for_parent(user, parent_obj)`. See [Permission by parent](reference/link_access.md#permission-by-parent)
for the Documents example and the rule the destination must enforce on every request.

It is a permission check only and never calls the state hook. A key can be permitted while its action is
disabled by state, in which case `cv_context_button` renders nothing (or a disabled button), so the wrapper
can end up empty. To wrap only buttons that actually render, use the loop below.

For the `create` key of a nested Guardian ViewSet, the filter on a child object, list or create page
asks `cv_create_has_access(user, view, parent)` with the real same-ViewSet rendering view. This is the parent the
request resolved from the URL, not the page object's foreign key. The filter checks actor admission and declared
immediate and known higher parent gates before the create hook, including for a `ManyToMany` child page.
A true override cannot bypass those gates; a false override still denies. On a view that did not run the ancestor guard,
the control is denied without a resolved parent. At consumers targeting another ViewSet the create hook receives
`None` for the rendering view. See [known ancestry and Cancel](reference/guardian.md#known-ancestry-and-cancel).

Child-list and M2M filters can now return `True` for a permitted known route parent, independently of state.
Never pick "the first" related parent yourself: a direct `cv_create_has_access(user, None, child)` call with an
ambiguous M2M child still denies. A direct default-hook call with an explicit parent checks actor and immediate
parent permission only, not higher ancestors or state.

`cv_has_access` on a nested Guardian create denies every argument; `cv_create_has_access` is the helper that
accepts an explicit parent instance.

See [What the create access helpers accept](reference/guardian.md#what-the-create-access-helpers-accept).

For custom permissions, use the same application rule for the link and in `cv_check_request()`
to protect the direct URL. See [Permissions and access](reference/permissions_and_access.md).

### Render a custom loop of buttons

`view.cv_get_context_buttons` returns the resolved, **access-filtered** button contexts (so
your loop never emits empty wrappers). Render each with `cv_render_context_button`:

```django
{% load crud_views %}

{% for ctx in view.cv_get_context_buttons %}
    <span class="my-wrap">{% cv_render_context_button ctx %}</span>
{% endfor %}
```

By default it iterates the view's `cv_context_actions`. Pass an explicit key list from your
own view method to control which buttons appear and in what order:

```python
class AuthorDetailView(DetailViewPermissionRequired):
    cv_viewset = cv_author
    cv_context_actions = ["edit_detail", "delete"]

    def get_toolbar_buttons(self):
        return self.cv_get_context_buttons(keys=["edit_detail", "delete"])
```

*See it running: [`examples/bootstrap5/context_buttons/`](https://github.com/jacob-consulting/django-crud-views/tree/main/examples/bootstrap5/context_buttons) ·
Full docs: [Context Buttons § Manual Placement](reference/context_buttons.md#manual-placement-template-tags).*

## How do I link from one child collection to a sibling collection?

When you have a parent with several children (e.g. `Author` → `Book`, `Article`) and want a
button on one child's pages that jumps to a sibling collection under the *same* parent, use
[`SiblingContextButton`](reference/context_buttons.md#siblingcontextbutton). Place it on the
child viewset; it reuses the parent PK from the current URL:

```python
from crud_views.lib.viewset import ViewSet, ParentViewSet, context_buttons_default
from crud_views.lib.view import SiblingContextButton

cv_book = ViewSet(
    model=Book,
    name="book",
    parent=ParentViewSet(name="author"),
    context_buttons=context_buttons_default()
    + [
        SiblingContextButton(key="articles", sibling_name="article", label_template_code="Articles"),
    ],
)
```

Full documentation of parent/child ViewSets: [Nested ViewSets](reference/nested.md).

## How do I send Cancel and Save back to the page the user came from?

Standard form views use `cv_cancel_keys="auto"`: **Cancel** returns to an accessible list/card
origin with its captured query, or same-object detail for object forms. Its fallback is
`cv_cancel_key` (default `"list"`). **Save** still defaults to `cv_success_key` (`"list"`);
configure `cv_success_keys` independently to return to an allowed origin key:

<!-- cv-sync: library/views.py -->
```python
class AuthorUpdateView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, UpdateViewPermissionRequired):
    cv_viewset = cv_author
    form_class = AuthorForm
    cv_message_template_code = _("Updated author “{{ object }}”")
    cv_success_keys = ["list", "detail"]  # Save selects a key, without Cancel query restoration
```

The two options are independent; explicit `cv_cancel_keys=None` or `[]` keeps static cancellation:

| Attribute         | Controls                          | Falls back to    |
|-------------------|-----------------------------------|------------------|
| `cv_cancel_keys`  | the target of the Cancel button   | `cv_cancel_key`  |
| `cv_success_keys` | the redirect after a valid submit | `cv_success_key` |

Links into the form carry the origin view key (`cv_from` by default) and signed query capture
(`cv_from_cancel`). Destinations are reversed in the same ViewSet and parent context. Cancel tries
the allowed accessible origin, then the accessible fallback; if neither is accessible, it is omitted.
Missing/unusable configured fallback routes raise `viewset.E256` / `ImproperlyConfigured` when needed.

The behavior differs for Cancel and Save:

- An origin that needs an object is skipped when there is none: Cancel on a create view never
  returns to `detail`, and Save on a delete view never does (system check `viewset.E254`).
- Cancel restores filters, sort order, page, repeated values and blanks. With persistence enabled the
  restored list query becomes remembered state; explicitly empty capture clears memory. Other open forms
  keep their independent captures. Disabled persistence is respected.
- Save does not restore Cancel query state. Its existing redirect behavior is unchanged.

Copied Cancel templates must use guarded `cv_cancel_url`; see the
[immediate migration](migrating-1.0.md#dynamic-cancel-navigation).

*See it running: [`examples/bootstrap5/library/`](https://github.com/jacob-consulting/django-crud-views/tree/main/examples/bootstrap5/library) ·
Full docs: [Dynamic cancel target](reference/update_view.md#dynamic-cancel-target) ·
[Dynamic success target](reference/update_view.md#dynamic-success-target).*

## Why is the last breadcrumb item not a link

The last item is the page the user is on. Bootstrap and WAI-ARIA both mark the current page
as `active` with `aria-current="page"` and no link — linking a page to itself only invites a
pointless reload. `{% cv_breadcrumb %}` therefore always renders the last item unlinked,
even when the underlying `BreadcrumbItem` carries a URL.

*See it running: [`examples/bootstrap5/breadcrumbs/`](https://github.com/jacob-consulting/django-crud-views/tree/main/examples/bootstrap5/breadcrumbs) ·
Full docs: [Breadcrumb](reference/breadcrumb.md).*

## How do I hook the breadcrumb into my site's navigation

Use `CRUD_VIEWS_BREADCRUMB_PREFIX` for a static, site-wide prefix, or override
`cv_breadcrumb_prefix()` in a project base view for dynamic items — see
[Breadcrumb](reference/breadcrumb.md). The breadcrumb deliberately covers only the
crud-views hierarchy; it is not a navigation framework.

*See it running: [`examples/bootstrap5/breadcrumbs/`](https://github.com/jacob-consulting/django-crud-views/tree/main/examples/bootstrap5/breadcrumbs) ·
Full docs: [Breadcrumb § Hooking into your site navigation](reference/breadcrumb.md#hooking-into-your-site-navigation).*

## How do I make a group of fields required only when a checkbox is on?

When a group of fields should be editable and (some of them) required only while a
checkbox is ticked — and must **not** fail validation when the checkbox is off and the
group is hidden — use a [conditional field-group](reference/conditional.md). The rule is
enforced server-side, so an off group never fails validation even if its fields are
declared required; JavaScript only hides the group.

```python
from crispy_forms.layout import Row
from crud_views.lib.conditional import (
    ConditionalGroupModelForm,
    ConditionalGroup,
    ToggleGroup,
    ModelFieldToggle,
)
from crud_views.lib.crispy import Column6


class RegistrationForm(ConditionalGroupModelForm):
    cv_conditional_groups = [
        ConditionalGroup(
            toggle=ModelFieldToggle("with_company"),  # or UIFieldToggle("...") for a non-model checkbox
            fields=["company_name", "vat_id"],
            required=["company_name"],  # only this is required when on
        ),
    ]

    class Meta:
        model = Registration
        fields = ["name", "with_company", "company_name", "vat_id"]

    def get_layout_fields(self):
        return [
            Row(Column6("name")),
            Row(Column6("with_company")),
            ToggleGroup(
                "with_company",
                Row(Column6("company_name"), Column6("vat_id")),
                legend="Company details",
            ),
        ]
```

When the checkbox is off the group fields are cleared on save (they must be
`null=True, blank=True`). To toggle an **entire first-level formset** instead of a
field-group, use `ConditionalFormSet` — see the
[reference page](reference/conditional.md).

*See it running: [`examples/bootstrap5/conditional/`](https://github.com/jacob-consulting/django-crud-views/tree/main/examples/bootstrap5/conditional) ·
Full docs: [Conditional Field-Groups & Conditional FormSets](reference/conditional.md).*

## How do I send an email or start a Celery task after a save?

Override `cv_on_commit(context)`. It runs after the database transaction has committed, and never
after a rollback. Don't use `cv_form_valid_hook`: it runs inside the transaction.

```python
def cv_on_commit(self, context):
    send_welcome_mail.delay(self.object.pk)
```

See [Side effects after commit](reference/request_lifecycle.md#side-effects-after-commit).

## Why does my Celery task sometimes raise `DoesNotExist`?

The task was started inside the transaction (from `cv_form_valid_hook`, `action()` or
`on_transition`), and the worker ran it before the commit made the row visible. Start it from
`cv_on_commit` instead. See [Side effects after commit](reference/request_lifecycle.md#side-effects-after-commit)
and [when `cv_on_commit` runs](reference/request_lifecycle.md#transactions).

## How do I undo an action's changes when `action()` returns `False`?

Returning `False` shows the error message but keeps what `action()` already wrote. Call
`transaction.set_rollback(True)` before returning. See
[Rolling back a failed action](reference/request_lifecycle.md#rolling-back-a-failed-action).

## Why do I get `TransactionManagementError` after catching `IntegrityError`?

`cv_form_valid` runs inside a transaction. On PostgreSQL a caught database error breaks it. Wrap
the statement that may fail in its own `transaction.atomic()`. See
[Catching IntegrityError](reference/request_lifecycle.md#catching-integrityerror).

## How do I turn off the transaction for one view?

Set `cv_atomic = False` on the view. To change the boundary instead (another database,
`durable=True` services), override `cv_get_db_alias()` or `cv_get_atomic()`. See
[Transactions](reference/request_lifecycle.md#transactions) and
[Durable services](reference/request_lifecycle.md#durable-services).

## Where does each hook run, and which one should I override?

To protect a direct URL, use `cv_check_request()` after ancestor admission and before the handler.
[Permissions and access](reference/permissions_and_access.md) shows how this works for both GET and POST.

The [hook reference](reference/request_lifecycle.md#hook-reference) lists every overridable method
with its phase (outside, in the transaction, after the commit) and what it is meant for.

## Which model manager do the views use?

The views read through the model's default manager, `Model._default_manager`. It need not be called
`objects`. A filtering default manager, such as a soft-delete manager, is honoured: hidden rows are
not listed and their URLs answer 404. To read other rows, override `get_queryset` on the view or the
ViewSet; the Guardian helper `get_objects_for_user` takes an explicit `qs`. See
[Querysets and model managers](reference/querysets.md),
[Using a different queryset](reference/querysets.md#using-a-different-queryset) and
[Starting queryset of the helper](reference/guardian.md#starting-queryset-of-the-helper).

## Why did my context button disappear? (check E255)

Since 0.24.2 a context button whose target view is not registered is skipped at render time
instead of raising, so the default `home` button can vanish on a detail-only ViewSet. The
downside: a typo such as `ChildContextButton(key="members", child_name="member", child_key="lsit")`
also just makes the button disappear.

The `viewset.E255` system check reports such a button at startup, naming the button key, its
class and the view key or ViewSet name that does not resolve. Fix the name, or register the
missing view. See [Target check](reference/context_buttons.md#target-check-e255) for the rules.

## Why is my `cv_*` attribute silently ignored? (check W280)

`CrudView` config attributes use the `cv_` prefix and are read via `getattr`, so a typo or a
stale name left over from a rename — e.g. `cv_message` when the real attribute is
`cv_message_template_code` — is never an error at import time. It just gets ignored, and
your setting has no effect.

The `viewset.W280` system check catches this: it warns about any `cv_*` **data attribute**
(methods and properties are not checked) whose name is not part of the package vocabulary —
i.e. not declared by any `crud_views` class, core or one of the workflow / polymorphic /
guardian / object_detail / `crud_views_widget_*` extensions. The warning names the attribute
and suggests the closest real attribute on that view.

W280 only answers "is this a real `crud_views` attribute name?" A real attribute that's
valid on the package but doesn't apply to this particular view type is a separate concern,
covered by other checks — W280 is purely about unknown or typo'd names.

Only *data* attributes are checked. An attribute whose value is callable — a method, or a
class assigned directly (e.g. `cv_something = SomeForm`) — is skipped, so those typos are not
caught. This keeps the check from flagging your own helper methods.

**Silencing a legitimate custom attribute (recommended):** declare it in the per-class
allowlist:

```python
class MyView(UpdateView):
    cv_check_ignore_attributes = frozenset({"cv_my_custom_flag"})
    cv_my_custom_flag = True
```

The allowlist is unioned across the class hierarchy, so a mixin and the concrete view can
each contribute their own exemptions.

**Global silencing (coarse):** add `SILENCED_SYSTEM_CHECKS = ["viewset.W280"]` to your
Django settings to suppress the warning everywhere; prefer the per-class allowlist above for
targeted exemption.

## How do I reorder table columns or remove the Actions column?

Use the table's django-tables2 `Meta`. `Table` keeps `actions` last only when you declare no `Meta.sequence`;
a declared sequence is used as written, so name `"actions"` where you want it:

```python
class AuthorTable(Table):
    first_name = tables.Column()
    last_name = tables.Column()

    class Meta:
        sequence = ("last_name", "...", "actions")
```

To drop the Actions column, for example on a read-only list, exclude it in the same `Meta`:

```python
    class Meta:
        exclude = ("actions",)
```

`cv_list_actions = []` on the view only empties the column, and `actions = None` on the table is not supported (it
fails at render time with `KeyError: 'actions'`). See
[Column order and the actions column](reference/list_view.md#column-order-and-the-actions-column).
