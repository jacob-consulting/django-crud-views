---
phase: 07-theme-surface-stability-policy
reviewed: 2026-12-05T22:19:33Z
depth: deep
reviewed_commit: 22acb5461438e7cc699f469c414809baf5716fe7
initial_reviewed_commit: c4b8a1a5017d41af1908f3760903d14b2f0c6712
fix_commit: 49c2cdcc26caaae24f728b30a27666bfcc65b88f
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
  warning: 0
  info: 0
  total: 0
  necessity: 0
status: clean
---

# Phase 07: Code Review Report

**Reviewed:** 2026-12-05T22:19:33Z

**Depth:** deep

**Files reviewed:** 12

**Status:** clean

## Summary

No open findings remain. The initial review found one documentation warning, WR-01; independent follow-up confirmed that commit `49c2cdcc26caaae24f728b30a27666bfcc65b88f` removes only the stale internal-helper recommendation, preserving the approved eight-name declaration and public recipes. No BLOCKER was established in the public lookup, registry/declaration guards or nine template-context contracts. The original deep analysis remains applicable: this one-line documentation deletion is the only change to the reviewed source since that analysis.

The review used the resolved task-commit scope, all four plans and summaries, the locked CONTEXT decisions and repository instructions. Analysis traced the public lookup through library resolution, precedence, renderer caching and invalidation; declaration collection through imports, exports and consumer checks; finite tables through bidirectional registry comparison; and each stable template through its real producer and rendering context. The necessity rubric was available and applied; no necessity finding was established. No structural pre-pass or external reviewer evidence was supplied.

## Narrative Findings (AI reviewer)

No open findings. Frontmatter counts describe unresolved findings only.

## Closed finding history

**WR-01 (closed): Icon reference recommends a helper excluded from its public contract**

**Original classification:** WARNING

**Status:** Fixed and independently verified at `22acb5461438e7cc699f469c414809baf5716fe7`.

**Original file:** `/home/alex/projects/workspaces/cv-phase-07/django-crud-views/docs/reference/icons.md:189` at `c4b8a1a5017d41af1908f3760903d14b2f0c6712`

**Related declarations:** `docs/reference/icons.md:20-22`; `docs/development/stability.md:12-22`

**Original issue:** The reference told application authors, “In Python use `crud_views.lib.icons.render_icon(value, css="")`.” The canonical icon declaration contained exactly the approved eight names and excluded `render_icon`; the policy explicitly made unlisted names internal and permitted them to change without notice. A consumer following that advice therefore adopted an internal API while the same reference presented the stable theme boundary. The approved scope did not authorize promoting another Python primitive.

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

At the initial review it failed as expected with `AssertionError: docs/reference/icons.md:189: unlisted consumer import crud_views.lib.icons.render_icon`. The existing discovery checks fenced imports rather than inline prose, so the passing guard did not resolve that contradiction.

**Fix applied:** Removed the direct Python-use recommendation. The existing public `cv_icon` template guidance and approved eight-name declaration remain intact. No runtime change or broader parser was introduced.

**Closure evidence:** The independent follow-up compared the full `src`, `docs`, `tests` and changelog diff from the initially reviewed commit to the current commit; it contains exactly that one-line deletion. A read-only assertion using the actual declaration collector confirmed the exact approved eight names, absence of the stale `render_icon` reference and preservation of both the `cv_icon` example and public `get_icon_renderer`/`resolve_icon` recipe. This satisfies locked D-02 without promoting another API. [07-REVIEW-FIX.md](07-REVIEW-FIX.md) records the implementer's fresh two-worker stability/icon run (444 passed in 2.15 seconds), strict documentation build (passed in 1.56 seconds) and whitespace check. No new concern justified repeating those suites or the broader review.

## Review evidence and limits

- At the initial review, `git diff f641496e c4b8a1a5017d41af1908f3760903d14b2f0c6712 -- src docs tests CHANGELOG.md` was empty. Existing source-bound evidence remains reusable for the unchanged runtime/tests: 21,870 core tests passed, with 29 skips and 6 warnings; the focused preservation selection passed 706 tests; targeted Ruff checks passed. The one subsequently changed documentation sentence has the fresh focused/documentation evidence recorded in the closure above. These are execution records reviewed here, not fresh broad runs by this reviewer.
- The review performed the focused import-contract reproduction above. It created no tests, changed no implementation files and made no commit.
- Parser analysis retained the intentional finite grammar and explicit section boundaries. It did not demand a general Markdown parser, runtime data-flow analysis or stronger renderer validation than the approved delegation to `_get_renderers().get(prefix)`.
- Template analysis checked the distinct caller-context, fresh request-context and isolated inclusion-tag paths; alert escaping; stock filter-helper limitations and native GET ownership; conditional table/card pagination; and direct stock-file existence checks independently of loader overrides.
- The recorded companion PRs and their local source-bound checks are distinct from hosted CI. The disclosed failures against older core main remain a core-first integration dependency; this review neither counts them as a core defect nor claims hosted CI is green. No merge, release, fresh supported-version matrix, browser or assistive-technology certification was performed.

---

_Reviewer: gsd-code-reviewer_  
_Depth: deep_
