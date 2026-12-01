# Cross-AI Plan Review — Phase 06.56 — Cycle 3 (700f2d81)

**Verdict: plan-level sign-off.** R17–R19 are closed in executable PLAN content, the R1–R16 fixes are intact, and I found no HIGH, MEDIUM or LOW concern in any of the seven plans. I have four non-binding INFO notes. Product execution has not happened and nothing below certifies it.

**How I checked.** Read-only inspection of the checkout at HEAD `700f2d81`. I ran no test suites and did not run `manage.py check`. One limit: the harness refused a textual `git diff 421b04b1..700f2d81`, so I confirmed R1–R16 through the diffstat, a `git grep` of every `Addresses review concern Rn` marker at `700f2d81`, and reading the full plan texts.

**Key cross-plan check.** I grepped tracked files outside `.planning` and `superpowers` for the old import, template, static and guide paths. All 46 hits are owned by a plan's `files_modified` or `files_deleted`; no consumer is orphaned.

---

## 06.56-01

**Summary.** Atomic relocation into `crud_views_experimental`, AppConfig ownership of checks and defaults, an installed-wheel tracer, and catalogue enrolment. R19 adds a source-mode `manage.py check` against the real example settings.

**Strengths**
- The move inventory matches the shipped manifest one-for-one: the 14 moved members plus the deleted `crud_views/experimental/__init__.py` are exactly the 15 `REQUIRED_MEMBERS` (`scripts/check_navigation_dist.py:14-30`).
- Moving the defaults is sufficient without a new registry: `_get_default_button_classes` already collects `crud_views_button_class_defaults` from every installed AppConfig and rejects duplicates (`src/crud_views/lib/button_classes.py:212-221`).
- The coupled rename is named explicitly: `_TOP_TEMPLATE` gates the flattening branch (`_render.py:15,97-98`) and the recursive includes are literal paths (`tree.html:3`, `children.html:5`).
- `project/templates/project/nav.html:2` only loads the tag library by name, which is retained, so leaving it out of `files_modified` is correct.
- `crud_views/modal/shell.html` is a static five-line template with no tags or context, so it is a safe stable render for the app-omitted child process.
- The R19 command is well-formed: `manage.py:10` defaults to `project.settings`, and the check path loads the URLconf (`src/crud_views/checks.py:175-197`), which imports `navigation_demo.views` and `navigation_demo.navigation`.

**Concerns.** None.

**Suggestions (INFO, non-binding)**
- `manage.py check` does not exercise the global menu module. `project.navigation.main_navigation` is referenced only as a dotted setting (`examples/bootstrap5/project/settings.py:160`) and resolved only at render time (`nav.html:12`); `_integration.py:283` deliberately does not import dotted values. A stale import in `project/navigation.py:5`, or a stale asset path in `base.html:37` or `crud_base.html:62`, first surfaces in 02.1's `NavigationShellTest` (`project/tests.py:825-855`). R19's required property is met and that gate is the immediate hard dependency, so this is not actionable.
- The donor nox environment installs the project itself (`noxfile.py:27-32`), so its site-packages holds an older `crud_views` without the new app. The fresh `--target` path must come first on `sys.path`; the tracer's origin assertions already make a wrong order self-detecting.

**Risk Assessment.** LOW. It is a one-way move, but approved by P56-03, fully enumerated, and gated by two independent checks.

## 06.56-02

**Summary.** Migrates test, JS and browser provenance consumers. R18 removes the import-only restriction and runs every migrated module at the boundary.

**Strengths**
- Every stale assertion R18 cited is now inside a command 02.1 runs:
  - `navigation_demo/tests.py:273-279,534-536,682-685,893` — the full module runs.
  - `project/tests.py:683,851-854` — `NavigationShellTest` and `NavigationCatalogueTest` are named.
  - `test_experimental_navigation_rendering.py:277` and the string monkeypatch at `test_experimental_navigation_identity.py:305` — both in the first core command.
- The boundary is consistent with later waves: `NavigationCatalogueTest` still expects `group == "ui"` and the old DocRef (`project/tests.py:699-709`), which holds because `features.py` is untouched until plan 04.
- The inherited negative markers stay meaningful after the move: `b"experimental/navigation"` (`test_experimental_navigation_preservation.py:66`, `rendering.py:274`, `project/tests.py:854`) is still a substring of `crud_views_experimental/navigation`.
- The browser runner's `endsWith('/experimental/navigation/tree.js')` (`experimental-navigation.cjs:71,700`) will stop matching the new URL. 02.2 owns that file and the real smoke run catches it.
- The smoke case never reaches the three-link owner assertion (`cjs:311-312`, in the later `actions` block), so running smoke before plan 03 is sound.

**Concerns.** None.

**Suggestions.** None.

**Risk Assessment.** LOW. The plan states that the docs and inventory modules stay red until 04.2 and 06.3; no 02 command selects them.

## 06.56-03

**Summary.** Four owner sections, a read-only saved-answer Preview filtered through existing link checks, and illustrative Workflow and History pages.

**Strengths**
- D-06 selection needs no engine change. The NavBar's active expression is `view.cv_key == key` for owner items (`src/crud_views/lib/navbar.py:118-119`), so a question edit page selects none. `_destination` accepts any registered object-view GET key (`navbar.py:62-70`).
- `cv_property_display=[]` is valid: `CheckAttribute` rejects only a missing or `None` value (`src/crud_views/lib/check.py:79-81`), E241 accepts a list, and an empty list just skips group resolution (`crud_views_object_detail/lib/mixins.py:46-49,69-72`).
- Content partials plug into the existing include (`crud_views/view_detail.html:5`).
- The new siblings subclass `DetailView`, so they are in the Read family and need no `actions` entry (`src/crud_views/lib/ancestors.py:230-253`).
- The Preview filter matches the public checker signature (`src/crud_views/lib/link_access.py:33`) and the provider's nearest-first convention (`navigation_demo/navigation.py:50,63`).
- The stale expectations at `navigation_demo/tests.py:106-109` and `:302-304` fall inside the `-k "owner or actions …"` selection, as does the exact source tuple at `:610-621`.

**Concerns.** None.

**Suggestions.** None.

**Risk Assessment.** LOW–MEDIUM for execution only. Preview is the one new composition; 03.2's two-owner and per-target denial cases are the right guard.

## 06.56-04

**Summary.** Experimental catalogue group, moved guide, and containing-menu style. R17 adds the example narrative rewrite and a section-scoped guard.

**Strengths**
- R17 is executable. The section to isolate is well-bounded (`docs/reference/experimental_navigation.md:458` to `:489`) and the DocRef anchor is retained (`features.py:882-885`).
- The style change is one slot. `link-active` and `link-section` are mutually exclusive in every consumer (`navbar.html:4,6,9`), and `aria-current="page"` depends only on `current_page`.
- The example helpers already accept either class (`project/tests.py:964-965,974-975`), so 04.1 does not break `NavGroupsTest`.
- Every four-group assumption sits inside 04.1's `-k "navigation or group or catalogue"` selection: `project/tests.py:757,767,889-925,987-990,1061,1077`.
- 04.2 owns both `docs/reference/.pages` and the test that currently requires the old entry (`test_experimental_navigation_docs.py:346`), plus the five backlink pages and the guide-relative link resolution (`:355-379`).

**Concerns.** None.

**Suggestions (INFO).** `test_experimental_navigation_docs.py:347` reads `mkdocs.yml`, whose comment (`mkdocs.yml:3-4`) is owned by 06.1. Any tightened assertion about `docs/experimental/.pages` in `mkdocs.yml` belongs in 06.1; the existing assertion keeps passing in 04.2 as written.

**Risk Assessment.** LOW. Links in `stability.md` and `migrating-1.0.md` to the deleted guide stay stale until plan 06; this is acknowledged, and the strict MkDocs build is correctly placed at 06.3.

## 06.56-05

**Summary.** Per-instance Help siblings using existing modal-capable ObjectDetail targets, with full guard coverage in both modes.

**Strengths**
- `cv_modal=True` is supported on this composition (`mixins.py:24`; E251 at `src/crud_views/lib/view/base.py:225-230`).
- Modal and direct requests share one dispatch, with the ancestor guard before template selection (`base.py:326-338`).
- A modal Help request does no navigation work: the NavBar mixin returns `None` for modal requests (`navbar.py:213-214`) and the navigation mixin only exposes the mapping (`_integration.py:140-143`).
- The R11 mechanism is real. `cv_get_dict` publishes the target's `cv_context_action_label_mode` (`base.py:675`) and context resolution falls to it before the floor (`base.py:507-517`); the example sets no context map.
- Forged coordinates fail closed at two points: `_resolve_ancestor` (`ancestors.py:440-451`) and `_validate_child_parent` (`ancestors.py:610-631`). The cascade is already declared (`navigation_demo/views.py:33-44`).

**Concerns.** None.

**Suggestions.** None.

**Risk Assessment.** LOW.

## 06.56-06

**Summary.** Migration and release guidance, German example catalogue, and the exact inventory and archive expectations. R17 extends the narrative guard to the maintained draft.

**Strengths**
- R17's second half is executable: 06.1 owns the draft and the test module, reads the delivered views and Help template first, and runs the full docs module.
- The R6 targets are exactly the stale lines: the `View` and `Review` entries (`examples/bootstrap5/test_i18n.py:371-372`), the three-label owner row (`:473`), and the line-exact occurrence check (`:417-422`).
- 06.3 names the real scanner anchors that must move: `PACKAGE`, `TEMPLATES`, `STATIC`, `TAGS` (`test_experimental_navigation_inventory.py:21-24`), the `apps.py` class-key read (`:122`) and manifest equality (`:261-266`).
- 06.1 and 06.3 own the last two docs pages that link the deleted guide, so the strict build at 06.3 is reachable.

**Concerns.** None.

**Suggestions (INFO).** The extended guard makes a `tests/test1` module read `superpowers/notes/…`, which the sdist does not ship (`pyproject.toml:112-123`). This follows precedent (`tests/test1/test_conditional_migration_docs.py:199` and `test_presentation_migration_docs.py:336` read `.planning/` files); mirror their handling.

**Risk Assessment.** LOW.

## 06.56-07

**Summary.** Browser witnesses for menu state, sections, Help and draft preservation, then single terminal acceptance.

**Strengths**
- 07.1 explicitly reconciles the inherited three-link assertion (`experimental-navigation.cjs:311-312`) and runs the real all-case suite at the producing boundary.
- The read-only actor needs no new auth path: `login()` already handles `bob` (`cjs:99-106`), whom the seed grants view-only (`navigation_demo/tests.py:1000`).
- The R9 scope is complete. I recomputed the union of Python paths across all seven plans' `files_modified` and got the same 44 files the two Ruff commands list.
- The R10 baseline is usable. `376c3635` exists ("docs(06.56): add validation strategy"), and `git diff --check 376c3635..HEAD` over the phase paths currently reports nothing, so a later failure would be attributable to execution.

**Concerns.** None.

**Suggestions.** None.

**Risk Assessment.** MEDIUM for execution only: real-browser timing and cached-runtime dependence. R16's event-based waits and the unique-output rule are the right mitigations.

---

## R17–R19 closure

| ID | Severity | Status | Executable evidence in current plans |
|---|---|---|---|
| R17 | MEDIUM | **Closed** | 04.2 (`06.56-04-PLAN.md:159`) rewrites the linked section and adds `test_documented_questionnaire_example_narrative`, run by its full-file command. 06.1 (`06.56-06-PLAN.md:123`) reconciles the draft against delivered source and extends the same guard. Truths and acceptance criteria are updated in both plans. |
| R18 | HIGH | **Closed** | 02.1 (`06.56-02-PLAN.md:129`) no longer says "import assertions only" and names the CSS, script, template, header, finder and dotted-monkeypatch retargets. Its commands run all seven core navigation modules and the full `navigation_demo/tests.py` plus the two shell and catalogue classes. Every line cited in the finding is inside a selected command. |
| R19 | LOW | **Closed** | 01.1 (`06.56-01-PLAN.md:220`) adds a second automated check, `manage.py check` with `project.settings` and the example interpreter, with its own `fails_when`, truth and acceptance criterion. Its coverage limit for the dotted menu module is noted under 06.56-01 as INFO. |

## R1–R16

**Intact.** Every marker is present at `700f2d81`:
- Plan 01: R3, R12, R8.
- Plan 02: R1, R13, R5.
- Plan 03: R14, R15.
- Plan 04: R4, R1/R2.
- Plan 05: R11, R14.
- Plan 06: R6, R7, R8.
- Plan 07: R4, R5, R16, R9, R10.

The cycle-2 revision touched only plans 01, 02, 04, 06 and VALIDATION (108 insertions, 17 deletions). The Round 1 ledgers remain alongside the appended Round 2 ledgers. No settled choice is reopened.

## Overall

- **Scope.** The plan set stays inside the approved boundary: one wheel, an explicitly enabled app, a direct move with no aliases, and no new engine, adapter, setting, completion model or workflow persistence. `requirements: []` is correct.
- **Known red windows between waves** (all acknowledged in the plans):
  - Docs tests are red from wave 1 until 04.2.
  - Inventory tests are red from wave 1 until 06.3.
  - The example German owner-row test is red from plan 03 until 06.2.
  - The browser all-case run is red from plan 03 until 07.1.
  - Each is repaired by an owning task before the single broad run at 07.2.
- **Actionable concerns:** 0 HIGH, 0 MEDIUM, 0 LOW. The four INFO notes are optional.
