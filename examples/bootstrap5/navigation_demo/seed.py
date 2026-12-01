"""Prepared responses for the navigation example; no questionnaire authoring UI."""

from django.db import transaction
from project.seeding import ensure_demo_users, grant_model_perms

from navigation_demo.models import PageAnswer, PageDefinition, QuestionAnswer, QuestionDefinition, QuestionnaireAnswer


@transaction.atomic
def seed():
    users = ensure_demo_users()
    first_page, _ = PageDefinition.objects.get_or_create(pk=101, defaults={"title": "About you", "position": 10})
    second_page, _ = PageDefinition.objects.get_or_create(pk=202, defaults={"title": "Your plans", "position": 20})
    definitions = []
    for pk, page, label, position in (
        (101, first_page, "What is your name?", 10),
        (102, first_page, "What do you enjoy?", 20),
        (201, second_page, "What would you like to learn?", 10),
        (202, second_page, "What is your next step?", 20),
    ):
        question, _ = QuestionDefinition.objects.get_or_create(
            pk=pk, defaults={"page": page, "label": label, "position": position}
        )
        definitions.append(question)

    prepared, _ = QuestionnaireAnswer.objects.get_or_create(pk=101, defaults={"title": "Getting started"})
    other, _ = QuestionnaireAnswer.objects.get_or_create(pk=202, defaults={"title": "Another response"})
    QuestionnaireAnswer.objects.get_or_create(pk=303, defaults={"title": "No pages yet"})
    prepared_first, _ = PageAnswer.objects.get_or_create(questionnaire_answer=prepared, page=first_page)
    prepared_second, _ = PageAnswer.objects.get_or_create(questionnaire_answer=prepared, page=second_page)
    other_first, _ = PageAnswer.objects.get_or_create(questionnaire_answer=other, page=first_page)
    for page, question, answer, is_answered in (
        (prepared_first, definitions[0], "A curious reader", True),
        (prepared_first, definitions[1], "", False),
        (prepared_second, definitions[2], "Django navigation", True),
        (prepared_second, definitions[3], "", False),
        (other_first, definitions[0], "Another reader", True),
        (other_first, definitions[1], "", False),
    ):
        QuestionAnswer.objects.get_or_create(
            page_answer=page, question=question, defaults={"answer": answer, "is_answered": is_answered}
        )

    # Developer reads belong to the shared explicit allowlist, not feature seeds.
    for model in (QuestionnaireAnswer, PageAnswer, QuestionAnswer):
        grant_model_perms(users["alice"], model, actions=("view", "change"))
        grant_model_perms(users["bob"], model, actions=("view",))
