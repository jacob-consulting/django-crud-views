# Phase 07: Theme-surface stability policy - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-12-05
**Phase:** 07-theme-surface-stability-policy
**Areas discussed:** Capture of the settled issue #446 handoff; research-stage classification clarifications

---

## Settled handoff

The assistant read the current roadmap, prior context and handoff inventories, the published issue #446
(which had no comments), its reviewed local draft and the relevant code/documentation. The main choices
were already settled, so the assistant presented one text-mode selection rather than reopening the tiers
or inventing new product questions.

| Option | Description | Selected |
|--------|-------------|----------|
| Capture the settled handoff unchanged — recommended | Write phase context with its decisions, acceptance criteria, references and ownership boundaries. | Yes |
| Discuss a specific concern first | Tell the assistant which part needs attention. | No |

**User's choice:** `1` — Capture the settled handoff unchanged.

**Notes:** The selection followed a summary of the four tiers, existing experimental guarantees, stable
theme keys/templates/JavaScript, the single new `get_icon_renderer` primitive, reuse of `resolve_icon`,
extension of the existing guard, removal of `PENDING_PHASE_07`, and the 07.1/07.2 ownership split.
The historical two-helper proposal was explicitly identified as superseded. No design amendment or
implementation acceptance was requested or inferred.

---

## Research-stage classification clarifications

Research identified two inventory groups without explicit tiers in #446. The assistant proposed:

| Surface | Proposed tier |
|---------|---------------|
| Six CSS token names and Bootstrap fallback behavior | Stable; literal fallback values are presentation |
| Three documented initializers and `cv.bootstrapAdapters(ns)` | Stable |
| Legacy formset DOM hooks and fragment request/response protocol | Provisional |
| Object-detail bundle key | Stable; individual asset paths provisional |
| Exact diagnostic warning wording | Internal, preserving documented behavior |

| Option | Description | Selected |
|--------|-------------|----------|
| Adopt this classification — recommended | Protect the main integration points while retaining flexibility in older plumbing. | Yes |
| Make all these documented browser contracts stable | Include DOM hooks, fragment protocol and asset paths; retain the proposed CSS and diagnostic treatment. | No |
| Specify different tiers | Provide a different classification. | No |

**User's choice:** `1` — Adopt this classification.

**Notes:** Recorded as D-07 and D-08 in CONTEXT.md. Provisional retains the approved minor-release
changelog/migration and patch-compatibility rule. Existing stable events and documented `data-cv-*`
attributes retain their earlier classification; the legacy hooks are the separate `cv-data-*`/`cv-form-*`
surface. This resolves the research blockers without changing runtime behavior or adding a capability.

---

## Agent's Discretion

No additional product decisions were delegated beyond the approved D-07/D-08 classification choices.
Routine research and planning details remain bounded by the issue, existing contracts and
developer-maintainability rule.

## Deferred Ideas

None introduced. The context retains the issue's existing exclusions and the maintainer-owned downstream
follow-up PR boundary. No pending todos matched this phase during the discussion.
