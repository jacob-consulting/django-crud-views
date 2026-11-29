# Plan review: Phase 06.54 (stage 4, #419)

Reviewed read-only at `bad20381` on `feature/link-access-check-design`. I ran no tests or builds; findings come from reading source and read-only git queries. The design is sound and matches the six locked decisions, but two defects in plan 01 and one gate gap in plan 03 should be fixed before execution.

## 06.54-01

**Summary.** The production design is right and small: two private methods in the builder, gather ancestors first, then check each non-active generated item. The tracer's 403 expectation cannot be met on the fixture it names, and the automated main-integration check passes today on the wrong branch.

**Strengths**
- Gather-before-check is necessary, not stylistic. The own segment is emitted at `breadcrumb.py:164-198` before ancestors load at `:201`, and `link_access.py:130-132` denies any nested target whose parent is unknown.
- Guard reuse does not change label semantics. `_resolve_ancestor` in `ancestors.py` loads through `ancestor.get_queryset(view=view)`, the same queryset family as the builder's lookup at `breadcrumb.py:244`, and is stricter.
- Avoiding `_known_link_ancestors` alone is correct: it reads only guard state (`link_access.py:76-87`), so direct builders would lose their label-loaded objects.
- "First generated item is the active item" holds in every branch of `breadcrumb.py:164-198`, including the list page whose only item is its container.
- Prefixes are composed after reversal (`breadcrumb.py:204`), so leaving them unchecked needs no special casing.

**Concerns**
- **HIGH — the tracer's 403 is unachievable on the named chain.** Task 1 uses the existing `BookNoteBcDetailView`/`BookBcDetailView` and requires the Book detail request to return 403 on state denial.
  - `BookBcDetailView` is `CrudViewBreadcrumbMixin, DetailView` (`tests/test1/app/views.py:1056`), the plain view (`views/detail.py:7`).
  - The request path enforces state only in `CrudViewPermissionRequiredMixin.has_permission` (`base.py:1334`); plain dispatch (`base.py:331-338`) never calls `cv_action_enabled`.
  - The request will return 200. The research probe never recorded a 403 for that target either.
  - Fixing it inside this task means editing `tests/test1/app/views.py`, which is outside `files_modified`.
- **HIGH — the automated precondition is vacuous.** `git merge-base --is-ancestor main HEAD` succeeds on any branch cut from main.
  - Local `main` is `dbf1e6c4` and `origin/main` is `ae04cbb9`; `git branch -a --contains` lists the feature branch for both.
  - `git log main -- src/crud_views/lib/link_access.py` is empty on both, so stages 1–3 are not on main.
  - The real check exists only as prose in the action text. Local main also lags origin by two commits.
- **LOW — the 2-query pin conflicts with an explicit actor.** `test_ancestor_query_count` pins `django_assert_num_queries(2)` (`test_breadcrumb.py:299-305`). A non-superuser's first `has_perm` adds permission SELECTs, so it cannot stay literally intact as the plan implies.
- **LOW — fate of `_cv_breadcrumb_ancestors` is unstated.** The plan moves its lookup out but does not say whether the method stays, delegates or goes.
- **LOW — prefix mechanism is unnamed.** `breadcrumb_prefix` is read once at import (`settings.py:20-21,103`), so `override_settings` will silently do nothing. Existing tests monkeypatch `crud_views_settings` (`test_breadcrumb.py:207-209`).

**Suggestions**
- Drop the target-403 assertion from the plan-01 tracer and keep 200 host plus title-only built and resolved data. Plan 02 already proves 403 on permission-required fixtures.
- Replace the verify with a discriminating check after `git fetch`: `git cat-file -e origin/main:src/crud_views/lib/link_access.py`, plus `git merge-base --is-ancestor <#418 merge SHA> origin/main`.
- Name the actor strategy for the pinned count: a superuser or a pre-warmed permission cache.
- State that `_cv_breadcrumb_ancestors` is removed or kept as a thin wrapper.

**Risk: MEDIUM.** The production change is low risk; the two HIGH items are plan defects that would force unplanned deviations or let execution start on the wrong base.

## 06.54-02

**Summary.** Good acceptance coverage for AC1–AC4, with fixtures that can actually produce the required responses. Minor instruction conflicts only.

**Strengths**
- Permission-required views in isolated routes are the right choice; they are what makes 200/200/403 reachable (`base.py:1307-1343`).
- A synthetic Library fixture is justified. The shipped example (`examples/bootstrap5/library/views.py:134-160`) has no detail state rule or editor actor.
- The far-denial design matches the proven analog (`test_link_consumers.py:235-272`). Higher gates run outermost first (`link_access.py:114`), so "only the far Publisher event" is the real behaviour.
- Measuring the first `cv_breadcrumb_get` call is necessary, because `get_context_data` builds eagerly (`breadcrumb.py:280-283`).

**Concerns**
- **LOW — same query-pin conflict as plan 01.** Task 3 says to preserve the existing assertion and also attribute permission SQL separately; it needs one stated approach.
- **LOW — Home prefix mechanism unnamed** (see plan 01); `override_settings` would leave the trail at three items.
- **LOW — update-host grants.** The Note update host uses the Write pair, so it needs Book `change`, not only the "Book view grant" the text names. "Page-required grants" covers it implicitly.

**Suggestions**
- Take ownership of the "target returns 403" evidence that plan 01 cannot produce.
- Spell out the update-host grants and the monkeypatch for the prefix.

**Risk: LOW.** Tests only; failures route back to the single production owner.

## 06.54-03

**Summary.** The documentation scope is accurate and the section-scoped assertions are a real improvement. The final gate omits the suite that exercises breadcrumbs most broadly.

**Strengths**
- The passages to change exist as described: the exclusion sentences (`link_access.md:148-149`, `guardian.md:586-587`), the missing-guard summary (`guardian.md:593`) and the pinned phrase list (`test_link_access_docs.py:432-433`).
- The per-ancestor query claim appears only in `breadcrumb.md` Behavior notes; I found no copy in the nested, tutorial or card references.
- Extending the existing "Link access hooks" Breaking entry (`CHANGELOG.md:9-36`) keeps one narrative.

**Concerns**
- **MEDIUM — the examples suite is not a gate.** Final gates run only `pytest tests -n 6`.
  - Every example page uses the mixin (`examples/bootstrap5/project/views.py:7`), including nested Guardian (`guardian_demo/views.py:113-148`), Resource (`resources/views.py:79`) and object-detail views.
  - Configuration errors now propagate at render time, and that suite is the only real-request coverage of those compositions.
  - It runs separately (`noxfile.py:209-220`), and phases 06.50–06.53 all reported it as completion evidence.
- **MEDIUM — the documented override is not addressed.** `breadcrumb.md`'s Reference table lists `cv_breadcrumb_get()` as "override for full control". A project that rebuilds the trail there keeps unchecked links after upgrading, and neither the reference nor the migration task says so.
- **LOW — final gates sit outside the task verify.** Task 2's `<verify>` runs only the docs test; the full gates are in plan-level `<verification>`.
- **LOW — hooks run on every render.** They run even for modal fragments that do not show the trail (`breadcrumb.py:280-283`). This is worth one sentence in the reference.

**Suggestions**
- Add the examples run (`cd examples/bootstrap5 && pytest -n 6`, same interpreter) to the final gates and record its counts.
- Add one sentence to the reference and migration text: items built in a `cv_breadcrumb_get()` override are project-owned, like prefixes; overrides that call `super()` receive decided items.
- Repeat the full-suite and examples commands in Task 2's `<verify>`.

**Risk: MEDIUM** until the examples gate is added; LOW afterwards.

## Overall

- **Goal:** the plans achieve the phase goal with a bounded, explainable change that respects all six decisions and the maintainability rule. I found no scope creep and no security regression.
- **Ordering:** dependencies between the three plans are correct.
- **Fix before execution:**
  1. Plan 01's unachievable 403 on plain views.
  2. Plan 01's vacuous main check.
  3. Plan 03's missing examples gate.
- **Fix while editing:** the `cv_breadcrumb_get()` override note.
- **Not verified:** runtime behaviour of the proposed fixtures, and `ROADMAP.md`/`STATE.md` beyond the phase section.
