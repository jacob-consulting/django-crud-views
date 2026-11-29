# Cross-AI Plan Review — Phase 06.53, convergence cycle 2

Reviewed plans at `774cef78` against current source. Read-only: nothing edited, no tests run. Plan citations use the `<action>` line of each task (`06.53-0N-PLAN.md:line`).

**Verdict:** C1–C5 are all RESOLVED. No HIGH or MEDIUM finding remains. One new LOW fixture detail (invalid `cv_path` literals, plans 01 and 02) is worth a one-line correction; the plans can go to execution.

## Closure of prior findings

| ID | Status | Evidence |
|---|---|---|
| C1 | RESOLVED | Every extra class now has a distinct key and a class-local `cv_viewset`: `delegating_create` (`06.53-01-PLAN.md:110`), `deny_create` (`:129`), `explicit_list` (`06.53-02-PLAN.md:107`). This satisfies the duplicate guard at `src/crud_views/lib/viewset/__init__.py:353`. `CustomList` omits `cv_viewset` from its class body, so `attrs.get("cv_viewset")` at `src/crud_views/lib/view/meta.py:17` cannot auto-register it; only the explicit `register_view_class("custom_list", …)` call does. Identity preconditions are required before each public call. |
| C2 | RESOLVED | `06.53-01-PLAN.md:110` constructs the Folder parent with `AncestorPolicy(provider="none")`. `_immediate_parent_access` returns at `src/crud_views/lib/ancestors.py:680-682`, before `_check_nested_auth` and `_permission_name`, so both real helper calls (`src/crud_views_guardian/lib/views.py:368` and `:339`) reach the resolver without permission rows for the temporary model. Recording every argument including `None` closes the pre-fix `[2, None]` shape from RESEARCH. |
| C3 | RESOLVED | `06.53-01-PLAN.md:129` pins both content-type modes; I traced both. Default: `get_default_content_type` uses `ContentType.objects.get_for_model(obj)` (concrete), so `GuardianViewSet.default_permissions` (`src/crud_views_guardian/lib/viewset.py:127-135`) yields `app.change_publisher` and both representations share one grant namespace. `PROXY_CT` (`tests/test1/test_ancestor_guardian.py:36-41`): the provider passes the preserved instance to `checker.has_perm` (`src/crud_views_guardian/lib/ancestors.py:79`), and Guardian filters by `get_content_type(obj)`. So proxy input allows, concrete input denies, and the Book fallback denies because its FK returns a concrete `Publisher`. That last outcome equals pre-fix behaviour (the resolver returned `None` at `views.py:303`), so calling it "existing provider semantics" is accurate. `06.53-03-PLAN.md:90` carries the limit into the reference without promising casting. |
| C4 | RESOLVED | `06.53-03-PLAN.md:104` names both migration sections, the provider-none paragraph, and both Unreleased Breaking bullets. They match source: `docs/migrating-1.0.md:116-118`, `:156`, `:2083-2091`, `:2113-2114`; `CHANGELOG.md:32-33` and `:441-448`. |
| C5 | RESOLVED | Both #418 notes go to the existing `### Fixed` (`CHANGELOG.md:520`). `test_public_checker_added_entry` (`tests/test1/test_link_access_docs.py:181-194`) stays unchanged: `_section` slices Breaking at the next `###`, so `check_link_access` in Fixed cannot leak in, and no second `#414` is added. The count of 16 pinned Link-access-hooks substrings matches `:158-175`. The three retained reference phrases match `:47-49`, and the paragraph markers match `:283`, `:289`, `:295`, `:301`. |

## 06.53-01

**Summary.** One operand change in `_cv_guardian_create_parent` (`views.py:294`), reaching both `isinstance` checks (`:295`, `:303`), plus three test tasks. Correctly scoped to the approved entry point.

**Strengths**
- The change is minimal and traceable: the supplied-parent branch (`:295-296`) already precedes the child/M2M branch (`:297`), so precedence falls out of the existing order.
- Patching `crud_views_guardian.lib.views._immediate_parent_access` covers both call sites, because the module imports the name directly (`views.py:11`). The expected counts of two (public) and one (direct) are right.
- The docstring pin runs early; the retained phrases "own child of a single-foreign-key nesting" and "M2M own children remain ambiguous and deny" are at `tests/test1/test_cancel_docs.py:223-224`.
- Reloading the user after each grant is necessary: the checker is cached on the user object (`src/crud_views_guardian/lib/permissions.py:4-11`).

**Concerns**
- **LOW (new, N1).** The plan prescribes `cv_path="create/"`, `"delegating_create/"` and `"deny_create/"` (`:90`, `:110`, `:129`). The package's own rule rejects a trailing slash (`src/crud_views/lib/check.py:18-21`, check E201 at `src/crud_views/lib/view/base.py:204`), and `get_path_view` appends the slash itself (`viewset/__init__.py:425-432`), giving `…/create//`. Nothing planned resolves these URLs or runs system checks, so no test fails, but the fixtures would pin configuration the package calls invalid.
- **LOW.** One fixture carries both the provider and the content-type resolver via indirect parametrization. The ordering requirement (set `GET_CONTENT_TYPE` before building ViewSets) is stated and matches the existing `proxy_content_types, routes` order (`test_ancestor_guardian.py:320-328`). No change needed.

**Suggestions**
- Drop the trailing slashes. The stock creates can inherit the default (`src/crud_views/lib/views/create.py:15`, `cv_path = "create"`); use `"delegating_create"` and `"deny_create"` for the others.
- If the single fixture gets awkward during execution, split into two small fixtures rather than adding branches.

**Deferred M2M cross-product: agree.** An explicit M2M parent under a proxy-declared parent executes the same line (`:295`) that AC1's parity test exercises. The existing M2M controls (`tests/test1/test_ancestor_helpers.py:72-76`, `test_guardian_parent_none.py`) cover the unchanged `:297` exclusion. Another fixture would add cost without reaching a different mechanism.

**Risk Assessment:** LOW.

## 06.53-02

**Summary.** One inline identity predicate after `link_access.py:45`, with a rejection test and three acceptance controls.

**Strengths**
- Placement is consistent with the issue: after the class and ViewSet checks (`:41-45`), before the container check (`:46`) and delegation (`:70`).
- Requiring `is` over `in` is right, since `dict_values` containment uses equality.
- "Existing cases pass unchanged" holds. Every existing public-test target declares a class-local `cv_viewset` and is therefore registered by identity: `core_targets` (`tests/test1/test_link_access.py:244-251`), `helpers` (`test_ancestor_helpers.py:49-58`), the auth-database views, and the inline `type(...)` targets at `test_public_link_access.py:276`, `:279`, `:310`, `:606`, `:726`. `test_public_missing_viewset` (`:189-195`) still hits the earlier error.
- The auto manage view also has a class-local `cv_viewset` (`viewset/__init__.py:213-214`), so manage targets are not newly rejected.
- The card alias control matches `get_view_class` (`viewset/__init__.py:375-379`) and `CardListView.cv_key = "card"` (`src/crud_views/lib/views/card.py:23`).
- The RED rationale is honest: `_watch_authorization` (`test_public_link_access.py:80-89`) replaces the hooks, so the missing error is the evidence, not `DENIED_STATE`.

**Concerns**
- **LOW (N1, same as plan 01).** `cv_path="explicit/"` and `"custom/"` (`:107`) violate the same E201 rule. Use `"explicit"` and `"custom"`.

**Deferred foreign-registry fixture: agree.** The guard reads only `target.cv_viewset.get_all_views()`. A class registered on some other ViewSet is rejected by the same absence-by-identity that `UnregisteredList` exercises; building it needs a deliberately inconsistent manual registration that no supported path produces.

**Risk Assessment:** LOW.

## 06.53-03

**Summary.** Reference, migration and changelog corrections plus the A → R → F → D gates and the validation record.

**Strengths**
- Every edit location and retained pin checks out against source (see C4/C5 above); the `guardian.md` input table and adjacent prose are at `docs/reference/guardian.md:360-390`.
- Not pinning the full error sentence in docs is correct: `docs/reference/link_access.md:20-21` already declares wording after the prefix non-stable.
- All gate files are tracked, including the `test_ancestor_*` and `test_access_trace*` globs. `test_cancel_docs.py` is now in lane A, and `VALIDATION.md` is in `files_modified`.
- Late source defects are routed back to the owning plan with a rerun requirement.

**Concerns**
- **LOW (new, N2).** A third own-child statement sits outside the two named sections: the Silent-breaks checklist at `docs/migrating-1.0.md:2441-2443` ("use `cv_create_has_access` for an explicit parent or foreign-key own child"). It stays true after the fix, and the overlap case is a deny-to-allow correction, not a silent break. Leaving it unchanged is defensible; the executor should record that as deliberate so the "every own-child description" wording at `:104` is not read as covering it.
- **LOW.** `test_issue418_reference_contract` will pin the proxy-specific content-type outcome in prose. Word it as a current-behaviour limit of the configured resolver, not a guarantee, so a later provider change is not blocked by a docs pin.

**Risk Assessment:** LOW. The remaining risk is execution-time prose drift against the many phrase pins, which the per-task docs lane catches.

## Cross-plan analysis

- **Ordering.** Wave 1 files are disjoint. Plan 01's public calls stay valid once plan 02's guard lands, because every plan-01 target is registered by identity and asserted so.
- **Scope and maintainability.** Production change is one operand and one predicate, plus docstrings. No helper, configuration, cache or registry abstraction is added.
- **Security.** Gate order at `views.py:364-370` and state-after-permission at `link_access.py:136-141` are untouched. Wrong-row grants, false overrides and pre-hook rejection each have a real, unmocked regression.
- **Performance.** A supplied parent returns at `:296` before any descriptor access. The child fallback legitimately performs one FK read, and the plan does not over-assert zero there.
- **Acceptance coverage.** AC1 (01/1), AC2 (01/2), AC3 (01/3), AC4 (02/1–2), AC5 (03/1–2), AC6 (03/2 lanes) are all mapped with no gap.

**Actionable before execution:** N1 only (drop trailing slashes from five `cv_path` literals). N2 and the wording note can be handled by the executor.
