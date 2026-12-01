---
last_mapped_commit: 8dfba08128014a8a22dd371c4682e612c79c54b9
last_mapped_at: 2026-12-01
---
# Testing Patterns

**Analysis Date:** 2026-12-01

## Test Framework

**Runner:**
- Python: pytest, pytest-django, pytest-xdist, pytest-cov, pytest-mock, pytest-random-order; test extra versions are unpinned (`pyproject.toml`).
- Config: `pyproject.toml` enables `--strict-markers`; `tests/test1/conftest.py` configures Django programmatically.
- JS: Vitest `^5.1.0`, jsdom `^31.0.0`, jQuery `~3.7.1`; Node requirement `>=20` (`package.json`).
- JS unit config: `vitest.config.js`; Python-rendered integration config: `vitest.integration.config.js`.
- Browser-runner contract tests use Node's `node:test` (`tests/browser/experimental-navigation.test.cjs`).

**Assertion Library:**
- Python plain `assert`, `pytest.raises`, pytest-django query assertions, and lxml selectors (`tests/test1/test_crud.py`, `tests/test1/test_experimental_navigation_docs.py`).
- Vitest `expect`/`vi` for DOM tests; `node:assert/strict` for browser runners (`tests/js/experimental-navigation.test.js`, `tests/browser/experimental-navigation.cjs`).

**Run Commands:**
```bash
pytest tests -n auto                             # Broad Python suite
pytest tests -n 4                                # Bounded parallel run
pytest tests/test1/test_crud.py                   # Small focused selection
pytest tests/test1/test_crud.py::test_create_author -v
pytest tests -n auto --cov --cov-report=term-missing
nox -s "tests-3.12(django='5.2')"                 # Installed package; recorder off/on
npm test                                        # Vitest unit tests
npm run test:watch                              # Watch mode
npm run test:integration                        # Python/DOM integration
node --test tests/browser/experimental-navigation.test.cjs
node tests/browser/experimental-navigation.cjs --case all --output /tmp/cv-navigation/report.json
```
- Definitions: `noxfile.py`, `package.json`, `taskfile.yaml`. Prefer multicore pytest for broad runs; serial execution suits tiny selections or concrete debugging constraints (`CLAUDE.md`).
- Browser runners require Python/browser runtime and audited asset prerequisites; they preflight rather than install them (`tests/browser/experimental-navigation.cjs`).
- This mapping refresh inspects code/configuration only; it does not run tests or claim fresh passing verification.

## Test File Organization

**Location:**
- Python feature tests live separately from `src/`, under `tests/test1/`; shared helpers under `tests/lib/helper/`.
- Object-detail tests/fixtures live in `tests/test1/od/`; example application tests live under `examples/bootstrap5/`.
- JS unit tests: `tests/js/`; Python/DOM integration tests: `tests/js-integration/`; HTTP/browser runners and servers: `tests/browser/`.

**Naming:**
- Use `test_<feature>.py`, `test_<behavior>()`, `*.test.js`, and `*.test.cjs` (`tests/test1/test_experimental_navigation_preservation.py`, `tests/js/experimental-navigation.test.js`).

**Structure:**
```text
tests/
  conftest.py                         # Optional cross-subtree access recorder
  lib/helper/                         # Permission and normalized-golden helpers
  test1/
    conftest.py                       # Django settings/shared fixtures
    app/                              # Models, views, templates, migrations
    project/                          # Test URL configuration
    test_experimental_navigation*.py  # Feature contract slices
    golden/                           # Committed rendered HTML references
    od/                               # Object-detail tests
    od_app/                           # Object-detail Django models
  js/helpers/                         # Actual static-script loader/setup
  js-integration/                     # Python-rendered DOM tests
  browser/                            # HTTP/browser and runner contracts
```

## Test Structure

**Suite Organization:**
```python
# tests/test1/test_crud.py
@pytest.mark.django_db
def test_create_author(client_user_author_add: Client, cv_author):
    response = client_user_author_add.get("/author/create/")
    assert response.status_code == 200
    response = client_user_author_add.post(
        "/author/create/", {"first_name": "Isaac", "last_name": "Asimov", "pseudonym": ""}
    )
    assert response.status_code == 302
    assert response.url == "/author/"
    assert Author.objects.filter(first_name="Isaac", last_name="Asimov").exists()
```

**Patterns:**
- Exercise GET, POST, redirect, and persistent model state with real Django clients (`tests/test1/test_crud.py`).
- Mark database access explicitly; use `databases=["default", "shard"]` for multi-database contracts (`tests/test1/test_experimental_navigation_costs.py`).
- Parameterize configuration/permission/renderer alternatives (`tests/test1/test_experimental_navigation_docs.py`, `tests/test1/test_experimental_navigation_checks.py`).
- Test settings include in-memory default/shard SQLite databases, real auth backends, middleware, templates, and integration apps (`tests/test1/conftest.py`).
- Restore registries, settings, URL routing, warning sets, and themes with yield fixtures/context managers/monkeypatch (`tests/test1/conftest.py`, `tests/test1/test_experimental_navigation_checks.py`).
- Root fixture `record_access_requests` wraps every test only when `CV_ACCESS_RECORD_REQUESTS=1`, clearing the recorder on exit (`tests/conftest.py`).

## Mocking

**Framework:** pytest `monkeypatch`, `unittest.mock.Mock`, pytest-mock dependency, and Vitest `vi` (`pyproject.toml`, `tests/test1/test_experimental_navigation_preservation.py`, `tests/js/experimental-navigation.test.js`).

**Patterns:**
```python
# tests/test1/test_experimental_navigation_checks.py
@pytest.fixture(autouse=True)
def isolated_registry(monkeypatch):
    monkeypatch.setattr(_integration, "_REGISTRY", {})
    with override_settings(CRUD_VIEWS_NAVS={}):
        yield
```
```javascript
// tests/js/experimental-navigation.test.js
afterEach(() => {
    vi.restoreAllMocks();
    vi.unstubAllGlobals();
    delete window.cv;
});
```

**What to Mock:**
- Mock browser adapters/globals, provider spies, and forbidden work to prove inert paths (`tests/js/experimental-navigation.test.js`, `tests/test1/test_experimental_navigation_preservation.py`).
- Patch registries/settings locally; do not leak dynamically registered entries across tests (`tests/test1/test_experimental_navigation_checks.py`).

**What NOT to Mock:**
- Keep real database state, routes, Django/Guardian access decisions, templates, and distribution imports when those are the contract (`tests/test1/test_experimental_navigation_access.py`, `tests/test1/test_experimental_navigation_docs.py`, `noxfile.py`).
- JS tests load shipped static files through `tests/js/helpers/load.js`; do not test a reimplementation.

## Fixtures and Factories

**Test Data:**
```python
# tests/test1/conftest.py
@pytest.fixture
def cv_author():
    from tests.test1.app.views import cv_author as ret
    return ret
```
- Reuse named ViewSet, model, permission-specific user, and logged-in client fixtures (`tests/test1/conftest.py`).
- Models include UUID authors, integer publishers, nested books, polymorphic vehicles, and workflow campaigns (`tests/test1/app/models.py`).
- Specialized tests build temporary route modules/ViewSets and clean up afterward; navigation recipes reuse `isolated_routes` from `tests/test1/test_ancestor_authorization.py`.

**Location:**
- Shared fixtures: `tests/test1/conftest.py`, `tests/test1/od/conftest.py`; helpers: `tests/lib/helper/`.
- HTML goldens: `tests/test1/golden/`; `tests/lib/helper/golden.py` normalizes whitespace and compares references. `CV_UPDATE_GOLDEN` intentionally rewrites files; review the resulting diffs.
- JS fixtures are inline DOM builders (`tests/js/experimental-navigation.test.js`). Shared setup stubs jQuery/navigation globals; the loader proxies location and evaluates actual static scripts (`tests/js/helpers/setup.js`, `tests/js/helpers/load.js`).

## Coverage

**Requirements:** Python coverage has `fail_under = 88`, reports missing lines, and measures all five packages (`pyproject.toml`). No JS threshold is configured in `vitest.config.js`.

**View Coverage:**
```bash
pytest tests -n auto --cov --cov-report=term-missing
```
- Nox writes per-Python/Django XML filenames; installed `site-packages` coverage maps back to `src/` (`noxfile.py`, `pyproject.toml`).
- Codecov waits for four matrix uploads; project status is configured informational and migrations are ignored (`codecov.yml`, `.github/workflows/tests.yml`).

## Test Types

**Unit Tests:**
- Declaration validation, detached exports, registry behavior, identity, configuration checks, and diagnostics have separate slices in `tests/test1/test_experimental_navigation*.py`.
- JS DOM tests cover disclosure state, refused transitions, repeated initialization, namespaces, and readable fallback without dependencies (`tests/js/experimental-navigation.test.js`).

**Integration Tests:**
- Django client tests cover permissions, nested ownership, form transactions, workflow, Guardian, polymorphic resources, and rendered semantics (`tests/test1/test_crud.py`, `tests/test1/test_transactions.py`, `tests/test1/test_experimental_navigation_access.py`).
- Preservation tests compare complete response bytes and SQL with unused attachments/settings while forbidding resolver/renderer/collector execution (`tests/test1/test_experimental_navigation_preservation.py`).
- Query-budget tests use `django_assert_num_queries`, `CaptureQueriesContext`, and both database aliases; disabled diagnostics must never install collectors (`tests/test1/test_experimental_navigation_costs.py`).
- Published recipes are extracted from marked fences, compiled/executed, rendered, and tested in cold-start subprocesses (`tests/test1/test_experimental_navigation_docs.py`, `docs/reference/experimental_navigation.md`). Parameterization defines 14 executable documentation cases; this mapping does not run them.
- JS integration tests render Python fixtures before asserting DOM behavior (`tests/js-integration/python.js`, `vitest.integration.config.js`).

**E2E Tests:**
- Standalone browser scripts use real HTTP and owned temporary servers. Navigation cases include keyboard access, responsive layout, missing/failed adapters, no JS, permissions, and reduced motion (`tests/browser/experimental-navigation.cjs`, `tests/browser/experimental_navigation_server.py`).
- Reports validate screenshots, source hashes, runtime provenance, asset receipts, required cases, and owned-process/database cleanup (`tests/browser/experimental-navigation.cjs`).
- Node contract tests exercise startup failures and invalid evidence; synthetic records validate the runner, not browser behavior (`tests/browser/experimental-navigation.test.cjs`).
- Standard JS CI runs `npm test` only; standalone browser suites are separate (`.github/workflows/js.yml`).

## Common Patterns

**Async Testing:**
```javascript
// tests/js/experimental-navigation.test.js
it("accepts open and close and preserves state during a refused transition", async () => {
    await loadScript("tree", "experimental_navigation");
    const button = control(tree, "other"), target = panel(tree, "other");
    button.click();
    expect(toggle).toHaveBeenLastCalledWith(target);
    expect(button.getAttribute("aria-expanded")).toBe("true");
    // The full test also checks refused transitions and closing.
});
```

**Error Testing:**
- Use `pytest.raises` for invalid declarations and `run_checks(tags=["experimental_navigation"])` for stable check identifiers (`tests/test1/test_experimental_navigation.py`, `tests/test1/test_experimental_navigation_checks.py`).
- Assert forbidden providers/hooks/imports/collectors never run (`tests/test1/test_experimental_navigation_preservation.py`, `tests/test1/test_experimental_navigation_costs.py`).
- Capture structured diagnostics with `caplog`, checking SQL/parameter text is absent (`tests/test1/test_experimental_navigation_costs.py`).

## CI and Compatibility Gates

- Tests CI runs Python 3.12/3.13/3.14/3.15 against Django 4.2/5.2/6.0; Django 4.2 with Python 3.14/3.15 is explicitly skipped (`.github/workflows/tests.yml`, `noxfile.py`).
- Full nox sessions verify installed distribution origins and run all tests twice, recorder off/on; the second run disables coverage (`noxfile.py`).
- Crispy floor sessions pin django-crispy-forms 2.0/crispy-bootstrap5 2023.10 on Python 3.12 with Django 4.2/6.0. Tests CI explicitly selects tests/examples sessions and does not invoke those floors (`noxfile.py`, `.github/workflows/tests.yml`).
- The Pydantic 2.2.1 manage-report floor is manual (`default=False`), requires `CV_MANAGE_SCHEMA_EXPORT_DIR`, and uses four workers (`noxfile.py`).
- Lint CI checks formatting/lint and runs package builds plus general/navigation-specific distribution audits (`.github/workflows/lint.yml`, `scripts/check_dist.py`, `scripts/check_navigation_dist.py`, `noxfile.py`).
- JS CI uses Node 22, `npm ci --ignore-scripts`, and unit tests (`.github/workflows/js.yml`).
- README smoke CI exercises example setup on Linux/macOS/Windows (`.github/workflows/readme-examples.yml`).
- Keep local targeted checks distinct from installed-package matrix and browser evidence; each verifies a different boundary (`noxfile.py`, `tests/browser/experimental-navigation.cjs`).

---

*Testing analysis: 2026-12-01*
