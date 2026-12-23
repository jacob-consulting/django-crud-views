# Permissions and access

Alice can edit documents in one project and has guest access to another. How do you show her
the right links and protect the documents when she follows a bookmark or submits an old form?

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

### When the form is already open

Alice opens a draft for editing. Bob publishes it before she submits her new title.
The POST checks the current state again, returns 403 and leaves the published title intact.
The check takes no row lock. It cannot prevent another change between the check and the write.
