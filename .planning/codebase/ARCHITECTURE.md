---
last_mapped_commit: 1013392c16a752a5db52e84dba7a9d79768696ef
last_mapped_at: 2026-12-01
---
<!-- refreshed: 2026-12-01 -->
# Architecture

**Analysis Date:** 2026-12-01

## System Overview

```text
Consuming Django project / application declarations
  examples/bootstrap5/project/urls.py
  examples/bootstrap5/navigation_demo/views.py
                    |
ViewSet registry -> CrudViewMetaClass -> generated URL patterns
  src/crud_views/lib/viewset/__init__.py
  src/crud_views/lib/view/meta.py
                    |
Cooperative Django CBVs / authorization / data adapters
  src/crud_views/lib/view/base.py
  src/crud_views/lib/ancestors.py
  src/crud_views/lib/views/
                    |
Forms / tables / detail grids / optional navigation
  src/crud_views/lib/crispy/
  src/crud_views_object_detail/lib/
  src/crud_views_experimental/navigation/
                    |
Django templates -> Bootstrap 5 UI -> progressive JavaScript
  src/crud_views/templates/crud_views/
  src/crud_views/static/crud_views/
```

## Component Responsibilities

| Component | Responsibility | File |
|-----------|----------------|------|
| ViewSet | Validated model/resource configuration, registration, sibling lookup and routing | `src/crud_views/lib/viewset/__init__.py` |
| ParentViewSet | Named parent edge, relation attribute and URL argument configuration | `src/crud_views/lib/viewset/parentviewset.py` |
| CrudViewMetaClass | Register attached view classes and inherit the ViewSet model | `src/crud_views/lib/view/meta.py` |
| CrudView | Shared dispatch, queries, object lookup, templates, actions and navigation URLs | `src/crud_views/lib/view/base.py` |
| Ancestor guard | Validate ancestry, resolve parents, apply gates and enforce membership | `src/crud_views/lib/ancestors.py` |
| Link access | Evaluate a selected endpoint using supplied objects and ancestor evidence | `src/crud_views/lib/link_access.py` |
| Form processing | Ordered validation, transactional writes and commit callbacks | `src/crud_views/lib/views/mixins.py` |
| Nested editors | Build form trees and validate fragment requests | `src/crud_views/lib/formsets/mixins.py` |
| Conditional forms | Enforce server-side field conditions and prepare browser configuration | `src/crud_views/lib/conditional/group.py` |
| Bulk actions | Selection, eligibility review, confirmation and guarded execution | `src/crud_views/lib/bulk/__init__.py` |
| Presentation | Template tags, normalized actions, button classes and assets | `src/crud_views/templatetags/crud_views.py`, `src/crud_views/lib/view/action_menu.py`, `src/crud_views/lib/assets.py` |
| Manage introspection | Configuration provenance, inspection and optional access traces | `src/crud_views/lib/views/manage.py`, `src/crud_views/lib/manage_report.py` |
| Owner section navigation | Lazy owner identity and permission-filtered section links | `src/crud_views/lib/navbar.py` |
| Experimental navigation | Explicit trees, permission filtering, retained results and rendering | `src/crud_views_experimental/navigation/__init__.py` |

## Pattern Overview

**Overall:** Registry-backed, mixin-composed Django class-based views; application models and declarations belong to the consuming project.

**Key Characteristics:**
- Construct a Pydantic ViewSet, then attach concrete subclasses with `cv_viewset`; registration occurs at class definition in `src/crud_views/lib/view/meta.py`.
- Include `viewset.urlpatterns` in the host URLconf; routes combine ancestor prefixes/PKs, prefix, optional object PK, view path and contributed suffix in `src/crud_views/lib/viewset/__init__.py`.
- Compose optional behavior through cooperative mixins before the concrete view; examples are in `examples/bootstrap5/navigation_demo/views.py`.
- Six Django apps share one distribution: `src/crud_views/`, `src/crud_views_object_detail/`, `src/crud_views_workflow/`, `src/crud_views_polymorphic/`, `src/crud_views_guardian/`, and `src/crud_views_experimental/`; wheel membership is explicit in `pyproject.toml`.
- Install `crud_views_experimental` explicitly to activate its navigation checks, template tags, template discovery, static discovery and app-provided button-class defaults (`src/crud_views_experimental/apps.py`). Its package ships with the distribution; installing the core app alone does not activate this integration.
- Follow the developer-maintainability constraint in `CLAUDE.md`: use bounded, explainable, opt-in additions and preserve established paths without a concrete reason to alter them.

## Layers

**Application declarations:**
- Purpose: Own business models, query scope, form layouts, ViewSets and concrete endpoints.
- Location: `examples/bootstrap5/`; fixture counterpart `tests/test1/app/`.
- Contains: Models, forms, views, URLconfs, provider callbacks and template overrides.
- Depends on: Public view, ViewSet and extension APIs under `src/`.
- Used by: The host Django project's URLconf and installed-app registry.

**Registry and endpoint framework:**
- Purpose: Turn declarations into related endpoints and enforce their request lifecycle.
- Location: `src/crud_views/lib/viewset/`, `src/crud_views/lib/view/`, `src/crud_views/lib/views/`.
- Contains: Pydantic configuration, registration, generic CBVs and lifecycle mixins.
- Depends on: Django, Pydantic, settings, ancestor policy and presentation helpers.
- Used by: Concrete CRUD endpoints and extension views.

**Authorization and data boundary:**
- Purpose: Separate endpoint authorization, ancestor checks, membership and link visibility.
- Location: `src/crud_views/lib/ancestors.py`, `src/crud_views/lib/ancestor_db.py`, `src/crud_views/lib/link_access.py`.
- Contains: Request guard, nested queryset constraints, explicit link access and trace instrumentation.
- Depends on: ViewSet declarations, Django authentication/ORM, optional Guardian provider.
- Used by: Base dispatch/object lookup, permission variants, action rendering and navigation.

**Optional adapters:**
- Purpose: Add object permissions, state transitions, subtype forms and structured detail displays.
- Location: `src/crud_views_guardian/lib/`, `src/crud_views_workflow/lib/`, `src/crud_views_polymorphic/lib/`, `src/crud_views_object_detail/lib/`.
- Contains: Specialized views, permission providers, property resolvers and workflow execution.
- Depends on: Core views plus the relevant Django integration.
- Used by: Explicitly selected application view classes.

**Experimental navigation app:**
- Purpose: Provide explicitly requested trees without coupling the core app to experimental discovery.
- Location: `src/crud_views_experimental/`.
- Contains: Settings-safe declarations, private resolver/integration modules, its own AppConfig, tag library, namespaced templates and static resources.
- Depends on: Core link access/ViewSet APIs at resolution time; application providers for data selection.
- Used by: Explicitly opted-in projects such as `examples/bootstrap5/project/settings.py` and `examples/bootstrap5/navigation_demo/views.py`.
- Activation: `src/crud_views_experimental/apps.py` registers experimental checks; `src/crud_views/apps.py` imports core checks only.

**Rendering and browser behavior:**
- Purpose: Convert endpoint state to Bootstrap 5 UI and enhance forms/actions.
- Location: `src/crud_views/templates/crud_views/`, `src/crud_views/templatetags/`, `src/crud_views/static/crud_views/`.
- Contains: Full-page/content templates, snippets, tags, CSS and JavaScript.
- Depends on: Prepared view/form/table contexts and `src/crud_views/lib/settings.py`.
- Used by: Template responses, modal responses and host templates.

## Data Flow

### Primary Request Path

1. Construct/register a ViewSet; detect PK type and create its automatic manage view (`src/crud_views/lib/viewset/__init__.py:183`).
2. Define views with explicit `cv_viewset`; register `cv_key` and supply the model (`src/crud_views/lib/view/meta.py:15`).
3. Include cached generated routes exposing each class through `as_view()` (`src/crud_views/lib/viewset/__init__.py:435`).
4. Dispatch consumes cancel restoration and runs the ancestor guard; permission variants cooperate with Django's permission mixin (`src/crud_views/lib/view/base.py:331`, `src/crud_views/lib/view/base.py:1246`).
5. Query through the ViewSet, check nested database boundaries and verify immediate-parent membership (`src/crud_views/lib/view/base.py:281`, `src/crud_views/lib/view/base.py:284`).
6. Scope list context, select the host base template and render templates/tags (`src/crud_views/lib/view/base.py:307`, `src/crud_views/templatetags/crud_views.py`).

### Form POST and Commit

1. Resolve the object when required, build context and check nested write boundaries before hooks (`src/crud_views/lib/views/mixins.py:33`).
2. Run `cv_post_hook()` and cooperative `cv_form_is_valid()`; formset mixins extend validation (`src/crud_views/lib/views/mixins.py`, `src/crud_views/lib/formsets/mixins.py`).
3. Run `cv_form_valid()` and `cv_form_valid_hook()` inside `cv_get_atomic()`; schedule `cv_on_commit()` on the selected database alias (`src/crud_views/lib/views/mixins.py:53`).
4. Return a normal success redirect, or modal 204 with `X-CV-Redirect`; invalid modal forms return 422 (`src/crud_views/lib/views/mixins.py:92`).
5. Preserve delete-specific protection/preview/write handling and workflow execution boundaries (`src/crud_views/lib/views/delete.py`, `src/crud_views_workflow/lib/views.py`).

### Owner Sections and Page Composition

1. Attach `CrudViewNavBarMixin` with an explicit `NavBar(viewset=..., items=[NavItem(...)])`; select object endpoints on the owner or collection endpoints on direct children (`src/crud_views/lib/navbar.py`).
2. Expose one view-instance `SimpleLazyObject` as `cv_navbar`; the template triggers building. Modal requests expose no navbar (`src/crud_views/lib/navbar.py`).
3. Reuse the current object or guarded ancestor, apply link-access checks, reverse declared destinations and mark the active owner key or child section (`src/crud_views/lib/navbar.py`).
4. Render identity and items together with `cv_navbar`, or compose `cv_navbar_identity` and `cv_navbar_items` separately. The tag fragments live in `src/crud_views/templates/crud_views/tags/navbar.html`, `navbar_identity.html`, and `navbar_items.html`.
5. The questionnaire example combines stable owner sections (Detail, Preview, Workflow, History) with an experimental page/question tree. Its owner header uses separate identity/items, while the content card uses `cv_heading` with `level=1`, `size=3` and `cv_heading_icon` (`examples/bootstrap5/navigation_demo/views.py`, `examples/bootstrap5/navigation_demo/templates/navigation_demo/crud_base.html`).
6. Page/question Edit stays attached to the current object and returns to detail. Help uses registered `help` endpoints with `cv_modal=True` and contextual headers, rendering shared `examples/bootstrap5/navigation_demo/templates/navigation_demo/help.html` (`examples/bootstrap5/navigation_demo/views.py`).
7. Preview separately queries saved answers with batched relations and explicit link-access filtering. Workflow/History content is illustrative example data, not a workflow-engine integration or persisted audit feature (`examples/bootstrap5/navigation_demo/views.py`, `examples/bootstrap5/navigation_demo/templates/navigation_demo/workflow.html`, `examples/bootstrap5/navigation_demo/templates/navigation_demo/history.html`).

### Experimental Navigation Resolution and Reuse

1. Enable the experimental app in the host's `INSTALLED_APPS` (`src/crud_views_experimental/apps.py`). Declare Navigation/NavNode records or register a named declaration; public imports/construction are settings-safe (`src/crud_views_experimental/navigation/__init__.py`, `src/crud_views_experimental/navigation/_integration.py`).
2. Resolve explicitly through a declaration, name, mixin method or template tag; merely attaching `cv_navigations` does not build a tree (`src/crud_views_experimental/navigation/_integration.py`, `src/crud_views_experimental/templatetags/crud_views_experimental_navigation.py`).
3. For an owned tree, reuse an already resolved owner/ancestor or require an explicit root; do not load a missing root (`src/crud_views_experimental/navigation/_integration.py`).
4. Run application providers; validate destination shape; call `check_link_access()` for CRUD targets; reverse allowed destinations from explicit coordinates (`src/crud_views_experimental/navigation/_resolver.py`, `src/crud_views_experimental/navigation/_routes.py`).
5. Compute route/object activity, retain allowed descendants according to `hide_denied_branches`, and snapshot plain labels plus strict JSON metadata (`src/crud_views_experimental/navigation/_identity.py`, `src/crud_views_experimental/navigation/_resolver.py`).
6. Reuse one ResolvedNavigation for `to_data()` and multiple `render()` calls; these do not rerun providers or metadata hooks (`src/crud_views_experimental/navigation/__init__.py`, `src/crud_views_experimental/navigation/_render.py`).
7. Tree templates preserve nesting; the top navbar projection flattens deeper dropdown contents with a warning. Rendering adds per-instance DOM IDs without changing export records (`src/crud_views_experimental/navigation/_render.py`).
8. Count build/export/render database executions separately, with bounded latest-operation records and no SQL retention (`src/crud_views_experimental/navigation/_diagnostics.py`).

**State Management:**
- ViewSets live in a process-wide ordered registry; registration and snapshots use a lock (`src/crud_views/lib/viewset/__init__.py`).
- Resolved ancestor state lives on view instances; filter/cancel state uses Django sessions (`src/crud_views/lib/ancestors.py`, `src/crud_views/lib/session.py`, `src/crud_views/lib/view/cancel.py`).
- Owner-section navigation caches its lazy projection only on the current view instance; modal requests omit it (`src/crud_views/lib/navbar.py`).
- Most core settings use a startup singleton; navigation declarations and diagnostics are read at invocation (`src/crud_views/lib/settings.py`, `src/crud_views_experimental/navigation/_integration.py`).
- Navigation results are explicit caller-owned snapshots without automatic request caching or permission-cache invalidation (`src/crud_views_experimental/navigation/__init__.py`, `src/crud_views_experimental/navigation/_diagnostics.py`).

## Key Abstractions

**ViewSet / ParentViewSet:**
- Purpose: Named endpoint families and explicit parent edges.
- Examples: `src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/viewset/parentviewset.py`.
- Pattern: Validated declaration + process registry + generated routes; sibling list lookup can alias an existing card endpoint.

**CrudView and cooperative mixins:**
- Purpose: Add ViewSet awareness to Django generic CBVs.
- Examples: `src/crud_views/lib/view/base.py`, `src/crud_views/lib/views/create.py`, `src/crud_views/lib/crispy/form.py`.
- Pattern: Explicit `cv_` configuration and `super()`-based hooks; class order controls composition.

**Resource:**
- Purpose: Non-ORM table-shaped Pydantic rows with a minimal metadata contract.
- Examples: `src/crud_views/lib/resource.py`, `tests/test1/app/resources.py`.
- Pattern: Add ResourceViewMixin first; retrieve resources through their hooks instead of ViewSet.get_queryset().

**LinkAccess:**
- Purpose: Represent allowed access, permission denial or action-state denial.
- Examples: `src/crud_views/lib/link_access.py`, `examples/bootstrap5/navigation_demo/views.py`.
- Pattern: Supply target, actor, optional object and nearest-first ancestors explicitly; link checks do not replace endpoint dispatch authorization.

**NavBar / NavItem:**
- Purpose: Stable, bounded owner sections with identity and active-state tracking.
- Examples: `src/crud_views/lib/navbar.py`, `examples/bootstrap5/navigation_demo/views.py`.
- Pattern: Declare destinations explicitly; reuse guarded owner objects; render through core tags. This is separate from application-supplied tree providers.

**Navigation / ResolvedNavigation:**
- Purpose: Separate application-owned discovery from reusable display data.
- Examples: `src/crud_views_experimental/navigation/__init__.py`, `examples/bootstrap5/navigation_demo/navigation.py`.
- Pattern: Providers own queryset scope, ordering and batching; the library filters declared destinations and renders retained data.

## Entry Points

**Django URLconf:**
- Location: `examples/bootstrap5/project/urls.py`, `tests/test1/app/urls.py`.
- Triggers: Django URL resolution.
- Responsibilities: Import declarations and include generated ViewSet routes.

**Django startup and checks:**
- Location: `src/crud_views/apps.py`, `src/crud_views/checks.py`, `src/crud_views_guardian/apps.py`, `src/crud_views_workflow/apps.py`, `src/crud_views_experimental/apps.py`.
- Triggers: App population and explicit Django system-check execution.
- Responsibilities: Core/extension AppConfigs register their own checks. Experimental navigation checks run only when its app is installed and inspect declarations without executing application providers.

**Template APIs:**
- Location: `src/crud_views/templatetags/crud_views.py`, `src/crud_views/templatetags/crud_views_formsets.py`, `src/crud_views_experimental/templatetags/crud_views_experimental_navigation.py`.
- Triggers: Template rendering.
- Responsibilities: Render CRUD UI, nested editors, assets and explicitly requested navigation.

**Management commands:**
- Location: `src/crud_views/management/commands/`.
- Triggers: Django management command invocation.
- Responsibilities: ViewSet inspection, manage-group/view reports, access traces and asset inventories; see `cv_manage_view.py`, `cv_access.py` and `cv_assets.py` in that directory.

## Architectural Constraints

- **Threading:** Request handling and providers are synchronous; navigation diagnostics do not attribute async/thread work (`src/crud_views_experimental/navigation/_diagnostics.py`).
- **Global state:** ViewSet/asset registries are lock-protected; navigation has a separate declaration registry; settings are largely startup snapshots (`src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/assets.py`, `src/crud_views_experimental/navigation/_integration.py`, `src/crud_views/lib/settings.py`).
- **Import cycles:** Keep resource.py a leaf: importing any viewset submodule executes its initializer and can reenter Resource initialization (`src/crud_views/lib/resource.py`). Keep operational navigation imports local for settings-safe declarations (`src/crud_views_experimental/navigation/__init__.py`).
- **Nested database support:** Nested ORM reads, writes and parent attachments are constrained to the default database; preserve checks when overriding querysets (`src/crud_views/lib/ancestor_db.py`).
- **Explicit ownership:** Navigation does not discover model relationships, infer objects from request kwargs or impose tenant scope; application providers own selection/batching (`src/crud_views_experimental/navigation/_routes.py`, `examples/bootstrap5/navigation_demo/navigation.py`).
- **Optional app ownership:** Keep experimental code, tags, templates, assets and check registration under `src/crud_views_experimental/`; core startup must not import experimental implementation (`src/crud_views/apps.py`, `src/crud_views_experimental/apps.py`).
- **Opt-in assets:** Include experimental navigation CSS/tree JavaScript explicitly; the example includes navigation CSS in `examples/bootstrap5/project/templates/project/base.html` and tree JavaScript in `examples/bootstrap5/navigation_demo/templates/navigation_demo/crud_base.html` (`src/crud_views_experimental/static/crud_views_experimental/navigation/`).

## Anti-Patterns

### Bypassing Cooperative Authorization and Form Hooks

**What happens:** Overrides of dispatch/get_object/post without cooperation can skip ancestor checks, membership validation or transaction/commit behavior; the contracts are explicit in `src/crud_views/lib/view/base.py` and `src/crud_views/lib/views/mixins.py`.
**Why it's wrong:** Derived endpoints can render or mutate data through paths with different guarantees from their siblings.
**Do this instead:** Extend documented cv_* hooks and call super(); custom POST writes must preserve cv_form_valid_process() and nested-write checks (`src/crud_views/lib/views/mixins.py`).

### Import-Time Evaluation of Application Work

**What happens:** Expanding lazy pipeline sources in settings or resolving navigation during declaration construction runs work without the required context (`src/crud_views/lib/pipeline.py`, `src/crud_views_experimental/navigation/__init__.py`).
**Why it's wrong:** App-registry access can fail, settings can be captured partially, and providers can run without an authorized request/root.
**Do this instead:** Pass cv_sources() lazily, use its before/after composition, and resolve navigation explicitly after authorization (`src/crud_views/lib/pipeline.py`, `src/crud_views_experimental/navigation/_integration.py`).

## Error Handling

**Strategy:** Validate declarations early, then preserve Django request exceptions and responses.

**Patterns:**
- Pydantic validators and cv_raise() reject invalid configuration/registration (`src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/exceptions.py`).
- System checks validate configuration with stable IDs; navigation uses experimental_navigation.E001 through E005 (`src/crud_views/checks.py`, `src/crud_views_experimental/navigation/_integration.py`).
- Missing/wrong-parent objects follow 404 paths; malformed formset fragment inputs raise BadRequest (`src/crud_views/lib/ancestors.py`, `src/crud_views/lib/formsets/mixins.py`).
- Navigation configuration errors gain node context; provider exceptions preserve their type and receive notes (`src/crud_views_experimental/navigation/_resolver.py`).
- Delete refusal returns protected-object feedback; workflow refusal uses validation errors (`src/crud_views/lib/views/delete.py`, `src/crud_views_workflow/lib/execution.py`).

## Cross-Cutting Concerns

**Logging:** Context-local access traces and operation-local navigation counts; navigation uses the crud_views.experimental.navigation logger without installing handlers (`src/crud_views/lib/access_trace.py`, `src/crud_views_experimental/navigation/_diagnostics.py`).
**Validation:** Pydantic declarations, Django checks, forms, conditional rules and formset ancestry validation (`src/crud_views/lib/check.py`, `src/crud_views/lib/conditional/group.py`, `src/crud_views/lib/formsets/mixins.py`).
**Authentication:** Host Django authentication/backends; core permission variants use model permissions, Guardian variants add object-aware access (`src/crud_views/lib/view/base.py`, `src/crud_views_guardian/lib/mixins.py`).
**Presentation policy:** Use centralized button classes, label modes and icons; experimental navigation slots are separate from the stable inventory (`src/crud_views/lib/button_classes.py`, `src/crud_views/lib/view/label_mode.py`, `src/crud_views_experimental/apps.py`).
**Assets:** Register application bundles at app readiness; tags emit core then application assets with optional lazy pipeline integration (`src/crud_views/lib/assets.py`, `src/crud_views/lib/pipeline.py`).

---

*Architecture analysis: 2026-12-01*
