---
last_mapped_commit: d7ccbe432b8f85a12713c7d02024cd793a77759d
last_mapped_at: 2026-12-21
---
<!-- refreshed: 2026-12-21 -->
# Codebase Concerns

**Analysis Date:** 2026-12-21

## Tech Debt

**Developer maintainability bounds any cleanup:**
- Issue: shared view, formset and authorization paths have many interacting extension contracts; abstraction changes impose developer and runtime costs even when tests pass.
- Files: `CLAUDE.md`, `src/crud_views/lib/view/base.py`, `src/crud_views/lib/formsets/formsets.py`, `src/crud_views/lib/viewset/__init__.py`.
- Impact: sweeping refactors can make registration, dispatch and save behavior harder to trace without establishing a functional benefit. File size alone is not a defect.
- Fix approach: preserve proven paths, prefer bounded opt-in additions and justify extra state, queries and abstractions against a demonstrated requirement.

**Placeholder reporting command:**
- Issue: the command's help promises a report, but its handler contains only `pass`.
- Files: `src/crud_views/management/commands/crud_views_show.py`, `src/crud_views/management/commands/cv_manage_view.py`, `src/crud_views/management/commands/cv_access.py`.
- Impact: invoking `crud_views_show` produces no report; the implemented diagnostic commands have separate names/contracts.
- Fix approach: remove or implement the placeholder only for a demonstrated need; direct current diagnostic usage to the implemented commands.

**Assertions used for configuration preconditions:**
- Issue: assertions check some externally supplied configuration and caller assumptions; optimized Python removes them.
- Files: `src/crud_views_polymorphic/lib/utils.py`, `src/crud_views_workflow/lib/mixins.py`, `src/crud_views/lib/formsets/formsets.py`, `src/crud_views/lib/view/base.py`.
- Impact: invalid inputs may fail later or less clearly under `python -O`. No authorization bypass is established.
- Fix approach: use explicit exceptions/system checks when changing public configuration validation; retain assertions for internal invariants rather than undertaking an unrelated rewrite.

**Settings and theme registration have different lifetimes:**
- Issue: core settings use an import-time Pydantic singleton; theme prefix/namespace/placement registrations keep process-global values, while experimental navigation settings are read at operation time.
- Files: `src/crud_views/lib/settings.py`, `src/crud_views/lib/data_prefix.py`, `src/crud_views/lib/js_config.py`, `src/crud_views_experimental/navigation/_integration.py`, `src/crud_views_experimental/navigation/_diagnostics.py`, `tests/test1/conftest.py`.
- Impact: runtime overrides do not uniformly refresh all subsystems. Test isolation requires registry restoration; per-request theme switching is outside the startup contract.
- Fix approach: register themes at startup, preserve validation-before-assignment and snapshot/restore fixtures, and retain experimental call-time semantics. Broaden lifetimes only for a concrete application need.

**Docs CI lacks a job timeout:**
- Issue: the docs job has no explicit `timeout-minutes`.
- Files: `.github/workflows/docs.yml`.
- Impact: a stalled installation/build can consume the platform default duration; this is a retained advisory, not a failing documentation gate.
- Fix approach: add a bounded timeout during appropriate CI maintenance; retain navigation validation and strict MkDocs building.

## Known Bugs

**Boolean detail values lack a text alternative:**
- Symptoms: true/false property values render only a decorative icon; assistive technology receives no Yes/No value.
- Files: `src/crud_views_object_detail/templates/crud_views_object_detail/types/default/boolean.html`, `src/crud_views_object_detail/templatetags/crud_views_object_detail.py`, `src/crud_views/lib/icons.py`.
- Trigger: stock boolean rendering delegates to `render_icon`, which emits `aria-hidden="true"`; the value template supplies no alternative. Null renders a dash.
- Workaround: override the boolean template with translated visible or visually hidden text. Verify true, false and null together. This is a source-confirmed presentation defect, not a newly executed browser finding.

**Shared modal has no title association:**
- Symptoms: the shell supplies no accessible label/title association; its dynamic visible title has no linked ID.
- Files: `src/crud_views/templates/crud_views/modal/shell.html`, `src/crud_views/templates/crud_views/modal/content.html`, `src/crud_views/static/crud_views/js/modal.js`.
- Trigger: open a stock CRUD modal through the shared shell; the default templates and lifecycle do not establish an accessible name.
- Workaround: use a bounded shared-template/lifecycle override associating the title with the dialog. Preserve focus restoration, Close/Escape and repeated content replacement.

**Stock table links can lead to destinations that refuse the request:**
- Symptoms: a readable row or its related collection can show a link even when the actor lacks access to the destination.
- Files: `src/crud_views/lib/table/columns.py`, `src/crud_views/templates/crud_views/columns/child.html`, `src/crud_views/lib/view/base.py`, `docs/reference/link_access.md`.
- Trigger: `LinkDetailColumn` and `UUIDLinkDetailColumn` reverse the sibling detail URL through `cv_get_url`. `LinkChildColumn` reverses the child URL through `cv_get_child_url` and supplies it to the cell template. These URL helpers perform reversal without a destination access check.
- Workaround: use plain cells or render links with the documented access checker in application code. Preserve independent destination authorization and queryset scoping.

## Security Considerations

**Link eligibility is not destination authorization:**
- Risk: applications can mistake a link decision for permission to load/mutate an object or proof of object-parent membership.
- Files: `src/crud_views/lib/link_access.py`, `src/crud_views/lib/view/base.py`, `src/crud_views_guardian/lib/mixins.py`, `docs/reference/link_access.md`, `docs/reference/guardian.md`.
- Current mitigation: `check_link_access` validates exact registered targets, object type/presence and finite ancestry coordinates, then applies known parent gates, own permission and state. Destination requests independently enforce admission and scoped lookups.
- Recommendations: preserve independent endpoint authorization; check direct responses alongside rendered controls. Unknown higher ancestors remain unchecked; the helper does not discover relations, establish queryset membership or validate persistence. Compatible unsaved objects and partial ancestry are documented inputs, not confirmed vulnerabilities. Ordinary parent-only non-create links and Cancel deliberately have different hook rules.

**Experimental navigation providers own source authorization:**
- Risk: unscoped providers can expose tenant data/aggregates; ordinary URLs without explicit permission do not infer CRUD authorization. Source aggregates are not recalculated after destination filtering.
- Files: `src/crud_views_experimental/navigation/_resolver.py`, `src/crud_views_experimental/navigation/_routes.py`, `docs/experimental/navigation.md`, `examples/bootstrap5/navigation_demo/navigation.py`.
- Current mitigation: registered CRUD destinations use the public checker; denied leaves disappear and denied containers lose URLs or are pruned. Literal URLs are validated, unsafe HTML trust is removed, and HTML/export consume the same resolved result.
- Recommendations: scope provider selection before building nodes, explicitly authorize ordinary destinations and choose safe aggregate semantics. Re-resolve when current permissions are needed; a retained result is a detached snapshot. These are extension boundaries, not demonstrated package leaks.

**Guardian grant lifetime follows the Python user object:**
- Risk: retained users also retain positive/negative grants after permission changes.
- Files: `src/crud_views_guardian/lib/permissions.py`, `docs/reference/guardian.md`, `tests/test1/test_guardian_checker.py`, `tests/test1/test_workflow_review.py`.
- Current mitigation: normal requests use fresh users/checkers; destinations still evaluate their own permission/state and workflow refusal reloads do not perform another write.
- Recommendations: re-fetch retained users after changing grants when a fresh permission lifetime is required; `refresh_from_db()` is not a cache reset. Preserve independent queryset filtering and next-request revocation semantics. This is an explicit cache contract.

**Resource source scoping and external writes belong to applications:**
- Risk: Resource implementations can ignore parent URL kwargs or assume Django transactions roll back remote writes.
- Files: `src/crud_views/lib/resource.py`, `docs/reference/request_lifecycle.md`.
- Current mitigation: the mixin assigns parent scoping to application source methods and defaults `cv_atomic` to false.
- Recommendations: authorize/scope source reads and design compensation for external writes where needed; do not extend ORM guarantees to remote systems.

**Public deletion composition requires caller authorization:**
- Risk: a custom flow can call `inspect_deletion` or `execute_deletion` and mistake complete inspection for permission to inspect/delete, or assume the helper supplies application checks and surrounding transactions.
- Files: `src/crud_views/lib/deletion.py`, `docs/reference/delete_view.md`, `tests/test1/test_delete_provenance.py`.
- Current mitigation: the provisional public contract assigns authorization, database selection, application checks and transaction ownership to the caller. `NativeDeleteBlocked` preserves identity with the private exception and native blocker provenance through `__cause__`.
- Recommendations: authorize before inspection/execution, use explicit `using`, and preserve the ordinary view's filtered preview context. Catch the public native-blocker exception only for its documented case; do not treat arbitrary callback exceptions as native protection. This is a caller responsibility, not a demonstrated authorization bypass.

**Project-owned breadcrumbs and Guardian anonymous identity configuration:**
- Risk: custom/prefix breadcrumb builders can add unchecked URLs; a configured but missing anonymous identity can raise when its checker is reached.
- Files: `src/crud_views/lib/breadcrumb.py`, `src/crud_views_guardian/lib/mixins.py`, `docs/reference/breadcrumb.md`, `docs/reference/guardian.md`, `tests/test1/test_breadcrumb_access.py`.
- Current mitigation: generated non-active destinations use shared checks; denied items become title-only. Disabled anonymous identity denies object access after any allowed global fallback without constructing a checker.
- Recommendations: check application-added destinations and provision configured identities. Preserve reached hook/configuration errors rather than silently converting them to denials.

## Performance Bottlenecks

**Deletion preview truncation does not bound relation discovery:**
- Problem: a small visible preview can still require traversal and materialization of the full inspectable related-object graph.
- Files: `src/crud_views/lib/deletion.py`, `src/crud_views/lib/views/delete.py`, `tests/test1/test_delete_preview_limit.py`.
- Cause: `_cv_inspect_deletion()` builds the inspection before `_cv_select_delete_preview()` limits rendered nodes; hidden previews also retain protection inspection.
- Improvement path: measure query/memory costs on representative cascades and distinguish display caps from traversal caps. Preserve protection/completeness semantics in any bounded optimization; no measured latency regression is established here.

**Explicit navigation resolution builds a full recursive result:**
- Problem: each resolution repeats providers, label coercion, access checks and metadata hooks; per-node application hooks may query.
- Files: `src/crud_views_experimental/navigation/_resolver.py`, `src/crud_views_experimental/navigation/_diagnostics.py`, `docs/experimental/navigation.md`.
- Cause: fresh explicit resolution is the supported lifecycle; no automatic tree/decision cache exists.
- Improvement path: bound and batch provider queries, reuse one resolved result for its intended rendering/export lifetime, and measure provider/build/render separately. Guardian grant reuse does not establish constant total SQL cost.

**Resource lookup scans a fully materialized collection by default:**
- Problem: `cv_get_item` calls `cv_get_items` and linearly compares keys.
- Files: `src/crud_views/lib/resource.py`.
- Cause: plain-list materialization deliberately supports read-all-at-once sources and paginator slicing.
- Improvement path: override detail lookup with a source-native key operation for expensive/large sources. No measured latency regression or universal capacity target is established.

## Fragile Areas

**Showcase captures require deliberate manual maintenance:**
- Files: `examples/bootstrap5/theming/CAPTURES.md`, `examples/bootstrap5/theming/templates/theming/index.html`, `examples/bootstrap5/project/settings.py`, `docs/reference/theme.md`, `docs/reference/templates.md`, `tests/docs_navigation.py`.
- Why fragile: the example requires the source checkout's `docs/assets/theming/` directory, and published screenshots are fixed captures of independently resetting downstream demos. The recorded application revisions are unknown; UI framework footer versions do not establish deployment commits.
- Safe modification: retain exactly four canonical PNGs, sharing preview/full-size links and the docs/example source directory. Refresh manually using matching displayed business records and the recorded viewport/language/theme conditions; preserve real interface differences and update the receipt. Keep receipts and interim files outside the static directory; no capture scheduler is part of this design.
- Test coverage: `examples/bootstrap5/theming/tests.py` covers public access, translations, inventory/dimensions and manifest static collection; `examples/bootstrap5/project/tests.py` covers navigation placement; `tests/docs_navigation.py` covers the built gallery and inbound anchors. These tests do not verify current downstream availability, screenshot freshness or full visual parity.

**Central views and authorization composition:**
- Files: `src/crud_views/lib/view/base.py`, `src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/ancestors.py`, `src/crud_views/lib/ancestor_db.py`, `src/crud_views_guardian/lib/mixins.py`, `src/crud_views_guardian/lib/views.py`.
- Why fragile: metaclass registration, MRO, dispatch, parent resolution and ordinary/Guardian permissions meet in shared classes. Size alone does not demonstrate a defect.
- Safe modification: preserve exact registration, actor/gate order, missing-immediate-parent denial and separate own/parent objects. Keep ordinary links supplied-ancestry-only and Cancel's documented exceptions. Extract only when maintainability justifies it under `CLAUDE.md`.
- Test coverage: `tests/test1/test_authorization_matrix.py`, `tests/test1/test_public_link_access.py`, `tests/test1/test_link_cancel.py`, `tests/test1/test_guardian_composition.py`, `tests/test1/test_guardian_child_link_visibility.py`; arbitrary downstream overrides remain uncertified.

**Model manager choice controls the reachable row set:**
- Files: `src/crud_views/lib/viewset/__init__.py`, `src/crud_views_guardian/lib/viewset.py`, `src/crud_views/lib/deletion.py`, `docs/reference/querysets.md`, `docs/migrating-1.0.md`.
- Why fragile: ViewSet querysets and Guardian's implicit queryset start with `_default_manager`. The application's manager declaration or `Meta.default_manager_name` can hide or expose rows when it differs from `objects`. Descendant ancestor lookups and bulk scope use the ViewSet queryset. Deletion of related rows uses Django's base-manager semantics.
- Safe modification: preserve parent filtering and explicit ordering. Preserve explicit Guardian querysets as supplied, including empty ones, and keep permission checks at their owning gates. Review migration guidance when the managers differ.
- Test coverage: `tests/test1/test_default_managers.py` exercises a named filtered default, nested scoping and ordering, plus Guardian grants and supplied querysets.

**Workflow conflict recovery is tied to the engine save boundary:**
- Files: `src/crud_views_workflow/lib/execution.py`, `src/crud_views_workflow/lib/forms.py`, `src/crud_views_workflow/templates/crud_views_workflow/transition_conflict.html`, `docs/reference/workflow_view.md`.
- Why fragile: django-fsm state comparison is opt-in. The engine converts `ConcurrentTransition` escaping the object's save to a refusal, and the view rolls back before reloading through its scoped queryset. The transition method and django-fsm signals can run before the save, so external effects and the in-memory instance can outlive a rollback. A generic full-page update can surface a guarded save conflict outside this engine.
- Safe modification: keep conversion at the engine's save boundary and preserve propagation from transition methods, audit writes and hooks. Load all guarded FSM fields, including on scoped reload. Preserve bound input when choices remain, the terminal page and modal treatments, and the documented on-commit side-effect contract.
- Test coverage: `tests/test1/test_workflow_concurrency.py` covers saved-state comparison, rollback and error provenance, page/modal recovery, terminal states and the unguarded path.

**Deletion collector adaptation and trusted preview extensions:**
- Files: `src/crud_views/lib/deletion.py`, `src/crud_views/lib/views/delete.py`, `tests/test1/test_delete_preview_limit.py`, `tests/test1/test_polymorphic.py`.
- Why fragile: `_DeleteCollector.collect` adapts Django internals while preview inspection intentionally avoids application callbacks; native protection and callback failure have different provenance.
- Safe modification: preserve upstream batching/dependencies and compare supported Django implementations. Preview completeness depends on trusted contribution declarations; a callback failure must not misreport a performed deletion as a native blocker.
- Test coverage: protection, limits, custom overrides and polymorphic deletion have focused tests; arbitrary external callback rollback/concurrency are not guaranteed.

**Formsets and conditional activation cross server/browser boundaries:**
- Files: `src/crud_views/lib/formsets/formsets.py`, `src/crud_views/lib/formsets/render_tree.py`, `src/crud_views/lib/formsets/compact.py`, `src/crud_views/lib/conditional/group.py`, `src/crud_views/lib/conditional/queryset.py`, `src/crud_views/static/crud_views/js/formset.js`, `src/crud_views/static/crud_views/js/toggle.js`.
- Why fragile: management indexes, nested save order, server activation, cloned rows and validation feedback must agree.
- Safe modification: verify GET, invalid POST, deletion, nested indexes and fragment lifecycle together; retain native selected-object validation and query-free compact metadata.
- Test coverage: `tests/test1/test_formsets.py`, `tests/js/formset.test.js`, `tests/js/toggle.test.js`, `tests/js-integration/formset.test.js`, `docs/reference/formsets.md`; arbitrary custom widgets and compact polymorphic combinations are bounded contracts.

**Bulk eligibility and write lifecycle:**
- Files: `src/crud_views/lib/bulk/__init__.py`, `src/crud_views/static/crud_views/js/bulk.js`, `src/crud_views/templates/crud_views/snippets/bulk_toolbar.html`, `docs/reference/bulk_actions.md`.
- Why fragile: source admission, review and write-time re-resolution are distinct; copied templates can lose native submit identity/destination URL behavior.
- Safe modification: count selections before resolution, re-resolve through the scoped queryset before writes, and preserve eager toolbar eligibility and the documented `cv_form_valid` contract.
- Test coverage: `tests/test1/test_bulk_execution.py`, `tests/test1/test_bulk_flow.py`, `tests/js/bulk.test.js`, `examples/bootstrap5/bulk_selection/tests.py`.

**Theme configuration and diagnostic contracts:**
- Files: `src/crud_views/lib/data_prefix.py`, `src/crud_views/lib/js_config.py`, `src/crud_views/static/crud_views/js/adapters.js`, `src/crud_views/lib/access_trace_runner.py`, `src/crud_views/lib/access_trace_export.py`, `docs/reference/theme.md`, `docs/reference/manage.md`.
- Why fragile: copied templates must align with registries/configuration/adapter events; diagnostic schemas have versioned field/literal promises and traces use synthetic GETs with stubbed handlers.
- Safe modification: preserve config tags, absence-only fallbacks and placement precedence; supply adapters for different provider events. Keep trace recording at owning gates and update models/schema/docs together. Follow the finite theme inventories and public `get_icon_renderer` entry point rather than deep-importing internals.
- Test coverage: `tests/test1/test_stability_doc.py`, `tests/test1/test_data_prefix.py`, `tests/test1/test_js_config.py`, `tests/js/adapters.test.js`, `tests/test1/test_access_trace_contract.py`, `tests/test1/test_access_trace_grid.py`; arbitrary middleware/handler side effects and native provider behavior remain outside simulation evidence.

**Button emphasis is a presentation convention rather than an enforced invariant:**
- Files: `src/crud_views/lib/button_classes.py`, `docs/reference/buttons.md`, `docs/reference/theme.md`, `CHANGELOG.md`, `tests/test1/test_button_classes.py`, `tests/test1/test_card.py`, `tests/test1/test_action_menus_card.py`.
- Why fragile: stock card actions and menu toggles use outline classes, but theme/project and mode-specific overrides can change visual emphasis. The documented at-most-one-primary rule is not checked; semantic `primary` does not universally mean a filled button.
- Safe modification: preserve primary versus secondary card outlines, keep repeated list/card actions unfilled at rest, and treat bulk toolbar fill as the documented exception. Apply class changes through the location/slot table and review mode-specific overrides; native hover, focus and active fill remains Bootstrap behavior.
- Test coverage: default-table assertions, rendered card checks and action-menu golden fixtures cover stock classes. They do not prove arbitrary custom CSS, primary-action cardinality or native browser interaction states. Use consumer-specific visual evidence when changing those contracts.

**Documentation guards are deliberately bounded static contracts:**
- Files: `tests/test1/test_stability_doc.py`, `tests/test1/test_template_tag_catalogue.py`, `tests/test1/changelog.py`, `tests/test1/test_changelog.py`, `tests/docs_navigation.py`, `docs/migrating-1.0.md`, `CHANGELOG.md`.
- Why fragile: the API guard parses a finite declaration grammar, literal top-level `__all__` and imports in complete/incomplete fenced snippets. Plain imports validate module paths without tracing later attribute access. Migration navigation uses the publishing Markdown renderer to compare heading IDs, leading TOC entries and changelog fragments; recipe tests also depend on markers and headings.
- Safe modification: retain rejection/mutation tests when changing scanner syntax. Keep historical migration/changelog import exclusions explicit. Add each new migration H2 to the grouped leading TOC and preserve inbound anchors; run the docs-navigation check when moving sections. Do not claim these static checks execute documentation snippets or prove arbitrary Python data flow.
- Release sections: select the first level-two release body or an exact named release through `current_release_section`. Use the named form for historical migration assertions that must survive a newly opened development section. Keep mutation and heading-rename coverage.
- Test coverage: `tests/test1/test_stability_doc.py` covers blockquoted fences, malformed imports, export/policy mutations and exact exception boundaries; `tests/docs_navigation.py` covers missing fragments, missing TOC entries, empty inventories and duplicate/fenced headings.

**Check-ID inventory guards have a finite source grammar:**
- Files: `tests/test1/test_check_ids.py`, `docs/reference/check_ids.md`, `docs/development/stability.md`, `docs/migrating-1.0.md`.
- Why fragile: the nonexecuting AST reader supports explicit emission and forwarding forms and compares the source ID set with explicit reference rows. Unsupported expressions must extend the reader rather than silently disappear.
- Safe modification: preserve rejection of unresolved expressions and duplicate documented rows. An inventory match does not mechanically prove that distinct conditions never reuse an ID or that historical IDs were never reassigned; review meaning and silencing implications separately. Stable IDs must not be renumbered/reused; the icon-alias split has explicit migration guidance.
- Test coverage: mutation fixtures exercise missing/stale/hidden rows, callback connections, unsupported expressions, malformed documentation and policy clauses. Repeated literals alone do not establish collisions.

**Tutorial checkpoints are executable but deliberately bounded:**
- Files: `examples/bootstrap5/test_tutorial_checkpoints.py`, `docs/getting_started/tutorial-1-setup.md`, `docs/getting_started/tutorial-6-books.md`, `examples/bootstrap5/test_docs_sync.py`, `noxfile.py`.
- Why fragile: the runner accepts a fixed six-stage corpus, allowlisted paths and immediate fenced checkpoint bodies; replacements must represent the intended cumulative project state.
- Safe modification: update published checkpoint blocks with tutorial edits; retain six fresh projects, ordered migrations, package-origin assertions, per-child 60-second timeout diagnostics and the premature-detail mutation/clean recheck.
- Test coverage: isolated subprocess checks/migrations, rendered page/action behavior and data survival execute through the example matrix. This certifies marked checkpoints, not arbitrary Markdown fragments, shell walkthrough commands or browser interaction.

**Layout warning proves absence only in inspectable inheritance chains:**
- Files: `src/crud_views/lib/settings.py`, `docs/reference/templates.md`, `tests/test1/test_settings_checks.py`, `tests/test1/test_base_template_docs.py`.
- Why fragile: `crud_views.W111` inspects compiled Django block declarations without rendering. Dynamic, filtered or non-string parent expressions, non-Django backends and unreadable ancestors are inconclusive; absence of a warning does not prove block reachability or complete layout behavior.
- Safe modification: preserve literal-parent lookup through the selected engine and origin skip history, including relative and same-name inheritance. Preserve E100 for a missing initial layout and propagate initial syntax errors. Do not render templates or execute filters to make this bounded warning more exhaustive.
- Test coverage: the inheritance matrix covers cycles, missing/broken ancestors, inherited content, filtered-parent non-evaluation, backend exclusions, engine selection and idempotence; copied base/layout documentation is extracted and render-tested in `tests/test1/test_base_template_docs.py`.

## Scaling Limits

**Finite synchronous navigation trees:**
- Current capacity: full recursive construction/export with duplicate-ID/cycle validation; no published node-count or recursion-depth guarantee.
- Files: `src/crud_views_experimental/navigation/_resolver.py`, `docs/experimental/navigation.md`.
- Limit: async providers, automatic caches and deferred child loading are unsupported; consumed iterators are not rewound.
- Scaling path: return fresh finite iterables, batch reads and bound selection. Example query/fixture counts are not package capacity limits.

**Bulk actions are bounded default-database ORM operations:**
- Current capacity: `cv_bulk_max` defaults to 100 and counts candidate/excluded IDs before object resolution.
- Files: `src/crud_views/lib/bulk/__init__.py`, `docs/reference/bulk_actions.md`.
- Limit: single scalar primary keys/default database only; Resources, composite keys, automatic chunking and library-managed row locking are unsupported.
- Scaling path: tune the explicit cap alongside Django POST limits and write cost; use the documented application locking recipe when required. Do not silently broaden database/PK support.

## Dependencies at Risk

**Dependency compatibility evidence has a defined baseline:**
- Risk: the exact runtime-floor set is exercised on Python 3.12/Django 4.2.8; this does not prove every dependency minimum against every supported Python/Django combination or the separate example suite.
- Files: `pyproject.toml`, `noxfile.py`, `.github/workflows/tests.yml`, `docs/development/stability.md`.
- Impact: compatibility claims must distinguish the complete regular matrix from the exact-minima baseline. No broken declared minimum is established by this inspection.
- Migration plan: retain blocking `dependency-floors` CI, exact resolved-version checks, installed-distribution origin checks and complete `tests/` runs with recorder off/on. Keep the targeted crispy and manual Pydantic-report gates available; raise a floor only with concrete incompatibility evidence. Do not add speculative upper bounds.

**Bootstrap compatibility is tied to a reference target:**
- Risk: Bootstrap 5.3.3 is the frontend reference, not a tested minimum or a promise for every Bootstrap 5.x release.
- Files: `docs/development/stability.md`, `docs/reference/templates.md`, `.github/workflows/downstream.yml`, `tests/js/adapters.test.js`.
- Impact: alternative frontend versions/providers can differ in native event and focus behavior even when Python dependency-floor tests pass.
- Migration plan: obtain targeted browser evidence before claiming broader frontend compatibility and review advisory downstream results when adapters or copied markup change.

**Django collector internals:**
- Risk: deletion relies on internal `Collector` behavior.
- Files: `src/crud_views/lib/deletion.py`, `noxfile.py`, `pyproject.toml`.
- Impact: Django internal changes can affect batching, restriction closure or callback provenance. The matrix includes Django 4.2/5.2/6.0/6.1 and Python 3.12–3.15, skipping Django 4.2 on Python 3.14/3.15.
- Migration plan: retain installed-distribution deletion coverage and inspect internals when updating supported versions. No broken supported version is established by this map.

## Missing Critical Features

**No additional missing release contract established by this source inspection:**
- Problem: executable tutorial checkpoints, complete runtime-floor CI, finite theme/extension inventories, public icon-renderer lookup and stable check-ID policy/reference/guards are present. These are not missing-feature findings.
- Files: `examples/bootstrap5/test_tutorial_checkpoints.py`, `noxfile.py`, `.github/workflows/tests.yml`, `tests/test1/test_stability_doc.py`, `src/crud_views/lib/icons.py`, `tests/test1/test_check_ids.py`, `docs/development/stability.md`, `docs/reference/check_ids.md`.
- Blocks: source inspection alone cannot establish release-commit validation or publication readiness; keep those claims tied to actual test/build/browser/CI artifacts. Do not infer unfinished features from old planning labels.

## Test Coverage Gaps

**Database-specific concurrency:**
- What's not tested: concurrent writes on PostgreSQL, including bulk locking and workflow behavior at stricter isolation. The workflow conflict tests exercise stale instances and a controlled interleaving on SQLite, the configured backend for both aliases.
- Files: `tests/test1/conftest.py`, `tests/test1/test_workflow_concurrency.py`, `src/crud_views/lib/bulk/__init__.py`, `docs/reference/bulk_actions.md`, `docs/reference/workflow_view.md`.
- Risk: a transaction and fresh eligibility checks provide a narrower contract than locking. The opt-in workflow comparison checks the stored state and can miss same-state updates or an intervening return to the original state. Stricter isolation may raise a database serialization error.
- Priority: application-dependent. Add backend-specific evidence when changing database or isolation guarantees.

**Example crawler exercises a bounded browser surface:**
- What's not tested: delayed interactions, form submission and the full application state space. The crawler follows ordinary links in disposable authenticated example contexts.
- Files: `scripts/crawl_example.py`, `scripts/test_crawl_example_browser.py`, `tests/test1/test_crawl_example.py`.
- Risk: a complete crawl supports claims about visited pages and observed HTTP/JavaScript failures. It does not certify edit flows or interaction states. Incomplete runs have a distinct status and receipt.
- Priority: use the targeted browser controls and manual crawl when changing crawler behavior. Use focused interaction tests for behavior outside its scope.

**Downstream canaries are advisory; browser evidence is bounded:**
- What's not tested: universal native Tabler/CoreUI behavior, arbitrary copied themes or all browser/assistive-technology combinations.
- Files: `.github/workflows/downstream.yml`, `tests/browser/experimental-navigation.cjs`, `tests/js/adapters.test.js`, `docs/reference/theme.md`.
- Risk: theme jobs use `continue-on-error: true`; they run suites and record core/theme provenance but cannot block merging. jsdom/browser harnesses certify their exercised scenarios only.
- Priority: review advisory outcomes and obtain consumer-specific browser evidence when changing adapters/copied markup. The canary is implemented; missing canary coverage is not a current finding.

**Mapping is source inspection, not fresh verification:**
- What's not tested: this refresh does not rerun core/example matrices, floors, JavaScript/browser suites, builds or remote CI.
- Files: `noxfile.py`, `.github/workflows/tests.yml`, `.github/workflows/js.yml`, `.github/workflows/downstream.yml`.
- Risk: implemented safeguards and test definitions demonstrate intended coverage, not their execution result at this revision.
- Priority: attach revision/environment/artifact evidence to completion and release claims; run only checks appropriate to the actual change.

---

*Concerns audit: 2026-12-21*
