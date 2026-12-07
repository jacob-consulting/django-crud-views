---
phase: 08-cut-1-0-0rc1-and-launch-it-with-the-themes-extensions-and-th
plan: "02"
subsystem: testing
tags: [playwright, chromium, release, crawl, tdd]
requires:
  - phase: "06.60–07.2"
    provides: Merged rc1 waves 1–3 and the established seeded example accounts
provides:
  - Disposable checkout-backed example server with child-observed core provenance
  - Four isolated browser actors and bounded read-only depth-three traversal
  - HTTP, JavaScript, template and network findings with explicit completion and exit semantics
  - Pure tests and real browser/lifecycle negative controls
affects: [08-03, release-readiness, rc2, final-release]
tech-stack:
  added: [Playwright 1.65.3 and Chromium 159.0.8154.6 in an isolated developer environment only]
  patterns:
    - Temporary Django settings, database, media and URL configuration owned by a context manager
    - Checked document redirects followed by fresh guarded navigation
    - Chromium event sources distinguish executed console calls from browser network diagnostics
key-files:
  created:
    - scripts/crawl_example.py
    - scripts/test_crawl_example_browser.py
    - tests/test1/test_crawl_example.py
  modified: []
key-decisions:
  - Keep the existing seeded example and normal login form; do not elevate users or reuse browser profiles.
  - Verify both the child-written receipt and a random loopback readiness response against the owned PID.
  - Preserve query strings and diagnostic findings, including permission denials and deliberate teaching text.
requirements-completed: [AC-04]
coverage:
  - id: D1
    description: Disposable seed/login/server lifecycle and checkout source identity
    requirement: AC-04
    verification:
      - kind: unit
        ref: tests/test1/test_crawl_example.py
        status: pass
      - kind: e2e
        ref: /tmp/cv-phase08-crawl/browser-controls-final.json
        status: pass
    human_judgment: false
  - id: D2
    description: Bounded actor traversal and browser diagnostics
    requirement: AC-04
    verification:
      - kind: e2e
        ref: /tmp/cv-phase08-crawl/example-before-commit.json
        status: pass
      - kind: e2e
        ref: /tmp/cv-phase08-crawl/charlie-final.json
        status: pass
      - kind: e2e
        ref: /tmp/cv-phase08-crawl/browser-controls-final.json
        status: pass
    human_judgment: false
  - id: D3
    description: Retained permission, template and network findings for maintainer review
    verification:
      - kind: other
        ref: /tmp/cv-phase08-crawl/diagnostic-review.json
        status: pass
    human_judgment: true
    rationale: Automated evidence and source review preserve the diagnostics; no maintainer acceptance or release waiver is inferred.
actuals:
  tokens: 13118
  tasks: 2
  commits: 4
plan_head_before: f4409f916300317c8381ac11b7c7df8c9e076bc2
plan_head_after: 315cb19dd407d89ff921e81537984ed500f27e84
duration: 52min
completed: 2026-12-07
status: complete
---

# Phase 08 Plan 02: Isolated manual example crawl Summary

**An owned seeded Django server and fresh Chromium contexts now support a read-only, depth-three release crawl with verified checkout provenance and real negative controls.**

## Performance

- Execution start recorded: 2026-12-07T16:38:31Z.
- Verification and close-out: 2026-12-07T17:29–17:31Z.
- Tasks: 2/2; three Python files plus this summary.
- Realized source/test diff: 52,472 characters / 4 = 13,118 estimated tokens.
- Measured source commits: `git rev-list --count f4409f916300317c8381ac11b7c7df8c9e076bc2..315cb19dd407d89ff921e81537984ed500f27e84` returned **4**. This separate summary commit is outside that measured range.
- The full manual browser run took approximately 39 minutes, from owned-server readiness at 16:47:17 through completion at 17:26:00 UTC. Preserving meaningful queries produced 3,389 visits. This is intentionally a manual gate; smaller `--user`/`--max-depth` selections provide faster diagnosis.

## Accomplishments

- `crawl_example.py` defers optional Playwright imports and Django setup until execution. Its temporary settings replace inherited `PYTHONPATH`, put this checkout's `src` first, and isolate SQLite/media. Migrate, seed, actor discovery and `runserver --noreload` use the same interpreter and controlled settings.
- The actual child writes its resolved core origin, module version, checkout SHA and PID. A random loopback readiness endpoint independently reports the serving PID, preventing an unrelated listener from satisfying readiness. All four fields must match before browser work begins.
- Each actor gets a new nonpersistent context with service workers blocked, normal form login and an observed matching navbar identity. No privileges or application settings files change.
- Exact HTTP origin, userinfo, decoded/normalized paths and method checks run before requests. The single normal login POST is the only allowed write. Document redirects are fetched with `max_redirects=0`, checked, and followed through a fresh guarded navigation. Loops, hop/page/time limits and setup/protocol failures produce incomplete exit 2.
- Breadth-first traversal preserves query strings, deduplicates fragments, visits depth three without expanding it, and records the final document URL. Ordinary confirmation pages are read without clicking their actions or submitting forms.
- HTTP 4xx/5xx, browser network errors, executed `console.error`/assert calls, uncaught JavaScript errors, technical template structures, uncertain remnants and teaching panels remain separately visible. A real console error cannot be suppressed by imitating a browser resource-error message.
- No runtime dependency, public API, application behavior, CI browser job or persistent service was added.

## Task Commits

1. **Task 1: Prove one isolated seeded login and rendered page end to end**
   - `72a5b42e` — `test(08-02): specify the initial crawl navigation boundary` (RED)
   - `a3a61bdb` — `feat(08-02): prove an isolated seeded browser crawl` (GREEN)
2. **Task 2: Expand to all actors and depth three with adversarial browser controls**
   - `5ae5b7f0` — `test(08-02): specify bounded breadth-first traversal` (RED)
   - `315cb19d` — `feat(08-02): crawl every actor with bounded browser diagnostics` (GREEN)

All commits used normal Ruff hooks; no tracked files were deleted. The summary is committed separately.

## Setup and Retained Artifacts

Working directory for every command:
`/home/alex/projects/workspaces/cv-phase-08/django-crud-views`.

```bash
uv venv /tmp/cv-phase08-crawl/venv --python .venv/bin/python
uv pip install --python /tmp/cv-phase08-crawl/venv/bin/python \
  '.[all,test,examples]' -r requirements/demo.txt playwright
/tmp/cv-phase08-crawl/venv/bin/python -m playwright install chromium
export CRAWL_PYTHON=/tmp/cv-phase08-crawl/venv/bin/python
```

The official Python Playwright identity was corroborated by the supplied research and the Microsoft/PyPI metadata. Context7/ctx7 were unavailable; official [Route.fetch documentation](https://playwright.dev/python/docs/api/class-route#route-fetch) and [CDPSession documentation](https://playwright.dev/python/docs/api/class-cdpsession) supplied the version-sensitive API guidance.

Observed environment: Python **3.12.3**, Django **6.1.4**, Playwright **1.65.3**, Chromium **159.0.8154.6**. A real launch probe passed. Paired Chromium executable:
`/home/alex/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome`.

The isolated environment also contains an installed core **0.30.0** at its own `site-packages/crud_views/__init__.py`; child receipts instead identify this worktree's `src/crud_views/__init__.py`. That installation supplies dependencies, not crawler provenance or fresh-wheel acceptance. Preserve the environment for 08-03; the post-cut source override must continue to win.

All receipts/logs are under **`/tmp/cv-phase08-crawl/`**:

| Artifact | Purpose |
|---|---|
| `venv/bin/python` | Reusable isolated crawl interpreter |
| `environment.json`, `installed.txt` | Observed versions, installed origin and dependency inventory |
| `tracer.json`, `tracer.log` | Initial real Alice/home proof |
| `tracer-committed.json`, `tracer-committed.log` | Required post-commit tracer feedback gate at `a3a61bdb` |
| `browser-controls-final.json`, `browser-controls-final.log` | Final 39 passing and expected-failing browser/lifecycle controls |
| `example-before-commit.json`, `example-before-commit.log` | Complete four-actor, default-depth/default-cap example run |
| `example-requests.log` | 57,422 request-only owned-server log entries; no headers, cookie values or credential bodies |
| `charlie-final.json`, `charlie-final.log` | Current committed script's full Charlie graph and permission diagnostics |
| `diagnostic-review.json`, `diagnostic-review.log` | Live reinspection of all 44 marker cases plus the three Developer denials |
| `checkout-storage.json` | Checkout database remained absent |

Temporary settings, databases, media and owned servers were removed. The isolated interpreter, browser installation and these receipts remain usable.

## Verification

```bash
PYTHONPATH=src .venv/bin/python -m pytest tests/test1/test_crawl_example.py -q
```

**50 passed in 0.26s**, no skips, after the final source commit. This tiny pure selection runs serially because worker startup exceeds its execution time. Its isolated import check proves no optional browser import, Django setup or server launch occurs at import time. The core interpreter is the existing Python 3.12.3/Django 6.1.2 environment; `PYTHONPATH=src` selects the pinned worktree.

```bash
.venv/bin/ruff check scripts/crawl_example.py scripts/test_crawl_example_browser.py tests/test1/test_crawl_example.py
.venv/bin/ruff format --check scripts/crawl_example.py scripts/test_crawl_example_browser.py tests/test1/test_crawl_example.py
git diff --check
"$CRAWL_PYTHON" scripts/test_crawl_example_browser.py --report /tmp/cv-phase08-crawl/browser-controls-final.json
```

Lint, format and whitespace checks passed. The manual fixture passed **39 controls** on the final implementation: clean/query/depth traversal, 403-only behavior, document and resource 5xx, a real console error imitating a 403 message, uncaught errors, external passive JavaScript execution, teaching/remnant/technical-template classification, checked relative redirects, direct/multi-hop/encoded forbidden redirects, meta/JavaScript document navigation, automatic writes, redirect loops/hop limits, page truncation, timeout, four isolated logins, failed login, ambient stale-core override, each child-provenance mismatch, launch failure, bind failure, interrupted login and owned-resource cleanup.

Fixture request logs prove forbidden targets and write methods were not sent. The negative CLI controls exercise `main()` itself and observe incomplete **exit 2**, including cleanup of real Django children and temporary storage. The browser contexts are closed on success and failure. The 403-only control returns **0**; 5xx, genuine console errors and uncaught errors return **1**.

The tracer's 27-case pure suite and real Alice/home command were rerun successfully after `a3a61bdb` and before expansion. That completed the automated tracer feedback gate.

## Complete Example Crawl

```bash
"$CRAWL_PYTHON" scripts/crawl_example.py \
  --report /tmp/cv-phase08-crawl/example-before-commit.json
```

**Exit 0; complete=true; all four actors complete; zero 5xx, executed console errors or uncaught JavaScript errors.**

| Actor | Visits | Depth 0 / 1 / 2 / 3 | HTTP 403 | Teaching source | Uncertain markers | Network diagnostics |
|---|---:|---|---:|---:|---:|---:|
| alice | 1,551 | 1 / 28 / 356 / 1,166 | 0 | 1,458 | 4 | 0 |
| bob | 1,339 | 1 / 28 / 324 / 986 | 0 | 1,246 | 4 | 0 |
| charlie | 55 | 1 / 24 / 15 / 15 | 20 | 29 | 0 | 21 |
| developer | 444 | 1 / 26 / 205 / 212 | 3 | 366 | 36 | 4 |
| **Total** | **3,389** | | **23** | **3,099** | **44** | **25** |

Child-observed identity: source SHA **`5ae5b7f028bdf1975bb1f519d4bf4e3ab6208f20`**, core version **0.30.0**, origin **`/home/alex/projects/workspaces/cv-phase-08/django-crud-views/src/crud_views/__init__.py`**, owned PID **3671865**. The process is gone and `/tmp/crud-crawl-fa4x5vdv` was removed. The request-only log contains exactly **four POSTs, all `/login/`**, and no PUT/PATCH/DELETE or other POST.

**Evidence boundary:** this long run began during task 2, before its final commit. Its raw receipt is preserved unchanged. During implementation, response findings were refined to finalize their document URL/redirect chain after navigation settles, because a response event can precede the browser's URL update. The earlier full receipt can therefore contain the previous document in an HTTP finding's `final_url`; its request `url`, status and actor remain the observed values. The final implementation's negative controls passed, and the post-commit Charlie run below verifies all 20 real HTTP findings have the correct final URL. `git diff 5ae5b7f0 315cb19d -- src examples` is empty: the application under test did not change. This is pre-cut tooling evidence, not the required rc1 release-source receipt.

```bash
"$CRAWL_PYTHON" scripts/crawl_example.py --user charlie --max-depth 3 \
  --report /tmp/cv-phase08-crawl/charlie-final.json
```

At **`315cb19dd407d89ff921e81537984ed500f27e84`**, this completed **55 visits**, **20 HTTP 403s**, 29 teaching findings and 22 network diagnostics, with **exit 0**, no fatal findings, correct HTTP final URLs and full cleanup. Network abort counts can vary as Chromium moves between linked full-image documents.

## Diagnostic Review

Every reported 403 and every non-teaching diagnostic was reviewed. A separate live run at `315cb19d` revisited **47 actor/page combinations**: all 44 uncertain-marker cases and the three Developer denials. Its excerpts and child provenance are retained in `diagnostic-review.json`.

**Charlie — 20 permission denials:**

`/library/author/`, `/card-view/author_card/`, `/nested/company/`, `/resources/s3file/`, `/formsets/questionnaire/`, `/queryset-conditional/service-request/`, `/conditional/registration/`, `/formsets-conditional/conference/`, `/custom-form/contact/`, `/bulk-selection/document/`, `/breadcrumbs/workspace/`, `/context-buttons/ticket/`, `/action-menus/chore/`, `/label-modes/gadget/`, `/messages/notice/compose/`, `/disabled-actions/lockable_ticket/`, `/workflow/campaign/`, `/polymorphic/vehicle/`, `/object-detail/product/`, `/experimental-navigation/questionnaire_answer/`.

**Developer — three permission denials:** `/queryset-conditional/service-request/` (that seed grants the models to Alice/Bob, and the bounded Developer grant list omits them), `/messages/notice/compose/` (requires Notice `add`), and `/formsets/checklist/1/update/` (requires `change`). These are recorded permission outcomes, not newly granted access or waived failures.

**44 uncertain markers:** two composer pages explicitly teach `{% cv_messages %}` and `{% cv_alert %}`; nine Ticket detail actor/page combinations teach the verbatim context-button tags; 33 Developer manage pages intentionally display configured template-code strings such as `{{ object }}` and translation tags. No rendered technical template-error structure was found. The crawler continues reporting these as uncertain markers outside `#snippet-panels`; its exclusion was not broadened to make the report quieter.

**25 network diagnostics:** 23 browser-generated messages accompany the visible 403s. Two `net::ERR_ABORTED` events concern linked PNG viewer URLs: Charlie's `/static/theming/tabler-order-detail.png` and Developer's `/static/theming/coreui-orders-overview.png`. Their observed server responses were 200. Both events remain in the receipt; no suppression or JavaScript-error reclassification was applied. This crawl does not certify screenshot appearance.

## TDD Gate Compliance

- **Tracer RED:** the same-origin acceptance assertion failed against a minimal deny-all interface scaffold: **1 failed, 7 passed**, exit 1. The target executed; there was no import, fixture, collection or syntax failure. Recorded RED commit: `72a5b42e`.
- **Traversal RED:** the existing one-page tracer returned only home where the planned breadth-first graph required six distinct pages through depth three: **1 failed**, exit 1. The target executed and failed its intended visited-URL assertion. Recorded RED commit: `5ae5b7f0`.
- Unchanged JUnit XML, console output and evidence JSON are retained in the self-ignored `.gsd/tdd-evidence/08-02/` directory. Both records include the real command/exit/result, pytest's suite timestamp, report mtime and semantic assessment. Both `gsd-tools.cjs check tdd-red-evidence ... --raw` checks returned **RED_EVIDENCE_OK / target_test_failed** before GREEN; subsequent metadata rechecks also passed.
- GREEN commits follow their RED commits; the final 50-case suite is green. No TDD violation or skipped test.

## Decisions and Deviations

Followed D-01/D-04 and the bounded plan. No scope or architecture deviation. The temporary readiness URL and finalized response metadata implement the required owned-process/provenance and diagnostic contracts; they introduce no persistent application surface.

No unresolved implementation defect, known stub, authentication gate or unrun planned automated command remains. No release-readiness item was waived. The finite target remains the existing example's ordinary links, not arbitrary websites, delayed interactions, form submission or all application states. Redirected passive assets and additional browser windows produce an incomplete result; the example's direct pinned assets run normally.

## Next Plan Readiness

08-02's tooling and pre-cut coverage are complete. **08-03 must repeat the default four-actor crawl after the version cut on the final release source**, using the preserved interpreter and a fresh report destination. It also owns full core/example/docs/lint/Vitest/downstream and fresh-wheel acceptance; none of those is claimed here. The `requirements-completed` entry records this plan's contribution to issue-local AC-04, not final release acceptance.

Shared STATE.md, ROADMAP.md, REQUIREMENTS.md and state.json remain owned by the orchestrator and were not modified by this executor. Their existing changes were preserved. The orchestrator can record completion after this summary commit.

## Self-Check: PASSED

All three created Python files and this summary exist. All four recorded task commits are ancestors of HEAD, independently confirmed by the evaluation-scope resolver. The required tests and real browser commands passed; the diagnostic review and cleanup assertions passed; the final whitespace check passed. Only the orchestrator's pre-existing shared planning edits remain outside this plan's commits.

## Review Correction — WR-01 (2026-12-07)

The independent review found that setup failures deleted their sole diagnostic log during otherwise-correct cleanup. The lifecycle now captures stderr separately, stops the owned child, and attaches only its last **4096 bytes** to a setup failure before removing temporary storage. Seed and server stdout go to `DEVNULL`; seed stdout prints demo passwords and is never copied into receipts. Actor discovery still captures its required JSON privately. Exceptions after readiness keep their existing reporting behavior.

Added three controls through the actual `main()` / `_example_server()` path for migration, seed and early-server failures. Each launches a real failing child that writes more than the diagnostic limit to stderr and a credential sentinel to stdout; unused provisioning steps are isolated. Before the fix, all three failed because the recognizable cause was missing, after exit 2 and cleanup had already been verified: **3 failed in 0.40s**. After the fix, the complete tiny crawler test module passed **53 tests in 0.39s**, serially because worker startup exceeds its runtime. The controls verify the retained cause, bounded tail, excluded old output and credential sentinel, matching file/stdout JSON, exit 2, reaped children and removed storage. RED/GREEN logs and JUnit are retained under `.gsd/tdd-evidence/08-02/review-wr01-{red,green}.{log,xml}`.

The existing isolated interpreter `/tmp/cv-phase08-crawl/venv/bin/python` also passed **9 real lifecycle/provenance controls** via `scripts.test_crawl_example_browser._lifecycle_controls` (imported with `PYTHONPATH=scripts`). They cover a fresh normal login despite an ambient stale core, all four provenance mismatches, launch failure, bind failure, interrupted login and cleanup. The bind-failure JSON now retains `Error: That port is already in use.` All eight owned server processes were reaped and their temporary storage removed. Evidence: `/tmp/cv-phase08-crawl/review-wr01-lifecycle.json` and `/tmp/cv-phase08-crawl/review-wr01-lifecycle.log`. This run used the working-tree fix with child source SHA `bb90fabd`; core/example source remained unchanged. Ruff checks and formatting checks passed for both changed Python files.

Correction scope is limited to `scripts/crawl_example.py`, `tests/test1/test_crawl_example.py` and this appended evidence. Existing Task labels, original metrics, browser harness, independent review status and shared planning state remain unchanged. The earlier full crawl was not repeated for this failure-reporting fix; the required final release-source crawl remains assigned to 08-03.
