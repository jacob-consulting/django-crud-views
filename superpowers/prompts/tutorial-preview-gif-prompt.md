# Prompt: tutorial preview GIFs

Shared prompt for the six tutorial preview GIFs. Run it once per page:
**"Produce the Part N tutorial preview GIF using `superpowers/prompts/tutorial-preview-gif-prompt.md`."**
Design: `superpowers/specs/2026-12-13-tutorial-preview-gifs-design.md`. Model: `README-demo-gif-prompt-claude.md`.

---

Create one animated GIF that previews what tutorial Part N builds, saved as
`docs/getting_started/assets/tutorial-N-preview.gif`. It sits at the top of the page, under the title and
intro paragraph, so a Django developer sees the destination before following the steps. Read the shared rules,
the preview rules, and the Part N storyboard below; the other storyboards are context only.

## Shared rules

### Ground the demonstration in this repository

Read `CLAUDE.md`, the Part N tutorial page in `docs/getting_started/`, and
`examples/bootstrap5/test_tutorial_checkpoints.py` before choosing implementation details.

Build the Part N project from the tutorial's own checkpoint blocks, as that test module's
`checkpoint_projects` fixture does: in a temporary workspace run `django-admin startproject project .` and
`startapp library`, then apply Parts 1…N in order with `tutorial_documents()`, `extract_checkpoints()` and
`apply_checkpoint()`. Run `manage.py check` (no issues, no `crud_views.W111`), `makemigrations library`,
`migrate`, and seed data exactly as the Part N page (and earlier pages) instruct. Never edit
the checkpoint code to make a scene work; if the page's code cannot produce the storyboard, report it.

Authenticate the browser with a Django session cookie created outside the recording (superuser unless the
storyboard names `reader`), never by typing credentials on camera.

### Presentation and capture

- Code scenes are rendered programmatically from the exact checkpoint file, with syntax highlighting and a clear
  filename. Show only the storyboard's snippet, not the whole file; pause on it long enough to read.
- Capture real pages and interactions from the locally running Django application. Never fabricate browser results
  or use generative imagery for code or UI text.
- Default Bootstrap 5 theme, light mode. Stable viewport and crop, roughly 1000–1200 px wide, text legible when
  displayed at about 800 px wide.
- Keep captions short, cursor movement purposeful, transitions restrained. Show the active input and relevant
  controls clearly. Exclude desktop clutter, credentials, loading errors, development overlays and unrelated
  navigation.
- Make the first frame meaningful on its own. Use a short end hold and a clean transition back to the opening. The
  GIF works silently and loops indefinitely.

### Implementation and output

- Use the simplest capture pipeline: Playwright (headless Chromium) and FFmpeg are reasonable defaults. Keep capture
  scripts, checkpoint projects, the database and intermediate media in the session scratchpad, outside the repo.
- The only repository file a run creates is `docs/getting_started/assets/tutorial-N-preview.gif`. Do not edit the
  tutorial page, add posters, scripts or intermediate media; embedding happens after review.
- Target 5 MiB or less (hard cap 10 MiB). Prefer legible text over smooth animation: modest frame rates, efficient
  palettes, holds. Report any size tradeoff.

### Verification

Before recording, dry-run the browser flow and confirm each storyboard state, including persisted saves after a fresh
page load where the storyboard writes data. Inspect the exported GIF through one complete loop at about 800 px:
scene order, readability, timing, first frame and loop transition. Report path, dimensions, duration, file size and
verification performed. If a tool or capability is missing, state the blocker rather than substituting a mockup.

## Preview rules

- About 20–35 seconds.
- One brief code glimpse of the page's key snippet, then mostly the browser result.
- Built from the Part N checkpoint, in tutorial order; show nothing a later part adds.
- Open with a short title caption naming the part (e.g. "Part 2 — The list view"). Where setup is skipped, a brief
  caption such as "Existing Django project; setup omitted." is fine.

## Part 1 — Setup & first ViewSet

- Code: `class Author(models.Model)` (fields) and `cv_author = ViewSet(...)` from `library/views.py`.
- Browser: the home page, then follow its link to the plain Author list showing Ursula Le Guin.

## Part 2 — The list view

- Code: `class AuthorTable(Table)` and `table_class = AuthorTable` on `AuthorListView`.
- Browser: the table with Ursula and Octavia; click **First name** twice so the order flips both ways.

## Part 3 — Create, update, delete

- Code: `class AuthorForm(CrispyModelForm)` and `form_class = AuthorForm` on the Create and Update views.
- Browser: Mary is absent at the start. Follow the list's **Create** action, enter Mary / Shelley / M.S., save, show
  the new row. Follow Mary's **Update** action, pause on the prefilled form, change the first name to Mary
  Wollstonecraft, save, and hold on the updated row.

## Part 4 — The detail view

- Code: `id = UUIDLinkDetailColumn(attrs=Table.ca.ID)` and the detail view class.
- Browser: click Octavia's short UUID in the list; show the property grid with Octavia, Butler and Junie.

## Part 5 — Filters & permissions

- Code: `class AuthorFilter` and `filterset_class = AuthorFilter` on the list view.
- Browser: expand the filter, enter `Guin` in **Last name**, apply: Ursula remains, Octavia disappears. Reset to show
  both. Then, as `reader` with only `library.view_author`, show the list without **Create**, captioned e.g.
  "View permission only: Create is hidden."

## Part 6 — A second model: ordering & breadcrumbs

- Code: the `Book` model's ordering and its ViewSet / list view.
- Browser: the Book list; move *The Dispossessed* up and back down; follow the breadcrumb trail; then open Ursula's
  **Delete** action from the Author list and show the blocked modal naming the Earthsea publishing contract.
- Leave out Book create/update/delete; Part 3 already shows that flow.
