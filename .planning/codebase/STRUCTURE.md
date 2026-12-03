---
last_mapped_commit: 03033f3a7d3164d1d09f435daa7310d324021b6a
last_mapped_at: 2026-12-03
---
# Codebase Structure

**Analysis Date:** 2026-12-03

## Directory Layout

```text
django-crud-views/
├── src/
│   ├── crud_views/                  # Core Django app: registry, views, presentation
│   ├── crud_views_object_detail/    # Property-grid detail layouts and resolvers
│   ├── crud_views_workflow/         # FSM forms, execution, history model/migrations
│   ├── crud_views_polymorphic/      # Polymorphic create/select/detail/update/delete
│   ├── crud_views_guardian/         # Per-object gates and permission management
│   └── crud_views_experimental/     # Explicitly installed experimental navigation
├── examples/bootstrap5/             # Runnable project and focused feature apps
├── tests/
│   ├── test1/                      # Django integration/unit tests and HTML goldens
│   ├── lib/                        # Shared Python test helpers
│   ├── js/                         # Vitest browser-module tests
│   ├── js-integration/             # Python-rendered HTML/JavaScript contracts
│   └── browser/                    # Browser fixtures/tests
├── docs/                           # MkDocs tutorials, references, experimental docs
├── scripts/                        # Distribution/install checks and support scripts
├── requirements/                   # Dependency requirement inputs/outputs
├── dev/                            # Development service definitions
├── superpowers/                    # Design notes, specifications, plans and archives
├── .planning/                      # GSD state, phase artifacts and codebase maps
├── .github/workflows/              # CI definitions
├── pyproject.toml                  # Python package, extras, build/lint/test configuration
├── package.json                    # JavaScript development/test commands
├── noxfile.py                      # Python/Django test matrix
├── taskfile.yaml                   # Development/build/docs task commands
└── mkdocs.yml                      # Documentation site structure
```

## Directory Purposes

**Core implementation:**
- Purpose: Public ViewSet/CrudView API and shared request/presentation behavior.
- Contains: Focused support modules plus view, ViewSet, form, table and formset packages.
- Key files: `src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/view/base.py`, `src/crud_views/lib/views/mixins.py`.
- Core view declarations belong in `src/crud_views/lib/views/`; shared view presentation helpers belong in `src/crud_views/lib/view/`.
- Shared settings/checks live in `src/crud_views/lib/settings.py`, `src/crud_views/lib/check.py`, `src/crud_views/checks.py`.

**Specialized core packages:**
- Purpose: Isolate cohesive presentation or validation features.
- Contains: `src/crud_views/lib/crispy/`, `src/crud_views/lib/table/`, `src/crud_views/lib/formsets/`, `src/crud_views/lib/conditional/`, `src/crud_views/lib/bulk/`.
- Key files: `src/crud_views/lib/crispy/form.py`, `src/crud_views/lib/table/table.py`, `src/crud_views/lib/formsets/mixins.py`, `src/crud_views/lib/conditional/queryset.py`.

**Core templates, tags and browser behavior:**
- Purpose: Ship theme markup and small client interactions.
- Contains: Operation pages/content partials, snippets, formsets and modal templates; JavaScript and CSS.
- Key files: `src/crud_views/templatetags/crud_views.py`, `src/crud_views/templatetags/crud_views_formsets.py`, `src/crud_views/static/crud_views/js/adapters.js`.
- Place core browser modules under `src/crud_views/static/crud_views/js/` and CSS under `src/crud_views/static/crud_views/css/`.
- Keep full-page and content-partial pairs beside their operation peers in `src/crud_views/templates/crud_views/`.

**Optional extension apps:**
- Purpose: Own integration behavior without mixing provider-specific rules into core.
- Contains: `lib/`, `apps.py`, package-specific templates and locale files where applicable.
- Key files: `src/crud_views_guardian/lib/viewset.py`, `src/crud_views_workflow/lib/execution.py`, `src/crud_views_polymorphic/lib/create_select.py`, `src/crud_views_object_detail/lib/mixins.py`.
- Workflow persistent history belongs to `src/crud_views_workflow/models.py` and `src/crud_views_workflow/migrations/`.
- Property rendering/configuration belongs to `src/crud_views_object_detail/lib/resolvers.py` and `src/crud_views_object_detail/lib/config.py`.

**Diagnostics and management commands:**
- Purpose: Share collected configuration and authorization facts across HTML and CLI output.
- Contains: Manage builders, access trace recording/runner/export, report schemas/adapters and command presentation.
- Key files: `src/crud_views/lib/views/manage.py` owns section builders and per-view trace rows; `src/crud_views/lib/manage_report.py` owns typed sections and schema adaptation.
- `src/crud_views/management/commands/cv_manage_view.py` owns mode admission, catalogue/selected-report dispatch, text/JSON formatting and exit statuses. Keep section collection in the configured manage builders.
- `src/crud_views/lib/access_trace_runner.py` owns synthetic dispatch and declared limitations; `src/crud_views/lib/access_trace.py` owns the recording API; `src/crud_views/lib/access_trace_export.py` owns the export contract.
- `src/crud_views/management/commands/cv_access.py` formats the shared trace; `src/crud_views/management/commands/cv_manage_group.py` ensures the configured group exists without assigning membership or permissions.

**Experimental navigation app:**
- Purpose: Keep opt-in navigation APIs, checks, templates and browser assets self-contained.
- Contains: `src/crud_views_experimental/navigation/`, `templates/`, `static/`, `templatetags/`, `locale/`.
- Key files:
  - `src/crud_views_experimental/navigation/__init__.py`: Public records and result methods.
  - `src/crud_views_experimental/navigation/_integration.py`: Registry, setting overrides, attachment mixin and checks.
  - `src/crud_views_experimental/navigation/_resolver.py`: Provider traversal, link filtering and retained metadata/export.
  - `src/crud_views_experimental/navigation/_routes.py`: Destination validation, reverse and exact route matching.
  - `src/crud_views_experimental/navigation/_identity.py`: ViewSet/entity/ancestry activity.
  - `src/crud_views_experimental/navigation/_render.py`: HTML projection of retained results.
  - `src/crud_views_experimental/navigation/_diagnostics.py`: Operation measurements.
  - `src/crud_views_experimental/apps.py`: Installation-gated integration.
- Add experimental templates under `src/crud_views_experimental/templates/crud_views_experimental/navigation/`, assets under `src/crud_views_experimental/static/crud_views_experimental/navigation/`.
- `src/crud_views_experimental/apps.py` owns the 18 existing `experimental-navigation-top:*` / `experimental-navigation-tree:*` class defaults; do not put experimental inventory into stable core defaults.
- `src/crud_views_experimental/static/crud_views_experimental/navigation/navigation.css` owns zero-specificity visual defaults using whole-selector `:where(...)`, alongside protected grid-placement, wrapping, focus and disclosure rules.
- `src/crud_views_experimental/templates/crud_views_experimental/navigation/children.html` consumes the existing group/list/toggle slots. Group typography, Bootstrap list utilities and toggle button utilities belong to the defaults in `apps.py`.

**Runnable examples:**
- Purpose: Show complete consumer applications and provide application-level regression coverage.
- Contains: `examples/bootstrap5/project/` plus focused feature apps such as `library/`, `nested/`, `guardian_demo/`, `navigation_demo/`.
- Key files: `examples/bootstrap5/manage.py`, `examples/bootstrap5/project/settings.py`, `examples/bootstrap5/project/urls.py`, `examples/bootstrap5/project/management/commands/seed.py`.
- Shared source display, navigation and project integration belong in `examples/bootstrap5/project/`; feature-owned logic belongs in its feature app.

**Questionnaire navigation example:**
- Purpose: Demonstrate prepared answer trees, reusable HTML/export results, nested routes and independent flat detail.
- Contains: `examples/bootstrap5/navigation_demo/models.py`, `forms.py`, `views.py`, `navigation.py`, `urls.py`, `seed.py`, `tests.py`.
- Key files: `examples/bootstrap5/navigation_demo/views.py` owns the explicit flat root/current-view context and source grants; `examples/bootstrap5/navigation_demo/navigation.py` owns batched source selection and route-family destinations.
- Example templates live in `examples/bootstrap5/navigation_demo/templates/navigation_demo/`.
- Export interaction and local styling live in `examples/bootstrap5/navigation_demo/static/navigation_demo/export.js` and `navigation.css`.
- Keep the nested/flat comparison out of core: `flat_question_answer` is an application ViewSet over the existing QuestionAnswer model, declared alongside the nested ViewSets in `examples/bootstrap5/navigation_demo/views.py`.

**Browser acceptance fixtures:**
- Purpose: Exercise shipped markup/assets in a controlled server and browser, including deliberately earlier theme CSS.
- Contains: Python fixture servers, Node acceptance drivers, report/config tests and fixture-only templates in `tests/browser/`.
- Key files: `tests/browser/experimental_navigation_server.py` supplies stock/theme style scenarios; `tests/browser/templates/experimental_navigation/styles.html` loads compact theme classes before the stock navigation stylesheet.
- `tests/browser/experimental-navigation.cjs` runs browser acceptance and produces evidence; `tests/browser/experimental-navigation.test.cjs` verifies the driver's report/config contracts.
- Keep fixture-specific class mappings and middleware in `tests/browser/experimental_navigation_server.py`; these are not installed package theme code or a new navigation API.

## Key File Locations

**Entry Points:**
- `src/crud_views/apps.py`: Core system-check registration.
- `src/crud_views/lib/view/meta.py`: Class-declaration registration.
- `src/crud_views/lib/viewset/__init__.py`: ViewSet declaration, registration and URL generation.
- `src/crud_views/management/commands/`: Django management entry points.
- `examples/bootstrap5/project/urls.py`: Runnable example URL assembly.
- `examples/bootstrap5/navigation_demo/urls.py`: Explicit inclusion of owner/page/nested-question/flat-question patterns.

**Configuration:**
- `pyproject.toml`: Distribution metadata, extras and Python tooling.
- `src/crud_views/lib/settings.py`: `CRUD_VIEWS_*` settings model.
- `src/crud_views_object_detail/lib/conf.py`: Detail presentation settings.
- `examples/bootstrap5/project/settings.py`: Example project integration.
- `noxfile.py`: Compatibility test sessions.
- `vitest.config.js`, `vitest.integration.config.js`: JavaScript test configuration.
- `render.yaml`: Example deployment definition.
- `mkdocs.yml`: Documentation configuration.

**Core Logic:**
- `src/crud_views/lib/ancestors.py`, `src/crud_views/lib/ancestor_policy.py`, `src/crud_views/lib/ancestor_db.py`: Nested authorization and database boundary.
- `src/crud_views/lib/link_access.py`: Explicit destination access checks.
- `src/crud_views/lib/views/mixins.py`: Form validation/write lifecycle and table/filter mixins.
- `src/crud_views/lib/deletion.py`: Delete behavior helpers.
- `src/crud_views/lib/views/delete.py`: Delete request/method admission, preview and transactional form integration.
- `src/crud_views/lib/resource.py`: Non-ORM Resource API.
- `src/crud_views/lib/assets.py`, `src/crud_views/lib/pipeline.py`: Asset registry and lazy pipeline sources.
- `src/crud_views/lib/navbar.py`, `src/crud_views/lib/breadcrumb.py`: Stable navigation presentation helpers.
- `src/crud_views/lib/button_classes.py`, `src/crud_views/lib/icons.py`: Layered theme/project class and icon configuration.
- `src/crud_views/lib/view/button_data.py`: Shared action/form leaf rendering data, attribute handling and label/icon normalization.
- `src/crud_views_experimental/apps.py`: Installation-gated experimental navigation class defaults and checks.
- `src/crud_views_experimental/static/crud_views_experimental/navigation/navigation.css`: Stock tree visual/structural styling boundary.
- `src/crud_views/lib/manage_report.py`, `src/crud_views/lib/access_trace_runner.py`: Configuration and access reporting.

**Testing:**
- `tests/conftest.py`: Repository-level fixtures; `tests/check_manage_schema.py`: Report schema contract support.
- `tests/test1/conftest.py`: Django test project configuration and fixtures.
- `tests/test1/app/models.py`: Shared test models.
- `tests/test1/od/`: Object-detail tests.
- `tests/test1/golden/`: Expected HTML snapshots.
- `tests/test1/test_experimental_navigation_checks.py`: Experimental configuration checks.
- `tests/test1/test_experimental_navigation_rendering.py`: Stock rendering, class defaults and structural styling assertions.
- `tests/js/experimental-navigation.test.js`: Experimental tree behavior.
- `tests/browser/experimental-navigation.cjs`: Real browser tree acceptance, including stock versus compact-theme styles.
- `tests/browser/templates/experimental_navigation/styles.html`: Fixture-only earlier theme stylesheet and stock asset loading.
- `tests/js/helpers/`: JavaScript harness helpers.
- `examples/bootstrap5/navigation_demo/tests.py`: Real example requests, source grants, flat/nested route isolation and HTML/export parity.
- `examples/bootstrap5/project/test_navigation_logging.py`: Example navigation logging integration.
- `scripts/check_dist.py`, `scripts/check_navigation_dist.py`, `scripts/check_experimental_install.py`: Distribution and installation checks.

## Naming Conventions

**Files:**
- Use snake_case Python modules and operation names: `src/crud_views/lib/views/action_ordered.py`.
- Keep reusable package exports in `__init__.py`; experimental private implementation modules use leading underscores in `src/crud_views_experimental/navigation/`.
- Use `view_<operation>.html` with `view_<operation>.content.html` for shared page/modal bodies in `src/crud_views/templates/crud_views/`.
- Name tests `test_<behavior>.py` or `<behavior>.test.js`, following `tests/test1/` and `tests/js/`.

**Directories:**
- Use `crud_views_<integration>` for independently installed extension apps under `src/`.
- Namespace templates and assets with the owning Django app, e.g. `src/crud_views_experimental/static/crud_views_experimental/`.
- Place runnable feature apps under `examples/bootstrap5/<feature>/`.
- Place translated messages in each app's `locale/<language>/LC_MESSAGES/`, e.g. `src/crud_views_experimental/locale/de/LC_MESSAGES/`.

## Where to Add New Code

**New Feature:**
- Primary code: Extend the nearest cohesive package in `src/crud_views/lib/`; put optional provider behavior in its owning `src/crud_views_*/` app.
- Tests: Core behavior in `tests/test1/test_<feature>.py`; runnable application contracts in the relevant `examples/bootstrap5/<feature>/tests.py`.
- Documentation: Stable APIs in `docs/reference/`; experimental APIs in `docs/experimental/`.
- Maintainability constraint: Follow bounded, traceable opt-in additions required by `CLAUDE.md`.

**New Component/Module:**
- Implementation: Operation classes in `src/crud_views/lib/views/`; action/context helpers in `src/crud_views/lib/view/`.
- Settings: `src/crud_views/lib/settings.py`; checks in `src/crud_views/checks.py` or the owning extension's checks integration.
- Preserve leaf imports in `src/crud_views/lib/resource.py` and documented ViewSet initialization boundaries in `src/crud_views/lib/views/child.py`.
- Diagnostics: Put reusable collection in `src/crud_views/lib/views/manage.py`, report shape/adaptation in `src/crud_views/lib/manage_report.py`, and command mode/formatting in `src/crud_views/management/commands/`. Keep access observations in `src/crud_views/lib/access_trace_runner.py` so CLI and manage pages share the same gate behavior.
- Form button rendering: Follow `src/crud_views/lib/view/button_data.py` for normalized attributes and icon/label modes; static stock delete-control inspection belongs in `src/crud_views/lib/view/buttons.py` alongside the existing form checks.

**Experimental Navigation:**
- Library behavior: Add to the relevant private module in `src/crud_views_experimental/navigation/`; expose intentional API through `__init__.py`.
- Application providers: Keep selection, completion/count metadata and tenant/source scope in application `navigation.py`, following `examples/bootstrap5/navigation_demo/navigation.py`.
- Flat example changes: Keep source grants, preloaded root and real current view in `examples/bootstrap5/navigation_demo/views.py`; verify route-family and owner isolation in `examples/bootstrap5/navigation_demo/tests.py`.
- Browser behavior: `src/crud_views_experimental/static/crud_views_experimental/navigation/tree.js`, tested by `tests/js/experimental-navigation.test.js`.
- Styling: Keep complete utility-class defaults in `src/crud_views_experimental/apps.py`; keep stock visual rules inside whole-selector `:where(...)` in `src/crud_views_experimental/static/crud_views_experimental/navigation/navigation.css`. Preserve stock structural and interaction rules there.
- Theme adoption guidance: Document ordinary slot replacements and CSS examples in `docs/reference/theme.md`, with the finite defaults table in `docs/reference/buttons.md`. Coordinate `item` gutter and `toggle` dimensions through their existing slots; the compact example is a recipe, not a density option.
- Browser verification: Extend stock/theme fixture scenarios in `tests/browser/experimental_navigation_server.py`, fixture stylesheet in `tests/browser/templates/experimental_navigation/styles.html`, and acceptance in `tests/browser/experimental-navigation.cjs`; do not move fixture middleware or compact classes into production merely to exercise CSS overrides.

**Utilities:**
- Shared helpers: Add a focused module in `src/crud_views/lib/` only when ownership crosses existing packages.
- Test helpers: `tests/lib/helper/` for Python; `tests/js/helpers/` for JavaScript.
- Distribution tooling: `scripts/`, following `scripts/check_navigation_dist.py`.

## Special Directories

**`src/*/migrations/`:**
- Purpose: Database schema history, e.g. `src/crud_views_workflow/migrations/`.
- Generated: Django-generated source, reviewed as code.
- Committed: Yes.

**`tests/test1/golden/`:**
- Purpose: Expected rendered markup.
- Generated: Snapshot output maintained by test helpers in `tests/lib/helper/golden.py`.
- Committed: Yes.

**`src/*/locale/`:**
- Purpose: Translation catalog source and compiled catalogs.
- Generated: Extraction/compilation output with maintained translations.
- Committed: Yes; examples include `src/crud_views_experimental/locale/de/LC_MESSAGES/django.po` and `django.mo`.

**`.planning/` and `superpowers/`:**
- Purpose: Workflow artifacts and durable design context.
- Generated: Mixed agent-authored and maintained documentation.
- Committed: Tracked artifacts exist; consult `CLAUDE.md` before workflow changes.

---

*Structure analysis: 2026-12-03*
