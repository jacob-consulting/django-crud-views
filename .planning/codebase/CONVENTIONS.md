---
last_mapped_commit: df9816987f645e30ac3448563fa03105c10e046c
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

**Variables:**
- Use UPPER_SNAKE_CASE for constants/registries and PascalCase for classes. `CrudView` configuration uses `cv_` (`cv_viewset`, `cv_key`, `cv_path`, `cv_modal`); standard Django attributes retain their names.
- View keys are `list`, `detail`, `create`, `update`, `delete`, `workflow`, and `manage`. Permission defaults map list/detail to `view`, create to `add`, update to `change`, delete to `delete`.
- Settings use the `CRUD_VIEWS_*` namespace and fields on `CrudViewsSettings` in `src/crud_views/lib/settings.py`.

**Types:**
- Use PascalCase for classes, modern annotations (`str | None`, `list[str]`, `collections.abc.Iterable`), and `ClassVar` for mutable source class attributes where Ruff requires it (`src/crud_views/lib/view/base.py`, `src/crud_views/lib/breadcrumb.py`).
- JavaScript uses ES modules and named imports; Vitest configuration is centralized in `vitest.config.js` and `vitest.integration.config.js`.

## Code Style

**Formatting:**
- Use Ruff format, 120-character lines, double quotes, and space indentation (`pyproject.toml` `[tool.ruff]`). `.pre-commit-config.yaml` pins Ruff `v0.17.1` and runs `ruff-check` and `ruff-format`.

**Linting:**
- Enabled rule groups are `E`, `F`, `I`, `UP`, `B`, `C4`, `SIM`, and `RUF`; run `task check` or Ruff directly. Ruff excludes `superpowers/**` and `.planning/**`; `RUF012` is ignored for tests, examples, and migrations.
- Keep configured breadcrumb confusable `›` when it is the intended separator.

## Import Organization

**Order:**

1. Standard library imports.
2. Third-party packages (Django/Pydantic/crispy).
3. Absolute first-party imports, then relative sibling imports where appropriate (`src/crud_views/lib/views/create.py`, `src/crud_views/lib/breadcrumb.py`). Ruff's `I` rules enforce sorting in `pyproject.toml`.

**Path Aliases:** None. Tests import helpers from `tests.lib.helper...` (`tests/test1/conftest.py`).

## Error Handling

- Raise `ImproperlyConfigured` for invalid application/view configuration and `ValueError` from config validators with setting and bad value named (`src/crud_views/lib/settings.py`, `src/crud_views/lib/viewset/__init__.py`).
- Emit stable Django system-check `Error`/`Warning` IDs for startup validation (`src/crud_views/checks.py`, `src/crud_views/lib/check.py`). Use domain exceptions from `src/crud_views/lib/exceptions.py`.
- `ignore_exception` catches only its declared type, re-raising in strict mode and warning with fallback otherwise. Preserve HTTP method guards such as `_DeleteMethodGuardMixin` in `src/crud_views/lib/views/delete.py`.
- Keep access denial separate from exceptions raised by project hooks: generated breadcrumb destinations use the shared `_link_access` decision and retain only the title on denial; reached hook errors propagate (`src/crud_views/lib/breadcrumb.py`, `tests/test1/test_breadcrumb_access.py`).

## Logging

**Framework:** Standard-library `logging` with `logger = logging.getLogger(__name__)` (`src/crud_views/lib/views/delete.py`, `src/crud_views/lib/view/label_mode.py`).

**Patterns:** Deduplicate repeated configuration warnings with the module's warning register where required; `ignore_exception` includes `exc_info=True` when logging a non-strict fallback (`src/crud_views/lib/view/label_mode.py`, `src/crud_views/lib/exceptions.py`).

## Comments

- Document public APIs and helpers whose behavior depends on MRO, ordering, request lifecycle, or compatibility constraints.
- Explain why with inline comments, often retaining issue/phase references. Group long `CrudView` declarations under sections such as `# texts and labels`, `# icons`, and `# messages` (`src/crud_views/lib/views/create.py`).
- Use Python docstrings for public APIs and lifecycle-sensitive helpers; JSDoc/TSDoc is not the Python convention (`src/crud_views/lib/breadcrumb.py`).

## Function Design

- Keep helpers small; put cross-cutting behavior in mixins such as `CrudViewProcessFormMixin` (`src/crud_views/lib/views/mixins.py`). Configure views via class attributes and ViewSet registration, not constructor arguments.
- Check functions yield `Error`/`Warning`; template tags return render/context values. Preserve explicit `super()` calls in hooks so optional packages compose behavior.
- Keep exact registered destination classes and already resolved objects through access checks. Reuse guard objects for breadcrumb labels/checks; scope direct-builder fallback lookups through the parent ViewSet and translate missing rows to `Http404` (`src/crud_views/lib/breadcrumb.py`, `tests/test1/test_breadcrumb_costs.py`).
- Bound memoization to its owner: `cv_breadcrumb()` caches a trail on the rendering view instance, while `cv_breadcrumb_get()` builds it. Do not add a process-wide permission-decision cache (`src/crud_views/lib/breadcrumb.py`).

## Module Design

**Exports and package boundaries:**
- Keep optional integrations isolated in `src/crud_views_workflow/`, `src/crud_views_polymorphic/`, and `src/crud_views_guardian/`. Avoid broad internal barrel exports; use package `__init__.py` exports only for intentional public APIs.

## Maintainability Constraint

Favor bounded, opt-in changes with traceable request flow. Avoid hidden global state and extra queries; when registries are required, expose clear registration/reset boundaries and cover isolation with fixtures such as those in `tests/test1/conftest.py`.

## Documentation and Compatibility

- Keep public compatibility prose and examples synchronized with implementation and tests. Source-facing docs are under `docs/`, with strict MkDocs validation; package/version text is synchronized by `bump-my-version` across `pyproject.toml`, `src/crud_views/__init__.py`, `README.md`, and `docs/index.md`.
- Until 1.0.0, a `### Breaking` changelog entry requires the matching migration note in `docs/migrating-1.0.md`.

---

*Convention analysis: 2026-11-29*
