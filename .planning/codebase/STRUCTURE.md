---
last_mapped_commit: 2f390b547a4b96f95518d50d3b2c92e1a117ee29
last_mapped_at: 2026-12-05
---
# Codebase Structure

**Analysis Date:** 2026-12-05

## Directory Layout

```text
django-crud-views/
├── src/
│   ├── crud_views/                  # Core Django app and public library
│   │   ├── lib/
│   │   │   ├── viewset/             # Registry, routes, parent configuration
│   │   │   ├── view/                # CBV bridge, contexts, actions, cancel URLs
│   │   │   ├── views/               # Concrete CRUD, action, form, manage CBVs
│   │   │   ├── crispy/              # Forms, layouts and themed form actions
│   │   │   ├── table/               # django-tables2 tables and columns
│   │   │   ├── formsets/            # Nested form declarations and execution
│   │   │   ├── conditional/         # Conditional groups, toggles, querysets
│   │   │   └── bulk/               # Bulk selection and confirmation execution
│   │   ├── management/commands/     # Inspection, access and asset commands
│   │   ├── templatetags/            # CRUD and formset tags
│   │   ├── templates/crud_views/    # Full/content templates and partials
│   │   ├── static/crud_views/       # Browser JavaScript and CSS
│   │   └── locale/                  # Translations
│   ├── crud_views_object_detail/    # Rich property-grid detail app
│   ├── crud_views_workflow/         # FSM forms, execution, audit model/migrations
│   ├── crud_views_polymorphic/      # Content-type selection and subtype CRUD
│   ├── crud_views_guardian/         # Object/queryset permission integration
│   └── crud_views_experimental/     # Explicitly installed experimental app
│       ├── navigation/             # Declarations, resolver, render/integration
│       ├── templatetags/            # Navigation tags
│       └── templates/              # Navigation navbar/tree partials
├── tests/
│   ├── test1/                      # Main pytest/Django fixture project
│   ├── js/                         # JavaScript tests
│   ├── js-integration/             # Python-to-browser config integration tests
│   └── browser/                    # Browser acceptance harnesses and servers
├── examples/bootstrap5/            # Runnable consumer project and feature demos
├── docs/                           # MkDocs tutorials, references and assets
├── scripts/                        # Distribution, i18n and browser utilities
├── requirements/                   # Test and demo dependency files
├── .github/                        # CI/release workflows and issue templates
├── .planning/                      # GSD planning and codebase maps
├── superpowers/                    # Specs, plans, notes and archived evidence
├── pyproject.toml                  # Distribution, dependencies and Python tooling
├── noxfile.py                      # Python/Django verification matrix
├── taskfile.yaml                   # Development commands
├── package.json                   # JavaScript scripts and dependencies
└── mkdocs.yml                     # Documentation navigation and build settings
```

All Python distribution code lives under `src/`; repository-root directories with similar names in documentation are Python import names, not source paths. Package inclusion is configured in `pyproject.toml`.

## Directory Purposes

**Core app — `src/crud_views/`:**
- Purpose: Reusable CRUD behavior, presentation and Django integration.
- Contains: `apps.py`, `checks.py`, public modules, templates, static assets, tags, locale and commands.
- Key files: `src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/view/base.py`, `src/crud_views/lib/views/__init__.py`, `src/crud_views/templatetags/crud_views.py`.
- Put narrowly shared behavior in an existing focused module; this package has no generic service or repository layer (`src/crud_views/lib/`).

**Configuration, authorization and diagnostics — `src/crud_views/lib/`:**
- Purpose: Cross-view configuration and bounded reusable behavior.
- Contains: `settings.py`, `ancestor_policy.py`, `ancestors.py`, `ancestor_db.py`, `link_access.py`, `access_trace.py`, `access_trace_runner.py`, `manage_report.py`, `resource.py`.
- Key files: `src/crud_views/lib/settings.py` for the startup singleton; `src/crud_views/lib/link_access.py` for public link checks; `src/crud_views/lib/resource.py` for non-ORM row providers.
- Presentation configuration lives beside these in `assets.py`, `pipeline.py`, `icons.py`, `button_classes.py`, `data_prefix.py`, `js_config.py`, `breadcrumb.py`, `navbar.py`.

**Object detail — `src/crud_views_object_detail/`:**
- Purpose: Rich detail presentation independent of core DetailView implementation.
- Contains: Property/link/badge configuration, presentation/resolvers, mixin/views, templates and tags.
- Key files: `src/crud_views_object_detail/lib/config.py`, `src/crud_views_object_detail/lib/presentation.py`, `src/crud_views_object_detail/lib/resolvers.py`, `src/crud_views_object_detail/lib/mixins.py`.
- Public convenience imports live in `src/crud_views_object_detail/lib/__init__.py` and resolve lazily.

**Workflow — `src/crud_views_workflow/`:**
- Purpose: FSM transition UI, validated transactional execution and audit history.
- Contains: Models, migrations, forms, widgets, mixins, views, checks and presentation assets.
- Key files: `src/crud_views_workflow/models.py`, `src/crud_views_workflow/lib/execution.py`, `src/crud_views_workflow/lib/views.py`, `src/crud_views_workflow/lib/mixins.py`.
- Public convenience imports in `src/crud_views_workflow/lib/__init__.py` resolve lazily so model mixins remain import-safe.

**Polymorphic — `src/crud_views_polymorphic/`:**
- Purpose: Integrate subtype model selection and subtype-specific forms.
- Contains: One module per CRUD operation, content-type selection and shared utilities.
- Key files: `src/crud_views_polymorphic/lib/create_select.py`, `src/crud_views_polymorphic/lib/utils.py`, `src/crud_views_polymorphic/lib/__init__.py`.

**Guardian — `src/crud_views_guardian/`:**
- Purpose: Object permissions, collection filtering and strict ancestor permission providers.
- Contains: ViewSet subclass, mixins, views, checker helper, ancestor adapter, checks and manage templates.
- Key files: `src/crud_views_guardian/lib/viewset.py`, `src/crud_views_guardian/lib/mixins.py`, `src/crud_views_guardian/lib/permissions.py`, `src/crud_views_guardian/lib/ancestors.py`.
- Use explicit module imports; `src/crud_views_guardian/lib/__init__.py` has no curated export collection.

**Experimental — `src/crud_views_experimental/`:**
- Purpose: Explicitly opt-in navigation declarations and rendering.
- Contains: Settings-safe public records and integration exports in `navigation/__init__.py`; private `_integration.py`, `_resolver.py`, `_routes.py`, `_identity.py`, `_render.py`, `_diagnostics.py`.
- Key files: `src/crud_views_experimental/apps.py`, `src/crud_views_experimental/navigation/__init__.py`, `src/crud_views_experimental/templatetags/crud_views_experimental_navigation.py`.
- Templates are isolated under `src/crud_views_experimental/templates/crud_views_experimental/navigation/`; do not place experimental tree behavior in stable navbar modules.

**Tests — `tests/`:**
- Purpose: Exercise Python behavior, templates, import boundaries, JavaScript and browser interactions.
- Contains: The configured test project in `tests/test1/`, JavaScript suites in `tests/js/`, integration cases in `tests/js-integration/`, browser harnesses in `tests/browser/`.
- Key files: `tests/test1/conftest.py`, `tests/test1/app/models.py`, `tests/test1/app/views.py`, `tests/test1/app/urls.py`, `tests/test1/project/urls.py`.
- Object-detail-specific fixtures also live in `tests/test1/od/` and `tests/test1/od_app/`.

**Runnable examples — `examples/bootstrap5/`:**
- Purpose: A real consumer Django project and feature-focused demos.
- Contains: Shared host `project/`, foundational `library/`, and apps such as `nested/`, `guardian_demo/`, `navigation_demo/`, `object_detail/`, `formsets/`, `resources/`, `workflow/`, `bulk_selection/`, `theming/`.
- Key files: `examples/bootstrap5/manage.py`, `examples/bootstrap5/project/urls.py`, `examples/bootstrap5/project/features.py`, `examples/bootstrap5/project/seeding.py`.
- Feature apps own their models, forms, views, URLconfs, seed functions, tests and teaching templates.

**Documentation — `docs/`:**
- Purpose: Published tutorials, reference contracts and migration guidance.
- Contains: `getting_started/`, `reference/`, `experimental/`, screenshots and theme material.
- Key files: `docs/reference/request_lifecycle.md`, `docs/reference/nested.md`, `docs/reference/link_access.md`, `docs/reference/navbar.md`, `docs/experimental/navigation.md`, `docs/migrating-1.0.md`.
- Consumer API policy: `docs/development/stability.md` declares canonical imports and stable/provisional/internal boundaries; `docs/reference/template_tags.md` is the tiered tag catalogue. Use these when deciding which names to expose or override.
- Base-template recipes: `docs/reference/templates.md` specifies a project-owned site base and CRUD layout, stable layout blocks, and required host placement of asset/config/message tags. The global layout check lives in `src/crud_views/lib/settings.py`.
- Migration entry point: `docs/migrating-1.0.md` starts with audience, checks and silent breaks, then groups changes by application area. `tests/docs_navigation.py` verifies published heading IDs, leading TOC coverage and changelog fragment targets with MkDocs' renderer.

## Key File Locations

**Entry Points:**
- `src/crud_views/apps.py`: Register core Django checks.
- `src/crud_views/lib/viewset/__init__.py`: ViewSet/ParentViewSet imports, registry and generated endpoints.
- `src/crud_views/lib/views/__init__.py`: Curated core concrete view exports.
- `src/crud_views/lib/view/__init__.py`: CrudView, ViewContext, context-button and variant exports.
- `src/crud_views/lib/table/__init__.py`: Public table/column imports, including `NaturalDayColumn` and `NaturalTimeColumn`.
- `src/crud_views/lib/deletion.py`: Provisional custom deletion flow API; keep application authorization and transaction ownership explicit.
- `src/crud_views/templatetags/crud_views.py`: Rendering and presentation tags.
- `src/crud_views/templatetags/crud_views_formsets.py`: Formset rendering tags.
- `src/crud_views_experimental/navigation/__init__.py`: Experimental public declaration/resolution API.
- `src/crud_views/management/commands/cv_access.py`, `cv_manage_view.py`, `cv_assets.py` in the same directory: Access/configuration/asset inspection.
- `examples/bootstrap5/project/wsgi.py`, `examples/bootstrap5/project/asgi.py`: Example server entry points.

**Configuration:**
- `pyproject.toml`: Package build, extras, Ruff, pytest and coverage configuration.
- `src/crud_views/lib/settings.py`: Core settings; experimental named navigation settings are read by `src/crud_views_experimental/navigation/_integration.py`.
- `src/crud_views/lib/settings.py`: `_layout_definitely_lacks_content()` supports global layout warning `crud_views.W111`; the `crud_views_settings` singleton is internal rather than an application configuration API.
- `src/crud_views_object_detail/lib/conf.py`: Object-detail settings support.
- `noxfile.py`, `taskfile.yaml`: Python environment matrix and commands.
- `vitest.config.js`, `vitest.integration.config.js`, `package.json`: JavaScript verification configuration.
- `mkdocs.yml`, `.readthedocs.yaml`: Documentation build configuration.
- `render.yaml`, `.github/workflows/demo.yml`: Example deployment configuration.

**Core Logic:**
- `src/crud_views/lib/view/meta.py`: Definition-time concrete view registration.
- `src/crud_views/lib/view/base.py`: ViewSet-to-Django integration and permission mixin.
- `src/crud_views/lib/ancestors.py`, `src/crud_views/lib/ancestor_db.py`: Ordered authorization, relation scoping and nested database boundaries.
- `src/crud_views/lib/link_access.py`: Public tri-state decisions and shared internal link evaluation.
- `src/crud_views/lib/view/buttons.py`, `src/crud_views/lib/view/action_menu.py`: Context buttons and action grouping.
- `src/crud_views/lib/views/mixins.py`: Standard POST and transactional hook pipeline.
- `src/crud_views/lib/deletion.py`, `src/crud_views/lib/views/delete.py`: Deletion inspection, protection and execution.
- `src/crud_views/lib/formsets/formsets.py`, `src/crud_views/lib/formsets/mixins.py`: Formset tree and view integration.
- `src/crud_views/lib/conditional/queryset.py`: Conditional queryset behavior.
- `src/crud_views/lib/bulk/__init__.py`: Bulk selection review and execution.

**Testing:**
- `tests/test1/test_crud.py`: Main CRUD behavior.
- `tests/test1/test_public_api_surface.py`, `tests/test1/test_import_safety.py`: Public imports and Django initialization boundaries.
- `tests/test1/test_stability_doc.py`, `tests/test1/test_template_tag_catalogue.py`: Canonical public declarations, API tiers, and tag documentation coverage.
- `tests/test1/test_base_template_docs.py`, `tests/test1/test_settings_checks.py`: Rendered host template recipes and W111's inheritance boundaries.
- `tests/docs_navigation.py`: Docs-only unittest coverage for migration guide navigation and published fragment compatibility; run with `python -m unittest tests.docs_navigation` in the docs environment.
- `tests/test1/test_ancestor_authorization.py`, `tests/test1/test_ancestor_boundaries.py`, `tests/test1/test_ancestor_databases.py`: Nested authorization, scoping and supported database behavior.
- `tests/test1/test_public_link_access.py`, `tests/test1/test_link_access_matrix.py`: Link contract and consumer parity.
- `tests/test1/test_experimental_navigation.py`, `tests/test1/test_experimental_navigation_access.py`, `tests/test1/test_experimental_navigation_registry.py`: Navigation resolution/access/integration.
- `tests/browser/experimental-navigation.cjs`, `tests/browser/experimental_navigation_server.py`: Browser navigation harness and fixture server.
- `scripts/check_dist.py`, `scripts/check_navigation_dist.py`, `scripts/check_experimental_install.py`: Distribution/install checks.

## Naming Conventions

**Files:**
- Use snake_case modules grouped by responsibility: `src/crud_views/lib/link_access.py`, `src/crud_views/lib/view/label_mode.py`.
- Concrete operations use matching filenames: `create.py`, `update.py`, `delete.py` in `src/crud_views/lib/views/`.
- Pair full and content templates: `src/crud_views/templates/crud_views/view_create.html` and `view_create.content.html`; snippets and tag partials have their own subdirectories.
- Private experimental implementation modules start with underscores; consumers import the public `src/crud_views_experimental/navigation/__init__.py` API.
- Python tests use `test_<behavior>.py`; browser harnesses use `.cjs` and paired `*_server.py` files (`tests/test1/`, `tests/browser/`).

**Directories:**
- Use `crud_views_<extension>` for distributable extension apps under `src/`.
- Keep `lib/` for Python behavior, `templates/<namespace>/` for reusable templates and `static/<namespace>/` for assets (`src/crud_views/`).
- Example app directories describe the showcased feature (`examples/bootstrap5/context_buttons/`, `examples/bootstrap5/navigation_demo/`).

## Where to Add New Code

**New Feature:**
- Primary code: Choose the narrow existing module under `src/crud_views/lib/`; view operations belong in `src/crud_views/lib/views/`.
- Tests: Add behavior-focused cases under `tests/test1/`; add fixture declarations to `tests/test1/app/` only when needed.
- Documentation: Add/update the matching page under `docs/reference/`; consumer examples belong in a feature app under `examples/bootstrap5/`.
- Keep developer ownership and bounded opt-in behavior explicit, following `CLAUDE.md`.

**New Component/Module:**
- Core CBV: Define it in `src/crud_views/lib/views/`, preserving the CrudView bridge and cooperative hooks, then expose supported concrete imports in `src/crud_views/lib/views/__init__.py`.
- Consumer helper exports: Use the canonical package (`src/crud_views/lib/views/__init__.py`, `src/crud_views/lib/view/__init__.py`, `src/crud_views/lib/table/__init__.py`) and declare its tier/import in `docs/development/stability.md`. Preserve identity with the implementation symbol and cover it in `tests/test1/test_public_api_surface.py`.
- View support type: Use `src/crud_views/lib/view/`; export public support types through its `__init__.py`.
- Extension behavior: Keep it in the owning `src/crud_views_<extension>/lib/`; preserve lazy exports in workflow/object detail.
- Experimental navigation behavior: Use `src/crud_views_experimental/navigation/`; preserve settings-safe public imports and explicit resolution.
- Form/formset behavior: Use `src/crud_views/lib/crispy/`, `formsets/` or `conditional/` according to the existing execution/rendering boundary.

**Utilities:**
- Shared helpers: Extend a focused module such as `src/crud_views/lib/ancestor_db.py`, `link_access.py`, `session.py` or `assets.py`.
- Preserve the leaf import constraints of `src/crud_views/lib/resource.py` and `src/crud_views/lib/ancestor_policy.py`; do not import ViewSet back into those modules.
- Link decisions belong in `src/crud_views/lib/link_access.py`; actual nested request authorization stays in `src/crud_views/lib/ancestors.py`.

**Presentation and Browser Behavior:**
- Core HTML: `src/crud_views/templates/crud_views/`; extension HTML stays in its extension template directory.
- Host layout examples: Keep runnable project templates in `examples/bootstrap5/project/templates/project/`; keep reusable site-base/CRUD-layout recipes in `docs/reference/templates.md`. Stock content needs an inherited `cv_content` block, and W111 inspects only the configured global fallback (`src/crud_views/lib/settings.py`).
- Shared rendering tags: `src/crud_views/templatetags/crud_views.py`; formset-specific tags: `crud_views_formsets.py` in the same directory.
- CSS/JavaScript: `src/crud_views/static/crud_views/css/` and `js/`; asset delivery is declared via `src/crud_views/lib/assets.py`.
- Preserve adapter/event/data configuration contracts in `src/crud_views/static/crud_views/js/adapters.js`, `src/crud_views/lib/data_prefix.py` and `src/crud_views/lib/js_config.py`.
- Add meaningful JavaScript tests under `tests/js/` or `tests/js-integration/`; browser interactions belong under `tests/browser/`.
- Public tags: Update the tiered catalogue in `docs/reference/template_tags.md` and policy in `docs/development/stability.md` when changing the consumer contract. Reference coverage does not promote an internal or provisional tag to stable.
- Migration guidance: Keep changes in the relevant area of `docs/migrating-1.0.md`, maintain changelog fragment links and the leading TOC, and follow the breaking-entry rule in `CLAUDE.md`. Validate navigation using `tests/docs_navigation.py`.

## Special Directories

**`src/crud_views_workflow/migrations/`:**
- Purpose: WorkflowInfo schema changes.
- Generated: Django-generated migrations with committed source.
- Committed: Yes. Consumer model migrations stay in their own apps, such as `examples/bootstrap5/library/migrations/`.

**`src/*/locale/` and `examples/bootstrap5/locale/`:**
- Purpose: Translation catalogs and compiled messages.
- Generated: Extraction/compilation output with maintained translation source.
- Committed: Catalogs and compiled files are present in tracked source; use `scripts/check_i18n.py` for project checks.

**`.planning/codebase/` and `superpowers/`:**
- Purpose: Architecture maps and durable workflow/design evidence.
- Generated: Maps are agent-maintained; specs/notes combine authored and generated artifacts.
- Committed: Yes. Refresh map files according to the main-branch sequencing rule in `CLAUDE.md`.

**`.venv/`, `.nox/`, `node_modules/`, `dist/`, `site/`:**
- Purpose: Local environments, dependencies and generated build output.
- Generated: Yes.
- Committed: No; exclusions are recorded in `.gitignore`. Do not place implementation here.

**`examples/bootstrap5/staticfiles/`:**
- Purpose: Collected static deployment output.
- Generated: Yes.
- Committed: No; ignored in `.gitignore`. Edit package/example source assets instead.

---

*Structure analysis: 2026-12-05*
