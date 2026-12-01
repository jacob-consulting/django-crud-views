"""Current entity, exact destination and declared collection scope are separate flags."""

from copy import copy
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from django.contrib.auth.models import User
from django.db import connection, router
from django.test import RequestFactory
from django.test.utils import CaptureQueriesContext
from django.urls import resolve, reverse

from crud_views.experimental.navigation import Navigation, NavigationContext, NavNode
from crud_views.lib.ancestors import _AncestorState
from crud_views.lib.resource import Resource, ResourceViewMixin
from crud_views.lib.views import CreateView, DetailView, ListView, UpdateView
from crud_views.lib.viewset import AncestorPolicy, ParentViewSet, ViewSet
from tests.test1.app.models import Author, Book, BookNote, Car, Publisher, Truck, Vehicle
from tests.test1.test_ancestor_authorization import isolated_routes


class Row(Resource):
    pk: str | None


class OtherRow(Row):
    pass


@pytest.fixture
def world(db):
    def build(suffix):
        def viewset(name, model, parent=None):
            return ViewSet(
                name=f"identity{name}{suffix}",
                model=model,
                parent=ParentViewSet(name=parent.name, pk_name=f"{name}_parent_pk") if parent else None,
                ancestor_policy=AncestorPolicy(provider="none"),
            )

        owner = viewset("owner", Publisher)
        other_owner = viewset("otherowner", Publisher)
        book = viewset("book", Book, owner)
        note = viewset("note", BookNote, book)
        vehicle = viewset("vehicle", Vehicle, owner)
        car = viewset("car", Car)
        resource = viewset("resource", Row, vehicle)
        author = viewset("author", Author)
        all_vs = [owner, other_owner, book, note, vehicle, car, resource, author]
        for vs in all_vs:
            for base in (DetailView, UpdateView, ListView, CreateView):
                bases = (ResourceViewMixin, base) if vs.is_resource else (base,)
                type(f"{vs.name}{base.__name__}", bases, {"cv_viewset": vs, "cv_context_actions": []})
            type(
                f"{vs.name}Review",
                (vs.get_view_class("detail"),),
                {
                    "cv_viewset": vs,
                    "cv_key": "review",
                    "cv_path": "review",
                },
            )
            _ = vs.permissions
        return SimpleNamespace(
            owner=owner,
            other_owner=other_owner,
            book=book,
            note=note,
            vehicle=vehicle,
            car=car,
            resource=resource,
            author=author,
        ), all_vs

    with isolated_routes(build) as ns:
        ns.publisher = Publisher.objects.create(name="Owner")
        ns.other_publisher = Publisher.objects.create(name="Other owner")
        ns.book_obj = Book.objects.create(title="Book", publisher=ns.publisher)
        ns.note_obj = BookNote.objects.create(note="Note", book=ns.book_obj)
        ns.car_obj = Car.objects.create(name="Car")
        ns.base_obj = Vehicle.objects.non_polymorphic().get(pk=ns.car_obj.pk)
        ns.other_car = Car.objects.create(name="Other car")
        yield ns


def node_for(vs, obj=None, known=(), *, key=None, id="entity", **kwargs):
    return NavNode(
        id=id,
        label=id,
        viewset=vs,
        key=key or ("detail" if obj is not None else "list"),
        obj=obj,
        known_ancestors=known,
        **kwargs,
    )


def view_context(vs, obj=None, known=(), *, key="detail", resolver="present", path=None):
    target = vs.get_view_class(key)
    kwargs = {
        edge.get_pk_name(): ancestor.pk
        for (edge, _), ancestor in zip(vs_chain(vs), known, strict=False)
        if ancestor is not None
    }
    if target.cv_object:
        kwargs[vs.pk_name] = obj.pk
    url = path or reverse(vs.get_router_name(key), kwargs=kwargs)
    request = RequestFactory().get(url)
    request.user = User(is_superuser=True, is_active=True)
    if resolver != "absent":
        request.resolver_match = resolve(url) if resolver == "present" else None
    view = target()
    view.setup(request, **kwargs)
    view.object = obj
    view._cv_ancestor_state = _AncestorState(objects=tuple(known))
    return NavigationContext(request=request, view=view)


def vs_chain(vs):
    from crud_views.lib.ancestors import _walk_ancestors

    return _walk_ancestors(vs)


def flags(result):
    return result.active, result.active_ancestor, result.current_page


def resolved(nodes, context):
    return Navigation(items=nodes).resolve(context).nodes


@pytest.mark.parametrize("key", ["detail", "update", "review"])
def test_saved_reloaded_entity_active_across_actions(world, key):
    current = Book.objects.get(pk=world.book_obj.pk)
    owner = Publisher.objects.get(pk=world.publisher.pk)
    ctx = view_context(world.book, current, (owner,), key=key)
    node = node_for(world.book, world.book_obj, (world.publisher,))
    with CaptureQueriesContext(connection) as queries:
        tree = resolved([NavNode(id="root", label="Root", children=[node])], ctx)
    assert flags(tree[0].children[0]) == (True, False, key == "detail")
    assert flags(tree[0]) == (False, True, False)
    assert tree[0].children[0].id == "entity"
    assert len(queries) == 0


@pytest.mark.parametrize("key", ["detail", "update", "review"])
@pytest.mark.parametrize("reverse_representations", [False, True])
def test_saved_vehicle_car_same_row_matches_declared_vehicle(world, key, reverse_representations, monkeypatch):
    node_obj, current_obj = (world.car_obj, world.base_obj)
    if reverse_representations:
        node_obj, current_obj = current_obj, node_obj
    ctx = view_context(world.vehicle, current_obj, (world.publisher,), key=key)
    node = node_for(world.vehicle, node_obj, (world.publisher,))
    monkeypatch.setattr(router, "db_for_read", Mock(side_effect=AssertionError("identity routed a read")))
    with CaptureQueriesContext(connection) as queries:
        tree = resolved([NavNode(id="root", label="Root", children=[node])], ctx)
    assert flags(tree[0].children[0]) == (True, False, key == "detail")
    assert tree[0].active_ancestor
    assert len(queries) == 0


@pytest.mark.parametrize("reverse_representations", [False, True])
@pytest.mark.parametrize("key", ["detail", "update", "review"])
def test_saved_vehicle_car_ancestor_slot_and_descendant_section(world, reverse_representations, key, monkeypatch):
    node_parent, current_parent = world.car_obj, world.base_obj
    if reverse_representations:
        node_parent, current_parent = current_parent, node_parent
    ctx = view_context(world.resource, Row(pk="same"), (current_parent, world.publisher), key=key)
    nodes = [
        node_for(world.vehicle, known=(world.publisher,), id="vehicles"),
        node_for(world.resource, known=(node_parent, world.publisher), id="rows"),
        node_for(world.resource, Row(pk="same"), (node_parent, world.publisher), id="row"),
    ]
    monkeypatch.setattr(router, "db_for_read", Mock(side_effect=AssertionError("identity routed a read")))
    with CaptureQueriesContext(connection) as queries:
        tree = resolved([NavNode(id="root", label="Root", children=nodes)], ctx)
    assert flags(tree[0].children[0]) == (False, True, False)
    assert flags(tree[0].children[1]) == (False, True, False)
    assert flags(tree[0].children[2]) == (True, False, key == "detail")
    assert tree[0].active_ancestor
    assert len(queries) == 0


@pytest.mark.parametrize("difference", ["pk", "viewset", "alias", "higher", "missing", "unsaved-parent"])
def test_entity_and_sections_require_complete_declared_scope(world, difference):
    obj = BookNote.objects.get(pk=world.note_obj.pk)
    known = [world.book_obj, world.publisher]
    if difference == "pk":
        obj.pk += 1
    elif difference == "alias":
        obj._state.db = "replica"
    elif difference == "higher":
        known[1] = world.other_publisher
    elif difference == "missing":
        known[1] = None
    elif difference == "unsaved-parent":
        known[0] = Book(pk=world.book_obj.pk, publisher_id=world.publisher.pk)
    ctx = view_context(world.note, world.note_obj, (world.book_obj, world.publisher), key="review")
    ctx.view.object = obj
    ctx.view._cv_ancestor_state = _AncestorState(objects=tuple(known))
    if difference == "viewset":
        ctx.view.cv_viewset = world.other_owner
        ctx.view.object = world.publisher
        ctx.view._cv_ancestor_state = _AncestorState(objects=())
    nodes = [
        node_for(world.note, world.note_obj, (world.book_obj, world.publisher)),
        node_for(world.note, known=(world.book_obj, world.publisher), id="section"),
    ]
    tree = resolved(nodes, ctx)
    assert not tree[0].active
    assert tree[1].active_ancestor is (difference in {"pk", "alias"})


@pytest.mark.parametrize("kind", ["other-row", "vehicle-base", "truck", "alias"])
def test_declared_model_compatibility_and_pk_alias_negatives(world, kind):
    current = {
        "other-row": world.other_car,
        "vehicle-base": world.base_obj,
        "truck": Truck(pk=world.car_obj.pk),
        "alias": copy(world.car_obj),
    }[kind]
    if kind == "truck":
        current._state.adding = False
        current._state.db = "default"
    if kind == "alias":
        current._state = copy(current._state)
        current._state.db = "replica"
    ctx = view_context(world.car, world.car_obj)
    ctx.view.object = current
    with CaptureQueriesContext(connection) as queries:
        result = resolved([node_for(world.car, world.car_obj)], ctx)[0]
    assert result.active is False
    assert len(queries) == 0


@pytest.mark.parametrize("difference", ["type", "pk", "higher", "missing", "parent-alias", "parent-pk"])
def test_resource_identity_and_ancestor_negatives(world, difference):
    current = OtherRow(pk="same") if difference == "type" else Row(pk="other" if difference == "pk" else "same")
    known = [world.base_obj, world.publisher]
    if difference == "higher":
        known[1] = world.other_publisher
    elif difference == "missing":
        known[1] = None
    elif difference == "parent-alias":
        known[0] = Vehicle.objects.non_polymorphic().get(pk=world.car_obj.pk)
        known[0]._state.db = "replica"
    elif difference == "parent-pk":
        known[0] = world.other_car
    ctx = view_context(world.resource, current, (world.base_obj, world.publisher), key="review")
    ctx.view._cv_ancestor_state = _AncestorState(objects=tuple(known))
    nodes = [
        node_for(world.resource, Row(pk="same"), (world.car_obj, world.publisher)),
        node_for(world.resource, known=(world.car_obj, world.publisher), id="section"),
    ]
    with CaptureQueriesContext(connection) as queries:
        tree = resolved(nodes, ctx)
    assert not tree[0].active
    assert tree[1].active_ancestor is (difference in {"type", "pk"})
    assert len(queries) == 0


@pytest.mark.parametrize("kind", ["list", "invalid-create", "unsaved", "uuid", "none"])
def test_non_object_and_unsaved_current_instances_do_not_select_entities(world, kind):
    vs, obj = world.owner, world.publisher
    current = obj
    key = "detail"
    if kind == "list":
        key = "list"
    elif kind == "invalid-create":
        key = "create"
    elif kind == "unsaved":
        current = Publisher(pk=obj.pk, name="Unsaved")
    elif kind == "uuid":
        vs = world.author
        current = Author(first_name="Unsaved UUID")
        obj = Author(pk=current.pk)
    elif kind == "none":
        current = None
    ctx = view_context(vs, obj, key=key)
    ctx.view.object = current
    tree = resolved([node_for(vs, obj), node_for(vs, id="section")], ctx)
    assert tree[0].active is False
    assert tree[1].active_ancestor is True


@pytest.mark.parametrize("resolver", ["absent", "none"])
def test_missing_resolver_metadata_keeps_literal_and_crud_scope_independent(world, resolver, monkeypatch):
    ctx = view_context(world.book, world.book_obj, (world.publisher,), resolver=resolver)
    url = ctx.request.path_info
    nodes = [
        NavNode(
            id="named",
            label="Named",
            url_name=world.book.get_router_name("detail"),
            url_kwargs={"pk": str(world.book_obj.pk), "book_parent_pk": str(world.publisher.pk)},
        ),
        NavNode(id="literal", label="Literal", url=url),
        NavNode(id="descendant", label="Descendant", url=url + "child/"),
        node_for(world.book, world.book_obj, (world.publisher,)),
        node_for(world.owner, id="section"),
    ]
    forbidden = Mock(side_effect=AssertionError("Resolved current path without resolver metadata"))
    monkeypatch.setattr("crud_views.experimental.navigation._routes.resolve", forbidden)
    with CaptureQueriesContext(connection) as queries:
        tree = resolved(nodes, ctx)
    assert [flags(node) for node in tree] == [
        (False, False, False),
        (True, False, True),
        (False, False, False),
        (True, False, False),
        (False, True, False),
    ]
    forbidden.assert_not_called()
    assert len(queries) == 0


def test_only_retained_paths_propagate_and_no_match_selects_nothing(world, monkeypatch):
    ctx = view_context(world.owner, world.publisher, key="review")
    nodes = [
        NavNode(id="unrelated", label="Unrelated", children=[node_for(world.other_owner, world.publisher)]),
        NavNode(id="matched", label="Matched", children=[node_for(world.owner, world.publisher, id="current")]),
    ]
    tree = resolved(nodes, ctx)
    assert not tree[0].active_ancestor
    assert tree[1].active_ancestor
    monkeypatch.setattr(world.owner.get_view_class("detail"), "cv_action_enabled", lambda *args: False)
    tree = resolved(nodes, ctx)
    assert [node.id for node in tree] == ["unrelated"]
    assert not tree[0].active_ancestor
    assert not tree[0].children[0].active


def test_collection_current_page_is_separate_from_section_and_no_view_is_inactive(world):
    ctx = view_context(world.owner, key="list")
    node = node_for(world.owner)
    assert flags(resolved([node], ctx)[0]) == (False, True, True)
    ctx.view = None
    assert flags(resolved([node], ctx)[0]) == (False, False, True)


def test_denied_update_preserves_allowed_descendant_without_detail_fallback(world, monkeypatch):
    monkeypatch.setattr(world.owner.get_view_class("update"), "cv_action_enabled", lambda *args: False)
    ctx = view_context(world.owner, world.publisher)
    node = node_for(
        world.owner, world.publisher, key="update", children=[NavNode(id="help", label="Help", url="/help/")]
    )
    result = Navigation(items=[node]).resolve(ctx)
    assert result.nodes[0].url is None
    assert result.nodes[0].children[0].url == "/help/"
    assert reverse(world.owner.get_router_name("detail"), kwargs={"pk": world.publisher.pk}) not in str(
        result.to_data()
    )


def test_missing_supplied_higher_scope_never_becomes_a_wildcard(world):
    ctx = view_context(world.note, world.note_obj, (world.book_obj, world.publisher), key="review")
    nodes = [
        node_for(world.note, world.note_obj, (world.book_obj, None), url_kwargs={"book_parent_pk": world.publisher.pk}),
        node_for(world.note, known=(world.book_obj,), id="section", url_kwargs={"book_parent_pk": world.publisher.pk}),
    ]
    with CaptureQueriesContext(connection) as queries:
        tree = resolved(nodes, ctx)
    assert [flags(node) for node in tree] == [(False, False, False), (False, False, False)]
    assert len(queries) == 0


def test_unknown_current_ancestors_are_not_inferred_from_objects_or_root(world):
    ctx = view_context(world.book, world.book_obj, (world.publisher,), key="review")
    del ctx.view._cv_ancestor_state
    ctx.root = world.publisher
    ctx.known_ancestors = (world.publisher,)
    with CaptureQueriesContext(connection) as queries:
        tree = resolved(
            [
                node_for(world.book, world.book_obj, (world.publisher,)),
                node_for(world.book, known=(world.publisher,), id="section"),
            ],
            ctx,
        )
    assert [flags(node) for node in tree] == [(False, False, False), (False, False, False)]
    assert len(queries) == 0


def test_unsaved_source_and_resource_without_pk_do_not_match(world):
    ctx = view_context(world.owner, world.publisher)
    source = Publisher(pk=world.publisher.pk)
    assert not resolved([node_for(world.owner, source)], ctx)[0].active
    ctx = view_context(world.resource, Row(pk="same"), (world.car_obj, world.publisher))
    ctx.view.object = Row(pk=None)
    assert not resolved([node_for(world.resource, Row(pk="same"), (world.car_obj, world.publisher))], ctx)[0].active
