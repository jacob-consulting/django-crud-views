I'll review the three plans against current source and the R1–R8 dispositions, read-only.
The previous defects look rewritten. I'll check the cited mechanisms and whether the new gates actually close them.
Plain breadcrumb views may not implement the checker hooks. I'll confirm that before judging the plans.
## 06.54-01

### Summary
The production shape is still one builder-local gather-then-check, and both cycle-1 blockers are now executable. The tracer no longer depends on the plain `BookBc*` views, and the main gate fails on today's unintegrated `main`.

### Strengths
- Gather-before-check is required. Own items are built before ancestors load (`src/crud_views/lib/breadcrumb.py:163-201`), and a nested target with no parent is denied (`src/crud_views/lib/link_access.py:129-132`). Plan 01:160-167 keeps the scoped `.get()` and `Http404` path (`breadcrumb.py:240-246`) after `_resolved_ancestor` (`src/crud_views/lib/ancestors.py:576-585`).
- Comparing with `_LINK_ALLOWED` is mandatory. All three private outcomes are truthy strings (`src/crud_views/lib/link_access.py:16-18,139-144`). Plan 01:169-175 does that and builds a fresh title-only item, which already clears URL arguments (`breadcrumb.py:39-53`).
- The stock tag already renders a missing URL as text and marks only the last item current (`src/crud_views/templates/crud_views/tags/breadcrumb.html:5-9`). No template change is justified.

### Concerns
None.

### Suggestions
None required. Permission SQL versus the old two-query pin is already an implementation choice at plan 01:181 and plan 02's cost task; do not keep a raw total if vocabulary queries appear.

### Risk Assessment
**LOW.** Production ownership stays in `breadcrumb.py`. Execution still cannot start until the main gate passes.

### R1 — closed
Plan 01:147-154 builds an isolated `DetailViewPermissionRequired` chain and forbids the global plain fixtures. `BookBcDetailView` is still plain `DetailView` (`tests/test1/app/views.py:1056`, `src/crud_views/lib/views/detail.py:7`). State becomes 403 only in `CrudViewPermissionRequiredMixin.has_permission` (`src/crud_views/lib/view/base.py:1325-1343`). The named tracer can now produce host 200 and target 403.

### R2 — closed
Plan 01:194-210 starts with `git cat-file -e main:src/crud_views/lib/link_access.py`, then requires eight recorded SHAs, recorded-main file presence, stage ancestry, and start equal to that main. Today's unintegrated `main` fails that first command. This review does not require the merge.

## 06.54-02

### Summary
AC1–AC4 are assigned to real requests, call identity, and first-build SQL. R5 and R7 name mechanisms that both stock paths actually use.

### Strengths
- The Library fixture is top-level, so the trail can be four items while `Book.publisher` stays required (`tests/test1/app/models.py:60-68`). `capfirst` makes the container label `Books` (`src/crud_views/lib/viewset/__init__.py:524-531`). `publisher-list` is a real name (`tests/test1/test_int_pk.py:32`), and `isolated_routes` keeps project URLs (`tests/test1/test_ancestor_authorization.py:46-76`).
- The six-row table matches the checker: own object or `None`, nearest-first `_walk_ancestors` (`src/crud_views/lib/ancestors.py:89-121`), rendering view only on the same ViewSet (`src/crud_views/lib/navbar.py:90-96`).
- Wrapping the first `cv_breadcrumb_get` is the right boundary. `get_context_data` fills the cache (`breadcrumb.py:151-155,280-282`); the tag only resolves context (`src/crud_views/templatetags/crud_views.py:466-468`).

### Concerns
None.

### Suggestions
For the Guardian host, assign object grants and withhold the Publisher `change` object grant. Model `view` alone does not admit a Guardian ancestor or detail: `accept_global_perms` is off, and the gate uses the object checker (`src/crud_views_guardian/lib/viewset.py:83-91`, `src/crud_views_guardian/lib/ancestors.py:75-79`, `src/crud_views_guardian/lib/mixins.py:179-185`). Do not flip that flag to make model permissions sufficient. `consumer_actor` already shows the object-grant pattern (`tests/test1/test_link_consumer_costs.py:130-139`). Host 200 will fail closed if this is missed.

### Risk Assessment
**LOW.** Tests only. A failing contract goes back to the plan 01 builder, not a second policy.

### R5 — closed
Plan 02:194-199 puts `ancestor_policy` on the Note destination's ViewSet, with `actions["list"]` or `actions["detail"]`, `cascade=True`, and nearest `view` / higher `change`. `_requirement_source` reads that ViewSet, not Publisher (`src/crud_views/lib/ancestors.py:352-356`). A Publisher assignment would not select this gate.

### R7 — closed
Plan 02:137-145 sets only the isolated detail `cv_permission="delete"`, leaves `delete_book` ungranted, and keeps list `view` and update `change`. The request path reads `permission_required` (`base.py:1235-1244,1307-1326`) and returns before state. The link path reads the same key in `cv_has_access` (`base.py:1346-1353`) and `_link_access` skips state (`link_access.py:139-144`). Overriding `cv_has_access` alone is forbidden.

## 06.54-03

### Summary
AC5 updates the three references, the exclusion test, and the existing Breaking/migration pair. R3, R4, R6, and R8 are in the task text and in commands, not only the ledger.

### Strengths
- The sentences to replace are still the exclusions (`docs/reference/link_access.md:148-149`, `docs/reference/guardian.md:586-587,593`) and the one-query claim (`docs/reference/breadcrumb.md:102-103`). The docs test still requires `breadcrumbs` in that Guardian section (`tests/test1/test_link_access_docs.py:430-432`); plan 03:161-165 replaces that expectation with section-scoped adoption checks.
- Extending the single `Link access hooks` Breaking entry preserves `breaking.count("- **Link access hooks**") == 1` (`tests/test1/test_link_access_docs.py:288-291`). The stage-3a heading `Missing guard state denies nested links` must remain (`tests/test1/test_link_access_docs.py:447`).
- The examples command matches the prior receipt's cwd, `PYTHONPATH=../../src:../..`, and `.nox/examples-3-12-django-6-0` interpreter, with workers raised to six on purpose (plan 03:224-231,354-356).

### Concerns
None.

### Suggestions
When extending `### Breaking`, do not write `check_link_access`; the existing test rejects that string in the whole Breaking section (`tests/test1/test_link_access_docs.py:288-290`). Keep `templates.md#snippet-variables` in `docs/reference/breadcrumb.md:79`.

### Risk Assessment
**LOW.** Documentation and gates. A new examples failure is to be investigated, not absorbed by golden rewrites (plan 03:233-236).

### R3 — closed
Plan 03:221-231 and 354-356 run `examples/bootstrap5` as its own suite. Every example view adopts the mixin (`examples/bootstrap5/project/views.py:7-8`); nox runs examples separately (`noxfile.py:209-220`). A missing interpreter fails the gate rather than being replaced.

### R4 — closed
Plan 03:132-138 and 203-204 distinguish replacing `cv_breadcrumb_get` from calling `super()`, and require a section-scoped assertion. The current table still says override for full control (`docs/reference/breadcrumb.md:93`).

### R6 — closed
Plan 03:146-149 documents eager `get_context_data` (`breadcrumb.py:280-282`), including a modal fragment that does not show the trail (`base.py:326-329`). It forbids new lazy or fragment suppression. Memoization stays on `cv_breadcrumb`.

### R8 — closed
Plan 03:221-223 and 348-349 rerun the breadcrumb modules with `CV_ACCESS_RECORD_REQUESTS=1`. The autouse fixture installs `AccessRecorder` only in that mode (`tests/conftest.py:8-21`), which is also how nox reruns the suite (`noxfile.py:47-57`). Budgets may not be loosened to hide a recording-only failure.

## Overall

R1–R8 are closed in the current plan text and commands. Ledger rows match those instructions; none are deferred, and none should be recounted. The six decisions and AC1–AC5 stay on the existing builder, private checker, and template. No new public API, decision cache, or ancestor lookup is introduced.

No new HIGH or MEDIUM gap. The Guardian object-grant note is fixture diligence under an already required host 200, not a reason to reopen R5. The main gate correctly rejects today's unintegrated `main`; that is an execution stop, not a planning defect.

**Risk: LOW.** The plans are ready to execute once that gate passes.
