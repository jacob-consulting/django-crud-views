I'll verify C1–C5 against the current plans and the two entry points in source, then cover all three plans.
C1–C5 are resolved. No HIGH or MEDIUM defect remains. The two explicit deferrals are justified.

## Closure

| ID | Status | Evidence |
|---|---|---|
| C1 | RESOLVED | Distinct class-local keys: `delegating_create` (`06.53-01-PLAN.md:110`), `deny_create` (`:129`), `explicit_list` (`06.53-02-PLAN.md:107`). That satisfies `register_view_class` (`src/crud_views/lib/viewset/__init__.py:352-354`). `CustomList` omits `cv_viewset` from its body, so `attrs.get("cv_viewset")` (`src/crud_views/lib/view/meta.py:17-24`) cannot auto-register it; only `register_view_class("custom_list", …)` does. Identity is asserted before public calls. |
| C2 | RESOLVED | `06.53-01-PLAN.md:110` builds the Folder parent with `AncestorPolicy(provider="none")`. `_immediate_parent_access` returns at `src/crud_views/lib/ancestors.py:680-682` before permission lookup, so both real calls (`src/crud_views_guardian/lib/views.py:368` and `:339`) reach the resolver without temporary-model permission rows. "Do not monkeypatch the provider" is limited to measurement. |
| C3 | RESOLVED | `06.53-01-PLAN.md:129` pins both modes. Default `get_for_model` is concrete, so `default_permissions` (`src/crud_views_guardian/lib/viewset.py:127-135`) yields `app.change_publisher` for both representations. `PROXY_CT` (`tests/test1/test_ancestor_guardian.py:36-41`) keeps the supplied instance; the provider passes that instance to `has_perm` (`src/crud_views_guardian/lib/ancestors.py:79`). Proxy allows; concrete and Book's concrete FK deny. `06.53-03-PLAN.md:90` states this limit and forbids casting. |
| C4 | RESOLVED | `06.53-03-PLAN.md:104` names both migration sections, the provider-none paragraph, and both Unreleased Breaking bullets: `docs/migrating-1.0.md:116-118`, `:156`, `:2083-2085`, `:2113-2114`; `CHANGELOG.md:32-33` and `:441-448`. |
| C5 | RESOLVED | Both notes go under existing `### Fixed` (`CHANGELOG.md:520`). `test_public_checker_added_entry` (`tests/test1/test_link_access_docs.py:179-193`) stays unchanged: Breaking is sliced before Fixed, so `check_link_access` there cannot leak in, and `#414` stays at one (`CHANGELOG.md:705`). The 16 hook phrases match `:156-173`. |

## 06.53-01

**Summary.** One operand change in `_cv_guardian_create_parent` (`views.py:294`), reaching both `isinstance` checks (`:295`, `:303`), plus three regression tasks.

**Strengths.** Supplied-parent precedence already precedes the child/M2M branch (`:297`), so the approved order needs no new branch. Wrapping `crud_views_guardian.lib.views._immediate_parent_access` (`views.py:11`) covers both call sites; two public calls and one direct call match `:368` then `:339`. The docstring pin runs in task 1 and keeps the phrases at `tests/test1/test_cancel_docs.py:223-224`.

**Concerns.** LOW: prescribed paths `create/`, `delegating_create/`, and `deny_create/` (`:90`, `:110`, `:129`) fail E201 (`src/crud_views/lib/check.py:18-21`, `src/crud_views/lib/view/base.py:204`). `get_path_view` already appends the slash (`viewset/__init__.py:425-432`). Planned tests do not run system checks or reverse these URLs, so this does not fail AC1–AC3.

**Suggestions.** Use `create`, `delegating_create`, and `deny_create`, or inherit the stock create path (`src/crud_views/lib/views/create.py:15`).

**Deferred M2M matrix: agree.** An explicit M2M parent hits the same `:295` branch AC1 exercises. Existing M2M suites still cover the `:297` exclusion. No behavior is dropped.

**Risk Assessment:** LOW.

## 06.53-02

**Summary.** One inline identity predicate after the class and missing-ViewSet checks (`link_access.py:41-45`), before the container check (`:46`) and delegation (`:70`).

**Strengths.** `is` over `in` is required: `dict.values()` containment uses equality. The full sentence `"check_link_access requires a target registered with its own ViewSet."` does not collide with `"requires a target with a ViewSet."` The missing-ViewSet test (`tests/test1/test_public_link_access.py:189-195`) still hits the earlier error. Existing public targets declare class-local `cv_viewset` (`tests/test1/test_link_access.py:244-251`). Card alias matches `get_view_class` (`viewset/__init__.py:375-379`) and `CardListView.cv_key = "card"` (`src/crud_views/lib/views/card.py:23`). RED is correctly the missing error, because `_watch_authorization` (`:80-89`) replaces hooks.

**Concerns.** LOW: `cv_path="explicit/"` and `"custom/"` (`06.53-02-PLAN.md:107`) violate the same E201 rule. Same non-failing impact as plan 01.

**Suggestions.** Use `"explicit"` and `"custom"`.

**Deferred foreign-registry fixture: agree.** The guard reads only `target.cv_viewset.get_all_views()`. A class absent from its own registry is the same identity miss `UnregisteredList` already proves. A cross-registry fixture would not change the planned predicate.

**Risk Assessment:** LOW.

## 06.53-03

**Summary.** Reference, migration, and changelog corrections, then lanes A, R, F, and strict MkDocs.

**Strengths.** Edit targets match the current contract: Guardian input table `docs/reference/guardian.md:360-376`; public validation `docs/reference/link_access.md:37-53`. Not quoting the full error in docs matches the non-stable wording rule at `:20-21`. Paragraph anchors `"6. Review a custom"` and `"Custom \`ContextButton.get_context\` output"` match `tests/test1/test_link_access_docs.py:283-301`. `test_cancel_docs.py` is in lane A. Late source defects return to the owning plan.

**Concerns.** None that reopen AC5. The Silent-breaks line at `docs/migrating-1.0.md:2441-2443` is outside the two named sections. It remains true for a child-only Book; the overlap case is a deny-to-allow correction, not a silent break. Leaving it is consistent with the bounded edit.

**Suggestions.** Record that checklist exclusion in the summary so "every own-child description" is not read as covering `:2442`.

**Risk Assessment:** LOW. Phrase-pin drift is caught by the docs lane.

## Cross-plan

Wave 1 files do not overlap. Plan 01 public targets stay valid after plan 02 because each is registered by identity and asserted so. Production scope stays the two entry points: one concrete-model operand and one `is` predicate. No helper, configuration, cache, or registry abstraction. Gate order (`views.py:364-370`) and state-after-permission (`link_access.py:136-141`) are untouched. AC1–AC6 are mapped to plans 01/1–3, 02/1–2, and 03/1–2.
