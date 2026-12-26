---
last_mapped_commit: d90536802061b2b110b4dbca22f40759b9253cd9
last_mapped_at: 2026-12-26
---
# Coding Conventions

**Analysis Date:** 2026-12-26

## Naming Patterns

**Files:**
- Use snake_case Python modules under `src/`; concrete view modules follow their operation, such as `src/crud_views/lib/views/create.py`.
- Name Python behavioral tests `test_<subject>.py`, following `tests/test1/test_crud.py`; JavaScript tests use `<subject>.test.js` under `tests/js/`.
- Template names expose override boundaries: `src/crud_views/templates/crud_views/view_create.html`, `src/crud_views/templates/crud_views/view_create.content.html`, and `src/crud_views/templates/crud_views/snippets/`.

**Functions:**
- Use snake_case; public view configuration/hooks use `cv_`, such as `cv_form_valid` in `src/crud_views/lib/views/create.py`. Private helpers use a leading underscore.
- Workflow transitions use `wf_`, documented in `CLAUDE.md` and demonstrated in `tests/test1/app/models.py`.
- Name tests for observable behavior, following `test_create_author` in `tests/test1/test_crud.py`.

**Variables:**
- Use snake_case locals and UPPER_SNAKE_CASE module constants, following `src/crud_views/lib/view/label_mode.py`.
- Prefix CrudView-specific attributes with `cv_`; retain Django names such as `template_name` and `object` in `src/crud_views/lib/views/create.py`.
- Fixtures identify their role: `cv_author`, `user_author_view`, and `client_user_author_view` in `tests/test1/conftest.py`.

**Types:**
- Use PascalCase classes, `Mixin` suffixes, and `PermissionRequired` variants; see `CreateViewParentMixin` and `CreateViewPermissionRequired` in `src/crud_views/lib/views/create.py`.
- Use Python 3.12-compatible built-in generics and union syntax, such as `dict[str, str]` and `str | None`, following `src/crud_views/lib/view/label_mode.py` and `src/crud_views/lib/views/create.py`.
- Distinguish shared constants from Pydantic fields with `ClassVar`, following `ViewSet.PK` in `src/crud_views/lib/viewset/__init__.py` and constants in `src/crud_views/lib/settings.py`.
- Annotations are selective; preserve readable Django hook signatures following `src/crud_views/lib/views/create.py`.

## Code Style

**Formatting:**
- Use Ruff `>=0.17,<0.18`, declared in `pyproject.toml`, with 120-character lines, double quotes, and space indentation.
- Run `task format` for `uv run ruff format .`, defined in `taskfile.yaml`.
- `.pre-commit-config.yaml` pins Ruff hooks to `v0.17.1` and runs both `ruff-check` and `ruff-format`.
- `.github/workflows/lint.yml` runs `ruff format --check .` and `ruff check .`.
- JavaScript uses modern syntax and neighboring formatting; `package.json` declares tests but no JavaScript formatter/linter command.

**Linting:**
- Preserve Ruff's explicit selection `E`, `F`, `I`, `UP`, `B`, `C4`, `SIM`, and `RUF` in `pyproject.toml`.
- Ruff excludes `superpowers/**` and `.planning/**` in `pyproject.toml`.
- `RUF012` is ignored for `tests/**`, `examples/**`, and `**/migrations/*`; production mutable class attributes still require deliberate ownership under `pyproject.toml`.
- Use narrow, explained suppressions, such as the registry-triggering `# noqa: F401` import in `tests/test1/test_bulk_checks.py`.
- `task check` applies Ruff fixes in `taskfile.yaml`; CI's lint commands are read-only in `.github/workflows/lint.yml`.

**Presentation and semantic variants:**
- Keep action variants semantic and resolve appearance through `src/crud_views/lib/button_classes.py`; use theme registrations or `CRUD_VIEWS_BUTTON_CLASSES` for class overrides, following `docs/reference/buttons.md` and `docs/reference/theme.md`.
- Keep repeated stock list/card actions unfilled at rest. In `src/crud_views/lib/button_classes.py`, `card:primary` uses `btn btn-outline-primary btn-sm`; secondary, tertiary, danger, and menu-toggle use `btn btn-outline-secondary btn-sm`. Preserve the lead action's primary variant, as documented in `docs/reference/buttons.md`.
- Follow `docs/reference/buttons.md` when declaring emphasis: a container declares at most one primary action and may declare none; no system check enforces this presentation guidance. Form submits and the stock bulk toolbar retain their filled defaults in `src/crud_views/lib/button_classes.py`.
- Treat core/workflow class key names and structural semantics as the stable theme API; default CSS strings belong to the presentation tier, following `docs/reference/buttons.md`.

**Table cell rendering:**
- Compose detail columns with `LinkDetailColumnMixin` before the django-tables2 base. Let `super().get_url(...)` determine the destination and preserve `None` in wrapper hooks. Independent `linkify` callables own their URL and access decisions. Follow `src/crud_views/lib/table/columns.py` and the example in `docs/reference/list_view.md`.
- Bind the table to a host view with `request.user` for checked rendering. Use the private shared link-access path in `src/crud_views/lib/link_access.py` to check ancestors, own permission, then state. Pass the original row and already-resolved ancestors where appropriate. Preserve the target's separate request-side authorization.
- For a per-parent link rule, override `cv_has_access_for_parent(cls, user, parent_obj)` on the nested collection. An override replaces the destination's own permission check. Call `super()` to retain the inherited requirement as well. Keep object-specific checks in `cv_has_access` and state in `cv_action_enabled` (`docs/reference/link_access.md`).
- Keep checked child template state local to the rendered cell. Copy the column and merge fresh `extra_context`, and restore the bound column's fields in `finally`. See `_render_child_cell` and `_bind_template_cell` in `src/crud_views/lib/table/columns.py`.
- Keep refused detail content readable as an unlinked ID or short UUID with the full UUID in its title. For refused child cells, use the target's hide/disable policy and the escaped `src/crud_views/templates/crud_views/columns/child_disabled.html` leaf. `docs/development/stability.md` classifies `check_access` as a stable constructor option and the disabled-child override and its context as provisional.

**Request permissions and action state**
- Keep link decisions separate from request authorization. On plain views, enforce project rules in `cv_check_request(self)` after ancestor admission. Read `self.request`, `cv_get_parent_object()` or `cv_get_action_object()` because the handler may still need to set `self.object`. See `src/crud_views/lib/view/base.py` and `docs/reference/permissions_and_access.md`.
- Return `super().cv_check_request()` on success to preserve cooperative checks. Only `None` continues dispatch. Return an HTTP response to stop or raise `PermissionDenied` or `Http404`. Boolean returns are invalid. Keep modal response handling in shared dispatch in `src/crud_views/lib/view/base.py`.
- Keep state rules in `cv_action_enabled`. Plain dispatch evaluates overrides on allowed methods except OPTIONS. The default adds no lookup. Core permission checks and Guardian object or parent checks can own state earlier or on each lookup. Preserve those paths in `src/crud_views/lib/view/base.py` and `src/crud_views_guardian/lib/mixins.py`.

## Import Organization

**Order:**
1. Standard library imports.
2. Django and other third-party dependencies.
3. Package/project imports, followed by relative sibling imports.

- Follow `src/crud_views/lib/views/create.py` and Ruff's `I` rules in `pyproject.toml`.
- Use local imports when Django setup timing or dependency cycles require them; fixtures in `tests/test1/conftest.py` defer model imports, and registration helpers in `src/crud_views/lib/view/label_mode.py` defer shared constants.
- Import `tests.test1.project.urls` before registry snapshots when startup registration matters, following `tests/test1/test_bulk_checks.py`.

**Path Aliases:**
- No custom Python import alias mapping is declared in `pyproject.toml`; use installed packages from `src/` and repository test imports such as `tests.lib.helper.user`.
- Static JavaScript tests resolve package scripts through `tests/js/helpers/load.js`; reuse that loader.

## Error Handling

**Patterns:**
- Use domain exceptions from `src/crud_views/lib/exceptions.py` for view/ViewSet failures and Django exceptions for request/configuration boundaries; `src/crud_views/lib/view/base.py` uses `ImproperlyConfigured` for invalid cancel destinations.
- Preserve strict mode: `is_strict()` reads `CRUD_VIEWS_STRICT`, falling back to `DEBUG`, in `src/crud_views/lib/exceptions.py`.
- `ignore_exception` catches its declared exception, re-raises in strict mode, and otherwise logs a traceback before returning its declared default in `src/crud_views/lib/exceptions.py`.
- Validate Pydantic configuration through `field_validator`/`model_validator`, raising clear `ValueError` messages, following `src/crud_views/lib/viewset/__init__.py`.
- Validate registration input before publishing a copied state snapshot under a lock, following `register_label_mode_defaults` in `src/crud_views/lib/view/label_mode.py`.
- Keep startup diagnostics in `src/crud_views/checks.py` and document IDs in `docs/reference/check_ids.md`. The policy in `docs/development/stability.md` forbids renumbering or reusing stable IDs. Wording is outside that promise.
- For a project check that requires all routes, call `crud_views.checks.url_configuration_loaded()` before `ViewSet.registered()`. Follow `docs/reference/check_ids.md` and report a project-owned error if traversal fails. Successful traversal during a reentrant import can still see incomplete registrations. Guardian checks in `src/crud_views_guardian/checks.py` continue with available registrations on failure.
- Use `ViewSet.registered()` in `src/crud_views/lib/viewset/__init__.py` for a registration-order tuple without URL imports. Membership is fixed under the registry lock. Each member's `get_all_views()` mapping stays live.
- Extend feature tests and `docs/reference/check_ids.md` for a new check. `tests/test1/test_check_ids.py` compares exact source/reference inventories, rejects duplicate documentation rows, and fails unsupported source expressions through a bounded, nonexecuting AST reader.
- Keep unknown icon prefixes (`crud_views.W352`) and unsupported aliases (`crud_views.W357`) independently diagnosable and silenciable, following `tests/test1/test_icons_checks.py`.
- In `src/crud_views_workflow/lib/execution.py`, handle `ConcurrentTransition` at the engine's object save. The public `run_transition` helper raises Django `ValidationError` with code `concurrent_transition`. In the view, attach the error to the transition field, reload through the scoped queryset on the selected database alias after the write boundaries unwind, and refresh choices on the bound form (`src/crud_views_workflow/lib/views.py`). Let unexpected errors from transition bodies, history writes, and hooks propagate.
- Render the terminal conflict message even when no transition choices remain. Follow `src/crud_views_workflow/lib/forms.py` for radio layouts and `src/crud_views_workflow/templates/crud_views_workflow/view_workflow.action.html` for button layouts. Reuse the escaped alert in `src/crud_views_workflow/templates/crud_views_workflow/transition_conflict.html` and keep the translated message in sync with `src/crud_views_workflow/locale/de/LC_MESSAGES/django.po` and `src/crud_views_workflow/locale/de/LC_MESSAGES/django.mo`.
- Keep detail lookup fallback scoped to `_detail_destination` in `src/crud_views/lib/table/columns.py`. A missing detail registration follows strict mode. `NoReverseMatch` and failures inside permission or state hooks propagate. A checked child with a reversible URL and missing view key raises `ViewSetKeyFoundError` in either strict setting.

## Logging

**Framework:** Standard-library `logging`, using module-level `logging.getLogger(__name__)` in `src/crud_views/lib/exceptions.py` and `src/crud_views/lib/view/label_mode.py`.

**Patterns:**
- Use parameterized logging calls; `ignore_exception` logs the function name and `exc_info=True` in `src/crud_views/lib/exceptions.py`.
- Preserve fallback deduplication: `src/crud_views/lib/view/label_mode.py` logs once per `(location, repr(value))` using a lock-protected warning set.
- Assert warnings with `caplog` and strict-mode exceptions, following `tests/test1/test_form_button_checks.py`; reset warning state through `tests/test1/conftest.py`.

## Comments

**When to Comment:**
- Explain compatibility constraints, state lifetime, and ownership boundaries, following `src/crud_views/lib/view/label_mode.py` and installed-package provenance comments in `noxfile.py`.
- Explain non-obvious isolation, such as restoring both settings singleton references in `tests/test1/od/conftest.py`.
- Synchronize behavioral documentation: `tests/test1/test_theme_adoption_docs.py` executes theme/migration recipes, and `examples/bootstrap5/test_tutorial_checkpoints.py` executes marked tutorial code.
- Keep feature summaries aligned between `README.md` and `docs/index.md`. Declare views, tables, and forms explicitly. The host owns layout and navigation, and the package renders HTML on the server. Link to the downstream CoreUI and Tabler companion themes.
- Keep showcase copy translatable with `translate`/`blocktranslate`, descriptive image alt text, captions and full-size links, following `examples/bootstrap5/theming/templates/theming/index.html`. Reuse canonical images for both docs and example rendering, and keep capture receipts outside the image directory (`examples/bootstrap5/theming/CAPTURES.md`, `examples/bootstrap5/project/settings.py`).
- Until 1.0, pair a new `### Breaking` entry in `CHANGELOG.md` with `docs/migrating-1.0.md`, as required by `CLAUDE.md`. Follow the built-in table link entry for an actionable compatibility option, a linked migration subsection, a checklist item, and examples of changed output. `tests/test1/test_link_access_docs.py` verifies these references.
- Keep pending changes in the first level-two release section of `CHANGELOG.md`. Use `tests/test1/changelog.py::current_release_section` for documentation assertions. Select a published release by exact `version=` when the assertion belongs to it, following `tests/test1/test_check_ids.py`.

**JSDoc/TSDoc:**
- Python uses ordinary triple-quoted docstrings, including state contracts and unsupported cases in `src/crud_views/lib/view/label_mode.py`.
- No TypeScript documentation convention applies to the JavaScript harness; `tests/js/helpers/load.js` explains browser-emulation limits with line comments.

## Function Design

**Size:** No numeric function-length gate is configured in `pyproject.toml`. Prefer bounded, explainable changes under the maintainability rule in `CLAUDE.md`; follow operation hooks in `src/crud_views/lib/views/create.py`.

**Parameters:**
- Preserve Django CBV signatures and cooperative `super()` composition; `CreateViewParentMixin.cv_form_valid` in `src/crud_views/lib/views/create.py` attaches parents around saving according to relationship type.
- Extend ViewSet query scope through `super().get_queryset(view)` so the model's `_default_manager`, ancestor filters, and ViewSet ordering carry through. Extend one view through `super().get_queryset()`. `src/crud_views_guardian/lib/viewset.py` preserves a supplied `qs` and uses `_default_manager` for the default scope. See `src/crud_views/lib/viewset/__init__.py` and `docs/reference/querysets.md`.
- Use explicit keyword configuration for check/settings helpers, following `label_mode_check` in `src/crud_views/lib/view/label_mode.py`.
- Keep form ownership explicit; `tests/test1/test_theme_form_ownership.py` checks helper hooks, copying, hidden fields, and owner precedence.

**Return Values:**
- Return simple typed data from pure helpers where practical, following `is_label_mode` in `src/crud_views/lib/view/label_mode.py`.
- Mutating hooks can update `self.object` and context; retain the `cv_form_valid` contract in `src/crud_views/lib/views/create.py`.

## Module Design

**Exports:**
- Keep core behavior in `src/crud_views/lib/` and optional integrations in their own packages, as declared in `pyproject.toml`.
- Keep experimental navigation opt-in through `INSTALLED_APPS`, following `CLAUDE.md`; `tests/test1/test_theme_adoption_docs.py` guards experimental settings/defaults documentation.
- Use declarative class attributes and cooperative mixins, following `src/crud_views/lib/views/create.py`.
- Protect registries during mutation and restore them in tests. Follow `_REGISTRY_LOCK` in `src/crud_views/lib/viewset/__init__.py` and `bulk_registry` in `tests/test1/test_bulk_checks.py`.

**Barrel Files:**
- Supported convenience imports live in `src/crud_views/lib/view/__init__.py`, `src/crud_views/lib/views/__init__.py`, and `src/crud_views/lib/crispy/__init__.py`; extend the appropriate public surface when exposing a supported feature.

---

*Convention analysis: 2026-12-26*
