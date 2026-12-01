"""Only scalar answer fields are editable; URL-scoped relationships stay fixed."""

from crud_views.lib.crispy import CrispyModelForm
from navigation_demo.models import PageAnswer, QuestionAnswer, QuestionnaireAnswer


class QuestionnaireAnswerForm(CrispyModelForm):
    class Meta:
        model = QuestionnaireAnswer
        fields = ["title"]

    def get_layout_fields(self):
        return ["title"]


class PageAnswerForm(CrispyModelForm):
    class Meta:
        model = PageAnswer
        # A page answer only has relationships. This example does not author them.
        fields = []

    def get_layout_fields(self):
        return []


class QuestionAnswerForm(CrispyModelForm):
    class Meta:
        model = QuestionAnswer
        fields = ["answer", "is_answered"]

    def get_layout_fields(self):
        return ["answer", "is_answered"]
