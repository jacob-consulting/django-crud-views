## 06.56-01

### Summary
Relocates experimental navigation out of `crud_views` into the bundled `crud_views_experimental` Django app within the existing wheel (`D-01`, `D-02`, `P56-03`), proves omitted-versus-enabled behavior from an isolated freshly built wheel via `scripts/check_experimental_install.py`, verifies immediate source-mode startup of the rewired Bootstrap example (`R19`), and establishes isolated app-lifecycle and German catalogue ownership (`R3`).

### Strengths
- **Complete ownership separation at the existing extension seam:** `src/crud_views/apps.py:11-39` currently hardwires the 18 `crud_views_button_class_defaults` entries and `register("crud_views", "experimental_navigation")(check_navigations)` into `CrudViewsConfig`. Moving both into `CrudViewsExperimentalConfig` reuses `src/crud_views/lib/button_classes.py:212-220` (`getattr(config, "crud_views_button_class_defaults", {})`) without adding a new registry or settings flag, while `src/crud_views/lib/check.py:272,358,392` (`_PACKAGE_PREFIX = "crud_views"`) continues to recognize `CrudViewNavigationMixin.cv_navigations` under `crud_views_experimental` for `W280`.
- **Paired template/sentinel relocation:** Task `01.1` updates `Navigation` defaults (`src/crud_views/experimental/navigation/__init__.py:63-64`), `_TOP_TEMPLATE` (`src/crud_views/experimental/navigation/_render.py:15`), and recursive includes (`children.html:5`, `tree.html:3`) in one atomic transaction so top-menu flattening (`_render.py:94-98`) cannot silently regress.
- **Immediate example startup verification (`R19` closed):** Task `01.1` (`06.56-01-PLAN.md:187,220,232-234`) reads `examples/bootstrap5/manage.py:10` and runs `manage.py check` with `DJANGO_SETTINGS_MODULE=project.settings` against the rewired runtime consumers (`examples/bootstrap5/project/settings.py:40-87,160`, `project/navigation.py:5`, `project/templates/project/base.html:37`, `navigation_demo/views.py:7`, `navigation_demo/navigation.py:5,90`, `navigation_demo/templates/navigation_demo/crud_base.html:62`), exercising `check_viewsets` (`src/crud_views/checks.py:39-50`) and `check_navigations` (`_integration.py:266-286`) without touching the developer SQLite database.
- **Shipped i18n workflow parity (`R3` intact):** Task `01.2` (`06.56-01-PLAN.md:260`) enrolls `crud_views_experimental` across `taskfile.yaml:6`, `settings_i18n.py:11-19`, and `docs/development/i18n.md:15-24,58-80,181`, backed by `test_translation_workflow_enrolls_experimental_app`.

### Concerns
No concerns remain for `06.56-01`.

### Suggestions
- **INFO:** In `scripts/check_experimental_install.py`, keeping the fresh `--target` directory ahead of the donor `.nox` `site-packages` on `sys.path` under `python -I -S` guarantees `crud_views.__path__` and Django's `AppConfig.path` bind exclusively to the newly installed wheel even if a cached `.nox` environment ever contains an older `crud_views` install.

### Risk Assessment
Low. The move is mechanically coupled, avoids forbidden compatibility shims (`P56-03`), and is gated at Wave 1 by both an isolated installed-wheel subprocess tracer and a source-mode `manage.py check` on the real example project.

---

## 06.56-02

### Summary
Migrates Python, JavaScript, and Playwright test/provenance consumers to `crud_views_experimental` (`D-02`, `P56-03`), including all core navigation suites, class/template security guards (`R1`, `R13`), example template/static/finder/header contracts (`R18`), Vitest asset lookup, and a live browser `--case smoke` gate (`R5`).

### Strengths
- **Full R18 retargeting and boundary verification (`R18` closed):** Task `02.1` (`06.56-02-PLAN.md:127-129,142-151`) removes the prior import-only restriction, explicitly retargets static/template/header assertions in `examples/bootstrap5/navigation_demo/tests.py:273-279,534-536,682-685,893`, shell CSS/absence assertions in `examples/bootstrap5/project/tests.py:851-854`, `finders.find` in `tests/test1/test_experimental_navigation_rendering.py:277`, and the string monkeypatch `crud_views.experimental.navigation._routes.resolve` in `tests/test1/test_experimental_navigation_identity.py:305`, and executes all seven core navigation modules plus `navigation_demo/tests.py`, `NavigationShellTest`, and `NavigationCatalogueTest` before Wave 3 begins.
- **Preserved guard coverage (`R1`, `R13` intact):** Task `02.1` updates `tests/test1/test_button_classes.py:169,367,454,534-536`, `tests/test1/test_button_classes_templates.py:64-66,129-165,204`, `tests/test1/test_theme_adoption_docs.py:407-493` (verifying 142 / 160 / 160 / 178 effective key counts), `examples/bootstrap5/project/test_navigation_logging.py:13` (retaining `LOGGER = "crud_views.experimental.navigation"` at line 15), and extends `tests/test1/test_alerts.py:23-32,390-431` across both `src/crud_views/templates` and `src/crud_views_experimental/templates` with a negative mutation test.
- **Frontend asset and live smoke provenance (`R5` intact):** Task `02.2` updates `tests/js/helpers/load.js:11`, `tests/js/runtime-contract.test.js:29,76`, `tests/browser/experimental-navigation.cjs:71,93-94,700-702`, `tests/browser/experimental-navigation.test.cjs:77`, and `tests/browser/experimental_navigation_server.py:55,196,241,243`, and runs `--case smoke` immediately while deferring the 3-to-4 owner-link expectation (`experimental-navigation.cjs:311-312`) until after Plan 03.

### Concerns
No concerns remain for `06.56-02`.

### Suggestions
- **INFO:** Frontmatter `must_haves.artifacts` (`06.56-02-PLAN.md:43-44`) still names `examples/bootstrap5/project/settings.py` (whose edit moved to `01.1`, while `02` verifies it via `NavigationShellTest`, `NavigationCatalogueTest`, and `smoke`); `files_modified` is already accurate, so execution is unaffected.

### Risk Assessment
Low. All ten existing `test_experimental_navigation*.py` modules now have explicit task owners and verification gates (`8` in `02.1`, `docs` in `04.2`/`06.1`, `inventory` in `06.3`), eliminating unverified drift before Wave 3.

---

## 06.56-03

### Summary
Replaces the questionnaire owner `NavBar` items (`View · Edit · Review`) with `Detail · Preview · Workflow · History` (`D-04`, `D-05`, `D-06`, `P56-02`), keeps `Edit` solely in current-object context toolbars, implements an owner-scoped and permission-filtered Q&A `Preview` view alongside illustrative `Workflow` and `History` siblings, and proves isolation, escaping, query bounds, and non-writing behavior.

### Strengths
- **Exact owner anchoring and non-selection on descendant edit (`D-04`, `D-06`):** Reusing `CrudViewNavBarMixin` (`src/crud_views/lib/navbar.py:74-120`) automatically anchors all four items to `QuestionnaireAnswer` across descendant routes while `navbar.py:118-119` (`section is None and item.child is None and view.cv_key == key`) leaves all four owner items unselected on `QuestionAnswerUpdateView`. Retaining `icon=""` on each `NavItem` (`navigation_demo/views.py:52-54`, `navbar.py:114-116`) prevents inheriting `DetailView.cv_icon_action = "detail"` (`src/crud_views/lib/views/detail.py:19`, `R15`).
- **Maintainable, authorization-respecting `Preview` projection (`D-05`, `P56-02`):** Adapts the bounded two-query `Prefetch` pattern from `examples/bootstrap5/navigation_demo/navigation.py:23-34` without coupling to navigation JSON or mutating `build_questionnaire_tree`, filters pages and questions through `check_link_access` (`src/crud_views/lib/link_access.py:33-39`) with nearest-first `known_ancestors=(page, owner)`, and evaluates blankness from `QuestionAnswer.answer` (`navigation_demo/models.py:72-73`) independently of `is_answered`.
- **Source-panel parity at the producing boundary (`R14` intact):** Task `03.1` updates `EXAMPLE_SOURCE_FILES` (`navigation_demo/views.py:19-30`) and `test_export_source_selection_is_explicit_and_app_relative` / `test_navigation_source_panels_render_actual_selected_files` (`navigation_demo/tests.py:608-634,695-718`) to the 13-file tuple and seven owner keys (`list`, `detail`, `update`, `review`, `preview`, `workflow`, `history`).

### Concerns
No concerns remain for `06.56-03`.

### Suggestions
- **INFO:** None.

### Risk Assessment
Low. Write scope is confined to `examples/bootstrap5/navigation_demo/` (disjoint from Wave-3 sibling `06.56-04`), reuses proven `ObjectDetailViewPermissionRequired` (`cv_property_display = []` satisfies `E240`/`E241` in `src/crud_views_object_detail/lib/mixins.py:79-87` and `src/crud_views/lib/check.py:80`), and leaves schema/migrations untouched.

---

## 06.56-04

### Summary
Adds top-level **Experimental** sections to both the example feature catalogue and MkDocs navigation (`D-03`), switches `experimental-navigation-top:link-section` to Bootstrap `active` text without underline (`P56-01`, `R4`), updates all five reference backlinks and optional-app class-count prose (`R1`, `R2`), and rewrites the linked questionnaire example narrative in `docs/experimental/navigation.md` with a dedicated documentation test (`R17`).

### Strengths
- **Clean catalogue and containing-menu styling (`D-03`, `P56-01`, `R4`):** Task `04.1` adds `FeatureGroup(key="experimental", ...)` to `examples/bootstrap5/project/features.py:38-47` using `pgettext_lazy("feature group", ...)`, updates `FeatureGroupsTest`/`NavGroupsTest`/`NavigationCatalogueTest` (`project/tests.py:677-1078`), and changes only `experimental-navigation-top:link-section` to `"active"` while `navbar.html:4,6,9` preserves hidden `Current section` text and reserves `aria-current="page"` strictly for `node.current_page`.
- **Linked guide narrative updated and guarded (`R17` closed):** Task `04.2` (`06.56-04-PLAN.md:88,159,165,169-170`) explicitly rewrites `## Questionnaire answer example` (currently `docs/reference/experimental_navigation.md:458-488`, targeted by `features.py:881-885`) to describe the ordered `Detail · Preview · Workflow · History` owner sections, context-toolbar `Edit`, and per-instance `PageAnswer`/`QuestionAnswer` `Help`, and adds `test_documented_questionnaire_example_narrative` in `tests/test1/test_experimental_navigation_docs.py` isolating the text between `## Questionnaire answer example` and `## Supported bounds` (`experimental_navigation.md:458,489`). Because `04.2` checks the guide text and `DocRef` without importing `navigation_demo/views.py`, it remains race-free with Wave-3 sibling `06.56-03`, while `06.1` performs the post-implementation cross-check against delivered views and the maintained draft.
- **Complete reference backlink and default-count reconciliation (`R1`, `R2` intact):** Task `04.2` owns all five reference pages checked by `test_documented_experimental_reference_links_and_settings` (`tests/test1/test_experimental_navigation_docs.py:342-345`: `index.md`, `settings.md`, `buttons.md`, `theme.md`, `javascript.md`) and reconciles `tests/test1/test_theme_adoption_docs.py:33-81,386-392` for the 142 / 160 / 160 / 178 optional-app key counts.

### Concerns
No concerns remain for `06.56-04`.

### Suggestions
- **INFO:** Ensure the moved `docs/experimental/navigation.md` retains the `!!! example "Try it live"` link (`docs/reference/experimental_navigation.md:460-461`) alongside any reciprocal link on `docs/experimental/index.md`, as `examples/bootstrap5/test_doc_links.py:139-147` (`test_docs_page_links_back_to_demo`) checks `demo_links()` specifically on each page referenced in `Feature.docs`. Task `04.2` ("moving the entire current guide ... Include reciprocal links from the new section/guide to the existing running demo route") already preserves this.

### Risk Assessment
Low. Write set is completely disjoint from `06.56-03` in Wave 3, and executable doc/theme recipe suites (`test_experimental_navigation_docs.py`, `test_theme_adoption_docs.py`) run immediately at task completion.

---

## 06.56-05

### Summary
Adds `PageAnswerHelpView` and `QuestionAnswerHelpView` as read-only modal-capable siblings (`D-07`, `AC5`, `AC6`) sharing `templates/navigation_demo/help.html`, renders visible `Help` context buttons under icon-only toolbar defaults (`R11`), updates the source-panel inventory (`R14`), and verifies full target/ancestor/coordinate authorization and escaping across modal and direct requests.

### Strengths
- **Zero-abstraction reuse of proven modal and ancestor machinery:** Subclassing `PageAnswerDetailView` / `QuestionAnswerDetailView` (`ObjectDetailViewPermissionRequired`, where `cv_modal_supported = True` at `src/crud_views_object_detail/lib/mixins.py:24` and `_operation_family` is `'read'` at `src/crud_views/lib/ancestors.py:244-253`) gives both `help` views full cascading ancestor checks (`navigation_demo/views.py:33-44`), `_validate_child_parent` wrong-parent 404 protection (`ancestors.py:26-30`), `crud_views/modal/content.html` partial selection (`src/crud_views/lib/view/base.py:326-338`), `Vary: X-CV-Modal`, and full-page fallback without modifying `UpdateView` or any core/modal code.
- **Explicit target label mode under icon-only floor (`R11` intact):** Setting `cv_action_label_template_code = _("Help")`, `cv_action_short_label_template_code = _("Help")`, and `cv_context_action_label_mode = "label"` (`src/crud_views/lib/view/base.py:155-159`) cleanly overrides the example's `icon` context floor for `help` buttons without needing a new icon registry entry or altering sibling buttons.
- **Contextual instance headings and complete source inventory (`R14` intact):** `PageAnswer.__str__` (`navigation_demo/models.py:63-64`) and `QuestionAnswer.__str__` (`models.py:83-84`) already resolve to the page title and question label, so `cv_header_template_code` (`base.py:586-600,621-627`) autoescapes hostile markup while rendering `Help for <page title or question label>` in both `modal/content.html:4` and `crud_base.html:43`. Task `05.1` also expands `EXAMPLE_SOURCE_FILES` and `test_export_source_selection_is_explicit_and_app_relative` (`navigation_demo/tests.py:608-634`) to the 14-file tuple and child `help` keys.

### Concerns
No concerns remain for `06.56-05`.

### Suggestions
- **INFO:** None.

### Risk Assessment
Low. Built entirely on standard `ObjectDetailViewPermissionRequired` + `cv_modal = True` composition and verified across anonymous, inactive, readonly, missing-ancestor, and forged-parent requests in both modal and direct modes.

---

## 06.56-06

### Summary
Reconciles `README.md`, `CHANGELOG.md`, `docs/migrating-1.0.md`, `CLAUDE.md`, `mkdocs.yml`, and `superpowers/notes/2026-11-30-questionnaire-navigation-api-draft.md` (`P56-03`, `R7`, `R8`, `R17`), translates all new example strings into German with line-exact PO/MO verification (`R6`), and freezes the relocated experimental surface inventory in `docs/development/stability.md` and archive checkers (`06.3`).

### Strengths
- **Post-implementation guide/draft/source synchronization (`R17` closed):** Task `06.1` (`06.56-06-PLAN.md:108-111,123,128,132`) reads the delivered `navigation_demo/views.py`, `help.html`, `tests.py`, and `docs/experimental/navigation.md`, updates `superpowers/notes/2026-11-30-questionnaire-navigation-api-draft.md` to match the four owner sections, saved-answer Preview, context Edit, and instance Help, and extends `test_documented_questionnaire_example_narrative` in `tests/test1/test_experimental_navigation_docs.py` to enforce agreement across both documents and the delivered example.
- **Paired breaking/migration and Unreleased coherence (`R7`, `R8` intact):** Task `06.1` updates both the existing Unreleased `#423` Added block (`CHANGELOG.md:736-750`, checked by `test_experimental_navigation_docs.py:398`) and the new `#425` `### Breaking` + `docs/migrating-1.0.md` pair, updates `CLAUDE.md` once (preserving its `AGENTS.md` symlink), and updates `mkdocs.yml:3-4`.
- **Line-exact German catalogue and strict surface inventory (`R6` intact):** Task `06.2` updates `NAVIGATION_MESSAGES` and owner-link expectations (`examples/bootstrap5/test_i18n.py:349-423,473`, including `msgctxt "feature group"` at `django.po:1290-1305`) without weakening line-number checks; Task `06.3` updates `tests/test1/test_experimental_navigation_inventory.py:21-25,122-123,163,187,200,261-266`, `docs/development/stability.md:155,186-222,307`, and `scripts/check_navigation_dist.py` (including AppConfig, initializers, PO/MO, and old-member rejection) and runs `mkdocs build --strict`.

### Concerns
No concerns remain for `06.56-06`.

### Suggestions
- **INFO:** In Task `06.3`, ensure `test_archive_manifest_matches_actual_package_files` (`tests/test1/test_experimental_navigation_inventory.py:261-266`) and `discover()` (`lines 47-54`) include the new `locale` `.po`/`.mo` kind alongside `module`, `template`, `asset`, and `tag-library` when adding `PO`/`MO` members to `scripts/check_navigation_dist.py`'s `REQUIRED_MEMBERS`, so exact set equality between `discover()`, `stability.md`, and `REQUIRED_MEMBERS` holds cleanly. Task `06.3`'s action ("Reconcile stability.md to ... translated catalogue ownership. Require new AppConfig/root/tag initializer/PO/MO members") and immediate `pytest tests/test1/test_experimental_navigation_inventory.py` check directly govern this.

### Risk Assessment
Low. Wave 5 runs after both UI/example waves (`04` and `05`) have settled line numbers and templates, preventing churn in line-exact `.po` occurrence assertions and `example-file` inventory rows.

---

## 06.56-07

### Summary
Extends the real Playwright/Chromium runner and evidence validator (`tests/browser/experimental-navigation.cjs`, `experimental-navigation.test.cjs`, `experimental_navigation_server.py`) for closed/open menu active styling, four owner sections, saved-answer Preview, per-instance Help, readonly navigation, and draft/URL/focus preservation across Help modal open/close (`AC3`–`AC6`, `R4`, `R5`, `R16`), then runs integrated multicore, compatibility, build, docs, lint/format (`R9`), and scoped whitespace (`R10`) acceptance gates.

### Strengths
- **Event-driven modal close and focus-return proof (`R16` intact):** `src/crud_views/static/crud_views/js/modal.js:109-114` restores opener focus inside `adapter.onHidden` (`hidden.bs.modal`). Task `07.1` (`06.56-07-PLAN.md:109`) registers `hidden.bs.modal` observation before closing Help and waits on bounded DOM/focus conditions rather than fixed sleeps before asserting URL, unsaved multiline answer, checkbox state, zero POSTs, and opener focus.
- **Producing-task execution and non-vacuous validator (`R4`, `R5` intact):** Task `07.1` reconciles the inherited 3-link owner check (`tests/browser/experimental-navigation.cjs:311-312`), observes both closed and opened containing dropdown states (`R4`), hardens `validateEvidence` (`experimental-navigation.cjs:56-91`) and `experimental-navigation.test.cjs:96-115` so generic `{witness: true}` fixtures cannot satisfy the six new scenarios, and executes `--case all` in `07.1` before `07.2` consumes the hash-matched receipt.
- **Complete lint/format union and dirty-tree safety (`R9`, `R10` intact):** Task `07.2` (`06.56-07-PLAN.md:187-195`) runs `ruff check` and `ruff format --check` over the exact 44-file union of all Python files touched across Plans `01`–`07`, and restricts `git diff --check` (`376c363557f1b11fd0f874c1b45ac07cfd4f6ae9..HEAD` and `HEAD`) to phase-owned paths after staging only `06.56-ACCEPTANCE.md` and `06.56-VALIDATION.md`, preserving unrelated dirty files currently present in the working tree.

### Concerns
No concerns remain for `06.56-07`.

### Suggestions
- **INFO:** None.

### Risk Assessment
Low. Browser verification uses the existing disposable SQLite server (`tests/browser/experimental_navigation_server.py:34-39`), offline asset cache, and strict SHA-256 source/asset receipts without touching the developer database or unrelated dirty files.

---

## Cycle-2 Findings Closure Verification (R17–R19)

| ID | Severity | Plans | Status | Executable PLAN & Source Verification |
|---|---|---|---|---|
| **R17** | MEDIUM | `06.56-04`, `06.56-06` | **CLOSED** | Task `04.2` (`06.56-04-PLAN.md:88,159,165,169-170`) explicitly rewrites `## Questionnaire answer example` in `docs/experimental/navigation.md` (moved from `docs/reference/experimental_navigation.md:458-488`, targeted by `examples/bootstrap5/project/features.py:881-885`) to cover `Detail · Preview · Workflow · History`, context-toolbar `Edit`, and per-instance `PageAnswer`/`QuestionAnswer` `Help`, and adds `test_documented_questionnaire_example_narrative` (isolating lines between `## Questionnaire answer example` and `## Supported bounds`) in `tests/test1/test_experimental_navigation_docs.py`. Task `06.1` (`06.56-06-PLAN.md:108-111,123,128,132`) reads the delivered `navigation_demo` views/templates/tests, synchronizes `superpowers/notes/2026-11-30-questionnaire-navigation-api-draft.md`, and extends that same guard to verify consistency across both narratives and the delivered source. |
| **R18** | HIGH | `06.56-02` | **CLOSED** | Task `02.1` (`06.56-02-PLAN.md:127-129,139,142-151`) removes the `"Update example import assertions only"` restriction, explicitly assigns retargeting CSS/`tree.js`/template/header assertions in `examples/bootstrap5/navigation_demo/tests.py:273-279,534-536,682-685,893`, shell asset assertions in `examples/bootstrap5/project/tests.py:851-854`, static finder checks in `tests/test1/test_experimental_navigation_rendering.py:277`, and the string monkeypatch in `tests/test1/test_experimental_navigation_identity.py:305` without weakening numerical query/permission checks, and runs all seven core navigation modules plus `navigation_demo/tests.py`, `NavigationShellTest`, and `NavigationCatalogueTest` at Wave 2. |
| **R19** | LOW | `06.56-01` | **CLOSED** | Task `01.1` (`06.56-01-PLAN.md:187,220,227,232-234`) adds `@examples/bootstrap5/manage.py` (`manage.py:10`) to `read_first` and adds a mandatory source-mode `manage.py check` verification command using `DJANGO_SETTINGS_MODULE=project.settings` and `.nox/examples-3-12-django-6-0/bin/python` alongside `scripts/check_experimental_install.py`, proving the rewired example starts cleanly before Plan 01 completes. |

## Confirmation of Prior Cycle-1 Fixes (R1–R16)

All sixteen Cycle-1 fixes (`R1`–`R16`) signed off at `421b04b1` remain intact at `700f2d81` (verified via `git diff 421b04b1..700f2d81` and direct source inspection):
- **R1 / R2 / R13:** `02.1` and `04.2` retain `test_button_classes_templates.py`, `test_theme_adoption_docs.py` (142/160/160/178 optional-app matrix), `project/test_navigation_logging.py`, all five reference backlinks (`index.md`, `settings.md`, `buttons.md`, `theme.md`, `javascript.md`), and dual-root `test_alerts.py` scanning with negative mutation coverage.
- **R3 / R6 / R7 / R8 / R12:** `01.1`, `01.2`, `06.1`, and `06.2` retain tracked-only `read_first` prerequisites, `taskfile.yaml`/`settings_i18n.py`/`docs/development/i18n.md` enrollment, line-exact German `.po` resynchronization, Unreleased `#423` + Breaking `#425` changelog/migration updates, and `scripts/check_dist.py` / `CLAUDE.md` / `mkdocs.yml` six-app metadata updates.
- **R4 / R5 / R9 / R10 / R11 / R14 / R15 / R16:** `02.2`, `03.1`, `04.1`, `05.1`, `07.1`, and `07.2` retain shared-slot top/dropdown assertions, `icon=""` label-only owner `NavItem`s and distinct section headings, `cv_context_action_label_mode = "label"` on `Help` views, 13-file then 14-file `EXAMPLE_SOURCE_FILES` inventories, producing-task browser runs (`--case smoke` in `02.2`, `--case all` in `07.1`), `hidden.bs.modal` + focus-restoration waits, the exact 44-file Ruff lint/format union, and phase-scoped `git diff --check` commands preserving unrelated dirty files.

## Overall Assessment

**Plan-level signoff: READY FOR EXECUTION (0 HIGH, 0 MEDIUM, 0 LOW concerns remaining at `700f2d81`).**

The seven-plan set is cohesive, respects developer maintainability and all settled `D-01`–`D-07` and `P56-01`–`P56-03` boundaries, preserves existing engine/authorization/modal contracts without compatibility shims or extra abstractions, and has non-overlapping wave ownership with concrete producing-task verification. This signoff approves the **planning artifacts only**; product code changes and verification suites have not yet been executed.
