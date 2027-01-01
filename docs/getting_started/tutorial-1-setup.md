# Part 1 — Setup & first ViewSet

Build a new Django project with an Author list today, then add forms, detail,
filtering, permissions and Books in Parts 2–6. The finished
[Library example](https://django-crud-views-demo.onrender.com/library/author/)
shows where we're heading; you do not need its source or seed command to follow along.

![Preview: what this part builds](assets/tutorial-1-preview.gif)

> **Prerequisites:** basic Django knowledge and [uv](https://docs.astral.sh/uv/getting-started/installation/).
> This tutorial targets the release containing the documented APIs. For an unreleased checkout,
> use a distribution built from that checkout; an older published package may not contain them.

## Install

Check that uv is installed (use the installation link above if it is missing):

```bash
uv --version
```

From the directory where you keep projects, create a managed uv project:

```bash
uv init --bare --no-package --python 3.13 library-tutorial
cd library-tutorial
uv add django-crud-views
uv run django-admin startproject project .
uv run python manage.py startapp library
mkdir -p templates/project
```

Run every subsequent command from `library-tutorial/`, beside `manage.py`.
uv records the dependency in `pyproject.toml` and runs commands in this project's
environment. The core dependency includes django-tables2, django-filter,
django-crispy-forms and crispy-bootstrap5. Part 6 adds the `ordered` extra.

## Settings

Keep the generated `project/settings.py`, including Django's auth, session and
CSRF middleware. **Append the settings additions in the checkpoint below once**;
do not replace the generated file. They register `library` and the rendering
apps, point Django at `templates/`, select the Bootstrap 5 crispy pack and the
crud_views Bootstrap 5 table template, and set `LOGIN_URL = "admin:login"`.

`CRUD_VIEWS_EXTENDS = "project/crud_views.html"` selects your CRUD layout.
Copy both complete templates from the checkpoint into
`templates/project/base.html` and `templates/project/crud_views.html`.
These are the [base template recipes](../reference/templates.md#what-to-put-in-it):
the site base loads Bootstrap, icons and package assets, while the layout
supplies `cv_content` for the actual list or form. Keeping that block avoids
`crud_views.W111` and empty pages. The `{% cv_messages %}` tag displays
[flash messages](../reference/messages.md) emitted by the views added later.

In [Anatomy of a CRUD page](../reference/anatomy.md), find the `cv_context` toolbar beside
the Orders heading and the `cv_content` table below it. Your first Author list is simpler.
As you register sibling views, users with permission can see actions such as Create and Update.
The Library layout calls `{% cv_navbar %}`, but its views have no ViewSet navbar configured,
so you won’t see the customer name or section links.

## The model

Replace `library/models.py` with the complete version in the checkpoint.
It imports `uuid`, `models` and `gettext_lazy as _`, then declares this model:

<!-- cv-sync: library/models.py -->
```python
class Author(models.Model):
    id = models.UUIDField(_("ID"), primary_key=True, default=uuid.uuid4, editable=False)
    first_name = models.CharField(_("first name"), max_length=100)
    last_name = models.CharField(_("last name"), max_length=100)
    pseudonym = models.CharField(_("pseudonym"), max_length=100, blank=True)
    created_dt = models.DateTimeField(_("created"), auto_now_add=True)
    modified_dt = models.DateTimeField(_("modified"), auto_now=True)

    class Meta:
        ordering = ["last_name", "first_name"]
        verbose_name = _("author")
        verbose_name_plural = _("authors")

    def __str__(self):
        return f"{self.first_name} {self.last_name}"
```

This is a plain Django model. Its UUID primary key determines the ViewSet's URL
converter. The translated verbose names supply labels throughout the UI; see
[Internationalization](../development/i18n.md).

## The ViewSet

Replace `library/views.py` with the complete checkpoint file. Its imports and
stock list are included there. The shared registry is:

<!-- cv-sync: library/views.py -->
```python
cv_author = ViewSet(model=Author, name="author", icon_header="fa-regular fa-user")
```

A ViewSet connects one model's views so that they can link to registered siblings.
The `name` supplies its URL prefix; `icon_header` sets its heading icon.
This example preserves the finished app's raw Font Awesome class; the preferred
`prefix:name` form, such as `far:user`, is described in [Icons](../reference/icons.md).

## First view + urls

The checkpoint's `AuthorListView` inherits `ListViewPermissionRequired`.
It displays a simple object list now; Part 2 adds a table. Its only configuration
is `cv_viewset = cv_author`, so it has no dependency on later views or tables.

Create `project/views.py` with the complete checkpoint contents. The home is a
plain `TemplateView`, and the project adopts breadcrumbs through this small mixin:

<!-- cv-sync: project/views.py -->
```python
class BreadcrumbMixin(CrudViewBreadcrumbMixin):
    """Project-wide breadcrumb adoption point: every example view inherits this first."""
```

The Author view inherits this first. [Part 6](tutorial-6-books.md#breadcrumbs)
explains how to extend the trail.

Copy the checkpoint's `library/urls.py` and replace `project/urls.py`.
They include the Author ViewSet under `/library/`, Django admin under
`/admin/` and the home view at `/`. Also create
`templates/project/home.html`, a small home page linking to the Author list
and login.

## What you'll get

After copying the files and appending settings, check the project and create its
database:

```bash
uv run python manage.py check
uv run python manage.py makemigrations library
uv run python manage.py migrate
uv run python manage.py createsuperuser
```

The check should report no issues, including no `crud_views.W111`.
Use your own username and password for the superuser. Add a visible Author by
opening `uv run python manage.py shell` and pasting:

```python
from library.models import Author

Author.objects.get_or_create(first_name="Ursula", last_name="Le Guin")
```

Exit the shell, then start the server:

```bash
uv run python manage.py runserver
```

Visit [the home page](http://127.0.0.1:8000/) and follow **Browse authors**.
An anonymous visitor is redirected to admin login. Sign in with the superuser at
[admin login with the list destination](http://127.0.0.1:8000/admin/login/?next=/library/author/);
you should see **Ursula Le Guin** at `/library/author/`.
Part 5 replaces this all-permissions account with an explicit permission exercise.

Next: [Part 2 — The list view](tutorial-2-list.md).

<details>
<summary>Checkpoint: your project after Part 1</summary>

<p>Every file below is a <strong>complete replacement</strong> at the shown path, relative to
<code>library-tutorial/</code>. Keep the generated scaffold files that are not listed,
including <code>manage.py</code>, <code>library/apps.py</code> and <code>project/settings.py</code>.
Later checkpoints replace only the files they list; all other files and your
database remain. Settings additions are separate and are appended once per part.</p>

<h3><code>library/models.py</code></h3>

<!-- cv-tutorial: part-1 library/models.py -->
```python
import uuid

from django.db import models
from django.utils.translation import gettext_lazy as _


class Author(models.Model):
    id = models.UUIDField(_("ID"), primary_key=True, default=uuid.uuid4, editable=False)
    first_name = models.CharField(_("first name"), max_length=100)
    last_name = models.CharField(_("last name"), max_length=100)
    pseudonym = models.CharField(_("pseudonym"), max_length=100, blank=True)
    created_dt = models.DateTimeField(_("created"), auto_now_add=True)
    modified_dt = models.DateTimeField(_("modified"), auto_now=True)

    class Meta:
        ordering = ["last_name", "first_name"]
        verbose_name = _("author")
        verbose_name_plural = _("authors")

    def __str__(self):
        return f"{self.first_name} {self.last_name}"
```

<h3><code>library/views.py</code></h3>

<!-- cv-tutorial: part-1 library/views.py -->
```python
from crud_views.lib.views import ListViewPermissionRequired
from crud_views.lib.viewset import ViewSet
from library.models import Author
from project.views import BreadcrumbMixin


cv_author = ViewSet(model=Author, name="author", icon_header="fa-regular fa-user")


class AuthorListView(BreadcrumbMixin, ListViewPermissionRequired):
    cv_viewset = cv_author
```

<h3><code>library/urls.py</code></h3>

<!-- cv-tutorial: part-1 library/urls.py -->
```python
from library.views import cv_author

urlpatterns = cv_author.urlpatterns
```

<h3><code>project/views.py</code></h3>

<!-- cv-tutorial: part-1 project/views.py -->
```python
from django.views import generic

from crud_views.lib.breadcrumb import CrudViewBreadcrumbMixin


class BreadcrumbMixin(CrudViewBreadcrumbMixin):
    """Project-wide breadcrumb adoption point: every example view inherits this first."""


class HomeView(generic.TemplateView):
    template_name = "project/home.html"
```

<h3><code>project/urls.py</code></h3>

<!-- cv-tutorial: part-1 project/urls.py -->
```python
from django.contrib import admin
from django.urls import include, path

from project.views import HomeView

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("admin/", admin.site.urls),
    path("library/", include("library.urls")),
]
```

<h3><code>templates/project/base.html</code></h3>

<!-- cv-tutorial: part-1 templates/project/base.html -->
```django
{% load crud_views %}
{% load i18n %}
<!DOCTYPE html>
{% get_current_language as LANGUAGE_CODE %}
<html lang="{{ LANGUAGE_CODE }}">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{% block title %}My site{% endblock title %}</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css"
          integrity="sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH"
          crossorigin="anonymous">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.7.2/css/all.min.css"
          integrity="sha512-Evv84Mr4kqVGRNSgIGL/F/aIDqQb7xQ2vcrdIwxfjThSH8CSR7PBEakCr51Ck+w+/U6swU2Im1vVX0SVk9ABhg=="
          crossorigin="anonymous" referrerpolicy="no-referrer">
    {% cv_css %}
</head>
<body>
    <main class="container py-3">
        {% cv_messages %}
        {% block content %}{% endblock content %}
    </main>
    {% cv_config %}
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"
            integrity="sha384-YvpcrYf0tY3lHB60NNkmXc5s9fDVZLESaAA55NDzOxhy9GkcIdslK1eN7N6jIeHz"
            crossorigin="anonymous"></script>
    {% cv_js %}
</body>
</html>
```

<h3><code>templates/project/crud_views.html</code></h3>

<!-- cv-tutorial: part-1 templates/project/crud_views.html -->
```django
{% extends "project/base.html" %}
{% load crud_views %}

{% block content %}
    {% block cv_breadcrumb %}{% cv_breadcrumb %}{% endblock cv_breadcrumb %}
    {% block cv_navbar %}{% cv_navbar %}{% endblock cv_navbar %}
    <div class="card">
        <div class="card-header">
            <div class="d-flex justify-content-between align-items-center mb-2">
                {% cv_heading_icon view.cv_get_header_icon location="page" as title_icon %}
                {% cv_heading "header" level=1 size=3 class="mb-0" icon_class=title_icon.host_class %}
                    {{ title_icon.inline_html }}
                    {% block cv_header %}{% cv_header %}{% endblock cv_header %}
                {% endcv_heading %}
                {% block cv_context %}{% cv_context_actions object %}{% endblock cv_context %}
            </div>
            {% block cv_paragraph %}{% cv_paragraph %}{% endblock cv_paragraph %}
        </div>
        <div class="card-body">
            {% block cv_filter %}{% endblock cv_filter %}
            {% block cv_content %}{% endblock cv_content %}
        </div>
    </div>
{% endblock content %}
```

<h3><code>templates/project/home.html</code></h3>

<!-- cv-tutorial: part-1 templates/project/home.html -->
```django
{% extends "project/base.html" %}

{% block title %}Library tutorial{% endblock title %}

{% block content %}
    <h1>Library tutorial</h1>
    <p><a href="/library/author/">Browse authors</a></p>
    <p><a href="/admin/login/?next=/library/author/">Sign in</a></p>
{% endblock content %}
```

<h3>Append to <code>project/settings.py</code> once</h3>

<!-- cv-tutorial-settings: part-1 -->
```python
INSTALLED_APPS += [
    "django.contrib.humanize",
    "crispy_forms",
    "crispy_bootstrap5",
    "django_tables2",
    "crud_views.apps.CrudViewsConfig",
    "library",
]
TEMPLATES[0]["DIRS"] = [BASE_DIR / "templates"]
CRISPY_TEMPLATE_PACK = "bootstrap5"
CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
DJANGO_TABLES2_TEMPLATE = "crud_views/table/bootstrap5.html"
CRUD_VIEWS_EXTENDS = "project/crud_views.html"
LOGIN_URL = "admin:login"
```

</details>
