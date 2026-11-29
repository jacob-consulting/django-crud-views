# Cross-AI Plan Review Request — Phase 06.53, convergence cycle 3 of 6

This is a focused plan-convergence closeout. Review CURRENT full plans against source, especially C6/C7 closure and regressions caused by this narrow revision. Read-only review: do not edit files, implement tests, rerun suites or spawn agents. No implementation exists for this phase yet. Newly declared fixtures/tests are future artifacts, not missing source.

## Required reading and review boundaries
Read CLAUDE.md, phase CONTEXT.md, ISSUE-418.md, all three PLAN.md, REVIEWS.md and VALIDATION.md. Read the relevant real source for each remaining assertion. Full RESEARCH.md and prior source-grounding inventory exist for reference. CLAUDE.md developer-maintainability is a hard constraint: retain bounded approved scope and explicit deferrals; do not expand speculative tests or reopen settled decisions without a concrete source-proven regression.

## Prior findings and exact revision scope
Cycle 1 review commit 27df2752 raised C1–C5. Cycle 2 review commit 3d76b983 has explicit source-grounded sign-off by ALL THREE reviewers closing ALL FIVE: C1 fixture registration precision; C2 temporary Folder provider-none setup; C3 default/proxy-specific configured content-type outcomes; C4 migration/changelog coverage; C5 docs-pin and changelog-section preservation. Production source has not changed since either review. Cycle 2 left ONLY C6/C7 LOW actionable concerns.
Current plan revision b09cff7e corrects C6 by omitting terminal slashes from all newly prescribed cv_path literals in plans 01/02: create, delegating_create, deny_create, explicit, custom. It corrects C7 by requiring GET_CONTENT_TYPE to be the dotted string "guardian.ctypes.get_default_content_type" or existing DEFAULT_CT, never a callable; existing PROXY_CT remains a string constant. Round 2 ledgers record both fixes. Plan 03 is unchanged from its approved cycle-2 state. Verify closure and concrete regressions, with a separate section for EVERY plan. Optional advice already in actions/acceptance/verify/deferral does not require another cycle.
The declined proxy-M2M cross-product and foreign-registry inconsistent fixture remain explicitly bounded by Round 1 ledgers. All six issue acceptance criteria remain mandatory. The later migration checklist stays accurate and links to the detailed section; cycle 2 did not treat it as actionable. No new global requirement or D IDs are assigned. Effective source-grounding adapter intel is JS-only and empty; supply direct source evidence without certifying implementation.


## Project Context

# django-crud-views — Concept Review Follow-ups

## What This Is

`django-crud-views` is a reusable Django package: CRUD class-based views grouped into ViewSets, Bootstrap 5 theme,
plus four extension apps (object detail, workflow, polymorphic, guardian). This milestone lands the five ranked findings
of the icons/buttons/theming concept review (`superpowers/notes/2026-10-24-icons-buttons-theme-concept-review.md`)
before 1.0.0, following the phase plan in `superpowers/plans/2026-10-24-concept-review-followups.md`. The audience is
package users and theme authors (e.g. a Tabler theme) who need a theme surface that is consistent, overridable and
frozen at 1.0.0.

## Core Value

Every public theme name (label-mode defaults, class-table keys, icon names, leaf templates, JS adapters) settles once,
consistently, before 1.0.0 freezes it — no public name changes twice.

## Requirements

### Validated

- ✓ Stable opt-in `check_link_access` and `LinkAccess`, complete metadata-only caller validation, inherited core/Guardian decisions and three executable documented examples — Phase 06.52 (#414), stage 3c. All three plans/seven tasks and nine local acceptance criteria complete; 17/17 verified, clean deep review, nine threats closed, 20,397 core tests and 637 examples plus 300 subtests pass. Private consumers/request behavior and protected baselines remain unchanged; feature-branch integration remains separate.

- ✓ Nested Guardian links and Cancel honor declared parent and known higher-ancestor gates; create actor/parent admission precedes overrides, obsolete adapters are removed, and request authorization plus the documented parent-only limitation are preserved — Phase 06.51 (#413), stage 3b. All seven plans and eight acceptance criteria complete; 28/28 verified, clean deep review, 19 authored threats closed, 20,119 core tests and 637 examples plus 300 subtests pass. Stage 3c is complete in Phase 06.52; feature-branch integration remains separate.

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

## Roadmap Section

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
**Plans:** 3 plans

Plans:
- [ ] 06.53-01-PLAN.md — Guardian supplied-parent normalization, cold self-FK identity and preserved fallback/denials (wave 1)
- [ ] 06.53-02-PLAN.md — Exact registered public target identity, accepted subclasses/custom keys and card alias (wave 1)
- [ ] 06.53-03-PLAN.md — Reference/migration/changelog corrections and final affected, authorization/cost and full multicore gates (wave 2)


## Requirements Addressed

Issue #418 AC1–AC6; no new global requirement IDs. Read .planning/REQUIREMENTS.md for baseline preservation only.

## CLAUDE.md

# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

`django-crud-views` is a reusable Django package that provides CRUD (Create, Read, Update, Delete) class-based views grouped into **ViewSets**. Views within a ViewSet are aware of their siblings and can link to each other while respecting Django's permission system. The package ships as five separate Django apps in a single distribution:

- `crud_views` — core package (Bootstrap 5 theme)
- `crud_views_object_detail` — rich property-grid detail view (`ObjectDetailView`)
- `crud_views_workflow` — django-fsm state machine integration
- `crud_views_polymorphic` — django-polymorphic model support
- `crud_views_guardian` — django-guardian per-object permission support

## Decision Rule: Developer Maintainability

Every architectural, API, implementation, and planning decision must remain understandable, explainable, and
maintainable by the project's developer. The developer must be able to trace the behavior, debug it, and change it
with confidence. Maintainability by the developer is a hard design constraint alongside correctness.

- Prefer the simplest bounded solution that meets a demonstrated need; document unsupported cases explicitly.
- Preserve proven code paths unless a concrete defect or requirement justifies changing them.
- Prefer self-contained, opt-in additions that can prove their value downstream before broader integration.
- Account for ongoing cognitive and runtime costs, including hidden state, extra abstractions, cross-cutting changes,
  and additional queries on existing paths.
- When a proposal becomes too complex for the developer to explain and own, simplify or narrow its scope. Passing
  tests and covering more cases do not by themselves justify that complexity.

This rule applies project-wide. Its motivating decision is recorded in
[the opt-in URL helper discussion](superpowers/notes/2026-11-04-opt-in-url-helper-decision.md).

## Development Commands

```bash
# Setup: create venv and install all deps (requires uv and task)
task dev

# Run tests via nox (matrix: Python 3.12/3.13/3.14/3.15 × Django 4.2/5.2/6.0)
task test

# Run the full suite directly using multiple cores (from the repo root)
pytest tests -n auto

# Run a single test file
pytest tests/test1/test_crud.py

# Run a single test
pytest tests/test1/test_crud.py::test_name -v

# Lint and format
task format   # ruff format
task check    # ruff check --fix

# Build package
task build    # uv build

# Serve docs locally
task docs     # mkdocs serve on localhost:8001

# Version bump
task bump-patch
```

Pre-commit hook: `ruff-format` runs on commit.

## GSD Workflow

After each `$gsd-ship` run, run `$gsd-map-codebase` to refresh the codebase maps before starting subsequent work.

### Creating a phase worktree

When asked to "create a worktree for phase 0x.yy", use `$gsd-workspace --new` with the convention below.
Keep the phase number in the branch name; replace dots with hyphens in the workspace name and path.

For phase `06.14`, the command used was:

```text
$gsd-workspace --new --name cv-phase-06-14 --repos . --strategy worktree --path /home/alex/projects/workspaces/cv-phase-06-14 --branch gsd/phase-06.14 --auto
```

Run from `/home/alex/projects/alex/django-crud-views`. Substitute the requested phase number throughout.
The worktree starts from the source checkout's current HEAD; uncommitted changes are not copied.
Check existing worktrees before creating one so an existing phase workspace can be reused.

Open the repository subfolder as the IDE project and working directory:
`/home/alex/projects/workspaces/cv-phase-06-14/django-crud-views`.
The parent `cv-phase-06-14` directory is the GSD workspace container.

## Architecture

### Core Abstraction: ViewSet → CrudView

The central pattern is `ViewSet` (a Pydantic model in `crud_views/lib/viewset/__init__.py`) which acts as a registry and URL router for a collection of `CrudView` subclasses. Each `CrudView` registers itself with a ViewSet via `cv_viewset = my_viewset` at class definition time (handled by `CrudViewMetaClass`).

A ViewSet auto-discovers the model's PK type (UUID, int, slug) and generates `urlpatterns` for all registered views. URL pattern: `[parent_prefix/parent_pk/]prefix/[pk/]view_path/`.

### Key class hierarchy

- `CrudView` (metaclass-driven base in `crud_views/lib/view/base.py`) — not a Django view itself, but a mixin providing ViewSet integration
- Concrete views in `crud_views/lib/views/` extend both `CrudView` and Django's generic CBVs:
  - `ListView` (list.py), `DetailView` (detail.py), `CreateView` (create.py), `UpdateView` (update.py), `DeleteView` (delete.py)
  - `ActionView` (action.py), `OrderedUpView`/`OrderedDownView` (action_ordered.py)
- Each has a `*PermissionRequired` variant that adds `CrudViewPermissionRequiredMixin`
- `CrispyViewMixin` / `CrispyModelForm` (`crud_views/lib/crispy/`) integrate django-crispy-forms
- `ListViewTableMixin` / `ListViewTableFilterMixin` integrate django-tables2 and django-filter

### Nested (Parent-Child) ViewSets

ViewSets support nesting via `ParentViewSet`. A child ViewSet declares `parent=ParentViewSet(name="parent_viewset_name")`. The parent's PK is included in URL patterns, and querysets are automatically filtered to the parent. `CreateViewParentMixin` auto-sets the parent FK on create.

### Extension packages

- **Workflow** (`crud_views_workflow/lib/`): `WorkflowViewPermissionRequired` renders django-fsm transitions as form actions. `WorkflowModelMixin` adds audit history. Models use `FSMField` + `@transition` decorators with `wf_` prefix.
- **Polymorphic** (`crud_views_polymorphic/lib/`): Provides `PolymorphicCreateSelectView` (content type picker) → `PolymorphicCreateView` (type-specific form) flow. Uses `polymorphic_forms = {ModelClass: FormClass}` mapping.
- **Guardian** (`crud_views_guardian/lib/`): `GuardianViewSet` replaces `ViewSet` and provides per-object permission checking via django-guardian. Views use `GuardianListViewPermissionRequired`, etc.

### Settings

All settings live in `crud_views/lib/settings.py` as a Pydantic model (`CrudViewsSettings`) reading from Django settings with `CRUD_VIEWS_*` prefix. Key settings: `CRUD_VIEWS_EXTENDS` (base template), `CRUD_VIEWS_MANAGE_VIEWS_ENABLED`.

### Django System Checks

`crud_views/checks.py` registers Django system checks that validate ViewSet and CrudView configurations at startup (naming conventions, template existence, required attributes).

### Template Tags

`crud_views/templatetags/crud_views.py` and `crud_views_formsets.py` provide template tags for rendering view components.

## Testing

Prefer multicore pytest (`-n auto`, or a bounded `-n N` when resources are shared) for broad test runs. This is the user's preference and matches the existing nox sessions and `pytest-xdist` dependency. Sequential Django-version runs can still use multiple workers within each run. Use serial execution only for a concrete isolation/order/debugging constraint or a tiny selection where worker startup costs more; explain the reason rather than silently running a full suite on one core. Do not interrupt an already-running verification solely to change worker count.

Tests are in `tests/test1/`. The test project (`tests/test1/conftest.py`) configures Django in-memory with `pytest_configure()`. Test models (Author with UUID PK, Publisher with int PK, Book as child of Publisher, Vehicle as polymorphic, Campaign as workflow) are defined in `tests/test1/app/models.py`.

Test fixtures follow naming convention: `cv_<model>` for ViewSets, `user_<model>_<permission>` for users, `client_user_<model>_<permission>` for logged-in clients.

## Conventions

- All `CrudView` class attributes use `cv_` prefix
- View keys match CRUD operations: `list`, `detail`, `create`, `update`, `delete`, `workflow`, `manage`
- Permission mapping: list/detail→view, create→add, update→change, delete→delete
- Workflow transition methods use `wf_` prefix
- Line length: 120 characters (ruff)
- Quote style: double quotes
- Build system: hatchling
- Version management: bump-my-version (syncs pyproject.toml, `__init__.py`, docs, README)
- Until 1.0.0 ships, a change that adds a `### Breaking` entry to `CHANGELOG.md` also updates `docs/migrating-1.0.md`.


## User Decisions

# Phase 06.53: Fix Guardian create parent resolution for proxies and reject unregistered link targets (#418) - Context

**Gathered:** 2026-11-29
**Status:** Ready for planning

<domain>
## Phase Boundary

Deliver the two corrections approved in issue #418: Guardian create links consistently check the supplied
parent row across compatible concrete/proxy representations, and the public link checker accepts only
the exact view class registered as a destination in its own ViewSet.

This follows stages 3b and 3c (#413/Phase 06.51 and #414/Phase 06.52). The reviewed code baseline is
`feature/link-access-check-design` at `8abd1e8b927b867f39a684a57ead31e6a62350d9`.
The implementation PR targets that feature branch. Land both corrections before merging the feature
branch into `main` and before Phase 7 freezes the public surface. The next story on `main` is stage 4,
permission-aware breadcrumbs; it is outside this phase.

This discussion captures the approved handover. Research, plans, implementation and verification remain pending.

</domain>

<decisions>
## Implementation Decisions

### Authority and carry-forward rules

- Issue #418's settled maintainer decisions, implementation boundaries and all six acceptance criteria
  are the phase authority, preserved in `06.53-ISSUE-418.md`. This capture adds no product decision.
- Carry forward the link-access concept and completed stages' contracts except for the two explicit
  corrections in #418. Earlier stages' preservation requirements do not prohibit these approved fixes.
- Follow `CLAUDE.md`'s developer-maintainability rule: keep the changes bounded and traceable in the two
  existing entry points. Preserve proven code outside the issue's scope; add no registry abstraction,
  new configuration, alternate authorization path or permission/state decision cache.
- Keep the existing public import, signature, regular `LinkAccess` enum, false-denial boolean behavior,
  own-object validation and compatible-unsaved-own-object acceptance from Phase 06.52.

### Supplied-parent precedence and child fallback

- Apply the public checker's concrete-model compatibility rule in the default Guardian
  `cv_create_has_access` parent resolver. A supplied instance compatible with the declared parent's
  concrete model represents that supplied row, including a concrete instance or another compatible proxy.
- Keep the fix in `GuardianCreateViewPermissionRequired._cv_guardian_create_parent` so package links,
  the public checker, direct default-hook calls and project overrides delegating to `super()` agree.
- Resolve an own child through the declared single foreign key only when the supplied object fits
  solely as a child. Check the resulting parent using the same concrete-model compatibility rule.
- In self-referential nesting, when a Folder fits both roles, check that Folder. A caller intending its
  containing folder passes `folder.parent` explicitly. Do not follow the parent relation of an already
  supplied compatible parent.
- An explicitly supplied many-to-many parent remains valid. An ambiguous many-to-many child, missing
  parent or unrelated object still denies. Keep the existing missing-relation handling.
- Preserve actor, ancestor, permission and state ordering, the rendering-view argument, and the existing
  same-row substitution with the request-resolved instance. An already supplied parent costs zero
  ancestor-row lookups. Permission/grant queries still follow the configured provider, including
  Guardian's configured content type. This is not a blanket promise of zero permission queries.
- A project create hook can still deny after the declared gates pass. Direct default-hook calls retain
  their bounded immediate-parent rule; this fix does not add discovery of higher ancestors.

### Exact registered public targets

- At `check_link_access`, require the target class to be present by identity among the values returned
  by its own ViewSet's `get_all_views()`. Use `viewset.get_all_views().values()`.
- Place this check after the existing class and missing-ViewSet checks and before delegation or any
  permission/state hook. Raise `ImproperlyConfigured` with the existing `check_link_access` prefix.
- Inheriting `cv_viewset` and `cv_key` does not register a class. Do not use `_registered_key` to prove
  membership: its fallback to `cv_key` accepts precisely the unsupported case.
- A registered base, explicitly registered subclass and class registered under a custom key qualify.
  Membership is independent of whether that registry key equals `cv_key`.
- Preserve the list-to-card routing alias. Package renderers already obtain registered targets; keep
  their private check path, the URL router and request authorization unchanged.

### Documentation and acceptance evidence

Carry all six issue acceptance criteria into planning:

1. On a real stock Guardian create with a proxy-declared parent and provider `none`, the same saved row
   supplied as concrete or proxy is allowed for an active actor. Exercise the public checker and default
   hook, using their respective result contracts.
2. Use a self-referential fixture with distinct folder and containing-folder PKs. Supply a freshly loaded
   folder with an uncached parent relation, observe the object reaching the parent permission check and
   capture SQL around the call. Both representations check the supplied folder's PK with zero Folder
   SELECTs. Exercise an override that delegates to `super()`.
3. Cover the direct Book-to-Publisher single-FK fallback with a proxy-declared parent. Retain explicit
   parent, many-to-many, missing-parent and denial cases, including a project create hook denying after
   the declared gates pass.
4. Prove registered-base, explicitly registered-subclass and custom-key acceptance. Reject an unregistered
   subclass inheriting ViewSet/key with the prefixed configuration error and zero permission/state-hook
   calls. Preserve the existing list-to-card alias resolving to the registered card class.
5. Update the Guardian and public link-access references. Put the overlap example and `folder.parent`
   migration advice beside existing pre-1.0 link-hook guidance. Record both corrections in the unreleased
   changelog. Follow the repository rule pairing any new Breaking entry with `docs/migrating-1.0.md`.
6. Run affected public-link, Guardian create/parent and consumer tests, then the full suite with multiple
   pytest workers. Preserve request-authorization and query-count regressions. Historical passing results
   are orientation, not fresh evidence for these corrections.

### Planner discretion

The maintainer selected capture of the approved handover, leaving bounded implementation details to
planning. These include precise error wording after the required prefix, regression-fixture/test
organization, commit/task grouping and documentation wording/placement within the specified references.
The resolver location, compatibility rule, precedence, public registry boundary and acceptance behavior
are settled. A newly discovered conflict that would change those contracts must be surfaced with evidence.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.** Paths are relative to the repository root.

### Approved scope and project constraints

- `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-ISSUE-418.md`
  — complete approved handover, reviewed baseline, two corrections and six acceptance criteria.
- `.planning/ROADMAP.md` — Phase 06.53 scope, dependency on 06.52 and ordering before Phase 7.
- `CLAUDE.md` — developer maintainability, multicore test preference and pre-1.0 migration requirements.
- `.planning/PROJECT.md` — public-contract stability and project-wide constraints.
- `.planning/REQUIREMENTS.md` — milestone requirements and baseline preservation rules; no new global
  requirement identifiers are assigned to this issue.

### Established link-access contracts

- `superpowers/specs/2026-11-23-link-access-check-design.md` — sections 9, 12.1, 12.6–12.8 and 13;
  established stage order, permission/state/ancestor contracts and reviewer boundaries, qualified by #418.
- `.planning/phases/06.52-publish-check-link-access-as-the-documented-way-to-decide-a/06.52-CONTEXT.md`
  — public calling/result contract and P52-01–P52-08, including missing-ViewSet and unsaved-object behavior.
- `.planning/phases/06.51-remove-retained-guardian-link-exceptions-stage-3b-413/06.51-CONTEXT.md`
  — actor and declared-parent admission before create hooks, rendering-view identity and retained limits.
- `.planning/phases/06.50-move-remaining-link-consumers-to-the-shared-link-check-stage/06.50-CONTEXT.md`
  — consumer alignment and request-preservation rules; stage-3b changes supersede its temporary exceptions.

### Reference and migration surfaces

- `docs/reference/link_access.md` — registered targets, public validation/errors and result contract.
- `docs/reference/guardian.md` — create parent resolution, provider/content-type behavior and hook limits.
- `docs/migrating-1.0.md` — existing Link access hooks and Guardian child-input migration guidance.
- `CHANGELOG.md` — unreleased correction entries and existing link-hook migration history.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets

- `src/crud_views/lib/link_access.py`: `check_link_access` already checks class and ViewSet presence and
  validates model compatibility with `_meta.concrete_model`. It currently delegates without establishing
  exact registry membership. Keep the private engine and enum contract.
- `src/crud_views_guardian/lib/views.py`: `_cv_guardian_create_parent` already gives an instance of the
  declared parent model precedence and provides the single-FK fallback, but its declared-class checks
  reject compatible concrete instances under a proxy declaration. Correct both parent compatibility checks.
- `src/crud_views/lib/viewset/__init__.py`: `get_all_views()` exposes the existing registry;
  `register_view_class()` supports explicit/custom-key registration and `get_view_class()` owns the
  list-to-card alias. No router or registration redesign is needed.
- `src/crud_views/lib/view/meta.py`: automatic registration depends on a ViewSet declared in the new
  class's attributes. An inherited `cv_viewset` alone therefore does not establish registration.
- `tests/test1/app/models.py`: existing Publisher/PublisherProxy and Book fixtures provide concrete/proxy
  and FK foundations. The required uncached self-referential regression needs an appropriate real fixture.

### Established Patterns

- Shared link checks receive the own object and already-known ancestors separately. Public calls pass
  no rendering view; package calls retain their existing same-ViewSet-or-None rendering-view rule.
- Caller configuration errors precede authorization. Permission denial prevents state evaluation;
  actor and declared parent gates precede nested Guardian create overrides.
- Reuse the existing bounded parent permission helper and provider semantics. Distinguish domain-row
  lookups from legitimate permission/grant queries when asserting costs.

### Integration Points

- `tests/test1/test_public_link_access.py` — public validation, outcomes and no-domain-loading regressions.
- `tests/test1/test_guardian.py`, `tests/test1/test_guardian_parent_none.py`,
  `tests/test1/test_guardian_child_link_visibility.py` and `tests/test1/test_guardian_content_types.py`
  — Guardian parent/create behavior and configured content types.
- `tests/test1/test_link_consumers.py`, `tests/test1/test_link_consumer_costs.py` and
  `tests/test1/test_link_access_matrix.py` — existing consumer, cost and outcome regression boundaries.
- `tests/test1/test_link_access_docs.py` — existing documented public examples and reference expectations.

The code scout identified the two existing correction points and found no additional product decision.
It did not execute tests or certify implementation behavior.

</code_context>

<specifics>
## Specific Ideas

The maintainer selected option 1, **Capture the approved handover as context**, after the scout reported
that issue #418 already settles behavior, query limits, migration guidance and feature-branch ordering.
No extra concern or capability was introduced.

The central examples are the same Publisher row supplied as concrete versus proxy, a Folder that also
has a containing folder, and an unregistered subclass whose overridden state hook differs from the
registered destination served by the URL.

</specifics>

<deferred>
## Deferred Ideas

No new ideas were raised. The receipt line-ending test remains separate, and stage 4 permission-aware
breadcrumbs remains the next story after the feature branch merges to `main`, as the issue specifies.

</deferred>

---

*Phase: 06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject*
*Context gathered: 2026-11-29*


## Issue #418

# Issue #418 snapshot

**Title:** Fix Guardian create parent resolution for proxies and reject unregistered link targets
**URL:** https://github.com/jacob-consulting/django-crud-views/issues/418
**State at capture:** OPEN
**Captured:** 2026-11-29 (body verbatim below; issue comments: 0)
**Issue updated:** 2026-11-29T10:53:32Z

---

## Problem

The review of stages 1–3 found two cases where the public link decision can describe the wrong destination.

1. A Guardian Book create under a `PublisherProxy` parent returned `ALLOWED` for the proxy and `DENIED_PERMISSION` for the same saved row loaded as `Publisher`. Both inputs passed public validation. The actor was active and the parent used `provider="none"`. In a self-referential Folder hierarchy, the concrete instance also caused one extra Folder SELECT because the default create hook followed its parent foreign key. [Public validation](https://github.com/jacob-consulting/django-crud-views/blob/8abd1e8b927b867f39a684a57ead31e6a62350d9/src/crud_views/lib/link_access.py#L49-L70) · [Guardian parent resolver](https://github.com/jacob-consulting/django-crud-views/blob/8abd1e8b927b867f39a684a57ead31e6a62350d9/src/crud_views_guardian/lib/views.py#L281-L305)
2. A registered list view returned `ALLOWED`. Its unregistered Python subclass inherited the same ViewSet and key, overrode the state hook, and returned `DENIED_STATE`. The URL still served the registered class. The public reference requires a registered target. [Registration](https://github.com/jacob-consulting/django-crud-views/blob/8abd1e8b927b867f39a684a57ead31e6a62350d9/src/crud_views/lib/view/meta.py#L15-L28) · [Public contract](https://github.com/jacob-consulting/django-crud-views/blob/8abd1e8b927b867f39a684a57ead31e6a62350d9/docs/reference/link_access.md#caller-inputs-and-validation)

## gsd-handover

**Baseline and order.** Target the fix PR at `feature/link-access-check-design`, reviewed at `8abd1e8b`. This follows #413 and #414. Land both fixes on the feature branch before merging it into `main`. The next story on `main` is stage 4, permission-aware breadcrumbs. [Design and stage order](https://github.com/jacob-consulting/django-crud-views/blob/8abd1e8b927b867f39a684a57ead31e6a62350d9/superpowers/specs/2026-11-23-link-access-check-design.md#9-consumers-and-stages)

### Decisions agreed with the maintainer

- **A supplied parent takes priority.** Apply the public checker's concrete-model compatibility rule in the default `cv_create_has_access` parent resolver. An instance compatible with the declared parent's concrete model represents that row, including when the runtime class is the concrete class or another compatible proxy. This applies to package links, the public function, direct calls to the default hook, and project overrides that delegate to `super()`.
- **Preserve the unambiguous child convenience.** A direct caller may still supply a child such as a Book and let the hook resolve its declared single foreign key to Publisher. Use that fallback only when the supplied object fits solely as a child. Check the resulting parent with the same concrete-model rule. When a Folder fits both roles, check that Folder. A caller who means its containing folder passes `folder.parent` explicitly. An explicit many-to-many parent remains valid. An ambiguous many-to-many child, a missing parent, or an unrelated object still denies.
- **The public checker requires the exact registered class.** Look for the target by class identity among the values of its own ViewSet's existing registry. An explicitly registered subclass or a class registered under a custom key qualifies. Inheriting `cv_viewset` and `cv_key` alone does not qualify. Raise `ImproperlyConfigured` with the existing `check_link_access` message prefix before any permission or state hook runs.

### Implementation boundaries

Keep the parent fix in the default Guardian resolver so direct callers and `super()` use the same rule. Preserve the existing actor, ancestor, permission and state order and the rendering-view argument. An already supplied parent costs zero ancestor-row lookups. Permission and grant queries still follow the configured provider, including Guardian's configured content type. The existing same-row substitution with the request-resolved instance still applies.

Put the registry check at the public entry point, after its class and missing-ViewSet checks and before it delegates. Use `viewset.get_all_views().values()`. The existing `_registered_key` falls back to `cv_key` and cannot prove membership. Package renderers already obtain their targets from the registry. Keep their private path, the URL router and request authorization as they are.

### Acceptance criteria

- [ ] On a real stock Guardian create with a proxy-declared parent and `provider="none"`, the same saved row supplied as concrete or proxy yields `ALLOWED` for an active actor. Exercise the public function and the default hook.
- [ ] In a self-referential fixture with distinct folder and containing-folder PKs, give the checker a freshly loaded folder whose parent relation is uncached. Observe the object passed to the parent permission check and capture SQL around the call. Both representations check the supplied folder's PK and perform zero Folder SELECTs. Exercise an override delegating to `super()`.
- [ ] Cover the direct Book-to-Publisher single-FK fallback with a proxy-declared parent. Retain the existing explicit-parent, many-to-many, missing-parent and denial cases. A project create hook can still deny after the declared gates pass.
- [ ] A registered base works. An unregistered subclass inheriting its ViewSet and key raises the prefixed configuration error, with zero permission/state hook calls. An explicitly registered subclass works. A custom registration key works independently of `cv_key`. The existing list-to-card routing alias still resolves to the registered card class.
- [ ] Update the Guardian and public link-access references. Put the overlap example and `folder.parent` migration advice beside the existing pre-1.0 link-hook guidance. Record both corrections in the unreleased changelog.
- [ ] Run the affected public-link, Guardian create/parent and consumer tests, then the full suite with multiple pytest workers. Preserve the existing request-authorization and query-count regressions.

The issue covers these two findings. The receipt line-ending test is separate. Product and compatibility decisions are settled above.


## Validation

---
phase: "06.53"
slug: "fix-guardian-create-parent-resolution-for-proxies-and-reject"
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-11-29"
---

# Phase 06.53 — Validation Strategy

## Test Infrastructure

| Property | Value |
|----------|-------|
| Framework | pytest 9.2.0, pytest-django 4.14.0, pytest-xdist 3.8.0 |
| Configuration | `pyproject.toml`; `tests/test1/conftest.py` |
| Runtime | `.nox/tests-3-12-django-6-0/bin/python` (available, Python 3.12.3 / Django 6.0.10) |
| Source-mode prefix | `PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0` |
| Quick run | `PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_public_link_access.py tests/test1/test_guardian.py -n 6 -q` |
| Full suite | `PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests -n 6 -q` |
| Documentation | `.venv/bin/mkdocs build --strict` |
| Observed latency | Research's six-case smoke selection: 2.01 seconds; full-suite timing remains unmeasured in this phase |

## Sampling Rate

- After each behavioral task, run its new regressions and relevant existing cases. Tests must collect cases and exit zero; deselecting every case is not evidence.
- After the combined implementation slice, run public-link, Guardian parent/create, content-type and consumer tests.
- Before acceptance, run request-authorization/query-cost preservation selections, the full suite with six workers, and the strict documentation build.
- Target focused feedback within 60 seconds. Measure actual execution latency; do not treat historical runs as acceptance evidence.

## Per-Task Verification Map

Issue acceptance labels identify the six criteria in `06.53-ISSUE-418.md`, not new global requirement IDs. Plans deliberately use `requirements: []`. The spec-less fallback probe is **SKIPPED: no global phase requirement IDs**; no invented fallback predicates. All new nodes below are created in their listed task before verification; no absent node is claimed as existing coverage.

Every pytest selection below uses the exact prefix `PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest` from the checkout root. Each PLAN includes the complete command and an adjacent `<fails_when>`.

| Task | Acceptance / exact new nodes | Automated selection after prefix | Threat Ref | Status |
|---|---|---|---|---|
| 06.53-01/1 | AC1: `test_guardian_proxy_create_parent_parity` | `tests/test1/test_guardian.py::test_guardian_proxy_create_parent_parity -q` | T-06.53-01 | Pending implementation |
| 06.53-01/1 | Existing hook-docstring preservation: `test_guardian_create_hook_documents_same_viewset_or_none` | `tests/test1/test_cancel_docs.py::test_guardian_create_hook_documents_same_viewset_or_none -q` | T-06.53-02 | Pending implementation |
| 06.53-01/2 | AC2: `test_guardian_supplied_folder_identity` | `tests/test1/test_guardian.py::test_guardian_supplied_folder_identity -n 6 -q` | T-06.53-01, T-06.53-03 | Pending implementation |
| 06.53-01/3 | AC3/AC6: `test_guardian_proxy_create_child_fallback`, `test_guardian_proxy_create_override_denial`, `test_guardian_proxy_create_parent_grants` | `tests/test1/test_guardian.py tests/test1/test_guardian_parent_none.py tests/test1/test_guardian_child_link_visibility.py tests/test1/test_guardian_content_types.py tests/test1/test_ancestor_helpers.py -n 6 -q` | T-06.53-02 | Pending implementation |
| 06.53-02/1 | AC4: `test_public_unregistered_target_before_hooks`, `test_public_registered_base_target` | `tests/test1/test_public_link_access.py::test_public_unregistered_target_before_hooks tests/test1/test_public_link_access.py::test_public_registered_base_target -q` | T-06.53-04, T-06.53-05 | Pending implementation |
| 06.53-02/2 | AC4/AC6: `test_public_registered_subclass_and_custom_key`, `test_public_registered_card_alias` | `tests/test1/test_public_link_access.py -n 6 -q`; then `tests/test1/test_link_access.py tests/test1/test_link_consumers.py -n 6 -q` | T-06.53-04, T-06.53-05 | Pending implementation |
| 06.53-03/1 | AC5: `test_issue418_reference_contract` | `tests/test1/test_link_access_docs.py -n 6 -q` | T-06.53-06 | Pending implementation |
| 06.53-03/2 | AC5/AC6: `test_issue418_migration_and_release`; all new nodes plus preserved suites | `tests/test1/test_link_access_docs.py -n 6 -q`, then A → R → F → D below | T-06.53-06, T-06.53-07 | Pending implementation |

Final lanes in plan 03 task 2, using the same pytest prefix:

- **A:** `tests/test1/test_public_link_access.py tests/test1/test_guardian.py tests/test1/test_guardian_parent_none.py tests/test1/test_guardian_child_link_visibility.py tests/test1/test_guardian_content_types.py tests/test1/test_link_access.py tests/test1/test_link_consumers.py tests/test1/test_link_access_docs.py tests/test1/test_cancel_docs.py -n 6 -q`
- **R:** `tests/test1/test_authorization_matrix.py tests/test1/test_guardian_inactive.py tests/test1/test_ancestor_*.py tests/test1/test_access_trace*.py tests/test1/test_link_access_matrix.py tests/test1/test_link_consumer_costs.py tests/test1/test_guardian_checker_costs.py tests/test1/test_navbar_costs.py -n 6 -q`
- **F:** `tests -n 6 -q`
- **D:** `.venv/bin/mkdocs build --strict` (standalone command, no pytest prefix).

Fixture ownership: plan 01 creates `cv_proxy_create` and `cv_folder_create` plus their local models/registered classes in `test_guardian.py`; plan 02 creates `registered_public_targets` and its local classes in `test_public_link_access.py`. All new symbols are inventoried in their plans. Wave 1 has disjoint files; plan 03 runs in wave 2 after both. Tiny serial selections are justified in the two tracer tasks; broad checks use six workers. SC is reserved and shared across plans; no package install occurs.

Round 1 review mapping (`27df2752`): C1 requires distinct fixture registration keys/paths, manual-only CustomList registration and identity preconditions in plans 01/02. C2 configures Folder's parent with provider none before real-helper/query measurement. C3 tests default-content-type concrete/proxy parity and the existing proxy-specific resolver distinction in plan 01, with matching limits in plan 03. C4/C5 qualify both migration sections and both old Unreleased helper passages, place both corrections under Fixed, and retain Breaking/Added/phrase/paragraph assertions. All remain pending implementation; the revisions certify no runtime result. Plan 03 owns this validation record during final execution.

## Wave 0 Requirements

- Existing test infrastructure is available; no dependency installation is required.
- Add a real isolated self-referential Folder/proxy fixture and behavioral regressions in the implementation tasks. No production model or migration is required.
- Final plans must declare new symbols under "Artifacts this phase produces" and provide runnable verification commands after their creation.
- Each command in a PLAN must have an adjacent `<fails_when>` naming nonzero exit, no tests collected, or another observable failure signal.

## Security and Preservation

Verify exact registration before permission/state hooks, parent-row identity, actor/ancestor/permission/state ordering, and continued project-hook denial. Preserve configured Guardian provider/content-type behavior and request-resolved same-row substitution. Count domain-row SELECTs separately from permission/grant queries. Request authorization remains authoritative and unchanged.

## Manual-Only Verifications

Review the reference/migration/changelog wording against AC5 and the approved issue; the strict build validates structure but cannot prove the explanation. No interactive application UAT is needed for these backend corrections.

## Validation Sign-Off

- [ ] Final tasks mapped to AC1–AC6, threat IDs and exact commands
- [ ] All tasks have automated verification or explicit prerequisite creation
- [ ] No three consecutive tasks without automated verification
- [ ] All new test fixtures and symbols accounted for
- [ ] No watch-mode flags; broad runs use multiple workers
- [ ] New regressions and preservation selections pass
- [ ] Full suite and strict documentation build pass after implementation

Approval: pending implementation evidence. This document does not certify implementation.


## Prior cycle consensus (historical; C6/C7 corrected below)

## Consensus Summary

### Agreed Strengths

- The approved implementation remains bounded to the existing resolver's parent-model operand and one public identity predicate. The supplied object returns before child/M2M fallback (`src/crud_views_guardian/lib/views.py:294`–`:303`); public validation remains before delegation (`src/crud_views/lib/link_access.py:41`–`:70`).
- Current fixture instructions explicitly separate registration keys and paths, set provider none for the isolated Folder parent, observe real helper inputs and cold SQL, and preserve custom-key/card alias behavior. Configured grant semantics and gate ordering remain unchanged.
- The two wave-1 file sets are disjoint; wave 2 owns the coordinated references, migration/release notes and final affected/request/query/full-suite/docs gates. No implementation results are invented.

### Agreed Concerns

All three reviewers report the same invalid trailing-slash fixture paths in plans 01 and 02. This is one LOW finding, C6, grounded in E201 and the router's own slash appending. All three explicitly close C1–C5; their raw reviews preserve the verification rationale.

### Divergent Views

Fable labels the later migration checklist a LOW optional note; Grok explicitly finds no reopened AC5 issue. Both consider leaving that summary unchanged consistent with the bounded edit because it links to the detailed section being corrected. Neither requests another product mechanism or fixture matrix. Gemini adds a separate LOW fixture-setting clarification (C7): the configured Guardian content-type resolver is a dotted import string. Its extra read-first documentation advice is already bounded by the existing preservation instructions and immediate whole-module gate.

## Closure of cycle 1 findings

These are closures of planning omissions, not claims that implementation has passed. The revised tasks now contain the missing instructions, and this cycle's reviewer sign-offs verify those instructions against current source.

| Prior ID | Current disposition | Current task and source evidence |
|---|---|---|
| C1 — fixture registration precision (MEDIUM) | RESOLVED | Plan 01 actions at `06.53-01-PLAN.md:90`, `:110`, `:129` declare stock/delegating/denial keys and membership checks; plan 02 `:107` specifies manual-only CustomList registration and unique keys. These satisfy the metaclass's class-local declaration mechanism (`src/crud_views/lib/view/meta.py:17`) and duplicate guard (`src/crud_views/lib/viewset/__init__.py:353`). The newly introduced path-format issue is separately C6 below, not a reopened key/membership omission. |
| C2 — cold Folder provider (HIGH) | FULLY RESOLVED by reviewer sign-off | Plan 01 `:110` constructs the parent with `AncestorPolicy(provider="none")` and forwards real helper calls. The real helper returns before temporary-model permission lookup (`src/crud_views/lib/ancestors.py:680`–`:685`), allowing the public/default observations at `src/crud_views_guardian/lib/views.py:368` and `:339`. |
| C3 — grant representation/content-type scope (MEDIUM) | RESOLVED | Plan 01 `:129` pins default concrete/proxy grants and the proxy-specific resolver distinction; plan 03 `:90` publishes that limit. The permission namespace derives from the declared model (`src/crud_views_guardian/lib/viewset.py:131`), while Guardian receives the preserved instance (`src/crud_views_guardian/lib/ancestors.py:79`); the existing resolver is `tests/test1/test_ancestor_guardian.py:39`. |
| C4 — additional own-child documentation (MEDIUM) | RESOLVED | Plan 03 `:103`–`:104` explicitly names both migration sections, the later provider-none paragraph and both Unreleased helper bullets. These match `docs/migrating-1.0.md:117`, `:156`, `:2083`, `:2113`, and `CHANGELOG.md:32`, `:445`. |
| C5 — release-note/prose pins (HIGH) | FULLY RESOLVED by reviewer sign-off | Plan 03 `:104` mandates both #418 notes under Fixed, preserves the Added entry and single #414, and retains the Breaking prohibition and 16 hook substrings. The existing tests assert these at `tests/test1/test_link_access_docs.py:149`–`:194`; Fixed begins at `CHANGELOG.md:520`. |

## Current actionable findings

| ID | Severity / source | Evidence and mechanism | PLAN change still needed |
|---|---|---|---|
| C6 (Fable N1; corroborated by Grok and Gemini) | LOW | Plan 01 prescribes `create/`, `delegating_create/`, `deny_create/` at `06.53-01-PLAN.md:90`, `:110`, `:129`; plan 02 prescribes `explicit/`, `custom/` at `06.53-02-PLAN.md:107`. `src/crud_views/lib/check.py:19`–`:20` forbids leading/trailing slashes; `src/crud_views/lib/view/base.py:204` applies E201 to cv_path; `src/crud_views/lib/viewset/__init__.py:429`–`:432` appends the slash. The current instructions would create invalid fixture metadata and doubled trailing route separators even if direct-call tests pass. | Remove terminal slashes from those five path values, including both stock create assignments. Preserve distinct keys/paths and identity preconditions. No production change, new abstraction or broader fixture matrix is needed. |
| C7 | LOW — Gemini | Plan 01 `06.53-01-PLAN.md:90` and `:129` name `guardian.ctypes.get_default_content_type` as the default indirect resolver without explicitly distinguishing its import path from a callable. Installed `guardian/ctypes.py:11` passes `GET_CONTENT_TYPE` to `import_string`, so assigning the callable would fail before the fixture can exercise grants. The project already supplies `DEFAULT_CT = "guardian.ctypes.get_default_content_type"` at `tests/test1/test_guardian_content_types.py:26`. | Specify the dotted string literal (or reuse existing DEFAULT_CT), retaining PROXY_CT as the existing string constant. This is a fixture setup clarification only; no configuration API or production change is needed. |

### Incorporated, bounded or non-actionable notes

- Fable N2 notes the checklist summary at `docs/migrating-1.0.md:2441`–`:2443`. It does not assert that a compatible supplied parent follows its FK; it says the accepted inputs are a parent or foreign-key own child and links the detailed section already in plan 03. Plan 03 `:104` explicitly scopes qualifications to both named sections and requires an executor text review. This optional checklist clarification is not an unaddressed acceptance requirement or contradiction, so it does not add another actionable count.
- Fable's provider/resolver-fixture note states no change is needed; ordering is already in plan 01 `:90` and `:129`. Its suggestion to avoid promising broader content-type parity is already incorporated by plan 01's “existing provider semantics” instruction and plan 03 `:90`'s explicit current configured-resolver limit.
- Gemini suggests registering CustomList inside the isolated_routes build callback before cached urlpatterns are read. Plan 02 `:107` already places all setup in isolated_routes and requires registered identity before real calls; this is execution guidance for the existing fixture, not a missing mechanism.
- Gemini identifies two additional prose-pin tests to read first (`tests/test1/test_link_access_docs.py:237` and `:390`). Plan 03 `:90`/`:104` already requires preserving existing assertions and bounded direct-hook wording, and `:107` runs the whole module immediately. The advice improves navigation but adds no invisible acceptance condition.
- The M2M cross-product and deliberately inconsistent foreign-registry fixture are explicitly declined in the respective Round 1 ledgers. The parent-first branch and own-ViewSet identity mechanism remain covered; the deferrals respect the maintainability constraint and do not remove any of AC1–AC6.

## Cycle accounting

All three selected reviewers returned real, complete, source-cited reviews; no leading evidence-discount marker or diff-only lane is present. The two previous HIGH planning omissions have explicit current reviewer sign-off and are excluded. Historical HIGH labels, threat severities and overall risk assessments are not current concerns. No newly raised HIGH requires consensus-gate suppression. C6 is one unique current actionable LOW across plans 01/02; C7 is a separate actionable LOW fixture-setting clarification. Neither is explicitly incorporated or deferred yet, so both count despite reviewers calling them non-blocking for execution. Remaining incorporated or explicitly bounded advice is excluded by the contract. Source/fact-drift limits remain visible below and are not silently promoted to verification.

CYCLE_SUMMARY: current_high=0 current_actionable=2

## Current HIGH Concerns

None.

## Current Actionable Non-HIGH Concerns

- C6 (LOW): Remove trailing slashes from the prescribed fixture `cv_path` values in plan 01 tasks 1–3 and plan 02 task 2; the package validates paths without terminal slashes and appends them itself.

- C7 (LOW): Specify the default Guardian GET_CONTENT_TYPE as the dotted import string or existing DEFAULT_CT in plan 01 tasks 1 and 3, avoiding ambiguity with a callable.




## Research Findings

# Phase 06.53: Guardian create parent resolution and registered link targets — Research

**Researched:** 2026-11-29
**Domain:** Existing Django/Guardian link decisions; proxy identity and public target validation
**Confidence:** MEDIUM — official-document lookup tier returned by the research seam; defects additionally reproduced against checkout source.

<user_constraints>
## User Constraints (from CONTEXT.md)

The following decision text is copied verbatim from the phase context. [VERIFIED: .planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-CONTEXT.md:26-102]

<!-- DATA_R6W8P2K4_START -->
### Locked Decisions

### Authority and carry-forward rules

- Issue #418's settled maintainer decisions, implementation boundaries and all six acceptance criteria
  are the phase authority, preserved in `06.53-ISSUE-418.md`. This capture adds no product decision.
- Carry forward the link-access concept and completed stages' contracts except for the two explicit
  corrections in #418. Earlier stages' preservation requirements do not prohibit these approved fixes.
- Follow `CLAUDE.md`'s developer-maintainability rule: keep the changes bounded and traceable in the two
  existing entry points. Preserve proven code outside the issue's scope; add no registry abstraction,
  new configuration, alternate authorization path or permission/state decision cache.
- Keep the existing public import, signature, regular `LinkAccess` enum, false-denial boolean behavior,
  own-object validation and compatible-unsaved-own-object acceptance from Phase 06.52.

### Supplied-parent precedence and child fallback

- Apply the public checker's concrete-model compatibility rule in the default Guardian
  `cv_create_has_access` parent resolver. A supplied instance compatible with the declared parent's
  concrete model represents that supplied row, including a concrete instance or another compatible proxy.
- Keep the fix in `GuardianCreateViewPermissionRequired._cv_guardian_create_parent` so package links,
  the public checker, direct default-hook calls and project overrides delegating to `super()` agree.
- Resolve an own child through the declared single foreign key only when the supplied object fits
  solely as a child. Check the resulting parent using the same concrete-model compatibility rule.
- In self-referential nesting, when a Folder fits both roles, check that Folder. A caller intending its
  containing folder passes `folder.parent` explicitly. Do not follow the parent relation of an already
  supplied compatible parent.
- An explicitly supplied many-to-many parent remains valid. An ambiguous many-to-many child, missing
  parent or unrelated object still denies. Keep the existing missing-relation handling.
- Preserve actor, ancestor, permission and state ordering, the rendering-view argument, and the existing
  same-row substitution with the request-resolved instance. An already supplied parent costs zero
  ancestor-row lookups. Permission/grant queries still follow the configured provider, including
  Guardian's configured content type. This is not a blanket promise of zero permission queries.
- A project create hook can still deny after the declared gates pass. Direct default-hook calls retain
  their bounded immediate-parent rule; this fix does not add discovery of higher ancestors.

### Exact registered public targets

- At `check_link_access`, require the target class to be present by identity among the values returned
  by its own ViewSet's `get_all_views()`. Use `viewset.get_all_views().values()`.
- Place this check after the existing class and missing-ViewSet checks and before delegation or any
  permission/state hook. Raise `ImproperlyConfigured` with the existing `check_link_access` prefix.
- Inheriting `cv_viewset` and `cv_key` does not register a class. Do not use `_registered_key` to prove
  membership: its fallback to `cv_key` accepts precisely the unsupported case.
- A registered base, explicitly registered subclass and class registered under a custom key qualify.
  Membership is independent of whether that registry key equals `cv_key`.
- Preserve the list-to-card routing alias. Package renderers already obtain registered targets; keep
  their private check path, the URL router and request authorization unchanged.

### Documentation and acceptance evidence

Carry all six issue acceptance criteria into planning:

1. On a real stock Guardian create with a proxy-declared parent and provider `none`, the same saved row
   supplied as concrete or proxy is allowed for an active actor. Exercise the public checker and default
   hook, using their respective result contracts.
2. Use a self-referential fixture with distinct folder and containing-folder PKs. Supply a freshly loaded
   folder with an uncached parent relation, observe the object reaching the parent permission check and
   capture SQL around the call. Both representations check the supplied folder's PK with zero Folder
   SELECTs. Exercise an override that delegates to `super()`.
3. Cover the direct Book-to-Publisher single-FK fallback with a proxy-declared parent. Retain explicit
   parent, many-to-many, missing-parent and denial cases, including a project create hook denying after
   the declared gates pass.
4. Prove registered-base, explicitly registered-subclass and custom-key acceptance. Reject an unregistered
   subclass inheriting ViewSet/key with the prefixed configuration error and zero permission/state-hook
   calls. Preserve the existing list-to-card alias resolving to the registered card class.
5. Update the Guardian and public link-access references. Put the overlap example and `folder.parent`
   migration advice beside existing pre-1.0 link-hook guidance. Record both corrections in the unreleased
   changelog. Follow the repository rule pairing any new Breaking entry with `docs/migrating-1.0.md`.
6. Run affected public-link, Guardian create/parent and consumer tests, then the full suite with multiple
   pytest workers. Preserve request-authorization and query-count regressions. Historical passing results
   are orientation, not fresh evidence for these corrections.

### the agent's Discretion

The maintainer selected capture of the approved handover, leaving bounded implementation details to
planning. These include precise error wording after the required prefix, regression-fixture/test
organization, commit/task grouping and documentation wording/placement within the specified references.
The resolver location, compatibility rule, precedence, public registry boundary and acceptance behavior
are settled. A newly discovered conflict that would change those contracts must be surfaced with evidence.

### Deferred Ideas (OUT OF SCOPE)

No new ideas were raised. The receipt line-ending test remains separate, and stage 4 permission-aware
breadcrumbs remains the next story after the feature branch merges to `main`, as the issue specifies.
<!-- DATA_R6W8P2K4_END -->
</user_constraints>

## Project Constraints (from AGENTS.md)

AGENTS.md resolves to CLAUDE.md in this checkout (fresh filesystem inspection). The applicable directives are:

- Keep decisions understandable and maintainable by the developer; choose the simplest bounded solution, preserve proven paths, document unsupported cases, prefer self-contained opt-in additions, and account for hidden state, abstractions, extra queries and cognitive cost. [VERIFIED: CLAUDE.md:19-30]
- Broad pytest runs use multiple workers: the explicit examples are `pytest tests -n auto` and bounded `-n N`; use serial only for a concrete isolation/debugging reason or a tiny selection, and do not interrupt a running verification just to change worker count. [VERIFIED: CLAUDE.md:45-52,129-135]
- Follow the existing fixture naming convention: `cv_<model>`, `user_<model>_<permission>`, `client_user_<model>_<permission>`. [VERIFIED: CLAUDE.md:133-135]
- Preserve attribute/key conventions: `cv_`; `list`, `detail`, `create`, `update`, `delete`, `workflow`, `manage`; permission mapping list/detail→view, create→add, update→change, delete→delete; workflow methods use `wf_`. [VERIFIED: CLAUDE.md:139-142]
- Use line length `120` and double quotes. Existing tooling is `task format`, `task check`, `task build`, `task docs`; build system `hatchling` and version manager `bump-my-version`. The commit hook runs `ruff-format`. [VERIFIED: CLAUDE.md:54-66,143-146]
- Any new `### Breaking` entry in `CHANGELOG.md` also updates `docs/migrating-1.0.md` before 1.0. [VERIFIED: CLAUDE.md:147]
- After shipping, run `$gsd-map-codebase`. If later explicitly asked to create a phase worktree, use `$gsd-workspace --new` and the documented phase naming convention; check for an existing workspace first. Neither action belongs to this research task. [VERIFIED: CLAUDE.md:68-87]
- Preserve baseline goldens unless an authoritative requirement changes markup. This issue requests no template change. [VERIFIED: .planning/REQUIREMENTS.md:7-9; .planning/ROADMAP.md:2557-2561]

## Summary

Both reported defects were reproduced against checkout source. A stock nested Guardian create declared under PublisherProxy with provider `none` allows the saved proxy representation but denies the same Publisher row as its concrete class; its direct Book foreign-key fallback also denies. An unregistered subclass of a registered list is accepted and runs its different state hook. The reproduction used the real public function and default Guardian hook, not a mocked permission result. [VERIFIED: fresh 2026-11-29 diagnostic output below; src/crud_views_guardian/lib/views.py:281-303; src/crud_views/lib/link_access.py:41-70]

Limit production work to the two approved entry points. In the Guardian resolver, obtain the declared parent's concrete model once and use it for both parent checks; keep the child check, M2M exclusion and missing-relation handling. At the public boundary, check exact target identity among registry values immediately after the class/ViewSet checks. The existing private engine and helper preserve gate order, provider semantics and request-resolved same-row substitution. [VERIFIED: src/crud_views_guardian/lib/views.py:291-303,334-370; src/crud_views/lib/link_access.py:41-70,124-141; src/crud_views/lib/ancestors.py:649-686]

**Primary recommendation:** Plan one focused production/regression slice for each entry point, then the coordinated reference/migration update and final affected/full validation. No dependency changes or new general abstractions are needed.

## Architectural Responsibility Map

| Capability | Primary tier | Secondary tier | Planning rationale |
|---|---|---|---|
| Validate the public target | Python server library, public boundary | Existing ViewSet registry | Identity membership is configuration validation before authorization. [VERIFIED: src/crud_views/lib/link_access.py:41-70; src/crud_views/lib/viewset/__init__.py:237-238,352-354] |
| Normalize direct Guardian create input | Python server library, default create resolver | Django model metadata | The resolver already owns supplied-parent precedence and bounded FK fallback. [VERIFIED: src/crud_views_guardian/lib/views.py:281-303] |
| Decide ancestor and own permissions/state | Existing Python authorization helpers | Configured Django/Guardian providers | Preserve the current helper and state-after-permission order. [VERIFIED: src/crud_views/lib/ancestors.py:654-686; src/crud_views/lib/link_access.py:124-141] |
| Enforce a real request | Existing server request gates | Database/Guardian | An allowed link does not authorize a request or establish object membership. [VERIFIED: docs/reference/link_access.md:122-127] |
| Measure domain-row queries | Test database layer | pytest + Django query capture | Existing cold-object tests distinguish domain SELECT/JOIN activity from permission work. [VERIFIED: tests/test1/test_public_link_access.py:610-641] |

<phase_requirements>
## Phase Requirements

No global IDs are assigned: the roadmap explicitly says `**Requirements**: None assigned; use the approved issue acceptance criteria.` The AC labels below are only ordinal references to issue #418, not new global requirement IDs. [VERIFIED: .planning/ROADMAP.md:2553-2554]

| Issue criterion | Required evidence | Research support |
|---|---|---|
| AC-1 | Real stock Guardian create, proxy-declared parent, provider none; concrete/proxy saved-row parity through public function and default hook | Reproduced failure; reuse Publisher/PublisherProxy and existing isolated routes. [VERIFIED: phase issue snapshot:36; tests/test1/app/models.py:32-62; tests/test1/test_ancestor_authorization.py:46-76] |
| AC-2 | Fresh self-FK row, distinct containing-folder PK, observed permission input, zero Folder SELECTs, delegating override | Reproduced one-query failure; transaction-backed isolated model pattern and cold SQL recipe below. [VERIFIED: phase issue snapshot:37; tests/test1/test_delete_inspection.py:1215-1250; tests/test1/test_public_link_access.py:610-641] |
| AC-3 | Direct Book FK fallback under proxy parent plus explicit/M2M/missing/unrelated/denial preservation | Existing resolver and helper tests cover retained shapes; add proxy fallback and false override coverage. [VERIFIED: phase issue snapshot:38; tests/test1/test_guardian.py:337-414; tests/test1/test_public_link_access.py:447-471] |
| AC-4 | Registered base/subclass/custom key accepted; inherited unregistered target errors before hooks; list/card alias preserved | Metaclass registers only declarations; exact values and fallback exposed below. [VERIFIED: phase issue snapshot:39; src/crud_views/lib/view/meta.py:15-28; src/crud_views/lib/viewset/__init__.py:352-379] |
| AC-5 | Guardian/public reference, overlap migration advice, both unreleased corrections | Four existing documentation surfaces and prose tests identified below. [VERIFIED: phase issue snapshot:40; docs/reference/guardian.md:360-390; tests/test1/test_link_access_docs.py:237-245,413-458] |
| AC-6 | Affected tests, then full multicore suite; unchanged request and query regressions | Executable lanes below; only six baseline cases and strict docs build run during research. [VERIFIED: phase issue snapshot:41; fresh 2026-11-29 validation output below] |

“Phase issue snapshot” above denotes `06.53-ISSUE-418.md` in this phase directory, opened in full this session.
</phase_requirements>

## Standard Stack

Retain installed versions for this bounded correction. These names already occur in the project manifest: `"django (>=4.2.0)"`, `"pydantic (>=2.2.1)"`, `"django-guardian>=2.4"`, `"pytest"`, `"pytest-django"`, `"pytest-xdist"`, `"mkdocs (>=1.6.1)"`. [VERIFIED: pyproject.toml:25-34,52-54,60-82]

| Component | Installed version | Installed release published | Role |
|---|---:|---|---|
| Python | 3.12.3 | Not queried | Existing cached test interpreter |
| Django | 6.0.10 | 2026-11-03 | ORM, model metadata, exceptions, SQL capture |
| django-guardian | 3.5.2 | 2026-10-20 | Existing object-permission backend |
| Pydantic | 2.14.3 | 2026-11-05 | Existing ViewSet/policy models |
| pytest | 9.2.0 | 2026-10-27 | Existing regression runner |
| pytest-django | 4.14.0 | 2026-08-10 | Database fixtures and Django setup |
| pytest-xdist | 3.8.0 | 2025-07-01 | Required multicore execution |
| MkDocs | 1.6.1 | 2024-08-30 | Strict reference build |

Version observations came from fresh interpreter/importlib metadata and `mkdocs --version` probes; publication dates came from the respective exact-version release entries in the official PyPI JSON API. Registry “latest” was Django 6.1.3 and Pydantic 2.14.4; do not turn this fix into an upgrade. No claim is made about untested runtime combinations. [VERIFIED: fresh 2026-11-29 environment and PyPI JSON probes; CITED: https://pypi.org/pypi/Django/json; CITED: https://pypi.org/pypi/django-guardian/json; CITED: https://pypi.org/pypi/pydantic/json; CITED: https://pypi.org/pypi/pytest/json; CITED: https://pypi.org/pypi/pytest-django/json; CITED: https://pypi.org/pypi/pytest-xdist/json; CITED: https://pypi.org/pypi/mkdocs/json]

**Installation:** none. **Package Legitimacy Audit:** not applicable; this phase neither adds nor installs external packages. No package is recommended from a search-discovered name.

## Architecture Patterns

### System architecture diagram

The diagram summarizes the existing flow, inserting only the approved target boundary and correcting the existing resolver's compatibility predicate. [VERIFIED: src/crud_views/lib/link_access.py:33-70,124-141; src/crud_views_guardian/lib/views.py:281-370; phase issue snapshot:24-32]

```mermaid
flowchart TD
    A[Caller: target class, user, known objects] --> B{Class + ViewSet + exact registry identity valid?}
    B -->|No| X[ImproperlyConfigured before hooks]
    B -->|Yes| C[Existing public object and ancestor validation]
    C --> D[Existing private link engine]
    P[Package renderer: registered target and known ancestry] --> D
    D --> E[Existing actor and declared ancestor gates]
    E -->|Denied| F[Permission denial; skip state]
    E -->|Passed| G[Create hook or existing own permission]
    G --> R{Input compatible with declared parent concrete model?}
    R -->|Yes| S[Use supplied row]
    R -->|No, own child with single FK| T[Resolve declared FK and validate parent]
    R -->|Other or ambiguous| F
    S --> U[Existing immediate-parent helper and provider]
    T --> U
    U -->|Denied| F
    U -->|Passed| V[Existing state decision]
    V --> W[LinkAccess result]
    Q[Separate HTTP request] --> H[Existing request authorization and membership]
```

### Component responsibilities and bounded edit locations

| Component | Required action | Preserve |
|---|---|---|
| `check_link_access` in `src/crud_views/lib/link_access.py` | Add inline registry identity validation after class/ViewSet presence checks | Signature, enum, object/ancestor validation, delegation and all private functions. [VERIFIED: src/crud_views/lib/link_access.py:22-70] |
| `_cv_guardian_create_parent` in `src/crud_views_guardian/lib/views.py` | Use declared parent concrete model in both existing parent compatibility checks; update its immediate documentation | Own-child model test, declared FK lookup, M2M exclusion, exception handling, hook/gate order. [VERIFIED: src/crud_views_guardian/lib/views.py:281-303,334-370] |
| Public-link/Guardian tests | Add real behavioral regressions using existing isolation conventions | Existing permission, state, request and cost expectations. [VERIFIED: tests/test1/test_public_link_access.py:80-89,447-471,610-641] |
| Four documentation surfaces | Correct existing descriptions in place | Historical promises outside these two corrections and existing headings used by prose tests. [VERIFIED: tests/test1/test_link_access_docs.py:237-245,413-458] |

Paths in this table are edit targets, not proposed new runtime directories. No production restructuring is warranted.

### Pattern 1: Concrete compatibility without replacing the supplied instance

Django proxies use the original model's table; querying the concrete versus proxy class still returns the requested Python representation. This is why declared-class `isinstance` rejects a valid concrete representation. [CITED: https://docs.djangoproject.com/en/6.0/topics/db/models/#proxy-models]

The public checker already uses `expected = chain[index][1].model._meta.concrete_model` and `isinstance(ancestor_obj, expected)`. Reuse that predicate locally in the resolver. Do not re-fetch, cast, or change Guardian's configured content type. [VERIFIED: src/crud_views/lib/link_access.py:63-68; src/crud_views_guardian/lib/ancestors.py:4-7,66-79]

Current resolver statements, quoted verbatim:

<!-- DATA_K7P3H9V2_START -->
```python
parent_model = parent.viewset.model
if isinstance(obj, parent_model):
    return obj
```
<!-- DATA_K7P3H9V2_END -->

The candidate check is `return candidate if isinstance(candidate, parent_model) else None`. Changing that single local model reference reaches both checks without introducing another helper. Keep supplied-parent precedence before the child/FK branch. [VERIFIED: src/crud_views_guardian/lib/views.py:293-303]

The same-row helper deliberately compares concrete model, PK and database, then substitutes the request-resolved object. Its literal comparison is `type(a)._meta.concrete_model is type(b)._meta.concrete_model and a.pk == b.pk and a._state.db == b._state.db`. Do not modify this helper. [VERIFIED: src/crud_views/lib/ancestors.py:649-651,675-679]

### Pattern 2: Exact registry identity, independent of keys

The registry returns its existing mapping with `return self._views`; registration stores `self._views[key] = view_class`. The metaclass reads `cv_viewset = attrs.get("cv_viewset")`, so inherited attributes alone do not register a subclass. Use `any(registered is target for registered in viewset.get_all_views().values())` at the public boundary. This expression is the approved implementation recommendation, not an already-present guard. [VERIFIED: src/crud_views/lib/viewset/__init__.py:237-238,352-354; src/crud_views/lib/view/meta.py:15-24; phase issue snapshot:26,32]

Do not equate membership with matching `cv_key`: `_registered_key` ends in `return view_class.cv_key` even when no identity matched. Preserve the alias exactly as defined: `if not self.is_view_registered(key) and key == "list" and self.is_view_registered("card"): return self._views["card"]`. Test the class returned by that alias, rather than treating a routing key as a public target. [VERIFIED: src/crud_views/lib/ancestors.py:256-261; src/crud_views/lib/viewset/__init__.py:375-379]

## Don't Hand-Roll

| Problem | Avoid | Reuse |
|---|---|---|
| Parent compatibility | MRO walkers, content-type lookup or converting the supplied row | Existing concrete-model predicate; keep the original instance |
| Target registration | Registry wrapper, key normalization or subclass-name inference | Existing registry values with identity |
| Parent permission | Another authorization path or cached link decisions | Existing immediate-parent helper and configured provider |
| Test isolation | Permanent global registration or ad hoc global cleanup | `isolated_routes` snapshot/restore and isolated model/table fixture |
| SQL observation | Timing thresholds or a blanket zero-permission-query assertion | Django query capture plus a domain-table SELECT/JOIN assertion |

These recommendations follow the locked two-entry-point boundary and existing helper implementations; they add no new architecture. [VERIFIED: phase issue snapshot:28-32; src/crud_views/lib/ancestors.py:654-686; tests/test1/test_ancestor_authorization.py:46-76; tests/test1/test_public_link_access.py:610-641]

## Common Pitfalls

1. **Mocking away the defect.** The existing compatible-instance matrix uses plain core list/detail targets, and existing Guardian admission tests replace the create hook. Neither proves stock Guardian default resolution under a proxy parent. Add a real Guardian create without overriding its hook for AC-1. [VERIFIED: tests/test1/test_public_link_access.py:255-299,447-471]
2. **Warm FK makes the query test meaningless.** Loading a related object through an uncached forward descriptor invokes a database fetch and then caches it. Assignment during fixture construction can already cache the parent. Reload each concrete/proxy row before every measured public/default/delegating call; assert an empty relation cache before and after. [VERIFIED: installed Django 6.0.10 django/db/models/fields/related_descriptors.py:237-264; tests/test1/test_public_link_access.py:610-641]
3. **The final state object is insufficient evidence.** The engine sends the original known ancestor to state even if the default create hook resolves another row. Spy on the actual immediate-parent helper/permission-provider input as well as the result. [VERIFIED: src/crud_views/lib/link_access.py:136-141; src/crud_views_guardian/lib/views.py:338-339,368-370]
4. **Provider none means no provider call.** The helper returns before `_ancestor_has_permission` under `if provider == "none": return True`. For the unprotected parity test wrap the helper at its use site and delegate to the real implementation; for a protected identity test additionally observe the provider. Do not expect an object-grant spy to run under none. [VERIFIED: src/crud_views/lib/ancestors.py:680-686]
5. **Over-broad normalization changes child acceptance.** Leave `isinstance(obj, cls.cv_viewset.model)` unchanged: the issue corrects parent compatibility, not every model-type predicate. An explicit M2M parent must return before `parent.many_to_many_through_attribute` rejects child fallback. [VERIFIED: src/crud_views_guardian/lib/views.py:295-303; phase issue snapshot:24-25]
6. **Registry acceptance depends on identity, not registration key equality.** Register an inherited subclass under a fresh custom key without changing its inherited key; acceptance must still work. A subclass that explicitly declares the same ViewSet and an already-used key will hit the existing duplicate-registration check, so use explicit registration under a fresh key in that control. [VERIFIED: src/crud_views/lib/view/meta.py:17-24; src/crud_views/lib/viewset/__init__.py:352-354]
7. **Documentation tests pin retained prose.** Several tests search current headings and exact contract phrases. Amend the relevant descriptions without weakening those preservation assertions or rewriting unrelated guidance. [VERIFIED: tests/test1/test_link_access_docs.py:237-245,413-458]
8. **Baseline passes are not proof of a fix.** The research reproduction below demonstrates missing coverage while six existing cases pass. The full suite and new regressions must run after implementation. [VERIFIED: fresh 2026-11-29 probe and pytest outputs below]

## Code Examples

### Existing contracts to preserve

Verbatim public enum/signature definitions and private values:

<!-- DATA_N2J8Q5C1_START -->
```python
_LINK_ALLOWED = "allowed"
_LINK_PERMISSION = "permission"
_LINK_STATE = "state"

class LinkAccess(Enum):
    """A link's permission/state outcome; only ALLOWED is true in a boolean check."""
    ALLOWED = _LINK_ALLOWED
    DENIED_PERMISSION = _LINK_PERMISSION
    DENIED_STATE = _LINK_STATE

    def __bool__(self) -> bool:
        return self is LinkAccess.ALLOWED

def check_link_access(target, user, *, obj=None, known_ancestors=()) -> LinkAccess:
    ...
```
<!-- DATA_N2J8Q5C1_END -->

Whitespace and omitted function body aside, these are the current declarations; public tests assert names, positional/keyword convention and boolean behavior. Existing configuration messages start with `check_link_access`, for example `"check_link_access requires a target with a ViewSet."`. New target-membership wording after that prefix is planner discretion. [VERIFIED: src/crud_views/lib/link_access.py:16-45; tests/test1/test_public_link_access.py:44-60]

### Regression fixture recipe

Use the existing Publisher/PublisherProxy and Book models for AC-1/AC-3. Their defining declarations are `class PublisherProxy(Publisher)`, `proxy = True` and `publisher = models.ForeignKey(Publisher, on_delete=models.CASCADE, related_name="books")`. The policy union is `AncestorProvider = Literal["model", "guardian", "none"]`. Set provider none on the **parent** ViewSet. [VERIFIED: tests/test1/app/models.py:53-62; src/crud_views/lib/ancestor_policy.py:9-10,17,55-60]

For AC-2, add a self-contained transactional test fixture: a real self-FK Folder model plus its proxy, isolated with Django `isolate_apps`, a table created before the test and removed in `finally`, and temporary ViewSets behind `isolated_routes`. This mirrors existing real-row isolated-table tests and avoids modifying the shared model catalogue or adding a migration just for one regression. [VERIFIED: tests/test1/test_delete_inspection.py:1215-1250; tests/test1/test_ancestor_authorization.py:46-76]

Recommended test sequence:

1. Create a containing folder and a different child folder, and assert their PKs differ.
2. Declare the parent ViewSet with the proxy and the create ViewSet with the concrete self-FK model. The parent FK attribute must be explicit because generated temporary ViewSet names differ from the relation name.
3. Reload the supplied row through each model manager **outside** SQL capture. Verify its parent relation is uncached. Do not use select-related or touch the FK descriptor during setup.
4. Wrap the Guardian module's existing imported `_immediate_parent_access` at its use site, forwarding to the original helper. Capture the object passed, PK, and rendering-view argument. A public call intentionally invokes it twice; a direct default hook once.
5. Measure the public call and direct hook separately, with a new reload for each. Repeat through an override that calls `super()`. Assert the public enum result separately from the hook's boolean result.
6. Assert every observed non-null parent is the supplied row with its PK, and no SQL SELECT/JOIN touches the Folder table; verify the relation remains uncached. Add the explicit containing-folder input as a control, loading it before measurement.
7. Retain/add the protected-parent control with grants on the supplied row and denial on another row, so the check cannot silently authorize the wrong row.

This is a proposed test design derived from the reproduced defect, existing double-gate implementation, and existing cold-object SQL assertions. The configured attribute API is `return self.attribute if self.attribute else self.viewset.name`. [VERIFIED: fresh probe below; src/crud_views_guardian/lib/views.py:334-370; src/crud_views/lib/viewset/parentviewset.py:62-66; tests/test1/test_public_link_access.py:610-641]

### Fresh diagnostic results

Fresh source probe on 2026-11-29, before implementation: real saved Publisher/Book rows, active Django user, stock Guardian create with proxy-declared parent/provider none; separate isolated self-FK fixture with containing PK 1 and supplied PK 2, delegating create override, each input freshly loaded, and a wrapping immediate-parent spy. No production code was patched. [VERIFIED: executed disposable probe, exit 0]

<!-- DATA_F4B9M7T3_START -->
```text
stock Publisher public DENIED_PERMISSION hook False
stock PublisherProxy public ALLOWED hook True
single_fk False
self ProbeFolder public result DENIED_PERMISSION supplied_pk 2 gate_pks [2, None] folder_selects 1
self ProbeFolder hook result False supplied_pk 2 gate_pks [None] folder_selects 1
self ProbeFolderProxy public result ALLOWED supplied_pk 2 gate_pks [2, 2] folder_selects 0
self ProbeFolderProxy hook result True supplied_pk 2 gate_pks [2] folder_selects 0
registry Registered member True result ALLOWED
registry Unregistered member False result DENIED_STATE
```
<!-- DATA_F4B9M7T3_END -->

The isolated probe used a normal active unsaved User instance because provider none does not need user/grant persistence. Acceptance tests should use the existing database-backed user fixture convention; the domain parent/child rows in this probe were saved and loaded through real managers. [VERIFIED: executed probe setup; tests/test1/test_ancestor_authorization.py:83-90]

## Documentation Delivery

| Surface | Bounded update |
|---|---|
| `docs/reference/link_access.md` | Under “Caller inputs and validation,” define exact registered class membership, inherited-subclass rejection, explicit/custom-key acceptance and the prefixed exception before hooks; keep enum and object compatibility contracts. [VERIFIED: docs/reference/link_access.md:23-68] |
| `docs/reference/guardian.md` | Correct “What the create access helpers accept”: concrete-compatible parent first, child FK only for child-only input, self-FK overlap and explicit containing parent; preserve M2M/missing input limits and content-type/provider rules. [VERIFIED: docs/reference/guardian.md:287-311,360-390] |
| `docs/migrating-1.0.md` | Beside current Link access hooks/direct-create guidance, explain Folder overlap and explicit `folder.parent`, plus registered public targets; retain bounded default-hook limitations. [VERIFIED: docs/migrating-1.0.md:148-174; phase issue snapshot:25,40] |
| `CHANGELOG.md` | Record both corrections under Unreleased; extend relevant hook migration guidance if using Breaking. [VERIFIED: CHANGELOG.md:3-37; CLAUDE.md:147] |

Update existing prose tests only where their specific old sentence conflicts with #418, and add focused assertions/executable examples for the newly documented contracts. Preserve the existing public example fences and request-authorization wording. [VERIFIED: tests/test1/test_link_access_docs.py:22-27,237-245,413-458]

## State of the Art

| Existing approach | Approved correction | Scope |
|---|---|---|
| Parent validation uses declared proxy class | Check against declared parent's concrete model, preserving original instance | The existing default resolver only. [VERIFIED: src/crud_views_guardian/lib/views.py:293-303; phase issue snapshot:24] |
| Public target accepted through inherited attributes | Exact registered-class identity required | Public boundary only. [VERIFIED: src/crud_views/lib/link_access.py:41-70; phase issue snapshot:26,32] |

No framework migration, rename, database migration or cache rollout is proposed; a Runtime State Inventory is therefore inapplicable to this correction. The runtime grant lifetime and request gates remain the established contract. [VERIFIED: phase issue snapshot:28-32; docs/reference/guardian.md:187-216]

## Environment Availability

| Dependency | Observation | Fallback/action |
|---|---|---|
| Cached test interpreter | `.nox/tests-3-12-django-6-0/bin/python` executes; Python 3.12.3, Django 6.0.10 and listed dependencies imported | Use existing environment; no install |
| Checkout imports | `PYTHONPATH=src:.` resolved both package imports into checkout source | Keep prefix for local source verification |
| SQLite test databases | Existing settings use `"ENGINE": "django.db.backends.sqlite3"` and `"NAME": ":memory:"` | No external database service |
| MkDocs | `.venv/bin/mkdocs` executes, version 1.6.1; strict build passed | Use existing environment |
| Context7 MCP / ctx7 CLI | No matching MCP tool and no executable found in this session | Official Django/OWASP web sources consulted |
| Knowledge graph | GSD status returned `"exists": false` | Direct source reading used |

Runtime paths above were executed, not inferred from a directory convention. The nox source defines `@nox.session(python=["3.12", "3.13", "3.14", "3.15"], venv_backend="uv")` and `DJANGO_VERSIONS = ["4.2", "5.2", "6.0"]`; this is configuration, not evidence that every combination passes. [VERIFIED: fresh 2026-11-29 commands; tests/test1/conftest.py:107-116; noxfile.py:3,20-28]

**Missing blocking dependencies:** none observed for the bounded local source/docs checks. Installed-distribution, recorder-enabled and full version-matrix certification are separate from this research's evidence. [VERIFIED: fresh environment probes; noxfile.py:5-17,30-57]

## Validation Architecture

Enabled configuration is explicit: `"nyquist_validation": true` and `"security_enforcement": true`. [VERIFIED: .planning/config.json:24,48]

### Test framework

| Property | Value |
|---|---|
| Framework | pytest 9.2.0 + pytest-django 4.14.0 + pytest-xdist 3.8.0, observed in the cached interpreter |
| Configuration | `addopts = "--strict-markers"`; Django configured in `pytest_configure()` |
| Quick research baseline | Command Q below: six selected cases, freshly passed |
| Affected/regression checks | Commands A and R below |
| Full phase gate | Command F below, followed by strict docs build D |

Configuration evidence: [VERIFIED: pyproject.toml:145-146; tests/test1/conftest.py:51-141; fresh interpreter metadata and selected pytest output]

### Issue acceptance → test map

| Criterion | Behavior | Type | Command | Coverage work |
|---|---|---|---|---|
| AC-1 | Saved concrete/proxy parity on stock Guardian create/public + default hook | Database integration | A | Add; existing core compatibility tests do not cover default Guardian normalization |
| AC-2 | Self-FK precedence, uncached relation, zero domain SELECTs, delegating override | Database integration + SQL observation | A | Add isolated real model fixture and focused cases |
| AC-3 | Proxy-declared single-FK fallback and retained denials/override authority | Database integration | A | Add proxy case; retain existing parent/M2M/admission tests |
| AC-4 | Exact registration, before-hooks error, custom key and list/card alias | Unit/metadata | A | Add identity cases to public suite; reuse authorization watcher |
| AC-5 | Reference/migration/changelog contract | Documentation + executable examples | A + D | Extend existing documentation tests |
| AC-6 | Request/consumer/query regressions and whole-suite safety | Integration/regression | A, R, F | Run after implementation; no pin regeneration to absorb unexplained changes |

Current coverage anchors are the public validation watcher, stock Guardian direct helper cases, no-grant create requests, and consumer cost captures. [VERIFIED: tests/test1/test_public_link_access.py:80-89,447-471; tests/test1/test_guardian.py:337-414; tests/test1/test_guardian_parent_none.py:314-355; tests/test1/test_link_consumer_costs.py:500-526]

### Runnable commands

Run from repository root. Q was executed exactly as shown and returned **6 passed in 2.01s**. A/R/F are verified existing-file selections and available-runner commands for execution; they were **not run broadly during research**. Newly added cases are collected by A. Local source mode is intentional: nox's installed-distribution lane instead clears PYTHONPATH. [VERIFIED: fresh Q result; noxfile.py:5-17,30-57]

```bash
# Q — narrow baseline / quick smoke
PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_public_link_access.py::test_public_signature_and_enum tests/test1/test_guardian.py::test_create_cv_has_access_child_missing_relation_denied tests/test1/test_public_link_access.py::test_public_guardian_create_admission -n 6 -q

# A — affected contracts and newly added regressions
PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_public_link_access.py tests/test1/test_guardian.py tests/test1/test_guardian_parent_none.py tests/test1/test_guardian_child_link_visibility.py tests/test1/test_guardian_content_types.py tests/test1/test_link_access.py tests/test1/test_link_consumers.py tests/test1/test_link_access_docs.py -n 6 -q

# R — request/trace/query/matrix preservation
PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_authorization_matrix.py tests/test1/test_guardian_inactive.py tests/test1/test_ancestor_*.py tests/test1/test_access_trace*.py tests/test1/test_link_access_matrix.py tests/test1/test_link_consumer_costs.py tests/test1/test_guardian_checker_costs.py tests/test1/test_navbar_costs.py -n 6 -q

# F — required full source suite after affected tests pass
PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests -n 6 -q

# D — strict documentation gate
.venv/bin/mkdocs build --strict
```

Fresh D-equivalent used `.venv/bin/mkdocs build --strict --site-dir /tmp/cv-0653-research-docs` to keep research output outside the checkout: **Documentation built in 1.39 seconds**, exit 0. This certifies the current docs baseline only. [VERIFIED: fresh 2026-11-29 strict-build output]

### Sampling rate and Wave 0

- Per production task: run its new targeted regression nodes plus the matching existing preservation cases; replace Q's smoke selection with those exact node IDs once authored.
- Per combined implementation slice: run A. Before phase acceptance: run R, F and D.
- No test framework installation is needed. Add the isolated self-FK fixture and new behavioral tests in the owned Guardian/public test area; do not create another shared framework.
- The small selected baseline took 2.01 seconds; full test runtime is not estimated as a guarantee. Prior phase full-suite counts/timings are historical, not current acceptance evidence. [VERIFIED: fresh Q output; .planning/STATE.md:43-53]

## Security Domain

Use ASVS **5.0** labels: V2 Validation and Business Logic, V6 Authentication and V8 Authorization. The role template's V2-authentication/V4-access-control labels belong to an older numbering scheme; do not mix them into a 5.0 assessment. This phase is a server-side link-decision consistency correction, not a replacement for request authorization. [CITED: https://github.com/OWASP/ASVS/blob/master/5.0/en/0x11-V2-Validation-and-Business-Logic.md; CITED: https://github.com/OWASP/ASVS/blob/master/5.0/en/0x15-V6-Authentication.md; CITED: https://github.com/OWASP/ASVS/blob/v5.0.0/5.0/en/0x17-V8-Authorization.md; VERIFIED: docs/reference/link_access.md:122-127]

| Applicable category | Phase control / regression |
|---|---|
| V2 — validation | Reject unregistered public targets before any hooks; retain all existing type/container/object validation |
| V6 — authentication preservation | Retain signed-in/active admission, including provider none and inactive superusers |
| V8 — authorization | Observe the supplied parent row; preserve provider, ancestor order, override denial and authoritative request gates |
| Session management / cryptography | No change proposed; existing request/session mechanisms are outside the two approved edit points |

The applicable control mapping is a research recommendation based on official categories and this phase's locked scope. [CITED: official ASVS links above; VERIFIED: phase issue snapshot:24-32]

| Threat pattern | STRIDE | Standard mitigation / evidence |
|---|---|---|
| Link result comes from a subclass the URL never serves | Tampering / elevation of privilege | Exact registry identity before permission/state hooks |
| Overlapping child/parent input checks a containing row | Elevation of privilege / information disclosure | Parent-first concrete compatibility plus cold SQL/input-identity regression |
| True override bypasses actor or declared gates | Elevation of privilege | Keep existing gates before hook and false override after permitted gates |
| Shared grant cache treated as cached authorization decision | Elevation of privilege | Preserve user-owned grant lifetime; evaluate permission/state on each decision |

These are bounded design risks and regression objectives, not claims of an HTTP authorization bypass. Existing gates already enforce the request boundary. [VERIFIED: src/crud_views_guardian/lib/views.py:334-370; docs/reference/guardian.md:187-216; docs/reference/link_access.md:122-127]

## Assumptions Log

No unresolved product assumptions are promoted to locked decisions. All factual findings above are linked to opened source, official documentation or fresh command observations. New regression organization and precise diagnostic wording are recommendations within the context's explicit planner discretion.

## Open Questions

No product question blocks planning. The planner must choose the precise error sentence after the existing prefix and the final test grouping. A concrete conflict discovered during implementation must be surfaced with evidence rather than broadening scope. [VERIFIED: phase CONTEXT.md:96-102]

## Sources

### Repository and fresh observations

- Phase CONTEXT.md, complete issue #418 snapshot, ROADMAP phase entry, PROJECT.md, REQUIREMENTS.md and current STATE.md.
- Canonical concept sections 9, 12.1, 12.6–12.8 and 13, plus Phase 06.50–06.52 context; their older stage restrictions are qualified by the explicit #418 corrections.
- Opened implementation, test and documentation files cited inline. Local discrete values are quoted beside their source references.
- Fresh disposable database/registry probe, runtime/import-origin checks, six-case pytest run and strict documentation build. Only the research document is a deliverable; disposable probes were outside the checkout.

### Official documentation and provider seam — MEDIUM

- [Django proxy models](https://docs.djangoproject.com/en/6.0/topics/db/models/#proxy-models): shared table and requested runtime class.
- [OWASP ASVS 5.0 authorization](https://github.com/OWASP/ASVS/blob/v5.0.0/5.0/en/0x17-V8-Authorization.md): trusted service authorization and per-object controls.
- [OWASP validation](https://github.com/OWASP/ASVS/blob/master/5.0/en/0x11-V2-Validation-and-Business-Logic.md), [authentication](https://github.com/OWASP/ASVS/blob/master/5.0/en/0x15-V6-Authentication.md): applicable category names.
- Official PyPI JSON release metadata for installed versions, linked in Standard Stack.

Research-plan selected Context7 for Django docs and websearch for ASVS. Context7 and ctx7 were unavailable, so official web pages were used; the Django 6.0 source-document URL returned 404, and the **installed source was opened instead**. No conclusion about API support was inferred from that failed lookup. `classify-confidence --provider websearch --verified` returned `MEDIUM`; both digests were cached with that tier. [VERIFIED: fresh research seam, tool discovery and lookup results]

## Metadata

| Area | Confidence | Reason |
|---|---|---|
| Standard stack | MEDIUM | Existing manifest plus live versions/PyPI release metadata; no new package selection |
| Architecture | MEDIUM | Both defects reproduced; exact source and settled issue agree |
| Pitfalls / validation | MEDIUM | Existing fixtures and cold SQL patterns read; new acceptance tests remain to be authored and run |

**Research date:** 2026-11-29. **Validity:** re-read the two entry points if the feature branch changes; external lookup cache follows the seam TTL. Historical Phase 06.52 passes are orientation only. [VERIFIED: .planning/STATE.md:43-53; fresh seam output]



## Plans to Review

#### .planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md

---
phase: 06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject
plan: "01"
type: execute
wave: 1
depends_on: []
files_modified:
  - src/crud_views_guardian/lib/views.py
  - tests/test1/test_guardian.py
autonomous: true
requirements: []
issue_acceptance: [AC1, AC2, AC3, AC6]
estimate:
  tokens: 24000
  raw_tokens: 24000
  tasks: 3
  confidence: low
must_haves:
  truths:
    - A stock Guardian create with parent provider none accepts the same saved row as concrete or proxy through the public checker and default hook; protected-parent grants retain configured content-type semantics.
    - A cold self-referential supplied parent reaches permission checks with its own PK and zero Folder SELECTs, including through super().
    - Child-only single-FK input still resolves its compatible parent; unsupported input and project-hook denials remain denied.
    - Actor admission, configured providers/content types, rendering-view identity and request-resolved same-row substitution remain effective.
  artifacts:
    - path: src/crud_views_guardian/lib/views.py
      provides: Concrete-compatible supplied-parent precedence in the existing resolver
      contains: _cv_guardian_create_parent
    - path: tests/test1/test_guardian.py
      provides: Real saved-row, cold self-FK, direct-hook and denial regressions
      contains: test_guardian_proxy_create_parent_parity
  key_links:
    - from: src/crud_views_guardian/lib/views.py
      to: src/crud_views/lib/ancestors.py
      via: cv_create_has_access passes the resolver result to the unchanged _immediate_parent_access
    - from: tests/test1/test_guardian.py
      to: src/crud_views/lib/link_access.py
      via: check_link_access calls a registered stock Guardian create with known_ancestors
---

<objective>
Correct Guardian parent interpretation for issue #418 AC1–AC3 while preserving D-40/D-41/D-46/D-49 and D-53/D-54.
Purpose: a compatible representation must describe the supplied row, even when it also fits the child role.
Output: the bounded resolver correction and real ORM regression coverage. Requirements are intentionally empty: ROADMAP assigns no global IDs; AC labels are local issue ordinals.
</objective>

<execution_context>
@/home/alex/.codex/gsd-core/workflows/execute-plan.md
@/home/alex/.codex/gsd-core/templates/summary.md
</execution_context>

<context>
@CLAUDE.md
@.planning/PROJECT.md
@.planning/ROADMAP.md
@.planning/STATE.md
@.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-CONTEXT.md
@.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-ISSUE-418.md
@.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-RESEARCH.md
@.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-PATTERNS.md
@superpowers/specs/2026-11-23-link-access-check-design.md
</context>

<assumption_delta_decision>
Primary noun: supplied parent row, identified by concrete-model compatibility. Decision: no-change. The detected fallback/custom terms do not reopen the approved identity model: compatible supplied parents take priority, and the child fallback applies only to child-only input. The correction belongs in the existing default resolver. No schema-push pattern applies to the isolated Python test table.
</assumption_delta_decision>

## Artifacts this phase produces

All paths below already exist; the named regression symbols are new deliverables, not existing references.

- `tests/test1/test_guardian.py`: `cv_proxy_create` fixture, containing registered stock `ProxyBookCreate`; `test_guardian_proxy_create_parent_parity` (task 1).
- Same file: `cv_folder_create` transactional fixture, its isolated `Folder` and `FolderProxy` model classes and registered `FolderCreate`/`DelegatingFolderCreate` classes; `test_guardian_supplied_folder_identity` (task 2). Only Folder has a temporary table; no production model, shared catalogue edit or migration.
- Same file: `test_guardian_proxy_create_child_fallback`, `test_guardian_proxy_create_override_denial`, `test_guardian_proxy_create_parent_grants`, and the fixture-local registered `DenyCreate` (task 3).
- Existing references reused unchanged: Publisher/PublisherProxy/Book, `_user`, `isolated_routes`, `_immediate_parent_access`, `guardian.conf.settings.GET_CONTENT_TYPE`, and `tests.test1.test_ancestor_guardian.PROXY_CT`/`proxy_content_type`. Local build callbacks remain inside their owning fixture rather than becoming shared helpers.

The tracer checks `git merge-base --is-ancestor 8abd1e8b927b867f39a684a57ead31e6a62350d9 HEAD` before editing. A phase worktree may use its own branch; the approved integration target remains `feature/link-access-check-design`. Do not switch branches or integrate as part of this plan.

<tasks>

<task type="tracer" tdd="true">
  <name>Task 1: Allow one saved proxy-declared parent through the real public and default paths</name>
  <precondition>The existing .nox/tests-3-12-django-6-0/bin/python executes with pytest and Django; PYTHONPATH=src:. resolves both packages into this checkout.</precondition>
  <reversibility rating="reversible">One local compatibility correction implements the already-approved #418 supplied-row contract.</reversibility>
  <files>src/crud_views_guardian/lib/views.py, tests/test1/test_guardian.py</files>
  <read_first>src/crud_views_guardian/lib/views.py: GuardianCreateViewPermissionRequired, its resolver and cv_create_has_access docstring; src/crud_views/lib/link_access.py: check_link_access; tests/test1/test_guardian.py: direct create helper cases; tests/test1/test_ancestor_authorization.py: isolated_routes and _user; tests/test1/app/models.py: PublisherProxy and Book; tests/test1/test_cancel_docs.py: test_guardian_create_hook_documents_same_viewset_or_none; tests/test1/test_ancestor_guardian.py: proxy_content_types and PROXY_CT.</read_first>
  <behavior>
    - With the parent declared as PublisherProxy and parent AncestorPolicy(provider="none"), an active persisted actor and the same saved Publisher row produce LinkAccess.ALLOWED for public calls and True for default-hook calls, for concrete and proxy representations.
    - The create hook is stock; no mocked permission result supplies the successful answer.
  </behavior>
  <action>Per CONTEXT's supplied-parent decision and AC1, add cv_proxy_create using isolated_routes, unique names, explicit ParentViewSet attribute="publisher", a GuardianViewSet parent with PublisherProxy and AncestorPolicy(provider="none"), and Book as child. Register stock ProxyBookCreate with a class-local cv_viewset, cv_key="create" and cv_path="create". Assert registry membership by identity before every public target call (C1). Let the fixture accept an optional indirect (provider, content-type resolver) pair for task 3, defaulting to none and the dotted import string "guardian.ctypes.get_default_content_type" (the existing DEFAULT_CT value in tests/test1/test_guardian_content_types.py), never a function object (C7). Set the test-local Guardian GET_CONTENT_TYPE before constructing ViewSets or reading permissions; restore it and clear ContentType cache at teardown. Create the actor and saved row through existing fixtures/_user. Add test_guardian_proxy_create_parent_parity parametrized by concrete/proxy representation and public/default-hook entry point, asserting each entry point's actual return contract. Run it before the correction and retain the real failing evidence. In _cv_guardian_create_parent, normalize the local declared parent model to its _meta.concrete_model so both existing supplied-object and resolved-candidate checks use public validation's predicate (D-54). Preserve the supplied instance and the existing declared-child predicate, M2M exclusion and ObjectDoesNotExist handling. Align three docstrings in this class: the class explanation, resolver, and cv_create_has_access parent_obj argument. Explain parent-first precedence, and child-only fallback for an instance of the create view's declared model. Retain every phrase asserted by test_guardian_create_hook_documents_same_viewset_or_none, including "own child of a single-foreign-key nesting" and "M2M own children remain ambiguous and deny"; qualify them in adjacent prose. No other production body, private renderer path, router, cache or configuration changes. Run the regression and docstring pin; do not fabricate RED if concurrent work already corrected the source.</action>
  <acceptance_criteria>All four saved-row parity combinations pass, with real pre-fix failure evidence when applicable. Targets are registered by identity. The production body diff is the resolver normalization only; the three adjacent docstrings agree and their existing pins pass unchanged. Neither permission nor state decisions are cached.</acceptance_criteria>
  <verify>
    <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_guardian.py::test_guardian_proxy_create_parent_parity -q</automated>
    <fails_when>Nonzero exit, missing collection, a denied concrete representation, or any of the four combinations missing. Serial execution is intentional for this tiny four-case tracer.</fails_when>
    <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_cancel_docs.py::test_guardian_create_hook_documents_same_viewset_or_none -q</automated>
    <fails_when>Nonzero exit, no test collected, or any retained hook-docstring phrase missing. This one prose assertion test runs serially.</fails_when>
  </verify>
  <done>AC1's real public/default path permits both representations with the one resolver correction committed.</done>
</task>

<task type="auto" tdd="true">
  <name>Task 2: Prove cold self-FK precedence and zero parent-row loading</name>
  <files>tests/test1/test_guardian.py</files>
  <read_first>tests/test1/test_delete_inspection.py: test_native_restrict_closure_and_cycles_use_real_rows; tests/test1/test_public_link_access.py: cold-row CaptureQueriesContext assertions; src/crud_views/lib/ancestors.py: _immediate_parent_access and _same_row; the fixture and test authored in task 1.</read_first>
  <behavior>
    - A Folder with a different containing-folder PK is itself the permission input when supplied as Folder or FolderProxy.
    - Each freshly reloaded input has an uncached parent relation before and after each measured public/default/delegating call; no SELECT/JOIN reads Folder's table.
    - Passing the containing folder explicitly checks that row instead.
  </behavior>
  <action>Implement AC2 with cv_folder_create under isolate_apps("tests.test1.app"), a nullable self-FK Folder.parent, FolderProxy(proxy=True), app_label="app", and one temporary table created/deleted in schema_editor with finally cleanup. Use transaction-enabled database tests for schema editing. Address C2: configure the parent GuardianViewSet(model=FolderProxy) with AncestorPolicy(provider="none") at construction, so the real public parent gate reaches the resolver without temporary-model permission rows. Use isolated_routes and a concrete Folder child ViewSet with explicit ParentViewSet attribute="parent". Address C1: both create classes declare their child cv_viewset locally; stock FolderCreate has cv_key="create" and cv_path="create", DelegatingFolderCreate has cv_key="delegating_create" and cv_path="delegating_create". All fixture cv_path values omit terminal slashes because get_path_view appends them (C6). The latter records arguments then calls real super().cv_create_has_access. Assert distinct keys/paths and exact registry identity before public calls. Build containing and supplied rows with distinct PKs. In test_guardian_supplied_folder_identity, parameterize concrete/proxy representation, stock/delegating target and public/direct invocation. Reload the supplied row outside capture before EVERY call; assert its parent relation is uncached before and after. Wrap the Guardian views module's imported _immediate_parent_access, forwarding to the real helper, and record every argument (including None), object identity/PK and rendering_view. Capture SQL only around the call. Public calls must check the supplied row twice, direct calls once; require every observed parent to be the supplied instance, never None or the containing row, with rendering_view None. Assert each result's enum/boolean contract and zero SELECT/JOIN references to Folder's db_table. Include an explicitly loaded containing-folder control. Do not monkeypatch the provider or its answer during measurement, warm the descriptor, or substitute a state spy for row evidence. Task 1 may already make these cases pass; record that honestly.</action>
  <acceptance_criteria>Provider none is configured before measurement and the real resolver is reached. Every registered representation/target/entry-point case observes the supplied instance at every real immediate-parent call, has zero Folder SELECTs and retains the cold relation cache. Delegating overrides call super(); explicit containing input works. Tables and registries clean up on failure.</acceptance_criteria>
  <verify>
    <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_guardian.py::test_guardian_supplied_folder_identity -n 6 -q</automated>
    <fails_when>Nonzero exit, no collected cases, containing-folder PK observed for supplied input, an unexpected helper call count, a warmed parent cache, or any Folder SELECT/JOIN.</fails_when>
  </verify>
  <done>AC2 demonstrates supplied-row identity and zero domain-row loading across both representations and the delegating override.</done>
</task>

<task type="auto" tdd="true">
  <name>Task 3: Preserve child fallback, independent denial and provider semantics</name>
  <files>tests/test1/test_guardian.py</files>
  <read_first>tests/test1/test_guardian.py: existing own-child, missing-parent and unrelated-input cases; tests/test1/test_guardian_parent_none.py: M2M/default-hook cases; tests/test1/test_public_link_access.py: test_public_guardian_create_admission; tests/test1/test_guardian_content_types.py; tests/test1/test_ancestor_guardian.py: proxy_content_types and test_configured_content_type_drives_the_ancestor_permission; tests/test1/test_ancestor_helpers.py: request-resolved parent identity coverage.</read_first>
  <behavior>
    - A saved Book supplied only as a child resolves its Publisher FK and passes the proxy-declared parent's compatibility test.
    - Under the default content type, wrong-row grants deny and right-row grants allow for concrete/proxy parent inputs and direct Book fallback; a proxy-distinguishing resolver retains its representation-dependent grant lookup.
    - A false project create override still denies after permitted declared gates without evaluating state.
    - Existing explicit parent/M2M, ambiguous child, missing relation, unrelated object, inactive actor, content-type and same-row substitution controls retain their results.
  </behavior>
  <action>Implement AC3 and retain D-40/D-46/D-49. Add test_guardian_proxy_create_child_fallback using cv_proxy_create's default provider-none setup and a saved Book reloaded with a cold publisher relation; invoke the default hook directly, observe its resolved concrete Publisher at the real helper, and compare with explicit parent input. Address C1: add DenyCreate beside ProxyBookCreate with class-local cv_viewset, cv_key="deny_create", cv_path="deny_create" and exact registry identity assertions. In test_guardian_proxy_create_override_denial reuse that active-actor/provider-none setup, wrap and forward the real parent gate, record gate then False override, require LinkAccess.DENIED_PERMISSION, rendering_view None and no state call. Address C3 in test_guardian_proxy_create_parent_grants using the fixture's indirect configuration before ViewSet creation. With provider guardian and GET_CONTENT_TYPE set to the dotted import string "guardian.ctypes.get_default_content_type" (or existing DEFAULT_CT), never a function object (C7), parameterize saved concrete and proxy parent inputs through public/default paths, plus saved Book input through the default hook only. Assert the parent change permission is app.change_publisher; grant it on a different Publisher and require denial, then grant it on the intended Publisher and require ALLOWED/True. Reload User after every grant mutation and before independent calls. With the existing tests.test1.test_ancestor_guardian.PROXY_CT resolver, assert the declared parent permission is app.change_publisherproxy; grant that permission on a PublisherProxy representation of the intended row. The proxy input allows through public/default calls; the concrete input denies through both, and direct Book fallback denies because its FK resolves concrete Publisher. Wrong-row proxy grants deny all these inputs. This pins existing provider semantics, not broader parity: preserve the supplied instance, do not cast/refetch it or change production providers/content-type configuration. Retain existing explicit M2M/ambiguous child, missing/unrelated, actor, content-type and request-resolved rendering-view tests unchanged. Surface evidence if a failure requires work outside the one resolver body.</action>
  <acceptance_criteria>Proxy-declared single-FK fallback and both protected-parent representations allow with the correct default-content-type grant; wrong-row grants deny. The proxy-specific resolver keeps its documented concrete/proxy distinction, and the false override is reached after passing gates and denies before state. Existing M2M/invalid-input/request/provider/rendering-view tests pass without weakened assertions or changed pins.</acceptance_criteria>
  <verify>
    <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_guardian.py tests/test1/test_guardian_parent_none.py tests/test1/test_guardian_child_link_visibility.py tests/test1/test_guardian_content_types.py tests/test1/test_ancestor_helpers.py -n 6 -q</automated>
    <fails_when>Nonzero exit, no tests collected, any missing new regression, changed denial/authorization expectation, or relaxed query assertion.</fails_when>
  </verify>
  <done>AC3 and the Guardian portion of AC6 pass with existing provider, ordering and request behavior intact.</done>
</task>

</tasks>

<threat_model>
ASVS L1; high findings block. No new network, session or storage boundary.

| Boundary | Description |
|---|---|
| Caller object → parent resolver → provider | Object representation must preserve the supplied authorization row. |
| Actor/declared gates → project hook | Overrides cannot bypass actor or parent admission, and may still deny. |

| Threat ID | Category | Component | Severity | Disposition | Mitigation Plan |
|---|---|---|---|---|---|
| T-06.53-01 | Elevation of privilege | _cv_guardian_create_parent | high | mitigate | Tasks 1–2 prefer compatible supplied rows and observe exact PK plus cold SQL for self-FK overlap. |
| T-06.53-02 | Elevation of privilege | cv_create_has_access and provider | high | mitigate | Task 3 proves wrong-row grant and false-hook denial; preserved actor/provider/content-type/request suites remain mandatory. |
| T-06.53-03 | Denial of service | Parent normalization | medium | mitigate | Task 2 asserts zero Folder domain reads without masking legitimate permission queries. |
| T-06.53-SC | Tampering | Package installation | high | accept | No dependency install or version change occurs; use the available verified runner. |
</threat_model>

## Review Dispositions Ledger

### Round 1 — 27df2752

### Review Feedback Addressed

| Concern | Severity | How Addressed |
|---------|----------|---------------|
| C1 — duplicate create registration and cross-plan target validity | MEDIUM | Tasks 1–3 define distinct class-local keys/paths and assert exact registry identity before public calls. |
| C2 — isolated Folder cannot reach the real resolver under implicit protection | HIGH | Task 2 constructs the parent with provider none; provider answers remain real during measurement, with all observed arguments checked. |
| C3 — protected-parent representation/content-type contract | MEDIUM | Task 3 covers concrete/proxy/default grants and direct Book fallback, then pins the existing proxy-specific resolver limit without casting or provider changes. |
| Fable/Gemini — adjacent docstrings and their unrun pin | MEDIUM | Task 1 aligns all three docstrings, retains asserted phrases and runs the exact test_cancel_docs.py node; plan 03 also runs that module. |
| Grok — override may be skipped before its denial | LOW | Task 3 reuses active actor/provider-none admission and records gate-before-override with no state call. |
| Fable — declared-child asymmetry should be explicit | LOW | Task 1 documentation names the create view's declared model; plan 03 carries that limit to the reference. |
| Grok — reviewed baseline/integration target precondition | LOW | Tracer checks baseline ancestry; phase worktrees are allowed, with the approved integration target retained. |

### Review Feedback Deferred

| Concern | Reason |
|---------|--------|
| Fable — add a proxy-declared explicit M2M parent matrix | Not added: the unchanged M2M controls and the same parent-first branch are already exercised. A further cross-product fixture is not needed for the six approved AC; no M2M behavior is dropped. |

### Round 2 — 3d76b983

### Review Feedback Addressed

| Concern | Severity | How Addressed |
|---------|----------|---------------|
| C6 — fixture paths include terminal slashes | LOW | Tasks 1–3 use create, delegating_create and deny_create without terminal slashes; distinct keys/paths and identity assertions remain intact. E201 rejects terminal slashes and get_path_view appends them. |
| C7 — default content-type setting may be interpreted as a callable | LOW | Tasks 1 and 3 require the dotted import string "guardian.ctypes.get_default_content_type", matching existing DEFAULT_CT. The configured GET_CONTENT_TYPE consumes a string; default grant parity and existing PROXY_CT distinctions remain unchanged. |

### Review Feedback Deferred

| Concern | Reason |
|---------|--------|
| Gemini — add two migration prose-pin tests to plan 03 read_first | No scope expansion: plan 03 already preserves existing assertions and runs the full test_link_access_docs.py module immediately. This covers test_link_access_migration_bounds_create_overrides_and_parent_only_cancel and test_nested_guardian_create_migration_section_is_rewritten; the review snapshot already classifies this as navigation advice. |

<verification>
Commands run from checkout root with local source and recorder disabled. Existing source/test paths were confirmed by git ls-files at a98d1e3f; runtime directories are tools, never source analogs. The final affected, authorization/cost and full multicore runs belong to plan 03 after both implementation plans. Do not change goldens, matrix cells, historical receipts or query pins to absorb failures.
</verification>

<success_criteria>
AC1–AC3 are executable and passing; only the existing resolver changes in production. A supplied parent never follows its relation, child-only fallback remains bounded, and request authorization stays authoritative.
</success_criteria>

<output>
Create `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-SUMMARY.md` with new node IDs, actual RED/GREEN evidence, verification results and limitations. Do not claim the final full-suite gate before plan 03 runs it.
</output>


#### .planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md

---
phase: 06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject
plan: "02"
type: execute
wave: 1
depends_on: []
files_modified:
  - src/crud_views/lib/link_access.py
  - tests/test1/test_public_link_access.py
autonomous: true
requirements: []
issue_acceptance: [AC4, AC6]
estimate:
  tokens: 16000
  raw_tokens: 16000
  tasks: 2
  confidence: low
must_haves:
  truths:
    - An unregistered subclass inheriting its ViewSet/key raises the prefixed configuration error before delegation, permission or state.
    - Registered base classes, explicitly registered subclasses and custom-key classes qualify by exact identity.
    - The registered card returned by the existing list-to-card alias remains a valid public target.
    - The public signature, enum, compatible object validation and private package-consumer path retain their contracts.
  artifacts:
    - path: src/crud_views/lib/link_access.py
      provides: Inline exact target membership validation in check_link_access
      contains: get_all_views
    - path: tests/test1/test_public_link_access.py
      provides: Exact identity, validation ordering and routing alias regressions
      contains: test_public_unregistered_target_before_hooks
  key_links:
    - from: src/crud_views/lib/link_access.py
      to: src/crud_views/lib/viewset/__init__.py
      via: check_link_access inspects get_all_views().values() by class identity
    - from: tests/test1/test_public_link_access.py
      to: src/crud_views/lib/view/meta.py
      via: Unregistered inherited attributes differ from metaclass registration with declared cv_viewset
---

<objective>
Deliver issue #418 AC4: public link decisions describe an actual registered destination. Extend D-53/D-54 input validation at the existing public boundary while retaining P52-01–P52-08. Requirements are empty because no global IDs are assigned; AC4/AC6 are local issue criteria.
</objective>

<execution_context>
@/home/alex/.codex/gsd-core/workflows/execute-plan.md
@/home/alex/.codex/gsd-core/templates/summary.md
</execution_context>

<context>
@CLAUDE.md
@.planning/PROJECT.md
@.planning/ROADMAP.md
@.planning/STATE.md
@.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-CONTEXT.md
@.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-ISSUE-418.md
@.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-RESEARCH.md
@.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-PATTERNS.md
@.planning/phases/06.52-publish-check-link-access-as-the-documented-way-to-decide-a/06.52-CONTEXT.md
@superpowers/specs/2026-11-23-link-access-check-design.md
</context>

<assumption_delta_decision>
Primary noun: exact registered destination class. Decision: no-change. Custom keys do not introduce another identity system; identity among this ViewSet's existing registry values is authoritative independently of cv_key. The approved issue settles this boundary, so no new decision checkpoint is needed.
</assumption_delta_decision>

## Artifacts this phase produces

Only the two existing files in files_modified change. New symbols in `tests/test1/test_public_link_access.py`:

- `registered_public_targets` fixture, with local `RegisteredList`, `UnregisteredList`, `ExplicitList`, `CustomList`, and `RegisteredCard` classes isolated by existing `isolated_routes` (tasks 1–2).
- `test_public_unregistered_target_before_hooks` and `test_public_registered_base_target` (task 1).
- `test_public_registered_subclass_and_custom_key` and `test_public_registered_card_alias` (task 2).

Existing references reused unchanged: `_watch_authorization`, `public_actor`, `ViewSet.get_all_views`, `register_view_class`, `get_view_class`, and `CrudViewMetaClass`. No new registry helper or production file.

<tasks>

<task type="tracer" tdd="true">
  <name>Task 1: Reject the inherited unregistered destination before the link engine</name>
  <precondition>The existing .nox/tests-3-12-django-6-0/bin/python executes with pytest and PYTHONPATH=src:. imports checkout source.</precondition>
  <reversibility rating="one-way">The public validation contract changes; the exact registered-class requirement was already approved in #418 and CONTEXT, so no new checkpoint applies.</reversibility>
  <files>src/crud_views/lib/link_access.py, tests/test1/test_public_link_access.py</files>
  <read_first>src/crud_views/lib/link_access.py: check_link_access and private engine; src/crud_views/lib/viewset/__init__.py: get_all_views/register_view_class; src/crud_views/lib/view/meta.py: CrudViewMetaClass.__new__; tests/test1/test_public_link_access.py: _watch_authorization and public_actor; tests/test1/test_ancestor_authorization.py: isolated_routes.</read_first>
  <behavior>
    - A registered base list target returns ALLOWED through the actual public/private engine.
    - A subclass inheriting cv_viewset/cv_key without declaring or explicitly registering itself raises ImproperlyConfigured before every watched delegation/permission/state method for ordinary, anonymous and superuser actors.
    - Existing non-class and missing-ViewSet errors retain priority; an unregistered class is rejected before container/object validation and delegation.
  </behavior>
  <action>Per CONTEXT's exact-registered-target decision and AC4, build registered_public_targets with isolated_routes, a top-level Publisher ViewSet and RegisteredList using plain ListView with class-local cv_viewset, cv_key="list" and cv_path="". Its stock permission/state permit a real ALLOWED control with an active persisted actor. Derive UnregisteredList without a class-local cv_viewset and give it the differing state hook from the issue. Address C1: before patching or calling, assert its inherited ViewSet/key, RegisteredList's exact registry identity, and UnregisteredList's absence by identity. Add test_public_registered_base_target using the real engine and test_public_unregistered_target_before_hooks using _watch_authorization and public_actor. Match the complete proposed registration-error sentence, not just its common prefix, and include malformed known_ancestors to pin placement after class/ViewSet presence. Run the failing rejection test; its RED evidence is the missing configuration error, because the watcher deliberately replaces delegation/hooks. Do not require the watched call to reproduce DENIED_STATE. Add one inline predicate that returns true only when any registered value is the identical target (use the is operator for each value in viewset.get_all_views().values()); do not use dict-values containment/equality, cv_key or _registered_key. Place it directly after current class/missing-ViewSet checks and raise ImproperlyConfigured with "check_link_access requires a target registered with its own ViewSet." Clarify the public docstring while distinguishing object-parent membership, which remains unchecked. Preserve private functions/constants, public signature/enum and subsequent validation/delegation; record actual RED/GREEN evidence.</action>
  <acceptance_criteria>Unregistered inherited targets fail with the exact registration error and all watched calls uncalled for every actor; identity preconditions rule out the missing-ViewSet error. The registered plain-list base uses the actual engine. Class/missing-ViewSet validation remains first. Only check_link_access and its docstring change in production.</acceptance_criteria>
  <verify>
    <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_public_link_access.py::test_public_unregistered_target_before_hooks tests/test1/test_public_link_access.py::test_public_registered_base_target -q</automated>
    <fails_when>Nonzero exit, no collection, missing actor/error-order cases, an unregistered allowed/denied result instead of an error, or any watched delegation/hook call. This tiny metadata-only selection runs serially to avoid worker startup overhead.</fails_when>
  </verify>
  <done>The registered-base path works and inherited unregistered targets stop before authorization with the approved configuration error.</done>
</task>

<task type="auto" tdd="true">
  <name>Task 2: Preserve explicit subclasses, custom registry keys and the card alias</name>
  <files>tests/test1/test_public_link_access.py</files>
  <read_first>tests/test1/test_public_link_access.py: task-1 fixture, existing signature/validation/compatible-object cases; src/crud_views/lib/viewset/__init__.py: register_view_class and get_view_class; src/crud_views/lib/view/meta.py: declared-attribute registration.</read_first>
  <behavior>
    - ExplicitList declares its ViewSet and a fresh key, registers normally and is accepted.
    - CustomList inherits the base cv_key but is explicitly registered under a distinct custom key and is accepted without changing that cv_key.
    - A separate card-only ViewSet resolves get_view_class("list") to RegisteredCard, whose identity is accepted by the public checker.
  </behavior>
  <action>Address C1 by expanding registered_public_targets precisely. ExplicitList subclasses RegisteredList, declares cv_viewset locally and uses cv_key="explicit_list", cv_path="explicit". CustomList subclasses RegisteredList, inherits cv_viewset/cv_key without either attribute in its class body, declares only cv_path="custom", and registers solely through register_view_class("custom_list", CustomList). Assert it is absent before that explicit call and present by identity afterwards, still with cv_key="list" and a different registration key; do not auto-register it or overwrite RegisteredList. RegisteredCard uses plain CardListView with class-local cv_viewset on a separate card-only ViewSet. Keep all setup in isolated_routes. Add test_public_registered_subclass_and_custom_key and test_public_registered_card_alias. Assert identity membership for each accepted class, distinct routed paths with cv_path values omitting terminal slashes (C6), and that get_view_class("list") is the registered card class. Use an active persisted actor and the real public/private engine; wrap and forward permission/state hooks if observing them, so acceptance is not a mocked answer. Preserve P52-01–P52-08 and D-53/D-54 by running the full public module and unchanged private/consumer modules below. No registry/metaclass/router edit or public-wrapper migration of package consumers. Report already-passing expansion coverage honestly.</action>
  <acceptance_criteria>Registered base/subclass/custom-key/card targets pass real evaluation; unique paths, identity preconditions, manual-only custom registration and unchanged inherited cv_key are asserted. All public signature, enum, unsaved-compatible inputs and private/consumer cases pass unchanged.</acceptance_criteria>
  <verify>
    <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_public_link_access.py -n 6 -q</automated>
    <fails_when>Nonzero exit, no tests collected, missing new named regressions, rejected registered/custom-key targets, or any pre-existing public-contract failure.</fails_when>
    <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_link_access.py tests/test1/test_link_consumers.py -n 6 -q</automated>
    <fails_when>Nonzero exit, no tests collected, or changed private/consumer expectations.</fails_when>
  </verify>
  <done>All AC4 forms are executable and passing; public validation strengthens destination identity while private consumers and routing remain unchanged.</done>
</task>

</tasks>

<threat_model>
ASVS L1; high findings block.

| Boundary | Description |
|---|---|
| Caller target → registered destination | Inherited Python attributes cannot represent a destination the registry does not serve. |
| Validation → authorization/state | Configuration errors precede delegated hooks for every actor. |

| Threat ID | Category | Component | Severity | Disposition | Mitigation Plan |
|---|---|---|---|---|---|
| T-06.53-04 | Tampering | check_link_access target | high | mitigate | Task 1 requires exact registry value identity and tests inherited unregistered classes before all hooks. |
| T-06.53-05 | Elevation of privilege | Permission/state dispatch | high | mitigate | Tasks 1–2 prove the real registered class executes; private/consumer contracts remain intact. |
| T-06.53-SC | Tampering | Package installation | high | accept | No dependency install or version change; use existing runtime. |
</threat_model>

## Review Dispositions Ledger

### Round 1 — 27df2752

### Review Feedback Addressed

| Concern | Severity | How Addressed |
|---------|----------|---------------|
| C1 — duplicate keys/paths and unintended CustomList auto-registration | MEDIUM | Task 2 names unique keys/paths; CustomList inherits both attributes and is registered only by the custom-key call, with before/after identity assertions. |
| Fable — rejection could match the wrong ViewSet error | LOW | Task 1 pins the full registration error and inherited-ViewSet/membership preconditions. |
| Grok — positive controls could deny on permission or actor | LOW | Tasks 1–2 use plain ListView/CardListView, an active persisted actor and real forwarded evaluation. |
| Gemini — values containment may use equality | LOW | Task 1 explicitly requires any value to match with is, prohibiting containment/equality. |
| Gemini — watcher masks the differing state hook in RED | LOW | Task 1 identifies the missing error as RED evidence; the watcher proves zero delegation/hooks in GREEN. |

### Review Feedback Deferred

| Concern | Reason |
|---------|--------|
| Fable — add a class registered elsewhere but absent from its own ViewSet | Not added: current AC4 rejection and identity preconditions exercise the own-ViewSet boundary with the prescribed implementation. An artificial inconsistent-registry fixture adds no required capability; the production guard must still inspect the target's own ViewSet only. |
| Gemini — inline an exact implementation expression | Not adopted as a code excerpt: task 1 specifies any/is/values and excluded equality forms deterministically while keeping action text directive prose. |

### Round 2 — 3d76b983

### Review Feedback Addressed

| Concern | Severity | How Addressed |
|---------|----------|---------------|
| C6 — explicit/custom fixture paths include terminal slashes | LOW | Task 2 uses cv_path="explicit" and cv_path="custom", preserving distinct routed paths, custom-key independence and registry identity requirements. |

### Review Feedback Deferred

| Concern | Reason |
|---------|--------|
| None | C6 is addressed; no new deferral affects this plan. |

<verification>
All commands run from checkout root with PYTHONPATH=src:. and recorder disabled. Broad public and private/consumer commands are inherited verbatim from prior successful plans. Source/test paths were confirmed with git ls-files at a98d1e3f. Plan 01 owns separate files and may execute concurrently; no SUMMARY from it is needed. Plan 03 performs combined final validation after both finish.
</verification>

<success_criteria>
AC4 passes without registry, routing, private engine or request-authorization changes. Configuration errors remain errors and no permission/state decision is stored.
</success_criteria>

<output>
Create `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-SUMMARY.md` with named regression coverage, actual RED/GREEN evidence and preserved public/private contracts.
</output>


#### .planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md

---
phase: 06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject
plan: "03"
type: execute
wave: 2
depends_on: ["06.53-01", "06.53-02"]
files_modified:
  - docs/reference/guardian.md
  - docs/reference/link_access.md
  - docs/migrating-1.0.md
  - CHANGELOG.md
  - tests/test1/test_link_access_docs.py
  - .planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-VALIDATION.md
autonomous: true
requirements: []
issue_acceptance: [AC5, AC6]
estimate:
  tokens: 21000
  raw_tokens: 21000
  tasks: 2
  confidence: low
must_haves:
  truths:
    - Readers can distinguish supplied-parent precedence from child-only FK fallback and explicitly pass folder.parent for the containing row.
    - Readers know public targets require exact registry identity, while explicit subclasses/custom keys and list-to-card alias remain supported.
    - References, pre-1.0 migration guidance and both unreleased correction notes agree without implying request authorization or zero permission-query cost.
    - New regressions, affected suites, preserved request/query contracts, full multicore suite and strict documentation build pass on the final source.
  artifacts:
    - path: docs/reference/guardian.md
      provides: Correct parent-first create input contract
      contains: folder.parent
    - path: docs/reference/link_access.md
      provides: Exact registered-target validation contract
      contains: check_link_access
    - path: docs/migrating-1.0.md
      provides: Adjacent overlap and target-registration migration advice
      contains: folder.parent
    - path: CHANGELOG.md
      provides: Both issue 418 corrections under Unreleased
      contains: "#418"
    - path: tests/test1/test_link_access_docs.py
      provides: Regression assertions for issue 418 documentation
      contains: test_issue418_reference_contract
  key_links:
    - from: docs/reference/guardian.md
      to: docs/migrating-1.0.md
      via: Existing nested Guardian create/link-access migration anchors
    - from: docs/reference/link_access.md
      to: src/crud_views/lib/link_access.py
      via: Caller inputs describe exact membership before hooks
    - from: tests/test1/test_link_access_docs.py
      to: docs/reference/guardian.md
      via: Existing section/flat helpers assert the published input contract
---

<objective>
Publish both approved corrections and finish issue #418 AC5–AC6 with fresh executable evidence. Preserve the established link/request distinction and all unaffected contracts. requirements: [] is intentional: no global requirement ID was assigned to this phase.
</objective>

<execution_context>
@/home/alex/.codex/gsd-core/workflows/execute-plan.md
@/home/alex/.codex/gsd-core/templates/summary.md
</execution_context>

<context>
@CLAUDE.md
@.planning/PROJECT.md
@.planning/ROADMAP.md
@.planning/STATE.md
@.planning/REQUIREMENTS.md
@.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-CONTEXT.md
@.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-ISSUE-418.md
@.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-RESEARCH.md
@.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-PATTERNS.md
@.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-VALIDATION.md
@.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-SUMMARY.md
@.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-SUMMARY.md
</context>

## Artifacts this phase produces

The six files in files_modified already exist: five product/docs-test files and the phase validation record. New symbols are `test_issue418_reference_contract` (task 1) and `test_issue418_migration_and_release` (task 2), both in `tests/test1/test_link_access_docs.py`. Reuse `_flat`, `_section`, existing path constants and executable examples; introduce no new parser, fixture framework, production symbol or source path. Existing tests/source are inputs; `.nox` and `.venv` are verification tools only. The plan SUMMARY and VALIDATION.md record actual command results, not generated baselines or certification of unrun environments.

<tasks>

<task type="tracer">
  <name>Task 1: Publish the corrected public and Guardian reference contracts with executable checks</name>
  <files>docs/reference/guardian.md, docs/reference/link_access.md, tests/test1/test_link_access_docs.py</files>
  <read_first>docs/reference/guardian.md: Create button visibility, Known ancestry, What the create access helpers accept; docs/reference/link_access.md: Caller inputs and validation, Evaluation and errors, Limits and custom callers; docs/development/stability.md: Link access inventory; tests/test1/test_link_access_docs.py: test_public_reference_contract, test_public_checker_migration_pointers and section/example tests; completed plan 01/02 summaries and their two corrected entry points.</read_first>
  <action>Implement AC5 from CONTEXT's documentation decision. In the Guardian input table and adjacent prose, describe concrete-model-compatible supplied parents first, including proxy-declared parents, preserving the supplied instance. Restrict FK convenience to an instance of the create view's declared model fitting solely as a child; apply concrete compatibility to its resolved parent. Use Folder with a different containing row: supplying folder checks folder, while callers intending the containing row pass folder.parent. Address C3: compatibility does not normalize permission content types. With default Guardian content types, concrete/proxy representations share the parent grant namespace; a resolver distinguishing proxy and concrete still looks up grants using the supplied representation. Describe the plan-01 pin: under a proxy-declared parent with a proxy-specific grant, the proxy input allows, concrete input and Book's concrete FK result deny. Advise callers to supply the declared parent representation for that configuration; do not promise casting or broaden providers. Retain explicit M2M parent acceptance, ambiguous M2M child/missing/unrelated denial, actor/declared gates before hooks, false overrides, bounded direct hooks, same-row request substitution and rendering-view differences (D-40/D-41/D-46/D-49/D-53). Distinguish zero ancestor-row lookups from permission-query cost. In the public caller section require exact identity among its own ViewSet registry values; inheritance alone fails, explicit/custom-key registration qualifies independently of cv_key, and the list-to-card alias remains valid. Add registration to the class/ViewSet/container requirements sentence while retaining all six mismatch items. State the prefixed configuration error precedes hooks after class/missing-ViewSet checks. Address C5 by retaining test_public_reference_contract's flattened phrases "target must be a view class", "target without a ViewSet" and "view instances and other non-class inputs"; add adjacent clarification. Keep the paragraph beginning "Each button follows its actual target." intact for test_public_checker_migration_pointers, plus P52-01–P52-08, the enum/signature and three executable fences. Add test_issue418_reference_contract using existing section helpers to pin the new parent/registry semantics and content-type limit. The stability inventory already links validation cases to this reference and needs no edit. Preserve existing assertions; any genuine #418 contradiction must be recorded before changing a pin.</action>
  <acceptance_criteria>References match the corrected resolver and exact registry boundary; supplied-row compatibility is distinct from configured grant lookup and child-parent membership. Folder advice, declared-child limit and the concrete/proxy content-type pin are explicit. Existing phrase, paragraph and executable-example checks pass unchanged.</acceptance_criteria>
  <verify>
    <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_link_access_docs.py -n 6 -q</automated>
    <fails_when>Nonzero exit, no tests collected, missing issue418 reference assertions, or an existing documented-example/retained-contract failure.</fails_when>
  </verify>
  <done>The public and Guardian references accurately describe both corrections, with automated documentation/example evidence.</done>
</task>

<task type="auto">
  <name>Task 2: Publish migration and release advice, then verify the complete corrected source</name>
  <precondition>The existing .venv/bin/mkdocs executes; the available pytest runtime imports checkout source with the declared source-mode prefix.</precondition>
  <files>docs/migrating-1.0.md, CHANGELOG.md, tests/test1/test_link_access_docs.py, .planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-VALIDATION.md</files>
  <read_first>docs/migrating-1.0.md: Link access hooks/Nested Guardian create controls (own-child descriptions near lines 117 and 156), Nested Guardian create access (input bullets and provider-none paragraph near lines 2083 and 2113); CHANGELOG.md: Unreleased Link access hooks, Nested Guardian create access helpers, Fixed and Public link access Added entry; tests/test1/test_link_access_docs.py: test_public_checker_added_entry, test_link_access_breaking_entry_names_both_hooks_and_links_the_migration_anchor and test_public_checker_migration_pointers; tests/test1/test_cancel_docs.py: hook-docstring pins; phase VALIDATION.md and plan 01/02 summaries.</read_first>
  <action>Finish AC5 and address C4/C5. Qualify every own-child description in both migrating-1.0 sections named in read_first with concrete-compatible parent priority and child-only FK fallback, including the later provider-none paragraph. Put the Folder overlap and explicit folder.parent advice beside the pre-1.0 hook guidance and cross-link the later section. Explain exact registered targets and custom-key independence while retaining bounded direct-hook limits. Keep the paragraph-sliced migration anchors "6. Review a custom" and "Custom `ContextButton.get_context` output" intact with their required complete/custom-permission/bounded terms and reference links; add new prose outside those paragraphs. Put both #418 correction notes in the existing Unreleased Fixed section. Qualify own-child wording in both existing Breaking bullets, Link access hooks and Nested Guardian create access helpers, without expanding those historical entries into the public-checker release note. Preserve test_public_checker_added_entry unchanged: the Breaking subsection contains no public function identifier, and the stage-3c issue citation occurs exactly once across Unreleased. Keep the existing Public link access Added entry intact and retain all 16 pinned Link access hooks substrings plus its migration anchor. Add test_issue418_migration_and_release asserting both Fixed corrections, overlap guidance in both migration sections and parent-first qualifications in both older helper passages; use the existing section helpers. Perform an executor text review against the approved issue; this requires no approval checkpoint. Run the gates below in order: documentation contracts, affected behavior including cancel-docstring pins, preservation, full six-worker suite, strict MkDocs. Execute R through the shell so its existing globs expand; an unmatched glob or absent expected module is a failure. Record command, exit, counts, elapsed time and revision in SUMMARY; update only actual evidence/statuses in VALIDATION.md. Preserve all request expectations, goldens, matrix cells, historical receipts and query pins. Repair owned docs/tests on failure; send source/test defects with command, node and cause to plan 01 or 02's owner, who retains ownership. Do not regenerate baselines or work on the excluded receipt issue. Re-run affected gates after repairs and ensure the final full run covers final product source. Report unrun matrix/distribution/recorder/downstream lanes honestly; no installation or shipping action belongs here.</action>
  <acceptance_criteria>Both #418 notes are under Fixed; existing test_public_checker_added_entry still proves check_link_access absent from Breaking and exactly one #414 in Unreleased. All 16 retained Link access hooks phrases, reference phrases and paragraph-sliced pointers remain asserted. Both migration sections and both older own-child helper passages agree. All AC1–AC6 nodes collect; affected/preservation/full six-worker/strict-doc gates pass without weaker baselines, and VALIDATION.md records only actual results.</acceptance_criteria>
  <verify>
    <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_link_access_docs.py -n 6 -q</automated>
    <fails_when>Nonzero exit, no collected tests, missing migration/release assertions, or disagreement between retained reference and release guidance.</fails_when>
    <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_public_link_access.py tests/test1/test_guardian.py tests/test1/test_guardian_parent_none.py tests/test1/test_guardian_child_link_visibility.py tests/test1/test_guardian_content_types.py tests/test1/test_link_access.py tests/test1/test_link_consumers.py tests/test1/test_link_access_docs.py tests/test1/test_cancel_docs.py -n 6 -q</automated>
    <fails_when>Nonzero exit, no collected tests, missing any new acceptance node, or changed existing public/Guardian/consumer expectations.</fails_when>
    <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_authorization_matrix.py tests/test1/test_guardian_inactive.py tests/test1/test_ancestor_*.py tests/test1/test_access_trace*.py tests/test1/test_link_access_matrix.py tests/test1/test_link_consumer_costs.py tests/test1/test_guardian_checker_costs.py tests/test1/test_navbar_costs.py -n 6 -q</automated>
    <fails_when>Nonzero exit, no tests collected, any request/trace/matrix regression, or a changed query-cost expectation or historical receipt.</fails_when>
    <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests -n 6 -q</automated>
    <fails_when>Nonzero exit, collection error, any failure, or verification against installed rather than checkout source. This required full-suite gate may exceed 60 seconds; retain progress updates while it runs.</fails_when>
    <automated>.venv/bin/mkdocs build --strict</automated>
    <fails_when>Nonzero exit or strict-build warning/error, including broken reference or migration links.</fails_when>
  </verify>
  <done>AC5 and AC6 pass with fresh evidence, complete local acceptance coverage and explicit limits.</done>
</task>

</tasks>

<threat_model>
ASVS L1; high findings block.

| Boundary | Description |
|---|---|
| Documentation → caller usage | Parent overlap and registry identity must be described accurately without implying HTTP authority. |
| Corrected links → unchanged requests | Regression evidence must preserve authoritative request and query contracts. |

| Threat ID | Category | Component | Severity | Disposition | Mitigation Plan |
|---|---|---|---|---|---|
| T-06.53-06 | Information disclosure | Reference/migration guidance | medium | mitigate | Tasks 1–2 explain exact parent row, caller action, registration and independent request authorization. |
| T-06.53-07 | Elevation of privilege | Preserved authorization boundaries | high | mitigate | Task 2 runs affected/request/trace/cost/full gates without weakening expected outcomes or pins. |
| T-06.53-SC | Tampering | Package installation | high | accept | No package installation or dependency change; existing tools suffice. |
</threat_model>

## Dependency and discovery record

| Plan/task | Needs | Produces | Checkpoint |
|---|---|---|---|
| 01/1 → 01/2 → 01/3 | Existing Guardian/public engine and isolated-test patterns | Saved-row parity, cold overlap, fallback and denial evidence | None |
| 02/1 → 02/2 | Existing registry and public engine | Exact target rejection and accepted registration/alias forms | None |
| 03/1 → 03/2 | Both implementation plans | Published contracts and combined final evidence | None |

Wave 1 plans 01/02 have zero file overlap. Wave 2 plan 03 owns documentation, its existing prose-test module and the phase validation record. No new external dependencies/services or user setup. Discovery is Level 0: current research, real Python source and established isolated-table/route patterns are sufficient. API-SURFACE.md is stale and was not used as absence evidence; the knowledge graph reports absent. Estimate calibration factor 1, sample_count 0, confidence low applies to all three plans. Runtime-only directories are not project artifacts.

The spec-less edge-case probe is **SKIPPED: no global phase requirement IDs**. Local AC1–AC6 remain the acceptance authority; no fallback predicate or fabricated requirement ID is introduced. SPEC/AI-SPEC/UI-SPEC are not required for these two backend corrections; UI gate block=false and hasFrontendEvidence=false. Assumption-delta's fallback/custom signals are resolved as no-change in plans 01/02. The approved corrections require no new product approval.

## Multi-Source Coverage Audit

CONTEXT contains named decision groups, not phase-local D-NN identifiers; the rows preserve those names. Cited D-NN/P52 identifiers in task actions are inherited constraints, not new decisions.

| Source | ID/section | Required outcome or constraint | Plan/tasks | Status |
|---|---|---|---|---|
| GOAL | ROADMAP 06.53 | Supplied compatible parent parity and registered public destinations | 01/1–3, 02/1–2 | COVERED |
| REQ | No global IDs assigned | Local issue AC1–AC6; preserve global golden baseline rule | 01 AC1–3; 02 AC4; 03 AC5–6 | COVERED |
| CONTEXT | Authority/carry-forward | Two entry points, maintainability, public enum/signature/unsaved compatibility; no abstractions/config/cache | 01/1, 02/1–2, 03/2 | COVERED |
| CONTEXT | Supplied-parent precedence | Concrete-compatible instance first, both parent checks, original row, direct/super/package agreement | 01/1–2 | COVERED |
| CONTEXT | Child fallback and denials | Child-only single FK, compatible candidate, explicit M2M accepted; ambiguous/missing/unrelated denied | 01/3 | COVERED |
| CONTEXT | Self-FK overlap/query cost | Supplied Folder PK, cold relation, zero Folder SELECTs, explicit containing row | 01/2, 03/1–2 | COVERED |
| CONTEXT | Ordering/provider/view preservation | Actor/ancestor/permission/state order, false override, configured content type, same-row rendering-view substitution, bounded direct hook | 01/3, 02/2, 03/2 | COVERED |
| CONTEXT | Exact registered targets | Identity among own registry values after class/ViewSet checks, prefixed error before hooks; custom key/subclass/card alias | 02/1–2 | COVERED |
| CONTEXT | Documentation and acceptance | Guardian/public references, adjacent migration, both corrections, full multicore and request/cost preservation | 03/1–2 | COVERED |
| CONTEXT | Delivery order | After 06.52, before feature branch merges to main/Phase 7; PR target feature/link-access-check-design | 03 success criteria/handoff | COVERED |
| RESEARCH | Responsibility map / no hand rolling | Existing public boundary, resolver, helper and test isolation; source paths only | 01/1–3, 02/1–2 | COVERED |
| RESEARCH | Fixture pitfalls | Real stock hook/provider none, persisted actors/rows, cold SQL and actual permission input, grants on correct row | 01/1–3 | COVERED |
| RESEARCH | Registration pitfalls | Avoid inherited-key membership and duplicate registration; real accepted controls | 02/1–2 | COVERED |
| RESEARCH | Documentation and validation architecture | Retained headings/examples; exact affected, authorization/cost, full and strict-doc gates | 03/1–2 | COVERED |
| RESEARCH | Security / environment | ASVS L1 bounded threats, no installs, available source runner, honest evidence scope | All threat models; 03/2 | COVERED |

Deferred receipt line-ending work, stage 4 breadcrumbs, unassigned milestone requirements and unrequested environment certification are exclusions, not missing phase scope. No source item is omitted.

## Review Dispositions Ledger

### Round 1 — 27df2752

### Review Feedback Addressed

| Concern | Severity | How Addressed |
|---------|----------|---------------|
| C3 — documentation over-promises representation parity | MEDIUM | Task 1 distinguishes parent compatibility from supplied-instance grant content types and pins the proxy-specific resolver limit from plan 01. |
| C4 — later migration and Unreleased helper passages remain unqualified | MEDIUM | Task 2 names both migration sections, the later provider-none paragraph and both old Breaking helper bullets for bounded parent-first qualifications. |
| C5 — Breaking absence, single stage-3c citation and retained prose pins | HIGH | Task 2 requires both correction notes under Fixed, keeps the Added entry and all existing assertions, and protects 16 hook phrases plus paragraph anchors. Task 1 preserves public-reference phrases. |
| Fable — hook-docstring failures arrive only in the full suite | MEDIUM | The affected lane now includes test_cancel_docs.py; plan 01 checks the exact docstring node earlier. |
| Fable — late failures need ownership routing | MEDIUM | Task 2 sends a reproducible defect to the originating plan owner and requires fresh affected/full evidence after repairs. |
| Fable — stability inventory disposition | LOW | Task 1 adds registration beside existing validation requirements; the inventory already links those cases, so its current text stays unchanged. |
| Fable — human-check tag and missing VALIDATION ownership | LOW | Executor self-review lives in task action; VALIDATION.md is in task/files_modified and receives actual evidence only. |
| Grok — preservation globs require shell expansion | LOW | Task 2 explicitly runs R through the shell and rejects missing glob matches. |

### Review Feedback Deferred

| Concern | Reason |
|---------|--------|
| Grok — pin the full registration error sentence in reference prose | Not adopted: public docs promise the prefix and validation behavior, while wording beyond that prefix is explicitly non-stable. Plan 02 tests the precise error; docs tests pin semantics and the established prefix. |
| Gemini — optionally extend the existing Public link access Added entry | Not needed: both corrections are delivered under Fixed, preserving the single existing stage-3c citation and Added entry contract. |

<verification>
Every automated task command has an adjacent observable failure condition. Existing source/test/documentation paths and glob matches were confirmed by git ls-files at a98d1e3f. New test symbols are listed above and in plans 01/02; they are created in the same tasks that first execute them, so no separate framework-install wave is required. The inherited documentation command is verbatim; the full/affected/preservation commands use the researched available runner. Do not label planning-time checks as implementation evidence.
</verification>

<success_criteria>
All six local issue criteria pass. The two reference pages, migration advice and both release notes agree. Only the two approved entry points change in production, private consumers/router/request gates and protected baselines remain intact, and final evidence uses multiple pytest workers. Handoff retains the approved delivery order: target feature/link-access-check-design, land both corrections before that feature branch merges to main and before Phase 7. Shipping/integration remains a later workflow.
</success_criteria>

<output>
Create `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-SUMMARY.md` mapping AC1–AC6 to actual evidence and reporting command results, source revision, preserved contracts and unrun lanes. Refresh the phase VALIDATION.md statuses from actual results only.
</output>


## Review Instructions
Verify against source. Every strength or concern needs a concrete repository-relative file:line citation and mechanism. Trace actual behavior. If repo access is unavailable, say so and downgrade unverified claims to open questions. For EACH plan give Summary, Strengths, Concerns (HIGH/MEDIUM/LOW or None), Suggestions and Risk Assessment. Include explicit C6/C7 closure verdicts; confirm C1–C5 remain closed or name a concrete regression. Future fixtures/tests are declared artifacts. Output concise markdown; distinguish new actionable concerns from incorporated advice. Read all three plans before cross-plan conclusions.

## Plan Coverage Manifest

Total plans in this review: 3

Plan ids (give each its own ##-level section, headed verbatim):
- 06.53-01
- 06.53-02
- 06.53-03
