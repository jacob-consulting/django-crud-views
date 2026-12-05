---
last_mapped_commit: 2f390b547a4b96f95518d50d3b2c92e1a117ee29
last_mapped_at: 2026-12-05
---
# External Integrations

**Analysis Date:** 2026-12-05

## APIs & External Services

**Django host and extensions:**
- The package integrates through host Django apps, models, URLs, templates and settings, rather than a hosted CRUD API (`src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/views/`, `src/crud_views/lib/settings.py`).
- Six apps ship together: core `crud_views`, property-grid `crud_views_object_detail`, FSM `crud_views_workflow`, inheritance `crud_views_polymorphic`, object auth `crud_views_guardian`, and opt-in navigation `crud_views_experimental` (`pyproject.toml`). Extras supply dependencies; hosts enable apps separately (`examples/bootstrap5/project/settings.py`).
- django-crispy-forms/crispy-bootstrap5 render layouts, buttons and table formsets (`src/crud_views/lib/crispy/`). Client: Python imports; auth: not applicable.
- django-tables2/django-filter implement lists/filter forms (`src/crud_views/lib/views/list.py`). Client: Python imports; auth: host request/Django user.
- django-fsm-2 integrates transitions, validation and transactional execution; django-fsm-2-admin is declared by the workflow extra (`src/crud_views_workflow/lib/mixins.py`, `src/crud_views_workflow/lib/execution.py`, `pyproject.toml`). Client: `django_fsm`; auth: host/transition permission checks.
- django-polymorphic provides type selection and model-specific forms (`src/crud_views_polymorphic/lib/create_select.py`, `src/crud_views_polymorphic/lib/create.py`). Client: `polymorphic`; auth: Django permissions.
- django-guardian supplies per-object checks and filtered listings (`src/crud_views_guardian/lib/permissions.py`, `src/crud_views_guardian/lib/views.py`). Client: `guardian`; auth: Django backends, no external token.
- django-ordered-model supplies core ordered-view operations (`src/crud_views/lib/ordered.py`, `src/crud_views/lib/views/action_ordered.py`). Client: `ordered_model`; auth: host permission policy.
- Integrate through the documented public surfaces: stable settings are host Django settings, while `crud_views_settings` is an internal singleton. Stable/provisional/internal declarations and the template-tag catalogue define the supported extension boundaries; dependency imports carry no public API promise (`docs/development/stability.md`, `docs/reference/settings.md`, `docs/reference/template_tags.md`).
- The host supplies a site base and a CRUD layout selected by `CRUD_VIEWS_EXTENDS` (or per-ViewSet/per-view overrides). Provide the seven documented layout blocks, especially `cv_content`, and explicitly render `cv_css`, `cv_config`, `cv_js` and `cv_messages`. W111 warns only when the configured global fallback's readable literal Django inheritance chain demonstrably lacks `cv_content`; it is not a universal template audit (`docs/reference/templates.md`, `src/crud_views/lib/settings.py`, `tests/test1/test_base_template_docs.py`, `tests/test1/test_settings_checks.py`).

**Browser assets and bundling:**
- The example loads Bootstrap 5.3.3 from jsDelivr, Font Awesome 6.7.2 from cdnjs and jQuery 3.7.1 from code.jquery.com, with integrity attributes. These are example host choices, not Python package pins (`examples/bootstrap5/project/templates/project/base.html`). Auth: none.
- Asset registration accepts local static paths/external URLs and integrity/crossorigin metadata; the registry itself makes no CDN requests (`src/crud_views/lib/assets.py`).
- `cv_config` emits request configuration as CSP-safe DOM data attributes and supplies the modal shell; render it before `cv_js`. Host-owned Bootstrap/browser assets and optional theme adapters remain separate from package asset emission (`docs/reference/templates.md`, `docs/reference/settings.md`, `src/crud_views/static/crud_views/js/adapters.js`).
- Optional django-pipeline integration supplies lazy local sources through `cv_sources()`; external URLs remain emitted separately. Keep sources lazy until app initialization completes (`src/crud_views/lib/pipeline.py`). Auth: none.
- Generic extension vendoring uses stdlib `urllib.request` to download configured upstream assets into project static directories and writes a version stamp. No service is hardcoded and no authentication is built in (`src/crud_views/lib/vendor.py`).
- Documentation loads Mermaid 11.4.1 from jsDelivr (`mkdocs.yml`, `docs/js/mermaid-init.js`).

**Infrastructure APIs:**
- Render REST API deploys tagged commits/restarts the public demo (`.github/workflows/demo.yml`). Client: curl against `https://api.render.com/v1`; auth: GitHub Actions secret `RENDER_API_KEY`; service selector: `RENDER_SERVICE_ID`.
- PyPI receives built distributions through trusted publishing/OIDC (`.github/workflows/publish.yml`). Client: pypa publishing action; auth: `id-token: write` in the `pypi` environment.
- Codecov receives per-Python/per-Django XML reports (`.github/workflows/tests.yml`, `.github/workflows/publish.yml`, `codecov.yml`). Client: Codecov action; auth: GitHub Actions secret `CODECOV_TOKEN`.

## Data Storage

**Databases:**
- Hosts own Django `DATABASES`; no managed database provider or required server database is declared (`pyproject.toml`, `src/crud_views/lib/viewset/__init__.py`).
  - Connection: host Django settings, not a mandatory package database environment variable.
  - Client: Django ORM. Nested/Guardian authorization and workflow execution account for aliases (`src/crud_views/lib/ancestor_db.py`, `src/crud_views_guardian/lib/views.py`, `src/crud_views_workflow/lib/execution.py`).
- Workflow history uses a shipped Django model with a generic content-type/object-PK reference, actor FK, timestamp, states and JSON data; enabling workflow requires migrations (`src/crud_views_workflow/models.py`, `src/crud_views_workflow/migrations/`).
- Tests configure two in-memory SQLite aliases; the local example uses `db.sqlite3` (`tests/test1/conftest.py`, `examples/bootstrap5/project/settings.py`).
- Render example SQLite is ephemeral and migrated/seeded each boot; the workflow restarts the service daily to reset data (`render.yaml`, `.github/workflows/demo.yml`).

**File Storage:**
- Django discovers package templates/static assets; hosts choose storage backends. No S3/GCS SDK is declared (`src/crud_views/lib/assets.py`, `pyproject.toml`).
- The demo uses FileSystemStorage and WhiteNoise CompressedManifestStaticFilesStorage (`examples/bootstrap5/project/settings_demo.py`).
- Vendored extension assets must target a project directory on `STATICFILES_DIRS`, not an installed package directory (`src/crud_views/lib/vendor.py`).

**Caching:**
- No shared cache service is required (`pyproject.toml`). Filter/session persistence uses the host session setup and configurable session data key (`src/crud_views/lib/settings.py`, `src/crud_views/lib/views/mixins.py`).
- Guardian reuses ObjectPermissionChecker on the supplied user instance; this is user-lifetime process state, not distributed permission invalidation (`src/crud_views_guardian/lib/permissions.py`).
- Demo write-rate counters use LocMemCache with one Gunicorn worker (`examples/bootstrap5/project/settings_demo.py`, `render.yaml`).

## Authentication & Identity

**Auth Provider:**
- Django supplies users/model permissions; hosts configure middleware, login URLs, sessions and CSRF (`src/crud_views/lib/view/base.py`, `examples/bootstrap5/project/settings.py`).
- Guardian hosts enable `guardian.backends.ObjectPermissionBackend` alongside ModelBackend; the example sets `ANONYMOUS_USER_NAME = None` (`examples/bootstrap5/project/settings.py`, `src/crud_views_guardian/lib/permissions.py`).
- Workflow audit actors reference `settings.AUTH_USER_MODEL`; no independent user store exists (`src/crud_views_workflow/models.py`).
- No external login/OAuth SDK is declared; PyPI OIDC is a CI publishing mechanism (`pyproject.toml`, `.github/workflows/publish.yml`).

## Monitoring & Observability

**Error Tracking:**
- No hosted error-tracking SDK is declared (`pyproject.toml`). Django system checks validate core/extension integration (`src/crud_views/checks.py`, `src/crud_views_guardian/checks.py`, `src/crud_views_workflow/checks.py`).

**Logs:**
- Standard Python logging covers deletion and experimental-navigation diagnostics (`src/crud_views/lib/views/delete.py`, `src/crud_views_experimental/navigation/_diagnostics.py`). Hosts own handlers; the example explicitly configures `crud_views.experimental.navigation` (`examples/bootstrap5/project/settings.py`).
- Optional access traces/manage pages expose local authorization diagnostics, not external telemetry (`src/crud_views/lib/access_trace.py`, `src/crud_views/lib/views/manage.py`). Public demo settings disable manage access tracing (`examples/bootstrap5/project/settings_demo.py`).
- Codecov is CI coverage reporting, not runtime monitoring (`codecov.yml`, `.github/workflows/tests.yml`).

## CI/CD & Deployment

**Hosting:**
- Downstream Django projects own production deployment; the distribution publishes to PyPI (`pyproject.toml`, `.github/workflows/publish.yml`).
- Render hosts the included example using Python 3.13, Django 6.1, Gunicorn, WhiteNoise and `/login/` health checks; automatic push deployment is disabled (`render.yaml`).
- Read the Docs builds MkDocs using Python 3.12/Ubuntu 24.04 and hashed docs requirements (`.readthedocs.yaml`, `docs/requirements.txt`, `mkdocs.yml`).
- Local tunnel tooling uses Docker Compose through `task cf`; `dev/.env` and `dev/.env.example` exist for tunnel configuration. Their contents are excluded from this audit (`taskfile.yaml`).

**CI Pipeline:**
- GitHub Actions selects Python 3.12/3.13/3.14/3.15 across Django 4.2/5.2/6.0/6.1; nox skips 4.2/Python 3.14+. Core suites test installed distributions with request-access recording off and on; example suites run independently (`.github/workflows/tests.yml`, `noxfile.py`).
- Lint checks Ruff, wheel/sdist allowlists, navigation distribution contents and real GNU gettext (`.github/workflows/lint.yml`, `noxfile.py`). JS CI runs `npm test`; docs CI checks navigation and strict MkDocs builds (`.github/workflows/js.yml`, `.github/workflows/docs.yml`).
- README startup smoke tests cover Ubuntu/macOS/Windows on Python 3.13 (`.github/workflows/readme-examples.yml`).
- Advisory downstream checks run Tabler/CoreUI repositories against the selected local core checkout on Python 3.13/Django 6.1; provenance assertions prevent accidentally testing a published core (`.github/workflows/downstream.yml`).
- App-developer integration contracts have tests for public re-exports, explicit API tiers, the template-tag catalogue, base-template recipes and migration-guide navigation. PyYAML is a test-extra dependency; documentation navigation checks also run directly under unittest in docs CI (`tests/test1/test_public_api_surface.py`, `tests/test1/test_stability_doc.py`, `tests/test1/test_template_tag_catalogue.py`, `tests/test1/test_base_template_docs.py`, `tests/docs_navigation.py`, `pyproject.toml`, `.github/workflows/docs.yml`).
- Tag publication waits for Python tests, docs and lint/i18n, builds/validates artifacts and publishes via trusted publishing (`.github/workflows/publish.yml`).
- Declared minimums live in `pyproject.toml`; focused `crispy_floor`/`manage_report_floor` nox gates are not selected in current CI. Comprehensive direct-floor CI and the documented Bootstrap target belong to Phase 07.2/STAB-05; ordinary matrix selection is not minimum-version coverage (`noxfile.py`, `.github/workflows/tests.yml`, `.planning/ROADMAP.md`).

## Environment Configuration

**Required env vars:**
- Core library: none universally required; configure Django settings including `CRUD_VIEWS_EXTENDS`, apps and middleware (`src/crud_views/lib/settings.py`, `examples/bootstrap5/project/settings.py`).
- Render demo: `SECRET_KEY` is required; `RENDER_EXTERNAL_HOSTNAME` drives hosts/CSRF origins. Platform configuration also supplies `DJANGO_SETTINGS_MODULE`, `PYTHON_VERSION` and `PORT` (`examples/bootstrap5/project/settings_demo.py`, `render.yaml`).
- Demo operations: `RENDER_API_KEY`, `RENDER_SERVICE_ID`, repository variable `DEMO_URL` (`.github/workflows/demo.yml`). Coverage upload: `CODECOV_TOKEN` (`.github/workflows/tests.yml`).
- Local tunnel hostname: optional `DEV_TUNNEL_HOSTNAME` (`examples/bootstrap5/project/settings.py`).
- Verification controls: `CV_ACCESS_RECORD_REQUESTS`, `CV_I18N_REAL`; manual `manage_report_floor` requires a fresh `CV_MANAGE_SCHEMA_EXPORT_DIR`. These are test controls, not production credentials (`noxfile.py`).

**Secrets location:**
- GitHub Actions secrets hold Render/Codecov authentication; Render generates the demo Django secret (`.github/workflows/demo.yml`, `.github/workflows/tests.yml`, `render.yaml`).
- Hosts own production secrets. Local `dev/.env` exists; its contents are not read/reproduced (`taskfile.yaml`).

## Webhooks & Callbacks

**Incoming:**
- No third-party webhook receiver is supplied; host URLconfs mount generated Django ViewSet routes (`src/crud_views/lib/viewset/__init__.py`, `examples/bootstrap5/project/urls.py`).
- Modal requests use `X-CV-Modal`, partial HTML and a success `X-CV-Redirect` header; these are same-application browser interactions (`src/crud_views/static/crud_views/js/modal.js`, `src/crud_views/lib/views/mixins.py`).

**Outgoing:**
- No automatic third-party business-event webhook is configured (`pyproject.toml`, `src/crud_views_workflow/lib/execution.py`).
- Browser hooks include `cv:modal:loaded`/`cv:modal:unload` CustomEvents (`src/crud_views/static/crud_views/js/modal.js`). Vendor downloads and CI Render/PyPI/Codecov calls are explicit external-network boundaries (`src/crud_views/lib/vendor.py`, `.github/workflows/demo.yml`, `.github/workflows/publish.yml`).

---

*Integration audit: 2026-12-05*
