---
phase: "07"
slug: "theme-surface-stability-policy"
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-12-05"
---

# Phase 07 — Validation Strategy

> Validation contract for execution. Research baselines are evidence of available infrastructure,
> not acceptance of changes that have not been implemented.

## Test Infrastructure

| Property | Value |
|----------|-------|
| Framework | Existing pytest 9.2.0, pytest-django, pytest-xdist 3.8.0; MkDocs; existing JavaScript tooling |
| Configuration | `pyproject.toml`, `tests/test1/conftest.py`, `mkdocs.yml`, `package.json` |
| Verified interpreter | `/home/alex/projects/alex/django-crud-views/.venv/bin/python` |
| Source binding | `PYTHONPATH="$PWD/src"`, running from this worktree root; pytest retains root import discovery |
| Quick baseline | 243 focused tests passed with two workers in 2.51 seconds during research |
| Documentation baseline | Strict MkDocs build passed in 1.59 seconds during research |

Set `CV_PHASE_PY` to the verified interpreter and confirm imported `crud_views.__file__`
resolves to this worktree's `src/crud_views/__init__.py`. If the interpreter moves, select an available
prepared interpreter and recheck provenance; do not silently test an installed copy from another checkout.

Quick command:

```bash
PYTHONPATH="$PWD/src" "${CV_PHASE_PY:?Select the verified test interpreter}" -m pytest tests/test1/test_stability_doc.py tests/test1/test_template_tag_catalogue.py tests/test1/test_icons_registry.py -n 2 -q
```

Broad core command:

```bash
PYTHONPATH="$PWD/src" "${CV_PHASE_PY:?Select the verified test interpreter}" -m pytest tests -n 4
```

Documentation command:

```bash
PYTHONPATH="$PWD/src" "${CV_PHASE_PY:?Select the verified test interpreter}" -m mkdocs build --strict --site-dir "${TMPDIR:-/tmp}/cv-0668-docs"
```

## Sampling Rate

- After each implementation task: run its focused behavior or documentation guard tests.
- After integrating policy/reference/guard changes: run the preservation selection from RESEARCH.md
  and strict documentation build.
- Before phase acceptance: run the appropriate broad repository checks and collect the external receipts.
  Broad pytest uses multiple workers. Tiny icon-only selections may run serially to avoid worker startup.
- Target feedback latency for focused checks: under 30 seconds; retain actual measured results.
- Do not repeat unchanged broad suites without a new change, failure or unresolved concern.

## Per-Task Verification Map

Final task mapping below is a plan, not an execution result. Each PLAN has the full command followed by an observable `fails_when`. Existing test files supply the harness; named new behavior/mutation cases must first fail and then pass during their owning task.

| Task | Wave | Coverage / requirements | Verification | Threat Ref | Status |
|---|---|---|---|---|---|
| 07-01-01 | 1 | Consumer registration→parsing→lookup plus canonical declaration; STAB-01/02/03/04, D-01/02/03/05 | Import-origin probe; icon + stability suites, two workers; identical callable/no invocation and rejected nonexistent import | T-07-01, T-07-02 | Pending |
| 07-01-02 | 1 | Lookup failure/cache/precedence cases and Added entry; STAB-04, D-03 | Existing icon suite, serial because tiny; identity/None/cache semantics and retained parser cases | T-07-01 | Pending |
| 07-02-01 | 2 | Canonical declarations, tiers, prefix rule, pending exemption removal, theme reliance link; STAB-01/02/03/06, D-02/04/05 | Stability + bulk docs + link docs + experimental inventory, two workers | T-07-02, T-07-04 | Pending |
| 07-02-02 | 2 | Exact icon/class/workflow/leaf/location/live-tag equality; STAB-03, D-05 | Stability + catalogue, two workers; missing/stale/untiered/malformed/duplicate mutations and valid controls | T-07-03 | Pending |
| 07-02-03 | 2 | CSS/browser tiers and every earlier handoff disposition; STAB-01/02, D-01/07/08 | Stability + conditional/presentation/theme-adoption docs + experimental inventory, two workers; source-row review | T-07-04, T-07-05 | Pending |
| 07-03-01 | 3 | Five real template context contracts; STAB-01/02, AC-02 | Base-template + bulk docs, two workers; real escaping/request/CSRF/breadcrumb/frame/shell behavior | T-07-06, T-07-07 | Pending |
| 07-03-02 | 3 | Four remaining contexts, exact nine names and direct stock existence; STAB-01/02/03, AC-01/02 | Base-template + stability + theme-adoption docs, two workers; masked missing-stock-file and reference-row mutations | T-07-07, T-07-08 | Pending |
| 07-04-01 | 4 | D-06 wording/07.2 ownership; complete local regression/strict docs/Ruff; all five core requirements | Full pytest with four workers, strict MkDocs, changed-file Ruff; requirement diff review | T-07-03 through T-07-08 | Pending |
| 07-04-02 | 4 | Concrete companion patches, scans/checks and prepared issue coverage; STAB-04/06, AC-03/05 | Actual companion commands and exact no-match scans; source-bound JSON/patch completeness check | T-07-09 | Pending |
| 07-04-03 | 4 | Maintainer-owned external delivery; STAB-04/06, AC-03/05 | Blocking human-action checkpoint; published-state read-back and automated receipt assertions | T-07-09, T-07-10 | Pending |

T-07-SC is reserved in every plan: no installation/upgrade is planned. ASVS level 1; high findings block. A missing downstream runtime is an explicit evidence blocker, not permission for an unreviewed install.

The dependency chain is 07-01 → 07-02 → 07-03 → 07-04. Policy/guard files overlap in the first three plans; VALIDATION and release integration are shared with the last. Same-wave ownership does not overlap. The leading 07-01-01 task proves the production path before expansion. No separate framework scaffold is needed.

Focused preservation command (run if equivalent final-source evidence is not already current):

```bash
PYTHONPATH="$PWD/src" "${CV_PHASE_PY:?Select the verified test interpreter}" -m pytest tests/test1/test_bulk_docs.py tests/test1/test_link_access_docs.py tests/test1/test_experimental_navigation_inventory.py tests/test1/test_conditional_migration_docs.py tests/test1/test_presentation_migration_docs.py tests/test1/test_theme_adoption_docs.py tests/test1/test_base_template_docs.py tests/test1/test_stability_doc.py tests/test1/test_template_tag_catalogue.py tests/test1/test_icons_registry.py -n 4 -q
```

Failure means a retained policy/recipe/helper/catalogue assertion fails. Broad/strict commands inherit the already working 06.68 invocation; the historical docs output directory is intentionally reused, not a phase-acceptance claim. The actual source provenance probe in 07-01 is mandatory before tests.

## Test-First Coverage Within the Owning Tasks

- 07-01-01: failing public consumer/import test; 07-01-02: isolated lookup edge tests.
- 07-02-01: finite reference declaration tests; 07-02-02: section-bounded registry readers with missing/stale/untiered/malformed/duplicate mutations.
- 07-02-03: D-07/D-08 category assertions and complete earlier-handoff disposition review.
- 07-03-01/02: real context render tests, independent nine-name inventory and masked missing-stock-file mutation.
- The existing suites are runnable infrastructure; all new cases are pending execution, not previously passing tests.
- No test framework installation or new browser harness is needed for this bounded phase.

## External and Manual Verifications

| Behavior | Requirement | Why external/manual | Evidence required |
|----------|-------------|---------------------|-------------------|
| Both companion follow-up branches stop importing `_get_renderers` / `_icon_str` | STAB-04 / AC-03 | Those branches are outside this core worktree and require maintainer-owned delivery | Record branch/commit identity, scan `src`, and relevant downstream checks against the intended core revision |
| Theme portion of issue #89 is closed with evidence | STAB-06 / AC-05 | GitHub disposition is an external delivery action | Prepare the concrete coverage result; record actual approved/published disposition rather than inferring it from core tests |
| Complete earlier handoff classification preserves the agreed boundary | STAB-01, D-01/D-07/D-08 | Documentation completeness needs a source-based review in addition to finite registry tests | Account for every handoff row and distinguish supported data from private producers |

Follow-up preparation belongs before any required external approval. Do not mark the entire phase accepted
while required companion or issue evidence is missing. Do not fabricate downstream or full-matrix results.

## Multi-Source Coverage Audit

`COVERED` means assigned to a concrete plan/task, never executed or accepted. Approved CONTEXT D-06 supersedes the older requirement wording. No required source item is intentionally omitted.

| Source | ID / feature | Plan / task | Status |
|---|---|---|---|
| GOAL | Authors know supported names; undocumented/nonexistent names cannot ship | 07-01 through 07-03; integrated 07-04-01 | COVERED |
| REQ | STAB-01 category policy and exact canonical inventories | 07-01-01, 07-02, 07-03 | COVERED |
| REQ | STAB-02 stable/presentation/provisional/internal with retained experimental policy | 07-02-01/03, 07-03 | COVERED |
| REQ | STAB-03 extend existing three-way guard, registries/tags/nine files | 07-01-01, 07-02-01/02, 07-03-02 | COVERED |
| REQ | STAB-04 one public lookup plus public parser and companion branches | 07-01, 07-04-02/03 | COVERED |
| REQ | STAB-06 theme reliance link and theme #89 closure | 07-02-01, 07-04 | COVERED |
| CONTEXT | D-01 unchanged issue scope and every earlier handoff item | All plans; row audit in 07-02-03, external gates 07-04-03 | COVERED |
| CONTEXT | D-02 exact categories, Python/browser/template inventories | 07-01-01, 07-02, 07-03 | COVERED |
| CONTEXT | D-03 existing lookup/parser behavior and downstream handoff | 07-01, 07-04-02/03 | COVERED |
| CONTEXT | D-04 reserved prefix and eight internal markers | 07-02-01 | COVERED |
| CONTEXT | D-05 existing guard, negative cases and pending-exemption deletion | 07-02-01/02, 07-03-02 | COVERED |
| CONTEXT | D-06 STAB wording and floors ownership | 07-04-01 | COVERED |
| CONTEXT | D-07 six stable tokens/fallback behavior versus presentation literals | 07-02-03 | COVERED |
| CONTEXT | D-08 stable initializers/factory/bundle; provisional legacy transport/assets; internal warnings | 07-02-01/03 | COVERED |
| CONTEXT | AC-01 complete tiers, four rejection classes, no pending exemption | 07-02, 07-03-02 | COVERED |
| CONTEXT | AC-02 nine stable context contracts | 07-03 | COVERED |
| CONTEXT | AC-03 tested public helper and both actual follow-up branch scans | 07-01, 07-04-02/03 | COVERED |
| CONTEXT | AC-04 agreed requirement wording | 07-04-01 | COVERED |
| CONTEXT | AC-05 reliance link, strict docs and actual theme #89 closure | 07-02-01, 07-04 | COVERED |
| RESEARCH | One existing cache/resolver lookup, no registry/validation redesign | 07-01 | COVERED |
| RESEARCH | Finite reference sections, source-aware diagnostics, three guard directions | 07-01-01, 07-02-01 | COVERED |
| RESEARCH | Separate core/workflow declarations from merged experimental/project state | 07-02-02 | COVERED |
| RESEARCH | Exact whole-cell parsing, nonempty sections, duplicates and two-way mutations | 07-02-02 | COVERED |
| RESEARCH | Actual tag/filter registration and retained approved tier snapshot | 07-02-02 | COVERED |
| RESEARCH | Nine actual producer/context contracts and direct stock existence | 07-03 | COVERED |
| RESEARCH | Supported data versus private producers/bulk fields and removed aliases | 07-02-03, 07-03 | COVERED |
| RESEARCH | Every 06.4/06.5/06.6 handoff row and historical evidence limitation | 07-02-03 | COVERED |
| RESEARCH | Stable/presentation/experimental distinctions and provider versus core prefix | 07-02-01/03 | COVERED |
| RESEARCH | Exact parser boundaries, tutorial exception, marked fixture aliases, migration/base recipes | 07-02-01, 07-03, 07-04-01 | COVERED |
| RESEARCH | Source-bound interpreter, multicore preservation, strict docs, no installs | 07-01-01, 07-04-01 | COVERED |
| RESEARCH | Escaping, request/CSRF, existing authorization and static discovery | 07-01-01, 07-02-03, 07-03 | COVERED |
| RESEARCH | Companion base/head/core provenance, grep exit distinction, nonblocking canary | 07-04-02/03 | COVERED |
| RESEARCH | Prepare reviewable external work before approval; record real issue disposition | 07-04-02/03 | COVERED |

Exclusions: STAB-05 floor implementation belongs to 07.2 (only wording is corrected here); check-ID policy belongs to 07.1; tutorial work/exception removal belongs to 06.69. Registry redesign, obsolete helper proposals, AdminLTE architecture and blocking-canary changes remain out of scope. These exclusions are not source gaps.

## Spec-Less Probe Accounting

The supplied probe surfaced 12 unresolved items and no resolved explicit/backstop items. All 12 remain flagged in PLAN frontmatter; no backstop truth or automatic dismissal was invented. The task semantics below come from approved context, not a claim that the probe resolved a new product decision.

| Requirement | Unresolved categories | Flag location / bounded handling |
|---|---|---|
| STAB-01 | adjacency, empty, encoding, ordering | 07-02: duplicate identity rejection, required nonempty inventories, exact spelling, set equality without a new row-order promise |
| STAB-02 | empty, encoding | 07-02: explicit finite tiers; blank/unknown tier rejection |
| STAB-03 | adjacency, empty, encoding, ordering | 07-02: whole-cell/section grammar, duplicates, empty sections, deterministic set diagnostics |
| STAB-04 | unclassified | 07-01: D-03 governs the one helper; 07-04 retains real external evidence |
| STAB-06 | unclassified | 07-04: AC-05 requires actual issue disposition |

Accounting: 12 surfaced = 12 flagged assumptions + 0 explicit truths + 0 backstop truths. These are visible review assumptions, not fabricated acceptance failures or new owner decisions.

Prohibition recall considered accidental API promotion, scope expansion, stale evidence, unwanted runtime changes, parser omissions, publication without approval, and escaping/authorization risks. Existing approved decisions already forbid the scope/evidence/publication changes; parsing/cache/test concerns are routine engineering and belong to task checks. Escaping/authorization are canonical security concerns covered by the threat models and secure-phase review. No additional unwritten values/safety prohibition survives precision filtering: `prohibitions: []`; there are no descriptor-less retained items to misrepresent as verified.

The assumption-delta outcome is **no-change**: generic roadmap wording does not alter identity/cardinality. No schema-push pattern is in scope. Estimate calibration returned factor 1, sample_count 0, confidence low for all four plans.

## Validation Sign-Off

- [x] Planner maps every final task to focused verification or an explicit external evidence checkpoint.
- [x] No three consecutive automated tasks lack executable verification.
- [x] Each missing behavior check is assigned to its owning test-first task using the existing harness.
- [x] Every automated plan command has an observable `<fails_when>` statement; no watch flags.
- [x] Revision 1 observed validate-only results for all 14 exact automated commands: 14 `bash -n` passes and three embedded-Python `ast.parse` passes, with a record inside each owning verify block. These syntax checks executed no command body, application tests or builds and establish no implementation acceptance.
- [ ] Focused feedback latency is measured against the 30-second target.
- [ ] Execution evidence satisfies required coverage before `nyquist_compliant: true` is set.

**Approval:** Pending execution evidence; this is a planning strategy.
