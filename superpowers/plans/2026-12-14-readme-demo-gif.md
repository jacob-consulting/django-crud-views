# README Demo GIF Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Commit the demo GIF as `readme-demo.gif` and show it as the first image in `README.md` and `docs/index.md`.

**Architecture:** Docs and media only: one file rename, two Markdown image lines. No code changes.

**Tech Stack:** Markdown, mkdocs.

**Spec:** `superpowers/specs/2026-12-14-readme-demo-gif-design.md`

## Global Constraints

- File: `docs/getting_started/assets/readme-demo.gif` (no model name such as "opus" in the name).
- README image URL: `https://raw.githubusercontent.com/jacob-consulting/django-crud-views/main/docs/getting_started/assets/readme-demo.gif`.
- docs/index.md image path: `getting_started/assets/readme-demo.gif`.
- `readme-hero.png` file and `scripts/generate_screenshots.py` stay unchanged; `readme-demo-sol.gif` stays untracked.

## Review Focus

- PyPI/GitHub rendering: the README must use the absolute raw URL, not a relative path (relative paths break on PyPI).
- `test_readme_snippet.py` splits README by `## ` headings; the image must stay above "## This is all you write" and add no heading.
- mkdocs strict build must find the relative image (a wrong path is a warning).

No TDD: this is media and prose; the existing README snippet test and the mkdocs build are the checks.

---

### Task 1: Rename the GIF and embed it

**Files:**
- Rename: `docs/getting_started/assets/readme-demo-opus.gif` → `docs/getting_started/assets/readme-demo.gif` (`git mv` not possible: untracked; use `mv` then `git add`)
- Modify: `README.md:14` (replace the `readme-hero.png` image line)
- Modify: `docs/index.md` (insert after the tagline paragraph, before "**Try it live:**")

- [ ] **Step 1:** Move the file and `git add` it.
- [ ] **Step 2:** In `README.md`, replace line 14 with
  `![From model to working pages: list, filter, create and update an author with django-crud-views](<README image URL>)`.
- [ ] **Step 3:** In `docs/index.md`, add the same alt text with the docs path, as its own paragraph after the tagline.
- [ ] **Step 4:** Verify.
  Run: `.venv/bin/pytest tests/test1/test_readme_snippet.py -q` — Expected: all pass.
  Run: `.venv/bin/mkdocs build --strict -d /tmp/claude-1000/s/203873766410/scratchpad/site` — Expected: exit 0, and `site/getting_started/assets/readme-demo.gif` exists.
  Run: `grep -rn "readme-demo-opus\|readme-hero" README.md docs/index.md` — Expected: no output.
- [ ] **Step 5:** Commit: `docs: show the demo GIF in the README and on the docs home page`.
