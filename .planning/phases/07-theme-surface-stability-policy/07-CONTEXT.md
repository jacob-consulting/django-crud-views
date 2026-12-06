# Phase 07: Theme-surface stability policy - Context

**Gathered:** 2026-12-05
**Status:** Ready for planning

<domain>
## Phase Boundary

Theme and extension authors can see exactly what they may rely on at 1.0.0. Publish the agreed category
tiers, document the stable template contexts, add one public icon-renderer lookup, and extend the existing
guard to prevent drift between reference inventories and code registries.

This is rc1 wave 3, after the completed prerequisite phases listed in ROADMAP.md, alongside 06.69, 07.1
and 07.2. Phase 07 owns the theme/extension policy; check IDs belong to 07.1 and dependency floors to 07.2.
Inventory implemented contracts, including the three earlier PUBLIC-SURFACE handoffs. The cancelled
integrated URL/access proposal and its follow-ups are not prerequisites or part of this phase.

</domain>

<decisions>
## Implementation Decisions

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

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Scope and authority

- `superpowers/notes/1.0.0rc1-issue-drafts/07.md` — local authoritative handoff for issue #446, including
  exact categories, names, exclusions and five acceptance criteria.
- `superpowers/notes/2026-12-03-1.0.0rc1-wave-plan.md` — Review outcome, D3, Y1, Y4 and P2–P5 background;
  the reviewed draft supersedes historical helper and phase-split proposals.
- `.planning/ROADMAP.md` — Phase 7's full prerequisite and implemented-contract inventory, plus wave ownership.
- `.planning/PROJECT.md` and `.planning/REQUIREMENTS.md` — project constraints and the STAB updates to make.
- `CLAUDE.md` and `superpowers/notes/2026-11-04-opt-in-url-helper-decision.md` — maintainability rule and
  the cancelled integrated proposal's boundary.
- `superpowers/notes/1.0.0rc1-issue-drafts/07.1.md` and
  `superpowers/notes/1.0.0rc1-issue-drafts/07.2.md` — parallel check-ID and dependency-floor ownership.

### Earlier handoffs and settled policies

- `.planning/phases/06.4-conditional-and-formset-correctness-lifecycle/06.4-PUBLIC-SURFACE.md` — conditional,
  formset, initializer, projection and wire contracts; explicit private boundaries.
- `.planning/phases/06.5-remaining-presentation-contracts-and-decided-cleanup/06.5-PUBLIC-SURFACE.md` —
  heading, identity, object-detail, badge, asset and alias inventory.
- `.planning/phases/06.6-theme-adoption-seams-from-the-tabler-sync/06.6-PUBLIC-SURFACE.md` — label defaults,
  class keys, selected-helper context and page/form ownership contracts.
- `.planning/phases/06.59-resolve-all-sonarqube-findings-before-phase-07-426/06.59-COMPLETION.md` — recorded
  completion of the SonarQube entry prerequisite.
- `.planning/phases/06.66-classify-the-documented-app-developer-api-in-stability-md-an/06.66-CONTEXT.md` —
  app-developer tiers, provisional definition, existing guard and approved bounded exceptions.
- `.planning/phases/06.67-restructure-the-1-0-migration-guide-so-upgraders-start-with/06.67-CONTEXT.md` —
  migration navigation, anchor and executable-recipe constraints.
- `.planning/phases/06.68-document-the-base-template-and-layout-contract-and-warn-on-l/06.68-CONTEXT.md` —
  base/layout recipes and inherited-layout behavior.

### Existing reference and executable contracts

- `docs/development/stability.md` — current policy, existing stable promises and experimental inventory.
- `docs/reference/icons.md`, `docs/reference/buttons.md` and `docs/reference/theme.md` — concrete theme
  registries and registration/override guidance.
- `docs/reference/templates.md`, `docs/reference/javascript.md` and `docs/reference/template_tags.md` —
  template contexts, browser contracts and the agreed tag catalogue.
- `docs/reference/formsets.md`, `docs/reference/object_detail_layout_packs.md` and
  `docs/reference/object_detail_configuration.md` — documented projections and identity contracts from handoffs.
- `docs/reference/guardian.md` and `docs/migrating-1.0.md` — retained permission and migration boundaries.
- `tests/test1/test_stability_doc.py` and `tests/test1/test_template_tag_catalogue.py` — existing guard,
  finite declaration grammar, exact exceptions and tag tiers.
- `tests/test1/test_bulk_docs.py`, `tests/test1/test_link_access_docs.py` and
  `tests/test1/test_experimental_navigation_inventory.py` — policy contracts that must keep passing.
- `tests/test1/test_conditional_migration_docs.py`, `tests/test1/test_presentation_migration_docs.py` and
  `tests/test1/test_theme_adoption_docs.py` — executable earlier handoff contracts.
- `src/crud_views/lib/icons.py`, `src/crud_views/lib/button_classes.py` and
  `src/crud_views/lib/view/button_data.py` — renderer lookup and registry sources.
- `CHANGELOG.md` and `mkdocs.yml` — Added entry, shared wave changes and strict documentation build.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets

- `src/crud_views/lib/icons.py` already resolves and caches library renderers in `_get_renderers` and
  parses values in public `resolve_icon`. The requested lookup can reuse this behavior.
- `tests/test1/test_stability_doc.py` already checks declared imports, literal public exports and static
  docs/example imports, with source locations and finite exception lists. Its `PENDING_PHASE_07` currently
  covers the fourteen theme/extension import pairs this phase must classify.
- The reference pages already contain icon, class, leaf-key and location inventories. The existing
  template-tag catalogue has explicit tiers; extend coverage without reselecting them.

### Established Patterns

- Preserve bounded parsing and the existing app-developer declaration grammar. A reference to a private
  helper in a test does not make it public; documentation coverage does not promote provisional/internal names.
- Public data projections do not expose their private producer classes, caches or traversal mechanisms.
- Existing experimental inventory tests own opt-in navigation coverage. Stable key names and presentation
  values carry different compatibility promises.

### Integration Points

- Extend policy and reference documentation together with the existing guard, then remove its theme exemption.
- Add the renderer lookup in the existing icons module and document its supported public import.
- Add the nine contexts to the existing template reference while preserving its executable base/layout recipes.
- Keep downstream follow-up evidence separate from core checks, and retain the other wave 3 phases' edits.

</code_context>

<specifics>
## Specific Ideas

The maintainer chose to capture the already reviewed handoff unchanged, then approved the research
clarifications D-07 and D-08. The issue's final single-helper decision takes precedence over the historical
wave plan. The two classification clarifications leave its other decisions and acceptance criteria unchanged.

</specifics>

<deferred>
## Deferred Ideas

No new ideas were introduced. Existing exclusions remain: check IDs in 07.1, dependency floors in 07.2,
tutorial work in 06.69, AdminLTE architecture, blocking downstream canaries (#434), registry redesign,
and the separately tracked opt-in URL helper. Downstream icon-import follow-up PRs remain part of the
issue's delivery/acceptance handoff and require the maintainer to open or approve them.

</deferred>

---

*Phase: 07-theme-surface-stability-policy*
*Context gathered: 2026-12-05*
