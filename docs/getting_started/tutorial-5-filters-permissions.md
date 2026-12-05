# Part 5 — Filters & permissions

With list, forms, and detail in place, let's finish the list view: add search
filters above the table, then look at how crud_views enforces permissions
throughout the views we've already built.

Continue in `library-tutorial/`. Replace `library/views.py` with the complete
checkpoint below, retaining the other Part 4 files. No settings change or
migration is needed. The additions to its imports are:

```python
import django_filters
from crispy_forms.layout import Layout, Row

from crud_views.lib.crispy import Column4
from crud_views.lib.views import ListViewFilterFormHelper, ListViewTableFilterMixin
```

## The filter

`AuthorFilter` is a plain django-filter `FilterSet` — nothing crud_views-specific:

<!-- cv-sync: library/views.py -->
```python
class AuthorFilter(django_filters.FilterSet):
    first_name = django_filters.CharFilter(lookup_expr="icontains")
    last_name = django_filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model = Author
        fields = ["first_name", "last_name"]
```

Both fields do a case-insensitive substring match. `AuthorFilterFormHelper`
lays the filter form out with crispy, the same way `AuthorForm` does for the
create/update form:

<!-- cv-sync: library/views.py -->
```python
class AuthorFilterFormHelper(ListViewFilterFormHelper):
    layout = Layout(Row(Column4("first_name"), Column4("last_name")))
```

`ListViewFilterFormHelper` is a crispy `FormHelper` subclass tuned for filter
forms. Declare only the fields in `layout`, the same way you would on a
`CrispyModelForm`: the helper appends the Apply and Reset buttons after them.
To replace or remove those buttons, override its `get_form_actions()` hook, see
[Custom filter helpers](../reference/list_view.md#custom-filter-helpers).

## The final list view

Wiring the filter and its helper into `AuthorListView` gives us the final
version of the view we started in [Part 2](tutorial-2-list.md):

<!-- cv-sync: library/views.py -->
```python
class AuthorListView(BreadcrumbMixin, ListViewTableMixin, ListViewTableFilterMixin, ListViewPermissionRequired):
    cv_viewset = cv_author
    table_class = AuthorTable
    filterset_class = AuthorFilter
    formhelper_class = AuthorFilterFormHelper
```

`ListViewTableFilterMixin` renders `filterset_class` as a form above the
table and applies it to the queryset; `formhelper_class` is the crispy
helper that lays that form out. `BreadcrumbMixin` remains the project adoption
point introduced in Part 1.

## Try filtering

Run `uv run python manage.py check`, then `uv run python manage.py runserver`
if it is not already running. Ursula Le Guin and Octavia Butler from earlier
parts provide matching and excluded rows. If you removed either, open
`uv run python manage.py shell` and restore them:

```python
from library.models import Author

Author.objects.get_or_create(first_name="Ursula", last_name="Le Guin")
Author.objects.get_or_create(first_name="Octavia", last_name="Butler", defaults={"pseudonym": "Junie"})
exit()
```

Open [the Author list](http://127.0.0.1:8000/library/author/), expand the filter,
enter `Guin` in **Last name**, and apply it. Ursula remains; Octavia disappears.
Reset the filter to see both again.

![Author list view with filters](assets/tutorial-author-list.png)

## Permissions in practice

Each `*PermissionRequired` view checks a Django model permission. Controls
for unavailable destinations are hidden; direct requests still enforce the
same permission.

| Page/action | Required permission |
| --- | --- |
| List and detail | `library.view_author` |
| Create | `library.add_author` |
| Update | `library.change_author` |
| Delete | `library.delete_author` |

### Sign in with view permission only

In another terminal in `library-tutorial/`, start
`uv run python manage.py shell` and paste:

```python
from getpass import getpass
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission

reader = get_user_model().objects.create_user(
    username="reader",
    password=getpass("Choose a password for reader: "),
    is_active=True,
    is_staff=True,
    is_superuser=False,
)
reader.user_permissions.set([Permission.objects.get(content_type__app_label="library", codename="view_author")])
exit()
```

Choose your own password when prompted. The user manager hashes it. Staff
status admits this active account through Django's admin login; it does not
grant model permissions. A superuser would bypass this exercise.

Log out of the Part 1 superuser using the admin's **Log out** control, or
open a private browser window. Sign in as `reader` at
[admin login with the Author list destination](http://127.0.0.1:8000/admin/login/?next=/library/author/).
The list and detail pages work, but **Create** is absent. Visit
[the Create URL directly](http://127.0.0.1:8000/library/author/create/):
the response is **403 Forbidden**.

### Add Create permission

Open a new `uv run python manage.py shell` session:

```python
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission

reader = get_user_model().objects.get(username="reader")
reader.user_permissions.add(Permission.objects.get(content_type__app_label="library", codename="add_author"))
exit()
```

Reload the Author list to make a fresh request: **Create** now appears.
Follow it, or visit the direct Create URL again; the form returns **200**.
Django caches permissions on a user instance. Fresh browser requests use a
fresh instance; if checking `has_perm()` in the same shell after changing
grants, re-fetch the user from the database first.

### Finish with Author CRUD access

For the next part, give the same account all four Author permissions.
Open `uv run python manage.py shell`:

```python
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission

reader = get_user_model().objects.get(username="reader")
reader.user_permissions.add(
    *Permission.objects.filter(
        content_type__app_label="library",
        codename__in=["view_author", "add_author", "change_author", "delete_author"],
    )
)
exit()
```

Reload the list to see Update and Delete too. The table above explains their
independent grants; keep using `reader` for Part 6.

!!! note "Nested ViewSets check their ancestors too"
    The tutorial's ViewSets are all top-level. When a ViewSet is nested under a parent — say a Book ViewSet under
    a Publisher ViewSet — every request also checks the Publisher first, in addition to the Book permission:
    Book reads (list, detail) need Publisher `view`, and Book editors (create, update, delete) need
    Publisher `change`. The [executed nested example](../reference/nested.md#example-permissions-for-a-nested-book-viewset)
    shows these grants and the denials when either one is missing.

### Optional finished-example reference

The bundled demo has its own seeding function below. It is not part of this
fresh project's setup; the shell instructions above are sufficient.

<!-- cv-sync: library/seed.py -->
```python
def seed():
    user_model = get_user_model()
    for username in ("alice", "bob"):
        user = user_model.objects.get(username=username)
        grant_model_perms(user, Author)
        grant_model_perms(user, Book)
    for first, last, pseudonym, books in AUTHORS:
        author, _ = Author.objects.get_or_create(first_name=first, last_name=last, defaults={"pseudonym": pseudonym})
        for title, price in books:
            Book.objects.get_or_create(title=title, author=author, defaults={"price": Decimal(price)})
    author = Author.objects.get(first_name="Ursula", last_name="Le Guin")
    Contract.objects.get_or_create(title="Earthsea publishing contract", author=author)
    grant_model_perms(user_model.objects.get(username="alice"), Contract, actions=("view",))
```

Next: [Part 6 — A second model: ordering & breadcrumbs](tutorial-6-books.md)

<details>
<summary>Checkpoint: your project after Part 5</summary>

Replace `library/views.py` with this complete file. Keep every other file,
settings addition and the database from Parts 1–4.

### `library/views.py`

<!-- cv-tutorial: part-5 library/views.py -->
```python
import django_filters
import django_tables2 as tables
from crispy_forms.layout import Layout, Row
from django.utils.translation import gettext_lazy as _

from crud_views.lib.crispy import Column4, CrispyDeleteForm, CrispyModelForm, CrispyViewMixin
from crud_views.lib.table import Table, UUIDLinkDetailColumn
from crud_views.lib.views import (
    CreateViewPermissionRequired,
    DeleteViewPermissionRequired,
    ListViewFilterFormHelper,
    ListViewPermissionRequired,
    ListViewTableFilterMixin,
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


class AuthorFilter(django_filters.FilterSet):
    first_name = django_filters.CharFilter(lookup_expr="icontains")
    last_name = django_filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model = Author
        fields = ["first_name", "last_name"]


class AuthorFilterFormHelper(ListViewFilterFormHelper):
    layout = Layout(Row(Column4("first_name"), Column4("last_name")))


class AuthorTable(Table):
    id = UUIDLinkDetailColumn(attrs=Table.ca.ID)
    first_name = tables.Column()
    last_name = tables.Column()
    pseudonym = tables.Column()


class AuthorListView(BreadcrumbMixin, ListViewTableMixin, ListViewTableFilterMixin, ListViewPermissionRequired):
    cv_viewset = cv_author
    table_class = AuthorTable
    filterset_class = AuthorFilter
    formhelper_class = AuthorFilterFormHelper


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

</details>
