---
last_mapped_commit: f5fdd1db925cd6eabf6e3cb49dc181a6777d9705
last_mapped_at: 2027-01-01
---
# Testing Patterns

**Analysis Date:** 2027-01-01

## Test Framework

**Runner**

- Use pytest with pytest-django and pytest-xdist. The unpinned test extra in `pyproject.toml` also includes pytest-cov, pytest-mock and pytest-random-order. The root configuration enforces strict markers.
- Run the package suite from the repository root. Use `-n auto` or a bounded worker count on shared machines as directed by `AGENTS.md`. A single test can run directly to avoid worker startup.
- Use `noxfile.py` for installed-package verification. The tests session clears `PYTHONPATH`, checks the import origin and runs the suite twice with `-n auto` with `CV_ACCESS_RECORD_REQUESTS` set to 0 and 1. The second pass disables coverage.

**Assertion Library**

- Use plain pytest assertions, `pytest.raises` and Django's test client. See `tests/test1/test_crud.py` and `tests/test1/test_assets.py`.

**Run Commands**

```bash
task dev
pytest tests -n auto
pytest tests/test1/test_crud.py::test_create_author -v
pytest tests/test1/test_check_ids.py -n auto
pytest tests/test1/test_inaccessible_actions_*.py tests/test1/test_action_menus_*.py tests/test1/test_table_link_access.py -n auto
pytest tests/test1/test_manage_{provenance,presentation,export}.py -n auto
task test
nox -s "tests-3.13(django='5.2')"
nox -s dependency_floors
nox -s package
nox -s i18n
python -m unittest tests.docs_navigation
mkdocs build --strict
npm ci --ignore-scripts
npm test
npm run test:watch
npm run test:integration
```

- `taskfile.yaml` runs the default Nox sessions in parallel for `task test`. Use the focused commands for individual checks. The JavaScript scripts live in `package.json`.
- Run the demo suite separately from `examples/bootstrap5/` with `pytest -n auto` when xdist is installed. Its `examples/bootstrap5/pytest.ini` supplies `project.settings` and collects `tests.py` alongside pytest-style filenames.

## Test File Organization

**Location**

- Put package tests under `tests/test1/` and Django declarations in `tests/test1/app/`. Use the local fixtures in `tests/test1/od/conftest.py` for object detail cases.
- Keep demo-specific tests with the example app, such as `examples/bootstrap5/library/tests.py`. Use `tests/js/` for JavaScript units and `tests/js-integration/` for integration cases. Run the latter with `npm run test:integration` using `vitest.integration.config.js`.

**Naming**

- Group tests by feature in `test_<feature>.py` and name functions for the behavior, such as `test_create_author` in `tests/test1/test_crud.py`. Use separate contract checks where appropriate, such as `tests/test1/test_public_api_surface.py`.

**Structure**

```text
tests/
  conftest.py
  docs_navigation.py
  test1/
    conftest.py
    app/
      models.py
      views.py
    test_crud.py
    test_check_ids.py
  js/
  js-integration/
  browser/
```

## Test Structure

**Suite Organization**

- Mark database-backed functions with `@pytest.mark.django_db`. Request the relevant ViewSet and permission-specific client. The create test in `tests/test1/test_crud.py` checks the form, redirect and persisted object.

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

**Patterns**

- Let `tests/test1/conftest.py` configure Django in `pytest_configure` with in-memory SQLite aliases `default` and `shard`. Use `database_routes` for routing scenarios.
- Isolate registry and theme state with the fixtures in `tests/test1/conftest.py`. The autouse recorder in `tests/conftest.py` imports the tracing code after Django setup and clears observations in a finally block.
- Use `pytest.mark.parametrize` to exercise related cases and malformed inputs, following `tests/test1/test_check_ids.py`.
- Exercise the declaration matrix in `tests/test1/test_inaccessible_actions_config.py`. Check E104, E207, ViewSet validation, whole-value precedence and dict identity. Use a fresh subprocess for first-import behavior with a dict or mapping proxy. The subprocess explicitly loads `src/` even during installed-package runs.

## Mocking

**Framework**

- Use pytest's `monkeypatch` for temporary attributes and environment changes. The test dependencies also provide pytest-mock in `pyproject.toml`.

**Patterns**

```python
monkeypatch.setattr(destination, "cv_action_variant", "danger")
```

- Follow `tests/test1/test_bulk_variants.py` for temporary action configuration. Use `tmp_path`, `monkeypatch` and `isolated_registry` together for synthetic URL modules as in `tests/test1/test_project_checks.py`.

**What to Mock**

- Patch the specific setting, hook or registry entry needed to exercise a branch. Keep restoration scoped to the test as in `tests/test1/conftest.py`.

**What to Exercise Directly**

- Use real Django users, permissions, requests and database rows for CRUD behavior. Verify both HTTP results and model state in `tests/test1/test_crud.py`.

## Fixtures and Factories

**Test Data**

- Use `cv_<model>` for the registered ViewSet, `user_<model>_<permission>` for granted users and `client_user_<model>_<permission>` for authenticated clients. The fixture in `tests/test1/conftest.py` composes the client and user.

```python
@pytest.fixture
def client_user_author_view(client, user_author_view) -> Client:
    client.force_login(user_author_view)
    return client
```

**Location**

- Reuse the models in `tests/test1/app/models.py` and views in `tests/test1/app/views.py`. Use Author for UUID keys, Publisher for integer keys, Book for nesting, Vehicle for polymorphism and Campaign for transitions.
- Add shared fixtures in `tests/test1/conftest.py` and keep feature-only setup beside the tests, as in `tests/test1/test_project_checks.py`.

## Coverage

**Requirements**

- `pyproject.toml` sets `fail_under = 88` across all six apps, shows missing lines and skips empty files. Coverage maps installed site-packages paths to `src/`.
- `noxfile.py` writes one `coverage-py<python>-dj<django>.xml` per matrix combination. `.github/workflows/tests.yml` uploads reports by Python row. `codecov.yml` excludes migrations from Codecov and waits for four uploads.

**View Coverage**

```bash
pytest tests -n auto --cov --cov-report=term-missing --cov-report=xml
```

## Test Types

**Unit Tests**

- Test isolated behavior and error messages in `tests/test1/test_assets.py`. Use Vitest 5.1.2 or compatible releases per `package.json` with shared DOM and loading helpers in `tests/js/helpers/` for JavaScript behavior. CI runs `npm test` in `.github/workflows/js.yml`.

**Integration Tests**

- `.github/workflows/tests.yml` runs package and example sessions across Python 3.12–3.15 and Django 4.2, 5.2, 6.0 and 6.1. `noxfile.py` skips Django 4.2 on Python 3.14 and 3.15.
- The separate `dependency_floors` session checks exact declared runtime minima on Python 3.12, then runs both recorder modes with four workers. `noxfile.py` also defines focused `crispy_floor` sessions and a manual `manage_report_floor` session requiring a fresh `CV_MANAGE_SCHEMA_EXPORT_DIR`.
- `.github/workflows/lint.yml` runs `nox -s package` to build wheel and sdist and validate them with `scripts/check_dist.py` and `scripts/check_navigation_dist.py`. The i18n session uses GNU gettext, `scripts/check_i18n.py` and `tests/test1/test_i18n_guard.py`.
- `.github/workflows/docs.yml` runs `tests/docs_navigation.py` through unittest and builds MkDocs in strict mode. Keep documentation contracts aligned with feature tests such as `tests/test1/test_bulk_docs.py` and `tests/test1/test_changelog.py`.
- Check reference links and label-mode anchors in `docs/reference/action_menus.md` and `docs/reference/context_buttons.md` with `tests/test1/test_label_mode_docs.py`. For bulk action text and index entries in `docs/reference/guardian.md` and `docs/reference/index.md`, use `tests/test1/test_bulk_docs.py`.
- Run the published Python examples from `docs/reference/inaccessible_actions.md` with `tests/test1/test_inaccessible_actions_docs.py`. Execute dependent fences in one namespace, give independent examples fresh ViewSets and restore the registry and vocabulary cache. Check the reference tables, cross-links, stability inventory and changelog in the same suite.
- Check both mixed mappings in `tests/test1/test_inaccessible_actions_context.py`, `tests/test1/test_inaccessible_actions_list.py` and `tests/test1/test_inaccessible_actions_card.py`. Verify hidden controls disappear and disabled controls carry the refusal reason without a trigger. Cover overflow menus in `tests/test1/test_action_menus_context.py`, `tests/test1/test_action_menus_list.py` and `tests/test1/test_action_menus_card.py`.
- Exercise child-link parity with the target view's policy in `tests/test1/test_table_link_access.py`. Check the single provenance row and source in `tests/test1/test_manage_provenance.py`, its display in `tests/test1/test_manage_presentation.py` and native JSON values in `tests/test1/test_manage_export.py`.

**E2E Tests**

- Browser scenarios live under `tests/browser/`, including `tests/browser/workflow-validation.test.cjs` and `tests/browser/access-trace.test.cjs`. Use the feature-specific harness for browser interactions.

## Common Patterns

**Request and callback testing**

- Use synchronous client requests for the CRUD path in `tests/test1/test_crud.py`. For transaction behavior inspect the write and commit hooks in `src/crud_views/lib/view/base.py` and exercise the relevant database alias with `tests/test1/conftest.py`.

**Action resolution**

- In `tests/test1/test_inaccessible_actions_resolve.py`, parametrize both strings and all four mappings. Check permission priority when both conditions fail, idempotence, input preservation and the usable-action fast path. Exercise getter overrides and invalid reason arguments separately.

**Error Testing**

- Assert the exception type and a stable message fragment as in `tests/test1/test_assets.py`.

```python
with pytest.raises(ImproperlyConfigured, match="already registered"):
    ...
```

- In `tests/test1/test_inaccessible_actions_resolve.py`, assert exact messages for configured action keys, target keys and keyless data. Check qualified names for nested views and child links in `tests/test1/test_table_link_access.py`. Use `settings.CRUD_VIEWS_STRICT` and `caplog.record_tuples` to verify strict exceptions without warnings and non-strict warnings with a hidden result.
- For system checks, run `tests/test1/test_check_ids.py` after changing check declarations or `docs/reference/check_ids.md`. The test compares source IDs with the reference, verifies stable-ID policy and checks the reservation note in `CHANGELOG.md`.
- Keep `crud_views.E332` and `crud_views.E333` reserved for `crud_views_widget_datetimepicker`. The negative cases in `tests/test1/test_check_ids.py` detect core emissions, core documentation claims, duplicate rows and malformed reservations.

---

*Testing analysis: 2027-01-01*
