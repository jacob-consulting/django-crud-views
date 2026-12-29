# Django CRUD Views

[![Tests](https://github.com/jacob-consulting/django-crud-views/actions/workflows/tests.yml/badge.svg)](https://github.com/jacob-consulting/django-crud-views/actions/workflows/tests.yml)
[![Lint](https://github.com/jacob-consulting/django-crud-views/actions/workflows/lint.yml/badge.svg)](https://github.com/jacob-consulting/django-crud-views/actions/workflows/lint.yml)
[![Coverage](https://codecov.io/gh/jacob-consulting/django-crud-views/branch/main/graph/badge.svg)](https://codecov.io/gh/jacob-consulting/django-crud-views)
[![PyPI](https://img.shields.io/pypi/v/django-crud-views)](https://pypi.org/project/django-crud-views/)
[![License](https://img.shields.io/pypi/l/django-crud-views)](https://github.com/jacob-consulting/django-crud-views/blob/main/LICENSE)
[![Docs](https://readthedocs.org/projects/django-crud-views/badge/?version=latest)](https://django-crud-views.readthedocs.io/en/latest/)
[![Quality Gate](https://sonarcloud.io/api/project_badges/measure?project=jacob-consulting_django-crud-views&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=jacob-consulting_django-crud-views)
[![Security](https://sonarcloud.io/api/project_badges/measure?project=jacob-consulting_django-crud-views&metric=security_rating)](https://sonarcloud.io/summary/new_code?id=jacob-consulting_django-crud-views)
[![Reliability](https://sonarcloud.io/api/project_badges/measure?project=jacob-consulting_django-crud-views&metric=reliability_rating)](https://sonarcloud.io/summary/new_code?id=jacob-consulting_django-crud-views)
[![Maintainability](https://sonarcloud.io/api/project_badges/measure?project=jacob-consulting_django-crud-views&metric=sqale_rating)](https://sonarcloud.io/summary/new_code?id=jacob-consulting_django-crud-views)

![From model to working pages: list, filter, create and update an author with django-crud-views](https://raw.githubusercontent.com/jacob-consulting/django-crud-views/main/docs/getting_started/assets/readme-demo.gif)

**See it live in three themes**

| [![Bootstrap 5: the Books list of the Library example in the default demo](https://raw.githubusercontent.com/jacob-consulting/django-crud-views/main/docs/getting_started/assets/demo-bootstrap5-book-list.png)](https://django-crud-views-demo.onrender.com/) | [![CoreUI: the Acme Roasters orders overview](https://raw.githubusercontent.com/jacob-consulting/django-crud-views/main/docs/assets/theming/coreui-orders-overview.png)](https://django-crud-views-coreui-demo.onrender.com/) | [![Tabler: the Acme Roasters orders overview](https://raw.githubusercontent.com/jacob-consulting/django-crud-views/main/docs/assets/theming/tabler-orders-overview.png)](https://django-crud-views-tabler-demo.onrender.com/) |
|:---:|:---:|:---:|
| **Bootstrap 5** — Feature tour | **CoreUI** — Acme Roasters | **Tabler** — Acme Roasters |

Each picture opens a live demo. The demos run on free hosting, so the first request can take a minute.
Sign-in details are on the [Live demos](https://django-crud-views.readthedocs.io/en/latest/getting_started/demo/) page.

**Stop hand-writing the same list, detail, create, update and delete views for every model.**
Define your model, register a `ViewSet`, and Django CRUD Views generates the pages, wires up
every URL, and cross-links the views — using *your* templates and *your* permissions, right
inside your own app.

## This is all you write

```python
# app/views.py
import django_tables2 as tables

from crud_views.lib.viewset import ViewSet
from crud_views.lib.table import Table
from crud_views.lib.views import (
    ListViewTableMixin,
    ListViewPermissionRequired,
    CreateViewPermissionRequired,
    UpdateViewPermissionRequired,
    DeleteViewPermissionRequired,
)
from crud_views_object_detail.lib import ObjectDetailViewPermissionRequired
from .models import Author

cv_author = ViewSet(model=Author, name="author")


class AuthorTable(Table):
    first_name = tables.Column()
    last_name = tables.Column()


class AuthorList(ListViewTableMixin, ListViewPermissionRequired):
    cv_viewset = cv_author
    table_class = AuthorTable


class AuthorDetail(ObjectDetailViewPermissionRequired):
    cv_viewset = cv_author
    cv_property_display = [{"title": "Author", "properties": ["first_name", "last_name"]}]


class AuthorCreate(CreateViewPermissionRequired):
    cv_viewset = cv_author
    fields = ["first_name", "last_name"]


class AuthorUpdate(UpdateViewPermissionRequired):
    cv_viewset = cv_author
    fields = ["first_name", "last_name"]


class AuthorDelete(DeleteViewPermissionRequired):
    cv_viewset = cv_author
```

`ObjectDetailViewPermissionRequired` is provided by the `crud_views_object_detail` app; add it to
`INSTALLED_APPS` alongside `crud_views`.

```python
# app/urls.py
urlpatterns = cv_author.urlpatterns
```

You get list, detail, create, update and delete pages, every URL wired up, the views
cross-linked, and access gated by Django's permission system.

See [AI assistants](https://django-crud-views.readthedocs.io/en/latest/ai/) for the Claude Code skill and ready-made prompts for Claude and ChatGPT.

## Why developers use it

- **Skip the CRUD boilerplate** — one ViewSet replaces a pile of near-identical class-based views and `urls.py` entries.
- **Views that know their siblings** — automatic cross-linking that respects Django's permission system; no hand-written `reverse()` wiring.
- **Your app, your control** — your templates, URLs and permissions; built on Django's generic class-based views, not locked inside `/admin`.
- **Batteries included** — sortable, filterable, paginated tables
  ([django-tables2](https://django-tables2.readthedocs.io/en/latest/),
  [django-filter](https://django-filter.readthedocs.io/en/stable/)) or [card lists](https://django-crud-views.readthedocs.io/en/latest/reference/card-list-view/),
  crispy forms ([django-crispy-forms](https://django-crispy-forms.readthedocs.io/en/latest/)) and formsets,
  [modals](https://django-crud-views.readthedocs.io/en/latest/reference/modals/), [bulk actions](https://django-crud-views.readthedocs.io/en/latest/reference/bulk_actions/),
  [action menus](https://django-crud-views.readthedocs.io/en/latest/reference/action_menus/), breadcrumbs and [object navigation](https://django-crud-views.readthedocs.io/en/latest/reference/navbar/),
  and nested parent/child URLs.
- **Grows with your app** — optional extensions for [rich detail pages](https://django-crud-views.readthedocs.io/en/latest/reference/object_detail_view/),
  workflows ([django-fsm-2](https://github.com/django-commons/django-fsm-2)), polymorphic models
  ([django-polymorphic](https://django-polymorphic.readthedocs.io/en/stable/)),
  per-object permissions ([django-guardian](https://django-guardian.readthedocs.io/)),
  ordering ([django-ordered-model](https://github.com/django-ordered-model/django-ordered-model))
  and [non-ORM resources](https://django-crud-views.readthedocs.io/en/latest/reference/resources/).
- **Pluggable themes** — `bootstrap5` ships as the default; the
  [CoreUI](https://github.com/jacob-consulting/django-crud-views-coreui)
  ([demo](https://django-crud-views-coreui-demo.onrender.com/)) and
  [Tabler](https://github.com/jacob-consulting/django-crud-views-tabler)
  ([demo](https://django-crud-views-tabler-demo.onrender.com/)) themes show what a full theme looks like, or
  [bring your own](https://django-crud-views.readthedocs.io/en/latest/reference/theme/).
- **Fails early** — Django system checks validate your configuration at startup.

## Install

```bash
pip install django-crud-views
```

Optional feature extras:

- `django-crud-views[workflow]` — state-machine workflows.
- `django-crud-views[polymorphic]` — polymorphic models and forms.
- `django-crud-views[ordered]` — up/down ordering.
- `django-crud-views[guardian]` — per-object permissions.
- `django-crud-views[all]` — all four feature extras.

The `dev`, `test` and `examples` extras supply development, test and example dependencies respectively.

The distribution contains six Django apps. Add the entries for the features you use to `INSTALLED_APPS`:

| App | Dependency extra | `INSTALLED_APPS` entry |
| --- | --- | --- |
| `crud_views` | None | `"crud_views"` |
| `crud_views_object_detail` | None | `"crud_views_object_detail"` |
| `crud_views_workflow` | `workflow` | `"crud_views_workflow"` |
| `crud_views_polymorphic` | `polymorphic` | `"crud_views_polymorphic"` |
| `crud_views_guardian` | `guardian` | `"crud_views_guardian"` |
| `crud_views_experimental` | None; explicit opt-in | `"crud_views_experimental"` |

Ordering is a dependency extra, not a seventh package app. Extension guides describe any third-party app setup.

Supported versions: **Python 3.12–3.15**, **Django 5.2, 6.0 and 6.1**. Django 4.2 is supported only on
Python 3.12–3.13.

For the headline example above, you also need:

- An existing Django project and an `Author` model with `first_name` and `last_name`, applied migrations,
  and users granted the model's view/add/change/delete permissions for the pages they use.
- Django's standard authentication, session, messages and static-file setup, including the corresponding
  apps, middleware and template context processors.
- `"crispy_forms"`, `"crispy_bootstrap5"`, `"django_tables2"`, `"crud_views"` and `"crud_views_object_detail"`
  in `INSTALLED_APPS`, alongside your own app.
- `CRISPY_TEMPLATE_PACK = "bootstrap5"` and `CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"`.
- `CRUD_VIEWS_EXTENDS` pointing to an existing base template with a `cv_content` block. Load `crud_views`
  tags and include `{% cv_css %}`, `{% cv_config %}`, `{% cv_js %}` and `{% cv_messages %}`, plus Bootstrap's
  own CSS and JavaScript. See the [base-template reference](https://django-crud-views.readthedocs.io/en/latest/reference/templates/)
  for tag placement and template configuration.

Experimental navigation ships in this same distribution with no extra dependencies. Enable it explicitly by
adding `"crud_views_experimental"` alongside `"crud_views"` in `INSTALLED_APPS`, then import from
`crud_views_experimental.navigation`. The [Experimental guide](https://django-crud-views.readthedocs.io/en/latest/experimental/navigation/) covers setup,
templates and assets. Existing experimental consumers must follow the
[direct path migration](https://django-crud-views.readthedocs.io/en/latest/migrating-1.0/#experimental-navigation-app-move); the API remains opt-in and experimental.

**Try it online:** the [live demo](https://django-crud-views-demo.onrender.com/) runs the example project; data resets daily.
The current seed provides `alice` / `alice`, `bob` / `bob`, and `developer/developer` for read access and developer
diagnostics without write permissions. See the [demo account guide](https://django-crud-views.readthedocs.io/en/latest/getting_started/demo/) for the roles and
deployment caveat; this describes the seed contract, not confirmation of a hosted upgrade.

## Run the example project

The repository ships a runnable example project — the tutorial's library app plus one app
per feature. All you need is Python 3.12+:

```bash
git clone https://github.com/jacob-consulting/django-crud-views.git
cd django-crud-views
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[all,examples]"
cd examples/bootstrap5
python manage.py migrate
python manage.py seed
python manage.py runserver
```

Browse <http://127.0.0.1:8000/> and log in with `alice` / `alice` for the tutorial, `bob` / `bob` for the existing
restricted scenarios, or `developer/developer` for read access and developer diagnostics without write permissions.
The [demo account guide](https://django-crud-views.readthedocs.io/en/latest/getting_started/demo/) explains seeded reads and diagnostic access.
These instructions are CI-tested on Linux, macOS and Windows.

If you use [uv](https://docs.astral.sh/uv/) and [task](https://taskfile.dev/), the shortcut
is `task dev && task run` from the repository root.

## What it does not do

- **Generate a UI from model registration** — unlike Django's admin, you declare each view, table and form.
  That is the point: they live in your app, under your control.
- **Own your site layout** — pages render inside your base template, and site-wide navigation stays yours
  (an opt-in [experimental navigation](https://django-crud-views.readthedocs.io/en/latest/experimental/navigation/) helper exists).
- **Serve an API or a single-page app** — it renders server-side HTML; pair it with Django REST framework
  if you need an API.

## Documentation

Full tutorial and reference: <https://django-crud-views.readthedocs.io/en/latest/>

## Current version
Current version: 1.0.0rc1
