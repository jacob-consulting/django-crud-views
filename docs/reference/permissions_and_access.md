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
