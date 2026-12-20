# Querysets and model managers

Every ORM view of a ViewSet reads its rows from one queryset: `ViewSet.get_queryset(view)`. `CrudView.get_queryset()`
returns it, so the list, detail, update, delete, action, workflow and object-bound custom form views all start from
the same rows, and so do their Guardian variants. This page says which model manager that queryset uses, how to rely
on it and how to use a different one.

A [Resource](resources.md) ViewSet has no queryset; calling `ViewSet.get_queryset()` on one raises an error.

## What the ViewSet queryset contains

`ViewSet.get_queryset(view)` builds the queryset in three steps:

1. **The model's default manager**, `Model._default_manager`. That is the manager named by
   `Meta.default_manager_name` if it is set, otherwise the first manager declared on the model, otherwise Django's
   automatic `objects`. See
   [Default managers](https://docs.djangoproject.com/en/stable/topics/db/managers/#default-managers) in the Django
   documentation.
2. **The parent filter** of a nested ViewSet: the rows are filtered by the primary key of every ancestor in the URL.
   See [URL structure](nested.md#url-structure).
3. **The ordering**: when the ViewSet's `ordering` field is set, it is applied with `order_by`.

!!! note "Changed after 1.0.0rc1"
    Releases up to and including 1.0.0rc1 always read `Model.objects`. A model without a manager of that name failed
    with `AttributeError`. Where `objects` and the default manager differ, the rows change in one of two directions:

    - **Fewer rows:** `objects` is unfiltered and the default manager filters. Rows the default manager hides are no
      longer listed or reachable.
    - **More rows:** `objects` filters and the default manager does not. Rows that `objects` hid are now listed, and
      their detail, update, delete and action URLs resolve.

    See [Default model managers](../migrating-1.0.md#default-model-managers) in the migration guide for how to find
    affected models and keep the earlier rows, and
    [issue 481](https://github.com/jacob-consulting/django-crud-views/issues/481).

## Relying on the default manager

A soft-delete manager is the typical case. The default manager hides deleted rows, a second manager returns all of
them:

```python
from django.db import models


class ActiveManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(deleted_at__isnull=True)


class Book(models.Model):
    title = models.CharField(max_length=200)
    publisher = models.ForeignKey("Publisher", on_delete=models.CASCADE)
    published = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)

    objects = ActiveManager()  # declared first, so it is the default manager
    all_objects = models.Manager()
```

With a ViewSet for this model:

- Lists show only the rows the default manager returns.
- The detail, update, delete and action URL of a hidden row answers 404.
- The default manager needs no particular name. A model without a manager called `objects` works, and
  [`Meta.default_manager_name`](https://docs.djangoproject.com/en/stable/ref/models/options/#default-manager-name)
  selects the default manager when it is not the first one declared.
- In a nested ViewSet, an ancestor row hidden by its own model's default manager is a 404 for every descendant URL.
  See [Ancestor querysets and the resolved parent](nested.md#ancestor-querysets-and-the-resolved-parent).

## Using a different queryset

There are two places to override the queryset:

| Override | Applies to |
|----------|------------|
| `get_queryset(self)` on a view | That view only |
| `get_queryset(self, view)` on a `ViewSet` subclass | Every view of the ViewSet, the ancestor lookup of its descendants and the scope of [bulk destinations](bulk_actions.md#scope-and-permissions) |

### Narrowing the rows

To show fewer rows, call `super()` and filter the result. The default manager, the parent filter and the ordering stay
in place:

```python
import django_tables2 as tables
from crud_views.lib.table import Table
from crud_views.lib.views import ListViewTableMixin, ListViewPermissionRequired
from crud_views.lib.viewset import ViewSet
from .models import Book

cv_book = ViewSet(
    model=Book,
    name="book",
)


class BookTable(Table):
    title = tables.Column()


class BookListView(ListViewTableMixin, ListViewPermissionRequired):
    table_class = BookTable
    cv_viewset = cv_book

    def get_queryset(self):
        return super().get_queryset().filter(published=True)
```

### Reading through another manager

The result of `super()` cannot be widened: the default manager has already filtered it. To reach rows the default
manager hides, build the queryset from the other manager. That queryset carries neither the parent filter nor the
ViewSet ordering, so add both yourself.

For a top-level ViewSet, subclass `ViewSet` and use the subclass in place of `ViewSet`:

```python
from crud_views.lib.viewset import ViewSet
from .models import Book


class AllBooksViewSet(ViewSet):
    def get_queryset(self, view):
        return Book.all_objects.order_by("title")


cv_book = AllBooksViewSet(
    model=Book,
    name="book",
)
```

For a ViewSet nested one level under a parent ViewSet named `publisher`, add the parent filter:

```python
from crud_views.lib.viewset import ViewSet, ParentViewSet
from .models import Book


class AllBooksViewSet(ViewSet):
    def get_queryset(self, view):
        return Book.all_objects.filter(publisher__pk=view.kwargs["publisher_pk"]).order_by("title")


cv_book = AllBooksViewSet(
    model=Book,
    name="book",
    parent=ParentViewSet(name="publisher"),
)
```

The URL kwarg is the name of the parent ViewSet plus `_pk`, here `publisher_pk`, unless `ParentViewSet.pk_name` is
set. The model attribute to filter on defaults to the name of the parent ViewSet, here `publisher`, unless
`ParentViewSet.attribute` is set. A deeper chain needs one filter for each ancestor in the URL.

Two facts limit what an override can do:

- A nested request still reaches only rows of the URL parent when an override omits the parent filter, see
  [Ancestor querysets and the resolved parent](nested.md#ancestor-querysets-and-the-resolved-parent). That is a
  safety net and no replacement for the filter.
- A view-level override changes neither the ancestor lookups nor the bulk scope. Both stay inside the ViewSet
  queryset.

## What the default manager does not decide

- **Related rows on delete.** The [delete preview](delete_view.md#cascading-deletes-display) inspects related rows
  through each model's [base manager](https://docs.djangoproject.com/en/stable/topics/db/managers/#base-managers), and
  the cascade deletes them through it, as Django's deletion collector does. Related rows that a default manager hides
  still take part.
- **A queryset you supply yourself.** A queryset returned by your own `get_queryset`, or passed as the `qs` argument
  of the Guardian helper, is used as given.

## Guardian ViewSets

Guardian list views filter the same queryset by object permission, and Guardian object views load the object through
it before they check the permission. A grant on a row the default manager hides therefore does not make that row
reachable.

The ViewSet helper `get_objects_for_user` is described in
[Starting queryset of the helper](guardian.md#starting-queryset-of-the-helper).
