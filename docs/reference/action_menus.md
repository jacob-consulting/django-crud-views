# Action menus

Views with many actions render one button per action. An **action menu** keeps the actions you name as buttons and
folds all others into one dropdown (`⋯`) at the end of the group. It works in three places: list rows, the context
toolbar and cards.

!!! example "Try it live"
    The [Action Menus example](https://django-crud-views-demo.onrender.com/action-menus/chore/) in the live demo
    folds chore actions into `⋯` menus on the list, the toolbar and the cards — log in as `alice` / `alice` and as
    `bob` / `bob` to compare what each of them sees. See [Live demo](../getting_started/demo.md) for data resets
    and wake-up time.

```
List row:   [👁]  [⋯]                  Context:  [✏](active) [⋯]
                  ├ ✏ Edit
                  ├ 🗑 Delete   (disabled)
                  └ ⧉ Copy
```

![A list row with its action menu open](screenshots/action-menus.png)

## Configuration

Each location has an **inline keys** list:

| Level | List rows | Context toolbar | Cards |
|---|---|---|---|
| Django settings | `CRUD_VIEWS_LIST_ACTIONS_INLINE` | `CRUD_VIEWS_CONTEXT_ACTIONS_INLINE` | `CRUD_VIEWS_CARD_ACTIONS_INLINE` |
| `ViewSet` | `list_actions_inline` | `context_actions_inline` | `card_actions_inline` |
| `CrudView` | `cv_list_actions_inline` | `cv_context_actions_inline` | `cv_card_actions_inline` (card views) |

- `None` (default): no menu, every action is a button — today's markup, unchanged.
- `[]`: every action goes into the menu.
- `["detail"]`: `detail` stays a button, the rest go into the menu.

```python
class AuthorListView(ListViewTableMixin, ListViewPermissionRequired):
    cv_viewset = cv_author
    cv_list_actions = ["detail", "update", "delete", "up", "down"]
    cv_list_actions_inline = ["detail", "up", "down"]  # update and delete go into the menu
```

Order: `CrudView` → `ViewSet` → setting; the first value that is not `None` wins, so `[]` on a view overrides a list
on its ViewSet. The getters `cv_get_list_actions_inline()`, `cv_get_context_actions_inline()` and
`cv_get_card_actions_inline()` return the result.

Actions added to a view later land in the menu automatically. Inline buttons keep their relative order, menu items
keep theirs. Cards match an inline key against `CardAction.key`, or `child_name` for child card actions. List rows
and the toolbar match the key as written in `cv_list_actions` / `cv_context_actions` (e.g. `"home"`, not its target
`"list"`).

### Resolved on the rendering view

The inline keys belong to the **container**, so they resolve on the view that renders the group: the list view for
its row actions and toolbar, the card view for its cards, the detail/update/… view for its own toolbar. This differs
from [hide or disable](inaccessible_actions.md), which resolves on each action's **target** view.

## Label mode

Toolbar and row buttons are icon-only unless configured: their package floor is `"icon"`, which themes can change
through [registration](theme.md#theme-label-defaults) and projects override per location with
[`CRUD_VIEWS_LABEL_MODE_DEFAULTS`](settings.md#label-mode-configuration). Crispy form buttons show their
text: the `"form"` floor is `"label"`. A **label mode map** names the action keys, or form kinds, that look
otherwise:

| Level | List rows | Context toolbar | Form buttons |
|---|---|---|---|
| Django settings | `CRUD_VIEWS_LIST_ACTIONS_LABEL_MODE` | `CRUD_VIEWS_CONTEXT_ACTIONS_LABEL_MODE` | `CRUD_VIEWS_FORM_ACTIONS_LABEL_MODE` |
| `ViewSet` | `list_actions_label_mode` | `context_actions_label_mode` | `form_actions_label_mode` |
| `CrudView` | `cv_list_actions_label_mode` | `cv_context_actions_label_mode` | `cv_form_actions_label_mode` |
| Getter | `cv_get_list_actions_label_mode()` | `cv_get_context_actions_label_mode()` | `cv_get_form_actions_label_mode()` |

Each is a dict of action key to `"label"` (text only), `"icon"` (icon with a visually hidden label and a tooltip) or
`"both"` (icon and text). The form maps are keyed by form kind instead, one of `submit`, `cancel`, `delete`,
`filter-submit` and `filter-reset`. A key the map does not name falls through to the next step of its location's
resolution below; an empty dict names no key.

```python
class AuthorListView(ListViewTableMixin, ListViewPermissionRequired):
    cv_viewset = cv_author
    cv_context_actions_label_mode = {"create": "both"}  # "Create" with its icon; the rest follow the floor
```

The map is selected whole: `CrudView` → `ViewSet` → setting, the first value that is not `None` wins. The layers are
not merged, and `{}` on a view replaces whatever its ViewSet says. Only `CRUD_VIEWS_LABEL_MODE_DEFAULTS` merges, per
location; see [Label-mode configuration](settings.md#label-mode-configuration) for which knob merges and which
replaces. Keys are the configured keys, as for the inline lists (`"home"`, not its target `"list"`). The getters
`cv_get_list_actions_label_mode()`, `cv_get_context_actions_label_mode()` and `cv_get_form_actions_label_mode()`
return the selected dict, `cv_get_action_label_mode(location, key)` the mode of one key (`location` is `"context"`,
`"list"` or `"form"`).

### Context label-mode resolution

For one key of the context toolbar (and `{% cv_context_button %}`), the first step that gives a mode wins:

1. the rendering view's own `cv_context_actions_label_mode`, if it names the key;
2. the key's context button, [`ContextButton.label_mode`](context_buttons.md#contextbutton), if it is not `None`;
3. the map selected whole from `cv_context_actions_label_mode`, `ViewSet.context_actions_label_mode` and
   `CRUD_VIEWS_CONTEXT_ACTIONS_LABEL_MODE` (the first that is not `None`), if it names the key;
4. the target view's `cv_context_action_label_mode`, the [target-view default](#target-view-default);
5. `default_label_mode("context")`: project `CRUD_VIEWS_LABEL_MODE_DEFAULTS`, then theme registration for `"context"`, then package default
   `"icon"`.

The floor in step 5 is read only when no earlier step decides the key.

### List label-mode resolution

For one key of a list row:

1. the map selected whole from `cv_list_actions_label_mode`, `ViewSet.list_actions_label_mode` and
   `CRUD_VIEWS_LIST_ACTIONS_LABEL_MODE` (the first that is not `None`), if it names the key;
2. otherwise `default_label_mode("list")`: project `CRUD_VIEWS_LABEL_MODE_DEFAULTS`, then theme registration for `"list"`, then package default
   `"icon"`.

Row actions never read a context button's `label_mode` or the target view's `cv_context_action_label_mode`.

### Form label-mode resolution

A crispy form button in a layout (see [Forms](buttons.md#forms)) first selects the view that **owns** it, then reads
that owner's configuration. The owner is the first of these that is not `None`; the lookup stops there, and a falsey
object is an owner too:

1. `cv_view` of the form being rendered (set by `CrispyFormMixin`), never an enclosing form's;
2. the `view` of the helper of the current `{% crispy %}` call (the list filter helper's view);
3. the `view` of the page in the template context.

For one form kind of a crud_views owner (a `CrudView` class or instance):

1. the map selected whole from `cv_form_actions_label_mode`, `ViewSet.form_actions_label_mode` and
   `CRUD_VIEWS_FORM_ACTIONS_LABEL_MODE` (the first that is not `None`), if it names the kind;
2. otherwise `default_label_mode("form")`: project `CRUD_VIEWS_LABEL_MODE_DEFAULTS`, then theme registration for `"form"`, then package default
   `"label"`.

The owner answers through `cv_get_action_label_mode("form", kind)`, so a subclass override of it or of
`cv_get_form_actions_label_mode()` applies. An ordinary Django view as owner, or no owner at all, uses
`CRUD_VIEWS_FORM_ACTIONS_LABEL_MODE` and then the floor; a helper or page view lower in the list is never borrowed.
Forms embedded in a page of another view follow their own owner, and differing owners are never reported.

`None` on a view or ViewSet inherits the next layer; `{}` selects an empty map, so every kind takes the floor and the
lower maps are not read. A kind the selected map does not name reads the floor directly, never a lower map. No
context button, target-view default or scalar attribute applies to form kinds.

```python
class AuthorCreateView(CrispyViewMixin, CreateViewPermissionRequired):
    form_class = AuthorForm
    cv_viewset = cv_author
    cv_form_actions_label_mode = {"submit": "both"}  # Save with its icon; cancel follows the "form" floor
```

### Form checks

The form maps name a finite set of kinds, so their checks differ from the context and list maps, whose rules stay as
they are (there an invalid value makes the whole map one `viewset.E211`):

- `viewset.E211`: a view's own `cv_form_actions_label_mode` that is not `None` or a dict, or has a key that is not a
  string. One error; the entries are then not checked.
- `viewset.E210`: one error per entry of a string-keyed map whose mode is not `"label"`, `"icon"` or `"both"`, in map
  order. An unknown kind with an invalid mode is reported once, here.
- `viewset.W291`: the kinds of a view's own map that have a valid mode but are not form kinds (typo?), listing the
  five kinds.
- `crud_views.E106`: `CRUD_VIEWS_FORM_ACTIONS_LABEL_MODE` is not a dict of form kind → mode; an unknown kind is an
  error here. `ViewSet(form_actions_label_mode=...)` raises a validation error at construction for the same mistakes,
  unknown kinds included. Neither emits W291.
- `crud_views.E108`: an invalid `"form"` entry of `CRUD_VIEWS_LABEL_MODE_DEFAULTS`.

The messages name `cv_form_actions_label_mode`, the form kinds and the form floor.

`viewset.W292` reports a form button that resolves to `"icon"` while its icon is not available. It sees only what is
known without a request: the form class a view selects (`form_class`, or each distinct class of a dict
`polymorphic_forms` of a polymorphic view) while its `helper`, `get_form_actions()` and button hooks are the
package's, and the view's filter helper while `get_filterset()` and the helper's `get_form_actions()` are inherited. A
`CrispyDeleteForm` checks delete (`delete_icon`) and cancel; any other `CrispyFormMixin` form, the workflow form
included, checks submit (`submit_icon`) and cancel; the filter helper checks filter-submit and filter-reset. Forms
and helpers are never instantiated and no hook, `get_form_class()` override or icon renderer runs. An icon is not
available when it is `None` or `""`, when [`CRUD_VIEWS_ICONS`](icons.md#crud_views_icons) maps its name to `None` or
`""`, when its prefix names no registered library (`submit_icon="unknown:save"`), or when the built-in font
renderer's `class` is not a usable format string. Overridden hooks and providers are left to the render-time rule:
under [`CRUD_VIEWS_STRICT`](settings.md#basic-settings) such a button raises `ValueError` naming its form kind,
otherwise it logs a warning on each render and shows its label. A map or floor that is itself invalid is skipped
here and reported by E106, E108, E210 or E211.

### Card label-mode resolution

Cards do not use the maps. For one inline card button:

1. `CardAction.label_mode`, if it is not `None`;
2. the card view's own instance `cv_card_actions_label_mode`, if it is not `None`; without an own instance value,
   the class-level resolver uses the class attribute if it is not `None`;
3. `default_label_mode("card")`: project `CRUD_VIEWS_LABEL_MODE_DEFAULTS`, then theme registration for `"card"`, then package default `"both"`.

An own instance `None` opts directly into step 3, bypassing an inherited class value. This includes an explicit
`None` passed to `as_view()` or assigned to `self` during a request. The floor is read lazily, only when needed.

The public classmethod `CardListView.cv_get_card_actions_label_mode()` resolves class-level defaults (class
attribute, otherwise step 3) and stays callable on the class. Calling it through an instance still reads class
configuration. Subclass resolver overrides remain fallback hooks when there is no own instance value; an explicit
instance choice, including `None`, takes precedence over them. To read the effective mode of one action, use its
stamped `cv_label_mode` from `cv_get_card_action_data()` or the rendered button context. See
[Card list view](card-list-view.md#label-mode) for instance configuration examples.

### Target-view default

A toolbar button already takes its variant, icon and short label from the view it opens. A view can also say how it
looks in a toolbar, with `cv_context_action_label_mode` (`"label"`, `"icon"` or `"both"`; `None` by default):

```python
class ProjectUpdateView(UpdateViewPermissionRequired):
    cv_action_variant = "tertiary"
    cv_action_short_label_template_code = "Edit"
    cv_context_action_label_mode = "label"  # text in a toolbar, still icon-only in table rows


class ProjectCreateView(CreateViewPermissionRequired):
    cv_action_variant = "primary"
    cv_action_short_label_template_code = "New project"
    cv_context_action_label_mode = "both"  # icon + text in a toolbar
```

Set on base classes, this describes a project's toolbars without a map per ViewSet or a registered button per key.
It sits just above the project floor: a page's map, a button's `label_mode`, the ViewSet map and the setting map all
win over it for a key they name, and it wins over the `"context"` entry of `CRUD_VIEWS_LABEL_MODE_DEFAULTS` (see
[Context label-mode resolution](#context-label-mode-resolution)). It applies to the context toolbar and `{% cv_context_button %}` only; table rows pointing at the
same view keep following the list maps. Every button that builds its data from the view it opens follows it, across
ViewSets too: `home`, `parent`, a `ChildContextButton` or a `SiblingContextButton`.

The two attributes differ by one letter and do different jobs:

| Attribute | Type | Set on | Meaning |
|---|---|---|---|
| `cv_context_actions_label_mode` | dict | the page showing the toolbar | "on my toolbar, key X looks like this" |
| `cv_context_action_label_mode` | str | the view the button opens | "wherever a toolbar points at me, I look like this" |

An invalid value fails `viewset.E210`.

### Rendering

A labelled button shows its short label (`"Create"`, not `"Create new author"`), has no `title` and no tooltip, and
the visible text is its only accessible name. A theme styles the modes apart with `context:primary:both` and the
like in the [class table](buttons.md#the-class-table). The maps and the floor apply to inline buttons; an action
folded into the menu renders icon and short label in every mode. The filter toggle of filtered list views renders from
its own template but follows the resolved mode of its key like any inline button, and passes it to the class lookup.
It has no target view and therefore no [target-view default](#target-view-default); see
[The filter toggle](context_buttons.md#the-filter-toggle).

An icon-only button needs an icon. A toolbar, row or card button whose mode is `"icon"` while its icon is empty would
render nothing visible, so it raises under [`CRUD_VIEWS_STRICT`](settings.md#basic-settings) (default `DEBUG`) and
otherwise renders as `"label"` with a logged warning. pytest-django runs tests with `DEBUG=False`: set
`CRUD_VIEWS_STRICT = True` in your test settings so such a button fails the tests. System check `viewset.W292` reports
the toolbar cases it can see at startup.

## What is never folded

- Context buttons with their own `template=` or `template_code=`: they render a whole button, which cannot become a
  dropdown item.
- The filter toggle of filtered list views: it has its own template, which renders the resolved label mode inline.

`up` / `down` (ordered views) can be folded but are awkward in a menu — keep them inline.

POST-only actions (`ActionView`, `OrderedUpView` / `OrderedDownView`) work everywhere, inline and inside the menu: the
container renders a hidden `<form method="post" id="cv_form_…">` per action before the button group, and the button or
menu item carries `data-cv-action="submit-form"` and `data-cv-target` to submit it. Disabled actions get no form.

## Hide and disable

For each refused action, the target's [mode for that reason](inaccessible_actions.md#a-mode-for-each-reason)
determines whether the menu hides or disables the item.

- Hidden actions appear nowhere. If every menu action is hidden, no toggle is rendered.
- Disabled actions inside the menu render as `<button type="button" class="dropdown-item" disabled>` with
  `data-cv-disabled="permission|state"` and no URL or JS hooks. If every menu action is disabled, the toggle remains.

## Labels, icons and the active action

Menu items show the target view's icon (fixed width, `cv-icon-fw`) and a visible text label — the short action label
(`cv_action_short_label`), or `CardAction.label` on cards — in every [label mode](#label-mode). All context, list and
card menu items have no automatic title or tooltip, regardless of their inline mode. The old context-menu
native-title branch is unsupported; migrate copied leaves using the [complete recipe](buttons.md#copied-menu-leaf).
A context button's own `label_template` / `label_template_code` is also used as its menu item text.
`CardAction.variant`, `flex` and `label_mode` apply to inline card buttons only.

On the context toolbar the current page's action is highlighted: inline with `.active`, inside the menu with
`.active` and `aria-current="page"`.

## Menu icon

The toggle icon is the semantic icon `actions-menu` (default `fas:ellipsis`). Change it with
`CRUD_VIEWS_ICONS = {"actions-menu": "fas:bars"}`; see [Icons](icons.md).

With a [host-placed](icons.md#host-placement) icon library the toggle and the menu items carry the icon class
themselves and render no icon element: the toggle takes its location's `*:icon-host` class, every menu item the
`menu:icon-host` class (`"{name_class}"` by default; e.g. `"link-icon {name_class}"` for a base class).

## Templates

| Template | Renders |
|---|---|
| `crud_views/columns/actions.html` | list row container |
| `crud_views/tags/context_actions.html` | context toolbar container |
| `crud_views/tags/card.html` | card (`CardListView.cv_card_template`) |
| `crud_views/tags/actions_menu.html` | dropdown wrapper and item list |
| `crud_views/tags/actions_menu_toggle.html` | the toggle button only |
| `crud_views/tags/actions_menu_item.html` | one menu item (logic template) |
| `crud_views/tags/actions_menu_item_label.html` | legacy: icon and label from raw keys, kept for 0.30 overrides of `actions_menu_item.html` |
| `crud_views/tags/button/action.html` | leaf: one inline button |
| `crud_views/tags/button/menu_item.html` | leaf: one dropdown item |
| `crud_views/tags/button/menu_item_label.html` | leaf: icon and label of an item (`cv_icon`, `cv_short_label`) |
| `crud_views/tags/button/container.html` | leaf: the inline buttons and the menu of one location |

The logic templates and leaves are described in [Buttons](buttons.md#logic-templates-and-leaves).

Template variables of `actions_menu.html` / `actions_menu_toggle.html`: `cv_menu_items`, `cv_location`
(`"list"`, `"context"`, `"card"`), `cv_menu_icon`, and for the toggle `cv_menu_icon_class` / `cv_menu_icon_inline`
(the host class, and whether to render `{% cv_icon cv_menu_icon %}` inside it). The classes come from the [button class table](buttons.md) with
`{% cv_button_class cv_location "menu-wrapper" %}` and `{% cv_button_class cv_location "menu-toggle" %}`. A menu item
leaf gets the flat leaf contract (`cv_href`, `cv_key`, `cv_short_label`, `cv_icon`, `cv_disabled`, `cv_modal`,
`cv_active`, …), see [the leaf contract](buttons.md#the-leaf-contract).

For custom loops, the groups are available on the views: `cv_get_list_action_group(obj)`,
`cv_get_context_action_group(obj)`, `cv_get_card_action_group(obj)` return an `ActionGroup` (`inline`, `menu`,
`all`) or `None` when the menu is off.

### Example: a split-style toggle

Override `crud_views/tags/actions_menu_toggle.html` to show a caret instead of the icon. This suits only groups with
exactly one inline button — the caret reads as "options for the button on the left":

```django
{% load crud_views i18n %}
<button type="button" class="{% cv_button_class cv_location "menu-toggle" %} dropdown-toggle dropdown-toggle-split"
        data-{% cv_data_prefix %}-toggle="dropdown" aria-expanded="false" aria-label="{% translate 'More actions' %}"
        {% if cv_location == "list" %}data-{% cv_data_prefix %}-popper-config='{"strategy":"fixed"}'{% endif %}>
    <span class="{% cv_button_class cv_location 'hidden-label' %}">{% translate "More actions" %}</span>
</button>
```

### Overridden containers

The group is always an `ActionGroup` (`inline`, `menu`, `all`). A project that overrides `columns/actions.html`,
`context_actions.html` or `card.html` includes `crud_views/tags/button/container.html` (with `cv_buttons`, `cv_group`
and `cv_location`), or renders `group.inline` and `group.menu` itself. Overrides that predate the
menu keep their markup and do not get it.

## Bootstrap JavaScript and clipping

The stock menu is a Bootstrap 5 dropdown. The base template must load the Bootstrap **bundle**
(`bootstrap.bundle.min.js`, Popper included) — modals and the language selector already need it.
Compatible forks can [register their native data-attribute prefix](theme.md#data-attribute-prefix) and load their
matching library; registration does not replace the library or change the dropdown DOM.

Row menus use Popper's fixed strategy (`data-{% cv_data_prefix %}-popper-config='{"strategy":"fixed"}'`,
rendering `data-bs-popper-config` by default), so they are not clipped by a `.table-responsive` wrapper.
Context and card toggles omit this attribute.

## System checks

| ID | Meaning |
|---|---|
| `crud_views.E105` | a `CRUD_VIEWS_*_ACTIONS_INLINE` setting is not `None` or a list of strings |
| `viewset.E208` | a `cv_*_actions_inline` attribute is not `None` or a list of strings |
| `viewset.W290` | a view's own `cv_*_actions_inline` names a key that is not among that location's actions (typo?) |
| `crud_views.E106` | a `CRUD_VIEWS_*_ACTIONS_LABEL_MODE` setting is not a dict of action key → `"label"` / `"icon"` / `"both"` (for `CRUD_VIEWS_FORM_ACTIONS_LABEL_MODE`, of form kind; an unknown kind is an error) |
| `crud_views.E108` | error: `CRUD_VIEWS_LABEL_MODE_DEFAULTS` is not a dict, names a key that is not a button location (`"context"`, `"list"`, `"card"`, `"form"`, `"bulk"`), or maps one to a mode that is not exactly `"label"`, `"icon"` or `"both"` |
| `viewset.E211` | a `cv_*_actions_label_mode` attribute is not `None` or such a dict (`cv_card_actions_label_mode` is the string or None default of card views, `cv_context_action_label_mode` the string or None target-view default; both are scalars, not maps); for `cv_form_actions_label_mode` see [Form checks](#form-checks) |
| `viewset.W291` | a view's own `cv_*_actions_label_mode` names a key that is not among that location's actions (typo?); for forms, a key with a valid mode that is not a form kind |
| `viewset.E210` | a view's own `cv_form_actions_label_mode` maps a form kind to an invalid mode, see [Form checks](#form-checks) |
| `viewset.W292` | a context toolbar key resolves to `"icon"` (target-view default included) while its target view has no `cv_icon_action` (keys folded into the menu, buttons with their own template or `get_context()` and unregistered targets are not checked; the render-time rule covers them); for forms see [Form checks](#form-checks) |

W290 and W291 check only values set on the view class. ViewSet and setting values are shared defaults and may name
keys some views lack.
