---
phase: 07-theme-surface-stability-policy
plan: "03"
subsystem: documentation
tags: [themes, templates, stability, django, pytest]
requires:
  - phase: 07-02
    provides: Canonical theme policy and finite reference inventory readers
provides:
  - Nine exact stable template context contracts with producer-specific limits
  - Real tag, table, filter and card-list render coverage
  - Independent nine-name reference and stock-file existence guard
affects: [07-04, theme-authors, extension-authors]
tech-stack:
  added: []
  patterns:
    - Existing locmem loader fixtures expose inputs through real producers
    - Finite reference table validation precedes exact set and direct stock-file checks
key-files:
  created:
    - .planning/phases/07-theme-surface-stability-policy/07-03-SUMMARY.md
  modified:
    - docs/reference/templates.md
    - tests/test1/test_base_template_docs.py
    - tests/test1/test_stability_doc.py
key-decisions:
  - Preserve distinct alert, card and breadcrumb context boundaries without promoting private producers.
  - Optional filter helpers belong to the producer contract; stock crispy fields require a compatible helper, while native theme overrides support helper-free forms.
  - Verify each stock file directly even when a loader override resolves successfully.
requirements-completed: [STAB-01, STAB-02, STAB-03]
requirements-scope: Plan contributions only; integrated acceptance, global requirement completion and external delivery remain with 07-04 and the orchestrator.
actuals:
  tokens: 8596
  tasks: 2
  commits: 5
commits: 5
plan_head_before: c650a1d19a0ce90ae51114b4e3dd7160312d6314
plan_head_after: 81b4c6d82608a11ada9190dc51025758a1bf87e1
coverage:
  - id: D1
    description: All nine template filenames have documented actual inputs, optionality and compatibility limits.
    requirement: STAB-01
    verification:
      - kind: integration
        ref: tests/test1/test_base_template_docs.py#test_stable_template_context_is_documented
        status: pass
      - kind: other
        ref: Strict MkDocs build and ten built section anchors
        status: pass
    human_judgment: false
  - id: D2
    description: Real producers preserve escaping, request processors, CSRF, isolated breadcrumb data, native GET filters and pagination.
    requirement: STAB-02
    verification:
      - kind: integration
        ref: tests/test1/test_base_template_docs.py
        status: pass
      - kind: integration
        ref: tests/test1/test_theme_adoption_docs.py
        status: pass
    human_judgment: false
  - id: D3
    description: Every approved reference row and stock file is required independently of loader overrides.
    requirement: STAB-03
    verification:
      - kind: unit
        ref: tests/test1/test_stability_doc.py#test_stable_template_inventory_rejects_missing_stock_even_with_loader_override
        status: pass
      - kind: unit
        ref: tests/test1/test_stability_doc.py#test_stable_template_inventory_rejects_each_missing_reference_row
        status: pass
      - kind: unit
        ref: tests/test1/test_stability_doc.py#test_stable_template_inventory_rejects_malformed_reference_rows
        status: pass
    human_judgment: false
duration: 11min
started: 2026-12-05T17:39:04Z
completed: 2026-12-05
status: complete
---

# Phase 07 Plan 03: Stable template contexts Summary

**Nine stable template contexts are documented and rendered through their real producers, with independent stock-file checks that reject missing files even behind working overrides.**

## Performance

- **Duration:** 11 min
- **Started:** 2026-12-05T17:39:04Z
- **Final source verification:** 2026-12-05T17:49:33Z
- **Tasks:** 2
- **Files modified:** 3, plus this summary
- **Actual size:** 34,383 characters in the realized three-file diff; ceil(chars/4) is 8,596 tokens, not a harness token count.
- **Measured commits:** 5 from the persisted plan ledger through `81b4c6d8`; the summary metadata commit follows this measurement.

## Accomplishments

- Added a bounded, exact nine-row template inventory and focused input/optionality/limit sections. Existing site/CRUD layout recipes, heading recipes, navbar context and bulk contracts remain intact.
- Proved empty-context modal IDs, inherited form-frame body output, all alert mapping fields, caller-context restoration and hostile literal escaping through the real alert tag. Proved real card object/view/request inputs, configured user context processing, CSRF tokens and absence of arbitrary caller keys. Breadcrumb tests cover empty, linked, title-only, final-current and isolated override contexts.
- Rendered real django-tables2 objects with conditional footer/pagination/empty state and query-preserving links. Real authenticated filter requests exercise pinned, expanded and collapsed states, helpers and helper-free overrides, independent native GET ownership and inherited inputs. Real card-list requests cover empty and paginated lists, pagination query retention and override inputs.
- Extended the existing finite inventory reader with an independently declared nine-name set. Every name has a missing-row and masked-missing-stock-file mutation. Additional mutations reject duplicates, unknown rows, unquoted/partial names, missing cells, empty tables and duplicate sections; reordered rows and the separate navbar inventory remain valid.

## Task Commits

**Task 1:** `089f0970` (RED), `0eafc0d9` (GREEN).

**Task 2:** `578c1424` (RED), `bdc52087` (GREEN), `81b4c6d8` (boundary assertion).

| Task | Name | Commit | Files |
| --- | --- | --- | --- |
| 07-03-01 | RED: first five fragment context contracts | `089f0970` | `tests/test1/test_base_template_docs.py` |
| 07-03-01 | GREEN: documented fragment inputs and boundaries | `0eafc0d9` | `docs/reference/templates.md` |
| 07-03-02 | RED: complete contexts and stock inventory | `578c1424` | Both modified test modules |
| 07-03-02 | GREEN: nine-name guard, mutations and remaining contexts | `bdc52087` | Template reference; stability guard |
| 07-03-02 | Final boundary check: missing filter helper | `81b4c6d8` | Template reference; base-template tests |

All commits used the supplied root pin, protected-branch assertion and normal Ruff hooks. No tracked files
were deleted. This was sequential execution in the orchestrator's existing phase worktree. STATE, state.json,
ROADMAP and global requirement status were left to the orchestrator as dispatched.

## Verification and Provenance

Commands ran in `/home/alex/projects/workspaces/cv-phase-07/django-crud-views` on `gsd/phase-07`.
The prepared interpreter was `CV_PHASE_PY=/home/alex/projects/alex/django-crud-views/.venv/bin/python`,
Python **3.12.3**, Django **6.1.2**. Before work and again during final verification,
`PYTHONPATH="$PWD/src"` resolved `crud_views.__file__` to this worktree's `src/crud_views/__init__.py`.
No dependency was installed or upgraded, and no runtime source or stock template changed.

All pytest commands below use `PYTHONPATH="$PWD/src" "$CV_PHASE_PY" -m pytest`:

| Selection / command tail | Result |
| --- | --- |
| Baseline: `tests/test1/test_base_template_docs.py tests/test1/test_bulk_docs.py -n 2 -q` | 79 passed in 9.43s |
| Task 1: same required selection after changes | **93 passed in 11.27s** |
| Task 2: `tests/test1/test_base_template_docs.py tests/test1/test_stability_doc.py tests/test1/test_theme_adoption_docs.py -n 2 -q` | 436 passed in 6.87s; after the explicit missing-helper boundary assertion, **436 passed in 6.44s** |
| Final preservation: bulk docs, link-access docs, experimental inventory, conditional/presentation/theme-adoption docs, base-template docs, stability guard, tag catalogue and icon registry, `-n 4 -q` | Final task revision `81b4c6d8`: **706 passed in 16.08s**, no skips or warnings reported |
| `PYTHONPATH="$PWD/src" "$CV_PHASE_PY" -m mkdocs build --strict --site-dir /tmp/cv-07-03-docs` | Final revision passed in **1.57s** |
| Built template-reference anchor check | All ten new section anchors resolve |
| `"$CV_PHASE_PY" -m ruff check tests/test1/test_base_template_docs.py tests/test1/test_stability_doc.py` and matching `ruff format --check` | Passed; two files formatted |
| `git diff --check` and runtime source diff from plan base | Passed; no runtime source changes |

The small first RED selection ran serially to avoid worker startup overhead. All required and broad
verification selections used two or four workers. These are local contract and preservation results;
no full repository/Django matrix, fresh browser/assistive-technology acceptance or universal theme
certification is claimed. Integrated and external acceptance remain assigned to 07-04.

## TDD Gate Compliance

| Task | RED evidence | Semantic assessment | GREEN |
| --- | --- | --- | --- |
| 07-03-01 | `task1-red.json` / XML: 5 failed, 16 passed, 0 errors | Five contract assertions reached the missing documentation section; all real-render checks passed. | Added documentation; required 93-test selection passes. |
| 07-03-02 | `task2-red.json` / XML: 5 failed, 16 passed, 0 errors | Four missing contract headings and the missing independent stock/reference checker failed their intended assertions. | Added remaining docs/guard and negative mutations; required 436-test selection passes. |

Both actual commands exited 1. GSD returned **RED_EVIDENCE_OK**, `target_test_failed`, JUnit format, no report
errors; report timestamps were verified. Evidence is in the existing self-ignored `.gsd/tdd-evidence/07-03/`.
The unchanged runtime behavior was characterized before documentation, without artificial runtime failures.
Each RED commit precedes its GREEN result. Commit types describe this documentation/test-only plan; no new
runtime feature or separate post-GREEN refactor was introduced.

## Decisions Made

- Preserved each producer's actual context boundary. No private alert/group constructors, bulk fields,
  permission helpers or caller keys became public through template documentation.
- Clarified optional filter-helper scope from source and direct rendering: the mixin can supply no helper,
  but the stock explicit crispy call then emits no fields inside its GET wrapper. A native theme override
  renders helper-free fields. Both cases are tested; the stock path with its configured non-wrapping GET
  helper remains unchanged. This follows the plan's requirement to document actual optionality and limits.
- Reused the existing bounded table reader. Exact approved-set equality precedes direct `is_file()` checks;
  mutation tests use temporary stock roots and locmem overrides, never deletions from the real source tree.

## Deviations from Plan

No product or scope deviations. The filter-helper clarification records an existing supported limit rather
than expanding the stock runtime contract. All task verification commands ran; planning state and global
requirement updates remain orchestrator-owned under the dispatch's single-writer rule.

## Issues Encountered

- The initial card RequestFactory setup lacked URL resolution. Adding the real route's `resolver_match`
  fixed the fixture before clean RED evidence was recorded; this was not a runtime defect.
- A direct helper-absence probe initially expected crispy to raise. Installed crispy catches its missing
  variable and emits no fields instead; observed output informed the final documentation and assertion.
- Ruff caught one overlong probe line, corrected before committing. Hooks were never bypassed.

The optional-helper and upstream-table APIs were checked against installed source and the official
[crispy tag documentation](https://django-crispy-forms.readthedocs.io/en/latest/crispy_tag_forms.html#fundamentals)
and [django-tables2 reference](https://django-tables2.readthedocs.io/en/latest/pages/api-reference.html).
Context7 MCP/CLI was unavailable; no tool installation was attempted.

## Known Stubs

None introduced. No TODO/FIXME, skipped test or unrun automated verification remains. Empty values in these
tests deliberately exercise supported empty contexts, lists and isolated caller data.

## Threat Review

T-07-06 is covered by hostile alert text/items and caller-body renders. T-07-07 is covered by real card
request processors/CSRF and independent filter GET forms, with existing helper ownership tests preserved.
T-07-08 is covered by all nine masked missing-file mutations and exact reference checks. No new runtime
endpoint, authentication path, file-access behavior or trust-boundary schema was introduced.

## Next Plan Readiness

07-04 can perform integrated phase verification and external handoffs. This plan contributes AC-02's
nine-template reference and AC-01's missing-stock-template rejection; it does not mark global STAB
requirements, downstream branches, issue disposition or human acceptance complete.

## Self-Check: PASSED

All three modified artifacts and this summary exist. All five task commits are ancestors of HEAD, and
the persisted ledger measures exactly five commits before metadata close-out. The final required and
preservation selections, strict documentation build, built anchors, lint/format and whitespace checks
passed. The working tree contained only this intended summary before metadata staging.
