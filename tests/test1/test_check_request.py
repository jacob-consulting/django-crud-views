"""Destination checks observed through real routes, independently of access-trace deduplication."""

from contextlib import contextmanager, suppress
from pathlib import Path

import pytest
from django import forms
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied
from django.db import connection
from django.http import Http404, HttpResponse
from django.test import RequestFactory, override_settings
from django.test.utils import CaptureQueriesContext
from django.views.generic import View
from guardian.shortcuts import assign_perm

from crud_views.lib import views
from crud_views.lib.ancestors import _resolved_parent
from crud_views.lib.settings import crud_views_settings
from crud_views.lib.view import CrudView
from crud_views.lib.view.cancel import navigation_params
from crud_views.lib.views import ActionView, ListViewPermissionRequired
from crud_views.lib.viewset import AncestorPermissions, AncestorPolicy, ParentViewSet, ViewSet
from crud_views_guardian.lib import views as guardian
from crud_views_guardian.lib.mixins import GuardianParentPermissionMixin, GuardianQuerysetMixin
from crud_views_guardian.lib.views import GuardianListViewPermissionRequired
from crud_views_guardian.lib.viewset import GuardianViewSet
from tests.test1.app.models import Book, Publisher
from tests.test1.test_ancestor_authorization import _client, _url, _user, isolated_routes
from tests.test1.test_bulk_flow import review_data
from tests.test1.test_bulk_scope import post_selection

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


def observe(monkeypatch, owner, name, events, label):
    """Observe entry while keeping the original instance method, including its return value."""
    original = getattr(owner, name)

    def spy(self, *args, **kwargs):
        events.append(label)
        return original(self, *args, **kwargs)

    monkeypatch.setattr(owner, name, spy)


class TitleForm(forms.Form):
    title = forms.CharField()


def matrix_cases(family, bases):
    for operation, base in bases.items():
        for depth in ("top", "nested"):
            for verb in ("get", "post"):
                if hasattr(base, verb):
                    yield pytest.param(
                        base, operation, depth == "nested", verb, id=f"{family}-{depth}-{operation}-{verb}"
                    )


def exercise_destination(monkeypatch, book, actor, base, operation, nested, verb, events):
    """Exercise inherited handlers and writes, excluding template link checks."""
    bases = (views.CreateViewParentMixin, base) if nested and operation == "create" else (base,)
    targets = []
    modal = operation == "form" and nested

    class Page(*bases):
        if operation in ("form", "batch", "act"):
            cv_key = cv_path = operation
        if operation in ("form", "batch"):
            form_class = TitleForm
        if operation in ("create", "update"):
            fields = ["title", "publisher"] if operation == "create" and not nested else ["title"]
        cv_action_messages = False
        cv_modal = modal

        def action(self, context):
            self.object.title = "Saved"
            self.object.save(update_fields=["title"])
            return True

        def render_to_response(self, context, **kwargs):
            return HttpResponse()

        @classmethod
        def cv_action_enabled(cls, user, obj):
            assert user == actor
            events.append("state")
            targets.append(obj)
            return True

        def cv_check_request(self):
            events.append("hook")
            assert _resolved_parent(self) == (book.publisher if nested else None)
            if targets and nested and not self.cv_object:
                assert targets[0] is _resolved_parent(self)
            if operation == "list":
                assert self.request._cv_cancel_restored
                assert self.request.GET.dict() == {"page": "1"}
            return super().cv_check_request()

    guardian_create = base is guardian.GuardianCreateViewPermissionRequired
    with book_route(Page, book, nested=nested, guardian=guardian_create) as (view, url):
        observe(monkeypatch, view, verb, events, "handler")
        observe(monkeypatch, view, "cv_get_atomic", events, "transaction")
        client = _client(actor)
        if verb == "post":
            observe(monkeypatch, view, "action" if operation == "act" else "cv_form_valid", events, "write")
            headers = {"X-CV-Modal": "true"} if modal else {}
            response = client.post(url, {"title": "Saved", "publisher": book.publisher_id}, headers=headers)
            assert response.status_code == (204 if modal else 302)
            assert response["X-CV-Redirect" if modal else "Location"] == "/done/"
        else:
            data = {navigation_params()[2]: "1", "page": "1"} if operation == "list" else {}
            assert client.get(url, data).status_code == 200
    assert targets == [book if base.cv_object else book.publisher if nested else None]
    if verb == "post":
        if operation == "delete":
            assert not Book.objects.filter(pk=book.pk).exists()
        elif operation in ("create", "update", "act"):
            saved = Book.objects.get(title="Saved", publisher=book.publisher)
            assert (saved.pk != book.pk) == (operation == "create")


PLAIN = {
    "list": views.ListView,
    "card": views.CardListView,
    "detail": views.DetailView,
    "act": ActionView,
    "create": views.CreateView,
    "update": views.UpdateView,
    "delete": views.DeleteView,
    "form": views.CustomFormView,
    "batch": views.CustomFormNoObjectView,
}


@pytest.mark.parametrize("base, operation, nested, verb", list(matrix_cases("plain", PLAIN)))
def test_plain_dispatch_matrix(monkeypatch, book, base, operation, nested, verb):
    actor = _user("editor", (Publisher, "view"), (Publisher, "change"))
    events = []
    exercise_destination(monkeypatch, book, actor, base, operation, nested, verb, events)
    assert events == ["hook", "state", "handler"] + (["transaction", "write"] if verb == "post" else [])


def unregistered_collection(actor):
    events = []

    class Collection(CrudView, View):
        cv_object = False
        cv_viewset = None

        def cv_check_request(self):
            events.append("hook")

        def cv_get_parent_object(self):
            pytest.fail("No parent on this view")

        @classmethod
        def cv_action_enabled(cls, user, obj):
            assert user is actor and obj is None
            events.append("state")
            return False

        def get(self, request):
            pytest.fail("Disabled collection reached GET")

    request = RequestFactory().get("/")
    request.user = actor
    with pytest.raises(PermissionDenied):
        Collection.as_view()(request)
    assert events == ["hook", "state"]


@pytest.mark.parametrize(
    "case, status",
    [
        ("unregistered", None),
        ("response", 409),
        ("cooperative", 409),
        ("denied", 403),
        ("hidden", 404),
        ("error", None),
        ("login", 302),
        ("inactive", 403),
        ("ancestor", 403),
        ("missing-parent", 404),
        ("missing-child", 404),
        ("wrong-parent", 404),
    ],
)
def test_plain_dispatch_stop(monkeypatch, book, case, status):
    if case == "unregistered":
        return unregistered_collection(_user("reader"))
    actor = _user("editor", (Publisher, "change"))
    events = []
    if case == "ancestor":
        actor.user_permissions.clear()
    if case == "inactive":
        actor.is_active = False
        actor.save()

    class SecondCheck:
        def cv_check_request(self):
            events.append("second")
            return HttpResponse("Stop", status=409, headers={"X-Reason": "policy"})

    class Edit(SecondCheck, views.UpdateView):
        fields = ["title"]

        def cv_check_request(self):
            events.append("hook")
            if case == "cooperative":
                return super().cv_check_request()
            if case == "response":
                return HttpResponse("Stop", status=409, headers={"X-Reason": "policy"})
            if case == "denied":
                raise PermissionDenied
            if case == "hidden":
                raise Http404
            if case == "error":
                raise RuntimeError("application error")

        @classmethod
        def cv_action_enabled(cls, user, obj):
            events.append("state")
            return True

    with book_route(Edit, book, nested=True) as (view, url):
        for method in ("post", "cv_get_atomic", "cv_form_valid"):
            observe(monkeypatch, view, method, events, method)
        if case == "missing-parent":
            url = _url(view.cv_viewset, "update", **{view.cv_viewset.parent.name + "_pk": 99999}, pk=book.pk)
        if case == "missing-child":
            url = _url(view.cv_viewset, "update", **{view.cv_viewset.parent.name + "_pk": book.publisher_id}, pk=99999)
        if case == "wrong-parent":
            Book.objects.filter(pk=book.pk).update(publisher=Publisher.objects.create(name="Other"))
        with override_settings(AUTHENTICATION_BACKENDS=["django.contrib.auth.backends.AllowAllUsersModelBackend"]):
            client = _client(None if case == "login" else actor)
            if case == "error":
                with pytest.raises(RuntimeError, match="application error"):
                    client.post(url, {"title": "Changed"})
            else:
                response = client.post(url, {"title": "Changed"})
                assert response.status_code == status
                if status == 409:
                    assert response.content == b"Stop" and response["X-Reason"] == "policy"
                if case == "login":
                    assert response.url.startswith("/accounts/login/?next=")
                if case in ("login", "inactive", "ancestor", "missing-parent"):
                    assert client.delete(url).status_code == status
    early = case in ("login", "inactive", "ancestor", "missing-parent")
    assert events == ([] if early else ["hook", "second"] if case == "cooperative" else ["hook"])
    book.refresh_from_db()
    assert book.title == "Original"


@pytest.mark.parametrize("modal", [False, True])
@pytest.mark.parametrize("invalid", [False, True, 0, ""])
def test_invalid_return_stops_dispatch(book, modal, invalid, monkeypatch):
    events = []

    class Edit(views.UpdateView):
        cv_modal = modal
        fields = ["title"]

        def cv_check_request(self):
            events.append("hook")
            return invalid

        @classmethod
        def cv_action_enabled(cls, user, obj):
            events.append("state")
            return True

    with book_route(Edit, book) as (view, url):
        for method in ("post", "cv_get_atomic", "cv_form_valid"):
            observe(monkeypatch, view, method, events, method)
        request = RequestFactory().post(url, {"title": "Changed"})
        request.user = _user("editor")
        # Invalid values have no response contract. Modal header patching may reject them.
        with suppress(AttributeError, TypeError, ValueError):
            view.as_view()(request, pk=book.pk)
    assert events == ["hook"]
    book.refresh_from_db()
    assert book.title == "Original"


def selects(captured, model):
    table = connection.ops.quote_name(model._meta.db_table)
    return sum(query["sql"].startswith("SELECT") and f"FROM {table}" in query["sql"] for query in captured)


@pytest.mark.parametrize("operation", ["update", "act", "post-only", "delete", "restored-delete"])
def test_plain_methods(book, operation):
    actor = _user("editor")
    client = _client(actor)
    events = []

    class Disabled:
        def cv_check_request(self):
            events.append("hook")
            if operation == "update":
                assert "PUT" in self._allowed_methods()

        @classmethod
        def cv_action_enabled(cls, user, obj):
            events.append("state")
            assert obj == book
            return False

    class Edit(Disabled, views.UpdateView):
        fields = ["title"]

    class Act(Disabled, ActionView):
        cv_key = cv_path = "act"
        if operation == "post-only":
            http_method_names = ["post", "options"]

    class Delete(Disabled, views.DeleteView):
        cv_modal = True
        if operation == "restored-delete":
            http_method_names = list(View.http_method_names)

    if operation == "update":
        base, denied, unsupported = Edit, ["get", "head", "put", "post"], "delete"
    elif operation in ("act", "post-only"):
        base, denied, unsupported = Act, ["post"], "get"
    else:
        base, denied, unsupported = Delete, ["post"], "delete"

    with book_route(base, book) as (view, url):
        for verb in denied:
            events.clear()
            response = getattr(client, verb)(url, {"title": "Changed"})
            assert response.status_code == 403
            assert events == ["hook", "state"]

        if base is Act:
            events.clear()
            request = RequestFactory().post(url)
            request.user = actor
            request.method = "post"
            with pytest.raises(PermissionDenied):
                view.as_view()(request, pk=book.pk)
            assert events == ["hook", "state"]

        for verb, status in (("options", 200), (unsupported, 405)):
            events.clear()
            with CaptureQueriesContext(connection) as captured:
                response = getattr(client, verb)(url)
            assert response.status_code == status
            assert events == ["hook"]
            assert selects(captured, Book) == 0
            allowed = {method.strip() for method in response["Allow"].split(",")}
            assert "DELETE" not in allowed
            if base is Act:
                assert allowed == {"POST", "OPTIONS"}
            else:
                assert {"GET", "POST", "OPTIONS"} <= allowed
            if base is Delete:
                assert "X-CV-Modal" in response["Vary"]
    book.refresh_from_db()
    assert book.title == "Original"


@pytest.mark.parametrize(
    "case, reads, expected",
    [
        ("default", 1, ["hook", "handler"]),
        ("patched", 1, ["hook", "handler"]),
        ("allow", 2, ["hook", "state", "handler"]),
        ("lookup", 3, ["hook", "state", "handler"]),
        ("disabled", 1, ["hook", "state"]),
        ("refuse", 0, ["hook"]),
        ("parent", 0, ["hook", "parent", "state", "handler"]),
    ],
)
def test_plain_cost(book, case, reads, expected, monkeypatch):
    actor = _user("reader", (Publisher, "view"))
    events, targets = [], []
    client = _client(actor)

    class Detail(views.DetailView):
        def get(self, request, **kwargs):
            events.append("handler")
            assert self.get_object() == book
            return HttpResponse()

    class Rule:
        def cv_check_request(self):
            events.append("hook")
            if case == "refuse":
                raise PermissionDenied
            if case == "lookup":
                assert self.cv_get_action_object() == book

        @classmethod
        def cv_action_enabled(cls, user, obj):
            events.append("state")
            targets.append(obj)
            return case != "disabled"

    class CheckedDetail(Rule, Detail):
        pass

    class Collection(Rule, views.ListView):
        def cv_get_parent_object(self):
            events.append("parent")
            parent = super().cv_get_parent_object()
            assert parent is _resolved_parent(self)
            return parent

        def get(self, request, **kwargs):
            events.append("handler")
            assert targets[0] is _resolved_parent(self)
            return HttpResponse()

    if case in ("default", "patched"):
        observe(monkeypatch, Detail, "cv_check_request", events, "hook")
    if case == "patched":
        monkeypatch.setattr(CrudView, "cv_action_enabled", classmethod(Rule.cv_action_enabled.__func__))
    base = Detail if case in ("default", "patched") else Collection if case == "parent" else CheckedDetail
    with book_route(base, book, nested=True) as (_, url), CaptureQueriesContext(connection) as captured:
        response = client.get(url)
    assert response.status_code == (403 if case in ("disabled", "refuse") else 200)
    assert events == expected
    assert selects(captured, Book) == reads
    assert selects(captured, Publisher) == 1
    if "state" in expected:
        assert targets == [book.publisher if case == "parent" else book]


def test_fresh_state_after_edit_form_opens(book):
    actor = _user("editor", (Publisher, "change"))
    client = _client(actor)
    events = []

    class Edit(views.UpdateView):
        fields = ["title"]

        def cv_check_request(self):
            events.append(("hook", self.cv_get_action_object().title))

        @classmethod
        def cv_action_enabled(cls, user, obj):
            events.append(("state", obj.title))
            return obj.title != "Locked"

        def render_to_response(self, context, **kwargs):
            return HttpResponse()

    with book_route(Edit, book, nested=True) as (_, url):
        assert client.get(url).status_code == 200
        Book.objects.filter(pk=book.pk).update(title="Locked")
        assert client.post(url, {"title": "Change"}).status_code == 403
    assert events == [("hook", "Original"), ("state", "Original"), ("hook", "Locked"), ("state", "Locked")]
    book.refresh_from_db()
    assert book.title == "Locked"


@pytest.mark.parametrize("modal", [False, True])
@pytest.mark.parametrize("case", ["valid", "invalid", "response", "login"])
def test_modal_dispatch(book, modal, case):
    actor = _user("editor", (Publisher, "change"))
    events = []

    class Form(views.CustomFormView):
        cv_key = cv_path = "form"
        cv_modal = True
        form_class = TitleForm

        def cv_check_request(self):
            events.append("hook")
            if case == "response":
                return HttpResponse("Stop", status=409, headers={"X-Reason": "policy"})

        @classmethod
        def cv_action_enabled(cls, user, obj):
            events.append("state")
            return True

        def cv_form_valid(self, context):
            events.append("write")
            self.object.title = context["form"].cleaned_data["title"]
            self.object.save()

        def render_to_response(self, context, **kwargs):
            assert "title" in context["form"].errors
            return HttpResponse()

    with book_route(Form, book, nested=True) as (_, url):
        headers = {"X-CV-Modal": "true"} if modal else {}
        client = _client(None if case == "login" else actor)
        response = client.post(url, {"title": "" if case == "invalid" else "Saved"}, headers=headers)
    assert "X-CV-Modal" in response["Vary"]
    if case == "login":
        assert response.status_code == 302 and response.url.startswith("/accounts/login/?next=")
        assert events == []
    elif case == "response":
        assert (response.status_code, response.content, response["X-Reason"]) == (409, b"Stop", "policy")
        assert events == ["hook"]
    elif case == "invalid":
        assert response.status_code == (422 if modal else 200)
        assert events == ["hook", "state"]
    else:
        assert response.status_code == (204 if modal else 302)
        assert response["X-CV-Redirect" if modal else "Location"] == "/done/"
        assert events == ["hook", "state", "write"]
    book.refresh_from_db()
    assert book.title == ("Saved" if case == "valid" else "Original")


@pytest.mark.parametrize("member, enabled", [(False, True), (True, False), (True, True)])
def test_manage_dispatch_order(monkeypatch, member, enabled):
    monkeypatch.setattr(crud_views_settings, "manage_views_enabled", "yes")
    actor = _user("developer")
    if member:
        actor.groups.add(Group.objects.get_or_create(name=crud_views_settings.manage_group)[0])
    events = []

    def build(sfx):
        books = ViewSet(name=f"managebooks{sfx}", model=Book)
        return books, [books]

    def state(cls, user, obj):
        events.append("state")
        assert user == actor and obj is None
        return enabled

    def get(self, request):
        events.append("handler")
        return HttpResponse()

    with isolated_routes(build) as books:
        view = books.get_view_class("manage")
        observe(monkeypatch, view, "has_permission", events, "group")
        observe(monkeypatch, view, "cv_check_request", events, "hook")
        monkeypatch.setattr(view, "cv_action_enabled", classmethod(state))
        monkeypatch.setattr(view, "get", get)
        response = _client(actor).get(_url(books, "manage"))
    assert response.status_code == (200 if member and enabled else 403)
    assert events == ["group"] + (["hook", "state"] if member else []) + (["handler"] if member and enabled else [])


CORE = {
    "list": views.ListViewPermissionRequired,
    "card": views.CardListViewPermissionRequired,
    "detail": views.DetailViewPermissionRequired,
    "act": views.ActionViewPermissionRequired,
    "create": views.CreateViewPermissionRequired,
    "update": views.UpdateViewPermissionRequired,
    "delete": views.DeleteViewPermissionRequired,
    "form": views.CustomFormViewPermissionRequired,
    "batch": views.CustomFormNoObjectViewPermissionRequired,
}


@pytest.mark.parametrize("base, operation, nested, verb", list(matrix_cases("core", CORE)))
def test_core_dispatch_order(monkeypatch, book, base, operation, nested, verb):
    actor = _user("editor", (Publisher, "view"), (Publisher, "change"), (Book, base.cv_permission))
    events = []
    observe(monkeypatch, PermissionRequiredMixin, "has_permission", events, "model")
    exercise_destination(monkeypatch, book, actor, base, operation, nested, verb, events)
    assert events == ["model", "state", "hook", "handler"] + (["transaction", "write"] if verb == "post" else [])


@pytest.mark.parametrize("base", [views.UpdateViewPermissionRequired, guardian.GuardianCreateViewPermissionRequired])
@pytest.mark.parametrize("case", ["login", "model", "state", "project"])
def test_model_gate_stops(monkeypatch, book, base, case):
    events = []
    grants = [(Book, base.cv_permission)] if case in ("state", "project") else []
    actor = None if case == "login" else _user("editor", *grants)

    class Edit(base):
        @classmethod
        def cv_action_enabled(cls, user, obj):
            events.append("state")
            return case != "state"

        def cv_check_request(self):
            events.append("hook")
            raise PermissionDenied

    observe(monkeypatch, PermissionRequiredMixin, "has_permission", events, "model")
    with book_route(Edit, book, guardian=not base.cv_object) as (view, url):
        observe(monkeypatch, view, "post", events, "handler")
        response = _client(actor).post(url, {"title": "Changed"})
    assert response.status_code == (302 if case == "login" else 403)
    if case == "login":
        assert response.url.startswith("/accounts/login/?next=")
    if case == "login" and base is guardian.GuardianCreateViewPermissionRequired:
        assert events == []  # Guardian redirects anonymous actors before checking add permission.
    else:
        assert events == ["model"] + (["state"] if grants else []) + (["hook"] if case == "project" else [])
    assert list(Book.objects.values_list("title", flat=True)) == ["Original"]


@pytest.mark.parametrize(
    "base, operation, nested, verb",
    list(matrix_cases("guardian", {"create": guardian.GuardianCreateViewPermissionRequired})),
)
def test_guardian_create_order(monkeypatch, book, base, operation, nested, verb):
    actor = _user("writer", (Publisher, "change") if nested else (Book, "add"))
    assert actor.has_perm("app.add_book") is not nested
    events = []
    observe(monkeypatch, PermissionRequiredMixin, "has_permission", events, "model")
    exercise_destination(monkeypatch, book, actor, base, operation, nested, verb, events)
    assert events == ([] if nested else ["model"]) + ["state", "hook", "handler"] + (
        ["transaction", "write"] if verb == "post" else []
    )


@pytest.mark.parametrize(
    "nested, stage",
    [
        pytest.param(depth == "nested", stage, id=f"bulk-{depth}-{stage}")
        for depth in ("top", "nested")
        for stage in ("get", "post-review", "post-execute")
    ],
)
def test_bulk_dispatch_order(request, monkeypatch, nested, stage):
    from tests.test1.app.views_bulk import BulkBookMarkView, BulkPublisherArchiveView

    if nested:
        view = BulkBookMarkView
        client = request.getfixturevalue("client_user_bulk_book_change")
        eligible = request.getfixturevalue("book")
        blocked = Book.objects.create(publisher=Publisher.objects.create(name="Other"), title="Foreign")
        coords = {"bulk_publisher_pk": eligible.publisher_id}
    else:
        view = BulkPublisherArchiveView
        client = request.getfixturevalue("client_user_bulk_publisher_change")
        eligible, _, blocked = request.getfixturevalue("bulk_publishers")
        coords = {}
    url = _url(view.cv_viewset, view.cv_key, **coords)
    sibling = _url(view.cv_viewset, "list", **coords)
    events, targets, rows = [], [], []

    def state(cls, user, obj):
        events.append("state")
        targets.append(obj)
        return True

    def hook(self):
        events.append("hook")
        assert targets[-1] is _resolved_parent(self)
        assert targets[-1] == (eligible.publisher if nested else None)

    row_permission, check = view.cv_bulk_has_permission, view.cv_bulk_check

    def has_permission(self, obj):
        rows.append(("permission", obj))
        return row_permission(self, obj)

    def check_row(self, obj):
        rows.append(("check", obj))
        return check(self, obj)

    observe(monkeypatch, PermissionRequiredMixin, "has_permission", events, "model")
    monkeypatch.setattr(view, "cv_action_enabled", classmethod(state))
    monkeypatch.setattr(view, "cv_check_request", hook)
    observe(monkeypatch, view, "get", events, "get")
    observe(monkeypatch, view, "post", events, "post")
    monkeypatch.setattr(view, "cv_bulk_has_permission", has_permission)
    monkeypatch.setattr(view, "cv_bulk_check", check_row)
    observe(monkeypatch, view, "cv_form_valid", events, "write")
    admission = ["model", "state", "hook"]
    expected_rows = [("permission", eligible), ("check", eligible)]
    if not nested:
        expected_rows.extend([("permission", blocked), ("check", blocked)])
    if stage == "get":
        response = client.get(url)
        assert response.status_code == 302 and response.url == sibling
        assert events == [*admission, "get"] and rows == []
    else:
        response = post_selection(client, url, [eligible, blocked])
        assert response.status_code == 200
        assert events == [*admission, "post"] and rows == expected_rows
        assert response.context["bulk_review"].objects == (eligible,)
        data = review_data(response)
        assert data["cv_bulk_blocked_ids"] == [str(blocked.pk)]
        if stage == "post-execute":
            first = rows[0][1]
            events.clear()
            rows.clear()
            response = client.post(url, data)
            assert response.status_code == 302 and response.url == sibling
            assert events == [*admission, "post", "write"] and rows == expected_rows
            assert rows[0][1] is not first
    eligible.refresh_from_db()
    blocked.refresh_from_db()
    if nested:
        assert eligible.title == ("Original (marked)" if stage == "post-execute" else "Original")
        assert blocked.title == "Foreign"
    else:
        assert eligible.name == ("Alpha (archived)" if stage == "post-execute" else "Alpha")
        assert blocked.name == "Locked Gamma"


@pytest.mark.parametrize("case", ["ancestor", "state", "project", "row"])
def test_bulk_stop(monkeypatch, book, case):
    from tests.test1.app.views_bulk import BulkBookMarkView

    grants = [(Book, "change"), (Publisher, "view")]
    if case != "ancestor":
        grants.append((Publisher, "change"))
    actor = _user("writer", *grants)
    events = []
    view = BulkBookMarkView

    def state(cls, user, obj):
        events.append("state")
        return case != "state"

    def hook(self):
        events.append("hook")
        if case == "project":
            raise PermissionDenied

    def permission(self, obj):
        events.append("row")
        return False

    observe(monkeypatch, PermissionRequiredMixin, "has_permission", events, "model")
    monkeypatch.setattr(view, "cv_action_enabled", classmethod(state))
    monkeypatch.setattr(view, "cv_check_request", hook)
    monkeypatch.setattr(view, "cv_bulk_has_permission", permission)
    for method in ("post", "cv_bulk_check", "cv_form_valid"):
        observe(monkeypatch, view, method, events, method)
    url = _url(view.cv_viewset, "mark", bulk_publisher_pk=book.publisher_id)
    response = post_selection(_client(actor), url, [book], stage="execute")
    assert response.status_code == (200 if case == "row" else 403)
    assert (
        events
        == {
            "ancestor": [],
            "state": ["model", "state"],
            "project": ["model", "state", "hook"],
            "row": ["model", "state", "hook", "post", "row"],
        }[case]
    )
    book.refresh_from_db()
    assert book.title == "Original"


def guardian_list_request(book, composition, operation, case):
    nested = composition != "top"
    parent_owned = composition in ("parent-first", "queryset-first")
    core = CORE[operation]
    stock = (
        guardian.GuardianListViewPermissionRequired
        if operation == "list"
        else guardian.GuardianCardListViewPermissionRequired
    )
    bases = {
        "top": (stock,),
        "queryset": (GuardianQuerysetMixin, core),
        "parent-first": (stock,),
        "queryset-first": (GuardianQuerysetMixin, GuardianParentPermissionMixin, core),
    }[composition]
    grants = [] if case in ("ancestor", "unprotected") else [(Publisher, "view")]
    actor = _user("reader", *grants)
    if case == "inactive":
        actor.is_active = False
        actor.save()
    Book.objects.create(publisher=book.publisher, title="Private")
    if case != "empty":
        assign_perm("app.view_book", actor, book)
    if nested:
        foreign = Book.objects.create(publisher=Publisher.objects.create(name="Other"), title="Foreign")
        assign_perm("app.view_book", actor, foreign)

    events, targets, helpers, visible = [], [], [], []

    class Rule:
        @classmethod
        def cv_action_enabled(cls, user, obj):
            events.append("state")
            assert user == actor
            targets.append(obj)
            return case != "disabled"

    class Books(Rule, *bases):
        def _guardian_check_parent_state(self, user):
            parent = _resolved_parent(self)
            try:
                return super()._guardian_check_parent_state(user)
            finally:
                assert targets == [book.publisher] and targets[0] is parent

        def cv_get_parent_object(self):
            assert composition == "queryset", "Only the queryset-only child should use this helper"
            obj = super().cv_get_parent_object()
            assert obj is _resolved_parent(self)
            helpers.append(obj)
            return obj

        def cv_check_request(self):
            events.append("hook")
            if case == "project":
                raise PermissionDenied

        def get(self, *args, **kwargs):
            events.append("handler")
            return super().get(*args, **kwargs)

        def get_queryset(self):
            events.append("filter")
            return super().get_queryset()

        def render_to_response(self, context, **kwargs):
            visible.extend(context["object_list"])
            return HttpResponse()

    provider = "none" if case == "unprotected" else None
    with (
        book_route(Books, book, nested=nested, guardian=True, provider=provider) as (_, url),
        override_settings(
            AUTHENTICATION_BACKENDS=[
                "django.contrib.auth.backends.AllowAllUsersModelBackend",
                "guardian.backends.ObjectPermissionBackend",
            ]
        ),
    ):
        response = _client(None if case == "anonymous" else actor).get(url)
    if case in ("ancestor", "inactive", "anonymous"):
        assert response.status_code == (302 if case == "anonymous" else 403)
        assert events == targets == helpers == []
        return
    order = ["state", "hook"] if parent_owned else ["hook", "state"]
    if case in ("project", "disabled"):
        stop = "hook" if case == "project" else "state"
        assert response.status_code == 403
        assert events == order[: order.index(stop) + 1]
    else:
        assert response.status_code == 200 and events == [*order, "handler", "filter"]
        assert visible == ([] if case == "empty" else [book])
    assert targets == ([book.publisher if nested else None] if "state" in events else [])
    if composition == "queryset" and targets:
        assert len(helpers) == 1 and targets[0] is helpers[0]
    else:
        assert helpers == []


LIST_COMPOSITIONS = ("top", "queryset", "parent-first", "queryset-first")


@pytest.mark.parametrize(
    "composition, operation",
    [
        pytest.param(composition, operation, id=f"guardian-{composition}-{operation}-get")
        for composition in LIST_COMPOSITIONS
        for operation in ("list", "card")
    ],
)
def test_guardian_list_order(book, composition, operation):
    guardian_list_request(book, composition, operation, "one")


@pytest.mark.parametrize("composition", LIST_COMPOSITIONS)
@pytest.mark.parametrize("case", ["empty", "disabled", "project", "inactive", "anonymous"])
def test_guardian_list_admission(book, composition, case):
    guardian_list_request(book, composition, "card", case)


@pytest.mark.parametrize("composition", ["queryset", "parent-first", "queryset-first"])
@pytest.mark.parametrize("case", ["unprotected", "ancestor"])
def test_guardian_list_parent_policy(book, composition, case):
    guardian_list_request(book, composition, "list", case)


GUARDIAN_OBJECT = {
    "detail": guardian.GuardianDetailViewPermissionRequired,
    "update": guardian.GuardianUpdateViewPermissionRequired,
    "delete": guardian.GuardianDeleteViewPermissionRequired,
    "act": guardian.GuardianActionViewPermissionRequired,
}


def guardian_object_request(monkeypatch, book, base, operation, nested, verb, stop=None):
    actor = _user("reader", (Publisher, "view"), (Publisher, "change"))
    if stop != "first-permission":
        assign_perm(f"app.{base.cv_permission}_book", actor, book)
    events, checks, states, returned = [], [], [], []

    class Page(base):
        if operation == "act":
            cv_key = cv_path = "act"
            cv_action_messages = False
        if operation == "update":
            fields = ["title"]

        def cv_check_request(self):
            events.append("hook")
            assert self.cv_get_action_object() == book

        def _check_object_perm(self, user, perm, obj):
            events.append("permission")
            assert obj == book and user == actor
            checks.append(obj)
            allowed = super()._check_object_perm(user, perm, obj)
            # A second lookup may face an additional project restriction.
            return allowed and not (stop == "second-permission" and len(checks) == 2)

        @classmethod
        def cv_action_enabled(cls, user, obj):
            events.append("state")
            assert user == actor and checks[-1] is obj
            states.append(obj)
            return not (stop == "first-state" or (stop == "second-state" and len(states) == 2))

        def get_object(self, queryset=None):
            obj = super().get_object(queryset)
            assert states[-1] is obj
            returned.append(obj)
            return obj

        def render_to_response(self, context, **kwargs):
            return HttpResponse()

        def action(self, context):
            self.object.title = "Saved"
            self.object.save()
            return True

    with book_route(Page, book, nested=nested, guardian=True) as (view, url):
        observe(monkeypatch, view, verb, events, "handler")
        if stop == "wrong-parent":
            Book.objects.filter(pk=book.pk).update(publisher=Publisher.objects.create(name="Other"))
        response = getattr(_client(actor), verb)(url, {"title": "Saved"})
    assert (
        events
        == {
            "wrong-parent": ["hook"],
            "first-permission": ["hook", "permission"],
            "first-state": ["hook", "permission", "state"],
            "second-permission": ["hook", "permission", "state", "handler", "permission"],
            "second-state": ["hook", "permission", "state", "handler", "permission", "state"],
            None: ["hook", "permission", "state", "handler", "permission", "state"],
        }[stop]
    )
    if len(checks) == 2:
        assert checks[0] is not checks[1]
    if stop:
        assert response.status_code == (404 if stop == "wrong-parent" else 403)
        assert len(returned) == (1 if stop.startswith("second") else 0)
        book.refresh_from_db()
        assert book.title == "Original"
    else:
        assert response.status_code == (200 if verb == "get" else 302)
        assert len(returned) == 2
        if verb == "post":
            assert Book.objects.filter(pk=book.pk, title="Saved").exists() == (operation != "delete")
            if operation == "delete":
                assert not Book.objects.filter(pk=book.pk).exists()


@pytest.mark.parametrize("base, operation, nested, verb", list(matrix_cases("guardian", GUARDIAN_OBJECT)))
def test_guardian_object_order(monkeypatch, book, base, operation, nested, verb):
    guardian_object_request(monkeypatch, book, base, operation, nested, verb)


@pytest.mark.parametrize(
    "stop", ["first-permission", "first-state", "second-permission", "second-state", "wrong-parent"]
)
def test_guardian_object_refusal(monkeypatch, book, stop):
    guardian_object_request(monkeypatch, book, GUARDIAN_OBJECT["update"], "update", True, "post", stop)


def test_dispatch_inventory(request):
    """Keep the required route and verb pairs independent of the parametrization above."""
    expected = set()
    for depth in ("top", "nested"):
        for family in ("plain", "core", "guardian"):
            prefix = f"{family}-{depth}-"
            expected.update({prefix + "detail-get", prefix + "act-post"})
            forms = ["create", "update", "delete"]
            if family != "guardian":
                expected.update({prefix + "list-get", prefix + "card-get"})
                forms.extend(["form", "batch"])
            expected.update(f"{prefix}{op}-{verb}" for op in forms for verb in ("get", "post"))
        expected.update(f"bulk-{depth}-{stage}" for stage in ("get", "post-review", "post-execute"))
    for composition in ("top", "queryset", "parent-first", "queryset-first"):
        expected.update(f"guardian-{composition}-{op}-get" for op in ("list", "card"))

    matrices = {
        "test_plain_dispatch_matrix",
        "test_core_dispatch_order",
        "test_bulk_dispatch_order",
        "test_guardian_list_order",
        "test_guardian_create_order",
        "test_guardian_object_order",
    }
    cells = [item for item in request.session.items if item.path == Path(__file__) and item.originalname in matrices]
    ids = [item.callspec.id for item in cells]
    assert set(ids) == expected
    assert len(ids) == len(expected)
    assert all(not any(item.iter_markers(mark)) for item in cells for mark in ("skip", "skipif", "xfail"))
