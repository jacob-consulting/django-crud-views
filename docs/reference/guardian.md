# Per-Object Permissions (django-guardian)

The `crud_views_guardian` sub-package adds per-object permission support via
[django-guardian](https://django-guardian.readthedocs.io/). Users opt in by
swapping `ViewSet` → `GuardianViewSet` and `*ViewPermissionRequired` →
`Guardian*ViewPermissionRequired`.

!!! example "Try it live"
    The [Guardian example](https://django-crud-views-demo.onrender.com/guardian/document/) and the
    [Delete example](https://django-crud-views-demo.onrender.com/delete/project/) in the live demo show this in
    action — log in as `alice` / `alice` and as `bob` / `bob` to compare what each of them sees. See
    [Live demo](../getting_started/demo.md) for data resets and wake-up time.

## Installation

```bash
pip install django-crud-views[guardian]
```

## Setup

```python
INSTALLED_APPS = [
    ...
    "guardian",
    "crud_views_guardian.apps.CrudViewsGuardianConfig",
]

AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
    "guardian.backends.ObjectPermissionBackend",
]

ANONYMOUS_USER_NAME = None
```

Then run migrations:

```bash
python manage.py migrate
```

## Usage

Replace `ViewSet` with `GuardianViewSet` and each `*ViewPermissionRequired` with
its `Guardian*` equivalent:

```python
from crud_views_guardian.lib.viewset import GuardianViewSet
from crud_views_guardian.lib.views import (
    GuardianListViewPermissionRequired,
    GuardianDetailViewPermissionRequired,
    GuardianCreateViewPermissionRequired,
    GuardianUpdateViewPermissionRequired,
    GuardianDeleteViewPermissionRequired,
)

cv_author = GuardianViewSet(model=Author, name="author")


class AuthorListView(ListViewTableMixin, GuardianListViewPermissionRequired):
    cv_viewset = cv_author
    ...


class AuthorDetailView(GuardianDetailViewPermissionRequired):
    cv_viewset = cv_author
    ...
```

## Assigning Per-Object Permissions

```python
# Grant user permission to view a specific author
cv_author.assign_perm("view", user, author_instance)

# Grant a group permission
cv_author.assign_perm("change", group, author_instance)

# Revoke permission
cv_author.remove_perm("view", user, author_instance)

# Get all objects a user can view
qs = cv_author.get_objects_for_user(user, "view")
```

### Configured content-type defaults

`GuardianViewSet.default_permissions` discovers Permission rows on the type selected by Guardian's
`GUARDIAN_GET_CONTENT_TYPE`, including custom permissions on that type. It removes only the exact terminal
`_<content_type.model>` suffix to form each key and retains the fully qualified permission value.
With the default concrete resolver, Car uses `app.view_car` and PublisherProxy uses `app.view_publisher`.
With `polymorphic.contrib.guardian.get_polymorphic_base_content_type`, a Car ViewSet uses `app.view_vehicle`,
discovers Vehicle's custom permissions, and returns Car querysets. Child-only Car permissions are not inferred
or unioned with Vehicle's permissions. Core `ViewSet` discovery is unchanged.

Explicit application `permissions` property overrides retain their exact keys and qualified values. An
incompatible explicit mapping remains a configuration/programming error, including Guardian's original
`MixedContentTypeError`; it is never translated into empty or widened access. Nonempty discovered defaults are
cached per ViewSet for the process lifetime, while empty discovery retries. Set the resolver before startup;
later resolver/permission changes require a fresh ViewSet or restart, without runtime hot-reload guarantees.
See the executable [configured-content-type migration](../migrating-1.0.md#guardian-configured-content-type-permissions)
for grant/query/removal and a registered list. This is an immediate change to inferred defaults, without a grace period.

The startup check `viewset.E269` verifies `cv_permission` and ancestor pair keys against declared `Meta` permissions
([A permission of its own](custom_form_view.md#a-permission-of-its-own)), but skips `GuardianViewSet`s both as the
checked ViewSet and as an ancestor because their map is discovered on the resolver's type rather than the
ViewSet model's `Meta`. An undeclared key on a Guardian view still fails at request time with `ImproperlyConfigured`
on Guardian list, card and object views (see [Permission key diagnostics](#permission-key-diagnostics)), or with the
`permission_required` assertion where a view delegates to the core `has_permission`.

## Strict Mode (Default)

By default, `cv_guardian_accept_global_perms = False`: a user with a model-level
`view_author` Django permission is **not** granted access to individual objects.
Only explicit per-object grants (via `assign_perm`) count.

To allow model-level permissions as a fallback for a specific view:

```python
class AuthorDetailView(GuardianDetailViewPermissionRequired):
    cv_viewset = cv_author
    cv_guardian_accept_global_perms = True
```

The fallback is a **view** setting and nothing else. Each view class reads its own `cv_guardian_accept_global_perms`,
so two views of one `GuardianViewSet` can follow different policies. The ViewSet does not pass a value on to its views.
The flag covers only the view's own object gate or list filter, never an ancestor of a nested request; an ancestor's
model fallback is its own `AncestorPolicy(accept_global_perms=True)`, see
[Ancestor fallback and view fallback](#ancestor-fallback-and-view-fallback).

`GuardianViewSet` no longer accepts a `cv_guardian_accept_global_perms` key. The key never changed access, and
passing it now (as `True` or `False`, as a keyword or in `GuardianViewSet.model_validate({...})`) fails with a
Pydantic `ValidationError` that names the per-view replacement, and nothing is registered. Set the attribute on each
view class that should accept global permissions instead; see
[Migrating to 1.0.0](../migrating-1.0.md#the-guardianviewset-global-permission-key).

### The ViewSet helper is always strict

`GuardianViewSet.get_objects_for_user(user, perm)` has a fixed policy of its own and no option to change it. It never
accepts global model permissions. It does count object grants and group grants. An active superuser gets every
object, and an inactive user gets none. A view's `cv_guardian_accept_global_perms` does not change what the helper
returns, so a list view with the fallback can show rows the helper does not return.

The shared `STRICT_HELPER_POLICY` is a `MappingProxyType` over an unexposed literal mapping:
`{"policy": "strict", "accept_global_perms": False, "use_groups": True}`. Assignment raises `TypeError`.
Manage context exposes detached `dict` copies; editing one response cannot change helper authority or later
responses. This prevents accidental mapping/context mutation, not arbitrary monkeypatching of application modules.

### Starting queryset of the helper

The full signature is `get_objects_for_user(user, perm, qs=None)`. The `qs` argument decides which rows the helper
starts from:

- **`qs` omitted or `None`**: the helper starts from the model's default manager and adds neither a parent filter
  nor the ViewSet ordering. Rows that a filtering default manager hides are not returned, for an active superuser
  too: "every object" means every object of the starting queryset.
- **A queryset supplied**: that queryset is used unchanged. It keeps its manager, its filters and its ordering,
  including rows the default manager would hide and an empty result.

The strict policy is the same in both cases.

```python
# default manager: rows it hides are not returned
books = cv_book.get_objects_for_user(request.user, "view")

# supplied queryset: used as given, including rows the default manager hides
books = cv_book.get_objects_for_user(request.user, "view", qs=Book.all_objects.filter(publisher=publisher))
```

The Guardian views do not take a `qs`: list views filter the ViewSet queryset by object permission, and object views
load the object through it before they check the permission. Releases up to 1.0.0rc1 used `Model.objects` for the
fallback, see [What the ViewSet queryset contains](querysets.md#what-the-viewset-queryset-contains).

### Permission key diagnostics

`assign_perm`, `remove_perm` and `get_objects_for_user` accept exact configured **string** keys from
`viewset.permissions`. Unknown/empty/non-string inputs raise `ValueError`, replacing earlier `KeyError` (and
unhashable-input `TypeError` or the inactive-user empty-result shortcut). Validation precedes inactive-user return,
target queryset access and Guardian shortcut calls/permission writes. A valid key for an inactive actor still
returns an empty queryset. Non-string input is a programming error, including `None`, integers, bytes, lists and
dicts; it is not an alternative way to request no permissions.

The exact message is `Invalid permission key {perm!r}. Valid keys: {alternatives}.`, with
`alternatives = ", ".join(repr(key) for key in sorted(self.permissions))`. Alternatives are the actual configured
keys, not a fixed CRUD list. Case, whitespace and Unicode normalization are not changed. A configuration with keys
`zebra`, `réviser`, `alpha` reports `Invalid permission key 'view'. Valid keys: 'alpha', 'réviser', 'zebra'.`
See the executable [Guardian permission-key migration](../migrating-1.0.md#guardian-permission-keys).

A view's own `cv_permission` key is checked differently from a helper's caller-supplied key. When it has no entry
in `viewset.permissions` — typically because a new model's migration has not been applied (the example app is
started with `task run`, which migrates and seeds) — a Guardian list or card request and an object request
(detail, update, delete, action) raise `ImproperlyConfigured` naming the ViewSet, the view key and the permission
key, and telling you to run `manage.py migrate` and restart a server started before the migration. No Guardian
shortcut or checker ever receives the missing name, and no row or object is returned. `cv_has_access` on object,
list and card views returns `False` for every actor, superusers included. By default the host withholds the
link, as for [missing core permission declarations](inaccessible_actions.md#missing-core-permission-declarations).
A nested list or card can replace that check with `cv_has_access_for_parent`. Even if the override offers
the link, the request still needs a valid key and raises `ImproperlyConfigured` without it.
Require `super().cv_has_access_for_parent(user, parent_obj)` to retain the default denial.
The strict `ViewSet` helpers keep their `ValueError` for invalid caller keys.

### Inactive users

A user who is logged in but whose account is inactive (`is_active = False`, possible with a backend such as
`AllowAllUsersModelBackend`) gets no authority from any Guardian path. That applies to ordinary users, users with
object or group grants, users with only global permissions, and superusers. Every `Guardian*ViewPermissionRequired` view
answers such a user with 403 before it resolves a parent, an object or a formset fragment. That includes list and card
views, which return no rows, and an HTTP DELETE, which gets 403 rather than 405. The callable helpers deny such a user too:
`cv_has_access`, `cv_create_has_access`, `get_objects_for_user` (an empty queryset) and the delete-preview label
filter. Anonymous users keep their configured `cv_guardian_anonymous_behavior`. Deactivating a user or revoking a
grant takes effect on that user's next request.

## Request checks and row filtering

All lists, including card lists, require actor and ancestor admission before filtering. The project check and
action state also control entry. Once admitted, the user sees the rows allowed by
`GuardianQuerysetMixin`. An empty list is a valid result.

- Shared dispatch checks overridden state after `cv_check_request()` with `None` on a top-level list
  or the immediate parent on a nested queryset-only list.
- A nested list with `GuardianParentPermissionMixin` checks state once on the resolved parent
  before `cv_check_request()`. A nested create follows the same order. A top-level create checks
  model permission and state before the project check.

On an object view, `GuardianObjectPermissionMixin.get_object()` checks object permission then state.
If `cv_check_request()` calls `cv_get_action_object()` and the handler fetches the object again,
Guardian authorizes each lookup independently. See the
[order by view family](permissions_and_access.md#order-by-view-family).

## Object grant lifetime

The package's own-object and ancestor permission paths share one `ObjectPermissionChecker` on the supplied
**Python user object**. Once that checker loads an object's direct and group grants, later package checks for
the same model/PK reuse them, including checks through another view or an equivalent ORM instance. Different
objects have separate grant loads. Each destination still evaluates its own required permission and action
state: an allowed Details link does not authorize Edit, and state decisions are never cached by this checker.

Normal requests receive distinct users/checkers, including through Django's lazy `request.user` wrapper, so a
revoked grant is seen on the next request. A test, shell or background task that keeps the same user instance
also keeps its loaded grants, including after a grant is added or removed. **Re-fetch the user** to start a new
lifetime after changing permissions. `refresh_from_db()` is not a permission-cache reset. This lifetime is
similar to Django's model-permission cache; warming that cache does not itself load Guardian object grants.

After a workflow transition is refused, its write transaction has already unwound. The existing scoped reload
can use the grants loaded earlier in that request to show the form and its error once more, even if the object's
grant was revoked. No write follows that error reload. Scope and action-state checks remain active; a scope or
state denial still denies the reload. The next normal authenticated request returns 403 after revocation.
There is no workflow-specific checker refresh or bypass. Other repeated package checks, such as delete-page
controls, use the same grant lifetime while keeping their existing request and write protections.

This sharing is limited to the package's checker acquisition paths. `get_objects_for_user` **neither reads nor
fills this checker**: list filtering and delete-preview related-label filtering retain their independent
queryset policy. Arbitrary backend `user.has_perm(permission, obj)` calls are independent too, including the
bulk item-hook recipe below. Application overrides that construct their own checkers keep their own lifetime.

Protected request and ancestor gates deny anonymous actors before constructing a checker. The default object
`cv_has_access(AnonymousUser(), obj)` hook first checks the optional global-permission fallback. If that does
not grant access and `ANONYMOUS_USER_NAME = None`, it returns `False` without constructing a checker. Generated
breadcrumbs can therefore retain a denied Guardian destination's label on an otherwise public page without
failing that page. A configured anonymous backing user still supplies object grants. If the configured user
is missing, django-guardian 3.5.4 and later deny object permissions, leaving the breadcrumb label unlinked.
Earlier versions raise `User.DoesNotExist`, which propagates to the caller. Exceptions from project hooks
also propagate. Top-level list hooks and protected request responses keep their existing anonymous behavior.

### List-row grant reuse

Row actions share the user's loaded object grants. The shared checker loads one user/group pair per row
when needed, and subsequent actions for that row reuse it. Each action still checks its required permission
and state independently: a Details grant does not authorize Edit or Delete. Different rows have separate
grant loads; this is not a bulk `prefetch_perms` of all page rows.

Known ancestor gates run before row access and state. Repeated checks on the same Python user can reuse
loaded ancestor and row grants while those gates still run. A normal next request starts with a distinct
user/checker. Warming Django's model-permission cache does not load Guardian object grants.

List filtering, model-permission reads, actor/session work and manage-group lookup have separate costs.
Gate invocations are not fixed SQL counts, and cache state, database configuration and custom hooks affect
query costs and timing. Grant reuse alone is not a whole-response budget or a latency guarantee. See
[navbar](navbar.md#measured-costs) and [child-link](context_buttons.md#permission-cost-and-configuration-failures)
guidance for their first-load and already-loaded conditions.

## Create Views

`CreateView` cannot check per-object permission on an object that does not exist
yet. Two cases:

**Top-level creates** (no parent viewset): Django's standard model-level
`add_<model>` permission is checked. Grant this globally to users who should
be able to create objects.

**Child creates** use `GuardianCreateViewPermissionRequired` for parent-based access. The ancestor guard
treats create as a Write (see [Parent Viewsets](#parent-viewsets)). By default, the user needs `change` on
the immediate parent. A `GuardianViewSet` parent checks an object grant and a core `ViewSet` parent checks
a model permission. There is no model-level `add_<model>` check on the child, even when the parent is
unprotected or cascade is off. The create view calls `cv_action_enabled(user, parent)` with the resolved parent.

The core `CreateViewPermissionRequired` also requires the child's model-level `add_<model>` permission.
If the user lacks it, the target's [mode for `"permission"`](inaccessible_actions.md#a-mode-for-each-reason)
determines whether to hide or disable the create button. The user still cannot open the form.

### Create button visibility for child viewsets

The create control on a child list page is decided by the package's link check. The list view supplies the
URL parent already resolved by the request and itself as `rendering_view`; the own-permission step calls
`cv_create_has_access` on the create view class. It does not call the create's `cv_has_access`, so an override
of that hook no longer affects package links to a nested Guardian create.

`cv_create_has_access` also decides child context buttons, child card actions, object navbar child items,
create context actions/buttons on child object pages, create card actions on child rows, parent buttons to
create, sibling create buttons, create-page controls, and the `cv_context_has_permission` filter for create
on child object and list pages, including `ManyToMany` nesting with a known route parent.
At every consumer the real rendering view is supplied only when `rendering_view.cv_viewset is target.cv_viewset`;
otherwise `rendering_view` is `None`. This includes own ViewSet object pages and row/card actions as well as
the list page. Cancel uses its existing request-bound owner copy. The filter asks permission only;
the rendered controls also check state after permission passes.

Guardian permission mixins require a signed-in, active actor for nested links, even under `provider="none"`. Anonymous backend
grants, Guardian anonymous-user object grants and inactive superusers cannot admit it. Actor admission and
declared parent gates run before `cv_create_has_access` at every consumer. A denied gate skips even a true
override without `super()`; a false override still denies after the gates pass.

The default `cv_create_has_access` deliberately repeats the bounded immediate-parent check with that parent's
provider and fallback and the create's nearest Write key (`change` by default); `provider="none"` skips only
that permission. There is no bypass flag. Direct calls to the default hook also require a signed-in, active
actor, but do not discover or check higher ancestors and never evaluate state. Package consumers check all
known declared higher gates first. Override the hook on the create view class for an additional denial:

```python
class BookCreateView(CreateViewParentMixin, GuardianCreateViewPermissionRequired):
    cv_viewset = cv_book
    form_class = BookCreateForm

    @classmethod
    def cv_create_has_access(cls, user, rendering_view, parent_obj):
        """
        rendering_view: real view of this create's own ViewSet, or None across ViewSets
        parent_obj: resolved parent model instance, or None if lookup failed
        """
        if not super().cv_create_has_access(user, rendering_view, parent_obj):
            return False
        return user.groups.filter(name="Editors").exists()
```

When `cv_create_has_access` is not overridden, no extra configuration is needed for the standard case. The
create view's own `cv_guardian_accept_global_perms` plays no part in it: a model grant on a Guardian parent counts
only with that parent's `AncestorPolicy(accept_global_perms=True)`.

On pages of the create's own ViewSet, the parent is the one the request resolved from the URL, not the page
object's foreign key. The list view no longer calls `cv_get_parent_object()` for this control, so an override
of that method does not decide it. A view that resolved no parent gets a denied control and its state hook is
not called; the context's `cv_action_enabled=True` means not evaluated.

Sibling buttons, create-page controls, child-list filters and M2M page controls are eligible whenever the
route parent is known and their gates pass. The filter stays permission-only; see
[the filter reference](context_buttons.md#cv_context_has_permission-gate-surrounding-markup).

Each button follows its actual target. The former list-page key rewrite no longer corrects parent/sibling
buttons or custom `ContextButton.get_context` output, including `key_target="create"` and action key `create`.
A custom implementation that depended on that correction can now stay hidden. Move custom create permission
logic to `cv_create_has_access` on the target. Use [check_link_access](link_access.md) for a complete direct
link decision with caller-supplied ancestors, or the standard button path for the page's full known gates
and state. A direct hook call provides only the bounded permission check above. The ordinary nested list create
button keeps its real list view. See the [migration guidance](../migrating-1.0.md#link-access-hooks).

### Known ancestry and Cancel

Every known-parent create consumer checks the aligned known higher ancestors. Navbar child items and page
create controls apply the same known higher gates, including on the create target's own ViewSet page. On a
BookNote list page, a stricter Publisher `change` requirement can therefore hide both its context create button
and its navbar create item until that higher grant is present. No ancestor or membership lookup is added to
decide an ordinary link. Unknown higher levels stay unchecked and never shift a farther object into their place.

Guardian object/list/create Cancel uses the shared check, including known higher gates, with its existing
actor rule and composition validation. Cancel to a queryset-only list also checks the declared immediate-parent
policy. Top-level Guardian links retain their rules; Cancel retains its stricter actor admission even where
an ordinary top-level list link allows an anonymous actor.

Cancel takes its immediate parent through the existing `cv_get_parent_object()` resolver: a guarded request
reuses the resolved parent with no query; an unguarded view retains the existing lookup. Only a missing row
from the built-in lookup means unavailable; project-hook errors propagate. Higher ancestors come only from
guard state. Bulk GET, warning POST and all-blocked Cancel follow this eligibility while keeping origin,
fallback, success URL priority; authorization responses and login redirects are unchanged.

### Parent-only non-create limitation

By default, ordinary collection links to a nested parent-only non-create view call `cv_has_access(user, None)`.
On a `PermissionRequired` base this asks child model permission that the request does not require, so a link
can be hidden when the request allows. A plain base follows its ordinary own hook and has no inherited
child-model permission requirement. Override `cv_has_access_for_parent(user, parent_obj)` to decide from
the parent instead.

Cancel omits `cv_has_access` entirely for this shape, including both inherited and custom overrides.
It also skips `cv_has_access_for_parent`. Cancel still checks actor admission, known higher ancestors,
the immediate parent and state. No explicit-versus-inherited override distinction is supported.
Request authorization stays the same.

### What the create access helpers accept

`cv_has_access(user, obj)` on a nested `GuardianCreateViewPermissionRequired` denies every argument: a parent
instance, an own child and `None` all return `False`. Use `cv_create_has_access(user, rendering_view, parent_obj)`
for the parent-based permission check instead. It checks **permission only**; action state is separate
([Conditionally disabling an action](action_enabled.md)). Only `cv_create_has_access` accepts the inputs below:

| Input | Result |
|---|---|
| An instance compatible with the declared parent's concrete model | The supplied parent takes priority, including under a proxy-declared parent. The resolver preserves the supplied instance and checks that row without following its parent relation. |
| An instance of the create view's declared model fitting solely as a child, with a `ForeignKey` to its parent | Only this child-only input uses the configured attribute (`ParentViewSet.get_attribute()`, the `attribute` you declared or the parent ViewSet's name). The resolved parent must fit the same concrete model. For a Book, `cv_create_has_access` answers exactly as it would for that Book's Publisher. |
| An own-model instance of a `ManyToMany` nesting (`many_to_many_through_attribute`) | Denied. The object exposes a related manager, not one parent, so it cannot tell which URL parent a create would use. |
| `None`, an instance of an unrelated model, or an own-model instance whose parent relation is empty or missing | Denied, superusers included. |

For a self-referential Folder whose containing folder is a different row, supplying `folder` checks that
Folder's own PK, even when it also fits the child model. Pass `folder.parent` explicitly to check the
containing row. This rule applies to the default hook, overrides delegating to `super()`, package links
and the public checker. An already supplied parent costs zero ancestor-row lookups; permission and grant
queries still follow the configured provider. It is not a promise of zero permission queries. The existing
same-row substitution with the request-resolved parent still applies when a rendering view supplies it.

Concrete-model compatibility does not normalize permission content types or cast the supplied object.
With default Guardian content types, concrete and proxy representations share the parent grant namespace.
A configured resolver that distinguishes proxy and concrete types instead looks up grants using the
supplied representation. For a proxy-declared Publisher parent with only a proxy-specific grant, proxy
input allows, while concrete input and Book's concrete FK result deny. Supply the declared parent
representation for that configuration; compatibility does not broaden the provider's grants.

Before 1.0 the helpers accepted unrelated objects without checking a parent. `cv_create_has_access` now gives
a concrete-compatible supplied parent priority, otherwise resolves only an own child fitting solely as a child
and checks its parent's permission; an unrelated object denies. `cv_has_access` no longer accepts
a parent or own child on a nested create. See [Migrating to 1.0.0](../migrating-1.0.md#nested-guardian-create-access).

The direct `ManyToMany` own-child input fails closed on purpose: it has no selected parent. Picking the first or
only related parent would invent authority the URL never granted. This is separate from a package control whose
route supplies its parent. What works for `ManyToMany` nesting:

- `cv_create_has_access` with an explicit parent instance, `Genre` create checked against `publisher_a`;
- child object, list and create-page controls and permission filters using the parent already resolved from
  the URL, with known higher gates and actor admission before the hook;
- direct create GET and POST under an authorized URL parent, including an unprotected (`provider="none"`) parent
  and the independent state rule.

Use the URL-aware [resolved button loop](../faq.md#render-a-custom-loop-of-buttons) to wrap controls that actually
render. An unknown immediate parent still denies. The documented own-child FK resolution belongs only to the
public permission hook; ordinary link consumers never infer ancestry from a child relation.

Top-level creates are unchanged: `cv_has_access(user, obj)` checks the model-level `add_<model>` permission, and
object grants never stand in for it.

## Parent Viewsets

Nested Guardian requests are authorized by the shared ancestor mechanism described in
[Ancestor authorization](nested.md#ancestor-authorization), the same one core ViewSets use: request order,
Read/Write pairs, exact `actions` entries for custom endpoints, cascade depth, ancestor querysets, the
default-database boundary, Resource leaves and the mutation and link-visibility limits all apply unchanged. This
section covers what is specific to Guardian: how a `GuardianViewSet` is checked when it is the *ancestor*, and how
that differs from the endpoint's own object gate.

The shipped Guardian child views keep their own gates after ancestry: the child object permission, the list
filter, actor rules (`cv_guardian_anonymous_behavior`, inactive users), action state and create attachment. Custom
compositions need the mixins described in [Custom child-view compositions](#custom-child-view-compositions).

### Core or Guardian parent

The parent's own ViewSet class decides how it is checked. A core `ViewSet` parent requires a **model** permission;
a `GuardianViewSet` parent requires an **object** grant on the resolved parent, direct or through a group, and is
strict by default. A Guardian child under a Guardian parent:

```python
from crud_views.lib.viewset import ParentViewSet
from crud_views.lib.views import CreateViewParentMixin
from crud_views_guardian.lib.viewset import GuardianViewSet
from crud_views_guardian.lib.views import (
    GuardianCreateViewPermissionRequired,
    GuardianDetailViewPermissionRequired,
    GuardianListViewPermissionRequired,
    GuardianUpdateViewPermissionRequired,
)

from myapp.models import Book, Publisher

cv_publisher = GuardianViewSet(model=Publisher, name="publisher")  # as an ancestor: object grants, strict
cv_book = GuardianViewSet(model=Book, name="book", parent=ParentViewSet(name="publisher"))


class BookListView(GuardianListViewPermissionRequired):  # Read: view on this Publisher object
    cv_viewset = cv_book


class BookDetailView(GuardianDetailViewPermissionRequired):  # plus view on this Book object
    cv_viewset = cv_book


class BookUpdateView(GuardianUpdateViewPermissionRequired):  # Write: change on this Publisher object
    cv_viewset = cv_book
    fields = ["title"]


class BookCreateView(CreateViewParentMixin, GuardianCreateViewPermissionRequired):  # no add_book needed
    cv_viewset = cv_book
    fields = ["title"]
```

With the same Book views, the grant a user holds on Publisher decides:

| Grant on Publisher | Core `ViewSet` parent | `GuardianViewSet` parent (default) |
|---|---|---|
| object grant only (direct or group) | denied | satisfied |
| model grant only | satisfied | denied |

The child's own gates stay independent in every row: a Publisher grant never replaces the Book object grant of
the detail or update view. `provider="guardian"` on a core `ViewSet` is rejected; make the parent a
`GuardianViewSet` to keep object-based parent protection.

### Ancestor fallback and view fallback

Two settings accept model permissions, and they never affect each other:

- `AncestorPolicy(accept_global_perms=True)` on a `GuardianViewSet` lets the required **model** permission satisfy
  that ViewSet's gate when it is an *ancestor*, for every descendant request that checks it.
- `cv_guardian_accept_global_perms = True` on a Guardian view lets model permissions satisfy that **view's own**
  object gate or list filter. It never relaxes an ancestor.

```python
from crud_views.lib.viewset import AncestorPolicy, ParentViewSet
from crud_views_guardian.lib.viewset import GuardianViewSet
from crud_views_guardian.lib.views import GuardianDetailViewPermissionRequired, GuardianListViewPermissionRequired

from myapp.models import Book, BookNote, Publisher

cv_publisher = GuardianViewSet(
    model=Publisher,
    name="publisher",
    ancestor_policy=AncestorPolicy(accept_global_perms=True),  # as an ancestor: model or object grant
)
cv_book = GuardianViewSet(model=Book, name="book", parent=ParentViewSet(name="publisher"))  # as an ancestor: strict
cv_note = GuardianViewSet(model=BookNote, name="note", parent=ParentViewSet(name="book"))


class BookDetailView(GuardianDetailViewPermissionRequired):
    cv_viewset = cv_book  # its own gate stays strict: a Book object grant


class NoteListView(GuardianListViewPermissionRequired):
    cv_viewset = cv_note
    cv_guardian_accept_global_perms = True  # its own list filter only, not the Book or Publisher ancestors
```

A request to the Note list checks Publisher `view` (model or object grant) and Book `view` (object grant only),
then the list's own filter, which here also accepts the Note model permission. In both directions:

- Publisher's ancestor fallback does not relax the strict Book detail gate: a Publisher model grant opens the
  Publisher gate, and the Book page still needs a Book object grant.
- The Note list's view fallback does not relax the strict Book ancestor: a Book *model* grant does not open the
  Note list; a Book object grant does.

Publisher's fallback applies to every descendant that reaches it: Book and Note requests alike. Book's own
`AncestorPolicy.accept_global_perms` would matter only where Book is the ancestor, such as these Note requests; it
never changes the Book views' own gates.

### Migrating from the removed parent fields

`cv_guardian_parent_permission` and `cv_guardian_parent_create_permission` are gone. Declaring either one — as a
constructor keyword or on a `GuardianViewSet` subclass, even as `None` or with an old default value — fails with
a Pydantic `ValidationError` naming the replacement when the ViewSet is constructed, and nothing is registered.
Nothing is translated automatically:

| Before | Now |
|---|---|
| `cv_guardian_parent_permission` (`"view"`) for list, detail, update and delete | list and detail are Read and keep `view`; update and delete are Write and need `change` on the parent by default. To keep `view` for them, declare `AncestorPolicy(write=AncestorPermissions(nearest="view", higher="view"))` on the child ViewSet |
| `cv_guardian_parent_create_permission` (default `None`: use the parent key, `"view"`) for create | create is Write and needs `change` on the parent by default. The old `None` meant "inherit the parent key"; it is not the new provider `"none"` |
| another parent key for the child's requests | `AncestorPolicy(read=...)`, `write=...` or exact `actions` entries on the **child** ViewSet |
| `cv_guardian_parent_permission=None` (skip the parent check) | `AncestorPolicy(provider="none")` on the **parent** ViewSet: it then skips its gate for every descendant; a `"none"` parent is still resolved and its state checks still run |
| a Guardian child under a core `ViewSet` parent, checked with object grants on the parent | the core parent now requires model permissions; make the parent a `GuardianViewSet` to keep object grants |
| the child view's `cv_guardian_accept_global_perms` relaxed the parent check | the view flag keeps only its own gate; set `AncestorPolicy(accept_global_perms=True)` on the parent ViewSet if model grants should satisfy it — a shared choice for all its descendants |
| nested generic actions, custom forms, workflow views | an exact `actions` entry with a complete pair on the child ViewSet, or the request fails (`viewset.E268`) |
| a nested manage page | still requires its manage setting or group, and now also normal ancestry; see [GuardianManageView](#guardianmanageview) |

Access can change in both directions with the parent class: a user holding only an object grant on a core
parent loses access, a user holding only a model grant on it gains access. Nested Guardian create gains no
model-level `add_<model>` requirement in any mode. `GuardianViewSet.get_objects_for_user()` stays strict; see
[The ViewSet helper is always strict](#the-viewset-helper-is-always-strict).

### Parent-to-child collection links

`ChildContextButton` and child `CardAction` links to Guardian list/card collections check the immediate parent —
the exact parent object used to build their destination URL — with that parent's provider and fallback and the
collection's nearest Read key. For example, a user with `view` on Publisher A can open its detail/card page, but
if the Books child ViewSet declares
`AncestorPolicy(read=AncestorPermissions(nearest="change", higher="view"))`, its Books action is hidden or
disabled and that collection request returns 403. Grant `change` on Publisher A: the action becomes usable and
the collection returns 200, even with no visible Books. A grant on Publisher B does not authorize Publisher A's
link. Known higher ancestors are evaluated while rendering too, aligned to the destination's declared
ancestry. Unknown levels stay `None`, are not fetched, and cannot be filled by an object from another level.

This applies to the shipped `GuardianListViewPermissionRequired` and `GuardianCardListViewPermissionRequired`
and compatible queryset compositions. A legal `GuardianQuerysetMixin` composition without
`GuardianParentPermissionMixin` checks its declared immediate-parent policy and known higher ancestors,
including at Cancel to its nested list. By default, delegated lists call `cv_has_access(user, None)`,
so even an override of `cv_has_access` receives `None`. Override `cv_has_access_for_parent(user, parent_obj)`
to replace that check. Queryset filtering still requires a valid permission key, even if the override allows
the link. See
[Permission by parent](link_access.md#permission-by-parent).

For a `GuardianViewSet` parent, object/group grants count, and model-level parent permissions count only with
the parent's `AncestorPolicy(accept_global_perms=True)`; the target view's `cv_guardian_accept_global_perms`
does not apply to the parent. A core `ViewSet` parent is checked with its model permission. Active superusers
retain the existing parent permission behavior. Anonymous and inactive actors are denied for these nested
collection links. A parent with `provider="none"` skips only the parent permission check; actor handling, custom
access denials and the `cv_action_enabled` state check still apply. The parent gate runs first, then
own permission, then state with the supplied parent only if permission passed.
A child create link runs declared parent gates before its sole own permission hook, `cv_create_has_access`, followed
by state if allowed. The default hook deliberately repeats its bounded immediate-parent check. Its rendering
view is supplied only on the target's own ViewSet; cross-ViewSet calls supply `None`.

#### Hidden or disabled?

If the parent check fails, the target's [mode for `"permission"`](inaccessible_actions.md#a-mode-for-each-reason)
determines whether to hide or disable the action. If permission passes but `cv_action_enabled` returns `False`,
the mode for `"state"` applies. A disabled action carries the corresponding reason and has no usable URL.

The check reuses the parent without another parent-row fetch. When Guardian needs object grants, it caches
them on the Python user at the first lookup. Links and cards for the same parent can reuse those grants.
Different parents have separate cache entries. Each destination still checks permission before state
without another ancestry lookup.
See [Object grant lifetime](#object-grant-lifetime) for retained-user behavior, fresh normal requests
and independent filtering. The destination still authorizes each request.

#### Limits and configuration failures

Context/parent/sibling buttons, view-key and row/card actions, navbar items, the permission-only filter,
core/Guardian Cancel, bulk toolbar and every known-parent create consumer use the shared private check.
Parent gates precede own permission and
state; the filter never evaluates state.

[Generated breadcrumbs](breadcrumb.md#generated-link-access) use the private full check (`_link_access`)
for non-active container and object destinations, including their known higher gates. Both denial outcomes
keep the label with no built or resolved URL. Project prefixes and the active item are exempt. Each
destination decides independently over reused Guardian grants; the [user-object grant lifetime](#object-grant-lifetime)
is unchanged. Reached configuration errors and project hook exceptions propagate during construction.

General direct `cv_has_access(user, child)` calls, independent table columns and project link callbacks,
site menus, DataPanel/DataView and other off-page callers do not gain this check.
Supplying an explicit parent works for M2M rendering
without inferring ancestry or proving child membership; matching model types likewise does not establish a
parent relationship. Projects can opt-in to [check_link_access](link_access.md) for complete direct link
decisions; these independent consumers do not adopt it automatically. There is no public accessor for resolved ancestors.

Ordinary generated consumers still need known guard ancestry for nested targets; missing guard state denies
their links. Cancel retains its hook-based parent path, with higher ancestors only from guard state.
Breadcrumbs additionally supply their existing scoped label-loaded ancestors on direct builder calls;
guarded construction reuses the exact guard instances with zero additional ancestor-row reads. Direct
construction keeps one scoped read per required label ancestor and mismatch404, without access-only lookups.
These read budgets exclude permission SQL and project hook/label work.
With default policies, parent `view` without `change` hides child write links whose requests deny. Unknown
higher levels can still leave visible links whose requests deny. The
[parent-only non-create limitation](#parent-only-non-create-limitation) can instead hide an ordinary link whose
request allows. Cancel omits its own hook while retaining actor, ancestor and state checks.
For link evaluation only, request authorization responses and login redirects remain unchanged.

On supported direct requests, disabled top-level and nested queryset-only lists now return 403
when the request reaches state. This includes card lists.

A configuration error in the parent check — a required key missing from the parent's permission map, or
authorization records on another database than `default` — raises `ImproperlyConfigured` while the **hosting page renders its child action**, because this collection
rendering path invokes the parent helper. This configuration failure is preserved, not caught or converted to
hidden/disabled output.

### Built-in table links

`LinkChildColumn`, `LinkDetailColumn` and `UUIDLinkDetailColumn` check access by default
(`check_access=True`). A child collection uses the row as its immediate parent. Detail uses the row
as its own object. Each destination checks known ancestors and own permission before state, even
when another action has already loaded grants. Only the grants are reused. The
[parent-only non-create limitation](#parent-only-non-create-limitation) still applies.
The destination still authorizes each request. The framework checks parent membership for
nested ORM rows. If the child is a Resource, your
[Resource loader](resources.md#ancestor-authorization-of-a-resource-leaf) must restrict results
to the URL parent.

Filtering a list with `get_objects_for_user` does not populate the Python user's
`ObjectPermissionChecker`. Budget for the first check of each distinct visible row.
We measured two preloaded Publishers with warm metadata on Django 6.1.2 with django-tables2 3.0.1
and Django 4.2.30 with django-tables2 2.5.3, both using Guardian 3.5.2. The actor could view and
change only the first Publisher. The Books collection required change on its parent.

- With cold grants, the first column added one user and one group query per distinct Publisher,
  including the refused row. Detail and Books together added four queries in either order.
- Once a matching action had checked the same objects on the same Python user, the columns added
  zero extra queries. A repeat render also added none. Warm core model permissions added zero extra queries.

These figures exclude setup, filtering and project hooks. Setting
[`check_access=False` on a column](list_view.md#column-types) skips that column's checks and any
grant reads they would trigger. Other actions and columns still make their own decisions.

### Custom child-view compositions

Prefer the shipped `Guardian*ViewPermissionRequired` classes. `GuardianParentPermissionMixin` applies Guardian's
actor rules and runs the shared ancestor authorization of the URL ancestors; it does not replace authorization of
the child row or queryset. A custom nested object view must
also include `GuardianObjectPermissionMixin`, and a nested list/card view must include `GuardianQuerysetMixin`,
before the core view class in the inheritance list. For example:

```python
from crud_views.lib.views import UpdateViewPermissionRequired
from crud_views_guardian.lib.mixins import GuardianObjectPermissionMixin, GuardianParentPermissionMixin


class BookUpdateView(GuardianParentPermissionMixin, GuardianObjectPermissionMixin, UpdateViewPermissionRequired):
    cv_viewset = cv_book
    form_class = BookForm
```

System check `crud_views_guardian.E001` names a missing or unreachable companion mixin. An incomplete or incorrectly ordered nested composition also
raises `ImproperlyConfigured` at request dispatch and permission evaluation, before it can load or mutate child
rows. Nested create views keep their parent permission/state gate without requiring a child-object mixin.
Top-level views retain their existing permission delegation. Custom overrides must preserve cooperative `super()`
calls; the check does not prove that an application override enforces authorization.

## Bulk actions

The bulk toolbar shows an action to a user who holds the destination's **model permission**. Object grants play
no part while the list renders. They matter on submission, where `cv_bulk_has_permission` decides for each
selected record; implement it as shown below. A user with the model permission but no grant on the selected
records therefore sees the button and gets a review page where every record is blocked and only Cancel is
offered. A user who holds object grants but not the model permission does not see the button and cannot submit
the action. The source list itself is still filtered by its own Guardian queryset rules.

The default `BulkFormViewPermissionRequired.cv_bulk_has_permission(obj)` returns `True`; it does not add
an object permission check to endpoint admission and queryset scope. On a Guardian ViewSet,
`crud_views_guardian.W002` warns when a bulk destination inherits that default. Implement the application's
item policy explicitly; for example, extend your archive destination with an object check:

```python
class GuardianArchiveDocumentsView(ArchiveDocumentsView):
    def cv_bulk_has_permission(self, obj):
        return self.request.user.has_perm("documents.change_document", obj)
```

Use your app's permission codename. If `get_queryset()` already enforces the complete item policy,
silence the warning by adding `"crud_views_guardian.W002"` to `SILENCED_SYSTEM_CHECKS`.
The selection's ViewSet and parent scope still apply; related form choices require their own scope.
See [Bulk actions](bulk_actions.md#scope-and-permissions) for the full contract.

The warning is reported by Django's system checks: `manage.py check`, and management commands that run
the checks such as `runserver` and `migrate`. The manage page of a Guardian ViewSet does not list
`crud_views_guardian.W002`, so a clean manage page does not establish that the hook is implemented.

## Formset fragments

The AJAX request that adds a formset row runs the same gates as the editor page it belongs to. On a Guardian update
view, a user without the object permission, with a revoked grant, or whose action state is disabled gets 403 and no
row, so the row's choices are never rendered for them. A missing target, or a target under another URL parent, gets
404. See [The AJAX template endpoint](formsets.md#the-ajax-template-endpoint).

## Group Permissions

Guardian group permissions are respected by default (`use_groups=True`).

```python
from guardian.shortcuts import assign_perm

assign_perm(cv_author.permissions["view"], group, author_instance)
```

## Cascading Deletes with Per-Object Permissions

When `cv_show_related_objects = True` on a Guardian delete view, the related objects
list is filtered using per-object `view` permissions instead of model-level permissions:

- Objects the user has per-object `view` permission for: eligible for details within the display budget
- Objects the user lacks per-object `view` permission for: no labels or placeholders; existing aggregate counts remain

The same filter applies to the labels of protected objects (`on_delete=PROTECT`), the objects that block the
deletion. A protected object's label reaches the template only when the user holds `view` on that object, through an
object grant or a group grant. Labels of objects the user may not view are dropped before the template gets its
context, while the page still shows one generic "blocked" notice through `has_protected_objects`. The summary counts
are unchanged. See [Delete protection previews](delete_view.md#protected-objects).

Protected labels are plain text: selected `protected_objects` entries contain exactly `obj` and `url=None`,
regardless of `cv_link_related_objects`. No protected destination lookup or certification runs. Selected cascade
entries retain the existing optional URL hook and ordinary full-page navigation, including from a modal.

The effective Guardian/application filter runs before display selection. `CRUD_VIEWS_DELETE_PREVIEW_LIMIT` defaults
to 50; an unset `cv_delete_preview_limit` inherits it, including ordinary base-view inheritance of explicit values.
A positive integer caps the combined visible occurrences; explicit `None` means unlimited. Protected entries
consume slots first, then depth-first cascades, counting repeats and the root. Hidden ancestors are omitted and
their permitted children promoted. Full summary counts and application redaction remain independent of selection;
selected solo-root details still render with an empty summary. Actual visible overflow shows one
`delete_preview_truncated` notice, separate from `delete_preview_incomplete`; empty cascade details have no frame.
See [display configuration and diagnostics](delete_view.md#display-limit) for raw validation and runtime errors.

Hidden or beyond-cap blockers still prevent deletion and omit the whole form on pages and modals. The cap changes
neither per-object visibility/global fallback nor inspection, providers, authorization or write-time enforcement.
Complete inspection and filtering costs remain; unlimited mode adds all permitted presentation work. Neither
policy bounds total graph memory or total queries. See [attributed component costs](delete_view.md#collection-cost-and-overrides).

Each related/protected model uses guardian's own content type (`GUARDIAN_GET_CONTENT_TYPE`) and a bare
`view_<ct.model>` codename with that model as `klass`. The **delete view's** `cv_guardian_accept_global_perms` enables
the global grant `<ct.app_label>.view_<ct.model>` for labels, independently of access to the deletion target. With the
default concrete resolver, `PublisherProxy` labels consult `app.view_publisher`; `app.view_publisherproxy` alone
does not authorize them. With a polymorphic base-content-type resolver, `Car` labels consult `app.view_vehicle`.
Strict mode ignores global fallback; object/group grants remain effective without global permission. The removed
ViewSet key and the strict ViewSet helper play no part in this projection.

A model without a grantable view permission contributes no ordinary-user labels, without the former lookup
exceptions. Authenticated active superusers retain core-view visibility; inactive users remain denied. Auto-created
through tables are decided without any ContentType lookup or row write: only authenticated active superusers see
their rows. Their projection cache materializes **every PK in the through table**, including unrelated rows, once
per projection, rather than limiting the query to cascade candidates.

Registered Car ViewSets also use Guardian's selected type for inferred defaults: a valid `view_vehicle` grant
under the polymorphic-base resolver works in the strict helper, registered list and object views. Explicit
incompatible mappings still raise `guardian.exceptions.MixedContentTypeError`; see
[Configured content-type defaults](#configured-content-type-defaults). These named controls do not certify every
custom-PK/database-cast/collation combination or resolve the separate unclassified AUTH-06 review predicate.

`GuardianDeleteRelatedObjectsMixin` replaces the core model-level filter rather than adding to it. A custom
`cv_filter_related_objects` on a Guardian delete view should call `super()` (which applies the Guardian filter) and
narrow its result further, never re-run the core model-level filter after it or return the raw collection; see
[Custom related-object filters](delete_view.md#custom-related-object-filters).

```python
class PublisherDeleteView(CrispyViewMixin, GuardianDeleteViewPermissionRequired):
    form_class = CrispyDeleteForm
    cv_viewset = cv_publisher
    cv_show_related_objects = True
```

Performance: permitted PK sets are cached per `(model, using)` per projection, using bulk
`guardian.shortcuts.get_objects_for_user` filtering. This adds no large-cascade bound; core inspection still
materializes full rows for supported deletion paths even with previews disabled (see
[Collection cost and overrides](delete_view.md#collection-cost-and-overrides)).

### Delete-preview database topology

Candidate rows and their permission queryset are bound to each candidate's `_state.db`. Before ordinary, global,
superuser or through-row fast paths, projection requires the persisted actor to be on that alias, with User, Group,
Permission, ContentType, auth join tables, related-manager queries and configured Guardian user/group permission
tables routed there too. It does not substitute another actor having the same PK. The configured content type must
also belong to that alias; auto-created through rows continue to skip content-type lookup.

An unsupported topology yields no labels, preserving blocked state, completeness and aggregate counts. This is a
conservative display result, not a new authorization policy or general central-auth/multi-database support.
Configured anonymous-object display uses Guardian's resolved anonymous actor under the same checks. Cross-alias
global fallback with unrecognized custom auth backend paths is not certified and yields no labels. Recognized
ModelBackend/ObjectPermissionBackend routes and fresh same-alias actor state are required for that supported path;
request.user is not replaced.

The tested multi-database topology uses independent `default`/`shard` databases with colliding PKs, co-located actor,
auth tables and object/group grants, and request-local routing established before authentication/session middleware.
Positive object/group/global/active-superuser and through-row display is checked on both aliases; independent
misrouting and interleaved-request controls deny labels. Ordered-model sibling queries inside a custom delete method
must follow the same trusted routing. These tests do not promise arbitrary shared-auth schemas, backend SQL paths,
database casts/collations, or cross-database transactions. The broader AUTH-06 residual and Guardian precision
backstop remain unresolved; named integer/UUID/key tests and error characterizations do not close them.

## Working Example

See `examples/bootstrap5/guardian_demo/` for a complete working example. After running
migrations, use the seed management command to set up demo users and data:

```bash
python manage.py seed
```

This creates the `alice`, `bob`, and `developer` demo users. The developer is an active, regular account with
manage-group membership, model read permissions and explicit object read grants on seeded documents and notes,
including the document ancestors required for nested pages. It has no staff/superuser privileges or add/change/delete
grants. These grants cover seeded data; they do not automatically grant access to future objects.

Alice and Bob retain their ownership and shares on the seeded `Document` objects (see `guardian_demo/seed.py`):

| Document          | Owner | alice                | bob                  |
|-------------------|-------|----------------------|----------------------|
| Roadmap 2027      | alice | view, change, delete | —                    |
| Team Handbook     | alice | view, change, delete | view                 |
| Meeting Notes     | bob   | —                    | view, change, delete |
| Release Checklist | bob   | view, change         | view, change, delete |

The seed also creates notes under two documents. `Note` is a nested `GuardianViewSet` under `Document` (see
[Parent Viewsets](#parent-viewsets) above), and each note carries its own object grants:

| Document          | Note                                 | Author | alice                | bob                  |
|-------------------|--------------------------------------|--------|----------------------|----------------------|
| Team Handbook     | "Added the onboarding checklist."    | alice  | view, change, delete | view                 |
| Release Checklist | "Tag the release before publishing." | bob    | view                 | view, change, delete |
| Release Checklist | "Changelog reviewed."                | alice  | view, change, delete | view, change, delete |

Listing a document's notes needs `view` on the document and adding one needs `change` on it, so bob reads the
Team Handbook's notes but cannot add one.

## GuardianManageView

The [cv_manage_view command](manage.md#cv_manage_view) uses the configured Guardian manage builders without
browser admission gates. Object counts remain separate from global grants; direct User/Group holders differ from
the selected actor's effective grants. The helper's fixed strict/group policy retains Guardian's active-superuser
shortcut. Per-view `strict`, `global_fallback`, `not_applicable` codes describe its own policy independently of
ancestor providers. Exported synthetic `effective_policy` values use those same codes with source `effective`;
`guardian_mixin` retains ordered dotted class paths in English and German. A Resource nested below Guardian stays
kind `resource`, with global Resource grants and its ancestor provider described separately. Existing reached
database guards apply to no-actor inspection too. See [visibility and read boundaries](manage.md#actors-and-holder-visibility).

Guardian-enabled ViewSets provide an enhanced manage page at `/<prefix>/manage/`. Like core manage pages, it
requires an active, authenticated member of `CRUD_VIEWS_MANAGE_GROUP` (default `CRUD_VIEWS_MANAGE`), including
for staff and superusers. `CRUD_VIEWS_MANAGE_VIEWS_ENABLED="yes"` is the default and permits those members
regardless of `DEBUG`; `"no"` denies everyone, while `"debug_only"` additionally requires `DEBUG=True`.
By default, denied users see no manage action, even under the disabled-action presentation.
`GuardianManageView` inherits the core Manage link check. A nested `cv_has_access_for_parent` override
can replace its actor, enabled-mode and group checks. Call `super()` to keep them.
The direct URL still enforces the full policy. See [Manage diagnostics](settings.md#manage-diagnostics) for the explicit
`migrate` then `cv_manage_group` setup. The group-only command preserves grants and memberships; use Django admin
or application setup to assign memberships.

Core and Guardian share the [structured manage cards](manage.md). The **Permissions** matrix shows
**Access for: username (you)** first: effective model permissions and strict object counts including group grants.
Group and optional User rows show direct model/object grants, using Guardian's configured generic or direct-FK
grant models. Groups show member counts; active-superuser counts are always visible and names follow
`CRUD_VIEWS_MANAGE_SHOW_USERS` (default `False`). Users fold after 20 rows.

**Ancestor policy** shows setting and effective value, with an inherited marker, rather than a separate declared
column. The two parts describe this ViewSet as an ancestor and requests to this ViewSet. It is configuration
only, not an access result. **Hierarchy** supplies parent/child routes; links go upwards using current coordinates.

The compact **Guardian** card shows `get_objects_for_user` with its fixed strict policy:
`{"policy": "strict", "accept_global_perms": False, "use_groups": True}`. Strict excludes global model-permission
fallback and includes group grants; it retains Guardian's active-superuser all-object shortcut. It does not
mean an active superuser needs explicit object grants.

**Views** has closed disclosures, each with its real class, route, requirement and Guardian policy badge.
The expanded Guardian section includes `guardian_mixin` and the effective policy. The former separate
**Global permission fallback** table is replaced by these badges and rows:

| Effective policy | When |
|---|---|
| strict | the view has its own object gate or list filter (object or queryset mixin), and its flag is `False` |
| global fallback | the same, with the flag `True` |
| not applicable | the view never consults the flag: a plain or manage view, or a create view (top-level or nested); ancestors use the ancestor policy instead |

The values come from each view class, never from the ViewSet. `get_objects_for_user()` is independent of
these endpoint policies. Nested Guardian create describes its ancestor requirement; detail/update/delete
retain their own object gate in addition to ancestors.

A legacy template that overrides the manage page can still read `guardian_config.get_objects_for_user`, which
holds `{"policy": "strict", "accept_global_perms": False, "use_groups": True}`, and each `views.<key>.guardian_policy`
holds `global_fallback_applicable`, `cv_guardian_accept_global_perms` (`None` when not applicable) and
`effective_policy` (`"strict"`, `"global fallback"` or `"not applicable"`). The `guardian_config` key
`cv_guardian_accept_global_perms` is gone.

Manage-group membership is independent of ordinary model and object permissions. A **nested** manage page is a
Read endpoint and additionally passes normal ancestor authorization: membership does not bypass the ancestors,
and an ancestor grant does not bypass the manage mode, active-account requirement or group membership.

The actor row defaults to the signed-in account. To inspect Alice's results, use [cv_access](manage.md#cv_access)
or enable the default-off [Access check](manage.md#access-check) card. A successful this-ViewSet selection replaces
only that actor row, retaining strict helper counts; the endpoint being traced may separately accept global
fallback and show more objects. Signing in as Alice with temporary manage-group membership remains a fallback
for project request context. Selecting Alice in the card never impersonates her.

### Interpreting access traces

An admitted Guardian list reports **sees n of m objects**, including zero; actor, ancestor and state failures can
still deny admission. Nested Guardian creates report parent-only authorization and parent state, with no own
child add permission. Inactive actors are denied by protected Guardian gates; plain unprotected views can behave
differently. See [diagnostic limits](manage.md#diagnostic-limits) before interpreting allowed as submit authority.

The [list count boundary](manage.md#list-count-boundary) is before context-time parent scoping: the total is the
pre-Guardian queryset and visible is the final returned queryset. An override omitting the parent filter can
report more rows than the page renders. Default ViewSet querysets already scope to their parent. Separately,
the later nested-list database configuration check is not evaluated because the page is not built; count changes
do not repair or execute that check. Project overrides have only [custom method boundaries](manage.md#custom-method-boundaries)
observed; the reported callable is not proof of an inner denial source.

Stock cards consume `manage_permissions`, `manage_views`, `manage_guardian` and the shared prepared context.
Legacy getter overrides affect only the legacy keys. The unchanged
`crud_views/snippets/guardian/config_table.html` is retained for explicit old project includes with
`guardian_config`, but is no longer included by stock templates. See the
[full contracts and compatibility include](theme.md#structured-manage-contracts) before migrating an override.

GuardianManageView is wired automatically by `GuardianViewSet.register()` — no manual configuration required.

### Customizing the Manage View Class

To use a custom manage view class for a specific viewset, set `manage_view_class` to a dotted import path:

```python
from crud_views_guardian.lib.viewset import GuardianViewSet


class MyCustomGuardianManageView(GuardianManageView):
    template_name = "myapp/custom_guardian_manage.html"


cv_author = GuardianViewSet(
    model=Author,
    name="author",
    manage_view_class="myapp.views.MyCustomGuardianManageView",
)
```

To apply a custom class globally to all guardian viewsets, set in `settings.py`:

```python
CRUD_VIEWS_GUARDIAN_MANAGE_VIEW_CLASS = "myapp.views.MyCustomGuardianManageView"
```

The per-viewset `manage_view_class` field takes priority over the global setting.

Custom subclasses inherit the default manage authorization. If an application overrides authorization methods,
it remains responsible for enforcing the intended mode, actor, membership and ancestor policy.

For plain `ViewSet` (non-guardian), the equivalent is:

```python
CRUD_VIEWS_MANAGE_VIEW_CLASS = "myapp.views.MyCustomManageView"
```

---

> To disable an action the user *is* permitted to perform, based on object state
> (e.g. a locked/open parent), see [Conditionally disabling an action](action_enabled.md).
