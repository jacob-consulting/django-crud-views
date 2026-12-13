# Part 6 — A second model: ordering & breadcrumbs

Everything so far has been one model. This part adds `Book` — a second
`ViewSet`, nested under nothing but linked to `Author` via a plain foreign
key — and shows off two features that only make sense once there's more than
one view family in play: reorderable rows, and the breadcrumb trail that's
been quietly following us since Part 1.

![Preview: what this part builds](assets/tutorial-6-preview.gif)

## The model

Reordering needs the `ordered` extra:

Continue in `library-tutorial/` with the same database and `reader` account.
Before changing files, open `uv run python manage.py shell`:

```python
from library.models import Author

print(Author.objects.get(first_name="Ursula", last_name="Le Guin").pk)
exit()
```

Note Ursula's UUID: the migrations below must preserve her row.
Install the extra in your managed project:

```bash
uv add "django-crud-views[ordered]"
```

Replace `library/models.py`, `library/views.py` and `library/urls.py` with
the complete files in the checkpoint at the end of this part. Append its
settings block **once**; retain the generated settings and previous additions.
The model file keeps Author and supplies these imports:

```python
import uuid

from django.db import models
from django.utils.translation import gettext_lazy as _
from ordered_model.models import OrderedModel
```

`Book` extends `OrderedModel` from django-ordered-model, and has a plain FK
to `Author`:

<!-- cv-sync: library/models.py -->
```python
class Book(OrderedModel):
    title = models.CharField(_("title"), max_length=100)
    price = models.DecimalField(_("price"), max_digits=10, decimal_places=2)
    author = models.ForeignKey(Author, on_delete=models.CASCADE, verbose_name=_("author"))

    class Meta(OrderedModel.Meta):
        verbose_name = _("book")
        verbose_name_plural = _("books")

    def __str__(self):
        return self.title
```

`OrderedModel` adds an `order` field and the `Meta` machinery that keeps it
consistent; subclassing `OrderedModel.Meta` is what inherits that behavior (the
translatable verbose names are the same as on `Author`). Nothing about the FK to `Author` is crud_views- or
ordering-specific — it's just how `Book` relates to its author.

After replacing all three files and appending the settings, run real migrations:

```bash
uv run python manage.py makemigrations library
uv run python manage.py migrate
uv run python manage.py check
```

This adds Book and Contract to the existing Author database. Keep the migration
files created in Part 1. Do not start a new database for this part.

## Views

The complete checkpoint includes every import needed for filtering, forms,
tables, details and ordering. These extend Part 5's imports in `library/views.py`:

```python
from crud_views.lib.crispy import Column2, Column6
from crud_views.lib.table import LinkDetailColumn
from crud_views.lib.views import OrderedDownViewPermissionRequired, OrderedUpViewPermissionRequired
from library.models import Author, Book, Contract
```


`Book` gets its own `ViewSet`, the same way `Author` did in
[Part 1](tutorial-1-setup.md):

<!-- cv-sync: library/views.py -->
```python
cv_book = ViewSet(model=Book, name="book", icon_header="fa-solid fa-book")
```

!!! note "Top-level here, nested elsewhere"
    This `cv_book` is a top-level ViewSet, so only the Book permissions apply. Nested under a parent instead — a
    Book ViewSet with `parent=ParentViewSet(name="publisher")` — Book reads would also need Publisher `view` and
    Book editors Publisher `change`, checked before the Book's own permission. See the
    [executed nested example](../reference/nested.md#example-permissions-for-a-nested-book-viewset) and
    [Ancestor authorization](../reference/nested.md#ancestor-authorization).

`BookForm` follows the same crispy pattern as `AuthorForm`:

<!-- cv-sync: library/views.py -->
```python
class BookForm(CrispyModelForm):
    class Meta:
        model = Book
        fields = ["title", "author", "price"]

    def get_layout_fields(self):
        return Row(Column6("title"), Column4("author"), Column2("price"))
```

And `BookTable` follows the same table pattern as `AuthorTable` — `id` uses
`LinkDetailColumn` rather than `UUIDLinkDetailColumn`, since `Book` has a
plain integer primary key:

<!-- cv-sync: library/views.py -->
```python
class BookTable(Table):
    id = LinkDetailColumn()
    title = tables.Column()
    author = tables.Column()
    price = tables.Column()
```

`BookListView` adds `"up"` and `"down"` to `cv_list_actions`:

<!-- cv-sync: library/views.py -->
```python
class BookListView(BreadcrumbMixin, ListViewTableMixin, ListViewPermissionRequired):
    cv_viewset = cv_book
    table_class = BookTable
    cv_list_actions = ["detail", "update", "delete", "up", "down"]
```

The detail and all three mutation pages are required too. Add these classes
using the `ObjectDetailViewPermissionRequired`, `CrispyViewMixin`,
`MessageMixin`, CRUD view and `CrispyDeleteForm` imports already shown in
the complete checkpoint:

```python
class BookDetailView(BreadcrumbMixin, ObjectDetailViewPermissionRequired):
    cv_viewset = cv_book
    cv_property_display = [
        {"title": _("Book"), "icon": "fas:book", "properties": ["id", "title", "author", "price"]},
    ]


class BookCreateView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, CreateViewPermissionRequired):
    cv_viewset = cv_book
    form_class = BookForm
    cv_message_template_code = _("Created book “{{ object }}”")


class BookUpdateView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, UpdateViewPermissionRequired):
    cv_viewset = cv_book
    form_class = BookForm
    cv_message_template_code = _("Updated book “{{ object }}”")


class BookDeleteView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, DeleteViewPermissionRequired):
    cv_viewset = cv_book
    form_class = CrispyDeleteForm
    cv_message_template_code = _("Deleted book “{{ object }}”")
```

The up/down reorder arrows call `BookUpView` and `BookDownView`:

<!-- cv-sync: library/views.py -->
```python
class BookUpView(BreadcrumbMixin, MessageMixin, OrderedUpViewPermissionRequired):
    cv_viewset = cv_book
    cv_message_template_code = _("Moved book “{{ object }}” up")


class BookDownView(BreadcrumbMixin, MessageMixin, OrderedDownViewPermissionRequired):
    cv_viewset = cv_book
    cv_message_template_code = _("Moved book “{{ object }}” down")
```

`OrderedUpViewPermissionRequired` and `OrderedDownViewPermissionRequired` move
the instance one position up or down (both are action views, not pages —
they redirect back to the list) and require the `change` permission, same as
`UpdateViewPermissionRequired`. See [OrderedView](../reference/ordered_view.md)
for the plain (no-permission-check) variants and the default move messages.

## Author detail with a book count

With Book now related to Author, extend the simple detail page from
[Part 4](tutorial-4-detail.md#the-view) using this complete class:

<!-- cv-sync: library/views.py -->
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
                {"path": "book_count", "detail": _("Number of books (computed on the view)")},
            ],
        },
    ]

    def book_count(self, instance):
        # view-callable fallback: called when the path is not found on the model
        return instance.book_set.count()
```

There's no `book_count` field or property on `Author`, so crud_views falls back
to the same-named view method, `book_count(self, instance)`. It queries this
Author's real reverse Book relation. The property grid combines that computed
value with the Author's existing fields.

![Author detail with a book count](assets/tutorial-author-detail.png)

## Breadcrumbs

Every view in this tutorial has inherited `BreadcrumbMixin` since
[Part 1](tutorial-1-setup.md#first-view-urls). It is the project's adoption point
for `CrudViewBreadcrumbMixin`, defined once in `project/views.py`.

`CrudViewBreadcrumbMixin` builds the trail from the ViewSet hierarchy —
list/detail container, current object, current action — and renders it via
the `{% cv_breadcrumb %}` template tag, already wired into your
`templates/project/crud_views.html` layout. The leading item, "Home", comes from a project-wide
setting rather than the mixin itself:

```python
CRUD_VIEWS_BREADCRUMB_PREFIX = [{"title": "Home", "url_name": "home"}]
```

Keep Part 1's `path("", HomeView.as_view(), name="home")` in
`project/urls.py`; the prefix resolves that existing route to `/`.
The checkpoint settings block below adds the prefix alongside `ordered_model`.

See [Breadcrumb](../reference/breadcrumb.md) for the full trail-building
rules — nested ViewSets, object labels, and hooking in more than one prefix
item.

## A protected publishing Contract

Books use `CASCADE`, so deleting an unprotected Author also deletes their books.
A publishing Contract demonstrates `PROTECT`: it prevents deletion while the
relationship exists. Add this model to `library/models.py`, using the existing
`from django.db import models` and `from django.utils.translation import gettext_lazy as _` imports:

<!-- cv-sync: library/models.py -->
```python
class Contract(models.Model):
    title = models.CharField(_("title"), max_length=150)
    author = models.ForeignKey(Author, on_delete=models.PROTECT, related_name="contracts", verbose_name=_("author"))

    class Meta:
        verbose_name = _("contract")
        verbose_name_plural = _("contracts")

    def __str__(self):
        return self.title
```

In `library/views.py`, extend the model import to `from library.models import Author, Book, Contract`.
The following uses `ViewSet` from `crud_views.lib.viewset`,
`ObjectDetailViewPermissionRequired` from `crud_views_object_detail.lib`, and
`BreadcrumbMixin` from `project.views`, as in the Author and Book views:

<!-- cv-sync: library/views.py -->
```python
cv_contract = ViewSet(model=Contract, name="contract", icon_header="fa-solid fa-file-contract")


class ContractDetailView(BreadcrumbMixin, ObjectDetailViewPermissionRequired):
    cv_viewset = cv_contract
    cv_property_display = [
        {"title": _("Contract"), "icon": "fas:file-contract", "properties": ["id", "title", "author"]},
    ]
```

This ViewSet only needs a detail view. Permitted users can visit
`/library/contract/<contract-pk>/detail/` independently.

## Protected deletion with Contract

Now that Books and Contracts exist, replace the simple Author delete view from
[Part 3](tutorial-3-forms.md#delete-view) with the finished example's configuration:

<!-- cv-sync: library/views.py -->
```python
class AuthorDeleteView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, DeleteViewPermissionRequired):
    cv_viewset = cv_author
    form_class = CrispyDeleteForm
    cv_message_template_code = _("Deleted author “{{ object }}”")
    # Books use CASCADE; publishing Contracts protect their Author from deletion.
    # Permitted Contract labels are plain text; Book links open full detail pages from the modal.
    # The default preview limit is 50; None is unlimited. See docs/reference/delete_view.md.
    cv_show_related_objects = True
    cv_link_related_objects = True
    cv_modal = True
    cv_cancel_keys = ["list", "detail"]
```

`CrispyDeleteForm` is a confirmation form: a checkbox the user must tick
before the delete goes through, rendered with the same crispy styling as the
other forms. `cv_show_related_objects = True` additionally lists the objects
that will cascade-delete along with this author — useful here since deleting
an author can take their books with it, and you want the user to see that
before confirming. A publishing `Contract` instead protects its Author from
deletion. `cv_link_related_objects` links displayed cascade Books to their
detail pages; permitted Contract labels are always plain text. `cv_modal`
makes the Delete action open in a modal. Following a Book link leaves the modal
for a full detail page; visiting the delete URL directly still renders the
full-page preview.

The default `CRUD_VIEWS_DELETE_PREVIEW_LIMIT` is **50**, shared across protected
labels first and then cascade entries, including the displayed author itself.
Set `cv_delete_preview_limit` on a view to override it with a positive integer,
or explicit `None` for unlimited display. Hidden labels consume no slots. A finite
limit shows one shortening notice only when it omits visible entries. `None` can
produce long pages and more cascade-link work. Neither policy bounds complete
inspection or permission-filtering cost, nor changes deletion protection.

### Give reader access and add demonstration data

After the migrations, open `uv run python manage.py shell`. Keep the Author
permissions granted in Part 5, and add Book CRUD plus Contract view:

```python
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from library.models import Author, Book, Contract

reader = get_user_model().objects.get(username="reader")
reader.user_permissions.add(
    *Permission.objects.filter(
        content_type__app_label="library",
        codename__in=["view_book", "add_book", "change_book", "delete_book", "view_contract"],
    )
)
ursula = Author.objects.get(first_name="Ursula", last_name="Le Guin")
print(ursula.pk)
Book.objects.get_or_create(title="A Wizard of Earthsea", author=ursula, defaults={"price": "7.99"})
Book.objects.get_or_create(title="The Dispossessed", author=ursula, defaults={"price": "9.99"})
contract, _ = Contract.objects.get_or_create(title="Earthsea publishing contract", author=ursula)
mary, _ = Author.objects.get_or_create(first_name="Mary", last_name="Shelley")
Book.objects.get_or_create(title="Frankenstein", author=mary, defaults={"price": "5.99"})
print("Contract detail:", f"/library/contract/{contract.pk}/detail/")
exit()
```

Ursula's printed UUID must match the one noted before migrating. Mary is the
separate unprotected Author for destructive exercises; Ursula and her Books
must survive the protected-delete exercise.

### Try every Book page

Run `uv run python manage.py runserver` if needed. Still signed in as
`reader`, visit [the Book list](http://127.0.0.1:8000/library/book/).

1. Follow a Book ID or **Detail** action to see its title, Author and price.
2. Use **Create** to add `Temporary notebook`, choose Mary Shelley, enter
   `3.50`, and save. Open its **Update** action, change the title to
   `Revised notebook` and price to `4.50`, then save.
3. Open that Book's **Delete** action, tick the confirmation and delete it.
   The Book disappears; Mary remains.
4. Move `The Dispossessed` up and then down. The two Ursula Books exchange
   positions and return. The stock `OrderedModel` orders the whole Book
   table; the Author FK does not create separate ordering groups.
5. Follow the **Home** breadcrumb to `/`. Open Ursula's Author detail and
   check that its computed book count is **2**.

### Try protected and cascading deletion

Reload the Author list, filter last name by `Guin`, and open Ursula's
**Delete** action. The modal shows the permitted
`Earthsea publishing contract` label as **plain text**, with a blocked
notice and no confirmation form. It offers no protected-object anchor.
Closing the modal leaves Ursula, both Books and the Contract intact. The
Contract's printed detail URL above remains independently available to reader.

Visiting `/library/author/<ursula-uuid>/delete/` directly shows the same
blocked preview as a **full page**. Even a direct confirmation POST cannot
delete the protected Author.

Reset the filter and open Mary's Delete action to see the unprotected case:
**Book links** for the cascading Frankenstein record open a full detail page,
including from the modal. Cancel to retain Mary, or confirm to remove both
Mary and Frankenstein. No demo seed command is needed for either exercise.

![Blocked Author delete modal](assets/tutorial-author-delete.png)

## Final urls

With all three ViewSets in place, `library/urls.py` is now genuinely two lines —
its final, verbatim form, referenced back in Part 1:

<!-- cv-sync: library/urls.py -->
```python
from library.views import cv_author, cv_book, cv_contract

urlpatterns = cv_author.urlpatterns + cv_book.urlpatterns + cv_contract.urlpatterns
```

![Book list view with reorder arrows and breadcrumb trail](assets/tutorial-book-list.png)

## Optional: compare the finished example

The bundled demo has its own `library/seed.py`; it is not installed into your
tutorial project. Its unchanged seeding function is shown only as a reference:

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

In the [finished demo](demo.md), Alice has Contract view permission and sees its
plain text label; Bob lacks that permission and sees only a generic blocked
notice. Neither can delete Ursula. The demo's `grant_model_perms` helper and
seed command are optional example machinery, not prerequisites for this tutorial.

That's the tutorial — a library app with full CRUD for Authors and Books,
plus a detail-only protected Contract example, filtering, permissions,
reordering, and breadcrumbs.
From here, the [reference section](../reference/index.md) documents every feature in
depth, the bundled project has 10 other example apps under
`examples/bootstrap5/` covering nested ViewSets, formsets, workflow
transitions, polymorphic models, Guardian per-object permissions, and more,
and the [FAQ](../faq.md) collects answers to the questions that come up once
you start customizing.

<details>
<summary>Checkpoint: your project after Part 6</summary>

<p>Replace these three complete files and append the settings block once.
Keep every other file, the existing migrations and database from Parts 1–5.</p>

<h3><code>library/models.py</code></h3>

<!-- cv-tutorial: part-6 library/models.py -->
```python
import uuid

from django.db import models
from django.utils.translation import gettext_lazy as _
from ordered_model.models import OrderedModel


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


class Book(OrderedModel):
    title = models.CharField(_("title"), max_length=100)
    price = models.DecimalField(_("price"), max_digits=10, decimal_places=2)
    author = models.ForeignKey(Author, on_delete=models.CASCADE, verbose_name=_("author"))

    class Meta(OrderedModel.Meta):
        verbose_name = _("book")
        verbose_name_plural = _("books")

    def __str__(self):
        return self.title


class Contract(models.Model):
    title = models.CharField(_("title"), max_length=150)
    author = models.ForeignKey(Author, on_delete=models.PROTECT, related_name="contracts", verbose_name=_("author"))

    class Meta:
        verbose_name = _("contract")
        verbose_name_plural = _("contracts")

    def __str__(self):
        return self.title
```

<h3><code>library/views.py</code></h3>

<!-- cv-tutorial: part-6 library/views.py -->
```python
import django_filters
import django_tables2 as tables
from crispy_forms.layout import Layout, Row
from django.utils.translation import gettext_lazy as _
from project.views import BreadcrumbMixin

from crud_views.lib.crispy import Column2, Column4, Column6, CrispyDeleteForm, CrispyModelForm, CrispyViewMixin
from crud_views.lib.table import LinkDetailColumn, Table, UUIDLinkDetailColumn
from crud_views.lib.views import (
    CreateViewPermissionRequired,
    DeleteViewPermissionRequired,
    ListViewFilterFormHelper,
    ListViewPermissionRequired,
    ListViewTableFilterMixin,
    ListViewTableMixin,
    MessageMixin,
    OrderedDownViewPermissionRequired,
    OrderedUpViewPermissionRequired,
    UpdateViewPermissionRequired,
)
from crud_views.lib.viewset import ViewSet
from crud_views_object_detail.lib import ObjectDetailViewPermissionRequired
from library.models import Author, Book, Contract

# --------------------------------------------------------------------------- Author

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
            "properties": [
                "id",
                "first_name",
                "last_name",
                "pseudonym",
                {"path": "book_count", "detail": _("Number of books (computed on the view)")},
            ],
        },
    ]

    def book_count(self, instance):
        # view-callable fallback: called when the path is not found on the model
        return instance.book_set.count()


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
    # Books use CASCADE; publishing Contracts protect their Author from deletion.
    # Permitted Contract labels are plain text; Book links open full detail pages from the modal.
    # The default preview limit is 50; None is unlimited. See docs/reference/delete_view.md.
    cv_show_related_objects = True
    cv_link_related_objects = True
    cv_modal = True
    cv_cancel_keys = ["list", "detail"]


# --------------------------------------------------------------------------- Book

cv_book = ViewSet(model=Book, name="book", icon_header="fa-solid fa-book")


class BookForm(CrispyModelForm):
    class Meta:
        model = Book
        fields = ["title", "author", "price"]

    def get_layout_fields(self):
        return Row(Column6("title"), Column4("author"), Column2("price"))


class BookTable(Table):
    id = LinkDetailColumn()
    title = tables.Column()
    author = tables.Column()
    price = tables.Column()


class BookListView(BreadcrumbMixin, ListViewTableMixin, ListViewPermissionRequired):
    cv_viewset = cv_book
    table_class = BookTable
    cv_list_actions = ["detail", "update", "delete", "up", "down"]


class BookDetailView(BreadcrumbMixin, ObjectDetailViewPermissionRequired):
    cv_viewset = cv_book
    cv_property_display = [
        {"title": _("Book"), "icon": "fas:book", "properties": ["id", "title", "author", "price"]},
    ]


class BookCreateView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, CreateViewPermissionRequired):
    cv_viewset = cv_book
    form_class = BookForm
    cv_message_template_code = _("Created book “{{ object }}”")


class BookUpdateView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, UpdateViewPermissionRequired):
    cv_viewset = cv_book
    form_class = BookForm
    cv_message_template_code = _("Updated book “{{ object }}”")


class BookDeleteView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, DeleteViewPermissionRequired):
    cv_viewset = cv_book
    form_class = CrispyDeleteForm
    cv_message_template_code = _("Deleted book “{{ object }}”")


class BookUpView(BreadcrumbMixin, MessageMixin, OrderedUpViewPermissionRequired):
    cv_viewset = cv_book
    cv_message_template_code = _("Moved book “{{ object }}” up")


class BookDownView(BreadcrumbMixin, MessageMixin, OrderedDownViewPermissionRequired):
    cv_viewset = cv_book
    cv_message_template_code = _("Moved book “{{ object }}” down")


# --------------------------------------------------------------------------- Contract

cv_contract = ViewSet(model=Contract, name="contract", icon_header="fa-solid fa-file-contract")


class ContractDetailView(BreadcrumbMixin, ObjectDetailViewPermissionRequired):
    cv_viewset = cv_contract
    cv_property_display = [
        {"title": _("Contract"), "icon": "fas:file-contract", "properties": ["id", "title", "author"]},
    ]
```

<h3><code>library/urls.py</code></h3>

<!-- cv-tutorial: part-6 library/urls.py -->
```python
from library.views import cv_author, cv_book, cv_contract

urlpatterns = cv_author.urlpatterns + cv_book.urlpatterns + cv_contract.urlpatterns
```

<h3>Append to <code>project/settings.py</code> once</h3>

<!-- cv-tutorial-settings: part-6 -->
```python
INSTALLED_APPS += ["ordered_model"]
CRUD_VIEWS_BREADCRUMB_PREFIX = [{"title": "Home", "url_name": "home"}]
```

</details>
