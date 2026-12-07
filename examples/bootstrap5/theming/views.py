from django.utils.translation import gettext_lazy as _
from django.views import generic
from project.features import DocRef
from project.views import BreadcrumbMixin

from crud_views.lib.breadcrumb import Breadcrumb, BreadcrumbItem

DOC_LINKS = [
    (_("Custom themes"), "reference/theme.md"),
    (_("Base template"), "reference/templates.md"),
    (_("Buttons"), "reference/buttons.md"),
    (_("Icons"), "reference/icons.md"),
]


class ThemeIndexView(BreadcrumbMixin, generic.TemplateView):
    """A public showcase without a ViewSet, supplying its own breadcrumb trail."""

    template_name = "theming/index.html"

    def cv_breadcrumb_get(self) -> Breadcrumb:
        return Breadcrumb(items=(*self.cv_breadcrumb_prefix(), BreadcrumbItem(title=_("Theming"))))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cv_breadcrumb"] = self.cv_breadcrumb()
        context["doc_links"] = [(title, DocRef(page=page, label=page).url) for title, page in DOC_LINKS]
        return context
