---
phase: "07"
slug: theme-surface-stability-policy
status: verified
threats_open: 0
threats_total: 11
threats_closed: 11
asvs_level: 1
block_on: high
register_authored_at_plan_time: true
created: "2026-12-05"
---

# Phase 07 — Security

L1 mitigation audit of the approved four-plan threat register at core `6c0fbecb`.
The repeated T-07-SC entry is one shared accepted threat. All ten mitigations have code, test or
receipt evidence; the level-1 short-circuit in secure-phase applies. No broader penetration-test claim.

## Trust Boundaries

| Boundary | Control |
| --- | --- |
| Trusted theme settings to renderer lookup | Prefix lookup reuses the existing resolver; lookup does not invoke a renderer. |
| Documentation to static test tooling | Explicit owner sections, bounded table grammar and static AST/fence discovery. |
| Context values and requests to templates | Existing escaping, request processors, CSRF and independent GET-form boundaries retained. |
| Local preparation to external delivery | Explicit user authorization, exact published heads and issue receipt read-back. |

## Threat Register

| Threat ID | Category | Component | Severity | Disposition | Mitigation | Status |
| --- | --- | --- | --- | --- | --- | --- |
| T-07-01 | Tampering | Renderer lookup | medium | mitigate | `src/crud_views/lib/icons.py:194` delegates to `_get_renderers().get(prefix)`; `test_theme_consumer_resolves_registered_renderer_without_calling_it` and lookup failure/cache tests confirm identity and no invocation. | closed |
| T-07-02 | Tampering | Reference collector | high | mitigate | `collect_import_declarations` uses explicit `REFERENCE_SECTIONS`, owner checks, unique required sections and source diagnostics; malformed/duplicate/wrong-owner tests and `test_consumer_snippets_are_never_executed` preserve bounded static discovery. | closed |
| T-07-03 | Tampering | Registry and tag readers | high | mitigate | `inventory_rows`, `read_registry_inventory` and `assert_inventory_matches` validate rows before set equality; six families have missing/stale/duplicate/tier/grammar mutation tests. | closed |
| T-07-04 | Elevation of privilege | Context and prefix policy | medium | mitigate | Stability/theme policy retains permission boundaries, private producers, experimental ownership and eight internal markers; protected bulk/link/experimental and classification tests pass. No authorization runtime code changed. | closed |
| T-07-05 | Repudiation | Earlier handoff evidence | medium | mitigate | VALIDATION maps 43 + 38 + 27 = 108 source records to dispositions and retains historical limits; policy tests distinguish projections from private producers. | closed |
| T-07-06 | Tampering | Alert context | high | mitigate | `test_stable_alert_stock_render_preserves_escaping_and_body_context` renders hostile text through the real tag (including autoescape-off caller) and rejects script elements. | closed |
| T-07-07 | Spoofing | Request and form context | high | mitigate | Real card test checks request processor/user values, omission of unrelated caller context and a 64-character CSRF token. Filter tests check independent GET ownership, no nested forms or CSRF field, and explicit missing-helper limits. | closed |
| T-07-08 | Tampering | Stock template existence | medium | mitigate | Independent nine-template set and direct filesystem checks; missing-stock-file tests retain a loader override and still reject the missing shipped file. | closed |
| T-07-09 | Repudiation | Downstream evidence | high | mitigate | JSON binds actual core/base/head SHAs, zero-exit package checks and exit-1 empty private-helper scans. Both published PR heads equal tested heads; issue #89 receipt reads CLOSED/COMPLETED. Hosted main-dependency failures are explicitly retained. | closed |
| T-07-10 | Tampering | External publication | medium | mitigate | Handoff and patches were committed before the blocking-human checkpoint. The user explicitly approved publication; task 3 receipts record only authorized pushes, PR creation and issue coverage/closure. No merge or release occurred. | closed |
| T-07-SC | Tampering | Dependency installation | high | accept | Approved plans use prepared interpreters; no local dependency installation, upgrade or manifest change. Normal hosted CI dependency setup is recorded separately and introduces no phase dependency change. | closed |

## Accepted Risks Log

| Risk ID | Threat Ref | Rationale | Accepted By | Date |
| --- | --- | --- | --- | --- |
| AR-07-SC | T-07-SC | No new installation is needed; prepared runtimes and explicit source provenance are used. | Approved Phase 07 plans | 2026-12-05 |

## Security Audit

| Audit Date | Threats Total | Closed | Open | Run By |
| --- | --- | --- | --- | --- |
| 2026-12-05 | 11 | 11 | 0 | Phase orchestrator, ASVS level 1 source/evidence inspection |

## Sign-Off

- [x] Every planned threat has a disposition and evidence.
- [x] Accepted risk retains its approved scope.
- [x] `threats_open: 0`; `status: verified`.

Existing 29 skipped tests, six warnings, missing full version-matrix/browser evidence and companion hosted
CI merge dependency remain limitations. This audit adds no claim about those unverified environments.
