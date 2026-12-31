---
last_mapped_commit: 2137e75f90fb7ac711f1ff7175005f28393f240c
last_mapped_at: 2026-12-31
---
# Technology Stack

**Analysis Date:** 2026-12-31

## Languages

**Primary**

- Python 3.12 or newer implements the Django apps under `src/`. The distribution metadata in `pyproject.toml` lists Python 3.12 through 3.15.

**Secondary**

- Django templates render Bootstrap 5 markup in `src/crud_views/templates/`. Browser behavior lives in JavaScript under `src/crud_views/static/crud_views/js/` and extension static directories.
- GNU gettext catalogs under `src/crud_views/locale/` supply translations. Use `settings_i18n.py` and `scripts/check_i18n.py` for translation checks.

## Runtime

**Environment**

- The host Django process imports the apps and serves their class-based views. Django 4.2.8 is the declared minimum in `pyproject.toml`.
- `noxfile.py` tests Django 4.2, 5.2, 6.0 and 6.1 against Python 3.12–3.15. It skips Django 4.2 on Python 3.14 and 3.15.

**Package managers**

- Use uv for the Python development environment and builds. `taskfile.yaml` installs the project with `all,dev,test,examples` extras and `requirements/demo.txt`. Python dependency ranges live in `pyproject.toml` and `requirements/demo.txt`. The local `uv.lock` is untracked and ignored by `.gitignore`.
- The private test harness declares Node `>=20` in `package.json`. In `package-lock.json`, `node_modules/vitest` requires `^22.12.0 || ^24.0.0 || >=26.0.0` and `node_modules/jsdom` requires `^22.22.2 || ^24.15.0 || >=26.0.0`.
- Use Node 22.22.2 or a later 22.x release and run `npm ci --ignore-scripts` to satisfy both locked ranges and match `.github/workflows/js.yml`.

## Frameworks

**Core**

- Django generic views provide the request lifecycle. `src/crud_views/lib/views/list.py` combines the package's `CrudView` mixin with Django's `ListView`.
- Pydantic 2.9.0 or newer models the ViewSet registry, settings and session data in `src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/settings.py` and `src/crud_views/lib/session.py`.

**Testing**

- `pyproject.toml` defines the `test` extra with pytest, pytest-django, pytest-xdist, pytest-cov, pytest-mock and pytest-random-order. Run `pytest tests -n auto` for the local suite or `task test` for Nox sessions.
- `noxfile.py` installs the distribution into isolated uv environments, checks import provenance and runs library and example suites. The dependency floor sessions exercise minimum runtime versions and targeted crispy and manage behavior.
- `package.json` declares Vitest ^5.1.2, jsdom ^31.3.0 and jQuery ~3.7.1. Run `npm test` and `npm run test:integration` using `vitest.config.js` and `vitest.integration.config.js` respectively.

**Build and development**

- Hatchling builds the wheel and source distribution from `pyproject.toml`. Use `task build` to run `uv build` followed by `scripts/check_dist.py`. The distribution checks in `noxfile.py` also run `scripts/check_navigation_dist.py`.
- Ruff >=0.17,<0.18 uses 120 columns, double quotes and space indentation. `pyproject.toml` selects E, F, I, UP, B, C4, SIM and RUF rules. `.pre-commit-config.yaml` runs formatting.
- CI installs hash-pinned Nox 2026.10.20, uv 0.14.0, Ruff 0.17.8 and build 1.6.1 from `.github/requirements/ci.txt`. Edit `.github/requirements/ci.in` to change the input ranges.
- MkDocs >=1.6.1 uses `mkdocs.yml`. Run `task docs` for the local site on port 8001. CI and Read the Docs use `docs/requirements.txt`, which pins MkDocs 1.6.1 and pymdown-extensions 14.0 from `docs/requirements.in`. Version updates use bump-my-version via `taskfile.yaml`.

## Key Dependencies

**Required runtime floors from `pyproject.toml`**

- django-tables2 2.5.3 and django-filter 21.1 supply table and filter mixins in `src/crud_views/lib/views/mixins.py`.
- django-crispy-forms 2.0 and crispy-bootstrap5 2023.10 supply form layouts and rendering in `src/crud_views/lib/crispy/`.
- python-box 6.0.2 supports settings in `src/crud_views/lib/settings.py`. typing-extensions 4.12.0 supplies typing compatibility.

**Optional runtime extras**

- `workflow` installs django-fsm-2 >=4.0.0 and django-fsm-2-admin >=2.0.1 for `src/crud_views_workflow/`.
- `polymorphic` installs django-polymorphic >=4.6.0 for `src/crud_views_polymorphic/`.
- `ordered` installs django-ordered-model >=3.4.3 for `src/crud_views/lib/views/action_ordered.py`.
- `guardian` installs django-guardian >=3.3.1 for `src/crud_views_guardian/`. The `all` extra combines these four runtime extras in `pyproject.toml`.

## Configuration

**Environment**

- Configure apps and middleware in the host Django settings. See `examples/bootstrap5/project/settings.py` for the Bootstrap 5 template pack and installed apps.
- `src/crud_views/lib/settings.py` reads `CRUD_VIEWS_*` settings including `CRUD_VIEWS_EXTENDS`, `CRUD_VIEWS_MANAGE_VIEWS_ENABLED` and `CRUD_VIEWS_ASSETS_BUNDLED`. Use `src/crud_views/checks.py` to trace check failures.
- Set `CRUD_VIEWS_INACCESSIBLE_ACTIONS` to `hide` (default), `disable` or a `dict` mapping both `permission` and `state` to those modes. `src/crud_views/lib/settings.py` reports `crud_views.E104` for invalid values.

**Build**

- `pyproject.toml` declares `django-crud-views` 1.0.0rc1 under MIT. The wheel includes six packages under `src/` with their templates, static assets and translations.
- The source archive uses an explicit inclusion list in `pyproject.toml` covering source, tests, docs, examples, Nox configuration, metadata, license, README and changelog. Update `scripts/check_dist.py` alongside changes to that contract.

## Platform Requirements

**Development**

- Use Python, uv and Task for the commands in `taskfile.yaml`. Add Node and npm for JavaScript checks. The test project uses SQLite in `tests/test1/conftest.py`.

**Production**

- Install the package in a compatible Django project and configure static files and templates. The hosted demo uses Python 3.13, Django 6.1, Gunicorn and WhiteNoise via `render.yaml` and `requirements/demo.txt`.

---

*Stack analysis: 2026-12-31*
