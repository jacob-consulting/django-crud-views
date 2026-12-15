# Live Demos at the Front Door Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Show all three live demos (default Bootstrap 5 demo, CoreUI and Tabler Acme Roasters demos) to a first
visitor on GitHub, PyPI and the docs, with equal billing.

**Architecture:** Docs, one screenshot and metadata; no package code. One new capture in the existing screenshot
script, one Markdown table row in `README.md` and `docs/index.md`, a new top section on the Getting Started demo
page, and a one-line package description. GitHub repository fields are set last, outside the PR.

**Tech Stack:** Markdown, MkDocs (`readthedocs` theme, `awesome-pages`), Playwright (Python, sync API),
`readme-renderer`, `gh`.

**Spec:** `superpowers/specs/2026-12-15-live-demos-front-door-design.md` — read it first; this plan argues from it.

**Execution:** native, chosen by Alex: one session works through the tasks in order with
superpowers:executing-plans, then one review of the whole branch.

## Background for a fresh implementer

- `django-crud-views` is a Django package. Its default theme is Bootstrap 5. Two separate repositories ship the
  CoreUI and Tabler themes; each hosts a demo application called **Acme Roasters**.
- Three public demos exist: the default demo (`examples/bootstrap5/` in this repo, a catalogue of small feature
  apps) and the two Acme Roasters demos. Today the theme demos are only reachable through deep links.
- The showcase with four theme screenshots already lives at the top of `docs/reference/theme.md` and on the default
  demo's public **Theming** page (PR #471). Both stay exactly as they are.
- The working tree on `main` holds untracked files that are **not** part of this work and must not be committed:
  `README-demo-gif-prompt.md`, `README-demo-gif-prompt-claude.md`, `cv-manage-view-examples.md`,
  `docs/getting_started/assets/readme-demo-sol.gif`, and two `.planning/phases/*/.gitkeep` files. Always
  `git add` explicit paths; never `git add -A` or `git add .`.
- Python tools live in `.venv/` at the repo root (`.venv/bin/python`, `.venv/bin/pytest`, `.venv/bin/mkdocs`,
  `.venv/bin/ruff`). If `.venv` is missing, run `task dev`.
- Commands below write scratch output to `$TMP`. Shell variables do not survive between separate tool calls, so
  create one directory outside the repo once (`mktemp -d`) and write its literal path wherever `$TMP` appears.
- SSH to GitHub does not work in this VM. Push over HTTPS:
  `git push https://github.com/jacob-consulting/django-crud-views.git <branch>`. `gh` is authenticated.
- Commit style: `docs: …` / `docs(plans): …`, sentence case after the prefix. The `ruff-format` pre-commit hook
  runs on commit.

## Global Constraints

- Demo URLs, exact:
  - default: `https://django-crud-views-demo.onrender.com/`
  - CoreUI: `https://django-crud-views-coreui-demo.onrender.com/`
  - Tabler: `https://django-crud-views-tabler-demo.onrender.com/`
- Captions, exact: `**Bootstrap 5** — Feature tour`, `**CoreUI** — Acme Roasters`, `**Tabler** — Acme Roasters`
  (em dash with a space on each side).
- Lead line, exact: `**See it live in three themes**` — a bold paragraph, **not** a heading.
  `tests/test1/test_readme_snippet.py` splits the README on `## ` headings.
- New image: `docs/getting_started/assets/demo-bootstrap5-book-list.png`, exactly 1440 × 1100 pixels.
- `docs/assets/theming/` must keep exactly its four PNGs (`examples/bootstrap5/theming/tests.py` checks the folder
  listing). Do not add, rename or re-encode files there.
- Do not edit `docs/reference/theme.md`, anything under `examples/`, anything under `src/`, or `CHANGELOG.md`
  (the comparable PR #479 added no changelog entry).
- `docs/getting_started/demo.md` keeps its file name, its `## Developer account and seeded reads` heading
  (linked from `docs/migrating-1.0.md`) and all of its current text.
- Package description, exact: `CRUD class-based views for Django, grouped into ViewSets: tables, filters, forms,
  permissions and pluggable themes` (one line).
- Line length 120 for Python (ruff). Markdown table rows may exceed it.

## Review Focus

- **The new tile does not exist on `main` until merge.** The README points at
  `raw.githubusercontent.com/.../main/...`, so on the PR branch GitHub shows a broken first image. This is
  expected; the check in Task 2 substitutes the local file, and Task 6 re-checks after merge.
- **Phone width.** At 420 px the tiles shrink to about 90 px on GitHub and the docs table scrolls inside itself.
  Accepted. The Task 2 check must still report one row (all `OK` lines) at 420 px.
- **Viewport leak in the screenshot script.** The new capture uses 1440 × 1100; every other capture must still run
  at 1280 × 800, whatever order `--only` lists them in. Task 1 Step 6 pins this.
- **PyPI sanitising.** PyPI renders the README through `readme-renderer`, which drops unknown HTML. The row is
  plain Markdown for that reason; Task 2's check renders through `readme-renderer` and counts the three images.
- **Wrong tile, wrong demo.** Each image must link to its own demo. Task 2's check compares the three link
  targets in order.

No TDD: this is prose, media and one script branch. The checks are the existing tests, the assertions inside the
capture, `mkdocs build --strict`, and the rendering check in Task 2.

---

### Task 0: Branch and commit the design and plan (done)

**Files:**
- Add: `superpowers/specs/2026-12-15-live-demos-front-door-design.md` (exists, untracked)
- Add: `superpowers/plans/2026-12-15-live-demos-front-door.md` (this file, untracked)

- [x] **Step 1:** From `main`, run `git switch -c docs/live-demos-front-door`.
- [x] **Step 2:** `git add` the two files above by path and commit:
  `docs(plans): add the live demos front door design and plan`.
- [x] **Step 3:** Run `git status --short` — Expected: only the untracked files listed in Background remain.

---

### Task 1: Capture the Bootstrap 5 tile

**Files:**
- Modify: `scripts/generate_screenshots.py`
- Create: `docs/getting_started/assets/demo-bootstrap5-book-list.png` (generated)

**Interfaces:**
- Produces: `docs/getting_started/assets/demo-bootstrap5-book-list.png`, 1440 × 1100, used by Tasks 2 and 3.
- Produces: capture name `demo-bootstrap5-book-list`, accepted by `--only`.

How the script works today: `main()` runs `migrate` and `seed` in `examples/bootstrap5/` (this rewrites the
gitignored `examples/bootstrap5/db.sqlite3`; expected), starts the dev server on port 8123, signs in as `alice`,
then calls `capture_page(page, name)` for each selected name. `capture(page, name)` with no target writes a
screenshot of the viewport to `ASSETS_DIR / f"{name}.png"`. The page is created with a 1280 × 800 viewport.

- [ ] **Step 1: Install the capture tools into `.venv` (not into `pyproject.toml`).**

  ```bash
  uv pip install --python .venv/bin/python playwright "readme-renderer[md]"
  .venv/bin/python -m playwright install chromium
  ```

  Expected: both exit 0. The second may download a Chromium build. `readme-renderer` is for Task 2.

- [ ] **Step 2: Add the capture to `scripts/generate_screenshots.py`.**

  - Add module constants `VIEWPORT = {"width": 1280, "height": 800}` and
    `DEMO_TILE_VIEWPORT = {"width": 1440, "height": 1100}`; `main()` uses `VIEWPORT` instead of its literal.
  - Append `"demo-bootstrap5-book-list"` as the **last** entry of `CAPTURES`.
  - Add `def capture_demo_tile(page: Page, name: str) -> None`, and call it from `capture_page` for
    `name == "demo-bootstrap5-book-list"`. It:
    1. sets the viewport to `DEMO_TILE_VIEWPORT` and restores `VIEWPORT` in a `finally` block;
    2. calls `navigate(page, "/library/book/")`;
    3. asserts the settled page, with `card = page.locator("main > .card")`:
       - `expect(page.locator("nav").get_by_role("link", name="Theming")).to_be_visible()`
       - `expect(card.get_by_role("cell", name="A Wizard of Earthsea", exact=True)).to_be_visible()`
       - `expect(card.get_by_role("cell", name="Ted Chiang", exact=True)).to_be_visible()`
       - `expect(card.locator("table tbody tr")).to_have_count(10)`
       - `page.evaluate("document.documentElement.lang") == "en"` and `page.evaluate("window.scrollY") == 0`
       - the pagination control is fully inside the viewport: the bounding box of `card.locator(".pagination")`
         has `y + height <= 1100`;
       raise `RuntimeError` naming the failed condition for the non-`expect` checks;
    4. calls `capture(page, name)` (no target: viewport screenshot);
    5. reads the written PNG's width and height (bytes 16–24, the same `struct.unpack(">II", …)` the script
       already uses) and raises `RuntimeError` unless they are exactly `(1440, 1100)`.
  - Add one line to the module docstring: the script also captures `demo-bootstrap5-book-list.png`, the
    Bootstrap 5 tile of the live-demo row in the README and on the docs home page.

  If the pagination does not fit inside 1100 px, stop and report; do not change the viewport or the page.

- [ ] **Step 3: Run the capture.**

  Run: `.venv/bin/python scripts/generate_screenshots.py --only demo-bootstrap5-book-list`
  Expected: a line `captured demo-bootstrap5-book-list.png  (http://127.0.0.1:8123/library/book/)`, exit 0.

- [ ] **Step 4: Look at the image** (open `docs/getting_started/assets/demo-bootstrap5-book-list.png`).

  Expected, top to bottom: the dark navbar (`django-crud-views`, Basics, Forms, UI, Extensions, Experimental,
  Theming, language selector, `alice`, Log Out); the "About this example — Library" panel; the breadcrumb
  `Home / Books`; the Books card with ten rows from "A Wizard of Earthsea" to "Stories of Your Life and Others",
  five row-action buttons each; pagination `1 2 3` near the bottom edge. No tooltip, no focus ring, light mode.

- [ ] **Step 5: Lint.**

  Run: `.venv/bin/ruff format scripts/generate_screenshots.py && .venv/bin/ruff check scripts/generate_screenshots.py`
  Expected: `All checks passed!`

- [ ] **Step 6: Prove the viewport is restored.**

  Run: `.venv/bin/python scripts/generate_screenshots.py --only demo-bootstrap5-book-list tutorial-book-list`
  Then: `.venv/bin/python -c "import struct;d=open('docs/getting_started/assets/tutorial-book-list.png','rb').read(24);print(struct.unpack('>II',d[16:24]))"`
  Expected: `(1116, 832)` — the size it has on `main`, which depends on the 1280 px viewport.
  Then discard the regenerated tutorial image: `git checkout -- docs/getting_started/assets/tutorial-book-list.png`.

- [ ] **Step 7: Commit** `scripts/generate_screenshots.py` and the new PNG:
  `docs: capture the Bootstrap 5 book list for the live demo row`.

---

### Task 2: The row in the README and on the docs home page

**Files:**
- Modify: `README.md` (insert after line 14, the hero GIF, and before the bold pitch on line 16)
- Modify: `docs/index.md` (insert after the hero GIF paragraph, before the `**Try it live:**` paragraph)

**Interfaces:**
- Consumes: `docs/getting_started/assets/demo-bootstrap5-book-list.png` from Task 1.

The markup is decided: a Markdown table with the three linked images in the header row and the captions in the
body row. It was test-rendered under GitHub, PyPI and MkDocs styling and gives one row of three in each. Do not
switch to raw HTML.

- [ ] **Step 1: Insert this block into `README.md`**, as its own paragraphs with one blank line before and after.
  `RAW` below stands for `https://raw.githubusercontent.com/jacob-consulting/django-crud-views/main/docs`; write
  the full URL each time. The table header is one physical line.

  ```markdown
  **See it live in three themes**

  | [![Bootstrap 5: the Books list of the Library example in the default demo](RAW/getting_started/assets/demo-bootstrap5-book-list.png)](https://django-crud-views-demo.onrender.com/) | [![CoreUI: the Acme Roasters orders overview](RAW/assets/theming/coreui-orders-overview.png)](https://django-crud-views-coreui-demo.onrender.com/) | [![Tabler: the Acme Roasters orders overview](RAW/assets/theming/tabler-orders-overview.png)](https://django-crud-views-tabler-demo.onrender.com/) |
  |:---:|:---:|:---:|
  | **Bootstrap 5** — Feature tour | **CoreUI** — Acme Roasters | **Tabler** — Acme Roasters |

  Each picture opens a live demo. The demos run on free hosting, so the first request can take a minute.
  Sign-in details are on the [Live demos](https://django-crud-views.readthedocs.io/en/latest/getting_started/demo/) page.
  ```

- [ ] **Step 2: Insert the same block into `docs/index.md`** with relative paths:
  images `getting_started/assets/demo-bootstrap5-book-list.png`, `assets/theming/coreui-orders-overview.png`,
  `assets/theming/tabler-orders-overview.png`; the last link is `[Live demos](getting_started/demo.md)`.
  Demo URLs, alt texts, captions and wording are identical to the README.

  Leave the existing "Try it online" / "Try it live" paragraphs and the "Pluggable themes" bullet unchanged in
  both files.

- [ ] **Step 3: Run the existing checks.**

  Run: `.venv/bin/pytest tests/test1/test_readme_snippet.py -q` — Expected: all pass.
  Run: `.venv/bin/python -m unittest tests.docs_navigation` — Expected: `OK` (14 tests).
  Run: `.venv/bin/mkdocs build --strict -d "$TMP/site"` — Expected: exit 0, no warnings,
  and `"$TMP/site/getting_started/assets/demo-bootstrap5-book-list.png"` exists.

- [ ] **Step 4: Run the rendering check.** Save the script below as `"$TMP/verify_row.py"` (outside the repo; it
  is not committed). It injects the rendered README into a public GitHub page and a public PyPI page to borrow
  their real stylesheets, opens the built docs home page, and measures the row at 1280 px and 420 px.

  ```python
  """Throwaway check (do not commit): the demo row renders as one row of three on GitHub, PyPI and the docs site.

  Usage: python verify_row.py <repo root> <built mkdocs site dir> <output dir> [chromium executable]
  """

  import json
  import subprocess
  import sys
  from pathlib import Path

  from playwright.sync_api import sync_playwright
  from readme_renderer.markdown import render as pypi_render

  ROOT, SITE, OUT = (Path(arg).resolve() for arg in sys.argv[1:4])
  EXECUTABLE = sys.argv[4] if len(sys.argv) > 4 else None
  README = (ROOT / "README.md").read_text(encoding="utf-8")
  TILE = ROOT / "docs/getting_started/assets/demo-bootstrap5-book-list.png"
  NAMES = ["demo-bootstrap5-book-list.png", "coreui-orders-overview.png", "tabler-orders-overview.png"]
  LINKS = [
      "https://django-crud-views-demo.onrender.com/",
      "https://django-crud-views-coreui-demo.onrender.com/",
      "https://django-crud-views-tabler-demo.onrender.com/",
  ]
  MEASURE = """(names) => {
      const imgs = names.map(n => Array.from(document.images).find(i => i.src.endsWith(n)));
      if (imgs.some(i => !i)) return {error: "missing image", found: imgs.map(Boolean)};
      const table = imgs[0].closest("table");
      return {
          loaded: imgs.map(i => i.complete && i.naturalWidth === 1440),
          widths: imgs.map(i => Math.round(i.getBoundingClientRect().width)),
          tops: imgs.map(i => Math.round(i.getBoundingClientRect().top)),
          links: imgs.map(i => i.closest("a").href),
          table: [table.clientWidth, table.scrollWidth],
          page: [document.documentElement.clientWidth, document.documentElement.scrollWidth],
      };
  }"""


  def github_html() -> str:
      done = subprocess.run(
          ["gh", "api", "markdown", "-f", f"text={README}", "-f", "mode=gfm"], capture_output=True, text=True, check=True
      )
      return done.stdout


  TARGETS = {
      # name: (page to borrow the stylesheet from, container selector, HTML to inject or None)
      "github": ("https://github.com/django/django", "article.markdown-body", github_html),
      "pypi": (
          "https://pypi.org/project/Django/",
          "#description .project-description__main",
          lambda: pypi_render(README),
      ),
      "docs": ((SITE / "index.html").as_uri(), "div[role=main]", None),
  }

  OUT.mkdir(parents=True, exist_ok=True)
  failed = False
  with sync_playwright() as p:
      browser = p.chromium.launch(executable_path=EXECUTABLE)
      for width in (1280, 420):
          page = browser.new_page(viewport={"width": width, "height": 900}, bypass_csp=True)
          # The new tile is not on main yet, so its raw.githubusercontent.com URL 404s until the PR merges.
          page.route("**/demo-bootstrap5-book-list.png", lambda route: route.fulfill(path=str(TILE)))
          for name, (url, selector, html) in TARGETS.items():
              page.goto(url, wait_until="domcontentloaded")
              page.wait_for_selector(selector, state="attached")
              if html is not None:
                  page.evaluate("([s, h]) => { document.querySelector(s).innerHTML = h; }", [selector, html()])
              first = page.locator(f"img[src$='{NAMES[0]}']")
              first.scroll_into_view_if_needed()
              page.wait_for_timeout(5000)
              result = page.evaluate(MEASURE, NAMES)
              desktop = width == 1280
              ok = (
                  "error" not in result
                  and all(result["loaded"])
                  and result["links"] == LINKS
                  and max(result["tops"]) - min(result["tops"]) <= 25  # one row
                  and (not desktop or result["table"][1] <= result["table"][0])  # row does not scroll sideways
                  and (not desktop or result["page"][1] <= result["page"][0])  # page does not scroll sideways
                  and (not desktop or min(result["widths"]) >= 150)  # tiles stay recognisable
              )
              failed = failed or not ok
              print("OK  " if ok else "FAIL", width, name, json.dumps(result), flush=True)
              first.locator("xpath=ancestor::table").screenshot(path=OUT / f"row-{name}-{width}.png")
          page.close()
      browser.close()
  sys.exit(1 if failed else 0)
  ```

  Run: `.venv/bin/python "$TMP/verify_row.py" . "$TMP/site" "$TMP/row"`
  Expected: six lines, each starting with `OK`, and exit 0. Reference widths from the design-time run at 1280 px:
  GitHub about 250 px per tile, PyPI about 255 px, docs about 190–210 px.
  If a line says `FAIL`, read its JSON, fix the Markdown, and re-run. If GitHub or PyPI changed their page
  structure so that a selector is not found, stop and report instead of changing the markup.

- [ ] **Step 5: Look at** `"$TMP/row/row-github-1280.png"`, `row-pypi-1280.png` and `row-docs-1280.png`.
  Expected in each: three screenshots side by side, the Books list first, each with its caption centred below.

- [ ] **Step 6: Commit** `README.md` and `docs/index.md`:
  `docs: show the three live demos under the hero GIF`.

---

### Task 3: The Live demos page

**Files:**
- Modify: `docs/getting_started/demo.md` (title and new top section; nothing removed)
- Modify: `docs/getting_started/.pages:3` (`- Live demo: demo.md` → `- Live demos: demo.md`)

- [ ] **Step 1: Replace the first line of `demo.md`** (`# Live demo`) with this block. Everything from
  "The example project runs as a public demo at" onwards stays, unchanged, below the new `## Default demo` heading.

  ```markdown
  # Live demos

  Three public demos run django-crud-views. Each opens in the browser; there is nothing to install.

  | Demo | What it shows | Sign in |
  |---|---|---|
  | [Default demo](https://django-crud-views-demo.onrender.com/) | The example project in the stock Bootstrap 5 theme: one small app per feature, each page with the code behind it. | `alice` / `alice`, `bob` / `bob` or `developer` / `developer` |
  | [CoreUI demo](https://django-crud-views-coreui-demo.onrender.com/) | Acme Roasters, the back office of a fictional coffee company, in the [CoreUI theme](https://github.com/jacob-consulting/django-crud-views-coreui). | `alex`, `sam` or `kim`, password `demo` |
  | [Tabler demo](https://django-crud-views-tabler-demo.onrender.com/) | The same Acme Roasters application in the [Tabler theme](https://github.com/jacob-consulting/django-crud-views-tabler). | `alex`, `sam` or `kim`, password `demo` |

  All three run on free hosting: the first request after a pause can take about a minute, and the data resets.
  The Acme Roasters sign-in page offers its demo accounts. For screenshots of both themes, see the
  [Acme Roasters showcase](../reference/theme.md#acme-roasters-showcase).

  ## Default demo
  ```

- [ ] **Step 2: Change the nav label** in `docs/getting_started/.pages` to `Live demos`.

  Do not change the `[Live demo](../getting_started/demo.md)` links in the `docs/reference/*.md` pages: each of
  them speaks about the default demo of one example, and the singular is correct there.

- [ ] **Step 3: Run the checks.**

  Run: `.venv/bin/python -m unittest tests.docs_navigation` — Expected: `OK`.
  Run: `.venv/bin/mkdocs build --strict -d "$TMP/site"` — Expected: exit 0, no warnings.
  Run: `.venv/bin/pytest tests/test1/test_experimental_navigation_docs.py -q` — Expected: all pass.
  Run: `cd examples/bootstrap5 && ../../.venv/bin/pytest delete_demo/tests.py -k demo_and_tutorials -q; cd ../..`
  — Expected: `1 passed` (this test pins phrases that `demo.md` must keep).
  Run: `grep -c "acme-roasters-showcase" "$TMP/site/reference/theme/index.html"` — Expected: at least `1`
  (the anchor the new link points at exists).

- [ ] **Step 4: Commit** both files: `docs: list all three demos on the Live demos page`.

---

### Task 4: The package description

**Files:**
- Modify: `pyproject.toml:4`

- [ ] **Step 1:** Replace `description = "Django Crud Views"` with
  `description = "CRUD class-based views for Django, grouped into ViewSets: tables, filters, forms, permissions and pluggable themes"`.
- [ ] **Step 2: Verify the built metadata.**

  Run: `uv build --sdist -o "$TMP/dist" && tar -xOf "$TMP"/dist/*.tar.gz --wildcards '*/PKG-INFO' | grep '^Summary:'`
  Expected: `Summary: CRUD class-based views for Django, grouped into ViewSets: tables, filters, forms, permissions and pluggable themes`
  Run: `.venv/bin/python scripts/check_dist.py "$TMP/dist"` — Expected: exit 0.

- [ ] **Step 3: Commit** `pyproject.toml`: `docs: describe the package in its PyPI summary`.

---

### Task 5: Whole-branch verification

- [ ] **Step 1:** `.venv/bin/pytest tests -n auto -q` — Expected: all pass.
- [ ] **Step 2:** `cd examples/bootstrap5 && ../../.venv/bin/pytest -n auto -q; cd ../..` — Expected: all pass.
- [ ] **Step 3:** `.venv/bin/python -m unittest tests.docs_navigation && .venv/bin/mkdocs build --strict -d "$TMP/site"`
  — Expected: `OK`, exit 0.
- [ ] **Step 4:** `.venv/bin/ruff format --check . && .venv/bin/ruff check .` — Expected: both clean.
- [ ] **Step 5:** Re-run the Task 2 rendering check — Expected: six `OK` lines.
- [ ] **Step 6:** `git status --short` — Expected: only the untracked files listed in Background.
  `git diff --stat main...HEAD` — Expected: exactly these paths: the spec, this plan,
  `scripts/generate_screenshots.py`, `docs/getting_started/assets/demo-bootstrap5-book-list.png`, `README.md`,
  `docs/index.md`, `docs/getting_started/demo.md`, `docs/getting_started/.pages`, `pyproject.toml`.

Report the results to Alex. Do not push or open a PR until Alex asks.

---

### Task 6: After Alex's go-ahead — PR, then the GitHub fields

These steps publish. Run each only when Alex has asked for it in the session.

- [ ] **Step 1 (on request): PR.** Push with
  `git push https://github.com/jacob-consulting/django-crud-views.git docs/live-demos-front-door`, then
  `gh pr create` using `.github/PULL_REQUEST_TEMPLATE.md`. Say in the PR body that the first tile shows as a
  broken image on the branch until merge, because the README uses `main` URLs.
- [ ] **Step 2 (after merge): check the README on GitHub.** Open
  `https://github.com/jacob-consulting/django-crud-views` and confirm all three tiles load and each opens its demo.
- [ ] **Step 3 (after Alex has seen this exact text again and said yes): GitHub fields.** These take effect
  immediately and are not part of the PR.

  ```bash
  gh repo edit jacob-consulting/django-crud-views \
    --description "CRUD class-based views for Django, grouped into ViewSets: tables, filters, forms, permissions and pluggable themes" \
    --add-topic crud --add-topic class-based-views --add-topic bootstrap5 --add-topic themes
  gh repo edit jacob-consulting/django-crud-views-tabler \
    --description "Tabler theme for django-crud-views, with a Tabler page shell and crispy-forms template pack" \
    --homepage "https://django-crud-views-tabler-demo.onrender.com/"
  gh repo edit jacob-consulting/django-crud-views-coreui \
    --homepage "https://django-crud-views-coreui-demo.onrender.com/"
  ```

  Verify: `gh repo view <repo> --json description,homepageUrl,repositoryTopics` for each of the three.
  The main repo's website field stays the docs URL; the CoreUI repo's description stays as it is.
