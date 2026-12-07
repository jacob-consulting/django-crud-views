---
phase: "08"
slug: "cut-1-0-0rc1-and-launch-it-with-the-themes-extensions-and-th"
status: planned
nyquist_compliant: true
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
- Before release-readiness acceptance: required core, examples, docs, lint, Vitest, import/guard, crawl,
  distribution/README, and both downstream results must be accounted for.
- Quick feedback target: under 30 seconds, measured during implementation. Longer explicit release gates
  are exempt from the quick-feedback target, not from successful completion.

## Per-Task Verification Map

All 11 tasks are bound below. Every runnable plan command has an immediately following observable
fails_when; commands are rooted at the execution checkout. Scratch environment variables are created
and recorded by their owning task. Automation described here is a plan contract, not an execution result.

| Task | Wave | Requirement / decision | Verification | Threat Ref | Status |
|------|------|------------------------|--------------|------------|--------|
| 08-01-01 | 1 | AC-01; D-01/D-02 | Parser + bulk/check-ID tests; supplied-text negative controls | T-08-01, T-08-02 | Pending |
| 08-01-02 | 1 | AC-01; D-02 | Five access/ancestry/delete/experimental/link modules, unchanged assertions | T-08-02 | Pending |
| 08-01-03 | 1 | AC-01; D-02 | Five remaining caller modules + label-mode regression; semantic heading-hit audit | T-08-02 | Pending |
| 08-02-01 | 1 | AC-04; D-01/D-04 | Pure lifecycle/policy tests; real alice depth-zero seeded login/render/cleanup and child core provenance | T-08-03, T-08-04, T-08-05, T-08-07, T-08-SC | Pending |
| 08-02-02 | 1 | AC-04; D-04 | Pure boundary/classification tests; real local browser controls; all-actor crawl | T-08-03 through T-08-07 | Pending |
| 08-03-01 | 2 | AC-01/AC-02; D-02/D-03 | Parsed four-version assertions, post-cut parser/check-ID/label-mode tests, body/tag snapshots | T-08-10 | Pending |
| 08-03-02 | 2 | AC-03; D-06 | Build/check_dist, exact wheel install and real external README smoke | T-08-08, T-08-SC | Pending |
| 08-03-03 | 2 | AC-01/AC-04/AC-05; D-05; PROJECT quality gates | Complete G1–G10 gate set, child core provenance and B1–B12 ledger below | T-08-07, T-08-09 | Pending |
| 08-04-01 | 3 | AC-06; D-07; PROJECT quality gates | Main-merge G1–G10 recheck, child core provenance, tag SHA, actual publish run and fresh PyPI install | T-08-07, T-08-11 | Manual pending |
| 08-04-02 | 3 | AC-07/AC-08; D-07 | RTD build/version, GitHub prerelease/body, core demo and theme receipts | T-08-12 | Manual pending |
| 08-04-03 | 3 | AC-08; D-07 | Extensions/skill/announcement receipts and tag+42-day assertion | T-08-12, T-08-13 | Manual pending |

Wave 1 plans 08-01 and 08-02 have disjoint file ownership. Wave 2 plan 08-03 depends on both;
wave 3 plan 08-04 depends on 08-03 and stops at the actual core merge boundary. No checkpoint is
auto-approved as a substitute for missing external receipts. No separate Playwright approval is required.

## Required Gate Set

| Gate | Exact command / concrete evidence | Failure direction |
|------|-----------------------------------|-------------------|
| G1 Core | `.venv/bin/nox -s "tests-3.12(django='6.1')"` | Nonzero or either full recorder-mode run absent; Nox installed-origin assertion rejects checkout imports |
| G2 Examples/tutorial | `.venv/bin/nox -s "examples-3.12(django='6.1')" -- -n 4` | Nonzero, Django series mismatch, required tutorial checkpoints missing/skipped |
| G3 Lint/format | `.venv/bin/ruff check . && .venv/bin/ruff format --check .` | Either nonzero or fixes/format changes required |
| G4 Docs | `.venv/bin/python -m unittest tests.docs_navigation && .venv/bin/python -m mkdocs build --strict` | Navigation nonzero or strict build warning/error; pytest is not navigation evidence |
| G5 Import/guards | `PYTHONPATH=src .venv/bin/python -m pytest tests/test1/test_public_api_surface.py tests/test1/test_stability_doc.py tests/test1/test_check_ids.py tests/test1/test_experimental_app.py tests/test1/test_readme_snippet.py tests/test1/test_delete_migration_docs.py tests/test1/test_presentation_migration_docs.py -n 4 -q` | Nonzero or newly skipped required guard |
| G6 Manual crawl | `"${CRAWL_PYTHON:?From 08-02}" scripts/crawl_example.py --report "${CRAWL_RECEIPT:?Fresh scratch JSON path}"` | Nonzero, incomplete, child runtime_core origin/version/SHA/PID mismatch, tracked-source drift, missing actor, 5xx or JavaScript error; retain all 4xx/template findings |
| G7 Build/dist | `uv build --out-dir "${RELEASE_DIST:?Fresh scratch directory}" && .venv/bin/python scripts/check_dist.py "$RELEASE_DIST"` | Nonzero, missing wheel/sdist, archive violation |
| G8 Fresh wheel README | `env -u PYTHONPATH -u DJANGO_SETTINGS_MODULE "${README_PYTHON:?Fresh environment}" "${README_PROJECT:?External project}/readme_smoke.py"` | Nonzero, missing README_WHEEL_OK, wrong version/origin/direct URL or non-200 CRUD GET |
| G9 Both canaries | Once per theme: `(cd "${THEME_CHECKOUT:?Recorded scratch clone}" && "${CORE_NOX:?Existing absolute Nox executable}" --envdir "${THEME_NOX_DIR:?Fresh environment directory}" -s "tests-3.13(django='6.1')")`, plus the unchanged downstream.yml installed-provenance block | Either theme test/provenance outcome not successful, wrong core/theme SHA, wrong override/site-packages/direct URL; advisory overall green is insufficient |
| G10 Vitest | `npm test` from repository root; package.json resolves this to `vitest run` | Nonzero, failed test, unavailable suite or missing source-matching green result before branch/tag push |

G9's separate provenance command is `.venv/bin/python "${CANARY_PROVENANCE:?Scratch copy of the complete downstream.yml provenance Python block}"`, run once per theme after its suite. The task exports NOX_ENVDIR to that theme's fresh environment directory so the unchanged block locates its single interpreter.
G9 may instead use hosted evidence at the exact candidate SHA when both individual test and provenance
outcomes exist. Local execution exports CORE_CHECKOUT, CORE_SHA and CRUD_VIEWS_SPEC as specified in
08-03-03. Both themes retain their own setup. Preserve the existing advisory CI policy.

G6 is explicitly checkout-backed: migrate/seed/runserver receive the selected checkout's src first in
a controlled PYTHONPATH. Before server readiness, the parent requires a fresh receipt from the owned
server PID reporting that checkout's src/crud_views/__init__.py, its pyproject version and selected SHA.
For final candidate/merge runs the version is 1.0.0rc1 and the SHA is RELEASE_SOURCE_SHA/MERGE_SHA.
The receipt is cleared between seed and server start, retained as runtime_core in crawl JSON, and
missing/mismatched provenance produces incomplete exit 2. A prior installed 0.30.0 is never accepted
as evidence merely because the parent script reports a newer git SHA. Stale-install and mismatch
controls are owned by 08-02-01. The installed-wheel gate G8 remains independent.

G10 is PROJECT.md's mandatory Vitest-before-each-push requirement. Candidate and actual merge
receipts record the tested source SHA; review changes require refreshed relevant evidence. A valid
source-unchanged result may be reused, but no branch or tag push proceeds without matching green
Vitest evidence. Neither Nox nor the browser crawl substitutes for this suite.

The scratch README proof installs the exact locally built wheel into a fresh environment outside the
repository, extracts the actual headline fence without fixture substitutions, supplies all documented
prerequisites, migrates, grants ordinary permissions and renders all five CRUD GET pages. Its recorded
script/commands and wheel hash are reusable proof artifacts, not a new committed execution framework.

Receipts must identify the tested revision, environment, commands, outcomes, and any limits. Bind candidate
evidence to the main merge commit before tagging; a green run against a different revision is not by itself
proof of release readiness. Keep the existing matrix, floor, translation, and publication checks intact.

## Wave 0 Requirements

- [ ] Small changelog parser cases, including empty-first-section and supplied mutated-input behavior.
- [ ] Small crawler boundary/classification tests and a disposable local HTTP/browser negative control.
- [ ] Isolated Playwright tooling and a successful Chromium launch probe; official package identity is
  corroborated in research. This routine setup adds no separate approval gate.
- [x] Final plan/task/threat IDs and exact commands synchronized by the planner.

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

- [x] All final tasks have automated verify/fails_when pairs; manual checkpoints additionally require actual launch receipts.
- [x] No three implementation tasks lack executable feedback.
- [x] Missing test/tool references have creation/setup tasks before first use (08-01-01, 08-02-01/02, 08-03-02).
- [x] No watch-mode commands or weakened existing assertions are planned.
- [ ] Quick-feedback runtime measured during execution; long release gates are explicitly identified.
- [x] Final task/wave/threat mappings agree with the plans.
- [x] `nyquist_compliant: true` describes the completed planning contract only; `wave_0_complete` remains false.

**Approval:** Pending independent plan checker; all implementation, gate and launch outcomes remain pending.

## B1–B12 release-readiness evidence map

All rows are pending execution. A waiver requires the actual maintainer's author, reason and date; no waiver
is supplied by CONTEXT, research, planning, an advisory workflow, or an older deferred-items note.

| ID | Current evidence required | Owner |
|----|---------------------------|-------|
| B1 | Current public export/import identities and documented policy imports resolve | 08-03-03, G5 |
| B2 | Accepted OrderedDownViewPermissionRequired export and paired migration; obsolete name absent according to existing guard | 08-03-03, G5/G1 |
| B3 | Policy/export/consumer inventories agree; no reopened classification or new API registry | 08-03-03, G5 |
| B4 | Phase 07 and 07.2 merged completion plus current stability guard and dependency-floor CI evidence | 08-03-03 |
| B5 | Merged 06.59 cleanup disposition and current candidate-source Sonar bugs/vulnerabilities result/triage | 08-03-03; ordinary pytest is insufficient |
| B6 | Four rc1 versions, original first-section body retained, no branch tag, built rc metadata | 08-03-01/02 |
| B7 | Actual README declarations in the external installed-wheel project, check/migrate and five CRUD GET pages | 08-03-02, G8 |
| B8 | Separate navigation unittest and strict docs build; preserved showcase/reference reachability | 08-03-03, G4 |
| B9 | Current process-prose guards and bounded human read of user-facing policy/migration sections | 08-03-03, G5 plus human check |
| B10 | Current migration prerequisite/checklist order, anchors and executable migration tests | 08-03-03, G4/G5 and merged 06.67 |
| B11 | Current metadata/support matrix agreement and candidate CI matrix receipts, including declared Django 6.1 | 08-03-03 |
| B12 | Existing rc-period security policy and all six apps; preserve deferred final policy | 08-03-03 |

The actual main merge commit gets its own G1–G10 and B receipts in 08-04-01 before tagging.
Evidence-only summary commits cite the tested source explicitly; their own SHAs are not asserted tested.
Keep the full required gate results in the phase summaries, not only in transient terminal output.

## Multi-source coverage audit

Requirements are issue-local AC-01–AC-08 from approved CONTEXT and issue #449. REQUIREMENTS.md explicitly
preserves later issue-scoped criteria; global STAB IDs remain assigned to their original phases.
The roadmap's prose requirement field is not parsed into invented IDs.

| Source | ID / feature | Plan / task | Status |
|--------|--------------|-------------|--------|
| GOAL | Verified main rc1 publication, aligned ecosystem, announcement and minimum rc period | 08-03 and 08-04 | COVERED |
| REQ | AC-01, release-independent tests and full post-cut suite | 08-01, 08-03-01/03 | COVERED |
| REQ | AC-02, four versions and untagged branch | 08-03-01 | COVERED |
| REQ | AC-03, local wheel/actual README in fresh project | 08-03-02 | COVERED |
| REQ | AC-04, retained manual crawl and release-source result | 08-02, 08-03-03 | COVERED |
| REQ | AC-05, all required gates and B1–B12 | 08-03-03 | COVERED |
| REQ | AC-06, main tag, publish and PyPI install | 08-04-01 | COVERED |
| REQ | AC-07, RTD/GitHub prerelease/public demo | 08-04-02 | COVERED |
| REQ | AC-08, themes/Extensions/skill before announcement | 08-04-02/03 | COVERED |
| CONTEXT | D-01, unchanged handoff, prerequisites, maintainability | All plans; 08-01/02 preconditions and 08-04 boundary | COVERED |
| CONTEXT | D-02, shared first-section helper, complete caller inventory, mutation/rename preservation, actual cut | 08-01 and 08-03-01 | COVERED |
| CONTEXT | D-03, existing bump --no-tag, four targets, Beta | 08-03-01 | COVERED |
| CONTEXT | D-04, manual seeded depth-three non-destructive browser crawl, reporting/exit contract | 08-02 and 08-03-03 | COVERED |
| CONTEXT | D-05, exact-source gates, separate navigation, both canaries and explicit B dispositions | 08-03-03, 08-04-01 | COVERED |
| PROJECT | Mandatory Vitest green before each push | 08-03-03, 08-04-01; G10 | COVERED |
| CONTEXT | D-06, local build/check_dist/fresh wheel README; no TestPyPI | 08-03-02 | COVERED |
| CONTEXT | D-07, fixed post-merge order, conditional companions, skill spelling and core-tag clock | 08-04 | COVERED |
| RESEARCH | Optional supplied parser text, literal first level-two boundary/empty section/UTF-8; nested headings | 08-01-01 | COVERED |
| RESEARCH | Current 21 lookups/12 callers as evidence, bare helper arguments, label-mode exception | 08-01-01/02/03 | COVERED |
| RESEARCH | Existing four-file serializer and clean-worktree bump; no new release runner | 08-03-01 | COVERED |
| RESEARCH | Owned DB/media/server lifetime, normal seeded login, all four actors, context isolation, verified child core provenance | 08-02-01/02, 08-03-03, 08-04-01 | COVERED |
| RESEARCH | URL/method/redirect-hop containment, query/fragment/depth rules, bounded time/pages/hops, passive assets | 08-02-01/02 | COVERED |
| RESEARCH | All response/console/pageerror diagnostics, 403 distinction, teaching panels, incomplete-run failure | 08-02-02 | COVERED |
| RESEARCH | Pure tests plus manual real-browser request-log controls; isolated official Playwright and launch probe | 08-02-01/02 | COVERED |
| RESEARCH | Fresh wheel/sdist hashes, outside-checkout README, cleaned env and installed provenance | 08-03-02 | COVERED |
| RESEARCH | Both core recorder modes, tutorial examples, docs navigation, Ruff and import/guard selection | 08-03-03 | COVERED |
| RESEARCH | Theme-owned setup, exact core/theme revisions/override, suite plus installed-provenance outcomes | 08-03-03 | COVERED |
| RESEARCH | Current B evidence including Sonar, floors/matrix, migration semantics and rc policy | 08-03-03 | COVERED |
| RESEARCH | Main-merge revalidation, matching-tag resume, service-specific receipts and ordered external flow | 08-04 | COVERED |

Exclusions are preserved: final classifier/SECURITY/stable-link changes and final backlog are outside Phase 08.
No feature is omitted for difficulty. No architecture decision, schema migration or new public API is introduced.

## Spec-less probe disposition — no silent drops

Input report: 13 unresolved keyword probes, including four unclassified. The nine classified probes below
are resolved by defensible source-grounded acceptance criteria in the plan truths; the four unclassified
rows remain explicitly flagged assumptions, not fabricated user resolutions. No row is dismissed.

| Requirement / category | Disposition | Authored destination / concrete predicate |
|------------------------|-------------|------------------------------------------|
| AC-01 / empty | Explicit | 08-01 truths: None reads disk, empty/missing heading errors, first empty release is not skipped |
| AC-01 / encoding | Explicit | 08-01 truths: UTF-8 text/body preserved without normalization, exact literal heading boundary |
| AC-02 / concurrency | Explicit | 08-03 truth and 08-03-01: clean tree, interrupted/concurrent state inspected, no allow-dirty or blind rerun |
| AC-03 / unclassified | Unresolved; flagged assumption | 08-03: finite actual README setup with fresh-wheel provenance; external outcomes still unobserved |
| AC-04 / unclassified | Unresolved; flagged assumption | 08-02: finite seeded example, explicit browser boundary/error controls, no claim of exhaustive runtime coverage |
| AC-05 / adjacency | Explicit | 08-03 truths: duplicate receipts do not substitute for another B item |
| AC-05 / empty | Explicit | 08-03 truths: missing/empty/unknown evidence or waiver keeps readiness incomplete |
| AC-05 / ordering | Explicit | 08-03 truths: named-gate/source association, not completion order; source changes refresh evidence |
| AC-06 / adjacency | Explicit | 08-04 truths: an existing tag must peel to the verified merge SHA; conflicting tag is not overwritten |
| AC-06 / empty | Explicit | 08-04 truths: missing merge/publish/install proof keeps AC-06 pending |
| AC-06 / ordering | Explicit | 08-04 truths and tasks: core publication precedes the remaining ordered launch |
| AC-07 / unclassified | Unresolved; flagged assumption | 08-04: RTD/GitHub/demo outcomes independently observed, never inferred from one another |
| AC-08 / unclassified | Unresolved; flagged assumption | 08-04: companion state/AdminLTE condition require actual maintainer receipts |

Accounting: 9 explicit truths + 4 flagged unresolved assumptions = 13 surfaced probes.
The additional launch-disclosure judgment in 08-04 is represented as the required flat structured
{statement, verification: backstop} truth. Without explicit evidence the verifier returns human_needed,
not an inferred pass.

Prohibition recall considered every AC. Routine parser/lifecycle/version correctness stays in edge checks;
generic origin/authorization threats remain with the STRIDE register and secure-phase review rather
than becoming a security laundry list. Two bespoke transparency/maintainer-intent constraints survive:
do not hide failed/ungranted readiness evidence, and do not call/announce core-PR completion a finished
ecosystem launch. They were serialized through projectProhibitions, carry unresolved/flagged-unverified
status, and have no check_* descriptors. Their explicit intent comes from D-05/D-07; their verification
is not claimed complete by planning.

## Planning-time checks and discovery

The repository pattern map and research supply the external-tool discovery already completed for this
phase. Current caller grep confirms the twelve modules and intentional label-mode exception; all existing
modification paths are git tracked and all five new source/test paths were absent when planned.
No graph exists; no graph dependency claim is made. The API-SURFACE zero-symbol hint is stale, not exhaustive.
The advisory assumption-delta scanner matched only “second-level”; 08-01 records no-change from D-02.
No matching TS/SQL/ORM schema paths exist in this scope, so the schema-push hook is inapplicable.

No broad suite, build, seed, server, install, tag or publication ran during planning. Structural and
command syntax checks validate the prompts only; execution statuses above remain pending.

Observed self-check: all four frontmatter/schema and plan-structure checks pass. The sole structural
warning is the one-way publication rating without a new decision checkpoint; D-07 explicitly settled
that action, so the documented already-settled exception applies. Automated command bodies pass
bash syntax validation and embedded Python payloads pass AST parsing. New task-created script/test
targets remain unexecuted. AC-01–AC-08 and D-01–D-07 are covered; all 13 non-supply-chain threat IDs
are unique, each task modifies at most five declared files, and same-wave ownership is disjoint.

Revision 1 addresses the independent checker's two blockers and one warning without changing the
four-plan/three-wave structure: child-observed crawler source provenance, mandatory source-bound
Vitest before each push, and per-command validation records. All 28 shell command bodies passed
bash -n; four embedded Python payloads and 20 distinct existing Python targets passed python-ast.
Each command now has its own record directly after fails_when: 18 have observed validation records;
10 explicitly name task-created targets that cannot yet be parsed, while recording the shell/available
Python checks that did pass. No future target is represented as already validated or executed.

Independent plan-checker recheck passed on 2026-12-07: all three findings resolved, zero remaining
blockers or warnings. The final decision-coverage gate reports 7/7 covered, and requirement coverage
reports AC-01–AC-08 (8/8). The failing-direction probe reports 28/28 valid. The command-path probe
is not applicable to these command forms and does not certify target paths. This sign-off establishes
planning readiness only; every implementation, release and launch result remains pending execution.

The advisory plan:post gap scanner reported AC-01–AC-08 as absent from global REQUIREMENTS.md.
These IDs are explicitly issue-local in 08-CONTEXT.md; the roadmap names issue #449 rather than
global requirement IDs. Its global-index warning does not invalidate the independently checked 8/8
plan assignments above. Global STAB requirements were not renamed or reassigned. The scanner also
confirmed all seven D decisions and returned block=false.
