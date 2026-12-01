---
last_mapped_commit: 1013392c16a752a5db52e84dba7a9d79768696ef
last_mapped_at: 2026-12-01
---
# Coding Conventions

**Analysis Date:** 2026-12-01

## Naming Patterns

**Files:**
- Use snake_case Python modules and feature-oriented packages: `src/crud_views/lib/view/action_menu.py`, `src/crud_views/lib/viewset/__init__.py`.
- Keep templates/static assets in their owning app namespace: `src/crud_views_experimental/templates/crud_views_experimental/navigation/tree.html`, `src/crud_views_experimental/static/crud_views_experimental/navigation/tree.js`.
- Python feature tests use `test_*.py`; example Django apps also use `tests.py`: `tests/test1/test_experimental_app.py`, `examples/bootstrap5/navigation_demo/tests.py`.
- Vitest uses `*.test.js`; Node browser-validator tests use `*.test.cjs`: `tests/js/modal.test.js`, `tests/browser/experimental-navigation.test.cjs`.

**Functions:**
- Use snake_case and prefix package view hooks with `cv_`: `cv_form_valid` in `src/crud_views/lib/views/create.py`.
- Prefix private implementation helpers with `_`: `_navigation_context` in `src/crud_views_experimental/navigation/_integration.py`.
- Preserve Django lifecycle names (`get_context_data`, `has_permission`, `dispatch`): `src/crud_views/lib/view/base.py`.
- Workflow transition methods use `wf_`: Campaign in `tests/test1/app/models.py`.
- JavaScript uses camelCase and `window.cv`: `src/crud_views/static/crud_views/js/formset.js`.

**Variables:**
- Use snake_case locals and UPPER_SNAKE_CASE registries/constants: `_REGISTRY` in `src/crud_views_experimental/navigation/_integration.py`.
- View configuration uses `cv_`; Django-native attributes retain their spelling (`template_name`, `model`): `src/crud_views/lib/views/create.py`.
- View keys include `list`, `detail`, `create`, `update`, `delete`; permission verbs are `view`, `add`, `change`, `delete`: `src/crud_views/lib/views/create.py`, `src/crud_views/lib/views/detail.py`.
- Settings exposed to projects use `CRUD_VIEWS_`; typed fields omit that prefix: `src/crud_views/lib/settings.py`.

**Types:**
- Use PascalCase classes, `*Mixin` for cooperative mixins, and `*PermissionRequired` for permission-aware views: `src/crud_views/lib/views/create.py`.
- Use built-in generics/unions compatible with Python 3.12: `src/crud_views/lib/view/base.py`.
- Annotate production mutable class defaults with `ClassVar` where appropriate: `src/crud_views_experimental/apps.py`. Ruff exempts tests, examples and migrations from `RUF012` in `pyproject.toml`.
- Use Pydantic for settings/ViewSets and dataclasses for explicit navigation records: `src/crud_views/lib/settings.py`, `src/crud_views/lib/viewset/__init__.py`, `src/crud_views_experimental/navigation/__init__.py`.

## Code Style

**Formatting:**
- Ruff formats Python with 120-character lines, double quotes and spaces (`pyproject.toml`).
- `task format` invokes `uv run ruff format .`; `task check` invokes `uv run ruff check --fix .` (`taskfile.yaml`).
- `.planning/**` and `superpowers/**` are Ruff exclusions in `pyproject.toml`.
- No separate JS formatter/linter configuration is declared in `package.json`; match adjacent JS source style.

**Linting:**
- Ruff selects `E`, `F`, `I`, `UP`, `B`, `C4`, `SIM`, `RUF`; breadcrumb `›` is explicitly allowed (`pyproject.toml`).
- Validate with `ruff format --check .` and `ruff check .`, as in `.github/workflows/lint.yml`.
- `.pre-commit-config.yaml` installs both `ruff-check` and `ruff-format`, pinned to v0.17.1. The development range is `>=0.17,<0.18` (`pyproject.toml`).

## Import Organization

**Order:**
1. Future imports when required, then standard library.
2. Django and third-party packages.
3. Package absolute imports and local relative imports.

Ruff's `I` rules enforce import sorting (`pyproject.toml`). See `src/crud_views/lib/views/create.py` for mixed absolute/local-relative imports.

**Path Aliases:**
- Use ordinary package imports from the `src/` layout; no custom aliases are configured (`pyproject.toml`).
- Use `TYPE_CHECKING` for annotation-only dependencies where runtime imports couple layers: `src/crud_views/lib/view/base.py`.
- Keep operational dependencies inside the calling function when declarations must import before settings/Django setup: `src/crud_views_experimental/navigation/__init__.py`, `src/crud_views_experimental/navigation/_integration.py`.
- Experimental public imports belong to `crud_views_experimental.navigation`. The old core namespace is absent and checked by `scripts/check_experimental_install.py`.

## Error Handling

**Patterns:**
- Use package exceptions and `cv_raise` for package invariants: `src/crud_views/lib/exceptions.py`.
- Use `ImproperlyConfigured` for invalid integration declarations; preserve chaining when translating lookup failures: `src/crud_views_experimental/navigation/_integration.py`.
- `ignore_exception` catches only the supplied exception type. It reraises in strict mode (`CRUD_VIEWS_STRICT`, defaulting to `DEBUG`), otherwise logs traceback and returns the selected fallback: `src/crud_views/lib/exceptions.py`.
- Publish startup problems through Django checks with stable identifiers: `src/crud_views/checks.py`, `src/crud_views_experimental/navigation/_integration.py`.
- Preserve Django permission/object-lookup status semantics: `src/crud_views/lib/view/base.py`; request-level checks live in `tests/test1/test_crud.py` and `examples/bootstrap5/navigation_demo/tests.py`.

## Logging

**Framework:** Python `logging` (`src/crud_views/lib/exceptions.py`).

**Patterns:**
- Use named loggers/parameterized messages and let hosts install handlers: `src/crud_views/lib/exceptions.py`.
- The navigation logger is explicitly `crud_views.experimental.navigation`, independent of app import namespace: `src/crud_views_experimental/navigation/_diagnostics.py`.
- Navigation diagnostic modes are `off`, `log`, `comment`, `both`; absent/None selects log in DEBUG and off otherwise. Records contain operation counts and aliases, never SQL or query parameters: `src/crud_views_experimental/navigation/_diagnostics.py`.
- Escape HTML comment delimiters in diagnostic output; build cost is separately labeled rather than added to render cost: `render_comment` in `src/crud_views_experimental/navigation/_diagnostics.py`.

## Comments

**When to Comment:**
- Explain ownership, side effects, compatibility boundaries and unsupported cases: lazy settings imports in `src/crud_views/lib/settings.py`, synchronous-only attribution in `src/crud_views_experimental/navigation/_diagnostics.py`.
- Keep precedence rules beside configuration fields/hooks: `cv_*label_mode` fields in `src/crud_views/lib/view/base.py`.
- Apply the developer-maintainability constraint from `CLAUDE.md`: prefer explainable, bounded opt-in additions and account for hidden state and runtime work.

**JSDoc/TSDoc:**
- No TypeScript/JSDoc convention is configured. Python uses docstrings; JS harnesses explain browser limitations in ordinary comments: `tests/js/helpers/load.js`.

## Function Design

**Size:** No numeric function-length limit is configured in `pyproject.toml`. Follow feature-oriented helper extraction in `src/crud_views_experimental/navigation/_integration.py` and the established cooperative lifecycle in `src/crud_views/lib/view/base.py`.

**Parameters:**
- Prefer explicit keyword configuration for declaration records; `NavNode` and navigation dataclasses are keyword-only: `src/crud_views_experimental/navigation/__init__.py`.
- Preserve context-dictionary hook contracts and call `super()` in cooperative mixins: `src/crud_views/lib/views/create.py`.
- Respect the owning resolver's distinction between absence (`None`) and explicitly empty configuration: label-mode fields in `src/crud_views/lib/view/base.py`.

**Return Values:**
- Return explicit data records across layers (`NavigationContext`, `ResolvedNode`, `ResolvedNavigation`): `src/crud_views_experimental/navigation/__init__.py`.
- Resolve explicitly and reuse the result without rerunning providers/hooks. Export independent snapshots with `to_data()`: `src/crud_views_experimental/navigation/__init__.py`.
- Compose check streams with generators: `CrudViewNavigationMixin.checks` in `src/crud_views_experimental/navigation/_integration.py`.

## Module Design

**Exports:**
- Maintain existing explicit public reexports/`__all__`: `src/crud_views/lib/views/__init__.py`.
- Keep resolver/render/identity internals behind public declarations: `src/crud_views_experimental/navigation/__init__.py`, `src/crud_views_experimental/navigation/_resolver.py`.
- `AppConfig.ready()` owns experimental check registration; its class owns 18 experimental class defaults. Explicitly install `crud_views_experimental` for integration: `src/crud_views_experimental/apps.py`.
- Declaration/registration imports remain inert until actual lookup/resolution; lifecycle checks enforce this: `tests/test1/test_experimental_app.py`.

**Barrel Files:**
- Use package `__init__.py` facades for established consumer imports, e.g. `src/crud_views/lib/views/__init__.py`; do not expose internals solely to shorten local imports.

**Templates and release documentation:**
- Keep app-local translated messages in the consuming app catalogue: `src/crud_views_experimental/templates/crud_views_experimental/navigation/tree.html`, `src/crud_views_experimental/locale/de/LC_MESSAGES/django.po`.
- Scope example styling to its wrapper: `examples/bootstrap5/navigation_demo/templates/navigation_demo/base.html`, `examples/bootstrap5/navigation_demo/static/navigation_demo/navigation.css`.
- Until 1.0, a `### Breaking` changelog entry requires corresponding `docs/migrating-1.0.md` guidance (`CLAUDE.md`). Version synchronization targets are declared in `pyproject.toml`.

---

*Convention analysis: 2026-12-01*
