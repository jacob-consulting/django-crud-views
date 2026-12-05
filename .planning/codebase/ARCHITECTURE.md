---
last_mapped_commit: 2f390b547a4b96f95518d50d3b2c92e1a117ee29
last_mapped_at: 2026-12-05
---
<!-- refreshed: 2026-12-05 -->
# Architecture

**Analysis Date:** 2026-12-05

## System Overview

```text
Consumer Django project: models/Resources, ViewSet declarations, URLconf
  Example: examples/bootstrap5/library/views.py and urls.py
                               |
              registration and URL construction
  src/crud_views/lib/viewset/__init__.py
  src/crud_views/lib/view/meta.py
                               |
              synchronous Django class-based views
  src/crud_views/lib/view/base.py + src/crud_views/lib/views/
                /                 |                 \
      ancestor/own gates     form/write hooks     presentation context
      lib/ancestors.py       lib/views/mixins.py   lib/view/buttons.py
                |                 |                 |
         Django ORM/auth     transactions        templates/tags/assets
         or Resource         and extension       src/crud_views/templates/
         providers           integrations        src/crud_views/static/
```

The distribution contains six Django apps under `src/`: `crud_views`, `crud_views_object_detail`, `crud_views_workflow`, `crud_views_polymorphic`, `crud_views_guardian`, and `crud_views_experimental`. It is an embeddable library; the runnable project is `examples/bootstrap5/project/`, not a production server inside the core package.

## Component Responsibilities

| Component | Responsibility | File |
|-----------|----------------|------|
| ViewSet | Validated model/resource configuration, named registry, permission map, view registry, URL patterns | `src/crud_views/lib/viewset/__init__.py` |
| ParentViewSet | Reference a parent registry entry and declare relation/URL coordinates | `src/crud_views/lib/viewset/parentviewset.py` |
| CrudViewMetaClass | Register directly declared `cv_viewset` classes and inherit the ViewSet model | `src/crud_views/lib/view/meta.py` |
| CrudView | Bridge Django CBVs to queries, URLs, context, actions, parent guard, cancel/success navigation, writes | `src/crud_views/lib/view/base.py` |
| AncestorPolicy / ancestor engine | Typed configuration plus ordered actor, relationship and ancestor authorization | `src/crud_views/lib/ancestor_policy.py`, `src/crud_views/lib/ancestors.py` |
| Link decisions | Permission and state outcomes for already supplied target/ancestor objects | `src/crud_views/lib/link_access.py` |
| Concrete views | List/card/detail, create/update/delete, forms, actions, ordering, manage | `src/crud_views/lib/views/__init__.py` |
| Form processing | Shared validation, transactional save hooks, commit callback and response selection | `src/crud_views/lib/views/mixins.py` |
| Formsets / conditional forms | Declarative nested forms, fragment rendering, validation and conditional visibility/querysets | `src/crud_views/lib/formsets/`, `src/crud_views/lib/conditional/` |
| Presentation | Buttons/action groups, breadcrumbs, navbar, tables, templates, icons and assets | `src/crud_views/lib/view/`, `src/crud_views/lib/breadcrumb.py`, `src/crud_views/lib/navbar.py` |
| Resource adapter | Pydantic rows and list/item providers without an ORM model | `src/crud_views/lib/resource.py` |
| Object detail app | Property configuration, resolvers and rich detail presentation | `src/crud_views_object_detail/lib/` |
| Workflow app | FSM transition forms, shared execution and WorkflowInfo audit model | `src/crud_views_workflow/lib/execution.py`, `src/crud_views_workflow/models.py` |
| Polymorphic app | Content-type selector and subtype-specific CRUD forms/views | `src/crud_views_polymorphic/lib/` |
| Guardian app | Object permissions, filtered collections, parent provider and manage integration | `src/crud_views_guardian/lib/viewset.py`, `src/crud_views_guardian/lib/mixins.py` |
| Experimental navigation | Explicit tree declarations, providers, resolution, identity, rendering and diagnostics | `src/crud_views_experimental/navigation/` |
| Checks and diagnostics | Validate declarations; expose manage reports, access traces and commands | `src/crud_views/checks.py`, `src/crud_views/lib/manage_report.py`, `src/crud_views/lib/access_trace.py` |

## Pattern Overview

**Overall:** Metaclass registration and declarative configuration composed with Django class-based views.

**Key Characteristics:**
- Declare a Pydantic `ViewSet`, then assign it directly as `cv_viewset` on each concrete class. Its metaclass registers that class under `cv_key`; duplicate ViewSet names or duplicate registered keys fail (`src/crud_views/lib/view/meta.py`, `src/crud_views/lib/viewset/__init__.py`).
- Compose behavior using cooperative mixins and `super()`, preserving the Django MRO. `CrudView` is a mixin, while `CreateView` also inherits `generic.CreateView` (`src/crud_views/lib/views/create.py`).
- Consumers include `viewset.urlpatterns`; names are `[app:]<viewset-name>-<key>`. Routes combine ancestor prefix/PK pairs, own prefix, optional own PK, view path and a view contribution (`src/crud_views/lib/viewset/__init__.py`).
- Keep model-backed execution, Resource providers, Guardian permission checks and experimental navigation in their existing explicit boundaries (`src/crud_views/lib/resource.py`, `src/crud_views_guardian/lib/`, `src/crud_views_experimental/`).
- Developer maintainability is a hard constraint: prefer bounded, explainable behavior and opt-in extensions, as required by `CLAUDE.md`.

## Layers

**Consumer declarations and URL routing:**
- Purpose: Bind application models or Resources to a collection of named views.
- Location: `src/crud_views/lib/viewset/`; usage in `examples/bootstrap5/library/views.py`, `examples/bootstrap5/library/urls.py`.
- Contains: ViewSet, ParentViewSet, primary-key patterns and generated routes.
- Depends on: Django model metadata, Pydantic validation, concrete view classes.
- Used by: URLconfs, view instances, template/action helpers, system checks.

**Request and authorization:**
- Purpose: Resolve valid ancestry and enforce parent, endpoint and state gates.
- Location: `src/crud_views/lib/view/base.py`, `src/crud_views/lib/ancestors.py`, `src/crud_views/lib/ancestor_db.py`.
- Contains: Dispatch bridges, parent-scoped querysets, object membership validation and write database checks.
- Depends on: Django request/auth/ORM; Guardian supplies an ancestor provider in `src/crud_views_guardian/lib/ancestors.py`.
- Used by: Core and extension CBVs. Presentation link decisions reuse gate components through `src/crud_views/lib/link_access.py`.

**Form execution and persistence:**
- Purpose: Validate inputs, save data and run hooks with transaction boundaries.
- Location: `src/crud_views/lib/views/mixins.py`, `src/crud_views/lib/formsets/`.
- Contains: Shared POST pipeline, nested form saving, specialized delete and bulk execution.
- Depends on: Django forms/transactions and crispy integration in `src/crud_views/lib/crispy/`.
- Used by: Create/update/custom forms, plus specialized paths in `src/crud_views/lib/views/delete.py`, `src/crud_views/lib/bulk/__init__.py`, `src/crud_views_workflow/lib/views.py`.

**Presentation and browser enhancement:**
- Purpose: Render server-owned context as HTML and enhance forms/actions.
- Location: `src/crud_views/templates/crud_views/`, `src/crud_views/templatetags/`, `src/crud_views/static/crud_views/`.
- Contains: Full/content templates, snippets, template tags, browser event handlers and adapters.
- Depends on: Django templates, tables2, crispy Bootstrap 5, icon/button/asset registries.
- Used by: Consumer base templates and concrete CRUD pages; theme hooks live in `src/crud_views/lib/button_classes.py`, `src/crud_views/lib/icons.py`, `src/crud_views/lib/assets.py`.
- Host ownership: The consumer supplies a site base for the HTML document/assets and a CRUD layout for heading/actions/content. Stock views override `cv_content`; the surrounding layout must expose that block in its inheritance chain (`docs/reference/templates.md`, `src/crud_views/templates/crud_views/view_create.html`).
- Layout selection: `cv_extends_template` on the view takes precedence over `ViewSet.extends`, then `CRUD_VIEWS_EXTENDS`. `CrudView.get_context_data()` publishes the selected name as `cv_extends` (`src/crud_views/lib/view/base.py:443`).

**Public contract and reference documentation:**
- Purpose: Define which consumer extension points receive compatibility guarantees.
- Location: `docs/development/stability.md`, `docs/reference/template_tags.md`, `docs/reference/`.
- Contains: Canonical import paths, stable/provisional classifications, documented attributes/hooks, template blocks and tag contracts; unlisted names, dependency imports and private machinery are internal.
- Depends on: Curated package exports and executable documentation checks in `tests/test1/test_stability_doc.py`, `tests/test1/test_public_api_surface.py`, `tests/test1/test_template_tag_catalogue.py`.
- Used by: Application authors and maintainers selecting supported overrides. Stable API breaks require a major release under the 1.0 policy; provisional APIs may change in a minor release with migration guidance, while patch releases preserve compatibility (`docs/development/stability.md`).

## Data Flow

### Primary Request Path

1. A consumer URLconf includes cached generated `ViewSet.urlpatterns`, each calling the registered class's `as_view()` (`src/crud_views/lib/viewset/__init__.py:447`).
2. Dispatch runs the ancestor guard before local permission/object consumption. Top-level requests skip ancestor work (`src/crud_views/lib/view/base.py:343`, `src/crud_views/lib/view/base.py:1263`).
3. For nested requests the engine validates declarations, admits the actor, resolves ancestors outermost first with relationship scoping and applies each selected provider gate. Success stores objects nearest first on the view (`src/crud_views/lib/ancestors.py:536`).
4. A permission-required endpoint checks its own permission and then `cv_action_enabled`; Guardian endpoints use their own actor/object/queryset checks (`src/crud_views/lib/view/base.py:1324`, `src/crud_views_guardian/lib/mixins.py`).
5. Object lookup verifies the reached child's membership in the resolved parent; list context also scopes an ORM collection at consumption, even if a custom queryset omitted the filter (`src/crud_views/lib/view/base.py:296`, `src/crud_views/lib/view/base.py:319`).
6. Django renders the concrete view template with `cv_extends`, action metadata and optional presentation mixins (`src/crud_views/lib/views/list.py`, `src/crud_views/templatetags/crud_views.py`).

### Form POST and Commit

1. Resolve the object when `cv_object` is true, build context and check nested write routes before `cv_post_hook` (`src/crud_views/lib/views/mixins.py:33`).
2. Validate through `cv_form_is_valid`; formset mixins include child form validity (`src/crud_views/lib/views/mixins.py:73`, `src/crud_views/lib/formsets/mixins.py:80`).
3. Run `cv_form_valid` and `cv_form_valid_hook` inside `cv_get_atomic()`; schedule `cv_on_commit(context)` on the selected database alias (`src/crud_views/lib/views/mixins.py:53`).
4. Create saves the form, update supplies its save implementation, and `CreateViewParentMixin` attaches an FK or M2M parent. Specialized delete/workflow/bulk paths add their own validation and transaction handling (`src/crud_views/lib/views/create.py`, `src/crud_views/lib/views/update.py`, `src/crud_views/lib/views/delete.py`, `src/crud_views_workflow/lib/execution.py`, `src/crud_views/lib/bulk/__init__.py`).
5. Return the success redirect, or 204 with `X-CV-Redirect` for modal success. Invalid modal forms return rendered HTML with status 422 (`src/crud_views/lib/views/mixins.py:92`, `src/crud_views/lib/views/mixins.py:108`).

### Link Visibility and Existing Navigation

1. Action contexts, context buttons, breadcrumbs, stable object navbar and related-object links supply the target's own object and known ancestors to the shared private decision functions (`src/crud_views/lib/view/base.py`, `src/crud_views/lib/view/buttons.py`, `src/crud_views/lib/breadcrumb.py`, `src/crud_views/lib/navbar.py`, `src/crud_views/lib/views/delete.py`).
2. Public `check_link_access(target, user, obj=..., known_ancestors=...)` validates an exactly registered target, object compatibility and nearest-first ancestor slots. Missing immediate parents deny nested links; known higher gates run before own permission, then state (`src/crud_views/lib/link_access.py`).
3. `LinkAccess.ALLOWED`, `DENIED_PERMISSION` and `DENIED_STATE` distinguish outcomes; only ALLOWED is truthy. This check neither loads ancestors nor proves membership nor authorizes the eventual request (`src/crud_views/lib/link_access.py`).
4. Stable `CrudViewNavBarMixin` builds an object's own views and direct child collection links; breadcrumbs construct ancestor/container/object segments. These are separate from the experimental tree API (`src/crud_views/lib/navbar.py`, `src/crud_views/lib/breadcrumb.py`).
5. Existing instance URL helpers use the rendering view's explicit object and URL context. Experimental URL reversal has its own explicit coordinates; no general object-derived nested URL helper is exposed by `src/crud_views/lib/link_access.py` or `src/crud_views_experimental/navigation/_routes.py`.

### Opt-in Experimental Navigation

1. Add `crud_views_experimental` to `INSTALLED_APPS` for its checks, templates/tags and theme defaults; declarations themselves are settings-safe dataclasses/records (`src/crud_views_experimental/apps.py`, `src/crud_views_experimental/navigation/__init__.py`).
2. Register a `Navigation`, override a whole named declaration via live `CRUD_VIEWS_NAVS`, or attach local names through `CrudViewNavigationMixin.cv_navigations`. Merely attaching a mapping does not resolve it (`src/crud_views_experimental/navigation/_integration.py`).
3. Explicit resolution obtains a `NavigationContext`; owner-bound attachments reuse the current object or guard-resolved ancestor, requiring an explicit root otherwise. Synchronous item/child providers produce `NavNode` records (`src/crud_views_experimental/navigation/_integration.py`, `src/crud_views_experimental/navigation/_resolver.py`).
4. CRUD nodes pass public `check_link_access` before URL reversal. Reversal uses supplied own/ancestor PKs and explicit kwargs; it does not traverse relationships or borrow request kwargs. Named/literal URL nodes can declare their own Django permission (`src/crud_views_experimental/navigation/_routes.py`).
5. Resolution validates IDs/cycles/destinations and snapshots plain labels and JSON-compatible metadata. Denied parents can retain allowed children as unlinked groups unless `hide_denied_branches` prunes the branch (`src/crud_views_experimental/navigation/_resolver.py`).
6. Reuse the resulting `ResolvedNavigation` for HTML or detached data without rerunning providers. Route/object identity drives active/current-page states; diagnostics optionally measure build/render/data operations (`src/crud_views_experimental/navigation/_identity.py`, `src/crud_views_experimental/navigation/_render.py`, `src/crud_views_experimental/navigation/_diagnostics.py`).

**State Management:**
- Process-wide declarations: ordered ViewSet registry under a registration lock, per-ViewSet view dictionaries, cached URL patterns and nonempty discovered permissions (`src/crud_views/lib/viewset/__init__.py`).
- Startup settings singleton: `crud_views_settings`; some presentation settings and experimental navigation overrides intentionally use call-time settings reads (`src/crud_views/lib/settings.py`, `src/crud_views/lib/view/label_mode.py`, `src/crud_views_experimental/navigation/_integration.py`).
- Request-local state: ancestor objects on the view, Guardian checker reuse on the user, optional ContextVar trace recorder (`src/crud_views/lib/ancestors.py`, `src/crud_views_guardian/lib/permissions.py`, `src/crud_views/lib/access_trace.py`).
- Session state: list filters and navigation/cancel handling use `src/crud_views/lib/session.py`, `src/crud_views/lib/views/mixins.py`, `src/crud_views/lib/view/cancel.py`.
- Navigation results are explicit reusable snapshots; there is no implicit request-wide result cache (`src/crud_views_experimental/navigation/__init__.py`, `src/crud_views_experimental/navigation/_integration.py`).

## Key Abstractions

**Public import boundaries:**
- Import core concrete views from `crud_views.lib.views` and view support types from `crud_views.lib.view`; their export lists live in `src/crud_views/lib/views/__init__.py` and `src/crud_views/lib/view/__init__.py`.
- Supported helper re-exports include stable `RedirectChildView`/`ListViewFilterFormHelper` from `crud_views.lib.views`, stable `FilterContextButton` from `crud_views.lib.view`, and stable `NaturalDayColumn`/`NaturalTimeColumn` from `crud_views.lib.table`. `cv_is_modal_request` is a provisional export from `crud_views.lib.view` (`src/crud_views/lib/views/__init__.py`, `src/crud_views/lib/view/__init__.py`, `src/crud_views/lib/table/__init__.py`, `docs/development/stability.md`).
- Treat the documented policy as the compatibility boundary rather than assuming every reachable submodule name is public. `crud_views.lib.settings.crud_views_settings` is internal; applications configure documented Django settings. The dotted `CRUD_VIEWS_MANAGE_VIEW_CLASS` value `crud_views.lib.views.manage.ManageView` has an explicit compatibility exception, without a general promise for that submodule (`docs/development/stability.md`, `docs/reference/settings.md`).
- Import the provisional deletion flow API from `crud_views.lib.deletion`: `inspect_deletion`, `DeleteInspection`, `RelatedObjects`, `DeletePreviewContribution`, `DeletePreviewBoundary`, `merge_delete_preview`, `execute_deletion`, `NativeDeleteBlocked`. Callers own authorization, database selection, application checks and surrounding transactions; preview completeness does not authorize deletion (`src/crud_views/lib/deletion.py`, `docs/reference/delete_view.md`).
- Import `ViewSet`, `ParentViewSet`, `AncestorPolicy` and `AncestorPermissions` through `crud_views.lib.viewset`; the small policy values are implemented in `src/crud_views/lib/ancestor_policy.py`.
- Import `Resource`/`ResourceViewMixin` from `crud_views.lib.resource`, link decisions from `crud_views.lib.link_access`, bulk behavior from `crud_views.lib.bulk`, and stable navbar types from `crud_views.lib.navbar` (matching paths under `src/`).
- Workflow and object-detail convenience APIs resolve lazily through PEP 562 to preserve model/settings import safety; polymorphic convenience exports are eager (`src/crud_views_workflow/lib/__init__.py`, `src/crud_views_object_detail/lib/__init__.py`, `src/crud_views_polymorphic/lib/__init__.py`).
- Guardian's `lib/__init__.py` does not provide a convenience export set: use `crud_views_guardian.lib.viewset`, `crud_views_guardian.lib.views` and relevant mixin modules (`src/crud_views_guardian/lib/__init__.py`).
- Experimental public declarations and integration methods are exported from `crud_views_experimental.navigation`; underscore modules are implementation details (`src/crud_views_experimental/navigation/__init__.py`).

**Resource:**
- Pydantic rows expose limited Django-like `_meta` and `pk` compatibility. Providers return plain lists; default single-item lookup scans them by string PK (`src/crud_views/lib/resource.py`).
- Place `ResourceViewMixin` first in the MRO; it substitutes provider calls and disables database transactions. A Resource can be a nested leaf with application-owned data scoping, but cannot be an ancestor or use GuardianViewSet (`src/crud_views/lib/resource.py`, `src/crud_views/lib/ancestors.py`, `src/crud_views_guardian/lib/viewset.py`).

**Extension composition:**
- `ObjectDetailView` combines `ObjectDetailMixin` and core DetailView; property definitions and rendering/resolution stay in its app (`src/crud_views_object_detail/lib/views.py`, `src/crud_views_object_detail/lib/config.py`).
- Polymorphic creation selects a content type before choosing the concrete form; `polymorphic_forms` maps model classes to forms (`src/crud_views_polymorphic/lib/create_select.py`, `src/crud_views_polymorphic/lib/utils.py`).
- Workflow's public `run_transition` shares validation/transactional execution with its view and writes `WorkflowInfo`; model transitions use the existing `wf_` convention (`src/crud_views_workflow/lib/execution.py`, `src/crud_views_workflow/lib/mixins.py`, `src/crud_views_workflow/models.py`).

## Entry Points

**Django app setup and checks:**
- Location: `src/crud_views/apps.py`; extension `apps.py` files.
- Triggers: Django app registry startup.
- Responsibilities: Register system checks and extension defaults. Core declaration checks force/inspect URL configuration when registry completeness is needed (`src/crud_views/checks.py`).

**Generated HTTP endpoints:**
- Location: `src/crud_views/lib/viewset/__init__.py`.
- Triggers: Consumer URLconf includes generated patterns.
- Responsibilities: Construct CBV callbacks with own and ancestor regex PK coordinates.

**Template and asset APIs:**
- Location: `src/crud_views/templatetags/crud_views.py`, `src/crud_views/templatetags/crud_views_formsets.py`, `src/crud_views/lib/context_processor.py`.
- Triggers: Consumer templates render tags and configured context processors.
- Responsibilities: Produce context/actions/forms/assets and data attributes consumed by `src/crud_views/static/crud_views/js/`.
- Host templates place `cv_css`, `cv_js`, `cv_config` and `cv_messages` explicitly. Stable layout blocks are `cv_content`, `cv_filter`, `cv_header`, `cv_context`, `cv_paragraph`, `cv_breadcrumb` and `cv_navbar`; follow the two-template recipe in `docs/reference/templates.md` and the tiers in `docs/reference/template_tags.md`.

**Management commands:**
- Location: `src/crud_views/management/commands/`.
- Triggers: Consumer `manage.py`.
- Responsibilities: Inspect registered viewsets/configuration/assets and access, or manage the configured management group.

## Architectural Constraints

- **Threading:** Request handlers and navigation providers are synchronous; ViewSet registration uses a lock, and trace/diagnostic recording uses context-local state (`src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/access_trace.py`, `src/crud_views_experimental/navigation/_diagnostics.py`).
- **Global state:** Treat declarations as startup configuration. Registration, asset/theme registries and cached permission discovery are process-local, not persisted shared state (`src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/assets.py`, `src/crud_views/lib/button_classes.py`, `src/crud_views_experimental/navigation/_integration.py`).
- **Circular imports:** Keep Resource a true leaf; importing even `viewset.path_regs` from Resource would execute the ViewSet package and create a cycle. Keep policy records independent of ViewSet/Guardian; retain local imports and lazy exports at Django initialization boundaries (`src/crud_views/lib/resource.py`, `src/crud_views/lib/ancestor_policy.py`, `src/crud_views_workflow/lib/__init__.py`).
- **Nested database support:** Nested ORM data, authorization records and writes are restricted to `default`; unsupported routes raise configuration errors before affected reads/writes. Top-level write routing uses Django's router (`src/crud_views/lib/ancestor_db.py`, `src/crud_views/lib/view/base.py`).
- **Authorization order:** Resolve and authorize parents before consuming child data; preserve cooperative dispatch/get_object/context bridges. Provider `none` skips an ancestor's permission gate, not relationship validation (`src/crud_views/lib/ancestors.py`).
- **Guardian scope:** Endpoint global-permission fallback belongs on each Guardian view, while ancestor fallback belongs on each ancestor's policy. `GuardianViewSet.get_objects_for_user` remains strict (`src/crud_views_guardian/lib/viewset.py`, `src/crud_views_guardian/lib/mixins.py`).
- **Persistence ownership:** Workflow audit records are package models; ordinary domain tables belong to consumer apps (`src/crud_views_workflow/models.py`, `examples/bootstrap5/library/models.py`).
- **Layout diagnostics:** `crud_views.W111` only checks the global `CRUD_VIEWS_EXTENDS` fallback and only warns when a readable Django template's literal inheritance chain proves `cv_content` absent. It does not render templates or audit per-view/ViewSet overrides; dynamic/filter-based parents, unresolved parents and other template backends do not prove absence. Missing/unset global templates retain `crud_views.E100` (`src/crud_views/lib/settings.py`, `tests/test1/test_settings_checks.py`).
- **Documentation compatibility:** Keep `docs/migrating-1.0.md` organized around checks and silent breaks, with functional heading fragments and a leading TOC covering its H2 sections. Documentation-only navigation checks use the publishing Markdown/MkDocs configuration; breaking changelog entries must update the guide (`tests/docs_navigation.py`, `mkdocs.yml`, `CLAUDE.md`).

## Anti-Patterns

### Consuming a nested child before the dispatch bridge

**What happens:** A mixin preceding CrudView can try to load the child before `super().dispatch()`.
**Why it's wrong:** Parent authorization and scoping have not run; the engine explicitly rejects this ordering.
**Do this instead:** Preserve cooperative dispatch, then use `get_object()` and guard-resolved parents (`src/crud_views/lib/ancestors.py:_child_edge`, `src/crud_views/lib/view/base.py`).

### Treating link visibility as request authorization

**What happens:** A caller can supply compatible objects to link helpers without proving their parent membership.
**Why it's wrong:** A link decision is deliberately bounded to supplied facts; request authorization validates the actual URL ancestry and object membership.
**Do this instead:** Use `check_link_access` for presentation and retain dispatch/object gates for execution (`src/crud_views/lib/link_access.py`, `src/crud_views/lib/ancestors.py`).

### Bypassing the shared form execution boundary

**What happens:** A custom POST implementation can save directly and omit transaction/hook behavior.
**Why it's wrong:** It bypasses nested-write checks and the standard commit callback boundary.
**Do this instead:** Route valid form writes through `cv_form_valid_process(context)`, preserving specialized delete/workflow/bulk contracts (`src/crud_views/lib/views/mixins.py`).

## Error Handling

**Strategy:** Raise configuration errors for unsupported declarations and let Django translate HTTP/access errors; return form errors for supported validation failures.

**Patterns:**
- `cv_raise` and typed registry exceptions handle missing/duplicate configuration; system checks yield actionable IDs/messages (`src/crud_views/lib/exceptions.py`, `src/crud_views/lib/check.py`, `src/crud_views/checks.py`).
- Missing or wrong-parent objects produce `Http404`; permission gates produce Django login redirects or `PermissionDenied`, with explicit Guardian anonymous behavior (`src/crud_views/lib/ancestors.py`, `src/crud_views_guardian/lib/mixins.py`).
- Invalid formset fragment coordinates raise `BadRequest`; valid fragments pass the endpoint's real object/permission path (`src/crud_views/lib/formsets/mixins.py`).
- Workflow expected business/comment refusals redisplay form errors, while unrelated execution failures propagate through the transaction (`src/crud_views_workflow/lib/execution.py`, `src/crud_views_workflow/lib/views.py`).
- Experimental navigation reports invalid declarations as `ImproperlyConfigured` and annotates provider failures; failures do not silently become empty trees (`src/crud_views_experimental/navigation/_resolver.py`).

## Cross-Cutting Concerns

**Logging:** Optional context-local access observations record already-computed gate results; explicit runners/commands consume them. Experimental diagnostics provide configurable operation measurements (`src/crud_views/lib/access_trace.py`, `src/crud_views/lib/access_trace_runner.py`, `src/crud_views/management/commands/cv_access.py`, `src/crud_views_experimental/navigation/_diagnostics.py`).

**Validation:** Use Pydantic for declarations, Django forms for request data, cooperative `checks()` for classes, and Django registered checks for whole-registry/configuration validation (`src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/check.py`, `src/crud_views/checks.py`).

**Authentication:** Host projects supply Django sessions/authentication middleware and backends. Core permission variants use model permissions; Guardian variants add object/queryset policies. Plain views require deliberate permission composition (`src/crud_views/lib/view/base.py`, `src/crud_views_guardian/lib/views.py`, `tests/test1/conftest.py`).

---

*Architecture analysis: 2026-12-05*
