---
last_mapped_commit: f5fdd1db925cd6eabf6e3cb49dc181a6777d9705
last_mapped_at: 2027-01-01
---
# External Integrations

**Analysis Date:** 2027-01-01

## APIs & External Services

**Django package integrations**

- Install `crud_views` and configure the Bootstrap 5 crispy template pack as in `examples/bootstrap5/project/settings.py`. The table and filter mixins combine django-tables2 and django-filter in `src/crud_views/lib/views/mixins.py`.
- Enable `crud_views_object_detail` for property grids through `src/crud_views_object_detail/lib/views.py`. Add `crud_views_experimental` to `INSTALLED_APPS` to register navigation checks in `src/crud_views_experimental/apps.py`.
- Install the `workflow` extra for django-fsm transitions. `src/crud_views_workflow/lib/execution.py` executes transitions through Django transactions. `src/crud_views_workflow/checks.py` checks the FSM and admin modules.
- Install the `polymorphic` extra for the content type picker in `src/crud_views_polymorphic/lib/create_select.py` and type-specific forms in `src/crud_views_polymorphic/lib/create.py`.
- Install the `ordered` extra to enable ordering actions. `src/crud_views/lib/ordered.py` resolves the optional model class for `src/crud_views/lib/views/action_ordered.py`.

**Add-ons and developer tools**

- Reserve `crud_views.E332` and `crud_views.E333` for the external `crud_views_widget_datetimepicker` app. `docs/reference/check_ids.md` assigns these IDs to the vendored directory and source selection checks respectively. Use `tests/test1/test_check_ids.py` when adding checks.
- `docs/ai.md` documents the Claude Code skills from `jacob-consulting/skills`. The optional `django-crud-views-extensions` plugin covers widget apps. The plugin version `1.0.0-rc.1` corresponds to package version `1.0.0rc1`.
- `.github/workflows/downstream.yml` runs advisory compatibility suites for the Tabler and CoreUI themes against the installed core revision.

## Data Storage

**Databases**

- The host configures Django ORM connections through `DATABASES`. `tests/test1/conftest.py` defines two SQLite connections. The demo uses SQLite and migrates and seeds its database at startup in `render.yaml`.
- Apply the workflow migrations in `src/crud_views_workflow/migrations/` when enabling the app. `src/crud_views_workflow/models.py` records transition history in `WorkflowInfo` with a generic object reference, actor, timestamp, comment and JSON data.

**File storage**

- `src/crud_views/lib/assets.py` registers local static paths and external URLs. Django resolves local assets through staticfiles. In bundled mode, configure the bundler to deliver local assets and let the template tags emit external entries.
- Use `src/crud_views/management/commands/cv_assets.py` with `--external` to list CDN assets. The `vendor()` helper in `src/crud_views/lib/vendor.py` downloads files from the configured base URL via `urllib.request`.
- `src/crud_views/checks.py` checks bundle membership and mixed local and remote sources. The demo collects static files in `render.yaml` and serves them through WhiteNoise in `examples/bootstrap5/project/settings_demo.py`.

**Caching and sessions**

- `src/crud_views/lib/session.py` serializes ViewSet and view state into `request.session` under `CRUD_VIEWS_SESSION_DATA_KEY`, which defaults to `viewset` in `src/crud_views/lib/settings.py`.
- The single-worker demo uses Django's local memory cache for rate limiting in `examples/bootstrap5/project/settings_demo.py`.

## Authentication & Identity

**Django authentication**

- `src/crud_views/lib/view/base.py` implements permission checks for protected views. Configure the manage group through `CRUD_VIEWS_MANAGE_GROUP` in `src/crud_views/lib/settings.py`.
- For refused application actions, `src/crud_views/lib/view/visibility.py` prioritizes permission denial over disabled state. `src/crud_views/lib/view/base.py` resolves the display policy from `cv_inaccessible_actions`, then ViewSet `inaccessible_actions`, then `CRUD_VIEWS_INACCESSIBLE_ACTIONS`. Denied manage actions stay hidden as documented in `docs/reference/settings.md`.
- For object permissions install the `guardian` extra and configure `guardian.backends.ObjectPermissionBackend` alongside Django's model backend as in `tests/test1/conftest.py`. Use `GuardianViewSet` from `src/crud_views_guardian/lib/viewset.py` and its matching views in `src/crud_views_guardian/lib/views.py`.
- `GuardianViewSet.default_permissions` in `src/crud_views_guardian/lib/viewset.py` uses Guardian’s configured content type to discover permissions. Follow `docs/reference/guardian.md` when setting `GUARDIAN_GET_CONTENT_TYPE` for proxies or polymorphic models.

## Monitoring & Observability

**Error tracking**

- Django system checks report configuration problems through `src/crud_views/checks.py` and app-specific checks such as `src/crud_views_guardian/checks.py`. Use `python manage.py check` and look up IDs in `docs/reference/check_ids.md`.

**Logs and reports**

- The host handles Django request logging. CI uploads coverage to Codecov through `.github/workflows/tests.yml` using `codecov.yml`. Demo smoke checks run in `.github/workflows/demo.yml`.

## CI/CD & Deployment

**Hosting**

- `.github/workflows/publish.yml` builds and publishes the Python distribution to PyPI using GitHub OIDC. Read the Docs builds the documentation using `.readthedocs.yaml` and `mkdocs.yml`.
- The Render demo uses Gunicorn on a free service with ephemeral storage in `render.yaml`. `.github/workflows/demo.yml` calls the Render API for deployment and reset jobs.

**CI pipeline**

- GitHub Actions runs the Nox matrix and dependency floors in `.github/workflows/tests.yml`, JavaScript checks in `.github/workflows/js.yml`, lint in `.github/workflows/lint.yml` and strict documentation builds in `.github/workflows/docs.yml`.
- `.github/workflows/readme-examples.yml` checks the README examples independently of the development tools.

## Environment Configuration

**Required environment variables**

- The host supplies Django settings. For the demo, `render.yaml` sets `DJANGO_SETTINGS_MODULE` to `project.settings_demo` and generates `SECRET_KEY`. `examples/bootstrap5/project/settings_demo.py` reads the Render hostname from `RENDER_EXTERNAL_HOSTNAME`.

**Secrets location**

- `.github/workflows/tests.yml` reads `CODECOV_TOKEN` from GitHub Actions secrets.
- `.github/workflows/demo.yml` reads `RENDER_API_KEY` and `RENDER_SERVICE_ID` from GitHub Actions secrets and `DEMO_URL` from Actions variables.

## Webhooks & Callbacks

**Incoming**

- No webhook handlers detected in the six apps listed in `pyproject.toml`. Host URL configuration mounts the ViewSet routes supplied by `src/crud_views/lib/viewset/__init__.py`.

**Outgoing**

- No outgoing application webhooks detected in `src/`. Host projects can implement post-commit callbacks through `cv_on_commit` in `src/crud_views/lib/view/base.py`. The Render API calls belong to `.github/workflows/demo.yml`.

---

*Integration audit: 2027-01-01*
