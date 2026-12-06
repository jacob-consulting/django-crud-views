---
phase: "07"
slug: "theme-surface-stability-policy"
status: validated
nyquist_compliant: true
wave_0_complete: true
created: "2026-12-05"
---

# Phase 07 — Validation Strategy

> Execution coverage audited on 2026-12-05. Source-bound results and actual publication receipts are
> recorded below. Research baselines remain infrastructure evidence, not implementation acceptance.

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
PYTHONPATH="$PWD/src" "${CV_PHASE_PY:?Select the verified test interpreter}" -m mkdocs build --strict --site-dir "${TMPDIR:-/tmp}/cv-phase07-plan04-evidence/site"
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

The final task mapping below now records execution evidence. Each PLAN retains the full command and
observable `fails_when`; the SUMMARY files record test-first and characterization results.

| Task | Wave | Coverage / requirements | Verification | Threat Ref | Status |
|---|---|---|---|---|---|
| 07-01-01 | 1 | Consumer registration→parsing→lookup plus canonical declaration; STAB-01/02/03/04, D-01/02/03/05 | Import-origin probe; icon + stability suites, two workers; identical callable/no invocation and rejected nonexistent import | T-07-01, T-07-02 | Locally verified; 07-01-SUMMARY.md and final core run below |
| 07-01-02 | 1 | Lookup failure/cache/precedence cases and Added entry; STAB-04, D-03 | Existing icon suite, serial because tiny; identity/None/cache semantics and retained parser cases | T-07-01 | Locally verified; 07-01-SUMMARY.md and final core run below |
| 07-02-01 | 2 | Canonical declarations, tiers, prefix rule, pending exemption removal, theme reliance link; STAB-01/02/03/06, D-02/04/05 | Stability + bulk docs + link docs + experimental inventory, two workers | T-07-02, T-07-04 | Locally verified; see 07-02 evidence below |
| 07-02-02 | 2 | Exact icon/class/workflow/leaf/location/live-tag equality; STAB-03, D-05 | Stability + catalogue, two workers; missing/stale/untiered/malformed/duplicate mutations and valid controls | T-07-03 | Locally verified; see 07-02 evidence below |
| 07-02-03 | 2 | CSS/browser tiers and every earlier handoff disposition; STAB-01/02, D-01/07/08 | Stability + conditional/presentation/theme-adoption docs + experimental inventory, two workers; source-row review | T-07-04, T-07-05 | Locally verified; source review recorded, human acceptance not inferred |
| 07-03-01 | 3 | Five real template context contracts; STAB-01/02, AC-02 | Base-template + bulk docs, two workers; real escaping/request/CSRF/breadcrumb/frame/shell behavior | T-07-06, T-07-07 | Locally verified; 07-03-SUMMARY.md and final core run below |
| 07-03-02 | 3 | Four remaining contexts, exact nine names and direct stock existence; STAB-01/02/03, AC-01/02 | Base-template + stability + theme-adoption docs, two workers; masked missing-stock-file and reference-row mutations | T-07-07, T-07-08 | Locally verified; 07-03-SUMMARY.md and final core run below |
| 07-04-01 | 4 | D-06 wording/07.2 ownership; complete local regression/strict docs/Ruff; all five core requirements | Full pytest with four workers, strict MkDocs, changed-file Ruff; requirement diff review | T-07-03 through T-07-08 | Locally verified; unchanged source evidence reused at publication |
| 07-04-02 | 4 | Concrete companion patches, scans/checks and prepared issue coverage; STAB-04/06, AC-03/05 | Actual companion commands and exact no-match scans; source-bound JSON/patch completeness check | T-07-09 | Locally verified; 07-DOWNSTREAM-HANDOFF.md and 07-downstream-evidence.json |
| 07-04-03 | 4 | Maintainer-owned external delivery; STAB-04/06, AC-03/05 | Explicit maintainer approval; published-state read-back and automated receipt assertions | T-07-09, T-07-10 | Publication verified; both PR heads/bodies and issue closure read back on 2026-12-05 |

T-07-SC is reserved in every plan: no installation/upgrade is planned. ASVS level 1; high findings block. A missing downstream runtime is an explicit evidence blocker, not permission for an unreviewed install.

The dependency chain is 07-01 → 07-02 → 07-03 → 07-04. Policy/guard files overlap in the first three plans; VALIDATION and release integration are shared with the last. Same-wave ownership does not overlap. The leading 07-01-01 task proves the production path before expansion. No separate framework scaffold is needed.

Focused preservation command (run if equivalent final-source evidence is not already current):

```bash
PYTHONPATH="$PWD/src" "${CV_PHASE_PY:?Select the verified test interpreter}" -m pytest tests/test1/test_bulk_docs.py tests/test1/test_link_access_docs.py tests/test1/test_experimental_navigation_inventory.py tests/test1/test_conditional_migration_docs.py tests/test1/test_presentation_migration_docs.py tests/test1/test_theme_adoption_docs.py tests/test1/test_base_template_docs.py tests/test1/test_stability_doc.py tests/test1/test_template_tag_catalogue.py tests/test1/test_icons_registry.py -n 4 -q
```

Failure means a retained policy/recipe/helper/catalogue assertion fails. Broad/strict commands inherit the already working invocation; execution uses a unique Phase 07 documentation output directory under the orchestrator's explicit instruction. The historical 06.68 output is not reused. The actual source provenance probe is mandatory before tests.

## Test-First Coverage Within the Owning Tasks

- 07-01-01: failing public consumer/import test; 07-01-02: isolated lookup edge tests.
- 07-02-01: finite reference declaration tests; 07-02-02: section-bounded registry readers with missing/stale/untiered/malformed/duplicate mutations.
- 07-02-03: D-07/D-08 category assertions and complete earlier-handoff disposition review.
- 07-03-01/02: real context render tests, independent nine-name inventory and masked missing-stock-file mutation.
- The SUMMARY files distinguish executed RED/GREEN cases from the already-green resolver characterization cases in 07-01-02.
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

This planning map assigns every source item to a concrete plan/task. Execution evidence in the per-task
map and appended audits now verifies those assignments; the map alone is not a passing-test claim.
Approved CONTEXT D-06 supersedes the older requirement wording. No required source item is omitted.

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
- [x] Focused feedback latency is measured against the 30-second target (final preservation: 706 tests in under 30 seconds; see 07-03-SUMMARY.md).
- [x] All ten tasks have executable checks or verified external-action receipts; the five phase-owned STAB requirements have coverage.

**Coverage audit:** Verified 2026-12-05. No missing test coverage identified. Source inspection confirms the
lookup, bounded declaration/registry mutations, stock-template existence and escaping/request/form tests.
Full core evidence (21,870 passed, 29 skipped, six warnings) remains current: `src`, `docs`, `tests` and
CHANGELOG have no changes after tested `f641496e`. Both publication receipt assertions pass. The 108-row
handoff inspection is recorded source review; no additional human aesthetic judgment is implied.
STAB-05 remains owned by 07.2. Companion hosted test failures against old core main remain a merge
dependency, not a passing hosted-matrix claim. Final phase goal verification is separate.

## 07-02 Earlier Handoff Disposition Review

Source-based review performed on 2026-12-05 against the three complete handoffs below and the current
published references. `R` identifies an original table row by source line; `P` identifies an original
narrative paragraph by inclusive source lines. Headers/separators contain no independent contracts.
Each source row and narrative paragraph has one disposition below. Mixed rows distinguish the public
input from its projection or private producer. Historical counts and approval statuses remain historical;
this review does not refresh browser/JS evidence or approve human visual/assistive-technology checks.

The category policy is [Earlier rendering contracts][render-policy]. Provisional contracts retain minor
changelog/migration and patch-compatibility requirements. Stable names retain their documented limits;
presentation classification concerns literal styling, not permission, escaping or persistence behavior.
Check-ID policy belongs to 07.1. Nine stable template inventories and existence checks belong to 07-03.
These are plan contributions to STAB-01/02/03/06, not completion of phase acceptance or external delivery.

### 06.4 conditional/formset handoff

Source: [06.4-PUBLIC-SURFACE.md](../06.4-conditional-and-formset-correctness-lifecycle/06.4-PUBLIC-SURFACE.md).

| Source lines | Contract and disposition | Canonical reference | Retained limit / evidence boundary |
| --- | --- | --- | --- |
| P3-7 | Handoff/reopened-plan status — evidence only | Source introduction | No old blanket PASS or completed human acceptance inferred. |
| R13 | Conditional initializer — stable | [Initialization][js-init] | Supported roots, repeat/late calls and explicit retry only. |
| R14 | Formset initializer — stable | [Initialization][js-init] | Actual owning-form isolation; jQuery remains required. |
| R15 | Document, Element/root/owner, Fragment and repeat/late semantics — stable | [Initialization][js-init] | Loose fragment controls need actual form ancestry after insertion. |
| R16 | Bound toggle field projection — provisional | [Conditional wrapper][conditional-wrapper] | Exact bound HTML name, escaped normally; no suffix matching. |
| R17 | Conditional CSS/legend/inner projection — provisional | [Conditional wrapper][conditional-wrapper] | Generated inner content and escaping retained; private renderer not exposed. |
| R18 | Formset bound main-form toggle projection — provisional | [Formset data][fs-data] | Owning main form's bound name, not a row-local inference. |
| R19 | Older conditional DOM markers — provisional | [Legacy integration][js-legacy] | Bound names, ambiguity and ancestor composition retained. |
| R20 | Exact warning text — internal; initializer recovery behavior — stable | [Initialization][js-init] | First unresolved unmanaged; previously bound retains last owned state; no field values logged. |
| P22-27 | Initializer/native-state behavior — stable; old case/count receipts — evidence only | [Initialization][js-init] | No duplicate handlers; unsaved values, disabled ownership, reset and focus remain form-scoped. Python recipes do not execute JS. |
| P31-32 | Renderer source attribution — internal producers / evidence only | [Formset data][fs-data] | Consumer data does not publish rendering-tree constructors. |
| R36 | Formsets collection and basic formset data — provisional | [Formset data][fs-data] | Actual management/nonform-error/form data supplied for rendering only. |
| R37 | Nested/rows-only/layout/conditional data — provisional | [Formset data][fs-data] | Omit enclosing wrappers together for row-only fragments. |
| R38 | Row form/helper/identity/nested formsets — provisional | [Formset data][fs-data] | Actual row forms and helpers; no public save traversal. |
| R39 | Projected capabilities — provisional; declared formset API retained stable | [Formset data][fs-data] | Client flags never grant persistence authority. |
| R40 | Native DELETE/Add/Move eligibility — retained behavior of stable formset declarations; projection provisional | [Native controls][fs-controls] | Original bound row eligibility; absent DELETE does not suppress permitted Add/Move. |
| R41 | Formset JSON data — provisional | [Exact JSON][fs-json] | Exact grammar metadata and coordinates, with normal attribute escaping. |
| R42 | Row JSON data — provisional | [Exact JSON][fs-json] | Retain enum spelling; not an actual parent identity. |
| P44-49 | JSON meaning and native row eligibility — provisional wire/data contract with retained server behavior | [Exact JSON][fs-json], [Native controls][fs-controls] | Integer/UUID grammar versus row enum; movement never changes initial/extra eligibility. |
| R55 | Content/prefix/JSON legacy hooks — provisional | [Formset data][fs-data] | Exact prefixes and balanced wrappers remain required. |
| R56 | Row/prefix/JSON legacy hooks — provisional | [Formset data][fs-data] | Each row retains its containing formset identity. |
| R57 | Legacy native button action hooks — provisional | [Native controls][fs-controls] | Native non-submit buttons, labels and hidden/disabled/inert/ARIA/capability guards. |
| R58 | Delete styling data attributes — stable | [Control classes][fs-classes] | Both class attributes required for recolouring; values are presentation. |
| R59 | Modal loaded/unload events — stable | [Events][js-events] | Unload occurs while attached, before replacement; includes 422 flows. |
| R60 | Row-added event/detail — stable | [Widget initialization][fs-widgets] | Exactly prefix/rows, bubbling once per outer row, nested rows included in that root. |
| R61 | Fragment GET parameters and JSON response — provisional | [Fragment endpoint][fs-endpoint] | Existing exact wire shape retained; no new endpoint API. |
| R62 | Authorized identity/ancestry — stable request enforcement; wire grammar provisional | [Fragment endpoint][fs-endpoint] | None is unsaved; integer/UUID only, no slug/custom-text guarantee. |
| P64-66 | Deeper sibling/modal endpoint support — provisional protocol; historical repair evidence only | [Fragment endpoint][fs-endpoint] | Supersedes only old first-child limit; application filters choices, no broader Guardian guarantee. |
| R72 | ConditionalGroup clearing declaration — provisional | [Conditional reference][conditional] | Supported native field matrix and explicit dictionary membership retained. |
| R73 | Conditional file/image clearing — provisional behavior | [Conditional reference][conditional] | False/empty clears reference, None retains, stored bytes retained; image evidence is not decoding. |
| R74 | Conditional behavior — provisional, retaining trusted-disabled and inherited validation | [Conditional reference][conditional] | No bypass of field, model, uniqueness or database invariants. |
| R75 | E312/W320 transition — existing check behavior, policy owned by 07.1; runtime rejection retained | [Conditional reference][conditional] | Unsupported configuration still raises and names group/field; no new check-ID tier. |
| R76 | E310/E311/W321 — existing check behavior, policy owned by 07.1 | [Conditional reference][conditional] | Nested/toggle/purge constraints unchanged. |
| R77 | Active row validation — stable formset flow; exact wording internal | [Validation before saves][fs-validation] | Generic row errors, full-page 200/modal 422 and zero saves retained. |
| R78 | Reclean policy enforcement — retained correctness; regression plumbing internal | [Validation before saves][fs-validation] | Reapply before any save across accepted adapters; no public traversal API. |
| R79 | Inactive first-level skip/opt-in purge — provisional conditional behavior | [Conditional formsets][fs-conditional] | Managed queryset and atomic rollback retained; no per-row delete authorization added. |
| P81-83 | Migration pairing/deployment guidance — evidence and upgrade guidance | [Migration guide][migration] | Existing breaking recipes remain executable; no deployment-infrastructure guarantee. |
| P87-92 | Tree constructors/traversal, resolver/signal, JS maps/controllers/constants and reclean/state helpers — internal | [Rendering policy][render-policy], [Formset data][fs-data] | Template projections expose no constructors, test seams or persistence API. |
| P94-99 | Stable form/cancel/adapter APIs and provisional leaves retain their boundaries; exclusions preserved | [Buttons][buttons], [Initialization][js-init], [Modal adapter][js-modal] | No A8/commit=False/A25/jQuery-port/custom backend certification; Pillow remains consuming-app prerequisite. |
| P103-106 | JS and Python-backed integration commands — contributor evidence only | [JS test commands][js-tests] | Ordinary Node lane and explicit Python integration lane are distinct; neither was rerun here. |
| P108-111 | Plan 10/18 receipts and source manifests — historical evidence only | Source required-evidence section | Old pending paths do not assert current existence or passing results. |
| P113-118 | H1/H2 human/enforcement dispositions — historical acceptance evidence only | Source required-evidence section | No visual/AT approval, storage-hook guarantee, descriptor or waiver fabricated. |
| P120-124 | Independent closure/AUTH-02 scope — evidence only with retained authorization limits | [Fragment endpoint][fs-endpoint], source closure paragraph | A19-only expansion; no broader Guardian/custom-PK coverage or current phase approval. |

### 06.5 presentation handoff

Source: [06.5-PUBLIC-SURFACE.md](../06.5-remaining-presentation-contracts-and-decided-cleanup/06.5-PUBLIC-SURFACE.md).

| Source lines | Contract and disposition | Canonical reference | Retained limit / evidence boundary |
| --- | --- | --- | --- |
| P3-6 | Handoff and verification provenance — evidence only | Source introduction | Projections do not expose producers; automated runs do not approve human visual/AT judgments. |
| P10-12 | Heading registry producer/test attribution — evidence only; registration stable | [Button API][button-api] | Source module helpers are not promoted wholesale. |
| R16 | Six heading size keys — stable; literal classes presentation | [Heading styling][heading-style] | Visual size independent of semantic heading level. |
| R17 | Shared heading host key — stable; default presentation | [Heading styling][heading-style] | Host contribution remains separately escaped. |
| R18 | Shared heading inline key — stable; default presentation | [Heading styling][heading-style] | Inline contribution remains separately escaped. |
| R19 | Page/modal/group optional host slots — stable supported keys | [Heading icons][heading-icons] | Optional overrides are not shipped default keys. |
| R20 | Page/modal inline default keys — stable; empty defaults presentation | [Heading icons][heading-icons] | Explicit empty/None stops fallback. |
| R21 | Optional group inline slot — stable supported key | [Heading icons][heading-icons] | Not added to the builtin default inventory. |
| P23-24 | Heading resolution/escaping — retained stable lookup behavior | [Heading icons][heading-icons] | Project then theme then builtin, location/shared order, explicit suppression. |
| R28 | Heading tag and documented options — stable | [Tag catalogue][tags], [Heading styling][heading-style] | Semantic level and explicit/implicit visual size remain independent. |
| R29 | Heading-icon tag — stable; host/inline projection — provisional | [Heading icons][heading-icons], [Rendering policy][render-policy] | Supported page/modal/group locations; one rendered child and correct host ownership. |
| R30 | Standalone header-icon tag — stable | [Tag catalogue][tags], [Heading icons][heading-icons] | Retained standalone behavior; host-aware recipe uses heading-icon tag. |
| R31 | Header-icon hook and visible-title block — retained stable contracts | [Template reference][templates] | Old separate icon body block remains superseded. |
| P33-37 | Heading recipes/migration — retained references; literal replacement classes presentation | [Heading icons][heading-icons], [Migration guide][migration] | Split-card uses group slots; no return to removed hardcoded styling. |
| R43 | PropertyGroupConfig ID input — stable; ResolvedGroup projection — provisional | [Identity inputs][od-identity], [Object-detail projection][od-data] | Optional exact ASCII token, independent of title. |
| R44 | View identity attribute/hook — stable; forwarded context — provisional | [Identity inputs][od-identity] | Request-aware hook and distinct component ownership retained. |
| R45 | Object-detail tag/component_id input — stable | [Identity inputs][od-identity] | None omitted; invalid/duplicate supplied tokens still fail. |
| R46 | Component fields/collection — provisional; explicit target guarantees retained | [Object-detail projection][od-data] | No public component constructor or global registry. |
| R47 | Group presentation fields — provisional | [Object-detail projection][od-data] | Same projection passed to both object/group leaves; do not infer selection from a new loop. |
| R48 | Group rendering tag — stable; presentation/component data — provisional | [Object-detail projection][od-data] | Enclosing context transported by supported tag, private collision transport not exposed. |
| R49 | Resolved group/property/value context — provisional | [Object-detail projection][od-data] | Raw values/settings preserved; do not resolve fields or callbacks again. |
| P51-56 | Stable identity input/target guarantees retained; selection projection provisional | [Object-detail projection][od-data], [Identity inputs][od-identity] | Explicit IDs survive translation/reorder; generated/positional limits remain. Old “accordions stay collapsed” is superseded by current documented first-open behavior, not restored. |
| P58-62 | Collision boundary — retained input correctness; scope transport internal | [Collision boundary][od-collision] | One outer render scope; fresh untransported renders/responses require application uniqueness. |
| P64-69 | Identity tests/migration/source links — evidence and guidance | [Object-detail projection][od-data], [Migration guide][migration] | No fresh browser or language-matrix acceptance inferred. |
| R75 | Object-detail ownership marker — stable | [Object-detail tabs][js-tabs] | Unmarked layouts are untouched. |
| R76 | Object-detail initializer — stable | [Object-detail tabs][js-tabs] | Supported roots, idempotency and explicit retry; no automatic retry scheduled. |
| R77 | Modal lifecycle events — stable | [Events][js-events], [Object-detail tabs][js-tabs] | Dispose while attached before replacement, initialize loaded roots. |
| R78 | Object-detail bundle key — stable; individual script path — provisional | [Object-detail assets][od-assets] | Filtered asset lists must include the extension; startup order retained. |
| P80-87 | Stable tab initializer/adapter behavior retained; selection projection provisional; historical receipts evidence only | [Object-detail tabs][js-tabs], [Object-detail projection][od-data] | UI library owns activation, stock panel stop retained, unmarked native layouts untouched; no new native adapter. |
| R93 | Semantic badge color/pill projection — provisional | [Badge context][od-badges] | One resolved callback result; no parsing Bootstrap classes to recover semantics. |
| R94 | Existing badge CSS/label/raw value projection — provisional; config stable | [Badge context][od-badges] | Arbitrary theme colors and badge-before-explicit-template order retained. |
| R95 | CardAction.no_label — removed | [Migration guide][migration], [Rendering policy][render-policy] | False/None/combined old key remains rejected, not a new provisional alias. |
| R96 | cv_no_label context guard — removed | [Buttons][buttons], [Rendering policy][render-policy] | Stray key ignored and unprojected; use current label mode. |
| R97 | Singular/plural context label-mode names — retained stable app API | [Action menus][actions] | Distinct existing meanings, no rename. |
| P99-103 | Badge and alias recipes/evidence — retained guidance, historical evidence only | [Badge context][od-badges], [Migration guide][migration] | Additive semantics do not freeze Bootstrap bytes or revive aliases. |
| P107-110 | Heading/identity/badge producer functions/dataclasses and JS ownership helpers — internal | [Rendering policy][render-policy] | Public data does not publish constructors or collision registry. |
| P112-116 | Preservation/native recipe results — evidence only with retained behavior | [Rendering policy][render-policy], [Initialization][js-init] | Authorization, escaping, deletion and focus boundaries retained; no complete theme or AT certification. |
| P118-123 | Original golden failure and authorized excluded rerun — historical evidence only | Source private-mechanisms section | Keep original failure and bounded rerun distinct; no fresh matrix or full acceptance claim. |

### 06.6 adoption handoff

Source: [06.6-PUBLIC-SURFACE.md](../06.6-theme-adoption-seams-from-the-tabler-sync/06.6-PUBLIC-SURFACE.md).

| Source lines | Contract and disposition | Canonical reference | Retained limit / evidence boundary |
| --- | --- | --- | --- |
| P3-4 | Acceptance/stability handoff — evidence only | Source introduction | Historical automated and human records stay separate. |
| P6-9 | Ignored IDE handling and UI-SPEC supersession — internal harness/evidence only | Source introduction | No general ignored-source exemption or shipped API. |
| P13-18 | Label-floor registration — stable | [Theme defaults][theme-defaults] | Dict validation, copy, per-key later wins and atomic publication retained; use current documented locations. |
| P20-25 | Label-floor precedence/validation — stable registration behavior; check IDs 07.1-owned | [Theme defaults][theme-defaults], [Settings][settings] | Package/theme/live-project precedence, higher owner modes, whole-owner maps and first-error authority remain. Historical four-location snapshot does not remove current bulk support. |
| P27-31 | Label-mode implementation/tests/recipes — evidence and guidance | [Theme defaults][theme-defaults] | No promotion of private module helpers. |
| P35-37 | Utility grammar/precedence — stable; old 88-key count historical | [Class table][class-table] | Base-only, no mode suffix, explicit empty/None preserved; current finite inventory is authoritative. |
| R41 | Ordinary action group key — stable; default presentation | [Action groups][action-groups] | Supplements selected pack classes; does not rewrite a custom layout. |
| R42 | Filter action group key — stable; default presentation | [Action groups][action-groups] | Independent group and trailing hidden inputs retained. |
| R43 | Alert dismissible key — stable; default presentation | [Alert frame][alert-frame] | Dismissible frame only, semantic hook unchanged. |
| R44 | Alert close key — stable; default presentation | [Alert frame][alert-frame] | Accessible native Close button and core adapter behavior retained. |
| P46-49 | Group consumption/override semantics — retained stable registry behavior | [Action groups][action-groups] | Render-local escaping, source helper/layout unchanged, fully replaced groups must opt in. |
| P51-54 | Crispy floor bridge — internal implementation | [Action groups][action-groups] | Exact audited provider/source boundary; other packs/loaders retain ownership, no universal pack promise. |
| P56-58 | Alert semantics/core attribute — stable; classes presentation | [Alert frame][alert-frame], [Dismissible alerts][js-alerts] | Empty/None/whitespace behavior retained; exact historical default bytes are not frozen. |
| P60-64 | Utility implementation/test receipts — evidence only | [Action groups][action-groups], [Alert frame][alert-frame] | No refreshed native browser record or private source promotion. |
| P68-75 | Form rendering tag — stable; selected helper context — provisional; adaptation internal | [Selected helper][selected-helper] | Select once, nonwrapping fallback, preserve falsey/computed/source hooks and hidden identity; no copy/mutable-flag requirement. |
| P77-81 | Stable view/tag behavior retains page form/CSRF ownership | [Page-owned helpers][page-helpers] | One outer owner/token, no-choice full-page workflow omits owner; sibling forms keep independent tokens. |
| R85 | Stable form-render tag behavior retains wrapping helper rejection | [Page-owned helpers][page-helpers] | form_tag=True raises in both strict modes; set False. |
| R86 | Stable form-render tag diagnostics retained; exact wording internal | [Page-owned helpers][page-helpers] | Non-strict warning, strict error; does not expose action values. |
| R87 | Stable form-render tag behavior retains ordinary helper/layout/media settings | [Page-owned helpers][page-helpers] | No unused-wrapper warning for ordinary defaults. |
| P89-93 | Diagnostic limits and static check boundary — retained behavior; exact text internal; IDs 07.1-owned | [Page-owned helpers][page-helpers] | Equal-to-default assignments not detectable; ignoring selected helper bypasses suppression; no new numbered check. |
| P95-98 | Workflow template routing — retained supported behavior, other leaf context provisional | [Workflow body][workflow-body] | Full-page/modal origins distinct, modal replacement/focus unchanged; create/update remain nonmodal. |
| P100-105 | Stable form API retains standalone wrapper/CSRF behavior | [Standalone forms][standalone] | Caller supplies wrapper; direct crispy retains token; application helpers and GET filter policy unchanged. |
| P109-112 | Changelog/migration pairing — historical evidence and upgrade guidance | [Migration guide][migration] | Keep immediate tested migrations; no new breaking entry from tier annotation. |
| P114-120 | Companion patch, settings commit and counts — historical evidence only | Source companion receipt | Not current companion adoption, override elimination or Phase 07 delivery acceptance. |
| P122-125 | Stable Cancel API behavior retained; other leaf context provisional | [Cancel links][cancel] | None/absent native button preserves input; explicit empty performs same-URL GET without preservation promise. |
| P129-138 | Private helpers/registry/bridge/harness — internal; spacing audit/UAT — historical evidence only | [Rendering policy][render-policy], [Action groups][action-groups] | No public helper constructors or universal inner-spacing guarantee; scoped human receipt is not a new browser/AT claim. |
| P140-143 | Final runtime/source/exclusion receipts — historical evidence only | Source final paragraph | Independent security/code/UI/verification gates remain separate; no current phase acceptance inferred. |

### Review outcome and execution evidence

All source table rows and narrative paragraphs above were reviewed against their current reference owner.
No source item is intentionally omitted. The two stale descriptive snapshots are explicitly reconciled:
06.5's old collapsed-accordion statement yields to the current first-open recipe, and 06.6's historical
registry/location counts do not remove later additions. No runtime behavior changed in this plan.
Human completeness review remains available through the phase's external/manual verification row; this
executor review does not claim human acceptance, phase completion, or external issue/companion delivery.

07-02 task evidence (prepared Python 3.12.3 / Django 6.1.2, source bound to this worktree with
`PYTHONPATH="$PWD/src"`; interpreter `/home/alex/projects/alex/django-crud-views/.venv/bin/python`):

| Check | Observed result |
| --- | --- |
| Task 1 canonical-category RED | 7 expected assertion failures; GSD `RED_EVIDENCE_OK` |
| Task 1 protected selection, two workers | 320 passed in 15.58s; additional 20 reference-section mutation cases passed in 1.21s |
| Task 2 six-inventory RED | 6 expected assertion failures; GSD `RED_EVIDENCE_OK` |
| Task 2 stability/catalogue selection, two workers | 330 passed in 2.25s |
| Task 3 classification RED | 3 expected assertion failures; GSD `RED_EVIDENCE_OK` |
| Task 3 stability/conditional/presentation/theme-adoption/experimental selection, two workers | 448 passed in 4.28s |
| Strict MkDocs build | Passed in 1.57s; output `/tmp/cv-07-02-docs` |
| Source-record accounting | 43 + 38 + 27 = 108 records; no missing, extra or duplicate dispositions |
| Audit canonical links | 41 destinations exist and every named anchor resolves in built docs |
| Changed guard Ruff and whitespace | Passed |

No JavaScript runtime changed, so existing JS/browser receipts are preserved as historical evidence.
Full repository/matrix checks, nine-template acceptance, human classification acceptance and external
companion/issue delivery remain with their assigned later plans and owners.

[render-policy]: ../../../docs/development/stability.md#earlier-rendering-contracts
[js-init]: ../../../docs/reference/javascript.md#conditional-and-formset-initialization
[js-legacy]: ../../../docs/reference/javascript.md#legacy-hooks-and-fragment-transport
[js-events]: ../../../docs/reference/javascript.md#events
[js-modal]: ../../../docs/reference/javascript.md#a-non-bootstrap-modal
[js-tests]: ../../../docs/reference/javascript.md#javascript-test-commands
[js-tabs]: ../../../docs/reference/javascript.md#object-detail-tabs
[js-alerts]: ../../../docs/reference/javascript.md#dismissible-alerts
[conditional-wrapper]: ../../../docs/reference/conditional.md#copied-conditional-wrapper
[conditional]: ../../../docs/reference/conditional.md
[fs-data]: ../../../docs/reference/formsets.md#template-projection-and-native-controls
[fs-controls]: ../../../docs/reference/formsets.md#native-row-capability-recipe
[fs-json]: ../../../docs/reference/formsets.md#exact-json-projections
[fs-classes]: ../../../docs/reference/formsets.md#control-button-classes
[fs-widgets]: ../../../docs/reference/formsets.md#initializing-widgets-in-added-rows
[fs-endpoint]: ../../../docs/reference/formsets.md#the-ajax-template-endpoint
[fs-validation]: ../../../docs/reference/formsets.md#validation-before-saves
[fs-conditional]: ../../../docs/reference/formsets.md#conditional-formsets
[migration]: ../../../docs/migrating-1.0.md
[buttons]: ../../../docs/reference/buttons.md
[button-api]: ../../../docs/reference/buttons.md#public-theme-api
[class-table]: ../../../docs/reference/buttons.md#the-class-table
[heading-style]: ../../../docs/reference/buttons.md#heading-styling
[heading-icons]: ../../../docs/reference/icons.md#heading-icons
[tags]: ../../../docs/reference/template_tags.md
[templates]: ../../../docs/reference/templates.md
[od-identity]: ../../../docs/reference/object_detail_configuration.md#component-and-group-identity
[od-data]: ../../../docs/reference/object_detail_layout_packs.md#template-projection-and-stable-targets
[od-collision]: ../../../docs/reference/object_detail_layout_packs.md#collision-detection-boundary
[od-badges]: ../../../docs/reference/object_detail_badges.md#resolution-and-template-context
[od-assets]: ../../../docs/reference/assets.md#object-detail-tab-initialization-order
[actions]: ../../../docs/reference/action_menus.md
[theme-defaults]: ../../../docs/reference/theme.md#register-theme-defaults
[settings]: ../../../docs/reference/settings.md#label-mode-configuration
[action-groups]: ../../../docs/reference/theme.md#action-group-classes
[alert-frame]: ../../../docs/reference/theme.md#custom-alert-frame
[selected-helper]: ../../../docs/reference/theme.md#copied-inner-form-template
[page-helpers]: ../../../docs/reference/theme.md#page-owned-form-helpers
[workflow-body]: ../../../docs/reference/theme.md#copied-workflow-action-template
[standalone]: ../../../docs/reference/theme.md#standalone-library-form-recipe
[cancel]: ../../../docs/reference/buttons.md#cancel-links

## 07-04 Final core execution evidence

Recorded on 2026-12-05 against **`f641496e010577a584a5906d574119e37934a6ce`** on `gsd/phase-07`.
Working directory: `/home/alex/projects/workspaces/cv-phase-07/django-crud-views`.
Prepared interpreter: `/home/alex/projects/alex/django-crud-views/.venv/bin/python`, Python **3.12.3**,
Django **6.1.2**. An assertion verified `crud_views.__file__` equals this worktree's
`src/crud_views/__init__.py` before testing. `PYTHONPATH="$PWD/src"` binds every core test/build command.
No package was installed or upgraded. Source, documentation, tests, changelog and migration guide were
unchanged throughout this collection; subsequent plan-04 edits are requirement/evidence artifacts only.

| Check | Actual result | Duration / evidence |
| --- | --- | --- |
| `PYTHONPATH="$PWD/src" "$CV_PHASE_PY" -m pytest tests -n 4` | **21,870 passed, 29 skipped, 6 warnings**, exit 0 | **708.36s (11m48s)**; `/tmp/cv-phase07-plan04-evidence/core-pytest.log` |
| Final preservation selection listed above | Reused **706 passed**, no skips/warnings, at `81b4c6d8` | **16.08s**; 07-03-SUMMARY.md; `git diff 81b4c6d8 -- src docs tests CHANGELOG.md` is empty |
| `PYTHONPATH="$PWD/src" "$CV_PHASE_PY" -m mkdocs build --strict --site-dir /tmp/cv-phase07-plan04-evidence/site` | Passed, exit 0, no strict build warning | **1.47s**; `mkdocs.log` beside the core log |
| `"$CV_PHASE_PY" -m ruff check src/crud_views/lib/icons.py tests/test1/test_icons_registry.py tests/test1/test_stability_doc.py tests/test1/test_base_template_docs.py` | All checks passed, exit 0 | Not separately timed; executed once on final source |
| Matching `ruff format --check` on the same four files | Four files already formatted, exit 0 | Not separately timed; executed once on final source |
| Requirement wording and retained ownership | Only STAB-01 through STAB-05 text changed; all checkboxes, STAB-06 and traceability rows unchanged | Exact old/new assertions and diff review |
| Documentation destinations used by the issue body | Eight distinct current-source page/anchor pairs resolve in the strict build | Published immutable source paths additionally verified through GitHub contents/blob identities |
| `git diff --check` | Passed | No changed production messages or new translatable strings |

The 29 skips are not passing coverage. This run's default summary does not enumerate individual skip
reasons; none are inferred. Six warnings match the retained earlier suite categories: two
`UnorderedObjectListWarning` reports from `test_campaign_list_sort_by_state[state]` / `[-state]`, and
four `RemovedInDjango2028Warning` reports for the test `Book.from_db()` override lacking `fetch_mode`
during `test_delete_collection_loader_error_propagates_unchanged` (ProtectedError/RestrictedError,
False/True). No skip was added/suppressed and no unrelated warning cleanup was attempted.

The Added `get_icon_renderer` entry was reviewed and retained unchanged, together with every existing
changelog entry. No Breaking entry was added. Migration headings/anchors/checklist order, 07.1's check-ID
ownership, 07.2's dependency floors and 06.69's tutorial exception remain intact. STAB-05 explicitly stays
with 07.2; its floors are neither selected nor accepted here. No fresh JS/browser/assistive-technology,
installed-distribution, supported-version matrix or hosted advisory-canary result is claimed.

| Acceptance criterion | Local evidence | Outstanding acceptance |
| --- | --- | --- |
| AC-01: categories, prefix rule and negative guard cases | 07-01/02/03 summaries; all included in 21,870 passing tests; no `PENDING_PHASE_07` in the guard | Phase verification and human classification judgment remain separate |
| AC-02: nine template contexts | 07-03 real render and independent stock-file tests; strict docs and full core pass | Phase verification remains separate |
| AC-03: public lookup and actual companion branches | Core lookup/consumer/cache tests pass; Tabler #13 and CoreUI #13 heads equal tested heads; exact scans/checks and receipts recorded below | Normal companion review/CI and merge coordination remain separate |
| AC-04: STAB wording and owners | Exact D-06 diff plus unchanged checkbox/STAB-06/traceability assertions | Maintainer review; no global requirement checked off |
| AC-05: reliance link, strict docs and issue #89 | Reliance link/reference guards and strict docs pass; exact approved theme coverage published; #89 read back CLOSED / COMPLETED | Independent phase verification remains separate |

Core and required external delivery evidence are established. The explicit 07-04-03 publication
checkpoint was resumed with maintainer approval and completed using actual GitHub read-back. Phase review,
security and final goal verification remain separate; no default-branch canary substitutes for this proof.

## 07-04 Downstream preparation and publication receipts

Tabler `7cecbc7a7b367194f31018fc387abfb07d24227a` and CoreUI
`1fb3ad4bee53c25b5ad012150d01e0e38767a8d7`, each on an isolated local `agent-phase07-public-icons`
branch, use the public lookup/parser and preserve their existing warning messages/remapping guard.
Their three tracked package-suite selections passed against the exact core source above: Tabler **214
tests + 126 subtests**, CoreUI **302 tests + 455 subtests**, with no skips/warnings reported. Each includes
14 new parser-boundary/semantic-value tests; the existing renderer-remapping regressions passed too.
Both exact `git grep -nE "_get_renderers|_icon_str" -- src` scans returned **1** with empty stdout/stderr.
Changed-file Ruff and patch application checks passed. These are local source-bound package checks,
not an installed-distribution matrix or a hosted acceptance result.

The [handoff](07-DOWNSTREAM-HANDOFF.md), [Tabler patch](07-tabler-icons.patch),
[CoreUI patch](07-coreui-icons.patch) and [machine-readable evidence](07-downstream-evidence.json)
contain full base/head identities, original scans, exact commands/output, complete PR bodies and the
issue #89 coverage body. Their core artifact commit is `41be2484` (Task 2); Task 1 is `62c78e31`.
Read-only GitHub inspection confirmed the companion bases against current main, the existing non-theme
issue receipt and merged PR #459. The maintainer then explicitly approved core publication, both prepared
companion PRs and the exact issue coverage/closure, with no merge/release authorization.

| Published artifact | Actual receipt and read-back |
| --- | --- |
| Core `gsd/phase-07` | Initial published head `9d3456c46000c7939bb740be65a2d51275d3c38e`; all eight immutable source paths at `f641496e` match local Git blob SHAs |
| [Tabler PR #13](https://github.com/jacob-consulting/django-crud-views-tabler/pull/13) | OPEN against main; head `7cecbc7a7b367194f31018fc387abfb07d24227a`; exact approved PR body verified |
| [CoreUI PR #13](https://github.com/jacob-consulting/django-crud-views-coreui/pull/13) | OPEN against main; head `1fb3ad4bee53c25b5ad012150d01e0e38767a8d7`; exact approved PR body verified |
| [Issue #89 coverage](https://github.com/jacob-consulting/django-crud-views/issues/89#issuecomment-7446272907) | Exact approved body verified; CLOSED / COMPLETED at `2026-12-05T22:02:46Z` |

Publication used normal non-forced HTTPS pushes and temporary UTF-8 body files, without changing shared
credentials/remotes. Duplicate PR/comment checks ran before creation. The issue's body and original two
comments were unchanged before publication and closure; no unrelated remaining work was found.

Both exact AC-03 scans were repeated and returned exit 1 with empty stdout/stderr. Both published heads
equal the tested companion heads, and `git diff f641496e -- src docs tests CHANGELOG.md` remains empty
in core. Existing suites, strict docs and Ruff results were therefore reused; evidence-only commits do
not trigger a fresh broad-suite claim. The plan's local-preparation and actual-publication JSON assertions
pass. Both isolated companion worktrees remain for review/CI. The default companion CI still consumes
core main, so core merge/release coordination is a separate condition.

All three plan tasks are complete. Global STAB completion, state, roadmap, phase review, security and
goal verification remain orchestrator-owned. No PR was merged and no package was released.

### Observed hosted CI dependency condition

The new [Tabler Tests run](https://github.com/jacob-consulting/django-crud-views-tabler/actions/runs/47574547396)
and [CoreUI Tests run](https://github.com/jacob-consulting/django-crud-views-coreui/actions/runs/47574557935)
failed their four Python jobs. Failed logs explicitly install core `@main` and report
`ImportError: cannot import name 'get_icon_renderer'`. Docs and lint succeeded in both repositories.
The source-bound local suites remain valid and distinct from these failures. Both tracked Tests
workflows have only push/pull-request triggers and expose no core-source dispatch input, despite Nox's
local `CRUD_VIEWS_SPEC` override. No existing bounded hosted source-override run is available.
Core integration plus a successful ordinary companion CI rerun is a merge condition, recorded in
[deferred-items.md](deferred-items.md); no merge, workflow redesign or dependency-floor change occurred.

## Validation Audit 2026-12-05

| Metric | Count |
|---|---|
| Gaps found | 0 |
| Resolved | 0 |
| Escalated | 0 |

## Final review correction and regression gate

The deep review found one stale inline recommendation of internal `render_icon` in the icon reference.
Commit `49c2cdcc` removes only that sentence. Independent follow-up confirmed the approved eight-name
icon inventory, public `cv_icon` example and public parsing/lookup recipe remain intact. The review is
clean with zero open findings; the fixed finding remains in `07-REVIEW-DISPOSITION.md`.

Fresh checks after the correction: stability and icon suites **444 passed** with two workers in
**2.15s**, and strict MkDocs passed in **1.56s** at `/tmp/cv-phase07-review-docs`. Whitespace checks pass.
The earlier assertions that all documentation was unchanged describe their historical checkpoints;
this one-line correction is the only subsequent source/documentation/test/changelog difference.
`git diff f641496e HEAD -- src tests` remains empty, so the **21,870 passed, 29 skipped, 6 warnings**
full Python run remains applicable runtime/test regression evidence. It is not claimed as a fresh run.

The regression gate inspected **75** prior verification reports. It identified **332** existing Python
test-file references covered by that full `pytest tests -n 4` run, plus **14** JavaScript unit-test
files. The resolved package command `npm test` (`vitest run`) ran once under the 600-second workflow
bound: **14 files / 584 tests passed in 10.19s**, exit 0. Existing dependencies were temporarily
linked from the prepared main checkout; the link was removed and no package installed or upgraded.
The test output retains jsdom's unsupported-document-navigation diagnostics. Full output:
`/tmp/cv-phase07-regression-js.log`; extracted prior-report paths:
`/tmp/cv-phase07-regression-scope.json`.

No new runtime template, CSS or JavaScript change warrants repeating prior browser/assistive-technology
checks. The regression gate does not claim fresh browser, JS integration, distribution or multi-version
matrix results. These limits and the companion hosted-CI dependency condition above remain in force.
