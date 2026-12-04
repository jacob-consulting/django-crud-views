# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

`django-crud-views` is a reusable Django package that provides CRUD (Create, Read, Update, Delete) class-based views grouped into **ViewSets**. Views within a ViewSet are aware of their siblings and can link to each other while respecting Django's permission system. The package ships as six separate Django apps in a single distribution:

- `crud_views` — core package (Bootstrap 5 theme)
- `crud_views_object_detail` — rich property-grid detail view (`ObjectDetailView`)
- `crud_views_workflow` — django-fsm state machine integration
- `crud_views_polymorphic` — django-polymorphic model support
- `crud_views_guardian` — django-guardian per-object permission support
- `crud_views_experimental` — opt-in experimental navigation; explicitly add it to `INSTALLED_APPS` to enable integration

## Decision Rule: Developer Maintainability

Every architectural, API, implementation, and planning decision must remain understandable, explainable, and
maintainable by the project's developer. The developer must be able to trace the behavior, debug it, and change it
with confidence. Maintainability by the developer is a hard design constraint alongside correctness.

- Prefer the simplest bounded solution that meets a demonstrated need; document unsupported cases explicitly.
- Preserve proven code paths unless a concrete defect or requirement justifies changing them.
- Prefer self-contained, opt-in additions that can prove their value downstream before broader integration.
- Account for ongoing cognitive and runtime costs, including hidden state, extra abstractions, cross-cutting changes,
  and additional queries on existing paths.
- When a proposal becomes too complex for the developer to explain and own, simplify or narrow its scope. Passing
  tests and covering more cases do not by themselves justify that complexity.

This rule applies project-wide. Its motivating decision is recorded in
[the opt-in URL helper discussion](superpowers/notes/2026-11-04-opt-in-url-helper-decision.md).

## Development Commands

```bash
# Setup: create venv and install all deps (requires uv and task)
task dev

# Run tests via nox (matrix: Python 3.12/3.13/3.14/3.15 × Django 4.2/5.2/6.0/6.1)
task test

# Run the full suite directly using multiple cores (from the repo root)
pytest tests -n auto

# Run a single test file
pytest tests/test1/test_crud.py

# Run a single test
pytest tests/test1/test_crud.py::test_name -v

# Lint and format
task format   # ruff format
task check    # ruff check --fix

# Build package
task build    # uv build

# Serve docs locally
task docs     # mkdocs serve on localhost:8001

# Version bump
task bump-patch
```

Pre-commit hook: `ruff-format` runs on commit.

## GSD Workflow

Refresh the codebase maps (`$gsd-map-codebase`) when starting a new phase, not as part of `$gsd-ship`: shipping runs
after the PR exists and often with a less capable model. Run the refresh on `main`, after the previous phase's PR has
merged, commit `.planning/codebase/` to `main`, and only then create the phase worktree. Skip it when no PR has merged
since the last refresh. For a wave of phases that run in parallel, refresh once before creating the wave's worktrees,
never inside a phase branch, so the phase PRs carry no map changes and cannot conflict on them.

### Creating a phase worktree

When asked to "create a worktree for phase 0x.yy", use `$gsd-workspace --new` with the convention below.
Keep the phase number in the branch name; replace dots with hyphens in the workspace name and path.

For phase `06.14`, the command used was:

```text
$gsd-workspace --new --name cv-phase-06-14 --repos . --strategy worktree --path /home/alex/projects/workspaces/cv-phase-06-14 --branch gsd/phase-06.14 --auto
```

Run from `/home/alex/projects/alex/django-crud-views`. Substitute the requested phase number throughout.
The worktree starts from the source checkout's current HEAD; uncommitted changes are not copied.
Check existing worktrees before creating one so an existing phase workspace can be reused.

Open the repository subfolder as the IDE project and working directory:
`/home/alex/projects/workspaces/cv-phase-06-14/django-crud-views`.
The parent `cv-phase-06-14` directory is the GSD workspace container.

## Architecture

### Core Abstraction: ViewSet → CrudView

The central pattern is `ViewSet` (a Pydantic model in `crud_views/lib/viewset/__init__.py`) which acts as a registry and URL router for a collection of `CrudView` subclasses. Each `CrudView` registers itself with a ViewSet via `cv_viewset = my_viewset` at class definition time (handled by `CrudViewMetaClass`).

A ViewSet auto-discovers the model's PK type (UUID, int, slug) and generates `urlpatterns` for all registered views. URL pattern: `[parent_prefix/parent_pk/]prefix/[pk/]view_path/`.

### Key class hierarchy

- `CrudView` (metaclass-driven base in `crud_views/lib/view/base.py`) — not a Django view itself, but a mixin providing ViewSet integration
- Concrete views in `crud_views/lib/views/` extend both `CrudView` and Django's generic CBVs:
  - `ListView` (list.py), `DetailView` (detail.py), `CreateView` (create.py), `UpdateView` (update.py), `DeleteView` (delete.py)
  - `ActionView` (action.py), `OrderedUpView`/`OrderedDownView` (action_ordered.py)
- Each has a `*PermissionRequired` variant that adds `CrudViewPermissionRequiredMixin`
- `CrispyViewMixin` / `CrispyModelForm` (`crud_views/lib/crispy/`) integrate django-crispy-forms
- `ListViewTableMixin` / `ListViewTableFilterMixin` integrate django-tables2 and django-filter

### Nested (Parent-Child) ViewSets

ViewSets support nesting via `ParentViewSet`. A child ViewSet declares `parent=ParentViewSet(name="parent_viewset_name")`. The parent's PK is included in URL patterns, and querysets are automatically filtered to the parent. `CreateViewParentMixin` auto-sets the parent FK on create.

### Extension packages

- **Workflow** (`crud_views_workflow/lib/`): `WorkflowViewPermissionRequired` renders django-fsm transitions as form actions. `WorkflowModelMixin` adds audit history. Models use `FSMField` + `@transition` decorators with `wf_` prefix.
- **Polymorphic** (`crud_views_polymorphic/lib/`): Provides `PolymorphicCreateSelectView` (content type picker) → `PolymorphicCreateView` (type-specific form) flow. Uses `polymorphic_forms = {ModelClass: FormClass}` mapping.
- **Guardian** (`crud_views_guardian/lib/`): `GuardianViewSet` replaces `ViewSet` and provides per-object permission checking via django-guardian. Views use `GuardianListViewPermissionRequired`, etc.

### Settings

All settings live in `crud_views/lib/settings.py` as a Pydantic model (`CrudViewsSettings`) reading from Django settings with `CRUD_VIEWS_*` prefix. Key settings: `CRUD_VIEWS_EXTENDS` (base template), `CRUD_VIEWS_MANAGE_VIEWS_ENABLED`.

### Django System Checks

`crud_views/checks.py` registers Django system checks that validate ViewSet and CrudView configurations at startup (naming conventions, template existence, required attributes).

### Template Tags

`crud_views/templatetags/crud_views.py` and `crud_views_formsets.py` provide template tags for rendering view components.

## Testing

Prefer multicore pytest (`-n auto`, or a bounded `-n N` when resources are shared) for broad test runs. This is the user's preference and matches the existing nox sessions and `pytest-xdist` dependency. Sequential Django-version runs can still use multiple workers within each run. Use serial execution only for a concrete isolation/order/debugging constraint or a tiny selection where worker startup costs more; explain the reason rather than silently running a full suite on one core. Do not interrupt an already-running verification solely to change worker count.

Tests are in `tests/test1/`. The test project (`tests/test1/conftest.py`) configures Django in-memory with `pytest_configure()`. Test models (Author with UUID PK, Publisher with int PK, Book as child of Publisher, Vehicle as polymorphic, Campaign as workflow) are defined in `tests/test1/app/models.py`.

Test fixtures follow naming convention: `cv_<model>` for ViewSets, `user_<model>_<permission>` for users, `client_user_<model>_<permission>` for logged-in clients.

## Conventions

- All `CrudView` class attributes use `cv_` prefix
- View keys match CRUD operations: `list`, `detail`, `create`, `update`, `delete`, `workflow`, `manage`
- Permission mapping: list/detail→view, create→add, update→change, delete→delete
- Workflow transition methods use `wf_` prefix
- Line length: 120 characters (ruff)
- Quote style: double quotes
- Build system: hatchling
- Version management: bump-my-version (syncs pyproject.toml, `__init__.py`, docs, README)
- Until 1.0.0 ships, a change that adds a `### Breaking` entry to `CHANGELOG.md` also updates `docs/migrating-1.0.md`.
