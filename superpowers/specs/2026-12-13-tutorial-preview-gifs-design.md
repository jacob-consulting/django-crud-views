# Tutorial preview GIFs — design

## Intent

Each of the six tutorial pages (`docs/getting_started/tutorial-1-setup.md` … `tutorial-6-books.md`) opens with
an animated GIF previewing what that page builds, so a reader sees the destination before following the steps.
The README demo GIF (`README-demo-gif-prompt-claude.md`, output `readme-demo-opus.gif`) is the model.

## Goals, non-goals, anti-goals

- Goal: one short preview GIF per tutorial page, placed at the top, built from that page's own checkpoint code.
- Goal: all six look consistent (same theme, viewport, caption style, pacing).
- Non-goal: replacing the existing static screenshots; they stay where they are as in-page reference.
- Non-goal: committing a capture/regeneration script to the repository.
- Anti-goal: GIFs that show behaviour the page's checkpoint does not produce, reorder the tutorial, or are too
  long to watch before reading (a preview, not a walkthrough).

## Approaches

- A. Six standalone prompts copied from the README prompt — independent, but ~80% duplicated and prone to drift.
- **B. One shared prompt with common rules plus a short storyboard section per page (chosen).** One place to tune
  style; run once per page ("produce the Part 3 GIF").
- C. A committed recording script — easy regeneration, but adds Playwright/FFmpeg code the project must maintain;
  the README prompt deliberately kept this out. Rejected for now.

## Decided

**Prompt file:** `superpowers/prompts/tutorial-preview-gif-prompt.md` (shared rules + six storyboards).

**Shared rules** (inherited from the README prompt): real running app, default Bootstrap 5 theme, light mode;
code scenes rendered programmatically from the exact checkpoint files with syntax highlighting and filenames;
viewport ~1000–1200 px wide, legible at ~800 px; silent, loops cleanly; meaningful first frame; temporary
workspace outside the repo, cleaned up afterwards; no fabricated UI; verify flows (and Django checks) before
recording.

**Preview-specific rules:** ~20–35 s; one brief code glimpse of the page's key snippet, then mostly browser
result; built from that page's checkpoint in tutorial order; caption "Existing Django project; setup omitted"
where relevant; target ≤ 5 MiB each (hard cap 10 MiB).

**Storyboards:**

| Part | Code glimpse | Browser result |
|---|---|---|
| 1 Setup | `Author` model + `cv_author = ViewSet(...)` | Home page → plain Author list with Ursula |
| 2 List | `AuthorTable` + `table_class` | Table with Ursula + Octavia; click **First name** twice, sort flips |
| 3 Forms | `AuthorForm` + `form_class` on Create/Update | Create Mary Shelley → update to Mary Wollstonecraft |
| 4 Detail | `UUIDLinkDetailColumn` + detail view | Click Octavia's UUID → property grid (Octavia / Butler / Junie) |
| 5 Filters & permissions | `AuthorFilter` + `filterset_class` | Filter `Guin` → reset; as view-only `reader`, **Create** is absent (captioned) |
| 6 Books | `Book` ViewSet with ordering | Book list; move *The Dispossessed* up/down; breadcrumb; Ursula's blocked delete modal |

Part 6 omits Book create/update/delete (Part 3 already shows that flow).

**Outputs:** `docs/getting_started/assets/tutorial-N-preview.gif` (N = 1…6).

**Review and inclusion workflow:**

1. Stop whatever listens on port 9000, then serve a preview page on 9000 showing all generated GIFs at ~800 px
   and full size, for review through the usual tunnel.
2. The developer reviews; GIFs are revised until approved.
3. After approval, each GIF is embedded under the page's H1 and intro paragraph, e.g.
   `![Preview: what this part builds](assets/tutorial-2-preview.gif)`, and `mkdocs build` is checked.

## Left to the builder

Exact captions, timing per scene, typing speed, crop, encoder settings, and the seed data needed per checkpoint
(consistent with each page's own instructions).
