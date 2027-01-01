# Roadmap: django-crud-views — Concept Review Follow-ups

## Overview

This milestone covers the icons/buttons/theming concept-review follow-ups and the approved 1.0.0rc1 readiness
and release sequence. Waves 1–3 are complete, including the six runnable tutorial checkpoints.
Core 1.0.0rc1 is published. Phase 8 remains open for the maintainer's ecosystem launch checkpoint.

The original design is retained in `superpowers/plans/2026-10-24-concept-review-followups.md`. Current phase
sections and the rc1 waves in Progress govern the remaining work. The core aim remains unchanged: settle each
public name once before 1.0.0 freezes it.

## Phases

**Phase Numbering:**

- Integer phases (1–7): planned milestone work. Each maps to one source-plan phase (noted as "plan 1A" etc.).
- Decimal phases (2.1, 2.2): urgent insertions (marked with INSERTED).

Numeric order is a valid execution order. The dependency graph also allows parallel waves (see Progress).

- [x] **Phase 1: Label-mode defaults** - plan 1A: one project-wide label-mode floor per location (`CRUD_VIEWS_LABEL_MODE_DEFAULTS`, E108) (completed 2026-10-26)
- [x] **Phase 2: Form key grammar** - plan 1C: Option A form kinds implemented, reviewed and verified (completed 2026-10-26)
- [x] **Phase 3: Filter toggle label mode** - plan 1B (#262): the filter toggle honours `icon` / `both` / `label` (completed 2026-10-26)
- [x] **Phase 4: Alert dismiss adapter** - plan 3A: alerts close through `cv.adapters.alert` with no Bootstrap data API (droppable) (completed 2026-10-26)
- [x] **Phase 5: Table pagination parity** - plan 3B: table pagination gets the same registry icons and accessible markup as card pagination (droppable) (completed 2026-10-27)
- [x] **Phase 6: Form-button leaf** - plan 2 (#257): crispy form buttons render as `<button>` through `tags/button/form.html` (completed 2026-10-28)
- [x] **Phase 6.1: Cancel form button as a link (INSERTED)** - #275: themes can opt into native cancel links while preserving the button default (completed 2026-10-29)
- [x] **Phase 6.2: Request authorization and write integrity (INSERTED)** - analysis B1–B7: secure request paths, safe delete previews and truthful Guardian configuration before the freeze (completed 2026-10-30)
- [x] **Phase 6.3: Delete protection and write-boundary integrity (INSERTED)** - issue #282 (completed 2026-11-01)
- [x] **Phase 6.4: Conditional and formset correctness/lifecycle (INSERTED)** - analysis A1–A7: correct conditional state, server save behavior and dynamic formset initialization before the freeze (completed 2026-11-02)
- [x] **Phase 6.5: Remaining presentation contracts and decided cleanup (INSERTED)** - analysis #259/C1/C2 and decided alias cleanup before the freeze (completed 2026-11-02)
- [x] **Phase 6.6: Theme-adoption seams from the Tabler sync (INSERTED)** - issues #277–#280 before the freeze (completed 2026-11-03)
- [x] **Phase 6.7: Dynamic cancel navigation and origin query state (INSERTED)** - #302: dynamic defaults and reliable origin query restoration before the freeze (completed 2026-11-03)
- [x] **Phase 6.8: Action tooltips: short captions and visible-label suppression (INSERTED)** - #304: concise icon tooltips and no redundant generated tooltips on visible labels before the freeze (completed 2026-11-04)
- [x] **Phase 6.9: Protected delete-preview object links (INSERTED)** - #307: link visible protected blockers when related-object linking is enabled (completed 2026-11-04)
- [x] **Phase 6.10: Simplify protected-object previews and cap total displayed objects (INSERTED)** - #316: plain-text protected blockers and one shared preview display budget before the freeze (completed 2026-11-05)
- [x] **Phase 06.11: Core permission and Guardian child-link visibility (INSERTED)** - shipped in PR #321; historical acceptance retained in the merged PR. (completed 2026-11-05)
- [x] **Phase 06.12: Workflow presentation: themeable badges, shared form frame and history scrolling (INSERTED)** - shipped in PR #323; historical acceptance retained in the merged PR. (completed 2026-11-05)
- [x] **Phase 6.13: Workflow permissions: opt-in per-transition access (INSERTED)** - #320: document and test the existing view-gated recipe while preserving the default change gate (completed 2026-11-05)
- [x] **Phase 06.13.1: Workflow validation and execution (INSERTED)** - #322: business blockers, opt-in transition buttons, and a reusable execution helper (completed 2026-11-06)
- [x] **Phase 06.14: Card template insertion blocks and cards-first ViewSets (INSERTED)** - #325: empty card blocks and tested cards-first navigation (completed 2026-11-06)
- [x] **Phase 06.15: Polymorphic labels and per-model detail groups (INSERTED)** - #326: capitalize selector labels, validate model-specific groups, and adopt in tabler-test (completed 2026-11-06)
- [x] **Phase 06.16: Object-detail values and composition guidance (INSERTED)** - #327: readable choices, explicit help-text policy, meaningful empty values, and correct mixin composition (completed 2026-11-06)
- [x] **Phase 06.17: Object-detail accordion initial state and tab adapters (INSERTED)** - #328: open the first accordion group and initialize tabs through theme adapters (completed 2026-11-07)
- [x] **Phase 06.18: Ancestor authorization for nested ViewSets (INSERTED)** - Shared ancestor enforcement under the approved design v2. (completed 2026-11-09)
- [x] **Phase 06.19: Table honours Meta.sequence with explicit Meta column configuration (INSERTED)** - #337: preserve declared Meta.sequence; configure the actions column with Meta.exclude. (completed 2026-11-09)
- [x] **Phase 06.20: ViewSet `verbose_name` / `verbose_name_plural` override that every default label follows (INSERTED)** - #338 (tabler-test finding 28): two optional `LazyStr` fields resolved in `get_meta()`, independently for singular and plural. (completed 2026-11-09)
- [x] **Phase 06.21: Snippet context exposes `view` and `parent_object` (INSERTED)** - #339 (tabler-test finding 29): `cv_get_meta()` adds `view` and a lazy `parent_object` for header, paragraph, filter-header and message snippets; class-level labels unchanged. (completed 2026-11-10)
- [x] **Phase 06.22: Custom permissions: `Meta.permissions` recipe and startup check for `cv_permission` and ancestor pair keys (INSERTED)** - #341 (tabler-test finding 24): document the custom-permission recipe for custom form and action views; new static check `viewset.E269` verifies `cv_permission` and nested ancestor pair keys against the model's declared permissions on core ViewSets; Guardian documented as unsupported. (completed 2026-11-10)
- [x] **Phase 06.23: Explicit header-icon suppression with Icon constants (INSERTED)** - #329: readable per-view suppression, preserved default inheritance, and paired breaking-change/migration guidance; complete and verified. (completed 2026-11-10)
- [x] **Phase 06.24: Opt-in compact formsets: shared desktop headings and nested mobile cards (#347) (INSERTED)** - six plans complete; canonical verification and human grouping/focus UAT passed. (completed 2026-11-11)
- [x] **Phase 06.25: Issue #349** (completed 2026-11-11)
- [x] **Phase 06.25.1: Issue #346** (completed 2026-11-11)
- [x] **Phase 06.26: Issue #351** (completed 2026-11-11)
- [x] **Phase 06.27: Choice-driven conditional groups (#354) (INSERTED)** - approved issue handover; dropdown/radio controllers, shared groups, explicit clearing overrides, and linked documentation/examples. (completed 2026-11-12)
- [x] **Phase 06.28: Tooltip recipe lifecycle safeguards (#355)** (completed 2026-11-12)

- [x] **Phase 06.29: Themeable column helpers (#356) (INSERTED)** - approved issue handover; registry-backed column classes, bounded rendering changes, documentation and regression coverage. (completed 2026-11-12)
- [x] **Phase 06.30: Queryset-driven conditional fields (#360) (INSERTED)** - approved handover; base forms and inline rows, strict category matching, tabler-test adoption, and a focused example app with linked documentation. (completed 2026-11-13)

- [x] **Phase 06.31: Developer-only manage diagnostics (#361) (INSERTED)** - approved issue handover; explicit developer-group access, production diagnostics, group setup command, and migration guidance. (completed 2026-11-13)
- [x] **Phase 06.32: Workflow transition variant and icon metadata (#362) (INSERTED)** - approved low-complexity issue handover; transition metadata, theme classes, icons, and preserved workflow behavior. (completed 2026-11-13)
- [x] **Phase 06.33: Structured manage page (#366) (INSERTED)** - approved D-01–D-30 issue handover; permission matrix, collapsible views and switchable defaults. (completed 2026-11-14)
- [x] **Phase 06.34: Access trace: cv_access command and manage page form (#370) (INSERTED)** - approved D-01–D-23 design; real authorization trace, shell command and opt-in manage form. (completed 2026-11-15)
- [x] **Phase 06.35: Resource manage pages with cv_access parity (#372) (INSERTED)** - approved D-01–D-07 handover; shared ManageView, Resource permission badges, and UI/CLI trace parity. (completed 2026-11-15)
- [x] **Phase 06.36: ViewSet configuration CLI and versioned JSON contract (#371) (INSERTED)** - approved diagnostic command, catalogue and validated text/JSON output. (completed 2026-11-16)
- [x] **Phase 06.37: cv_access Pydantic JSON contract validation and schema (#375) (INSERTED)** - validate the existing version-1 trace with Pydantic output models and add `cv_access --schema`. (completed 2026-11-16)
- [x] **Phase 06.39: Immediate-parent permission checks for child links (#380) (INSERTED)** (completed 2026-11-18)
- [x] **Phase 06.40: Object navbar: opt-in section navigation (#381) (INSERTED)** - all nine plans complete, including independent navbar component tags (plan 09). (completed 2026-11-19)
- [x] **Phase 06.40.1: ViewSet Navigation: theme class keys and owner-heading layouts (#384) (INSERTED)** - expose navbar class keys and document theme-owned owner headings. (completed 2026-11-19)
- [x] **Phase 06.41: Current-page bulk selection and action forms for table and card views (#387) (INSERTED)** - opt-in selection on table and card views, submitted to registered action form views in the same ViewSet. (completed 2026-11-21)
- [x] **Phase 06.42: Theme-registered data-attribute prefix for templates and object-detail tabs (#391) (INSERTED)** - approved U1/U2 handover; theme prefix registration, four templates and the existing object-detail tabs lifecycle. (completed 2026-11-21)
- [x] **Phase 06.43: Breadcrumb class keys and accessible table sort state (#393) (INSERTED)** (completed 2026-11-21)
- [x] **Phase 06.44: CSS tokens for manage pages and formsets with Bootstrap fallbacks (#394)** (completed 2026-11-21)
- [x] **Phase 06.45: Theme-registered JS namespace and tooltip placements (#398) (INSERTED)** (completed 2026-11-21)
- [x] **Phase 06.46: Bulk toolbar: show only actions the viewer can enter (#399) (INSERTED)** - approved D-01–D-06 handover; destination entry gates govern toolbar visibility before the freeze. (completed 2026-11-22)
- [x] **Phase 06.47: Semantic variants for bulk toolbar buttons (#400) (INSERTED)** (completed 2026-11-21)
- [x] **Phase 06.48: Link access check as a private function; narrow obj in cv_has_access and cv_action_enabled (#407)** (completed 2026-11-23)
- [x] **Phase 06.49: Reuse Guardian object grants across navigation checks (#385) (INSERTED)** (completed 2026-11-24)
- [x] **Phase 06.50: Move remaining link consumers to the shared link check - stage 3a (#412) (INSERTED)** (completed 2026-11-25)
- [x] **Phase 06.51: Remove retained Guardian link exceptions - stage 3b (#413) (INSERTED)** (completed 2026-11-25)
- [x] **Phase 06.52: Publish check_link_access as the documented way to decide a link - stage 3c (#414) (INSERTED)** (completed 2026-11-26)
- [x] **Phase 06.53: Fix Guardian create parent resolution for proxies and reject unregistered link targets (#418) (INSERTED)** (completed 2026-11-29)
- [x] **Phase 06.54: Make generated breadcrumb links respect target access - stage 4 (#419) (INSERTED)** - complete: 3/3 plans, 20/20 verified; clean review after CR-01 correction. (completed 2026-11-29)
- [x] **Phase 06.55: Add experimental navigation with dynamic menus and entity trees - stage 5 (#423) (INSERTED)** (completed 2026-12-01)
- [x] **Phase 06.56: Give experimental features their own Django app and clarify questionnaire navigation (#425) (INSERTED)** (completed 2026-12-01)
- [x] **Phase 06.57: Document and demonstrate an explicit navigation root on a flat question detail page (#428) (INSERTED)** (completed 2026-12-02)
- [x] **Phase 06.58: Make stock experimental navigation tree styles easier for themes to override (#430) (INSERTED)** (completed 2026-12-02)
- [x] **Phase 06.59: Resolve all SonarQube findings before Phase 07 (#426) (INSERTED)** (completed 2026-12-03)
- [x] **Phase 06.60: Fix the 500s and unclear naming-check messages found in the 1.0.0rc1 review (#436) (INSERTED)** - rc1 wave 1: workflow sorting, polymorphic create 404s, contextual naming checks and example ordering. (completed 2026-12-04)
- [x] **Phase 06.61: Complete the German catalogues, translate the remaining visible strings and guard them in CI (#437) (INSERTED)** - rc1 wave 1: complete library translations and enforce catalogue freshness in CI. (completed 2026-12-04)
- [x] **Phase 06.62: Make stability.md's core list match the code and rename OrderedUpDownPermissionRequired (#438) (INSERTED)** - rc1 wave 1: accurate public imports, ordered-down class rename and user-facing stability policy. (completed 2026-12-04)
- [x] **Phase 06.63: Prepare packaging, CI and the security policy for 1.0.0rc1 (Django 6.1, pre-release versions) (#439) (INSERTED)** - rc1 wave 1: Django coverage, release-version tooling, demo pin and current security policy. (completed 2026-12-04)
- [x] **Phase 06.64: Fix the README quick start and make every reference page reachable (#440) (INSERTED)** - rc1 wave 1: execute the real quick start, cover documentation navigation and remove reference process wording. (completed 2026-12-05)
- [x] **Phase 06.65: Run the Tabler and CoreUI test suites against core in CI (downstream canary) (#441) (INSERTED)** - rc1 wave 1: non-blocking theme checks against the PR's core checkout. (completed 2026-12-04)
- [x] **Phase 06.66: Classify the documented app-developer API in stability.md and guard it in three directions (#442, #89) (INSERTED)** - rc1 wave 2: explicit API tiers, template-tag catalogue and export/docs guard. (completed 2026-12-05)
- [x] **Phase 06.67: Restructure the 1.0 migration guide so upgraders start with the checklist (#443) (INSERTED)** - rc1 wave 2: checklist-first guide, grouped TOC and preserved links/tests. (completed 2026-12-05)
- [x] **Phase 06.68: Document the base template and layout contract, and warn on layouts without cv_content (W111) (#444) (INSERTED)** - rc1 wave 2: copy-paste template docs and layout-chain warning. (completed 2026-12-05)
- [x] **Phase 06.69: Make the tutorial runnable part by part, with a checkpoint test (#445) (INSERTED)** - rc1 wave 3: self-contained tutorial checkpoints, subprocess verification and current screenshots. (completed 2026-12-29)
- [x] **Phase 7: Theme-surface stability policy (#446)** - rc1 wave 3: theme/extension tiers, public icon renderer and registry guards; check IDs/floors split to 07.1/07.2. (completed 2026-12-06)
- [x] **Phase 07.1: Make system check IDs unique, document them on a check-ID page, and declare them stable (#447) (INSERTED)** - rc1 wave 3: condition-unique check IDs, reference inventory and stable-ID policy. (completed 2026-12-05)
- [x] **Phase 07.2: Test the declared dependency floors in CI and document them (STAB-05) (#448) (INSERTED)** - rc1 wave 3: CI-tested direct-dependency floors and documented Bootstrap target. (completed 2026-12-06)
- [x] **Phase 07.3: Render stock card actions without filled buttons and document the emphasis rule (#466) (INSERTED)** - Outline stock card actions and document semantic variants and emphasis guidance; optional before rc1. (completed 2026-12-06)
- [x] **Phase 07.4: Showcase CoreUI and Tabler with screenshots in the theming docs and example app (#470) (INSERTED)** - Public Theming showcase and matching documentation gallery, with Orders and Order detail screenshots for both themes. (completed 2026-12-07)
- [x] **Phase 07.5: Report concurrent workflow transitions as refusals (#483) (INSERTED)** - Handle django-fsm save conflicts, document the opt-in mixin and remove `state_increment()` before 1.0.0 final. (completed 2026-12-21)
- [ ] **Phase 8: Cut 1.0.0rc1 and launch it with the themes, Extensions and the skill (#449)** - rc1 wave 4, alone: release PR, readiness evidence and ordered maintainer launch.
- [x] **Phase 08.1: Check access on built-in table links by default (#487) (INSERTED)** - For 1.0.0rc2, make child and detail links match their actions and keep denied detail values readable. (completed 2026-12-21)
- [x] **Phase 08.2: Let nested collections decide link permission by parent (#488) (INSERTED)** - For 1.0.0rc2, let the destination decide whether to offer a link for each parent row. (completed 2026-12-22)
- [x] **Phase 08.3: Plain views: a public request check after the ancestor guard (#489) (INSERTED)** - Let projects check a request once ancestors are authorized and before the handler runs. (completed 2026-12-23)
- [x] **Phase 08.4: Discover registered ViewSets for project checks (#492) (INSERTED)** - Let project checks find views registered through the URLconf and make Guardian checks independent of run order. (completed 2026-12-25)
- [x] **Phase 08.5: Reserve E332 and E333 for the datetimepicker extension (#476) (INSERTED)** - Keep core checks from reusing the extension's IDs so each silencing entry still targets one condition. (completed 2026-12-27)
- [x] **Phase 08.6: Inaccessible actions: hide for a permission refusal, disable for a state refusal (#494) (INSERTED)** - For 1.0.0rc2, let one declaration hide a control the user may not use and disable one that only the state refuses. (completed 2026-12-31)
- [x] **Phase 08.6.1: issue 507 (INSERTED)** - Identify the action or view in warnings and errors for invalid `cv_inaccessible_actions` values. (completed 2026-12-31)
- [x] **Phase 08.6.2: issue 506 (INSERTED)** - Align the reference, FAQ and companion skill with how targets handle permission and state refusals (#506). (completed 2027-01-01)
- [ ] **Phase 08.7: Anatomy of a CRUD page — interactive documentation guide (#511) (INSERTED)** - Find the setting, template or class key for a visible part of a CRUD page.

## Backlog decisions

The opt-in URL helper is tracked in [#314](https://github.com/jacob-consulting/django-crud-views/issues/314), outside this milestone.
The integrated URL/access phase was cancelled before implementation. Its plans and discussions remain in the
[retired archive](../superpowers/archive/2026-11-04-phase-06.10-object-derived-nested-urls-and-link-access-parity/README.md). The [maintainer decision](../superpowers/notes/2026-11-04-opt-in-url-helper-decision.md)
supersedes the old integration and prerequisite assumptions. #312 remains a separate open bug issue; neither issue
is a Phase 7 dependency. Phase 7 inventories the implemented surface only.

### Phase 06.38: Bulk actions (#378) (SUPERSEDED)

This placeholder was superseded by Phase 06.41. It is not an active roadmap phase and is excluded from completion counts; no implementation or acceptance is claimed for 06.38.

## Phase Details

### Phase 1: Label-mode defaults

**Goal**: A project sets the label-mode default for each location in one place, and every location reads that floor
from a single accessor. With no configuration, output is unchanged.
**Source**: plan 1A · branch `feat/label-mode-defaults`
**Depends on**: Nothing (first phase). Can run in parallel with Phase 2.
**Parallel with**: Phase 2
**Research/spec**: Not needed (standard pattern: copy the class table's lazy per-key merge). Raise these in the
discussion because Phase 7 depends on them: the `cv_context_action(s)_label_mode` pair, `no_label`, and E108 severity
for unknown keys.
**Requirements**: LMOD-01, LMOD-02, LMOD-03, LMOD-04, LMOD-05, LMOD-06
**Success Criteria** (what must be TRUE):

  1. With `CRUD_VIEWS_LABEL_MODE_DEFAULTS = {"context": "both"}`, every unmapped toolbar button renders icon + text on
     every page. Rows and cards are unchanged, and W292 stops firing for those keys.

  2. `{"card": "label"}` restores the 0.29 card look without touching a view. An explicit
     `cv_card_actions_label_mode = "both"` on a view still wins.

  3. A test using `override_settings` changes the resolved default. An invalid mode outside strict mode logs and falls
     back instead of raising.

  4. An unknown location key or an invalid mode in the setting is reported by `crud_views.E108`. Valid keys come from
     the set of locations, not from a literal.

  5. `grep -n '"both" if card\|or "icon"\|get(key, "icon")' src/crud_views/lib/view/*.py` returns nothing. Goldens
     stay byte-identical, and the docs state per-key merge vs whole-dict replacement for each knob.
**Plans**: 5/5 plans complete, including gap closure

Plans:
**Wave 1**

- [x] 01-01-PLAN.md — Lazy defaults through the real button leaf, strict/log recovery and E108

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 01-02-PLAN.md — Toolbar/list integration, precedence preservation and W292 check safety
- [x] 01-03-PLAN.md — Card resolver, None attribute and compatibility migration

**Wave 3** *(blocked on Wave 2 completion)*

- [x] 01-04-PLAN.md — Canonical configuration docs, decision handoff and final quality gates

**Wave 4** *(gap closure after completed Waves 1–3)*

- [x] 01-05-PLAN.md — Restore instance card modes, preserve resolver hooks and clarify effective-mode guidance

**UI hint**: no (settings and resolution only; no markup change)

### Phase 2: Form key grammar

**Goal**: The class table has one documented, check-enforced rule for what the second key segment means and which
keys take a mode, so form buttons can get mode keys without loosening W362.
**Source**: plan 1C · branch `feat/form-key-grammar`
**Depends on**: Nothing. Can run in parallel with Phase 1.
**Parallel with**: Phase 1
**Research/spec**: Decision settled in 02-CONTEXT.md: Option A `form:<kind>:<mode>` retains form kinds;
context/list/card retain variants. Implementation, external review, human prose UAT and phase verification are complete.
**Requirements**: KEYS-01, KEYS-02, KEYS-03, KEYS-04
**Success Criteria** (what must be TRUE):

  1. `docs/reference/buttons.md#the-class-table` states the chosen grammar: the meanings of the second segment and
     which of them take a mode.

  2. W362 accepts form mode keys of the chosen shape and rejects malformed ones such as `form:submitt:icon` and
     `form:container:icon`.

  3. The location sets are split explicitly (e.g. `VARIANT_LOCATIONS`, `FORM_KINDS`), so adding `"form"` to the
     button-data locations cannot make W362 accept `form:<variant>:<mode>`.

  4. The key count quoted in `buttons.md` is correct, and a test fails whenever it drifts from
     `len(DEFAULT_BUTTON_CLASSES)`. There is no runtime or golden change.
**Plans**: 1/1 plans complete

- [x] 02-01-PLAN.md

**UI hint**: no (checks and docs only)

### Phase 3: Filter toggle label mode

**Goal**: The list filter toggle follows the configured label mode like every other context button, and stays
accessible in each mode.
**Source**: plan 1B (#262) · branch `feat/filter-toggle-label-mode`
**Depends on**: Phase 1
**Parallel with**: Phases 4 and 5
**Research/spec**: Decisions settled in 03-CONTEXT.md; mode/placement, target-default, constant-label and
disclosure contracts implemented and verified. Human UAT passed all four checks; review fixes preserve
independent list-row modes and the shared runtime validation policy.
**Requirements**: FILT-01, FILT-02, FILT-03, FILT-04
**Success Criteria** (what must be TRUE):

  1. `CRUD_VIEWS_CONTEXT_ACTIONS_LABEL_MODE = {"filter": "both"}` renders icon + "Filter" with no `title`. `"label"`
     renders the text only. The default `icon` output is byte-identical (`toolbar_publisher_list.html` golden).

  2. In `label` mode (no icon spans), clicking the toggle still flips `aria-expanded` and persists the open/closed
     state (vitest label-only case).

  3. The toggle's visible text never changes between states. Only `aria-expanded` and the icon change.
  4. "Filter" is a translated msgid and renders in German with the German catalog.

**Plans**: 2/2 plans complete
**Wave 1**

- [x] 03-01-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 03-02-PLAN.md

**UI hint**: no (template branch in an existing component; no new screens)

### Phase 4: Alert dismiss adapter

**Goal**: Dismissible alerts close through the `cv.adapters` seam, so a non-Bootstrap theme no longer copies the
alert frame for a single `data-bs-*` attribute.
**Source**: plan 3A · branch `feat/alert-dismiss-adapter`
**Depends on**: Nothing (independent). Must merge before Phase 7.
**Parallel with**: Phases 3 and 5 (and with anything else)
**Droppable**: Yes. If 1.0.0 must ship early, drop this phase; Phase 7 then lists `tags/alert.html` as a known
Bootstrap-DOM template in `theme.md`.
**Research/spec**: Not needed. Decide in the discussion: add `alert:*` class keys for the frame's literal classes, or
document the frame override in `theme.md` (LATER-06 tracks the keys).
**Requirements**: ALRT-01, ALRT-02, ALRT-03, ALRT-04
**Success Criteria** (what must be TRUE):

  1. A golden of today's dismissible alert is committed first, so the PR shows the markup diff.
  2. Clicking an alert's close button closes it through `cv.adapters.alert.close`, with Bootstrap's `Alert` present.
     Without it, the alert is removed. Alerts injected after page load (e.g. inside a modal) close too.

  3. The stock frame renders `data-cv-alert-dismiss` and no `data-bs-dismiss`. `grep -rn 'data-bs-'
     src/crud_views/templates` lists only the dropdown templates named in `theme.md`.

  4. The example project's flash messages still close. `javascript.md`, `messages.md`, `theme.md`, the CHANGELOG
     Breaking entry and the migration bullet are updated.
**Plans**: 3/3 plans complete

Plans:
**Wave 1**

- [x] 04-01-PLAN.md — Commit the current golden, deliver the rendered dismiss tracer and preserve message rendering

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 04-02-PLAN.md — Prove namespace, dynamic-content and custom/component ownership contracts

**Wave 3** *(blocked on Wave 2 completion)*

- [x] 04-03-PLAN.md — Publish references and migration, then record browser acceptance and final quality gates

Execution waves: 1 = 04-01; 2 = 04-02; 3 = 04-03. The first task commits only the baseline before product edits.

**UI hint**: no (one DOM attribute and JS adapter; no new screens)

### Phase 5: Table pagination parity

**Goal**: Table and card pagination look and behave the same: registry icons, hidden labels and the same accessible
structure.
**Source**: plan 3B · branch `feat/table-pagination-icons`
**Depends on**: Nothing (independent). Rebase after Phase 2 (the key-count line). Must merge before Phase 7.
**Parallel with**: Phases 3 and 4 (and with anything else)
**Droppable**: Yes. If 1.0.0 must ship early, drop this phase; Phase 7 then documents the surface as it is.
**Research/spec**: Not needed. The hidden-label key name is the maintainer's call (PAGE-03 says shared
`pagination:hidden-label`; the plan suggested `table:hidden-label`). Confirm it in the discussion, before Phase 7
freezes it.
**Requirements**: PAGE-01, PAGE-02, PAGE-03, PAGE-04
**Success Criteria** (what must be TRUE):

  1. A golden of today's paginated table is committed first, so the PR shows the markup diff.
  2. A paginated table shows `page-previous` / `page-next` registry icons with translated hidden labels,
     `aria-current="page"` on the active page, non-focusable disabled ends (`aria-disabled="true"`), and a translated
     `<nav>` label. Existing tables2 block names still work for overrides.

  3. One shared hidden-label class key (default `visually-hidden`) is read by both table and card pagination.
     Changing it changes both.

  4. Table and card pagination produce the same accessible structure. The CHANGELOG Breaking (DOM) entry, the
     migration bullet and the `.po` files are updated.
**Plans**: 3/3 plans complete
**Wave 1**

- [x] 05-01-PLAN.md — Commit table baselines, deliver accessible pagination and the shared hidden-label key.

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 05-02-PLAN.md — Verify overrides, query/range behavior and table/card accessibility parity.

**Wave 3** *(blocked on Wave 2 completion)*

- [x] 05-03-PLAN.md — Publish migration guidance, refresh catalogs and record acceptance checks.

**UI hint**: no (markup parity in an existing template; no new screens)

### Phase 6: Form-button leaf

**Goal**: Crispy form buttons render as real `<button>` elements through a crud_views leaf, share the action-button
label-mode and class-table contract, and are safe against template injection. With no configuration, POST data is
unchanged.
**Source**: plan 2 (#257) · branch `feat/form-button-leaf`
**Depends on**: Phase 1 (the `"form"` floor) and Phase 2 (form mode keys, location split)
**Parallel with**: None. This is the last code phase. Before its spec, verify completed Phases 1 and 2 on the
current working branch and record its HEAD SHA plus contract evidence (user decision D-18; no merge to `main` required).
**Research/spec**: **Needs its own spec** (brainstorm) before implementation; highest risk. The spec must settle:

  - the filter buttons' move from `add_input()` into `FormActions`, and a user `formhelper_class` that still calls
    `add_input`

  - the view lookup order
  - dropping value templating
  - one `LEAF_KEYS` set or a separate `FORM_LEAF_KEYS`
  - `form:icon-host`
  - whether an explicit `template=` kwarg is honoured or rejected
  - the crispy floor session

It must also verify Django 6.0's `format_html` removal and jsdom `SubmitEvent.submitter` support.
**Requirements**: FORM-01, FORM-02, FORM-03, FORM-04, FORM-05, FORM-06, FORM-07, FORM-08, FORM-09, FORM-10,
FORM-11, FORM-12, FORM-13
**Success Criteria** (what must be TRUE):

  1. With nothing configured, create, update, delete, cancel and both filter buttons render as `<button type="…">`
     with the same text, classes, `name`, `value` and `id`. `test_delete` posts `{"delete": "Delete"}` unchanged, and
     `#filter-button-reset` is preserved. Before-change goldens show the diff.

  2. `CRUD_VIEWS_LABEL_MODE_DEFAULTS = {"form": "both"}` shows icon + text on save, delete, cancel and both filter
     buttons. `{"form": "icon"}` shows icon-only buttons with a visually hidden label, `title` and
     `data-cv-tooltip="form"`. Setting → ViewSet → view per-key maps and `form:<kind>:<mode>` class keys apply.

  3. A button label or value containing `<b>`, `"><script>` or `{{ request.user }}` renders as escaped plain text in
     both the button body and the `value` attribute.

  4. The workflow submit shows the `workflow` icon and a per-form `submit_icon` wins. An icon-only form button with no
     icon is reported by W292, raises in strict mode, and otherwise logs and renders the label. E210/E211/W291 cover
     the form maps.

  5. The CHANGELOG `### Breaking` entry and the "Form buttons" section of `docs/migrating-1.0.md` exist. The example
     project shows `both` for submit, delete and cancel, and the Tabler follow-up is written into the acceptance note.
**Plans**: 10/10 plans complete

**Wave 1**

- [x] 06-01-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 06-02-PLAN.md

**Wave 3** *(blocked on Wave 2 completion)*

- [x] 06-03-PLAN.md

**Wave 4** *(blocked on Wave 3 completion)*

- [x] 06-04-PLAN.md

**Wave 5** *(blocked on Wave 4 completion)*

- [x] 06-05-PLAN.md

**Wave 6** *(blocked on Wave 5 completion)*

- [x] 06-06-PLAN.md

**Wave 7** *(blocked on Wave 6 completion)*

- [x] 06-07-PLAN.md
- [x] 06-08-PLAN.md

**Wave 8** *(blocked on Wave 7 completion)*

- [x] 06-09-PLAN.md

**Wave 9** *(blocked on Wave 8 completion; prerequisite complete)*

- [x] 06-10-PLAN.md — Preserve copied-layout icon defaults and normalize form icon values (gap closure)

**UI hint**: no (new leaf template replaces existing button markup; no new screens)

### Phase 06.14: Card template insertion blocks and cards-first ViewSets (#325) (INSERTED)

**Goal:** Consumers can extend cards at two empty insertion blocks and configure cards as a ViewSet's landing page with a secondary table, with executable documentation preserving existing rendering, actions, permissions and independent navigation/query-state behavior.
**Requirements**: TBD
**Depends on:** Phase 6
**Plans:** 2/2 plans complete

**Acceptance:** `card_root` is first inside the card root and `card_header` precedes the heading inside the body; unused blocks preserve output and inherited actions/forms. The complete tested recipe registers cards as `list` at the root and table as `table` at `table/`, with switching, home/breadcrumbs, default Save, static Cancel and explicitly allowed table-origin Cancel verified. Card-only fallback and table-first defaults remain unchanged. No routing redesign or downstream-theme implementation.

Plans:
**Wave 1**

- [x] 06.14-01-PLAN.md — Add and verify empty card insertion blocks and the five-block inheritance contract (wave 1)

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 06.14-02-PLAN.md — Publish executable cards-first/table-secondary configuration, prove navigation and preserve compatibility (wave 2)

### Phase 6.1: Cancel form button as a link (INSERTED)

**Goal**: Themes and individual forms can render cancel controls as native navigation links without copying the form
leaf, while unconfigured forms retain today's button markup and behavior.
**Source**: [Issue #275 — Render the cancel form button as a link](https://github.com/jacob-consulting/django-crud-views/issues/275)
**Requirements**: TBD
**Depends on**: Phase 6. Must complete before Phase 7 freezes the theme surface.
**Parallel with**: None
**Success Criteria** (what must be TRUE):

  1. `form:cancel-tag` accepts `button` (default) or `a`, is registrable through `register_button_classes()` and
     overridable through `CRUD_VIEWS_BUTTON_CLASSES`, and participates in the existing W362 key validation.

  2. An explicit `Button(tag=...)` overrides the class-table choice. A cancel control with a URL and resolved tag `a`
     renders a native `<a href>`; without a cancel URL it remains a button regardless of the configured tag.

  3. The link retains the button's id, classes, label mode, icon and applicable extra attributes, omits `name`,
     `value`, `type` and `data-cv-cancel-url`, and navigates without JavaScript, including opening in a new tab.

  4. `cv_tag` is included in `FORM_LEAF_KEYS` and documented with the new key and per-button override. Default button
     markup and behavior remain unchanged, `viewset.js` stays unchanged, and existing custom templates remain usable.
**Plans**: 3/3 plans complete

Plans:
**Wave 1**

- [x] 06.1-01-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 06.1-02-PLAN.md

**Wave 3** *(blocked on Wave 2 completion)*

- [x] 06.1-03-PLAN.md

**UI hint**: no (tag choice in the existing form leaf; no new screens)

### Phase 6.2: Request authorization and write integrity (INSERTED)

**Goal**: Close the request authorization and write-integrity gaps in B1–B6 and settle B7's effective Guardian
configuration before the theme-surface freeze. Authorization and safe context construction remain library-owned.
**Source**: `superpowers/notes/2026-10-28-pre-1.0-before-theme-freeze-analysis.md`, §3 (B1–B7), §8 (slice 6.2), §9 (decisions 1 and 4).
**Canonical refs**: `superpowers/notes/2026-10-28-pre-1.0-before-theme-freeze-analysis.md`; `docs/reference/guardian.md`; `docs/migrating-1.0.md`.
**Requirements**: AUTH-01, AUTH-02, AUTH-03, AUTH-04, AUTH-05, AUTH-06, AUTH-07
**Depends on**: Phase 6.1 for execution order; uses existing core delete/formset and Guardian composition.
Must complete before Phase 7 freezes the affected contracts.
**Parallel with**: None
**Research/spec**: Discuss HTTP DELETE policy (reject or equivalent validated lifecycle), safe protected-object
preview context, and Guardian global-permission configuration/helper/manage-display semantics. The source note's
recommendations are proposals, not locked decisions.
**Success Criteria** (what must be TRUE):

  1. B1: Every allowed deletion method preserves permission, action-state, confirmation/form validation,
     deletion-protection, hooks and transaction/rollback boundaries. HTTP DELETE is explicitly rejected or follows
     the complete validated lifecycle; it cannot inherit a direct-delete bypass.

  2. B2: Formset fragments authorize the target and validate URL-parent/fragment coordinates before rendering.
     Ungranted, revoked, inactive, state-disabled, wrong-parent and missing-object requests disclose no form data
     or choices; authorized fragments retain the documented request and `{html, rows}` protocol.

  3. B3: Protected related objects are filtered before entering template context. No/partial/full related-view
     grants reveal only permitted labels, while deletion remains visibly blocked even if all labels are hidden.

  4. B4/B6: Parent permission `None` retains parent resolution and independent action-state checks. Create
     visibility/access helpers and direct GET/POST agree without crashes or requiring a new child-add grant.

  5. B5: Inactive users, including inactive superusers and group/object grant holders, receive no unauthorized
     rows or object access even when an authentication backend permits inactive sessions.

  6. B7: Guardian has a documented effective global-permission policy. View behavior, the ViewSet helper and
     manage diagnostics are truthful; removal/clarification or inheritance of the inert ViewSet flag is
     explicitly decided and covered by regressions.

  7. Direct-request actor-matrix regressions and native list/card/action/manage/alert/formset overrides prove
     server enforcement independently of presentation. Preserve intentional aggregate purge authority and
     existing parent/global safeguards. Document changed access/config/context behavior; every Breaking entry
     has a paired `docs/migrating-1.0.md` update.

**Scope exclusions**: Conditional/formset lifecycle work A1–A7 (proposed 6.4), presentation/alias cleanup
(proposed 6.5), Tabler theme-adoption seams (proposed 6.6), the jQuery port, and the final stability inventory. Do not reopen completed Phase 6/6.1 acceptance.
**Transfer closure (2026-11-01)**: Phase 6.3 passed 91/91 and completes the transferred deletion and bounded Guardian obligations. Broader Guardian identity compatibility remains unverified under issue #286. The following 2026-10-30 transfer table is historical; A19/A25 and other separate exclusions retain their own dispositions.

**Acceptance reconciliation (2026-10-30)**: All nine plans executed; retained 6.2 scope verified and UAT completed on 2026-10-30, including the final Playwright blocked-delete check. [Issue #282](https://github.com/jacob-consulting/django-crud-views/issues/282) defers
**unresolved CR-02–CR-04 to Phase 6.3** as remediation of this phase's existing promises, not scope erasure.

| Existing criterion / requirement | Retained 6.2 evidence | Outstanding acceptance |
| --- | --- | --- |
| 1 / AUTH-01 | DELETE 405 and named POST lifecycle controls | Callback-safe inspection, unknown converter propagation, database alignment → 6.3 DEL-02/03/04 |
| 3 / AUTH-03 | Filtered protected labels, independent notice, fixed CR-01/WR-02 scope | Callback-free, target-database blocked-state determination → 6.3 DEL-02/04/05 |
| 7 / AUTH-07 | Actor/native-template replay, paired docs | Real-preview/error/routing evidence, preserved authorization and re-review → 6.3 DEL-01–06 |
| 4 / AUTH-04 | Parent-None dispatch and Guardian helper/state cases | WR-01 core rendered-state agreement fixed in quick 261030-csg; final post-fix Playwright UAT passed |
| 2, 5, 6 / AUTH-02/05/06 | Named fragment/inactive/configuration cases | Preserve A19 (proposed 6.4); AUTH-06 residual review and IN-02/03 → 6.3 GUA-01; other findings retain separate dispositions |

See [REQUIREMENTS](REQUIREMENTS.md#acceptance-ownership-split-2026-10-30),
[06.2-ACCEPTANCE](phases/06.2-request-authorization-and-write-integrity/06.2-ACCEPTANCE.md#acceptance-ownership-split-for-issue-282)
and [06.2-REVIEW-DISPOSITION](phases/06.2-request-authorization-and-write-integrity/06.2-REVIEW-DISPOSITION.md).
AUTH-06 residual review and IN-02/IN-03 are explicitly transferred unresolved to 6.3 GUA-01.
WR-01 is fixed by quick 261030-csg (bd31992). IN-01/IN-04 are closed with explicit policy/limitation rationale; IN-05 is fixed.
The revised analysis §8 puts conditional/formset, presentation and Tabler proposals at 6.4/6.5/6.6; only 6.3 is
inserted here. Phase 7 remains last and cannot freeze the affected promises before remediation.

**Plans**: 9/9 plans complete; final automated gates refreshed; canonical verification passed; final Playwright UAT passed; 6.3 transfers completed within reconciled scope on 2026-11-01

Plans:
**Wave 1**

- [x] 06.2-01-PLAN.md — Reject DELETE and secure protected preview context; retain POST integrity

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 06.2-02-PLAN.md — Enforce parent-None state and inactive actor denial

**Wave 3** *(blocked on Wave 2 completion)*

- [x] 06.2-03-PLAN.md — Authorize fragments and validate saved/unsaved ancestry
- [x] 06.2-04-PLAN.md — Remove inert configuration and report per-view manage policy

**Wave 4** *(blocked on Wave 3 completion)*

- [x] 06.2-05-PLAN.md — Replay direct actor and native template matrices

**Wave 5** *(blocked on Wave 4 completion)*

- [x] 06.2-06-PLAN.md — Document migrations and record supported-version evidence

**Gap closure** *(UAT 2026-10-29, gaps G-06.2-1 and G-06.2-3; sequential waves 1-3)*

- [x] 06.2-07-PLAN.md — Guardian delete preview fails closed per model: _PermittedPks resolves against guardian's content type (G-06.2-1 / CR-01)
- [x] 06.2-08-PLAN.md — Blocked deletions: notice without a form, blocked POST 200/422 with exception backstop, flag on every delete page, copy and German catalog (G-06.2-3 / WR-02)
- [x] 06.2-09-PLAN.md — Document both closures, pair CHANGELOG with migrating-1.0.md, update ACCEPTANCE/disposition and re-measure both cached environments

**UI hint**: no (backend enforcement and safe existing template contexts; no new screens)

### Phase 06.3: Delete protection and write-boundary integrity — issue #282 (INSERTED)

**Acceptance scope (2026-11-01):** Guardian identity review is bounded to the tested integer/UUID, exact-key,
queryset/model/type and same-alias predicates in
[06.3-SCOPE-RECONCILIATION](phases/06.3-delete-protection-and-write-boundary-integrity-issue-282/06.3-SCOPE-RECONCILIATION.md).
Broader custom-PK/backend-cast/collation compatibility remains unverified follow-up in issue #286,
outside this phase's completion gate. Four unclassified detector fallbacks are dismissed with recorded reasons.

**Goal**: Remediate unresolved Phase 6.2 CR-02–CR-04: protection inspection respects confirmation/write
boundaries, unknown application failures propagate, and inspection/deletion use the same target database.
Also complete a bounded Guardian policy review of the residual AUTH-06 detector flag and IN-02/IN-03,
preserving 6.2’s implemented and tested policy behavior.
**Source**: [Issue #282](https://github.com/jacob-consulting/django-crud-views/issues/282);
`superpowers/notes/2026-10-28-pre-1.0-before-theme-freeze-analysis.md` addendum 2026-10-30 and §8;
[06.2-REVIEW](phases/06.2-request-authorization-and-write-integrity/06.2-REVIEW.md).
**Requirements**: DEL-01, DEL-02, DEL-03, DEL-04, DEL-05, DEL-06, GUA-01; completes affected AUTH-01/03/07 obligations and owns the residual AUTH-06 review.
**Depends on**: Phase 6.2 implementation/evidence baseline; this dependency does not assert 6.2 verification passed.
**Parallel with**: None
**Planning gate**: Detailed design/implementation plan and maintainer review before implementation. Settle safe
inspection, supported custom behavior, exception translation, routing and override compatibility together.
No architecture is chosen; do not run a blanket automatic `--fix` pass.
**Success Criteria** (all verified within reconciled scope, 2026-11-01):

  1. Real-preview GET, invalid confirmation and custom-protected POST execute no deletion callbacks (including
     SET/default factories); failed valid POST preserves the write boundary. Rollback alone cannot undo external effects.

  2. Established native PROTECT/RESTRICT remains friendly; unknown handlers/converters/model methods/hooks/commit
     callback failures propagate. Nested cascades and stale previews have real commit/rollback evidence in both atomic modes.

  3. Two-database colliding-PK tests, protection on only one alias and instance-aware routing prove alignment of
     protection inspection, deletion, transactions and commit hooks. CR-04's demonstrated impact is false blocking.

  4. Core/Guardian/polymorphic authorization, filtered labels, independent notices and full-page/modal blocked
     responses remain coherent. Real-preview safety tests do not replace the real collector with an empty preview.

  5. Reproduce fixes on Django 4.2/6.0, add supported 5.2 evidence, replay deletion/transaction/authorization suites,
     update deletion/override docs and changelog (Breaking paired with migrating-1.0.md), re-review and reconcile
     affected 6.2 acceptance before closure. Existing green suites are not proof of these uncovered cases.

  6. Bounded Guardian review (GUA-01): examine AUTH-06 policy boundaries, mutable strict-helper policy (IN-02)
     and unknown permission-key diagnostics (IN-03). Give each actionable gap a concrete scenario/expected outcome,
     fix and test confirmed defects, and record explicit dispositions. If the unclassified detector flag identifies
     no additional gap, close it with a documented rationale. Replay policy tests on cached Django 4.2/6.0;
     preserve the completed AUTH-06 implementation. Escalate any substantial policy redesign as a separate scope decision.

**Disposition (2026-11-01)**: Transferred CR-02–CR-04 are repaired and independently verified.
IN-02/IN-03 and bounded CT-01 are fixed; the AUTH-06 detector fallback is dismissed with recovered-source
evidence. CR-01/WR-02 remain fixed in their earlier scope. GUA-01 was added on 2026-10-30 alongside #282;
its broader custom-PK/backend/collation follow-up remains unverified in issue #286.
WR-01 was fixed separately in 6.2 by quick 261030-csg. IN-01/IN-04 are closed with rationale and IN-05 is fixed in 6.2.
**Plans**: 20/20 complete. Final goal verification passed 91/91 with no overrides and no in-scope human checks outstanding. Original owner responses and subsequent scope dispositions are preserved. Phase 06.3 completed on 2026-11-01; broader Guardian compatibility remains in issue #286. No release or merge is inferred.

Plans:
**Wave 1**

- [x] 06.3-01-PLAN.md — Blocking maintainer review of the integrated design

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 06.3-02-PLAN.md — Callback-safe confirmation and native deletion tracer

**Wave 3** *(blocked on Wave 2 completion)*

- [x] 06.3-03-PLAN.md — Graph inspection, safe provider and partial notices
- [x] 06.3-06-PLAN.md — Strict-helper diagnostics and bounded Guardian review

**Wave 4** *(blocked on Wave 3 completion)*

- [x] 06.3-04-PLAN.md — Native provenance and real write-boundary evidence

**Wave 5** *(blocked on Wave 4 completion)*

- [x] 06.3-05-PLAN.md — Pinned alias, two databases and Guardian label projection

**Wave 6** *(blocked on Wave 5 completion)*

- [x] 06.3-07-PLAN.md — Authorization, templates and actual polymorphic deletion

**Wave 7** *(blocked on Wave 6 completion)*

- [x] 06.3-08-PLAN.md — Executable migration examples and paired release guidance

**Wave 8** *(blocked on Wave 7 completion)*

- [x] 06.3-09-PLAN.md — Three-series matrix and affected acceptance reconciliation

**Wave 9** *(blocked on Wave 8 completion)*

- [x] 06.3-10-PLAN.md — Reviewable repair contract and maintainer approval

**Wave 10** *(plans 11 and 12 complete)*

- [x] 06.3-11-PLAN.md — CR-01 selected-database native target and parent identity
- [x] 06.3-12-PLAN.md — CT-01 configured Guardian content-type access

**Wave 11** *(plan 13 complete)*

- [x] 06.3-13-PLAN.md — CR-02 independent relationship boundaries and provider migration

**Wave 12** *(ready after Wave 11 completion)*

- [x] 06.3-14-PLAN.md — CR-03 native null-join semantics and truthful previews

**Wave 13** *(blocked on Wave 12 completion)*

- [x] 06.3-15-PLAN.md — Executable migration and reference guidance

**Wave 14** *(plan 16 complete; source-bound focused/full and quality evidence ready)*

- [x] 06.3-16-PLAN.md — Fresh three-series automated evidence

**Wave 15** *(complete; final phase verification and UAT passed)*

- [x] 06.3-17-PLAN.md — Human review and acceptance reconciliation

**Wave 16** *(complete; actual bound focus-contract approval recorded)*

- [x] 06.3-18-PLAN.md — Bound focus lifecycle contract and maintainer decision

**Wave 17** *(complete; focus repair and current verification independently reviewed)*

- [x] 06.3-19-PLAN.md — Modal focus repair, actual browser regressions and adapter migration

**Wave 18** *(task 20-01 complete; task 20-02 awaits twelve individual owner dispositions)*

- [x] 06.3-20-PLAN.md — Current review packet and twelve individual human dispositions

### Phase 06.4: Conditional and formset correctness/lifecycle (INSERTED)

**Goal**: Conditional groups and formsets bind to the correct row, preserve disabled-state ownership, enforce
server-side save semantics and initialize reliably across page/modal/dynamic-row lifecycles before Phase 7 freezes
their theme contracts.
**Source**: `superpowers/notes/2026-10-28-pre-1.0-before-theme-freeze-analysis.md` §4 (A1–A7), §8 slice 6.4 and §9 item 2.
**Requirements**: COND-01, COND-02, COND-03, COND-04, COND-05, FSET-01, FSET-02, FSET-03, LIFE-01, LIFE-02, AUTH-02 (A19 handoff only).
**Depends on**: Phase 6.3; retain Phase 6.2's formset-fragment authorization and request/write boundaries.
**Parallel with**: None in the current roadmap.
**Research/spec**: Settle bound toggle identity and copied-template compatibility, disabled-state ownership,
supported field-clearing semantics, and successful initialization/root/visibility contracts. The source recommends
native immediate visibility; decide whether a downstream theme needs a presentation-only callback/adapter before
the freeze. That seam must not own disabled-state or authorization decisions. Recommendations are not locked design.
**Success Criteria** (what must be TRUE):

  1. A1: Each conditional group binds to its own intended toggle across sibling/nested rows, shared suffixes,
     prefixes, multiple forms, modal content and dynamically added rows; compatibility for old markup is explicit.

  2. A2/A3: Baseline disabled reasons and all enclosing groups compose correctly in both nesting orders. Native
     reset recomputes state after a non-cancelled reset, remains scoped to its form and preserves management inputs.

  3. A4: Inactive supported fields clear with correct persistence semantics, including existing FileField references
     (without promising storage-file deletion), explicit empty values, Boolean and M2M cases. Unsupported shapes
     have an explicit guard. Documentation accurately describes inherited clean/model validation and suppressed errors.

  4. A5: Active `edit_only` formsets cannot create rows through forged extras, including custom control templates;
     stock Add controls agree with server policy and ordinary edits still work. Assess forged initial-row IDs and
     document reject/ignore behavior without claiming an unproven cross-parent mutation.

  5. A6/A7: Formsets and toggles initialize automatically and idempotently on initial load, modal load/422 replacement
     and nested added rows. Initialization can retry after a missing toggle appears, includes supported root elements
     and handles scripts loaded after DOMContentLoaded. Add/delete/order/submit and widget lifecycle work without
     duplicate bindings or reliance on undocumented controller constructors/private flags.

  6. Stock and minimal non-Bootstrap crispy/group/formset templates pass lifecycle and keyboard/focus acceptance,
     including two forms, disabled widgets, reset, hidden-content focus, management POST/re-render and JS-off/tampered
     POST. Preserve fragment authorization, parent denial, restricted querysets, atomic rollback and documented
     skip/opt-in aggregate purge semantics. Keep jQuery in this slice; the #210 port remains deferred.

  7. Document the usable formset template projection and any changed identity/root/visibility hooks for Phase 7.
     Preserve event detail `{prefix, rows}`, one event per outer inserted row, request coordinates and `{html, rows}`.
     Pair any Breaking changelog entry with `docs/migrating-1.0.md`. A8 `commit=False` public/internal classification
     remains a final-policy decision; it is not silently added to this repair scope.

**Plans**:26/26 executed. Plans23–26 closed G6/WR-05 within scope. Human UAT complete: Chrome/Orca checks pass and H2 bounded contract accepted. Independent security44/44closed at ASVS1. Canonical10/10, validation compliant and final handoff ready. Completed2026-11-02. Next: `$gsd-discuss-phase 7`.

Plans:
**Wave 1**

- [x] 06.4-01-PLAN.md — Exact conditional identity from rendered form to submitted values (wave 1)

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 06.4-02-PLAN.md — Field-aware conditional persistence (wave 2)
- [x] 06.4-05-PLAN.md — Composed conditional state, native reset and focus (wave 2)

**Wave 3** *(blocked on Wave 2 completion)*

- [x] 06.4-03-PLAN.md — Static and runtime clearing configuration contract (wave 3)
- [x] 06.4-04-PLAN.md — Mandatory active formset row-policy validation (wave 3)

**Wave 4** *(blocked on Wave 3 completion)*

- [x] 06.4-06-PLAN.md — Form-scoped formset initialization and modal submit ordering (wave 4)

**Wave 5** *(blocked on Wave 4 completion)*

- [x] 06.4-07-PLAN.md — Successful non-first sibling fragment round trips (wave 5)

**Wave 6** *(blocked on Wave 5 completion)*

- [x] 06.4-08-PLAN.md — Real HTTP and browser conditional/formset acceptance (wave 6)

**Wave 7** *(blocked on Wave 6 completion)*

- [x] 06.4-09-PLAN.md — Tested migration and Phase 7 public contract handoff (wave 7)

**Wave 8** *(blocked on Wave 7 completion)*

- [x] 06.4-10-PLAN.md — Supported-series regression evidence and acceptance handoff (wave 8)

**Wave 9** *(gap closure; dependencies in PLAN frontmatter)*

- [x] 06.4-11-PLAN.md — Reapply mandatory row policy after native recleaning (wave 9)
- [x] 06.4-12-PLAN.md — Separate the mandatory Django bridge from ordinary Node tests (wave 9)
- [x] 06.4-14-PLAN.md — Preserve conditional ownership while a binding is unresolved (wave 9)

**Wave 10** *(gap closure; dependencies in PLAN frontmatter)*

- [x] 06.4-13-PLAN.md — Keep row deletion eligibility stable through insertion and reordering (wave 10)
- [x] 06.4-15-PLAN.md — Enforce evidence selection and current runtime requests (wave 10)

**Wave 11** *(gap closure; dependencies in PLAN frontmatter)*

- [x] 06.4-16-PLAN.md — Exercise repaired lifecycle in a representative browser host (wave 11)
- [x] 06.4-17-PLAN.md — Reconcile repaired contracts and required test commands in documentation (wave 11)

**Wave 12** *(gap closure; dependencies in PLAN frontmatter)*

- [x] 06.4-18-PLAN.md — Capture and validate current-source gap repair evidence (wave 12)

**Wave 13** *(gap closure; dependencies in PLAN frontmatter)*

- [x] 06.4-19-PLAN.md — Reconcile independent reviews and gather the outstanding human dispositions (wave 13)

**Wave 14** *(blocked on Wave 13 completion)*

- [x] 06.4-20-PLAN.md — Reject missing control records and stale conditional captures

**Wave 15** *(blocked on Wave 14 completion)*

- [x] 06.4-21-PLAN.md — Refresh affected evidence with verified source applicability and original provenance

**Wave 16** *(blocked on Wave 15 completion)*

- [x] 06.4-22-PLAN.md — Independent reassessment and end-of-phase acceptance handoff

**Wave 17** *(blocked on Wave 16 completion)*

- [x] 06.4-23-PLAN.md — Reject oversized capture dimensions with exact diagnostics through both CLIs

**Wave 18** *(blocked on Wave 17 completion)*

- [x] 06.4-24-PLAN.md — Refresh checker evidence with immutable source and gate provenance

**Wave 19** *(blocked on Wave 18 completion)*

- [x] 06.4-25-PLAN.md — Obtain independent code/security reviews and reconcile validation

**Wave 20** *(blocked on Wave 19 completion)*

- [x] 06.4-26-PLAN.md — Replay canonical controls, reassess and rebind the final handoff

**Historical WR-05 execution snapshot (2026-11-01; superseded by final completion below):** Plans23–26/nine tasks complete. Checker67/Ruff/35controls/clean positive pass,17original gates retained; two independent14-probe reviews and14canonical observations close G6/WR-05. Canonical human_needed9/10, final handoff structurally valid/not-ready; H1/H2 and31flags remain. Security40/44closed with4highopen at independent snapshot. Two UAT checks pending; no Phase7 advancement. Next: `$gsd-verify-work 06.4`.

**WR-05 planning result (2026-11-01):** Plans 23–26 / nine tasks passed independent checking after one revision. Coverage: 11/11 requirements, 19/19 decisions. Canonical gaps_found, H1/H2, 31 flags and open security obligations remain explicit. Next: `$gsd-execute-phase 06.4 --gaps-only`.

**Execution result (2026-11-01):** Plans 20–22 complete; WR-03/04 independently closed, new WR-05 remains fail-closed diagnostic gap. Canonical 8/10; security 38/41 closed with 3 high open; H1/H2 and 31 flags unresolved. Final handoff structurally valid and not ready. Next: `$gsd-plan-phase 06.4 --gaps`.

**Planning result (2026-11-01):** Plans 20–22 passed the independent checker. Canonical verification remains gaps_found (8/10 merged truths): G6/WR-03/04, H1/H2 and six security obligations (five high) remain open. No phase acceptance is inferred. Next: `$gsd-execute-phase 06.4 --gaps-only`.

Shared-path sequencing: 01 precedes 02, then 04 (render tree/formsets); 01 precedes 05 (toggle JS);
02 precedes 03 (clearing); 06 precedes 07 (formset JS tests). Browser 08 integrates all repairs,
09 publishes tested contracts, and 10 records the final supported-series evidence.

### Phase 06.5: Remaining presentation contracts and decided cleanup (INSERTED)

**Goal**: Settle the remaining heading and object-detail presentation contracts and complete the already-decided
label alias cleanup before Phase 7 freezes the public theme surface.
**Source**: `superpowers/notes/2026-10-28-pre-1.0-before-theme-freeze-analysis.md` §2 heading-host probe (#259),
§5 C1/C2, §6 alias dispositions and §8 slice 6.5.
**Requirements**: PRES-01, PRES-02, PRES-03, PRES-04, PRES-05, PRES-06.
**Depends on**: Phase 6.4 for final integration after completed Phases 6.2–6.4; preserves Phase 6/6.1 form-leaf contracts.
**Parallel with**: None in the remaining execution sequence.
**Research/spec**: Settle heading slot/tag/context names and shared control/panel ID projection before implementation.
Decide the response to the removed Python constructor keyword and document heading sizing-class constraints.
The discussion selects semantic badge color/pill context now, retaining existing Bootstrap defaults and badge
precedence. CONTEXT.md D-01–D-17 locks configurable headings, immediate migration and optional stable IDs.
**Success Criteria** (what must be TRUE):

  1. #259: Stock page, modal and icon-bearing object-detail group headings support element and host icons with
     accessible headings and no duplicate icon. Cover mixed libraries, empty/disabled icons, escaped classes and
     heading-level changes; define the public heading contract and its sizing-class constraints.

  2. C1: One- and two-group vertical tabs have matching selected triggers and visible initial panels, and switch
     correctly in a real browser. Keep trigger/panel state together through the documented template projection.

  3. C2: Accordion and tab controls target unique panels for colliding, repeated, empty and translated titles,
     repeated detail components and page/modal coexistence. Document the shared per-render/group ID contract.

  4. A minimal native layout override retains escaped titles/values and the supported resolved-property context.
     Record actual browser/keyboard acceptance for corrected tabs; identify any untested non-Bootstrap visual or
     assistive-technology behavior explicitly. Expose resolved semantic badge color/pill context alongside existing
     classes, preserving custom color names, ordinary-value fallback and badge-template precedence.

  5. Remove Python `CardAction.no_label` and the obsolete template `cv_no_label` rejection guard as already decided;
     migrate fixtures/docs/tests to `label_mode="icon"` and `cv_label_mode`, with clear old-keyword behavior.
     Preserve both accepted singular/plural label-mode APIs and existing form-leaf contracts.

  6. Document intentional stock markup and copied-template changes, pairing every Breaking changelog entry with
     `docs/migrating-1.0.md`. Hand the settled heading, ID/context and alias contracts to Phase 7's inventory.

**Scope exclusions**: Completed authorization/deletion/conditional/formset acceptance, proposed Phase 6.6 Tabler
seams (#277–#280), unrelated CSS cleanup, the jQuery port, optional diagnostics and the final stability policy.
**Plans**: 9/9 plans complete; UAT 28/28 passed, canonical verification passed and security 20/20 closed. Completed 2026-11-02.

Plans:

**Wave 1**

- [x] 06.5-01-PLAN.md — Make a real modal heading consume theme sizing and one host/element icon projection.
- [x] 06.5-06-PLAN.md — Expose semantic badge color and pill from the existing single resolution.

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 06.5-02-PLAN.md — Apply the shared heading contract to page and plain group titles and publish its exact recipe.
- [x] 06.5-07-PLAN.md — Remove the alias while rejecting its presence with an actionable migration error.

**Wave 3** *(blocked on Wave 2 completion)*

- [x] 06.5-03-PLAN.md — Render generated identities and first selection through tabs and accordion from one projection.

**Wave 4** *(blocked on Wave 3 completion)*

- [x] 06.5-04-PLAN.md — Expose stable application identity and prove the rendering collision boundary.
- [x] 06.5-05-PLAN.md — Initialize stock tabs before first page or modal keyboard interaction.

**Wave 5** *(blocked on Wave 4 completion)*

- [x] 06.5-08-PLAN.md — Prove stock keyboard behavior and native projection in a real browser.

**Wave 6** *(blocked on Wave 5 completion)*

- [x] 06.5-09-PLAN.md — Publish tested migrations and hand settled presentation contracts to Phase 7.

**UI hint**: existing heading and object-detail markup/behavior; browser acceptance required, no new screens.

### Phase 06.6: Theme-adoption seams from the Tabler sync (INSERTED)

**Goal**: Close the theme-adoption gaps from the Tabler sync before Phase 7 freezes the affected public names.
**Source**: [Pre-1.0 analysis](../superpowers/notes/2026-10-28-pre-1.0-before-theme-freeze-analysis.md),
2026-10-29 addendum, §8 slice 6.6 and §9 decisions 5–6; issues #277–#280.
**Depends on**: Phase 6.5 for final integration. Builds on Phases 1, 4 and 6; check delete-page integration
against Phase 6.3. Must complete before Phase 7.
**Requirements**: THEME-01, THEME-02, THEME-03, THEME-04, THEME-05, THEME-06
**Success Criteria** (what must be TRUE):

  1. Create/update/custom/delete/workflow pages render one `<form>` and one CSRF input with POST behavior
     unchanged (#277). Document the user-supplied crispy-helper policy; page templates own the form.

  2. `register_label_mode_defaults()` supplies package → theme → project-setting precedence per key;
     explicit view modes retain precedence (#278). Validate consistently with E108 and include the theme layer
     in W292 diagnostics.

  3. `form:actions` and `form:filter-actions` independently style action groups, with empty-string defaults;
     update W362 and the documented key inventory (#279).

  4. Add `alert:dismissible` / `alert:close` utility keys with byte-identical defaults and preserved accessible
     names/dismissal behavior, as selected by D-08/D-17.

  5. Re-run the reference Tabler theme; required overrides shrink or stay unchanged. Preserve stock defaults
     except removal of the nested form, record that DOM fix, and hand every new name to Phase 7.
     Pair any Breaking changelog entry with `docs/migrating-1.0.md`.

**Decisions settled**: D-01–D-19 in 06.6-CONTEXT.md require immediate incompatible-helper errors, unused-wrapper
warning/strict errors, atomic theme registration and both alert keys. The 2026-11-02 D-11/D-14 amendment
authorizes verified companion delivery/local commits while retaining isolated baseline/replay and unrelated-work preservation.
**Scope exclusions**: Reopening completed authorization/deletion/conditional/formset/presentation acceptance,
full jQuery removal, and final stability-policy inventory.
**Plans**: 10/10 plans complete

Plans:
**Wave 1**

- [x] 06.6-01-PLAN.md — Single-form/CSRF tracer and helper diagnostics (wave 1)
- [x] 06.6-04-PLAN.md — Alert utility classes and preserved dismissal (wave 1)
- [x] 06.6-06-PLAN.md — Real companion acquisition and exact-source baseline (wave 1)

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 06.6-02-PLAN.md — Atomic theme label defaults and effective checks (wave 2)
- [x] 06.6-03-PLAN.md — Supported-pack action-group styling (wave 2)
- [x] 06.6-05-PLAN.md — Full stock/workflow request and DOM preservation (wave 2)

**Wave 3** *(blocked on Wave 2 completion)*

- [x] 06.6-07-PLAN.md — Real Tabler/browser acceptance and replayable patch (wave 3)
- [x] 06.6-08-PLAN.md — Executable adoption and paired migrations (wave 3)

**Wave 4** *(blocked on Wave 3 completion)*

- [x] 06.6-10-PLAN.md — Verified companion source delivery and local commit (wave 4)

**Wave 5** *(blocked on Wave 4 completion)*

- [x] 06.6-09-PLAN.md — Final regression evidence and Phase 7 handoff (wave 5)

**UI hint**: yes (forms, action groups and alerts across stock and reference themes).

### Phase 06.7: Dynamic cancel navigation and origin query state (INSERTED)

**Goal:** Cancel returns to the originating allowed sibling view with its filters, sorting and pagination preserved,
independently of session changes in another tab or parent context. Standard forms enable dynamic cancellation by
default while retaining explicit static overrides and the List fallback.
**Source**: [Issue #302 — Dynamic cancel navigation by default, preserving origin query state](https://github.com/jacob-consulting/django-crud-views/issues/302)
**Requirements**: CAN-01, CAN-02, CAN-03, CAN-04, CAN-05, CAN-06, CAN-07
**Depends on:** Phase 06.6
**Parallel with**: None (settle the cancel contract before Phase 7 freezes the public surface).
**Decisions settled**: Create and no-object custom forms accept registered list/card origins; update, delete and
object-based custom forms also accept detail. `cv_cancel_key` remains the fallback (default `"list"`, with existing
card fallback); explicit `cv_cancel_keys=None` keeps static cancellation and explicit lists select allowed keys.
Unspecified defaults must remain distinguishable from explicit static overrides. Destinations stay within the same
ViewSet; detail destinations use the form's existing object.
**Success Criteria** (what must be TRUE):

  1. List → update/create/delete → Cancel restores the originating list query; detail → update/delete → Cancel
     returns to the same object's detail without changing or deleting it. Equivalent custom form flows work.

  2. List/card origins preserve repeated query values, filters, sorting and page. Explicitly unfiltered origins
     remain unfiltered despite stored session filters, another tab cannot overwrite the captured destination,
     and nested ViewSets retain the correct parent context. Internal navigation parameters do not accumulate.

  3. Origin information survives invalid submissions for all supported form types and polymorphic type selection.
     Crispy buttons, native cancel links, supported modals and the documented custom-template URL helper resolve
     the same destination.

  4. Missing, malformed, disallowed or unusable origin information falls back safely. Explicit static cancellation
     remains supported; Save and successful deletion redirects retain their existing behavior.

  5. Tests cover issue #302's acceptance checklist. Documentation covers defaults, overrides, query state and the
     URL-level API; the default change has a `### Breaking` changelog entry and paired `docs/migrating-1.0.md` guidance.

**Scope exclusions**: Detail → create → detail (Create uses its configured fallback), cross-ViewSet navigation,
history stacks, browser-only state, success redirect changes, new modal support and new Cancel controls on protected
deletion pages that currently hide the form.
**Plans:** 5/5 plans complete

Plans:
**Wave 1**

- [x] 06.7-01-PLAN.md — Capture and restore independent cancel destinations with automatic form defaults

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 06.7-02-PLAN.md — Resolve permission-aware destinations and actionable fallback diagnostics
- [x] 06.7-03-PLAN.md — Preserve origin across selectors and unify custom-template/modal rendering

**Wave 3** *(blocked on Wave 2 completion)*

- [x] 06.7-04-PLAN.md — Publish executable immediate migrations and updated examples

**Wave 4** *(blocked on Wave 3 completion)*

- [x] 06.7-05-PLAN.md — Prove browser cancellation and record supported-runtime preservation

**UI hint**: yes (cancel navigation across existing form surfaces; no layout redesign).

### Phase 06.8: Action tooltips: short captions and visible-label suppression (#304) (INSERTED)

**Goal:** Context/list icon-only actions use existing short captions with full-caption fallback, while preserving full hidden accessible labels and suppressing package-generated tooltips on visible labels.
**Source:** [Issue #304](https://github.com/jacob-consulting/django-crud-views/issues/304) — implementation handoff with existing maintainer decisions and investigation context.
**Depends on:** Phase 6.7; complete before Phase 7 freezes the theme surface.
**Requirements**: TIP-01, TIP-02, TIP-03, TIP-04, TIP-05
**Scope:** Reuse existing caption APIs; preserve card overrides, form captions, translations/escaping, permissions, POST/modal hooks and tooltip lifecycle. Include the issue's recommended removal of automatic titles from visibly labelled overflow items; this recommendation is distinct from the selected short-caption decision.
**Investigation:** Reproduce the reported labelled list-action tooltip behavior in rendered UI/DOM. It remains unconfirmed; record an unavailable/not-reproduced application observation honestly without blocking the confirmed short-caption improvement.
**Success Criteria**:

1. Context/list icon tooltips use short captions with full-caption fallback; full hidden captions remain unchanged, and empty tooltips emit neither title nor marker.
2. Label/both modes and visible missing-icon fallbacks emit no generated tooltip; visibly labelled overflow items omit automatic titles across context/list/card locations.
3. The labelled list-action report has a documented investigation outcome, with a regression test for any reproduced package defect.
4. Relevant caption, accessibility, permission, submission, escaping and lifecycle contracts remain covered; affected docs and changelog describe the changed defaults, with migration guidance if classified as breaking.

**Plans:** 3/3 plans complete

Plans:
**Wave 1**

- [x] 06.8-01-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 06.8-02-PLAN.md

**Wave 3** *(blocked on Wave 2 completion)*

- [x] 06.8-03-PLAN.md

### Phase 06.9: Protected delete-preview object links (INSERTED)

**Goal:** When `cv_link_related_objects` is enabled, users can navigate from visible protected blockers in the delete preview to their permitted detail views.
**Source:** [Issue #307](https://github.com/jacob-consulting/django-crud-views/issues/307). The issue proposed post-1.0 work; this insertion schedules it before the Phase 7 freeze.
**Requirements**: PDL-01, PDL-02, PDL-03, PDL-04, PDL-05, PDL-06
**Depends on:** Phase 06.8; preserve the delete-preview and Guardian permission contracts established in Phase 6.3. Complete before Phase 7 freezes the affected surface.
**Scope:** Resolve protected-object URLs through the existing `cv_get_related_object_url()` path after visibility filtering. Preserve generic notices for hidden blockers, plain-text fallbacks, and existing cascade-preview behavior. Retain copied-template compatibility or document the migration; update `docs/reference/delete_view.md` and relevant example guidance.
**Success Criteria**:

1. With related-object linking enabled, visible protected blockers link to permitted detail views; missing or inaccessible destinations remain plain text.
2. Disabled linking and hidden-blocker notices preserve existing behavior without exposing objects or URLs the user cannot view.
3. Regression coverage verifies core and Guardian behavior, escaping, and cascade-preview preservation; affected context/template contracts and documentation are updated, with paired changelog/migration guidance if breaking.

**Plans:** 4/4 plans complete

Plans:
**Wave 1**

- [x] 06.9-01-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 06.9-02-PLAN.md

**Wave 3** *(blocked on Wave 2 completion)*

- [x] 06.9-03-PLAN.md

**Wave 4** *(blocked on Wave 3 completion)*

- [x] 06.9-04-PLAN.md

### Phase 06.10: Simplify protected-object previews and cap total displayed objects (INSERTED)

**Goal:** Reduce delete-preview maintenance and per-object presentation cost: protected blockers render as readable,
permission-filtered plain text, existing cascade links remain available for displayed entries, and one configurable
budget defaults to 50 entries across the entire displayed related-object preview, with explicit `None` for unlimited
display, without truncating deletion enforcement.
**Source:** [Issue #316](https://github.com/jacob-consulting/django-crud-views/issues/316), a targeted follow-up to completed Phase 06.9 / #307.
**Requirements**: DPV-01, DPV-02, DPV-03, DPV-04, DPV-05, DPV-06
**Depends on:** Phase 06.9. Complete before Phase 7 freezes the affected public surface.
**Scope:** Remove protected-link destination request/view simulation and exclusively owned support code after auditing
callers. Preserve deletion safeguards, visibility filtering, escaping, useful preview customization, and existing
cascade URL generation/overrides for displayed entries. Apply a single shared display budget across sections, model
groups and nesting levels after visibility filtering and before optional URL generation/presentation work.
**Explicit limits:** The cap bounds display only; complete inspection and write-time enforcement remain unchanged,
with no claim of bounded full-graph memory/query cost. No replacement destination-policy framework, general URL
resolver, pagination, lazy loading or show-all endpoint. No dependency on #312, #314 or the retired URL/access phase.
This new use of phase number 06.10 does not reactivate the archived resolver plans.
**Decisions settled:** See [06.10-CONTEXT.md](phases/06.10-simplify-protected-object-previews-and-cap-total-displayed-o/06.10-CONTEXT.md).
Default 50; `CRUD_VIEWS_DELETE_PREVIEW_LIMIT` plus per-view `cv_delete_preview_limit`; explicit `None` means unlimited,
while an unspecified view override inherits. Positive integers otherwise required. Blockers first, depth-first
cascades, every displayed occurrence/root counts; omit hidden rows and promote visible children. Preserve `obj`/`url`
entries with `url=None`, existing summary policy, and one shared truncation notice above the lists.
**Success Criteria**:

1. Protected blockers remain escaped, permission-filtered text; their presentation performs no destination request/view construction or protected-link destination checks.
2. A finite configured N caps visible entries across mixed models, sections and deeply nested data; explicit `None` is unlimited. Tests cover precedence, unlimited display, invalid values, and below, at and well above the cap; optional cascade URL/presentation hooks run only for selected entries, verified through hook and query counts.
3. Hidden objects neither consume the visible-item budget nor leak labels or new counts; existing summary/redaction policy remains unchanged. Empty, hidden-only and truncated previews use truthful messaging and retain a coherent readable structure.
4. Hidden or undisplayed blockers still prevent deletion and omit the confirmation form as appropriate in real core and Guardian requests. Existing write safeguards and supported cascade-link overrides remain covered.
5. Stock/copied templates, full pages and modals follow the decided contract. Before/after measurements separate inspection, visibility and presentation and demonstrate removal of adapter cost without claiming bounded total inspection cost.
6. Delete reference, examples and copied-template guidance are updated. Any documented breaking contract change has paired CHANGELOG.md and docs/migrating-1.0.md guidance; Phase 7 inventories the final public configuration and template surface.

**Plans:** 5/5 plans complete — automated gates and independent verification passed; all seven human UAT checks accepted on 2026-11-05. Phase complete.

Plans:

- [x] 06.10-01-PLAN.md — Plain protected-blocker tracer, adapter removal and component measurements (wave 1)
- [x] 06.10-02-PLAN.md — Strict finite/None configuration, visible selection and enforcement regressions (wave 2)
- [x] 06.10-03-PLAN.md — Executable copied recipes, public guidance and Phase 7 handoff (wave 3)
- [x] 06.10-04-PLAN.md — Runnable examples and translated shortened notice (wave 3, parallel with 03)
- [x] 06.10-05-PLAN.md — Existing browser harness migration and final source-bound acceptance (wave 4)

**UI hint:** yes (plain-text protected blockers and truncated delete previews across full pages and modals).

### Phase 06.11: Core permission and Guardian child-link visibility (INSERTED)

**Goal:** Fail closed for missing/falsy core permissions and preserve private Guardian child-parent link checks.
**Status:** Complete — shipped 2026-11-05 in [PR #321](https://github.com/jacob-consulting/django-crud-views/pull/321).
**Acceptance evidence:** The merged PR records independent verification and maintainer acceptance. The clean PR excluded planning artifacts; this checkout retains only the phase directory placeholder. Local PLAN/SUMMARY counts are unavailable and are not reconstructed.
**Plans:** Historical records not retained locally; excluded from the on-disk plan totals.

### Phase 06.12: Workflow presentation: themeable badges, shared form frame and history scrolling (INSERTED)

**Goal:** Theme workflow badges through the class registry, share the form frame and contain history scrolling.
**Status:** Complete — shipped 2026-11-05 in [PR #323](https://github.com/jacob-consulting/django-crud-views/pull/323).
**Acceptance evidence:** The merged PR records independent verification and maintainer acceptance. The clean PR excluded planning artifacts; this checkout retains only the phase directory placeholder. Local PLAN/SUMMARY counts are unavailable and are not reconstructed.
**Plans:** Historical records not retained locally; excluded from the on-disk plan totals.

### Phase 06.13: Workflow permissions: document and test opt-in per-transition access (#320) (INSERTED)

**Goal**: Document and regression-test an opt-in workflow page gated by view permission, with explicit
per-transition permissions controlling execution, while preserving the default change-permission gate.
**Source**: [Issue #320](https://github.com/jacob-consulting/django-crud-views/issues/320)
**Requirements**: WFP-01, WFP-02, WFP-03, WFP-04, WFP-05
**Depends on**: Phase 6.10. Independently deliverable from Phase 06.12 presentation work and the separate
workflow validation/execution design. Scheduled before Phase 7; no new public permission API is required.
**Scope**: A self-contained recipe in `docs/reference/workflow_view.md`, focused workflow regression tests,
and a documentation changelog entry. Keep `cv_permission = "change"` as the default; the recipe opts into
`cv_permission = "view"` and explicit django-fsm `permission=` rules. Present the basic accessible-empty-page
recipe separately from the optional `cv_action_enabled` request gate with disabled rendering via
`workflow_has_any_possible_transition(user)`. Preserve applicable object/parent access checks. The corrected
2026-11-05 CONTEXT decisions D-01–D-15 are authoritative.
**Success Criteria** (from issue #320):

  1. Default workflow views still require change permission. A view-only user with a dedicated step permission
     can GET and POST that permitted transition, changing state and recording history.

  2. A different role's transition available from the same source state is omitted; forged POSTs are rejected
     without state/history changes. A user lacking page permission cannot GET or POST even if a transition permits them.

  3. Without the optional hook, a page viewer with no permitted steps receives GET 200 and the existing empty message.
     With the hook, the action renders disabled on an accessible sibling page and direct authenticated GET/POST
     return 403; a user with a permitted step still succeeds. Rejected attempts preserve state and history.

  4. Execution-time `workflow_has_transition` authorization is rechecked independently of display and form choices.
  5. Docs distinguish page access, optional action-enabled request enforcement, state/user transition filtering,
     submitted-choice validation, execution rechecks, and object/parent checks. Disabled rendering alone is not
     authorization; the server also enforces the hook. Lowering the page gate alone adds no transition restrictions.

  6. Focused tests, appropriate broader multicore regression checks, and documentation validation pass.

**Exclusions**: No automatic any-transition page gate, new permission framework, Guardian integration mode,
execution helper, refusal-message API, default-permission change, or finding 7 execution redesign.
**Plans**: 2/2 plans complete
**UI hint**: no (documentation and regression tests)

Plans:
**Wave 1**

- [x] 06.13-01-PLAN.md — Isolated opt-in permission requests, no-step variants, and execution recheck regressions.

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 06.13-02-PLAN.md — Complete workflow recipe, documentation changelog, and bounded compatibility validation.

### Phase 06.13.1: Workflow validation and execution: business blockers, transition buttons, and reusable helper (#322) (INSERTED)

**Goal:** Workflow users see actionable business-blocker explanations and per-transition comment requirements;
web and programmatic execution share a bounded helper that enforces permissions, comments and business checks
while preserving atomic state/history writes and request lifecycle hooks. Transition buttons are opt-in;
existing radio/custom forms and the default page permission remain supported.
**Source:** [Issue #322](https://github.com/jacob-consulting/django-crud-views/issues/322)
**Requirements**: WFX-01, WFX-02, WFX-03, WFX-04, WFX-05
**Depends on:** Phase 06.13
**Integration notes:** Reuse #319's shared workflow form frame (issue closed); preserve #320's permission
regressions. Backend validation/helper work is independent of presentation. Settle any new public theme
contracts before Phase 7's stability freeze. Plans preserve the locked public contracts and bounded workflow scope.
**Plans:** 5/5 plans complete
**UI hint:** yes (accessible transition buttons, visible help/blockers, and bound error redisplay without workflow JS)

Plans:
**Wave 1**

- [x] 06.13.1-01-PLAN.md — Shared business validation/execution and origin-aware bound refusal recovery (wave 1).

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 06.13.1-02-PLAN.md — Real routed state/history identity and atomic failure guarantees (wave 2).
- [x] 06.13.1-03-PLAN.md — Opt-in accessible transition buttons and custom page/modal forms (wave 2).

**Wave 3** *(blocked on Wave 2 completion)*

- [x] 06.13.1-04-PLAN.md — Owned browser fixture, no-JS page flow and complete UI state acceptance (wave 3).
- [x] 06.13.1-05-PLAN.md — Public contracts, release guidance and bounded regression evidence (wave 3).

### Phase 06.15: Polymorphic: capitalize type labels and validate per-model detail groups; update tabler-test (#326) (INSERTED)

**Goal:** Resolve polymorphic findings 10–11 in one bounded phase: capitalize default selector labels without
changing remaining casing or translation behavior, support explicit model-to-groups detail configuration with
startup validation of every entry, and adopt and verify the changes in the sibling `../tabler-test` project.
**Source:** [Issue #326](https://github.com/jacob-consulting/django-crud-views/issues/326)
**Requirements**: POLY-01, POLY-02, POLY-03, POLY-04, POLY-05
**Depends on:** Existing polymorphic and object-detail configuration paths. Follows Phase 06.14 numerically;
no implementation dependency on its card work is established by #326.
**Settled scope:** The issue's agreed design and acceptance criteria are the planning contract. Preserve existing
list configuration and working dynamic overrides; mapped groups use exact `type(self.object)` lookup and fail
clearly for unmapped types. Reuse existing parsing and structural/icon checks for every mapping entry, with
model-specific diagnostics and no request/object evaluation, extra database queries, or new polymorphic dependency
for object-detail configuration. No inheritance matching, fallback keys, subtype discovery, or completeness proof.
**Downstream completion:** Remove only the selector capitalization workaround and redundant detail override/dummy
configuration in `tabler-test`; retain the custom crispy layout and Continue button. Verify Beans, Equipment and
Subscription behavior and permissions; update the findings report and documentation, and record validation from
both repositories. Finding 16 and unrelated object-detail findings remain deferred.
**Planning handoff:** Carry the settled issue decisions into CONTEXT.md when planning; do not reopen approach
selection. Routine implementation mechanics are delegated to the planner. Settle these contracts before Phase 7.
**Plans:** 4/4 plans complete

Plans:
**Wave 1**

- [x] 06.15-01-PLAN.md — Exact-model detail groups and complete structural checks
- [x] 06.15-02-PLAN.md — Capitalized selector labels with selection/access compatibility

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 06.15-03-PLAN.md — Public contract, release guidance and supported-series validation

**Wave 3** *(blocked on Wave 2 completion)*

- [x] 06.15-04-PLAN.md — Required downstream adoption, catalog validation and findings resolution

### Phase 06.16: Object detail: choice labels, help-text policy, empty values, and composition guidance (#327) (INSERTED)

**Goal:** Resolve object-detail findings 12, 13, 14, and 16 in one bounded phase: readable choice labels,
explicit help-text policy, meaningful empty-value rendering, and correct inheritance guidance.
**Source:** [Issue #327](https://github.com/jacob-consulting/django-crud-views/issues/327), including its agreed
decisions, implementation defaults, exclusions, and acceptance criteria.
**Requirements**: ODV-01, ODV-02, ODV-03, ODV-04, ODV-05
**Depends on:** Existing object-detail resolver, configuration, and rendering paths. Follows Phase 06.15
numerically and preserves its list/mapping/dynamic group configurations; no hard dependency on #328 or #329.
Complete before Phase 7 freezes the affected public surface.
**Settled scope:**

- D12: Add per-property `choices_display=True` with a raw-value opt-out. Use model display-method semantics for
  scalar choice fields and terminal fields on single-object FK/O2O paths; preserve collection behavior, including
  one-member collections. Preserve raw resolved/custom-template values and inputs to badges and links; explicit
  badge labels win. Preserve translation, escaping, unknown-code fallback, and missing-relation behavior.

- D13: Hide automatic model help text by default. Apply explicit property `detail` → view
  `cv_object_detail_show_help_text` → project `CRUD_VIEWS_OBJECT_DETAIL_SHOW_HELP_TEXT` → `False` precedence.
  Support boolean instructions, empty-string suppression, explicit/lazy text, and terminal-field metadata without
  intermediate help-text leakage. Apply consistently through the shared resolver and raw template tags;
  already-resolved properties retain their resolved detail text. No additional database queries.

- D14: Stock char/text/default templates show the existing muted em dash for `None` and `""`, keeping rows,
  labels, and explicit details. Preserve `0`, `False`, whitespace, escaping, newline formatting, and custom-template
  ownership. A declared non-empty label for a blank choice remains meaningful text.

- D16: Document that complete object-detail views already include `ObjectDetailMixin`; demonstrate valid core,
  Guardian, and polymorphic composition without hierarchy changes or a new MRO detector/system check.
**Exclusions:** No collection choice transformation, hide-empty feature, general display pipeline/resolver rewrite,
interactive layout work (#328), or core header-icon suppression (#329). Downstream adoption/commits are not a
completion dependency; application-owned filtering and custom templates remain application decisions.
**Validation and documentation:** Cover the issue's resolver/config/template/view regressions and documentation
checks, preserving optional-app behavior and ordinary-path query costs. Use multicore pytest for broad runs.
Document defaults, precedence, escape hatches, and composition; record breaking/default changes and migration
recipes in both `CHANGELOG.md` and `docs/migrating-1.0.md`.
**Planning handoff:** The maintainer agreed the issue's scope on 2026-11-06. Carry these decisions into CONTEXT.md
without restarting discovery or creating another specification. Ask only if new code evidence reveals a material
conflict, naming the affected decision. Internal mechanics and focused test organization are delegated.
**Plans:** 3/3 plans complete

Plans:
**Wave 1**

- [x] 06.16-01-PLAN.md — Choice display tracer, relation boundaries and raw/custom ownership

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 06.16-02-PLAN.md — Shared help-text policy and exact stock empty-text behavior

**Wave 3** *(blocked on Wave 2 completion)*

- [x] 06.16-03-PLAN.md — Executable public contracts, composition, migration and final gates

### Phase 06.17: Object detail: open the first accordion group and initialize tabs through theme adapters (#328) (INSERTED)

**Goal:** Resolve object-detail findings 15 and 17 in one bounded phase: show useful accordion content immediately
and initialize/dispose object-detail tabs through the established theme adapter boundary.
**Source:** [Issue #328](https://github.com/jacob-consulting/django-crud-views/issues/328), including its agreed
decisions, exclusions, implementation pointers, and acceptance criteria.
**Requirements**: ODT-01, ODT-02, ODT-03, ODT-04, ODT-05
**Depends on:** Existing object-detail presentation/lifecycle and `cv.bootstrapAdapters` factory. Follows Phase
06.16 for scheduling only; no hard dependency on #327 or #329. Complete before Phase 7 freezes the affected surface.
**Settled scope:**

- D15: Reuse `presentation.selected` to server-render the first accordion group open on pages and newly loaded
  modal content, with matching styling and ARIA. Preserve scoped identity, references, and shared-parent behavior:
  opening another group closes the previous one, and users can close all groups. Standalone `render_group` retains
  its selected one-group projection. No JavaScript solely to establish initial visibility.

- D17: Add `cv.adapters.tab.init(element)` and `.dispose(element)` through `cv.bootstrapAdapters(namespaceOrProvider)`.
  Resolve the namespace on each call; initialize with `Tab.getOrCreateInstance(element)` and dispose with
  `Tab.getInstance(element)?.dispose()`. Missing Tab is a no-op; cleanup never constructs instances, initialization
  never calls `show()` or takes focus, and present-adapter/component errors remain visible.

- Preserve repeat-safe `cv.initObjectDetailTabs(root=document)`, DOM-ready and `cv:modal:loaded` initialization,
  and `cv:modal:unload` disposal before replacement. Only operate on owned triggers in marked `data-cv-od-tabs`
  tablists, preserving root handling and nested boundaries. The UI library owns keyboard activation and switching;
  preserve first-tab selection, focus behavior, and panel tabindex conventions.
**Exclusions:** No configurable initial group, start-collapsed/open-all option, persistence, namespace registry,
hard-coded Tabler fallback, custom keyboard handler, accordion rewrite, layout redesign, or changes to other
adapters. Missing-Tab compatibility does not promise keyboard-operable fallback tabs. Downstream theme adoption
is not a completion dependency; #327 value rendering and #329 header icons remain separate.
**Validation and documentation:** Verify multiple/single/empty accordion groups, independent components and
standalone rendering; page/modal toggling and cleanup; adapter default/supplied/lazy namespaces and absent Tab;
owned/unrelated/nested tablists and repeat initialization. Use a real Bootstrap component under `tabler` with no
`globalThis.bootstrap` to prove initialization, keyboard activation and disposal, not merely clicking. Browser
coverage includes ArrowUp/ArrowDown wrapping, Home/End, ARIA/tab stops, no insertion focus theft, and modal replacement.
Update adapter contracts/examples, layout docs, copied accordion recipes, custom-theme/custom-insertion guidance,
`CHANGELOG.md`, and `docs/migrating-1.0.md`. Run focused JS, rendering/accessibility, browser and documentation checks;
use multicore pytest for broad Python verification and report actual limits.
**Planning handoff:** The maintainer agreed these decisions on 2026-11-06. Carry the issue into CONTEXT.md without
reopening initial selection, open-all, persistence, adapter shape, keyboard ownership, or modal lifecycle. Ask only
about material conflicts supported by new code evidence. Minimal helper placement, fixtures, harness reuse and
test organization are delegated; follow existing adapter override and asset-loading conventions.
**Plans:** 3/3 plans complete

Plans:
**Wave 1**

- [x] 06.17-01-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 06.17-02-PLAN.md

**Wave 3** *(blocked on Wave 2 completion)*

- [x] 06.17-03-PLAN.md

### Phase 06.18: Ancestor authorization for nested ViewSets (INSERTED)

**Goal:** Nested endpoints validate their declared ancestry and enforce its selected permissions through one
shared mechanism, while preserving independent endpoint-local gates and unchanged top-level behavior.
**Canonical specification:** [Ancestor authorization design v2](../superpowers/notes/2026-11-07-ancestor-authorization-design-v2.md).
The effective topic sections and acceptance matrix are authoritative; original D-01–D-53 IDs provide provenance.
**Requirements**: ANCE-01, ANCE-02, ANCE-03, ANCE-04, ANCE-05, ANCE-06, ANCE-07, ANCE-08
**Depends on:** Phase 06.17
**Scope:** Typed `AncestorPolicy` / `AncestorPermissions` configuration; model and Guardian providers; full and
nearest-protected cascade modes; finite built-in Read/Write classification and exact custom action pairs;
supported FK/M2M ancestry and Resource leaves; strict validation and bounded ancestry walks; early actor denial
and interleaved ancestor lookup/permission checks before remaining endpoint work. Preserve ancestor ViewSet
queryset scope and reuse resolved parent identity. Apply the default-database boundary and bounded migration
of existing immediate-parent helpers and manage diagnostics.
**Success criteria:**

1. The specification's acceptance matrix proves selection, independent gates, request ordering, relationships,
   queryset/identity/database boundaries, construction safety, and supported core/Guardian/extension compositions.

2. Removed Guardian parent-policy declarations fail explicitly; existing local object/list/create/state behavior
   remains intact, and ancestor fallback stays independent of endpoint-local fallback.

3. One- and three-level query costs are measured in both modes; top-level requests do no ancestor work and
   permission revocation takes effect on the next request.

4. Feature/configuration/Guardian/manage guidance, generic examples, a Breaking changelog entry and
   `docs/migrating-1.0.md` explain the new contract and its migration, Resource, mutation and visibility limits.
**Planning handoff:** Carry the effective locked decisions into context without reopening approved choices.
Separate builder discretion and deferred work; consult the historical ledger only for provenance. Ask only
about genuine conflicts supported by new code evidence. Developer maintainability remains a hard constraint.
Full ancestor-aware navigation, Resource ancestors, nondefault nested ORM/auth support, destination-parent or
all-membership authorization, generic mutation engines and persistent authorization caches remain out of scope.
Implementation and phase verification are complete.
**Plans:** 13/13 plans complete

Plans:
**Wave 1**

- [x] 06.18-01-PLAN.md — Prove one nested request and strict policy ownership

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 06.18-02-PLAN.md — Bound ancestry walks and classify exact endpoint operations

**Wave 3** *(blocked on Wave 2 completion)*

- [x] 06.18-03-PLAN.md — Integrate Guardian ancestry and retire legacy parent policy

**Wave 4** *(blocked on Wave 3 completion)*

- [x] 06.18-04-PLAN.md — Preserve early admission and enforce ordering across shipped MROs

**Wave 5** *(blocked on Wave 4 completion)*

- [x] 06.18-05-PLAN.md — Preserve scoped ancestry and structural-parent identity

**Wave 6** *(blocked on Wave 5 completion)*

- [x] 06.18-06-PLAN.md — Reject reached nondefault nested data and write routes

**Wave 7** *(blocked on Wave 6 completion)*

- [x] 06.18-07-PLAN.md — Apply the default-database boundary to reached authorization consumers

**Wave 8** *(blocked on Wave 7 completion)*

- [x] 06.18-08-PLAN.md — Migrate repository authorization fixtures while preserving local regressions

**Wave 9** *(blocked on Wave 8 completion)*

- [x] 06.18-09-PLAN.md — Expose policy diagnostics and preserve nested redirect behavior

**Wave 10** *(blocked on Wave 9 completion)*

- [x] 06.18-10-PLAN.md — Prove mutation boundaries, fresh authorization and measured cost
- [x] 06.18-11-PLAN.md — Publish executable configuration, Resource and Guardian guidance

**Wave 11** *(blocked on Wave 10 completion)*

- [x] 06.18-12-PLAN.md — Publish paired breaking guidance and capture final-source evidence

**Wave 12** *(gap closure, blocked on Wave 11 completion)*

- [x] 06.18-13-PLAN.md — Fail clearly and closed on a missing Guardian permission key (G-06.18-2)

### Phase 06.19: Table honours Meta.sequence with explicit Meta column configuration (#337) (INSERTED)

**Goal (re-scoped 2026-11-09):** `crud_views.lib.table.Table` uses a subclass's declared `Meta.sequence` as written
instead of overriding it; tables without one keep `actions` last. The actions column is configured through the
table's django-tables2 `Meta` (`sequence`, `exclude = ("actions",)`), documented in the list view reference and FAQ.
The original convenience logic (automatic `actions` append, `cv_list_actions = None` column removal) was built in
06.19-01/02 and reverted (e35a6b66) under the CLAUDE.md maintainability rule: it added hidden rules and edge cases for
what one `Meta` line expresses. Issue [#337](https://github.com/jacob-consulting/django-crud-views/issues/337).
**Canonical specification:** [Table sequence and actions column plan](../superpowers/plans/2026-11-09-table-sequence-and-actions-column.md).
The embedded spec, review focus and "GSD handoff: decisions and context" section are authoritative, as amended on
2026-11-09 to the `None` opt-out; `06.19-CONTEXT.md` D-10 to D-14 win over any residual `[]` wording.
**Requirements**: TBD
**Depends on:** Phase 06.18
**Superseded design (historical):** The scope, success criteria and planning handoff below describe the reverted convenience implementation, not the accepted final behavior. The re-scoped goal above and the final verification report govern completion.

**Original scope:** Two helpers on `Table` (`cv_default_sequence()` classmethod, `cv_exclude_actions(view)` staticmethod)
used by `Table.__init__`: a declared non-empty `Meta.sequence` is honoured with `actions` appended unless already
named; no `Meta.sequence` keeps the historical `("...", "actions")` default; a caller `sequence` kwarg still wins.
`cv_list_actions = None` on the owning view excludes `actions`, merged with `Meta.exclude` and any caller `exclude`
kwarg; an empty list (from a view or from `CRUD_VIEWS_LIST_ACTIONS = []`) keeps the column as today.
`Meta.exclude = ("actions",)` stays the table-side opt-out. One `### Changed` changelog entry, a docs subsection in
`docs/reference/list_view.md`, and the Resource docs example switched to `None`.
**Success criteria:**

1. Unit tests constructing `Table` subclasses with a view stub prove: no `Meta.sequence` keeps `actions` last and
   the previous order; `Meta.sequence` is honoured with `actions` appended, including a middle `"..."`; a sequence
   naming `actions` is used as written without duplication; a caller `sequence` kwarg wins unchanged.

2. Tests prove `cv_list_actions = None` drops the column, `[]` and `()` keep it, `Meta.exclude` and a caller
   `exclude` kwarg are merged rather than replaced, a sequence naming `actions` under `None` raises no error,
   and a view stub without `cv_list_actions` constructs without `AttributeError`.

3. An end-to-end test on `/author/` with `cv_list_actions = None` renders no "Actions" header; no new ViewSets or
   views are registered (avoids the registry-leak pattern that broke PR #336's CI).

4. `CHANGELOG.md` gains a `### Changed` entry (not Breaking; `docs/migrating-1.0.md` untouched) and
   `docs/reference/list_view.md` documents column order, the empty actions column and the static-decision limit;
   `pytest tests/test1 -n auto` and ruff are clean.
**Planning handoff:** Carry the plan's behaviour and implementation decisions into context without reopening
approved choices. Findings 27, 28 and 29 of the tabler-test roastery findings are explicitly out of scope; finding 27
is additionally bound by the 2026-11-04 opt-in URL helper decision. Hiding the column when every configured action is
inaccessible to the current user is out of scope by the project's maintainability rule. Downstream tabler-test
cleanup (`OrderTableBase` sequence workaround, `AllOrdersTable.Meta.exclude`) is follow-up, not part of this phase.
Implementation and phase verification are complete.
**Plans:** 2/2 plans complete

Plans:
- [x] 06.19-01-PLAN.md — (superseded, reverted in e35a6b66) `Table.cv_default_sequence()` / `cv_exclude_actions(view)` with 15 tests, `### Changed` entry, list_view.md subsection and the Resource docs example switched to `None` (#337)
- [x] 06.19-02-PLAN.md — (superseded, reverted in e35a6b66) Gap closure: `"..."` inserted before `actions` for a `Meta.sequence` without an ellipsis (WR-01); caller `exclude` kwarg normalised (`None` -> `()`, `str` -> one-tuple) before the actions merge (WR-02/WR-03); 17 tests, docs clause, T-06.19-02 re-closed

### Phase 06.20: ViewSet `verbose_name` / `verbose_name_plural` override that every default label follows (#338) (INSERTED)

**Goal:** A ViewSet can name its objects differently from the model's `Meta`: two optional fields,
`ViewSet(verbose_name=..., verbose_name_plural=...)`, that `ViewSet.get_meta()` resolves instead of `model._meta`, so
every default label built from `get_meta()` (snippets, breadcrumb container item, `LinkChildColumn`,
`ChildContextButton`) follows with no further code. Unset fields reproduce today's dict exactly.
Issue [#338](https://github.com/jacob-consulting/django-crud-views/issues/338).
**Canonical specification:** issue #338. Its "Proposed behaviour", "Decisions (do not reopen in planning)" and
"Acceptance criteria" sections are authoritative; the tabler-test demo (`example/sales/views/subscriptions.py`,
finding 28) is the motivating downstream case.
**Requirements**: TBD
**Depends on:** Phase 06.19
**Scope:** `verbose_name: LazyStr | None` and `verbose_name_plural: LazyStr | None` on `ViewSet`
(`crud_views.lib.lazy.LazyStr`, as `CardAction.label` uses); blank or whitespace-only values are a `ValidationError`
at construction. `get_meta()` takes each override when set and the model's (or Resource's) `_meta` otherwise,
independently for singular and plural, with no automatic pluralisation; `capfirst` and the `*_translate` keys are
built from the resolved value as today, and a lazy value is stringified inside `get_meta()` at request time. Dict keys
and shapes do not change. Per-view `cv_*_template_code`, `cv_breadcrumb_container_label` and
`cv_breadcrumb_label_template_code` still win. `GuardianViewSet`, polymorphic and Resource ViewSets inherit the fields.
`deletion.py`, `ancestors.py` and `resource.py` 404 texts keep reading `_meta`. `### Added` changelog entry, a
"Labels" subsection in `docs/reference/nested.md`, and the variables sentence in `docs/reference/breadcrumb.md`.
**Success criteria:**

1. Unit tests on `ViewSet.get_meta()`: unset reproduces the current values for a model ViewSet and a Resource
   ViewSet; singular-only and plural-only overrides change only their key and its `_translate` twin with `capfirst`
   applied; a `gettext_lazy` override is translated at call time under `translation.override()`; `""` and `"  "`
   raise `ValidationError`.

2. End-to-end tests on the test project (`Book` under `Publisher`, no new ViewSets registered; see the registry-leak
   note in PR #336's CI): with an override on `cv_book` the list header, list paragraph, create header, the
   breadcrumb container item on a book page, the `LinkChildColumn` / `ChildContextButton` text on the publisher pages
   and a success message all show the override; a view-level `cv_header_template_code` still beats it.

3. `GuardianViewSet` accepts the fields (constructor test, no behaviour change).

4. `CHANGELOG.md` gains a `### Added` entry (not Breaking; `docs/migrating-1.0.md` untouched); `docs/reference/nested.md`
   gains the "Labels" subsection and `docs/reference/breadcrumb.md` notes that `verbose_name*` are the ViewSet's names;
   `pytest tests/test1 -n auto` and ruff are clean.
**Planning handoff:** Carry the issue's decisions into context without reopening them: the override lives on the
ViewSet (not a per-view attribute, not a setting), is final (no concatenation with the model name, no fallback through
the parent ViewSet), and model-centric texts stay on the model. tabler-test findings 27 (#314, bound by the 2026-11-04
opt-in URL helper decision) and 29 (Phase 06.21) are out of scope, as is removing the downstream
`cv_header_template_code` workarounds (follow-up in tabler-test). No code dependency on Phase 06.19 beyond serial
numbering. Implementation and phase verification are complete.
**Plans:** 3/3 plans complete

Plans:
**Wave 1**
- [x] 06.20-01-PLAN.md — Tracer: `verbose_name` / `verbose_name_plural` fields, blank validator and `get_meta()` resolution; SC-1 unit tests and the SC-3 Guardian constructor test (wave 1)
- [x] 06.20-03-PLAN.md — Docs: `## Labels` in nested.md, breadcrumb.md variables sentence, `### Added` changelog entry, strict mkdocs (wave 1)

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.20-02-PLAN.md — End-to-end render surfaces (list/create header and paragraph, template_code precedence, success message, breadcrumb via `cv_book_bc`, `LinkChildColumn`, `ChildContextButton`) and the phase gates (wave 2)

### Phase 06.21: Snippet context exposes `view` and `parent_object` (#339) (INSERTED)

**Goal:** The snippets a view renders for its own page (header, paragraph, filter header, success and error message)
can reference the view and, on a child ViewSet, the parent object: `CrudView.cv_get_meta()` adds `view` (the
instance) and a lazy `parent_object`, so texts such as `"New order for {{ parent_object }}"` and
`"Created {{ view.duplicate }} from {{ object }}"` render instead of coming out empty. Default snippets render
byte for byte as today. Issue [#339](https://github.com/jacob-consulting/django-crud-views/issues/339).
**Canonical specification:** issue #339. Its "Proposed behaviour", "Decisions (do not reopen in planning)" and
"Acceptance criteria" sections are authoritative; the tabler-test demo (`example/sales/views/order_actions.py`,
`orders.py`, finding 29) is the motivating downstream case.
**Requirements**: TBD
**Depends on:** Phase 06.20 (serial numbering; no code dependency, so a parallel worktree is acceptable)
**Scope:** `cv_get_meta()` adds `view = self` and, when the ViewSet has a parent, `parent_object` as a
`SimpleLazyObject` over `cv_get_parent_object()` (which reuses the parent the ancestor guard resolved for the request,
so the common case costs no query); on a top-level ViewSet the key is absent so `{{ parent_object }}` renders empty.
`ViewContext.to_dict()` stays `{"object": ...}`; the class-level label snippets (`cv_action_label_template[_code]`,
`cv_action_short_label_template[_code]`, `cv_breadcrumb_label_template[_code]`, card, context and row buttons,
`LinkChildColumn`) keep their context unchanged, because there `context.view` is the hosting page, not the labelled
view. One level only (no `ancestors` list); no `request` or `user` keys. `### Added` changelog entry and docs in
`docs/reference/messages.md`, `docs/reference/templates.md` and `docs/reference/nested.md`.
**Success criteria:**

1. Unit tests on `cv_get_meta()`: `data["view"] is view`; `parent_object` present on a `Book` view and equal to the
   URL's publisher, absent on an `Author` view; `object` behaviour unchanged.

2. Laziness and cost: with the ancestor guard's resolved parent present, rendering header, paragraph and message that
   all reference `{{ parent_object }}` performs no additional parent query; a snippet that does not reference it never
   calls `cv_get_parent_object()`.

3. End-to-end on the test project without registering new ViewSets: a book create view with
   `cv_header_template_code = "New book for {{ parent_object }}"` shows the publisher; an action view's success
   message rendering `{{ view.<attr> }}` set during the action shows the value.

4. Class-level labels unchanged: a `cv_action_label_template_code` referencing `{{ view }}` still renders empty,
   pinning the scope decision.

5. `CHANGELOG.md` gains a `### Added` entry (not Breaking; `docs/migrating-1.0.md` untouched);
   `docs/reference/templates.md` carries the one canonical table of snippet variables (`object`, `view`,
   `parent_object`, `verbose_name*`, `viewset`) and states that action, short-action and breadcrumb labels do not get
   `view` or `parent_object`, with `docs/reference/messages.md` and `docs/reference/nested.md` linking to it (D-08);
   `pytest tests/test1 -n auto` and ruff are clean.
**Planning handoff:** Carry the issue's decisions into context without reopening them: instance-rendered snippets
only, `ViewContext.to_dict()` untouched, `parent_object` as a separate lazy key absent on top-level ViewSets, one
level only. tabler-test findings 27 (#314) and 28 (Phase 06.20) are out of scope, as is restoring the richer demo
texts (follow-up in tabler-test). Implementation and phase verification are complete.
**Plans:** 2/2 plans complete

Plans:
**Wave 1**
- [x] 06.21-01-PLAN.md — `cv_get_meta()` adds `view` and lazy `parent_object`; E2E tracer (nested create header, action message) plus unit, laziness/cost, class-label scope and Http404 tests in `tests/test1/test_snippet_context.py`

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.21-02-PLAN.md — canonical `## Snippet variables` table in `docs/reference/templates.md`, links from `messages.md`/`nested.md`/`breadcrumb.md`, `### Added` changelog entry, docs guard `tests/test1/test_snippet_docs.py`

### Phase 06.22: Custom permissions: `Meta.permissions` recipe and startup check for `cv_permission` and ancestor pair keys (#341) (INSERTED)

**Goal:** A view that is not a CRUD operation ("Run subscriptions", "Duplicate order") can be given a permission of
its own by following a documented recipe (a `Meta.permissions` entry on the model plus the stripped key in
`cv_permission`), and a misspelled or undeclared key fails at startup instead of with an `assert` or
`ImproperlyConfigured` on the first request. Issue
[#341](https://github.com/jacob-consulting/django-crud-views/issues/341).
**Canonical specification:** issue #341. Its "Proposed behaviour", "Decisions (do not reopen in planning)" and
"Acceptance criteria" sections are authoritative; the tabler-test demo (`example/sales/views/subscriptions.py`,
finding 24) is the motivating downstream case.
**Requirements**: TBD
**Depends on:** Phase 06.21 (serial numbering; no code dependency, so a parallel worktree is acceptable). Builds on
the ancestor policy of Phase 06.18 (`E266`–`E268`) without changing it.
**Scope:** Docs: `docs/reference/custom_form_view.md` gains a section with the recipe and the keying rule
(permission codenames with the `_<model>` suffix stripped, as `default_permissions` does); `action_view.md` points
to it; `guardian.md` states that Guardian ViewSets are not covered by the new check and keep the request-time assert;
`nested.md` lists the check in its configuration-errors table. Check: a new static, database-free system check
`viewset.E269` on core `ViewSet`s verifies (1) that every `*PermissionRequired` view's `cv_permission` is a key of the
model's declared permission set (`Meta.default_permissions` plus `Meta.permissions`) and (2) that the effective Read,
Write and `actions` pair keys of a nested ViewSet exist on the ancestor they apply to (`nearest` against the nearest
protected ancestor, `higher` against the farther ones). Skipped for `GuardianViewSet` (as checked ViewSet or
ancestor), Resource ViewSets (`E260`) and ancestors with provider `"none"`. `E202` and the request-time backstops
stay. No new API; `### Added` changelog entry; not breaking.
**Success criteria:**

1. Declared-set helper: default permissions map to their action; a custom codename with the `_<model>` suffix maps
   to the stripped key; one without the suffix keeps its full codename; a proxy resolves to its concrete model's `Meta`
   (mirroring the runtime map's `get_for_model`; CONTEXT D-01, corrected #341 criterion 1) and an MTI child uses its
   own `Meta`.

2. `E269` fires for a `*PermissionRequired` view with an undeclared `cv_permission` on a core ViewSet, naming view,
   key and model, and passes once `Meta.permissions` declares the codename, without touching the test-project models.

3. `E269` fires for a nested ViewSet whose `actions`, Read or Write pair names a key the ancestor model does not
   declare; passes with the default pairs for `Book` under `Publisher`; `nearest` and `higher` are checked against
   the ancestors they apply to.

4. Skips: Guardian ViewSets, Resource ViewSets and `"none"` ancestors raise nothing from `E269`; a Guardian view
   with an undeclared key still fails at request time.

5. `check_viewsets()` performs no database query; `pytest tests/test1 -n auto` passes unchanged (including
   `Royalty`, which has no `view` permission and no permission-required views); docs, `CHANGELOG.md` `### Added`
   and ruff are clean.
**Planning handoff:** Carry the issue's decisions into context without reopening them: docs and check together;
core `ViewSet` only with Guardian documented as unsupported; static derivation from `Meta`, not `Permission` rows;
error, not warning; ancestor pair values covered; `E202` unchanged; no new API; not breaking. Out of scope: Guardian
coverage of the check, verifying `Permission` rows exist, auto-deriving `cv_permission`, tabler-test findings 23
(child tabs) and 25 (manage pages). Implementation and phase verification are complete.
**Plans:** 3/3 plans complete

Plans:
**Wave 1**
- [x] 06.22-01-PLAN.md — Declared-set helper (`_permission_key`, `_declared_permission_keys`, concrete `Meta`), `viewset.E269` cv_permission half in `check_ancestor_declarations`, `default_permissions` keyed through the shared expression; SC-1, SC-2, SC-4 (half 1) tests (wave 1, tracer)

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.22-02-PLAN.md — `viewset.E269` ancestor pair half (`_requirement_source`, nearest/higher per selected ancestor, D-11/D-12 messages), Guardian/none/Resource skips, D-16 fixture test, zero-query assertion over both check functions (wave 2)

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06.22-03-PLAN.md — `Author.Meta.permissions`, executed recipe section in `custom_form_view.md`, `action_view.md` pointer, `guardian.md` note, `nested.md` row, `### Added` changelog entry, phase gates incl. the examples system-check test (wave 3)

### Phase 06.23: Explicit header-icon suppression with Icon constants (#329) (INSERTED)

**Goal:** Let a view explicitly suppress its inherited header icon with readable constants while preserving default
inheritance, explicit icon overrides, custom header content and dynamic method overrides.
**Source:** [Issue #329](https://github.com/jacob-consulting/django-crud-views/issues/329), the canonical completed
maintainer discussion and acceptance criteria. Carry its settled decisions into planning without reopening them;
helper placement, annotations, fixtures, test organization and documentation placement are delegated.
**Requirements:** HDRI-01, HDRI-02, HDRI-03, HDRI-04, HDRI-05, HDRI-06, HDRI-07, HDRI-08, HDRI-09
**Depends on:** Phase 06.22 for scheduling only; independently deliverable, with no technical dependency on #327 or
#328. Complete before Phase 7 freezes the affected public surface.
**Settled scope:**

1. Export plain constants from `crud_views.lib.icons`: `Icon.VIEWSET_DEFAULT = None` and `Icon.NONE = ""`.
   Inherit the ViewSet header icon only when `cv_icon_header is None`; empty strings explicitly suppress it.
2. Preserve supported explicit icon formats and existing validation. Custom template and template-code headers
   retain normal inheritance unless explicitly suppressed; existing `cv_get_header_icon()` overrides remain valid.
3. Verify rendered page and supported modal/theme headers, custom content, inheritance, suppression and validation
   through focused regression tests; use multicore pytest for broad verification.
4. Document constants, context-specific inheritance, custom-header examples and dynamic overrides. Pair the
   `### Breaking` changelog entry for empty-string semantics with `docs/migrating-1.0.md` guidance.

**Out of scope:** Enums, new sentinels/settings/flags, automatic suppression for custom headers, action-icon changes,
header redesign and icon-registry refactors. Downstream edits/releases are not a completion dependency.
**Plans:** 2/2 plans complete

Plans:
**Wave 1**
- [x] 06.23-01-PLAN.md — Plain Icon constants, None-only inheritance and real rendered compatibility regressions (wave 1)

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.23-02-PLAN.md — Complete reference recipes, paired empty-string migration and final verification (wave 2)

### Phase 06.24: Opt-in compact formsets: shared desktop headings and nested mobile cards (#347) (INSERTED)

**Goal:** Developers can opt individual formsets into compact desktop rows with shared headings and labelled
mobile cards, including nested compositions, while classic crispy rendering and the existing formset lifecycle
remain unchanged.
**Source / canonical handover:** [Issue #347](https://github.com/jacob-consulting/django-crud-views/issues/347).
Its approved design, decisions, GSD handover and acceptance criteria govern this phase. The originating case is
tabler-test Roastery finding 22; the user approved option B and the nested desktop/mobile layout.
**Requirements**: TBD
**Depends on:** Phase 06.23 for scheduling only. Reuse the existing formset render tree and lifecycle; no technical
dependency on header-icon work. Complete before Phase 7 freezes the new public/theme surface. Legend hooks
(issue #346, finding 21) remain separate; reuse them if available without duplicating their scope.
**Settled scope:**

1. Optional `FormSet.compact_layout`, with explicit `CompactLayout` / `CompactColumn` declarations as the single
   source of column order and spans. Compact rendering replaces the row's crispy layout declaration; it does not
   interpret arbitrary crispy layouts or require a duplicate layout.
2. Classic rendering and `form_show_labels` retain their behavior when compact layout is absent. Each child
   formset opts in independently; compact/classic mixtures are supported within a page and nested hierarchy.
3. Desktop headings are independent of the first row. Mobile rows have visible labels and card grouping; child
   formsets stay within their parent with small insets and remain expanded. Forms own widgets, labels and validation.
4. Preserve accessible input labels, help text, errors, existing row controls, hidden/management fields, prefixes,
   AJAX row-add behavior, authorization, ordering/deletion policy and persistence. Verify initial and dynamic rows,
   mixed nested layouts and a grandchild example through the existing supported nesting mechanism.
5. Publish the bounded declaration/widget contract, classic-to-compact adoption example and additive changelog
   entry. Verify responsive rendering in a browser and run appropriate formset regressions, using multicore pytest
   for broad runs.

**Planning discretion:** Resolve class representation, declaration validation, supported widget boundary,
header metadata source and scoped theme styling using the issue's bounded implementation choices. Preserve
approved behavior without reopening it; follow the developer-maintainability rule rather than expanding support.
**Out of scope:** Arbitrary crispy layout inference, mixed polymorphic row schemas, conditional columns,
collapsible sections, sticky headers, computed row summaries, a new grid/formset engine, the jQuery port (#210),
legend-hook implementation (#346) and downstream Tabler adoption. Mockup controls are illustrative, not a new API.
**Success Criteria**:

1. Unconfigured formsets retain classic helper/layout and label behavior; compact rendering uses one explicit
   column declaration, honors form-owned labels and reports unsupported declarations clearly.
2. Desktop headings align with fields and survive first-row deletion/reordering; mobile cards preserve labels,
   accessible names, help text and all error levels without overflow for supported demo fields.
3. Compact/compact, compact/classic and classic/compact compositions, including a grandchild example, preserve
   hierarchy and independently scoped headings, errors and controls.
4. Initial and AJAX-added rows preserve add/delete/order behavior, invalid POST redisplay, hidden and management
   fields, existing empty-form limits, authorization and persistence; relevant lifecycle regressions pass.
5. Public declarations, widget limits, adoption examples and exclusions are documented with an additive changelog
   entry; focused Python/browser/JS checks and appropriate multicore regressions verify rendered behavior.

All eight acceptance groups in issue #347 remain authoritative; this list summarizes them for roadmap tooling.
All six plans executed, including the requested compact questionnaire example and classic comparison.
Refreshed verification covers the extended scope: 18/19 truths verified, no implementation gaps.
Human grouping/focus UAT passed; the phase is complete.
**Plans:** 6/6 plans complete

Plans:
**Wave 1**
- [x] 06.24-01-PLAN.md — Compact declaration and end-to-end rendering slice

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.24-02-PLAN.md — Schema, empty metadata and hidden-field boundaries

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06.24-03-PLAN.md — Responsive layout and independent nested styling

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 06.24-04-PLAN.md — Real browser and fragment lifecycle verification

**Wave 5** *(blocked on Wave 4 completion)*
- [x] 06.24-05-PLAN.md — Executable documentation and compatibility checks

**Wave 6** *(depends on completed plan 05)*
- [x] 06.24-06-PLAN.md — Runnable compact questionnaire example with classic comparison and browser evidence

### Phase 06.25: Issue #349 (INSERTED)

**Goal:** [Urgent work - to be planned]
**Requirements**: TBD
**Depends on:** Phase 6
**Plans:** 2/2 plans complete

Plans:
**Wave 1**
- [x] 06.25-01-PLAN.md

**Wave 2**
- [x] 06.25-02-PLAN.md

### Phase 06.25.1: Issue #346 (INSERTED)

**Goal:** Theme authors can independently style conditional and formset legends through empty-default class hooks while preserving rendering, escaping and fragment ownership.
**Requirements**: Issue #346; approved decisions D-01–D-11 (no assigned requirement IDs)
**Depends on:** Phase 6.25
**Plans:** 1/1 plans complete

Plans:
- [x] 06.25.1-01-PLAN.md — Independent legend class hooks, rendered regression coverage and reference documentation
### Phase 06.26: Issue #351 (INSERTED)

**Goal:** [Urgent work - to be planned]
**Requirements**: TBD
**Depends on:** Phase 6
**Plans:** 4/4 plans complete; example extension ready

Plans:
**Wave 1**
- [x] 06.26-01-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.26-02-PLAN.md

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06.26-03-PLAN.md

**Wave 4** *(depends on completed Plan 03)*
- [x] 06.26-04-PLAN.md — Separate Checklist ViewSet with compact checkbox rows, demo integration and browser evidence

### Phase 06.27: Choice-driven conditional groups (#354) (INSERTED)

**Goal:** An existing choice field activates one or more conditional field groups through a dropdown or radio buttons, with shared value matches, existing inactive-group clearing semantics, bounded automatic choice clearing, and authoritative explicit `empty_values` overrides.
**Source:** [Issue #354 — gsd-handover](https://github.com/jacob-consulting/django-crud-views/issues/354#gsd-handover). Carry approved decisions D-01–D-10 into planning; implementation recommendations remain planning discretion.
**Requirements:** Deliver the issue's acceptance criteria, including a complex runnable three-option example with multiple groups and a group shared by two options, updated documentation, and reciprocal documentation/example links. Preserve existing checkbox support and keep finding 20's per-row conditions outside scope.
**Depends on:** Phase 06.26
**Ordering:** Settle this public conditional API and its template/JavaScript contracts before Phase 7 freezes the theme surface.
**Plans:** 5/5 plans complete

Plans:
**Wave 1**
- [x] 06.27-01-PLAN.md — Shared ValueToggle descriptor and real Select save/reopen tracer

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.27-02-PLAN.md — Deterministic group checks and bounded choice-clearing persistence

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06.27-03-PLAN.md — Native dropdown/radio ownership, lifecycle and browser acceptance

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 06.27-04-PLAN.md — Persisted Customer example with both editors, seeds and navigation

**Wave 5** *(blocked on Wave 4 completion)*
- [x] 06.27-05-PLAN.md — Reciprocal documentation, actual-example browser journey and compatibility evidence

### Phase 06.28: Tooltip recipe lifecycle safeguards (#355) (INSERTED)

**Goal:** Theme authors can configure per-location tooltip placement using a documented wrapper that preserves the factory initializer's lifecycle safeguards, with executable regression coverage of the published recipe.
**Source:** [Issue #355 — GSD handover](https://github.com/jacob-consulting/django-crud-views/issues/355#gsd-handover--decisions-and-context). Carry decisions D-01–D-06 and the issue's acceptance criteria into planning.
**Requirements:** Documentation and focused JavaScript regression tests only. Wrap the original initializer; default context placement to bottom, preserve explicit placement and other locations' defaults, and retain the transition guard, hide/dispose behavior, missing-Tooltip no-op, and repeat-safe initialization. Execute the actual documentation snippet. Preserve native-tooltip opt-out and custom non-Bootstrap adapter examples. No production JavaScript changes, new configuration hook, lifecycle redesign, or downstream theme migration.
**Depends on:** Phase 06.27
**Ordering:** Follows 06.27 in the roadmap and precedes Phase 7's documentation freeze; this documentation/test correction adds no production API dependency on 06.27.
**Plans:** 1/1 plans complete

Plans:
- [x] 06.28-01-PLAN.md — Correct the published tooltip wrapper and prove placement/lifecycle safety through executable documentation regressions.

### Phase 06.29: Themeable column helpers (#356) (INSERTED)

**Goal:** Theme authors configure `Column1` … `Column12` through the existing class registry, preserving Bootstrap defaults and additive caller classes while supporting complete class replacement at render time.
**Source:** [Issue #356 — GSD handover](https://github.com/jacob-consulting/django-crud-views/issues/356#gsd-handover--decisions-and-context). Carry approved decisions D-01–D-07 and the issue's acceptance criteria into planning.
**Requirements:** Add `form:column-1` … `form:column-12` with `col-md-N` defaults and existing project-over-theme precedence, including empty/None suppression. Resolve classes at render time without mutating reusable layouts; retain caller extras, crispy attributes, template customization, and built-in delete/formset consumers. Prevent the stock helper rendering from reintroducing crispy-bootstrap5's implicit `col-md` fallback for non-Bootstrap or empty classes. Include focused rendered-output regression coverage and theme/project configuration documentation.
**Depends on:** Phase 6 (existing class-registry and crispy integration contracts).
**Ordering:** Complete before Phase 7 freezes the public theme surface. The maintainer explicitly assigned 06.29 to this worktree; phases 06.27 and 06.28 are being handled in other worktrees and are not implementation dependencies of this issue.
**Scope exclusions:** Row keys, plain crispy `Column`, compact-formset grid redesign, a new registry or breakpoint setting, and broader template-pack changes. Internal rendering mechanics and test organization remain planning choices; preserve explicit authored classes and template overrides.
**Plans:** 2/2 plans complete

Plans:
**Wave 1**
- [x] 06.29-01-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.29-02-PLAN.md

### Phase 06.30: Queryset-driven conditional fields (#360) (INSERTED)

**Goal:** Model-choice selections activate conditional fields through a declared category attribute or queryset annotation, consistently on base forms and independent ordinary/compact inline rows, with strict coverage checks and authoritative server-side clearing.
**Source:** [Issue #360 — gsd-handover](https://github.com/jacob-consulting/django-crud-views/issues/360#gsd-handover) and [approved design](../superpowers/specs/2026-11-13-queryset-conditional-fields-design.md). Carry approved decisions D-01–D-13, accepted design defaults, and the issue's acceptance criteria into planning; provisional API names remain builder choices.
**Requirements:** Deliver upstream support, the verified tabler-test roastery upgrade, and one separate example app with its own models, focused standalone/inline source modules, ordinary/compact variants, and reciprocal documentation links. Strict matching is the default; check offered options on rendering and the validated selection on POST, permit explicit no-fields categories and an opt-in unmatched policy, and do not scan unused categories. Preserve browser values until save; hide inactive ordinary groups and keep compact cells visible but disabled. Preserve existing conditional behavior and bounded query costs.
**Depends on:** Phase 06.29 (roadmap sequence); builds on Phase 06.27's conditional groups and Phases 06.24–06.26's compact formset contracts.
**Ordering:** Complete before Phase 7 freezes the public theme surface; include the settled queryset/inline conditional template and JavaScript contracts in that inventory.
**Plans:** 15/15 complete; canonical verification 54/54 and all required human UAT passed.

Plans:
**Wave 1**
- [x] 06.30-01-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.30-02-PLAN.md

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06.30-03-PLAN.md

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 06.30-04-PLAN.md
- [x] 06.30-07-PLAN.md

**Wave 5** *(blocked on Wave 4 completion)*
- [x] 06.30-05-PLAN.md

**Wave 6** *(blocked on Wave 5 completion)*
- [x] 06.30-06-PLAN.md

**Wave 7** *(blocked on Wave 6 completion)*
- [x] 06.30-08-PLAN.md

**Wave 8** *(blocked on Wave 7 completion)*
- [x] 06.30-09-PLAN.md

**Wave 9 — UAT gap closure**
- [x] 06.30-10-PLAN.md — Ordinary row cards, per-level frame suppression, documentation and verification

**Wave 10 — Source-bound acceptance refresh** *(depends on 06.30-10)*
- [x] 06.30-11-PLAN.md — Isolated adoption checkout, fresh browser/release evidence and owner verification handoff

**Wave 11 — Consistent compact frame suppression** *(depends on 06.30-11)*
- [x] 06.30-12-PLAN.md — Shared per-level frame opt-out and Checklist/Choices/Referenten examples

**Wave 12 — Final-source acceptance** *(depends on 06.30-12)*
- [x] 06.30-13-PLAN.md — Documentation, then one final browser/release refresh and canonical audit handoff

**Wave 13 — Configurable compact-row borders** *(depends on 06.30-13)*
- [x] 06.30-14-PLAN.md — Borders default off; Checklist opts in; compact Request Batches stays borderless; visible descriptions and synchronized documentation

**Wave 14 — Border presentation and final-source acceptance** *(depends on 06.30-14)*
- [x] 06.30-15-PLAN.md — Three-state browser proof, one complete source-bound acceptance refresh, then named canonical audit/UAT reconciliation

Plans 14/15 preserve completed plans 01–13 as history. D-15 supersedes only the old compact border default and Checklist choice; UAT test 3/G-06.30-2 and verification truth 39 were reconciled by their owners; H1/H2 passed explicitly.

### Phase 06.31: Developer-only manage diagnostics (#361) (INSERTED)

**Goal:** Core and Guardian manage pages are available only to explicitly authorized developers, including in production with `DEBUG=False`, while ordinary users cannot see the manage action or open its URL.
**Source:** [Issue #361 — gsd-handover](https://github.com/jacob-consulting/django-crud-views/issues/361#gsd-handover). Carry approved decisions D-01–D-11 and the issue's acceptance criteria into planning, including the active-user rule and seeded developer read access explicitly covering Guardian.
**Requirements:** Require an active, authenticated user with membership in the configured `CRUD_VIEWS_MANAGE_GROUP`, including for staff and superusers. Make `"yes"` the default and require membership regardless of DEBUG; `"no"` denies everyone; `"debug_only"` requires membership and DEBUG=True. Keep existing nested ancestor restrictions and ordinary CRUD permissions. Add the idempotent `cv_manage_group` command, respecting custom group names and preserving existing memberships and permissions. Seed and show a regular developer account alongside Alice/Bob; ensure its configured-group membership and read permissions across examples, including Guardian object/ancestor grants, without write privileges. Preserve Alice/Bob scenarios. Correct the affected custom-form/flash example actions to require appropriate write permissions so read access does not authorize mutation or execution (D-11). Cover direct access, hidden manage actions, production diagnostics, command behavior, example setup/read access, and paired breaking-change/migration documentation. No impersonation, membership-management CLI, automatic startup group creation, broader authorization redesign, or responsive-table work.
**Depends on:** Phase 06.30 (roadmap sequence only); no implementation dependency on its conditional-field work.
**Ordering:** Complete before Phase 7 freezes the public surface; include the settled manage settings, group setup command, visibility rules, and migration contract in that inventory.
**Plans:** 6/6 plans complete

Plans:
**Wave 1**
- [x] 06.31-01-PLAN.md — Active group-only manage gate, hidden actions and nested authorization/cost attribution preservation
- [x] 06.31-02-PLAN.md — Idempotent group-only command and configuration/diagnostic references
- [x] 06.31-04-PLAN.md — Explicit write permissions for reminder, invitation and flash example actions

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.31-06-PLAN.md — Policy/example regressions, toolbar goldens, accessible diagnostics and full core/example pytest prerequisites

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06.31-03-PLAN.md — Seeded developer model/resource and Guardian object reads with denied writes

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 06.31-05-PLAN.md — Account guidance with preserved German chrome, README and paired breaking migration contract
### Phase 06.32: Workflow transition variant and icon metadata (#362) (INSERTED)

**Goal:** Workflow transition buttons honor their declared variant and icon through the existing theme registries, while retaining visible labels, current fallbacks, and workflow behavior.
**Source:** [Issue #362 — GSD handover](https://github.com/jacob-consulting/django-crud-views/issues/362#gsd-handover). The maintainer approved the low-complexity option; carry decisions D-01–D-09 and the issue's acceptance criteria into planning without reopening settled choices unless a concrete conflict is found.
**Requirements:** In `cv_transition_presentation = "buttons"` only, read `custom["variant"]` and `custom["icon"]`. Support `primary`, `secondary`, `success`, `danger`, `warning`, `info`, `light`, and `dark` through workflow-owned `workflow:transition-<variant>` class keys with Bootstrap defaults and existing theme/project overrides. Missing, empty, or unsupported variants retain `form:submit:label` styling; missing or empty icons keep text-only buttons. Reuse icon rendering and host placement, always retain the visible label, and preserve escaping, comment markers, descriptions, disabled controls, invalid-form rendering, and refresh behavior. Include focused rendered-output tests, existing workflow regression coverage, documentation, and a changelog entry.
**Depends on:** Phase 06.13.1 (existing workflow button presentation), Phase 6 (existing form class and icon contracts).
**Ordering:** Follows 06.29 in this worktree's roadmap and must settle before Phase 7 freezes the public theme surface. The maintainer explicitly assigned 06.32; phases 06.30 and 06.31 are handled in other worktrees and are not implementation dependencies of this issue.
**Scope exclusions:** Per-view presentation hooks, transition-name-specific class keys, arbitrary CSS variant interpolation, icon-only transition buttons, radio redesign, new JavaScript, new registries, and downstream application upgrades. Preserve permissions, validation, execution, comments, and history. Exact private helpers, mode-specific lookup details, and test placement remain planning discretion within the approved issue boundaries.
**Success Criteria**:

1. Confirm/success and Cancel/danger have distinct theme-resolved classes and declared icons when the library is registered; theme and project overrides work.
2. All eight supported variants and missing/empty/unsupported fallbacks are covered; absent metadata preserves current rendering.
3. Labels remain visible, icons honor existing inline/host placement without duplication, and disabled/blocker/comment accessibility behavior survives invalid submissions and refreshes.
4. Radio presentation, permission filtering, validation, and transition execution retain their behavior; the relevant regression suite passes.
5. Workflow and theme documentation describe the metadata, keys, defaults, fallbacks, and icon registration; changelog guidance follows repository policy.

**Plans:** 1/1 plans complete

Plans:
**Wave 1**
- [x] 06.32-01-PLAN.md — Workflow transition metadata rendering, regression coverage, and documentation

### Phase 06.33: Structured manage page (#366) (INSERTED)

**Goal:** Developers can read permissions and view configuration at a glance on structured, responsive core and Guardian manage pages, with project-set values distinguished from defaults.
**Source:** [Issue #366 — gsd-handover](https://github.com/jacob-consulting/django-crud-views/issues/366#gsd-handover), revised 2026-11-14; approved decisions D-01–D-30 and the complete acceptance criteria are authoritative. Carry them into planning without reopening settled choices absent a concrete conflict; the approved page-v13 mockup is linked from the issue.
**Requirements:** Prepare presentation-ready data in Python for stock Bootstrap 5 cards: holder × permission matrix with the signed-in user's effective model permissions and strict Guardian object counts, conditional user rows, group sizes and active-superuser count; collapsible views with real class paths, requirement/Guardian badges, effective values, curated and Other sections, and one Show defaults switch shared with Presentation. Preserve project-declaration provenance for registered view attributes and constructor-supplied ViewSet fields. Add the small public requirement-description classmethod beside each owning gate, with request tests proving descriptions match enforcement. Include scoped system checks (including separately registered checks and silencing), ViewSet identity, upward-linked hierarchy, readable relative routes, context-button targets and ancestor-policy cards. Preserve nested authorization before auth/grant queries, existing template blocks and lazy legacy context shapes; support existing Guardian template overrides. Use registry-backed classes, accessible marked tooltips, external JavaScript/CSS compatible with CSP, a per-card manage documentation page with tested anchors and a subclassable docs base URL, both German locales, migration guidance and the Bootstrap 5 example.
**Depends on:** Phase 06.31 (developer-only manage diagnostics); Phase 06.32 precedes this phase in roadmap order only.
**Ordering:** Complete before Phase 7 freezes the public theme surface; inventory the final manage blocks, context contracts, class keys and requirement-description API.
**Scope exclusions:** No change to manage access, impersonation, another-user access evaluation or trace (#370), editing, new settings, tabs, Resource manage pages, broad reference-documentation expansion or downstream tabler-test adoption. Keep the user-row data method user-parameterized and the requirement method reusable for #370 without implementing that follow-up.
**Success Criteria**:

1. Core and Guardian pages render the approved cards without sideways overflow at 390 px, including full nested ancestor facts and usable collapsible Views/Presentation.
2. Permission matrices correctly distinguish effective signed-in access, direct holders and Guardian grants; user visibility, group counts, superuser disclosure and authorization ordering follow the handover.
3. View and ViewSet set/default provenance, resolved values, real class paths, Other attributes and requirement descriptions pass the issue's data and request-level cases; defaults hide with JavaScript and remain visible without it.
4. Scoped checks, hierarchy, routes, context-button targets, registry overrides, accessible badges and documentation anchors satisfy the issue acceptance criteria; no inline scripts, event handlers or styles are introduced.
5. Existing template overrides replace their cards, legacy context stays lazy and compatible, Guardian data survives template replacement, and documentation, migration notes, locales and the example are updated.

**Plans:** 10/10 plans complete

Plans:
**Wave 1**
- [x] 06.33-01-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.33-02-PLAN.md

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06.33-03-PLAN.md

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 06.33-04-PLAN.md

**Wave 5** *(blocked on Wave 4 completion)*
- [x] 06.33-05-PLAN.md

**Wave 6** *(blocked on Wave 5 completion)*
- [x] 06.33-06-PLAN.md

**Wave 7** *(blocked on Wave 6 completion)*
- [x] 06.33-07-PLAN.md

**Wave 8** *(blocked on Wave 7 completion)*
- [x] 06.33-08-PLAN.md
- [x] 06.33-09-PLAN.md

**Wave 9** *(blocked on Wave 8 completion)*
- [x] 06.33-10-PLAN.md

### Phase 06.34: Access trace: cv_access command and manage page form (#370) (INSERTED)

**Goal:** Developers can explain whether one user may open one URL and which check decided the outcome, using the real authorization code through a shell command and an opt-in manage-page form.
**Source:** [Issue #370 — gsd-handover](https://github.com/jacob-consulting/django-crud-views/issues/370#gsd-handover), approved 2026-11-14. Carry decisions D-01–D-23 and all acceptance criteria into planning without reopening settled choices absent a concrete conflict. The repository design is `superpowers/specs/2026-11-14-access-trace-design.md`; the approved mockup is `superpowers/specs/2026-11-14-access-trace-mockup.html`.
**Requirements:** One core trace function with an optional context-local recorder inside the real authorization gates; real dispatch with a stub handler, ordered checks, requirement provenance, deciding outcome, Guardian filtering and Resource lookups. Always roll back the default-database transaction, preserve authorization behavior and query costs outside tracing, and expose the approved handler-phase and middleware limitations. Deliver `cv_access <path> <user>` with anonymous support, versioned JSON, terminal color handling and specified exit codes, followed by the manage-page Access check card behind `CRUD_VIEWS_MANAGE_ACCESS_TRACE = False`. Reuse #366's user-parameterized matrix and requirement APIs; support per-ViewSet and arbitrary-path checks, registry-backed CSP-compatible markup, documentation and German translations. Prove recorder neutrality with the whole existing suite under an enabled recorder, and trace fidelity with the approved view-kind × actor grid.
**Depends on:** Phase 06.33
**Ordering:** Implement recorder/trace, then command, then page form. Settle the new public trace, setting and theme contracts before Phase 7's stability freeze. Issues #371 and #372 are related follow-ups, not blockers.
**Scope exclusions:** No impersonation, changed access policy, second implementation of authorization, real view handlers, configuration dump (#371), Resource manage pages (#372), or bulk mode beyond the specified per-view form results. Preserve the design's explicit limits for custom gates, external effects, handler-phase checks, other middleware and URL decorators.
**Success Criteria**:

1. Core, nested, Guardian, manage and Resource traces report ordered checks and provenance, the first deciding step, and the approved outcomes; pending and unevaluated checks remain explicit.
2. Traces run no real handler, leave no default-database writes, and agree with real requests across the approved grid; the existing suite also passes unchanged with recording enabled.
3. The command supports username/primary-key resolution, anonymous users, full-URL path extraction, text/versioned JSON, Django color controls and exit codes 0/1/2 as specified.
4. The Access check card is absent and its parameters ignored by default; when enabled, authorized manage viewers can check another user's per-view outcomes or any path with nested URL context, accessible native disclosure and registry-backed styling.
5. Documentation, settings reference, help anchors and German strings cover the command, card, JSON, default-off exposure and the approved operational limitations.

**Plans:** 10/10 plans complete

Plans:
**Wave 1**
- [x] 06.34-01-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.34-02-PLAN.md
- [x] 06.34-03-PLAN.md

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06.34-04-PLAN.md

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 06.34-05-PLAN.md

**Wave 5** *(blocked on Wave 4 completion)*
- [x] 06.34-06-PLAN.md

**Wave 6** *(blocked on Wave 5 completion)*
- [x] 06.34-07-PLAN.md

**Wave 7** *(blocked on Wave 6 completion)*
- [x] 06.34-08-PLAN.md

**Wave 8** *(blocked on Wave 7 completion)*
- [x] 06.34-09-PLAN.md

**Wave 9** *(blocked on Wave 8 completion)*
- [x] 06.34-10-PLAN.md

### Phase 06.35: Resource manage pages with cv_access parity (#372) (INSERTED)

**Goal:** Developers can inspect standalone and model-nested Resource ViewSets through the existing manage page without implicit Resource reads, and obtain equivalent access diagnostics through the UI and `cv_access`.
**Source:** [Issue #372 — approved GSD handover](https://github.com/jacob-consulting/django-crud-views/issues/372#gsd-handover), approved 2026-11-15; [local design](../superpowers/specs/2026-11-15-resource-manage-page-design.md). Carry approved decisions D-01–D-07 and acceptance criteria into planning without reopening them absent a concrete conflict.
**Requirements:** Extend the existing `ManageView`, automatically register Resource manage routes/actions using existing settings, and preserve developer-group access, ancestor authorization and nested database restrictions. Support standalone Resources and Resources below model-based ViewSets, including Guardian model ancestors without Resource object grants. Opening the built-in page must not invoke the Resource item/list loaders; parent-model and auth-table reads remain legitimate. Show Resource identity, metadata provenance, `resource_permissions`, empty mappings and hierarchy routes using existing cards and data builders. Add the approved `resource` permission label across actor/group/user/overflow rows with theme key `manage:badge-resource` and Bootstrap default `badge bg-info text-dark`. Reuse the opt-in access form and existing identifier contract. Prove UI/`cv_access` parity for matching URL, inspected actor and data state, covering text/JSON/HTML, outcomes, deciding steps, observations, errors and limitations, including new Resource manage URLs. Preserve model/Guardian behavior, command contracts and template extension points; update documentation, German translations, theme inventory and changelog, with migration guidance if a Breaking entry is added.
**Depends on:** Phase 06.33 (#366 structured manage page) and Phase 06.34 (#370 access tracing), both merged upstream.
**Ordering:** Assigned phase 06.35 by the maintainer, following phases 06.33/06.34 and before Phase 7 freezes the affected theme surface.
**Scope exclusions:** Separate Resource manage class, Resource-as-parent support, Resource Guardian integration, S3 browsing/connectivity tools or dependencies, new write capabilities, new identifier conventions, authorization redesign, a new tracing engine, and #371's configuration-dump command.
**Success Criteria:**

1. Standalone and model-nested Resource manage pages and actions work under existing manage modes, developer-group rules, ancestor policy and nested database boundaries; empty mappings do not cause invalid manage permission checks.
2. An authorized default page renders with both Resource loaders configured to fail if invoked; denied requests do not reach Resource loaders or holder diagnostics.
3. Resource identity, declared/default metadata, explicit permissions, empty-state text, hierarchy routes and the approved themed permission badges render accurately in English and German while preserving model/Guardian behavior.
4. Existing default-off access checks support non-object views, object identifiers, missing items and nested coordinates. UI traces match `cv_access --as-json` for the same inputs and fixture state, and command text/HTML communicate equivalent diagnostic facts and limitations.
5. Focused and relevant regression coverage, translated strings, Resource/manage/theme documentation and changelog are complete; fake Resource fixtures require no live S3 access, and broad pytest verification uses multiple workers.

**Plans:** 7/7 plans complete

Plans:
**Wave 1**
- [x] 06.35-01-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.35-02-PLAN.md
- [x] 06.35-03-PLAN.md

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06.35-04-PLAN.md

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 06.35-05-PLAN.md
- [x] 06.35-06-PLAN.md

**Wave 5** *(blocked on Wave 4 completion)*
- [x] 06.35-07-PLAN.md

### Phase 06.36: ViewSet configuration CLI and versioned JSON contract (#371) (INSERTED)

**Goal:** Developers and future JSON consumers can discover registered ViewSets and inspect one ViewSet or view through `cv_manage_view`, using shared manage-page facts and an explicit, versioned Pydantic output contract.
**Source:** [Issue #371 — approved design and GSD handover](https://github.com/jacob-consulting/django-crud-views/issues/371#gsd-handover), approved 2026-11-15. Read the complete issue body; carry D-01–D-09, A-01–A-04 and acceptance items 1–10 into planning without reopening settled decisions absent a concrete conflict.
**Requirements:** None
**Approved contract:** Provide `--list`, targeted ViewSet/optional view selection, `--user`, `--as-json` and generated `--schema`. Support core, Guardian and standalone/model-nested Resource ViewSets. Reuse the configured manage class's builders, preserving their dictionary/list contracts and normal page query costs; narrowly add no-actor permission collection, complete values before display truncation and stable provenance/severity metadata. Validate explicit Pydantic catalogue/inspection envelopes and typed sections before text/JSON rendering. Preserve defaults, holder/effective-actor distinctions, SHOW_USERS visibility, bounded serialization, scoped checks, partial results and exit codes 0/1/2. Command access is independent of browser manage modes and developer membership, while reached database-routing restrictions remain enforced. Catalogue/schema avoid live diagnostic collectors; built-in inspection must not invoke Resource loaders, traces, handlers or dynamic labels. Document compatibility, custom-builder participation, startup/parser boundaries and unsupported values; add German translations, regression/query-cost coverage and changelog guidance, with migration documentation for any Breaking entry.
**Depends on:** Phase 06.35 (#372 Resource manage support) and Phase 06.33 (#366 shared manage builders); preserve Phase 06.34 (#370 `cv_access`) behavior. Plan against the completed #372 source rather than the issue's earlier implementation snapshot.
**Ordering:** Assigned phase 06.36 after 06.35 and before Phase 7's stability freeze; include any affected shared-builder/public contracts in that review.
**Scope exclusions:** Future JSON-consuming skill implementation, bulk full reports, configuration diff tooling, permission redesign, replacement of all manage builders with Pydantic, browser redesign, Resource-as-parent/object grants, S3 integration, new write capabilities, and unrelated CLI changes.
**Success Criteria:**

1. Catalogue discovery loads configured URLconfs, includes model/Guardian/Resource entries even with browser manage disabled, and succeeds when empty; catalogue/schema do not collect holders, counts or full diagnostics.
2. Full and selected-view inspection cover every agreed section and collected default, with complete supported values and stable provenance; selected-view output clearly retains ViewSet-wide permissions, checks and policies.
3. No-actor inspection, username-first actor selection, hidden/shown holders, overflow users, Guardian counts and Resource global grants preserve existing meanings and reached database guards without Resource item/list reads.
4. Complete, partial and failed version-1 results validate against explicit Pydantic models and their generated schema. Unsupported, null, undeclared and unavailable values remain distinct; section failures preserve good data and produce the defined 0/1/2 exit behavior.
5. Text/JSON semantic parity, force-color-safe JSON/schema, English/German output, valid subclass overrides, page contracts and normal query costs have regression coverage. Documentation and translations cover the full approved acceptance list; broad pytest runs use multiple workers.

**Plans:** 8/8 plans complete, including gap closure

**Acceptance:** Complete — canonical verification passed (9/9), all eight plans executed. Actual installed Pydantic2.2.1 contract suite420 plus40 Resource/import/formset checks pass; both schemas accept10/reject15. Four final source/installed normal/recorder suites each15673 passed with one existing skip, installed coverage98.19%. Review4 fixed/0 open; security21/21 closed. Seven runtime combinations remain unexecuted and Nyquist remains conservatively non-compliant for that limitation. See current VERIFICATION, ACCEPTANCE, VALIDATION and REVIEW-DISPOSITION.

Plans:
**Wave 1**
- [x] 06.36-01-PLAN.md — Catalogue tracer and typed core inspection through shared builders

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.36-02-PLAN.md — Complete bounded values, provenance, customization and selected-view scope

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06.36-03-PLAN.md — Actor/holder diagnostics, Guardian counts and static Resource routing coverage

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 06.36-04-PLAN.md — Partial failures, exit precedence and safe text/JSON rendering

**Wave 5** *(blocked on Wave 4 completion)*
- [x] 06.36-05-PLAN.md — Independent generated-schema validation and exact preservation checks
- [x] 06.36-06-PLAN.md — Command/customization documentation, German catalogs and release notes

**Wave 6** *(blocked on Wave 5 completion)*
- [x] 06.36-07-PLAN.md — Dependency-floor, installed-distribution and final regression evidence (floor acceptance closed by plan08)

**Wave 7** *(gap closure after executed plan 07)*
- [x] 06.36-08-PLAN.md — Restore Resource initialization at the Pydantic floor and refresh actual command/schema acceptance

### Phase 06.37: cv_access Pydantic JSON contract validation and schema (#375) (INSERTED)

**Goal:** `cv_access` validates every version-1 trace against explicit internal Pydantic models before printing, in
both text and JSON, and reports a validation failure as one stderr diagnostic with exit 2, never as an outcome.
`cv_access --schema` prints the plain JSON Schema generated from those models, without a target, actor or trace.
Valid output bytes, colors, outcomes, exit codes and the public `AccessTrace`/`AccessStep.to_dict()` API stay unchanged.
**Requirements**: None (scope pinned by issue #375 and CONTEXT D-01–D-14)
**Depends on:** Phase 06.36
**Plans:** 4/4 plans complete

Plans:
**Wave 1**
- [x] 06.37-01-PLAN.md — Strict export models, validation gate before both formatters, exclusive plain `--schema`, German text

**Wave 2** *(parallel)*
- [x] 06.37-02-PLAN.md — Real-trace corpus (all outcomes, nested/Guardian/Resource/manage), manage-page parity, Pydantic 2.2.1 floor run
- [x] 06.37-03-PLAN.md — `## cv_access` schema/compatibility/validation-failure docs, closed vocabularies, CHANGELOG entry

**Wave 3**
- [x] 06.37-04-PLAN.md — Independent schema conformance of real exports and full multicore suite on Django 4.2/5.2/6.0

### Phase 06.39: Immediate-parent permission checks for child links (#380) (INSERTED)

**Goal:** Apply the destination's immediate-parent permission check once when rendering child context buttons
and child card actions. Respect the configured hide-or-disable behavior and preserve Guardian access rules.
**Source:** [Issue #380 and its GSD handover](https://github.com/jacob-consulting/django-crud-views/issues/380#gsd-handover).
Complete this fix before the object navbar (#381).
**Depends on:** Phase 6
**Plans:** 2/2 plans complete

Plans:
**Wave 1**
- [x] 06.39-01-PLAN.md — Permanent child-link regression, bounded core/Guardian gate, policy preservation and measured costs.

**Wave 2**
- [x] 06.39-02-PLAN.md — Consumer guidance, Breaking/migration/navbar handoff and supported-series acceptance evidence.

Both plans complete; independent review, security and canonical verification passed (11/11).

### Phase 06.40: Object navbar: opt-in section navigation (#381) (INSERTED)

**Goal:** A project declares an object navbar once, attaches it to selected owner and descendant views,
and renders the object's identity and active section links with destination permission and state checks.
Keep the feature opt-in and self-contained, preserve context-button behavior, and let the app control templates and placement.
**Source:** [Issue #381 and its GSD handover](https://github.com/jacob-consulting/django-crud-views/issues/381#gsd-handover).
Carry the approved D-01–D-16 decisions and acceptance criteria into execution; implementation proposals remain proposals.
Follow-up D-17 (2026-11-19) adds independent navbar component tags, wrapper composition and documentation.
**Ordering:** Follows the child-link permission fix in 06.39; settle the navbar's stability tier and theme surface before Phase 7 freezes them.
**Requirements**: None
**Approved contract:** D-01–D-16 and AC1–AC9 are mapped in 06.40-COVERAGE.md.
**Depends on:** Phase 06.39
**Plans:** 9/9 plans complete; independent verification 38/38 passed.

Original plans 01–08 converged in four external review cycles and are complete. Plan 09 has an independent
plan check with no blockers and a documented ten-file sizing advisory; D-17 is covered by all three new tasks.

Plans:
**Wave 1**
- [x] 06.40-01-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.40-02-PLAN.md

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06.40-03-PLAN.md
- [x] 06.40-04-PLAN.md

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 06.40-05-PLAN.md

**Wave 5** *(blocked on Wave 4 completion)*
- [x] 06.40-06-PLAN.md

**Wave 6** *(blocked on Wave 5 completion)*
- [x] 06.40-07-PLAN.md
- [x] 06.40-08-PLAN.md

**Wave 7** *(depends on completed plan 08)*
- [x] 06.40-09-PLAN.md

### Phase 06.40.1: ViewSet Navigation: theme class keys and owner-heading layouts (#384) (INSERTED)

**Goal:** Theme authors can style ViewSet Navigation through six existing-registry class keys and use the
owner identity as the page heading through documented context/component recipes, preserving stock defaults,
view actions, accessibility and the existing lazy runtime paths.
**Source:** [Issue #384 and its GSD handover](https://github.com/jacob-consulting/django-crud-views/issues/384#gsd-handover).
**Approved design:** [ViewSet Navigation theme support](../superpowers/specs/2026-11-19-navbar-theme-support-design.md), approved 2026-11-19.
Carry approved D-01–D-07 and acceptance criteria into planning. The issue and design include pinned Tabler
examples as implementation evidence; adapt reusable recipes into upstream documentation.
**Scope:** Downstream findings 36 and 38. Finding 37 (Guardian checker reuse) is a separate issue, not a dependency.
**Requirements**: None
**Approved contract:** Issue #384 D-01–D-07 and its acceptance criteria.
**Depends on:** Phase 06.40
**Ordering:** Complete before Phase 7 inventories/freezes the new navbar class keys and owner-heading theme contract.
**Plans:** 2/2 plans complete in 2 waves

**Wave 1**
- [x] 06.40.1-01-PLAN.md

**Wave 2** *(depends on plan 01)*
- [x] 06.40.1-02-PLAN.md

### Phase 06.41: Current-page bulk selection and action forms for table and card views (#387) (INSERTED)

**Goal:** A developer opts a table or card view into current-page selection and lists the registered action
views it offers in the same ViewSet. Each destination is an ordinary action form view that owns admission,
scoped resolution of the submitted IDs, eligibility, confirmation and execution.
**Source:** [Issue #387 and its GSD handover](https://github.com/jacob-consulting/django-crud-views/issues/387#gsd-handover),
including [the code-examples comment](https://github.com/jacob-consulting/django-crud-views/issues/387#issuecomment-7015125582)
(sections 6 and 7: application examples, draft package implementation, templates, script and system checks).
Both are captured in `06.41-ISSUE-387.md` in the phase directory.
**Approved design:** [Simple bulk selection and action form views](../superpowers/specs/2026-11-18-simple-bulk-actions-design.md),
behavior reviewed and revised 2026-11-19.
Carry approved D-01–D-10 and the acceptance criteria into planning. Public API names, return navigation, the
no-JavaScript controls and the code sketches in the comment remain proposals for planning.
**Scope:** `crud_views` core, one `crud_views_guardian` system check, a Bootstrap example app and the reference guide.
Starts from the list, card and custom-form views on `main`; the phase 06.38 implementation (#378) stays off `main`.
**Requirements**: None; the approved issue contract supplies phase acceptance criteria.
**Depends on:** Phase 06.40
**Ordering:** Complete before Phase 7 inventories/freezes the bulk classes, attributes, POST field names and class keys.
**Plans:** 14/14 plans complete; native Cancel gap closed and human UAT passed

Plans:
**Wave 1**
- [x] 06.41-01-PLAN.md — Tracer: table selection through review and confirmation to execution; selection mistakes return to the source (wave 1)

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.41-02-PLAN.md — Confirmation outcomes (skip, mixed, input form, all blocked) and execution guarantees (wave 2)
- [x] 06.41-03-PLAN.md — Register the `bulk` label-mode location with its floor (wave 2)
- [x] 06.41-04-PLAN.md — Toolbar script `bulk.js` with its unit test and script inventories (wave 2)

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06.41-05-PLAN.md — Key types, default database, parent and tenant scope, admission order (wave 3)
- [x] 06.41-06-PLAN.md — Register the seven `bulk:*` class keys (wave 3)

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 06.41-07-PLAN.md — Source rendering: toolbar with label modes and card selection (wave 4)

**Wave 5** *(blocked on Wave 4 completion)*
- [x] 06.41-08-PLAN.md — Return navigation after cancel, warning, plain GET and success (wave 5)

**Wave 6** *(blocked on Wave 5 completion)*
- [x] 06.41-09-PLAN.md — System checks, Guardian warning and German catalogs (wave 6)

**Wave 7** *(blocked on Wave 6 completion)*
- [x] 06.41-10-PLAN.md — Reference guide, stability listing, cross-links and changelog (wave 7)
- [x] 06.41-11-PLAN.md — Bootstrap example app `bulk_selection` with table and card selection and three bulk actions (wave 7)

**Wave 8** *(blocked on Wave 7 completion)*
- [x] 06.41-12-PLAN.md — Example registered in the project: feature entry, inventories, developer account, German catalog (wave 8)

**Wave 9** *(blocked on Wave 8 completion)*
- [x] 06.41-13-PLAN.md — Guide and example synchronized; full gates on Django 4.2, 5.2 and 6.0 (wave 9)

**UAT gap closure**
- [x] 06.41-14-PLAN.md — Enable existing native Cancel link opt-in in the example, document it and retest without JavaScript (G-06.41-1)

### Phase 06.42: Theme-registered data-attribute prefix for templates and object-detail tabs (#391) (INSERTED)

**Goal:** A theme registers its UI library's data-attribute prefix once, removing the need for four template
overrides and a separate object-detail tabs script while preserving stock Bootstrap rendering and the proven tabs lifecycle.
**Source:** [Issue #391 and its approved GSD handover](https://github.com/jacob-consulting/django-crud-views/issues/391#gsd-handover), approved 2026-11-21.
**Requirements:** None
**Phase-local decisions:** Issue #391 D-01, D-02, D-03, D-04, D-05, D-06; all verified. These are not global REQUIREMENTS.md IDs.
**Scope:** CoreUI upstream findings U1 and U2 only: actions-menu toggle, language selector, vertical object-detail
tabs, accordion groups, and the trigger selector in `tabs.js`.
**Approved contract:**
- Add `register_data_prefix(prefix: str)` to `crud_views.lib`, called from a theme's `AppConfig.ready()`;
  default `bs`, last registration wins, validate `^[a-z][a-z0-9]*(-[a-z0-9]+)*$` at call time.
- Add `{% cv_data_prefix %}` to the `crud_views` tag library and use it for the four templates' data attributes.
- Expose the prefix through `#cv-config`; resolve it at each tabs init/dispose call, falling back to `bs`.
  Preserve marked-root/nested-tablist boundaries, repeat safety, modal lifecycle, adapter failure behavior and no show/focus.
- Preserve default rendering and existing Python/golden/JS tests; add CoreUI template/config/selector coverage
  and invalid-prefix tests. Update theme, buttons, action-menu and layout-pack documentation plus `CHANGELOG.md` (`### Added`).
**Out of scope:** Host-app markup, dropdown adapters (U3), adapter namespace changes (U4), CSS properties (U5),
crispy-bootstrap5 (U6), `register_theme()` (U8), new Django settings, and downstream cleanup. This is nonbreaking.
**Builder decisions:** Module placement, validation exception type, exact config attribute name and test layout.
**Depends on:** Phase 06.17 (existing object-detail tab adapter/lifecycle contract).
**Ordering:** Complete before Phase 7 freezes the prefix registration, template tag and JavaScript configuration contract.
**Plans:** 3/3 plans complete

Plans:
**Wave 1**
- [x] 06.42-01-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.42-02-PLAN.md

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06.42-03-PLAN.md

### Phase 06.43: Breadcrumb class keys and accessible table sort state (#393) (INSERTED)

**Goal:** Themes can style breadcrumbs through the existing class registry, and the stock table header exposes effective ordering through matching sort icons and `aria-sort`, including default ordering and prefixed tables.
**Source:** [Issue #393](https://github.com/jacob-consulting/django-crud-views/issues/393), approved `gsd-handover` decisions D-01–D-04 (2026-11-21).
**Requirements:** None
**Approved decisions:** D-01–D-04 from issue #393.
**Depends on:** Phase 06.40.1 (existing class-registry pattern). No dependency on phase 06.41/06.42 work outside this checkout.
**Ordering:** Complete before Phase 7 freezes the theme surface; include the three breadcrumb class keys and effective table sort-state behavior in that inventory.
**Scope:** Template and registry changes through existing mechanisms, regression tests, reference documentation, and CHANGELOG. No new API, setting, or rendering path. Downstream theme cleanup is a release note, not upstream implementation scope.
**Success Criteria**:
1. `breadcrumb:list`, `breadcrumb:item`, and `breadcrumb:item-active` use the existing registry precedence and empty-value behavior, with defaults `breadcrumb`, `breadcrumb-item`, and `active`. Default breadcrumb output remains byte-identical; `aria-current="page"` remains independent of styling. Theme and project overrides reach the correct elements, with the active key applied only to the last item.
2. Orderable table headers derive both icons and `aria-sort` from `column.is_ordered` and `column.order_by_alias.is_descending`: ascending, descending, or none. Non-orderable columns retain no sort attribute or icon. Tests cover URL ordering in both directions, default ordering, prefixed tables, and unsorted/non-orderable columns.
3. Button/theme/breadcrumb references document the keys, table documentation explains effective ordering, and CHANGELOG records Added/Changed/Fixed entries. The default-order icon is an accepted nonbreaking visible change; `docs/migrating-1.0.md` stays untouched.
4. Breadcrumb content/links and nav label, card sorting, pagination, CSS-property work, and downstream theme implementation remain outside scope.
**Plans:** 2/2 plans complete in 2 waves; approved D-01–D-04 covered.

Plans:
**Wave 1**
- [x] 06.43-01-PLAN.md — Breadcrumb registry keys, byte-preserving rendering, override coverage and reference inventories (wave 1).

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.43-02-PLAN.md — Effective table sort indicators, real ordering matrix, nonbreaking release guidance and combined final verification (wave 2; depends on 06.43-01).

### Phase 06.44: CSS tokens for manage pages and formsets with Bootstrap fallbacks (#394) (INSERTED)

**Goal:** Give theme authors six documented `--cv-*` CSS tokens for manage pages and formsets, with Bootstrap and existing hard-coded fallbacks that preserve stock rendering and nested colour modes.
**Source:** [Issue #394](https://github.com/jacob-consulting/django-crud-views/issues/394), approved U5 handover D-01–D-04; snapshot in `06.44-ISSUE-394.md`.
**Requirements**: None assigned; use the approved issue acceptance criteria.
**Depends on:** Phase 06.40.1
**Ordering:** Complete before Phase 7 inventories and freezes the public theme surface.
**Scope:** Read the six tokens without declaring them; replace the compact-row gutter declaration with `gx-3`; preserve and document the Bootstrap help-button contrast rule; add CSS contract checks, rendering verification, theme/formset/manage documentation and non-breaking changelog entries. No new Python API/settings, class keys, extra tokens, other CSS files or extensions U12 work; the compact layout's `css_class` change is explicitly included by D-03.
**Acceptance:** Enforce the six approved fallback chains and documented token list; permit only the existing help-button `--bs-btn-color` declaration; verify unchanged stock light/nested-dark computed styles and passing formset/manage tests and goldens apart from `gx-3`; document theme-root mappings and nested-mode behavior.
**Plans:** 2/2 plans complete

Plans:
**Wave 1**
- [x] 06.44-01-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.44-02-PLAN.md

### Phase 06.45: Theme-registered JS namespace and tooltip placements (#398) (INSERTED)

**Goal:** A theme registers its JavaScript namespace and per-location tooltip placements in `AppConfig.ready()` and can remove its adapter script, while stock Bootstrap behavior stays unchanged.
**Source:** [Issue #398](https://github.com/jacob-consulting/django-crud-views/issues/398), approved U4 handover D-01–D-05; snapshot in `06.45-ISSUE-398.md`.
**Requirements**: None assigned; use the approved issue acceptance criteria.
**Depends on:** Phase 06.42 (theme data-prefix registration and browser configuration).
**Ordering:** Inserted after Phase 06.44; complete before Phase 7 inventories and freezes the public theme surface.
**Scope:** Add `register_js_namespace()` and `register_tooltip_placements()` with atomic validation and last-valid-call replacement; emit both values in `#cv-config`; resolve the namespace and tooltip placements at call time. Explicit trigger placement wins using the registered data prefix. Preserve missing-config defaults, malformed-JSON fallback, existing adapter overrides, transition guards and hide/dispose behavior. No dropdown adapter, theme-registration helper, new Django setting, host-app tooltip ownership or downstream implementation.
**Acceptance:** Cover both registration contracts and rendered configuration in Python; verify late config, namespace fallback, registered/unregistered locations and explicit `bs`/`coreui` placement precedence in JavaScript. Existing Python, golden and JS tests pass. Update theme/JavaScript references and CHANGELOG Added; stock behavior remains unchanged and no migration entry is needed.
**Plans:** 2/2 plans complete

Plans:
**Wave 1**
- [x] 06.45-01-PLAN.md — Register namespace/placements through rendered config and preserve adapter behavior (wave 1).

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.45-02-PLAN.md — Publish executable adoption guidance and run final acceptance (wave 2; depends on 06.45-01).

### Phase 06.46: Bulk toolbar: show only actions the viewer can enter (#399) (INSERTED)

**Goal**: Offer only bulk actions whose destination entry gates admit the viewer, consistently across table and card selection controls, without per-row permission work or changes to submission authorization.
**Source**: [Issue #399](https://github.com/jacob-consulting/django-crud-views/issues/399), approved `gsd-handover` D-01–D-06; amends #387 D-03 and D-19 from Phase 06.41.
**Depends on**: Phase 06.41
**Requirements**: No formal IDs assigned; approved issue #399 acceptance and D-01–D-06 verified.
**Scope**: Check each destination's `cv_has_access(user, None)` before its rendering state hook; reuse or share the existing non-object destination gate. Cache one private effective action list per request for every selection consumer while preserving the configured class tuple and system checks. Add no public setting, attribute or opt-out. C11 danger variants and downstream demo implementation are out of scope.
**Success Criteria**:

1. Table and card pages retain permitted actions in configured order, hide denied or disabled actions entirely, honor custom `cv_has_access`, and pass the parent object to nested state hooks.
2. With no offered action, output is byte-identical to `cv_bulk_actions = ()`: no toolbar, selection column or card checkboxes. Empty pages retain a toolbar when at least one action is offered.
3. Each configured action incurs one access call and at most one state-hook call per request. Rendering never scans rows or calls `cv_bulk_has_permission`, `cv_bulk_check` or Guardian object-permission checks. Top-level query counts stay equal; planning records measured nested counts that do not grow with rows or actions.
4. Admission, scope, review and execution coverage continues to pass, including ordinary denial for a direct POST and unchanged all-blocked review behavior.
5. Bulk and Guardian references explain visibility, custom gate alignment and submission limits; amend the unreleased #387 changelog entry, with no migration entry. Annotate the superseded Phase 06.41 decisions during implementation.

**Plans**: 2/2 plans complete

Plans:
**Wave 1**
- [x] 06.46-01-PLAN.md

**Wave 2**
- [x] 06.46-02-PLAN.md

### Phase 06.47: Semantic variants for bulk toolbar buttons (#400) (INSERTED)

**Goal:** Let themes style bulk toolbar buttons by the destination's existing semantic variant, while preserving byte-identical stock Bootstrap toolbar markup.
**Source:** [Issue #400](https://github.com/jacob-consulting/django-crud-views/issues/400), approved C11 handover D-01–D-05; snapshot in `06.47-ISSUE-400.md`.
**Requirements**: None assigned; use the approved issue acceptance criteria.
**Depends on:** Phase 06.41 (bulk selection and action forms).
**Ordering:** Explicitly assigned 06.47 by the maintainer; inserted after Phase 06.45 in this checkout, before Phase 7 freezes the theme surface. Issue #399 is independent, but both touch `BulkSelectionMixin.cv_bulk_buttons` and need integration review if developed concurrently.
**Scope:** Amend only the variant and toolbar-leaf portions of 06.41 D-19/D-29. Add `bulk:primary`, `bulk:secondary`, `bulk:tertiary`, and `bulk:danger`, all defaulting to `btn btn-primary`; select from the destination's `cv_action_variant` (inherited default `secondary`). Add the dedicated `crud_views/tags/button/bulk.html` native-submit leaf and bulk mode-key support. Reuse `form:hidden-label`, `form:icon-host`, and the existing form tooltip location. Keep the form leaf, `FORM_LEAF_KEYS`, action leaf, review Confirm, all-blocked Cancel, icon/label contracts, and E209 unchanged; no per-action maps or new variant attribute. Data-building helper and exact leaf contract documentation remain implementation choices.
**Acceptance:** Existing bulk source tests/goldens pass unchanged. Verify all four variant overrides on table and card sources, inherited secondary, icon-mode precedence, isolation from `form:submit` overrides, continued `form:hidden-label` overrides, and W362 acceptance of valid bulk mode keys while rejecting unknown keys. Update key inventories/counts, stability leaf inventory, bulk/button/theme references, the unreleased #387 changelog entry, and the bulk delete example's danger variant. Document that bulk buttons no longer follow `form:submit` overrides. No migration entry for this unreleased feature; downstream theme/demo changes and #399 toolbar selection behavior are outside this phase.
**Plans:** 3/3 plans complete

Plans:
**Wave 1**
- [x] 06.47-01-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.47-02-PLAN.md

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06.47-03-PLAN.md

### Phase 06.48: Link access check as a private function; narrow obj in cv_has_access and cv_action_enabled (#407) (INSERTED)

**Goal:** Decide link and button visibility through one private link check (parent gates, own permission, state) and fix the meaning of `obj` in `cv_has_access` and `cv_action_enabled` before both hooks are frozen for 1.0.
**Source:** [Issue #407](https://github.com/jacob-consulting/django-crud-views/issues/407), stage 1 of the approved concept `superpowers/specs/2026-11-23-link-access-check-design.md` at commit `dbf1e6c4`: settled decisions in section 12.1 (D-01–D-24), stage scope in 12.2, open planner questions in 12.5, reviewer brief in 13, amended for stage 1 by section 12.6 (D-25–D-36, decided 2026-11-23 on branch `gsd/phase-06.48`). The concept document applies where it differs from the issue.
**Requirements**: None assigned; use the issue acceptance criteria.
**Depends on:** Phase 6
**Ordering:** Explicitly assigned 06.48 by the maintainer; before the 1.0 freeze of both hooks. Stage 2 (#385, shared Guardian checker) and stages 3 to 5 are out of scope.
**Plans:** 9/9 plans complete

Plans:
**Wave 1**
- [x] 06.48-01-PLAN.md — Baseline on the unchanged tree: characterization matrix of every affected control, cost record

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.48-02-PLAN.md — Tracer: the private link check, the per-target seam, navbar child item and nested Guardian list-page create

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06.48-03-PLAN.md — Unit tests of the check: signature, ancestor list, order, actor rule, action object, nested Guardian create

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 06.48-04-PLAN.md — Child context button and card child action through the check; child-link adapter removed; private surface recorded

**Wave 5** *(blocked on Wave 4 completion)*
- [x] 06.48-05-PLAN.md — Context buttons and actions by view key: narrowed arguments; only a nested Guardian create takes the check (D-31)

**Wave 6** *(blocked on Wave 5 completion)*
- [x] 06.48-06-PLAN.md — Parent button, sibling button, non-child card action, permission filter: same rule; same state object for link and request

**Wave 7** *(blocked on Wave 6 completion)*
- [x] 06.48-07-PLAN.md — `cv_has_access` on a nested Guardian create fails closed; D-25 test rewrites; no call site passes a parent

**Wave 8** *(blocked on Wave 7 completion)*
- [x] 06.48-08-PLAN.md — Breaking entry, migration note, five reference pages, doc pins

**Wave 9** *(blocked on Wave 8 completion)*
- [x] 06.48-09-PLAN.md — Navbar and FAQ passages, reference pins, before-and-after costs, private surface, phase gate

**Cross-cutting constraints:** <!-- gsd:generated -->
- Every cell of the characterization matrix, every gate event of tests/test1/test_ancestor_costs.py and every query total of tests/test1/test_navbar_costs.py is unchanged; the golden files are byte-identical.

### Phase 06.49: Reuse Guardian object grants across navigation checks (#385) (INSERTED)

**Goal:** Reuse loaded Guardian object grants across checks for the same user and object, while each destination still evaluates its own permission and action-state rules.
**Source:** [Issue #385](https://github.com/jacob-consulting/django-crud-views/issues/385), stage 2 of the approved concept `superpowers/specs/2026-11-23-link-access-check-design.md` at commit `4b65990f`: settled decisions in section 12.1, stage scope in 12.3, and post-stage-1 amendments in 12.7 (F-01–F-08, D-37 and D-38). Issue snapshot: `06.49-ISSUE-385.md`. The concept applies where it differs from the issue; settled decisions are not reopened.
**Requirements**: None assigned; use the approved issue handover and concept acceptance constraints.
**Depends on:** Phase 06.48
**Ordering:** Assigned 06.49 after shipped stage 1 (#407, PR #409), before Phase 7. Stage 2 is conceptually independent of stage 1; this dependency records execution order. The maintainer's 2026-11-24 decision supersedes the earlier post-1.0 deferral.
**Scope:** One small helper in `crud_views_guardian` keeps an `ObjectPermissionChecker` on the user object and replaces the four construction sites and view-local ancestor checker. Share grants only, never access decisions. D-37 permits repeated checks in one request to reuse its loaded grants; grant changes take effect on the next request, including the documented workflow-refusal reload exception. Document the lifetime of a user object retained beyond a request.
**Acceptance:** Preserve actor-specific access decisions except D-37, destination-specific permission/state checks, request isolation, and access-trace output. Carry F-01–F-08 into planning, including the anonymous-user test, checker-lifetime tests, affected query pins and documentation. D-38 requires a pinned before/after cost for a Guardian list page with row actions. No Breaking entry is expected; report any discovered need before proceeding.
**Out of scope:** Django or cross-request caches, cached decisions, `prefetch_perms`, link-check redesign, and stages 3–5/top-level navigation.
**Plans:** 5/5 plans complete

Plans:
**Wave 1**
- [x] 06.49-01-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.49-02-PLAN.md

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06.49-03-PLAN.md

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 06.49-04-PLAN.md

**Wave 5** *(blocked on Wave 4 completion)*
- [x] 06.49-05-PLAN.md

### Phase 06.50: Move remaining link consumers to the shared link check - stage 3a (#412) (INSERTED)

**Goal:** Route every in-scope link consumer through the shared private check, with permission before state and known ancestors aligned to the actual target, while preserving the Guardian exceptions reserved for stage 3b.
**Source:** [Issue #412](https://github.com/jacob-consulting/django-crud-views/issues/412), stage 3a of `superpowers/specs/2026-11-23-link-access-check-design.md`: section 12.8 at commit `ba1465c8d9361ca08d6d97c9a4ddb47fa83082c9`, settled decisions D-39–D-44, D-52 and D-55. Full issue snapshot: `06.50-ISSUE-412.md`.
**Requirements**: None assigned; use the approved issue acceptance criteria and stage-3a concept decisions.
**Depends on:** Phase 06.49
**Ordering:** Assigned 06.50 after stage 2 (#385), before Phase 7 and the 1.0.0 freeze. Stage 3a (#412), stage 3b (#413) and stage 3c (#414) run in that order and together supersede #411. Code baseline: `feature/link-access-check-design` at `e444bbfc`; the implementation PR targets that branch. D-39 closes the stage issues when that branch merges to `main`.
**Scope:** Context, parent, sibling and child buttons; actions by view key; card own/child actions; navbar owner/child items; the permission-only `cv_context_has_permission` filter; core Cancel; and the bulk toolbar. Add one private ancestor-alignment helper, remove `_page_action_object` and the migrated second branches, and retain the ancestor seam and state adapters needed by stage 3b. Pass a rendering view only when it belongs to the target's own ViewSet. Cancel alone resolves its immediate parent through the existing hook; other consumers use known guard state and the child link's own row/object without fetching ancestors.
**Acceptance:** Carry all nine issue criteria into planning: permission-before-state at each migrated site, permission-only filter behavior, two- and three-level parent gates, correctly aligned cross-ViewSet ancestors, missing-guard-state and Cancel-hook behavior, same-ViewSet rendering arguments, the enumerated eight behavior changes and retained Guardian exceptions, and unchanged request-gate/ancestor/access-trace expectations. Pin before/after gate calls and permission queries separately, explain every changed stage-1 matrix/golden cell, and list remaining production `cv_has_access`/`cv_action_enabled` calls with reasons. Publish one `### Breaking` entry, matching `docs/migrating-1.0.md` guidance and affected reference updates.
**Out of scope:** Stage-3b Guardian exception removal, stage-3c public API/documentation, request-gate responses/trace, breadcrumb/site menu, prefetch or cache changes, table link columns, DataPanel/DataView and other off-page components. New exceptions, skipped gates, ancestor fetches or request-response changes require a maintainer decision.
**Plans:** 9/9 plans complete; independent review resolved and verification passed (34/34 must-haves, nine acceptance criteria)

Plans:
**Wave 1**
- [x] 06.50-01-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.50-02-PLAN.md
- [x] 06.50-03-PLAN.md

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06.50-04-PLAN.md

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 06.50-05-PLAN.md

**Wave 5** *(blocked on Wave 4 completion)*
- [x] 06.50-06-PLAN.md

**Wave 6** *(blocked on Wave 5 completion)*
- [x] 06.50-09-PLAN.md

**Wave 7** *(blocked on Wave 6 completion)*
- [x] 06.50-07-PLAN.md

**Wave 8** *(blocked on Wave 7 completion)*
- [x] 06.50-08-PLAN.md

### Phase 06.51: Remove retained Guardian link exceptions - stage 3b (#413) (INSERTED)

**Goal:** Remove the retained Guardian link exceptions so nested links and Cancel honor the declared parent and known higher-ancestor gates, while preserving request authorization and the documented parent-only limitation.
**Source:** [Issue #413](https://github.com/jacob-consulting/django-crud-views/issues/413), stage 3b of `superpowers/specs/2026-11-23-link-access-check-design.md`: section 12.8 at commit `55dce6f6`, settled decisions D-45–D-52, with D-39–D-44 and D-55 carried forward from stage 3a. Full issue snapshot: `06.51-ISSUE-413.md`. The concept applies where it differs from the issue; settled decisions are not reopened.
**Requirements**: None assigned; use the approved issue acceptance criteria and concept constraints.
**Depends on:** Phase 06.50
**Ordering:** Assigned 06.51 after completed stage 3a (#412), before stage 3c (#414), Phase 7 and the 1.0.0 freeze. Code baseline: `feature/link-access-check-design` at `350adaae`; the implementation PR targets that branch. Stage 3a landed there as direct commits. D-39 closes the stage issues when that branch merges to `main`.
**Scope:** Show nested Guardian create links wherever the route's parent is known and all gates pass; require a signed-in, active actor for every nested Guardian link before the create hook; enforce declared parent gates for queryset-only compositions; remove the key-based button rewrite; and move nested Guardian Cancel to the shared check with known higher ancestors. Preserve the parent-only non-create Cancel branch without `cv_has_access`, add its higher-ancestor gates, and document the ordinary-link child-permission limitation. Bulk return redirects follow the changed Cancel eligibility without changing origin/fallback/success priority.
**Commit constraints:** D-45 and D-50 land together; D-46 lands with or before D-45; D-49 lands with or before the D-48 Cancel move; state adapters are removed only after Cancel's last caller moves. Keep D-40 rendering-view identity, D-41 ancestor alignment and D-42 Cancel parent-hook behavior.
**Acceptance:** Carry all eight issue criteria into planning, including real-page and unchanged-request pairs, actor and override cases, colliding button keys, three-level nesting, Cancel actor/argument/configuration behavior, and direct nested-create `cv_has_access` denial. Explain every changed matrix cell by decision, preserve the original stage-3a cost receipt, list rewritten tests and removed/kept helpers with reasons, and update query-count pins. Extend the existing `Link access hooks` Breaking entry together with `docs/migrating-1.0.md` and `docs/reference/guardian.md`; remove descriptions of exceptions this stage ends.
**Out of scope:** Request gates, authorization responses and traces; Guardian list filtering; top-level Guardian link rules; the stage-3c public function; and stage 3a's other exclusions. No new exception or request-response change without a maintainer decision. Planner discretion is limited to commit order within the constraints, placement of actor/composition checks, test selection and query-count pins.
**Plans:** 7/7 plans complete; independent verification passed (28/28 must-haves, all eight acceptance criteria)

Plans:
**Wave 1**
- [x] 06.51-01-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.51-02-PLAN.md

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06.51-03-PLAN.md

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 06.51-04-PLAN.md

**Wave 5** *(blocked on Wave 4 completion)*
- [x] 06.51-05-PLAN.md
- [x] 06.51-06-PLAN.md

**Wave 6** *(blocked on Wave 5 completion)*
- [x] 06.51-07-PLAN.md

### Phase 06.52: Publish check_link_access as the documented way to decide a link - stage 3c (#414) (INSERTED)

**Goal:** Publish a stable, documented `check_link_access` function that validates direct caller inputs and delegates to the existing private link check, without changing package rendering or request behavior.
**Source:** [Issue #414](https://github.com/jacob-consulting/django-crud-views/issues/414), stage 3c of `superpowers/specs/2026-11-23-link-access-check-design.md`: section 12.8 at commit `55dce6f6`, settled decisions D-53 and D-54, with D-01–D-52 and D-55 carried forward subject to the concept's amendments. Full issue snapshot: `06.52-ISSUE-414.md`. The concept applies where it differs from the issue; settled decisions are not reopened.
**Requirements**: None assigned; use the approved issue acceptance criteria and concept constraints.
**Depends on:** Phase 06.51
**Ordering:** Assigned 06.52 after completed stage 3b (#413), before Phase 7 and the 1.0.0 freeze. Code baseline: `feature/link-access-check-design` at `1d538046`, including stage 3a's direct commits and merged stage 3b PR #415. The implementation PR targets that branch. Stages 3a, 3b and 3c together supersede #411; D-39 closes the stage issues when the feature branch merges to `main`.
**Scope:** Expose a standalone function taking the target view class, user, own object and known ancestors, nearest first and aligned with the target's declared ancestry. Return allowed, denied by permission or denied by state. Pass no rendering view (`None` to `cv_create_has_access`); retain the private permission-only function and existing package consumers. Validate all inputs before any decision and raise `ImproperlyConfigured` with a function-name prefix for all six D-54 mismatch cases. Count every ancestor slot, including `None`; allow short lists and unknown higher levels without shifting them. Accept concrete-model-compatible proxy, multi-table and polymorphic instances, and Resource instances for Resource targets.
**Documentation:** Document the import path, three results, gate order, state-hook inputs, exceptions and three executable examples. Explain missing-immediate-parent denial, unchecked unknown higher ancestors, no object loading or membership/request authorization, the absence of a public ancestor accessor, Guardian actor rules, rendering-view differences and the D-51 parent-only limitation. Add the stable API inventory entry, update stage 3b migration pointers and their tests, and remove stale claims that no public checker exists. Record the change under `### Added` in the changelog.
**Acceptance:** Carry all nine issue criteria into planning: direct-input results for core and Guardian targets; all six validation failures including holes and trailing `None`; accepted proxy/multi-table/polymorphic/Resource instances; no target or ancestor model-table queries for the specified cases; nested Guardian create actor/parent admission before the hook, with `None` rendering view; corrected documentation and stability inventory; three runnable examples; strict MkDocs; and unchanged golden files, matrix cells and pinned query counts from stage 3b.
**Out of scope:** Changes to rendered links, request authorization or the private function; a rendering-view argument, resolved-ancestor accessor, full-hierarchy flag, permission-only public function or new exception class; automatic adoption by table columns, DataPanel/DataView or other off-page components; breadcrumbs and site menus. CONTEXT.md P52-01–P52-08 settle the selected module, argument convention, regular enum and false-denial boolean behavior, missing-ViewSet error and unsaved-own-object acceptance. Remaining discretion is bounded to enum values, annotations, validation organization, precise prefixed wording, tests and reference placement.
**Plans:** 3/3 plans complete

Plans:
**Wave 1** *(complete)*
- [x] 06.52-01-PLAN.md — Public enum/wrapper tracer and complete caller validation (wave 1)

**Wave 2** *(complete)*
- [x] 06.52-02-PLAN.md — Direct core/Guardian outcomes, aligned ancestry and no-domain-loading guarantees (wave 2)

**Wave 3** *(complete)*
- [x] 06.52-03-PLAN.md — Stable reference, executable examples, migration pointers, additive release note and final combined gates (wave 3)

### Phase 06.53: Fix Guardian create parent resolution for proxies and reject unregistered link targets (#418) (INSERTED)

**Goal:** Make Guardian create links check the supplied parent row consistently across compatible concrete/proxy representations, and make the public link checker reject classes that are not registered destinations.
**Source:** [Issue #418](https://github.com/jacob-consulting/django-crud-views/issues/418), with settled maintainer decisions and all six acceptance criteria preserved in `06.53-ISSUE-418.md`.
**Requirements**: None assigned; use the approved issue acceptance criteria.
**Depends on:** Phase 06.52
**Ordering:** Follows stage 3b (#413, Phase 06.51) and stage 3c (#414, Phase 06.52). Target the fix PR at `feature/link-access-check-design`, reviewed at `8abd1e8b`, and land both fixes before that branch merges into `main`. Complete before Phase 7 freezes the public surface. The next story on `main` is stage 4, permission-aware breadcrumbs.
**Scope:** In the default Guardian `cv_create_has_access` parent resolver, give a supplied concrete-model-compatible parent priority, including concrete and compatible proxy instances. Retain the single-FK child fallback only when the input fits solely as a child, and apply the same compatibility check to the resolved parent. When a Folder fits both roles, check that Folder; callers who mean its containing folder pass `folder.parent`. Keep explicit many-to-many parents valid and retain denial for ambiguous many-to-many children, missing parents and unrelated objects. At the public entry point, require exact class identity in `viewset.get_all_views().values()` after class/missing-ViewSet validation and before delegation; inherited attributes or `_registered_key` fallback do not establish membership.
**Preservation:** Keep actor, ancestor, permission and state order, rendering-view arguments, provider/content-type behavior and same-row substitution with the request-resolved instance. Already supplied parents require zero ancestor-row lookups. Keep package renderers' private path, URL routing and request authorization unchanged; project hooks may still deny after the declared gates pass.
**Documentation:** Update the Guardian and public link-access references, put the overlap example and `folder.parent` migration advice beside the existing pre-1.0 link-hook guidance, and record both corrections in the unreleased changelog. Any new Breaking entry must also update `docs/migrating-1.0.md`.
**Acceptance:** Carry all six issue criteria into planning: real stock Guardian concrete/proxy parent parity with provider `none` through both public function and default hook; uncached self-referential parent identity and zero Folder SELECTs, including an override delegating to `super()`; single-FK fallback and existing parent/denial cases; registered base/subclass/custom-key acceptance, unregistered inherited subclass rejection before permission/state hooks, and preserved list-to-card alias; reference/migration/changelog updates; affected public-link, Guardian parent/create and consumer tests followed by the full suite with multiple pytest workers, preserving request-authorization and query-count regressions.
**Out of scope:** The separate receipt line-ending test and stage 4 breadcrumbs. Product and compatibility decisions are settled in the issue.
**Plans:** 3/3 plans complete

Plans:
**Wave 1**
- [x] 06.53-01-PLAN.md — Guardian supplied-parent normalization, cold self-FK identity and preserved fallback/denials (wave 1)
- [x] 06.53-02-PLAN.md — Exact registered public target identity, accepted subclasses/custom keys and card alias (wave 1)

**Wave 2** *(execution and independent verification complete)*
- [x] 06.53-03-PLAN.md — Reference/migration/changelog corrections and final affected, authorization/cost and full multicore gates (wave 2)

### Phase 06.54: Make generated breadcrumb links respect target access - stage 4 (#419) (INSERTED)

**Goal:** Make generated breadcrumb destinations respect their target's permission and state checks, retaining denied labels as plain text and reusing request-resolved ancestors without extra ancestor-row reads.
**Source:** [Issue #419](https://github.com/jacob-consulting/django-crud-views/issues/419), stage 4 of `superpowers/specs/2026-11-23-link-access-check-design.md`; the six fixed decisions and all five acceptance criteria are preserved in `06.54-ISSUE-419.md`.
**Requirements**: None assigned; use the approved issue acceptance criteria.
**Depends on:** Phase 06.53
**Ordering:** Start implementation on `main` after stages 1–3 and the #418 fixes have landed there. Completion of Phase 06.53 on the feature branch alone does not satisfy this prerequisite. Complete before Phase 7 freezes the theme surface.
**Scope:** Check generated container and object destinations independently in the breadcrumb builder at the current ViewSet and each ancestor, resolving the exact registered target while preserving list/card routing and `cv_breadcrumb_key_object`. Permission or state denial produces a title-only `BreadcrumbItem` with `url_name=None` and resolved `url=None`; allowed items retain late URL resolution. Pass project prefixes through unchanged. Skip the active item's check and preserve its existing URL data; the stock template still renders only that final item with `aria-current="page"`.
**Checks and ancestor reuse:** Use the navbar's private full check with the request user, the target's own object or `None` for a collection, and that target's ancestors nearest first. Pass the real rendering view only for a target on its own ViewSet. Preserve gate order, Guardian grant reuse and error propagation. Reuse guard-resolved ancestors for both labels and checks. Without guard state, retain one parent-scoped lookup per required ancestor label and feed those same instances to the checker; preserve mismatched-chain 404s and per-view breadcrumb memoization. Add no ancestor lookup solely for checking and no decision cache.
**Documentation:** Update the breadcrumb, link-access and Guardian references, the documentation test that excludes breadcrumbs, and the unreleased changelog. Any new Breaking entry must also update `docs/migrating-1.0.md`.
**Acceptance:** Carry all five issue criteria into planning: a real Library edit request with allowed Home/Books neighbors, denied Book detail rendered as text and only Edit active, plus permission denial before the state hook; absent denied URLs in both built and resolved items, preserved prefixes/active self URLs/missing targets/custom object keys/card-only containers; nested object and collection target inputs with higher-ancestor Guardian denial; zero extra ancestor-row reads on a guarded Publisher → Book → BookNote detail request, separately measured from permission/hook costs, with direct-builder scoped reads, mismatched-chain 404 and memoized repeat preserved; updated references/changelog and focused regressions followed by the full suite with multiple pytest workers.
**Out of scope:** Stage 5 site menus, request authorization, new public APIs and cross-request caching. Private helper layout and fixture setup remain planning decisions; direct-builder tests supply the intended request user explicitly.
**Plans:** 3/3 plans complete in 3 sequential waves; converged after 2 external review cycles, with no unresolved HIGH or actionable non-HIGH findings. The prerequisite link-access feature merged at `e95459fb` (PR #421). Phase audits and canonical verification passed (20/20); this phase shipped in PR #422.

Plans:
**Wave 1**
- [x] 06.54-01-PLAN.md — Generated destination checks and ancestor reuse in the breadcrumb builder

**Wave 2** *(complete)*
- [x] 06.54-02-PLAN.md — Library, Guardian, identity and query-cost acceptance regressions

**Wave 3** *(complete; phase verification passed 20/20)*
- [x] 06.54-03-PLAN.md — Breadcrumb/link-access references, migration and complete-source validation

### Phase 06.55: Add experimental navigation with dynamic menus and entity trees - stage 5 (#423) (INSERTED)

**Goal:** Deliver opt-in named menus and entity-rooted navigation trees under `crud_views.experimental.navigation` in 1.0.0, with dynamic application builders, one shared access-aware result for HTML/data export, and explicit experimental compatibility.
**Source:** [Issue #423](https://github.com/jacob-consulting/django-crud-views/issues/423), stage 5 of the shared-link-access work. All 24 fixed decisions (NAV-D01–NAV-D24), all 12 acceptance criteria and the usage examples are preserved in `06.55-ISSUE-423.md`. Read the [design handover](https://github.com/jacob-consulting/django-crud-views/blob/c9f978edfa85f15b51e42be3b2bf113711d41b8c/superpowers/specs/2026-11-30-experimental-navigation-design.md) and [questionnaire draft](https://github.com/jacob-consulting/django-crud-views/blob/c9f978edfa85f15b51e42be3b2bf113711d41b8c/superpowers/notes/2026-11-30-questionnaire-navigation-api-draft.md) at their pinned revision. Conflicting November 2 exploration recommendations are historical only.
**Requirements**: None assigned; use the approved issue acceptance criteria.
**Depends on:** Phase 06.54
**Ordering:** Follow shipped stages 1–4. Implement the shared resolver (C) before declarations/providers/renderers (A), delivering them together. Complete and coordinate the experimental inventory with Phase 7 before the 1.0.0 freeze; do not depend on #314.
**Scope:** Multiple named global/scoped navigations; whole-tree and injected-child providers; explicit registered CRUD targets, own objects and nearest-first ancestors; ordinary URLs and grouping nodes; arbitrary JSON-compatible metadata with hook overrides; one retained tree for stock navbar/tree renderers, custom node content and data export. Entity-based active selection and its ancestor path persist across detail/update/custom pages while retaining the owner root. Applications own querysets, ordering, destinations and business rules.
**Access and execution:** Reuse the shared link check and request-scoped Guardian grants without changing request authorization. Denied parents with accessible children remain unlinked groups by default; a per-navigation option removes their branches. Denied URLs never appear in export. Attachment declares availability only: unused navigations execute no provider/check/hook. Each requested resolution builds the complete tree afresh; explicit result reuse shares HTML/export work. No object/ancestor fetch solely for target resolution.
**Examples and theme surfaces:** Add the runnable QuestionnaireAnswer → PageAnswer → QuestionAnswer example with prepared responses, measured prefetch costs and existing seed/catalogue/source-panel integration. Migrate the example project's grouped feature menu to named `main`, retaining its catalogue and application navbar/language/authentication controls. Both stock renderers use experimental template paths and finite experimental class keys registered through the existing registry, retaining defaults → theme → project precedence and unknown-key checks.
**Diagnostics and compatibility:** Measure attributable provider, resolution and render/export queries per navigation, excluding prior work. Diagnostics default to log under DEBUG and off otherwise, with explicit off/log/comment/both modes and counts rather than SQL. Inventory every experimental Python/settings/tag/template/context/class-key surface, including guard-test classification. Minor releases may change experimental APIs with changelog/migration guidance; patches preserve compatibility. Existing stable APIs and non-opt-in golden output remain intact.
**Acceptance:** Preserve all 12 issue criteria, especially cross-action entity identity without equal-PK scope collisions, unused-declaration zero work, actual main-menu adoption alongside the scoped tree, measured provider versus permission/hook costs, Guardian/state ordering, both denied-branch modes, metadata precedence and explicit result reuse, namespaced/nested URLs and missing-coordinate errors, accessible renderers and override precedence, all diagnostics modes and disabled-path cost, experimental stability classification, and focused/full multicore/frontend/docs/lint verification.
**Out of scope:** Lazy child loading, AJAX endpoints or bundled JS tree, automatic tree/decision/cross-request caches, relation traversal or model-to-ViewSet inference, questionnaire business engine, badge schema, per-node action collections, built-in groups/non_empty options, request-gate changes and migration of stable package renderers. Exact API spellings and plan decomposition remain delegated planning details; keep the usage draft synchronized.
**Plans:** 16/16 plans complete / 37 tasks in 11 waves (2026-12-01). Canonical verification passed 82/82; UAT passed three checks (one maintainer pass and two verified defect resolutions), with no blockers. The accepted example has a shared-root split layout, standard list overview, original Bootstrap 5.3 navbar and enabled query logging. A/B/C blueprints remain preserved, including B. Code review findings are resolved; security 34/34 closed; UI 23/24 with optional copy polish only.

Plans:
**Wave 1**
- [x] 06.55-01-PLAN.md — Prove one public resolver → shared retained result → real HTML and export path, then complete explicit destination safety

**Wave 2** *(complete)*
- [x] 06.55-02-PLAN.md — Expand the common result to retained trees, metadata and scoped entity/section identity

**Wave 3** *(complete)*
- [x] 06.55-03-PLAN.md — Expose named navigation registration and explicitly requested owner-scoped attachment

**Wave 4** *(complete)*
- [x] 06.55-04-PLAN.md — Deliver both experimental stock renderers with shared content, deep-menu projection and finite theme slots
- [x] 06.55-07-PLAN.md — Provide prepared answer instances and the complete application-owned questionnaire builder

**Wave 5** *(complete)*
- [x] 06.55-05-PLAN.md — Enhance the complete tree with local disclosure and scoped responsive navigation styles
- [x] 06.55-06-PLAN.md — Measure named navigation work by build, render and export without SQL logging or hidden rebuilds
- [x] 06.55-13-PLAN.md — Integrate experimental renderers with the existing theme guards and canonical references

**Wave 6** *(complete)*
- [x] 06.55-08-PLAN.md — Make the prepared-answer navigation reachable on real owner and descendant pages
- [x] 06.55-14-PLAN.md — Complete example developer permissions and observable count logging before main adoption

**Wave 7** *(complete)*
- [x] 06.55-09-PLAN.md — Migrate the actual example feature menu to named main and enroll the questionnaire demo

**Wave 8** *(complete)*
- [x] 06.55-11-PLAN.md — Publish the implemented experimental contract and synchronize the approved usage example
- [x] 06.55-15-PLAN.md — Ship translated library and example navigation copy using the existing German catalogues

**Wave 9** *(complete)*
- [x] 06.55-10-PLAN.md — Prove the real example's responsive, keyboard and zero-network disclosure behavior

**Wave 10** *(complete)*
- [x] 06.55-12-PLAN.md — Guard the complete experimental surface and certify preserved stable output and packaged delivery


**Wave 11** *(complete; UAT gaps verified)*
- [x] 06.55-16-PLAN.md — Implement selected split layout A and preserve all interactive blueprints

### Phase 06.56: Give experimental features their own Django app and clarify questionnaire navigation (#425) (INSERTED)

**Goal:** Ship experimental navigation in an explicitly enabled `crud_views_experimental` Django app within the existing wheel, make experimental features discoverable in the example and docs, and clarify questionnaire owner navigation, context actions and instance Help.
**Source:** [Issue #425](https://github.com/jacob-consulting/django-crud-views/issues/425), follow-up to Phase 06.55 (#423). The settled D-01–D-07 decisions, all six acceptance criteria and implementation notes are preserved in `06.56-ISSUE-425.md`.
**Requirements**: None assigned; use the approved issue acceptance criteria.
**Depends on:** Phase 06.55
**Ordering:** Complete before Phase 7 inventories the final experimental surface. The separate consolidated SonarQube cleanup (#426) remains a prerequisite before starting Phase 7.
**Scope:** Move the navigation API to `crud_views_experimental.navigation`, with app-owned checks, theme defaults, tags, templates and assets; core must run without enabling the app. Keep one wheel and release process, with no experimental dependency extra. Add top-level Experimental catalogue/docs sections. Keep the answer tree and standard owner-anchored NavBar with Detail, real read-only Preview, illustrative Workflow and illustrative History; Edit stays in the current object's toolbar. Add per-instance modal Help to PageAnswer and QuestionAnswer using their nested URLs, shared FAQ body, existing authorization and a full-page fallback. Carry forward #423's experimental compatibility policy. Inspect existing containing-menu highlighting after regrouping before changing the renderer; its exact visual treatment remains open.
**Success Criteria**:
1. A built-wheel installation runs core without the experimental app and registers no experimental checks or theme defaults; enabling the app supplies working navigation checks, templates and assets in the example.
2. The example demo and documentation guide are reachable under top-level Experimental sections, with updated links and explicit opt-in/stability guidance.
3. A nested question edit page retains containing-menu indication, selected tree question and all four permission-appropriate NavBar destinations for the same questionnaire owner; read-only users gain no Edit access.
4. Detail, Preview, Workflow and History open their intended sections. Preview groups actual answers in questionnaire/page order and marks unanswered questions; Workflow and History are clearly illustrative. Edit is a context action with no duplicate NavBar entry, and none of the four sections is selected on a question edit page.
5. Help for two different questions and a page targets each instance's nested URL, displays its title/label with the shared FAQ, and enforces view permissions and the complete parent chain for modal and direct requests.
6. Opening and closing Help from an edit page preserves its URL and unsaved answer; direct Help requests render a readable full page.
**Plans:** 8/8 plans complete / 17 tasks in 7 waves. Heading gap corrected; verification passed 24/24 technical truths; UAT passed 3/3 (2026-12-01).

Plans:
**Wave 1**
- [x] 06.56-01-PLAN.md — App ownership and installed-wheel tracer (wave 1)

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.56-02-PLAN.md — Migrate regression and provenance consumers (wave 2)

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06.56-03-PLAN.md — Four owner sections and authorized saved-answer Preview (wave 3)
- [x] 06.56-04-PLAN.md — Experimental catalogue, guide and Bootstrap containing-menu style (wave 3)

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 06.56-05-PLAN.md — Instance Help through existing guarded modal targets (wave 4)

**Wave 5** *(blocked on Wave 4 completion)*
- [x] 06.56-06-PLAN.md — Migration guidance, exact inventory and translated example (wave 5)

**Wave 6** *(blocked on Wave 5 completion)*
- [x] 06.56-07-PLAN.md — Real-browser draft preservation and integrated acceptance (wave 6)

**Wave 7** *(UAT gap closure complete; visual recheck passed)*
- [x] 06.56-08-PLAN.md — Restore theme-configurable section/page heading sizes and prove the visual hierarchy

### Phase 06.57: Document and demonstrate an explicit navigation root on a flat question detail page (#428) (INSERTED)

**Goal:** Document and demonstrate the existing explicit-root/current-view navigation recipe so nested and flat question detail pages show the same questionnaire, highlight the current question and preserve their route family for sibling links.
**Source:** [Issue #428](https://github.com/jacob-consulting/django-crud-views/issues/428), combining Tabler findings 47–48. The complete handover, code examples and acceptance criteria are preserved in `06.57-ISSUE-428.md`.
**Requirements**: None assigned; use the issue acceptance criteria.
**Depends on:** Phase 06.56
**Ordering:** Complete before Phase 7; consolidated SonarQube cleanup #426 remains a separate prerequisite for Phase 7.
**Scope:** Extend the existing Bootstrap navigation demo with one permission-required `flat_question_answer` detail route over the existing model, an access-checked Open flat detail link, a shared route-aware provider and one explicitly resolved tree per authorized flat page. Require questionnaire/page view permissions before exposing owner-wide data; question-only readers receive question detail alone. Preserve nested attachments, owner NavBar, identity/ancestry checks and unanswered-question update links. Document caller responsibility for source data and the direct declaration recipe. No package API changes, new app/models/migrations or duplicate package-suite regression.
**Success Criteria**:
1. Experimental navigation docs explain explicit root plus real current view, route/ancestor selection, source-data authorization and how to try the example.
2. The existing catalogue leads to an answered nested question and Open flat detail; both routes render the correct questionnaire tree, with the owner bar retained on nested pages.
3. Demo client GET regressions verify both routes, exactly one current question, sibling hrefs and followed sibling pages, questionnaire isolation and preserved nested unanswered-question update links.
4. A question-only reader sees question detail without owner link, tree, counts or exported data; an unauthorized direct request receives ordinary permission denial, and rendered trees retain node-level destination checks.
5. Demo regressions (`pytest navigation_demo/tests.py -n 4` from `examples/bootstrap5`), affected catalogue/docs checks and `python manage.py check` pass; existing nested behavior and experimental public contracts remain passing.
**Plans:** 2/2 plans complete

Plans:
**Wave 1**
- [x] 06.57-01-PLAN.md — Guarded flat detail, route continuity and request regressions

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.57-02-PLAN.md — Checked comparison entry, catalogue guidance and recipe documentation

### Phase 06.58: Make stock experimental navigation tree styles easier for themes to override (#430) (INSERTED)

**Goal:** Themes using the stock experimental navigation tree HTML can choose compact rows and plain group headings with ordinary CSS, even when their stylesheet loads first, while the stock Bootstrap tree keeps its existing appearance and behavior.
**Source:** [Issue #430](https://github.com/jacob-consulting/django-crud-views/issues/430), Tabler finding 42. The complete handover, code examples and acceptance criteria are preserved in `06.58-ISSUE-430.md`.
**Requirements**: None assigned; use the issue acceptance criteria.
**Depends on:** Phase 06.57
**Ordering:** Complete before Phase 7 inventories the theme surface; consolidated SonarQube cleanup #426 remains a separate prerequisite for Phase 7.
**Scope:** Limit changes to the opt-in stock tree renderer. Move the ordinary group heading's weight and underline into the existing `experimental-navigation-tree:group` default (`fw-medium text-decoration-underline`) and remove the hard-coded `li > span` appearance rule. Wrap whole selectors for overridable visual defaults in `:where(...)`, covering type size/weight, row and toggle dimensions, padding, gutter width, gap and alignment. Split mixed rules to retain structural grid display and placement; preserve wrapping, narrow-screen indentation, focus visibility and disclosure behavior. Use existing class keys and ordinary theme CSS without adding named CSS variables. Keep the independent `link-section` styling intact and update both the theme and button class references.
**Success Criteria**:
1. Browser checks use real Bootstrap and the stock tree template without questionnaire demo overrides. Stock classes retain an ordinary group's underline, row padding, aligned columns and the 2.5rem toggle target; rendered button padding also matches the baseline despite Bootstrap's `.btn` cascade.
2. A small theme stylesheet loaded before the stock tree CSS gives a link and an ordinary group compact spacing and the group plain text decoration through assigned classes, without repeating the stock DOM selector or using `!important`.
3. Keyboard navigation reaches the disclosure button with a visible focus indicator and operates disclosure; row alignment holds in stock and themed configurations, with existing narrow-screen and disclosure coverage retained.
4. The theme and button class references document the updated group default; custom tree templates and resolved navigation data remain outside this change.
**Plans:** 2/2 plans complete

Plans:
**Wave 1**
- [x] 06.58-01-PLAN.md

**Wave 2**
- [x] 06.58-02-PLAN.md

### Phase 06.59: Resolve all SonarQube findings before Phase 07 (#426) (INSERTED)

**Goal:** Account for every unresolved SonarQube finding with a verified fix or justified non-actionable disposition, and pass the applicable quality gate before Phase 7 starts.
**Source:** [Issue #426](https://github.com/jacob-consulting/django-crud-views/issues/426). The unchanged issue handover is in `06.59-ISSUE-426.md`; refreshed findings and complete issue-key inventories are in `06.59-SONAR-FINDINGS.md` and `06.59-SONAR-SNAPSHOT.json`.
**Requirements:** Issue #426 acceptance criteria 1–6; developer-maintainability constraint; preserve existing public contracts and add paired changelog/migration guidance for any necessary breaking change.
**Depends on:** Phase 06.58
**Ordering:** Required before Phase 7; keep the project-wide cleanup tracked together under #426.
**Latest baseline (2026-12-02):** Main analysis at `6a0fe2ab4b56531f5593d83a4c823436b1981d1c` reports 1,139 unresolved findings (18 bugs, 4 vulnerabilities, 1,117 code smells), with no hotspots. Its gate fails both new-code reliability and security (C; required A). PR #424 retains 68 findings; PRs #427/#429/#431 report 13/1/0 respectively. These scopes overlap and are not additive.
**Success Criteria**:

1. Refresh and consolidate main/PR findings on the implementation baseline; retain every issue key and revision, resolve ambiguous matches, and deduplicate without losing still-relevant PR #424 findings.
2. Record a disposition for every in-scope finding: fixed and verified, or technically justified as non-actionable in SonarQube and the issue evidence. Avoid mechanical refactors that reduce maintainability.
3. Review any new security hotspots and resolve valid vulnerability and reliability findings, including the three experimental-navigation reports retained from PR #424.
4. Pass affected tests, rendering/package checks and compatibility checks without weakening assertions or quality gates to hide findings.
5. Obtain a fresh passing applicable SonarQube quality gate, including new-code reliability A and security A, with no unexplained remaining in-scope findings.
6. Link the completion evidence from the Phase 7 entry prerequisite before its work starts.

**Plans:** 36/36 plans complete

Plans:
**Wave 1**
- [x] 06.59-01-PLAN.md — Prove the nine-finding navigation remediation and evidence path (Wave 1)

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.59-02-PLAN.md — Resolve experimental navigation declaration and disclosure findings (Wave 2)
- [x] 06.59-03-PLAN.md — Resolve shipped browser-runtime findings (Wave 2)
- [x] 06.59-04-PLAN.md — Resolve shipped template and escaping findings (Wave 2)
- [x] 06.59-05-PLAN.md — Resolve permission-boundary findings with preserved query and write order (Wave 2)
- [x] 06.59-06-PLAN.md — Resolve object-detail complexity without new resolution work (Wave 2)
- [x] 06.59-07-PLAN.md — Resolve manage diagnostics and generic-schema findings (Wave 2)
- [x] 06.59-08-PLAN.md — Resolve conditional, formset and deletion findings (Wave 2)
- [x] 06.59-09-PLAN.md — Resolve theme checks, settings, class and icon findings (Wave 2)
- [x] 06.59-10-PLAN.md — Resolve navbar and button-rendering findings (Wave 2)
- [x] 06.59-11-PLAN.md — Resolve example model, form and catalogue findings (Wave 2)
- [x] 06.59-12-PLAN.md — Resolve example seed, tag and navigation findings (Wave 2)
- [x] 06.59-13-PLAN.md — Resolve developer-tool and historical-verifier findings (Wave 2)
- [x] 06.59-14-PLAN.md — Resolve live mockup security, accessibility and browser findings (Wave 2)
- [x] 06.59-15-PLAN.md — Resolve deployment polling and package-check findings (Wave 2)

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06.59-16-PLAN.md — Access traces — test findings 1 (Wave 3)
- [x] 06.59-17-PLAN.md — Access traces — test findings 2 (Wave 3)
- [x] 06.59-18-PLAN.md — Ancestor authorization — test findings 1 (Wave 3)
- [x] 06.59-19-PLAN.md — Ancestor authorization — test findings 2 (Wave 3)
- [x] 06.59-20-PLAN.md — Manage and Resource reports — test findings 1 (Wave 3)
- [x] 06.59-21-PLAN.md — Manage and Resource reports — test findings 2 (Wave 3)
- [x] 06.59-22-PLAN.md — Buttons and theme contracts — test findings 1 (Wave 3)
- [x] 06.59-23-PLAN.md — Buttons and theme contracts — test findings 2 (Wave 3)
- [x] 06.59-24-PLAN.md — Conditional forms and formsets — test findings 1 (Wave 3)
- [x] 06.59-25-PLAN.md — Guardian and link authorization — test findings 1 (Wave 3)
- [x] 06.59-26-PLAN.md — Guardian and link authorization — test findings 2 (Wave 3)
- [x] 06.59-27-PLAN.md — Navigation and breadcrumbs — test findings 1 (Wave 3)
- [x] 06.59-28-PLAN.md — Navigation and breadcrumbs — test findings 2 (Wave 3)
- [x] 06.59-29-PLAN.md — Deletion and workflow — test findings 1 (Wave 3)
- [x] 06.59-30-PLAN.md — Remaining regression contracts — test findings 1 (Wave 3)
- [x] 06.59-31-PLAN.md — Remaining regression contracts — test findings 2 (Wave 3)
- [x] 06.59-32-PLAN.md — Remaining regression contracts — test findings 3 (Wave 3)

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 06.59-33-PLAN.md — Prove installed-package compatibility and dependency floors (Wave 4)

**Wave 5** *(blocked on Wave 4 completion)*
- [x] 06.59-34-PLAN.md — Complete browser/package acceptance, review and release evidence (Wave 5)

**Wave 6** *(blocked on Wave 5 completion)*
- [x] 06.59-35-PLAN.md — Authorize and perform remote disposition and publication (Wave 6)

**Wave 7** *(blocked on Wave 6 completion)*
- [x] 06.59-36-PLAN.md — Obtain fresh main acceptance and unblock the Phase7 prerequisite (Wave 7)

**Cross-cutting constraints:** <!-- gsd:generated -->
- Existing public contracts, behavior, runtime costs and required assertions remain preserved.
- Local disposition evidence is complete; remote closure is reserved for the final authorized gate.
- Preserve JSON contract rejection, record order, localized output, Guardian evaluation, bounded recorder work and explicit nonapplicable typed-actor skips.
- Preserve actor admission, database rejection, ancestor lookup/permission order, query budgets and collision identity. Keep atomic/query-capture contexts around the same calls.
- Preserve strict command output, partial/failure statuses, wire/schema assertions, localization, Resource metadata and no-query diagnostic behavior.
- Keep byte-identical unconfigured goldens, constructor arguments, literal-label escaping, lazily selected fixtures, class precedence and icon/label modes.
- Keep inactive-user denial, content-type and database identities, per-object grants, strict fallback, exact link/request parity and existing fixture lifetimes.
- Keep registration/identity contracts, explicit roots, ordered projection, escaping, opt-in installation and no added permission/query work; inherited Phase06.58 styles remain intact.
- Keep original per-view/card/filter/modal/action/polymorphic scenarios, exact expectations, translations, public snippets and transaction/state semantics. Equal literals are not necessarily shared policy.

### Phase 06.60: Fix the 500s and unclear naming-check messages found in the 1.0.0rc1 review (#436) (INSERTED)

**Goal:** No page reached by the docs or example app returns a 500 for the reported bad sort or URL parameter, and the four naming checks identify the class, attribute and rejected value.
**Source:** [Issue #436](https://github.com/jacob-consulting/django-crud-views/issues/436) — authoritative decisions and acceptance criteria; [rc1 wave plan](../superpowers/notes/2026-12-03-1.0.0rc1-wave-plan.md).
**Requirements**: All five acceptance criteria in #436, preserved below.
**Depends on:** No implementation prerequisites; follows completed Phase 06.59 in roadmap order. Runs in rc1 wave 1 alongside 06.61–06.65; complete before Phase 7.
**Settled scope:**
- Add `order_by="state"` to all three `state_badge` columns (example, reference docs and test app); accept alphabetical stored-key order. Explain the property accessor beside the docs snippet. Do not disable sorting or add workflow-order annotations.
- Raise `Http404` for an unknown content type in `polymorphic_model`, and for an unlisted model in `get_form_class` when `polymorphic_forms` is configured. Do not read `self.object` in that error message. Missing/empty form mappings remain configuration errors; detail views without forms remain unaffected.
- Preserve IDs `viewset.E002`, `E003`, `E200` and `E201`; invalid messages identify class, attribute and value and retain the rule explanation from `check.REGS`. Missing attributes use the normal "does not exist or is not set" message.
- Add `Campaign.Meta.ordering = ["name"]` in the example and migration `0003_…` after `0002_translatable_verbose_names`.
**Acceptance criteria:**
1. State sorting returns 200 in the example, documented pattern and test app, covered by regression tests.
2. Unknown and foreign content-type IDs return 404 for polymorphic create GET and POST; detail, update and delete still return 200.
3. Tests assert contextual messages for all four check IDs and "not set" for missing attributes.
4. The example suite emits no `UnorderedObjectListWarning`; example `makemigrations --check` passes.
5. Add Fixed/Changed changelog entries; no breaking change or migration-guide entry.
**Out of scope:** Reusable sortable workflow-state column (#435, 1.1.0) and generic system checks for sortable property columns.
**Wave coordination:** Phase 06.62 also edits `tests/test1/app/views.py` in separate hunks. All wave 1 phases append to `CHANGELOG.md`; preserve both sides when resolving conflicts under shared headings.
**Plans:** 4/4 plans complete

Plans:
**Wave 1**
- [x] 06.60-01-PLAN.md
- [x] 06.60-02-PLAN.md
- [x] 06.60-03-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.60-04-PLAN.md

### Phase 06.61: Complete the German catalogues, translate the remaining visible strings and guard them in CI (#437) (INSERTED)

**Goal:** Every user-facing string in the six apps can be translated, the German catalogues cover all of them, and CI rejects untranslated strings and stale catalogues.
**Source:** [Issue #437](https://github.com/jacob-consulting/django-crud-views/issues/437) — authoritative decisions and acceptance criteria; [rc1 wave plan](../superpowers/notes/2026-12-03-1.0.0rc1-wave-plan.md).
**Requirements**: None
**Issue-local acceptance:** AC1–AC5 from #437, preserved below and verified in 06.61-VERIFICATION.md; no global requirement IDs apply.
**Depends on:** No implementation prerequisites; follows Phase 06.60 in roadmap order. Runs in rc1 wave 1 alongside 06.60 and 06.62–06.65; complete before Phase 7.
**Settled scope:**
- Regenerate catalogues with `task msg-make`, translate, then `task msg-comp`, using `settings_i18n.py`; do not hand-edit `.po` files. Retain stale entries as obsolete (`#~`). Cover the formset errors and Guardian configuration explanations as well as object-detail strings.
- Append a `nox -s i18n` session to `noxfile.py`. Install the package and run the project's real Django extraction/compilation commands on a temporary copy; reject new untranslated/fuzzy entries and `.mo` files that differ from their `.po`. Do not use a custom Python extractor.
- Invoke the session in `.github/workflows/lint.yml` and the `lint` job of `.github/workflows/publish.yml`; install `gettext` with apt because those jobs currently have neither Django nor `task`.
- Delete the undocumented, unused `crud_views/shared/config.html`; record it under Removed, not Breaking.
- Add `gettext_lazy` verbose names to every `WorkflowInfo` field and its singular/plural Meta names. Add options-only migration `src/crud_views_workflow/migrations/0003_…` after `0002_rename_workflow_object_id_to_pk`, with no database change; translate the new names.
- Wrap the visible `Object`/`Action` headers; pluralize the accordion property-count badge with `blocktranslate count` (German Eigenschaft/Eigenschaften). Give object_detail its own Property and Value entries, independent of Guardian.
**Acceptance criteria:**
1. The new CI check passes and demonstrably fails for a deliberately unwrapped or untranslated string, using a temporary commit or test.
2. Every shipped catalogue has zero untranslated and fuzzy entries; every `.mo` matches its `.po`.
3. `makemigrations --check` passes with the new workflow migration `0003`.
4. German renders cover both formset errors, Property/Value without Guardian installed, badges for one and two properties, and Object/Action headers.
5. Add Fixed/Changed changelog entries and a Removed entry for `shared/config.html`.
**Out of scope:** New locales and example-app translations, unless a library change makes them stale.
**Wave coordination:** Phase 06.63 also edits `noxfile.py` and `publish.yml` in separate hunks; append this session at the end and confine the workflow change to the lint job. All wave 1 phases append to `CHANGELOG.md`; preserve both sides when resolving shared-heading conflicts.
**Plans:** 6/6 plans complete

Plans:
**Wave 1**
- [x] 06.61-01-PLAN.md

**Wave 2** *(complete)*
- [x] 06.61-02-PLAN.md

**Wave 3**
- [x] 06.61-03-PLAN.md

**Wave 4** *(complete)*
- [x] 06.61-04-PLAN.md

**Wave 5** *(complete)*
- [x] 06.61-05-PLAN.md

**Wave 6** *(complete; independent phase verification passed, 18/18)*
- [x] 06.61-06-PLAN.md

### Phase 06.62: Make stability.md's core list match the code and rename OrderedUpDownPermissionRequired (#438) (INSERTED)

**Goal:** Every name in `stability.md` exists at its single documented path, the ordered-down permission class has its correct name, and the page reads as user policy, including Django support.
**Source:** [Issue #438](https://github.com/jacob-consulting/django-crud-views/issues/438) — authoritative decisions and acceptance criteria; [rc1 wave plan](../superpowers/notes/2026-12-03-1.0.0rc1-wave-plan.md), decisions D1, D2 and J–M.
**Requirements**: All six acceptance criteria in #438, preserved below.
**Depends on:** No implementation prerequisites; follows Phase 06.61 in roadmap order. Runs in rc1 wave 1 alongside 06.60, 06.61 and 06.63–06.65; complete before Phase 7.
**Settled scope:**
- Hard-rename `OrderedUpDownPermissionRequired` to `OrderedDownViewPermissionRequired`, without alias or error shim. Update the implementation, exports, docs, examples and tests listed in #438, keeping tutorial 6 and the library example synchronized. Add a Breaking changelog entry linking `docs/migrating-1.0.md#ordered-view-permission-class-rename`; append `## Ordered-view permission class rename` at the end of the guide for later relocation by 06.67.
- Re-export `CustomFormView`, `CustomFormNoObjectView`, both permission variants and `ManageView` from `crud_views.lib.views`; add an Added changelog entry. Adopt that single public path throughout the ten docs/example locations listed in #438. Submodule imports keep working without a stability promise; explicitly preserve the documented `CRUD_VIEWS_MANAGE_VIEW_CLASS` default `crud_views.lib.views.manage.ManageView`.
- Remove the nonexistent `ManageViewPermissionRequired` claim and explain that `ManageView` enforces its manage group itself.
- Document `crud_views_guardian.lib.viewset.GuardianViewSet` and the eight Guardian view names at `crud_views_guardian.lib.views` listed in #438. Keep `crud_views_guardian/lib/__init__.py` empty; Guardian mixin tiering belongs to 06.66.
- Make the policy effective from 1.0.0. State support for Django 4.2, 5.2, 6.0 and 6.1, with upstream-EOL versions dropped in a minor release and announced in the changelog; 06.63 adds 6.1 to CI.
- Rename the example-only section to "Example-only surfaces" and remove Phase 7/handoff/process wording. Keep enforced `example-file` rows and factual `page_count`, `Preview` and `Help` prose. Replace the inventory test's Phase 7 clause while retaining its explicit-promotion assertion; broader prose relocation belongs to Phase 07.
- Parse `stability.md` directly in the new import test using a bold label, em dash, backticked module path and explicit backticked names. Expand `Column1`–`Column12` and permission-variant shorthand; list `Variant` only at `crud_views.lib.view`. Preserve the existing Bulk actions, Link access and hooks sections used by their own tests.
**Acceptance criteria:**
1. A test beside `test_public_api_surface.py` parses the policy and imports every listed core, Guardian, workflow and polymorphic name from its stated path; 06.66 later extends it to a three-way guard.
2. No `crud_views.lib.views.form` or `.manage` import statements remain in docs, examples or README.
3. The old ordered-down class name appears within src/docs/examples/tests/README only in the migration guide; also name it in the changelog. Preserve historical planning/superpowers mentions.
4. The policy has no "Phase 7" or "handoff", states Django support, and all experimental inventory tests pass.
5. `mkdocs build --strict` and `examples/bootstrap5/test_docs_sync.py` pass with tutorial/example changes together.
6. Changelog has Breaking for the rename and Added for re-exports; the migration guide contains the exact rename heading and import replacement.
**Out of scope:** Other documented-but-unlisted API classification (06.66) and the theme surface (07).
**Wave coordination:** This is the sole wave 1 editor of `stability.md` and `docs/migrating-1.0.md`. Phase 06.60 edits separate hunks in `tests/test1/app/views.py`. Preserve all phases' entries when resolving shared `CHANGELOG.md` headings.
**Plans:** 3/3 plans complete

Plans:
**Wave 1**
- [x] 06.62-01-PLAN.md
- [x] 06.62-01-PLAN.md
- [x] 06.62-02-PLAN.md
- [x] 06.62-03-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.62-02-PLAN.md

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06.62-03-PLAN.md

### Phase 06.63: Prepare packaging, CI and the security policy for 1.0.0rc1 (Django 6.1, pre-release versions) (#439) (INSERTED)

**Goal:** CI covers Django 4.2, 5.2 and 6.1 in its regular matrices; tooling can produce rc versions; the demo uses tested Django; the security policy is current; example tests behave predictably without `node_modules`.
**Source:** [Issue #439](https://github.com/jacob-consulting/django-crud-views/issues/439) — authoritative decisions and acceptance criteria; [rc1 wave plan](../superpowers/notes/2026-12-03-1.0.0rc1-wave-plan.md), decisions D1 and N–R.
**Requirements**: All six acceptance criteria in #439, preserved below.
**Depends on:** No implementation prerequisites; follows Phase 06.62 in roadmap order. Runs in rc1 wave 1 alongside 06.60–06.62, 06.64 and 06.65; complete before Phase 7.
**Settled scope:**
- Maintainer amendment after PR #452 review: remove Django 6.0 from regular core/example and publication matrices; retain 4.2, 5.2 and 6.1. See `06.63-ACCEPTANCE.md` for the decision and verification.
- Add Django 6.1 while retaining 4.2 and leaving the package dependency uncapped. Update `DJANGO_VERSIONS`, explicit core/example session lists in `tests.yml` and `publish.yml`, the classifier, and matrix text in `CLAUDE.md` and `CONTRIBUTING.md`. Cover Python 3.12–3.15 with no new 6.1 skip; retain the 4.2 skip for Python 3.14/3.15.
- Leave `crispy_floor` on 4.2/6.0 and outside CI. Floor policy belongs to Phase 07.2 (STAB-05).
- Pin Django only in the Render build: `pip install ".[all,examples]" "django>=6.1,<6.2" -r requirements/demo.txt`, with a comment to raise the range together with `DJANGO_VERSIONS`. Do not pin `requirements/demo.txt`, which is also installed by development and parametrized example sessions.
- Skip the navigation-demo jsdom test locally if `node` or `jsdom` cannot be resolved, with a reason telling the developer to run `npm ci` in the repository root; fail instead when `CI` is set. Document `npm ci` in `EXAMPLE-MANAGEMENT-COMMANDS.md`.
- During the rc period, `SECURITY.md` supports 0.30.x and the latest 1.0.0 pre-release, and marks versions below 0.30 unsupported. List all six apps; final-release transition policy is a later maintainer update.
- Configure bump-my-version for optional `rc` label/number using #439's tested parse/serialize and parts configuration (`pre_l` values final/rc, optional final; `pre_n` starts at 1). Preserve the transition 0.30.0 → 1.0.0rc1 → 1.0.0rc2 → 1.0.0 and normal final patch bumps. Do not bump the repository version in this phase.
**Acceptance criteria:**
1. CI core and example suites pass on Django 6.1 with Python 3.12–3.15.
2. Every example nox session prints and asserts that installed Django matches its requested series.
3. Scratch-copy bump-my-version dry runs produce `1.0.0rc1` in `pyproject.toml`, `src/crud_views/__init__.py`, `docs/index.md` and `README.md`; a later patch bump from 1.0.0 produces 1.0.1.
4. Without `node_modules`, the jsdom test skips with its reason locally and fails with `CI=true`.
5. The security policy contains the agreed support table and all six apps.
6. `scripts/check_dist.py` passes on a fresh build; the changelog records Django 6.1 support.
**Out of scope:** CI floor sessions (Phase 07) and the actual version bump (Phase 08).
**Wave coordination:** Phase 06.65 adds a separate `CONTRIBUTING.md` section while this phase updates its matrix line. Phase 06.61 appends the i18n session and changes the publish lint job; this phase edits the Django matrix in separate hunks. Preserve all phases' entries under shared `CHANGELOG.md` headings.
**Plans:** 4/4 plans complete
**Status:** Complete — 4/4 plans, 20/20 verified, 3/3 maintainer acceptance reviews passed. Shipped in PR #452. Retained CI evidence is scoped to its recorded revisions; Django 6.0 was restored before wave 1 shipping.

Plans:
**Wave 1**
- [x] 06.63-01-PLAN.md

**Wave 2**
- [x] 06.63-02-PLAN.md
- [x] 06.63-03-PLAN.md

**Wave 3**
- [x] 06.63-04-PLAN.md

### Phase 06.64: Fix the README quick start and make every reference page reachable (#440) (INSERTED)

**Goal:** The first README snippet works and is tested by executing the README itself; every reference page appears in navigation, and reference prose describes current user-facing behavior.
**Source:** [Issue #440](https://github.com/jacob-consulting/django-crud-views/issues/440) — authoritative decisions and acceptance criteria; [rc1 wave plan](../superpowers/notes/2026-12-03-1.0.0rc1-wave-plan.md), decisions S–V.
**Requirements**: All four acceptance criteria in #440, preserved below.
**Depends on:** No implementation prerequisites; follows Phase 06.63 in roadmap order. Runs in rc1 wave 1 alongside 06.60–06.63 and 06.65; complete before Phase 7.
**Settled scope:**
- Add `cv_property_display` to the README's "This is all you write" block. Replace the hand copy in `test_readme_snippet.py` with extraction/execution of that real block, using only the two documented substitutions: `.models` → `tests.test1.app.models` and `name="author"` → `name="readme"`. Assert no ViewSet system-check errors and render list, detail, create, update and delete. Update the class-name expectations in `test_cancel_permissions.py`.
- Explicitly place `bulk_actions` under Lists & tables; `navbar` and `action_menus` under Actions & navigation; `buttons` under Theming; and `manage` under Extensions in `docs/reference/.pages`, without a catch-all. Link action menus from the reference index. Add a test that every `docs/**/*.md` page is reachable through `.pages`, directly or through `...`.
- Remove historical stage measurements, before/after tables, process wording and `.planning/` links from reference pages, including the locations enumerated in #440. Preserve current behavior and useful query-cost statements. Keep raw evidence in `.planning/` and migration history in the migration guide. Rewrite affected docs-test assertions instead of deleting the tests, including `test_navbar_docs.py`.
- Remove D-55 and Phase 7 stability-reference wording; move the JavaScript contributor acceptance command to `docs/development/index.md`.
- Use absolute README documentation links under `https://django-crud-views.readthedocs.io/en/latest/` during the rc period; final release later switches them to stable. Update the experimental-navigation docs test's relative-link assertion while retaining `INSTALLED_APPS` and `crud_views_experimental.navigation` in the README.
- Complete the README extras list, add a six-app table (app, extra, installed-app entry), and state Python 3.12–3.15 support with Django 4.2 limited to Python ≤3.13, plus Django 5.2/6.0/6.1. Add the required installed apps, `CRUD_VIEWS_EXTENDS`, crispy settings and base-template prerequisites, linking the templates reference for later expansion by 06.68.
- Change "Run the example project" only in step with `readme-examples.yml`, which executes it on three operating systems. Preserve the literal `Current version: 0.30.0` line used by bump-my-version.
**Acceptance criteria:**
1. The test executes the real README block, passes system checks and renders all five pages; removing `cv_property_display` makes it fail.
2. The navigation-coverage test and `mkdocs build --strict` pass.
3. The #440 acceptance grep finds no phase/stage identifiers, D-number decisions, Roastery, remeasured/historical-stage wording or `.planning/` links under `docs/reference`.
4. The `readme-examples` workflow remains green on all three operating systems.
**Out of scope:** Migration-guide restructuring (06.67), base-template documentation (06.68), tutorial expansion (06.69) and `stability.md` (06.62/06.66).
**Wave coordination:** No implementation-file overlap with other wave 1 phases is declared. All phases append to `CHANGELOG.md`; preserve both sides when resolving shared-heading conflicts.
**Plans:** 3/3 plans complete
**Acceptance:** All four issue acceptance criteria have evidence; three-OS README Examples run 47291294394 passed for PR #450. All five UAT checks passed; phase-branch canonical verification passed (14/14). Phase completed 2026-12-05; PR #450 is merged. Final acceptance records were integrated locally after the squash merge.

Plans:
**Wave 1**
- [x] 06.64-01-PLAN.md
- [x] 06.64-02-PLAN.md

**Wave 2**
- [x] 06.64-03-PLAN.md

### Phase 06.65: Run the Tabler and CoreUI test suites against core in CI (downstream canary) (#441) (INSERTED)

**Goal:** A core PR that breaks Tabler or CoreUI shows that break on the PR as a non-blocking check while the contract is finalized in 06.66/07 and throughout the rc period.
**Source:** [Issue #441](https://github.com/jacob-consulting/django-crud-views/issues/441) — authoritative decisions and acceptance criteria; [rc1 wave plan](../superpowers/notes/2026-12-03-1.0.0rc1-wave-plan.md), decisions W and X. This is the rc1 subset of #434; its remaining scope stays on 1.1.0.
**Requirements**: All four acceptance criteria in #441, preserved below.
**Depends on:** No core implementation prerequisites; follows Phase 06.64 in roadmap order. Runs in rc1 wave 1 alongside 06.60–06.64, before the later contract work. External theme prerequisites below must be handled by the maintainer before execution.
**External prerequisites:** The maintainer opens and merges each theme's `noxfile.py` change to read `CRUD_VIEWS_SPEC` from the environment, retaining its current core-main spec as the default, and the separately filed Tabler source-text test fix. The phase agent works only in core; do not silently test core main if the override is absent. Until the Tabler fix lands its expected red must be recorded explicitly.
**Settled scope:**
- Add `.github/workflows/downstream.yml` with a matrix of public `jacob-consulting/django-crud-views-tabler` and `jacob-consulting/django-crud-views-coreui` checkouts, requiring no extra token.
- Use one pair: Python 3.13 and Django 6.1. Run each theme's own `nox -s "tests-3.13(django='6.1')"` with `CRUD_VIEWS_SPEC=<core checkout path>[workflow,polymorphic,guardian,ordered]`. Keep crispy pins, suites, settings and theme installed-origin checks owned by the themes; do not recreate their install setup.
- Install the theme's own CI requirements with `pip install --require-hashes --only-binary :all: -r .github/requirements/ci.txt`, providing nox/uv for its uv-backed sessions.
- Fail before nox if the theme's `noxfile.py` lacks `CRUD_VIEWS_SPEC`. After the session, print core's installed origin and version from that session environment and the PR head SHA, proving which core was exercised.
- Trigger on PRs touching `src/**` or `pyproject.toml`, a weekly schedule, and `workflow_dispatch`. Set job-level `continue-on-error: true`; keep the check outside required checks.
- Add a `CONTRIBUTING.md` section explaining failures: fix core or treat a contract break as breaking; fix theme tests that depend on core internals; recognize an independently failing theme as ignorable noise.
**Acceptance criteria:**
1. A source-touching PR runs both themes against its own core, evidenced by installed origin/version and head SHA; themes lacking the override fail early.
2. CoreUI passes; Tabler passes once its separate fix lands, with any interim expected failure recorded in the phase summary.
3. A deliberate break on a throwaway branch, such as a renamed class key, makes both matrix rows fail.
4. The job never blocks a merge.
**Out of scope:** AdminLTE, Extensions and making checks blocking (all remain in #434), plus theme-side test fixes.
**Wave coordination:** Phase 06.63 updates the existing `CONTRIBUTING.md` matrix line; this phase adds a new section in separate hunks. Preserve all phases' entries if shared changelog headings conflict.
**Plans:** 1/1 plans complete

Plans:
- [x] 06.65-01-PLAN.md

**Status:** Complete — 1/1 plan, 11/11 verified, 2/2 human UAT passed (uploaded red-run summaries; red-stage merge box
via the PR #453 replay); WINDOWS 60/61 fixed. Shipped in PR #454.

### Phase 06.66: Classify the documented app-developer API in stability.md and guard it in three directions (#442, #89) (INSERTED)

**Goal:** Every taught app-developer name has an explicit stable, provisional or internal tier at one public path; every core template tag is tiered; a guard keeps the policy, exports and docs aligned.
**Source:** [Issue #442](https://github.com/jacob-consulting/django-crud-views/issues/442) — authoritative decisions, tier table and acceptance criteria; [rc1 wave plan](../superpowers/notes/2026-12-03-1.0.0rc1-wave-plan.md), Y1–Y5. Delivers the non-theme portion of #89.
**Requirements**: All five acceptance criteria in #442, preserved below.
**Depends on:** All rc1 wave 1 phases 06.60–06.65 merged, particularly 06.62's parsing guard, custom-form/manage re-exports and one-public-path rule. Runs in wave 2 alongside 06.67 and 06.68; complete before Phase 7. Only this wave 2 phase edits `stability.md`.
**Settled scope:**
- Classify app-developer APIs only. Modules with `__all__` use it as their public list; modules without it get explicit policy lists. Add `__all__` only to `deletion.py`, not to other modules that lack one. Do not redesign or rename the APIs.
- Re-export `NaturalDayColumn`/`NaturalTimeColumn` at `crud_views.lib.table`; `FilterContextButton`/`cv_is_modal_request` at `crud_views.lib.view`; and `ListViewFilterFormHelper` at `crud_views.lib.views`. Update docs/example imports to these package paths; changelog the re-exports under Added.
- Stable tables: `Table`, `LinkDetailColumn`, `UUIDLinkDetailColumn`, `LinkChildColumn`, `LinkDetailColumnMixin`, `ActionColumn`, `TableWithViewContext`, `UUIDColumn`, `NaturalDayColumn`, `NaturalTimeColumn`.
- Stable object-detail surface: `ObjectDetailView` and its permission variant, `ObjectDetailMixin`, `PropertyConfig`, `PropertyGroupConfig`, `BadgeConfig`, `LinkConfig`, `x`, `cv_property_display`/`cv_object_detail_*`, four `CRUD_VIEWS_OBJECT_DETAIL_*` settings and the six-tag object-detail library.
- Other stable names: `ContextButton`, `ChildContextButton`, `ParentContextButton`, `SiblingContextButton`, `FilterContextButton`, `CardAction`, `ViewContext`, `context_buttons_default`; `Breadcrumb`, `BreadcrumbItem`, `CrudViewBreadcrumbMixin`; `AncestorPolicy`, `AncestorPermissions`; `CompactLayout`, `CompactColumn`, `CompactWidgetCompatible`; `ListViewFilterFormHelper`, `RedirectChildView`, `ViewSetKeyFoundError`, `ViewSetNotFoundError`, `GuardianObjectPermissionMixin`, `GuardianParentPermissionMixin`.
- Provisional: all ten conditional `__all__` names; `inspect_deletion`, `DeleteInspection`, `RelatedObjects`, `DeletePreviewContribution`, `DeletePreviewBoundary`, `merge_delete_preview`, `execute_deletion`, `NativeDeleteBlocked`; `run_transition`, `cv_is_modal_request`, `CrudViewsObjectDetailSettings`. The delete-view submodule path for `RelatedObjects` works but is not promised. Define provisional as minor-release changes with changelog/migration notes and patch compatibility, reusing the experimental rule.
- Internal: `crud_views.lib.settings.crud_views_settings`; change the example seeding import to Django settings. If the guard discovers a documented name absent from #442's classification, stop and ask the maintainer instead of choosing a tier.
- Add `docs/reference/template_tags.md` and its sidebar entry, listing every registered `crud_views` and `crud_views_formsets` tag with its tier. Existing reference-documented tags are stable; additionally document stable `cv_pagination`, `cv_render_list_action_form`, `cv_filter_header`, `cv_card`, `cv_card_action_group`.
- Provisional tags: `cv_actions_menu`, `cv_card_action`, `cv_context_action`, `cv_language_selector`, `cv_list_action`, `cv_list_action_form`, `cv_list_action_group`, `cv_render_card_action`, `cv_render_context_action`, `cv_render_context_button`, `cv_render_filter`, `cv_render_list_action`, `cv_render_menu_item`, `cv_user_in_group`.
- Own the stable base-template policy rows: blocks `cv_content`, `cv_filter`, `cv_header`, `cv_context`, `cv_paragraph`, `cv_breadcrumb`, `cv_navbar`; tags `cv_config`, `cv_css`, `cv_js`, `cv_messages`. Link the existing base-template section in `templates.md`; 06.68 writes its usage docs in parallel, without a new anchor dependency.
- Extend 06.62's guard in three directions: policy names import at their paths; every public `__all__` name is listed; every `crud_views*` import in docs code fences (any fence), README and examples (not tests) is listed at the correct path.
- Keep one named exemption list: `PENDING_PHASE_07` contains exactly the theme/extension names in #442 decision 1, removed by Phase 07. Preserve the two temporary path exemptions for the migration guide's `CardAction` import (06.67) and the cv-synced library/tutorial-5 import (06.69). Skip experimental imports with their own guard, the migration guide and changelog, which deliberately show historical names.
- Add `CRUD_VIEWS_CONTEXT_BUTTON_TEMPLATE` to `settings.md`; correct permission-cache prose against current ViewSet code. Preserve `test_bulk_docs.py`, `test_link_access_docs.py` and `test_experimental_navigation_inventory.py` coverage.
**Acceptance criteria:**
1. The guard passes and demonstrably rejects an unlisted docs import, an unlisted `__all__` entry and a listed nonexistent name.
2. The policy defines provisional, tiers every specified group and lists stable base-template blocks/tags.
3. The new sidebar page names every registered core/formset tag with its tier (word match).
4. The non-theme portion of #89 is ready for closure, with a comment on #89 explaining coverage.
5. `mkdocs build --strict` and the three policy-text test modules above pass.
**Out of scope:** Theme/extension-author names and data-attribute policy (Phase 07), plus API redesign/renaming. `PENDING_PHASE_07` covers `register_data_prefix`, `register_js_namespace`, `register_tooltip_placements`, `register_label_mode_defaults`, icons/assets/vendor and `pipeline.cv_sources`, exactly as specified in #442.
**Wave coordination:** Preserve 06.67's migration-guide and 06.69's cv-synced import ownership; 06.68 documents base-template usage while this phase owns policy rows. Keep all wave 2 changelog additions when resolving shared headings.
**Approved planning amendments:** [Phase context](phases/06.66-classify-the-documented-app-developer-api-in-stability-md-an/06.66-CONTEXT.md), D-09–D-11: retain the exact internal settings-fixture recipe exception; bound plain imports to module-path validation and use distribution metadata for the example version; expose the eight-name provisional deletion API with an identity-preserving public native-blocker exception and explicit caller responsibilities. Preserve existing deletion behavior.
**Plans:** 6/6 plans complete

Plans:
**Wave 1**
- [x] 06.66-01-PLAN.md
- [x] 06.66-03-PLAN.md
- [x] 06.66-04-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.66-02-PLAN.md

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06.66-05-PLAN.md

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 06.66-06-PLAN.md

### Phase 06.67: Restructure the 1.0 migration guide so upgraders start with the checklist (#443) (INSERTED)

**Goal:** A 0.29.x/0.30.x upgrader starts with Who this is for → Step zero → Silent breaks, then reaches every change through a grouped TOC, while existing links and guide tests remain valid.
**Source:** [Issue #443](https://github.com/jacob-consulting/django-crud-views/issues/443) — authoritative decisions and acceptance criteria; [rc1 wave plan](../superpowers/notes/2026-12-03-1.0.0rc1-wave-plan.md), Z1–Z5.
**Requirements**: All four acceptance criteria in #443, preserved below.
**Depends on:** All rc1 wave 1 phases 06.60–06.65 merged, including 06.62's `## Ordered-view permission class rename` section. Runs in wave 2 alongside 06.66 and 06.68; 06.66 is not a sequential prerequisite. Only this wave 2 phase edits the migration guide; complete before Phase 7.
**Settled scope:**
- Reorder the intro (adjusting its ordering explanation), grouped TOC, Who this is for, Step zero: run the checks, Silent breaks, area-ordered change sections, then experimental navigation last. Preserve every heading's text and level except the two expressly authorized renames below; do not introduce new grouping heading levels.
- Write the TOC as a list under bold area labels linking existing anchors, including useful third-level anchors. Guard that every second-level heading appears. Use #443's proposed mapping; refinements require maintainer approval.
- TOC mapping: Base template and settings contains the stock-bootstrap5 app section and developer-only manage diagnostics. Views and Python code contains link access hooks, child-link parent permissions, Resource manage registration, numbered column custom renderers, workflow validation/database alignment, dynamic Cancel, conditional groups/formset lifecycle, request authorization/Guardian configuration and the ordered-view rename. Templates and markup contains ordinary formset row cards, structured manage cards, header-icon suppression, object-detail values/help, action tooltips, presentation contracts, form ownership/theme adoption and form buttons. JavaScript contains modal completed-hide lifecycle; Downstream themes contains A downstream theme; Experimental contains Experimental navigation adoption. Entry/checklist sections remain above the areas.
- Rename "Generated breadcrumbs in stage 4" to "Generated breadcrumb links", and "Eight consumer changes in stage 3a" to "Link-consumer changes". Update their changelog/test references. Rewrite other process jargon in place, including the changelog's Roastery/Phase 06.31 line; update `test_link_access_docs.py` wording assertions without deleting assertions.
- Preserve inbound changelog and documentation anchors (47 distinct changelog anchors and 22 referring pages at the issue baseline), except updating references to the two authorized renamed headings. Preserve heading text/level contracts in `test_action_tooltip_docs.py`, `test_ancestor_docs.py`, `test_cancel_docs.py`, `test_conditional_migration_docs.py`, `test_delete_migration_docs.py`, `test_experimental_navigation_docs.py` and `test_label_mode_docs.py`.
- Preserve protected-delete recipe markers consumed by `tests/browser/protected-delete.cjs` and `protected_delete_server.py`, plus literal heading boundaries used by guide tests.
- Convert the 50 baseline bare issue references to full GitHub issue links. Explicitly document `cv_label_visible` → `cv_label_mode`; file 06.62's exact ordered-view rename section under Views and Python code.
- Change the guide's `CardAction` import from `crud_views.lib.view.card` to `crud_views.lib.view`, removing its temporary path exemption from 06.66's guard in coordination with that parallel phase.
**Acceptance criteria:**
1. A test resolves every changelog migration-guide anchor to a heading and verifies every second-level guide heading appears in the TOC.
2. All existing guide tests, including browser recipe tests, pass. Existing test edits are limited to authorized heading renames and reworded jargon; no assertion is deleted.
3. The #443 acceptance grep finds no Phase 06 identifiers, Roastery, D-number decisions, numbered-stage wording or repair-handoff text in the guide.
4. `mkdocs build --strict` passes.
**Out of scope:** Section rewrites beyond the authorized jargon/link/addition changes and requiring migration-guide links on changelog entries that currently lack them.
**Wave coordination:** This phase owns the guide; coordinate the single guard-exemption removal with 06.66. Preserve every wave 2 changelog addition when resolving shared headings.
**Plans:** 1/1 plans complete

Plans:
- [x] 06.67-01-PLAN.md — Reorder the guide, preserve migration contracts, add navigation guards and run acceptance checks

### Phase 06.68: Document the base template and layout contract, and warn on layouts without cv_content (W111) (#444) (INSERTED)

**Goal:** Projects can copy both required templates from the docs, and `manage.py check` warns when the configured layout's inheritance chain defines no `cv_content` block.
**Source:** [Issue #444](https://github.com/jacob-consulting/django-crud-views/issues/444) — authoritative decisions and acceptance criteria; [rc1 wave plan](../superpowers/notes/2026-12-03-1.0.0rc1-wave-plan.md), AA and AB.
**Requirements**: All four acceptance criteria in #444, preserved below.
**Depends on:** Rc1 wave 1 merged. Runs in wave 2 alongside 06.66 and 06.67; neither is a sequential prerequisite. Supplies the documented layout contract for the wave 3 tutorial rewrite (06.69); complete before Phase 7.
**Settled scope:**
- Add copy-paste versions of the site base template and `CRUD_VIEWS_EXTENDS` layout under `templates.md`'s existing "What to put in it" section. This is documentation, not a new stock layout shipped in the package.
- The site base loads `cv_config`, `cv_css` and `cv_js`, renders `cv_messages`, includes Font Awesome so icon-only actions are visible, and provides `block content`. Avoid example-only tags.
- The layout fills `content` and defines `cv_content`, `cv_filter`, `cv_header`, `cv_context`, `cv_paragraph`, `cv_breadcrumb` and `cv_navbar`, plus the `cv_heading` recipe. Phase 06.66 owns stable policy rows; this phase owns usage documentation.
- Implement Warning `crud_views.W111` next to E100 in `src/crud_views/lib/settings.py`: the `CRUD_VIEWS_EXTENDS` template defines no `block cv_content`, so views will render empty. Its hint lists the block set.
- Walk the Django template's full `ExtendsNode` chain looking for `cv_content`, accepting a layout that merely extends a parent defining it. Skip this check for non-Django engines or nonliteral parent names. Preserve E100's existing loading check.
- Keep `test_experimental_app.py` passing when its modal-shell layout lacks `cv_content`; adjust any clean-check assertion affected by the new warning. Protect downstream layouts that only extend `crud_views_<theme>/page.html`, whose checks run with `--fail-level WARNING`.
- Add an Added changelog entry for W111; preserve all wave 2 additions under shared headings.
**Acceptance criteria:**
1. Both copy-paste templates appear in `templates.md`; a test uses exactly those templates to render a stock list view with status 200 and nonempty content.
2. W111 fires when the entire layout chain lacks `cv_content`, and stays silent for the example layout and a child extending a parent that defines the block (Tabler/CoreUI pattern).
3. The full core suite passes, including `tests/test1/test_experimental_app.py`.
4. `mkdocs build --strict` passes.
**Out of scope:** Tutorial rewrite (06.69) and shipping a stock package layout.
**Wave coordination:** Phase 06.66 lists the blocks/tags as stable while this phase documents them; use the existing base-template section rather than introducing a new anchor dependency. Preserve all wave 2 changelog entries when merging.
**Plans:** 1/1 plans complete

Plans:
- [x] 06.68-01-PLAN.md — Document and render-test the template contract; add bounded W111 inheritance checks.

### Phase 06.69: Make the tutorial runnable part by part, with a checkpoint test (#445) (INSERTED)

**Goal:** A new user following Parts 1–6 in order has a working project at the end of each part, proved by checkpoint tests and a recorded manual walkthrough.
**Source:** [Issue #445](https://github.com/jacob-consulting/django-crud-views/issues/445) — authoritative decisions and acceptance criteria; [rc1 wave plan](../superpowers/notes/2026-12-03-1.0.0rc1-wave-plan.md), AC–AE.
**Requirements**: All four acceptance criteria in #445, preserved below.
**Verification:** [30/30 checks](phases/06.69-make-the-tutorial-runnable-part-by-part-with-a-checkpoint-te/06.69-VERIFICATION.md) and [5/5 acceptance tests](phases/06.69-make-the-tutorial-runnable-part-by-part-with-a-checkpoint-te/06.69-UAT.md) passed on 2026-12-29.
**Depends on:** Phase 06.68's documented base/layout templates, 06.66's `ListViewFilterFormHelper` re-export and 06.62's ordered-view class rename. Runs in rc1 wave 3 after wave 2, alongside 07, 07.1 and 07.2; numeric placement does not make it a prerequisite for Phase 07.
**Settled scope:**
- Introduce the project's `BreadcrumbMixin` adoption point in Part 1, using a `cv-sync` block linked to `project/views.py`. Part 1 also shows project URLs including `library.urls`, the home view, both templates from 06.68, admin login with `LOGIN_URL = "admin:login"` and `createsuperuser`; it must pass checks without W111.
- Part 2 uses a plain list table without a detail-link column, with every import shown. Part 3 cancels to the list and avoids forward references to Contract/PROTECT. Part 4 introduces detail and `UUIDLinkDetailColumn`, without `book_set` or book count before Book exists.
- Part 5 shows all imports and creates a user/grants model permissions through a short `manage.py shell` snippet, avoiding demo-only seed/grant commands. Import `ListViewFilterFormHelper` from `crud_views.lib.views`; change the matching library example and cv-synced tutorial lines together, removing this temporary path exemption from 06.66's guard.
- Part 6 provides complete Book CRUD views, the `home` URL needed by `CRUD_VIEWS_BREADCRUMB_PREFIX`, and the author book count.
- End each part with a collapsed "Checkpoint: your project after Part N" containing complete files marked `<!-- cv-tutorial: part-N path -->`. Keep existing `cv-sync` blocks.
- Add an example-suite test that builds a temporary `django-admin startproject` project per part, writes checkpoints 1…N and appends the tutorial settings block. Build the six projects once per test session.
- Run each project in its own subprocess: `manage.py check` fails on errors and W111, then migrate and use `django.test.Client` to load promised pages. Restrict `PYTHONPATH` to the installed package; do not load a second library-labelled project in the example suite's existing Django process.
- After text settles, regenerate screenshots with `scripts/generate_screenshots.py` against the example as alice, including `tutorial-author-delete.png`; screenshots must show the described protected/modal deletion behavior.
- If new translatable strings are added, use `task msg-make`, translate and `task msg-comp` to satisfy 06.61's guard. Preserve all wave 3 changelog entries when merging.
**Acceptance criteria:**
1. All six checkpoint projects pass in CI, and a deliberately broken checkpoint (such as Part 2 referencing detail) makes the test fail.
2. Record a manual walkthrough of the tutorial text loading every promised page in the phase summary.
3. `examples/bootstrap5/test_docs_sync.py`, `examples/bootstrap5/test_doc_links.py` and `mkdocs build --strict` pass.
4. No tutorial screenshot contradicts its text.
**Fallback:** If wave 3 timing requires deferral, the issue permits moving this work to 1.0.0 final. Rc1 then keeps 06.68's templates/W111 and adds a tutorial-index note that it shows the finished example and a step-by-step version is coming. No deferral is selected by this insertion.
**Out of scope:** Restructuring the example app.
**Wave coordination:** Runs alongside 07/07.1/07.2. Own the tutorial, its screenshots, the one library import/cv-sync update, checkpoint test and 06.66 guard-exemption removal; preserve shared changelog additions.
**Plans:** 5/5 plans complete

Plans:
**Wave 1**
- [x] 06.69-01-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 06.69-02-PLAN.md

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06.69-03-PLAN.md

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 06.69-04-PLAN.md

**Wave 5** *(blocked on Wave 4 completion)*
- [x] 06.69-05-PLAN.md

### Phase 7: Theme-surface stability policy

**Goal**: Theme authors can see exactly which names they may rely on at 1.0.0, and a test stops any public theme name
from shipping undocumented or being documented without existing.
**Source**: [Issue #446](https://github.com/jacob-consulting/django-crud-views/issues/446) — authoritative settled scope and acceptance criteria; [rc1 wave plan](../superpowers/notes/2026-12-03-1.0.0rc1-wave-plan.md), D3, Y1, Y4 and P2–P5. Updates existing plan 4, branch `docs/stability-theme-surface`.
**Entry prerequisite (updated 2026-12-02):** Complete Phase 06.59, [consolidated SonarQube cleanup #426](https://github.com/jacob-consulting/django-crud-views/issues/426), before starting Phase 07. Address all project findings together, including the main-branch backlog and still-relevant PR findings, with a verified fix or justified non-actionable disposition for every item and a fresh passing applicable quality gate (including new-code reliability A and security A). Verified completion evidence: [Phase 06.59 terminal report](phases/06.59-resolve-all-sonarqube-findings-before-phase-07-426/06.59-COMPLETION.md), [live issue426 completion receipt](https://github.com/jacob-consulting/django-crud-views/issues/426#issuecomment-7387990245), analysis `7dc59d45-7325-4d84-9b7d-1881baf8906f` at exact published `c0d54fa9f0cc641f9d7b399fe2e6b1c90cf75599`.
**Additional ordering:** Phases 06.30, 06.31, 06.40, 06.40.1 and 06.41 must settle before this freeze; inventory their final conditional-field, developer-diagnostic, object-navbar and bulk-action contracts, including the navbar class keys and owner-heading theme guidance from #384 and the bulk class keys from #387.
Phase 06.60 (#436) must also complete before this freeze; verify its rc1 runtime-error and naming-check fixes.
Phase 06.61 (#437) must also complete before this freeze; settle library translations and the catalogue CI guard.
Phase 06.62 (#438) must also complete before this freeze; settle public import paths, the ordered-down class name and the user-facing stability policy.
Phase 06.63 (#439) must also complete before this freeze; settle Django 6.1 coverage, rc tooling and release/security configuration.
Phase 06.64 (#440) must also complete before this freeze; verify the README quick start and documentation navigation/cleanup.
Phase 06.65 (#441) establishes non-blocking Tabler/CoreUI canaries before the contract freeze and through the rc period; its maintainer-owned theme prerequisites remain explicit.
Phase 06.66 (#442) must complete before this freeze; reuse its provisional definition and app-developer API/tag tiers, and empty/delete its `PENDING_PHASE_07` exemptions when classifying theme/extension names.
Phase 06.67 (#443) must complete before this freeze; preserve migration-guide anchors, heading/test contracts and the checklist-first structure.
Phase 06.68 (#444) must complete before this freeze; settle base-template usage documentation and W111 while preserving inherited downstream layouts.
Phase 06.69 (#445) runs alongside this phase in rc1 wave 3; its tutorial rewrite is not a sequential prerequisite for the theme freeze, and its issue-defined final-release fallback remains available.
Phase 06.42 must also settle before this freeze; include the theme data-prefix registration, template tag and JavaScript configuration contract from #391.
Phase 06.44 must also settle before this freeze; include the six CSS tokens with Bootstrap fallback behavior from #394.
Phase 06.45 must also settle before this freeze; include the namespace and tooltip-placement registrations and browser configuration contract from #398.
Phase 06.47 must also settle before this freeze; inventory the four bulk variant keys, bulk mode-key support and dedicated bulk button leaf from #400.
Stage 3b (Phase 06.51, #413) and stage 3c (Phase 06.52, #414) must settle in that order before this freeze; carry their final Guardian link, Cancel and public link-check contracts into the stability review.
Phase 06.53 (#418) must also settle before this freeze; include the corrected Guardian supplied-parent precedence and exact registered-target requirement in the public link-check contract.
Phase 06.54 (#419) must also settle before this freeze; include generated breadcrumb target-access checks, denied title-only items and preserved project-prefix/active-item behavior.
Phase 06.55 (#423) must also settle before this freeze; explicitly inventory and guard-classify its navigation Python/settings/tags/templates/contexts/class keys as experimental, preserving the minor-release migration and patch-compatibility policy without freezing them as stable.
Phase 06.56 (#425) must also settle before this freeze; inventory the final `crud_views_experimental` app ownership, opt-in integration and moved public paths while preserving the experimental compatibility policy.
Phase 06.58 (#430) must also settle before this freeze; inventory the stock tree's group class default and overridable visual styling while preserving the experimental compatibility policy.
**Depends on:** Phase 06.59, Phase 06.66, Phase 06.67, Phase 06.68, Phase 6.10, Phase 4, Phase 5
**Execution ordering:** Rc1 wave 3 after wave 2, alongside 06.69, 07.1 and 07.2. Phase 06.59 satisfies the SonarQube prerequisite; 06.66 supplies the three-way guard, provisional definition and template-tag table. Earlier completed phases below remain inventory inputs. Check-ID policy belongs to 07.1 and dependency floors to 07.2; issue #446 supersedes the older combined scope.
Include the cancel tag key, `Button(tag=...)` and form-leaf `cv_tag` contract from #275, and the settled request, protected-preview, Guardian and conditional/formset contracts from Phases 6.2–6.4.
Include the settled heading, object-detail ID/context and alias cleanup contracts from Phase 6.5.
Include the settled form ownership, label-mode registration, action-group and alert contracts from Phase 6.6.
Include the dynamic cancel defaults, origin query preservation and custom-template URL API settled by Phase 6.7.
Include the tooltip caption and visible-label rendering contracts settled by Phase 6.8.
Include the final protected-preview text, shared display-limit configuration and context/template contracts settled
by Phase 6.10, which supersede the protected-link portion of Phase 6.9.
Phase 06.18 must also settle before this freeze; include its public ancestor-policy configuration, settings,
diagnostics and migration contracts in the stability review.
Phases 06.19 to 06.22 must also settle before this freeze; include the `Table` sequence/actions behaviour (#337), the
`ViewSet` label fields (#338), the snippet context keys `view` / `parent_object` (#339) and the `viewset.E269` check id
(#341) in the stability review.
Phase 06.23 must also settle before this freeze; include the public `Icon` constants and the explicit header-icon
inheritance/suppression contract (#329).
Phase 06.24 must also settle before this freeze; include the opt-in compact formset declaration, responsive
rendering and nested composition contracts (#347).
Phase 06.32 must also settle before this freeze; include its transition metadata and
`workflow:transition-<variant>` class keys (#362) in the stability review.
Phase 06.33 must also settle before this freeze; include its manage template/context compatibility,
`manage:*` class keys and public requirement-description API (#366) in the stability review.
Phase 06.34 must also settle before this freeze; include its public access-trace contracts,
`CRUD_VIEWS_MANAGE_ACCESS_TRACE` setting and new `manage:*` outcome keys (#370) in the stability review.
**Parallel with:** Phase 06.69, Phase 07.1, Phase 07.2 (rc1 wave 3)
**Research/spec:** Settled by issue #446; use its category tiers and `get_icon_renderer(prefix)` primitive rather than reopening the prior helper/tier questions. Read the Phase 06.4, 06.5 and 06.6 PUBLIC-SURFACE handoff inventories; give every item a tier or explicitly record it as internal.
**Requirements:** STAB-01, STAB-02, STAB-03, STAB-04, STAB-06. Reword STAB-01..05 during execution as specified by #446; STAB-05 is delivered by Phase 07.2 and STAB-06 is unchanged.
**Settled scope:**
- Define stable, presentation, provisional and internal categories in `stability.md`; use 06.66's provisional definition. List concrete names once in the reference pages, without wildcards, and link their inventories from the policy.
- Stable Python registration/lookups include `register_button_classes`, `get_button_classes`, `register_icons`, `register_icon_library`, `get_icons`, `get_libraries`, `resolve_icon`, `register_assets`, `register_js_namespace`, `register_tooltip_placements`, `register_data_prefix`, `register_label_mode_defaults` and the new `get_icon_renderer`. Stable module surfaces include icons (`Icon`, `BOOTSTRAP_ICONS` and its named helpers), assets (`Asset`, `register_assets`), vendor (`vendor`, `VendorSpec`, `check_vendored`) and `crud_views.lib.pipeline.cv_sources`.
- All core/workflow class-key names and icon-key names are stable: minor releases may add but not rename/remove them. Default class values and icon glyphs are presentation, changeable in a minor release with a changelog note. `_REGISTRY` and `_get_default_button_classes` are internal; theme tests use public `get_button_classes`.
- Stable template filenames and documented contexts: `crud_views/modal/shell.html`, `crud_views/snippets/form_frame.html`, `crud_views/table/bootstrap5.html`, `crud_views/tags/alert.html`, `crud_views/tags/card.html`, `crud_views/tags/list_filter.html`, `crud_views/tags/list_filter.inner.html`, `crud_views/view_card.content.html`, `crud_views/tags/breadcrumb.html`, in addition to the already-listed navbar/bulk templates. Add missing context docs to `templates.md`; other leaf-template contexts are provisional.
- Stable JavaScript: modal `show/hide/setSize/onHidden`, tooltip `init/hide/dispose`, tab `init/dispose`, collapse `toggle` and alert `close` under `cv.adapters`; namespace/data-prefix registries; modal IDs `cv-modal`, `cv-modal-dialog`, `cv-modal-content`; documented JavaScript events, including `cv:formset:row-added`; and documented `data-cv-*` attributes.
- Core reserves `data-cv-*`; third-party apps use an app-named sub-prefix such as `data-cv-typeahead-*`. Internal attributes are `data-cv-access-results`, `data-cv-access-row`, `data-cv-access-trace`, `data-cv-guardian-policy`, `data-cv-trace-outcome`, `data-cv-trace-result`, `data-cv-trace-summary`, `data-cv-url`.
- Add public `get_icon_renderer(prefix)`, equivalent to `_get_renderers().get(prefix)`. Theme checks use existing `resolve_icon(value)` for `(prefix, name)` instead of `_icon_str` plus manual splitting. Tabler/CoreUI import changes belong to follow-up PRs the maintainer opens or approves.
- Extend 06.66's existing guard, rather than creating a separate `test_stability_doc.py`: compare reference tables and registries in both directions for `DEFAULT_ICONS`, `DEFAULT_BUTTON_CLASSES` plus workflow keys, `LEAF_KEYS`, `LOCATIONS` and registered template tags. Verify all nine stable template files exist. Empty and delete `PENDING_PHASE_07`; the guard must pass without it.
- Reword requirements during execution: STAB-01 category tiers/reference-only names; STAB-02 four categories; STAB-03 extension of the existing guard; STAB-04 the public icon primitive; STAB-05 assigned to 07.2. Keep STAB-06 unchanged.
**Success Criteria** (all five issue acceptance criteria):
1. Policy tiers every specified category, including the data-prefix rule. The guard rejects an unlisted registry key, nonexistent listed key, untiered tag or missing stable template; `PENDING_PHASE_07` no longer exists.
2. `templates.md` documents the context of each of the nine stable templates.
3. `get_icon_renderer` is public and tested. Tabler/CoreUI follow-up PR branches have no `_get_renderers` or `_icon_str` imports under src.
4. `.planning/REQUIREMENTS.md` STAB-01..05 reflect the agreed wording/split.
5. `theme.md` links what a theme may rely on, the theme part of #89 is closed, and `mkdocs build --strict` passes.
**Out of scope:** Check IDs (07.1), floors (07.2), AdminLTE architecture, blocking canaries (#434) and registry redesign.
**Wave coordination:** This phase owns the policy except 07.1's check-ID line and 07.2's floors section. Preserve all wave 3 changelog additions and the existing bulk/link-access/experimental-inventory policy tests. For new translatable strings, run `task msg-make`, translate and `task msg-comp`.
**Plans:** 4/4 plans complete; technical verification 19/19 and human UAT 2/2 passed on 2026-12-06. Ready for `$gsd-ship 07`.
**Wave 1**
- [x] 07-01-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 07-02-PLAN.md

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 07-03-PLAN.md

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 07-04-PLAN.md
**UI hint:** no (policy, tests and a bounded Python helper)

### Phase 07.1: Make system check IDs unique, document them on a check-ID page, and declare them stable (#447) (INSERTED)

**Goal:** Every system-check ID names one condition, a reference page lists every supported ID, and the policy promises that IDs are never renumbered or reused.
**Source:** [Issue #447](https://github.com/jacob-consulting/django-crud-views/issues/447) — authoritative decisions and acceptance criteria; [rc1 wave plan](../superpowers/notes/2026-12-03-1.0.0rc1-wave-plan.md), P1(a).
**Requirements**: All four acceptance criteria in #447, preserved below.
**Depends on:** Phase 06.67
**Execution ordering:** Rc1 wave 3 after wave 2, alongside 06.69, 07 and 07.2. Phase 06.67 supplies the grouped migration-guide TOC and guards. Phase 07 is parallel work, not a sequential prerequisite.
**Settled scope:**
- Investigate each reported collision: E210 in label-mode/action-menu checks; E211 and W291 within action-menu checks; W292 in buttons; E111 in ViewSet, breadcrumb, base-view and the check helper's default. Confirm whether sites represent distinct conditions before changing IDs; shared sites reporting one condition retain their ID.
- For genuinely different conditions, use `git log -S` to establish which registered first. That condition keeps its ID; each moved condition receives the next free number in its family. Record a decision for every reported pair/set; do not preselect replacements during insertion.
- Add a Breaking changelog entry and a migration-guide entry for each moved condition, explaining `SILENCED_SYSTEM_CHECKS` old → new. File new sections into 06.67's grouped TOC and satisfy its anchor/coverage guards.
- Add `docs/reference/check_ids.md` with every `viewset.*`, `crud_views.*`, `crud_views_guardian.*` and `crud_views_workflow.*` ID and its one-line meaning, plus a sidebar entry. Add a test comparing the page against IDs found in `src/` in both directions. Experimental navigation checks retain their separate inventory.
- Add one line to `stability.md` declaring check IDs stable, never renumbered or reused, and link the ID page. Message wording remains outside that promise.
**Acceptance criteria:**
1. No check ID represents two distinct conditions; the phase summary records each collision decision.
2. The reference page lists every in-scope ID; its guard rejects missing IDs and page entries absent from source.
3. Each moved ID has a Breaking changelog entry and migration-guide entry; all 06.67 guide tests pass.
4. The stable-ID policy is present and `mkdocs build --strict` passes.
**Out of scope:** Changing messages or severities beyond moved IDs, and converting settings type errors into check messages (1.0-final work).
**Wave coordination:** Phase 07 owns the remainder of `stability.md`; this phase adds its single check-ID line. Preserve all wave 3 changelog entries when resolving shared headings.
**Plans:** 1/1 plans complete

Plans:
- [x] 07.1-01-PLAN.md — Separate icon warning IDs, publish the guarded reference, and declare stable IDs

### Phase 07.2: Test the declared dependency floors in CI and document them (STAB-05) (#448) (INSERTED)

**Goal:** Every declared dependency floor is tested in CI and documented in the stability policy, including the Bootstrap version targeted by the templates.
**Source:** [Issue #448](https://github.com/jacob-consulting/django-crud-views/issues/448) — authoritative decisions and acceptance criteria; [rc1 wave plan](../superpowers/notes/2026-12-03-1.0.0rc1-wave-plan.md), P3(a).
**Requirements:** STAB-05
**Issue-local acceptance:** All three criteria in #448, preserved below.
**Depends on:** Nothing
**Execution ordering:** Rc1 wave 3 after wave 2, alongside 06.69, 07 and 07.1. No additional implementation prerequisite is stated in #448; numeric placement after 07.1 does not impose a sequential dependency.
**Settled scope:**
- Add one nox session installing the lowest declared versions of all direct dependencies with `uv pip install --resolution lowest-direct …`, on Django 4.2/Python 3.12, then run the full suite. Print the resolved versions as evidence.
- Run the session in CI, choosing and recording either a job in `.github/workflows/tests.yml` or a scheduled workflow if runtime demands it. Budget timeout and workers for the full suite: the readiness review's 329-test Pydantic subset passed, but the full floor suite exceeded ten minutes on four cores.
- Raise a floor only when a failing test demonstrates the need, and only to the lowest passing version. Update `pyproject.toml` and give every raised floor a changelog entry. Do not add dependency upper bounds.
- During planning, decide whether `crispy_floor` and `manage_report_floor` fold into the new session or remain separate. If the latter remains, preserve its `CV_MANAGE_SCHEMA_EXPORT_DIR` requirement. Do not silently drop either session's coverage.
- Add the resulting floor versions and Bootstrap template target to `stability.md`, delivering STAB-05. The declared versions must match what CI actually tests.
**Acceptance criteria:**
1. The floor session runs in CI and passes; its log shows the resolved lowest versions.
2. Every floor in `pyproject.toml` is the tested CI version, and every raised floor has a changelog entry.
3. The stability policy lists the floors, including Bootstrap.
**Out of scope:** Raising floors without a failing-test justification and adding upper bounds.
**Wave coordination:** This phase owns the policy's floors section while Phase 07 owns the remainder except 07.1's check-ID line. Preserve all wave 3 changelog additions under shared headings. Implementation files are `noxfile.py`, the selected CI workflow, `pyproject.toml`, `stability.md` and `CHANGELOG.md`.
**Plans:** 4/4 plans complete; independent verification passed 19/19 on 2026-12-06. Hosted dependency-floors job [146006277419](https://github.com/jacob-consulting/django-crud-views/actions/runs/47625608412/job/146006277419) passed; draft PR [#463](https://github.com/jacob-consulting/django-crud-views/pull/463).

Plans:
**Wave 1**
- [x] 07.2-01-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 07.2-02-PLAN.md

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 07.2-03-PLAN.md

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 07.2-04-PLAN.md

### Phase 07.3: Render stock card actions without filled buttons and document the emphasis rule (#466) (INSERTED)

**Goal:** The stock card list renders no filled button inside a card, its lead action stays visually distinct, and the button reference states the emphasis rule for themes and projects.
**Source:** [Issue #466](https://github.com/jacob-consulting/django-crud-views/issues/466). Its fixed decisions are planning inputs, not questions to reopen.
**Requirements:** All six acceptance criteria in #466, preserved below; no new stable API or enforcement contract.
**Depends on:** Phase 7
**Scheduling:** Prefer landing before Phase 8's rc1 cut to keep the old pattern out of launch demos and references. This presentation change is neither breaking nor an rc1 blocker; Phase 8 gains no hard dependency.
**Fixed scope:**
- Change only four stock values: `card:primary` to `btn btn-outline-primary btn-sm`; `card:secondary`, `card:danger` and `card:menu-toggle` to `btn btn-outline-secondary btn-sm`. Keep `card:tertiary` and all non-card defaults unchanged.
- Keep `variant="primary"` in card examples and demos. Variants remain semantic; the class table controls emphasis by location. Repeated list/card actions are unfilled; a container declares at most one primary, with none allowed. Filled buttons belong to page-level regions, including form submits and toolbars where a theme fills `context:primary`.
- Add an Emphasis subsection under Variants in `docs/reference/buttons.md`, identify the stock bulk toolbar as the deliberate exception and link `bulk_actions.md`. The rule is Presentation-tier guidance, not checked today; do not change `stability.md` or promise it will never be checked.
- Update the class table and the three filled-card customization examples in `buttons.md`/`theme.md`. Add a Changed changelog entry with the four-value setting that restores the old look; no Breaking entry or migration-guide edit.
- Update existing literal assertions/card goldens and add one stock-card rendering regression test rejecting the `btn-primary` class token inside cards with a primary lead action.
**Acceptance criteria:**
1. `get_button_classes()` returns the four specified values; `card:tertiary` and every non-card key are unchanged.
2. With real Bootstrap in a browser, `examples/bootstrap5/card_view` shows no filled button inside a card, and Details remains distinguishable from Edit.
3. The new regression test fails when `card:primary` is restored to `btn btn-primary btn-sm`.
4. The Emphasis subsection, class table and three customization examples agree with the rule; `mkdocs build --strict` passes.
5. CHANGELOG has the Changed entry and restore setting; `docs/migrating-1.0.md` is untouched.
6. The full suite passes; the diff touches no template and no Python outside `button_classes.py` and tests.
**Out of scope:** Python APIs/class keys/markup, bulk buttons (#400 D-03), `form:delete`, enforcement/system checks (separate #467 for 1.1.0), rendered-page primary counts and theme-repository changes. Downstream theme class updates are separate work.
**Coordination:** Preserve concurrent changelog additions. Wording, regression fixture/file and golden-update method remain implementation choices within #466's fixed decisions.
**Plans:** 1/1 plans complete; technical verification 8/8 and human UAT 2/2 passed on 2026-12-06. Ready for `$gsd-ship 07.3`.

Plans:
- [x] 07.3-01-PLAN.md — Outline stock card actions, align emphasis documentation, and verify rendering and preservation.

### Phase 07.4: Showcase CoreUI and Tabler with screenshots in the theming docs and example app (#470) (INSERTED)

**Goal:** Visitors discover CoreUI and Tabler through a public Theming showcase and the custom-theme reference, both introducing Acme Roasters and displaying the same four screenshots with source and live-demo links.
**Source:** [Issue #470 — GSD handover](https://github.com/jacob-consulting/django-crud-views/issues/470#gsd-handover); [local issue text](../superpowers/notes/1.0.0rc1-issue-drafts/07.4.md). The maintainer approved the screenshot showcase on 2026-12-07. Carry all eight fixed decisions and acceptance criteria into planning without reopening them absent a concrete conflict.
**Requirements:** All eight acceptance criteria in #470; documentation and example presentation only, with no new theme API contract.
**Depends on:** Phase 7
**Scheduling:** After 07.3 and before Phase 8 in the phase 7 sequence. Preserve ongoing 06.69 tutorial verification and Phase 8's existing release gates.
**Fixed scope:**
- Reuse `/theming/` and `theming-index`; make the showcase public and promote it to a direct top-level **Theming** item, replacing **UI → Theme**. Keep the home-page catalogue entry discoverable and update its copy.
- Lead with **See what you can build with django-crud-views**, the exact approved two-sentence Acme Roasters introduction in #470, and the invitation to explore both themes and their source.
- Give CoreUI and Tabler equal prominence, side by side on desktop and stacked on mobile, with introductions, **Try the CoreUI/Tabler demo** and **Explore on GitHub** actions linking the four URLs in #470.
- Capture two real screenshots per theme: populated **Order detail** as the lead and **Orders overview** as the supporting image. Use the same seeded order/state, matching viewport sizes and colour modes; do not substitute dashboard images or stage new app functionality.
- Show all four images in both the example and `docs/reference/theme.md`, with captions, meaningful alt text and full-size links; no carousel or tabs. Serve optimized repository assets with each site and retain a manual capture note.
- Add **Look beyond the theme** and **Build your own theme** explanations, downstream Show code guidance, existing theme/template/button/icon reference links, demo credentials and concise Render wake-up/reset information. Keep introductory content ahead of developer/source panels.
- Put the compact documentation showcase near the start of `theme.md`; replace stale future-demo wording in `theme.md` and `templates.md`, with the latter linking to the showcase. Preserve technical-reference anchors.
- Update the obsolete Tabler placeholder, catalogue/navigation integration, relevant tests and translations using existing conventions. Keep implementation bounded to the existing Bootstrap example and docs; no theme registry, runtime theme switching, embedded demos, new UI dependencies or downstream changes.
**Acceptance:** Public access and a single top-level destination; approved copy and all four external links; the same four real captures in both locations; readable desktop/mobile layouts, alt text and enlargement; locally served assets and capture notes; accurate explanations/access guidance; no stale placeholder/reference wording; relevant example tests and strict docs build passing plus human visual review. See #470 for the full checkable criteria.
**Left to the builder:** Exact spacing/breakpoints, representative seeded order, image format and paths, and simple shared capture/asset handling. The screenshot count, screen choices, lead image and documentation reuse are settled.
**Plans:** 3/3 plans complete; planning complete and independently verified.

Plans:
**Wave 1**
- [x] 07.4-01-PLAN.md — Real captures, public gallery and shared local assets.

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 07.4-02-PLAN.md — Root navigation, learning guidance and German translations.

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 07.4-03-PLAN.md — Documentation gallery, publication checks and final acceptance.

### Phase 07.5: Report concurrent workflow transitions as refusals (#483) (INSERTED)

**Goal:** When django-fsm detects a concurrent state change, the workflow form explains the conflict and the winning transition keeps its state and history. Projects can opt in with `ConcurrentTransitionMixin` without a migration.
**Source:** [Issue #483 — GSD handover](https://github.com/jacob-consulting/django-crud-views/issues/483#gsd-handover). The 13 decisions are settled. Proceed directly to planning.
**Requirements:** All nine acceptance criteria in #483.
**Depends on:** Phase 7
**Scheduling:** Land before 1.0.0 final. Phase 8's rc1 release gates stay unchanged.
**Fixed scope:**
- In `_run_transition`, import `ConcurrentTransition` lazily and catch it only around `object.save(using=using)`. Raise `_WorkflowRefusal` immediately with the original cause and no intervening query. Reuse the view's existing rollback and form redisplay path.
- Use a guarded `Campaign` proxy and two instances of one row on SQLite to exercise conflicts without threads. Keep the existing unguarded fixtures and tests.
- Leave locking to django-fsm. Exclude new settings, checks, row locks, version columns, core form-view changes, PostgreSQL CI and external skill edits. `run_transition` stays provisional.

**Success Criteria** (issue #483):

1. A guarded conflict shows “This object was changed in the meantime.” on `transition` with fresh choices, HTTP 200 on a page and 422 in a modal. The losing request adds no history, success message or `cv_on_commit` callback.
2. `run_transition` raises `ValidationError` with code `concurrent_transition` and preserves the original cause. Only the winner's state and single history record remain.
3. Unguarded models retain their behavior and query counts. Both transitions still run and existing workflow tests pass unchanged.
4. Other save errors and all transition-method and hook exceptions, including their own `ConcurrentTransition`, still propagate.
5. The workflow reference recommends the mixin in Basic Usage and explains its guarantees and all limits in decision 7 under Concurrent transitions. Update the refusal rules, link from the request lifecycle and verify the project-side form save example.
6. The Bootstrap example's `Campaign` puts `ConcurrentTransitionMixin` first.
7. Remove `WorkflowModelMixin.state_increment()` before the API freeze and guard its absence in the public API test.
8. Record the removal, behavior change and documentation addition in the changelog. Cover both caller migrations in `docs/migrating-1.0.md` per decision 12.
9. Include the new message in the German workflow catalogue.

**Plans:** 4/4 plans complete

Plans:
**Wave 1**
- [x] 07.5-01-PLAN.md — Report guarded save conflicts through the helper and workflow form, verify refreshed actions and translate the message (wave 1).
- [x] 07.5-02-PLAN.md — Opt the Bootstrap Campaign into state comparison and remove the unused model method (wave 1).

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 07.5-03-PLAN.md — Show conflicts when no workflow actions remain and test the project update recipe (wave 2).

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 07.5-04-PLAN.md — Publish the tested recipe, concurrency limits, release notes and migration steps, then run the integrated checks (wave 3).

### Phase 8: Cut 1.0.0rc1 and launch it with the themes, Extensions and the skill (#449)

**Goal:** Publish rc1 from a verified main commit, align the themes, Extensions and skill releases, then announce it and start the at-least-six-week rc period.
**Source:** [Issue #449](https://github.com/jacob-consulting/django-crud-views/issues/449) — authoritative decisions and acceptance criteria; [rc1 wave plan](../superpowers/notes/2026-12-03-1.0.0rc1-wave-plan.md), R1–R4, ecosystem launch and after-rc1 sections.
**Requirements:** All five agent/PR and three maintainer/manual acceptance criteria in #449, preserved below.
**Depends on:** Phase 06.60, Phase 06.61, Phase 06.62, Phase 06.63, Phase 06.64, Phase 06.65, Phase 06.66, Phase 06.67, Phase 06.68, Phase 06.69, Phase 7, Phase 07.1, Phase 07.2
**Execution ordering:** Rc1 wave 4, alone, after waves 1–3 have merged. Phase 06.63 supplies prerelease version tooling. The release PR and subsequent maintainer launch steps are distinct; roadmap creation does not perform publication.
**Agent/PR scope:**
- Add one shared helper such as `tests/test1/changelog.py: current_release_section()` returning the first second-level changelog section. Replace every direct `## Unreleased` lookup in tests so later rc/final cuts require no repeated test edits.
- Rename Unreleased to dated `1.0.0rc1`, retaining 06.59's Maintenance entry. Run `bump-my-version bump --new-version 1.0.0rc1 --no-tag` to update `pyproject.toml`, `src/crud_views/__init__.py`, `docs/index.md` and `README.md`; keep Development Status Beta until final. Do not tag the phase branch.
- Add reusable manual script `scripts/crawl_example.py`, booting the seeded example and logging in as seeded users. Crawl same-origin links to depth three, excluding logout/admin and destructive requests. Report every 4xx/5xx, JavaScript console error and template-error marker; exit nonzero for 5xx or JavaScript errors. Keep it for rc2/final rather than adding a CI job.
- Rerun and record readiness gates on the release commit: full core/example suites including tutorial checkpoints; Ruff lint/format checks; strict docs build; crawl; import/guard tests; and 06.65's downstream canary. Record every B1–B12 readiness item as satisfied or explicitly waived.
- Build locally with `uv build`, validate with `scripts/check_dist.py`, install the wheel in a fresh project and run the actual README quick start before any tag. No TestPyPI step.
**Maintainer launch steps after merge, in order:**
1. Tag the merge commit on main as `v1.0.0rc1` and push it. This intentionally triggers trusted PyPI publishing and public Render demo deployment; do not tag a pre-squash branch commit.
2. Activate Read the Docs version `v1.0.0rc1`; preserve README `/en/latest/` links until final.
3. Create GitHub release `v1.0.0rc1`, marked pre-release, with the changelog section and migration-guide link.
4. Release Tabler/CoreUI, plus AdminLTE only if the maintainer's architecture decision retains its current design. First merge public-icon-helper follow-ups, `CRUD_VIEWS_SPEC` overrides and the Tabler test fix. Replace core-main Git installs in theme nox/demo requirements with rc1 and require `>=1.0.0rc1`, satisfying each theme's release-floor checker.
5. Test Extensions against rc1: record compatibility if unchanged, otherwise raise its floor and release. Update the Extensions skill requirement line.
6. Release the `django-crud-views` skill plugin as semver `1.0.0-rc.1` (jacob-consulting/skills#3), matching package `1.0.0rc1`.
7. Announce once ecosystem work is done. The rc period lasts at least six weeks from the core tag.
**Acceptance criteria — agent/PR:**
1. No test reads `## Unreleased` directly; the full suite passes after the changelog cut.
2. All four version files say `1.0.0rc1`; the phase branch carries no tag.
3. A fresh project installed from the locally built wheel runs the README snippet.
4. The crawl script exists and its release-commit run shows no 5xx or JavaScript errors.
5. All B1–B12 readiness items are ticked or explicitly waived, with gate evidence recorded.
**Acceptance criteria — maintainer/manual:**
1. The tag is on the main merge commit, publication passes and `pip install --pre django-crud-views==1.0.0rc1` works.
2. The Read the Docs version and GitHub pre-release exist, and the demo runs rc1.
3. Compatible theme releases, the Extensions result and skill plugin `1.0.0-rc.1` are complete before announcement.
**Out of scope:** Final 1.0.0 and its later classifier, SECURITY.md, stable-link and backlog changes after the rc period.
**Plans:** 2/4 plans executed

Plans:
**Wave 1**
- [x] 08-01-PLAN.md
- [x] 08-02-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*
- [ ] 08-03-PLAN.md

**Wave 3** *(blocked on Wave 2 completion)*
- [ ] 08-04-PLAN.md

### Phase 08.1: Check access on built-in table links by default (#487) (INSERTED)

**Goal:** For 1.0.0rc2, show the same child and detail links in a table as the corresponding actions would offer to the same user for each row. Keep the row's data readable when access is denied.
**Source:** [Issue #487 — approved GSD handover](https://github.com/jacob-consulting/django-crud-views/issues/487#gsd-handover), 2026-12-21. Carry D-01–D-10 into planning. Reopen a decision only if a concrete conflict appears.
**Requirements:** All six [acceptance criteria in #487](https://github.com/jacob-consulting/django-crud-views/issues/487#acceptance-criteria).
**Depends on:** Phase 8

**Fixed scope**

- **D-01–D-03** Give `LinkChildColumn`, `LinkDetailColumn` and `UUIDLinkDetailColumn` a keyword-only `check_access=True`. Follow the action's rendering-view rules even when no action is configured. Use `_known_link_ancestors` and `_link_access` to check known ancestors, then target permission, then state. Skip state on permission denial. Leave request authorization, URL helpers, project-generated links and the parent permission hook in #488 outside this phase.
- **D-04–D-05** In `LinkChildColumn.render()`, resolve the child name and key like the child card action. Pass `obj=None` and `immediate_parent=record` so the collection state hook receives the row. In `LinkDetailColumnMixin.get_url()`, check the registered detail view with the row as its object and the hosting view's known ancestors. Return `None` on denial so django-tables2 keeps the formatted value.
- **D-06–D-07** On child denial, skip the normal template and use the target's `cv_get_inaccessible_actions()`. For `hide`, render nothing. For `disable`, render `crud_views/columns/child_disabled.html` with the usual child context including `record` and `verbose_name_plural`, plus `cv_disabled_reason` and no destination URL. Use Django template overrides and omit a per-column disabled-template option.

**Success Criteria** (D-08–D-10 and issue #487):

1. In a table with allowed and denied rows, including a nested target, child links match `ChildContextButton` and the child `CardAction`. Detail links match the detail row action.
2. Neither permission nor state denial produces an anchor in either mode. Detail cells preserve their values, including the short UUID and full UUID title. Disabled child cells show the plural label in a span with `data-cv-disabled="permission"` or `data-cv-disabled="state"`.
3. Test both `template_code` and `template_name` for allowed and denied child cells and a downstream override of the disabled template. No denied cell receives a previous row's URL.
4. With `check_access=False`, each column retains rc1 rendering, including custom templates, with no access check or extra query. Preserve existing URL generation and missing-view behaviour.
5. Measure incremental queries per rendered row for core and Guardian, including rows whose grants another action already loaded. Reuse the row, known ancestors and existing Guardian grants without fetching ancestors or adding a decision cache.
6. Document defaults, opt-out and template overrides in `docs/reference/list_view.md` and `templates.md`. Update the exceptions in `link_access.md`, `card-list-view.md` and `guardian.md`. Include `check_access=False` in both the `### Breaking` entry in `CHANGELOG.md` and `docs/migrating-1.0.md` before 1.0 final.

**Plans:** 3/3 plans complete

Plans:
**Wave 1**
- [x] 08.1-01-PLAN.md — Check detail and UUID links while preserving values, inheritance and opt-out (wave 1)

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 08.1-02-PLAN.md — Match child controls and isolate disabled template context on each row (wave 2)

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 08.1-03-PLAN.md — Measure rendered query costs and publish tested reference and migration guidance (wave 3)

### Phase 08.2: Let nested collections decide link permission by parent (#488) (INSERTED)

**Goal:** On the same project list, show a user the Documents link for a project they edit and withhold it for a project where they are a guest. The destination can decide from the row even when the page has no current project.
**Source:** [Issue #488 — approved GSD handover](https://github.com/jacob-consulting/django-crud-views/issues/488#gsd-handover), 2026-12-21. Carry D-01–D-10 into planning. Reopen a decision only if a concrete conflict appears.
**Requirements:** All five [acceptance criteria in #488](https://github.com/jacob-consulting/django-crud-views/issues/488#acceptance-criteria).
**Depends on:** Phase 8 core publication (`v1.0.0rc1`). On 2026-12-22 the maintainer approved executing 08.2 while the separate Phase 8 launch checkpoint remains open.
**Release:** Ship in 1.0.0rc2 alongside the separate table link checks from Phase 08.1 (#487).

**Fixed scope**

- **D-01–D-03** Add the public classmethod `CrudView.cv_has_access_for_parent(cls, user, parent_obj) -> bool`. For `cls.cv_viewset.has_parent and not cls.cv_object`, its answer replaces the destination's own permission check. The default calls `cls.cv_has_access(user, None)` once. Overrides can call `super()` to combine rules. Cover nested lists, card lists, creates, forms and bulk views with any key. Preserve #407, including the `cv_has_access` signature and its use for object targets and top-level collections.
- **D-04–D-06** Dispatch once in `CrudView._cv_link_permission` in `src/crud_views/lib/view/base.py` after existing actor and ancestor checks. Pass the supplied immediate parent directly, including with provider `"none"`. Keep permission before state and avoid new lookups, caches, context variables and consumer-specific branches.
- **D-07–D-08** Guardian lists that delegate to core inherit the hook after actor admission. Nested Guardian creates still use only `cv_create_has_access(user, rendering_view, parent_obj)` for their own permission. Preserve the parent-only Guardian Cancel bypass for non-create views. Leave request authorization, #489, URL generation, ancestor providers and presentation policy unchanged.

**Success Criteria** (D-09–D-10 and issue #488):

1. Without an override, link decisions and query counts stay unchanged, including existing `cv_has_access` overrides, object and top-level targets and the Guardian exceptions.
2. With one user and two parent rows, `check_link_access()`, buttons, card actions, the permission filter and the checked `LinkChildColumn` agree on permission. Verify parent identity, the column opt-out, nested create, a custom-key collection and an override that allows a link when `cv_has_access(user, None)` would deny it.
3. A missing parent or failed gate denies access before the hook runs. An override cannot bypass a gate.
4. A refusal returns `LinkAccess.DENIED_PERMISSION` and skips state. On success, full checks pass the same parent to `cv_action_enabled(user, parent_obj)` and return `LinkAccess.DENIED_STATE` if it refuses. Permission-only checks always skip state.
5. Record the additive hook in the changelog and public API inventory. Document the default, replacement semantics, Guardian exception, project example and migration from #407 in the link-access and nested-view references. Explain that the hook governs links only and the destination must enforce the same rule on requests.

**Plans:** 3/3 plans complete

Plans:
**Wave 1**
- [x] 08.2-01-PLAN.md — Let nested collections decide link permission per parent and verify shared controls, Guardian exceptions and query counts.

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 08.2-02-PLAN.md — Publish the tested Documents example, request boundary, #407 migration and additive API entry.

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 08.2-03-PLAN.md — Link five control and theme references to the example and verify the full phase.

### Phase 08.3: Plain views: a public request check after the ancestor guard (#489) (INSERTED)

**Goal:** Give projects a public hook on `CrudView` to authorize a request after the ancestor guard passes and before the handler runs. Projects can then check the parent or action object without calling private methods.
**Requirements:** [Issue #489 and its five acceptance criteria](https://github.com/jacob-consulting/django-crud-views/issues/489#acceptance-criteria).
**Depends on:** Phase 8

The [approved handover](https://github.com/jacob-consulting/django-crud-views/issues/489#gsd-handover)
names the hook `cv_check_request()`. It defaults to `None`. The framework enforces action state
independently. Ship both changes together in 1.0.0rc2 with a breaking change entry and migration guidance.

**Success Criteria** (issue #489):

1. On plain list, detail, create, update, delete, action, bulk and modal requests, the hook runs exactly once after the ancestor guard passes and before the handler runs.
2. The documented order of the hook, `has_permission()` and Guardian checks prevents duplicate state checks.
3. On plain views and newly covered Guardian lists, a false `cv_action_enabled` result returns 403 on supported GET and POST requests without avoidable object reloads.
4. When the hook returns a response or raises an exception, the access trace identifies the hook and its source in a named step.
5. The stability inventory includes the hook. `action_enabled.md`, `nested.md` and the migration guide explain its use.

**Plans:** 4/4 plans complete across 3 waves

Plans:
**Wave 1**
- [x] 08.3-01-PLAN.md — Add the request hook and independent state enforcement. Test call order, supported methods and query costs.

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 08.3-02-PLAN.md — Identify the stopping hook in access traces and preserve earlier decisions and synthetic GET limits.
- [x] 08.3-03-PLAN.md — Publish and test the permissions guide, recipes, request lifecycle, FAQ links and stable hook inventory.

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 08.3-04-PLAN.md — Update five specialist references, verify all six links to the guide and pair the rc2 release notes with migration guidance.

### Phase 08.4: Discover registered ViewSets for project checks (#492) (INSERTED)

**Goal:** Let a Django system check find every registered view missing a project access mixin, including views imported only by an included URLconf, without listing ViewSets by name.
**Requirements:** [Issue #492, approved handover D-01–D-09](https://github.com/jacob-consulting/django-crud-views/issues/492#gsd-handover)
**Depends on:** Phase 8
**Release:** 1.0.0rc2

Keep URL discovery separate from the registry snapshot. Projects own their access rules and exemptions.
Keep passive URL inspection and registry mutation private. Defer the test helper and leave request handling unchanged.

**Success Criteria** ([five acceptance checks](https://github.com/jacob-consulting/django-crud-views/issues/492#release-and-acceptance-checks)):

1. `ViewSet.registered()` returns the original ViewSets, including subclasses, in a tuple ordered by registration. It takes the snapshot under the registry lock without loading URLs. Later registrations appear only in subsequent snapshots. `checks_all()` reuses it and duplicate names still fail.
2. `crud_views.checks.url_configuration_loaded()` takes no arguments and reports whether Django could traverse the root and included URL patterns. Missing configuration or a failed import returns `False`. The private `load=False` mode avoids imports.
3. The executable project check finds a view missing its mixin on an unlisted ViewSet through an included URLconf. It accepts a protected view added to an existing ViewSet, exempts stock manage views, reports discovery failure separately and runs without queries in the test fixture.
4. Guardian composition and bulk checks each call the public URL helper before taking a public snapshot. Each reports its existing diagnostic (`E001` or `W002`) when run first, preserving the message, hint and object.
5. The stability inventory lists both APIs as stable. The reference example, changelog and skill references agree on the signatures, discovery order and scope.

**Plans:** 2/2 plans complete across 2 waves

Plans:
**Wave 1**
- [x] 08.4-01-PLAN.md — Add public URL discovery and registry snapshots. Test both Guardian checks independently on their first call.

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 08.4-02-PLAN.md — Run the documented project check and verify the stable rc2 signatures, changelog and companion skill references.

### Phase 08.5: Reserve E332 and E333 for the datetimepicker extension (#476) (INSERTED)

**Goal:** Reserve `crud_views.E332` and `crud_views.E333` for `crud_views_widget_datetimepicker` so projects can keep their existing `SILENCED_SYSTEM_CHECKS` entries.
**Requirements:** [Issue #476, GSD handover D-01–D-06](https://github.com/jacob-consulting/django-crud-views/issues/476#gsd-handover)
**Depends on:** Phase 8
**Release:** 1.0.0rc2

Start from [12643b02](https://github.com/jacob-consulting/django-crud-views/commit/12643b02e35bc8380b57fbe00f292d3956250494).
Keep the change to documentation, inventory tests and the changelog. Leave runtime code, core warnings and the extension unchanged.

**Success Criteria** ([four acceptance checks](https://github.com/jacob-consulting/django-crud-views/issues/476#acceptance-checks)):

1. List each reservation once with its owner and condition between “Workflow dependencies” and “Writing a project check”. Keep the Phase 08.4 example executable. The core inventory skips the reservations and still reads subsequent core rows.
2. Detect a reserved ID in core source and in a core reference row independently. Report both collisions when the same ID appears in both places.
3. Reject missing, duplicate or malformed reservations and blank cells. Verify that “The rule” in the stability policy forbids assigning reserved IDs to core checks.
4. Add the handover's Maintenance entry under Unreleased. Preserve the rc1 alias migration and its release-specific test. Run the focused tests, full pytest suite, strict MkDocs build and Ruff.

**Plans:** 1/1 plans complete in 1 wave

Plans:
- [x] 08.5-01-PLAN.md — Document the two datetimepicker reservations, reject core reuse and verify the Unreleased entry alongside the rc1 migration.

### Phase 08.6: Inaccessible actions: hide for a permission refusal, disable for a state refusal (#494) (INSERTED)

**Goal:** Let a project declare once, per ViewSet or per view that a control is hidden when the user lacks the permission and shown disabled when only the state refuses, wherever the package renders a link to the target.
**Requirements:** [Issue #494, GSD handover D-01–D-14](https://github.com/jacob-consulting/django-crud-views/issues/494#gsd-handover)
**Depends on:** Phase 8
**Release:** 1.0.0rc2

Line numbers in the handover refer to [5198b879](https://github.com/jacob-consulting/django-crud-views/commit/5198b879c654f84abe8b9d038cd57751f748f56b).
Accept a mapping with the keys `permission` and `state` next to `"hide"` and `"disable"` on the view, the ViewSet and the setting. Change no default and nothing for a declared string.
Leave request checks, detail-link columns, `check_access=False`, the bulk toolbar, the access trace and the leaf template contract unchanged. Update the companion skill in `jacob-consulting/skills` as its own change (D-13).

**Success Criteria** ([six acceptance checks](https://github.com/jacob-consulting/django-crud-views/issues/494#acceptance-checks)):

1. Resolution: for the four mappings and both strings, `cv_resolve_action` and `cv_get_inaccessible_action_mode()` agree for both reasons. A usable action is unchanged, the result is idempotent and nothing is mutated. An override of `cv_get_inaccessible_actions()` decides both.
2. Layers and validation: a mapping takes effect on the view, the ViewSet and the setting, and a higher layer replaces a lower one whole. A missing key, an extra key, a wrong value and an empty mapping each fail `viewset.E207`, the ViewSet's validation and `crud_views.E104`, with the key or value in the message.
3. Rendering parity: with `{"permission": "hide", "state": "disable"}` a user without the permission gets no control and a user whose state is refused gets a disabled one with `data-cv-disabled="state"`; the reverse mapping does the reverse. Cover the context toolbar, list rows, action menus, own and child card actions and child table links.
4. Strings unchanged: every existing test passes without an edited expectation. `ManageView`'s action stays hidden when the project setting is `"disable"` or a mapping.
5. Manage page: a mapping is shown as its two entries with the correct provenance on the ViewSet and on a view, and the export carries it as a value.
6. Documentation, example and skill: the reference shows the mapping on all three layers and the new method, with published code fences covered by tests. Update the stability inventory, the `### Added` entry under Unreleased, the `disabled_actions` example with its tests, and the skill.

**Plans:** 6/6 plans complete

Plans:
**Wave 1**
- [x] 08.6-01-PLAN.md — Resolution by reason on the view: shared helper, `viewset.E207`, getter and `cv_get_inaccessible_action_mode()` (AC-1)

**Wave 2** *(blocked on Wave 1 completion; plans run in parallel)*
- [x] 08.6-02-PLAN.md — ViewSet and setting layers with validation messages, manage page and export tests (AC-2, AC-5)
- [x] 08.6-03-PLAN.md — Rendering parity: child table links ask by reason; toolbar, list rows, menus and card actions (AC-3)
- [x] 08.6-04-PLAN.md — `disabled_actions` example: `TicketDuplicateView`, charlie, tests, feature entry, German catalog (AC-6)

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 08.6-05-PLAN.md — Reference page with tested fences, secondary pages, stability inventory and changelog (AC-6)

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 08.6-06-PLAN.md — Companion skill as its own change, phase gate, dependency floors and theme evidence (AC-4, AC-6, D-13, D-14)

### Phase 08.6.1: issue 507 (INSERTED)

**Goal:** Help developers locate an unreadable `cv_inaccessible_actions` value by naming the action or view in the warning and the strict-mode error.
**Requirements:** [Issue #507, GSD handover D-01–D-04](https://github.com/jacob-consulting/django-crud-views/issues/507#gsd-handover)
**Depends on:** Phase 08.6
**Release:** 1.0.0rc2

**Success Criteria** ([issue acceptance checks](https://github.com/jacob-consulting/django-crud-views/issues/507#acceptance)):

1. Both diagnostics use `cv_action_key` then `cv_key` for actions, omitting the label if neither is available. Child table links and direct mode queries name the target view class.
2. All three callers warn with `using mode 'hide'` when strict mode is off. A direct query makes no claim about hiding a control.
3. Tests cover each caller in both strict modes and the action key fallbacks. Validation, rendering, exception behaviour and warning counts stay unchanged.
4. `CHANGELOG.md` records the change under `[Unreleased]`.

**Plans:** 1/1 plans complete

Plans:
- [x] 08.6.1-01-PLAN.md — Name actions and views in runtime diagnostics, test both strict modes and record the fix (#507).

### Phase 08.6.2: issue 506 (INSERTED)

**Goal:** Make the reference, FAQ and companion skill describe how the target view handles permission and state refusals for child links and manually placed actions.
**Requirements:** Issue #506, D-01, D-02, D-03, D-04, AC-1, AC-2, AC-3, AC-4
**Source:** [Issue #506, approved GSD handover D-01–D-04](https://github.com/jacob-consulting/django-crud-views/issues/506#gsd-handover)
**Depends on:** Phase 08.6.1
**Release:** 1.0.0rc2

**Success Criteria** ([four acceptance checks](https://github.com/jacob-consulting/django-crud-views/issues/506#acceptance-checks)):

1. The three skill passages describe how `LinkChildColumn` checks permission before state by default, just like a child `CardAction`. A permission refusal skips state. `check_access=False` affects only that column. The destination still authorizes each request.
2. The other 15 passages cover the target’s default `hide`, a single mode and both mixed mappings. A hidden child link leaves an empty cell and a disabled one shows a label without a link. A manual `cv_context_button` follows the toolbar. On refusal `cv_context_url` returns `None` and no POST form renders. The `cv_context_has_permission` filter checks permission alone.
3. Review the search terms in #506 across both repositories. Preserve accurate string examples, demo output and the separate rules for detail columns and bulk actions.
4. Check the wording against the existing rendering tests. Run `mkdocs build --strict` in core and `python3 scripts/validate.py` in skills. Verify the plugin’s `[Unreleased]` entry and link both changes in #506 when published.

**Prepared work:** Review core `ea0d7f85` and skills `2279c311` on each repository’s local `docs/issue-506-inaccessible-actions` branch against its current `main`. Keep the documentation changes separate and leave versioning and publication to #505.

**Plans:** 1/1 plans complete

Plans:
- [x] 08.6.2-01-PLAN.md — Integrate the core reference and FAQ corrections, verify the companion skill commit and check all 18 passages against the rendering rules (#506).

### Phase 08.7: Anatomy of a CRUD page — interactive documentation guide (#511) (INSERTED)

**Goal:** A developer can pick a region on a real CRUD page, learn what it does and follow a link to the setting, template or class key that controls it.
**Requirements:** Issue #511, D-01, D-02, D-03, D-04, D-05, D-06, D-07, D-08, D-09, D-10, AC-1, AC-2, AC-3, AC-4, AC-5, AC-6, AC-7, AC-8, AC-9
**Source:** [Issue #511, approved handover](https://github.com/jacob-consulting/django-crud-views/issues/511#gsd-handover) and [prototype 1, revision 3](https://github.com/jacob-consulting/django-crud-views/issues/511/artifacts/1)
**Depends on:** Phase 08.6
**Scope:** Documentation for 1.0.0. Keep the application, examples, runtime templates, public APIs and dependencies unchanged. The separate Phase 8 launch remains paused at 08-04-02.

**Success Criteria** ([nine issue-local checks](https://github.com/jacob-consulting/django-crud-views/issues/511#acceptance-checks))

1. AC-1. Five annotated figures open with eight Acme Coffee → Orders regions. Readers can change the paragraph while keeping the heading “Orders”.
2. AC-2. In each view, a number opens its explanation and a name highlights its marker. Readers can hide and restore numbers, enlarge and close the image and open the full table.
3. AC-3. Markers stay aligned across desktop and phone widths. Explanations move from beside to below the image. Keyboard and touch work, focus is visible and closing returns focus to Enlarge.
4. AC-4. With scripts unavailable, all five examples, their numbers, explanations and links remain readable in sequence. Docs search finds components by name.
5. AC-5. The 28 rows give the component name, purpose, container, configuration, styling and a working reference link. Tables and interactive explanations share the same Markdown.
6. AC-6. Readers can distinguish page, row, bulk and card actions, locate the Authors filter inset and identify the record or selection each action affects.
7. AC-7. The product detail shows the Active badge and supplier link. The form shows editable fields, a validation message, Save and Cancel.
8. AC-8. Reference, Getting started above the six parts and Part 1 under Settings lead to one guide. It explains why the first Library Author list has fewer controls.
9. AC-9. A strict MkDocs build passes. Both tutorial links work and all five figures and numbered tables are legible in the rendered site.

**Plans:** 1/2 plans executed

Plans:
**Wave 1**
- [x] 08.7-01-PLAN.md — Publish five annotated Reference examples with 28 linked rows, local images and checks for search and script-free reading.

**Wave 2** *(blocked on Wave 1 completion)*
- [ ] 08.7-02-PLAN.md — Connect the tutorial, add interactive exploration and verify navigation, keyboard, touch and resizing in the built docs.

## Progress

**Current rc1 execution order:** Respect the dependencies in each phase section; phases within a wave can run in parallel.

| Rc1 wave | Phases | Status |
|----------|--------|--------|
| 1 | 06.60–06.65 | Complete; all six implementation PRs merged |
| 2 | 06.66, 06.67, 06.68 | Complete |
| 3 | 06.69, 7, 07.1, 07.2 | Complete. Phase 06.69 passed hosted CI and acceptance. |
| 4 | 8 | Core rc1 published. The Phase 08 worktree records the maintainer checkpoint at 08-04-02. |

**Phase 8 and follow-ups**

Phases execute in numeric order: 8 → 08.1 → 08.2 → 08.3 → 08.4 → 08.5 → 08.6 → 08.6.1 → 08.6.2 → 08.7

Core rc1 is published. The separate Phase 8 launch checkpoint remains open. The approval to
execute 08.2 while that checkpoint was open applied only to 08.2.

**Original execution waves (historical):** These record the earlier concept-review ordering; the current rc1 sequence above supersedes its final Phase 7 scheduling.

| Wave | Phases | Notes |
|------|--------|-------|
| 1 | 1 (plan 1A) ∥ 2 (plan 1C) | Disjoint files; both are preconditions of Phase 6 |
| 2 | 3 (plan 1B) ∥ 4 (plan 3A) ∥ 5 (plan 3B) | 3 needs 1; 4 and 5 are independent (5 rebases after 2 for the key count) |
| 3 | 6 (plan 2) | Verify completed 1 and 2 on the working branch; spec first (D-18) |
| 4 | 6.1 (#275) | Extends Phase 6 with a theme-selectable cancel link before the stability freeze |
| 5 | 6.2 (analysis B1–B7) | Secures request/write boundaries and safe contexts before the freeze |
| 6 | 6.3 (#282) | Delete protection and write-boundary integrity before the freeze |
| 7 | 6.4 (analysis A1–A7) | Conditional/formset correctness and lifecycle before freezing their theme contracts |
| 8 | 6.5 (analysis #259/C1/C2) | Remaining presentation contracts and decided alias cleanup before the freeze |
| 9 | 6.6 (#277–#280) | Theme-adoption seams from the Tabler sync before the freeze |
| 10 | 6.7 (#302) | Dynamic cancel defaults and origin query preservation before the freeze |
| 11 | 6.8 (#304) | Short icon tooltips and visible-label suppression before the freeze |
| 12 | 6.9 (#307) | Protected delete-preview links before the freeze |
| 13 | 6.10 (#316) | Simplify protected previews and settle the shared display cap before the freeze |
| 14 | 6.13 (#320) | Document and test opt-in workflow permissions; independently deliverable from presentation work |
| 15 | 6.13.1 (#322) | Workflow validation/helper and opt-in buttons; settle new theme contracts before the freeze |
| 16 | 6.14 (#325) | Empty card blocks and tested cards-first navigation |
| 17 | 6.15 (#326) | Polymorphic labels and per-model groups, including tabler-test adoption and verification |
| 18 | 6.18 (ancestor authorization) | Follows completed 6.17; approved design v2 governs scope and acceptance |
| 19 | 06.24 (#347) | Opt-in compact formset declarations and nested responsive rendering before the freeze |
| 20 | 06.32 (#362) | Workflow transition metadata and theme keys settle before the freeze; independent of 06.30/06.31 |
| 21 | 7 (plan 4) | Needs 6.10, 4 and 5 merged and 6.13.1/6.15/6.18/06.24/06.32 contracts settled; last change before the 1.0.0 bump |

Phases 4 and 5 were delivered; the earlier option to drop them no longer applies.

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Label-mode defaults | 5/5 | Complete | 2026-10-26 |
| 2. Form key grammar | 1/1 | Complete | 2026-10-26 |
| 3. Filter toggle label mode | 2/2 | Complete | 2026-10-26 |
| 4. Alert dismiss adapter | 3/3 | Complete | 2026-10-26 |
| 5. Table pagination parity | 3/3 | Complete | 2026-10-27 |
| 6. Form-button leaf | 10/10 | Complete | 2026-10-28 |
| 6.1. Cancel form button as a link | 3/3 | Complete | 2026-10-29 |
| 6.2. Request authorization and write integrity | 9/9 | Complete | 2026-10-30 |
| 6.3. Delete protection and write-boundary integrity | 20/20 | Complete | 2026-11-01 |
| 6.4. Conditional and formset correctness/lifecycle | 26/26 | Complete | 2026-11-02 |
| 6.5. Remaining presentation contracts and decided cleanup | 9/9 | Complete | 2026-11-02 |
| 6.6. Theme-adoption seams from the Tabler sync | 10/10 | Complete | 2026-11-03 |
| 6.7. Dynamic cancel navigation and origin query state | 5/5 | Complete | 2026-11-03 |
| 6.8. Action tooltips: short captions and visible-label suppression | 3/3 | Complete | 2026-11-04 |
| 6.9. Protected delete-preview object links | 4/4 | Complete | 2026-11-04 |
| 6.10. Simplify protected-object previews and cap total displayed objects | 5/5 | Complete | 2026-11-05 |
| 06.11. Core permission and Guardian child-link visibility | Not retained | Complete | 2026-11-05 |
| 06.12. Workflow presentation: themeable badges, shared form frame and history scrolling | Not retained | Complete | 2026-11-05 |
| 6.13. Workflow permissions: opt-in per-transition access | 2/2 | Complete | 2026-11-05 |
| 06.13.1. Workflow validation and execution | 5/5 | Complete | 2026-11-06 |
| 06.14. Card template insertion blocks and cards-first ViewSets | 2/2 | Complete | 2026-11-06 |
| 06.15. Polymorphic labels and per-model detail groups | 4/4 | Complete | 2026-11-06 |
| 06.16. Object-detail values and composition guidance | 3/3 | Complete | 2026-11-06 |
| 06.17. Object-detail accordion initial state and tab adapters | 3/3 | Complete | 2026-11-07 |
| 06.18. Ancestor authorization for nested ViewSets | 13/13 | Complete | 2026-11-09 |
| 06.19. Table honours Meta.sequence with explicit Meta column configuration | 2/2 | Complete | 2026-11-09 |
| 06.20. ViewSet verbose_name override that every default label follows | 3/3 | Complete | 2026-11-09 |
| 06.21. Snippet context exposes view and parent_object | 2/2 | Complete | 2026-11-10 |
| 06.22. Custom permissions: `Meta.permissions` recipe and startup check for `cv_permission` and ancestor pair keys | 3/3 | Complete | 2026-11-10 |
| 06.23. Explicit header-icon suppression with Icon constants | 2/2 | Complete | 2026-11-10 |
| 06.24. Opt-in compact formsets | 6/6 | Complete | 2026-11-11 |
| 06.25. Issue #349 | 2/2 | Complete | 2026-11-11 |
| 06.25.1. Issue #346 | 1/1 | Complete | 2026-11-11 |
| 06.26. Issue #351 | 4/4 | Complete | 2026-11-11 |
| 06.27. Choice-driven conditional groups (#354) | 5/5 | Complete | 2026-11-12 |
| 06.28. Tooltip recipe lifecycle safeguards (#355) | 1/1 | Complete | 2026-11-12 |
| 06.29. Themeable column helpers (#356) | 2/2 | Complete | 2026-11-12 |
| 06.30. Queryset-driven conditional fields (#360) | 15/15 | Complete | 2026-11-13 |
| 06.31. Developer-only manage diagnostics (#361) | 6/6 | Complete | 2026-11-13 |
| 06.32. Workflow transition variant and icon metadata (#362) | 1/1 | Complete | 2026-11-13 |
| 06.33. Structured manage page (#366) | 10/10 | Complete | 2026-11-14 |
| 06.34. Access trace: cv_access command and manage page form (#370) | 10/10 | Complete | 2026-11-15 |
| 06.35. Resource manage pages with cv_access parity (#372) | 7/7 | Complete | 2026-11-15 |
| 06.36. ViewSet configuration CLI and versioned JSON contract (#371) | 8/8 | Complete | 2026-11-16 |
| 06.37. cv_access Pydantic JSON contract validation and schema (#375) | 4/4 | Complete | 2026-11-16 |
| 06.39. Immediate-parent permission checks for child links (#380) | 2/2 | Complete | 2026-11-18 |
| 06.40. Object navbar: opt-in section navigation (#381) | 9/9 | Complete | 2026-11-19 |
| 06.40.1. ViewSet Navigation: theme class keys and owner-heading layouts (#384) | 2/2 | Complete | 2026-11-19 |
| 06.41. Current-page bulk selection and action forms for table and card views (#387) | 14/14 | Complete | 2026-11-21 |
| 06.42. Theme-registered data-attribute prefix for templates and object-detail tabs (#391) | 3/3 | Complete | 2026-11-21 |
| 06.43. Breadcrumb class keys and accessible table sort state (#393) | 2/2 | Complete | 2026-11-21 |
| 06.44. CSS tokens for manage pages and formsets with Bootstrap fallbacks (#394) | 2/2 | Complete | 2026-11-21 |
| 06.45. Theme-registered JS namespace and tooltip placements (#398) | 2/2 | Complete | 2026-11-21 |
| 06.46. Bulk toolbar: show only actions the viewer can enter (#399) | 2/2 | Complete | 2026-11-22 |
| 06.47. Semantic variants for bulk toolbar buttons (#400) | 3/3 | Complete | 2026-11-21 |
| 06.48. Link access check as a private function; narrow obj in cv_has_access and cv_action_enabled (#407) | 9/9 | Complete | 2026-11-23 |
| 06.49. Reuse Guardian object grants across navigation checks (#385) | 5/5 | Complete | 2026-11-24 |
| 06.50. Move remaining link consumers to the shared link check - stage 3a (#412) | 9/9 | Complete | 2026-11-25 |
| 06.51. Remove retained Guardian link exceptions - stage 3b (#413) | 7/7 | Complete | 2026-11-25 |
| 06.52. Publish check_link_access as the documented way to decide a link - stage 3c (#414) | 3/3 | Complete | 2026-11-26 |
| 06.53. Fix Guardian create parent resolution for proxies and reject unregistered link targets (#418) | 3/3 | Complete | 2026-11-29 |
| 06.54. Make generated breadcrumb links respect target access - stage 4 (#419) | 3/3 | Complete | 2026-11-29 |
| 06.55. Add experimental navigation with dynamic menus and entity trees - stage 5 (#423) | 16/16 | Complete | 2026-12-01 |
| 06.56. Give experimental features their own Django app and clarify questionnaire navigation (#425) | 8/8 | Complete | 2026-12-01 |
| 06.57. Document and demonstrate an explicit navigation root on a flat question detail page (#428) | 2/2 | Complete | 2026-12-02 |
| 06.58. Make stock experimental navigation tree styles easier for themes to override (#430) | 2/2 | Complete | 2026-12-02 |
| 06.59. Resolve all SonarQube findings before Phase 07 (#426) | 36/36 | Complete | 2026-12-03 |
| 06.60. Fix the 500s and unclear naming-check messages found in the 1.0.0rc1 review (#436) | 4/4 | Complete | 2026-12-04 |
| 06.61. Complete the German catalogues, translate the remaining visible strings and guard them in CI (#437) | 6/6 | Complete | 2026-12-04 |
| 06.62. Make stability.md's core list match the code and rename OrderedUpDownPermissionRequired (#438) | 3/3 | Complete | 2026-12-04 |
| 06.63. Prepare packaging, CI and the security policy for 1.0.0rc1 (Django 6.1, pre-release versions) (#439) | 4/4 | Complete | 2026-12-04 |
| 06.64. Fix the README quick start and make every reference page reachable (#440) | 3/3 | Complete | 2026-12-05 |
| 06.65. Run the Tabler and CoreUI test suites against core in CI (downstream canary) (#441) | 1/1 | Complete | 2026-12-04 |
| 06.66. Classify the documented app-developer API in stability.md and guard it in three directions (#442, #89) | 6/6 | Complete    | 2026-12-05 |
| 06.67. Restructure the 1.0 migration guide so upgraders start with the checklist (#443) | 1/1 | Complete    | 2026-12-05 |
| 06.68. Document the base template and layout contract, and warn on layouts without cv_content (W111) (#444) | 1/1 | Complete    | 2026-12-05 |
| 06.69. Make the tutorial runnable part by part, with a checkpoint test (#445) | 5/5 | Complete    | 2026-12-29 |
| 7. Theme-surface stability policy (#446) | 4/4 | Complete    | 2026-12-06 |
| 07.1. Make system check IDs unique, document them on a check-ID page, and declare them stable (#447) | 1/1 | Complete    | 2026-12-05 |
| 07.2. Test the declared dependency floors in CI and document them (STAB-05) (#448) | 4/4 | Complete    | 2026-12-06 |
| 07.3. Render stock card actions without filled buttons and document the emphasis rule (#466) | 1/1 | Complete    | 2026-12-06 |
| 07.4. Showcase CoreUI and Tabler with screenshots in the theming docs and example app (#470) | 3/3 | Complete    | 2026-12-07 |
| 07.5. Report concurrent workflow transitions as refusals (#483) | 4/4 | Complete    | 2026-12-21 |
| 8. Cut 1.0.0rc1 and launch it with the themes, Extensions and the skill (#449) | 2/4 | In Progress | - |
| 08.1. Check access on built-in table links by default (#487) | 3/3 | Complete    | 2026-12-21 |
| 08.2. Let nested collections decide link permission by parent (#488) | 3/3 | Complete    | 2026-12-22 |
| 08.3. Plain views: a public request check after the ancestor guard (#489) | 4/4 | Complete    | 2026-12-23 |
| 08.4. Discover registered ViewSets for project checks (#492) | 2/2 | Complete    | 2026-12-25 |
| 08.5. Reserve E332 and E333 for the datetimepicker extension (#476) | 1/1 | Complete    | 2026-12-27 |
| 08.6. Inaccessible actions: hide for a permission refusal, disable for a state refusal (#494) | 6/6 | Complete    | 2026-12-31 |
| 08.6.1. issue 507 | 1/1 | Complete    | 2026-12-31 |
| 08.6.2. issue 506 | 1/1 | Complete    | 2027-01-01 |
| 08.7. Anatomy of a CRUD page — interactive documentation guide (#511) | 1/2 | In Progress | - |

**Tracking reconciliation (2026-12-05):** 73 of 81 active roadmap phases are complete; eight future phases remain unplanned. Phase 06.38 is superseded and excluded. All 409 retained PLAN files have matching SUMMARY files; the two additional summaries in 06.34 are preserved historical artifacts. Phases 06.11/06.12 have merged-PR acceptance but no retained local plan records, so their plan counts are unavailable. Completion dates record acceptance, which can differ from PR merge dates. This reconciliation does not refresh phase verification against current main.
