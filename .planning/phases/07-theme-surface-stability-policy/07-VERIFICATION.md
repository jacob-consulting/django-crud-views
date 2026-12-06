---
phase: 07-theme-surface-stability-policy
verified: 2026-12-06T10:15:18Z
status: passed
score: 19/19 must-haves verified
covered_files: [
  ".github/workflows/tests.yml",
  ".planning/phases/06.4-conditional-and-formset-correctness-lifecycle/06.4-PUBLIC-SURFACE.md",
  ".planning/phases/06.5-remaining-presentation-contracts-and-decided-cleanup/06.5-PUBLIC-SURFACE.md",
  ".planning/phases/06.6-theme-adoption-seams-from-the-tabler-sync/06.6-PUBLIC-SURFACE.md",
  ".planning/phases/07-theme-surface-stability-policy/07-01-PLAN.md",
  ".planning/phases/07-theme-surface-stability-policy/07-01-SUMMARY.md",
  ".planning/phases/07-theme-surface-stability-policy/07-02-PLAN.md",
  ".planning/phases/07-theme-surface-stability-policy/07-02-SUMMARY.md",
  ".planning/phases/07-theme-surface-stability-policy/07-03-PLAN.md",
  ".planning/phases/07-theme-surface-stability-policy/07-03-SUMMARY.md",
  ".planning/phases/07-theme-surface-stability-policy/07-04-PLAN.md",
  ".planning/phases/07-theme-surface-stability-policy/07-04-SUMMARY.md",
  ".planning/phases/07-theme-surface-stability-policy/07-CI-FIX.md",
  ".planning/phases/07-theme-surface-stability-policy/07-CONTEXT.md",
  ".planning/phases/07-theme-surface-stability-policy/07-DOWNSTREAM-HANDOFF.md",
  ".planning/phases/07-theme-surface-stability-policy/07-REVIEW-DISPOSITION.md",
  ".planning/phases/07-theme-surface-stability-policy/07-REVIEW-FIX.md",
  ".planning/phases/07-theme-surface-stability-policy/07-REVIEW.md",
  ".planning/phases/07-theme-surface-stability-policy/07-SECURITY.md",
  ".planning/phases/07-theme-surface-stability-policy/07-UAT.md",
  ".planning/phases/07-theme-surface-stability-policy/07-UI-REVIEW.md",
  ".planning/phases/07-theme-surface-stability-policy/07-VALIDATION.md",
  ".planning/phases/07-theme-surface-stability-policy/07-coreui-icons.patch",
  ".planning/phases/07-theme-surface-stability-policy/07-downstream-evidence.json",
  ".planning/phases/07-theme-surface-stability-policy/07-tabler-icons.patch",
  ".planning/phases/07-theme-surface-stability-policy/deferred-items.md",
  "CHANGELOG.md",
  "docs/development/stability.md",
  "docs/reference/assets.md",
  "docs/reference/buttons.md",
  "docs/reference/icons.md",
  "docs/reference/javascript.md",
  "docs/reference/template_tags.md",
  "docs/reference/templates.md",
  "docs/reference/theme.md",
  "noxfile.py",
  "src/crud_views/lib/button_classes.py",
  "src/crud_views/lib/icons.py",
  "src/crud_views/lib/view/button_data.py",
  "src/crud_views/lib/views/card.py",
  "src/crud_views/lib/views/mixins.py",
  "src/crud_views/templates/crud_views/modal/shell.html",
  "src/crud_views/templates/crud_views/snippets/form_frame.html",
  "src/crud_views/templates/crud_views/table/bootstrap5.html",
  "src/crud_views/templates/crud_views/tags/alert.html",
  "src/crud_views/templates/crud_views/tags/breadcrumb.html",
  "src/crud_views/templates/crud_views/tags/card.html",
  "src/crud_views/templates/crud_views/tags/list_filter.html",
  "src/crud_views/templates/crud_views/tags/list_filter.inner.html",
  "src/crud_views/templates/crud_views/view_card.content.html",
  "src/crud_views/templatetags/crud_views.py",
  "src/crud_views/templatetags/crud_views_formsets.py",
  "src/crud_views_workflow/apps.py",
  "superpowers/notes/1.0.0rc1-issue-drafts/07.md",
  "tests/test1/test_base_template_docs.py",
  "tests/test1/test_icons_registry.py",
  "tests/test1/test_stability_doc.py",
  "tests/test1/test_template_tag_catalogue.py"
]
covered_digest: "v4:sha256:6764109c4cd0364796cca6b4289bf27d9058b24327db8b8bb73bfb92d3d2faf7"
behavior_unverified: 0
overrides_applied: 0
decision_coverage:
  honored: 8
  total: 8
  not_honored: []
re_verification:
  previous_status: passed
  previous_score: 19/19
  previous_verified: 2026-12-05T22:29:01Z
  scope: "Bounded CI correction at 08fd63f5323e26025b453c498d4042daad92ff98 and completed UAT reconciliation"
  gaps_closed: []
  gaps_remaining: []
  regressions: []
  corrections_verified:
    - "The missing-helper stock-rendering test and reference now allow the two observed crispy-forms dependency outcomes while preserving all supported-path assertions."
human_verification: []
---

# Phase 07: Theme-surface stability policy Verification Report

**Phase Goal:** Theme authors can see exactly which names they may rely on at 1.0.0, and a test stops any public theme name from shipping undocumented or being documented without existing.

**Verified:** 2026-12-06T10:15:18Z
**Source:** `08fd63f5323e26025b453c498d4042daad92ff98`, branch `gsd/phase-07`
**Status:** passed
**Re-verification:** Yes — bounded CI correction and completed human acceptance; the original goal-backward review ran on 2026-12-05 at `b681005c`.

All 19 must-haves remain verified. The two plan-authored human reviews passed and are recorded in [07-UAT.md](07-UAT.md), complete 2/2 on 2026-12-06. The maintainer-approved publication checkpoint is also satisfied. The bounded CI correction preserves the supported filter contract and leaves no new finding or human check. Hosted full-matrix validation must rerun on the corrective commit before merge; the focused evidence below is not represented as a green hosted matrix.

## Goal Achievement

### Narrow Re-verification — 2026-12-06

Scope: commit `08fd63f5` changes only `docs/reference/templates.md`, `tests/test1/test_base_template_docs.py` and the new [07-CI-FIX.md](07-CI-FIX.md) evidence record. All 56 previously fingerprinted inputs still exist. Comparing those inputs with the original verification source identifies exactly the template reference and its context test as changed; all other covered implementation/evidence inputs are unchanged. `git diff --exit-code f641496e HEAD -- src` passes.

The original assertion assumed missing explicit helpers always produce empty fields. The [failed hosted job](https://github.com/jacob-consulting/django-crud-views/actions/runs/47626770616/job/146009916437) and the independently read local RED log record the three no-helper cases failing. Local RED: **3 failed, 3 passed, 6 warnings in 2.05s**. This was an incorrect cross-version test/reference assumption, not a runtime change.

Independent inspection of the prepared dependency source confirms the two paths:

- crispy-forms **2.5**, `crispy_forms_tags.py:91`, resolves the explicit helper and propagates `VariableDoesNotExist`.
- crispy-forms **2.7**, `crispy_forms_tags.py:199–203`, catches that exception around `get_render` and returns the configured `string_if_invalid`.

The corrected test catches only `VariableDoesNotExist` from the unsupported no-helper stock render and asserts the exact helper-specific diagnostic substring. Its other branch still requires the GET wrapper with no fields. The supported stock/helper path and helper-free native override remain checked outside that try/except: actual field values, independent GET form, no nesting/CSRF, panel states and both template context probes. No broad catch, early return, skip or xfail was introduced. The reference keeps the compatible-helper requirement and describes the dependency-specific unsupported-input outcomes without changing the promised native override.

Fresh verifier commands used `PYTHONPATH="$PWD/src"`, a ten-second timeout, and the single named selection `tests/test1/test_base_template_docs.py::test_stable_filter_context_and_independent_get_form -q -p no:cacheprovider`:

| Prepared interpreter | Verified dependencies | Fresh result |
| --- | --- | --- |
| `/home/alex/projects/alex/django-crud-views/.nox/tests-3-12-django-4-2/bin/python` | Django 4.2.30 / crispy-forms 2.5 | **6 passed, 6 existing deprecation warnings in 1.56s** |
| `/home/alex/projects/alex/django-crud-views/.venv/bin/python` | Django 6.1.2 / crispy-forms 2.7 | **6 passed in 2.70s** |

Each named selection ran serially because it is tiny; no broad suite was repeated. Import-origin assertions in both interpreters resolve this exact worktree's `src/crud_views/__init__.py`.

The eight independently read executor logs cover the complete two affected test files with two workers and request recording off/on:

| Django / crispy-forms | Recorder off | Recorder on |
| --- | --- | --- |
| 4.2.30 / 2.5 | 394 passed, 6 warnings, 4.19s | 394 passed, 6 warnings, 4.04s |
| 5.2.20 / 2.7 | 394 passed, 4.96s | 394 passed, 4.78s |
| 6.0.11 / 2.7 | 394 passed, 5.30s | 394 passed, 5.23s |
| 6.1.2 / 2.7 | 394 passed, 6.12s | 394 passed, 6.07s |

Logs: `/tmp/cv-phase07-pr464-django*-recorder*.log`. The actual strict-docs log at `/tmp/cv-phase07-pr464-fix-docs.log` records a successful **1.56s** build. The correction record retains Ruff check/format success; the verifier's whitespace check passes. No package was installed and no runtime source or dependency floor changed.

Affected truths **2, 16, 18 and 19**, plus their template-reference/test wiring, remain VERIFIED. UAT resolves the former manual portions associated with truths **4 and 10**. Other truths retain the original evidence after the unchanged-input sanity check. No override or deferred gap is needed.

### Advisory (New Scope, Unevidenced)

None. No new-scope concern or unresolved regression was found.

### Observable Truths

The five roadmap success criteria are mandatory. The additional rows retain plan-specific detail; equivalent truths from 07-03 and 07-04 are merged into the corresponding roadmap row. References such as P01.3 identify the third truth in plan 07-01. Every plan truth is accounted for below. Unless explicitly updated by the narrow re-verification above, command results and external receipts in this table are evidence from the original 2026-12-05 verification, retained after confirming their inputs are unchanged.

| # | Truth and source | Status | Evidence |
| --- | --- | --- | --- |
| 1 | Policy tiers every specified category, including the data-prefix rule. The guard rejects an unlisted registry key, nonexistent listed key, untiered tag or missing stable template; `PENDING_PHASE_07` no longer exists. (Roadmap SC1) | ✓ VERIFIED | `docs/development/stability.md:28` defines the linked category table and `:86` prefix boundary. `test_stability_doc.py:1256` selects six real inventory families; `:1368` compares both set differences. Fresh named mutation tests passed for all six families, all three invalid-tier inputs and all nine missing stock files. The pending constant and its exemption are absent from the guard. |
| 2 | `templates.md` documents the context of each of the nine stable templates. (Roadmap SC2; P03.1) | ✓ VERIFIED | `docs/reference/templates.md:261` has the exact nine-name table and nine contract sections through Breadcrumb, with required/conditional inputs and explicit limits. Actual tag/view/template sources agree; `test_base_template_docs.py:167` checks the nine sections and its real-render tests exercise the entry points. The filter-helper limit at `templates.md:366–371` now accurately covers both observed dependency outcomes, with fresh six-case checks on each. |
| 3 | `get_icon_renderer` is public and tested. Tabler/CoreUI follow-up PR branches have no `_get_renderers` or `_icon_str` imports under src. (Roadmap SC3; P04.2) | ✓ VERIFIED | `src/crud_views/lib/icons.py:194`; fresh public-consumer test passed. Independent GitHub read-back matched Tabler `7cecbc7a7b367194f31018fc387abfb07d24227a` and CoreUI `1fb3ad4bee53c25b5ad012150d01e0e38767a8d7`. Both clean local checkouts use public lookup/parser calls; exact scans independently returned exit 1 with empty stdout/stderr. Their six recorded test logs were read and hash-checked. |
| 4 | `.planning/REQUIREMENTS.md` STAB-01..05 reflect the agreed wording/split. (Roadmap SC4; P04.1) | ✓ VERIFIED | Lines 295–300 match issue draft #446 and D-06: category references, four tiers, existing guard, one lookup plus public parser/companion evidence, floors in 07.2. At initial verification, exact comparison against phase base `9ca33b3e` proved unchanged STAB-06, every requirement checkbox and all STAB traceability rows. The maintainer subsequently passed the wording/ownership review in UAT item 2; later authorized completion tracking is separate from the requirement rewording. |
| 5 | `theme.md` links what a theme may rely on, the theme part of #89 is closed, and `mkdocs build --strict` passes. (Roadmap SC5; P04.3) | ✓ VERIFIED | `docs/reference/theme.md:18` links the actual policy anchor. Fresh strict build exited 0 in 1.59s. Independent GitHub read-back reports #89 CLOSED / COMPLETED at 2026-12-05T22:02:46Z; the published coverage body's hash equals the prepared receipt. |
| 6 | A theme can import the lookup and obtain the effective renderer without invoking it. (P01.1) | ✓ VERIFIED | The five-line function delegates to the existing resolver. The fresh registered semantic-icon consumer checks resolved prefix/name, exact callable identity and an empty renderer-call log. |
| 7 | The icon reference owns the exact stable icon-module declarations and participates in the existing three-way guard. (P01.2) | ✓ VERIFIED | `icons.md:16` declares exactly the approved eight names. `REFERENCE_SECTIONS` at guard line 35 feeds `collect_import_declarations` at 700, which is consumed by actual import/export/consumer checks. Those three named checks passed freshly. No stale inline `render_icon` recommendation remains. |
| 8 | Unknown/unusable renderers return None; registration/settings retain cache invalidation; resolve_icon preserves empty/raw/prefixed semantics. (P01.3) | ✓ VERIFIED | Resolver at `icons.py:165`, registration/reset at 123–149, parsing at 208. Tests at `test_icons_registry.py:136–235` check identity, failures, precedence, no validation, parsing and cache refresh. Fresh named settings and library-registration transition tests passed; the unchanged-source full-run log covers the remaining cases. |
| 9 | Added announces exactly the one public lookup, without a second runtime primitive or validation API. (P01.4) | ✓ VERIFIED | `CHANGELOG.md:805` Added entry describes lookup/None/no invocation. Phase-base diff in `src/` contains only the five-line public wrapper in `icons.py`; no rendering, template, CSS or JS runtime change. |
| 10 | Every approved Python registration/lookup and earlier handoff item has a category or explicit internal disposition, with canonical finite inventories. (P02.1) | ✓ VERIFIED | Four canonical Public theme API sections declare the approved owners/names; the real declaration/import checks pass. Independently read all three earlier PUBLIC-SURFACE files and their disposition tables. A source-line accounting check found 43 + 38 + 27 = 108 records, covering every narrative/data line with no duplicate coverage. Published policy links the retained contracts and distinguishes removed/internal/evidence-only items. The maintainer passed the explicit semantic-completeness review in UAT item 1. |
| 11 | Stable class/icon names are distinct from presentation defaults; provisional minor changes need changelog/migration guidance and patches preserve compatibility. (P02.2) | ✓ VERIFIED | `stability.md:23–54` states each boundary, including no minor rename/removal and explicit promotion. Registry mutation positive controls permit presentation-value and row-order changes; current defaults are not treated as a compatibility snapshot. |
| 12 | Core reserves data-cv-* with app-named third-party sub-prefixes; the eight specified undocumented attributes remain internal. (P02.3) | ✓ VERIFIED | `stability.md:86` lists exactly the eight D-04 attributes and `data-cv-typeahead-*` example; guard `:806` asserts the exact internal set. Experimental/provider-prefix distinctions remain explicit. |
| 13 | The existing guard preserves only the tutorial/settings-fixture exceptions and rejects missing, stale, malformed, duplicate or untiered entries. (P02.4) | ✓ VERIFIED | Guard `:42–55` retains one file-qualified tutorial exception and the exact marked settings-fixture aliases. Bounded owner/section parsing at `:658–733`, whole-row validation at `:1281–1365`, and mutation tests at `:864–926,1518–1669` enforce the contract. No new guard module or replacement registry exists. |
| 14 | All six CSS names and Bootstrap fallback behavior are stable; literal fallbacks are presentation. (P02.5) | ✓ VERIFIED | `theme.md:57` preserves the six exact token names and token → Bootstrap property → literal behavior; the theme-root requirement remains. `test_stability_doc.py:1678` checks names and classification without freezing literal CSS bytes. |
| 15 | Three initializers and cv.bootstrapAdapters are stable; legacy hooks/transport and individual asset paths provisional; object-detail bundle key stable; exact warnings internal. (P02.6) | ✓ VERIFIED | `javascript.md:7–62` and `assets.md:58` state D-08's exact boundaries, optional methods, retry limits and ordering requirements. This is classification of retained runtime behavior; existing runtime files are unchanged and the 584-test JS log is independently readable. |
| 16 | Existing stable events/data attributes, base/layout inheritance, navbar/bulk, supported limits, private producers and experimental app ownership/tier remain intact. (P02.7; P03.3) | ✓ VERIFIED | Category/earlier-rendering policy preserves explicit stable exceptions and private producers; the existing experimental policy remains separate. Template reference links existing base/navbar/bulk contracts. Protected docs/experimental and inherited-layout tests retain their original evidence; the only changed context test has the additional cross-version checks above. No relevant runtime path was edited. |
| 17 | An independent finite nine-name set is checked against reference rows and stock files, even when a loader override could mask absence. (P03.2) | ✓ VERIFIED | `STABLE_TEMPLATE_NAMES` at guard `:1402` is independent of documentation. `assert_stable_template_inventory` requires exact equality, substantive context cells and `is_file()`. Fresh named masked-file mutation passed for all nine names. |
| 18 | Real renders preserve alert escaping, card request/CSRF, breadcrumb isolation and native GET filter ownership. (P03.4) | ✓ VERIFIED | Actual producers at tag lines 465, 506, 612 and 696 use respectively isolated items, scoped caller context, flattened caller context and fresh RequestContext. The original alert restore/escaping, card processors/CSRF and breadcrumb tests retain their evidence. Current filter cases pass freshly on both exception-producing and empty-result dependencies, preserving supported DOM/context assertions. Breadcrumb tests assert absence of caller request/view and final-current/title-only behavior. |
| 19 | Preserved core contracts pass against this checkout; historical baselines and default-branch canaries are not substituted for follow-up acceptance. (P04.4) | ✓ VERIFIED | Current import-origin assertions resolve this worktree and `git diff --exit-code f641496e HEAD -- src` exits 0. The original full log remains historical regression evidence: 21,870 passed, 29 skipped, 6 warnings; JS 14 files / 584 passed. The changed context test now has eight two-worker file selections and two fresh named checks across both dependency behaviors. Companion receipts retain their original source-bound evidence. The corrective hosted matrix is still required; no fresh full-suite result is inferred. |

**Score:** 19/19 truths verified; 0 present-but-behavior-unverified; 0 overrides. Both deferred human reviews are passed in UAT; no human-verification item remains.

### Required Artifacts

The artifact query passed all 15 plan declarations, representing 12 unique paths. Existence was followed by source, content and wiring inspection.

| Artifact | Expected | Status | Details |
| --- | --- | --- | --- |
| `src/crud_views/lib/icons.py` | Public renderer lookup | ✓ VERIFIED | Substantive wrapper uses existing effective-library resolver/cache; imported by tests and both actual companion checks. |
| `docs/reference/icons.md` | Canonical eight-name API and recipe | ✓ VERIFIED | Owned declaration section plus public parser/lookup recipe and limits; collected by the existing guard. |
| `tests/test1/test_stability_doc.py` | Three-way and finite registry guards | ✓ VERIFIED | Actual imports/exports/consumers, six registry families, exact tags and nine files; discovered by pytest and Nox's normal `pytest tests` CI command. |
| `tests/test1/test_icons_registry.py` | Lookup/cache/consumer coverage | ✓ VERIFIED | Active identity, no-call, error, precedence, parser and state-transition assertions, with registry teardown. |
| `docs/development/stability.md` | Linked category policy | ✓ VERIFIED | Four approved categories, earlier contracts, prefix ownership, preserved existing/experimental boundaries. |
| `docs/reference/javascript.md` | Browser classifications | ✓ VERIFIED | Stable exact adapters/factory/initializers/events/core attributes versus provisional legacy transport and internal wording. |
| `07-VALIDATION.md` | Earlier handoff and execution evidence | ✓ VERIFIED | All 108 source records accounted for; actual logs and publication data independently cross-checked. Historical source-equality statements are corrected by its final review section. |
| `docs/reference/templates.md` | Nine context contracts | ✓ VERIFIED | Actual producer inputs, optionality and limits; source files exist and real-render tests exercise the entry points. |
| `tests/test1/test_base_template_docs.py` | Producer/render tests | ✓ VERIFIED | Stock and override renders use real tags/views; tests check values, escaping, isolation, request processors, tokens and form ownership. |
| `.planning/REQUIREMENTS.md` | Agreed STAB wording and owners | ✓ VERIFIED | The authorized wording diff and preservation assertions passed at initial verification; UAT item 2 subsequently accepted it. Later requirement completion tracking is orchestrator-owned. |
| `07-DOWNSTREAM-HANDOFF.md` | Concrete patches and publication bodies | ✓ VERIFIED | Two nonempty patches, exact bases/heads, commands and complete issue/PR bodies link to machine evidence. |
| `07-downstream-evidence.json` | Actual source/check/receipt identities | ✓ VERIFIED | Both published heads, clean checkouts, no-match scans, six hash-matching logs and actual issue disposition corroborate the record. |

Supporting changed artifacts `buttons.md`, `theme.md`, `assets.md`, `CHANGELOG.md` and both companion patches were also inspected. Reference pages remain in the existing documentation navigation. No runtime source other than the approved lookup changed.

### Key Link Verification

The generic key-link query recognized 3/11 connections. Its remaining “Target not referenced in source” results are literal-path misses: reverse test dependencies, relative Markdown links and a semantic requirement mapping. They are resolved by the following direct checks, not overrides.

| From | To | Via | Status | Details |
| --- | --- | --- | --- | --- |
| Icon implementation | Icon tests | Public registration → parsing → lookup | WIRED | Test imports the module/helper and invokes the full public path; fresh consumer/cache checks pass. |
| Icon reference | Stability guard | Explicit owner-qualified section | WIRED | `REFERENCE_SECTIONS` feeds the combined collector; all three real guard directions consume it. |
| Stability policy | Icon reference | Canonical category link | WIRED | `../reference/icons.md#public-theme-api`; strict build resolves it. |
| Stability guard | Button reference | Exact core/workflow/leaf/location tables | WIRED | `INVENTORY_TABLES`, `inventory_source`, `read_registry_inventory` and `live_inventory` feed actual set comparison. |
| Stability guard | Tag catalogue | Library/name/kind/tier rows | WIRED | Real `register.tags/register.filters` are compared; the independent approved-tier snapshot remains active. |
| Stability policy | Theme reference | Category links and reciprocal reliance link | WIRED | Both directions use real relative anchors; fresh strict build passes. |
| Base-template tests | Real tag module | Django template tag loading | WIRED | `{% load crud_views %}` invokes actual alert/card/filter/breadcrumb registrations; stock and locmem renders check the resulting values. |
| Stability guard | Template reference | Independent nine-name inventory | WIRED | Exact rows and direct stock paths checked; all nine override-masked negative cases pass. |
| Template reference | Stability policy | Filename/context tier link | WIRED | `../development/stability.md#theme-and-extension-api` plus provisional-other-leaf text. |
| Downstream handoff | Machine evidence | Relative link and identical source/receipt fields | WIRED | Local SHA/log checks and remote head/body read-back independently agree. |
| Requirements | Issue draft #446 | D-06 semantic mapping and 07.2 ownership | WIRED | Compared all five rewritten statements to the draft; unchanged STAB-06/checkbox/traceability assertions pass. |

### Data-Flow Trace (Level 4)

| Artifact | Value | Real source and path | Status |
| --- | --- | --- | --- |
| Public icon lookup | Renderer callable | Builtin/theme/project library definitions → `get_libraries` → `_resolve_renderer` → existing cache → requested prefix lookup. Fresh registration/settings tests alter the effective result. | ✓ FLOWING |
| Finite guard | Documented and live names | Actual reference file cells versus actual core constants, workflow AppConfig defaults and registered tag/filter dictionaries; neither side is intersected with the other before comparison. | ✓ FLOWING |
| Alert override/stock body | Alert fields and caller data | Real `cv_alert` arguments → `alert_data` → scoped context push → real stock/overridden template; previous context restored. | ✓ FLOWING |
| Card template | Object/view/request/user/token | Actual view/object/request → `cv_card` → fresh RequestContext and processors → render; unrelated caller key is absent. | ✓ FLOWING |
| Filter templates | Bound filter form and panel state | Real filter-enabled view/mixin → filterset/helper and request/session state → flattened caller context → panel/inner GET form. | ✓ FLOWING |
| Card-list template | Objects and pagination | Django generic ListView/queryset/context → current page `object_list` → real card tag and pagination. Tests exercise actual fixture-backed model queries, empty results and pagination. | ✓ FLOWING |
| Breadcrumb template | Resolved item entries | Actual Breadcrumb → `resolve_items()` → isolated inclusion-tag dictionary → stock final/current/title-only rendering. | ✓ FLOWING |
| Shell/form frame | Static container/blocks | Deliberately static IDs and inherited body; no dynamic data source is promised. | N/A |

Empty-result branches are supported behavior, not stubs. No wired artifact was found to terminate in a mock or hardcoded empty user-visible data source.

### Behavioral Spot-Checks — Initial Verification, 2026-12-05

Every pytest row below ran in its own process during the initial verification from the phase root with the prefix
`PYTHONPATH="$PWD/src" timeout 10 /home/alex/projects/alex/django-crud-views/.venv/bin/python -m pytest`
and suffix `-q -p no:cacheprovider`. Each command finished within ten seconds. These tiny named selections ran serially within their own process because worker startup would exceed test time; the reused broad suites used multiple workers.

| Behavior | Named test argument | Result | Status |
| --- | --- | --- | --- |
| Effective public lookup without rendering | `tests/test1/test_icons_registry.py::test_theme_consumer_resolves_registered_renderer_without_calling_it` | 1 passed, 0.11s | PASS |
| Icon registration/settings cache refresh | `tests/test1/test_icons_registry.py::test_renderer_lookup_refreshes_after_icon_registration_and_settings` | 1 passed, 0.11s | PASS |
| Library registration replaces cached result | `tests/test1/test_icons_registry.py::test_renderer_lookup_refreshes_after_library_registration` | 1 passed, 0.12s | PASS |
| Added code key and invented documented key reject in all families | `tests/test1/test_stability_doc.py::test_live_registry_inventories_reject_both_drift_directions` | 6 passed, 0.13s | PASS |
| Untiered/unknown-tier tags reject | `tests/test1/test_stability_doc.py::test_tag_catalogue_rejects_missing_or_unknown_tier` | 3 passed, 0.13s | PASS |
| Missing stock template rejects despite loader override | `tests/test1/test_stability_doc.py::test_stable_template_inventory_rejects_missing_stock_even_with_loader_override` | 9 passed, 0.19s | PASS |
| Alert caller context restored | `tests/test1/test_base_template_docs.py::test_stable_alert_tag_supplies_mapping_and_restores_caller_context` | 1 passed, 0.14s | PASS |
| Stock alert escapes hostile data and retains body context | `tests/test1/test_base_template_docs.py::test_stable_alert_stock_render_preserves_escaping_and_body_context` | 3 passed, 0.15s | PASS |
| Card receives processors/CSRF without unrelated caller keys | `tests/test1/test_base_template_docs.py::test_stable_card_tag_passes_request_processors_and_csrf_without_caller_keys` | 1 passed, 0.83s | PASS |
| Pinned/expanded/collapsed, helper/no-helper GET ownership | `tests/test1/test_base_template_docs.py::test_stable_filter_context_and_independent_get_form` | 6 passed, 2.76s | PASS |
| Actual public exports declared | `tests/test1/test_stability_doc.py::test_actual_public_exports_are_declared` | 1 passed, 0.27s | PASS |
| Actual consumer imports declared | `tests/test1/test_stability_doc.py::test_actual_consumer_imports_match_policy` | 1 passed, 0.28s | PASS |
| Every actual declaration imports | `tests/test1/test_stability_doc.py::test_actual_policy_imports_every_declared_name` | 1 passed, 0.13s | PASS |
| Agreed tag tiers retained | `tests/test1/test_template_tag_catalogue.py::test_catalogue_has_exact_approved_names_and_tiers` | 1 passed, 0.05s | PASS |

Initial named selection total: **36 passed**, no skips or warnings. Collection-only enumeration of these four requirement-linked test files found **483 tests**, with no disabled-test markers. The new cross-version filter checks are recorded in the narrow re-verification section.

Additional checks performed during initial verification:

- `PYTHONPATH="$PWD/src" timeout 10 /home/alex/projects/alex/django-crud-views/.venv/bin/python -m mkdocs build --strict --site-dir /tmp/cv-phase07-verifier-site`: exit 0, built in **1.59s**.
- Exact source-origin assertion: current worktree `src/crud_views/__init__.py`, Django **6.1.2**.
- All source narrative/table-data lines in the 06.4/06.5/06.6 handoffs are covered exactly once by the 43/38/27 recorded source ranges.
- Exact requirement preservation assertions passed against `9ca33b3e`; only STAB-01 through STAB-05 descriptions differ.
- Both companion `git grep -nE "_get_renderers|_icon_str" -- src` commands returned **1**, empty stdout/stderr, at clean tested heads.
- Six stored companion logs match both their committed text and SHA-256 digests. Both actual PR bodies and issue-comment body match their recorded approved hashes.

### Reused Regression Evidence

The original full core log at `/tmp/cv-phase07-plan04-evidence/core-pytest.log` records **21,870 passed, 29 skipped, 6 warnings in 708.36s** using four workers. Its then-current `src tests` equality check was valid at the initial verification. Current `src` still equals that tested source, but `test_base_template_docs.py` has the bounded CI correction, so whole-test-tree equality is no longer claimed.

The raw `/tmp/cv-phase07-regression-js.log` records **14 files / 584 tests passed in 10.19s** on unchanged JavaScript. These historical broad results are retained alongside the corrective evidence; they do not prove the latest hosted matrix passed. The hosted Django 4.2 failure, local RED reproduction and corrective cross-version checks are explicitly recorded in [07-CI-FIX.md](07-CI-FIX.md) and the narrow re-verification section.

Neither broad run was repeated by this verifier. The original 29 skips are not passing coverage; their individual reasons are not present in that summary. Its warnings concern unordered Campaign pagination and the test Book.from_db fetch_mode deprecation. The corrective Django 4.2 selection retains six native-form default-template deprecation warnings. No fresh browser, assistive-technology or installed-distribution matrix certification is claimed; the full hosted matrix must rerun on `08fd63f5`.

### Probe Execution

N/A — no conventional `scripts/*/tests/probe-*.sh` exists and no plan declares a shell probe/PASS-marker acceptance command.
The phase's import-origin, mutation, render and receipt checks were executed or independently checked as recorded above.
No server or service was started.

### Requirements Coverage

| Requirement | Source plan(s) | Description | Status | Evidence |
| --- | --- | --- | --- | --- |
| STAB-01 | 01, 02, 03, 04 | Category policy, exact reference inventories, no wildcard public declarations | SATISFIED; human review passed | Truths 1, 2, 7, 10, 12–17; source handoff accounting and linked inventories. |
| STAB-02 | 01, 02, 03, 04 | Stable/presentation/provisional/internal with retained minor/patch rule | SATISFIED | Truths 11–16; actual policy/reference text and unchanged tier snapshot. |
| STAB-03 | 01, 02, 03, 04 | Extend existing guard, all finite registries/tags/nine files, no pending exemption | SATISFIED | Truths 1, 7, 13, 17; fresh rejection and actual three-way checks. |
| STAB-04 | 01, 04 | One public lookup plus public parser and actual approved companion branches | SATISFIED | Truths 3, 6, 8, 9; live matching PR heads, scans and hash-checked package evidence. |
| STAB-06 | 02, 04 | Theme reliance link and theme portion of #89 closed | SATISFIED | Truth 5; fresh strict docs and live CLOSED/COMPLETED/comment receipt. |
| STAB-05 | 04 rewording only; delivery assigned to 07.2 | Dependency floors | OUT OF SCOPE for delivery | Current requirement and roadmap 07.2 explicitly own CI/floor delivery; no floor acceptance is inferred. |

No orphaned Phase 07 requirement was found. All five phase-owned IDs occur in plan frontmatter. Global checkboxes and tracking remain orchestrator-owned.

### Decision Coverage

All trackable CONTEXT.md decisions are honored by shipped artifacts.

The actual context contains **D-01 through D-08**; `check.decision-coverage-verify` returned honored **8**, total **8**, no unhonored decisions.
This advisory textual gate complements the direct source checks above. All four plans declare `prohibitions: []`; no backstop truth or prohibition is silently passed.

### Test Quality Audit

| Test file | Linked requirements | Active / skipped | Circular | Assertion strength | Verdict |
| --- | --- | --- | --- | --- | --- |
| `test_stability_doc.py` | STAB-01/02/03 | Active; no skip/xfail markers | No | Real imports and independent live/reference equality; malformed/missing/extra negative cases and unchanged positive controls | PASS |
| `test_icons_registry.py` | STAB-04 | Active; no skip/xfail markers | No | Callable identity, exact parser output, import count, no-call assertions and multi-step cache transitions | PASS |
| `test_base_template_docs.py` | STAB-01/02/03 | Active; no skip/xfail markers | No | Actual tag/view renders, DOM values, scoped caller data, CSRF token, query parameters and independent form ownership | PASS |
| `test_template_tag_catalogue.py` | STAB-02/03 | Active; no skip/xfail markers | No | Independent approved exact names/kinds/tiers; negative mutations | PASS |

**Disabled requirement tests:** 0. **Circular expected-output generators:** 0. **Insufficient assertions for the stated technical behavior:** 0.

Three `write_text` sites in the stability tests create isolated malformed-source/stock-root inputs.
They do not generate expected outputs from the system under test. Documentation inventories and approved snapshots are independent of live registries.
Fixtures provide ordinary renderer registrations, requests and model inputs that production callers provide; production code establishes cache resets and context ownership.
No specific undeclared precondition, incidental ordering or fixture-only dependency was identified.

A documentation-term test alone would prove only wording, so template correctness was checked against the real-render tests and actual producers as well.
Likewise, source presence alone was not used to certify cache invalidation or scoped-context restoration.

### Anti-Patterns Found

| File / scope | Pattern | Severity | Impact |
| --- | --- | --- | --- |
| Changed production/test/reference files | No unresolved TBD/FIXME/XXX debt marker or incomplete handler found | None | No blocker. |
| Icon module and recipe | Deliberate None/empty results for unavailable/suppressed icons | Info | Documented and tested failure/suppression behavior, not a stub. |
| Guard tests | Temporary files and empty mutation inputs | Info | Bounded adversarial test input, not disconnected product data. |
| Changelog and existing reference prose | “placeholder” / historic TODO mentions | Info | Historical descriptions and formatting terminology, not unfinished phase implementation. |
| Companion hosted CI | Existing jobs install older core main and cannot import the new helper | Warning — merge coordination | Source-bound local suites pass. Integrate core, then rerun ordinary companion CI before merging; no hosted green result is claimed. |

The deep review's WR-01 is closed: the unlisted inline Python helper recommendation is absent, while the exact eight-name public declaration and public recipes remain.
Security records 11/11 dispositions closed, corroborated for the changed lookup/guard/context/receipt paths.
UI review is appropriately not applicable: no shipped HTML/CSS/JavaScript changed.

The disconfirmation pass specifically checked for a circular registry oracle, an override masking a missing stock file, stale external heads/logs, an unchecked cache refresh, and undocumented private-helper advice.
Those initial checks found no remaining implementation gap. The subsequent CI correction was independently reviewed and tested as recorded above; its narrow missing-helper catch preserves every supported-path assertion. No new debt marker, skipped test or broad exception handler was found. Both former human-review items are now resolved.

### Human Verification Required

None. [07-UAT.md](07-UAT.md) records both explicit checks as **pass**, with total 2, passed 2, pending 0 and issues 0, updated on 2026-12-06T08:00:52.382Z. The bounded dependency-compatibility correction preserves the locked supported contract and introduces no new human gate.

### Completed Human Verification

Every plan-authored auto-task human-check is retained here with its actual resolution.

| Plan task | Original check | Disposition |
| --- | --- | --- |
| 07-02-03 | Review every earlier handoff row against the completed disposition table and published category/reference links; record omissions explicitly before acceptance. | PASSED — UAT item 1 accepts the 108 source dispositions and retained limits. |
| 07-04-01 | Compare only the STAB-01 through STAB-05 diff to issue #446/D-06; confirm unchanged STAB-06, phase ownership and acceptance checkboxes. | PASSED — UAT item 2 accepts the wording and preserved boundaries. |
| 07-04-02 | Review the two actual patches, their captured no-match scans and check logs, and the exact proposed issue #89 coverage body before requesting publication approval. | SATISFIED by the explicit maintainer approval of the concrete prepared checkpoint, followed by publication and independently matching head/body/issue receipts during initial verification. |

The separate blocking-human 07-04-03 action is also satisfied:
[Tabler PR #13](https://github.com/jacob-consulting/django-crud-views-tabler/pull/13),
[CoreUI PR #13](https://github.com/jacob-consulting/django-crud-views-coreui/pull/13), and
[issue #89 coverage/closure](https://github.com/jacob-consulting/django-crud-views/issues/89#issuecomment-7446272907).
No publication receipt was repeated or broadened during this narrow re-verification.

### Gaps Summary and Scope Boundaries

**Phase goal achieved; status: passed.** The bounded CI correction is verified and both deferred human checks have recorded passing resolutions.
There are **0 behavior-unverified truths**, **0 failed truths**, **0 blocker findings** and **0 pending human checks**. Normal hosted CI on the corrective head remains a merge prerequisite and is not represented as completed by this report.

The full roadmap was inspected for later-phase ownership. Check IDs remain in 07.1, dependency floors in 07.2 and tutorial work in 06.69.
These were never Phase 07 delivery gaps. No failed must-have was moved to a later phase to obtain this result.
The companion hosted-CI condition is an explicit core-first merge dependency in `deferred-items.md`, not a claim that the companion CI is passing or that a merge/release occurred.

No commit or global tracking edit was made by this verifier. Other agents' work was preserved.
The refreshed fingerprint is the exact CLI-produced covered-file list/digest, now including the CI correction record and completed UAT; planning-root control files are not included as evidence fingerprints.

---

_Verified: 2026-12-06T10:15:18Z_
_Verifier: gsd-verifier_
