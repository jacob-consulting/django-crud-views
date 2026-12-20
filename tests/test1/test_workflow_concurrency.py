"""Stale workflow saves with and without django-fsm's opt-in state comparison."""

from contextlib import nullcontext
from functools import wraps

import pytest
from django.contrib.contenttypes.models import ContentType
from django.contrib.messages import ERROR, get_messages
from django.core.exceptions import ValidationError
from django.db import connections, transaction
from django.db.models import QuerySet
from django.urls import reverse
from django.utils.translation import override
from django_fsm import ConcurrentTransition
from lxml import html

from crud_views_workflow.lib import run_transition
from crud_views_workflow.lib.execution import _WorkflowRefusal
from crud_views_workflow.models import WorkflowInfo
from tests.test1.app import views
from tests.test1.app.models import Campaign, CampaignState, GuardedCampaign
from tests.test1.test_workflow_buttons import _assert_descriptions

pytestmark = pytest.mark.django_db(transaction=True)


@pytest.mark.parametrize("outer_atomic", [False, True])
def test_helper_conflict(campaign_new, user_campaign_change, outer_atomic):
    winner = GuardedCampaign.objects.get(pk=campaign_new.pk)
    stale = GuardedCampaign.objects.get(pk=campaign_new.pk)
    info = run_transition(winner, "wf_activate", user=user_campaign_change)

    with transaction.atomic() if outer_atomic else nullcontext():
        with pytest.raises((ValidationError, ConcurrentTransition)) as caught:
            run_transition(stale, "wf_cancel_new", user=user_campaign_change, comment="Cancel the campaign")

        error = caught.value
        assert type(error) is ValidationError
        assert error.code == "concurrent_transition"
        assert error.messages == ["This object was changed in the meantime."]
        with override("de"):
            assert error.messages == ["Dieses Objekt wurde inzwischen geändert."]
        assert isinstance(error.__cause__, _WorkflowRefusal)
        assert isinstance(error.__cause__.__cause__, ConcurrentTransition)

        # A caller's transaction must still be usable after the failed save.
        assert Campaign.objects.get(pk=campaign_new.pk).state == CampaignState.ACTIVE
        assert WorkflowInfo.objects.count() == 1
        saved = WorkflowInfo.objects.get(
            workflow_object_content_type_id=ContentType.objects.get_for_model(Campaign).pk,
            workflow_object_pk=str(campaign_new.pk),
        )
        assert saved.pk == info.pk
        assert saved.user_id == user_campaign_change.pk
        assert saved.transition == "wf_activate"
        assert saved.state_old == CampaignState.NEW
        assert saved.state_new == CampaignState.ACTIVE


def test_unguarded_calls(campaign_new, user_campaign_change, django_assert_num_queries):
    first = Campaign.objects.get(pk=campaign_new.pk)
    stale = Campaign.objects.get(pk=campaign_new.pk)
    content_type = ContentType.objects.get_for_model(Campaign)

    # Warm-cache SQLite baseline for each call: BEGIN, UPDATE, INSERT, COMMIT.
    with django_assert_num_queries(4):
        run_transition(first, "wf_activate", user=user_campaign_change)
    with django_assert_num_queries(4):
        run_transition(stale, "wf_cancel_new", user=user_campaign_change, comment="Cancel the campaign")

    assert Campaign.objects.get(pk=campaign_new.pk).state == CampaignState.CANCELED
    assert WorkflowInfo.objects.count() == 2
    history = WorkflowInfo.objects.filter(
        workflow_object_content_type_id=content_type.pk, workflow_object_pk=str(campaign_new.pk)
    )
    assert list(history.order_by("pk").values_list("transition", flat=True)) == ["wf_activate", "wf_cancel_new"]


@pytest.fixture
def guarded_url(campaign_new):
    return reverse(views.cv_guarded_campaign.get_router_name("workflow"), args=[campaign_new.pk])


def unexpected(*args, **kwargs):
    pytest.fail("A failed transition entered a success hook or commit callback")


@pytest.fixture
def refuse_success(monkeypatch):
    for hook in ("on_transition", "cv_form_valid_hook", "cv_on_commit"):
        monkeypatch.setattr(views.GuardedCampaignWorkflowView, hook, unexpected)


@pytest.mark.usefixtures("refuse_success")
@pytest.mark.parametrize(
    "presentation,atomic,modal",
    [
        ("radio", False, False),
        ("radio", False, True),
        ("radio", True, False),
        ("radio", True, True),
        ("buttons", True, False),
    ],
)
def test_view_conflict(
    client_user_campaign_change, campaign_new, guarded_url, monkeypatch, presentation, atomic, modal
):
    view_class = views.GuardedCampaignWorkflowView
    get_object = view_class.get_object
    seen = {}
    reloads = []

    def race(view, context):
        seen["form"] = context["form"]
        seen["object"] = view.object
        assert view.object.state == CampaignState.NEW
        assert Campaign.objects.filter(pk=view.object.pk).update(state=CampaignState.ACTIVE) == 1

    def reload_object(view, queryset=None):
        if queryset is not None:
            assert queryset.db == "default"
            assert not connections["default"].in_atomic_block
        obj = get_object(view, queryset=queryset)
        if queryset is not None:
            assert obj is not seen["object"]
            reloads.append(obj)
        return obj

    monkeypatch.setattr(Campaign._meta.get_field("state"), "protected", True)
    monkeypatch.setattr(view_class, "cv_atomic", atomic)
    monkeypatch.setattr(view_class, "cv_modal", modal)
    monkeypatch.setattr(view_class, "cv_transition_presentation", presentation)
    monkeypatch.setattr(view_class, "cv_post_hook", race)
    monkeypatch.setattr(view_class, "get_object", reload_object)

    raw_comment = "  Abbrechen und später prüfen  "
    raw_extra = "  zusätzliche Daten  "
    buttons = presentation == "buttons"
    message = "Dieses Objekt wurde inzwischen geändert." if buttons else "This object was changed in the meantime."
    with override("de" if buttons else "en"):
        response = client_user_campaign_change.post(
            guarded_url,
            {"transition": "wf_cancel_new", "comment": raw_comment, "extra": raw_extra},
            headers={"X-CV-Modal": "true"} if modal else {},
        )
        assert response.status_code == (422 if modal else 200)
        form = response.context["form"]
        assert form is seen["form"]
        assert form.data["comment"] == raw_comment
        assert form.data["extra"] == raw_extra
        assert list(form.errors) == ["transition"]
        assert list(form.errors["transition"]) == [message]
        assert form.has_error("transition", "concurrent_transition")
        document = html.fromstring(response.content.decode(response.charset))
        error_id = f"error_1_{form['transition'].auto_id}"
        assert document.get_element_by_id(error_id).text_content().strip() == message

    (fresh,) = reloads
    assert response.context["object"] is fresh
    assert fresh.state == CampaignState.ACTIVE
    (comment,) = document.cssselect('textarea[name="comment"]')
    (extra,) = document.cssselect('input[name="extra"]')
    # lxml retains the initial newline from Django's textarea template.
    assert comment.text_content().removeprefix("\n") == raw_comment
    assert extra.get("value") == raw_extra
    expected = ["wf_cancel_active", "wf_done"]
    field = form.fields["transition"]
    assert sorted(name for name, _ in field.choices) == expected
    if buttons:
        assert sorted(action["name"] for action in field.widget.actions) == expected
        controls = document.cssselect('button[name="transition"]')
        _assert_descriptions(document, [form])
        for button in controls:
            assert error_id in button.get("aria-describedby", "").split()
    else:
        controls = document.cssselect('input[type="radio"][name="transition"]')
    assert sorted(control.get("value") for control in controls) == expected
    assert Campaign.objects.get(pk=campaign_new.pk).state == CampaignState.ACTIVE
    assert not WorkflowInfo.objects.exists()
    assert not list(get_messages(response.wsgi_request))


@pytest.mark.usefixtures("refuse_success")
@pytest.mark.parametrize("modal", [True, False], ids=["modal", "page"])
@pytest.mark.parametrize("language,presentation", [("en", "radio"), ("en", "buttons"), ("de", "radio")])
def test_view_terminal_conflict(
    client_user_campaign_change, campaign_active, monkeypatch, language, presentation, modal
):
    seen = {}

    def race(view, context):
        seen["form"] = context["form"]
        seen["object"] = view.object
        assert view.object.state == CampaignState.ACTIVE
        assert Campaign.objects.filter(pk=view.object.pk).update(state=CampaignState.SUCCESS) == 1

    view_class = views.GuardedCampaignWorkflowView
    monkeypatch.setattr(view_class, "cv_modal", modal)
    monkeypatch.setattr(view_class, "cv_transition_presentation", presentation)
    monkeypatch.setattr(view_class, "cv_post_hook", race)
    url = reverse(views.cv_guarded_campaign.get_router_name("workflow"), args=[campaign_active.pk])
    raw_comment = "  Abbrechen und später prüfen  "
    raw_extra = "  zusätzliche Daten  "
    message = (
        "Dieses Objekt wurde inzwischen geändert." if language == "de" else "This object was changed in the meantime."
    )
    with override(language):
        response = client_user_campaign_change.post(
            url,
            {"transition": "wf_cancel_active", "comment": raw_comment, "extra": raw_extra},
            headers={"X-CV-Modal": "true"} if modal else {},
        )
        assert response.status_code == (422 if modal else 200)
        template = (
            "crud_views/view_custom_form.content.html" if modal else "crud_views_workflow/view_workflow.action.html"
        )
        assert template in [item.name for item in response.templates]
        form = response.context["form"]
        assert form is seen["form"]
        assert form.is_bound
        assert form.data["comment"] == raw_comment
        assert form.data["extra"] == raw_extra
        assert form.errors == {"transition": [message]}
        assert form.has_error("transition", "concurrent_transition")

    fresh = response.context["object"]
    assert fresh is not seen["object"]
    assert fresh.state == CampaignState.SUCCESS
    assert response.context["has_workflow_choices"] is False
    field = form.fields["transition"]
    assert not list(field.choices)
    if presentation == "buttons":
        assert not field.widget.actions
    assert Campaign.objects.get(pk=campaign_active.pk).state == CampaignState.SUCCESS
    assert not WorkflowInfo.objects.exists()
    assert not list(get_messages(response.wsgi_request))

    document = html.fromstring(response.content.decode(response.charset))
    assert document.text_content().count(message) == 1
    assert not document.cssselect('[name="transition"], form.cv-form [type="submit"]')
    if modal and presentation == "buttons":
        (group,) = document.cssselect('.is-invalid[role="group"]')
        (feedback,) = document.cssselect(".invalid-feedback")
        error_id = f"error_1_{form['transition'].auto_id}"
        assert error_id in group.get("aria-describedby", "").split()
        assert document.get_element_by_id(error_id).text_content().strip() == message
        _assert_descriptions(document, [form])
    else:
        (feedback,) = document.cssselect('.alert-danger[role="alert"]')
    assert feedback.text_content().strip() == message
    if modal:
        (owner,) = document.cssselect("form.cv-form")
        (extra,) = owner.cssselect('input[name="extra"]')
        assert extra.get("value") == raw_extra
        assert extra in feedback.xpath("following::input")
        (comment,) = owner.cssselect('input[type="hidden"][name="comment"]')
        assert comment.get("value") == raw_comment
        (cancel,) = owner.cssselect("button")
        assert cancel.get("name") == "reset"
        assert cancel.get("type") == "button"
    else:
        notice = (
            "Für den aktuellen Zustand sind keine Workflow-Schritte verfügbar."
            if language == "de"
            else "There are no workflow steps available from the current state."
        )
        assert notice in document.text_content()
        assert not document.cssselect('form.cv-form, input[name="csrfmiddlewaretoken"]')


def test_update_redirect(client_user_campaign_change, user_campaign_change, campaign_new, monkeypatch):
    original_name = campaign_new.name
    url = reverse(views.cv_guarded_campaign.get_router_name("update"), args=[campaign_new.pk])

    def activate_winner(view, context):
        assert view.object.state == CampaignState.NEW
        assert context["form"].instance is view.object
        winner = GuardedCampaign.objects.get(pk=view.object.pk)
        run_transition(winner, "wf_activate", user=view.request.user)

    monkeypatch.setattr(views.GuardedCampaignUpdateView, "cv_post_hook", activate_winner)
    client_user_campaign_change.raise_request_exception = False
    response = client_user_campaign_change.post(f"{url}?source=list", {"name": "Stale edit"})
    assert response.status_code == 302
    assert response["Location"] == url

    fresh = client_user_campaign_change.get(response["Location"])
    assert fresh.status_code == 200
    assert fresh.context["object"].state == CampaignState.ACTIVE
    (message,) = get_messages(fresh.wsgi_request)
    assert message.level == ERROR
    assert str(message) == "This object was changed in the meantime."
    document = html.fromstring(fresh.content.decode(fresh.charset))
    (name,) = document.cssselect('input[name="name"]')
    assert name.get("value") == original_name

    stored = Campaign.objects.get(pk=campaign_new.pk)
    assert stored.name == original_name
    assert stored.state == CampaignState.ACTIVE
    info = WorkflowInfo.objects.get()
    assert info.transition == "wf_activate"
    assert info.user_id == user_campaign_change.pk
    assert info.workflow_object_content_type_id == ContentType.objects.get_for_model(Campaign).pk
    assert info.workflow_object_pk == str(campaign_new.pk)


@pytest.mark.usefixtures("refuse_success")
def test_view_old_page(client_user_campaign_change, campaign_new, guarded_url):
    Campaign.objects.filter(pk=campaign_new.pk).update(state=CampaignState.ACTIVE)
    response = client_user_campaign_change.post(
        guarded_url, {"transition": "wf_cancel_new", "comment": "Cancel the campaign", "extra": "Old page"}
    )
    assert response.status_code == 200
    form = response.context["form"]
    assert form.has_error("transition", "invalid_choice")
    assert sorted(name for name, _ in form.fields["transition"].choices) == ["wf_cancel_active", "wf_done"]
    assert Campaign.objects.get(pk=campaign_new.pk).state == CampaignState.ACTIVE
    assert not WorkflowInfo.objects.exists()
    assert not list(get_messages(response.wsgi_request))


@pytest.mark.usefixtures("refuse_success")
def test_view_override_conflict(client_user_campaign_change, campaign_new, guarded_url, monkeypatch):
    def fail_save(obj, **kwargs):
        raise ConcurrentTransition()

    monkeypatch.setattr(GuardedCampaign, "save", fail_save)
    response = client_user_campaign_change.post(guarded_url, {"transition": "wf_activate", "extra": "Save override"})
    assert response.status_code == 200
    form = response.context["form"]
    assert form.has_error("transition", "concurrent_transition")
    assert list(form.errors["transition"]) == ["This object was changed in the meantime."]
    assert Campaign.objects.get(pk=campaign_new.pk).state == CampaignState.NEW
    assert not WorkflowInfo.objects.exists()
    assert not list(get_messages(response.wsgi_request))


@pytest.mark.parametrize(
    "path,stage,error_type",
    [
        ("post", "transition", ConcurrentTransition),
        ("post", "history", ConcurrentTransition),
        ("post", "on_transition", ConcurrentTransition),
        ("post", "cv_form_valid_hook", ConcurrentTransition),
        ("post", "business", ConcurrentTransition),
        ("post", "save", RuntimeError),
        ("post", "save", ValidationError),
        ("helper", "transition", ConcurrentTransition),
        ("helper", "save", ValidationError),
    ],
)
def test_propagate_conflict(
    client_user_campaign_change, user_campaign_change, campaign_new, guarded_url, monkeypatch, path, stage, error_type
):
    view_class = views.GuardedCampaignWorkflowView
    error = error_type("Save validation defect") if error_type is ValidationError else error_type()
    calls = []

    def fail_hook(*args, **kwargs):
        calls.append(stage)
        assert connections["default"].in_atomic_block
        Campaign.objects.filter(pk=campaign_new.pk).update(name="Must roll back")
        raise error

    if stage == "transition":

        @wraps(GuardedCampaign.wf_activate)
        def fail_transition(obj, *, by, comment):
            fail_hook()

        monkeypatch.setattr(GuardedCampaign, "wf_activate", fail_transition)
    elif stage == "history":
        create = QuerySet.create

        def fail_history(queryset, **kwargs):
            result = create(queryset, **kwargs)
            if queryset.model is WorkflowInfo:
                fail_hook()
            return result

        monkeypatch.setattr(QuerySet, "create", fail_history)
    elif stage == "business":
        form_valid = view_class.cv_form_valid

        def fail_business(view, context):
            # Only the engine recheck fails. The form passed its earlier check.
            monkeypatch.setattr(GuardedCampaign, "workflow_check_transition", fail_hook)
            return form_valid(view, context)

        monkeypatch.setattr(view_class, "cv_form_valid", fail_business)
    elif stage == "save":
        monkeypatch.setattr(GuardedCampaign, "save", fail_hook)
    else:
        monkeypatch.setattr(view_class, stage, fail_hook)

    monkeypatch.setattr(view_class, "cv_on_commit", unexpected)
    with pytest.raises(error_type) as caught:
        if path == "helper":
            obj = GuardedCampaign.objects.get(pk=campaign_new.pk)
            run_transition(obj, "wf_activate", user=user_campaign_change)
        else:
            client_user_campaign_change.post(guarded_url, {"transition": "wf_activate", "extra": "Valid input"})
    assert caught.value is error
    assert calls == [stage]
    persisted = Campaign.objects.get(pk=campaign_new.pk)
    assert persisted.state == CampaignState.NEW
    assert persisted.name == campaign_new.name
    assert not WorkflowInfo.objects.exists()
