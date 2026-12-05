---
last_mapped_commit: 2f390b547a4b96f95518d50d3b2c92e1a117ee29
last_mapped_at: 2026-12-05
---
# Technology Stack

**Analysis Date:** 2026-12-05

## Languages

**Primary:**
- Python >=3.12 implements the reusable Django library. Distribution version is 0.30.0 (`pyproject.toml`, `src/crud_views/__init__.py`).

**Secondary:**
- Django templates and HTML implement server-rendered pages under `src/crud_views/templates/` and extension template directories.
- JavaScript and CSS ship as static assets without a production npm build (`src/crud_views/static/crud_views/js/`, `src/crud_views/static/crud_views/css/`).
- GNU gettext PO/MO catalogues provide German translations across the six `src/crud_views*/locale/de/LC_MESSAGES/` trees; extraction and validation use `settings_i18n.py` and `scripts/check_i18n.py`.

## Runtime

**Environment:**
- Python >=3.12 and Django >=4.2.0 are declared package requirements. Classifiers list Python 3.12/3.13/3.14/3.15 and Django 4.2/5.2/6.0/6.1 (`pyproject.toml`).
- Tests and example sessions select those four Python and Django series; Django 4.2 on Python 3.14/3.15 is explicitly skipped (`noxfile.py`, `.github/workflows/tests.yml`). These are configured checks, not results from an executed matrix audit.
- Node >=20 is declared for the private development test harness; JS CI selects Node 22. Node is not a Python package runtime dependency (`package.json`, `.github/workflows/js.yml`).

**Package Manager:**
- uv creates environments and installs extras through Task; nox uses `venv_backend="uv"`. No project-wide uv version constraint is declared (`taskfile.yaml`, `noxfile.py`).
- npm manages JS test dependencies; CI uses `npm ci --ignore-scripts` (`package.json`, `.github/workflows/js.yml`, `.github/workflows/tests.yml`).
- Lockfiles are present: `uv.lock`, `package-lock.json`. Separate hashed tool/docs requirements are `.github/requirements/ci.txt` and `docs/requirements.txt`.
- Nox resolves project dependencies during installation rather than enforcing `uv.lock`; distinguish a lock resolution from declared minimum support (`noxfile.py`).

## Frameworks

**Core:**
- Django >=4.2.0 supplies CBVs, ORM, forms, templates, auth, sessions, messages, system checks and staticfiles (`pyproject.toml`, `src/crud_views/lib/views/`, `src/crud_views/checks.py`).
- Pydantic >=2.2.1 validates ViewSets, resources, settings and report schemas (`src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/resource.py`, `src/crud_views/lib/settings.py`).
- Bootstrap 5 is the bundled template theme. The example host loads Bootstrap 5.3.3, Font Awesome 6.7.2 and jQuery 3.7.1 from CDNs; these example pins do not establish a tested minimum Bootstrap target (`examples/bootstrap5/project/templates/project/base.html`).
- Browser UI adapters default to a Bootstrap namespace and support host configuration (`src/crud_views/static/crud_views/js/adapters.js`, `src/crud_views/lib/js_config.py`).

**Testing:**
- pytest, pytest-django, pytest-xdist, pytest-cov, pytest-mock, pytest-random-order and nox are test-extra dependencies without minimum versions (`pyproject.toml`, `noxfile.py`).
- lxml/cssselect inspect rendered HTML; polib inspects catalogues; PyYAML supports documentation/navigation contract tests. GNU gettext is installed by lint/release CI for real i18n checks (`pyproject.toml`, `tests/docs_navigation.py`, `.github/workflows/lint.yml`, `.github/workflows/publish.yml`).
- Vitest ^5.1.0, jsdom ^31.0.0 and jQuery ~3.7.1 are dev dependencies (`package.json`). `vitest.config.js` selects `tests/js/**/*.test.js`; `vitest.integration.config.js` selects `tests/js-integration/**/*.test.js` separately.
- Coverage includes all six packaged apps and enforces 88% overall (`pyproject.toml`).

**Build/Dev:**
- Hatchling builds wheels and sdists (`pyproject.toml`). Distribution allowlists and navigation packaging are checked by `scripts/check_dist.py` and `scripts/check_navigation_dist.py` in the nox package session (`noxfile.py`).
- Go Task runs setup, formatting, checks, packaging, nox, docs and gettext (`taskfile.yaml`).
- Ruff >=0.17,<0.18 is the dev requirement; CI bootstrap narrows this to >=0.17.4,<0.18. Configuration uses 120 columns, double quotes and import sorting (`pyproject.toml`, `.github/requirements/ci.in`).
- Pre-commit runs ruff-check and ruff-format at hook revision v0.17.1 (`.pre-commit-config.yaml`).
- bump-my-version synchronizes package version, core `__version__`, README and docs (`pyproject.toml`). MkDocs >=1.6.1, awesome-pages >=2.10.1, get-deps >=0.2.0 and pymdown-extensions >=10.0 build docs (`docs/requirements.in`, `mkdocs.yml`).

## Key Dependencies

**Critical:**
Treat these as declared requirements, not proof that each floor runs in CI (`pyproject.toml`):

| Dependency | Declared minimum | Integration location |
|------------|------------------|----------------------|
| Django | 4.2.0 | `src/crud_views/lib/views/` |
| Pydantic | 2.2.1 | `src/crud_views/lib/viewset/__init__.py` |
| python-box | 6.0.2 | `src/crud_views/lib/settings.py` |
| django-tables2 | 2.5.3 | `src/crud_views/lib/views/list.py` |
| django-filter | 21.1 | `src/crud_views/lib/views/list.py` |
| typing-extensions | 4.7.1 | `pyproject.toml` |
| django-crispy-forms | 2.0 | `src/crud_views/lib/crispy/` |
| crispy-bootstrap5 | 2023.10 | `src/crud_views/lib/crispy/` |

**Infrastructure:**
- `workflow`: django-fsm-2 >=4.0.0 and django-fsm-2-admin >=2.0.1; imports use `django_fsm` (`pyproject.toml`, `src/crud_views_workflow/lib/`).
- `polymorphic`: django-polymorphic >=3.1.0 for model-specific forms and views (`pyproject.toml`, `src/crud_views_polymorphic/lib/`).
- `guardian`: django-guardian >=2.4 for per-object permissions (`pyproject.toml`, `src/crud_views_guardian/lib/`).
- `ordered`: django-ordered-model >=3.4.3; ordered views belong to the core app, not a seventh app (`pyproject.toml`, `src/crud_views/lib/ordered.py`, `src/crud_views/lib/views/action_ordered.py`).
- `all` combines workflow/polymorphic/ordered/guardian extras. All six app directories ship in every wheel; extras install dependencies but do not activate Django apps (`pyproject.toml`).
- django-pipeline is a test-extra dependency; optional bundling uses settings-safe helpers without a required runtime import (`pyproject.toml`, `src/crud_views/lib/pipeline.py`).
- Gunicorn >=23, WhiteNoise >=6.9 and django-ratelimit >=4.1 are deployment-only demo dependencies (`requirements/demo.txt`).

## Configuration

**Environment:**
- Configure the host's Django settings; the package does not require dotenv loading. Most core `CRUD_VIEWS_*` values are captured by a Pydantic singleton (`src/crud_views/lib/settings.py`).
- Set a resolvable `CRUD_VIEWS_EXTENDS` to a CRUD layout, with `cv_content` in its inheritance chain; E100 reports absent/missing templates and W111 reports a provably missing content block in a readable literal Django-template chain. Dynamic parents, unreadable parents and non-Django backends are not proof of absence; the check does not render templates (`src/crud_views/lib/settings.py`, `tests/test1/test_settings_checks.py`).
- Follow the two-template recipe: a site base owns HTML/assets/messages and a CRUD layout owns heading/actions/filter/content. The documented layout contract includes `cv_content`, `cv_filter`, `cv_header`, `cv_context`, `cv_paragraph`, `cv_breadcrumb` and `cv_navbar`; place `cv_config` before `cv_js` and emit `cv_css` and `cv_messages` explicitly (`docs/reference/templates.md`, `examples/bootstrap5/project/templates/project/base.html`, `examples/bootstrap5/project/templates/project/crud_views.html`).
- Configure crispy Bootstrap packs and context processors using `examples/bootstrap5/project/settings.py`. Supply Bootstrap and default-icon Font Awesome assets through the host; neither browser library is a Python package dependency (`docs/reference/templates.md`).
- Activate extensions explicitly through `INSTALLED_APPS`. Experimental navigation registers only when its app is installed; its raw navigation mapping/diagnostics are read at call time (`src/crud_views_experimental/apps.py`, `src/crud_views_experimental/navigation/_integration.py`, `src/crud_views_experimental/navigation/_diagnostics.py`).
- Object-detail packs use `CRUD_VIEWS_OBJECT_DETAIL_*` settings (`src/crud_views_object_detail/lib/conf.py`). Theme apps override `crud_views/` templates through app ordering; `CRUD_VIEWS_THEME` is ignored with a warning (`src/crud_views/lib/settings.py`).
- Developer maintainability is a hard project constraint: prefer explainable, bounded, opt-in integrations and account for hidden state and query costs (`CLAUDE.md`).
- Use documented public import paths and stability tiers rather than treating dependency imports or implementation modules as extension APIs. The 1.0 policy explicitly distinguishes stable/provisional/internal names; examples include stable `ListViewFilterFormHelper`, `FilterContextButton`, `NaturalDayColumn` and `NaturalTimeColumn` re-exports, and provisional `cv_is_modal_request` (`docs/development/stability.md`, `src/crud_views/lib/views/__init__.py`, `src/crud_views/lib/view/__init__.py`, `src/crud_views/lib/table/__init__.py`, `tests/test1/test_public_api_surface.py`).
- Use the checklist-first migration guide for upgrade requirements and silent rendering changes; its detailed anchors and migration recipes remain addressable. Template-tag tiers have a dedicated catalogue (`docs/migrating-1.0.md`, `docs/reference/template_tags.md`, `tests/docs_navigation.py`).

**Build:**
- Wheel packages: `src/crud_views`, `src/crud_views_experimental`, `src/crud_views_workflow`, `src/crud_views_polymorphic`, `src/crud_views_guardian`, `src/crud_views_object_detail` (`pyproject.toml`).
- Sdist allowlist includes source/tests/docs/examples/noxfile/README/changelog/license/metadata, excluding planning and design artifacts (`pyproject.toml`, `scripts/check_dist.py`).
- JS/CSS ship directly as static files; hosts can bundle local registry entries using `cv_sources()` and `CRUD_VIEWS_ASSETS_BUNDLED` (`src/crud_views/lib/assets.py`, `src/crud_views/lib/pipeline.py`).

## Platform Requirements

**Development:**
- Python 3.12+, uv and Task support the documented setup; Node/npm support JS tests; GNU gettext supports catalogue work (`taskfile.yaml`, `package.json`, `noxfile.py`).
- Broad verification uses pytest-xdist. Nox tests installed distributions with request-access recording off and on; examples run separately (`noxfile.py`).
- `crispy_floor` pins crispy-forms 2.0 and crispy-bootstrap5 2023.10 on Python 3.12/Django 4.2 and 6.0 for a selected feature suite; `manage_report_floor` pins Pydantic 2.2.1 on Python 3.12/Django 5.2 for selected report/trace tests and requires `CV_MANAGE_SCHEMA_EXPORT_DIR` (`noxfile.py`).
- Neither focused floor session is selected by CI workflows. Complete lowest-direct CI coverage and documented Bootstrap target belong to Phase 07.2/STAB-05. Preserve that ownership and the schema export requirement; ordinary version-matrix runs are not all-floor evidence (`.planning/ROADMAP.md`, `noxfile.py`, `.github/workflows/tests.yml`).

**Production:**
- Downstream Django applications own databases, server, middleware, settings and static delivery; this product is a reusable library (`pyproject.toml`, `examples/bootstrap5/project/settings.py`).
- The Render demo uses Python 3.13, Django >=6.1,<6.2, one Gunicorn worker, WhiteNoise and ephemeral SQLite; each start migrates/seeds a fresh database (`render.yaml`, `examples/bootstrap5/project/settings_demo.py`). These are example deployment choices.
- README startup is smoke-tested on Linux, macOS and Windows using Python 3.13 (`.github/workflows/readme-examples.yml`).

---

*Stack analysis: 2026-12-05*
