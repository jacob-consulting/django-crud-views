# Cross-AI Plan Review — Phase 06.56 — Cycle 2 (plans at `ad971bfe`)

**Verdict:** R1–R16 are all closed at plan level; no HIGH remains. I found two new MEDIUM gaps (plans 02 and 04/06) and one LOW (plan 01); each needs only a small plan edit.

**Method:** the repository was available and I read source read-only at HEAD `ad971bfe` (`git grep`, `sed`, file reads). I ran no product tests, edited nothing and spawned no agents. `PHASE/` below stands for `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/`.

## R1–R16 closure

| ID | Sev | Status | Evidence / signoff |
|---|---|---|---|
| R1 | HIGH | **CLOSED** | `PHASE/06.56-02-PLAN.md:128` assigns all three files with a four-way count matrix (142/160/160/178); `PHASE/06.56-04-PLAN.md:156` owns the count prose. A fresh sweep for `crud_views.experimental`, `crud_views/experimental` and `CrudViewsConfig.crud_views_button_class_defaults` found no consumer without an owner. `tests/test1/test_coverage_config.py:24-27` needs no edit, only the planned source-list addition. Signoff: ownership is complete; the remaining weakness is verification breadth (N2). |
| R2 | HIGH | **CLOSED** | Every hit for `experimental_navigation.md` is assigned. `buttons.md:335`, `index.md:36`, `javascript.md:34`, `settings.md:22,35,47`, `theme.md:232` and `reference/.pages:27` go to 04.2 (`PHASE/06.56-04-PLAN.md:154-156`). `features.py:883` and `project/tests.py:705` go to 04.1. `migrating-1.0.md:15,36`, `CHANGELOG.md:748` and the draft go to 06.1; `stability.md:155` and `test_experimental_navigation_inventory.py:163` go to 06.3. The strict MkDocs build (`PHASE/06.56-06-PLAN.md:185`) backstops any miss. |
| R3 | MED | CLOSED | `PHASE/06.56-01-PLAN.md:251` enrolls `taskfile.yaml:6`, `settings_i18n.py:11-19` and `docs/development/i18n.md`, with a named enrollment test in the 01.2 command. |
| R4 | MED | CLOSED | `PHASE/06.56-04-PLAN.md:119` and `PHASE/06.56-07-PLAN.md:107` cover all four consumers of the slot (`navbar.html:4,6,9`). The existing example helpers already accept `active` (`examples/bootstrap5/project/tests.py:960-976`). |
| R5 | MED | CLOSED | Real smoke run at `PHASE/06.56-02-PLAN.md:179`; real all-case run at `PHASE/06.56-07-PLAN.md:123`. The smoke path has no three-link assertion (that sits in `actions`, `tests/browser/experimental-navigation.cjs:311-312`), so it is runnable at wave 2. |
| R6 | MED | CLOSED | `PHASE/06.56-06-PLAN.md:147` names the `View` entry, the three-label assertion and the line-exact resync (`examples/bootstrap5/test_i18n.py:372,417-422,473`). |
| R7 | MED | CLOSED | `PHASE/06.56-06-PLAN.md:115` targets the Unreleased entry; `CHANGELOG.md:736,748` sit between `## Unreleased` (line 3) and `## 0.30.0` (line 1119). |
| R8 | LOW | CLOSED | `PHASE/06.56-01-PLAN.md:218` (allowlist comment) and `PHASE/06.56-06-PLAN.md:117` (`CLAUDE.md`, `mkdocs.yml`). `AGENTS.md -> CLAUDE.md` is a symlink, confirmed. |
| R9 | MED | CLOSED | I recounted the union of Python files across all seven plans: 44, and each appears in both Ruff commands (`PHASE/06.56-07-PLAN.md:176,178`). |
| R10 | LOW | CLOSED | `PHASE/06.56-07-PLAN.md:148,180,183`; the base hash resolves to `376c3635…`. |
| R11 | HIGH | **CLOSED** | `PHASE/06.56-05-PLAN.md:103`. I traced the mechanism: `cv_get_action_label_mode` falls to `target_default` when no map names the key (`src/crud_views/lib/view/base.py:507-517`), and that value is the target's `cv_context_action_label_mode` (`base.py:675,879`). The example sets no context map (`examples/bootstrap5/project/settings.py:158-170`), so `"label"` on the Help classes wins over the icon floor. `test_help_presentation` is in the 05.1 selector (`:113`). |
| R12 | LOW | CLOSED | 01.1 `read_first` lists the tracked old sources; the destination is read after creation (`PHASE/06.56-01-PLAN.md:218`). |
| R13 | MED | CLOSED | `PHASE/06.56-02-PLAN.md:130` scans both roots and adds a mutation on the real root (`tests/test1/test_alerts.py:23,390-392`). |
| R14 | MED | CLOSED | `PHASE/06.56-03-PLAN.md:111` (13 files) and `PHASE/06.56-05-PLAN.md:105` (14 files); both selectors include `source`. |
| R15 | MED | CLOSED | `PHASE/06.56-03-PLAN.md:109` keeps `icon=""` (the fallback at `src/crud_views/lib/navbar.py:114-116` is thereby avoided). |
| R16 | MED | CLOSED | `PHASE/06.56-07-PLAN.md:109`; focus is restored only inside `adapter.onHidden` (`src/crud_views/static/crud_views/js/modal.js:106-116`). |

## 06.56-01

**Summary.** Atomic relocation plus an installed-wheel tracer; the i18n enrollment is now included. Executable.

**Strengths.**
- The move pairs are fully enumerated, and the example's runtime consumers move in the same transaction.
- The tracer isolates the install (`-I -S`, no `.pth`, origin assertions). That matters here because the donor nox environment carries a stale installed 0.30.0.
- The `_TOP_TEMPLATE` pairing is named explicitly.

**Concerns.**
- **LOW — N3.** *Required property:* a task that rewrites the example's runtime wiring checks at its own boundary that the example still starts.
  - *Evidence:* 01.1 edits six example files and says this keeps "example startup coherent immediately" (`PHASE/06.56-01-PLAN.md:216`). Its only verify is the installer script (`:225`), whose children use minimal settings, not `project.settings`. The example first runs in wave 2.
  - *Hint:* add a source-mode `manage.py check` for the example to 01.1.

**Suggestions.**
- INFO: `tests/test1/test_coverage_config.py:24-27` requires the coverage source list to equal the *sorted* `src/` packages. Insert `crud_views_experimental` between `crud_views` and `crud_views_guardian`; a wrong order would otherwise surface only at 07.2.
- INFO: the tracer is not wired into nox or CI (`noxfile.py:224-231`). That is fine as one-time AC1 evidence and not required by scope.

**Risk.** Low to medium, from mechanical breadth and reliance on an offline `uv build` cache.

## 06.56-02

**Summary.** The consumer migration is complete by ownership. The task-boundary verification is narrower than the migration.

**Strengths.**
- All R1 and R13 files are owned.
- The count matrix is correct (142 core + 18 workflow + 18 experimental).
- The real smoke run now happens at this boundary.

**Concerns.**
- **MEDIUM — N2.** *Required property:* each test module migrated in 02.1 is executed at that boundary, as R5 required for the browser server.
  - *Evidence:* 02.1 migrates 17 files, but its commands (`PHASE/06.56-02-PLAN.md:138-147`) run one test of `test_experimental_navigation.py`, five other core modules, one `-k` of theme adoption, the logging test and a `-k` subset of `navigation_demo/tests.py`.
  - Not executed until 07.2: `test_experimental_navigation_access.py`, `_checks.py`, `_costs.py`, `_identity.py`, `_preservation.py`, and the rest of `test_experimental_navigation.py`.
  - First run only by later plans: `_rendering.py` (partially, by 04.1's `-k`) and `examples/bootstrap5/project/tests.py` (by 04.1).
  - These contain string and path targets that pass import but fail at run time:
    - `tests/test1/test_experimental_navigation_identity.py:305` (string monkeypatch target)
    - `tests/test1/test_experimental_navigation_rendering.py:277,491` (static finder path, config owner)
    - `examples/bootstrap5/project/tests.py:851-852` (static URL)
    - `examples/bootstrap5/navigation_demo/tests.py:534,682-685,893` (outside the `-k` subset)
  - The action also says "Update example import assertions only" (`:126`), which reads as excluding these static and template path assertions that 01.1's move invalidates.
  - *Hint:* run the seven non-docs navigation modules in full and the whole example suite with `-n 6`. Both should be green at wave 2, because the four-section changes come later. Reword "only" to cover path assertions.

**Suggestions.** None beyond N2.

**Risk.** Medium until N2 is fixed; a late red at 07.2 would send fixes back across four waves.

## 06.56-03

**Summary.** Four owner sections and a scoped, access-filtered Preview on existing seams. Executable.

**Strengths.**
- `cv_property_display=[]` passes E240, since the check rejects only `None` (`src/crud_views/lib/check.py:79-81`).
- The full-page template includes `view.cv_content_template` (`src/crud_views/templates/crud_views/view_detail.html`), so the sibling shape works.
- NavBar selection needs no change (`src/crud_views/lib/navbar.py:118-119`).
- The source inventory is verified where it is produced.

**Concerns.** None actionable.

**Suggestions.**
- INFO: 03.1 implements the filtering, while the named `test_preview_*` cases are assigned to 03.2 (`PHASE/06.56-03-PLAN.md:138`), although 03.1 is `tdd="true"` and selects `-k preview`. Stating that 03.1 writes the readout tests first would remove the ambiguity.

**Risk.** Low.

## 06.56-04

**Summary.** Catalogue regroup, slot change and guide move, with R1, R2 and R4 folded in. One content gap remains (N1, shared with plan 06).

**Strengths.**
- The slot change is minimal.
- The example navbar is `navbar-dark bg-dark` (`examples/bootstrap5/project/templates/project/nav.html:3`), so `active` gives the chosen emphasis with no underline.
- All five reference backlinks and the exact tests are owned.

**Concerns.**
- **MEDIUM — N1 (plans 04 and 06).** *Required property:* the guide section that the demo links to describes the delivered example.
  - *Evidence:* `docs/reference/experimental_navigation.md:464-466` says "real detail/update/review routes" and `:472-473` says "permission-aware View/Edit/Review links".
  - 04.2 moves "the entire current guide" and updates imports, paths, links and activation (`PHASE/06.56-04-PLAN.md:154`), but not this prose. It also runs in wave 3, before Help exists.
  - Plan 06 lists the guide only as `read_first` (`PHASE/06.56-06-PLAN.md:107`); it is absent from `files_modified` (`:7-21`). 06.1 synchronizes only the superpowers draft (`:113`).
  - The DocRef anchor `questionnaire-answer-example` (`examples/bootstrap5/project/features.py:879-885`) lands on this section, so the AC2 demo-to-guide link would arrive at stale text.
  - *Hint:* add `docs/experimental/navigation.md` to 06.1 and rewrite that section for the four owner sections, context Edit and Help.

**Suggestions.**
- INFO: four-group assertions in `examples/bootstrap5/project/tests.py:887-890,984-990,1077` and the ordered inventory at `:757-770` are not named in 04.1, but its `-k` selects them, so they are caught at the boundary.

**Risk.** Low to medium.

## 06.56-05

**Summary.** Help as modal-capable ObjectDetail siblings, with explicit label presentation and full guard tests. Executable.

**Strengths.**
- The R11 mechanism is correct (see the closure table).
- `cv_modal_supported = True` on the mixin (`src/crud_views_object_detail/lib/mixins.py:24`).
- The modal template selection and `Vary` header come from stock dispatch (`src/crud_views/lib/view/base.py:326-338`).
- Help views inherit the Read family, so no `actions` entry is needed.

**Concerns.** None.

**Suggestions.** None.

**Risk.** Low.

## 06.56-06

**Summary.** Release and migration guidance, German reconciliation, and the exact inventory with a strict docs build. Executable apart from its share of N1.

**Strengths.**
- R6, R7 and R8 are concrete.
- Inventory mutations and archive negatives are retained.
- The strict build catches residual broken links and anchors.

**Concerns.**
- **MEDIUM — N1.** See plan 04; plan 06 is the natural owner, after 05.

**Suggestions.**
- INFO: the old path is itself unreleased (`CHANGELOG.md:736` is under Unreleased). Scope the new Breaking entry to adopters of unreleased main, so it reads consistently with the amended #423 entry.

**Risk.** Low.

## 06.56-07

**Summary.** Browser witnesses run at the producing task; terminal gates are complete and scoped. Executable.

**Strengths.**
- The real all-case run sits in 07.1.
- The hide and focus wait is event-driven.
- Both Ruff gates cover all 44 files.
- Whitespace checks are restricted to phase-owned paths.
- Limits are stated honestly.

**Concerns.** None actionable.

**Suggestions.** None. The commands depend on local `.nox/*` environments, which `task test` deletes (`taskfile.yaml:76-80`); that is an execution-environment note only.

**Risk.** Medium, inherent to a real-browser run; it is mitigated by the wave-2 smoke.

## Cross-plan notes

- The wave topology is sound. Plans 03 and 04 have disjoint writes, and each cross-plan test dependency I traced resolves in order.
- Intermediate red windows are documented and each has a closing task:
  - docs and inventory modules, waves 1–5;
  - example German line occurrences, waves 3–5.
- N2 is the only place where "documented red" hides checks that should be green.

## Overall execution readiness

**Ready to execute after two small plan edits.** Widen the 02.1 verification (N2), and give the guide's example section an owner in 06.1 (N1). N3 and the INFO items are optional.
