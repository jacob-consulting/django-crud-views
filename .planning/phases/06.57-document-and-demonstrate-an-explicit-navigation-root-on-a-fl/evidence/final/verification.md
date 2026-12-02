# Phase 06.57 final execution gates

Run on 2026-12-02, Python 3.12 / Django 6.0 existing nox environments, no dependency installation. Machine receipts alongside this file record exact commands, environments, durations and exit codes.

| Check | Result |
| --- | --- |
| Python compilation of changed Python implementation/test files | Passed |
| Core regression: `tests/test1 tests/browser/test_theme_adoption_sources.py -n 6 -q` | 21,221 passed in 432.56s; process exit 0 |
| Example regression: 33 prior-verification test modules, four workers | 879 passed, 350 subtests passed in 137.62s; process exit 0 |
| Localization-fix focused verification | 52 passed in 10.57s; all 460 existing messages/flags/obsolete states preserved, compiled PO/MO parity |
| Question-only spacing-fix focused verification | Eight flat/question-only/comparison tests passed in 2.45s |
| Scoped committed product whitespace | Passed |
| Schema drift gate | No schema drift, block false |
| UI safety gate | block false, no UI-SPEC; browser audit supplies explicit visual evidence |
| Codebase drift gate | Advisory only, 12 changed product paths; refresh after future ship per project instructions |
| Deep code review plus localization follow-up | 12 files, zero critical/warning/info/necessity findings |
| Validation / security | Four tasks covered; eight unique authored threats closed, zero open |

## Corrections and evidence scope

The initial explicit-file core invocation loaded nested ObjectDetail conftest before Django configuration and exited at collection (4). It ran no product tests. The corrected invocation uses the normal `tests/test1` directory lifecycle plus the referenced hermetic browser-source test. This covers all 328 core paths collected from prior verification reports. Its final exit is zero; initial collection receipts are retained separately.

The first example run passed 878 tests/350 subtests but failed `test_navigation_demo_catalog_entries` because template/views edits shifted PO source locations. Commit `7019f6a1` updates actual source references, adds German translations for the two new comparison messages and regenerates MO. The existing catalogue guard now covers both messages. A draft synchronization matched overly broad substrings; it was discarded before commit and replaced by bounded existing occurrences/Python translation calls. All 460 prior message values/flags/obsolete states were preserved. Independent follow-up review verified 40 changed references and PO/MO parity. Final example rerun passes all 879. Six existing unordered Campaign pagination warnings remain unrelated.

Commit `294cc8be` adds unconditional top spacing to the compatibility note for question-only detail. No new runtime abstraction, package API, model, migration or dependency changed. These two bounded corrections supplement the executor summaries; no skipped automated check remains.

Core regression was already running when the catalogue-only correction landed; it covers the unchanged core/package source. The final example rerun covers the corrected locale artifacts. The earlier 585 experimental contract and 63 docs/identity passes are subsets of core coverage; the earlier 199 demo/catalogue passes are subsets of example coverage, not additional unique test totals.

## Human acceptance

UI audit inspected four authorized nested/flat captures and two question-only desktop/narrow renders. Its pre-spacing-fix score is 17/24, with zero blockers. Five inherited/nonblocking recommendations remain deferred; the new question-only spacing warning is fixed. Human judgment of layout and recipe clarity remains pending. No human acceptance, phase completion, ship, push, merge or issue closure is claimed.

Parent phase 06 UAT already has complete status and no gaps; this issue-driven inserted phase changes no parent UAT/debug artifact. Both plans are summarized and reachable on the phase branch. Task commit references were normalized to the GSD parser's canonical bold-task shape; final scope resolves without the earlier no-task-row degradation.
