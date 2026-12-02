# Plan 06.57-01 verification

Executed 2026-12-02 from the pinned repository root, using the existing nox environment. No installs.

All pytest commands below use the working directory `examples/bootstrap5` and this prefix:

```bash
PYTHONPATH=../../src:../.. CV_ACCESS_RECORD_REQUESTS=0 ../../.nox/examples-3-12-django-6-0/bin/python -m pytest
```

| Check | Arguments / command | Actual result |
| --- | --- | --- |
| Task 1 RED | `navigation_demo/tests.py -k flat_question -n 4 -q --junitxml=../../.planning/phases/06.57-document-and-demonstrate-an-explicit-navigation-root-on-a-fl/evidence/01/task1-red.xml` | Exit 1; 3 failed in 6.86s, each on missing flat ViewSet assertion. `task1-red.json` preserves the full report and semantic assessment. |
| RED classifier | `node /home/alex/.codex/gsd-core/bin/gsd-tools.cjs check tdd-red-evidence .planning/phases/06.57-document-and-demonstrate-an-explicit-navigation-root-on-a-fl/evidence/01/task1-red.json --raw` (repository root) | `RED_EVIDENCE_OK`, `target_test_failed`, JUnit format, 3 tests / 3 failures, no report errors. |
| Task 1 GREEN | `navigation_demo/tests.py -k flat_question -n 4 -q --junitxml=../../.planning/phases/06.57-document-and-demonstrate-an-explicit-navigation-root-on-a-fl/evidence/01/task1-green.xml` | Exit 0; 3 passed in 2.39s. |
| Nested preservation | `navigation_demo/tests.py -k 'shared_owner_header or export_reuse_same_result or render_tree_placement' -n 4 -q` | Exit 0; 4 passed in 2.49s. |
| Post-commit tracer feedback gate | `navigation_demo/tests.py -k flat_question -n 4 -q --junitxml=../../.planning/phases/06.57-document-and-demonstrate-an-explicit-navigation-root-on-a-fl/evidence/01/tracer.xml` | Exit 0; 3 passed in 2.14s before Task 2 expansion. |
| Task 2 complete demo/catalogue | `navigation_demo/tests.py project/tests.py::NavigationCatalogueTest -n 4 -q --junitxml=../../.planning/phases/06.57-document-and-demonstrate-an-explicit-navigation-root-on-a-fl/evidence/01/task2-tests.xml` | Exit 0; 194 passed in 11.10s. |
| Django system checks | `PYTHONPATH=../../src:../.. CV_ACCESS_RECORD_REQUESTS=0 DJANGO_SETTINGS_MODULE=project.settings ../../.nox/examples-3-12-django-6-0/bin/python manage.py check` | Exit 0; System check identified no issues (0 silenced). |

Scoped Ruff checks/format and normal commit hooks pass. No package suite or final phase-wide verification is claimed by this plan; those are assigned to plan 02.

Task 2 only expands regression coverage of the completed tracer. All added edge cases passed on their first run; no second production change or fabricated RED evidence was needed. Existing tests continue to cover view-less provider callers, batching, Help/Review, owner NavBar and aggregate semantics.

## Human acceptance still pending

Maintainer visual acceptance belongs to end-of-phase UAT: compare nested and authorized flat answered detail at desktop/narrow width (shared owner heading, left tree/right detail, existing responsive toggle, flat without owner NavBar), then question-only flat detail (usable card without owner heading or empty sidebar). Automated request/DOM tests pass; no browser screenshots or human acceptance are claimed here.
