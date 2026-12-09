# AI assistants docs page: design

Date: 2026-12-09. Status: draft for maintainer approval. Size: small, docs only.

## Intent

A review of comparable packages suggested a `QuickViewSet` that generates the five standard views, to match the
shortest first examples elsewhere. The maintainer's goal is the first impression on someone comparing libraries; the maintainer
has never felt the boilerplate. The django-crud-views skill already produces the explicit code from one request,
but the docs and README do not mention it. This change makes that path visible.

## Goals

- A reader of the docs can install the skill, see what to ask it, and start a chat from a ready-made prompt.
- The README points to that page in one line.
- The "What it does not do" statement stays true: views remain explicit code in the user's app.

## Non-goals

- No `QuickViewSet` or other runtime generation, and no scaffold command. A short rationale is recorded on the
  page's issue so the suggestion is not re-argued.
- No change to the README tagline or selling points. The same review's positioning proposal is a separate
  issue.
- No support promise for assistants other than Claude and ChatGPT, and none for chats without web access.

## Anti-goals

- A published prompt that produces code that does not run against the current release.
- A page that breaks when a chat site changes its link format: every prompt must remain usable as copyable text.

## Approaches

1. **Prompts as normal code blocks, buttons added by a small script (chosen).** Each prompt is written once in the
   markdown. `docs/js/ai-prompts.js` adds the buttons and builds each link from the visible text, so the text and
   the link cannot drift. Without scripts the prompt is still readable and copyable.
2. Hand-written encoded links in the markdown. No script, but every prompt exists twice and the markdown becomes
   unreadable.
3. Links generated at docs build time by a MkDocs hook or the macros plugin. Works without browser scripts, but
   adds toolchain machinery that three or four prompts do not justify.

Rejected before these: `QuickViewSet` (contradicts the README, second runtime path the maintainer would not use)
and a scaffold command (duplicates what the skill does).

## Design

**Page.** One new page `docs/ai.md`, titled "AI assistants", added to `docs/.pages` after `getting_started`. Three
parts:

1. **Install the skill.** The two `/plugin` commands from the skills repository README, the optional
   `django-crud-views-extensions` plugin, and a sentence that the plugin version follows the package version.
2. **Example usages.** A handful of requests to make in Claude Code with the skill installed, covering building
   (CRUD for a model, a nested child ViewSet), diagnosing (why an action is hidden for a user, a system check that
   fired) and upgrading (0.29/0.30 to 1.0).
3. **Ready-made prompts.** Four prompts: basic CRUD, nested parent and child ViewSets, per-object permissions with
   django-guardian, and a state machine workflow. Each has "Open in Claude", "ChatGPT" and "Copy". A note says
   these need a chat with web access and read the skill from `main`, which tracks the current release.

**Prompt shape.** As in the spike: say that the assistant's memory of the package is unreliable; name `SKILL.md`,
`references/quickstart.md` and the one reference file for the task by full raw URL; tell it to stop if it cannot
open them; state the task with a sample model; ask for `views.py`, `urls.py`, settings and a list of unsure
points.

**Script.** `docs/js/ai-prompts.js`, registered in `mkdocs.yml` under `extra_javascript`. It finds the marked
prompt blocks, and for each adds links to `https://claude.ai/new?q=` and `https://chatgpt.com/?q=` with the
URL-encoded block text, plus a copy button. No dependencies.

**README.** One line under the quick start linking to the page.

## Verification

- Each of the four prompts is run once on claude.ai and once on chatgpt.com. The assistant must read the pages,
  and the generated code must run in a fresh project against `1.0.0rc1`. A prompt that fails is fixed or dropped.
- `mkdocs build --strict` passes; the page works with scripts disabled.

## Calls made by Claude, not decided by the maintainer

- The four prompt topics and the example usages listed above.
- File name `docs/ai.md` and its nav position.
- Raw GitHub URLs over GitHub page URLs in the prompts.
- No Claude Desktop link (`claude://`) on the published page; the web link covers it.

## Left to the builder

- Exact wording of the page and prompts.
- How prompt blocks are marked for the script (a fence class or a wrapping element).
- Button styling within the readthedocs theme.
