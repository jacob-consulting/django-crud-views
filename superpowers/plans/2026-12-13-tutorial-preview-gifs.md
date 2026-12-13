# Tutorial Preview GIFs Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** One short preview GIF at the top of each of the six tutorial pages, produced from a single shared prompt.

**Architecture:** A committed prompt (`superpowers/prompts/tutorial-preview-gif-prompt.md`) holds shared capture rules
plus six per-page storyboards. Each GIF is produced in a temporary scratch workspace from that page's real checkpoint
project (built with the existing extractor in `examples/bootstrap5/test_tutorial_checkpoints.py`), reviewed on a
preview page served on port 9000, then embedded under each page's H1 and intro paragraph after approval.

**Tech Stack:** Django checkpoint projects, Playwright (headless Chromium), Pygments/Pillow for code scenes, FFmpeg,
`python -m http.server`, MkDocs.

**Spec:** `superpowers/specs/2026-12-13-tutorial-preview-gifs-design.md`

## Global Constraints

- Outputs: `docs/getting_started/assets/tutorial-N-preview.gif`, N = 1…6.
- Length ~20–35 s each; one brief code glimpse of the page's key snippet, then mostly browser result.
- Each GIF ≤ 5 MiB target, 10 MiB hard cap; viewport ~1000–1200 px wide, legible at ~800 px.
- Default Bootstrap 5 theme, light mode; silent; loops cleanly; meaningful first frame.
- Built from that page's own checkpoint, in tutorial order; real running app; no fabricated UI or generative imagery.
- Capture scripts, checkpoint projects, databases and intermediate media stay in the session scratchpad, never in the
  repo, and are cleaned up after final approval.
- Existing tutorial screenshots stay unchanged. No regeneration script is committed.
- Embed line under each page's H1 + intro paragraph: `![Preview: what this part builds](assets/tutorial-N-preview.gif)`.

## Review Focus

- Checkpoint drift: a code glimpse must be text that literally appears in that part's checkpoint file — check with
  `grep -F` against the extracted project before rendering (Task 2, step 2).
- State leakage between scenes: Part 3 starts without Mary; Part 5's reader really lacks `add_author`; Part 6's Ursula
  really has a Contract — assert in the DB before recording (Task 2, step 3).
- Credentials or dev overlays in frames: no login form with typed password, no debug toolbar — log in via a session
  cookie (`client.force_login`-equivalent: Playwright `context.add_cookies` from a Django session) (Task 2, step 4).
- Embedding breaks the tutorial checkpoint extractor or docs build — run `test_tutorial_checkpoints.py` and
  `mkdocs build` after embedding (Task 4).
- Port 9000 holder is something other than the old preview — inspect the process before killing it (Task 3, step 1).

---

### Task 1: Shared prompt

**Files:**
- Create: `superpowers/prompts/tutorial-preview-gif-prompt.md`

**Interfaces:**
- Produces: a prompt invoked as "produce the Part N tutorial preview GIF", with sections `## Shared rules`,
  `## Preview rules`, and `## Part 1` … `## Part 6` storyboards.

- [ ] **Step 1: Write the prompt.** Adapt `README-demo-gif-prompt-claude.md`: keep its Presentation and capture,
  Implementation and output, and Verification sections as shared rules; replace story/storyboard with the spec's
  preview rules and the six storyboards verbatim from the spec table (Part 6 omits Book create/update/delete). Add:
  build the stage's project via `extract_checkpoints(tutorial_documents())` + `apply_checkpoint` from
  `examples/bootstrap5/test_tutorial_checkpoints.py` into the scratchpad; seed data per that page's own instructions;
  output path `docs/getting_started/assets/tutorial-N-preview.gif`; the GIF is the only repo file a run creates.
- [ ] **Step 2: Verify every code-glimpse identifier exists in the tutorial page.** Run
  `for s in "class Author(models.Model)" "class AuthorTable(Table)" "class AuthorForm(CrispyModelForm)" "UUIDLinkDetailColumn" "class AuthorFilter" "class Book("; do grep -rlF "$s" docs/getting_started/ >/dev/null || echo "MISSING $s"; done`
  Expected: no output.
- [ ] **Step 3: Commit** `docs(prompts): add the tutorial preview GIF prompt`.

### Task 2: Produce the six GIFs (repeat per Part N = 1…6)

**Files:**
- Create (uncommitted until Task 4): `docs/getting_started/assets/tutorial-N-preview.gif`
- Scratch only: `$SCRATCH/gif-N/` (project, db, scripts, frames)

**Interfaces:**
- Consumes: Task 1 prompt, Part N section.
- Produces: the GIF plus a one-line report `N, WxH, duration s, size MiB`.

- [ ] **Step 1: Build the Part N project** in the scratchpad and run `manage.py check`. Expected: no issues, no W111.
- [ ] **Step 2: Check the glimpse text** with `grep -F` against the extracted `library/*.py`. Expected: found.
- [ ] **Step 3: Seed and assert state** (Review Focus line 2) in a `manage.py shell -c` snippet. Expected: assertions pass.
- [ ] **Step 4: Dry-run the browser flow** headless (memory: system Node via `PLAYWRIGHT_NODEJS_PATH`), screenshot
  each scene's end state, and view them. Expected: every storyboard state visible, no errors/overlays/credentials.
- [ ] **Step 5: Record, compose, encode** per the prompt.
- [ ] **Step 6: Verify output:** `ffprobe -v error -show_entries format=duration,size -show_entries stream=width,height <gif>`.
  Expected: duration 20–35 s, size ≤ 10 MiB (report if > 5 MiB), width 1000–1200. Extract first, middle and last frames
  and view them.

### Task 3: Review page on port 9000

**Files:**
- Scratch only: `$SCRATCH/gifview/index.html`

- [ ] **Step 1: Free port 9000.** `ss -ltnp | grep ':9000'`; inspect the PID with `ps -o args` and its cwd. Kill it if it
  is the old `http.server` preview or the example app; otherwise ask before killing.
- [ ] **Step 2: Serve the preview:** `index.html` lists Parts 1–6, each GIF at 800 px and full size with its report line;
  symlink the six GIFs; run `python3 -m http.server 9000 --bind 0.0.0.0` in the background from `$SCRATCH/gifview`.
- [ ] **Step 3: Verify:** `curl -sI localhost:9000/ localhost:9000/tutorial-1-preview.gif`. Expected: both 200.
- [ ] **Step 4: Developer review.** Give the URL (tunnel `https://cv.jacob-consulting.org` if running, else local).
  Revise per feedback via Task 2 for the affected parts until all six are approved.

### Task 4: Embed in the docs (after approval only)

**Files:**
- Modify: `docs/getting_started/tutorial-1-setup.md` … `tutorial-6-books.md` (one line each, after H1 intro paragraph)
- Add: the six approved GIFs

- [ ] **Step 1: Insert** the embed line from Global Constraints after the first paragraph following each H1.
- [ ] **Step 2: Run** `cd examples/bootstrap5 && pytest test_tutorial_checkpoints.py -n auto` (uses its `pytest.ini`). Expected: all pass.
- [ ] **Step 3: Run** `mkdocs build -d $SCRATCH/site`. Expected: success, no warnings about the new images.
- [ ] **Step 4: Commit** the six GIFs and six page edits: `docs(tutorial): add preview GIFs to each tutorial part`.
- [ ] **Step 5: Clean up** the scratch workspace and stop the 9000 preview server (ask whether to restart the example app
  on 9000).
