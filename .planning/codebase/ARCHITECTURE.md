---
last_mapped_commit: d7ccbe432b8f85a12713c7d02024cd793a77759d
last_mapped_at: 2026-12-21
---
<!-- refreshed: 2026-12-21 -->
# Architecture

**Analysis Date:** 2026-12-21

## System Overview

```text
Consuming Django project / examples/bootstrap5/project/urls.py
       │ imports declarations and includes ViewSet.urlpatterns
       ▼
ViewSet registry                         CrudViewMetaClass
src/crud_views/lib/viewset/__init__.py ◄── src/crud_views/lib/view/meta.py
       │ as_view() / re_path()                    │ registers cv_viewset + cv_key
       ▼                                         ▼
Concrete Django CBVs + cooperative mixins: src/crud_views/lib/views/
       │ dispatch → ancestor guard → local permission/action gate
       ▼
ORM queryset / form processing / optional Resource provider
src/crud_views/lib/ancestors.py | views/mixins.py | resource.py
       │
       ▼
Templates and template tags → asset/config projection → browser adapters
src/crud_views/templates/ | templatetags/ | static/crud_views/js/
       │
       ▼
Host application's base template, database, auth backends and UI library
examples/bootstrap5/project/templates/project/crud_views.html
```

## Component Responsibilities

| Component | Responsibility | File |
|-----------|----------------|------|
| ViewSet | Model/resource metadata, registration, URL generation, view lookup and permission map | `src/crud_views/lib/viewset/__init__.py` |
| ParentViewSet | Named parent edge, relation attribute and URL argument names | `src/crud_views/lib/viewset/parentviewset.py` |
| CrudViewMetaClass | Register explicitly attached view classes and inherit the ViewSet model | `src/crud_views/lib/view/meta.py` |
| CrudView | Shared dispatch, object lookup, navigation, presentation configuration and write hooks | `src/crud_views/lib/view/base.py` |
| Ancestor engine | Validate/walk ancestry, resolve parents, authorize gates and scope child objects | `src/crud_views/lib/ancestors.py` |
| Database boundary | Enforce default-database boundary for nested ORM requests | `src/crud_views/lib/ancestor_db.py` |
| Permission mixin | Django model permission and action-enabled checks | `src/crud_views/lib/view/base.py` |
| Form pipeline | Validate, run transactional write hooks, schedule commit callback and redirect | `src/crud_views/lib/views/mixins.py` |
| Workflow engine | Validate transition availability, apply model rules and persist the state and audit row on one database alias | `src/crud_views_workflow/lib/execution.py` |
| Formsets | Nested forms, authorized fragments, validation and persistence | `src/crud_views/lib/formsets/mixins.py`, `src/crud_views/lib/formsets/formsets.py` |
| Conditional forms | Server-side visibility, cleaning and required-value policy | `src/crud_views/lib/conditional/group.py`, `src/crud_views/lib/conditional/queryset.py` |
| Link checker | Bounded target-access decision with supplied known ancestors | `src/crud_views/lib/link_access.py` |
| Manage diagnostics | Collect configuration/check/access information and export typed reports | `src/crud_views/lib/views/manage.py`, `src/crud_views/lib/manage_report.py` |
| Browser layer | Incremental DOM behavior through replaceable UI adapters | `src/crud_views/static/crud_views/js/adapters.js`, `src/crud_views/static/crud_views/js/viewset.js` |

## Pattern Overview

**Overall:** Reusable Django CBV library with import-time registration, declarative Pydantic configuration and mixin composition.

**Key Characteristics:**
- Declare a `ViewSet`, then concrete classes with `cv_viewset = cv_author`; class creation registers each `cv_key`. Follow `examples/bootstrap5/library/views.py`.
- Compose focused mixins before the concrete core CBV. Table/filter mixins precede `ListViewPermissionRequired` in `examples/bootstrap5/library/views.py`.
- Views authorize requests; navigation consumes access decisions. Keep `src/crud_views/lib/link_access.py` distinct from request authorization in `src/crud_views/lib/ancestors.py`.
- Keep optional capabilities inside their owning app. `src/crud_views_experimental/apps.py` owns experimental navigation startup integration.
- Apply the maintainability constraint from `CLAUDE.md`: prefer bounded, explainable, opt-in additions and preserve proven paths without a demonstrated defect.

## Layers

**Application declarations and routing:**
- Purpose: Bind library capabilities to application models, forms, tables and URLs.
- Location: `examples/bootstrap5/library/views.py`, `examples/bootstrap5/library/urls.py`.
- Contains: ViewSets, form/table/filter classes and concrete view subclasses.
- Depends on: Public exports from `src/crud_views/lib/views/__init__.py`, `src/crud_views/lib/crispy/__init__.py` and extension apps.
- Used by: The host URLconf in `examples/bootstrap5/project/urls.py`.

**Registry and configuration:**
- Purpose: Resolve named ViewSets, parent declarations, settings and route metadata.
- Location: `src/crud_views/lib/viewset/`, `src/crud_views/lib/settings.py`.
- Contains: Pydantic configuration, registry, permission-map lookup and cached URL patterns.
- Depends on: Django model metadata, permissions, URL machinery and shared helpers.
- Used by: Views, template tags, checks, navigation and management commands.

**Request and persistence:**
- Purpose: Authorize requests and execute Django generic-view operations.
- Location: `src/crud_views/lib/view/base.py`, `src/crud_views/lib/views/`, `src/crud_views/lib/ancestors.py`.
- Contains: Dispatch gates, scoped reads, transactional writes and form hooks.
- Depends on: Django CBVs, ORM, auth, crispy forms, tables2 and django-filter.
- Used by: Concrete host classes and optional provider-specific subclasses.

**Presentation and browser integration:**
- Purpose: Project configuration into replaceable templates and progressively enhanced DOM behavior.
- Location: `src/crud_views/templates/crud_views/`, `src/crud_views/templatetags/`, `src/crud_views/static/crud_views/`.
- Contains: Page/content/leaf templates, inclusion tags, button projections, CSS and JavaScript.
- Depends on: Resolved context, settings and asset/class/icon registrations.
- Used by: Host base templates and theme apps; see `docs/reference/theme.md`.

## Data Flow

### Primary Request Path

1. Import model-specific declarations, construct the ViewSet and register its classes (`examples/bootstrap5/library/views.py`, `src/crud_views/lib/view/meta.py:15`).
2. Read `ViewSet.urlpatterns` after declarations load to generate regex paths and `view_class.as_view()` callbacks (`src/crud_views/lib/viewset/__init__.py:447`).
3. Dispatch through the ancestor guard; permission-required views run ancestry before Django's local permission dispatch (`src/crud_views/lib/view/base.py:343`, `src/crud_views/lib/view/base.py:1263`).
4. Build ORM reads from the model's `_default_manager`, apply all URL ancestor PK filters for nested ViewSets, then apply configured ordering. Ancestor lookup calls each ancestor's own ViewSet queryset, and nested child lookups and list contexts reapply relationship scoping (`src/crud_views/lib/viewset/__init__.py:335`, `src/crud_views/lib/ancestors.py:447`, `src/crud_views/lib/view/base.py:293`, `src/crud_views/lib/view/base.py:319`).
5. Add `cv_extends`, compute action/context data, and render page/content templates (`src/crud_views/lib/view/base.py:319`, `src/crud_views/templates/crud_views/view_create.html:1`).

### Valid Form POST

1. Resolve the current object when required, build form/formset context, check nested write routing and invoke `cv_post_hook` (`src/crud_views/lib/views/mixins.py`).
2. Validate through `cv_form_is_valid`; cooperative formset/conditional mixins contribute their checks (`src/crud_views/lib/formsets/mixins.py`, `src/crud_views/lib/conditional/group.py`).
3. Run `cv_form_valid` and `cv_form_valid_hook` inside `cv_get_atomic`; register `cv_on_commit` on the same database alias (`src/crud_views/lib/views/mixins.py`, `src/crud_views/lib/view/base.py`).
4. Return a normal success redirect, or modal `204` with `X-CV-Redirect`; invalid modal forms return `422` content (`src/crud_views/lib/views/mixins.py`).

### Workflow Transition POST

1. `WorkflowView.post()` reads the scoped object, checks nested routing and validates a form based on the actor's current choices. Select the workflow write alias once for the view's processing, transition engine and commit callback (`src/crud_views_workflow/lib/views.py`).
2. The transition engine checks availability, business rules and the comment policy inside an atomic block. It executes the transition method, saves the object and writes `WorkflowInfo` on the selected alias (`src/crud_views_workflow/lib/execution.py`, `src/crud_views_workflow/models.py`).
3. If the engine's object save raises `ConcurrentTransition`, the engine raises a refusal with field `transition` and code `concurrent_transition`. After rollback, the view rereads the object through its scoped queryset on the write alias and rebuilds the choices on the bound form. Terminal states still show the error through `src/crud_views_workflow/templates/crud_views_workflow/transition_conflict.html` (`src/crud_views_workflow/lib/execution.py`, `src/crud_views_workflow/lib/views.py`, `src/crud_views_workflow/lib/forms.py`).

### Startup Checks

1. Core `AppConfig.ready()` imports `crud_views.checks` (`src/crud_views/apps.py`).
2. Complete configured URL imports before taking registry snapshots, then collect settings/ViewSet/view checks and declaration-only ancestry/permission checks (`src/crud_views/checks.py`).
3. Extensions register their own checks: Guardian composition/bulk, workflow declarations and experimental navigation (`src/crud_views_guardian/checks.py`, `src/crud_views_workflow/checks.py`, `src/crud_views_experimental/apps.py`).

**State Management:**
- ViewSet declarations and settings are process-level; request state belongs on view instances (`src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/settings.py`, `src/crud_views/lib/view/base.py`).
- List/filter state and cancel navigation use sessions/query parameters and signed cancel payloads (`src/crud_views/lib/session.py`, `src/crud_views/lib/view/cancel.py`).
- Access observation uses `ContextVar` and records existing decisions without replacing gates (`src/crud_views/lib/access_trace.py`).

## Key Abstractions

**ViewSet / CrudView:**
- Purpose: Separate shared collection metadata/routing from individual endpoint behavior.
- Examples: `src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/views/create.py`.
- Pattern: Pydantic registry plus metaclass registration; `CrudView` is a mixin, not an independently usable Django view.

**Parent edge and ancestor policy:**
- Purpose: Describe parent relations separately from selected ancestor permission gates.
- Examples: `src/crud_views/lib/viewset/parentviewset.py`, `src/crud_views/lib/ancestor_policy.py`, `src/crud_views/lib/ancestors.py`.
- Pattern: Bounded ancestor walk, request-local resolved state, scoped child reads and explicit custom-endpoint requirements.

**ORM queryset and Guardian scope:**
- Purpose: Keep shared row visibility in the ViewSet queryset and endpoint-specific refinements in the view queryset (`src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/view/base.py`).
- Pattern: Filter `super().get_queryset(...)` to narrow rows. A ViewSet override also affects ancestor lookup and bulk destination scope. Guardian variants add their permission scope, and `GuardianViewSet.get_objects_for_user()` uses `_default_manager.all()` when no queryset is supplied. Pass a queryset explicitly to retain caller-defined filters and ordering (`src/crud_views_guardian/lib/mixins.py`, `src/crud_views_guardian/lib/viewset.py`, `docs/reference/querysets.md`).

**Resource:**
- Purpose: Render non-ORM rows through list/detail/custom action paths.
- Examples: `src/crud_views/lib/resource.py`, `tests/test1/test_resource.py`.
- Pattern: Pydantic rows with minimal `_meta`, provider hooks and `ResourceViewMixin` first in the MRO. Resources are nesting leaves; model Create/Update/Delete views are unsupported.

**Action projection:**
- Purpose: Convert target access, state, labels, variants and icons into rendering data.
- Examples: `src/crud_views/lib/view/buttons.py`, `src/crud_views/lib/view/button_data.py`, `src/crud_views/lib/view/action_menu.py`.
- Pattern: Resolve in Python, render through theme leaf templates; hiding/disabling an action does not authorize requests.
- Keep semantic variants separate from visual emphasis: `src/crud_views/lib/button_classes.py` resolves `location:slot[:mode]` through defaults, theme registrations and project settings. Stock card actions use primary or secondary outlines, including the menu toggle; retain `primary` for the lead Details action rather than changing its variant to obtain an unfilled button (`docs/reference/buttons.md`).
- Follow the Presentation-tier emphasis guidance in `docs/reference/buttons.md`: repeated list/card actions are unfilled at rest, with at most one primary action per container; native Bootstrap interaction states may fill outlines. Page-level controls may be filled, and stock bulk actions deliberately are. This guidance has no system-check enforcement; rendered-card coverage lives in `tests/test1/test_card.py`.

**Optional provider apps:**
- Rich details: `src/crud_views_object_detail/lib/mixins.py` resolves property/group configuration; layouts live under `src/crud_views_object_detail/templates/crud_views_object_detail/layouts/`.
- Workflow: `src/crud_views_workflow/lib/views.py`, `src/crud_views_workflow/lib/execution.py` and `src/crud_views_workflow/models.py` own transitions and audit history.
- Polymorphic: `src/crud_views_polymorphic/lib/create_select.py` and `src/crud_views_polymorphic/lib/create.py` own type selection and mapped forms.
- Guardian: `src/crud_views_guardian/lib/viewset.py`, `src/crud_views_guardian/lib/mixins.py` and `src/crud_views_guardian/lib/ancestors.py` own object permissions/provider behavior.
- Experimental navigation: `src/crud_views_experimental/navigation/__init__.py` defines declarations/retained results; `_resolver.py` and `_integration.py` own resolution and opt-in integration.

## Entry Points

**Consumer URLconf:**
- Location: `examples/bootstrap5/library/urls.py`, `tests/test1/project/urls.py`.
- Triggers: Django URL resolution and system-check readiness imports.
- Responsibilities: Import declarations and include generated ViewSet routes.

**Django app startup:**
- Location: `src/crud_views/apps.py`, extension `apps.py` files.
- Triggers: `django.setup()` / installed-app population.
- Responsibilities: Register checks, extension class defaults and object-detail assets.

**Template integration:**
- Location: `src/crud_views/templatetags/crud_views.py`, `src/crud_views/templatetags/crud_views_formsets.py`.
- Triggers: Host/template loading and rendering tags.
- Responsibilities: Render actions/navigation/forms, configuration and registered assets.

**Management commands:**
- Location: `src/crud_views/management/commands/cv_manage_view.py`, `src/crud_views/management/commands/cv_access.py`, `src/crud_views/management/commands/cv_assets.py`.
- Triggers: Host `manage.py` CLI.
- Responsibilities: Export diagnostics, observe access and inspect asset delivery.

## Architectural Constraints

- **Product boundary:** Declare each view, table and form in the host app; pages render server-side HTML inside the host's base template and site navigation remains host-owned. The opt-in experimental navigation helper is explicitly separate (`README.md`, `docs/index.md`, `docs/reference/templates.md`).
- **Showcase boundary:** `examples/bootstrap5/theming/views.py::ThemeIndexView` is a public `TemplateView` with its own breadcrumb and documentation links, not a ViewSet. Its template stays inside the Bootstrap shell and renders local screenshots of downstream CoreUI/Tabler applications; it does not activate either theme (`examples/bootstrap5/theming/templates/theming/index.html`, `examples/bootstrap5/project/features.py`).
- **Threading:** ViewSet registration uses `_REGISTRY_LOCK`; registry readers snapshot under that lock. Views use synchronous Django request hooks (`src/crud_views/lib/viewset/__init__.py`, `src/crud_views/checks.py`).
- **Global state:** Treat settings and theme registrations as startup-owned. Registries live in `src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/assets.py`, `src/crud_views/lib/icons.py`, `src/crud_views/lib/button_classes.py`; namespace/prefix/label floors live in `src/crud_views/lib/js_config.py`, `src/crud_views/lib/data_prefix.py`, `src/crud_views/lib/view/label_mode.py`.
- **Import boundaries:** Keep `src/crud_views/lib/resource.py` independent of the ViewSet package, including `viewset.path_regs`; importing a submodule executes the package initializer and creates a cycle. `ParentViewSet.viewset` uses a local import in `src/crud_views/lib/viewset/parentviewset.py`.
- **Registration order:** Declare every endpoint before first reading cached `urlpatterns`; register globally unique ViewSet names and unique view keys (`src/crud_views/lib/viewset/__init__.py`).
- **Database scope:** Nested ORM/auth/write paths enforce `default`; top-level writes use Django routers (`src/crud_views/lib/ancestor_db.py`, `src/crud_views/lib/view/base.py`).
- **Workflow concurrency:** Put django-fsm-2's `ConcurrentTransitionMixin` first in the model's bases to opt in to guarded saves. Keep irreversible side effects out of the transition's transaction and defer them until commit (`examples/bootstrap5/workflow/models.py`, `src/crud_views_workflow/lib/execution.py`, `docs/reference/workflow_view.md`).
- **Theme ownership:** Use same-name template overrides before `crud_views` in `INSTALLED_APPS`; base-template selection is a separate `cv_extends` mechanism (`docs/reference/theme.md`, `src/crud_views/lib/view/base.py`).
- **Public surfaces:** Stable registrations, class/icon keys, CSS token fallback behavior and documented browser contracts have canonical inventories; private producers and provisional leaf projections do not inherit that tier (`docs/development/stability.md`, `docs/reference/buttons.md`, `docs/reference/javascript.md`).
- **Experimental boundary:** Core installation does not enable navigation integration; explicitly install `crud_views_experimental` (`src/crud_views_experimental/apps.py`, `docs/experimental/navigation.md`).

## Anti-Patterns

### Mixing endpoint gates and link visibility

**What happens:** Buttons resolve access through class-level helpers, while permission-required dispatch also resolves request ancestry and action state (`src/crud_views/lib/view/base.py`).
**Why it's wrong:** Treating a visible link or link-access outcome as request admission bypasses context owned by request guards.
**Do this instead:** Keep protected endpoints on the shipped permission/provider classes and use `check_link_access` only for documented navigation decisions (`src/crud_views/lib/link_access.py`, `src/crud_views_guardian/lib/views.py`).

### Ignoring cooperative mixin ordering

**What happens:** Some concrete integration methods terminate a hook chain; `ListViewTableMixin.get_table_kwargs` does not call `super()` (`src/crud_views/lib/views/mixins.py`).
**Why it's wrong:** Placing `BulkSelectionMixin` after that mixin prevents selection configuration from running.
**Do this instead:** Put selection/customizing mixins before the owning core integration, following `src/crud_views/lib/bulk/__init__.py` and compositions in `examples/bootstrap5/library/views.py`.

## Error Handling

**Strategy:** Distinguish invalid declarations, missing targets, denied access and form failures at their owning boundaries.

**Patterns:**
- Use structured startup checks for invalid settings, metadata and unsupported compositions (`src/crud_views/lib/check.py`, `src/crud_views/checks.py`).
- Registry/key errors use explicit exceptions and `cv_raise`; strictness is centralized (`src/crud_views/lib/exceptions.py`).
- Missing/wrong-parent objects raise `Http404`; invalid structural declarations raise `ImproperlyConfigured` (`src/crud_views/lib/view/base.py`, `src/crud_views/lib/ancestors.py`).
- Form validation rerenders errors; deletion/workflow modules own operation-specific refusals (`src/crud_views/lib/deletion.py`, `src/crud_views_workflow/lib/execution.py`).
- `run_transition()` exposes engine refusals as Django `ValidationError`. Let conflicts outside the engine's object save propagate through the normal error path (`src/crud_views_workflow/lib/execution.py`, `tests/test1/test_workflow_concurrency.py`).

## Cross-Cutting Concerns

**Logging:** Context-local access traces observe real decisions; navigation diagnostics and label warnings have dedicated owners (`src/crud_views/lib/access_trace.py`, `src/crud_views_experimental/navigation/_diagnostics.py`, `src/crud_views/lib/view/label_mode.py`).
**Validation:** Pydantic validates declarations, system checks validate composition, and forms/formsets enforce submitted data (`src/crud_views/lib/viewset/__init__.py`, `src/crud_views/checks.py`, `src/crud_views/lib/formsets/mixins.py`).
**Authentication:** Host Django middleware/backends supply actors; core and Guardian view mixins apply their respective gates (`tests/test1/conftest.py`, `src/crud_views/lib/view/base.py`, `src/crud_views_guardian/lib/permissions.py`).
**Internationalization:** Keep lazy declaration labels separate from render-time evaluation; per-app catalogs live under `src/crud_views/locale/` and extension `locale/` directories (`src/crud_views/lib/viewset/__init__.py`, `src/crud_views_workflow/apps.py`).

---

*Architecture analysis: 2026-12-21*
