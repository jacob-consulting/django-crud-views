---
last_mapped_commit: 03033f3a7d3164d1d09f435daa7310d324021b6a
last_mapped_at: 2026-12-03
---
<!-- refreshed: 2026-12-03 -->
# Architecture

**Analysis Date:** 2026-12-03

## System Overview

```text
Application declarations and Django URLconf
  examples/bootstrap5/*/views.py → ViewSet + CrudView subclasses
                           |
                           v
Core registration and request lifecycle
  src/crud_views/lib/viewset/__init__.py
  src/crud_views/lib/view/meta.py → src/crud_views/lib/view/base.py
                           |
             +-------------+----------------+
             v                              v
Django ORM or explicit Resource       Optional app adapters
src/crud_views/lib/resource.py        src/crud_views_guardian/
                                     src/crud_views_workflow/
                                     src/crud_views_polymorphic/
                                     src/crud_views_object_detail/
             |                              |
             +----------------+-------------+
                              v
Django templates, crispy forms, tables, static JS/CSS
  src/crud_views/templates/ and src/crud_views/static/

Explicit experimental navigation (separate installed app)
  src/crud_views_experimental/navigation/
  application provider → permission-filtered result → HTML / JSON data
```

## Component Responsibilities

| Component | Responsibility | File |
|-----------|----------------|------|
| ViewSet | Validated model/Resource registry, view keys, URL patterns, permissions | `src/crud_views/lib/viewset/__init__.py` |
| ParentViewSet | Parent registration name, relationship and URL coordinates | `src/crud_views/lib/viewset/parentviewset.py` |
| CrudViewMetaClass | Register concrete class declarations and inherit ViewSet model | `src/crud_views/lib/view/meta.py` |
| CrudView | Shared object/queryset scope, context, URLs, ancestor guard, action presentation | `src/crud_views/lib/view/base.py` |
| Concrete CBVs | Django generic view behavior and operation-specific defaults | `src/crud_views/lib/views/` |
| Ancestor engine | Resolve declared ancestors and enforce their selected gates | `src/crud_views/lib/ancestors.py` |
| Link access | Explicit permission checks for destinations without dispatch | `src/crud_views/lib/link_access.py` |
| Form processor | Validation hooks, atomic writes, commit callback and redirects | `src/crud_views/lib/views/mixins.py` |
| Resource | Non-ORM record, metadata and collection/object hooks | `src/crud_views/lib/resource.py` |
| Manage builders | Shared configuration, permission and per-view diagnostic collection | `src/crud_views/lib/views/manage.py` |
| Report contract | Typed report sections, adapters and JSON schema | `src/crud_views/lib/manage_report.py` |
| Configuration command | Argument admission, catalogue/selection dispatch and report formatting | `src/crud_views/management/commands/cv_manage_view.py` |
| Access trace runner | Synthetic GET dispatch with recorded gates and explicit handler limitations | `src/crud_views/lib/access_trace_runner.py` |
| Delete inspection/execution | Read-only preview boundaries and native collector execution | `src/crud_views/lib/deletion.py` |
| Navigation resolver | Build retained tree from explicitly supplied destinations | `src/crud_views_experimental/navigation/_resolver.py` |
| Experimental class defaults | Declare the finite opt-in navigation class slots | `src/crud_views_experimental/apps.py` |
| Tree CSS | Supply overridable visual defaults and retain structural/accessibility rules | `src/crud_views_experimental/static/crud_views_experimental/navigation/navigation.css` |
| Tree enhancement | Enhance readable nested HTML with local disclosure behavior | `src/crud_views_experimental/static/crud_views_experimental/navigation/tree.js` |
| Example provider | Scope/order/batch questionnaire pages and answers | `examples/bootstrap5/navigation_demo/navigation.py` |

## Pattern Overview

**Overall:** Declarative ViewSet registry with cooperative Django class-based view mixins.

**Key Characteristics:**
- Declare a Pydantic `ViewSet` and assign it as `cv_viewset` on concrete view classes; registration occurs at class creation in `src/crud_views/lib/view/meta.py`.
- Compose CRUD behavior, permission gates, tables, crispy forms and extension mixins through inheritance; follow `src/crud_views/lib/views/create.py` and `examples/bootstrap5/navigation_demo/views.py`.
- Keep optional integrations in separate Django apps under `src/`; `src/crud_views_experimental/apps.py` enables experimental checks and presentation defaults only when installed.
- Render server-side templates with small browser behavior modules; templates and static files live with their owning app, e.g. `src/crud_views/templates/` and `src/crud_views/static/`.

## Layers

**Application declarations:**
- Purpose: Supply models, forms, ViewSets, query scope, layout and URL inclusion.
- Location: `examples/bootstrap5/`; consumer projects follow the same pattern.
- Contains: Feature app `models.py`, `forms.py`, `views.py`, `urls.py`, `navigation.py`.
- Depends on: Public core and selected extension APIs.
- Used by: Django URL resolver and template system.

**Registry and configuration:**
- Purpose: Validate declarations and derive router/permission metadata.
- Location: `src/crud_views/lib/viewset/`, `src/crud_views/lib/settings.py`.
- Contains: Pydantic models, registry, parent descriptors, PK regex definitions.
- Depends on: Django model metadata and registered view classes.
- Used by: Runtime CBVs, Django checks, management reports.

**Request and authorization:**
- Purpose: Authenticate/authorize actors, resolve ancestors, scope objects, execute actions.
- Location: `src/crud_views/lib/view/base.py`, `src/crud_views/lib/views/`, `src/crud_views/lib/ancestors.py`.
- Contains: Cooperative dispatch, object and collection boundaries, form/action pipelines.
- Depends on: ViewSet, Django auth/ORM/generic CBVs.
- Used by: Django requests and explicit access diagnostics.

**Presentation:**
- Purpose: Build action contexts, forms/tables/property grids and HTML/browser interactions.
- Location: `src/crud_views/lib/view/`, `src/crud_views/lib/crispy/`, `src/crud_views/lib/table/`, `src/crud_views/templates/`.
- Contains: Action groups, label/icon/variant resolution, template tags, browser adapters.
- Depends on: Explicit view context, settings and destination access decisions.
- Used by: Full pages, modal partials, list rows, card and detail layouts.

**Opt-in experimental navigation:**
- Purpose: Resolve a declared finite tree once and reuse the retained result for rendering/export.
- Location: `src/crud_views_experimental/navigation/`.
- Contains: Settings-safe records, optional attachment/registry integration, routing, identity, diagnostics and rendering.
- Depends on: Explicit application providers, core link access and Django URL reverse.
- Used by: `examples/bootstrap5/navigation_demo/` and `src/crud_views_experimental/templatetags/crud_views_experimental_navigation.py`.

**Extension adapters:**
- Purpose: Add object permissions, FSM transitions, polymorphic creation and property layouts through focused mixins.
- Location: `src/crud_views_guardian/`, `src/crud_views_workflow/`, `src/crud_views_polymorphic/`, `src/crud_views_object_detail/`.
- Contains: Guardian ViewSet/permission hooks; workflow forms, transactional executor and persisted history; polymorphic select/create views; property parsing, resolving and layout templates.
- Depends on: Core cooperative CBVs and each adapter's external library or configuration.
- Used by: Consumer declarations, demonstrated in `examples/bootstrap5/guardian_demo/` and `examples/bootstrap5/navigation_demo/views.py`.

**Diagnostics and command presentation:**
- Purpose: Inspect the registered configuration and observe authorization through shared collectors and request gates.
- Location: `src/crud_views/lib/views/manage.py`, `src/crud_views/lib/manage_report.py`, `src/crud_views/lib/access_trace_runner.py`, `src/crud_views/management/commands/`.
- Contains: Manage section builders, typed report adaptation, access recording/export, command admission and text/JSON formatting.
- Depends on: Registered declarations, configured manage view class, Django URL resolution and the real permission dispatch hooks.
- Used by: Manage HTML pages, `cv_manage_view` and `cv_access`; reuse the builders instead of reimplementing permission collection in command handlers.

## Data Flow

### Primary Request Path

1. A concrete class sets `cv_viewset`; the metaclass registers its `cv_key` and default model (`src/crud_views/lib/view/meta.py:15`).
2. URLconf reads `ViewSet.urlpatterns`; the ViewSet combines parent prefix, local prefix, object PK, operation path and any extra contribution (`src/crud_views/lib/viewset/__init__.py:435`).
3. Dispatch performs the ancestor guard before cooperative permission checks (`src/crud_views/lib/view/base.py:331`, `src/crud_views/lib/view/base.py:1251`).
4. Object lookup validates parent membership, or collection context enforces parent scope (`src/crud_views/lib/view/base.py:284`, `src/crud_views/lib/view/base.py:307`).
5. Concrete CBVs render operation templates and shared action/form/table context (`src/crud_views/lib/views/create.py`, `src/crud_views/lib/view/base.py`).

### Valid POST Write Path

1. Resolve the current object where required, construct context, check nested write routing and run the POST hook (`src/crud_views/lib/views/mixins.py`).
2. Validate forms; execute `cv_form_valid` and `cv_form_valid_hook` inside `cv_get_atomic()` (`src/crud_views/lib/views/mixins.py`).
3. Schedule `cv_on_commit(context)` on the selected database alias; redirect after success (`src/crud_views/lib/views/mixins.py`).
4. Modal success uses HTTP 204 plus `X-CV-Redirect`; invalid modal forms return HTTP 422 (`src/crud_views/lib/views/mixins.py`).
5. Workflow transitions use the shared transactional executor for transition checks, save and history creation (`src/crud_views_workflow/lib/execution.py`).

### Experimental Navigation and Flat Comparison

1. The application builds descendants from `context.root`; questionnaire pages use `select_related` and a question `Prefetch`, with explicit ordering (`examples/bootstrap5/navigation_demo/navigation.py`).
2. Owner-attached views use `CrudViewNavigationMixin`; attachment integration validates ancestry and reuses resolved guard objects without loading a missing root (`src/crud_views_experimental/navigation/_integration.py`).
3. The independent `FlatQuestionAnswerDetailView` is a top-level ViewSet over the same QuestionAnswer model. It explicitly loads relations and passes `NavigationContext(request=self.request, view=self, root=root)` to `questionnaire_navigation.resolve(...)` (`examples/bootstrap5/navigation_demo/views.py`).
4. Flat detail admission requires the question view permission. The example builds owner-wide output only with both `navigation_demo.view_questionnaireanswer` and `navigation_demo.view_pageanswer` source grants. Application providers must supply tenant/role scope themselves (`examples/bootstrap5/navigation_demo/views.py`, `examples/bootstrap5/navigation_demo/navigation.py`).
5. The provider chooses question destinations from the real current ViewSet: nested `question_answer` with `(page, root)` ancestors, or flat `flat_question_answer` detail with empty ancestry. Owner/page nodes retain their declared nested destinations (`examples/bootstrap5/navigation_demo/navigation.py`).
6. The resolver evaluates destination access before reversing allowed links. Denied parents can remain as nonlinks with allowed descendants unless branch hiding is enabled (`src/crud_views_experimental/navigation/_resolver.py`).
7. Identity activity uses ViewSet identity, saved object PK/database and full supplied ancestry; exact current-page state uses actual resolved routes. Flat and nested registrations remain separate route families (`src/crud_views_experimental/navigation/_identity.py`, `src/crud_views_experimental/navigation/_routes.py`).
8. `ResolvedNavigation.render()` and `to_data()` reuse retained nodes; they do not rerun providers or metadata hooks (`src/crud_views_experimental/navigation/_render.py`, `src/crud_views_experimental/navigation/_resolver.py`).

### Configuration Report and Access Trace

1. `cv_manage_view` admits exactly one mode: catalogue, schema or selected ViewSet inspection. Schema mode emits the report schema before catalogue discovery (`src/crud_views/management/commands/cv_manage_view.py`).
2. Catalogue loading imports the configured URLconf and snapshots the ViewSet registry under its lock; selected inspection validates the ViewSet, optional view key and actor before running collectors (`src/crud_views/management/commands/cv_manage_view.py`).
3. Inspection instantiates the ViewSet's configured manage view, enters `manage_export()` and invokes its section builders. Each section is adapted to the typed contract; collector and validation failures produce explicit report errors (`src/crud_views/lib/views/manage.py`, `src/crud_views/lib/manage_report.py`).
4. The command validates the complete report, formats text or JSON, and selects exit status: complete reports return 0, complete inspections with error-level system checks return 1, and partial/failed reports return 2 (`src/crud_views/management/commands/cv_manage_view.py`).
5. Access tracing resolves a real route and runs its class's dispatch on a synthetic request with in-memory messages/session and a GET handler stub. It observes configured login middleware and cooperative authorization without rendering or submitting the real operation (`src/crud_views/lib/access_trace_runner.py`).
6. Trace recording runs inside an always-rolled-back default-database transaction. Plans are declaration-only projections; observed gates decide outcomes. Explicit limitations identify POST, workflow, delete-preview, nested-list and write-database checks outside the stub (`src/crud_views/lib/access_trace_runner.py`).
7. Manage per-view rows and `cv_access` consume the shared trace and export contract (`src/crud_views/lib/views/manage.py`, `src/crud_views/management/commands/cv_access.py`, `src/crud_views/lib/access_trace_export.py`).

### Experimental Tree Presentation

1. Installing `CrudViewsExperimentalConfig` makes exactly 18 navigation defaults available through the existing class registry. Theme registrations and project `CRUD_VIEWS_BUTTON_CLASSES` replace complete per-key values (`src/crud_views_experimental/apps.py`, `src/crud_views/lib/button_classes.py`).
2. The stock recursive templates request those slots through `cv_button_class`. The `group` slot owns ordinary group weight/underline, `list` owns Bootstrap list utilities, and `toggle` owns button utilities; `link-section` independently decorates current ancestors (`src/crud_views_experimental/templates/crud_views_experimental/navigation/children.html`, `src/crud_views_experimental/apps.py`).
3. Explicitly load `navigation.css` for the tree. Whole-selector `:where(...)` gives visual defaults zero specificity, allowing ordinary theme classes loaded earlier to control typography, spacing, gutter dimensions and control sizing (`src/crud_views_experimental/static/crud_views_experimental/navigation/navigation.css`).
4. Keep grid placement, wrapping, visible focus, disclosure arrow rotation and the narrow-screen indentation cap in the stock structural rules. Replacing a complete class slot removes its Bootstrap utility tokens; merely appending a class leaves those utilities active (`src/crud_views_experimental/static/crud_views_experimental/navigation/navigation.css`, `docs/reference/theme.md`).
5. Explicitly load `tree.js` to enable local disclosure when its compatible collapse dependencies exist; the unenhanced template remains a readable list with controls hidden (`src/crud_views_experimental/static/crud_views_experimental/navigation/tree.js`, `src/crud_views_experimental/templates/crud_views_experimental/navigation/children.html`).
6. Compact classes and the early-theme stylesheet used for acceptance belong to browser fixtures. They are examples of overriding existing slots, with no density setting or separate product renderer (`tests/browser/experimental_navigation_server.py`, `tests/browser/templates/experimental_navigation/styles.html`).

**State Management:**
- ViewSets and view registrations are process-local declaration state in `src/crud_views/lib/viewset/__init__.py`.
- Guard resolution and objects belong to the current view instance in `src/crud_views/lib/ancestors.py`.
- List/cancel state uses request/session helpers in `src/crud_views/lib/session.py` and `src/crud_views/lib/view/cancel.py`.
- Navigation results are explicit caller-owned records; no implicit per-request result cache exists in `src/crud_views_experimental/navigation/_integration.py`.

## Key Abstractions

**ViewSet / ParentViewSet:**
- Purpose: Bind operation keys to a model or Resource and declare ancestry.
- Examples: `src/crud_views/lib/viewset/__init__.py`, `examples/bootstrap5/navigation_demo/views.py`.
- Pattern: Validated declaration plus import-time class registration.

**Resource:**
- Purpose: Represent non-ORM rows with bounded metadata and explicit read/write hooks.
- Examples: `src/crud_views/lib/resource.py`, `examples/bootstrap5/resources/views.py`.
- Pattern: Pydantic record with model-like metadata; keep it a leaf import.

**AncestorPolicy / AncestorPermissions:**
- Purpose: Select nearest/higher read/write/action permission requirements.
- Examples: `src/crud_views/lib/ancestor_policy.py`, `src/crud_views_guardian/lib/viewset.py`.
- Pattern: Requested ViewSet selects requirements; each ancestor's provider enforces them.

**Navigation / NavNode / ResolvedNavigation:**
- Purpose: Separate application source data, explicit destinations and permission-filtered display data.
- Examples: `src/crud_views_experimental/navigation/__init__.py`, `examples/bootstrap5/navigation_demo/navigation.py`.
- Pattern: Resolve explicitly, then reuse the result for HTML and JSON.

**Class-slot registry:**
- Purpose: Separate component structure from complete class-string choices, using installed defaults, theme registrations and project overrides.
- Examples: `src/crud_views/lib/button_classes.py`, `src/crud_views_experimental/apps.py`, `src/crud_views/templatetags/crud_views.py`.
- Pattern: Use existing finite component slots; experimental keys remain owned by the explicitly installed extension. Keep visual defaults overridable without weakening interaction and accessibility rules in `src/crud_views_experimental/static/crud_views_experimental/navigation/navigation.css`.

## Entry Points

**Django application startup:**
- Location: `src/crud_views/apps.py`, extension `apps.py` files.
- Triggers: Django installed-app loading.
- Responsibilities: Register system checks and extension defaults.

**URLconf inclusion:**
- Location: `examples/bootstrap5/project/urls.py`, feature `urls.py`.
- Triggers: Django URL loading.
- Responsibilities: Import declarations and expose ViewSet patterns.

**Management commands:**
- Location: `src/crud_views/management/commands/`.
- Triggers: Django manage.py invocations.
- Responsibilities: Asset inspection, view/group reports and access diagnostics.

## Architectural Constraints

- **Threading:** Synchronous CBV/provider execution; ViewSet and asset registries protect selected mutations with locks in `src/crud_views/lib/viewset/__init__.py` and `src/crud_views/lib/assets.py`.
- **Global state:** Process-local ViewSet, asset and experimental declaration registries exist in `src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/assets.py`, `src/crud_views_experimental/navigation/_integration.py`.
- **Settings lifecycle:** Most `CRUD_VIEWS_*` values are captured by the startup Pydantic singleton in `src/crud_views/lib/settings.py`. Navigation declarations/diagnostics and label-mode floors use their documented call-time lookups; preserve those boundaries when adding settings.
- **Circular imports:** ViewSet imports concrete views that reference routing helpers. Use documented submodule imports in `src/crud_views/lib/views/child.py`; keep `src/crud_views/lib/resource.py` free of ViewSet imports.
- **Database boundary:** Nested ORM requests and writes require the default database; top-level routing follows its own hooks in `src/crud_views/lib/ancestor_db.py` and `src/crud_views/lib/view/base.py`.
- **Source authorization:** Link permission filtering does not authorize an application provider's source queryset; perform source grants and tenant scope in application code, as in `examples/bootstrap5/navigation_demo/views.py`.
- **Explicit coordinates:** Experimental routing does not infer relations, load destination objects or fall back to request kwargs in `src/crud_views_experimental/navigation/_routes.py`.
- **Experimental assets:** Installation supplies defaults/checks; pages explicitly select navigation rendering and include its CSS/JS. Keep stock Bootstrap-compatible disclosure requirements in `src/crud_views_experimental/static/crud_views_experimental/navigation/tree.js`; a replacement collapse adapter alone does not provide a compatible `Collapse` implementation.
- **Maintainability:** Keep additions bounded and opt-in; the developer must be able to trace/debug their behavior as required by `CLAUDE.md`.
- **Diagnostic scope:** Synthetic traces observe dispatch admission only; their default-database rollback is not an isolation boundary for external effects in application hooks. Preserve explicit unsupported/unevaluated results in `src/crud_views/lib/access_trace_runner.py`.

## Anti-Patterns

### Importing ViewSet into a leaf Resource module

**What happens:** Importing even a ViewSet submodule initializes its package and loops back into Resource.
**Why it's wrong:** Import order can raise partially initialized module errors.
**Do this instead:** Follow the leaf-module boundary and local PK regex defaults documented in `src/crud_views/lib/resource.py`.

### Reusing provider output without source admission

**What happens:** A flat question endpoint can load owner-wide sibling data despite a question-only grant.
**Why it's wrong:** Destination filtering cannot protect arbitrary source metadata or counts.
**Do this instead:** Check both source grants before resolution and scope the provider, following `examples/bootstrap5/navigation_demo/views.py` and `examples/bootstrap5/navigation_demo/navigation.py`.

### Expanding lazy pipeline sources during settings import

**What happens:** Iteration forces asset collection before Django apps are ready.
**Why it's wrong:** Extension registration is incomplete and the helper raises AppRegistryNotReady.
**Do this instead:** Pass the lazy object through and use its before/after composition API in `src/crud_views/lib/pipeline.py`.

### Applying high-specificity visual defaults to the stock tree

**What happens:** A visual selector outside a whole-selector `:where(...)` can defeat ordinary theme classes loaded earlier; retaining utility tokens such as `p-2` can also defeat a desired replacement.
**Why it's wrong:** Themes need increasingly specific CSS to change a component whose class slots already expose that visual choice.
**Do this instead:** Keep visual defaults at zero specificity, replace the complete relevant slot, and preserve the separate structural rules in `src/crud_views_experimental/static/crud_views_experimental/navigation/navigation.css`; follow `docs/reference/theme.md`.

## Error Handling

**Strategy:** Raise explicit configuration errors for invalid declarations and use Django HTTP/form error paths for request failures.

**Patterns:**
- Registry/check errors flow through `src/crud_views/lib/check.py`, `src/crud_views/checks.py`, and `src/crud_views/lib/exceptions.py`.
- Parent/object mismatches produce Http404; actor and permission gates use Django authentication/permission responses in `src/crud_views/lib/ancestors.py` and `src/crud_views/lib/view/base.py`.
- Expected workflow validation refusals become form errors; unexpected failures propagate in `src/crud_views_workflow/lib/execution.py`.
- Navigation configuration errors include node context; provider exceptions preserve their traceback and receive contextual notes in `src/crud_views_experimental/navigation/_resolver.py`.

## Cross-Cutting Concerns

**Logging:** Explicit access tracing and exports live in `src/crud_views/lib/access_trace.py` and `src/crud_views/lib/access_trace_export.py`; navigation operation measurements live in `src/crud_views_experimental/navigation/_diagnostics.py`.
**Validation:** Use Pydantic declaration validators, Django system checks and runtime scope validation in `src/crud_views/lib/viewset/__init__.py`, `src/crud_views/checks.py`, `src/crud_views/lib/ancestors.py`.
**Authentication:** Use Django users/permissions, optional guardian object gates and explicit link access in `src/crud_views/lib/view/base.py`, `src/crud_views_guardian/lib/permissions.py`, `src/crud_views/lib/link_access.py`.

---

*Architecture analysis: 2026-12-03*
