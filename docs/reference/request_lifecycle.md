# Request lifecycle, transactions & hooks

Every write in django-crud-views (create, update, delete, custom forms, workflow transitions and
actions) goes through a write lifecycle. Workflow and delete have their own POST handlers alongside
generic forms and actions. This page shows the order in which your
overrides are called, which of them run inside the database transaction, and where to put side
effects such as e-mails or Celery tasks.

!!! note "Changed in 0.27.0"
    Before 0.27.0 only formsets and workflow transitions ran in a transaction, and there was no
    `cv_on_commit`. See [Migrating](#migrating) if you override `cv_form_valid_hook` or the action
    hooks.

## Overview

Use `cv_check_request()` for application authorization after ancestor admission and before the handler.
An earlier refusal can stop the request before this check. On a POST it precedes POST validation,
the write transaction and the `cv_on_commit` callback. See the [order by view family](permissions_and_access.md#order-by-view-family)
for the position of model permission, object permission and action state.

Package GET handlers do not intentionally mutate storage. Delete inspection reads metadata/ORM rows without
executing deletion callbacks; application loaders, preview providers and filters remain trusted code whose purity
cannot be guaranteed. POST requests are handled by these methods:

| POST handler | Used by |
|---|---|
| `CrudViewProcessFormMixin.post` | `CreateView`, `UpdateView`, `CustomFormView`, `CustomFormNoObjectView`, polymorphic create/update |
| `WorkflowView.post` | Workflow form validation, transactional execution and expected-refusal recovery |
| `DeleteView.post` | `DeleteView`, polymorphic delete |
| `ActionView.post` | `ActionView`, `OrderedUpView`, `OrderedDownView` |

Each handler has three phases:

1. **Outside the transaction:** load the object, build the context, validate.
2. **In the transaction (the write phase):** your write code and its follow-up hook. If anything
   raises, writes on that database roll back when the atomic boundary is enabled. External effects and writes on
   another database cannot be rolled back by it.
3. **Successful response:** register `cv_on_commit(context)` for the selected database and redirect. Under
   `ATOMIC_REQUESTS`, the callback runs when the surrounding request commits, after the view returns.

Workflow refusals for business rules, required comments or a concurrent transition at save time unwind
the write boundaries before bound redisplay. They skip the success hook, redirect and commit callback.
Other execution errors propagate after rollback.

## Call chains

`[atomic: …]` is the block inside `cv_get_atomic()`. `⇢ cv_on_commit` means "registered here,
runs after the commit".

### Form views

```text
get_object (if cv_object) → get_context_data → cv_post_hook → cv_form_is_valid
  valid:   cv_form_valid_process [atomic: cv_form_valid → cv_form_valid_hook ⇢ cv_on_commit]
           → cv_form_valid_redirect
  invalid: cv_form_invalid_hook → cv_form_invalid
```

### Workflow views

```text
get_object → get_context_data → cv_post_hook → cv_form_is_valid
  valid: cv_form_valid_process [optional outer atomic:
           cv_form_valid [workflow atomic: recheck → business/comment checks → transition
                          → save → history → on_transition]
           → cv_form_valid_hook ⇢ cv_on_commit]
         → cv_form_valid_redirect
  expected execution refusal: unwind → scoped fresh object → same bound form/errors/refreshed choices
  invalid or expected refusal: cv_form_invalid_hook → cv_form_invalid
```

Business refusals attach to `transition` and missing required comments to `comment`. A `ConcurrentTransition`
escaping the engine's `object.save()` adds “This object was changed in the meantime.” to `transition`.
This includes conflicts from an overridden save or a signal receiver saving another row. The provisional
`run_transition` helper raises Django `ValidationError` with code `"concurrent_transition"` for this refusal.
Other save errors propagate, as do exceptions from the transition method, history or `on_transition`,
including their own `ConcurrentTransition` or `ValidationError`.

After rollback the view reloads through the scoped queryset on the selected database. This avoids reusing
mutated protected-FSM state. If the object has left that queryset, the view returns 404. On a successful
reload the same bound form retains raw comment and custom values and gets fresh choices. The page returns
200 and the modal returns 422. The losing attempt writes no history. See
[workflow execution](workflow_view.md#standalone-execution-and-refusal-behavior).

### Delete views

```text
get_object → get_context_data (custom protection, pinned-alias inspection/provider, display projection)
  → cv_post_hook → cv_form_is_valid
  valid + protection errors: render the form again (422 in a modal)
  valid:   cv_form_valid_process [atomic: cv_form_valid (delete) → cv_form_valid_hook ⇢ cv_on_commit]
           → cv_form_valid_redirect
  invalid: cv_form_invalid_hook → cv_form_invalid
```

The success URL is resolved after the delete, so it must not point at the deleted object
(system check `viewset.E254`).

The early block combines native and provider protected rows independently of permission-filtered labels and
`cv_show_related_objects`. `delete_preview_incomplete` is independent too and does not add a confirmation step.
The exact bound Django `Model.delete` reloads the same model/PK on the pinned alias immediately before native
collection inside the write lifecycle, even on the same database. Current selected-row non-PK values and actual
parent-link values determine the graph; cached parent descriptors and child-PK substitutions are not used.
Supported native joins containing `None` select no relationship, while unknown handlers retain their incomplete
boundaries. This read adds no locking or protection against subsequent concurrent changes.

The original authorized instance supplies selector hints and remains the signals' `origin` and the hook object.
Its non-PK fields, relation caches and `_state.db` stay intact; successful native return clears its PK attname
before the success hook. Collection/deletion failure preserves its PK. A missing selected native row propagates
the model's `DoesNotExist` before deletion callbacks, success hooks and commit registration, distinct from an
initial missing URL object's 404. A later hook failure need not restore the cleared in-memory PK on rollback.

Other bound methods run once on that original instance with keyword `using`, preserving ordered sibling reordering
and polymorphic parent behavior. They own relation routing, additional queries and external side effects; receiving
the alias supplies no automatic selected-row refresh or guarantee for each custom query. Only native
blockers observed before custom collection callbacks become a friendly response after atomic unwind. Custom model
methods, callbacks, query loaders, hooks and signals retain ordinary exception propagation, including stale
protection. A returned custom callback can leave effects before a later block, especially when non-atomic.
See [Delete execution order](delete_view.md#execution-order).

### Action views

```text
get_object → get_context_data
  → cv_action_process [atomic: action() → cv_action_success (message + hook) ⇢ cv_on_commit
                                       | cv_action_error (message + hook)]
  → get_success_url → redirect
```

`cv_form_valid_process(context)` and `cv_action_process(context)` own the transaction. If you
override `post()`, call them instead of `cv_form_valid` / `action()` directly to keep it.
For delete views delegate to `super().post()` to retain confirmation, early protection and HTTP marker handling;
calling `cv_form_valid_process` directly does not supply those gates.
For workflow views delegate to `super().post()` to retain scoped recovery and bound invalid responses.
A bulk destination (`BulkFormViewPermissionRequired`) keeps its own execute order and does not call `cv_form_valid_process`,
because it checks eligibility inside the transaction before the write, so an override of that method has no effect there.
See [How a bulk submission is handled](bulk_actions.md#how-a-submission-is-handled).

## Hook reference

`cv_check_request()` runs once when reached, after ancestor admission and before the handler.
Return `None` to continue. A refusal here skips the handler, including POST validation, the write transaction
and registration of `cv_on_commit`. Keep this check free of side effects.

| Hook | Views | Phase | Use it for | DB writes | Side effects | Call `super()`? |
|---|---|---|---|---|---|---|
| `cv_check_request()` | all CRUD views | before the handler | application authorization | no | no | return its result to cooperate |
| `cv_post_hook(context)` | form, delete | outside | preparing the context | not atomic | no | optional (base is empty) |
| `cv_form_is_valid(context) -> bool` | form, delete | outside | extra validation | no | no | yes (formsets extend it) |
| `cv_form_valid(context)` | form, delete | in transaction | the write itself | yes | no, use `cv_on_commit` | yes, unless you replace the save |
| `cv_form_valid_hook(context)` | form, delete | in transaction | follow-up writes, messages (`MessageMixin`) | yes | no, use `cv_on_commit` | yes (`MessageMixin` relies on it) |
| `cv_parent_many_to_many_through_defaults(...)` | create with m2m parent | in transaction | through-model defaults | n/a | no | no |
| `on_transition(info, ...)` | workflow | in transaction | database follow-ups of a transition | yes | no, use `cv_on_commit` | optional (base is empty) |
| `action(context) -> bool` | action | in transaction | the action itself | yes | no, use `cv_on_commit` | n/a |
| `cv_action_success_hook(context)` | action | in transaction | follow-up writes | yes | no, use `cv_on_commit` | optional |
| `cv_action_error_hook(context)` | action | in transaction | failure audit rows | yes | no | optional |
| `cv_on_commit(context)` | form, delete, action | after commit | mail, Celery, webhooks, cache invalidation | not atomic with the write | **yes** | optional (base is empty) |
| `cv_check_delete_protection() -> list[str]` | delete | outside | vetoing a delete | no | no | optional |
| `cv_get_delete_preview(boundaries, *, using)` | delete | outside | read-only boundary descriptions | no | no | optional (base returns `()`) |
| `cv_form_invalid(context)` | form, delete | outside | custom invalid response | no | no | optional |
| `cv_form_invalid_hook(context)` | form, delete | outside | logging invalid submits | no | no | optional |
| `cv_form_valid_redirect(context)` | form, delete | after the write phase | custom success response | no | no | optional |

`cv_on_commit` runs only on success: never for an invalid form, never after a rollback, never when
`action()` returned `False`. `context["object"]` is the saved object where the view has one (for
native deletes, the original authorized instance with `pk=None`; custom methods determine their own instance
state). For workflow views, `context["workflow_info"]` is the `WorkflowInfo` record
of the transition.

Success messages (`MessageMixin`, action messages) are queued inside the transaction. If a later
hook raises, the write is rolled back but the message may still be shown on the next page.
Workflow business, required-comment and save-conflict refusals all precede the success hook and queue no success message.

## Transactions

| Name | Kind | Default | Meaning |
|---|---|---|---|
| `cv_atomic` | attribute | `True` (`False` on `ResourceViewMixin`) | wrap the write phase in `transaction.atomic()` |
| `cv_get_db_alias()` | method | `router.db_for_write(viewset.model)`; a nested ORM view with a resolved `self.object` passes it as the `instance` hint | database of the transaction and of `cv_on_commit` |
| `cv_get_atomic()` | method | `atomic(using=cv_get_db_alias())`, or `nullcontext()` when `cv_atomic` is `False` | the context manager around the write phase |

These generic defaults continue to apply to create/update/action/resource views. **Nested ORM views** (a
ViewSet with a parent, not a Resource) select their write database with the resolved object as the router's
instance hint, the same alias the object's own `save()` routes to, and refuse any alias but `default` before the
first hook or write; see [Nested ViewSets: instance-hinted write routing](#nested-viewsets-instance-hinted-write-routing).
Top-level selection is unchanged: model only, no hint. **Delete views** override them:
`cv_get_db_alias()` uses `router.db_for_write(type(self.object), instance=self.object)`;
`cv_get_delete_db_alias()` validates and pins that selection after a saved target is resolved. Inspection,
`delete(using=...)`, the default `cv_get_atomic()` and `on_commit` registration all use the pinned alias. The selector
runs once per view instance, including non-atomic execution. A custom delete atomic boundary must use
`cv_get_delete_db_alias()`, not repeatedly call the selector. Explicit selection can target the same model/PK on a
different alias from the loaded instance. Your selectors, custom model methods and follow-up ORM writes must honor
the intended routing; this does not authorize cross-database side effects automatically. See the
[migration recipe](../migrating-1.0.md#delete-method-signatures-and-database-selection).

**Workflow views** use the instance-hinted selector too and pin the valid POST's write alias once. Their default
atomic boundary and commit callback use that alias, and their inner execution boundary remains atomic with
`cv_atomic=False`. Unlike DeleteView, workflow requires both the object and actual authenticated actor already
saved and loaded on the selected alias. A replica-loaded identity with a different write alias is rejected; a
selector override alone does not align inputs. Object/history/content-type writes are explicitly bound, and history
readback follows the persisted object's alias. See [supported workflow databases](workflow_view.md#supported-workflow-databases).

When `cv_on_commit` runs:

| Situation | `cv_on_commit` runs |
|---|---|
| `cv_atomic = True`, autocommit (Django's default) | right after the view's transaction commits, before the redirect |
| `cv_atomic = False`, autocommit | immediately, because there is no transaction to wait for |
| `ATOMIC_REQUESTS = True` | when the request transaction commits, after the view has returned |
| the write phase raised, or `transaction.set_rollback(True)` was called | never |

With `ATOMIC_REQUESTS = True` the view's own `atomic()` becomes a savepoint inside the request
transaction. That costs almost nothing; an uncaught error in the write phase still rolls back the whole
request transaction.

Formsets and workflow transitions have their own inner `atomic()` on the same database. It keeps
"purge + formset saves" and "state change + `WorkflowInfo`" all-or-nothing even with
`cv_atomic = False`.

If `cv_on_commit` raises, the data stays committed and the request ends with a server error.

## Recipes

### Side effects after commit

Never send mail, start Celery tasks or call webhooks from `cv_form_valid_hook`, `action()` or
`on_transition`: they run before the commit. A Celery worker can pick up the task before the row
is visible (`DoesNotExist`), and if the transaction rolls back, the mail is already gone. Use
`cv_on_commit`:

```python
from crud_views.lib.crispy import CrispyViewMixin
from crud_views.lib.views import CreateViewPermissionRequired, MessageMixin


class OrderCreateView(CrispyViewMixin, MessageMixin, CreateViewPermissionRequired):
    cv_viewset = cv_order
    form_class = OrderForm

    def cv_on_commit(self, context):
        send_order_confirmation.delay(self.object.pk)
```

Workflow views get the transition record in the context:

```python
from crud_views_workflow.lib import WorkflowViewPermissionRequired


class CampaignWorkflowView(CrispyViewMixin, MessageMixin, WorkflowViewPermissionRequired):
    cv_viewset = cv_campaign
    form_class = CampaignWorkflowForm

    def cv_on_commit(self, context):
        info = context["workflow_info"]
        send_notification(self.object, info.state_new, info.user)
```

In tests, `cv_on_commit` callbacks only run when you capture them, for example with
pytest-django's `django_capture_on_commit_callbacks(execute=True)` fixture or Django's
`TestCase.captureOnCommitCallbacks(execute=True)`.

### Rolling back a failed action

Returning `False` from `action()` shows the error message but does **not** roll back what
`action()` already wrote; a failure audit row written in `cv_action_error_hook` should survive. To
undo the action's writes, mark the transaction for rollback:

```python
from django.db import transaction

from crud_views.lib.views import ActionViewPermissionRequired


class ArchiveView(ActionViewPermissionRequired):
    cv_viewset = cv_document
    cv_key = "archive"
    cv_path = "archive"

    def action(self, context) -> bool:
        self.object.archived = True
        self.object.save()
        if not archive_storage.store(self.object):
            transaction.set_rollback(True)  # undo the save above
            return False
        return True
```

`set_rollback(True)` needs a transaction: with `cv_atomic = False` it raises
`TransactionManagementError`. It also rolls back anything `cv_action_error_hook` writes, such as a
failure audit row.

### Catching IntegrityError

`cv_form_valid` runs inside a transaction. On PostgreSQL, a caught database error leaves that
transaction unusable, and the next query raises `TransactionManagementError`. Wrap the statement
that may fail in its own `atomic()` so only that savepoint is rolled back:

```python
from django.db import IntegrityError, transaction


class TagCreateView(CrispyViewMixin, CreateViewPermissionRequired):
    cv_viewset = cv_tag
    form_class = TagForm

    def cv_form_valid(self, context):
        try:
            with transaction.atomic(using=self.cv_get_db_alias()):
                super().cv_form_valid(context)
        except IntegrityError:
            # a concurrent request created the same tag: use that one
            self.object = Tag.objects.get(name=context["form"].cleaned_data["name"])
            context["object"] = self.object
```

### Durable services

A service that opens `transaction.atomic(durable=True)` refuses to run inside another transaction
and raises `RuntimeError`. Turn the view's transaction off and let the service own it:

```python
from crud_views.lib.views import CustomFormViewPermissionRequired


class ImportView(CustomFormViewPermissionRequired):
    cv_viewset = cv_dataset
    cv_key = "import"
    cv_path = "import"
    form_class = ImportForm
    cv_atomic = False  # run_import() opens atomic(durable=True) itself

    def cv_form_valid(self, context):
        run_import(self.object, context["form"].cleaned_data["file"])
```

With `ATOMIC_REQUESTS = True` the request transaction is still open, so also decorate the view with
`transaction.non_atomic_requests` (for class-based views:
`method_decorator(transaction.non_atomic_requests, name="dispatch")`).

For a different boundary (for example `savepoint=False`), override `cv_get_atomic()` and return
your own context manager. Keep it on `cv_get_db_alias()` for generic views, or the pinned
`cv_get_delete_db_alias()` for deletes: `cv_on_commit` is registered on that alias. To change selection, override
`cv_get_db_alias()` instead.

### Resource views writing ORM rows

`ResourceViewMixin` sets `cv_atomic = False`: a database transaction cannot roll back an S3 upload
or an API call. If a Resource view also writes ORM rows that must commit together, turn the
transaction on, name the database, and move the external call to `cv_on_commit` so it only happens
once the rows are committed:

```python
from django.db import router

from crud_views.lib.resource import ResourceViewMixin
from crud_views.lib.views import ActionViewPermissionRequired


class S3FileArchiveView(ResourceViewMixin, ActionViewPermissionRequired):
    cv_viewset = cv_s3file
    cv_key = "archive"
    cv_path = "archive"
    cv_atomic = True

    def cv_get_db_alias(self) -> str:
        return router.db_for_write(ArchiveLog)

    def action(self, context) -> bool:
        ArchiveLog.objects.create(key=self.object.key, user=self.request.user)
        return True

    def cv_on_commit(self, context):
        s3.copy_to_archive(self.object.key)
```

### Multiple databases

`cv_get_db_alias()` asks your `DATABASE_ROUTERS` for the write database of the ViewSet's model;
the transaction and `cv_on_commit` both use it. Override it when the write phase mainly targets
another model. Delete and workflow views pin their instance-hinted selections as described above, with distinct
loaded-identity rules. Workflow writes and history reads bind explicitly to the selected/persisted alias; separate
`WorkflowInfo`/`ContentType` router choices cannot redirect them. The selected database must contain all required
tables/identities. Applications using replica-loaded workflow inputs or separate history storage must follow the
[migration guidance](../migrating-1.0.md#workflow-validation-and-database-alignment). No router-introspection or
automatic split-storage diagnosis is provided.
Django has no transactions across
databases: writes to a second database inside
`cv_form_valid` are not rolled back with the first.

#### Nested ViewSets: instance-hinted write routing

Nested ViewSets support only the `default` database (see
[Nested ViewSets — Databases](nested.md#databases)). For a nested ORM write the core `cv_get_db_alias()` asks the
router with the resolved object (`self.object`) as the `instance` hint whenever one is available, so it sees the
alias that object's own `save()` would use. Before the first hook runs — `cv_post_hook`, `cv_form_valid`, an
action's `action()` — the write alias, the written instance (the form's instance, else `self.object`) and any
parent attachment route are checked. Anything but `default` raises `ImproperlyConfigured` and nothing is written.
That includes `cv_atomic = False`, where no transaction selects an alias at all. A custom `cv_get_db_alias()`
override on a nested view is validated the same way; its answer is never replaced.

This changes what a hint-sensitive router can cause. A router that answers `default` (or nothing) for a
model-only lookup but another alias for one instance used to get a `default` transaction around the write. On a
nested ViewSet that instance is now refused:

```python
from myapp.models import Book

SHARDED_PUBLISHERS: set[int] = set()  # pks of publishers whose books live on "shard"


class BookShardRouter:
    def db_for_write(self, model, **hints):
        instance = hints.get("instance")
        if isinstance(instance, Book) and instance.publisher_id in SHARDED_PUBLISHERS:
            return "shard"
        return None  # no opinion: model-only lookups and other models use default
```

With this router, a nested Book update under a publisher in `SHARDED_PUBLISHERS` fails with
`ImproperlyConfigured` before its hooks; under any other publisher it writes to `default` as before. Do not
silence the error by forcing `default` in a selector or by dropping the hint: the row's routed home is not
`default`, and nested ViewSets do not support it. Keep nested data on `default`, or serve that data through
top-level ViewSets.

Not affected: top-level ViewSets keep the model-only selection, so the same Book updated through a top-level
ViewSet still gets a `default` transaction and its `save()` follows the router. Delete and workflow views keep
their own instance-hinted, pinned selectors described above, and on a nested ViewSet those selections must be
`default` too. A Resource view's own data loading is application-owned and not checked.

## Limitations

- **No transactions across databases.** Workflow object/history/content-type operations bind to one supported
  alias; application transition/hook writes elsewhere are not atomic with them. Formset child models routed to a
  different database remain outside the main write's atomicity. Separate workflow history storage is unsupported.
- **Checks do not lock rows.** Delete protection (`cv_check_delete_protection`) runs before the
  transaction; the workflow permission check runs inside it but against an object loaded without a
  row lock (no `select_for_update`). Two concurrent requests can both pass the check.
  An optional state comparison can detect [concurrent transitions](workflow_view.md#concurrent-transitions)
  when saving. It does not guard other fields or recheck permissions.
- **Inner blocks are always atomic.** Formset saves and workflow transitions keep their own
  `atomic()` even with `cv_atomic = False`.

## Migrating

Coming from 0.26 or earlier, five behaviours changed:

**1. `cv_form_valid_hook`, `cv_action_success_hook` and `cv_action_error_hook` run before the
commit.** Move side effects to `cv_on_commit`:

```python
# before
def cv_form_valid_hook(self, context):
    super().cv_form_valid_hook(context)
    notify_team.delay(self.object.pk)


# after
def cv_on_commit(self, context):
    notify_team.delay(self.object.pk)
```

**2. An exception in those hooks rolls back the write.** Before, the object stayed saved and the
request failed. If you relied on "saved even if the follow-up fails", catch the exception in the
hook or move the follow-up to `cv_on_commit`.

**3. `try/except IntegrityError` inside `cv_form_valid` needs a nested `atomic()`** on PostgreSQL.
See [Catching IntegrityError](#catching-integrityerror).

**4. `atomic(durable=True)` called from the write phase raises `RuntimeError`.** Set
`cv_atomic = False` on that view. See [Durable services](#durable-services).

**5. Custom `post()` overrides that call `cv_form_valid` / `cv_form_valid_hook` / `action()`
directly get no transaction and no `cv_on_commit`.** Call `cv_form_valid_process(context)` (form
and delete views) or `cv_action_process(context)` (action views) instead.

To get the old behaviour for one view, set `cv_atomic = False`. Hooks then run in autocommit mode
as before, and `cv_on_commit` runs immediately after the write phase, except that workflow execution/`on_transition`
and formset saves retain their own inner atomic boundaries.
