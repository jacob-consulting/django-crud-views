---
last_mapped_commit: 03033f3a7d3164d1d09f435daa7310d324021b6a
last_mapped_at: 2026-12-03
---
# External Integrations

**Analysis Date:** 2026-12-03

## APIs & External Services

**Runtime services:**
- No mandatory remote API SDK is declared in `pyproject.toml`; CRUD operations use Django services and consumer models in `src/crud_views/lib/views/`.
- django-tables2 and django-filter provide local table/filter integration in `src/crud_views/lib/views/list.py` and `src/crud_views/lib/view/meta.py`.
- django-crispy-forms/crispy-bootstrap5 render forms via `src/crud_views/lib/crispy/`; host template-pack settings are demonstrated in `examples/bootstrap5/project/settings.py`.
- Optional django-fsm-2 transitions execute through `src/crud_views_workflow/lib/execution.py`; history records live in `src/crud_views_workflow/models.py`. No remote token is involved.
- Optional django-polymorphic uses Django content types to choose model/form classes in `src/crud_views_polymorphic/lib/utils.py`.
- Optional django-ordered-model backs move actions in `src/crud_views/lib/views/action_ordered.py`; dependencies are in the ordered extra (`pyproject.toml`).

**Browser assets and host UI:**
- Example CDNs: Bootstrap 5.3.3 from jsDelivr, Font Awesome 6.7.2 from cdnjs, jQuery 3.7.1 from code.jquery.com; `examples/bootstrap5/project/templates/project/base.html`.
- Host supplies Bootstrap-compatible components through `cv.adapters`; namespace comes from cv-config, defaulting to bootstrap in `src/crud_views/static/crud_views/js/adapters.js`.
- Asset bundles accept static paths/external URLs with optional integrity/crossorigin metadata; register from app startup with `register_assets` in `src/crud_views/lib/assets.py`.
- Optional django-pipeline integration uses `cv_sources` and `CRUD_VIEWS_ASSETS_BUNDLED`; pipeline delivers local assets and tags retain external entries (`src/crud_views/lib/pipeline.py`, `src/crud_views/lib/assets.py`).
- Local asset inspection uses `cv_assets --external` or JSON output; the optional vendoring helper downloads explicitly configured `VendorSpec` files with Python's `urllib.request` and writes a local version stamp. This does not add a remote SDK or mandatory startup download (`src/crud_views/management/commands/cv_assets.py`, `src/crud_views/lib/vendor.py`).
- Documentation loads Mermaid 11.4.1 from jsDelivr and initializes diagrams with `docs/js/mermaid-init.js`; this is a documentation browser asset, configured in `mkdocs.yml`.

**Experimental navigation:**
- Explicitly install `crud_views_experimental` to register checks and template integration (`src/crud_views_experimental/apps.py`).
- `CRUD_VIEWS_NAVS` selects direct declarations/dotted imports at lookup time; apps can call `register_navigation` (`src/crud_views_experimental/navigation/_integration.py`).
- Example main declaration: `examples/bootstrap5/project/navigation.py`, configured in `examples/bootstrap5/project/settings.py`; richer models/navigation in `examples/bootstrap5/navigation_demo/navigation.py`.
- Resolution uses local host querysets/permissions with no separate service (`src/crud_views_experimental/navigation/_resolver.py`).
- Load the opt-in tree stylesheet explicitly as shown in `examples/bootstrap5/project/templates/project/base.html`; appearance defaults use zero-specificity `:where(...)`, with Bootstrap utility class defaults exposed by `src/crud_views_experimental/apps.py`. Theme/project class slots can replace visual defaults without a new asset service (`src/crud_views_experimental/static/crud_views_experimental/navigation/navigation.css`).
- The real-browser acceptance harness serves source-bound package assets and replays audited cached example CDN assets; `styles-stock`/`styles-theme` test earlier theme CSS against the stock tree template (`tests/browser/experimental-navigation.cjs`, `tests/browser/templates/experimental_navigation/styles.html`). These fixture requests do not introduce a production integration.

**Deployment/control plane:**
- Render REST API deploys release commits and restarts the public demo daily (`.github/workflows/demo.yml`).
  - SDK/Client: workflow curl calls to service deploy/restart endpoints.
  - Auth: GitHub Actions secrets `RENDER_API_KEY`, `RENDER_SERVICE_ID`; repository variable `DEMO_URL` supplies smoke-test target.
- Optional Cloudflare local development tunnel is invoked by task cf in `taskfile.yaml`, referencing `dev/docker-compose.yaml` and local environment configuration.

## Data Storage

**Databases:**
- Consuming projects supply `DATABASES` and models; core CRUD uses Django ORM (`src/crud_views/lib/view/base.py`, `src/crud_views/lib/views/`).
  - Connection: host Django settings; no package-specific database environment variable in `src/crud_views/lib/settings.py`.
  - Client: Django ORM, with explicit routing/transactions in `src/crud_views_workflow/lib/execution.py` and Guardian alias handling in `src/crud_views_guardian/lib/ancestors.py`.
- Workflow history uses package `WorkflowInfo` and migrations; install/migrate the workflow app when enabled (`src/crud_views_workflow/models.py`, `src/crud_views_workflow/migrations/`).
- Example SQLite file is `examples/bootstrap5/db.sqlite3`, configured in `examples/bootstrap5/project/settings.py`.
- Demo migrates/seeds on startup into ephemeral storage; scheduled restarts reset data (`render.yaml`, `.github/workflows/demo.yml`).
- Nested ORM requests support only `default` for ancestor/child reads and writes. Their permission checks also enforce `default` for the actor and selected Django auth/Guardian tables, including shortcuts; unsupported selections raise `ImproperlyConfigured` without fallback. Do not infer general multi-database support from top-level routing hooks (`src/crud_views/lib/ancestor_db.py`).

**File Storage:**
- Host owns Django storage/staticfile configuration; local registry entries resolve via Django staticfiles (`src/crud_views/lib/assets.py`).
- Demo uses FileSystemStorage and WhiteNoise CompressedManifestStaticFilesStorage; collectstatic output is `examples/bootstrap5/staticfiles/` (`examples/bootstrap5/project/settings_demo.py`, `render.yaml`).
- No mandatory cloud object storage SDK in `pyproject.toml`.

**Caching:**
- Demo LocMemCache supplies django-ratelimit counters under one Gunicorn worker (`examples/bootstrap5/project/settings_demo.py`, `render.yaml`).
- Guardian reuses ObjectPermissionChecker on the supplied user instance; preserve lifetime/alias assumptions (`src/crud_views_guardian/lib/permissions.py`, `src/crud_views_guardian/lib/views.py`).
- No Redis/Memcached dependency in `pyproject.toml`; consumers own shared cache choices.

## Authentication & Identity

**Auth Provider:**
- Django authentication and host permission backends; permission-aware view variants are in `src/crud_views/lib/views/`.
- Optional django-guardian adds object permissions through GuardianViewSet, views and checker reuse (`src/crud_views_guardian/lib/viewset.py`, `src/crud_views_guardian/lib/views.py`, `src/crud_views_guardian/lib/permissions.py`).
- Example configures Django ModelBackend and Guardian ObjectPermissionBackend, with `ANONYMOUS_USER_NAME = None` (`examples/bootstrap5/project/settings.py`).
- Host configures session/auth/CSRF middleware; demo adds secure cookies and proxy HTTPS handling (`examples/bootstrap5/project/settings.py`, `examples/bootstrap5/project/settings_demo.py`).
- No hosted OAuth/SAML SDK in `pyproject.toml`.

## Monitoring & Observability

**Error Tracking:**
- No runtime error-tracking service dependency detected in `pyproject.toml`.
- CI uploads coverage to Codecov with `CODECOV_TOKEN` (`.github/workflows/tests.yml`, `.github/workflows/publish.yml`, `codecov.yml`).
- SonarQube Cloud uses GitHub-app automatic analysis; `.sonarcloud.properties` excludes generated migrations/browser acceptance harnesses and declares Python analysis versions. Issue suppressions belong to the service UI rather than unsupported properties in this file. No runtime SDK is declared in `pyproject.toml`.

**Logs:**
- Experimental logger `crud_views.experimental.navigation` uses call-time `CRUD_VIEWS_NAVIGATION_DIAGNOSTICS`; diagnostics report counts (`src/crud_views_experimental/navigation/_diagnostics.py`).
- Example enables navigation console INFO logging in `examples/bootstrap5/project/settings.py`.
- Django startup checks validate configuration (`src/crud_views/checks.py`, `src/crud_views_experimental/apps.py`).
- Local access/manage CLI inspection is implemented in `src/crud_views/management/commands/cv_access.py` and `src/crud_views/management/commands/cv_manage_view.py`.
- Access observations are context-local and retain computed gate facts; synthetic execution lives in `src/crud_views/lib/access_trace_runner.py`. Manage reports and access traces expose version-1 JSON/schema contracts through local CLI commands, with models in `src/crud_views/lib/manage_report.py` and `src/crud_views/lib/access_trace_export.py`; no telemetry collector or external receiver is required.
- `CRUD_VIEWS_MANAGE_ACCESS_TRACE` enables the optional manage-page trace UI; the local example enables it and the public demo disables it (`src/crud_views/lib/settings.py`, `examples/bootstrap5/project/settings.py`, `examples/bootstrap5/project/settings_demo.py`).

## CI/CD & Deployment

**Hosting:**
- PyPI distributes six Django apps; release publishing uses GitHub OIDC trusted publishing and the pypi environment (`.github/workflows/publish.yml`, `pyproject.toml`).
- Read the Docs builds MkDocs using Python 3.12 and hashed dependencies (`.readthedocs.yaml`, `docs/requirements.txt`).
- Public demo: Render free plan, Python 3.13, one Gunicorn worker; automatic push deployment disabled in favor of release workflow (`render.yaml`).

**CI Pipeline:**
- `.github/workflows/tests.yml`: Python/Django nox matrix, installed-package tests with request recording off/on, example suites, per-session coverage uploads.
- `.github/workflows/js.yml`: Node 22, locked npm install and Vitest unit tests. Separate integration command is declared in `package.json`.
- `.github/workflows/lint.yml`: Ruff format/lint and nox wheel/sdist checks.
- `.github/workflows/docs.yml`: strict MkDocs build.
- `.github/workflows/readme-examples.yml`: example setup/server smoke check on Linux/macOS/Windows.
- `.github/workflows/publish.yml`: tag-triggered tests/docs/lint gates and PyPI upload.
- `.github/workflows/demo.yml`: Render deployments/restarts and HTTP smoke tests; daily reset schedule.
- `.github/dependabot.yml`: dependency update configuration.
- `.sonarcloud.properties`: GitHub-app automatic-analysis configuration; no scan workflow or local quality-gate result is implied by this configuration.

## Environment Configuration

**Required env vars:**
- Library: no dedicated required env vars; supply Django settings including `CRUD_VIEWS_EXTENDS` through the host (`src/crud_views/lib/settings.py`).
- Demo: required `SECRET_KEY`; Render hostname comes from `RENDER_EXTERNAL_HOSTNAME`, runtime bind port from `PORT` (`examples/bootstrap5/project/settings_demo.py`, `render.yaml`).
- Local tunnel: optional `DEV_TUNNEL_HOSTNAME` affects allowed hosts/CSRF origins (`examples/bootstrap5/project/settings.py`).
- CI: `RENDER_API_KEY`, `RENDER_SERVICE_ID`, `DEMO_URL`; coverage uses `CODECOV_TOKEN` (`.github/workflows/demo.yml`, `.github/workflows/tests.yml`).
- Test/tool controls include `CV_ACCESS_RECORD_REQUESTS` and manual floor-check output directory `CV_MANAGE_SCHEMA_EXPORT_DIR` (`noxfile.py`).

**Secrets location:**
- Render generates the demo Django secret; GitHub resolves named Actions secrets at runtime (`render.yaml`, `.github/workflows/demo.yml`).
- Local tunnel config is referenced as `dev/.env` by `taskfile.yaml`; keep values outside documentation and git. `.gitignore` excludes local .env files.
- Consumers own production secrets through their Django deployment; `src/crud_views/lib/settings.py` defines configuration names/defaults.

## Webhooks & Callbacks

**Incoming:**
- No third-party webhook receiver detected; ViewSet registration exposes host CRUD endpoints (`src/crud_views/lib/viewset/__init__.py`).
- Modal requests use `X-CV-Modal`; success can return 204 with `X-CV-Redirect` (`src/crud_views/static/crud_views/js/modal.js`, `src/crud_views/lib/views/mixins.py`).
- List filtering uses host fetch requests; formsets use host URLs via jQuery AJAX (`src/crud_views/static/crud_views/js/list.filter.js`, `src/crud_views/static/crud_views/js/formset.js`).

**Outgoing:**
- No mandatory package webhook sender detected in dependency declarations or integration modules (`pyproject.toml`, `src/`).
- Render deploy/restart calls and demo smoke requests are CI control-plane operations (`.github/workflows/demo.yml`).
- Example browsers fetch CDN assets listed in `examples/bootstrap5/project/templates/project/base.html`.

---

*Integration audit: 2026-12-03*
