---
phase: "06.56"
cycle: 1
reviewers: ["fable-review", "grok-review", "gemini-review"]
reviewed_at: "2026-12-01T13:58:39.923840+00:00"
reviewed_commit: "282045cab1c1db2c242bc4be6b46762418724fff"
plan_baseline_commit: "40ee6941"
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

> Note: grok-review and gemini-review share the OpenCode adapter; their consensus is cross-model, not cross-tool.

# Cross-AI Plan Review — Phase 06.56 — Cycle 1
<!-- gsd:plan-revision-conflicts:begin -->
## Plan-Revision Conflicts
<!-- gsd:plan-revision-conflicts:end -->


Review requires revision: **3 HIGH and 13 actionable MEDIUM/LOW findings** after deduplication and checking existing plan coverage. 3 of 3 configured external reviewers completed. The review baseline is `282045ca` (the `40ee6941` plan set plus decision-reference commit `282045ca`). No product tests ran during this review.

Raw reviewer output, lane/model results, per-plan coverage, and quoted source evidence are preserved in [the cycle evidence directory](.review-inputs/cycle1-gsd-review-UcQ6Gw/evidence-manifest.json). Reviewer text is preserved verbatim; the synthesis below determines current findings.

## Reviewer Completion

| Reviewer | Result | Plan coverage | Evidence class |
|---|---|---|---|

| fable-review | Completed | 7/7 | Source citations present |

| grok-review | Completed | 7/7 | Source citations present |

| gemini-review | Completed | 7/7 | Source citations present |


## Claude Review (fable-review)


# Cross-AI Plan Review — Phase 06.56

Reviewed read-only against the checkout at `282045ca`; no product tests were run and no files were modified. All findings come from reading source and targeted greps.

**Headline:** the plans are sound in design and respect the settled decisions, but the move's consumer inventory is incomplete. Three live test modules and two docs pages that pin the old ownership are owned by no plan, and would first fail in the terminal acceptance task (07.2).

## 06.56-01

**Summary.** One atomic relocation of the seven modules, four templates, two assets and the tag library into `crud_views_experimental`, with app-owned checks and defaults, plus an installed-wheel tracer and fresh-process lifecycle tests. The mechanism matches the source.

**Strengths**
- Moving the mapping and the check registration is sufficient for "core-only registers nothing": both live only in `src/crud_views/apps.py:11-30` and `:35-39`, and the registry already reads per-AppConfig declarations (`src/crud_views/lib/button_classes.py:212-221`).
- The task names the `_TOP_TEMPLATE` sentinel explicitly (`_render.py:15,97-98`), so a renamed default cannot silently drop the dropdown flattening.
- Keeping the tag-library load name means `examples/bootstrap5/project/templates/project/nav.html:2` needs no edit; only `base.html:37` and `crud_base.html:62` carry static paths. The plan's example file list is correct on this point.
- Navigation-only German messages have no remaining core consumer (grep for the five msgids outside the experimental paths is empty), so the catalogue transfer is clean.
- Origin assertions in the install script are needed for a real reason: the donor environment carries its own installed copy of the project (`.nox/tests-3-12-django-6-0/lib/python3.12/site-packages/crud_views*`, `django_crud_views-0.30.0.dist-info`).

**Concerns**
- **LOW — donor shadowing must be asserted for every project package.**
  - required_property: every loaded project package (all six top-level packages, not only the new one) resolves from the fresh `--target` directory.
  - evidence: the donor site-packages listed above contains stale `crud_views`, `crud_views_workflow`, `crud_views_guardian`, `crud_views_polymorphic` and `crud_views_object_detail`. The plan says "each package module", which covers it only if the fresh directory precedes the donor on `sys.path` and all six origins are checked. A wheel that dropped one package would otherwise fall back to the donor copy once the nox env is rebuilt.
  - fix hint: enumerate the six packages in the assertion and state fresh-first ordering in the task.
- **LOW — "API imported, app omitted" is untested.**
  - required_property: a project that imports `crud_views_experimental.navigation` but forgets `INSTALLED_APPS` gets a clear failure.
  - evidence: imports work without the app, and `_declaration_messages` calls `get_template` (`_integration.py:185-193`), so an attached view would report E004 while the global check is unregistered. The 01.2 cases cover omitted (no import) and enabled only.
  - fix hint: one extra subprocess case, and a sentence in the guide.
- **LOW — manifest wording is ambiguous.** 01.2 edits `check_navigation_dist.py` "only if needed" while 06.3 requires PO/MO members. `test_archive_manifest_matches_actual_package_files` (`tests/test1/test_experimental_navigation_inventory.py:261-266`) demands exact equality with a scanner that only sees `.py/.html/.js/.css`. It is already red between waves 1 and 5, but decide in one place whether PO/MO are manifest members.

**Suggestions**
- (LOW) Pass `--python sys.executable` to `uv pip install --target` so wheel tags are resolved against the donor interpreter.
- (LOW) Update the "five packages" comment at `scripts/check_dist.py:31` when adding the sixth.

**Risk Assessment: MEDIUM.** The design is correct, but this plan deliberately leaves the core suite red (ten test modules import `crud_views.experimental`) and depends on plan 02 for a complete consumer inventory, which is where the main gap is.

## 06.56-02

**Summary.** Migrates remaining test and provenance references. The listed files are right, but the list is not complete.

**Strengths**
- Correctly keeps declaration-before-settings subprocess cases separate from enabled cases (`tests/test1/test_experimental_navigation_registry.py:182-209` versus `:210-282`).
- Explicitly preserves the mutation tests in `test_alerts.py` (`:411-431`) and the ownership assertions in `test_button_classes.py` (`:167-171`, `:494-556`) while retargeting them.
- `tests/js/experimental-navigation.test.js` loads only through `loadScript("tree", "experimental_navigation")`, so leaving it out of the file list is correct; `load.js:11` and `runtime-contract.test.js:29,76` are the only JS path pins.

**Concerns**
- **HIGH — three live consumers of the moved ownership are owned by no plan.**
  - required_property: every tracked module that imports the old package, or pins `CrudViewsConfig` as owner of the experimental defaults, is assigned to a task with a focused check before the terminal gate.
  - evidence (none of these names appears in any of the seven PLAN files):
    - `examples/bootstrap5/project/test_navigation_logging.py:13` imports `crud_views.experimental.navigation` at module level. After 01 it fails at import, which is a collection error in the example suite.
    - `tests/test1/test_button_classes_templates.py:61-66` masks the allowed `btn btn-outline-secondary` literal only when `rel == "crud_views/apps.py"` and the class is `CrudViewsConfig`. After the move the same literal sits in `crud_views_experimental/apps.py`, which is not exempt, so the guard will presumably flag it (I did not read `_shipped_files`). The six bounded-allowance cases at `:129-167` then pin the wrong owner.
    - `tests/test1/test_theme_adoption_docs.py:39` compares the docs table with `CrudViewsConfig.crud_views_button_class_defaults`. Lines `:41-49` pin "160 effective default keys without workflow", "installed by `CrudViewsConfig`" and `experimental_navigation.md`; `:65` pins the same link in `settings.md`. The subprocess at `:427-452` configures only `crud_views` (plus workflow) and asserts 160/178 defaults and a resolvable `experimental-navigation-tree:toggle`. After the move that process yields 142/160 and an empty class.
  - consequence: the two core modules are never selected by any task command in waves 1–5, and the example module is unowned. They would surface in 07.2, whose file ownership is two planning documents. Two of them are also in `CRISPY_FLOOR_TESTS` in `noxfile.py`.
  - fix hint: add the three files to 02.1 and to its second verify command. For the literal guard, replace the `crud_views/apps.py` allowance with the new owner rather than adding a second one.
- **MEDIUM — the browser server migration is verified only by validator self-tests.**
  - required_property: path edits in the Python server are exercised before three more plans stack on the same harness.
  - evidence: 02.2 edits `tests/browser/experimental_navigation_server.py` (old import at `:55`, exact-match static marker with `assert template.count(marker) == 1` at `:196-197`, template names at `:240-243`). Its verify commands are `npm test` and `node --test tests/browser/experimental-navigation.test.cjs`, neither of which starts that server. The first real launch is 07.2.
  - fix hint: add the existing `--case smoke` run to 02.2; the runtimes are available per RESEARCH. This is not viable as-is, though: smoke asserts the old owner links, so see the next concern and the cross-plan note.
- **LOW — retained runner assertions go stale at wave 3.** The runner still asserts the three-link owner row (`tests/browser/experimental-navigation.cjs:311-312`); that is correct for wave 2 but unowned until 07.1.

**Suggestions**
- (LOW) State in 02.1 that the consumer list was produced by a repository grep for `crud_views.experimental`, `crud_views/experimental`, `CrudViewsConfig.crud_views_button_class_defaults` and `experimental_navigation.md`, and re-run it as an acceptance criterion with an allowlist for historical documents under `superpowers/` and before/after migration text.

**Risk Assessment: HIGH** until the three files are owned; LOW afterwards, since the work is mechanical.

## 06.56-03

**Summary.** Replaces the owner NavBar items, registers Preview/Workflow/History siblings, and builds a scoped, read-filtered Preview. The composition is consistent with existing code.

**Strengths**
- No NavBar change is needed for "no owner section selected on a question edit page": `src/crud_views/lib/navbar.py:118-119` selects owner-key items only when `section is None`.
- `cv_property_display = []` is valid: `CheckAttribute` rejects only a missing or `None` value (`src/crud_views/lib/check.py:79-81`) and `[]` passes the list check (`src/crud_views_object_detail/lib/mixins.py:79-88`).
- Subclassing `QuestionnaireAnswerDetailView` keeps the siblings in the Read family, exactly as the existing Review views do (`examples/bootstrap5/navigation_demo/views.py:93-98`).
- `known_ancestors=(page, owner)` matches the provider (`navigation.py:50,63`) and the checker's nearest-first contract (`src/crud_views/lib/link_access.py:127-144`).
- The plan keeps membership (scoped ORM plus request gate) separate from link eligibility, as `link_access.py:33-41` requires.

**Concerns**
- **LOW — plan 03 breaks example i18n tests it does not own, until wave 5.**
  - required_property: tests invalidated by a task are fixed or explicitly deferred with an owner.
  - evidence: `examples/bootstrap5/test_i18n.py:473` asserts the header links are `["Ansehen", "Bearbeiten", "Prüfen"]`. `:417-422` checks every PO occurrence line number against `navigation_demo/views.py`, so adding classes shifts all of them. The `"View"` entry at `:372` loses its source.
  - Plan 06.2 owns the file; plan 03's verify does not select it. This is acceptable if recorded; see the 06 concern on line numbers.
- **LOW — page-state denial hides readable questions.** "Omit denied page branches" also hides questions whose own check passes when only the page's `cv_action_enabled` denies. Permission denials already cascade through `_immediate_parent_access`. This is a conservative and defensible choice, but 03.2 should assert it deliberately rather than leave it implicit.

**Suggestions**
- (LOW) Assert the Preview projection adds exactly two SELECTs on a warm permission cache, mirroring `navigation_demo/tests.py:1113-1128`, so the cost claim cannot drift.

**Risk Assessment: LOW.**

## 06.56-04

**Summary.** Adds the Experimental catalogue group, changes the top section class to `active`, and moves the guide to `docs/experimental/`.

**Strengths**
- The catalogue tests that must change are all in the declared `examples/bootstrap5/project/tests.py` (`:636-673`, `:698-710`, `:887-925`, `:984-990`).
- The existing helpers accept either class (`project/tests.py:960-976`), and the template already withholds `aria-current="page"` from containing sections (`navbar.html:4,6,9`), so the accessibility distinction survives a class-only change.
- The plan correctly names the docs-table equality test that compares values (`tests/test1/test_experimental_navigation_docs.py:300-310`).

**Concerns**
- **MEDIUM — two reference pages that link to the deleted guide are not owned.**
  - required_property: every page linking `experimental_navigation.md` is updated in the task that deletes it.
  - evidence: `docs/reference/index.md:36` and `docs/reference/settings.md:22,35,47` link the file. `tests/test1/test_experimental_navigation_docs.py:341-346` iterates exactly `index.md, settings.md, buttons.md, theme.md, javascript.md`. Plan 04 lists only the last three, and no plan lists the first two.
  - consequence: 04.2's own verify command will force the edit, so it is caught in wave 3, but as an undeclared write during the parallel wave. If skipped, the strict build in 06.3 fails on broken links.
  - fix hint: add both files to 04.2. `docs/migrating-1.0.md:15,36` and `docs/development/stability.md:155` are correctly owned by plan 06.
- **MEDIUM — the documented default-count statements change meaning and their guard is unowned.**
  - required_property: published totals match what an installation actually has, with and without the new app.
  - evidence: `docs/reference/buttons.md:331-332` states "160 effective default keys without workflow / 178 with workflow", and the same section says the defaults are "installed by `CrudViewsConfig`". After the move a core-only install has 142 (160 with workflow). The phrases are pinned by the unlisted `test_theme_adoption_docs.py:41-46,388-391`.
  - fix hint: reword in 04.2 and co-own that test (see the HIGH concern under 06.56-02).
- **MEDIUM — the `link-section` slot is shared by more than the closed top-level toggle.**
  - required_property: P56-01 applies to the containing top-level menu and changes "only what is needed"; the effect on other consumers of the slot is either absent or a recorded, verified outcome.
  - evidence: the same slot styles top-level links (`navbar.html:4`), the dropdown toggle (`:6`), and dropdown entries and group spans (`:9`). `link-active` is already `active` (`apps.py:17`). After the change a dropdown entry that is only a containing section (for example the demo's list entry while a nested question is open) renders `dropdown-item active`, visually identical to the exact current page. Only ARIA and hidden text still differ. The 04.1 and 07.1 checks cover the closed toggle only.
  - fix hint: this does not reopen the decision and needs no new class key. Add one rendering assertion for a section dropdown entry in 04.1, and one open-dropdown observation plus the manual check in 07, so the maintainer accepts the entry appearance knowingly.
- **LOW — the reciprocal link cannot be followed live.** `DOCS_BASE` targets the `stable` Read the Docs build (`examples/bootstrap5/project/features.py:8`), which has no experimental page until release. The AC2 evidence should say the link is verified structurally.

**Suggestions**
- (LOW) Update the comment at `mkdocs.yml:3` to mention `docs/experimental/.pages`.

**Risk Assessment: MEDIUM.**

## 06.56-05

**Summary.** Two Help siblings on the nested ViewSets using the existing modal-capable object-detail target and one shared FAQ partial.

**Strengths**
- Modal and direct requests take the same path: the ancestor guard runs before template selection (`src/crud_views/lib/view/base.py:326-338`), and both nested ViewSets already cascade (`navigation_demo/views.py:33-44`). No bespoke lookup is needed.
- Help links carry no origin query, so nested URLs are exact: a non-form target has no cancel keys (`src/crud_views/lib/view/cancel.py:37-40`).
- Modal triggers come from the stock leaves (`templates/crud_views/tags/button/action.html:5`, `menu_item.html:5`), and focus returns to the opener (`static/crud_views/js/modal.js:79-88,121`).
- The NavBar is suppressed for modal requests (`navbar.py:213-214`), so the partial does no tree or owner work.
- The header via template code is auto-escaped before `mark_safe` (`base.py:586-600`), matching the hostile-label test plan.

**Concerns**
- **LOW — modal denial is not a visible in-modal state.**
  - required_property: tests for "denied modal request discloses nothing" assert the server response, not a modal rendering.
  - evidence: a non-OK modal fetch falls back to `location.assign(url)` (`modal.js:142-147`), and a login redirect is followed by `fetch` and its HTML would be injected. This is existing core behavior and out of scope; 05.2's assertions are correctly server-side. Mention it in the acceptance limits rather than fix it.
- **LOW — Help on its own direct page.** If `help` is added to the detail view's action list, the inherited list shows an active Help button on the Help page itself. That is harmless; assert it or exclude it deliberately.

**Suggestions**
- (LOW) Assert that the update views' `cv_modal` stays `False` as a regression line for "editing is not converted into a modal form".

**Risk Assessment: LOW.**

## 06.56-06

**Summary.** Migration and release guidance, German example strings, and the final inventory and archive guards.

**Strengths**
- Correctly preserves the exact two-call wiring that `test_package_session_requires_both_archive_guards` enforces (`tests/test1/test_experimental_navigation_inventory.py:236-249`) by not adding a third nox step.
- Uses polib for MO compilation, consistent with the environment (no `msgfmt` on PATH) and with the existing regeneration pattern.
- Runs the first strict docs build, which is the right place to catch residual links.

**Concerns**
- **MEDIUM — the example catalogue tests are line-exact, and the plan only speaks of "occurrence paths".**
  - required_property: after 06.2 every PO occurrence line number for `navigation_demo/views.py` and `crud_base.html` points at the line that contains the msgid.
  - evidence: `examples/bootstrap5/test_i18n.py:417-422` reads the source line for each occurrence. Plans 03 and 05 shift `views.py` substantially. The `"View"` and `"Edit"` owner labels disappear (`:372`; PO occurrences at `navigation_demo/views.py:52-53`).
  - fix hint: state that all existing navigation_demo occurrences are re-synced, and that the `View` expectation is removed or retargeted.
- **MEDIUM — the new library catalogue is not enrolled in the translation workflow.**
  - required_property: the documented extract/compile workflow includes every shipped catalogue, so the next extraction does not orphan the app's messages.
  - evidence: `docs/development/i18n.md:15-23` lists "the five packages that ship message catalogs" and `:79-81` says `settings_i18n.py` lists those five in `INSTALLED_APPS`. Neither file is in any plan. (I did not open `settings_i18n.py`; its role is taken from the guide.)
  - fix hint: add both to 06.1 or 06.2.
- **LOW — an unconditional "Breaking" entry for an unreleased API.**
  - evidence: the #423 entry is under `## Unreleased` (`CHANGELOG.md:3,736`) and 0.30.0 is the latest release (`:1119`), so no released consumer has the old paths. CONTEXT says "pair *any* new Breaking entry".
  - Amending the unreleased #423 entry and the existing adoption section (`docs/migrating-1.0.md:15-36`) would satisfy P56-03 with less noise. This is a maintainer call, not a defect.
- **LOW — app-count statements.** `CLAUDE.md:7-13`, `AGENTS.md` and the comment at `tests/test1/test_i18n.py:50` say five apps or packages. README is owned; these are not.

**Suggestions**
- (LOW) Update the "nine … detail/update/review routes" sentence in `docs/development/stability.md:395-396` for the new section and Help routes; the plan implies this but does not name it.

**Risk Assessment: MEDIUM.**

## 06.56-07

**Summary.** Extends the browser runner and validator with six scenarios, then runs the terminal acceptance once.

**Strengths**
- The validator additions are case-specific, which the current generic `witness: true` fixtures need (`tests/browser/experimental-navigation.test.cjs:98-101`).
- The cardinality pin is acknowledged (`test.cjs:20` asserts 25 mappings).
- The read-only login uses a real seeded account through the existing helper (`experimental-navigation.cjs:99-106`).
- The no-POST, unchanged-URL and focus-return assertions follow directly from `modal.js` fetching the partial without navigation.

**Concerns**
- **MEDIUM — the first real execution of the new and migrated browser scenarios happens in a task that does not own the runner.**
  - required_property: code written in a task is executed by that task's verification.
  - evidence: 07.1 verifies with `node --test …test.cjs` and `node --check` only; neither launches Chromium or the server. 07.2 runs `--case all` for the first time, yet owns only `06.56-ACCEPTANCE.md` and `06.56-VALIDATION.md` and is told to run broad checks once. A first-run Playwright failure in six new scenarios is likely, and would need edits outside its ownership.
  - fix hint: move the real `--case all` run (or at least the new cases) into 07.1's verify, and keep 07.2 as the recorded final pass.
- **LOW — quality gates differ from PROJECT.md.** 07.2 runs `ruff check` on a subset but not `ruff format --check`, and omits edited tests such as `tests/test1/test_alerts.py`, `test_button_classes.py` and `conftest.py`. The commit hook formats, so this is a completeness note.
- **LOW — `git diff --check 376c3635..HEAD`** inspects committed changes only; uncommitted acceptance edits are not covered.

**Suggestions**
- (LOW) Record explicitly that the installed-distribution nox `tests` session, the recorder-enabled run and `crispy_floor` were not executed. `crispy_floor` includes four files this phase edits.

**Risk Assessment: MEDIUM.**

## Cross-plan observations

- **Consumer inventory is the main gap.** A single grep finds every unowned item:

  | Unowned file | Pins | Suggested owner |
  |---|---|---|
  | `examples/bootstrap5/project/test_navigation_logging.py` | old import | 02.1 |
  | `tests/test1/test_button_classes_templates.py` | literal-class allowance for `crud_views/apps.py` | 02.1 |
  | `tests/test1/test_theme_adoption_docs.py` | owner class, 160/178 counts, old guide link | 02.1 (code), 04.2 (docs phrases) |
  | `docs/reference/index.md`, `docs/reference/settings.md` | link to deleted guide | 04.2 |
  | `docs/development/i18n.md`, `settings_i18n.py` | five-package catalogue list | 06 |

- **Browser harness owned by 02 and 07 only.** Between waves 3 and 6 it asserts the old owner row and has no Help URLs. With the 02.2 and 07.1 verification changes above, failures are found by the task that can fix them. A wave-2 smoke run is only viable until plan 03 lands, so if a mid-phase browser check is wanted, the owner-link assertion (`experimental-navigation.cjs:311-312`) should move to plan 03.
- **Planned red states.** These are acceptable but should be listed in VALIDATION so executors do not "fix" them out of order:
  - core suite between plans 01 and 02;
  - docs and inventory tests until plans 04 and 06;
  - example i18n tests from plan 03 until 06.2.
- **Dependency ordering is otherwise correct.** Plans 03 and 04 have no declared write overlap; 05 follows 03 on the same two files; 06 waits for both.

## Overall assessment

The design is right and stays within the approved bounds. Source confirms the central claims: app-owned defaults and checks are sufficient for opt-in; NavBar selection needs no change; `[]` is a valid property display; Help inherits the full ancestor guard in both modes.

**Risk: MEDIUM**, driven by one HIGH and several MEDIUM completeness issues, none of which needs a design change:

1. **HIGH** — assign the three unlisted test consumers (plan 02).
2. **MEDIUM** — own `index.md`, `settings.md` and the 160/178 wording (plan 04).
3. **MEDIUM** — verify and record the open-dropdown effect of the shared `link-section` slot (plans 04 and 07).
4. **MEDIUM** — execute real browser cases in the tasks that write them (plans 02 and 07).
5. **MEDIUM** — re-sync line-exact PO occurrences and enrol the new catalogue in the i18n workflow (plan 06).

With those amendments the seven plans cover AC1–AC6 and the ten decisions.



---



## OpenCode Review (grok-review)


I'll review the seven phase 06.56 plans against the repository source, starting with the review workflow and the seams those plans depend on.
The plans are in context. I'll check the source seams they depend on rather than treating the plan text as evidence.
The registration and packaging seams match the move. Next I’ll trace every consumer the plans claim to update.
The plans are executable against the current source, but they miss live consumers that the final suite already pins. Revise before execution.

## 06.56-01

**Summary:** The move matches the real ownership seam. Core currently registers both the experimental check and the 18 class defaults (`src/crud_views/apps.py:11-39`). The class registry already reads `crud_views_button_class_defaults` from installed AppConfigs (`src/crud_views/lib/button_classes.py:210-223`). Hatch and both archive inspectors still list only the five current packages (`pyproject.toml:100-107`, `scripts/check_dist.py:31-38`, `scripts/check_navigation_dist.py:14-30`).

**Strengths:** Keeping `_TOP_TEMPLATE` paired with `Navigation.template` is necessary. Flattening is an exact string compare (`src/crud_views/experimental/navigation/_render.py:15,94-98`). Relative operational imports in `_integration.py:14` survive a package move. The installed-origin tracer is the right AC1 gate. `crud_views/modal/shell.html` renders without extra context (`tests/test1/test_modal.py:321`).

**Concerns:** None that leave a required behavior unassigned inside this plan. Example activation in this wave is the right split from plan 02.

**Suggestions:**
- LOW: State that the fresh `--target` directory must precede the donor nox site-packages. That environment already contains this project (`noxfile.py:29`). The origin assertion would catch the reverse order, but the action does not say so.

**Risk Assessment:** Low for the app boundary itself. The tracer is one-way and large, but the plan justifies that and the verification is observable.

## 06.56-02

**Summary:** This wave is supposed to retarget every live regression consumer. It lists the experimental test modules, `test_button_classes.py`, `test_alerts.py`, and `test_i18n.py`, then stops short of the sibling guards that still bind the experiment to `CrudViewsConfig`.

**Strengths:** Declaration-only subprocesses are correctly kept separate from enabled integration (`tests/test1/test_experimental_navigation_registry.py:182-205`). Browser hash roots and the Vitest loader are real path pins (`tests/browser/experimental-navigation.cjs:93-94`, `tests/js/helpers/load.js:11`) and are in this plan. `tests/js/experimental-navigation.test.js` has no private path, so updating the loader is enough.

**Concerns:**
- HIGH. Required property: after the move, existing class-default and literal-slot guards still pass without weakening, and the example suite still imports the navigation API. Evidence: `tests/test1/test_button_classes_templates.py:62-66,198-205` masks and unions only `crud_views/apps.py` / `CrudViewsConfig.crud_views_button_class_defaults`. Moved templates use `cv_button_class`, and the new AppConfig will contain `btn btn-outline-secondary` (`src/crud_views/apps.py:28`). `tests/test1/test_theme_adoption_docs.py:39-45,442` asserts those 18 keys live on `CrudViewsConfig` and that buttons.md says `installed by CrCrudViewsConfig`. `examples/bootstrap5/project/test_navigation_logging.py:13` imports `crud_views.experimental.navigation`. None of these three files is in any plan's `files_modified`. Plan 07 runs both full suites. Fix: add all three to 02.1 and retarget the mask, union, docs-count probe, and logging import to the new AppConfig. Do not exempt `apps.py`.

**Suggestions:**
- LOW: The artifact list names `examples/bootstrap5/project/settings.py`, but activation is assigned to 01. Drop it here so executors do not edit it twice.

**Risk Assessment:** High for the phase gate. This plan's own commands can go green while `pytest tests` and the example suite later fail on unowned files.

## 06.56-03

**Summary:** The four owner sections fit the existing NavBar. Exact selection is already `(section is None and item.child is None and view.cv_key == key) or (section is not None and section == item.child)` (`src/crud_views/lib/navbar.py:118-119`), so a question update selects no owner key without a matcher change. Current items are View, Edit, and Review (`examples/bootstrap5/navigation_demo/views.py:49-55`). Review siblings can stay registered (`views.py:93-98`).

**Strengths:** Saved text and `is_answered` are independent fields (`models.py:72-73`, `forms.py:26-32`). The provider already loads pages with `known_ancestors=(page, root)` where `page` is the `PageAnswer` (`navigation.py:23-50`). `check_link_access` does not prove membership (`src/crud_views/lib/link_access.py:33-39`). The plan keeps that distinction and does not add a completion engine.

**Concerns:** None that miss an acceptance criterion.

**Suggestions:**
- LOW: In 03.1, name the loop variable `page_answer`. `select_related("page")` makes `page` look like `PageDefinition`. Passing that FK raises `ImproperlyConfigured` (`link_access.py:66-70`). The planned ancestor assertion would catch it, but the action text is ambiguous.

**Risk Assessment:** Low. This is an example composition on proven view, query, and link-check paths.

## 06.56-04

**Summary:** Catalogue and MkDocs ownership are real. Groups are exactly basics, forms, ui, and extensions (`examples/bootstrap5/project/features.py:38-47`). The demo is `group="ui"` with `page="reference/experimental_navigation.md"` (`features.py:859-886`). `docs/reference/.pages:27` enrolls that guide. The top renderer already applies `link-section` only for `active_ancestor` and `aria-current="page"` only for `current_page` (`navbar.html:4-9`). Changing that one default from `fw-medium text-decoration-underline` (`apps.py:18`) to `active` is the right slot.

**Strengths:** Parallel with plan 03 is safe. Writes do not overlap. Preserving the tree slot and not changing `navbar.py` matches P56-01. Moving the whole guide keeps recipe markers.

**Concerns:**
- HIGH. Required property: every current reference link to the navigation guide resolves after the direct move, including the links the docs test already requires. Evidence: plan 04 deletes `docs/reference/experimental_navigation.md` and says it updates only buttons, theme, and JavaScript. `docs/reference/settings.md:22-47` and `docs/reference/index.md:36` still link to `experimental_navigation.md`. `tests/test1/test_experimental_navigation_docs.py:341-346` asserts that exact relative link in `index.md` and `settings.md`. Those two docs are not in any plan's file list. Fix: add both files to 04.2 and retarget the links to the new guide. Keep the executable link assertion.

**Suggestions:**
- LOW: `examples/bootstrap5/project/tests.py:889` hardcodes the four group keys, and `tests.py:699-707` pins the old DocRef. Both are in this plan's verify selection, so say explicitly that those equalities change. The command would fail otherwise, but the action does not name them.

**Risk Assessment:** Medium until the two reference pages are assigned. The menu-class change itself is small and reversible.

## 06.56-05

**Summary:** Instance Help can be two ordinary nested siblings. `ObjectDetailMixin` already sets `cv_modal_supported = True` (`src/crud_views_object_detail/lib/mixins.py:22-26`). E251 rejects `cv_modal` unless that flag is set (`src/crud_views/lib/view/base.py:225-229`). Modal and direct requests share `dispatch` and the ancestor guard (`base.py:326-347`). The stock partial includes `view.cv_content_template` (`modal/content.html:8`). Full pages do the same (`view_detail.html:5`).

**Strengths:** `cv_header` renders `cv_header_template_code` with `object` in the snippet context (`base.py:621-627,1160-1169`). Page title is `object.page.title`. Question label is `object.question.label` (`models.py:7-22,53,71`). Context actions are explicit key lists, not auto-discovery (`settings.py:124-130`), so adding `help` without dropping `update` is the right instruction. Update views stay non-modal. Modal close already restores the opener (`src/crud_views/static/crud_views/js/modal.js:71-88`).

**Concerns:** None. Authorization stays on the existing nested lookup. No new shortcut is planned.

**Suggestions:** None.

**Risk Assessment:** Low. The main execution risk is copying the default action list incorrectly. The plan already forbids dropping Edit.

## 06.56-06

**Summary:** Migration pairing, German example catalogues, and the exact inventory are assigned to the right late wave. The inventory scanner still reads `src/crud_views/experimental` and `src/crud_views/apps.py` for class keys (`tests/test1/test_experimental_navigation_inventory.py:21-24,122-123`). Plan 06 owns that scanner. `test_doc_links.py` resolves catalogue pages and anchors, so moving the guide with its heading is sufficient if the DocRef changes in plan 04.

**Strengths:** Requiring new members and rejecting old moved members in both archives matches `scripts/check_navigation_dist.py:33-42`. Keeping the logger string `crud_views.experimental.navigation` (`_diagnostics.py:16`) avoids a needless contract rename. Polib compilation matches the existing fallback.

**Concerns:**
- MEDIUM. Required property: current unreleased adoption text does not present the removed import or deleted guide as the supported location. Evidence: `CHANGELOG.md:3,736-748` is Unreleased and still says `crud_views.experimental.navigation` and links `docs/reference/experimental_navigation.md`. Plan 06 adds a Breaking entry but tells the executor to leave old strings as historical. Fix: retarget that unreleased Added entry in 06.1. Leave released history alone.

**Suggestions:** None beyond that.

**Risk Assessment:** Medium only for the changelog link. Inventory and archive work is well bounded.

## 06.56-07

**Summary:** The browser and final-gate plan reuses the real runner, owned temporary database, and existing modal adapter. The recorded Chromium and Playwright paths exist in this environment. The whitespace baseline `376c363557f1b11fd0f874c1b45ac07cfd4f6ae9` is an ancestor of HEAD. Focus restoration does not need a new adapter.

**Strengths:** New cases are concrete. URL, draft, checkbox, zero POST, four owner links, closed-menu class, and no false `aria-current="page"` are checkable facts. The validator is required to reject generic `witness=true` records. Six-worker full runs match the project rule. Limits are stated instead of implied.

**Concerns:**
- HIGH. Required property: the terminal `pytest tests` and example `pytest` commands pass on the integrated tree without an unassigned fix. Evidence: those commands are in 07.2, but the failures will come from the files named under 06.56-02 and 06.56-04, which 07 does not own. The plan says product fixes belong to the earlier owner. There is no owner. Fix: assign those files before this wave, not as a 07 cleanup.

**Suggestions:** None.

**Risk Assessment:** High only because it is the first command that collects the missed files. The browser design itself is sound.

## Cross-plan

Wave order is valid. 03 and 04 do not share writes. 01 then 02 then 03/05 then 06 is the right dependency chain for the move. Shared files (`views.py`, `apps.py`, `project/tests.py`, archive scripts) are sequential, not parallel.

The coverage hole is the same pattern in two places. Plan text names a narrow consumer set, while current tests pin a wider set:

- Class-default ownership: `test_button_classes.py` is planned. `test_button_classes_templates.py` and `test_theme_adoption_docs.py` are not.
- Guide links: buttons, theme, and JavaScript are planned. `settings.md` and `index.md` are not, even though `test_experimental_navigation_docs.py:341-346` checks them.
- Example imports: `navigation.py` and `project/tests.py` are planned. `project/test_navigation_logging.py` is not.

No settled decision needs reopening. Bootstrap active text, the question-and-answer Preview, the direct move, and the absence of a completion engine are all compatible with the source.

## Overall assessment

REVISE. Do not execute until 02.1 owns the three missed regression files and 04.2 owns `docs/reference/settings.md` and `docs/reference/index.md`, and 06.1 updates the unreleased changelog link. The navigation engine, NavBar selection, modal target, and packaging seams the plans reuse are the correct ones.



---



## OpenCode Review (gemini-review)


## 06.56-01

### Summary
`06.56-01-PLAN.md` relocates the experimental navigation Python modules, template tag library, four templates, two static assets, AppConfig class defaults/system-check registration, and German navigation catalog entries into the bundled `crud_views_experimental` Django app, updates runtime example consumers atomically so startup remains coherent, and introduces `scripts/check_experimental_install.py` plus `tests/test1/test_experimental_app.py` to verify fresh-wheel omitted/enabled isolation.

### Strengths
- **Atomic ownership cutover without forbidden shims (`P56-03`, `D-01`, `D-02`):** `06.56-01-PLAN.md:209` moves `crud_views_button_class_defaults` and `register("crud_views", "experimental_navigation")(check_navigations)` off `CrudViewsConfig` (`src/crud_views/apps.py:11-39`) onto `CrudViewsExperimentalConfig`, reusing the existing `apps.get_app_configs()` discovery in `src/crud_views/lib/button_classes.py:212-222` without inventing a new feature flag or registry.
- **Paired sentinel and template updates:** `06.56-01-PLAN.md:83-85, 209` explicitly pairs `Navigation.template` / `node_content_template` (`src/crud_views/experimental/navigation/__init__.py:63-64`), `_TOP_TEMPLATE` (`src/crud_views/experimental/navigation/_render.py:15, 97`), and the recursive `{% include %}` paths in `tree.html:3` and `children.html:5`, preventing silent loss of top-menu flattening.
- **Real installed-wheel origin isolation (`AC1`):** `06.56-01-PLAN.md:211` builds a fresh wheel into an empty `TemporaryDirectory`, launches `-I -S` child processes outside the checkout with `PYTHONPATH` cleared and editable `.pth` processing disabled, and asserts module/template/static origins inside the target `site-packages` (preventing false passes from `.nox/tests-3-12-django-6-0/lib/python3.12/site-packages`, which already contains an installed `crud_views/` copy per `noxfile.py:29-32`).

### Concerns

- **[MEDIUM] Package i18n tooling and docs omit the new `crud_views_experimental` catalog**
  - **required_property:** Every shipped package under `src/` that owns a `locale/<lang>/LC_MESSAGES/django.{po,mo}` catalog must be enrolled in `settings_i18n.py` and `taskfile.yaml` so standard `makemessages` / `compilemessages` maintenance (`task msg-make`, `task msg-comp`) extracts and compiles its strings rather than silently skipping the app.
  - **evidence:** `06.56-01-PLAN.md:40-41, 241` creates `src/crud_views_experimental/locale/de/LC_MESSAGES/django.po` and `django.mo`, and `06.56-02-PLAN.md:119` enrolls it in `tests/test1/test_i18n.py:52-58`. However, `settings_i18n.py:11-19` (`INSTALLED_APPS`) and `taskfile.yaml:6` (`I18N_PACKAGES`) list only the existing five apps (`crud_views`, `crud_views_workflow`, `crud_views_polymorphic`, `crud_views_guardian`, `crud_views_object_detail`), and `docs/development/i18n.md:15-24, 58-80` documents only five catalogs. None of the seven plans modifies `settings_i18n.py`, `taskfile.yaml`, or `docs/development/i18n.md`.
  - **fix_hint:** Add `"crud_views_experimental"` to `INSTALLED_APPS` in `settings_i18n.py:11-19`, append `crud_views_experimental` to `I18N_PACKAGES` in `taskfile.yaml:6` (keeping `CrudViewsExperimentalConfig` without a translated `verbose_name`, like `CrudViewsConfig` in `src/crud_views/apps.py:6-9`, unless that msgid is also translated in `.po`), and update `docs/development/i18n.md` in Plan 06.

- **[LOW] Non-existent destination path in Task 01.1 `<read_first>`**
  - **required_property:** `<read_first>` entries on a task must reference files that exist before the task executes so automated executors reading prerequisites upfront do not hit file-not-found errors.
  - **evidence:** `06.56-01-PLAN.md:204` lists `@src/crud_views_experimental/navigation/__init__.py` in Task 01.1's `<read_first>`, even though `06.56-01-PLAN.md:122` declares it a new file created by Task 01.1 itself (its move source `@src/crud_views/experimental/navigation/__init__.py` is already listed at `06.56-01-PLAN.md:190`).
  - **fix_hint:** Remove `@src/crud_views_experimental/navigation/__init__.py` from Task 01.1 `<read_first>`.

### Suggestions
- None beyond the severity-labeled concerns above.

### Risk Assessment
- **Effort/Scope:** High mechanical surface (34 modified + 15 deleted files in one atomic cutover), explicitly justified by `P56-03`'s no-shim rule (`06.56-01-PLAN.md:160`).
- **Verifiable Goal Coverage:** Strong for `AC1`, `D-01`, `D-02`, and `P56-03`; the `check_experimental_install.py` tracer directly verifies wheel/sdist membership, omitted-core neutrality, and enabled-app discovery from installed origins.

---

## 06.56-02

### Summary
`06.56-02-PLAN.md` migrates Python test suites, `tests/test1/conftest.py`, JavaScript Vitest helpers, and browser provenance/server harnesses to the new `crud_views_experimental` app namespace and asset/template paths while preserving existing behavioral, query-count, and mutation guards.

### Strengths
- **Preserves cold-import vs enabled-integration split:** `06.56-02-PLAN.md:119` separates pre-settings declaration tests in `tests/test1/test_experimental_navigation_registry.py:182-209` from integration tests enabled via `tests/test1/conftest.py:59-80`.
- **Pre-commit untracked file coverage in browser provenance:** `06.56-02-PLAN.md:149` explicitly accounts for non-ignored untracked files under the new app root before git commit so `sourceHashes()` (`tests/browser/experimental-navigation.cjs:92-98`) remains accurate during multi-wave execution.

### Concerns

- **[HIGH] `tests/test1/test_button_classes_templates.py` is omitted from all plans and will fail with `AttributeError` and unmasked `btn` literals**
  - **required_property:** Every core test inspecting `CrudViewsConfig.crud_views_button_class_defaults` or scanning `src/**/*.py` / `src/*/templates/**/*.html` for button-class literals and slots must be updated when `crud_views_button_class_defaults` moves to `src/crud_views_experimental/apps.py`.
  - **evidence:** `tests/test1/test_button_classes_templates.py` is absent from `06.56-02-PLAN.md:7-26` (and all other plans), yet:
    1. `tests/test1/test_button_classes_templates.py:201-205` (`_assert_literal_slots_are_default`) evaluates `CrudViewsConfig.crud_views_button_class_defaults`, raising `AttributeError` in `test_every_literal_slot_in_templates_is_a_default_key` (`line 210`) and `test_literal_slot_guard_rejects_unknown_template_slot` (`line 216`) once Plan 01 removes that attribute from `CrudViewsConfig`.
    2. `tests/test1/test_button_classes_templates.py:62-66` (`_mask_app_defaults`) only masks `"experimental-navigation-tree:toggle": "btn btn-outline-secondary"` when `rel == "crud_views/apps.py"` and `class_name == "CrudViewsConfig"`, so `test_no_button_class_literal_in_shipped_templates_python_or_js` (`lines 183-195`, scanning `SRC.glob("**/*.py")`) will fail on `crud_views_experimental/apps.py`, and `test_experimental_literal_allowance_is_bounded` (`lines 126-172`) will still test the old owner.
  - **fix_hint:** Add `tests/test1/test_button_classes_templates.py` to Task 02.1 `<files>` and `<verify>`, updating `_mask_app_defaults`, `test_experimental_literal_allowance_is_bounded`, and `_assert_literal_slots_are_default` to reference `crud_views_experimental/apps.py` and `CrudViewsExperimentalConfig`.

- **[HIGH] `examples/bootstrap5/project/test_navigation_logging.py` is omitted from all plans and will crash example pytest collection with `ModuleNotFoundError`**
  - **required_property:** Every example test module importing from the removed `crud_views.experimental.navigation` namespace must be migrated so full example pytest collection succeeds.
  - **evidence:** `examples/bootstrap5/project/test_navigation_logging.py:13` executes `from crud_views.experimental.navigation import Navigation, NavigationContext, NavNode` at module import time. Neither `06.56-02-PLAN.md:7-26` nor any other plan lists `examples/bootstrap5/project/test_navigation_logging.py`. Task 02.1's focused example command (`06.56-02-PLAN.md:131`) runs only `navigation_demo/tests.py`, masking the `ModuleNotFoundError` until Plan 07 Task 07.2 runs full `pytest -n 6 -q` in `examples/bootstrap5` (`06.56-07-PLAN.md:142-143`).
  - **fix_hint:** Add `examples/bootstrap5/project/test_navigation_logging.py` to Task 02.1 `<files>` and `<verify>`: update line 13 to `from crud_views_experimental.navigation import Navigation, NavigationContext, NavNode` while preserving `LOGGER = "crud_views.experimental.navigation"` on line 15.

- **[HIGH] Browser `tree.js` network/hash checks in `experimental-navigation.cjs` match `/experimental/navigation/tree.js` (with a leading slash), which will not match `/static/crud_views_experimental/navigation/tree.js`**
  - **required_property:** Network receipt and SHA-256 verification in `tests/browser/experimental-navigation.cjs` must match the relocated static URL `/static/crud_views_experimental/navigation/tree.js`.
  - **evidence:** `tests/browser/experimental-navigation.cjs:71` (`validateEvidence`) and `line 700` (`response` listener), plus the synthetic baseline in `tests/browser/experimental-navigation.test.cjs:77`, check `url.endsWith('/experimental/navigation/tree.js')`. After moving to `static/crud_views_experimental/navigation/tree.js`, the URL contains an underscore (`/crud_views_experimental/navigation/tree.js`), so `.endsWith('/experimental/navigation/tree.js')` evaluates to `false`: `item.sha256` is never populated at line 701 and `validateEvidence` fails with `'Missing packaged enhancer'` at line 71.
  - **fix_hint:** Explicitly update `tests/browser/experimental-navigation.cjs:71, 700-702` and `tests/browser/experimental-navigation.test.cjs:77` in Task 02.2 to `/crud_views_experimental/navigation/tree.js` and `src/crud_views_experimental/static/crud_views_experimental/navigation/tree.js` (and update `FixtureMiddleware` marker/includes in `tests/browser/experimental_navigation_server.py:196, 241, 243`).

- **[MEDIUM] `tests/test1/test_alerts.py` native-attribute guard scans only `src/crud_views/templates` and will stop scanning relocated experimental templates**
  - **required_property:** The `data-bs-*` / `data-{% cv_data_prefix %}-*` template guard in `tests/test1/test_alerts.py` must continue scanning the shipped `crud_views_experimental` templates so unauthorized native Bootstrap data attributes in `tree.html` or `children.html` fail the test.
  - **evidence:** `tests/test1/test_alerts.py:23, 390-392` defines `CORE_TEMPLATES = ROOT / "src" / "crud_views" / "templates"` and calls `_assert_core_bootstrap_data_attributes(CORE_TEMPLATES)`. Once the four experimental templates move under `src/crud_views_experimental/templates/`, merely updating `BOOTSTRAP_DATA_ALLOWED` (`line 30`) without scanning `src/crud_views_experimental/templates/` leaves the relocated experimental templates completely unscanned in `test_stock_bootstrap_data_attributes_are_dropdown_only` (unlike `test_alerts.py:213`, which scans `src.glob("crud_views*/templates/**/*.html")`).
  - **fix_hint:** In Task 02.1, have `test_stock_bootstrap_data_attributes_are_dropdown_only` (`tests/test1/test_alerts.py:378-431`) scan template directories across `src/crud_views*/templates` (keyed by template loader relative path) and update `BOOTSTRAP_DATA_ALLOWED` + `test_experimental_dropdown_allowance_is_an_exact_path` to `crud_views_experimental/navigation/navbar.html`.

- **[MEDIUM] Negative `sys.modules` assertions in subprocess tests become vacuously true if string literals are missed, and `test_workflow_app_defaults_fresh_setup` changes key counts without `crud_views_experimental`**
  - **required_property:** Fresh-process import guards must assert `'crud_views_experimental.navigation.<submodule>' not in sys.modules` (not the deleted `'crud_views.experimental...'` prefix), and fresh-process button-class subprocesses must explicitly account for whether `crud_views_experimental` is in `INSTALLED_APPS`.
  - **evidence:** `tests/test1/test_experimental_navigation_registry.py:201-202` checks `assert 'crud_views.experimental.navigation.' + name not in sys.modules`; if left on the old string prefix, it passes vacuously even on eager operational imports. Separately, `tests/test1/test_button_classes.py:495-545` (`test_workflow_app_defaults_fresh_setup`) configures `INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes", "crud_views", *providers]` (without `crud_views_experimental`) while asserting `len(bc._get_default_button_classes()) == (178 if WORKFLOW_INSTALLED else 160)` (`line 512`) and `len(CrudViewsConfig.crud_views_button_class_defaults) == 18` (`line 534`).
  - **fix_hint:** Ensure Task 02.1 updates the string prefix in `test_experimental_navigation_registry.py:201-202` to `'crud_views_experimental.navigation.'` and updates `test_workflow_app_defaults_fresh_setup` in `test_button_classes.py:495-545` to reflect `160 if WORKFLOW_INSTALLED else 142` when `crud_views_experimental` is omitted (or explicitly include/parametrize `crud_views_experimental` with `CrudViewsExperimentalConfig`).

- **[LOW] Plan 02 `must_haves.artifacts` and `key_links` list `examples/bootstrap5/project/settings.py`, which is modified in Plan 01, not Plan 02**
  - **required_property:** Plan frontmatter `must_haves.artifacts` should match artifacts owned by that plan's `files_modified` so per-plan verification checks do not report an untouched artifact in Plan 02's diff.
  - **evidence:** `06.56-02-PLAN.md:41-42, 50-52` declares `examples/bootstrap5/project/settings.py` in `artifacts` and `key_links`, whereas `06.56-01-PLAN.md:31, 213` owns `examples/bootstrap5/project/settings.py` and `06.56-02-PLAN.md:7-26` omits it from `files_modified`.
  - **fix_hint:** Move that `artifacts`/`key_links` entry to `06.56-01-PLAN.md` or replace it in `06.56-02-PLAN.md` with `tests/test1/conftest.py` / `tests/browser/experimental_navigation_server.py`.

### Suggestions
- None beyond the severity-labeled concerns above.

### Risk Assessment
- **Effort/Scope:** Moderate mechanical test migration across 19 listed files (plus 2 missing test files).
- **Verifiable Goal Coverage:** Without adding `tests/test1/test_button_classes_templates.py` and `examples/bootstrap5/project/test_navigation_logging.py` and fixing the `/crud_views_experimental/navigation/tree.js` suffix, Wave 6 full-suite and browser gates will fail even if Task 02.1/02.2's narrow pytest selections pass.

---

## 06.56-03

### Summary
`06.56-03-PLAN.md` replaces the questionnaire owner `NavBar` items (`View · Edit · Review`) with `Detail · Preview · Workflow · History`, registers three read-only owner siblings (`QuestionnaireAnswerPreviewView`, `QuestionnaireAnswerWorkflowView`, `QuestionnaireAnswerHistoryView`), builds an authorized two-query `Preview` readout (`P56-02`), and adds isolation, ordering, escaping, and non-writing regression tests.

### Strengths
- **Reuses stable `NavBar` active-selection rules without custom hacks (`D-04`, `D-06`):** `src/crud_views/lib/navbar.py:118-119` sets `active` via `(section is None and item.child is None and view.cv_key == key)`, which naturally selects `Detail` on root detail and selects none of the four owner items on a descendant question edit page.
- **Defense-in-depth child read filtering in `Preview` (`T-06.56-05`):** `06.56-03-PLAN.md:106` scopes `PageAnswer` to `self.object.pk`, batches relations in two `SELECT`s matching `examples/bootstrap5/navigation_demo/navigation.py:23-34`, and filters both page and question rows through `check_link_access` (`src/crud_views/lib/link_access.py:33-73`) with `known_ancestors=(page, owner)` before template rendering.
- **Explicit separation of `answer` text from `is_answered` (`P56-02`):** `06.56-03-PLAN.md:106, 132` tests both contradictions between `QuestionAnswer.answer` and `QuestionAnswer.is_answered` (`examples/bootstrap5/navigation_demo/models.py:72-73`), preserving existing completion metadata in the tree while showing actual saved text or `Not answered`.

### Concerns

- **[MEDIUM] `test_export_source_selection_is_explicit_and_app_relative` in `examples/bootstrap5/navigation_demo/tests.py` breaks when `EXAMPLE_SOURCE_FILES` and owner views change, and is skipped by Plan 03's `-k` filters**
  - **required_property:** Enrolling `preview.html`, `workflow.html`, and `history.html` in `EXAMPLE_SOURCE_FILES` and registering `preview`/`workflow`/`history` on `cv_questionnaire_answer` must keep `navigation_demo/tests.py`'s source-panel inventory test passing within Plan 03.
  - **evidence:** `06.56-03-PLAN.md:106` adds all three new partials to `EXAMPLE_SOURCE_FILES` (`examples/bootstrap5/navigation_demo/views.py:19-30`). In `examples/bootstrap5/navigation_demo/tests.py:608-634`, `test_export_source_selection_is_explicit_and_app_relative` hardcodes the exact 10-tuple `expected` and checks `keys = ("list", "detail", "update", "review")`. Neither Task 03.1 (`-k "owner or actions or preview or sections"`, `06.56-03-PLAN.md:114`) nor Task 03.2 (`-k "preview"`, `06.56-03-PLAN.md:140`) selects `test_export_source_selection_is_explicit_and_app_relative` or `test_navigation_source_panels_render_actual_selected_files` (`line 696`), deferring failure to Wave 6.
  - **fix_hint:** Update `test_export_source_selection_is_explicit_and_app_relative` (`examples/bootstrap5/navigation_demo/tests.py:608-634`) in Task 03.1 to include the new templates and registered owner keys (`"preview"`, `"workflow"`, `"history"`), and run the full `navigation_demo/tests.py` (which takes only a few seconds with `-n 6`) in Task 03.2 `<verify>`.

- **[MEDIUM] Omitting `icon=""` on the new `NavItem`s or omitting section `cv_header_template_code` causes duplicate `detail` eye icons and generic `"Questionnaire answer"` headings across all four sections**
  - **required_property:** Each of the four owner `NavBar` items (`Detail`, `Preview`, `Workflow`, `History`) must retain clean label presentation without inheriting four identical `detail` eye icons, and each section page (`Preview`, `Workflow`, `History`) must render a distinct page header rather than repeating `"Questionnaire answer"`.
  - **evidence:** In `src/crud_views/lib/navbar.py:114-116`, when `NavItem.icon is None` (`icon` default is `None` at `navbar.py:26`), `_build` falls back to `target.cv_icon_action`, which `QuestionnaireAnswerDetailView` inherits as `"detail"` (`far:eye`, `src/crud_views/lib/views/detail.py:19`). Current `examples/bootstrap5/navigation_demo/views.py:52-54` explicitly passes `icon=""` on every `NavItem`, and `DetailView` (`detail.py:14-15`) defaults `cv_header_template` to `{{ verbose_name_translate }}` (`"Questionnaire answer"`). `06.56-03-PLAN.md:104` specifies `cv_key`/`cv_path`, action labels, `cv_property_display=[]`, and content partials, but does not mention `icon=""` on `NavItem` or `cv_header_template_code` on the three new section views.
  - **fix_hint:** Keep `icon=""` on all four `NavItem` declarations in `QuestionnaireNavigationMixin.cv_navbar` (`views.py:51-55`) and set `cv_header_template_code` (e.g. `_("Preview")`, `_("Workflow")`, `_("History")`) on `QuestionnaireAnswerPreviewView`, `QuestionnaireAnswerWorkflowView`, and `QuestionnaireAnswerHistoryView`.

- **[LOW] Clarify `Preview` rendering for a permitted page that has zero questions vs a permitted page whose questions are all denied**
  - **required_property:** `Preview` behavior on an allowed empty `PageAnswer` (such as `data.empty` in `examples/bootstrap5/navigation_demo/tests.py:781-784`) vs an allowed `PageAnswer` whose `QuestionAnswer` children are all denied should be unambiguous so `preview.html` and `test_preview_permissions` agree.
  - **evidence:** `06.56-03-PLAN.md:106` says *"retain only LinkAccess.ALLOWED rows and omit denied page branches"* and `06.56-03-PLAN.md:132` says *"test no pages, no questions ... Assert the exact absence of inaccessible page/question labels and text"*, without stating whether an allowed `PageAnswer` with zero visible questions renders its page heading (with empty-page copy) or is omitted when `preview_questions` is empty.
  - **fix_hint:** State explicitly in Task 03.1 whether an allowed `PageAnswer` with zero allowed `preview_questions` renders its page heading with translated `"No questions on this page."` copy (or omits empty pages), while never rendering denied page or question labels.

### Suggestions
- None beyond the severity-labeled concerns above.

### Risk Assessment
- **Effort/Scope:** Bounded and well-scoped to `examples/bootstrap5/navigation_demo/` (2 modified files, 3 small templates).
- **Verifiable Goal Coverage:** Covers `D-04`, `D-05`, `D-06`, `P56-02`, and server-side `AC3`–`AC4` thoroughly once `navigation_demo/tests.py`'s source-panel inventory assertion is kept in sync.

---

## 06.56-04

### Summary
`06.56-04-PLAN.md` adds the top-level `Experimental` group to the example catalogue (`examples/bootstrap5/project/features.py`), changes `experimental-navigation-top:link-section` to Bootstrap `"active"` without underline (`P56-01`), moves the guide from `docs/reference/experimental_navigation.md` to `docs/experimental/navigation.md` with `docs/experimental/index.md` and `.pages`, and updates `docs/reference/{buttons,theme,javascript}.md` plus `tests/test1/test_experimental_navigation_docs.py`.

### Strengths
- **Minimal, theme-native implementation of `P56-01`:** Changing only `"experimental-navigation-top:link-section"` from `"fw-medium text-decoration-underline"` (`src/crud_views/apps.py:18`) to `"active"` in `src/crud_views_experimental/apps.py` (`06.56-04-PLAN.md:112`) gives the closed top-level `Experimental` `<button class="nav-link dropdown-toggle active">` (`navbar.html:6`) Bootstrap's active navbar text color without underline, while `navbar.html:4, 6, 9` already withholds `aria-current="page"` for `active_ancestor` and emits hidden `Current section` text.
- **Single source of truth for catalogue grouping (`D-03`):** Moving `navigation_demo` in `examples/bootstrap5/project/features.py:38-47, 859-888` automatically updates both the global `main` navbar (`examples/bootstrap5/project/navigation.py:12-22`) and the home page sections without a duplicate list.

### Concerns

- **[HIGH] `docs/reference/index.md` and `docs/reference/settings.md` are omitted from `files_modified` in Plan 04 (and Plan 06), breaking `test_experimental_navigation_docs.py` and `mkdocs build --strict`**
  - **required_property:** Deleting `docs/reference/experimental_navigation.md` (`06.56-04-PLAN.md:22-23`) requires updating every in-repo Markdown file that links to `experimental_navigation.md`, both for `test_experimental_navigation_docs.py` in Wave 3 and for `mkdocs build --strict` in Waves 5–6.
  - **evidence:** `06.56-04-PLAN.md:130, 143` updates *"the three exact reference consumers (buttons, theme, JavaScript)"*, omitting:
    1. `docs/reference/index.md:36` (`- [Experimental navigation](experimental_navigation.md) — ...`)
    2. `docs/reference/settings.md:22, 35, 47` (three relative links `(experimental_navigation.md)`)
    3. `mkdocs.yml:4` (stale comment stating the guide is enrolled under Reference → Actions & navigation)
    Meanwhile, `tests/test1/test_experimental_navigation_docs.py:342-345` (`test_documented_experimental_reference_links_and_settings`, run in Task 04.2 `<verify>` at `06.56-04-PLAN.md:150`) explicitly checks `documents = ["index.md", "settings.md", "buttons.md", "theme.md", "javascript.md"]`, and `mkdocs build --strict` (`06.56-06-PLAN.md:172`, `06.56-07-PLAN.md:160`) fails on any broken relative link in `docs/reference/index.md` or `docs/reference/settings.md`.
  - **fix_hint:** Add `docs/reference/index.md` and `docs/reference/settings.md` (and optionally `mkdocs.yml`) to Plan 04 `files_modified` and Task 04.2 `<files>`, updating their links to `../experimental/navigation.md` (or moving/cross-referencing the `docs/reference/index.md` entry to `../experimental/index.md` / `../experimental/navigation.md` consistently with `test_documented_experimental_reference_links_and_settings`).

- **[HIGH] `tests/test1/test_theme_adoption_docs.py` is omitted from Plan 04 (and all other plans) and will fail on `CrudViewsConfig`, effective key-count prose, `"active"`, and `"experimental_navigation.md"`**
  - **required_property:** Existing documentation contract tests in `tests/test1/test_theme_adoption_docs.py` must be updated alongside `docs/reference/buttons.md`, `docs/reference/settings.md`, and `CrudViewsExperimentalConfig`.
  - **evidence:** `tests/test1/test_theme_adoption_docs.py` is not in any plan's `files_modified`, yet:
    1. `tests/test1/test_theme_adoption_docs.py:33-52` (`test_experimental_class_reference_is_explicit_and_complete`) asserts `documented == CrudViewsConfig.crud_views_button_class_defaults` (`line 39`) and requires exact substrings `"160 effective default keys without workflow"`, `"178 effective default keys with workflow"`, `"installed by \`CrudViewsConfig\`"`, and `"experimental_navigation.md"` (`lines 42-46`) in `docs/reference/buttons.md:329-335` — all of which Task 04.2 (`06.56-04-PLAN.md:143`) changes!
    2. `tests/test1/test_theme_adoption_docs.py:54-66` (`test_experimental_settings_reference_uses_live_lookup_and_explicit_classification`) asserts `"experimental_navigation.md" in setting` (`line 65`; note `"../experimental/navigation.md"` does not contain `"experimental_navigation.md"`).
    3. `tests/test1/test_theme_adoption_docs.py:425-454` runs a fresh subprocess with `INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes", "crud_views", *providers]` and asserts `len(CrudViewsConfig.crud_views_button_class_defaults) == 18` (`line 442`), `len(bc._get_default_button_classes()) == (178 if INSTALLED else 160)` (`line 443`), and `bc.get_button_class("experimental-navigation-tree", "toggle") == "btn btn-outline-secondary"` (`line 444`).
  - **fix_hint:** Add `tests/test1/test_theme_adoption_docs.py` to Plan 04 Task 04.2 `<files>` and `<verify>`, updating `CrudViewsConfig` → `CrudViewsExperimentalConfig`, the `buttons.md` / `settings.md` link and key-count assertions, and the subprocess `INSTALLED_APPS`/count assertions at `lines 425-454`.

- **[MEDIUM] `examples/bootstrap5/test_doc_links.py` is not run in Plan 04 `<verify>` and imposes strict `!!! example` backlink and heading-slug rules on `Feature.docs`**
  - **required_property:** Every `DocRef` in `examples/bootstrap5/project/features.py` must resolve to an ATX heading slug in `docs/<page>`, and every referenced `docs/<page>` must contain a `!!! example` admonition linking back to `https://django-crud-views-demo.onrender.com/experimental-navigation/questionnaire_answer/` (`AC2`).
  - **evidence:** `examples/bootstrap5/test_doc_links.py:49-65, 118-147` enforces both directions for every entry in `FEATURES`. Note two traps: (a) `slugify` in `test_doc_links.py:24-31` hashes raw heading text and does not parse `{#custom-id}` syntax, so `docs/experimental/navigation.md` must keep the literal heading `## Questionnaire answer example`; (b) if `navigation_demo` adds a second `DocRef` to `experimental/index.md`, `test_docs_page_links_back_to_demo` (`line 140`) will fail unless `docs/experimental/index.md` also has a `!!! example` box with the exact Render demo URL. Neither Task 04.1 nor Task 04.2 runs `examples/bootstrap5/test_doc_links.py`.
  - **fix_hint:** Add `examples/bootstrap5/test_doc_links.py` to Task 04.2 `<verify>` (`cd examples/bootstrap5 && ... pytest test_doc_links.py -q`).

- **[MEDIUM] `examples/bootstrap5/project/tests.py` check-order and underline-absence assertions need explicit care in Task 04.1**
  - **required_property:** Server-side tests in `examples/bootstrap5/project/tests.py` must verify both the new 5-group target check order (`questionnaire_answer` moves after `extensions` when `experimental` is last in `GROUPS`) and the absence of `text-decoration-underline` on the active top-menu toggle (`P56-01`).
  - **evidence:** In `examples/bootstrap5/project/tests.py:767`, `test_navigation_allowed_inventory_uses_shared_checker_for_each_exact_target` inserts `("questionnaire_answer", "list")` before `("campaign", "list")` because `navigation_demo` previously sat at the end of `ui` before `extensions`; moving it to a trailing `experimental` group shifts that call to the end of `expected` (and adds `"experimental"` to `[node.id for node in result.nodes]` at `line 757`). Additionally, `active_nav_groups` at `lines 963-966` currently matches `contains(@class,"text-decoration-underline") or contains(@class,"active")`, which would pass even if `text-decoration-underline` were accidentally retained.
  - **fix_hint:** In Task 04.1, update `test_navigation_allowed_inventory_uses_shared_checker_for_each_exact_target` (`project/tests.py:757-770`) for the 5th group's ordering and tighten `NavGroupsTest` (`project/tests.py:960-967, 1029-1036`) to assert `active` is present and `text-decoration-underline` is absent on the top-menu toggle.

- **[MEDIUM] Negative `sys.modules` check in `tests/test1/test_experimental_navigation_docs.py:188` must be updated to `crud_views_experimental`**
  - **required_property:** Cold-startup recipe tests in `test_experimental_navigation_docs.py` must verify that `crud_views_experimental.navigation._resolver` is not imported before `django.setup()` and that `'crud_views_experimental'` is included in `INSTALLED_APPS` where enabled behavior is exercised.
  - **evidence:** `tests/test1/test_experimental_navigation_docs.py:158, 188` configures `INSTALLED_APPS = ['django.contrib.contenttypes', 'django.contrib.auth', 'crud_views']` and asserts `'crud_views.experimental.navigation._resolver' not in sys.modules`; leaving line 188's string literal on `crud_views.experimental...` makes the cold-import assertion vacuously pass.
  - **fix_hint:** Update `test_experimental_navigation_docs.py:158, 183-188` to `'crud_views_experimental'` and `'crud_views_experimental.navigation._resolver'`.

### Suggestions
- None beyond the severity-labeled concerns above.

### Risk Assessment
- **Effort/Scope:** Moderate (catalogue regrouping, 1-line theme slot change, doc move + reference updates).
- **Verifiable Goal Coverage:** Missing `docs/reference/index.md`, `docs/reference/settings.md`, and `tests/test1/test_theme_adoption_docs.py` is a concrete blocker for `AC2` and strict docs/test gates; once added to Task 04.2, Wave 3 will be self-consistent and green.

---

## 06.56-05

### Summary
`06.56-05-PLAN.md` adds `PageAnswerHelpView` and `QuestionAnswerHelpView` as `cv_modal = True` read-only siblings on `cv_page_answer` and `cv_question_answer` sharing `navigation_demo/help.html`, exposes `Help` in the context toolbars of page/question views (keeping `UpdateView` a regular form), and tests direct/modal parity, full ancestry/target permission gates, wrong-parent 404 isolation, and escaping.

### Strengths
- **Reuses proven `ObjectDetailViewPermissionRequired` + stock modal partial (`D-07`, `AC5`, `AC6`):** `ObjectDetailMixin` already sets `cv_modal_supported = True` and `template_name = "crud_views/view_detail.html"` (`src/crud_views_object_detail/lib/mixins.py:22-24`), while `CrudView.get_template_names()` and `dispatch()` (`src/crud_views/lib/view/base.py:326-338`) select `crud_views/modal/content.html` on `X-CV-Modal: true`, run `_cv_ancestor_guard()` first, and patch `Vary: X-CV-Modal`.
- **Modal shell already present in example base:** `examples/bootstrap5/project/templates/project/base.html:35, 38` renders `{% cv_config %}` (which emits `#cv-modal` via `crud_views/modal/shell.html`) and `{% cv_js %}` (`modal.js`), so `navigation_demo/crud_base.html` needs no custom modal markup or scripts.
- **Thorough authorization matrix (`T-06.56-09`, `T-06.56-10`):** Task 05.2 (`06.56-05-PLAN.md:124`) parametrizes anonymous, inactive, missing target `view`, missing `page_answer` / `questionnaire_answer` ancestor `view`, nonexistent PKs, and forged cross-owner/cross-page coordinates across both direct and `X-CV-Modal: true` GETs.

### Concerns

- **[HIGH] Context-button icon/label collision and `viewset.W292` strict-mode failure on `PageAnswerHelpView` / `QuestionAnswerHelpView`**
  - **required_property:** The `Help` button in `PageAnswer` and `QuestionAnswer` context toolbars must have its own translated `"Help"` label/tooltip and a usable non-colliding icon (or explicit `"label"`/`"both"` mode) so it neither duplicates `Detail`'s eye icon/`"Details"` label nor triggers `viewset.W292` / strict `ValueError` at render time.
  - **evidence:** In `examples/bootstrap5/project/settings.py:168`, `CRUD_VIEWS_LABEL_MODE_DEFAULTS = {"form": "both"}` leaves the `"context"` floor at `"icon"` (icon-only toolbar buttons). `PageAnswerDetailView` and `QuestionAnswerDetailView` inherit `DetailView` (`src/crud_views/lib/views/detail.py:16-19`), which sets `cv_icon_action = "detail"` (`far:eye`), `cv_action_label_template = "crud_views/snippets/action/detail.html"`, and `cv_action_short_label_template = "crud_views/snippets/action_short/detail.html"`. Meanwhile, `"help"` is **not** a semantic icon in `DEFAULT_ICONS` (`src/crud_views/lib/icons.py:22-62`), and setting `cv_icon_action = ""` / `None` in icon-only context mode fails `cv_icon_mode_checks` (`viewset.W292`, `src/crud_views/lib/view/buttons.py:446-454`) and raises `ValueError` under `CRUD_VIEWS_STRICT=True`. `06.56-05-PLAN.md:98` specifies `cv_key=cv_path=help, cv_modal=True, cv_property_display=[] and cv_content_template=navigation_demo/help.html`, omitting `cv_icon_action`, `cv_action_label_template_code`, `cv_action_short_label_template_code`, and `cv_context_action_label_mode`.
  - **fix_hint:** On both `PageAnswerHelpView` and `QuestionAnswerHelpView`, set `cv_action_label_template_code = _("Help")`, `cv_action_short_label_template_code = _("Help")`, and a registered Font Awesome prefix icon such as `cv_icon_action = "far:circle-question"` (using `BUILTIN_LIBRARIES` in `src/crud_views/lib/icons.py:107-110`, optionally paired with `cv_context_action_label_mode = "both"` if visible `"Help"` text is desired in the toolbar).

- **[MEDIUM] `cv_header_template_code` cannot extract `{% blocktranslate %}` from `.py` via `makemessages` and breaks `examples/bootstrap5/test_i18n.py:421` if written as inline template code in `views.py`**
  - **required_property:** The translated dynamic heading `Help for ‹page title or question label›` (`D-07`) must escape hostile instance titles/labels, work identically in `crud_base.html:43` (`{% cv_header %}`) and `crud_views/modal/content.html:4` (`{% cv_header %}`), and remain extractable/verifiable by `makemessages` and `examples/bootstrap5/test_i18n.py`.
  - **evidence:** `06.56-05-PLAN.md:98` directs: *"Use the existing cv_header_template_code/header translation mechanism for Help for followed by the current page title or question label with normal escaping"*. In `src/crud_views/lib/view/base.py:590-592`, `cv_header_template_code` is compiled with `Template(template_code)` (all existing uses in `examples/bootstrap5/*/views.py` are static `_("...")` strings without object interpolation). Putting `"{% load i18n %}{% blocktranslate with label=object %}Help for {{ label }}{% endblocktranslate %}"` inside `views.py` is invisible to `django-admin makemessages` on `.py` files (marking the `.po` entry obsolete on `task examples:msg-make`) and fails `examples/bootstrap5/test_i18n.py:421` (`source_text = ... if path.endswith(".html") else f'_("{msgid}")'`).
  - **fix_hint:** Either use a tiny `cv_header_template = "navigation_demo/help_header.html"` containing `{% load i18n %}{% blocktranslate with label=object %}Help for {{ label }}{% endblocktranslate %}` (enrolled in `EXAMPLE_SOURCE_FILES` and `stability.md` `example-file` rows), or override `@property def cv_header(self) -> str: return format_html(_("Help for {label}"), label=self.object)` on a shared Help mixin/base in `views.py` (which autoescapes `self.object` via `format_html` without evaluating instance text as a Django template and extracts `_("Help for {label}")` cleanly from `views.py`).

- **[MEDIUM] Shared `cv_context_actions` list mutation hazard and `test_export_source_selection_is_explicit_and_app_relative` sync**
  - **required_property:** Adding `"help"` to page/question context toolbars must not mutate `crud_views_settings.detail_context_actions` / `update_context_actions` in place or leak `"help"` onto `QuestionnaireAnswer` views, and adding `help.html` + `"help"` routes must update `test_export_source_selection_is_explicit_and_app_relative`.
  - **evidence:** `DetailView.cv_context_actions` (`src/crud_views/lib/views/detail.py:12`) and `UpdateView.cv_context_actions` reference the shared lists on `crud_views_settings` (`src/crud_views/lib/settings.py:124-130`), and `QuestionnaireNavigationMixin` (`examples/bootstrap5/navigation_demo/views.py:47`) is shared with `QuestionnaireAnswer*` views (which have no `"help"` route per `D-07`). Additionally, `06.56-05-PLAN.md:98` adds `navigation_demo/help.html` to `EXAMPLE_SOURCE_FILES`, while Task 05.1/05.2 `-k "help..."` (`lines 105, 131`) skips `test_export_source_selection_is_explicit_and_app_relative` (`examples/bootstrap5/navigation_demo/tests.py:608-634`, which checks `EXAMPLE_SOURCE_FILES` on every registered view key of `cv_page_answer` and `cv_question_answer`).
  - **fix_hint:** Assign fresh lists (e.g. `[*crud_views_settings.detail_context_actions, "help"]` / `[*crud_views_settings.update_context_actions, "help"]`) only on the `PageAnswer*` and `QuestionAnswer*` views, update `test_export_source_selection_is_explicit_and_app_relative` (`navigation_demo/tests.py:608-634`) for `help.html` and `"help"`, and run full `navigation_demo/tests.py` in Task 05.2 `<verify>`.

### Suggestions
- None beyond the severity-labeled concerns above.

### Risk Assessment
- **Effort/Scope:** Small and clean (2 modified files, 1 new FAQ partial).
- **Verifiable Goal Coverage:** Covers `D-07`, `AC5`, and the server-side half of `AC6`; addressing the icon/label and header-i18n mechanisms upfront avoids `W292`/strict-render errors and Wave 5 i18n rework.

---

## 06.56-06

### Summary
`06.56-06-PLAN.md` updates `README.md`, `CHANGELOG.md`, `docs/migrating-1.0.md`, and the maintained questionnaire draft (`superpowers/notes/2026-11-30-questionnaire-navigation-api-draft.md`), translates all new example strings into `examples/bootstrap5/locale/de/LC_MESSAGES/django.{po,mo}`, and reconciles `docs/development/stability.md`, `tests/test1/test_experimental_navigation_inventory.py`, `scripts/check_navigation_dist.py`, and `scripts/check_dist.py`.

### Strengths
- **Paired `### Breaking` + `docs/migrating-1.0.md` guidance (`CLAUDE.md:147`, `P56-03`):** `06.56-06-PLAN.md:108` pairs the pre-1.0 path relocation in `CHANGELOG.md` and `docs/migrating-1.0.md`, explicitly distinguishing the unchanged `crud_views.experimental.navigation` logger name (`src/crud_views/experimental/navigation/_diagnostics.py:16`) from the moved Python import path.
- **Bidirectional exact surface guard (`T-06.56-11`):** `06.56-06-PLAN.md:163` preserves `documented(...) == discover()` exact equality and mutation tests in `tests/test1/test_experimental_navigation_inventory.py` rather than introducing prefix wildcards or exclusions.

### Concerns

- **[HIGH] `test_archive_manifest_matches_actual_package_files` and `discover()` in `tests/test1/test_experimental_navigation_inventory.py` will fail when `PO`/`MO` and relocated `templatetags` are added to `REQUIRED_MEMBERS`**
  - **required_property:** `discover()` in `tests/test1/test_experimental_navigation_inventory.py`, the `<!-- navigation-inventory:start -->` table in `docs/development/stability.md`, and `REQUIRED_MEMBERS` in `scripts/check_navigation_dist.py` must agree 1-for-1 across every shipped file of `crud_views_experimental`.
  - **evidence:** Task 06.3 (`06.56-06-PLAN.md:163`) requires *"new AppConfig/root/tag initializer/PO/MO members in both wheel and sdist"*. In `tests/test1/test_experimental_navigation_inventory.py:261-266`:
    ```python
    expected = {
        path.removeprefix("src/") for kind in ("module", "template", "asset", "tag-library") for path in found[kind]
    }
    assert expected == _archive_checker().REQUIRED_MEMBERS
    ```
    1. `discover()` (`lines 47-53`) only scans `.py`, `.html`, `.js`, and `.css` — it has **no `locale` kind** for `.po`/`.mo` files, so adding `crud_views_experimental/locale/de/LC_MESSAGES/django.{po,mo}` to `REQUIRED_MEMBERS` causes `expected == _archive_checker().REQUIRED_MEMBERS` to fail!
    2. Previously `PACKAGE = "src/crud_views/experimental"` and `TAGS = "src/crud_views/templatetags/crud_views_experimental_navigation.py"` were disjoint paths; under `src/crud_views_experimental`, `(root / PACKAGE).rglob("*.py")` (`line 53`) will match `templatetags/crud_views_experimental_navigation.py` in `found["module"]` **as well as** `found["tag-library"]` (`line 96`) unless `TAGS` is excluded from `found["module"]` (or documented under both kinds in `stability.md`).
    3. `test_archive_guard_rejects_each_missing_member` (`lines 270-286`) tests missing members only; rejecting reintroduced old members in `scripts/check_navigation_dist.py` (`06.56-06-PLAN.md:163`) requires calling the new forbidden-member check from `check_navigation_dist.main()` (`lines 55-67`) so wheel and sdist old-member mutations are both tested and enforced in `nox -s package`.
  - **fix_hint:** In Task 06.3, add a `"locale"` kind (`{".po", ".mo"}`) to `discover()`, `stability.md`, `test_inventory_rejects_missing_or_stale_rows`, and `expected` in `test_archive_manifest_matches_actual_package_files`; keep `found["module"]` disjoint from `found["tag-library"]` (`TAGS`); update `src/crud_views/apps.py` → `src/crud_views_experimental/apps.py` and `"../reference/experimental_navigation.md"` → `"../experimental/navigation.md"` in `test_experimental_navigation_inventory.py:122, 163, 187, 200`; and add parametrized wheel/sdist tests rejecting old `crud_views/experimental/...` members.

- **[MEDIUM] Existing `NAVIGATION_MESSAGES` occurrence-line checks and German owner-NavBar assertions in `examples/bootstrap5/test_i18n.py` will fail unless explicitly updated in Task 06.2**
  - **required_property:** `examples/bootstrap5/test_i18n.py` must reconcile pre-existing Phase 06.55 `NAVIGATION_MESSAGES` line numbers, removed msgids, and German owner-header link labels alongside adding `test_experimental_sections_and_help_translations`.
  - **evidence:**
    1. `examples/bootstrap5/test_i18n.py:368-373, 417-422` (`test_navigation_demo_catalog_entries`, matched by `-k "... or navigation"` at `06.56-06-PLAN.md:143`) reads exact line numbers from `django.po` `entry.occurrences` and asserts `'_("View")'` (`line 372`) and other strings appear on those exact lines of `navigation_demo/views.py`. Plan 03 removes `_("View")` from `navigation_demo/views.py:52` (replacing it with `_("Detail")`) and Plans 03/05 shift line numbers throughout `navigation_demo/views.py`.
    2. `examples/bootstrap5/test_i18n.py:473` (`test_navigation_demo_pages_render_german`, also matched by `-k "... or navigation"`) hardcodes `assert owner_header.xpath(".//nav//a/text()") == ["Ansehen", "Bearbeiten", "Prüfen"]`, which fails once Plan 03 replaces the owner NavBar with the four translated `Detail · Preview · Workflow · History` items.
    3. `examples/bootstrap5/project/tests.py:1119-1122` (`HomeGroupsTest.test_group_titles_translated_de`) checks translated home-page group headings and should include the German translation of the new `Experimental` `FeatureGroup`.
  - **fix_hint:** In Task 06.2, refresh `django.po` occurrences for `navigation_demo/views.py` and `crud_base.html`, update `NAVIGATION_MESSAGES` (`examples/bootstrap5/test_i18n.py:349-400`) and `test_navigation_demo_pages_render_german` (`line 473`) for the four new owner sections, and assert the translated `Experimental` group heading.

- **[LOW] Existing `#423` entry under `## Unreleased` in `CHANGELOG.md:748` links to the deleted `docs/reference/experimental_navigation.md` path**
  - **required_property:** Links inside `CHANGELOG.md`'s `## Unreleased` section (and assertions in `tests/test1/test_experimental_navigation_docs.py:398`) should not point to a file deleted in the same unreleased cycle before 1.0.0 tags.
  - **evidence:** `CHANGELOG.md:736-750` (inside `## Unreleased`) links to `(docs/reference/experimental_navigation.md)` on line 748, and `tests/test1/test_experimental_navigation_docs.py:382-418` (`test_documented_compatibility_covers_each_public_surface`) parses that `#423` bullet alongside `docs/migrating-1.0.md` (`## Experimental navigation adoption`).
  - **fix_hint:** In Task 06.1, update `CHANGELOG.md:748` (or annotate the `#423` unreleased bullet to point to `docs/experimental/navigation.md` alongside the new `#425` `### Breaking` / `### Changed` entries) and keep `test_documented_compatibility_covers_each_public_surface` aligned.

### Suggestions
- None beyond the severity-labeled concerns above.

### Risk Assessment
- **Effort/Scope:** Moderate (documentation, German `.po`/`.mo` catalog compilation via `polib`, and AST/archive inventory alignment across 12 files).
- **Verifiable Goal Coverage:** High once `test_experimental_navigation_inventory.py`'s `locale` / `templatetags` discovery and `examples/bootstrap5/test_i18n.py`'s pre-existing `NAVIGATION_MESSAGES` / `owner_header` assertions are reconciled; note `mkdocs build --strict` in Task 06.3 (`06.56-06-PLAN.md:172`) also depends on fixing Plan 04's missing `docs/reference/index.md` and `docs/reference/settings.md` links.

---

## 06.56-07

### Summary
`06.56-07-PLAN.md` extends the real-Playwright browser runner (`tests/browser/experimental-navigation.cjs`), disposable server (`tests/browser/experimental_navigation_server.py`), and evidence validator (`tests/browser/experimental-navigation.test.cjs`) with six new cases (`menu-section-active`, `owner-sections`, `preview-readout`, `help-instances`, `help-draft-preservation`, `readonly-owner-navigation`), then executes the full terminal verification matrix and records results in `06.56-ACCEPTANCE.md` and `06.56-VALIDATION.md`.

### Strengths
- **End-to-end proof of `AC6` / `D-07` without mocks:** `06.56-07-PLAN.md:101` exercises an actual unsaved multiline edit + completion-checkbox toggle on `QuestionAnswerUpdateView`, opens and closes `Help` via Bootstrap's modal controls, verifies zero POST requests, unchanged server DB state, preserved URL/draft/checkbox values, focus restoration, and separate direct full-page Help rendering.
- **Non-vacuous evidence validation (`T-06.56-14`):** `06.56-07-PLAN.md:103` explicitly prohibits generic `{witness: true}` fixtures (currently used in `tests/browser/experimental-navigation.test.cjs:99`) from satisfying the new case-specific validator checks.
- **Comprehensive terminal gate:** `06.56-07-PLAN.md:140-165` runs 6-worker core and example pytest suites, `makemigrations --check --dry-run`, `npm test`, Node validator tests, Playwright `--case all`, fresh-wheel `check_experimental_install.py`, Django 4.2 and 5.2 compatibility checks, `mkdocs build --strict`, `ruff`, and `git diff --check`.

### Concerns

- **[HIGH] Pre-existing `'actions'` browser case in `tests/browser/experimental-navigation.cjs` hardcodes `['detail', 'update', 'review']` for the owner NavBar, and `action_urls()` in `experimental_navigation_server.py` assumes uniform keys across ViewSets**
  - **required_property:** Inherited browser cases in `tests/browser/experimental-navigation.cjs` must expect the new four-item owner NavBar (`['detail', 'preview', 'workflow', 'history']`), and `experimental_navigation_server.py` must reverse only the keys registered on each ViewSet (`preview`/`workflow`/`history` on `questionnaire_answer`; `help` on `page_answer` and `question_answer`).
  - **evidence:**
    1. `tests/browser/experimental-navigation.cjs:311-312` (inside the inherited `'actions'` case, which `06.56-07-PLAN.md:99` retains) asserts:
       ```javascript
       assert.deepEqual(await page.locator('.navigation-demo-owner nav a').evaluateAll(links => links.map(a => a.getAttribute('href'))),
           ['detail', 'update', 'review'].map(key => ready.urls.owner[key]));
       ```
       After Plan 03 replaces the owner NavBar items, this assertion fails immediately during `--case all`.
    2. `tests/browser/experimental_navigation_server.py:66-81` uses a single `action_urls(name, kwargs)` helper with `for key in ("detail", "update", "review")` for `"questionnaire_answer"`, `"page_answer"`, and `"question_answer"`. Adding `"preview"`, `"workflow"`, `"history"`, or `"help"` to a shared tuple would raise `NoReverseMatch` because `questionnaire_answer` has no `help` view and `page_answer`/`question_answer` have no `preview`/`workflow`/`history` views.
  - **fix_hint:** In Task 07.1, parameterize `action_urls(name, kwargs, keys=...)` per ViewSet in `experimental_navigation_server.py:66-81` (also exposing a second distinct question and `bob` or a readonly user) and update `tests/browser/experimental-navigation.cjs:311-312` to `['detail', 'preview', 'workflow', 'history']`.

- **[MEDIUM] Asynchronous Bootstrap `.modal.fade` hide lifecycle (`hidden.bs.modal`) before focus restoration in `modal.js` can cause false failures in `help-draft-preservation`**
  - **required_property:** Browser assertions checking focus return to the Help trigger after modal close (`06.56-07-PLAN.md:101`) must wait for Bootstrap's completed-hide lifecycle (`hidden.bs.modal` / `#cv-modal` hidden) rather than checking `document.activeElement` synchronously after clicking close or pressing `Escape`.
  - **evidence:** `src/crud_views/templates/crud_views/modal/shell.html:1` renders `<div class="modal fade" id="cv-modal" ...>`, and `src/crud_views/static/crud_views/js/modal.js:109-114` calls `cvModalRestore(target, session.modal)` inside `adapter.onHidden` (`hidden.bs.modal`), which fires only after Bootstrap's fade transition completes. Under normal motion (unlike the `reduced-motion` case at `experimental-navigation.cjs:562`), asserting `document.activeElement` immediately after `.btn-close` click or `Escape` races the fade transition.
  - **fix_hint:** In `help-draft-preservation` (`Task 07.1`), await `#cv-modal` reaching `aria-hidden="true"` / `:not(.show)` (e.g. `await page.locator('#cv-modal[aria-hidden="true"]').waitFor({state: 'attached'})`) before asserting `document.activeElement` is the Help trigger.

- **[MEDIUM] Terminal lint verification in Task 07.2 omits `ruff format --check` and omits several modified Python files from `ruff check`**
  - **required_property:** Phase-gate linting must match `.github/workflows/lint.yml` (`ruff format --check .` and `ruff check`) across all files modified in the phase so CI lint does not fail after phase completion.
  - **evidence:** `.github/workflows/lint.yml:18-19` runs `ruff format --check .` and `ruff check .` (and `CLAUDE.md:62` notes `ruff-format` is the pre-commit hook). `06.56-07-PLAN.md:162` runs only a manually enumerated `ruff check` command that omits `ruff format --check` completely and omits `tests/test1/conftest.py`, `tests/test1/test_alerts.py`, `tests/test1/test_button_classes.py` (modified in Plan 02), plus `tests/test1/test_button_classes_templates.py`, `tests/test1/test_theme_adoption_docs.py`, `settings_i18n.py`, and `noxfile.py` if touched.
  - **fix_hint:** Add `.venv/bin/python -m ruff format --check ...` (or `.venv/bin/python -m ruff check .` and `.venv/bin/python -m ruff format --check .`, since `pyproject.toml:127` already sets `extend-exclude = ["superpowers/**", ".planning/**"]`) to Task 07.2 `<verify>`.

- **[LOW] Task 07.1 `<verify>` runs syntax and unit-validator checks on `experimental-navigation.cjs` without running even `--case smoke` before Task 07.2**
  - **required_property:** New Playwright runner code in `tests/browser/experimental-navigation.cjs` and `experimental_navigation_server.py` should have a live execution check in the task that authors it (`07.1`), rather than discovering selector/server bugs during the documentation/evidence recording task (`07.2`).
  - **evidence:** `06.56-07-PLAN.md:109-114` runs only `node --test tests/browser/experimental-navigation.test.cjs` and `node --check tests/browser/experimental-navigation.cjs` (which does not syntax-check `tests/browser/experimental_navigation_server.py` or execute Playwright).
  - **fix_hint:** Add at least `python -m py_compile tests/browser/experimental_navigation_server.py` (or move the Playwright `--case all` run into Task 07.1 `<verify>` and reuse its fresh report in Task 07.2 if no files changed).

### Suggestions
- None beyond the severity-labeled concerns above.

### Risk Assessment
- **Effort/Scope:** Moderate (browser scenario expansion + full integrated verification run).
- **Verifiable Goal Coverage:** High; once the inherited `'actions'` owner-NavBar assertion (`experimental-navigation.cjs:311-312`), per-ViewSet `action_urls`, modal-hide wait, and `ruff format --check` are included, Task 07.2 provides complete, source-bound evidence across `AC1`–`AC6`, `D-01`–`D-07`, and `P56-01`–`P56-03`.

---

## Cross-Plan Comparisons & Dependency Ordering

1. **Wave ordering and write disjointness are sound:**
   - Wave 1 (`06.56-01`) performs the atomic package/runtime move so there is no broken intermediate import state and no temporary shim (`P56-03`).
   - Wave 2 (`06.56-02`) migrates test/harness consumers before behavioral changes begin.
   - Wave 3 (`06.56-03` and `06.56-04`) has **strictly disjoint `files_modified` sets** (`navigation_demo/*` vs `project/*` + `src/crud_views_experimental/apps.py` + `docs/*`), making parallel Wave 3 execution safe even after adding `docs/reference/{index,settings}.md` and `tests/test1/test_theme_adoption_docs.py` to `06.56-04`.
   - Wave 4 (`06.56-05`) properly depends on `06.56-03` because both modify `examples/bootstrap5/navigation_demo/views.py` and `examples/bootstrap5/navigation_demo/tests.py`.
   - Wave 5 (`06.56-06`) joins `06.56-04` and `06.56-05` before compiling the final German example catalog and freezing `docs/development/stability.md` + archive manifests.
   - Wave 6 (`06.56-07`) runs integrated browser, wheel, compatibility, docs, and lint gates last.

2. **Cross-plan blind spots caused by narrow `-k` / file-subset verification in Waves 2–5:**
   - Four existing repository files that directly reference the moved experimental navigation surfaces are **completely unowned across all seven plans**:
     1. `tests/test1/test_button_classes_templates.py` (fails in Wave 6 `pytest tests` — belongs in `06.56-02`)
     2. `examples/bootstrap5/project/test_navigation_logging.py` (crashes Wave 6 example `pytest` collection — belongs in `06.56-02`)
     3. `docs/reference/index.md` and `docs/reference/settings.md` (break `test_experimental_navigation_docs.py` in Wave 3 and `mkdocs build --strict` in Wave 5/6 — belong in `06.56-04`)
     4. `tests/test1/test_theme_adoption_docs.py` (fails in Wave 6 `pytest tests` and `nox -s crispy_floor` — belongs in `06.56-04`)
   - In addition, `settings_i18n.py`, `taskfile.yaml`, and `docs/development/i18n.md` omit `crud_views_experimental` despite `06.56-01` adding `src/crud_views_experimental/locale/de/LC_MESSAGES/django.{po,mo}`.

---

## Overall Assessment

- **Architectural & Maintainability Verdict:** **Strong alignment with `CLAUDE.md` and Issue #425.** The seven-plan decomposition reuses existing `AppConfig.crud_views_button_class_defaults` discovery, `CrudViewNavBarMixin`, `check_link_access`, `ObjectDetailViewPermissionRequired`, and the stock `X-CV-Modal` partial/shell without introducing unnecessary abstractions, extra settings, or compatibility shims. All ten settled decisions (`D-01`–`D-07`, `P56-01`–`P56-03`) and all six acceptance criteria (`AC1`–`AC6`) have explicit implementation and verification owners.
- **Readiness Verdict:** **Revise before execution to close 7 HIGH and 10 MEDIUM source-verified gaps.** None of the findings require redesigning the architecture or adding plans; all are bounded file-list, test-sync, and `CrudView` attribute corrections (`test_button_classes_templates.py`, `test_navigation_logging.py`, `docs/reference/{index,settings}.md`, `test_theme_adoption_docs.py`, `/crud_views_experimental/navigation/tree.js` URL matching, Help button icon/label + header i18n, `test_experimental_navigation_inventory.py` locale/tag-library reconciliation, and `experimental-navigation.cjs` `'actions'` NavBar update) that prevent guaranteed test/build failures during Waves 2–6.



---


## Consensus Summary


### Agreed Strengths

Fable, Grok and Gemini independently confirm that the bounded design fits the existing source: AppConfig already owns the experimental check/default registration; the default registry can discover the new app; `_TOP_TEMPLATE` is the path-sensitive renderer seam; the owner NavBar already distinguishes descendant edits; Help can reuse guarded ObjectDetail targets and the existing modal/focus adapter. The plans preserve the settled Bootstrap text treatment, saved-answer Q&A Preview, direct migration, and existing access/result-reuse paths.

### Agreed Concerns

The three omitted live test consumers are one migration gap (R1), including their default-count/ownership assertions. The two unassigned guide backlinks are a second gap (R2). Grok's additional terminal-suite HIGH repeats those underlying omissions and is not counted again. Fable rates the backlink gap MEDIUM while Grok rates it HIGH; their evidence materially overlaps and independently checked source confirms the gap.

### Divergent Views and Scope

The remaining accepted findings are narrow verification or maintenance changes, not a request for a new navigation/modal framework or a new phase scope. Fable proposes earlier browser execution and coverage of the shared dropdown section slot; Grok finds the central example composition otherwise low risk. Their detailed notes remain verbatim below and in the raw evidence files.

The review does not reopen the approved active text without underline, Q&A presentation, direct move without aliases, or absence of real workflow/history persistence. Mechanical file counts alone are not elevated to new findings.

### Lower-severity notes already covered or not actionable

The entries below are evidence dispositions, not deferrals of required implementation. Accepted actionable notes remain in the structured findings. A note is excluded here only when its invariant is already executable in a PLAN or when it asserts an additional requirement unsupported by the approved scope.

| Reviewer note | Disposition and executable coverage |
|---|---|
| Fresh installation before donor site-packages; all project origins | 01.1 already requires every loaded package/template/static origin inside the fresh installation and fails on any mismatch, together with independent archive guards. Fresh-first ordering is an implementation route to that existing property. |
| Import API while forgetting INSTALLED_APPS should get a special clear failure | No new special diagnostic is an approved requirement. 01.1/01.2 require safe imports and inert declarations while Django discovery is opt-in. The existing missing-template/configuration behavior is not a demonstrated defect. |
| Force uv `--python sys.executable` for a no-dependencies target install | No incompatible interpreter/wheel-tag failure was demonstrated for this pure Python package and the recorded Python 3.12 donor. Origin and subprocess failure checks are already required by 01.1. Advisory implementation option only. |
| PO/MO manifest membership is ambiguous | 01.2 requires the new catalogue members before its commit if necessary; 06.3 explicitly requires root/AppConfig/tag initializer/PO/MO members in both archives and preserves exact equality/mutation checks. No unresolved membership choice remains. |
| Plan 02 lists settings.py as a must-have despite activation in 01 | It is a dependency artifact, not a second file writer: settings.py is absent from 02's files_modified and task file lists; 02's planning contract explicitly says activation moved in 01.1. |
| Name Preview loop variable page_answer rather than page | The action scopes a PageAnswer queryset and uses the existing provider's ancestor pattern; 03.2 explicitly tests known_ancestors. Naming preference is not a missing invariant. |
| Existing browser/i18n expectations temporarily red between waves | The producing/reconciliation owners are already ordered: four sections in 03, browser scenarios in 07.1, translations in 06.2, and final acceptance in 07.2. The real-browser feedback gap is retained separately as R5; interim incompleteness is not counted again. |
| Re-run a migration reference grep | One possible completion check for R1/R2, not a separate finding. Historical text and the intentionally unchanged logger identifier need distinct treatment. |
| Page custom action denial should omit otherwise readable child rows | 03.1 explicitly omits denied page branches; 03.2 covers per-target custom access denial and absence of denied labels/text. This conservative policy is already assigned and testable. |
| Exact two-query Preview projection | 03.2 explicitly counts the two-query projection separately from navigation/auth work. The proposed warm-cache technique is an implementation detail of that check. |
| Explicitly update catalogue group-key/DocRef equality assertions | 04.1 owns project/tests.py, adds catalogue/group assertions, updates the DocRef, and runs its navigation/group/catalogue selection. The new group and reciprocal target are already required. |
| Live hosted documentation link is unavailable before release | 04.2 requires structural reciprocal target/anchor checks; 07.2 explicitly leaves external deployment state unclaimed. No deployment is authorized by this phase. |
| Denied modal requests may navigate rather than render an in-modal denial | 05.2 already verifies the direct/modal HTTP response and non-disclosure; 07.1 uses authorized modal requests. No browser denial-state implementation or claim is planned. |
| Help might show its own active context action | This is existing action-list behavior; no approved decision requires hiding that action on the Help page. No defect or scope change is established. |
| Assert update cv_modal stays false | 05.1 expressly keeps UpdateView regular and its acceptance rejects conversion into a modal form; 07.1 verifies the ordinary edit form and unchanged draft/URL/no POST. |
| Use a different Breaking-entry policy for an unreleased API | The reviewer explicitly labels this a maintainer choice, not a defect. The approved direct migration and paired guidance remain in force; R7 concerns contradictory current text, not the chosen heading. |
| Update stability's old nine-route sentence | 06.3 already assigns the exact final example surface, explicitly including Preview and Help additions in existing categories. This detail belongs to that existing reconciliation. |
| Explicitly name unrun installed-nox, recorder-enabled, crispy-floor suites | 07.2 requires exact commands/results and explicitly unclaimed matrix/runtime limits. No unrun suite is credited by this review, and no extra broad suite is imposed. |

### Consensus gating

Only reviews actually completed count as reviewing voices. A newly raised HIGH asserted by one voice is classified by its claim, not by whether it has a citation. R1 is corroborated by two HIGHs; R2's existence-class HIGH is materially corroborated by the second review and direct source inspection. The duplicate terminal-gate HIGH is folded into R1/R2. None of the three completed reviewers opens with a discount marker. No HIGH is suppressed or silently discarded. INFO-only source-index limitations and cross-artifact status limitations do not add actionable counts.


### Gemini integration and HIGH reconciliation

Gemini completed all seven plan sections with source citations before the second user deadline; no timeout, cancellation, retry or replacement occurred. It corroborates R1/R2 and translation-workflow, existing-i18n, unreleased-link and lint gaps. Its new Help-presentation HIGH is R11. R11 is a judgment-class finding from an undiscounted review and therefore counts even without another reviewer; its inherited labels/icon are also confirmed directly. The blank-icon W292 branch is a warning about an invalid fix, not a claim that the current plan already specifies a blank icon.

Three other Gemini HIGH claims describe pre-migration code that the existing executable plans already explicitly require changing. They are retained verbatim in its review and excluded as already covered, not suppressed by the consensus gate:

| Gemini HIGH | Existing executable PLAN coverage |
|---|---|
| Old tree.js URL suffix/hash sentinel | 02.2 explicitly updates delivered asset assertions, validator fixtures and source hash roots, requires actual moved asset URLs, and says **Do not retain obsolete old-asset sentinel URLs**. Its self-test command verifies those fixtures. The exact suffix is an implementation location within an already-assigned change. |
| Locale/tag-library archive inventory disagreement | 06.3 explicitly updates the scanner and all mutation fixtures, reconciles the final app-owned surface and translated catalogue ownership, requires root/AppConfig/tag initializer/PO/MO members in both archives, preserves exact equality, rejects missing/stale/unclassified members and tests both archive forms. The locale kind and disjoint classification are implementation routes to those already-required properties. |
| Old inherited actions case / uniform server keys | 07.1 explicitly exposes reversed owner preview/workflow/history and child help URLs, retains inherited scenario coverage, requires four ordered same-owner links and updates exact mappings/cardinality. Keeping scenario coverage does not instruct preserving stale three-link expectations. No new contract is needed; R5/R14 separately capture actual focused-verification omissions. |

Additional Gemini notes already covered or not defects:

- Negative old-prefix sys.modules guards and subprocess app/default counts: 02.1 explicitly migrates embedded subprocess source strings, enables app-dependent cases, preserves declaration-only cases and mutation strength; 04.2 similarly updates fresh-process recipe setups and actual new-location imports. These are assigned executable changes.
- Catalogue check ordering and underline absence: 04.1 owns catalogue assertions and explicitly requires active class **without underline class**, preserving unrelated ordering. The permissive old helper must satisfy that new assertion; it is not accepted unchanged.
- Reciprocal docs/heading-slug test: 04.2 preserves the existing anchors and entire guide, updates the precise DocRef, and adds a precise reciprocal assertion. A hypothetical additional index DocRef is not planned. The established example link test is also in the final example suite.
- Empty allowed page versus all-denied children: 03.1/03.2 already assign empty/read-filtered readable copy, no-question tests and omission of denied labels. The visual choice for an allowed empty page is delegated implementation detail; no inaccessible placeholder may be added.
- Dynamic Help heading extraction: the plan calls for the existing translated header mechanism and escaping; it does not prescribe a blocktranslate string embedded in Python. A gettext-marked template-code literal using the known object field is compatible with that mechanism. The hypothesized unextractable implementation is not a planned defect, and no new shared mixin/template is imposed.
- Shared context-action mutation: 05.1 restricts additions to participating page/question views and preserves the four owner sections; it does not instruct in-place mutation of settings lists. The independent source-panel synchronization gap is retained as R14.

After deduplication there are **3 current HIGH findings** (R1, R2, R11) and **13 actionable MEDIUM/LOW findings**. No HIGH is tagged single-reviewer/unconfirmed: the only single-reviewer current HIGH, R11, is judgment-class and fully weighted under the specified gate. The source-index limitations remain INFO only.


### Actionable Findings


The invariant, evidence, and severity are binding. Each fix hint is one nonbinding route; an equally effective smaller correction satisfies the finding.


#### R1 — HIGH — Every live consumer of the moved import/default ownership has an assigned migration task, and current default-count documentation agrees with app activation.


Plans: 06.56-02, 06.56-04.

Evidence: No PLAN names tests/test1/test_button_classes_templates.py, tests/test1/test_theme_adoption_docs.py, or examples/bootstrap5/project/test_navigation_logging.py. Their current code pins CrudViewsConfig default ownership (test_button_classes_templates.py:64-66,201-205; test_theme_adoption_docs.py:39-46,427-444) or imports crud_views.experimental.navigation (test_navigation_logging.py:13). Removing the old module and moving defaults makes these consumers fail the terminal suites. The published 160/178 phrases also require distinguishing experimental-app enablement.

Example fix (nonbinding): Assign the three files and focused checks to the migration task; update owner/literal allowances, explicit app setup, default-count prose and logger test import while preserving the logger string. This is one grouped migration finding, including the duplicate terminal-gate concern.


#### R2 — HIGH — Every current reference backlink to the removed guide resolves through the supported Experimental documentation location.


Plans: 06.56-04.

Evidence: docs/reference/index.md:36 and settings.md:22,35,47 link experimental_navigation.md, while plan 04 deletes that guide and owns only buttons.md/theme.md/javascript.md among these backlinks. Neither index.md nor settings.md is assigned anywhere. test_experimental_navigation_docs.py:341-346 explicitly checks all five pages; the strict docs build also exposes the removed target.

Example fix (nonbinding): Include the two reference pages in 04.2 and retarget their links plus the existing exact-link assertions.


#### R3 — MEDIUM — The maintained translation extraction/compilation workflow and its documentation include every shipped catalogue after the app move.


Plans: 06.56-01, 06.56-06.

Evidence: taskfile.yaml:6,106-108 enumerates only the five old packages for extraction; settings_i18n.py:11-19 omits crud_views_experimental; docs/development/i18n.md:15-23,58-80 documents only those five. The plans create the new PO/MO but assign none of these maintenance inputs. The taskfile evidence independently confirms the actual extraction omission beyond Fable's initially uninspected settings citation.

Example fix (nonbinding): Assign the bounded taskfile/settings/i18n-guide enrollment alongside the catalogue move and validate the declared package list without adding a translation framework.


#### R4 — MEDIUM — The effects of changing the shared top-navigation section class are explicitly covered for both the closed containing toggle and its other rendered consumers.


Plans: 06.56-04, 06.56-07.

Evidence: navbar.html:4,6,9 uses experimental-navigation-top:link-section for top links, toggles, and dropdown entries/group spans. Replacing underline with active also makes containing dropdown entries render dropdown-item active. Plans 04.1/07.1 explicitly inspect the closed toggle but do not cover the open dropdown consequence.

Example fix (nonbinding): Add a focused server assertion and an open-dropdown observation/manual acceptance note for the inherited slot behavior, preserving the settled Bootstrap choice and ARIA distinction; no new class key is required.


#### R5 — MEDIUM — The migrated browser server and new browser scenarios receive a real execution check at the producing task boundary before they are described as working.


Plans: 06.56-02, 06.56-07.

Evidence: 02.2 changes experimental_navigation_server.py import/template/static-marker paths but verifies only JS tests and validator self-tests. 07.1 writes six real-browser scenarios but checks only validator tests and node --check; their first real execution is 07.2, whose files are evidence documents. The existing runner still pins the old three owner links at experimental-navigation.cjs:311-312 until 07.1.

Example fix (nonbinding): Use the existing smoke case after the path migration and move the single final all-case run to the browser-producing task boundary; the terminal evidence task can record the same unchanged-source receipt instead of duplicating a broad run.


#### R6 — MEDIUM — Existing German navigation expectations and exact PO source-line occurrences are reconciled with the changed views and four owner sections.


Plans: 06.56-06.

Evidence: examples/bootstrap5/test_i18n.py:372 still requires View in navigation_demo/views.py; :417-422 checks exact occurrence line numbers, and :473 requires the old three German owner labels. Plan 06.2 owns these files but directs new strings/tests and correct occurrence paths without explicitly assigning removal/retargeting of these existing expectations and line-exact records after plans 03/05.

Example fix (nonbinding): Make 06.2 explicitly resync all affected existing occurrence line numbers and update the removed View/old-owner-row assertions as well as adding new translation cases.


#### R7 — MEDIUM — Current unreleased release notes expose the new supported import and guide rather than leaving contradictory adoption instructions.


Plans: 06.56-06.

Evidence: CHANGELOG.md:3 places the #423 Added entry under Unreleased; :736 names crud_views.experimental.navigation and :748 links the deleted guide. Plan 06.1 assigns a new Breaking/migration entry and broad current-release guidance, but does not explicitly identify this existing unreleased entry for amendment; the historical-text allowance must not be used for it.

Example fix (nonbinding): Explicitly amend the existing Unreleased #423 Added paragraph and link within 06.1 while leaving released history and before/after migration examples intact.


#### R8 — LOW — Maintained developer package and documentation-navigation inventories reflect the new bundled app and docs section.


Plans: 06.56-06.

Evidence: CLAUDE.md:7-13 says five apps; AGENTS.md is a symlink to that file. scripts/check_dist.py:31 says five packages, and mkdocs.yml:3 describes the old .pages navigation owners. Plans do not own CLAUDE.md or mkdocs.yml or explicitly reconcile this inventory metadata.

Example fix (nonbinding): Assign the small developer-guide and navigation comment updates alongside release/docs reconciliation; update the symlink target only once.


#### R9 — MEDIUM — The final verification includes the project's declared Ruff format gate and checks all phase-modified Python files.


Plans: 06.56-07.

Evidence: .planning/PROJECT.md:189 names ruff check and ruff format --check. Task 07.2 supplies only a scoped ruff check and omits changed tests/test1/conftest.py, test_alerts.py and test_button_classes.py from that scope. A formatting commit hook is not evidence that the specified check covered the final phase tree.

Example fix (nonbinding): Include format --check and derive a bounded Ruff scope from the complete phase-modified Python set, including files added by the migration revisions.


#### R10 — LOW — Whitespace verification covers the phase-owned final working-tree changes as well as already committed changes.


Plans: 06.56-07.

Evidence: 07.2 runs git diff --check 376c363557f1b11fd0f874c1b45ac07cfd4f6ae9..HEAD while creating/editing ACCEPTANCE.md and VALIDATION.md. That range excludes those uncommitted outputs at verification time.

Example fix (nonbinding): Also check the staged/unstaged phase-owned diff, or perform the range check at a point where the intended outputs are included; do not sweep unrelated user edits into this gate.


#### R11 — HIGH — Each instance Help action is identifiable as Help in the existing context toolbar and has a valid presentation under the configured label mode.


Plans: 06.56-05.

Evidence: 05.1 copies the detail-sibling composition and specifies key/path/modal/property/content/header, but omits the action label/short-label/icon configuration. DetailView at src/crud_views/lib/views/detail.py:16-19 supplies Detail labels and the detail eye icon; the example keeps the icon-only context floor (project/settings.py:166-168). The planned Help targets therefore inherit the same Detail presentation unless explicitly configured. An unregistered help icon or blank icon is not a valid correction under strict icon-only rendering.

Example fix (nonbinding): Specify translated Help action/short labels and a valid icon or supported label mode on the two Help classes, then assert their context links are identifiable as Help without changing stable toolbar infrastructure.


#### R12 — LOW — Task read_first prerequisites exist before the task starts, or are explicitly identified as outputs to read after creation.


Plans: 06.56-01.

Evidence: 01.1 read_first lists src/crud_views_experimental/navigation/__init__.py at plan line 204, although line 122 declares it a new file produced by that same task. The existing move source is already listed at line 190.

Example fix (nonbinding): Read the existing source as the prerequisite and move the destination inspection after the relocation.


#### R13 — MEDIUM — The native-attribute guard continues scanning actual moved experimental templates, not only an updated allowance fixture.


Plans: 06.56-02.

Evidence: tests/test1/test_alerts.py:23,390-392 scans only src/crud_views/templates. Task 02.1 changes the experimental allowlist owner/path but does not explicitly expand that production scan to src/crud_views_experimental/templates. The relocated templates could stop being scanned while fixture mutation tests still pass.

Example fix (nonbinding): Assign the new template-root scan alongside the exact allowance update and retain a negative test that exercises the actual shipped experimental root.


#### R14 — MEDIUM — The exact example source-panel inventory and its registered-view coverage are synchronized and verified when new section/Help templates and routes are added.


Plans: 06.56-03, 06.56-05.

Evidence: navigation_demo/tests.py:608-634 hardcodes the existing ten EXAMPLE_SOURCE_FILES and old owner/child view keys. Plans 03/05 add four content partials and new keys, but their focused -k selections exclude this inventory and the source-panel render tests, and their actions do not explicitly reconcile the old tuple/key assertions.

Example fix (nonbinding): Assign the existing inventory/key assertions to the producing tasks and add their focused selectors to verification; a new test harness is unnecessary.


#### R15 — MEDIUM — The four owner destinations preserve the established label-only NavBar presentation and make their section content identifiable while retaining the shared owner header.


Plans: 06.56-03.

Evidence: Current NavItems explicitly use icon="" (navigation_demo/views.py:52-54). Omission falls back to the detail eye icon (navbar.py:114-116; detail.py:19). The new sibling declaration instructions specify keys/action labels/content but do not preserve that explicit icon setting or distinguish the section content header from the generic detail header.

Example fix (nonbinding): Retain icon="" on the four NavItems and specify distinct translated section headings through the existing header/content mechanism, preserving the shared QuestionnaireAnswer anchor/header.


#### R16 — MEDIUM — The Help focus-return assertion observes completion of the asynchronous modal hide lifecycle.


Plans: 06.56-07.

Evidence: The stock shell uses modal fade, and modal.js:109-113 restores the opener only inside adapter.onHidden. 07.1 describes closing and asserting focus but does not state the lifecycle wait, leaving a race between the assertion and Bootstrap transition completion.

Example fix (nonbinding): Wait for the existing completed-hide/hidden state before checking focus, draft and URL; do not modify the modal adapter or use arbitrary sleeps.


### Structured Findings


```yaml

issues:

  - id: "R1"

    severity: "HIGH"

    plans: ["06.56-02", "06.56-04"]

    required_property: "Every live consumer of the moved import/default ownership has an assigned migration task, and current default-count documentation agrees with app activation."

    evidence: "No PLAN names tests/test1/test_button_classes_templates.py, tests/test1/test_theme_adoption_docs.py, or examples/bootstrap5/project/test_navigation_logging.py. Their current code pins CrudViewsConfig default ownership (test_button_classes_templates.py:64-66,201-205; test_theme_adoption_docs.py:39-46,427-444) or imports crud_views.experimental.navigation (test_navigation_logging.py:13). Removing the old module and moving defaults makes these consumers fail the terminal suites. The published 160/178 phrases also require distinguishing experimental-app enablement."

    reviewers: ["fable-review", "grok-review", "gemini-review"]

    classification: "existence-class, corroborated and direct-source-confirmed"

    fix_hint: "Assign the three files and focused checks to the migration task; update owner/literal allowances, explicit app setup, default-count prose and logger test import while preserving the logger string. This is one grouped migration finding, including the duplicate terminal-gate concern."

  - id: "R2"

    severity: "HIGH"

    plans: ["06.56-04"]

    required_property: "Every current reference backlink to the removed guide resolves through the supported Experimental documentation location."

    evidence: "docs/reference/index.md:36 and settings.md:22,35,47 link experimental_navigation.md, while plan 04 deletes that guide and owns only buttons.md/theme.md/javascript.md among these backlinks. Neither index.md nor settings.md is assigned anywhere. test_experimental_navigation_docs.py:341-346 explicitly checks all five pages; the strict docs build also exposes the removed target."

    reviewers: ["grok-review", "fable-review", "gemini-review"]

    classification: "existence-class, Grok HIGH materially corroborated by Fable MEDIUM and direct source"

    fix_hint: "Include the two reference pages in 04.2 and retarget their links plus the existing exact-link assertions."

  - id: "R3"

    severity: "MEDIUM"

    plans: ["06.56-01", "06.56-06"]

    required_property: "The maintained translation extraction/compilation workflow and its documentation include every shipped catalogue after the app move."

    evidence: "taskfile.yaml:6,106-108 enumerates only the five old packages for extraction; settings_i18n.py:11-19 omits crud_views_experimental; docs/development/i18n.md:15-23,58-80 documents only those five. The plans create the new PO/MO but assign none of these maintenance inputs. The taskfile evidence independently confirms the actual extraction omission beyond Fable's initially uninspected settings citation."

    reviewers: ["fable-review", "gemini-review"]

    fix_hint: "Assign the bounded taskfile/settings/i18n-guide enrollment alongside the catalogue move and validate the declared package list without adding a translation framework."

  - id: "R4"

    severity: "MEDIUM"

    plans: ["06.56-04", "06.56-07"]

    required_property: "The effects of changing the shared top-navigation section class are explicitly covered for both the closed containing toggle and its other rendered consumers."

    evidence: "navbar.html:4,6,9 uses experimental-navigation-top:link-section for top links, toggles, and dropdown entries/group spans. Replacing underline with active also makes containing dropdown entries render dropdown-item active. Plans 04.1/07.1 explicitly inspect the closed toggle but do not cover the open dropdown consequence."

    reviewers: ["fable-review"]

    fix_hint: "Add a focused server assertion and an open-dropdown observation/manual acceptance note for the inherited slot behavior, preserving the settled Bootstrap choice and ARIA distinction; no new class key is required."

  - id: "R5"

    severity: "MEDIUM"

    plans: ["06.56-02", "06.56-07"]

    required_property: "The migrated browser server and new browser scenarios receive a real execution check at the producing task boundary before they are described as working."

    evidence: "02.2 changes experimental_navigation_server.py import/template/static-marker paths but verifies only JS tests and validator self-tests. 07.1 writes six real-browser scenarios but checks only validator tests and node --check; their first real execution is 07.2, whose files are evidence documents. The existing runner still pins the old three owner links at experimental-navigation.cjs:311-312 until 07.1."

    reviewers: ["fable-review", "gemini-review"]

    fix_hint: "Use the existing smoke case after the path migration and move the single final all-case run to the browser-producing task boundary; the terminal evidence task can record the same unchanged-source receipt instead of duplicating a broad run."

  - id: "R6"

    severity: "MEDIUM"

    plans: ["06.56-06"]

    required_property: "Existing German navigation expectations and exact PO source-line occurrences are reconciled with the changed views and four owner sections."

    evidence: "examples/bootstrap5/test_i18n.py:372 still requires View in navigation_demo/views.py; :417-422 checks exact occurrence line numbers, and :473 requires the old three German owner labels. Plan 06.2 owns these files but directs new strings/tests and correct occurrence paths without explicitly assigning removal/retargeting of these existing expectations and line-exact records after plans 03/05."

    reviewers: ["fable-review", "gemini-review"]

    fix_hint: "Make 06.2 explicitly resync all affected existing occurrence line numbers and update the removed View/old-owner-row assertions as well as adding new translation cases."

  - id: "R7"

    severity: "MEDIUM"

    plans: ["06.56-06"]

    required_property: "Current unreleased release notes expose the new supported import and guide rather than leaving contradictory adoption instructions."

    evidence: "CHANGELOG.md:3 places the #423 Added entry under Unreleased; :736 names crud_views.experimental.navigation and :748 links the deleted guide. Plan 06.1 assigns a new Breaking/migration entry and broad current-release guidance, but does not explicitly identify this existing unreleased entry for amendment; the historical-text allowance must not be used for it."

    reviewers: ["grok-review", "gemini-review"]

    fix_hint: "Explicitly amend the existing Unreleased #423 Added paragraph and link within 06.1 while leaving released history and before/after migration examples intact."

  - id: "R8"

    severity: "LOW"

    plans: ["06.56-06"]

    required_property: "Maintained developer package and documentation-navigation inventories reflect the new bundled app and docs section."

    evidence: "CLAUDE.md:7-13 says five apps; AGENTS.md is a symlink to that file. scripts/check_dist.py:31 says five packages, and mkdocs.yml:3 describes the old .pages navigation owners. Plans do not own CLAUDE.md or mkdocs.yml or explicitly reconcile this inventory metadata."

    reviewers: ["fable-review"]

    fix_hint: "Assign the small developer-guide and navigation comment updates alongside release/docs reconciliation; update the symlink target only once."

  - id: "R9"

    severity: "MEDIUM"

    plans: ["06.56-07"]

    required_property: "The final verification includes the project's declared Ruff format gate and checks all phase-modified Python files."

    evidence: ".planning/PROJECT.md:189 names ruff check and ruff format --check. Task 07.2 supplies only a scoped ruff check and omits changed tests/test1/conftest.py, test_alerts.py and test_button_classes.py from that scope. A formatting commit hook is not evidence that the specified check covered the final phase tree."

    reviewers: ["fable-review", "gemini-review"]

    fix_hint: "Include format --check and derive a bounded Ruff scope from the complete phase-modified Python set, including files added by the migration revisions."

  - id: "R10"

    severity: "LOW"

    plans: ["06.56-07"]

    required_property: "Whitespace verification covers the phase-owned final working-tree changes as well as already committed changes."

    evidence: "07.2 runs git diff --check 376c363557f1b11fd0f874c1b45ac07cfd4f6ae9..HEAD while creating/editing ACCEPTANCE.md and VALIDATION.md. That range excludes those uncommitted outputs at verification time."

    reviewers: ["fable-review"]

    fix_hint: "Also check the staged/unstaged phase-owned diff, or perform the range check at a point where the intended outputs are included; do not sweep unrelated user edits into this gate."

  - id: "R11"

    severity: "HIGH"

    plans: ["06.56-05"]

    required_property: "Each instance Help action is identifiable as Help in the existing context toolbar and has a valid presentation under the configured label mode."

    evidence: "05.1 copies the detail-sibling composition and specifies key/path/modal/property/content/header, but omits the action label/short-label/icon configuration. DetailView at src/crud_views/lib/views/detail.py:16-19 supplies Detail labels and the detail eye icon; the example keeps the icon-only context floor (project/settings.py:166-168). The planned Help targets therefore inherit the same Detail presentation unless explicitly configured. An unregistered help icon or blank icon is not a valid correction under strict icon-only rendering."

    reviewers: ["gemini-review"]

    classification: "judgment-class, single source-cited reviewer; direct source confirms inherited presentation; counts without corroboration"

    fix_hint: "Specify translated Help action/short labels and a valid icon or supported label mode on the two Help classes, then assert their context links are identifiable as Help without changing stable toolbar infrastructure."

  - id: "R12"

    severity: "LOW"

    plans: ["06.56-01"]

    required_property: "Task read_first prerequisites exist before the task starts, or are explicitly identified as outputs to read after creation."

    evidence: "01.1 read_first lists src/crud_views_experimental/navigation/__init__.py at plan line 204, although line 122 declares it a new file produced by that same task. The existing move source is already listed at line 190."

    reviewers: ["gemini-review"]

    fix_hint: "Read the existing source as the prerequisite and move the destination inspection after the relocation."

  - id: "R13"

    severity: "MEDIUM"

    plans: ["06.56-02"]

    required_property: "The native-attribute guard continues scanning actual moved experimental templates, not only an updated allowance fixture."

    evidence: "tests/test1/test_alerts.py:23,390-392 scans only src/crud_views/templates. Task 02.1 changes the experimental allowlist owner/path but does not explicitly expand that production scan to src/crud_views_experimental/templates. The relocated templates could stop being scanned while fixture mutation tests still pass."

    reviewers: ["gemini-review"]

    fix_hint: "Assign the new template-root scan alongside the exact allowance update and retain a negative test that exercises the actual shipped experimental root."

  - id: "R14"

    severity: "MEDIUM"

    plans: ["06.56-03", "06.56-05"]

    required_property: "The exact example source-panel inventory and its registered-view coverage are synchronized and verified when new section/Help templates and routes are added."

    evidence: "navigation_demo/tests.py:608-634 hardcodes the existing ten EXAMPLE_SOURCE_FILES and old owner/child view keys. Plans 03/05 add four content partials and new keys, but their focused -k selections exclude this inventory and the source-panel render tests, and their actions do not explicitly reconcile the old tuple/key assertions."

    reviewers: ["gemini-review"]

    fix_hint: "Assign the existing inventory/key assertions to the producing tasks and add their focused selectors to verification; a new test harness is unnecessary."

  - id: "R15"

    severity: "MEDIUM"

    plans: ["06.56-03"]

    required_property: "The four owner destinations preserve the established label-only NavBar presentation and make their section content identifiable while retaining the shared owner header."

    evidence: "Current NavItems explicitly use icon=\"\" (navigation_demo/views.py:52-54). Omission falls back to the detail eye icon (navbar.py:114-116; detail.py:19). The new sibling declaration instructions specify keys/action labels/content but do not preserve that explicit icon setting or distinguish the section content header from the generic detail header."

    reviewers: ["gemini-review"]

    fix_hint: "Retain icon=\"\" on the four NavItems and specify distinct translated section headings through the existing header/content mechanism, preserving the shared QuestionnaireAnswer anchor/header."

  - id: "R16"

    severity: "MEDIUM"

    plans: ["06.56-07"]

    required_property: "The Help focus-return assertion observes completion of the asynchronous modal hide lifecycle."

    evidence: "The stock shell uses modal fade, and modal.js:109-113 restores the opener only inside adapter.onHidden. 07.1 describes closing and asserting focus but does not state the lifecycle wait, leaving a race between the assertion and Bootstrap transition completion."

    reviewers: ["gemini-review"]

    fix_hint: "Wait for the existing completed-hide/hidden state before checking focus, draft and URL; do not modify the modal adapter or use arbitrary sleeps."

```


## Verification coverage


Source grounding used the deterministic `drift-guard authority --raw` result: **intel**. The map `.planning/intel/api-map.json` is absent, and `API-SURFACE.md:5-6` explicitly says its zero entries are unknown, not absent. Therefore none of the Python/API signatures is credited as authority-verified.

The [source-grounding ledger](.review-inputs/cycle1-gsd-review-UcQ6Gw/source-grounding.json) enumerates all 223 extracted references from the seven plans, by kind, with every occurrence linked to its exact quoted plan line. **59 explicitly produced paths/symbols are excluded as new; 164 references are UNCHECKABLE under the effective authority.** Direct read-only source/path inspection corroborates 159 of the latter separately; it does not upgrade the authority result or prove signatures. No symbol was declared missing from an empty index.

The seam `drift-guard severity --status UNCHECKABLE --authority intel` returned `severity=INFO, hardBlock=false`. All uncheckable entries and reasons are individually recorded in the ledger. The five references without direct bounded-source corroboration are the external tooling symbol `projectProhibitions` and CLI flags `--offline`, `--out-dir`, `--no-deps`, `--dry-run`; these are not treated as missing. Existing signatures, dynamic ORM descriptors, external CLI semantics, runtime behavior, installation success, browser behavior, and unexecuted tests are not verified by this review.

Independent exact source quotes supporting reviewer concerns are in [reviewer-claim-evidence.json](.review-inputs/cycle1-gsd-review-UcQ6Gw/reviewer-claim-evidence.json). These support the existence/ownership conclusions without pretending the unsupported intel adapter resolved Python.

### Cross-artifact fact drift


The [cross-artifact ledger](.review-inputs/cycle1-gsd-review-UcQ6Gw/cross-artifact-drift.json) compares ROADMAP success criteria with must-have truths, ROADMAP requirement assignment with plan requirement references, and CONTEXT domain/decision terms with task usage. No eligible contradiction was found. All six success criteria are represented; `requirements: []` agrees with no assigned global IDs. Added truths and wording differences are not drift.

The phase-status seam returned **uncheckable / phase_not_in_roadmap** for `06.56`, although `roadmap.get-phase 06.56` resolves the phase. This axis is recorded as uncheckable, not consistent or drifted; no manual replacement verdict or completion claim was invented. The historical roadmap sentence leaving menu styling open is not an eligible cross-artifact comparison pair; the locked P56-01 decision and implementing plans agree. No drift finding contributes to convergence counts.


### Recommendation


Revise the assigned consumer/doc migrations and the retained lower-severity findings, then rerun the configured external review. Preserve the approved architecture and scope. No implementation, deployment, merge, or product-test success is claimed here.
