---
phase: 07-theme-surface-stability-policy
plan: "04"
subsystem: documentation
tags: [themes, stability, downstream, verification, publication]
requires:
  - phase: 07-03
    provides: Complete theme policy, public icon lookup, registry guards and nine template contexts
provides:
  - Corrected STAB wording with unchanged checkboxes and phase ownership
  - Final source-bound core regression and strict documentation evidence
  - Two committed companion patches with passing package suites and private-helper scans
  - Published Tabler/CoreUI PRs and issue 89 closure with exact-head and exact-body read-back
affects: [phase-07-verification, tabler, coreui, issue-89]
tech-stack:
  added: []
  patterns:
    - Isolated companion branches bind package tests to the recorded core checkout
    - Local preparation and actual external publication receipts remain separate
key-files:
  created:
    - .planning/phases/07-theme-surface-stability-policy/07-DOWNSTREAM-HANDOFF.md
    - .planning/phases/07-theme-surface-stability-policy/07-tabler-icons.patch
    - .planning/phases/07-theme-surface-stability-policy/07-coreui-icons.patch
    - .planning/phases/07-theme-surface-stability-policy/07-downstream-evidence.json
    - .planning/phases/07-theme-surface-stability-policy/07-04-SUMMARY.md
    - .planning/phases/07-theme-surface-stability-policy/deferred-items.md
  modified:
    - .planning/REQUIREMENTS.md
    - .planning/phases/07-theme-surface-stability-policy/07-VALIDATION.md
key-decisions:
  - Preserve global requirement status until integrated and external acceptance is established.
  - Reuse prepared companion runtimes and explicit source paths without installing dependencies.
  - Publish only after explicit maintainer approval, then verify actual heads, bodies and issue disposition.
  - Preserve hosted companion CI failures as a core-integration merge condition, distinct from source-bound local checks.
requirements-completed: []
requirements-contributed: [STAB-01, STAB-02, STAB-03, STAB-04, STAB-06]
requirements-scope: Plan contributions and external delivery complete; global requirement completion remains orchestrator-owned after phase verification.
actuals:
  tokens: 18047
  tasks: 3
  commits: 5
commits: 5
plan_head_before: f641496e010577a584a5906d574119e37934a6ce
plan_head_after: 167ca6a8fdba2ac15bc5c3d921d16288df15f468
companion_commits:
  tabler: 7cecbc7a7b367194f31018fc387abfb07d24227a
  coreui: 1fb3ad4bee53c25b5ad012150d01e0e38767a8d7
coverage:
  - id: D1
    description: Core contracts and exact requirement wording are verified against the selected source checkout.
    verification:
      - kind: integration
        ref: 07-VALIDATION.md#07-04-final-core-execution-evidence
        status: pass
      - kind: other
        ref: Exact requirement checkbox, STAB-06 and ownership-row preservation assertions
        status: pass
    human_judgment: false
  - id: D2
    description: Both local companion changes pass the three package suites and exact no-private-helper scans.
    verification:
      - kind: integration
        ref: 07-downstream-evidence.json
        status: pass
      - kind: other
        ref: Forward patch checking at each base and reverse checking at each head
        status: pass
    human_judgment: false
  - id: D3
    description: Maintainer-approved companion PRs and issue 89 disposition have verified published receipts.
    verification:
      - kind: other
        ref: 07-downstream-evidence.json published head/body fields and issue89 CLOSED/COMPLETED receipt
        status: pass
      - kind: other
        ref: 07-04-03 exact automated publication-receipt assertion
        status: pass
    human_judgment: false
duration: 22min
started: 2026-12-05T17:52:29Z
halted_at: 2026-12-05T18:07:23Z
resumed_publication_at: 2026-12-05T22:00:50Z
completed: 2026-12-05
status: complete
---

# Phase 07 Plan 04: Core evidence and verified downstream publication Summary

**Core source passes 21,870 tests; both tested companion heads are published as PR #13, and issue #89 is closed with the exact approved coverage.**

All three plan tasks are complete. The blocking-human checkpoint was honored during preparation, then
resumed after explicit maintainer approval. AC-03's companion publication and AC-05's issue disposition
have actual receipts. STATE/state.json/ROADMAP, global STAB completion and independent phase gates remain
with the orchestrator. Companion hosted tests currently fail against older core main; that separate merge
condition is recorded below. No PR was merged and no package was released.

## Task Commits

**Task 1:** `62c78e31`.

**Task 2:** `41be2484` (core evidence; companion commits are recorded separately in the table).

**Task 3:** `167ca6a8`.

| Task | Result | Commit | Files |
| --- | --- | --- | --- |
| 07-04-01 | Agreed STAB wording and final core evidence | `62c78e31` | REQUIREMENTS.md; 07-VALIDATION.md |
| 07-04-02 | Reviewable patches, exact source/check evidence and complete publication bodies | `41be2484` | Handoff; two patches; evidence JSON |
| 07-04-02 / Tabler | Public lookup/parser and 14 new regression cases | `7cecbc7a` in Tabler | checks.py; test_public_icon_checks.py |
| 07-04-02 / CoreUI | Public lookup/parser and 14 new regression cases | `1fb3ad4b` in CoreUI | checks.py; test_public_icon_checks.py |
| 07-04-03 | Verified companion publication and issue closure | `167ca6a8` | Handoff; evidence JSON; validation |

The persisted `gsd-plan-head-before-07-04` ledger measures **five** core ancestors through `167ca6a8`:
the three task commits, halted-summary commit `f9d8aefd`, and orchestrator checkpoint-tracking commit
`9d3456c4`. This count is measured, not limited to task commits. Completion metadata follows this
measurement. The two companion commits are separate repository measurements, not core ancestors.
Actual size uses chars/4 over realized plan-owned diffs plus the new deferred record: 66,334 core artifact
characters + 2,922 Tabler + 2,932 CoreUI = 72,188 / 4 = **18,047 tokens**. It excludes this self-report
and orchestrator-owned tracking files and is not a harness token count. Seven core requirement/evidence
files and four companion source/test files changed, plus this summary. Active recorded preparation and
publication time is approximately 22 minutes, excluding the checkpoint wait.

## Accomplishments and Verification

- STAB-01 through STAB-05 now match D-06: category policy and exact reference inventories, four tiers,
  extension of the existing three-way/registry/template guard, one public lookup plus existing parser and
  real companion follow-ups, and 07.2 floor ownership. Exact assertions preserve all requirement
  checkboxes, STAB-06 and traceability rows. The already-correct Added entry and all shared changelog,
  migration, tutorial, check-ID and dependency-floor content remain unchanged.
- Core source **`f641496e010577a584a5906d574119e37934a6ce`** was tested from the pinned phase worktree with
  `PYTHONPATH="$PWD/src"`, prepared Python **3.12.3** / Django **6.1.2**. Import-origin assertions select that
  worktree, and `src`, `docs`, `tests` and CHANGELOG remained unchanged throughout testing. Full
  `pytest tests -n 4` passed **21,870 tests**, with **29 skips and 6 warnings**, in **708.36s**. Strict MkDocs
  passed in **1.47s** at `/tmp/cv-phase07-plan04-evidence/site`; targeted Ruff lint/format passed on all
  four changed Python files. The unchanged **706-test** preservation run at `81b4c6d8` was reused.
- Tabler base `082c188619f3435f68ae7e7d8a969a44572d1962` and CoreUI base
  `c2f55b0bbfe299da3abfaa4c31acfd0783b7422a` matched GitHub main during read-only inspection. Existing main
  worktrees were clean and untouched. Isolated worktrees in `/tmp/cv-phase07-plan04-evidence/{tabler,coreui}`
  use branch `agent-phase07-public-icons`, with bases and baseline scans recorded before edits.
- Each actual `checks.py` uses `get_icon_renderer` and `resolve_icon`, retaining the remapping guard and
  warning ID/text/hint. Empty/raw/other-prefix values, whitespace, first-colon parsing and the public
  parser's one semantic lookup are covered. Tabler's three package suites passed **214 tests + 126
  subtests** on Python 3.14.7 / Django 6.1.2; CoreUI passed **302 tests + 455 subtests** on Python 3.14.7 /
  Django 6.1.3. No skips/warnings were reported in these six runs. Both core and theme module origins
  were asserted before testing; no dependency was installed or upgraded.
- Both exact `git grep -nE "_get_renderers|_icon_str" -- src` scans returned **exit 1, empty stdout and
  empty stderr**, compared with three baseline matches each. The two nonempty format patches pass
  forward checking using temporary indexes loaded with their bases and reverse checking at their heads.
  Changed-file Ruff and whitespace checks pass. The plan's local-preparation JSON/patch assertion passes.
- After explicit maintainer approval, normal non-forced HTTPS pushes published core `gsd/phase-07`
  initially at `9d3456c4` and both exact companion heads. The [Tabler PR #13](https://github.com/jacob-consulting/django-crud-views-tabler/pull/13)
  and [CoreUI PR #13](https://github.com/jacob-consulting/django-crud-views-coreui/pull/13) were read back as
  OPEN against main, with the expected SHAs and byte-for-byte approved bodies. Duplicate PR checks ran
  first. GitHub returned matching blob identities for all eight immutable core source paths; documented
  anchors already resolve in the strict local build. Both exact AC-03 scans were repeated and passed.
- Live #89 scope still consisted of the same two delivered halves; its body and two prior comments
  remained unchanged. The exact [approved theme coverage](https://github.com/jacob-consulting/django-crud-views/issues/89#issuecomment-7446272907)
  was posted after core links and both PRs existed, read back, then the issue was closed with reason
  completed. GitHub confirms **CLOSED / COMPLETED at 2026-12-05T22:02:46Z**. The local-preparation and
  publication-receipt assertions both pass. No shared credentials/remotes or protected branches changed.

Detailed commands, outputs and limits live in [07-VALIDATION.md](07-VALIDATION.md),
[07-DOWNSTREAM-HANDOFF.md](07-DOWNSTREAM-HANDOFF.md) and
[07-downstream-evidence.json](07-downstream-evidence.json). Temporary logs remain under
`/tmp/cv-phase07-plan04-evidence`; companion log content/hashes are also committed in JSON.

## Evidence Limits

The 29 core skips are not passing coverage; the requested command did not enumerate their reasons.
The six warnings are two Campaign `UnorderedObjectListWarning` reports and four test-model
`Book.from_db()` `RemovedInDjango2028Warning` reports about `fetch_mode`. They match retained earlier
categories and were not suppressed or repaired. These runs do not establish a supported-version matrix,
installed-distribution, new example/browser/assistive-technology or hosted canary result. Publication
read-back proves the actual PR heads match the source-bound results; it does not turn them into hosted
matrix successes. Core `src`, `docs`, `tests` and CHANGELOG remain unchanged from `f641496e`.

No runtime production message changed, so no translation extraction/compilation was needed. No new stub,
TODO/FIXME, skipped test or runtime trust boundary was introduced. Publication fields now contain real
receipts. T-07-09 is addressed by exact base/head/core provenance, scans/checks and published read-back;
T-07-10 is addressed by explicit maintainer approval before every external publication action.

## Deviations from Plan

- **[Rule 3 - Blocking] Unique strict-docs destination.** The orchestrator explicitly corrected the plan's
  inherited `/tmp/cv-0668-docs` destination to `/tmp/cv-phase07-plan04-evidence/site`; VALIDATION records
  the actual command. The source and strict behavior are unchanged.
- **Authorized ownership split:** state/roadmap/global acceptance remain orchestrator-owned. This plan
  record retains `requirements-completed: []` pending independent phase verification and global acceptance.

No product or architectural deviation was required. The companion package selections follow tracked
Taskfile/Nox suites using prepared source-bound runtimes; no install or substitute package was attempted.

## Issues Encountered

An SSH `git ls-remote` inspection stalled during preparation; GitHub's read-only API confirmed each base.
Publication successfully used bounded HTTPS commands with a per-command `gh` credential helper, without
changing shared/global configuration. There was no authentication gate.

## Deferred Issues

The newly triggered [Tabler Tests run](https://github.com/jacob-consulting/django-crud-views-tabler/actions/runs/47574547396)
and [CoreUI Tests run](https://github.com/jacob-consulting/django-crud-views-coreui/actions/runs/47574557935)
fail all four Python jobs. Their logs install core `@main`, then report `ImportError` for
`get_icon_renderer`; the new helper has not yet been integrated there. Both docs and lint pass.
The existing tracked Tests workflows provide no workflow_dispatch/workflow_call or core-source input;
Nox's local `CRUD_VIEWS_SPEC` override is not exposed as a hosted dispatch. No unrelated demo dispatch,
workflow redesign, dependency-floor change or merge was performed. Core integration and a successful
ordinary companion CI rerun remain required before those PRs merge. This is recorded in
[deferred-items.md](deferred-items.md), separately from the passing exact-source suites and delivery gate.

## Next Phase Readiness

The external checkpoint is satisfied; phase review, security and goal verification can proceed. The
orchestrator owns global tracking and requirement completion. Retain the two isolated companion
worktrees for review/CI, and preserve the core integration merge condition above. Source-bound evidence
was reused only after confirming unchanged files and published head identities. No merge or release was
authorized or performed.

## Self-Check: PASSED

All eight core artifacts exist. All three core task commits and the two intervening metadata commits
are ancestors of this branch; each companion commit is its clean isolated branch's HEAD. The persisted
ledger measures five core commits through `167ca6a8`. Local preparation and publication assertions,
source identity, exact published bodies/heads, issue CLOSED/COMPLETED read-back and whitespace checks
pass. Both source-bound scans pass; prior broad tests are reused only on unchanged source. Hosted CI
failures are explicitly retained above and are not represented as passing matrix evidence.
