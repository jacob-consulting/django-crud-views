---
phase: "08"
slug: "cut-1-0-0rc1-and-launch-it-with-the-themes-extensions-and-th"
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-12-07"
---

# Phase 08 — Validation Strategy

> Validation contract for release preparation and the distinct post-merge maintainer launch.
> No execution result is claimed by this planning document.

## Test Infrastructure

| Property | Value |
|----------|-------|
| Framework | Existing pytest/pytest-django/xdist; unittest docs-navigation gate; manual Playwright crawl |
| Config files | `pyproject.toml`, `tests/test1/conftest.py`, `examples/bootstrap5/pytest.ini`, `noxfile.py` |
| Quick parser command | `.venv/bin/python -m pytest tests/test1/test_changelog.py -q` (new test module) |
| Quick crawler command | `.venv/bin/python -m pytest tests/test1/test_crawl_example.py -q` (new test module) |
| Full core command | `.venv/bin/nox -s "tests-3.12(django='6.1')"` |
| Full example command | `.venv/bin/nox -s "examples-3.12(django='6.1')" -- -n 4` |
| Estimated runtime | Quick checks target under 30 seconds; broad suites/browser/downstream gates are longer and must be measured |

Use the available supported Python/Django pair and record it; the commands above are the research baseline.
Nox core sessions verify installed-distribution origin and run both recorder modes. Broad pytest runs use
multiple workers. Tiny parser checks and local server/browser-lifetime checks may run serially because
startup overhead or process isolation is the constraint. Do not claim editable-checkout coverage as a
fresh installed-wheel result.

## Sampling Rate

- After implementation changes: run the meaningful focused regression for the changed boundary.
- After the changelog cut: run all affected documentation modules and retain their negative controls.
- On the completed release candidate: run and record the full required gate set on its exact source revision.
- After fixes: rerun affected gates and refresh stale release evidence. Reuse valid unchanged evidence;
  do not repeat full suites at every intermediate task merely to satisfy a cadence.
- Before release-readiness acceptance: required core, examples, docs, lint, import/guard, crawl,
  distribution/README, and both downstream results must be accounted for.
- Quick feedback target: under 30 seconds, measured during implementation. Longer explicit release gates
  are exempt from the quick-feedback target, not from successful completion.

## Per-Task Verification Map

The planner must bind these behaviors to final plan/task IDs, waves, and unique phase threat IDs before
the checker runs. Proposed new test paths may be narrowed to equivalent existing test homes; keep this
document and plan commands in agreement. All execution statuses remain pending.

| Behavior | Requirement | Secure behavior / boundary | Verification | Exists | Status |
|----------|-------------|----------------------------|--------------|--------|--------|
| Shared changelog section helper | AC-01, D-02 | Honors supplied mutated text; selects first literal level-2 section without skipping empties or weakening assertions | Quick parser command above | New | Pending |
| All named lookups migrated | AC-01, D-02 | Bare-helper calls included; synthetic label-mode rename preserved | Affected modules; `git grep -n Unreleased -- tests` with every hit classified | Existing callers | Pending |
| Version and changelog cut | AC-02, D-03 | Four files agree, Beta retained, no branch release tag | Version-file checks, changelog content preservation, tag-ref inspection | Existing tooling | Pending |
| Crawler policy boundaries | AC-04, D-04 | Owned temporary data/server; same-origin redirect hops; no admin/logout/destructive requests; per-actor sessions | Quick crawler command and bounded local HTTP/browser negative controls | New | Pending |
| Crawler result semantics | AC-04, D-04 | All required findings reported; 5xx/JS errors fail; teaching syntax not falsely called a template error | Error-classification fixtures and one deliberately failing browser fixture | New | Pending |
| Full example crawl | AC-04, AC-05 | Seeded accounts authenticated; complete bounded crawl; cleanup verified | Manual `scripts/crawl_example.py` run and source-bound receipt | New script | Pending |
| Fresh distribution and README | AC-03, D-06 | Wheel installed outside checkout; environment leakage removed; site-packages origin and metadata proven | `uv build`, `scripts/check_dist.py`, fresh-project README execution receipt | Existing build/checker | Pending |
| Core and example readiness | AC-01, AC-05, D-05 | Both recorder modes; actual tutorial checkpoints collected | Full core and example commands above | Existing | Pending |
| Docs, imports, lint and B1–B12 | AC-05, D-05 | Separate navigation unittest; no silent waiver; source-bound results | Required gate set below and explicit B-item ledger | Existing | Pending |
| Both downstream canary rows | AC-05, D-05 | Verify actual test outcomes and installed-core provenance despite advisory status | Existing workflow or faithful local reproduction; both theme revisions recorded | Existing | Pending |
| Tag, publication and services | AC-06, AC-07, D-07 | Only main merge commit tagged after readiness; actual artifacts/services verified | Post-merge maintainer evidence | Manual | Pending |
| Ecosystem and announcement | AC-08, D-07 | Required companions ready first; conditional AdminLTE preserved; rc clock begins at core tag | Ordered manual launch ledger and immutable release links | Manual | Pending |

## Required Gate Set

- Full core and example commands above, including the tutorial checkpoints.
- `.venv/bin/ruff check .` and `.venv/bin/ruff format --check .`.
- `.venv/bin/mkdocs build --strict` and `.venv/bin/python -m unittest tests.docs_navigation`.
- Import/guard selection grounded in research: public API surface, stability documentation, check IDs,
  experimental app isolation, README snippet, delete-migration docs, and presentation-migration docs;
  preserve their existing assertions and use multicore pytest.
- Manual seeded example crawl with no 5xx or JavaScript errors.
- `uv build --out-dir <fresh-dist>` and `.venv/bin/python scripts/check_dist.py <fresh-dist>`, followed
  by actual README execution in a clean project using that wheel.
- Tabler and CoreUI canary suites, test outcomes, and installed-core provenance.
- B1–B12 ledger: every item satisfied or explicitly waived by the maintainer; planning grants no waiver.

Receipts must identify the tested revision, environment, commands, outcomes, and any limits. Bind candidate
evidence to the main merge commit before tagging; a green run against a different revision is not by itself
proof of release readiness. Keep the existing matrix, floor, translation, and publication checks intact.

## Wave 0 Requirements

- [ ] Small changelog parser cases, including empty-first-section and supplied mutated-input behavior.
- [ ] Small crawler boundary/classification tests and a disposable local HTTP/browser negative control.
- [ ] Isolated Playwright tooling and a successful Chromium launch probe; official package identity is
  corroborated in research. This routine setup adds no separate approval gate.
- [ ] Final plan/task/threat IDs and exact commands synchronized by the planner.

No new test runner, generic crawler framework, or CI crawl job is required.

## Manual-Only Verifications

| Behavior | Requirement | Why manual | Instructions |
|----------|-------------|------------|--------------|
| Reusable real example crawl | AC-04 | Issue explicitly keeps it a manual release check | Run the owned seeded environment; review all findings and retain the result/cleanup receipt |
| Main merge and publication | AC-06 | Maintainer launch occurs after the core PR merges | Verify merge SHA and readiness, then tag/push; inspect publish and exact PyPI install evidence |
| RTD, GitHub pre-release, demo | AC-07 | Separate external release actions | Activate version, create pre-release with changelog/migration link, verify demo version |
| Themes, Extensions, skill | AC-08 | Companion repositories own their release processes | Complete the fixed D-07 sequence and retain versions, SHAs, compatibility results, and links |
| Announcement and rc period | AC-08 | Maintainer communication and timing | Announce after companion readiness; record core-tag time as rc-period start |

Implementation can automate repeatable checks, but must preserve the issue's manual launch ownership
and actual completion evidence. Unfinished external steps remain pending, never implicitly accepted.

## Validation Sign-Off

- [ ] All final tasks have an automated verify or an explicit manual launch checkpoint.
- [ ] No three implementation tasks lack executable feedback.
- [ ] Missing test/tool references have creation/setup tasks before first use.
- [ ] No watch-mode commands or weakened existing assertions.
- [ ] Quick-feedback target measured; long release gates explicitly identified.
- [ ] Final task/wave/threat mappings agree with the plans.
- [ ] `nyquist_compliant: true` set only after this planning contract is complete.

**Approval:** Pending plan verification; execution results remain pending.
