# Reference

Start with [Anatomy of a CRUD page](anatomy.md) to find the setting, template or class key
behind a button, field or other part of the page.

## Core views

- [ListView](list_view.md) — display a list of model instances with tables and filters
- [DetailView](detail_view.md) — display a single model instance with a custom template
- [CreateView](create_view.md) — create new model instances with forms
- [UpdateView](update_view.md) — update existing model instances with forms
- [DeleteView](delete_view.md) — delete model instances with confirmation
- [CustomFormView](custom_form_view.md) — a custom form attached to (or independent of) an existing object
- [Querysets and model managers](querysets.md) — the model's default manager behind every ViewSet queryset, and `get_queryset` overrides on a view or a ViewSet
- [Permissions and access](permissions_and_access.md) — choose a view base and protect links and direct requests
- [Nested ViewSets](nested.md) — parent/child ViewSets with nested URLs and auto-filtered querysets
- [Ancestor authorization](nested.md#ancestor-authorization) — the ancestor permissions every nested request checks: `AncestorPolicy`, `AncestorPermissions` and the `CRUD_VIEWS_ANCESTOR_*` settings

## Object detail

- [ObjectDetailView](object_detail_view.md) — display a single model instance with structured, auto-detected property groups (optional `crud_views_object_detail` app)

## Lists & tables

- [CardListView](card-list-view.md) — display model instances as cards instead of table rows
- [OrderedView](ordered_view.md) — up/down reordering for django-ordered-model instances

## Forms & formsets

- [Formsets](formsets.md) — inline editing of related child objects on create/update views
- [Conditional Field-Groups & Formsets](conditional.md) — toggle a group of fields or a first-level formset on/off

## Actions & navigation

- [ActionView](action_view.md) — run a side-effecting action on an object with success/error messages
- [Bulk actions](bulk_actions.md) — current-page selection on table and card views, submitted to registered action form views
- [Link access](link_access.md) — decide permission and state for a link from caller-supplied objects
- [Context Buttons](context_buttons.md) — context action buttons for navigation within and across viewsets
- [Action menus](action_menus.md) — group actions into dropdown menus and button groups
- [Breadcrumb](breadcrumb.md) — a Bootstrap breadcrumb following the ViewSet hierarchy
- [ViewSet Navigation](navbar.md) — opt-in owner identity and section links across descendant pages
- [Experimental navigation](../experimental/navigation.md) — named dynamic menus and complete entity trees, with reusable HTML/data results
- [Modals](modals.md) — open supported views in a Bootstrap modal instead of a full page
- [Conditionally disabling an action](action_enabled.md) — disable an action a user is otherwise permitted to perform, based on object state
- [Hide or disable inaccessible actions](inaccessible_actions.md) — choose separately for permission and state refusals

## Extensions

- [WorkflowView](workflow_view.md) — execute FSM state-machine transitions with audit history
- [PolymorphicView](polymorphic_view.md) — CRUD views for django-polymorphic models
- [Per-Object Permissions (django-guardian)](guardian.md) — object-level permission checking via django-guardian, including [Guardian parents and ancestor fallback](guardian.md#parent-viewsets)
- [Resources](resources.md) — list/detail/action views over non-ORM, table-shaped data

## Theming & Configuration

- [Base template](templates.md) — control which base template CRUD pages extend
- [Custom themes](theme.md) — replace crud_views' own templates with a theme app
- [Asset registry](assets.md) — register JavaScript/CSS bundles and vendor third-party files
- [Icons](icons.md) — semantic icon names, icon libraries and custom renderers
- [Buttons](buttons.md) — button variants, the class table, logic templates and leaves
- [Settings](settings.md) — all available settings for django-crud-views
- [Manage diagnostics](manage.md) — permission matrices, configuration cards and developer diagnostics
- [Writing a project check](check_ids.md#writing-a-project-check) — find registered views missing your access mixin
