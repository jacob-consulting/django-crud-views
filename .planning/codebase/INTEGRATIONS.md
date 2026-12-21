---
last_mapped_commit: d7ccbe432b8f85a12713c7d02024cd793a77759d
last_mapped_at: 2026-12-21
---
# External Integrations

**Analysis Date:** 2026-12-21

## APIs & External Services

**Application integrations:**
- Host Django project — ORM models, CBVs, URL routing, templates, messages and settings; no hosted CRUD API or API credential is required (`src/crud_views/lib/view/base.py`, `src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/settings.py`).
- django-tables2 and django-filter — table rendering and queryset filtering (`src/crud_views/lib/table/`, `src/crud_views/lib/views/mixins.py`).
  - SDK/Client: `django_tables2`, `django_filters`; required runtime dependencies (`pyproject.toml`).
  - Auth: host Django request user, no service token.
- django-crispy-forms and crispy-bootstrap5 — layouts and form controls (`src/crud_views/lib/crispy/`, `src/crud_views/lib/formsets/`).
  - SDK/Client: `crispy_forms`; host chooses the template pack (`examples/bootstrap5/project/settings.py`).
  - Auth: not applicable.
- django-fsm-2 / django-fsm-2-admin — optional workflow state transitions and administration (`src/crud_views_workflow/lib/views.py`, `src/crud_views_workflow/lib/execution.py`).
  - SDK/Client: `django_fsm`; install `workflow` extra and activate the workflow app (`pyproject.toml`).
  - Auth: Django permissions and transition checks, no remote credentials.
  - Opt into `ConcurrentTransitionMixin` on the model for conflict detection. On a conflict during the engine's save, `run_transition()` raises Django `ValidationError` with code `concurrent_transition`, and workflow views reload the scoped object and display the refusal (`src/crud_views_workflow/lib/execution.py`, `src/crud_views_workflow/lib/views.py`, `docs/reference/workflow_view.md`).
- django-polymorphic — optional typed CRUD and content-type selection (`src/crud_views_polymorphic/lib/create_select.py`, `src/crud_views_polymorphic/lib/utils.py`).
  - SDK/Client: `polymorphic`; install `polymorphic` extra (`pyproject.toml`).
  - Auth: Django permissions.
- django-ordered-model — optional ordering actions (`src/crud_views/lib/ordered.py`, `src/crud_views/lib/views/action_ordered.py`).
  - SDK/Client: `ordered_model`; install `ordered` extra (`pyproject.toml`).
  - Auth: configured action permissions.

**Themes and browser assets:**
- `README.md` and `docs/index.md` link illustrated previews to the live Bootstrap 5, CoreUI and Tabler Render demos. Demo account details and hosted version caveats live in `docs/getting_started/demo.md`. The Bootstrap example's `/theming/` gallery serves local captures for the companion themes, with capture provenance in `examples/bootstrap5/theming/CAPTURES.md` and links in `examples/bootstrap5/theming/templates/theming/index.html`.
- Bootstrap — stock theme and component adapter namespace; example loads Bootstrap 5.3.3 from jsDelivr (`src/crud_views/static/crud_views/js/adapters.js`, `examples/bootstrap5/project/templates/project/base.html`).
- Font Awesome — stock semantic icons use `fas:`/`far:` identifiers; example loads 6.7.2 from cdnjs (`src/crud_views/lib/icons.py`, `examples/bootstrap5/project/templates/project/base.html`).
- jQuery — example loads 3.7.1 from code.jquery.com for formsets; core pages do not require it (`examples/bootstrap5/project/templates/project/base.html`).
- External URLs can be registered as `Asset` values with SRI/crossorigin metadata; local paths resolve through Django staticfiles storage (`src/crud_views/lib/assets.py`).
- Theme apps precede core in `INSTALLED_APPS` and replace same-name `crud_views/` templates; omitted overrides use stock templates (`docs/reference/theme.md`, `src/crud_views/templates/`).
- Startup browser registration uses `register_js_namespace`, `register_tooltip_placements`, `register_data_prefix` exported from `crud_views.lib`; this is startup configuration, not concurrent theme switching (`src/crud_views/lib/__init__.py`, `src/crud_views/lib/js_config.py`, `src/crud_views/lib/data_prefix.py`).
- Theme icons, class defaults and label-mode floors use dedicated registries; six `--cv-*` CSS tokens preserve Bootstrap fallback chains (`src/crud_views/lib/icons.py`, `src/crud_views/lib/button_classes.py`, `src/crud_views/lib/view/label_mode.py`, `docs/reference/theme.md`).
- Theme button emphasis is Presentation-tier guidance: repeated list/card actions are unfilled at rest, and each container declares at most one semantic primary action, with none allowed. Preserve the lead card action's distinct primary outline; Bootstrap hover/focus/active states may fill outlines. Filled buttons belong to page-level regions, with the stock bulk toolbar explicitly using filled action variants. This guidance has no system-check enforcement (`docs/reference/buttons.md`, `src/crud_views/lib/button_classes.py`).
- django-pipeline — optional bundling; `cv_sources('js'/'css')` returns lazy local registry paths, excluding CDN assets; `CRUD_VIEWS_ASSETS_BUNDLED` controls direct local emission (`src/crud_views/lib/pipeline.py`, `src/crud_views/lib/settings.py`).
- Vendoring helper — extension commands may download declared files through `urllib.request` into project-owned static directories and stamp the version (`src/crud_views/lib/vendor.py`).

**Documentation:**
- Read the Docs is the documented hosting target; MkDocs uses its theme plus awesome-pages navigation (`.readthedocs.yaml`, `mkdocs.yml`, `docs/.pages`, `pyproject.toml`).
- Mermaid 11.4.1 loads from jsDelivr for diagrams (`mkdocs.yml`, `docs/js/mermaid-init.js`).

## Data Storage

**Databases:**
- Consumer-selected Django database; no server or database driver is imposed by core (`pyproject.toml`, `src/crud_views/lib/viewset/__init__.py`).
  - Connection: host `DATABASES`; no package database env var (`src/crud_views/lib/settings.py`).
  - Client: Django ORM/model/queryset APIs (`src/crud_views/lib/views/`, `src/crud_views/lib/ancestors.py`).
  - Top-level and nested `ViewSet.get_queryset()` start from `Model._default_manager`. Guardian uses the same default when `get_objects_for_user()` receives no explicit queryset. Choose the default through model manager order or `Meta.default_manager_name` (`src/crud_views/lib/viewset/__init__.py`, `src/crud_views_guardian/lib/viewset.py`, `docs/reference/querysets.md`).
- `WorkflowInfo` stores actor, transition, old and new state, timestamp, comment, JSON data and a generic object reference. The transition engine saves the target and writes its history within the same transaction on the selected write alias, so a save conflict leaves no audit record for the refused transition (`src/crud_views_workflow/models.py`, `src/crud_views_workflow/migrations/`, `src/crud_views_workflow/lib/execution.py`).
- Guardian object permissions use its database models and checker APIs (`src/crud_views_guardian/lib/viewset.py`, `src/crud_views_guardian/lib/permissions.py`).
- Examples use SQLite; tests configure default and shard in-memory SQLite databases (`examples/bootstrap5/project/settings.py`, `tests/test1/conftest.py`).
- Nested ancestor authorization has an explicit default-database boundary; inspect the guard before attempting sharded nested ViewSets (`src/crud_views/lib/ancestor_db.py`).

**File Storage:**
- The example maps the `theming` static prefix directly to the four canonical images in `docs/assets/theming/` through `examples/bootstrap5/project/settings.py::STATICFILES_DIRS`; MkDocs consumes those same images from `docs/reference/theme.md`. Keep capture notes in `examples/bootstrap5/theming/CAPTURES.md`, outside the exported image directory.
- Host Django storage/staticfiles backends; package assets/templates ship in the distribution (`src/crud_views/static/`, `pyproject.toml`).
- Demo uses `FileSystemStorage` and WhiteNoise `CompressedManifestStaticFilesStorage` with collected static assets (`examples/bootstrap5/project/settings_demo.py`, `render.yaml`).
- Vendored files belong in a project directory on `STATICFILES_DIRS`, not installed package directories (`src/crud_views/lib/vendor.py`).
- No cloud storage SDK is declared (`pyproject.toml`).

**Caching:**
- Host Django sessions persist per-ViewSet UI/filter state (`src/crud_views/lib/session.py`, `src/crud_views/lib/views/mixins.py`).
- Guardian checker cache is attached to the supplied user instance; preserve lifetime boundaries when changing permissions (`src/crud_views_guardian/lib/permissions.py`, `src/crud_views_guardian/lib/ancestors.py`).
- Demo rate limits use `LocMemCache`, paired with one Gunicorn worker (`examples/bootstrap5/project/settings_demo.py`, `render.yaml`).
- Redis/Memcached integration: not detected in package dependencies (`pyproject.toml`).

## Authentication & Identity

**Auth Provider:**
- Host Django auth — `request.user`, model permissions and standard permission mixins (`src/crud_views/lib/view/base.py`).
  - Implementation: action-specific permission checks and configurable nested ancestor policy (`src/crud_views/lib/ancestor_policy.py`, `src/crud_views/lib/ancestors.py`).
- Optional django-guardian — object-level permission checks, filtered ViewSets and permission management (`src/crud_views_guardian/lib/viewset.py`, `src/crud_views_guardian/lib/views.py`).
  - SDK/Client: `guardian.core.ObjectPermissionChecker`; test/example settings register `guardian.backends.ObjectPermissionBackend` alongside Django's model backend (`src/crud_views_guardian/lib/permissions.py`, `tests/test1/conftest.py`, `examples/bootstrap5/project/settings.py`).
- External OAuth/OIDC provider or hosted identity SDK: not detected (`pyproject.toml`, `src/crud_views/lib/settings.py`).

## Monitoring & Observability

**Error Tracking:**
- Runtime error-tracking service SDK: not detected (`pyproject.toml`).
- Django system checks validate settings, ViewSets, templates, themes and assets (`src/crud_views/checks.py`, `src/crud_views_guardian/checks.py`).

**Logs:**
- Python logging delegates to host configuration; modules include exceptions, deletion, template tags and label modes (`src/crud_views/lib/exceptions.py`, `src/crud_views/lib/views/delete.py`, `src/crud_views/templatetags/crud_views.py`, `src/crud_views/lib/view/label_mode.py`).
- Experimental navigation uses logger `crud_views.experimental.navigation` and live diagnostics controls (`src/crud_views_experimental/navigation/_diagnostics.py`).
- Example defines `LOGGING`; manage views/access traces provide configurable developer diagnostics (`examples/bootstrap5/project/settings.py`, `src/crud_views/lib/views/manage.py`, `src/crud_views/lib/access_trace.py`).
- Codecov receives per-Python/Django XML reports; `codecov.yml` controls reporting (`.github/workflows/tests.yml`, `.github/workflows/publish.yml`).

## CI/CD & Deployment

**Hosting:**
- PyPI via GitHub Actions trusted publishing/OIDC; publish job uses `pypi` environment and `id-token: write` (`.github/workflows/publish.yml`).
- Read the Docs uses Ubuntu 24.04/Python 3.12 and hashed docs requirements (`.readthedocs.yaml`, `docs/requirements.txt`).
- Render public example uses Python 3.13, Django 6.1 series, Gunicorn, WhiteNoise and ephemeral SQLite; build collects static files and startup migrates/seeds (`render.yaml`, `examples/bootstrap5/project/settings_demo.py`).
- Render API deploys release-tag commits; daily scheduled restart resets demo data, followed by login/admin smoke checks (`.github/workflows/demo.yml`).

**CI Pipeline:**
- Main push/PR checks run installed-package Python/Django matrix suites twice, request recorder off/on, plus examples (`.github/workflows/tests.yml`, `noxfile.py`).
- Dedicated Python 3.12 dependency-floor job runs complete suites at every core/optional minimum, with exact-version/provenance/dependency checks (`.github/workflows/tests.yml`, `noxfile.py`).
- Lint runs Ruff, distribution allowlist/navigation checks and GNU gettext acceptance (`.github/workflows/lint.yml`, `scripts/check_dist.py`, `scripts/check_navigation_dist.py`, `scripts/check_i18n.py`).
- JS CI uses Node 22, locked npm install and Vitest (`.github/workflows/js.yml`, `package-lock.json`).
- Docs build strictly; README setup runs on Linux, macOS and Windows (`.github/workflows/docs.yml`, `.github/workflows/readme-examples.yml`).
- Advisory downstream checks exercise Tabler and CoreUI theme repositories against the selected local core commit with Python 3.13/Django 6.1 and installed-core provenance checks; triggers are source/metadata PR changes, weekly schedule and manual dispatch (`.github/workflows/downstream.yml`).
- Tag publishing waits for Python tests/docs/lint, builds distributions, enforces allowlist and uploads to PyPI (`.github/workflows/publish.yml`).
- Tools/docs install with `--require-hashes --only-binary :all:`; edit `.in` sources and regenerate `.txt` locks (`.github/requirements/ci.in`, `.github/requirements/ci.txt`, `docs/requirements.in`, `docs/requirements.txt`).

## Environment Configuration

**Required env vars:**
- Reusable package: no external-service env vars; configure through host Django settings (`src/crud_views/lib/settings.py`).
- Demo: `DJANGO_SETTINGS_MODULE`, `SECRET_KEY`, `RENDER_EXTERNAL_HOSTNAME`, Render `PORT` select settings, host validation and binding (`examples/bootstrap5/project/settings_demo.py`, `render.yaml`).
- Deployment workflow: `RENDER_API_KEY`, `RENDER_SERVICE_ID`, repository variable `DEMO_URL` (`.github/workflows/demo.yml`).
- Coverage workflow: `CODECOV_TOKEN` (`.github/workflows/tests.yml`).
- Test controls: `CV_ACCESS_RECORD_REQUESTS`, `CV_I18N_REAL`; manual report-floor validation requires `CV_MANAGE_SCHEMA_EXPORT_DIR` (`noxfile.py`).
- Downstream job sets `CRUD_VIEWS_SPEC`, `CORE_CHECKOUT`, `CORE_SHA`, `PR_HEAD_SHA`, `NOX_ENVDIR` to select and verify the core installation (`.github/workflows/downstream.yml`).
- Local tunnel setup references `dev/.env` for environment configuration; contents are not part of this map (`taskfile.yaml`).

**Secrets location:**
- GitHub Actions secrets store coverage/Render workflow credentials; PyPI uses trusted publishing (`.github/workflows/tests.yml`, `.github/workflows/demo.yml`, `.github/workflows/publish.yml`).
- Render generates the demo Django secret as a service environment variable (`render.yaml`).
- Consuming projects own their settings/secrets; core declares no secrets store (`src/crud_views/lib/settings.py`).

## Webhooks & Callbacks

**Incoming:**
- External-service webhook endpoints: none detected; ViewSet routes are Django application views (`src/crud_views/lib/viewset/__init__.py`).
- GitHub events trigger CI/release/deployment automation (`.github/workflows/tests.yml`, `.github/workflows/publish.yml`, `.github/workflows/demo.yml`).
- Browser modal/formset interactions call host Django endpoints; invalid modal forms return 422 and successful submissions return 204 plus `X-CV-Redirect` (`src/crud_views/lib/views/mixins.py`, `src/crud_views/lib/formsets/mixins.py`).

**Outgoing:**
- Demo workflow calls Render deploy/restart endpoints at `https://api.render.com/v1` and polls the configured demo URL (`.github/workflows/demo.yml`).
- Vendoring helper downloads caller-configured files; browsers load host-configured CDN assets (`src/crud_views/lib/vendor.py`, `src/crud_views/lib/assets.py`, `examples/bootstrap5/project/templates/project/base.html`).
- Consumers can register external side effects in `cv_on_commit()`. Workflow views pass `context["workflow_info"]` to this hook on the selected database alias after commit, and expose `on_transition()` for database follow-ups inside the transaction (`src/crud_views/lib/view/base.py`, `src/crud_views_workflow/lib/views.py`).
- Package-level outgoing business webhooks or payment/messaging clients: not detected (`pyproject.toml`, `src/crud_views/lib/`).

---

*Integration audit: 2026-12-21*
