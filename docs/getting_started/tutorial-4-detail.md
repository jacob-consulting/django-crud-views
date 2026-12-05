# Part 4 — The detail view

The list view links to a detail page for each author. Rather than writing a
custom template, we'll use `crud_views_object_detail` — the modern,
configuration-driven object-detail app that ships in the same distribution.

## Install

Add it to `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    ...
    "crud_views_object_detail",
]
```

No extra `pip install` needed — it's part of `django-crud-views`. No
migrations are required either.

## Link the list to detail

Once the detail view below is registered, replace Part 2's plain ID column with
`UUIDLinkDetailColumn`. Add `from crud_views.lib.table import UUIDLinkDetailColumn`
alongside the existing `Table` import in `library/views.py`:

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

`ObjectDetailViewPermissionRequired` renders `cv_property_display` — a list of
property groups — instead of a hand-written template:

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

Each group in `cv_property_display` renders as a card, with `title` and
`icon` in the card header and `properties` as its rows. Most entries here are
plain field names, resolved straight off the model instance. `book_count` is
different: there's no `book_count` field or property on `Author`, so
crud_views falls back to looking for a same-named method on the view —
`book_count(self, instance)` — and calls it to get the value. That's how you
mix computed, view-level data into an otherwise model-driven display.

This just scratches the surface of what `cv_property_display` can do — see
[ObjectDetailView](../reference/object_detail_view.md) for the full property
DSL (links, badges, custom templates, field-type overrides) and
[Configuration](../reference/object_detail_configuration.md) for path
traversal and fallback rules in detail.

![Author detail view](assets/tutorial-author-detail.png)

Next: [Part 5 — Filters & permissions](tutorial-5-filters-permissions.md)
