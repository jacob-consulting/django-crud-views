# Cross-AI Plan Review — Phase 06.53 (Cycle 3 Closeout)

Reviewed current plans (`b09cff7e`) read-only against repository and installed runtime source. No files were edited, no tests were executed, and planned test/fixture symbols are treated as declared future artifacts.

**Overall Verdict:** **Converged — ready for execution (0 HIGH, 0 MEDIUM, 0 LOW actionable concerns).** Prior Cycle 2 items **C6** and **C7** are **CLOSED** without regression, and Cycle 1 items **C1–C5** remain **CLOSED**.

---

## Closure Verdicts (C6–C7 and Preserved C1–C5)

| ID | Status | Source & Plan Verification |
|---|---|---|
| **C6** | **CLOSED** | All five newly prescribed non-empty `cv_path` literals now omit terminal slashes: `"create"`, `"delegating_create"`, `"deny_create"` (`06.53-01-PLAN.md:90,110,129,184`) and `"explicit"`, `"custom"` (`06.53-02-PLAN.md:107,162`), while `RegisteredList` retains `""` (`06.53-02-PLAN.md:89`, matching `src/crud_views/lib/views/list.py:25`). Every value satisfies `REGS["path"]` (`r"^$|^[a-z0-9_-]+(?:/[a-z0-9_-]+)*$"` at `src/crud_views/lib/check.py:18-21`, enforced as `E201` at `src/crud_views/lib/view/base.py:204`), and `ViewSet.get_path_view()` (`src/crud_views/lib/viewset/__init__.py:425-432`) appends the single trailing `"/"` without generating `//` routes. |
| **C7** | **CLOSED** | Tasks 1 and 3 (`06.53-01-PLAN.md:90,129,185`) explicitly require `guardian.conf.settings.GET_CONTENT_TYPE` to be assigned the dotted import string `"guardian.ctypes.get_default_content_type"` (matching `DEFAULT_CT` at `tests/test1/test_guardian_content_types.py:26` and Guardian's default at `.nox/tests-3-12-django-6-0/lib/python3.12/site-packages/guardian/conf/settings.py:41`), never a callable, while `PROXY_CT` remains `"tests.test1.test_ancestor_guardian.proxy_content_type"` (`tests/test1/test_ancestor_guardian.py:36`). This matches `import_string(guardian_settings.GET_CONTENT_TYPE)` in `.nox/tests-3-12-django-6-0/lib/python3.12/site-packages/guardian/ctypes.py:10-12`. |
| **C1** | **REMAINS CLOSED** | Distinct class-local `cv_viewset` and `cv_key` declarations (`06.53-01-PLAN.md:90,110,129`; `06.53-02-PLAN.md:89,107`), `CustomList`'s omission of class-body `cv_viewset`/`cv_key` with manual `register_view_class("custom_list", CustomList)`, and pre-call `is`-identity assertions remain intact (`src/crud_views/lib/view/meta.py:17-24`; `src/crud_views/lib/viewset/__init__.py:352-354`). Note that `CustomList` declaring `cv_path="custom"` does not trigger metaclass auto-registration (`meta.py:17` inspects only `attrs.get("cv_viewset")`). |
| **C2** | **REMAINS CLOSED** | `cv_folder_create` still constructs the `FolderProxy` parent `GuardianViewSet` with `AncestorPolicy(provider="none")` (`06.53-01-PLAN.md:110`), returning `True` at `src/crud_views/lib/ancestors.py:680-682` before temporary-model permission discovery (`src/crud_views_guardian/lib/viewset.py:131-138`) while exercising both real `_immediate_parent_access` call sites (`src/crud_views_guardian/lib/views.py:368,339`). |
| **C3** | **REMAINS CLOSED** | Plan 01 Task 3 (`06.53-01-PLAN.md:129`) still pins default concrete-model content-type parity (`app.change_publisher`) alongside `PROXY_CT` (`app.change_publisherproxy`, where preserved concrete `Publisher` and `Book.publisher` instances return `False` via `src/crud_views_guardian/lib/ancestors.py:79`), and Plan 03 Task 1 (`06.53-03-PLAN.md:90`) documents that configured-resolver boundary without promising instance casting. |
| **C4** | **REMAINS CLOSED** | Plan 03 Task 2 (`06.53-03-PLAN.md:103-104`, unchanged from Cycle 2) still qualifies both `docs/migrating-1.0.md` sections (`:116-118,:156` and `:2083-2085,:2113-2114`) and both `CHANGELOG.md` Unreleased `### Breaking` bullets (`:32-33` and `:441-447`). |
| **C5** | **REMAINS CLOSED** | Plan 03 Tasks 1–2 (`06.53-03-PLAN.md:90,104-105`, unchanged from Cycle 2) still place both `#418` notes under `### Fixed` (`CHANGELOG.md:520`), keep `check_link_access` out of `### Breaking` and `#414` at count 1 (`CHANGELOG.md:705`; `tests/test1/test_link_access_docs.py:179-194`), and preserve all phrase/paragraph pins (`:30-103,:149-176,:277-315`). |

---

## 06.53-01

### Summary
Normalizes `parent_model` to `parent.viewset.model._meta.concrete_model` in `GuardianCreateViewPermissionRequired._cv_guardian_create_parent` (`src/crud_views_guardian/lib/views.py:294-303`), aligns the three adjacent docstrings (`:263-279,:282-290,:330-332`), and adds real ORM regressions in `tests/test1/test_guardian.py` covering AC1–AC3 and the Guardian portion of AC6, with C6 and C7 resolved in Tasks 1–3 (`06.53-01-PLAN.md:90,110,129,184-185`).

### Strengths
- **Bounded, maintainable production fix (`CLAUDE.md:19-30`):** Changing the local `parent_model` operand at `src/crud_views_guardian/lib/views.py:294` fixes both the supplied-parent check (`:295`) and the resolved single-FK candidate check (`:303`) using `check_link_access`'s `_meta.concrete_model` rule (`src/crud_views/lib/link_access.py:64-65`), while preserving the supplied runtime instance, child-model guard (`:297`), M2M child exclusion (`:297`), `ObjectDoesNotExist` handling (`:301`), gate order (`:364-370`), and `_same_row` substitution (`src/crud_views/lib/ancestors.py:649-651,676-679`).
- **Clean C6 & C7 closure with zero side effects:** Slash-free `cv_path` values (`"create"`, `"delegating_create"`, `"deny_create"`) match `CreateView.cv_path = "create"` (`src/crud_views/lib/views/create.py:15`) and `E201` (`src/crud_views/lib/check.py:18-21`), producing distinct clean routes per ViewSet. Requiring `"guardian.ctypes.get_default_content_type"` (or `DEFAULT_CT`, `tests/test1/test_guardian_content_types.py:26`) before ViewSet construction guarantees `GuardianViewSet.default_permissions` (`src/crud_views_guardian/lib/viewset.py:131`) and `ObjectPermissionChecker` resolve through `import_string` (`guardian/ctypes.py:11`), while reloading `User` resets `_cv_guardian_checker` (`src/crud_views_guardian/lib/permissions.py:4-11`).
- **Sound scope discipline on deferrals:** Keeping the Round 1 proxy-M2M cross-product deferral (`06.53-01-PLAN.md:176`) avoids redundant fixture complexity because explicit M2M parents return at `src/crud_views_guardian/lib/views.py:295-296` before `:297`, and existing M2M controls run in Task 3's verification command (`:132`).

### Concerns
None.

### Suggestions
- Non-actionable execution detail: setting `cv_path="create"` explicitly on `ProxyBookCreate` and `FolderCreate` (`06.53-01-PLAN.md:90,110`) matches the inherited `CreateView.cv_path` default (`src/crud_views/lib/views/create.py:15`) and is harmless either way.

### Risk Assessment
**Low.** Production edits are confined to one local variable normalization and three docstrings in `src/crud_views_guardian/lib/views.py`, with early docstring-pin verification (`tests/test1/test_cancel_docs.py:196-227`) in Task 1.

---

## 06.53-02

### Summary
Adds exact registry-value identity validation (`any(registered is target for registered in viewset.get_all_views().values())`) in `check_link_access` (`src/crud_views/lib/link_access.py:41-46`) immediately after class and missing-ViewSet checks and before container/object validation or hook delegation, with AC4/AC6 regressions in `tests/test1/test_public_link_access.py` and C6 resolved in Task 2 (`06.53-02-PLAN.md:107,162`).

### Strengths
- **Exact identity and validation ordering:** Placing an `is`-based check over `viewset.get_all_views().values()` (`src/crud_views/lib/viewset/__init__.py:237-238`) right after `if viewset is None:` (`src/crud_views/lib/link_access.py:44-45`) rejects inherited unregistered subclasses (`src/crud_views/lib/view/meta.py:17-24`) before `known_ancestors` container checks (`:46-47`) and before `_link_access` (`:70`), avoiding `_registered_key`'s fallback to `view_class.cv_key` (`src/crud_views/lib/ancestors.py:256-261`) and dict-values equality semantics.
- **Clean C6 closure without disturbing C1:** `ExplicitList` (`cv_key="explicit_list"`, `cv_path="explicit"`), `CustomList` (inheriting `cv_viewset` and `cv_key="list"`, declaring only `cv_path="custom"`, manually registered via `register_view_class("custom_list", CustomList)`), and `RegisteredList` (`cv_key="list"`, `cv_path=""`) now form valid `E201`-compliant distinct routes (`<prefix>/`, `<prefix>/explicit/`, `<prefix>/custom/`) inside `isolated_routes` (`tests/test1/test_ancestor_authorization.py:56-58`), while `RegisteredCard` on a separate card-only ViewSet verifies `get_view_class("list")` (`src/crud_views/lib/viewset/__init__.py:375-379`; `src/crud_views/lib/views/card.py:23-24`).
- **Sound foreign-registry deferral:** Retaining the Round 1 deferral of an artificial cross-ViewSet inconsistent-registry fixture (`06.53-02-PLAN.md:153`) respects `CLAUDE.md:19-30` because the guard inspects only `target.cv_viewset.get_all_views().values()`.

### Concerns
None.

### Suggestions
- Incorporated execution guidance (no plan edit needed): keep `register_view_class("custom_list", CustomList)` inside `isolated_routes`'s `build(sfx)` callback before `isolated_routes` accesses the `@cached_property` `vs.urlpatterns` (`tests/test1/test_ancestor_authorization.py:56-58`; `src/crud_views/lib/viewset/__init__.py:434-435`), which aligns with Task 2's instruction `"Keep all setup in isolated_routes"` (`06.53-02-PLAN.md:107`).

### Risk Assessment
**Low.** Single inline guard at the public boundary; private package link consumers (`_link_access`, `_link_permission`), URL routing, and existing registered test targets remain unaffected.

---

## 06.53-03

### Summary
Unchanged from its approved Cycle 2 state (`06.53-03-PLAN.md:1-208`): updates `docs/reference/guardian.md`, `docs/reference/link_access.md`, `docs/migrating-1.0.md`, `CHANGELOG.md`, `tests/test1/test_link_access_docs.py`, and `06.53-VALIDATION.md` for AC5, then executes the full AC6 verification gates (`A` → `R` → `F` with `-n 6` → `.venv/bin/mkdocs build --strict`).

### Strengths
- **Zero regression from Wave 1 plan revisions:** Plan 03 references neither fixture `cv_path` literals nor `GET_CONTENT_TYPE` callable objects, and its C3 documentation instructions (`06.53-03-PLAN.md:90`) remain aligned with Plan 01 Task 3's default vs `PROXY_CT` grant behavior (`06.53-01-PLAN.md:129`).
- **Exact alignment with documentation surfaces and prose pins:** Preserves `test_public_reference_contract` (`tests/test1/test_link_access_docs.py:30-103`), `test_link_access_breaking_entry_names_both_hooks_and_links_the_migration_anchor` (`:149-176`), `test_public_checker_added_entry` (`:179-194`), `test_public_checker_migration_pointers` (`:277-315`), and `docs/development/stability.md:98-107` while placing both `#418` entries under `### Fixed` (`CHANGELOG.md:520`). Leaving the high-level checklist line at `docs/migrating-1.0.md:2441-2443` unchanged remains accurate because it links directly to `#nested-guardian-create-access`, which Task 2 qualifies in detail.
- **Complete multicore and strict-docs gate coverage:** Runs affected modules (including `test_cancel_docs.py`), authorization/trace/cost preservation globs via shell expansion, full `pytest tests -n 6 -q`, and strict MkDocs (`06.53-03-PLAN.md:107-116`), matching `CLAUDE.md:45-46,129-135`.

### Concerns
None.

### Suggestions
- Incorporated navigation advice (already recorded in `06.53-01-PLAN.md:191`; no plan edit needed): when editing `docs/migrating-1.0.md:154-158` and `:2076-2118`, keep an eye on the existing phrase assertions in `test_link_access_migration_bounds_create_overrides_and_parent_only_cancel` (`tests/test1/test_link_access_docs.py:390-410`) and `test_nested_guardian_create_migration_section_is_rewritten` (`:237-245`), which Task 2's first automated command (`06.53-03-PLAN.md:107`) verifies immediately.

### Risk Assessment
**Low.** Wave 2 depends on both disjoint Wave 1 plans (`06.53-03-PLAN.md:6`), routes any late code failure back to its owning Wave 1 plan (`:104`), and validates all prose and link anchors under pytest and `mkdocs build --strict`.
