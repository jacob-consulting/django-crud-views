# Template tags

This catalogue lists the 48 tags in `crud_views` (34 stable and 14 provisional), its separate stable
filter, and the internal tag in `crud_views_formsets`. Load the library in each template that uses it:

```django
{% load crud_views %}
```

The [stability policy](../development/stability.md) defines these tiers. Provisional APIs may change in
minor releases with changelog and migration notes; patch releases preserve compatibility. Internal
entries describe rendering machinery and carry no public compatibility promise. Inclusion here does
not promote an entry to stable. The [object-detail library](object_detail_layout_packs.md) has its own
six stable tags.

## `crud_views`: stable tags

| Library | Exact name | Kind | Classification |
| --- | --- | --- | --- |
| `crud_views` | `cv_data_prefix` | tag | Stable |
| `crud_views` | `cv_css` | tag | Stable |
| `crud_views` | `cv_js` | tag | Stable |
| `crud_views` | `cv_const_js` | tag | Stable |
| `crud_views` | `cv_config` | tag | Stable |
| `crud_views` | `cv_render_list_action_form` | tag | Stable |
| `crud_views` | `cv_container_layout` | tag | Stable |
| `crud_views` | `cv_button` | tag | Stable |
| `crud_views` | `cv_render_button` | tag | Stable |
| `crud_views` | `cv_context_action_form` | tag | Stable |
| `crud_views` | `cv_context_button` | tag | Stable |
| `crud_views` | `cv_cancel_url` | tag | Stable |
| `crud_views` | `cv_context_url` | tag | Stable |
| `crud_views` | `cv_querystring` | tag | Stable |
| `crud_views` | `cv_context_actions` | tag | Stable |
| `crud_views` | `cv_header_icon` | tag | Stable |
| `crud_views` | `cv_filter_header` | tag | Stable |
| `crud_views` | `cv_header` | tag | Stable |
| `crud_views` | `cv_heading_icon` | tag | Stable |
| `crud_views` | `cv_heading` | tag | Stable |
| `crud_views` | `cv_breadcrumb` | tag | Stable |
| `crud_views` | `cv_navbar` | tag | Stable |
| `crud_views` | `cv_navbar_identity` | tag | Stable |
| `crud_views` | `cv_navbar_items` | tag | Stable |
| `crud_views` | `cv_messages` | tag | Stable |
| `crud_views` | `cv_alert` | tag | Stable |
| `crud_views` | `cv_paragraph` | tag | Stable |
| `crud_views` | `cv_render_form` | tag | Stable |
| `crud_views` | `cv_pagination` | tag | Stable |
| `crud_views` | `cv_card_action_group` | tag | Stable |
| `crud_views` | `cv_card` | tag | Stable |
| `crud_views` | `cv_icon` | tag | Stable |
| `crud_views` | `cv_icon_class` | tag | Stable |
| `crud_views` | `cv_button_class` | tag | Stable |

For related usage, see [base templates](templates.md#base-template), [assets](assets.md),
[buttons](buttons.md), [context buttons](context_buttons.md), [action menus](action_menus.md),
[breadcrumbs](breadcrumb.md), [navbar](navbar.md), [messages](messages.md) and [icons](icons.md).

### Pagination

```django
{% cv_pagination %}
```

Renders the theme's pagination snippet using `page_obj`, `paginator` and `is_paginated` from the
current context. It preserves the request's query parameters except `page`, which each pagination
link supplies. It takes no explicit arguments. See [ListView](list_view.md).

### Resolved list-action POST forms

```django
{% cv_render_list_action_form action %}
```

Pass one already-resolved action context dictionary as `action`. The tag renders the hidden POST
form used by that action; empty or disabled action data renders no form. The form template also
omits GET actions. Use the same resolved action data as the button, as shown in
[action menus](action_menus.md).

### Filter heading

```django
{% cv_filter_header %}
```

Returns the current view's `cv_filter_header` value. It takes no explicit arguments and requires
`view` in the template context. This is the tag name; `cv_filter_header_template` is a separate
view attribute. See [ListView filtering](list_view.md).

### Cards and their action groups

```django
{% cv_card object %}
{% cv_card_action_group object as group %}
```

`cv_card` renders one object using the view's `cv_card_template`, falling back to
`crud_views/tags/card.html` when that attribute is absent. It supplies `object`, `view` and `request`
to the card template, including request context processors.

`cv_card_action_group` returns the view's action group for the supplied object, split into inline
buttons and menu items. It returns `None` when the view has no card-action-group method. Both tags
require the current `view` in context. See [card-list views](card-list-view.md) and
[action menus](action_menus.md) for rendering the group.

## `crud_views`: provisional tags

These tags are used by stock templates and may also occur in copied templates.

| Library | Exact name | Kind | Classification |
| --- | --- | --- | --- |
| `crud_views` | `cv_actions_menu` | tag | Provisional |
| `crud_views` | `cv_card_action` | tag | Provisional |
| `crud_views` | `cv_context_action` | tag | Provisional |
| `crud_views` | `cv_language_selector` | tag | Provisional |
| `crud_views` | `cv_list_action` | tag | Provisional |
| `crud_views` | `cv_list_action_form` | tag | Provisional |
| `crud_views` | `cv_list_action_group` | tag | Provisional |
| `crud_views` | `cv_render_card_action` | tag | Provisional |
| `crud_views` | `cv_render_context_action` | tag | Provisional |
| `crud_views` | `cv_render_context_button` | tag | Provisional |
| `crud_views` | `cv_render_filter` | tag | Provisional |
| `crud_views` | `cv_render_list_action` | tag | Provisional |
| `crud_views` | `cv_render_menu_item` | tag | Provisional |
| `crud_views` | `cv_user_in_group` | tag | Provisional |

## `crud_views`: stable filter

This is a filter, not an additional core tag.

| Library | Exact name | Kind | Classification |
| --- | --- | --- | --- |
| `crud_views` | `cv_context_has_permission` | filter | Stable |

```django
{% if view|cv_context_has_permission:"update" %}
    ...
{% endif %}
```

The filter checks ancestor and own permissions but does not evaluate action state. A true result
does not mean the action is enabled; see [enforcement points](action_enabled.md#enforcement-points).

## `crud_views_formsets`: internal tag

| Library | Exact name | Kind | Classification |
| --- | --- | --- | --- |
| `crud_views_formsets` | `cv_x_formset` | tag | Internal |

The stock formsets renderer loads `crud_views_formsets` and passes its internal rendering tree to
this tag. Application code should use the documented [formsets API](formsets.md); the rendering
tree and per-formset plumbing remain internal.
