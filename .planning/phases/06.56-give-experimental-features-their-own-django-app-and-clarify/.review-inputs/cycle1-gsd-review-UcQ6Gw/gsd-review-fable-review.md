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
