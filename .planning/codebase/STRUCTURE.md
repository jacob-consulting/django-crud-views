---
last_mapped_commit: f5fdd1db925cd6eabf6e3cb49dc181a6777d9705
last_mapped_at: 2027-01-01
---
<!-- refreshed: 2027-01-01 -->
# Codebase Structure

**Analysis Date:** 2027-01-01

## Directory Layout

```text
django-crud-views/
├── src/
│   ├── crud_views/                Core Django app
│   ├── crud_views_object_detail/  Property grids
│   ├── crud_views_guardian/       Object permissions
│   ├── crud_views_polymorphic/    Subtype views
│   ├── crud_views_workflow/       Transitions and history
│   └── crud_views_experimental/   Opt-in navigation
├── examples/bootstrap5/           Runnable Django project
├── tests/
│   ├── test1/                     Django test project and pytest cases
│   ├── lib/helper/                Shared Python test helpers
│   ├── js/                        JavaScript unit tests
│   ├── js-integration/            JavaScript integration tests
│   └── browser/                   Browser scenarios and test servers
├── docs/                          MkDocs pages and assets
├── scripts/                       Distribution, translation and demo checks
├── .github/                       Repository automation
├── .planning/                     Planning records and maps
├── pyproject.toml                 Package and Python tooling
├── noxfile.py                     Test matrix
└── taskfile.yaml                  Development commands
```

## Directory Purposes

**Core Python modules**

| Location | Ownership |
|---|---|
| `src/crud_views/lib/viewset/` | Registry and router in `src/crud_views/lib/viewset/__init__.py`, parent declarations in `src/crud_views/lib/viewset/parentviewset.py` |
| `src/crud_views/lib/view/` | Base mixin, metaclass, context, cancel behavior, buttons and visibility |
| `src/crud_views/lib/views/` | Concrete operations and shared handler mixins |
| `src/crud_views/lib/table/` | Table definitions, columns and attributes |
| `src/crud_views/lib/crispy/` | Form helpers, buttons, actions and table layout |
| `src/crud_views/lib/formsets/` | Formset declarations, nested rendering, layout and persistence |
| `src/crud_views/lib/conditional/` | Conditional groups, toggles, querysets and formsets |
| `src/crud_views/lib/bulk/` | Selection, confirmation and bulk processing |
| `src/crud_views/management/commands/` | Django inspection and asset commands |

**Django resources**

- Place core HTML in `src/crud_views/templates/crud_views/`. The list page uses `src/crud_views/templates/crud_views/view_list.html` and `src/crud_views/templates/crud_views/view_list.content.html`.
- Use `src/crud_views/templates/crud_views/columns/` for table cells and `src/crud_views/templates/crud_views/tags/` for tag fragments.
- Browser modules live in `src/crud_views/static/crud_views/js/` with styles in `src/crud_views/static/crud_views/css/`. Shared asset includes live in `src/crud_views/templates/crud_views/shared/`.
- App-specific resources follow their own lookup paths. Compare `src/crud_views_object_detail/static/crud_views_object_detail/js/tabs.js` with the Guardian override in `src/crud_views_guardian/templates/crud_views/view_guardian_manage.html`.

**Host projects and documentation**

- `examples/bootstrap5/project/` owns demo configuration and seeding. `examples/bootstrap5/library/` demonstrates model-backed views and `examples/bootstrap5/theming/` demonstrates presentation choices.
- `tests/test1/app/` supplies the models, declarations and routes used by the Django suite. Shared helpers live in `tests/lib/helper/`.
- Use `docs/getting_started/` for tutorials, `docs/reference/` for contracts and `docs/experimental/navigation.md` for opt-in navigation. `docs/ai.md` contains skill installation instructions and example prompts for downstream users.

## Key File Locations

**Entry points**

- `examples/bootstrap5/manage.py` runs the example. Follow `examples/bootstrap5/library/urls.py` to `examples/bootstrap5/library/views.py`.
- `src/crud_views/apps.py` loads `src/crud_views/checks.py`. Check the corresponding extension app config when adding startup integration.
- `src/crud_views/templatetags/crud_views.py` exposes core rendering tags. Formset tags live in `src/crud_views/templatetags/crud_views_formsets.py`.

**Configuration**

- `src/crud_views/lib/settings.py` defines runtime defaults. `src/crud_views/lib/button_classes.py` and `src/crud_views/lib/icons.py` own presentation registries.
- `pyproject.toml` lists shipped apps and Python tooling. `scripts/check_dist.py` checks package contents.
- `package.json`, `vitest.config.js` and `vitest.integration.config.js` configure JavaScript tooling.
- `mkdocs.yml` and `docs/.pages` organize the documentation. `settings_i18n.py` supports translation tooling.

**Core logic**

- Start at `src/crud_views/lib/view/base.py` for dispatch, links and context. Follow `src/crud_views/lib/view/meta.py` for class registration.
- Inspect `src/crud_views/lib/ancestors.py`, `src/crud_views/lib/ancestor_policy.py` and `src/crud_views/lib/ancestor_db.py` together for nested access.
- Follow `src/crud_views/lib/link_access.py` for target availability and `src/crud_views/lib/view/action_menu.py` for placement.
- Trace toolbar rendering through `src/crud_views/lib/view/button_data.py` and `src/crud_views/templates/crud_views/tags/button/action.html`. See `docs/reference/context_buttons.md` for context lookup and `docs/reference/action_menus.md` for label modes and placement.
- Use `src/crud_views/lib/view/visibility.py` for declaration validation, refusal modes and resolved button data. Follow `src/crud_views/lib/view/buttons.py` for context targets and `src/crud_views/lib/views/card.py` for card targets.
- Trace checked child cells from `src/crud_views/lib/table/columns.py` to `src/crud_views/templates/crud_views/columns/child_disabled.html`. Inspect presentation provenance in `src/crud_views/lib/views/manage.py` and the public contract in `docs/reference/inaccessible_actions.md`.
- Use `src/crud_views/lib/views/mixins.py` for shared form processing and `src/crud_views/lib/resource.py` for non-ORM views.

**Testing**

- `tests/conftest.py` and `tests/test1/conftest.py` provide pytest setup. `tests/test1/test_crud.py` exercises CRUD behavior.
- `tests/test1/app/models.py`, `tests/test1/app/views.py` and `tests/test1/app/urls.py` connect the fixtures to HTTP requests.
- `tests/test1/app/views_bulk.py`, `tests/test1/app/views_formset.py` and `tests/test1/app/resources.py` isolate specialized declarations.
- Cover declaration checks and resolution in `tests/test1/test_inaccessible_actions_config.py` and `tests/test1/test_inaccessible_actions_resolve.py`. Exercise rendering in `tests/test1/test_inaccessible_actions_context.py`, `tests/test1/test_inaccessible_actions_list.py` and `tests/test1/test_inaccessible_actions_card.py`.
- Check child link parity in `tests/test1/test_table_link_access.py` and policy sources in `tests/test1/test_manage_provenance.py` and `tests/test1/test_manage_export.py`.
- `tests/docs_navigation.py` and `tests/check_manage_schema.py` cover documentation navigation and manage schema checks.

## Naming Conventions

- Use snake_case Python modules and feature-specific `test_<feature>.py` files, following `tests/test1/test_ancestor_policy.py`.
- Use PascalCase classes with operation names and a PermissionRequired suffix for protected variants, following `src/crud_views/lib/views/create.py`.
- Use `cv_` for CRUD configuration and hooks, `cv_<model>` for ViewSet variables and `wf_` for workflow methods. See `tests/test1/app/views.py` and `tests/test1/app/models.py`.
- Keep app directories under `src/` with the `crud_views_` prefix for extensions. Experimental navigation exposes its public API through `src/crud_views_experimental/navigation/__init__.py` and keeps implementation modules private with a leading underscore.
- Use `view_<operation>.html` for pages and `view_<operation>.content.html` for fragments. See `src/crud_views/templates/crud_views/view_detail.content.html`.

## Where to Add New Code

**New operation**

- Put the handler beside `src/crud_views/lib/views/action.py`. Use `src/crud_views/lib/views/mixins.py` for behavior shared by several operations.
- Add a test declaration in `tests/test1/app/views.py` and include its ViewSet in `tests/test1/app/urls.py` when adding a route family. Exercise requests in `tests/test1/`.
- Keep declaration checks with the owning class or use `src/crud_views/checks.py` for registry-wide checks. Follow `tests/test1/test_project_checks.py` for project-level coverage.

**New component or extension**

- Put reusable context and button logic in `src/crud_views/lib/view/`. Pair a template tag with its fragment under `src/crud_views/templates/crud_views/tags/`.
- For new action renderers, carry the target's policy into `cv_resolve_action()` in `src/crud_views/lib/view/visibility.py`. Follow `LinkChildColumn` in `src/crud_views/lib/table/columns.py` for cells that consume a raw refusal reason through `_inaccessible_action_mode()`.
- Keep optional dependencies inside their app. For example, pair Guardian behavior in `src/crud_views_guardian/lib/` with `src/crud_views_guardian/checks.py` and `tests/test1/test_ancestor_guardian.py`.
- For navigation, follow `src/crud_views_experimental/navigation/_integration.py` for registration and `src/crud_views_experimental/navigation/_render.py` for presentation. Check `tests/test1/test_experimental_navigation_checks.py` and `tests/test1/test_experimental_navigation_rendering.py`.
- Pair browser behavior with the nearest test layer. Examples include `tests/js/experimental-navigation.test.js`, `tests/js-integration/formset.test.js` and `tests/browser/experimental-navigation.test.cjs`.

**Utilities**

- Keep feature helpers beside their caller. Use `src/crud_views/lib/` for shared domain helpers such as `src/crud_views/lib/deletion.py`. Put test-only utilities in `tests/lib/helper/`.

## Special Directories

- `src/crud_views_workflow/migrations/` contains generated, tracked Django migrations for workflow history.
- `src/crud_views/locale/de/LC_MESSAGES/` contains the tracked German translation catalog. Check the owning app's locale tree for extension strings.
- `.planning/codebase/` holds generated, tracked maps. Follow `AGENTS.md` for refresh timing on main before phase worktrees.
- `dist/` holds generated local build artifacts checked by `scripts/check_dist.py` through `taskfile.yaml`.

---

*Structure analysis: 2027-01-01*
