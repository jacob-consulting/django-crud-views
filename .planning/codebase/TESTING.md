---
last_mapped_commit: 1013392c16a752a5db52e84dba7a9d79768696ef
last_mapped_at: 2026-12-01
---
# Testing Patterns

**Analysis Date:** 2026-12-01

## Test Framework

**Runner:**
- Python: pytest with pytest-django, pytest-xdist, pytest-cov, pytest-mock, pytest-random-order; dependency versions are unpinned in the `test` extra (`pyproject.toml`).
- Orchestration: nox/uv environments (`noxfile.py`).
- JavaScript: Vitest `^5.1.0`, jsdom `^31.0.0`, jQuery `~3.7.1`; Node `>=20` (`package.json`). CI uses Node 22 (`.github/workflows/js.yml`).
- Browser-validator unit tests use Node `node:test` and `node:assert/strict`: `tests/browser/experimental-navigation.test.cjs`.
- Root pytest enables strict markers (`pyproject.toml`); `tests/test1/conftest.py` configures Django. Example settings/configuration are separate (`examples/bootstrap5/pytest.ini`).

**Assertion Library:**
- Plain Python `assert`, `pytest.raises`, Django helpers and lxml selectors: `tests/test1/test_crud.py`, `tests/test1/test_heading_level.py`, `tests/test1/test_transactions.py`.
- Vitest `expect`/`vi`: `tests/js/modal.test.js`; Node assertions: `tests/browser/experimental-navigation.test.cjs`.

**Run Commands:**
```bash
pytest tests -n auto                             # Broad suite, populated environment
pytest tests/test1/test_crud.py -n 4              # Focused requests
pytest tests -n auto --cov --cov-report=term-missing
pytest tests -n auto --cov --cov-report=html
nox -s "tests-3.12(django='5.2')"                 # Installed package, recorder off/on
nox -s "examples-3.12(django='5.2')"              # Separate example project
nox -s package                                  # Archive inventory
npm test                                        # JS units
npm run test:watch                               # JS watch
CV_FRAGMENT_PYTHON=/absolute/path/to/python npm run test:integration
node --test tests/browser/experimental-navigation.test.cjs
python scripts/check_experimental_install.py     # Fresh wheel activation
node tests/browser/experimental-navigation.cjs --case all --output /tmp/cv-navigation/report.json
```

- Commands derive from `noxfile.py`, `package.json`, `scripts/check_experimental_install.py`, and `tests/browser/experimental-navigation.cjs`; select an available supported interpreter/environment.
- Checkout checks against edits can use `PYTHONPATH=src:.`; ordinary imports may select an installed package. Nox deliberately clears `PYTHONPATH` and asserts site-packages origin (`noxfile.py`).
- Prefer multicore broad runs (`-n auto`, or bounded workers when sharing resources) per `CLAUDE.md`. Tiny focused tests may run serially when worker startup outweighs work.
- No Python watch command is configured in `pyproject.toml` or `taskfile.yaml`.
- Browser commands require their cached runtime/browser and assets; missing prerequisites produce nonpassing evidence (`tests/browser/experimental-navigation.cjs`). These manual commands are separate from `npm test`.

## Test File Organization

**Location:**
- Shared optional recorder fixture: `tests/conftest.py`.
- Main Python suite, configured apps/models/routes and HTML goldens: `tests/test1/`.
- Shared Python helpers: `tests/lib/helper/`.
- JS unit and Python-backed integration suites: `tests/js/`, `tests/js-integration/`.
- Browser drivers, owned servers and validators: `tests/browser/`.
- Example tests live with Django apps under `examples/bootstrap5/`.

**Naming:**
- Feature functions use `test_<expected_behavior>`; fixtures use `cv_<model>`, `user_<model>_<permission>`, `client_user_<model>_<permission>`: `tests/test1/conftest.py`.
- Vitest uses `describe`/`it`, Node uses `test`: `tests/js/modal.test.js`, `tests/browser/experimental-navigation.test.cjs`.

**Structure:**
```text
tests/
  conftest.py
  lib/helper/{user,guardian,golden,forms}.py
  test1/
    conftest.py
    app/{models,views}.py
    project/urls.py
    test_*.py
    golden/
  js/helpers/{setup,load,dom}.js
  js/*.test.js
  js-integration/{python.js,*.test.js}
  browser/{*.cjs,*_server.py,templates/}
examples/bootstrap5/
  pytest.ini
  navigation_demo/tests.py
  project/test_*.py
```

## Test Structure

**Suite Organization:**
Actual request pattern in `tests/test1/test_crud.py`:
```python
@pytest.mark.django_db
def test_detail_author(client_user_author_view: Client, cv_author, author_douglas_adams):
    pk = author_douglas_adams.pk
    response = client_user_author_view.get(f"/author/{pk}/detail/")
    assert response.status_code == 200
    content = response.content.decode("utf-8")
    assert "Douglas" in content
    assert "Adams" in content
```

**Patterns:**
- Use module-level functions and parameterized variants: `tests/test1/test_experimental_navigation_costs.py`, `tests/test1/test_form_buttons_golden.py`.
- The main project configures SQLite in-memory `default`/`shard`, strict errors, auth middleware and installed extension apps (`tests/test1/conftest.py`).
- Main tests explicitly install `crud_views_experimental.apps.CrudViewsExperimentalConfig`; fresh-process tests independently cover omitted-app behavior (`tests/test1/test_experimental_app.py`).
- Use `db` or `@pytest.mark.django_db` for ORM access and transaction-aware helpers for commit/rollback: `tests/test1/test_transactions.py`.
- Settings/monkeypatch fixtures, context managers and yield cleanup isolate registries, theme defaults, warning caches, database routing and ContentType caches (`tests/test1/conftest.py`).
- Avoid persistent accidental ViewSet registrations from test subclasses; patch hooks or use registry-scoped route fixtures (`tests/test1/test_transactions.py`, `tests/test1/test_experimental_navigation_preservation.py`).

## Mocking

**Framework:** pytest `monkeypatch`, `unittest.mock.Mock`, Vitest `vi`; pytest-mock is available (`pyproject.toml`).

**Patterns:**
Actual hook patch/exception pattern from `tests/test1/test_transactions.py`:
```python
monkeypatch.setattr(PublisherCreateView, "cv_form_valid_hook", _boom)
with pytest.raises(Boom):
    # POST the real request and assert persisted state after failure.
    ...
```
- Forbidden-work sentinels prove providers, resolvers and diagnostics do not execute on nonparticipating views (`tests/test1/test_experimental_navigation_preservation.py`).
- `tests/js/helpers/setup.js` installs real jQuery globals and suppresses expected formset debug chatter. `tests/js/helpers/load.js` evaluates shipped static JS against a window proxy with controllable navigation.
- `tests/js/modal.test.js` stubs fetch/adapter boundaries with `vi.fn`, waits for transitions, dispatches DOM events, and restores spies after each test.

**What to Mock:**
- Application hooks, deliberately forbidden expensive operations, browser navigation and network boundaries: `tests/test1/test_transactions.py`, `tests/js/modal.test.js`.
- Runtime/server ownership failures for lifecycle/cleanup tests: `tests/browser/experimental-navigation.test.cjs`.

**What NOT to Mock:**
- Keep ORM saves, permissions, templates and routes real when testing those contracts (`tests/test1/test_crud.py`, `tests/test1/test_experimental_navigation_access.py`).
- Use shipped JS and real Django fragments for composition (`tests/js/helpers/load.js`, `tests/js-integration/formset.test.js`).
- jsdom and synthetic validator fixtures cannot establish computed browser layout or real HTTP acceptance (`tests/browser/experimental-navigation.cjs`).

## Fixtures and Factories

**Test Data:**
- UUID Author, integer Publisher, nested Book, polymorphic Vehicle, workflow Campaign: `tests/test1/app/models.py`.
- Reusable ViewSets, permission-specific users, logged-in clients and named instances such as `author_douglas_adams`: `tests/test1/conftest.py`.
- Permission helpers: `tests/lib/helper/user.py`, `tests/lib/helper/guardian.py`.
- DOM builders: `tests/js/helpers/dom.js`; Python-generated fragments: `tests/js-integration/formset.test.js`.

**Location:**
- HTML snapshots: `tests/test1/golden/`; shared whitespace-normalizing comparison: `tests/lib/helper/golden.py`.
- Set `CV_UPDATE_GOLDEN` only for intentional regeneration and inspect the diff. The heading suite checks exact value `1` and uses its own constrained normalization (`tests/test1/test_heading_level.py`).
- Avoid normalization that hides semantic/class changes; heading tests separately prove generated-target normalization and preserve content headings (`tests/test1/test_heading_level.py`).

## Coverage

**Requirements:** Python enforces 88% coverage across all six packages, including `crud_views_experimental` (`pyproject.toml`). No JS threshold/script is configured in `package.json` or `vitest.config.js`.

**View Coverage:**
```bash
pytest tests -n auto --cov --cov-report=term-missing
pytest tests -n auto --cov --cov-report=html
```

- XML reports are per Python/Django session (`coverage-py<python>-dj<django>.xml` in `noxfile.py`); site-packages measurements map to `src/` (`pyproject.toml`).
- CI uploads per-Python reports to Codecov; four uploads and migration exclusions are configured in `codecov.yml`. Remote statuses differ from pytest's local threshold (`.github/workflows/tests.yml`).
- Nox repeats the entire test suite with `CV_ACCESS_RECORD_REQUESTS=1` and `--no-cov`; the normal pass uses `0`. The root recorder fixture scopes/clears observations per test (`noxfile.py`, `tests/conftest.py`).
- This mapping inspects source/configuration and does not establish a current passing count or coverage percentage. Execution transcripts under `.planning/phases/` establish results only for their recorded revisions, not later source changes.

## Test Types

**Unit Tests:**
- Declarations, settings/checks, identity/export and source/doc contracts: `tests/test1/test_experimental_navigation_registry.py`, `tests/test1/test_heading_docs.py`, `tests/test1/test_public_api_surface.py`.
- jsdom runtime modules/events/adapters: `tests/js/`; report-validator and cleanup failures: `tests/browser/*.test.cjs`.

**Integration Tests:**
- Real requests, forms/formsets, auth/guardian, workflow, nested objects and transactions: `tests/test1/test_crud.py`, `tests/test1/test_transactions.py`, `tests/test1/test_formset_pk_boundary.py`.
- Unused experimental attachments preserve response bytes/query sequences and forbid hidden work (`tests/test1/test_experimental_navigation_preservation.py`).
- Diagnostics count real SQL executions by alias without leaking content (`tests/test1/test_experimental_navigation_costs.py`).
- Python-backed JS formset/config suites are separately selected by `vitest.integration.config.js`; `CV_FRAGMENT_PYTHON` must identify an executable interpreter with dependencies (`tests/js-integration/python.js`). JS CI runs only the default unit suite (`.github/workflows/js.yml`).
- Fresh-process source lifecycle checks cover app omitted/enabled, repeated ready registration, inert pre-settings declarations, class-default overrides, catalogue ownership/compiled parity and German rendering (`tests/test1/test_experimental_app.py`).
- Installed-wheel acceptance builds fresh archives, checks contents, installs into a temporary target, and runs isolated `python -I -S` children outside the checkout with app omitted/enabled. It checks module/template/static origins, absence of editable source loaders, 18 defaults, check ownership, real rendering and absent old paths (`scripts/check_experimental_install.py`). Source lifecycle tests alone do not prove installed behavior.
- `nox -s package` calls archive validators `scripts/check_dist.py` and `scripts/check_navigation_dist.py`; it does not call `scripts/check_experimental_install.py` (`noxfile.py`).

**E2E Tests:**
- Browser drivers/owned fixture servers are separate from default pytest/Vitest execution: `tests/browser/experimental-navigation.cjs`, `tests/browser/workflow-validation.cjs`, `tests/browser/cancel-navigation.cjs`.
- Experimental runner supports `--case smoke|all`, starts/cleans its own fixture, and emits report/screenshots outside the checkout. All cases cover navigation/access, responsive/keyboard/disclosure behavior, Help instances and unsaved editor state, owner sections, Preview and heading scale (`tests/browser/experimental-navigation.cjs`).
- Heading evidence requires every Preview/Workflow/History × English/German × 1280/375 combination, one panel H1 and section H2, Preview page H3 headings, positive finite computed sizes satisfying panel > section > every page, and a matching screenshot per combination (`tests/browser/experimental-navigation.cjs`).
- Reports validate asset hashes against packaged JS/CSS, screenshot file hashes, source hashes and cleanup receipts. Source hashes cover tracked and nonignored untracked files within explicit app/example/runtime/driver roots; changed source invalidates reports (`tests/browser/experimental-navigation.cjs`).
- Negative tests reject missing/duplicate combinations, wrong locale/viewport/section, malformed heading counts/tags, missing Preview pages, equal/inverted/nonfinite/nonpositive sizes, unrelated/missing screenshots, altered assets/source and failed cleanup (`tests/browser/experimental-navigation.test.cjs`). Synthetic validator fixtures test rejection behavior; they are not browser acceptance evidence.

**CI and dependency floors:**
- CI uses Python 3.12/3.13/3.14/3.15 × Django 4.2/5.2/6.0; Django 4.2 skips Python 3.14/3.15 (`.github/workflows/tests.yml`, `noxfile.py`).
- Nox defines default crispy floor sessions on Python 3.12 with Django 4.2/6.0, pinning django-crispy-forms 2.0 and crispy-bootstrap5 2023.10. Tests CI explicitly selects tests/examples sessions and does not select floor sessions (`noxfile.py`, `.github/workflows/tests.yml`).
- `manage_report_floor` is manual/nondefault Python 3.12/Django 5.2/Pydantic 2.2.1, requiring a fresh `CV_MANAGE_SCHEMA_EXPORT_DIR`; do not call it automatic CI (`noxfile.py`).
- Lint CI checks Ruff and package archives; JS CI runs `npm test` (`.github/workflows/lint.yml`, `.github/workflows/js.yml`).

## Common Patterns

**Async Testing:**
Vitest uses awaited convergence rather than fixed sleeps (`tests/js/modal.test.js`):
```javascript
window.cv.cvModalOpen("/formsets/edit/", "");
await vi.waitFor(() => expect(adapter.show).toHaveBeenCalledTimes(1));
```
Python request tests are synchronous; use owned server/browser fixtures for browser async behavior (`tests/browser/experimental-navigation.cjs`).

**Error Testing:**
- Assert exception type/message and resulting database/session state: `tests/test1/test_robustness.py`, `tests/test1/test_transactions.py`.
- Assert status, redirect and omitted protected content for unauthorized/forged ancestor/Help requests (`examples/bootstrap5/navigation_demo/tests.py`).
- Fresh interpreters avoid persistent Django registry state hiding defects; require return code and success marker (`tests/test1/test_experimental_app.py`).
- Reject missing/contradictory receipts instead of trusting a top-level passed status (`tests/browser/experimental-navigation.test.cjs`).

---

*Testing analysis: 2026-12-01*
