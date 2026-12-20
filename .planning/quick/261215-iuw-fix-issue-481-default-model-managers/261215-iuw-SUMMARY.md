---
phase: quick-261215-iuw
plan: "01"
status: complete
subsystem: database
tags: [django, managers, guardian, querysets, regression-tests, changelog]
requires: []
provides:
  - Core and Guardian default queries honor configured model managers.
  - Real database regressions protect parent scope, ordering and explicit Guardian querysets.
  - An Unreleased issue 481 fix with exact historical release selection in documentation tests.
affects: [core-querysets, guardian, release-documentation-tests]
tech-stack:
  added: []
  patterns:
    - Isolated unmanaged test models reuse the existing Book table without schema changes.
    - Historical release contracts explicitly select their release version.
key-files:
  created:
    - tests/test1/test_default_managers.py
  modified:
    - src/crud_views/lib/viewset/__init__.py
    - src/crud_views_guardian/lib/viewset.py
    - CHANGELOG.md
    - tests/test1/changelog.py
    - tests/test1/test_changelog.py
    - tests/test1/test_access_trace_docs.py
    - tests/test1/test_ancestor_docs.py
    - tests/test1/test_bulk_docs.py
    - tests/test1/test_check_ids.py
    - tests/test1/test_delete_migration_docs.py
    - tests/test1/test_experimental_navigation_docs.py
    - tests/test1/test_label_mode_docs.py
    - tests/test1/test_link_access_docs.py
    - tests/test1/test_manage_command_docs.py
    - tests/test1/test_manage_docs.py
    - tests/test1/test_pagination_docs.py
    - tests/test1/test_presentation_migration_docs.py
    - tests/test1/test_theme_adoption_docs.py
key-decisions:
  - Replace exactly three manager attributes; preserve ancestor filtering, ordering, None handling and Guardian policy.
  - Preserve first-section selection by default and use an explicit keyword-only version for historical contracts.
  - Keep the approved two atomic task commits; planning metadata remains owned by the orchestrator.
requirements-completed: [ISSUE-481]
actuals:
  tokens: 6851
  tasks: 2
  commits: 2
commits: 2
plan_head_before: 694b2a25c6b17bdb34fa52d30873669ee5db569d
plan_head_after: aa45cd33d41ce5b63c95c5635dcb67bee8e70cc3
coverage:
  - id: D1
    description: Default manager selection, parent scope and explicit Guardian queryset preservation.
    requirement: ISSUE-481
    verification:
      - kind: integration
        ref: tests/test1/test_default_managers.py
        status: pass
      - kind: integration
        ref: tests/test1/test_guardian_policy.py
        status: pass
    human_judgment: false
  - id: D2
    description: Unreleased fix and historical rc1 release contracts without changing published content.
    requirement: ISSUE-481
    verification:
      - kind: unit
        ref: tests/test1/test_changelog.py
        status: pass
      - kind: integration
        ref: Affected documentation selection (500 tests), published-byte comparison and assertion/parameter AST audit.
        status: pass
    human_judgment: false
duration: 20min
started: 2026-12-15T13:49:49Z
completed: 2026-12-15
---

# Phase quick-261215-iuw Plan 01: Default model managers Summary

**Core and Guardian ViewSets use Django's configured default manager, with real queryset regressions and an Unreleased fix above the unchanged rc1 release.**

## Accomplishments

- Changed exactly three production manager lookups: both branches of `ViewSet.get_queryset()` and only the omitted/`None` fallback in `GuardianViewSet.get_objects_for_user()`.
- Added 14 database-backed cases covering a model without `objects`, an explicitly selected filtered default despite an earlier unfiltered `objects`, parent filtering, descending ordering, and supplied Guardian scopes containing hidden rows, restrictions or no rows.
- Added keyword-only release selection to the test helper while retaining its first-section default, exact bodies, UTF-8 repository reads and supplied-text behavior. All previous cases remain; helper coverage increased from 17 to 36 cases.
- Added the issue #481 Unreleased Fixed entry and updated historical callers, including the form-button selector and rc1 rollover simulation. All published bytes beginning at the rc1 heading remain unchanged.

## Task Commits

1. **Task 1: Default-manager selection and regressions** — `eedb6a087ec01b60b70098ff9da6f11ed5d29ad0` (`fix(quick-261215-iuw): honor configured default model managers`), three files.
2. **Task 2: Unreleased fix and historical release contracts** — `aa45cd33d41ce5b63c95c5635dcb67bee8e70cc3` (`fix(quick-261215-iuw): preserve release contracts with an Unreleased fix`), sixteen files.

Both commits passed the normal Ruff check/format hooks. No tracked files were deleted. No planning artifacts were staged or committed by the executor; this summary's metadata commit is delegated to the orchestrator.

## Failing-Before and Passing-After Evidence

### Task 1

Command: `.venv/bin/pytest tests/test1/test_default_managers.py -n 4 -q --tb=short`.

- **Before production edits:** 8 failed, 6 passed in 2.89s. Four failures were the intended missing-`objects` `AttributeError` in core parent/no-parent and Guardian omitted/`None` paths. Four failed exact-result assertions because the unfiltered `objects` manager leaked hidden rows in those same paths.
- **Preservation controls:** all six explicit Guardian queryset cases already passed before the fix. They retain unfiltered hidden rows, descending ordering, the selected publisher restriction, and an empty scope.
- **After the three substitutions:** 14 passed in 1.64s.
- The first exploratory run exposed a ContentType-cache fixture error (14 failures and 10 teardown errors). It was excluded from defect evidence and corrected before the meaningful failing-before run. A single explicit-scope control then passed independently.

### Task 2

Command: `.venv/bin/pytest tests/test1/test_changelog.py -q --tb=short`.

- **Before helper/changelog changes:** 18 failed, 18 passed in 0.21s. Seventeen failures showed that the requested `version` argument did not exist; the issue-entry assertion failed because #481 was absent. The preserved first-section behavior and other controls already passed.
- **After changes:** `.venv/bin/pytest tests/test1/test_changelog.py -q` passed all 36 cases in 0.12s. The final broad suite also covered the later literal-regex lint correction.
- The plan has `type: execute` and `workflow.tdd_mode` was false. Tests were run before implementation and committed with each completed task as the approved plan specified; there are no separate RED-only commits or `RED_EVIDENCE_OK` classifier claims.

## Validation Results

Runtime: Python **3.12.3**, Django **6.1.2**, django-guardian **3.5.2**, pytest **9.2.0**, pytest-django **4.14.0**, pytest-xdist **3.8.0**.

| Check | Result |
| --- | --- |
| Manager regressions after fix | 14 passed |
| Core/ViewSet/nested/Guardian related selection | 249 passed in 21.40s |
| Required automated tracer recheck | 249 passed in 21.15s; scoped Ruff passed |
| Changelog selector tests | 36 passed |
| Affected documentation modules | 500 passed in 21.34s |
| One full `.venv/bin/pytest tests -n 4` run | **22,150 passed, 29 skipped, 6 warnings in 848.08s** |
| Ruff check and format-check | All 18 changed Python files passed |
| Published rc1-and-later byte comparison | Identical to baseline `694b2a25` |
| Baseline diff and AST audit | Exactly 19 owned paths; exactly three production substitutions; all 1,472 historical caller assertions and existing decorators/parameter cases unchanged |
| Original helper contracts | Every existing assertion and parameter case retained; historical Maintenance assertion now selects rc1 |
| Scoped `git diff --check` | Passed before and after the second commit |

Exact related selection:

```bash
.venv/bin/pytest tests/test1/test_default_managers.py tests/test1/test_viewset.py tests/test1/test_guardian_policy.py tests/test1/test_nested_viewset.py -n 4 -q
```

Exact affected-documentation selection:

```bash
.venv/bin/pytest tests/test1/test_access_trace_docs.py tests/test1/test_ancestor_docs.py tests/test1/test_bulk_docs.py tests/test1/test_check_ids.py tests/test1/test_delete_migration_docs.py tests/test1/test_experimental_navigation_docs.py tests/test1/test_label_mode_docs.py tests/test1/test_link_access_docs.py tests/test1/test_manage_command_docs.py tests/test1/test_manage_docs.py tests/test1/test_pagination_docs.py tests/test1/test_presentation_migration_docs.py tests/test1/test_theme_adoption_docs.py -n 4 -q
```

Final Ruff commands:

```bash
.venv/bin/ruff check src/crud_views/lib/viewset/__init__.py src/crud_views_guardian/lib/viewset.py tests/test1/test_default_managers.py tests/test1/changelog.py tests/test1/test_changelog.py tests/test1/test_access_trace_docs.py tests/test1/test_ancestor_docs.py tests/test1/test_bulk_docs.py tests/test1/test_check_ids.py tests/test1/test_delete_migration_docs.py tests/test1/test_experimental_navigation_docs.py tests/test1/test_label_mode_docs.py tests/test1/test_link_access_docs.py tests/test1/test_manage_command_docs.py tests/test1/test_manage_docs.py tests/test1/test_pagination_docs.py tests/test1/test_presentation_migration_docs.py tests/test1/test_theme_adoption_docs.py
.venv/bin/ruff format --check src/crud_views/lib/viewset/__init__.py src/crud_views_guardian/lib/viewset.py tests/test1/test_default_managers.py tests/test1/changelog.py tests/test1/test_changelog.py tests/test1/test_access_trace_docs.py tests/test1/test_ancestor_docs.py tests/test1/test_bulk_docs.py tests/test1/test_check_ids.py tests/test1/test_delete_migration_docs.py tests/test1/test_experimental_navigation_docs.py tests/test1/test_label_mode_docs.py tests/test1/test_link_access_docs.py tests/test1/test_manage_command_docs.py tests/test1/test_manage_docs.py tests/test1/test_pagination_docs.py tests/test1/test_presentation_migration_docs.py tests/test1/test_theme_adoption_docs.py
```

The helper-only command ran serially because 36 non-database cases complete in roughly a tenth of a second; all broad/related selections used four workers.

## Deviations from Plan

### Workflow-only destination adjustment

The initial checkout was `main`, and the mandatory GSD protected-branch check returned true. Execution paused before edits. The orchestrator created `gsd/quick-261215-iuw-default-model-managers` at the original baseline and verified it was unprotected. Both commits were made on that branch in the existing checkout. No worktree or configuration change was made.

### Auto-fixed fixture issue

**[Rule 1 - Bug] Clear temporary-model ContentType cache across rollback.**

- **Found during:** Task 1's first exploratory test run.
- **Issue:** Django retained the temporary model's cached ContentType after the row was rolled back, causing missing permission discovery and foreign-key teardown errors in subsequent cases.
- **Fix:** Clear the ContentType cache before creating the temporary model's content type and in the fixture's existing `finally` cleanup. All ViewSet registrations remain inside the protected setup/cleanup block and app isolation remains intact.
- **File:** `tests/test1/test_default_managers.py`.
- **Verification:** Meaningful 8-fail/6-pass baseline followed by 14 passing regressions, 249 related tests and the complete suite.
- **Commit:** `eedb6a08`.

No production-scope deviation occurred. The helper's missing-version error regex was escaped during normal Ruff cleanup; no lint findings remain.

## Security and Scope Review

The planned default-scope, parent-isolation and explicit-Guardian-scope mitigations are covered by the real ORM regressions and unchanged Guardian actor-policy tests. No new endpoints, authentication paths, production file access, dependencies, migrations, schema or version changes were introduced. No new stubs, TODO/FIXME placeholders, skipped tests or unrun plan verifications remain.

## Limitations and Handoff

- Validation covers the installed Python 3.12.3 / Django 6.1.2 environment only; this is not a Django-version matrix result.
- The 29 skips are existing cases; no skip declarations changed. Four warnings concern the existing deletion-test `Book.from_db()` signature and two concern existing unordered Campaign pagination. Their files were not changed.
- `ISSUE-481` is issue-local. STATE.md, ROADMAP.md and REQUIREMENTS.md remain untouched by the executor, as directed by the quick-task orchestrator.
- Unrelated untracked phase `.gitkeep` files and `docs/getting_started/assets/readme-demo-sol.gif` remain untouched. No push or PR was performed.
- Measured actuals use `ceil(27,403 realized diff characters / 4) = 6,851` tokens and `git rev-list --count` from the persisted plan ledger, yielding two implementation commits. No harness-token estimate is substituted.

Ready for orchestrator review and its planning-metadata commit.

## Self-Check: PASSED

The summary and all 19 implementation paths exist; both recorded task commits are ancestors of HEAD; the measured commit count agrees with the persisted ledger. The tracked working tree is clean, and planning state/configuration files remain unchanged.
