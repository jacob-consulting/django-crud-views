# Cross-AI Plan Review: Phase 06.53, convergence cycle 3

**Verdict:** C6 and C7 are both closed against source, C1–C5 remain closed, and I found no new actionable concern in any of the three plans.

**Scope of evidence:** read-only review; I ran no tests and made no edits. Production source, tests and docs are unchanged since the reviewed baseline `8abd1e8b`. Revision `b09cff7e` touches only plans 01 and 02. I could not view its literal diff (the command was declined), so I confirmed its scope from line counts and the current literals: three action lines replaced in plan 01, one in plan 02, plus the Round 2 ledgers.

## 06.53-01

**Summary:** The narrow revision does what it says. The resolver correction, fixtures and grant pins are otherwise as approved in cycle 2.

**C6 closure — CLOSED.**
- The plan now prescribes `cv_path="create"` (`06.53-01-PLAN.md:90`, `:110`), `"delegating_create"` (`:110`) and `"deny_create"` (`:129`).
- All three match the path rule `^$|^[a-z0-9_-]+(?:/[a-z0-9_-]+)*$` at `src/crud_views/lib/check.py:19`, which E201 applies to `cv_path` at `src/crud_views/lib/view/base.py:204`.
- The router appends the slash itself (`src/crud_views/lib/viewset/__init__.py:429-432`), and each route is anchored (`:463`), so `create/`, `delegating_create/` and `deny_create/` stay distinct.
- The stock value is already `cv_path = "create"` (`src/crud_views/lib/views/create.py:15`), so the explicit assignment is redundant but harmless.

**C7 closure — CLOSED.**
- Tasks 1 and 3 (`06.53-01-PLAN.md:90`, `:129`) now require the dotted string `"guardian.ctypes.get_default_content_type"` or existing `DEFAULT_CT`, never a function object.
- Guardian resolves the setting with `import_string(guardian_settings.GET_CONTENT_TYPE)` (installed `guardian/ctypes.py:11`), and its own default is that same string (`guardian/conf/settings.py:41`).
- `DEFAULT_CT` is that string at `tests/test1/test_guardian_content_types.py:26`, and the same file already sets it by monkeypatch at `:396`.
- `PROXY_CT` remains a string constant at `tests/test1/test_ancestor_guardian.py:36`.

**Strengths**
- Setting the resolver before constructing ViewSets is necessary, and the plan keeps it: `default_permissions` resolves the content type once and caches it per ViewSet (`src/crud_views_guardian/lib/viewset.py:129-137`).
- The grant pins still match source. The permission name comes from the declared model (`viewset.py:131-135`), while the checker receives the supplied instance (`src/crud_views_guardian/lib/ancestors.py:79`). Under `PROXY_CT` (`test_ancestor_guardian.py:39-41`) a concrete input therefore looks up a different content type and denies, as task 3 asserts.
- The non-standard keys never reach permission-name lookup in their fixtures: provider `none` returns at `src/crud_views/lib/ancestors.py:681-682`, before `_permission_name` at `:685`.

**Concerns:** None.

**C1–C3 status:** remain closed. Distinct class-local keys and identity assertions, provider `none` at Folder parent construction, and the default versus proxy-specific grant pins are all still in the current task text.

**Suggestions (non-actionable):** `tests/test1/test_guardian_content_types.py:51` and `:60` already use `cv_path = "global/"`. That is pre-existing and out of scope; it only confirms C6 was a metadata-validity issue, not a runtime failure.

**Risk Assessment:** LOW. One resolver operand changes in production (`src/crud_views_guardian/lib/views.py:294`), reaching both checks at `:295` and `:303`.

## 06.53-02

**Summary:** The C6 correction is complete here too, and the registry-identity plan is unaffected by it.

**C6 closure — CLOSED.**
- Task 2 now prescribes `cv_path="explicit"` and `cv_path="custom"` (`06.53-02-PLAN.md:107`); `RegisteredList` keeps `cv_path=""` (`:89`), matching stock `src/crud_views/lib/views/list.py:25`.
- All three satisfy the rule at `src/crud_views/lib/check.py:19`.
- Routes are built per registry key from the class registered under that key (`src/crud_views/lib/viewset/__init__.py:456-465`), giving three distinct routes for `list`, `explicit_list` and `custom_list`.

**C7:** not applicable; this plan does not touch Guardian content types.

**Strengths**
- The new check cannot break existing public-checker tests. Every dynamically built target in `tests/test1/test_public_link_access.py` (`:276`, `:279`, `:310`, `:606`, `:726-729`) passes `cv_viewset` in its class attributes, so the metaclass registers it (`src/crud_views/lib/view/meta.py:17-24`).
- The no-ViewSet case at `test_public_link_access.py:189-191` still hits the earlier missing-ViewSet error (`src/crud_views/lib/link_access.py:43-45`).
- The documented examples use fixture-registered classes (`tests/test1/test_link_access_docs.py:128-143`).
- Placing the check directly after `link_access.py:45`, before the container check at `:46`, matches task 1's malformed-`known_ancestors` ordering pin.
- `CustomList` inherits `cv_viewset` without declaring it, so `attrs.get("cv_viewset")` is empty (`meta.py:17`) and only the explicit `register_view_class` call registers it (`viewset/__init__.py:352-354`).
- The card alias target is sound: `get_view_class("list")` returns the card class when only `card` is registered (`viewset/__init__.py:376-377`).

**Concerns:** None.

**C1 status:** remains closed. Unique keys and paths, manual-only `CustomList` registration and before/after identity assertions are intact.

**Suggestions (already incorporated):** register `CustomList` inside the `isolated_routes` build callback, because `urlpatterns` is cached and first read right after `build` returns (`tests/test1/test_ancestor_authorization.py:56-58`). Plan `:107` already keeps all setup in `isolated_routes`.

**Risk Assessment:** LOW. One inline identity predicate at the public boundary; private consumers and routing are untouched.

## 06.53-03

**Summary:** Unchanged since its approved cycle-2 state, and its source anchors still hold.

**C6 / C7:** not applicable; the plan prescribes no fixture paths or Guardian settings.

**Strengths**
- Both #418 notes go under Fixed (`CHANGELOG.md:520`), outside Breaking (`:7-455`). That keeps `"check_link_access" not in breaking` and the single `#414` count passing (`tests/test1/test_link_access_docs.py:189-192`).
- The 16 pinned Link access hooks substrings are exactly those at `test_link_access_docs.py:157-172`.
- The own-child passages the plan names are where it says: `docs/migrating-1.0.md:116-118`, `:156`, `:2083`, `:2114`, and `CHANGELOG.md:32`, `:445`.

**Concerns:** None.

**C3–C5 status:** remain closed; no regression from the plan 01/02 revision.

**Suggestions (non-actionable)**
- The checklist line at `docs/migrating-1.0.md:2442` stays accurate and links to the detailed section, as cycle 2 already concluded.
- `VALIDATION.md` records only the Round 1 mapping. Plan 03 owns that file during execution, so a Round 2 line is optional bookkeeping, not an acceptance gap.

**Risk Assessment:** LOW. Documentation and gates only; the affected, preservation, full and strict-docs lanes are unchanged.

## Cross-plan conclusions

- The two wave-1 plans still modify disjoint files, and plan 03 depends on both; the revision changed no ownership or ordering.
- The declined proxy-M2M cross-product and foreign-registry fixture remain bounded deferrals in the Round 1 ledgers. I found no source-proven reason to reopen them, and AC1–AC6 are all still mapped.
- This review certifies plan instructions against source only. No implementation exists, and none of the new tests has run.

CYCLE_SUMMARY: current_high=0 current_actionable=0
