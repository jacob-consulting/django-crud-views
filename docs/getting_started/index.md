# Getting started

The tutorial builds a small library application — authors and their books — in a fresh
managed uv project. Each part ends with complete checkpoint files for that stage.
Checkpoint tests execute these progressive projects; a separate source-sync check keeps
marked finished-example fragments aligned with the bundled `library/` app. Intermediate
code can therefore work before all the finished example's features have been introduced.

!!! example "Try it live"
    The [Library example](https://django-crud-views-demo.onrender.com/library/author/) in the live demo shows this in
    action — log in as `alice` / `alice`. See [Live demo](demo.md) for data resets and wake-up time.

Curious about a button on the page? Open [Anatomy of a CRUD page](../reference/anatomy.md)
and select a numbered marker on **Acme Coffee → Orders** to see what the component does
and where to customize it.

## Follow the tutorial

1. [Part 1 — Setup & first ViewSet](tutorial-1-setup.md)
2. [Part 2 — The list view](tutorial-2-list.md)
3. [Part 3 — Create, update, delete](tutorial-3-forms.md)
4. [Part 4 — The detail view](tutorial-4-detail.md)
5. [Part 5 — Filters & permissions](tutorial-5-filters-permissions.md)
6. [Part 6 — A second model: ordering & breadcrumbs](tutorial-6-books.md)

## Or run the finished result first

The example project contains the tutorial's `library/` app plus one app per feature:

```bash
git clone https://github.com/jacob-consulting/django-crud-views.git
cd django-crud-views
task dev   # create the venv (requires uv and task)
task run   # migrate, seed and serve http://localhost:9000/
```

Log in with `alice` / `alice` and follow the tutorial, or use `bob` / `bob` to compare the existing restricted
scenarios. The seed also creates `developer/developer` for read access and developer diagnostics without write
permissions. See the [full demo account guide](demo.md#developer-account-and-seeded-reads).
