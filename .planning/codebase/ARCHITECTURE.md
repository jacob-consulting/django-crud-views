---
last_mapped_commit: d90536802061b2b110b4dbca22f40759b9253cd9
last_mapped_at: 2026-12-26
---
<!-- refreshed: 2026-12-26 -->
# Architecture

**Analysis Date:** 2026-12-26

## System Overview

```text
Consuming Django project
examples/bootstrap5/library/views.py → examples/bootstrap5/library/urls.py
  │  Declare concrete CBVs and include ViewSet.urlpatterns
  ▼
Import-time registration and route generation
src/crud_views/lib/view/meta.py → src/crud_views/lib/viewset/__init__.py
  │  Route to a fresh Django view instance
  ▼
Request gates → scoped lookup → operation and response
src/crud_views/lib/ancestors.py → src/crud_views/lib/view/base.py → src/crud_views/lib/views/
  │  Build context, forms, and link decisions
  ▼
Host base template → page, content and leaf templates → optional browser enhancements
src/crud_views/templates/crud_views/ → src/crud_views/static/crud_views/js/
```

## Component Responsibilities

| Component | Responsibility | File |
| --- | --- | --- |
| ViewSet | Named registry, model or Resource metadata, scoped queryset, permissions and cached routes | `src/crud_views/lib/viewset/__init__.py` |
| Parent declaration | Ancestor ViewSet name, relation attribute and URL keyword | `src/crud_views/lib/viewset/parentviewset.py` |
| CrudView | Shared hooks for dispatch, lookup, navigation, presentation and form writes | `src/crud_views/lib/view/base.py` |
| Concrete views | Combine the shared mixin with Django generic views and operation-specific hooks | `src/crud_views/lib/views/__init__.py` |
| Ancestry | Validate structure and policy, resolve and authorize ancestor objects, enforce nested row scope | `src/crud_views/lib/ancestors.py`, `src/crud_views/lib/ancestor_policy.py` |
| Link decisions | Evaluate supplied ancestor gates, destination permission and action state | `src/crud_views/lib/link_access.py` |
| Table integration | Pass through the rendering view, resolve row destinations and render cells | `src/crud_views/lib/views/mixins.py`, `src/crud_views/lib/table/table.py`, `src/crud_views/lib/table/columns.py` |
| Form pipeline | Validate inputs, run transactional hooks, schedule commit callbacks and choose the response | `src/crud_views/lib/views/mixins.py` |
| Diagnostics | Export config provenance, requirements and observed access decisions | `src/crud_views/lib/views/manage.py`, `src/crud_views/lib/manage_report.py`, `src/crud_views/lib/access_trace.py` |
| Project checks | Load URL declarations and inspect registered ViewSets and their views | `src/crud_views/checks.py`, `src/crud_views/lib/viewset/__init__.py`, `src/crud_views_guardian/checks.py` |

## Pattern Overview

**Overall** Reusable Django CBV library with declarative Pydantic configuration and cooperative mixins.

- Define the named ViewSet, then declare concrete view classes with `cv_viewset`. The metaclass registers classes that explicitly declare it and fills `model` from the ViewSet when the class does not provide it. See `src/crud_views/lib/view/meta.py` and `examples/bootstrap5/library/views.py`.
- Compose focused mixins before the concrete view whose behavior they extend. Follow the tables2, django-filter and crispy-forms examples in `examples/bootstrap5/library/views.py` and the maintainability rule in `CLAUDE.md`.
- Use `cv_key` for the registry and `cv_permission` for the permission vocabulary. Stock list/detail use `view`, create uses `add`, update uses `change`, and delete uses `delete`. See `src/crud_views/lib/views/` and `src/crud_views/lib/viewset/__init__.py`.

## Layers

| Layer | Responsibility and dependencies |
| --- | --- |
| Host application | Supplies model, forms, table columns, feature URLs and site layout. `examples/bootstrap5/library/` feeds `examples/bootstrap5/project/urls.py`. |
| Registration and configuration | Reads Django settings through `src/crud_views/lib/settings.py`; builds routes using model metadata and `src/crud_views/lib/viewset/path_regs.py`. |
| Request and persistence | `src/crud_views/lib/view/base.py` and `src/crud_views/lib/views/` use Django auth, CBVs, ORM and forms. Optional Resource views supply application-managed loaders through `src/crud_views/lib/resource.py`. |
| Presentation | `src/crud_views/templatetags/` and `src/crud_views/templates/crud_views/` project view context to HTML. `src/crud_views/static/crud_views/js/viewset.js` initializes behavior and `adapters.js` owns UI-library calls. |

## Data Flow

### Discovering ViewSets for Django checks

1. Register the check from the host app's `ready()`. Inside the check, call `url_configuration_loaded()` before taking a snapshot so Django imports views declared through the root and included URLconfs. A check requiring full coverage should report failure and stop on `False`. During a reentrant import, even successful traversal can see incomplete declarations (`src/crud_views/checks.py`, `docs/reference/check_ids.md`).
2. Iterate `ViewSet.registered()` and each member's `get_all_views().items()`. The registry lock protects the tuple snapshot in registration order. Membership is fixed, while the original ViewSets and their view mappings remain live. Taking a snapshot alone never loads URLs (`src/crud_views/lib/viewset/__init__.py`, `tests/test1/test_viewset_registry.py`).
3. Guardian's composition and bulk checks inspect available declarations even if URL traversal fails. Keep this behavior separate from project checks requiring complete discovery (`src/crud_views_guardian/checks.py`, `tests/test1/test_project_checks.py`).

### Primary Request Path

1. Import application declarations before reading cached `ViewSet.urlpatterns`. This builds `re_path()` routes from ancestor prefixes and PKs, the target prefix, the target's optional PK and its path contribution, and binds `view_class.as_view()` (`examples/bootstrap5/library/urls.py`, `src/crud_views/lib/viewset/__init__.py:452`).
2. Resolve and authorize nested ancestors through a request-local guard. Permission-required views run the ancestor guard before Django's local permission and action-state checks (`src/crud_views/lib/view/base.py:345`, `src/crud_views/lib/view/base.py:1325`, `src/crud_views/lib/ancestors.py:536`).
3. Once earlier gates pass, shared dispatch calls `cv_check_request()` once before the handler. Return `super().cv_check_request()` to continue cooperatively, return a response to stop, or raise `PermissionDenied` or `Http404`. Boolean returns are invalid. Use `cv_get_action_object()` when needed because the handler may not have set `self.object` (`src/crud_views/lib/view/base.py:357`, `docs/reference/permissions_and_access.md`).
4. Use the model's `_default_manager`, filter nested reads by declared ancestor PKs and apply ViewSet ordering. Ancestor resolution uses each ancestor's own ViewSet queryset. Core object lookup checks membership against the resolved parent and list context reapplies relationship scope to the collection it paginates (`src/crud_views/lib/viewset/__init__.py:340`, `src/crud_views/lib/ancestors.py:447`, `src/crud_views/lib/view/base.py:298`).
5. Build presentation context, including `cv_extends`, and render the operation's full page or modal content. Tables receive `view=self`; `TableWithViewContext` binds it to the table instance (`src/crud_views/lib/view/base.py:321`, `src/crud_views/lib/views/mixins.py:302`, `src/crud_views/lib/table/table.py`).

### Request permission and action state

- Plain views rely on the project for endpoint permission. Shared dispatch checks overridden `cv_action_enabled()` after the project hook on supported action methods. It skips this state check for `OPTIONS` and unsupported methods, which still reach the hook. The default state implementation costs no extra object lookup (`src/crud_views/lib/view/base.py`, `tests/test1/test_check_request.py`).
- Core permission-required views check model permission and state in `has_permission()` before the project hook. Preserve the cooperative call when overriding it (`src/crud_views/lib/view/base.py:1386`).
- Guardian object views check permission and state on every `get_object()`, including calls in the project hook. Nested collections with the parent mixin check parent state before that hook. Top-level and nested queryset-only lists check state after the hook and filter rows separately (`src/crud_views_guardian/lib/mixins.py`, `docs/reference/permissions_and_access.md`).
- The `cv_access` command observes project refusals as custom gates during synthetic GET dispatch. Its handler stub skips shared dispatch state for views without a native GET. The trace cannot establish POST handler behavior (`src/crud_views/lib/access_trace_runner.py`, `tests/test1/test_access_trace_safety.py`).

### Table Links and Row Actions

1. The `ActionColumn` template renders the action group from `cv_list_actions`. Registered targets and declared context buttons resolve through the action context, then visibility and inline/menu projection (`src/crud_views/templates/crud_views/columns/actions.html`, `src/crud_views/lib/view/base.py:931`, `src/crud_views/lib/view/action_menu.py`).
2. `LinkChildColumn`, `LinkDetailColumn` and `UUIDLinkDetailColumn` run the full link check by default, even with no actions column. Detail resolves the registered `detail` view directly and uses the row for its own object and state. A child collection uses the row as immediate parent and state input and supplies no own object. Other ancestor coordinates come from the rendering view's resolved guard state (`src/crud_views/lib/table/columns.py`, `src/crud_views/lib/link_access.py`).
3. The shared decision checks known ancestor gates and destination permission before state. A missing immediate parent denies a nested detail link without loading it. Guardian's permission paths reuse the `ObjectPermissionChecker` cached on the actor, including grants already loaded by row actions. The columns share the corresponding actions' permission and state rules while choosing their own cell output (`src/crud_views/lib/link_access.py`, `src/crud_views_guardian/lib/permissions.py`, `tests/test1/test_table_link_access.py`).
4. Denied detail values stay readable as plain IDs or short UUIDs with the full UUID in the title. A child refusal uses the child target's `hide` or `disable` policy. Hide returns an empty cell. Disable uses `child_disabled.html`, with `url=""` and `cv_disabled_reason` set to `permission` or `state`, and skips the normal named or inline template (`src/crud_views/lib/table/columns.py`, `src/crud_views/templates/crud_views/columns/child_disabled.html`, `src/crud_views/templates/crud_views/columns/uuid.html`).
5. Checked child renders use a per-cell column copy and a fresh context mapping. A temporary bound-column binding clears the previous cell value and restores its state after rendering. Checked UUID rendering also scopes the binding while preserving cooperative renderer inheritance (`src/crud_views/lib/table/columns.py`, `tests/test1/test_table_link_access.py`).
6. Put `LinkDetailColumnMixin` before the tables2 column in a custom class. Overrides decorating `super().get_url()` carry `None` through unchanged; independent `linkify` callbacks own their checks. `check_access=False` opts a column out of link checks, while the destination's request gate still runs. Checked hosts require `table.view.request.user` (`docs/reference/list_view.md`, `docs/reference/templates.md`, `src/crud_views/lib/table/columns.py`).

### Form and Workflow Writes

1. The form pipeline resolves the scoped object if needed, builds context, checks nested routing and calls `cv_post_hook`. `cv_form_is_valid` lets cooperative mixins add nested formset and conditional validation (`src/crud_views/lib/views/mixins.py`, `src/crud_views/lib/formsets/mixins.py`, `src/crud_views/lib/conditional/group.py`).
2. Successful forms call `cv_form_valid` and `cv_form_valid_hook` inside `cv_get_atomic` and register `cv_on_commit` on the same alias. Ordinary success redirects; modal success returns `204` with `X-CV-Redirect`, and modal validation failures return `422` content (`src/crud_views/lib/views/mixins.py`).
3. Workflow chooses a write alias, evaluates availability, business rules and comment policy, then saves the state and `WorkflowInfo` audit row together. A guarded object save's `ConcurrentTransition` rolls back, after which the view reloads through its scoped queryset on that alias and rebuilds the bound form with a `concurrent_transition` error. Terminal states have a dedicated conflict rendering (`src/crud_views_workflow/lib/views.py`, `src/crud_views_workflow/lib/execution.py`, `src/crud_views_workflow/models.py`, `src/crud_views_workflow/templates/crud_views_workflow/transition_conflict.html`).

**State management** Django creates view instances per request. Guard resolution is local to the view, while filter UI state uses Django sessions. `src/crud_views/lib/access_trace.py` records observed lifecycle events in a context-local recorder. See `src/crud_views/lib/view/base.py` and `src/crud_views/lib/session.py`.

## Key Abstractions

- `ViewSet` accepts a Django model or a Pydantic `Resource`. Put `ResourceViewMixin` first in a Resource view so its loaders own list and object reads. For a nested Resource leaf, enforce parent membership in the loader using URL kwargs. Django transactions do not roll back external writes (`src/crud_views/lib/resource.py`, `docs/reference/resources.md`).
- `ParentViewSet` declares the edge; `AncestorPolicy` selects the operation requirements, cascade and provider. Keep model relationship validation and scope in the ancestry engine (`src/crud_views/lib/viewset/parentviewset.py`, `src/crud_views/lib/ancestor_policy.py`, `src/crud_views/lib/ancestors.py`).
- `check_link_access` accepts the registered destination class, actor, optional own object and known ancestors nearest first. It returns `LinkAccess` and neither fetches ancestors nor establishes membership. Use it in custom navigation; core components use internal helpers with rendering context where appropriate (`src/crud_views/lib/link_access.py`, `docs/reference/link_access.md`).
- For nested targets without an object, `CrudView._cv_link_permission` checks the parent gate before calling `cv_has_access_for_parent(user, parent_obj)`. The default delegates to `cv_has_access(user, None)`. A full check passes the same parent to `cv_action_enabled` only if permission succeeds. The permission-only path stops before state (`src/crud_views/lib/view/base.py`, `src/crud_views/lib/link_access.py`).
- Action context exposes access and state through `cv_access`, `cv_action_enabled` and the visibility policy. Templates and adapters render the projected data. Keep variant semantics independent of visual classes, which resolve by location and slot (`src/crud_views/lib/view/visibility.py`, `src/crud_views/lib/view/button_data.py`, `src/crud_views/lib/button_classes.py`, `docs/reference/buttons.md`).

### Extension Apps

| App | Composition boundary |
| --- | --- |
| Object detail | Adds property and group resolution and layout packs atop detail views (`src/crud_views_object_detail/lib/mixins.py`, `src/crud_views_object_detail/lib/resolvers.py`, `src/crud_views_object_detail/templates/crud_views_object_detail/layouts/`). |
| Workflow | Adds django-fsm-2 transition forms, model rules and persisted audit history (`src/crud_views_workflow/lib/views.py`, `src/crud_views_workflow/lib/execution.py`, `src/crud_views_workflow/models.py`). |
| Polymorphic | Maps a content-type selection to a concrete create form and supplies subtype view variants (`src/crud_views_polymorphic/lib/create_select.py`, `src/crud_views_polymorphic/lib/create.py`, `src/crud_views_polymorphic/lib/update.py`). |
| Guardian | Adds object permission and queryset filtering, distinct actor admission, and its own ancestor permission provider (`src/crud_views_guardian/lib/viewset.py`, `src/crud_views_guardian/lib/mixins.py`, `src/crud_views_guardian/lib/ancestors.py`). |
| Experimental | Explicit app installation enables experimental navigation integration. Declarations and results live in the public navigation module; route, resolution and render helpers stay internal (`src/crud_views_experimental/apps.py`, `src/crud_views_experimental/navigation/__init__.py`, `src/crud_views_experimental/navigation/_integration.py`). |

## Entry Points

- **Consumer URLconf** includes the generated routes after importing declarations (`examples/bootstrap5/library/urls.py`, `tests/test1/project/urls.py`).
- **Django app startup** registers checks and extension defaults or assets via app `ready()` hooks (`src/crud_views/apps.py`, `src/crud_views_workflow/apps.py`, `src/crud_views_object_detail/apps.py`).
- **Template integration** renders view components, formset fragments and asset/config projections (`src/crud_views/templatetags/crud_views.py`, `src/crud_views/templatetags/crud_views_formsets.py`).
- **Management commands** export configuration, observe actual access or inspect assets (`src/crud_views/management/commands/cv_manage_view.py`, `src/crud_views/management/commands/cv_access.py`, `src/crud_views/management/commands/cv_assets.py`).

## Architectural Constraints

- **Registration and threading** Register unique ViewSet names and view keys before accessing cached routes. The registry uses a lock for registration and snapshots. Request hooks are synchronous (`src/crud_views/lib/viewset/__init__.py`, `src/crud_views/checks.py`).
- **Shared state and imports** Settings, assets, icons and class defaults are process-level configuration. Keep `src/crud_views/lib/resource.py` independent of ViewSet imports, including submodules that trigger package initialization. Parent lookup uses a local import (`src/crud_views/lib/settings.py`, `src/crud_views/lib/assets.py`, `src/crud_views/lib/icons.py`, `src/crud_views/lib/button_classes.py`, `src/crud_views/lib/viewset/parentviewset.py`).
- **Database scope** Nested ORM reads, auth routing and writes enforce the default alias. Top-level writes use Django routing (`src/crud_views/lib/ancestor_db.py`, `src/crud_views/lib/view/base.py`). Put django-fsm-2's `ConcurrentTransitionMixin` first on workflow models that opt into guarded saves and defer irreversible effects to commit (`examples/bootstrap5/workflow/models.py`, `docs/reference/workflow_view.md`).
- **Presentation boundaries** Use `cv_extends` for the host shell. Put same-name theme overrides ahead of `crud_views` in app template loading order. Check the stability inventory for public extension points and provisional leaves such as the disabled child template context (`docs/reference/theme.md`, `docs/reference/templates.md`, `docs/development/stability.md`).

## Anti-Patterns

### Treating link visibility as a request gate

Visible actions and columns use already-known rows and hook decisions. Use `cv_check_request()` for project rules on direct requests. Share the underlying predicate with link hooks when both need the same rule (`docs/reference/permissions_and_access.md`). For example, a checked column can offer a link without proving that the destination will find a row inside its own scoped queryset (`src/crud_views/lib/link_access.py`, `src/crud_views/lib/ancestors.py`, `src/crud_views/lib/view/base.py`).

### Placing a cooperative mixin after a terminating method

`ListViewTableMixin.get_table_kwargs` returns `{"view": self}` directly. Put `BulkSelectionMixin` before it so the selection config reaches the table (`src/crud_views/lib/views/mixins.py`, `src/crud_views/lib/bulk/__init__.py`).

## Error Handling

- Configuration checks carry identifiers and source context. Invalid ancestor structures raise `ImproperlyConfigured`; missing or wrong-parent rows raise `Http404`. Registry strictness uses `cv_raise` (`src/crud_views/checks.py`, `src/crud_views/lib/check.py`, `src/crud_views/lib/ancestors.py`, `src/crud_views/lib/exceptions.py`).
- Missing registered detail destinations leave the cell value unlinked. Django reversal errors and access-hook errors propagate. An unrouted child key raises `NoReverseMatch`; a reversible child route without a registered destination raises `ViewSetKeyFoundError` when checked (`src/crud_views/lib/table/columns.py`, `docs/reference/list_view.md`).
- Forms redisplay validation failures. Deletion and workflow own operation-specific refusals, and programmatic `run_transition()` exposes engine refusals as Django `ValidationError` (`src/crud_views/lib/views/mixins.py`, `src/crud_views/lib/deletion.py`, `src/crud_views_workflow/lib/execution.py`).

## Cross-Cutting Concerns

- **Authentication and authorization** Host middleware and backends supply the actor. Core models and Guardian use their own permission paths, with ancestor policy and action state applied at the corresponding request boundary (`tests/test1/conftest.py`, `src/crud_views/lib/view/base.py`, `src/crud_views_guardian/lib/permissions.py`).
- **Validation** Pydantic handles declarations, Django system checks validate composition, and forms and formsets validate submitted values (`src/crud_views/lib/settings.py`, `src/crud_views/checks.py`, `src/crud_views/lib/formsets/mixins.py`). Fragment endpoints follow host access checks (`tests/test1/test_fragment_authorization.py`).
- **Logging and i18n** Use access traces for observed decisions. Keep declaration labels lazy until presenting them and keep catalogs with the owning app (`src/crud_views/lib/access_trace.py`, `src/crud_views/lib/lazy.py`, `src/crud_views/locale/`, `docs/development/i18n.md`).

---

*Architecture analysis: 2026-12-26*
