# Phase 08: Cut 1.0.0rc1 and launch it with themes, Extensions and skill - Pattern Map

**Mapped:** 2026-12-07
**Files classified:** 21 proposed new/modified implementation files
**Analogs found:** 21 / 21 (17 existing-file continuations; 4 role matches)

This map implements the bounded scope in 08-CONTEXT.md and 08-RESEARCH.md. Names of the two new test modules are proposals. Existing verification tools, workflows and isolated scratch-project files are reuse targets, not additional planned repository changes. No runtime API changes or new crawl CI job are needed.

## File Classification

Paths in the caller rows are relative to `tests/test1/`; their closest analog is the existing file itself, preserving all assertions while changing the release selector.

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|---|---|---|---|---|
| `tests/test1/changelog.py` | utility | file-I/O, transform | `tests/test1/test_check_ids.py` | role-match |
| `tests/test1/test_changelog.py` | test | transform | `tests/test1/test_check_ids.py` | role-match |
| `tests/test1/test_crawl_example.py` | test | request-response, event-driven | `examples/bootstrap5/test_tutorial_checkpoints.py` | role-match |
| `scripts/crawl_example.py` | utility | request-response, event-driven, batch | `scripts/generate_screenshots.py` | role-match |
| `test_access_trace_docs.py` | test | file-I/O, transform | same tracked file | exact |
| `test_ancestor_docs.py` | test | file-I/O, transform | same tracked file | exact |
| `test_bulk_docs.py` | test | file-I/O, transform | same tracked file | exact |
| `test_check_ids.py` | test | transform | same tracked file | exact |
| `test_delete_migration_docs.py` | test | file-I/O, transform | same tracked file | exact |
| `test_experimental_navigation_docs.py` | test | file-I/O, transform | same tracked file | exact |
| `test_link_access_docs.py` | test | file-I/O, transform | same tracked file | exact |
| `test_manage_command_docs.py` | test | file-I/O, transform | same tracked file | exact |
| `test_manage_docs.py` | test | file-I/O, transform | same tracked file | exact |
| `test_pagination_docs.py` | test | file-I/O, transform | same tracked file | exact |
| `test_presentation_migration_docs.py` | test | file-I/O, transform | same tracked file | exact |
| `test_theme_adoption_docs.py` | test | file-I/O, transform | same tracked file | exact |
| `CHANGELOG.md` | config (release documentation) | transform | same tracked file | exact |
| `pyproject.toml` | config | transform | same tracked file | exact |
| `src/crud_views/__init__.py` | config (version export) | transform | same tracked file; bump configuration | exact |
| `docs/index.md` | config (release documentation) | transform | same tracked file; bump configuration | exact |
| `README.md` | config (release documentation) | transform | same tracked file; bump configuration | exact |

## Pattern Assignments

### `tests/test1/changelog.py` and `tests/test1/test_changelog.py`

**Analog:** `tests/test1/test_check_ids.py` (imports lines 3–9; parser lines 299–302; supplied-text validator lines 305–310; mutation test lines 525–546).

Existing import/root convention:

```python
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
```

The helper needs only standard-library imports. Tests retain the separate pytest import. Existing `_section(text, heading, level=2)` demonstrates that nested sections are a text transform:

```python
def _section(text, heading, level=2):
    marker = "#" * level + " "
    match = re.search(rf"^{re.escape(marker + heading)}\n(.*?)(?=^#{{1,{level}}} |\Z)", text, re.M | re.S)
    return match[1] if match else ""
```

**Adaptation required:** this existing parser selects a named heading; do not copy that selection into the new helper. Implement the research contract `current_release_section(text: str | None = None) -> str`: read `ROOT / "CHANGELOG.md"` only for `text is None`; return the body of the first exact level-two heading (`^## `), ending before the next level-two heading. Preserve nested headings and entries; preserve an empty first section; raise a clear `ValueError` when none exists. Do not select by version name or search for a body containing an expected entry.

All migrated callers import exactly:

```python
from tests.test1.changelog import current_release_section
```

**Supplied-text negative control to preserve** (`test_check_ids.py`, lines 529–533,546):

```python
guide = (ROOT / "docs/migrating-1.0.md").read_text()
changelog = (ROOT / "CHANGELOG.md").read_text()
if mutation == "breaking":
    changelog = changelog.replace("**System check identifiers**", "**Unrelated change**")
# Other mutations retained unchanged.
assert _migration_problems(guide, changelog), f"Accepted broken migration: {mutation}"
```

Inside `_migration_problems(guide, changelog)`, use `_section(current_release_section(changelog), "Breaking", 3)`. Calling the helper without `changelog` here would reread unmutated disk content and invalidate this control.

**New helper tests:** arbitrary renamed first heading, second release excluded, nested subsections retained, empty first release, no release heading, no trailing newline, supplied mutated text, and default repository read. Use the existing parametrized mutation style rather than duplicated large fixture documents. No auth or Django database is needed for pure parser cases.

### Twelve existing changelog caller modules

**Analogs:** each existing tracked module, with the following concrete selection sites. Source scan currently finds 21 named lookups. Re-scan during execution rather than hard-coding that count as an allowlist.

| File under `tests/test1/` | Current lines | Pattern assignment |
|---|---|---|
| `test_access_trace_docs.py` | 328,484 | Replace outer split with `current_release_section()`; retain assertions. |
| `test_ancestor_docs.py` | 839,978 | Replace outer release `_section`; retain `### Breaking` selection where present. |
| `test_bulk_docs.py` | 512,705,735 | Replace bare-heading `section(..., "Unreleased")`; preserve subsequent `### Added` split. |
| `test_check_ids.py` | 308 | Use supplied text as described above; retain nested `Breaking` parser. |
| `test_delete_migration_docs.py` | 828 | Replace outer release `_section`. |
| `test_experimental_navigation_docs.py` | 609 | Replace outer release split. |
| `test_link_access_docs.py` | 150,248,278,443 | Replace outer release `_section`; preserve nested `### Breaking` parser. |
| `test_manage_command_docs.py` | 140 | Replace outer release split. |
| `test_manage_docs.py` | 166,180 | Replace outer release split. |
| `test_pagination_docs.py` | 168 | Replace outer release `_section`; preserve nested `### Breaking` parser. |
| `test_presentation_migration_docs.py` | 254 | Replace outer release split. |
| `test_theme_adoption_docs.py` | 240,551 | Replace outer release split. |

**Bare-heading analog** (`tests/test1/test_bulk_docs.py`, lines 99–100):

```python
def section(text, heading):
    return text.split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]
```

Replace its release call sites, not every use of `section`. Other guides still have named sections. Preserve assertions, expected migration links, and content checks in every file.

**Explicit preservation target:** `tests/test1/test_label_mode_docs.py`, lines 409–417, is not a named release lookup to migrate:

```python
top = re.search(r"^## .+\n", changelog, re.MULTILINE).group(0)
renamed = changelog.replace(top, "## Unreleased\n\n## 1.0.0\n", 1)
assert renamed != changelog
_card_release_contract(renamed)
```

Leave that synthetic heading mutation and its content-based contract intact. `git grep -n Unreleased -- tests` must be reviewed semantically; this deliberate exception remains.

### `scripts/crawl_example.py`

**Closest analog:** `scripts/generate_screenshots.py`, a tracked standalone Python Playwright utility. Reuse its shape, not its screenshot-specific interactions or checkout database use.

**Imports/configuration** (lines 18–30): standard-library argparse/subprocess/sys/time/urllib/Path, then `from playwright.sync_api import ... sync_playwright`; example root is `Path(__file__).resolve().parents[1] / "examples" / "bootstrap5"`.

**Existing callable signatures:** `parse_args() -> argparse.Namespace` (48), `wait_for_server(timeout: float = 30.0) -> None` (54), `manage(*args: str) -> list[str]` (65), `navigate(page: Page, path: str) -> None` (70), `main() -> None` (199).

**Management command and owned server pattern** (lines 65–67,201–205):

```python
def manage(*args: str) -> list[str]:
    """Command line for an examples-project management command."""
    return [sys.executable, "manage.py", *args]

subprocess.run(manage("migrate"), cwd=EXAMPLES_DIR, check=True, timeout=120)
subprocess.run(manage("seed"), cwd=EXAMPLES_DIR, check=True, timeout=120)
server = subprocess.Popen(manage("runserver", f"127.0.0.1:{PORT}", "--noreload"), cwd=EXAMPLES_DIR)
```

**Required adaptation:** run all three commands with the same isolated settings and disposable SQLite/media. Existing `examples/bootstrap5/project/settings.py:124–129` uses `BASE_DIR / "db.sqlite3"`; do not seed that database. Create temporary override settings importing `project.settings`, keep the example directory importable, and pass the override explicitly. Readiness must also check that the owned child remains alive and actually bound the selected loopback port.

**Login pattern** (`scripts/generate_screenshots.py`, lines 213–218):

```python
navigate(page, "/login/")
page.fill("input[name=username]", "alice")
page.fill("input[name=password]", "alice")
page.get_by_role("button", name="Log In", exact=True).click()
page.wait_for_load_state("networkidle")
expect(page.locator("nav").get_by_text("alice", exact=True)).to_be_visible()
```

Replace the fixed actor with each seeded actor and use a separate browser context for each. Existing `project.seeding.DEMO_USERS` (`examples/bootstrap5/project/seeding.py:7–12`) is alice/alice, bob/bob, charlie/charlie, developer/developer; all four are non-superusers. Importing Django models before settings setup is unsafe: consume the fixture contract after setup or through the configured example child. The registered `seed` command imports `ensure_demo_users, ensure_developer_read_access` from `project.seeding` (`management/commands/seed.py:6–20`) and runs feature seeds atomically. Reuse `manage.py seed`; do not duplicate grant logic.

**Error handling/teardown** (`scripts/generate_screenshots.py`, lines 228–234):

```python
finally:
    server.terminate()
    try:
        server.wait(timeout=10)
    except subprocess.TimeoutExpired:
        server.kill()
        server.wait(timeout=10)
```

Extend the ownership guarantee to browser contexts and temporary storage on exceptions. Do not terminate unrelated processes.

**New behavior with no exact existing analog:** depth-three FIFO link traversal and diagnostics. Use research's standalone sync API pattern: `sync_playwright()`, `driver.chromium.launch()`, `browser.new_context(service_workers="block")`, and page listeners for `response`, `console`, `pageerror`. Attach listeners and request guards before navigating. Follow anchors without clicking action widgets; allow only reads after login. Validate exact scheme/host/port, admin/logout exclusions and every redirect hop before requests are sent. Preserve query strings, discard fragments, keep per-actor visited sets, visit depth 3 but enqueue no depth 4, and bound redirects/pages/time. HTTP-only probing cannot prove JavaScript behavior.

Report all 4xx/5xx, JS console errors/uncaught errors and template-error markers with actor/URL/depth/status. A completed run fails on 5xx or JavaScript errors; a bare permission 403 is reported separately. Setup/login failures, timeouts and truncated traversal must never return a success receipt. Do not suppress real `console.error` messages as presumed HTTP noise. Deliberate teaching source panels containing `{%` are not themselves template errors; distinguish rendered technical error structure and uncertain remnants without suppressing a whole page.

Keep Playwright in developer tooling, outside shipped runtime dependencies; retain a manual command and no CI crawl job. CLI option names remain planner discretion.

### `tests/test1/test_crawl_example.py`

**Analog:** `examples/bootstrap5/test_tutorial_checkpoints.py`, lines 662–695 (parametrized unsafe-input rejection), 734–753 (failure/timeout controls). Use small concrete fixtures and observed requests rather than source-string assertions about the crawler implementation.

```python
@pytest.mark.parametrize(
    "path", ["/tmp/escape.py", "../escape.py", "library/../views.py", "project/settings.py", "other.py"]
)
def test_extraction_rejects_unsafe_or_unsupported_paths(path):
    documents = {"fixture.md": marked(path=path)}
    with pytest.raises(ValueError, match=r"fixture\.md.*part-1.*unsupported path"):
        extract_checkpoints(documents)
```

Copy the parametrized boundary-test structure, substituting crawler policy inputs. Import the crawler without starting Django/server/browser work; use `main` guard and defer optional Playwright imports if needed so pure tests can run in ordinary test environments. The existing script CLI convention `scripts/check_dist.py:81,104–105` supports a proposed crawler `main(argv: list[str]) -> int` and `sys.exit(main(sys.argv))`; choose one consistent convention rather than mixing implicit argparse and full argv.

Test exact-origin variants, excluded normalized paths, fragments/query preservation, depth boundary, read-method enforcement, per-user state, report-versus-fatal classification, and cleanup. A bounded local HTTP/browser fixture must prove external/admin/logout redirect targets and write endpoints were never requested. Include a 403-only fixture, 5xx, real console.error, uncaught JS exception, login failure, timeout/truncation, and a teaching source panel versus an actual template error. Browser-dependent controls run manually in the crawl environment; ordinary pure boundary tests need no new full CI browser crawl. Retain both clean and deliberately failing fixture receipts.

### Release content and four synchronized version files

**Analogs:** the existing files plus `pyproject.toml:176–209`. Preserve the existing version tool; no replacement release framework.

```toml
[tool.bumpversion]
current_version = "0.30.0"
parse = "(?P<major>\\d+)\\.(?P<minor>\\d+)\\.(?P<patch>\\d+)(?:(?P<pre_l>rc)(?P<pre_n>\\d+))?"
serialize = ["{major}.{minor}.{patch}{pre_l}{pre_n}", "{major}.{minor}.{patch}"]
commit = true
tag = true
tag_name = "v{new_version}"
```

Use the approved `bump-my-version bump --new-version 1.0.0rc1 --no-tag` in a clean phase worktree. Configured replacements already cover `pyproject.toml` (191–194), `src/crud_views/__init__.py` (196–199), `docs/index.md` (201–204), `README.md` (206–209). Keep Beta classifier and latest documentation links. Rename only the first real changelog heading to dated rc1; retain its complete body, especially `CHANGELOG.md:7–28` Maintenance/SonarQube entries. Do not prepend an empty Unreleased release.

## Shared Patterns

### Fresh installed-wheel README verification

**Sources:** `scripts/check_dist.py:81–101`, `tests/test1/test_readme_snippet.py:13–25,37–65`, `examples/bootstrap5/test_tutorial_checkpoints.py:109–132`, `noxfile.py:8–18`.

The distribution checker callable is `main(argv: list[str]) -> int`: argv includes program name plus exactly one directory. CLI: `<python> scripts/check_dist.py <fresh-dist>`. Both `*.tar.gz` and `*.whl` must exist; it uses separate `sdist_violations(path: Path) -> list[str]` and `wheel_violations(path: Path) -> list[str]`. Reuse it after `uv build --out-dir <fresh-dist>`.

Existing README fence selection (`test_readme_snippet.py:14–20`):

```python
text = README.read_text(encoding="utf-8")
heading = "## This is all you write\n"
assert text.count(heading) == 1, f"Missing or duplicated README heading: {heading.strip()}"
section = text.split(heading, 1)[1].split("\n## ", 1)[0]
fence = re.search(r"^```python\n(.*?)^```$", section, re.M | re.S)
assert fence is not None, f"Missing README Python fence under {heading.strip()}"
source = fence.group(1)
```

For fresh-wheel acceptance keep the actual `.models` import and `name="author"`; the existing test's fixture substitutions are specific to its source-tree regression. Build a project outside the checkout, install the exact absolute wheel path into a fresh environment, preserve README declarations in `app/views.py`, wire `app/urls.py` with the local ViewSet import, and supply prerequisites in `README.md:140–152`. Exercise authenticated list/detail/create/update/delete GET pages with ordinary permissions, system checks and migrations. Record wheel hash, installed version and origin.

**Environment isolation** (`test_tutorial_checkpoints.py:109–118`, callable `run_child(project, stage, *arguments)`):

```python
env = os.environ.copy()
env.pop("DJANGO_SETTINGS_MODULE", None)
env.pop("PYTHONPATH", None)
command = [sys.executable, *arguments]
```

Use the fresh environment's interpreter instead of the current script's `sys.executable` for this proof. Existing `noxfile.py:13–17` validates origin:

```python
origin = Path(crud_views.__file__).resolve()
paths = sysconfig.get_paths()
print(f"Installed crud_views: {origin}")
assert any(origin.is_relative_to(Path(paths[key]).resolve()) for key in ("purelib", "platlib")), origin
assert not origin.is_relative_to(Path("src").resolve()), origin
```

Also compare `crud_views.__version__` and `importlib.metadata.version("django-crud-views")` to rc1. Scratch setup may be recorded in phase evidence; this scope does not require another generic Markdown execution tool or permanent smoke framework.

### Required gates and evidence

**Sources:** `noxfile.py:21–59,317–355`, `.github/workflows/docs.yml:18–20`, `.github/workflows/downstream.yml:20,25–38,78–87,99–148`.

Existing Nox `tests(session, django)` runs core twice with `CV_ACCESS_RECORD_REQUESTS=0/1`, `PYTHONPATH=""`, and `-n auto`; `examples(session, django)` uses cwd `examples/bootstrap5` and accepts `-- -n 4`. Preserve these suite boundaries and include tutorial checkpoints. Record actual candidate SHA, interpreter, commands, cwd, exit status, logs and B1–B12 dispositions. Research and historical summaries provide no current passing result or waiver.

The docs gates are two separate commands, exactly as `.github/workflows/docs.yml` specifies:

```yaml
- run: python -m unittest tests.docs_navigation
- run: mkdocs build --strict
```

Broad pytest does not collect the navigation unittest. Also run Ruff check/format checks, current public/import guards identified in research, build/dist check, manual crawler and fresh-wheel README proof.

Downstream retains advisory `continue-on-error: true`; both Tabler/CoreUI suites and installed-core provenance must be inspected. Configured override is `CRUD_VIEWS_SPEC: ${{ github.workspace }}/core[workflow,polymorphic,guardian,ordered]`, with session `tests-3.13(django='6.1')`. Reuse theme-owned Nox setup and compare module/distribution versions, site-packages origin, direct_url.json, core/theme SHA and exact override. Advisory workflow success alone is not compatibility evidence.

### Publication boundary

**Sources:** `.github/workflows/publish.yml:3–6,59–73`, `.github/workflows/demo.yml:5–7,29–43`.

Existing `v*` tag triggers upload via trusted PyPI publishing and Render deployment using `GITHUB_SHA`. Preserve these tools. Tag only the main merge commit after required verification. RTD activation, GitHub prerelease, theme/Extensions/skill releases and announcement remain ordered maintainer receipts under CONTEXT D-07; no new core workflow substitutes for them. The rc period starts at the core tag. Core PR completion alone does not complete the launch.

## No Analog Found

| Capability | Role | Data Flow | Reason / fallback |
|---|---|---|---|
| Complete breadth-first crawler within `scripts/crawl_example.py` | utility | request-response, event-driven | Screenshot utility supplies process/browser/login patterns but has no general traversal, redirect policy or multi-actor reporting. Use the bounded official-API pattern in RESEARCH; do not copy screenshot action clicks. |
| Entire fresh-wheel README acceptance | test/manual evidence | file-I/O, request-response | README regression uses fixture adaptations; tutorial builds independent projects. Combine their extraction/isolation and existing installed-origin checks in a fresh external project. |

All 21 classified files have at least a role match; the gaps above identify behavior that must be designed explicitly rather than implying an exact crawler/smoke implementation already exists.

## Metadata

**Analog search scope:** tracked scripts, changelog-related tests under `tests/test1`, example bootstrap settings/seed/tutorial code, release metadata and workflows. Five principal analogs were selected: `test_check_ids.py`, `generate_screenshots.py`, `test_tutorial_checkpoints.py`, `test_readme_snippet.py`, `check_dist.py`; other cited files are existing callers/configuration contracts.

**Tracked-source gate:** cited analog/config paths were confirmed with `git ls-files -- <paths>`; caller modules with tracked `tests/test1/test_*docs.py` inventory. No runtime/install mirror is an analog.

**Project conventions:** read AGENTS.md/CLAUDE.md and project-skills-discovery reference; neither project `.codex/skills/` nor `.agents/skills/` exists. Double quotes, 120-character Python lines, maintainability constraint, multicore broad suites. No source changes, broad verification, branch switch, release action or commit performed.

**Pattern extraction date:** 2026-12-07. Only this PATTERNS.md is owned by the mapper. Dedicated filesystem Read/Write tools are unavailable; filesystem reads and the available patch-writing tool were used.
