---
phase: 08-cut-1-0-0rc1-and-launch-it-with-the-themes-extensions-and-th
plan: "01"
subsystem: testing
tags: [changelog, pytest, release, tdd]
requires:
  - phase: "06.60–07.2"
    provides: Merged rc1 waves 1–3 implementation and documentation contracts
provides:
  - A shared first-release parser preserving supplied text and empty sections
  - All 21 named release lookups migrated across twelve existing test modules
  - Parser boundaries and real-validator renamed-release mutation coverage
affects: [08-03, release-readiness]
tech-stack:
  added: []
  patterns: [Test-local literal level-two release selection with optional supplied text]
key-files:
  created:
    - tests/test1/changelog.py
    - tests/test1/test_changelog.py
  modified:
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
key-decisions:
  - Preserve exact supplied release bodies, including empty sections, whitespace, Unicode and CRLF.
  - Pass the caller's changelog into the shared selector before retaining the existing Breaking subsection parser.
requirements-completed: [AC-01]
coverage:
  - id: D1
    description: First literal release selection preserves boundaries and supplied-input validation
    requirement: AC-01
    verification:
      - kind: unit
        ref: tests/test1/test_changelog.py
        status: pass
      - kind: integration
        ref: tests/test1/test_check_ids.py#test_alias_migration_accepts_renamed_release_and_rejects_mutation
        status: pass
    human_judgment: false
  - id: D2
    description: Every named release lookup migrated while existing assertions and label-mode behavior remain
    requirement: AC-01
    verification:
      - kind: integration
        ref: Three planned pytest selections, 515 passed with no skips
        status: pass
      - kind: other
        ref: Semantic heading audit, unchanged label-mode diff, and assertion/decorator AST comparison
        status: pass
    human_judgment: false
actuals:
  tokens: 6077
  tasks: 3
  commits: 4
plan_head_before: 20e450ef54c27b63e38a6bd4f5cc66b40cec4b8e
plan_head_after: 2184b788658014ff5286f1e73dad1106bf4c98db
duration: 5min
completed: 2026-12-07
status: complete
---

# Phase 08 Plan 01: Release-independent changelog tests Summary

**One shared literal first-release parser now serves 21 existing lookups while preserving mutated-input rejection and every existing content assertion.**

## Performance

- Started: 2026-12-07T16:29:47Z
- Completed: 2026-12-07T16:34:49Z
- Tasks: 3/3
- Files: 14 test/helper files; this summary is the separate metadata artifact.
- Actual tokens: ceiling of 24,306 realized test-diff characters / 4 = 6,077.
- Actual commits: `git rev-list --count 20e450ef54c27b63e38a6bd4f5cc66b40cec4b8e..2184b788658014ff5286f1e73dad1106bf4c98db` returned 4. The summary commit is outside this measured source range.

## Accomplishments

- `current_release_section(text: str | None = None) -> str` reads the repository changelog as UTF-8 only for omitted/None input. It selects the first literal `## ` heading, returns the body unchanged through the next literal heading or EOF, and raises a clear `ValueError` when no heading exists.
- Seventeen parser cases cover renamed/Unicode headings and bodies, nested headings, exact heading prefixes, empty first sections, missing headings, no final newline, CRLF preservation, the default repository read and supplied-input isolation.
- The real check-ID validator accepts a renamed supplied release and rejects its changed System check identifiers entry. All seven original parametrized migration negative controls remain intact.
- Existing nested subsection helpers, links and assertions are preserved; the real changelog, version files, production code and label-mode test are unchanged.

## Task Commits

1. **Task 1: Carry supplied release text through the shared parser and real validators**
   - `7d6425d2` — `test(08-01): cover renamed releases and parser boundaries` (RED)
   - `462b784c` — `feat(08-01): select current release through shared parser` (GREEN)
2. **Task 2: Migrate access, ancestry, deletion and experimental release checks**
   - `4397ce51` — `test(08-01): migrate access and migration release checks`
3. **Task 3: Complete caller migration and audit intentional heading text**
   - `2184b788` — `test(08-01): finish release selector migration`

The summary is committed separately with `docs(08-01): complete release-independent changelog tests plan`. All task commits ran normal Ruff check/format hooks and contained no file deletions.

## Verification

Environment: Python 3.12.3, Django 6.1.2. Every pytest command used `PYTHONPATH=src` in `/home/alex/projects/workspaces/cv-phase-08/django-crud-views`; observed `crud_views.__file__` points into that worktree's `src/crud_views/__init__.py`. The orchestrator supplied verified ancestry for all thirteen wave 1–3 prerequisite merge commits at the starting base.

```bash
PYTHONPATH=src .venv/bin/python -m pytest tests/test1/test_changelog.py tests/test1/test_bulk_docs.py tests/test1/test_check_ids.py -n 4 -q
```

Task 1: **144 passed in 6.86s**. Required post-commit tracer feedback recheck: **144 passed in 7.69s** at `462b784c`, before expansion.

```bash
PYTHONPATH=src .venv/bin/python -m pytest tests/test1/test_access_trace_docs.py tests/test1/test_ancestor_docs.py tests/test1/test_delete_migration_docs.py tests/test1/test_experimental_navigation_docs.py tests/test1/test_link_access_docs.py -n 4 -q
```

Task 2: **261 passed in 14.50s**, committed unchanged in `4397ce51`.

```bash
PYTHONPATH=src .venv/bin/python -m pytest tests/test1/test_manage_command_docs.py tests/test1/test_manage_docs.py tests/test1/test_pagination_docs.py tests/test1/test_presentation_migration_docs.py tests/test1/test_theme_adoption_docs.py tests/test1/test_label_mode_docs.py -n 4 -q
```

Task 3: **110 passed in 4.11s**, committed unchanged in `2184b788`.

The three disjoint planned selections total **515 passed, zero skipped**; the repeated 144-case tracer run is additional verification. `ruff check` and `ruff format --check` passed for all fourteen changed Python files. `git diff --check` passed. No full core, example, downstream or post-cut release suite is claimed here; those belong to 08-03.

## TDD Gate Compliance

- **RED:** Ran `PYTHONPATH=src .venv/bin/python -m pytest tests/test1/test_check_ids.py::test_alias_migration_accepts_renamed_release_and_rejects_mutation -q --junitxml=.gsd/tdd-evidence/08-01/red.xml` before adding the parser or wiring callers. Result: **1 failed in 0.22s**, exit 1.
- **Semantic assessment:** The real validator executed and returned three `Missing alias Breaking clause` problems for a correctly renamed first release, failing the planned `== []` assertion. This was an intended behavior failure, with no collection, import, setup or fixture failure. The single regression ran serially because worker startup would exceed its execution time.
- The unchanged JUnit report and actual command/exit/output record are locally retained under self-ignored `.gsd/tdd-evidence/08-01/`. `gsd-tools.cjs check tdd-red-evidence .gsd/tdd-evidence/08-01/red.json --raw` returned **RED_EVIDENCE_OK**, `target_test_failed`, before GREEN.
- **GREEN:** The minimal test-only parser and supplied-text wiring made all 144 tracer cases pass. RED commit `7d6425d2` precedes GREEN commit `462b784c`.
- **REFACTOR:** None needed. No TDD violations.

## Caller Audit

Both the initial and final inventories were checked against tracked tests, including bare heading arguments.

| Existing module under `tests/test1/` | Migrated lookups |
|---|---:|
| `test_access_trace_docs.py` | 2 |
| `test_ancestor_docs.py` | 2 |
| `test_bulk_docs.py` | 3 |
| `test_check_ids.py` | 1 |
| `test_delete_migration_docs.py` | 1 |
| `test_experimental_navigation_docs.py` | 1 |
| `test_link_access_docs.py` | 4 |
| `test_manage_command_docs.py` | 1 |
| `test_manage_docs.py` | 2 |
| `test_pagination_docs.py` | 1 |
| `test_presentation_migration_docs.py` | 1 |
| `test_theme_adoption_docs.py` | 2 |
| **Total** | **21** |

`git grep -n Unreleased -- tests` now finds exactly two intentional lines in unchanged `test_label_mode_docs.py`: line 413 explains the synthetic rename; line 415 constructs `"## Unreleased\n\n## 1.0.0\n"` in memory. Neither is a named section lookup. `git diff 20e450ef -- tests/test1/test_label_mode_docs.py` is empty. No additional integration caller was found.

An AST comparison against `20e450ef` verified that all existing top-level functions remain, including **205 existing test functions**. The **1,185 existing assertions** and every existing function decorator are structurally identical, preserving parametrization and skip behavior. Only outer release selection and resulting unused imports changed in existing function bodies; the real-validator regression is additive.

## Decisions Made

Followed D-01/D-02: keep literal first-section semantics and preserve supplied text. Retained all existing subsection parsing and the label-mode content-based historical contract. No production API or release-policy decision was added.

## Deviations from Plan

None. The extra RED commit follows the tracer's required TDD sequence.

## Issues Encountered

None. No authentication gate, dependency installation, skipped verification or deferred defect. Stub scan found no new stubs; the existing `not available` regex in `test_link_access_docs.py` rejects obsolete documentation and is an assertion input. No new security surface beyond the plan's fixed repository read and supplied-text boundary.

## User Setup Required

None.

## Next Phase Readiness

08-01's release-independent selector scope is complete. AC-01's full post-cut acceptance remains assigned to 08-03; the frontmatter requirement entry records this plan's contribution, not completion of the shared phase requirement. The actual changelog cut and version bump have not run.

Shared STATE.md, ROADMAP.md, REQUIREMENTS.md and state.json remain owned by the orchestrator and were not modified by this executor, following the dispatched single-writer contract. The orchestrator can record 08-01 completion after this summary commit.

## Self-Check: PASSED

Both created Python files and this summary exist. All four recorded task commits are ancestors of HEAD; the evaluation-scope resolver independently identifies the same four commits. All task verification commands passed, the caller/assertion audit is complete, and the final whitespace check passed.

## Review Correction — CR-01 (2026-12-07)

The independent review found that Task 1's new regression renamed every first heading to a fixed dated rc1 heading. Once the real release used that same heading, its changed-input assertion failed before reaching the migration validator. The test now appends a synthetic suffix to the matched heading, making the input distinct for every release while retaining all validator and mutation-rejection assertions.

Added a two-case control that calls the actual regression function with the existing changelog and an in-memory `## 1.0.0rc1 — 2026-12-07` heading. Before the fix, the rc1 case failed at the intended changed-input assertion: **1 failed, 1 passed in 0.26s**, exit 1. After the fix, `PYTHONPATH=src .venv/bin/python -m pytest tests/test1/test_changelog.py tests/test1/test_check_ids.py -n4 -q` passed **74 tests in 2.80s**. RED and GREEN logs/JUnit are retained under `.gsd/tdd-evidence/08-01/review-cr01-{red,green}.{log,xml}`.

Correction scope is limited to `tests/test1/test_check_ids.py` and this appended evidence. No changelog, parser, production code, existing Task labels or shared planning state changed. The original task metrics above describe the original execution; this review correction is an additional atomic follow-up. The independent review artifact remains unchanged for recheck.
