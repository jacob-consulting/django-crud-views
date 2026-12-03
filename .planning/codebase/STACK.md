---
last_mapped_commit: 03033f3a7d3164d1d09f435daa7310d324021b6a
last_mapped_at: 2026-12-03
---
# Technology Stack

**Analysis Date:** 2026-12-03

## Languages

**Primary:**
- Python >=3.12: reusable Django library, examples and tests; declared in `pyproject.toml`, implemented in `src/`, `examples/bootstrap5/` and `tests/`.

**Secondary:**
- JavaScript: browser interactions in `src/crud_views/static/crud_views/js/` and opt-in navigation in `src/crud_views_experimental/static/crud_views_experimental/navigation/tree.js`; no transpilation step in `package.json`.
- Django template language, HTML and CSS: package templates/static assets under each `src/crud_views*/templates/` and `static/` subtree.
- YAML/TOML: tasks, CI, deployment and packaging in `taskfile.yaml`, `.github/workflows/`, `render.yaml` and `pyproject.toml`.

## Runtime

**Environment:**
- Python >=3.12; `noxfile.py` exercises Python 3.12/3.13/3.14/3.15 with Django 4.2/5.2/6.0; Django 4.2/Python 3.14+ combinations are skipped.
- Node >=20 for development-only JavaScript tests in `package.json`; `.github/workflows/js.yml` and `.github/workflows/tests.yml` use Node 22.
- Browser runtime uses DOM APIs, fetch and global `cv`; `src/crud_views/static/crud_views/js/formset.js` also uses jQuery AJAX.

**Package Manager:**
- uv creates/install environments through `taskfile.yaml`; `noxfile.py` selects its virtualenv backend. No uv version is required in `pyproject.toml`.
- Python lockfile: local `uv.lock` is present and ignored in `.gitignore`; reproducible tool/doc installs use hashed `.github/requirements/ci.txt` and `docs/requirements.txt`. Dependency floors and extras remain declared in `pyproject.toml`.
- npm: `package.json` and committed `package-lock.json`; CI installs with `npm ci --ignore-scripts` in `.github/workflows/js.yml`.

## Frameworks

**Core:**
- Django >=4.2.0: generic class-based views, ORM, forms, templates, auth, sessions, messages, staticfiles and system checks; `pyproject.toml`, `src/crud_views/lib/views/`, `src/crud_views/checks.py`.
- Pydantic >=2.2.1: typed ViewSet/configuration models and validation; `src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/settings.py`.
- Pydantic also defines version-1 JSON report/trace contracts and generated schemas; preserve the declared dependency floor when changing these models (`src/crud_views/lib/manage_report.py`, `src/crud_views/lib/access_trace_export.py`, `noxfile.py` manual `manage_report_floor` session).
- Bootstrap 5: default template/UI conventions in `src/crud_views/templates/crud_views/` and `src/crud_views/static/crud_views/js/adapters.js`. Example loads 5.3.3 in `examples/bootstrap5/project/templates/project/base.html`.
- Experimental tree CSS uses `:where(...)` for visual defaults so ordinary theme classes can override them even when loaded earlier; structural grid placement, wrapping and focus rules remain explicit in `src/crud_views_experimental/static/crud_views_experimental/navigation/navigation.css`. Its class slots supply Bootstrap utilities such as `mb-0`, `p-2` and group underline in `src/crud_views_experimental/apps.py`.

**Testing:**
- pytest, pytest-django, pytest-xdist, pytest-cov, pytest-mock and pytest-random-order: unpinned test-extra declarations in `pyproject.toml`.
- nox: Python/Django matrix, installed-distribution checks, crispy dependency floors, examples and packaging checks in `noxfile.py`.
- Vitest ^5.1.0, jsdom ^31.0.0, jQuery ~3.7.1: development test harness in `package.json`, `vitest.config.js`, `vitest.integration.config.js`.
- Browser verification scripts: `tests/browser/`; separate from the npm Vitest scripts in `package.json`.
- Experimental navigation acceptance uses real HTTP, a cached Playwright/Chromium runtime and audited cached example assets; `tests/browser/experimental-navigation.cjs` supports `--case smoke|styles|all`. Both `styles` and `all` require measured style/geometry evidence and source hashes; the harness is not a production dependency (`tests/browser/experimental-navigation.cjs`, `tests/browser/experimental_navigation_server.py`).

**Build/Dev:**
- Hatchling: PEP 517 build backend; `pyproject.toml` explicitly lists six wheel packages and an sdist allowlist.
- uv build / Python build: package creation via `taskfile.yaml`, `noxfile.py`, `.github/workflows/publish.yml`.
- Go Task v3 syntax: developer commands and example delegation in `taskfile.yaml`.
- Ruff >=0.17,<0.18: formatting/linting in `pyproject.toml`; pre-commit pins v0.17.1 in `.pre-commit-config.yaml`; CI tool floor >=0.17.4 in `.github/requirements/ci.in`.
- bump-my-version: version 0.30.0 synchronized across `pyproject.toml`, `src/crud_views/__init__.py`, `docs/index.md`, `README.md` by `[tool.bumpversion]`.
- MkDocs >=1.6.1, awesome-pages plugin >=2.10.1, get-deps >=0.2.0 and pymdown-extensions >=10: `docs/requirements.in`, `mkdocs.yml`.

## Key Dependencies

**Critical:**
- django-tables2 >=2.5.3: table rendering; `src/crud_views/lib/views/list.py`, `src/crud_views/lib/bulk/__init__.py`.
- django-filter >=21.1: filtering; `src/crud_views/lib/view/meta.py`, `src/crud_views/lib/views/list.py`.
- django-crispy-forms >=2.0 and crispy-bootstrap5 >=2023.10: layouts; `src/crud_views/lib/crispy/`, `src/crud_views/lib/views/list.py`.
- python-box >=6.0.2: attribute-access settings/asset dictionaries in `src/crud_views/lib/settings.py`.
- typing-extensions >=4.7.1: typing compatibility declared in `pyproject.toml`.

**Infrastructure:**
- Optional workflow extra: django-fsm-2 >=4.0.0 and django-fsm-2-admin >=2.0.1; transitions/history in `src/crud_views_workflow/`.
- Optional polymorphic extra: django-polymorphic >=3.1.0; type-aware CRUD in `src/crud_views_polymorphic/lib/`.
- Optional ordered extra: django-ordered-model >=3.4.3; actions in `src/crud_views/lib/views/action_ordered.py`.
- Optional guardian extra: django-guardian >=2.4; object permissions in `src/crud_views_guardian/lib/`.
- The all extra combines workflow/polymorphic/ordered/guardian dependencies in `pyproject.toml`; host app configuration remains required.
- `crud_views_object_detail` and `crud_views_experimental` ship without separate dependency extras; see wheel packages in `pyproject.toml`.
- django-pipeline is a test extra rather than required runtime dependency; `src/crud_views/lib/pipeline.py` builds lazy source lists without importing pipeline.
- Demo-only Gunicorn >=23, WhiteNoise >=6.9 and django-ratelimit >=4.1: `requirements/demo.txt`.
- Pygments: examples extra in `pyproject.toml`.

## Configuration

**Environment:**
- Host Django settings configure `CrudViewsSettings` via `CRUD_VIEWS_*` names; the library does not require its own environment file (`src/crud_views/lib/settings.py`).
- Set `CRUD_VIEWS_EXTENDS` to a resolvable host template; startup checks validate it in `src/crud_views/lib/settings.py`.
- Configure crispy Bootstrap template packs, table template, context processors and extension apps using `examples/bootstrap5/project/settings.py` as the working example.
- Explicitly enable `crud_views_experimental` in `INSTALLED_APPS`; `CRUD_VIEWS_NAVS` selects declarations and its tags render navigation (`src/crud_views_experimental/apps.py`, `src/crud_views_experimental/navigation/_integration.py`).
- Navigation mappings/diagnostics and label-mode defaults use call-time settings reads; do not assume every setting belongs to the startup singleton (`src/crud_views/lib/settings.py`).
- Theme customization uses template overrides, registered defaults and app ordering; `CRUD_VIEWS_THEME` is ignored and checked with W110 (`src/crud_views/lib/settings.py`).
- Replace experimental tree appearance through `experimental-navigation-tree:*` class slots; setting/project values replace a slot's class string rather than append. Consult `docs/experimental/navigation.md` and `src/crud_views_experimental/apps.py` for the supported slots; retain structural data attributes when overriding templates.
- Keep integrations bounded and understandable to the developer; prefer opt-in extensions and preserve established paths unless a demonstrated need justifies change (`CLAUDE.md`).
- Nested ORM ViewSets require the `default` database for ancestor/child reads and writes; nested permission checks also require their selected auth/Guardian tables and actor on `default`. Guards reject unsupported aliases rather than reroute them; top-level ViewSets and application-owned Resource loading have separate scope (`src/crud_views/lib/ancestor_db.py`).
- Optional access observations use a standard-library `ContextVar`; they record decisions already computed by authorization gates. Synthetic trace execution and JSON/schema export remain local Django tooling (`src/crud_views/lib/access_trace.py`, `src/crud_views/lib/access_trace_runner.py`, `src/crud_views/lib/access_trace_export.py`).

**Build:**
- Package metadata/extras, wheel/sdist inclusion, Ruff, coverage and versioning: `pyproject.toml`.
- JS suites: `vitest.config.js`, `vitest.integration.config.js`, `package-lock.json`.
- Packaging validators: `scripts/check_dist.py`, `scripts/check_navigation_dist.py`, invoked by `noxfile.py`.
- Documentation: `mkdocs.yml`, `.readthedocs.yaml`, `docs/requirements.in`, `docs/requirements.txt`.
- MkDocs enables Mermaid fences through pymdownx.superfences and loads Mermaid 11.4.1 from jsDelivr plus `docs/js/mermaid-init.js` (`mkdocs.yml`).
- SonarQube Cloud automatic analysis reads `.sonarcloud.properties`; Codecov upload/status configuration is in `.github/workflows/tests.yml`, `.github/workflows/publish.yml` and `codecov.yml`. These are development services rather than runtime package dependencies.
- Localization: `settings_i18n.py`, German package catalogs under `locale/de/LC_MESSAGES/`, and tasks in `taskfile.yaml`.

## Platform Requirements

**Development:**
- Python >=3.12, uv and Task for `task dev` (`taskfile.yaml`); direct pip/venv example setup is exercised across Linux/macOS/Windows by `.github/workflows/readme-examples.yml`.
- Node/npm for JS tests, as declared in `package.json`; the Django wheel has no Node runtime requirement.
- Multiple Python versions for the full nox matrix; broad pytest runs use `-n auto` (`noxfile.py`).
- GNU gettext tooling for translation tasks in `taskfile.yaml`.
- Optional Docker/Cloudflare development tunnel through `task cf`; `taskfile.yaml` references `dev/docker-compose.yaml` and local `dev/.env`.

**Production:**
- A consuming Django project owns database, authentication, template inheritance and staticfile delivery (`src/crud_views/lib/settings.py`, `src/crud_views/lib/views/`).
- Public example deploys on Render using Python 3.13, one Gunicorn worker, WhiteNoise and ephemeral SQLite (`render.yaml`, `examples/bootstrap5/project/settings_demo.py`).
- Package publishes to PyPI; docs use Read the Docs (`.github/workflows/publish.yml`, `.readthedocs.yaml`).

---

*Stack analysis: 2026-12-03*
