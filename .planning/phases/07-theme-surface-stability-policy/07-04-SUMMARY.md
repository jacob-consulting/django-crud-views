---
phase: 07-theme-surface-stability-policy
plan: "04"
subsystem: documentation
tags: [themes, stability, downstream, verification, checkpoint]
requires:
  - phase: 07-03
    provides: Complete theme policy, public icon lookup, registry guards and nine template contexts
provides:
  - Corrected STAB wording with unchanged checkboxes and phase ownership
  - Final source-bound core regression and strict documentation evidence
  - Two committed companion patches with passing package suites and private-helper scans
  - Complete proposed PR bodies and issue 89 coverage awaiting publication authorization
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
  modified:
    - .planning/REQUIREMENTS.md
    - .planning/phases/07-theme-surface-stability-policy/07-VALIDATION.md
key-decisions:
  - Preserve global requirement status until integrated and external acceptance is established.
  - Reuse prepared companion runtimes and explicit source paths without installing dependencies.
  - Stop at the approved blocking-human publication gate after all reversible preparation.
requirements-completed: []
requirements-contributed: [STAB-01, STAB-02, STAB-03, STAB-04, STAB-06]
requirements-scope: No global requirement completion; external delivery and phase verification remain pending.
actuals:
  tokens: 15271
  tasks: 2
  commits: 2
commits: 2
plan_head_before: f641496e010577a584a5906d574119e37934a6ce
plan_head_after: 41be2484290b81392f418c89fb923fbea800d784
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
    description: Publish companion follow-up PRs and dispose issue 89's theme remainder.
    verification: []
    human_judgment: true
    rationale: Approved D-03 and task 07-04-03 require explicit maintainer authorization followed by actual published-state receipts.
duration: 15min
started: 2026-12-05T17:52:29Z
halted_at: 2026-12-05T18:07:23Z
status: halted
checkpoint_task: 07-04-03
checkpoint_type: human-action
checkpoint_gate: blocking-human
---

# Phase 07 Plan 04: Core evidence and downstream publication checkpoint Summary

**Core passes 21,870 tests; both companion patches pass their package suites and exact scans, with complete publication bodies awaiting the approved human gate.**

This is a **halted execution record, not plan completion**. Tasks 1 and 2 are complete; task 3 has no
publication authorization or delivery receipts. AC-03's companion publication and AC-05's issue disposition
remain outstanding. All global STAB checkboxes are unchanged. STATE/state.json/ROADMAP and global acceptance
remain with the orchestrator; this executor did not update them.

## Task Commits

| Task | Result | Commit | Files |
| --- | --- | --- | --- |
| 07-04-01 | Agreed STAB wording and final core evidence | `62c78e31` | REQUIREMENTS.md; 07-VALIDATION.md |
| 07-04-02 | Reviewable patches, exact source/check evidence and complete publication bodies | `41be2484` | Handoff; two patches; evidence JSON |
| 07-04-02 / Tabler | Public lookup/parser and 14 new regression cases | `7cecbc7a` in Tabler | checks.py; test_public_icon_checks.py |
| 07-04-02 / CoreUI | Public lookup/parser and 14 new regression cases | `1fb3ad4b` in CoreUI | checks.py; test_public_icon_checks.py |
| 07-04-03 | Awaiting authorization and actual receipts | None | External gate remains open |

The two core task commits are measured from the persisted `gsd-plan-head-before-07-04` ledger.
The halted-summary metadata commit follows that measurement. The two companion commits are separate
repository measurements, not core ancestors. Actual size uses chars/4 over realized diffs: 55,227 core
artifact characters (including the final validation update) + 2,922 Tabler + 2,932 CoreUI = 61,081,
rounded up to **15,271 tokens**. This excludes the summary itself and is not a harness token count.
Six core requirement/evidence files and four companion source/test files changed, plus this summary.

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
- The handoff includes complete PR titles/bodies, the full #89 coverage/disposition body, source links
  and continuation steps. Eight distinct current-source page/anchor pairs resolve in the strict local
  build. Read-only GitHub inspection confirmed the prior non-theme receipt, merged PR #459 and #89 OPEN.

Detailed commands, outputs and limits live in [07-VALIDATION.md](07-VALIDATION.md),
[07-DOWNSTREAM-HANDOFF.md](07-DOWNSTREAM-HANDOFF.md) and
[07-downstream-evidence.json](07-downstream-evidence.json). Temporary logs remain under
`/tmp/cv-phase07-plan04-evidence`; companion log content/hashes are also committed in JSON.

## Evidence Limits

The 29 core skips are not passing coverage; the requested command did not enumerate their reasons.
The six warnings are two Campaign `UnorderedObjectListWarning` reports and four test-model
`Book.from_db()` `RemovedInDjango2028Warning` reports about `fetch_mode`. They match retained earlier
categories and were not suppressed or repaired. These runs do not establish a supported-version matrix,
installed-distribution, new example/browser/assistive-technology, hosted canary or published-branch result.

No runtime production message changed, so no translation extraction/compilation was needed. No new stub,
TODO/FIXME, skipped test or runtime trust boundary was introduced. Null publication fields are deliberate
checkpoint state, not implemented product placeholders. T-07-09 is addressed by exact base/head/core
provenance and scans/checks; T-07-10 remains enforced by withholding every external mutation.

## Deviations from Plan

- **[Rule 3 - Blocking] Unique strict-docs destination.** The orchestrator explicitly corrected the plan's
  inherited `/tmp/cv-0668-docs` destination to `/tmp/cv-phase07-plan04-evidence/site`; VALIDATION records
  the actual command. The source and strict behavior are unchanged.
- **Authorized ownership split:** state/roadmap/global acceptance remain orchestrator-owned. This halted
  record deliberately uses `requirements-completed: []` and does not advance phase completion.

No product or architectural deviation was required. The companion package selections follow tracked
Taskfile/Nox suites using prepared source-bound runtimes; no install or substitute package was attempted.

## Issues Encountered

An SSH `git ls-remote` inspection stalled and was terminated; GitHub's read-only API then confirmed each
exact main base successfully. There was no authentication gate or remote mutation. Core `gsd/phase-07`
is currently unpublished (GitHub branch 404), so the immutable policy links in the proposed bodies will
resolve only after authorized core publication. The companion default CI consumes core main: merge/release
coordination must make the new public helper available, or explicitly bind a check to the intended core.
The local package evidence is not substituted for that separate hosted condition.

## Checkpoint and Continuation

**Task 07-04-03 — Obtain companion delivery and issue #89 disposition receipts**

**Type:** human-action. **Gate:** blocking-human. **Progress:** 2/3 tasks complete.

Required next step: explicit authorization to publish the prepared companion branches/PR bodies and the
issue #89 coverage/disposition, including core branch publication if needed for its source links; or actual
maintainer-supplied PR and disposition links. No push, PR creation, comment or issue closure has occurred.

After authorization, execute only the approved publication actions, read back both actual PR head SHAs,
and record real URLs and source identities. Rerun scans/checks only if the published heads or core source
changed. Recheck live #89 scope, post the approved body, perform the approved disposition and record its
permalink/state. Both companion publication statuses must be `verified`, each published head must equal
its tested head, and `issue89.theme_closed` must be true with a real receipt before the plan's receipt
assertion can pass. Approval without publication does not complete this task.

Preserve these local checkouts and branches for continuation. Resume at task 3; do not redo tasks 1/2.
Change this summary to `status: complete` and let the orchestrator update global tracking only after
the required external receipts exist. Independent phase review and verification remain separate.

## Self-Check: PASSED

All seven core artifacts exist. Both core task commits are ancestors of this branch; each companion
commit is an ancestor of its own isolated branch. The persisted core ledger measures exactly two task
commits. Local preparation assertions, source identity, clean companion checkouts, patch applicability
and whitespace checks pass. This self-check covers the recorded 2/3-task preparation only; it does not
approve the blocking-human gate or fabricate publication receipts.
