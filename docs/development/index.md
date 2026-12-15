# Development

This section describes how to setup the development environment and how to create themes and extensions.

## Requirements

You need these tools development:

- [uv](https://docs.astral.sh/uv/guides/install-python/)
- [taskfile](https://taskfile.dev/installation/)

## Setup

Set up your local development environment:

```bash
git clone git@github.com:jacob-consulting/django-crud-views.git
cd django-crud-views
task dev
```

## JS tests

The package's static JavaScript (`formset.js`, `modal.js`, `toggle.js`, `tooltip.js`, …) has a
[Vitest](https://vitest.dev/) unit-test suite. It needs [Node.js](https://nodejs.org/) 22 (what CI runs; jsdom does not start on Node 20):

```bash
task test-js
```

From the repository root, `npm test` runs the ordinary Node/jsdom suite. It requires the installed JavaScript
dependencies but no Python, Django or `.nox` runtime. Ordinary Python tests likewise remain Node-free unless an
explicit cross-runtime tracer is selected.

```bash
npm test
```

The example project's navigation export test (`examples/bootstrap5/navigation_demo/tests.py`) uses the same
locked jsdom, so run `npm ci` from the repository root before running the example tests. If Node or jsdom cannot
be resolved, that test skips locally and fails when the `CI` environment variable is set.

The real Django fragment/FormData/POST bridge is a **separate required acceptance command**:

```bash
CV_FRAGMENT_PYTHON="$PWD/.nox/crispy_floor-3-12-django-6-0/bin/python" \
PYTHONPATH="$PWD/src:$PWD" npm run test:integration
```

`CV_FRAGMENT_PYTHON` must name an existing executable interpreter with the test dependencies; use the appropriate
already prepared supported-series runtime. The checkout `PYTHONPATH` ensures it imports this source tree. This
integration route fails when the explicit runtime is absent, non-executable or cannot run Django; it never silently
skips or installs dependencies. A passing `npm test` does not substitute for this route. Full supported-series and
source-bound acceptance records additionally require their declared Python, browser, documentation and quality gates.

## Documentation checks

After the [development setup](#setup), run these commands from the repository root with an already prepared
docs interpreter containing the versions locked in `docs/requirements.txt`:

```bash
python -m unittest tests.docs_navigation
python -m mkdocs build --strict
```

The navigation check follows the configured MkDocs plugins from the root and requires every Markdown page to
be reachable. Core pytest intentionally does not collect this docs-only module. Missing docs dependencies fail
the command rather than skipping it. The existing docs CI job runs this check before the strict build.

## Run example application

Now let's run the example application with the `bootstrap5` theme:

```bash
cd examples/bootstrap5
task run
```
> **Note:** This runs migrations, seeds demo data, and starts the dev server. It creates `alice` / `alice`,
> `bob` / `bob`, and `developer/developer` (read access and developer diagnostics; active, nonstaff and nonsuperuser).
> See [the demo account guide](../getting_started/demo.md#developer-account-and-seeded-reads) for bounded model,
> resource and Guardian reads, repeat seeding and conflict resolution. To use `/admin/`, create a superuser with
> `python manage.py createsuperuser`; superusers still need explicit manage-group membership for diagnostics.

[Then open the app in your browser at http://localhost:9000](http://localhost:9000)

In a consumer application, run `python manage.py cv_manage_group` after `python manage.py migrate`, then add
your chosen active developer users to that configured group through Django admin or application setup. This
group-only command preserves existing memberships and permissions. Public demo credentials belong only to the
example seed; no deployed consumer is provisioned automatically. Follow the
[manage settings](../reference/settings.md#manage-diagnostics) and
[migration steps](../migrating-1.0.md#developer-only-manage-diagnostics).

Diagnostics describe the signed-in account. To inspect Alice's results, temporarily add Alice to the group,
sign in as Alice, inspect, and remove the membership; developer cannot impersonate her. Example reminder,
invitation and notification-composer forms require Contact change, Contact add and Notice add respectively.
Alice/Bob keep these grants; developer cannot execute them.

## Deploying the demo

The public demo runs `examples/bootstrap5` on Render's free plan, as described by `render.yaml` at the repo root,
with `project.settings_demo` (no admin, reset banner, per-IP write rate limit). The workflow
`.github/workflows/demo.yml` drives it:

- **pushing a `v*` tag** deploys exactly that commit
- **Run workflow** (manual) deploys the selected ref, which may be unreleased code; tick *reset_only* to just
  wipe the data
- **daily at 03:00 UTC** it restarts the service, which gives it a fresh database

Each run ends with a smoke test: `/login/` must return 200 and `/admin/` 404.

One-time setup:

1. In Render: **New → Blueprint**, select this repository. This creates the `django-crud-views-demo` service.
   Turn off the Blueprint's auto-sync, so changes to `render.yaml` on the connected branch don't trigger deploys
   of unreleased code.
2. Create an API key (Account settings → API keys).
3. In GitHub (Settings → Secrets and variables → Actions) add the secrets `RENDER_API_KEY` and
   `RENDER_SERVICE_ID` (the `srv-…` id from the service URL) and the variable `DEMO_URL`
   (e.g. `https://django-crud-views-demo.onrender.com`, no trailing slash).
4. Run the `demo` workflow manually once.

To rehearse the demo settings locally: `DJANGO_SETTINGS_MODULE=project.settings_demo SECRET_KEY=x
RENDER_EXTERNAL_HOSTNAME=localhost python manage.py collectstatic --noinput`, then start gunicorn as in
`render.yaml`.

## Claude Code skill

A [Claude Code](https://docs.claude.com/en/docs/claude-code) skill for building with `django-crud-views`
is maintained in a separate repository: [jacob-consulting/skills](https://github.com/jacob-consulting/skills).
It is no longer bundled inside this repository.
