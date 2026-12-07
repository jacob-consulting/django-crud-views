# Phase 08: Cut 1.0.0rc1 and launch it with the themes, Extensions and the skill (#449) - Context

**Gathered:** 2026-12-07
**Status:** Ready for planning

<domain>
## Phase Boundary

Prepare the core `1.0.0rc1` release PR after rc1 waves 1–3 have merged, prove release readiness, and preserve
the ordered maintainer launch handoff. The full phase outcome includes publication from the main merge
commit, compatible themes and Extensions, the matching skill release, and announcement. The rc period
lasts at least six weeks from the core tag.

Phase 08 runs alone in wave 4. Core PR work and the subsequent maintainer steps remain distinct. This
discussion captures their requirements; it does not perform implementation, certify readiness, publish
packages, or complete the launch. Final 1.0.0 work remains outside this phase.

</domain>

<decisions>
## Implementation Decisions

### Authority and inherited constraints

- **D-01:** The maintainer selected **"Capture the settled handoff unchanged"** (reply `1`). Preserve all
  decisions and all five agent/PR plus three maintainer/manual acceptance criteria from issue #449.
  No new product decision, release-policy choice, or scope was added. There is no separate phase SPEC.md.
- Refetched [issue #449](https://github.com/jacob-consulting/django-crud-views/issues/449) on 2026-12-07;
  its `updatedAt` was `2026-12-06T20:04:18Z`, with no comments. The local mirror is
  `superpowers/notes/1.0.0rc1-issue-drafts/08.md`. Use this corrected handoff over older wave-plan wording
  or abbreviated roadmap bullets, particularly for `--no-tag`, all changelog lookups, and docs navigation.
- Prerequisites remain waves 1–3 merged, including the 06.63 version tooling and the roadmap's listed
  dependencies. Record current evidence during execution; older phase summaries are not release-commit
  verification. Preserve the merged 07.3 card presentation and 07.4 showcase work.
- Apply the developer-maintainability rule: bounded, understandable changes, existing release tooling,
  and a reusable manual crawl script. Broad pytest runs use multiple workers under `CLAUDE.md`.

### Core release PR — fixed issue decisions

- **D-02 — Make changelog tests release-independent, then cut the section.** Add one shared helper,
  such as `tests/test1/changelog.py: current_release_section()`, returning the first `## ` section of
  `CHANGELOG.md`. Switch every test lookup by the name `Unreleased` to it, including calls that pass
  the bare heading to another helper in `tests/test1/test_bulk_docs.py` and `tests/test1/test_check_ids.py`.
  The issue counted 21 lookups in 12 files at `b6dc4f1`; inspect current source rather than treating that
  historical count as an allowlist. Preserve the in-memory heading-renaming test in
  `tests/test1/test_label_mode_docs.py`: its `Unreleased` text is not a section lookup. Rename the real
  Unreleased section to dated `1.0.0rc1`, retaining all entries, including 06.59's `### Maintenance`.
  Subsequent rc/final cuts must not require another round of heading-specific test edits.
- **D-03 — Bump without a branch tag.** Use
  `bump-my-version bump --new-version 1.0.0rc1 --no-tag` to update `pyproject.toml`,
  `src/crud_views/__init__.py`, `docs/index.md`, and `README.md`. Leave
  `Development Status :: 4 - Beta` until final. Do not tag the phase branch: a squash merge would leave
  its tagged commit off main. The release tag belongs on the merge commit after the PR merges.
- **D-04 — Keep a manual example crawler.** Add `scripts/crawl_example.py`, which boots the seeded example
  server and logs in as the seeded users. Crawl same-origin links to depth 3, excluding logout and admin,
  without destructive requests. Report every 4xx/5xx response, JavaScript console error, and template-error
  marker. Exit nonzero on a 5xx or JavaScript error. Run it by hand for this release and retain it for rc2
  and final; do not introduce a CI crawl job. Preserve the distinction between reporting a finding and
  the issue's specified failing exit conditions.
- **D-05 — Re-run and record readiness on the release commit.** Record the commands, outcomes, and source
  revision in the phase summary for all required gates:
  - full core suite and example suite, including the 06.69 tutorial checkpoints;
  - `ruff check` and `ruff format --check`;
  - `mkdocs build --strict` **and** `python -m unittest tests.docs_navigation`, the two `docs.yml` steps;
    pytest does not collect the latter, so a full pytest result does not cover it;
  - the new crawl script;
  - the import and guard tests;
  - the 06.65 Tabler/CoreUI downstream canary.
  Account for every B1–B12 item from the release-readiness review as satisfied or explicitly waived.
  This discussion grants no waiver and does not change the canary's advisory CI configuration.
- **D-06 — Verify the built wheel locally; no TestPyPI.** Run `uv build` and `scripts/check_dist.py`, install
  the built wheel into a fresh project, and run the actual README quick start before anything is tagged.
  Existing source-tree snippet tests are useful coverage but do not replace this installed-wheel check.

### Maintainer launch — fixed order, outside the core PR

- **D-07:** Preserve this sequence after the core PR merges:
  1. Tag the merge commit on `main` as `v1.0.0rc1` and push the tag. `publish.yml` uploads through trusted
     PyPI publishing, and `demo.yml` deploys the public Render demo. The demo deployment is intended.
  2. Activate Read the Docs version `v1.0.0rc1`. Keep README `/en/latest/` links until final.
  3. Create GitHub release `v1.0.0rc1`, marked **pre-release**, containing the changelog section and a link
     to the migration guide. The publish workflow does not create this release.
  4. Release Tabler and CoreUI; include AdminLTE only if the maintainer's architecture decision retains
     its current design. First merge the `get_icon_renderer` follow-up, the `CRUD_VIEWS_SPEC` override,
     and Tabler's test fix. Replace core `git+…@main` installs in each theme's `noxfile.py` and
     `requirements/demo.txt` with rc1, raise its core floor to `>=1.0.0rc1`, satisfy its
     `scripts/check_release_floor.py`, and release. Follow the wave plan's check that theme demos run rc1.
  5. Run Extensions against rc1. If it passes unchanged, record **"tested with 1.0.0rc1"**; otherwise
     raise the floor and release. Update the Extensions skill's requirement line. The wave plan clarifies
     that an unchanged compatible implementation need not raise its floor, and a patch release is needed
     only if something changed.
  6. Release the `django-crud-views` skill plugin as **`1.0.0-rc.1`**, the semver spelling matching package
     `1.0.0rc1`, through the skills repository's own flow under
     [jacob-consulting/skills#3](https://github.com/jacob-consulting/skills/issues/3).
  7. Announce only after the ecosystem work is complete. The at-least-six-week rc period starts at the
     **core tag**, not the announcement. Ending the period and choosing final or another rc remain the
     maintainer's later decisions, as already recorded in the wave plan.

### Acceptance — unchanged

**Agent / core PR:**

- **AC-01:** No test looks up `Unreleased` by name. `git grep -n "Unreleased" -- tests` shows no lookup;
  the in-memory rename in `test_label_mode_docs.py` stays. The full suite passes after the changelog cut.
- **AC-02:** The four version files say `1.0.0rc1`, and the branch carries no release tag.
- **AC-03:** A fresh project installed from the locally built wheel has run the README snippet.
- **AC-04:** `scripts/crawl_example.py` exists, and its release-commit run has no 5xx or JavaScript errors.
- **AC-05:** Every B1–B12 item is ticked or explicitly waived, with all required gate results recorded.

**Maintainer / manual launch:**

- **AC-06:** `v1.0.0rc1` tags the main merge commit, the publish workflow passes, and
  `pip install --pre django-crud-views==1.0.0rc1` works.
- **AC-07:** Read the Docs version `v1.0.0rc1` and the GitHub pre-release exist, and the public demo runs rc1.
- **AC-08:** Theme releases requiring `>=1.0.0rc1`, the Extensions compatibility result, and skill plugin
  `1.0.0-rc.1` are complete before announcement.

### Planning details

No additional discretion was requested or granted. Helper naming, bounded crawler structure and command-line
ergonomics, and evidence organization remain ordinary planning choices within the fixed handoff. Do not
expand the crawler into a general testing framework, silently waive readiness findings, or treat a completed
core PR as completion of the manual launch. AdminLTE's conditional inclusion remains conditional.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.** Paths are relative to the repository root.

### Scope and release authority

- `superpowers/notes/1.0.0rc1-issue-drafts/08.md` — local mirror of refetched issue #449; all fixed decisions,
  corrected test lookup coverage, separate docs-navigation gate, ordered launch, and eight acceptance criteria.
- `superpowers/notes/2026-12-03-1.0.0rc1-wave-plan.md` — R1–R4, ecosystem launch, skill ownership/versioning,
  and rc-period policy. The corrected issue handoff supersedes older release-command and phase-number wording.
- `superpowers/notes/2026-12-02-release-readiness-1.0.0rc1.md` — original B1–B12 findings and historical
  crawl observations; use it as the checklist source, not evidence that current main still has those defects.
- `.planning/ROADMAP.md`, Phase 8 — dependencies and wave ordering; its abbreviated changelog/docs-gate
  wording does not narrow the corrected issue.
- `.planning/PROJECT.md` and `.planning/REQUIREMENTS.md` — existing compatibility and verification obligations.
- `CLAUDE.md` and `superpowers/notes/2026-11-04-opt-in-url-helper-decision.md` — developer maintainability,
  multicore testing, and phase workflow constraints.

### Existing release and verification contracts

- `pyproject.toml` — prerelease version parsing, four version-file replacements, commit/tag defaults, and packaging.
- `CHANGELOG.md`, `README.md`, `docs/index.md`, and `docs/migrating-1.0.md` — release content, version strings,
  actual quick start, and the migration-guide target for the GitHub pre-release.
- `.github/workflows/publish.yml` and `.github/workflows/demo.yml` — existing tag-triggered publication/deployment.
- `.github/workflows/docs.yml` and `tests/docs_navigation.py` — both required documentation gates.
- `.github/workflows/downstream.yml` and
  `.planning/phases/06.65-run-the-tabler-and-coreui-test-suites-against-core-in-ci-dow/06.65-CONTEXT.md`
  — existing advisory canary, theme-owned suites, and installed-core provenance contract.
- `noxfile.py`, `scripts/check_dist.py`, and `tests/test1/test_readme_snippet.py` — existing suite execution,
  distribution allowlists, and published-snippet coverage; fresh installed-wheel acceptance remains required.
- `tests/test1/test_public_api_surface.py` and `tests/test1/test_stability_doc.py` — existing public-import
  and documented-surface guards; research identifies the complete applicable guard selection.
- `examples/bootstrap5/test_tutorial_checkpoints.py` — executable 06.69 tutorial checkpoints.
- `examples/bootstrap5/project/management/commands/seed.py` and `examples/bootstrap5/project/seeding.py`
  — existing seeded users, permissions, and example provisioning for the manual crawler.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets

- `pyproject.toml` already accepts rc versions and synchronizes the four version files. Its default
  `commit = true` / `tag = true` makes the explicit `--no-tag` argument necessary for the phase branch.
- `scripts/check_dist.py` validates both wheel and sdist allowlists, including the six bundled apps and
  rejection of obsolete experimental-navigation paths. Reuse this check for the release artifacts.
- `examples/bootstrap5/project/management/commands/seed.py` provisions the established `alice`, `bob`,
  `charlie`, and `developer` accounts, then seeds the feature catalogue. Reuse this provisioning contract.
- Existing README, tutorial, public-API, stability, and docs-navigation tests cover separate parts of
  readiness. `tests/docs_navigation.py` runs through unittest, independently of pytest collection.

### Established Patterns

- Keep test-only changelog parsing in tests. Calls passing bare `Unreleased` to a helper are real lookups;
  searching only for `## Unreleased` misses them. The label-mode test deliberately exercises an in-memory
  heading rename and is not part of that migration.
- The earlier readiness crawl reported legitimate permission-denied responses and deliberate `{%` text
  in teaching pages. These are research inputs for classifying output, not permission to hide findings or
  to classify every template delimiter as a template error. The issue's reporting/failure rules still apply.
- The downstream workflow runs separate Tabler/CoreUI suites with a local `CRUD_VIEWS_SPEC` override and
  reports the core/theme revisions and installed distribution provenance. Preserve its advisory status.

### Integration Points

- Core PR changes belong to `CHANGELOG.md`, the four version files, the shared changelog helper and affected
  test callers, and `scripts/crawl_example.py`, with bounded verification work supporting those changes.
- Pushing a `v*` tag triggers both existing publication and demo deployment. Read the Docs activation and
  GitHub release creation remain separate maintainer actions.
- Companion packages and the skill use their own repositories and release processes. Phase 08 records and
  gates on their results; capturing this context does not perform or claim those releases.

</code_context>

<specifics>
## Specific Ideas

The user explicitly requested refetching the issue, then selected capture of the settled handoff unchanged.
Retain the corrected live issue as the authority rather than reopening choices or relying on stale summaries.

The required pre-phase map refresh was committed on main as `b940808b`; it accounts for the merged showcase
and README/landing-page work. No implementation or release-readiness result is claimed by this discussion.

</specifics>

<deferred>
## Deferred Ideas

No new ideas were deferred during discussion. Preserve the existing exclusion of final 1.0.0: the
Production/Stable classifier, SECURITY.md 1.0.x policy, README `/stable/` links, and 1.0-final backlog
follow the rc period. Do not move those changes into the rc1 PR.

</deferred>

---

*Phase: 08-cut-1-0-0rc1-and-launch-it-with-the-themes-extensions-and-th*
*Context gathered: 2026-12-07*
