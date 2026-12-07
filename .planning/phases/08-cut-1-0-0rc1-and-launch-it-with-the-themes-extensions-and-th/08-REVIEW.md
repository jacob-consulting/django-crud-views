---
phase: 08-cut-1-0-0rc1-and-launch-it-with-the-themes-extensions-and-th
reviewed: 2026-12-07T17:40:57Z
depth: deep
files_reviewed: 17
files_reviewed_list:
  - scripts/crawl_example.py
  - scripts/test_crawl_example_browser.py
  - tests/test1/changelog.py
  - tests/test1/test_changelog.py
  - tests/test1/test_crawl_example.py
  - tests/test1/test_access_trace_docs.py
  - tests/test1/test_ancestor_docs.py
  - tests/test1/test_bulk_docs.py
  - tests/test1/test_check_ids.py
  - tests/test1/test_delete_migration_docs.py
  - tests/test1/test_experimental_navigation_docs.py
  - tests/test1/test_link_access_docs.py
  - tests/test1/test_manage_command_docs.py
  - tests/test1/test_manage_docs.py
  - tests/test1/test_pagination_docs.py
  - tests/test1/test_presentation_migration_docs.py
  - tests/test1/test_theme_adoption_docs.py
findings:
  critical: 1
  warning: 1
  info: 0
  total: 2
  necessity: 0
status: issues_found
---

# Phase 08: Code Review Report

**Reviewed:** 2026-12-07T17:40:57Z
**Depth:** deep
**Files Reviewed:** 17
**Status:** issues_found
**Source:** `gsd/phase-08` at `401a17f7`; explicit wave-1 scope, compared with `20e450ef54c27b63e38a6bd4f5cc66b40cec4b8e`.

## Summary

Two reproducible defects remain: the new renamed-release regression fails for a valid rc1 heading, and setup failures discard their only actionable diagnostics. The first conflicts directly with the release-independent test contract; the second makes failed provisioning difficult to diagnose while retaining only a generic nonzero command result.

The review traced the supplied-text parser through all migrated callers and the crawler through temporary settings, migration/seed, child provenance, browser login, navigation interception, diagnostic classification and cleanup. Existing caller assertions and parametrization were compared structurally with the baseline. The bounded example target and documented unsupported cases were respected. No necessity findings were established.

Plans 08-03/04 have not executed and are outside this review. Their pending release cut, final-source crawl and launch work are not defects in wave 1. No source files or shared planning state were changed, and no commit was made. This environment has no dedicated Read/Write tools; shell reads and the file-editing tool were used for this review artifact.

## Narrative Findings (AI reviewer)

### CR-01: The renamed-release test fails when the current heading already matches its fixture

**Classification:** BLOCKER
**Severity:** Critical
**File:** `/home/alex/projects/workspaces/cv-phase-08/django-crud-views/tests/test1/test_check_ids.py:530-531`
**Issue:** `test_alias_migration_accepts_renamed_release_and_rejects_mutation` always replaces the first heading with `## 1.0.0rc1 — 2026-12-07`, then asserts the result differs from the original. If the changelog uses that valid dated rc1 heading, the replacement is a no-op and the test fails before it checks the migration validator. This introduces a new dependency on the current release heading into the change intended to eliminate such dependencies. The parser and preserved changelog entries are correct in this scenario; the newly added test incorrectly rejects them.

**Reproduction:** Read the real changelog, replace only its first `## Unreleased` with `## 1.0.0rc1 — 2026-12-07` in memory, patch `Path.read_text` to return that text only for `CHANGELOG.md`, then invoke the actual test function. At reviewed HEAD this raises `AssertionError` at line 531. The on-disk changelog was never edited. The same test passes against the current `Unreleased` heading, so the existing green suite does not exercise the failing release state.

**Fix:** Derive an always-distinct synthetic heading from the supplied heading rather than choosing a concrete release name/date. For example:

```python
renamed = re.sub(
    r"^## .+$",
    lambda match: match[0] + " (renamed for test)",
    changelog,
    count=1,
    flags=re.MULTILINE,
)
```

Retain the changed-input assertion, validator assertions and mutation rejection. Exercise the test with both the existing heading and the dated rc1 heading to establish that the regression itself remains release-independent.

### WR-01: Failed setup deletes the only log explaining the failure

**Classification:** WARNING
**Severity:** Warning
**File:** `/home/alex/projects/workspaces/cv-phase-08/django-crud-views/scripts/crawl_example.py:174-184`
**Related locations:** `/home/alex/projects/workspaces/cv-phase-08/django-crud-views/scripts/crawl_example.py:206-217`, `/home/alex/projects/workspaces/cv-phase-08/django-crud-views/scripts/crawl_example.py:233-234`, `/home/alex/projects/workspaces/cv-phase-08/django-crud-views/scripts/crawl_example.py:522-523`
**Issue:** Migrate, seed and runserver send both output streams exclusively to `scratch/server.log`. A failed subprocess raises `CalledProcessError` without captured output; an early server exit raises a generic readiness error. Unwinding `_example_server` then deletes the entire temporary directory, including that log. `main()` retains only `str(error)`, so the actual Django exception, failing check or bind diagnostic is permanently lost. A developer cannot inspect the reported scratch configuration or log afterward because correct cleanup has already removed both. This affects the routine setup-failure path, not an unsupported crawler feature.

**Reproduction:** Through the actual `main()` / `_example_server` path, intercept only the migrate subprocess, write `django.db.utils.OperationalError: deliberate database initialization failure` to its supplied stderr stream, then raise `CalledProcessError(1, command)`. The result is correctly incomplete with exit 2, but its only finding is `Command '[...manage.py, migrate, --noinput]' returned non-zero exit status 1.` The temporary directory is removed and neither the JSON nor console output contains `OperationalError` or the cause. The production subprocess writes to exactly the same stream and raises the same exception type.

**Fix:** Preserve a bounded, credential-safe setup diagnostic before leaving the temporary directory. For example, separately capture subprocess stderr and attach its bounded tail to the raised setup error; use the same path for early runserver exits. Preserve the existing cleanup and exit-2 behavior. Do not copy all seed stdout into receipts: the seed command prints the demo account credentials. Add a focused failure control proving that a recognizable cause survives reporting while the child and temporary data are still cleaned up.

## Review Evidence and Limits

- The 12 migrated caller modules retain all existing top-level functions, assertion ASTs and decorators relative to the supplied baseline. The only new test among them is the renamed-release regression identified in CR-01. The helper receives the supplied mutated text in `_migration_problems`.
- The focused current-input baseline passed: `PYTHONPATH=src .venv/bin/python -m pytest tests/test1/test_changelog.py tests/test1/test_check_ids.py::test_alias_migration_accepts_renamed_release_and_rejects_mutation -q` — **18 passed in 0.15s**. This tiny selection ran serially because worker startup exceeds its runtime. The in-memory rc1-heading reproduction independently failed as described above.
- A targeted real-Chromium check used two disposable loopback HTTP servers and the production `_Session` / `crawl_pages` / `_finish` path. A cross-origin script with `crossorigin=anonymous` returning HTTP 500 was retained as an HTTP finding and produced **exit 1**. The suspected lost-status failure was rejected, not reported as a finding. Browser and HTTP servers were closed afterward.
- The setup-diagnostic reproduction used `/tmp/cv-phase08-crawl/venv/bin/python`, the existing isolated interpreter. Its observed exit 2 and removed storage confirm that WR-01 concerns loss of the cause, not a false success or cleanup leak.
- The provided 39-control browser evidence and pre-cut full-crawl receipts were inspected in the implementation summary. The 39-minute full crawl was not repeated. The earlier full run predates the final response-metadata refinement; the committed Charlie run and the required 08-03 repeat remain distinct evidence scopes.
- No structural pre-pass or external reviewer evidence was supplied. No production authorization defect, forbidden-request escape or additional necessity finding was established within this bounded scope.

---

_Reviewed: 2026-12-07T17:40:57Z_
_Reviewer: the agent (gsd-code-reviewer)_
_Depth: deep_
