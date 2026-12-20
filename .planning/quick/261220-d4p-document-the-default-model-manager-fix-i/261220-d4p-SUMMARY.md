---
phase: quick-261220-d4p
plan: "01"
subsystem: docs
tags: [docs, mkdocs, querysets, default-manager, guardian, issue-481]
status: complete
requires:
  - eedb6a08 (default model manager fix, #481)
  - aa45cd33 (Unreleased changelog entry for #481)
provides:
  - Reference page "Querysets and model managers" (docs/reference/querysets.md)
  - Guardian subsection "Starting queryset of the helper"
  - FAQ entry "Which model manager do the views use?"
affects:
  - docs/reference navigation (Core views group)
tech-stack:
  added: []
  patterns:
    - Insert-only edits to tested documentation pages; unique new headings; no cv-sync or cv-recipe markers
key-files:
  created:
    - docs/reference/querysets.md
  modified:
    - docs/reference/.pages
    - docs/reference/index.md
    - docs/reference/guardian.md
    - docs/reference/nested.md
    - docs/faq.md
decisions:
  - "The ViewSet queryset contract lives on its own page, docs/reference/querysets.md, under Core views (user decision, locked); the Guardian helper text stays in guardian.md"
  - "Page examples use a Book model with a soft-delete default manager, so the narrowing and other-manager fences share one model"
metrics:
  duration: "3 min"
  completed: 2026-12-20
  tasks: 2
  files: 6
actuals:
  tokens: 3200
  tasks: 2
  commits: 2
commits: 2
plan_head_before: 6ebd1e556d68f5a8f55b7f62142042facfeb6777
plan_head_after: c63b31205ca93833d8a2e601e325d1db7316d2d4
---

# Phase quick-261220-d4p Plan 01: Document the default model manager fix Summary

New reference page "Querysets and model managers" that states which manager a ViewSet queryset uses
(`Model._default_manager`), the parent filter and ordering applied after it, both `get_queryset` override levels and
the limits, plus the `qs` contract of `GuardianViewSet.get_objects_for_user`, wired into the navigation, the reference
index, the nested reference and the FAQ.

## Tasks

| Task | Name | Commit | Files |
|------|------|--------|-------|
| 1 (tracer) | Publish the "Querysets and model managers" page end to end, with the Guardian helper subsection | a78e7bc4 | docs/reference/querysets.md (new, 173 lines), docs/reference/.pages (+1), docs/reference/index.md (+1), docs/reference/guardian.md (+25) |
| 2 | Point the nested reference and the FAQ at the page and run the full documentation gate | c63b3120 | docs/reference/nested.md (+4), docs/faq.md (+10) |

Tracer gate: after commit a78e7bc4 the Task 1 verification was run again on the committed state and passed before
Task 2 started.

## What was written

- `docs/reference/querysets.md`: introduction (one queryset for all ORM views, Resource ViewSets excluded), "What the
  ViewSet queryset contains" (default manager, parent filter, ordering; note "Changed after 1.0.0rc1" with a link to
  issue 481), "Relying on the default manager" (soft-delete `ActiveManager` on `Book`), "Using a different queryset"
  (override table, "Narrowing the rows", "Reading through another manager" for a top-level and a nested ViewSet),
  "What the default manager does not decide" (base manager on delete, supplied querysets) and "Guardian ViewSets".
- `docs/reference/.pages`: bare entry `querysets.md` between `custom_form_view.md` and `nested.md`.
- `docs/reference/index.md`: list item above "Nested ViewSets".
- `docs/reference/guardian.md`: "### Starting queryset of the helper" between "The ViewSet helper is always strict"
  and "Permission key diagnostics".
- `docs/reference/nested.md`: one paragraph in "Ancestor querysets and the resolved parent".
- `docs/faq.md`: "## Which model manager do the views use?" before the E255 entry.

Every manager statement comes from the plan's verified-claims table C1-C11. The source was re-read before writing:
`ViewSet.get_queryset`, `CrudView.get_queryset`, `_resolve_ancestor`, the bulk destination scope,
`GuardianViewSet.get_objects_for_user`, the Guardian `get_queryset` and `get_object` mixins and `ParentViewSet`.

## Verification

Environment: existing `.venv`, Python 3.12.3, Django 6.1.2, mkdocs 1.6.1, pytest 9.2.0. One environment only; no
Django-version matrix claim. All commands ran from the repository root.

| Command | Result |
|---------|--------|
| `.venv/bin/python -m mkdocs build --strict` | exit 0 (run after Task 1, again on the Task 1 commit, and after Task 2) |
| `.venv/bin/python -m unittest tests.docs_navigation` | Ran 14 tests, OK (each of the three runs) |
| Python fence parse check on `docs/reference/querysets.md` | `4 python fences parse` |
| `test -f docs/reference/querysets.md` | exit 0 |
| `grep -c "querysets.md" docs/reference/.pages` | 1 (expected 1) |
| `grep -c "(querysets.md)" docs/reference/index.md` | 1 (expected 1) |
| `grep -c "default_manager_name" docs/reference/querysets.md` | 2 (expected >= 1) |
| `grep -c "^### Starting queryset of the helper$" docs/reference/guardian.md` | 1 (expected 1) |
| `grep -c "qs=" docs/reference/guardian.md` | 2 (expected >= 1) |
| `.venv/bin/pytest tests/test1/test_ancestor_docs.py tests/test1/test_bulk_docs.py tests/test1/test_link_access_docs.py tests/test1/test_navbar_docs.py -n auto -q` | 195 passed (both runs) |
| `.venv/bin/pytest tests/test1/test_*_docs.py tests/test1/test_stability_doc.py tests/test1/test_template_tag_catalogue.py tests/test1/test_changelog.py tests/test1/test_default_managers.py -n auto -q` | 1281 passed in 27.83s (baseline 1281) |
| `.venv/bin/pytest -c examples/bootstrap5/pytest.ini --rootdir examples/bootstrap5 examples/bootstrap5/test_docs_sync.py -q` | 42 passed (serial, as planned: under one second) |
| `grep -c "querysets.md" docs/reference/nested.md` | 1 (expected 1) |
| `grep -c "reference/querysets.md" docs/faq.md` | 2 (expected >= 1) |
| `grep -c "^## Which model manager do the views use?$" docs/faq.md` | 1 (expected 1) |
| Deleted-line guard over the five existing files (`git diff --numstat 6ebd1e55`) | 0 deleted lines (expected 0) |
| Out-of-scope guard (`CHANGELOG.md`, `docs/migrating-1.0.md`, `mkdocs.yml`, `src`, `tests`) | 0 changed files (expected 0) |

Additional check: `mkdocs.yml` sets `validation.anchors: warn`, so the strict build fails on a broken anchor. The
built site contains the ids `starting-queryset-of-the-helper`, `what-the-viewset-queryset-contains`,
`using-a-different-queryset`, `url-structure`, `ancestor-querysets-and-the-resolved-parent`,
`cascading-deletes-display` and `scope-and-permissions` that the new text links to.

`git status --short` after the last commit shows only the untracked files that existed before (two `.gitkeep` files
under `.planning/phases`, `docs/getting_started/assets/readme-demo-sol.gif`) and this quick-task directory.

No failures occurred in any verification run.

## Human check

- Page placement: answered by the user before execution. The separate page `docs/reference/querysets.md` under Core
  views is approved.
- Wording and emphasis: not reviewed by a person in this run. To read the result, run `task docs` and open
  `http://localhost:8001/reference/querysets/`, the "Starting queryset of the helper" section of the Guardian page and
  the new FAQ entry.

## Deviations from Plan

No change to scope or content. Two points to know:

**1. Example class names in "Narrowing the rows"**
- **Found during:** Task 1
- **Issue:** The plan asks for "the class and import names of the list_view.md basic example" and for
  `filter(published=True)`. The basic example uses `Author`, which has no `published` field; the page's model fence
  defines `Book` with it.
- **Resolution:** The fence uses the library imports and base classes of the list_view.md example
  (`ListViewTableMixin`, `ListViewPermissionRequired`, `Table`, `ViewSet`) with `Book`, `BookTable`, `BookListView`
  and `cv_book`, so all fences of the page share one model.
- **Commit:** a78e7bc4

**2. Commit trailer**
- **Issue:** The executor prompt asked for the trailer `Co-Authored-By: Claude Opus 5.5`, the session's attribution
  rule for `Co-Authored-By: Claude Fable 5.2`, which is the model that did the work.
- **Resolution:** Both commits carry `Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`. Amend the two
  commit messages if the other trailer is wanted.

A table row in `docs/reference/querysets.md` (the ViewSet override row, 198 characters) exceeds the 120-character
wrap because a Markdown table row cannot be wrapped; all prose lines are within 120.

## Known Stubs

None.

## Not done here, by instruction

- `STATE.md`, quick-task tracking and `ROADMAP.md` were not updated; the orchestrator handles them.
- `SUMMARY.md` and `PLAN.md` are not committed; the orchestrator handles that.

## Self-Check: PASSED

- FOUND: docs/reference/querysets.md
- FOUND: a78e7bc4 (ancestor of HEAD)
- FOUND: c63b3120 (HEAD)
- Commits measured: `git rev-list --count 6ebd1e55..HEAD` = 2
