"""Generated breadcrumbs decide each registered destination before URL resolution."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from django.contrib.auth.models import Permission, User
from django.test import Client
from django.urls import reverse
from lxml import html

from crud_views.lib import breadcrumb as breadcrumb_module
from crud_views.lib.ancestors import _resolved_ancestor
from crud_views.lib.breadcrumb import CrudViewBreadcrumbMixin
from crud_views.lib.link_access import _link_access
from crud_views.lib.views import DetailViewPermissionRequired, ListViewPermissionRequired
from crud_views.lib.viewset import ParentViewSet, ViewSet
from tests.test1.app.models import Book, BookNote, Publisher
from tests.test1.test_ancestor_authorization import isolated_routes


def nested_breadcrumb_routes(suffix):
    """Small permission-required chain, shared by request and builder regressions."""
    pub = ViewSet(model=Publisher, name=f"bcaccesspub{suffix}")
    book = ViewSet(model=Book, name=f"bcaccessbook{suffix}", parent=ParentViewSet(name=pub.name, attribute="publisher"))
    note = ViewSet(model=BookNote, name=f"bcaccessnote{suffix}", parent=ParentViewSet(name=book.name, attribute="book"))

    class PublisherList(CrudViewBreadcrumbMixin, ListViewPermissionRequired):
        cv_viewset = pub
        cv_list_actions = []
        cv_context_actions = []

    class PublisherDetail(CrudViewBreadcrumbMixin, DetailViewPermissionRequired):
        cv_viewset = pub
        cv_context_actions = []

    class BookList(CrudViewBreadcrumbMixin, ListViewPermissionRequired):
        cv_viewset = book
        cv_list_actions = []
        cv_context_actions = []

    class BookDetail(CrudViewBreadcrumbMixin, DetailViewPermissionRequired):
        cv_viewset = book
        cv_context_actions = []

    class NoteList(CrudViewBreadcrumbMixin, ListViewPermissionRequired):
        cv_viewset = note
        cv_list_actions = []
        cv_context_actions = []

    class NoteDetail(CrudViewBreadcrumbMixin, DetailViewPermissionRequired):
        cv_viewset = note
        cv_context_actions = []

    return SimpleNamespace(
        pub=pub,
        book=book,
        note=note,
        PublisherList=PublisherList,
        PublisherDetail=PublisherDetail,
        BookList=BookList,
        BookDetail=BookDetail,
        NoteList=NoteList,
        NoteDetail=NoteDetail,
    ), [pub, book, note]


@pytest.fixture
def breadcrumb_world(db):
    pub = Publisher.objects.create(name="Penguin")
    book = Book.objects.create(title="A Wizard of Earthsea", publisher=pub)
    note = BookNote.objects.create(book=book, note="First note")
    actor = User.objects.create_user(username="breadcrumb-reader")
    actor.user_permissions.add(
        *Permission.objects.filter(codename__in=("view_publisher", "view_book", "view_booknote"))
    )
    return SimpleNamespace(pub=pub, book=book, note=note, actor=actor)


def note_kwargs(ns, world):
    return {
        ns.book.parent.get_pk_name(): world.pub.pk,
        ns.note.parent.get_pk_name(): world.book.pk,
        "pk": world.note.pk,
    }


@pytest.mark.django_db
def test_guarded_ancestor_destination_tracer(breadcrumb_world, monkeypatch):
    world = breadcrumb_world
    with isolated_routes(nested_breadcrumb_routes) as ns:
        state = Mock(return_value=False)
        monkeypatch.setattr(ns.BookDetail, "cv_action_enabled", state)
        check = Mock(wraps=_link_access)
        # Before the builder adopts the checker this spy is deliberately unused.
        monkeypatch.setattr(breadcrumb_module, "_link_access", check, raising=False)
        labels = []
        original_label = CrudViewBreadcrumbMixin.cv_breadcrumb_object_label

        def label(view, obj):
            labels.append(obj)
            return original_label(view, obj)

        monkeypatch.setattr(ns.NoteDetail, "cv_breadcrumb_object_label", label)
        client = Client()
        client.force_login(world.actor)
        response = client.get(reverse(ns.note.get_router_name("detail"), kwargs=note_kwargs(ns, world)))
        assert response.status_code == 200
        view = response.context["view"]
        trail = response.context["cv_breadcrumb"]
        destination = reverse(
            ns.book.get_router_name("detail"),
            kwargs={ns.book.parent.get_pk_name(): world.pub.pk, "pk": world.book.pk},
        )
        assert client.get(destination).status_code == 403
        item = trail.items[3]
        assert item.title == world.book.title
        assert item.url_name is None
        assert item.args == () and item.kwargs == {}
        assert trail.resolve_items()[3] == {"title": world.book.title, "url": None}
        nav = html.fromstring(response.content).xpath('//nav[@aria-label="breadcrumb"]')[0]
        assert not nav.xpath(".//a[@href=$url]", url=destination)
        assert [node.text_content().strip() for node in nav.xpath(".//li")] == [
            "Publishers",
            "Penguin",
            "Books",
            world.book.title,
            "Book notes",
            "First note",
        ]
        assert len(nav.xpath('.//*[@aria-current="page"]')) == 1
        assert nav.xpath('.//*[@aria-current="page"]')[0].text_content().strip() == "First note"
        book = _resolved_ancestor(view, ns.book.name)
        pub = _resolved_ancestor(view, ns.pub.name)
        assert any(obj is book for obj in labels)
        assert any(obj is pub for obj in labels)
        calls = [call for call in check.call_args_list if call.args[0] is ns.BookDetail]
        assert len(calls) == 1
        call = calls[0]
        assert call.args[1] is view.request.user
        assert call.args[2] is book
        assert len(call.args[3]) == 1 and call.args[3][0] is pub
        assert call.kwargs == {"rendering_view": None}
