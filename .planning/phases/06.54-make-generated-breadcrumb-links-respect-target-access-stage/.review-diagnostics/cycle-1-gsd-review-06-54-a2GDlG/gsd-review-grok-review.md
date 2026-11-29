I'll verify each plan against the current breadcrumb, link-access, and test sources before judging coverage.
## 06.54-01

The builder split is right: gather guard or scoped ancestors first, then decide each non-active generated destination with the private full check. Task 1 cannot meet its own 403 tracer on the views it names.

**Strengths**
- Denied items already resolve to `url=None` once `url_name` is absent, and the stock tag already renders that as text. `src/crud_views/lib/breadcrumb.py:39-53`, `src/crud_views/templates/crud_views/tags/breadcrumb.html:5-9`.
- Comparing against `_LINK_ALLOWED` is required. All three private outcomes are truthy strings. `src/crud_views/lib/link_access.py:16-18`, `src/crud_views/lib/link_access.py:139-144`.
- The first generated item is the template’s active item after reversal, so skipping that item matches `aria-current`. `src/crud_views/lib/breadcrumb.py:163-204`.
- `_resolved_ancestor` is the correct guard reuse seam and returns `None` without guard state, so the existing scoped `.get()` plus `Http404` path can stay. `src/crud_views/lib/ancestors.py:576-585`, `src/crud_views/lib/breadcrumb.py:240-246`.
- `make_view` is the only direct-builder helper, and its only external importer is `tests/test1/test_viewset_verbose_name_render.py:27`. A required keyword-only `user` covers the `AttributeError` on `request.user`.

**Concerns**
- **HIGH:** The tracer requires a Book-detail state denial to return 403, but it also says to use `BookBcDetailView` / `BookNoteBcDetailView`. Those are plain `DetailView`s. `cv_action_enabled` runs only in `CrudViewPermissionRequiredMixin.has_permission`, not in plain `dispatch`. `tests/test1/app/views.py:1056-1073`, `src/crud_views/lib/view/base.py:331-335`, `src/crud_views/lib/view/base.py:1327-1343`. Grants cannot create that 200/403 split either: both pages share the Publisher `view` ancestor gate. A state monkeypatch can strip the crumb and still leave the detail GET at 200.
- **LOW:** `django_assert_num_queries(2)` at `tests/test1/test_breadcrumb.py:299-303` counts every query. Nested checks load `ancestor.permissions` through `ContentType` and `Permission`. `src/crud_views/lib/viewset/__init__.py:496-498`. Task 1 already says to separate that SQL; the literal assertion cannot survive unchanged.

**Suggestions**
- Build the tracer on `DetailViewPermissionRequired` (and the list/update equivalents), registered on an isolated chain, as plan 02 already does. Do not mutate the global `*Bc*` classes.
- Assert Python identity from a spy on `_link_access`, not PK equality.

**Risk Assessment:** MEDIUM. The production shape is sound, but wave 1’s first acceptance test is impossible as written.

## 06.54-02

AC1–AC4 are assigned to real requests, call-argument identity, and first-build SQL. The Library and cost designs match the code. One Guardian policy instruction is easy to attach to the wrong ViewSet.

**Strengths**
- Permission-required list/detail/update is the path that turns state or permission denial into 403 for an authenticated user. `src/crud_views/lib/views/detail.py:22-23`, `src/crud_views/lib/view/base.py:1331-1343`.
- A parentless Book ViewSet still works with Book’s required Publisher FK and yields the four-item trail. `tests/test1/app/models.py:60-68`. `publisher-list` is the real router name. `tests/test1/test_int_pk.py:32`.
- `isolated_routes` restores the registry and still includes project URLs, so the Home prefix stays reversible. `tests/test1/test_ancestor_authorization.py:46-76`.
- The six-row input table matches `_link_access`: own object or `None`, nearest-first declared ancestry, rendering view only when `target.cv_viewset is view.cv_viewset`. `src/crud_views/lib/navbar.py:90-96`.
- Higher denial really does stop before nearer, own, and state. `src/crud_views/lib/link_access.py:129-144`. `actions[key]` is read from the target ViewSet. `src/crud_views/lib/ancestors.py:352-356`.
- Wrapping the first `cv_breadcrumb_get` is the right measurement. `get_context_data` already fills `_cv_breadcrumb_cache`. `src/crud_views/lib/breadcrumb.py:151-155`, `src/crud_views/lib/breadcrumb.py:280-282`.
- Grant reuse is per user object, so a fresh user after a grant change is required. `src/crud_views_guardian/lib/permissions.py:4-11`.

**Concerns**
- **MEDIUM:** “Configuring only the tested target key with `AncestorPolicy(...)`” does not name the ViewSet. The pair is taken from the destination ViewSet, not from Publisher. Putting it on Publisher leaves the Note list on the default higher `view` gate, so the host stays allowed and the crumb stays linked.
- **LOW:** A missing `change` key raises `ImproperlyConfigured` instead of denying. `src/crud_views/lib/ancestors.py:454-460`. The ancestor map must contain `change`; the user must lack the grant.

**Suggestions**
- Set `ancestor_policy` on the Note ViewSet only, `actions={"list": ...}` from detail and `actions={"detail": ...}` from update.
- Spy `_ancestor_has_permission` inside that destination’s `_link_access` call so other crumbs are not counted.

**Risk Assessment:** LOW. Acceptance is executable once the policy owner is explicit.

## 06.54-03

AC5 matches the files that still exclude breadcrumbs, and the release/migration pairing follows the pre-1.0 rule. The doc tests are specific enough to catch a leftover exclusion.

**Strengths**
- The exclusion sentences to edit are exactly `docs/reference/link_access.md:149` and `docs/reference/guardian.md:587`. The docs test requires `breadcrumbs` in that Guardian section. `tests/test1/test_link_access_docs.py:428-432`.
- The blanket query claim is `docs/reference/breadcrumb.md:102-103`. Replacing it is the right contract change.
- Extending the existing Unreleased “Link access hooks” bullet, including the universal missing-guard sentence at `CHANGELOG.md:16-17`, and pairing `docs/migrating-1.0.md:8-49`, is the required Breaking path. The eight stage-3a headings stay asserted at `tests/test1/test_link_access_docs.py:442-457`.
- `_section` / `_flat` are already imported in the docs test module. `tests/test1/test_link_access_docs.py:14`.
- Final gates keep production ownership in `breadcrumb.py` and leave the template, public checker, and manual-item goldens alone. `tests/test1/test_breadcrumb.py:513-520`.

**Concerns**
- **LOW:** Task 03-02’s own `<verify>` block lists only the docs file. The full suite, strict MkDocs, and Ruff live in the plan-level verification section. The action does point there, but it is easy to stop after the task command.
- **LOW:** `docs/reference/navbar.md:389` still points at breadcrumbs as separate work. It is not an exclusion sentence, so it will not fail the current assertion, but it will read as stale next to the new adoption text.

**Suggestions**
- Put the full-suite, MkDocs, and Ruff commands in task 03-02’s `<verify>` block.
- When deleting `breadcrumbs` from `link_access.md:149`, keep the sentence grammatical and keep site menus excluded.

**Risk Assessment:** LOW. Documentation scope is bounded and checked.

## Cross-plan

The three waves cover AC1–AC5 and decision1–decision6 without a new public API, decision cache, or template change. Plan 02 and plan 03 can prove the phase. Plan 01’s tracer, as written, cannot: plain `BookBcDetailView` never turns a state denial into 403. Fix that before execution; do not weaken the 403. Overall risk is **MEDIUM** until that tracer uses a permission-required target.
