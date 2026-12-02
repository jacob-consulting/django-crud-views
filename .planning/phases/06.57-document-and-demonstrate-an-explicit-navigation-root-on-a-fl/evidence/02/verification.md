# Plan 06.57-02 verification

Executed 2026-12-02 from the pinned repository root; no dependencies installed.

All pytest checks used four workers, `CV_ACCESS_RECORD_REQUESTS=0`, and the existing Python 3.12 / Django 6.0 nox environments. Reports are unchanged JUnit output from actual runs.

| Check | Command / selection | Result |
| --- | --- | --- |
| Task 1 RED | From `examples/bootstrap5`: `PYTHONPATH=../../src:../.. ../../.nox/examples-3-12-django-6-0/bin/python -m pytest navigation_demo/tests.py project/tests.py::NavigationCatalogueTest -k 'flat_comparison or navigation_catalogue_enrolls_exact' -n 4 -q` | Exit 1; 3 failed, 3 passed in 2.38s. Missing comparison section/check/catalogue copy. Other-operation absence already passes. See `task1-red.json`, `.xml`, `.log`. |
| RED classifier | `node /home/alex/.codex/gsd-core/bin/gsd-tools.cjs check tdd-red-evidence .planning/phases/06.57-document-and-demonstrate-an-explicit-navigation-root-on-a-fl/evidence/02/task1-red.json --raw` | `RED_EVIDENCE_OK`, target assertion failed, six tests, three failures, no report errors. |
| Task 1 GREEN | Same example interpreter/PYTHONPATH, `navigation_demo/tests.py project/tests.py::NavigationCatalogueTest -n 4 -q` | Exit 0; **199 passed in 13.51s** (`task1-green.xml`). |
| Docs/identity | Repository root: `PYTHONPATH=src:. .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_experimental_navigation_docs.py tests/test1/test_experimental_navigation_identity.py -n 4 -q` | Exit 0; **63 passed in 2.33s**, then **63 passed in 2.24s** after hook-only snippet/assertion formatting (`docs-identity.xml` preserves the final run). |
| Public experimental contracts | Same package interpreter/PYTHONPATH, `tests/test1/test_experimental_navigation*.py -n 4 -q` | Exit 0; **585 passed in 4.46s** (`public-contracts.xml`). |
| Final demo/catalogue and tracer repeat | Same example interpreter/PYTHONPATH, `navigation_demo/tests.py project/tests.py::NavigationCatalogueTest -n 4 -q` | Exit 0; **199 passed in 11.17s** (`final-demo.xml`). |
| System check | From `examples/bootstrap5`: `PYTHONPATH=../../src:../.. CV_ACCESS_RECORD_REQUESTS=0 DJANGO_SETTINGS_MODULE=project.settings ../../.nox/examples-3-12-django-6-0/bin/python manage.py check` | Exit 0; **no issues (0 silenced)**. |

The final demo run includes plan 01's route continuity, source authorization, question-only/no-grant, unique current node, other-owner exclusion, filtered destinations, escaping and source-panel tests. The docs test validates the new published recipe's syntax, both source grants enclosing direct resolution, real request/view/root, saved rendering/export and recipe-before-walkthrough ordering. It preserves current and historical four-section narrative tests without changing the historical draft.

## Bounded browser observations

The connected Playwright tool could not start because its configured Chrome executable was missing. Used the already installed local Playwright and cached Chromium instead; no install or configuration change.

Started the current example checkout on `http://127.0.0.1:8657/` with `manage.py runserver --noreload`. The existing local seed supplied Alice and answered question 1, page 1, owner 101. Logged in with the documented demo account and followed the actual Open flat detail link at 1440×1000 and 390×844. `browser.json` records four observed states and their screenshot paths.

- Both route families show the same owner heading and answer. Each has one current question link and no document-width overflow.
- Nested detail retains the four owner sections; its explanatory comparison appears below properties in the card body, outside Edit/Help. Flat detail has neither the owner NavBar nor the comparison section.
- Desktop screenshot inspection confirms the retained left-tree/right-card layout. Narrow flat screenshot inspection confirms the shared owner heading, existing collapsed navigation toggle, stacked properties and readable content.
- Four screenshots are retained: `desktop-nested.png`, `desktop-flat.png`, `narrow-nested.png`, `narrow-flat.png`. This is a bounded authorized-reader check, not a new browser matrix.

## Pending human acceptance and tooling limits

Maintainer acceptance of the recipe and desktop/narrow visual hierarchy remains pending end-of-phase UAT. Question-only presentation is proven by real client/DOM tests; no question-only browser screenshot or human acceptance is claimed. Plan 01 likewise recorded no visual sign-off.

The best-effort `windows append --kind unrun-verify` call failed on the existing ledger header/separator mismatch. No unrelated ledger repair was made. This note retains the pending manual check.

Normal Ruff commit hooks and scoped whitespace checks passed. The RED hook initially wrapped one 123-character test line; its retry passed. Task 2's hook wrapped a 121-character assertion and compacted the Python snippet's property declaration; the affected docs/identity suite was repeated successfully before committing. No source behavior changed during formatting. No automated verification was skipped, and no new package API, schema, security surface or known stub was introduced.
