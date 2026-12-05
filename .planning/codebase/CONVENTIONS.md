---
last_mapped_commit: cd1682930dec7d37a6dd27e261093896f6c23b42
last_mapped_at: 2026-12-05
---
# Coding Conventions

**Analysis Date:** 2026-12-05

## Naming Patterns

**Files:**
- Use snake_case Python modules under `src/`, with focused implementations such as `src/crud_views/lib/views/create.py` and `src/crud_views/lib/views/action_ordered.py`.
- Namespace templates by Django app; page shells and partials pair as `src/crud_views/templates/crud_views/view_create.html` and `src/crud_views/templates/crud_views/view_create.content.html`.
- Python tests use `test_<behavior>.py` in `tests/test1/`; frontend tests use `*.test.js` in `tests/js/` and harness contracts use `*.test.cjs` in `tests/browser/`.

**Functions:**
- Use snake_case methods/functions and PascalCase classes, following `cv_is_modal_request` and `CrudView` in `src/crud_views/lib/view/base.py`.
- Prefix CrudView configuration and extension hooks with `cv_`, as in `cv_key`, `cv_success_key`, and `cv_form_valid` in `src/crud_views/lib/views/create.py`.
- Prefix workflow model transitions with `wf_`, following `tests/test1/app/models.py` and `CLAUDE.md`.
- Mark private helpers with a leading underscore; see `_cancel_target_available` in `src/crud_views/lib/view/base.py`.

**Variables:**
- Use snake_case for instance/configuration values and UPPER_SNAKE_CASE for constants (`src/crud_views/lib/view/label_mode.py`).
- Use `CRUD_VIEWS_*` Django settings and fixture names `cv_<model>`, `user_<model>_<permission>`, and `client_user_<model>_<permission>` (`src/crud_views/lib/settings.py`, `tests/test1/conftest.py`).
- Match registered view keys to operations: `list`, `detail`, `create`, `update`, `delete`, `workflow`, `manage`; permission mapping is list/detail→view, create→add, update→change, delete→delete (`CLAUDE.md`, `src/crud_views/lib/views/`).

**Types:**
- Use Python 3.12+ builtin generics, union syntax, `Self`, and `ClassVar` following `src/crud_views/lib/view/base.py` and `src/crud_views/lib/viewset/__init__.py`.
- Annotate meaningful contracts; legacy hooks are not uniformly annotated. Configuration models use Pydantic `BaseModel`, `Field`, and field/model validators (`src/crud_views/lib/viewset/__init__.py`).
- Annotate class constants in Pydantic models with `ClassVar`, following `CrudViewsSettings` in `src/crud_views/lib/settings.py`.

## Code Style

**Formatting:**
- Ruff uses 120-character lines, double quotes, and spaces (`pyproject.toml`).
- Run `task format` (`uv run ruff format .`) and `task check` (`uv run ruff check --fix .`); the latter changes files (`taskfile.yaml`).
- Development requirements bound Ruff to `>=0.17,<0.18`; pre-commit pins v0.17.1 and runs both `ruff-check` and `ruff-format` (`pyproject.toml`, `.pre-commit-config.yaml`).
- Ruff excludes `superpowers/**` and `.planning/**`; do not infer generated planning Markdown has been linted (`pyproject.toml`).
- JavaScript follows local file style: ES modules in `tests/js/` and CommonJS in `tests/browser/`. No separate JavaScript formatter/linter command is declared in `package.json`.

**Linting:**
- Preserve rule families `E`, `F`, `I`, `UP`, `B`, `C4`, `SIM`, and `RUF` (`pyproject.toml`).
- `RUF012` is ignored for tests, examples, and migration modules. The breadcrumb separator `›` is an allowed confusable (`pyproject.toml`).
- CI runs read-only `ruff format --check .` and `ruff check .`, followed by distribution/i18n checks (`.github/workflows/lint.yml`).
- No mypy/pyright gate is declared in `pyproject.toml` or `.github/workflows/lint.yml`.

## Import Organization

**Order:**
1. Standard library imports.
2. Django and other third-party packages.
3. Absolute package/test imports.
4. Relative neighboring implementation imports.

- Let Ruff's `I` rules determine exact ordering; use `src/crud_views/lib/views/create.py` as a small example and `src/crud_views/lib/view/base.py` for larger modules.
- Use `TYPE_CHECKING` and documented local imports when required by Django setup or circular dependencies (`src/crud_views/lib/view/base.py`, `src/crud_views/lib/view/label_mode.py`).

**Path Aliases:**
- No frontend alias layer is detected in `vitest.config.js` or `vitest.integration.config.js`. Python imports installed Django app packages from the `src/` layout (`pyproject.toml`).
- Complete core Nox sessions clear `PYTHONPATH` and verify installed-package origin; do not make test imports silently depend on checkout sources (`noxfile.py`).

## Error Handling

**Patterns:**
- Use focused exceptions such as `ViewSetError`, `CrudViewError`, and `ParentViewSetError`, with `cv_raise` for invariants (`src/crud_views/lib/exceptions.py`).
- Honor `CRUD_VIEWS_STRICT`, which defaults to `DEBUG`. `ignore_exception` re-raises in strict mode; otherwise it logs a warning and returns the declared fallback (`src/crud_views/lib/exceptions.py`).
- Use Django domain/request exceptions, including `ImproperlyConfigured` and `Http404`, at their existing boundaries (`src/crud_views/lib/view/base.py`).
- Express startup diagnostics through Django checks and package check abstractions (`src/crud_views/checks.py`, `src/crud_views/lib/check.py`).
- Validate registry input before publishing state, following `register_label_mode_defaults` in `src/crud_views/lib/view/label_mode.py`.
- Keep validation failures independent of persistence; rejected-post tests observe no saves in `tests/test1/test_formsets_validation_gate.py`.

## Logging

**Framework:** Standard-library `logging`, with module loggers in `src/crud_views/lib/exceptions.py` and `src/crud_views/lib/view/label_mode.py`.

**Patterns:**
- Use parameterized logger messages and `exc_info=True` for degraded exception handling (`src/crud_views/lib/exceptions.py`).
- Respect once-per-process warning semantics for invalid label modes; test fixtures isolate the warning register (`src/crud_views/lib/view/label_mode.py`, `tests/test1/conftest.py`).
- Frontend tests suppress existing console debug chatter centrally in `tests/js/helpers/setup.js`.

## Comments

**When to Comment:**
- Explain ownership, fallback precedence, startup timing, and bounded unsupported cases (`src/crud_views/lib/settings.py`, `src/crud_views/lib/view/label_mode.py`).
- Document escaping boundaries and deliberate limits such as requirement descriptions avoiding dispatch inspection (`src/crud_views/lib/view/button_data.py`, `src/crud_views/lib/view/base.py`).
- Maintainability is a hard project constraint: prefer the simplest bounded solution the developer can trace and own (`CLAUDE.md`, `superpowers/notes/2026-11-04-opt-in-url-helper-decision.md`).

**JSDoc/TSDoc:**
- Not applicable to Python; use docstrings for public hooks and helpers (`src/crud_views/lib/views/create.py`).
- JavaScript helpers use explanatory comments without a mandatory JSDoc format (`tests/js/helpers/load.js`).

## Function Design

**Size:** No numeric function-length limit is declared in `pyproject.toml`. Prefer focused helpers and understandable control flow, following `CLAUDE.md`.

**Parameters:**
- Preserve Django CBV signatures and cooperative `super()`; parent creation extends `cv_form_valid(context)` in `src/crud_views/lib/views/create.py`.
- Use explicit types and keyword-only controls for bounded helper contracts where appropriate, such as `_cv_requirement_is_custom(cls, *, after=None)` in `src/crud_views/lib/view/base.py`.
- Preserve distinctions between `None`, empty collections, and explicit values; configuration comments define inheritance semantics (`src/crud_views/lib/view/base.py`, `src/crud_views/lib/settings.py`).

**Return Values:**
- CBV handlers return responses; form hooks update `self.object` and `context["object"]`; diagnostic functions return structured collections (`src/crud_views/lib/views/create.py`, `src/crud_views/lib/check.py`, `scripts/check_i18n.py`).
- Use sentinels where absence differs from invalid input, following `_UNSET` in `src/crud_views/lib/view/label_mode.py`.
- Preserve documented template escaping boundaries instead of pre-escaping presentation data (`src/crud_views/lib/view/button_data.py`).

## Module Design

**Exports:**
- Keep implementations focused and maintain explicit `__all__` for supported aggregator exports (`src/crud_views/lib/views/__init__.py`).
- Guard supported exports with `tests/test1/test_public_api_surface.py` and conditional extension surfaces with `tests/test1/test_conditional_exports.py`.
- Keep experimental navigation opt-in through its owning app in `INSTALLED_APPS` (`CLAUDE.md`, `src/crud_views_experimental/`).

**Barrel Files:**
- Re-export supported view/mixin classes from owning package `__init__.py` modules. Root `src/crud_views/__init__.py` holds the package version.
- Preserve the six-app wheel package list (`pyproject.toml`).
- Before 1.0.0, a `### Breaking` changelog entry also requires `docs/migrating-1.0.md`; version bumps synchronize `pyproject.toml`, `src/crud_views/__init__.py`, `docs/index.md`, and `README.md` (`CLAUDE.md`, `pyproject.toml`).

---

*Convention analysis: 2026-12-05*
