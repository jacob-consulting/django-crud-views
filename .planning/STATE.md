---
gsd_state_version: "1.0"
milestone: v1.0
current_phase: 8
current_phase_name: "Cut 1.0.0rc1 and launch it with the themes, Extensions and the skill (#449)"
current_plan: 3
status: paused
stopped_at: "Phase 08.7 complete for #511. Phase 8 remains paused at 08-04-02 in its launch worktree."
last_updated: "2027-01-01T16:57:41.262Z"
last_activity: 2027-01-01
last_activity_desc: "Both maintainer checks passed for the guide in Phase 08.7 (#511)."
state_head: 7a33796a68135bdad923d7603268071b0822a0cb
progress:
  total_phases: 94
  completed_phases: 92
  total_plans: 466
  completed_plans: 464
  percent: 98
milestone_name: 1.0.0rc1 readiness
---

# Project State

## Project Reference

See [PROJECT.md](PROJECT.md) (updated 2027-01-01), [ROADMAP.md](ROADMAP.md) and [REQUIREMENTS.md](REQUIREMENTS.md).

**Core value:** Every public theme name settles once, consistently, before 1.0.0 freezes it.
**Current focus:** Phase 8 remains paused at the maintainer launch checkpoint (#449). Phase 08.7 (#511) is complete.

## Current Position

Phase: 8 — Cut 1.0.0rc1 and launch it with the themes, Extensions and the skill (#449)
Current Plan: 3
Total Plans in Phase: 4
Status: Paused at the maintainer launch checkpoint in the Phase 8 worktree.
Last activity: 2027-01-01 — Both maintainer checks passed for the guide in Phase 08.7 (#511).
Next: Add the two links to #506 after publication under #505. Resume Phase 8 only from the launch record at 08-04-02 in `/home/alex/projects/workspaces/cv-phase-08/django-crud-views`.
Before creating a new phase worktree, refresh codebase maps on main if a PR has merged since the last refresh, per CLAUDE.md.

Total Phases: 94 (93 active)
Completed Phases: 92
Progress: [█████████░] 98%
Phases 06.11/06.12 are complete via merged PRs #321/#323; local plan counts are unavailable.
The superseded 06.38 placeholder is excluded. Two extra historical 06.34 summaries remain preserved.

## Remaining Work

- Core 1.0.0rc1 is published. Acceptance of Phase 08.5 covers #476 only.
  The separate Phase 8 launch checkpoint and the rc2 release remain open.
- Phase 07.5 merged in PR #496. At the 1.0.0rc2 release cut, move the #476, #489 and #492 entries and retarget
  the #476, #481, #483, #487, #488, #489 and #492 changelog checks together. Keep #339 scoped to 1.0.0rc1.
- Main has summaries for 08-01 and 08-02. The Phase 08 worktree also records 08-03 and the
  completion of 08-04-01. Use that worktree's launch record to avoid repeating the core release.

## Accepted Work and Evidence Limits

- Phase 08.7 (#511) passed [technical verification](phases/08.7-anatomy-of-a-crud-page-interactive-documentation-guide-511/08.7-VERIFICATION.md)
  and [both maintainer checks](phases/08.7-anatomy-of-a-crud-page-interactive-documentation-guide-511/08.7-UAT.md).
  The maintainer confirmed the explanations with scripts disabled and checked focus, placement and legibility
  at desktop and phone widths. D-01–D-10 and AC-1–AC-9 belong to #511. MkDocs serves
  `docs/js/anatomy.js` at `js/anatomy.js`. The [validation record](phases/08.7-anatomy-of-a-crud-page-interactive-documentation-guide-511/08.7-VALIDATION.md)
  covers the local build with the documentation job's pinned packages.

- Phase 08.6.2 (#506) passed [six technical checks](phases/08.6.2-issue-506/08.6.2-VERIFICATION.md)
  and [two maintainer checks](phases/08.6.2-issue-506/08.6.2-UAT.md). The [execution record](phases/08.6.2-issue-506/08.6.2-01-SUMMARY.md#review-follow-up)
  separates the full suite at `8c7d2fc4` from the final documentation checks at core `93a00dee` and skills `2279c311`.
  The skills repository contains `scripts/validate.py` and `plugins/django-crud-views/CHANGELOG.md`.
  The [four decisions and four acceptance checks](phases/08.6.2-issue-506/08.6.2-VERIFICATION.md#requirements-coverage)
  belong to #506. Publication and both links remain with #505.

- Phase 08.6.1 (#507) passed [all seven verification checks](phases/08.6.1-issue-507/08.6.1-VERIFICATION.md).
  The [review follow-up](phases/08.6.1-issue-507/08.6.1-REVIEW-FIX.md) covers nested view names in both modes.
  The [regression results](phases/08.6.1-issue-507/08.6.1-VALIDATION.md) cover Python 3.12.3 with Django 6.1.2,
  Bootstrap examples against the installed package wheel and JavaScript. The four decisions and four acceptance checks are local to #507.
  The separate Phase 8 launch checkpoint remains open.

- Phase 06.69 (#445, PR #462) completed on 2026-12-29. All five plans, 30 verification checks
  and five acceptance tests passed. The [hosted runs](phases/06.69-make-the-tutorial-runnable-part-by-part-with-a-checkpoint-te/06.69-UAT.md#evidence-notes)
  passed 34 checkpoint tests in each of 14 supported combinations. The accepted walkthrough
  used a local wheel. The existing UI review stands at 20/24.
  [WR-02](phases/06.69-make-the-tutorial-runnable-part-by-part-with-a-checkpoint-te/06.69-REVIEW.md#warnings)
  remains an advisory about detecting changes to UUID rendering and table styling in Parts 2–3.

- Phase 08.5 (#476) completed its one plan on 2026-12-27. All
  [seven technical checks](phases/08.5-reserve-e332-and-e333-for-the-datetimepicker-extension-476/08.5-VERIFICATION.md)
  and the [maintainer compatibility review](phases/08.5-reserve-e332-and-e333-for-the-datetimepicker-extension-476/08.5-UAT.md) passed.
  The two datetimepicker reservations preserve existing silences without settings or installation changes.
  All three review findings are fixed and all three security items are closed. At `e9be2ee7`, core passed
  22,643 tests with 29 skips and six warnings. All 584 JavaScript and 14 navigation tests passed.
  Strict MkDocs and Ruff passed. The reference table scrolls horizontally on phones.
  The full Nox matrix was outside this run. D-01 through D-06 and AC-01 through AC-04 belong to #476.
  Global requirement assignments remain unchanged.

- Phase 08.4 (#492) completed both plans across two waves on 2026-12-25. All
  [13 technical checks](phases/08.4-discover-registered-viewsets-for-project-checks-492/08.4-VERIFICATION.md)
  and [five maintainer checks](phases/08.4-discover-registered-viewsets-for-project-checks-492/08.4-UAT.md) passed.
  The maintainer confirmed the public API boundaries, Guardian behavior, discovery limits and project ownership
  of access checks. All three review findings are fixed and all seven security threats are closed.
  At core `80739950` and companion `5ab3c60`, both recording modes passed 22,630 tests with 29 skips
  and six warnings each. The installed wheel passed 931 Bootstrap tests and 360 subtests. See
  [validation](phases/08.4-discover-registered-viewsets-for-project-checks-492/08.4-VALIDATION.md) for the other checks.
  The full Nox matrix was outside this run. D-01 through D-09 and AC-01 through AC-05 belong to #492.
  Global requirement assignments remain unchanged.

- Phase 08.3 (#489) completed four plans across three waves on 2026-12-23. All
  [20 technical checks](phases/08.3-plain-views-a-public-request-check-after-the-ancestor-guard/08.3-VERIFICATION.md)
  and [five maintainer checks](phases/08.3-plain-views-a-public-request-check-after-the-ancestor-guard/08.3-UAT.md) passed.
  The maintainer confirmed the boundaries between link visibility, direct requests and synthetic traces.
  All three review findings are fixed. Both recording modes passed 22,611 tests with 29 skips
  and six warnings each. All 584 JavaScript and 14 navigation tests passed. Three comparison tables
  scroll locally on phones. The installed-package tutorial and full Nox matrix were outside this run.
  Both test modules in the brace-expanded command in plan 04 exist. AC-01 through AC-05 belong to
  #489, so global requirement assignments remain unchanged.

- Phase 08.2 (#488) passed all [14 technical checks](phases/08.2-let-nested-collections-decide-link-permission-by-parent-488/08.2-VERIFICATION.md)
  and both [maintainer checks](phases/08.2-let-nested-collections-decide-link-permission-by-parent-488/08.2-UAT.md) on 2026-12-22.
  The maintainer confirmed that the application controls project roles, that each row gets a fresh
  decision and that the example requires independent request checks. All six review findings and
  six security threats are closed. Core passed 22,374 tests with 29 skips. The Bootstrap checkout
  passed 930 tests and 360 subtests. The final targeted run passed 1,018 tests after the review edits.
  The installed-package tutorial checkpoint and full Nox matrix were outside this run.
  Both test paths flagged by GSD exist under `examples/bootstrap5/`. All five criteria belong to
  #488, so global requirement assignments remain unchanged.

- Phase 08.1 (#487) passed all [19 technical checks](phases/08.1-check-access-on-built-in-table-links-by-default-487/08.1-VERIFICATION.md)
  and all [three maintainer checks](phases/08.1-check-access-on-built-in-table-links-by-default-487/08.1-UAT.md) on 2026-12-21.
  The maintainer accepted inherited callback guidance, the opt-out and request boundary, and
  stock table readability at three widths. The captures preceded the custom override fixes.
  Tests on django-tables2 2.5.3 and 3.0.1 covered repeated renders after denial. All seven code
  review findings and eight threats are closed. The final targeted rerun passed 161 tests.
  GSD treated brace-expanded package paths as literal names. All five files were present.
  AC-01 through AC-06 belong to #487, so global requirement assignments remain unchanged.

- Phase 07.5 (#483) passed 21/21 technical checks and all four [maintainer checks](phases/07.5-report-concurrent-workflow-transitions-as-refusals-483/07.5-UAT.md).
  All three review findings were fixed. Security review closed all ten threats. The verification
  session reran 45 targeted tests successfully. The concurrency tests used stale SQLite instances.
  Live contention, keyboard focus and screen-reader announcements were outside these checks.
  The nine acceptance criteria belong to #483 and leave global requirement assignments unchanged.

- Phase 08 wave 1: plans 08-01 and 08-02 are complete on gsd/phase-08 in
  /home/alex/projects/workspaces/cv-phase-08/django-crud-views. Combined integration:
  565 Python tests and 584 JavaScript tests passed; wheel/sdist build and archive checks passed.
  The manual crawl completed 3,389 visits with zero 5xx/JavaScript errors; retained diagnostics
  and source limits are in 08-02-SUMMARY.md. Schema/UI gates passed; codebase-map drift is
  advisory and remains for the next main refresh per CLAUDE.md. This evidence covers wave 1 only.

- Phase 07.4: 3/3 plans complete; canonical verification passed after all 3 human UAT checks passed.
  The initial verifier established 21/24 truths; maintainer acceptance resolves the remaining capture
  provenance, desktop/mobile/German usability and semantic checks. Earlier tracer approval is retained.
  Final example suite: 929 passed, 1 skipped; bounded reference checks: 187 passed; docs: 14 passed.
  Strict build, manifest publishing and browser mechanics passed. Code review has no findings;
  security 10/10 closed; UI audit 19/24 with nonblocking advisories. No full core/matrix claim.
  See 07.4-VERIFICATION.md and 07.4-UAT.md. Phase branch is ready to ship; no PR or release yet.

- Phase 07.3: 1/1 plan complete, 8/8 technical truths independently verified and 2/2 human acceptance checks passed
  (stock-card appearance/interaction and emphasis/restoration documentation meaning). Final core suite:
  22,040 passed, 29 existing skips, six warnings; 688 affected and 584 JavaScript tests passed; strict docs,
  navigation and Ruff passed. Production is exactly four class strings; six omitted test modules required
  eight expected-string corrections, expanding the audited product/test/docs scope to fifteen files.
  Source-bound Bootstrap 5.3.3 desktop screenshots and computed-style/keyboard receipts are prepared.
  Security 4/4 closed; UI audit 22/24 with inherited advisories deferred. Both code-review warnings were
  fixed in 875ad6f5 and independently verified; final docs/navigation checks passed. UAT is complete with no issues.
  Canonical verification is passed and validation is compliant. No matrix/downstream/gettext claim.
  See 07.3-01-SUMMARY.md and 07.3-UAT.md; phase branch is ready to ship.

- Phase 07.1: 1/1 plan, 7/7 must-haves, four local acceptance criteria and four decisions verified.
  Core 21,688 passed, 29 existing skips, six warnings; two later documentation/test-only review fixes
  passed 93 affected tests, navigation, strict docs and Ruff, then independent re-review. Verifier's
  fresh 26-case selection, navigation and strict build also passed. Security 5/5 closed; no human
  checks or active findings. No matrix/downstream/browser claim; phase branch is not shipped.

- Phase 07: 4/4 plans complete. Independent verification confirms 19/19 technical truths, eight locked
  decisions honored, no implementation gaps and no behavior-unverified truths. Code review is clean
  after the one-line icon-reference correction; all 11 security threats are closed. Both explicit plan
  human checks passed on 2026-12-06: semantic review of 108 handoff dispositions and final STAB wording.
  Canonical verification is passed; 07-UAT.md records 2 passed, 0 issues, 0 pending.
  Core at f641496e: 21,870 passed, 29 skipped, six retained warnings; runtime/tests are unchanged.
  After the documentation fix, 444 focused tests and strict docs passed; regression JS 584 passed.
  Verifier spot checks added 36 passing tests and a fresh strict docs build. No new browser/matrix claim.
  Tabler PR #13 at 7cecbc7a (214 tests +126 subtests) and CoreUI PR #13 at 1fb3ad4b
  (302 tests +455 subtests) are published with matching tested heads and no private-helper scan matches.
  Issue #89 is CLOSED / COMPLETED with the approved coverage receipt. Hosted companion Python jobs
  fail because they install core main without the new helper; core must integrate before rerun/merge.
  Docs/lint pass in both companion repos. No PR was merged and no package released.

  Phase 07 subsequently merged as PR #464 on 2026-12-06; the preceding results remain historical evidence.
- Phase 06.66: 6/6 plans, 24/24 verified, review WR-01 fixed, zero open security threats. Core 21,591 passed/29 skipped on Python 3.12.3 and Django 6.1.2; example 18 plus 78 subtests and strict docs passed. The later test-only guard fix passed 217 focused tests and independent verifier checks. No matrix/downstream claim; phase branch is not shipped.

- Phase 06.68: 1/1 plan, 6/6 must-haves, all four issue-local acceptance criteria and all three decisions verified.
  Final implementation `29a1ebd5`: 21,486 tests passed, 29 existing skips, six existing warnings; four Django-series
  focused pairs, strict docs and Ruff passed. CR-01 was fixed and independently re-reviewed; no open code findings.
  Security 5/5 closed. Three optional UI advisories remain deferred; no browser/downstream-matrix claim.
  Merged in PR #458 before the Phase 06.66 ship.
- Rc1 wave 1: 06.60–06.65 complete; PRs #456, #455, #457, #452, #450 and #454 merged.
- Phase 06.64: 3/3 plans, phase-branch verification 14/14 and maintainer UAT 5/5 passed.
  Final acceptance records were integrated locally after PR #450 merged; its main integration note preserves scope.
- Phase 06.59 SonarQube cleanup shipped in PR #433; link-access work shipped in PR #421 and breadcrumbs in #422.
- Phase 06.67: 1/1 plan, 14/14 automated truths and 1/1 human UAT passed on 2026-12-05; canonical verification passed.
- Verification reports retain their recorded source revisions and limitations. Some fingerprints are stale on
  integrated main; this documentation reconciliation makes no fresh full-suite or full-matrix claim.

## Accumulated Context

### Decisions

- [Phase 06.69] Build all six tutorial projects in isolation and exercise the premature detail link on a populated Part 2 list.
- [Phase 07]: Keep exact names in canonical references and compare real registries in both directions; preserve stable, presentation, provisional and internal boundaries.
- [Phase 07]: Add only the public icon lookup; use public parsing downstream and preserve all existing rendering/cache behavior.

- Phase 06.68 uses compiled literal-parent inspection with native loader origin history; inconclusive chains stay quiet.

- Maintainability is a hard constraint. Use bounded changes and preserve each phase's accepted exclusions.
- Keep future phase scopes and assignments from the approved rc1 roadmap, including 07.2's dependency floors.
- Phase 7 inventories implemented contracts; use PROJECT decisions and the phase reports for detailed handoffs.
- [Phase 06.67]: Preserve every existing migration assertion and parameter case while aligning selectors with the approved order and issue links.
- [Phase 06.67]: Remove only the obsolete migration CardAction exception from the actual merged 06.66 guard; preserve theme/tutorial exceptions.

- [Phase 06.66]: Preserve approved D-01–D-06 classifications and existing declaration grammar; no new API registry or export list.
- [Phase 06.66]: Keep stable deprecation guarantees distinct from provisional minor-release changes and patch compatibility.
- [Phase 06.66]: Preserve the finite approved tag inventory; ongoing registry comparison remains Phase 07.
- [Phase 06.66]: Keep the two internal module-import exceptions scoped to the marked executable settings fixture.
- [Phase 06.66]: Preserve the seeding default and existing authorization/conflict behavior while switching only the settings lookup.
- [Phase 06.66]: Read installed django-crud-views metadata directly and preserve the context keys and standard missing-distribution error.
- [Phase 06.66]: Publish the eight approved deletion names and alias the existing native blocker; preserve collector and custom-delete semantics.
- [Phase 06.66]: Document raw preview data and caller-owned authorization, database choice and surrounding transactions separately from execution results.
- [Phase 06.66]: Preserve the finite approved exception pairs and phase-owned locations; no new API classification.
- [Phase 06.66]: Plain imports validate module paths only; incomplete fragments use bounded static statement extraction.
- [Phase 06.66]: Retain issue 89 as open for Phase 07 and distinguish local execution acceptance from phase review and merge.
- [Phase 06.66]: Reuse the passing final suite while source stays unchanged; preserve all reported skips and warnings.
- [Phase 07.1]: Retain E210/E211/W291/W292/E111 as same-condition contracts without changing predicates or granularity.
- [Phase 07.1]: Resolve the W352 same-commit tie by retaining the source-first prefix branch and allocating free W357 to semantic aliases.
- [Phase 07.1]: Keep check-ID discovery test-local, nonexecuting and limited to existing emission and composition forms.
- [Phase 07.3]: Preserve the semantic primary lead and implement emphasis using exactly four existing class-table strings.
- [Phase 07.3]: Correct omitted existing test expectations with eight literal-only replacements; retain every assertion and expand the audited product/test/docs allowlist from nine to fifteen files.
- [Phase 07.3]: Retain human visual and documentation judgment for end-of-phase acceptance; automated evidence does not complete those judgments.
- [Phase 07.4]: Keep four canonical real order captures with matched business identity/state and disclose reseeded history-time differences in the manual receipt.
- [Phase 07.4]: Keep the approved detail captures through demo reseeding and recheck business identity/state through actual list links.
- [Phase 07.4]: Export only the four canonical PNGs; retain the manual refresh receipt beside the example outside the static directory.
- [Phase 07.4]: Promote only the existing Theming URL node after the root groups; retain English catalogue fields and UI home grouping.
- [Phase 07.4]: Keep downstream alex/demo instructions within the showcase while preserving the shared upstream account banner.
- [Phase 07.4]: Apply generated showcase translations without absorbing unrelated extraction drift; preserve the repository deterministic MO format.
- [Phase 07.5]: Convert ConcurrentTransition only at the engine save and preserve the original cause for diagnostics.
- [Phase 07.5]: Use a guarded test proxy with shared routing and preserve the four-query baseline for ordinary Campaign saves.
- [Phase 07.5]: Keep state comparison opt-in on the Bootstrap Campaign model and leave WorkflowModelMixin independent.
- [Phase 07.5]: Remove state_increment before the API freeze and leave state_version counters to their owning projects.
- [Phase 07.5]: Render the conflict from the bound transition field and preserve validation timing and Cancel eligibility.
- [Phase 07.5]: Keep recovery for ordinary edits in the project view and redirect to the edit path after rollback.
- [Phase 07.5]: Document the opt-in state comparison alongside its limits and distinguish workflow refusals from ordinary save conflicts.
- [Phase 07.5]: Compile the published override without registering a view and compare its syntax tree with the tested method.
- [Phase 08.1] Check the registered destination after reversal and keep request authorization independent.
- [Phase 08.1] An inherited `get_url` stays checked when a subclass bypasses the mixin initializer.
- [Phase 08.1] Isolate checked template values during rendering and mask disabled child URLs.
- [Phase 08.1] Keep `check_access` stable and the disabled child template override and context provisional.
- [Phase 08.1] Measure table rendering separately from metadata and queryset filtering.
- [Phase 08.2] Pass the supplied immediate parent after admission and delegate to `cv_has_access(user, None)` by default. Preserve the Guardian exceptions.
- [Phase 08.2] Keep one runnable `DocumentList` example and require the application to enforce its project rule on every destination request.
- [Phase 08.2] Document each control's immediate parent and keep the link decision separate from per-record authorization.
- [Phase 08.3] Run `cv_check_request()` once after ancestor admission. Only `None` continues. Link permission stays separate.
- [Phase 08.3] Keep existing model, bulk and Guardian checks. Shared dispatch checks overridden state on plain views and the remaining Guardian lists.
- [Phase 08.3] Attribute a refusal to the observed decision. A synthetic GET cannot establish POST success or a write.
- [Phase 08.3] Execute the published examples with explicit grants and test stale submissions against the saved data.
- [Phase 08.4] Keep URL discovery separate from the locked registry snapshot.
  Membership is fixed and the original ViewSets remain live.
- [Phase 08.4] Both Guardian checks load URLs before taking a snapshot and still inspect known declarations
  when traversal fails.
- [Phase 08.4] Run the published project check unchanged. Stop its audit on failed discovery and
  enforce access on each request.
- [Phase 08.4] Verify the two stable rc2 signatures against the separate skill checkout
  without adding a core CI dependency.
- [Phase 08.5] Keep the full datetimepicker error IDs separate from the 114 core IDs, including crud_views.W332.
- [Phase 08.5] Compare reservations with both core inventories independently so matching claims cannot hide a collision.
- [Phase 08.6]: viewset.E207 and ImproperlyConfigured share one message form: cv_inaccessible_actions: <problem>; got <repr of the declared value>.
- [Phase 08.6]: The comment that names the mapping sits above cv_inaccessible_actions, because a trailing comment does not fit in 120 columns.
- [Phase 08.6]: Plans 08.6-02 and 08.6-03 import _inaccessible_actions_problem, _inaccessible_action_mode, _MODES and _REASONS from crud_views.lib.view.visibility.
- [Phase 08.6]: The ViewSet validation reads inaccessible_actions: <problem>; got <repr>, and crud_views.E104 reads setting CRUD_VIEWS_INACCESSIBLE_ACTIONS: <problem>; got <repr>; the old E104 wording (must be one of) is gone.
- [Phase 08.6]: CrudViewsSettings.inaccessible_actions is typed Any with a default factory, so a dict from the Django settings arrives uncopied and a MappingProxyType is reported by crud_views.E104 instead of stopping the import.
- [Phase 08.6]: The manage page and its export needed no source change for a mapping; tests pin the rows, the export and the toolbar request, and docs/reference/manage.md gained two sentences on new lines.
- [Phase 08.6]: LinkChildColumn.render() asks target.cv_get_inaccessible_action_mode(outcome); no place in src/ compares the result of cv_get_inaccessible_actions() with a mode string.
- [Phase 08.6]: test_child_parity_denial_mapping is a sibling test; test_child_parity_denial keeps its lines and test IDs. The plan chose this over the handover wording, which says to extend the existing test.
- [Phase 08.6]: The mapping tests assert a hidden action by its cv-key in the whole card, cell or toolbar; for the card overflow menu this covers the round 7 finding the plan left deferred.
- [Phase 08.6]: TicketDuplicateView sits at the end of disabled_actions/views.py and the docstring of ticket_is_open stays on line 62, so the line references of the German catalog are still exact.
- [Phase 08.6]: The example tests read the German texts of Duplicate from the view class under translation.override, and a usable POST control is proven by the one form its data-cv-target names.
- [Phase 08.6]: A red record for a module that uses subtests holds a rerun of targets without subtests: pytest-subtests counts subtests in the JUnit suite header and the classifier refuses that report as incomplete.
- [Phase 08.6]: The fences under A mode for each reason and Asking for the mode use the names PublisherDeleteView, cv_publisher, permission_mode and state_mode; the docs test reads these names.
- [Phase 08.6]: docs/reference/check_ids.md is unchanged: its rows for viewset.E207 and crud_views.E104 are generic and do not contradict the shipped messages.
- [Phase 08.6]: The reference names the places a mode applies to as a list of six entries; view.cv_get_context_buttons is named as a view method, cv_context_button as the placement tag.
- [Phase 08.6]: 08.6-06: The companion skill change is one unpushed commit (c1fc268) on branch gsd/phase-08.6-inaccessible-actions-mapping of the skills repository; pushing it and opening its pull request is left to the developer.
- [Phase 08.6]: 08.6-06: The three stale skill passages lists-and-cards.md:52, lists-and-cards.md:243 and guardian.md:435 (lines at a143185) stay unchanged in this phase (D-27) and are recorded on the line skill_follow_up of 08.6-VALIDATION.md.
- [Phase 08.6]: 08.6-06: The themes need no change (D-14): tabler f23851b and coreui b714840 pass tests-3.13(django='6.1') on a clone of main with the core installed from this checkout; the hosted downstream jobs are a post-ship check.
- [Phase 08.6]: 08.6-06: The example gate deselects only test_tutorial_checkpoints.py::test_checkpoint_projects; its failure in a source-tree run is the import-origin assertion and is recorded on the line example_baseline.
- [Phase 08.6.1]: The resolver uses cv_action_key, then cv_key, and omits the label for keyless actions. Child links and direct queries supply the qualified view name to the private helper.
- [Phase 08.6.1]: Only warnings include the fallback wording using mode 'hide'. Every unreadable resolution still logs once with strict mode off.
- [Phase 08.6.2]: The initial five-file patch matched ea0d7f85. Review brought the core docs to 93a00dee. Keep skills 2279c311 separate and add both links to #506 after publication under #505.
- [Phase 08.6.2]: The target decides visibility for each refusal. A disabled button has no usable URL or POST form, and the permission filter skips state.
- [Phase 08.7]: Keep the five Markdown tables as the source for both script-free reading and interactive explanations.
- [Phase 08.7]: Offset the narrow Orders, Documents and SKU markers while keeping all 28 revision 3 leader tips fixed.
- [Phase 08.7]: Prepare the guide off the page and keep the original article if any section fails validation.
- [Phase 08.7]: Keep names in a fixed grid above the selected explanation so switching by name preserves their positions.

### Pending Todos and Concerns

- Phase 06.69 completion reported historical paths to the walkthrough wheel and installed package.
  The [walkthrough record](phases/06.69-make-the-tutorial-runnable-part-by-part-with-a-checkpoint-te/06.69-05-SUMMARY.md#independent-walkthrough-and-artifact-provenance) covers all six parts.
  AC-01–AC-04 belong to #445. Completion left global requirements unchanged.

- Phase 07.4 acceptance is complete with no UAT issues. Existing example-wide gettext extraction
  drift (103 unrelated untranslated/fuzzy messages) remains outside scope; see deferred-items.md.
  The completion tool's two relative-file warnings refer to existing examples/bootstrap5/theming files.
  AC-01–AC-08 remain issue-local; global STAB requirements, Phase 06.69 and Phase 8 gates are unchanged.
  No global requirement was reassigned by completion; the prose Requirements line intentionally names
  issue-local acceptance rather than REQ-IDs.

- Phase 07.3 is complete: 1/1 plan, 8/8 technical truths and 2/2 human checks passed.
  The completion tool warned that ROADMAP Requirements prose is not a global REQ-ID list.
  AC-01–AC-06 remain issue-local; no global requirement was reassigned or marked complete.
  GSD aggregate progress retains the existing roadmap/milestone parser limitations.

- Phase 07.1 is verified complete. GSD completion warned that the ROADMAP Requirements prose is not
  a global REQ-ID list; AC-01–AC-04 are intentionally issue-local and verified in the phase report.
  No global STAB requirement was reassigned or marked complete.
  The progress SDK cannot recalculate the prose bar while STATE names v1.0 and ROADMAP has no milestone headings;
  only the verified plan-summary count was reconciled. Preserve existing milestone/phase structure for separate review.

- Phase 07 companion PRs require a successful ordinary CI rerun before merge now that core PR #464 is merged.
- Phase 07 completion-tool warnings are parser limits: quoted Ruff commands were mistaken for paths, and the roadmap requirement note caused STAB-05 to be selected. Its checkbox and traceability status were restored to Pending under 07.2; only the five verified Phase 07 requirements are complete.

- Phase 06.67 plan 01 is complete: full Python 21,445 passed (29 existing skips, six warnings), docs 833,
  JavaScript 584, browser 45, navigation 11 and Node contracts 13 passed; strict docs build passed.
  Independent verification passed 14/14 automated truths; the user explicitly passed human readability in 06.67-UAT.md.
  WR-01 is fixed: nine affected tests and a refreshed 45-case browser run pass. Broad results precede only that
  test-assertion correction. UI audit found inherited theme issues, no phase-introduced regression.
  Other future phases retain their assignments.
- Phase 06.66 integration is resolved after merging PR #459: only the obsolete migration CardAction
  exception was removed; all 1,038 combined documentation/API checks pass. WINDOWS entries 70/71
  (original phase-branch entries 66/67) are closed; 72/73 retain existing skipped-test evidence limits.

- Phase 06.68 completion-tool warnings are bookkeeping limitations: `project/base.html` and
  `project/crud_views.html` are documented loader names, not shipped files; AC-01–AC-04 are issue #444 criteria,
  verified against ROADMAP/CONTEXT rather than global REQUIREMENTS. No global requirement was reassigned.

- Phase 06.66 has no verification gaps or outstanding human checks. GSD completion warnings are parser limits: example-relative command references in plan 04 summary, and local AC wording in ROADMAP rather than global REQ IDs. Both are accounted for in VERIFICATION; no STAB requirement was reassigned.
- Retain phase-specific deferred reviews, security limitations and unexecuted runtime/downstream checks.
  In particular, 06.64's deferred docs-job timeout advisory and 06.67 migration-guide handoff remain recorded.
- Earlier advisory obligations, including Phase 4 Info findings and 06.7's query-visibility acceptance record,
  remain in their phase reports and the archived state; this reconciliation does not close them.
- Health reports stale worktrees; leave their contents and branches intact.

### Roadmap Evolution

- Phase 07.3 inserted after Phase 7: Render stock card actions without filled buttons and document the emphasis rule (#466) (URGENT)
- Phase 07.4 inserted after Phase 07.3: Showcase CoreUI and Tabler in the docs and public Theming page (#470); approved GSD handover includes the same four Orders/Order detail screenshots in both locations.
- Phase 07.5 inserted after Phase 07: Report concurrent workflow transitions as refusals (#483) (URGENT)
- Phase 08.1 inserted after Phase 8: Check access on built-in table links by default (#487) (URGENT)
- Phase 08.2 inserted after Phase 8: Let nested collections decide link permission by parent (#488) (URGENT)
- Phase 08.3 inserted after Phase 8: Plain views: a public request check after the ancestor guard (#489) (URGENT)
- Phase 08.4 inserted after Phase 8: Discover registered ViewSets for project checks (#492) (URGENT)
- Phase 08.5 inserted after Phase 8: Reserve E332 and E333 for the datetimepicker extension (#476) (URGENT)
- Phase 08.6 inserted after Phase 8: Inaccessible actions: hide for a permission refusal, disable for a state refusal (#494) (URGENT)
- Phase 08.6.1 inserted after Phase 08.6: issue 507 (URGENT)
- Phase 08.6.2 inserted after Phase 08.6.1: issue 506 (URGENT)
- Phase 08.7 inserted after Phase 08.6: Anatomy of a CRUD page — interactive documentation guide (#511) (URGENT)

## Session Continuity

Last session: 2027-01-01T16:57:41.262Z
Stopped at: Phase 08.7 complete for #511. Phase 8 remains paused at 08-04-02 in its launch worktree.
Resume file: None

Full prior state, decisions, quick-task ledger and checkpoints are preserved verbatim in
[STATE history](history/STATE-2026-12-05.md). Historical pending statements there are snapshots, not current status.

## Performance Metrics

| Plan | Duration | Tasks | Files |
|------|----------|-------|-------|
| Phase 06.67 P01 | 22 min | 3 tasks | 11 files |
| Phase 06.66 P01 | 9min | 3 tasks | 8 files |
| Phase 06.66 P03 | 4min | 2 tasks | 6 files |
| Phase 06.66 P04 | 4min | 2 tasks | 4 files |
| Phase 06.66 P02 | 5min | 2 tasks | 5 files |
| Phase 06.66 P05 | 8min | 3 tasks | 7 files |
| Phase 06.66 P06 | 15min | 2 tasks | 2 files |
| Phase 07.1 P01 | 23min | 3 tasks | 9 files |
| Phase 07.3 P01 | 30min | 3 tasks | 15 files |
| Phase 07.4 P01 | 10min continuation | 3 tasks | 9 files |
| Phase 07.4 P02 | 13min | 3 tasks | 7 files |
| Phase 07.5 P01 | 6min | 2 tasks | 9 files |
| Phase 07.5 P02 | 4min | 2 tasks | 5 files |
| Phase 07.5 P03 | 6min | 2 tasks | 7 files |
| Phase 07.5 P04 | 6min | 2 tasks | 9 files |
| Phase 08.1 P01 | 20min | 2 tasks | 2 files |
| Phase 08.1 P02 | 21min | 3 tasks | 6 files |
| Phase 08.1 P03 | 23min | 3 tasks | 9 files |
| Phase 08.2 P01 | 10min | 3 tasks | 6 files |
| Phase 08.2 P02 | 8min | 2 tasks | 9 files |
| Phase 08.2 P03 | 32min | 2 tasks | 7 files |
| Phase 08.3 P01 | 50min | 3 tasks | 6 files |
| Phase 08.3 P02 | 10min | 2 tasks | 2 files |
| Phase 08.3 P03 | 14min | 3 tasks | 7 files |
| Phase 08.3 P04 | 10min | 3 tasks | 9 files |
| Phase 08.4 P01 | 8min | 3 tasks | 6 files |
| Phase 08.4 P02 | 32min | 3 tasks | 7 files |
| Phase 08.5 P01 | 13 min | 3 tasks | 4 files |
| Phase 08.6 P01 | 16 min | 2 tasks | 5 files |
| Phase 08.6 P02 | 17 min | 3 tasks | 7 files |
| Phase 08.6 P03 | 18 min | 2 tasks | 8 files |
| Phase 08.6 P04 | 17 min | 2 tasks | 7 files |
| Phase 08.6 P05 | 18 min | 3 tasks | 9 files |
| Phase 08.6 P06 | 36min | 3 tasks | 6 files |
| Phase 08.6.1 P01 | 4 min | 3 tasks | 6 files |
| Phase 08.6.2 P01 | 3 min | 3 tasks | 5 files |
| Phase 08.7 P01 | 10min | 3 tasks | 12 files |
| Phase 08.7 P02 | 12min | 3 tasks | 7 files |

### Quick Tasks Completed

| # | Description | Date | Commit | Status | Directory |
|---|-------------|------|--------|--------|-----------|
| 261207-k35 | Refresh README and landing page features and scope (#472) | 2026-12-07 | 7429fe8e | — | [261207-k35-update-readme-and-landing-page-scope-and](./quick/261207-k35-update-readme-and-landing-page-scope-and/) |
| 261215-iuw | Honor default model managers in core and Guardian ViewSets (#481) | 2026-12-15 | aa45cd33 | Verified | [261215-iuw-fix-issue-481-default-model-managers](./quick/261215-iuw-fix-issue-481-default-model-managers/) |
| 261220-d4p | Document the default model manager fix (issue 481) | 2026-12-20 | c63b3120 | — | [261220-d4p-document-the-default-model-manager-fix-i](./quick/261220-d4p-document-the-default-model-manager-fix-i/) |
| 261228-qtp | Add the AI assistants guide and ready-made prompts (#477) | 2026-12-28 | 0325fd9d | Needs Review | [261228-qtp-issue-477](./quick/261228-qtp-issue-477/) |
