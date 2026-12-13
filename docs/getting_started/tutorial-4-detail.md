# Part 4 — The detail view

Now give each Author a detail page and link the list's UUID column to it.
Use `crud_views_object_detail`, the configuration-driven object-detail app
that ships in the same distribution. Continue in `library-tutorial/`, using
your existing superuser and Author rows.

![Preview: what this part builds](assets/tutorial-4-preview.gif)

## Install

Append the separately marked settings block in the checkpoint below to
`project/settings.py` **once**. It adds `crud_views_object_detail` to
`INSTALLED_APPS`, keeping Django's generated settings and your Part 1 additions.
No extra dependency or migration is needed.

Replace `library/views.py` with the complete checkpoint file. It retains
Part 3's forms and list-only Save/Cancel destinations, and includes the new
imports, linked table and detail view described below.

## Link the list to detail

Once the detail view below is registered, replace Part 2's `UUIDColumn` with
`UUIDLinkDetailColumn`, which renders the same short UUID as a link. Change the
import in `library/views.py` to `from crud_views.lib.table import Table, UUIDLinkDetailColumn`:

<!-- cv-sync: library/views.py -->
```python
class AuthorTable(Table):
    id = UUIDLinkDetailColumn(attrs=Table.ca.ID)
    first_name = tables.Column()
    last_name = tables.Column()
    pseudonym = tables.Column()
```

The column renders a link to the registered detail view. `attrs=Table.ca.ID`
retains the identifier styling. For integer or slug primary keys, use
`LinkDetailColumn` instead.

## The view

Import `ObjectDetailViewPermissionRequired` from `crud_views_object_detail.lib`.
It renders `cv_property_display` — a list of property groups — instead of a
hand-written template:

```python
class AuthorDetailView(BreadcrumbMixin, ObjectDetailViewPermissionRequired):
    cv_viewset = cv_author
    cv_property_display = [
        {
            "title": _("Author"),
            "icon": "fas:user",
            "properties": [
                "id",
                "first_name",
                "last_name",
                "pseudonym",
            ],
        },
    ]
```

Each group in `cv_property_display` renders as a card, with `title` and
`icon` in the card header and `properties` as its rows. Most entries here are
plain field names, resolved straight off the Author instance. This page displays
the UUID, first name, last name and pseudonym already stored on that Author.

This just scratches the surface of what `cv_property_display` can do — see
[ObjectDetailView](../reference/object_detail_view.md) for the full property
DSL (links, badges, custom templates, field-type overrides) and
[Configuration](../reference/object_detail_configuration.md) for path
traversal and fallback rules in detail.

## Try the detail page

Run `uv run python manage.py check`, then start
`uv run python manage.py runserver` if needed. Open
[the Author list](http://127.0.0.1:8000/library/author/) and click Octavia's
short UUID. The link opens `/library/author/<author-uuid>/detail/`, with the
full ID, Octavia, Butler and Junie in the property grid.

The list now also offers a **Detail** row action. Create, Update and Delete
still work; their Save/Cancel destinations remain the Author list. The Detail
page's Update action opens the same populated form.

Next: [Part 5 — Filters & permissions](tutorial-5-filters-permissions.md)

<details>
<summary>Checkpoint: your project after Part 4</summary>

<p>Replace <code>library/views.py</code> with this complete file and append the settings block
once. Keep every other file and the database from Parts 1–3.</p>

<h3><code>library/views.py</code></h3>

<!-- cv-tutorial: part-4 library/views.py -->
```python
import django_tables2 as tables
from crispy_forms.layout import Row
from django.utils.translation import gettext_lazy as _

from crud_views.lib.crispy import Column4, CrispyDeleteForm, CrispyModelForm, CrispyViewMixin
from crud_views.lib.table import Table, UUIDLinkDetailColumn
from crud_views.lib.views import (
    CreateViewPermissionRequired,
    DeleteViewPermissionRequired,
    ListViewPermissionRequired,
    ListViewTableMixin,
    MessageMixin,
    UpdateViewPermissionRequired,
)
from crud_views.lib.viewset import ViewSet
from crud_views_object_detail.lib import ObjectDetailViewPermissionRequired
from library.models import Author
from project.views import BreadcrumbMixin


cv_author = ViewSet(model=Author, name="author", icon_header="fa-regular fa-user")


class AuthorForm(CrispyModelForm):
    class Meta:
        model = Author
        fields = ["first_name", "last_name", "pseudonym"]

    def get_layout_fields(self):
        return Row(Column4("first_name"), Column4("last_name"), Column4("pseudonym"))


class AuthorTable(Table):
    id = UUIDLinkDetailColumn(attrs=Table.ca.ID)
    first_name = tables.Column()
    last_name = tables.Column()
    pseudonym = tables.Column()


class AuthorListView(BreadcrumbMixin, ListViewTableMixin, ListViewPermissionRequired):
    cv_viewset = cv_author
    table_class = AuthorTable


class AuthorDetailView(BreadcrumbMixin, ObjectDetailViewPermissionRequired):
    cv_viewset = cv_author
    cv_property_display = [
        {
            "title": _("Author"),
            "icon": "fas:user",
            "properties": ["id", "first_name", "last_name", "pseudonym"],
        },
    ]


class AuthorCreateView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, CreateViewPermissionRequired):
    cv_viewset = cv_author
    form_class = AuthorForm
    cv_message_template_code = _("Created author “{{ object }}”")
    cv_success_keys = ["list"]
    cv_cancel_keys = ["list"]


class AuthorUpdateView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, UpdateViewPermissionRequired):
    cv_viewset = cv_author
    form_class = AuthorForm
    cv_message_template_code = _("Updated author “{{ object }}”")
    cv_success_keys = ["list"]
    cv_cancel_keys = ["list"]


class AuthorDeleteView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, DeleteViewPermissionRequired):
    cv_viewset = cv_author
    form_class = CrispyDeleteForm
    cv_message_template_code = _("Deleted author “{{ object }}”")
    cv_success_keys = ["list"]
    cv_cancel_keys = ["list"]
```

<h3>Append to <code>project/settings.py</code> once</h3>

<!-- cv-tutorial-settings: part-4 -->
```python
INSTALLED_APPS += ["crud_views_object_detail"]
```

</details>
