---
phase: 07-theme-surface-stability-policy
plan: "02"
subsystem: documentation
tags: [themes, stability, registries, pytest, javascript, css]
requires:
  - phase: 07-01
    provides: Public icon lookup and source-aware canonical reference collector
provides:
  - Canonical stable theme registrations/lookups without the Phase 07 pending exemption
  - Bidirectional finite registry and tiered tag catalogue checks in the existing guard
  - Approved browser/CSS classifications and 108 source-record handoff dispositions
affects: [07-03, 07-04, theme-authors, extension-authors]
tech-stack:
  added: []
  patterns:
    - Explicit reference-section ownership with shared declaration parsing
    - Whole-cell finite table validation before exact registry set comparison
    - Row-level historical handoff review against current canonical reference owners
key-files:
  created:
    - .planning/phases/07-theme-surface-stability-policy/07-02-SUMMARY.md
  modified:
    - docs/development/stability.md
    - docs/reference/buttons.md
    - docs/reference/theme.md
    - docs/reference/assets.md
    - docs/reference/javascript.md
    - tests/test1/test_stability_doc.py
    - .planning/phases/07-theme-surface-stability-policy/07-VALIDATION.md
key-decisions:
  - Keep exact declarations in reference pages and compatibility categories in the policy.
  - Compare declared core/workflow defaults rather than the merged app registry; preserve experimental ownership.
  - Retain current supported behavior when historical handoff descriptions predate later additions.
requirements-completed: [STAB-01, STAB-02, STAB-03, STAB-06]
requirements-scope: Plan-local contributions only; nine-template acceptance, global STAB completion, human judgment and external delivery remain with later plans and the orchestrator.
actuals:
  tokens: 19368
  tasks: 3
  commits: 6
commits: 6
plan_head_before: 5fb53000491968ca755857fa6fa9219d5e55052a
plan_head_after: 6fc7bba1a43e9ac28ac283704c9ed7968113028c
coverage:
  - id: D1
    description: Canonical theme imports, exports and consumers agree without a Phase 07 exemption.
    requirement: STAB-03
    verification:
      - kind: integration
        ref: tests/test1/test_stability_doc.py
        status: pass
    human_judgment: false
  - id: D2
    description: Six finite registry families reject missing, stale, malformed, duplicate and untiered records while accepting order and presentation changes.
    requirement: STAB-03
    verification:
      - kind: unit
        ref: tests/test1/test_stability_doc.py#test_live_registry_inventories_reject_both_drift_directions
        status: pass
      - kind: unit
        ref: tests/test1/test_template_tag_catalogue.py
        status: pass
    human_judgment: false
  - id: D3
    description: CSS/browser categories preserve existing supported behavior and all earlier handoff records have explicit dispositions.
    requirement: STAB-01
    verification:
      - kind: integration
        ref: tests/test1/test_stability_doc.py#test_browser_tiers_preserve_existing_behavior_limits
        status: pass
      - kind: other
        ref: 07-VALIDATION.md#07-02-earlier-handoff-disposition-review
        status: pass
    human_judgment: true
    rationale: Source accounting and executable recipes support review; final human judgment on classification completeness is separate from automated evidence.
duration: 18min
started: 2026-12-05T17:18:48Z
completed: 2026-12-05
status: complete
---

# Phase 07 Plan 02: Theme policy and registry guard Summary

**Canonical theme APIs, six live registry inventories and browser/CSS tiers are guarded, with every earlier handoff row and narrative contract explicitly accounted for.**

## Performance

- **Duration:** 18 min
- **Started:** 2026-12-05T17:18:48Z
- **Final source verification:** 2026-12-05T17:35:45Z
- **Tasks:** 3
- **Files modified:** 7, plus this summary
- **Actual size:** 77,469 characters in the realized seven-file diff, rounded up at chars/4 to 19,368 tokens; not a harness token count.
- **Measured commits:** 6 from the persisted plan ledger through `6fc7bba1`. The summary metadata commit follows this measurement.

## Accomplishments

- Moved the existing button lookup declaration to its canonical reference and declared all approved theme/asset helpers under their actual modules. Extended the existing collector and all three guard directions, removed `PENDING_PHASE_07`, and retained the exact tutorial and settings-fixture exceptions.
- Published stable key names versus presentation values, provisional other-leaf contexts, data-prefix ownership and the eight internal markers. Added the theme reliance link without changing the existing app/tag or experimental contracts.
- Added finite readers for icon names, core classes including breadcrumb/navbar/bulk tables, workflow-owned defaults, action-leaf fields, locations and live tag/filter registrations. Candidate rows are validated before comparison; tests reject missing/stale names, missing/empty/duplicate sections and tables, malformed/duplicate rows and unknown/blank tiers. Positive controls accept reordered records and changed presentation values.
- Classified six CSS tokens and their fallback behavior, browser adapters/factory/initializers/events/modal IDs/core attributes, legacy hooks/transport, asset identities and warning text. Preserved optional methods, error behavior, cleanup/focus ownership, roots and retry limits.
- Reviewed **108** original records: **43** from 06.4, **38** from 06.5 and **27** from 06.6. Source-line accounting found no missing, extra or duplicate dispositions. All **41** canonical reference destinations and their anchors resolve.

## Task Commits

**Task 1:** `3b7511d7` (RED), `fa31e49e` (GREEN).

**Task 2:** `60080e0c` (RED), `89107564` (GREEN).

**Task 3:** `90768d3b` (RED), `6fc7bba1` (GREEN).

| Task | Name | Commit | Files |
| --- | --- | --- | --- |
| 07-02-01 | RED: canonical theme categories | `3b7511d7` | `tests/test1/test_stability_doc.py` |
| 07-02-01 | GREEN: canonical APIs and category policy | `fa31e49e` | Stability, buttons, theme, assets references; existing guard |
| 07-02-02 | RED: bidirectional registry inventories | `60080e0c` | `tests/test1/test_stability_doc.py` |
| 07-02-02 | GREEN: finite registry readers and mutation coverage | `89107564` | `tests/test1/test_stability_doc.py` |
| 07-02-03 | RED: CSS/browser/rendering classifications | `90768d3b` | `tests/test1/test_stability_doc.py` |
| 07-02-03 | GREEN: browser/CSS policy and complete handoff audit | `6fc7bba1` | Stability, theme, JavaScript references; `07-VALIDATION.md` |

All commits used the supplied root pin, protected-branch assertion and normal hooks. No tracked files were deleted.
Execution was sequential on the orchestrator's existing phase worktree. STATE, state.json, ROADMAP and requirement
tracking were deliberately left to the orchestrator, as dispatched; no global requirement was marked complete.

## Verification and Provenance

Every command ran in `/home/alex/projects/workspaces/cv-phase-07/django-crud-views` on `gsd/phase-07`.
The prepared interpreter was `CV_PHASE_PY=/home/alex/projects/alex/django-crud-views/.venv/bin/python`:
Python **3.12.3**, Django **6.1.2**. With `PYTHONPATH="$PWD/src"`, `crud_views.__file__` resolved to
`/home/alex/projects/workspaces/cv-phase-07/django-crud-views/src/crud_views/__init__.py`, verified before work and
again on the final task revision. No dependency was installed or upgraded.

All pytest commands below use `PYTHONPATH="$PWD/src" "$CV_PHASE_PY" -m pytest`:

| Selection / command tail | Result |
| --- | --- |
| `tests/test1/test_stability_doc.py tests/test1/test_bulk_docs.py tests/test1/test_link_access_docs.py tests/test1/test_experimental_navigation_inventory.py -n 2 -q` | Task 1: 320 passed in 15.58s |
| Additional reference-section mutation selection, two workers | 20 passed in 1.21s; included in final preservation below |
| `tests/test1/test_stability_doc.py tests/test1/test_template_tag_catalogue.py -n 2 -q` | Task 2: 330 passed in 2.25s |
| `tests/test1/test_stability_doc.py tests/test1/test_conditional_migration_docs.py tests/test1/test_presentation_migration_docs.py tests/test1/test_theme_adoption_docs.py tests/test1/test_experimental_navigation_inventory.py -n 2 -q` | Task 3: 448 passed in 4.28s |
| `tests/test1/test_bulk_docs.py tests/test1/test_link_access_docs.py tests/test1/test_experimental_navigation_inventory.py tests/test1/test_conditional_migration_docs.py tests/test1/test_presentation_migration_docs.py tests/test1/test_theme_adoption_docs.py tests/test1/test_base_template_docs.py tests/test1/test_stability_doc.py tests/test1/test_template_tag_catalogue.py tests/test1/test_icons_registry.py -n 4 -q` | Final task revision `6fc7bba1`: **649 passed in 15.47s**, no skips or warnings reported |
| `PYTHONPATH="$PWD/src" "$CV_PHASE_PY" -m mkdocs build --strict --site-dir /tmp/cv-07-02-docs` | Passed in 1.57s; final public documentation source |
| `"$CV_PHASE_PY" -m ruff check tests/test1/test_stability_doc.py` | Passed |
| `"$CV_PHASE_PY" -m ruff format --check tests/test1/test_stability_doc.py` | Passed, one file already formatted |
| `git diff --check` | Passed |
| Independent source-line audit and built-anchor checks | 108/108 records; 41/41 reference destinations and all named anchors resolve |

Tiny RED selections ran serially to avoid worker startup overhead. All broader tests used two or four workers.
These are local documentation/guard and preservation checks. No full repository/Django matrix, fresh JS/browser
run, human visual/AT acceptance, companion delivery or issue closure is claimed. Those remain with their assigned owners.

## TDD Gate Compliance

| Task | RED evidence | Semantic assessment | GREEN |
| --- | --- | --- | --- |
| 07-02-01 | `task1-red.json` / `task1-red.xml`: 7 failed assertions, 0 errors | Six approved canonical groups and category policy were absent; tests reached their intended assertions. | Canonical collector/category tests and protected suites pass. |
| 07-02-02 | `task2-red.json` / `task2-red.xml`: 6 failed assertions, 0 errors | All six families failed because their required finite reader/comparison was absent; no collection/import/setup failures. | Live inventories, bidirectional mutations and positive controls pass. |
| 07-02-03 | `task3-red.json` / `task3-red.xml`: 3 failed assertions, 0 errors | CSS classification sentences, browser tier section and rendering-policy links were absent. | Classification and existing executable recipe suites pass. |

Evidence lives in the existing self-ignored `.gsd/tdd-evidence/07-02/` directory. Each command exited 1 and
`gsd-tools check tdd-red-evidence` returned **RED_EVIDENCE_OK**, `target_test_failed`, JUnit format, no report errors.
Each RED commit precedes its GREEN commit. No additional post-GREEN refactor was needed.

## Decisions Made

- Used explicit finite table boundaries and source-line diagnostics within the existing guard. Read declared defaults directly, avoiding merged experimental/project state; retained the catalogue's independent tier snapshot.
- Kept compatibility policy categorical and linked exact reference owners, with no runtime registry redesign or new dependency.
- Reconciled stale handoff descriptions with current contracts: the old collapsed-accordion statement does not override the current first-open recipe, and historical four-location/88-key snapshots do not remove later additions.

## Deviations from Plan

None in product scope. All three tasks and automated verification commands were completed. The dispatched
sequential ownership split leaves planning state/roadmap/requirement updates to the orchestrator.

## Issues Encountered

- The finite parser initially treated a fenced Python comment as a section boundary and a template filter example as a table candidate. Restricting heading boundaries and excluding fenced examples resolved both within the planned reader implementation.
- The existing public-policy test rejected process jargon in newly added prose. The policy now uses developer-facing contract language, while historical review details remain in VALIDATION.
- Ruff caught a loop-variable shadow and formatting issues before successful commits. They were corrected with normal hooks enabled.

## Known Stubs

None introduced. The scan found only existing documentation uses of icon placeholders, missing-icon behavior and
an intentionally empty HTML class. No skipped tests, TODO/FIXME additions or unrun automated plan commands remain.

## Threat Review

T-07-03 is covered by whole-cell validation, duplicate detection and bidirectional mutation tests. T-07-04 retains
private producers, exact experimental exclusions, authorization limits and eight internal markers. T-07-05 is
covered by the full source-row audit and explicit historical evidence limits. No new runtime endpoint, auth path,
file-access behavior or trust-boundary schema was introduced.

## Next Plan Readiness

07-03 can extend the existing guard and template reference with the nine template contracts/existence checks.
07-04 owns full integration checks and external receipts. Human classification completeness remains a separate
review item; this plan supplies source-based accounting and does not infer that approval.

## Self-Check: PASSED

All eight changed/created artifacts exist, including this summary. All six task commits are ancestors of HEAD.
The persisted ledger measures six task commits; the final public documentation build and 649-test preservation
selection passed, and the working tree contained only this intended summary before metadata staging.
