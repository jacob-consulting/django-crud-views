---
phase: 07-theme-surface-stability-policy
reviewed: 2026-12-05T22:17:19Z
depth: deep
reviewed_commit: c4b8a1a5017d41af1908f3760903d14b2f0c6712
diff_base: 9ca33b3e488fd268cbd5e6d71c7a07541f5517af
scope_source: resolved/task-commits
files_reviewed: 12
files_reviewed_list:
  - CHANGELOG.md
  - docs/development/stability.md
  - docs/reference/assets.md
  - docs/reference/buttons.md
  - docs/reference/icons.md
  - docs/reference/javascript.md
  - docs/reference/templates.md
  - docs/reference/theme.md
  - src/crud_views/lib/icons.py
  - tests/test1/test_base_template_docs.py
  - tests/test1/test_icons_registry.py
  - tests/test1/test_stability_doc.py
findings:
  critical: 0
  warning: 1
  info: 0
  total: 1
  necessity: 0
status: issues_found
---

# Phase 07: Code Review Report

**Reviewed:** 2026-12-05T22:17:19Z  
**Depth:** deep  
**Files reviewed:** 12  
**Status:** issues_found

## Summary

One documentation warning remains: the newly exhaustive icon policy and the icon reference's Python-use advice disagree about an internal helper. No BLOCKER was established in the public lookup, registry/declaration guards or nine template-context contracts.

The review used the resolved task-commit scope, all four plans and summaries, the locked CONTEXT decisions and repository instructions. Analysis traced the public lookup through library resolution, precedence, renderer caching and invalidation; declaration collection through imports, exports and consumer checks; finite tables through bidirectional registry comparison; and each stable template through its real producer and rendering context. The necessity rubric was available and applied; no necessity finding was established. No structural pre-pass or external reviewer evidence was supplied.

## Narrative Findings (AI reviewer)

### WR-01: Icon reference recommends a helper excluded from its public contract

**Classification:** WARNING  
**File:** `/home/alex/projects/workspaces/cv-phase-07/django-crud-views/docs/reference/icons.md:189`  
**Related declarations:** `docs/reference/icons.md:20-22`; `docs/development/stability.md:12-22`

**Issue:** The reference tells application authors, “In Python use `crud_views.lib.icons.render_icon(value, css="")`.” The new canonical icon declaration contains exactly the approved eight names and excludes `render_icon`; the policy explicitly makes unlisted names internal and permits them to change without notice. A consumer following this advice therefore adopts an internal API while the same reference presents the stable theme boundary. This retained advice needs reconciliation when publishing the exhaustive classification; the approved scope does not authorize promoting another Python primitive.

**Evidence:** The real collector excludes the pair, and the real consumer guard rejects the corresponding import. A read-only probe with the prepared interpreter and this checkout's `PYTHONPATH` ran:

```python
from tests.test1.test_stability_doc import (
    ROOT, collect_import_declarations, parse_consumer_imports,
    assert_consumer_imports_listed,
)

declarations = collect_import_declarations(ROOT)
imports = parse_consumer_imports(
    "from crud_views.lib.icons import render_icon",
    "docs/reference/icons.md", 189,
)
assert_consumer_imports_listed(imports, declarations, {})
```

It failed as expected with `AssertionError: docs/reference/icons.md:189: unlisted consumer import crud_views.lib.icons.render_icon`. The existing discovery checks fenced imports rather than inline prose, so the passing guard does not resolve this contradiction.

**Fix:** Remove the direct Python-use recommendation or explicitly identify `render_icon` as internal and outside the supported consumer contract. Keep the existing public `cv_icon` template guidance and the approved eight-name declaration. No runtime change or broader parser is required.

## Review evidence and limits

- `git diff f641496e HEAD -- src docs tests CHANGELOG.md` was empty. Existing source-bound evidence is therefore reusable: 21,870 core tests passed, with 29 skips and 6 warnings; the focused preservation selection passed 706 tests; strict documentation and targeted Ruff checks passed. These are execution records reviewed here, not fresh broad runs by this reviewer.
- The review performed the focused import-contract reproduction above. It created no tests, changed no implementation files and made no commit.
- Parser analysis retained the intentional finite grammar and explicit section boundaries. It did not demand a general Markdown parser, runtime data-flow analysis or stronger renderer validation than the approved delegation to `_get_renderers().get(prefix)`.
- Template analysis checked the distinct caller-context, fresh request-context and isolated inclusion-tag paths; alert escaping; stock filter-helper limitations and native GET ownership; conditional table/card pagination; and direct stock-file existence checks independently of loader overrides.
- The recorded companion PRs and their local source-bound checks are distinct from hosted CI. The disclosed failures against older core main remain a core-first integration dependency; this review neither counts them as a core defect nor claims hosted CI is green. No merge, release, fresh supported-version matrix, browser or assistive-technology certification was performed.

---

_Reviewer: gsd-code-reviewer_  
_Depth: deep_
