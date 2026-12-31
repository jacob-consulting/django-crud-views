---
last_mapped_commit: 2137e75f90fb7ac711f1ff7175005f28393f240c
last_mapped_at: 2026-12-31
---
# Coding Conventions

**Analysis Date:** 2026-12-31

## Naming Patterns

**Files**

- Use snake_case modules named for the operation or concern. Follow `src/crud_views/lib/views/action_ordered.py` and `src/crud_views/lib/view/button_data.py`.
- Pair feature tests with `test_<feature>.py` under `tests/test1/`. For a check and its rendering contract see `tests/test1/test_button_classes_checks.py` and `tests/test1/test_button_classes_templates.py`.

**Functions**

- Use snake_case for functions and leading underscores for private helpers. Keep Django hooks such as `get_queryset` and `dispatch` under their framework names. Use `cv_` for public CRUD hooks and `_cv_` for internal methods in `src/crud_views/lib/view/base.py`.
- Prefix workflow transition methods with `wf_` in models such as `tests/test1/app/models.py`.

**Variables**

- Name view configuration with `cv_` and preserve Django attributes such as `template_name`. Match operation keys to the registered sibling views. For example, `src/crud_views/lib/views/create.py` sets

```python
cv_key = "create"
cv_object = False
cv_path = "create"
cv_success_key = "list"
```

- Use uppercase constants for fixed identifiers such as `CORE_KEY` in `src/crud_views/lib/assets.py`. Use `CRUD_VIEWS_` for Django settings consumed by `src/crud_views/lib/settings.py`.

**Types**

- Use PascalCase. Name a reusable behavior with the `Mixin` suffix and a protected concrete view with `PermissionRequired`. See `CreateViewParentMixin` and `CreateViewPermissionRequired` in `src/crud_views/lib/views/create.py`.
- Retain the permission mapping in `AGENTS.md`. List and detail require view, create requires add, update requires change and delete requires delete.

## Code Style

**Formatting**

- Follow Ruff's 120-character limit, space indentation and double quotes in `pyproject.toml`. Run `task format` from the root using `taskfile.yaml`.
- The hooks in `.pre-commit-config.yaml` run `ruff-check` then `ruff-format` at v0.17.1. CI runs `ruff format --check .` and `ruff check .` in `.github/workflows/lint.yml`.

**Linting**

- Run `task check` for Ruff autofixes. The selected families in `pyproject.toml` are E, F, I, UP, B, C4, SIM and RUF.
- Keep mutable class defaults explicit in package code. RUF012 exceptions cover tests, examples and migrations. The breadcrumb separator `›` is allowed. Ruff excludes `.planning/**` in `pyproject.toml`.

## Import Organization

**Order**

1. Place standard library imports first, followed by third-party imports such as Django.
2. Group absolute project imports and then relative sibling imports with blank lines between groups. See `src/crud_views/lib/views/create.py`.
3. Defer Django model imports in test fixtures until configuration is ready, as in `tests/test1/conftest.py`.

**Path Aliases**

- Import installed packages by their Django app names. Use `from crud_views.lib.view import CrudView` as in `src/crud_views/lib/views/create.py`. The distribution uses a `src/` layout in `pyproject.toml`.

## Error Handling

**Patterns**

- Validate declarative fields at the model boundary with Pydantic validators in `src/crud_views/lib/viewset/__init__.py`. Report discoverable configuration problems through Django checks in `src/crud_views/checks.py` and `src/crud_views/lib/view/base.py`.
- Raise `ImproperlyConfigured` for invalid runtime configuration and `PermissionDenied` for denied access. See the distinct paths in `src/crud_views/lib/ancestors.py`. Include the offending key or declaration in configuration messages as in `src/crud_views/lib/assets.py`.
- Keep check IDs stable and document them in `docs/reference/check_ids.md`. The inventory in `tests/test1/test_check_ids.py` reserves `crud_views.E332` and `crud_views.E333` for `crud_views_widget_datetimepicker`.
- Share declaration checks through `_inaccessible_actions_problem` in `src/crud_views/lib/view/visibility.py`. Require both `permission` and `state` in a dict, each with `hide` or `disable`. Report the first missing key, unexpected key or invalid mode. Preserve the raw setting for `crud_views.E104` in `src/crud_views/lib/settings.py` and use `viewset.E207` for view declarations in `src/crud_views/lib/view/base.py`.
- Use a plain Pydantic field validator in `src/crud_views/lib/viewset/__init__.py` to preserve dict identity and reject other mappings. Treat the first non-None declaration from view, ViewSet or setting as a complete read-only value in `src/crud_views/lib/view/base.py`.

## Logging

**Framework**

- Use Python logging with `logging.getLogger(__name__)` as in `src/crud_views/lib/view/button_data.py`. Experimental navigation uses the named logger in `src/crud_views_experimental/navigation/_diagnostics.py`.

**Patterns**

- Pass values as logging arguments. Describe the affected control and fallback when rendering can continue. See `src/crud_views/lib/view/label_mode.py`.
- Resolve refused actions through `_inaccessible_action_mode` in `src/crud_views/lib/view/visibility.py`. Name the action using `cv_action_key` then `cv_key` when available. Use the view's `__qualname__` for direct mode queries in `src/crud_views/lib/view/base.py` and child links in `src/crud_views/lib/table/columns.py`. Raise `ImproperlyConfigured` in strict mode for an invalid declaration. Otherwise warn on each call and hide the action.
- Preserve traceback context with `exc_info=True` when deliberately ignoring a recoverable exception in `src/crud_views/lib/exceptions.py`.

## Comments

**When to Comment**

- Explain constraints that affect maintenance. For example, `src/crud_views/lib/viewset/__init__.py` explains why caller input is saved before validators fill defaults. Document version-specific test selections beside their definitions in `noxfile.py`.

**JSDoc/TSDoc**

- Use Python docstrings for public hooks and session contracts. See `src/crud_views/lib/views/create.py` and `noxfile.py`.

## Function Design

**Size**

- Keep each hook focused on its operation. Extract named helpers for separate checks as in `src/crud_views/checks.py`. Favor bounded opt-in behavior and inspect extra queries or hidden state under the maintainability rule in `AGENTS.md`.

**Parameters**

- Preserve Django signatures and cooperative mixin calls. Use keyword-only switches for optional behavior as in `_cv_ancestor_actor_response(self, *, protected: bool)` in `src/crud_views/lib/view/base.py`.

**Return Values**

- Follow the hook contract. For example, `cv_check_request` returns `HttpResponse | None` and `checks` returns `Iterable[Check]` in `src/crud_views/lib/view/base.py`.

- Return a copy of usable button data before inspecting the configured mode. In `src/crud_views/lib/view/visibility.py`, `cv_resolve_action` gives permission refusal priority over state refusal. Return `None` for a hidden action and clear `cv_url` for a disabled action.

## Module Design

**Exports**

- Keep public names explicit. Coordinate changes to deletion exports with the documented API and identity tests in `tests/test1/test_public_api_surface.py` and `src/crud_views/lib/deletion.py`.
- When adding a breaking changelog entry before 1.0.0, update `docs/migrating-1.0.md` alongside `CHANGELOG.md` per `AGENTS.md`.

**Barrel Files**

- Re-export supported names through the relevant package initializer with `__all__` as in `src/crud_views/lib/view/__init__.py`. Keep the distribution version in `src/crud_views/__init__.py` aligned with `pyproject.toml`.
- Set `cv_viewset` on a concrete class to register it through `src/crud_views/lib/view/meta.py`. Follow the declarations in `tests/test1/app/views.py`.

---

*Convention analysis: 2026-12-31*
