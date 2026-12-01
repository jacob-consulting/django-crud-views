# Preserved layout blueprints — phase 06.55

The user selected **A (Simple sidebar)** on 2026-12-01. **B (Two cards)** and
**C (Resizable workspace)** remain fully interactive in this saved snapshot.
The implementation choice does not delete or simplify the alternative designs.

## Restart later

From the repository root:

```bash
python3 .planning/phases/06.55-add-experimental-navigation-with-dynamic-menus-and-entity-tr/previews/navigation-split-layout/serve.py
```

Open http://localhost:9000/ and use the A/B/C buttons. Stop with Ctrl+C.
If 9000 is already occupied, use `--port 9001`. The launcher works from any
directory when given its absolute path. It serves only this preview folder.
Python's standard library is sufficient; Django, Node and a database are not needed.
You can also open `index.html` directly in a browser.

`index.html` and `theme.css` are the editable blueprint. `option-a.png`,
`option-b.png`, and `option-c.png` capture the original desktop appearances.
All three include the shared QuestionnaireAnswer header and small chevrons.
Tree selection, fake editing/saves, mobile widths, and C's divider remain available.
All changes inside this prototype are in browser memory and reset on reload.

The old screenshot-gallery link is available only in the original combined
preview server; the archived layout itself has no external dependencies.
