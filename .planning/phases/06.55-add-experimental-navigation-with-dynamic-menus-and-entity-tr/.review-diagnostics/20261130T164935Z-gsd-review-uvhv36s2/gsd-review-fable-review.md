# Cross-AI Plan Review — Phase 06.55 (cycle 8)

**Verdict:** Both cycle-7 findings (C7-R27, C7-R28) are closed at plan level. I found no HIGH and no MEDIUM concern. Two new LOW notes, both optional wording edits to tests added in the cycle-7 revision (plans 15 and 02). Nothing reopens a fixed decision.

**Method and limits:** read-only source inspection inside the repository; nothing was run. I read the cycle 1–7 adjudications and do not recount what they closed or rejected (icon glyph, nested landmark, `NavGroupsTest` helpers, anonymous menu, stable "no public accessor" sentences, staged guard windows, `src`-bound subprocess tests). UNCHECKABLE from repository evidence:
- Django internals: the `HttpRequest.resolver_match` default and whether `makemigrations` runs system checks.
- pytest `-k` matching rules.
- Bootstrap's `Collapse` behaviour.
- The `uv build --offline` backend cache.

## Closure check of the cycle-7 findings

| Finding | Status | Evidence |
|---|---|---|
| C7-R27 (MEDIUM), review routes inherit the detail path | **Closed at plan level** | See below. |
| C7-R28 (LOW), missing `request.resolver_match` | **Closed at plan level** | See below. |

**C7-R27**
- The hazard is real. `DetailView` sets both `cv_key = "detail"` and `cv_path = "detail"` (`src/crud_views/lib/views/detail.py:10-11`), and the route is built from `cv_path` alone (`src/crud_views/lib/viewset/__init__.py:425-432,463`).
- 08.1 now sets `cv_path='review'` beside `cv_key='review'` on all three classes, matching the working precedent (`examples/bootstrap5/navbar_demo/views.py:116-119`).
- The required evidence is discriminating. `resolve(review_url).func.view_class is get_view_class('review')` plus `response.context['view'].cv_key == 'review'` cannot pass on the detail view. A bare 200 could have.
- The sibling detail/update dispatch checks stop the review registration from shadowing them.

**C7-R28**
- The rule is stated once in the 01 contract, implemented in 02.2, documented in 11.1 and exercised at the real boundary in 15.2.
- The fixture matches production. `WriteRateLimitMiddleware` is appended after the whole base stack (`examples/bootstrap5/project/settings_demo.py:24-30`), so a real early 429 has `request.user` from `AuthenticationMiddleware` (`project/settings.py:76`) but no resolver match (`project/ratelimit.py:30-35`). The planned request carries an explicit user and `resolver_match=None`, which is that state.
- The patch point exists: `_limited` is a static method (`project/ratelimit.py:37-42`).
- The 429 page is the only resolver-less shell render. `project/templates/project/` holds `429.html` and no 404/500 template, so no error handler renders `nav.html` without a request.
- The explicit `getattr(request, 'resolver_match', None)` instruction matters because the one stable precedent dereferences it directly (`src/crud_views/lib/view/context.py:49`).

---

## 06.55-01

**Summary.** The contract now states the missing-resolver rule and still matches the shipped checker. No new concern.

**Strengths**
- `check_link_access(target, user, *, obj=None, known_ancestors=())` validates only at call time (`src/crud_views/lib/link_access.py:33-73`), so data-only records with deferred resolution fit it.
- GET validation and coordinate derivation keep a working precedent (`src/crud_views/lib/navbar.py:65,100-104`).
- "Do not resolve the current request path to manufacture missing route metadata" closes the obvious wrong fix for C7-R28.

**Concerns** — none new.

**Suggestions** — none.

**Risk: LOW.**

## 06.55-02

**Summary.** The missing/None policy is specific and independent of the literal-path and CRUD branches. One optional wording note on a new assertion.

**Strengths**
- Declared-model identity still mirrors the checker's expected type for own objects and ancestor slots (`link_access.py:56-57,67-68`).
- The stable `_same_row` stays untouched (`src/crud_views/lib/ancestors.py:649-651`).
- "Do not return early for the whole tree" keeps section highlighting alive on resolver-less requests.

**Concerns**
- **LOW (optional) — "no extra current-path resolve call" is ambiguous in the case the task prescribes.**
  - 02.2 requires a named node whose reversed URL equals the request path, and asserts no current-path `resolve`.
  - The 01 contract also requires converter normalization of the node's own arguments. An implementer could do that with `resolve(reverse(...))`.
  - In this case both calls receive the same path string, so a spy on `resolve` cannot tell them apart. The assertion either fails spuriously or silently constrains the implementation.

**Suggestions**
- Add one clause: with no current match, node-side normalization is skipped, so the test asserts zero `resolve` calls. Alternatively, name a private helper as the spy target.

**Risk: LOW.**

## 06.55-03

**Summary.** Unchanged since cycle 7; the settings and startup contract still holds. No new concern.

**Strengths**
- Check registration stays in `ready()`, matching `src/crud_views/apps.py:8-9`.
- 03.1's startup scenario resolves with a factory request, which 02.2 now explicitly supports.

**Concerns** — none new.

**Suggestions** — none.

**Risk: LOW.**

## 06.55-04

**Summary.** Unchanged; both renderers and the 17 slots fit the existing registry. No new concern.

**Strengths**
- The registry merges `crud_views_button_class_defaults` from every app config and raises on duplicates (`src/crud_views/lib/button_classes.py:212-222`). `CrudViewsConfig` declares none today (`apps.py:4-9`), so the addition is purely additive.
- The unknown-key check reads the merged defaults (`button_classes.py:384-408`), so the 17 keys are recognized and a typo still warns without a prefix exemption.

**Concerns** — none new.

**Suggestions** — none.

**Risk: LOW–MEDIUM** (surface size; plan 13 owns the guards).

## 06.55-05

**Summary.** Unchanged; the enhancer stays inside the adapter contract. No new concern.

**Strengths**
- The loader map and the isolated copy list that 05.1 extends are exactly where the plan says (`tests/js/helpers/load.js:9-12`, `tests/js/runtime-contract.test.js:8-10,24-31`).
- The CSS token guard reads only `manage.css` and `formset.css` (`tests/js/css-tokens.test.js:4-6`), so `navigation.css` adds no unowned obligation.

**Concerns** — none new.

**Suggestions** — none.

**Risk: MEDIUM** (first-click behaviour is proven only in plan 10; already adjudicated).

## 06.55-06

**Summary.** Count-only diagnostics with call-time mode reads. No new concern.

**Strengths**
- `settings.py` has no unknown-`CRUD_VIEWS_*` check (its only warning is `W110`, `src/crud_views/lib/settings.py:234`), so two raw-read settings without Pydantic fields trip nothing.

**Concerns** — none new.

**Suggestions** — none.

**Risk: LOW–MEDIUM.**

## 06.55-07

**Summary.** Independent models, a real migration and a measured provider budget. No new concern.

**Strengths**
- The example pytest config already collects `tests.py` (`examples/bootstrap5/pytest.ini:5`), so the new test module needs no config change.
- Keeping developer grants out of the feature seed is correct: the shared helper refuses any permission outside its explicit allowlist (`examples/bootstrap5/project/seeding.py:72-83`).

**Concerns** — none new.

**Suggestions** — none.

**Risk: LOW.**

## 06.55-08

**Summary.** C7-R27 is closed; the earlier success and Cancel overrides remain correct.

**Strengths**
- Both overrides are still needed and still present: the inherited defaults are `"list"` (`src/crud_views/lib/view/base.py:137,139`).
- List-less child ViewSets are safe for breadcrumbs: the container key falls back to `None` (`src/crud_views/lib/breadcrumb.py:135-137`).
- The `cv_navbar` block sits between breadcrumb and card (`examples/bootstrap5/project/templates/project/crud_views.html:10-12`), so replacing it without `block.super` lands the tree where the UI spec asks.

**Concerns** — none new.

**Suggestions** — none.

**Risk: LOW–MEDIUM.**

## 06.55-09

**Summary.** Catalogue ownership and doc-link staging are unchanged and sound. No new concern.

**Strengths**
- The old menu markup has a small blast radius. A grep for `nav-group-`, `nav_groups`, `get_feature_groups` and `navbarCollapse` finds only `project/tests.py`, `example_tags.py`, `nav.html` and an unrelated test-app template.
- The seed command iterates `FEATURES` (`project/management/commands/seed.py:18-19`), so the catalogue entry enrols the new seed with no command edit.
- No docs block is synced to the files this plan edits: the only `cv-sync: project/` marker targets `project/views.py` (`docs/getting_started/tutorial-6-books.md:123`).
- With demo settings, `CRUD_VIEWS_NAVS` is inherited through `from project.settings import *` (`settings_demo.py:8`), so the public demo adopts `main` without a second declaration.

**Concerns** — none new. The cycle-7 note on task `-k` selections was adjudicated as existing ownership; I do not reopen it.

**Suggestions** — none.

**Risk: MEDIUM** (27 explicit mappings plus a markup contract shared with one other app).

## 06.55-10

**Summary.** The runner follows existing owned-process patterns. No new concern.

**Strengths**
- The named analog exists (`tests/browser/queryset_conditional_server.py`), as do `.test.cjs` precedents for `node --test`.

**Concerns** — none new. Browser and cache availability stays an execution-time prerequisite.

**Suggestions** — none.

**Risk: MEDIUM** (environment-dependent).

## 06.55-11

**Summary.** The reference now carries the no-resolver rule with an executable recipe. No new concern.

**Strengths**
- The recipe distinguishes named-route false from exact-literal true on the same request, which is the right pair to document.

**Concerns** — none new.

**Suggestions** — none.

**Risk: LOW.**

## 06.55-12

**Summary.** Inventory guard, preservation tests and archive checks remain executable as written. No new concern.

**Strengths**
- `check_dist.py` is still the last `session.run` in `package` (`noxfile.py:225-230`), so the `calls[-2:]` wiring assertion holds once the new line is appended.
- The new members pass the existing allowlist unchanged: the wheel check keys on the top-level package and the sdist check on `src` (`scripts/check_dist.py:17-39`).
- The compatibility lanes' named test files all exist (`tests/test1/test_public_link_access.py`, `test_guardian_child_link_visibility.py`, `test_ancestor_helpers.py`, `test_breadcrumb_access.py`).

**Concerns** — none new.

**Suggestions** — none.

**Risk: MEDIUM** (terminal gate breadth).

## 06.55-13

**Summary.** Unchanged; every count pin I could find is owned here. No new concern.

**Strengths**
- The pins are exactly where the plan says: `tests/test1/test_button_classes.py:156,321-329,455,468-472`, `test_theme_adoption_docs.py:335-337`, `test_button_classes_templates.py:150`, `docs/reference/buttons.md:196,304,328-329`.
- A grep of tests, docs, src and examples finds no other 142/160 key-count pin.
- The mask the plan mirrors is AST-scoped to one class and one annotated assignment (`test_button_classes_templates.py:61-98`), so "exact value spans only" is achievable.

**Concerns** — none new.

**Suggestions** — none.

**Risk: LOW–MEDIUM.**

## 06.55-14

**Summary.** Small and correctly scoped. No new concern.

**Strengths**
- The allowlist is one dict literal (`project/seeding.py:52-71`); five names under a new app key is the whole production change.
- The seed command calls the developer helper before any feature seed (`project/management/commands/seed.py:15-19`), so the grants do not depend on catalogue enrolment.

**Concerns** — none new.

**Suggestions** — none.

**Risk: LOW.**

## 06.55-15

**Summary.** The 429 fixture repair is intact and the new early-return test hits the real boundary. One of its assertions proves less than its wording suggests.

**Strengths**
- The direct-render fixture is where the plan says (`examples/bootstrap5/test_i18n.py:309-323`, render at `:322`).
- Enrolling `navigation_demo` in `EXAMPLE_APPS` (`test_i18n.py:66-85`) also runs the table-header guard over `navigation_demo.views` (`:295-303`), which covers the new list table.

**Concerns**
- **LOW (optional) — the "no ordinary named-route selection" assertion is vacuous on the login path.**
  - The test posts to the login URL, which is not a `main` destination.
  - A wrong path-based fallback would compare `/theming/`-style URLs with the login path and still select nothing.
  - So the test proves "no crash with `resolver_match=None`", which was the real hazard, but not the policy. The policy is covered by 02.2's unit case.

**Suggestions**
- Post to a path that is a `main` ordinary destination, for example `reverse("theming-index")` (`examples/bootstrap5/theming/urls.py:5`, `project/features.py:747`). The middleware limits every unsafe method except logout (`project/ratelimit.py:32-34`), so the early return is identical and the assertion becomes discriminating.
- Mark the test `django_db` like its neighbour (`test_i18n.py:309`) if anonymous resolution touches the database.

**Risk: LOW.**

---

## Cross-plan observations

- File ownership is still disjoint in every parallel wave (4, 5, 6, 8). The cycle-7 revision (`3330d2b7`) changed plans 01, 02, 08, 11 and 15 and added no file to any of them.
- The no-resolver rule has one owner per layer: contract (01), behaviour (02.2), documentation (11.1), real shell (15.2). I found no task that contradicts it.
- I looked for unowned repo-wide guards the new files would hit and found none beyond those already assigned to 05 and 13.

## Overall risk assessment

**LOW–MEDIUM.** All 12 acceptance criteria and D-01–D-05 still have owning tasks. The residual risk is execution breadth (15 plans, a real browser matrix, a terminal gate), not a planning gap.

| # | Severity | Plan | Finding | New this cycle |
|---|---|---|---|---|
| 1 | LOW, optional | 15 | The early-429 test's "no named-route selection" assertion cannot fail on the login path; post to a `main` destination instead | Yes |
| 2 | LOW, optional | 02 | "No extra current-path resolve call" is ambiguous when the node URL equals the request path and node-side normalization also resolves | Yes |

**Convergence:** current HIGH = 0; current MEDIUM = 0; C7-R27 and C7-R28 closed. The two LOW items are optional one-clause test-wording edits; neither blocks execution.
