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
