# django-crud-views — Concept Review Follow-ups

## What This Is

`django-crud-views` is a reusable Django package: CRUD class-based views grouped into ViewSets, Bootstrap 5 theme,
plus five extension apps (object detail, workflow, polymorphic, guardian, and opt-in experimental navigation).
The icon, button and theming work is complete, along with the stability policies for theme names and check IDs.
A Django system check can discover ViewSets through the URL configuration and audit registered views.
Projects can use `CrudView.cv_check_request()` to authorize direct requests after ancestor admission.
The framework enforces action state independently. Core 1.0.0rc1 is published. The [roadmap](ROADMAP.md)
tracks the ecosystem launch and the changes planned for rc2.

## Core Value

Every public theme name (label-mode defaults, class-table keys, icon names, leaf templates, JS adapters) settles once,
consistently, before 1.0.0 freezes it — no public name changes twice.

## Requirements

### Validated

- ✓ Phase 08.7 (#511) links 28 parts of five illustrated CRUD examples to their configuration and styling.
  Readers can select a number or a name, or use the same linked tables with JavaScript disabled.
  The [technical checks](phases/08.7-anatomy-of-a-crud-page-interactive-documentation-guide-511/08.7-VERIFICATION.md) and
  [both maintainer checks](phases/08.7-anatomy-of-a-crud-page-interactive-documentation-guide-511/08.7-UAT.md) passed.

- ✓ Phase 08.6.2 (#506) aligns 12 reference and FAQ passages with six companion skill passages.
  The guides explain when child links check access and why a disabled button has no usable URL or POST form.
  All [six technical checks](phases/08.6.2-issue-506/08.6.2-VERIFICATION.md) and
  [both maintainer checks](phases/08.6.2-issue-506/08.6.2-UAT.md) passed.

- ✓ Phase 08.6.1 (#507) identifies the action key or qualified view name in warnings and strict-mode errors
  for unreadable `cv_inaccessible_actions` values. Keyless actions omit the label. Only warnings mention
  `using mode 'hide'`. All [seven checks](phases/08.6.1-issue-507/08.6.1-VERIFICATION.md) passed.

- ✓ Phase 08.6 (#494) lets a view hide an action refused by permission and disable one refused by state.
  `cv_inaccessible_actions` accepts `{"permission": mode, "state": mode}` on the setting, the ViewSet and the view;
  buttons, menus, card actions and table link columns read the mode by reason. All
  [61 technical checks](phases/08.6-inaccessible-actions-hide-for-a-permission-refusal-disable-f/08.6-VERIFICATION.md) and [six maintainer checks](phases/08.6-inaccessible-actions-hide-for-a-permission-refusal-disable-f/08.6-UAT.md) passed.

- ✓ Phase 06.69 (#445) gives readers a working project at the end of each of the six tutorial parts.
  Hosted CI passed all 14 supported combinations and caught the deliberately broken Part 2 detail link.
  All [30 verification checks](phases/06.69-make-the-tutorial-runnable-part-by-part-with-a-checkpoint-te/06.69-VERIFICATION.md)
  and [five acceptance checks](phases/06.69-make-the-tutorial-runnable-part-by-part-with-a-checkpoint-te/06.69-UAT.md) passed.

- ✓ Phase 08.5 (#476) reserves `crud_views.E332` and `crud_views.E333` for the datetimepicker extension.
  Existing `SILENCED_SYSTEM_CHECKS` entries keep their meanings. All four issue criteria,
  [seven technical checks](phases/08.5-reserve-e332-and-e333-for-the-datetimepicker-extension-476/08.5-VERIFICATION.md)
  and the [maintainer compatibility review](phases/08.5-reserve-e332-and-e333-for-the-datetimepicker-extension-476/08.5-UAT.md) passed.

- ✓ Phase 08.4 (#492) lets a project check views registered by included URL configurations.
  Guardian composition and bulk checks each discover views on their first call and still check known views
  if discovery fails. All five issue criteria, [13 technical checks](phases/08.4-discover-registered-viewsets-for-project-checks-492/08.4-VERIFICATION.md)
  and [five maintainer checks](phases/08.4-discover-registered-viewsets-for-project-checks-492/08.4-UAT.md) passed.

- ✓ Phase 08.3 (#489) adds a request check after ancestor admission and enforces disabled actions
  on plain views, top-level Guardian lists and nested queryset-only Guardian lists. The trace identifies
  the deciding check. All five issue criteria, [20 technical checks](phases/08.3-plain-views-a-public-request-check-after-the-ancestor-guard/08.3-VERIFICATION.md)
  and [five maintainer checks](phases/08.3-plain-views-a-public-request-check-after-the-ancestor-guard/08.3-UAT.md) passed.

- ✓ Phase 08.2 (#488) lets a nested collection decide whether to offer a link for each parent row.
  The application supplies the role rule and enforces it independently on requests. All five issue
  criteria, 14 technical checks and both [maintainer checks](phases/08.2-let-nested-collections-decide-link-permission-by-parent-488/08.2-UAT.md) passed.

- ✓ Phase 08.1 (#487) aligns built-in child and detail links with row actions. Refused IDs remain
  readable, and each column can opt into rc1 rendering. All six issue criteria, 19 technical checks
  and three [maintainer checks](phases/08.1-check-access-on-built-in-table-links-by-default-487/08.1-UAT.md) passed.

- ✓ Phase 07.5 (#483) reports guarded workflow save conflicts on pages and in modals, preserves the
  winning transition and its history, and documents both caller migrations. All nine issue criteria,
  21 technical checks and four maintainer checks passed. See the [acceptance record](phases/07.5-report-concurrent-workflow-transitions-as-refusals-483/07.5-UAT.md).
- ✓ Public CoreUI/Tabler showcase and matching documentation gallery, four canonical real captures, root navigation and German visitor copy — Phase 07.4 (#470); 3/3 plans, 21 automated/inspection truths and 3/3 human acceptance checks passed. Example 929, bounded reference 187 and docs 14 tests passed; code review clean and security 10/10 closed. Phase branch is ready to ship; no full core/matrix claim.

- ✓ Unfilled resting stock-card actions with a distinct primary lead, native interaction feedback, consistent emphasis guidance and a four-value restoration recipe — Phase 07.3 (#466); 1/1 plan, 8/8 technical truths and 2/2 human UAT checks passed. Core 22,040 passed with 29 inherited skips; 584 JavaScript tests, strict docs and review fixes verified. Ready to ship.

- ✓ Condition-unique system check IDs, a guarded 114-ID reference and stable-ID policy — Phase 07.1 (#447); 1/1 plan, 7/7 must-haves and four local acceptance criteria verified. Full core 21,688 passed with 29 existing skips; two later documentation/test review fixes passed focused checks and independent re-review. Phase branch is ready to ship; no full-matrix or downstream claim.

- ✓ Four-tier theme policy, canonical finite inventories, nine template contexts and public icon-renderer lookup — Phase 07 (#446); 4/4 plans, 19/19 technical truths and 2/2 human reviews passed. Core 21,870 tests and JavaScript 584 passed; review is clean and 11 security threats closed. Companion PRs are published and issue #89 closed. Core integration must precede companion CI rerun/merge; no release or merge is claimed.
- ✓ Declared core/four-extra runtime minima tested in a separate blocking CI job and documented with the Bootstrap 5.3.3 template reference target — Phase 07.2 (#448), STAB-05; 4/4 plans, independent 19/19, hosted job 146006277419 passed both complete recorder modes (21,735 passed/43 skipped each). Draft PR #463; not merged.

- ✓ Checklist-first migration guide with grouped navigation, preserved anchors/recipes and executable documentation guards — Phase 06.67 (#443); 1/1 plan, 14/14 automated truths and 1/1 human UAT passed on 2026-12-05. The 06.66 migration CardAction exemption was removed after integrating PR #459; 1,038 combined documentation/API checks pass.
- ✓ App-developer API tiers, canonical exports, provisional deletion composition, complete tag catalogue and three-direction guard — Phase 06.66 (#442, #89); six plans, 24/24 must-haves verified. Core 21,591 passed with 29 skips; example 18 tests plus 78 subtests and strict docs passed. One review warning fixed and independently verified; issue #89 was left open for Phase 7 and is now closed by that phase. Merged in PR #459.
- ✓ Complete, executable base/layout recipes and absence-only W111 for the configured global Django layout's literal inheritance chain — Phase 06.68 (#444); 6/6 verified, final core suite 21,486 passed, focused coverage on four Django series, strict docs and clean corrective code review. Merged in PR #458; three optional UI advisories remain deferred.

- ✓ Fail closed for missing/falsy core permissions and preserve private Guardian child-parent link checks — Phase 06.11; shipped in [PR #321](https://github.com/jacob-consulting/django-crud-views/pull/321) on 2026-11-05. Acceptance is recorded in the PR; local planning artifacts are not retained.
- ✓ Theme workflow badges through the class registry, share the form frame and contain history scrolling — Phase 06.12; shipped in [PR #323](https://github.com/jacob-consulting/django-crud-views/pull/323) on 2026-11-05. Acceptance is recorded in the PR; local planning artifacts are not retained.

- ✓ SonarQube cleanup before the stability freeze — Phase 06.59 (#426); phase verification passed and shipped in PR #433.

- ✓ Executable README quick start, complete reference navigation and current reference prose — Phase 06.64 (#440); three plans, 14/14 verified and 5/5 UAT checks passed. Shipped in PR #450; final acceptance records integrated locally on 2026-12-05.

- ✓ Stable public imports match stability.md's core list, and the ordered-down permission view is `OrderedDownViewPermissionRequired` (hard rename, migration-guide entry) — Phase 06.62 (#438); 3/3 plans, 13/13 must-haves verified. Shipped in PR #457.
- ✓ All six apps ship complete German catalogues, remaining visible strings translate, and `nox -s i18n` guards catalogue freshness and rendering in PR and release lint — Phase 06.61 (#437); 6/6 plans, 18/18 must-haves verified. Shipped in PR #455.
- ✓ Workflow state sorting, polymorphic unknown/foreign content types (404) and naming-check diagnostics fixed — Phase 06.60 (#436); 4/4 plans, 12/12 must-haves verified. Shipped in PR #456.
- ✓ Django 6.1 core/example CI, guarded example dependency resolution, rc-capable version tooling and current six-app security policy — Phase 06.63 (#439); four plans, 20/20 verified and three maintainer acceptance reviews passed. Regular matrices retained 4.2/5.2/6.1 under the approved amendment; Django 6.0 was restored before wave 1 shipping (see Key Decisions). Shipped in PR #452.
- ✓ Tabler and CoreUI run their complete theme-owned sessions against the selected core checkout as advisory PR checks, with installed-source provenance and contributor triage guidance — Phase 06.65 (#441); 11/11 verification, 2/2 human UAT and hosted green/red/green passed. Temporary replay PRs closed unmerged; shipped in PR #454.

- ✓ Earlier ordinary theme classes control the opt-in stock tree's visual defaults while stock Bootstrap geometry, independent ancestor styling and keyboard disclosure remain preserved — Phase 06.58 (#430); 2/2 plans, 9/9 must-haves, clean deep review and 24/24 UI audit. Existing class slots and paired migration guidance carry the change; shipped in PR #431.

- ✓ Explicit-root/current-view navigation recipe and guarded flat question detail preserve questionnaire scope, current identity and sibling route families; checked comparison links and source-data permissions are documented — Phase 06.57 (#428); 2/2 plans and 2/2 human UAT checks passed. Shipped in PR #429.

- ✓ Experimental navigation lives in the optional `crud_views_experimental` app within the same distribution, with discoverable docs/example sections, owner navigation, saved-answer Preview, guarded per-instance Help and theme-configurable heading hierarchy — Phase 06.56 (#425); 8/8 plans, 24/24 technical truths and 3/3 human UAT checks passed. Shipped in PR #427.

- ✓ Opt-in named menus and owner-rooted entity trees share explicit target access checks, retained HTML/data results, finite experimental theme slots and measured count-only diagnostics. The example uses a standard Bootstrap navbar and the accepted questionnaire split layout/list, with reusable A/B/C blueprints — Phase 06.55; canonical 82/82, UAT three checks, review findings resolved and security 34/34.

- ✓ Generated non-active breadcrumb destinations respect target permission/state checks, retain denied titles without URLs and reuse guarded ancestor instances — Phase 06.54 (#419), stage 4. Three plans/seven tasks complete; 20/20 verified, AC1–AC5 and six decisions honored. Review found and closed a disabled-anonymous Guardian regression with a bounded default-hook correction. Current core20,499 and examples637+300 subtests pass; shipped in PR #422.

- ✓ Guardian create preserves concrete-compatible supplied-parent identity, and the public link checker requires exact own-ViewSet target registration — Phase 06.53 (#418). Three plans/seven tasks complete; 12/12 must-haves and AC1–AC6 verified, clean deep review, seven mitigations closed. Final core 20,441 and examples 637 plus 300 subtests pass. Integrated through PR #420 and shipped to main with the link-access feature in PR #421.

- ✓ Stable opt-in `check_link_access` and `LinkAccess`, complete metadata-only caller validation, inherited core/Guardian decisions and three executable documented examples — Phase 06.52 (#414), stage 3c. All three plans/seven tasks and nine local acceptance criteria complete; 17/17 verified, clean deep review, nine threats closed, 20,397 core tests and 637 examples plus 300 subtests pass. Private consumers/request behavior and protected baselines remain unchanged; shipped to main with the link-access feature in PR #421.

- ✓ Nested Guardian links and Cancel honor declared parent and known higher-ancestor gates; create actor/parent admission precedes overrides, obsolete adapters are removed, and request authorization plus the documented parent-only limitation are preserved — Phase 06.51 (#413), stage 3b. All seven plans and eight acceptance criteria complete; 28/28 verified, clean deep review, 19 authored threats closed, 20,119 core tests and 637 examples plus 300 subtests pass. Stage 3c is complete in Phase 06.52; shipped to main with the link-access feature in PR #421.

- ✓ User-owned Guardian grant reuse with independent destination permission/state checks, explicit retained-user lifetime, measured list/navbar savings and preserved request/trace rules — Phase 06.49. Five plans/11 tasks complete; 21/21 truths and 9/9 decisions verified, deep review clean, 15 authored threats closed, full core 18,934 passed. Recorder-enabled CI, installed distribution and full version matrix remain uncertified.

- ✓ Private link permission/state check, narrowed own-object hook arguments, fail-closed nested Guardian create own access, and paired Breaking/migration guidance — Phase 06.48. Nine plans/21 tasks complete; verification 24/24 across 99 declarations, frozen 1,178 outcomes preserved, 18,915 full-suite tests passed, deep review clean, 31 authored threats closed. Approved stage-1 limitations remain documented; no browser/downstream/full-matrix certification claimed.

- ✓ Bulk toolbar destination entry gates shared by table/card controls, request-local effective actions, bounded rendering costs and unchanged submission authorization — Phase 06.46; verified 7/7, all six decisions honored, eight threats closed. Full suite17,281 and examples637+300 subtests passed; the N6-01 LOW presentation exception residual was fixed in the follow-up (buttons evaluated before template rendering).

- ✓ Destination-driven bulk semantic variants, four theme keys and dedicated nine-field leaf with byte-identical stock controls — Phase 06.47; 16/16 verified, six tasks covered, security9/9 and clean independent review after icon-contract documentation fix. Full Python suite17,264, JavaScript512 and integration2 passed; downstream/browser/full-matrix claims excluded.

- ✓ Six manage/formset CSS tokens with exact Bootstrap/literal fallbacks, nested theme-root mappings, gx-3 compact grids and enforceable source/docs contract — Phase 06.44; technical verification9/9, visual UAT1/1, security6/6 and clean independent review after capture-path fix. Supported-runtime full suite16,548 passed; no broader compatibility-matrix or downstream-theme claim.

- ✓ Three existing-registry breadcrumb class keys with byte-identical defaults and matching effective table sort icons/aria-sort — Phase 06.43; verification 8/8, decisions 4/4, security 5/5, four tasks covered and clean 12-file review. Browser/AT and dependency-matrix acceptance unclaimed.

- ✓ Validated startup data-prefix registration, four native component templates, page config and call-time tab discovery with executable theme recipes — Phase 06.42; 22/22 verified, six decisions honored, nine threats closed, deep review clean. Stock component bytes preserved; one approved config attribute added. Native CoreUI/browser/full-matrix acceptance remains outside scope.

- ✓ Current-page table/card bulk selection with permission-gated action forms, scoped eligibility, confirmation and transactional execution; Bootstrap example and guide, including native Cancel opt-in — Phase 06.41; 14 plans complete, 130/130 verification and seven human UAT passes. Installed-distribution/recorder CI pass is user-confirmed; no CI URL/revision was supplied.

- ✓ Six existing-registry navbar class keys and executable owner-heading/startup-registration recipes preserve stock rendering, actions, accessibility and lazy runtime behavior — Phase 06.40.1; verification 9/9, decisions 7/7, security 7/7, five tasks covered and all review findings resolved. Source-only UI scope; no new browser/matrix claim.

- ✓ Opt-in object navbar declarations, owner-stable descendant links, destination permission/state admission, lazy overridable accessible templates, protected tenant example and companion guidance — Phase 06.40; verification38/38, security22/22, clean deep incremental review. Independent component tags and executable recipes complete D-17. Fresh six-width static UI audit23/24; minor landing-copy typography advisory remains. Full matrix/interaction receipts retain their historical source revisions.

- ✓ Immediate-parent permission checks run once for child context/card links, honoring hide/disable, protected-parent actor admission and Guardian provider policy; measured costs, Breaking/migration guidance and navbar handoff delivered — Phase 06.39; verification11/11, review clean, security8/8.

- ✓ `cv_access` validates every version-1 trace against strict internal Pydantic models before printing (stderr diagnostic + exit 2 on failure, never an outcome) and `cv_access --schema` prints the generated JSON Schema; valid output bytes and the public trace API unchanged — Phase 06.37; verification 34/34, schema independently checked by jsonschema at Pydantic 2.14.3 and 2.2.1.

- ✓ Versioned ViewSet configuration CLI across core/Guardian/Resource, shared-builder preservation, bounded values/provenance and verified actual Pydantic2.2.1 contract — Phase06.36; independent9/9 verdict. Seven runtime combinations remain unexecuted.

- ✓ Resource manage pages reuse existing registration, developer/ancestor/database guards, metadata and matrices without implicit Resource reads; full UI/`cv_access` parity, German catalogs and theme/migration contracts — Phase 06.35; canonical verification passed, seven unavailable runtime combinations and four external-theme checks remain unverified.

- ✓ Access tracing through real authorization gates, `cv_access`, opt-in manage forms and German documentation — Phase 06.34; canonical verification and maintainer visual UAT passed. Seven unavailable runtime combinations remain unverified.

- ✓ Structured manage diagnostics with permission holders, strict Guardian object counts, declaration provenance, scoped checks, accessible defaults/help, German locales and migration contracts — Phase 06.33

<!-- Inferred from the existing codebase (0.30.0 + unreleased). -->

- ✓ ViewSet → CrudView registry with auto-generated URL patterns, nested parent/child ViewSets — existing
- ✓ List/Detail/Create/Update/Delete/Action/Ordered views with permission-required variants — existing
- ✓ django-tables2 / django-filter / crispy-forms integration — existing
- ✓ Icon registry (`crud_views.lib.icons`: `register_icon_library`, `register_icons`, `DEFAULT_ICONS`, `BOOTSTRAP_ICONS`) — existing (0.30.0)
- ✓ Button class table (`DEFAULT_BUTTON_CLASSES`, `location:slot[:mode]` keys, W362 checks) — existing
- ✓ Label modes (`icon` / `both` / `label`) for context, list and card actions with setting/ViewSet/view maps — existing
- ✓ Leaf templates (`tags/button/action.html`, `menu_item*.html`, `container.html`) and the `cv_button_data` contract — existing
- ✓ Single alert frame `tags/alert.html` + `alert_data()` (#250) — existing (unreleased)
- ✓ Accessible card pagination with registry icons (#241) — existing (unreleased)
- ✓ `cv.adapters` JS layer for modal, tooltip, collapse — existing
- ✓ Workflow, polymorphic, guardian, object-detail extension apps — existing
- ✓ Django system checks for ViewSet/CrudView configuration — existing

- ✓ **1A** Project-wide label-mode floors, lazy accessor, E108 and instance-safe card overrides — Phase 1
- ✓ **1C** Option A `form:<kind>:<mode>` grammar, finite independent locations, W362 validation and live key-count guard — Phase 2
- ✓ **1B** Filter toggle label modes, constant translated labels, optional icons and accessible disclosure — Phase 3
- ✓ **3A** Alert dismiss through `cv.adapters.alert` (`data-cv-alert-dismiss`, fallback `el.remove()`), golden-first,
  core templates keep `data-bs-*` only in the dropdowns — Phase 4
- ✓ **3B** Table pagination from the `page-previous`/`page-next` registry icons with the card's accessible markup
  (#241); one shared `pagination:hidden-label` key (default `visually-hidden`) for both — Phase 5
- ✓ **2** Form buttons through the `tags/button/form.html` leaf (#257): `"form"` location with owner-first map
  resolution, crispy `Submit`/`Button`/`Reset` as escaped adapters, semantic icons `save`/`cancel`/`filter-reset`,
  form-only E210/E211/W291/W292, `<input>` → `<button>` (Breaking), POST data unchanged, example uses `both` — Phase 6
- ✓ **6.1** Cancel as a native link (#275): `form:cancel-tag` (`button` default / `a`), `Button(tag=...)` override,
  `cv_tag` leaf field, E365; link drops button-only attrs and falls back to a button when disabled or URL-less;
  `viewset.js` unchanged — Phase 6.1

- ✓ **6.2 retained scope** Request authorization, fragment ancestry, inactive-actor denial, named Guardian policy, nested-create state agreement and blocked-delete UI — Phase 6.2; final Playwright acceptance passed. Transferred write-boundary obligations remain active below.

- ✓ **6.4** Conditional ownership/reset, field-aware persistence and edit-only identity policy; page/modal/nested formset lifecycle, scoped A19 round trips and paired migration contracts — Phase 6.4; canonical10/10, Chrome/Orca UAT and independent security44/44 accepted. Storage/application-hook and broader concurrency/PK exclusions remain explicit.

- ✓ **6.3** Callback-safe deletion preview, exception propagation, database alignment and bounded Guardian policy review completed in the roadmap; broader custom-PK compatibility remains the separately tracked issue #286 follow-up.

- ✓ **6.5** Heading presentation, stable object-detail identity/tab selection, semantic badges and alias cleanup; PRES-01–06, paired migrations and public-surface handoff — Phase 06.5; UAT 28/28, canonical verification passed.

- ✓ **6.6** Theme-adoption seams (#277–#280): page-owned forms/helper diagnostics, atomic theme label defaults, independent action-group/alert keys, tested migrations and verified companion delivery — Phase 06.6; canonical25/25, UAT7/7 and security27/27. Runtime/browser limits and three unchanged companion failures remain explicit.

- ✓ **6.7** Dynamic Cancel defaults, independent captured query restoration, destination permissions and guarded template migration — Phase 06.7; canonical32/32 and UAT5/5 passed. Chrome/Orca stock-theme scope and unchanged success-navigation limits are recorded.

- ✓ **6.9** Permission-aware protected blocker links, ordered escaped context, full-page navigation and executable copied-template migration — Phase 06.9; canonical31/31 and explicit confirmation of all 19 UI state rules passed. Verification refreshed after the runnable Library Contract example with Alice/Bob permission contrast.

- ✓ **6.8** Short icon-action tooltips retain full accessible labels; visible labels suppress generated tooltips, with tested copied-template migration — Phase 06.8; refreshed canonical30/30 and existing UAT3/3 passed.

- ✓ **6.10** Plain escaped protected labels, one protected-first display budget (default 50, explicit None unlimited), preserved cascade links and complete deletion enforcement — Phase 06.10; all five plans, six DPV requirements and seven human UAT checks complete. Supersedes Phase 06.9 protected-destination linking; total inspection/filtering/query cost remains unbounded.

- ✓ **6.13** Opt-in workflow view permission with explicit per-transition rules, separate optional request gate, real request/history regressions and complete consumer recipe — Phase 06.13; canonical9/9, WFP-01–05 complete. Default change permission and production behavior preserved.

- ✓ **6.13.1** Model business blockers, shared explicit-actor workflow execution, opt-in native transition buttons, bounded same-database history and rollback-safe refusal recovery; WFX-01–05 delivered, two human UAT checks passed, independent code review clean and all 15 security threats closed.

- ✓ **6.14** Empty `card_root`/`card_header` insertion blocks and an executable cards-first/secondary-table recipe — Phase 06.14; canonical12/12, unchanged default bytes, inherited actions and independent navigation verified.

- ✓ **6.15** Capitalized polymorphic selector labels, exact-model detail groups and exhaustive static validation, documented and adopted in the reference consumer — Phase 06.15; canonical16/16, UAT2/2, security12/12.

- ✓ **6.16** Scalar choice labels with raw/custom ownership, explicit inherited help-text policy, exact textual empty markers and executable composition/migration guidance — Phase 06.16; canonical21/21, all five ODV requirements verified, security11/11 and clean independent review.

- ✓ **6.17** First-open projected accordion groups and lazy theme-owned tab initialization/disposal with exact-source migration recipes — Phase 06.17; canonical15/15, ODT-01–05 complete, clean deep review and security9/9.

- ✓ **6.18** Ancestor authorization for nested ViewSets: one request-local engine validates declared ancestry and enforces typed AncestorPolicy/AncestorPermissions (Read/Write and exact action pairs, full or nearest-only cascade, core or Guardian provider with separate fallback) before independent endpoint-local gates; top-level views do no ancestor work. Legacy `cv_guardian_parent_*` fields removed with paired Breaking/migrating-1.0 guidance — Phase 06.18; ANCE-01–08 complete, re-verification 52/52, UAT 71 rows (gap G-06.18-2 closed by plan 13), measured costs in 06.18-COSTS.md.

- ✓ **6.19** `Table` honours a declared `Meta.sequence` instead of overriding it; tables without one keep `actions` last. The actions column is configured through django-tables2 `Meta` (`sequence`, `exclude = ("actions",)`), documented in the list view reference and FAQ (#337) — Phase 06.19; re-scoped to a one-line fix after the convenience design (automatic `actions` append, `cv_list_actions = None` removal) was reverted, verification 9/9, full suite 12197 passed.
- ✓ **6.21** Snippets a view renders for its own page (header, paragraph, list/card filter header, success and error message) can use `{{ view }}` and, on a child ViewSet, a lazy `{{ parent_object }}` added by `CrudView.cv_get_meta()`; default snippets render unchanged. Documented once in `docs/reference/templates.md` § Snippet variables and linked from messages, nested and breadcrumb pages (#339) — Phase 06.21; verification 15/15, full suite 12216 passed.

- ✓ **6.22** Database-free `viewset.E269` checks for core view and ancestor permission keys, with an executed `Meta.permissions` recipe; concrete-model vocabulary and request-time authorization preserved — Phase 06.22; verification 22/22, security 9/9, deep review clean.

- ✓ **6.20** Independent optional ViewSet display names, lazy translation at metadata resolution, plain blank validation and default-label propagation — Phase 06.20; canonical 15/15, clean deep review, security 9/9, delivered-message and breadcrumb HTML checks.

- ✓ **6.23** Explicit header-icon suppression with plain `Icon.NONE` and `Icon.VIEWSET_DEFAULT`; None-only inheritance, preserved custom content and tested migration — Phase 06.23; canonical13/13.

- ✓ **6.24** Opt-in compact formsets with explicit columns, shared desktop headings, labelled mobile cards and independent nested composition; runnable questionnaire comparison and preserved Django validation errors — Phase 06.24; six plans complete, human UAT 1/1 and canonical verification passed.

- ✓ **6.25** General inherited CompactWidgetCompatible opt-in, bounded widget-only admission bypass and executed custom Select recipe — Phase 06.25; canonical12/12, UAT1/1, six committed browser captures, security7/7 and clean deep review.

- ✓ Independent empty-default conditional/formset legend class hooks, layered overrides and escaped nested fragment rendering — Phase 06.25.1

- ✓ Choice-driven conditional groups with shared native dropdown/radio descriptors, bounded choice clearing and explicit overrides; Customer example with simple/complex navigation and reciprocal documentation — Phase 06.27; 22/22 verified, UAT 2/2.

- ✓ **6.29** Themeable Column1–Column12 via existing registry, render-local complete classes, preserved caller/template ownership and executed recipes — Phase 06.29; canonical 10/10, clean re-review after lazy-extra correction.

- ✓ Queryset-driven conditional fields with upstream/downstream examples, strict matching, documented behavior and source-bound acceptance — Phase06.30 (#360).
- ✓ Compact row borders are local opt-in via `CompactLayout.row_border=False`; Checklist demonstrates borders, compact Request Batches the borderless default; complete-frame suppression takes precedence — Phase06.30, D15.

- ✓ Developer-only core/Guardian diagnostics, explicit group setup, bounded read-only demo developer and write-gated example actions; transactional seed conflict rollback and paired migration guidance — Phase 06.31; 21/21 verified, UAT 1/1 passed, clean independent re-review.
- ✓ **6.32** Button-only workflow transition variants and icons through existing registries, with visible labels, exact fallbacks and preserved workflow behavior — Phase 06.32; canonical 7/7, decisions 9/9, clean deep review and security 6/6.

- ✓ Remaining approved button, action, card, navbar, filter, core Cancel and bulk link consumers share private target-aligned checks, with retained Guardian seams, independent request authorization and paired migration guidance — Phase 06.50 (#412), stage 3a; 34/34 verified, nine acceptance criteria met. Stage 3b is completed by Phase 06.51; stage 3c is complete in Phase 06.52; the feature shipped to main in PR #421.

### Active

- [ ] Phase 8 still needs maintainer approval for the ecosystem launch (#449).

### Out of Scope

- Renaming the `cv_context_actions_label_mode` / `cv_context_action_label_mode` pair — rejected, not deferred: both names stay stable (Phase 1 decision, LATER-02 won't rename)
- E36x check for `container-tag` — tracked separately
- #211 stale-override detection — tracked separately; #259 is now owned by Phase 6.5.
- Unrelated companion changes, merges and releases — Phase 07 explicitly authorized the prepared public-icon branches/PRs and issue #89 disposition; unrelated settings and IDE metadata remain preserved.
- Final 1.0.0 release — follows the rc period; Phase 8 owns the 1.0.0rc1 cut and launch.

## Context

- The #489, #492, #494 and #507 changelog entries remain under Unreleased until the 1.0.0rc2 cut.
- [ROADMAP.md](ROADMAP.md) owns the current phase scope, dependencies and issue-local acceptance criteria;
  [REQUIREMENTS.md](REQUIREMENTS.md) retains the original named requirements and their phase assignments.
- Rc1 wave 1 implementation PRs #450, #452, #454, #455, #456 and #457 are merged. Phase 06.64's final
  acceptance records were integrated locally after its implementation PR merged.
- Tabler and CoreUI are reference consumers and run advisory canaries against the selected core checkout.
- Phase reports retain their original evidence scope and source revisions. This tracking reconciliation
  does not certify fresh whole-main tests or a complete dependency matrix.

## Constraints

- **Developer maintainability**: Every decision must remain understandable, explainable, debuggable, and maintainable
  by the project's developer. Prefer bounded solutions, explicit limits, and self-contained opt-in additions proven
  downstream. Preserve working paths unless a concrete need justifies their added complexity or runtime cost.
  Simplify or narrow designs the developer cannot confidently own; passing tests alone does not justify complexity.
  Apply the project-wide [decision rule](../CLAUDE.md#decision-rule-developer-maintainability) in discussions, plans,
  implementation, and reviews.
- **Compatibility**: Without new configuration, every template renders what it renders today — goldens under
  `tests/test1/golden/` stay byte-identical except where a phase says so (2: form buttons; 3A: alert close;
  3B: table pagination).
- **Process**: One PR / branch per plan phase (`feat/label-mode-defaults`, `feat/filter-toggle-label-mode`,
  `feat/form-key-grammar`, `feat/form-button-leaf`, `feat/alert-dismiss-adapter`, `feat/table-pagination-icons`,
  `docs/stability-theme-surface`).
- **Quality gates**: `pytest tests -n auto`, vitest, `mkdocs build --strict`, `ruff check`, `ruff format --check`
  green before each push.
- **Docs**: Every public-surface change adds a CHANGELOG entry; a `### Breaking` entry also updates
  `docs/migrating-1.0.md`.
- **Hygiene**: No downstream project names in any file; line length 120; double quotes.
- **Regular test matrix**: Python 3.12–3.15 × Django 4.2/5.2/6.0/6.1. The separate manual crispy session retains 4.2/6.0; the declared runtime-floor CI job uses Python 3.12/Django 4.2.8 and both recorder modes (Phase 07.2).

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Build the interactive explanations from the Markdown tables | Maintaining each description and reference link in one place keeps the guide searchable and readable without scripts. | Phase 08.7 verified all 28 entries in both modes. |
| Explain display rules and request authorization separately | A permission filter can pass while state blocks the action. Skipping a column's display check affects only that column. | Phase 08.6.2 verified both refusal mappings and the destination's independent request check. |
| Test each tutorial part in a separate Django project | The finished example can hide missing imports, URLs or views in earlier lessons. | Phase 06.69 verifies all six checkpoints against an installed package and checks that a premature detail link fails on a populated list. |
| Identify the caller in the shared runtime diagnostic | Each caller knows the action or view. Direct queries can run without rendering a control. | Phase 08.6.1 verified the same owner in both modes and one warning per unreadable resolution. |
| Choose hide or disable by the reason of the refusal | A permission refusal should not reveal the action; a state refusal can show that it exists but is unavailable now. | Phase 08.6 verified the mapping declared once on the setting or the ViewSet decides by reason, and that an unreadable value raises only in strict mode. |
| Check full reserved IDs against core source and reference rows independently | A matching error in both inventories can pass the usual comparison. | Phase 08.5 detects either claim or both together and preserves the distinct core warning `crud_views.W332`. |
| Separate URL discovery from the registry snapshot | Importing a URLconf can register views. Callers need control over when imports occur. | Phase 08.4 verified that `url_configuration_loaded()` traverses includes and `ViewSet.registered()` returns the original ViewSets in order without loading URLs |
| Let each check decide how to handle incomplete discovery | The example avoids a partial audit. Guardian can still diagnose known declarations. | Phase 08.4 verified the example stops on failure and Guardian retains its diagnostics. Projects remain responsible for request authorization. |
| Keep link permission, request permission and action state separate | Hiding a link leaves a direct URL reachable. An open form can outlive the state that allowed it. | Phase 08.3 verified the public request hook and a disabled POST returning 403 without a write |
| Keep state checks with the view family that already performs them | Shared dispatch can cover plain views and remaining Guardian lists without duplicating permission checks or loading an object for the default rule. | Phase 08.3 verified request order, query counts and trace attribution |
| Pass the immediate parent to `cv_has_access_for_parent` after the existing actor and ancestor checks | A single page can show projects with different roles for one user. The destination can replace its own link check or call `super()` to retain it. | Phase 08.2 verified independent row decisions, unchanged defaults and separate request authorization |
| Check built-in table links through the same destination hooks as actions | Keep links consistent for each row and reuse known ancestors and grants. Destination views still authorize requests. | Phase 08.1 verified both supported table versions with the stable per-column `check_access=False` opt-out |
| Isolate template values for each checked child or UUID cell | A repeated render can otherwise reuse an earlier anchor after denial | Phase 08.1 verified both bound column lookups and restoration after exceptions |
| Catch `ConcurrentTransition` only at the workflow engine save | Reuse rollback and form validation while preserving unrelated exceptions and unguarded query counts | Validated in Phase 07.5 with stale SQLite instances |
| Keep state comparison opt-in and leave counters and ordinary edit recovery to projects | A state comparison can miss same-state overwrites. Projects choose how to recover unsaved edits. | Phase 07.5 removed `state_increment()` and documented the provisional helper and update recipe |
| Reuse four canonical real captures through native Django staticfiles and MkDocs links, with a manual provenance receipt outside the exported directory | Keeps both publications consistent without a capture service, new theme API or downstream changes | Validated — Phase 07.4; both publishing paths and all three human acceptance checks passed |
| Express stock-card emphasis through exactly four existing class-table values, retaining semantic variants and native hover/focus/active behavior | A bounded presentation change preserves APIs, markup, override mechanisms and the bulk-action exception | Validated — Phase 07.3; regression mutation evidence, real Bootstrap review and 2/2 human checks |
| Keep shared IDs for the same condition; retain W352 for unknown prefixes and use W357 for semantic aliases | Independent silencing requires distinct conditions to have distinct IDs; the original same-commit tie is resolved by existing source order | Validated — Phase 07.1, with all reported collision decisions recorded |
| Guard check IDs with a finite, nonexecuting test-local source reader and explicit reference rows | Protect completeness in both directions without runtime registries or optional-app imports; exclude hidden documentation rows | Validated — Phase 07.1, 114 IDs and negative controls; stable-ID promise excludes message wording |
| Keep exact theme inventories in their canonical references, guard both registry directions and expose only one public icon lookup | Makes compatibility promises traceable without a second registry or new runtime validation; preserves rendering behavior and documented limits | Validated — Phase 07; 19/19 technical truths and 2/2 human reviews |
| Derive exact runtime constraints from inclusive lower bounds, then verify installed versions/origin before both full recorder suites | One bounded opt-in nox session tests all thirteen core/four-extra floors without changing package runtime paths | Validated — Phase 07.2; successful source-bound hosted job and 19/19 independent verification |
| Raise minima only from reproduced failures and ascending passing candidates; align the manual Pydantic pin under the approved amendment | Keeps the declared baseline truthful while preserving manual Django 5.2 selection and fresh exports | Validated — five separately disclosed increases, paired migration guidance and manual 494-test receipt |
| Reorder whole migration-guide sections and validate links through the configured publishing renderer, preserving assertions and recipes | Improves the upgrader route with bounded documentation changes and no new runtime abstraction | Validated — Phase 06.67; 14/14 automated truths and human reading-route acceptance passed |
| Classify at canonical imports and statically guard consumer examples with exact exceptions; expose deletion helpers provisionally without changing execution | Keeps compatibility promises explicit and bounded while preserving existing runtime behavior | Validated — Phase 06.66, 24/24 must-haves |
| Keep base/layout recipes project-owned and inspect only compiled literal inheritance with native loader origins | Copyable examples and a bounded warning preserve existing rendering paths without a new layout framework or expression evaluation | Validated — Phase 06.68; empty parent literals are inconclusive, and E100 remains unchanged |
| Execute the actual README declarations and inspect real MkDocs navigation; keep current reference guidance free of process history | Bounded tests protect published examples and discoverability without changing runtime behavior | Validated — Phase 06.64 |
| Regular matrices retain Django 4.2/5.2/6.1; retire 6.0 from regular CI while floor policy stays separate | Maintainer amendment after PR #452 acceptance; avoid duplicate regular 6.x coverage | Superseded 2026-12-04: maintainer restored Django 6.0 to the regular matrices (all wave 1 PRs, now on main); 4.2/5.2/6.0/6.1 |
| Run theme-owned sessions in two independent advisory jobs and preserve failed suite outcomes alongside installed-core provenance | Catch downstream contract breaks without blocking merges or copying theme setup into core | Validated Phase 06.65; hosted green/red/green, summary UAT and authenticated merge-box observation passed |
| Keep overridable tree appearance in existing class slots and whole-selector :where() defaults, preserving structural and interaction rules | Let earlier ordinary theme classes control compact/plain presentation without new APIs or dimension settings; retain measured Bootstrap geometry through existing p-2 and mb-0 defaults | Validated Phase 06.58; original stock baseline, native keyboard behavior and strict source-bound focused/full reports pass |
| Resolve one saved questionnaire tree from an explicit authorized root and the real flat view; keep request, source and destination permissions separate | Demonstrates the existing API with a bounded example while preserving nested routes and avoiding a shared package change | Validated Phase 06.57; request regressions and both human UAT checks pass |
| Bundle experimental navigation in one explicitly enabled Django app and retain its experimental compatibility policy | Keep core-only startup inert and package ownership clear without a second release process | Validated Phase 06.56; installed-wheel omission/activation and classified inventory pass |
| Keep owner sections and instance Help on existing ViewSet, permission and modal contracts | Preserve saved-answer isolation and unsaved edits with a small example-specific composition | Validated Phase 06.56; browser checks and maintainer UAT pass |
| Separate heading semantics from visual size through existing registry slots | Restore a descending panel/section/page scale while retaining nested h3 semantics and theme overrides | Validated Phase 06.56 gap plan 08; desktop/mobile English/German evidence and visual recheck pass |
| Keep experimental navigation opt-in with explicit declarations, one access-aware retained tree, and 18 classified theme slots | Avoid hidden work and preserve stable rendering paths while allowing bounded experimental evolution | Validated Phase 06.55; 82/82 must-haves, no required gaps |
| Showcase the original Bootstrap 5.3 navbar and use an example-specific shared-owner split layout | Keep the example familiar and maintainable; preserve B for later exploration | Maintainer choice implemented; 25 browser cases pass, blueprints archived |
| Enable count-only navigation diagnostics explicitly in the examples | Make build/render/export costs observable without logging SQL or claiming whole-request totals | 15 logging checks and live records verified |
| Check exact registered breadcrumb destinations with target-owned objects and guard-first ancestor reuse | Keep generated navigation consistent with permission/state policy without extra guarded ancestor reads; preserve prefixes, active data and request authority | Validated Phase 06.54; 20/20, identity/SQL/request regressions pass |
| Deny explicitly disabled Guardian anonymous identities in the default object hook after global fallback | Prevent newly reached breadcrumb checks from crashing public hosts while preserving configured grants and genuine errors | CR-01 fixed and independently reviewed; 16 boundary cases pass |
| Normalize the declared Guardian parent model, preserve the supplied instance, and use child FK fallback only for child-only inputs | Keep row identity and zero ancestor lookups while respecting configured content-type grants | Validated Phase 06.53; concrete/proxy and cold self-FK regressions pass |
| Require exact own-ViewSet registry value identity at the public checker boundary | Inherited attributes alone do not identify a served destination; explicit subclasses, custom keys and card aliases remain supported | Validated Phase 06.53; errors precede all authorization hooks |
| Publish one bounded opt-in public checker with regular enum results; retain the private engine and consumers | Validate caller types and positions before authorization, preserve false denials and known-ancestor limits, and keep the developer-owned implementation small | Validated Phase 06.52; 17/17 must-haves, nine local acceptance criteria, three executed examples; stable at 1.0 |
| Remove retained Guardian rendering exceptions through the existing shared check; gate actors and parents before create overrides | Keep destination-specific ancestry explicit, preserve request authorization and the bounded parent-only/Cancel limitation, and remove obsolete adapters without new public API | Validated Phase 06.51; 28/28 must-haves, eight acceptance criteria, 45 governed matrix changes with no request outcome change |
| Migrate approved link consumers to the private shared check with explicit target ancestry and permission before state | Reuse existing guards and retain bounded Guardian/Cancel behavior, public hook ownership and independent request gates | Validated Phase 06.50; eight approved behaviors, one frozen matrix delta, 34/34 must-haves; measured cost changes retained |
| Keep one private Guardian checker on the supplied Python user; share grants, never destination decisions | Remove repeated grant reads while preserving existing gates; retained users explicitly retain loaded grants and fresh requests observe revocation | Validated Phase 06.49; list 7/14/26 → 7/10/14 queries, Guardian navbar saves 2 owner/4 deep queries |
| Keep stage-1 link authorization private, pass parents separately, and narrow public hook objects before the 1.0 freeze | Preserve request gates and proven core paths while migrating only approved consumers; no new cache or public surface | Validated Phase 06.48; frozen rendering and cost comparisons pass, with approved parent-first own-denial cost and documented L1/L2 limits |
| Reuse the existing non-object destination gate and cache effective bulk actions per request | Keep access/state policy aligned with Cancel without scanning selected rows or changing POST enforcement | Validated Phase 06.46; N6-01 fixed in follow-up: buttons are evaluated before template rendering |
| Normalize bulk controls through the existing form path, then add the destination variant for a dedicated leaf | Preserve native submission/escaping and stock bytes while keeping generic action/form dispatch bounded | Validated (Phase 06.47; 16/16) |
| Register the JS namespace and tooltip placements at theme startup; resolve config at call time | Reuse the existing adapter factory and preserve explicit trigger/factory ownership and Bootstrap defaults without an extra theme script | Validated (Phase 06.45; 9/9); supersedes placement-only wrapper guidance from 06.28 |
| Reuse three ordinary breadcrumb class keys and bound-column sort state | Preserve existing template/resolver paths, default breadcrumb bytes and query links while exposing effective ordering | Validated (Phase 06.43; 8/8) |
| Use six ordinary registry keys and theme-owned owner-heading markup | Reuse existing lookups/context/components without new runtime state, queries or global heading behavior | Validated (Phase 06.40.1; 9/9) |
| Keep object-navbar behavior opt-in in one module and app-owned template placement | Reuse resolved ancestry and destination hooks once, preserving established context-button and request paths | Validated (Phase 06.40; 38/38) |
| Stabilize navbar declarations, full/component tags, three templates and documented context at 1.0 | Executable recipes and separately committed companion guidance make the public surface traceable | Validated (Phase 06.40; companion cab8a85a) |
| Require active configured-group membership for manage diagnostics, including staff/superusers | One shared request/action policy preserves independent CRUD and ancestor authorization | Validated (Phase 06.31) |
| Roll back the entire single-database demo seed on privilege conflicts | Prevent rejected provisioning from exposing a public credential or new privileged membership; preserve existing operator grants | Validated (Phase 06.31; CR-01 fixed and independently re-reviewed) |
| Wrap the factory tooltip initializer for placement-only documentation customization | Preserve existing lifecycle safeguards, explicit placement and library defaults without changing runtime or API | Validated (Phase 06.28; 6/6, executable recipe) |
| Admit exact stock CheckboxInput through existing compact schema and crispy markup; demonstrate it in a separate Checklist ViewSet | Bounded opt-in support preserves native Django semantics, custom-widget boundaries and existing rendering; navigation-only entry keeps one shared example catalog | Validated (Phase 06.26; 17/17, UAT 2/2) |
| Header icons inherit only for None; plain Icon constants name inheritance and suppression | A bounded getter change preserves renderers and dynamic overrides while allowing custom headings to omit inherited icons | Validated (Phase 06.23; 13/13) |
| Resolve optional singular/plural display names only in get_meta; preserve unset metadata and explicit consumer overrides | One bounded opt-in seam reaches existing label consumers without new state, queries or permission changes | Validated (Phase 06.20; 15/15) |
| Keep raw values separate from choice display metadata; resolve help text without mutating shared config | Preserve existing traversal/query costs and custom-template ownership; stock leaves render exact empty text and unlocalized choice fallbacks | Validated (Phase 06.16; canonical21/21) |
| Empty card insertion blocks plus existing ViewSet configuration | Preserve default rendering and proven navigation; themes expose their own overridden blocks and applications translate recipe captions | Validated (Phase 06.14) |

| Detail groups select only explicitly declared exact model keys; static checks traverse every entry | Preserve list/dynamic override paths without fallback mutation, object queries or optional polymorphic coupling | Validated (Phase 06.15; UAT 2/2) |
| Protected labels are static; share one visible-occurrence budget with cascade details | Remove synthetic destination requests while retaining proven cascade hooks and complete enforcement; cap presentation, not total collection cost | Validated (Phase 06.10; UAT 7/7) |
| Developer maintainability is a hard constraint on every decision | The developer must be able to explain, debug, and evolve the solution; bounded scope and incremental downstream adoption keep that ownership practical | Decided (2026-11-04; project-wide) |
| Validate protected destinations after visibility filtering; preserve the shared URL hook and cascade behavior | Link only to certified same-row destinations; unavailable destinations remain readable text | Validated (Phase 06.9) |
| Dynamic Cancel uses allowed origin, configured fallback, then permission omission; successful-save navigation stays independent | Preserve independent form captures and existing success behavior; copied templates use guarded cv_cancel_url | Validated (Phase 06.7) |
| Group findings into phases by dependency, not rank order or one change | Reviewable units; #257 depended on 1A+1C; remaining work follows the rc1 waves | Applied in ROADMAP.md |
| Option A: `form:<kind>:<mode>`; context/list/card retain variants | Independent finite vocabularies preserve W362 boundaries; form rendering and floors remain Phase 6 work | Validated (Phase 2) |
| Label-mode defaults are a per-location floor with package → theme → project-setting precedence; explicit owner modes remain above it | Phase 06.6 D-15 adds register_label_mode_defaults without renaming existing owner APIs or merging their maps | Phase 1 contract extended by Phase 06.6 |
| Original plan 3 Bootstrap fixes could be dropped for an early release | Earlier scope option for roadmap Phases 4 and 5 | Historical; both phases shipped |
| Initial milestone limited to the five findings | Original scope kept the concept review bounded | Superseded by the approved rc1 roadmap, including Phases 06.60–8 |
| Keep `cv_context_actions_label_mode` / `cv_context_action_label_mode` names; freeze as stable (LATER-02 → won't rename) | No renames before freeze; docs sharpen the distinction | Decided (Phase 1 discussion) |
| `CardAction.no_label` / `cv_no_label` removed before 1.0 (LATER-01), outside Phase 1; Phase 7 lists it as "deprecated, removed in 1.0.0", never stable | Superseded by `label_mode="icon"` | Decided (Phase 1 discussion) |
| E108 is an Error for unknown location keys and invalid modes; valid keys derive from `LOCATIONS` | Typos fail loudly; Phase 6's `"form"` extends it automatically | Decided (Phase 1 discussion) |

| Preserve the public classmethod resolver and honor own instance card modes in rendering | Retains subclass hooks and request-local overrides without shared class mutation | Validated (Phase 1 gap closure) |
| Resolve the filter's declared key once for the toolbar; keep list-row resolution independent | Label templates and toolbar leaves share the mode without overriding row maps | Validated (Phase 3 review fixes) |
| Validate resolved filter modes through the shared strict/log-and-floor policy | Runtime configuration errors retain diagnostics before custom label rendering | Validated (Phase 3 review fixes) |
| Release filter label-mode support as Fixed; document copied-template migration | Default bytes remain unchanged while configured context floors now apply | Validated (Phase 3) |
| Core performs no catch/log/fallback after a custom alert adapter fails; the `el.remove()` fallback lives only in the default adapter | Adapter owns its outcome and errors; core stays a thin delegated click listener | Validated (Phase 4) |
| Alert dismiss change released as Breaking with a copied-template migration; `data-bs-*` audit scoped to core templates | Only copied `alert.html` overrides need the one-attribute edit; object-detail layouts keep Bootstrap collapse/tab attributes | Validated (Phase 4) |
| One shared `pagination:hidden-label` class key for table and card pagination (not `table:hidden-label`) | One setting restyles both components; the default card bytes stay unchanged | Validated (Phase 5) |
| Form buttons resolve their mode from the owning view (render form `cv_view`, else helper, else page) and select that owner's whole form map | Formsets and nested forms follow their own view; maps never merge across owners | Validated (Phase 6) |
| Form values render as literal escaped text, never as Django templates | Removes crispy's template-injection path; the only visible change is `<input>` → `<button>` | Validated (Phase 6) |
| Filter helpers render a private deep-copied layout prepared in `get_attributes()` with a `get_form_actions()` hook | Field-only subclasses, `form=` and `add_input()` keep working without crispy template overrides | Validated (Phase 6) |
| Table `pagination.previous`/`pagination.next` blocks carry their own availability guards and run on disabled ends; released as Breaking with a tested override recipe | Theme overrides keep all django-tables2 block names; an unguarded copied override is the one thing that must change | Validated (Phase 5) |
| Cancel-link eligibility is semantic kind `cancel` + native type `button`, never name/URL/adapter class | `Button` subclasses stay eligible; submit/reset can never become links | Validated (Phase 6.1) |
| Button-only attribute filtering lives in the normalizer (`_anchor_attrs`), not the leaf; disabled or URL-less cancels fall back to `<button>` | One authoritative escaped `href`; custom leaves receive clean `cv_flat_attrs` | Validated (Phase 6.1) |
| A `tag` returned from `get_cancel_button_kwargs()` now raises — filed under the Form buttons Breaking entry with migration guidance | 0.30 rendered it as an attribute; the behavior change must be documented | Validated (Phase 6.1) |

| Complete the retained 6.2 scope while explicitly transferring deletion and residual Guardian review to 6.3 | Preserve measured fixes without claiming unresolved callbacks/converters/database guarantees | Decided; 6.3 remains open |
| Normalize nested-create rendered state against the target URL parent while preserving permission and label inputs | Controls agree with direct requests without broadening authority | Validated (WR-01, Phase 6.2) |

| Preserve source-bound companion evidence while excluding only Git-ignored, untracked IDE metadata | Exact source/index/settings checks remain strict; ordinary IDE use must not invalidate delivery | Validated (Phase 06.6) |
| Follow successful form POST redirects in fixture regression tests | Persistence alone did not reveal an unregistered detail link on the destination list | Validated (Phase 06.6 UAT repair) |

| Keep the workflow change default; document opt-in view access with explicit transition permissions | Existing page, action, choice and execution checks remain independent; optional hook denies direct requests as well as disabling controls | Validated (Phase 06.13) |
| Authorize nested requests through one shared ancestor engine; endpoint-local gates stay independent and never waive or are waived by ancestry | One traceable mechanism across plain/core/Guardian/manage/Resource compositions; denial stops deeper lookup, state and writes | Validated (Phase 06.18) |
| Fail closed with a named ImproperlyConfigured when a permission key has no vocabulary entry (core ancestry and Guardian local gates); render-time cv_has_access returns False | An unmigrated permission must never grant or crash with a raw TypeError | Validated (Phase 06.18 gap closure, plan 13) |
| Configure the list table's actions column through django-tables2 `Meta` (`sequence`, `exclude`), not crud_views convenience logic | One `Meta` line expresses what the reverted append/exclude-merge helpers did with hidden rules and edge cases (CLAUDE.md maintainability rule) | Validated (Phase 06.19 re-scope) |
| Expose `view` and a lazy `parent_object` through `cv_get_meta()` (page snippets), preserving label, button and column rendering paths | One code path, zero extra queries unless a template uses `parent_object`; no `request`/`user` key added | Validated (Phase 06.21) |

| Validate core permission declarations from concrete-model metadata after URL registration; keep database-row and Guardian checks at request time | Catches configuration errors before requests without database access or changing authorization | Validated (Phase 06.22) |

| Compact rendering is opt-in per formset node, with explicit columns and request-local heading metadata | Keeps classic paths and independent nested composition understandable; examples reuse existing models and permissions | Validated (Phase 06.24) |

| CompactWidgetCompatible is an empty inherited developer promise; shared schema checks and rendering remain unchanged | One explicit marker and guard allow application widgets without a registry, renderer abstraction or certification claim | Validated (Phase 06.25) |

| Legend styling reuses two empty class keys and existing template tags | Keeps themes independently overridable without changing runtime machinery | Validated (Phase 06.25.1) |

| Reuse one ValueToggle descriptor in server policy and layout; keep choice inference bounded and explicit overrides authoritative | Maintains one traceable condition with native Django validation and no second engine | Validated (Phase 06.27) |

| Numbered columns resolve complete registry classes on a shallow render copy; bridge only exact installed Bootstrap source | Preserves defaults, caller extras and custom-template ownership without a new grid or cache abstraction | Validated (Phase 06.29) |

| Resolve transition presentation on copied actions with eight workflow-owned variant keys and the existing icon helper | Keeps optional-app imports safe, preserves exact submit-label fallbacks and avoids a new rendering abstraction | Validated (Phase 06.32) |

| Prepare manage diagnostics after authorization with bounded queries and preserve lazy legacy template contracts | Keeps diagnostic data traceable without changing enforcement or breaking existing overrides | Validated (Phase 06.33) |

| Reuse the shared ManageView and diagnostic runner for Resources; add only bounded registration, metadata and presentation branches | Avoid a second diagnostics implementation and preserve model/Guardian queries, permissions and trace contracts | Validated (Phase 06.35) |
| Share existing configured manage builders and validate explicit versioned wire records; repair supported-floor APIs without version branches | Preserves page contracts and query costs while keeping CLI serialization and compatibility traceable | Validated (Phase06.36) |
| Gate `cv_access` output behind strict internal export models and generate the schema from them; keep the models private and the dataclass `to_dict()` API unchanged | One source of truth for validation and schema without a new public API or changed output bytes | Validated (Phase 06.37) |
| Keep child-link authorization in the existing destination hook, consult only the supplied immediate parent once, and preserve actor admission even with granting custom backends | Align link visibility with the bounded parent contract without fetching ancestors, duplicating Guardian checks or changing public access APIs | Validated (Phase 06.39) |

| Keep bulk actions as ordinary permission-gated form views and use the existing native Cancel opt-in in examples | Bounded behavior remains traceable without selection storage, new URL protocols or changed package defaults | Validated (Phase 06.41) |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd-transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `/gsd-complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated 2027-01-01 — Phase 08.7 verified for #511*
