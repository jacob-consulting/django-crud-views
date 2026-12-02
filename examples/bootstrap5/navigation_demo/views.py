"""Ordinary guarded CRUD pages explicitly opt into the prepared-answer tree."""

import django_tables2 as tables
from django.db.models import Prefetch
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from project.views import BreadcrumbMixin

from crud_views.lib.crispy import CrispyViewMixin
from crud_views.lib.link_access import LinkAccess, check_link_access
from crud_views.lib.navbar import CrudViewNavBarMixin, NavBar, NavItem
from crud_views.lib.table import Table
from crud_views.lib.views import ListViewPermissionRequired, ListViewTableMixin, UpdateViewPermissionRequired
from crud_views.lib.viewset import AncestorPolicy, ParentViewSet, ViewSet
from crud_views_experimental.navigation import CrudViewNavigationMixin, NavigationContext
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
    "templates/navigation_demo/preview.html",
    "templates/navigation_demo/workflow.html",
    "templates/navigation_demo/history.html",
    "templates/navigation_demo/help.html",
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
cv_flat_question_answer = ViewSet(model=QuestionAnswer, name="flat_question_answer")


class QuestionnaireNavigationMixin(CrudViewNavBarMixin, CrudViewNavigationMixin):
    cv_navigations = {"questionnaire": questionnaire_navigation}
    cv_navbar = NavBar(
        viewset="questionnaire_answer",
        items=[
            NavItem(key="detail", label=_("Detail"), icon=""),
            NavItem(key="preview", label=_("Preview"), icon=""),
            NavItem(key="workflow", label=_("Workflow"), icon=""),
            NavItem(key="history", label=_("History"), icon=""),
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


class QuestionnaireAnswerPreviewView(QuestionnaireAnswerDetailView):
    cv_viewset = cv_questionnaire_answer
    cv_key = "preview"
    cv_path = "preview"
    cv_action_label_template_code = _("Preview")
    cv_action_short_label_template_code = _("Preview")
    cv_paragraph_template_code = _("Read saved answers together, including unanswered questions.")
    cv_property_display = []
    cv_content_template = "navigation_demo/preview.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # The request gate admits this owner; the scoped query establishes membership.
        # Detail link decisions then filter presentation using already-loaded ancestors.
        pages = (
            PageAnswer.objects.filter(questionnaire_answer_id=self.object.pk)
            .select_related("page")
            .order_by("page__position", "pk")
            .prefetch_related(
                Prefetch(
                    "question_answers",
                    queryset=QuestionAnswer.objects.select_related("question").order_by("question__position", "pk"),
                    to_attr="preview_questions",
                )
            )
        )
        page_detail = cv_page_answer.get_view_class("detail")
        question_detail = cv_question_answer.get_view_class("detail")
        preview_pages = []
        for page in pages:
            if (
                check_link_access(page_detail, user=self.request.user, obj=page, known_ancestors=(self.object,))
                is not LinkAccess.ALLOWED
            ):
                continue
            page.preview_questions = [
                answer
                for answer in page.preview_questions
                if check_link_access(
                    question_detail, user=self.request.user, obj=answer, known_ancestors=(page, self.object)
                )
                is LinkAccess.ALLOWED
            ]
            preview_pages.append(page)
        context["preview_pages"] = preview_pages
        return context


class QuestionnaireAnswerWorkflowView(QuestionnaireAnswerDetailView):
    cv_viewset = cv_questionnaire_answer
    cv_key = "workflow"
    cv_path = "workflow"
    cv_action_label_template_code = _("Workflow")
    cv_action_short_label_template_code = _("Workflow")
    cv_paragraph_template_code = _("Explore an illustrative questionnaire workflow.")
    cv_property_display = []
    cv_content_template = "navigation_demo/workflow.html"


class QuestionnaireAnswerHistoryView(QuestionnaireAnswerDetailView):
    cv_viewset = cv_questionnaire_answer
    cv_key = "history"
    cv_path = "history"
    cv_action_label_template_code = _("History")
    cv_action_short_label_template_code = _("History")
    cv_paragraph_template_code = _("Read sample changes illustrating a questionnaire history.")
    cv_property_display = []
    cv_content_template = "navigation_demo/history.html"


class PageAnswerDetailView(QuestionnaireNavigationMixin, BreadcrumbMixin, ObjectDetailViewPermissionRequired):
    cv_viewset = cv_page_answer
    cv_property_display = [{"title": _("Page answer"), "properties": ["id", "page", "questionnaire_answer"]}]
    cv_context_actions = [*ObjectDetailViewPermissionRequired.cv_context_actions, "help"]


class PageAnswerUpdateView(
    QuestionnaireNavigationMixin, BreadcrumbMixin, CrispyViewMixin, UpdateViewPermissionRequired
):
    cv_viewset = cv_page_answer
    form_class = PageAnswerForm
    cv_success_key = "detail"
    cv_cancel_key = "detail"
    cv_context_actions = [*UpdateViewPermissionRequired.cv_context_actions, "help"]


class PageAnswerReviewView(PageAnswerDetailView):
    cv_viewset = cv_page_answer
    cv_key = "review"
    cv_path = "review"
    cv_action_label_template_code = _("Review")
    cv_action_short_label_template_code = _("Review")


class PageAnswerHelpView(PageAnswerDetailView):
    cv_viewset = cv_page_answer
    cv_key = "help"
    cv_path = "help"
    cv_modal = True
    cv_property_display = []
    cv_content_template = "navigation_demo/help.html"
    cv_header_template_code = _("Help for {{ object.page.title }}")
    cv_action_label_template_code = _("Help")
    cv_action_short_label_template_code = _("Help")
    cv_context_action_label_mode = "label"


class QuestionAnswerDetailView(QuestionnaireNavigationMixin, BreadcrumbMixin, ObjectDetailViewPermissionRequired):
    cv_viewset = cv_question_answer
    cv_property_display = [
        {"title": _("Question answer"), "properties": ["id", "question", "answer", "is_answered", "page_answer"]}
    ]
    cv_context_actions = [*ObjectDetailViewPermissionRequired.cv_context_actions, "help"]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.cv_key == "detail":
            target = cv_flat_question_answer.get_view_class("detail")
            if (
                check_link_access(target, user=self.request.user, obj=self.object, known_ancestors=())
                is LinkAccess.ALLOWED
            ):
                context["open_flat_detail_url"] = reverse(
                    cv_flat_question_answer.get_router_name("detail"), kwargs={"pk": self.object.pk}
                )
        return context


class FlatQuestionAnswerDetailView(BreadcrumbMixin, ObjectDetailViewPermissionRequired):
    cv_viewset = cv_flat_question_answer
    cv_extends_template = "navigation_demo/crud_base.html"
    example_source_files = EXAMPLE_SOURCE_FILES
    cv_property_display = [{"title": _("Question answer"), "properties": ["id", "question", "answer", "is_answered"]}]

    def get_queryset(self):
        return super().get_queryset().select_related("question", "page_answer__questionnaire_answer")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["navigation_demo_flat"] = True
        # A question grant admits this detail; both source grants admit the owner-wide tree.
        if self.request.user.has_perms(("navigation_demo.view_questionnaireanswer", "navigation_demo.view_pageanswer")):
            root = self.object.page_answer.questionnaire_answer
            context["tree"] = questionnaire_navigation.resolve(
                NavigationContext(request=self.request, view=self, root=root), name="questionnaire"
            )
        return context


class QuestionAnswerUpdateView(
    QuestionnaireNavigationMixin, BreadcrumbMixin, CrispyViewMixin, UpdateViewPermissionRequired
):
    cv_viewset = cv_question_answer
    form_class = QuestionAnswerForm
    cv_success_key = "detail"
    cv_cancel_key = "detail"
    cv_context_actions = [*UpdateViewPermissionRequired.cv_context_actions, "help"]


class QuestionAnswerReviewView(QuestionAnswerDetailView):
    cv_viewset = cv_question_answer
    cv_key = "review"
    cv_path = "review"
    cv_action_label_template_code = _("Review")
    cv_action_short_label_template_code = _("Review")


class QuestionAnswerHelpView(QuestionAnswerDetailView):
    cv_viewset = cv_question_answer
    cv_key = "help"
    cv_path = "help"
    cv_modal = True
    cv_property_display = []
    cv_content_template = "navigation_demo/help.html"
    cv_header_template_code = _("Help for {{ object.question.label }}")
    cv_action_label_template_code = _("Help")
    cv_action_short_label_template_code = _("Help")
    cv_context_action_label_mode = "label"
