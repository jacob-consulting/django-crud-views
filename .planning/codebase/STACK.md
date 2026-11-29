---
last_mapped_commit: ee110780a61d7a350928d680affcbe43fae1dc20
last_mapped_at: 2026-11-29
---
# Technology Stack

**Analysis Date:** 2026-11-29

## Languages

**Primary:**
- Python >=3.12 - reusable Django applications and test/demo projects in `src/`, `tests/`, and `examples/`.

**Secondary:**
- JavaScript (Node.js >=20) - browser-side assets in `src/crud_views/static/` and dev-only Vitest/jsdom tests in `tests/js/` and `tests/js-integration/`.
- HTML/CSS - Django templates and Bootstrap 5 presentation assets under `src/` and `examples/`.

## Runtime

**Environment:**
- Python >=3.12; supported matrix is Python 3.12–3.15 with Django 4.2, 5.2, and 6.0 (`pyproject.toml`, `noxfile.py`).
- Node.js >=20 for the private JavaScript test harness (`package.json`).

**Package Manager:**
- `uv` for Python environments and installs (`taskfile.yaml`); `npm` for JavaScript dev dependencies (`package.json`).
- Lockfile: `package-lock.json` present; Python dependencies use declared ranges and hashed CI requirement files (`.github/requirements/ci.txt`, `docs/requirements.txt`).

## Frameworks

**Core:**
- Django >=4.2 - web framework, ORM, authentication, generic class-based views, templates, management commands, and system checks (`pyproject.toml`, `src/crud_views/`).
- Pydantic >=2.2.1 - configuration, ViewSet models, and typed report/state models (`src/crud_views/lib/settings.py`, `src/crud_views/lib/viewset/`).
- django-crispy-forms >=2.0 with crispy-bootstrap5 >=2023.10 - form layout and Bootstrap 5 rendering (`src/crud_views/lib/crispy/`).

**Testing:**
- pytest with pytest-django, pytest-cov, pytest-mock, pytest-random-order, and pytest-xdist (`pyproject.toml`, `noxfile.py`).
- Vitest 5 with jsdom 31 and jQuery 3.7 for JavaScript tests (`package.json`, `vitest.config.js`).

**Build/Dev:**
- Hatchling - wheel/sdist build backend and explicit package allowlist (`pyproject.toml`).
- Nox with uv-backed sessions - Python/Django compatibility matrix and floor audits (`noxfile.py`).
- Ruff >=0.17,<0.18 - formatting and linting (`pyproject.toml`, `.github/workflows/lint.yml`).
- MkDocs with Awesome Pages, Get Deps, and PyMdown Extensions - documentation site (`mkdocs.yml`, `docs/requirements.txt`).
- Task - developer command wrapper (`taskfile.yaml`).

## Key Dependencies

**Critical:**
- `django` - host framework and ORM integration.
- `pydantic` and `typing-extensions` - typed configuration and model abstractions.
- `django-crispy-forms` and `crispy-bootstrap5` - form rendering contract.
- `django-tables2` and `django-filter` - table/list rendering and filtering (`src/crud_views/lib/views/mixins.py`).
- `python-box` - boxed settings access (`src/crud_views/lib/settings.py`).

**Infrastructure:**
- `django-fsm-2` and `django-fsm-2-admin` (optional `workflow`) - workflow transitions (`src/crud_views_workflow/`).
- `django-polymorphic` (optional `polymorphic`) - polymorphic model/form selection (`src/crud_views_polymorphic/`).
- `django-ordered-model` (optional `ordered`) - ordered action views (`src/crud_views/lib/ordered.py`).
- `django-guardian` (optional `guardian`) - object-level permissions (`src/crud_views_guardian/`).
- `gunicorn`, `whitenoise`, and `django-ratelimit` - demo-only deployment dependencies (`requirements/demo.txt`, `render.yaml`).

## Configuration

**Environment:**
- Django settings configure package behavior through `CRUD_VIEWS_*` settings, parsed by `crud_views.lib.settings.CrudViewsSettings` (`src/crud_views/lib/settings.py`).
- CI/demo environment variables include `DJANGO_SETTINGS_MODULE`, `SECRET_KEY`, `PYTHON_VERSION`, `PORT`, and deployment credentials in GitHub/Render configuration (`render.yaml`, `.github/workflows/demo.yml`).
- `.env` files may exist for local Cloudflare demo configuration; their contents are not part of this map.

**Build:**
- `pyproject.toml` defines dependencies, Hatchling package/sdist allowlists, Ruff, pytest, coverage, and bump-my-version.
- `noxfile.py` defines supported Python/Django sessions and installed-distribution checks.
- `taskfile.yaml`, `mkdocs.yml`, `vitest.config.js`, and `vitest.integration.config.js` define developer/build entry points.

## Platform Requirements

**Development:**
- Python 3.12+ and `uv`; Node.js 20+ and npm for JavaScript tests; Task is used for documented workflows (`CLAUDE.md`, `taskfile.yaml`).

**Production:**
- The package targets any Django deployment. The public demo runs as a single-worker Gunicorn service on Render with SQLite on ephemeral storage (`render.yaml`, `examples/bootstrap5/`).

---

*Stack analysis: 2026-11-29*
