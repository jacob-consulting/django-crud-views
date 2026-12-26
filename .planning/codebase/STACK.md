---
last_mapped_commit: d90536802061b2b110b4dbca22f40759b9253cd9
last_mapped_at: 2026-12-26
---
# Technology Stack

**Analysis Date:** 2026-12-26

## Languages

- Python 3.12+ implements the reusable Django apps (`pyproject.toml`, `src/`).
- Django templates, HTML, and CSS provide the server-rendered UI (`src/crud_views/templates/`, `src/crud_views/static/crud_views/css/`). JavaScript handles components, modal requests, conditional controls, formsets, and bulk selection (`src/crud_views/static/crud_views/js/`).
- TOML and YAML configure packaging, tooling, CI, and hosting (`pyproject.toml`, `taskfile.yaml`, `.github/workflows/`, `render.yaml`).

## Runtime

**Environment**

- The distribution is `django-crud-views` `1.0.0rc1` and declares Python >=3.12 and Django >=4.2.8 (`pyproject.toml`, `src/crud_views/__init__.py`).
- The Nox matrix selects Django 4.2, 5.2, 6.0, and 6.1 on Python 3.12 through 3.15. It skips Django 4.2 on Python 3.14 and 3.15 (`noxfile.py`). The matrix series are separate from the lower bounds in the package metadata (`pyproject.toml`).
- The JavaScript test project declares Node >=20, with additional engine constraints in the dependency lock. CI selects Node 22 (`package.json`, `package-lock.json`, `.github/workflows/js.yml`, `.github/workflows/tests.yml`).

**Package management**

- uv creates the development virtual environment, installs extras, and backs Nox sessions (`taskfile.yaml`, `noxfile.py`). The local `uv.lock` is ignored (`.gitignore`). CI pins its tools with hashes, and docs have their own hashed requirements (`.github/requirements/ci.txt`, `docs/requirements.txt`).
- npm installs the private browser test harness from `package-lock.json`; the library serves its JavaScript and CSS through Django staticfiles (`package.json`, `src/crud_views/static/`).

## Frameworks

**Core**

- Django provides class-based views, ORM, auth, sessions, messages, templates, checks, and staticfiles (`src/crud_views/lib/views/`, `src/crud_views/checks.py`). Pydantic >=2.9.0 provides ViewSet, settings, and management report models (`pyproject.toml`, `src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/settings.py`, `src/crud_views/lib/manage_report.py`).
- The wheel includes six Django apps. Consumer app registration is via `INSTALLED_APPS` (`pyproject.toml`, `examples/bootstrap5/project/settings.py`).
- Project system checks can use Django's URL resolver through `crud_views.checks.url_configuration_loaded()` and inspect the in-process registry with `ViewSet.registered()` (`src/crud_views/checks.py`, `src/crud_views/lib/viewset/__init__.py`, `docs/reference/check_ids.md`).

| App | Responsibility | Location |
| --- | --- | --- |
| `crud_views` | CRUD, viewsets, tables, forms, formsets, bulk actions, and the stock Bootstrap 5 theme | `src/crud_views/` |
| `crud_views_object_detail` | Property-grid details and tabs, app label `cvod` | `src/crud_views_object_detail/apps.py`, `src/crud_views_object_detail/lib/` |
| `crud_views_workflow` | State transitions and stored audit records | `src/crud_views_workflow/lib/`, `src/crud_views_workflow/models.py` |
| `crud_views_polymorphic` | Content-type selection and typed CRUD views | `src/crud_views_polymorphic/lib/` |
| `crud_views_guardian` | Object permissions and permission management, app label `cvg` | `src/crud_views_guardian/apps.py`, `src/crud_views_guardian/lib/` |
| `crud_views_experimental` | Opt-in navigation and its system checks | `src/crud_views_experimental/apps.py`, `src/crud_views_experimental/navigation/` |

**Testing**

- pytest with pytest-django, pytest-xdist, pytest-cov, pytest-random-order, and pytest-mock drives Python tests. lxml, cssselect, polib, and PyYAML support assertions (`pyproject.toml`, `tests/test1/`). Coverage maps installed code to `src/` and sets an 88% overall floor across the six apps (`pyproject.toml`).
- Vitest ^5.1.0, jsdom ^31.0.0, and jQuery ~3.7.1 run the development-only JavaScript unit and Python-rendered HTML integration harnesses (`package.json`, `vitest.config.js`, `vitest.integration.config.js`, `tests/js/`, `tests/js-integration/`).

**Build and development**

- Hatchling builds distributions. Go Task runs environment setup, examples, formatting, checks, builds, and gettext operations (`pyproject.toml`, `taskfile.yaml`).
- Ruff >=0.17,<0.18 uses 120 columns and double quotes. CI's input floor is 0.17.4. pre-commit registers Ruff lint and format hooks (`pyproject.toml`, `.github/requirements/ci.in`, `.pre-commit-config.yaml`).
- bump-my-version synchronizes the project metadata, Python version constant, README, and docs home page and creates a version commit and `v{new_version}` tag (`pyproject.toml`, `src/crud_views/__init__.py`, `README.md`, `docs/index.md`).
- MkDocs >=1.6.1, mkdocs-awesome-pages-plugin >=2.10.1, mkdocs-get-deps >=0.2.0, and pymdown-extensions >=10.0 drive the docs build (`pyproject.toml`, `docs/requirements.in`, `mkdocs.yml`, `docs/.pages`). GNU gettext supports German locale extraction, compilation, and acceptance checks (`taskfile.yaml`, `noxfile.py`, `scripts/check_i18n.py`).

## Key Dependencies

**Required runtime dependencies**

- django-tables2 >=2.5.3 renders request-bound tables. `ListViewTableMixin` passes the hosting view as `view`, and `TableWithViewContext` stores it for columns and templates (`pyproject.toml`, `src/crud_views/lib/views/mixins.py`, `src/crud_views/lib/table/table.py`). Built-in detail and child link columns depend on this context to check destination access; `check_access=False` is a per-column opt-out (`src/crud_views/lib/table/columns.py`, `docs/reference/list_view.md`).
- django-filter >=21.1 integrates querysets and filter forms with optional persistence in the Django session (`pyproject.toml`, `src/crud_views/lib/views/mixins.py`).
- django-crispy-forms >=2.0 and crispy-bootstrap5 >=2023.10 supply form layouts and the default template pack (`pyproject.toml`, `src/crud_views/lib/crispy/`, `src/crud_views/lib/formsets/`).
- python-box >=6.0.2 provides attribute-accessible asset settings. typing-extensions >=4.12.0 supplies typing utilities for report models (`pyproject.toml`, `src/crud_views/lib/settings.py`, `src/crud_views/lib/manage_report.py`).

**Optional, test, and demo dependencies**

| Scope | Dependencies | Entry point |
| --- | --- | --- |
| `workflow` extra | django-fsm-2 >=4.0.0, django-fsm-2-admin >=2.0.1 | `src/crud_views_workflow/lib/execution.py` |
| `polymorphic` extra | django-polymorphic >=4.6.0 | `src/crud_views_polymorphic/lib/` |
| `ordered` extra | django-ordered-model >=3.4.3 | `src/crud_views/lib/ordered.py`, `src/crud_views/lib/views/action_ordered.py` |
| `guardian` extra | django-guardian >=3.3.1, also in `test` | `src/crud_views_guardian/lib/viewset.py`, `src/crud_views_guardian/lib/permissions.py` |
| `all` extra | Aggregates the four feature extras | `pyproject.toml` |
| `test` and host integration | django-pipeline, with lazy local asset source lists available to hosts | `pyproject.toml`, `src/crud_views/lib/pipeline.py` |
| `examples` extra | Pygments | `pyproject.toml`, `examples/bootstrap5/` |
| Demo deployment | Gunicorn >=23, WhiteNoise >=6.9, django-ratelimit >=4.1 | `requirements/demo.txt`, `examples/bootstrap5/project/settings_demo.py` |

## Configuration

**Environment**

- Set `CRUD_VIEWS_*` in Django settings. Core generally loads settings into a Pydantic singleton. `CRUD_VIEWS_EXTENDS` names the host layout, whose expected `cv_content` block is checked by Django's system checks (`src/crud_views/lib/settings.py`, `src/crud_views/checks.py`). Object detail uses `CRUD_VIEWS_OBJECT_DETAIL_*` (`src/crud_views_object_detail/lib/conf.py`).
- The host chooses the crispy template pack and django-tables2 template. The Bootstrap example selects `bootstrap5` and `crud_views/table/bootstrap5.html` (`examples/bootstrap5/project/settings.py`, `docs/getting_started/tutorial-1-setup.md`). Theme apps override same-name templates by preceding core in `INSTALLED_APPS` (`docs/reference/theme.md`).
- Theme apps register browser namespaces, tooltip placements, data prefixes, assets, icons, and button classes at startup (`src/crud_views/lib/__init__.py`, `src/crud_views/lib/js_config.py`, `src/crud_views/lib/assets.py`, `src/crud_views/lib/icons.py`, `src/crud_views/lib/button_classes.py`). Navigation configuration and diagnostics and label-mode default floors have call-time settings reads (`src/crud_views_experimental/navigation/_integration.py`, `src/crud_views_experimental/navigation/_diagnostics.py`, `src/crud_views/lib/view/label_mode.py`).

**Build**

- `pyproject.toml` declares the six wheel packages and the source distribution allowlist. The sdist includes `src`, `tests`, `docs`, `examples`, `noxfile.py`, `README.md`, `CHANGELOG.md`, `LICENSE`, and `pyproject.toml` (`pyproject.toml`, `scripts/check_dist.py`).
- `task build` runs `uv build` and the allowlist check. Nox builds both distributions and also checks navigation packaging (`taskfile.yaml`, `noxfile.py`, `scripts/check_navigation_dist.py`).

## Platform Requirements

**Development**

- Use Python, uv, and Go Task for `task dev`, which installs `[all,dev,test,examples]` and the demo requirements. Node/npm supports JavaScript tests and the example export consumer check (`taskfile.yaml`, `package.json`, `.github/workflows/tests.yml`).
- Library matrix runs validate installed-package provenance and run multicore pytest with the access recorder off and on. Examples have a separate Nox session (`noxfile.py`). The dedicated dependency-floor CI job verifies exact core and optional runtime minima on Python 3.12 and runs both complete suites with four workers (`.github/workflows/tests.yml`, `noxfile.py`).
- `crispy_floor` checks the crispy pair at its minima on Django 4.2 and 6.0. `manage_report_floor` is a manual check at Pydantic 2.9.0 that uses `CV_MANAGE_SCHEMA_EXPORT_DIR` (`noxfile.py`).

**Production**

- Install the wheel into a consuming Django app with its own database, auth, templates, and staticfiles. The Bootstrap example supplies Bootstrap, Font Awesome, and jQuery for formsets (`docs/getting_started/tutorial-1-setup.md`, `examples/bootstrap5/project/templates/project/base.html`).
- The public Bootstrap demo runs Python 3.13 and Django 6.1 on Render with one Gunicorn worker, WhiteNoise, and ephemeral SQLite. It collects static files during build, then migrates and seeds on startup (`render.yaml`, `examples/bootstrap5/project/settings_demo.py`). Read the Docs builds the documentation on Ubuntu 24.04 with Python 3.12 (`.readthedocs.yaml`).

---

*Stack analysis: 2026-12-26*
