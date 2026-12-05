# Phase 07 downstream delivery handoff

Status: **publication and issue disposition verified** on 2026-12-05. The maintainer explicitly approved
task 07-04-03's prepared publication actions. Both PR heads/bodies and issue #89's coverage/closed state
were read back from GitHub. Phase review, security and goal verification remain separate.

| Delivery | Verified receipt | Source / observed state |
| --- | --- | --- |
| Core branch | [gsd/phase-07](https://github.com/jacob-consulting/django-crud-views/tree/gsd/phase-07) | Initial published head `9d3456c46000c7939bb740be65a2d51275d3c38e`; tested source `f641496e` unchanged |
| Tabler | [PR #13](https://github.com/jacob-consulting/django-crud-views-tabler/pull/13) | `7cecbc7a7b367194f31018fc387abfb07d24227a`; OPEN against main |
| CoreUI | [PR #13](https://github.com/jacob-consulting/django-crud-views-coreui/pull/13) | `1fb3ad4bee53c25b5ad012150d01e0e38767a8d7`; OPEN against main |
| Issue #89 | [Published coverage](https://github.com/jacob-consulting/django-crud-views/issues/89#issuecomment-7446272907) | CLOSED / COMPLETED at `2026-12-05T22:02:46Z` |

All three exact approved bodies below were published from UTF-8 body files, then compared byte-for-byte
with GitHub's returned bodies. Normal HTTPS pushes used a per-command credential helper; no force push,
shared auth/remote changes, PR merge or release occurred. Both companion worktrees remain for review/CI.

## Reviewable changes and provenance

Both patches replace the private renderer lookup with `get_icon_renderer(prefix)` and the private string
normalizer/manual split with `resolve_icon(value)`. The check still skips a prefix remapped to another
renderer, ignores empty/raw/other-prefix values, and reports missing SVG names under the same warning ID,
message and hint. The public parser additionally performs its documented single semantic lookup; each
patch includes a regression test for that behavior plus 13 empty/raw/prefixed input cases. No registry,
template, stylesheet, dependency constraint or user-facing message changed.

| Theme | Base (confirmed against GitHub main) | Local tested head | Patch |
| --- | --- | --- | --- |
| Tabler | `082c188619f3435f68ae7e7d8a969a44572d1962` | `7cecbc7a7b367194f31018fc387abfb07d24227a` | [07-tabler-icons.patch](07-tabler-icons.patch) |
| CoreUI | `c2f55b0bbfe299da3abfaa4c31acfd0783b7422a` | `1fb3ad4bee53c25b5ad012150d01e0e38767a8d7` | [07-coreui-icons.patch](07-coreui-icons.patch) |

Each repository has branch `agent-phase07-public-icons`. Isolated worktree roots are
`/tmp/cv-phase07-plan04-evidence/tabler` and `/tmp/cv-phase07-plan04-evidence/coreui`. Existing main worktrees
in `/home/alex/projects/alex/django-crud-views-{tabler,coreui}` were inspected as clean and left untouched.
Their base identities and original three private-helper matches were recorded before editing. The full
baseline and final scans, commands, outputs and source identities are in
[07-downstream-evidence.json](07-downstream-evidence.json).

Core source: **`f641496e010577a584a5906d574119e37934a6ce`** on `gsd/phase-07`, rooted at
`/home/alex/projects/workspaces/cv-phase-07/django-crud-views`. Package imports were explicitly checked
against that root and each isolated companion root before running tests. Later requirement/evidence-only
commits do not change this tested runtime/docs/tests revision.

**Publication verified:** The `gsd/phase-07` branch is published. GitHub's contents API returned matching
Git blob identities for all eight immutable core source paths linked below. The companion changes
require that core helper to be available before they merge or release; the existing companion Nox default
still installs core `main`. Publishing these follow-ups does not certify ordinary companion CI against an
older core. Coordinate core publication/merge or a source-bound `CRUD_VIEWS_SPEC` run. This handoff does
not raise dependency floors, publish packages, or change the advisory canary.

## Actual local verification

The three package selections are taken from each tracked `noxfile.py` `SUITES` and `Taskfile.yaml`.
Prepared interpreters were reused directly without `uv sync`, Nox installation or dependency changes.
Two workers per companion suite bounded shared resources while the four-worker core run was active.

| Theme / prepared runtime | Package selection | Result |
| --- | --- | --- |
| Tabler: Python 3.14.7 / Django 6.1.2 | `tests/crud_views_tabler --ds tests.crud_views_tabler.settings -n 2 -q` | 142 passed, 46 subtests passed in 5.84s |
| Tabler | `tests/crispy_tabler --ds tests.crispy_tabler.settings -n 2 -q` | 36 passed in 0.84s |
| Tabler | `tests/django_tabler --ds tests.django_tabler.settings -n 2 -q` | 36 passed, 80 subtests passed in 1.47s |
| CoreUI: Python 3.14.7 / Django 6.1.3 | `tests/crud_views_coreui --ds tests.crud_views_coreui.settings -n 2 -q` | 177 passed, 73 subtests passed in 6.14s |
| CoreUI | `tests/crispy_coreui --ds tests.crispy_coreui.settings -n 2 -q` | 37 passed in 0.72s |
| CoreUI | `tests/django_coreui --ds tests.django_coreui.settings -n 2 -q` | 88 passed, 382 subtests passed in 1.51s |

All six commands exited 0, with no skips or warnings reported. The command prefix, run from the exact
companion root, is:

```bash
PYTHONPATH="$PWD/src:/home/alex/projects/workspaces/cv-phase-07/django-crud-views/src" \
  /home/alex/projects/alex/django-crud-views-THEME/.venv/bin/python -m pytest
```

`THEME` above denotes `tabler` or `coreui`; the JSON records every fully expanded command. Changed-file
Ruff lint and format checks passed (two files per repository), as did whitespace checks. Commits ran with
normal Git hook behavior, without bypass flags. Both real branches passed this exact AC-03 scan:

```bash
git grep -nE "_get_renderers|_icon_str" -- src
```

Both returned **exit 1, empty stdout, empty stderr**. Before edits both returned exit 0 with three matches
in their actual `checks.py`. Each nonempty patch passed reverse-apply checking at its head and forward
`git apply --cached --check` using a separate temporary index loaded with its recorded base; neither check
changed an existing worktree/index. Logs remain in `/tmp/cv-phase07-plan04-evidence`; companion log text
and hashes are also persisted in the JSON.

These are source-bound local package results. No installed-wheel, full version matrix, new demo/browser,
assistive-technology or hosted canary result is implied. Publication read-back confirms the tested heads
are now the actual PR heads. Both exact scans were repeated before closure and still returned exit 1 with
empty stdout/stderr. Existing package checks were reused because neither companion head nor tested core
source changed; no new suite run is claimed for evidence-only core commits.

## Published Tabler PR

Repository: `jacob-consulting/django-crud-views-tabler`; base: `main`; head: `agent-phase07-public-icons`.
Title: **Use public core icon APIs in Tabler diagnostics**

<!-- tabler-pr-body:start -->
~~~markdown
Tabler's missing-SVG check imports two private core helpers. Switch it to `get_icon_renderer("tabler")`
and `resolve_icon(value)`, following the public contract introduced by
[core #446](https://github.com/jacob-consulting/django-crud-views/issues/446).

The existing renderer-remapping guard, warning ID/text/hint, empty/raw/other-library handling and first-colon
split behavior remain covered. Fourteen added cases exercise those input boundaries and the public
parser's single semantic lookup. No registry or dependency-floor change is included.

Validation at `7cecbc7a7b367194f31018fc387abfb07d24227a`, based on `082c188619f3435f68ae7e7d8a969a44572d1962`:

- All three package suites pass: **214 tests and 126 subtests**, Python 3.14.7 / Django 6.1.2.
- Core imports were explicitly bound to **`f641496e010577a584a5906d574119e37934a6ce`**; theme imports were
  bound to this branch's isolated source checkout.
- `git grep -nE "_get_renderers|_icon_str" -- src` returns exit 1 with empty stdout/stderr.
- Changed-file Ruff lint/format and whitespace checks pass.

This depends on core's new public lookup; merge/release coordination must ensure the core revision is
available first. The default companion CI still consumes core main. Local checks used prepared environments
with an explicit source path; they do not certify an installed distribution or the full supported matrix.
See the [public lookup contract](https://github.com/jacob-consulting/django-crud-views/blob/f641496e010577a584a5906d574119e37934a6ce/docs/reference/icons.md#looking-up-a-renderer).
~~~
<!-- tabler-pr-body:end -->

## Published CoreUI PR

Repository: `jacob-consulting/django-crud-views-coreui`; base: `main`; head: `agent-phase07-public-icons`.
Title: **Use public core icon APIs in CoreUI diagnostics**

<!-- coreui-pr-body:start -->
~~~markdown
CoreUI's missing-SVG check imports two private core helpers. Switch it to `get_icon_renderer("coreui")`
and `resolve_icon(value)`, following the public contract introduced by
[core #446](https://github.com/jacob-consulting/django-crud-views/issues/446).

The existing renderer-remapping guard, warning ID/text/hint, empty/raw/other-library handling and first-colon
split behavior remain covered. Fourteen added cases exercise those input boundaries and the public
parser's single semantic lookup. App-order checks are unchanged; no registry or dependency-floor change
is included.

Validation at `1fb3ad4bee53c25b5ad012150d01e0e38767a8d7`, based on `c2f55b0bbfe299da3abfaa4c31acfd0783b7422a`:

- All three package suites pass: **302 tests and 455 subtests**, Python 3.14.7 / Django 6.1.3.
- Core imports were explicitly bound to **`f641496e010577a584a5906d574119e37934a6ce`**; theme imports were
  bound to this branch's isolated source checkout.
- `git grep -nE "_get_renderers|_icon_str" -- src` returns exit 1 with empty stdout/stderr.
- Changed-file Ruff lint/format and whitespace checks pass.

This depends on core's new public lookup; merge/release coordination must ensure the core revision is
available first. The default companion CI still consumes core main. Local checks used prepared environments
with an explicit source path; they do not certify an installed distribution or the full supported matrix.
See the [public lookup contract](https://github.com/jacob-consulting/django-crud-views/blob/f641496e010577a584a5906d574119e37934a6ce/docs/reference/icons.md#looking-up-a-renderer).
~~~
<!-- coreui-pr-body:end -->

## Published issue #89 theme coverage and disposition

Inspection immediately before publication found #89 **OPEN** with the same two comments. Its
[scope split](https://github.com/jacob-consulting/django-crud-views/issues/89#issuecomment-7389971934)
requires both app-developer and theme/extension work. The
[06.66 coverage receipt](https://github.com/jacob-consulting/django-crud-views/issues/89#issuecomment-7439547977)
is present, and [PR #459](https://github.com/jacob-consulting/django-crud-views/pull/459) is merged
(`3941cff8f4d92dae9231d72c1708a362a1926fb5`). No additional unresolved #89 scope was found in that snapshot.
The live body and both earlier comments were checked again before closure and remained unchanged.
The approved coverage below was the only added comment; the issue is now CLOSED / COMPLETED.

<!-- issue89-body:start -->
~~~markdown
Phase 07 / #446 implements the **theme and extension-author portion** of this issue. The preceding
[app-developer coverage](https://github.com/jacob-consulting/django-crud-views/issues/89#issuecomment-7439547977)
was delivered by [merged PR #459](https://github.com/jacob-consulting/django-crud-views/pull/459).
The theme source tested here is `f641496e010577a584a5906d574119e37934a6ce`; it is phase-branch work,
and this coverage/disposition does not claim a released package or completed core PR review/merge.

- The [category policy](https://github.com/jacob-consulting/django-crud-views/blob/f641496e010577a584a5906d574119e37934a6ce/docs/development/stability.md#theme-and-extension-api)
  classifies theme registrations/lookups, icons, assets/vendor/pipeline, class and icon key names,
  templates, browser integration and CSS tokens. Exact Python names live once in the canonical
  [icon](https://github.com/jacob-consulting/django-crud-views/blob/f641496e010577a584a5906d574119e37934a6ce/docs/reference/icons.md#public-theme-api),
  [button](https://github.com/jacob-consulting/django-crud-views/blob/f641496e010577a584a5906d574119e37934a6ce/docs/reference/buttons.md#public-theme-api),
  [theme](https://github.com/jacob-consulting/django-crud-views/blob/f641496e010577a584a5906d574119e37934a6ce/docs/reference/theme.md#public-theme-api) and
  [asset](https://github.com/jacob-consulting/django-crud-views/blob/f641496e010577a584a5906d574119e37934a6ce/docs/reference/assets.md#public-theme-api) references.
  Key names are stable; default class/glyph values are presentation. Other-leaf contexts are provisional
  except existing stable promises, retaining minor-release changelog/migration and patch compatibility.
- The [nine stable template contexts](https://github.com/jacob-consulting/django-crud-views/blob/f641496e010577a584a5906d574119e37934a6ce/docs/reference/templates.md#stable-theme-template-contexts)
  document actual inputs, optionality and limits. Real producer tests cover escaping, request/CSRF,
  filter-form ownership, breadcrumbs, tables and card-list pagination; stock-file existence is checked
  independently of template-loader overrides. Existing base/layout, navbar and bulk promises remain.
- The [browser contract](https://github.com/jacob-consulting/django-crud-views/blob/f641496e010577a584a5906d574119e37934a6ce/docs/reference/javascript.md#compatibility-tiers)
  retains adapters, initializers, events, modal IDs and documented core data attributes. Core reserves
  `data-cv-*`; app-named sub-prefixes are allowed, while the eight specified undocumented markers remain
  internal. Six CSS token names and Bootstrap fallback behavior are stable; literal fallback values are
  presentation. Legacy hooks/fragment transport and individual object-detail asset paths are provisional.
  Experimental navigation retains its finite opt-in policy and app ownership.
- The [existing three-way guard](https://github.com/jacob-consulting/django-crud-views/blob/f641496e010577a584a5906d574119e37934a6ce/tests/test1/test_stability_doc.py)
  now compares icon, core/workflow class, leaf-key, location and live tag/filter inventories in both
  directions, checks every stable template file, and rejects missing/stale/untiered/malformed records.
  `PENDING_PHASE_07` is removed. Tutorial ownership remains with 06.69; check IDs with 07.1 and dependency
  floors with 07.2. The earlier conditional/formset/presentation/theme handoffs have 108 recorded source
  dispositions; no private producer or historical evidence count becomes a new public promise.
- The [public icon lookup](https://github.com/jacob-consulting/django-crud-views/blob/f641496e010577a584a5906d574119e37934a6ce/docs/reference/icons.md#looking-up-a-renderer)
  reuses existing renderer resolution/cache behavior without rendering. The prepared companion follow-ups
  use it with `resolve_icon`: [Tabler `7cecbc7`](https://github.com/jacob-consulting/django-crud-views-tabler/commit/7cecbc7a7b367194f31018fc387abfb07d24227a)
  and [CoreUI `1fb3ad4`](https://github.com/jacob-consulting/django-crud-views-coreui/commit/1fb3ad4bee53c25b5ad012150d01e0e38767a8d7).
  Both exact heads have no `_get_renderers` / `_icon_str` matches under `src` (exit 1, empty stdout/stderr),
  and all three source-bound package suites pass: Tabler **214 tests + 126 subtests**, CoreUI **302 tests +
  455 subtests**, using Python 3.14.7 and Django 6.1.2/6.1.3 respectively. Core must be available before
  these follow-ups merge/release; publication is separate from the local test evidence.

The theme reference links “what a theme may rely on”. Final core verification on Python 3.12.3 / Django
6.1.2 passed **21,870 tests, with 29 skips and 6 retained warnings, in 708.36s**. Strict MkDocs passed in
1.47s; targeted Ruff passed, and the unchanged-source 706-test preservation result remains current.
The skips are not passing coverage; warnings comprise two unordered Campaign pagination reports and four
test-model `Book.from_db()` deprecations. These are bounded source-checkout results; historical browser,
assistive-technology and version-matrix limits remain. With the maintainer-approved companion PRs
published and the linked core source available, this completes #89's theme remainder; the prior
non-theme coverage completes its other half. Close this tracking issue as completed while preserving
the separate core review/merge and wave-3 release obligations.
~~~
<!-- issue89-body:end -->

## Delivery verification and remaining coordination

The approved core and companion publications are complete. Before creating PRs, GitHub was checked for
existing matching heads; none existed. All remote branch names were absent and were created by normal
non-forced pushes. PR read-back confirms both heads equal their tested revisions and both use `main` as
base. Source trees remain unchanged, so the recorded package/core suite results remain applicable.

The exact prepared issue body was published only after both PRs and core source links existed. Its body
was read back before closing the issue with reason `completed`; a subsequent read verified CLOSED and
COMPLETED, the closing timestamp and the exact comment permalink/body. The machine-readable receipt
assertion covers these actual external outcomes; approval alone was not used as completion evidence.

AC-03's publication and AC-05's issue disposition now have real receipts. Independent phase review,
security and goal verification remain orchestrator-owned. The companion PRs still require normal review
and core merge/release coordination because their default CI consumes core main. No PR was merged and no
package was released. Preserve both isolated companion worktrees for review and any source-bound CI work.

Post-publication CI confirms the recorded dependency condition. The [Tabler Tests run](https://github.com/jacob-consulting/django-crud-views-tabler/actions/runs/47574547396)
and [CoreUI Tests run](https://github.com/jacob-consulting/django-crud-views-coreui/actions/runs/47574557935)
fail all four Python jobs: their logs install core `@main`, then report `ImportError` for
`get_icon_renderer`. Docs and lint pass in both repositories. Neither tracked Tests workflow exposes
`workflow_dispatch`, `workflow_call` or a core-source input; the Nox environment override is local only.
No unrelated demo dispatch, workflow redesign, dependency-floor change or merge was performed. These PRs
have verified delivery and passing local checks against the intended source, but are **not merge-ready**
until the required core helper is integrated and ordinary companion CI is rerun successfully.
