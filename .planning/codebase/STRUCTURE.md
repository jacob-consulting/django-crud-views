---
last_mapped_commit: 1013392c16a752a5db52e84dba7a9d79768696ef
last_mapped_at: 2026-12-01
---
# Codebase Structure

**Analysis Date:** 2026-12-01

## Directory Layout

```text
django-crud-views/
├── src/
│   ├── crud_views/                    # Core Django app
│   │   ├── lib/
│   │   │   ├── viewset/               # Registry, routes and parent declarations
│   │   │   ├── view/                  # Base view and presentation/action contracts
│   │   │   ├── views/                 # Concrete generic views and lifecycle mixins
│   │   │   ├── crispy/                # Form helpers, layouts and buttons
│   │   │   ├── formsets/              # Nested editing and render trees
│   │   │   ├── conditional/           # Conditional fields/formsets and queryset conditions
│   │   │   ├── table/                 # django-tables2 helpers
│   │   │   └── bulk/                  # Selection and bulk execution
│   │   ├── management/commands/       # Inspection/access/assets CLI
│   │   ├── templates/crud_views/      # Full pages, content partials, snippets and tags
│   │   ├── static/crud_views/         # Stable core CSS/JS
│   │   ├── templatetags/              # Stable CRUD and formset tags
│   │   └── locale/                   # Translation sources and compiled messages
│   ├── crud_views_object_detail/      # Property-grid detail adapter
│   ├── crud_views_workflow/           # FSM integration and audit models/migrations
│   ├── crud_views_polymorphic/        # Subtype-specific create/update/detail/delete
│   ├── crud_views_guardian/           # Object permissions and ancestor adapter
│   └── crud_views_experimental/       # Explicitly installed experimental Django app
│       ├── navigation/               # Declarations/resolution/rendering/diagnostics
│       ├── templatetags/             # Experimental navigation tag library
│       ├── templates/crud_views_experimental/navigation/ # Navigation render templates
│       └── static/crud_views_experimental/navigation/    # Opt-in navigation CSS/JS
├── tests/
│   ├── test1/                        # Django-configured Python suite and fixture apps
│   ├── lib/helper/                   # Shared fixture/test helpers
│   ├── js/                           # Vitest DOM/unit contracts
│   ├── js-integration/               # JS contracts using Python-generated configuration
│   └── browser/                      # Browser assertions, fixture servers and templates
├── examples/bootstrap5/              # Runnable demo project and feature applications
├── docs/                             # MkDocs tutorials, references and migration guide
├── scripts/                          # Distribution checks, screenshots and server helpers
├── requirements/                     # Demo/test requirement files
├── dev/                              # Local infrastructure configuration
├── .github/workflows/                # Automation definitions
├── .planning/                        # GSD state, phases and codebase maps
├── superpowers/                      # Design notes and supporting planning material
├── pyproject.toml                    # Python metadata/build/tool configuration
├── package.json                      # JavaScript test dependencies/scripts
├── noxfile.py                        # Python/Django test matrix
├── taskfile.yaml                     # Developer task entry points
└── mkdocs.yml                        # Documentation navigation and build configuration
```

## Directory Purposes

**Core package:**
- Purpose: Supply the reusable Django CRUD framework.
- Contains: Runtime code in `src/crud_views/lib/`, app/check initialization and distributable presentation resources.
- Key files: `src/crud_views/apps.py`, `src/crud_views/checks.py`, `src/crud_views/lib/settings.py`.
- Keep consuming-project business models out of `src/crud_views/`; examples belong in `examples/bootstrap5/`.

**Registry and views:**
- Purpose: Declare endpoint families and compose their request behavior.
- Contains: ViewSet/parent records in `src/crud_views/lib/viewset/`; shared base/action data in `src/crud_views/lib/view/`; concrete endpoints in `src/crud_views/lib/views/`.
- Key files: `src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/view/meta.py`, `src/crud_views/lib/view/base.py`, `src/crud_views/lib/views/mixins.py`.

**Authorization/data support:**
- Purpose: Centralize ancestor policy, request guards, explicit link access and data adapters.
- Contains: Focused modules directly under `src/crud_views/lib/`.
- Key files: `src/crud_views/lib/ancestor_policy.py`, `src/crud_views/lib/ancestors.py`, `src/crud_views/lib/ancestor_db.py`, `src/crud_views/lib/link_access.py`, `src/crud_views/lib/resource.py`.
- Keep Resource a leaf; do not import the viewset package or its submodules into `src/crud_views/lib/resource.py`.

**Forms, tables and conditions:**
- Purpose: Support crispy form layouts, nested editors, conditional inputs and table/list presentation.
- Contains: `src/crud_views/lib/crispy/`, `src/crud_views/lib/formsets/`, `src/crud_views/lib/conditional/`, `src/crud_views/lib/table/`, `src/crud_views/lib/bulk/`.
- Key files: `src/crud_views/lib/formsets/mixins.py`, `src/crud_views/lib/formsets/render_tree.py`, `src/crud_views/lib/conditional/group.py`, `src/crud_views/lib/conditional/queryset.py`, `src/crud_views/lib/table/columns.py`.

**Stable owner sections:**
- Purpose: Compose an owner identity and explicit owner/direct-child destinations using core APIs.
- Contains: `NavBar`, `NavItem`, `CrudViewNavBarMixin`, lazy permission filtering and active-state calculation in `src/crud_views/lib/navbar.py`.
- Tags: `cv_navbar`, `cv_navbar_identity`, and `cv_navbar_items` in `src/crud_views/templatetags/crud_views.py`.
- Templates: `src/crud_views/templates/crud_views/tags/navbar.html`, `navbar_identity.html`, and `navbar_items.html`.
- Reference: `examples/bootstrap5/navigation_demo/views.py` combines these core sections with an experimental tree.

**Experimental navigation:**
- Purpose: Keep opt-in destination trees in a separate Django app distributed alongside core.
- Activation: Add `crud_views_experimental` to `INSTALLED_APPS`; `src/crud_views_experimental/apps.py` owns check registration and experimental button-class slots. `src/crud_views/apps.py` activates core checks only.
- Packaging: `pyproject.toml` lists all six app directories in the wheel target; package inclusion and Django app activation are separate.
- Contains: Public records in `src/crud_views_experimental/navigation/__init__.py`; private integration, resolution, identity, routing, rendering and diagnostics modules alongside it.
- Key files: `src/crud_views_experimental/navigation/_integration.py`, `src/crud_views_experimental/navigation/_resolver.py`, `src/crud_views_experimental/navigation/_identity.py`, `src/crud_views_experimental/navigation/_routes.py`, `src/crud_views_experimental/navigation/_render.py`, `src/crud_views_experimental/navigation/_diagnostics.py`.
- Templates: `src/crud_views_experimental/templates/crud_views_experimental/navigation/`.
- Assets: `src/crud_views_experimental/static/crud_views_experimental/navigation/navigation.css`, `src/crud_views_experimental/static/crud_views_experimental/navigation/tree.js`.
- Tags: `src/crud_views_experimental/templatetags/crud_views_experimental_navigation.py`.
- Reference/demo: `docs/reference/experimental_navigation.md`, `examples/bootstrap5/navigation_demo/`.
- Keep providers and application queryset policy in `examples/bootstrap5/navigation_demo/navigation.py` or the consuming app, not in the resolver.

**Extension packages:**
- Purpose: Isolate integrations behind selected Django apps and view classes.
- Contains: Runtime code under each package's `lib/`; package-specific templates, tags, assets or migrations where needed.
- Key files: `src/crud_views_object_detail/lib/config.py`, `src/crud_views_object_detail/lib/resolvers.py`, `src/crud_views_object_detail/lib/presentation.py`.
- Key files: `src/crud_views_workflow/lib/views.py`, `src/crud_views_workflow/lib/execution.py`, `src/crud_views_workflow/models.py`.
- Key files: `src/crud_views_polymorphic/lib/create_select.py`, `src/crud_views_polymorphic/lib/utils.py`.
- Key files: `src/crud_views_guardian/lib/viewset.py`, `src/crud_views_guardian/lib/mixins.py`, `src/crud_views_guardian/lib/ancestors.py`.

**Presentation resources:**
- Purpose: Offer Bootstrap 5 defaults with replaceable templates and explicit content boundaries.
- Contains: Page wrappers and `view_*.content.html` in `src/crud_views/templates/crud_views/`; fragments in `snippets/`, `tags/`, `formsets/`, `modal/`, and `shared/`.
- Key files: `src/crud_views/templates/crud_views/view_list_table.html`, `src/crud_views/templates/crud_views/modal/content.html`, `src/crud_views/templates/crud_views/shared/js.html`.
- Extension presentation stays namespaced, such as `src/crud_views_object_detail/templates/crud_views_object_detail/layouts/`.

**Demo project:**
- Purpose: Provide runnable feature examples, documentation source and executable integration coverage.
- Contains: Host configuration in `examples/bootstrap5/project/`; independent feature apps beside it.
- Key files: `examples/bootstrap5/manage.py`, `examples/bootstrap5/project/settings.py`, `examples/bootstrap5/project/urls.py`, `examples/bootstrap5/project/features.py`.
- Project main menu: `examples/bootstrap5/project/navigation.py` builds from `project/features.py`; `project/settings.py` maps `CRUD_VIEWS_NAVS`, and `project/templates/project/nav.html` resolves/renders it explicitly.
- Navigation example: `examples/bootstrap5/navigation_demo/models.py`, `examples/bootstrap5/navigation_demo/navigation.py`, `examples/bootstrap5/navigation_demo/views.py`, `examples/bootstrap5/navigation_demo/tests.py`.
- Questionnaire owner sections and Help endpoints: `examples/bootstrap5/navigation_demo/views.py`; shared contextual Help content is `examples/bootstrap5/navigation_demo/templates/navigation_demo/help.html`.
- Questionnaire composition: `examples/bootstrap5/navigation_demo/templates/navigation_demo/crud_base.html` owns the owner header, sidebar tree, page h1, context actions and export; `base.html` wraps the ordinary list shell. `preview.html`, `workflow.html`, and `history.html` supply section content.
- Page heading composition: `examples/bootstrap5/project/templates/project/crud_views.html` and the questionnaire shell use core `cv_heading`/`cv_heading_icon` tags; customize the shell instead of placing structural headings inside label snippets.
- Demo seed coordination: `examples/bootstrap5/project/management/commands/seed.py`, `examples/bootstrap5/project/seeding.py`.

## Key File Locations

**Entry Points:**
- `src/crud_views/apps.py`: Core app initialization and check registration.
- `src/crud_views_experimental/apps.py`: Optional navigation app startup/check registration and button defaults.
- `src/crud_views/lib/viewset/__init__.py`: ViewSet construction, registry and generated routes.
- `src/crud_views/lib/view/meta.py`: Class-definition registration.
- `src/crud_views/lib/view/base.py`: Shared request lifecycle.
- `src/crud_views/management/commands/cv_manage_view.py`: Configuration report command.
- `src/crud_views/management/commands/cv_access.py`: Access inspection command.
- `examples/bootstrap5/project/wsgi.py`, `examples/bootstrap5/project/asgi.py`: Example deployment entry points.

**Configuration:**
- `pyproject.toml`: Distribution membership, Ruff, pytest and coverage configuration.
- `src/crud_views/lib/settings.py`: Core settings model and singleton.
- `src/crud_views_object_detail/lib/conf.py`: Object-detail settings.
- `src/crud_views_experimental/navigation/_integration.py`: Call-time CRUD_VIEWS_NAVS lookup.
- `src/crud_views_experimental/navigation/_diagnostics.py`: Call-time navigation diagnostic mode.
- `noxfile.py`, `taskfile.yaml`: Verification and development tasks.
- `vitest.config.js`, `vitest.integration.config.js`: JavaScript test suites.

**Core Logic:**
- `src/crud_views/lib/views/mixins.py`: Form-processing and list/table/filter mixins.
- `src/crud_views/lib/deletion.py`, `src/crud_views/lib/views/delete.py`: Delete preview/protection and execution.
- `src/crud_views/lib/view/action_menu.py`: Shared action-group preparation.
- `src/crud_views/lib/view/cancel.py`: Cancel origin and list-state restoration.
- `src/crud_views/lib/assets.py`, `src/crud_views/lib/pipeline.py`: Asset registry and lazy bundler sources.
- `src/crud_views/lib/access_trace.py`, `src/crud_views/lib/access_trace_runner.py`: Optional request/access tracing.
- `src/crud_views_experimental/navigation/_resolver.py`: Explicit navigation tree resolution.

**Testing:**
- `tests/test1/conftest.py`: In-memory Django test configuration.
- `tests/test1/app/models.py`, `tests/test1/app/views.py`, `tests/test1/app/urls.py`: Main fixture application.
- `tests/lib/helper/`: Shared user, form, icon and golden-data helpers.
- `tests/test1/test_experimental_navigation.py`: Navigation declaration/resolution contracts.
- `tests/test1/test_experimental_navigation_access.py`, `tests/test1/test_experimental_navigation_costs.py`: Authorization and query-cost coverage.
- `tests/js/experimental-navigation.test.js`: Navigation browser-module DOM behavior.
- `tests/browser/experimental_navigation_server.py`, `tests/browser/experimental-navigation.cjs`: Browser fixture server and browser checks.
- `scripts/check_dist.py`, `scripts/check_navigation_dist.py`: Distribution-content checks.
- `scripts/check_experimental_install.py`: Installed-wheel core-only versus experimental-app integration checks.

## Naming Conventions

**Files:**
- Use snake_case Python modules and `test_<behavior>.py`, as in `src/crud_views/lib/link_access.py` and `tests/test1/test_experimental_navigation_access.py`.
- Keep concrete CRUD operation modules named after the operation, such as `src/crud_views/lib/views/create.py`.
- Mark private experimental implementation modules with a leading underscore; keep public exports in `src/crud_views_experimental/navigation/__init__.py`.
- Use `view_<kind>.html` wrappers and `view_<kind>.content.html` content partials in `src/crud_views/templates/crud_views/`.
- Use `*.test.js` for Vitest tests and feature-named `*.cjs` browser scripts under `tests/js/` and `tests/browser/`.

**Directories:**
- Package integrations use `crud_views_<integration>`, such as `src/crud_views_guardian/`.
- Experimental navigation lives under its own package and resource namespace: `src/crud_views_experimental/navigation/`, `templates/crud_views_experimental/navigation/`, and `static/crud_views_experimental/navigation/`. Core navbar templates remain under `src/crud_views/templates/crud_views/tags/`.
- Demo applications use feature names, such as `examples/bootstrap5/navigation_demo/` and `examples/bootstrap5/conditional/`; use sibling feature directories as the placement guide.

## Where to Add New Code

**New Feature:**
- Primary core behavior: Choose the narrow existing module/subpackage under `src/crud_views/lib/`; put concrete view subclasses under `src/crud_views/lib/views/`.
- Tests: Add focused contracts in `tests/test1/test_<feature>.py` and reusable fixture data in `tests/test1/app/`.
- UI resources: Add namespaced templates in `src/crud_views/templates/crud_views/` and static files in `src/crud_views/static/crud_views/`; add DOM/browser coverage under `tests/js/` or `tests/browser/` as appropriate.
- Demonstration: Add or extend a feature app in `examples/bootstrap5/`; integrate it through `examples/bootstrap5/project/features.py` and project configuration.
- Reference: Add the user-facing contract under `docs/reference/` and link it from `mkdocs.yml`.

**New Component/Module:**
- Core mixin: Place beside the behavior it extends in `src/crud_views/lib/view/`, `src/crud_views/lib/views/` or the relevant form/table package.
- Integration behavior: Keep it in the appropriate `src/crud_views_<integration>/lib/` and export it through that package's existing API conventions.
- Stable owner sections: Extend `src/crud_views/lib/navbar.py`; its rendering belongs in `src/crud_views/templates/crud_views/tags/navbar*.html` and `src/crud_views/templatetags/crud_views.py`.
- Experimental navigation behavior: Keep public declarations/settings-safe imports in `src/crud_views_experimental/navigation/__init__.py`; put operational changes in the corresponding private module.
- Experimental navigation UI: Keep tags in `src/crud_views_experimental/templatetags/`, templates in `src/crud_views_experimental/templates/crud_views_experimental/navigation/` and static files in `src/crud_views_experimental/static/crud_views_experimental/navigation/`; activate checks only through its AppConfig.
- Navigation content customization: Override the content template using `examples/bootstrap5/navigation_demo/templates/navigation_demo/node_content.html` as the pattern.
- Property display configuration/resolution: Extend `src/crud_views_object_detail/lib/config.py` or `src/crud_views_object_detail/lib/resolvers.py`; layouts belong under its namespaced template directory.

**Utilities:**
- Shared helpers: Use a narrowly named module under `src/crud_views/lib/`, following `icons.py`, `assets.py` and `link_access.py`.
- Test-only helpers: Use `tests/lib/helper/`; keep browser server helpers in `tests/browser/`.
- Build/release checks: Use `scripts/`, following `scripts/check_dist.py` and `scripts/check_navigation_dist.py`.
- Breaking API documentation: Follow `CLAUDE.md`; a Breaking changelog entry also updates `docs/migrating-1.0.md` before 1.0.0.

## Special Directories

**`src/*/locale/`:**
- Purpose: Translation catalog sources and compiled messages.
- Generated: PO sources are maintained; MO files are compiled.
- Committed: Yes; see `src/crud_views/locale/de/LC_MESSAGES/django.po` and `django.mo`.

**`src/crud_views_workflow/migrations/`:**
- Purpose: Schema history for workflow persistence.
- Generated: Django-generated migrations are maintained source.
- Committed: Yes; keep model changes and migrations together with `src/crud_views_workflow/models.py`.

**`.planning/`:**
- Purpose: GSD planning, codebase maps and execution records.
- Generated: Mixed workflow-generated and maintained Markdown/JSON.
- Committed: Planning artifacts are tracked; local config/runtime state has exclusions in `.gitignore`.

**`site/`, `dist/`, `examples/bootstrap5/staticfiles/`:**
- Purpose: Documentation output, distribution artifacts and collected static files.
- Generated: Yes.
- Committed: No; excluded in `.gitignore`. Edit `docs/` and `src/` sources instead.

**`.venv/`, `.nox/`, `node_modules/`, `.worktrees/`:**
- Purpose: Local environments, dependencies and isolated checkouts.
- Generated: Yes.
- Committed: No; excluded in `.gitignore`. They are not primary codebase-map inputs.

---

*Structure analysis: 2026-12-01*
