---
last_mapped_commit: 03033f3a7d3164d1d09f435daa7310d324021b6a
last_mapped_at: 2026-12-03
---
# Coding Conventions

**Analysis Date:** 2026-12-03

## Naming Patterns

**Files:**
- Use snake_case Python modules organized by responsibility: `src/crud_views/lib/views/detail.py`, `src/crud_views/lib/view/action_menu.py`.
- Follow Django conventions for app hooks, checks, tags and commands; see `src/crud_views/checks.py` and `src/crud_views/templatetags/crud_views.py`.
- Prefix private implementation modules with `_` when a package exposes a curated API: `src/crud_views_experimental/navigation/_resolver.py`.
- Core tests use `test_<behavior>.py`; demo apps use `tests.py`, as in `examples/bootstrap5/navigation_demo/tests.py`.

**Functions:**
- Use snake_case and `cv_` for CrudView extension hooks: `cv_get_requirement` in `src/crud_views/lib/view/base.py`.
- Prefix workflow transition methods with `wf_`, following `tests/test1/app/models.py` and `CLAUDE.md`.
- Use a leading underscore for internal helpers, such as `_cancel_target_available` in `src/crud_views/lib/view/base.py`.

**Variables:**
- Use `cv_` on CrudView class configuration: `cv_viewset`, `cv_key`, `cv_path`, `cv_context_actions`, `cv_permission`; see `src/crud_views/lib/views/detail.py`.
- Use uppercase for module constants and registries; examples include `_MODES` and `_LOGGER` in `src/crud_views_experimental/navigation/_diagnostics.py`.
- Use `CRUD_VIEWS_*` for Django settings and snake_case settings-model fields; see `src/crud_views/lib/settings.py`.
- Name fixtures `cv_<model>`, `user_<model>_<permission>` and `client_user_<model>_<permission>`; see `tests/test1/conftest.py`.

**Types:**
- Use PascalCase for classes, mixins, exceptions and record types: `DetailViewPermissionRequired`, `NavigationContext`; see `src/crud_views/lib/views/detail.py` and `src/crud_views_experimental/navigation/__init__.py`.
- Use native unions and built-in generics where useful: `str | None` in `src/crud_views/lib/views/detail.py`, `list[str]` in `tests/test1/test_form_buttons_golden.py`.
- Declare mutable class configuration deliberately; Ruff enforces `RUF012` outside tests, examples and migrations in `pyproject.toml`.

## Code Style

**Formatting:**
- Ruff formats Python with 120-character lines, double quotes and space indentation; see `pyproject.toml`.
- Run `task format` or `ruff format .`; the task lives in `taskfile.yaml`.
- `.planning/**` and `superpowers/**` are excluded from Ruff through `pyproject.toml`.
- Follow neighboring JavaScript style: ESM in `tests/js/experimental-navigation.test.js`, CommonJS in `tests/browser/experimental-navigation.cjs`. No separate JavaScript formatter configuration is detected in `package.json`.
- Keep experimental tree visual defaults at zero specificity with `:where(...)` so ordinary theme classes loaded earlier can override them; see `src/crud_views_experimental/static/crud_views_experimental/navigation/navigation.css`. Structural grid placement, wrapping and visible-focus rules retain explicit selectors.
- Route configurable classes through `cv_button_class` slots rather than hardcoding theme classes in templates; see `src/crud_views_experimental/templates/crud_views_experimental/navigation/tree.html` and `src/crud_views_experimental/templates/crud_views_experimental/navigation/children.html`.
- Treat each configured class slot as a complete replacement. Tree defaults in `src/crud_views_experimental/apps.py` include `group = "fw-medium text-decoration-underline"`, `toggle = "btn btn-outline-secondary p-2"` and `list = "list-unstyled mb-0"`. Keep current-ancestor `link-section` styling independent of ordinary group styling; the replacement contract is documented in `docs/migrating-1.0.md`.

**Linting:**
- Ruff selects `E`, `F`, `I`, `UP`, `B`, `C4`, `SIM`, `RUF`; breadcrumb `›` is explicitly allowed in `pyproject.toml`.
- Run `task check` for fixes; use `ruff check .` and `ruff format --check .` for non-mutating checks, as in `.github/workflows/lint.yml`.
- `.pre-commit-config.yaml` runs both `ruff-check` and `ruff-format`, pinned to v0.17.1.

## Import Organization

**Order:**
1. Standard library imports, with future annotations first when used; see `src/crud_views/lib/view/base.py`.
2. Django and other third-party dependencies; see `tests/test1/test_experimental_navigation_access.py`.
3. Package and test imports; let Ruff's `I` rules from `pyproject.toml` determine grouping and sorting.

**Path Aliases:**
- Python import roots are the six packages under `src/`, declared in `pyproject.toml`; no application path-alias syntax is detected.
- Both absolute shared imports and relative neighbor imports occur in `src/crud_views/lib/view/base.py`.
- Keep imports local when Django setup timing or cycles require it. `src/crud_views_experimental/navigation/__init__.py` imports operational resolver/render modules inside methods so declaration imports need no configured settings.
- Use `TYPE_CHECKING` for annotation-only dependencies where appropriate; see `src/crud_views/lib/view/base.py`.

## Error Handling

**Patterns:**
- Raise `ImproperlyConfigured` for invalid integration contracts; see `src/crud_views_experimental/navigation/_diagnostics.py`.
- Use named package exceptions and `cv_raise` for core configuration invariants; see `src/crud_views/lib/exceptions.py`.
- Respect strict mode: `ignore_exception` reraises under `CRUD_VIEWS_STRICT` (defaulting to `DEBUG`), otherwise logs a warning and returns the declared fallback; see `src/crud_views/lib/exceptions.py`.
- Keep destination gates authoritative even when links are filtered. Permission variants add explicit permissions, such as `cv_permission = "view"` in `src/crud_views/lib/views/detail.py`.
- Use list/detail→view, create→add, update→change, delete→delete; see `CLAUDE.md` and `src/crud_views/lib/views/`.

## Logging

**Framework:** Standard-library `logging`; see `src/crud_views/lib/exceptions.py` and `src/crud_views_experimental/navigation/_diagnostics.py`.

**Patterns:**
- Use module loggers for ordinary warnings; `ignore_exception` includes exception context with `exc_info=True` in `src/crud_views/lib/exceptions.py`.
- Experimental navigation emits count-only INFO JSON through `crud_views.experimental.navigation`, without installing a handler; see `src/crud_views_experimental/navigation/_diagnostics.py`.
- Read diagnostic settings at invocation and distinguish build, export and render costs; do not retain SQL or parameters. `tests/test1/test_experimental_navigation_costs.py` checks this contract.
- Escape both JSON and HTML comment delimiters; see `render_comment` in `src/crud_views_experimental/navigation/_diagnostics.py`.

## Comments

**When to Comment:**
- Explain lifecycle boundaries, query attribution, import timing and unsupported cases rather than narrating assignments; see `src/crud_views_experimental/navigation/_diagnostics.py`.
- Explain fixture restoration and setting-change pitfalls where they affect test isolation; see `pipeline_setting` in `tests/test1/conftest.py`.
- Document byte-level extraction boundaries when HTML compatibility is intentional; see `tests/test1/test_form_buttons_golden.py`.
- Keep static-analysis suppressions narrow and explain the actual boundary. `tests/js/helpers/load.js` marks the intentional execution of shipped static JavaScript with `NOSONAR S1523`; its comments explain the jsdom window proxy and fixed package-directory lookup.

**JSDoc/TSDoc:**
- Not applicable to this Python and JavaScript repository. Python significant APIs use docstrings in `src/crud_views_experimental/navigation/__init__.py`; JavaScript test helpers use ordinary comments in `tests/js/helpers/load.js`.

## Function Design

**Size:** No numeric limit is configured in `pyproject.toml`. Prefer the smallest bounded implementation the developer can explain and debug, as required by `CLAUDE.md`.

**Parameters:**
- Use explicit keyword-only configuration for records and APIs with many options; see `NavNode`, `NavigationContext` and `Navigation.resolve` in `src/crud_views_experimental/navigation/__init__.py`.
- Pass request/view/root/known-ancestor context explicitly with `NavigationContext` in `src/crud_views_experimental/navigation/__init__.py`.
- Use Django CBV hooks and mixin composition for view behavior, following `DetailView(CrudView, generic.DetailView)` in `src/crud_views/lib/views/detail.py`.

**Return Values:**
- Keep declarations, resolved records, rendered HTML and exported data distinct. `Navigation.resolve()` returns `ResolvedNavigation`; `to_data()` returns independent recursive copies, and `render()` produces HTML; see `src/crud_views_experimental/navigation/__init__.py`.
- Use explicit booleans and named exception paths for validation; see `cv_is_modal_request` in `src/crud_views/lib/view/base.py` and `get_mode` in `src/crud_views_experimental/navigation/_diagnostics.py`.
- Keep browser observations and validation separate: `tests/browser/experimental-navigation.cjs` captures actual computed values, geometry and native keyboard state, then checks them through shared `validateStyleAcceptance`/`validateStyleFacts` functions. Use explicit expected fixture values and independent observations when agreement between two measurements could conceal a defect.
- Use context-manager teardown for temporary observation state; `recording()` in `src/crud_views/lib/access_trace.py` resets its ContextVar token in `finally`, and the autouse fixture in `tests/conftest.py` clears its recorder even when a test raises. Observations must not replace permission gates or cache their decisions.

## Module Design

**Exports:**
- Maintain explicit public exports in `__all__`; see `src/crud_views/lib/views/__init__.py` and `src/crud_views_experimental/navigation/__init__.py`.
- Keep six app responsibilities separate: core `src/crud_views/`, detail grid `src/crud_views_object_detail/`, workflow `src/crud_views_workflow/`, polymorphic `src/crud_views_polymorphic/`, guardian `src/crud_views_guardian/`, experimental `src/crud_views_experimental/`. Build ownership is declared in `pyproject.toml`.
- Experimental navigation requires explicitly installing its app; preserve the opt-in boundary documented in `CLAUDE.md` and tested in `tests/test1/test_experimental_navigation_preservation.py`.

**Barrel Files:**
- Package `__init__.py` files curate imports; expose public view classes through `src/crud_views/lib/views/__init__.py` rather than exposing every internal helper.
- Keep declaration imports settings-safe and inert; `src/crud_views_experimental/navigation/__init__.py` defers operational imports and explicitly marks its late integration export.
- Keep the experimental surface explicitly inventoried in `docs/development/stability.md`. `tests/test1/test_experimental_navigation_inventory.py` discovers actual exports, fields, methods, parameters, settings, templates, DOM contracts, assets, translations and demo entry points; additions must have matching stability rows rather than broad discovery exemptions.

**Project constraints:**
- Developer maintainability is a hard constraint alongside correctness. Avoid hidden state, broad abstractions and extra queries without demonstrated need; see `CLAUDE.md`.
- Preserve proven paths unless a concrete defect or requirement justifies changes. Unused experimental attachment is tested for identical complete response bytes and SQL in `tests/test1/test_experimental_navigation_preservation.py`.
- Before 1.0, accompany a `### Breaking` changelog entry with `docs/migrating-1.0.md`; see `CLAUDE.md`.
- Synchronize versions through bump-my-version configuration in `pyproject.toml` for the package version, `README.md` and `docs/index.md`.

---

*Convention analysis: 2026-12-03*
