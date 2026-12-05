---
last_mapped_commit: 2f390b547a4b96f95518d50d3b2c92e1a117ee29
last_mapped_at: 2026-12-05
---
# Testing Patterns

**Analysis Date:** 2026-12-05

## Test Framework

**Runner:**
- Python: pytest, pytest-django, pytest-xdist, pytest-cov, pytest-mock, and pytest-random-order are declared without fixed versions in `pyproject.toml`. Nox sessions use the uv backend (`noxfile.py`).
- Root config enables `--strict-markers`; `tests/test1/conftest.py` configures Django programmatically. Examples have separate settings/discovery in `examples/bootstrap5/pytest.ini`.
- JavaScript: Vitest `^5.1.0`, jsdom `^31.0.0`, and Node >=20 (`package.json`); CI selects Node 22 (`.github/workflows/js.yml`).
- Browser-harness contracts use builtin `node:test` (`tests/browser/action-tooltips.test.cjs`).

**Assertion Library:**
- Use native assertions, `pytest.raises`, Django response/context inspection, and lxml/cssselect (`tests/test1/test_crud.py`, `tests/test1/test_form_buttons_golden.py`).
- Use Vitest `expect`/`vi` for frontend behavior and Node `assert/strict` for harness contracts (`tests/js/toggle.test.js`, `tests/browser/action-tooltips.test.cjs`).

**Run Commands:**
```bash
task dev                                      # Environment and test dependencies
pytest tests -n auto                           # Broad checkout selection
pytest tests -n 4                              # Bounded parallel run
pytest tests/test1/test_crud.py                  # Small focused selection
pytest tests/test1/test_crud.py::test_create_author -v
pytest tests/test1/test_stability_doc.py tests/test1/test_public_api_surface.py -n 4
pytest tests/test1/test_base_template_docs.py tests/test1/test_settings_checks.py -n 4
nox -s "tests-3.13(django='5.2')"               # Installed core, recorder off and on
nox -s "examples-3.13(django='5.2')"            # Separate example suite
pytest tests -n auto --cov --cov-report=term-missing --cov-report=html
coverage report
npm ci --ignore-scripts
npm test                                      # Vitest units
npm run test:watch                             # JS watch mode
CV_FRAGMENT_PYTHON="$PWD/.venv/bin/python" npm run test:integration
node --test tests/browser/*.test.cjs           # Harness/configuration contracts
python -m unittest tests.docs_navigation
mkdocs build --strict
nox -s package
nox -s i18n                                   # Requires GNU gettext
```
- `task test` is defined as `uv run nox -p`, then deletion of `.nox`; inspect its wrapper semantics before relying on it. Explicit `nox -s ...` selects concrete sessions (`taskfile.yaml`).
- Prefer multicore pytest for broad runs; use serial execution only for tiny selections or concrete debugging/isolation needs (`CLAUDE.md`). No Python watch command is configured in `taskfile.yaml`.
- Direct commands require installed package/dependencies. Nox installs fresh distributions and clears `PYTHONPATH`; checkout testing does not replace installed-package evidence (`noxfile.py`).
- These commands/patterns are inspected configuration. This mapping refresh does not execute suites or establish a passing baseline (`noxfile.py`, `.github/workflows/tests.yml`).

## Test File Organization

**Location:**
- Main regressions live separately in `tests/test1/`; object-detail tests have nested fixtures in `tests/test1/od/`.
- Shared helpers live in `tests/lib/helper/`; real fixture apps live in `tests/test1/app/` and `tests/test1/od_app/`.
- Example tests live beside apps in `examples/bootstrap5/` and use their separate pytest root (`examples/bootstrap5/pytest.ini`).
- Frontend units, fragment integration, and browser tooling are separate in `tests/js/`, `tests/js-integration/`, and `tests/browser/`.

**Naming:**
- Python `test_<behavior>.py` and `test_<behavior>()`; example discovery also accepts `*_test.py` and `tests.py` (`examples/bootstrap5/pytest.ini`).
- JavaScript `*.test.js`; harness contracts `*.test.cjs` (`vitest.config.js`, `tests/browser/action-tooltips.test.cjs`).

**Structure:**
```text
tests/
  conftest.py             # Optional access recorder
  lib/helper/             # Permission, form, DOM, golden, i18n helpers
  test1/
    conftest.py           # Django configuration and fixtures
    app/                 # Models, views, routes, forms and templates
    od/                  # Object-detail tests
    od_app/              # Object-detail fixture app
    golden/              # Committed rendering expectations
    test_*.py
  js/helpers/            # jsdom globals and shipped-script loader
  js-integration/        # Python-rendered HTML exercised in jsdom
  browser/               # Harnesses, Node contracts, owned Django servers
  docs_navigation.py     # Explicit unittest entry point
```

## Test Structure

**Suite Organization:**
Request/DB pattern from `tests/test1/test_crud.py`:
```python
@pytest.mark.django_db
def test_create_author(client_user_author_add: Client, cv_author):
    response = client_user_author_add.get("/author/create/")
    assert response.status_code == 200
    response = client_user_author_add.post(
        "/author/create/",
        {"first_name": "Isaac", "last_name": "Asimov", "pseudonym": ""},
    )
    assert response.status_code == 302
    assert response.url == "/author/"
    assert Author.objects.filter(first_name="Isaac", last_name="Asimov").exists()
```

**Patterns:**
- Use function tests with fixture injection and explicit parameter matrices, including malformed/hostile input (`tests/test1/test_manage_report.py`).
- `pytest_configure()` calls `settings.configure()` and `django.setup()`, enabling strict package mode, all six apps, Guardian, and SQLite in-memory `default`/`shard` databases (`tests/test1/conftest.py`).
- Autouse fixtures isolate theme registrations/warning registers; explicit fixtures restore asset registries with teardown (`tests/test1/conftest.py`).
- `tests/conftest.py` scopes `AccessRecorder` only when `CV_ACCESS_RECORD_REQUESTS=1` and clears retained data in `finally`.
- Assert database state as well as status codes; refresh updated objects and observe rejected submissions do not save (`tests/test1/test_crud.py`, `tests/test1/test_formsets_validation_gate.py`).
- Protect query budgets with `django_assert_num_queries` and `CaptureQueriesContext` (`tests/test1/test_manage.py`, `tests/test1/test_public_link_access.py`).
- For checker behavior, assert the diagnostic class, exact code, useful message/hint content, idempotence, and propagation through the registered system-check function (`tests/test1/test_settings_checks.py`).
- For public API tests, assert object identity between defining modules and canonical re-exports, `__all__` membership, and documented tier rather than only successful imports (`tests/test1/test_public_api_surface.py`).

## Mocking

**Framework:** pytest `monkeypatch`, pytest-mock dependency, and Vitest `vi` (`pyproject.toml`, `tests/js/helpers/setup.js`).

**Patterns:**
Call-counting wrapper from `tests/test1/test_icons_registry.py`:
```python
calls = []
real = icons_module.import_string

def counting(path):
    calls.append(path)
    return real(path)

monkeypatch.setattr(icons_module, "import_string", counting)
```
- Use `override_settings` for live Django settings; patch startup-captured state at its owner, following existing fixtures/settings tests (`tests/test1/conftest.py`, `tests/test1/test_icons_registry.py`).
- `tests/js/helpers/setup.js` installs jQuery globals, suppresses known console chatter, and resets navigation spies.
- `tests/js/helpers/load.js` loads actual shipped scripts against a proxied window with stubbed navigation, because jsdom's location cannot be replaced directly.

**What to Mock:**
- Patch narrow import/rendering boundaries, controlled failures, registry state, and save observers (`tests/test1/test_icons_registry.py`, `tests/test1/test_formsets_validation_gate.py`).
- Replace browser navigation/unsupported APIs in jsdom and restore spies/timers (`tests/js/helpers/load.js`, `tests/js/toggle.test.js`).
- For template-check matrices, override `TEMPLATES` with real locmem loaders and real compiled nodes; use fail-on-access filters or properties to prove diagnostics never evaluate application code (`tests/test1/test_settings_checks.py`).

**What NOT to Mock:**
- Preserve real ORM, permission, routing, template, and form behavior in request tests (`tests/test1/test_crud.py`, `tests/test1/test_guardian_composition.py`).
- Preserve real extraction/compilation in the dedicated gettext guard; pure catalogue fixtures are separate (`scripts/check_i18n.py`, `tests/test1/test_i18n_guard.py`).
- Use the publishing Markdown extensions and MkDocs configuration to derive migration heading IDs; handcrafted slug logic would miss duplicate-heading suffixes and fenced-heading behavior (`tests/docs_navigation.py`).

## Fixtures and Factories

**Test Data:**
Fixture pattern from `tests/test1/conftest.py`:
```python
@pytest.fixture
def cv_author():
    from tests.test1.app.views import cv_author as ret
    return ret

@pytest.fixture
def client_user_author_view(client, user_author_view) -> Client:
    client.force_login(user_author_view)
    return client
```
- Follow `cv_<model>`, `user_<model>_<permission>`, and `client_user_<model>_<permission>`; grant mapped permissions through `tests/lib/helper/user.py` (`CLAUDE.md`).
- Reuse UUID Author, integer Publisher, nested Book, polymorphic Vehicle, and workflow Campaign in `tests/test1/app/models.py`.
- Extract real rendered POST payloads with `tests/lib/helper/forms.py` and `examples/bootstrap5/project/testing.py`.

**Location:**
- Shared fixtures: `tests/test1/conftest.py`; local fixtures stay beside focused cases, such as `tests/test1/test_manage_report.py`.
- Goldens: `tests/test1/golden/`. `tests/lib/helper/golden.py` normalizes whitespace and permits explicit `CV_UPDATE_GOLDEN` regeneration.
- Form-button goldens instead compare raw UTF-8 response substrings with fixed UUIDs and no update-on-test mode; do not route them through the generic normalizer (`tests/test1/test_form_buttons_golden.py`).
- Source-discovery guard fixtures create temporary Git repositories and explicitly track fixture files with `git add`; this exercises the actual `git ls-files` discovery boundary and excludes untracked material (`tests/test1/test_stability_doc.py`).
- Base-template recipe tests extract exactly one nonempty Django fence under each named reference heading, preserve its whitespace, install both recipes in a locmem loader, and render a real authenticated Author list (`tests/test1/test_base_template_docs.py`).

## Coverage

**Requirements:** `pyproject.toml` sets `fail_under = 88`, `show_missing = true`, `skip_empty = true`, measuring all six distribution packages.

**View Coverage:**
```bash
pytest tests -n auto --cov --cov-report=term-missing --cov-report=html
coverage report
```
- Installed `site-packages` paths map back to `src/` for reports (`pyproject.toml`).
- Nox emits distinct `coverage-py<python>-dj<django>.xml` files; CI uploads each Python row's reports (`noxfile.py`, `.github/workflows/tests.yml`).
- `codecov.yml` waits for four uploads and excludes migrations. Its configured statuses do not prove branch protection or current external-service behavior.
- Coverage is collected with recording off; the recording-on pass uses `--no-cov` (`noxfile.py`).

## Test Types

**Unit Tests:**
- Pure configuration, normalization, check, and helper tests live in focused modules such as `tests/test1/test_manage_report.py` and `tests/test1/test_resource.py`.
- Vitest exercises shipped runtime scripts and DOM lifecycle contracts; unit/integration include globs are separate (`vitest.config.js`, `vitest.integration.config.js`).
- Static API guards compare literal top-level `__all__` exports across the five nonexperimental packages against import declarations in `docs/development/stability.md`, then import every declared name. They reject undeclared exports, nonexistent names, duplicates, malformed declaration blocks, and misplaced package declarations (`tests/test1/test_stability_doc.py`).
- The consumer guard scans tracked README/docs fences and non-test example Python sources. It parses imports with AST without executing snippets; bounded extraction handles incomplete fences while retaining source locations. Wildcards and malformed imports fail, and plain imports validate module paths without following later attribute access (`tests/test1/test_stability_doc.py`).
- Preserve exact guard exclusions: historical `CHANGELOG.md`/`docs/migrating-1.0.md`, test sources, the experimental package boundary, exact pending theme API pairs, the single file/module/name exception for `examples/bootstrap5/library/views.py`, and the marked object-detail settings-fixture region. Exceptions must not expand to arbitrary modules or symbols (`tests/test1/test_stability_doc.py`).
- W111 tests cover direct, nested and inherited blocks; plain/empty layouts; include-only and commented blocks; dynamic/filtered/non-string parents; missing/invalid ancestors; cycles; relative inheritance; same-name loader overrides; and multiple template engines. These cases prove the warning stays conservative and preserves initial E100/syntax-error behavior (`tests/test1/test_settings_checks.py`).

**Integration Tests:**
- Core matrix: Python 3.12/3.13/3.14/3.15 × Django 4.2/5.2/6.0/6.1, skipping Django 4.2 on Python 3.14/3.15. Active sessions run all `tests` with `-n auto`, first recorder off with coverage, then recorder on (`noxfile.py`, `.github/workflows/tests.yml`).
- Core sessions verify `crud_views` resolves inside the session's site-packages and outside checkout `src/`; both passes clear `PYTHONPATH` (`noxfile.py`).
- Examples use the same matrix/skips, install `.[all,test,examples]` plus `requirements/demo.txt`, verify the Django series, clear `PYTHONPATH`, and run from `examples/bootstrap5/`. Their configured pytest command has no `-n`; use bounded workers for broad local runs when appropriate (`noxfile.py`, `CLAUDE.md`).
- Fragment round trips require explicit `CV_FRAGMENT_PYTHON`, execute Django to produce HTML, and exercise that HTML in jsdom. The ordinary JS CI job runs only `npm test`, not this integration config (`tests/js-integration/python.js`, `tests/js-integration/formset.test.js`, `.github/workflows/js.yml`).
- Package checks build wheel/sdist and validate allowlists/navigation delivery (`noxfile.py`, `scripts/check_dist.py`, `scripts/check_navigation_dist.py`).
- Docs CI runs `python -m unittest tests.docs_navigation` and `mkdocs build --strict`. README CI exercises install/migrate/seed/server readiness on Linux/macOS/Windows; keep documented commands and workflow blocks aligned (`.github/workflows/docs.yml`, `.github/workflows/readme-examples.yml`).
- `tests/docs_navigation.py` is an explicit unittest module outside pytest's default filename discovery. Its migration guard renders with the actual MkDocs Markdown extensions, checks every changelog migration fragment, requires a leading list TOC entry for each H2, rejects empty inventories, and verifies checklist/area ordering. Run its explicit command when changing the guide or navigation (`.github/workflows/docs.yml`).
- Base-template tests load the two published `docs/reference/templates.md` recipes verbatim, verify asset URLs/SRI against the example app, check configuration/CSS/JS/message ordering and layout blocks, and render real database rows through the stock list template. Keep these behavioral checks alongside literal documentation assertions (`tests/test1/test_base_template_docs.py`).
- Downstream Tabler/CoreUI canaries run the selected core commit with Python 3.13/Django 6.1, require `CRUD_VIEWS_SPEC`, use fresh environments, verify installed-core provenance, and publish result summaries. They remain advisory via `continue-on-error: true`, triggered by selected PR paths, weekly, or manually (`.github/workflows/downstream.yml`).
- Real i18n CI installs GNU gettext and runs `nox -s i18n` on Python 3.13/Django 5.2 (`.github/workflows/lint.yml`, `noxfile.py`).
- The guard checks six German PO/MO pairs, extraction drift, flags, and runtime singular/plural/context semantics in a temporary source copy, without modifying original sources (`scripts/check_i18n.py`).
- The session sets `CV_I18N_REAL=1`, runs guard tests with four workers, and checks JUnit counts reject zero tests/skips/errors/failures before focused localized regressions. General pytest intentionally skips real checkout/gettext cases unless opted in (`noxfile.py`, `tests/test1/test_i18n_guard.py`).

**E2E Tests:**
- Browser evidence harnesses use Playwright, owned Django processes, explicit runtime/assets, cleanup validation, and JSON/screenshot evidence (`tests/browser/action-tooltips.cjs`, `tests/browser/cancel-navigation.cjs`).
- Node harness tests verify options, failure reports, evidence completeness, and process cleanup; they do not prove a successful live-browser acceptance run (`tests/browser/action-tooltips.test.cjs`).
- No universal live-browser acceptance command is wired into the main Python/JS workflows; inspect the selected harness's requirements (`.github/workflows/tests.yml`, `.github/workflows/js.yml`, `tests/browser/`).

## Common Patterns

**Async Testing:**
Vitest awaits shipped-script loading and dispatches DOM events (`tests/js/toggle.test.js`):
```javascript
beforeAll(async () => { await loadScript("toggle"); });
afterEach(() => {
    document.querySelectorAll("form").forEach(form =>
        form.dispatchEvent(new CustomEvent("cv:modal:unload", { bubbles: true })));
    vi.useRealTimers();
    vi.restoreAllMocks();
});
```
- Python tests predominantly use synchronous Django clients; no pytest-asyncio dependency is declared in `pyproject.toml`.

**Error Testing:**
Use typed/message assertions plus post-failure state checks (`tests/test1/test_robustness.py`):
```python
with pytest.raises(ValueError, match="boom"), SessionData(view=view) as sd:
    raise ValueError("boom")
assert view.request.session == {}
```
- Hostile objects whose hooks raise prove arbitrary input is not evaluated (`tests/test1/test_manage_report.py`).
- Multi-database cases use a request-scoped router and clear content-type caches at setup/teardown (`tests/test1/conftest.py`, `tests/test1/test_ancestor_auth_databases.py`).

**Dependency floor limitations:**
- `crispy_floor` pins django-crispy-forms 2.0 and crispy-bootstrap5 2023.10 on Python 3.12/Django 4.2 and 6.0. It audits `format_html` and runs selected feature tests, deselecting only the template-pack-sensitive filter-region baseline while retaining leaf-control goldens (`noxfile.py`).
- `manage_report_floor` is a manual, non-default Python 3.12/Django 5.2/Pydantic 2.2.1 session. It requires fresh `CV_MANAGE_SCHEMA_EXPORT_DIR`, runs selected report/command/export/preservation/docs/locales/access-trace tests with four workers, and expects independent corpus checking through `tests/check_manage_schema.py` (`noxfile.py`).
- Neither floor session is invoked by inspected CI. Selected suites do not prove every declared minimum dependency. Phase 07.2 (STAB-05, issue #448) owns full floor CI and policy documentation (`.planning/ROADMAP.md`, `noxfile.py`, `pyproject.toml`).

---

*Testing analysis: 2026-12-05*
