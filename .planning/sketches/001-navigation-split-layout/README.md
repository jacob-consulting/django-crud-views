---
sketch: 001
name: navigation-split-layout
question: "Which two-pane treatment best supports a shared root header and lightweight tree?"
winner: A
tags: [navigation, owner-header, layout]
---

# Navigation split layout

User-requested throwaway HTML preview for phase 06.55 visual UAT. Production source is unchanged.

## Shared requirements

- Root QuestionnaireAnswer instance header spans both columns. Its title, progress and
  View/Edit/Review actions remain stable while navigating pages/questions.
- Tree left; selected node's ordinary content and actions right.
- Small 12px unboxed chevrons, consistent leaf gutter, visible keyboard focus; pointer
  targets remain larger than the glyphs (32px desktop, 40px on touch).
- Real example structure: Getting started → About you / Your plans → four questions.
- Real scalar form fields: answer, is_answered; fake saves stay in browser memory.
- Phone layout offers a collapsible tree above content; the owner header remains shared.

## Variants

- **A: Simple sidebar** — 280px tree separated by a rule; quiet current-row fill.
  Suggested starting point: smallest custom-template/CSS change, no resize behavior.
- **B: Two cards** — 312px navigation card beside the content card; stronger panel and
  current-item separation. Root header remains above both cards.
- **C: Resizable workspace** — adjustable left pane and independent pane scrolling.
  Adds a resize interaction; useful when users spend longer in a large tree.

The user selected A on 2026-12-01 and explicitly requested preservation of B.
All three options are archived with a standalone launcher under the phase
`previews/navigation-split-layout/` directory.

## Preview checks

Checked all three variants in the installed Chromium browser: header above both panes,
tree left/content right, stable owner identity across selection, branch expansion and
collapse, 375px preview without horizontal overflow, mobile tree open/selection/close,
fake answer save with updated root progress, root title edit, root review, pointer and
keyboard resize, long labels and reset. Zero page errors. Desktop and phone screenshots
were visually inspected; these checks certify the throwaway preview only.

## How to view

Open `index.html`, or http://localhost:9000/001-navigation-split-layout/ while the preview
server is running. Use the top variant buttons, click tree captions, expand branches,
switch View/Edit, save an answer, and try the viewport controls. C's divider supports
pointer dragging and Left/Right/Home/End keys. The old gallery is `/gallery.html`.

## Boundaries

No framework, build, dependency or backend. Inline vanilla JavaScript simulates content
selection and saves; no application database changes occur. Existing package templates,
permission behavior and request routes are not changed by this preview. The final choice
will need a scoped template plan and updated acceptance evidence before phase completion.
