# Phase 08: Cut 1.0.0rc1 and launch it with the themes, Extensions and the skill (#449) - Research

**Researched:** 2026-12-07
**Domain:** Django release verification, bounded manual browser crawling, ecosystem launch
**Confidence:** MEDIUM overall; repository behavior is source-grounded, external API findings use official documentation.

<user_constraints>
## User Constraints (from CONTEXT.md)

The following decisions and planning-discretion text are copied verbatim from the approved context. [VERIFIED: 08-CONTEXT.md:23-123]

<!-- DATA_H7P4K2WA_START -->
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
<!-- DATA_H7P4K2WA_END -->

### Deferred Ideas (OUT OF SCOPE)

[VERIFIED: 08-CONTEXT.md:216-218]

<!-- DATA_M8R3X6CN_START -->
No new ideas were deferred during discussion. Preserve the existing exclusion of final 1.0.0: the
Production/Stable classifier, SECURITY.md 1.0.x policy, README `/stable/` links, and 1.0-final backlog
follow the rc period. Do not move those changes into the rc1 PR.
<!-- DATA_M8R3X6CN_END -->
</user_constraints>

## Project Constraints (from AGENTS.md)

The working-directory AGENTS.md supplies the same project guidance as CLAUDE.md. Apply the following actionable directives; paths in older architecture prose are not an instruction to undo the current src layout. [VERIFIED: CLAUDE.md:1-152; pyproject.toml:102-110]

- Keep every decision understandable and maintainable by the developer; prefer bounded, self-contained changes, preserve proven paths, document unsupported cases, and account for cognitive/runtime costs. [VERIFIED: CLAUDE.md:17-33]
- Refresh maps on main after the preceding PR merges and before creating a phase workspace; skip if no intervening merge. Check existing worktrees; use the documented gsd-workspace convention when creating one. Do not mix map changes into this phase. [VERIFIED: CLAUDE.md:67-92]
- Broad pytest runs use multiple workers; bounded worker counts are acceptable when sharing resources. Serial execution requires a concrete isolation/debugging reason or a tiny selection; do not interrupt a running verification just to change workers. [VERIFIED: CLAUDE.md:134-140]
- Use the existing uv/task/nox/pytest, Ruff, MkDocs and build commands. The format hook runs on commit. This environment requires python3 or an explicit virtual-environment interpreter outside Nox. [VERIFIED: CLAUDE.md:35-65; session command probes]
- Preserve the view attribute/fixture conventions, including `cv_`, `wf_`, `cv_<model>`, `user_<model>_<permission>`, and `client_user_<model>_<permission>`. Preserve permission mapping: `list/detail→view, create→add, update→change, delete→delete`. [VERIFIED: CLAUDE.md:138-147]
- Use double quotes and 120-character Python lines, existing Hatchling packaging and bump-my-version synchronization. A new `### Breaking` entry before final must also update the migration guide; merely renaming the release heading does not create a new breaking change. [VERIFIED: CLAUDE.md:148-152; CHANGELOG.md:3-35]
- Keep experimental navigation explicitly opt-in. Do not change runtime public APIs, app ordering, templates, card presentation or showcase behavior to perform release bookkeeping. [VERIFIED: CLAUDE.md:7-15; 08-CONTEXT.md:32-36,193-198]

## Summary

Implement this as a small core release-preparation change followed by explicit maintainer checkpoints. The current changelog still starts with `## Unreleased`; its `### Maintenance` section includes the SonarQube cleanup entry. The existing prerelease serializer and four-file version synchronization already support the cut, but `commit = true` and `tag = true` require the approved explicit no-tag command. [VERIFIED: CHANGELOG.md:1-30; pyproject.toml:176-209]

The substantial new behavior is the manual crawler. Reuse the example's real seed/login contract, put its database in disposable storage, keep authentication per actor, and exercise actual browser JavaScript. Keep the queue, URL policy, diagnostics and server lifetime small enough to explain. Ordinary HTTP denials, runtime JavaScript failures and template diagnostics need separate reporting; all readiness evidence must identify the tested source revision. [VERIFIED: examples/bootstrap5/project/management/commands/seed.py:10-21; examples/bootstrap5/project/seeding.py:6-33; 08-CONTEXT.md:54-73]

**Primary recommendation:** plan four bounded deliverables: release-independent changelog tests; manual crawler with meaningful boundary checks; the untagged version/changelog cut plus release evidence; and an ordered post-merge launch handoff. This is a proposed work split within the approved scope, not an additional locked decision. [VERIFIED: 08-CONTEXT.md:38-123]

## Architectural Responsibility Map

| Capability | Primary tier | Secondary tier | Rationale / provenance |
|---|---|---|---|
| Changelog selection | Test utilities | Repository documentation | Tests select the release text; production runtime does not need a parser. [VERIFIED: 08-CONTEXT.md:40-48] |
| Version cut and artifacts | Developer/release tooling | Package metadata | Existing bump/build configuration owns this. [VERIFIED: pyproject.toml:98-126,176-209] |
| Seed and serve example | Local Django process | Disposable SQLite storage | Settings currently declare `"NAME": BASE_DIR / "db.sqlite3"`; override this in the crawl's isolated settings, not the shared checkout. [VERIFIED: examples/bootstrap5/project/settings.py:124-129] |
| Link traversal and JS observation | Browser/client driven by Python | Local example server | A real browser emits runtime errors; the script controls discovery and reporting. [CITED: https://playwright.dev/python/docs/library] |
| Theme compatibility | Theme-owned Nox sessions | Core checkout/distribution | `CRUD_VIEWS_SPEC` swaps only core; retain theme-owned setup. [VERIFIED: .github/workflows/downstream.yml:25-38,68-87] |
| Publication and announcement | Maintainer/external services | Main merge commit | Ordered actions and separate acceptance are already approved. [VERIFIED: 08-CONTEXT.md:75-116] |

<phase_requirements>
## Phase Requirements

These are issue-local criteria. Global STAB requirements are preservation evidence, not identifiers to reassign to Phase 08. [VERIFIED: .planning/REQUIREMENTS.md:11-13; 08-CONTEXT.md:99-116]

| ID | Description | Research support |
|---|---|---|
| AC-01 | No named Unreleased lookup; preserve the synthetic label-mode rename; full suite passes after cut. | Complete caller inventory, optional-input helper contract, mutation preservation. [VERIFIED: 08-CONTEXT.md:103-104] |
| AC-02 | Four version files say 1.0.0rc1; no branch release tag. | Existing serializer, clean-worktree bump, tag checks. [VERIFIED: 08-CONTEXT.md:105] |
| AC-03 | Fresh project installed from the local wheel runs the README snippet. | External project recipe, exact fence extraction and installed-origin proof. [VERIFIED: 08-CONTEXT.md:106] |
| AC-04 | Reusable crawler exists; release-commit run has no 5xx or JavaScript errors. | Isolated seed/server, depth-three queue, diagnostics and safety tests. [VERIFIED: 08-CONTEXT.md:107] |
| AC-05 | Every B1–B12 item satisfied or explicitly waived; required gates recorded. | Readiness ledger and source-bound command matrix below. [VERIFIED: 08-CONTEXT.md:108] |
| AC-06 | Main merge commit tagged; publish passes; exact prerelease installs from PyPI. | Post-merge identity and published-wheel receipt. [VERIFIED: 08-CONTEXT.md:112-113] |
| AC-07 | Versioned RTD docs, GitHub prerelease and rc1 demo exist. | Separate service checks, not inferred from publishing. [VERIFIED: 08-CONTEXT.md:114] |
| AC-08 | Required themes, Extensions result and matching skill release precede announcement. | Ordered maintainer checklist and version/provenance receipts. [VERIFIED: 08-CONTEXT.md:115-116] |
</phase_requirements>

## Standard Stack

Retain established tooling; this phase does not justify runtime dependency upgrades. The table distinguishes installed versions from registry observations rather than recommending every newest release. Registry dates below were read from each project's PyPI JSON endpoint on the research date. [VERIFIED: session importlib.metadata and PyPI JSON probes; pyproject.toml:61-89]

| Component | Installed here | Registry observation / latest upload | Use |
|---|---:|---|---|
| Python | 3.12.3 | Not a package upgrade recommendation | Explicit interpreter for scripts. [VERIFIED: session python3 --version] |
| Django | 6.1.2 | 6.1.4 / 2026-12-02 | Existing example application. [CITED: https://pypi.org/pypi/Django/json] |
| pytest / pytest-xdist | 9.2.0 / 3.8.0 | 9.2.0 / 2026-10-27; 3.8.0 / 2025-07-01 | Existing tests, multicore broad runs. [CITED: https://pypi.org/pypi/pytest/json] [CITED: https://pypi.org/pypi/pytest-xdist/json] |
| bump-my-version | 1.6.7 | 1.8.7 / 2026-12-01 | Existing version serializer; do not change its policy. [CITED: https://pypi.org/pypi/bump-my-version/json] |
| uv | 0.12.19 | 0.13.13 / 2026-12-04 | Build and isolated install. [CITED: https://pypi.org/pypi/uv/json] |
| Nox | 2026.10.20 | 2026.10.20 / 2026-10-20 | Reuse installed-package sessions. [CITED: https://pypi.org/pypi/nox/json] |
| Ruff / MkDocs | 0.17.3 / 1.6.1 | 0.17.6 / 2026-11-19; 1.6.1 / 2024-08-30 | Existing lint/format/docs gates. [CITED: https://pypi.org/pypi/ruff/json] [CITED: https://pypi.org/pypi/mkdocs/json] |
| `playwright` [WARNING: flagged as suspicious — verify before using.] | Missing in repository .venv | 1.65.3 / 2026-12-01 | Standalone Python sync API and Chromium for the manual crawl. Identity confirmed by official docs and PyPI; raw audit limitation below. [CITED: https://playwright.dev/python/docs/library] [CITED: https://pypi.org/project/playwright/1.65.3/] |

Use Python standard-library subprocess/tempfile/urllib.parse/collections/json for ownership, queueing and receipts. No general crawler framework, browser-test framework, queue service, database server or release orchestration framework is needed. This is a bounded implementation recommendation based on the fixed scope. [VERIFIED: 08-CONTEXT.md:54-59,120-123]

**Installation planning:** use an isolated developer environment for Python Playwright, install the matching Chromium build through that interpreter's `-m playwright install chromium`, and make a real launch probe. Keep Playwright out of the shipped core runtime requirements and keep the crawl out of CI. Official docs describe the separate package/browser installation steps. [CITED: https://playwright.dev/python/docs/library] [VERIFIED: 08-CONTEXT.md:54-59]

## Package Legitimacy Audit

Only Python Playwright is a new tool identified for this phase. Both system Python and the repository interpreter lack pip, so the mandated `pip index versions playwright` check could not run; the actual failure was `No module named pip`. The authoritative PyPI JSON endpoint was read directly instead. No package was installed during research. [VERIFIED: session registry/environment probes]

| Package | Registry | Observed project age | Downloads | Source repository | Raw verdict | Disposition |
|---|---|---|---|---|---|---|
| `playwright` | PyPI | First published 2021-02-24; latest upload 2026-12-01 | Not returned | Microsoft/playwright-python, explicitly supplied by PyPI homepage and release-notes metadata | Raw tool result: SUS (latest-upload age and incomplete metadata) | Official identity corroborated by the registry and project docs; use as isolated developer tooling. [CITED: https://pypi.org/pypi/playwright/json] [CITED: https://playwright.dev/python/docs/library] |

The tool used the latest upload date and did not recognize repository metadata present in the direct registry response. No identity mismatch was found; unknown download/repository fields are not evidence of compromise. Orchestrator resolution: ordinary isolated developer-tool setup is authorized by the session instructions, and incomplete metadata alone does not add a human approval checkpoint. Preserve the actual provenance and browser launch checks without inventing a release-policy gate. [VERIFIED: session package-legitimacy result and orchestrator direction; direct PyPI JSON probe]

**Removed packages:** none. **Node postinstall audit:** not applicable to this Python-only new tool. Existing JavaScript dependencies remain owned by the repository lockfile. [VERIFIED: package.json:19-23; session package-legitimacy result]

## Architecture Patterns

### System Architecture Diagram

```mermaid
flowchart TD
    A[Approved release changes] --> B[Commit candidate without tag]
    B --> C[Core, examples, docs, lint and guards]
    B --> D[Local wheel and fresh README project]
    B --> E[Isolated seeded example]
    E --> F[Separate browser session per account]
    F --> G{Allowed origin, path, method and depth?}
    G -->|Yes| H[Render page and collect errors and links]
    H --> G
    G -->|No| I[Record bounded skip]
    C --> J[Revision-bound readiness ledger]
    D --> J
    H --> J
    K[Theme-owned canary suites and provenance] --> J
    J --> L{All required gates and B1–B12 accounted for?}
    L -->|No| M[Fix and rerun affected evidence]
    L -->|Yes| N[Core PR review and merge]
    N --> O[Verify exact main merge commit]
    O --> P[Maintainer tag: PyPI and Render]
    P --> Q[RTD and GitHub prerelease]
    Q --> R[Themes, Extensions and matching skill]
    R --> S[Announcement; rc period measured from core tag]
```

This is the recommended data/evidence flow for the approved handoff; it does not claim that any gate has run. [VERIFIED: 08-CONTEXT.md:38-116]

### Component Responsibilities

| Component | Recommended scope | Source anchor |
|---|---|---|
| New test helper | One release selector; optional input text for mutation tests | Proposed `tests/test1/changelog.py`, explicitly suggested in context. [VERIFIED: 08-CONTEXT.md:40-48] |
| Existing documentation tests | Replace only release lookups; preserve assertions and subsection helpers | Caller inventory below. |
| New manual script | Server ownership, account sessions, bounded crawl and machine-readable result | Proposed `scripts/crawl_example.py`, required by context. [VERIFIED: 08-CONTEXT.md:54-59] |
| Small regression selection | Helper mutation semantics and crawler boundary/failure behavior | Proposed tests, not a second broad browser suite. |
| Phase summary/evidence | Candidate revision, commands, results, B ledger and launch receipts | Required evidence, separate from publication. [VERIFIED: 08-CONTEXT.md:60-73,75-116] |

### Pattern 1: Release-independent selection without weakening existing tests

Current source has **21 lookups in 12 files**. The following table records the actual opened caller sites, not the historical count as an allowlist. Each quoted form appears verbatim in its cited source. [VERIFIED: session git grep and opened caller ranges]

| File | Current lookup lines | Quoted selector form |
|---|---|---|
| test_access_trace_docs.py | 328, 484 | `.split("## Unreleased", 1)` / `.split("## Unreleased\n", 1)`. [VERIFIED: tests/test1/test_access_trace_docs.py:326-329,483-485] |
| test_ancestor_docs.py | 839, 978 | `"## Unreleased"`. [VERIFIED: tests/test1/test_ancestor_docs.py:838-840,976-979] |
| test_bulk_docs.py | 512, 705, 735 | `section((ROOT / "CHANGELOG.md").read_text(), "Unreleased")`. [VERIFIED: tests/test1/test_bulk_docs.py:510-513,703-706,734-736] |
| test_check_ids.py | 308 | `_section(_section(changelog, "Unreleased"), "Breaking", 3)`. [VERIFIED: tests/test1/test_check_ids.py:305-310] |
| test_delete_migration_docs.py | 828 | `"## Unreleased"`. [VERIFIED: tests/test1/test_delete_migration_docs.py:827-829] |
| test_experimental_navigation_docs.py | 609 | `.split("## Unreleased\n", 1)`. [VERIFIED: tests/test1/test_experimental_navigation_docs.py:607-610] |
| test_link_access_docs.py | 150, 248, 278, 443 | `"## Unreleased"`. [VERIFIED: tests/test1/test_link_access_docs.py:149-151,246-249,277-279,442-444] |
| test_manage_command_docs.py | 140 | `.split("## Unreleased\n", 1)`. [VERIFIED: tests/test1/test_manage_command_docs.py:139-141] |
| test_manage_docs.py | 166, 180 | `.split("## Unreleased", 1)`. [VERIFIED: tests/test1/test_manage_docs.py:165-167,178-181] |
| test_pagination_docs.py | 168 | `"## Unreleased"`. [VERIFIED: tests/test1/test_pagination_docs.py:166-169] |
| test_presentation_migration_docs.py | 254 | `.split("## Unreleased", 1)`. [VERIFIED: tests/test1/test_presentation_migration_docs.py:253-255] |
| test_theme_adoption_docs.py | 240, 551 | `.split("## Unreleased", 1)`. [VERIFIED: tests/test1/test_theme_adoption_docs.py:238-241,550-552] |

Recommended helper contract: `current_release_section(text: str | None = None) -> str`. Read the repository changelog only when text is omitted; select the first line beginning exactly `## `, preserve its nested content, and stop before the next level-two heading. Returning the body without the heading fits current callers. Fail clearly if no release heading exists. Do not skip an empty first section or find a later release by its contents. These are implementation choices implementing the approved first-section requirement. [VERIFIED: 08-CONTEXT.md:40-48; tests/test1/test_check_ids.py:299-310]

**Critical mutation seam:** `_migration_problems(guide, changelog)` is fed changed text by `test_alias_migration_negative_controls`, including `"**System check identifiers**"` → `"**Unrelated change**"`. Pass that supplied text to the shared helper; rereading disk would make the negative test cease testing its mutation. [VERIFIED: tests/test1/test_check_ids.py:305-310,525-546]

Preserve `renamed = changelog.replace(top, "## Unreleased\n\n## 1.0.0\n", 1)` and the surrounding label-mode contract. That test intentionally verifies its own content-based historical contract across an empty new section. Do not migrate its selector to the new first-section helper. [VERIFIED: tests/test1/test_label_mode_docs.py:409-417]

Do not open a new empty top section in the real changelog as part of this cut: the locked requirement is to rename the existing section, and the migrated tests deliberately select the first section. Preserve the release body byte-for-byte, including `### Maintenance`. [VERIFIED: 08-CONTEXT.md:40-48; CHANGELOG.md:3-30]

### Pattern 2: Untagged cut with existing version tooling

The source-of-truth replacement targets are `filename = "pyproject.toml"`, `filename = "src/crud_views/__init__.py"`, `filename = "docs/index.md"`, and `filename = "README.md"`; the configured prerelease part uses `values = ["final", "rc"]` and `optional_value = "final"`. [VERIFIED: pyproject.toml:176-209]

Commit the helper/crawler changes first so the bump runs in a clean phase worktree. Use the approved command through the environment's executable; a dry run is useful before the actual cut. Do not pass allow-dirty to absorb other agents' work. Record the commit the bump creates and verify no new release tag. Keep the classifier literal `"Development Status :: 4 - Beta"`. [VERIFIED: pyproject.toml:12,176-209] [CITED: https://callowayproject.github.io/bump-my-version/reference/cli/]

### Pattern 3: One owned local example process and one session per actor

Recommended bounded lifecycle:

1. Preflight the chosen interpreter, Playwright and browser launch. Create a temporary directory for SQLite/media and local crawl settings. Import the existing example settings, override only local storage/host settings needed for isolation, and preserve the example code/templates/assets.
2. Run migrations and the existing seed command using those same isolated settings. Do not run seed against the ordinary checkout database. Start one owned loopback server without autoreload; wait for its own readiness and fail if it exits or its port cannot bind. Teardown must terminate and wait for that exact child, close browser contexts, then remove temporary files on both success and exception.
3. Create a new browser context per seeded account; log in through the example's normal login form and validate that the login succeeded before crawling. Never use a superuser shortcut. Add an anonymous pass if useful, but it does not replace any seeded account.
4. Use a FIFO breadth-first queue starting at the home page at depth zero; visit depth-three pages but enqueue no fourth-level discoveries. Keep visited sets per actor. Preserve query strings so sorting/pagination URLs are exercised; discard fragments and normalize URLs through a parser. Add an explicit per-account page ceiling and report an incomplete crawl if reached.
5. Extract anchor URLs without clicking action widgets or submitting forms. Allow only non-destructive reads after login. Keep normal GET confirmation pages reachable; block actual write methods and action-form submissions, not every URL containing a word such as delete.
6. Write a deterministic summary plus detailed findings, with actor, discovered URL, parent URL/depth, final URL/redirect chain, response status, error category and message. Report setup failures/incomplete traversal distinctly from successful completion.

The isolated storage necessity is grounded in `"NAME": BASE_DIR / "db.sqlite3"`. Seed accounts are exactly `("alice", "alice", False)`, `("bob", "bob", False)`, `("charlie", "charlie", False)`, `("developer", "developer", False)`. The command runs `ensure_demo_users()` then seeds every feature. [VERIFIED: examples/bootstrap5/project/settings.py:124-129; examples/bootstrap5/project/seeding.py:6-33; examples/bootstrap5/project/management/commands/seed.py:13-21]

Login routing uses `path("login/", LoginView.as_view(form_class=CrispyAuthenticationForm), name="login")`; forbidden routes are defined as `"logout/"` and `"admin/"`. The normal form's field layout is `Layout("username", "password", FormActions(Submit("login", _("Log In"))))`. [VERIFIED: examples/bootstrap5/project/urls.py:13-26]

Native action mutation is implemented in `def post(self, request, *args, **kwargs):` with `cv_list_action_method = "post"`; ordered actions inherit that path. This supports a read-only link crawl, but the boundary regression must also verify no unexpected automatic POST/PUT/PATCH/DELETE reaches its fixture server. [VERIFIED: src/crud_views/lib/views/action.py:12-23; src/crud_views/lib/views/action_ordered.py:18-38,46-66]

### URL, redirect and resource policy

Use exact parsed origin equality (scheme, normalized host, effective port), reject userinfo/non-HTTP schemes, and check normalized path segments for admin/logout. Apply the policy before any discovered navigation and at redirect boundaries, not only after navigation has happened. Keep redirects within the original crawl depth with a small explicit hop limit and detect loops. [VERIFIED: 08-CONTEXT.md:54-59]

**Do not assume an anchor filter or page.route alone contains redirect chains.** Official documentation says the page route handler runs only for the first URL in an automatic redirect chain; the request/route APIs expose redirect relationships and `max_redirects=0`. Use a bounded hop-by-hop resolution with automatic redirects disabled, validating each Location before following and rendering the final allowed URL in the browser. Confirm the chosen transport with local redirect tests; a post-navigation origin assertion is diagnostic only. Disable service workers when using interception. [CITED: https://playwright.dev/python/docs/api/class-page#page-route] [CITED: https://playwright.dev/python/docs/api/class-route#route-fetch] [CITED: https://playwright.dev/python/docs/api/class-request] [CITED: https://playwright.dev/python/docs/api/class-browsercontext#browser-context-route]

Distinguish same-origin **page traversal** from external passive assets. The example actually loads Bootstrap from `https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js`, Font Awesome from `https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.7.2/css/all.min.css`, and jQuery from `https://code.jquery.com/jquery-3.7.1.js`. Blocking all external assets would invalidate JS coverage. Allow the existing passive assets, keep external links out of the queue, and report asset-load/network failures without silently ignoring them. [VERIFIED: examples/bootstrap5/project/templates/project/base.html:15-32]

### Error reporting and exit semantics

Collect HTTP failures from response events, including subresources; a request-failed event alone does not detect HTTP 404/503. Collect console errors and uncaught page exceptions before the first navigation in each context. Keep diagnostics throughout the account session so login/startup errors are not dropped. [CITED: https://playwright.dev/python/docs/api/class-page#page-on-response] [CITED: https://playwright.dev/python/docs/api/class-page#page-on-request-failed] [CITED: https://playwright.dev/python/docs/api/class-page#page-on-page-error]

The required completed-run failure conditions are 5xx and JavaScript errors. Report every 4xx and template marker as well, but do not silently make them additional status-only failure conditions. Browser-generated resource-error console messages should retain their HTTP association; do not suppress a real console.error merely because its text resembles a network failure. Prove the distinction with a 403-only fixture and separate console.error/uncaught-error fixtures. Setup failure, login failure, timeouts or a truncated crawl must never produce a success receipt. [VERIFIED: 08-CONTEXT.md:54-59,185-187]

Use recognizable rendered error-page evidence, such as a Django technical-error title/traceback structure, rather than a blanket search for template delimiters. Source panels deliberately render highlighted Django templates: `HtmlDjangoLexer()` and `"html": mark_safe(_highlight((app_dir / name).read_text(), lexer))`; the template contains `id="snippet-panels"`. Keep these known teaching regions distinct, but do not suppress a whole response because it contains one source panel. Report uncertain delimiter remnants as such. [VERIFIED: examples/bootstrap5/project/templatetags/example_tags.py:65-73,101-110; examples/bootstrap5/project/templates/project/snippet_panels.html:1-18]

### Pattern 4: Fresh installed-wheel README proof

Build a new artifact directory, run the existing checker over wheel **and** sdist, record artifact hashes, then create a fresh virtual environment/project outside the checkout. Install the exact absolute wheel path without editable mode. Clear inherited PYTHONPATH and DJANGO_SETTINGS_MODULE. Assert the module comes from that environment's site-packages and that module/distribution versions equal the release version. Existing Nox already checks installed origin with `("purelib", "platlib")`; reuse that principle. [VERIFIED: noxfile.py:8-18; scripts/check_dist.py:81-101] [CITED: https://docs.astral.sh/uv/pip/environments/] [CITED: https://docs.astral.sh/uv/pip/packages/]

Copy the **actual current** headline Python fence into the fresh application's views, preserving its relative model import and ViewSet declarations. Supply the documented surrounding project setup: Author model, migrations, ordinary permissions, Django middleware/context processors, crispy/table/core/object-detail apps, crispy configuration, and a real base template. Wire the actual URL declaration with the necessary local import. Run check/migrations and authenticated list/detail/create/update/delete GET smoke checks; source-snippet tests already define those expected page families. [VERIFIED: README.md:21-77,140-152; tests/test1/test_readme_snippet.py:13-25,37-65]

The existing README regression substitutes its fixture model and registry name and runs against the repository test project. It is valuable preservation coverage but cannot satisfy installed-wheel acceptance. The tutorial checkpoint suite separately clears environment leakage and builds independent projects; reuse its isolation ideas, not a new Markdown execution engine. [VERIFIED: tests/test1/test_readme_snippet.py:1-30; examples/bootstrap5/test_tutorial_checkpoints.py:1-5,98-118]

## Don't Hand-Roll

| Problem | Do not build | Use instead | Grounding |
|---|---|---|---|
| Version synchronization | Four manual replacements and a new release runner | Existing bump-my-version configuration | [VERIFIED: pyproject.toml:176-209] |
| Browser runtime coverage | HTTP-only requests presented as JS verification | Playwright sync API | [CITED: https://playwright.dev/python/docs/library] |
| Demo data/users | A second collection of ORM fixtures or superuser login | Existing migrate/seed and real login | [VERIFIED: examples/bootstrap5/project/management/commands/seed.py:13-21] |
| Theme setup | Core-owned copied crispy pins/install logic | Each theme's Nox suite with local-core override | [VERIFIED: .github/workflows/downstream.yml:68-87] |
| Distribution allowlists | A second archive validator | Existing check_dist and, where required, check_navigation_dist | [VERIFIED: noxfile.py:348-355] |
| Public-contract coverage | A new frozen API registry | Existing public API, stability, check-ID and experimental isolation tests | [VERIFIED: tests/test1/test_public_api_surface.py:94-153; tests/test1/test_stability_doc.py:233-264,733-735; tests/test1/test_experimental_app.py:79-94] |

## Runtime State Inventory

This is a test-selector/version refactor, not a data-schema migration. The inventory below separates known local state from deferred live-service actions; no remote state was audited during this research. [VERIFIED: 08-CONTEXT.md:38-97]

| Category | Items found / observation limit | Required action |
|---|---|---|
| Stored data | Example settings use `BASE_DIR / "db.sqlite3"`; seed resets account passwords and provisions data. [VERIFIED: examples/bootstrap5/project/settings.py:124-129; examples/bootstrap5/project/seeding.py:15-32] | Use disposable SQLite/media; no shared-database migration. |
| Live service config | Tag publishing, Render deploy and manual RTD/GitHub release are explicit launch steps. Actual remote state not inspected. [VERIFIED: 08-CONTEXT.md:77-97] | Verify after merge in the prescribed order; do not infer completion. |
| OS-registered state | No OS registration is part of the approved scope; the new server is a proposed owned subprocess. Existing host registrations were not exhaustively audited. [VERIFIED: 08-CONTEXT.md:54-59] | Do not create persistent services; prove child teardown. |
| Secrets/env vars | Publish uses `environment: pypi` and `id-token: write`; Render uses `RENDER_API_KEY` and `RENDER_SERVICE_ID`. Values were not accessed. [VERIFIED: .github/workflows/publish.yml:59-73; .github/workflows/demo.yml:33-43] | No key renaming/copying. Local crawl uses public fixture credentials only. |
| Build/install artifacts | Local import probe returned source-checkout core `0.30.0` with editable metadata. [VERIFIED: session importlib.metadata probe] | Rebuild release artifacts; use fresh installs for acceptance and record wheel hash. Never infer installed version from edited source alone. |

## Common Pitfalls

1. **Only searching for a prefixed heading.** Bare helper arguments in bulk/check-ID tests are real lookups. Audit all occurrences and preserve only the intentional label-mode synthetic use. [VERIFIED: tests/test1/test_bulk_docs.py:510-513,703-706,734-736; tests/test1/test_check_ids.py:305-310; tests/test1/test_label_mode_docs.py:409-417]
2. **Discarding mutated text.** A disk-only helper used inside the check-ID validator bypasses its negative controls. Pass its argument through. [VERIFIED: tests/test1/test_check_ids.py:525-546]
3. **Checking only the main HTTP response.** JS/subresource failures are separate; HTTP failures are not requestfailed events. [CITED: https://playwright.dev/python/docs/api/class-page#page-on-request-failed]
4. **Shared demo state or reused sessions.** Seeding resets passwords, and actor privileges differ. Own temporary storage and separate contexts. [VERIFIED: examples/bootstrap5/project/seeding.py:15-33,44-98]
5. **Calling broad pytest “all docs”.** The docs workflow separately runs `python -m unittest tests.docs_navigation` and `mkdocs build --strict`. Both are required. [VERIFIED: .github/workflows/docs.yml:18-20]
6. **Treating a green advisory canary job as passing compatibility.** The job has `continue-on-error: true`, with explicit test and provenance outcomes. Read both theme rows and both outcomes. [VERIFIED: .github/workflows/downstream.yml:20,129-148]
7. **Source-checkout imports masquerading as wheel proof.** The current interpreter is editable; require fresh site-packages provenance and wheel identity. [VERIFIED: session import probe; noxfile.py:8-18]
8. **Tagging before squash merge or assuming publishing creates the release.** Existing workflows have independent publication/deployment actions, while GitHub prerelease/RTD activation are separate obligations. [VERIFIED: 08-CONTEXT.md:49-53,77-82; .github/workflows/publish.yml:59-73]
9. **Copying old readiness assertions.** B1–B12 are historical findings from `6a0fe2a`, not evidence against current main. Preserve their meaning and attach current evidence. [VERIFIED: superpowers/notes/2026-12-02-release-readiness-1.0.0rc1.md:3,70-85]

## Code Examples

These are proposed patterns, not already implemented source. Literal changelog heading delimiters below are the approved `## ` / existing `### Maintenance` forms. [VERIFIED: 08-CONTEXT.md:40-48; CHANGELOG.md:7]

```python
import re

def first_release_body(text: str) -> str:
    headings = list(re.finditer(r"^## .*(?:\n|$)", text, re.MULTILINE))
    if not headings:
        raise ValueError("Changelog has no release heading")
    end = headings[1].start() if len(headings) > 1 else len(text)
    return text[headings[0].end():end]
```

Wrap this with the optional-input repository reader; use the supplied text when the caller provides it. Regression examples should include renamed headings, multiple releases, nested subheadings, no heading, no trailing newline, an empty first release and a mutation that removes a required entry. [VERIFIED: 08-CONTEXT.md:40-48; tests/test1/test_check_ids.py:525-546]

The following official-API pattern illustrates listener attachment, not the full crawler. It must be integrated with the URL/method policy and report classification above. [CITED: https://playwright.dev/python/docs/library] [CITED: https://playwright.dev/python/docs/api/class-page]

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as driver:
    browser = driver.chromium.launch()
    context = browser.new_context(service_workers="block")
    page = context.new_page()
    page.on("response", record_response)
    page.on("console", record_console)
    page.on("pageerror", record_javascript_exception)
    # Authenticate and traverse only after policy/listeners are installed.
    context.close()
    browser.close()
```

## Readiness Evidence and B1–B12 Map

The checklist below maps the original findings to current verification targets; **none is certified satisfied by this research**. Each row's description is grounded in the original B table, while the implementation pointers identify what execution should inspect. [VERIFIED: superpowers/notes/2026-12-02-release-readiness-1.0.0rc1.md:70-85]

| Finding | Required current evidence | Existing owner / target |
|---|---|---|
| B1 — wrong/missing public imports | Public export identities and every documented policy import resolve. | Public API/stability tests. [VERIFIED: tests/test1/test_public_api_surface.py:94-153; tests/test1/test_stability_doc.py:733-735] |
| B2 — ordered-down name decision | Accepted exported name and absence of obsolete alias; paired migration remains. | `OrderedDownViewPermissionRequired`; import and permission tests. [VERIFIED: tests/test1/test_public_api_surface.py:135-153] |
| B3 — documented names not classified | Three-way policy/export/consumer checks plus registry inventories pass; no reopened surface decisions. | `test_actual_public_exports_are_declared`, `test_actual_consumer_imports_match_policy`, policy import guard. [VERIFIED: tests/test1/test_stability_doc.py:233-264,733-735] |
| B4 — stability phase unfinished | Merged completion evidence for Phase 07 and 07.2, current stability guards and dependency-floor workflow evidence. Do not revive the old proposed helper name in the historical review. | Global requirements explicitly record completed STAB work; verify current CI/revisions at execution. [VERIFIED: .planning/REQUIREMENTS.md:11-13,296-301] |
| B5 — Sonar bugs/vulnerabilities | Read merged 06.59 disposition plus source-bound current quality result; if current findings remain, explicit resolution or maintainer waiver. Full pytest alone is not Sonar triage. | Historical cleanup is recorded as `**SonarQube cleanup** (#426)`. [VERIFIED: CHANGELOG.md:26-28; .planning/PROJECT.md:39] |
| B6 — prerelease tooling/changelog | Exact rc version in all four files; all old release body retained; no release tag on branch; build metadata confirms rc. | Existing bump configuration and this phase cut. [VERIFIED: pyproject.toml:176-209; CHANGELOG.md:3-30] |
| B7 — README configuration failed | Actual README declarations in fresh installed-wheel project, clean check and rendered CRUD pages. | Existing source snippet tests plus mandatory wheel smoke. [VERIFIED: tests/test1/test_readme_snippet.py:37-65; 08-CONTEXT.md:71-73] |
| B8 — missing docs navigation | Separate navigation unittest and strict build, including preserved showcase gallery. | Docs workflow's two commands. [VERIFIED: .github/workflows/docs.yml:18-20; tests/docs_navigation.py:59-70] |
| B9 — internal process prose | Current policy/migration documentation guards and bounded human read of user-facing sections. | Policy rejects process prose; release cannot infer this from historical counts. [VERIFIED: tests/test1/test_stability_doc.py:1214-1232; 08-CONTEXT.md:60-70] |
| B10 — migration guide order/TOC | Current guide's prerequisite/checklist order, anchors and executable migration checks. | Preserve merged 06.67 result and run current docs/guard selection. [VERIFIED: .planning/PROJECT.md:32; 08-CONTEXT.md:60-70] |
| B11 — Django support mismatch | Current metadata/matrix agreement and release-candidate CI receipts; declared Django 6.1 support was chosen, not an upper-bound cap. | `DJANGO_VERSIONS = ["4.2", "5.2", "6.0", "6.1"]`; classifier `"Framework :: Django :: 6.1"`. [VERIFIED: noxfile.py:3,21-26; pyproject.toml:14-24] |
| B12 — security policy stale | Current rc-period policy and all six app names; no final-policy rewrite. | `0.30.x`, `Latest 1.0.0 pre-release`, and the six named apps. [VERIFIED: SECURITY.md:5-13,28-31] |

For each row record status, command/inspection, exit/outcome, source SHA, log/link and any explicit waiver's author/reason/date. Waivers cannot be inferred from advisory CI settings or inherited deferred notes. [VERIFIED: 08-CONTEXT.md:60-70]

### Revision and canary provenance

Capture git HEAD, clean tracked-source status, interpreter/dependency versions, command/cwd/env and results before each gate. Keep candidate evidence separate from post-merge publication evidence. If fixes change source, update the candidate and rerun the gates needed to certify that candidate. An evidence-only summary commit can record an earlier tested source SHA; it must not pretend its own SHA was tested. The actual main merge commit still needs the required release verification before tagging; a squash merge creates a different commit identity. This is the evidence strategy required to honor the exact-main handoff. [VERIFIED: 08-CONTEXT.md:49-73,77-79]

For the canary, retain `CORE_SHA`, theme SHA, the exact `CRUD_VIEWS_SPEC`, fresh Nox environment and the session `tests-3.13(django='6.1')`. Its existing provenance script prints import location, module/distribution versions and direct_url.json, checks version agreement and site-packages origin, and asserts the direct URL names the selected local core checkout. Preserve those checks in local reproduction or collect equivalent hosted logs at the candidate SHA. A suite passing against PyPI core or another checkout is not this canary. [VERIFIED: .github/workflows/downstream.yml:25-30,56-87,99-124]

## Validation Architecture

Validation is enabled and security enforcement is enabled in the current planning configuration: `"nyquist_validation": true`, `"security_enforcement": true`, `"security_asvs_level": 1`. No broad readiness suite was run in research. [VERIFIED: .planning/config.json:20-24,48-49; session activity]

### Test Framework

| Property | Value |
|---|---|
| Framework | Existing pytest 9.2.0 / xdist 3.8.0; unittest for navigation. [VERIFIED: session package probes; tests/docs_navigation.py:1-4] |
| Core config | `[tool.pytest.ini_options]`, `addopts = "--strict-markers"`; Django is configured by the existing core conftest. [VERIFIED: pyproject.toml:148-149; tests/test1/conftest.py:51-67] |
| Example config | `DJANGO_SETTINGS_MODULE = project.settings`, `pythonpath = .`, `python_files = test_*.py *_test.py tests.py`. [VERIFIED: examples/bootstrap5/pytest.ini:1-5] |
| New quick checks | Proposed `tests/test1/test_changelog.py` and `tests/test1/test_crawl_example.py`, or equivalent small test-local modules; only boundary tests, not a CI example crawl. |
| Broad selection | Use `-n 4` or `-n auto`; record the actual selection and interpreter. [VERIFIED: CLAUDE.md:134-140] |

### Phase Requirements → Test Map

Commands below are proposed execution commands from repository root unless a cwd is given. New test-file names are planning proposals, not existing paths.

| Req | Behavior | Type | Command / evidence | Exists? |
|---|---|---|---|---|
| AC-01 | Parser handles arbitrary heading, nested sections, empty first section, mutated input | Unit | `.venv/bin/python -m pytest tests/test1/test_changelog.py -q` | Wave 0 |
| AC-01 | Preserve negative control and label-mode exception | Focused regression | `.venv/bin/python -m pytest tests/test1/test_check_ids.py tests/test1/test_label_mode_docs.py -n 2 -q`; then all 12 changed modules | Existing tests; helper migration pending |
| AC-01/02 | No named lookups; correct version/tag state | Inspection | `git grep -n Unreleased -- tests`; inspect each hit; compare four files and tag refs | Existing tools |
| AC-03 | Fresh wheel really runs README | Installed-package integration | `uv build --out-dir <fresh-dist>`; `.venv/bin/python scripts/check_dist.py <fresh-dist>`; fresh-project receipt | Existing build/checker; smoke preparation pending |
| AC-04 | Same-origin, path exclusions, depth, query dedup, methods and redirect hops | Unit + small local HTTP/browser fixture | `.venv/bin/python -m pytest tests/test1/test_crawl_example.py -q`; browser-dependent negative controls run manually with crawl tooling | Wave 0 |
| AC-04 | No 5xx or JS errors across seeded users | Manual browser integration | `<crawl-env>/bin/python scripts/crawl_example.py`; exact CLI finalized during implementation | Script pending; not a CI crawl |
| AC-05 | Full core/readiness | Full integration | Nox core session, or explicit core command below with matching provenance | Existing |
| AC-05 | Full examples including tutorial checkpoints | Full integration | Nox example session with multicore; checkpoint collection/results visible | Existing |
| AC-05 | Docs build and navigation | Docs regression | `.venv/bin/python -m unittest tests.docs_navigation`; `.venv/bin/mkdocs build --strict` | Existing |
| AC-05 | Public contract/import guards | Focused regression | Core tests listed below, with source SHA | Existing |
| AC-05 | Tabler/CoreUI suites and installed-core provenance | Downstream integration | Existing workflow or its exact local reproduction | Existing |
| AC-06/07/08 | Published artifacts/services/companions and announcement order | Maintainer/manual | Ordered checklist below; immutable URLs, versions, SHAs and timestamps | After merge only |

Quick parser/policy tests should target under 30 seconds; measure rather than assume this. The broad suites, tutorial integration, real browser crawl and downstream suites are intentionally longer release gates. Serial quick runs are acceptable because they are tiny and browser/server lifetime is the isolation subject. [VERIFIED: CLAUDE.md:134-140; 08-CONTEXT.md:60-73]

### Required execution command set

Prefer the existing Nox installed-distribution sessions, recording the selected supported Python/Django pair. Core sessions already run the complete suite twice with `CV_ACCESS_RECORD_REQUESTS` set to `"0"` and `"1"`, and use multiple workers; do not narrow them through inherited pytest options. Example sessions change cwd to `"./examples/bootstrap5"` but do not add workers, so pass `-- -n 4`. [VERIFIED: noxfile.py:21-59,317-345]

- Core: `.venv/bin/nox -s "tests-3.12(django='6.1')"` (or selected available supported pair).
- Examples: `.venv/bin/nox -s "examples-3.12(django='6.1')" -- -n 4`; confirm tutorial checkpoint tests are collected and pass.
- Existing import/guard selection: `.venv/bin/python -m pytest tests/test1/test_public_api_surface.py tests/test1/test_stability_doc.py tests/test1/test_check_ids.py tests/test1/test_experimental_app.py tests/test1/test_readme_snippet.py tests/test1/test_delete_migration_docs.py tests/test1/test_presentation_migration_docs.py -n 4 -q`.
- Docs: `.venv/bin/python -m unittest tests.docs_navigation` and `.venv/bin/mkdocs build --strict`.
- Lint: `.venv/bin/ruff check .` and `.venv/bin/ruff format --check .`.
- Artifacts: `uv build --out-dir <fresh-dist>` and `.venv/bin/python scripts/check_dist.py <fresh-dist>`.
- Manual browser crawl, fresh-wheel README receipt, and both canary rows complete the required set.

These commands are grounded in the existing sessions and approval; placeholders are proposed scratch directories. If invoking a checkout-backed pytest directly, explicitly verify the source import location and use the correct example cwd/config rather than claiming installed-package coverage. [VERIFIED: noxfile.py:8-59,317-355; .github/workflows/docs.yml:18-20; 08-CONTEXT.md:60-73]

Keep ordinary CI's matrix/floor/i18n checks intact and record applicable hosted results. Do not add a blanket requirement to rerun every historical phase's ad hoc suite; broaden only for a failure or a material uncovered B item. The publish workflow itself includes `nox -s i18n` before upload. [VERIFIED: .github/workflows/publish.yml:45-60; 08-CONTEXT.md:60-70]

### Sampling Rate and Wave 0 Gaps

- Per implementation task: quick changed-code regressions; per candidate release: all required gates; after material fixes: rerun affected gates and refresh the source-bound ledger.
- Wave 0: tiny parser cases; crawler boundary/error classification tests; disposable local HTTP fixture for redirect/method/depth/fatal-error behavior; isolated Playwright setup with an actual browser launch probe.
- Retain a clean manual crawl receipt and a deliberately failing local fixture receipt. No new CI crawl job and no generic framework.
- Existing full-suite infrastructure is already present; do not introduce a new test runner.

These recommendations implement the explicit manual-crawl, full-suite and maintainability constraints. [VERIFIED: 08-CONTEXT.md:35-36,54-73,120-123]

## Safe Post-Merge Launch Handoff

Prepare concrete receipts/checklists during core work, but leave these launch steps pending until their actual results exist. The phase is not complete at core PR merge. [VERIFIED: 08-CONTEXT.md:75-123]

1. Verify the merged main SHA includes the approved cut and release evidence. Re-run release verification on that exact commit before tagging; confirm clean source, version and absence of the release tag. If it differs from the branch candidate, do not transplant an “exact commit passed” assertion.
2. Tag that main merge commit `v1.0.0rc1` and push the tag. Record peeled tag SHA and tag timestamp. Monitor publish and demo workflows separately; install `django-crud-views==1.0.0rc1` from PyPI into another fresh environment with prereleases explicitly allowed. Keep this distinct from the earlier local-wheel check.
3. Activate RTD `v1.0.0rc1`, retaining README `/en/latest/` links; record the versioned URL/build. Create GitHub release `v1.0.0rc1` with prerelease flag, exact changelog section and migration link.
4. For Tabler/CoreUI, confirm helper follow-ups, local-core override and Tabler test fix have actually merged. Replace only the core dependency default while retaining the override. Verify theme release-floor checks, theme suites and demos using rc1; capture theme versions/SHAs/results. AdminLTE remains conditional.
5. Run Extensions against rc1. If unchanged and compatible, preserve its floor and record `"tested with 1.0.0rc1"`; changed code requires the approved floor/release treatment. Update the Extensions skill requirement. Record what actually changed and whether a patch release was needed.
6. Complete the skill repository's own flow and release `1.0.0-rc.1`; capture the plugin version and release evidence. No core automation should impersonate that repository's release process.
7. Announce only when all preceding receipts exist. Record the at-least-six-week date from the core tag; this is a minimum period, not an automatic final-release date.

Exact version strings and ordering above are copied from the approved handoff. [VERIFIED: 08-CONTEXT.md:77-97,112-116] The existing publish action uses trusted PyPI publishing and the demo deploy sends `commitId` from `GITHUB_SHA`; RTD/GitHub release steps remain separate. [VERIFIED: .github/workflows/publish.yml:59-73; .github/workflows/demo.yml:29-43]

## Environment Availability

| Dependency | Observed availability | Fallback / execution action |
|---|---|---|
| Python 3.12.3, uv 0.12.19 | Present | Use explicit interpreter paths; no bare python. [VERIFIED: session version probes] |
| Core development environment | Present, Django 6.1.2; editable core 0.30.0 | Refresh candidate installs and prove origin; fresh wheel proof is separate. [VERIFIED: session import probe] |
| Pytest, xdist, Ruff, MkDocs, Nox, bump-my-version | Present, versions in stack table | Reuse existing tools. [VERIFIED: session importlib.metadata probe] |
| Python Playwright | Missing from repository .venv | Install official tool in isolated crawl environment and test browser launch. [VERIFIED: session PackageNotFoundError probe] |
| Chromium cache | Two executables answered version probes, including Chromium 159.0.8154.6 | Cache presence is not proof of Python package/browser compatibility; run the paired launch check. [VERIFIED: session browser --version probes] |
| Node 24.21.0 / npm 11.19.0 / jsdom 31.0.0 | Present | Preserve lockfile-based setup; required by some example tests. [VERIFIED: session tool probes; package.json:16-23] |
| pip module | Missing in system and repository Python | uv pip installs into an explicitly selected environment; registry JSON supported research. [VERIFIED: session failed pip probes] |
| GitHub CLI | Present, 2.102.0 | Remote release rights and provider readiness were not audited. [VERIFIED: session gh --version] |
| PyPI/Render/RTD/theme/skill release state | Not observed here | Actual maintainer receipts required after merge, not a research blocker. [VERIFIED: 08-CONTEXT.md:75-116] |

No demonstrated missing tool has no reasonable setup path. Remote permissions, current companion merge status and eventual release readiness remain execution observations; do not invent guarantees from older summaries. [VERIFIED: session probes; 08-CONTEXT.md:32-34,75-97]

## Security Domain

Security enforcement is enabled. Use **ASVS 5.0.0** names below: the old template's V2 Authentication/V3 Sessions numbering is from a different edition. Chapter names were verified against the official version-tagged repository. This is an applicability map for the local tooling, not an ASVS certification claim. [VERIFIED: .planning/config.json:48-49] [CITED: https://github.com/OWASP/ASVS/tree/v5.0.0/5.0/en]

| ASVS 5 category | Applies | Standard control / phase scope |
|---|---|---|
| V2 Validation and Business Logic | Yes | Exact origin/path/method/depth and redirect validation; bounded traversal. |
| V3 Web Frontend Security | Yes | Observe real JS, keep passive assets, avoid action interactions. |
| V6 Authentication | Yes, existing login | Use Django authentication and existing seeded users. |
| V7 Session Management | Yes, fixture isolation | Separate ephemeral browser contexts per actor. |
| V8 Authorization | Yes, existing behavior | Do not elevate accounts; report expected denials and preserve queryset/permission paths. |
| V11 Cryptography | No new crypto | Reuse framework cookies/session/CSRF; do not create token schemes. |
| V13 Configuration | Yes | Isolated SQLite, loopback-only server, owned child cleanup, unchanged production settings. |
| V16 Security Logging and Error Handling | Yes | Report failed/incomplete runs and retain revision-bound receipts without secret values. |

Category names are official; applicability and controls are the recommended mapping from this phase's real Django/browser stack. [CITED: https://github.com/OWASP/ASVS/tree/v5.0.0/5.0/en] [VERIFIED: examples/bootstrap5/project/settings.py:90-98,124-129; 08-CONTEXT.md:54-59]

| Threat | STRIDE | Bounded mitigation |
|---|---|---|
| Crawler follows a redirect off origin or into admin/logout | Information disclosure / tampering | Validate each hop before following; local negative control proves rejected target is never requested. |
| Session from one user reused for another | Spoofing | Fresh context per account and explicit login success check. |
| Automatic form/request writes | Tampering | After login allow read methods only; no action clicks; isolated data and negative-control request log. |
| Endless pagination/redirects or orphan server | Denial of service | Depth/URL/hop/time bounds, report incomplete traversal, deterministic teardown. |
| Old source/wheel evidence represented as current | Repudiation | Record exact SHA, import origin, artifact hashes and canary provenance. |

Mitigations are planning recommendations implementing the locked non-destructive and evidence constraints, not new product behavior. [VERIFIED: 08-CONTEXT.md:54-73; .github/workflows/downstream.yml:99-124]

## State of the Art

| Prior state | Current verified state | Planning impact |
|---|---|---|
| Historical review reported prerelease serialization failure | Current config has rc parse/serialize and four replacements | Use the tool; do not rebuild version tooling. [VERIFIED: pyproject.toml:176-209] |
| Ad hoc browser review | Approved phase requires a retained manual script | Add bounded reproducible crawl, not a CI browser job. [VERIFIED: 08-CONTEXT.md:54-59] |
| Historical support mismatch | Current nox matrix and metadata include Django 6.1 | Verify existing supported matrix; do not introduce the old alternative upper cap. [VERIFIED: noxfile.py:3; pyproject.toml:14-24] |
| Historical security policy | Current rc policy covers 0.30.x and latest prerelease plus six apps | Verify it; defer final policy changes. [VERIFIED: SECURITY.md:5-13,28-31] |

## Assumptions Log

No product choices are being promoted from training memory to locked decisions. Proposed helper names, scratch directories, fixture organization and test-file names above are implementation recommendations. Unknown execution outcomes are explicitly not claimed. [VERIFIED: 08-CONTEXT.md:120-123]

No `[ASSUMED]` factual findings are promoted to decisions. Execution must supply actual receipts before marking acceptance complete; remote outcomes and the pending browser launch are open observations, not assumptions of success.

## Open Questions

1. **Actual release-readiness outcomes:** not measured in research. Execution runs the named gates, records B dispositions, and resolves any failures; no waiver is granted here. [VERIFIED: 08-CONTEXT.md:60-73]
2. **Companion status/AdminLTE inclusion:** the fixed handoff is conditional; verify companion merge/release evidence and preserve the maintainer's AdminLTE decision. This does not block preparing the core PR. [VERIFIED: 08-CONTEXT.md:83-97]
3. **Playwright metadata limitation — resolved for planning:** official identity is corroborated; the raw tool result reflects incomplete metadata. Use ordinary authorized isolated setup and a browser launch probe, without an additional human approval checkpoint. [VERIFIED: session package audit and orchestrator direction]

## Sources

### Primary repository sources

All cited source files were opened in this session, using line-numbered shell reads because this tool environment exposes no dedicated Read/Write tools. Claims about discrete in-repo values include verbatim literals near their citations. The approved context, corrected issue mirror, readiness review, wave launch/rc-period sections, README, metadata, Nox/workflows, seed/settings/login paths, relevant test callers and guard definitions are the source set referenced inline. [VERIFIED: session read operations]

### Official external sources — MEDIUM

- [Playwright Python library](https://playwright.dev/python/docs/library): standalone sync API and browser installation.
- [BrowserContext](https://playwright.dev/python/docs/api/class-browsercontext): per-user isolation and service-worker routing caveat.
- [Page](https://playwright.dev/python/docs/api/class-page), [Route](https://playwright.dev/python/docs/api/class-route), [Request](https://playwright.dev/python/docs/api/class-request), [APIRequestContext](https://playwright.dev/python/docs/api/class-apirequestcontext): diagnostics, redirect limits and browser-cookie integration.
- [Playwright on PyPI](https://pypi.org/project/playwright/1.65.3/): release and Microsoft source provenance.
- [bump-my-version CLI](https://callowayproject.github.io/bump-my-version/reference/cli/): explicit no-tag/dry-run/commit controls.
- [uv packaging](https://docs.astral.sh/uv/guides/package/), [environments](https://docs.astral.sh/uv/pip/environments/), [package installs](https://docs.astral.sh/uv/pip/packages/): isolated build/install flow.
- [ASVS 5.0.0 source](https://github.com/OWASP/ASVS/tree/v5.0.0/5.0/en): current chapter names.

The research-plan seam selected Context7 for library questions, but neither a Context7 tool nor ctx7 executable was available; official web sources were used. `classify-confidence --provider websearch --verified` returned `MEDIUM`; digests were cached using that returned tier. An exploratory webfetch classification returned LOW because that provider ID is not recognized by the classifier; it was not used to inflate findings. [VERIFIED: session research-plan/classify-confidence/cache outputs]

## Metadata

**Research source snapshot:** `100ee26471cb4778575e8c2bec6115c2e8cfbdcd` on main. Existing unrelated dirty state/untracked files were preserved. No broad suite, build, seed, server, tag, publication or git commit was executed by this research agent. [VERIFIED: session git status/rev-parse and tool activity]

**Confidence breakdown:** repository findings are directly source-grounded; external framework guidance is MEDIUM from the confidence seam; release/canary/browser success remains unclaimed until execution. No new public API or framework is recommended. [VERIFIED: session source reads and classifier output]

**Research date:** 2026-12-07.
**Recheck before execution:** package/tool versions, companion/main revisions and service state. Suggested research freshness: seven days for environment/remote facts; reread modified source regardless of age.

