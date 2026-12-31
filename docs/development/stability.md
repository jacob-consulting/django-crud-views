# API stability

From release **1.0.0** on, django-crud-views follows [semantic versioning](https://semver.org/):
breaking changes to the **stable public API** defined here and in the linked canonical inventories only happen in major releases.
This policy is effective from **1.0.0**.

Django 4.2, 5.2, 6.0 and 6.1 are supported. A Django version that has reached upstream
end of life may be dropped in a minor release, with notice in the changelog.

## Dependency floors

The runtime minima below are declared in `pyproject.toml` and tested together on
**Python 3.12 / Django 4.2**, using the exact Django patch version in the table.
The `dependency_floors` nox session installs the package and its `workflow`, `polymorphic`,
`ordered` and `guardian` extras at their lowest declared direct versions. It checks the
installed versions and package origin, then runs the complete package suite (`tests/`)
twice: with `CV_ACCESS_RECORD_REQUESTS=0` and with `CV_ACCESS_RECORD_REQUESTS=1`.
The separate `dependency-floors` CI job runs on every pull request to `main` and every
push to `main`; a failure fails the workflow normally.

| Distribution | Minimum | Scope |
| --- | --- | --- |
| django | 4.2.8 | core |
| pydantic | 2.9.0 | core |
| python-box | 6.0.2 | core |
| django-tables2 | 2.5.3 | core |
| django-filter | 21.1 | core |
| typing-extensions | 4.12.0 | core |
| django-crispy-forms | 2.0 | core |
| crispy-bootstrap5 | 2023.10 | core |
| django-fsm-2 | 4.0.0 | workflow |
| django-fsm-2-admin | 2.0.1 | workflow |
| django-polymorphic | 4.6.0 | polymorphic |
| django-ordered-model | 3.4.3 | ordered |
| django-guardian | 3.3.1 | guardian |

Scope names identify the core package or the optional runtime extra that declares the
requirement. `django-guardian` remains in this promise even though it also appears in
the test extra. Development, build, test and example-only tooling are outside this
minimum-version promise. Test tools are resolved normally under exact runtime constraints
so their installation cannot silently upgrade the versions being tested.

This Django 4.2 baseline is separate from the regular supported Python/Django matrix and its
example-suite coverage. It does not test every runtime minimum against every supported
Python/Django combination or run the Bootstrap example's separate suite. On Django 6.0 and
6.1, `django-fsm-2` 4.0.0 can fail when saving a
[workflow model](../reference/workflow_view.md#basic-usage) guarded by `ConcurrentTransitionMixin`.

The manual `crispy_floor` session retains its targeted Django 4.2/6.0 checks and `format_html` audit.
The manual `manage_report_floor` session tests Pydantic 2.9.0 on Django 5.2 and still
requires a fresh `CV_MANAGE_SCHEMA_EXPORT_DIR`. Both retain their existing developer
commands and remain outside CI.

Bootstrap **5.3.3** is the current template reference target, as used in the
[site base-template recipe](../reference/templates.md#site-base-template) and Bootstrap
example. It is separate from the Python-package minima above: this floor job establishes
neither a tested Bootstrap minimum nor compatibility with every Bootstrap 5.x release.

## The rule

The public API is the set of names listed below and in the linked canonical inventories in the
[reference documentation](../reference/index.md). Everything else is internal:

- any module or name not listed here or in those inventories,
- all names prefixed with an underscore (`_`),
- template internals (block structure and context variables not documented in the reference),
- anything imported *by* django-crud-views from its dependencies.

Internal APIs may change in any release without notice.

Public declarations below and in the linked canonical inventories are **stable** unless explicitly marked otherwise.
A minor release may change provisional APIs with changelog and migration guidance.
A patch release preserves compatibility. Provisional APIs become stable only through
explicit promotion by the maintainer.

The system-check IDs in the [check-ID reference](../reference/check_ids.md) are stable: they are never renumbered or reused; message wording is not part of this promise.
IDs listed in the check-ID reference as reserved for extensions are never assigned to core checks.

## Theme and extension API

| Category | Tier | Canonical inventory |
| --- | --- | --- |
| Icon values, presets, registration and lookups | Stable | [Public icon API](../reference/icons.md#public-theme-api) |
| Button-class registration and lookups | Stable | [Public button API](../reference/buttons.md#public-theme-api) |
| Namespace, tooltip placement, data-prefix and label-floor registrations | Stable | [Public theme API](../reference/theme.md#public-theme-api) |
| Asset registration, vendor helpers and pipeline sources | Stable | [Public asset API](../reference/assets.md#public-theme-api) |
| Core and workflow class-key names | Stable | [Class table](../reference/buttons.md#the-class-table), including its breadcrumb, navbar, bulk and workflow tables |
| Semantic icon-key names | Stable | [Default icon inventory](../reference/icons.md#default-table) |
| Default CSS classes and icon glyphs | Presentation | Values in those class and icon tables |
| Other leaf-template contexts | Provisional, except explicit stable contracts | [Button projections](../reference/buttons.md#the-leaf-contract), [form leaf](../reference/buttons.md#the-form-leaf-contract) and [template reference](../reference/templates.md) |
| Object-detail bundle key / individual asset paths | Stable / Provisional | [Object-detail assets](../reference/assets.md#object-detail-tab-initialization-order) |
| CSS token names and Bootstrap fallback behavior | Stable | [Six CSS tokens](../reference/theme.md#css-tokens); literal fallback values are presentation |
| Browser adapters, factory, initializers, events, modal IDs and documented core data attributes | Stable | [Browser compatibility tiers](../reference/javascript.md#compatibility-tiers) and their linked exact inventories |
| Legacy conditional/formset hooks and fragment transport | Provisional | [Legacy integration boundary](../reference/javascript.md#legacy-hooks-and-fragment-transport) |
| Exact diagnostic warning wording | Internal | [Browser compatibility tiers](../reference/javascript.md#compatibility-tiers); documented failure and fallback behavior is retained |

Minor releases may add keys but may not rename or remove them. Default CSS class values and icon glyphs are presentation:
they may change in a minor release with a changelog note. This does not make structural behavior arbitrary presentation:
element selection, grouping, label resolution, escaping and authorization retain their documented contracts.
Provisional contexts follow the minor-release changelog/migration and patch-compatibility rule above. Existing explicit
stable template contracts, including the base/layout, navbar and bulk contracts below, keep their guarantees.
Experimental navigation retains its exact separate inventory and opt-in app ownership below; its defaults are not core keys.

`_REGISTRY` and `_get_default_button_classes` remain internal; theme tests use public
`get_button_classes()` from the button reference. Public projections do not expose private producer classes,
normalizers, traversal helpers or caches.

### Earlier rendering contracts

Existing rendering contracts retain their app and tag tiers. Conditional Python declarations remain provisional;
the declared formset API, heading tags/class keys, object-detail configuration and tags, badge configuration,
and theme label-floor registration keep their stable contracts. Their reference pages describe supported behavior
and limits; classification does not broaden authorization, persistence, widget, backend or theme support.

The following other-leaf projections are provisional, except for an explicit stable promise in the linked reference:

| Projection | Canonical inventory and limits |
| --- | --- |
| Conditional wrappers | [Bound conditional context](../reference/conditional.md#copied-conditional-wrapper) |
| Formset rendering data and native controls | [Formset projection](../reference/formsets.md#template-projection-and-native-controls) |
| Formset/row JSON data | [Exact JSON projections](../reference/formsets.md#exact-json-projections); grammar metadata is distinct from authorized request identity |
| Heading icon placement data | [Heading icons](../reference/icons.md#heading-icons) |
| Object-detail component/group/value data | [Projection and stable targets](../reference/object_detail_layout_packs.md#template-projection-and-stable-targets), retaining documented identity input and target guarantees |
| Badge rendering data | [Badge context](../reference/object_detail_badges.md#resolution-and-template-context); configuration stays stable and callbacks are not repeated by templates |
| Selected page-form helper | [Copied inner form template](../reference/theme.md#copied-inner-form-template); page ownership of the outer form and CSRF remains intact |

No projection promotes its private producer constructors, traversal, collision-scope transport, registry state,
JavaScript controllers or ownership maps. The internal reclean regression recipe is not a persistence API.
`CardAction.no_label` and `cv_no_label` remain removed; the retained singular/plural label-mode APIs are unchanged.
Check-ID policy is separate from this theme classification. Past test counts, companion receipts and harness
details are historical evidence, not public APIs or new browser, visual or assistive-technology acceptance.

### Data-attribute ownership

Core reserves `data-cv-*`. Third-party apps may use an app-named sub-prefix such as `data-cv-typeahead-*`.
The configured native provider prefix (for example `bs`) is independent of this ownership rule.
Documented core attributes follow the [browser contract](../reference/javascript.md#data-attributes).
The experimental markers retain their experimental tier. These eight undocumented attributes remain internal:

- `data-cv-access-results`
- `data-cv-access-row`
- `data-cv-access-trace`
- `data-cv-guardian-policy`
- `data-cv-trace-outcome`
- `data-cv-trace-result`
- `data-cv-trace-summary`
- `data-cv-url`

## Public API

### `crud_views` (core)

**ViewSets** — `crud_views.lib.viewset`:
`ViewSet`, `ParentViewSet`

**Project checks (stable)** — `crud_views.checks`:
`url_configuration_loaded`

Both APIs are stable since 1.0.0rc2. Call `crud_views.checks.url_configuration_loaded() -> bool`
first to discover views imported through URL configurations. The static method
`crud_views.lib.viewset.ViewSet.registered() -> tuple["ViewSet", ...]` returns the original ViewSets
in registration order without loading URLs.
See [Writing a project check](../reference/check_ids.md#writing-a-project-check).

**Context button defaults (stable)** — `crud_views.lib.viewset`:
`context_buttons_default`

**Ancestor configuration (stable)** — `crud_views.lib.viewset`:
`AncestorPolicy`, `AncestorPermissions`

**View base** — `crud_views.lib.view`:
`CrudView`, `CrudViewPermissionRequiredMixin`, `Variant`

**Context buttons (stable)** — `crud_views.lib.view`:
`ContextButton`, `ChildContextButton`, `ParentContextButton`, `SiblingContextButton`,
`FilterContextButton`, `CardAction`, `ViewContext`

**Modal requests (provisional)** — `crud_views.lib.view`:
`cv_is_modal_request`

**Tables (stable)** — `crud_views.lib.table`:
`Table`, `LinkDetailColumn`, `UUIDLinkDetailColumn`, `LinkChildColumn`, `LinkDetailColumnMixin`,
`ActionColumn`, `TableWithViewContext`, `UUIDColumn`, `NaturalDayColumn`, `NaturalTimeColumn`

`check_access` is a stable constructor option on `LinkDetailColumn`, `UUIDLinkDetailColumn` and
`LinkChildColumn`. You can override `crud_views/columns/child_disabled.html` to customize disabled
child cells. Under the policy for other leaf templates, this override and its context, including
`cv_disabled_reason`, are provisional.

**Views** — `crud_views.lib.views`:
`ListView`, `ListViewPermissionRequired`, `DetailView`, `DetailViewPermissionRequired`,
`CreateView`, `CreateViewPermissionRequired`, `UpdateView`, `UpdateViewPermissionRequired`,
`DeleteView`, `DeleteViewPermissionRequired`, `ActionView`, `ActionViewPermissionRequired`,
`OrderedUpView`, `OrderedUpViewPermissionRequired`, `OrderedDownView`, `OrderedDownViewPermissionRequired`,
`CustomFormView`, `CustomFormViewPermissionRequired`, `CustomFormNoObjectView`,
`CustomFormNoObjectViewPermissionRequired`, `CardListView`, `CardListViewPermissionRequired`, `ManageView`,
`CreateViewParentMixin`, `ListViewTableMixin`, `ListViewTableFilterMixin`, `MessageMixin`

**App-developer view helpers (stable)** — `crud_views.lib.views`:
`RedirectChildView`, `ListViewFilterFormHelper`

`ManageView` enforces its manage group itself; it has no separate permission-required variant.
The dotted setting value `crud_views.lib.views.manage.ManageView` remains valid for `CRUD_VIEWS_MANAGE_VIEW_CLASS`.
Existing `crud_views.lib.views.form` and `crud_views.lib.views.manage` submodule imports
continue to work but receive no general stability promise. The dotted setting value is a compatibility
exception; the setting's default remains `None`.

`DetailView` is the simple, template-driven detail view. Rich property-display detail
(structured property groups, previously on `DetailView` via django-object-detail) lives in the
optional `crud_views_object_detail` app as `ObjectDetailView`
(`from crud_views_object_detail.lib import ObjectDetailView`).

**Crispy forms integration** — `crud_views.lib.crispy`:
`CrispyViewMixin`, `CrispyModelForm`, `CrispyForm`, `CrispyDeleteForm`, `Submit`, `Button`, `Reset`,
`Column1`, `Column2`, `Column3`, `Column4`, `Column5`, `Column6`,
`Column7`, `Column8`, `Column9`, `Column10`, `Column11`, `Column12`

**Formsets (declaration surface)** — `crud_views.lib.formsets`:
`FormSetMixin`, `FormSets`, `FormSet`, `InlineFormSet`, `Formsets`, `FormControl`

The formsets machinery behind them (rendering
tree, per-formset plumbing) is internal, and stays internal in 1.0.

**Compact formsets (stable)** — `crud_views.lib.formsets`:
`CompactLayout`, `CompactColumn`, `CompactWidgetCompatible`

**Conditional forms (provisional)** — `crud_views.lib.conditional`:
`ConditionalFormSet`, `ConditionalGroup`, `ConditionalGroupFormMixin`, `ConditionalGroupModelForm`,
`ModelFieldToggle`, `QuerysetConditions`, `ToggleGroup`, `ToggleSource`, `UIFieldToggle`, `ValueToggle`

**ViewSet exceptions (stable)** — `crud_views.lib.exceptions`:
`ViewSetKeyFoundError`, `ViewSetNotFoundError`

**Deletion (provisional)** — `crud_views.lib.deletion`:
`inspect_deletion`, `DeleteInspection`, `RelatedObjects`, `DeletePreviewContribution`,
`DeletePreviewBoundary`, `merge_delete_preview`, `execute_deletion`, `NativeDeleteBlocked`

These helpers support custom application flows under the
[deletion API contract](../reference/delete_view.md#inspection-and-provider-api).
The caller authorizes the target, selects the database and owns application checks and surrounding transactions.
Preview completeness is not permission to delete; ordinary templates use the filtered view context.

**Resources** — `crud_views.lib.resource`:
`Resource`, `ResourceViewMixin`

**Breadcrumbs (stable)** — `crud_views.lib.breadcrumb`:
`Breadcrumb`, `BreadcrumbItem`, `CrudViewBreadcrumbMixin`

**ViewSet Navigation** — `crud_views.lib.navbar`:
`NavBar`, `NavItem`, `CrudViewNavBarMixin`

The public surface also includes the per-view `cv_navbar` attachment and the
`{% cv_navbar %}`, `{% cv_navbar_identity %}` and `{% cv_navbar_items %}` tags in the `crud_views` tag library.
The declaration fields and supported behavior in the
[ViewSet Navigation reference](../reference/navbar.md) are stable at 1.0 under this policy.
The override contract includes exactly `crud_views/tags/navbar.html`,
`crud_views/tags/navbar_identity.html`, and `crud_views/tags/navbar_items.html`, with the documented
`cv_navbar` value and fields `object`, `label`, `icon`, `items`, `template`; item fields are `label`, `icon`,
`url`, `active`. See [ViewSet Navigation context](../reference/templates.md#viewset-navigation-context) for their meanings
and independent empty guards. The six ordinary class keys `navbar:wrapper`, `navbar:identity`, `navbar:nav`,
`navbar:item`, `navbar:link` and `navbar:link-active` use the existing registry, theme registration and
project-setting precedence, including empty removal. See their
[defaults](../reference/buttons.md#viewset-navigation-classes) and
[registration recipe](../reference/theme.md#navbar-class-registration).
Supported composition includes the [owner-heading recipe](../reference/navbar.md#owner-as-page-heading)
through existing context and components, retaining view titles, actions, extension blocks and fallback.
Heading hierarchy belongs to the theme; the stock plain identity is unchanged. `NavBar(template=...)`
selects only the full wrapper; component tags and direct includes retain normal independent leaf selection.
Private builders, resolvers, normalization helpers and check carriers remain internal.
There is no navbar-specific provisional exception: public breaking changes follow the major-release,
deprecation and migration policy below.

**Bulk actions** — `crud_views.lib.bulk`:
`BulkSelectionMixin`, `BulkFormViewPermissionRequired`, `BulkConfirmForm`

The contract also includes the attributes
`cv_bulk_actions`, `cv_bulk_max`, `cv_bulk_confirm` and `cv_bulk_objects`; the hooks
`cv_bulk_has_permission(obj)` and `cv_bulk_check(obj)`; and the read-only property `cv_bulk_header`.
The POST fields are `cv_bulk_ids`, `cv_bulk_blocked_ids` and `cv_bulk_stage`; the `cv_bulk_` prefix is reserved.
The override contract includes `crud_views/view_bulk_form.html`, `crud_views/view_bulk_form.content.html`,
`crud_views/snippets/bulk_toolbar.html`, `crud_views/columns/bulk_select.html`,
`crud_views/snippets/message/bulk.html`, `crud_views/snippets/bulk/blocked.html`,
`crud_views/snippets/bulk/eligible.html` and `crud_views/tags/button/bulk.html`. The two review snippets receive
`bulk_review` with `objects` and `blocked`; each blocked item has `pk`, `label` and `reasons`.
The six data attributes are `data-cv-bulk`, `data-cv-bulk-item`, `data-cv-bulk-all`, `data-cv-bulk-count`,
`data-cv-bulk-action` and `data-cv-bulk-enhanced`. The seven class keys are `bulk:toolbar`, `bulk:controls`,
`bulk:select-all`, `bulk:checkbox`, `bulk:actions`, `bulk:card-cell` and `bulk:card-select`, with the
label-mode location `bulk` (floor `both`). Four additional variant keys, `bulk:primary`, `bulk:secondary`,
`bulk:tertiary` and `bulk:danger`, support effective-mode suffixes `:label`, `:icon` and `:both` with normal
presence-based precedence; the seven utility keys do not. The bulk leaf's flat contract is documented in
[Bulk button leaf](../reference/buttons.md#bulk-button-leaf); its data builder remains internal.
These names and the behavior in the
[bulk actions reference](../reference/bulk_actions.md) are stable at 1.0.
There is no bulk-specific provisional exception: public breaking changes follow the major-release,
deprecation and migration policy below.

**Link access** — `crud_views.lib.link_access`:
`check_link_access`, `LinkAccess`

The enum members are `LinkAccess.ALLOWED`, `LinkAccess.DENIED_PERMISSION` and
`LinkAccess.DENIED_STATE`. The function takes positional-or-keyword `target` and `user`, with keyword-only
`obj` and `known_ancestors`. `LinkAccess` is a regular enum: only `ALLOWED` is truthy.
Both denial members are false, and members are not interchangeable with raw strings.
These names, the calling convention, the three results with their boolean value, the input validation cases
and the order parent gates, own permission, state are stable at 1.0. The
[link access reference](../reference/link_access.md) also describes current behavior that is not part of
this promise: which reached gate checks which database, the order of a denial against a configuration
error, and the wording of error messages beyond their `check_link_access` prefix.
See [Permission by parent](../reference/link_access.md#permission-by-parent) for a nested collection example.

**Settings**: all `CRUD_VIEWS_*` settings documented in the
[settings reference](../reference/settings.md).

The implementation singleton `crud_views.lib.settings.crud_views_settings` is internal;
applications configure the documented Django settings instead.

**Template tags**: the [template-tag catalogue](../reference/template_tags.md) lists the
`crud_views` and `crud_views_formsets` libraries with their tiers. The explicit tiers on this page
and in the catalogue are authoritative. Documenting a provisional or internal tag does not make it stable.

**Base templates (stable)**: the following layout blocks and tags are stable; see the
existing [base-template reference](../reference/templates.md#base-template) for their use.

| Contract | Tier | Names |
| --- | --- | --- |
| Layout blocks | Stable | `cv_content`, `cv_filter`, `cv_header`, `cv_context`, `cv_paragraph`, `cv_breadcrumb`, `cv_navbar` |
| Template tags | Stable | `cv_config`, `cv_css`, `cv_js`, `cv_messages` |

**Declared attributes and hooks**: the documented `cv_*` class attributes of the classes
above, and the documented overridable hooks — e.g. `cv_form_valid` (framework work step),
`cv_form_valid_hook` (user extension point), `cv_post_hook`, `cv_form_invalid_hook`,
`cv_form_valid_redirect`, and the transaction API: `cv_atomic`, `cv_get_atomic`,
`cv_get_db_alias`, `cv_on_commit`, `cv_form_valid_process`, `cv_action_process`
(see [Request lifecycle, transactions & hooks](../reference/request_lifecycle.md)).
On `CrudView`, override `cv_has_access_for_parent(cls, user, parent_obj)` to decide link permission
for a nested collection.
A bulk destination (`BulkFormViewPermissionRequired`) does not call `cv_form_valid_process`, because it runs
`cv_form_valid` and `cv_form_valid_hook` itself inside `cv_get_atomic()` after its eligibility check.
An override of `cv_form_valid_process` has no effect on a bulk destination; applications override
`cv_form_valid` or `cv_form_valid_hook` there, as described in
[How a submission is handled](../reference/bulk_actions.md#how-a-submission-is-handled).
The public method `CrudView.cv_check_request(self) -> HttpResponse | None` runs once when reached,
after ancestor admission and before the handler. Return `None` to continue or an HTTP response to stop.
Raise `PermissionDenied` for 403 or `Http404` for 404. Other exceptions propagate.
See [Request authorization](../reference/permissions_and_access.md#request-authorization).
The attribute `cv_inaccessible_actions`, the ViewSet argument `inaccessible_actions` and the setting
`CRUD_VIEWS_INACCESSIBLE_ACTIONS` accept `"hide"`, `"disable"` or a mapping with the keys `"permission"` and
`"state"`. The public classmethod `CrudView.cv_get_inaccessible_action_mode(cls, reason: str) -> str` returns
the mode for a refusal reason.
See [Asking for the mode](../reference/inaccessible_actions.md#asking-for-the-mode).

### `crud_views_workflow`

**Workflow** — `crud_views_workflow.lib`:
`WorkflowView`, `WorkflowViewPermissionRequired`, `WorkflowModelMixin`, `WorkflowForm`,
`BadgeEnum`, `WorkflowComment`

**Workflow history model** — `crud_views_workflow.models`:
`WorkflowInfo`

**Transition execution (provisional)** — `crud_views_workflow.lib`:
`run_transition`

The `on_transition` hook is the documented overridable method on `WorkflowView`
(it runs inside the transaction; `context["workflow_info"]` is available in `cv_on_commit`).

### `crud_views_polymorphic`

**Polymorphic views and form** — `crud_views_polymorphic.lib`:
`PolymorphicCreateSelectView`, `PolymorphicCreateSelectViewPermissionRequired`,
`PolymorphicCreateView`, `PolymorphicCreateViewPermissionRequired`,
`PolymorphicUpdateView`, `PolymorphicUpdateViewPermissionRequired`,
`PolymorphicDeleteView`, `PolymorphicDeleteViewPermissionRequired`,
`PolymorphicDetailView`, `PolymorphicDetailViewPermissionRequired`, `PolymorphicContentTypeForm`

`PolymorphicContentTypeForm` is used by the create-select flow.

### `crud_views_guardian`

**Guardian ViewSet** — `crud_views_guardian.lib.viewset`:
`GuardianViewSet`

**Guardian views** — `crud_views_guardian.lib.views`:
`GuardianManageView`, `GuardianListViewPermissionRequired`, `GuardianCardListViewPermissionRequired`,
`GuardianDetailViewPermissionRequired`, `GuardianCreateViewPermissionRequired`,
`GuardianUpdateViewPermissionRequired`, `GuardianDeleteViewPermissionRequired`, `GuardianActionViewPermissionRequired`

**Guardian permission mixins (stable)** — `crud_views_guardian.lib.mixins`:
`GuardianObjectPermissionMixin`, `GuardianParentPermissionMixin`

### `crud_views_object_detail`

**Object detail (stable)** — `crud_views_object_detail.lib`:
`ObjectDetailView`, `ObjectDetailViewPermissionRequired`, `ObjectDetailMixin`, `PropertyConfig`,
`PropertyGroupConfig`, `BadgeConfig`, `LinkConfig`, `x`

**Object-detail settings class (provisional)** — `crud_views_object_detail.lib.conf`:
`CrudViewsObjectDetailSettings`

**Object-detail configuration (stable)**: the documented attributes and ID hook, the four Django
settings and the six tags in the `crud_views_object_detail` tag library are stable contracts.

| Contract | Tier | Names |
| --- | --- | --- |
| Object-detail attributes | Stable | `cv_property_display`, `cv_object_detail_layout`, `cv_object_detail_show_help_text`, `cv_object_detail_id` |
| Object-detail ID hook | Stable | `cv_get_object_detail_id` |
| Object-detail settings | Stable | `CRUD_VIEWS_OBJECT_DETAIL_SHOW_HELP_TEXT`, `CRUD_VIEWS_OBJECT_DETAIL_TEMPLATE_PACK_LAYOUT`, `CRUD_VIEWS_OBJECT_DETAIL_TEMPLATE_PACK_TYPES`, `CRUD_VIEWS_OBJECT_DETAIL_PROPERTY_TEXT_NEWLINE` |
| Object-detail tags | Stable | `render_object_detail`, `render_group`, `render_property`, `render_property_value`, `cv_icon`, `cv_button_class` |

`cv_property_display` declares the property groups. `cv_object_detail_layout` and
`cv_object_detail_show_help_text` override their settings for a view; `cv_object_detail_id` supplies
the component token, and `cv_get_object_detail_id()` can choose it using the request.
See the [object-detail view](../reference/object_detail_view.md),
[configuration and ID hook](../reference/object_detail_configuration.md) and
[settings reference](../reference/object_detail_settings.md) for supported behavior.

## Experimental navigation

This opt-in experiment ships alongside the stable APIs above. Only the explicit entries
below are excluded from the stable contract: there is no blanket prefix exemption.
A **minor release** may change these experimental APIs with changelog and migration guidance.
A **patch release** preserves compatibility. Stable status requires **explicit promotion** by
the maintainer. Internal underscore modules are listed for delivery completeness; listing
one does not make its private helpers public.

The `crud_views_experimental` app ships in the same distribution, with no extra dependencies.
Enable it explicitly in `INSTALLED_APPS` and import from `crud_views_experimental.navigation`.
`CrudViewsExperimentalConfig.ready()` registers the navigation checks; this AppConfig also
owns the 18 class defaults. App activation provides its template tag loader, templates,
static assets and German catalogue. Core-only startup registers neither experimental checks
nor defaults. The old import/template/static locations have no compatibility aliases; see
the [direct migration](../migrating-1.0.md#experimental-navigation-app-move).

The [experimental navigation reference](../experimental/navigation.md) defines
constructor defaults, validation, supported values, callable signatures, ownership and result
semantics for this inventory. The settings-reference statement above excludes exactly
`CRUD_VIEWS_NAVS` and `CRUD_VIEWS_NAVIGATION_DIAGNOSTICS` from its stable promise.
The declaration fields, methods, tags, template contexts, class slots and browser API below
are experimental even when documented in another reference page.

### Declaration lifecycle {#navigation-import-lifecycle}

Public imports and declaration construction work **before Django settings** are configured,
including inside a settings module. Both **direct and dotted** declarations are supported.
Explicit lookup happens **after setup**; CRUD resolution happens **after URL registration**.
This does not make application model imports setup-safe. Providers and lazy values are
retained without execution until an explicit resolution. Registration and unused attachment
do not invoke providers, access checks or metadata hooks. Fresh resolution recomputes;
callers explicitly retain a result for repeated render/export. These lifecycle guarantees are
part of the experimental contract, with executable fresh-process proofs in the registry and
documentation suites.

### Finite surface inventory

Names in `field` rows are constructor/result members; `NavNode.node_attrs` denotes the
arbitrary metadata keyword collection, not a fixed metadata schema. `parameter` rows qualify
Python method/function arguments; tag parameters are separate. Cooperative mixin
`checks()` and `get_context_data(**kwargs)` retain the ordinary superclass protocol.
The context rows include inherited caller `request`, local `cv_navigations`, the renderer's
four supplied values and the recursive include's `node`, `depth`, `panel_id` and
`initial_open`. Display fields are presentation copies; `expand` and `collapse` are
keys inside the serialized `toggle_labels` JSON, while `heading` belongs only to the
flattened top-menu projection. Export is a list of the exact `ResolvedNode` fields,
recursively, with independent JSON-compatible metadata copies; it excludes diagnostics.
Paths below are repository paths: remove `src/crud_views_experimental/templates/` for template
loader names and `src/crud_views_experimental/static/` for static asset names.

<!-- navigation-inventory:start -->

| Kind | Exact entry | Classification |
| --- | --- | --- |
| module | `src/crud_views_experimental/__init__.py` | Experimental |
| module | `src/crud_views_experimental/apps.py` | Experimental |
| module | `src/crud_views_experimental/templatetags/__init__.py` | Experimental |
| catalogue | `src/crud_views_experimental/locale/de/LC_MESSAGES/django.po` | Experimental |
| catalogue | `src/crud_views_experimental/locale/de/LC_MESSAGES/django.mo` | Experimental |
| module | `src/crud_views_experimental/navigation/__init__.py` | Experimental |
| module | `src/crud_views_experimental/navigation/_diagnostics.py` | Experimental |
| module | `src/crud_views_experimental/navigation/_identity.py` | Experimental |
| module | `src/crud_views_experimental/navigation/_integration.py` | Experimental |
| module | `src/crud_views_experimental/navigation/_render.py` | Experimental |
| module | `src/crud_views_experimental/navigation/_resolver.py` | Experimental |
| module | `src/crud_views_experimental/navigation/_routes.py` | Experimental |
| template | `src/crud_views_experimental/templates/crud_views_experimental/navigation/children.html` | Experimental |
| template | `src/crud_views_experimental/templates/crud_views_experimental/navigation/navbar.html` | Experimental |
| template | `src/crud_views_experimental/templates/crud_views_experimental/navigation/node_content.html` | Experimental |
| template | `src/crud_views_experimental/templates/crud_views_experimental/navigation/tree.html` | Experimental |
| asset | `src/crud_views_experimental/static/crud_views_experimental/navigation/navigation.css` | Experimental |
| asset | `src/crud_views_experimental/static/crud_views_experimental/navigation/tree.js` | Experimental |
| example-file | `examples/bootstrap5/navigation_demo/__init__.py` | Example only |
| example-file | `examples/bootstrap5/navigation_demo/forms.py` | Example only |
| example-file | `examples/bootstrap5/navigation_demo/migrations/0001_initial.py` | Example only |
| example-file | `examples/bootstrap5/navigation_demo/migrations/__init__.py` | Example only |
| example-file | `examples/bootstrap5/navigation_demo/models.py` | Example only |
| example-file | `examples/bootstrap5/navigation_demo/navigation.py` | Example only |
| example-file | `examples/bootstrap5/navigation_demo/seed.py` | Example only |
| example-file | `examples/bootstrap5/navigation_demo/static/navigation_demo/export.js` | Example only |
| example-file | `examples/bootstrap5/navigation_demo/static/navigation_demo/navigation.css` | Example only |
| example-file | `examples/bootstrap5/navigation_demo/templates/navigation_demo/answer_list.html` | Example only |
| example-file | `examples/bootstrap5/navigation_demo/templates/navigation_demo/base.html` | Example only |
| example-file | `examples/bootstrap5/navigation_demo/templates/navigation_demo/crud_base.html` | Example only |
| example-file | `examples/bootstrap5/navigation_demo/templates/navigation_demo/node_content.html` | Example only |
| example-file | `examples/bootstrap5/navigation_demo/templates/navigation_demo/preview.html` | Example only |
| example-file | `examples/bootstrap5/navigation_demo/templates/navigation_demo/workflow.html` | Example only |
| example-file | `examples/bootstrap5/navigation_demo/templates/navigation_demo/history.html` | Example only |
| example-file | `examples/bootstrap5/navigation_demo/templates/navigation_demo/help.html` | Example only |
| example-file | `examples/bootstrap5/navigation_demo/tests.py` | Example only |
| example-file | `examples/bootstrap5/navigation_demo/urls.py` | Example only |
| example-file | `examples/bootstrap5/navigation_demo/views.py` | Example only |
| export | `CrudViewNavigationMixin` | Experimental |
| export | `NavNode` | Experimental |
| export | `Navigation` | Experimental |
| export | `NavigationContext` | Experimental |
| export | `ResolvedNavigation` | Experimental |
| export | `ResolvedNode` | Experimental |
| export | `get_navigation` | Experimental |
| export | `register_navigation` | Experimental |
| export | `resolve_navigation` | Experimental |
| setting | `CRUD_VIEWS_NAVIGATION_DIAGNOSTICS` | Experimental |
| setting | `CRUD_VIEWS_NAVS` | Experimental |
| check | `experimental_navigation.E001` | Experimental |
| check | `experimental_navigation.E002` | Experimental |
| check | `experimental_navigation.E003` | Experimental |
| check | `experimental_navigation.E004` | Experimental |
| check | `experimental_navigation.E005` | Experimental |
| field | `CrudViewNavigationMixin.cv_navigations` | Experimental |
| field | `NavNode.children` | Experimental |
| field | `NavNode.icon` | Experimental |
| field | `NavNode.id` | Experimental |
| field | `NavNode.key` | Experimental |
| field | `NavNode.known_ancestors` | Experimental |
| field | `NavNode.label` | Experimental |
| field | `NavNode.metadata_hook` | Experimental |
| field | `NavNode.node_attrs` | Experimental |
| field | `NavNode.obj` | Experimental |
| field | `NavNode.permission` | Experimental |
| field | `NavNode.url` | Experimental |
| field | `NavNode.url_args` | Experimental |
| field | `NavNode.url_kwargs` | Experimental |
| field | `NavNode.url_name` | Experimental |
| field | `NavNode.viewset` | Experimental |
| field | `Navigation.hide_denied_branches` | Experimental |
| field | `Navigation.items` | Experimental |
| field | `Navigation.label` | Experimental |
| field | `Navigation.node_content_template` | Experimental |
| field | `Navigation.template` | Experimental |
| field | `Navigation.viewset` | Experimental |
| field | `NavigationContext.known_ancestors` | Experimental |
| field | `NavigationContext.request` | Experimental |
| field | `NavigationContext.root` | Experimental |
| field | `NavigationContext.view` | Experimental |
| field | `ResolvedNavigation.diagnostics` | Experimental |
| field | `ResolvedNavigation.label` | Experimental |
| field | `ResolvedNavigation.name` | Experimental |
| field | `ResolvedNavigation.node_content_template` | Experimental |
| field | `ResolvedNavigation.nodes` | Experimental |
| field | `ResolvedNavigation.template` | Experimental |
| field | `ResolvedNode.active` | Experimental |
| field | `ResolvedNode.active_ancestor` | Experimental |
| field | `ResolvedNode.children` | Experimental |
| field | `ResolvedNode.current_page` | Experimental |
| field | `ResolvedNode.icon` | Experimental |
| field | `ResolvedNode.id` | Experimental |
| field | `ResolvedNode.label` | Experimental |
| field | `ResolvedNode.metadata` | Experimental |
| field | `ResolvedNode.url` | Experimental |
| method | `CrudViewNavigationMixin.checks` | Experimental |
| method | `CrudViewNavigationMixin.cv_get_navigation_context` | Experimental |
| method | `CrudViewNavigationMixin.cv_resolve_navigation` | Experimental |
| method | `CrudViewNavigationMixin.get_context_data` | Experimental |
| method | `Navigation.resolve` | Experimental |
| method | `ResolvedNavigation.render` | Experimental |
| method | `ResolvedNavigation.to_data` | Experimental |
| parameter | `CrudViewNavigationMixin.cv_get_navigation_context.name` | Experimental |
| parameter | `CrudViewNavigationMixin.cv_resolve_navigation.name` | Experimental |
| parameter | `Navigation.resolve.context` | Experimental |
| parameter | `Navigation.resolve.name` | Experimental |
| parameter | `ResolvedNavigation.render.context` | Experimental |
| parameter | `ResolvedNavigation.render.instance_id` | Experimental |
| parameter | `ResolvedNavigation.render.template` | Experimental |
| parameter | `get_navigation.name` | Experimental |
| parameter | `register_navigation.name` | Experimental |
| parameter | `register_navigation.navigation` | Experimental |
| parameter | `resolve_navigation.context` | Experimental |
| parameter | `resolve_navigation.name` | Experimental |
| tag | `render_navigation` | Experimental |
| tag | `resolve_navigation` | Experimental |
| tag-parameter | `render_navigation.instance_id` | Experimental |
| tag-parameter | `render_navigation.result` | Experimental |
| tag-parameter | `render_navigation.template` | Experimental |
| tag-parameter | `resolve_navigation.name` | Experimental |
| tag-parameter | `resolve_navigation.root` | Experimental |
| tag-parameter | `resolve_navigation.view` | Experimental |
| tag-library | `src/crud_views_experimental/templatetags/crud_views_experimental_navigation.py` | Experimental |
| display-field | `active` | Experimental |
| display-field | `active_ancestor` | Experimental |
| display-field | `children` | Experimental |
| display-field | `collapse` | Experimental |
| display-field | `collapse_label` | Experimental |
| display-field | `current_page` | Experimental |
| display-field | `depth` | Experimental |
| display-field | `expand` | Experimental |
| display-field | `expand_label` | Experimental |
| display-field | `heading` | Experimental |
| display-field | `icon` | Experimental |
| display-field | `id` | Experimental |
| display-field | `initial_open` | Experimental |
| display-field | `label` | Experimental |
| display-field | `metadata` | Experimental |
| display-field | `panel_id` | Experimental |
| display-field | `toggle_labels` | Experimental |
| display-field | `url` | Experimental |
| context | `cv_navigations` | Experimental |
| context | `depth` | Experimental |
| context | `initial_open` | Experimental |
| context | `navigation` | Experimental |
| context | `node` | Experimental |
| context | `node_content_template` | Experimental |
| context | `nodes` | Experimental |
| context | `panel_id` | Experimental |
| context | `render_id` | Experimental |
| context | `request` | Experimental |
| diagnostic-field | `databases` | Experimental |
| diagnostic-field | `name` | Experimental |
| diagnostic-field | `operation` | Experimental |
| diagnostic-field | `original_build_queries` | Experimental |
| diagnostic-field | `queries` | Experimental |
| class-key | `experimental-navigation-top:dropdown` | Experimental |
| class-key | `experimental-navigation-top:group` | Experimental |
| class-key | `experimental-navigation-top:item` | Experimental |
| class-key | `experimental-navigation-top:link` | Experimental |
| class-key | `experimental-navigation-top:dropdown-link` | Experimental |
| class-key | `experimental-navigation-top:link-active` | Experimental |
| class-key | `experimental-navigation-top:link-section` | Experimental |
| class-key | `experimental-navigation-top:list` | Experimental |
| class-key | `experimental-navigation-top:toggle` | Experimental |
| class-key | `experimental-navigation-top:wrapper` | Experimental |
| class-key | `experimental-navigation-tree:group` | Experimental |
| class-key | `experimental-navigation-tree:item` | Experimental |
| class-key | `experimental-navigation-tree:link` | Experimental |
| class-key | `experimental-navigation-tree:link-active` | Experimental |
| class-key | `experimental-navigation-tree:link-section` | Experimental |
| class-key | `experimental-navigation-tree:list` | Experimental |
| class-key | `experimental-navigation-tree:toggle` | Experimental |
| class-key | `experimental-navigation-tree:wrapper` | Experimental |
| dom | `data-cv-experimental-initial-open` | Experimental |
| dom | `data-cv-experimental-navigation` | Experimental |
| dom | `data-cv-experimental-node` | Experimental |
| dom | `data-cv-experimental-panel` | Experimental |
| dom | `data-cv-experimental-toggle` | Experimental |
| javascript | `cv.experimentalNavigation.init` | Experimental |

<!-- navigation-inventory:end -->

### Diagnostics, browser and stable boundaries

The developer depth warning is a `RuntimeWarning` when the stock navbar projects more
than one dropdown level into headings and links. The retained/exported tree keeps its depth.
The logger identifier remains exactly `crud_views.experimental.navigation`, at INFO; it is
not a Python import namespace. Its JSON records contain `name`, `operation`, `queries`,
and per-alias `databases` counts. Operations
are `build`, `render`, and `export`; only the latest record per operation is retained in
`ResolvedNavigation.diagnostics`. Render comments additionally carry
`original_build_queries` (null when unmeasured). No SQL or parameters are logged.
Absent/None diagnostics select log with DEBUG and off otherwise; explicit modes are off,
log, comment, both. Checks E001–E005 cover declaration/registry, target, owner, template,
and diagnostics configuration respectively, without evaluating providers.

The initializer is `cv.experimentalNavigation.init(root=document)`. Its five DOM markers
are listed individually above. Assets are opt-in. The complete tree is already rendered;
disclosure changes visibility and makes no requests. The existing `cv.adapters.collapse`
contract, shared assets, configured JavaScript namespace, data-prefix machinery and class
registry stay stable. These 18 class slots use that existing registry and its normal
unknown-key checks and default → theme → project precedence; no new registry exists.
Stable NavBar, breadcrumbs, link checker, request authorization and non-opt-in output are
not reclassified by this experiment.

### Example-only surfaces

The five example models are `PageDefinition`, `QuestionDefinition`,
`QuestionnaireAnswer`, `PageAnswer` and `QuestionAnswer`; their migration, forms,
seed, routes, views and files listed above belong to the demonstration, not the package API.
The questionnaire entry/list and nine owner/page/question detail/update/review routes use
ordinary scoped request gates. The provider owns ordering and source totals `answered`,
`total`, `completed` and `page_count`; these are application metadata, not library
fields. In particular `page_count` describes source pages before access filtering.
The owner NavBar has Detail, Preview, Workflow and History. Preview displays saved answers
grouped by page, marks blanks and filters child read access; it does not depend on completion
flags. Workflow and History are explicitly illustrative. PageAnswer and QuestionAnswer each
have a guarded, instance-specific Help sibling sharing one FAQ in modal and full-page modes.
Edit and Help remain current-object context actions. These view classes and body templates
are example-only; they add no stable package API or real workflow/history engine.
The demo's `export.js` consumes one retained result through `json_script` and textContent.
Its `navigation.css` and `base.html` wrapper scope heading/source-panel wrapping to the
demo, preserving the shared shell. Both are explicitly in the source-panel selection.

The integration in `examples/bootstrap5/project/navigation.py`, `features.py`,
`templatetags/example_tags.py`, `templates/project/nav.html`,
`templates/project/base.html`, `settings.py`, `urls.py` and `seeding.py` is likewise
example-only: the feature catalogue supplies named `main`, the shell resolves it explicitly,
five developer view permissions are enrolled, and a dedicated INFO console handler makes
diagnostics observable without changing library logging policy. The app's
`crud_views_experimental/locale/de/LC_MESSAGES` PO/MO pair owns library navigation labels;
`examples/bootstrap5/locale/de/LC_MESSAGES` owns the catalogue, section and Help translations.
Translation tests restore the caller's language. These catalogue additions do not create a new locale API.

## Deprecation policy (post-1.0)

- Stable public-API breaking changes happen only in **major** releases.
- A stable name slated for removal is deprecated first: it keeps working and emits a
  `DeprecationWarning` for the remainder of the current major cycle, and is removed no
  earlier than the next major release.
- Every deprecation and removal is recorded in the CHANGELOG with a migration hint.
