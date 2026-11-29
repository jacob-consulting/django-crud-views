---
last_mapped_commit: ee110780a61d7a350928d680affcbe43fae1dc20
last_mapped_at: 2026-11-29
---
# External Integrations

**Analysis Date:** 2026-11-29

## APIs & External Services

**Django host application:**
- Django supplies the ORM, auth/permissions, content types, sessions, messages, templates, URL routing, and management-command interfaces used by `src/crud_views/` and extension apps.
  - SDK/Client: `django` package.
  - Auth: Host project's Django settings and configured authentication backends.

**Optional Django ecosystem integrations:**
- django-crispy-forms / crispy-bootstrap5 - renders form layouts and Bootstrap 5 controls (`src/crud_views/lib/crispy/`).
  - SDK/Client: `django-crispy-forms`, `crispy-bootstrap5`.
  - Auth: Not applicable.
- django-tables2 / django-filter - table rendering and list filtering (`src/crud_views/lib/views/mixins.py`).
  - SDK/Client: `django-tables2`, `django-filter`.
  - Auth: Not applicable.
- django-fsm-2 / django-fsm-2-admin - optional state transitions and admin support (`src/crud_views_workflow/`).
  - SDK/Client: `django-fsm-2`, `django-fsm-2-admin`.
  - Auth: Django permissions and workflow view permissions.
- django-polymorphic - optional content-type-aware model and form flow (`src/crud_views_polymorphic/`).
  - SDK/Client: `django-polymorphic`.
  - Auth: Django permissions.
- django-guardian - optional per-object and group-object permissions (`src/crud_views_guardian/`).
  - SDK/Client: `django-guardian`.
  - Auth: Guardian object permission tables and Django auth users/groups.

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
- Demo deployment uses SQLite with a fresh ephemeral database on each Render start (`render.yaml`, `examples/bootstrap5/`).

**File Storage:**
- Host Django storage for application assets; Render demo uses an ephemeral filesystem and WhiteNoise for static assets (`requirements/demo.txt`, `render.yaml`).

**Caching:**
- No external cache service detected. Django's configured cache/session backends remain host-controlled.

## Authentication & Identity

**Auth Provider:**
- Customizable Django authentication; the package consumes Django users, groups, model permissions, and optional django-guardian object permissions (`src/crud_views/lib/views/`, `src/crud_views_guardian/`).
  - Implementation: Django `PermissionRequiredMixin`-style checks and Guardian `get_objects_for_user`/object-permission helpers.

## Monitoring & Observability

**Error Tracking:**
- Not detected.

**Logs:**
- Python/Django logging is used where application code needs diagnostics; CI and deployment workflows emit shell/GitHub Actions logs (`src/`, `.github/workflows/`).
- Coverage reports are uploaded to Codecov by `.github/workflows/tests.yml` and `.github/workflows/publish.yml`.

## CI/CD & Deployment

**Hosting:**
- Public demo: Render web service, manually/tag deployed through the Render API (`render.yaml`, `.github/workflows/demo.yml`).
- Package distribution: PyPI publish workflow (`.github/workflows/publish.yml`).
- Documentation: Read the Docs configuration (`.readthedocs.yaml`).

**CI Pipeline:**
- GitHub Actions runs Python/Django matrix tests, examples, lint/package checks, docs builds, and JavaScript tests (`.github/workflows/`).
- Dependabot is configured for GitHub Actions and dependency updates (`.github/dependabot.yml`).

## Environment Configuration

**Required env vars:**
- Host applications must provide Django settings, especially `DJANGO_SETTINGS_MODULE` and `DATABASES`; package behavior is controlled by `CRUD_VIEWS_*` settings (`src/crud_views/lib/settings.py`).
- Render demo sets `DJANGO_SETTINGS_MODULE`, generated `SECRET_KEY`, `PYTHON_VERSION`, and platform `PORT` (`render.yaml`).
- Deployment automation requires GitHub secrets/variables such as Render API credentials, Codecov token, and demo URL; values are not documented here (`.github/workflows/demo.yml`, `.github/workflows/publish.yml`).

**Secrets location:**
- GitHub Actions secrets/variables and Render environment configuration; local `.env` files are supported for development but their contents are intentionally excluded.

## Webhooks & Callbacks

**Incoming:**
- No application webhooks detected. Render's health check calls `/login/` (`render.yaml`); GitHub Actions is triggered by repository events and schedules (`.github/workflows/`).

**Outgoing:**
- Demo workflow calls Render's REST API at `https://api.render.com/v1` to deploy/restart services (`.github/workflows/demo.yml`).
- Publish workflow invokes PyPI trusted publishing through the GitHub Action (`.github/workflows/publish.yml`).

---

*Integration audit: 2026-11-29*
