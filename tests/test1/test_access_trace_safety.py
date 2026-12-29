"""Observed boundaries, response provenance and rollback through real dispatch."""

import json
from types import MethodType

import pytest
from django.contrib import messages
from django.contrib.auth.mixins import AccessMixin, LoginRequiredMixin
from django.contrib.auth.models import AnonymousUser, Group
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.http import Http404, HttpResponse, HttpResponseRedirect
from django.template.loader import render_to_string
from django.test import RequestFactory
from django.urls import path, resolve
from django.utils import translation
from django.views.generic import View
from django.views.generic.list import MultipleObjectMixin
from lxml import html

from crud_views.lib.access_trace import AccessRecorder, get_recorder, recording
from crud_views.lib.view import CrudView
from crud_views.lib.views import (
    ActionView,
    ActionViewPermissionRequired,
    DetailView,
    DetailViewPermissionRequired,
    ListView,
)
from crud_views.lib.viewset import ParentViewSet, ViewSet
from crud_views.management.commands import cv_access
from crud_views_guardian.lib.mixins import GuardianObjectPermissionMixin
from crud_views_guardian.lib.views import GuardianDetailViewPermissionRequired
from crud_views_guardian.lib.viewset import GuardianViewSet
from tests.test1.app.models import Book, Publisher
from tests.test1.test_access_trace import assert_export_contract, explode, trace
from tests.test1.test_access_trace_command import invoke
from tests.test1.test_ancestor_authorization import _url, _user, isolated_routes
from tests.test1.test_manage_requirements import grant, register


def custom_decision(result, owner, method, outcome):
    custom = [s for s in result.steps if s.kind == "custom_gate" and s.result == outcome]
    assert len(custom) == 1
    step = custom[0]
    assert step.source == f"{owner.__module__}.{owner.__qualname__}.{method}"
    assert step.how == "observed_boundary"
    assert "inner" in step.message
    assert "unknown" in step.message
    assert result.decided_by == step.n
    assert "traceback" not in json.dumps(result.to_dict())
    return step


def check_request_decision(result, owner, outcome):
    assert result.outcome == outcome
    named = [s for s in result.steps if s.how == "cv_check_request"]
    assert len(named) == 1
    step = named[0]
    assert step.kind == "custom_gate"
    assert step.source == f"{owner.__module__}.{owner.__qualname__}.cv_check_request"
    assert step.message is None
    assert step.result == ("denied" if outcome == "login_redirect" else outcome)
    assert result.decided_by == step.n
    return step


@pytest.mark.django_db
@pytest.mark.parametrize(
    "stop, outcome",
    [
        (403, "denied"),
        (404, "not_found"),
        (PermissionDenied, "denied"),
        (Http404, "not_found"),
        (RuntimeError, "error"),
        ("cooperative", "denied"),
    ],
)
def test_check_request_stop(stop, outcome):
    calls = []

    class Project(DetailView):
        def cv_check_request(self):
            calls.append("project")
            if stop == "cooperative":
                return HttpResponse(status=403)
            if isinstance(stop, int):
                return HttpResponse(status=stop)
            raise stop("project refusal")

        cv_action_enabled = classmethod(explode)

    class Outer(Project):
        def cv_check_request(self):
            calls.append("outer")
            return super().cv_check_request()

    owner = Outer if stop == "cooperative" else Project

    def build(sfx):
        vs = ViewSet(model=Publisher, name="checkstop" + sfx)
        register(owner, vs, get=explode, get_object=explode)
        return vs, [vs]

    with isolated_routes(build) as vs:
        result = trace(_url(vs, "tested", pk=1), _user("refused"))
        assert calls == (["outer", "project"] if owner is Outer else ["project"])
        step = check_request_decision(result, owner, outcome)
        assert [s.kind for s in result.steps] == ["route", "custom_gate"]
        assert not any(row["kind"] == "action_state" for row in result.plan)
        if isinstance(stop, type):
            assert step.exception == {"class": stop.__name__, "message": "project refusal"}
        else:
            assert step.exception is None


@pytest.mark.django_db
def test_check_request_resolver404_is_a_hook_refusal():
    missing = "/unrecognized-project-url/"

    class Project(DetailView):
        def cv_check_request(self):
            resolve(missing)

    def build(sfx):
        vs = ViewSet(model=Publisher, name="checkresolve" + sfx)
        register(Project, vs, get=explode)
        return vs, [vs]

    with isolated_routes(build) as vs:
        url = _url(vs, "tested", pk=1)
        user = _user("resolver")
        result = trace(url, user)
        step = check_request_decision(result, Project, "not_found")
        assert step.exception["class"] == "Resolver404"
        assert [(s.kind, s.result) for s in result.steps] == [("route", "passed"), ("custom_gate", "not_found")]
        code, stdout, stderr = invoke(url, user.username, "--as-json", "--no-color")
        assert code == 1 and not stderr
        assert json.loads(stdout) == result.to_dict()
        code, stdout, _ = invoke(missing, user.username, "--as-json", "--no-color")
        assert code == 2 and json.loads(stdout)["outcome"] == "no_such_route"


@pytest.mark.django_db
@pytest.mark.parametrize("decision", ["hook", "state", "allowed", "post_only"])
def test_check_request_standalone_collection(decision, settings):
    class Collection(CrudView, MultipleObjectMixin, View):
        cv_object = False
        cv_viewset = None
        get = explode
        post = explode

        def cv_check_request(self):
            if decision == "hook":
                return HttpResponse(status=403)

        @classmethod
        def cv_action_enabled(cls, user, obj):
            assert obj is None and decision not in ("hook", "post_only")
            return decision != "state"

        def get_queryset(self):
            return [1, 2]

    if decision == "post_only":
        Collection.http_method_names = ["post"]
    settings.ROOT_URLCONF = (path("collection/", Collection.as_view(), name="collection"),)
    user = _user("standalone")
    result = trace("/collection/", user)
    assert not result.plan
    assert all(step.viewset is None for step in result.steps)
    if decision == "hook":
        check_request_decision(result, Collection, "denied")
    elif decision == "state":
        assert result.outcome == "denied"
        assert result.steps[result.decided_by - 1].kind == "action_state"
    else:
        assert result.outcome == "allowed"
        assert [s.counts for s in result.steps if s.kind == "list_filter"] == [{"visible": 2, "total": 2}]
        if decision == "post_only":
            assert any(s.kind == "limitation" and s.key == "method" for s in result.steps)

    code, stdout, stderr = invoke("/collection/", user.username, "--as-json", "--no-color")
    assert code == (1 if decision in ("hook", "state") else 0) and not stderr
    assert json.loads(stdout) == result.to_dict()


@pytest.mark.django_db
def test_check_request_continuation():
    calls = []

    class Project(DetailView):
        def cv_check_request(self):
            calls.append("check")
            return super().cv_check_request()

        def get_object(self, queryset=None):
            calls.append("lookup")
            return super().get_object(queryset)

    def build(sfx):
        vs = ViewSet(model=Publisher, name="checkpass" + sfx)
        register(Project, vs, get=explode)
        return vs, [vs]

    with isolated_routes(build) as vs:
        obj = Publisher.objects.create(name="allowed")
        result = trace(_url(vs, "tested", pk=obj.pk), _user("admitted"))
        assert result.outcome == "allowed"
        assert result.decided_by is None
        assert [s.kind for s in result.steps] == ["route", "object_lookup"]
        assert calls == ["check", "lookup"]


@pytest.mark.django_db
@pytest.mark.parametrize("mode", ["login", "copied", "redirect", "early200", "modal-false", "modal-true", "stub"])
def test_check_request_response_limits(mode, settings):
    settings.MIDDLEWARE = []
    calls = []
    returned = []

    class Project(AccessMixin, DetailView):
        cv_modal = mode.startswith("modal")
        cv_action_enabled = classmethod(explode)

        def cv_check_request(self):
            calls.append("check")
            if mode in {"login", "copied"}:
                response = self.handle_no_permission()
                if mode == "copied":
                    response = HttpResponseRedirect(response["Location"])
            elif mode == "redirect":
                response = HttpResponseRedirect("/elsewhere/")
            elif mode == "early200":
                response = HttpResponse()
            elif mode == "stub":
                response = self.get(self.request, **self.kwargs)
            else:
                response = mode == "modal-true"
            returned.append(response)
            return response

        def dispatch(self, *args, **kwargs):
            response = super().dispatch(*args, **kwargs)
            assert response is returned[0]
            return response

        def get_object(self, queryset=None):
            calls.append("stub lookup")
            return super().get_object(queryset)

    def build(sfx):
        vs = ViewSet(model=Publisher, name="checkresponse" + sfx)
        register(Project, vs, get=explode)
        return vs, [vs]

    with isolated_routes(build) as vs:
        obj = Publisher.objects.create(name="existing")
        result = trace(_url(vs, "tested", pk=obj.pk), AnonymousUser())
        assert calls == (["check", "stub lookup"] if mode == "stub" else ["check"])
        assert not any(s.kind in {"actor_admission", "action_state"} for s in result.steps)
        if mode == "stub":
            assert result.outcome == "allowed"
            assert result.decided_by is None
            assert [s.kind for s in result.steps] == ["route", "object_lookup"]
            return
        step = check_request_decision(result, Project, "login_redirect" if mode == "login" else "error")
        assert [s.kind for s in result.steps] == ["route", "custom_gate"]
        if mode == "login":
            assert step.exception is None
        elif mode.startswith("modal"):
            assert step.exception["class"] in {"AttributeError", "TypeError", "ValueError"}
        else:
            assert step.exception["class"] == "UnsupportedTraceResponse"


@pytest.mark.django_db
@pytest.mark.parametrize(
    "mode,outcome,exception",
    [
        pytest.param("propagate", "denied", "PermissionDenied", id="propagate"),
        pytest.param("return-404", "not_found", None, id="return-404"),
        pytest.param("raise-404", "not_found", "Http404", id="raise-404"),
        pytest.param("redirect", "error", "UnsupportedTraceResponse", id="redirect"),
        pytest.param("return-403", "denied", None, id="return-403"),
        pytest.param("raise-403", "denied", "PermissionDenied", id="raise-403"),
        pytest.param("super-reraise", "denied", "PermissionDenied", id="super-reraise"),
        pytest.param("super-new-denial", "denied", "PermissionDenied", id="super-new-denial"),
    ],
)
def test_check_request_inner_decision(mode, outcome, exception):
    calls = []

    class Project(GuardianDetailViewPermissionRequired):
        cv_action_enabled = classmethod(explode)

        def cv_check_request(self):
            calls.append("check")
            try:
                if mode.startswith("super-"):
                    super().get_object()
                else:
                    self.cv_get_action_object()
            except PermissionDenied as exc:
                if mode in {"propagate", "super-reraise"}:
                    raise
                if mode == "super-new-denial":
                    raise PermissionDenied(str(exc)) from exc
                if mode == "raise-403":
                    raise PermissionDenied("project refusal") from exc
                if mode == "raise-404":
                    raise Http404("hidden") from exc
                if mode == "redirect":
                    return HttpResponseRedirect("/elsewhere/")
                return HttpResponse(status=404 if mode == "return-404" else 403)

        def get_queryset(self):
            calls.append("lookup")
            return super().get_queryset()

        def _check_object_perm(self, user, perm, obj):
            calls.append("permission")
            return super()._check_object_perm(user, perm, obj)

    def build(sfx):
        vs = GuardianViewSet(model=Publisher, name="checkinner" + sfx)
        register(Project, vs, get=explode)
        return vs, [vs]

    with isolated_routes(build) as vs:
        obj = Publisher.objects.create(name="private")
        result = trace(_url(vs, "tested", pk=obj.pk), _user("unprivileged"))
        assert calls == ["check", "lookup", "permission"]
        assert {(s.result, s.provider) for s in result.steps if s.kind == "actor_admission"} == {("passed", "guardian")}
        (inner,) = [s for s in result.steps if s.kind == "own_permission"]
        assert inner.source == "GuardianObjectPermissionMixin._check_object_perm"
        assert inner.result == "denied"
        assert inner.object == {"model": "app.publisher", "pk": str(obj.pk)}
        if mode == "propagate":
            assert not any(s.kind == "custom_gate" for s in result.steps)
            decision = inner
        else:
            decision = check_request_decision(result, Project, outcome)
            assert decision.n == inner.n + 1
            assert inner.exception is None
            assert [s for s in result.steps if s.kind == "custom_gate"] == [decision]
        data = result.to_dict()
        assert data["outcome"] == outcome
        assert data["decided_by"] == decision.n
        if exception is None:
            assert decision.exception is None
        else:
            assert decision.exception["class"] == exception
            if exception != "UnsupportedTraceResponse":
                assert decision.exception["message"] == {"raise-403": "project refusal", "raise-404": "hidden"}.get(
                    mode, ""
                )


@pytest.mark.django_db
@pytest.mark.parametrize("replace", [False, True])
def test_check_request_inner_response(replace):
    class Project(DetailView):
        def cv_check_request(self):
            response = self.get_object()
            return HttpResponse(status=403) if replace else response

        def get_object(self, queryset=None):
            return HttpResponse(status=403)

    def build(sfx):
        vs = ViewSet(model=Publisher, name="checkreplace" + sfx)
        register(Project, vs, get=explode)
        return vs, [vs]

    with isolated_routes(build) as vs:
        result = trace(_url(vs, "tested", pk=1), _user("inner"))
        if replace:
            step = check_request_decision(result, Project, "denied")
            assert result.steps[step.n - 2].how == "observed_boundary"
        else:
            custom_decision(result, Project, "get_object", "denied")


@pytest.mark.django_db
@pytest.mark.parametrize("ancestor_passes", [True, False])
def test_check_request_scoped_lookup(ancestor_passes):
    calls = []

    class Project(DetailView):
        def cv_check_request(self):
            calls.append("check")
            self.cv_get_action_object()

        def get_queryset(self):
            calls.append("lookup")
            return super().get_queryset()

    def build(sfx):
        parent = ViewSet(model=Publisher, name="checkparent" + sfx)
        child = ViewSet(
            model=Book, name="checkchild" + sfx, parent=ParentViewSet(name=parent.name, attribute="publisher")
        )
        register(ListView, parent)
        register(Project, child, key="detail", get=explode)
        return (parent, child), [parent, child]

    with isolated_routes(build) as (parent, child):
        obj = Publisher.objects.create(name="existing")
        user = _user("scoped")
        if ancestor_passes:
            grant(user, parent, "view")
        url = _url(child, "detail", **{parent.name + "_pk": obj.pk, "pk": 999})
        result = trace(url, user)
        assert calls == (["check", "lookup"] if ancestor_passes else [])
        assert not any(s.kind == "custom_gate" for s in result.steps)
        step = result.steps[result.decided_by - 1]
        if ancestor_passes:
            assert (step.kind, step.result, step.source) == ("object_lookup", "not_found", "CrudView.get_object")
            assert step.exception["class"] == "Http404"
        else:
            assert (step.kind, step.result) == ("ancestor_gate", "denied")


@pytest.mark.django_db
@pytest.mark.parametrize("enabled", [True, False])
def test_check_request_state(enabled):
    calls = []

    class Project(DetailView):
        def cv_check_request(self):
            calls.append("check")

        @classmethod
        def cv_action_enabled(cls, user, obj):
            calls.append(("state", obj.pk))
            return enabled

        def get_object(self, queryset=None):
            calls.append("lookup")
            return super().get_object(queryset)

    def build(sfx):
        vs = ViewSet(model=Publisher, name="checkstate" + sfx)
        register(Project, vs, get=explode)
        return vs, [vs]

    with isolated_routes(build) as vs:
        obj = Publisher.objects.create(name="existing")
        result = trace(_url(vs, "tested", pk=obj.pk), _user("reader"))
        assert calls == ["check", "lookup", ("state", obj.pk)] + (["lookup"] if enabled else [])
        assert not any(s.kind == "custom_gate" for s in result.steps)
        (state,) = [s for s in result.steps if s.kind == "action_state"]
        assert state.object == {"model": "app.publisher", "pk": str(obj.pk)}
        assert state.source == "CrudView._cv_check_dispatch_state"
        assert state.result == ("passed" if enabled else "denied")
        assert result.outcome == ("allowed" if enabled else "denied")
        assert result.decided_by == (None if enabled else state.n)


@pytest.mark.django_db
@pytest.mark.parametrize(
    "shape", ["action", "post-options", "excluded-get", "custom-post", "put-only", "detail", "required"]
)
def test_check_request_method_limits(shape, client):
    calls = []

    class Collection(CrudView, View):
        cv_object = False

    class PostOnly(Collection):
        post = explode

    class PutOnly(Collection):
        put = explode

    base = {
        "custom-post": PostOnly,
        "put-only": PutOnly,
        "detail": DetailView,
        "required": ActionViewPermissionRequired,
    }.get(shape, ActionView)

    class Project(base):
        action = explode
        if shape in {"post-options", "excluded-get"}:
            http_method_names = ["post", "options"]
        if shape in {"excluded-get", "detail"}:
            get = explode

        def cv_check_request(self):
            calls.append(self.request.method)

        def get_queryset(self):
            calls.append("lookup")
            return super().get_queryset()

        @classmethod
        def cv_action_enabled(cls, user, obj):
            calls.append(("state", obj))
            return False

    def build(sfx):
        vs = ViewSet(model=Publisher, name="checkmethod" + sfx)
        view = register(Project, vs)
        return (vs, view), [vs]

    with isolated_routes(build) as (vs, view):
        obj = Publisher.objects.create(name="existing")
        user = _user("disabled")
        if shape == "required":
            grant(user, vs, "change")
        url = _url(vs, "tested", **({"pk": obj.pk} if view.cv_object else {}))
        names = view.http_method_names
        methods = list(names)
        original_get = getattr(view, "get", None)
        result = trace(url, user)
        assert view.http_method_names is names and names == methods
        assert getattr(view, "get", None) is original_get
        states = [s for s in result.steps if s.kind == "action_state"]
        if shape not in {"required", "detail"}:
            assert states == []
            assert result.outcome == "allowed" and result.decided_by is None
        notes = [s for s in result.steps if s.kind == "limitation" and s.key == "method"]
        if shape in {"detail", "put-only"}:
            assert notes == []
        else:
            (note,) = notes
            assert note.result == "not_evaluated"
            assert note.how == "dispatch_action_state"
            data = json.loads(cv_access._format_json(result))
            assert data["steps"][note.n - 1]["how"] == note.how
            assert note.how in cv_access._format_text(result)
            row = render_to_string("crud_views/includes/access_trace.html", {"step": note})
            assert note.how in row and note.message in row

        if shape in {"required", "detail"}:
            (state,) = states
            assert result.outcome == state.result == "denied"
            assert result.decided_by == state.n
            assert state.object == {"model": "app.publisher", "pk": str(obj.pk)}
            if shape == "required":
                assert calls == ["lookup", ("state", obj)]
                assert state.source == "CrudViewPermissionRequiredMixin.has_permission"
            else:
                assert calls == ["GET", "lookup", ("state", obj)]
                assert state.source == "CrudView._cv_check_dispatch_state"
            return

        lookups = ["lookup"] if view.cv_object else []
        assert calls == ["GET", *lookups]
        calls.clear()
        client.force_login(user)
        assert client.get(url).status_code == 405
        assert calls == ["GET"]
        if shape != "put-only":
            calls.clear()
            assert client.post(url).status_code == 403
            assert calls == ["POST", *lookups, ("state", obj if view.cv_object else None)]


@pytest.mark.django_db
def test_check_request_consumers():
    calls = []

    class Project(DetailView):
        def cv_check_request(self):
            calls.append("check")
            return HttpResponse(status=403)

    def build(sfx):
        vs = ViewSet(model=Publisher, name="checkconsumers" + sfx)
        register(Project, vs, get=explode)
        return vs, [vs]

    with isolated_routes(build) as vs, translation.override("en"):
        url = _url(vs, "tested", pk=1)
        user = _user("diagnostics")
        result = trace(url, user)
        step = check_request_decision(result, Project, "denied")
        assert calls == ["check"]
        code, stdout, stderr = invoke(url, user.username, "--as-json", "--no-color")
        assert code == 1 and not stderr
        data = json.loads(stdout)
        assert_export_contract(data)
        assert data["version"] == 1
        assert data == result.to_dict()
        assert calls == ["check"] * 2
        code, text, stderr = invoke(url, user.username, "--no-color")
        assert code == 1 and not stderr
        assert f"Denied at step {step.n}." in text
        assert f"Source: {step.source}" in text and "How: cv_check_request" in text
        assert calls == ["check"] * 3
        panel = html.fromstring(render_to_string("crud_views/includes/access_trace.html", {"trace": data}))
        assert "cv_check_request" in panel.cssselect("[data-cv-trace-summary]")[0].text_content()
        row = panel.cssselect(f'ol li[value="{step.n}"]')[0]
        assert step.source in row.text_content() and "How: cv_check_request" in row.text_content()
        assert row.cssselect('[data-cv-trace-result="denied"]')
        assert calls == ["check"] * 3


@pytest.mark.django_db
@pytest.mark.parametrize("mode", ["false", "denied", "missing", "403", "404", "super-deny"])
def test_custom_refusal_has_one_observed_boundary(mode):
    calls = []

    class Project(DetailViewPermissionRequired):
        def has_permission(self):
            calls.append("permission")
            if mode == "denied":
                raise PermissionDenied("private gate denied")
            if mode == "missing":
                raise Http404("private gate missing")
            if mode == "super-deny":
                assert super().has_permission()
                return False
            return mode != "false"

        def dispatch(self, request, *args, **kwargs):
            calls.append("dispatch")
            if mode in {"403", "404"}:
                return HttpResponse(status=int(mode))
            return super().dispatch(request, *args, **kwargs)

    def build(sfx):
        vs = ViewSet(model=Publisher, name="custom" + sfx)
        register(Project, vs, get=explode)
        return vs, [vs]

    with isolated_routes(build) as vs:
        obj = Publisher.objects.create(name="object")
        user = _user("custom")
        grant(user, vs, "view")
        result = trace(_url(vs, "tested", pk=obj.pk), user)
        outcome = "not_found" if mode in {"missing", "404"} else "denied"
        assert result.outcome == outcome
        custom_decision(result, Project, "dispatch" if mode in {"403", "404"} else "has_permission", outcome)
        assert calls == (["dispatch"] if mode in {"403", "404"} else ["dispatch", "permission"])


@pytest.mark.django_db
@pytest.mark.parametrize("inner_denies", [True, False])
def test_super_frames_are_not_inferred(inner_denies):
    calls = []

    class Uncalled(DetailViewPermissionRequired):
        def has_permission(self):
            raise AssertionError("uncalled MRO definer")

    class Inner(Uncalled):
        def has_permission(self):
            calls.append("inner")
            return not inner_denies

    class Outer(Inner):
        def has_permission(self):
            calls.append("outer")
            allowed = super().has_permission()
            return allowed if inner_denies else False

    def build(sfx):
        vs = ViewSet(model=Publisher, name="frames" + sfx)
        register(Outer, vs, get=explode)
        return vs, [vs]

    with isolated_routes(build) as vs:
        result = trace(_url(vs, "tested", pk=1), _user("frames"))
        custom_decision(result, Outer, "has_permission", "denied")
        assert calls == ["outer", "inner"]
        assert "Uncalled" not in json.dumps(result.to_dict())


@pytest.mark.django_db
def test_library_boundary_above_project_override_does_not_invent_inner_owner():
    calls = []

    class Inner(DetailViewPermissionRequired):
        def get_object(self, queryset=None):
            calls.append(queryset)
            raise Http404("inner failure")

    class Outer(GuardianObjectPermissionMixin, Inner):
        pass

    def build(sfx):
        vs = ViewSet(model=Publisher, name="libraryouter" + sfx)
        register(Outer, vs, get=explode)
        return vs, [vs]

    with isolated_routes(build) as vs:
        result = trace(_url(vs, "tested", pk=1), _user("inner"))
        custom_decision(result, GuardianObjectPermissionMixin, "get_object", "not_found")
        assert calls == [None]


@pytest.mark.django_db
def test_propagated_library_denial_keeps_its_deciding_step():
    class Wrapper(DetailViewPermissionRequired):
        def has_permission(self):
            return super().has_permission()

    def build(sfx):
        vs = ViewSet(model=Publisher, name="propagated" + sfx)
        register(Wrapper, vs, get=explode)
        return vs, [vs]

    with isolated_routes(build) as vs:
        result = trace(_url(vs, "tested", pk=1), _user("propagated"))
        assert result.outcome == "denied"
        assert result.steps[result.decided_by - 1].kind == "own_permission"
        assert not [s for s in result.steps if s.kind == "custom_gate" and s.result == "denied"]


@pytest.mark.django_db
@pytest.mark.parametrize("mode", ["early200", "302", "405", "500", "non-http", "swallowed", "discard-login"])
def test_unsupported_responses_never_claim_success_or_login(mode):
    class Unsupported(DetailViewPermissionRequired):
        def dispatch(self, request, *args, **kwargs):
            if mode == "swallowed":
                self.has_permission()
                return self.get(request, *args, **kwargs)
            if mode == "discard-login":
                original = self.handle_no_permission()
                return HttpResponseRedirect(original["Location"])
            if mode == "non-http":
                return None
            if mode == "302":
                return HttpResponseRedirect("/accounts/login/?next=/")
            return HttpResponse(status=200 if mode == "early200" else int(mode))

    def build(sfx):
        vs = ViewSet(model=Publisher, name="unsupported" + sfx)
        register(Unsupported, vs, get=explode)
        return vs, [vs]

    with isolated_routes(build) as vs:
        obj = Publisher.objects.create(name="object")
        result = trace(_url(vs, "tested", pk=obj.pk), AnonymousUser())
        assert result.outcome == "error"
        step = result.steps[result.decided_by - 1]
        assert step.exception["class"] == "UnsupportedTraceResponse"
        assert "status" in step.exception["message"]
        if mode == "discard-login":
            assert not any(s.kind == "actor_admission" for s in result.steps)


@pytest.mark.django_db
def test_custom_handle_no_permission_redirect_is_opaque():
    def build(sfx):
        vs = ViewSet(model=Publisher, name="opaque" + sfx)
        register(DetailViewPermissionRequired, vs, handle_no_permission=lambda self: HttpResponseRedirect("/login/"))
        return vs, [vs]

    with isolated_routes(build) as vs:
        assert trace(_url(vs, "tested", pk=1), AnonymousUser()).outcome == "error"


@pytest.mark.django_db
def test_inherited_django_login_mixin_has_deciding_evidence(settings):
    settings.MIDDLEWARE = []
    calls = []

    class LoginOnly(LoginRequiredMixin, DetailView):
        def cv_check_request(self):
            calls.append("check")

    def build(sfx):
        vs = ViewSet(model=Publisher, name="loginonly" + sfx)
        register(LoginOnly, vs, get=explode)
        return vs, [vs]

    with isolated_routes(build) as vs:
        result = trace(_url(vs, "tested", pk=1), AnonymousUser())
        assert result.outcome == "login_redirect"
        assert result.decided_by is not None
        step = result.steps[result.decided_by - 1]
        assert step.kind == "actor_admission"
        assert step.source == "django.contrib.auth.mixins.AccessMixin.handle_no_permission"
        assert step.result == "denied"
        assert calls == []


@pytest.mark.django_db
@pytest.mark.parametrize("discard", [False, True])
def test_plain_ancestry_login_uses_exact_response_and_no_lookup(discard):
    class Plain(ListView):
        def dispatch(self, request, *args, **kwargs):
            response = super().dispatch(request, *args, **kwargs)
            return HttpResponseRedirect(response["Location"]) if discard else response

    def build(sfx):
        parent = ViewSet(model=Publisher, name="protected" + sfx)
        register(ListView, parent)
        child = ViewSet(model=Book, name="plain" + sfx, parent=ParentViewSet(name=parent.name, attribute="publisher"))
        view = register(Plain, child, get=explode)
        return (child, view), [parent, child]

    with isolated_routes(build) as (vs, view):
        kwargs = {vs.get_parent_url_args(first_only=True): 999}
        url = _url(vs, "tested", **kwargs)
        request = RequestFactory().get(url)
        request.user = AnonymousUser()
        assert view.as_view()(request, **kwargs).status_code == 302
        result = trace(url, request.user)
        assert result.outcome == ("error" if discard else "login_redirect")
        if not discard:
            assert result.steps[result.decided_by - 1].kind == "actor_admission"
        assert not [s for s in result.steps if s.kind == "ancestor_lookup"]


@pytest.mark.django_db(transaction=True, databases=["default", "shard"])
@pytest.mark.parametrize("ending", ["allowed", "denied", "error", "database-error"])
def test_default_rollback_preserves_outer_savepoint_and_callbacks(ending):
    callbacks = []

    def gate(self):
        Publisher.objects.create(name="discarded")
        transaction.on_commit(lambda: callbacks.append("trace"))
        if ending == "error":
            raise ValueError("gate error")
        if ending == "database-error":
            Publisher.objects.create(pk=self.kwargs["pk"], name="duplicate")
        return ending != "denied"

    def build(sfx):
        vs = ViewSet(model=Publisher, name="savepoint" + sfx)
        register(DetailViewPermissionRequired, vs, has_permission=gate, get=explode)
        return vs, [vs]

    with isolated_routes(build) as vs:
        user = _user("savepoint")
        with transaction.atomic():
            obj = Publisher.objects.create(name="outer")
            transaction.on_commit(lambda: callbacks.append("outer"))
            result = trace(_url(vs, "tested", pk=obj.pk), user)
            assert result.outcome == ("error" if ending == "database-error" else ending)
            assert list(Publisher.objects.values_list("name", flat=True)) == ["outer"]
            Publisher.objects.create(name="after")
        assert callbacks == ["outer"]
        assert Publisher.objects.count() == 2
        if ending in {"error", "database-error"}:
            expected = "ValueError" if ending == "error" else IntegrityError.__name__
            assert result.steps[result.decided_by - 1].exception["class"] == expected


@pytest.mark.django_db
def test_memory_stores_and_fresh_actor_leave_viewer_untouched(monkeypatch):
    from django.contrib.messages.storage.fallback import FallbackStorage
    from django.contrib.sessions.backends.db import SessionStore

    for name in ("save", "create", "delete", "flush", "cycle_key", "update"):
        monkeypatch.setattr(SessionStore, name, explode)
    monkeypatch.setattr(FallbackStorage, "_store", explode)
    seen = []

    def gate(self):
        actor = self.request.user
        assert not hasattr(actor, "_perm_cache")
        assert not hasattr(actor, "_prefetched_objects_cache")
        seen.append(actor)
        session = self.request.session
        session.update({"a": 1})
        session.save()
        session.create()
        session.cycle_key()
        assert session["a"] == 1
        session.delete()
        session.flush()
        assert not session.items()
        messages.info(self.request, "ephemeral")
        self.request._messages.update(HttpResponse())
        return True

    def build(sfx):
        vs = ViewSet(model=Publisher, name="stores" + sfx)
        register(DetailViewPermissionRequired, vs, has_permission=gate, get=explode)
        return vs, [vs]

    with isolated_routes(build) as vs:
        user = _user("viewer")
        user.groups.add(Group.objects.create(name="viewer group"))
        user = type(user).objects.prefetch_related("groups").get(pk=user.pk)
        user._perm_cache = {"stale"}
        cache = user._prefetched_objects_cache
        obj = Publisher.objects.create(name="object")
        external = AccessRecorder()
        with recording(external):
            result = trace(_url(vs, "tested", pk=obj.pk), user)
            assert get_recorder() is external
            assert external.steps == []
        assert result.outcome == "allowed"
        assert seen[0] is not user
        assert user._perm_cache == {"stale"}
        assert user._prefetched_objects_cache is cache


@pytest.mark.django_db
def test_setup_cannot_replace_the_stub():
    class Setup(DetailView):
        def setup(self, *args, **kwargs):
            super().setup(*args, **kwargs)
            self.get = MethodType(explode, self)

    def build(sfx):
        vs = ViewSet(model=Publisher, name="setup" + sfx)
        register(Setup, vs, get=explode)
        return vs, [vs]

    with isolated_routes(build) as vs:
        obj = Publisher.objects.create(name="object")
        assert trace(_url(vs, "tested", pk=obj.pk), AnonymousUser()).outcome == "allowed"
