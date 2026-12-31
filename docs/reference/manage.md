# Manage diagnostics

The manage page is a read-only developer view of permissions and configuration. It requires an active,
authenticated member of `CRUD_VIEWS_MANAGE_GROUP`, including staff and superusers, and an enabled manage mode.
Nested pages also enforce their ancestors before reading diagnostic auth/grant data. See
[manage access and group setup](settings.md#manage-diagnostics). The optional [Access check](#access-check)
card adds diagnostics without changing those hosting-page access rules.

Permissions and Views occupy the main column; supporting cards stack beneath them on narrow screens.
Each card's **?** link opens its section here in a new tab. Links are keyboard focusable, have a descriptive
accessible name, and use `target="_blank" rel="noopener"`. Requirement badges are not links: use the Views
help link and its footer key. Native disclosure summaries remain a single keyboard/click target.

## Resource manage pages

Model and Resource ViewSets automatically register the same `ManageView`, using the existing
`manage_view_class` selection and manage settings. Standalone routes have the usual `prefix/manage/` shape;
nested Resource routes include the model ancestors' coordinates before that prefix. The registered URL name
is available from `viewset.get_router_name("manage")`. Both kinds still register the route in
`manage_views_enabled="no"` mode; that mode denies admission and suppresses automatic manage actions.
Staff and superusers still need developer-group membership. Nested Resource pages enforce the existing
[ancestor authorization](nested.md#ancestor-authorization) and default-database restrictions, including
[Guardian model ancestors](guardian.md#guardianmanageview). Resources remain leaves, without Guardian item grants.

Opening the built-in page does not call `cv_get_item()` or `cv_get_items()` for identity, permissions,
configuration, checks, hierarchy or route descriptions. Parent-model and auth-table reads are legitimate.
This is a built-in boundary, not a sandbox: custom checks, builders, templates or manage overrides can run
project code and perform external I/O. Keep inherited developer and ancestor gates when customizing.

The ViewSet card labels the backing class **Resource** and shows effective names, ordering and PK provenance
as **Resource metadata** when inherited. Resource-only facts are `app_label`, `pk_field` and `pk_type`.
Metadata `app_label` is distinct from ViewSet `app`, the URL namespace; `pk_field`/`pk_type` describe the
Resource while `pk`/`pk_name` describe URL configuration. Presentation's existing Other section shows
`resource_permissions`, preserving omitted versus explicit `None`, empty and populated declarations.

Permission columns come only from `resource_permissions`; no model ContentType or default permission set is
invented for a Resource. **resource** means an explicitly mapped Django permission, with no per-item grants.
It appears for effective actor permissions and direct group/user holders, including overflow rows. The existing
visibility policy still applies. The theme key is `manage:badge-resource`, default `badge bg-info text-dark`;
[standard class overrides](buttons.md#the-class-table), including an empty override, retain the visible label.
An omitted/`None`/empty mapping has zero columns and says **No Resource permissions declared**. Developer-group
access, ancestor checks and custom view restrictions apply separately; an empty map does not imply public access.

The opt-in Access check uses the same existing URL identifiers as `cv_access`; no Resource identifier scheme
is added. Submitted list/object checks can execute the real loaders with the selected actor after ancestor
checks. Supply the URL PK for object rows, or the path field for extra route arguments. Path-like identifiers
retain their existing routing/decoding rules. The hosting developer's request and session remain unchanged;
only a valid this-ViewSet selection changes the matrix actor. Path mode retains the hosting actor's matrix.
For the same URL, selected actor and data state, UI and CLI share the complete trace: outcome, deciding step,
ordered observations, counts, errors and limitations, including checks of Resource manage URLs themselves.
The `resource` badge is presentation, not a new trace `provider`: providers still identify the actual gate
(for example `core`, `guardian` or `none`). Version-1 JSON keys and command exit/stream contracts below remain
unchanged. Explicit tracing may read external data; rollback cannot undo external reads or project side effects.
See [diagnostic limits](#diagnostic-limits) and [Resource limitations](resources.md#limitations).

## System checks

Checks run for this ViewSet on page load. With no messages, the side strip says
“no issues · n system checks for this ViewSet”. Messages appear above Permissions with severity, check ID,
message and any hint. The scope includes `viewset.checks()` and the separately registered ancestor,
conditional and icon checks; Guardian adds its composition check. IDs in `SILENCED_SYSTEM_CHECKS` are omitted.
The count measures only the materialized `viewset.checks()` entries, not the additional collectors.
Project-wide settings, assets and class-registry checks are outside this card: it does not replace `manage.py check`.

## Permissions

Each column is a key from `viewset.permissions`, with its Django codename below it. Custom permissions are
included. A **model** cell means a model-level permission; **n objects** means Guardian object access/grants.
A dash means neither is shown. These two badges can coexist.

- **Access for: username (you)** is the signed-in actor's effective result. Model permission uses `user.has_perm()`,
  including groups and active-superuser status. Guardian counts use the strict helper, including group grants.
- **Groups** and **Users** describe direct holders, identified by primary key. A user's inherited group rights
  belong in the group's row, not another direct-user row. Every group shows its member count.
- Users appear only with `CRUD_VIEWS_MANAGE_SHOW_USERS=True` (default `False`). The first 20 rows are visible;
  remaining rows fold into a native **+ n more** disclosure. Hidden users' names are not embedded in hidden markup.
- The active-superuser count is always shown. Their names appear only when SHOW_USERS is on. Inactive superusers
  do not count. This explains why a permission without direct holders can still be effective for an actor.

Empty states say “No permissions configured.”, “No groups hold these permissions directly.” or
“No users hold these permissions directly.” as applicable. For Guardian, counts follow the configured generic
or direct-foreign-key user/group permission models. The actor's count is effective access; holder counts are
direct grants, not a claim that all holder accounts can currently log in.

Strict means **no global model-permission fallback**, not “ignore superusers”: Guardian's active-superuser
all-object shortcut remains. A strict object count can therefore cover every object for an active superuser.
See [Guardian helper policy](guardian.md#guardianmanageview). This is not a per-view access result for an
arbitrary object. Use [Access check](#access-check) or [cv_access](#cv_access) for a concrete URL's result.
Neither changes the signed-in user or creates an impersonation session.

## Views

Each registered view has a closed native disclosure at `#cv-view-<key>`. The summary shows its key, relative route,
real dotted class path and requirement badges. Permission badges name a permission key; group badges name the
required group; neutral badges say “no permission required” or “custom”. Parent badges describe the nearest
applicable ancestor requirement. Tooltips carry full permission/group explanations, with textual and screen-reader
labels so color is not the only meaning. Guardian adds **strict**, **global fallback** or **not applicable**.

Expanded rows are grouped into Navigation, Templates, Icons, Guardian where applicable, then Other. Other
includes remaining `cv_*` data attributes, excludes methods/descriptors and `cv_viewset`, and marks unknown names.
Keys omit `cv_`; classes retain dotted paths and other values use shortened, escaped representations.
An annotated attribute without a value says “not declared”. Malformed requirement metadata is explicitly
reported rather than treated as proof of access; endpoint validation and authorization remain independent.

A value is **set** when a project class declares it in its own namespace, including inherited project
declarations. Classes in `crud_views*` packages count as library defaults, as in W280. Registration records
project declarations before adding the automatic manage action, so that addition is not misreported as a project
choice. Effective fallbacks have a separate source label, such as ViewSet or a setting. Settings copied into
library class attributes still count as defaults.

One **Show defaults** switch controls Views and Presentation. With JavaScript, default rows start hidden and
sections report **n defaults hidden**. Without JavaScript, every row remains visible after opening its native
disclosure. Defaults have muted values and stronger keys; the switch choice is not saved. The external
`manage.js`/`manage.css` assets need no inline scripts, inline event handlers or inline styles, preserving the
existing [CSP boundary](settings.md#content-security-policy-csp). Badges keep native `title` help without JS;
the existing tooltip adapter owns enhanced tooltips.

## Presentation

This closed disclosure describes ViewSet-wide presentation: context-button targets, templates/actions, label
modes and the effective manage class. Its summary counts set/default entries. It shares the Views default switch.
The header help link is a sibling of the summary; scoped `::details-content` styling exposes it while closed in
supporting browsers. Older browsers can reach it after expanding the card.

For theme colours, see [CSS tokens](theme.md#css-tokens): the canonical theme-root mapping
and nested colour-mode guidance also explain the stock help-button variable bridge and `manage:help` override.

Context-button rows show key, type, target and label without evaluating runtime access or calling dynamic labels.
Built-in context, parent, child, sibling and filter buttons use their declared target fields. Top-level parent
buttons say “top level, never shown”. Custom renderers fall back to type/template information. Child and sibling
targets are descriptions, not sample-object links. A view's `context_actions` selects which buttons appear;
view-specific `cv_context_buttons` is in that view's Other section. See [Context Buttons](context_buttons.md).

## ViewSet

Identity includes name, model dotted path, prefix, app, `pk`/`pk_name`, verbose names, ordering and the rendered
header icon plus its name. Effective values retain their source, such as model Meta or a setting.
A ViewSet field counts as set only if passed to its normal constructor; validator-inferred fields are defaults.
Constructor declaration provenance does not support Pydantic `model_construct`, which bypasses that record.

## Hierarchy

Parents show the full chain upwards. Their manage links use coordinates already present in the current URL;
no sample object is fetched. If required coordinates are unavailable, the route remains descriptive.
Children show the backing model or Resource class, actual manage URL name and relative pattern without links.
To open a child's manage page, open its list under a parent object and use the manage action. No child object
or parent coordinates are invented. See [Nested ViewSets](nested.md).

## URL names

Each row shows the registered URL name and readable route, **relative to where the ViewSet is included**.
A project `include()` prefix is not known to the ViewSet and is not invented here. The same generated routes
appear in view summaries and button target descriptions. Parameters such as `<pk>` describe coordinates;
they are not links or chosen database objects.

## Ancestor policy

The card at `#cv-ancestor-policy` has two parts: **As ancestor of nested requests** and **Requests to this ViewSet**.
Each row shows a setting and its effective value, with an inherited marker where nothing is declared. There is
no separate Declared column. Top-level request policy is not applicable. This is **configuration only, not an
access result**. Endpoint requirements and ancestor policy remain independent; see
[Ancestor authorization](nested.md#ancestor-authorization).

## Guardian

Guardian pages use the same cards and add a compact **get_objects_for_user (strict)** card. Its helper policy is
`{"policy": "strict", "accept_global_perms": False, "use_groups": True}`. It excludes global fallback and includes
group grants, while retaining Guardian's active-superuser all-object shortcut. Hierarchy and ancestor policy
carry parent/provider information; this card does not repeat it.

Each view's own fallback policy appears in its summary badge and expanded Guardian section alongside its mixins.
An object gate or queryset filter can be strict or accept global fallback. Plain/manage/create views that do
not consult the flag show not applicable. A nested Guardian create describes its parent requirement; detail,
update and delete retain their own object permission too. See [GuardianManageView](guardian.md#guardianmanageview).

## Templates and actions

Presentation shows effective `extends`, `inaccessible_actions`, and context/list/card action-inline lists.
An explicit empty `extends` still uses the runtime setting fallback; its row preserves the explicit empty
`declared_value` separately from that effective value/source. See [Base template](templates.md) and
[inaccessible actions](inaccessible_actions.md).
A mapping is shown as its dict, for example `{'permission': 'hide', 'state': 'disable'}`, with one source label
for the whole value, and the export carries it as a value when it is a plain dict with plain string keys and values.
The rows also show a declared value that the checks reject, while the toolbar of the page is resolved as on every
other page. In strict mode ([`CRUD_VIEWS_STRICT`](settings.md#basic-settings)) a request raises
`ImproperlyConfigured` when the user is refused on the target of a toolbar button (by default Home, which links to
the list view) and that target declares such a value. With strict mode off, that button is hidden and a warning is
logged. `viewset.E207` reports the value at startup when it is declared on the view attribute.

## Label modes

Presentation reports effective context, list and form label modes with their sources. It does not change how
buttons resolve their label mode. See [Label mode](action_menus.md#label-mode).

## Documentation base

Stock help links use `https://django-crud-views.readthedocs.io/en/stable/reference/manage/`.
Before a release, the new sections may not exist on `stable` yet. Projects hosting their own documentation can
override one class attribute using the existing `manage_view_class` option; no new Django setting is needed.

```python
# myapp/views.py
from crud_views.lib.views import ManageView


class ProjectManageView(ManageView):
    manage_docs_base_url = "https://docs.example.com/reference/manage/"


# Pass manage_view_class="myapp.views.ProjectManageView" to your ViewSet constructor.
```

For Guardian, subclass `crud_views_guardian.lib.views.GuardianManageView` instead. Existing global
`CRUD_VIEWS_MANAGE_VIEW_CLASS` / `CRUD_VIEWS_GUARDIAN_MANAGE_VIEW_CLASS` configuration also applies.
The dotted setting value `crud_views.lib.views.manage.ManageView` remains valid for `CRUD_VIEWS_MANAGE_VIEW_CLASS`.
The default remains `None`. Working deep submodule paths receive no general stability promise.

The one context value `manage_docs_base_url` supplies every card/section link. Preserve the eleven unconditional
help anchors above in your hosted page, plus `access-check` when the opt-in card is enabled. See
[the public template and builder inventory](theme.md#structured-manage-contracts).

## cv_manage_view

`cv_manage_view` inspects registered configuration through the configured manage class without opening a page.
Start with the catalogue, choose a registered ViewSet name, then optionally a registered view key. For a project
registering `author` and its `list` view, these are executable examples:

```bash
python manage.py cv_manage_view --list
python manage.py cv_manage_view --list --as-json
python manage.py cv_manage_view author
python manage.py cv_manage_view author list --as-json
python manage.py cv_manage_view author --user alice --as-json
python manage.py cv_manage_view --schema
```

Use your project's names and existing user in place of `author`/`alice`. Models, dotted imports, URLs and Resource
identifiers are not selectors. There is no bulk full-report mode. No selector yields `invalid_arguments`, exit 2.
`--list` and `--schema` are mutually exclusive and reject positional selectors and `--user`. `--as-json` works
with `--list` and is redundant with `--schema`. Normal `--help` remains available.

The catalogue loads configured URLconf/includes, snapshots registered entries, sorts by name and retains registered
view order. Entries have `name`, `kind` (`model`, `guardian`, `resource`), dotted `backing_class`, nullable parent
name and `views`. An empty catalogue is valid. A Resource below Guardian remains `resource`. Catalogue and schema
do not run live permission/check collectors; schema needs neither registry discovery nor actor lookup after startup.

### Configuration report scope

Inspection contains `identity` and nine typed sections:

| Section | Contents |
|---|---|
| `facts` | Effective ViewSet facts, constructor defaults and provenance |
| `presentation` | Shared presentation groups, complete values and default counts |
| `views` | Registered classes, requirements, all collected defaults/configuration and Guardian policies |
| `routes` | Generated relative routes and names |
| `hierarchy` | Descriptive parent/child configuration and available routes |
| `ancestor_policy` | This ViewSet as an ancestor and its own ancestor requirements/providers |
| `permissions` | Direct holders, counts and optional effective actor diagnostics |
| `checks` | Page-equivalent scoped system checks, numeric levels and severity codes |
| `guardian` | Strict helper policy for Guardian; `not_applicable` otherwise |

Selecting a view filters only `views` and `routes`, whose scope becomes `selected_view`. All other facts,
permissions, checks and contextual policies remain ViewSet-wide, explicitly labelled in text. There is no Show
defaults filter: defaults and complete supported values are included. Hierarchy does not fetch parents or invent
coordinates to produce links. An unrelated view's scoped check can still affect a selected-view report.

### Actors and holder visibility

Without `--user`, `actor.state` is `not_selected` and `actor.row` is null: no anonymous actor is fabricated.
Live holder diagnostics still run. `--user` resolves username first, then primary key, and accepts inactive actors
for inspection. Unknown users fail before holder collection. Effective grants do not certify URL access,
especially for inactive accounts; use [cv_access](#cv_access) for that separate question.

Group/User holder rows show **direct** grants; the actor row includes effective grants through groups. Model grants
are global; Resource grants are explicitly mapped global Django permissions with no per-item grants. Guardian
object counts are separate and support configured generic and direct-FK permission models. Holder IDs retain
integer or string identity; UUID identities serialize as strings.

`CRUD_VIEWS_MANAGE_SHOW_USERS=False` produces `holder_visibility="hidden"`, `users=null` and
`superusers.names=null`, with counts visible. Hidden is not a measured empty set. When enabled, visibility is
`shown` and arrays contain **all** collected users, including the page's overflow after 20 rows; an empty array
means no collected holders. An explicitly selected actor's identity remains visible either way.
Active-superuser totals describe global grants; on Guardian their meaning is
`global_grants_not_strict_object_helper`. The strict helper excludes global fallback, includes groups and retains
Guardian's active-superuser all-object shortcut. Per-view `strict`, `global_fallback` or `not_applicable` describes
the view's own gate independently of that helper and ancestor policy.

### Versioned configuration contract

The machine contract is JSON version 1 and the [complete generated JSON Schema](cv_manage_view.schema.json).
`--schema` emits that serialization schema directly, without a report envelope. Internal Python model names/import
paths are not a public SDK. Consumers must tolerate additive fields; changes to types, meanings, removals or closed
enums require compatibility review and, for breaking changes, a new version. New closed-enum variants are not
automatically additive-compatible. Human labels/messages may be translated; machine keys, source/status/provider/
severity codes and policy values stay locale-independent.

| Envelope field | Meaning |
|---|---|
| `version` | Integer `1` |
| `kind` | `catalogue` or `inspection` |
| `status` | `complete`, `partial` or `failed` |
| `selection` | Nullable `viewset`, `view` and typed user selector `user` |
| `data` | Catalogue `entries`, inspection identity/sections, or null on failure |
| `errors` | Structured errors: `code`, nullable `section`, human `message`, nullable `exception_class`, `location` path |

Each section has `status`, `data` and `errors` (indices into envelope errors). Section statuses are `ok`, `error`
and `not_applicable`; the last two have null data. Only `error` has error references. Error codes are
`invalid_arguments`, `unknown_viewset`, `unknown_view`, `unknown_user`, `collection_failed` and
`output_validation_failed`. Errors contain no tracebacks/raw objects. Collection and conversion failures are
distinct. Valid sections survive independently; even identity alone can make inspection useful and `partial`.
`failed` has no usable data. Assembly failure falls back to a minimal validated failed envelope.

| Exit | Meaning |
|---|---|
| `0` | Complete report without unsilenced error/critical checks; successful schema output |
| `1` | Complete report with unsilenced error/critical checks (numeric level at least 40) |
| `2` | Input/runtime/incomplete report, whether `partial` or `failed` |

Incomplete takes precedence over check findings. Scoped checks respect `SILENCED_SYSTEM_CHECKS`; automatic global
checks do not preempt the report. Handled JSON failures produce one validated stdout result and no command-owned
progress. JSON/schema remain plain and parseable under `--force-color`; text follows Django automatic color,
`--force-color`/`--no-color` conventions and escapes terminal controls, retaining every validated leaf.
Startup/import failures, parser errors and conflicting color flags can happen before handling and are outside the
versioned envelope. Process termination is not converted into a report. Arbitrary startup/custom code can write
to streams too.

### Complete values and unsupported declarations

Configuration entries carry `key`, `value`, `source`, `is_default` and optional declaration/presentation metadata.
Value records distinguish `native` (including explicit null, false and empty values), `class_path` (dotted class),
`not_declared` (annotation-only) and `unsupported`. A failed section is **unavailable**, not empty/default.
`python_type` and `normalizations` preserve original types and nested paths when normalization occurs. Ordinary
tuples become arrays with tuple markers. Long strings/lists are not truncated. Source codes are `default`, `set`,
`inherited`, `viewset`, `global_setting`, `model_meta`, `resource_meta`, `fixed`, `not_declared` and `effective`,
with optional setting/declaring-class paths. Explicit declarations equal to defaults remain declarations;
supported fallback values retain provenance.

Only native JSON values, classes and bounded owned projections are serialized. Non-string mapping keys (never
coerced), sets, cycles, non-finite floats and arbitrary instances are unsupported. Only exact Django `gettext_lazy`/
`pgettext_lazy` wrappers with ordinary string arguments resolve; arbitrary lazy callables, proxy subclasses and
object arguments are unsupported. Serialization does not execute arbitrary `repr`, descriptors or callables or
traverse arbitrary object graphs.

The exact shipped `ParentViewSet` projects raw `name`, `attribute`, `pk_name`, `many_to_many_through_attribute`,
even for unresolved parent declarations. The exact shipped `ContextButton`, `ParentContextButton`,
`ChildContextButton`, `SiblingContextButton`, `FilterContextButton` project raw `key`, `key_target`,
`label_template`, `label_template_code`, `template`, `template_code`, `variant`, `label_mode`; child/sibling
variants add `child_name`/`child_key` or `sibling_name`/`sibling_key`. Full strings and nulls survive with original-type
markers without resolving targets or registry properties. Custom subclasses and descriptor fields remain unsupported.

Serialization does not sandbox validation: **existing built-in checks** for invalid checked attributes may format
diagnostic values. A raising formatter produces an explicit checks `collection_failed` error/exit 2 while surviving
metadata remains available. This is not limited to custom checks. See [builder participation](theme.md#configuration-export-customization)
for overrides and missing metadata.

### Configuration read and execution boundaries

The management environment authorizes use. Browser manage modes, developer-group membership and the selected
actor's permissions are not command admission gates. The command does not dispatch the web view or fabricate
privileges. Existing reached diagnostic database guards remain active, including no-actor collection; there is no
database-selection flag or bypass for cross-database auth/Guardian configurations.

Inspection may query live auth/permissions and Guardian counts. Built-in Resource inspection is static: no Resource
identifier, service connection, item/list loader, trace, handler or dynamic label is required or invoked. Configuration
policy is descriptive and separate from concrete URL authorization. Arbitrary application startup, custom checks
and configured overrides are **not sandboxed**.

Sections recover independently under normal database autocommit. Inside a caller-owned transaction, a database
failure can leave it rollback-only, preventing later reads until the caller exits; custom transaction management
can impose similar limits. The command adds no rollback, retry, cache or transactional snapshot promise. Different
sections may observe live changes. Normal page dictionaries and query behavior remain unchanged.

## Access check

Set `CRUD_VIEWS_MANAGE_ACCESS_TRACE = True` to show the Access check card under Permissions. Its default is
`False`: no card is rendered and all `cv_access_*` GET parameters are ignored. The command below is unaffected.
When enabled, anyone admitted to the hosting manage page may trace any user and any project CRUD path,
including paths whose ancestors the viewer cannot open. The hosting page still requires its normal developer
group, mode and ancestor checks. Opting in deliberately discloses object existence and another user's access
(for example, not found versus denied). Object identities contain only model and PK, not titles or content;
exception class/message disclosure can still expose information supplied by project code.

Both linkable GET forms use a typed **username or primary key**, with no user picker. A matching username wins
over another user's matching PK in both forms. Unknown users produce feedback and no trace. Inactive users are
accepted as inputs; the real gates decide their result. Only the CLI offers an anonymous selector.

- **For this ViewSet:** enter a user and optionally an object PK. This replaces only the Permissions actor row
  with **Access for: username (checked below)**, using the existing effective model permissions and strict Guardian
  counts. The viewer/session and holder rows stay unchanged. Every registered view appears, including backend-only
  and POST-only views, with an expandable trace. An object view without a PK says **needs an object pk**.
  Extra URL arguments (such as child redirects or polymorphic create), or an invalid PK converter value, say
  **use the path field**. Nested parent coordinates come from the hosting manage URL, never from form inputs.
- **For any URL:** enter a user and project path, or a full URL whose path is used. This returns one full trace
  without replacing the Permissions actor row. No request is sent to the supplied host.

The form parameters are `cv_access_mode` (`viewset` or `path`), `cv_access_user`, `cv_access_pk` and
`cv_access_path`. Empty, invalid and unknown-user submissions keep the viewer's matrix row. Native disclosures
work without JavaScript. Both forms share the command's trace semantics below.
Collapsed results show the recorded deciding requirement/reason or list counts; the full disclosure retains
every scalar detail. The arbitrary-path result shows its outcome before route metadata. Server validation is
associated with the submitted user/path field, and submitted values remain available for correction.

## cv_access

Trace authorization through real dispatch and a stub handler:

```bash
python manage.py cv_access /customer/5/order/12/update/ sam
python manage.py cv_access /customer/5/order/12/update/ 42 --as-json --no-color
python manage.py cv_access 'https://example.com/customer/5/order/12/update/?page=2#item' sam
python manage.py cv_access /author/list/ --anonymous
python manage.py cv_access /author/list/ sam --as-json | jq
python manage.py cv_access --schema
```

Replace paths/users with your project's routes and accounts. Users are loaded fresh from the project's user
model; username matches take precedence over primary keys, including numeric usernames. A username conversion
failure still permits primary-key lookup. Unknown selectors produce normal command/form feedback.
For tracing, supply a user or `--anonymous`, never both; `--schema` takes neither.
Full URLs are reduced to their path: host, query and fragment do not affect tracing.
The extracted URI path is decoded once, as for a Django request, including URLs returned by `reverse()`.
Literal plus signs stay unchanged; encoded question marks, hashes and percent signs remain path content.
Text output contains Path, Route, View and User headers, a declaration-only Plan, numbered Steps, Limitations
and the outcome with its deciding step. An allowed trace ends with:

```text
This user may open the page; handler-phase checks are not evaluated.
```

Terminal output uses green for passed/allowed, red for denial, dim for skipped/not reached, and yellow for errors.
Trace JSON colors keys and result/outcome values. Ordinary pipes and `--no-color` are uncolored; `--force-color`
explicitly enables ANSI colors in trace output even in a pipe, so do not force color when a JSON parser expects
plain trace JSON. `--schema` output is always plain.
The command uses fixed colors once Django enables coloring, not the configurable `DJANGO_COLORS` role palette.

### Outcomes and streams

| Outcome code | Exit | Meaning |
|---|---|---|
| `allowed` | `0` | May open the page; handler-phase checks remain unevaluated. |
| `denied` | `1` | An observed authorization refusal (403). |
| `not_found` | `1` | A lookup/refusal raised or returned 404. |
| `login_redirect` | `1` | A recognized actual login response, not an arbitrary redirect. |
| `error` | `2` | Exception or unsupported response, with class/message evidence. |
| `no_such_route` | `2` | Path does not resolve to a CrudView. |

| Invocation or failure | Exit | Streams |
|---|---|---|
| `--schema` | `0` | plain generated JSON Schema on stdout; no trace |
| Output validation failure | `2` | one `CommandError: Output validation failed (ValidationError): ...` line on stderr; no trace document |
| Unknown user or wrong invocation | `2` | stderr diagnostic; no trace document |

Traces go to stdout in both formats, including denied/not-found/error traces; the nonzero status does not add
another error line. An unknown user, a wrong invocation or an output validation failure produces a diagnostic on
stderr and no trace document (exit 2), even with `--as-json`. Text no-route output is the one-line stderr message
`No such CRUD view route: /missing/`. JSON no-route output is a full stdout document, with empty stderr.
For an unresolved `/missing/`, `python manage.py cv_access /missing/ --anonymous --as-json --no-color` emits:

```json
{
  "path": "/missing/",
  "route": null,
  "view": null,
  "user": {"pk": null, "username": null, "active": false, "anonymous": true},
  "outcome": "no_such_route",
  "decided_by": 1,
  "plan": [],
  "steps": [{"n": 1, "kind": "route", "viewset": null, "object": null, "key": null,
    "permission": null, "group": null, "provider": null, "source": null, "result": "not_found",
    "how": null, "message": null, "exception": null, "counts": null}],
  "untraced": ["other middleware and URL decorators are not traced",
    "the synthetic request uses http://localhost; host-dependent project rules are not reproduced"],
  "version": 1
}
```

### Version 1 document

`crud_views.lib.access_trace.trace_access(path, user)` returns an `AccessTrace`; `to_dict()` projects only
JSON-compatible scalar data. `user=None` selects anonymous. `resolve_trace_user(identifier)` uses the same
username-first lookup and returns a fresh user or `None` when unknown. CLI/web resolve unknown inputs before
tracing. Check `version` before consuming the result. Codes are stable English identifiers; messages are translated.

| Field | Meaning |
|---|---|
| `version` | Integer `1`. |
| `path` | Normalized project path. |
| `route` | Resolved route name, or null. |
| `view` | Dotted resolved view class, or null. |
| `user` | Mapping with string/null `pk`, string/null `username`, boolean `active` and `anonymous`, or `{}` before actor resolution. |
| `outcome` | One of the six outcome codes above. |
| `decided_by` | One-based deciding step number, or null. |
| `plan` | Ordered declaration-only requirement mappings; may contain unavailable metadata. |
| `steps` | Ordered `AccessStep` mappings, including unreached and unevaluated steps. |
| `untraced` | List of human-readable diagnostic limitations. |

### Step fields

All step fields are present, with null for inapplicable data. Plan rows use a subset of these descriptive fields
without a step number; plans describe intended requirements, not evidence that a gate ran. Permission codenames
may stay null for unreached requirements even when their keys/source are known.
The stock Django permission hook reports the permission it already read from the library's cached property.
Overridden `get_permission_required()` hooks or `permission_required` properties remain opaque: the trace
records their gate result without evaluating another requirement source or calling the hook again.

| Field | Meaning |
|---|---|
| `n` | One-based step number. |
| `kind` | Observation kind from the vocabulary below. |
| `viewset` | ViewSet name, or null. |
| `object` | Identity mapping with `model` label and string/null `pk`, or null; no object title. |
| `key` | Requirement, action or limitation key, or null. |
| `permission` | Full permission codename, or null. |
| `group` | Required group name, or null. |
| `provider` | Owning permission provider: `core`, `guardian`, `model` or `none`, or null. |
| `source` | Requirement declaration or observed callable provenance, or null. |
| `result` | Step result code, or null. |
| `how` | Observed branch explanation code, or null; not a second permission decision. |
| `message` | Human-readable explanation, or null. |
| `exception` | Mapping with `class` and `message`, or null; no traceback. |
| `counts` | Mapping with integer `visible` and integer/null `total`, or null. |

Kinds are `route`, `validation`, `actor_admission`, `ancestor_lookup`, `ancestor_gate`, `own_permission`,
`object_lookup`, `object_grant`, `list_filter`, `action_state`, `manage_gate`, `custom_gate`, `login_middleware`
and `limitation`. Step results are `passed`, `denied`, `not_found`, `login_redirect`, `error`, `skipped`,
`not_reached`, `not_evaluated` and `unavailable`. Version 1 never emits `skipped`, `login_redirect` or `unavailable`
on a step; they are reserved. A login redirect is a `denied` step with the `login_redirect` outcome, and
`unavailable` is planning metadata on plan rows.
Outcomes, kinds, step results and providers are closed sets in version 1; adding a value follows the rule in
[Schema and compatibility](#schema-and-compatibility). Plan rows use the same kinds and only the `unavailable` result.
Use codes for scripts and message text for people. Sources retain requirements such as `ancestor_policy.read` or
configured action/global defaults.
Observed `how` values include `anonymous`, `inactive`, `active`, `no_rule`, `disabled`, `group_member`,
`not_member`, `observed_boundary`, `cv_check_request`, `dispatch_action_state`, and Guardian's
`object grant`, `model fallback`, `active superuser`.
The last three describe the real successful grant branch, including direct/group grants, not another permission probe.

The [request check](permissions_and_access.md#request-authorization) runs once when reached,
after ancestor admission and before the handler. When it decides the outcome, look for a
`custom_gate` with `how="cv_check_request"`. Its `source` names the outer bound hook,
`result` records the observed outcome of that step and `decided_by` points to its step number.
The framework records a separate `action_state` step when it checks state.

### Schema and compatibility

```bash
python manage.py cv_access --schema
```

`--schema` prints the JSON Schema of the version-1 trace document and exits `0`. It takes no path, user or
`--anonymous`; combining them is a usage error with exit `2`. `--as-json` is accepted and redundant. The output
stays plain JSON even with `--force-color`. Schema mode runs no trace, user lookup, database or permission read
beyond normal Django startup. No static schema file is published; the command is the single source.

The schema is generated from the same internal models that validate every trace. Keys that may be absent are not
required: the `user` mapping is `{}` when a trace fails before actor resolution, and plan rows omit the keys they
do not carry. The schema cannot express that `user` is either `{}` or complete with boolean `active` and
`anonymous` flags; the command enforces this before printing. The schema rejects keys the running version does
not emit (`additionalProperties: false`), so a validator that keeps a saved copy should regenerate it after
upgrading django-crud-views or Pydantic. The schema text varies with the installed Pydantic version: validate
documents against it instead of comparing schema bytes.

Within version 1, new optional fields are additive and consumers must tolerate them. A new closed-enum value, a
removed or renamed field, or a changed meaning requires a version bump or an explicit maintainer decision.
The generated schema is authoritative.

Both text and JSON output validate the collected trace before printing. On failure no trace document is written:
one stderr line `CommandError: Output validation failed (ValidationError): ...` names the exception class and the
field locations, never their values, and the command exits `2`. The message is translated (German:
`Ausgabevalidierung fehlgeschlagen`), so scripts should not match its text. Exit `2` with empty stdout means
only that no trace document was written: an unknown user, a wrong invocation and a text-mode `no_such_route`
look the same. The class name `(ValidationError)` in the line is not translated.
This is not an outcome and adds no document shape.
Project hooks that return non-string values, for example a `cv_get_requirement()` value, now produce this failure.
The manage page's [Access check](#access-check) renders the same trace dictionary and does not run this validation.

The Pydantic models behind the schema are internal and not a public Python API. `AccessTrace`/`AccessStep` and
`to_dict()` remain the Python interface; the JSON document and the generated schema are the machine contract.

### Custom method boundaries

A generic `custom_gate` with `how=observed_boundary` identifies the actual observed bound callable.
Its message says the inner denying implementation is unknown. An inherited library method can call
project code, and `super()` can pass through several overrides.

The named `cv_check_request` step identifies the outer hook even when it forwards to
`super().cv_check_request()`. Returning `None` adds no hook step. A static `cv_get_requirement()`
description of `kind="none"` can still hide a project check. If that check stops a plain request,
there is no planned `action_state` row.

For example, suppose Guardian denies an object lookup inside the hook.

- If `self.cv_get_action_object()` reaches the wrapped `self.get_object()` and the same
  `PermissionDenied` escapes, `decided_by` points to `own_permission`.
- Calling `super().get_object()` still runs Guardian but bypasses the instance wrapper.
  The trace keeps the denied `own_permission` row and `decided_by` points to `cv_check_request`.
  It cannot distinguish a bare re-raise from a fresh `PermissionDenied` on this path. The hook
  is where the trace observed the escaping exception. Its source cannot establish where the
  exception originated.
- If the hook replaces the denial with a response or a new exception, the denial stays visible
  and `decided_by` points to the hook. For example, returning HTTP 404 or raising `Http404`
  gives `not_found`. An unsupported response gives `error` on the hook.

A hook on a view using Django's `AccessMixin` can return the exact captured `handle_no_permission()`
response for an anonymous user. The hook step records `denied` and the outcome is `login_redirect`.
An uncaptured `redirect_to_login` on a plain view, an early 200 or an opaque project-list redirect
produces `UnsupportedTraceResponse` even if the client can use the response.

### List count boundary

Guardian's **sees n of m objects** reports pre-context counts: `total` is the actual pre-Guardian queryset,
and `visible` is the final get_queryset return, including outer project filtering. These counts exclude later
`_scope_child_queryset` parent scoping, pagination and rendering filters. A project override omitting the parent filter
can therefore yield more traced rows than the page renders. Default ViewSet querysets already carry parent filtering.
For example, an unscoped four-row queryset may report **sees 3 of 4 objects** while context parent scoping leaves
two rendered rows. Counts describe this boundary, not the rendered page. Resource lists report only their row count
(`visible`, with `total=null`), because no Guardian filter comparison exists.

### Diagnostic limits

Tracing calls real authorization gates with a synthetic GET and a stub handler. It does not render the page,
submit a form or execute an action. Ordered ancestor failures stop deeper lookups; a missing deeper object is
not probed after an earlier denial. Protected core/Guardian gates enforce their own active-user rules; a plain
unprotected view can admit an inactive user.

Guardian lists require actor and ancestor admission before filtering. An admitted user can see an
empty list. Shared dispatch checks overridden state after `cv_check_request()` with `None` for a
top-level list or the immediate parent for a nested queryset-only list. On these paths the unchanged
default adds no live `action_state` step. On a nested collection, `GuardianParentPermissionMixin`
checks state earlier, before the project check. A nested Guardian create checks its parents and
parent action state without requiring a child-object or child-model add permission.

The trace always rolls back its **default-database transaction**, using a savepoint inside an existing transaction.
It leaves no saved session and no delivered messages. This is not a cross-database or external-service sandbox:
project gates/loaders may read external services, write another database or cause external effects. Process state,
including process-wide caches populated during a trace, is not rolled back. Review project hooks before treating
the tool as free of external side effects.

The synthetic origin is `http://localhost`, with an empty query, no submitted body and no caller-supplied headers
or project middleware context. Full-URL input does not recreate its host or original request. Host-, header-,
query-, body- or method-dependent project rules may therefore differ. Custom methods are opaque at the
[observed boundary](#custom-method-boundaries); arbitrary returned responses (including an early 200 or an
unrecognized redirect) yield `error` with `UnsupportedTraceResponse`, not a fabricated allowed/login result.

Native GET support requires `get` in `http_method_names` and a callable `get` handler before the stub
is bound. Without native GET support the trace skips dispatch state. This affects only the state
check in shared dispatch. Both earlier state checks and `cv_check_request()` still run when reached.

- For a POST-only `ActionView`, the stub can load an object with inherited method names or with
  `post` and `options` only. Even a callable `get` cannot enable a method excluded from the list.
- A custom POST-only view outside `ActionView` can inherit Django's method names and implement
  only `post`. For such views the POST limitation requires a listed and callable `post` handler.
  A PUT-only view inheriting the same names gets no POST limitation.

For these POST-only cases the limitation has `key="method"`, `result="not_evaluated"` and
`how="dispatch_action_state"`. An allowed trace establishes neither real GET success nor a POST decision.
For example, a disabled action can return 405 for GET and 403 for POST.

Steps with `result=not_evaluated` identify applicable handler-phase checks:

- The selected **workflow transition** permission is checked on submit.
- The **nested-list** database configuration check happens when the page is built.
- The **delete-preview** configuration/database check happens when the page is built.
- Database configuration for nested **form/action/workflow writes** is checked on submit.

These limits are distinct from [pre-context list counts](#list-count-boundary). Changing a count does not execute
the later database check.
Real Resource `cv_get_item()` / `cv_get_items()` loaders run under the fresh traced user, including external reads,
missing-item and action-state behavior; Resource lists report row counts. Resource manage pages are registered
automatically; only explicitly submitted checks run these loaders, not ordinary page inspection.

When installed, Django's `LoginRequiredMiddleware` or its subclass runs its real `process_view()` with the
resolved view. The rest of the middleware chain does not run: **other middleware and URL decorators are not traced**.
The result exposes identity-only model/PK values with no object title or rendered content, but an exception class
and message is deliberately included. Project exception messages may contain sensitive data; no traceback is emitted.
