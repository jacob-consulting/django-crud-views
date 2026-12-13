# Part 3 — Create, update, delete

With the Author list working, add a shared crispy form and the create,
update and delete views. Keep working in `library-tutorial/`, signed in as
your Part 1 superuser.

![Preview: what this part builds](assets/tutorial-3-preview.gif)

Replace `library/views.py` with the complete checkpoint at the end of this part.
It includes every required import and retains the plain table and list view
from Part 2. The following sections explain the additions.

## The form

`CrispyModelForm` renders a `ModelForm` with django-crispy-forms, using a
layout you control via `get_layout_fields`. Here's `AuthorForm`:

<!-- cv-sync: library/views.py -->
```python
class AuthorForm(CrispyModelForm):
    class Meta:
        model = Author
        fields = ["first_name", "last_name", "pseudonym"]

    def get_layout_fields(self):
        return Row(Column4("first_name"), Column4("last_name"), Column4("pseudonym"))
```

The submit button reads "Save" (translated) by default; set `submit_label` on the form to
change it. `get_layout_fields` returns
a crispy `Layout` (or, as here, a single `Row`) built from `Column2` /
`Column4` / `Column6`. These helpers have configurable Bootstrap defaults
(`col-md-2`, `col-md-4`, `col-md-6`), so three default `Column4`s fill the row
at the medium breakpoint and above. All twelve widths use the existing
[column utility keys](../reference/buttons.md#the-class-table); see the
[theme/project recipes](../reference/theme.md#themeable-column-helpers) to change them
without changing the form. The active crispy pack owns `Row` and surrounding layout,
and the theme supplies the CSS; configuring columns alone does not replace the whole grid.

## Create/Update views

Both views reuse `AuthorForm`. `AuthorCreateView`:

<!-- cv-sync: library/views.py -->
```python
class AuthorCreateView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, CreateViewPermissionRequired):
    cv_viewset = cv_author
    form_class = AuthorForm
    cv_message_template_code = _("Created author “{{ object }}”")
```

And `AuthorUpdateView`:

<!-- cv-sync: library/views.py -->
```python
class AuthorUpdateView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, UpdateViewPermissionRequired):
    cv_viewset = cv_author
    form_class = AuthorForm
    cv_message_template_code = _("Updated author “{{ object }}”")
```

For this checkpoint, add `cv_success_keys = ["list"]` and
`cv_cancel_keys = ["list"]` inside **both** classes. The complete file below
includes these lines. Save and Cancel then return to the existing Author list.

Both inherit your project's `BreadcrumbMixin`, introduced in Part 1. `CrispyViewMixin`
doesn't render the form itself — it passes the view into the form's kwargs so
`CrispyModelForm` can build its crispy helper and layout, and the actual
rendering happens through that helper in the templates. `MessageMixin` adds a
`messages.success` call on successful submit: `cv_message_template_code` is
an inline Django template string rendered with the object in context (hence
`{{ object }}`, not `{object}`) — `str(self.object)` is what ends up in the
message, so it reads "Created author “Ursula Le Guin”". Wrapping the string in
`_()` (`gettext_lazy`) makes it translatable like any other label. Its sibling
`cv_message_template` does the same job but points at a template snippet
file instead of an inline string.

The mixin only *queues* the message. Your base template decides where it
appears, with `{% cv_messages %}` — see [Flash messages](../reference/messages.md).
If you see no confirmation after saving, that tag is what's missing.

The form content has three fields and Save/Cancel controls:

![Author create form](assets/tutorial-author-create.png)

![Author update form](assets/tutorial-author-update.png)

## Delete view

Delete gets its own form class rather than `AuthorForm`:

```python
class AuthorDeleteView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, DeleteViewPermissionRequired):
    cv_viewset = cv_author
    form_class = CrispyDeleteForm
    cv_message_template_code = _("Deleted author “{{ object }}”")
    cv_success_keys = ["list"]
    cv_cancel_keys = ["list"]
```

`CrispyDeleteForm` is a confirmation form: a checkbox the user must tick
before the delete goes through, rendered with the same crispy styling as the
other forms. This page deletes a single Author. Its success and Cancel
destinations also stay on the list.

## Try the forms

Run `uv run python manage.py check`, then start
`uv run python manage.py runserver` if needed. No model changed, so no migration
is needed. From [the Author list](http://127.0.0.1:8000/library/author/):

1. Choose **Create**, enter Mary / Shelley / M.S., and **Save**. The list shows
   the new Author. The direct create URL is `/library/author/create/`.
2. Choose that row's **Update** action. The existing values fill the form.
   Change the first name to Mary Wollstonecraft and save; the list shows the change.
3. Open **Create**, **Update** and **Delete** and try **Cancel** on each. Each
   returns to the Author list without changing a row.
4. Open Mary's **Delete** page, tick the confirmation checkbox and submit.
   Mary disappears; keep Ursula and Octavia for the next parts.

The object URLs are `/library/author/<author-uuid>/update/` and
`/library/author/<author-uuid>/delete/`; the row actions supply the UUID for you.

Next: [Part 4 — The detail view](tutorial-4-detail.md)

<details>
<summary>Checkpoint: your project after Part 3</summary>

<p>Replace only <code>library/views.py</code> with this complete file. Keep every other file,
the settings additions and the database from Parts 1–2. This part adds no settings.</p>

<h3><code>library/views.py</code></h3>

<!-- cv-tutorial: part-3 library/views.py -->
```python
import django_tables2 as tables
from crispy_forms.layout import Row
from django.utils.translation import gettext_lazy as _

from crud_views.lib.crispy import Column4, CrispyDeleteForm, CrispyModelForm, CrispyViewMixin
from crud_views.lib.table import Table, UUIDColumn
from crud_views.lib.views import (
    CreateViewPermissionRequired,
    DeleteViewPermissionRequired,
    ListViewPermissionRequired,
    ListViewTableMixin,
    MessageMixin,
    UpdateViewPermissionRequired,
)
from crud_views.lib.viewset import ViewSet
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
    id = UUIDColumn(attrs=Table.ca.ID)
    first_name = tables.Column()
    last_name = tables.Column()
    pseudonym = tables.Column()


class AuthorListView(BreadcrumbMixin, ListViewTableMixin, ListViewPermissionRequired):
    cv_viewset = cv_author
    table_class = AuthorTable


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
