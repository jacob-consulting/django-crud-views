import django_filters
import django_tables2 as tables
from crispy_forms.layout import Layout, Row
from django.utils.translation import gettext_lazy as _
from project.views import BreadcrumbMixin

from crud_views.lib.crispy import Column2, Column4, Column6, CrispyDeleteForm, CrispyModelForm, CrispyViewMixin
from crud_views.lib.table import LinkDetailColumn, Table, UUIDLinkDetailColumn
from crud_views.lib.views import (
    CreateViewPermissionRequired,
    DeleteViewPermissionRequired,
    ListViewPermissionRequired,
    ListViewTableFilterMixin,
    ListViewTableMixin,
    MessageMixin,
    OrderedDownViewPermissionRequired,
    OrderedUpViewPermissionRequired,
    UpdateViewPermissionRequired,
)
from crud_views.lib.views.list import ListViewFilterFormHelper
from crud_views.lib.viewset import ViewSet
from crud_views_object_detail.lib import ObjectDetailViewPermissionRequired
from library.models import Author, Book, Contract

# --------------------------------------------------------------------------- Author

cv_author = ViewSet(model=Author, name="author", icon_header="fa-regular fa-user")


class AuthorForm(CrispyModelForm):
    class Meta:
        model = Author
        fields = ["first_name", "last_name", "pseudonym"]

    def get_layout_fields(self):
        return Row(Column4("first_name"), Column4("last_name"), Column4("pseudonym"))


class AuthorFilter(django_filters.FilterSet):
    first_name = django_filters.CharFilter(lookup_expr="icontains")
    last_name = django_filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model = Author
        fields = ["first_name", "last_name"]


class AuthorFilterFormHelper(ListViewFilterFormHelper):
    layout = Layout(Row(Column4("first_name"), Column4("last_name")))


class AuthorTable(Table):
    id = UUIDLinkDetailColumn(attrs=Table.ca.ID)
    first_name = tables.Column()
    last_name = tables.Column()
    pseudonym = tables.Column()


class AuthorListView(BreadcrumbMixin, ListViewTableMixin, ListViewTableFilterMixin, ListViewPermissionRequired):
    cv_viewset = cv_author
    table_class = AuthorTable
    filterset_class = AuthorFilter
    formhelper_class = AuthorFilterFormHelper


class AuthorDetailView(BreadcrumbMixin, ObjectDetailViewPermissionRequired):
    cv_viewset = cv_author
    cv_property_display = [
        {
            "title": _("Author"),
            "icon": "fas:user",
            "properties": [
                "id",
                "first_name",
                "last_name",
                "pseudonym",
                {"path": "book_count", "detail": _("Number of books (computed on the view)")},
            ],
        },
    ]

    def book_count(self, instance):
        # view-callable fallback: called when the path is not found on the model
        return instance.book_set.count()


class AuthorCreateView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, CreateViewPermissionRequired):
    cv_viewset = cv_author
    form_class = AuthorForm
    cv_message_template_code = _("Created author “{{ object }}”")


class AuthorUpdateView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, UpdateViewPermissionRequired):
    cv_viewset = cv_author
    form_class = AuthorForm
    cv_message_template_code = _("Updated author “{{ object }}”")
    cv_success_keys = ["list", "detail"]  # Save selects a key, without Cancel query restoration


class AuthorDeleteView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, DeleteViewPermissionRequired):
    cv_viewset = cv_author
    form_class = CrispyDeleteForm
    cv_message_template_code = _("Deleted author “{{ object }}”")
    # Books use CASCADE; publishing Contracts protect their Author from deletion.
    # Permitted Contract labels are plain text; Book links open full detail pages from the modal.
    # The default preview limit is 50; None is unlimited. See docs/reference/delete_view.md.
    cv_show_related_objects = True
    cv_link_related_objects = True
    cv_modal = True
    cv_cancel_keys = ["list", "detail"]


# --------------------------------------------------------------------------- Book

cv_book = ViewSet(model=Book, name="book", icon_header="fa-solid fa-book")


class BookForm(CrispyModelForm):
    class Meta:
        model = Book
        fields = ["title", "author", "price"]

    def get_layout_fields(self):
        return Row(Column6("title"), Column4("author"), Column2("price"))


class BookTable(Table):
    id = LinkDetailColumn()
    title = tables.Column()
    author = tables.Column()
    price = tables.Column()


class BookListView(BreadcrumbMixin, ListViewTableMixin, ListViewPermissionRequired):
    cv_viewset = cv_book
    table_class = BookTable
    cv_list_actions = ["detail", "update", "delete", "up", "down"]


class BookDetailView(BreadcrumbMixin, ObjectDetailViewPermissionRequired):
    cv_viewset = cv_book
    cv_property_display = [
        {"title": _("Book"), "icon": "fas:book", "properties": ["id", "title", "author", "price"]},
    ]


class BookCreateView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, CreateViewPermissionRequired):
    cv_viewset = cv_book
    form_class = BookForm
    cv_message_template_code = _("Created book “{{ object }}”")


class BookUpdateView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, UpdateViewPermissionRequired):
    cv_viewset = cv_book
    form_class = BookForm
    cv_message_template_code = _("Updated book “{{ object }}”")


class BookDeleteView(BreadcrumbMixin, CrispyViewMixin, MessageMixin, DeleteViewPermissionRequired):
    cv_viewset = cv_book
    form_class = CrispyDeleteForm
    cv_message_template_code = _("Deleted book “{{ object }}”")


class BookUpView(BreadcrumbMixin, MessageMixin, OrderedUpViewPermissionRequired):
    cv_viewset = cv_book
    cv_message_template_code = _("Moved book “{{ object }}” up")


class BookDownView(BreadcrumbMixin, MessageMixin, OrderedDownViewPermissionRequired):
    cv_viewset = cv_book
    cv_message_template_code = _("Moved book “{{ object }}” down")


# --------------------------------------------------------------------------- Contract

cv_contract = ViewSet(model=Contract, name="contract", icon_header="fa-solid fa-file-contract")


class ContractDetailView(BreadcrumbMixin, ObjectDetailViewPermissionRequired):
    cv_viewset = cv_contract
    cv_property_display = [
        {"title": _("Contract"), "icon": "fas:file-contract", "properties": ["id", "title", "author"]},
    ]
