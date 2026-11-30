"""Prepared answer instances, independent of the formsets definition demo."""

from django.db import models
from django.utils.translation import gettext_lazy as _


class PageDefinition(models.Model):
    title = models.CharField(_("title"), max_length=100)
    position = models.PositiveIntegerField(_("position"), default=0)

    class Meta:
        ordering = ["position", "pk"]
        verbose_name = _("page definition")
        verbose_name_plural = _("page definitions")

    def __str__(self):
        return self.title


class QuestionDefinition(models.Model):
    page = models.ForeignKey(PageDefinition, on_delete=models.CASCADE, related_name="questions", verbose_name=_("page"))
    label = models.CharField(_("label"), max_length=200)
    position = models.PositiveIntegerField(_("position"), default=0)

    class Meta:
        ordering = ["position", "pk"]
        verbose_name = _("question definition")
        verbose_name_plural = _("question definitions")

    def __str__(self):
        return self.label


class QuestionnaireAnswer(models.Model):
    title = models.CharField(_("title"), max_length=100)

    class Meta:
        ordering = ["pk"]
        verbose_name = _("questionnaire answer")
        verbose_name_plural = _("questionnaire answers")

    def __str__(self):
        return self.title


class PageAnswer(models.Model):
    questionnaire_answer = models.ForeignKey(
        QuestionnaireAnswer,
        on_delete=models.CASCADE,
        related_name="page_answers",
        verbose_name=_("questionnaire answer"),
    )
    page = models.ForeignKey(PageDefinition, on_delete=models.CASCADE, verbose_name=_("page"))

    class Meta:
        ordering = ["pk"]
        verbose_name = _("page answer")
        verbose_name_plural = _("page answers")
        constraints = [
            models.UniqueConstraint(fields=["questionnaire_answer", "page"], name="navigation_unique_page_answer")
        ]

    def __str__(self):
        return str(self.page)


class QuestionAnswer(models.Model):
    page_answer = models.ForeignKey(
        PageAnswer, on_delete=models.CASCADE, related_name="question_answers", verbose_name=_("page answer")
    )
    question = models.ForeignKey(QuestionDefinition, on_delete=models.CASCADE, verbose_name=_("question"))
    is_answered = models.BooleanField(_("answered"), default=False)
    answer = models.TextField(_("answer"), blank=True)

    class Meta:
        ordering = ["pk"]
        verbose_name = _("question answer")
        verbose_name_plural = _("question answers")
        constraints = [
            models.UniqueConstraint(fields=["page_answer", "question"], name="navigation_unique_question_answer")
        ]

    def __str__(self):
        return str(self.question)
