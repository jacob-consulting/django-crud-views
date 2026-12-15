# Live demos at the front door — design (short)

**Intent.** When 1.0.0rc1 was shown to colleagues, the two Acme Roasters demos (CoreUI and Tabler) were hard to
find: the only workable path was default demo → Theming → button. Theming is a strong selling point, so a first
visitor on GitHub, PyPI or the docs must see all three live demos without opening anything first. The three demos
get equal billing.

**What exists and stays.** The links are already in five places, each filed as a subtopic: bullet 7 of 8 in the
README and docs home ("Pluggable themes"), the showcase at the top of `docs/reference/theme.md`, and the public
top-level **Theming** page of the default demo (both from #471). None of that moves. `docs/getting_started/demo.md`
names only the default demo; the README's "Try it online" paragraph sits below the install section.

**Goals.**

1. A row of three linked screenshots directly under the hero GIF in `README.md` and `docs/index.md`.
2. A new Bootstrap 5 screenshot for that row.
3. The Getting Started page "Live demo" becomes "Live demos" and lists all three.
4. The one-line descriptions on PyPI and GitHub say what the package is.

**Non-goals.** Moving the showcase out of `theme.md` (decided on 2026-12-07, pinned by
`tests/docs_navigation.py`); changes to the example apps, the theme repos' code or the Render deployments; a
runtime theme switcher; cross-links between demos; a new GIF; adding seed data to any example.

**Anti-goals.** The Bootstrap 5 tile looking like the poor option next to Acme Roasters. A README top that grows
beyond one extra row before the pitch.

**Approaches.**

- *Screenshot row plus "Live demos" page plus metadata (chosen).* Reaches GitHub, PyPI and the docs with zero
  clicks, uses the existing theme captures, and needs no package code.
- *Move the showcase into Getting Started.* Rejected: reverses the 2026-12-07 placement and breaks the tests that
  pin it, for little gain once the row exists.
- *Promote Theming inside the default demo.* Already shipped in rc1; it only helps visitors who have opened the
  default demo.
- *One demo with a runtime theme switcher.* Rejected: themes are chosen by `INSTALLED_APPS` order; there is no
  theme setting to switch.
- *A GIF cycling one screen through three themes.* Rejected: cannot link to three targets and must be re-recorded
  on every UI change.

**Decided.**

*The row.*

| Tile | Image | Caption | Links to |
|---|---|---|---|
| 1 | new Books list capture | Bootstrap 5 — Feature tour | <https://django-crud-views-demo.onrender.com/> |
| 2 | `docs/assets/theming/coreui-orders-overview.png` | CoreUI — Acme Roasters | <https://django-crud-views-coreui-demo.onrender.com/> |
| 3 | `docs/assets/theming/tabler-orders-overview.png` | Tabler — Acme Roasters | <https://django-crud-views-tabler-demo.onrender.com/> |

- A short lead line above the row, "See it live in three themes", and one line below it: the free hosting may take
  a minute to wake, and sign-in details are on the Live demos page.
- Each image opens its live demo, not the full-size picture.
- Position: in the README between the hero GIF and the bold pitch; in `docs/index.md` between the hero GIF and
  the "Try it live" paragraph. The existing "Try it online" / "Try it live" paragraphs and the "Pluggable themes"
  bullet stay.
- The README uses absolute `raw.githubusercontent.com/.../main/...` image URLs, as the hero GIF does, so PyPI
  renders them; `docs/index.md` uses relative paths.
- All three tiles show a table of records, so the row reads as one kind of screen in three looks.

*The Bootstrap 5 capture.*

- The Books list of the Library example (`/library/book/`), signed in as `alice`: full viewport including the
  top navbar, 1440 × 1100 CSS pixels, device scale 1, light mode, English, scroll position (0, 0). These match the
  conditions of the four theme captures.
- Stored as `docs/getting_started/assets/demo-bootstrap5-book-list.png`. It must not go into
  `docs/assets/theming/`: `examples/bootstrap5/theming/tests.py` requires exactly four files there.
- Added as a new named capture to `scripts/generate_screenshots.py`, so it is regenerated with the others. The
  existing `tutorial-book-list.png` (cropped to the card) is untouched.
- The ViewSet Navigation example's Orders list was considered and dropped: one order, one column.

*The Live demos page.*

- `docs/getting_started/demo.md` keeps its file name and URL. Its title and its label in
  `docs/getting_started/.pages` become "Live demos".
- A new section at the top lists the three demos: what each is, how to sign in, the link.
  - Default demo: the example project, one app per feature, Bootstrap 5; `alice` / `alice`, `bob` / `bob`,
    `developer` / `developer`.
  - CoreUI and Tabler demos: Acme Roasters, a fictional coffee company's back office; `alex`, `sam` or `kim`
    with password `demo` (the sign-in page offers these accounts).
- The section links to the showcase screenshots at `reference/theme.md#acme-roasters-showcase`.
- Everything the page says today stays below, under a heading that marks it as the default demo's guide.

*Descriptions.*

- `pyproject.toml` `description` and the main repo's GitHub description both become: "CRUD class-based views for
  Django, grouped into ViewSets: tables, filters, forms, permissions and pluggable themes". The PyPI summary
  changes with the next release.
- Main repo topics: add `crud`, `class-based-views`, `bootstrap5`, `themes` to `django`, `python`.
- Tabler repo description: "Tabler theme for django-crud-views, with a Tabler page shell and crispy-forms
  template pack" (its package description).
- CoreUI and Tabler repo website fields: each repo's live demo URL.
- The GitHub fields are set with `gh repo edit` outside any PR, as the last step, after Alex has seen the exact
  text again.

**Constraints.**

- `tests/docs_navigation.py` pins the showcase on the theme reference page, including its wording.
- `examples/bootstrap5/delete_demo/tests.py` requires `demo.md` to keep "plain text" and "Book links" and to omit
  three older phrases; `tests/test1/test_experimental_navigation_docs.py` references `getting_started/demo/`.
- `tests/test1/test_readme_snippet.py` requires exactly one "This is all you write" heading in the README.
- The row must render as one row of three, with no horizontal scrolling at desktop width, in all three places:
  GitHub, PyPI (check with `readme_renderer`) and the MkDocs `readthedocs` theme.

**Left to the builder.**

- The row's markup. Start with a plain Markdown table; if any of the three renderers does not shrink the
  1440-pixel images to the cell width, use `<a><img width="…"></a>` HTML instead. Same markup idea in both files.
- Alt texts and the exact wording of the lead and follow-up lines.
- The assertions that prove the Books page is settled before capture, following the script's existing pattern.
- Whether the change earns a `CHANGELOG.md` entry under Maintenance, following how #440 and #445 were recorded.
- A test that guards the new row is not required; add one only if an existing docs test has an obvious place for it.
