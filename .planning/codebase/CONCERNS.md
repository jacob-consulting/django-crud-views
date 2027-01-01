---
last_mapped_commit: f5fdd1db925cd6eabf6e3cb49dc181a6777d9705
last_mapped_at: 2027-01-01
---
<!-- refreshed: 2027-01-01 -->
# Codebase Concerns

**Analysis Date:** 2027-01-01

The distribution declares `1.0.0rc1` in `pyproject.toml`. Review the Unreleased entries in `CHANGELOG.md` and the corresponding migration guidance in `docs/migrating-1.0.md` when assessing application impact.

## Tech Debt

### Shared view and registration contracts

- Issue and impact. Class registration, dispatch, context assembly, queryset scope and authorization share hooks in `src/crud_views/lib/view/base.py` and `src/crud_views/lib/viewset/__init__.py`. Small changes to shared hooks can affect core views, extensions and application subclasses through method resolution order.
- Fix approach. Follow the maintainability rule in `AGENTS.md`. Trace the concrete call path and prefer a bounded change with coverage for the affected entry point. Account for extra queries and state on existing paths.

### Placeholder management command

- Issue and impact. `src/crud_views/management/commands/crud_views_show.py` advertises a report and has an empty handler. The implemented diagnostics are `src/crud_views/management/commands/cv_manage_view.py` and `src/crud_views/management/commands/cv_access.py`.
- Fix approach. Use the implemented commands for diagnostics. Review the placeholder's command-name compatibility before removing it or implementing a distinct report.

### Configuration validation and lifetimes

- Issue and impact. Public configuration assumptions such as required workflow state choices and the polymorphic model type use assertions in `src/crud_views_workflow/lib/mixins.py` and `src/crud_views_polymorphic/lib/utils.py`. Optimized Python strips them, so invalid configuration can fail later with a less specific error.
- Fix approach. When touching these configuration paths, use an explicit validation error or system check for invalid caller input.
- Integration caveat. Core settings use an import-time singleton in `src/crud_views/lib/settings.py`. Theme prefix and placement registries in `src/crud_views/lib/data_prefix.py` and `src/crud_views/lib/js_config.py` are process-wide. Experimental settings are read during operations in `src/crud_views_experimental/navigation/_integration.py` and `src/crud_views_experimental/navigation/_diagnostics.py`. Register themes at startup and preserve the test isolation pattern in `tests/test1/conftest.py`.

### Visibility validation boundaries

- Issue and impact. `src/crud_views/lib/settings.py` reports `crud_views.E104` for invalid settings and `src/crud_views/lib/view/base.py` reports `viewset.E207` for invalid view attributes. The constructor validator in `src/crud_views/lib/viewset/__init__.py` skips subclass field defaults. A bad default or getter override can go unnoticed until a control is refused or code queries a mode directly.
- Fix approach. Test refused controls with the project's defaults and overrides. For an invalid value, `src/crud_views/lib/view/visibility.py` raises `ImproperlyConfigured` in strict mode. With strict mode off it falls back to `hide` and logs a warning on each lookup, potentially once per row. See `docs/reference/inaccessible_actions.md` and `tests/test1/test_inaccessible_actions_config.py`.

### Documentation job duration

- Issue and impact. `.github/workflows/docs.yml` has no explicit job timeout. A stalled installation or build can run until the platform default.
- Fix approach. Bound the job duration during CI maintenance and retain the navigation check and strict MkDocs build in `.github/workflows/docs.yml`.

## Known Bugs

### Boolean detail values lack a text alternative

- Symptoms and trigger. With the stock icon renderer, true and false render as decorative icons with `aria-hidden="true"` and no value text. The null branch renders a dash. See `src/crud_views_object_detail/templates/crud_views_object_detail/types/default/boolean.html` and `src/crud_views/lib/icons.py`.
- Workaround. Override the boolean type template with translated visible or visually hidden values. Exercise true, false and null when changing the stock template alongside the layout semantics in `tests/test1/od/test_layout_a11y.py`.

### Disabled icon-only buttons lose hover help

- Symptoms and trigger. Bootstrap applies `pointer-events: none` to disabled buttons. An icon-only action retains its title and tooltip data but hovering the button shows neither. See `docs/reference/inaccessible_actions.md`.
- Workaround. Use a focusable wrapper in a theme override for the affected button and preserve its disabled behavior. Check the rendered actions against `tests/test1/test_inaccessible_actions_context.py`.

### Shared modal title lacks a dialog association

- Symptoms and trigger. The stock shell has no accessible name attached to its injected visible title. The heading renderer in `src/crud_views/templatetags/crud_views.py` emits a class without an ID. See `src/crud_views/templates/crud_views/modal/shell.html`, `src/crud_views/templates/crud_views/modal/content.html` and `src/crud_views/static/crud_views/js/modal.js`.
- Workaround. Associate the dynamic title with the dialog in a paired template override. Keep the association valid after content replacement and preserve the focus and dismiss behavior exercised by `tests/js/modal.test.js`.

## Security Considerations

### Link eligibility and destination authorization

- Risk. Treating a visible link as permission to read or mutate a row can drop request-time checks or parent scoping. The link helper uses the supplied ancestry. The destination checks unresolved ancestors. See `src/crud_views/lib/link_access.py` and `docs/reference/link_access.md`.
- A per-parent link rule can hide a collection while its direct URL remains reachable. Enforce the project rule in `cv_check_request()` after ancestor admission. Plain views check overridden `cv_action_enabled()` after the project hook on supported action methods. A false result gives 403 on those views and queryset-only Guardian lists. The project hook also runs for OPTIONS and unsupported methods when reached. See `src/crud_views/lib/view/base.py` and `docs/reference/permissions_and_access.md`.
- Current mitigation. Stock table links check access by default in `src/crud_views/lib/table/columns.py`. The detail variants use the row as the target object and preserve its readable value on refusal. Child collections use the row as immediate parent and render an empty cell or disabled label according to the target policy. The helpers use guard-resolved ancestry without loading parents in the renderer. The destination still enforces admission and scoped lookup in `src/crud_views/lib/view/base.py` and `src/crud_views_guardian/lib/mixins.py`.
- Recommendations. Keep direct-request checks in place when changing rendered controls. Independent `linkify` callbacks and application-added URLs need their own eligibility logic. Use the documentation for direct composition and opt-out behavior in `docs/reference/list_view.md` and `docs/reference/link_access.md`.

### Disclosure through disabled controls

- Risk. A disabled control reveals the action and its refusal reason through `data-cv-disabled`. The stock templates omit the URL and activation hooks. See `docs/reference/inaccessible_actions.md` and `src/crud_views/templates/crud_views/columns/child_disabled.html`.
- Recommendations. Where action names are sensitive, set the target's `cv_inaccessible_actions` to `{"permission": "hide", "state": "disable"}`. Permission takes precedence over state in `src/crud_views/lib/view/visibility.py` and `src/crud_views/lib/link_access.py`. Preserve destination checks and the readable detail value on refusal in `src/crud_views/lib/table/columns.py`.

### Source scoping for Resources and experimental navigation

- Risk. Application sources can omit the URL parent or expose unauthorized records or aggregates in node labels. Destination filtering cannot redact provider-supplied values. See `src/crud_views/lib/resource.py` and `src/crud_views_experimental/navigation/_resolver.py`.
- Current mitigation. The Resource loader receives the URL kwargs. Experimental navigation checks registered CRUD destinations and validates literal URLs. The provider owns authorization for ordinary destinations and source selection. See `docs/reference/resources.md` and `docs/experimental/navigation.md`.
- Recommendations. Scope Resource reads to the URL parent and authorize navigation data before building nodes. Re-resolve navigation when permissions need to be current. Design compensation for external Resource writes where required. The Resource mixin defaults to `cv_atomic=False` in `src/crud_views/lib/resource.py`.

### Guardian child creation

- Risk. Choosing the create view variant changes the grants required for a nested form. `GuardianCreateViewPermissionRequired` bypasses the child model's add permission. The default ancestor policy requires change on the immediate parent, and the create state hook receives that parent. An unprotected parent or disabled cascade can remove the parent permission requirement. See `src/crud_views_guardian/lib/mixins.py`, `src/crud_views/lib/ancestors.py` and `docs/reference/guardian.md`.
- Recommendations. Use core `CreateViewPermissionRequired` when the child model's add permission is also required. Exercise the button and direct request together with `tests/test1/test_ancestor_guardian.py` and `tests/test1/test_action_enabled.py`.

### Guardian grant lifetime

- Risk and mitigation. The Guardian checker is attached to the supplied Python user in `src/crud_views_guardian/lib/permissions.py`. Grants and denials are reused for that object's lifetime. Destination checks and state hooks still run independently.
- Recommendations. Obtain a fresh user instance when a long-lived caller needs to observe grant changes. `refresh_from_db()` retains the attached checker. Preserve explicit queryset filtering and keep the cache-lifetime assertions in `tests/test1/test_guardian_checker.py` aligned with `docs/reference/guardian.md`.

### Public deletion composition

- Risk and mitigation. The provisional helpers accept a target and database alias. The caller owns authorization, application-specific checks and the surrounding transaction. See `src/crud_views/lib/deletion.py` and `docs/reference/delete_view.md`.
- Recommendations. Authorize before inspection and execution and preserve scoped preview data. Keep native blockers distinct from callback failures, including the native exception cause covered in `tests/test1/test_delete_provenance.py`.

## Performance Bottlenecks

### Repeated permission and object lookups

- Problem and cause. A membership query in `cv_has_access_for_parent` can repeat for each control. On direct requests, the project check, state check and handler can each load the same row. The edit example in `docs/reference/permissions_and_access.md` can incur up to three document reads plus a membership query before counting ancestor checks or rendering.
- Improvement path. Measure rendering and direct requests separately. Reuse the resolved parent for nested collections. Keep scoped object lookups independent in `src/crud_views/lib/view/base.py` and preserve Guardian checks on each lookup in `src/crud_views_guardian/lib/mixins.py`.

### Cold grants and per-row table hooks

- Problem and cause. Checked columns run the reached destination and state hooks on each row. Guardian queryset filtering leaves the Python user's checker cold. Grants can be reused across columns and actions while state is evaluated again. See `src/crud_views/lib/table/columns.py` and `docs/reference/guardian.md`.
- Improvement path. Measure rendered cells with realistic pagination, permissions and project hooks. `tests/test1/test_table_link_access.py` separates discovery from rendering. Its two-row cold-Guardian case expects four grant reads across Books and detail in either order. Primed and repeat cases expect zero extra SQL under the fixture conditions. Those counts exclude list setup and project hooks.

### Deletion preview limits cap display size

- Problem and cause. `src/crud_views/lib/views/delete.py` builds the inspection through `src/crud_views/lib/deletion.py` before selecting preview nodes. Protection checks still run for hidden previews. Large graphs can consume database and memory resources even with a small display limit.
- Improvement path. Measure representative cascades before optimizing discovery. Preserve protection findings and completeness while retaining the display behavior in `tests/test1/test_delete_preview_limit.py`.

### Eager Resource lookups and navigation resolution

- Problem and cause. The default Resource detail lookup scans the collection returned by `cv_get_items` in `src/crud_views/lib/resource.py`. Explicit navigation builds a full recursive result in `src/crud_views_experimental/navigation/_resolver.py`, including project providers and per-node hooks.
- Improvement path. Override Resource lookup with a source-native key operation for costly collections. Batch and bound navigation sources and reuse the detached resolution for rendering and export within its intended lifetime. The lifecycle is documented in `docs/reference/resources.md` and `docs/experimental/navigation.md`.

## Fragile Areas

| Area | Constraint and safe modification | Coverage |
|---|---|---|
| Manual context buttons | In `src/crud_views/templatetags/crud_views.py`, `cv_context_has_permission` takes a registered view key and checks permission alone. The button, URL and form tags take button keys. A refused action can render a disabled button while its URL is `None` and its POST form is absent. Preserve these distinctions in custom layouts and handle `cv_disabled` in custom templates. See `docs/reference/context_buttons.md`. | `tests/test1/test_context_button_permission_filter.py`, `tests/test1/test_context_actions_post.py` and `tests/test1/test_inaccessible_actions_context.py`. |
| Project check discovery | Call `url_configuration_loaded()` in `src/crud_views/checks.py` before `ViewSet.registered()` in `src/crud_views/lib/viewset/__init__.py`. The tuple fixes membership while each ViewSet's views remain live. Traversal can succeed during an unfinished import. Checks requiring complete discovery should report failed traversal and stop as in `docs/reference/check_ids.md`. Guardian checks in `src/crud_views_guardian/checks.py` still inspect available registrations on failure. | `tests/test1/test_project_checks.py` and `tests/test1/test_viewset_registry.py`. |
| Request check ordering | Call `super()` in cooperative overrides in `src/crud_views/lib/view/base.py` and `src/crud_views_guardian/lib/mixins.py`. Core permission checks and nested Guardian parent checks can enforce state before the project hook. Guardian object views enforce permission and state in each `get_object()`. The synthetic GET in `src/crud_views/lib/access_trace_runner.py` skips shared dispatch state without native GET support. Exercise POST directly. | `tests/test1/test_check_request.py`, `tests/test1/test_access_trace_safety.py` and `tests/test1/test_permissions_and_access_docs.py`. |
| Target visibility | Use `cv_get_inaccessible_actions()` on the target in `src/crud_views/lib/view/base.py`. The view, ViewSet and setting supply the first declared value as a whole. Treat the returned dict as read-only. Buttons and checked child links use the shared lookup in `src/crud_views/lib/view/visibility.py` and `src/crud_views/lib/table/columns.py`. Overriding the query method `cv_get_inaccessible_action_mode()` affects callers of that method alone. | `tests/test1/test_inaccessible_actions_resolve.py`, `tests/test1/test_inaccessible_actions_context.py`, `tests/test1/test_inaccessible_actions_card.py`, `tests/test1/test_inaccessible_actions_list.py` and `tests/test1/test_table_link_access.py`. |
| Manage presentation and export | Preserve the fixed hide policy for Manage itself and the single source label for each mapping in `src/crud_views/lib/views/manage.py`. Static rows can show an invalid declaration without invoking a custom getter. The toolbar resolves its targets normally, so a refused Home button can raise in strict mode. Export supports plain dicts with plain string keys and values. Runtime accepts dict subclasses that export marks unsupported. See `docs/reference/manage.md` and `docs/reference/inaccessible_actions.md`. | `tests/test1/test_manage_provenance.py`, `tests/test1/test_manage_presentation.py` and `tests/test1/test_manage_export.py`. |
| Table subclass and template integrations | Checked columns expect a request-bound `table.view`. Inherited detail URL decorators must preserve a refused `None`. Child refusal skips the custom allowed template and may substitute the disabled template. Preserve cell-local context and restore the django-tables2 bound cell on exceptional exits. Use the per-column `check_access=False` compatibility option where appropriate. See `src/crud_views/lib/table/columns.py`, `src/crud_views/templates/crud_views/columns/child_disabled.html` and `docs/migrating-1.0.md`. | `tests/test1/test_table_link_access.py` covers checked and opt-out links, requestless compatibility, custom templates, cell binding, nested links, reversal errors and propagation of exceptions from reached hooks. Check custom exports against `docs/reference/list_view.md`. |
| Registration and ancestor composition | Maintain exact target registration, own object versus parent identity, and gate ordering. Keep Cancel's distinct rules. See `src/crud_views/lib/view/base.py`, `src/crud_views/lib/ancestors.py`, `src/crud_views/lib/ancestor_db.py` and `src/crud_views_guardian/lib/mixins.py`. | `tests/test1/test_authorization_matrix.py`, `tests/test1/test_public_link_access.py` and `tests/test1/test_link_cancel.py`. |
| Model manager scope | Ordinary ViewSet and implicit Guardian queries start from `_default_manager`. A filtered `objects` manager can hide rows that the default manager exposes at list and detail URLs. Audit this Unreleased change against `docs/migrating-1.0.md`. Preserve explicit Guardian querysets, nested filters and ordering, and Django base-manager semantics for related deletion. See `src/crud_views/lib/viewset/__init__.py`, `src/crud_views_guardian/lib/viewset.py` and `src/crud_views/lib/deletion.py`. | `tests/test1/test_default_managers.py`. |
| Workflow save conflict recovery | Convert the django-fsm conflict at the engine save boundary. Preserve rollback before scoped reload, bound form data where another transition can be offered, and distinct page/modal terminal responses. Transition methods and signals can run before save, so defer transactional side effects per `docs/reference/workflow_view.md`. See `src/crud_views_workflow/lib/execution.py` and `src/crud_views_workflow/lib/forms.py`. | `tests/test1/test_workflow_concurrency.py` covers conflict provenance, rollback and recovery. |
| Formset and conditional lifecycle | Keep management indexes, activation, nested save order and feedback aligned across `src/crud_views/lib/formsets/formsets.py`, `src/crud_views/lib/conditional/queryset.py`, `src/crud_views/static/crud_views/js/formset.js` and `src/crud_views/static/crud_views/js/toggle.js`. Check GET, invalid POST, deletion and fragment replacement together. | `tests/test1/test_formsets.py`, `tests/test1/test_formsets_save_order.py` and `tests/js/formset.test.js`. |
| Bulk eligibility and writes | Keep source admission, review and write-time re-resolution distinct. Preserve native submit controls when copying `src/crud_views/templates/crud_views/snippets/bulk_toolbar.html`. See `src/crud_views/lib/bulk/__init__.py` and `docs/reference/bulk_actions.md`. | `tests/test1/test_bulk_execution.py`, `tests/test1/test_bulk_flow.py` and `tests/js/bulk.test.js`. |
| Theme and diagnostics contracts | Copied markup depends on config and adapter events in `src/crud_views/lib/js_config.py` and `src/crud_views/static/crud_views/js/adapters.js`. Trace simulation uses synthetic GETs and handler stubs in `src/crud_views/lib/access_trace_runner.py`. Keep adapter contracts and trace schema changes aligned with `docs/reference/theme.md` and `docs/reference/manage.md`. | `tests/js/adapters.test.js`, `tests/test1/test_access_trace_contract.py` and `tests/test1/test_access_trace_grid.py`. |
| Bounded static checks | The layout warning inspects compiled blocks and literal parent inheritance in `src/crud_views/lib/settings.py`. Preserve engine selection, origin history and the missing-initial-layout error. Dynamic parents and non-Django backends are inconclusive. The API and check-ID parsers in `tests/test1/test_stability_doc.py` and `tests/test1/test_check_ids.py` require explicit support for new declaration forms. Preserve rejection of unresolved forms. | `tests/test1/test_extends_override.py`, `tests/test1/test_base_template_docs.py` and `tests/docs_navigation.py`. |

### Reserved system check identifiers

- `docs/reference/check_ids.md` reserves `crud_views.E332` for vendored datetimepicker assets without `VENDOR_DIR` and `crud_views.E333` for an invalid `SOURCE`. Both belong to `crud_views_widget_datetimepicker`.
- Keep new core checks outside these reservations. `tests/test1/test_check_ids.py` rejects core emissions and documentation claims and pins the reserved rows. `CHANGELOG.md` records the reservation under Unreleased. Update the parser fixtures when changing the table syntax.

## Scaling Limits

### Bulk writes

- Current capacity. `cv_bulk_max` defaults to 100 and bounds submitted selection before resolution in `src/crud_views/lib/bulk/__init__.py`.
- Limit and scaling path. The supported scope is default-database ORM with one scalar primary key. Applications own row locking. Tune selection limits against request and write costs. Use the application locking recipe in `docs/reference/bulk_actions.md` where backend and queryset semantics support it.

### Experimental navigation trees

- Current capacity. `src/crud_views_experimental/navigation/_resolver.py` builds a finite synchronous result and validates cycles and duplicate identities. Python recursion and available memory bound the tree.
- Limit and scaling path. Bound selection and use fresh iterables. Async providers, deferred children and automatic caching are outside the contract in `docs/experimental/navigation.md`.

## Dependencies at Risk

- **Django collector internals.** `src/crud_views/lib/deletion.py` uses a dedicated inspector for previews and subclasses Django's internal collector for execution. Changes to restriction closure, related batches or callback ordering can change preview or execution semantics. Retain the installed-distribution matrix in `noxfile.py` and provenance and alias tests in `tests/test1/test_delete_provenance.py` and `tests/test1/test_delete_databases.py`.
- **django-tables2 cell rendering.** `src/crud_views/lib/table/columns.py` temporarily binds the column and cell context during checked template rendering. Preserve binding and restoration and exercise custom templates on both the declared floor and regular matrix when updating django-tables2. See `pyproject.toml`, `noxfile.py` and `tests/test1/test_table_link_access.py`.
- **Compatibility baseline.** The exact dependency floors use the Python 3.12/Django 4.2.8 baseline. The regular matrix exercises multiple Python/Django combinations. Retain the blocking floor workflow and installed-distribution checks in `.github/workflows/tests.yml` and `noxfile.py`. Bootstrap 5.3.3 is the frontend reference described in `docs/development/stability.md`. Other frontend providers depend on their adapters and the advisory checks in `.github/workflows/downstream.yml`.

## Missing Critical Features

No critical feature gap surfaced in the source inspection. The implemented release contracts are indexed in `docs/development/stability.md` and exercised through `noxfile.py`, `.github/workflows/tests.yml` and `.github/workflows/js.yml`.

## Test Coverage Gaps

- **Accessible names.** Prioritize checks for true and false detail values and the dialog name after fragment replacement. `tests/test1/od/test_layout_a11y.py` covers layout semantics and `tests/js/modal.test.js` exercises focus and dismissal. The affected templates are `src/crud_views_object_detail/templates/crud_views_object_detail/types/default/boolean.html` and `src/crud_views/templates/crud_views/modal/shell.html`.
- **Database-specific concurrency.** Both test aliases in `tests/test1/conftest.py` use SQLite. `tests/test1/test_workflow_concurrency.py` exercises stale state and controlled interleaving. Production isolation and row locking need backend-specific evidence when changing either guarantee. The opt-in workflow comparison checks stored FSM state and can miss intervening same-state writes or a return to the original state. See `docs/reference/workflow_view.md` and `docs/reference/bulk_actions.md`.
- **Browser and downstream behavior.** The example crawler follows links and observes runtime errors on visited pages. Edits and delayed interactions need targeted tests. Downstream theme jobs are advisory and native focus and event behavior depends on the provider. See `scripts/crawl_example.py`, `tests/test1/test_crawl_example.py`, `tests/js/adapters.test.js` and `.github/workflows/downstream.yml`.
- **Custom table integrations.** The core suite exercises stock template binding, custom templates and representative Guardian grant behavior. Application-defined callbacks, provider hooks and export formatting need application coverage when their contracts change. Use `tests/test1/test_table_link_access.py` and the export and callback notes in `docs/reference/list_view.md` as starting points.

---

*Concerns audit: 2027-01-01*
