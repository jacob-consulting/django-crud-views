---
last_mapped_commit: df9816987f645e30ac3448563fa03105c10e046c
last_mapped_at: 2026-11-29
---
# External Integrations

**Analysis Date:** 2026-11-29

## APIs & External Services

**Django host application:**
- Django supplies the ORM, auth/permissions, content types, sessions, messages, templates, URL routing, and management-command interfaces used by `src/crud_views/` and extension apps.
  - SDK/Client: `django` package.
  - Auth: Host project's Django settings and configured authentication backends.

**Required Django ecosystem integrations:**
- django-crispy-forms / crispy-bootstrap5 - renders form layouts and Bootstrap 5 controls (`src/crud_views/lib/crispy/`).
  - SDK/Client: `django-crispy-forms`, `crispy-bootstrap5`.
  - Auth: Not applicable.
- django-tables2 / django-filter - table rendering and list filtering (`src/crud_views/lib/views/mixins.py`).
  - SDK/Client: `django-tables2`, `django-filter`.
  - Auth: Not applicable.

**Optional Django ecosystem integrations:**
- django-fsm-2 / django-fsm-2-admin - optional state transitions and admin support (`src/crud_views_workflow/`).
  - SDK/Client: `django-fsm-2`, `django-fsm-2-admin`.
  - Auth: Django permissions and workflow view permissions.
- django-polymorphic - optional content-type-aware model and form flow (`src/crud_views_polymorphic/`).
  - SDK/Client: `django-polymorphic`.
  - Auth: Django permissions.
- django-guardian - optional per-object and group-object permissions (`src/crud_views_guardian/`).
  - SDK/Client: `django-guardian`.
  - Auth: Guardian object permission tables and Django auth users/groups.
- django-ordered-model - ordered action support loaded on demand (`src/crud_views/lib/ordered.py`, `src/crud_views/lib/views/action_ordered.py`).
  - SDK/Client: `django-ordered-model` (`ordered` extra in `pyproject.toml`).
  - Auth: Target view's Django permission policy.
- django-pipeline - opt-in local JS/CSS bundling from registered asset sources (`src/crud_views/lib/pipeline.py`, `src/crud_views/lib/assets.py`).
  - SDK/Client: Helpers produce pipeline configuration without importing the optional library; listed as a test dependency in `pyproject.toml`.
  - Auth: Not applicable.

**Browser asset services:**
- Example pages load Bootstrap 5.3.3 from jsDelivr, Font Awesome 6.7.2 from cdnjs, and jQuery 3.7.1 from code.jquery.com, with integrity metadata (`examples/bootstrap5/project/templates/project/base.html`).
  - SDK/Client: Browser stylesheet/script requests; no API credentials.
  - Auth: None.
- Documentation loads Mermaid 11.4.1 from jsDelivr (`mkdocs.yml`, `docs/js/mermaid-init.js`).
- Extension apps can register external asset URLs and SRI metadata through `Asset`/`register_assets`; `vendor()` optionally downloads configured upstream files with standard-library `urllib.request` into a host static directory (`src/crud_views/lib/assets.py`, `src/crud_views/lib/vendor.py`).

**Documentation and publishing services:**
- Read the Docs hosts generated documentation configured by `mkdocs.yml` and `.readthedocs.yaml`.
  - SDK/Client: MkDocs build tooling; no runtime client in the package.
  - Auth: Not applicable in repository code.
- PyPI receives releases through trusted publishing in `.github/workflows/publish.yml`.
  - SDK/Client: `pypa/gh-action-pypi-publish`.
  - Auth: GitHub Actions OIDC (`id-token: write`).

## Data Storage

**Databases:**
- Django ORM and the host project's configured database; the library does not select a production database provider (`src/crud_views/lib/`, `src/crud_views_guardian/`).
  - Connection: Host Django `DATABASES` setting.
  - Client: Django ORM; django-guardian adds generic object-permission tables when enabled.
- Workflow audit records use Django ORM models and shipped migrations, including a generic relation to the workflow object (`src/crud_views_workflow/models.py`, `src/crud_views_workflow/migrations/`).
- Demo deployment uses SQLite with a fresh ephemeral database on each Render start (`render.yaml`, `examples/bootstrap5/project/settings.py`).
- Non-ORM resources supply their own item loader; the example S3 bucket is an in-memory list with no AWS SDK/network integration (`src/crud_views/lib/resource.py`, `examples/bootstrap5/resources/views.py`).

**File Storage:**
- Host Django storage for static assets (`src/crud_views/lib/assets.py`); Render demo uses `FileSystemStorage` and WhiteNoise `CompressedManifestStaticFilesStorage` on ephemeral storage (`examples/bootstrap5/project/settings_demo.py`, `render.yaml`).

**Caching:**
- No external cache service detected in the package. Django's cache/session backends remain host-controlled; list-filter persistence uses the request session (`src/crud_views/lib/views/mixins.py`).
- Demo write rate limiting uses Django's process-local `LocMemCache`, matching the single Gunicorn worker (`examples/bootstrap5/project/settings_demo.py`, `examples/bootstrap5/project/ratelimit.py`, `render.yaml`).
- Guardian permission checks reuse an `ObjectPermissionChecker` on the supplied user object (`src/crud_views_guardian/lib/permissions.py`).

## Authentication & Identity

**Auth Provider:**
- Customizable Django authentication; the package consumes Django users, groups, model permissions, and optional django-guardian object permissions (`src/crud_views/lib/views/`, `src/crud_views_guardian/`).
  - Implementation: Django `PermissionRequiredMixin`-style checks and Guardian `get_objects_for_user`/object-permission helpers.

## Monitoring & Observability

**Error Tracking:**
- No external error tracking client detected in `pyproject.toml` or `src/`.

**Logs:**
- Standard Python loggers report ignored exceptions, rendering warnings, and deletion-preview diagnostics (`src/crud_views/lib/exceptions.py`, `src/crud_views/templatetags/crud_views.py`, `src/crud_views/lib/views/delete.py`).
- Coverage reports are uploaded to Codecov by `.github/workflows/tests.yml` and `.github/workflows/publish.yml`.

## CI/CD & Deployment

**Hosting:**
- Public demo: Render web service, manually/tag deployed through the Render API (`render.yaml`, `.github/workflows/demo.yml`).
- Package distribution: PyPI publish workflow (`.github/workflows/publish.yml`).
- Documentation: Read the Docs configuration (`.readthedocs.yaml`).
- Optional local Cloudflare tunnel is launched through Docker Compose by `task cf`, configured with `dev/.env`; values are excluded (`taskfile.yaml`, `dev/docker-compose.yaml`).

**CI Pipeline:**
- GitHub Actions runs Python/Django matrix tests twice (access recorder off/on), example tests, lint/package checks, strict docs builds, and JavaScript unit tests (`.github/workflows/tests.yml`, `.github/workflows/lint.yml`, `.github/workflows/docs.yml`, `.github/workflows/js.yml`, `noxfile.py`).
- Dependabot is configured for GitHub Actions and dependency updates (`.github/dependabot.yml`).

## Environment Configuration

**Required env vars:**
- The library requires configured Django settings, not a library-specific environment file. `DATABASES` and `CRUD_VIEWS_*` are Django settings; host entry points generally select them with `DJANGO_SETTINGS_MODULE` (`src/crud_views/lib/settings.py`, `examples/bootstrap5/project/wsgi.py`).
- Render demo sets `DJANGO_SETTINGS_MODULE`, generated `SECRET_KEY`, `PYTHON_VERSION`, and platform `PORT`; `RENDER_EXTERNAL_HOSTNAME` configures allowed hosts and trusted CSRF origins (`render.yaml`, `examples/bootstrap5/project/settings_demo.py`).
- Deployment automation uses `RENDER_API_KEY`, `RENDER_SERVICE_ID`, and repository variable `DEMO_URL`; coverage upload uses `CODECOV_TOKEN` (`.github/workflows/demo.yml`, `.github/workflows/tests.yml`, `.github/workflows/publish.yml`).

**Secrets location:**
- GitHub Actions secrets/variables and Render environment configuration (`.github/workflows/demo.yml`, `render.yaml`); local tunnel configuration exists at `dev/.env` and is excluded from inspection (`taskfile.yaml`).

## Webhooks & Callbacks

**Incoming:**
- No application webhooks detected. Render's health check calls `/login/` (`render.yaml`); GitHub Actions is triggered by repository events and schedules (`.github/workflows/`).

**Outgoing:**
- Demo workflow calls Render's REST API at `https://api.render.com/v1` to deploy/restart services (`.github/workflows/demo.yml`).
- Publish workflow invokes PyPI trusted publishing through the GitHub Action (`.github/workflows/publish.yml`).
- Browser assets contact their configured CDN hosts; optional `vendor()` calls the upstream URL supplied by an extension's `VendorSpec` (`examples/bootstrap5/project/templates/project/base.html`, `src/crud_views/lib/vendor.py`).

---

*Integration audit: 2026-11-29*
