---
last_mapped_commit: 03033f3a7d3164d1d09f435daa7310d324021b6a
last_mapped_at: 2026-12-03
---
# Testing Patterns

**Analysis Date:** 2026-12-03

## Test Framework

**Runner:**
- Python: pytest with pytest-django, pytest-xdist, pytest-cov, pytest-mock and pytest-random-order; declared without version pins in `pyproject.toml`.
- Core configuration: `pyproject.toml` enables strict markers; `tests/test1/conftest.py` configures Django directly in `pytest_configure()`.
- Example configuration: `examples/bootstrap5/pytest.ini` selects `project.settings`, adds `pythonpath = .`, enables strict markers, and collects `tests.py` alongside `test_*.py`/`*_test.py`.
- JavaScript: Vitest ^5.1.0 and jsdom ^31.0.0 in `package.json`; unit configuration is `vitest.config.js`, integration configuration is `vitest.integration.config.js`.
- Standalone browser validators use `node:test` and `node:assert/strict`; see `tests/browser/experimental-navigation.test.cjs`.

**Assertion Library:**
- Use plain `assert`, `pytest.raises` and Django fixture assertions in Python; see `tests/test1/test_crud.py`.
- Use Vitest `expect`/`vi` in `tests/js/experimental-navigation.test.js`.
- Parse rendered structure with lxml, as in `examples/bootstrap5/navigation_demo/tests.py`.

**Run Commands:**
```bash
pytest tests -n auto                          # Core suite from repository root
pytest tests -n 4                             # Bounded parallelism on shared machines
pytest tests/test1/test_crud.py -v             # Tiny focused selection
pytest tests -n auto --cov --cov-report=term-missing
pytest tests -n auto --cov --cov-report=html
nox -s "tests-3.12(django='5.2')"               # Installed package, recorder off and on
nox -s "examples-3.12(django='5.2')" -- -n 4    # Separate example Django project
nox -s "crispy_floor-3.12(django='4.2')"        # Declared crispy floors on oldest Django
nox -s "crispy_floor-3.12(django='6.0')"        # Declared crispy floors on newest Django
CV_MANAGE_SCHEMA_EXPORT_DIR=/tmp/fresh-exports nox -s manage_report_floor
python3 tests/check_manage_schema.py /tmp/fresh-exports # Independent jsonschema check
nox -s package                               # Wheel/sdist and both archive guards
task test                                    # nox, then remove .nox
npm test                                     # JavaScript unit suite
npm run test:watch                            # JavaScript watch mode
CV_FRAGMENT_PYTHON=/path/to/python npm run test:integration # Python-rendered HTML/JS integration
node --test tests/browser/experimental-navigation.test.cjs
node tests/browser/experimental-navigation.cjs --case smoke --output /tmp/cv-navigation-smoke.json
node tests/browser/experimental-navigation.cjs --case styles --output /tmp/cv-navigation/styles.json
node tests/browser/experimental-navigation.cjs --case all --output /tmp/cv-navigation/all.json
```
- Broad pytest runs should use `-n auto` or bounded `-n N`, per `CLAUDE.md`. Explain a concrete isolation/debugging reason for broad serial execution; tiny selections may avoid worker startup costs.
- Keep core and example runs in separate processes: `tests/test1/conftest.py` calls `settings.configure()`, while `examples/bootstrap5/pytest.ini` selects a project settings module.
- Example nox sessions invoke pytest without workers by default in `noxfile.py`; passing `-- -n 4` follows the broad local multicore preference.
- Deliberate checkout-source runs can use `PYTHONPATH=src` at the root or `PYTHONPATH=../../src` inside `examples/bootstrap5/`; core distribution sessions explicitly clear this override in `noxfile.py`.
- `tests/js-integration/python.js` requires an explicit usable `CV_FRAGMENT_PYTHON`; select an interpreter with the project's Django test dependencies. Missing/unusable selections fail rather than silently selecting another runtime.
- Create the schema-export directory fresh before invoking `manage_report_floor`; `noxfile.py` requires `CV_MANAGE_SCHEMA_EXPORT_DIR`. Run `tests/check_manage_schema.py` separately with an interpreter that already provides jsonschema; it checks real command exports against both runtime and published schemas without Django or Pydantic.
- Example export-consumer tests require Node to resolve jsdom. Install dependencies through the existing `package.json` workflow, or set `NODE_PATH` to an already installed dependency directory when borrowing dependencies across worktrees; see `.github/workflows/tests.yml` and `examples/bootstrap5/navigation_demo/tests.py`.

## Test File Organization

**Location:**
- Library behavior tests live separately from production code in `tests/test1/`; Django test apps are `tests/test1/app/` and `tests/test1/od_app/`.
- Runnable example behavior lives beside each demo app, such as `examples/bootstrap5/navigation_demo/tests.py`.
- Package JavaScript tests live in `tests/js/`, cross-language tests in `tests/js-integration/`, and browser runners/evidence validators in `tests/browser/`.

**Naming:**
- Core: `tests/test1/test_<feature>.py`, functions `test_<expected_behavior>`.
- JavaScript: `tests/js/<feature>.test.js`; browser validators: `tests/browser/<feature>.test.cjs`.

**Structure:**
```text
tests/
  conftest.py                 # Optional access-recorder scope for every test
  lib/helper/user.py          # ViewSet model-permission assignment
  test1/
    conftest.py               # Django setup, users, clients, state isolation
    app/                      # Models, URLs, views, forms and resources
    od/                       # Object-detail tests and templates
    od_app/                   # Object-detail model app
    golden/                   # Rendered HTML expectations
    test_*.py
  js/helpers/                 # Static script loader and jsdom setup
  js-integration/             # Python HTML plus shipped JavaScript
  browser/                    # Browser automation and evidence validators
examples/bootstrap5/
  pytest.ini                 # Separate Django project configuration
  project/                   # Demo-wide tests and runtime configuration
  navigation_demo/tests.py   # Real nested navigation request flows
```

## Test Structure

**Suite Organization:**
```python
# Pattern from tests/test1/test_crud.py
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
- Compose actor, ViewSet and model fixtures; `tests/test1/conftest.py` returns logged-in clients using `force_login`.
- Use `django_db` or `db`; declare database aliases explicitly for multi-database work, as in `tests/test1/test_experimental_navigation_costs.py`.
- Parametrize dimensions such as modal/readonly rather than duplicate tests; see `examples/bootstrap5/navigation_demo/tests.py`.
- Assert GET/POST responses and database effects together for mutations; see `tests/test1/test_crud.py`.
- Restore registries/settings via monkeypatch, yield fixtures or try/finally; see `tests/test1/test_experimental_navigation_registry.py`.
- Core setup includes two in-memory SQLite aliases, all six distribution apps, strict mode, guardian auth, crispy and tables2; see `tests/test1/conftest.py`.

## Mocking

**Framework:** pytest `monkeypatch`, `unittest.mock.Mock`, pytest-mock dependency and Vitest `vi`; see `pyproject.toml` and `tests/js/experimental-navigation.test.js`.

**Patterns:**
```python
# Pattern from tests/test1/test_experimental_navigation_registry.py
@pytest.fixture
def registry(monkeypatch):
    from crud_views_experimental.navigation import _integration

    monkeypatch.setattr(_integration, "_REGISTRY", {})
    with override_settings(CRUD_VIEWS_NAVS={}):
        yield
```
- Spy with `Mock(wraps=...)` when the real access checker must execute; see `tests/test1/test_experimental_navigation_access.py`.
- Use failing mocks to prove unused features do no work; `tests/test1/test_experimental_navigation_preservation.py` forbids resolver, renderer, collector and provider execution.
- Use `override_settings` for invocation-time settings; patch directly where setting-change signals cause unwanted state changes, as documented by `pipeline_setting` in `tests/test1/conftest.py`.
- Browser validator unit tests build synthetic evidence and mutate individual fields, recursively remove observed leaves, and require rejection of missing or contradictory data in `tests/browser/experimental-navigation.test.cjs`. Keep synthetic validator fixtures distinct from actual browser acceptance reports.

**What to Mock:**
- Explicit boundaries and failure modes: runtime adapters, named registries and forbidden work; see `tests/js/experimental-navigation.test.js`.
- Browser location through the test-window proxy in `tests/js/helpers/load.js`, since jsdom location is unforgeable.

**What NOT to Mock:**
- Preserve real destination access checks and requests when proving permissions; see `examples/bootstrap5/navigation_demo/tests.py`.
- Load shipped JavaScript using `loadScript` from `tests/js/helpers/load.js`; do not recreate product behavior in fixtures.
- Measure actual SQL for query budgets; `tests/test1/test_experimental_navigation_costs.py` executes real SELECT statements on default/shard connections.

## Fixtures and Factories

**Test Data:**
```python
# Pattern from tests/test1/conftest.py
@pytest.fixture
def book_hitchhiker(publisher_penguin):
    from tests.test1.app.models import Book

    return Book.objects.create(title="The Hitchhiker's Guide to the Galaxy", publisher=publisher_penguin)
```
- Use explicit model fixtures rather than an external factory library; core models include UUID Author, integer Publisher, nested Book, polymorphic Vehicle and workflow Campaign in `tests/test1/app/models.py`.
- Model permission fixtures call `user_viewset_permission` from `tests/lib/helper/user.py`; nested Book actors receive required ancestor permissions separately in `tests/test1/conftest.py`.
- Isolate global theme defaults, warning sets, assets and data prefixes through `tests/test1/conftest.py`.

**Location:**
- Shared fixtures: `tests/test1/conftest.py`; feature-local helpers live in their test modules.
- HTML fixtures: `tests/test1/golden/`; fixed UUIDs and raw source slices keep button goldens stable in `tests/test1/test_form_buttons_golden.py`. Do not normalize the byte-preservation contract or add automatic fixture rewriting.
- JS fixture DOM is constructed locally and cleared per test in `tests/js/experimental-navigation.test.js`; `tests/js/helpers/setup.js` resets navigation stubs and installs jQuery globals.

## Coverage

**Requirements:**
- `pyproject.toml` enforces 88% aggregate Python coverage, lists all six packages as sources, shows missing lines and skips empty files.
- Coverage paths map nox site-packages onto `src/` and use relative paths in `pyproject.toml`.
- `noxfile.py` writes one `coverage-py<python>-dj<django>.xml` per core matrix session; the recorder-enabled repeat disables coverage.
- `.github/workflows/tests.yml` uploads reports to Codecov. No JS coverage threshold is configured in `vitest.config.js` or `vitest.integration.config.js`.

**View Coverage:**
```bash
pytest tests -n auto --cov --cov-report=term-missing
pytest tests -n auto --cov --cov-report=html
```

## Test Types

**Unit Tests:**
- Pure declaration, identity, registry, check and serialization coverage: `tests/test1/test_experimental_navigation*.py`.
- DOM behavior and adapter contracts: `tests/js/experimental-navigation.test.js` and neighboring unit modules.
- Documentation/public-surface checks coexist with runtime tests: `tests/test1/test_public_api_surface.py`, `tests/test1/test_experimental_navigation_docs.py`.
- `tests/test1/test_experimental_navigation_inventory.py` compares bounded AST/filesystem discovery with explicit rows in `docs/development/stability.md`, mutates copied sources to prove unclassified additions fail, and verifies that the package session invokes both archive guards. Keep this experiment-specific boundary finite.

**Integration Tests:**
- Real Django requests cover core CRUD and all five extension apps under `tests/test1/` and `examples/bootstrap5/`.
- Navigation requests in `examples/bootstrap5/navigation_demo/tests.py` cover nested ownership, root access gates, real destination checks, Help full-page/modal requests, native Cancel links, readonly behavior, flat comparison routes and same-owner isolation.
- Navigation export tests prove reuse of a resolved result, passive hostile strings, HTML/data agreement and a jsdom consumer against actual rendered pages in `examples/bootstrap5/navigation_demo/tests.py`.
- `tests/test1/test_experimental_navigation_preservation.py` compares full response bytes and SQL on stable pages with unused experimental names; CSRF randomness and permission caches are controlled.
- Query budgets use `CaptureQueriesContext` and `django_assert_num_queries`; cold/warm permission-cache conditions are explicit in `tests/test1/test_experimental_navigation_access.py` and example navigation tests.
- `tests/js-integration/formset.test.js` and `tests/js-integration/js-config.test.js` use the separate `vitest.integration.config.js`; default `npm test` excludes them.
- `tests/js-integration/formset.test.js` evaluates the shipped formset JavaScript against real Django-rendered pages/fragments, serializes actual DOM FormData, and posts it before test routes/database teardown. Preserve this cross-language boundary instead of copying expected server HTML into fixtures.

**E2E Tests:**
- `tests/browser/experimental-navigation.cjs` runs standalone Playwright automation with `smoke`, `styles` and `all` selections, owned server/database cleanup, screenshots, runtime/source/asset hashes and real-browser assertions.
- Runtime overrides include `CV_NAVIGATION_PYTHON`, `CV_NAVIGATION_PLAYWRIGHT`, `CV_NAVIGATION_CHROMIUM` and `CV_NAVIGATION_ASSETS_DIR`; inspect requirements in `tests/browser/experimental-navigation.cjs` before running.
- Configure these runtime overrides for the Node validator suite too when its missing-assets probe cannot use a local default interpreter. `tests/browser/experimental-navigation.test.cjs` starts runner subprocesses to test runtime and asset failures.
- `styles` requires exactly `styles-stock` and `styles-theme`; `all` also requires both cases, while `smoke` retains its own bounded selection. See `requiredCases` in `tests/browser/experimental-navigation.cjs`.
- Both style selections share strict acceptance for computed typography, padding, minimums, actual target geometry, grid alignment, nested indentation and wrapping at 1280px/320px. The isolated fixture loads Bootstrap, then ordinary theme classes, then stock CSS; it does not depend on demo styles. See `tests/browser/templates/experimental_navigation/styles.html` and `validateStyleFacts` in `tests/browser/experimental-navigation.cjs`.
- Use actual Tab focus and native Space/Enter actions to prove visible focus, expanded/visible state changes and zero disclosure requests; these are required observations in `tests/browser/experimental-navigation.cjs`, alongside source hashes, served CSS/JavaScript hashes and measured duration.
- Retain captures under `screenshots/{selection}/{case}.png` relative to the report directory. The capture helper in `tests/browser/experimental-navigation.cjs` separates focused/full receipts so later runs of another selection cannot replace their screenshot bytes. Validate co-located reports against their own capture hashes.
- `tests/browser/experimental-navigation.test.cjs` validates evidence rejection, missing runtime/assets and process cleanup; validator success alone does not establish a passing browser run.
- Full navigation acceptance in `tests/browser/experimental-navigation.cjs` also checks entry and empty-entry flows, current-section menus, owner sections, bilingual heading scales, passive preview data, repeated Help instances, draft preservation, and readonly owner navigation. The validator requires actual structured observations and rejects missing nested facts; generic passing witnesses cannot satisfy these cases.
- Exact style expectations describe the source-hashed Bootstrap fixture and selected Chromium runtime in `tests/browser/experimental-navigation.cjs`; they do not establish a cross-browser or supported-version matrix result. Current retained execution receipts are indexed in `.planning/phases/06.59-resolve-all-sonarqube-findings-before-phase-07-426/06.59-VERIFICATION.md`.
- `.github/workflows/js.yml` runs `npm test`; browser evidence and JS integration checks are separate from that workflow.

## Common Patterns

**Async Testing:**
```javascript
// Pattern from tests/js/experimental-navigation.test.js
it("initializes root and current path synchronously without adapter calls", async () => {
    await loadScript("tree", "experimental_navigation");
    expect(control(tree, "root").hidden).toBe(false);
    expect(toggle).not.toHaveBeenCalled();
});
```
- Restore mocks, stubbed globals and `window.cv` in afterEach, as in `tests/js/experimental-navigation.test.js`.
- Python navigation-diagnostics coverage is synchronous; async/thread attribution is explicitly unsupported in `src/crud_views_experimental/navigation/_diagnostics.py`.

**Error Testing:**
```python
# Pattern from tests/test1/test_experimental_navigation_registry.py
with pytest.raises(ImproperlyConfigured, match="already registered"):
    api.register_navigation("registry-test", second)
```
- Assert permission denial at the real destination as well as link omission; see `examples/bootstrap5/navigation_demo/tests.py`.
- Use caplog for count-only diagnostics and assert no SQL/parameter leakage in `tests/test1/test_experimental_navigation_costs.py`.

**CI and dependency floors:**
- `.github/workflows/tests.yml` runs Python 3.12/3.13/3.14/3.15 against Django 4.2/5.2/6.0 via nox; `noxfile.py` skips Django 4.2 on Python 3.14/3.15.
- Core sessions verify site-packages import origin, clear PYTHONPATH, then run all core tests with access recording off and on; the autouse recorder scope is `tests/conftest.py`.
- Example sessions install optional/example dependencies and change to `examples/bootstrap5/`; `.github/workflows/tests.yml` installs Node dependencies because example tests invoke jsdom.
- `noxfile.py` defines crispy minimum-version feature sessions on Django 4.2/6.0 and a non-default manual `manage_report_floor` session for Pydantic 2.2.1, requiring a fresh schema export directory.
- Crispy floor sessions pin django-crispy-forms 2.0 and crispy-bootstrap5 2023.10 in the same resolver transaction, assert resolved versions, and AST-audit `format_html` calls. `noxfile.py` deselects only the template-pack wrapper golden whose whitespace differs at the floor; leaf controls retain byte-exact assertions.
- `.github/workflows/lint.yml` runs lint/format and `nox -s package`; distribution validation uses `scripts/check_dist.py` and `scripts/check_navigation_dist.py`.
- `.github/workflows/tests.yml` has four Python jobs, each invoking its Django sessions and separate examples; `.github/workflows/js.yml` runs the unit suite, while browser, HTTP integration and independent schema verification remain separate checks. Workflow configuration is not evidence that a specific remote run passed.
- Treat receipt totals as observations tied to source and environment, never as expected collection counts. `.planning/phases/06.59-resolve-all-sonarqube-findings-before-phase-07-426/06.59-VERIFICATION.md` records 20 core recorder modes / 424,776 passes, 10 example environments / 8,790 passes, crispy-floor runs of 5,111 each, 493 Pydantic-floor passes, 50 schema verdicts, 584 JS tests, 3 HTTP integration tests, 9 validator tests, and 33 browser cases / 53 screenshots. These retained receipts do not substitute for running the appropriate checks after a source change.
- Prefer tests proving external behavior and query boundaries while preserving developer ownership of complexity, as required by `CLAUDE.md`.

---

*Testing analysis: 2026-12-03*
