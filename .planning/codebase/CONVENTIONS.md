---
last_mapped_commit: ee110780a61d7a350928d680affcbe43fae1dc20
last_mapped_at: 2026-11-29
---
# Coding Conventions

**Analysis Date:** 2026-11-29

## Naming Patterns

**Files:**
- Use snake_case Python modules, normally one focused concern per file: `src/crud_views/lib/views/action_ordered.py`, `src/crud_views/lib/view/label_mode.py`.
- Name CRUD modules after view keys (`list.py`, `detail.py`, `create.py`, `update.py`, `delete.py`); name tests `tests/test1/test_<topic>.py` and split large feature contracts by topic family.
- JavaScript tests use lower-case topic names under `tests/js/` and `tests/js-integration/`, with `.test.js` suffixes; keep shared DOM/setup helpers under `tests/js/helpers/`.

**Functions:**
- Use snake_case; private helpers begin with `_` (`src/crud_views/lib/view/base.py`). Test functions begin `test_` and state behavior. Workflow transitions use `wf_`.

**Attributes and types:**
- Use UPPER_SNAKE_CASE for constants/registries and PascalCase for classes. `CrudView` configuration uses `cv_` (`cv_viewset`, `cv_key`, `cv_path`, `cv_modal`); standard Django attributes retain their names.
- View keys are `list`, `detail`, `create`, `update`, `delete`, `workflow`, and `manage`. Permission defaults map list/detail to `view`, create to `add`, update to `change`, delete to `delete`.
- Settings use the `CRUD_VIEWS_*` namespace and fields on `CrudViewsSettings` in `src/crud_views/lib/settings.py`.
- Use modern annotations (`str | None`, `list[str]`, `collections.abc.Iterable`) and `ClassVar` for mutable source class attributes where Ruff requires it.
- JavaScript uses ES modules and named imports; Vitest configuration is centralized in `vitest.config.js` and `vitest.integration.config.js`.

## Code Style

- Use Ruff format, 120-character lines, double quotes, and space indentation (`pyproject.toml` `[tool.ruff]`). `.pre-commit-config.yaml` pins Ruff `v0.17.1` and runs `ruff-check` and `ruff-format`.
- Enabled rule groups are `E`, `F`, `I`, `UP`, `B`, `C4`, `SIM`, and `RUF`; run `task check` or Ruff directly. Ruff excludes `superpowers/**` and `.planning/**`; `RUF012` is ignored for tests, examples, and migrations.
- Keep configured breadcrumb confusable `›` when it is the intended separator.

## Import Organization

Order imports standard library, third-party packages (Django/Pydantic/crispy), then absolute first-party imports (`crud_views.lib...`). There are no path aliases; tests import helpers from `tests.lib.helper...`.

## Error Handling

- Raise `ImproperlyConfigured` for invalid application/view configuration and `ValueError` from config validators with setting and bad value named (`src/crud_views/lib/settings.py`, `src/crud_views/lib/viewset/__init__.py`).
- Emit stable Django system-check `Error`/`Warning` IDs for startup validation (`src/crud_views/checks.py`, `src/crud_views/lib/check.py`). Use domain exceptions from `src/crud_views/lib/exceptions.py`.
- `ignore_exception` catches only its declared type, re-raising in strict mode and warning with fallback otherwise. Preserve HTTP method guards such as `_DeleteMethodGuardMixin` in `src/crud_views/lib/views/delete.py`.

## Logging

Use stdlib `logging` with `logger = logging.getLogger(__name__)` (`src/crud_views/lib/views/delete.py`, `src/crud_views/lib/view/label_mode.py`). Deduplicate repeated configuration warnings with a module register where required.

## Comments and Documentation

- Document public APIs and helpers whose behavior depends on MRO, ordering, request lifecycle, or compatibility constraints.
- Explain why with inline comments, often retaining issue/phase references. Group long `CrudView` declarations under sections such as `# texts and labels`, `# icons`, and `# messages` (`src/crud_views/lib/views/create.py`).

## Function and Module Design

- Keep helpers small; put cross-cutting behavior in mixins such as `CrudViewProcessFormMixin` (`src/crud_views/lib/views/mixins.py`). Configure views via class attributes and ViewSet registration, not constructor arguments.
- Check functions yield `Error`/`Warning`; template tags return render/context values. Preserve explicit `super()` calls in hooks so optional packages compose behavior.
- Keep optional integrations isolated in `src/crud_views_workflow/`, `src/crud_views_polymorphic/`, and `src/crud_views_guardian/`. Avoid broad internal barrel exports; use package `__init__.py` exports only for intentional public APIs.

## Maintainability Constraint

Favor bounded, opt-in changes with traceable request flow. Avoid hidden global state and extra queries; when registries are required, expose clear registration/reset boundaries and cover isolation with fixtures such as those in `tests/test1/conftest.py`.

## Documentation and Compatibility

- Keep public compatibility prose and examples synchronized with implementation and tests. Source-facing docs are under `docs/`, with strict MkDocs validation; package/version text is synchronized by `bump-my-version` across `pyproject.toml`, `src/crud_views/__init__.py`, `README.md`, and `docs/index.md`.
- Until 1.0.0, a `### Breaking` changelog entry requires the matching migration note in `docs/migrating-1.0.md`.

---

*Convention analysis: 2026-11-29*
