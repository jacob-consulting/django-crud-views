# Permissions and access

<style>
/* Let readers compare each request sequence with its view family in the Read the Docs theme. */
#permissions-and-access ~ .wy-table-responsive :is(th, td, code) {
    white-space: normal;
}
#permissions-and-access ~ .wy-table-responsive td:has(code) {
    min-width: 9.5rem;
}
#permissions-and-access ~ .wy-table-responsive code {
    overflow-wrap: anywhere;
    font-size: 12px;
}
</style>

Alice can edit documents in one project and has guest access to another. How do you show her
the right links and protect the documents when she follows a bookmark or submits an old form?

Follow the [Projects and Documents example](#projects-and-documents) or see
[what happens when the form is already open](#when-the-form-is-already-open).

## Choose a view base

| Question | Plain | PermissionRequired | Guardian |
| --- | --- | --- | --- |
| Example | `UpdateView` | `UpdateViewPermissionRequired` | `GuardianUpdateViewPermissionRequired` |
| Who controls the destination? | Your application | Django permissions | django-guardian grants and the view policy |
| Typical use | Project roles or membership | Add, view, change and delete permissions | Individual grants and filtered lists |
| Built-in model permission check | None for the endpoint | Yes | Depends on the operation and configuration |
| Built-in object permission check | No | No | Yes on object views |
| Can I add a project request check? | Yes | Yes | Yes |
| Do configured ancestor checks apply? | Yes | Yes | Yes |
| Does action state apply to requests? | Yes | Yes | Yes |
| Additional permission dependency | None | None | `django-guardian` |

A plain view uses a base such as `ListView`, `UpdateView` or `ActionView`. Your application supplies
the endpoint permission rule. You can use your own authorization mixins. The framework still checks
configured ancestors and verifies that a nested object belongs to its parent.

Choose a `PermissionRequired` base when Django model permissions fit. Add `cv_check_request()` for an
extra restriction. Choose Guardian for grants on individual objects. Permission to open a list is a
separate decision from which rows `GuardianQuerysetMixin` lets the user see. An allowed list can be empty.

## Choose a hook

**Permission** asks who may edit a document. **State** asks whether the document can still be edited.
An editor can edit a draft. Publishing it disables editing even for the editor.

| Decision | Hook | Link rendering | Direct request |
| --- | --- | --- | --- |
| Offer an object or top-level collection link? | `cv_has_access(cls, user, obj=None)` | Yes | Only if your code calls it |
| Offer a nested collection link for this parent? | `cv_has_access_for_parent(cls, user, parent_obj)` | Yes | Only if your code calls it |
| Allow this request under application rules? | `cv_check_request(self)` | No | Yes |
| Does the action still apply? | `cv_action_enabled(cls, user, obj=None)` | Yes on full checks | Yes on supported action requests |

The two link permission hooks and `cv_action_enabled` are class methods. The request check is an instance
method with access to `self.request`. A full link check asks permission before state. A permission-only
check skips state. `check_link_access()` uses the objects you supply and never dispatches the destination.
Hiding or disabling a link leaves the URL reachable. Enforce the rule on the request as well.

For a nested collection, `cv_has_access_for_parent` receives the supplied immediate parent after the earlier
gates pass. By default it calls `cv_has_access(user, None)`. An override replaces that destination permission
decision. Call `super().cv_has_access_for_parent(user, parent_obj)` to require the inherited rule too.
Nested Guardian creates use `cv_create_has_access(user, rendering_view, parent_obj)` for their own permission.
See [Permission by parent](link_access.md#permission-by-parent) for the full link contract and exceptions.

## Projects and Documents

Alice is an editor in project A and a guest in project B. Both projects appear on her project list.
Only A should offer **Documents**. Assume the ancestor checks pass for both projects throughout this example.

| Operation | Guest | Member | Editor | Project manager |
| --- | --- | --- | --- | --- |
| View project | Yes | Yes | Yes | Yes |
| List documents | No | Yes | Yes | Yes |
| View document | No | Yes | Yes | Yes |
| Create document | No | No | Yes | Yes |
| Edit document | No | No | Yes | Yes |
| Delete document | No | No | No | Yes |

These are the roles for a draft. Publication blocks editing and deletion for every role.

### Define the business rules

Each `ProjectMembership` records a `user`, `project` and `role`. A project manager has the stored role
`"manager"`. Each document has a `project` foreign key, a `title` and a Boolean `published` field.
Keep role checks in application functions so views and services can share them. Publication is a separate rule.

```python
# permissions.py
from .models import ProjectMembership


def has_project_role(user, project_id, *roles):
    if not user.is_authenticated or not user.is_active:
        return False

    return ProjectMembership.objects.filter(
        user=user,
        project_id=project_id,
        role__in=roles,
    ).exists()


def can_open_documents(user, project):
    return has_project_role(user, project.pk, "member", "editor", "manager")


def can_create_document(user, project):
    return has_project_role(user, project.pk, "editor", "manager")


def can_edit_document(user, document):
    return has_project_role(user, document.project_id, "editor", "manager")


def can_delete_document(user, document):
    return has_project_role(user, document.project_id, "manager")
```

Anonymous and inactive users fail before the query. Each call that reaches `exists()` costs one query.
A page with several actions per row can repeat that query for every action on every row. Plan how to
supply memberships efficiently for large lists. Using `document.project_id` avoids loading the related project
just to read its key.

### Protect the nested collection

In `viewsets.py` the application defines `cv_document` nested under the Project ViewSet.
`DocumentForm` in `forms.py` exposes only `title`. The project comes from the URL and publication
is a separate operation. Keep both fields out of the form.

Use the same rule twice. For the link, check the project supplied by the row. For the request,
check the parent resolved from the URL after ancestor admission.

```python
# views.py
from django.core.exceptions import PermissionDenied

from crud_views.lib.views import ListView, UpdateView

from .forms import DocumentForm
from .permissions import can_edit_document, can_open_documents
from .viewsets import cv_document


class DocumentList(ListView):
    cv_viewset = cv_document

    @classmethod
    def cv_has_access_for_parent(cls, user, parent_obj):
        return can_open_documents(user, parent_obj)

    def cv_check_request(self):
        if not can_open_documents(self.request.user, self.cv_get_parent_object()):
            raise PermissionDenied
```

A checked `LinkChildColumn` on the project list now offers **Documents** for A. Alice can open that list.
She sees no link for B. If she enters B's list URL directly, `cv_check_request()` denies access with 403.
The request uses the parent the guard already resolved. You can enforce this rule once without overriding
`dispatch()` or repeating it in every handler.

### Protect an individual document

The list has a parent but no document of its own. An update acts on a specific document. Continue in
`views.py` and use the document in both methods. Alice's editor role in A gives her no rights in B.

```python
class DocumentUpdate(UpdateView):
    cv_viewset = cv_document
    form_class = DocumentForm

    @classmethod
    def cv_has_access(cls, user, obj=None):
        return obj is not None and can_edit_document(user, obj)

    def cv_check_request(self):
        document = self.cv_get_action_object()
        if not can_edit_document(self.request.user, document):
            raise PermissionDenied
```

Protect each destination you expose. On detail, require `can_open_documents` for the document's project.
On create, use `can_create_document` with the supplied parent for the link and the resolved parent for the
request. Put `CreateViewParentMixin` before `CreateView` to assign that parent on save. On delete, require
`can_delete_document` for the document on both paths. Only a manager can delete a draft.

### Disable editing after publication

Add this class method inside `DocumentUpdate`. Use the same state rule on delete alongside its
manager-only permission check.

```python
@classmethod
def cv_action_enabled(cls, user, obj=None):
    return obj is not None and not obj.published
```

The framework checks state independently of `cv_check_request()`. It checks the Edit control when
rendering the list and checks the current document on a direct GET or POST. With the default hide
policy and a valid form, the outcomes are as follows.

| User and document | Edit control | Direct GET | Direct POST |
| --- | --- | --- | --- |
| Member, draft | Hidden | 403 | 403 |
| Editor, draft | Visible | Opens the form | Saves the edit |
| Editor, published | Hidden | 403 | 403 |
| Project manager, published | Hidden | 403 | 403 |

An editor opening the draft can incur three document reads. The project check loads the document,
the state check loads it again and the handler fetches it for the form. The role check adds one
membership query. These counts exclude ancestor checks and rendering.

With [`cv_inaccessible_actions="disable"`](inaccessible_actions.md) on the destination, the unavailable
control appears as a disabled button without a URL. Its `data-cv-disabled` value is `permission` for the
member and `state` for the editor of a published document. Direct requests still receive 403.
The destination may also declare a mapping that gives a mode for each refusal reason, see
[A mode for each reason](inaccessible_actions.md#a-mode-for-each-reason).

### When the form is already open

Alice opens a draft for editing. Bob publishes it before she submits her new title.
The POST checks the current state again, returns 403 and leaves the published title intact.
The check takes no row lock. It cannot prevent another change between the check and the write.

## Request authorization

`CrudView` supplies this default instance method. It adds no permission requirement.

```python
def cv_check_request(self) -> HttpResponse | None:
    return None
```

* Return `None` to continue. Return an HTTP response to stop and send it to the client.
  A Boolean is invalid.
* Raise `PermissionDenied` for 403 or `Http404` for 404. Other exceptions propagate.
* In a cooperative override, `return super().cv_check_request()` on success to preserve the next check
  and any response it returns.

The hook runs once when reached, even on a modal request. Earlier denials and login redirects can skip it.
Use `self.request` and keep checks free of writes and other side effects. An access trace can execute the
hook through real dispatch with a stub handler.

A plain view protected only by this method still reports `kind="none"` from `cv_get_requirement()`.
Manage and configuration reports need an explicit description of a custom gate. A static description
cannot decide whether a particular request will pass.

## Order by view family

Read the table after applicable actor and ancestor checks. A refusal stops the chain.
**Project check** means `cv_check_request()` and **state** means `cv_action_enabled()`.
The order applies to supported requests, including card lists, forms, actions and modal views.

| View family | Order on an admitted, supported request |
| --- | --- |
| Plain view | Project check → state → handler |
| Core `PermissionRequired`, including the built-in bulk destination | `has_permission()` checks model permission then state → project check → handler. Bulk row eligibility checks still apply separately. |
| Guardian object view | Project check → handler. Each `get_object()` checks object permission then state, including a lookup inside the project check. |
| Nested Guardian collection using the parent mixin, including nested create | Parent admission and state on the resolved parent → project check → handler |
| Top-level Guardian list or nested queryset-only Guardian list | Project check → state on `None` or the resolved immediate parent respectively → handler with existing row filtering |
| Top-level Guardian create using core permission checks | Model permission and state → project check → handler |

On a plain view, returning `None` without calling `super()` still leaves the framework state check in place.
A state refusal on a plain view or queryset-only Guardian list raises `PermissionDenied` (403).
The same applies to a top-level Guardian list. Request authorization never calls the link permission
hooks automatically.

Keep the existing checks when customizing core or Guardian views. Replacing core `has_permission()` without
delegating to `super()` skips its model permission and state checks. Bypassing Guardian `get_object()` skips
that lookup's object permission and state checks. Dispatch adds no replacement in either case.

On a Guardian object view, ancestor admission grants no right to see the child. An early project response
can disclose whether a document exists before object authorization. Avoid responses that distinguish objects
until an authorized lookup has run. If the project check calls `cv_get_action_object()` and the handler later
calls `get_object()`, Guardian checks each lookup independently.

### Which object does the check receive?

| Destination | `cv_get_action_object()` and the usual state argument |
| --- | --- |
| Object view, such as update or delete | The scoped object from `get_object()` |
| Nested collection, such as list or create | The immediate parent |
| Top-level collection | `None` |

Use `cv_get_action_object()` because the handler may not have set `self.object` yet. A missing object or
one outside the requested parent can produce 404 before state. The project check, state and handler may
each read the object afresh. Plain views and Guardian lists that check state in shared dispatch skip the
unchanged always-true default and any lookup solely for it. Inherited overrides still run.

Use `cv_get_parent_object()` in `cv_check_request()` when you need the parent specifically.
Before `super().dispatch()` the helper can fall back to an unguarded lookup by primary key.
Wait until the guard admits the request.

For nested collection state in shared dispatch, `cv_get_action_object()` calls the overridable
`cv_get_parent_object()`. The default reuses the admitted parent. `GuardianParentPermissionMixin`
takes the resolved parent directly for its earlier state check, bypassing helper overrides.

### Which HTTP methods reach the check?

With earlier checks satisfied, `cv_check_request()` still runs once for `OPTIONS` and unsupported methods.
Shared dispatch skips its new state check in both cases. If the hook continues, `OPTIONS` keeps
its `Allow` header, GET on a POST-only `ActionView` returns 405 and `DeleteView` rejects HTTP DELETE
with 405. A delete requires a validated POST. Earlier model and state checks, redirects, 403s and 404s
keep their precedence. An unsupported method can reach project code and grants no right to write.

## Practical recipes

Choose one alternative at a time. Replace the indicated class or method in `views.py` and keep the
imports from the example. Register only one view per operation on the ViewSet.

### Keep Django permissions and add a project rule

Replace `DocumentUpdate` with this permission-required version. A user needs both Django's
`change_document` permission and an editor or manager role. The inherited link check comes from
`super()`. On a request Django's permission check and the publication check run before the project
rule. Returning the result of `super().cv_check_request()` preserves other project checks.

```python
from crud_views.lib.views import UpdateViewPermissionRequired


class DocumentUpdate(UpdateViewPermissionRequired):
    cv_viewset = cv_document
    form_class = DocumentForm

    @classmethod
    def cv_has_access(cls, user, obj=None):
        if obj is None or not super().cv_has_access(user, obj):
            return False
        return can_edit_document(user, obj)

    def cv_check_request(self):
        if not can_edit_document(self.request.user, self.cv_get_action_object()):
            raise PermissionDenied
        return super().cv_check_request()

    @classmethod
    def cv_action_enabled(cls, user, obj=None):
        return obj is not None and not obj.published
```

### Share identical link and request permission rules

If your plain object views use identical rules for links and requests, you can define this mixin
in your application. Put it before `UpdateView` so its method runs. Replace the original `DocumentUpdate`
with the class below.

```python
class ObjectPermissionMixin:
    def cv_check_request(self):
        obj = self.cv_get_action_object()
        if not self.cv_has_access(self.request.user, obj):
            raise PermissionDenied
        return super().cv_check_request()


class DocumentUpdate(ObjectPermissionMixin, UpdateView):
    cv_viewset = cv_document
    form_class = DocumentForm

    @classmethod
    def cv_has_access(cls, user, obj=None):
        return obj is not None and can_edit_document(user, obj)

    @classmethod
    def cv_action_enabled(cls, user, obj=None):
        return obj is not None and not obj.published
```

This mixin explicitly calls `cv_has_access`. The framework still handles state.
Keep collection checks explicit. A nested collection can have a parent as its action object
while `cv_has_access` expects `None`.

### Return 404 for a project refusal

To conceal a document from someone outside the editing roles, replace `cv_check_request` on the plain
`DocumentUpdate`. Add the import at module level and put the method inside the class. Keep the link
and publication rules.

```python
from django.http import Http404


def cv_check_request(self):
    if not can_edit_document(self.request.user, self.cv_get_action_object()):
        raise Http404
    return super().cv_check_request()
```

This changes only the project's refusal. Earlier framework responses keep their status.
An editor who passes the project check still receives 403 for a published document.

### Return a custom response

To send guests back to the project list, replace `cv_check_request` on `DocumentList`. Keep its link
rule. Add the import at module level and put the method inside the class. The application supplies
the URL name `project-list`.

```python
from django.shortcuts import redirect


def cv_check_request(self):
    if not can_open_documents(self.request.user, self.cv_get_parent_object()):
        return redirect("project-list")
    return super().cv_check_request()
```

The client receives the redirect. The `cv_access` diagnostic reports `error` with
`UnsupportedTraceResponse` for this unrecognized redirect. See [Diagnostic limits](manage.md#diagnostic-limits).

## Where does a new rule belong?

| What changes? | Where to put the rule |
| --- | --- |
| A member becomes an editor | Share the permission function between the link and request hooks. |
| A draft becomes published | Use `cv_action_enabled` for state on both paths. |
| A request needs a redirect or another specific response | Return it from `cv_check_request`. |

## Further reading

* [Link access](link_access.md) describes the checks on supplied objects.
* [Conditionally disabling an action](action_enabled.md) covers state rules.
* [Nested ViewSets](nested.md) explains ancestor authorization and child membership.
* [Guardian](guardian.md) covers individual grants and list filtering.
* [Request lifecycle](request_lifecycle.md) explains validation, transactions and callbacks.
* [Access check](manage.md#access-check) shows how to trace a decision.
