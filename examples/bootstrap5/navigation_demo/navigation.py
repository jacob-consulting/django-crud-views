"""The application owns selection, ordering, completion and batched relation loading."""

from django.db.models import Prefetch

from crud_views_experimental.navigation import Navigation, NavNode
from navigation_demo.models import PageAnswer, QuestionAnswer


def question_metadata(context, node):
    """Read the scalar already loaded by the provider; override the supplied default."""
    return {"completed": bool(node.obj.is_answered)}


def build_questionnaire_tree(context):
    """Build all descendants of the supplied, already-authorized and loaded owner.

    Counts describe these source rows, before destination permission filtering.
    Projects with tenant/role restrictions must apply their own queryset scope here.
    Two SELECTs load nonempty pages and their questions; no pages needs one SELECT.
    The prior owner lookup, access checker and other hooks have separate costs.
    """
    root = context.root
    current_viewset = getattr(context.view, "cv_viewset", None)
    flat = getattr(current_viewset, "name", None) == "flat_question_answer"
    pages = (
        PageAnswer.objects.filter(questionnaire_answer_id=root.pk)
        .select_related("page")
        .order_by("page__position", "pk")
        .prefetch_related(
            Prefetch(
                "question_answers",
                queryset=QuestionAnswer.objects.select_related("question").order_by("question__position", "pk"),
                to_attr="navigation_questions",
            )
        )
    )
    page_nodes = []
    total_questions = 0
    total_answered = 0
    for page in pages:
        questions = page.navigation_questions
        answered = sum(bool(answer.is_answered) for answer in questions)
        total_questions += len(questions)
        total_answered += answered
        question_nodes = [
            NavNode(
                id=f"question-answer:{answer.pk}",
                label=answer.question.label,
                viewset="flat_question_answer" if flat else "question_answer",
                key="detail" if flat or answer.is_answered else "update",
                obj=answer,
                known_ancestors=() if flat else (page, root),
                completed=False,
                metadata_hook=question_metadata,
            )
            for answer in questions
        ]
        page_nodes.append(
            NavNode(
                id=f"page-answer:{page.pk}",
                label=page.page.title,
                viewset="page_answer",
                key="detail",
                obj=page,
                known_ancestors=(root,),
                children=question_nodes,
                answered=answered,
                total=len(questions),
                completed=bool(questions) and answered == len(questions),
            )
        )
    return [
        NavNode(
            id=f"questionnaire-answer:{root.pk}",
            label=root.title,
            viewset="questionnaire_answer",
            key="detail",
            obj=root,
            children=page_nodes,
            page_count=len(page_nodes),
            answered=total_answered,
            total=total_questions,
            completed=total_questions > 0 and total_answered == total_questions,
        )
    ]


questionnaire_navigation = Navigation(
    viewset="questionnaire_answer",
    items=build_questionnaire_tree,
    hide_denied_branches=False,
    template="crud_views_experimental/navigation/tree.html",
    node_content_template="navigation_demo/node_content.html",
)
