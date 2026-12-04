# Contributing to django-crud-views

Thanks for your interest in improving `django-crud-views`! This guide covers how
to set up the project, make a change, and open a pull request.

By participating in this project you agree to abide by our
[Code of Conduct](CODE_OF_CONDUCT.md).

## Getting started

Development setup (uv + Taskfile) is documented in the
[Development guide](https://django-crud-views.readthedocs.io/en/latest/development/)
(source: `docs/development/index.md`). In short:

```bash
git clone git@github.com:jacob-consulting/django-crud-views.git
cd django-crud-views
task dev
```

## Development workflow

1. Create a branch off `main`.
2. Make your change following the existing patterns. Write tests first (this
   project follows test-driven development).
3. Run the tests:
   - quick: `pytest tests`
   - full matrix (Python 3.12/3.13/3.14/3.15 × Django 4.2/5.2/6.0/6.1): `task test`
   - JS unit tests (requires Node 20+): `task test-js`
4. Format and lint before committing:
   - `task format` (ruff format)
   - `task check` (ruff check --fix)
5. Add an entry under `## Unreleased` in `CHANGELOG.md` describing your change.

## Commits and pull requests

- Use [Conventional Commits](https://www.conventionalcommits.org/) for commit
  messages (e.g. `fix:`, `feat:`, `docs:`, `refactor:`).
- Keep pull requests focused; a PR should do one thing.
- Open your PR against `main`. Continuous integration must pass (lint, docs, and
  the full test matrix).
- A maintainer will review and **squash-merge** your PR.

## Downstream compatibility checks

The **Downstream compatibility** workflow runs **Downstream (tabler)** and
**Downstream (coreui)** independently against the selected core commit. Each theme
owns its dependency pins, settings and full test session; the canary supplies core
with the workflow, polymorphic, guardian and ordered extras. It tests Python 3.13
with Django 6.1.

Pull requests touching `src/**` or `pyproject.toml` trigger the workflow and use the
PR's head commit. A weekly Monday run at 06:17 UTC and manual `workflow_dispatch`
use the event's core commit. Scheduled runs use the default branch, and manual
dispatch becomes available once the workflow is on the default branch. A change
limited to workflow or documentation files does not trigger the PR canary.

These checks are advisory during the release-candidate period. Keep both names
outside required status-check rules. The workflow tolerates a failed theme job,
so a successful workflow aggregate does not mean every theme suite passed.
Read each theme's summary and **Run theme suite** step: a failed suite emits
**Theme suite failed** in the summary and a warning naming the theme. A failed
**Report installed core** step means compatibility is unverified.

**Verify checkout revisions** prints the actual core and theme Git revisions and
the PR head SHA (or core SHA for scheduled/manual runs). **Report installed core**
prints the installed import path, module/distribution versions and
`direct_url.json`, checks that core came from the selected local checkout, and
runs even after an attempted suite fails. A missing `CRUD_VIEWS_SPEC` override in
the theme's `noxfile.py` fails before Nox starts.

Classify a failure before acting:

- **Core broke the theme contract:** fix core, or treat the change as a breaking
  change with the corresponding changelog and migration guidance.
- **A theme test relies on core internals:** fix the test in the theme repository.
- **The theme fails independently:** compare with that theme's own CI at the
  recorded revision. An unrelated theme failure is noise that can be ignored.

To reproduce, use a checkout of the affected theme at the logged revision, with
Python 3.13 available and a pip-capable tools environment active:

```bash
pip install --require-hashes --only-binary :all: -r .github/requirements/ci.txt
export CRUD_VIEWS_SPEC="/absolute/path/to/django-crud-views[workflow,polymorphic,guardian,ordered]"
CANARY_NOX_ROOT=$(mktemp -d)
nox --envdir "$CANARY_NOX_ROOT" -s "tests-3.13(django='6.1')"
```

Use the core checkout at the logged PR head. Keep the theme's own install and
suite setup so dependency pins and all its tests match CI.

## SonarQube analysis (maintainers)

The repository is analysed by [SonarQube Cloud](https://sonarcloud.io/project/overview?id=jacob-consulting_django-crud-views)
through its GitHub app (automatic analysis): every push and pull request gets a "SonarCloud Code Analysis" check.
Nothing runs locally. The few analysis settings it reads live in `.sonarcloud.properties`; issue suppressions and
false-positive markings are managed in the SonarQube Cloud UI.

## Reporting bugs and requesting features

Please use the [issue tracker](https://github.com/jacob-consulting/django-crud-views/issues)
and pick the appropriate template (Bug report or Feature request).

For security vulnerabilities, do **not** open a public issue — see our
[Security Policy](SECURITY.md).
