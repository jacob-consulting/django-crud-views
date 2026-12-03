---
last_mapped_commit: 03033f3a7d3164d1d09f435daa7310d324021b6a
last_mapped_at: 2026-12-03
---
<!-- refreshed: 2026-12-03 -->
# Codebase Concerns

**Analysis Date:** 2026-12-03

## Tech Debt

**Quality evidence and approved maintenance boundaries:**
- Issue: scanner dispositions, runtime verification and project acceptance have distinct evidence and revision scopes; an open tracking issue is not proof of unresolved source findings.
- Files: `.planning/ROADMAP.md`, `.planning/phases/06.59-resolve-all-sonarqube-findings-before-phase-07-426/06.59-COMPLETION.md`, `.planning/phases/06.59-resolve-all-sonarqube-findings-before-phase-07-426/06.59-VERIFICATION.md`.
- Impact: all 1,139 canonical findings are terminal (1,011 FIXED, 100 individually approved Accept, 28 FALSE-POSITIVE), with 82 aliases reconciled and zero hotspots. The published `c0d54fa9` main analysis has a passing gate and reliability/security A; the goal verification passes 29/29. Issue #426 remains open and Phase 07 is not started. Approved non-actionable dispositions are not an unfixed defect backlog.
- Fix approach: preserve individual rationale, source/test evidence and public behavior when editing these areas. Keep completion evidence linked from the Phase 07 prerequisite; do not broaden cleanup solely to satisfy stylistic preferences. Maintainability is a hard constraint in `CLAUDE.md`.

**Frontend test configuration loader notice:**
- Issue: `vitest.config.js` uses ESM syntax while Vite loads this unchanged configuration as CommonJS and warns about its future default native loader.
- Files: `vitest.config.js`, `.planning/phases/06.59-resolve-all-sonarqube-findings-before-phase-07-426/deferred-items.md`, `.planning/phases/06.59-resolve-all-sonarqube-findings-before-phase-07-426/06.59-COMPLETION.md`.
- Impact: a future loader change can require configuration migration. Current acceptance records 584 passing JavaScript tests; the notice is not a failing frontend gate.
- Fix approach: migrate the config module format when updating the runner. Existing jsdom document-navigation notices are environment diagnostics, not established product failures.

**Placeholder reporting command:**
- Issue: `crud_views_show` advertises a report but `handle()` contains only `pass`.
- Files: `src/crud_views/management/commands/crud_views_show.py`.
- Impact: invoking the command produces no report.
- Fix approach: implement a bounded report or remove the placeholder command; keep this distinct from the implemented `cv_manage_view` and `cv_access` commands.

**Large shared modules and MRO-sensitive authorization:**
- Issue: registration, dispatch, navigation and configuration share central classes; Guardian adds cooperating mixins.
- Files: `src/crud_views/lib/view/base.py`, `src/crud_views/lib/viewset/__init__.py`, `src/crud_views/lib/views/manage.py`, `src/crud_views_guardian/lib/mixins.py`, `src/crud_views_guardian/lib/views.py`, `src/crud_views/templatetags/crud_views.py`.
- Impact: local changes have broad rendering/request regression surfaces and require tracing multiple owners.
- Fix approach: extract cohesive responsibilities only for a demonstrated maintenance need. Preserve proven public paths and the developer-maintainability constraint in `CLAUDE.md` and `superpowers/notes/2026-11-04-opt-in-url-helper-decision.md`.

**Assertions enforce configuration preconditions:**
- Issue: some invalid configuration/caller inputs are rejected with assertions, which optimized Python removes.
- Files: `src/crud_views_polymorphic/lib/utils.py`, `src/crud_views_workflow/lib/mixins.py`, `src/crud_views/lib/formsets/formsets.py`, `src/crud_views/lib/view/base.py`.
- Impact: invalid configurations may fail later or less clearly under `python -O`; no authorization bypass is established.
- Fix approach: use explicit exceptions or system checks for public configuration contracts when changing these paths; keep assertions for internal invariants.

**Startup configuration and process-global registries:**
- Issue: settings defaults capture Django configuration at import; theme prefix, namespace and placement registration keeps process-global values.
- Files: `src/crud_views/lib/settings.py`, `src/crud_views/lib/data_prefix.py`, `src/crud_views/lib/js_config.py`, `src/crud_views/templatetags/crud_views.py`.
- Impact: runtime settings changes/test overrides do not uniformly refresh captured state. Per-request theme switching is outside the startup-only contract.
- Fix approach: register at startup, preserve validation before assignment and snapshot copying, and restore registry state in tests. Do not broaden semantics without a concrete application need.

**Experimental navigation has a separate settings lifetime:**
- Issue: experimental navigation deliberately reads raw settings on lookup or operation, while core settings and theme registries retain their startup contracts.
- Files: `src/crud_views_experimental/navigation/_integration.py`, `src/crud_views_experimental/navigation/_diagnostics.py`, `src/crud_views/lib/settings.py`, `docs/experimental/navigation.md`.
- Impact: runtime overrides cannot be assumed to refresh every subsystem uniformly. Navigation defaults also persist in a module registry; re-registering a different declaration under an existing name raises.
- Fix approach: retain explicit startup registration and restore registry state in tests. Preserve call-time `CRUD_VIEWS_NAVS` and diagnostics behavior without generalizing it to unrelated settings.

**Example translation occurrence metadata:**
- Issue: some German catalogue occurrence references for formset views do not identify the current literal call sites.
- Files: `examples/bootstrap5/locale/de/LC_MESSAGES/django.po`, `examples/bootstrap5/formsets/views.py`, `.planning/phases/06.59-resolve-all-sonarqube-findings-before-phase-07-426/deferred-items.md`.
- Impact: translators can follow stale source locations; this does not establish incorrect translated text or a failed catalogue test.
- Fix approach: refresh occurrence metadata with the existing translation tooling when maintaining that catalogue; preserve messages and compiled output unless an actual translation change is intended.

## Known Bugs

**Boolean detail values lack a text alternative:**
- Symptoms: true/false values render only a decorative icon; the Answered value has no text alternative in the question-only navigation demo detail.
- Files: `src/crud_views_object_detail/templates/crud_views_object_detail/types/default/boolean.html`, `.planning/phases/06.57-document-and-demonstrate-an-explicit-navigation-root-on-a-fl/06.57-UI-REVIEW.md`.
- Trigger: render a true/false property through the default boolean template. The phase UI review confirms the generated icon is `aria-hidden`; this map also confirms that the template supplies no boolean text. Null renders a dash.
- Workaround: use a bounded template override supplying translated text alongside the icon. Bind true, false and null accessibility behavior when changing the shared renderer. This is nonblocking follow-up F6, not an open Phase 06.57 acceptance criterion.

**Example Campaign queryset lacks deterministic pagination ordering:**
- Symptoms: the all-feature catalogue rendering test emits Django's `UnorderedObjectListWarning` for Campaign pagination.
- Files: `examples/bootstrap5/workflow/models.py`, `examples/bootstrap5/workflow/views.py`, `.planning/phases/06.59-resolve-all-sonarqube-findings-before-phase-07-426/deferred-items.md`.
- Trigger: paginate the example workflow Campaign queryset without an explicit table sort; neither model Meta nor the list view declares stable default ordering.
- Workaround: select an explicit table sort; a bounded follow-up can add deterministic default ordering. Current deferred evidence records five warnings in a passing 100-test/94-subtest catalogue run; no pagination failure is established by this map.

**Invalid polymorphic content-type selection:**
- Symptoms: nonexistent IDs raise `ContentType.DoesNotExist`; a resolved model without a configured form raises `ValueError`. The latter message uses `self.object.__class__`, which can name `NoneType` during create.
- Files: `src/crud_views_polymorphic/lib/utils.py`, `src/crud_views_polymorphic/lib/create.py`, `src/crud_views_polymorphic/lib/create_select.py`.
- Trigger: directly request polymorphic create with an unknown or unconfigured content-type ID. This is a source-observed error path, not a fresh runtime reproduction in this map.
- Workaround: use selector-generated URLs. When fixing, convert invalid selections to a deliberate 404 or form error and name the resolved model.

## Security Considerations

**Experimental navigation providers own selection and ordinary-URL authorization:**
- Risk: providers can select data outside an application's tenant or visibility scope. Ordinary URLs without explicit `permission` have no inferred CRUD authorization; source aggregates can include rows whose destinations are removed.
- Files: `src/crud_views_experimental/navigation/_resolver.py`, `src/crud_views_experimental/navigation/_routes.py`, `docs/experimental/navigation.md`, `examples/bootstrap5/navigation_demo/navigation.py`.
- Current mitigation: explicit registered CRUD destinations use the public checker. Denied leaves disappear; denied parents become URL-free groups or pruned branches. Literal URLs reject unsafe schemes, protocol-relative paths, backslashes and control characters. Labels and JSON metadata lose upstream HTML-safe trust. Export and HTML consume the same filtered result. System checks inspect declaration shape without executing providers, consuming custom iterables or importing dotted declarations. The flat example in `examples/bootstrap5/navigation_demo/views.py` requires both owner-source grants before resolving its tree; a question grant alone admits only detail. Its provider selects page rows by the explicit root PK and prefetches scoped questions. Phase 06.57 security verification records zero open threats in `.planning/phases/06.57-document-and-demonstrate-an-explicit-navigation-root-on-a-fl/06.57-SECURITY.md`.
- Recommendations: scope provider queries before building nodes and choose safe aggregate semantics in the application. Keep destination gates authoritative; the documented anonymous Guardian list-link exception can still lead to login. Use `json_script` and `textContent` for passive JSON consumers. A saved result is a detached snapshot: explicitly resolve again when current permissions must be reflected. These are documented extension boundaries, not established package leaks.

**Link eligibility differs from destination authorization:**
- Risk: applications can mistake a visible/hidden link for proof of endpoint authorization.
- Files: `src/crud_views/lib/link_access.py`, `src/crud_views/lib/view/base.py`, `src/crud_views_guardian/lib/mixins.py`, `docs/reference/link_access.md`, `docs/reference/guardian.md`.
- Current mitigation: public `check_link_access` validates target, own-object presence/type and finite list/tuple ancestry before delegation. Shared checks apply known higher gates, immediate-parent/provider checks, own permission and then state. Ordinary checks neither discover unknown ancestors nor cache permission/state decisions. Generated non-active breadcrumb container/object items use this shared check against their exact registered destination and strip denied URL data. Destination requests enforce independent permission/queryset restrictions.
- Public API boundary: compatible unsaved objects and partial higher ancestry are accepted. Validation establishes type/presence, not membership, queryset access or request authorization; unknown higher levels stay unchecked, and a missing immediate parent denies. The public checker supplies no rendering view, so rendering-view-dependent hooks can differ from package buttons. These limits are intentional and documented in `docs/reference/link_access.md`.
- Accepted boundary: ordinary nested parent-only non-create links still call `cv_has_access`; a `PermissionRequired` base can hide a link whose parent-only request is allowed. Cancel deliberately omits that hook, including custom overrides, and retains higher/immediate gates and state. Actual Cancel retains bounded parent lookup; ordinary links do not acquire that lookup. These are documented decisions, not defects.
- Recommendations: use the public full checker for custom Python links, retaining independent endpoint authorization. Test rendered eligibility and direct destination responses together. Preserve object/parent argument separation and gate-before-hook/state ordering in `tests/test1/test_public_link_access.py`, `tests/test1/test_link_access.py`, `tests/test1/test_link_consumers.py`, `tests/test1/test_link_cancel.py`, and `tests/test1/test_guardian_composition.py`.

**Project-owned breadcrumb items and Guardian identity configuration:**
- Risk: prefix items and replacement builders are application-owned; access checks on generated items do not establish authorization for project-added URLs. A configured Guardian anonymous identity must exist when object checking reaches it.
- Files: `src/crud_views/lib/breadcrumb.py`, `src/crud_views_guardian/lib/mixins.py`, `docs/reference/breadcrumb.md`, `docs/reference/guardian.md`, `tests/test1/test_breadcrumb_access.py`.
- Current mitigation: generated non-active items lose their URLs on permission or state denial. Disabled anonymous identity (`ANONYMOUS_USER_NAME = None`) denies object access without constructing a checker after any enabled global-permission fallback. Missing configured identities and reached hook errors propagate deliberately. Active self items retain their URL data while the stock template renders them as text.
- Recommendations: check project-owned prefixes and items added by overrides explicitly. Preserve the distinction between disabled anonymous identity, missing configured identity, authenticated actors and custom hook errors; these are covered contracts, not confirmed unresolved defects.

**Guardian grant lifetime follows the supplied user object:**
- Risk: a retained user can retain positive or negative grants after direct/group permission changes; `refresh_from_db()` does not reset permission caches.
- Files: `src/crud_views_guardian/lib/permissions.py`, `docs/reference/guardian.md`, `tests/test1/test_guardian_checker.py`, `tests/test1/test_workflow_review.py`.
- Current mitigation: fresh normal requests use fresh users; destination permission/state decisions remain independent. Workflow refusal reload and retained-user boundaries are documented and tested.
- Recommendations: preserve fresh-request revocation semantics; applications retaining users across authorization changes must account for cache lifetime.

**Resource scoping and external writes are application-owned:**
- Risk: a Resource implementation that ignores parent URL kwargs can return unscoped remote data; Django transactions cannot roll back external writes.
- Files: `src/crud_views/lib/resource.py`, `docs/reference/request_lifecycle.md`.
- Current mitigation: `ResourceViewMixin` explicitly assigns parent filtering to the application and defaults `cv_atomic` to false.
- Recommendations: scope source reads and authorization in Resource implementations; design compensation for external writes when needed. This is an extension contract, not a confirmed package leak.

**Demo deployment and diagnostic access are bounded examples:**
- Risk: a successful package release or local test does not establish a hosted upgrade, persistent demo data, or safe production account provisioning.
- Files: `render.yaml`, `.github/workflows/demo.yml`, `docs/getting_started/demo.md`, `examples/bootstrap5/project/settings.py`.
- Current mitigation: the Render service is a free example with automatic deployment disabled in its blueprint. The workflow binds deployment to a commit, rejects failed/unexpected deployment states, bounds polling, and smoke-checks login plus absence of admin. The guide explicitly documents transient data, wake-up delay, public demo accounts and restricted diagnostic grants.
- Recommendations: use application-owned production settings and identity provisioning. Treat hosted revision and login/admin smoke checks as separate from full feature certification; retain fail-closed deployment polling. No remote deployment or upgrade is established by this map.

## Performance Bottlenecks

**Every explicit experimental resolution builds a complete tree:**
- Problem: providers, label coercion, access checks and retained-node metadata execute again on another resolution; application hooks can add per-node queries.
- Files: `src/crud_views_experimental/navigation/_resolver.py`, `src/crud_views_experimental/navigation/_diagnostics.py`, `tests/test1/test_experimental_navigation_costs.py`, `tests/test1/test_experimental_navigation_access.py`, `docs/experimental/navigation.md`.
- Cause: resolution intentionally has no implicit request/cross-request cache or deferred child loading. Diagnostics count synchronous work inside each operation; earlier owner reads are outside scope and nested measurements overlap. Async/cross-thread attribution is unsupported.
- Improvement path: batch joins/prefetches in application providers and explicitly reuse one resolved result for rendering/export. Do not equate fixture query counts with HTTP latency or all-page query budgets. Saved stock-result consumers avoid re-running providers, access and hooks; custom templates can query during render.

**Delete preview limit bounds display after inspection:**
- Problem: a small preview cap does not bound cascade collection work.
- Files: `src/crud_views/lib/views/delete.py`, `src/crud_views/lib/deletion.py`, `tests/test1/test_delete_preview_limit.py`.
- Cause: deletion inspection and permission filtering run before preview row selection.
- Improvement path: profile real cascades before designing separately bounded inspection. Preserve the documented display-only cap.

**Navigation still executes destination hooks:**
- Problem: grant reuse reduces SQL but does not remove independent permission/state calls or certify customer latency.
- Files: `src/crud_views_guardian/lib/permissions.py`, `src/crud_views/lib/link_access.py`, `src/crud_views/lib/navbar.py`, `src/crud_views/lib/breadcrumb.py`, `tests/test1/test_guardian_checker_costs.py`, `tests/test1/test_navbar_costs.py`, `tests/test1/test_breadcrumb_costs.py`.
- Cause: custom destination hooks/backends and object labels can add work outside the published fixture budgets. Breadcrumb context construction runs checks even for fragments that omit its markup; an explicit `cv_breadcrumb_get()` rebuild also repeats decisions.
- Improvement path: preserve exact fixture/category budgets and profile actual pages before broader prefetching. Use the memoized `cv_breadcrumb()` accessor for repeated consumption; guarded breadcrumb construction reuses ancestor instances without additional ancestor-row reads, while a direct builder retains its scoped label lookups. Do not turn grant reuse into permission/state decision caching or equate zero ancestor reads with zero permission SQL.

## Fragile Areas

**Stock tree visual defaults, Bootstrap utilities and theme ownership:**
- Files: `src/crud_views_experimental/static/crud_views_experimental/navigation/navigation.css`, `src/crud_views_experimental/apps.py`, `docs/reference/theme.md`, `docs/reference/buttons.md`, `docs/migrating-1.0.md`, `tests/browser/experimental-navigation.cjs`, `tests/browser/experimental-navigation.test.cjs`.
- Why fragile: visual defaults use whole-selector `:where(...)` so earlier ordinary theme classes win, while structural grid placement, wrapping, focus visibility and the narrow-depth clamp retain protected selectors. Bootstrap utilities also contribute defaults: the list slot includes `mb-0`, the toggle slot includes `p-2`, and the ordinary group slot includes `fw-medium text-decoration-underline`. The ancestor `link-section` slot independently owns its underline.
- Safe modification: preserve the structural/visual split and existing class slots. Replace the complete toggle/group class string when taking ownership; omit conflicting stock utilities and coordinate toggle size with the row gutter. Do not remove the ancestor underline merely to test an ordinary group. Keep the bounded existing-class approach rather than adding settings, variables, templates or resolver behavior without a demonstrated requirement; `superpowers/notes/2026-12-02-tabler-navigation-findings.md` records that maintainability decision and the separately deferred/declined downstream requests.
- Test coverage: `.planning/phases/06.58-make-stock-experimental-navigation-tree-styles-easier-for-th/06.58-UI-REVIEW.md` records 24/24 with zero findings, isolated stock/earlier-theme Chromium measurements at 1280px and 320px, stock baseline equality, keyboard operation and retained narrow/deep/fallback coverage. `.planning/phases/06.58-make-stock-experimental-navigation-tree-styles-easier-for-th/06.58-SECURITY.md` closes all five threats; `.planning/phases/06.58-make-stock-experimental-navigation-tree-styles-easier-for-th/06.58-VERIFICATION.md` passes 9/9. No unresolved tree-style override defect is established; arbitrary downstream palettes and assistive technologies remain outside that evidence.

**Explicit-root flat navigation and saved-result consumption:**
- Files: `examples/bootstrap5/navigation_demo/views.py`, `examples/bootstrap5/navigation_demo/navigation.py`, `examples/bootstrap5/navigation_demo/templates/navigation_demo/crud_base.html`, `examples/bootstrap5/navigation_demo/tests.py`, `docs/experimental/navigation.md`.
- Why fragile: an explicit owner root scopes the provider, while the real current view selects flat versus nested destinations and active identity. Source-data authorization, destination authorization and detail admission are separate responsibilities. Resolving again in the shared shell would repeat provider/access work.
- Safe modification: retain eager owner loading, both source grants before resolution, the real request/view, one saved result for render/export, empty flat question ancestry and nearest-first nested ancestry. Preserve nested unanswered-question update targets and independently checked same-record Open flat detail links. Keep question-only detail free of owner heading, owner navigation, sidebar and export.
- Test coverage: the example tests cover real nested/flat requests, missing-source grants, provider call counts, followed sibling URLs and owner isolation. `.planning/phases/06.57-document-and-demonstrate-an-explicit-navigation-root-on-a-fl/06.57-UAT.md` records complete acceptance, 2/2 passed with zero pending, blocked or reported issues. Verification frontmatter is passed; earlier pending visual/recipe prose in verification or summaries must not be interpreted as a current blocker.

**Nonblocking presentation recommendations:**
- Files: `examples/bootstrap5/navigation_demo/templates/navigation_demo/crud_base.html`, `examples/bootstrap5/project/features.py`, `examples/bootstrap5/navigation_demo/static/navigation_demo/navigation.css`, `src/crud_views_object_detail/templates/crud_views_object_detail/layouts/split-card/group.html`, `.planning/phases/06.57-document-and-demonstrate-an-explicit-navigation-root-on-a-fl/06.57-UI-REVIEW.md`.
- Why fragile: repeated Question answer headings/paragraphs and a long introduction compete with detail content on narrow screens; selected-tree colors use hardcoded literals; a property-group end divider persists after stacking. These are source/render evidence in F1, F2, F3 and F5, not inferred dark-theme failures. The fifth remaining recommendation, F6, is the boolean text-alternative issue above.
- Safe modification: handle these as bounded presentation follow-ups, keeping route-comparison discovery and accepted responsive structure. Use theme variables for selected-state styling, scope dividers to their intended layout and review the introduction/heading copy in the demo. F4 compatibility-note spacing is fixed with unconditional `mt-3`; do not reopen it as outstanding.
- Test coverage: `.planning/phases/06.57-document-and-demonstrate-an-explicit-navigation-root-on-a-fl/06.57-UAT.md` accepts both visual and recipe checks. The UI review records five remaining nonblocking recommendations, with desktop/narrow Chromium evidence and explicit limits; no tablet, dark-theme or assistive-technology matrix is established.

**Current UI preservation has advisory limitations:**
- Files: `examples/bootstrap5/project/features.py`, `examples/bootstrap5/project/templates/project/example_about.html`, `examples/bootstrap5/navigation_demo/static/navigation_demo/navigation.css`, `examples/bootstrap5/navigation_demo/templates/navigation_demo/node_content.html`, `.planning/phases/06.59-resolve-all-sonarqube-findings-before-phase-07-426/06.59-UI-REVIEW.md`.
- Why fragile: the mobile introduction occupies much of the first screen; fixed active-state colors increase downstream override work; nested status text compounds relative font sizes to approximately 12.25px.
- Safe modification: preserve accepted defaults during equivalent cleanup. Address copy density, semantic demo colors or explicit status sizing only as bounded presentation work with mobile and bilingual reflow checks.
- Test coverage: the scoped preservation review is 20/24 with no blocker or demonstrated phase UI regression. It verifies existing browser receipts and selected screenshots, not fresh human accessibility acceptance. These advisory findings are outside the completed Sonar remediation criteria.

**Experimental app opt-in and distribution ownership:**
- Files: `src/crud_views_experimental/apps.py`, `src/crud_views_experimental/templatetags/crud_views_experimental_navigation.py`, `src/crud_views_experimental/templates/crud_views_experimental/navigation/`, `src/crud_views_experimental/static/crud_views_experimental/navigation/`, `scripts/check_navigation_dist.py`, `tests/test1/test_experimental_navigation_inventory.py`.
- Why fragile: Python declarations, Django app installation, checks, tags, template/static discovery and archive ownership must remain aligned. The stable core is not the owner of the experimental navigation integration.
- Safe modification: preserve explicit `crud_views_experimental` installation and imports under `crud_views_experimental.navigation`; retain inert declarations and clear opt-in diagnostics. Update inventory, archives, docs and examples together when changing the experimental surface.
- Test coverage: app ownership and opt-in acceptance are complete in `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-VERIFICATION.md` (24/24). No unresolved ownership or removed-path compatibility requirement is inferred.

**Shared modal has an accepted accessible-name limitation:**
- Files: `src/crud_views/templates/crud_views/modal/shell.html`, `src/crud_views/templates/crud_views/modal/content.html`, `src/crud_views/static/crud_views/js/modal.js`, `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-UAT.md`, `.planning/phases/06.56-give-experimental-features-their-own-django-app-and-clarify/06.56-UI-REVIEW.md`.
- Why fragile: the inherited modal shell does not associate its visible title with an accessible dialog name. Help content, focus restoration, direct URLs and draft preservation have separate behavior and evidence.
- Safe modification: preserve the accepted behavior; any naming follow-up should bind a unique visible title through the shared modal lifecycle and validate reuse/replacement, Close and Escape. Do not reopen this as a failed Phase 06.56 criterion.
- Test coverage: human UAT is accepted 3/3, explicitly including the inherited unnamed-dialog limitation. Universal assistive-technology certification is not implied. Example Preview/Workflow/History heading hierarchy uses the configured heading slots and is accepted.

**Experimental navigation identity, scope and startup boundaries:**
- Files: `src/crud_views_experimental/navigation/_identity.py`, `src/crud_views_experimental/navigation/_routes.py`, `src/crud_views_experimental/navigation/_integration.py`, `src/crud_views_experimental/navigation/__init__.py`.
- Why fragile: entity activity, containing-section activity and exact destination pages are distinct. Identity uses saved PK, declared model, database alias and complete ordered ancestry. Registration/construction must remain safe before Django settings and app setup.
- Safe modification: retain explicit route coordinates, no relationship discovery, no missing-scope wildcard and no current-path resolve fallback. Keep operational imports local and unused attachments inert. Respect experimental compatibility across settings, tags, templates, class slots, assets and check IDs, not just Python imports. Minor experimental breaking changes require changelog and migration guidance; patch compatibility remains promised.
- Test coverage: `tests/test1/test_experimental_navigation_identity.py`, `tests/test1/test_experimental_navigation_registry.py`, `tests/test1/test_experimental_navigation_preservation.py`, `tests/test1/test_experimental_navigation_inventory.py`, `tests/test1/test_experimental_navigation_checks.py`, `tests/test1/test_experimental_navigation_docs.py`. Unsupported inheritance-PK translation and identical independent mount scopes are explicit limits in `docs/experimental/navigation.md`.

**Native deletion adaptation and trusted preview extensions:**
- Files: `src/crud_views/lib/deletion.py`, `src/crud_views/lib/views/delete.py`, `tests/test1/test_polymorphic.py`, `tests/test1/test_delete_preview_limit.py`.
- Why fragile: `_DeleteCollector.collect()` adapts Django's internal collector across supported Django releases. Preview inspection, trusted boundary contributions, native protection and custom deletion side effects have distinct semantics.
- Safe modification: preserve upstream batching/dependencies and compare collector behavior when changing Django support. Keep custom callback failures distinct from native pre-write blockers; a callback failure must not report a completed deletion as blocked. Preview completeness depends on extension declarations.
- Test coverage: deletion and polymorphic tests exercise preview limits, custom overrides and protection provenance; they do not establish arbitrary external callback rollback or stronger database-concurrency guarantees.

**Ancestor resolution and link/request composition:**
- Files: `src/crud_views/lib/ancestors.py`, `src/crud_views/lib/ancestor_db.py`, `src/crud_views/lib/ancestor_policy.py`, `src/crud_views/lib/link_access.py`, `src/crud_views_guardian/lib/ancestors.py`, `src/crud_views_guardian/lib/mixins.py`.
- Why fragile: actor admission, provider, database alias, MRO and known-ancestry alignment interact. Unknown ancestor holes must stay at their declared levels.
- Safe modification: preserve missing-immediate-parent denial, supplied-ancestry-only ordinary checks and independent endpoint enforcement. Keep create hook context bound to its own ViewSet and preserve explicit Cancel actor/request semantics.
- Test coverage: `tests/test1/test_ancestor_*.py`, `tests/test1/test_link_*.py`, `tests/test1/test_public_link_access.py`, `tests/test1/test_guardian_child_link_visibility.py`, and `tests/test1/test_authorization_matrix.py` cover supported contracts; arbitrary downstream overrides remain uncertified.

**Public link API compatibility:**
- Files: `src/crud_views/lib/link_access.py`, `docs/reference/link_access.md`, `docs/development/stability.md`, `tests/test1/test_public_link_access.py`, `tests/test1/test_link_access_docs.py`.
- Why fragile: enum truthiness, argument validation and parent/own/state ordering are public promises. Input errors and reached-gate errors share `ImproperlyConfigured`; only public caller-input diagnostics have the `check_link_access` prefix. Private outcome strings are not a serialization API.
- Safe modification: preserve names, signature, three results, boolean behavior, validation cases and gate ordering. Keep database-gate placement, denial-versus-configuration-error ordering and message wording beyond the input prefix distinguished as current behavior that can change in a minor release. Reached hook exceptions must propagate.
- Test coverage: public tests exercise compatible subtypes, unsaved objects, malformed containers, missing parents, ancestor holes, no domain lookups, absent membership validation, error propagation and ordinary/Guardian composition; docs tests execute extracted examples. No universal downstream hook or zero-auth-query guarantee is established.

**Generated breadcrumb target context and memoization:**
- Files: `src/crud_views/lib/breadcrumb.py`, `src/crud_views/lib/link_access.py`, `docs/reference/breadcrumb.md`, `tests/test1/test_breadcrumb_access.py`, `tests/test1/test_breadcrumb_costs.py`.
- Why fragile: each generated destination has its own object and nearest-first ancestry, which differ from the rendering page's context. Labels and access checks must use the same resolved ancestor instances. The active item and project-owned prefixes have deliberately different checking rules.
- Safe modification: preserve exact target registration, `None` own objects for collections, destination-aligned ancestry and same-ViewSet-only rendering context. Keep denied items title-only before late URL resolution, eager context construction and per-view accessor memoization. Propagate reached configuration/hook exceptions rather than turning them into denials.
- Test coverage: ordinary and Guardian permission/state denial, higher gates, routing variants, active/prefix exemptions, disabled/configured anonymous identities, direct-builder scoping, no additional guarded ancestor reads and repeated-accessor costs have focused tests. Arbitrary replacement builders and expensive application hooks remain project-owned.

**Exact ViewSet registration and Guardian supplied-parent resolution are bounded contracts:**
- Files: `src/crud_views/lib/viewset/__init__.py`, `src/crud_views_guardian/lib/mixins.py`, `tests/test1/test_guardian_child_link_visibility.py`, `tests/test1/test_guardian_vocabulary.py`, `docs/reference/guardian.md`.
- Why fragile: registration and nested create authorization depend on exact declared classes, concrete-compatible parent instances, and the distinction between an explicit parent and an own child object. Proxy models, concrete representations, self-referential foreign keys, and many-to-many nesting each have deliberately different resolution rules.
- Safe modification: preserve exact-class registration; when a parent is supplied, check that concrete-compatible instance directly before bounded own-child FK resolution. Keep M2M own-child inputs denied when no URL parent identifies which related object supplies authority. These are documented compatibility boundaries, not bugs or invitations to broaden inference.
- Test coverage: concrete/proxy, supplied-parent, self-FK, and M2M behavior is covered by the Guardian tests and the examples in `docs/reference/guardian.md`; retain those cases together when changing registration or ancestor resolution.

**Nested formsets and conditional activation:**
- Files: `src/crud_views/lib/formsets/formsets.py`, `src/crud_views/lib/formsets/render_tree.py`, `src/crud_views/lib/formsets/compact.py`, `src/crud_views/lib/conditional/group.py`, `src/crud_views/lib/conditional/queryset.py`, `src/crud_views/static/crud_views/js/formset.js`, `src/crud_views/static/crud_views/js/toggle.js`.
- Why fragile: management indexes, save order, server activation, browser cloning and hidden validation feedback must agree.
- Safe modification: cover GET, invalid POST, deletion, nested indexes and fragment lifecycle together. Keep compact metadata query-free/index-independent and native selected-object validation authoritative.
- Test coverage: `tests/test1/test_formsets*.py`, `tests/test1/test_conditional_*.py`, `tests/js/formset.test.js`, `tests/js/toggle.test.js`, `tests/js-integration/formset.test.js`. Arbitrary custom widgets and compact polymorphic forms remain bounded by `docs/reference/formsets.md`.

**Bulk admission and write lifecycle:**
- Files: `src/crud_views/lib/bulk/__init__.py`, `src/crud_views/templates/crud_views/snippets/bulk_toolbar.html`, `src/crud_views/templates/crud_views/tags/button/bulk.html`, `src/crud_views/static/crud_views/js/bulk.js`, `docs/reference/bulk_actions.md`.
- Why fragile: source selection, review and execution have separate checks; execution re-resolves and revalidates identifiers inside its transaction. Copied templates must retain native submit identity and destination URL semantics.
- Safe modification: preserve selection limits before resolution, fresh scoped resolution before writes and the `cv_form_valid` override contract. Keep toolbar eligibility eager in `get_context_data()` so template evaluation cannot swallow hook errors.
- Test coverage: `tests/test1/test_bulk_*.py`, `tests/js/bulk.test.js`, `examples/bootstrap5/bulk_selection/tests.py`. Default-database/single-field-PK support is a deliberate boundary.

**Theme configuration and copied templates:**
- Files: `src/crud_views/lib/data_prefix.py`, `src/crud_views/lib/js_config.py`, `src/crud_views/static/crud_views/js/adapters.js`, `src/crud_views/templates/crud_views/shared/js.html`, `docs/reference/theme.md`.
- Why fragile: startup registrations, copied config, class keys and provider lifecycle events must align.
- Safe modification: retain `cv_config`/`cv_const_js`, absence-only prefix/namespace fallback and explicit trigger placement precedence. Providers with different lifecycle event names must supply their own adapter.
- Test coverage: `tests/test1/test_data_prefix.py`, `tests/test1/test_js_config.py`, `tests/js/adapters.test.js`, `tests/js/object-detail-tabs.test.js`; stub/jsdom evidence does not establish native third-party browser behavior.

**Access-trace simulation and JSON compatibility:**
- Files: `src/crud_views/lib/access_trace.py`, `src/crud_views/lib/access_trace_runner.py`, `src/crud_views/lib/access_trace_export.py`, `src/crud_views/lib/manage_report.py`, `src/crud_views/management/commands/cv_access.py`, `docs/reference/manage.md`.
- Why fragile: traces record decisions at owning gates and dispatch a synthetic GET with a stubbed handler. Public schema field names/literals are consumer compatibility surface.
- Safe modification: record new supported gates at their owner; retain default-off tracing and its bounded simulation contract. Change output models, schema and docs together.
- Test coverage: `tests/test1/test_access_trace*.py`, `tests/test1/test_access_trace_grid.py`, `tests/test1/test_manage_command_docs.py`; arbitrary middleware/custom side effects are outside simulation scope.

## Scaling Limits

**Finite synchronous navigation trees:**
- Current capacity: complete recursive tree construction and export, with duplicate-ID and cycle validation but no published node-count budget.
- Files: `src/crud_views_experimental/navigation/_resolver.py`, `docs/experimental/navigation.md`.
- Limit: applications must supply finite synchronous iterables. Consumed generators are not rewound; async providers, automatic tree caches and deferred child loading are unsupported. No maximum supported recursion depth is promised.
- Scaling path: bound selection in providers and return fresh iterables. The example's 12-page/144-question fixture is evidence for its provider batching, not a package-wide capacity limit.

**Resource materialization and lookup:**
- Current capacity: `cv_get_items()` returns a full plain list; default `cv_get_item()` scans it.
- Files: `src/crud_views/lib/resource.py`.
- Limit: O(n) lookup/full-read memory; no fixed maximum size is enforced.
- Scaling path: override source-native key lookup. Add pagination only for a demonstrated large-collection requirement.

## Dependencies at Risk

**Django collector internals:**
- Risk: deletion adapts internal Django collector behavior rather than relying solely on public APIs.
- Files: `src/crud_views/lib/deletion.py`, `noxfile.py`.
- Impact: Django internal changes can affect native batching, restricted-object closure and custom-callback provenance even when public deletion APIs remain unchanged.
- Migration plan: compare collector behavior and retain deletion regression coverage when changing the supported Django matrix. No broken supported version is established by this map.

**Wide declared compatibility surface:**
- Risk: Python >=3.12, Django >=4.2 and Pydantic >=2.2.1 require explicit lower-bound and runtime-matrix maintenance.
- Files: `pyproject.toml`, `noxfile.py`.
- Impact: a passing source suite in one environment does not establish every installed-distribution/dependency combination. Django 4.2 with Python 3.14/3.15 is explicitly skipped in the configured matrix.
- Migration plan: update floors, classifiers, nox sessions and migration guidance together when support changes. No newly confirmed broken dependency floor is established by this map.

## Missing Critical Features

None independently confirmed. Partial ancestry and absent membership/rendering-view checks in `docs/reference/link_access.md`, parent-only link/Cancel semantics in `docs/reference/guardian.md`, Resource behavior in `src/crud_views/lib/resource.py`, bulk database/PK bounds in `docs/reference/bulk_actions.md`, and supported experimental-navigation bounds in `docs/experimental/navigation.md` are accepted contracts, not requests to broaden scope.

## Test Coverage Gaps

**Invalid polymorphic selection responses:**
- What's not tested: deliberate responses for nonexistent content-type IDs or valid but unconfigured subtype IDs.
- Files: `src/crud_views_polymorphic/lib/utils.py`, `tests/test1/test_polymorphic.py`.
- Risk: crafted direct URLs can expose exceptions beyond ordinary selector-path coverage.
- Priority: Medium; bind the intended response when fixing the path.

**Database-specific concurrency:**
- What's not tested: PostgreSQL-specific bulk locking/concurrent updates and general workflow concurrency guarantees. The shared test configuration uses SQLite for default and shard aliases.
- Files: `tests/test1/conftest.py`, `src/crud_views/lib/bulk/__init__.py`, `src/crud_views_workflow/lib/execution.py`, `tests/test1/test_workflow_execution.py`, `docs/reference/bulk_actions.md`.
- Risk: transactions and fresh revalidation alone do not establish stronger row-lock/concurrent-transition guarantees. This is an evidence boundary.
- Priority: Low; add database-specific evidence for applications requiring stronger guarantees.

**Downstream browser and assistive-technology certification:**
- What's not tested: universal native CoreUI/Tabler behavior, arbitrary copied themes, all engines and assistive-technology combinations. The experimental navigation harness records Chromium evidence with controlled example fixtures.
- Files: `tests/browser/experimental-navigation.cjs`, `tests/browser/experimental_navigation_server.py`, `tests/js/experimental-navigation.test.js`, `tests/js/adapters.test.js`, `docs/reference/theme.md`.
- Risk: source/template/jsdom checks and the harness's responsive, keyboard, reduced-motion and failure-case coverage have bounded scope; downstream runtime certification is not established. No defect or failed phase criterion is inferred.
- Priority: Low; consumer-specific validation lane.

**Verification evidence must retain its revision and lane:**
- What's not tested: this mapping does not execute another matrix or observe new remote CI outcomes; universal browser/assistive-technology certification remains outside the recorded acceptance.
- Files: `noxfile.py`, `.github/workflows/tests.yml`, `.github/workflows/js.yml`, `tests/browser/`, `.planning/phases/06.59-resolve-all-sonarqube-findings-before-phase-07-426/06.59-COMPLETION.md`, `.planning/phases/06.59-resolve-all-sonarqube-findings-before-phase-07-426/06.59-LOCAL-ACCEPTANCE.md`.
- Risk: current local evidence passes 20 installed core recorder modes, 10 example environments, crispy and Pydantic floors, schema validation, JavaScript/HTTP/browser and wheel/sdist checks on the published source. That evidence is wider than a source-only selection, but distinct from the four automatic GitHub Python jobs recorded as pending at the completion observation. Neither pending jobs nor historical PR analyses certify a new main revision.
- Priority: Low; retain exact source, installed origin, environment, artifact hashes and observation time with each claim. No new test execution is needed merely to refresh this documentation.

---

*Concerns audit: 2026-12-03*
