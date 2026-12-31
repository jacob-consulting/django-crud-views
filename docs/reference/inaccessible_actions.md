# Hide or disable inaccessible actions

An action is **inaccessible** for a user when they lack permission for its target view or
the action is not applicable right now (`cv_action_enabled` returns `False`). By default such actions are
**hidden**. Set the mode to `"disable"` to render them **disabled** (greyed out, not clickable) instead, so users can
see that the action exists. The value is `"hide"`, `"disable"` or a mapping that gives one of the two for each
refusal reason, see [A mode for each reason](#a-mode-for-each-reason).

For nested collections, [Permission by parent](link_access.md#permission-by-parent) shows how to
replace the default `cv_has_access(user, None)` check with a rule for each parent row.

The mode applies to every place an action is rendered:

- the context-button toolbar
- the placement tag `cv_context_button`, and `view.cv_get_context_buttons`, the view method that a template loops
  over to render its own buttons
- list row actions
- card actions, including child card actions
- actions inside an [action menu](action_menus.md)
- child table links (`LinkChildColumn`), for which the target view of the link decides

Two places are different, whatever the mode is. A detail-link column shows the text without a link when its link is
refused. The [bulk toolbar](bulk_actions.md#which-actions-a-user-sees) leaves a refused bulk action out.

!!! example "Try it live"
    The [Disabled Actions example](https://django-crud-views-demo.onrender.com/disabled-actions/lockable_ticket/) in the
    live demo shows a disabled and a hidden action side by side — log in as `alice` / `alice`. On a locked ticket
    alice also sees Duplicate greyed out. Log in as `charlie` / `charlie` (view permission only) to see Update
    greyed out and no Duplicate. See [Live demo](../getting_started/demo.md) for data resets and wake-up time.

## Configuration

| Where | Attribute | Values |
|---|---|---|
| Django settings | `CRUD_VIEWS_INACCESSIBLE_ACTIONS` | `"hide"` (default), `"disable"`, or a mapping with the keys `"permission"` and `"state"` |
| `ViewSet` | `inaccessible_actions` | `None` (use the setting), `"hide"`, `"disable"`, or a mapping with the keys `"permission"` and `"state"` |
| `CrudView` | `cv_inaccessible_actions` | `None` (use the ViewSet), `"hide"`, `"disable"`, or a mapping with the keys `"permission"` and `"state"` |

The mode is resolved on the **target** view of the action — the view the button links to — not on the page the
button appears on:

```python
class PublisherDeleteView(DeleteViewPermissionRequired):
    cv_viewset = cv_publisher
    cv_inaccessible_actions = "disable"  # delete is greyed out on the list rows, the cards and the detail toolbar
```

Order: `CrudView.cv_inaccessible_actions` → `ViewSet.inaccessible_actions` → `CRUD_VIEWS_INACCESSIBLE_ACTIONS`
(`CrudView.cv_get_inaccessible_actions()` returns the result).

## A mode for each reason

An action is refused for one of two reasons: `"permission"` when the user lacks the permission, and `"state"` when
`cv_action_enabled` returned `False`. A mapping names the mode for each reason. The declaration below replaces the
one of the Configuration example: a ViewSet takes one view per key, so a project that kept both delete views would
fail at registration.

```python
class PublisherDeleteView(DeleteViewPermissionRequired):
    cv_viewset = cv_publisher
    # no delete button without the permission, a greyed-out one while the state refuses
    cv_inaccessible_actions = {"permission": "hide", "state": "disable"}
```

- Both keys are required, and each value is `"hide"` or `"disable"`. All four combinations are valid.
- A permission refusal is decided first. An action that is refused for both reasons follows the `"permission"`
  entry.
- The first layer that declares a value supplies the whole value: the view, then the ViewSet, then the setting.
  A mapping is never completed from another layer.
- With nothing declared on any layer, a refused control is hidden.
- The mode decides only what is rendered. It is not access control: the target view checks the request as before,
  so a hidden or disabled control still needs a protected target view. See
  [Permissions and access](permissions_and_access.md).

Which objects count as a mapping:

- A `dict`, or an instance of a subclass of `dict`, is accepted.
- Any other mapping type, for example `types.MappingProxyType`, is rejected by the checks and by the ViewSet.
- The [manage export](manage.md#complete-values-and-unsupported-declarations) carries the mapping as a value only
  when it is a plain dict with plain string keys and values. It shows a subclass of `dict`, or a dict that holds a
  string subclass such as a `StrEnum` member, as an unsupported value.

## What "disabled" renders

The default templates render a disabled action without a URL and without the JavaScript hooks
(`data-cv-action`, `data-cv-modal`), so it cannot be activated by mouse or keyboard:

- every disabled action button (context buttons, list and card actions, whether they link or POST):
  `<button type="button" class="btn …" disabled data-cv-disabled="permission">`, and no hidden POST form
- a disabled child table link (`LinkChildColumn`) is not a button: its cell shows the label in a
  `<span data-cv-disabled="…">` without a link, as `crud_views/columns/child_disabled.html` renders it. See
  [Snippet variables](templates.md#snippet-variables) for that cell.

`data-cv-disabled` is `"permission"` when the user lacks the permission and `"state"` when `cv_action_enabled`
returned `False`. Use it to style the two cases differently:

```css
[data-cv-disabled="state"] { opacity: .35; }
```

A selector written without a tag, like this one, also matches the spans of disabled child table links. Scope a
button style such as reduced opacity to `button[data-cv-disabled="state"]`.

A disabled icon-only button keeps its `title` and `data-cv-tooltip`, but Bootstrap sets `pointer-events: none` on
`.btn:disabled`, so neither the native `title` nor a tooltip shows on hover. A theme that needs a tooltip there wraps
the button in a focusable element in its own leaf override, Bootstrap's documented workaround; the stock leaf does not.

## Asking for the mode

The classmethod `CrudView.cv_get_inaccessible_action_mode(reason)` returns the mode of a view for one refusal
reason. For the view declared under [A mode for each reason](#a-mode-for-each-reason):

```python
permission_mode = PublisherDeleteView.cv_get_inaccessible_action_mode("permission")  # "hide"
state_mode = PublisherDeleteView.cv_get_inaccessible_action_mode("state")  # "disable"
```

- The reason is `"permission"` or `"state"`, and the result is `"hide"` or `"disable"`. Any other reason raises
  `ValueError`.
- A [`LinkAccess`](link_access.md#results) member is not a reason and raises `ValueError` as well. After a call of
  `check_link_access()`, ask with `"permission"` for `LinkAccess.DENIED_PERMISSION` and with `"state"` for
  `LinkAccess.DENIED_STATE`. Do not ask for `LinkAccess.ALLOWED`: an allowed link has no refusal reason.
- `cv_get_inaccessible_actions()` returns the declared value: a string, or the mapping itself and not a copy.
  Treat it as read-only.
- The method reads the value from `cv_get_inaccessible_actions()`, so overriding `cv_get_inaccessible_actions()`
  decides the mode.
- The method is a query for your own code. The package's renderers do not call it: buttons and child table links
  read `cv_get_inaccessible_actions()` themselves. Override that method, because an override of
  `cv_get_inaccessible_action_mode()` changes nothing that is rendered.
- In strict mode ([`CRUD_VIEWS_STRICT`](settings.md#basic-settings), default `DEBUG`), a value that is neither a
  mode nor a complete mapping raises `ImproperlyConfigured` when a refused control is resolved. That includes a
  value an override of `cv_get_inaccessible_actions()` returns. A usable action never raises, because its value is
  not looked at.
- With strict mode off, such a value hides the refused control and logs a warning each time the control is resolved.
- A call of `cv_get_inaccessible_action_mode()` treats such a value the same way: it raises `ImproperlyConfigured`
  in strict mode, and otherwise logs the warning and returns `"hide"`. The method looks the mode up without any
  control.

## Missing core permission declarations

For views using the core `CrudViewPermissionRequiredMixin.cv_has_access`, a missing or falsy entry for
`cv_permission` in the ViewSet's permission mapping denies access before checking the user's permissions.
This applies to ordinary users, anonymous users and superusers, including an empty mapping or an unmatched
custom key. The action is hidden or disabled according to its target's mode; disabled output has reason
`"permission"` and no usable URL, even when the independent action-state check also denies.

Opening the target directly still raises the existing missing-permission assertion with its migration/restart
diagnostic. Fix the declaration or run the required migrations; hiding a control does not fix configuration or
replace request authorization. A previously empty default permission lookup retries, so the same ViewSet can
discover permissions created by migrations. Already populated mappings retain their existing cache policy;
this is not general cache invalidation. Resource permission declarations retain the `viewset.E260` check.

Guardian overrides have their own behavior. In particular, a missing parent permission declaration can fail
host-page rendering for the scoped [Guardian collection links](guardian.md#limits-and-configuration-failures);
this core guard does not catch that failure.

## Template variables

The table lists the data of a resolved action. See [The leaf contract](buttons.md#the-leaf-contract) for the keys
a leaf template gets, and [Snippet variables](templates.md#snippet-variables) for the context of a disabled child
cell.

| Variable | Meaning |
|---|---|
| `cv_disabled` | `True` for a disabled action, `False` for a usable one |
| `cv_disabled_reason` | `"permission"` or `"state"` (only when disabled) |
| `cv_url` | `None` when disabled |

### `cv_context_url` and `cv_get_context_buttons`

- `{% cv_context_url %}` returns `None` for every inaccessible action, in both modes — a bare URL cannot say
  "disabled".
- `view.cv_get_context_buttons()` leaves hidden buttons out and includes disabled ones with `cv_disabled=True` and
  `cv_url=None`. A loop that builds its own `<a href>` must check `cv_disabled`.

### Custom button templates

A `ContextButton(template=...)` or `ContextButton(template_code=...)` receives the disabled data whenever the mode
for the refusal reason is `"disable"`, from the string or from an entry of a mapping, and must render it. Add a
`cv_disabled` branch when a target view can give `"disable"` for a reason:

```django
{% if cv_disabled %}
    <span class="btn btn-primary disabled" aria-disabled="true">{{ cv_action_label }}</span>
{% else %}
    <a href="{{ cv_url }}" class="btn btn-primary">{{ cv_action_label }}</a>
{% endif %}
```

### Overridden tag templates

Templates you copied from `crud_views/tags/` before 0.28.0 (`list_action.html`, `card_action.html`,
`context_action.html`) test both `cv_access` and `cv_action_enabled`. A refused action fails one of the two tests:
for a permission refusal `cv_access` is not `True`, and for a state refusal `cv_access` is `True` and
`cv_action_enabled` is `False`. An unchanged copy therefore keeps **hiding** the action for either reason — never a
broken link. Replace the copy with the shipped one-line logic template
and override the leaf `crud_views/tags/button/action.html` (or `menu_item.html`) instead: it receives `cv_disabled` and
`cv_disabled_reason` and must render them, see [Buttons](buttons.md#logic-templates-and-leaves).

## System checks

| Id | Meaning |
|---|---|
| `crud_views.E104` | `CRUD_VIEWS_INACCESSIBLE_ACTIONS` is not `"hide"`, `"disable"` or a complete mapping |
| `viewset.E207` | `cv_inaccessible_actions` is not `None`, `"hide"`, `"disable"` or a complete mapping |

Both checks also report a mapping with a missing key, an unexpected key or a wrong value, and name it in the
message. The ViewSet rejects such a value for `inaccessible_actions` when it is constructed (pydantic
`ValidationError`).

The ViewSet validates the value that is passed to its constructor. A project subclass of `ViewSet` that redeclares
the field `inaccessible_actions` with a default of its own is outside that validation, because pydantic does not
validate a field default: such a ViewSet is constructed without an error, and no system check reports the default.
In strict mode, a default there that is neither a mode nor a complete mapping raises `ImproperlyConfigured` when a
refused control is resolved. With strict mode off, the control is hidden and a warning is logged, see
[Asking for the mode](#asking-for-the-mode).

## Inside action menus

Disabled actions inside an [action menu](action_menus.md) render as disabled dropdown items; hidden ones appear
nowhere, and a menu whose actions are all hidden renders no toggle.
