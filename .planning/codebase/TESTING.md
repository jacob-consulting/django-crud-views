---
last_mapped_commit: ee110780a61d7a350928d680affcbe43fae1dc20
last_mapped_at: 2026-11-29
---
# Testing Patterns

**Analysis Date:** 2026-11-29

## Test Framework

**Runner:**
- pytest with pytest-django, pytest-xdist, pytest-cov, pytest-mock, and pytest-random-order (`pyproject.toml` test extra).
- Configuration: `pyproject.toml` uses `--strict-markers`; `tests/test1/conftest.py` configures Django in `pytest_configure()`.

**Assertions and tools:**
- Prefer plain `assert`, `pytest.raises(..., match=...)`, `caplog`, `override_settings`, and `monkeypatch`.
- Parse rendered HTML with `lxml`/`cssselect` helpers such as `Table` in `tests/lib/helper/boostrap5.py`; use `tests/lib/helper/golden.py` for normalized markup.
- Use `django_assert_num_queries` or `CaptureQueriesContext` for SQL contracts, comparing relative cost where absolute counts are implementation detail.

**Run commands:**
```bash
pytest tests -n auto                         # broad local suite, multicore
pytest tests -n 4                            # bounded workers on shared resources
pytest tests/test1/test_crud.py -v           # focused file
pytest tests/test1/test_crud.py::test_name -v # focused test
pytest tests -n auto --cov                   # coverage; fail_under=88
task test                                   # nox compatibility matrix
```
Use `-n auto` on dedicated machines and `-n 4` when resources are shared; use serial execution only for a concrete isolation/order constraint or a tiny selection.

## Supported Matrix and Verification Evidence

- `noxfile.py` declares Python 3.12/3.13/3.14/3.15 against Django 4.2/5.2/6.0, skipping Django 4.2 on Python 3.14+.
- Durable phase06.53 evidence records the core suite passing with 20,441 tests using six workers; the examples suite passing with 637 tests plus 300 subtests using four workers; Python 3.12/Django 6.0 source-mode verification with `CV_ACCESS_RECORD_REQUESTS=0`; and a strict MkDocs pass.
- Exact recorded commands and results are in `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/evidence/03/full.{json,xml,log}`, `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/evidence/regression/examples-receipt.json`, `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/evidence/regression/examples.{xml,log}`, and `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/evidence/03/mkdocs.{json,log}`.

## Test File Organization

- Core tests are separate from source under `tests/test1/`, mostly flat and topic-focused. Test apps and fixtures live in `tests/test1/app/`, `tests/test1/od_app/`, `tests/test1/project/`, and `tests/test1/conftest.py`.
- Shared helpers are in `tests/lib/helper/` (`user.py`, `forms.py`, `guardian.py`, `icons.py`, `golden.py`). Browser/server checks are in `tests/browser/`; example tests are under `examples/bootstrap5/`.
- Name files `test_<topic>.py` and functions `test_<behavior>`; split a feature by contract (for example `test_bulk_source.py`, `test_bulk_scope.py`, `test_bulk_flow.py`, `test_bulk_return.py`).
- JavaScript unit tests are `tests/js/**/*.test.js`, integration tests are `tests/js-integration/**/*.test.js`, and shared setup/helpers are under `tests/js/helpers/`.

## Test Structure

Module-level functions are the default; classes group related contracts. Database tests use `@pytest.mark.django_db`, real Django clients, and boundary assertions.

```python
@pytest.mark.django_db
def test_detail_author(client_user_author_view, author_douglas_adams):
    response = client_user_author_view.get(f"/author/{author_douglas_adams.pk}/detail/")
    assert response.status_code == 200
    assert "Douglas" in response.content.decode("utf-8")
```

Use `@pytest.mark.parametrize` for modes, permissions, types, and malformed inputs. Assert exact bytes for compatibility contracts, parsed DOM for structure/accessibility, and state for lifecycle behavior (`tests/test1/test_crud.py`, `tests/test1/test_access_trace_contract.py`).

## Fixtures and Isolation

- `tests/test1/conftest.py` configures in-memory SQLite `default` and `shard` databases, optional apps, middleware, templates, and `CRUD_VIEWS_STRICT=True`.
- Stable fixture names are `cv_<model>`, `user_<model>_<permission>`, `client_user_<model>_<permission>`, and model data fixtures such as `author_douglas_adams`.
- Grant permissions with `user_viewset_permission(user, viewset, "view")` from `tests/lib/helper/user.py`.
- Snapshot/restore module-global registries and theme registrations with fixtures and `monkeypatch` teardown; examples include `asset_registry` and label-mode isolation fixtures in `tests/test1/conftest.py`.
- Use `override_settings` for scoped Django configuration and never rely on test order.

## Mocking

Use pytest `monkeypatch` primarily, `override_settings` for settings, and `mocker`/`unittest.mock` where call assertions or decorators are clearer. Mock external boundaries and deterministic clocks, not the ViewSet/request path under test. Examples: resolver overrides in `tests/test1/test_card_label_modes.py` and clock patching in `examples/bootstrap5/project/test_ratelimit.py`.

## HTML, Golden, and Security Assertions

- Use DOM parsers for structure, attributes, accessible names, and hostile-input escaping; retain byte-exact captures for public compatibility (`tests/test1/test_breadcrumb.py`, `tests/test1/test_access_trace_contract.py`).
- Golden files belong under `tests/test1/golden/` and are checked via `tests/lib/helper/golden.py`. Regenerate only with `CV_UPDATE_GOLDEN=1` and review changes.
- Assert hostile labels/URLs do not create markup or active attributes (`tests/test1/test_navbar_templates.py`, table-header tests).

## Coverage and Test Types

- Coverage in `pyproject.toml` includes all five `src/crud_views*` packages, maps installed package paths back to `src/`, shows missing lines, skips empty files, and fails below 88%. Nox writes one XML report per Python/Django session.
- Unit/contract tests cover resolvers, checks, helpers, and rendering in `tests/test1/test_*.py`.
- Integration tests use real Django models, permissions, templates, optional integrations, and in-memory databases in `tests/test1/`.
- Browser/example checks use `tests/browser/` servers/scripts and the `noxfile.py::examples` session under `examples/bootstrap5/`.
- JavaScript unit tests use Vitest/jsdom (`vitest.config.js`); run `npm test` or `npm run test:watch`. JavaScript integration tests use `vitest.integration.config.js` and the Python bridge in `tests/js-integration/python.js`; run `npm run test:integration`. Node >=20 is declared in `package.json`.

## Common Patterns

**Async:** Python request tests use Django `Client` synchronously. JavaScript tests use async setup and event handling where needed.

**Error testing:** Use `pytest.raises` with stable message fragments, inspect Django check IDs/messages, and assert denied HTTP status/redirect plus unchanged database state.

**Query budgets:** Capture baseline and feature-enabled queries and compare relative counts/categories; avoid absolute counts unless explicitly contractual (`tests/test1/test_bulk_source.py`, `tests/test1/test_navbar_costs.py`).

---

*Testing analysis: 2026-11-29*
