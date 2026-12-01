---
last_mapped_commit: 1013392c16a752a5db52e84dba7a9d79768696ef
last_mapped_at: 2026-12-01
---
# Technology Stack

**Analysis Date:** 2026-12-01

## Languages

**Primary:**
- Python >=3.12 - reusable Django applications and test/demo projects in `src/`, `tests/`, and `examples/`.

**Secondary:**
- JavaScript - browser-side assets in `src/crud_views/static/`; Node.js >=20 runs the dev-only Vitest/jsdom tests in `tests/js/` and `tests/js-integration/` (`package.json`).
- HTML/CSS - Django templates and Bootstrap 5 presentation assets under `src/` and `examples/`.

## Runtime

**Environment:**
- Python >=3.12; the configured matrix covers Python 3.12–3.15 with Django 4.2, 5.2, and 6.0. Django 4.2 sessions skip Python 3.14 and 3.15 (`pyproject.toml`, `noxfile.py`).
- Node.js >=20 declared for the private JavaScript test harness; CI uses Node.js 22 (`package.json`, `.github/workflows/js.yml`).

**Package Manager:**
- `uv` for Python environments and installs (`taskfile.yaml`); `npm` for JavaScript dev dependencies (`package.json`).
- Lockfiles: `package-lock.json` is present; no `uv.lock` is present in this checkout. Published Python dependency ranges live in `pyproject.toml`; CI and documentation tooling use hashed requirement files (`.github/requirements/ci.txt`, `docs/requirements.txt`).

## Frameworks

**Core:**
- Django >=4.2 - web framework, ORM, authentication, generic class-based views, templates, management commands, and system checks (`pyproject.toml`, `src/crud_views/`).
- Pydantic >=2.2.1 - configuration, ViewSet models, and typed report/state models (`src/crud_views/lib/settings.py`, `src/crud_views/lib/viewset/`).
- django-crispy-forms >=2.0 with crispy-bootstrap5 >=2023.10 - form layout and Bootstrap 5 rendering (`src/crud_views/lib/crispy/`).
- Explicitly add `crud_views_experimental` to `INSTALLED_APPS` to enable experimental integration, templates, tags, and checks; it is independently owned by the sixth app (`src/crud_views_experimental/apps.py`, `pyproject.toml`).
- Experimental navigation uses settings-safe Python dataclasses and existing Django routing, access checks, templates, and static assets; it introduces no additional runtime dependency (`src/crud_views_experimental/navigation/__init__.py`, `src/crud_views_experimental/navigation/_resolver.py`).

**Testing:**
- pytest with pytest-django, pytest-cov, pytest-mock, pytest-random-order, and pytest-xdist (`pyproject.toml`, `noxfile.py`).
- Vitest ^5.1.0 with jsdom ^31.0.0 and jQuery ~3.7.1 for JavaScript tests (`package.json`, `vitest.config.js`, `vitest.integration.config.js`).
- Browser navigation coverage has its own harness under `tests/browser/experimental-navigation.cjs`; npm scripts run the separate Vitest unit/integration suites (`package.json`).

**Build/Dev:**
- Hatchling - wheel/sdist build backend and explicit package allowlist (`pyproject.toml`).
- Nox with uv-backed sessions - Python/Django compatibility matrix and floor audits (`noxfile.py`).
- Ruff >=0.17,<0.18 - formatting and linting (`pyproject.toml`, `.github/workflows/lint.yml`).
- MkDocs with Awesome Pages, Get Deps, and PyMdown Extensions - documentation site (`mkdocs.yml`, `docs/requirements.txt`).
- Task - developer command wrapper (`taskfile.yaml`).
- pre-commit - Ruff check and format hooks pinned to v0.17.1 (`.pre-commit-config.yaml`).
- bump-my-version - synchronizes package version 0.30.0 across manifest, package, README, and docs (`pyproject.toml`, `src/crud_views/__init__.py`).

## Key Dependencies

**Critical:**
- `django >=4.2.0` - host framework and ORM integration (`pyproject.toml`, `src/crud_views/lib/views/`).
- `pydantic >=2.2.1` and `typing-extensions >=4.7.1` - typed configuration and model abstractions (`pyproject.toml`, `src/crud_views/lib/viewset/`).
- `django-crispy-forms >=2.0` and `crispy-bootstrap5 >=2023.10` - form rendering contract (`pyproject.toml`, `src/crud_views/lib/crispy/`).
- `django-tables2 >=2.5.3` and `django-filter >=21.1` - required table/list rendering and filtering dependencies (`pyproject.toml`, `src/crud_views/lib/views/mixins.py`).
- `python-box >=6.0.2` - boxed settings access (`pyproject.toml`, `src/crud_views/lib/settings.py`).

**Infrastructure:**
- `django-fsm-2 >=4.0.0` and `django-fsm-2-admin >=2.0.1` (optional `workflow`) - workflow transitions and admin support (`pyproject.toml`, `src/crud_views_workflow/`).
- `django-polymorphic >=3.1.0` (optional `polymorphic`) - polymorphic model/form selection (`pyproject.toml`, `src/crud_views_polymorphic/`).
- `django-ordered-model >=3.4.3` (optional `ordered`) - lazily imported ordered action support (`pyproject.toml`, `src/crud_views/lib/ordered.py`).
- `django-guardian >=2.4` (optional `guardian`) - object-level permissions (`pyproject.toml`, `src/crud_views_guardian/`).
- Bootstrap 5.3.3, Font Awesome 6.7.2, and jQuery 3.7.1 - example host browser assets loaded from CDNs (`examples/bootstrap5/project/templates/project/base.html`).
- `django-pipeline` - test dependency for opt-in asset bundling; integration helpers do not import it (`pyproject.toml`, `src/crud_views/lib/pipeline.py`).
- `gunicorn`, `whitenoise`, and `django-ratelimit` - demo-only deployment dependencies (`requirements/demo.txt`, `render.yaml`).

## Configuration

**Environment:**
- Django settings configure package behavior through `CRUD_VIEWS_*` settings, parsed by `crud_views.lib.settings.CrudViewsSettings` (`src/crud_views/lib/settings.py`).
- Configure Django settings before importing package configuration; `CRUD_VIEWS_EXTENDS` selects the host base template and crispy template-pack settings select Bootstrap 5 (`src/crud_views/lib/settings.py`, `tests/test1/conftest.py`).
- Demo environment variables include `DJANGO_SETTINGS_MODULE`, `SECRET_KEY`, `RENDER_EXTERNAL_HOSTNAME`, `PYTHON_VERSION`, and `PORT` (`render.yaml`, `examples/bootstrap5/project/settings_demo.py`).
- `dev/.env.example` is present; the opt-in local Cloudflare task expects `dev/.env`. Environment-file contents are excluded (`taskfile.yaml`).
- Import and construct experimental `Navigation`/`NavNode` declarations before Django setup if needed; operational work is deferred to resolution (`src/crud_views_experimental/navigation/__init__.py`).
- Configure optional named navigation with `CRUD_VIEWS_NAVS`, explicit registration, and/or `CrudViewNavigationMixin`. The raw mapping is read at lookup/check time, outside the startup settings singleton (`src/crud_views_experimental/navigation/_integration.py`, `src/crud_views/lib/settings.py`).
- `CRUD_VIEWS_NAVIGATION_DIAGNOSTICS` is also read at invocation; absent/None selects logging under DEBUG and off otherwise; explicit modes are off/log/comment/both (`src/crud_views_experimental/navigation/_diagnostics.py`).

**Build:**
- `pyproject.toml` defines dependencies, Hatchling package/sdist allowlists, Ruff, pytest, coverage, and bump-my-version.
- `noxfile.py` defines supported Python/Django sessions and installed-distribution checks.
- `taskfile.yaml`, `mkdocs.yml`, `vitest.config.js`, and `vitest.integration.config.js` define developer/build entry points.
- The nox package session checks both general distribution boundaries and experimental navigation delivery (`noxfile.py`, `scripts/check_dist.py`, `scripts/check_navigation_dist.py`).
- JavaScript is delivered as static files; the private `package.json` supplies tests rather than a frontend compilation pipeline. Navigation assets live in `src/crud_views_experimental/static/crud_views_experimental/navigation/`.
- Navigation reference enrollment uses `docs/.pages` and `docs/experimental/.pages`; configuration and examples are documented in `docs/experimental/navigation.md`.

## Platform Requirements

**Development:**
- Python 3.12+ and `uv`; Node.js 20+ and npm for JavaScript tests; Task is used for documented workflows (`CLAUDE.md`, `taskfile.yaml`).
- Tests configure two in-memory SQLite database aliases; no database server is required for the supplied test project (`tests/test1/conftest.py`).
- The example app uses local SQLite at `examples/bootstrap5/db.sqlite3`; migrate before running its `seed` management command (`examples/bootstrap5/project/settings.py`, `examples/bootstrap5/project/management/commands/seed.py`, `render.yaml`).

**Production:**
- The package ships six Django apps in one distribution (`crud_views`, `crud_views_object_detail`, `crud_views_workflow`, `crud_views_polymorphic`, `crud_views_guardian`, and `crud_views_experimental`); the host supplies Django settings, database, templates, and static storage (`pyproject.toml`, `src/crud_views/lib/settings.py`).
- The public demo runs Python 3.13 as a single-worker Gunicorn service on Render, with SQLite on ephemeral storage and WhiteNoise static serving (`render.yaml`, `examples/bootstrap5/project/settings_demo.py`).

---

*Stack analysis: 2026-12-01*
