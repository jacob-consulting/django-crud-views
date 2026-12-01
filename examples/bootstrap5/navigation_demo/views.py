"""Ordinary guarded CRUD pages explicitly opt into the prepared-answer tree."""

import django_tables2 as tables
from django.utils.translation import gettext_lazy as _
from project.views import BreadcrumbMixin

from crud_views.lib.crispy import CrispyViewMixin
from crud_views.lib.link_access import LinkAccess, check_link_access
from crud_views.lib.navbar import CrudViewNavBarMixin, NavBar, NavItem
from crud_views.lib.table import Table
from crud_views.lib.views import ListViewPermissionRequired, ListViewTableMixin, UpdateViewPermissionRequired
from crud_views.lib.viewset import AncestorPolicy, ParentViewSet, ViewSet
from crud_views_experimental.navigation import CrudViewNavigationMixin
from crud_views_object_detail.lib import ObjectDetailViewPermissionRequired
from navigation_demo.forms import PageAnswerForm, QuestionAnswerForm, QuestionnaireAnswerForm
from navigation_demo.models import PageAnswer, QuestionAnswer, QuestionnaireAnswer
from navigation_demo.navigation import questionnaire_navigation

EXAMPLE_SOURCE_FILES = (
    "models.py",
    "views.py",
    "forms.py",
    "navigation.py",
    "templates/navigation_demo/node_content.html",
    "templates/navigation_demo/base.html",
    "templates/navigation_demo/crud_base.html",
    "templates/navigation_demo/answer_list.html",
    "static/navigation_demo/export.js",
    "static/navigation_demo/navigation.css",
)

cv_questionnaire_answer = ViewSet(model=QuestionnaireAnswer, name="questionnaire_answer")
cv_page_answer = ViewSet(
    model=PageAnswer,
    name="page_answer",
    parent=ParentViewSet(name="questionnaire_answer", attribute="questionnaire_answer"),
    ancestor_policy=AncestorPolicy(cascade=True),
)
cv_question_answer = ViewSet(
    model=QuestionAnswer,
    name="question_answer",
    parent=ParentViewSet(name="page_answer", attribute="page_answer"),
    ancestor_policy=AncestorPolicy(cascade=True),
)


class QuestionnaireNavigationMixin(CrudViewNavBarMixin, CrudViewNavigationMixin):
    cv_navigations = {"questionnaire": questionnaire_navigation}
    cv_navbar = NavBar(
        viewset="questionnaire_answer",
        items=[
            NavItem(key="detail", label=_("View"), icon=""),
            NavItem(key="update", label=_("Edit"), icon=""),
            NavItem(key="review", label=_("Review"), icon=""),
        ],
    )
    cv_extends_template = "navigation_demo/crud_base.html"
    example_source_files = EXAMPLE_SOURCE_FILES


def questionnaire_detail_url(record, table):
    target = table.view.cv_viewset.get_view_class("detail")
    if check_link_access(target, user=table.view.request.user, obj=record) is LinkAccess.ALLOWED:
        return table.view.cv_get_url("detail", obj=record)
    return None


class QuestionnaireAnswerTable(Table):
    id = tables.Column(attrs=Table.ca.ID)
    title = tables.Column(verbose_name=_("title"), linkify=questionnaire_detail_url)


class QuestionnaireAnswerListView(BreadcrumbMixin, ListViewTableMixin, ListViewPermissionRequired):
    cv_viewset = cv_questionnaire_answer
    table_class = QuestionnaireAnswerTable
    cv_extends_template = "navigation_demo/base.html"
    cv_content_template = "navigation_demo/answer_list.html"
    example_source_files = EXAMPLE_SOURCE_FILES


class QuestionnaireAnswerDetailView(QuestionnaireNavigationMixin, BreadcrumbMixin, ObjectDetailViewPermissionRequired):
    cv_viewset = cv_questionnaire_answer
    cv_property_display = [{"title": _("Questionnaire answer"), "properties": ["id", "title"]}]


class QuestionnaireAnswerUpdateView(
    QuestionnaireNavigationMixin, BreadcrumbMixin, CrispyViewMixin, UpdateViewPermissionRequired
):
    cv_viewset = cv_questionnaire_answer
    form_class = QuestionnaireAnswerForm


class QuestionnaireAnswerReviewView(QuestionnaireAnswerDetailView):
    cv_viewset = cv_questionnaire_answer
    cv_key = "review"
    cv_path = "review"
    cv_action_label_template_code = _("Review")
    cv_action_short_label_template_code = _("Review")


class PageAnswerDetailView(QuestionnaireNavigationMixin, BreadcrumbMixin, ObjectDetailViewPermissionRequired):
    cv_viewset = cv_page_answer
    cv_property_display = [{"title": _("Page answer"), "properties": ["id", "page", "questionnaire_answer"]}]


class PageAnswerUpdateView(
    QuestionnaireNavigationMixin, BreadcrumbMixin, CrispyViewMixin, UpdateViewPermissionRequired
):
    cv_viewset = cv_page_answer
    form_class = PageAnswerForm
    cv_success_key = "detail"
    cv_cancel_key = "detail"


class PageAnswerReviewView(PageAnswerDetailView):
    cv_viewset = cv_page_answer
    cv_key = "review"
    cv_path = "review"
    cv_action_label_template_code = _("Review")
    cv_action_short_label_template_code = _("Review")


class QuestionAnswerDetailView(QuestionnaireNavigationMixin, BreadcrumbMixin, ObjectDetailViewPermissionRequired):
    cv_viewset = cv_question_answer
    cv_property_display = [
        {"title": _("Question answer"), "properties": ["id", "question", "answer", "is_answered", "page_answer"]}
    ]


class QuestionAnswerUpdateView(
    QuestionnaireNavigationMixin, BreadcrumbMixin, CrispyViewMixin, UpdateViewPermissionRequired
):
    cv_viewset = cv_question_answer
    form_class = QuestionAnswerForm
    cv_success_key = "detail"
    cv_cancel_key = "detail"


class QuestionAnswerReviewView(QuestionAnswerDetailView):
    cv_viewset = cv_question_answer
    cv_key = "review"
    cv_path = "review"
    cv_action_label_template_code = _("Review")
    cv_action_short_label_template_code = _("Review")
