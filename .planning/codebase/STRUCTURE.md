---
last_mapped_commit: d7ccbe432b8f85a12713c7d02024cd793a77759d
last_mapped_at: 2026-12-21
---
# Codebase Structure

**Analysis Date:** 2026-12-21

## Directory Layout

```text
django-crud-views/
├── src/
│   ├── crud_views/                # Core app and Bootstrap 5 presentation
│   │   ├── lib/
│   │   │   ├── viewset/           # Registry, routes, parent edges
│   │   │   ├── view/              # Base mixin, metaclass, action/context data
│   │   │   ├── views/             # Concrete CBVs and integration mixins
│   │   │   ├── crispy/            # Forms, layouts and themed controls
│   │   │   ├── table/             # tables2 tables and link/action columns
│   │   │   ├── formsets/          # Nested form declarations/rendering/persistence
│   │   │   ├── conditional/       # Toggle/group/queryset policies
│   │   │   └── bulk/              # Current-page selection and bulk forms
│   │   ├── management/commands/   # Diagnostic/admin CLIs
│   │   ├── templates/crud_views/  # Pages, content templates and rendering leaves
│   │   ├── templatetags/          # Django rendering/configuration tags
│   │   ├── static/crud_views/     # Shared CSS and browser scripts
│   │   └── locale/                # Core translation catalogs
│   ├── crud_views_object_detail/  # Property-grid detail views and layouts
│   ├── crud_views_workflow/       # FSM forms, transitions, audit model/migrations
│   ├── crud_views_polymorphic/    # Polymorphic form selection and views
│   ├── crud_views_guardian/       # Object permissions and provider-specific views
│   └── crud_views_experimental/   # Explicitly installed experimental navigation
├── tests/
│   ├── test1/                     # Configured Django integration/unit test project
│   ├── lib/helper/                # Shared test factories and DOM helpers
│   ├── js/                        # Vitest component/runtime tests
│   ├── js-integration/            # JavaScript tests using Python-rendered HTML
│   └── browser/                   # Browser evidence scripts and local Django servers
├── examples/bootstrap5/           # Runnable demo and independent example tests
├── docs/
│   ├── getting_started/           # Six-part executable tutorial and screenshots
│   ├── reference/                 # API and theme/browser contract inventories
│   ├── development/               # Stability and translation policies
│   └── experimental/              # Experimental API documentation
├── scripts/                      # Distribution, docs, CI and maintenance helpers
├── requirements/                 # Dependency constraint inputs
├── .github/workflows/            # CI and deployment automation
├── .planning/                    # GSD project artifacts and codebase maps
├── superpowers/                  # Design notes, specifications and plans
├── pyproject.toml                # Distribution, dependencies and Python tooling
├── noxfile.py                    # Python/Django matrix and specialized checks
├── package.json                  # JavaScript test scripts/dependencies
└── taskfile.yaml                 # Developer command shortcuts
```

## Directory Purposes

**`src/crud_views/lib/viewset/`:**
- Purpose: Own collection declarations and their global identity/routing.
- Contains: Pydantic `ViewSet`, `ParentViewSet`, PK regex inventory and the default-manager queryset shared by ORM views and ancestor lookup.
- Key files: `src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/viewset/parentviewset.py`, `src/crud_views/lib/viewset/path_regs.py`.

**`src/crud_views/lib/view/`:**
- Purpose: Shared endpoint behavior and action presentation data.
- Contains: `CrudView`, permission mixin, metaclass, contexts, buttons, cancel state, label modes and action splitting.
- Key files: `src/crud_views/lib/view/base.py`, `src/crud_views/lib/view/meta.py`, `src/crud_views/lib/view/buttons.py`, `src/crud_views/lib/view/button_data.py`.

**`src/crud_views/lib/views/`:**
- Purpose: Concrete combinations of shared behavior and Django generic CBVs.
- Contains: List/detail/create/update/delete/action/custom-form/card/child/manage views and table/filter/form/message mixins.
- Key files: `src/crud_views/lib/views/__init__.py`, `src/crud_views/lib/views/mixins.py`, `src/crud_views/lib/views/manage.py`, `src/crud_views/lib/views/create.py`.

**`src/crud_views/lib/`:**
- Purpose: Shared policies and focused integration modules outside concrete view classes.
- Contains: Ancestor authorization/database boundaries, resources, links, presentation registries, settings, access observations and report schema.
- Key files: `src/crud_views/lib/ancestors.py`, `src/crud_views/lib/ancestor_policy.py`, `src/crud_views/lib/ancestor_db.py`, `src/crud_views/lib/link_access.py`, `src/crud_views/lib/resource.py`, `src/crud_views/lib/manage_report.py`.

**`src/crud_views/lib/formsets/` and `src/crud_views/lib/conditional/`:**
- Purpose: Nested editing and server-enforced conditional form behavior.
- Contains: FormSet/FormSets declarations, mixins, compact rendering trees, toggle/group/queryset conditions and crispy layout objects.
- Key files: `src/crud_views/lib/formsets/formsets.py`, `src/crud_views/lib/formsets/mixins.py`, `src/crud_views/lib/formsets/render_tree.py`, `src/crud_views/lib/conditional/group.py`, `src/crud_views/lib/conditional/queryset.py`.

**`src/crud_views/templates/crud_views/`:**
- Purpose: Bootstrap presentation and same-name theme override targets.
- Contains: `view_<operation>.html` pages, `.content.html` bodies, snippets, formset layouts, modal fragments and `tags/` leaves.
- Key files: `src/crud_views/templates/crud_views/view_create.html`, `src/crud_views/templates/crud_views/view_create.content.html`, `src/crud_views/templates/crud_views/tags/cv_config.html`.
- Follow documented contexts and stable base/navbar/bulk contracts in `docs/reference/templates.md`; use `docs/reference/buttons.md` for button/form leaf projections.

**`src/crud_views/static/crud_views/`:**
- Purpose: Shared browser enhancement and component styling.
- Contains: Plain JavaScript scripts and CSS; browser adapters centralize direct UI-library calls.
- Key files: `src/crud_views/static/crud_views/js/adapters.js`, `src/crud_views/static/crud_views/js/viewset.js`, `src/crud_views/static/crud_views/js/formset.js`, `src/crud_views/static/crud_views/css/manage.css`.
- Consult `docs/reference/javascript.md` before changing initializers/events/data attributes and `docs/reference/theme.md` before changing CSS token fallback chains.

**Optional apps under `src/`:**
- `src/crud_views_object_detail/`: Configuration/resolution/presentation in `lib/`, named layout packs and property-type templates in `templates/crud_views_object_detail/`, tabs asset registered by `apps.py`.
- `src/crud_views_workflow/`: Transition policy and atomic execution in `src/crud_views_workflow/lib/execution.py`, refusal redisplay in `src/crud_views_workflow/lib/views.py` and `src/crud_views_workflow/lib/forms.py`, and the terminal-state conflict message in `src/crud_views_workflow/templates/crud_views_workflow/transition_conflict.html`. Audit storage lives in `src/crud_views_workflow/models.py` and `src/crud_views_workflow/migrations/`, with startup checks in `src/crud_views_workflow/checks.py`.
- `src/crud_views_polymorphic/`: Separate `lib/create_select.py`, `lib/create.py`, `lib/update.py`, `lib/detail.py`, `lib/delete.py` view modules.
- `src/crud_views_guardian/`: `lib/viewset.py`, `lib/mixins.py`, `lib/permissions.py`, `lib/ancestors.py` and `lib/views.py`; Guardian-specific checks live in `checks.py`.
- `src/crud_views_experimental/`: Pure navigation declaration/result records in `navigation/__init__.py`, private resolver/render/integration modules alongside them, separate templates/static assets and app-owned check registration in `apps.py`.

**`examples/bootstrap5/`:**
- Purpose: Runnable host application demonstrating public library composition.
- Contains: `project/` shell/settings/routes/seeding; feature apps such as `library/`, `nested/`, `guardian_demo/`, `workflow/`, `formsets/`, `queryset_conditional/`, `navigation_demo/` and `theming/`.
- Key files: `examples/bootstrap5/manage.py`, `examples/bootstrap5/project/settings.py`, `examples/bootstrap5/project/urls.py`, `examples/bootstrap5/library/views.py`.
- Keep example-only models/providers/layout decisions in their feature app; `examples/bootstrap5/project/navigation.py` and `examples/bootstrap5/project/features.py` own demo catalogue integration.
- `examples/bootstrap5/theming/views.py`, `templates/theming/index.html`, `urls.py` and `tests.py` own the public `/theming/` showcase. `examples/bootstrap5/project/navigation.py` promotes its catalogue entry to a trailing root link; preserve existing navigation order and public access.
- Keep the four canonical gallery PNGs in `docs/assets/theming/`; `examples/bootstrap5/project/settings.py` exposes this directory through the `theming` static prefix. Store capture provenance and manual refresh instructions in `examples/bootstrap5/theming/CAPTURES.md`, outside the static directory. `docs/reference/theme.md` embeds the same images; `docs/reference/templates.md` links to the gallery.

**`docs/getting_started/`:**
- Purpose: The published tutorial's authoritative checkpoint source.
- Contains: `tutorial-1-setup.md` through `tutorial-6-books.md`, overview/demo guidance, and tutorial previews and screenshots in `docs/getting_started/assets/`.
- Key files: `docs/getting_started/tutorial-1-setup.md`, `docs/getting_started/tutorial-6-books.md`, `examples/bootstrap5/test_tutorial_checkpoints.py`.
- The checkpoint test reads `<!-- cv-tutorial: part-N path -->` and settings markers immediately before fenced blocks, accepts a fixed path allowlist and requires all six stages. It materializes independent installed-package projects; there is no separate checked-in tutorial project directory.

**`scripts/`:**
- Purpose: Maintainer tooling for distribution checks, documentation assets and example verification.
- Key files: `scripts/check_dist.py`, `scripts/generate_screenshots.py`, `scripts/crawl_example.py`.
- The example crawler provisions a disposable copy of the demo data and exercises ordinary links with Chromium. Its Python boundary checks live in `tests/test1/test_crawl_example.py`, and browser cases live in `scripts/test_crawl_example_browser.py`.

## Key File Locations

**Entry Points:**
- `src/crud_views/apps.py`: Core check registration on Django startup.
- `src/crud_views/lib/viewset/__init__.py`: ViewSet construction, named registry and generated routes.
- `src/crud_views/lib/views/__init__.py`: Concrete view exports.
- `src/crud_views/templatetags/crud_views.py`: Rendering/configuration/navigation template tags.
- `src/crud_views/templatetags/crud_views_formsets.py`: Formset tags.
- `src/crud_views/management/commands/cv_manage_view.py`: Typed manage report export.
- `src/crud_views/management/commands/cv_access.py`: Access observation command.
- `examples/bootstrap5/manage.py`: Runnable example's Django command entry point.

**Configuration:**
- `pyproject.toml`: Six packaged apps, dependency extras, hatchling, ruff and version management.
- `src/crud_views/lib/settings.py`: `CRUD_VIEWS_*` settings adapter and singleton.
- `src/crud_views/lib/assets.py`, `src/crud_views/lib/pipeline.py`: Asset registration and optional pipeline source integration.
- `src/crud_views/lib/icons.py`, `src/crud_views/lib/button_classes.py`: Semantic icons and class-key registration/lookup.
- `src/crud_views/lib/button_classes.py`: Stock card outline classes and layered `location:slot[:mode]` lookup; `docs/reference/buttons.md` owns semantic-variant and visual-emphasis guidance.
- `src/crud_views/lib/js_config.py`, `src/crud_views/lib/data_prefix.py`: Startup browser namespace/placement/prefix settings.
- `src/crud_views/lib/view/label_mode.py`: Theme label floors and resolution.
- `mkdocs.yml`: Documentation structure/build configuration.
- `package.json`, `vitest.config.js`, `vitest.integration.config.js`: JavaScript scripts and suite configuration.
- `noxfile.py`, `taskfile.yaml`: Python environments and developer tasks.

**Core Logic:**
- `src/crud_views/lib/view/base.py`: Shared endpoint lifecycle and permissions.
- `src/crud_views/lib/viewset/__init__.py`, `src/crud_views_guardian/lib/viewset.py`: Default-manager queryset construction and Guardian's object-permission queryset helper. `docs/reference/querysets.md` explains where to add overrides and how to preserve ancestor scope.
- `src/crud_views/lib/ancestors.py`, `src/crud_views/lib/ancestor_db.py`: Nested authorization, relation scoping and database constraints.
- `src/crud_views/lib/views/mixins.py`: Form processing, messages, table/filter/session behavior.
- `src/crud_views/lib/views/delete.py`, `src/crud_views/lib/deletion.py`: Delete execution and protected/restricted dependency presentation.
- `src/crud_views/lib/bulk/__init__.py`: Selection mixin, confirmation form and permission-required bulk action view.
- `src/crud_views/lib/views/manage.py`, `src/crud_views/lib/manage_report.py`: Diagnostic collection and versioned report representation.
- `src/crud_views/lib/access_trace.py`, `src/crud_views/lib/access_trace_runner.py`, `src/crud_views/lib/access_trace_export.py`: Context-local observation, execution and export.

**System Checks:**
- `src/crud_views/checks.py`: Core registration; URLconf readiness, global/cross-declaration and integration checks.
- `src/crud_views/lib/check.py`: Reusable check objects and declaration-introspection helpers.
- `src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/view/base.py`: Checks owned by ViewSet/view classes.
- `src/crud_views_guardian/checks.py`, `src/crud_views_workflow/checks.py`: Provider-owned integration checks.
- `src/crud_views_experimental/apps.py`, `src/crud_views_experimental/navigation/_integration.py`: Explicitly installed navigation checks.
- `docs/reference/check_ids.md`: Stable check-ID inventory.

**Testing:**
- `tests/conftest.py`: Optional cross-subtree access recorder fixture.
- `tests/test1/conftest.py`: Programmatic Django settings and shared fixtures.
- `tests/test1/app/models.py`, `tests/test1/app/views.py`, `tests/test1/project/urls.py`: Core test application declarations and routing.
- `tests/lib/helper/`: User, Guardian, form, icon and HTML helpers.
- `tests/test1/test_button_classes.py`, `tests/test1/test_card.py`: Class-table defaults and rendered card emphasis; `tests/test1/golden/action_menus/` stores action-menu markup snapshots.
- `tests/test1/test_default_managers.py`: Core and Guardian row visibility, nested scope and ordering for models with custom managers.
- `tests/test1/test_workflow_concurrency.py`: Guarded and unguarded saves, transactional refusal handling and refreshed workflow presentation.
- `tests/test1/changelog.py`, `tests/test1/test_changelog.py`: Shared release-section reader and changelog regression checks.
- `tests/js/`, `tests/js-integration/`: Browser-runtime unit and rendered-markup integration tests.
- `tests/browser/`: Browser scenarios, fixtures, local Django servers and evidence tooling.
- `examples/bootstrap5/test_tutorial_checkpoints.py`: Fixed-format tutorial extraction and child-process installed-package verification.
- `examples/bootstrap5/project/test_demo.py`, feature-app `tests.py`: Example-only behavior.

## Naming Conventions

**Files:**
- Use focused snake_case Python modules: `src/crud_views/lib/link_access.py`, `src/crud_views/lib/formsets/render_tree.py`.
- Use `test_<behavior>.py` for focused Python tests and `<feature>.test.js` for Vitest tests: `tests/test1/test_cancel_navigation.py`, `tests/js/modal.test.js`.
- Use `view_<key>.html` plus `view_<key>.content.html` for stock page/content pairs: `src/crud_views/templates/crud_views/view_create.html`.
- Use component script filenames inside app-namespaced static directories: `src/crud_views/static/crud_views/js/toggle.js`.

**Directories:**
- Keep importable packages in `src/` and name optional apps `crud_views_<capability>` (`pyproject.toml`).
- Keep template/static namespaces aligned with app ownership; Guardian's manage override deliberately uses the shared `crud_views/` template namespace (`src/crud_views_guardian/templates/crud_views/view_guardian_manage.html`).
- Place example apps under `examples/bootstrap5/<feature>/`; mirror standalone browser needs with fixtures in `tests/browser/templates/<feature>/`.

## Where to Add New Code

**New Feature:**
- Primary code: Add to its existing owner under `src/crud_views/lib/` or the matching extension's `lib/`. Follow the bounded opt-in rule in `CLAUDE.md`.
- Tests: Add focused `tests/test1/test_<feature>.py`; add browser-runtime coverage in `tests/js/` when behavior has a browser owner.
- Demo: Add/extend a feature app under `examples/bootstrap5/`, then wire the example shell through `examples/bootstrap5/project/features.py`, `urls.py` and `seeding.py` as needed.
- Documentation: Add/update the relevant `docs/reference/` page and canonical public-surface inventory in `docs/development/stability.md` when introducing documented API.

**New Component/Module:**
- Concrete CBV: `src/crud_views/lib/views/<operation>.py`; expose intended public names through `src/crud_views/lib/views/__init__.py`.
- Shared view hooks/action data: `src/crud_views/lib/view/`; preserve the registration behavior in `src/crud_views/lib/view/meta.py`.
- ORM row scope: Override `get_queryset` on one view for a local filter or on a `ViewSet` subclass for shared visibility. Keep shared core defaults in `src/crud_views/lib/viewset/__init__.py` and provider filtering in `src/crud_views_guardian/lib/`. Consult `docs/reference/querysets.md` for nested and bulk scope.
- Workflow execution: Keep model and comment validation, save and audit behavior in `src/crud_views_workflow/lib/execution.py`; keep bound-form redisplay in `src/crud_views_workflow/lib/views.py`, `src/crud_views_workflow/lib/forms.py` and the workflow templates.
- Permission provider integration: Keep provider logic in `src/crud_views_guardian/lib/` and checks in `src/crud_views_guardian/checks.py` when Guardian owns it.
- Experimental navigation: Keep declarations/resolution/rendering in `src/crud_views_experimental/navigation/`; retain explicit app installation and experimental tier.
- Object-detail layout: Add group/property/optional object templates under `src/crud_views_object_detail/templates/crud_views_object_detail/layouts/<layout>/`; consult `docs/reference/object_detail_layout_packs.md`.

**Utilities:**
- Shared helpers: Add focused modules under `src/crud_views/lib/`; keep `src/crud_views/lib/resource.py` a leaf with no ViewSet imports.
- Test helpers: `tests/lib/helper/`; do not move example-specific behavior into the distribution.
- Theme integrations: Use public registration APIs in `src/crud_views/lib/assets.py`, `icons.py`, `button_classes.py`, `__init__.py` and `view/label_mode.py`; place theme overrides in the theme app's `templates/crud_views/`.
- Action emphasis: Change class-table defaults or theme/project overrides through `src/crud_views/lib/button_classes.py`; follow `docs/reference/buttons.md` and `docs/reference/theme.md`. Preserve semantic variants and verify both slot values in `tests/test1/test_button_classes.py` and rendered card actions in `tests/test1/test_card.py`.
- Client behavior: `src/crud_views/static/crud_views/js/`; put UI-library calls in `adapters.js` and keep documented initializer/config contracts in `docs/reference/javascript.md`.
- Tutorial edits: Change marked fences in `docs/getting_started/tutorial-*.md` and update `examples/bootstrap5/test_tutorial_checkpoints.py` only when the fixed checkpoint contract requires it.

## Special Directories

**`src/crud_views_workflow/migrations/`:**
- Purpose: Schema for workflow audit data; core `src/crud_views/migrations/` contains only its package initializer.
- Generated: Migration operations are Django-generated and maintained as source.
- Committed: Yes.

**`src/*/locale/` and `examples/bootstrap5/locale/`:**
- Purpose: Per-owner PO/MO translation catalogs.
- Generated: PO sources are maintained; MO files are compiled.
- Committed: Catalogs include tracked PO/MO pairs; see `docs/development/i18n.md`.

**`docs/getting_started/assets/` and `docs/reference/screenshots/`:**
- Purpose: Published screenshots and GIFs. The shared demo animation at `docs/getting_started/assets/readme-demo.gif` is used by `README.md` and `docs/index.md`, and `docs/getting_started/assets/tutorial-*-preview.gif` files belong to the six tutorial checkpoints.
- Generated: Captured image artifacts.
- Committed: Yes.

**`.planning/` and `superpowers/`:**
- Purpose: Workflow state/maps and design notes respectively; developer constraints are referenced from `CLAUDE.md`.
- Generated: Mixed agent-maintained and authored Markdown/JSON.
- Committed: Selected project artifacts; excluded from distribution by `pyproject.toml`.

**`site/`, `dist/`, `node_modules/`, `__pycache__/`:**
- Purpose: Built documentation, distributions, installed JavaScript dependencies and Python caches.
- Generated: Yes.
- Committed: No; consult `.gitignore` and the explicit source-distribution allowlist in `pyproject.toml`.

---

*Structure analysis: 2026-12-21*
