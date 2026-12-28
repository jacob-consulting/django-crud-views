---
phase: quick-261228-qtp
plan: "01"
status: complete
subsystem: docs
tags: [mkdocs, claude, chatgpt]
requirements-completed: []
key-files:
  created:
    - docs/ai.md
    - docs/js/ai-prompts.js
  modified:
    - docs/.pages
    - mkdocs.yml
    - README.md
    - docs/index.md
    - docs/development/index.md
    - CHANGELOG.md
completed: 2026-12-28
---

# AI assistants guide

[Issue #477](https://github.com/jacob-consulting/django-crud-views/issues/477) adds a way to try the
package with a sample model or install the Claude Code skill for an existing project.

| Commit | Change |
| --- | --- |
| `3badf62c` | Added the guide, navigation and prompt controls. |
| `0325fd9d` | Linked the guide from the two quick starts and the development page and added the Unreleased entry. |

The browser reads each prompt from one Markdown fence. Local and hosted builds attach the fence class
to different elements, so the script handles both. Wrapping long lines keeps the sample URLs readable
on a phone without changing the text. No runtime package changes or new dependencies.

## Checks

Both strict documentation builds passed. Chromium verified all four prompts, link requests, clipboard
writes, manual fallback and no-script access. The six README tests passed. The full suite passed with
22,642 tests, 29 skips and six warnings. The [review](261228-qtp-REVIEW.md) found no defects.

The [verification report](261228-qtp-VERIFICATION.md) contains the detailed test results.
The [eight prompt results](https://github.com/jacob-consulting/django-crud-views/issues/477#issuecomment-8164492652) are on the issue.
