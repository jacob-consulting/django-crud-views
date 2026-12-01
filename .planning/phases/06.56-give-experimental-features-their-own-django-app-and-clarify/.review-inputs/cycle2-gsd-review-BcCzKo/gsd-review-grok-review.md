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
