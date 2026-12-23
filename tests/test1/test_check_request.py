"""Destination checks observed through real routes, independently of access-trace deduplication."""

from contextlib import contextmanager

import pytest
from django.http import HttpResponse

from crud_views.lib.ancestors import _resolved_parent
from crud_views.lib.views import ActionView, ListViewPermissionRequired
from crud_views.lib.viewset import AncestorPermissions, AncestorPolicy, ParentViewSet, ViewSet
from crud_views_guardian.lib.mixins import GuardianParentPermissionMixin, GuardianQuerysetMixin
from crud_views_guardian.lib.views import GuardianListViewPermissionRequired
from crud_views_guardian.lib.viewset import GuardianViewSet
from tests.test1.app.models import Book, Publisher
from tests.test1.test_ancestor_authorization import _client, _url, _user, isolated_routes

pytestmark = pytest.mark.django_db


@pytest.fixture
def book():
    return Book.objects.create(title="Original", publisher=Publisher.objects.create(name="Publisher"))


@contextmanager
def book_route(base, book, *, nested=False, guardian=False, provider=None):
    """Register one destination, optionally under the book's publisher."""

    def build(sfx):
        coords = {"pk": book.pk} if base.cv_object else {}
        parents = []
        options = {}
        if nested:
            pub = ViewSet(model=Publisher, name=f"requestpub{sfx}", ancestor_policy=AncestorPolicy(provider=provider))
            parents.append(pub)
            coords[pub.name + "_pk"] = book.publisher_id
            options["parent"] = ParentViewSet(name=pub.name, attribute="publisher")
            if base.cv_key in ("act", "form", "batch"):
                pair = AncestorPermissions(nearest="change", higher="view")
                options["ancestor_policy"] = AncestorPolicy(actions={base.cv_key: pair})
        viewset_cls = GuardianViewSet if guardian else ViewSet
        books = viewset_cls(model=Book, name=f"requestbook{sfx}", **options)

        class Destination(base):
            cv_viewset = books
            cv_context_actions = []
            cv_list_actions = []

            def get_success_url(self):
                return "/done/"

        return (Destination, coords), [*parents, books]

    with isolated_routes(build) as (view, coords):
        yield view, _url(view.cv_viewset, view.cv_key, **coords)


@pytest.mark.parametrize("enabled", [False, True], ids=["disabled", "enabled"])
def test_plain_action_dispatch(book, enabled):
    actor = _user("editor", (Publisher, "change"))
    events = []

    class Act(ActionView):
        cv_key = cv_path = "act"
        cv_action_messages = False

        def _cv_ancestor_guard(self):
            response = super()._cv_ancestor_guard()
            assert response is None and _resolved_parent(self) == book.publisher
            events.append("guard")
            return response

        def cv_check_request(self):
            events.append("hook")
            assert self.cv_get_parent_object() is _resolved_parent(self)
            # A project may allow the request without calling super().
            return None

        @classmethod
        def cv_has_access(cls, user, obj=None):
            pytest.fail("Link permission consulted on dispatch")

        @classmethod
        def cv_has_access_for_parent(cls, user, parent_obj):
            pytest.fail("Parent link permission consulted on dispatch")

        @classmethod
        def cv_action_enabled(cls, user, obj):
            assert user == actor and obj == book
            events.append("state")
            return enabled

        def post(self, *args, **kwargs):
            events.append("handler")
            return super().post(*args, **kwargs)

        def action(self, context):
            events.append("action")
            self.object.title = "Saved"
            self.object.save(update_fields=["title"])
            return True

    with book_route(Act, book, nested=True) as (_, url):
        response = _client(actor).post(url)
    book.refresh_from_db()
    assert (response.status_code, book.title) == ((302, "Saved") if enabled else (403, "Original"))
    assert events == ["guard", "hook", "state"] + (["handler", "action"] if enabled else [])
    if enabled:
        assert response.url == "/done/"


class QuerysetFirstList(GuardianQuerysetMixin, GuardianParentPermissionMixin, ListViewPermissionRequired):
    pass


@pytest.mark.parametrize(
    "nested, enabled, expected",
    [
        (False, False, ["hook", "state"]),
        (True, True, ["state", "hook", "handler"]),
        (True, False, ["state"]),
    ],
)
def test_guardian_state_ownership(book, nested, enabled, expected):
    actor = _user("reader", (Publisher, "view"))
    events, targets, parents = [], [], []
    base = QuerysetFirstList if nested else GuardianListViewPermissionRequired

    class Books(base):
        def _guardian_check_parent_state(self, user):
            parents.append(_resolved_parent(self))
            return super()._guardian_check_parent_state(user)

        @classmethod
        def cv_action_enabled(cls, user, obj):
            assert user == actor
            events.append("state")
            targets.append(obj)
            return enabled

        def cv_check_request(self):
            events.append("hook")

        def get(self, *args, **kwargs):
            events.append("handler")
            return HttpResponse()

        def get_queryset(self):
            pytest.fail("No row filtering before the handler")

    with book_route(Books, book, nested=nested, guardian=True) as (_, url):
        response = _client(actor).get(url)
    assert response.status_code == (200 if enabled else 403)
    assert events == expected
    assert targets == [book.publisher if nested else None]
    if nested:
        assert targets[0] is parents[0]
