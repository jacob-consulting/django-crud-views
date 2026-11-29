# Cycle 2 plan review — Phase 06.54 (stage 4, #419)

All eight round-1 findings (R1–R8) are closed in the plan text, and I found no new HIGH or MEDIUM concern. The remaining items are LOW; the plans can go to execution once the main-integration precondition is met.

Reviewed read-only at `fb882a1e` on `feature/link-access-check-design`. I ran no tests, builds or applications. `git cat-file` and `git rev-parse` were blocked in this session, so the main-gate result is inferred from `git log`; details are under R2.

## R1–R8 closure

| ID | Closed? | Evidence |
|---|---|---|
| R1 | Yes | The tracer now uses an isolated permission-required chain (`06.54-01-PLAN.md:147-158`). State denial reaches 403 only through `CrudViewPermissionRequiredMixin.has_permission` (`src/crud_views/lib/view/base.py:1333-1343`), which those classes carry. |
| R2 | Yes | The gate's first line is `git cat-file -e main:src/crud_views/lib/link_access.py` (`06.54-01-PLAN.md:195`). `git log main -- src/crud_views/lib/link_access.py` is empty and `main` is at `dbf1e6c4`, so that line fails today, as intended. |
| R3 | Yes | The examples gate is a required final gate (`06.54-03-PLAN.md:224-231, 354-355`). `.nox/examples-3-12-django-6-0` exists, and the 06.53 receipt used the same cwd and `PYTHONPATH` with `-n 4`. |
| R4 | Yes | Reference and migration text must separate full replacement of `cv_breadcrumb_get` from `super()` delegation (`06.54-03-PLAN.md:132-138, 203-205`). This matches the "override for full control" row at `docs/reference/breadcrumb.md:93`. |
| R5 | Yes | The policy is assigned on `target.cv_viewset` (`06.54-02-PLAN.md:194-199`). `_requirement_source` reads `view_class.cv_viewset.ancestor_policy.actions` (`src/crud_views/lib/ancestors.py:352-356`), and the analog does the same (`tests/test1/test_link_consumers.py:250-252`). |
| R6 | Yes | The lifecycle note is required and tested (`06.54-03-PLAN.md:146-150`). It matches the eager build at `src/crud_views/lib/breadcrumb.py:280-283` and the modal template switch at `src/crud_views/lib/view/base.py:326-329`. |
| R7 | Yes | `cv_permission="delete"` on the isolated detail view (`06.54-02-PLAN.md:137-145`) denies on both paths: `permission_required` (`base.py:1236-1244`) and `cv_has_access` (`base.py:1346-1353`). Both return before the state hook. |
| R8 | Yes | A focused run with `CV_ACCESS_RECORD_REQUESTS=1` is a required gate (`06.54-03-PLAN.md:221-223, 348-349`). `tests/conftest.py:8-21` installs the recorder in that mode. |

## 06.54-01

### Summary
The production design is unchanged from cycle 1 and still correct: gather ancestors first, then decide each non-active generated item through `_link_access`. Both HIGH findings are fixed. What remains is LOW friction in the new prerequisite gate.

### Strengths
- **The tracer fixture can produce its responses.** With `view_publisher`, `view_book` and `view_booknote`, the Note host passes the guard and stores guard state (`src/crud_views/lib/ancestors.py:566`). The Book detail target passes permission and is then denied by state (`base.py:1325-1343`).
- **The link path yields the matching outcome.** For the Book detail crumb, `_link_permission` passes the Publisher gate and own permission, then `_link_access` returns `_LINK_STATE` (`src/crud_views/lib/link_access.py:127-144`).
- **Gathering before checking is necessary.** A nested target with an unknown parent is denied (`link_access.py:130-132`), and the own segment is emitted before ancestors load (`breadcrumb.py:164-201`).
- **"First generated item is active" holds in every branch.** `items` is never empty before the ancestor segment (`breadcrumb.py:164-198`), so an ancestor item cannot be mistaken for the active one.
- **The gate script is sound bash.** `${!name:?}`, the 40-hex match and the `rev-parse` equality all fail closed under `set -eu` (`06.54-01-PLAN.md:194-210`).
- **The gate tolerates a single merge.** One merge SHA may cover several stages when its record proves it (`06.54-01-PLAN.md:137`), which fits D-39's single feature-branch merge.

### Concerns
- **LOW — strict start equality can block a valid base.** The gate requires `CV_BREADCRUMB_START_SHA` to equal the verified main SHA (`06.54-01-PLAN.md:138-139, 208`).
  - A planning-only commit on the execution branch after integration (a plan revision or a state commit) fails the gate, although the base is valid.
  - It fails closed, but the only ways out are to rewrite history or misreport the start SHA.
  - I did not verify whether the GSD orchestrator commits before task 1.
- **LOW — the gate reads the local `main` ref.** Lines 195 and 201 check `main`, with no fetch and no comparison to `origin/main`. A stale local main fails closed; a local main moved ahead without a merged PR would pass. The prose requires "authoritative main" and linked records (`:132-134`), so this is a script gap only.
- **LOW — the gate does not probe #418 content.** The three file checks (`:202-204`) are satisfied by stage 3c alone. In the expected single-merge flow this cannot diverge, so it is cosmetic.
- **LOW — the gate is not self-contained.** It needs eight exported variables, and a later verifier re-running the `<automated>` block must re-supply them from SUMMARY. It fails closed with a clear message.

### Suggestions
- Replace start equality with "recorded main is an ancestor of start, and `git diff --quiet $MAIN $START -- src tests docs CHANGELOG.md examples` is clean".
- Add `git grep -q "registered with its own ViewSet" "$CV_BREADCRUMB_MAIN_SHA" -- src/crud_views/lib/link_access.py` as the #418 probe (the string is at `link_access.py:48`).
- State in the action text that the recorded main must equal the fetched `origin/main` at the time of recording.

### Risk Assessment
**LOW.** One production file, proven primitives, and a tracer that can pass. The gate items are fail-closed friction.

## 06.54-02

### Summary
AC1–AC4 are assigned to fixtures that can produce the required responses. R5 and R7 now name the exact mechanism, and both match the source.

### Strengths
- **The R7 mechanism is the simplest correct one.** A detail-only `delete` key denies both stock paths without overriding either hook (`06.54-02-PLAN.md:137-145`), so the test proves real behaviour.
- **Host grants are consistent with the replaced policy.** Assigning `AncestorPolicy(cascade=True, actions={...})` on the Note ViewSet also governs the host's own guard. The plan grants Publisher view, plus Book and Note change for the update host (`:198-200`), which is what the Read and Write pairs then require.
- **The far-gate assertion matches the evaluation order.** Higher levels run outermost first and return on the first denial (`link_access.py:114-123`), so "only the far Publisher event" is real.
- **Update fixtures declare `fields`.** `LibraryUpdateView` and `NoteUpdate` (`:128, :184`) will render as stock forms.
- **First-build capture is the right boundary.** `get_context_data` fills the cache during the request (`breadcrumb.py:151-155, 280-283`), so wrapping the first `cv_breadcrumb_get` (`:249`) is the only valid measurement.

### Concerns
- **LOW — the total-query pin is still left to the executor.** The plan keeps `test_ancestor_query_count` and says to attribute permission SQL "if necessary" (`:262-263`).
  - The existing assertion counts every query (`tests/test1/test_breadcrumb.py:299-305`).
  - The vocabulary lookup is cached per ViewSet instance per process (`src/crud_views/lib/viewset/__init__.py:489-505`), so cold or warm depends on xdist worker order.
  - Cycle 1 already classed this as covered; I am not counting it as a new gap. A categorized capture is the only order-independent form.
- **LOW — "two direct builds" is ambiguous.** Line 211 does not say whether the second build runs on the guarded request's view or a fresh unguarded one. The assertion is limited to grant-loading SELECTs, so either works.
- **LOW — the Home prefix mechanism is unnamed** (`:124`). `override_settings` will not work because the setting is read at import; the existing analog monkeypatches `crud_views_settings` (`test_breadcrumb.py:207-209`). This was advisory in cycle 1 and still is.

### Suggestions
- Say "categorized capture of `app_book` and `app_publisher` reads" for the retained query-count test.
- Name the second build as `view.cv_breadcrumb_get()` on the guarded request's view.

### Risk Assessment
**LOW.** Tests only, and failures route back to the single production owner.

## 06.54-03

### Summary
The documentation scope is accurate, and the four round-1 findings are incorporated as required gates and checked prose. Two LOW ordering and wording traps remain.

### Strengths
- **The examples command is grounded.** It mirrors the 06.53 receipt's cwd, `PYTHONPATH` and interpreter, and `examples/bootstrap5/pytest.ini` supplies the settings module.
- **The recorder gate is correctly bounded.** The trace runner stubs the handler (`src/crud_views/lib/access_trace_runner.py:421-423`), so `get_context_data` never runs in a trace and `cv_access` output cannot change. A focused run is enough.
- **R4 and R6 are tested as well as written.** Both notes are required inside the section-scoped assertions (`06.54-03-PLAN.md:164-166, 213-215`).
- **The exclusion edit is precise.** Only `"breadcrumbs"` leaves the phrase tuple at `tests/test1/test_link_access_docs.py:431`; the other exclusions stay.

### Concerns
- **LOW — the examples suite first runs in wave 3, and no task owns example files.** `files_modified` lists only docs and one test (`:7-13`), and the gate sits at `:354-355`.
  - A failure there surfaces after the docs are written and needs an unplanned edit or a return to plan 01.
  - The risk is small: the example tests I read log in a superuser (`examples/bootstrap5/breadcrumbs/tests.py:11`) or assert only that the nav exists (`examples/bootstrap5/project/tests.py:108, 472`).
- **LOW — the R4 wording invites a string the Breaking entry may not contain.**
  - `test_public_checker_added_entry` asserts `"check_link_access" not in breaking` and `unreleased.count("#414") == 1` (`test_link_access_docs.py:287-290`).
  - The new text "the project owns checks for its replacement trail" (`:133-136, 203-205`) naturally points at that function.
  - The new migration subsection also sits inside `## Link access hooks` (`:103-104`), where "evaluated independently of permission" is banned (`test_link_access_docs.py:559-573`).
  - Both fail loudly in task 2's own verify, so this costs one retry at most.
- **LOW — the examples gate sets an inert variable.** `CV_ACCESS_RECORD_REQUESTS=0` has no effect there, because `tests/conftest.py` is outside the examples rootdir. This is harmless.

### Suggestions
- Run the examples command once at the end of plan 01 task 2 as an early signal, and keep the wave-3 run as the receipt.
- Add one line to task 2's read-first: the pointer to `check_link_access` belongs in the migration guide and reference, never in the Breaking entry.

### Risk Assessment
**LOW.** Documentation and gates only; the traps fail closed in the plan's own verification.

## Overall

- **Goal:** the three plans together cover D-01–D-06 and AC1–AC5 with one production file, no new public surface, no decision cache and no template change. That fits the maintainability rule.
- **Ordering:** wave 1 → 2 → 3 is correct. Plan 02 extends plan 01's fixture instead of building a competing one (`06.54-02-PLAN.md:184`, `06.54-01-PLAN.md:100-103`).
- **Security:** request gates stay authoritative, denied URLs are removed before resolution, and scoped fallback lookups keep the 404 (`breadcrumb.py:243-246`).
- **Counts for convergence:** 0 HIGH, 0 MEDIUM, 6 new LOW (four on the plan-01 gate, two on plan 03). The LOW items in plan 02 and the inert variable in plan 03 are repeats of cycle-1 advisories or observations and are not counted.
- **Not verified:** runtime behaviour of the proposed fixtures, whether the GSD orchestrator commits before task 1, and `ROADMAP.md`/`STATE.md` beyond the phase section.
