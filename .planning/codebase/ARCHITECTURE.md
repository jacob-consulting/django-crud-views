---
last_mapped_commit: f5fdd1db925cd6eabf6e3cb49dc181a6777d9705
last_mapped_at: 2027-01-01
---
<!-- refreshed: 2027-01-01 -->
# Architecture

**Analysis Date:** 2027-01-01

## System Overview

```text
Host declarations        Django settings         Installed apps
tests/test1/app/views.py  CRUD_VIEWS_*            AppConfig.ready()
         │                     │                        │
         ▼                     ▼                        ▼
ViewSet registry ──────── view defaults ──────── system checks
         │
         ▼
URLconf → Django as_view() → ancestor and local access → handler
                                                       │
                        ┌──────────────────────────────┴─────────────┐
                        ▼                                            ▼
               Query or write                                  View context
               ORM or Resource                          actions, templates, assets
```

The host owns models, forms and URL inclusion. Follow the complete example from `examples/bootstrap5/library/views.py` to `examples/bootstrap5/library/urls.py`.

## Component Responsibilities

| Component | Responsibility | File |
|---|---|---|
| ViewSet | Validate configuration, register names, infer PK type and generate routes | `src/crud_views/lib/viewset/__init__.py` |
| CrudViewMetaClass | Attach classes by key and supply the default model | `src/crud_views/lib/view/meta.py` |
| CrudView | Coordinate dispatch, object lookup, sibling URLs, context and redirects | `src/crud_views/lib/view/base.py` |
| CrudViewPermissionRequiredMixin | Integrate Django permission checks and action state | `src/crud_views/lib/view/base.py` |
| Ancestor policy | Declare per-operation requirements and resolve the authorized parent chain | `src/crud_views/lib/ancestor_policy.py`, `src/crud_views/lib/ancestors.py` |
| Link access | Evaluate a registered target with known objects and ancestors | `src/crud_views/lib/link_access.py` |
| Action visibility | Validate the target policy and resolve each refusal to hide or disable | `src/crud_views/lib/view/visibility.py` |
| Form processing | Coordinate validation, transaction, hooks and redirect | `src/crud_views/lib/views/mixins.py` |
| Manage view | Inspect declarations and export configuration | `src/crud_views/lib/views/manage.py`, `src/crud_views/lib/manage_report.py` |

## Pattern Overview

**Overall** Django class-based views composed with mixins and grouped in a Pydantic registry.

- Declare one named ViewSet per route family. Multiple families can share a model, as shown in `tests/test1/app/views.py`.
- Use the concrete operation classes in `src/crud_views/lib/views/` to combine CrudView with Django handlers. Select the permission-required variant for protected operations.
- Keep optional integrations in their own apps. The six package roots are listed in `pyproject.toml`.

## Layers

**Configuration and discovery**

- `src/crud_views/lib/settings.py` reads Django settings into CrudViewsSettings. ViewSet and view declarations supply local choices.
- `src/crud_views/lib/viewset/__init__.py` holds the registry. `src/crud_views/lib/view/meta.py` binds operation classes during import.
- `src/crud_views/apps.py` imports the checks registered in `src/crud_views/checks.py`. Django invokes these through its system check framework.

**Request handling and persistence**

- `src/crud_views/lib/view/base.py` provides shared hooks. Concrete handlers in `src/crud_views/lib/views/` depend on Django generic views and the ViewSet.
- `src/crud_views/lib/views/mixins.py` provides table, filter, card ordering and form processing. `src/crud_views/lib/crispy/form.py` supplies crispy form integration.
- `src/crud_views/lib/formsets/mixins.py` coordinates related writes. `src/crud_views/lib/conditional/` supplies conditional groups, toggles and formset behavior.

**Presentation**

- `src/crud_views/lib/view/context.py` carries view and object context. `src/crud_views/lib/view/action_menu.py` groups inline and overflow actions.
- `src/crud_views/templatetags/crud_views.py` and `src/crud_views/templatetags/crud_views_formsets.py` render components from `src/crud_views/templates/crud_views/`.
- `src/crud_views/lib/assets.py` registers bundles. `src/crud_views/lib/pipeline.py` resolves sources lazily. `src/crud_views/lib/js_config.py` supplies browser configuration.

**Optional apps**

| App | Integration boundary |
|---|---|
| Object detail | `src/crud_views_object_detail/lib/views.py` extends DetailView. Configuration and resolution live in `src/crud_views_object_detail/lib/config.py` and `src/crud_views_object_detail/lib/resolvers.py`. |
| Guardian | `src/crud_views_guardian/lib/viewset.py` specializes ViewSet. `src/crud_views_guardian/lib/mixins.py` and `src/crud_views_guardian/lib/ancestors.py` integrate object permissions. |
| Polymorphic | `src/crud_views_polymorphic/lib/create_select.py` selects a subtype. `src/crud_views_polymorphic/lib/create.py` selects its form. |
| Workflow | `src/crud_views_workflow/lib/views.py` exposes transitions. `src/crud_views_workflow/lib/execution.py` runs them and `src/crud_views_workflow/models.py` defines history. |
| Experimental | `src/crud_views_experimental/navigation/_integration.py` handles named declarations and view attachment. `src/crud_views_experimental/navigation/_resolver.py` builds navigation data for rendering. |

## Data Flow

### Declaration to URL

1. Construct the ViewSet. The model validator checks the ancestor policy, infers the PK, registers the name under a lock and creates the manage class (`src/crud_views/lib/viewset/__init__.py:203`).
2. Declare `cv_viewset` on each concrete class. The metaclass reads `cv_key`, registers the class and fills an omitted model (`src/crud_views/lib/view/meta.py:15`).
3. Include each `urlpatterns` list in the host URLconf (`tests/test1/app/urls.py`). Each route combines ancestor path, prefix, optional object PK, operation path and class contribution before calling `as_view()` (`src/crud_views/lib/viewset/__init__.py:472`).

### Primary Request Path

1. Protected views authorize ancestors before Django evaluates local permissions (`src/crud_views/lib/view/base.py:1352`). The ancestor guard resolves the chain from outermost to innermost and retains request state (`src/crud_views/lib/ancestors.py`).
2. CrudView dispatch processes cancel restoration, ancestor admission, `cv_check_request()` and applicable action state before delegating to the handler (`src/crud_views/lib/view/base.py:349`).
3. The ORM path filters by the parent chain and applies configured ordering (`src/crud_views/lib/viewset/__init__.py:360`). Object lookup and list context enforce child scope (`src/crud_views/lib/view/base.py:302`).
4. Build actions and reverse sibling routes through `cv_get_url()` and `cv_resolved_actions()` (`src/crud_views/lib/view/base.py:861`). Modal requests select a fragment and vary responses on `X-CV-Modal` (`src/crud_views/lib/view/base.py:344`).

### Action visibility

1. Check permission before evaluating action state. `_link_access()` returns `permission` on denial and `state` when an authorized action is disabled. `_link_ctx()` translates the outcome into `cv_access` and `cv_action_enabled` (`src/crud_views/lib/link_access.py:144`).
2. Read the target's `cv_get_inaccessible_actions()` in `src/crud_views/lib/view/base.py:500`. The first non-None declaration wins in view, ViewSet, setting order. Treat the whole value as read-only. A single mode covers both reasons. A dict must supply exactly `permission` and `state`, each set to `hide` or `disable`.
3. Plain view keys use the target's `cv_get_dict()` (`src/crud_views/lib/view/base.py:755`). Named context buttons use `get_context()` in `src/crud_views/lib/view/buttons.py`. Card actions use the sibling or child class in `src/crud_views/lib/views/card.py:47`. Resolve visibility before splitting inline and overflow actions in `src/crud_views/lib/view/action_menu.py`.
4. `cv_resolve_action()` returns a copy for usable actions before checking the policy. For refusals, permission takes precedence. The shared private `_inaccessible_action_mode()` selects the mode. Hidden actions return None. Disabled data carries `cv_disabled=True`, `cv_disabled_reason` and `cv_url=None` (`src/crud_views/lib/view/visibility.py`).
5. Checked `LinkChildColumn` uses the row as immediate parent and passes the child target's declaration and refusal outcome directly to the same helper. Hide returns an empty cell. Disable renders `src/crud_views/templates/crud_views/columns/child_disabled.html` with an empty URL on a per-cell copy (`src/crud_views/lib/table/columns.py:65`).

For custom toolbar loops, use `cv_get_context_buttons()` for resolved dictionaries. The list and context group methods use `cv_resolved_actions()` to retain each configured key for placement (`src/crud_views/lib/view/base.py:895`). The rendering tag passes resolved data through `cv_button_data()` to the leaf template (`src/crud_views/templatetags/crud_views.py`, `src/crud_views/lib/view/button_data.py`).

### Form and action writes

1. `CrudViewProcessFormMixin.post()` builds context and branches on validation (`src/crud_views/lib/views/mixins.py:33`).
2. The valid path uses `cv_get_atomic()` and schedules `cv_on_commit()` on the selected database (`src/crud_views/lib/views/mixins.py:53`). `CreateViewParentMixin` attaches the parent in `src/crud_views/lib/views/create.py`.
3. Related formsets save atomically with conditional purges (`src/crud_views/lib/formsets/mixins.py:109`). Bulk review and execution have a separate POST path (`src/crud_views/lib/bulk/__init__.py:375`).
4. Object actions use `action(context)` and success or failure hooks in `src/crud_views/lib/views/action.py`. Deletion has its own method guard and database selection in `src/crud_views/lib/views/delete.py`.

**State management** Keep declarations on classes and request data on view instances. Filter persistence uses the session in `src/crud_views/lib/views/mixins.py:364`. Cancel restoration is handled in `src/crud_views/lib/view/cancel.py`.

## Key Abstractions

- **ParentViewSet** names the parent and resolves its relationship attribute and URL argument. See `src/crud_views/lib/viewset/parentviewset.py` and the Book declaration in `tests/test1/app/views.py`.
- **Resource** supplies non-ORM rows through `cv_get_items()` and `cv_get_item()`. Put ResourceViewMixin first in the base list to select those methods. See `src/crud_views/lib/resource.py` and `tests/test1/app/resources.py`.
- **ViewContext** carries rendering data and router identity. Use its conversion methods in `src/crud_views/lib/view/context.py` when building template data.
- **LinkAccess** represents the result of checking a target with available context. Use `check_link_access()` in `src/crud_views/lib/link_access.py` for navigation decisions.
- **Visibility hooks** Override `cv_get_inaccessible_actions()` to affect rendering. Project code can query one reason through `cv_get_inaccessible_action_mode(reason)`, which raises ValueError for unknown reasons. Renderers call the declaration getter directly (`src/crud_views/lib/view/base.py:500`).

## Entry Points

- **Django URL loading** imports host declarations through `examples/bootstrap5/library/urls.py`.
- **System checks** run from `src/crud_views/checks.py` and installed extension checks in `src/crud_views_guardian/checks.py` and `src/crud_views_workflow/checks.py`.
- **Experimental navigation** requires app installation for check registration in `src/crud_views_experimental/apps.py`. Template entry points live in `src/crud_views_experimental/templatetags/crud_views_experimental_navigation.py`.
- **Management commands** expose access traces, configuration reports and assets through `src/crud_views/management/commands/cv_access.py`, `src/crud_views/management/commands/cv_manage_view.py` and `src/crud_views/management/commands/cv_assets.py`.

## Architectural Constraints

- **Threading and global state** The synchronous registry uses a lock for insertion and snapshots. Treat returned declarations as shared configuration (`src/crud_views/lib/viewset/__init__.py`).
- **Imports** Preserve deferred imports across the ViewSet and view boundary. The registry creates a manage subclass while the metaclass calls back into the registry (`src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/view/meta.py`).
- **Ancestry** Keep parent chains finite and use ORM ancestors. Nested database guards enforce the default alias for covered reads, writes and authentication (`src/crud_views/lib/ancestor_db.py`).

## Anti-Patterns

### Shared mutable action defaults

Mutating a class list in place can change sibling menus. Follow the copy-on-write pattern in `src/crud_views/lib/viewset/__init__.py:389`.

### Replacing the POST pipeline

A direct save in a custom POST handler can skip transaction and commit hooks. Extend `cv_form_valid()` or delegate to `cv_form_valid_process()` in `src/crud_views/lib/views/mixins.py:53`.

## Error Handling

- `_inaccessible_actions_problem()` validates the complete declaration in `src/crud_views/lib/view/visibility.py`. Invalid ViewSet input fails Pydantic validation (`src/crud_views/lib/viewset/__init__.py:131`). Django checks report `crud_views.E104` for settings (`src/crud_views/lib/settings.py:315`) and `viewset.E207` for views (`src/crud_views/lib/view/base.py:268`).
- A missing policy defaults to `hide`. For a malformed value, `_inaccessible_action_mode()` raises `ImproperlyConfigured` under `CRUD_VIEWS_STRICT`. Otherwise it warns on each lookup and returns `hide`. Diagnostics name the action by `cv_action_key` or `cv_key` when available. Child links and direct mode queries name the target view (`src/crud_views/lib/view/visibility.py`).
- Declaration errors use Pydantic validation and `cv_raise()` from `src/crud_views/lib/exceptions.py`. Invalid ancestor structure can raise ImproperlyConfigured during URL construction (`src/crud_views/lib/ancestors.py`).
- Return a response to stop `cv_check_request()`, raise PermissionDenied or Http404 for denial, and delegate to super on success (`src/crud_views/lib/view/base.py:361`).
- Route invalid form data through `cv_form_invalid()` in `src/crud_views/lib/views/mixins.py:92`.

## Cross-Cutting Concerns

- **Diagnostics** Inspect access decisions with `src/crud_views/lib/access_trace.py` and `src/crud_views/lib/access_trace_runner.py`. User-facing messages use `src/crud_views/lib/messages.py`.
- **Presentation diagnostics** Manage reports show the declared policy and one effective source for the whole value. Static inspection avoids executing project getter overrides and records the built-in ManageView policy as fixed `hide` (`src/crud_views/lib/views/manage.py:804`). Export preserves plain string dictionaries (`tests/test1/test_manage_export.py`).
- **Validation** Checks cover registered views, ancestor declarations, conditional forms, ordering, assets, icons and button classes in `src/crud_views/checks.py`.
- **Authentication and authorization** Django supplies the actor. Default permission keys map list and detail to view, create to add, update to change and delete to delete (`src/crud_views/lib/views/`). Keep dispatch checks in place even when menus hide actions.

---

*Architecture analysis: 2027-01-01*
