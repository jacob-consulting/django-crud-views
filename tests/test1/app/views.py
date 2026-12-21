import django_filters
import django_tables2 as tables
from crispy_forms.layout import Layout, Row
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.forms import modelform_factory
from django.forms.fields import CharField
from django.shortcuts import redirect
from django.utils.translation import gettext as _
from django_fsm import ConcurrentTransition

from crud_views.lib.crispy import Column4, Column6, Column12, CrispyDeleteForm, CrispyModelForm, CrispyViewMixin
from crud_views.lib.crispy.form import CrispyForm
from crud_views.lib.table import LinkDetailColumn, Table, UUIDLinkDetailColumn
from crud_views.lib.view import CardAction, ContextButton, ParentContextButton
from crud_views.lib.views import (
    ActionViewPermissionRequired,
    CardListViewPermissionRequired,
    CreateViewParentMixin,
    CreateViewPermissionRequired,
    DeleteViewPermissionRequired,
    DetailViewPermissionRequired,
    ListViewPermissionRequired,
    ListViewTableFilterMixin,
    ListViewTableMixin,
    MessageMixin,
    OrderedDownViewPermissionRequired,
    OrderedUpViewPermissionRequired,
    UpdateViewPermissionRequired,
)
from crud_views.lib.views.form import CustomFormNoObjectViewPermissionRequired, CustomFormViewPermissionRequired
from crud_views.lib.views.list import ListViewFilterFormHelper
from crud_views.lib.views.manage import ManageView
from crud_views.lib.viewset import ParentViewSet, ViewSet, context_buttons_default
from crud_views_guardian.lib.views import (
    GuardianCardListViewPermissionRequired,
    GuardianCreateViewPermissionRequired,
    GuardianDeleteViewPermissionRequired,
    GuardianDetailViewPermissionRequired,
    GuardianListViewPermissionRequired,
    GuardianUpdateViewPermissionRequired,
)
from crud_views_guardian.lib.viewset import GuardianViewSet
from crud_views_object_detail.lib import ObjectDetailMixin, ObjectDetailViewPermissionRequired
from crud_views_polymorphic.lib import (
    PolymorphicCreateSelectViewPermissionRequired,
    PolymorphicCreateViewPermissionRequired,
    PolymorphicDetailViewPermissionRequired,
    PolymorphicUpdateViewPermissionRequired,
)
from crud_views_polymorphic.lib.create_select import PolymorphicContentTypeForm
from crud_views_polymorphic.lib.delete import PolymorphicDeleteViewPermissionRequired
from crud_views_workflow.lib.forms import WorkflowForm
from crud_views_workflow.lib.views import WorkflowViewPermissionRequired
from tests.test1.app.models import (
    Author,
    Book,
    Campaign,
    Car,
    Genre,
    GuardedCampaign,
    Publisher,
    Truck,
    Vehicle,
    WorkflowRequest,
)

cv_author = ViewSet(model=Author, name="author", icon_header="fa-regular fa-user")


class AuthorTable(Table):
    id = UUIDLinkDetailColumn()
    first_name = tables.Column()
    last_name = tables.Column()
    pseudonym = tables.Column()


class AuthorListView(ListViewTableMixin, ListViewPermissionRequired):
    table_class = AuthorTable

    cv_viewset = cv_author
    cv_list_actions = [
        "detail",
        "update",
        "delete",  # "up", "down", "redirect_child"
    ]


class AuthorCardListView(CardListViewPermissionRequired):
    cv_viewset = cv_author
    cv_card_actions = [
        CardAction(key="detail", label="Details", variant="primary", flex=True),
        CardAction(key="update", label="Edit"),
        CardAction(key="delete", label_mode="icon", variant="tertiary"),
    ]


class AuthorDetailView(ObjectDetailViewPermissionRequired):
    cv_viewset = cv_author

    cv_property_display = [
        {
            "title": "Attributes",
            "properties": [
                "full_name",
                "first_name",
                "last_name",
                "pseudonym",
            ],
        },
    ]


class AuthorForm(CrispyModelForm):
    submit_label = "Create"

    class Meta:
        model = Author
        fields = ["first_name", "last_name", "pseudonym"]

    def get_layout_fields(self):
        return Row(Column4("first_name"), Column4("last_name"), Column4("pseudonym"))


class AuthorCreateView(CrispyViewMixin, CreateViewPermissionRequired):
    form_class = AuthorForm
    cv_viewset = cv_author


class AuthorUpdateView(CrispyViewMixin, UpdateViewPermissionRequired):
    form_class = AuthorForm
    cv_viewset = cv_author


class AuthorDeleteView(CrispyViewMixin, DeleteViewPermissionRequired):
    form_class = CrispyDeleteForm
    cv_viewset = cv_author


class AuthorUpView(OrderedUpViewPermissionRequired):
    cv_viewset = cv_author


class AuthorDownView(OrderedDownViewPermissionRequired):
    cv_viewset = cv_author


class AuthorPingView(ActionViewPermissionRequired):
    cv_key = "ping"
    cv_path = "ping"
    cv_viewset = cv_author
    cv_icon_action = "fa-solid fa-bolt"  # an icon-only row button needs an icon (#264)
    cv_backend_only = True
    cv_action_label_template_code = "Ping"
    cv_action_short_label_template_code = "Ping"
    cv_message_template_code = "Pinged »{{ object }}«"
    cv_message_template_error_code = "Ping failed for »{{ object }}«"

    def action(self, context):
        # result controllable from the request for testing both branches
        return self.request.GET.get("fail") != "1"


class AuthorSilentPingView(ActionViewPermissionRequired):
    cv_key = "ping_silent"
    cv_path = "ping-silent"
    cv_viewset = cv_author
    cv_backend_only = True
    cv_action_label_template_code = "Silent ping"
    cv_action_short_label_template_code = "Silent ping"

    def action(self, context):
        return True


class AuthorMutedPingView(ActionViewPermissionRequired):
    cv_key = "ping_muted"
    cv_path = "ping-muted"
    cv_viewset = cv_author
    cv_backend_only = True
    cv_action_label_template_code = "Muted ping"
    cv_action_short_label_template_code = "Muted ping"
    cv_action_messages = False
    cv_message_template_code = "Should not appear"

    def action(self, context):
        return True


class AuthorHookPingView(ActionViewPermissionRequired):
    cv_key = "ping_hook"
    cv_path = "ping-hook"
    cv_viewset = cv_author
    cv_backend_only = True
    cv_action_label_template_code = "Hook ping"
    cv_action_short_label_template_code = "Hook ping"

    def action(self, context):
        return True

    def cv_action_success_hook(self, context):
        self.object.pseudonym = "hooked"
        self.object.save()


class AuthorContactForm(CrispyModelForm):
    from django.forms.fields import CharField as _CharField

    subject = _CharField(label="Subject", required=True)
    body = _CharField(label="Body", required=True)

    class Meta:
        model = Author
        fields = ["subject", "body"]

    def get_layout_fields(self):
        from crud_views.lib.crispy import Column12

        return Column12("subject"), Column12("body")


class AuthorContactView(CrispyViewMixin, MessageMixin, CustomFormViewPermissionRequired):
    cv_key = "contact"
    cv_path = "contact"
    cv_viewset = cv_author
    form_class = AuthorContactForm
    cv_message_template_code = "Contacted author »{{ object }}«"
    cv_header_template_code = "Contact Author"
    cv_paragraph_template_code = "Send a message to the Author"

    def cv_form_valid(self, context):
        pass


# --- Author Wide Card (custom cv_card_container_class) ---

cv_author_wide_card = ViewSet(model=Author, name="author_wide_card")


class AuthorWideCardListView(CardListViewPermissionRequired):
    cv_viewset = cv_author_wide_card
    cv_card_container_class = "col-md-12"
    cv_card_actions = [
        CardAction(key="detail", label="Details", variant="primary", flex=True),
        CardAction(key="update", label="Edit"),
    ]


class AuthorWideCardDetailView(ObjectDetailViewPermissionRequired):
    cv_viewset = cv_author_wide_card


class AuthorWideCardCreateView(CrispyViewMixin, CreateViewPermissionRequired):
    form_class = AuthorForm
    cv_viewset = cv_author_wide_card


class AuthorWideCardUpdateView(CrispyViewMixin, UpdateViewPermissionRequired):
    form_class = AuthorForm
    cv_viewset = cv_author_wide_card
    cv_cancel_key = "detail"
    cv_cancel_keys = ["list", "detail"]


# --- Author Custom Detail (DetailView without ObjectDetailMixin) ---

cv_author_custom_detail = ViewSet(model=Author, name="author_custom_detail")


class AuthorCustomDetailListView(ListViewPermissionRequired):
    cv_viewset = cv_author_custom_detail


class AuthorCustomDetailView(DetailViewPermissionRequired):
    cv_viewset = cv_author_custom_detail
    template_name = "app/author_detail_custom.html"


# --- Author detail-only (no list/card view: the default "home" context button has no target) ---

cv_author_detail_only = ViewSet(model=Author, name="author_detail_only")


class AuthorDetailOnlyView(ObjectDetailViewPermissionRequired):
    cv_viewset = cv_author_detail_only
    cv_property_display = [{"title": "Author", "properties": ["first_name", "last_name"]}]


# --- Publisher (INT PK) ---

cv_publisher = ViewSet(
    model=Publisher,
    name="publisher",
)


class PublisherTable(Table):
    id = LinkDetailColumn()
    name = tables.Column()


class PublisherFilterFormHelper(ListViewFilterFormHelper):
    layout = Layout(Row(Column4("name")))


class PublisherFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model = Publisher
        fields = ["name"]


class PublisherListView(ListViewTableMixin, ListViewTableFilterMixin, ListViewPermissionRequired):
    table_class = PublisherTable
    filterset_class = PublisherFilter
    formhelper_class = PublisherFilterFormHelper
    cv_viewset = cv_publisher
    cv_list_actions = ["detail", "update", "delete"]


class PublisherDetailView(ObjectDetailViewPermissionRequired):
    cv_viewset = cv_publisher
    cv_property_display = [
        {
            "title": "Attributes",
            "properties": ["name"],
        },
    ]


class PublisherForm(CrispyModelForm):
    submit_label = "Create"

    class Meta:
        model = Publisher
        fields = ["name"]

    def get_layout_fields(self):
        return Row(Column4("name"))


class PublisherCreateView(CrispyViewMixin, MessageMixin, CreateViewPermissionRequired):
    form_class = PublisherForm
    cv_viewset = cv_publisher


class PublisherUpdateView(CrispyViewMixin, MessageMixin, UpdateViewPermissionRequired):
    form_class = PublisherForm
    cv_viewset = cv_publisher


class PublisherDeleteView(CrispyViewMixin, MessageMixin, DeleteViewPermissionRequired):
    form_class = CrispyDeleteForm
    cv_viewset = cv_publisher


class PublisherCardListView(CardListViewPermissionRequired):
    cv_viewset = cv_publisher
    cv_card_actions = [
        CardAction(key="detail", label="Details", variant="primary", flex=True),
        CardAction(child_name="book", child_key="list", label="Books"),
    ]


# --- Publisher Order Demo (card with ordering, paging, filter) ---

cv_publisher_order = ViewSet(
    model=Publisher,
    name="publisher_order",
)


class PublisherOrderFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model = Publisher
        fields = ["name"]


class PublisherOrderCardListView(ListViewTableFilterMixin, CardListViewPermissionRequired):
    cv_viewset = cv_publisher_order
    cv_order_fields = ["name", ("id", "ID")]
    cv_order_default = "-name"
    paginate_by = 2
    filterset_class = PublisherOrderFilter
    formhelper_class = PublisherFilterFormHelper
    cv_card_actions = []


# --- Publisher Signed Order Demo (card with direction encoded in the order choices, no dir buttons) ---

cv_publisher_signed_order = ViewSet(
    model=Publisher,
    name="publisher_signed_order",
)


class PublisherSignedOrderCardListView(ListViewTableFilterMixin, CardListViewPermissionRequired):
    cv_viewset = cv_publisher_signed_order
    # signed entries: direction is part of the choice; "+" is accepted and normalised to the bare name
    cv_order_fields = [("-name", "Name Z-A"), ("+name", "Name A-Z"), "id", "-id"]
    cv_order_default = "-name"
    paginate_by = 2
    filterset_class = PublisherOrderFilter
    formhelper_class = PublisherFilterFormHelper
    cv_card_actions = []


# --- Book (INT PK, child of Publisher) ---

cv_book = ViewSet(
    model=Book,
    name="book",
    parent=ParentViewSet(name="publisher"),
    # the shared Publisher ViewSet has no icon: readers who hold the Publisher ancestor grant see the parent
    # action, so it renders with its label (strict mode rejects an icon-only button without an icon)
    context_actions_label_mode={"parent": "label"},
)


class BookTable(Table):
    id = LinkDetailColumn()
    title = tables.Column()


class BookListView(ListViewTableMixin, ListViewPermissionRequired):
    table_class = BookTable
    cv_viewset = cv_book
    cv_list_actions = ["detail", "update", "delete"]


class BookDetailView(ObjectDetailViewPermissionRequired):
    cv_viewset = cv_book
    cv_property_display = [
        {
            "title": "Attributes",
            "properties": ["title"],
        },
    ]


class BookForm(CrispyModelForm):
    submit_label = "Create"

    class Meta:
        model = Book
        fields = ["title"]

    def get_layout_fields(self):
        return Row(Column4("title"))


class BookCreateView(CrispyViewMixin, CreateViewParentMixin, CreateViewPermissionRequired):
    form_class = BookForm
    cv_viewset = cv_book


class BookUpdateView(CrispyViewMixin, UpdateViewPermissionRequired):
    form_class = BookForm
    cv_viewset = cv_book


class BookDeleteView(CrispyViewMixin, DeleteViewPermissionRequired):
    form_class = CrispyDeleteForm
    cv_viewset = cv_book


# --- Genre (INT PK, many-to-many child of Publisher; transaction tests) ---

cv_genre = ViewSet(
    model=Genre,
    name="genre",
    parent=ParentViewSet(name="publisher", attribute="publishers", many_to_many_through_attribute="genres"),
)


class GenreForm(CrispyModelForm):
    submit_label = "Create"

    class Meta:
        model = Genre
        fields = ["name"]

    def get_layout_fields(self):
        return Row(Column4("name"))


class GenreListView(ListViewPermissionRequired):
    cv_viewset = cv_genre


class GenreCreateView(CrispyViewMixin, CreateViewParentMixin, CreateViewPermissionRequired):
    form_class = GenreForm
    cv_viewset = cv_genre


# --- Contract (second child of publisher, sibling of book) ---

from tests.test1.app.models import Contract  # noqa: E402

cv_contract = ViewSet(
    model=Contract,
    name="contract",
    parent=ParentViewSet(name="publisher"),
    icon_header="fa-solid fa-file-contract",
    context_actions_label_mode={"parent": "label"},  # see cv_book: the shared Publisher ViewSet has no icon
)


class ContractTable(Table):
    id = LinkDetailColumn()
    title = tables.Column()


class ContractListView(ListViewTableMixin, ListViewPermissionRequired):
    table_class = ContractTable
    cv_viewset = cv_contract
    cv_list_actions = ["detail"]


class ContractDetailView(ObjectDetailViewPermissionRequired):
    cv_viewset = cv_contract
    cv_property_display = [
        {
            "title": "Attributes",
            "properties": ["title"],
        },
    ]


# --- Vehicle (polymorphic) ---

cv_vehicle = ViewSet(
    model=Vehicle,
    name="vehicle",
)


class VehicleTable(Table):
    id = LinkDetailColumn()
    name = tables.Column()


class VehicleListView(ListViewTableMixin, ListViewPermissionRequired):
    table_class = VehicleTable
    cv_viewset = cv_vehicle
    cv_list_actions = ["detail", "update", "delete"]
    cv_context_actions = ["create_select"]


_CarForm = modelform_factory(Car, fields=["name", "doors"])


class CarForm(CrispyForm, _CarForm):
    def get_layout_fields(self):
        return Row(Column6("name"), Column6("doors"))


_TruckForm = modelform_factory(Truck, fields=["name", "payload_tons"])


class TruckForm(CrispyForm, _TruckForm):
    def get_layout_fields(self):
        return Row(Column6("name"), Column6("payload_tons"))


class CrispyVehicleContentTypeForm(CrispyForm, PolymorphicContentTypeForm):
    submit_label = "Select"

    def get_layout_fields(self):
        return Row(Column4("polymorphic_ctype_id"))


class VehicleCreateSelectView(CrispyViewMixin, PolymorphicCreateSelectViewPermissionRequired):
    form_class = CrispyVehicleContentTypeForm
    cv_viewset = cv_vehicle


class VehicleCreateView(CrispyViewMixin, PolymorphicCreateViewPermissionRequired):
    cv_viewset = cv_vehicle
    polymorphic_forms = {
        Car: CarForm,
        Truck: TruckForm,
    }


class VehicleUpdateView(CrispyViewMixin, PolymorphicUpdateViewPermissionRequired):
    cv_viewset = cv_vehicle
    polymorphic_forms = {
        Car: CarForm,
        Truck: TruckForm,
    }


class VehicleDeleteView(CrispyViewMixin, PolymorphicDeleteViewPermissionRequired):
    form_class = CrispyDeleteForm
    cv_viewset = cv_vehicle


class VehicleDetailView(ObjectDetailMixin, PolymorphicDetailViewPermissionRequired):
    cv_viewset = cv_vehicle
    cv_property_display = [
        {
            "title": "Attributes",
            "properties": ["name"],
        },
    ]


# --- Campaign (workflow) ---

cv_campaign = ViewSet(
    model=Campaign,
    name="campaign",
)


class CampaignTable(Table):
    id = LinkDetailColumn()
    name = tables.Column()
    state = tables.Column(accessor="state_badge", order_by="state")


class CampaignListView(ListViewTableMixin, ListViewPermissionRequired):
    cv_viewset = cv_campaign
    cv_list_actions = ["detail", "workflow", "update", "delete"]
    table_class = CampaignTable


class CampaignDetailView(ObjectDetailViewPermissionRequired):
    cv_viewset = cv_campaign
    # cv_campaign only registers list/detail/workflow (no update/delete) — override the
    # ObjectDetailView default (which assumes update/delete exist) to match the real ViewSet.
    cv_context_actions = ["list", "detail", "workflow"]
    cv_property_display = [
        {
            "title": "Attributes",
            "properties": ["name", "state"],
        },
    ]


class CampaignWorkflowForm(WorkflowForm):
    class Meta(WorkflowForm.Meta):
        model = Campaign


class CampaignWorkflowView(CrispyViewMixin, MessageMixin, WorkflowViewPermissionRequired):
    cv_context_actions = ["list", "detail", "workflow"]
    cv_viewset = cv_campaign
    form_class = CampaignWorkflowForm


cv_guarded_campaign = ViewSet(model=GuardedCampaign, name="guarded_campaign")


class GuardedCampaignWorkflowForm(WorkflowForm):
    extra = CharField()

    class Meta(WorkflowForm.Meta):
        model = GuardedCampaign

    def get_layout_fields(self):
        return (*super().get_layout_fields(), Row(Column4("extra")))


class GuardedCampaignWorkflowView(CrispyViewMixin, MessageMixin, WorkflowViewPermissionRequired):
    cv_viewset = cv_guarded_campaign
    form_class = GuardedCampaignWorkflowForm
    cv_context_actions = ["workflow"]
    cv_success_key = "workflow"
    cv_cancel_key = None


class GuardedCampaignUpdateForm(CrispyModelForm):
    class Meta:
        model = GuardedCampaign
        fields = ["name"]

    def get_layout_fields(self):
        return Row(Column4("name"))


class GuardedCampaignUpdateView(CrispyViewMixin, MessageMixin, UpdateViewPermissionRequired):
    cv_viewset = cv_guarded_campaign
    form_class = GuardedCampaignUpdateForm
    cv_context_actions = ["workflow"]
    cv_success_key = "workflow"
    cv_cancel_key = None

    def post(self, request, *args, **kwargs):
        try:
            return super().post(request, *args, **kwargs)
        except ConcurrentTransition:
            messages.error(request, _("This object was changed in the meantime."))
            return redirect(request.path)


cv_workflowrequest = ViewSet(model=WorkflowRequest, name="workflowrequest")


class WorkflowRequestListView(ListViewPermissionRequired):
    cv_viewset = cv_workflowrequest
    cv_list_actions = ["detail", "workflow"]
    cv_context_actions = ["list"]


class WorkflowRequestDetailView(DetailViewPermissionRequired):
    cv_viewset = cv_workflowrequest
    cv_context_actions = ["list", "detail", "workflow"]


class WorkflowRequestWorkflowForm(WorkflowForm):
    class Meta(WorkflowForm.Meta):
        model = WorkflowRequest


class WorkflowRequestWorkflowView(CrispyViewMixin, MessageMixin, WorkflowViewPermissionRequired):
    cv_viewset = cv_workflowrequest
    cv_permission = "view"
    cv_context_actions = ["list", "detail", "workflow"]
    form_class = WorkflowRequestWorkflowForm


# Guardian viewsets for guardian integration tests

cv_guardian_author = GuardianViewSet(
    model=Author,
    name="guardian_author",
    icon_header="fa-regular fa-user",
)


class GuardianAuthorListView(ListViewTableMixin, GuardianListViewPermissionRequired):
    table_class = AuthorTable
    cv_viewset = cv_guardian_author
    cv_list_actions = ["detail", "update", "delete"]


class GuardianAuthorDetailView(ObjectDetailMixin, GuardianDetailViewPermissionRequired):
    cv_viewset = cv_guardian_author


class GuardianAuthorCreateView(CrispyViewMixin, GuardianCreateViewPermissionRequired):
    form_class = AuthorForm
    cv_viewset = cv_guardian_author


class GuardianAuthorUpdateView(CrispyViewMixin, GuardianUpdateViewPermissionRequired):
    form_class = AuthorForm
    cv_viewset = cv_guardian_author


class GuardianAuthorDeleteView(CrispyViewMixin, GuardianDeleteViewPermissionRequired):
    form_class = CrispyDeleteForm
    cv_viewset = cv_guardian_author


class GuardianAuthorCardListView(GuardianCardListViewPermissionRequired):
    cv_viewset = cv_guardian_author
    cv_card_actions = [
        CardAction(key="detail", label="Details", variant="primary", flex=True),
        CardAction(key="update", label="Edit"),
    ]


cv_guardian_publisher = GuardianViewSet(
    model=Publisher,
    name="guardian_publisher",
    icon_header="fa-regular fa-building",
)


class GuardianPublisherListView(ListViewTableMixin, GuardianListViewPermissionRequired):
    table_class = PublisherTable
    cv_viewset = cv_guardian_publisher
    cv_list_actions = ["detail", "update", "delete"]


class GuardianPublisherDetailView(ObjectDetailMixin, GuardianDetailViewPermissionRequired):
    cv_viewset = cv_guardian_publisher


class GuardianPublisherCreateView(CrispyViewMixin, GuardianCreateViewPermissionRequired):
    form_class = PublisherForm
    cv_viewset = cv_guardian_publisher


class GuardianPublisherUpdateView(CrispyViewMixin, GuardianUpdateViewPermissionRequired):
    form_class = PublisherForm
    cv_viewset = cv_guardian_publisher


class GuardianPublisherDeleteView(CrispyViewMixin, GuardianDeleteViewPermissionRequired):
    form_class = CrispyDeleteForm
    cv_viewset = cv_guardian_publisher


cv_guardian_book = GuardianViewSet(
    model=Book,
    name="guardian_book",
    parent=ParentViewSet(name="guardian_publisher", attribute="publisher"),
    icon_header="fa-regular fa-address-book",
    # ancestor policy (phase 06.18): the defaults — Read view/view, Write change/view — on the strict Guardian
    # Publisher ancestor replace the removed cv_guardian_parent_permission="view" /
    # cv_guardian_parent_create_permission="change" (list/detail/create unchanged; update/delete now need change)
    context_buttons=[
        *context_buttons_default(),
        ContextButton(key="create_button", key_target="create"),  # key != key_target
        ParentContextButton(key="publisher_detail", key_target="detail"),  # → object-gated parent detail
        ParentContextButton(
            key="publisher_detail_labeled", key_target="detail", label_template_code="Publisher Home"
        ),  # → parent detail with a custom label
    ],
)


class GuardianBookListView(ListViewTableMixin, GuardianListViewPermissionRequired):
    table_class = BookTable
    cv_viewset = cv_guardian_book
    cv_list_actions = ["detail", "update", "delete"]


class GuardianBookDetailView(ObjectDetailMixin, GuardianDetailViewPermissionRequired):
    cv_viewset = cv_guardian_book


class GuardianBookCreateView(CrispyViewMixin, CreateViewParentMixin, GuardianCreateViewPermissionRequired):
    form_class = BookForm
    cv_viewset = cv_guardian_book


class GuardianBookUpdateView(CrispyViewMixin, GuardianUpdateViewPermissionRequired):
    form_class = BookForm
    cv_viewset = cv_guardian_book


class GuardianBookDeleteView(CrispyViewMixin, GuardianDeleteViewPermissionRequired):
    form_class = CrispyDeleteForm
    cv_viewset = cv_guardian_book


# --- Guardian Publisher Cascade (INT PK, Guardian + cv_show_related_objects=True) ---

cv_guardian_publisher_cascade = GuardianViewSet(
    model=Publisher,
    name="guardian_publisher_cascade",
    icon_header="fa-regular fa-building",
)


class GuardianPublisherCascadeListView(ListViewTableMixin, GuardianListViewPermissionRequired):
    table_class = PublisherTable
    cv_viewset = cv_guardian_publisher_cascade


class GuardianPublisherCascadeDeleteView(CrispyViewMixin, GuardianDeleteViewPermissionRequired):
    form_class = CrispyDeleteForm
    cv_viewset = cv_guardian_publisher_cascade
    cv_show_related_objects = True


# --- Publisher Cascade (INT PK, cv_show_related_objects=True) ---

cv_publisher_cascade = ViewSet(
    model=Publisher,
    name="publisher_cascade",
)


class PublisherCascadeTable(PublisherTable):
    # This fixture has list/delete views only, so IDs must not link to a detail view.
    id = tables.Column()


class PublisherCascadeListView(ListViewTableMixin, ListViewPermissionRequired):
    table_class = PublisherCascadeTable
    cv_viewset = cv_publisher_cascade


class PublisherCascadeDeleteView(CrispyViewMixin, MessageMixin, DeleteViewPermissionRequired):
    form_class = CrispyDeleteForm
    cv_viewset = cv_publisher_cascade
    cv_show_related_objects = True


# --- Publisher Protected (INT PK, cv_check_delete_protection hook) ---

cv_publisher_protected = ViewSet(
    model=Publisher,
    name="publisher_protected",
)


class PublisherProtectedListView(ListViewTableMixin, ListViewPermissionRequired):
    table_class = PublisherTable
    cv_viewset = cv_publisher_protected


class PublisherProtectedDeleteView(CrispyViewMixin, MessageMixin, DeleteViewPermissionRequired):
    form_class = CrispyDeleteForm
    cv_viewset = cv_publisher_protected
    cv_show_related_objects = True

    def cv_check_delete_protection(self) -> list[str]:
        return ["Cannot delete this publisher."]


# --- Publisher Form Protected (INT PK, form clean() blocks deletion) ---

cv_publisher_form_protected = ViewSet(
    model=Publisher,
    name="publisher_form_protected",
)


class ProtectedDeleteForm(CrispyDeleteForm):
    def clean(self):
        cleaned_data = super().clean()
        raise ValidationError("Form-level protection: cannot delete.")
        return cleaned_data


class PublisherFormProtectedDeleteView(CrispyViewMixin, DeleteViewPermissionRequired):
    form_class = ProtectedDeleteForm
    cv_viewset = cv_publisher_form_protected


class PublisherFormProtectedListView(ListViewTableMixin, ListViewPermissionRequired):
    table_class = PublisherTable
    cv_viewset = cv_publisher_form_protected


# --- Publisher Linked (INT PK, cv_link_related_objects=True) ---

cv_publisher_linked = ViewSet(
    model=Publisher,
    name="publisher_linked",
)


class PublisherLinkedListView(ListViewTableMixin, ListViewPermissionRequired):
    table_class = PublisherTable
    cv_viewset = cv_publisher_linked


class PublisherLinkedDeleteView(CrispyViewMixin, DeleteViewPermissionRequired):
    form_class = CrispyDeleteForm
    cv_viewset = cv_publisher_linked
    cv_show_related_objects = True
    cv_link_related_objects = True


# ── Test helpers ──────────────────────────────────────────────────────────────


class CustomManageViewForTest(ManageView):
    """Importable subclass used by test_manage.py to verify manage_view_class."""

    pass


class CustomGuardianManageViewForTest(ManageView):
    """Importable subclass used by test_guardian.py to verify manage_view_class on GuardianViewSet."""

    pass


# --- Author Modal (UUID PK, cv_modal=True on delete/detail/custom form) ---

cv_author_modal = ViewSet(
    model=Author,
    name="author_modal",
)


class AuthorModalListView(ListViewTableMixin, ListViewPermissionRequired):
    table_class = AuthorTable
    cv_viewset = cv_author_modal


class AuthorModalDetailView(ObjectDetailViewPermissionRequired):
    cv_viewset = cv_author_modal
    cv_modal = True
    cv_property_display = [
        {"title": "Attributes", "properties": ["first_name", "last_name"]},
    ]


class AuthorModalDeleteView(CrispyViewMixin, MessageMixin, DeleteViewPermissionRequired):
    form_class = CrispyDeleteForm
    cv_viewset = cv_author_modal
    cv_modal = True
    cv_modal_size = "lg"


class AuthorModalContactForm(CrispyModelForm):
    submit_label = "Send"
    subject = CharField(label="Subject", required=True)
    body = CharField(label="Body", required=True)

    class Meta:
        model = Author
        fields = ["subject", "body"]

    def get_layout_fields(self):
        return Column12("subject"), Column12("body")


class AuthorModalContactView(MessageMixin, CrispyViewMixin, CustomFormViewPermissionRequired):
    cv_key = "contact"
    cv_path = "contact"
    cv_viewset = cv_author_modal
    cv_modal = True
    form_class = AuthorModalContactForm
    cv_icon_action = "fa-solid fa-envelope"
    cv_message_template_code = "Contacted author"
    cv_header_template_code = "Contact"
    cv_paragraph_template_code = "Contact the author"
    cv_action_label_template_code = "Contact"
    cv_action_short_label_template_code = "Contact"


# --- Publisher Modal Protected (INT PK, cv_modal + delete protection) ---

cv_publisher_modal_protected = ViewSet(
    model=Publisher,
    name="publisher_modal_protected",
)


class PublisherModalProtectedListView(ListViewTableMixin, ListViewPermissionRequired):
    table_class = PublisherTable
    cv_viewset = cv_publisher_modal_protected


class PublisherModalProtectedDeleteView(CrispyViewMixin, DeleteViewPermissionRequired):
    form_class = CrispyDeleteForm
    cv_viewset = cv_publisher_modal_protected
    cv_modal = True

    def cv_check_delete_protection(self) -> list[str]:
        return ["Cannot delete this publisher."]


# --- Breadcrumb test viewsets (plain views, no permissions; see test_breadcrumb.py) ---

from crud_views.lib.breadcrumb import CrudViewBreadcrumbMixin  # noqa: E402
from crud_views.lib.views import (  # noqa: E402
    CardListView,
    CreateView,
    DetailView,
    ListView,
    UpdateView,
)

cv_publisher_bc = ViewSet(model=Publisher, name="publisher_bc")


class PublisherBcListView(CrudViewBreadcrumbMixin, ListView):
    cv_viewset = cv_publisher_bc


class PublisherBcDetailView(CrudViewBreadcrumbMixin, DetailView):
    cv_viewset = cv_publisher_bc


class PublisherBcCreateView(CrudViewBreadcrumbMixin, CreateView):
    cv_viewset = cv_publisher_bc
    fields = ["name"]


class PublisherBcUpdateView(CrudViewBreadcrumbMixin, UpdateView):
    cv_viewset = cv_publisher_bc
    fields = ["name"]


# no detail view: object items must render without a link
cv_publisher_bc_nodetail = ViewSet(model=Publisher, name="publisher_bc_nodetail")


class PublisherBcNodetailListView(CrudViewBreadcrumbMixin, ListView):
    cv_viewset = cv_publisher_bc_nodetail


class PublisherBcNodetailUpdateView(CrudViewBreadcrumbMixin, UpdateView):
    cv_viewset = cv_publisher_bc_nodetail
    fields = ["name"]


# card-only container: breadcrumb must fall back from "list" to "card"
cv_publisher_bc_card = ViewSet(model=Publisher, name="publisher_bc_card")


class PublisherBcCardListView(CrudViewBreadcrumbMixin, CardListView):
    cv_viewset = cv_publisher_bc_card
    cv_card_actions = []


class PublisherBcCardDetailView(CrudViewBreadcrumbMixin, DetailView):
    cv_viewset = cv_publisher_bc_card


# nested chain: publisher_bc -> book_bc -> booknote_bc (ancestor walk, see test_breadcrumb.py)
from tests.test1.app.models import BookNote  # noqa: E402

cv_book_bc = ViewSet(model=Book, name="book_bc", parent=ParentViewSet(name="publisher_bc", attribute="publisher"))


class BookBcListView(CrudViewBreadcrumbMixin, ListView):
    cv_viewset = cv_book_bc


class BookBcDetailView(CrudViewBreadcrumbMixin, DetailView):
    cv_viewset = cv_book_bc


class BookBcUpdateView(CrudViewBreadcrumbMixin, UpdateView):
    cv_viewset = cv_book_bc
    fields = ["title"]


cv_booknote_bc = ViewSet(model=BookNote, name="booknote_bc", parent=ParentViewSet(name="book_bc", attribute="book"))


class BookNoteBcListView(CrudViewBreadcrumbMixin, ListView):
    cv_viewset = cv_booknote_bc


class BookNoteBcDetailView(CrudViewBreadcrumbMixin, DetailView):
    cv_viewset = cv_booknote_bc


# --- Author Origin (dynamic cancel target via cv_cancel_keys) ---
# Every form view uses cv_cancel_key = "card" as the static fallback so tests can tell
# "resolved to list" apart from "fell back to the default".

cv_author_origin = ViewSet(
    model=Author,
    name="author_origin",
    context_buttons=[*context_buttons_default(), ContextButton(key="edit", key_target="update")],
)


class AuthorOriginListView(ListViewTableMixin, ListViewPermissionRequired):
    table_class = AuthorTable
    cv_viewset = cv_author_origin
    cv_list_actions = ["detail", "update", "delete"]


class AuthorOriginCardListView(CardListViewPermissionRequired):
    cv_viewset = cv_author_origin
    cv_card_actions = [
        CardAction(key="detail", label="Details"),
        CardAction(key="update", label="Edit"),
    ]


class AuthorOriginDetailView(ObjectDetailViewPermissionRequired):
    cv_viewset = cv_author_origin
    cv_context_actions = ["home", "detail", "update", "delete", "edit", "contact", "create"]
    cv_property_display = [{"title": "Attributes", "properties": ["first_name", "last_name"]}]


class AuthorOriginCreateView(CrispyViewMixin, CreateViewPermissionRequired):
    form_class = AuthorForm
    cv_viewset = cv_author_origin
    cv_cancel_key = "card"
    cv_cancel_keys = ["list", "detail"]


class AuthorOriginUpdateView(CrispyViewMixin, UpdateViewPermissionRequired):
    form_class = AuthorForm
    cv_viewset = cv_author_origin
    cv_cancel_key = "card"
    cv_cancel_keys = ["list", "detail"]


class AuthorOriginDeleteView(CrispyViewMixin, DeleteViewPermissionRequired):
    form_class = CrispyDeleteForm
    cv_viewset = cv_author_origin
    cv_cancel_key = "card"
    cv_cancel_keys = ["list", "detail"]

    def cv_check_delete_protection(self) -> list[str]:
        if self.object.pseudonym == "protected":
            return ["This author is protected."]
        return []


class AuthorOriginContactView(CrispyViewMixin, MessageMixin, CustomFormViewPermissionRequired):
    cv_key = "contact"
    cv_path = "contact"
    cv_viewset = cv_author_origin
    cv_icon_action = "fa-solid fa-envelope"  # an icon-only toolbar button needs an icon (#264)
    form_class = AuthorContactForm
    cv_cancel_key = "card"
    cv_cancel_keys = ["list", "detail"]
    cv_message_template_code = "Contacted author »{{ object }}«"
    cv_header_template_code = "Contact Author"
    cv_paragraph_template_code = "Send a message to the Author"
    cv_action_label_template_code = "Contact"
    cv_action_short_label_template_code = "Contact"


class AuthorOriginBroadcastForm(CrispyForm):
    subject = CharField(label="Subject", required=True)

    def get_layout_fields(self):
        return Column12("subject")


class AuthorOriginBroadcastView(CrispyViewMixin, CustomFormNoObjectViewPermissionRequired):
    cv_key = "broadcast"
    cv_path = "broadcast"
    cv_viewset = cv_author_origin
    form_class = AuthorOriginBroadcastForm
    cv_cancel_key = "card"
    cv_cancel_keys = ["list", "detail"]
    cv_header_template_code = "Broadcast"
    cv_paragraph_template_code = "Message all authors"
    cv_action_label_template_code = "Broadcast"
    cv_action_short_label_template_code = "Broadcast"


# --- Guardian Author Origin (cv_cancel_keys under per-object permissions) ---

cv_guardian_author_origin = GuardianViewSet(model=Author, name="guardian_author_origin")


class GuardianAuthorOriginListView(ListViewTableMixin, GuardianListViewPermissionRequired):
    table_class = AuthorTable
    cv_viewset = cv_guardian_author_origin
    cv_list_actions = ["detail", "update"]


class GuardianAuthorOriginDetailView(ObjectDetailMixin, GuardianDetailViewPermissionRequired):
    cv_viewset = cv_guardian_author_origin


class GuardianAuthorOriginUpdateView(CrispyViewMixin, GuardianUpdateViewPermissionRequired):
    form_class = AuthorForm
    cv_viewset = cv_guardian_author_origin
    cv_cancel_keys = ["detail"]
