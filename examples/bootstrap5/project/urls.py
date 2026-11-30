from crispy_forms.bootstrap import FormActions
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit
from django.contrib import admin
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import include, path
from django.utils.translation import gettext_lazy as _

from project.views import HomeView


class CrispyAuthenticationForm(AuthenticationForm):
    @property
    def helper(self):
        helper = FormHelper()
        helper.layout = Layout("username", "password", FormActions(Submit("login", _("Log In"))))
        return helper


urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("i18n/", include("django.conf.urls.i18n")),
    path("login/", LoginView.as_view(form_class=CrispyAuthenticationForm), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("admin/", admin.site.urls),
    # example feature apps append their include() here
]

urlpatterns += [path("library/", include("library.urls"))]
urlpatterns += [path("card-view/", include("card_view.urls"))]
urlpatterns += [path("nested/", include("nested.urls"))]
urlpatterns += [path("object-navbar/", include("navbar_demo.urls"))]
urlpatterns += [path("experimental-navigation/", include("navigation_demo.urls"))]
urlpatterns += [path("formsets/", include("formsets.urls"))]
urlpatterns += [path("workflow/", include("workflow.urls"))]
urlpatterns += [path("polymorphic/", include("polymorphic_demo.urls"))]
urlpatterns += [path("guardian/", include("guardian_demo.urls"))]
urlpatterns += [path("resources/", include("resources.urls"))]
urlpatterns += [path("object-detail/", include("object_detail.urls"))]
urlpatterns += [path("conditional/", include("conditional.urls"))]
urlpatterns += [path("formsets-conditional/", include("formsets_conditional.urls"))]
urlpatterns += [path("queryset-conditional/", include("queryset_conditional.urls"))]
urlpatterns += [path("breadcrumbs/", include("breadcrumbs.urls"))]
urlpatterns += [path("context-buttons/", include("context_buttons.urls"))]
urlpatterns += [path("action-menus/", include("action_menus.urls"))]
urlpatterns += [path("delete/", include("delete_demo.urls"))]
urlpatterns += [path("custom-form/", include("custom_form.urls"))]
urlpatterns += [path("bulk-selection/", include("bulk_selection.urls"))]
urlpatterns += [path("label-modes/", include("label_modes.urls"))]
urlpatterns += [path("messages/", include("flash_messages.urls"))]
urlpatterns += [path("disabled-actions/", include("disabled_actions.urls"))]
urlpatterns += [path("theming/", include("theming.urls"))]
