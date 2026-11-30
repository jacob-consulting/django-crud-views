# Stage 5: experimental navigation

Date: 2026-11-30. Status: **stage 5 decision record and GSD handover**. The numbered maintainer decisions below were
agreed in discussion. Implementation details explicitly labelled as proposals are the assistant's suggested
defaults for the planner, not additional maintainer-approved requirements.
This document scopes a GitHub issue and its GSD handover; it does not authorize product implementation.

Issue: [#423 — Add experimental navigation with dynamic menus and entity trees (stage 5)](https://github.com/jacob-consulting/django-crud-views/issues/423).

Baseline inspected: `main` at `c03452020efd46151ca5b46dd4238f855118c2bf`.

Sources:

- [Link-access concept, stage 5](2026-11-23-link-access-check-design.md#9-consumers-and-stages).
- [November 2 navigation exploration](../notes/2026-11-02-navigation-concept-exploration.md).
- [Maintainability and the opt-in URL helper](../notes/2026-11-04-opt-in-url-helper-decision.md).
- [Questionnaire usage example](../notes/2026-11-30-questionnaire-navigation-api-draft.md).

## Intent and scope

Provide opt-in navigation for projects using django-crud-views: named site menus, dynamic user-specific menu
sections, and object trees rooted at an entity in a declared ViewSet hierarchy. Ship with 1.0.0 under
`crud_views.experimental.navigation`, outside the stable compatibility contract.

The central example is a QuestionnaireAnswer with page instances and QuestionAnswer instances. Selecting a page
opens its detail view; application code may select update for an unanswered question and detail for an answered
question. The same tree remains available on descendant detail, update and custom views. The page's ordinary
context buttons provide its other actions. Application metadata can describe completion, progress or any other
project-specific state. A second example is a top menu containing customers selected by tenant membership or an
account manager's top-five query.

Success means a developer can explain how their own queryset and builder produce each node, why a destination is
available, how active selection works, and what the navigation costs. The API must remain small enough to own.

## Current implementation and reconciliation

| Current work | Consequence for this feature |
| --- | --- |
| Phases 06.48-06.52: stages 1-3 of link access, including Guardian grant sharing and public `check_link_access` | Use the shared check and existing grant reuse. Do not implement the November 2 permission matrix independently. |
| Phase 06.53 / #418: exact registered-target validation and corrected Guardian supplied-parent handling | Resolve an explicit destination; pass its own object separately from target-aligned ancestors. |
| Phase 06.54 / #419: access-aware generated breadcrumbs | Resolved ancestors can be reused by a package integration. No object lookup solely to decide a link. |
| Phases 06.40 and 06.40.1: existing `NavBar` / ViewSet Navigation | This is an existing stable-at-1.0 API. The experiment is separate and does not replace or migrate it. |
| #314: opt-in off-page URL helper remains open | Do not depend on that helper or revive the retired integrated resolver. Build routes from explicit target coordinates in this feature. |
| Current stability policy and planned Phase 7 inventory | Experimental Python names, settings, tags, templates and any theme keys need explicit classification. A directory name alone is insufficient. |

Relevant current code: `src/crud_views/lib/link_access.py`, `navbar.py`, `breadcrumb.py`,
`viewset/__init__.py`, and `src/crud_views_guardian/lib/permissions.py`.
Current contract: [link access](../../docs/reference/link_access.md).

The following earlier recommendations are superseded by this discussion:

- Delivery after 1.0 becomes experimental delivery **in 1.0.0**.
- Independent Guardian navigation admission becomes the shared check's actual behavior, including its anonymous
  top-level-list exception. Such a link may still lead to login; visible does not mean publicly accessible.
- `groups` and `non_empty` node options are omitted; application builders own those rules and queries.
- Automatic resolved-tree, static-tree optimization and cross-request caching are deferred. Keep ordinary
  declarations and the existing permission-grant sharing, without adding a navigation cache.
- The old proposed public Guardian parent helper and prerequisite fixes are historical implementation suggestions;
  they are not new stage 5 requirements.

Carry forward the earlier named-navigation registry plus settings layer, lazy target lookup, support for plain URL
targets and groups, and the stock navbar/tree renderer distinction. The exact old check IDs, class-key inventory,
label-mode integration and source line numbers are not binding implementation instructions.

## Approaches

**Chosen: C, then A, delivered together.** Build a small shared resolver first, then declarative navigation and
providers on top. The resolver produces a complete result for rendering and export. Avoid a family of separate
access/URL/label/active-state tags; an explicit Python result is also useful with project-owned markup.

**A first, extract C later.** Viable, but the resolver would first be embedded in tree construction and need
extracting to make other consumers consistent. The maintainer chose the shared piece first.

**ViewSet navigation metadata as the primary source (old B).** Not chosen: arbitrary non-CRUD items, multiple
different menus and user-specific object lists still require a general tree. It also expands the stable ViewSet
surface unnecessarily. Use explicit opt-in navigation declarations instead.

The existing NavBar is a precedent for scope attachment, not an implementation to replace. There is no separate
questionnaire workflow engine or special business-state API in navigation.

## gsd-handover: settled decisions

These decisions are planning inputs, not questions to reopen without a new maintainer decision.

| ID | Decision |
| --- | --- |
| NAV-D01 | Implement C before A, but deliver them together as one navigation feature. Use one shared resolver, not separate primitive tags for every property. |
| NAV-D02 | Support multiple named navigations on the same page, including global and entity-scoped navigations. |
| NAV-D03 | Dynamic application code supplies whole trees or injected children. User-specific queries, ordering, item selection and business rules belong there. |
| NAV-D04 | An entity-scoped tree retains its root while navigating its descendants. The example root is QuestionnaireAnswer, with pages and question answers below it. |
| NAV-D05 | Load/build the complete tree in v1. Loading children on expansion is deferred to a future navigation iteration. |
| NAV-D06 | Builders choose each node's destination, including detail, update or a registered custom view. Other CRUD actions remain normal context buttons on the destination page. No delete view is required. |
| NAV-D07 | Builders control their querysets and may use `select_related`, `prefetch_related` and already-loaded objects. Navigation must not force a query-per-node traversal. |
| NAV-D08 | Each CRUD node supplies an explicit target, its own object where required, and known ancestors nearest first. The maintainer approved this explicit style after reading the questionnaire example. |
| NAV-D09 | Extra `**node_attrs` become arbitrary JSON-compatible metadata. An optional metadata callback/hook returns another mapping; hook values override supplied attributes on matching keys. |
| NAV-D10 | The package assigns no business meaning to completion/progress metadata and has no standard badge schema. An overridable node-content template controls its display. |
| NAV-D11 | HTML and data export consume the same resolved tree. Export supports project-owned JavaScript trees. |
| NAV-D12 | The shared link check decides CRUD destinations. Do not add blanket Guardian authentication rules. Applications may impose stricter menu selection in their builders. |
| NAV-D13 | By default a denied destination with accessible descendants remains as an unlinked grouping. A per-navigation flag instead removes that node and its entire branch. |
| NAV-D14 | Active selection follows the entity across detail, update and custom views, independently of the node's chosen destination key. Its ancestor path is marked active. This is a central acceptance requirement. |
| NAV-D15 | No automatic navigation-tree or cross-request cache in v1. A caller may explicitly reuse a resolved result for HTML and export. Existing request-scoped permission-grant reuse remains. |
| NAV-D16 | No built-in `non_empty` option. Builders decide whether an empty collection contributes items. |
| NAV-D17 | No built-in `groups` option. Builders own role/group filtering; target access still applies afterward. |
| NAV-D18 | Collect query costs per navigation, including providers, resolution and rendering or export. Queries performed before entering navigation work are outside that measurement. |
| NAV-D19 | Diagnostics default to logging under `DEBUG=True` and off otherwise. An explicit setting selects `off`, `log`, `comment` or `both`. Report navigation name and counts, not SQL statements. |
| NAV-D20 | Ship in 1.0.0 under an explicit experimental namespace. Documentation and examples state that its API may change and it is excluded from the stable contract. |
| NAV-D21 | Experimental breaking API changes may ship in minor releases with changelog and migration guidance. Patch releases preserve API compatibility. Promotion to stable requires an explicit decision. |
| NAV-D22 | Attaching a navigation declares availability only. Resolve it when a template or Python consumer explicitly requests it; unused declarations incur no provider or access-check queries. Each resolution builds the complete tree, without automatic memoization. |
| NAV-D23 | Build the runnable questionnaire example in the example app and migrate the example project's grouped top-menu links to the new feature as a named `main` navigation. Feed it from the existing feature catalogue. Questionnaire pages demonstrate `main` and the scoped tree together. The navbar shell, language selector and login/logout controls remain ordinary application templates. |
| NAV-D24 | Both stock renderers use experimental template paths and visibly experimental class keys in the existing class registry. Register their finite styling slots as recognized defaults, preserve defaults -> theme -> project-settings precedence, and explicitly classify every template/key as experimental in the stability inventory and its guard test. No separate experimental class registry. |

## API shape to plan against

The questionnaire example is the usage reference. Its explicit destination/object/ancestor style is approved;
its exact new names and integration signatures are planning choices, not frozen by the example. Preserve the
capabilities and clear separation below when settling those names in the phase plan.

### Declarations and providers

- `Navigation` describes one navigation: static or callable `items`, optional owner `viewset`, a denied-branch
  flag, and renderer/content-template choices.
- `NavNode` describes a node: a stable navigation-local ID, label, optional icon, destination, children, optional
  metadata hook, and extra metadata keyword arguments.
- A CRUD destination names `viewset` and `key`, with `obj` and `known_ancestors`. A plain destination uses a named
  Django URL with explicit arguments, or a literal URL. A grouping has children and no destination.
- `items` and `children` accept the same provider form: `provider(context) -> sequence[NavNode]`. The provider is
  evaluated during the complete server-side build. A callable child list is not a lazy-loading endpoint.
- `metadata_hook(context, source_node) -> mapping` can inspect the loaded object and request. Merge its mapping
  shallowly over the extra node attributes; do not recursively merge arbitrary application values.
- `NavigationContext` supplies the request, the optional real current view, the optional scope root and its known
  higher ancestors. The root is not necessarily the currently visited page's object. Non-CRUD callers can pass an
  explicit root and `view=None`. Do not fabricate a CrudView to satisfy existing hooks.

**Assistant's proposal:** named declarations are registered by apps/themes, with `CRUD_VIEWS_NAVS` overriding whole
named declarations by key. There is no deep tree merge or global mutation pipeline. Per-view `cv_navigations`
maps local names to direct declarations or registered navigation-name references. A direct declaration is used
directly; a name reference uses the registry/settings lookup. Thus settings precedence is unambiguous and the
questionnaire's direct-code attachment remains possible. Targets are resolved after URL registration, never while
importing settings. Registration/checks do not execute providers or query application data.

### Root attachment and explicit use

The proposed `CrudViewNavigationMixin` supplies navigation scope from the real CRUD view. On the owner object's
page it uses that object; on descendants it uses the already-resolved owner ancestor. If the owner itself is nested,
the context also exposes its known higher ancestors, so a builder can append them to each target's explicit chain.
There is no new ancestor query merely to fill navigation scope. An unavailable required root is a configuration
error; a non-CRUD caller supplies it explicitly.

Support direct Python resolution as shown in the example:

```python
context = NavigationContext(request=request, root=answer, view=view)
tree = questionnaire_navigation.resolve(context)
payload = tree.to_data()
```

The result can be handed to a renderer and exported without running providers or metadata hooks again. Resolving
again runs a new build. This is caller-owned reuse of a value, not a request or cross-request memoization service.
Exact template-context placement and combined resolve/render tag spelling are left to the planner; they must allow
an explicit single result to be reused without accidentally resolving twice.

Attachment itself performs no provider, access or metadata work. The mixin makes named declarations and their scope
available to consumers; it does not eagerly resolve every declaration in `get_context_data`. Only explicitly
requested names are built, with all their children in that build. A later explicit resolution is fresh; reuse the
returned result deliberately when rendering it and exporting it on the same page.

### Resolution, URLs and errors

Use the public `check_link_access(target, user, obj=..., known_ancestors=...)` for CRUD nodes. This preserves its
validation, error propagation, parent -> own permission -> state order, Guardian grant sharing and documented limits.
The checker receives no rendering view, even when a provider context has one; a view-dependent create override
therefore has the public checker's documented behavior. Do not add navigation-specific request-gate logic.

Explicit target selection removes model-to-ViewSet guessing. Resolve the actual registered view class using its
ViewSet/key. Route coordinates come from the supplied object and declared ancestor slots; navigation groups do not
imply parent relationships. Reverse the registered route using its actual PK names and existing extra-kwargs
convention. Do not traverse object relations to discover missing coordinates. #314 is not a prerequisite.

**Assistant's proposal:** v1 requires a complete supplied route chain for a nested CRUD URL. Missing immediate
parents still produce the checker's denial. If an otherwise allowed destination lacks higher coordinates required
to reverse its URL, report a configuration error rather than load ancestors or guess from unrelated request kwargs.
This is a URL-builder requirement and does not strengthen the public checker's authorization guarantee. Extra custom
route coordinates must be supplied explicitly and must not contradict the supplied own-object or ancestor PKs.
An ambiguous M2M route is not inferred.

Plain URL items can carry an explicit Django permission name checked with `user.has_perm`; otherwise their inclusion
is the application's decision. Do not inspect arbitrary URL names to infer a CRUD ViewSet or a request gate. Extra
sign-in/group/nonempty rules belong to builders.

**Assistant's proposal:** malformed declarations, invalid targets, conflicting destination forms, duplicate node IDs,
cyclic trees, non-serializable metadata and failed URL reversal fail visibly. Do not silently turn configuration or
provider exceptions into permission denials. Static declarations can be checked at startup; dynamic results are
validated at resolution. Reuse existing exception/check conventions; allocate diagnostic IDs against current code.

### Visibility, metadata and active state

Resolve visibility before producing the common renderer/export result. Permission and state denial both use the
agreed branch policy. For the default policy, inspect descendants independently and retain a denied parent only as
an unlinked grouping when descendants survive. Under the remove-branch flag, discard that branch. Omit denied leaves
and groups left empty; never automatically switch to another destination when the builder's selected target denies.

**Assistant's proposal:** run metadata hooks only for retained nodes, after branch filtering. Source attributes are
not mutated by the hook merge. Labels and retained metadata remain the project's responsibility even on an unlinked
group. Application aggregates, such as completion over the selected question queryset, are not silently recomputed
after link filtering.

For an object node, active identity includes the target ViewSet, object identity and supplied route ancestry, not
the selected action key or Python object identity. Equal PKs in different ViewSets/scopes must not cross-highlight.
Ancestors of the active node receive a distinct active-descendant flag. A detail link can remain the active entity
when its update or custom view is open.

Here, scope means the declared ViewSet ancestry. Arbitrary extra route kwargs do not establish a new tenant or
entity identity for navigation. Distinguishing independent URL mounts of the same ViewSet/object/ancestor identity
is outside v1; use distinct ViewSets or avoid those competing occurrences. Supplied extra coordinates may still be
used for reversal. This bounds the promise without introducing an application-scope inference mechanism.

**Assistant's proposal:** collection links represent their ViewSet section and remain active on its object and
descendant pages within the same supplied scope. Plain URL links use namespaced route/argument matching, or exact
path matching for local literal URLs. Off-page callers without a matching CRUD entity have no invented entity
selection. Exact page versus section state must be represented accessibly; do not put `aria-current="page"` on an
ancestor merely because a descendant is current.

### Rendering and export

Carry forward two stock renderers: Bootstrap navbar with one dropdown level, and a recursive nested-list tree
supporting multiple levels with collapse. No new navigation JavaScript adapter or third-party tree integration is
required. A project can consume the data with its own JavaScript tree.

**Assistant's proposal, following the old exploration:** when the navbar receives a deeper tree, warn and flatten
the deeper display into its supported dropdown level with group headings, preserving destinations. Do not flatten
the underlying data export. Runtime depth checks do not execute providers during system checks.

Keep structural templates distinct from overridable node content. Content templates receive the resolved node's
label, icon and metadata; they do not recheck access or rebuild children. Reuse existing icon support. Any new
templates, tags, settings and theme keys are experimental; do not migrate stable NavBar leaves or add a stable
button-data location merely to render navigation. Both stock renderers use the existing class registry under the
boundary below; the precise finite slot inventory and implementation files remain planner choices.

### Experimental templates and class keys

Keep both stock renderer templates under `crud_views/experimental/navigation/`, for example `navbar.html` for the
top navigation and `tree.html` for the object tree. Their structural/content leaves follow the same experimental
path namespace. Downstream themes override those paths using normal Django template precedence. Document that these
override paths and their contexts follow the experimental compatibility policy.

Provide class-registry entries for the actual styling slots used by these templates. Use visibly experimental,
renderer-specific names, for example `experimental-navigation-top:link`,
`experimental-navigation-top:link-active`, `experimental-navigation-tree:link` and
`experimental-navigation-tree:link-active`. These spellings illustrate the approved namespace; the planner settles
the complete finite set. Declare each as a recognized default so legitimate theme/project overrides pass the
registry's checks; keep unknown-key/typo checks effective. Do not implement a blanket prefix bypass.

Use the existing registry and its defaults -> theme registration -> project settings precedence. Registration makes
a styling slot available; it does not make that slot stable. List every experimental key/template explicitly in
the stability inventory and classify it as experimental in the planned guard test. Do not create another registry
or automatically freeze these keys with the stable ones. The already-agreed minor-release migration policy applies
to these template paths, contexts and class keys as well as the Python API.

### Resolved data and labels

Proposed exported fields are `id`, `label`, `icon`, `url`, `active`, `active_ancestor`, `metadata` and `children`.
Values are JSON-compatible; the payload does not contain models, QuerySets, view objects, callbacks, template output,
or a denied destination's URL. Ordinary metadata strings remain data and must not become trusted markup.
Use Django's safe JSON embedding convention in examples. The final exported schema must be documented and tested.

Labels can be explicit. For omitted labels, derive collection labels from ViewSet display metadata and object labels
from the supplied object without a fake view. An object label's `__str__` may perform queries and belongs in the cost
measurement. Plain URL/group labels are explicit. Preserve lazy translation until resolution under the current
request language. Icon selection can use an explicit value or the ViewSet's existing header icon.

### Example-app adoption

The migration approved after filing #423 is an explicit example-app deliverable. Adapt the grouped feature links
currently produced by `examples/bootstrap5/project/templatetags/example_tags.py:get_feature_groups` and rendered by
`project/templates/project/nav.html` into a provider for the named `main` navigation. Keep `project/features.py` as
the source catalogue used by the home page, feature descriptions and source panels; do not introduce a second list
of example features. Preserve the catalogue's grouping, order, captions and existing destination variants, subject
to the new resolver's agreed access filtering.

CRUD destinations use explicit registered ViewSet/key metadata where shared access checking is intended; do not
infer that mapping automatically from URL names. Actual non-CRUD links use the ordinary URL-target path. The existing
navbar shell, brand, language selector and login/logout controls remain application template composition. This
explicit adoption does not migrate the stable package NavBar API or other unrelated consumers.

The runnable questionnaire example in `examples/bootstrap5` must show this global `main` navigation and its own
entity-scoped tree on the same page. Label the feature experimental in its example explanation/source material.

### Query diagnostics

Use a navigation-specific setting, with the exact name left to the planner. An absent setting means `log` with
`DEBUG=True`, otherwise `off`. Explicit `off`, `log`, `comment` and `both` override DEBUG, including explicit logging
in production. The disabled path installs no query collector. Do not require DEBUG globally for explicit collection.

Count actual database executions attributable to navigation work, including lazy queryset evaluation, metadata/label
work, permission checks and custom rendering. Do not report entire-request counts as navigation costs, force a cold
permission cache, rerun work just to measure it, or retain SQL/parameters. Observe connections used by the scoped
operation; this does not change the existing nested-authorization database restrictions.

**Assistant's proposal:** because explicit resolution, rendering and export can be separate calls, attribute counts
to their operations (`build`, `render`, `export`) under the navigation name. A summary may show build plus subsequent
render/export work, but must distinguish reused work from newly executed queries. Rendering/exporting an existing
result must not claim that its original provider queries ran again. The exact collector, record shape and logger
name are planner choices. HTML comments contain summary counts only. Comment-only mode has no HTML output for a
data-only consumer; use `log` or `both` to observe that use case. Diagnostic records are not part of the default
navigation data export.

### Experimental boundary

Keep Python implementation and entry points in `crud_views.experimental.navigation`. Django template discovery may
require a thin opt-in tag module under the existing app's `templatetags` directory; that tag library is experimental
too. Template paths should carry the experimental/navigation namespace. No stable convenience re-export is needed.

The stability documentation must explicitly exclude the experimental surface from its otherwise broad claims about
documented settings, tags and hooks. Phase 7's inventory should classify these names as experimental rather than
freeze them or silently ignore them. The current stable `NavBar`, link checker and request authorization remain
under their existing promises. Examples and reference pages show the experimental status prominently.

Promotion is a future maintainer decision based on use; there is no automatic graduation date or requirement that a
first-version experiment solve every downstream case.

## Out of scope and anti-goals

- No product implementation in this issue-preparation task; implementation is a later GSD phase.
- No lazy child loading, packaged AJAX endpoint or bundled JavaScript tree library.
- No automatic navigation caches, cross-request grant cache, prefetch strategy imposed on applications, or decision
  cache. Existing permission-grant reuse is preserved.
- No workflow/completion engine, badge schema, per-node CRUD action menu, group gate, or nonempty probe.
- No automatic ViewSet enumeration to populate a menu, model-to-ViewSet inference, fake views, or relation traversal
  to invent route ancestry.
- No request-authorization rewrite, implicit migration of stable NavBar/breadcrumb consumers, or claim that a link
  result proves queryset visibility, parent membership or request success.
- No general deep-merge configuration engine, ambient request state, or new framework-wide navigation subsystem
  that projects must adopt simply by upgrading.

## Acceptance and planning evidence

1. Reproduce the questionnaire example with prepared answer instances. A page targets detail; application code
   selects question detail/update. The same owner-rooted tree is available on descendant detail/update/custom pages.
2. Pin entity-based active selection across all those actions, with the ancestor path marked and no false match for
   an equal PK in another ViewSet or scope. This test is mandatory, not optional visual polish.
3. Exercise multiple named navigations and a user-specific tenant/top-five-customer provider. Both whole-tree and
   child-position callables work without requiring one query per node or per parent.
   Attaching an unused navigation must invoke no provider, access check or metadata hook and incur no attributable
   database work. Requesting one name must not build its unused siblings.
   Migrate the example project's actual grouped top menu to named `main`, retaining the feature catalogue as its
   source, and demonstrate `main` alongside the questionnaire tree. Cover current grouped destinations, applicable
   access filtering and active selection while preserving the template's language and login/logout controls.
4. Demonstrate `select_related`/`prefetch_related` in the actual runnable example. Measure provider data queries
   separately from permission queries and hook costs. The draft's two-SELECT expectation must become evidence, not
   an untested performance claim.
5. Check exact targets and supplied ancestors, including Guardian, state denial, permission-before-state ordering,
   and the documented anonymous top-level-list behavior. No permission or object loading is duplicated by a second
   navigation policy. Preserve existing request-gate behavior.
6. Cover denied-parent/allowed-child grouping, the remove-branch option, denied leaves, empty groups, and no denied
   URLs in exported data. Do not fall back from a denied update destination to detail automatically.
7. Prove metadata keyword collection, hook override precedence, no source-declaration mutation, a custom content
   template and JSON-compatible export of the same resolved tree. Export/render reuse does not rerun providers or
   metadata hooks. Reject unsupported metadata visibly.
8. Exercise ordinary and namespaced URL reversal, all supplied nested coordinates and missing-coordinate errors,
   with zero model/ancestor fetches solely for target resolution. No dependence on #314.
9. Cover the stock navbar/tree depth behavior, content-template overrides, escaped labels/metadata, stable IDs and
   accessible distinction between current entity and ancestor section. A data-export example demonstrates how a
   project can consume the result without a bundled JavaScript tree.
   Cover both experimental template override paths and their registered class slots, theme/project precedence,
   recognition of declared keys and warnings for unknown keys. The registry remains the existing shared registry.
10. Verify diagnostics defaults and all four explicit modes, including DEBUG=False with explicit collection. Counts
    cover lazy provider work and access checks, exclude prior queries, distinguish build/render/export, and show
    no newly incurred build cost when a result is reused. Verify no collector on the disabled path.
11. Document experimental status for every new surface and update stability/Phase 7 classification. Include the
    minor-release migration policy and the approved application/library responsibility split.
    Explicitly inventory the actual experimental template/context and class-key names; the guard test must classify
    them as experimental rather than freezing or silently ignoring them.
12. Preserve unrelated APIs and golden output for consumers that do not opt in. Run focused new regressions, the
    full suite with multiple pytest workers, relevant frontend checks, strict docs and lint/format checks as required
    by the repository. Choose tests for behavior and measured cost, not internal implementation mirroring.

The GSD planner owns plan decomposition, private helper layout, data classes versus Pydantic internals, precise
diagnostic IDs, final registration/tag names and standard packaging integration. It must preserve the approved
usage shape and record any necessary public spelling changes in the example. No phase number is assigned here.
Implement after the shipped stages 1-4 and coordinate the experimental inventory with Phase 7 before 1.0.0.

## Design review record

A fresh builder review identified the build-trigger question. The maintainer approved on-demand resolution of each
named navigation, recorded as NAV-D22. This is distinct from deferred loading of children, which remains outside v1.
The review also prompted the explicit bound on custom route scopes in the active-state section; that unsupported-case
boundary is an assistant planning proposal. No product implementation was performed during this discussion.

## Fresh-planner entry notes

These are implementation pointers and scope clarifications, not new product decisions.

- Read #423's fixed decisions first, then this design and the questionnaire example. Use the November 2 exploration
  as historical research only where it does not conflict with that handover. The issue links immutable document
  revisions published on `docs/stage-5-navigation-423`; a fresh checkout of the remote default branch may not yet
  contain those files. No experimental navigation implementation or new GSD phase number has been created.
- Settle exact signatures, names, reserved node fields, export fields, template contexts and the finite class-key
  list in the phase plan, keeping the usage example synchronized. These are explicitly delegated planning details;
  they do not require reopening the settled product behavior. A change to a fixed decision or materially broader
  scope does require a maintainer decision.
- For scope attachment, inspect `src/crud_views/lib/navbar.py` and
  `src/crud_views/lib/ancestors.py:_resolved_ancestor`. There is currently no public accessor for resolved higher
  ancestors. An internal experimental integration may reuse these objects and expose its own context; do not make
  application providers import private helpers or widen the stable public checker to accept a rendering view.
- `navbar.py:_destination` validates GET-capable destinations using both `http_method_names` and a callable `get`.
  Use that as the existing validation precedent when planning ordinary navigation links to registered custom views;
  POST-only actions belong to the existing page controls, not an invented navigation execution mechanism.
- The class registry already merges active AppConfig `crud_views_button_class_defaults` into its recognized
  defaults in `src/crud_views/lib/button_classes.py`. `register_button_classes` is the theme override layer.
  Inspect these existing mechanisms before proposing new registration infrastructure. Its existing class-map cache
  is not the navigation tree/decision cache excluded by NAV-D15.
- The example app already has `examples/bootstrap5/formsets/models.py:Questionnaire`, `Question` and `Choice` for
  editing questionnaire definitions. That is not the prepared answer-instance hierarchy requested here. Keep the
  scenarios distinct and preserve the existing formsets demo; model reuse must not silently expand or change it.
- Integrate the runnable example with the existing feature catalogue, URL/app registration, source panels and
  idempotent `examples/bootstrap5/project/management/commands/seed.py`. That command iterates `FEATURES` and calls
  each app's `seed()` function. Supply prepared sample responses and appropriate demo-user grants through that flow;
  a questionnaire-authoring application is not required to demonstrate navigation.
- Useful regression precedents are `tests/test1/test_link_access.py`, `test_link_access_matrix.py`,
  `test_guardian_checker_costs.py`, `test_navbar_costs.py`, `test_breadcrumb_costs.py`, and
  `test_button_classes_checks.py`. Reuse their measurement/permission scenarios, but do not copy the stable NavBar's
  automatic memoization expectation into this experiment. A new resolution is fresh; reusing a result is explicit.
