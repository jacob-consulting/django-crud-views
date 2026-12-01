# Plan 06.55-09 verification receipts

Cached Python 3.12.3 / Django 6.0.10 environment, source imports, recorder disabled; six pytest workers.

Exact task1 command:
```bash
bash -eu -c 'cd examples/bootstrap5
PYTHONPATH=../../src:../.. CV_ACCESS_RECORD_REQUESTS=0 ../../.nox/examples-3-12-django-6-0/bin/python -m pytest project/tests.py -k "navigation or feature_groups or catalogue" -n 6 -q'
```
Result: **10 passed in 3.14s**, exit 0.

Exact task2 command:
```bash
bash -eu -c 'cd examples/bootstrap5
PYTHONPATH=../../src:../.. CV_ACCESS_RECORD_REQUESTS=0 ../../.nox/examples-3-12-django-6-0/bin/python -m pytest project/tests.py navigation_demo/tests.py -k "navigation or shell or seed or source or controls" -n 6 -q'
```
Result: **81 passed in 13.23s**, exit 0.

The full project/demo run passed **134 tests plus 81 subtests in 12.60s**; see project-demo-green.xml.
The affected project, developer, logging, navigation, queryset conditional, formsets and stable navbar run passed
**268 tests plus 209 subtests in 39.04s**; see affected-green.xml. Its five unordered Campaign pagination
warnings are pre-existing and recorded in the phase deferred-items ledger.

Scoped Ruff check and format --check: seven changed Python files pass. `git diff --check` passes.
Example `manage.py check` with the same environment: no issues, zero silenced.
No stable library files under src/ changed relative to the persisted plan ledger.

Task1/2 RED records both returned RED_EVIDENCE_OK before implementation. Each is a real single-target
JUnit run with fresh report timestamps and semantic assessment; serial execution is appropriate for one case.

The doc-reference reciprocal guard is intentionally assigned to dependent plan11.1, which creates the linked
heading/backlink. It has not been skipped, xfailed or weakened. Browser and final full-phase/installed-distribution
acceptance remain later plans. No extra product scope or dependencies were added.

The optional WINDOWS append still fails on its existing header/separator disagreement with fenced JSON.
No ledger contents were altered. Resolved integration deviations are documented in the SUMMARY.
