---
last_mapped_commit: d90536802061b2b110b4dbca22f40759b9253cd9
last_mapped_at: 2026-12-26
---
# External Integrations

**Analysis Date:** 2026-12-26

## APIs & External Services

**Django and extension libraries**

- Consumer Django projects supply ORM models, URLs, request users, templates, messages, and settings. A ViewSet registers Django class-based views and generates their routes (`src/crud_views/lib/view/base.py`, `src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/settings.py`).
- django-tables2 (`django_tables2`) provides table rendering, ordering, and pagination. `ListViewTableMixin` passes the hosting view, defaults to ten rows per page, and the stock header uses effective ordering for the sorting icon and `aria-sort` (`src/crud_views/lib/views/mixins.py`, `src/crud_views/lib/table/table.py`, `src/crud_views/templates/crud_views/table/bootstrap5.html`, `docs/reference/list_view.md`). django-filter (`django_filters`) supplies list filtering and integrates with crispy filter forms and optional session persistence (`src/crud_views/lib/views/mixins.py`).
- `LinkChildColumn`, `LinkDetailColumn`, and `UUIDLinkDetailColumn` check the destination by default using `table.view.request.user`. They evaluate known ancestors, destination permission, and state. A refused detail link leaves the ID readable. A refused child link renders an empty cell or a disabled label according to the target. For a nested detail link, the immediate parent comes from the existing request guard. A caller-owned `linkify` callback can explicitly call `check_link_access`; a built-in column can use `check_access=False` while the destination retains its request authorization (`src/crud_views/lib/table/columns.py`, `src/crud_views/lib/link_access.py`, `src/crud_views/templates/crud_views/columns/child_disabled.html`, `docs/reference/list_view.md`, `docs/reference/link_access.md`).
- Checked child cells isolate the template and context for each render. The stock `as_values()` behavior documented for django-tables2 2.5.3 and 3.0.1 keeps the child label on allow and disable and exports an empty cell on hide. Validate application-specific overrides against the desired export output (`src/crud_views/lib/table/columns.py`, `tests/test1/test_table_link_access.py`, `docs/reference/list_view.md`).
- django-crispy-forms (`crispy_forms`) and crispy-bootstrap5 render form layouts, formsets, workflow forms, and filter controls with the host's configured template pack (`src/crud_views/lib/crispy/`, `src/crud_views/lib/formsets/`, `src/crud_views_workflow/lib/views.py`, `examples/bootstrap5/project/settings.py`).
- The `workflow` extra supplies django-fsm-2 (`django_fsm`) and its admin integration. Consumer models may opt into `ConcurrentTransitionMixin`; a concurrent-save refusal becomes a `ValidationError` with code `concurrent_transition`, which the workflow view displays after a scoped reload (`pyproject.toml`, `src/crud_views_workflow/lib/execution.py`, `src/crud_views_workflow/lib/views.py`, `docs/reference/workflow_view.md`).
- The `polymorphic` extra uses `polymorphic` and Django content types for the create type picker and subclass forms. The `ordered` extra uses `ordered_model` for up/down actions (`pyproject.toml`, `src/crud_views_polymorphic/lib/`, `src/crud_views/lib/views/action_ordered.py`).

**Themes and browser assets**

- The Bootstrap example loads Bootstrap 5.3.3 via jsDelivr, Font Awesome 6.7.2 via cdnjs, and jQuery 3.7.1 via code.jquery.com for formsets. Hosts own these framework and icon assets (`examples/bootstrap5/project/templates/project/base.html`, `src/crud_views/lib/icons.py`).
- Theme apps precede core in `INSTALLED_APPS` and replace same-name templates. Register browser namespace, tooltip placements, and data prefix at startup via `register_js_namespace`, `register_tooltip_placements`, and `register_data_prefix`. Theme styling can use the icon and button-class registries, label-mode defaults, and CSS tokens (`docs/reference/theme.md`, `src/crud_views/lib/__init__.py`, `src/crud_views/lib/js_config.py`, `src/crud_views/lib/button_classes.py`, `src/crud_views/lib/view/label_mode.py`).
- Asset registration supports local staticfiles paths and external URLs with integrity and crossorigin metadata. Optional `django-pipeline` integration exposes lazy local source lists via `cv_sources('js')` and `cv_sources('css')`. `CRUD_VIEWS_ASSETS_BUNDLED` controls direct local emission (`src/crud_views/lib/assets.py`, `src/crud_views/lib/pipeline.py`, `src/crud_views/lib/settings.py`). The vendoring helper downloads declared files to project-owned static directories and records their version (`src/crud_views/lib/vendor.py`).
- The docs and README link the Bootstrap, CoreUI, and Tabler demos. The Bootstrap example's `/theming/` gallery serves the captures from `docs/assets/theming/` through Django staticfiles; provenance lives in `examples/bootstrap5/theming/CAPTURES.md` (`README.md`, `docs/index.md`, `docs/getting_started/demo.md`, `examples/bootstrap5/project/settings.py`, `examples/bootstrap5/theming/templates/theming/index.html`).
- MkDocs uses the Read the Docs theme and awesome-pages navigation. Diagrams load Mermaid 11.4.1 via jsDelivr (`mkdocs.yml`, `docs/.pages`, `docs/js/mermaid-init.js`).

## Data Storage

**Databases**

- Consumers choose the database through `DATABASES`; the library uses Django's ORM. Core and Guardian ViewSets use the model's `_default_manager` when constructing their default scope. Guardian preserves an explicitly supplied queryset. The model's manager order or `Meta.default_manager_name` selects the default (`pyproject.toml`, `src/crud_views/lib/viewset/__init__.py`, `src/crud_views_guardian/lib/viewset.py`, `docs/reference/querysets.md`).
- `WorkflowInfo` stores actor, transition, states, timestamp, comment, JSON data, and a generic object reference. The engine saves the target and adds its history in one transaction on the selected write alias. A refused save rolls back that transaction (`src/crud_views_workflow/models.py`, `src/crud_views_workflow/migrations/`, `src/crud_views_workflow/lib/execution.py`).
- Guardian persists grants in its own Django models (`src/crud_views_guardian/lib/viewset.py`, `src/crud_views_guardian/lib/permissions.py`). Nested ancestor authorization has an explicit default-database boundary (`src/crud_views/lib/ancestor_db.py`). The examples use SQLite, and tests configure in-memory default and shard databases (`examples/bootstrap5/project/settings.py`, `tests/test1/conftest.py`).

**File storage**

- The host supplies Django file and staticfiles storage. Package-local templates and assets ship inside the wheel; the demo collects production static assets with WhiteNoise's `CompressedManifestStaticFilesStorage` and uses local `FileSystemStorage` for files (`pyproject.toml`, `src/crud_views/static/`, `render.yaml`, `examples/bootstrap5/project/settings_demo.py`).

**Caching**

- Django sessions store ViewSet UI and filter state. The demo uses `LocMemCache` for rate limits and runs one Gunicorn worker (`src/crud_views/lib/session.py`, `src/crud_views/lib/views/mixins.py`, `examples/bootstrap5/project/settings_demo.py`, `render.yaml`).
- Guardian's `ObjectPermissionChecker` lives on the supplied Python user instance. Built-in links, row actions, and ancestor checks reuse direct and group grants for each object as those grants load. Per-destination permission and state still run separately, and a new normal request receives a fresh checker. Guardian queryset filtering remains independent of this checker (`src/crud_views_guardian/lib/permissions.py`, `src/crud_views_guardian/lib/ancestors.py`, `src/crud_views_guardian/lib/viewset.py`, `tests/test1/test_table_link_access.py`, `docs/reference/guardian.md`).

## Authentication & Identity

- Django auth supplies `request.user`, model permissions, and permission mixins. Nested ViewSets apply their configured ancestor policy (`src/crud_views/lib/view/base.py`, `src/crud_views/lib/ancestor_policy.py`, `src/crud_views/lib/ancestors.py`).
- Use `cv_check_request(self)` for project permission rules. Dispatch calls it once when reached, after ancestor admission and before the handler, including on OPTIONS and unsupported methods. Return `super().cv_check_request()` on success, return an HTTP response to stop, or raise `PermissionDenied` or `Http404`. Boolean returns are invalid. Link checks run separately (`src/crud_views/lib/view/base.py`, `docs/reference/permissions_and_access.md`, `tests/test1/test_check_request.py`).
- Plain views and Guardian lists without a nested parent gate check overridden `cv_action_enabled()` after the project check on supported methods except OPTIONS. Core permission-required views and nested Guardian collections with the parent mixin check state before the project check. Guardian object views check permission and state on every `get_object()`, including lookups inside the project check (`src/crud_views/lib/view/base.py`, `src/crud_views_guardian/lib/mixins.py`, `docs/reference/permissions_and_access.md`).
- Core and Guardian collection links can use an application role on the supplied parent. Guardian lists delegate to `cv_has_access_for_parent` after admission. Nested Guardian creates use `cv_create_has_access` instead. Neither hook authorizes a request or filters rows (`src/crud_views_guardian/lib/mixins.py`, `src/crud_views_guardian/lib/views.py`, `docs/reference/guardian.md`).
- The `guardian` extra adds django-guardian object checks and filtered querysets. Test and sample settings install `guardian.backends.ObjectPermissionBackend` alongside Django's model backend. Guardian policies cover global permission fallbacks and anonymous behavior (`pyproject.toml`, `src/crud_views_guardian/lib/viewset.py`, `src/crud_views_guardian/lib/views.py`, `tests/test1/conftest.py`, `examples/bootstrap5/project/settings.py`, `docs/reference/guardian.md`).

## Monitoring & Observability

- Django system checks validate settings, ViewSets, assets, templates, and Guardian configuration. Python logging follows host configuration (`src/crud_views/checks.py`, `src/crud_views_guardian/checks.py`, `src/crud_views/lib/exceptions.py`, `examples/bootstrap5/project/settings.py`).
- For project checks that require all registrations, call `crud_views.checks.url_configuration_loaded()` before `ViewSet.registered()`. Stop the check if the root URLconf is missing or traversal fails. During URLconf import, traversal can succeed while registration is incomplete. Guardian composition and bulk checks inspect available registrations even when traversal fails (`src/crud_views/checks.py`, `src/crud_views_guardian/checks.py`, `docs/reference/check_ids.md`).
- `ViewSet.registered()` loads no URLs. Its tuple preserves registration order and fixes membership, including subclasses. Each ViewSet retains its live `get_all_views()` mapping (`src/crud_views/lib/viewset/__init__.py`, `tests/test1/test_project_checks.py`, `tests/test1/test_viewset_registry.py`).
- Experimental navigation exposes call-time diagnostics through `crud_views.experimental.navigation`. Manage views and access traces provide application-level developer diagnostics (`src/crud_views_experimental/navigation/_diagnostics.py`, `src/crud_views/lib/views/manage.py`, `src/crud_views/lib/access_trace.py`).
- In `cv_access` traces, a decisive project check appears as `custom_gate` with `how="cv_check_request"`. A return of `None` adds no hook step. Framework state checks produce separate `action_state` steps (`src/crud_views/lib/access_trace_runner.py`, `docs/reference/manage.md`).
- Codecov receives matrix XML coverage from CI and release tests. Application-level error tracking is host-owned (`.github/workflows/tests.yml`, `.github/workflows/publish.yml`, `codecov.yml`, `pyproject.toml`).

## CI/CD & Deployment

**Hosting**

- GitHub Actions publishes version tags to PyPI with trusted publishing and the `pypi` environment. The publish job depends on the release Python matrix, docs build, and lint, then builds and validates both archives (`.github/workflows/publish.yml`, `scripts/check_dist.py`).
- Read the Docs builds from the MkDocs configuration and docs requirements. A separate CI check builds docs in strict mode and validates navigation (`.readthedocs.yaml`, `mkdocs.yml`, `docs/requirements.txt`, `.github/workflows/docs.yml`).
- The Render Blueprint controls the public Bootstrap example deployment. GitHub Actions requests release-tag deploys and scheduled demo resets through the Render API and smoke-checks login and admin (`render.yaml`, `.github/workflows/demo.yml`).

**CI pipeline**

- Main push and PR checks run library and example matrices, a dedicated installed-package runtime-floor job, JS unit tests, Ruff, distribution and navigation checks, and gettext checks. README setup is tested on Linux, macOS, and Windows (`.github/workflows/tests.yml`, `.github/workflows/js.yml`, `.github/workflows/lint.yml`, `.github/workflows/readme-examples.yml`, `noxfile.py`).
- The advisory downstream workflow tests CoreUI and Tabler with Python 3.13 and Django 6.1 against the selected local core checkout and verifies installed core provenance. It runs on matching PR paths, weekly, and by manual dispatch (`.github/workflows/downstream.yml`).
- Tools and docs workflows install with `--require-hashes --only-binary :all:`. Update each `.in` source and regenerate its `.txt` requirements (`.github/requirements/ci.in`, `.github/requirements/ci.txt`, `docs/requirements.in`, `docs/requirements.txt`).

## Environment Configuration

**Settings and environment variables**

- Reusable package configuration is through host Django settings (`src/crud_views/lib/settings.py`). Render selects `DJANGO_SETTINGS_MODULE`, generates `SECRET_KEY`, and supplies `RENDER_EXTERNAL_HOSTNAME` and `PORT` (`render.yaml`, `examples/bootstrap5/project/settings_demo.py`).
- CI uses secrets `CODECOV_TOKEN`, `RENDER_API_KEY`, and `RENDER_SERVICE_ID`; deployment smoke checks use the repository variable `DEMO_URL`. PyPI authentication uses the GitHub OIDC identity (`.github/workflows/tests.yml`, `.github/workflows/demo.yml`, `.github/workflows/publish.yml`).
- Test controls include `CV_ACCESS_RECORD_REQUESTS`, `CV_I18N_REAL`, and `CV_MANAGE_SCHEMA_EXPORT_DIR` (`noxfile.py`). Downstream provenance uses `CRUD_VIEWS_SPEC`, `CORE_CHECKOUT`, `CORE_SHA`, `PR_HEAD_SHA`, and `NOX_ENVDIR` (`.github/workflows/downstream.yml`).

## Webhooks & Callbacks

**Incoming**

- GitHub events drive testing, release, and demo automation (`.github/workflows/tests.yml`, `.github/workflows/publish.yml`, `.github/workflows/demo.yml`). Browser modals and formsets call host Django endpoints. Invalid modal forms return 422 and successful submissions return 204 with `X-CV-Redirect` (`src/crud_views/lib/views/mixins.py`, `src/crud_views/lib/formsets/mixins.py`).

**Outgoing**

- The deployment workflow calls Render and polls the configured demo URL. The vendoring helper downloads declared assets, and the browser loads CDN assets selected by the host (`.github/workflows/demo.yml`, `src/crud_views/lib/vendor.py`, `examples/bootstrap5/project/templates/project/base.html`).
- Consumers can schedule external side effects in `cv_on_commit()`. Workflow views pass `context['workflow_info']` to the hook on the selected database alias after commit, and expose `on_transition()` for database follow-ups inside the transaction (`src/crud_views/lib/view/base.py`, `src/crud_views_workflow/lib/views.py`).

---

*Integration audit: 2026-12-26*
