# Django CRUD Views - Changelog

## Unreleased

### Breaking

- **Default model managers** (#481): ViewSet querysets and the Guardian helper fallback read the model's default
  manager instead of `Model.objects`. A model whose filtered `objects` manager is not its default manager now shows
  the rows that `objects` hid, in lists and at object URLs. See
  [Default model managers](docs/migrating-1.0.md#default-model-managers).
- **Built-in table links** (#487) — Child, detail and UUID detail columns now check access by default.
  Refused detail values stay readable. Refused child cells hide the link or show a disabled label.
  Set `check_access=False` on an individual column to restore rc1 rendering. See
  [Built-in table links](docs/migrating-1.0.md#built-in-table-links).
- **Action state on direct requests** (#489) — A false `cv_action_enabled` result now returns 403
  for supported requests on plain views, top-level Guardian lists and nested queryset-only Guardian lists,
  including card lists. Review [Request checks and action state](docs/migrating-1.0.md#request-checks-and-action-state).

### Removed

- **Workflow counter** (#483) — Removed `WorkflowModelMixin.state_increment()`. Projects that supplied
  their own `state_version` field must remove those calls or maintain the increment locally.

### Changed

- **Concurrent workflow saves** (#483) — If django-fsm refuses the engine's save and the scoped reload succeeds,
  the workflow form shows a transition error with refreshed choices on the page (200) or in the modal (422).
  Objects that have left the scoped queryset still return 404. The provisional
  `run_transition` helper raises Django `ValidationError` with code `concurrent_transition`. Refresh copied
  `view_workflow.action.html` templates so the message remains visible when no steps remain. See
  [Workflow validation and database alignment](docs/migrating-1.0.md#workflow-validation-and-database-alignment).

### Fixed

- **Default model managers** (#481): core and Guardian ViewSets use the configured default manager,
  supporting renamed managers and respecting filtered defaults while preserving explicitly supplied Guardian querysets.
- **Guardian check order** (#492) — The composition check now loads included URLconfs itself, so it can report
  `crud_views_guardian.E001` on the first pass. The bulk check independently discovers views before checking
  for `crud_views_guardian.W002`. Both checks still inspect registered views if discovery fails.
- **Inaccessible actions** (#507) — Runtime warnings and strict-mode errors for invalid `cv_inaccessible_actions`
  values now name the action key when available. For child links and direct queries they give the qualified
  view name. Warnings say `using mode 'hide'`, including when you call `cv_get_inaccessible_action_mode()` directly.

### Added

- **Workflow guidance** (#483) — [Concurrent transitions](docs/reference/workflow_view.md#concurrent-transitions)
  explains how to opt into `ConcurrentTransitionMixin`, what the state comparison covers and how to recover
  a full-page edit after a conflict.
- **[Permission by parent](docs/reference/link_access.md#permission-by-parent)** (#488) — Nested collections
  can override `cv_has_access_for_parent` to offer a link on some parent rows and withhold it on others.
  The default preserves existing link decisions. Destinations still authorize each request.
- **[Permissions and access](docs/reference/permissions_and_access.md)** (#489) — Use the new
  `CrudView.cv_check_request()` hook to authorize requests after ancestor admission and before the handler.
  The default returns `None` and lets dispatch continue.
- **[Writing a project check](docs/reference/check_ids.md#writing-a-project-check)** (#492) — Check view
  declarations against your project's rules. Call `url_configuration_loaded()` to discover views imported
  through URLconfs before taking a snapshot of registered ViewSets with `ViewSet.registered()`.
- **[AI assistants](docs/ai.md)** (#477) — Install the Claude Code skill or try four ready-made prompts
  for CRUD views, nested ViewSets, per-object permissions and workflows in Claude or ChatGPT.
- **[A mode for each reason](docs/reference/inaccessible_actions.md#a-mode-for-each-reason)** (#494) —
  `CRUD_VIEWS_INACCESSIBLE_ACTIONS`, `ViewSet.inaccessible_actions` and `CrudView.cv_inaccessible_actions` accept
  a mapping with the keys `"permission"` and `"state"`, so a control can be hidden when the user lacks the
  permission and disabled when only the state refuses. `CrudView.cv_get_inaccessible_action_mode(reason)` returns
  the mode for a refusal reason. The modes `"hide"` and `"disable"` and the defaults are unchanged. In strict mode
  (`CRUD_VIEWS_STRICT`), an invalid declaration, including an invalid value returned by an override of
  `cv_get_inaccessible_actions()`, now raises `ImproperlyConfigured` when a refused control is resolved. With strict
  mode off, the control is hidden and a warning is logged. An empty declaration no longer falls through to a lower
  layer.

### Maintenance

- **[Reserved check IDs](docs/reference/check_ids.md#reserved-for-extensions)** (#476) — Core reserves
  `crud_views.E332` and `crud_views.E333` for `crud_views_widget_datetimepicker`. Core never assigns IDs
  listed as reserved for extensions to its own checks.

## 1.0.0rc1 — 2026-12-07

Upgrading from 0.29.x? See [Migrating to 1.0.0](docs/migrating-1.0.md).

### Maintenance

- **Runnable tutorial checkpoints** (#445): build Parts 1–6 progressively in a fresh managed uv project,
  with complete expandable files, explicit permission and data setup, and screenshots matching each lesson.
  Installed-package checkpoint tests exercise every stage and reject a deliberately broken detail link.

- **Dependency-floor compatibility** (#448): add a blocking PR/main CI job that runs the complete
  package suite with recording off and on at the declared runtime minima on Python 3.12 / Django 4.2.
  The [stability policy](docs/development/stability.md#dependency-floors) lists the tested core and
  optional-runtime floors and separately identifies Bootstrap 5.3.3 as the current template reference target.

- **Downstream compatibility checks** (#441): run the Tabler and CoreUI suites
  against source-changing core PRs, weekly and on demand, with installed-core
  provenance and advisory failure reporting. Document failure triage and reproduction.

- **README and reference documentation** (#440): execute the README quick start in regression tests,
  make every reference page reachable through navigation, and replace historical reference prose with
  current behavior and qualified permission-cost guidance. Contributor test commands live in the development guide.

- **SonarQube cleanup** (#426): simplify local control flow and test assertions while preserving
  public APIs, permission checks, query budgets and rendered output. Installed compatibility,
  browser and distribution checks cover the cleanup; no migration is required.

### Breaking

- **System check identifiers** (#447): the warning for an icon-table semantic-name alias moves from
  `crud_views.W352` to `crud_views.W357`; unknown icon prefixes keep `crud_views.W352`.
  Update condition-specific `SILENCED_SYSTEM_CHECKS` entries using the
  [check-ID migration](docs/migrating-1.0.md#system-check-identifiers).

- **Django minimum** (#448): raised from **4.2.0 to 4.2.8** so workflow migration-drift checks retain the
  pending-migration diagnostic. Refresh pinned constraints using the
  [dependency upgrade instructions](docs/migrating-1.0.md#step-zero-run-the-checks).

- **Pydantic minimum** (#448): raised from **2.2.1 to 2.9.0** for JSON-schema generation of lazy translated
  labels. The manual `manage_report_floor` session follows this minimum while retaining Django 5.2 and
  its fresh schema-export requirement. See the [dependency upgrade instructions](docs/migrating-1.0.md#step-zero-run-the-checks).

- **typing-extensions minimum** (#448): raised from **4.7.1 to 4.12.0**, the minimum required by the tested
  Guardian version on Python 3.12; the old exact pin cannot resolve with it. See the
  [dependency upgrade instructions](docs/migrating-1.0.md#step-zero-run-the-checks).

- **Polymorphic extra minimum** (#448): raised `django-polymorphic` from **3.1.0 to 4.6.0**. Version 3.1.0
  imports undeclared `pkg_resources`; the earlier 4.x candidates also fail the polymorphic deletion-preview
  contract. See the [dependency upgrade instructions](docs/migrating-1.0.md#step-zero-run-the-checks).

- **Guardian extra minimum** (#448): raised `django-guardian` from **2.4 to 3.3.1** to preserve configured
  content-type grants, UUID object permissions and the tested query budgets. See the
  [dependency upgrade instructions](docs/migrating-1.0.md#step-zero-run-the-checks).

- **Ordered-view permission class rename** (#438): `OrderedUpDownPermissionRequired` is now
  `OrderedDownViewPermissionRequired`. This is a direct pre-1.0 rename with no compatibility alias or error shim.
  Update imports and subclasses using the [rename migration](docs/migrating-1.0.md#ordered-view-permission-class-rename).

- **Experimental navigation tree styles** (#430): ordinary group appearance now belongs to
  `experimental-navigation-tree:group`, whose default is `fw-medium text-decoration-underline`.
  The list default is `list-unstyled mb-0`, and the toggle default is `btn btn-outline-secondary p-2`;
  these preserve stock list spacing and button padding as visual CSS defaults yield to earlier theme classes.
  Existing overrides replace complete slot values: omit stock underline/padding utilities when the theme
  controls those properties. The independent `link-section` ancestor styling remains. Review the
  [stock tree override migration](docs/migrating-1.0.md#stock-experimental-tree-style-overrides) and refresh
  collected static assets. The existing experimental compatibility policy still applies.

- **Experimental navigation app move** (#425): enable `"crud_views_experimental"` in `INSTALLED_APPS` and
  import from `crud_views_experimental.navigation`. Templates and static assets now belong under
  `crud_views_experimental/navigation/`. This is a direct pre-1.0 move with no compatibility aliases;
  the app ships in the same wheel without new dependencies or an experimental extra. Restart Django
  processes and refresh collected static assets after updating imports and overrides. The logger identifier
  remains `crud_views.experimental.navigation`; it is not a Python import path. See the
  [before/after migration](docs/migrating-1.0.md#experimental-navigation-app-move).

- **Link access hooks** (#407, #412 stage 3a, #413 stage 3b, #419 stage 4): package link consumers use the shared private check,
  with the bounded parent-only Guardian Cancel exception described below.
  `cv_has_access(user, obj)` receives only the target's own object or `None`; `cv_action_enabled(user, obj)`
  receives the own object, immediate parent for a nested list/create, or `None` for a top-level collection.
  Permission denial now skips state for context/parent/sibling buttons, view-key actions and card own actions
  too; `cv_action_enabled=True` in a denied context means not evaluated. Core and Guardian targets check their
  immediate parent and known higher ancestors: default parent `view` without `change` removes child write
  links and bulk actions whose requests already return 403. Missing guard state denies ordinary stage-3 nested
  links, except Cancel's existing parent-hook path; stage-4 breadcrumbs also use their scoped label-loaded
  ancestors on direct builder calls. Bulk toolbar eligibility now uses the check directly; Cancel-derived
  bulk GET, warning-POST and all-blocked returns may choose another URL, with origin/fallback/success priority
  and authorization responses unchanged. `cv_create_has_access` receives the real rendering view at every
  consumer on its own ViewSet, including object/row/card pages, and `None` across ViewSets. Nested-object Cancel
  now asks `cv_get_parent_object()` too: no query with guard state, one existing lookup without it; built-in
  missing rows mean unavailable and custom-hook exceptions propagate. Core create state and
  `ParentContextButton` objects now use guard state; move parent annotations/scope to the parent ViewSet's
  queryset. `cv_context_has_permission` checks ancestors and own permission only. Known-parent Guardian create
  controls now check known higher ancestors on every page, including sibling, create-page, child-list filter
  and M2M controls. Navbar child items already used this aligned ancestry. Nested Guardian actor admission
  (signed-in and active) and declared parent gates run before `cv_create_has_access` overrides; a true override
  cannot bypass denial, and the default hook deliberately repeats its bounded immediate-parent check.
  Queryset-only compositions now gate the immediate parent. Each button follows its actual target: the
  key-based correction of parent/sibling buttons and custom `ContextButton.get_context` output, including
  `key_target="create"`, is removed. Migrate custom create permission logic to `cv_create_has_access`; direct
  default-hook calls check actor and immediate parent only, give a concrete-compatible supplied parent priority,
  and accept a single-FK own child only when it fits the create view's declared model solely as a child, with
  a resolved parent compatible with the same concrete model. They reject an ambiguous
  M2M child and do not check state. Nested Guardian Cancel gains known higher gates. Parent-only non-create
  `PermissionRequired` links can still hide when the request allows because they ask child model permission;
  a plain base follows its own hook. Cancel omits that own hook, including overrides, while checking actor,
  ancestors and state. A nested Guardian create's `cv_has_access` still denies every argument. Review the
  override and custom-button changes in the [migration note](docs/migrating-1.0.md#link-access-hooks).
  Generated non-active breadcrumb container and object destinations now invoke their exact registered
  target's permission and state hooks. Either denial keeps the label as text with `url_name=None` and resolved
  `url=None`, for both stock and custom renderers. Guarded builds reuse exact ancestor instances for labels
  and checks with zero additional ancestor-row reads; direct builds retain one scoped label read per required
  ancestor and mismatched-chain 404. Permission SQL and project hooks/labels have separate costs. Project prefixes,
  active-item URL data/self URLs, routing and request authorization are unchanged. Replacing `cv_breadcrumb_get()`
  without `super()` makes replacement checks project-owned; `super().cv_breadcrumb_get()` supplies already-decided
  library items. Context construction can invoke destination hooks even when a fragment omits breadcrumb markup;
  normal `cv_breadcrumb()` calls retain per-view memoization. See [Generated breadcrumb links](docs/migrating-1.0.md#generated-breadcrumb-links).

- **Child-link parent permissions** (#380): plain nested destinations now check their immediate-parent policy
  when rendering `ChildContextButton` and child `CardAction` controls. Existing controls can hide or disable,
  and malformed parent policy can raise `ImproperlyConfigured` on the hosting page. Review intended grants and
  operation/provider declarations using the [migration recipe](docs/migrating-1.0.md#child-link-parent-permissions).
  Each eligible link adds one immediate-parent policy invocation with cache-dependent SQL; #412 also checks
  known higher ancestors. Full destination requests remain authoritative for unknown levels and membership.

- **Resource manage registration** (#372): automatic registration now owns `cv_key="manage"` on Resource
  ViewSets. A later manual registration with that key raises the existing duplicate-key error. Select an
  importable `ManageView` subclass through `manage_view_class` before construction and remove the duplicate;
  use a separate key for unrelated endpoints. See the [migration recipe](docs/migrating-1.0.md#resource-manage-registration).

- **Structured manage cards** (#366): stock core/Guardian diagnostics now render permission matrices,
  closed view/Presentation disclosures, default/source rows and secondary cards. Existing block names and
  legacy context shapes remain available, but stock DOM structure and visible output change. Whole-card
  overrides keep their old output until migrated; old getter overrides feed only legacy context. Theme authors
  should review the [migration guide](docs/migrating-1.0.md#structured-manage-cards) and
  [public inventory](docs/reference/theme.md#structured-manage-contracts). External manage assets, requirement
  descriptions and card-help links add no settings or authorization exceptions.

- **Ordinary formset row cards:** ordinary rows now have a bordered fieldset and a singular
  model-name legend by default, including conditional and AJAX-added rows. `FormSet.row_legend`
  accepts custom text or a lazy translation; `False` (or `""`) removes the entire frame and
  background and padding at that nesting level in both ordinary and compact layouts. Each
  level opts out independently; section titles/frames remain. Compact rows now default to no border,
  retaining padding, background and radius. Keyword-only `CompactLayout.row_border` accepts actual
  booleans and defaults to `False`; `True` restores the previous border unless complete-frame
  suppression wins. No compact individual legends are added. Checklist explicitly enables borders;
  compact Request Batches use the default, with notes on all list/create/update pages. Questionnaire
  Choices and conference Speakers/Referenten still demonstrate complete-frame suppression.
  Projects expecting unframed rows or overriding the shared row marker/template/CSS should follow
  the [migration guide](docs/migrating-1.0.md#ordinary-formset-row-cards).

- **Developer-only manage diagnostics** (#361): core and Guardian manage pages
  now require an active, authenticated member of `CRUD_VIEWS_MANAGE_GROUP`, including staff and superusers.
  `CRUD_VIEWS_MANAGE_VIEWS_ENABLED` defaults to `"yes"` instead of `"debug_only"`; `"no"` is an unconditional
  hard off, while `"debug_only"` requires membership and `DEBUG=True`. Denied manage actions are hidden and
  nested/object permissions remain independent. Run `cv_manage_group` after migrations and assign membership
  explicitly; see [migration steps](docs/migrating-1.0.md#developer-only-manage-diagnostics).
  The example seed adds `developer/developer` with bounded reads and diagnostics, not write privileges.
  Example reminders now require Contact change, invitations Contact add, and the notification composer Notice add;
  Alice/Bob retain these abilities. Diagnostics describe the signed-in account, with no impersonation.

- **Numbered column custom renderers:** the default Bootstrap 5 bridge for `Column1`–`Column12`
  now escapes plain strings from `get_rendered_fields()`. Crispy's standard rendered fields remain unchanged.
  Custom HTML renderers should use `format_html()` to escape interpolated values; see the
  [migration guide](docs/migrating-1.0.md#numbered-column-custom-renderers).

- **Explicit header-icon suppression** (#329): `cv_icon_header=""` now suppresses the inherited ViewSet header
  icon; previously it inherited. To keep inheritance, use `None` or `Icon.VIEWSET_DEFAULT`
  (`from crud_views.lib.icons import Icon`). Use `Icon.NONE` for readable intentional suppression. Custom header
  templates still inherit unless explicitly suppressed. Follow the
  [migration guide](docs/migrating-1.0.md#explicit-header-icon-suppression).

- **Ancestor authorization for nested ViewSets.** Every nested request, on plain and `*PermissionRequired`, Guardian
  and manage views, now checks the ancestors named in its URL before the endpoint's own work. One shared
  `AncestorPolicy` mechanism does it. Top-level ViewSets are unchanged, and the endpoint's own gates stay
  independent. Defaults: Read endpoints (list, card, detail, redirect, manage) need `view` on every protected
  ancestor. Write endpoints (create, update and delete, also their GET form, ordered up/down, polymorphic
  create/update/delete/type selection) need `change` on the nearest and `view` above. Deleting a child needs parent
  `change`, not `delete`. `cascade=False` checks only the nearest protected ancestor and still looks every ancestor up.
  - The Guardian `cv_guardian_parent_permission` and `cv_guardian_parent_create_permission` fields are removed. A
    constructor keyword or subclass declaration fails with `ValidationError`, also for `None` or an old default, and
    nothing is translated. Their `None` (skip the check) becomes `AncestorPolicy(provider="none")` on the parent.
  - The parent's class decides its check: a core `ViewSet` parent needs a model permission, a `GuardianViewSet`
    parent an object grant (strict). A Guardian child under a core parent can therefore lose and gain access.
  - A child view's `cv_guardian_accept_global_perms` no longer relaxes its ancestors. Ancestor fallback is
    `AncestorPolicy(accept_global_perms=True)` on the ancestor `GuardianViewSet`, and the two never affect each other.
  - Nested generic actions, custom forms and workflow views need an exact `actions` entry with a complete pair,
    e.g. `AncestorPolicy(actions={"approve": AncestorPermissions(nearest="change", higher="view")})`. Without one,
    `viewset.E268` fails, and the request raises `ImproperlyConfigured` in both cascade modes and with
    all-`"none"` ancestry. Classified built-in endpoints and top-level endpoints need no entry. A top-level
    nonempty `actions` is rejected.
  - Nested manage pages require an enabled manage mode AND active, authenticated configured-group membership,
    plus independent normal ancestry. See [developer-only diagnostics](docs/migrating-1.0.md#developer-only-manage-diagnostics).
  - Nested core `cv_get_db_alias()` now consults the router with the resolved object as `instance` hint. A router
    that answers `default` for the model alone but another alias for that instance now causes
    `ImproperlyConfigured` before any hook or write, including with `cv_atomic = False`. Review nested routers and
    selectors against the default-only boundary; do not force `default`, drop the hint or strip `.using()`.
    Top-level selection, the Delete/workflow selectors and Resource leaf loading are unchanged. See the
    [executed router example](docs/reference/request_lifecycle.md#nested-viewsets-instance-hinted-write-routing).
  - Unchanged boundaries: ancestors load through their ViewSet `get_queryset()` and the default database only. A
    Resource leaf's loaders still scope their rows. URL-path authorization does not cover shared rows, parent
    moves or other mutated objects. Links check the immediate parent and known higher ancestors; unknown levels
    remain unchecked while rendering.
  Follow the executable [migration](docs/migrating-1.0.md#ancestor-authorization-for-nested-viewsets) and the
  [published contract](docs/reference/nested.md#ancestor-authorization).

- **Object-detail accordion defaults and tab adapters.** The first accordion group now starts open on pages
  and fresh modal loads. Copied group templates must use `presentation.selected` for button collapsed styling,
  expanded ARIA and panel visibility. Complete custom adapter maps must include both `tab.init(el)` and
  `tab.dispose(el)`, or use the existing factory. Follow the
  [migration guide](docs/migrating-1.0.md#object-detail-accordion-defaults-and-tab-adapters) (#328).

- **Object-detail values and help defaults** ([#327](https://github.com/jacob-consulting/django-crud-views/issues/327)):
  scalar model choices now show readable labels; use `x("process", choices_display=False)` for stored codes.
  Automatic model help is hidden by default; restore it with `CRUD_VIEWS_OBJECT_DETAIL_SHOW_HELP_TEXT=True`
  or `cv_object_detail_show_help_text=True` on a view, subject to explicit property `detail` instructions.
  Stock char/text/default leaves now show the muted em dash for both `None` and `""`, keeping rows and
  meaningful zero/False/whitespace values. Copied text and badge leaves should consume `display_value`
  while custom `value` stays raw; preserve badge raw-None and explicit-label fallback semantics.
  Follow the executable [object-detail migration](docs/migrating-1.0.md#object-detail-values-and-help)
  and [complete-view composition warning](docs/reference/object_detail_view.md#compose-pattern-guardian-polymorphic).

- **Workflow database alignment and literal guidance** ([#322](https://github.com/jacob-consulting/django-crud-views/issues/322)):
  workflow execution now binds object/history/content-type operations to one selected write alias and requires
  the saved object and actual authenticated actor to be loaded from that database. Replica-loaded inputs with a
  different write alias and separate history storage are unsupported; a `cv_get_db_alias()` override alone does
  not align loaded inputs. Earlier unbound managers could follow separate router choices. Workflow view help now
  renders as literal escaped text, and all-offered-NONE policies omit the visible comment wrapper/label/help in both
  radio and button forms. Follow the concrete [workflow migration](docs/migrating-1.0.md#workflow-validation-and-database-alignment).
  Button presentation and its instance-specific IDs are opt-in; the default radio controls are retained.

- **Protected delete-preview entries** (#307, #316): with previews enabled, `protected_objects` contains filtered,
  selected ordered `obj`/`url` entries, where `obj` is the model instance and `url` is always `None`: plain labels.
  Copied generic alert-items snippets must migrate immediately to the independent
  `crud_views/snippets/delete/protected_objects.html` body inside the shared alert frame. There is no legacy
  model-instance context collection. Keep the independent `has_protected_objects` guard and whole-form omission,
  including with hidden labels or previews disabled. Selected cascade links navigate to full pages from modals too.
  The shared `CRUD_VIEWS_DELETE_PREVIEW_LIMIT` defaults to 50; unset `cv_delete_preview_limit` inherits, positive
  integers cap and explicit `None` is unlimited. Strict raw diagnostics are `crud_views.E109` / `viewset.E265`;
  invalid effective values raise `ImproperlyConfigured`, including preview-off/non-strict requests.
  Selection is protected-first then depth-first, counting every visible occurrence including repeats/root and
  promoting permitted children of hidden nodes. `delete_preview_truncated` adds one truthful shortening notice;
  full summaries/redaction and `delete_preview_incomplete` remain independent. Render solo-root details even with
  empty summaries; root alone at limit one fills the cap, root plus a visible child overflows. Omit empty detail frames.
  Copied outer guards must include `related_objects` and `delete_preview_truncated`. Full inspection/filtering and
  deletion enforcement remain unchanged; the cap does not bound total graph memory or total queries. Provider/filter
  model-instance inputs and the selected cascade URL hook remain unchanged. See the executable
  [content/snippet/body migration](docs/migrating-1.0.md#copied-delete-templates-with-incomplete-previews).

- **Action tooltips** (#304): context/list icon-only `cv_title` now uses the existing short caption with full-caption
  fallback, while the full hidden `cv_label` stays unchanged. Visibly labelled context/list/card overflow items
  no longer emit automatic titles, removing the context-menu native-title exception. Copied action/menu leaves
  must migrate immediately; see the tested [migration](docs/migrating-1.0.md#action-tooltips).
  Visible inline modes retain their existing no-generated-tooltip behavior; this does not claim a separately
  reproduced visible-label defect. Card/form captions, application-owned attributes and tooltip lifecycle remain unchanged.

- **Dynamic Cancel navigation and copied Cancel templates.** Standard form views now default to
  `cv_cancel_keys="auto"`, returning to accessible list/card/detail origins with captured query state.
  Cancel is omitted when neither origin nor fallback is accessible; invalid configured fallbacks report
  `viewset.E256` / `ImproperlyConfigured`. Copied key-only Cancel templates must migrate immediately to
  guarded `cv_cancel_url`, and custom helpers must filter omitted buttons. Explicit `cv_cancel_keys=None`
  preserves static cancellation. See [the migration](docs/migrating-1.0.md#dynamic-cancel-navigation).

- **Page-owned forms and helpers.** `cv_render_form` always rejects application `form_tag=True`. With compatible
  helpers, detectable unused wrapper settings warn normally and raise in strict mode; outer attributes are
  never transferred. Migrate immediately using the [helper/page recipe](docs/migrating-1.0.md#page-owned-forms-and-helpers).
- **Copied form and workflow templates.** Inner copies must consume the selected `cv_form_helper`; copied
  workflow action bodies must call `cv_render_form`. Legacy bypass copies can emit duplicate tokens without
  automatic diagnosis. See [both migrations](docs/migrating-1.0.md#copied-form-and-workflow-templates).
- **Standalone library form wrappers.** Library helpers now set `form_tag=False`, so standalone crispy emits
  fields and its existing token without a wrapper. Add a caller-owned form without a second token using the
  [standalone recipe](docs/migrating-1.0.md#standalone-library-form-wrappers).

- **Heading hosts and sizing.** Copied page/modal/group titles must use the heading icon projection and place
  host classes on the title-bearing heading or button. Sizing now comes from `heading:size-1` through
  `heading:size-6`; the old separate page icon block is superseded, and split-card icons use heading-group
  slots instead of hardcoded `text-default fs-5`. See the tested
  [migration](docs/migrating-1.0.md#heading-hosts-and-sizing).
- **Interactive object-detail templates and targets.** Copied tabs/accordion templates must consume the shared
  component/group ID and selection projection. Title-derived IDs are replaced by scoped targets; tabs select
  the first panel and initialize keyboard behavior through the extension asset. See the tested
  [migration](docs/migrating-1.0.md#interactive-object-detail-templates-and-targets).
- **Removed card label keyword.** Any supplied Python `CardAction.no_label` value, including `False`, is rejected
  with a `label_mode` migration error. The obsolete template `cv_no_label` guard is removed: stray context is
  harmless and unprojected. See the tested [migration](docs/migrating-1.0.md#removed-card-label-keyword).
- **Conditional bound markers and lifecycle.** Copied conditional templates must render the exact bound
  `cv_toggle_field`/`x_formset.cv_toggle_field` name; unprefixed suffix matching is removed. Use the repeat-safe
  `cv.initConditional(root=document)` and `cv.initFormsets(root=document)` for custom insertion. Native formset
  buttons retain semantic hooks and owning-form scope; copied controls must test `'DELETE' in form.fields`
  for native row deletion eligibility, independently of Add/Move. See the tested
  [migration](docs/migrating-1.0.md#conditional-bound-markers-and-lifecycle).
- **Conditional clearing and E312.** Off groups use supported field-aware empty values instead of universal `None`.
  File/image references clear with `False`; explicit `None` retains them. Trusted server-disabled fields retain
  native validation. Unsupported automatic pairs now fail `crud_views.E312` (replacing W320), or raise descriptive
  runtime `ImproperlyConfigured`. Inherited/model/uniqueness constraints still apply. See the executable
  [migration](docs/migrating-1.0.md#conditional-clearing-and-e312).
- **Formset row validation before saving.** Active edit-only extras and missing/foreign/filtered/mismatched
  existing row IDs reject the whole submission before save hooks, including with custom inline cleaning
  or repeated native recleaning on accepted package/native adapters.
  Inactive conditional skip/purge policy is retained. See the
  [migration](docs/migrating-1.0.md#formset-row-validation-before-saving).

- **Custom modal adapter lifecycle.** Modal adapters must now provide `onHidden(modalEl, callback)` returning
  an idempotent unsubscribe function. Notify only after hiding completes and the focus trap is released.
  Bootstrap/Tabler factory consumers receive the method automatically; hand-written adapters must migrate now.
  Missing or malformed hooks fall back to full-page navigation. See the
  [migration](docs/migrating-1.0.md#modal-adapter-completed-hide-lifecycle).

- **Guardian configured content-type defaults.** `GuardianViewSet` discovers default/custom permissions only on
  Guardian's configured content type. With the polymorphic-base resolver, Car now infers `app.view_vehicle`
  and Vehicle custom keys instead of Car defaults; child-only permissions are no longer inferred. Explicit
  mappings stay exact and incompatible mappings retain Guardian's errors. Restart or create a fresh ViewSet
  after changing the resolver/permissions. See the executable
  [migration](docs/migrating-1.0.md#guardian-configured-content-type-permissions).
- **Delete preview field ownership.** Frozen `DeletePreviewBoundary` now includes the declaring `field_model`.
  Providers must select exact supplied descriptors by owner as well as source model and field name; copied
  ownerless field descriptors fail immediately with `ValueError`. Different owners' same-name relationships
  remain independently incomplete; model-delete descriptors retain `field_model=None`. See the executable
  [provider migration](docs/migrating-1.0.md#describing-custom-deletion-effects).
- **Delete preview overrides and model signatures.** `cv_get_related_objects()` overrides now fail `viewset.E263`
  and raise `ImproperlyConfigured` without invocation. Use boundary-scoped `cv_get_delete_preview` descriptions and
  `cv_filter_related_objects` redaction ([migration](docs/migrating-1.0.md#safe-deletion-preview-overrides)). Custom
  model methods must accept keyword `using` or forward `**kwargs`; inspectable incompatible signatures fail
  `viewset.E264`, opaque ones fail at runtime. Custom delete atomic overrides must use the pinned
  `cv_get_delete_db_alias()` accessor ([migration](docs/migrating-1.0.md#delete-method-signatures-and-database-selection)).
- **Guardian permission keys.** `assign_perm`, `remove_perm` and `get_objects_for_user` now raise descriptive
  `ValueError` instead of `KeyError` for unknown keys. Empty and non-string keys are programming errors, validated
  before inactive shortcuts, target queryset access or Guardian calls/writes. Alternatives list actual configured
  keys, with no normalization. See [migration](docs/migrating-1.0.md#guardian-permission-keys).
- Incomplete or incorrectly ordered custom nested Guardian view compositions now fail system check `crud_views_guardian.E001` and raise
  `ImproperlyConfigured` before request processing. Pair `GuardianParentPermissionMixin` with
  `GuardianObjectPermissionMixin` for object views or `GuardianQuerysetMixin` for list/card views, or use the
  shipped Guardian view classes. See [migration guidance](docs/migrating-1.0.md#custom-guardian-child-view-compositions).

- A button container with no items renders nothing (#265). A toolbar, list row or card whose actions are all hidden
  for the user no longer renders an empty `<fieldset aria-label="Actions">` (or `div`) with its
  `cv-<location>-container` attribute; JavaScript or CSS that expects that attribute in every row must handle its
  absence.
- `tags/button/container.html` no longer receives `cv_container_tag` (#266). The element comes from the new
  `<location>:container-tag` key; an override of the leaf reads `cv_layout.tag` and `cv_layout.label`, and an
  override of `context_actions.html`, `columns/actions.html` or `card.html` that passed another tag sets the key
  instead. The default `aria-label` "Actions" is now translated.
- Every alert renders through one frame, `crud_views/tags/alert.html` (#250). The dicts `{% cv_messages %}` hands
  to `tags/messages.html` drop `css_class` and `message`; they are `crud_views.lib.messages.alert_data()` dicts
  with `level` (`error`, `warning`, `success`, `info`, `debug`) and `text` instead. `ALERT_CLASSES` and
  `ICON_NAMES` are gone; `LEVELS` maps the message levels onto the five words, and the icon name is
  `message-<level>`. A project or theme override of `tags/messages.html` that reads the old keys renders
  `class="alert alert-"` with an empty body and raises nothing: delete it and override `tags/alert.html` instead
  (crud_views_tabler ships its update with this release).
- The dismissible alert's close control in `crud_views/tags/alert.html` carries `data-cv-alert-dismiss` instead of
  `data-bs-dismiss="alert"`. `viewset.js` hands the control's nearest `role="alert"` frame to the new
  `cv.adapters.alert.close(el)`, whose default uses Bootstrap's `Alert` component when the namespace has one and
  otherwise removes the frame, so the X also closes without Bootstrap's JavaScript and in alerts inserted after page
  load. Closing needs the core scripts `adapters.js` and then `viewset.js`, which `{% cv_js %}` renders. A copy of the
  frame that keeps only `data-bs-dismiss="alert"` still closes through Bootstrap's own data API while its Bootstrap
  frame markup and Bootstrap's JavaScript are there, but never reaches the adapter; replace the attribute instead of
  adding the new one next to it. A theme that replaces the whole `cv.adapters` map after core loads must now provide
  `alert.close(el)` (for example `cv.bootstrapAdapters(ns).alert`), or the close control throws a `TypeError`; a
  partial map assigned before `adapters.js` loads gets the default. The frame's Bootstrap classes are unchanged; see
  [Migrating to 1.0.0](docs/migrating-1.0.md#contract-changes-in-templates-you-still-override) and the
  [custom alert frame](docs/reference/theme.md#custom-alert-frame) recipe.
- Card list pagination (`crud_views/snippets/pagination.html`) has accessible markup, and its arrows come from the
  icon registry. The `&laquo;` / `&raquo;` text arrows are now the `page-previous` / `page-next` icons
  (`fas:chevron-left` / `fas:chevron-right`; `chevron-left` / `chevron-right` in `BOOTSTRAP_ICONS`), each followed or
  preceded by a visually hidden, translated `previous` / `next` label. The current page's `.page-item` carries
  `aria-current="page"`. A disabled end is `<a class="page-link" aria-disabled="true">` without `href` instead of a
  `<span>`, and the `<nav>`'s `aria-label` is translated. CSS or tests that target `.disabled > span.page-link` or
  the arrow characters need updating. A theme that overrode the template only for icons can delete the override and
  map the two icon names instead (#241).
- Table pagination (`crud_views/table/bootstrap5.html`) has the same accessible markup as the card pagination. The
  arrows are the `page-previous` / `page-next` registry icons with translated hidden `previous` / `next` labels
  instead of visible text with `&laquo;` / `&raquo;`. The current page is a `<span class="page-link">` in an
  `li` with `aria-current="page"` instead of a link. The missing direction renders as a disabled `li` with
  `<a class="page-link" aria-disabled="true">` and no `href` instead of being left out, and the range's `...` items
  use the same disabled markup instead of looking like page links. The `<nav>`'s
  `aria-label` is the translated `pagination` instead of "Table navigation". The new class key
  `pagination:hidden-label` (default `visually-hidden`) styles the hidden labels of the table and card paginations
  alike; the card's default markup is unchanged. The django-tables2 block names stay, but `pagination.previous` and
  `pagination.next` now also run on the first and the last page: an override that calls
  `table.page.previous_page_number` or `table.page.next_page_number` must first test `table.page.has_previous` /
  `table.page.has_next`, or that end raises `EmptyPage`. See
  [Migrating to 1.0.0](docs/migrating-1.0.md#table-pagination-overrides).
- The filter toggle's icon spans are hidden with the `hidden` attribute instead of Bootstrap's `d-none` class, and
  `list.filter.js` flips `hidden`. A project override of `crud_views/tags/context_action_filter.html` that still
  renders `class="d-none"` shows the wrong icon after the first click: render `hidden` instead (#232).
- `CrudView.cv_get_context()` takes a keyword-only `location` parameter, and every button path passes it. A project
  override with the old four-parameter signature raises `TypeError` on the first toolbar after upgrading: accept
  `location` (or `**kwargs`) and pass it on to `super()` (#216).
- `django-bootstrap5` is no longer a dependency. Nothing in the shipped packages used it — only the example and
  test base templates did — so it is gone from `pyproject.toml` rather than moved to an extra. A project that
  renders flash messages with `{% bootstrap_messages %}` should switch to `{% cv_messages %}`; one that uses
  `{% bootstrap_css %}`, `{% bootstrap_javascript %}` or any other `django_bootstrap5` tag must now install
  `django-bootstrap5` itself and keep `django_bootstrap5` in `INSTALLED_APPS` (#221).
- Labelled inline card buttons now render their icon as well as their text (#213). Earlier releases showed the text
  only. `CRUD_VIEWS_LABEL_MODE_DEFAULTS = {"card": "label"}` restores the old markup for every card view of the
  project; `CardListView.cv_card_actions_label_mode = "label"` for one view; `CardAction(label_mode="label")` for one
  button.
- **Card label-mode attribute:** `CardListView.cv_card_actions_label_mode` now reads `None` by default instead of the
  resolved string `"both"`; `None` means the `"card"` entry of `CRUD_VIEWS_LABEL_MODE_DEFAULTS`
  ([setting](docs/reference/settings.md#label-mode-configuration),
  [resolution](docs/reference/action_menus.md#card-label-mode-resolution)).
  Without configuration the resolved mode is still `"both"` and the rendered output is unchanged, but Python code or a
  template that reads the raw attribute as a mode gets `None`. `cv_get_card_actions_label_mode()` resolves
  class-level defaults and stays callable on the class; calling it through an instance still reads class
  configuration. Read the effective per-action `cv_label_mode` stamped on the button context or returned by
  `cv_get_card_action_data()`. A view that assigns the attribute on a class or instance keeps its choice, including
  `as_view()` and per-request assignment.
- A 0.29 or 0.30 override of `crud_views/tags/card_action.html` that branches on `cv_no_label` no longer gets that
  key: the card action context carries `cv_label_mode` instead. Move the markup into `tags/button/action.html`,
  which branches on `cv_label_mode` (#253), and replace removed Python inputs with `label_mode="icon"`.
- `cv_label_visible` has left the leaf contract; `cv_label_mode` (`"label"`, `"icon"` or `"both"`) replaces it. A
  project override of `crud_views/tags/button/action.html` must branch on the new key.
- `cv_button_data()` ignores an obsolete template `cv_no_label` context variable and never projects it to the
  leaf. Use `cv_label_mode`; Python `CardAction.no_label` is rejected on presence (see migration above).
- A new `viewset.E210` rejects an unknown `label_mode` or a set `cv_card_actions_label_mode`.
- `cv_modal_size` takes the semantic tokens `""`, `"sm"`, `"lg"` and `"xl"`. `modal-*` values fail `viewset.E250`
  with the replacement in the message.
- The modal partial's close button uses `data-cv-modal-dismiss` (a project override of `crud_views/modal/content.html`
  with `data-bs-dismiss` keeps working under the Bootstrap adapter). `{% cv_config %}` renders the shell through
  `crud_views/modal/shell.html`.
- Custom JS calling `cv.cvModalOpen(url, "modal-lg")` and hand-written `data-cv-modal-size="modal-lg"` in project
  templates must move to the tokens (`"lg"`); `viewset.E250` cannot see them and they silently get the default size.
- `CRUD_VIEWS_FILTER_RESET_BUTTON_CSS_CLASS` is removed and fails `crud_views.E360` while defined. Use
  `CRUD_VIEWS_BUTTON_CLASSES = {"form:filter-reset": "..."}`.
- The tags `cv_submit_button`, `cv_cancel_button` and `cv_delete_button` and their templates are removed; the crispy
  forms build their buttons with `Submit`, `Button` and `Reset`.
- **Form buttons** render as `<button>` elements through the new leaf `crud_views/tags/button/form.html` (#257). This
  covers every `Submit`, `Button` and `Reset` of `crud_views.lib.crispy` in a crispy layout: the create, update,
  custom-form, delete and workflow forms and the list filter's Apply and Reset. The default names, values, ids,
  classes and `data-cv-cancel-url` are unchanged; the text moves into a `<span>`. CSS, JavaScript and tests that
  select `input[type="submit"]`, `input[name="reset"]` or `input#filter-button` must select `button` instead. A click
  still posts the clicked button's `name=value` (`delete=Delete`), in the modal too, and the delete view still needs
  only its confirmation field. Crispy's rule for names of several words is kept (`"Search the Site"` is submitted as
  `search-the-site`). Values and labels are literal text: crispy rendered a button value as a template, so a value
  such as `{{ request.user }}` used to show the user and now shows itself. A custom button template (`template=`, a
  subclass `template`, `%s` pack names included) receives the `cv_*` form leaf contract instead of crispy's `input`
  object: `input.value` becomes `cv_value`, `input.name` `cv_name`, `input.id` `cv_id`, `input.flat_attrs`
  `cv_flat_attrs`. Each reserved attribute renders once: an extra `type`, `name` or `value` keyword is dropped,
  `css_id` wins over an extra `id`. A `tag` keyword, which crispy rendered as an attribute, is no longer one: it
  accepts only `None`, `"button"` and `"a"` (a [cancel link](docs/reference/buttons.md#cancel-links)), and any other
  value raises `ValueError` when the button is built. A layout button whose `slot` is not `form:<kind>` with one of the five form kinds
  (`submit`, `cancel`, `delete`, `filter-submit`, `filter-reset`) raises `ValueError` when it renders: pick the
  matching kind and restyle it with `css_class` or a `form:<kind>:<mode>` class key. Buttons added with
  `helper.add_input()` keep their old input markup and any slot, without a warning. The filter's Apply and Reset are
  layout buttons now: they render in their own `FormActions` group before the template pack's inputs wrapper, which
  keeps the hidden `sort`, order and direction inputs with their names, values and margin, and clearing
  `helper.inputs = []` no longer removes them; override the filter helper's `get_form_actions()` to return `None`
  instead. An icon-only form button without a usable icon raises under `CRUD_VIEWS_STRICT`, otherwise it shows its
  label. See [Migrating to 1.0.0](docs/migrating-1.0.md#form-buttons).
- `CardAction.variant` defaults to `None`, the target view's variant: a card action on a create view without an
  explicit variant uses the primary slot, currently rendered as `btn-outline-primary` by the stock card defaults.
- `cv_actions_menu` no longer passes `cv_menu_wrapper_class` / `cv_toggle_class`; theme overrides of
  `actions_menu.html` / `actions_menu_toggle.html` use `{% cv_button_class %}`.
- `tags/context_action.html`, `tags/list_action.html`, `tags/card_action.html` and `tags/actions_menu_item.html` are
  one-line logic templates. Overrides from 0.30 keep working; new overrides go to `tags/button/action.html`,
  `menu_item.html` and `container.html`.
- `tags/actions_menu_item_label.html` keeps its 0.30 body, minus the `d-inline-block` on its icon placeholder
  (#227, `.cv-icon-fw` provides the display), and is kept only for 0.30 overrides of `tags/actions_menu_item.html`.
  The stock menu item leaf uses `tags/button/menu_item_label.html`, so a theme override of the old label include no
  longer affects the stock menu; move it to `tags/button/menu_item_label.html`.
- DOM changes: one attribute order for all buttons; card buttons carry `cv-key`; card POST actions render
  `<button type="button">`; the active toolbar action carries `aria-current="page"`; the card row carries
  `cv-card-container`; card menu forms render before the row; the crispy cancel button renders `btn btn-secondary`
  (was `btn btn btn-secondary`) and the filter reset `btn btn-secondary` (was `btn btn-inverse btn btn-secondary`).
- The Delete label is translatable.
- DOM changes for tooltips (#202): icon-only action buttons, the filter toggle, the card-order toggles and the formset
  controls carry `data-cv-tooltip="<location>"` next to their `title`; the formset controls' `title` is the translated
  text of their `aria-label` (`Move up`, `Move down`, `Add row`, `Delete row`), no longer `up` / `down` / `add` /
  `delete`; the object-detail property-detail button uses `title` instead of `data-bs-title`. With Bootstrap's
  JavaScript loaded these buttons now show Bootstrap tooltips instead of the browser's `title` tooltip; opt out with
  `cv.adapters.tooltip = {init() {}}`.
- `formsets/control.html` overrides without `data-cv-class` / `data-cv-class-danger` no longer recolour the delete
  toggle.
- A list or card button whose target is the current view now renders `active`.
- **HTTP DELETE on delete views** returns 405. Every package delete view (core, Guardian and polymorphic) used to
  inherit Django's `DeletionMixin.delete()`. An HTTP `DELETE` request therefore removed the object without the
  confirmation form, `cv_check_delete_protection()` or the form hooks. That inherited route was never a documented
  package API. The 405 comes after the existing login, permission, parent and state gates, so their redirects, 403s
  and 404s are unchanged; an inactive Guardian user gets 403. The `Allow` header and `OPTIONS` no longer list
  `DELETE`, also on a subclass that adds `"delete"` back to `http_method_names`. `DeleteView.http_method_names` no
  longer contains `"delete"`. Clients and tests that sent `DELETE` must post the confirmation form. Django's
  `delete()` method is left in place, so Django 4.2 emits no `DeleteViewCustomDeleteWarning`. See
  [Migrating to 1.0.0](docs/migrating-1.0.md#http-delete-on-delete-views).
- **`GuardianViewSet` no longer accepts `cv_guardian_accept_global_perms`.** The key never changed access: the
  global-permission fallback has always been read from each view class. Passing it now, as `True` or `False`, raises
  a Pydantic `ValidationError` that names the per-view replacement, and nothing is registered. Set
  `cv_guardian_accept_global_perms = True` on each Guardian view class that should accept global model permissions.
  `GuardianViewSet.get_objects_for_user()` stays strict and has no global-permission option. See
  [Migrating to 1.0.0](docs/migrating-1.0.md#the-guardianviewset-global-permission-key).
- **Delete previews and protected objects.** With `cv_show_related_objects`, `protected_objects` now holds filtered
  selected ordered `obj`/`url` entries: `obj` is a protected model instance the user may view, and `url` is always
  `None` (core label visibility: model-level `view_<model>`; Guardian: object or group grants, plus a
  global permission when the delete view's `cv_guardian_accept_global_perms` allows it). The new
  `has_protected_objects` says whether protected objects block the deletion at all. The stock templates show one
  generic blocked notice from it, also when every label is hidden. A copy of `view_delete.content.html` or
  `snippets/delete/related_objects.html` that tests `protected_objects` loses the notice when the user may view none of
  them: test `related_summary or has_protected_objects or related_objects or delete_preview_truncated` around the include and `has_protected_objects` around the
  notice. A custom `cv_filter_related_objects` must now filter `related.protected` too, starting from `super()`.
  Inspection is read-only and supported-path counts may be partial; `delete_preview_incomplete` is always present.
  Copies of the content/snippet/body templates must use the structured entries and preserve the independent
  warning, partial-count heading and whole-form omission while blocked
  ([tested recipe](docs/migrating-1.0.md#copied-delete-templates-with-incomplete-previews)). The aggregate
  disclosure policy is unchanged. The always-present flag and form/POST changes are covered below. See
  [Migrating to 1.0.0](docs/migrating-1.0.md#delete-previews-and-protected-objects).
- **Blocked deletions.** `has_protected_objects` is present on every delete page, regardless of
  `cv_show_related_objects`. The stock `view_delete.content.html` renders no confirmation form while it is true,
  including no form-contained cancel control. With all labels hidden, the notice now has a heading without a colon
  and one explanatory sentence; labelled copy is unchanged. A confirmed POST on a genuinely `PROTECT`- or
  `RESTRICT`-blocked target returns the protection page (200 full page / 422 modal) with nothing deleted, instead of
  reaching deletion when the early check blocks. Fresh native protection is translated only for exact Django
  `Model.delete` before custom collection callbacks have been entered. Actual ordered/polymorphic/custom methods
  retain their `delete(using=...)` behavior and stale failures propagate. A custom callback returning before a later
  block can already have effects; non-atomic writes and external effects need application handling. Code/tests that
  expected `ProtectedError` and copied templates need the
  [migration steps](docs/migrating-1.0.md#blocked-deletions).
- **Guardian manage context.** `guardian_config["cv_guardian_accept_global_perms"]` is gone, so a manage template
  that reads it renders empty. Read `guardian_config.get_objects_for_user` (the helper's fixed strict policy) and each
  `views.<key>.guardian_policy` (`global_fallback_applicable`, `cv_guardian_accept_global_perms`, `effective_policy`)
  instead. The stock page shows a per-view "Global permission fallback" table. Who may open the page is unchanged.
  See [Migrating to 1.0.0](docs/migrating-1.0.md#the-guardian-manage-page).
- **Nested Guardian create access helpers.** `cv_has_access(user, obj)` and
  `cv_create_has_access(user, view, parent_obj)` on a nested `GuardianCreateViewPermissionRequired` used to return
  `True` for any object that was not a parent instance. The nested create's `cv_has_access` now denies every
  argument; `cv_create_has_access` accepts only:
    - a concrete-compatible supplied parent, which takes priority, including under a proxy-declared parent;
    - for `ForeignKey` nesting, an instance of the create view's declared model fitting solely as a child,
      whose actual parent is read through `ParentViewSet.get_attribute()` and checked against the same concrete
      model. A Book now honors its Publisher's create permission instead of always passing.

  Unrelated objects, own children with a missing parent, and `None` deny, superusers included. An own child of
  `ManyToMany` nesting also denies: its object cannot name the URL parent, so an object-only control or
  `cv_context_has_permission:"create"` on such a child's page stays closed. Explicit-parent helper calls, the URL-bound
  child list control and direct create GET/POST under an authorized parent keep working. The helpers check permission
  only. Rendered create controls on child pages pass the actual parent to `cv_action_enabled`, while label templates
  keep the page object. Top-level create still checks the model-level `add_<model>` permission. See
  [Migrating to 1.0.0](docs/migrating-1.0.md#nested-guardian-create-access).

### Removed

- **Unused configuration template** (#437): removed `crud_views/shared/config.html`, which had no
  callers and was not part of the documented template override contract.

- The unused `crud_views/detail/` templates (`field.html` and `widgets/attrs.html`, `widgets/bool.html`,
  `widgets/display.html`) are gone, together with the `cv_is_true`, `cv_is_false` and `cv_is_list` template
  filters that only those templates used (#217). They were leftovers of the crispy property-display draft whose
  only consumer, `lib/views/detail_layout.py`, was removed in 33584ff; `crud_views_object_detail` renders detail
  pages today. `field.html` also hardcoded four `bootstrap5/layout/*` includes, so it ignored
  `CRISPY_TEMPLATE_PACK` — a new test keeps any `bootstrap5/` template path out of the shipped templates.

### Changed

- **Card action emphasis** (#466): stock card actions now use outline buttons that are unfilled at rest.
  Details keeps its primary outline and remains distinct from ordinary actions such as Edit. Native Bootstrap
  hover, focus and active fill is unchanged. See
  [Button emphasis](docs/reference/buttons.md#emphasis) for the Presentation-tier guidance. To restore the
  previous appearance, set:

  ```python
  CRUD_VIEWS_BUTTON_CLASSES = {
      "card:primary": "btn btn-primary btn-sm",
      "card:secondary": "btn btn-secondary btn-sm",
      "card:danger": "btn btn-secondary btn-sm",
      "card:menu-toggle": "btn btn-secondary btn-sm",
  }
  ```

- **Workflow display metadata** (#437): `WorkflowInfo` now has translated field labels and the
  display names "Workflow entry" / "Workflow entries" ("Workflow-Eintrag" / "Workflow-Einträge"
  in German). The user field is labelled "Actor" / "Akteur". Migration `0003` records this
  metadata without changing the database schema or Python model name.
- **German translation checks** (#437): PR and release lint run `nox -s i18n` to check all six
  catalogues through isolated Django/gettext extraction and compilation, plus focused German
  renders. The guard rejects missing, stale, untranslated or fuzzy messages and mismatched PO/MO
  pairs while allowing extraction-date and source-line changes. Completely unmarked new text
  still needs review; see the [translation workflow](docs/development/i18n.md).

- **Naming-check diagnostics** (#436): `viewset.E002`, `E003`, `E200` and `E201` now identify the
  class/context, attribute and rejected value alongside the existing naming rule. Missing attributes
  report that they do not exist or are not set. Check IDs are unchanged.

- **Shared Guardian object grants** (#385): package own-object and ancestor checks reuse loaded grants on the
  Python user while each destination keeps independent permission/state checks. Normal requests get fresh
  users; tests, shells or background work retaining a user should re-fetch it after permission changes to
  start a new grant lifetime. After a refused workflow transition, the scoped reload can render the form's
  error using grants already loaded in that request, with no subsequent write; after revocation the next
  normal authenticated request returns 403. Scope and action-state checks remain active. See
  [Guardian grant lifetime and measured costs](docs/reference/guardian.md#object-grant-lifetime).

- **Compact formset gutters** (#394): heading and field rows now use Bootstrap's `gx-3` utility,
  retaining their existing component hooks and standard-spacing-scale alignment. Copied/custom headings
  must retain or add `gx-3` alongside `row` and `cv-formset-compact-headings`; the stylesheet no longer
  supplies the gutter. See [compact theme guidance](docs/reference/formsets.md#compact-theme-surface-and-exclusions).

- **Default table ordering** (#393): stock sort icons now appear on first load for effective
  `Meta.order_by` or constructor ordering without a sort query parameter. This is nonbreaking.

- Full-page workflow actions now participate in the shared form frame, including the no-transitions message.
  History remains first and outside that frame; a table-only responsive wrapper keeps wide history scrolling
  local. Copied action templates need the frame inheritance to participate; see the
  [updated copy recipe](docs/migrating-1.0.md#workflow-action-body). Model signatures, permission/transition
  behavior and supported generic modal routing are unchanged (#319).

- An icon-only action button (context toolbar, list row or card) whose icon is empty no longer renders as an
  invisible button (#264). Under `CRUD_VIEWS_STRICT` (default `DEBUG`) `cv_button_data()` raises `ValueError`;
  otherwise the button renders its label, as in `"label"` mode, and a warning is logged. pytest-django runs tests
  with `DEBUG=False`, so set `CRUD_VIEWS_STRICT = True` in your test settings to make such buttons fail the tests.
  `CRUD_VIEWS_STRICT` is now documented in the settings reference.
- The delete page's protection and related-objects alerts and the guardian manage page's config alert render
  through `tags/alert.html`, so they gain `role="alert"` and the level's `message-*` icon before the heading. Their
  markup is otherwise unchanged (#250).
- The hidden POST forms behind list and card actions (`tags/list_action_form.html`) carry the `hidden` attribute
  instead of Bootstrap's `d-none` class, so no shipped template uses `d-none` any more (#232).
- `docs/reference/theme.md` lists the templates that follow Bootstrap's dropdown DOM (`tags/actions_menu.html`,
  `tags/actions_menu_toggle.html`, `snippets/language_selector.html`): a theme with a different dropdown overrides
  them rather than registering classes (#232).
- The button leaves `tags/button/action.html`, `tags/button/menu_item.html`, `snippets/card_order.html`,
  `tags/actions_menu_toggle.html` and `tags/context_action_filter.html` take `active`, `flex-grow-1` and
  `visually-hidden` from the class table instead of hard-coding them; the rendered defaults are unchanged, and a
  project override of a leaf keeps rendering whatever it holds. The menu item's icon placeholder drops
  `d-inline-block`, which `.cv-icon-fw` already provides. A rendering guard in the suite fails on any class in the
  button chain that is neither a table value nor `cv-`-prefixed; `dropdown-toggle` and `d-none` are the named
  exemptions, tracked in #232 (#227).
- jQuery is no longer required by core pages (formsets and jQuery-based extensions only).
- `adapters.js` is the first core script (pipeline bundles pick it up through `cv_sources`).
- The filter toggle carries `aria-expanded` / `aria-controls`. Overrides of `crud_views/tags/context_action_filter.html`
  should add both (`aria-controls="filter-collapse"`; the `#filter-collapse` id is a contract). Without
  `aria-expanded` the state is read from the panel's visibility.
- `formset.js` retries once on `window` `load` when jQuery is not there yet, so a deferred jQuery works.
- `modal.js`, `list.filter.js` and `viewset.js` use the DOM API. The modal submit forwards the clicked submit button
  (`event.submitter`) in the posted form data; the filter reset keeps `sort`, `order` and `dir` (URL-encoded).
- The Bootstrap `modal.setSize` adapter swaps only the size class and keeps other classes on `#cv-modal-dialog`;
  `collapse.toggle` returns `false` while the panel is animating and the filter toggle then leaves its state alone.

### Fixed

- **Complete German catalogues** (#437): all six shipped apps now provide complete active German
  translations, including formset errors and Guardian permission-policy explanations.
  Object-detail owns its `Property` / `Value` translations without depending on Guardian.
- **Translated list headers and property counts** (#437): the stock `Object` / `Action` headings
  now translate, and accordion badges correctly render singular and plural property counts
  (`Eigenschaft` / `Eigenschaften` in German).

- **Workflow state sorting** (#436): the example, reference documentation and test-app tables now order
  state badges by the stored `state` field, so sorting by state returns a page instead of a 500.

- **Polymorphic form selection** (#436): create GET and POST requests with unknown or foreign content-type
  IDs now return 404. A selected subtype absent from a configured form map returns 404 on both create and
  update; missing or empty form maps remain configuration errors. The subtype picker is unchanged, so
  configure forms for every subtype it offers.

- **Example Campaign ordering** (#436): the ordinary list defaults to name order without pagination warnings.
  The example's `0003_campaign_ordering` migration follows `0002_translatable_verbose_names` and changes
  model options only, preserving the verbose names without changing stored data or the table layout.

- **Experimental navigation dropdowns** (#423): dropdown links now use Bootstrap's own item styling,
  keeping their text readable inside a dark navbar. The separate `experimental-navigation-top:dropdown-link`
  class slot allows themes to customize those entries independently of top-level links. Top menus retain
  standard Bootstrap positioning and sizing; each dropdown opens beneath its own item.

- **Guardian create supplied parents** (#418): concrete-compatible supplied parents now keep their row identity,
  including under proxy declarations. A Folder that also fits the child model checks its own PK; pass
  `folder.parent` explicitly for the containing row. Single-FK resolution is limited to declared-model
  child-only inputs. Already supplied parents add no ancestor-row lookups; configured permission/grant queries
  remain. See the [migration advice](docs/migrating-1.0.md#nested-guardian-create-controls).

- **Registered public link targets** (#418): `check_link_access` now requires exact class identity in the
  target's own ViewSet registry before permission or state hooks. Inheriting `cv_viewset` and `cv_key` alone
  raises the prefixed `ImproperlyConfigured` error. Explicitly registered subclasses, custom keys independent
  of `cv_key`, and the registered list-to-card alias remain valid. Request authorization is unchanged; see
  [caller validation](docs/reference/link_access.md#caller-inputs-and-validation).

- **Modal events on prefixed libraries** (#403): the stock modal adapter observes `hide.{prefix}.modal` /
  `hidden.{prefix}.modal` with the registered data prefix, so closing a CoreUI modal is seen (session release,
  focus return, replacement open). `bs` stays the default; the prefix is read once per modal element. The
  missing-component error no longer names Bootstrap.

- **Prefixed table sort icons** (#393): icons now follow bound-column ordering, matching
  `aria-sort` even when the table uses a prefixed sorting query parameter.

- **Pydantic 2.2.1 compatibility:** Resource initialization uses public class field metadata and
  preserves real `pk` fields inherited beneath an instance alias. In addition,
  `cv_manage_view` retains partial reports for invalid section data without relying on a newer
  validation-error API. Formset `parent` and `children` declarations use recursive `FormSet` types,
  preventing startup warnings and rejecting invalid nested nodes at the dependency floor. Trees may
  mix base and subclass declarations instead of requiring subclass-only related nodes on newer Pydantic.

- Read class annotations through Python's public inspection API so Python 3.15 manage diagnostics include annotation-only attributes and Guardian policies do not trigger false W280 warnings.

- Invalid nested formset fields now redisplay their errors instead of raising an `AttributeError`
  while checking whether the parent row is present. Classic and compact editors retain the submitted values.

- Unmarking a formset row for deletion now submits an empty hidden `DELETE` value instead of `"0"`,
  which Django treated as checked on the next POST. The existing row and its children are retained in
  both classic and compact layouts; native checkbox behavior is unchanged.

- **`Table` honours `Meta.sequence`.** A `Table` subclass's `Meta.sequence` was silently replaced by the
  default `("...", "actions")`; it is now used as written. Tables without a `Meta.sequence` keep `actions` last.
  An existing `Meta.sequence` that does not name `"actions"` now takes effect and places the Actions column first
  among the columns it does not list; add `"actions"` where you want it. Remove the column with
  `Meta.exclude = ("actions",)`. (#337)
- **Guardian missing permission declarations.** Guardian object and list gates
  (`GuardianObjectPermissionMixin.get_object`, `GuardianQuerysetMixin.get_queryset`) now raise
  `ImproperlyConfigured` naming the ViewSet, the view and the permission key, with a migrate/restart hint, when the
  view's `cv_permission` key has no entry in the ViewSet's permission map (for example a model whose migration has
  not run), instead of guardian's `TypeError`/`AttributeError`. `GuardianObjectPermissionMixin.cv_has_access`
  denies every actor, superusers included, in that case, as the core helper does.
  `GuardianQuerysetMixin.cv_has_access` denies too, so list and card links are hidden instead of leading to the
  error. Access is never granted on a missing key; configured applications are unchanged. See
  [permission key diagnostics](docs/reference/guardian.md#permission-key-diagnostics).

- **Core `ViewSet.default_permissions` vocabulary lookup.** Permission discovery on a cold core `ViewSet` now reads
  the resolved `ContentType` once instead of once per `Permission` row (a four-permission model went from five
  `django_content_type` queries to one; `GuardianViewSet` already did this). The mapping, codename suffix stripping
  (#33), the retry of an empty result (#151) and the Resource guard are unchanged.

- Default polymorphic type-selector labels capitalize the first character while preserving remaining casing,
  acronyms and lazy translations (#326). Choice IDs/order, filtering, custom forms, permissions, typed-create
  redirects and Cancel behavior remain unchanged; formatting adds no label queries.
- Object-detail group parsing accepts raw and typed `PropertyGroupConfig` entries mixed in either order,
  retaining typed-group identity (#326).

- **Core missing permission declarations** ([#318](https://github.com/jacob-consulting/django-crud-views/issues/318)):
  permission-required actions now deny missing/falsy mapping entries for every actor, including superusers,
  before checking user permissions. Existing request diagnostics and retry of empty permission discovery remain.
  See [inaccessible actions](docs/reference/inaccessible_actions.md#missing-core-permission-declarations).
- **Guardian parent-to-child collection links** ([#318](https://github.com/jacob-consulting/django-crud-views/issues/318)):
  context buttons and child card actions to shipped Guardian list/card views now check the configured permission
  on the exact URL parent, preserving custom access, create policy and independent state. Helper-less queryset
  compositions retain delegated access. Missing parent declarations can now fail hosting-page rendering;
  [scope and remaining gaps](docs/reference/guardian.md#parent-to-child-collection-links) remain explicit.

- The delete form's confirm checkbox now spans the full row (`col-md-12` instead of `col-md-4`), so its label
  no longer wraps in narrow containers such as modals (#308).

- Bootstrap tooltip transitions no longer run stale completion callbacks after modal content disposes their
  instance. Normal hover/focus animation, click hide and synchronous instance removal remain unchanged.

- The sdist ships only an allowlist (`src`, `tests`, `docs`, `examples`, `noxfile.py`, `README.md`,
  `CHANGELOG.md`, `LICENSE`, `pyproject.toml`); planning and tooling folders no longer end up on PyPI.
  `scripts/check_dist.py` checks every built wheel and sdist, in CI (`nox -s package`) and before publishing.
- Stock CRUD form rendering removes nested forms and duplicate CSRF tokens while preserving page-owned attributes,
  native controls and writes. Workflow uses the shared boundary; protected/no-choice full-page omissions and
  the inherited custom-form workflow modal body remain intact. See [ownership migration](docs/migrating-1.0.md#form-ownership-and-theme-adoption).

- Conditional groups that become missing/ambiguous after binding retain their last owned state while ancestor and
  independent disabled reasons still apply; restoring one exact checkbox retries its current state.
- Formset deletion eligibility follows each row's original bound index through movement/insertion. Native extra
  rows without a DELETE field retain permitted Add/Move/submission rather than throwing or gaining deletion.
- JavaScript tests separate ordinary Node-only `npm test` from required `npm run test:integration`, which uses an
  explicit `CV_FRAGMENT_PYTHON` and checkout `PYTHONPATH` and fails on a missing runtime. See
  [test commands](docs/reference/javascript.md#javascript-test-commands).

- **Delete inspection and write provenance (#282).** GET, invalid confirmation and early-blocked POST no longer
  execute deletion handlers, `SET`/default factories, private collection hooks, model deletion or delete signals.
  Unexpected ORM/provider errors propagate. Confirmed native deletion establishes protection origin at collection,
  preserving Django's SQL executor; custom callback/model/signal/hook/commit failures retain their exception and
  commit semantics. Actual join fields, distinct parent keys and concrete polymorphic parent preview counts are
  honored. See [delete lifecycle](docs/reference/delete_view.md#execution-order).
- **Delete database routing (#282).** One validated, instance-hinted write alias is pinned across inspection,
  deletion, the default atomic block and `on_commit`, including non-atomic execution. Guardian preview caches bind
  model and alias and hide labels on unsupported actor/auth/grant topology without clearing block state or counts.
  The tested topology and unresolved polymorphic helper/list limitation are explicit in
  [Guardian guidance](docs/reference/guardian.md#delete-preview-database-topology).
- **Guardian helper policy** is protected from accidental mutation by `MappingProxyType`; manage context exposes
  detached dictionaries. Per-view global fallback and manage access retain their existing policy.
- **Guardian delete preview no longer crashes on models without a view permission.** Its app-qualified permission
  lookup could not resolve auto-created through tables or models whose default permissions omit `view`, and could
  mismatch proxy roots or polymorphic children under a polymorphic `GUARDIAN_GET_CONTENT_TYPE`, causing confirmation
  GET/POST 500s. The preview now resolves against guardian's content type, fails closed for ordinary users and keeps
  active authenticated superuser parity with the core view. With per-view global fallback, labels consult
  `<ct.app_label>.view_<ct.model>`: `app.view_publisher` for `PublisherProxy` under the default concrete resolver,
  `app.view_vehicle` for `Car` under the polymorphic base resolver. A proxy-only `app.view_publisherproxy` grant does
  not authorize labels under default resolution; strict mode ignores global fallback. Auto-created through tables
  need no ContentType lookup or write. Other ViewSet queryset/helper paths are outside this preview fix. See
  [Guardian cascading deletes](docs/reference/guardian.md#cascading-deletes-with-per-object-permissions).
- **Formset row requests are authorized.** The AJAX request that adds a formset row (`?template=...`) used to render
  the row before the view's object was loaded. A user denied the editor, for example a Guardian user without the
  object permission, could therefore receive the row and its field choices. Each row request now runs the editor
  page's own gates first: the object permission and action state through `get_object()`, the parent and create gates
  on create views. Denied requests get 403, and a missing target or one under another URL parent gets 404. Nothing
  is rendered for them. The request's `template`, `pk`, `num` and `formset_parent_prefix_key` are then checked
  against the `FormSets` declaration and the stored foreign-key ancestry. Malformed or forged values, including
  non-ASCII digits, get 400 before rendering. Requests built by `formset.js` and the `{html, rows}` response are
  unchanged. Choices offered to users who may open the editor remain the form's business. See
  [The AJAX template endpoint](docs/reference/formsets.md#the-ajax-template-endpoint).
- **Unsaved UUID rows in formset prefixes:** an unsaved parent row is `None` in formset prefixes even when a UUID
  default already set its primary key. New-object create pages and extra rows with UUID keys used to render a random
  UUID that the POST rebuilt differently, so added nested rows did not bind. Saved rows are unchanged.
- **`formset.js` with integer keys of 10 and more:** the key parser read `12-0` as key `2`, so a row added under a
  parent with a multi-digit key got a prefix the POST never read, and its data was lost. It now reads the whole key.
- **Guardian parent `None` policy:** `cv_guardian_parent_permission = None` (or
  `cv_guardian_parent_create_permission = None`) used to skip the whole parent check. A child page then answered for
  a missing parent, and a create ran under a parent whose `cv_action_enabled` state was disabled. Now `None` skips
  only the permission check. The URL parent is still resolved (404 when missing), and a create view still runs its
  state check with that parent (403 when disabled). The create access helpers no longer crash with
  `AttributeError` under this policy, and they resolve the permission key exactly as dispatch does (`None`, not any
  falsy value, means "no check"). No child `add_<model>` permission is required. See
  [Parent Viewsets](docs/reference/guardian.md#parent-viewsets).
- **Inactive users under Guardian:** a logged-in user whose account is inactive (possible with
  `AllowAllUsersModelBackend`) got rows from Guardian list and card views (all of them for an inactive superuser), the
  formset row of an editor, and results from `GuardianViewSet.get_objects_for_user()` and the delete-preview label
  filter. Every Guardian view now answers such a user with 403. `cv_has_access`, `cv_create_has_access` and
  `GuardianQuerysetMixin.cv_has_access` return `False`, and `get_objects_for_user()` returns an empty queryset. Active
  superusers keep full access. See [Inactive users](docs/reference/guardian.md#inactive-users).
- **Instance card label modes:** `as_view(cv_card_actions_label_mode=...)` and per-request assignments retain their
  explicit choices ahead of the project floor. An instance reset to `None` uses the current card floor; subclass
  resolver hooks still handle instances without their own value. See
  [Card label-mode resolution](docs/reference/action_menus.md#card-label-mode-resolution).
- **Malformed stamped label modes:** a malformed truthy `cv_label_mode` on a button context no longer crashes a
  non-strict render. With `CRUD_VIEWS_STRICT` off it logs one warning per location and value and renders the
  location's configured floor; strict mode still raises `ValueError` naming `cv_label_mode`.
- **Filter toggle label mode:** the stock filter toggle follows the context label mode of its declared key, which it
  used to ignore (#262). `CRUD_VIEWS_CONTEXT_ACTIONS_LABEL_MODE = {"filter": "both"}`, a ViewSet or view map, or
  `FilterContextButton(label_mode="label")` selects `"icon"` (unchanged markup: hidden label, `title` and tooltip),
  `"both"` (icon and visible label, no `title` or tooltip) or `"label"` (visible label, without icons, host icon
  classes or icon-swap attributes), and the per-mode class keys `context:<variant>:<mode>` reach it. It has no target
  view, so the list view's `cv_context_action_label_mode` does not change it. The label stays constant while the panel
  opens and closes, and the default `Filter` is now translated (German catalog included). Without configuration the
  output is unchanged. A project that already sets `CRUD_VIEWS_LABEL_MODE_DEFAULTS["context"]` to `"both"` or
  `"label"` now gets that mode on the filter toggle too, wherever no page map, button `label_mode` or ViewSet/setting
  map names its key. A copied `tags/context_action_filter.html` keeps rendering the icon form; to support `"both"` and
  `"label"`, branch on the `cv_label_mode` its context now carries. See
  [The filter toggle](docs/reference/context_buttons.md#the-filter-toggle).
- `BreadcrumbItem` keeps a safe title (`mark_safe`, `format_html`, a rendered label) safe instead of turning it into a
  plain string, so it is no longer escaped twice (#271). A rendered label with an escaped variable, such as
  `{{ object }}` or `{{ verbose_name }}` containing `&` or `'`, showed `&amp;amp;`. This applies to every item: an
  object label whose `__str__` returns a safe string, a `mark_safe` container label or prefix title now renders as
  HTML where it used to show as literal text. Plain strings are escaped as before.

- The card list's empty state, "No items found.", is translated: `view_card.content.html` now loads `i18n` and
  wraps the text in `{% translate %}`, and the German catalog says "Keine Einträge gefunden." The markup is unchanged
  (#246).
- The create and custom-form views now post as `multipart/form-data`, like update. Their `<form>` lacked the
  `enctype`, so a browser sent the POST url-encoded and a `FileField` or `ImageField` arrived without its file: it
  failed `required` or saved empty. The attribute is unconditional, so file fields in formsets upload too (#236).
- The create view emitted widget `Media` (JS and CSS) twice: `view_create.content.html` still rendered
  `{{ form.media }}` after the form although crispy-forms already includes it. Create now emits it once, like update
  and custom-form, so widget JS that is not idempotent no longer initialises twice on create pages (#191).
- Docs: the pages that document message production — create, update, delete, action, custom-form and ordered
  views, plus tutorial parts 1 and 3 — now say that the host template renders the queue with `{% cv_messages %}`,
  and the [Base template](docs/reference/templates.md) reference lists the four host-placed tags (`cv_css`,
  `cv_js`/`cv_config`, `cv_messages`, `cv_breadcrumb`) with where each one goes. Tutorial part 1 also shows the
  Bootstrap CDN tags it expects in the base template (#221).
- A Bootstrap tooltip kept open by focus after a mouse click (the filter toggle, the formset controls, any icon-only
  button) is hidden on the click and shows again on the next hover or focus (#203).
- The stock filter toggle renders `cv-key="filter"` instead of an empty `cv-key=""`, so every button in
  `[cv-context-container]` has a key and attribute selectors over the toolbar are reliable. It has no target view, so
  it renders its own key; a `FilterContextButton` subclass with another `key` renders that key (#208).
- Tests: the test project's base template renders `{% cv_css %}` in place of a `<link>` to the stale
  `viewset/css/property.css`, so the suite's pages load the package stylesheets the way the documented base template
  does (#231).

### Added

- **Public icon renderer lookup** (#446): `crud_views.lib.icons.get_icon_renderer(prefix)` returns the
  effective renderer callable or `None` without invoking it. Theme checks can pair it with the existing
  `resolve_icon(value)` parser; lookup preserves registry precedence and caching and does not validate
  a library's font-class configuration.

- **App-developer convenience imports** (#442): import `NaturalDayColumn` and `NaturalTimeColumn`
  from `crud_views.lib.table`, `FilterContextButton` and `cv_is_modal_request` from `crud_views.lib.view`,
  and `ListViewFilterFormHelper` from `crud_views.lib.views`. These re-exports preserve the original
  objects; the modal-request helper is provisional and the other four are stable under the API policy.
- **Provisional deletion API** (#442): `crud_views.lib.deletion` exposes `inspect_deletion`,
  `DeleteInspection`, `RelatedObjects`, `DeletePreviewContribution`, `DeletePreviewBoundary`,
  `merge_delete_preview`, `execute_deletion` and `NativeDeleteBlocked` for custom application flows.
  Preview merging does not grant authorization. Execution requires an authorized saved target and
  database alias; the caller owns application checks and surrounding transactions. The public native-blocker
  exception is an identity-preserving alias of the existing exception, retaining its original cause and
  the propagation of custom-delete failures.
- **Base template and layout contract** (#444): complete, copyable site base and CRUD layout recipes in the
  [templates reference](docs/reference/templates.md), tested with a real stock list. Django system checks now
  report `crud_views.W111` when the global layout's inspectable literal inheritance chain has no `cv_content`
  block; inherited theme blocks are accepted, and unsupported or unreadable chains remain inconclusive.

- **Django 6.1 support** (#439): Django 6.1 joins the supported series alongside
  Django 4.2, 5.2 and 6.0.

- **Public form and manage view exports** (#438): `CustomFormView`, `CustomFormNoObjectView`,
  `CustomFormViewPermissionRequired`, `CustomFormNoObjectViewPermissionRequired` and `ManageView` are now
  available from `crud_views.lib.views`, preserving the existing class objects and behavior.

- **Experimental navigation** (#423): opt-in `crud_views_experimental.navigation` ships in 1.0.0 with named
  static/dynamic menus, owner-rooted complete entity trees, explicit CRUD targets, scoped active selection,
  retained metadata and reusable HTML/data results. Applications own queries and destination choices;
  the shared link checker and independent destination request gates retain their contracts. The example's
  catalogue-driven `main` menu and QuestionnaireAnswer tree adopt it together, preserving ordinary shell,
  language and authentication controls. Both stock renderers have experimental template/context/class
  overrides, opt-in JavaScript/CSS assets and count-only diagnostics.
  The exception covers Python declarations/results/mixin, settings, template tags, templates, contexts,
  class slots, static assets/JavaScript API/DOM markers and system-check IDs; a Python namespace alone
  does not classify the non-Python surfaces. Experimental breaking changes may ship in minor releases with
  changelog and migration guidance; patch releases preserve compatibility. Stable promotion requires a
  separate explicit maintainer decision. Stable NavBar and `check_link_access` promises remain unchanged.
  See the [API and policy](docs/experimental/navigation.md),
  [opt-in adoption guide](docs/migrating-1.0.md#experimental-navigation-adoption) and
  [stability inventory](docs/development/stability.md). No version bump or automatic stable graduation.

- **Public link access** ([#414](https://github.com/jacob-consulting/django-crud-views/issues/414)):
  stable `check_link_access` and `LinkAccess` decide a link's permission and state from a target class,
  user and supplied objects. The public call validates inputs and returns three enum outcomes; only
  `ALLOWED` is truthy. Existing package rendering and request authorization stay unchanged. See the
  [link access reference](docs/reference/link_access.md) for examples and limits.

- **Theme JavaScript namespace and tooltip placements** (#398): startup calls to `register_js_namespace()` and
  `register_tooltip_placements()` replace namespace/placement adapter scripts for compatible libraries. Namespace
  and data prefix remain independent; explicit trigger placement wins, including an empty attribute. Defaults stay
  `bootstrap` and `{}`. See the [startup registration guide](docs/reference/theme.md#javascript-namespace-and-tooltip-placements).

- **Manage and formset CSS tokens** (#394): six documented `--cv-*` values let themes map colours and
  border radius on their own theme roots. Each use retains its Bootstrap and literal fallbacks;
  existing theme mappings remain supported. See [CSS tokens](docs/reference/theme.md#css-tokens)
  for the complete table, nested colour modes and stock help-button guidance.

- **Breadcrumb classes and table sort state** (#393): `breadcrumb:list`, `breadcrumb:item` and
  `breadcrumb:item-active` customize the stock breadcrumb through the existing class registry.
  Orderable stock table headers now expose `aria-sort` from effective ordering. After release,
  CoreUI can set `breadcrumb:list` to `breadcrumb my-0` and remove its breadcrumb CSS workaround;
  CoreUI and Tabler can remove their copied `table.thead` blocks.

- **Theme data-attribute prefix** (#391): themes can call `register_data_prefix()` from `crud_views.lib` at
  startup; `{% cv_data_prefix %}` supplies native attributes for actions-menu toggles, language selectors,
  vertical object-detail tabs and accordion groups. Object-detail tabs discover the registered prefix through
  `#cv-config`, which always includes it, including the default `bs`. Existing component defaults are unchanged.
  See [registration and copied-config adoption](docs/reference/theme.md#data-attribute-prefix).

- **Current-page bulk selection and action forms** (#387): table and card views opt in with
  `BulkSelectionMixin` and submit selected records to registered `BulkFormViewPermissionRequired` action
  forms. Destinations own permissions, scoped resolution, eligibility, confirmation and application writes.
  The toolbar shows a user only the actions they may enter, and no selection controls when there is none (#399);
  the destination still checks every submission.
  Destination semantic variants style toolbar controls through four `bulk:<variant>` keys and the dedicated
  `crud_views/tags/button/bulk.html` leaf (#400), preserving stock Bootstrap output and native submission.
  See [Bulk actions](docs/reference/bulk_actions.md) for the stable API, deletion and row-locking recipes.

- **ViewSet Navigation theme support** (#384): six ordinary navbar class keys allow theme registration and
  per-key project overrides, including empty values, with unchanged stock defaults and active-link semantics.
  Executable [class registration](docs/reference/theme.md#navbar-class-registration) and
  [owner-heading layout](docs/reference/navbar.md#owner-as-page-heading) recipes retain view titles, actions,
  extension blocks and the ordinary header when navigation is absent. Heading hierarchy remains theme-owned.

- **ViewSet Navigation components**: `cv_navbar_identity` and `cv_navbar_items` add convenient independent
  placement of the existing identity and section-link leaves. The default `cv_navbar` wrapper composes both
  tags; existing split includes remain supported. See [placement and overrides](docs/reference/navbar.md#placement-and-overrides).

- **ViewSet Navigation** ([#381](https://github.com/jacob-consulting/django-crud-views/issues/381)):
  declare owner and direct-child sections once with `NavBar`/`NavItem`, attach them to selected views with
  `CrudViewNavBarMixin`, and retain owner identity across descendants. Permission/state-filtered full-page
  links, active sections, lazy rendering and global/leaf/split/per-bar template overrides coexist with existing
  context buttons. See the [reference and tenant-aware live example](docs/reference/navbar.md). The documented
  declaration, attachment, tag, templates and context are stable at 1.0; request authorization remains authoritative.

- **Access trace contract** (#375): `cv_access --schema` prints the generated JSON Schema of the version-1 trace
  document. Text and JSON output now validate the collected trace before printing; a validation failure writes one
  stderr diagnostic and exits 2, with no trace document, and is not an outcome. Valid output bytes, colors,
  outcomes and exit codes are unchanged. Includes German command text. See
  [schema and compatibility](docs/reference/manage.md#schema-and-compatibility).

- **ViewSet configuration command** (#371): `cv_manage_view --list` discovers registered ViewSets;
  targeted inspection accepts an optional view key and explicit `--user`, while `--schema` publishes the
  complete version-1 JSON contract. Text and validated JSON preserve defaults, full supported values,
  provenance, no-actor/selected-actor diagnostics, holder visibility and partial failures with exits 0/1/2.
  Core, Guardian and static Resource inspection reuse configured manage builders; existing page dictionaries,
  query costs and access-trace contracts are preserved. Includes German command text and executable customization
  examples. See the [command reference](docs/reference/manage.md#cv_manage_view).

- **Resource manage pages** (#372): Resource ViewSets use the shared developer-only manage page, including
  nested model/Guardian ancestry, metadata provenance, explicit permission mappings and real hierarchy routes.
  Built-in inspection never calls Resource item/list loaders. The new `manage:badge-resource` key defaults to
  `badge bg-info text-dark`; Resource labels mean mapped Django permissions, not per-item grants. Existing
  opt-in access forms and `cv_access` share URL identifiers, selected-actor tracing and JSON/exit contracts;
  explicitly submitted checks may read Resource data and cannot roll back external effects.

- **Access traces** (#370): `cv_access` explains a user's CRUD URL authorization with ordered checks, versioned
  JSON and explicit diagnostic limits. The shared core/Guardian Access check card is opt-in through
  `CRUD_VIEWS_MANAGE_ACCESS_TRACE = True` (default `False`), with username/PK selection and per-ViewSet or path
  queries. Hosting access rules remain unchanged; the trace rolls back the default database but cannot undo
  external effects. See [usage and limitations](docs/reference/manage.md#cv_access).

- **Queryset-driven conditional fields** ([#360](https://github.com/jacob-consulting/django-crud-views/issues/360)):
  opt-in `QuerysetConditions` maps native model-choice selections to declared categories on base forms and
  independent ordinary/compact inline rows. Strict offered/selected coverage, explicit no-fields categories and
  permissive opt-in preserve native selection validation; inactive editable values clear on successful save while
  browser switching retains unsaved values. Compact cells stay visible with inactive controls disabled. A focused
  service-request example demonstrates all three layouts, with executable
  [recipes and measured query costs](docs/reference/conditional.md#queryset-driven-conditional-fields).
  The roastery example in `tabler-test` adopts the shared contract with locally verified retained-product,
  row-insertion, preserve-until-save and persistence behavior. Published example/documentation availability
  follows deployment; local acceptance does not imply publication.

- **Workflow transition variants and icons** (#362): button presentation reads transition `custom` metadata
  through eight workflow-owned variant class keys and the existing icon registry. Full captions, submit-label
  fallbacks, theme/project overrides, comments and workflow execution remain intact. See the
  [workflow guide](docs/reference/workflow_view.md#business-validation-and-native-transition-buttons).

- **Choice-driven conditional groups** (#354): share `ValueToggle` descriptors between server groups and crispy
  layouts for native dropdown/radio controls, including groups shared by several choices. Standard choice fields
  support bounded automatic clearing and authoritative explicit `empty_values`. The Customer example demonstrates
  both editors and saved values. See [Choice-driven groups](docs/reference/conditional.md#choice-driven-groups).

- **Themeable column helpers** (#356): the twelve `form:column-1` through `form:column-12` utility keys
  configure complete class strings for the existing `Column1`–`Column12` helpers. Theme registration and
  per-key project overrides resolve on each render, including layouts created before registration.
  Defaults remain `col-md-N`; caller classes remain additive, including with empty/`None` width suppression.
  The audited stock Bootstrap wrapper omits its implicit fallback, while authored classes and intentional
  custom templates keep ownership. See the executed [theme/project recipes](docs/reference/theme.md#themeable-column-helpers).

- **Independent legend class hooks** (#346): `conditional:legend` and `formset:legend` use the existing
  theme/project class registry for ToggleGroup and formset title legends, both empty by default. Full nested
  formsets inherit the hook in classic and compact layouts; row-only fragments keep their existing boundaries.
  See [legend classes](docs/reference/buttons.md#legend-classes).
- **Stock checkboxes in compact formsets** (#351): exact Django `CheckboxInput` works without a compatibility
  marker, with shared desktop headings and associated responsive row labels. Native checked/omitted, required
  and disabled semantics are preserved. See the executed [stock checkbox recipe](docs/reference/formsets.md#stock-checkbox-recipe).

- **Explicit compact widget compatibility** ([#349](https://github.com/jacob-consulting/django-crud-views/issues/349)):
  inherit the public `CompactWidgetCompatible` marker to opt a custom widget into compact formsets while
  retaining shared schema checks. The developer owns its rendering integration; unmarked stock defaults
  and classic formsets are unchanged. See the executable
  [custom widget recipe](docs/reference/formsets.md#custom-widget-compatibility-recipe).

- **Opt-in compact formsets** ([#347](https://github.com/jacob-consulting/django-crud-views/issues/347)):
  `CompactColumn`, `CompactLayout` and `FormSet.compact_layout` provide shared desktop headings and labelled
  mobile cards, with independent nested adoption and preserved classic helpers. See the executed
  [recipe, supported widgets and explicit limits](docs/reference/formsets.md#compact-layout).

- **Snippet context exposes `view` and `parent_object`**
  ([#339](https://github.com/jacob-consulting/django-crud-views/issues/339)): header, paragraph, filter-header and
  success/error message snippets now see the view instance as `view` and, on a child ViewSet, the lazily resolved
  parent as `parent_object` (absent at top level; resolved as `cv_get_parent_object()` does). Class-level action,
  short-action and breadcrumb labels, buttons and `LinkChildColumn` are unchanged, and default snippets render as
  before. See [Snippet variables](docs/reference/templates.md#snippet-variables).

- **Custom permission recipe and startup check for permission keys**
  ([#341](https://github.com/jacob-consulting/django-crud-views/issues/341)): the custom form reference documents
  how a non-CRUD view gets a permission of its own: a `Meta.permissions` entry on the model plus the codename's
  stripped key in `cv_permission`. The static system check `viewset.E269` reports, at startup instead of the first
  request, a `*PermissionRequired` view whose `cv_permission` is not declared on its ViewSet's model, and a nested
  ViewSet whose Read, Write or `actions` pair names a key the ancestor model does not declare. Core `ViewSet`s only:
  Guardian ViewSets, Resource ViewSets and `"none"` ancestors are skipped; request-time `assert` /
  `ImproperlyConfigured` remain as backstops, and `E202` is unchanged.
  See [A permission of its own](docs/reference/custom_form_view.md#a-permission-of-its-own).

- **ViewSet `verbose_name` / `verbose_name_plural` override**
  ([#338](https://github.com/jacob-consulting/django-crud-views/issues/338)): two optional `ViewSet` fields name its
  objects independently of the model's `Meta`. `get_meta()` resolves each override when set (lazy values per request),
  so default labels containing the object name — snippets, breadcrumb container item, `LinkChildColumn` and
  `ChildContextButton` — follow with no further code. Per-view `cv_*_template_code` and breadcrumb label attributes
  still win. Blank plain strings raise `ValidationError` at construction; lazy values are not blank-checked.
  Model-centric text (deletion summaries, 404 messages) keeps the model's names, and permission codenames are unchanged.
  Unset fields preserve existing labels. See [Labels](docs/reference/nested.md#labels).

- **Workflow business validation, standalone execution and native buttons**
  ([#322](https://github.com/jacob-consulting/django-crud-views/issues/322)): the model-data-only
  `workflow_check_transition(name, *, user)` hook reports ordered blockers; public
  `run_transition(object, name, *, user, comment=None)` shares the transactional execution/history path with the
  view. `cv_transition_presentation="buttons"` retains existing form subclasses, shows business-disabled actions,
  separate help and action-specific comment markers, and supports native page submission and the existing modal
  lifecycle. `WorkflowForm.clean()` now returns its cleaned mapping. Expected late business/comment refusals keep
  raw bound inputs after rollback; other execution exceptions propagate. German source/compiled catalogs include
  the required-comment suffix and legend. See the [adoption and limits](docs/reference/workflow_view.md#business-validation-and-native-transition-buttons),
  [lifecycle](docs/reference/request_lifecycle.md#workflow-views) and
  [public widget contract](docs/reference/theme.md#workflow-transition-widget). Direct decorated calls, concurrency
  control and rollback of external effects remain outside the guarantees.

- Cards expose empty `card_root` and `card_header` template blocks for inherited content before the body and
  before the heading, preserving default output and inherited actions. A complete, tested
  [cards-first ViewSet recipe](docs/reference/card-list-view.md#cards-first-with-a-secondary-table) serves cards
  at the root and a secondary table through existing switches, with independent Save and Cancel guidance (#325).

- `cv_property_display` accepts exact Django model-class-to-group-list mappings alongside existing lists (#326).
  Each request selects only its resolved object's exact type; missing entries raise `ImproperlyConfigured` with
  the actual model and view. Startup checks inspect every declared key/value, include model/group/property locations,
  and report invalid model keys as `viewset.E247`, without querying objects or requiring django-polymorphic for
  ordinary-model mappings. Existing list declarations and dynamic `property_display` overrides remain supported.
  See the [configuration and validation limits](docs/reference/object_detail_view.md#model-mappings) and
  [complete polymorphic recipe](docs/reference/polymorphic_view.md#basic-usage).

- Documentation: a complete [opt-in per-transition workflow permissions recipe](docs/reference/workflow_view.md#opt-in-per-transition-permissions)
  preserves the default `change` gate and distinguishes basic empty-page access from optional server-enforced
  no-step gating (#320).

- Workflow supplies eight optional `workflow:badge-*` defaults and independent `workflow:history-wrapper` /
  `workflow:history-table` classes below theme registrations and project settings. Current/history badges share
  the complete-class hook, retain escaped text when disabled, and keep the original Bootstrap construction for
  unregistered colours. The existing badge override path and `state`/`name`/`class` context remain; `badge_class`
  is additive. See the [conditional theme recipe](docs/reference/theme.md#optional-workflow-classes) and
  [badge contract](docs/reference/workflow_view.md#themeable-state-badges) (#319).

- `register_label_mode_defaults()` lets themes register validated per-location defaults below live project
  settings, with atomic validation and later-registration wins. See [theme defaults](docs/reference/theme.md#theme-label-defaults).
- Empty additive `form:actions` and `form:filter-actions` utilities independently style library groups;
  `alert:dismissible` and `alert:close` make existing Bootstrap classes replaceable/omittable without changing
  dismissal hooks. See [theme adoption](docs/reference/theme.md#action-group-classes) and the
  [complete class inventory](docs/reference/buttons.md#the-class-table).

- Object-detail resolved properties expose additive `badge_color` and `badge_pill` fields alongside `badge_css`
  and `badge_label`. Native themes can map arbitrary resolved color names and pill state without parsing
  Bootstrap classes. Default output, ordinary-value fallback and badge-template precedence are retained;
  see the [native badge recipe](docs/reference/object_detail_badges.md#native-semantic-badge-template).
- **Safe delete-preview providers (#282).** Frozen `DeletePreviewBoundary`, `DeletePreviewContribution` and
  `DeleteInspection` records describe unknown effects without calling deletion. Contributions add deleted rows and
  protected vetoes; per-boundary completeness is a trusted application attestation. Generic/private/custom behavior
  stays incomplete unless described. Templates expose independent incomplete/blocked booleans and partial counts.
  See the [executed custom-effect migration](docs/migrating-1.0.md#describing-custom-deletion-effects).
- Cancel links: a cancel form button can render as a native `<a href>` link that navigates without JavaScript and
  opens in another tab with the browser's own gestures. The class-table key `form:cancel-tag` (`"button"` by default,
  or `"a"`) selects it for a theme or a project, and the `tag=` keyword of `Button` (`None` inherits, `"button"`, `"a"`)
  for one button, for example from `get_cancel_button_kwargs()`. Only an enabled cancel with a destination becomes a
  link; a disabled cancel, a cancel without a destination and every other button stay native `<button>` elements, and
  default markup is unchanged. The link's only `href` is the cancel destination, and button-only attributes are
  dropped from it. `FORM_LEAF_KEYS` gains `cv_tag`, the effective element, so a custom button template can render
  the link while `cv_type`, `cv_name`, `cv_value` and `cv_cancel_url` keep their values. Templates written without
  `cv_tag` keep rendering their buttons. The new check error `crud_views.E365` reports a `form:cancel-tag` str
  other than `"button"` or `"a"`. See [Cancel links](docs/reference/buttons.md#cancel-links) and
  [Cancel links in custom form-button templates](docs/reference/theme.md#cancel-links-in-custom-form-button-templates).
- Theme and `CRUD_VIEWS_BUTTON_CLASSES` validation accepts `form:<kind>:<mode>` for all five form kinds and all
  three label modes, retaining the existing W362 diagnostics for invalid keys and modes. The buttons reference
  documents the variant/kind grammar and corrects the shipped-key count. Layout form buttons look these keys up with
  their resolved label mode.
- `CRUD_VIEWS_LABEL_MODE_DEFAULTS` sets the label-mode floor per button location (`"context"`, `"list"`, `"card"`,
  `"form"`): the mode of a button that nothing more specific names. Unset entries keep the package floors, `"icon"`
  for the toolbar and rows, `"both"` for cards and `"label"` for form buttons, held read-only in
  `crud_views.lib.view.label_mode.LABEL_MODE_DEFAULTS`.
  The public `default_label_mode(location)` returns the merged floor, and
  `CardListView.cv_get_card_actions_label_mode()` the resolved mode of a card view. `crud_views.E108` reports a
  setting that is not a dict, an unknown location key or an invalid mode.
- `cv_breadcrumb_label_template` / `cv_breadcrumb_label_template_code` on `CrudViewBreadcrumbMixin` label the
  current-page breadcrumb item separately from the view's short action label, which stays the text of every button
  pointing to the view (#271). Unset, the breadcrumb reads as before; a missing template triggers `viewset.E111`.

- `cv_context_action_label_mode` (`"label"`, `"icon"` or `"both"`; `None` by default) on a view sets the label mode
  of every context toolbar button that opens it, including `home`, `parent`, child and sibling buttons (#269). It is
  the last override before the configurable context floor `CRUD_VIEWS_LABEL_MODE_DEFAULTS["context"]` (package
  default `"icon"`): a page's map, the button's `label_mode`, the ViewSet map and the setting win for a key they name.
  Table rows never read it. An invalid value fails `viewset.E210`; `viewset.W292` takes it into
  account.
- `ContextButton.label_mode` (`"label"`, `"icon"` or `"both"`; `None` by default) sets a button's label mode in the
  context toolbar for every view of the ViewSet. A view's own `cv_context_actions_label_mode` naming the key still
  wins; the ViewSet map and the setting come after the button. Row actions keep following the list maps. An invalid
  value fails `viewset.E210` (#264).
- System check `viewset.W292` warns when a context toolbar key resolves to `"icon"` while its target view has no
  `cv_icon_action`, so the button would render with no visible content (#264).
- Button class keys `<location>:container-tag` (default `"fieldset"` for `context` and `list`, `"div"` for `card`)
  and `<location>:container-label` (default `"Actions"` for `context` and `list`, `None` for `card`) set the
  container's element and its `aria-label`, which is passed through `gettext` (#266).
- Button containers can render their items as a list and a single item without container (#261). The new button
  class keys `<location>:container-list` (default `None`: no list), `<location>:container-item` (default `""`) and
  `<location>:container-single` (default `"container"`, or `"bare"`) for `context`, `list` and `card` put the buttons
  and the "More actions" menu in a `<ul>`, each in its own `<li>`, and render a lone rendered item without container.
  Hidden actions don't count; the defaults keep today's markup. System check `crud_views.E364` flags an unknown
  `container-single` value.
- Icon libraries with `placement: "host"` (#258): the icon class goes on the button itself, for design systems that
  paint icons with `::before` and have no element inside the button. `CRUD_VIEWS_ICON_LIBRARIES = {"ui": {"renderer":
  "font", "class": "icon-{name}", "placement": "host", "standalone": "icon {name_class}"}}` puts `icon-edit` on
  context, list and card buttons, the "More actions" toggle, menu items and the filter toggle (which swaps its two
  classes in `list.filter.js`); every other icon renders as a standalone `<i>` with the `standalone` classes. The new
  button class keys `context:icon-host`, `list:icon-host`, `card:icon-host` and `menu:icon-host` (default
  `"{name_class}"`) set what a host adds, so a theme can add a base class per kind of button. The leaf contract gains
  `cv_icon_class` and `cv_icon_inline`, `cv_button_data()` a `kind` argument, and `{% cv_icon_class value location %}`
  returns the class for project templates. New checks: `crud_views.E354` / `E355` cover `standalone` and
  `placement`, `crud_views.E363` an invalid `*:icon-host` value. Libraries without `placement` render as before.
  Headings follow in #259.

- `CRUD_VIEWS_HEADER_LEVEL`: the level of your `{% cv_header %}` (1–5). Card titles, the workflow sections, the
  object-detail group headings (accordion included) render one level below it and keep their look through
  Bootstrap's size class (`<h2 class="h5 card-title">`); the modal title renders at it. Unset (the default), every
  heading keeps its stock level, so the output is unchanged. `{% cv_heading ["header"] level=N class=… %}` renders
  such a heading, also for the view title in your base template. Invalid values raise `crud_views.E107`. The example
  project's view title is now the page `h1` with the setting at `1` (#251).
- [Migrating to 1.0.0](docs/migrating-1.0.md): the route from 0.29.x for an app on the stock theme and for a
  downstream theme, with a checklist of the breaks that raise nothing (#253).
- `{% cv_alert level heading=… text=… items=… body_template=… dismissible=… extra_tags=… %}` renders one alert
  through the alert frame, and `alert_data()` builds its dict from Python. Three templates are themeable on their
  own: the frame `tags/alert.html`, the text body `snippets/alert/text.html` and the list body
  `snippets/alert/list.html`. Five class keys colour it: `alert:error` (`alert alert-danger`), `alert:warning`,
  `alert:success`, `alert:info` and `alert:debug` (`alert alert-secondary`). The delete view adds
  `related_summary_items` (the summary as `"book: 3"` strings) to its context (#250).
- The stock card (`crud_views/tags/card.html`) has `card_title`, `card_content` and `card_actions` blocks. A view's
  `cv_card_template` extends it and fills `card_content` (and `card_title`) instead of copying the template, the
  action forms and the container include. Three class keys style the card itself: `card:root` (`card mb-3`),
  `card:body` (`card-body`) and `card:title` (`card-title`). The stock card's markup is unchanged (#243).
- Two theme hooks around the form pages. `crud_views/snippets/form_frame.html` is the frame that
  `view_create.content.html`, `view_update.content.html`, `view_custom_form.content.html` and
  `view_delete.content.html` extend: a theme overrides its `cv_form_frame` block to wrap the form (a card on a full
  page, bare in the modal) and no longer copies the `<form>` element, its `enctype` or its media handling. The delete
  page's protection-error alert moved to `crud_views/snippets/delete/protection_errors.html`, so it restyles on its
  own. Stock markup is unchanged (#239).

- Nine utility slots in the button class table: `context:active` / `list:active` / `card:active` / `menu:active` /
  `card-order:active` (default `active`), `card:flex` (`flex-grow-1`) and `context:hidden-label` /
  `list:hidden-label` / `card:hidden-label` (`visually-hidden`). A theme on a framework that spells these utilities
  differently registers its own words and overrides no leaf (#227).
- Context toolbar and list row buttons can show a text label: `CRUD_VIEWS_CONTEXT_ACTIONS_LABEL_MODE` /
  `CRUD_VIEWS_LIST_ACTIONS_LABEL_MODE` map an action key to `"label"`, `"icon"` or `"both"`, overridable per ViewSet
  (`context_actions_label_mode`, `list_actions_label_mode`) and per view (`cv_context_actions_label_mode`,
  `cv_list_actions_label_mode`). Keys not named stay icon-only, so nothing renders differently until a project names
  one; a labelled button shows its short label and has no tooltip, inline or folded. Checks `crud_views.E106`,
  `viewset.E211`, `viewset.W291`. See `docs/reference/action_menus.md` and the `cv_get_context()` entry under
  Breaking (#216).
- The button class table takes `location:variant:mode` keys (`mode` one of `label`, `icon`, `both`), read by the action
  leaf and the filter toggle with a one-step fallback to `location:variant`; `get_button_class()` and
  `{% cv_button_class %}` gain an optional third argument, and `crud_views.W362` accepts the shape and names an unknown
  mode. No default defines a mode key, so nothing renders differently until a theme or project adds one (#209).
- `{% cv_messages %}` renders `django.contrib.messages` as Bootstrap 5 alerts, so a project no longer needs a
  second library to display the messages crud_views itself emits (`cv_message_template`, `ActionView`). The host
  places the tag in its own base template, like `{% cv_breadcrumb %}`; it renders nothing without messages, or
  without `messages` in the context. Levels map to `secondary`/`info`/`success`/`warning`/`danger`, `extra_tags`
  become extra CSS classes, safe message bodies stay unescaped and an empty body renders an empty alert. Markup lives in
  `crud_views/tags/messages.html` (theme-overridable) and the mapping in `crud_views.lib.messages`. Five new
  semantic icons — `message-success`, `message-info`, `message-warning`, `message-error`, `message-debug` — ship in
  both the Font Awesome defaults and the `BOOTSTRAP_ICONS` preset, and switch off per level with
  `CRUD_VIEWS_ICONS = {"message-info": ""}`. See `docs/reference/messages.md` (#221).
- `cv.adapters` (`modal`, `tooltip`, `collapse`, `alert`) and `cv.bootstrapAdapters(ns)`; see
  `docs/reference/javascript.md`.
- `cv.adapters.tooltip.init(el, {location})`: the marker's value, the button's location, reaches the adapter;
  adapters written for `init(el)` keep working. Use `register_tooltip_placements()` for per-location defaults;
  see the [startup registration guide](docs/reference/theme.md#javascript-namespace-and-tooltip-placements) (#202).
- Button variants (`primary`, `secondary`, `tertiary`, `danger`): `cv_action_variant` on views, `ContextButton.variant`
  and `CardAction.variant`.
- `CRUD_VIEWS_BUTTON_CLASSES`, `register_button_classes` and `{% cv_button_class %}`: every button class comes from one
  layered `location:slot` table.
- The leaves `tags/button/action.html`, `menu_item.html`, `menu_item_label.html` and `container.html`, the leaf contract
  (`cv_button_data`) and the tags `{% cv_button %}` and `{% cv_render_button %}`.
- `CrispyDeleteForm.get_delete_button()` / `get_delete_button_kwargs()` (the kwargs may set `slot`); `Submit`,
  `Button` and `Reset` in `crud_views.lib.crispy`.
- `CRUD_VIEWS_FORM_ACTIONS_LABEL_MODE`, `ViewSet.form_actions_label_mode` and `CrudView.cv_form_actions_label_mode`
  map a form kind (`submit`, `cancel`, `delete`, `filter-submit`, `filter-reset`) to `"label"`, `"icon"` or `"both"`
  (#257). The map is selected whole on the view that owns the form (`form.cv_view`, else the helper's `view`, else the
  page's `view`); kinds it does not name take the `"form"` floor. `cv_get_form_actions_label_mode()` returns the
  selected map and `cv_get_action_label_mode("form", kind)` the mode of one kind. In `"icon"` and `"both"` mode a form
  button shows an icon: the new semantic icons `save`, `cancel` and `filter-reset` (in `BOOTSTRAP_ICONS` too), the
  `icon=` argument of `Submit`, `Button` and `Reset`, and the form attributes `CrispyFormMixin.submit_icon` (the
  workflow form: `workflow`) and `CrispyDeleteForm.delete_icon`. New button class keys `form:hidden-label` and
  `form:icon-host`; `crud_views.lib.view.button_data.FORM_LEAF_KEYS` is the leaf contract.
  `ListViewFilterFormHelper.get_form_actions()` replaces or omits the filter's Apply and Reset. `crud_views.E106`,
  `viewset.E210`, `E211`, `W291` and `W292` check the form maps and icons. See
  [Buttons](docs/reference/buttons.md#forms) and
  [Form label-mode resolution](docs/reference/action_menus.md#form-label-mode-resolution).
- System checks `viewset.E209`, `crud_views.E360`, `crud_views.E361` and `crud_views.W362`; see
  `docs/reference/buttons.md`.
- `cv.adapters.tooltip.hide(el)` and `dispose(el)`, both optional, with the Bootstrap defaults
  `Tooltip.getInstance(el)?.hide()` / `?.dispose()`; tooltips inside the modal are disposed before its content is
  replaced, so Bootstrap's per-tooltip `hide.bs.modal` handlers on `#cv-modal` no longer accumulate (#203).
- The `cv:modal:unload` event, dispatched on `#cv-modal` before every content replacement while the previous content
  is still attached: the teardown counterpart of `cv:modal:loaded`; see `docs/reference/modals.md` (#203).

### Internal

- CI is green again after landing the pre-1.0 phases: ruff skips `.planning/`, three docs pages are formatted,
  three tests compare template paths against the installed package instead of `src/`, and SonarCloud false positives
  are marked `NOSONAR` with a reason.
- Example app: the seed data now paginates both list styles so table and card pagination can be compared in the
  browser. `library` seeds 25 authors (the author table paginates at 10 by default, so three pages), and the
  showcase `RecipeCardListView` sets `paginate_by = 6` over 14 seeded recipes (three pages).
- The docs render Mermaid diagrams (`pymdownx.superfences` with Mermaid from the jsDelivr CDN). The first one,
  "How a context button is rendered" in `docs/reference/context_buttons.md`, traces where a toolbar button's label
  mode, label and icon come from.
- Example app restructure for 1.0: the Showcase is removed (its card list is now the Card View example over the
  Library authors, its modal delete the Delete example, its ActionView docs the Action Menus example, fieldsets
  already shown by Object Detail) and the NEW badges are gone. New examples: Card View, Delete (cascade preview, protected objects
  including ones the user cannot see, business-rule protection, modal), Formsets + Conditional, Custom Form View,
  Label Modes & Icons, Messages, Disabled Actions and a Theme pointer page with a Tabler placeholder. Every example
  links to its docs page and every referenced docs page links back.

## 0.30.0

### Breaking

- Icons now go through one semantic icon registry (see `docs/reference/icons.md`). The package refers to icons by
  name (`detail`, `delete`, `filter`, ...); `CRUD_VIEWS_ICONS` and `CRUD_VIEWS_ICON_LIBRARIES` configure them.
  Removed settings raise the system error `crud_views.E350` while they are still defined:
    - `CRUD_VIEWS_ACTIONS_MENU_ICON` and `CRUD_VIEWS_FILTER_ICON` are replaced by the table entries `actions-menu` and
      `filter`:

      ```python
      CRUD_VIEWS_ICONS = {"actions-menu": "fas:bars", "filter": "fas:magnifying-glass"}
      ```

    - `CRUD_VIEWS_OBJECT_DETAIL_ICONS_LIBRARY`, `_ICONS_CLASS`, `_ICONS_TYPE`, `_ICONS_PREFIX` and
      `CRUD_VIEWS_OBJECT_DETAIL_NAMED_ICONS` are removed. Object detail now uses Font Awesome by default
      (`boolean-true`, `boolean-false`, `property-detail`, `text-icon`). To keep Bootstrap Icons:

      ```python
      from crud_views.lib.icons import BOOTSTRAP_ICONS

      CRUD_VIEWS_ICONS = {k: BOOTSTRAP_ICONS[k] for k in ("boolean-true", "boolean-false", "property-detail", "text-icon")}
      ```

      `CRUD_VIEWS_ICONS = BOOTSTRAP_ICONS` switches every icon in the package to Bootstrap Icons (load the Bootstrap
      Icons CSS).

- Object detail group icons are no longer auto-prefixed. `icon="truck"` must become `icon="fas:truck"` (or
  `"bi:truck"`), or `"truck"` must be added to `CRUD_VIEWS_ICONS`. An unmigrated bare name is not flagged by any
  error or system check: bare values are treated as raw CSS classes, so `icon="truck"` renders
  `<i class="truck" aria-hidden="true"></i>`, which is invisible. A `prefix:name` group icon with an unregistered
  prefix is reported by `viewset.W246`.
- The template `crud_views/tags/icon.html` and the template tags / context values `cv_header_icon_class` and
  `cv_filter_icon_class` are removed. Render icons with `{% cv_icon value %}` (`{% cv_icon value css="me-2" %}`) or
  `crud_views.lib.icons.render_icon`. The object detail filters `icon_class` and `named_icon_class` are removed too.
  The tag `{% cv_filter_icon %}` and the hook `cv_get_filter_icon()` of `ListView` / `CardListView` are removed as
  well: the filter panel header and the toggle button both use the `filter` icon, so change
  `CRUD_VIEWS_ICONS["filter"]` to change both.
- The core boolean widget (`detail/widgets/bool.html`) now uses the `boolean-true` / `boolean-false` icons (circle
  check / circle xmark) instead of the square check icons.
- Table sort icons are now Font Awesome 6 (`table-sort-asc` = `fas:angles-up`, `table-sort-desc` =
  `fas:angles-down`); ascending now points up. Before, they used Font Awesome 4 class names with inverted direction.
- The context values `cv_icon_action`, `cv_icon_header` and `cv_menu_icon` now carry icon values (semantic names or
  `prefix:name`), not CSS classes. Custom button and menu templates must render them with `{% cv_icon %}`
  (`{% load crud_views %}{% cv_icon cv_icon_action %}`); `<i class="{{ cv_icon_action }}">` renders an invisible icon.
- Icons are rendered with `aria-hidden="true"` by default.
- The Font Awesome fixed-width class `fa-fw` in action menus is replaced by the library-neutral `cv-icon-fw`
  (`crud_views/css/icons.css`). Custom templates using `fa-fw` for menu icons should switch.
  `crud_views/css/icons.css` is a new core CSS asset: projects that list the CSS files by hand must add it.

### Fixed

- The filter toggle icon now matches the state of the filter panel after a page reload: with the panel expanded in
  the session the `filter-close` icon is shown, not the `filter` icon. The icons are toggled by showing and hiding
  both, so the JavaScript no longer contains icon class names.

### Added

- Icon registry: semantic icon names (`CRUD_VIEWS_ICONS`), icon libraries addressed as `prefix:name`
  (`CRUD_VIEWS_ICON_LIBRARIES`, built-in `far`, `fas`, `bi`), pluggable renderers (for example SVG), a complete
  Bootstrap Icons preset `crud_views.lib.icons.BOOTSTRAP_ICONS`, the `{% cv_icon %}` tag (also in
  `crud_views_object_detail` tags), theme registration via `register_icon_library` / `register_icons`, and the
  system checks `crud_views.E350`, `E351`, `E354`, `E355`, `E356`, `W352`, `W353` and `viewset.W246`.

## 0.29.4

### Fixed

- Widgets in formset rows added via the add button were never initialized: scripts that set up widgets on
  `DOMContentLoaded` or `cv:modal:loaded` (tooltips, conditional field-groups, date pickers, select widgets) never saw
  the AJAX-inserted row. `formset.js` now dispatches a bubbling `cv:formset:row-added` CustomEvent on each new row
  (`detail: {prefix, rows}`; nested rows inside a new parent row get no separate event), and the package's own
  `tooltip.js` and `toggle.js` re-initialize on it.

## 0.29.3

### Fixed

- The polymorphic create view's form page (step 2) raised `NoReverseMatch: Reverse for '<name>-create' with no
  arguments not found`. `PolymorphicCreateView` inherited `CreateView`'s context actions `["home", "create"]`, and the
  `"create"` button can't be reversed without `polymorphic_ctype_id`. It now defaults to `["home"]`, configurable via
  the new `CRUD_VIEWS_POLYMORPHIC_CREATE_CONTEXT_ACTIONS` setting (#193).
- The polymorphic create URL no longer contains a double slash: it is `<prefix>/create/ct/<id>/` instead of
  `<prefix>/create//ct/<id>/`. Old double-slash URLs still resolve (#193).

## 0.29.2

### Fixed

- `from crud_views.lib.viewset import ViewSet` (or `crud_views.lib.table`) as the first `crud_views` import in a process
  raised a circular `ImportError: cannot import name 'PrimaryKeys' from partially initialized module`. This hit consumer
  `models.py` modules, which load during app population before anything else imports crud_views — e.g. a `Resource`
  using `ViewSet.PK` for its `pk_type`. `crud_views.lib.views.child` and `crud_views_polymorphic.lib.create` now import
  `PrimaryKeys` from the `path_regs` submodule (#192).

## 0.29.1

### Added

- Python 3.15 support: the package declares the `Programming Language :: Python :: 3.15` classifier, and the CI and
  release test matrices run Python 3.15 against Django 5.2 and 6.0 (Django 4.2 is skipped, as on 3.14). No code
  changes were needed.

## 0.29.0

### Changed

- System check `viewset.E110` now requires `cv_action_label_template[_code]` and
  `cv_action_short_label_template[_code]` on backend-only views (`cv_backend_only = True`) too. Such views still render
  as buttons in list rows, cards, context toolbars and action menus, where a missing label used to raise
  `CrudViewError: no template or template_code provided` at request time. Header and paragraph templates stay optional
  for backend-only views. Projects with label-less backend-only views must add the two label attributes (#179).

### Fixed

- Context toolbar: POST-only views in `cv_context_actions` (`ActionView`, `OrderedUpView` / `OrderedDownView`) rendered
  as GET links and answered 405 Method Not Allowed, also when wrapped in a `ContextButton`. They now submit a hidden
  POST form, inline and from the toolbar's action menu, as list rows and cards do; disabled actions render no form. New
  tag `{% cv_context_action_form key obj %}` renders that form for manually placed buttons. GET-only toolbars render
  unchanged. The action-menus example's detail toolbar offers *done* / *archive* again (#178).

- `{% cv_language_selector %}`: the decorative language icon carries `aria-hidden="true"`, so screen readers no
  longer announce the glyph next to the language name (#186).

### Internal

- The test app's backend-only ping views declare their action labels; the action-menu tests no longer monkeypatch
  them (#179).

- Demo docs and the example home page no longer claim both demo users have full permissions everywhere: bob may
  only view in the Context Buttons and Action Menus examples (#180).

- Examples: the navbar groups the example apps into Basics / Forms / UI / Extensions dropdowns, and the home page
  uses the same groups as headings, so the menu no longer wraps; below 1200px it collapses into the hamburger menu
  (#183).

- Examples navbar follow-ups (#184): the current app is marked `active` / `aria-current="page"` inside its group
  dropdown, decorative icons in the example chrome carry `aria-hidden="true"`, an unknown feature group fails at
  startup instead of on the first page view, the Object Detail icon uses `fa-solid fa-box` (the regular one is not
  in the free set), and the German catalog has its source references regenerated.

## 0.28.0

### Added

- Inaccessible actions can be rendered **disabled** instead of hidden: setting `CRUD_VIEWS_INACCESSIBLE_ACTIONS`
  (`"hide"` default, `"disable"`), overridable per ViewSet (`inaccessible_actions`) and per CrudView
  (`cv_inaccessible_actions`, resolved on the action's target view via `cv_get_inaccessible_actions()`). Applies to
  context buttons, list actions and card actions. Templates get `cv_disabled` and `cv_disabled_reason`
  (`"permission"` | `"state"`); disabled actions render as a native `<button type="button" disabled>` carrying
  `data-cv-disabled`. New system checks `crud_views.E104` and `viewset.E207` (#149).
- Action menus: list rows, the context toolbar and cards can fold actions into one Bootstrap `⋯` dropdown. Inline
  keys per location via settings `CRUD_VIEWS_LIST_ACTIONS_INLINE`, `CRUD_VIEWS_CONTEXT_ACTIONS_INLINE`,
  `CRUD_VIEWS_CARD_ACTIONS_INLINE`, ViewSet fields `*_actions_inline` and view attributes `cv_*_actions_inline`
  (resolved on the rendering view); `None` (default) keeps today's markup. Toggle icon via
  `CRUD_VIEWS_ACTIONS_MENU_ICON`. Overridable templates `actions_menu.html`, `actions_menu_toggle.html`,
  `actions_menu_item.html`, `actions_menu_item_label.html`. New system checks `crud_views.E105`, `viewset.E208`, `viewset.W290`. Requires the
  Bootstrap JS bundle; a context button's own label also labels its menu item (#174).

### Changed

- A context button's own `label_template` / `label_template_code` now also sets `cv_action_short_label` in its data
  (used as the menu item text; visible to custom templates that show the short label) (#174).
- Child card actions (`CardAction(child_name=...)`) now check the child view's permission like
  `ChildContextButton`. Users without it no longer see the button (previously it rendered and the target answered
  with 403). Guardian child list views still grant access at render time, so their child card actions keep
  rendering, as with `ChildContextButton` (#149).
- `CrudView.cv_get_context_buttons()` includes disabled entries (`cv_disabled=True`, `cv_url=None`) when the target
  view resolves to `"disable"` (#149).
- In the default "hide" mode, the list and card action tags (`cv_list_action`, `cv_list_action_form`,
  `cv_card_action`) no longer pass data for inaccessible actions to their templates (they get an empty context).
  Projects that overrode `list_action.html` / `card_action.html` to draw their own placeholder for `not cv_access`
  should switch the target view to `"disable"` and use the `cv_disabled` branch (#149).

### Internal

- Fixed SonarQube Cloud findings: disabled actions use a native disabled `<button>` instead of
  `<a role="button" aria-disabled="true">` (Web:S6819, mouse-event and identical-link-text rules), and the E255
  check tests assert one condition per `assert` (python:S9073).
- `.superpowers/` (brainstorming mockups) and `.playwright-mcp/` (browser-tool output) are git-ignored (#174).

## 0.27.1

### Added

- System check `viewset.E255`: every explicitly configured context button (ViewSet
  `context_buttons` and view-level `cv_context_buttons`) must resolve its target at startup —
  `child_name`/`child_key`, `sibling_name`/`sibling_key`, and `key_target` on the own or parent
  ViewSet, with the `list` → `card` fallback. Since 0.24.2 a misspelled target made the button
  disappear silently. Buttons equal to a `context_buttons_default()` entry are not checked (#172).
- `ContextButton.cv_check_target(viewset)`, overridable by custom button types (#172).

## 0.27.0

### Added

- Transactions around every write. Form, delete and action views run their write phase
  (`cv_form_valid` + `cv_form_valid_hook`, resp. `action()` + its success/error hook) in
  `transaction.atomic()` on the model's write database. New `CrudView.cv_atomic` (default `True`,
  `False` on `ResourceViewMixin`), `cv_get_atomic()`, `cv_get_db_alias()`, and the seam methods
  `cv_form_valid_process()` / `cv_action_process()` (#31).
- `cv_on_commit(context)` hook: runs after the commit, never after a rollback. The place for mail,
  Celery tasks and webhooks. Workflow views pass the transition record as
  `context["workflow_info"]` (#31).
- Reference page "Request lifecycle, transactions & hooks" with the call chain of every POST view,
  a hook reference, recipes and a migration guide, plus six FAQ entries that link to it. The docs
  build now validates anchors (#31).

### Changed

- **Breaking:** `cv_form_valid_hook`, `cv_action_success_hook` and `cv_action_error_hook` now run
  inside the transaction, before the commit. Move side effects (mail, Celery, webhooks) to
  `cv_on_commit`, or set `cv_atomic = False` to keep the old behaviour (#31).
- **Breaking:** an exception raised in those hooks now rolls back the write; before, the object
  stayed saved (#31).
- **Breaking:** `try/except IntegrityError` inside `cv_form_valid` needs its own nested
  `transaction.atomic()` on PostgreSQL, otherwise the next query raises
  `TransactionManagementError` (#31).
- **Breaking:** code that calls `transaction.atomic(durable=True)` from the write phase now raises
  `RuntimeError`; set `cv_atomic = False` on that view (#31).
- **Breaking:** a custom `post()` that calls `cv_form_valid` / `cv_form_valid_hook` / `action()`
  directly bypasses the transaction and `cv_on_commit`; call `cv_form_valid_process()` /
  `cv_action_process()` instead (#31).

### Fixed

- `CreateView` / `UpdateView` saved the instance and its many-to-many data in separate
  transactions; a failure in `save_m2m()` left a half-saved object (#31).
- `CreateViewParentMixin` with `many_to_many_through_attribute` left an object without a parent
  when adding it to the parent's relation failed (#31).
- The formset and workflow transactions used the `default` database instead of the model's
  routed write database (#31).

### Removed

- **Breaking:** `CrudView.cv_parent_key`. It was never read, so setting it had no effect; system
  check `viewset.W280` now flags it as unknown. The parent link's target is
  `ParentContextButton(key="parent", key_target=...)` (#74).

## 0.26.0

### Added

- Dynamic success target. A view that declares `cv_success_keys = ["list", "detail"]` redirects
  to the sibling view the user came from after a successful submit, using the same origin
  parameter as `cv_cancel_keys`. Links carry the origin when the target lists the key in either
  list; both resolve independently and fall back to `cv_success_key`. Works on create, update,
  delete, custom form, workflow and action views, and in modals (`X-CV-Redirect`). New
  `CrudView.cv_get_success_key()` and system checks `viewset.E253` (unregistered key in
  `cv_success_keys`) and `viewset.E254` (object view in a delete view's `cv_success_keys`; the
  object is gone after success, so it also falls back at runtime).
- FAQ entry on sending Cancel and Save back to the page the user came from.
- The library example's `AuthorUpdateView` uses `cv_success_keys`.

### Changed

- **Breaking:** the setting `CRUD_VIEWS_CANCEL_ORIGIN_PARAM` is renamed to `CRUD_VIEWS_ORIGIN_PARAM`
  (settings field `origin_param`), as it now serves both cancel and success. The default `cv_from`
  is unchanged. `CrudView.cv_cancel_keys_registered()` is replaced by
  `cv_origin_keys_registered(keys)`.

### Fixed

- A `DeleteView` whose `cv_success_key` is an object view (e.g. `"detail"`) crashed with
  `NoReverseMatch` on every successful delete, because the object's pk is `None` after `delete()`.
  System check `viewset.E254` now rejects it at startup. A soft-deleting view that really redirects
  to its object must silence `viewset.E254` (#167).

## 0.25.0

### Added

- django-pipeline support for the asset registry: `cv_sources()` (`crud_views.lib.pipeline`) is a lazy
  `source_filenames` value that fills pipeline packages with core and all registered local assets;
  `CRUD_VIEWS_ASSETS_BUNDLED = True` limits `{% cv_js %}`/`{% cv_css %}` to CDN entries.
- System checks `crud_views.W340`–`W345` for the pipeline integration (missing packages, gaps,
  double loading, unknown keys, kind mismatch, mixed CDN/local bundles).
- `manage.py cv_assets` lists every registered asset and how it is delivered (`--external`,
  `--kind`, `--format json`).

### Changed

- Core assets are part of the registry ordering (`crud_views.lib.assets.iter_bundles()` / `collect()`),
  always first; the bundle key `crud_views` is reserved.

### Internal

- django-pipeline is a test-only dependency.
- Split `check_asset_pipeline` and `asset_rows` into smaller helpers to bring their cognitive complexity
  under SonarQube's limit; no behaviour change.

## 0.24.6

### Changed

- Button groups (context actions, list row actions, formset row controls, card ordering) render as
  `<fieldset class="btn-group">` instead of `<div class="btn-group" role="group">`. Selectors that target
  `div.btn-group` or `[role="group"]` need updating.
- Object-detail table layouts (accordion, striped-rows, table-inline) get a visually hidden
  "Property / Value" column header row.
- `FormSets.init()` no longer takes the unused `instance` and `with_template` arguments.

### Internal

- Code quality is now analysed by SonarQube Cloud (automatic analysis via `.sonarcloud.properties`;
  the local `sonar-project.properties` setup is gone) (#153). The initial scan's findings were
  resolved across src, tests, examples and scripts (#154–#156, #158).
- CI: workflow dependencies are locked (SonarQube supply-chain findings) (#157); Dependabot no
  longer proposes major jQuery bumps for the JS test harness (#161).
- README: SonarQube Cloud badges (Quality Gate, Security, Reliability, Maintainability), and every
  badge now links to its source (#163).

## 0.24.5

### Added

- Example project: a **Context Buttons** app (#91). Tickets with two whole-button variants of the edit button
  (inline `template_code` and a `template=` file) and a detail page that places buttons by hand with
  `cv_context_button`, `cv_context_url`, `cv_context_has_permission` and a `cv_get_context_buttons` loop.
  alice may edit, bob may only view, so logging in as both shows every inaccessible button disappear. The
  FAQ's context-button sections and the Context Buttons reference link to it.
- Example project: "The code behind this page" also shows each app's own templates (Django template
  highlighting), so template-only features such as the manual placement tags are visible next to the code.

### Fixed

- `ViewSet.permissions` / `default_permissions` no longer cache an empty permission lookup for the life of
  the process (#151). A server running while `migrate` created a new model's permissions failed every
  PermissionRequired view of that ViewSet with "permission view not found" until restarted; the empty
  result is now looked up again, and the error message points at `migrate` / restarting.
- A context button with its own `template` / `template_code` was rendered in the `{% cv_context_actions %}`
  header toolbar even when the user lacked access or the action was disabled — only the default template
  checked `cv_access`. `{% cv_context_action %}` now applies the same visibility rule as `cv_context_button`,
  `cv_context_url` and `cv_get_context_buttons`, so custom button templates need no guard of their own
  (#147). `FilterContextButton` now sets `cv_access=True` when shown.
- Docs: the FAQ and the Context Buttons reference no longer claim the header container greys inaccessible
  buttons out — it has hidden them since 0.9.0.

### Changed

- Example project: the "References to documentation" links show an external-link icon and tell screen
  readers they open in a new tab ("(opens in a new tab)" / "(öffnet in einem neuen Tab)").
- The example project's docs cross-link test only accepts a demo link that is the exact target of a link
  inside a "Try it live" box (previously any mention of the URL anywhere on the page counted), and closes
  a fenced code block only on a matching fence, as Markdown does.

## 0.24.4

### Added

- Full English + German translation across all five packages (#88). `crud_views_guardian`,
  `crud_views_polymorphic` and `crud_views_object_detail` ship their first `de` catalogs (guardian
  manage page including the pluralized object count, the polymorphic "Type" picker, the object
  detail app name); the `crud_views` and `crud_views_workflow` catalogs are complete. English is
  the source language and needs no catalog; other languages can be added per project via
  `LOCALE_PATHS`. `docs/development/i18n.md` lists what a new package locale must meet.
- `{% cv_language_selector %}` template tag: renders a `set_language` form listing every entry of
  `settings.LANGUAGES` in its own name ("Deutsch", "English"), so the list stays readable whatever
  language is active. Needs `django.conf.urls.i18n` in the URLconf; themes that override
  `theme_path` provide `snippets/language_selector.html` if they use the tag.
- The bootstrap5 example app is fully translated to German, with the language selector in the
  nav. About/Look-at panels, seed data and feature titles stay English.
- Documentation and live demo link to each other. Every example page in the demo lists the documentation
  sections that explain it under "References to documentation" (German: "Verweise auf die Dokumentation"),
  linking to the `stable` docs; every one of those docs pages has a "Try it live" box linking back to the
  example. A test in the example project checks that every reference resolves to an existing page and heading
  and that every referenced page links back.

### Changed

- English messages quote object names with “…” instead of the German »…« (e.g. "Successfully
  processed workflow step on “Spring sale”"); the German catalog keeps »…«. Tests asserting the
  old English text need updating.

### Fixed

- Model names in headings, actions and messages, and auto-generated ordering labels, upper-case
  only their first letter (Django's `capfirst`) instead of `str.capitalize()`, which lower-cased
  the rest: "API key" stayed "Api key", German "S3-Dateien" became "S3-dateien", and the
  primary key's ordering label read "Id (ascending)" instead of "ID (ascending)".
- object detail: `date`, `datetime` and `timestamp` properties use the active locale's
  `DATE_FORMAT` / `DATETIME_FORMAT` instead of a hard-coded US pattern (German read
  "Okt. 6, 2026"; now "6. Oktober 2026"). English output is unchanged.
- The ViewSet manage page translates its headings and column headers (ViewSet attribute names
  such as `pk` or `pk_name` stay as they are).
- Docs: `!!! note` / `!!! warning` blocks render as boxes on Read the Docs. The `admonition`
  extension was never enabled, so they showed as plain paragraphs starting with a literal `!!! note`.

## 0.24.3

### Changed

- CI coverage: every test matrix row now uploads to Codecov, one report per Django session
  (`coverage-py<python>-dj<django>.xml`, flagged `py<python>`). Previously all sessions wrote the
  same `coverage.xml` and only Python 3.13 × Django 6.0 was uploaded. (#105)
- New `codecov.yml`: statuses wait for all three matrix uploads; `codecov/project` is posted as
  informational, `codecov/patch` keeps the `auto` target; migrations are excluded. (#106)

## 0.24.2

### Fixed

- `FormSet(title=...)` and `CardAction(label=...)` accept `gettext_lazy` strings and keep them
  lazy, so labels defined at class level render in the request's language. Previously they
  raised a pydantic `ValidationError` at import. The `LazyStr` field type moved to
  `crud_views.lib.lazy` (still importable from `crud_views_object_detail.lib.config`). (#131)
- A ViewSet without a `list`/`card` view (e.g. detail-only, as a link target) no longer raises
  `ViewSetKeyFoundError` on its detail page in strict mode (`CRUD_VIEWS_STRICT`, default
  `DEBUG`), and no longer logs a warning per request otherwise: a context button whose target
  view is not registered — like the default `"home"` → `list` — is skipped, the same as an
  unregistered view key. (#132)

## 0.24.1

### Added

- Example project: a static footer on every page showing the django-crud-views version and links to the
  documentation, the GitHub repository and the live demo.

## 0.24.0

### Added

- Public demo of the example project on Render's free plan (`render.yaml`, `.github/workflows/demo.yml`):
  deployed on release tags or manually, data wiped daily. Demo-only settings `project.settings_demo` disable the
  admin, show a reset banner and rate-limit writes per client IP. See the docs, *Live demo* and
  *Deploying the demo*.

### Fixed

- Demo deploy workflow (#135): a deploy that Render queues behind another one (HTTP 202) is followed to `live`
  instead of failing; the daily reset waits until the restarted instance answers (new `X-Demo-Boot` header)
  before its smoke test; logging out is no longer rate-limited.

### Changed

- Example project: the seeded users are `alice/alice` and `bob/bob` only; the `admin/admin` superuser is gone
  (use `manage.py createsuperuser` for the Django admin). The Guardian example also shares an editable document
  with alice.

## 0.23.0

### Fixed

- object detail, card-rows layout: the property detail tooltip now actually shows. Bootstrap
  tooltips are opt-in and nothing initialised them. The new core script
  `crud_views/js/tooltip.js` (emitted by `{% cv_js %}`, CSP/SRI-compatible, no inline script)
  initialises the package's own triggers, marked `data-cv-tooltip`, on page load and after
  modal content is injected. App-owned `[data-bs-toggle="tooltip"]` elements are left to the
  application; the card-rows trigger no longer uses `data-bs-toggle`. Also available as
  `cv.initTooltips(root)` for content you inject yourself. (#125)
- Accessibility of the shipped templates:
  - context and list actions that navigate are plain links now (no `role="button"`);
    icon-only actions carry their name as visually hidden text
    (`<span class="visually-hidden">`, same as the `title`) and their icons are `aria-hidden`
  - list actions that POST (`cv_list_action_method = "post"`, e.g. ordered up/down) and the
    filter toggle (`#cv-filter-toggle`) render as `<button type="button">` instead of
    `<a href="#">`. **If you style these by element (`a.btn`, `a#cv-filter-toggle`), update
    the selector.**
  - formset row controls get correct group labels (the add/delete group was labelled
    "Order") and `aria-label`s on the icon-only buttons
  - object detail: property labels are row headers (`<th scope="row">`) in the accordion,
    table-inline and striped-rows layouts; the card-rows detail tooltip is triggered by a
    labelled `<button>` instead of an `<i role="button" tabindex="0">`
- Guardian: child views with `cv_guardian_accept_global_perms = True` now accept a
  model-level permission on the **parent** model as a fallback, like every other guardian
  check and as documented. Before, the parent check used `user.has_perm(perm, parent_obj)`,
  which never considers global permissions, so such users got 403 on child
  list/detail/create/update/delete while `cv_has_access` still rendered the buttons.
  Strict mode (the default) is unchanged. (#121)
- `ColumnAttrs.__or__` no longer mutates its left operand. Combining the shared presets
  (`Table.ca.w10 | Table.ca.ID`) used to permanently change the preset, so every later
  column using it rendered the extra classes; merging a class onto an empty one produced a
  leading space. (#117)

## 0.22.0

### Added

- Card list ordering can encode the direction in the choices. Prefix an entry in
  `cv_order_fields` with `-` or `+` (`("-created", "Newest first")`, `"-title"`) and the
  toolbar becomes a single "Order by" combo that submits on change; the asc/desc buttons are
  gone. The URL carries the signed value (`?order=-created`, ascending as the bare name),
  `dir` is ignored, the whitelist is exact per signed value, and the combo preselects the
  active choice including `cv_order_default`. Auto-labels for bare signed strings use the
  field's verbose name plus a translated "(ascending)" / "(descending)" suffix. Lists without
  a signed entry keep the combo-plus-buttons toolbar unchanged.
- `viewset.js`: generic `data-cv-action="submit-on-change"` handler that submits the enclosing
  form when the control changes (used by the signed order combo; CSP-safe, no inline handler).

## 0.21.0

### Added

- Dynamic cancel button target. A view that declares `cv_cancel_keys = ["list", "detail"]`
  sends its cancel button back to the sibling view the user came from. Sibling links into such a
  view carry the origin as a validated view key in the query string
  (`?cv_from=detail`, name configurable via `CRUD_VIEWS_CANCEL_ORIGIN_PARAM`). Unknown, disallowed,
  or malformed values fall back to the unchanged `cv_cancel_key`. New system checks
  `crud_views.E103` (invalid parameter name) and `viewset.E252` (unregistered key in
  `cv_cancel_keys`). Views without `cv_cancel_keys` are unaffected. Custom link builders should
  use the new `view.cv_get_link_url(cls, key, obj)` instead of `cv_get_url` to carry the origin.

### Changed

- The create, update, delete and custom-form content templates post to `request.get_full_path`
  instead of `request.path`, so the query string survives a validation re-render. Themes that
  override these templates should do the same to get the dynamic cancel target on re-render.

### Fixed

- `CustomFormNoObjectView` no longer crashes on GET with the default context actions. It
  inherited the detail view's actions (`detail`, `update`, `delete`), which need an object the
  view does not have; it now defaults to the create view's actions
  (`CRUD_VIEWS_CREATE_CONTEXT_ACTIONS`). Views that set `cv_context_actions` themselves are
  unaffected.
- The crispy cancel button on a `CustomFormView` with a `CrispyModelForm` now targets the
  view's object. It used the form's own unsaved `instance`, so `cv_cancel_key = "detail"` on
  such a view linked to a non-existent object. Create and update views are unchanged.

## 0.20.0

### Fixed

- The action column no longer breaks the row separator. `ColAttr.action` used to
  put Bootstrap's `d-flex justify-content-end` on the column's `th` and `td`.
  `display: flex` takes a table cell out of the table layout model, so the cell
  is not stretched to the row height and its bottom border — the row separator —
  sits about 5px above its neighbours; the line visibly steps at the action
  column. The cells now carry a plain `cv-col-action` hook and the shipped
  `table.css` right-aligns them with `text-align`.
- Coverage is now measured for the package source. `pytest` runs from the repository
  root instead of `tests/`, so coverage.py finds the `[tool.coverage.*]` config in
  `pyproject.toml` — previously it found none, measured the test suite instead of
  `src/`, and emitted absolute paths that Codecov silently discarded. The reported
  project figure drops from ~99% to ~94% as a result: that is a measurement
  correction, not a regression. `crud_views_guardian`, missing from the coverage
  `source` list, is now included. (#103)

### Changed

- **Breaking for custom styling and markup assertions:** the action column's
  `th`/`td` classes changed from `d-flex justify-content-end` to
  `cv-col-action`. Projects selecting the action cell by the old class — in CSS
  or in tests — need to update the selector.
- `crud_views_settings.dict` is renamed to `crud_views_settings.as_dict`. The old
  name shadowed the `dict` builtin inside the class body, which breaks annotations
  under PEP 649 deferred evaluation on Python 3.14. Only affects code that reads the
  settings object directly; the template context it feeds is unchanged.
- Importing `crud_views` now fails immediately with `ImportError` if `django-filter` or
  `django-crispy-forms` is missing, instead of importing successfully. Previously, a missing
  `django-crispy-forms` would fail later with a confusing `AttributeError` during rendering;
  a missing `django-filter` was silently tolerated by an inert fallback. Both are required
  dependencies, so this only affects broken installations. The dead `try`/`except ImportError`
  guards that produced the old behaviour have been removed. (#107)

## 0.19.0

### Added

- New system check `viewset.W280`: warns when a view declares a `cv_*` data attribute that no
  `crud_views` class recognizes — a dead attribute or typo (e.g. `cv_message` instead of
  `cv_message_template_code`) — with a near-match suggestion. Exempt an intentional custom
  attribute via `cv_check_ignore_attributes` on the view. Relates to #28. (#86)
- JS unit-test harness (Vitest + jsdom) for the package's static JavaScript
  (`formset.js`, `modal.js`, `toggle.js`), with a `JS Tests` CI workflow and a
  `task test-js` shortcut. Dev-only; does not affect the package.

### Fixed

- `formset.js`: rows marked for deletion now lose their `ORDER` value during client-side
  reordering. The check read `.checked` on the hidden `DELETE` input (always false); it now
  inspects the input type. No server-side impact — Django's `ordered_forms` already
  excluded deleted forms.

## 0.18.0

### Added

- Asset registry CSP support: `{% cv_js %}` / `{% cv_css %}` auto-detect the CSP nonce (django-csp's `request.csp_nonce` on Django 4.2/5.2 and the built-in CSP middleware on Django 6.0) and render `nonce` attributes on all script/link tags. New setting `CRUD_VIEWS_CSP_NONCE_ATTR` (default `csp_nonce`). Output is unchanged when no CSP middleware is present.
- `Asset` dataclass for `register_assets()` entries with SRI `integrity`/`crossorigin` metadata for external URLs; new system checks `crud_views.E330` (malformed integrity) and `crud_views.W332` (integrity on same-origin path).

### Changed

- `AssetBundle.js` and `AssetBundle.css` now hold `Asset` instances instead of plain strings. Code that treated entries as strings (e.g. `bundle.js[0].startswith(...)`) must switch to `bundle.js[0].path`. `register_assets()` itself is unaffected — plain string entries are still accepted and normalized to `Asset` internally.

## 0.17.0

### Added

- Community-health files for the repository: a Contributor Covenant Code of
  Conduct, a contributing guide, a security policy, GitHub issue forms (bug
  report / feature request), and a pull request template. These satisfy the
  GitHub community-standards checklist and do not affect the package.
- Documentation overhaul: the old two-page tutorial is replaced by a six-part series built
  step by step against the `examples/bootstrap5/library` app, with a `cv-sync` CI check that
  keeps marked docs code blocks verbatim-identical to the example source; new `nested.md`
  and `formsets.md` reference pages; a grouped reference nav; a docs-index teaser sharing
  the README voice; FAQ answers cross-linked to reference pages and example apps. Does not
  affect the package.
- README: hero screenshot of the example app and a "Run the example project" section — a
  tool-free `venv`/`pip` path plus a `task dev && task run` shortcut. The tool-free
  instructions are executed verbatim on Linux, macOS and Windows by the new
  `readme-examples` CI workflow. Does not affect the package.
- Breadcrumbs: `CrudViewBreadcrumbMixin` builds a Bootstrap 5.3 breadcrumb from the ViewSet hierarchy — `[prefix] › (ancestors …) › container › object › action` — and `{% cv_breadcrumb %}` renders it (nothing at all for views without the mixin, so it is safe to place unconditionally in `CRUD_VIEWS_EXTENDS`). Leading host-application items come from the new `CRUD_VIEWS_BREADCRUMB_PREFIX` setting (validated by check `E102`) or from overriding `cv_breadcrumb_prefix()`. Labels and links are customizable via `cv_breadcrumb_key_object` (mistyped overrides warn with `viewset.W270`), `cv_breadcrumb_container_label`, `cv_breadcrumb_object_label()` and `cv_breadcrumb_get()`. Ancestors are resolved with parent-scoped queries, so a tampered parent pk in the URL yields 404. All `examples/bootstrap5` feature apps adopt it. See `docs/reference/breadcrumb.md`.
- Conditional field-groups and conditional formsets: a checkbox toggle can hide a group of fields (or an entire first-level formset). When off, validation is skipped entirely (field-level errors included) and values are cleared (formsets: `skip` keeps rows, `purge` deletes them). Enforced server-side; `toggle.js` (registered in the `cv_js` asset registry, modal-aware) handles show/hide only. The formset save flow now runs in a single transaction so a failed sibling save rolls a purge back. System checks: `E310` (conditional on nested formset), `E311` (toggle field missing from the parent form, including never-injected `ConditionalFormSet` toggles), `W320` (non-nullable field cleared by a group), `W321` (`purge` on a formset with `can_delete=False`/`edit_only=True`). See `docs/reference/conditional.md`.

### Fixed

- `task run` now works from the repository root (delegates to `examples/bootstrap5` via a
  taskfile include) — README and the getting-started docs promised it, but the root task
  did not exist.
- Examples and docs used a dead `cv_message` attribute; replaced with the real
  `cv_message_template_code` API (`{{ object }}` interpolation). The underlying
  system-check gap — unknown `cv_*` names are silently ignored — is tracked in #86.
- Repaired committed merge-conflict markers in `docs/faq.md`.

### Changed

- Rich property-display detail moved to the new optional `crud_views_object_detail` app as `ObjectDetailView`. Core `DetailView` is now the simple template-driven view (formerly `DetailCustomView`). Add `crud_views_object_detail` to `INSTALLED_APPS` and migrate `DetailView` + `cv_property_display` usages to `ObjectDetailView` (`from crud_views_object_detail.lib import ObjectDetailView`). Compose `ObjectDetailMixin` for polymorphic/guardian detail views that need property display.
- Object-detail settings renamed `OBJECT_DETAIL_*` → `CRUD_VIEWS_OBJECT_DETAIL_*`.

### Removed

- `DetailCustomView` / `DetailCustomViewPermissionRequired` (use `DetailView` / `DetailViewPermissionRequired`).
- `GuardianDetailCustomViewPermissionRequired` (use `GuardianDetailViewPermissionRequired`).
- External `django-object-detail` dependency (vendored in-tree).

## 0.16.0

### Added

- Public API: `crud_views_workflow.lib` and `crud_views_polymorphic.lib` now expose curated
  public surfaces. `crud_views_workflow.lib` re-exports `WorkflowView`,
  `WorkflowViewPermissionRequired`, `WorkflowModelMixin`, `WorkflowForm`, `BadgeEnum`, and
  `WorkflowComment` (resolved lazily so consumer model modules stay import-safe before the app
  registry is ready). `crud_views_polymorphic.lib` now also exports `PolymorphicDeleteView`,
  `PolymorphicDeleteViewPermissionRequired`, and `PolymorphicContentTypeForm`. The deep submodule
  paths continue to work. These names are added to the API stability policy (#76).
- Expanded Django system checks for developer-time validation (#28): a reusable
  `CheckAttributeType` (E101) asserts an attribute's value type; `cv_formsets` (E204) and
  `cv_polymorphic_formsets` (E205 — keys must be `Model` subclasses, values `FormSets`) are now
  type-validated; `ListView`'s `cv_filter_header_template` is validated (E110); and
  `crud_views_workflow` now raises a check error when the app is installed without its
  `django-fsm-2` (E001) or `django-fsm-2-admin` (E002) dependencies.

### Fixed

- System check IDs for the formset view mixins no longer collide with `cv_key`'s `E200`.
  `cv_formsets`, `cv_polymorphic_formsets`, and `cv_formsets_required` now use distinct IDs
  (`E204`/`E205`/`E206`) (#28).

## 0.15.0

### Fixed
- Card list actions (`CardAction`) targeting POST-only views — ordered up/down or any custom
  `ActionView` — no longer render as bare GET links that return `405 Method Not Allowed`. They now
  emit a hidden POST form plus a submit-form trigger, matching table-list actions, and modal-enabled
  targets render a modal trigger. Behaviour is derived automatically from the target view; no
  `CardAction` change is required (#77). Also fixes a latent bug where `{% csrf_token %}` rendered
  empty inside a card because `cv_card` rendered its template without a request context.

### Changed

- Examples: `examples/bootstrap5` rewritten as one self-contained app per feature
  (library, nested, formsets, workflow, polymorphic, guardian, resources, showcase) with a
  home-page catalog, idempotent `manage.py seed`, rendered source snippets on every landing
  page, and a pytest suite wired into CI. English only; the committed example database and
  German locale files are gone.

## 0.14.0

### Removed
- **Breaking:** the deprecated `CrispyModelViewMixin` alias has been removed (#34). Use
  `CrispyViewMixin` instead — it was always the implementing class, and it works for both
  `CrispyModelForm` and `CrispyForm` views. Migration: replace `CrispyModelViewMixin` with
  `CrispyViewMixin` in imports and view base-class lists.

### Changed
- **Breaking (workflow):** `WorkflowView` now executes its transition logic in `cv_form_valid`
  instead of `cv_form_valid_hook`, matching the framework convention (framework work in
  `cv_form_valid`, `cv_form_valid_hook` reserved for user subclasses). If a subclass overrides
  `cv_form_valid_hook` and relied on `super()` running the transition there, move that
  `super()` call to `cv_form_valid`. Part of #31; the configurable-transaction half of that
  issue is deferred to 1.x.

### Added
- API stability statement: `docs/development/stability.md` defines the public API surface
  covered by semver from 1.0.0 on, the internal/public split (including the formsets
  declaration surface), and the post-1.0 deprecation policy.

## 0.13.0

### Removed
- **Breaking:** the `crud_views_plain` theme app has been removed. It was unused and
  undocumented, so there is no deprecation period. Theme pluggability is unchanged — ship your
  own template-override theme app (see the new `docs/reference/theme.md`). `bootstrap5` remains
  the only bundled theme.

### Changed
- The `examples/plain/` project and the `examples/shared/` directory were removed;
  `examples/bootstrap5/` is now self-contained.

## 0.12.1

### Changed
- Documentation: the Claude Code skill for this project moved out of this repository
  to a standalone repo, [jacob-consulting/skills](https://github.com/jacob-consulting/skills).
  `docs/development/index.md` now points there.

## 0.12.0

### Added
- `Resource` + `ResourceViewMixin`: ViewSets over non-ORM data (list, detail, custom-form and
  form-less actions). Explicit `resource_permissions`, leaf-only nesting, system checks E260–E262.
  See `docs/reference/resources.md`.

### Changed
- E002 viewset-name check now allows digits after the first character; names may no longer
  start with an underscore.

## 0.11.0

### Added
- Asset registry: apps can contribute JS/CSS to `{% cv_js %}`/`{% cv_css %}` via
  `crud_views.lib.assets.register_assets()` in `AppConfig.ready()`. Supports static
  paths and external URLs, `emit=False` suppression for bundler setups, and a
  reusable vendor helper (`crud_views.lib.vendor`) with drift checks W330/W331.
  See `docs/reference/assets.md`.

### Fixed
- Plain theme: create and update views now render `{{ form.media }}`, so form widgets
  that declare a `Media` class no longer lose their CSS/JS on the plain theme. The
  bootstrap5 theme already emits widget media via crispy-forms and is unaffected.

## 0.10.2

### Fixed

- **Formsets:** the parent-required validation for nested formsets is now a real,
  tested rule instead of an always-on placeholder. A grandchild formset with data
  is rejected when its parent row is blank (its foreign key would have nothing to
  point at). Removed the leftover `"Child TODO …"` placeholder message. (#55)
- **Formsets:** the validity gate is now order-independent — an error added to a parent
  form by a child formset's `clean()` reliably rejects the submission instead of slipping
  through to `save()`. (follow-up to #55)

### Added

- **Formsets:** two override points for parent-presence validation:
  - `CrispyModelForm.cv_is_present()` — override on a form to define when it counts
    as a present, savable parent row (defaults to `has_changed()`).
  - `InlineFormSet.cv_parent_required_error` — override the message shown on the
    blank parent row.

## 0.10.1

### Fixed

- `ViewSet.default_permissions` now derives each action key by stripping the trailing `_<model>` from the permission codename instead of splitting on its first occurrence. A custom permission whose codename contains `_<model>` before its end (e.g. `change_book_status` on a `book` model) previously parsed to a truncated action (`change`) that collided with the standard `change` permission; it now parses correctly (`change_book_status`). Standard `add`/`change`/`delete`/`view` permissions are unaffected.

### Deprecated

- `CrispyModelViewMixin` is deprecated in favor of `CrispyViewMixin` and will be removed in a future release. The two are identical; rename imports and base classes to `CrispyViewMixin`. The alias still works in this release.

## 0.10.0

### Fixed

- The list table template `crud_views/table/bootstrap5.html` now works with **both django-tables2 2.x and 3.x**. It uses a new `{% cv_querystring %}` template tag that delegates to django-tables2's `{% querystring_replace %}` (≥ 3.0) or `{% querystring %}` (< 3.0), so list pages no longer raise a `TemplateSyntaxError` depending on the installed version. Custom table templates can use `{% cv_querystring %}` (after `{% load crud_views %}`) to stay version-agnostic too.
- `WorkflowModelMixin` can now be imported before Django's app registry is ready. `crud_views_workflow/lib/mixins.py` no longer imports `ContentType` and `WorkflowInfo` at module level (they are imported lazily inside `get_workflow_info_queryset`), eliminating an `AppRegistryNotReady` error when a consumer model module imports the mixin while apps are still loading.
- The `WorkflowInfo` model index now carries the explicit name `cvw_workflo_workflo_idx` (matching migration `0002`). Previously the index had no name, so Django auto-generated a hashed name and `makemigrations --check` perpetually proposed a `RenameIndex` migration for consumers. No new migration is required; existing databases are unaffected.

### Added

- System-check warning `crud_views.W110`: setting `CRUD_VIEWS_THEME` has no effect (theming is done by overriding templates, not via a setting) and was previously ignored silently. Consumers who set it now get a clear warning with a hint instead of no feedback.

### Docs

- Documented that `{% cv_csrf_token %}` was removed in 0.4.0 (replaced by `{% cv_config %}` / `{% cv_const_js %}`), so consumers upgrading from < 0.4.0 know how to resolve the `TemplateSyntaxError`.

## 0.9.0

### Fixed

- Context-action toolbar and list-row actions no longer raise `ViewSetKeyFoundError` (an HTTP 500 in `DEBUG`, where `CRUD_VIEWS_STRICT` defaults on) when a ViewSet omits a view that the default `*_CONTEXT_ACTIONS`/list actions reference — e.g. a list+detail-only ViewSet and the default `create`/`delete` keys. `CrudView.cv_get_context` now returns an empty context for a key that is neither a context button nor a registered view, so every render path skips it instead of raising. `ViewSet.get_view_class` still raises for unregistered keys (URL routing relies on it).

### Changed

- **Breaking (UX):** actions the current user cannot access are now **hidden** instead of being rendered as greyed-out, disabled buttons. This applies consistently to the context-action toolbar (`{% cv_context_actions %}`) and to list-row actions (`{% cv_list_action %}`), in both the `crud_views` and `crud_views_plain` themes. Permission-restricted users no longer see disabled buttons for actions they cannot perform.
- `WorkflowView` paragraph now names the object it acts on (`Process workflow step on »{{ object }}«`), matching the existing success-message wording, so the object stays visible on the workflow page now that the (previously greyed) detail button is hidden.

## 0.8.0

### Added

- View-level context buttons: set `cv_context_buttons` on a `CrudView` (a list of `ContextButton`s) to define buttons for a single view instead of the whole ViewSet. View-level buttons override ViewSet-level ones with the same `key`; they render only when the key is listed in `cv_context_actions`, matching existing button behavior.
- `FilterContextButton` now honors `label_template` / `label_template_code`, so the filter toggle's label (default `Filter`) can be customized like any other context button.

## 0.7.1

### Added

- `cv_context_url` template tag: resolves the permission-gated target URL for a context-button key — the same context resolution as `cv_context_button` — but returns just the URL string, or `None` when the user lacks access or the action is disabled (`cv_action_enabled` is `False`). Use it to build your own link/tile markup in custom templates: `{% cv_context_url "update" as edit_url %}{% if edit_url %}…{% endif %}`. The object defaults to the view's current object; pass a second argument to target another. Documented in the Context Buttons reference (new "Manual Placement (Template Tags)" section) alongside `cv_context_button` and the `cv_context_has_permission` filter.

## 0.7.0

### Added

- ViewSet-level `extends` field to override the base template for all views in a ViewSet; resolution order is view (`cv_extends_template`) → ViewSet (`extends`) → global (`CRUD_VIEWS_EXTENDS`). Override templates are validated at startup (`crud_views.viewset.E111`).
- `SiblingContextButton`: a context button on a child view that links to a *sibling* collection — another child of the same parent — by reusing the parent PK already present in the current URL. Declare it with `sibling_name` (the sibling child ViewSet) and an optional `sibling_key` (defaults to `list`, auto-falling back to `card` when no `list` view is registered). Only renders on child views (those with a parent); access and `cv_action_enabled` are evaluated against the sibling collection view
- Context button templating & manual placement: `ContextButton` now accepts `template`/`template_code` to render the whole button (not just its label, which `label_template`/`label_template_code` still cover), defaulting to the new `CRUD_VIEWS_CONTEXT_BUTTON_TEMPLATE` setting (default `crud_views/tags/context_action.html`). Place a single button anywhere with `{% cv_context_button "key" %}` (object defaults to the view's object; renders nothing when access is denied — unlike the `{% cv_context_actions %}` container, which greys it out); render a custom loop via `view.cv_get_context_buttons` (access-filtered) + `{% cv_render_context_button ctx %}`; and gate surrounding markup with the `view|cv_context_has_permission:"key"` filter
- Pinned filter: set `cv_filter_pinned = True` on a filtered `ListView`/`CardListView` (or the global `CRUD_VIEWS_FILTER_PINNED` setting, default `False`) to render the filter always-open and hide the filter toggle button. Filter field values are still persisted to the session via `cv_filter_persistence`; only the now-irrelevant expanded/collapsed state is dropped (bootstrap5 renders the filter without its collapse wrapper; the plain theme is unaffected)
- `cv_is_active` is now populated for all context buttons (previously only view-key buttons), so `{% cv_context_button %}` highlights when it points at the current page. Matched by URL router name.
- `ActionView` now evaluates its action result and emits a Django message: a success message (`cv_message_template`/`cv_message_template_code`) on a truthy result and an error message (new `cv_message_template_error`/`cv_message_template_error_code`) on a falsy result. Emission is built in (no `MessageMixin` needed); disable per view with `cv_action_messages = False` or by leaving the templates unset. As a result, `OrderedUpView`/`OrderedDownView` now show their "Moved … up/down" messages automatically.

### Fixed

- Guardian: a custom `ContextButton` whose `key` differs from its `key_target` and that targets a child viewset's `create` view is no longer always rendered as "no access" on list pages. The Guardian list mixin now resolves the button's `key_target` before re-deriving create access, so any create button (not just the built-in `"create"`) gets the parent-object permission check — enabling, e.g., a second differently-styled create button on the same page
- `ParentContextButton`: a parent button targeting an object-permission-gated parent view (e.g. the parent's `detail`) is no longer wrongly hidden on object-less child pages (list/card). Access is now checked against the resolved **parent object** (via `cv_get_parent_object()`) rather than the current view's object, so the button reflects whether the user can access that parent — the same gate as opening the parent detail page directly. The default `parent`→list button is unaffected
- `ParentContextButton` now honors its own `label_template`/`label_template_code` like the other button types (`ContextButton`, `ChildContextButton`, `SiblingContextButton`), instead of silently rendering the target (parent) view's default action label. When no label is set it still falls back to that default. The label-rendering step is now shared via a `ContextButton._apply_label()` helper so no button subclass can omit it
- `MessageMixin`'s error path could never fire (its `cv_get_message` ignored the requested attribute and it guarded on an undefined `cv_error_message`). The success/error message renderer now lives on `CrudView.cv_get_message(*, error=False)`, returns `None` when unconfigured instead of raising, and the dead `MessageMixin.action()` wrapper was removed.
- bootstrap5 example: `CampaignWorkflowView` listed a non-existent `"edit"` context-action key, raising `ViewSetKeyFoundError` ("key edit not registered at campaign") and a 500 on the campaign workflow page. Corrected to `"update"`, the registered key.
- bootstrap5 example: the `/parent/` list 500'd because `ParentTable.id` (a `UUIDLinkDetailColumn`) linked to a `detail` view the parent ViewSet never registered, raising `ViewSetKeyFoundError` ("key detail not registered at parent"). Added the missing `ParentDetailView`.

### Changed

- Formsets: `FormSet.fields` and `FormSet.pk_field` are now optional and derived from the formset `klass` (the inline form's fields and the child model's primary-key name) when omitted; pass them explicitly only to override. New `FormSet.form_show_labels` (default `False`) controls crispy label rendering for inline-formset rows instead of the previously hardcoded value.
- Renamed `crud_views.lib.formsets.mixins.PolymorphicFormSetMixin` to `PolymorphicFormSetsViewMixin`; the old name collided with django-polymorphic's `Polymorphic*FormSet` classes. This formsets API is semi-private, so the rename ships without a deprecation shim — update any `from crud_views.lib.formsets.mixins import PolymorphicFormSetMixin` imports to the new name.

## 0.6.0

### Added

- Card views: `CardOrderMixin` adds whitelisted queryset ordering — declare sortable fields via `cv_order_fields` (`"name"` or `("name", "Label")`) and an optional `cv_order_default` (e.g. `"-name"`). Order field/direction are read from the `cv_order_param`/`cv_order_dir_param` query params and validated against the whitelist, so arbitrary `order_by` input is rejected
- Card views: order-by combo + direction-toggle toolbar, and pagination controls (set `paginate_by` per view to enable). Active filter and ordering are preserved across submits, paging, and reset so all three stay in sync
- New `cv_action_enabled(user, obj)` hook — a secondary action gate evaluated only after `cv_has_access` passes. `cv_has_access` answers "may you do this in principle?" (permission); `cv_action_enabled` answers "is this action currently applicable to *this* object?" (state) — e.g. a locked parent disables child create/delete. Both must be true for the action button to render and the request to be allowed (default: enabled). Enforced for both the plain (`has_permission`) and guardian (`get_object`/`dispatch`) permission paths; the `cv_get_action_object()` helper resolves the relevant object (the instance for object-views, the parent for child create-views). Button/companion-form guards apply across list, context, and card views in the bootstrap5 and plain themes
- New `CRUD_VIEWS_STRICT` setting (defaults to `DEBUG`): in strict mode, exceptions previously swallowed by `ignore_exception` (e.g. unknown view keys in `cv_context_action` template tags or table link columns) are raised so misconfigurations fail loudly during development; in non-strict mode they are logged as warnings under the `crud_views` logger hierarchy
- Logging: swallowed/narrowed exceptions in `DeleteView.cv_get_related_object_url` and the guardian create-button parent resolution are now logged instead of silently ignored

### Fixed

- The filter-persistence endpoint returns 400 (Bad Request) for a malformed JSON body instead of a 500
- `SessionData` no longer writes partial state to the session when the with-block raised
- `cv_check_delete_protection()` runs once per DELETE POST (was called twice)

- Removed all import-time `get_user_model()` calls: `WorkflowInfo.user` now references `settings.AUTH_USER_MODEL` (Django's documented pattern for swappable user models, migration-identical), templatetag modules import without the app registry, and type hints in `lib.view.base` moved under `TYPE_CHECKING`

- Settings checks: a missing `CRUD_VIEWS_EXTENDS` now produces a clear "setting CRUD_VIEWS_EXTENDS is not set" check error instead of crashing; an invalid `CRUD_VIEWS_MANAGE_VIEWS_ENABLED` value is reported (`crud_views.E101`); repeated check runs no longer accumulate duplicate messages

- View registration no longer mutates the context-action lists owned by the settings singleton (copy-on-write when adding the `manage` action), and it now honors `CRUD_VIEWS_MANAGE_VIEWS_ENABLED="no"` instead of an unconditional `if True`

- Formsets: a form/x-form mismatch during nested formset save now raises `CrudViewError` instead of failing silently (the previous `assert Exception(...)` never raised)
- Formsets: fixed an inner loop shadowing the `index` parameter in `FormSet.init()`/`FormSet.template()`, which corrupted prefixes when initializing multiple forms with 2+ child formsets
- Formsets: `PolymorphicFormSetMixin.cv_get_formsets()` now returns `None` for polymorphic models without formsets, as documented, instead of raising `ValueError`
- Formsets: the AJAX formset-template endpoint now returns 400 (Bad Request) for unknown formset keys or a non-integer `num` instead of a 500
- System checks: custom check messages passed to `Check.get_message()` are no longer discarded; `CheckEitherAttribute` now emits its two distinct messages
- System checks: crud_views checks are now registered under the `crud_views` tag (was a leftover placeholder tag `my_new_tag`)
- UUID primary keys: URL patterns now accept any UUID version (previously only version-4 UUIDs matched, so uuid1/uuid7 PKs produced 404s)
- Packaging: the `all` extra now includes `guardian`; fixed the malformed `Repository` URL in `pyproject.toml`
- Example app: fixed a bootstrap5 demo startup crash caused by a duplicate `poly` ViewSet name — the formset polymorphic ViewSet is renamed to `poly_formset` to resolve the collision

### Changed

- **Behavior change:** create/update/delete views no longer decide between create and update by swallowing `AttributeError` from `get_object()`; the object is resolved structurally via `cv_object`. A genuine error inside a custom `get_object()`/queryset now propagates instead of silently running the create path
- `CustomFormNoObjectView` now sets `cv_object = False` explicitly
- Registering two ViewSets under the same name now raises `ViewSetError` instead of silently overwriting the first registration

### Internal

- Pre-commit now runs `ruff check` in addition to `ruff format`
- Removed the stale `docs/tbd/` outline; documented the process-lifetime permission caching of `ViewSet.default_permissions` in the settings reference

- TODO triage: all 37 inline `# todo` markers removed — meaningful ones converted to GitHub issues #27–#34, stale ones and commented-out code blocks deleted

- Renamed `crud_views/lib/formsets/x.py` to `render_tree.py` with a module docstring explaining the XForm/XFormSet render-tree model; renamed `XFormSet.start_at_rows` to `render_rows_only` (semi-private formsets API)

- New nested-formset test suite (Publisher → Book → BookNote) raising formsets coverage from 34–62% to 78–100%; total coverage 95% with a `fail_under = 88` CI gate
- `task bump-patch` now invokes `bump-my-version` (was the unrelated `bumpver` tool); removed the nonexistent `bootstrap5` extra from `noxfile.py`
- Moved internal planning artifacts from `docs/superpowers/` to `superpowers/` so they are no longer built into the documentation site

## 0.5.0

### Changed: `django-ordered-model` is now an optional dependency

- `django-ordered-model` is no longer installed by default — install it via the `ordered` extra: `pip install django-crud-views[ordered]` (also included in the `all` extra)
- Added `get_ordered_model` lazy-import helper so `crud_views.lib.formsets` and the ordered up/down actions import cleanly when the package is absent
- Removed the top-level `ordered_model` import from `formsets.py`; `OrderedCheckBase` now resolves the model through `get_ordered_model`
- New `check_ordered_model_installed` Django system check errors only when a ViewSet actually uses ordering but the `ordered` extra is not installed

> **Upgrade note:** if you use ordered list actions and previously relied on `django-ordered-model` being pulled in automatically, add the `[ordered]` extra to your install.

### Internal

- Migrated the project to a `src/` layout (all packages moved under `src/`); the built wheel is byte-for-byte identical, so there is no change for installed users
- CI: force the codecov action's transitive `actions/github-script` onto Node 24 to clear the Node 20 deprecation warning

## 0.4.3

- Added `crud_views_guardian` to the packaged views list in `pyproject.toml`

## 0.4.2

- Fixed CSRF token handling — the token is now added to `cvGetConfig` instead of being queried from the DOM (strict CSP compatibility)

## 0.4.1

- Excluded the `superpowers` folder from mkdocs navigation

## 0.4.0

### New: `crud_views_guardian` — django-guardian per-object permission support

- Added `crud_views_guardian` sub-package with `GuardianViewSet` and per-object permission checking via django-guardian
- `GuardianListViewPermissionRequired`, `GuardianDetailViewPermissionRequired`, `GuardianCreateViewPermissionRequired`, `GuardianUpdateViewPermissionRequired`, `GuardianDeleteViewPermissionRequired` — drop-in replacements for standard permission-required views
- `GuardianCardListViewPermissionRequired`, `GuardianDetailCustomViewPermissionRequired` — guardian variants for card and custom detail views
- `GuardianManageView` — displays guardian configuration, per-object permission holders, and object counts
- `GuardianObjectPermissionMixin`, `GuardianQuerysetMixin`, `GuardianParentPermissionMixin` — composable mixins for custom guardian views
- `cv_guardian_anonymous_behavior` setting to redirect or deny anonymous users
- `cv_guardian_accept_global_perms` viewset field to control whether global permissions grant access
- Guardian-aware cascading delete display with per-object permission filtering

### New: `CardListView` — card-based list view

- Added `CardListView` and `CardListViewPermissionRequired` — renders objects as Bootstrap cards instead of table rows
- `CardAction` Pydantic model for per-card button configuration with `key`, `label`, `variant`, `flex`, `no_label`, and `child_name` fields
- `cv_card_action` supports child viewset links via `child_name` for cross-viewset card actions
- `cv_card_template` attribute for model-specific custom card templates
- `cv_card_container_class` attribute for configurable card grid layout (default: `col-md-6`)
- `cv_card` and `cv_card_action` template tags for rendering cards and actions
- Default icon changed to `fa-solid fa-rectangle-list`

### New: `DetailCustomView` — custom template detail view

- Extracted `DetailCustomView` as a base class for detail views with full custom template control (no `ObjectDetailMixin`)
- Same `cv_key = "detail"` registration as `DetailView` — use when you want to write your own detail template
- `GuardianDetailCustomViewPermissionRequired` guardian variant

### New: Improved `DeleteView` — cascading deletes and delete protection

- Delete confirmation page now shows all related objects that will be cascade-deleted, grouped and linked
- `cv_check_delete_protection` runs on both GET and POST — hides the delete form when deletion is blocked by protected relations
- Related objects display supports dict-based tree structure with linking to detail views
- Guardian-aware: cascading delete display filters objects by per-object permissions

### New: `ContextButton` improvements

- Added `ChildContextButton` for linking to child viewsets from context action bars
- `ContextButton` resolves "list" to "card" when list view is not registered (fallback)
- `cv_user_in_group` template tag to check group membership in templates

### New: `ManageView` improvements

- `manage_view_class` field on `ViewSet` and `CRUD_VIEWS_MANAGE_VIEW_CLASS` setting for custom manage view subclasses
- `CRUD_VIEWS_GUARDIAN_MANAGE_VIEW_CLASS` setting for custom guardian manage views
- `CRUD_VIEWS_MANAGE_GROUP` setting for group-based manage view access
- `CRUD_VIEWS_MANAGE_SHOW_USERS` setting to show user column in permission holders
- `ManageView` always auto-registered, access controlled by `manage_views_enabled` setting

### CSP compatibility

- Fully compatible with strict Content Security Policy — no inline scripts, inline event handlers, inline styles, or `javascript:` URIs
- New `{% cv_config %}` template tag replaces `{% cv_const_js %}` (backwards-compatible alias retained)
- `{% cv_csrf_token %}` template tag removed — CSRF token read from DOM at point of use
- All interactive behavior handled via event delegation in external `viewset.js`
- Formset CSS animations extracted to `formset.css` static file
- Cancel buttons use anchor `<a href>` instead of `onclick` handlers
- Crispy forms cancel button uses `data-cv-cancel-url` attribute instead of `onclick`

### Other improvements

- `cv_header_icon_class` and `cv_filter_icon_class` simple template tags for icon CSS classes
- ViewSet `get_view_class()` falls back from `list` to `card` key when list view is not registered
- Filter form helper now receives view context

### Bug fixes

- Fixed guardian create button visibility — `cv_create_has_access` now correctly checks permissions
- Fixed guardian list button visibility for per-object permission views
- Fixed anonymous user handling in guardian views (redirect instead of 500)
- Fixed `cv_guardian_accept_global_perms` not being respected in create access checks
- Fixed permission holder queries not scoped to `app_label` in ManageView
- Fixed `ContextButton` failing on child ViewSets without a list view
- Fixed empty string and type assertion for user in context methods
- Fixed `BookReviewDetailView` missing `cv_property_display` configuration in bootstrap5 example
- Added create context action to `BookReviewCardListView` in bootstrap5 example

## 0.3.12

- Fixed `view_delete.content.html` rendering the raw `{{ object }}` string above the delete confirmation form

## 0.3.11

- Fixed `TemplateSyntaxError` caused by the `{% querystring %}` template tag being renamed to `{% querystring_replace %}` in django-tables2 3.0. Updated `crud_views/templates/crud_views/table/bootstrap5.html` to use the new tag name. The old template is preserved as `bootstrap5_lt3.html` for use with django-tables2 < 3.0.

## 0.3.10

- Fixed `TemplateColumn.render()` signature in `ActionColumn`, `LinkChildColumn`, and `UUIDColumn` to be compatible with django-tables2 2.9.x, which changed the method signature from positional `(record, table, value, bound_column, **kwargs)` to `(table, **kwargs)`

## 0.3.9

- Completed German i18n coverage for bootstrap5 example: wrapped all untranslated strings in views (`bar`, `baz`, `foo`, `book`, `campaign`, `detail`, `group`, `group_members`, `author`) with `gettext_lazy`
- Fixed `gettext` → `gettext_lazy` in `detail.py`, `group.py`, `group_members.py` for correct runtime translation of class-level strings
- Fixed wrong entity name in `group.py` cv_messages ("author" → "group")
- Added missing German translations for singular verbose names (`Author`, `Book`) and nav strings
- Cleaned up all fuzzy entries in `crud_views` and `bootstrap5` German `.po` files; corrected bad fuzzy suggestions
- Updated `crud_views` templates: translation strings changed from multiline to single-line `msgid` format
- Added `settings_i18n.py` — minimal Django settings file for running `makemessages`/`compilemessages` without a full project settings module
- Added taskfile tasks: `msg-make-crud_views`, `msg-comp-crud_views`, `msg-make-example`, `msg-comp-example`
- Updated i18n developer documentation with taskfile commands and fuzzy flag guidance

## 0.3.8

- Improved bootstrap5 example: `book_count` is now resolved via the view-callable fallback (view method) while `full_name` is annotated as coming from the model, making the distinction clear

## 0.3.7

- Added documentation and examples for the django-object-detail View-Callable Fallback feature: view methods are called when a `cv_property_display` path is not found on the model instance

## 0.3.6

- Added `docs/reference/custom_form_view.md` documenting `CustomFormView`, `CustomFormViewPermissionRequired`, `CustomFormNoObjectView`, and `CrispyModelViewMixin`
- Added unit tests for `CustomFormView` / `CustomFormViewPermissionRequired` and `CrispyModelViewMixin`

## 0.3.5

- Moved `django-ordered-model` to optional dependency group `ordered` (`pip install django-crud-views[ordered]`)
- Added `docs/reference/ordered_view.md` documenting the ordered views

## 0.3.4

- Moved `BadgeEnum` from `crud_views_workflow.lib.mixins` to `crud_views_workflow.lib.enums`
- Renamed `WorkflowMixin` to `WorkflowModelMixin`

## 0.3.3

- Added `BadgeEnum` (`StrEnum`) covering all Bootstrap contextual colours; use as values in `STATE_BADGES`
- Renamed `WorkflowMixin.STATE_ENUM` → `STATE_CHOICES` and `STATE_BADGES_DEFAULT` → `STATE_BADGE_DEFAULT`
- Fixed `WorkflowMixin.get_state_badge` to render a badge with `STATE_BADGE_DEFAULT` for states absent from `STATE_BADGES` (previously returned plain text)

## 0.3.2

- Changed `WorkflowInfo.workflow_object_id` (PositiveBigIntegerField) to `workflow_object_pk` (CharField, max_length=255) to support UUID, integer, and string primary keys
- Added compound index on `(workflow_object_pk, workflow_object_content_type)` for efficient history lookups

## 0.3.1

- Fixed bug in `WorkflowMixin` using `model.id` instead of `model.pk`
- Added ruff lint GitHub Actions workflow; publish now depends on lint passing
- Added lint badge to README

## 0.3.0

- Added `crud_views_polymorphic` package — polymorphic CRUD views built on `django-polymorphic`
  - `PolymorphicCreateSelectView` / `PolymorphicCreateSelectViewPermissionRequired` — two-step create flow: select subtype then fill subtype form
  - `PolymorphicCreateView`, `PolymorphicUpdateView`, `PolymorphicDetailView`, `PolymorphicDeleteView` and their `PermissionRequired` variants
  - `cv_polymorphic_exclude` / `cv_polymorphic_include` to filter available subtypes; system check `E220` enforces mutual exclusivity
  - Added `PolymorphicView` reference documentation
- `crud_views_workflow` restructured into `lib/` subpackage; `WorkflowComment` extracted as top-level enum (`crud_views_workflow.lib.enums`)
- Added `WorkflowViewPermissionRequired` — enforces `change` permission on workflow views
- Added `WorkflowView.checks()` — validates `form_class`, transition/comment labels, `WorkflowMixin` on model, and required model attributes `STATE_ENUM` / `STATE_BADGES` (checks E230–E235)
- Added `cv_property_display` class attribute to `DetailView` for declarative property group configuration
- Restructured `pyproject.toml`: bootstrap5 deps moved to core dependencies; `workflow`, `polymorphic`, and `all` optional extras added
- Added ruff as formatter and linter, replacing black; ruff pre-commit hook added
- Added `pytest-xdist` for parallel test execution (`-n auto`); nox sessions run in parallel (`-p`)

## 0.2.1
- short app label `cvw` for app `crud_views_workflow`

## 0.2.0

- Added `crud_views_workflow` package: FSM-based workflow views built on `django-fsm-2`
  - `WorkflowMixin` for models — state badges, transition helpers, audit history via `WorkflowInfo`
  - `WorkflowView` — renders available transitions as a radio-select form with optional/required comment support
  - `WorkflowForm` — crispy-forms form with dynamic choices and per-transition comment validation
  - `WorkflowInfo` model — generic foreign key audit log recording every state transition, actor, comment and timestamp
  - `Comment.NONE / OPTIONAL / REQUIRED` per-transition comment requirement declared via `@transition(custom={...})`
  - `on_transition` hook for post-transition side effects
  - Campaign example added to the bootstrap5 example app
- Added unit tests for `crud_views_workflow` (38 tests covering mixin, view, and form behaviour)
- Added `WorkflowView` reference documentation
- Updated nox test matrix to install the `workflow` extra

## 0.1.3

- Made Bootstrap 5 the default theme — templates in `crud_views/` now ship with Bootstrap 5 styling out of the box
- Moved plain (unstyled) templates to a new `crud_views_plain` override package
- Removed `CRUD_VIEWS_THEME` setting (no longer needed; theme is determined by installed apps)

## 0.1.2

- Auto-detect `pk` regex from model's primary key field (`UUIDField` → UUID, `CharField`/`SlugField` → STR, integer fields → INT), removing the need to manually specify `pk=ViewSet.PK.UUID`
- Auto-derive `model` from `cv_viewset` in `CrudView` subclasses

## 0.1.1

- Added `polymorphic` extra to nox test sessions

## 0.1.0

- Updated development status from Alpha to Beta
- Fixed `OrderedDownView.down()` calling `up()` instead of `down()`
- Added a comprehensive test suite covering:
  - INT primary key models (`Publisher`)
  - Nested `ParentViewSet` with parent-child relationships (`Book` under `Publisher`)
  - `django-filter` integration (`ListViewTableFilterMixin`)
  - `MessageMixin` flash messages on create/update/delete
  - Form validation: missing fields, CSRF enforcement, re-render on invalid POST
  - Ordered action views (up/down) with edge cases and permissions
  - Auto-registered manage views with context introspection
  - Polymorphic views: create-select, subtype-specific create/update, detail, delete
- Cleaned up `test_factory.py` dead code

## 0.0.11

- Replaced custom detail view property system (`PropertyGroup`, `Property`, `PropertyInfo`, renderers, `@cv_property` decorator, tabs) with [django-object-detail](https://django-object-detail.readthedocs.io/en/latest/)
