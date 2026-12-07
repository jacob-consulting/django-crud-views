# Phase 08: Cut 1.0.0rc1 and launch it with the themes, Extensions and the skill (#449) - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-12-07
**Phase:** 08 — Cut 1.0.0rc1 and launch it with the themes, Extensions and the skill (#449)
**Areas discussed:** Whether to capture the settled handoff or explore remaining operational details

---

## Settled issue handoff

The user invoked `$gsd-discuss-phase 8 refetch the issue`. Issue #449 was fetched from GitHub with its body
and comments; its last update was `2026-12-06T20:04:18Z`, and it had no comments. The local phase draft
already contained its corrected wording. The roadmap abbreviated two material details: all `Unreleased`
lookups, including bare-heading helper calls, and the separate docs-navigation unittest gate.

Prior project decisions, the latest three phase contexts, the wave plan, the original readiness review,
and relevant repository tooling were consulted. No separate phase SPEC, context, plans, interrupted
checkpoint, or matching pending todo was present. The required pre-phase codebase-map refresh was committed
on main as `b940808b` before this choice.

| Option | Description | Selected |
|--------|-------------|----------|
| Capture the settled handoff unchanged — recommended | Preserve the refetched issue's decisions and acceptance criteria without reopening them. | Yes |
| Discuss crawler operation | Running it locally, reviewing findings, and retaining evidence. | |
| Discuss the launch handoff | Release evidence, ecosystem coordination, and announcement readiness. | |

**User's choice:** `1` — Capture the settled handoff unchanged.

**Notes:** This selects direct context capture. No crawler-policy change, release-policy amendment, extra
scope, readiness waiver, or publication was requested. No further preference questions were needed.
The context retains all five core-PR and three manual-launch acceptance criteria, including the corrected
test lookup and docs-navigation requirements, branch `--no-tag`, and the ordered ecosystem launch.

---

## Agent's Discretion

No additional discretion was requested or granted. Ordinary planning details stay within issue #449's
fixed boundaries. The choice does not make AdminLTE unconditional or waive any release gate.

## Deferred Ideas

None introduced. Final 1.0.0 and its classifier, SECURITY.md, stable-link, and backlog work remain outside
the phase as already specified by the issue and wave plan.
