---
last_mapped_commit: d7ccbe432b8f85a12713c7d02024cd793a77759d
last_mapped_at: 2026-12-21
---
# Technology Stack

**Analysis Date:** 2026-12-21

## Languages

**Primary:**
- Python >=3.12 — six reusable Django applications in `src/`; declared support includes Python 3.12–3.15 (`pyproject.toml`).

**Secondary:**
- JavaScript — component adapters, modal requests, conditional controls, formsets and bulk actions (`src/crud_views/static/crud_views/js/`).
- Django template language / HTML and CSS — server-rendered pages, components and styles (`src/crud_views/templates/`, `src/crud_views/static/crud_views/css/`).
- YAML and TOML — CI, tasks, documentation and distribution configuration (`.github/workflows/`, `taskfile.yaml`, `mkdocs.yml`, `pyproject.toml`).

## Runtime

**Environment:**
- Django >=4.2.8 on Python >=3.12; the consumer supplies the server, settings and database (`pyproject.toml`, `src/crud_views/lib/view/base.py`).
- Nox tests Django 4.2, 5.2, 6.0 and 6.1 against Python 3.12–3.15; Django 4.2 on Python 3.14/3.15 is skipped (`noxfile.py`).
- Node >=20 is declared for development-only JavaScript testing; CI selects Node 22 (`package.json`, `.github/workflows/js.yml`).

**Package Manager:**
- uv creates development environments, installs Python dependencies and backs Nox sessions; a uv version is not specified in `taskfile.yaml` or `noxfile.py`.
- pip installs hashed CI/docs requirements and deployment dependencies (`.github/requirements/ci.txt`, `docs/requirements.txt`, `render.yaml`).
- npm manages the private JS test project; `package-lock.json` is present and CI uses `npm ci --ignore-scripts` (`package.json`, `.github/workflows/js.yml`).
- `.gitignore` excludes the local `uv.lock` from version control. Runtime minima live in `pyproject.toml`, and hashed CI and docs requirements pin their respective tool environments (`.github/requirements/ci.txt`, `docs/requirements.txt`).

## Frameworks

**Core:**
- Django >=4.2.8 — CBVs, ORM, auth, sessions, messages, templates, checks and staticfiles (`src/crud_views/lib/views/`, `src/crud_views/checks.py`, `pyproject.toml`).
- Pydantic >=2.9.0 — typed ViewSet registries, settings and report schemas (`src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/settings.py`, `src/crud_views/lib/manage_report.py`).
- Bootstrap 5 — stock theme delivered by core; example host loads Bootstrap 5.3.3 (`src/crud_views/templates/`, `examples/bootstrap5/project/templates/project/base.html`).
- CoreUI and Tabler are separate downstream theme applications linked from `README.md`, `docs/index.md` and `docs/reference/theme.md`; the Bootstrap example showcases their captured screens without switching its own theme (`examples/bootstrap5/theming/templates/theming/index.html`).
- Six wheel package targets are declared in `pyproject.toml`; extras install optional dependencies while `INSTALLED_APPS` activates Django applications:
  - `crud_views`: ViewSets, CRUD/actions, nested authorization, tables, forms, formsets, bulk operations and diagnostics (`src/crud_views/apps.py`, `src/crud_views/lib/`).
  - `crud_views_object_detail`: property-grid detail rendering and tabs; app label `cvod` (`src/crud_views_object_detail/apps.py`, `src/crud_views_object_detail/lib/`).
  - `crud_views_workflow`: FSM transitions and database audit records (`src/crud_views_workflow/lib/`, `src/crud_views_workflow/models.py`).
  - `crud_views_polymorphic`: content-type selection and typed CRUD views (`src/crud_views_polymorphic/lib/`).
  - `crud_views_guardian`: object permissions and permission management; app label `cvg` (`src/crud_views_guardian/apps.py`, `src/crud_views_guardian/lib/`).
  - `crud_views_experimental`: explicitly installed experimental navigation and checks (`src/crud_views_experimental/apps.py`, `src/crud_views_experimental/navigation/`).

**Testing:**
- pytest, pytest-django, pytest-xdist, pytest-cov, pytest-mock and pytest-random-order — versions unbounded in the test extra (`pyproject.toml`).
- Nox with uv — installed-package matrix and dedicated floor, packaging, example and translation sessions (`noxfile.py`).
- Vitest ^5.1.0, jsdom ^31.0.0, jQuery ~3.7.1 — development-only JS harness (`package.json`, `vitest.config.js`, `vitest.integration.config.js`).
- lxml, cssselect, polib and PyYAML — HTML, translation and configuration assertions (`pyproject.toml`).
- Coverage includes all six apps, maps installed site-packages files to `src/` and enforces 88% overall coverage (`pyproject.toml`).

**Build/Dev:**
- Hatchling builds the wheel and source distribution. The checkout declares version `1.0.0rc1` (`pyproject.toml`, `src/crud_views/__init__.py`).
- Go Task v3 syntax — setup, formatting, build, tests, examples and gettext tasks (`taskfile.yaml`).
- Ruff >=0.17,<0.18 — formatting/linting, 120-column lines, double quotes; CI input narrows the floor to >=0.17.4 (`pyproject.toml`, `.github/requirements/ci.in`).
- pre-commit runs Ruff formatting; bump-my-version synchronizes metadata, README and docs and creates version commits/tags (`.pre-commit-config.yaml`, `pyproject.toml`).
- MkDocs >=1.6.1, awesome-pages >=2.10.1, mkdocs-get-deps >=0.2.0 and pymdown-extensions >=10.0 — documentation (`docs/requirements.in`, `mkdocs.yml`).
- GNU gettext — German catalog extraction/compilation and real-tool acceptance checks (`taskfile.yaml`, `scripts/check_i18n.py`, `noxfile.py`).

## Key Dependencies

**Critical:**
- `django-tables2 >=2.5.3` — tables and list rendering (`src/crud_views/lib/table/`, `src/crud_views/lib/views/mixins.py`, `pyproject.toml`).
- `django-filter >=21.1` — list filtering integrated with persistent query state (`src/crud_views/lib/views/mixins.py`, `pyproject.toml`).
- `django-crispy-forms >=2.0`, `crispy-bootstrap5 >=2023.10` — form layouts and Bootstrap controls (`src/crud_views/lib/crispy/`, `src/crud_views/lib/formsets/`, `pyproject.toml`).
- `python-box >=6.0.2` — attribute-accessible asset settings (`src/crud_views/lib/settings.py`, `pyproject.toml`).
- `typing-extensions >=4.12.0` — typing support for schema/model code (`src/crud_views/lib/manage_report.py`, `pyproject.toml`).

**Infrastructure:**
- The `workflow` extra installs `django-fsm-2 >=4.0.0` and `django-fsm-2-admin >=2.0.1`. Import from `django_fsm` and opt into `ConcurrentTransitionMixin` on the consumer model to detect conflicting saves (`pyproject.toml`, `src/crud_views_workflow/lib/execution.py`, `docs/reference/workflow_view.md`).
- `polymorphic`: `django-polymorphic >=4.6.0` (`pyproject.toml`, `src/crud_views_polymorphic/lib/create_select.py`).
- `ordered`: `django-ordered-model >=3.4.3` (`pyproject.toml`, `src/crud_views/lib/ordered.py`).
- `guardian`: `django-guardian >=3.3.1`; also directly included in test dependencies (`pyproject.toml`, `src/crud_views_guardian/lib/permissions.py`).
- `all` aggregates workflow, polymorphic, ordered and guardian extras (`pyproject.toml`).
- django-pipeline is an optional host integration and test dependency, not a core runtime dependency; `cv_sources()` produces lazy asset lists without importing pipeline (`src/crud_views/lib/pipeline.py`, `pyproject.toml`).
- Demo only: Gunicorn >=23, WhiteNoise >=6.9 and django-ratelimit >=4.1 (`requirements/demo.txt`, `examples/bootstrap5/project/settings_demo.py`).

## Configuration

**Environment:**
- Configure through Django settings, primarily `CRUD_VIEWS_*`; most settings are captured in a Pydantic singleton at import time (`src/crud_views/lib/settings.py`).
- Supply `CRUD_VIEWS_EXTENDS` with a resolvable host layout; Django checks validate layout existence and configuration (`src/crud_views/lib/settings.py`, `src/crud_views/checks.py`).
- Object-detail options use `CRUD_VIEWS_OBJECT_DETAIL_*` (`src/crud_views_object_detail/lib/conf.py`).
- Experimental `CRUD_VIEWS_NAVS`, navigation diagnostics and label-mode default floors use call-time settings reads (`src/crud_views_experimental/navigation/_integration.py`, `src/crud_views_experimental/navigation/_diagnostics.py`, `src/crud_views/lib/view/label_mode.py`).
- The host selects the crispy and table templates. The Bootstrap example sets `CRISPY_TEMPLATE_PACK = "bootstrap5"` and `DJANGO_TABLES2_TEMPLATE = "crud_views/table/bootstrap5.html"` (`examples/bootstrap5/project/settings.py`, `docs/getting_started/tutorial-1-setup.md`).
- Theme selection uses same-name templates and Django app order; `CRUD_VIEWS_THEME` is ignored with W110 (`src/crud_views/lib/settings.py`, `docs/reference/theme.md`).
- Use startup registration in `AppConfig.ready()` for assets, semantic icons, classes, label defaults and browser integration (`src/crud_views/lib/assets.py`, `src/crud_views/lib/icons.py`, `src/crud_views/lib/button_classes.py`, `src/crud_views/lib/view/label_mode.py`).
- Stock card primary actions use `btn btn-outline-primary btn-sm`; secondary, tertiary, danger and menu-toggle slots use `btn btn-outline-secondary btn-sm`. Configure overrides per `location:slot` through `CRUD_VIEWS_BUTTON_CLASSES`; variants retain their semantic meaning independently of visual emphasis (`src/crud_views/lib/button_classes.py`, `docs/reference/buttons.md`).
- Stable browser exports are `register_js_namespace`, `register_tooltip_placements`, and `register_data_prefix`; defaults are Bootstrap namespace and `bs` prefix (`src/crud_views/lib/__init__.py`, `src/crud_views/lib/js_config.py`, `src/crud_views/lib/data_prefix.py`, `docs/reference/theme.md`).
- Six CSS tokens expose stock fallback chains; theme roots own token mappings (`docs/reference/theme.md`, `src/crud_views/static/crud_views/css/`).
- Follow the developer-maintainability constraint: bounded, explainable, opt-in integrations with explicit runtime/query costs (`CLAUDE.md`).

**Build:**
- `pyproject.toml` owns metadata, wheel targets, sdist allowlist, Ruff, pytest, coverage and version synchronization.
- Sdist includes `src`, `tests`, `docs`, `examples`, `noxfile.py`, `README.md`, `CHANGELOG.md`, `LICENSE`, `pyproject.toml`; planning/review artifacts stay out (`pyproject.toml`, `scripts/check_dist.py`).
- `task build` runs `uv build` and distribution checks; Nox additionally checks navigation packaging (`taskfile.yaml`, `noxfile.py`, `scripts/check_navigation_dist.py`).
- `package.json` defines a private JS test project rather than a production asset build; Django serves packaged files from `src/crud_views/static/`.
- `mkdocs.yml` and `docs/.pages` configure documentation; `.readthedocs.yaml` selects Ubuntu 24.04/Python 3.12.

## Platform Requirements

**Development:**
- Python >=3.12, uv and Task for the task workflow; `task dev` installs `[all,dev,test,examples]` plus demo requirements (`taskfile.yaml`).
- Node/npm for JS tests and example JSON-consumer checks; CI selects Node 22 (`package.json`, `.github/workflows/tests.yml`).
- GNU gettext for complete translation checks (`noxfile.py`, `.github/workflows/lint.yml`).
- Broad Python runs use multicore pytest; matrix suites test installed distributions with request recorder off and on (`noxfile.py`, `CLAUDE.md`).
- `dependency_floors` installs every declared core/optional minimum on Python 3.12, verifies exact versions/provenance and runs all tests in both modes with four workers; CI invokes it explicitly (`noxfile.py`, `.github/workflows/tests.yml`).
- `crispy_floor` exercises crispy minima on Django 4.2/6.0; manual `manage_report_floor` proves reports at Pydantic 2.9.0 and requires a fresh `CV_MANAGE_SCHEMA_EXPORT_DIR` (`noxfile.py`).

**Production:**
- Install the wheel into a consuming Django project and configure database, auth, templates, staticfiles and required apps (`pyproject.toml`, `docs/getting_started/tutorial-1-setup.md`).
- Host UI assets and icon library; jQuery is needed for formsets rather than core pages (`examples/bootstrap5/project/templates/project/base.html`).
- Public demo uses Render/Python 3.13/Django >=6.1,<6.2, one Gunicorn worker, SQLite and WhiteNoise; daily restarts reset data (`render.yaml`, `.github/workflows/demo.yml`, `examples/bootstrap5/project/settings_demo.py`).

---

*Stack analysis: 2026-12-21*
