---
phase: "06.56"
cycle: 2
reviewers: ["fable-review", "grok-review", "gemini-review"]
reviewed_at: "2026-12-01T14:36:53.141325+00:00"
reviewed_commit: "ad971bfeb353873631168dd66fa2ba9beaf720b6"
previous_review_commit: "c5036201"
plans_reviewed: ["06.56-01-PLAN.md", "06.56-02-PLAN.md", "06.56-03-PLAN.md", "06.56-04-PLAN.md", "06.56-05-PLAN.md", "06.56-06-PLAN.md", "06.56-07-PLAN.md"]
models:
  fable-review: "claude-fable-5-2 (reasoning=high)"
  grok-review: "openrouter/x-ai/grok-4.7 (reasoning=high)"
  gemini-review: "openrouter/google/gemini-4-carbon (reasoning=high)"
model_sources:
  fable-review: "pinned"
  grok-review: "pinned"
  gemini-review: "pinned"
reviewer_outcomes:
  fable-review: "completed"
  grok-review: "completed"
  gemini-review: "completed"
---

# Cross-AI Plan Review — Phase 06.56 — Cycle 2
<!-- gsd:plan-revision-conflicts:begin -->
## Plan-Revision Conflicts
<!-- gsd:plan-revision-conflicts:end -->

Review requires revision: **1 HIGH and 2 actionable MEDIUM/LOW findings** after deduplication and checking executable plan coverage. All three configured external reviewers ran fresh against `ad971bfe` and completed coverage of all seven plans. All sixteen cycle-1 findings have fresh reviewer closure at plan level. Product implementation and runtime verification remain future execution work; no product tests ran during this review.

Cycle 1 is preserved in [its full review snapshot](.review-inputs/cycle2-gsd-review-BcCzKo/prior-cycle1-REVIEWS.md), commit `c5036201`, and the unchanged [cycle-1 evidence manifest](.review-inputs/cycle1-gsd-review-UcQ6Gw/evidence-manifest.json). [Cycle-2 evidence](.review-inputs/cycle2-gsd-review-BcCzKo/evidence-manifest.json) preserves exact raw outputs, model results, quoted source/plan evidence and the closure ledger. The existing conflict slot is unchanged and empty.

## Reviewer Completion

| Reviewer | Result | Plans | Model source / evidence |
|---|---|---|---|
| fable-review | Completed; fresh external lane | 7/7 | Pinned model; direct source citations; no leading evidence discount marker |
| grok-review | Completed; fresh external lane | 7/7 | Pinned model; direct source citations; no leading evidence discount marker |
| gemini-review | Completed; fresh external lane | 7/7 | Pinned model; direct source citations; no leading evidence discount marker |

Grok and Gemini share the OpenCode adapter; their agreement is cross-model, not cross-tool. All lanes used the configured runner, parallel dispatch and normal configured timeouts. Cycle-1 deadline watchers were absent and no cycle-2 retry or reviewer substitution occurred.

## Prior-Finding Closure

The current PLAN actions incorporate R1–R16, with Round 1 disposition ledgers. Fresh reviewer signoffs below close the prior plan defects; this does not assert that product code has already been implemented or tested. [Exact current action quotes and reviewer rows](.review-inputs/cycle2-gsd-review-BcCzKo/prior-finding-closure.json) are retained.

| Prior concern | Severity | Current executable ownership | Fresh reviewer closure |
|---|---|---|---|
| R1 | HIGH | 06.56-02:128, 06.56-04:156 | fable-review, grok-review, gemini-review: closed |
| R2 | HIGH | 06.56-04:156 | fable-review, grok-review, gemini-review: closed |
| R3 | MEDIUM | 06.56-01:251 | fable-review, grok-review, gemini-review: closed |
| R4 | MEDIUM | 06.56-04:119, 06.56-07:107 | fable-review, grok-review, gemini-review: closed |
| R5 | MEDIUM | 06.56-02:168, 06.56-07:111 | fable-review, grok-review, gemini-review: closed |
| R6 | MEDIUM | 06.56-06:147 | fable-review, grok-review, gemini-review: closed |
| R7 | MEDIUM | 06.56-06:115 | fable-review, grok-review, gemini-review: closed |
| R8 | LOW | 06.56-01:218, 06.56-06:117 | fable-review, grok-review, gemini-review: closed |
| R9 | MEDIUM | 06.56-07:146 | fable-review, grok-review, gemini-review: closed |
| R10 | LOW | 06.56-07:148 | fable-review, grok-review, gemini-review: closed |
| R11 | HIGH | 06.56-05:103, 06.56-06:147 | fable-review, grok-review, gemini-review: closed |
| R12 | LOW | 06.56-01:218 | fable-review, grok-review, gemini-review: closed |
| R13 | MEDIUM | 06.56-02:130 | fable-review, grok-review, gemini-review: closed |
| R14 | MEDIUM | 06.56-03:111, 06.56-05:105 | fable-review, grok-review, gemini-review: closed |
| R15 | MEDIUM | 06.56-03:109, 06.56-06:147 | fable-review, grok-review, gemini-review: closed |
| R16 | MEDIUM | 06.56-07:109 | fable-review, grok-review, gemini-review: closed |

## Consensus Summary

### Agreed Strengths

The reviewers confirm all earlier findings are incorporated into executable plans, including missing migration consumers/backlinks, Help presentation, real browser runs, translation/inventory maintenance and full scoped lint/format checks. The bounded app move preserves existing engine/access/modal paths. Plans 03/04 have disjoint writes; the six-wave ordering and approved UI/API decisions remain intact.

### Agreed Concerns

Fable and Grok materially overlap on R18: the import-only example instruction is incompatible with the moved runtime paths and existing assertions. Grok rates the resulting task failure HIGH; Fable rates the assignment/checking gap MEDIUM. Their overlap and direct source inspection corroborate the concern.

### Divergent Views

Fable alone raises the linked guide narrative gap and the LOW producing-task startup check. Its optional wording on the latter does not remove the need for executable PLAN incorporation or explicit PLAN disposition under the convergence contract. INFO-only observations stay advisory. Gemini reports no actionable concerns and signs off all earlier findings. Its general statement that every migrated module has a focused Wave 2 check is not supported by the actual command list: the finder/identity/access/cost/preservation modules described by Fable are not all run there. Its clean verdict does not specifically resolve the import-only instruction or stale guide narrative. All three raw assessments are preserved below.

## Actionable Findings — Cycle 2

### R17 — MEDIUM

- **Required property:** The current guide section linked by the demo describes the delivered owner sections, context editing and per-instance Help.
- **Plans:** 06.56-04, 06.56-06.
- **Evidence:** The moved guide currently describes real detail/update/review routes and owner View/Edit/Review links at docs/reference/experimental_navigation.md:464-473. The existing DocRef targets questionnaire-answer-example (features.py:881-885). Task 04.2 (plan line 154) assigns guide relocation, imports, paths, activation and links but no example-narrative update; 06.1 (line 113) synchronizes the separate maintained superpowers draft, while the actual guide is only read_first in plan 06. The linked narrative can therefore remain about the prior example.
- **Reviewer basis:** fable-review; current executable documentation gap
- **Example fix, non-binding:** Assign the linked guide’s example narrative to an existing documentation task and check it against the delivered four owner sections, context Edit and Help. Task 06.1 is one suitable owner, but not mandatory.

### R18 — HIGH

- **Required property:** The migration task explicitly covers affected example static/template assertions and verifies the migrated runtime contracts before dependent plans consume them.
- **Plans:** 06.56-02.
- **Evidence:** Task 02.1 at line 126 expressly says “Update example import assertions only”, although 01.1 has already moved the actual runtime asset/template paths. test_render_tree_placement_controls_and_bare_update_link asserts old CSS/tree.js URLs at navigation_demo/tests.py:273-279 and is selected by 02.1’s update selector. Additional old paths remain in project/tests.py:851-852, navigation_demo/tests.py:534-536,682-685,893, and the static finder check at tests/test1/test_experimental_navigation_rendering.py:277. The finder, identity string monkeypatch at test_experimental_navigation_identity.py:305, and several migrated runtime/preservation modules are outside 02.1’s focused commands. The first general migration sentence does not remove its explicit example-only restriction.
- **Reviewer basis:** grok-review, fable-review; judgment-class correctness/verification contradiction; Grok HIGH materially corroborated by Fable MEDIUM N2 and independently inspected current source. Counts under the consensus gate.
- **Example fix, non-binding:** Remove the import-only limitation; assign retargeting the existing static/template assertions with the imports and run the relevant migrated navigation/example coverage at 02.1. Broader focused module runs are one option; preserve assertions rather than weakening them.

### R19 — LOW

- **Required property:** The task that rewires the actual example startup has a completion check against that example configuration.
- **Plans:** 06.56-01.
- **Evidence:** Task 01.1 at line 216 changes real example settings, global menu, navigation, views and shell consumers and promises startup is coherent immediately. Its sole automated check at line 225 is the newly installed-package tracer using minimal omitted/enabled Django settings, not the actual project.settings. The first actual example startup check is owned by plan 02.
- **Reviewer basis:** fable-review; task-boundary validation quality gap, optional according to reviewer but actionable LOW under this convergence contract
- **Example fix, non-binding:** Add a bounded source-mode manage.py check using the existing example environment at 01.1, or record an explicit PLAN disposition explaining why the immediate next-plan startup gate is sufficient.

The required properties and evidence are binding review findings; the fix hints describe possible routes only. These findings are not already executable requirements or explicit dispositions in the current PLANs. They must be incorporated or explicitly disposed there, not only in this report.

### Consensus Gate

Three actual prompt-fed external reviews completed. No lane is diff-only and no reviewer section begins with an evidence-quality discount marker. Prior HIGHs R1, R2 and R11 have fresh explicit signoff. R18 is a newly raised correctness judgment materially corroborated by another reviewer and directly supported by the cited current source, so it counts. No HIGH is suppressed as single-reviewer/unconfirmed. Historical HIGH mentions in raw closure tables do not count as current findings.

### Advisory and Evidence Clarifications

Fable’s explicitly INFO observations (sorted coverage enrollment, optional CI enrollment for the install tracer, TDD sequencing clarity, catalogue grouping checks, unreleased-release wording and environment availability) introduce no current MEDIUM/LOW execution requirement. Existing tasks already add the package coverage source, preserve sorting-sensitive checks, require real tracing and final source-bound evidence, and retain known CI/runtime limits. Gemini’s explicitly INFO suggestions about local bytecode directories, extractable header syntax and disjoint inventory categories are also advisory; the latter two describe existing task mechanisms, not new requirements. No product behavior, cleanup mandate or tooling dependency is inferred from those suggestions. In the static-path finding, direct inspection confirms the selected `test_render_tree_placement_controls_and_bare_update_link` assertion at lines 273–279. The separate lines 682–685 belong to `test_navigation_main_and_questionnaire_resolve_independently_on_real_descendant`; the raw reviewer’s association with a source-panel parameterization is not relied on.

## Verification Coverage

### Source Grounding

Effective authority is **intel**, resolved through `drift-guard authority --raw`. Its missing `api-map.json` and explicitly incomplete API-SURFACE cannot verify Python declarations, CLI behavior, paths or signatures. The severity seam returns INFO / `hardBlock: false` for UNCHECKABLE. This is **not** an authority-verified source pass: **194 UNCHECKABLE, 62 explicit new-artifact exclusions, zero authority-VERIFIED/MISSING conclusions**.

The [source ledger](.review-inputs/cycle2-gsd-review-BcCzKo/source-grounding.json) quotes every enumerated current plan occurrence and records one verdict per reference. Unchanged cycle-1 supplemental source evidence is reused after verifying that all tracked changes from `282045ca` to `ad971bfe` are planning artifacts; new references receive bounded direct inspection. Direct corroboration is separate from the effective authority and does not establish signatures. The following complete reference list records the coverage limitations:

| Kind | Reference | Status / reason |
|---|---|---|
| path | `src/crud_views_experimental/navigation/__init__.py` | Planned new artifact or relocated output; excluded before execution |
| path | `src/crud_views_experimental/navigation/_diagnostics.py` | Planned new artifact or relocated output; excluded before execution |
| path | `src/crud_views_experimental/navigation/_identity.py` | Planned new artifact or relocated output; excluded before execution |
| path | `src/crud_views_experimental/navigation/_integration.py` | Planned new artifact or relocated output; excluded before execution |
| path | `src/crud_views_experimental/navigation/_render.py` | Planned new artifact or relocated output; excluded before execution |
| path | `src/crud_views_experimental/navigation/_resolver.py` | Planned new artifact or relocated output; excluded before execution |
| path | `src/crud_views_experimental/navigation/_routes.py` | Planned new artifact or relocated output; excluded before execution |
| path | `src/crud_views_experimental/templates/crud_views_experimental/navigation/children.html` | Planned new artifact or relocated output; excluded before execution |
| path | `src/crud_views_experimental/templates/crud_views_experimental/navigation/navbar.html` | Planned new artifact or relocated output; excluded before execution |
| path | `src/crud_views_experimental/templates/crud_views_experimental/navigation/node_content.html` | Planned new artifact or relocated output; excluded before execution |
| path | `src/crud_views_experimental/templates/crud_views_experimental/navigation/tree.html` | Planned new artifact or relocated output; excluded before execution |
| path | `src/crud_views_experimental/static/crud_views_experimental/navigation/navigation.css` | Planned new artifact or relocated output; excluded before execution |
| path | `src/crud_views_experimental/static/crud_views_experimental/navigation/tree.js` | Planned new artifact or relocated output; excluded before execution |
| path | `src/crud_views_experimental/templatetags/crud_views_experimental_navigation.py` | Planned new artifact or relocated output; excluded before execution |
| path | `src/crud_views_experimental/__init__.py` | Planned new artifact or relocated output; excluded before execution |
| path | `src/crud_views_experimental/apps.py` | Planned new artifact or relocated output; excluded before execution |
| path | `src/crud_views_experimental/templatetags/__init__.py` | Planned new artifact or relocated output; excluded before execution |
| path | `src/crud_views/apps.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/lib/settings.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `pyproject.toml` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `scripts/check_dist.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `scripts/check_navigation_dist.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `scripts/check_experimental_install.py` | Planned new artifact or relocated output; excluded before execution |
| path | `examples/bootstrap5/project/settings.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `examples/bootstrap5/project/navigation.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `examples/bootstrap5/project/templates/project/base.html` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `examples/bootstrap5/navigation_demo/views.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `examples/bootstrap5/navigation_demo/navigation.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `examples/bootstrap5/navigation_demo/templates/navigation_demo/crud_base.html` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `tests/test1/test_experimental_app.py` | Planned new artifact or relocated output; excluded before execution |
| path | `src/crud_views/locale/de/LC_MESSAGES/django.po` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/locale/de/LC_MESSAGES/django.mo` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views_experimental/locale/de/LC_MESSAGES/django.po` | Planned new artifact or relocated output; excluded before execution |
| path | `src/crud_views_experimental/locale/de/LC_MESSAGES/django.mo` | Planned new artifact or relocated output; excluded before execution |
| path | `src/crud_views/experimental/navigation/__init__.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/experimental/navigation/_diagnostics.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/experimental/navigation/_identity.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/experimental/navigation/_integration.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/experimental/navigation/_render.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/experimental/navigation/_resolver.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/experimental/navigation/_routes.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/templates/crud_views/experimental/navigation/children.html` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/templates/crud_views/experimental/navigation/navbar.html` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/templates/crud_views/experimental/navigation/node_content.html` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/templates/crud_views/experimental/navigation/tree.html` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/static/crud_views/experimental/navigation/navigation.css` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/static/crud_views/experimental/navigation/tree.js` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/templatetags/crud_views_experimental_navigation.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/experimental/__init__.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `check_navigations` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `_TOP_TEMPLATE` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `/home/alex/.codex/gsd-core/workflows/execute-plan.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `/home/alex/.codex/gsd-core/templates/summary.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `CLAUDE.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `.planning/PROJECT.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `.planning/ROADMAP.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-CONTEXT.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-ISSUE-425.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-RESEARCH.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-PATTERNS.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-VALIDATION.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `CrudViewsExperimentalConfig` | Planned new artifact or relocated output; excluded before execution |
| symbol/field | `AppConfig` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `test_core_omitted` | Planned new artifact or relocated output; excluded before execution |
| symbol/field | `test_enabled_discovery` | Planned new artifact or relocated output; excluded before execution |
| symbol/field | `test_declarations_before_settings` | Planned new artifact or relocated output; excluded before execution |
| symbol/field | `projectProhibitions` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views_object_detail/apps.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/lib/button_classes.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| qualified symbol | `CrudViewsConfig.ready` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `crud_views_button_class_defaults` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `CrudViewsConfig` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| CLI flag | `--offline` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| CLI flag | `--out-dir` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| CLI flag | `--no-deps` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| CLI flag | `--no-index` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| CLI flag | `--target` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `TemporaryDirectory` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| contract literal | `EXPERIMENTAL_ENABLED_OK` | Planned new artifact or relocated output; excluded before execution |
| contract literal | `CORE_OMITTED_OK` | Planned new artifact or relocated output; excluded before execution |
| path | `.nox/tests-3-12-django-6-0/bin/python` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `tests/test1/test_experimental_navigation_registry.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `tests/test1/test_i18n.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `save_as_mofile` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-01-SUMMARY.md` | Planned new artifact or relocated output; excluded before execution |
| path | `tests/test1/conftest.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `tests/test1/test_experimental_navigation.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `tests/test1/test_experimental_navigation_access.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `tests/test1/test_experimental_navigation_checks.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `tests/test1/test_experimental_navigation_costs.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `tests/test1/test_experimental_navigation_identity.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `tests/test1/test_experimental_navigation_preservation.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `tests/test1/test_experimental_navigation_rendering.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `tests/test1/test_alerts.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `tests/test1/test_button_classes.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `examples/bootstrap5/navigation_demo/tests.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `examples/bootstrap5/project/tests.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `tests/js/helpers/load.js` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `tests/js/runtime-contract.test.js` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `tests/browser/experimental-navigation.cjs` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `tests/browser/experimental-navigation.test.cjs` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `tests/browser/experimental_navigation_server.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `test_button_classes` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `test_alerts` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `test_i18n` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `test_registered_destination_tracer` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `examples/bootstrap5` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `.nox/examples-3-12-django-6-0/bin/python` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `tests/js/experimental-navigation.test.js` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| CLI flag | `--test` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-02-SUMMARY.md` | Planned new artifact or relocated output; excluded before execution |
| path | `examples/bootstrap5/navigation_demo/templates/navigation_demo/preview.html` | Planned new artifact or relocated output; excluded before execution |
| path | `examples/bootstrap5/navigation_demo/templates/navigation_demo/workflow.html` | Planned new artifact or relocated output; excluded before execution |
| path | `examples/bootstrap5/navigation_demo/templates/navigation_demo/history.html` | Planned new artifact or relocated output; excluded before execution |
| symbol/field | `QuestionnaireAnswer` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/lib/navbar.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `NavBar` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/lib/link_access.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `check_link_access` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `preview_pages` | Planned new artifact or relocated output; excluded before execution |
| symbol/field | `QuestionnaireAnswerPreviewView` | Planned new artifact or relocated output; excluded before execution |
| symbol/field | `QuestionnaireAnswerWorkflowView` | Planned new artifact or relocated output; excluded before execution |
| symbol/field | `QuestionnaireAnswerHistoryView` | Planned new artifact or relocated output; excluded before execution |
| symbol/field | `preview_questions` | Planned new artifact or relocated output; excluded before execution |
| symbol/field | `test_preview_saved_answers` | Planned new artifact or relocated output; excluded before execution |
| symbol/field | `test_preview_permissions` | Planned new artifact or relocated output; excluded before execution |
| path | `examples/bootstrap5/navigation_demo/models.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| qualified symbol | `QuestionnaireNavigationMixin.cv_navbar.items` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `QuestionnaireNavigationMixin` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `QuestionnaireAnswerDetailView` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `cv_key` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `cv_property_display` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| qualified symbol | `LinkAccess.ALLOWED` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `get_context_data` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `PageAnswer` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `select_related` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `known_ancestors` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `LinkAccess` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `is_answered` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `EXAMPLE_SOURCE_FILES` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-03-SUMMARY.md` | Planned new artifact or relocated output; excluded before execution |
| path | `examples/bootstrap5/project/features.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `docs/.pages` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `docs/reference/.pages` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `docs/experimental/.pages` | Planned new artifact or relocated output; excluded before execution |
| path | `docs/experimental/index.md` | Planned new artifact or relocated output; excluded before execution |
| path | `docs/experimental/navigation.md` | Planned new artifact or relocated output; excluded before execution |
| path | `tests/test1/test_experimental_navigation_docs.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `docs/reference/buttons.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `docs/reference/theme.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `docs/reference/javascript.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `docs/reference/experimental_navigation.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `DocRef` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `FeatureGroup` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `pgettext_lazy` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| contract literal | `experimental-navigation-top:link-section` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `test_documented_template_class_and_dom_inventories` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-04-SUMMARY.md` | Planned new artifact or relocated output; excluded before execution |
| path | `examples/bootstrap5/navigation_demo/templates/navigation_demo/help.html` | Planned new artifact or relocated output; excluded before execution |
| symbol/field | `QuestionAnswer` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `PageAnswerHelpView` | Planned new artifact or relocated output; excluded before execution |
| symbol/field | `QuestionAnswerHelpView` | Planned new artifact or relocated output; excluded before execution |
| path | `src/crud_views_object_detail/lib/views.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `ObjectDetailViewPermissionRequired` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/templates/crud_views/modal/content.html` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `cv_modal` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `cv_content_template` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `page_answer` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `test_help_instances` | Planned new artifact or relocated output; excluded before execution |
| symbol/field | `test_help_permissions` | Planned new artifact or relocated output; excluded before execution |
| path | `src/crud_views_object_detail/lib/mixins.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/lib/view/base.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `docs/reference/modals.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `cv_path` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `cv_header_template_code` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `UpdateView` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `ViewSet` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| contract literal | `X-CV-Modal` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/lib/ancestors.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-05-SUMMARY.md` | Planned new artifact or relocated output; excluded before execution |
| path | `README.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `CHANGELOG.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `docs/migrating-1.0.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `superpowers/notes/2026-11-30-questionnaire-navigation-api-draft.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `examples/bootstrap5/locale/de/LC_MESSAGES/django.po` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `examples/bootstrap5/locale/de/LC_MESSAGES/django.mo` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `examples/bootstrap5/test_i18n.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `tests/test1/test_experimental_navigation_inventory.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `docs/development/stability.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `test_experimental_sections_and_help_translations` | Planned new artifact or relocated output; excluded before execution |
| qualified symbol | `crud_views_experimental.navigation` | Planned new artifact or relocated output; excluded before execution |
| path | `.venv/bin/python` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `/tmp/cv-0656-docs-XXXXXX` | Planned new artifact or relocated output; excluded before execution |
| CLI flag | `--strict` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| CLI flag | `--site-dir` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-06-SUMMARY.md` | Planned new artifact or relocated output; excluded before execution |
| path | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-ACCEPTANCE.md` | Planned new artifact or relocated output; excluded before execution |
| symbol/field | `requiredCases` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `validateEvidence` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `examples/bootstrap5/navigation_demo/forms.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/static/crud_views/js/modal.js` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| CLI flag | `--check` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `noxfile.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| CLI flag | `--dry-run` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `/home/alex/.npm/_npx/705bc6b22212b352/node_modules/playwright` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `/home/alex/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `/tmp/cv-0656-browser-XXXXXX` | Planned new artifact or relocated output; excluded before execution |
| CLI flag | `--case` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| CLI flag | `--output` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `.nox/tests-3-12-django-4-2/bin/python` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `.nox/tests-3-12-django-5-2/bin/python` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `/tmp/cv-0656-final-docs-XXXXXX` | Planned new artifact or relocated output; excluded before execution |
| path | `src/crud_views_experimental` | Planned new artifact or relocated output; excluded before execution |
| path | `examples/bootstrap5/navigation_demo` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `examples/bootstrap5/project` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-07-SUMMARY.md` | Planned new artifact or relocated output; excluded before execution |
| field/ORM lookup | `questionnaire_answer_id` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| field/ORM lookup | `page__position` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| field/ORM lookup | `question__position` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| field | `cv_navbar` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| field/relation | `question_answers` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| method | `ready` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| field | `I18N_PACKAGES` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| field | `cv_action_label_template_code` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| field | `cv_action_short_label_template_code` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| field | `cv_context_action_label_mode` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| event | `hidden.bs.modal` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `test_export_source_selection_is_explicit_and_app_relative` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `test_workflow_optional_registration_recipe` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `test_navigation_demo_catalog_entries` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `test_navigation_demo_pages_render_german` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `test_help_presentation` | Planned new artifact or relocated output; excluded before execution |
| symbol/field | `test_translation_workflow_enrolls_experimental_app` | Planned new artifact or relocated output; excluded before execution |
| symbol/field | `NavItem` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `NavNode` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| symbol/field | `GNUTranslations` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| field | `INSTALLED_APPS` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| environment variable | `CV_ACCESS_RECORD_REQUESTS` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| environment variable | `CV_NAVIGATION_PYTHON` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| environment variable | `CV_NAVIGATION_PLAYWRIGHT` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| environment variable | `CV_NAVIGATION_CHROMIUM` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| environment variable | `PYTHONPATH` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `taskfile.yaml` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `settings_i18n.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `docs/development/i18n.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `tests/test1/test_button_classes_templates.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `tests/test1/test_theme_adoption_docs.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `examples/bootstrap5/project/test_navigation_logging.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/templates` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views_experimental/templates` | Planned new artifact or relocated output; excluded before execution |
| path | `docs/reference/index.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `docs/reference/settings.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `src/crud_views/lib/views/detail.py` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `mkdocs.yml` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| path | `AGENTS.md` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |
| field | `icon` | UNCHECKABLE: effective intel has no usable entry for this kind; direct evidence, if available, is in the ledger |

### Cross-Artifact Fact Drift

[Quoted comparisons and seam output](.review-inputs/cycle2-gsd-review-BcCzKo/cross-artifact-drift.json) cover ROADMAP success criteria against current plan truths, requirement IDs against `requirements: []`, and approved CONTEXT terms against plan usage. AC1–AC6 and the app/owner/Preview/Help/menu/no-alias terms have no contradictory paired facts. Added preservation and verification truths are not drift. No global requirement IDs are assigned; local AC/D/P56 decisions remain authoritative.

The phase-status seam returned `uncheckable`, reason `phase_not_in_roadmap`, with STATE “Ready to plan Phase 06.56” and no roadmap status. The decimal phase is otherwise resolved by the roadmap query, but no manual replacement status verdict is invented. This axis is uncheckable, not consistent. Lifecycle readiness has not been used as a blocker. No advisory cross-artifact drift finding contributes to the current review counts.

## Raw Reviewer Reports

## Claude Review (fable-review)

# Cross-AI Plan Review — Phase 06.56 — Cycle 2 (plans at `ad971bfe`)

**Verdict:** R1–R16 are all closed at plan level; no HIGH remains. I found two new MEDIUM gaps (plans 02 and 04/06) and one LOW (plan 01); each needs only a small plan edit.

**Method:** the repository was available and I read source read-only at HEAD `ad971bfe` (`git grep`, `sed`, file reads). I ran no product tests, edited nothing and spawned no agents. `PHASE/` below stands for `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/`.

## R1–R16 closure

| ID | Sev | Status | Evidence / signoff |
|---|---|---|---|
| R1 | HIGH | **CLOSED** | `PHASE/06.56-02-PLAN.md:128` assigns all three files with a four-way count matrix (142/160/160/178); `PHASE/06.56-04-PLAN.md:156` owns the count prose. A fresh sweep for `crud_views.experimental`, `crud_views/experimental` and `CrudViewsConfig.crud_views_button_class_defaults` found no consumer without an owner. `tests/test1/test_coverage_config.py:24-27` needs no edit, only the planned source-list addition. Signoff: ownership is complete; the remaining weakness is verification breadth (N2). |
| R2 | HIGH | **CLOSED** | Every hit for `experimental_navigation.md` is assigned. `buttons.md:335`, `index.md:36`, `javascript.md:34`, `settings.md:22,35,47`, `theme.md:232` and `reference/.pages:27` go to 04.2 (`PHASE/06.56-04-PLAN.md:154-156`). `features.py:883` and `project/tests.py:705` go to 04.1. `migrating-1.0.md:15,36`, `CHANGELOG.md:748` and the draft go to 06.1; `stability.md:155` and `test_experimental_navigation_inventory.py:163` go to 06.3. The strict MkDocs build (`PHASE/06.56-06-PLAN.md:185`) backstops any miss. |
| R3 | MED | CLOSED | `PHASE/06.56-01-PLAN.md:251` enrolls `taskfile.yaml:6`, `settings_i18n.py:11-19` and `docs/development/i18n.md`, with a named enrollment test in the 01.2 command. |
| R4 | MED | CLOSED | `PHASE/06.56-04-PLAN.md:119` and `PHASE/06.56-07-PLAN.md:107` cover all four consumers of the slot (`navbar.html:4,6,9`). The existing example helpers already accept `active` (`examples/bootstrap5/project/tests.py:960-976`). |
| R5 | MED | CLOSED | Real smoke run at `PHASE/06.56-02-PLAN.md:179`; real all-case run at `PHASE/06.56-07-PLAN.md:123`. The smoke path has no three-link assertion (that sits in `actions`, `tests/browser/experimental-navigation.cjs:311-312`), so it is runnable at wave 2. |
| R6 | MED | CLOSED | `PHASE/06.56-06-PLAN.md:147` names the `View` entry, the three-label assertion and the line-exact resync (`examples/bootstrap5/test_i18n.py:372,417-422,473`). |
| R7 | MED | CLOSED | `PHASE/06.56-06-PLAN.md:115` targets the Unreleased entry; `CHANGELOG.md:736,748` sit between `## Unreleased` (line 3) and `## 0.30.0` (line 1119). |
| R8 | LOW | CLOSED | `PHASE/06.56-01-PLAN.md:218` (allowlist comment) and `PHASE/06.56-06-PLAN.md:117` (`CLAUDE.md`, `mkdocs.yml`). `AGENTS.md -> CLAUDE.md` is a symlink, confirmed. |
| R9 | MED | CLOSED | I recounted the union of Python files across all seven plans: 44, and each appears in both Ruff commands (`PHASE/06.56-07-PLAN.md:176,178`). |
| R10 | LOW | CLOSED | `PHASE/06.56-07-PLAN.md:148,180,183`; the base hash resolves to `376c3635…`. |
| R11 | HIGH | **CLOSED** | `PHASE/06.56-05-PLAN.md:103`. I traced the mechanism: `cv_get_action_label_mode` falls to `target_default` when no map names the key (`src/crud_views/lib/view/base.py:507-517`), and that value is the target's `cv_context_action_label_mode` (`base.py:675,879`). The example sets no context map (`examples/bootstrap5/project/settings.py:158-170`), so `"label"` on the Help classes wins over the icon floor. `test_help_presentation` is in the 05.1 selector (`:113`). |
| R12 | LOW | CLOSED | 01.1 `read_first` lists the tracked old sources; the destination is read after creation (`PHASE/06.56-01-PLAN.md:218`). |
| R13 | MED | CLOSED | `PHASE/06.56-02-PLAN.md:130` scans both roots and adds a mutation on the real root (`tests/test1/test_alerts.py:23,390-392`). |
| R14 | MED | CLOSED | `PHASE/06.56-03-PLAN.md:111` (13 files) and `PHASE/06.56-05-PLAN.md:105` (14 files); both selectors include `source`. |
| R15 | MED | CLOSED | `PHASE/06.56-03-PLAN.md:109` keeps `icon=""` (the fallback at `src/crud_views/lib/navbar.py:114-116` is thereby avoided). |
| R16 | MED | CLOSED | `PHASE/06.56-07-PLAN.md:109`; focus is restored only inside `adapter.onHidden` (`src/crud_views/static/crud_views/js/modal.js:106-116`). |

## 06.56-01

**Summary.** Atomic relocation plus an installed-wheel tracer; the i18n enrollment is now included. Executable.

**Strengths.**
- The move pairs are fully enumerated, and the example's runtime consumers move in the same transaction.
- The tracer isolates the install (`-I -S`, no `.pth`, origin assertions). That matters here because the donor nox environment carries a stale installed 0.30.0.
- The `_TOP_TEMPLATE` pairing is named explicitly.

**Concerns.**
- **LOW — N3.** *Required property:* a task that rewrites the example's runtime wiring checks at its own boundary that the example still starts.
  - *Evidence:* 01.1 edits six example files and says this keeps "example startup coherent immediately" (`PHASE/06.56-01-PLAN.md:216`). Its only verify is the installer script (`:225`), whose children use minimal settings, not `project.settings`. The example first runs in wave 2.
  - *Hint:* add a source-mode `manage.py check` for the example to 01.1.

**Suggestions.**
- INFO: `tests/test1/test_coverage_config.py:24-27` requires the coverage source list to equal the *sorted* `src/` packages. Insert `crud_views_experimental` between `crud_views` and `crud_views_guardian`; a wrong order would otherwise surface only at 07.2.
- INFO: the tracer is not wired into nox or CI (`noxfile.py:224-231`). That is fine as one-time AC1 evidence and not required by scope.

**Risk.** Low to medium, from mechanical breadth and reliance on an offline `uv build` cache.

## 06.56-02

**Summary.** The consumer migration is complete by ownership. The task-boundary verification is narrower than the migration.

**Strengths.**
- All R1 and R13 files are owned.
- The count matrix is correct (142 core + 18 workflow + 18 experimental).
- The real smoke run now happens at this boundary.

**Concerns.**
- **MEDIUM — N2.** *Required property:* each test module migrated in 02.1 is executed at that boundary, as R5 required for the browser server.
  - *Evidence:* 02.1 migrates 17 files, but its commands (`PHASE/06.56-02-PLAN.md:138-147`) run one test of `test_experimental_navigation.py`, five other core modules, one `-k` of theme adoption, the logging test and a `-k` subset of `navigation_demo/tests.py`.
  - Not executed until 07.2: `test_experimental_navigation_access.py`, `_checks.py`, `_costs.py`, `_identity.py`, `_preservation.py`, and the rest of `test_experimental_navigation.py`.
  - First run only by later plans: `_rendering.py` (partially, by 04.1's `-k`) and `examples/bootstrap5/project/tests.py` (by 04.1).
  - These contain string and path targets that pass import but fail at run time:
    - `tests/test1/test_experimental_navigation_identity.py:305` (string monkeypatch target)
    - `tests/test1/test_experimental_navigation_rendering.py:277,491` (static finder path, config owner)
    - `examples/bootstrap5/project/tests.py:851-852` (static URL)
    - `examples/bootstrap5/navigation_demo/tests.py:534,682-685,893` (outside the `-k` subset)
  - The action also says "Update example import assertions only" (`:126`), which reads as excluding these static and template path assertions that 01.1's move invalidates.
  - *Hint:* run the seven non-docs navigation modules in full and the whole example suite with `-n 6`. Both should be green at wave 2, because the four-section changes come later. Reword "only" to cover path assertions.

**Suggestions.** None beyond N2.

**Risk.** Medium until N2 is fixed; a late red at 07.2 would send fixes back across four waves.

## 06.56-03

**Summary.** Four owner sections and a scoped, access-filtered Preview on existing seams. Executable.

**Strengths.**
- `cv_property_display=[]` passes E240, since the check rejects only `None` (`src/crud_views/lib/check.py:79-81`).
- The full-page template includes `view.cv_content_template` (`src/crud_views/templates/crud_views/view_detail.html`), so the sibling shape works.
- NavBar selection needs no change (`src/crud_views/lib/navbar.py:118-119`).
- The source inventory is verified where it is produced.

**Concerns.** None actionable.

**Suggestions.**
- INFO: 03.1 implements the filtering, while the named `test_preview_*` cases are assigned to 03.2 (`PHASE/06.56-03-PLAN.md:138`), although 03.1 is `tdd="true"` and selects `-k preview`. Stating that 03.1 writes the readout tests first would remove the ambiguity.

**Risk.** Low.

## 06.56-04

**Summary.** Catalogue regroup, slot change and guide move, with R1, R2 and R4 folded in. One content gap remains (N1, shared with plan 06).

**Strengths.**
- The slot change is minimal.
- The example navbar is `navbar-dark bg-dark` (`examples/bootstrap5/project/templates/project/nav.html:3`), so `active` gives the chosen emphasis with no underline.
- All five reference backlinks and the exact tests are owned.

**Concerns.**
- **MEDIUM — N1 (plans 04 and 06).** *Required property:* the guide section that the demo links to describes the delivered example.
  - *Evidence:* `docs/reference/experimental_navigation.md:464-466` says "real detail/update/review routes" and `:472-473` says "permission-aware View/Edit/Review links".
  - 04.2 moves "the entire current guide" and updates imports, paths, links and activation (`PHASE/06.56-04-PLAN.md:154`), but not this prose. It also runs in wave 3, before Help exists.
  - Plan 06 lists the guide only as `read_first` (`PHASE/06.56-06-PLAN.md:107`); it is absent from `files_modified` (`:7-21`). 06.1 synchronizes only the superpowers draft (`:113`).
  - The DocRef anchor `questionnaire-answer-example` (`examples/bootstrap5/project/features.py:879-885`) lands on this section, so the AC2 demo-to-guide link would arrive at stale text.
  - *Hint:* add `docs/experimental/navigation.md` to 06.1 and rewrite that section for the four owner sections, context Edit and Help.

**Suggestions.**
- INFO: four-group assertions in `examples/bootstrap5/project/tests.py:887-890,984-990,1077` and the ordered inventory at `:757-770` are not named in 04.1, but its `-k` selects them, so they are caught at the boundary.

**Risk.** Low to medium.

## 06.56-05

**Summary.** Help as modal-capable ObjectDetail siblings, with explicit label presentation and full guard tests. Executable.

**Strengths.**
- The R11 mechanism is correct (see the closure table).
- `cv_modal_supported = True` on the mixin (`src/crud_views_object_detail/lib/mixins.py:24`).
- The modal template selection and `Vary` header come from stock dispatch (`src/crud_views/lib/view/base.py:326-338`).
- Help views inherit the Read family, so no `actions` entry is needed.

**Concerns.** None.

**Suggestions.** None.

**Risk.** Low.

## 06.56-06

**Summary.** Release and migration guidance, German reconciliation, and the exact inventory with a strict docs build. Executable apart from its share of N1.

**Strengths.**
- R6, R7 and R8 are concrete.
- Inventory mutations and archive negatives are retained.
- The strict build catches residual broken links and anchors.

**Concerns.**
- **MEDIUM — N1.** See plan 04; plan 06 is the natural owner, after 05.

**Suggestions.**
- INFO: the old path is itself unreleased (`CHANGELOG.md:736` is under Unreleased). Scope the new Breaking entry to adopters of unreleased main, so it reads consistently with the amended #423 entry.

**Risk.** Low.

## 06.56-07

**Summary.** Browser witnesses run at the producing task; terminal gates are complete and scoped. Executable.

**Strengths.**
- The real all-case run sits in 07.1.
- The hide and focus wait is event-driven.
- Both Ruff gates cover all 44 files.
- Whitespace checks are restricted to phase-owned paths.
- Limits are stated honestly.

**Concerns.** None actionable.

**Suggestions.** None. The commands depend on local `.nox/*` environments, which `task test` deletes (`taskfile.yaml:76-80`); that is an execution-environment note only.

**Risk.** Medium, inherent to a real-browser run; it is mitigated by the wave-2 smoke.

## Cross-plan notes

- The wave topology is sound. Plans 03 and 04 have disjoint writes, and each cross-plan test dependency I traced resolves in order.
- Intermediate red windows are documented and each has a closing task:
  - docs and inventory modules, waves 1–5;
  - example German line occurrences, waves 3–5.
- N2 is the only place where "documented red" hides checks that should be green.

## Overall execution readiness

**Ready to execute after two small plan edits.** Widen the 02.1 verification (N2), and give the guide's example section an owner in 06.1 (N1). N3 and the INFO items are optional.

---

## OpenCode Review (grok-review)

I'll verify R1–R16 against the revised plans and the current source, starting with the cited files and plan tasks.
R1–R16 are closed in the revised plans. Execution is blocked by one new HIGH: example and finder tests still pin moved static paths, and the producing verify commands will run those assertions.

## R1–R16 closure

| ID | Status | Evidence |
|---|---|---|
| R1 | CLOSED | `06.56-02-PLAN.md:126` assigns `test_button_classes_templates.py`, `test_theme_adoption_docs.py`, and `project/test_navigation_logging.py`, with focused verifies at `:143` and the logging command. `06.56-04-PLAN.md:154` reconciles 142/160/160/178 with `CrudViewsExperimentalConfig`. Counts match `apps.py:12-29` (18) plus the existing 142/18 split in `test_theme_adoption_docs.py:440-443`. |
| R2 | CLOSED | `06.56-04-PLAN.md:154` owns `docs/reference/index.md` and `settings.md` and retargets the five-page assertion in `test_experimental_navigation_docs.py:341-346`. |
| R3 | CLOSED | `06.56-01-PLAN.md` task 01.2 enrolls `taskfile.yaml:6`, `settings_i18n.py:11-19`, and `docs/development/i18n.md:15-23` and adds `test_translation_workflow_enrolls_experimental_app`. |
| R4 | CLOSED | `navbar.html:4-9` shares `link-section`. `06.56-04-PLAN.md` task 04.1 covers top, toggle, dropdown, and group consumers. `06.56-07-PLAN.md` task 07.1 observes closed and open menus. `active` on the existing `nav-link dropdown-toggle` (`apps.py:19`) is the approved slot. |
| R5 | CLOSED | `06.56-02-PLAN.md` task 02.2 runs existing `--case smoke` after the path move. `06.56-07-PLAN.md` task 07.1 runs `--case all` and reconciles `experimental-navigation.cjs:311-312`. Smoke returns before that assertion (`experimental-navigation.cjs:185-212`). |
| R6 | CLOSED | `06.56-06-PLAN.md` task 06.2 retargets `test_i18n.py:372` and `:473`, resyncs occurrence lines at `:417-422`, and selects `test_navigation_demo_catalog_entries` and `test_navigation_demo_pages_render_german`. |
| R7 | CLOSED | `06.56-06-PLAN.md` task 06.1 amends the Unreleased `#423` entry at `CHANGELOG.md:736-748` and excludes it from the historical-text allowance. |
| R8 | CLOSED | `06.56-01-PLAN.md` task 01.1 updates `scripts/check_dist.py:31`. `06.56-06-PLAN.md` task 06.1 updates `CLAUDE.md:7-13` once (`AGENTS.md` is a symlink) and `mkdocs.yml:3-4`. |
| R9 | CLOSED | `06.56-07-PLAN.md` task 07.2 runs `ruff check` and `ruff format --check` over the same 44 phase-owned Python paths, including `conftest.py`, `test_alerts.py`, `test_button_classes.py`, and `settings_i18n.py`. |
| R10 | CLOSED | Task 07.2 stages only `ACCEPTANCE.md` and `VALIDATION.md`, then checks `376c363…HEAD` and `git diff --check HEAD` on phase-owned paths. |
| R11 | CLOSED | `cv_context_action_label_mode` exists (`base.py:155-159`). Label mode skips icon-only failure (`button_data.py:159-161,198-199`; `action.html:8`). `06.56-05-PLAN.md` task 05.1 sets Help labels and `"label"`, and `test_help_presentation` renders under the example floor (`settings.py:166-168`). |
| R12 | CLOSED | `06.56-01-PLAN.md` task 01.1 `read_first` lists the existing move source and inspects the destination after creation. |
| R13 | CLOSED | `test_alerts.py:23,390-392` scans only `src/crud_views/templates`. Task 02.1 adds `src/crud_views_experimental/templates` and a negative copy of that root. |
| R14 | CLOSED | Current tuple is 10 files (`views.py:19-30`; `tests.py:608-626`). Tasks 03.1 and 05.1 set 13 then 14 and select `source`. |
| R15 | CLOSED | `icon=""` is preserved because fallback is only `icon is None` (`navbar.py:114-116`). Task 03.1 keeps `icon=""` and distinct content headings. |
| R16 | CLOSED | Focus returns inside `adapter.onHidden` (`modal.js:109-113`), which listens for `hidden.${prefix}.modal` (`adapters.js:37,55`). The example prefix is `bs`. Task 07.1 waits for `hidden.bs.modal` and restored focus before draft/URL asserts. |

## 06.56-01

**Summary:** The direct app move, installed-wheel tracer, and catalogue enrollment are executable and bounded.

**Strengths:** Omitted and enabled processes are separate. `_TOP_TEMPLATE` moves with the templates. R3 and R12 are concrete tasks, not ledger claims.

**Concerns:** None.

**Suggestions:** None.

**Risk Assessment:** Low. The tracer is one-way, as P56-03 already approves.

## 06.56-02

**Summary:** Named R1/R13 consumers and the smoke boundary are assigned. The example-test instruction then excludes the static assertions those verifies execute.

**Strengths:** Default-count matrix, logger string, and real experimental-template scan are explicit. Smoke is a real server run, not only `node --check`.

**Concerns:**
- **HIGH.** Required property: every assertion the producing verify runs against a moved static or template path is updated in that task. Evidence: task 02.1 says “Update example import assertions only” (`06.56-02-PLAN.md:126`) while its verify (`:143`) selects `test_render_tree_placement_controls_and_bare_update_link` and `test_navigation_source_panels_render_actual_selected_files[question_answer-update]`. Those assert `/static/crud_views/experimental/navigation/navigation.css` and `tree.js` (`navigation_demo/tests.py:273-279,682-685`). Plan 01 already retargets `base.html:37` and `crud_base.html:62`, so the rendered URLs change before this verify. The same exclusion leaves `project/tests.py:851-852`, which `06.56-04-PLAN.md:128` selects via `-k navigation`. `test_tree_keeps_assets_explicitly_opt_in` still calls `finders.find("crud_views/experimental/navigation/...")` (`test_experimental_navigation_rendering.py:277`) and is outside both focused selectors, so it fails at the 07.2 suite. Fix hint: in 02.1, retarget those static and template strings with the imports, and add the finder test to that task’s verify.

**Suggestions:** None beyond that assignment.

**Risk Assessment:** High until that contradiction is removed. The rest of the migration task is sound.

## 06.56-03

**Summary:** Four label-only owner sections, saved Preview, and the source inventory are specified against the current tests.

**Strengths:** `icon=""` matches `navbar.py:114-116`. The 10-to-13 source tuple matches `tests.py:608-626`. Child-read filtering uses the real `check_link_access` signature (`link_access.py:33`).

**Concerns:** None of its own. It inherits the 02.1 static-path failure because its selector also matches `update`.

**Suggestions:** None.

**Risk Assessment:** Low once 02.1 retargets asset assertions.

## 06.56-04

**Summary:** Catalogue, guide move, backlinks, and shared `link-section` coverage close R1/R2/R4.

**Strengths:** `../experimental/navigation.md` is the correct relative target from `docs/reference/`. Open-dropdown `dropdown-item active` is an explicit consequence of `navbar.html:9` plus `apps.py:16-18`, not a new key.

**Concerns:** None of its own. `06.56-04-PLAN.md:128` will fail on `project/tests.py:851-852` unless 02.1 updates that assertion first.

**Suggestions:** None.

**Risk Assessment:** Medium only through the 02.1 gap.

## 06.56-05

**Summary:** Help is a normal modal-capable detail sibling with an explicit label-only action.

**Strengths:** `cv_context_action_label_mode="label"` is a real target seam (`base.py:155-159`) and label mode does not render the inherited detail icon (`action.html:8`). Header code can interpolate `object` (`base.py:1168-1169`). The 14-file inventory follows 03.1.

**Concerns:** None.

**Suggestions:** None.

**Risk Assessment:** Low.

## 06.56-06

**Summary:** Migration notes, German resync, and inventory ownership match the cited current files.

**Strengths:** Unreleased `#423` is named separately from released history. Occurrence checks stay line-exact (`test_i18n.py:417-422`). `CLAUDE.md` is edited once.

**Concerns:** None.

**Suggestions:** None.

**Risk Assessment:** Low.

## 06.56-07

**Summary:** Browser lifecycle, Ruff, and whitespace gates match the revised findings. They do not repair the static-path miss.

**Strengths:** `hidden.bs.modal` matches `adapters.js:37,55` and `modal.js:109-113`. Ruff’s 44 paths equal the phase-owned Python set. Whitespace includes staged evidence without sweeping unrelated dirt.

**Concerns:** None new. The full example and core suites at 07.2 will still hit the unassigned static assertions if 02.1 is executed as written.

**Suggestions:** None.

**Risk Assessment:** Low for its own gates. Not a substitute for the 02.1 fix.

## Cross-plan

Plans 03 and 04 still have disjoint writes. Waves and approved choices are unchanged. The new gap is an executable contradiction inside 02.1, not a design reopen.

**Execution readiness:** Not ready. Close the static-path assertion assignment in 02.1, including the finder test and `project/tests.py:851-852`, before execution.

---

## OpenCode Review (gemini-review)

# Independent Cross-AI Plan Review — Phase 06.56 — Cycle 2 (`ad971bfe`)

Reviewed read-only against commit `ad971bfe`. No repository files were modified and no product test suites were executed.

## R1–R16 Closure Verification

All 16 prior actionable findings (`R1`–`R16`, including all three `HIGH` findings `R1`, `R2`, and `R11`) are **CLOSED** in the revised plans at `ad971bfe`.

| ID | Prior Severity | Verdict | Plan Task / Action / Verification Evidence | Source Grounding & Explicit Signoff |
|---|---|---|---|---|
| **R1** | HIGH | **CLOSED** (Signed off) | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-02-PLAN.md:27-29,103,128,140,145,148` assigns `tests/test1/test_button_classes_templates.py`, `tests/test1/test_theme_adoption_docs.py` (runtime setup/counts), and `examples/bootstrap5/project/test_navigation_logging.py` with focused pytest checks. `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-04-PLAN.md:18-23,138,156,166` assigns the `142` / `160` / `160` / `178` optional-app count prose in `docs/reference/{buttons,theme,settings}.md` and runs the full `tests/test1/test_theme_adoption_docs.py` module. | Confirmed against `tests/test1/test_button_classes_templates.py:17,64-66,126-173,201-205`, `tests/test1/test_theme_adoption_docs.py:14,39-46,386-391,427-444`, `docs/reference/buttons.md:329-335,365-367`, `docs/reference/theme.md:281`, and `examples/bootstrap5/project/test_navigation_logging.py:13,15`. Splitting runtime migration (`02.1`, wave 2) from prose assertions (`04.2`, wave 3) avoids an intermediate failure against unedited docs while ensuring full-module verification in `04.2` and `07.2`. |
| **R2** | HIGH | **CLOSED** (Signed off) | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-04-PLAN.md:21-22,138,140-141,156,164-167` adds `docs/reference/index.md` and `docs/reference/settings.md` to Task `04.2`, retargets all five reference backlinks to `../experimental/navigation.md` (preserving anchors), updates exact link assertions in `tests/test1/test_experimental_navigation_docs.py` and `tests/test1/test_theme_adoption_docs.py`, and executes both test files. | Confirmed against `docs/reference/index.md:36`, `docs/reference/settings.md:22,35,47`, `docs/reference/buttons.md:335`, `docs/reference/theme.md:232`, `docs/reference/javascript.md:34`, `tests/test1/test_experimental_navigation_docs.py:341-346`, and `tests/test1/test_theme_adoption_docs.py:46,65`. No other current `docs/reference/*.md` file links to `experimental_navigation.md`. |
| **R3** | MEDIUM | **CLOSED** | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-01-PLAN.md:42-44,70,121,233,251,256,259` enrolls `crud_views_experimental` in `taskfile.yaml`, `settings_i18n.py`, and `docs/development/i18n.md`, and adds `test_translation_workflow_enrolls_experimental_app` in `tests/test1/test_experimental_app.py`. | Confirmed against `taskfile.yaml:6,102-115`, `settings_i18n.py:11-19`, and `docs/development/i18n.md:15-24,58-64,78-80,181,208`. |
| **R4** | MEDIUM | **CLOSED** | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-04-PLAN.md:35,119,124,130` adds server assertions across all four `experimental-navigation-top:link-section` consumers (top links, toggles, dropdown links, group spans). `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-07-PLAN.md:107,116,123,182` inspects both closed and open dropdown states in `menu-section-active` and `<human-check>`. | Confirmed against `src/crud_views/templates/crud_views/experimental/navigation/navbar.html:4,6,9`, `src/crud_views/experimental/navigation/_identity.py:67-68`, and Bootstrap 5.3.3 `.dropdown-item.active` (`#fff` on `#0d6efd`, contrast ratio `4.50:1`, satisfying `tests/browser/experimental-navigation.cjs:140`). |
| **R5** | MEDIUM | **CLOSED** | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-02-PLAN.md:168,172,179-180` runs `--case smoke` at Task `02.2`. `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-07-PLAN.md:23,111,116,123-124,142` reconciles the inherited 3-link assertion and runs `--case all` at Task `07.1`, with `07.2` reusing only a hash-matched receipt. | Confirmed against `tests/browser/experimental-navigation.cjs:185-272` (`smoke` exits at line `272` before the `['detail', 'update', 'review']` loop at lines `298-312`), so `--case smoke` is compatible with Wave 2 state prior to Plan 03. |
| **R6** | MEDIUM | **CLOSED** | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-06-PLAN.md:31,147,152,155-157` removes/retargets the obsolete `"View"` requirement on `navigation_demo/views.py`, updates the German owner-row expectation to the four sections, adds R11/R15 strings, and resynchronizes exact PO filenames and line numbers without relaxing line-exact checks. | Confirmed against `examples/bootstrap5/test_i18n.py:371-372,417-422,473`. The `-k "experimental_sections_and_help_translations or navigation"` selector executes `test_navigation_demo_catalog_entries`, `test_navigation_demo_pages_render_german`, and the new test together. |
| **R7** | MEDIUM | **CLOSED** | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-06-PLAN.md:31,98,115,122,125` explicitly amends the `Unreleased` `#423` `### Added` entry in `CHANGELOG.md` alongside adding the `#425` `### Breaking` entry and `docs/migrating-1.0.md` section, and verifies via `tests/test1/test_experimental_navigation_docs.py`. | Confirmed against `CHANGELOG.md:3,736-750` and `tests/test1/test_experimental_navigation_docs.py:398-418`. |
| **R8** | LOW | **CLOSED** | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-01-PLAN.md:28,179,218` updates `scripts/check_dist.py`'s package-count comment; `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-06-PLAN.md:20-21,98,117,122` updates `CLAUDE.md` (editing the `AGENTS.md` symlink target once) and `mkdocs.yml`. | Confirmed against `scripts/check_dist.py:31`, `CLAUDE.md:7-13`, and `mkdocs.yml:3-4`. |
| **R9** | MEDIUM | **CLOSED** | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-07-PLAN.md:22,146,153,176-179` runs both `ruff check` and `ruff format --check` across all 44 phase-modified Python files. | Verified exact set equality between the 44 `.py` paths across all seven plans' `files_modified` lists and both Ruff commands at `06.56-07-PLAN.md:176,178`. |
| **R10** | LOW | **CLOSED** | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-07-PLAN.md:22,148,153,180,183-184` stages only `06.56-ACCEPTANCE.md` and `06.56-VALIDATION.md` and runs both `git diff --check 376c363557f1b11fd0f874c1b45ac07cfd4f6ae9..HEAD -- ...` and `git diff --check HEAD -- ...` scoped to all 104 phase-owned paths. | Verified commit `376c363557f1b11fd0f874c1b45ac07cfd4f6ae9` exists in git history and the 104-path union in `06.56-07-PLAN.md:180,183` equals `files_modified ∪ files_deleted` across Plans `01`–`07`. |
| **R11** | HIGH | **CLOSED** (Signed off) | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-05-PLAN.md:21,71,103,105,110,113-115` configures translated `cv_action_label_template_code` / `cv_action_short_label_template_code` (`Help`) and `cv_context_action_label_mode = "label"` on `PageAnswerHelpView` and `QuestionAnswerHelpView`, plus `test_help_presentation` under strict icon-only defaults. | Confirmed against `src/crud_views/lib/view/base.py:159,517,675,879`, `src/crud_views/lib/view/buttons.py:437-445`, `src/crud_views/lib/views/detail.py:16-19`, and `examples/bootstrap5/project/settings.py:168`. `cv_context_action_label_mode = "label"` is the exact existing `#269` target-level override, preventing `Detail` caption/icon inheritance and avoiding `viewset.W292` warnings. |
| **R12** | LOW | **CLOSED** | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-01-PLAN.md:180-210,218` removes `src/crud_views_experimental/navigation/__init__.py` from `<read_first>`, reading existing sources before relocation and inspecting the destination after creation. | Verified topologically across all 15 tasks in Plans `01`–`07`: every `<read_first>` path exists prior to task start. |
| **R13** | MEDIUM | **CLOSED** | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-02-PLAN.md:39,130,135,140` extends `tests/test1/test_alerts.py` to scan both `src/crud_views/templates` and `src/crud_views_experimental/templates`, retains only the single relocated navbar allowance, and adds a negative mutation test over a copy of the shipped experimental template root. | Confirmed against `tests/test1/test_alerts.py:23,25-32,378-431`. Both roots contain allowed native dropdown templates (`actions_menu*.html`/`language_selector.html` in core; `navbar.html` in experimental), satisfying `assert matches` at `test_alerts.py:385` for both roots. |
| **R14** | MEDIUM | **CLOSED** | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-03-PLAN.md:22,111,116,120` updates `EXAMPLE_SOURCE_FILES` (13 files), registered owner keys, and source-panel rendering tests with `or source` in `-k`. `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-05-PLAN.md:20,105,110,114` updates `EXAMPLE_SOURCE_FILES` (14 files), child `help` keys, and direct Help source-panel checks with `or source` in `-k`. | Confirmed against `examples/bootstrap5/navigation_demo/tests.py:608-634,695-718`. |
| **R15** | MEDIUM | **CLOSED** | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-03-PLAN.md:22,109,116,120` preserves `icon=""` on all four `NavItem`s and assigns distinct translated section headings for Preview/Workflow/History while keeping the shared owner header and root Detail header. | Confirmed against `examples/bootstrap5/navigation_demo/views.py:52-54`, `src/crud_views/lib/navbar.py:114-116`, and `src/crud_views/lib/views/detail.py:14,19`. |
| **R16** | MEDIUM | **CLOSED** | `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-07-PLAN.md:23,109,116,123` registers a `hidden.bs.modal` completion listener before closing Help and waits on bounded event/DOM conditions for completed hide and focus return before asserting focus, draft, checkbox, and URL. | Confirmed against `src/crud_views/static/crud_views/js/modal.js:109-114`, where `cvModalRestore(target, session.modal)` runs inside `adapter.onHidden`. |

---

## 06.56-01

### Summary
Relocates experimental navigation into the bundled `crud_views_experimental` Django app within the existing wheel (`D-01`, `D-02`, `P56-03`), removes core startup check/default registration (`src/crud_views/apps.py:11-39`), updates immediate example runtime imports/templates/assets atomically, introduces an isolated installed-wheel tracer (`scripts/check_experimental_install.py`) and fresh-process lifecycle/German-catalogue tests (`tests/test1/test_experimental_app.py`), and enrolls `crud_views_experimental` in the i18n maintenance workflow (`R3`, `R8`, `R12`).

### Strengths
- **Clean ownership cutover (`src/crud_views/lib/button_classes.py:210-223`):** Moving `crud_views_button_class_defaults` and `check_navigations` registration onto `CrudViewsExperimentalConfig` (`06.56-01-PLAN.md:212`) reuses existing `apps.get_app_configs()` discovery without adding settings fields or shims.
- **True installed-wheel isolation (`06.56-01-PLAN.md:214`):** `scripts/check_experimental_install.py` builds into a fresh temporary directory, runs `check_dist.py` and `check_navigation_dist.py`, installs with `--no-deps --no-index --target`, launches `-I -S` child processes outside the checkout without `PYTHONPATH`, and verifies installed file origins (`crud_views.__init__` as a regular package prevents fallback into any donor `site-packages/crud_views`).
- **Complete i18n maintenance enrollment (`06.56-01-PLAN.md:251`):** `taskfile.yaml:6`, `settings_i18n.py:11-19`, and `docs/development/i18n.md:15-24` are updated and guarded by `test_translation_workflow_enrolls_experimental_app`.

### Concerns
None (`0` HIGH, `0` MEDIUM, `0` LOW).

### Suggestions
- **INFO — Remove leftover untracked `__pycache__` directories under `src/crud_views/experimental/` during relocation:** Tracked `.py` files are deleted (`06.56-01-PLAN.md:45-60`), while local `src/crud_views/experimental/__pycache__/` and `src/crud_views/experimental/navigation/__pycache__/` exist in the working tree. Removing those untracked directories alongside the move prevents Python's PEP 420 loader from treating empty `src/crud_views/experimental` directories as implicit namespace packages in `PYTHONPATH=src:.` runs.

### Risk Assessment
**Low.** The atomic move + example runtime update keeps Django startup valid at the Wave 1 commit boundary while proving `AC1` on a real built wheel immediately.

---

## 06.56-02

### Summary
Migrates all Python, Vitest, and Playwright test/provenance consumers to `crud_views_experimental` (`06.56-02-PLAN.md:7-29`), including the three Round 1 consumer modules (`R1`), dual-root native-attribute template scanning (`R13`), and a real Wave 2 browser `--case smoke` verification (`R5`).

### Strengths
- **Complete consumer coverage (`06.56-02-PLAN.md:126-130`):** Covers `tests/test1/conftest.py:59-80`, all behavioral `test_experimental_navigation*.py` suites, `tests/test1/test_button_classes.py:169,367,454,534`, `tests/test1/test_button_classes_templates.py:64-66,201-205`, `tests/test1/test_theme_adoption_docs.py:427-444` (runtime 4-way matrix `142/160/160/178`), `tests/test1/test_i18n.py:52-58,150-215`, and `examples/bootstrap5/project/test_navigation_logging.py:13`.
- **Non-vacuous guard preservation (`06.56-02-PLAN.md:130`):** Expanding `tests/test1/test_alerts.py:23,390-392` to scan both `src/crud_views/templates` and `src/crud_views_experimental/templates` with a shipped-root copy mutation test preserves `ALRT-04` enforcement on relocated templates.
- **Wave-appropriate browser verification (`06.56-02-PLAN.md:168,179`):** Executing `--case smoke` validates relocated `/static/crud_views_experimental/navigation/tree.js` delivery and `sourceHashes()` (`tests/browser/experimental-navigation.cjs:71,92-98,700-702`) without prematurely triggering the `actions` 3-link check (`experimental-navigation.cjs:311-312`).

### Concerns
None (`0` HIGH, `0` MEDIUM, `0` LOW).

### Suggestions
None.

### Risk Assessment
**Low.** Every migrated test module and JS/browser harness path has a focused verification command at the Wave 2 boundary.

---

## 06.56-03

### Summary
Replaces the questionnaire owner `NavBar` items (`View · Edit · Review`) with label-only `Detail · Preview · Workflow · History` (`D-04`, `D-06`, `R15`), adds `QuestionnaireAnswerPreviewView` with an owner-scoped, detail-access-filtered saved-answer readout (`D-05`, `P56-02`), adds illustrative `Workflow` and sample `History` sibling views, keeps `Edit` in the current object's context toolbar, and updates the 13-file `EXAMPLE_SOURCE_FILES` inventory (`R14`).

### Strengths
- **Bounded, non-leaking Preview projection (`06.56-03-PLAN.md:107,138`):** Queries `PageAnswer` scoped to `self.object.pk` ordered by `("page__position", "pk")` with `Prefetch` on `question_answers` ordered by `("question__position", "pk")`, filters through `check_link_access` (`src/crud_views/lib/link_access.py:16-39`) with `known_ancestors=(page, owner)`, strips only to test blankness (`Not answered` independent of `is_answered`), and leaves `examples/bootstrap5/navigation_demo/navigation.py` untouched.
- **Exact selection and presentation preservation (`06.56-03-PLAN.md:105,109`):** Reuses `src/crud_views/lib/navbar.py:114-119` with `icon=""` on all four `NavItem`s so descendant edit pages select no owner `NavBar` item while retaining the tree's active question.

### Concerns
None (`0` HIGH, `0` MEDIUM, `0` LOW).

### Suggestions
None.

### Risk Assessment
**Low.** Write set (`examples/bootstrap5/navigation_demo/{views.py,tests.py,templates/navigation_demo/{preview,workflow,history}.html}`) is completely disjoint from parallel Wave 3 Plan `06.56-04`.

---

## 06.56-04

### Summary
Adds the top-level `Experimental` group to `examples/bootstrap5/project/features.py` (`D-03`), updates `experimental-navigation-top:link-section` in `src/crud_views_experimental/apps.py` to Bootstrap `"active"` (`P56-01`, `R4`), moves `docs/reference/experimental_navigation.md` to `docs/experimental/navigation.md` with `docs/experimental/{.pages,index.md}`, retargets all five `docs/reference/` backlinks (`R2`), and updates optional-app default-count documentation and full `test_theme_adoption_docs.py` checks (`R1`).

### Strengths
- **Minimal, idiomatic `P56-01` mechanism (`06.56-04-PLAN.md:117,119`):** Changing `experimental-navigation-top:link-section` from `"fw-medium text-decoration-underline"` to `"active"` uses the existing class slot in `navbar.html:4,6,9`, preserving `aria-current="page"` for exact pages only and hidden `"Current section"` screen-reader text.
- **Complete reciprocal link coverage (`06.56-04-PLAN.md:117,154-156`):** Preserves `#questionnaire-answer-example` and the `!!! example "Try it live"` box required by `examples/bootstrap5/test_doc_links.py:118-148`, while updating all five reference pages checked by `tests/test1/test_experimental_navigation_docs.py:341-346`.

### Concerns
None (`0` HIGH, `0` MEDIUM, `0` LOW).

### Suggestions
None.

### Risk Assessment
**Low.** Disjoint from Plan `06.56-03` in Wave 3, and both `test_experimental_navigation_docs.py` and `test_theme_adoption_docs.py` run in full at Task `04.2`.

---

## 06.56-05

### Summary
Adds read-only modal-capable `PageAnswerHelpView` and `QuestionAnswerHelpView` (`cv_key = cv_path = "help"`, `cv_modal = True`, `cv_property_display = []`, `cv_context_action_label_mode = "label"`) sharing `examples/bootstrap5/navigation_demo/templates/navigation_demo/help.html` (`D-07`, `AC5`, `R11`, `R14`), with parametrized direct and modal authorization, coordinate-mismatch, escaping, and non-writing tests.

### Strengths
- **Zero-abstraction modal + full-page composition (`06.56-05-PLAN.md:101,103`):** Reuses `ObjectDetailViewPermissionRequired` (`src/crud_views_object_detail/lib/views.py:6-11`), `CrudView.get_template_names()` / `dispatch()` (`src/crud_views/lib/view/base.py:326-338`), `crud_views/modal/content.html`, and `#269`'s `cv_context_action_label_mode = "label"` (`src/crud_views/lib/view/base.py:159,517`) while keeping `UpdateView` an ordinary form.
- **Thorough authorization matrix (`06.56-05-PLAN.md:132`):** Covers anonymous, inactive, missing target `view` perm, each missing ancestor `view` perm, nonexistent PKs, cross-owner/cross-page forged coordinates, hostile instance titles, and read-only user toolbars across both `X-CV-Modal: true` and direct GET requests.

### Concerns
None (`0` HIGH, `0` MEDIUM, `0` LOW).

### Suggestions
- **INFO — Snippet header syntax for `makemessages` and `examples/bootstrap5/test_i18n.py:421`:** Setting `cv_header_template_code = _("Help for {{ object }}")` on the Help views (matching the established `docs/reference/nested.md:128` / `tests/test1/test_snippet_docs.py:13` pattern) evaluates lazily per request in `render_snippet` (`src/crud_views/lib/view/base.py:590-593`), autoescapes `{{ object }}` (`PageAnswer.__str__` / `QuestionAnswer.__str__` in `navigation_demo/models.py:63-64,83-84`), extracts cleanly via `makemessages`, and satisfies `f'_("{msgid}")'` in `examples/bootstrap5/test_i18n.py:421`.

### Risk Assessment
**Low.** Sequenced in Wave 4 after Plan `06.56-03` so `views.py`, `EXAMPLE_SOURCE_FILES`, and `navigation_demo/tests.py` have single-writer serial ownership.

---

## 06.56-06

### Summary
Updates `README.md`, `CHANGELOG.md` (both the new `#425` `### Breaking` entry and the existing `Unreleased` `#423` `### Added` entry, `R7`), `docs/migrating-1.0.md`, `CLAUDE.md` and `mkdocs.yml` (`R8`), the maintained questionnaire API draft, German example translations and exact PO occurrences (`R6`), `docs/development/stability.md`, `tests/test1/test_experimental_navigation_inventory.py`, and archive guards (`06.56-06-PLAN.md:7-21`).

### Strengths
- **Coherent release & migration narrative (`06.56-06-PLAN.md:113-117`):** Amending the `Unreleased` `#423` bullet in `CHANGELOG.md:736-750` alongside the paired `#425` `### Breaking` + `docs/migrating-1.0.md` guidance prevents shipping contradictory `Unreleased` adoption paths while preserving historical notes and the `crud_views.experimental.navigation` logger identifier.
- **Line-exact German i18n reconciliation (`06.56-06-PLAN.md:147`):** Explicitly resynchronizes PO occurrence filenames and exact line numbers after Wave 3–4 edits to `navigation_demo/views.py`, templates, and `project/features.py` rather than weakening `examples/bootstrap5/test_i18n.py:417-422`.
- **Strict surface & archive parity (`06.56-06-PLAN.md:176-186`):** Enforces bidirectional equality between `discover()` and `docs/development/stability.md`, rejects missing new or reintroduced old members in both wheel and sdist, and runs `mkdocs build --strict`.

### Concerns
None (`0` HIGH, `0` MEDIUM, `0` LOW).

### Suggestions
- **INFO — Disjoint `module` vs `tag-library` and `locale` discovery in `tests/test1/test_experimental_navigation_inventory.py:47-55,96,261-266`:** Once `PACKAGE` moves to `"src/crud_views_experimental"`, `TAGS` (`src/crud_views_experimental/templatetags/crud_views_experimental_navigation.py`) sits inside `PACKAGE` (unlike before when `PACKAGE` was `"src/crud_views/experimental"`). Excluding `TAGS` from `found["module"]` (since `found["tag-library"] = {TAGS}` already records it) and including the new `.po`/`.mo` files in `discover()` / `expected` cleanly satisfies Task `06.3`'s single-appearance inventory criterion (`06.56-06-PLAN.md:178`) and `test_archive_manifest_matches_actual_package_files()`.

### Risk Assessment
**Low.** Runs in Wave 5 after all code, template, catalogue, and documentation moves in Plans `01`–`05` have settled.

---

## 06.56-07

### Summary
Extends the real Playwright runner and evidence validator (`tests/browser/experimental-navigation.cjs`, `experimental-navigation.test.cjs`, `experimental_navigation_server.py`) with six required scenarios covering closed/open `Experimental` menu active state (`P56-01`, `R4`), four owner sections, saved-answer Preview (`P56-02`), per-instance Help, unsaved-draft/URL/checkbox/focus preservation across async modal hide (`D-07`, `AC6`, `R16`), and read-only navigation, executes `--case all` in `07.1` (`R5`), and runs terminal multicore/JS/docs/wheel/lint/format/whitespace gates in `07.2` (`R9`, `R10`).

### Strengths
- **Race-free modal focus verification (`06.56-07-PLAN.md:109`):** Waiting on `hidden.bs.modal` and bounded focus/DOM state matches `src/crud_views/static/crud_views/js/modal.js:109-114` without arbitrary sleeps or production JS changes.
- **Non-vacuous browser evidence (`06.56-07-PLAN.md:103-105,111`):** Running `--case all` in Task `07.1` validates real Chromium rendering, zero form POSTs during Help open/close, server-side DB non-mutation, and source-hash parity before `07.2` records final acceptance.
- **Exact phase-scoped quality gates (`06.56-07-PLAN.md:176-184`):** Both `ruff check` and `ruff format --check` cover all 44 phase-modified Python files, and both `git diff --check` commands cover all 104 phase-owned paths (including staged `06.56-ACCEPTANCE.md` and `06.56-VALIDATION.md`) without sweeping unrelated working-tree changes.

### Concerns
None (`0` HIGH, `0` MEDIUM, `0` LOW).

### Suggestions
None.

### Risk Assessment
**Low.** Terminal verification covers Python 3.12 × Django 6.0 full core and example suites (`-n 6`), focused Django 4.2 and 5.2 compatibility runs, `makemigrations --check --dry-run`, `npm test`, installed-wheel isolation, real Playwright scenarios, strict MkDocs, Ruff check/format, and Git whitespace checks.

---

## Cross-Plan Comparison and Overall Assessment

- **Prior Findings (`R1`–`R16`):** **16/16 CLOSED** (`3` HIGH signed off, `10` MEDIUM closed, `3` LOW closed). None of the Cycle 1 revisions introduced regressions, dangling `<read_first>` paths, broken intermediate test selectors, or scope creep.
- **Wave & File-Ownership Integrity:** All 7 plans / 15 tasks across 6 waves form a valid DAG (`01 → 02 → {03, 04} → 05 → 06 → 07`). Parallel Wave 3 plans (`06.56-03` and `06.56-04`) have zero overlapping modified/deleted paths. Every task's `<files>` matches its plan frontmatter `files_modified`, the 44-file Ruff scope in `07.2` matches the exact `.py` union across all plans, and the 104-path `git diff --check` scope in `07.2` matches `files_modified ∪ files_deleted` across all plans.
- **Maintainability & Scope Alignment:** Preserves `CLAUDE.md`'s developer-maintainability rule and all binding decisions (`D-01`–`D-07`, `P56-01`–`P56-03`) and acceptance criteria (`AC1`–`AC6`) using existing `AppConfig.crud_views_button_class_defaults`, `CrudViewNavBarMixin`, `check_link_access`, `ObjectDetailViewPermissionRequired`, `cv_context_action_label_mode`, and stock `X-CV-Modal` handling.

**Overall Execution Readiness:** **READY FOR EXECUTION** — zero open HIGH, MEDIUM, or LOW findings remain.

---
