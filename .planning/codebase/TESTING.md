---
last_mapped_commit: df9816987f645e30ac3448563fa03105c10e046c
last_mapped_at: 2026-11-29
---
# Testing Patterns

**Analysis Date:** 2026-11-29

## Test Framework

**Runner:**
- pytest with pytest-django, pytest-xdist, pytest-cov, pytest-mock, and pytest-random-order (`pyproject.toml` test extra). These dependencies have no version pins in that manifest; do not infer runtime versions from the extras list.
- Configuration: `pyproject.toml` uses `--strict-markers`; `tests/test1/conftest.py` configures Django in `pytest_configure()`.

**Assertion Library:**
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
task test                                   # nox sessions; removes .nox afterwards
nox -s "tests-3.12(django='6.0')"             # installed distribution, recorder off and on
npm test                                    # JavaScript unit tests
npm run test:watch                          # JavaScript watch mode
npm run test:integration                    # JavaScript/Python integration
```
Use `-n auto` on dedicated machines and a bounded `-n N` when resources are shared. This is the developer's explicit preference in `CLAUDE.md`. Use serial execution only for a concrete isolation/order/debugging constraint or a tiny selection; explain the reason. Do not interrupt an active verification merely to change worker count. Python watch mode is not configured (`pyproject.toml`); JavaScript watch mode is defined in `package.json`.

**Checkout-source versus installed-package lanes:**
- `taskfile.yaml` installs the project non-editably. After source edits, a bare `pytest` can therefore import an installed copy. For cached checks, explicitly use checkout `PYTHONPATH` and verify `crud_views.__file__` before interpreting results (`noxfile.py`, `.planning/phases/06.54-make-generated-breadcrumb-links-respect-target-access-stage/06.54-REVIEW-VERIFICATION.md`).
- A cached source check can use `PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests -n 6 -q` from the repository root when that environment exists. This uses its dependencies but imports checkout code; it does not verify a fresh installation.
- The complete core `noxfile.py::tests` session installs the distribution, clears `PYTHONPATH`, and asserts the imported package resides under `purelib`/`platlib`, outside checkout `src/`. It then runs all `tests` with recorder off and coverage, followed by recorder on with `--no-cov`. Preserve the import-origin assertion when changing this lane.
- `noxfile.py::examples` installs package extras and runs from `examples/bootstrap5/`; its `pytest.ini` uses `DJANGO_SETTINGS_MODULE=project.settings`. Pass `-n N` through nox positional arguments when running broad examples checks on shared resources. This session does not contain the core lane's explicit origin assertion.

## Supported Matrix and Verification Evidence

- `noxfile.py` declares Python 3.12/3.13/3.14/3.15 against Django 4.2/5.2/6.0, skipping Django 4.2 on Python 3.14+.
- The phase 06.54 post-review audit records 20,499 core tests passing, 637 example tests plus 300 subtests passing, and a separate 156-test recorder-enabled breadcrumb selection. Runs use six workers, cached Python 3.12.3/Django 6.0.10 environments, and explicit checkout-source imports. Examples report six workflow queryset ordering warnings (`.planning/phases/06.54-make-generated-breadcrumb-links-respect-target-access-stage/06.54-REVIEW-VERIFICATION.md`).
- Exact commands, source identity, hashes, and results are in `.planning/phases/06.54-make-generated-breadcrumb-links-respect-target-access-stage/evidence/post-review/audit.json` and its `full.json`, `examples.json`, `focused.json`, `recorder.json`, and `mkdocs.json` receipts. This evidence establishes the recorded source runtime, not a local full-matrix pass, installed-distribution acceptance, full recorder-enabled suite, or browser/standalone JavaScript validation.

**CI responsibilities:**
- `.github/workflows/tests.yml` runs the Python matrix's nox core and examples sessions and uploads session-specific coverage XML. `noxfile.py` defines separate crispy-floor sessions; `manage_report_floor` is an opt-in manual gate and is not invoked by this workflow.
- `.github/workflows/lint.yml` runs Ruff format/check and `nox -s package`; `scripts/check_dist.py` checks wheel/sdist allowlists.
- `.github/workflows/js.yml` runs `npm ci --ignore-scripts` and `npm test` on Node 22. It does not run the separate integration command.
- `.github/workflows/docs.yml` runs `mkdocs build --strict`; `.github/workflows/readme-examples.yml` exercises README setup/server startup on Linux, macOS, and Windows.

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

## Fixtures and Factories

- `tests/test1/conftest.py` configures in-memory SQLite `default` and `shard` databases, optional apps, middleware, templates, and `CRUD_VIEWS_STRICT=True`.
- Stable fixture names are `cv_<model>`, `user_<model>_<permission>`, `client_user_<model>_<permission>`, and model data fixtures such as `author_douglas_adams`.
- Grant permissions with `user_viewset_permission(user, viewset, "view")` from `tests/lib/helper/user.py`.
- Snapshot/restore module-global registries and theme registrations with fixtures and `monkeypatch` teardown; examples include `asset_registry` and label-mode isolation fixtures in `tests/test1/conftest.py`.
- Use `override_settings` for scoped Django configuration and never rely on test order.

**Test data pattern:** Build a small real model chain and actor fixture as in `tests/test1/test_breadcrumb_access.py::breadcrumb_world`; use `SimpleNamespace` to expose related objects and generated view classes. Dynamic route fixtures use `tests/test1/test_ancestor_authorization.py::isolated_routes` to bound registrations and URL configuration.

**Request recorder isolation:** `tests/conftest.py::record_access_requests` is autouse. With `CV_ACCESS_RECORD_REQUESTS=1`, it creates a real `AccessRecorder`, enters `recording(recorder)`, and clears it in `finally`; otherwise it yields `None`. The examples root does not load this sibling conftest, so setting the variable there does not establish recorder coverage. Keep the explicit core recorder gate separate from examples (`examples/bootstrap5/pytest.ini`, `noxfile.py`).

## Mocking

Use pytest `monkeypatch` primarily, `override_settings` for settings, and `mocker`/`unittest.mock` where call assertions or decorators are clearer. Mock external boundaries and deterministic clocks, not the ViewSet/request path under test. Examples: resolver overrides in `tests/test1/test_card_label_modes.py` and clock patching in `examples/bootstrap5/project/test_ratelimit.py`.

Wrap real functions to observe inputs without replacing their behavior, as in `tests/test1/test_breadcrumb_costs.py::_input_spies`:

```python
checks = Mock(wraps=_link_access)
monkeypatch.setattr(breadcrumb_module, "_link_access", checks)
```

Scope identity spies to generated breadcrumb calls and the registered target under test; navbar/action rendering can call the same shared helper. Keep real permissions, scoped querysets, labels, and destination requests when proving access behavior (`tests/test1/test_breadcrumb_access.py`, `tests/test1/test_breadcrumb_costs.py`).

## HTML, Golden, and Security Assertions

- Use DOM parsers for structure, attributes, accessible names, and hostile-input escaping; retain byte-exact captures for public compatibility (`tests/test1/test_breadcrumb.py`, `tests/test1/test_access_trace_contract.py`).
- Golden files belong under `tests/test1/golden/` and are checked via `tests/lib/helper/golden.py`. Regenerate intentionally with `CV_UPDATE_GOLDEN=1` and review changes. The helper tests environment-value truthiness, so even a string value of `0` enables rewriting; leave the variable unset during verification.
- Assert hostile labels/URLs do not create markup or active attributes (`tests/test1/test_navbar_templates.py`, table-header tests).

## Coverage

- Coverage in `pyproject.toml` includes all five `src/crud_views*` packages, maps installed package paths back to `src/`, shows missing lines, skips empty files, and fails below 88%. Nox writes one XML report per Python/Django session.

**View coverage:** `pytest tests -n auto --cov --cov-report=term-missing` uses the configured coverage policy in `pyproject.toml`; request `--cov-report=html` to produce a browsable report.

## Test Types

- Unit/contract tests cover resolvers, checks, helpers, and rendering in `tests/test1/test_*.py`.
- Integration tests use real Django models, permissions, templates, optional integrations, and in-memory databases in `tests/test1/`.
- Browser/example checks use `tests/browser/` servers/scripts and the `noxfile.py::examples` session under `examples/bootstrap5/`.
- JavaScript unit tests use Vitest/jsdom (`vitest.config.js`); run `npm test` or `npm run test:watch`. JavaScript integration tests use `vitest.integration.config.js` and the Python bridge in `tests/js-integration/python.js`; run `npm run test:integration`. Node >=20 is declared in `package.json`.

## Common Patterns

**Async Testing:** Python request tests use Django `Client` synchronously (`tests/test1/test_crud.py`). JavaScript tests use async setup, `await`, and `vi.waitFor` where needed (`tests/js/modal.test.js`).

**Error Testing:** Use `pytest.raises` with stable message fragments, inspect Django check IDs/messages, and assert denied HTTP status/redirect plus unchanged database state (`tests/test1/test_breadcrumb_access.py`, `tests/test1/test_delete.py`). For a denied breadcrumb destination, assert host HTTP 200 and the real target's denial separately, then inspect built items, resolved URLs, and DOM anchors. Missing Guardian anonymous backing identity and reached project-hook exceptions have separate contracts in `tests/test1/test_breadcrumb_access.py`.

**Query budgets:** Capture baseline and feature-enabled queries and compare relative counts/categories; avoid absolute counts unless explicitly contractual (`tests/test1/test_bulk_source.py`, `tests/test1/test_navbar_costs.py`).

**Scoped identity and first-build SQL:** `tests/test1/test_breadcrumb_costs.py` wraps `cv_breadcrumb_get` before the real client request and asserts no `_cv_breadcrumb_cache` exists, so it measures the initial build. Categorize SQL by the outer `FROM` table; keep permission/content-type queries separate from model-row budgets. Guarded builds assert zero Book/Publisher/Note reads; direct builders assert one scoped Book read and one Publisher read, including the parent predicate. Identity assertions use `is` for target class, actor, own object, ancestors, and label objects. Repeated `cv_breadcrumb()` asserts the same trail, zero SQL, and no additional label/access calls.

**Recorder parity:** Rerun the same breadcrumb access/cost assertions with `CV_ACCESS_RECORD_REQUESTS=1`; retain their budgets rather than weakening them for observation (`tests/conftest.py`, `tests/test1/test_breadcrumb_access.py`, `tests/test1/test_breadcrumb_costs.py`). The trace runner replaces request handlers for its diagnostic path, so trace output alone does not prove actual page/context rendering (`src/crud_views/lib/access_trace_runner.py`).

---

*Testing analysis: 2026-11-29*
