from django.apps import AppConfig


class CrudViewsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "crud_views"

    def ready(self):
        import crud_views.checks  # noqa

        from django.core.checks import register

        from crud_views.experimental.navigation._integration import check_navigations

        register("crud_views", "experimental_navigation")(check_navigations)
