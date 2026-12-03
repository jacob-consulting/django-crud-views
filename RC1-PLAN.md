# Plan: close the 1.0.0rc1 gaps in waves

Source: [RELEASE-READINESS.md](RELEASE-READINESS.md), blockers B1–B12. Each phase also absorbs the cheap fixes the
report recommended doing before rc1 (K1, F4, F5, I1/I2) and a few 1.0-final items that touch the same files anyway.
Everything else in F1–F14 is out of scope and listed at the end.

**Baseline:** `main` at `c21e54c`. That includes Phase 06.59 ([#433](https://github.com/jacob-consulting/django-crud-views/pull/433)),
which resolved every SonarQube finding from [#426](https://github.com/jacob-consulting/django-crud-views/issues/426).
- **B5 is closed.** Phase 07's entry prerequisite is met.
- **06.59 did not touch the files the phases below target.** I re-checked every cited location on `c21e54c`; only line numbers moved, and they are updated below.
- **06.59 kept the broad `except Exception` sites** in `templatetags/crud_views.py`, `icons.py` and `button_classes.py`. They stay on the post-1.0 list.

Phase numbers continue the inserted-decimal series before Phase 7. `06.60`–`06.68` are free, and `06.6`/`06.60` can
coexist the same way `06.1`/`06.10` and `06.2`/`06.20` already do. Every new phase keeps the existing ordering
rule: "complete before Phase 7 freezes the surface".

## Decisions (all settled 2026-12-03)

All three maintainer decisions are made. Copy them into each relevant phase's CONTEXT during `$gsd-discuss-phase`.
(The former D4, the #426 scope, was settled by 06.59, which resolved all findings.)

| ID | Decision | Recommended | Used by |
|----|----------|-------------|---------|
| D1 | Django 6.1: cap or support? | **DECIDED 2026-12-03:** support Django 4.2, 5.2, 6.0 **and 6.1** at 1.0, with no upper bound. Keep 4.2 for adoption: pepy, last 90 days: 5.2 ≥34.6%, 6.1 ≥15.6%, 6.0 ≥4.1%, 4.2 ≥3.8% and declining. Add a support policy to stability.md: dropping a Django version that has reached upstream end of life happens in a minor release, announced in the changelog. Drop 4.2 in a 1.x minor once it costs something | 06.63, 06.64 (README matrix) |
| D2 | `OrderedUpDownPermissionRequired`: rename or accept? | **DECIDED 2026-12-03:** hard rename to `OrderedDownViewPermissionRequired`. No alias and no error shim for the old name. A `### Breaking` changelog entry plus a migration-guide entry | 06.62 |
| D3 | Phase 7 scope | **DECIDED 2026-12-03:** tier the theme surface **by category**, based on what the three published themes actually use. Names are listed once, in the reference pages; `stability.md` tiers each category, and a guard test compares the reference tables with the code registries in both directions. STAB-01 is reworded accordingly. Evidence and tiers: see Phase 07 | 06.66, 07 |

## Overview

| Wave | Phases (run in parallel) | Closes | Depends on |
|------|--------------------------|--------|------------|
| — | 06.59 ✔ merged (#433) | B5 | — |
| 1 | 06.60, 06.61, 06.62, 06.63, 06.64, 06.65 | B1, B2, B6 (config), B7, B8, B9 (stability.md + reference pages), B11, B12, plus K1, F4, F5, I1–I3, F9, and the rc1 part of #434 (canary) | D1 ✔, D2 ✔ |
| 2 | 06.66, 06.67, 06.68 | B3, B9 (guide), B10, plus F1, F11, and the tutorial (F2, F3, F10) | Wave 1 merged, D3 ✔ |
| 3 | 07 | B4 | 06.66 (06.59 prerequisite already met) |
| 4 | 08 | B6 (cut), the rc1 release | Everything above |

The waves exist to avoid shared-file conflicts:
- Within a wave, phases touch disjoint files. The only shared file is `CHANGELOG.md`, where conflicts are trivial append merges.
- `stability.md` is edited by 06.62, then 06.66, then 07, one wave each.
- `migrating-1.0.md` is restructured once in 06.67, after every Wave 1 change that needs a guide entry has landed. In Wave 1, only 06.62 adds to it (the D2 rename).
- In Wave 1, `stability.md` belongs to 06.62 alone, which also writes the D1 support policy.

Renumbering history (no phase is inserted into ROADMAP yet):
- **First revision:** 06.59→06.60, 06.60→06.61, 06.61→06.62, 06.62→06.63, 06.63→06.64. The Sonar phase was dropped because 06.59 (#433) already did it.
- **Second revision, 2026-12-03:** the new Wave 1 phase "Downstream canary for Tabler and CoreUI" became 06.65. The #89 classification moved 06.65→06.66, and the migration guide moved 06.66→06.67.
- **Third revision, 2026-12-03:** the tutorial phase was added to Wave 2 as 06.68 (option 1a). Previously it was a 1.0-final candidate.

---

## Wave 1: fixes that need no contract decision beyond D1/D2

### Phase 06.60: Fix the runtime errors and unclear check messages found in the rc1 review

- **Goal:** No page reachable from the docs or demo returns a 500, and naming checks say which object is wrong.
- **Findings:** F4, F5, K1, F12 (Campaign ordering).
- **Scope:**
  - **Workflow table:** the `state` column on the workflow table sorts by the `state` field. Change both `examples/bootstrap5/workflow/views.py:36` and the copied snippet `docs/reference/workflow_view.md:883` (`order_by="state"`). `workflow_view.md` has no `cv-sync` marker, so no test keeps the two in step. Change both by hand, and add a regression test for the docs snippet too (or add a `cv-sync` marker if the snippet can match the example exactly).
  - **Polymorphic create:** a polymorphic create URL with an unknown or unmapped content-type id returns 404 on GET and POST, not 500 (`src/crud_views_polymorphic/lib/utils.py:54,71`). Remove the `self.object.__class__` access on create.
  - **Check messages:** `viewset.E002`/`E003` and `E200`/`E201` name the viewset or view class, the attribute and the rejected value. Keep the rule text from `check.REGS` as the explanation instead of letting it replace the message template (`src/crud_views/lib/check.py:13-22`, `viewset/__init__.py:244-245`, `view/base.py:203-204`).
  - **Campaign ordering:** add `Meta.ordering` to the example `Campaign` model, with an example migration, which removes the `UnorderedObjectListWarning`.
- **Success criteria:**
  1. A crawl test or regression test: `GET /workflow/campaign/?sort=state` returns 200 and is ordered by state.
  2. Regression tests: bad and wrong-model content-type ids give 404 for GET and POST.
  3. A test asserts that the E002/E200 message contains the class name and the offending value.
  4. The example suite runs without `UnorderedObjectListWarning`.
- **Effort:** S–M (4 small, independent fixes).

### Phase 06.61: Complete the German catalogues and translate the remaining visible strings

- **Goal:** Every user-facing string in the six apps can be translated, and `de` covers all of them.
- **Findings:** I1, I2, I3.
- **Scope:**
  - Add the strings that are wrapped but missing from every catalogue: `"Invalid row."` and `"Additions are not allowed."` (`formsets/render_tree.py:262,266`), `"Property"` (object_detail layout `group.html`s), the two guardian config-table strings, and `"Value"` in object_detail's own catalogue.
  - Wrap and translate the visible text that isn't wrapped yet:
    - `Object`/`Action` (`crud_views/view_list.content.html:5-6`)
    - `{{ n }} properties`, using `blocktranslate count` for the plural (object_detail accordion `group.html:12`)
    - Delete `shared/config.html`'s `"TAGS"` if the template is unused; otherwise wrap it.
  - Remove the ~9 stale guardian msgids.
  - Add `verbose_name` to the `WorkflowInfo` fields now, because after 1.0 it would cost a migration in a patch release. This adds one migration to `crud_views_workflow`.
  - Recompile the `.mo` files.
- **Success criteria:**
  1. A test extracts translatable strings from every app (Django `makemessages` where `xgettext` exists, otherwise the AST + `templatize` route) and fails on any msgid missing from the shipped `de` catalogue.
  2. polib reports 0 untranslated and 0 fuzzy entries, and every `.mo` matches its `.po`.
  3. The workflow migration is included and `makemigrations --check` is clean.
- **Effort:** S–M.

### Phase 06.62: Make stability.md's core list match the code and settle the ordered-down permission name

- **Goal:** Every name stability.md lists exists, at the path it gives.
- **Findings:** B1, B2, the stability.md part of B9.
- **Scope:**
  - Per D2, rename `OrderedUpDownPermissionRequired` to `OrderedDownViewPermissionRequired` (`action_ordered.py:70`, `lib/views/__init__.py:4,35`). Keep no alias and no error shim. Update every use:
    - `docs/reference/ordered_view.md:49,57,79` and `docs/getting_started/tutorial-6-books.md:105,110`
    - the example (`library/views.py:16,170`, `action_menus/views.py:19,154`)
    - tests (`tests/test1/app/views.py`, `test_ancestor_operations.py`, `test_ancestor_ordering.py`, `test_manage_requirements.py`)
  - Re-export `CustomFormView`, `CustomFormNoObjectView`, their `*PermissionRequired` variants, and `ManageView` from `crud_views.lib.views`. Re-exporting is cheaper for users than correcting the stated path.
  - Remove the claim that `ManageView` has a `*PermissionRequired` variant. Note that it enforces the manage group itself.
  - Give the Guardian section exact import paths: `crud_views_guardian.lib.viewset.GuardianViewSet`, and `crud_views_guardian.lib.views` for the views.
  - Replace "effective as of 0.14.0" with "from 1.0.0".
  - Add the Django support policy (D1): "Supported: Django 4.2, 5.2, 6.0, 6.1. Dropping a Django version that has reached upstream end of life happens in a minor release, announced in the changelog."
  - Remove the "Example-only surfaces and Phase 7 handoff" text and the example-internals paragraphs (`stability.md:5,407-441`). Keep the experimental inventory table, which its guard test reads.
  - Changelog: under `### Breaking`, the rename; under **Added**, the re-exports.
  - `docs/migrating-1.0.md`: a short entry for the rename (an import replacement), per the project rule. 06.67 later files it into the restructured guide.
- **Success criteria:**
  1. A test imports every name stability.md lists for core, guardian and workflow, from the stated module. This is the seed of F1, which 06.66 extends.
  2. `OrderedUpDownPermissionRequired` no longer exists anywhere in the repository except the changelog and the migration guide (`git grep`).
  3. `grep -n "Phase 7\|handoff" docs/development/stability.md` returns nothing, and the experimental inventory guard still passes.
- **Effort:** S.

### Phase 06.63: Prepare packaging, CI and security policy for a pre-release

- **Goal:** The release tooling can produce `1.0.0rc1`, installs only get tested Django versions, and the security policy is current.
- **Findings:** B6 (configuration only), B11, B12, F12 (jsdom, demo pin).
- **Scope:**
  - Per D1, add Django 6.1 to `DJANGO_VERSIONS` in `noxfile.py`, to the `examples` session, to the explicit session lists in `tests.yml` and `publish.yml`, and to the classifiers (`Framework :: Django :: 6.1`). Keep 4.2 and its Python 3.14/3.15 skips. No upper bound on `django`.
  - The Django support policy text goes into `stability.md` in 06.62, which owns that file in Wave 1.
  - Make sure the Render demo deploys a tested Django. Without a cap it gets the newest release, so pin it in `requirements/demo.txt` or a constraint in `render.yaml`, or accept "newest" now that 6.1 is in the matrix and note it in `demo.md`.
  - Add pre-release `parse`/`serialize` (e.g. `rc` with `pre_n`) to `[tool.bumpversion]` so that `bump-my-version bump --new-version 1.0.0rc1` writes `1.0.0rc1` to all four files. Verify on a scratch copy only; do not bump.
  - `SECURITY.md`: supported versions become "latest 1.0 pre-release / 1.0.x". List all six apps.
  - `navigation_demo/tests.py`, the jsdom export test (`test_export_script_consumes_real_page_and_empty_data_with_text_content`): skip with a clear reason when `jsdom` can't be resolved. Mention `npm ci` in EXAMPLE-MANAGEMENT-COMMANDS.md. CONTRIBUTING.md belongs to 06.65 in this wave.
  - **Note:** 06.59 already touched `noxfile.py` (`CORE_TEST_EXTRAS`) and `.github/workflows/demo.yml`. Build on those versions.
- **Success criteria:**
  1. CI runs the core and example suites on Django 6.1 for Python 3.12–3.15, and they pass. A fresh `uv pip install .` resolves to 6.1.x, which is now in the matrix.
  2. A scratch-copy dry run of `bump-my-version` produces `1.0.0rc1` in `pyproject.toml`, `__init__.py`, `docs/index.md` and `README.md`.
  3. The example suite passes, or skips with a clear reason, without `node_modules`.
  4. `scripts/check_dist.py` still passes.
- **Effort:** S.

### Phase 06.64: Fix the README quick start and make every reference page reachable

- **Goal:** A visitor's first snippet passes `manage.py check`, and the sidebar shows every reference page.
- **Findings:** B7, B8, the reference-page part of B9, F9.
- **Scope:**
  - **README quick start:**
    - Add `cv_property_display` so the snippet passes `check` (`viewset.E240`).
    - State the base template, `CRUD_VIEWS_EXTENDS` and the crispy settings it relies on.
    - Complete the extras list (`[workflow]`, `[polymorphic]`).
    - Add a short "six apps / INSTALLED_APPS" table and a Python/Django support matrix, which uses D1.
    - Make the doc links absolute so they work on PyPI.
    - Keep the README-examples CI job green.
  - **Sidebar:** add `navbar.md`, `bulk_actions.md`, `manage.md`, `buttons.md` and `action_menus.md` to `docs/reference/.pages`. Link `action_menus.md` from `reference/index.md`. Add a test that every `docs/**/*.md` page is listed in some `.pages` file, or is explicitly excluded, so this cannot silently regress.
  - **Jargon in reference pages:** remove the process wording from `delete_view.md:422` ("Phase 7 stability reference"), `guardian.md:223,336,587`, `navbar.md:135` (D-55), `context_buttons.md:253-306` and `nested.md:598,614` ("stage 3a/3b/4"). Move measurement records and acceptance commands (`navbar.md:337`, `javascript.md:501`) to `docs/development/`.
- **Success criteria:**
  1. A test extracts the README snippet into a throwaway project, and `manage.py check` passes there.
  2. The nav-coverage test passes, and `mkdocs build --strict` passes.
  3. `grep -rnE "Phase [0-9]|stage [0-9][a-c]?|D-[0-9]{2}|Roastery" docs/reference` returns nothing.
- **Effort:** S–M.

### Phase 06.65: Run the Tabler and CoreUI test suites against core in CI (downstream canary, rc1 part of #434)

- **Goal:** A core PR that breaks the published Tabler or CoreUI theme shows up on that PR, and does not first surface in the theme's next CI run.
- **Source:** [#434](https://github.com/jacob-consulting/django-crud-views/issues/434), the Tabler and CoreUI part. The AdminLTE and Extensions rows and the decision to make the canary blocking stay on 1.1.0.
- **Evidence (2026-12-03):** I ran both themes' three suites against core `main` (`c21e54c`, Django 6.1.4).
  - **CoreUI:** all green (37 + 162 + 88 passed).
  - **Tabler:** 1 failure, `test_upstream_stock_adapters_cover_what_the_theme_script_did`. #433 changed `adapters.js` from `getAttribute("data-js-namespace")` to `dataset.jsNamespace`, with unchanged behaviour, and the theme test searches core's source for the literal string.
  - **Why nobody noticed:** the themes' CI installs core from `git+…@main`, but runs only on the theme's own pushes and PRs, so the break went unseen.
  - **The fix belongs in Tabler:** the maintainer files the Tabler issue, which replaces the source-text assertion with a behaviour check.
- **Scope:**
  - Add a new workflow `.github/workflows/downstream.yml`:
    - A matrix of `django-crud-views-tabler` and `django-crud-views-coreui`, on one Python/Django pair (the newest supported).
    - Check out the theme's default branch.
    - Install core from the PR checkout with `[workflow,polymorphic,guardian,ordered]`, plus the theme with `[test]`, using `--no-sources` (the theme's own nox pattern), so the theme's `git+…@main` requirement can't win.
    - Print the installed origins of `crud_views` and the theme package, like the `_INSTALLED_PROJECT_ORIGIN` check in core's noxfile.
    - Run the theme's three suites with their settings modules (`tests/crispy_<t>`, `tests/crud_views_<t>`, `tests/django_<t>`).
  - Triggers: PRs touching `src/**` or `pyproject.toml`, a weekly schedule, and `workflow_dispatch`.
  - Non-blocking: `continue-on-error: true` on the job, and not a required check.
  - A short CONTRIBUTING.md section on reading a canary failure:
    - core broke the contract: fix core, or treat it as a breaking change;
    - the theme test used core internals: fix the theme;
    - the theme itself is red: this is noise and can be ignored.
- **Not in scope:** AdminLTE (architecture under review by the maintainer), Extensions, making the job blocking, and the theme-side test fixes.
- **Success criteria:**
  1. The workflow runs on a PR that touches `src/**`, and the logs show that core was imported from the PR checkout, not from git main.
  2. CoreUI is green. Tabler is green once its brittle test is fixed upstream; until then, its expected red is documented in the phase summary.
  3. A deliberate break on a throwaway branch (e.g. renaming one class key) turns both rows red, while core's own suite would have passed it.
  4. The job never blocks a merge.
- **Effort:** S.
- **Files:** only the new workflow file and CONTRIBUTING.md, which no other Wave 1 phase touches.

---

## Wave 2: contract work that builds on Wave 1

### Phase 06.66: Classify the documented non-theme API and guard it in both directions (#89)

- **Goal:** Every name the reference docs tell users to import is explicitly stable, provisional or internal, and a test keeps stability.md and the code in sync.
- **Findings:** B3, F1, F11.
- **Scope:**
  - Add tiered entries to stability.md for:
    - tables (`Table`, `Link*Column`, `columns.*`)
    - the object_detail surface (config classes, `CrudViewsObjectDetailSettings`, the `CRUD_VIEWS_OBJECT_DETAIL_*` settings, the tag library, `cv_property_display` / `cv_object_detail_*`)
    - conditional groups
    - context buttons, `CardAction` and `ViewContext`
    - `AncestorPolicy` / `AncestorPermissions` / `context_buttons_default`
    - breadcrumb
    - deletion inspection
    - `Compact*` formsets, which fixes the "exactly the names exported" contradiction
    - `run_transition`
    - `RedirectChildView` and `ListViewFilterFormHelper`
    - the 14 template tags not covered by the reference. Four of them are used by the published themes (`cv_pagination`, `cv_language_selector`, `cv_render_list_action_form`, `cv_filter_header`), so they must be documented and tiered, not declared internal.
    - `ViewSetKeyFoundError` / `ViewSetNotFoundError` (`crud_views.lib.exceptions`, imported by the AdminLTE theme)
    - the vendoring API `crud_views.lib.vendor.vendor` / `VendorSpec` / `check_vendored` (used by django-crud-views-extensions)
    - a sentence on whether third-party apps may use `data-cv-*` attribute names (Extensions uses `data-cv-typeahead-*`): either reserve the prefix for core or allow namespaced sub-prefixes.
  - the base-template contract documented by 06.68 (the required `cv_*` blocks and the `cv_css`/`cv_js`/`cv_config`/`cv_messages` tags): **stable**. Whichever of 06.66 and 06.68 merges second adds the rows.
  - Default tiers under D3: **stable** for what the README, the tutorials and the published themes use; **provisional** for the rest.
  - Icons, assets and theme registration stay with Phase 7.
  - Add `CRUD_VIEWS_CONTEXT_BUTTON_TEMPLATE` to `settings.md`, and fix the stale "cached_property" text (`settings.md:473-478`).
  - Extend 06.62's import test into a two-way guard for core, guardian and object_detail:
    - Every listed name exists.
    - Every name in a public `__all__`, and every import in `docs/reference` code blocks, is either listed or explicitly marked internal.
- **Success criteria:**
  1. The guard test fails on a fabricated unlisted import, and on a listed name that doesn't exist.
  2. Phase 7 has only theme-surface items left in #89, and the non-theme part of #89 can be closed.
  3. `mkdocs build --strict` passes.
- **Effort:** M.

### Phase 06.67: Restructure the 1.0 migration guide for upgraders

- **Goal:** A 0.29.x user starts at "who this is for → run the checks → checklist" and reaches every change from a TOC.
- **Findings:** B10, the guide part of B9.
- **Scope:**
  - Move "Who this is for" and "Step zero: run the checks" to the top and add a TOC.
  - Group the issue-specific sections by area (views and Python, settings, templates/markup, JavaScript, extensions, experimental), and move the experimental material to the end.
  - Remove "Phase 06.x", "Roastery finding", "D-55", "stage 3a/4" and "repair handoff" wording (`migrating-1.0.md:108-131,175,342,536,1516,1578,1700,2219,2236`). Keep issue numbers as links, not bare `#nnn`.
  - Name `cv_label_visible` → `cv_label_mode` explicitly.
  - Update the CHANGELOG anchors that point into the guide.
  - Also remove the "Roastery finding 25, Phase 06.31" wording from the CHANGELOG (`CHANGELOG.md:107` on `c21e54c`).
- **Why Wave 2:** the content is final once Wave 1's changelog entries have landed, and no other phase in this wave edits the guide.
- **Success criteria:**
  1. Every `### Breaking` entry still maps to a guide section; the anchor cross-check from the review is turned into a test.
  2. No internal jargon matches the grep pattern from 06.64.
  3. `mkdocs build --strict` passes.
- **Effort:** M.

### Phase 06.68: Make the tutorial runnable part by part, and document the base template

- **Goal:** A new user who follows tutorial Parts 1–6 in order has a working project at the end of every part, and a test proves it.
- **Findings:** F2, F3, F10. The tutorial scored 3/10 in the review: followed in order, it breaks at the end of Parts 1, 2, 3, 4 and 6.
- **Root cause:** `test_docs_sync.py` checks 22 tutorial blocks against the *finished* example app (`library/*.py`, `project/views.py`). Its own docstring says unmarked blocks are "progressive intermediate states" that nothing tests.
- **Why Wave 2:** 06.62 edits tutorial Part 6 (the rename) and `library/views.py` in Wave 1.
- **Scope:**
  1. **Base-template contract (F3):**
     - Add a copy-paste minimal `base.html` to `docs/reference/templates.md` ("What to put in it") and to Part 1.
     - Cover the required blocks (`cv_content`, `cv_header`, `cv_filter`, `cv_context`, `cv_paragraph`), the calls to `{% cv_heading %}` and `{% cv_context_actions %}`, `{% cv_css %}`, `{% cv_js %}`, `{% cv_config %}`, `{% cv_messages %}`, and loading Font Awesome (icon-only actions render blank without it).
     - Today a natural `{% block content %}` template renders HTTP 200 with an empty body.
  2. **Self-contained parts (F2):**
     - **Part 1:** the project `urls.py` with `include("library.urls")`, login/logout URLs, a `home` view, and the base template. Either define `BreadcrumbMixin` in the tutorial or drop it; don't import the example project's. It ends passing `manage.py check`.
     - **Part 2:** a plain list table with no detail-link column. Show every import.
     - **Part 3:** cancel goes back to the list only (no `detail` key yet). Remove forward references to Contract and PROTECT.
     - **Part 4:** add the detail view and the `UUIDLinkDetailColumn` here. No `book_set` or book count yet.
     - **Part 5:** show every import (`ListViewFilterFormHelper` from `crud_views.lib.views.list`). Set up permissions with `createsuperuser` or the admin, or a short shell snippet, instead of the demo-only `seed`/`grant_model_perms`.
     - **Part 6:** the complete Book CRUD views (detail, create, update, delete), the `home` URL that `CRUD_VIEWS_BREADCRUMB_PREFIX` needs, and the author book count. It ends with full CRUD for Authors and Books, as Part 6 already promises.
  3. **Executable tutorial test:**
     - Each part ends with a collapsed "Checkpoint: your project after Part N" block: the complete files at that point, marked e.g. `<!-- cv-tutorial: part-3 library/views.py -->`.
     - A new example-suite test builds a fresh project in a temp directory from checkpoint 1, then 2, …, then 6. After each checkpoint it runs `check` and `migrate`, and loads the pages that part promises with the Django test client (status 200 and a recognisable element).
     - Inline narrative blocks may stay unmarked, and the existing `cv-sync` blocks keep checking snippets against the finished example.
     - **Why checkpoints:** the checkpoint blocks are the single source of truth, which is simpler to trace than six snapshot directories or code generated from prose.
  4. **Screenshots (F10):** once the content is settled, regenerate the tutorial screenshots with `scripts/generate_screenshots.py`. In particular `tutorial-author-delete.png`, which shows a cascade delete with an active button although the text says Contract blocks the delete and Delete opens in a modal.
- **Contract consequence:** documenting the base-template blocks and tags makes them something users depend on. 06.66 lists them in `stability.md` as **stable**, and Phase 07 keeps them in the theme-surface inventory. If 06.66 merges first, this phase adds the rows itself.
- **Files:** `docs/getting_started/tutorial-*.md`, `docs/getting_started/index.md` if needed, `docs/reference/templates.md`, `docs/getting_started/assets/*.png`, one new test under `examples/bootstrap5/`, and `scripts/generate_screenshots.py` if it needs adjusting. None of these are touched by 06.66 (`stability.md`, `settings.md`, the guard test) or 06.67 (the migration guide).
- **Success criteria:**
  1. The tutorial test passes all six checkpoints on the supported Django versions in CI. A deliberately broken checkpoint (e.g. Part 2 referencing `detail`) fails it.
  2. A fresh project following the tutorial text loads every page each part promises. Run it once by hand, as in the readiness review, and record it in the phase summary.
  3. `test_docs_sync.py`, `test_doc_links.py` and `mkdocs build --strict` pass.
  4. No tutorial screenshot contradicts the text next to it.
- **Effort:** M–L, probably 3–4 plans: base template, Parts 1–3, Parts 4–6, and the checkpoint test with screenshots.
- **Fallback if Wave 2 gets tight:** ship step 1 plus a short "this tutorial shows the finished example; a step-by-step version is coming" note in rc1, and finish steps 2–4 for 1.0.0 final. Step 1 is reused, not redone.

---

## Wave 3

### Phase 07: Theme-surface stability policy (existing, scope per D3)

- **Goal:** unchanged. Theme authors can see exactly what they may rely on at 1.0.0, and a test stops drift.
- **Entry prerequisite:** #426 is met by 06.59.
- **Evidence for D3.** On 2026-12-03 I scanned the published themes read-only: `django-crud-views-tabler@1adca30`, `-coreui@8179260`, `-adminlte@7b7f384`, plus `-extensions@fd06c91`. They use:
  - **Python:** about 16 names, all registration and lookup functions: `register_button_classes`, `register_icons`, `register_icon_library`, `get_icons`, `get_libraries`, `resolve_icon`, `register_assets`, `register_js_namespace`, `register_tooltip_placements`, `register_data_prefix` and `register_label_mode_defaults`. Extensions also uses the vendor API; AdminLTE also uses two exception classes.
  - **Private imports in shipped code:** `_get_renderers` and `_icon_str`, in the Tabler and CoreUI `checks.py`.
  - **Class keys:** all 142 core keys and all 18 `workflow:*` keys are set by at least one theme, and no theme sets a key that core doesn't have.
  - **Icon keys:** every theme remaps all icon keys through its own icon library.
  - **Templates:** 9 of the ~129 are overridden: `modal/shell.html`, `snippets/form_frame.html`, `table/bootstrap5.html`, `tags/alert.html`, `tags/card.html`, `tags/list_filter.html`, `tags/list_filter.inner.html`, `view_card.content.html` and `tags/breadcrumb.html`.
  - **Template tags:** about 20 core tags.
  - **JavaScript:** no theme calls `cv.adapters` directly; Tabler's modal depends on the three modal element ids.
- **Tiers (D3):**
  - **Stable:**
    - the registration and lookup functions above
    - the new public icon helper (STAB-04)
    - all class key **names** (core and `workflow:*`) and all icon key **names**. A minor release may add keys, but not rename or remove them.
    - the 9 theme-overridden templates, by file name and documented context
    - the template tags the themes use
    - the modal element ids
    - `cv.adapters`, the JS namespace, the data-prefix registry and the class registry (already promised in stability.md)
  - **Presentation:** default class values and default icon glyphs may change in a minor release, with a changelog note.
  - **Provisional:** the context of all other leaf templates.
  - **Internal:** `_REGISTRY` and `_get_default_button_classes`. Theme tests should use the public `get_button_classes`.
- **Requirement changes to carry into REQUIREMENTS.md:**
  - **STAB-01:** "`stability.md` tiers the theme surface by category; the names are listed once, in the reference pages (icons, button classes, templates, JavaScript), with no wildcards." This replaces "explicit names in `stability.md`".
  - **STAB-02:** the tiers are stable, presentation, provisional and internal. "Provisional" reuses the experimental rule: a minor release may change it, with changelog and migration notes, and patch releases stay compatible.
  - **STAB-03:** the guard test compares each reference table with its code registry in both directions (`DEFAULT_ICONS`, `DEFAULT_BUTTON_CLASSES` plus the workflow keys, `LEAF_KEYS`/`LOCATIONS`, the stable template files, the tag library). It builds on the 06.66 guard instead of creating a separate `test_stability_doc.py`.
  - **STAB-04:** a public helper designed for the themes' use case, which both checks reduce to: e.g. `icons_for_library(prefix) -> list[tuple[key, name]]`, with or without an `is_library_renderer(prefix, renderer)` primitive. Both themes' `checks.py` stop importing `_get_renderers`/`_icon_str` (follow-up PRs in the theme repos).
  - **STAB-05:** also decides whether `crispy_floor` / `manage_report_floor` run in CI, or whether the floors are documented as best effort. 06.59 verified crispy and Pydantic floor parity (`7e3d964`), which is useful evidence for that decision.
  - **STAB-06:** unchanged.
- **Canary:** the Tabler and CoreUI canary from 06.65 runs during this phase. STAB-04's helper and the theme follow-up PRs are exactly the kind of change it should watch. The AdminLTE and Extensions rows and blocking mode stay on [#434](https://github.com/jacob-consulting/django-crud-views/issues/434) (milestone 1.1.0).
- **Effort:** M.

## Wave 4

### Phase 08: Cut 1.0.0rc1

- **Goal:** `1.0.0rc1` is tagged from a branch on which this review's rc1 checklist is green.
- **Findings:** B6 (cut).
- **Scope:**
  - Rename "Unreleased" to `1.0.0rc1` with its date; this includes 06.59's `### Maintenance` entry.
  - Run `bump-my-version bump --new-version 1.0.0rc1` using the 06.63 configuration.
  - Leave the classifier at Beta; switching to Production/Stable happens at final.
  - Build, run `scripts/check_dist.py` and upload to TestPyPI.
  - Install from TestPyPI into a fresh project and run the README quick start.
  - Re-run the readiness gates and record the results: full suite, example suite (including the 06.68 tutorial checkpoints), ruff, `mkdocs build --strict`, the Playwright crawl, and the import and guard scripts.
- **Success criteria:**
  1. The tag `v1.0.0rc1` exists and the publish workflow passes.
  2. A TestPyPI install runs the README snippet.
  3. Every B1–B12 item in RELEASE-READINESS.md is ticked or explicitly waived.
- **Effort:** S.

---

## After rc1: the release-candidate period (decided 2026-12-03)

- **Duration:** at least **6 weeks** from the `v1.0.0rc1` tag. The period ends when the maintainer decides, not automatically at 6 weeks.
- **Validation:** during the period, the maintainer upgrades the maintainer's own downstream projects and customer projects from 0.30 to 1.0.0rc1. That is the real test of `migrating-1.0.md` and of the frozen surface. Every upgrade friction is a finding:
  - a missing or unclear migration step
  - a check that should have caught something
  - a public name or hook that a project needs but that is not stable
  - a bug
- **Recording findings:** open each finding as a GitHub issue on milestone 1.0.0. Optionally give it a dedicated label (e.g. `rc-feedback`), so the end-of-period decision reads from one list.
- **Decision at the end of the period:**
  - **No changes needed:** release 1.0.0 final from the rc1 code, plus the 1.0-final backlog below.
  - **Changes needed:** make them and tag **1.0.0rc2**, then decide again. The length of the rc2 period is decided at that point, based on what changed. A change to the stable surface affects downstream projects again, so it usually needs a renewed upgrade check of the projects it touches.
- **What else runs during the period:**
  - the 06.65 downstream canary, staying green, with Tabler fixed upstream
  - the 1.0-final backlog below
  - the theme follow-up PRs that move Tabler and CoreUI off `_get_renderers`/`_icon_str` (STAB-04)
- **Release mechanics for an rc2:** the same as Phase 08: changelog section `1.0.0rc2`, `bump-my-version bump --new-version 1.0.0rc2`, TestPyPI, re-run the gates.

---

## Process notes

- **Inserting phases:** use the usual GSD insert flow for 06.60–06.68 and 08. Use `$gsd-workspace --new` per phase, following the CLAUDE.md worktree convention (e.g. `cv-phase-06-60`, branch `gsd/phase-06.60`).
- **Codebase maps:** per the updated CLAUDE.md rule (AGENTS.md is a symlink to it), refresh `$gsd-map-codebase` on `main` when starting a phase, not after `$gsd-ship`. Refresh once before creating each wave's worktrees, now as well since 06.59 has merged, and never inside a phase branch.
- **Merge order within a wave:** any order. Rebase the remaining branches on `CHANGELOG.md` only.
- **ROADMAP and STATE bookkeeping on `main`:**
  - The 06.59 entry is still unticked (`- [ ] **Phase 06.59 …`), and STATE.md says "executing / Next: $gsd-execute-phase 06.59" although #433 is merged. Close these out before inserting the new phases.
  - Then update Phase 07's "Additional ordering" list to name 06.60–06.68 as "must settle before this freeze".
  - Fix the older 06.33/06.55 progress-row drift at the same time (F13).

## Out of scope for rc1 (1.0-final backlog, from RELEASE-READINESS.md)

Suggested grouping for a later wave, so these don't need re-planning:

| Candidate phase | Findings | Effort |
|-----------------|----------|--------|
| Settle the system-check contract: settings type errors as messages, decide whether IDs are public and remove duplicates, add a check-ID reference page | F6 (K2, K4) | M |
| Final release hygiene: classifier, SECURITY.md 1.0.x, WR-01..03 triage, #432 doc fix, Dependabot PRs | F8 (rest), F13, F14 | S |
| Narrow the broad `except Exception` sites that 06.59 kept (`templatetags/crud_views.py:382,653`, `icons.py:172`, `button_classes.py:288`) | M7 residual | S (post-1.0) |
