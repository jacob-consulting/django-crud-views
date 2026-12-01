---
status: resolved
trigger: 'heading of preview starts with h2, the heading of the content panel is <h1 class="h3 mb-0">. therefore h2 looks way too big in the preview. check the django-crud-view heading compliance story'
created: 2026-12-01T18:55:30Z
updated: 2026-12-01T19:38:54Z
---

## Resolution — plan 06.56-08

The three section templates now consume registry size-4 headings and Preview page headings retain semantic h3 with registry size-5. Fresh current-source browser measurements are 28/24/20px desktop and 23.05/21.525/20px mobile in both languages; focused rendering, registry, i18n and evidence tests pass. Code review has no findings and UI F5 is resolved. The original implementation defect is fixed; maintainer visual acceptance remains UAT Test 2. The diagnosis below is historical.

## Current Focus

goal: find_root_cause_only
bug_class: bohrbug
hypothesis: Confirmed. New section/page templates bypass the heading-size registry, and their native Bootstrap sizes conflict with the accepted size-3 panel title.
test: Completed isolated Django rendering with actual template source, defaults, theme registration, project overrides, None/empty suppression and hostile-value escaping; reused F5's real-browser measurements.
expecting: Diagnosis-only handoff; product code remains unchanged.
next_action: Return ROOT CAUSE FOUND to the orchestrator and stop. A later authorized fix can adopt existing size-4/size-5 slots and verify actual desktop/mobile output.
reasoning_checkpoint:
  hypothesis: Bare h2/h3 in the three new section templates bypass the registry; under Bootstrap they render at 32px/28px while the shared panel's intentional size-3 title renders at 28px.
  confirming_evidence:
    - Actual templates render h2 and h3 without class attributes under HEADER_LEVEL=1, unchanged by heading-size project overrides.
    - The unchanged panel tag renders exactly <h1 class="h3 mb-0">Panel</h1>; F5 independently measured the resulting 28/32/28px hierarchy.
    - Existing cv_button_class resolves the same size registry as cv_heading and preserves literal h3 under defaults, overrides and suppression.
  falsification_test: The hypothesis would fail if actual section templates consumed heading-size overrides, or the panel did not emit h1 with h3 sizing under the example settings. The render probe observed neither.
  fix_rationale: Nonbinding direction only: consult existing size-4/size-5 registry slots at the omitted example heading sites, preserving the accepted parent title and semantic section/page levels. No tag API change is needed.
  blind_spots: No new live-browser run, alternate-theme visual certification or changed-source acceptance. The example fixes HEADER_LEVEL=1; literal nested h3 is bounded to that outline and does not promise automatic nesting under arbitrary global header levels.
  candidate_causes:
    - code: New example section/page templates omit the existing heading-size registry lookup (confirmed).
    - config: Incorrect header-level/heading class overrides (eliminated; actual settings use HEADER_LEVEL=1 and only form:cancel-tag override).
    - environment: An unexpected stylesheet or stale live server is required (eliminated as a necessary cause; fresh isolated rendering reproduces the offending markup and F5 observed the expected stock Bootstrap sizes).
  and_gate: Yes; missing section/page sizing combines with the shared panel's intentional size-3 presentation under Bootstrap. Record the omission as the defect and the accepted panel sizing as its enabling condition; preserve the latter.

## Symptoms

expected: Descending visual heading scale, existing theme-configurable heading contract, preserved semantic hierarchy.
actual: 'heading of preview starts with h2, the heading of the content panel is <h1 class="h3 mb-0">. therefore h2 looks way too big in the preview. check the django-crud-view heading compliance story'
errors: None.
reproduction: UAT test 2; Preview on existing example server port 9000. Related Workflow and History sections share the section-heading pattern.
started: Phase 06.56 section templates; reported in current UAT. Tests 1 and 3 passed and unnamed-dialog limitation was accepted.

## Eliminated

- hypothesis: An incorrect project heading-size override causes the mismatch.
  evidence: Actual example settings override only form:cancel-tag. Isolated defaults reproduce the offending markup, and changing heading:size-4/size-5 overrides leaves the current templates unchanged.
  timestamp: 2026-12-01T18:58:03Z

- hypothesis: Stale browser/server state or an unexpected stylesheet is required to produce the issue.
  evidence: A fresh Django process renders the actual templates as bare h2/h3 alongside the panel's h1.h3. The pre-existing real-browser F5 measurement matches stock Bootstrap sizing. An environmental defect is unnecessary to explain the symptom.
  timestamp: 2026-12-01T18:58:03Z

- hypothesis: Replacing both section h2 and nested page h3 with non-header cv_heading preserves their semantic hierarchy.
  evidence: Render probe at HEADER_LEVEL=1 produces <h2 class="h4">Section</h2><h2 class="h5">Page</h2>; both levels collapse to h2 by CvHeadingNode.render's documented rule.
  timestamp: 2026-12-01T18:58:03Z

## Evidence

- timestamp: 2026-12-01T18:56:45Z
  checked: Startup instructions, project skills, semantic recall and knowledge-base availability.
  found: CLAUDE.md read; no .codex/skills or .agents/skills directories; identity-verified GSD agent-skills query returned no configured skills. No MemPalace tools or CLI and no .planning/debug/knowledge-base.md exist. Systematic-debugging skill loaded; common-pattern scan points to presentation/API-contract omission.
  implication: No prior diagnosis candidate is available. Deterministic isolated rendering and existing browser evidence are sufficient; SBFL skipped because no failing per-test coverage spectrum exists. No broad suite or database writes are appropriate for this bounded diagnosis.

- checked: Dispatch identity.
  found: Branch gsd/phase-06.56-give-experimental-features-their-own-django-app-and-clarify, HEAD 30628d85f95a064ae0879a7543cb0112044e0bc1 match the assigned checkout.
  implication: Investigation uses the expected source tree; no branch/worktree switch is needed.

- timestamp: 2026-12-01T18:56:45Z
  checked: preview.html, workflow.html, history.html, crud_base.html, example settings and UI review F5.
  found: All three sections use bare h2; Preview pages use bare h3. Panel title calls cv_heading header level=1 size=3, and example HEADER_LEVEL=1. F5 already measured 28px panel h1, 32px Preview h2, and 28px page h3 at 1280px. Example class overrides contain only form:cancel-tag.
  implication: The source predicts the measured inversion and flattened visual scale; no incorrect heading-size setting is needed to reproduce it.

- timestamp: 2026-12-01T18:56:45Z
  checked: docs/reference/templates.md heading levels; Phase 06.5 CONTEXT D-01/D-04; CvHeadingNode.render and button-class defaults.
  found: Contract separates semantic level and configurable size, with size slots supporting project/theme overrides and None/empty suppression. CvHeadingNode maps every non-header to configured header+1. Defaults already include heading:size-4 and heading:size-5.
  implication: Hardcoded h4/h5 classes would miss the contract; replacing both levels with non-header cv_heading would collapse nested page headings to h2 under the actual example setting. Existing cv_button_class is a candidate for preserving literal nested h3 while reusing the same registry.

- timestamp: 2026-12-01T18:58:03Z
  checked: Minimal .venv/bin/python -c render probe, Django configured with auth/contenttypes/crud_views, dummy database and CursorWrapper.execute patched to raise on SQL.
  found: Actual Preview renders h2 without classes and nested h3 without classes; Workflow/History likewise render bare h2. Panel renders <h1 class="h3 mb-0">Panel</h1>. A hypothetical two-tag conversion renders h2.h4 followed by h2.h5. An in-memory combination of cv_heading level=2 size=4 and literal h3 with cv_button_class heading size-5 renders h2.h4 followed by h3.h5.
  implication: Deterministic reproduction confirms source-level omission and demonstrates the semantic regression a naive conversion would introduce. No product file or shared database was touched.

- timestamp: 2026-12-01T18:58:03Z
  checked: Same in-memory probe with theme registration, project precedence, None, empty string and quote-containing class overrides; title containing literal markup.
  found: Theme values become theme-section/theme-page; project values supersede both. None/empty remove size classes without falling back. Quote-containing classes remain a single escaped class attribute; title markup remains text. Literal nested h3 stays h3 in every case. Current Preview template ignores all those heading-size overrides. Probe exited 0 in 0.38 seconds with all assertions passing and no SQL.
  implication: cv_button_class is the smallest existing mechanism for nested h3 sizing; it has the required registry layering, suppression and escaping without extending cv_heading.

- timestamp: 2026-12-01T18:58:03Z
  checked: Git history for affected templates; existing navigation_demo/tests.py heading assertions; audit F5.
  found: All three templates were introduced by ab09c940665c3cae53dbbd4216a6c973cb5e3bee. Tests at lines 658 and 680 assert section h2 text and nested h3 page text. F5 already identified the visual inversion and left its acceptability to human review.
  implication: No bisect is needed for these single-introduction files. Preserve existing semantic assertions; later regression coverage should add registry override/suppression checks. The visual review caught the issue and the UAT rejection now requires its bounded follow-up.

## Resolution

root_cause:
  - Defect: examples/bootstrap5/navigation_demo/templates/navigation_demo/{preview,workflow,history}.html use bare section h2 headings, and Preview also uses bare page h3 headings, bypassing the existing configurable heading-size registry (#259 / phase 06.5 D-01/D-04).
  - Enabling condition to preserve: crud_base.html deliberately renders the parent title through cv_heading header level=1 size=3, with example HEADER_LEVEL=1. Bootstrap's bare h2/h3 defaults are therefore larger than/equal to that parent (F5 measured 32/28px versus 28px).
fix: Not applied; diagnosis-only task.
verification:
  - Fresh minimal Django rendering reproduced the exact heading/class mismatch and the naive-conversion h2/h2 outline regression.
  - Existing cv_button_class heading size-5 lookup proved default/theme/project precedence, None/empty suppression, preserved h3 semantics and escaping in an in-memory template; no implementation was applied.
  - Existing F5 browser measurements reused as visual evidence; no new browser or full-suite result is claimed.
suggested_fix_direction: Use existing heading:size-4 for section titles and heading:size-5 for nested Preview page titles. cv_heading level=2 size=4 can handle the direct child; retain nested h3 and resolve its class with cv_button_class "heading" "size-5". A class lookup on both fixed semantic elements is also an existing bounded mechanism. Keep the example's HEADER_LEVEL=1 scope explicit, preserve translation/escaping and empty states, and later validate all three sections at desktop/mobile sizes plus theme/project/suppression cases.
specialist_hint: python
files_changed: [.planning/debug/06-56-preview-heading-scale.md]
