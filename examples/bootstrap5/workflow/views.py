import django_tables2 as tables
from crispy_forms.layout import Row
from django.utils.translation import gettext_lazy as _
from project.views import BreadcrumbMixin

from crud_views.lib.crispy import Column6, CrispyDeleteForm, CrispyModelForm, CrispyViewMixin
from crud_views.lib.table import LinkDetailColumn, Table
from crud_views.lib.views import (
    CreateViewPermissionRequired,
    DeleteViewPermissionRequired,
    ListViewPermissionRequired,
    ListViewTableMixin,
    MessageMixin,
    UpdateViewPermissionRequired,
)
from crud_views.lib.viewset import ViewSet
from crud_views_object_detail.lib import ObjectDetailViewPermissionRequired
from crud_views_workflow.lib import WorkflowForm, WorkflowViewPermissionRequired
from workflow.models import Campaign

cv_campaign = ViewSet(model=Campaign, name="campaign", icon_header="fa-solid fa-bullhorn")


class CampaignForm(CrispyModelForm):
    class Meta:
        model = Campaign
        fields = ["name"]

    def get_layout_fields(self):
        return Row(Column6("name"))


class CampaignTable(Table):
    id = LinkDetailColumn()
    name = tables.Column(attrs=Table.ca.w70)
    state = tables.Column(verbose_name=_("state"), accessor="state_badge", order_by="state", attrs=Table.ca.w20)


class CampaignListView(BreadcrumbMixin, ListViewTableMixin, ListViewPermissionRequired):
    cv_viewset = cv_campaign
    table_class = CampaignTable
    cv_list_actions = ["detail", "workflow", "update", "delete"]


class CampaignDetailView(BreadcrumbMixin, ObjectDetailViewPermissionRequired):
    cv_viewset = cv_campaign
    cv_context_actions = ["home", "detail", "update", "workflow", "delete"]
    cv_property_display = [
        {
            "title": _("Campaign"),
            "icon": "fas:bullhorn",
            "properties": [
                "id",
                "name",
                {"path": "state_badge", "title": _("State"), "detail": _("Current workflow state")},
            ],
        },
    ]


class CampaignCreateView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, CreateViewPermissionRequired):
    cv_viewset = cv_campaign
    form_class = CampaignForm
    cv_message_template_code = _("Created campaign “{{ object }}”")


class CampaignUpdateView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, UpdateViewPermissionRequired):
    cv_viewset = cv_campaign
    cv_context_actions = ["home", "detail", "update", "workflow", "delete"]
    form_class = CampaignForm
    cv_message_template_code = _("Updated campaign “{{ object }}”")


class CampaignDeleteView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, DeleteViewPermissionRequired):
    cv_viewset = cv_campaign
    cv_context_actions = ["home", "detail", "update", "workflow", "delete"]
    form_class = CrispyDeleteForm
    cv_message_template_code = _("Deleted campaign “{{ object }}”")


class CampaignWorkflowForm(WorkflowForm):
    class Meta(WorkflowForm.Meta):
        model = Campaign


class CampaignWorkflowView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, WorkflowViewPermissionRequired):
    cv_viewset = cv_campaign
    cv_context_actions = ["list", "detail", "update", "workflow"]
    form_class = CampaignWorkflowForm
