"""Match supplied entity coordinates, without loading objects or inferring relationships.

Database aliases remain distinct (including primary/replica reads). Inheritance PK
coordinates are compared as supplied, never translated. Independent URL mounts with
the same ViewSet/object/declared ancestry are the same entity scope in this experiment.
"""

from django.db.models import Model

from crud_views.lib.ancestors import _resolved_ancestor, _walk_ancestors
from crud_views.lib.resource import Resource
from crud_views.lib.viewset import ViewSet


def _object_identity(viewset, obj):
    """Two bounded cases: saved compatible ORM rows and concrete Resource type/PK."""
    if isinstance(obj, Model) and not viewset.is_resource:
        declared_model = viewset.model._meta.concrete_model
        if not isinstance(obj, declared_model) or obj.pk is None or obj._state.adding:
            return None
        return id(viewset), declared_model, obj.pk, obj._state.db
    if isinstance(obj, Resource) and viewset.is_resource:
        if not isinstance(obj, viewset.model) or obj.pk is None:
            return None
        return id(viewset), type(obj), obj.pk
    return None


def current_location(context):
    """Current ViewSet followed by declared ancestors, retaining unknown slots."""
    view = context.view
    viewset = getattr(view, "cv_viewset", None)
    if not isinstance(viewset, ViewSet):
        return ()
    obj = getattr(view, "object", None) if getattr(view, "cv_object", False) else None
    return (
        (viewset, _object_identity(viewset, obj)),
        *(
            (ancestor, _object_identity(ancestor, _resolved_ancestor(view, ancestor.name)))
            for _, ancestor in _walk_ancestors(viewset)
        ),
    )


def _scope(viewset, known_ancestors):
    identities = []
    for index, (_, ancestor) in enumerate(_walk_ancestors(viewset)):
        obj = known_ancestors[index] if index < len(known_ancestors) else None
        identity = _object_identity(ancestor, obj)
        if identity is None:
            return None
        identities.append(identity)
    return tuple(identities)


def crud_activity(node, viewset, target, location):
    """Return (current entity, collection section) within the complete declared scope."""
    scope = _scope(viewset, node.known_ancestors)
    if scope is None:
        return False, False
    for index, (current_viewset, current_object) in enumerate(location):
        if current_viewset is not viewset:
            continue
        current_scope = tuple(identity for _, identity in location[index + 1 :])
        if any(identity is None for identity in current_scope) or current_scope != scope:
            return False, False
        if not target.cv_object:
            return False, True
        identity = _object_identity(viewset, node.obj)
        return index == 0 and identity is not None and identity == current_object, False
    return False, False
