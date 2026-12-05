# Phase 07: Theme-surface stability policy - Research

**Researched:** 2026-12-05
**Domain:** Django theme contracts, reference inventories, bounded documentation guards
**Confidence:** HIGH for the bounded repository implementation; external delivery evidence remains separate.
**Status:** Ready for planning — maintainer resolved both classification groups in CONTEXT.md D-07 and D-08 on 2026-12-05.

<user_constraints>
## User Constraints (from CONTEXT.md)

The following locked decisions and deferred ideas are copied verbatim from the approved context. The planning-details subsection records the available implementation discretion. [SOURCE: 07-CONTEXT.md, including approved D-07/D-08]

<!-- DATA_p7A6s3Fk_START -->
### Locked Decisions

### Authority and inherited constraints

- **D-01:** The maintainer selected **"Capture the settled handoff unchanged"** (reply `1`). Preserve all
  five decisions and all five acceptance criteria in
  [issue #446](https://github.com/jacob-consulting/django-crud-views/issues/446), recorded locally in
  `superpowers/notes/1.0.0rc1-issue-drafts/07.md`. The initial capture added no design decision or scope;
  during planning research, the maintainer approved the bounded inventory clarifications D-07 and D-08 below.
- The published issue, reviewed local draft and current roadmap govern detailed scope. The wave plan's
  **Review outcome** makes the reviewed drafts authoritative over its historical phase sections.
  In particular, add only `get_icon_renderer(prefix)`; the older `split_icon_value` proposal is superseded
  by reuse of the existing `resolve_icon(value)`.
- Apply the developer-maintainability rule: keep changes bounded, extend existing guards and registries,
  and preserve proven runtime behavior. Do not introduce a replacement API registry or redesign a registry.
- Reuse 06.66's app-developer classifications, provisional definition, canonical import contracts and tag
  catalogue. Preserve existing stable promises and the experimental navigation policy, app ownership,
  opt-in integration and finite inventory; inventory coverage does not promote experimental names to stable.
- Read the 06.4, 06.5 and 06.6 PUBLIC-SURFACE inventories. Every item receives a tier or is explicitly recorded
  as internal. Their historical evidence limitations are not new acceptance claims or permission to expose
  private implementation helpers. Apply current settled classifications and preserve their supported limits.

### Category tiers and reference inventories

- **D-02:** `docs/development/stability.md` explains tiers by category and links the concrete inventories.
  List names once in the reference pages, without wildcards. Preserve the existing app-developer policy
  and its guard while adding the theme/extension classifications.
- **Stable Python registration/lookups:** `register_button_classes`, `get_button_classes`, `register_icons`,
  `register_icon_library`, `get_icons`, `get_libraries`, `resolve_icon`, `register_assets`,
  `register_js_namespace`, `register_tooltip_placements`, `register_data_prefix`,
  `register_label_mode_defaults` and the new `get_icon_renderer`.
- Also classify the specified stable module surfaces: `crud_views.lib.icons` (`Icon`, `BOOTSTRAP_ICONS`
  and its named registration/lookup helpers), `crud_views.lib.assets` (`Asset`, `register_assets`),
  `crud_views.lib.vendor` (`vendor`, `VendorSpec`, `check_vendored`) and `crud_views.lib.pipeline.cv_sources`.
- All core and workflow class-key names and all icon-key names are stable. Minor releases may add keys
  but may not rename or remove them.
- **Presentation:** default class values and default icon glyphs may change in a minor release with a
  changelog note. Distinguish those values from stable key names.
- **Provisional:** contexts of all other leaf templates, apart from the stable contracts below and existing
  stable promises. Reuse 06.66's definition: minor releases may change provisional APIs with changelog and
  migration notes; patch releases preserve compatibility.
- **Internal:** `_REGISTRY` and `_get_default_button_classes`; theme tests use public `get_button_classes`.
  The eight internal data attributes are enumerated in D-04. Preserve earlier explicit internal boundaries.

### Stable templates and JavaScript contracts

- The following nine templates are stable by filename and documented context, in addition to the already
  listed navbar and bulk templates. Add missing context documentation to `docs/reference/templates.md`:
  - `crud_views/modal/shell.html`
  - `crud_views/snippets/form_frame.html`
  - `crud_views/table/bootstrap5.html`
  - `crud_views/tags/alert.html`
  - `crud_views/tags/card.html`
  - `crud_views/tags/list_filter.html`
  - `crud_views/tags/list_filter.inner.html`
  - `crud_views/view_card.content.html`
  - `crud_views/tags/breadcrumb.html`
- Stable JavaScript includes `cv.adapters.modal.show`, `hide`, `setSize`, `onHidden`;
  `cv.adapters.tooltip.init`, `hide`, `dispose`; `cv.adapters.tab.init`, `dispose`;
  `cv.adapters.collapse.toggle`; and `cv.adapters.alert.close`.
- Also stable: the JavaScript namespace and data-prefix registries; modal IDs `cv-modal`, `cv-modal-dialog`
  and `cv-modal-content`; the events documented in `docs/reference/javascript.md`, including
  `cv:formset:row-added`; and documented `data-cv-*` attributes.
- Preserve the base/layout contract settled in 06.66 and documented in 06.68, including inherited layouts.

### One public icon primitive and downstream handoff

- **D-03:** Add public `get_icon_renderer(prefix)`, equivalent to `_get_renderers().get(prefix)`.
  Test and document this existing lookup behavior rather than introducing a new renderer-validation API.
- Theme checks use public `resolve_icon(value)` in place of `_icon_str` plus manual prefix splitting.
  It already returns `(prefix, name)` for prefixed values and retains its existing handling of empty and
  raw-class values. No second public parsing helper is authorized.
- Tabler and CoreUI change their imports through follow-up PRs the maintainer opens or approves. Retain
  the acceptance requirement for those follow-up branches; core-only verification does not establish it.
- Add `get_icon_renderer` to the Added section of `CHANGELOG.md`.

### Data-attribute ownership

- **D-04:** Core reserves `data-cv-*`. Third-party apps may use an app-named sub-prefix such as
  `data-cv-typeahead-*`; state this rule in the stability policy.
- These eight undocumented attributes remain internal: `data-cv-access-results`, `data-cv-access-row`,
  `data-cv-access-trace`, `data-cv-guardian-policy`, `data-cv-trace-outcome`, `data-cv-trace-result`,
  `data-cv-trace-summary` and `data-cv-url`.

### Existing guard and requirement updates

- **D-05:** Extend 06.66's existing three-way guard in `tests/test1/test_stability_doc.py`; do not create a
  separate replacement guard. Preserve its existing policy/export/consumer-import checks and bounded
  exceptions owned by other phases.
- Compare reference tables and code registries in both directions for `DEFAULT_ICONS`,
  `DEFAULT_BUTTON_CLASSES` plus workflow keys, `LEAF_KEYS`, `LOCATIONS`, and registered template tags
  against `docs/reference/template_tags.md`. Keep the agreed tag tiers from 06.66.
- Verify that all nine stable template files exist. The guard must reject an unlisted registry key,
  a listed key that does not exist, an untiered tag and a missing stable template.
- Empty and delete `PENDING_PHASE_07`; the guard must pass without it. Preserve the distinct tutorial-owned
  canonical-import exception until 06.69 removes it, and the narrowly approved internal settings-fixture
  exceptions from 06.66. Do not expand exemptions to hide classification gaps.
- **D-06:** During execution, reword `.planning/REQUIREMENTS.md` as specified by #446:
  - STAB-01: stability.md tiers the theme surface by category; names are listed once in reference pages,
    with no wildcards.
  - STAB-02: stable, presentation, provisional and internal categories; reuse 06.66's provisional definition.
  - STAB-03: extend the existing guard as described above.
  - STAB-04: one new public primitive and the downstream import changes in D-03.
  - STAB-05: dependency floors are assigned to 07.2.
  - STAB-06: unchanged.

### Acceptance and wave coordination

- **AC-01:** The policy tiers every specified category, including the data-prefix rule. The guard rejects
  the four failure cases above and `PENDING_PHASE_07` no longer exists.
- **AC-02:** `templates.md` documents the context of each of the nine stable templates.
- **AC-03:** `get_icon_renderer` is public and tested. In the Tabler and CoreUI follow-up PR branches,
  `git grep -nE "_get_renderers|_icon_str" -- src` finds nothing.
- **AC-04:** STAB-01 through STAB-05 reflect the agreed wording and phase split.
- **AC-05:** `theme.md` links "what a theme may rely on", the theme part of #89 is closed, and
  `mkdocs build --strict` passes.
- This phase owns `stability.md` except 07.1's check-ID line and 07.2's floors section. Preserve all wave 3
  changelog additions when resolving conflicts. Tutorial work stays with 06.69.
- Preserve `tests/test1/test_bulk_docs.py`, `tests/test1/test_link_access_docs.py` and
  `tests/test1/test_experimental_navigation_inventory.py`, including the existing contracts they protect.
  Preserve 06.67's migration-guide anchors, heading/test contracts and checklist-first structure.
- If new translatable strings are introduced, run `task msg-make`, translate and run `task msg-comp`.
  Broad pytest verification uses multiple workers per the repository instructions.

### Approved research clarifications (2026-12-05)

- **D-07 — CSS tokens:** The six names `--cv-secondary-color`, `--cv-secondary-text-emphasis`,
  `--cv-body-bg`, `--cv-border-color`, `--cv-border-radius` and `--cv-tertiary-bg`, together with their
  documented Bootstrap fallback behavior, are **stable**. Literal fallback values are **presentation**.
  Preserve the documented token-to-Bootstrap-to-literal fallback behavior and theme-root ownership;
  this classification does not authorize changing rendering or redesigning the token mechanism.
- **D-08 — Earlier browser integration contracts:** `cv.initConditional(root=document)`,
  `cv.initFormsets(root=document)`, `cv.initObjectDetailTabs(root=document)` and
  `cv.bootstrapAdapters(ns)` are **stable** at their documented supported behavior and limits.
  Legacy formset DOM hooks and the fragment request/response protocol are **provisional**.
  The object-detail bundle key `crud_views_object_detail` is **stable**; individual asset paths,
  including `crud_views_object_detail/js/tabs.js`, are **provisional**. Exact diagnostic warning wording
  is **internal**, preserving the documented behavior. Provisional retains the approved minor-release
  changelog/migration and patch-compatibility rule. These clarifications do not downgrade the already
  stable documented events or `data-cv-*` attributes; the legacy DOM-hook classification covers the
  older `cv-data-*` and `cv-form-*` integration hooks outside those stable categories.
- The maintainer selected **"Adopt this classification"** (reply `1`) after research identified these
  gaps. The alternative to make all documented browser contracts stable was not selected.

### Planning details

Beyond D-07 and D-08, no additional product choices were delegated or selected. Exact reference-section placement, bounded parser
extensions, test organization and helper implementation remain research/planning details within the settled
contract. Historical registry counts in the issue are evidence at its recorded revision; inspect current
registries when implementing the guard. This context does not certify implementation, downstream delivery,
the documentation build or any test matrix.

### Deferred Ideas (OUT OF SCOPE)

No new ideas were introduced. Existing exclusions remain: check IDs in 07.1, dependency floors in 07.2,
tutorial work in 06.69, AdminLTE architecture, blocking downstream canaries (#434), registry redesign,
and the separately tracked opt-in URL helper. Downstream icon-import follow-up PRs remain part of the
issue's delivery/acceptance handoff and require the maintainer to open or approve them.

<!-- DATA_p7A6s3Fk_END -->
</user_constraints>

## Summary

Implement this as a small public lookup plus a documentation-and-guard extension. The current registries still contain 37 icon keys, 142 core class keys, 18 workflow class keys, 19 action-leaf fields and five locations; a live inspection found all those keys in the existing reference tables. The current core library registers 48 tags and one filter; the formset library adds one internal tag. These match the existing finite catalogue. [VERIFIED: src/crud_views/lib/icons.py:22-62; src/crud_views/lib/button_classes.py:22-181; src/crud_views_workflow/apps.py:11-30; src/crud_views/lib/view/button_data.py:19-45; tests/test1/test_template_tag_catalogue.py:14-88; local registry probe, 2026-12-05]

The main design task is keeping category policy separate from canonical reference inventories while retaining the existing import guard. Preserve the app-developer declaration parser and add a finite reader for the theme declarations in the reference pages; use their combined declarations for import/export/consumer checks. Extend the same test module with section-bounded registry comparisons, live tag comparisons, and direct stock-template existence checks. Do not treat prose mentions or example dictionaries as inventories. The existing declaration reader deliberately rejects malformed headers, duplicate names, orphan lists and missing package boundaries. [VERIFIED: tests/test1/test_stability_doc.py:643-710,889-1029]

Research identified two uncovered tier groups. The maintainer subsequently approved D-07/D-08: CSS token names and Bootstrap fallback behavior are stable, literal fallbacks are presentation; the three initializers and bootstrap adapter factory are stable; legacy formset DOM hooks and fragment transport are provisional; the object-detail bundle key is stable, asset paths provisional, exact diagnostic wording internal. Existing stable events/data-cv attributes retain their tiers. The research blockers are resolved. [SOURCE: 07-CONTEXT.md D-07/D-08; maintainer reply 1, 2026-12-05]

**Primary recommendation:** extend the existing guard and references, implement only the requested lookup, and apply the approved category rules to every earlier handoff item.

## Architectural Responsibility Map

Recommended ownership, derived from the approved scope and current producer/consumer boundaries. [SOURCE: 07-CONTEXT.md, including approved D-07/D-08]

| Capability | Primary tier | Secondary tier | Rationale |
|---|---|---|---|
| Compatibility tiers and exact inventories | Documentation | Test tooling | Published names and release promises are the product of this phase. |
| Registry-to-reference agreement | Test tooling | Python package declarations | Compare finite declarations without adding runtime bookkeeping. |
| Icon renderer lookup | Python package | Theme startup/checks | Reuse the current effective-library cache and resolver. |
| Template context production | Django server rendering | Theme templates | Document the actual context supplied by each entry point. |
| Adapters, events and DOM hooks | Browser | Server-rendered configuration | Freeze existing communication boundaries; do not move decisions into markup. |
| Downstream migration evidence | Theme repositories / maintainer | Core CI advisory canary | Evidence must identify the actual follow-up branches and tested core revision. |

## Project Constraints (from AGENTS.md)

The repository's AGENTS.md is a symlink to CLAUDE.md; the following actionable directives apply. [VERIFIED: local filesystem inspection, 2026-12-05; CLAUDE.md:16-92,135-152]

- Keep every decision understandable, traceable and maintainable by the developer. Prefer the smallest bounded change; preserve proven paths and avoid extra runtime state, abstractions or queries.
- Keep optional additions self-contained and opt-in; explicitly document unsupported cases.
- Refresh codebase maps on main before the phase worktree, once per parallel wave. Do not refresh maps inside this phase branch.
- If creating another phase worktree, use the GSD workspace convention, retain the phase number in the branch name, and reuse existing worktrees when possible. This research stays in the already-created phase worktree.
- Use the existing task commands for setup, test matrix, format/check, build and docs; Ruff formatting runs at commit.
- Run broad pytest verification with multiple workers. Bounded `-n 2` or `-n 4` is suitable while resources are shared. Do not interrupt a running verification merely to change its worker count.
- Follow fixtures named `cv_<model>`, `user_<model>_<permission>` and `client_user_<model>_<permission>`.
- Use `cv_` for CrudView class attributes and `wf_` for workflow transition methods.
- Preserve view keys `list`, `detail`, `create`, `update`, `delete`, `workflow`, `manage`; preserve permission mapping list/detail→view, create→add, update→change, delete→delete.
- Use 120-character lines and double quotes. Preserve hatchling and bump-my-version conventions.
- Before 1.0, any new `### Breaking` changelog entry also updates the migration guide.
- If this phase introduces translatable strings, run `task msg-make`, translate, then `task msg-comp`. [SOURCE: 07-CONTEXT.md, including approved D-07/D-08]

No project-local skill directories were present, and the configured researcher agent-skills query returned no skill instructions. Graph status reported no graph, so no semantic graph claims were used. Research ownership explicitly prohibits product edits, commits and GitHub messages. [VERIFIED: local discovery and GSD init/agent-skills/graphify probes, 2026-12-05; orchestrator task]

<phase_requirements>
## Phase Requirements

Current requirement text and required execution-time correction are distinguished below. [VERIFIED: .planning/REQUIREMENTS.md:295-300; superpowers/notes/1.0.0rc1-issue-drafts/07.md:65-71]

| ID | Current requirement / agreed correction | Research support |
|---|---|---|
| STAB-01 | Current: policy lists explicit theme names. Correct to category tiers with exact inventories once in reference pages, no wildcards. | Finite reference readers and proposed documentation locations below. |
| STAB-02 | Current: stable/provisional/internal. Add presentation and reuse the settled provisional definition. | Preserve existing stable/experimental policy and distinguish key names from default values. |
| STAB-03 | Current: documented/public-name bidirectional check. Correct to extending the existing three-way guard with the specified registries, tag tiers and nine files. | Existing parser boundaries, registry table spans and mutation cases below. |
| STAB-04 | Current obsolete helper proposal: `is_library_renderer(prefix, callable)`. Replace with `get_icon_renderer(prefix)`, existing `resolve_icon(value)`, and actual downstream follow-ups. | One-line lookup contract, current cache behavior and downstream evidence plan. |
| STAB-06 | `theme.md` cross-references “what a theme may rely on”; theme part of #89 closed. | Link/policy assertion plus strict docs; actual issue disposition is external evidence. |

STAB-05 is owned by 07.2. Phase 07 corrects its wording/ownership only; it must not select floors, change dependency constraints or claim floor acceptance. [VERIFIED: .planning/REQUIREMENTS.md:498; superpowers/notes/1.0.0rc1-issue-drafts/07.2.md:19-45]
</phase_requirements>

## Standard Stack

Reuse installed project tooling. This phase needs no new external package, dependency upgrade or package-install task. The versions below are the observed prepared environment, not newly selected floors or claims about latest releases. [VERIFIED: pyproject.toml:26-98; local interpreter metadata probe, 2026-12-05]

| Component | Observed version | Use |
|---|---|---|
| Python | 3.12.3 | Existing test interpreter |
| Django | 6.1.2 | Real template tags, loaders, settings and request contexts |
| pytest / pytest-xdist | 9.2.0 / 3.8.0 | Existing test suite, two-worker focused probes |
| django-tables2 | 3.0.1 | Existing table context; preserve upstream object semantics |
| django-crispy-forms / crispy-bootstrap5 | 2.7 / 2026.9 | Existing form rendering; no wrapper redesign |
| MkDocs | 1.6.1 | Strict documentation build |
| Python standard library | Interpreter-provided | Existing `ast`, `re`, `pathlib` parsing patterns |

**Installation:** none. **Package legitimacy audit:** not applicable because no package installation is proposed. Do not add a Markdown parser, schema framework, snapshot package or browser dependency for this policy work.

## Architecture Patterns

### System Architecture Diagram

Recommended guard flow, preserving the existing three independent directions and adding bounded reference comparisons. [VERIFIED: tests/test1/test_stability_doc.py:68-105,223-274,649-714]

~~~mermaid
flowchart TD
    P[Policy category and existing app declarations] --> D[Bounded declaration collection]
    R[Canonical theme reference inventories] --> D
    D --> I[Declared imports must resolve]
    E[Literal public exports] --> X[Every export must be declared]
    D --> X
    C[Docs README example imports] --> A[Canonical import validation]
    D --> A
    R --> S[Exact set comparisons]
    G[Core and workflow registries] --> S
    T[Live core and formset tag libraries] --> S
    R --> F[Required stock template files]
    S --> Q{Missing stale duplicate or untiered entry?}
    F --> Q
    Q -->|yes| Fail[Failure with source and missing or extra names]
    Q -->|no| Pass[Local contract checks pass]
    Pass --> H[Separate maintainer downstream and issue receipts]
~~~

### Component Responsibilities and Proposed File Changes

These are proposed edit locations, not additional APIs or mandated new files.

| File | Proposed change |
|---|---|
| `src/crud_views/lib/icons.py` | Add only the public lookup; preserve resolver/cache behavior. |
| `tests/test1/test_icons_registry.py` | Add lookup behavior tests using its existing isolated registries. |
| `tests/test1/test_stability_doc.py` | Collect reference declarations; extend registry/tag/template guards and mutation tests; remove the pending exemption and its old exemption test. |
| `docs/development/stability.md` | Explain category tiers, link exact references, preserve app/experimental policy; document internal boundaries and the reserved data-prefix rule. |
| `docs/reference/icons.md` | Canonical icon-module public names, new lookup semantics and usage; distinguish key names from glyph defaults. |
| `docs/reference/buttons.md` | Canonical button lookup names and registry boundaries; retain existing key/leaf/location tables. |
| `docs/reference/theme.md` | Canonical startup-registration declarations and policy link; preserve existing executable recipes. |
| `docs/reference/assets.md` | Canonical asset/vendor/pipeline declarations alongside their reference guidance; extend the issue's file list only as needed, without creating an unnecessary new reference page. |
| `docs/reference/templates.md` | Nine exact stable names with documented inputs/ownership and meaningful optionality; preserve existing base/layout recipes. |
| `docs/reference/javascript.md` | Link adapter/event/DOM inventories to their tier; name fixed core attributes separately from the configurable native-library prefix. |
| `docs/reference/template_tags.md` | Preserve approved tiers; only a bounded table-grammar adjustment if needed by live-registry comparison. |
| `tests/test1/test_base_template_docs.py` or a focused theme-context docs test | Add real producer/render checks for newly documented context promises without creating another stability guard. |
| `.planning/REQUIREMENTS.md`, `CHANGELOG.md` | Required STAB corrections and Added entry; preserve other wave additions. |

The pending set contains exactly fourteen module/name pairs and the only remaining canonical-import exception is tutorial-owned. The recipe exceptions are two exact module imports within one marked settings fixture. [VERIFIED: tests/test1/test_stability_doc.py:31-58; exact values quoted below]

<!-- DATA_W3h9R5nQ_START -->
~~~text
("crud_views.lib", "register_data_prefix")
("crud_views.lib", "register_js_namespace")
("crud_views.lib", "register_tooltip_placements")
("crud_views.lib.view.label_mode", "register_label_mode_defaults")
("crud_views.lib.icons", "Icon")
("crud_views.lib.icons", "BOOTSTRAP_ICONS")
("crud_views.lib.icons", "register_icon_library")
("crud_views.lib.icons", "register_icons")
("crud_views.lib.assets", "Asset")
("crud_views.lib.assets", "register_assets")
("crud_views.lib.vendor", "VendorSpec")
("crud_views.lib.vendor", "vendor")
("crud_views.lib.vendor", "check_vendored")
("crud_views.lib.pipeline", "cv_sources")

("examples/bootstrap5/library/views.py", "crud_views.lib.views.list", "ListViewFilterFormHelper"): "06.69"
("crud_views_object_detail.lib", "conf"): None
("crud_views_object_detail.templatetags", "crud_views_object_detail"): "tags"
~~~
<!-- DATA_W3h9R5nQ_END -->

### Pattern 1: Reference declarations join the existing guard

Keep the existing policy parser intact as far as practical. Add a finite, explicit map of reference pages/sections to package owners, parse declarations using the existing finite header/name grammar, and merge them with existing app declarations. Validate uniqueness across both sources and retain each declaration's real file/line in diagnostics. Do not follow arbitrary Markdown links or infer public names from arbitrary backticks. Use the same combined declarations for imports, exports and consumer-import checks. Existing names already promised in the policy must remain supported; if moving the button declarations to their canonical reference inventory, update the collector without changing their tier. [VERIFIED: tests/test1/test_stability_doc.py:19-29,73-105,223-274,649-710]

Current boundary strings are exactly `"## Public API"` and `"## Experimental navigation"`. The parser's required package headings and existing policy assertions must remain valid. New theme policy headings should stay outside the package declaration region or obey its explicit owner rules. Existing strings such as `"**Link access**"` are also test extraction boundaries. [VERIFIED: tests/test1/test_stability_doc.py:19-25,649-669; tests/test1/test_link_access_docs.py:346-367]

Remove all three production references to `PENDING_PHASE_07` and replace `test_pending_names_are_exact_module_name_pairs` with real declared-reference acceptance/rejection tests. Do not merely empty the set or leave a renamed exemption. [VERIFIED: tests/test1/test_stability_doc.py:31-46,223-239,468-479]

### Pattern 2: Bounded tables, exact bidirectional sets

| Registry | Canonical extraction scope | Current coverage and trap |
|---|---|---|
| `DEFAULT_ICONS` | Icons “Default table”; first cell only | 37/37. Multiple quoted names share a cell; values are glyphs, not keys. [VERIFIED: src/crud_views/lib/icons.py:22-62; docs/reference/icons.md:111-146; registry probe] |
| `DEFAULT_BUTTON_CLASSES` | Buttons primary default table plus Breadcrumb, ViewSet Navigation and Bulk selection tables | 142/142. Main table alone omits those dedicated sections. Avoid later repeated explanatory tables. [VERIFIED: src/crud_views/lib/button_classes.py:22-181; docs/reference/buttons.md:102-200,207-281; registry probe] |
| Workflow defaults | Buttons “Optional workflow defaults”; app-owned declaration | 18/18. Read `crud_views_button_class_defaults` from the workflow AppConfig, not the merged runtime registry. [VERIFIED: src/crud_views_workflow/apps.py:11-30; docs/reference/buttons.md:372-407; registry probe] |
| `LEAF_KEYS` | Buttons “The leaf contract”; first cell | 19/19. Separate form/bulk contracts do not expand this set. [VERIFIED: src/crud_views/lib/view/button_data.py:23-69; docs/reference/buttons.md:698-757; registry probe] |
| `LOCATIONS` | Buttons class-table grammar's Action variants and Form kinds location cells | Exact values `"context", "list", "card", "form", "bulk"`; generic action rendering does not thereby accept bulk. [VERIFIED: src/crud_views/lib/view/button_data.py:19; docs/reference/buttons.md:59-60,700-703] |
| Tags and filters | Core and formset catalogue rows, with explicit kind and tier | Compare live registrations against all rows, preserving 34 stable tags, 14 provisional tags, one stable filter and one internal tag. [VERIFIED: tests/test1/test_template_tag_catalogue.py:14-88; docs/reference/template_tags.md:3-14; registry probe] |

The nineteen exact leaf keys are quoted here so the finite value claim is checkable. [VERIFIED: src/crud_views/lib/view/button_data.py:23-45]

<!-- DATA_m8D4b7Jz_START -->
~~~text
"cv_location", "cv_disabled", "cv_disabled_reason", "cv_tag", "cv_href",
"cv_submit_target", "cv_modal", "cv_modal_size", "cv_active", "cv_key",
"cv_label", "cv_short_label", "cv_label_mode", "cv_title", "cv_icon",
"cv_variant", "cv_flex", "cv_icon_class", "cv_icon_inline"
~~~
<!-- DATA_m8D4b7Jz_END -->

Require a unique section/table, nonempty rows, allowed cell grammar, duplicate rejection and explicit missing/extra diagnostics. Compare sets without filtering documented names through the registry: intersecting first would hide stale documentation. Prove missing and invented keys for each registry family. For tags additionally prove missing/unknown tiers cannot disappear from the parser. Keep the existing catalogue acceptance snapshot as the authority for tiers, and add ongoing live comparison in the existing stability test.

The test project enables the experimental app as well as workflow. A merged `get_button_classes()` inventory therefore includes experimental slots and can include theme/project overrides. For core/workflow coverage compare their declarations directly; public theme examples still use `get_button_classes()`. The existing experimental guard continues to own its finite eighteen-slot inventory. [VERIFIED: tests/test1/conftest.py:59-80; src/crud_views/lib/button_classes.py:201-258; tests/test1/test_theme_adoption_docs.py:33-53]

### Pattern 3: Document the nine actual contexts

Use a canonical table in the template reference with exact loader name, entry point, supplied context, required/conditional inputs and compatibility limits. The names below are the approved finite list, quoted from D-02; stock file contents and their producers were opened during this research. [SOURCE: 07-CONTEXT.md, including approved D-07/D-08]

| Stable template | Context to document | Producer and verification approach |
|---|---|---|
| `crud_views/modal/shell.html` | No required context variables. Keep IDs `cv-modal`, `cv-modal-dialog`, `cv-modal-content`; content is injected later. | Source has only the shell markup. Render with an empty context and assert the three IDs, without freezing CSS classes. [VERIFIED: src/crud_views/templates/crud_views/modal/shell.html:1-5] |
| `crud_views/snippets/form_frame.html` | Stock frame requires no variables. It exposes `cv_form_frame` containing `cv_form_body`; request-dependent overrides inherit the enclosing view context. | Extend frame in a tiny loader fixture; retain body output and existing full-page/modal ownership tests. Do not claim this frame itself supplies form/helper/CSRF. [VERIFIED: src/crud_views/templates/crud_views/snippets/form_frame.html:1; docs/reference/theme.md:749-774] |
| `crud_views/table/bootstrap5.html` | `table` from the existing table renderer; its columns, rows, attrs and optional pagination/footer. Caller request is used by query-string links. | Render a real table through the normal tag with request context; keep pagination availability and sorting behavior. Avoid inventing a package-owned schema for dependency objects. [VERIFIED: src/crud_views/templates/crud_views/table/bootstrap5.html:1-104] |
| `crud_views/tags/alert.html` | `alert`: `level`, `icon_name`, `heading`, `text`, `items`, `body_template`, `dismissible`, `extra_tags`. Caller context remains available when entered through the alert tag. | Real alert tag pushes/restores the alert value; fields and escaping come from the alert-data producer. Test custom body context and hostile literal text. The producer's Python API is not promoted. [VERIFIED: src/crud_views/lib/messages.py:20-54; src/crud_views/templatetags/crud_views.py:505-519] |
| `crud_views/tags/card.html` | `object`, `view`, `request`; request context processors run. The stock template locally assigns `group` from the card-action-group tag, with `inline` and `menu`. | The card tag creates a fresh dictionary, not the full caller context. Assert arbitrary caller keys are not promised and request-dependent POST forms retain CSRF. Do not expose the action-group constructor. [VERIFIED: src/crud_views/templatetags/crud_views.py:672-676,695-705; src/crud_views/templates/crud_views/tags/card.html:1-15; src/crud_views/lib/views/card.py:111-122] |
| `crud_views/tags/list_filter.html` | `cv_filter_pinned`, `cv_filter_expanded`; inherited `filter`, `view` and caller context needed by its inner include. | The filter mixin supplies the two booleans; render pinned, expanded and collapsed branches. Retain the current panel hooks. [VERIFIED: src/crud_views/lib/views/mixins.py:315-340; src/crud_views/templates/crud_views/tags/list_filter.html:1-13] |
| `crud_views/tags/list_filter.inner.html` | `filter.form`, optional `filter.form.helper`, `view` for the filter heading; caller context is flattened by the renderer. | Keep its native GET wrapper; the filter helper is separate from the page-owned `cv_form_helper` contract. Test through the real filter entry point. [VERIFIED: src/crud_views/templates/crud_views/tags/list_filter.inner.html:1-18; src/crud_views/templatetags/crud_views.py:611-613; src/crud_views/lib/views/mixins.py:322-327] |
| `crud_views/view_card.content.html` | `object_list`, `view`, `request`; pagination inputs `page_obj`, `paginator`, `is_paginated`; existing ordering and bulk integration remain delegated. | Use real card-list rendering, including empty/paginated lists. Preserve internal bulk dependencies without declaring every accessed view attribute stable. [VERIFIED: src/crud_views/templates/crud_views/view_card.content.html:1-20; src/crud_views/templatetags/crud_views.py:616-628,695-705] |
| `crud_views/tags/breadcrumb.html` | `items`, each with `title`, `url`; URL may be absent/None. Empty items render nothing; final item renders current-page text even with a URL. | The inclusion tag returns only `{"items": ...}`; it does not promise request/view or the full caller context. Test empty, title-only and active-item rendering via the real tag. [VERIFIED: src/crud_views/templatetags/crud_views.py:464-467; src/crud_views/lib/breadcrumb.py:50-62; src/crud_views/templates/crud_views/tags/breadcrumb.html:1-15] |

Django's inclusion-tag documentation confirms the returned dictionary forms the fragment context; `takes_context` supplies the caller context to the tag function, not an automatic promise to forward it. [CITED: https://docs.djangoproject.com/en/6.0/howto/custom-template-tags/#inclusion-tags]

For file existence, check the exact stock files under the package source tree, not merely `get_template()`: an override could conceal a deleted stock file. Keep a finite nine-name expected set so deleting a reference row cannot silently shrink the check. No template-variable crawler is needed.

**Existing internal bulk boundary:** `"cv_bulk_form_id"`, `"cv_bulk_buttons"`, `"_cv_effective_bulk_actions"` are explicitly included in the bulk docs test's internal list. The stock card content uses the first two, so stable context documentation must distinguish supported application inputs from internal integration plumbing. Do not silently promote them when describing the stable filename. [VERIFIED: tests/test1/test_bulk_docs.py:85-90,117-141; src/crud_views/templates/crud_views/view_card.content.html:3-11]

### Pattern 4: Stable names versus presentation and experimental values

Keep icon/class key existence separate from glyph/class defaults. Do not write guard assertions equating presentation values to historical strings. Preserve existing behavior tests where they test rendering, escaping, precedence or structural semantics. Structural registry values governing element choice, grouping or label behavior should not be casually described as arbitrary CSS changes. [VERIFIED: src/crud_views/lib/button_classes.py:48-65,94-96; superpowers/notes/1.0.0rc1-issue-drafts/07.md:47-53]

The core-reserved prefix is `data-cv-*`; the configurable native provider prefix is a different mechanism, defaulting to `"bs"`. Registration changes native provider markers/events, not the ownership of core markers. Internal marker getters remain internal. [VERIFIED: src/crud_views/lib/data_prefix.py:1-21; docs/reference/javascript.md:189-200; 07-CONTEXT.md:101-107]

The eight internal attributes are exactly `data-cv-access-results`, `data-cv-access-row`, `data-cv-access-trace`, `data-cv-guardian-policy`, `data-cv-trace-outcome`, `data-cv-trace-result`, `data-cv-trace-summary`, `data-cv-url`. A lexical source/reference comparison found these eight plus the incomplete dynamic string `data-cv-experimental-`; the latter is not a ninth concrete marker. The five concrete experimental markers remain experimental, even though documented. [SOURCE: 07-CONTEXT.md, including approved D-07/D-08]

The exact stable adapter methods are already tabled in the JavaScript reference: `show(modalEl)`, `onHidden(modalEl, callback)`, `hide(modalEl)`, `setSize(dialogEl, size)`; tooltip `init(el, {location})`, `hide(el)`, `dispose(el)`; collapse `toggle(el)`; alert `close(el)`; tab `init(el)`, `dispose(el)`. Preserve optional tooltip method semantics, modal unsubscribe/focus-release ownership, and current fallback/error behavior. Events are exactly `cv:modal:unload`, `cv:modal:loaded`, `cv:formset:row-added` in the Events table. [VERIFIED: docs/reference/javascript.md:139-156,413-421]

## Earlier Handoff Disposition

Use the approved category rules below; do not duplicate every historical table in the policy. Add category links to the existing reference inventories. Private mechanisms remain private even when tests import them.

| Handoff group | Applicable settled disposition / remaining gap | Evidence |
|---|---|---|
| 06.4 conditional Python declarations and clearing/server policy | Conditional exports remain provisional; stable existing formset declarations and request authorization stay as settled. New check-ID policy belongs to 07.1. | [VERIFIED: docs/development/stability.md:85-103,195-205; 06.4-PUBLIC-SURFACE.md:70-98] |
| 06.4 conditional/formset template projections and JSON shown as leaf context | Other-leaf context rule is provisional, preserving documented supported limits. Do not expose producer constructors/traversal. D-08 makes the initializers stable and legacy DOM/fragment transport provisional. | [VERIFIED: docs/reference/formsets.md:780-808,847-880; 06.4-PUBLIC-SURFACE.md:30-68,100-111] |
| 06.5 heading class keys, heading tags and documented view hooks | Stable names through current class/tag/hook decisions; presentation defaults can change under the agreed presentation rule. Optional heading override slots are not builtin defaults and must not be forced into the default-key set. | [VERIFIED: 06.5-PUBLIC-SURFACE.md:8-31; docs/reference/icons.md:280-289; docs/development/stability.md:195-200] |
| 06.5 object-detail configuration and identity inputs | Preserve stable configuration and six stable tags; other leaf projections follow provisional context rule. Stable identity input APIs do not expose private collision-scope transport or projection constructors. | [VERIFIED: docs/development/stability.md:248-270; docs/reference/object_detail_layout_packs.md:72-109; 06.5-PUBLIC-SURFACE.md:109-123] |
| 06.5 badges and object-detail assets | Existing public BadgeConfig stays stable; other leaf badge projection is provisional. Registration APIs stable; D-08 makes the tab initializer and bundle key stable and individual asset paths provisional. | [VERIFIED: docs/development/stability.md:248-250; 06.5-PUBLIC-SURFACE.md:72-106] |
| 06.5 removed aliases | Record `CardAction.no_label` and `cv_no_label` as removed, not newly stable/provisional APIs. Preserve retained singular/plural label-mode names. | [VERIFIED: 06.5-PUBLIC-SURFACE.md:96-106] |
| 06.6 label floors and four utility keys | Stable registration/key names; presentation defaults; preserve full precedence and whole-owner map semantics. | [VERIFIED: 06.6-PUBLIC-SURFACE.md:11-60] |
| 06.6 selected helper and page form ownership | `cv_render_form` stays a stable tag; inner `cv_form_helper` is a supported other-leaf context under the provisional rule. Preserve outer form/CSRF ownership and private helpers. | [VERIFIED: src/crud_views/templatetags/crud_views.py:528-533; 06.6-PUBLIC-SURFACE.md:62-107,129-143] |
| Historical evidence receipts and harness details | Evidence only; not public API, refreshed acceptance, universal browser support or human accessibility approval. | [VERIFIED: 06.4-PUBLIC-SURFACE.md:113-124; 06.5-PUBLIC-SURFACE.md:109-123; 06.6-PUBLIC-SURFACE.md:129-143] |

In the three rows above, abbreviated PUBLIC-SURFACE citations refer to the full canonical phase directories listed in Sources. Context-tier application does not permit downgrading an existing explicit stable promise; check the cited policy and retained tests before wording a cross-reference.

## Don't Hand-Roll

| Problem | Do not build | Use instead |
|---|---|---|
| Renderer lookup | A renderer validator, parallel cache or parsing helper | Existing resolver/cache plus the requested lookup |
| Policy coverage | A replacement API registry, broad wildcard or recursive Markdown crawler | Existing three-way guard plus finite reference readers |
| Tag inventory | A manually inferred list from docs substrings | Actual library tag/filter dictionaries plus approved tier table |
| Context contracts | A template-AST “everything read is public” detector | Explicit inputs traced through real producer/render tests |
| Theme compatibility | A new blocking canary or unsupported framework abstraction | Existing advisory canary plus exact follow-up-branch evidence |

These choices implement the approved bounded-change requirement and reuse observed mechanisms. [SOURCE: 07-CONTEXT.md, including approved D-07/D-08]

## Common Pitfalls

1. **Treating a lookup as validation.** A font library with invalid class configuration can still resolve to the font-renderer callable. The public lookup returns a callable or None; it does not certify the whole library, execute a renderer or replace existing system checks. Reuse the current invalid-entry, import-failure and cache semantics. [VERIFIED: src/crud_views/lib/icons.py:165-191,221-253]

2. **Scanning all backticks or table columns.** Class pages include examples, wildcard grammar, optional location overrides, experimental entries, presentation defaults and repeated explanatory tables. Parse the selected inventory cells, with whole-name matching and explicit section boundaries. [VERIFIED: docs/reference/buttons.md:59-61,102-200,207-281,327-407,730-757; docs/reference/icons.md:280-289]

3. **Reading merged registry state.** The installed experimental app and test mutations affect the effective registry. Freeze the specified declaration sets separately; preserve public lookup examples and test isolation. [VERIFIED: tests/test1/conftest.py:59-80; tests/test1/test_icons_registry.py:25-35; src/crud_views/lib/button_classes.py:201-258]

4. **Equating a stable tag with every leaf context.** The tag catalogue deliberately has stable and provisional entries; template filename/context promises are a separate category. Do not promote private helpers or bulk internals merely because a stable template uses them. [VERIFIED: docs/development/stability.md:183-185; tests/test1/test_bulk_docs.py:85-90; 07-CONTEXT.md:60-80]

5. **Overpromising downstream acceptance.** Local green tests and an advisory canary on default branches do not establish the requested follow-up-branch scans or issue closure. Record actual downstream commit IDs and logs separately. [VERIFIED: .github/workflows/downstream.yml:19-20,34-51,79-115; superpowers/notes/1.0.0rc1-issue-drafts/07.md:85-89]

6. **Moving documentation extraction boundaries.** Existing recipe tests select literal headings and code fences, including migration anchors and copied base templates. Append bounded sections and preserve old headings/recipes. Do not weaken existing assertions to simplify the new inventory. [VERIFIED: tests/test1/test_base_template_docs.py:18-46,70-104; tests/test1/test_conditional_migration_docs.py:32-38; tests/test1/test_presentation_migration_docs.py:26-33]

## Code Examples

### Requested public primitive

This is proposed code, directly specified by the approved handoff; the new function does not yet exist. Existing definition uses `dict[str, Callable | None]` and `return renderers`. [VERIFIED: superpowers/notes/1.0.0rc1-issue-drafts/07.md:54-57; src/crud_views/lib/icons.py:177-191]

~~~python
def get_icon_renderer(prefix: str) -> Callable | None:
    """Return the resolved renderer for prefix, or None when unavailable."""
    return _get_renderers().get(prefix)
~~~

Keep its canonical import in the existing icons module. Do not add a new module, re-export layer or `__all__` list merely for this helper: 06.66 explicitly retained explicit documentation for modules without export lists. [VERIFIED: .planning/phases/06.66-classify-the-documented-app-developer-api-in-stability-md-an/06.66-CONTEXT.md:35-45]

Test callable identity (direct and dotted), default font renderer, unknown prefix, non-dict library, noncallable/import failure, theme/project precedence, cache refresh on registration/settings change and the fact the renderer is not called. Extend the existing isolated icon tests, whose fixtures snapshot/reset registrations around each test. [VERIFIED: tests/test1/test_icons_registry.py:21-35,82-113,135-154,192-210]

### Existing parsing behavior to retain

Exact existing assertions provide the model for documenting one lookup and one split. These quoted values must not be normalized differently in theme follow-ups. [VERIFIED: tests/test1/test_icons_registry.py:73-79]

<!-- DATA_u4K9c1Vt_START -->
~~~python
assert resolve_icon("xy:a:b") == ("xy", "a:b")
with override_settings(CRUD_VIEWS_ICONS={"alias": "detail"}):
    assert resolve_icon("alias") == ("", "detail")
~~~
<!-- DATA_u4K9c1Vt_END -->

The downstream check must handle a None result and an empty prefix; do not unconditionally unpack or treat raw classes as a registered library. Unknown prefixes still produce a pair from the parser but None from the renderer lookup. [VERIFIED: src/crud_views/lib/icons.py:194-218,180-191]

## Downstream and External Evidence Plan

Prepare a concrete handoff containing the new public import and replacement logic, then retain a final checkpoint for maintainer-opened/approved Tabler and CoreUI follow-ups. Do not modify downstream repositories during this core phase research. The required scan is quoted exactly from the approved issue: [VERIFIED: superpowers/notes/1.0.0rc1-issue-drafts/07.md:55-57,87]

<!-- DATA_q9S5n2Yh_START -->
~~~bash
git grep -nE "_get_renderers|_icon_str" -- src
~~~
<!-- DATA_q9S5n2Yh_END -->

For each branch, retain its commit SHA, the no-match output/exit status, tested core SHA or installed-core provenance, and its relevant theme check/test result. Git grep's no-match status is expected, so a verification script must distinguish “no matches” from execution failure. Do not mark the external acceptance complete merely because the core helper has shipped.

The existing advisory workflow uses the selected core SHA and checks out Tabler/CoreUI without selecting follow-up refs; it has `continue-on-error: true`. Keep that policy unchanged. Exact follow-up branches require their own recorded verification. [VERIFIED: .github/workflows/downstream.yml:19-20,27-30,34-51,79-115]

The theme portion of #89 needs a real issue disposition during authorized delivery. This research sends no GitHub messages and does not claim that closure. The implementation plan should prepare the coverage evidence first and reserve the actual external action/receipt as the final authorized delivery step. [VERIFIED: superpowers/notes/1.0.0rc1-issue-drafts/07.md:89; orchestrator task]

## State of the Art

| Historical proposal | Current required approach | Authority |
|---|---|---|
| Two icon primitives or renderer-validation helper | One public lookup plus existing parser | [VERIFIED: superpowers/notes/2026-12-03-1.0.0rc1-wave-plan.md:73-98; superpowers/notes/1.0.0rc1-issue-drafts/07.md:54-57] |
| Every theme name duplicated into stability policy | Category policy linking exact reference inventories | [VERIFIED: superpowers/notes/1.0.0rc1-issue-drafts/07.md:41-53,65-71] |
| Combined theme/check-ID/dependency-floor phase | Theme policy here; check IDs 07.1; floors 07.2 | [SOURCE: 07-CONTEXT.md, including approved D-07/D-08] |
| “Documented” automatically means stable | Explicit stable/provisional/internal/experimental ownership | [VERIFIED: docs/development/stability.md:22-25,183-185,272-294] |

## Assumptions Log

No unverified external package capability, new performance target or invented tier is assumed. The unresolved classification items are explicitly recorded below, not treated as settled decisions. The proposed tests and parser layout are recommendations within planning discretion, not claims about existing implementation.

## Resolved Research Questions

The maintainer selected option 1, adopting the proposed classification, on 2026-12-05. CONTEXT.md D-07 and D-08 are the canonical approved decisions; the original issue remains authoritative for all other scope.

1. **Six CSS tokens:** their exact names and documented Bootstrap fallback behavior are stable; literal fallback values are presentation. Preserve the existing theme-root ownership and fallback order.
2. **Earlier browser integration:** cv.initConditional, cv.initFormsets, cv.initObjectDetailTabs and cv.bootstrapAdapters are stable within documented limits. Legacy cv-data-* and cv-form-* hooks and fragment transport are provisional. The crud_views_object_detail bundle key is stable; individual asset paths are provisional. Exact diagnostic wording is internal while documented behavior remains preserved. Existing stable events and documented data-cv-* attributes are not downgraded.

There are no remaining tier decisions from this research. Downstream follow-up PRs and issue #89 closure remain execution-time evidence obligations, not research blockers.

## Environment Availability

All observations below are local to this research session. [VERIFIED: tool availability, interpreter metadata, source-origin and test/build probes, 2026-12-05]

| Dependency | Available | Version / provenance | Execution approach |
|---|---|---|---|
| Worktree-local virtualenv | No local `.venv` observed | No claim about compatibility inferred from absence | Use the prepared interpreter with explicit source path; do not assume bare pytest. |
| Prepared interpreter | Yes | `/home/alex/projects/alex/django-crud-views/.venv/bin/python`, Python 3.12.3 | Set `PYTHONPATH="$PWD/src:$PWD"`. |
| Imported core | Yes | Resolved to this worktree's `src/crud_views/__init__.py` | Probe before tests; installed distribution metadata alone is insufficient. |
| Django / pytest / xdist / MkDocs | Yes | Versions listed above | Existing focused tests and strict docs succeeded. |
| uv / task / Node | Yes | Found on PATH; no new install | Not required for the proposed Python-only guard/helper work. |
| Context7 tools / ctx7 CLI | Unavailable to this agent | Discovery returned no matching tool; CLI absent | Official documentation through web fallback. |
| Downstream follow-up branch evidence | Not supplied | No branch scan or downstream mutation performed | Maintainer-owned follow-up delivery/checkpoint. |

No missing local dependency blocks core planning. Downstream receipts and issue closure remain external acceptance items.

## Validation Architecture

Validation is enabled; security enforcement is enabled. [VERIFIED: .planning/config.json, workflow `"nyquist_validation": true`, `"security_enforcement": true`]

### Test Framework

| Property | Value |
|---|---|
| Framework | Existing pytest 9.2.0, pytest-django and pytest-xdist 3.8.0 |
| Configuration | Existing pyproject pytest settings and test-project conftest |
| Quick command | The focused command below; measured 2.51 seconds |
| Broad phase regression | Existing suite with multiple workers after implementation; not executed in this research |
| Documentation gate | Existing strict MkDocs build |

**Measured baseline at core HEAD `47080e3eddeba7dd4dc4cd3d4e544af24c9e84f2`:** 243 focused tests passed; strict docs built in 1.59 seconds. This is one local environment and a research baseline, not implementation acceptance, a full matrix or downstream evidence. [VERIFIED: git HEAD, pytest and MkDocs outputs, 2026-12-05]

~~~bash
CV_PHASE07_PYTHON=/home/alex/projects/alex/django-crud-views/.venv/bin/python

PYTHONPATH="$PWD/src:$PWD" "$CV_PHASE07_PYTHON" -m pytest   tests/test1/test_stability_doc.py   tests/test1/test_template_tag_catalogue.py   tests/test1/test_icons_registry.py -q -n 2

PYTHONPATH="$PWD/src:$PWD" "$CV_PHASE07_PYTHON" -m mkdocs build   --strict --site-dir /tmp/cv-phase07-research-site
~~~

### Phase Requirements → Test Map

The commands below are proposed execution commands using the variable/source prefix above. Existing paths were inspected; new assertions and tests are Wave 0 work.

| Requirement | Behavior | Test type | Focused command suffix | Existing? |
|---|---|---|---|---|
| STAB-01 | Category policy links exact canonical references; preserves earlier stable/experimental boundaries | Documentation guard | `-m pytest tests/test1/test_stability_doc.py -q -n 2` | File exists; new checks needed |
| STAB-01 / AC-02 | Nine files and actual context contracts | Filesystem guard plus Django render tests | `-m pytest tests/test1/test_stability_doc.py tests/test1/test_base_template_docs.py -q -n 2` | Files exist; context cases needed |
| STAB-02 | Four categories, unchanged provisional definition, explicit experimental override | Documentation guard | `-m pytest tests/test1/test_stability_doc.py tests/test1/test_experimental_navigation_inventory.py -q -n 2` | Existing base coverage |
| STAB-03 | Unlisted key, stale key, untiered tag and missing file each fail; pending exemption absent | Mutation/unit guard | `-m pytest tests/test1/test_stability_doc.py tests/test1/test_template_tag_catalogue.py -q -n 2` | New mutation cases needed |
| STAB-04 | New public lookup preserves resolution/cache semantics; parser behavior retained | Unit | `-m pytest tests/test1/test_icons_registry.py -q` | File exists; new lookup cases needed |
| STAB-04 external | Both follow-up branches stop importing private helpers and run against intended core | Maintainer/external evidence | Exact issue grep plus downstream tests/provenance | Not established locally |
| STAB-06 | Theme link resolves; policy/reference doc build succeeds | Guard/build | `-m mkdocs build --strict --site-dir /tmp/cv-phase07-site` | Runnable |
| STAB-06 external | Theme part of #89 actually closed with evidence | Maintainer/external evidence | Issue disposition receipt | Not established locally |
| STAB-01..05 wording | Agreed corrections, STAB-05 owned by 07.2, no accidental acceptance ticks | Document review | Review requirement diff against issue decisions | Current file exists |

The single-file icon run is intentionally tiny, so worker startup is optional; broad checks remain multicore.

### Preservation checks

After edits, run the three explicitly protected policy tests, the three earlier handoff docs suites, catalogue/base-template docs, and helper tests. They protect actual executable recipes and current limitations, not just prose presence. [SOURCE: 07-CONTEXT.md, including approved D-07/D-08]

~~~bash
PYTHONPATH="$PWD/src:$PWD" "$CV_PHASE07_PYTHON" -m pytest   tests/test1/test_bulk_docs.py   tests/test1/test_link_access_docs.py   tests/test1/test_experimental_navigation_inventory.py   tests/test1/test_conditional_migration_docs.py   tests/test1/test_presentation_migration_docs.py   tests/test1/test_theme_adoption_docs.py   tests/test1/test_base_template_docs.py   tests/test1/test_stability_doc.py   tests/test1/test_template_tag_catalogue.py   tests/test1/test_icons_registry.py -q -n 4
~~~

### Sampling Rate

- Per implementation task: focused changed-file tests; retain actual duration and result.
- Per documentation/guard integration: preservation selection plus strict docs.
- Phase gate: complete the repository's required broad verification with multiple workers and resolve external acceptance receipts.
- If JavaScript runtime code remains unchanged, this phase does not need new browser automation or another full historic browser matrix. Existing browser/JS evidence must not be represented as freshly executed.

### Wave 0 Gaps

- Add bounded reference declarations and registry table extraction to the existing stability test.
- Add rejection cases against both documentation and registry fixtures; prove unknown/missing tier handling.
- Add nine-template reference completeness and direct stock-file existence checks.
- Add real producer/render assertions for the new context promises; reuse existing locmem-loader and request fixtures.
- Extend isolated icon registry tests for the requested public lookup.
- Encode approved D-07/D-08 tier dispositions; retain downstream and #89 evidence as external gates.
- No new test framework/configuration installation is needed.

## Security Domain

This phase changes a policy boundary and exposes an existing lookup. Preserve current escaping, CSRF, authorization and trusted startup-configuration assumptions; do not add a new security subsystem. [VERIFIED: src/crud_views/lib/icons.py:165-218; src/crud_views/lib/messages.py:20-54; src/crud_views/templatetags/crud_views.py:695-705; 07-CONTEXT.md:25-44]

### Applicable ASVS Categories

Use versioned ASVS categories: 5.0.0 numbers differ from older GSD example tables. The official versioned standard names V1 Encoding and Sanitization, V6 Authentication, V7 Session Management, V8 Authorization and V11 Cryptography. [CITED: https://raw.githubusercontent.com/OWASP/ASVS/v5.0.0/5.0/docs_en/OWASP_Application_Security_Verification_Standard_5.0.0_en.json]

| Category | Phase applicability | Standard preservation |
|---|---|---|
| V1 Encoding and Sanitization | Yes | Preserve Django escaping and literal-text examples; do not expose arbitrary HTML/template evaluation. |
| V6 Authentication | No new mechanism | Keep current request/user context and existing request gates. |
| V7 Session Management | No new mechanism | Document filter state without redesigning session ownership. |
| V8 Authorization | Preservation | Rendering/lookup does not authorize requests; preserve permission-filtered breadcrumbs and bulk limitations. |
| V11 Cryptography | No new mechanism | Do not add custom cryptography. |

### Known Threat Patterns

| Pattern | STRIDE | Bounded mitigation |
|---|---|---|
| Marking copied alert/label values safe | Tampering / information disclosure | Exercise existing escaped text paths and retain native autoescaping. |
| Losing request context when rendering cards | Spoofing / tampering | Keep request processors and CSRF in real card renders. |
| Treating configured renderer resolution as safe user input | Tampering | The helper takes a prefix and resolves trusted registered configuration; it is not an arbitrary renderer import endpoint. |
| Treating hidden controls or rendered links as authorization | Elevation of privilege | Preserve server request gates and existing docs limits. |
| Executing documentation while discovering imports | Tampering | Keep the guard's static AST/fence extraction; only explicit, established recipe tests execute vetted snippets. |

These are scoped preservation recommendations based on the observed code paths, not a new whole-application ASVS certification. [VERIFIED: src/crud_views/lib/messages.py:35-54; src/crud_views/templatetags/crud_views.py:695-705; src/crud_views/lib/icons.py:165-191; tests/test1/test_stability_doc.py:145-203]

## Sources

### Primary repository sources

- Approved scope: `07-CONTEXT.md`; `superpowers/notes/1.0.0rc1-issue-drafts/07.md`; Phase 7 roadmap; STAB requirements.
- Guard sources: `tests/test1/test_stability_doc.py`, `test_template_tag_catalogue.py`, `test_experimental_navigation_inventory.py`.
- Runtime sources: icons, button classes, workflow AppConfig, button-data projections, core template tags, messages, list/card/filter producers and all nine templates.
- Earlier handoffs, abbreviated above:
  - `.planning/phases/06.4-conditional-and-formset-correctness-lifecycle/06.4-PUBLIC-SURFACE.md`
  - `.planning/phases/06.5-remaining-presentation-contracts-and-decided-cleanup/06.5-PUBLIC-SURFACE.md`
  - `.planning/phases/06.6-theme-adoption-seams-from-the-tabler-sync/06.6-PUBLIC-SURFACE.md`
- Preserved policy: current stability, JavaScript/template/tag/button/icon/theme/formset/object-detail/Guardian references, migration guide constraints, 06.66–06.68 context and executable documentation tests.
- Wave authority: reviewed wave-plan outcome, 07.1/07.2 issue drafts and 06.59 completion record. Earlier completion evidence remains historical; it was not re-certified here.

### Official external references

- [Django inclusion tags](https://docs.djangoproject.com/en/6.0/howto/custom-template-tags/#inclusion-tags): returned context dictionary semantics.
- [OWASP ASVS 5.0.0 source](https://raw.githubusercontent.com/OWASP/ASVS/v5.0.0/5.0/docs_en/OWASP_Application_Security_Verification_Standard_5.0.0_en.json): versioned category names.

### Research mechanism and confidence

The research-plan seam selected Context7 for Django and websearch for ASVS. Context7 MCP/CLI were unavailable, so official documentation was fetched through the web fallback. Both digests were stored under the returned research keys. The confidence seam returned MEDIUM for official-cross-checked websearch. It returns LOW for the unsupported local `codebase` provider; that provider score is not evidence that directly read repository definitions are assumed. Repository facts above carry explicit source/line or executed-probe provenance; no library-version support claim rests on missing metadata. [VERIFIED: GSD research-plan/classify-confidence/research-store outputs, 2026-12-05]

## Metadata

| Area | Confidence | Reason |
|---|---|---|
| Standard stack | MEDIUM | Existing environment versions and focused execution observed; no new installation or version-selection claim. |
| Architecture | MEDIUM | Current code and bounded guard patterns traced; two tier decisions remain deliberately unresolved. |
| Pitfalls | MEDIUM | Concrete parser, registry, context and external-evidence boundaries identified from source/tests. |

**Research date:** 2026-12-05
**Refresh trigger:** before implementation if wave merges change the relevant registries, policy or test boundaries.
**Validity estimate:** seven days for this parallel release wave; recalculate inventory counts on the execution revision.
**Work performed:** research file only; no product edits, commits, downstream changes or GitHub messages.

