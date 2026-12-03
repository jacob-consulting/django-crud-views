"""Measure first-build ancestor rows separately from permission SQL and memoization."""

import json
import re
from collections import Counter
from unittest.mock import Mock

import pytest
from django.db import connection
from django.db.models.query import QuerySet
from django.http import Http404
from django.test import Client
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from crud_views.lib import breadcrumb as breadcrumb_module
from crud_views.lib.ancestors import _resolved_ancestor
from crud_views.lib.link_access import _link_access
from tests.test1 import test_breadcrumb_access as access
from tests.test1.app.models import Book, Publisher
from tests.test1.test_ancestor_authorization import isolated_routes
from tests.test1.test_breadcrumb import make_view

breadcrumb_world = access.breadcrumb_world


def _sql_counts(queries):
    """Attribute the outer SELECT, not tables mentioned only by permission joins."""
    counts = Counter(book=0, publisher=0, note=0, permission=0, content_type=0, other=0)
    categories = {
        "app_book": "book",
        "app_publisher": "publisher",
        "app_booknote": "note",
        "auth_permission": "permission",
        "django_content_type": "content_type",
    }
    for query in queries:
        table = re.search(r'\bFROM\s+"?(\w+)"?', query["sql"], re.IGNORECASE)
        counts[categories.get(table[1].lower(), "other") if table else "other"] += 1
    return dict(counts)


def _input_spies(monkeypatch, host):
    checks = Mock(wraps=_link_access)
    monkeypatch.setattr(breadcrumb_module, "_link_access", checks)
    labels = []
    original_label = host.cv_breadcrumb_object_label

    def label(view, obj):
        labels.append(obj)
        return original_label(view, obj)

    monkeypatch.setattr(host, "cv_breadcrumb_object_label", label)
    return checks, labels


def _assert_inputs(ns, view, book, publisher, checks, labels):
    expected = [
        (ns.NoteList, None, (book, publisher), view),
        (ns.BookDetail, book, (publisher,), None),
        (ns.BookList, None, (publisher,), None),
        (ns.PublisherDetail, publisher, (), None),
        (ns.PublisherList, None, (), None),
    ]
    if view.cv_key == "update":
        expected.insert(0, (ns.NoteDetail, view.object, (book, publisher), view))
    assert len(checks.call_args_list) == len(expected)
    for call, (target, own, ancestors, rendering_view) in zip(checks.call_args_list, expected, strict=True):
        assert call.args[0] is target
        assert call.args[1] is view.request.user
        assert call.args[2] is own
        assert len(call.args[3]) == len(ancestors)
        assert all(actual is wanted for actual, wanted in zip(call.args[3], ancestors, strict=True))
        assert call.kwargs["rendering_view"] is rendering_view
    assert len(labels) == 3
    assert all(actual is wanted for actual, wanted in zip(labels, (view.object, book, publisher), strict=True))


@pytest.mark.django_db
def test_first_guarded_build_has_no_ancestor_reads(breadcrumb_world, monkeypatch, record_property):
    world = breadcrumb_world
    with isolated_routes(access.nested_breadcrumb_routes) as ns:
        checks, labels = _input_spies(monkeypatch, ns.NoteDetail)
        builds = []
        original = ns.NoteDetail.cv_breadcrumb_get

        def first_build(view):
            assert not hasattr(view, "_cv_breadcrumb_cache")
            assert hasattr(view, "_cv_ancestor_state")
            with CaptureQueriesContext(connection) as queries:
                trail = original(view)
            builds.append((view, trail, list(queries.captured_queries)))
            return trail

        monkeypatch.setattr(ns.NoteDetail, "cv_breadcrumb_get", first_build)
        client = Client()
        client.force_login(world.actor)
        response = client.get(reverse(ns.note.get_router_name("detail"), kwargs=access.note_kwargs(ns, world)))
        assert response.status_code == 200
        assert len(builds) == 1
        view, trail, queries = builds[0]
        assert view is response.context["view"]
        assert trail is response.context["cv_breadcrumb"]
        book, publisher = _resolved_ancestor(view, ns.book.name), _resolved_ancestor(view, ns.pub.name)
        _assert_inputs(ns, view, book, publisher, checks, labels)
        counts = _sql_counts(queries)
        assert counts["book"] == counts["publisher"] == counts["note"] == 0
        record_property(
            "first_guarded_build",
            json.dumps(
                {
                    "builds": len(builds),
                    "cache_present_before_build": False,
                    "queries": counts,
                    "checks": checks.call_count,
                    "label_calls": len(labels),
                    "guard_label_check_identities": True,
                    "sql": [query["sql"] for query in queries],
                },
                sort_keys=True,
            ),
        )


@pytest.mark.django_db
def test_direct_builder_reuses_scoped_label_objects(breadcrumb_world, monkeypatch, record_property):
    world = breadcrumb_world
    with isolated_routes(access.nested_breadcrumb_routes) as ns:
        view = make_view(ns.NoteUpdate, "/note/edit/", world.note, user=world.actor, **access.note_kwargs(ns, world))
        assert not hasattr(view, "_cv_ancestor_state")
        assert not hasattr(view, "_cv_breadcrumb_cache")
        checks, labels = _input_spies(monkeypatch, ns.NoteUpdate)
        loaded = []
        original_get = QuerySet.get

        def get(queryset, *args, **kwargs):
            obj = original_get(queryset, *args, **kwargs)
            if queryset.model in (Book, Publisher):
                loaded.append(obj)
            return obj

        monkeypatch.setattr(QuerySet, "get", get)
        with CaptureQueriesContext(connection) as queries:
            trail = view.cv_breadcrumb()
        assert not hasattr(view, "_cv_ancestor_state")
        assert len(loaded) == 2
        book, publisher = loaded
        assert isinstance(book, Book)
        assert isinstance(publisher, Publisher)
        _assert_inputs(ns, view, book, publisher, checks, labels)
        counts = _sql_counts(queries)
        assert counts["book"] == counts["publisher"] == 1
        assert counts["note"] == 0
        book_sql = [query["sql"] for query in queries if 'FROM "app_book"' in query["sql"]]
        assert len(book_sql) == 1
        assert f'"app_book"."publisher_id" = {world.pub.pk}' in book_sql[0]
        assert f'"app_book"."id" = {world.book.pk}' in book_sql[0]
        assert trail.items[3].title == world.book.title
        assert trail.items[5].title == world.note.note
        record_property(
            "direct_scoped_build",
            json.dumps(
                {
                    "queries": counts,
                    "checks": checks.call_count,
                    "label_calls": len(labels),
                    "loaded_label_check_identities": True,
                    "book_scoped_to_publisher": True,
                    "sql": [query["sql"] for query in queries],
                },
                sort_keys=True,
            ),
        )


@pytest.mark.django_db
def test_direct_builder_mismatch_never_labels_foreign_book(breadcrumb_world, monkeypatch):
    world = breadcrumb_world
    other = Publisher.objects.create(name="Other House")
    with isolated_routes(access.nested_breadcrumb_routes) as ns:
        kwargs = access.note_kwargs(ns, world)
        kwargs[ns.book.parent.get_pk_name()] = other.pk
        view = make_view(ns.NoteUpdate, "/note/edit/", world.note, user=world.actor, **kwargs)
        checks, labels = _input_spies(monkeypatch, ns.NoteUpdate)
        with pytest.raises(Http404):
            view.cv_breadcrumb()
        assert labels == []
        checks.assert_not_called()
        assert not hasattr(view, "_cv_breadcrumb_cache")


@pytest.mark.django_db
@pytest.mark.parametrize("guarded", [True, False], ids=["guarded", "direct"])
def test_breadcrumb_repeat_is_memoized(breadcrumb_world, monkeypatch, record_property, guarded):
    world = breadcrumb_world
    with isolated_routes(access.nested_breadcrumb_routes) as ns:
        checks, labels = _input_spies(monkeypatch, ns.NoteDetail)
        if guarded:
            client = Client()
            client.force_login(world.actor)
            response = client.get(reverse(ns.note.get_router_name("detail"), kwargs=access.note_kwargs(ns, world)))
            assert response.status_code == 200
            view, first = response.context["view"], response.context["cv_breadcrumb"]
        else:
            view = make_view(ns.NoteDetail, "/note/", world.note, user=world.actor, **access.note_kwargs(ns, world))
            assert not hasattr(view, "_cv_ancestor_state")
            first = view.cv_breadcrumb()
        assert checks.call_count == 5
        assert len(labels) == 3
        checks.reset_mock()
        labels.clear()
        with CaptureQueriesContext(connection) as queries:
            repeated = view.cv_breadcrumb()
        assert repeated is first
        assert len(queries) == 0
        checks.assert_not_called()
        assert labels == []
        record_property(
            "memoized_repeat",
            json.dumps({"guarded": guarded, "same_breadcrumb": repeated is first, "queries": 0, "checks": 0}),
        )
