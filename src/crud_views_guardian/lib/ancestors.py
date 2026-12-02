"""
Guardian ancestor provider (phase 06.18).

A ``GuardianViewSet`` checked as an *ancestor* of a nested request is a strict object-permission gate: the shared
engine (``crud_views.lib.ancestors``) resolves the ancestor object and the required permission string from this
ancestor's own permission map (Guardian's configured content-type semantics), then calls this provider through
``GuardianViewSet._ancestor_has_permission``.

* An inactive authenticated actor is denied before any shortcut (superuser, model fallback, checker query).
* With the ancestor's own ``AncestorPolicy.accept_global_perms``, the required *model* permission is accepted as an
  alternative (``user.has_perm(permission)`` without an object — Django's ``ModelBackend`` answers nothing once an
  object is passed). The endpoint view's ``cv_guardian_accept_global_perms`` is never consulted here.
* Otherwise a direct or group object grant on the resolved ancestor (Guardian's ``ObjectPermissionChecker``;
  active superusers keep Guardian's superuser semantics).

Before this provider runs, the engine has validated the gate's authorization records — the actor, Django's auth
tables and the grant tables of ``_guardian_grant_tables`` — on the default database
(``ancestor_db._check_nested_auth``), so neither a cached vocabulary nor a superuser or fallback shortcut can
answer from another database.

The checker belongs to the supplied Python user object and shares its loaded grants across own and ancestor
checks. Normal requests receive fresh users/checkers, so a revoked grant takes effect on the next request.
Retaining a user beyond a request also retains its loaded grants; each destination still evaluates its own rules.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from django.utils.translation import gettext as _

from crud_views.lib.access_trace import _object_identity, get_recorder
from crud_views_guardian.lib.permissions import _get_guardian_checker

if TYPE_CHECKING:
    from django.db.models import Model

    from crud_views.lib.view import CrudView
    from crud_views_guardian.lib.viewset import GuardianViewSet


def _guardian_grant_tables(model: type[Model]) -> list[type[Model]]:
    """Guardian's object-grant tables for ``model`` (used by ``ancestor_db._check_nested_auth``): the configured
    generic user/group grant models and every enabled direct grant model of ``model``. Read from metadata, like
    ``GuardianDeleteRelatedObjectsMixin``'s route check: no content type is resolved."""
    from guardian.models import GroupObjectPermissionBase, UserObjectPermissionBase
    from guardian.utils import get_group_obj_perms_model, get_user_obj_perms_model

    tables = [get_user_obj_perms_model(), get_group_obj_perms_model()]
    for field in model._meta.get_fields():
        table = field.related_model if field.auto_created and (field.one_to_many or field.one_to_one) else None
        if (
            table is not None
            and issubclass(table, (UserObjectPermissionBase, GroupObjectPermissionBase))
            and getattr(table, "enabled", True)
            and not table.objects.is_generic()
        ):
            tables.append(table)
    return tables


def _request_checker(view: CrudView | None, user):
    """Keep the ancestor adapter's view/user call shape; grants belong to the supplied user identity.

    The ancestor provider passes its real view (or None for links), but the shared checker intentionally
    outlives individual views on that user. A rendering view must not select a different grant cache.
    """
    return _get_guardian_checker(user)


def _guardian_ancestor_has_permission(
    viewset: GuardianViewSet, user, permission: str, obj: Model, *, view: CrudView | None
) -> bool:
    """Whether ``user`` satisfies the Guardian ancestor gate ``permission`` on the resolved ancestor ``obj``."""
    from crud_views_guardian.lib.mixins import _guardian_grant_how, _guardian_inactive_actor

    how = None
    if not getattr(user, "is_authenticated", False) or _guardian_inactive_actor(user):
        allowed = False
    elif viewset.ancestor_policy.accept_global_perms and user.has_perm(permission):
        allowed = True
        how = _guardian_grant_how(user, "model fallback")
    else:
        allowed = _request_checker(view, user).has_perm(permission, obj)
        if allowed:
            how = _guardian_grant_how(user, "object grant")
    recorder = get_recorder()
    if recorder is not None:
        recorder.record(
            view if view is not None else object(),
            "object_grant",
            viewset=viewset.name,
            object=_object_identity(obj),
            permission=permission,
            provider="guardian",
            source="ancestor_policy.accept_global_perms",
            result="passed" if allowed else "denied",
            how=how,
            message=_("model fallback enabled: %(enabled)s") % {"enabled": viewset.ancestor_policy.accept_global_perms},
        )
    return allowed
