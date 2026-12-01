---
last_mapped_commit: 8dfba08128014a8a22dd371c4682e612c79c54b9
last_mapped_at: 2026-12-01
---
# Coding Conventions

**Analysis Date:** 2026-12-01

## Naming Patterns

**Files:**
- Use snake_case Python modules and feature-oriented packages: `src/crud_views/lib/views/action_ordered.py`, `src/crud_views/lib/formsets/`.
- Keep experimental navigation public declarations in `src/crud_views/experimental/navigation/__init__.py`; implementation modules use leading underscores (`_resolver.py`, `_integration.py`, `_identity.py`, `_render.py`, `_routes.py`, `_diagnostics.py`).
- Use `test_<feature>.py` under `tests/test1/`, `*.test.js` under `tests/js/`, and CommonJS browser runners under `tests/browser/`.

**Functions:**
- Use snake_case methods/functions and leading underscores for private helpers (`src/crud_views/experimental/navigation/_integration.py`).
- Prefix CrudView configuration and extension hooks with `cv_`: `cv_form_valid`, `cv_key`, `cv_viewset`, and `cv_context_actions` (`src/crud_views/lib/views/create.py`).
- Use `wf_` for model transitions (`tests/test1/app/models.py`).

**Variables:**
- Use snake_case locals and UPPER_SNAKE_CASE module constants; private registries use `_REGISTRY` (`src/crud_views/lib/viewset/__init__.py`, `src/crud_views/experimental/navigation/_integration.py`).
- Use CRUD keys (`list`, `detail`, `create`, `update`, `delete`) and standard Django permission keys (`view`, `add`, `change`, `delete`), following `src/crud_views/lib/views/create.py` and `tests/test1/app/views.py`.
- Fixture names use `cv_<model>`, `user_<model>_<permission>`, and `client_user_<model>_<permission>` (`tests/test1/conftest.py`).

**Types:**
- Use PascalCase for classes, mixins, and records (`src/crud_views/lib/views/create.py`, `src/crud_views/experimental/navigation/__init__.py`).
- Use modern annotations (`str | None`, built-in generics) where they clarify contracts; implementation helpers also use unannotated arguments (`src/crud_views/experimental/navigation/_integration.py`).
- Annotate shared mutable class declarations with `ClassVar`, as for `cv_navigations` in `src/crud_views/experimental/navigation/_integration.py`. Ruff exempts tests, examples, and migrations from `RUF012` (`pyproject.toml`).

## Code Style

**Formatting:**
- Use Ruff, 120-character lines, double quotes, and space indentation (`pyproject.toml`).
- `task format` runs Ruff formatting; `task check` runs lint fixes (`taskfile.yaml`).
- CI runs `ruff format --check .` and `ruff check .` with Ruff 0.17.4 (`.github/workflows/lint.yml`, `.github/requirements/ci.txt`).
- Keep Python fences in Markdown formatter-clean, including executable recipes in `docs/reference/experimental_navigation.md`; Ruff's formatting check covers them.
- Pre-commit runs both `ruff-check` and `ruff-format`, pinned to v0.17.1 (`.pre-commit-config.yaml`).
- Ruff excludes `superpowers/**` and `.planning/**` (`pyproject.toml`).
- Match local JS style: ES modules in `tests/js/experimental-navigation.test.js`, CommonJS in `tests/browser/experimental-navigation.cjs`. No separate root JS formatter configuration is detected.

**Linting:**
- Follow Ruff rule families `E`, `F`, `I`, `UP`, `B`, `C4`, `SIM`, and `RUF`; breadcrumb separator `›` is explicitly allowed (`pyproject.toml`).
- Use narrow, explained exceptions, such as the late integration export's `# noqa: E402` in `src/crud_views/experimental/navigation/__init__.py`.

## Import Organization

**Order:**
1. Standard library.
2. Django and other third-party packages.
3. Absolute project imports, followed by relative package imports where appropriate.

- Let Ruff's `I` rules sort imports (`pyproject.toml`, `src/crud_views/lib/views/create.py`).
- Use deliberate function-local imports for settings-safe startup and operational dependencies (`src/crud_views/experimental/navigation/__init__.py`, `src/crud_views/experimental/navigation/_integration.py`).
- Importing or constructing navigation declarations must not read configured settings, resolve ViewSets, run providers, or import rendering machinery (`src/crud_views/experimental/navigation/__init__.py`).

**Path Aliases:**
- No frontend path alias system is detected; use Python package imports and relative JS helpers (`tests/test1/test_experimental_navigation_docs.py`, `tests/js/experimental-navigation.test.js`).

## Error Handling

**Patterns:**
- Raise Django `ImproperlyConfigured` for invalid integration declarations/attachments; name the invalid navigation/owner and preserve translated lookup causes with `raise ... from exc` (`src/crud_views/experimental/navigation/_integration.py`).
- Report statically detectable problems through Django checks with stable identifiers (`src/crud_views/checks.py`, `src/crud_views/experimental/navigation/_integration.py`).
- Keep navigation checks declarative: do not run providers, evaluate dynamic labels, or query the database (`tests/test1/test_experimental_navigation_checks.py`).
- Reuse shared link access and Django permission semantics; navigation permission regressions belong in `tests/test1/test_experimental_navigation_access.py`.
- Follow normal form context hooks: `cv_form_valid(context)` saves the form and updates `context["object"]` (`src/crud_views/lib/views/create.py`).

## Logging

**Framework:** Standard-library `logging` (`src/crud_views/lib/view/label_mode.py`, `src/crud_views/experimental/navigation/_diagnostics.py`).

**Patterns:**
- Navigation uses logger `crud_views.experimental.navigation` and bounded operation/query counts, never SQL or query parameters (`src/crud_views/experimental/navigation/_diagnostics.py`, `tests/test1/test_experimental_navigation_costs.py`).
- Disabled diagnostics must not construct/install database collectors (`tests/test1/test_experimental_navigation_costs.py`).
- Configuration warnings can be deduplicated by relevant location/value; isolate this mutable state in tests (`src/crud_views/lib/view/label_mode.py`, `tests/test1/conftest.py`).
- Browser runners write structured runtime/assets/screenshots/source/cleanup receipts (`tests/browser/experimental-navigation.cjs`).

## Comments

**When to Comment:**
- Explain behavioral constraints and ordering: settings-safe imports in `src/crud_views/experimental/navigation/__init__.py`, URL loading before registry snapshots in `src/crud_views/checks.py`.
- Document compatibility exceptions beside the relevant logic (`noxfile.py`).
- Keep recipe markers adjacent to executable published code; tests extract those exact bodies (`docs/reference/experimental_navigation.md`, `tests/test1/test_experimental_navigation_docs.py`).
- Keep Breaking changelog entries synchronized with `docs/migrating-1.0.md` before 1.0, as required by `CLAUDE.md`.

**JSDoc/TSDoc:**
- No required JSDoc convention detected. Public Python records use docstrings; JS lifecycle constraints use inline comments (`src/crud_views/experimental/navigation/__init__.py`, `tests/js/helpers/load.js`).

## Function Design

**Size:** No enforced size threshold in `pyproject.toml`; prefer bounded, separately named helpers as in `src/crud_views/experimental/navigation/_integration.py`.

**Parameters:**
- Preserve cooperative Django mixin signatures and `super()` composition (`src/crud_views/experimental/navigation/_integration.py`).
- Public navigation declarations use keyword-only arguments/dataclasses and explicit `NavigationContext` records (`src/crud_views/experimental/navigation/__init__.py`).
- Pass root/known ancestors explicitly; do not infer missing relationships or fetch a missing owner in `_navigation_context()` (`src/crud_views/experimental/navigation/_integration.py`).

**Return Values:**
- Separate declarations from resolved output: `Navigation.resolve()` returns `ResolvedNavigation` (`src/crud_views/experimental/navigation/__init__.py`).
- Reuse results explicitly; `to_data()` returns detached recursive copies and `render()` uses saved output without rerunning providers/hooks (`src/crud_views/experimental/navigation/__init__.py`, `tests/test1/test_experimental_navigation_docs.py`).
- Declaration availability does not imply execution: context attachment exposes declarations, while explicit resolution runs work (`src/crud_views/experimental/navigation/_integration.py`).

## Module Design

**Exports:**
- Expose supported symbols through package entry points and explicit `__all__` where present (`src/crud_views/experimental/navigation/__init__.py`).
- Keep experimental functionality opt-in under `src/crud_views/experimental/`; unused declarations must not change stable response bytes, SQL, assets, or markup (`tests/test1/test_experimental_navigation_preservation.py`).
- Use dedicated template tags, templates, and static paths (`src/crud_views/templatetags/crud_views_experimental_navigation.py`, `src/crud_views/templates/crud_views/experimental/navigation/`, `src/crud_views/static/crud_views/experimental/navigation/`).
- Enhance readable HTML progressively and use the shared collapse adapter contract instead of private Bootstrap internals (`tests/js/experimental-navigation.test.js`).

**Barrel Files:**
- Python `__init__.py` files provide convenience exports; preserve public compatibility through `tests/test1/test_public_api_surface.py` and `tests/test1/test_experimental_navigation.py`.
- Developer maintainability is a hard project constraint: prefer explainable, bounded, opt-in changes over hidden state or broader machinery (`CLAUDE.md`).

---

*Convention analysis: 2026-12-01*
