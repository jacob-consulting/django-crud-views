---
last_mapped_commit: d90536802061b2b110b4dbca22f40759b9253cd9
last_mapped_at: 2026-12-26
---
# Codebase Structure

**Analysis Date:** 2026-12-26

## Directory Layout

```text
django-crud-views/
├── src/
│   ├── crud_views/
│   │   ├── lib/
│   │   │   ├── viewset/          # Registration, addressing and ancestry declarations
│   │   │   ├── view/             # Base hooks, metaclass and presentation data
│   │   │   ├── views/            # Concrete Django views and integration mixins
│   │   │   ├── table/            # Tables and row action/link columns
│   │   │   ├── crispy/           # Crispy form integration
│   │   │   ├── formsets/         # Nested forms and fragment lifecycle
│   │   │   ├── conditional/      # Visibility, validation and queryset policies
│   │   │   └── bulk/             # Selection and bulk forms
│   │   ├── management/commands/  # Inspection and reporting commands
│   │   ├── templates/crud_views/ # Pages, content and component leaves
│   │   ├── static/crud_views/    # Shared CSS and browser scripts
│   │   └── templatetags/        # Django rendering and asset tags
│   ├── crud_views_object_detail/ # Property-grid detail layouts
│   ├── crud_views_workflow/      # Transitions, audit model and migrations
│   ├── crud_views_polymorphic/   # Subtype selection and CRUD views
│   ├── crud_views_guardian/      # Object-level permission integration
│   └── crud_views_experimental/  # Opt-in experimental navigation
├── examples/bootstrap5/         # Runnable example project and feature apps
├── tests/
│   ├── test1/                   # Django test project and package regressions
│   ├── lib/                     # Python test helpers
│   ├── js/                      # Browser-runtime unit tests
│   ├── js-integration/          # Integration with Django-rendered markup
│   └── browser/                 # Browser scenarios and fixture servers
├── docs/                        # MkDocs guides, API references and assets
├── scripts/                     # Distribution, i18n and demo verification
└── .planning/                   # GSD workflow records and maps
```

## Directory Purposes

| Directory | Contents and orientation |
| --- | --- |
| `src/crud_views/lib/viewset/` | Start at `src/crud_views/lib/viewset/__init__.py` for registry and routes and at `src/crud_views/lib/viewset/path_regs.py` for PK patterns. |
| `src/crud_views/lib/view/` | Shared hooks in `src/crud_views/lib/view/base.py`; registration in `src/crud_views/lib/view/meta.py`; presentation policies in modules such as `src/crud_views/lib/view/action_menu.py` and `src/crud_views/lib/view/visibility.py`. |
| `src/crud_views/lib/views/` | Django CBV wrappers and permission-required variants, exported from `src/crud_views/lib/views/__init__.py`; shared form, table and filter integration in `src/crud_views/lib/views/mixins.py`. |
| `src/crud_views/lib/table/` | View-aware tables in `src/crud_views/lib/table/table.py`; row actions and checked child and detail destinations in `src/crud_views/lib/table/columns.py`; declarative column attributes in `src/crud_views/lib/table/attrs.py`. |
| `src/crud_views/lib/crispy/`, `src/crud_views/lib/formsets/`, `src/crud_views/lib/conditional/` | Form and layout APIs. Start at `src/crud_views/lib/crispy/form.py`, `src/crud_views/lib/formsets/mixins.py` and `src/crud_views/lib/conditional/__init__.py`. |
| `src/crud_views/templates/crud_views/`, `src/crud_views/static/crud_views/` | Bootstrap 5 defaults. Follow `src/crud_views/templates/crud_views/view_list_table.html` to its content and columns, and `src/crud_views/static/crud_views/js/viewset.js` to the browser initializers. |
| `src/crud_views_object_detail/` | Property configuration and layout packs. `src/crud_views_object_detail/lib/config.py` and `src/crud_views_object_detail/lib/resolvers.py` feed namespaced templates. |
| `src/crud_views_workflow/` | Transition UI and domain behavior. Extend `src/crud_views_workflow/lib/views.py` for request behavior and `src/crud_views_workflow/lib/execution.py` for transition execution. Audit persistence belongs to `src/crud_views_workflow/models.py`. |
| `src/crud_views_polymorphic/` | Select a concrete type with `src/crud_views_polymorphic/lib/create_select.py` and map it to a form in `src/crud_views_polymorphic/lib/create.py`. |
| `src/crud_views_guardian/` | Provider configuration and permission enforcement. Start at `src/crud_views_guardian/lib/viewset.py`, `src/crud_views_guardian/lib/permissions.py` and `src/crud_views_guardian/lib/mixins.py`. |
| `src/crud_views_experimental/` | Explicit app startup in `src/crud_views_experimental/apps.py`, navigation declarations in `src/crud_views_experimental/navigation/__init__.py`, resolver and render logic alongside them. |
| `examples/bootstrap5/` | Host Django project and feature apps. `examples/bootstrap5/project/features.py`, `examples/bootstrap5/project/urls.py` and `examples/bootstrap5/project/seeding.py` integrate demos. `examples/bootstrap5/library/views.py` shows core composition; `examples/bootstrap5/guardian_demo/views.py` shows Guardian composition. |
| `docs/` | `docs/reference/` documents lifecycle and API contracts. Tutorial fences in `docs/getting_started/tutorial-1-setup.md` through `docs/getting_started/tutorial-6-books.md` are exercised by `examples/bootstrap5/test_tutorial_checkpoints.py`. `docs/development/stability.md` marks public surfaces and `docs/experimental/navigation.md` covers opt-in navigation. |
| `scripts/` | `scripts/check_dist.py` verifies packaged paths, `scripts/check_i18n.py` validates catalogs, and `scripts/crawl_example.py` and `scripts/generate_screenshots.py` exercise and capture the demo. |

## Key File Locations

**Entry Points**

- `src/crud_views/apps.py` registers Django checks at startup. Extension startup hooks live in each app's `apps.py`.
- `src/crud_views/lib/viewset/__init__.py` exposes ViewSets and `urlpatterns`; `examples/bootstrap5/library/urls.py` shows the normal consumer hookup.
- `src/crud_views/templatetags/crud_views.py` and `src/crud_views/templatetags/crud_views_formsets.py` expose template integration.
- `examples/bootstrap5/manage.py`, `examples/bootstrap5/project/settings.py` and `examples/bootstrap5/project/urls.py` run the example project. `examples/bootstrap5/project/settings_demo.py` and `examples/bootstrap5/project/urls_demo.py` configure the public demo.
- `src/crud_views/management/commands/cv_manage_view.py`, `src/crud_views/management/commands/cv_access.py` and `src/crud_views/management/commands/cv_assets.py` expose CLI diagnostics.

**Configuration**

- `pyproject.toml` defines package metadata, extras, hatch build inputs, Ruff and coverage configuration.
- `src/crud_views/lib/settings.py` maps Django's `CRUD_VIEWS_*` settings to the settings model. `docs/reference/settings.md` records user-facing defaults.
- `taskfile.yaml` and `noxfile.py` define maintainer commands and compatibility sessions. `vitest.config.js`, `vitest.integration.config.js` and `package.json` define JavaScript tasks.
- `mkdocs.yml` defines site navigation; `docs/reference/check_ids.md` is the published check-ID inventory. `src/crud_views/checks.py` and `src/crud_views/lib/check.py` own core check registration and shared check primitives.
- `src/crud_views/checks.py` exposes `url_configuration_loaded()` for Django checks. `ViewSet.registered()` in `src/crud_views/lib/viewset/__init__.py` snapshots registry membership. See `src/crud_views_guardian/checks.py` for consumers and `docs/reference/check_ids.md` for a project check that requires successful URL discovery.

**Core Logic**

- `src/crud_views/lib/ancestors.py`, `src/crud_views/lib/ancestor_policy.py` and `src/crud_views/lib/ancestor_db.py` enforce ancestry, relationship and database rules. `src/crud_views/lib/resource.py` provides application-supplied data loading.
- `src/crud_views/lib/view/base.py` defines `cv_check_request()` and shared action-state checks. `src/crud_views_guardian/lib/mixins.py` handles Guardian object, parent and list behavior. `docs/reference/permissions_and_access.md` gives the order for each view family.
- `src/crud_views/lib/link_access.py` owns link decisions; `src/crud_views/lib/view/base.py` and `src/crud_views/lib/view/buttons.py` build action projections. `src/crud_views/lib/table/columns.py` applies link decisions to built-in table columns.
- The public `cv_has_access_for_parent` class method lives on `CrudView` in `src/crud_views/lib/view/base.py`. The Permission by parent section in `docs/reference/link_access.md` and its executable example in `tests/test1/test_link_access_docs.py` explain how to override it.
- `src/crud_views/templates/crud_views/columns/actions.html`, `src/crud_views/templates/crud_views/columns/child.html`, `src/crud_views/templates/crud_views/columns/child_disabled.html` and `src/crud_views/templates/crud_views/columns/uuid.html` own the stock cell markup.
- `src/crud_views/lib/assets.py`, `src/crud_views/lib/pipeline.py`, `src/crud_views/lib/icons.py` and `src/crud_views/lib/button_classes.py` own asset inventory and theme registrations. `src/crud_views/lib/js_config.py` owns browser config projection.
- `src/crud_views/lib/manage_report.py` owns structured diagnostics; `docs/reference/cv_manage_view.schema.json` describes the export. Access observation starts in `src/crud_views/lib/access_trace.py` with CLI orchestration in `src/crud_views/lib/access_trace_runner.py`.

**Testing**

- `tests/test1/conftest.py` configures Django and fixtures. Model declarations, views and routing live in `tests/test1/app/models.py`, `tests/test1/app/views.py` and `tests/test1/project/urls.py`. Reusable test helpers live in `tests/lib/helper/`.
- `tests/test1/test_project_checks.py` exercises URL discovery, Guardian check order and the published project check. `tests/test1/test_viewset_registry.py` covers snapshots and live view mappings.
- `tests/test1/test_check_request.py` covers project hooks and state ordering. `tests/test1/test_access_trace_safety.py` covers synthetic dispatch and reported refusals. `tests/test1/test_permissions_and_access_docs.py` exercises the permission guide's examples.
- `tests/test1/test_table_link_access.py` covers table/action parity, Guardian permission reuse, custom column inheritance, template isolation and opt-outs. `tests/test1/test_link_access.py`, `tests/test1/test_nested_viewset.py` and `tests/test1/test_guardian.py` cover underlying decisions and request gates.
- `tests/test1/test_default_managers.py` covers shared row scoping. `tests/test1/test_workflow_concurrency.py` covers workflow refusal, rollback and refreshed presentation. `tests/test1/test_fragment_authorization.py` covers formset fragment access.
- `tests/js/` covers browser modules; `tests/js-integration/formset.test.js` and `tests/js-integration/js-config.test.js` exercise rendered markup. `tests/browser/` holds browser scenarios and Django fixture servers.
- `examples/bootstrap5/test_tutorial_checkpoints.py` extracts the marked tutorial fences to build and exercise installed-package projects; feature-level example tests sit alongside example apps, such as `examples/bootstrap5/library/tests.py`.

## Naming Conventions

- Name Python modules and tests in snake case. Use `cv_` attributes on CrudViews and `wf_` workflow methods. Follow `src/crud_views/lib/views/create.py`, `src/crud_views_workflow/lib/mixins.py` and `CLAUDE.md`.
- Use `view_<key>.html` and `view_<key>.content.html` for stock page/content pairs, following `src/crud_views/templates/crud_views/view_create.html` and `src/crud_views/templates/crud_views/view_create.content.html`.
- Keep importable packages in `src/` and use `crud_views_<capability>` for extension apps, as listed in `pyproject.toml`. Use app-qualified template namespaces. Guardian's manage template deliberately uses the shared `crud_views/` namespace (`src/crud_views_guardian/templates/crud_views/view_guardian_manage.html`).
- Keep feature apps under `examples/bootstrap5/`; use component filenames such as `src/crud_views/static/crud_views/js/formset.js` and `<feature>.test.js` under `tests/js/` for the runtime tests.

## Where to Add New Code

**New Feature**

- Add capability code to its existing owner in `src/crud_views/lib/` or the matching extension's `lib/`. Follow the bounded opt-in rule in `CLAUDE.md` and use existing cooperative hooks when they preserve behavior.
- Add request or rendering regression coverage in `tests/test1/`, or browser coverage under `tests/js/`, `tests/js-integration/` or `tests/browser/` as appropriate. For a table-link change, start with `tests/test1/test_table_link_access.py`.
- Add a feature demo to `examples/bootstrap5/` and wire the feature list, routes and seeding through `examples/bootstrap5/project/`. Publish its contract in the corresponding `docs/reference/` page and check `docs/development/stability.md` when introducing a public surface.

**New Component or Module**

- Put concrete CBVs under `src/crud_views/lib/views/`, export intended public classes in `src/crud_views/lib/views/__init__.py`, and use `src/crud_views/lib/view/` for shared hooks and action projections.
- For a consuming project's access rule, place `cv_check_request()` in the view or a cooperative mixin before the view base. Register declaration checks through the host app's `ready()` and follow `docs/reference/check_ids.md` for discovery. See `docs/reference/permissions_and_access.md` for sharing predicates with links.
- Keep link verification in `src/crud_views/lib/link_access.py`, table column hooks in `src/crud_views/lib/table/columns.py`, and request authorization changes in `src/crud_views/lib/view/base.py`, `src/crud_views/lib/ancestors.py` or the owning provider. Put the mixin before the tables2 column when inheriting `LinkDetailColumnMixin.get_url`; prefer the documented `check_access` option for compatibility on an individual column (`docs/reference/list_view.md`).
- Override `get_queryset` on a view for local row scope or in a ViewSet subclass for shared visibility. Keep core manager use in `src/crud_views/lib/viewset/__init__.py` and Guardian filtering in `src/crud_views_guardian/lib/mixins.py`; consult `docs/reference/querysets.md` for nested and bulk reads.
- Keep transition execution and audit writes in `src/crud_views_workflow/lib/execution.py`, with form redisplay in `src/crud_views_workflow/lib/views.py`, `src/crud_views_workflow/lib/forms.py` and the workflow templates.
- Put experimental navigation logic under `src/crud_views_experimental/navigation/`. Put an object-detail layout pack under `src/crud_views_object_detail/templates/crud_views_object_detail/layouts/` and follow `docs/reference/object_detail_layout_packs.md`.

**Utilities**

- Reuse focused shared modules in `src/crud_views/lib/`; keep `src/crud_views/lib/resource.py` independent of ViewSet imports. Put test-specific utilities in `tests/lib/helper/`.
- Put theme overrides in the theme app's `templates/crud_views/` and use the registries in `src/crud_views/lib/assets.py`, `src/crud_views/lib/icons.py`, `src/crud_views/lib/button_classes.py` and `src/crud_views/lib/view/label_mode.py`. Refer to `docs/reference/theme.md` for loader order and `docs/reference/templates.md` for leaf contexts.
- Put client enhancement in `src/crud_views/static/crud_views/js/` and UI-library calls in `src/crud_views/static/crud_views/js/adapters.js`. Preserve documented initializer and config contracts in `docs/reference/javascript.md`.

## Special Directories

| Location | Ownership and generated content |
| --- | --- |
| `src/crud_views_workflow/migrations/` | Checked-in Django schema operations for workflow audit data. `src/crud_views/migrations/` contains the package initializer. |
| `src/*/locale/`, `examples/bootstrap5/locale/` | App-owned PO translation sources and compiled MO files. Follow `docs/development/i18n.md`. |
| `docs/getting_started/assets/`, `docs/reference/screenshots/`, `docs/assets/theming/` | Published captures. `examples/bootstrap5/theming/CAPTURES.md` records provenance for the theme gallery. |
| `.planning/`, `superpowers/` | Workflow records and design notes. The explicit distribution allowlist in `pyproject.toml` excludes these directories. |
| `site/`, `dist/`, `node_modules/`, `__pycache__/` | Local builds, installs and caches. See `.gitignore` and `pyproject.toml`. |

---

*Structure analysis: 2026-12-26*
