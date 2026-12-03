# Release readiness: django-crud-views 0.30.0 → 1.0.0rc1

Review date: 2026-12-02 · Reviewed commit: `6a0fe2a` (main, Phase 06.58 / #431) · Analysis only; no code, docs or git
state changed.

Legend: **[ran]** = verified by running something in this review · **[read]** = inferred from reading source/docs.

## 1. Verdict

**NOT READY for 1.0.0rc1.** The code is in good shape, but the public API contract is not frozen yet, and the onboarding path doesn't work as written.

An rc means "this exact surface ships unless bugs are found." Today:

- **The contract that semver will protect is wrong in places and incomplete.**
  - `stability.md` lists two names that don't exist and gives wrong import paths for four classes.
  - About 80 names that the reference docs tell users to import are, by its own rule, internal.
  - The project's own plan says the surface freeze (Phase 7, STAB-01..06) and its prerequisite, SonarQube cleanup #426, come before the 1.0 bump. Neither has started.
- **The core is solid, and the remaining work is mostly contract, docs and release mechanics.** Engineering-wise the library looks rc-quality:
  - Lint and format are clean, and the wheel and sdist pass `check_dist.py`.
  - A focused security review found no High or Medium issue.
  - The example app runs across 1,400+ pages with one 500.
  - Experimental navigation is cleanly isolated.

  So the remaining effort is mostly S/M. The one large item is the Phase 7 decision work.

### Executive summary

- **Quality gates.**
  - `ruff check` and `ruff format --check` are clean **[ran]**.
  - Main suite: **21,223 passed, 0 failed, 98.29% coverage** (Python 3.12 + Django 6.1.4) **[ran]**.
  - Example suite: 878 passed, 1 failed. The failure is an undocumented `jsdom` dependency, not a product bug **[ran]**.
- **Security is a strength.**
  - Permission gates run on every HTTP method.
  - Bulk IDs are intersected with the scoped queryset.
  - Workflow transitions are re-checked on the server.
  - Nested IDOR is covered by tests.
  - There is no `csrf_exempt`, every redirect is built with `reverse()` or a signed token, and every `mark_safe` is justified.
  - Only Low findings remain, e.g. a polymorphic create URL with a bad content-type id returns 500 instead of 404 **[ran, probe]**.
- **stability.md disagrees with the code [ran].**
  - `OrderedDownViewPermissionRequired` and `ManageViewPermissionRequired` do not exist.
  - `CustomFormView`, `CustomFormNoObjectView` and `ManageView` cannot be imported from `crud_views.lib.views`.
  - Guardian has no import path.
  - Tables, breadcrumbs, context buttons, conditional groups, icons/assets and most of `crud_views_object_detail` are documented but not listed. This is [#89](https://github.com/jacob-consulting/django-crud-views/issues/89).
- **The 1.0 freeze is unfinished by the project's own plan [read].**
  - ROADMAP Phase 7 is "Not started"; STAB-01..06 are pending.
  - `stability.md:407-441` itself says the "repository-wide public-surface freeze" is not finished.
- **The release tooling cannot produce `1.0.0rc1` [ran, scratch copy].** `bump-my-version --new-version 1.0.0rc1` wrote `1.0.0`, because there is no `parse`/`serialize` for pre-releases.
- **Docs.**
  - `mkdocs build --strict` passes **[ran]**.
  - Five reference pages are missing from the sidebar: navbar, bulk_actions, manage, buttons, action_menus **[ran]**.
  - The tutorial cannot be followed in order; it breaks at the end of Parts 1, 2, 3, 4 and 6 **[ran]**.
  - The README "this is all you write" snippet fails `manage.py check` (`viewset.E240`) **[ran]**.
- **The migration guide covers every `### Breaking` entry [ran+read], but it is hard to use.**
  - It is 2,676 lines with no TOC.
  - "Who this is for" and "Step zero" sit around line 876.
  - Internal jargon ("Phase 06.31", "Roastery finding 25", "D-55", "stage 3a") leaks into user docs.
- **Packaging is mostly right.**
  - All six apps ship with templates, static files, migrations and `.po`/`.mo` **[ran]**.
  - But `django>=4.2.0` has no upper bound: a fresh install resolved **Django 6.1.4**, which is outside the 4.2/5.2/6.0 test matrix. The demo deploy (`render.yaml`) gets it too.
- **Example app [ran].**
  - Starts cleanly and exercises all six apps.
  - The Playwright crawl found one bug: `/workflow/campaign/?sort=state` returns 500. The same pattern is in `docs/reference/workflow_view.md:883`.
  - No JS console errors.
- **AUDIT.md (0.5.0)**: 23 of 26 findings resolved, 2 open by choice, 1 obsolete; see §6.
- **Maintainability (the project's hard rule).**
  - The library itself is maintainable.
  - The *contract* is not, as currently shaped. Freezing everything the docs mention, plus a 200-row experimental inventory, plus example internals in `stability.md`, gives one developer a very large semver surface.
  - Narrowing the stable surface is the lowest-cost route to rc1. Mark more as "provisional/internal" and keep example and process text out of policy pages.

### rc1 blockers

| ID | Area | Finding | Evidence | Effort |
|----|------|---------|----------|--------|
| B1 | API contract | stability.md names that don't exist or are at the wrong path: `OrderedDownViewPermissionRequired` (real name `OrderedUpDownPermissionRequired`), `ManageViewPermissionRequired` (ManageView already embeds `PermissionRequiredMixin`), `CustomFormView`/`CustomFormNoObjectView`/`ManageView` not exported from `crud_views.lib.views`, no Guardian import path | `stability.md:33-36,141-144`; `src/crud_views/lib/views/action_ordered.py:70`; `src/crud_views/lib/views/__init__.py:17-40`; `src/crud_views/lib/views/manage.py:30`; `src/crud_views_guardian/lib/__init__.py` empty; import script [ran] | S |
| B2 | API contract | Decide the `OrderedUpDownPermissionRequired` name *before* freezing: rename to `OrderedDownViewPermissionRequired` (keep an alias) or accept it explicitly. After 1.0 a rename costs a deprecation cycle | `action_ordered.py:70`; used in `docs/reference/ordered_view.md:49,79`, tutorial 6 | S |
| B3 | API contract | Classify the ~80 documented-but-unlisted names (#89) as **stable**, **provisional** or **internal**. Without this, rc1 ships with tables, breadcrumbs, context buttons, conditional groups, object_detail config/settings/tag library, icons/assets/vendor registries, `AncestorPolicy`, `CompactLayout`/`CompactColumn`, `run_transition` and `inspect_deletion` legally internal yet documented as the way to use the library | [#89](https://github.com/jacob-consulting/django-crud-views/issues/89); `stability.md:9`; docs import scan [ran] | M |
| B4 | Planning | Phase 7 (STAB-01..06, theme-surface tiers, public `is_library_renderer`, two-way guard test) is "Not started"; per ROADMAP it "merges last, before the 1.0.0 bump". Either do it, or formally move it out of the rc1 gate and narrow its scope (e.g. mark the theme surface "provisional" in 1.0) | `.planning/ROADMAP.md:88,2741`; `.planning/REQUIREMENTS.md:292-297,483-496`; `.planning/STATE.md:8` | L (or S if descoped) |
| B5 | Quality | [#426](https://github.com/jacob-consulting/django-crud-views/issues/426) (milestone 1.0.0, labelled bug): SonarQube reports 15 bugs and 4 vulnerabilities on main. These need triage before an rc. The ~1,000 code smells do not | issue body; planning docs make it a Phase 7 prerequisite | M (triage) |
| B6 | Release | `bump-my-version` cannot express `1.0.0rc1` (it silently writes `1.0.0`); the Unreleased changelog section has no version heading | `pyproject.toml:174-200`; scratch run [ran]; `CHANGELOG.md:3` | S |
| B7 | Docs | README headline snippet fails `manage.py check` (`viewset.E240`, missing `cv_property_display` on `ObjectDetailViewPermissionRequired`) | README quick start; scratch project [ran] | S |
| B8 | Docs | navbar, bulk_actions, manage, buttons and action_menus are missing from `docs/reference/.pages`. The first three are surfaces that stability.md declares stable | `docs/reference/.pages`; built site index [ran] | S |
| B9 | Docs | Internal process jargon in user policy/migration pages ("Phase 7 handoff", "Phase 06.31", "Roastery finding 25", "D-55", "repair handoff, not Phase 06.4 acceptance"); `stability.md` also says the "policy is effective as of 0.14.0" (76 breaking entries since) | `stability.md:5,407-441`; `migrating-1.0.md:342,536,1516,1578,1700,2219,2236`; `delete_view.md:422`; `guardian.md:336`; `navbar.md:135` | S–M |
| B10 | Docs | `migrating-1.0.md` reading order is inverted: twelve issue-specific sections before "Who this is for" (l.876) and "Step zero" (l.891); no TOC | `docs/migrating-1.0.md` | S–M |
| B11 | Packaging | No upper bound on Django: a fresh install gets 6.1.x, which is untested and not in the classifiers. For an rc, either cap `django<6.1` or add 6.1 to the nox matrix and classifiers | `pyproject.toml:27`; `.venv-rr` resolved 6.1.4 [ran] | S |
| B12 | Policy | `SECURITY.md` says the supported version is 0.16.x and lists only 4 of the 6 apps | `SECURITY.md:9-11,27-28` | S |

B1, B2 and B6–B12 are all small. B3 and B4 are maintainer decisions, not coding. They become cheap if the answer is "provisional unless proven".

---

## 2. Section 1: Is it ready for 1.0.0rc1?

### 2.1 Public API (stability.md vs code)

**Verified correct [ran]:**
- All other listed names import from their stated paths. That covers ViewSet/ParentViewSet, CrudView, `Variant`, button_classes, crispy including `Column1`–`Column12`, formsets, resource, navbar, bulk, link_access, workflow including `WorkflowInfo`, and polymorphic including every `*PermissionRequired` and `PolymorphicContentTypeForm`.
- `check_link_access(target, user, *, obj=None, known_ancestors=())` matches the doc. `LinkAccess` truthiness and string inequality behave as stated.
- All 11 lifecycle/transaction hooks exist, and so do all the bulk attributes and hooks.
- `WorkflowView.on_transition(self, info, transition, state_old, state_new, comment, user, data)` matches.
- There are no `DeprecationWarning` shims in `src/`, so no deprecations need removing before 1.0. Removed fields fail loudly instead, through guardian `viewset.py:15-30` and the E350/E360 checks.
- There are 0 TODO/FIXME markers in `src/`.

**Wrong names in the list:** see B1/B2.

**Unlisted but documented or used (selection):**

| Module | Names | Where users meet them |
|---|---|---|
| `crud_views.lib.table` | `Table`, `LinkDetailColumn`, `LinkChildColumn`, `UUIDLinkDetailColumn`, `columns.NaturalDayColumn/NaturalTimeColumn` | README, tutorial 2, ~28 docs files, every demo |
| `crud_views_object_detail.lib` | `ObjectDetailViewPermissionRequired`, `ObjectDetailMixin`, `PropertyConfig`, `PropertyGroupConfig`, `BadgeConfig`, `LinkConfig`, `x`; `conf.CrudViewsObjectDetailSettings`; 4 `CRUD_VIEWS_OBJECT_DETAIL_*` settings; 6-tag `crud_views_object_detail` library; `cv_property_display`, `cv_object_detail_*` | README, 7 reference pages, ~20 demos |
| `crud_views.lib.conditional` | the whole module (`ConditionalGroup`, `ToggleGroup`, `ValueToggle`, `QuerysetConditions`, …) | `conditional.md`, `faq.md` |
| `crud_views.lib.view` | `ContextButton`, `ChildContextButton`, `ParentContextButton`, `SiblingContextButton`, `CardAction`, `ViewContext`; `buttons.FilterContextButton`; `base.cv_is_modal_request` | context_buttons.md, card-list-view.md |
| `crud_views.lib.viewset` | `AncestorPolicy`, `AncestorPermissions`, `context_buttons_default` | nested.md, migrating-1.0.md:1569ff, faq.md |
| `crud_views.lib.breadcrumb` | `CrudViewBreadcrumbMixin`, `BreadcrumbItem` | breadcrumb.md:18,54 |
| icons/assets/theme | `crud_views.lib.icons.*`, `assets.Asset/register_assets`, `vendor.*`, `pipeline.cv_sources`, `register_data_prefix`, `register_js_namespace`, `register_tooltip_placements`, `register_label_mode_defaults` | icons.md, assets.md, theme.md |
| deletion | `inspect_deletion`, `DeletePreviewContribution`, `DeletePreviewBoundary` | delete_view.md:422 ("Phase 7 stability reference"), bulk_actions.md |
| formsets | `CompactLayout`, `CompactColumn`, `CompactWidgetCompatible`. stability.md:48 says "exactly the names exported", but these three exported names are missing, so the page contradicts itself | formsets.md |
| workflow | `run_transition` (in `__all__`) | migrating-1.0.md |
| views | `RedirectChildView`; `views.list.ListViewFilterFormHelper` | tutorial 5 |
| settings | `CRUD_VIEWS_CONTEXT_BUTTON_TEMPLATE` (documented only in context_buttons.md:89, not settings.md) | |
| template tags | 14 of 49 `crud_views` tags are not mentioned in the reference (`cv_actions_menu`, `cv_pagination`, `cv_render_filter`, `cv_language_selector`, `cv_user_in_group`, `cv_render_*` …); confirm each is internal, since copied theme templates call some of them | [ran] tag scan |

Only workflow and polymorphic have a guard test against stability.md (`tests/test1/test_public_api_surface.py`). Core, guardian and object_detail don't.

**Recommendation (maintainability rule):** don't promote all of these to stable.
- Stable: what the README and tutorials need, i.e. tables, object_detail config, breadcrumb mixin, context buttons, `AncestorPolicy`.
- Provisional: theme, icons, assets, vendor and deletion inspection.
- Then add one two-way guard test for the stable rows.

### 2.2 Pending breaking changes and experimental isolation

- **Isolation is clean [ran].** With every app except `crud_views_experimental` installed:
  - every submodule of the other five apps imports, and system checks run;
  - `sys.modules` contains no `crud_views_experimental*`, and the class registry has no experimental keys;
  - `CRUD_VIEWS_NAVS` and `CRUD_VIEWS_NAVIGATION_DIAGNOSTICS` are deliberately *not* fields of `CrudViewsSettings`.
- **Experimental leaks only through docs and the example.**
  - `settings.md:22-51` documents the two experimental settings, labelled "(experimental)" and excluded by `stability.md:166`. That's acceptable.
  - The example project's shell (`project/templates/project/nav.html`, `project/navigation.py`) is built on experimental navigation. A user copying the demo base template takes on an unstable API (see §5).
- **Open issue [#432](https://github.com/jacob-consulting/django-crud-views/issues/432).** The experimental tree loses its indentation under Tabler's `.list-unstyled`, while docs and migrating-1.0.md claim it survives. This is a doc inaccuracy, not a blocker.
- **No pending breaking changes in issues.** All open issues ([#314](https://github.com/jacob-consulting/django-crud-views/issues/314), [#211](https://github.com/jacob-consulting/django-crud-views/issues/211), [#210](https://github.com/jacob-consulting/django-crud-views/issues/210), [#286](https://github.com/jacob-consulting/django-crud-views/issues/286)) are explicitly post-1.0 or on the 1.1/1.2 milestones. The open breaking risk is the contract decisions in B2–B4.

### 2.3 CHANGELOG `### Breaking` → migrating-1.0.md

- Only *Unreleased* (68 entries) and *0.30.0* (8 entries) have `### Breaking` sections.
- An identifier and issue-number cross-match plus manual spot checks **[ran+read]** found every entry covered, with two weak spots:
  - `cv_label_visible` (renamed to `cv_label_mode`) is never named in the guide. Only `cv_no_label` is.
  - "Delete label is translatable" and "current-view button renders `active`" are covered only implicitly, under silent breaks and markup.
- The project rule (Breaking ⇒ migration guide) is being followed.
- The guide states its scope: "0.29.x → 1.0.0", with 0.30 items tagged `[0.30]`.

### 2.4 Packaging [ran]

| Check | Result |
|---|---|
| Version sync | `pyproject.toml`, `crud_views.__version__`, `docs/index.md`, `README.md` all `0.30.0` ✔ |
| Wheel contents | 358 files. All 6 apps present: `crud_views` (93 py, 129 templates, 14 static, 1 migration dir, po+mo), `object_detail` (30 tpl, 1 js, po+mo), `workflow` (3 migrations, po+mo), `polymorphic` (po+mo), `guardian` (2 tpl, po+mo), `experimental` (4 tpl, 2 static, po+mo) ✔ |
| `scripts/check_dist.py` | `ok` for both sdist and wheel ✔ |
| Metadata | MIT license file included; `Description-Content-Type: text/markdown`; project URLs present. Summary is just "Django Crud Views", which is weak for PyPI. The classifier is still `4 - Beta` (fine for rc; change to `5 - Production/Stable` at final) |
| Extras | `workflow`, `polymorphic`, `ordered`, `guardian`, `all` ✔. README:94 omits `[workflow]` and `[polymorphic]` |
| Dependency bounds | Floors only, no caps. Django is the risk (B11). Floors for crispy/pydantic have nox sessions (`crispy_floor`, `manage_report_floor`), **but CI does not run them**: `tests.yml` calls only `tests`, `examples`, `package`. A partial suite (329 tests) passed at pydantic 2.2.1 [ran]; the full floor suite was not run |
| Matrix | `tests.yml` and `publish.yml` run py3.12–3.15 × Django 4.2/5.2/6.0 (4.2 skipped on 3.14/3.15) plus examples ✔. sdist is 3.8 MB because it includes tests/docs/examples on purpose |
| Release tooling | B6 |

### 2.5 Quality gates

See §8 for the full command log.

- `ruff check .`: **All checks passed** [ran].
- `ruff format --check .`: **856 files already formatted** [ran].
- Main suite `pytest tests -n auto --cov` (about 21,000 tests): **21,223 passed, 0 failed, 4 warnings** in 23 min 19 s on Python 3.12 + Django 6.1.4; **coverage 98.29%** (12,028 statements, 206 missed; `fail_under = 88` met) [ran]
- Example suite (`examples/bootstrap5`, `pytest -n auto`): **878 passed, 1 failed, 350 subtests passed, 6 warnings** in 528 s [ran].
  - The failure is `navigation_demo/tests.py::test_export_script_consumes_real_page_and_empty_data_with_text_content`, with `Cannot find module 'jsdom'`.
  - It needs `npm ci` at the repo root (CI does this, `tests.yml:28`), but has no skip guard and the requirement isn't documented. It passes with jsdom present.
  - The 6 warnings are `UnorderedObjectListWarning` for `workflow.Campaign`, which has no `Meta.ordering`.

### 2.6 System checks

- **Covered.** The check families are `viewset.E002…E279/W246…W292`, `crud_views.E100…E365/W110…W362`, `crud_views_guardian.E001/W002` and `crud_views_workflow.E001/E002`.
- **Probes [ran]** of a bad parent name (E266), an undeclared `cv_permission` (E269), an unknown `cv_*` attribute (W280, with a "did you mean"), a missing extends template (E111), and invalid `MANAGE_VIEWS_ENABLED`/`HEADER_LEVEL` (E101/E107) all report actionable messages.
- **Gaps:**
  - **K1, rc1-cheap.** E002, E003, E200 and E201 don't say *which* viewset or view, or what value is wrong. Calls like `CheckAttributeReg(..., **check.REGS["name"])` pass `msg=`, which replaces the template that carries attribute, value and context (`src/crud_views/lib/check.py:13-22`; `viewset/__init__.py:244-245`; `view/base.py:203-204`) [read; probe ran]. Effort S.
  - **K2.** A wrongly typed setting (`CRUD_VIEWS_EXTENDS=123`) raises a pydantic `ValidationError` at import instead of a check message, and the error names the field rather than the `CRUD_VIEWS_*` setting [ran]. 1.0-final, S–M.
  - **K3.** Unknown keys in `cv_list_actions`/`cv_context_actions` aren't reported at startup. The tutorial's Part 6 passed `check`, then crashed at runtime with `key detail not registered` [ran]. Post-1.0 (or rc1 if the tutorial isn't fixed), S.
  - **K4.** Most `viewset.*` messages have no `hint`. Some IDs are reused for different conditions (E210, E211, W291, W292, E111). There is no reference page listing check IDs. If check IDs are meant to be stable, fix this before final (M); otherwise declare them internal.

### 2.7 Security (policy reference: SECURITY.md)

The review found no High or Medium issue. 944 tests across 9 security-related files passed [ran].

| Area | Status | Evidence |
|---|---|---|
| Permission gate on all view types | ✔ ancestors → model perm → action-enabled, on every HTTP method | `crud_views/lib/view/base.py:1215-1353` |
| Nested IDOR | ✔ 404 for child not under the resolved parent; tests for foreign parent | `base.py:284`; `test_authorization_matrix.py:915,1007`; `test_ancestor_resolution.py:403-417` |
| Bulk | ✔ IDs intersected with parent-scoped queryset, re-checked inside the transaction, uniform "unavailable" message | `lib/bulk/__init__.py:313-352`; `test_bulk_scope.py` |
| Workflow | ✔ server-side `get_available_user_state_transitions(user)`; forged transition tested | `crud_views_workflow/lib/execution.py:79`; `test_workflow_permissions.py:123` |
| GET side effects | ✔ Action/OrderedUp/Down are POST-only (405 on GET). The example crawl confirmed no GET mutates data [ran] | `test_action_ordered.py:128` |
| Guardian | ✔ `get_objects_for_user` on lists, per-object checks, E001 for a broken composition | `crud_views_guardian/lib/mixins.py:311` |
| ManageView | ✔ default `"yes"` but requires an active user in the `CRUD_VIEWS_MANAGE` group; superusers are not auto-admitted | `views/manage.py:72-125` |
| CSRF | ✔ no `csrf_exempt`; JS posts send the token | `modal.js:174`, `list.filter.js:35` |
| XSS | ✔ every `mark_safe` wraps escaped output; JSON only via `json_script`; `innerHTML` only with same-origin server-rendered HTML | `templatetags/crud_views.py:419,520,534,571,706` etc. |
| Open redirect | ✔ `?origin` must match a registered sibling key; cancel state is a signed, salted, size-limited token; no `HTTP_REFERER` | `base.py:935-970`, `lib/view/cancel.py`; `test_cancel_origin.py` |

Low/Info findings:
- **P1 (Low, probe confirmed).** `/…/create/ct/<bad id>/` returns **500** (`DoesNotExist`/`ValueError` in `crud_views_polymorphic/lib/utils.py:46-70`). Should be 404. 1.0-final, S.
- **P2 (Low, probe confirmed).** A plain core `*PermissionRequired` view registered on a `GuardianViewSet` silently checks only the global permission. Add a W-check. Post-1.0, S.
- **P3 (Info).** `CustomFormView*PermissionRequired` defaults to `cv_permission="view"` although it can write. This is documented; consider a note.
- **C1 (Low).** The filter-state POST (`lib/views/mixins.py:343-361`) stores any JSON value in the session, and a non-object body (e.g. `[]`) raises `AttributeError`, giving 500 instead of 400. Post-1.0, S.
- **SECURITY.md is stale** (B12).

### 2.8 i18n [ran, polib]

Only `de` is shipped, for all six apps.

| App | Entries | Untranslated | Fuzzy |
|---|---|---|---|
| `crud_views` | 341 | 0 | 0 |
| `crud_views_guardian` | 28 | 0 | 0 |
| `crud_views_workflow` | 19 | 0 | 0 |
| `crud_views_experimental` | 5 | 0 | 0 |
| `crud_views_object_detail` | 1 | 0 | 0 |
| `crud_views_polymorphic` | 1 | 0 | 0 |

- Every `.mo` matches its `.po`.
- `xgettext` isn't installed here, so extraction used an AST + `templatize` script instead of `makemessages`.

Gaps:
- **I1. Wrapped but missing from every catalogue**, so they show in English under `de`:
  - `"Invalid row."` and `"Additions are not allowed."` (`crud_views/lib/formsets/render_tree.py:271,275`; user-facing form errors).
  - `"Property"` (object_detail layout `group.html`s).
  - Two guardian config-table strings.
  - object_detail's `"Value"` is translated only because the guardian catalogue happens to contain it.
- **I2. Not wrapped at all:**
  - `"Object"`/`"Action"` headers (`crud_views/templates/crud_views/view_list.content.html:5-6`).
  - `"{{ n }} properties"`, which is also not pluralized (`crud_views_object_detail/.../layouts/accordion/group.html:12`).
- **I3.** About 9 stale guardian msgids. `WorkflowInfo` model fields have no `verbose_name`, and adding one after 1.0 creates a migration, so decide before final.

I1/I2 are cheap; do them before rc1 if possible, since a full extraction test would catch regressions. Otherwise they are 1.0-final items.

---

## 3. Section 2: What is missing?

### Blockers for rc1
B1–B12 in the table above.

### Blockers for 1.0.0 final

| ID | Area | Finding | Evidence | Effort |
|---|---|---|---|---|
| F1 | API | Two-way public-surface guard test for core, guardian and object_detail (like the experimental inventory test) | `tests/test1/test_public_api_surface.py` covers workflow/polymorphic only | M |
| F2 | Docs | Tutorial works in order: per-part imports, define or drop `BreadcrumbMixin`, delay `UUIDLinkDetailColumn`/`book_set`/Book until they exist, add Book CRUD views, `home` URL, auth URLs, project `urls.py`; remove dependence on demo-only `seed`/`grant_model_perms` | see §4.3 [ran] | M–L |
| F3 | Docs | Document the base-template block contract (`cv_content`, `cv_filter`, `cv_header`, `cv_context`, `cv_paragraph`; `{% cv_css %}`, `{% cv_js %}`, `{% cv_config %}`; Font Awesome) with a copy-paste minimal template in `templates.md` and tutorial 1. A natural `{% block content %}` template renders **HTTP 200 with an empty body** [ran] | `templates.md`; `tutorial-1-setup.md` | S–M |
| F4 | Example/docs | `?sort=state` 500: `tables.Column(accessor="state_badge")` is orderable but the accessor is a property. Add `order_by="state"` or `orderable=False` | `examples/bootstrap5/workflow/views.py:36`; `docs/reference/workflow_view.md:883` [ran, confirmed by reading] | S |
| F5 | Security | P1 polymorphic bad-ct 500 → 404 | `crud_views_polymorphic/lib/utils.py:46-70` | S |
| F6 | Checks | K2 settings type errors as check messages; K4 decide whether check IDs are public, deduplicate IDs, add a check-ID reference page | §2.6 | S–M / M |
| F7 | i18n | I1/I2/I3 if not done for rc1; add a full-extraction test (`makemessages --dry-run`-style) | §2.8 | S |
| F8 | Packaging | Run `crispy_floor` and `manage_report_floor` in CI, or drop the floor claims; document dependency floors (STAB-05); classifier → `5 - Production/Stable`; better PyPI summary | `.github/workflows/tests.yml`; `noxfile.py:89,197` | S–M |
| F9 | Docs | README: complete extras list, explain the six apps and `INSTALLED_APPS`, add a Python/Django support matrix, make links absolute (relative `docs/...md` links break on PyPI) | README:94,98,101,105,113 | S |
| F10 | Docs | Retake `tutorial-author-delete.png`: it shows a cascade delete with an active button, but the text says Contract blocks deletion and Delete opens in a modal | `docs/getting_started/assets/` | S |
| F11 | Docs | Add `CRUD_VIEWS_CONTEXT_BUTTON_TEMPLATE` to `settings.md`; fix stale "cached_property / requires migrations" text in `settings.md:473-478` | AUDIT L3 residual | S |
| F12 | Example | `jsdom` test needs a skip guard or a documented `npm ci`; add `Meta.ordering` to `Campaign`; pin or cap Django for the Render demo | `navigation_demo/tests.py:1507`; `render.yaml` | S |
| F13 | Process | Triage Phase 06.37 WR-01..03 (WR-03: xdist flake, possibly fixed by the lock in `test_ancestor_authorization.py:52-71`; unverified); fix ROADMAP status drift (06.33/06.55 rows vs ticked checklist); CLAUDE.md/AGENTS.md say pre-commit runs only ruff-format, but it also runs ruff-check | `.planning/STATE.md`, `.planning/ROADMAP.md` | S |
| F14 | Docs | Fix the #432 claim that indentation survives under Tabler, or fix the CSS | [#432](https://github.com/jacob-consulting/django-crud-views/issues/432) | S |

### Post-1.0
- **Checks:**
  - K3: report unknown `cv_list_actions` keys.
  - P2: Guardian W-check.
  - Missing-`template_name` check.
  - Make the broad `except Exception` sites more specific (`templatetags/crud_views.py:382,654`, `icons.py:172`, `button_classes.py:279`).
- **Robustness:**
  - C1: filter-state POST.
  - M6 residual: settings lists are shared until registration.
- **Docs:**
  - Move measurement records, acceptance commands and test paths out of reference pages (`navbar.md:337`, `javascript.md:501`) into `docs/development/`.
  - Split `theme.md` (1,630 lines) and `buttons.md` (1,169 lines).
  - Trim example-only rows from the stability inventory.
- **Example app:**
  - Filter home cards by access (`home.html:32`).
  - Make the `formsets/views.py:294` `LinkColumn` permission-aware.
  - Fix the seeding vs `demo.md` mismatch for developer and ServiceRequest.
  - Add charlie to EXAMPLE-MANAGEMENT-COMMANDS.md.
  - Use one docs base URL (latest vs stable).
  - In `settings_demo`, raise `ImproperlyConfigured` for a missing `SECRET_KEY` and turn diagnostics off.
  - Remove the dead `get_feature_groups`.
  - Add a theme demo, request-lifecycle hook demos and an asset-registration demo.
  - Decouple the base shell from experimental navigation.
- **Issues:** [#314](https://github.com/jacob-consulting/django-crud-views/issues/314), [#211](https://github.com/jacob-consulting/django-crud-views/issues/211), [#210](https://github.com/jacob-consulting/django-crud-views/issues/210), [#286](https://github.com/jacob-consulting/django-crud-views/issues/286); Dependabot PRs [#417](https://github.com/jacob-consulting/django-crud-views/pull/417), [#390](https://github.com/jacob-consulting/django-crud-views/pull/390), [#388](https://github.com/jacob-consulting/django-crud-views/pull/388).
- **Source cleanup:** dead `renamed_attributes` (`src/crud_views/lib/view/meta.py:13`) and about 82 phase/decision-ID comments in `src/`.

---

## 4. Section 3: Is the documentation complete and good?

### 4.1 Build and reachability [ran]
- `mkdocs build --strict`: **passes, 0 warnings**, no broken links or anchors.
- Navigation comes from awesome-pages `.pages` files.
  - `docs/reference/.pages` has no `...` catch-all, so unlisted pages drop out of the sidebar silently. The strict build cannot catch this.
  - Missing from the sidebar: `navbar.md`, `bulk_actions.md`, `manage.md`, `buttons.md`, `action_menus.md`. `action_menus.md` is not linked from `reference/index.md` either.
  - No nav entry points at a missing file.
  - All 16 screenshots exist and are referenced.

### 4.2 Correctness [ran]
- All **283** `from crud_views… import X` statements in docs code blocks resolve.
- **98** class-level `cv_*` assignments on documented base classes were checked, with **0** real mismatches.
- Hook signatures match the source: `cv_on_commit`, `cv_form_valid_hook`, `cv_get_atomic`, `cv_bulk_has_permission`, `cv_bulk_check`, `cv_action_enabled`, guardian `cv_create_has_access`, workflow `on_transition`, `check_link_access`.
- `settings.md` vs `CrudViewsSettings`: every `CRUD_VIEWS_*` field is documented with a matching default, except `CONTEXT_BUTTON_TEMPLATE` (F11).
- `INSTALLED_APPS` paths for workflow, polymorphic and guardian are correct.
- Known wrong snippets: README (B7), and `workflow_view.md:883`, whose table sorts into a 500 (F4).

### 4.3 Onboarding: tutorials 1–6 run literally in a fresh project [ran, Django 6.1.4]

| Part | Outcome |
|---|---|
| 1 Setup | `check` fails: `NameError: AuthorTable` ("defined in Part 2"). Not stated: `include("library.urls")`, where the base template lives, login URLs (anonymous users redirect to a non-existent `/accounts/login/`) |
| 2 List | Imports for `Table`, `UUIDLinkDetailColumn`, `tables` are never shown. With them, the list **crashes**: `ViewSetKeyFoundError: key detail not registered`; detail arrives in Part 4. The text promises a working sortable table |
| — base template | Biggest gap. A natural `{% block content %}` template gives a 200 with an empty body; the required `cv_*` blocks, `cv_css`/`cv_js`/`cv_config` and Font Awesome are never mentioned. Icon-only action buttons render blank without Font Awesome |
| 3 Forms | `BreadcrumbMixin` is an example-project class (`NameError`); `check` fails `viewset.E252` (`cv_cancel_keys` names detail, which doesn't exist yet); narrative refers forward to Part 6 |
| 4 Detail | Crashes: `'Author' object has no attribute 'book_set'` (Book arrives in Part 6) |
| 5 Filters/perms | Works once `ListViewFilterFormHelper` is imported from `crud_views.lib.views.list`; `seed()` relies on demo-only `grant_model_perms`, `Book`, `Contract` |
| 6 Books | `CRUD_VIEWS_BREADCRUMB_PREFIX` → `NoReverseMatch 'home'` on every page; Book detail/create/update/delete views are never defined but listed as actions (crash); `manage.py seed` is demo-only. With the missing views copied from the example, everything works |

**Root cause [read]:** the cv-sync mechanism (`test_docs_sync.py`) keeps the snippets identical to the *finished* example app. It cannot keep each part runnable on its own. The code is correct, but the tutorial is a tour of finished code rather than a step-by-step build.

### 4.4 The 1.0 story
- `stability.md`, `migrating-1.0.md` and the CHANGELOG are **coherent in content**:
  - The guide targets 0.29.x and tags `[0.30]` items.
  - Unreleased links to the guide.
  - Breaking-entry coverage is complete (§2.3).
- They are **weak in form**:
  - The guide is ordered newest-first, with entry points around line 876 and no TOC (B10).
  - There is jargon (B9), and 46 bare `#nnn` references.
  - `stability.md` holds example-project file paths, test-file names and "fresh-process proofs", which is maintainer material on a user policy page.
- **Could a 0.29.x user upgrade with these alone?** Probably yes, via "Step zero: run the checks", the check-ID table and the silent-breaks checklist, *once they find them* [read].

### 4.5 Quality
- **Tone and structure:**
  - The reference pages are thorough and accurate, but they read as specifications rather than guides.
  - Contract text, cost measurements ("Remeasured for stage 3a on 2026-11-25", `navbar.md:337`) and internal process are mixed together.
- **README:**
  - The pitch is good.
  - Problems: the headline snippet fails `check` (B7); it doesn't explain the base template and settings while claiming "this is all you write"; the extras list is incomplete; there is no support matrix; relative links break on PyPI.
- **Screenshots:** `tutorial-author-delete.png` is stale (F10). The others were updated on 2026-11-13 and were not compared against later markup.

### 4.6 Scores

| Area | Score | Reason |
|---|---|---|
| Reference | **7/10** | Accurate against the source (imports, settings, signatures). Loses points for 5 pages missing from the sidebar, process jargon and measurement records, and a mismatch with stability.md |
| Tutorials | **3/10** | The finished code works, but following the parts in order breaks in 5 of 6. Base-template contract, Font Awesome, imports, URLs and the Book views are all missing |
| Migration / stability | **5/10** | Content is complete and well cross-checked. Order is inverted, there is no TOC, jargon throughout, and the API list is wrong and incomplete |
| README | **5/10** | Sells well, but the main snippet fails `check`, extras are incomplete, there is no support matrix, and links break on PyPI |

---

## 5. Section 4: State of the example app (examples/bootstrap5)

### 5.1 Startup [ran]
- `check`: no issues. `migrate` and `seed` complete; seed creates `alice`, `bob`, `charlie` and `developer` (password = name) for 24 apps. `runserver` serves.
- No superuser is seeded. The crawl used a scratch `root` superuser.
- `settings_demo` (Render):
  - A missing `SECRET_KEY` gives a raw `KeyError` (`settings_demo.py:13`).
  - With `SECRET_KEY` and `RENDER_EXTERNAL_HOSTNAME` set, `check --deploy` gives only W004/W008, which are acceptable behind Render's TLS proxy.
  - After `collectstatic`, all 24 feature landing pages return 200 and `/admin/` returns 404.
  - `CRUD_VIEWS_NAVIGATION_DIAGNOSTICS="log"` is inherited, so production writes 2 JSON log lines per request.

### 5.2 Playwright crawl [ran] (depth 3; CDN assets served locally because the sandbox blocks the CDNs)

| User | Pages | Result |
|---|---|---|
| root | 350 | 349×200, **1×500** |
| alice | 350 | 349×200, **1×500** |
| bob | 350 | 346×200, **1×500**, 3×404 (race with the test's own delete) |
| developer | 324 | 320×200, 3×403, **1×500** |
| charlie | 41 | 21×200, 20×403 |

- **The 500 is the same for every user:** `GET /workflow/campaign/?sort=state` → `FieldError: Cannot resolve keyword 'state_badge'` (F4).
- **JS:** no console errors, page errors or failed requests.
- **Templates:** no error markers. The `{%` hits are deliberate teaching text.
- **No GET mutates data:** a database diff against a fresh seed showed only the crawl's own POSTs.
- **Forms exercised, all OK:**
  - author create/update/delete, with the confirm checkbox and flash messages;
  - bulk archive, including the review page for ineligible items;
  - workflow `wf_activate`;
  - polymorphic select → Truck → save.
- **Guardian without permission:** 403 (charlie 18×, bob 7×); anonymous gets 302 to login. No 500s.
- **403s reachable from visible links** (correct on the server, poor UX):
  - The home cards link every feature for every user (`project/templates/project/home.html:32`).
  - `formsets/views.py:294` uses a plain `tables.LinkColumn` for update.

### 5.3 Tests [ran]
- **878 passed, 1 failed** (jsdom, F12). 350 subtests passed.
- All collected: `test_docs_sync.py` (42), `test_doc_links.py` (118), `test_i18n.py` (52), 5 `project/test_*.py`, and 25 app `tests.py`.

### 5.4 Feature coverage

| Reference page | Demo |
|---|---|
| list/create/update/delete, ordered | library and most apps |
| detail_view (plain) | context_buttons, resources (most apps use ObjectDetailView) |
| object_detail_* (6) | object_detail |
| action_view, action_enabled, inaccessible_actions, action_menus | action_menus, disabled_actions, label_modes, resources |
| bulk_actions | bulk_selection |
| card-list-view | card_view |
| conditional | conditional, formsets_conditional, queryset_conditional |
| context_buttons, breadcrumb, navbar, modals, messages | context_buttons, breadcrumbs, navbar_demo, library/delete_demo, flash_messages |
| custom_form_view | custom_form, flash_messages, resources |
| formsets, nested, resources | formsets, nested, resources |
| workflow, polymorphic, guardian | workflow, polymorphic_demo, guardian_demo (+ delete_demo, navbar_demo) |
| link_access, experimental/navigation | navigation_demo |
| manage | auto-generated manage pages only (e.g. `/formsets/checklist/manage/` returns 200) |
| **theme** | **none**: `theming/` is a link page and `TABLER_DEMO_URL = ""` (`theming/views.py:10`) |
| **request_lifecycle** | **partial**: `cv_form_valid` overrides only; no `cv_on_commit`/`cv_atomic`/`cv_form_valid_hook` |
| **assets** | **partial**: only `{% cv_css %}`/`{% cv_js %}`, no asset registration |

- **Non-public API used in the example:** only names that are documented but missing from stability.md (tables, conditional, breadcrumb, context buttons, object_detail mixins, `crud_views_settings`). These are the same #89 gap.
- Underscored imports (`_REGISTRY`, `_REGISTRY_LOCK`, `_resolved_ancestor`) appear only in `navigation_demo/tests.py:32,73`.
- No deprecated API exists to misuse.

### 5.5 All six apps
All are in `INSTALLED_APPS` (`project/settings.py:54-61`) and are actually used:
- core: everywhere
- object_detail: ~20 apps
- workflow
- polymorphic
- guardian: 3 apps
- experimental: navigation_demo, **plus the main navbar of every page**

### 5.6 As a learning resource [read]
- **Good:** the per-app structure is consistent (models, views, seed, tests, source panels), and `library/views.py` reads well.
- **Heavy:**
  - `project/features.py` is 936 lines.
  - The Pygments source-panel tags.
  - The shell is built on *experimental* navigation.
  - `navigation_demo/tests.py` is 2,160 lines.
  - Test files run 3–5× the size of the views.
  - `queryset_conditional` breaks the `views.py` convention.
- **Docs mismatches:**
  - `EXAMPLE-MANAGEMENT-COMMANDS.md:4` omits charlie. Its commands `cv_access`, `cv_manage_group` and `cv_assets` work [ran].
  - `demo.md` says developer can read "across the seeded examples", but gets 403 on `/queryset-conditional/service-request/`.
  - Docs base URLs mix `/en/latest` (`home.html:13`) and `/en/stable` (`features.py:8`).
- **`render.yaml`** matches `settings_demo` (build/start commands, settings module, generated `SECRET_KEY`, Python 3.13, cron 03:00, write rates). But `pip install ".[all,examples]"` deploys whatever Django is newest (B11).

Overall the example app is in good shape and is no rc1 blocker beyond the Django cap.

---

## 6. AUDIT.md reconciliation (audit of 0.5.0)

Each finding was checked against the current code; none was assumed.

| # | Finding | Status | Evidence |
|---|---|---|---|
| H1 | `assert Exception` in x.py | Resolved | now `formsets/render_tree.py:294` `raise CrudViewError` |
| H2 | `except AttributeError` decides create/update | Resolved | `lib/views/mixins.py:40`; `delete.py:356` |
| H3 | Formsets poorly tested | Resolved | 14 `test_formset*.py` + `test_conditional_formset.py`; `fail_under = 88` |
| M1 | Loop variable shadows `index` | Resolved | `formsets.py:156,198,276` |
| M2 | Polymorphic formset mixin contradicts itself | Resolved | `formsets/mixins.py:192-198` |
| M3 | Unvalidated AJAX input | Resolved | `formsets.py:44,426-491` raise `BadRequest` |
| M4 | Check message discarded; "not"→"nor" | Resolved (but see K1: a *different* path still discards context for E002/E003/E200/E201) | `check.py:47-50` |
| M5 | Registry overwrites duplicates | Resolved | `viewset/__init__.py:207-210` |
| M6 | Shared settings list mutated | Resolved, small residual | copy-on-write `viewset/__init__.py:357-362`; lists still shared until registration |
| M7 | Swallowed exceptions | Resolved at cited sites; new broad catches | `exceptions.py:32-36`, `delete.py:217`; new: `templatetags/crud_views.py:382,654`, `icons.py:172`, `button_classes.py:279` |
| M8 | Import-time `get_user_model()` | Resolved | call-time only |
| M9 | Weak settings validation | Resolved (see K2 for type errors) | `settings.py:230-261` |
| M10 | UUID regex v4-only | Resolved | `path_regs.py:8`, `formsets.py:53` |
| L1 | 41 TODOs, dead code | Resolved | 0 TODO/FIXME in `src/`; #27–#34 closed |
| L2 | `my_new_tag` / taggit docstring | Resolved | `checks.py:35` |
| L3 | Permission caching | Resolved; docs drift | `viewset/__init__.py:473-505`; `settings.md:473-478` stale (F11) |
| L4 | JSON 500, session write on error, double delete check | Resolved | `views/mixins.py:351-354`, `session.py:72-74`, `delete.py:321` (but see C1: a non-object JSON body still 500s) |
| Dep | nox `bootstrap5` extra; `all` lacks guardian | Resolved | `noxfile.py:29`; `pyproject.toml:56-57` |
| Dep | python-box dependency | Open by choice | `settings.py:4`; the audit recommended keeping it |
| DevEx | `bump-patch` calls `bumpver` | Resolved (but see B6) | `taskfile.yaml:73` |
| DevEx | Malformed repo URL | Resolved | `pyproject.toml:90-94` |
| DevEx | Pre-commit lacks `ruff check` | Resolved; CLAUDE.md/AGENTS.md drift | `.pre-commit-config.yaml` |
| DevEx | No type checking | Open by choice | audit did not recommend it |
| Test | No `fail_under`; codecov informational | Resolved / by design | `fail_under = 88`; #106 |
| Docs | `docs/superpowers`, `docs/tbd` | Resolved | directories gone |
| Docs | UUID constraint / x.py undocumented | Obsolete | constraint removed; module renamed with docstring |

Recently closed bugs: of 23, 21 have tests citing the issue or covering the behaviour. For #308, a test file exists but I did not confirm that it covers the delete layout.

---

## 7. Suggested checklist

### To rc1
1. **Decide the contract scope (B3, B4).** Maintainer decision.
   - Record which documented modules are stable, provisional or internal.
   - Either run Phase 7 or explicitly descope the theme surface to "provisional at 1.0" and amend ROADMAP/REQUIREMENTS.
2. **Fix stability.md (B1, B2, B9):**
   - Correct the names and paths.
   - Settle `OrderedUpDownPermissionRequired`.
   - Add Guardian import paths.
   - Remove the Phase/handoff/example-internals text and fix "effective as of 0.14.0".
3. **#426 triage (B5).** Fix or waive the 15 bugs and 4 vulnerabilities, with the reasons recorded on the issue.
4. **Cap Django (B11):** use `django>=4.2,<6.1`, or add 6.1 to the matrix and classifiers. Pin the demo the same way.
5. **Docs quick fixes:**
   - README snippet (B7).
   - `.pages` entries for the 5 orphaned pages (B8).
   - Reorder migrating-1.0.md and add a TOC (B10).
   - SECURITY.md (B12).
6. **Cheap code fixes worth doing now:** K1 check messages, I1/I2 translations, F4 workflow sort (both example and docs), F5 polymorphic 404.
7. **Release mechanics (B6):**
   - Add pre-release `parse`/`serialize` to `[tool.bumpversion]`, or set `1.0.0rc1` by hand in all four files.
   - Rename "Unreleased" to `1.0.0rc1`.
   - Build and run `check_dist.py`, then TestPyPI.

### To 1.0.0 final
1. Two-way public-surface guard test (F1).
2. Make the tutorial runnable part by part, and document the base-template contract (F2, F3).
3. Settle checks: settings type errors become messages (K2); decide the check-ID policy and add a reference page (F6).
4. Floors: run the floor sessions in CI and document the floors (F8). Add a full i18n extraction test (F7).
5. README completeness; retake the stale screenshot; settings.md fixes (F9–F11).
6. Example-app hygiene (F12); planning drift and WR triage (F13); #432 doc fix (F14).
7. Classifier `5 - Production/Stable`; update SECURITY.md supported versions to `1.0.x`; final changelog cut.

---

## 8. Commands run

Run with a scratch venv `.venv-rr` (Python 3.12, `uv pip install ".[all,dev,test,examples]" -r requirements/demo.txt`), which resolved **Django 6.1.4**. Scratch output went to the session scratchpad; the repo was not modified.

| Command | Result |
|---|---|
| `ruff check .` (0.17.6) | All checks passed |
| `ruff format --check .` | 856 files already formatted |
| `pytest tests -n 8 -q --cov --cov-report=term` | 21,223 passed, 0 failed, 4 warnings; coverage 98.29% (gate 88%) |
| `uv build -o <scratch>/dist` | sdist 3.8 MB + wheel 451 KB built |
| `python scripts/check_dist.py <scratch>/dist` | ok (both) |
| `unzip -l` / `unzip -p … METADATA` on wheel | 358 files; all 6 apps with templates/static/po/mo (§2.4) |
| `mkdocs build --strict -d <scratch>/site` | Pass, 0 warnings |
| Import scripts for every stability.md name, and for 283 doc-snippet imports | see §2.1/§4.2 |
| Core-only (no experimental) import + `check` + `sys.modules` scan | clean isolation |
| Fresh `startproject` following tutorials 1–6 literally | breaks at Parts 1, 2, 3, 4, 6 (§4.3) |
| `examples/bootstrap5`: `manage.py check/migrate/seed/runserver`; `check --deploy` with `settings_demo` | OK; W004/W008 only |
| Playwright crawl (Node), 5 users, ~1,400 pages, + form flows | 1 distinct 500, no JS errors (§5.2) |
| `examples/bootstrap5`: `pytest -n auto -q` | 878 passed, 1 failed (jsdom), 528 s |
| 9 security-related test files, `-n 8` | 944 passed |
| Scratch probe tests (polymorphic bad ct, guardian composition, check messages, settings types) | P1, P2, K1, K2 confirmed |
| polib statistics + `.mo` vs `.po` comparison | complete catalogues; extraction gaps I1/I2 |
| `bump-my-version bump --new-version 1.0.0rc1` in a **scratch copy** | wrote `1.0.0`, B6 |
| pydantic 2.2.1 floor, subset (329 resource/manage/access tests) | passed; full floor suite not finished in 10 min on 4 cores |
| `gh api` issues, PRs, labels, milestones | 7 open issues, 3 Dependabot PRs; milestone 1.0.0 has #426 and #89 open |

**Not run, with reasons:**
- **Full nox matrix** (3.12–3.15 × Django 4.2/5.2/6.0): 11 sessions × about 21k tests, twice each, is not feasible on 4 shared cores. CI covers it. The local run used Python 3.12 + Django 6.1.4 only.
- **`makemessages`:** `xgettext` is not installed. A Python AST + `templatize` extraction was used instead.
- **JS unit tests** (`vitest`): not run, and `node_modules` is not installed at the repo root.
- **SonarQube:** no access. #426 figures are quoted from the issue body.
- **Live demo on Render:** not fetched.
