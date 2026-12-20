"""Stale workflow saves with and without django-fsm's opt-in state comparison."""

from contextlib import nullcontext

import pytest
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.translation import override
from django_fsm import ConcurrentTransition

from crud_views_workflow.lib import run_transition
from crud_views_workflow.lib.execution import _WorkflowRefusal
from crud_views_workflow.models import WorkflowInfo
from tests.test1.app.models import Campaign, CampaignState, GuardedCampaign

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
