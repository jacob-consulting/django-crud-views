# Tabler navigation findings tracker

Tabler’s Acme Roasters demo adopted upstream navigation and link-access changes on December 1, 2026.
This tracker records which findings warrant an upstream issue and what would justify revisiting the others.
The numbers come from Tabler’s findings document. The review used upstream `56b2e802` and Tabler `48ce2f2`.

## Overview

| Tabler finding | Status | What the demo showed | Recommended disposition |
| --- | --- | --- | --- |
| [47 and 48](#47-and-48--show-a-lot-tree-on-a-flat-batch-page) | `issue-filed` | The tree needs the lot as its root and the batch page as its current view. | Document the recipe and demonstrate both routes in the questionnaire app. [#428 · Phase 06.57][issue428] |
| [42](#42--make-tree-styles-easier-to-override) | `issue-filed` | A theme has to out-rank stock CSS even after choosing its tree classes. | Move the group underline into the existing class key and lower the specificity of visual defaults. [#430 · Phase 06.58][issue430] |
| [44](#44--embed-menu-items-in-a-shell-that-owns-the-list) | `deferred` | Tabler’s shell supplies the menu list and renders its items differently in two places. | **Defer.** Revisit when a shell can reuse the stock item markup. |
| [46](#46--show-the-stable-navbar-on-a-flat-batch-page) | `declined` | The stable lot NavBar appears only on the lot and its nested routes. | Keep the stable NavBar scoped to its owner and descendants. |
| [43](#43--register-theme-classes-for-an-optional-app) | `expected-behavior` | The experimental class keys exist only when their app is installed. | **Expected behavior.** Tabler already handles both configurations. |
| [45](#45--show-a-guardian-list-in-the-menu) | `expected-behavior` | A signed-in user with no customer grants sees the Customers link. | **Expected behavior.** The list decides which rows the user can see. |
| [49](#49--initially-open-branches-on-the-lot-page) | `downstream-correction` | The current demo already marks both requested branches open. | **Downstream correction.** Revisit if a deeper branch needs a different default. |

## 47 and 48 — Show a lot tree on a flat batch page

**Status** `issue-filed` · [#428 · Phase 06.57][issue428]

A roast batch has two detail URLs. Staff can open it from the list of **all batches** or from **one lot’s batches**.
Both pages should show the tree for the batch’s lot. When someone clicks the next batch in the tree, they should stay
on the same kind of URL. Finding 47 explains why the provider needs the current view. The flat `batch` and nested
`lotbatch` ViewSets point to the same database row, but each has its own links and current-entry highlight.
Finding 48 explains why the provider also needs an explicit root. The flat URL contains no lot, and the navigation
mixin and named resolver reject a view outside the lot’s declared ancestry. [Tabler finding 47][f47] ·
[Tabler finding 48][f48]

Tabler’s flat detail, edit and delete views use the declaration directly. In this example, `self` is the current
batch view, `self.object` is the batch, and `lot_tree` is the application’s existing navigation declaration.

```python
from crud_views_experimental.navigation import NavigationContext

context["lot_tree"] = lot_tree.resolve(
    NavigationContext(request=self.request, view=self, root=self.object.lot),
    name="lot",
)
```

**Phase 06.57.** Document the direct call and demonstrate it in the existing questionnaire app. An **Open flat
detail** link on a nested question detail page will open the same answer using only its primary key. The demo
app’s regression test will visit both URLs, check the current question and follow sibling links within each
route family. The flat route is read-only. A reader with only the question-view permission can read that answer.
Displaying the questionnaire tree also requires permission to view questionnaires and pages. The issue contains
the code examples, acceptance criteria and GSD handover. [Issue #428][issue428] ·
[Upstream navigation and attachment rules](../../docs/experimental/navigation.md#attach-to-an-owner-and-its-descendants)

## 42 — Make tree styles easier to override

**Status** `issue-filed` · [#430 · Phase 06.58][issue430]

Tabler can choose a compact toggle and an uppercase group label through upstream’s class keys. The stock tree
stylesheet still gives each row a 2.5rem minimum height and underlines group labels. On the demo page that
stylesheet loads after Tabler’s CSS, so Tabler adds `nav` to its selectors to make its rules win. Changing the
class for the group label alone cannot remove the stock underline. [Tabler finding 42][f42] ·
[Upstream tree stylesheet](../../src/crud_views_experimental/static/crud_views_experimental/navigation/navigation.css)

### GSD handover for finding 42

**Outcome.** A theme that uses the stock HTML can choose compact rows and plain group headings with ordinary CSS,
even when its stylesheet loads first. The stock Bootstrap tree should look and behave as it does today.
Projects that supply their own tree already have custom templates and resolved navigation data. This issue is
limited to the opt-in stock tree renderer. [Experimental navigation guide](../../docs/experimental/navigation.md)

**Decisions.**

1. Change the existing `experimental-navigation-tree:group` default from `fw-medium` to
   `fw-medium text-decoration-underline`. Remove the `li > span` rule that hard-codes weight and underline.
   The class key then owns the stock group heading’s appearance. The existing `link-section` key independently
   styles ancestors of the current item. Check an ordinary group to isolate the group key in the regression.
   [Experimental class defaults](../../src/crud_views_experimental/apps.py)
2. Wrap the **whole selector** in `:where(...)` for overridable visual defaults. Cover type size and weight,
   row and toggle dimensions, padding, gutter width, gap and alignment where the stock tree specifies them.
   Split mixed rules so grid display and row/column placement stay with the structural CSS. Preserve text
   wrapping, the narrow-screen indentation limit, focus visibility and disclosure behavior.
3. Use ordinary theme classes for customization. Named CSS variables would help share a measurement between
   the toggle and its gutter, but each additional dimension would become another setting for theme authors to
   learn. Use the existing class keys and CSS cascade for this case. Tabler’s colors and hover rules remain
   choices for that theme. Update the group default in the [theme reference](../../docs/reference/theme.md)
   and [button class reference](../../docs/reference/buttons.md).

For example, the row selector currently sets both placement and padding. Keep grid placement on its original
selector and put the visual defaults in the low-specificity rule. A theme can assign `compact-tree-row` via
the existing link and group keys.

```css
/* Theme CSS, loaded first */
.compact-tree-row {
    min-block-size: 2rem;
    padding: .25rem .5rem;
}

/* Stock tree CSS, loaded afterwards */
[data-cv-experimental-navigation="tree"] li > :is(a, span) {
    grid-column: 2;
    grid-row: 1;
}

:where([data-cv-experimental-navigation="tree"] li > :is(a, span)) {
    min-block-size: 2.5rem;
    padding: .5rem 1rem;
}
```

**Acceptance.** Use a browser to check computed styles with real Bootstrap and the stock tree template.
The existing questionnaire demo applies its own row and decoration overrides, so use a tree without those
demo rules for the stock comparison. [Existing browser coverage](../../tests/browser/experimental-navigation.cjs)

- With stock classes, verify the ordinary group underline, row padding, aligned columns and the existing
  2.5rem toggle target. Compare the rendered button padding with the baseline too, since Bootstrap’s own
  `.btn` rule can win when a stock selector loses specificity.
- Load a small theme stylesheet **before** the stock tree CSS. Assign the example class to a link and an ordinary
  group. Verify their compact spacing and the group’s plain text decoration. The test theme should need neither
  a selector that repeats the stock DOM path nor an `!important` declaration.
- Tab to the disclosure button, verify a visible focus indicator, and operate it from the keyboard. Check
  row alignment in both configurations and retain the existing narrow-screen and disclosure coverage.

## 44 — Embed menu items in a shell that owns the list

**Status** `deferred`

The stock top menu renders a complete `<nav><ul>…</ul></nav>`. Tabler’s shell already owns the list. Its top bar
uses a dropdown for several visible children and a direct link for a single child. Its sidebar uses section
headings. Tabler supplies two small templates for those layouts. An items-only upstream template could help a
shell that wants stock dropdowns inside an existing list. Tabler would still need both of its layouts.
[Tabler finding 44][f44] · [Stock navbar template](../../src/crud_views_experimental/templates/crud_views_experimental/navigation/navbar.html)

**Defer the template change.** Revisit when a consumer can replace copied stock item markup by selecting an
items-only template. At that point, check a group with its own destination and a menu deeper than one dropdown.
Upstream currently prepares those entries specially when rendering the stock navbar. Selecting a new template
name would need to preserve that behavior. [Upstream menu rendering](../../src/crud_views_experimental/navigation/_render.py)

## 46 — Show the stable NavBar on a flat batch page

**Status** `declined`

The stable NavBar is the strip of tabs labelled **Details**, **Cupping sessions** and **Roast batches**. It finds
the lot through the view’s declared parent chain. Tabler added a nested `lotbatch` ViewSet so that the third
tab can open a list scoped to one lot and stay active on that lot’s batch pages. It also kept the flat `batch`
ViewSet for browsing the whole roastery. Flat batch pages currently show the experimental tree alone.
[Tabler finding 46][f46] · [Stable NavBar destinations and active sections](../../docs/reference/navbar.md#exact-destinations-and-active-sections)

**Decision.** Keep the stable NavBar scoped to its owner and descendants. The page’s declared ViewSet ancestry
determines both the lot shown in the header and the active tab on a batch page. Passing `batch.lot` explicitly
would identify the owner on a flat page. Tabler would still need the nested list as the **Roast batches**
destination, and upstream would need another rule for when that tab is active. The benefit in this demo does
not justify the extra code and documentation.

## 43 — Register theme classes for an optional app

**Status** `expected-behavior`

The optional `crud_views_experimental` app contributes its own class keys. Tabler registers its overrides only
when Django has installed that app, using the same check it already uses for `crud_views_workflow`. Projects
that install only core can therefore use the theme without registering unknown keys. **Keep the existing pattern.**
A short theme-author example would be worthwhile if another theme encounters the same question. Moving the keys
into core would make core own the styling vocabulary of an optional feature. [Tabler finding 43][f43] ·
[Experimental app class defaults](../../src/crud_views_experimental/apps.py)

## 45 — Show a Guardian list in the menu

**Status** `expected-behavior`

The old demo menu showed **Customers** to users with the model-level view or add permission. The new menu asks
whether the user can open the Guardian list. A signed-in user with no customer grants can open that page and see
an empty list, so the **Sales** section now appears for that user. **Keep the shared access check.** If the
application wants to hide that section for a particular audience, its menu provider can choose which entries to
offer. An upstream docs example could illustrate the empty-list case without adding a database query to every
menu render. [Tabler finding 45][f45] · [Link-access reference](../../docs/reference/link_access.md#evaluation-and-errors)

## 49 — Initially open branches on the lot page

**Status** `downstream-correction`

The finding says **Cupping sessions** and **Roast batches** start closed on lot detail. Rendering the seeded
demo page returned `data-cv-experimental-initial-open="true"` for both panels. The provider puts them alongside
the lot as top-level entries, and the stock renderer opens top-level branches and the path to the current page.
On a narrow screen, Tabler separately collapses the entire **This lot** card. Opening that card reveals the tree
with its own branch states. [Tabler finding 49][f49] · [Upstream tree rendering](../../src/crud_views_experimental/navigation/_render.py)

**Correct the downstream report.** The stock tree has no setting for choosing an arbitrary branch to start
open. A concrete case for an upstream option would be a *deeper* branch that should
open even when the current page is elsewhere. Such an example would also tell us whether the preference belongs
to one node or to every branch at a given depth.

[f42]: https://github.com/jacob-consulting/django-crud-views-tabler/blob/48ce2f2a3533da1f15fe1a0d9ea3e862d664c04c/dev/crud_views_upstream_findings_roastery.md?plain=1#L1170
[f43]: https://github.com/jacob-consulting/django-crud-views-tabler/blob/48ce2f2a3533da1f15fe1a0d9ea3e862d664c04c/dev/crud_views_upstream_findings_roastery.md?plain=1#L1190
[f44]: https://github.com/jacob-consulting/django-crud-views-tabler/blob/48ce2f2a3533da1f15fe1a0d9ea3e862d664c04c/dev/crud_views_upstream_findings_roastery.md?plain=1#L1203
[f45]: https://github.com/jacob-consulting/django-crud-views-tabler/blob/48ce2f2a3533da1f15fe1a0d9ea3e862d664c04c/dev/crud_views_upstream_findings_roastery.md?plain=1#L1216
[f46]: https://github.com/jacob-consulting/django-crud-views-tabler/blob/48ce2f2a3533da1f15fe1a0d9ea3e862d664c04c/dev/crud_views_upstream_findings_roastery.md?plain=1#L1231
[f47]: https://github.com/jacob-consulting/django-crud-views-tabler/blob/48ce2f2a3533da1f15fe1a0d9ea3e862d664c04c/dev/crud_views_upstream_findings_roastery.md?plain=1#L1245
[f48]: https://github.com/jacob-consulting/django-crud-views-tabler/blob/48ce2f2a3533da1f15fe1a0d9ea3e862d664c04c/dev/crud_views_upstream_findings_roastery.md?plain=1#L1262
[f49]: https://github.com/jacob-consulting/django-crud-views-tabler/blob/48ce2f2a3533da1f15fe1a0d9ea3e862d664c04c/dev/crud_views_upstream_findings_roastery.md?plain=1#L1281
[issue428]: https://github.com/jacob-consulting/django-crud-views/issues/428
[issue430]: https://github.com/jacob-consulting/django-crud-views/issues/430
