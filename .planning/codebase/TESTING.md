---
last_mapped_commit: d90536802061b2b110b4dbca22f40759b9253cd9
last_mapped_at: 2026-12-26
---
# Testing Patterns

**Analysis Date:** 2026-12-26

## Test Framework

**Runner:**
- Python uses pytest, pytest-django, pytest-xdist, pytest-cov, pytest-mock, and pytest-random-order, declared without fixed versions in the `test` extra of `pyproject.toml`.
- Root pytest configuration in `pyproject.toml` enables `--strict-markers`; `noxfile.py` defines Python/Django environments and installed-distribution checks.
- JavaScript uses Vitest `^5.1.0` and jsdom `^31.0.0`, with jQuery `~3.7.1`, in `package.json`; Node requirement is `>=20`.
- `vitest.config.js` collects `tests/js/**/*.test.js`; `vitest.integration.config.js` separately collects `tests/js-integration/**/*.test.js`. Both use jsdom and `tests/js/helpers/setup.js`.

**Assertion Library:**
- Python uses native `assert` and pytest helpers, following `tests/test1/test_crud.py` and `tests/test1/test_settings_checks.py`.
- JavaScript uses Vitest `expect`/`vi` in `tests/js/toggle.test.js`; standalone browser harnesses use Node assertions, such as `tests/browser/theme-adoption.cjs`.

**Run Commands:**
```bash
pytest tests -n auto                             # Package suite in current environment
pytest tests -n 4                                # Bounded parallel run for shared resources
pytest tests/test1/test_crud.py                   # Tiny focused selection
pytest tests/test1/test_crud.py::test_create_author -v
pytest tests/test1/test_workflow_concurrency.py -n 4
pytest tests/test1/test_table_link_access.py tests/test1/test_link_access_docs.py -n 4
pytest tests/test1/test_check_request.py tests/test1/test_access_trace_safety.py tests/test1/test_permissions_and_access_docs.py -n 4
pytest tests/test1/test_project_checks.py tests/test1/test_viewset_registry.py tests/test1/test_guardian_composition.py -n 4
pytest tests -n auto --cov --cov-report=term-missing
nox -s "tests-3.12(django='5.2')"                  # Installed package; recorder off and on
nox -s dependency_floors                         # Complete suites at runtime minima
nox -s "crispy_floor-3.12(django='4.2')"           # Focused crispy compatibility gate
nox -s "crispy_floor-3.12(django='6.0')"
nox -s "examples-3.12(django='5.2')"               # Separate demo/tutorial Django project
nox -s package                                  # Wheel/sdist and navigation assets
nox -s i18n                                     # Real GNU gettext acceptance
npm ci --ignore-scripts
npm test                                        # JavaScript unit tests
npm run test:watch                               # JavaScript watch mode
CV_FRAGMENT_PYTHON=/absolute/path/to/python npm run test:integration
```

- Commands come from `noxfile.py`, `package.json`, and `pyproject.toml`; `taskfile.yaml` wraps nox with `task test` and JavaScript with `task test-js`/`task test-js-watch`.
- Prefer multicore pytest for broad runs, per `CLAUDE.md`; bound worker count when sharing resources. Serial execution is appropriate for a tiny selection or a concrete debugging/isolation constraint.
- The example session in `noxfile.py` invokes pytest without an explicit worker flag; append `-- -n 4` when running a broad example suite locally.
- Python watch mode is not configured in `pyproject.toml`; use focused reruns. `npm run test:watch` is configured in `package.json`.
- Local cached checks against checkout code can use `PYTHONPATH=src`; installed-distribution validation must use nox's cleared `PYTHONPATH` and provenance checks in `noxfile.py`.
- Run the full suite from the checkout. The `pyproject.toml` sdist allowlist includes `tests/` and omits `scripts/`, but `tests/test1/test_crawl_example.py` loads `scripts/crawl_example.py` during collection.

## Test File Organization

**Location:**
- Package regression tests live separately from production code in `tests/test1/`.
- Shared helpers live in `tests/lib/helper/`; the root `tests/conftest.py` supplies optional access recording across subtrees.
- The Django test app lives in `tests/test1/app/`; its URL project lives in `tests/test1/project/`.
- Object-detail tests and their isolation fixtures live in `tests/test1/od/` with models in `tests/test1/od_app/`.
- Demo acceptance tests live in `examples/bootstrap5/`, with `examples/bootstrap5/pytest.ini` selecting `project.settings`; run these separately from the package project.
- Standalone browser acceptance scripts and servers live in `tests/browser/`.
- Crawler logic tests are in `tests/test1/test_crawl_example.py`. Manual Chromium controls live beside the developer script in `scripts/test_crawl_example_browser.py`.

**Naming:**
- Use `test_<behavior>.py` and `test_<observable_result>` Python functions, following `tests/test1/test_crud.py`.
- Use `<feature>.test.js` for Vitest and `*.test.cjs` for standalone Node harness tests, following `tests/js/toggle.test.js` and `tests/browser/theme-adoption-config.test.cjs`.

**Structure:**
```text
tests/
├── conftest.py                 # Optional per-test request recorder
├── lib/helper/                 # User grants, rendering, goldens, locale helpers
├── test1/
│   ├── conftest.py             # Django configuration and shared fixtures
│   ├── app/                    # Models, forms, views, templates
│   ├── project/                # URLs and test host project
│   ├── golden/                 # Markup baselines
│   ├── od/                     # Object-detail tests
│   └── test_*.py               # Behavioral and documentation regressions
├── js/helpers/                 # jsdom globals and shipped-script loader
├── js/*.test.js                # Static JavaScript behavior
├── js-integration/             # Python-rendered fragments consumed by JS
└── browser/                    # Real browser scripts and owned HTTP servers
examples/bootstrap5/
├── pytest.ini                  # Independent Django project selection
├── test_tutorial_checkpoints.py
└── project/test_*.py            # Demo project acceptance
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
        "/author/create/",
        {"first_name": "Isaac", "last_name": "Asimov", "pseudonym": ""},
    )
    assert response.status_code == 302
    assert response.url == "/author/"
    assert Author.objects.filter(first_name="Isaac", last_name="Asimov").exists()
```

**Patterns:**
- Mark database tests with `@pytest.mark.django_db` or module `pytestmark`; follow `tests/test1/test_crud.py` and `tests/test1/test_theme_form_requests.py`.
- Configure Django in `tests/test1/conftest.py::pytest_configure` before importing configured model-dependent modules; its `default` and `shard` databases use in-memory SQLite.
- Shared configuration installs all six shipped apps and enables `CRUD_VIEWS_STRICT=True`, even when pytest-django overrides `DEBUG`, in `tests/test1/conftest.py`.
- Assert GET rendering, POST status/redirect, and persisted database state, following `tests/test1/test_crud.py`.
- Parameterize compatibility matrices with meaningful dimensions, following page/modal branches in `tests/test1/test_theme_form_requests.py`.
- Use raw HTML inspection when parser repair would hide invalid nesting: `tests/test1/test_theme_form_ownership.py` uses `HTMLParser` to detect nested forms.
- Use lxml CSS/XPath checks for rendered semantics and template origins, following `tests/test1/test_theme_form_requests.py`.
- Check CSS tokens with `.split()` when asserting exact class membership: `tests/test1/test_card.py::test_stock_card_actions_are_unfilled` inspects every rendered object card, requires one detail action, rejects the filled `btn-primary` token across card descendants, and requires `btn-outline-primary` on the lead action.
- Use `TableWithViewContext` with explicit columns and already loaded rows to isolate rendering. `tests/test1/test_table_link_access.py` binds the host and actor, renders the real django-tables2 template, and parses the cells with lxml. Check visible text, anchor destination or absence, UUID title and hook call order.

## Mocking

**Framework:** pytest `monkeypatch`, pytest-mock (available through `pyproject.toml`), Django `override_settings`, and Vitest `vi`.

**Patterns:**
```python
# tests/test1/conftest.py
@pytest.fixture(autouse=True)
def isolate_label_mode_warnings(monkeypatch):
    from crud_views.lib.view import label_mode
    monkeypatch.setattr(label_mode, "_warned", set())
```

- `tests/test1/test_settings_checks.py` uses `override_settings` and a locmem template loader to test layout diagnostics through the real template engine.
- `tests/test1/test_bulk_checks.py::bulk_registry` snapshots/restores `_REGISTRY` under `_REGISTRY_LOCK`, restores the permission vocabulary cache, and clears URL caches.
- `tests/test1/od/conftest.py` replaces both bound object-detail settings singletons so cached properties cannot leak between tests.
- `tests/js/helpers/setup.js` installs jQuery globals, suppresses known formset logging, and resets navigation spies before each test.
- `tests/js/helpers/load.js` evaluates shipped static scripts against a Proxy window with a navigation stub because jsdom's real location is unforgeable.

**What to Mock:**
- Patch settings, isolated registry state, specific failure hooks, and browser facilities absent from jsdom; follow `tests/test1/test_bulk_checks.py`, `tests/test1/test_theme_form_ownership.py`, and `tests/js/helpers/load.js`.
- Spy on real permission/query boundaries when proving cost attribution, following `tests/test1/test_ancestor_costs.py`; keep the original implementation executing.
- Use narrow hooks to set up stale workflow state deterministically. `tests/test1/test_workflow_concurrency.py` changes the stored state after object load and spies on the scoped reload while keeping the real FSM save, transaction, and response paths active.
- Unit-test developer-tool traversal with the in-memory `PageGraph` fixture and stub process boundaries for cleanup and setup failures, following `tests/test1/test_crawl_example.py`.

**Real integration boundaries:**
- Preserve real model writes, Django responses, templates, and crispy rendering for integration contracts, following `tests/test1/test_crud.py` and `tests/test1/test_theme_form_requests.py`. For table columns, keep the bound column, template engine and URL reversal active. Wrap real hooks when counting calls and use a failing sentinel for paths that must be skipped, following `tests/test1/test_table_link_access.py`.
- Use installed package code in distribution tests rather than allowing checkout imports, as enforced by `noxfile.py`.

## Fixtures and Factories

**Test Data:**
```python
# tests/test1/conftest.py
@pytest.fixture
def client_user_author_view(client, user_author_view) -> Client:
    client.force_login(user_author_view)
    return client
```

- Compose model, permission-user, and logged-in-client fixtures rather than duplicating setup; use `cv_<model>`, `user_<model>_<permission>`, and `client_user_<model>_<permission>` from `tests/test1/conftest.py`.
- `tests/test1/app/models.py` provides UUID Author, integer Publisher, nested Book, polymorphic Vehicle, and workflow Campaign examples.
- Model metadata regressions can use an isolated unmanaged test model over an existing table. `tests/test1/test_default_managers.py` uses `isolate_apps` with the Book table and cleans up registered ViewSets and the ContentType cache.
- Fixed identifiers stabilize exact output, such as `AUTHOR_PK` in `tests/test1/test_form_buttons_golden.py`.
- JavaScript tests build focused DOM fixtures and dispatch real events; follow `tests/js/toggle.test.js`.

**Location:**
- Shared Python fixture functions: `tests/test1/conftest.py`; reusable helpers: `tests/lib/helper/`; feature-local fixtures remain beside tests.
- Normalized pagination goldens use `tests/lib/helper/golden.py::check_golden`; `CV_UPDATE_GOLDEN` explicitly enables rewriting.
- Form-button goldens under `tests/test1/golden/form_buttons/` use exact UTF-8 response substrings and no update-on-test mode, defined in `tests/test1/test_form_buttons_golden.py`. Do not normalize these bytes through a DOM serializer.
- Card action snapshots in `tests/test1/golden/action_menus/cards_author_full.html`, `tests/test1/golden/action_menus/cards_author_disabled.html`, and `tests/test1/golden/action_menus/cards_publisher_child.html` pin outline classes alongside permission-disabled controls, POST action forms, and child links. Review these fixtures with the semantic assertions in `tests/test1/test_card.py` and `tests/test1/test_action_menus_card.py` when changing stock button presentation.

## Coverage

**Requirements:** `pyproject.toml` sets `fail_under = 88`, reports missing lines, skips empty files, and measures all six shipped packages.

**View Coverage:**
```bash
pytest tests -n auto --cov --cov-report=term-missing
pytest tests -n auto --cov --cov-report=html
```

- `noxfile.py` writes one `coverage-py<python>-dj<django>.xml` per matrix session; `.github/workflows/tests.yml` uploads per-Python report sets.
- `pyproject.toml` enables relative paths and maps installed `*/site-packages/` paths onto `src/`; `tests/test1/test_coverage_config.py` guards package inclusion and path mapping.
- Recorder-on reruns, dependency-floor runs, and the focused compatibility gates are separate from the main coverage run in `noxfile.py`.
- No JavaScript coverage threshold or coverage npm script is configured in `package.json` or `vitest.config.js`.

## Test Types

**Unit Tests:**
- Pure configuration, declaration, documentation, AST, and normalization tests live beside request tests in `tests/test1/`; examples include `tests/test1/test_check_ids.py` and `tests/test1/test_settings_checks.py`.
- Vitest covers shipped scripts, DOM lifecycle, adapters, navigation, forms, and CSS token contracts in `tests/js/`, using `tests/js/helpers/load.js`.
- Check-ID inventory tests in `tests/test1/test_check_ids.py` parse supported source emission forms without execution, require exact documented ID sets, reject duplicate/malformed/hidden rows, and include mutation controls. Preserve stable IDs according to `docs/development/stability.md`.
- Test release-specific documentation through `tests/test1/changelog.py::current_release_section`. `tests/test1/test_changelog.py` covers first-heading and exact-version selection, in-memory input, malformed headings, and the active manager and workflow entries. `tests/test1/test_check_ids.py` confirms the published `1.0.0rc1` migration entry remains testable when the first release heading changes.
- `tests/test1/test_button_classes.py::test_default_table_is_complete` checks the exact 142-key inventory and the primary, secondary, tertiary, danger, and menu-toggle card defaults. Its autouse `_isolate_registry` fixture snapshots/restores theme registrations and resets class caches before and after each test.

**Integration Tests:**
- `examples/bootstrap5/theming/tests.py::ThemePageTest` checks anonymous gallery access, translated copy, breadcrumb/chrome order, downstream guidance, canonical PNG inventory/dimensions and isolated manifest static collection. Preserve `override_settings`, temporary storage and cache restoration when extending those checks.
- `examples/bootstrap5/project/tests.py::test_public_theming_root_link_and_gallery_are_stable` checks the root Theming navigation link, active selection and gallery images for public and authenticated requests.
- `tests/docs_navigation.py::ThemeGalleryDocsTests` builds MkDocs strictly into a temporary directory, parses the published HTML, checks the four local full-size image targets against canonical bytes, preserves reference heading inventories and rejects missing/external/outside targets. Run with `python -m unittest tests.docs_navigation`; these checks do not contact downstream demos or certify visual parity.
- Real request and permission tests cover CRUD, parent relationships, Guardian, polymorphism, workflow, bulk actions, delete boundaries, and access tracing in `tests/test1/`.
- For a missing configured anonymous Guardian identity, `tests/test1/test_breadcrumb_access.py::test_anonymous_public_host_follows_guardian_for_missing_configured_identity` uses the installed checker as its reference. The request propagates the lookup error or leaves the breadcrumb unlinked when the checker denies access.
- `tests/test1/test_default_managers.py` asserts ordered result rows for renamed and filtered default managers, with and without a parent scope. Guardian cases cover omitted, `None`, filtered, unfiltered, and empty querysets.
- `tests/test1/test_workflow_concurrency.py` uses `django_db(transaction=True)` to exercise stale-instance saves and real rollback, including a helper call within an outer transaction. Its request cases check page and modal responses, same-alias scoped reloads, preserved bound data, refreshed choices, and skipped success hooks. Cases without the FSM mixin retain the warm-cache four-query helper path.
- `tests/test1/test_theme_action_groups.py` covers terminal radio layout and verifies that helper access does not trigger validation. `tests/test1/test_theme_adoption_docs.py` executes the terminal template recipes. `tests/test1/test_i18n.py` checks the German conflict string in both shipped catalogs.
- Stock card presentation is covered through real requests in `tests/test1/test_card.py` and menu rendering in `tests/test1/test_action_menus_card.py`; supporting leaf/mode/variant contracts live in `tests/test1/test_button_leaves.py`, `tests/test1/test_button_class_label_mode.py`, `tests/test1/test_icon_host_leaves.py`, and `tests/test1/test_variants.py`. `tests/test1/test_data_prefix.py` also pins the raw card menu-toggle markup.
- `tests/test1/test_theme_form_ownership.py` proves helper adaptation, ownership, hidden fields, and CSRF round trips; `tests/test1/test_theme_form_requests.py` proves page/modal template provenance and enforced-CSRF writes.
- `tests/test1/test_theme_adoption_docs.py` executes documented renderers/migration recipes. Theme compatibility also has dedicated label/action tests in `tests/test1/test_theme_label_modes.py` and `tests/test1/test_theme_action_groups.py`.
- `tests/js-integration/js-config.test.js` and `tests/js-integration/formset.test.js` consume actual Python-rendered fragments. `tests/js-integration/python.js` requires a usable absolute `CV_FRAGMENT_PYTHON`; these tests are separate from `npm test`.
- `examples/bootstrap5/test_tutorial_checkpoints.py` requires fixed stages 1–6, parses allowlisted marked code fences from `docs/getting_started/tutorial-*.md`, and builds six independent fresh Django projects from cumulative source.
- Tutorial Django work runs in child processes with cleared `PYTHONPATH`/`DJANGO_SETTINGS_MODULE`, installed-package provenance assertions, migrations, clean system checks, permission/page/CRUD assertions, and stage-specific diagnostics in `examples/bootstrap5/test_tutorial_checkpoints.py`.
- The tutorial harness rejects `crud_views.W111` even on exit 0, verifies migration data survival, and mutates a copied Part 2 project to introduce an unregistered detail link, then rechecks the clean original in `examples/bootstrap5/test_tutorial_checkpoints.py`.

**Request checks and access traces**
- Run all of `tests/test1/test_check_request.py` when including `test_dispatch_inventory`. It reads `request.session.items` and independently checks the exact set of case IDs for six parametrized tests. A partial selection can drop required cases. Keep each route and verb unique and free of skip or xfail marks.
- In `tests/test1/test_check_request.py`, use an ordered event list to distinguish ancestor, project, state and handler calls. Cover plain, permission-required and Guardian routes, both Guardian list mixin orders and both bulk POST stages. Assert where execution stops and check the stored row after refused writes.
- Use `tests/test1/test_permissions_and_access_docs.py::guide_app` to exercise the published examples in `docs/reference/permissions_and_access.md`. The fixture combines `transactional_db`, `isolate_apps()`, scoped patches and `ExitStack` cleanup. Compare controls and direct requests for the same actor across projects. In `test_guide_stale_form`, publish the row between GET and a valid POST, then verify the 403 and unchanged title.
- In `tests/test1/test_access_trace_safety.py`, compare a propagated inner denial with a replacement response or exception. Check the deciding step and outcome, including a hook raising `Resolver404`. For views without native GET support, assert the trace limitation separately from real request behavior. See `tests/test1/test_resource_manage_trace.py` for resource routes.

**Project checks and registry isolation**
- Reuse `tests/test1/test_viewset_registry.py::isolated_registry` for registrations. Verify that `ViewSet.registered()` copies membership under the lock, preserves registration order and object identity, and reflects new views on existing members. Check that `checks_all()` takes one snapshot and releases the lock before running individual checks.
- Use `tests/test1/test_project_checks.py::project_urls` for lazy imports. It writes a unique temporary package, passes a child module name to `URLResolver`, overrides `ROOT_URLCONF`, and clears module and resolver caches on teardown. Check passive discovery before loading, shared resolvers, missing roots, import failures and reentry.
- Exercise each Guardian check first so a different check cannot mask an import dependency. In `tests/test1/test_project_checks.py`, test failed discovery with known registrations and run the project example from `docs/reference/check_ids.md` under a zero-query assertion.

**Table link and migration regressions:**
- Test one actor against two parent rows. `tests/test1/test_public_link_access.py` covers replacement, composition, missing parents and gate order. `tests/test1/test_table_link_access.py::test_parent_link_permission_rows` compares rendered controls. `tests/test1/test_link_access_docs.py::test_parent_link_permission_example` runs the published `DocumentList` class with isolated routes and checks the exact parent received on each call.
- In `tests/test1/test_table_link_access.py`, mix allowed and denied rows and cover both permission and state refusal in both display modes. Detail and UUID columns preserve their text formatting without a link. Child columns render an empty cell or the disabled leaf. Compare each destination with the corresponding context/card action. Nested cases verify the exact actor, row, resolved ancestor objects and gate order, including a URL-kwargs-only negative control.
- Exercise a project's custom `get_url`, independent `linkify`, inherited constructors, UUID templates and child `template_code`/`template_name`. In `tests/test1/test_table_link_access.py`, reverse row order, interleave checked and unchecked instances, rerender after a state change, and check bound-column restoration after a template failure. Empty tables and `as_values()` get separate controls.
- Use both strict settings to distinguish missing detail registration, missing child keys and unexpected hook/reversal errors. `tests/test1/test_table_link_access.py` also checks the explicit `check_access=False` compatibility path with requestless rendering and zero extra queries on prepared rows.
- `tests/test1/test_link_access_docs.py::test_table_link_migration` selects the leading release via `tests/test1/changelog.py` and requires exactly one issue #487 breaking entry, a matching `docs/migrating-1.0.md` anchor in the contents and silent-break checklist, and the per-column opt-out. `test_table_link_references` checks constructor, template context and stability claims across the reference pages and parses the documented subclass example.

**E2E Tests:**
- Real-browser harnesses in `tests/browser/` cover theme adoption, cancellation, modals, workflow validation, conditional formsets, and other feature acceptance.
- `tests/browser/theme-adoption.cjs` checks companion runtime/configuration, owns its acceptance processes, records assertions and cleanup, and declares Chromium-only automated scope; its configuration tests live in `tests/browser/theme-adoption-config.test.cjs`.
- Browser harnesses are separate entry points; neither `vitest.config.js` nor the `npm test` script collects `tests/browser/`.
- `scripts/test_crawl_example_browser.py` runs manual real-Chromium controls against a local fixture for `scripts/crawl_example.py`. Use the isolated Playwright setup in the crawler's module docstring, then run `/tmp/crud-crawl/bin/python scripts/test_crawl_example_browser.py --report /tmp/controls.json` to record the controls. The normal `pytest tests` run collects only the crawler's pure tests in `tests/test1/test_crawl_example.py`.

## Common Patterns

**Async Testing:**
```javascript
// Pattern used throughout tests/js/toggle.test.js
beforeAll(async () => { await loadScript("toggle"); });
// Dispatch DOM events; use vi.useFakeTimers() and await vi.runAllTimersAsync()
// for deferred reset handling, then restore timers/mocks in afterEach.
```

- Python request tests are synchronous in `tests/test1/test_crud.py`. Subprocess integration uses explicit timeouts and captured diagnostics in `examples/bootstrap5/test_tutorial_checkpoints.py`.
- Restore DOM, mocks, globals, timers, and feature lifecycle listeners, following `tests/js/toggle.test.js` and `tests/js-integration/js-config.test.js`.

**Error Testing:**
```python
# examples/bootstrap5/test_tutorial_checkpoints.py
with pytest.raises(ValueError, match=rf"missing required stages \\[{missing}\\]"):
    extract_checkpoints(documents)
```

- Test both strict exceptions and non-strict fallback/warnings, following `tests/test1/test_form_button_checks.py`.
- `tests/test1/test_workflow_concurrency.py::test_propagate_conflict` injects errors at individual execution stages, checks exception identity, and verifies that rollback restores the original row and removes any attempted history write. Scope expected conflict conversion to the engine save.
- Use negative controls that prove the guard detects malformed input, unsupported expressions, missing documentation, and deliberate broken projects, following `tests/test1/test_check_ids.py` and `examples/bootstrap5/test_tutorial_checkpoints.py`.

**Query Testing:**
- Count Book reads separately from other request SQL in `tests/test1/test_check_request.py::test_plain_cost`. The detail handler reads once, an overridden state check adds one read, and a project hook that also loads the object adds another. Early project refusal reads no Book rows. The nested collection reuses the resolved parent.
- `tests/test1/test_ancestor_costs.py` uses `CaptureQueriesContext` and wrapping spies to isolate dispatch guard, ancestor and rendering work across provider, depth, operation, mode, and cold/warm permission metadata. Its top-level control verifies zero ancestor traversal or queries.
- `tests/test1/test_table_link_access.py::test_rendered_table_queries` prepares two Publisher rows and warms discovery separately. Measure template rendering with child or detail alone and both column orders, then repeat against the same actor and rows. Assert rendered decisions and classify SQL alongside hook-call assertions.
- In that table fixture, warm core and action-primed Guardian add zero queries. Cold Guardian adds two user and two group grant queries across the two distinct rows, including the refused row. Both columns reuse those reads in either order. The opt-out and repeated render add zero queries. The fixture rejects list-filter SQL and unexpected calls, and records the backend versions and SQL categories through `record_property`.
- `tests/test1/test_table_link_access.py::test_nested_table_queries` primes metadata and object grants and spies on ancestor lookups. The rendered nested cells add zero SQL and receive the already-known ancestors. `tests/test1/test_workflow_concurrency.py` uses `django_assert_num_queries(4)` to pin the warm workflow helper without the concurrency mixin.

**Matrix and Compatibility Gates:**
- `.github/workflows/tests.yml` runs Python 3.12/3.13/3.14/3.15 with Django 4.2/5.2/6.0/6.1 through `noxfile.py`. Django 4.2 with Python 3.14/3.15 is explicitly skipped.
- Each main nox package session verifies imports originate in the installed distribution, then runs the full package suite twice: `CV_ACCESS_RECORD_REQUESTS=0` with coverage and `=1` without coverage. `tests/conftest.py` creates/clears an `AccessRecorder` per test in enabled mode.
- CI's separate `dependency-floors` job runs `nox -s dependency_floors` on Python 3.12 in `.github/workflows/tests.yml`.
- `noxfile.py::dependency_floors` derives exact inclusive runtime minima from core plus workflow/polymorphic/ordered/guardian extras, uses lowest-direct resolution and constraints, checks installed versions and dependencies, verifies installed provenance, and runs all package tests twice with four workers and no coverage.
- The floor session rejects positional narrowing, clears caller `PYTEST_ADDOPTS`, and gives each run its own schema-export corpus by temporarily removing `CV_MANAGE_SCHEMA_EXPORT_DIR`, as implemented in `noxfile.py`.
- `noxfile.py::crispy_floor` pins django-crispy-forms 2.0 and crispy-bootstrap5 2023.10, checks resolved versions, audits `format_html` escaping/call signatures, and runs the named form/theme/bulk compatibility selection on Django 4.2 and 6.0.
- The crispy gate deselects only `tests/test1/test_form_buttons_golden.py::test_filter_form_baseline`, because that entire raw region includes version-dependent pack whitespace; leaf-owned controls retain exact comparison through `test_filter_form_controls_match_golden`, as documented in `noxfile.py`.
- `noxfile.py::manage_report_floor` is an explicit manual Pydantic 2.9.0 gate, requires a fresh `CV_MANAGE_SCHEMA_EXPORT_DIR`, and runs selected report/command/export/trace tests with four workers; it is not invoked by `.github/workflows/tests.yml`.
- `.github/workflows/tests.yml` installs Node 22 for export-consumer checks in the separate example suite. `.github/workflows/js.yml` runs unit JavaScript tests on Node 22. `.github/workflows/lint.yml` runs packaging and real-gettext sessions in addition to Ruff. `noxfile.py::i18n` rejects empty, skipped, error, and failure reports from the real-tool test selection.
- `noxfile.py::package` builds wheel and sdist and runs `scripts/check_dist.py` plus `scripts/check_navigation_dist.py`; the distribution allowlist is configured in `pyproject.toml`.

---

*Testing analysis: 2026-12-26*
