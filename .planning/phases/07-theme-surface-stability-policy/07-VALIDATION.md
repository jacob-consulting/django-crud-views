---
phase: "07"
slug: "theme-surface-stability-policy"
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-12-05"
---

# Phase 07 — Validation Strategy

> Validation contract for execution. Research baselines are evidence of available infrastructure,
> not acceptance of changes that have not been implemented.

## Test Infrastructure

| Property | Value |
|----------|-------|
| Framework | Existing pytest 9.2.0, pytest-django, pytest-xdist 3.8.0; MkDocs; existing JavaScript tooling |
| Configuration | `pyproject.toml`, `tests/test1/conftest.py`, `mkdocs.yml`, `package.json` |
| Verified interpreter | `/home/alex/projects/alex/django-crud-views/.venv/bin/python` |
| Source binding | `PYTHONPATH="$PWD/src:$PWD"`, running from this worktree root |
| Quick baseline | 243 focused tests passed with two workers in 2.51 seconds during research |
| Documentation baseline | Strict MkDocs build passed in 1.59 seconds during research |

Set `CV_PHASE07_PYTHON` to the verified interpreter and confirm imported `crud_views.__file__`
resolves to this worktree's `src/crud_views/__init__.py`. If the interpreter moves, select an available
prepared interpreter and recheck provenance; do not silently test an installed copy from another checkout.

Quick command:

```bash
PYTHONPATH="$PWD/src:$PWD" "$CV_PHASE07_PYTHON" -m pytest tests/test1/test_stability_doc.py tests/test1/test_template_tag_catalogue.py tests/test1/test_icons_registry.py -q -n 2
```

Broad core command:

```bash
PYTHONPATH="$PWD/src:$PWD" "$CV_PHASE07_PYTHON" -m pytest tests -n 4
```

Documentation command:

```bash
PYTHONPATH="$PWD/src:$PWD" "$CV_PHASE07_PYTHON" -m mkdocs build --strict --site-dir /tmp/cv-phase07-site
```

## Sampling Rate

- After each implementation task: run its focused behavior or documentation guard tests.
- After integrating policy/reference/guard changes: run the preservation selection from RESEARCH.md
  and strict documentation build.
- Before phase acceptance: run the appropriate broad repository checks and collect the external receipts.
  Broad pytest uses multiple workers. Tiny icon-only selections may run serially to avoid worker startup.
- Target feedback latency for focused checks: under 30 seconds; retain actual measured results.
- Do not repeat unchanged broad suites without a new change, failure or unresolved concern.

## Per-Task Verification Map

The planner assigns final task IDs, waves and threat references to these coverage rows before plan verification.

| Coverage | Requirements / decisions | Secure behavior | Test type | Automated command suffix | Existing infrastructure | Status |
|----------|--------------------------|-----------------|-----------|--------------------------|-------------------------|--------|
| Public renderer lookup and retained parsing | STAB-04, D-03 | Existing renderer resolution and registration/cache semantics remain bounded | Unit | `-m pytest tests/test1/test_icons_registry.py -q` | Existing file; new behavior cases needed | Pending |
| Canonical reference declarations and category policy | STAB-01, STAB-02, D-01/D-02/D-04 | Private names remain internal; experimental APIs are not promoted | Guard | `-m pytest tests/test1/test_stability_doc.py -q -n 2` | Existing guard; bounded extensions needed | Pending |
| Bidirectional inventories and negative cases | STAB-03, D-05 | Unknown, nonexistent and untiered entries cannot disappear silently | Mutation/unit guard | `-m pytest tests/test1/test_stability_doc.py tests/test1/test_template_tag_catalogue.py -q -n 2` | Existing files; new rejection cases needed | Pending |
| Nine stable templates and documented context | STAB-01, AC-02 | Documentation exposes supported rendering data without promoting private producers | Producer/render and filesystem checks | `-m pytest tests/test1/test_stability_doc.py tests/test1/test_base_template_docs.py -q -n 2` | Existing fixtures; context cases needed | Pending |
| Approved CSS/browser inventory classifications | STAB-01, STAB-02, D-07/D-08 | Stable events/data attributes retain tiers; legacy protocol stays provisional | Documentation and preservation guards | `-m pytest tests/test1/test_stability_doc.py tests/test1/test_experimental_navigation_inventory.py -q -n 2` | Existing files; new assertions needed | Pending |
| Theme reliance link and reference build | STAB-06 | Links resolve and contracts remain discoverable | Documentation build | `-m mkdocs build --strict --site-dir /tmp/cv-phase07-site` | Existing configuration | Pending |
| Requirement rewording and split | D-06, AC-04 | STAB-05 ownership remains 07.2; no unsupported acceptance ticks | Source assertions and review | Compare requirement diff against CONTEXT.md and authoritative issue draft | Existing files | Pending |

Run the preservation selection in RESEARCH.md for the protected bulk/link-access/experimental policy suites,
earlier conditional/presentation/theme-adoption handoffs, base-template recipes and existing icon/tag checks.

## Wave 0 Requirements

- Extend the existing guard with finite reference-declaration and section-bounded registry readers.
- Add mutation cases for an unlisted registry key, nonexistent listed key, untiered tag and missing template.
- Add direct stock-template existence and documented-context coverage; reuse real producer/render fixtures.
- Add public renderer-lookup tests without changing the existing private resolver's behavior.
- Encode D-07/D-08 and retain the existing experimental and private boundaries.
- No test framework installation or new browser harness is needed for this bounded phase.

## External and Manual Verifications

| Behavior | Requirement | Why external/manual | Evidence required |
|----------|-------------|---------------------|-------------------|
| Both companion follow-up branches stop importing `_get_renderers` / `_icon_str` | STAB-04 / AC-03 | Those branches are outside this core worktree and require maintainer-owned delivery | Record branch/commit identity, scan `src`, and relevant downstream checks against the intended core revision |
| Theme portion of issue #89 is closed with evidence | STAB-06 / AC-05 | GitHub disposition is an external delivery action | Prepare the concrete coverage result; record actual approved/published disposition rather than inferring it from core tests |
| Complete earlier handoff classification preserves the agreed boundary | STAB-01, D-01/D-07/D-08 | Documentation completeness needs a source-based review in addition to finite registry tests | Account for every handoff row and distinguish supported data from private producers |

Follow-up preparation belongs before any required external approval. Do not mark the entire phase accepted
while required companion or issue evidence is missing. Do not fabricate downstream or full-matrix results.

## Validation Sign-Off

- [ ] Planner maps every final task to focused verification or an explicit external evidence checkpoint.
- [ ] No three consecutive automated tasks lack executable verification.
- [ ] Wave 0 covers every missing check referenced by plans.
- [ ] Every automated plan command has an observable `<fails_when>` statement; no watch flags.
- [ ] Focused feedback latency is measured against the 30-second target.
- [ ] Execution evidence satisfies required coverage before `nyquist_compliant: true` is set.

**Approval:** Pending execution evidence; this is a planning strategy.
