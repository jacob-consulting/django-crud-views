---
phase: 07-theme-surface-stability-policy
plan: "01"
subsystem: api
tags: [icons, themes, stability, documentation, pytest]
requires:
  - phase: 06.66
    provides: Existing finite declaration parser and three-way policy/export/consumer guard
provides:
  - Public get_icon_renderer lookup retaining existing renderer resolution and caching
  - Canonical stable icon declarations collected with source locations by the existing guard
  - Public-consumer, lookup edge-case and cache-invalidation coverage
affects: [07-02, 07-03, 07-04, downstream-themes]
tech-stack:
  added: []
  patterns:
    - Explicit reference-section map reuses the existing finite declaration grammar
    - Existing resolver and cache supply the public lookup without validation or rendering
key-files:
  created:
    - .planning/phases/07-theme-surface-stability-policy/07-01-SUMMARY.md
  modified:
    - src/crud_views/lib/icons.py
    - tests/test1/test_icons_registry.py
    - tests/test1/test_stability_doc.py
    - docs/reference/icons.md
    - docs/development/stability.md
    - CHANGELOG.md
key-decisions:
  - Preserve the approved lookup-only runtime contract and reuse the existing parser and caches.
  - Keep parse_import_declarations and its existing callers compatible while collecting source-aware reference records.
requirements-completed: [STAB-01, STAB-02, STAB-03, STAB-04]
requirements-scope: Plan-local contributions only; global STAB completion and external acceptance remain with subsequent plans and the orchestrator.
actuals:
  tokens: 5551
  tasks: 2
  commits: 3
commits: 3
plan_head_before: 54c65ef3982e4ce0daf3436275119df9437b8627
plan_head_after: 7f69d5f92700aee327d318aa2576614bf3bcfa20
coverage:
  - id: D1
    description: Themes can resolve a registered semantic icon and retrieve the identical renderer without invoking it.
    requirement: STAB-04
    verification:
      - kind: integration
        ref: tests/test1/test_icons_registry.py#test_theme_consumer_resolves_registered_renderer_without_calling_it
        status: pass
    human_judgment: false
  - id: D2
    description: Canonical icon declarations participate in the existing import, export and consumer checks with bounded parsing and source diagnostics.
    requirement: STAB-03
    verification:
      - kind: integration
        ref: tests/test1/test_stability_doc.py#test_icon_reference_declarations_join_all_three_guard_directions
        status: pass
      - kind: unit
        ref: tests/test1/test_stability_doc.py#test_reference_guard_rejects_nonexistent_symbol_with_source_location
        status: pass
      - kind: unit
        ref: tests/test1/test_stability_doc.py#test_reference_guard_rejects_malformed_declarations
        status: pass
    human_judgment: false
  - id: D3
    description: Lookup identity, failure results, precedence, cache refresh and retained parsing behavior are tested and documented with an Added entry.
    requirement: STAB-04
    verification:
      - kind: unit
        ref: tests/test1/test_icons_registry.py
        status: pass
      - kind: other
        ref: PYTHONPATH="$PWD/src" "$CV_PHASE_PY" -m mkdocs build --strict --site-dir /tmp/cv-phase07-plan01-site
        status: pass
    human_judgment: false
duration: 7min
started: 2026-12-05T17:07:58Z
completed: 2026-12-05
status: complete
---

# Phase 07 Plan 01: Public icon renderer lookup Summary

**Themes can retrieve the existing renderer through public `get_icon_renderer`, with canonical icon declarations enforced by the existing three-way documentation guard.**

## Performance

- **Duration:** 7 min
- **Started:** 2026-12-05T17:07:58Z
- **Implementation verification completed:** 2026-12-05T17:14:49Z
- **Tasks:** 2
- **Files modified:** 6, plus this summary
- **Actual size:** 22,203 characters in the realized six-file diff, rounded up at chars/4 to 5,551 tokens. This is not a harness token count.
- **Measured commits:** 3 from the persisted plan ledger through `7f69d5f9`; the metadata commit follows this measurement.

## Accomplishments

- Added `get_icon_renderer(prefix: str) -> Callable | None` in the existing icon module. The only runtime addition is this five-line function, delegating to `_get_renderers().get(prefix)`.
- Added the exact eight stable icon declarations to the icon reference, a policy category link, and a public parser/lookup recipe. Existing rendering and parser paths remain unchanged.
- Extended the existing guard with an explicit reference-section map, shared finite block parsing, source-aware import errors, duplicate detection across sources, and the same combined collection for actual imports, exports and consumers.
- Covered direct/dotted/default-font identity, absent and unusable libraries, import exceptions, project precedence, registration/settings refresh and non-invocation. Invalid font-class configuration still returns the font callable. Published the addition under Unreleased / Added.

## Task Commits

1. **07-01-01: Resolve a documented theme icon through the public lookup and existing guard**
   - `c1bac731e99ba6e11e1bf8fe17c2141999b3eb02` — `test(07-01): cover public icon lookup and reference declarations` (RED)
   - `1c74eea25a3fbc4e714504d8e47f1526966c7e12` — `feat(07-01): expose icon renderer lookup with canonical declarations` (GREEN)
2. **07-01-02: Preserve lookup edge behavior and publish the addition**
   - `7f69d5f92700aee327d318aa2576614bf3bcfa20` — `test(07-01): cover renderer lookup edge cases and cache behavior`

All commits ran the root/branch guards and normal Ruff hooks. No tracked files were deleted. The pre-existing orchestrator changes to `.planning/STATE.md` and `.planning/state.json` were preserved and excluded from these commits.

## Verification and Provenance

All commands ran at `/home/alex/projects/workspaces/cv-phase-07/django-crud-views` on `gsd/phase-07`.
`CV_PHASE_PY=/home/alex/projects/alex/django-crud-views/.venv/bin/python` is the prepared interpreter:
Python **3.12.3**, Django **6.1.2**. The precondition and tracer rerun both verified that
`crud_views.__file__` resolves to this checkout's `src/crud_views/__init__.py` with `PYTHONPATH="$PWD/src"`.
No package was installed or upgraded.

| Check | Result | Source |
| --- | --- | --- |
| Provenance command from 07-01-01 | Passed; exact checkout source path and Django 6.1.2 | Before tests and at `1c74eea2` |
| `PYTHONPATH="$PWD/src" "$CV_PHASE_PY" -m pytest tests/test1/test_icons_registry.py tests/test1/test_stability_doc.py -n 2 -q` | 250 passed in 2.16s; required post-commit tracer rerun: 250 passed in 2.02s | `1c74eea2` |
| `PYTHONPATH="$PWD/src" "$CV_PHASE_PY" -m pytest tests/test1/test_icons_registry.py -q` | 86 passed in 0.21s before documentation edits; 86 passed in 0.18s afterward | Final task-2 source, committed as `7f69d5f9` |
| `PYTHONPATH="$PWD/src" "$CV_PHASE_PY" -m pytest tests/test1/test_icons_registry.py tests/test1/test_stability_doc.py tests/test1/test_bulk_docs.py tests/test1/test_link_access_docs.py tests/test1/test_experimental_navigation_inventory.py -n 2 -q` | 412 passed in 16.96s; no skips or warnings reported | `7f69d5f9` |
| `PYTHONPATH="$PWD/src" "$CV_PHASE_PY" -m mkdocs build --strict --site-dir /tmp/cv-phase07-plan01-site` | Passed in 1.52s | `7f69d5f9` |
| `"$CV_PHASE_PY" -m ruff check src/crud_views/lib/icons.py tests/test1/test_icons_registry.py tests/test1/test_stability_doc.py` and matching `ruff format --check` | Passed; 3 files already formatted | `7f69d5f9` |
| `git diff --check` | Passed | `7f69d5f9` |

The icon-only selection intentionally ran serially: it completes in roughly 0.2s, below worker startup cost.
The broader suites used two workers. These are local core/reference checks, not a full test matrix or downstream branch acceptance.

## TDD Gate Compliance

- **Task 1 RED:** The named theme-consumer and reference-collector tests executed and failed on their planned assertions: the public callable lookup and combined reference collector were absent. Registration and parsing had already executed successfully; there were no collection, setup or import errors. The captured JUnit report contains 2 tests, 2 assertion failures and 0 errors.
- **Machine evidence:** `.gsd/tdd-evidence/07-01/task1-red.json` and the unchanged `task1-red.xml` were kept in the self-ignored evidence directory. `gsd-tools check tdd-red-evidence` returned `RED_EVIDENCE_OK`, `target_test_failed`, `format: junit`, with no report errors. The observed command exit code was 1.
- **Semantic assessment:** Both failing assertions tested the intended absent functionality. RED commit `c1bac731` precedes GREEN commit `1c74eea2`.
- **Task 1 GREEN:** The full icon/reference/consumer path passed, then passed again at the mandatory tracer gate before expansion.
- **Task 2 test-first characterization:** Its new edge tests passed immediately. Inspection confirmed that the tracer already exposes the existing resolver/cache semantics, and the approved task explicitly requires no further runtime change. The tests were run before the task's documentation/changelog edits; no artificial failure or runtime alteration was introduced.
- **Refactor:** No separate post-GREEN refactor was needed.

## Files Created/Modified

- `src/crud_views/lib/icons.py` — public lookup using the existing resolved-renderer dictionary.
- `tests/test1/test_icons_registry.py` — isolated public-consumer, identity, failure, precedence, refresh and parser cases.
- `tests/test1/test_stability_doc.py` — bounded reference collection shared across all three existing guard directions, with malformed/unknown/duplicate/owner tests.
- `docs/reference/icons.md` — stable declarations, consumer recipe and lookup/cache limits.
- `docs/development/stability.md` — icon category and canonical-inventory link, preserving existing policies.
- `CHANGELOG.md` — one Added entry, preserving other waves' entries.
- `07-01-SUMMARY.md` — execution and evidence record.

## Decisions Made

Followed D-01/D-02/D-03/D-05: one public primitive, no new export layer/cache/validation API, names declared once in the reference, existing finite grammar and static consumer discovery retained. Reference collection keeps the old policy-parser triples compatible and attaches source paths only in the combined collection.

## Deviations from Plan

No product or scope deviations. Task 2's immediate GREEN was investigated and retained as characterization of the existing resolver behavior explicitly required by the plan. The tracer supplied the runtime RED/GREEN sequence.

## Issues Encountered

The initial RED commit attempt correctly failed Ruff because two tests directly named the not-yet-defined import assertion helper. The RED tests temporarily used a dynamic reference after their explicit failing collector assertion; hooks then passed. The GREEN implementation replaced those references with normal calls. Hooks were never bypassed.

No unresolved defects, skipped checks, new stubs, authentication gates or additional threat surfaces were introduced. The stub scan matched only existing prose about format placeholders and unavailable icons, plus intentional test/cache empty values; none represent unfinished functionality.

## User Setup Required

None.

## Next Phase Readiness

Ready for 07-02 to extend the finite reference map and category policy. `PENDING_PHASE_07` is deliberately retained until that plan supplies all remaining declarations; no exception was broadened. Tutorial and marked settings-fixture exceptions remain unchanged.

Global STAB checkboxes, STATE and ROADMAP updates remain orchestrator-owned. STAB requirement IDs above identify this plan's contribution only. The remaining category/registry/template work, Tabler/CoreUI follow-up branches, issue disposition and external acceptance remain with later plans; this summary makes no AC-03 downstream acceptance claim.

## Self-Check: PASSED

- All six modified files and this summary exist in the pinned workspace.
- All three listed commits are reachable from the current branch; GSD evaluation-scope resolves the same three plan commits.
- The persisted plan ledger measures exactly 3 commits before metadata close-out.
- Both task acceptance criteria and plan verification passed with the evidence and limitations above.
