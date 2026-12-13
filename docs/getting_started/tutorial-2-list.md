# Part 2 — The list view

The populated Author list from [Part 1](tutorial-1-setup.md) is working.
Now add a sortable table using `ListViewTableMixin`. Keep your existing project,
database and superuser. All commands still run from `library-tutorial/`.

![Preview: what this part builds](assets/tutorial-2-preview.gif)

## The table

Replace `library/views.py` with the complete checkpoint at the end of this part.
It includes every import, the existing ViewSet, this table and the updated list view:

```python
class AuthorTable(Table):
    id = UUIDColumn(attrs=Table.ca.ID)
    first_name = tables.Column()
    last_name = tables.Column()
    pseudonym = tables.Column()
```

`Table` extends django-tables2's `tables.Table`. `UUIDColumn` shows the first
block of each UUID, with the full value on hover; it is plain text, not a link.
`attrs=Table.ca.ID` keeps the identifier column narrow. The other columns are
ordinary django-tables2 columns. A detail-link column needs a registered detail view, which
we introduce together with that column in [Part 4](tutorial-4-detail.md).
For integer or slug keys, that later link column is `LinkDetailColumn`;
for this UUID key it is `UUIDLinkDetailColumn`.

## The view

```python
class AuthorListView(BreadcrumbMixin, ListViewTableMixin, ListViewPermissionRequired):
    cv_viewset = cv_author
    table_class = AuthorTable
```

`table_class` selects the columns, and `ListViewTableMixin` supplies sorting
and pagination. Keep `BreadcrumbMixin` first, as in Part 1.
Action buttons become available as their sibling views are registered in later
parts. Filtering arrives in Part 5.

## Permissions

Continue signing in with your Part 1 superuser at
[admin login](http://127.0.0.1:8000/admin/login/?next=/library/author/).
The superuser has all model permissions; Part 5 demonstrates explicit grants
with a staff account that is not a superuser.

`ListViewPermissionRequired` requires Author's `view` permission. The operation
mapping is:

| Operation | Django permission |
|-----------|--------------------|
| list, detail | `view` |
| create | `add` |
| update | `change` |
| delete | `delete` |

## Seed some data

Open `uv run python manage.py shell` and add a second, visibly different Author.
The first call also makes this safe if you missed the Part 1 data step:

```python
from library.models import Author

Author.objects.get_or_create(first_name="Ursula", last_name="Le Guin")
Author.objects.get_or_create(first_name="Octavia", last_name="Butler", defaults={"pseudonym": "Junie"})
```

Exit the shell and run `uv run python manage.py check`. No model fields changed,
so no new migration is needed. Start `uv run python manage.py runserver` if it
is not already running.

At [the Author list](http://127.0.0.1:8000/library/author/) you should see both
rows. Click **First name** twice: the order changes between Octavia/Ursula and
Ursula/Octavia. You can also visit `/library/author/?sort=first_name` and
`/library/author/?sort=-first_name`. Neither the ID nor the name links to a
detail page yet.

Next: [Part 3 — Create, update, delete](tutorial-3-forms.md).

<details>
<summary>Checkpoint: your project after Part 2</summary>

<p>Replace only <code>library/views.py</code> with this complete file. Keep every other file,
the settings additions and the database from Part 1. This part adds no settings.</p>

<h3><code>library/views.py</code></h3>

<!-- cv-tutorial: part-2 library/views.py -->
```python
import django_tables2 as tables

from crud_views.lib.table import Table, UUIDColumn
from crud_views.lib.views import ListViewPermissionRequired, ListViewTableMixin
from crud_views.lib.viewset import ViewSet
from library.models import Author
from project.views import BreadcrumbMixin


cv_author = ViewSet(model=Author, name="author", icon_header="fa-regular fa-user")


class AuthorTable(Table):
    id = UUIDColumn(attrs=Table.ca.ID)
    first_name = tables.Column()
    last_name = tables.Column()
    pseudonym = tables.Column()


class AuthorListView(BreadcrumbMixin, ListViewTableMixin, ListViewPermissionRequired):
    cv_viewset = cv_author
    table_class = AuthorTable
```

</details>
