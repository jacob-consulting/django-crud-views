from typing import ClassVar

from django.apps import AppConfig


class CrudViewsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "crud_views"

    # Opt-in experimental slots: deliberately separate from the stable core key inventory.
    crud_views_button_class_defaults: ClassVar[dict[str, str]] = {
        "experimental-navigation-top:wrapper": "cv-experimental-navigation-top",
        "experimental-navigation-top:list": "navbar-nav",
        "experimental-navigation-top:item": "nav-item dropdown",
        "experimental-navigation-top:link": "nav-link",
        "experimental-navigation-top:dropdown-link": "dropdown-item",
        "experimental-navigation-top:link-active": "active",
        "experimental-navigation-top:link-section": "fw-medium text-decoration-underline",
        "experimental-navigation-top:toggle": "nav-link dropdown-toggle",
        "experimental-navigation-top:group": "dropdown-header",
        "experimental-navigation-top:dropdown": "dropdown-menu",
        "experimental-navigation-tree:wrapper": "cv-experimental-navigation-tree mb-3",
        "experimental-navigation-tree:list": "list-unstyled",
        "experimental-navigation-tree:item": "position-relative",
        "experimental-navigation-tree:link": "text-decoration-none",
        "experimental-navigation-tree:link-active": "bg-primary text-white",
        "experimental-navigation-tree:link-section": "fw-medium text-decoration-underline",
        "experimental-navigation-tree:toggle": "btn btn-outline-secondary",
        "experimental-navigation-tree:group": "fw-medium",
    }

    def ready(self):
        import crud_views.checks  # noqa

        from django.core.checks import register

        from crud_views.experimental.navigation._integration import check_navigations

        register("crud_views", "experimental_navigation")(check_navigations)
