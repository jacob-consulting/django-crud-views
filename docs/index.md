# Django CRUD Views

**Stop hand-writing the same list, detail, create, update and delete views for every
model.** Define your model, register a `ViewSet`, and Django CRUD Views generates the
pages, wires up every URL, and cross-links the views — using *your* templates and *your*
permissions, right inside your own app.

![From model to working pages: list, filter, create and update an author with django-crud-views](getting_started/assets/readme-demo.gif)

**See it live in three themes**

| [![Bootstrap 5: the Books list of the Library example in the default demo](getting_started/assets/demo-bootstrap5-book-list.png)](https://django-crud-views-demo.onrender.com/) | [![CoreUI: the Acme Roasters orders overview](assets/theming/coreui-orders-overview.png)](https://django-crud-views-coreui-demo.onrender.com/) | [![Tabler: the Acme Roasters orders overview](assets/theming/tabler-orders-overview.png)](https://django-crud-views-tabler-demo.onrender.com/) |
|:---:|:---:|:---:|
| **Bootstrap 5** — Feature tour | **CoreUI** — Acme Roasters | **Tabler** — Acme Roasters |

Each picture opens a live demo. The demos run on free hosting, so the first request can take a minute.
Sign-in details are on the [Live demos](getting_started/demo.md) page.

**Try it live:** the [public demo](https://django-crud-views-demo.onrender.com/) runs the example project —
the current seed offers `alice` / `alice`, `bob` / `bob`, and `developer/developer` for read access and developer
diagnostics without write permissions. See [the full demo account guide](getting_started/demo.md), including the
hosted-version caveat.

## This is all you write

A ViewSet is the container for all sibling views of one model:

<!-- cv-sync: library/views.py -->
```python
cv_author = ViewSet(model=Author, name="author", icon_header="fa-regular fa-user")
```

One class per page — here the list view with a sortable table and filter form:

<!-- cv-sync: library/views.py -->
```python
class AuthorListView(BreadcrumbMixin, ListViewTableMixin, ListViewTableFilterMixin, ListViewPermissionRequired):
    cv_viewset = cv_author
    table_class = AuthorTable
    filterset_class = AuthorFilter
    formhelper_class = AuthorFilterFormHelper
```

And one line of URL wiring:

<!-- cv-sync: library/urls.py -->
```python
urlpatterns = cv_author.urlpatterns + cv_book.urlpatterns + cv_contract.urlpatterns
```

That's the real, runnable code of the [tutorial](getting_started/index.md) — a CI check
keeps this page and the tutorial in sync with the example project.

See [AI assistants](ai.md) for the Claude Code skill and ready-made prompts for Claude and ChatGPT.

## Why developers use it

- **Skip the CRUD boilerplate** — one ViewSet replaces a pile of near-identical
  class-based views and `urls.py` entries.
- **Views that know their siblings** — automatic cross-linking that respects Django's
  permission system; no hand-written `reverse()` wiring.
- **Your app, your control** — your templates, URLs and permissions; built on Django's
  generic class-based views, not locked inside `/admin`.
- **Batteries included** — sortable, filterable, paginated tables
  ([django-tables2](https://django-tables2.readthedocs.io/en/latest/),
  [django-filter](https://django-filter.readthedocs.io/en/stable/)) or [card lists](reference/card-list-view.md),
  crispy forms ([django-crispy-forms](https://django-crispy-forms.readthedocs.io/en/latest/)) and formsets,
  [modals](reference/modals.md), [bulk actions](reference/bulk_actions.md),
  [action menus](reference/action_menus.md), breadcrumbs and [object navigation](reference/navbar.md),
  and nested parent/child URLs.
- **Grows with your app** — optional extensions for [rich detail pages](reference/object_detail_view.md),
  workflows ([django-fsm-2](https://github.com/django-commons/django-fsm-2)), polymorphic models
  ([django-polymorphic](https://django-polymorphic.readthedocs.io/en/stable/)),
  per-object permissions ([django-guardian](https://django-guardian.readthedocs.io/)),
  ordering ([django-ordered-model](https://github.com/django-ordered-model/django-ordered-model))
  and [non-ORM resources](reference/resources.md).
- **Pluggable themes** — `bootstrap5` ships as the default; the
  [CoreUI](https://github.com/jacob-consulting/django-crud-views-coreui)
  ([demo](https://django-crud-views-coreui-demo.onrender.com/)) and
  [Tabler](https://github.com/jacob-consulting/django-crud-views-tabler)
  ([demo](https://django-crud-views-tabler-demo.onrender.com/)) themes show what a full theme looks like, or
  [bring your own](reference/theme.md).
- **Fails early** — Django system checks validate your configuration at startup.

## API stability

From 1.0.0 on, django-crud-views follows [semantic versioning](https://semver.org) with a
[documented public API surface](development/stability.md): breaking changes to the public
API only happen in major releases, and deprecations are announced ahead of removal.

## What it does not do

- **Generate a UI from model registration** — unlike Django's admin, you declare each view, table and form.
  That is the point: they live in your app, under your control.
- **Own your site layout** — pages render inside your base template, and site-wide navigation stays yours
  (an opt-in [experimental navigation](experimental/navigation.md) helper exists).
- **Serve an API or a single-page app** — it renders server-side HTML; pair it with Django REST framework
  if you need an API.

# Version

Current version: 1.0.0rc1
