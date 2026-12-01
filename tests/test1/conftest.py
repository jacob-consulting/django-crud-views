from pathlib import Path

import django
import pytest
from django.conf import settings
from django.test import Client

from tests.lib.helper.user import user_viewset_permission


@pytest.fixture
def isolate_data_prefix(monkeypatch):
    """Restore the startup prefix after tests that register a theme."""
    from crud_views.lib import data_prefix

    monkeypatch.setattr(data_prefix, "_data_prefix", data_prefix._data_prefix)


@pytest.fixture
def asset_registry():
    """Snapshot/restore the module-global asset registry around each test."""
    from crud_views.lib import assets

    snapshot = dict(assets._REGISTRY)
    assets._REGISTRY.clear()
    yield assets
    assets._REGISTRY.clear()
    assets._REGISTRY.update(snapshot)


@pytest.fixture(autouse=True)
def isolate_theme_label_modes(monkeypatch):
    """Restore theme registrations by rebind, independently of warning deduplication."""
    from crud_views.lib.view import label_mode

    monkeypatch.setattr(label_mode, "_THEME_LABEL_MODE_DEFAULTS", dict(label_mode._THEME_LABEL_MODE_DEFAULTS))


@pytest.fixture(autouse=True)
def isolate_label_mode_warnings(monkeypatch):
    """A fresh once-per-(location, value) label-mode warning register for every test.

    Production keeps the register for the process lifetime; within one test repeated pairs (across sources and
    settings changes) are still logged once. monkeypatch restores the previous register at teardown.
    """
    from crud_views.lib.view import label_mode

    monkeypatch.setattr(label_mode, "_warned", set())


def pytest_configure():
    settings.configure(
        BASE_DIR=Path(__file__).resolve().parent.parent,
        SECRET_KEY="django-testing",
        DEBUG=True,
        # pytest-django runs tests with DEBUG=False; misconfigurations must still raise (#264)
        CRUD_VIEWS_STRICT=True,
        ALLOWED_HOSTS=[],
        INSTALLED_APPS=[
            "django.contrib.admin",
            "django.contrib.auth",
            "django.contrib.contenttypes",
            "django.contrib.sessions",
            "django.contrib.messages",
            "django.contrib.staticfiles",
            "crispy_forms",
            "crispy_bootstrap5",
            "polymorphic",
            "ordered_model",
            "django_tables2",
            "crud_views_object_detail",
            "tests.test1.od_app",
            "crud_views.apps.CrudViewsConfig",
            "crud_views_experimental.apps.CrudViewsExperimentalConfig",
            "django_fsm",
            "crud_views_workflow.apps.CrudViewsWorkflowConfig",
            "crud_views_polymorphic.apps.CrudViewsPolymorphicConfig",
            "guardian",
            "crud_views_guardian.apps.CrudViewsGuardianConfig",
            "tests.test1.app",
        ],
        MIDDLEWARE=[
            "django.middleware.security.SecurityMiddleware",
            "django.contrib.sessions.middleware.SessionMiddleware",
            "django.middleware.common.CommonMiddleware",
            "django.middleware.csrf.CsrfViewMiddleware",
            "django.contrib.auth.middleware.AuthenticationMiddleware",
            "django.contrib.messages.middleware.MessageMiddleware",
            "django.middleware.clickjacking.XFrameOptionsMiddleware",
        ],
        ROOT_URLCONF="tests.test1.project.urls",
        TEMPLATES=[
            {
                "BACKEND": "django.template.backends.django.DjangoTemplates",
                "DIRS": [Path(__file__).resolve().parent / "od" / "templates"],
                "APP_DIRS": True,
                "OPTIONS": {
                    "context_processors": [
                        "django.template.context_processors.debug",
                        "django.template.context_processors.request",
                        "django.contrib.auth.context_processors.auth",
                        "django.contrib.messages.context_processors.messages",
                        "crud_views.lib.context_processor.crud_views_context",
                    ],
                },
            },
        ],
        DATABASES={
            "default": {
                "ENGINE": "django.db.backends.sqlite3",
                "NAME": ":memory:",
            },
            "shard": {
                "ENGINE": "django.db.backends.sqlite3",
                "NAME": ":memory:",
            },
        },
        # Internationalization
        LANGUAGE_CODE="en-us",
        TIME_ZONE="UTC",
        USE_I18N=True,
        USE_TZ=True,
        STATIC_URL="static/",
        DEFAULT_AUTO_FIELD="django.db.models.BigAutoField",
        AUTHENTICATION_BACKENDS=[
            "django.contrib.auth.backends.ModelBackend",
            "guardian.backends.ObjectPermissionBackend",
        ],
        ANONYMOUS_USER_NAME=None,
        # Django ViewSet configuration
        CRUD_VIEWS_EXTENDS="app/crud_views.html",
        CRUD_VIEWS_MANAGE_VIEWS_ENABLED="yes",
        # crispy
        CRISPY_TEMPLATE_PACK="bootstrap5",
        CRISPY_ALLOWED_TEMPLATE_PACKS="bootstrap5",
        # django_tables2
        DJANGO_TABLES2_TEMPLATE="django_tables2/bootstrap5.html",
        # django-pipeline reads settings.PIPELINE at import of pipeline.conf; must exist
        PIPELINE={},
    )

    django.setup()


@pytest.fixture
def database_routes(monkeypatch):
    """Request-local routing must enclose login and middleware, with independent test databases."""
    from contextlib import contextmanager
    from contextvars import ContextVar

    from django.contrib.contenttypes.models import ContentType
    from django.db import router

    selection = ContextVar("delete_test_database", default=None)

    class RequestRouter:
        def db_for_read(self, model, **hints):
            config = selection.get()
            if config is None:
                return None
            return config[1].get(model, config[0])

        def db_for_write(self, model, **hints):
            return self.db_for_read(model, **hints)

    monkeypatch.setattr(router, "routers", [RequestRouter()])

    @contextmanager
    def route(using, overrides=None):
        token = selection.set((using, overrides or {}))
        try:
            yield
        finally:
            selection.reset(token)

    ContentType.objects.clear_cache()
    yield route
    ContentType.objects.clear_cache()


@pytest.fixture
def user_a():
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_a", password="password")
    return user


@pytest.fixture
def cv_author():
    from tests.test1.app.views import cv_author as ret

    return ret


@pytest.fixture
def user_author_view(cv_author):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_author_view", password="password")

    user_viewset_permission(user, cv_author, "view")

    return user


@pytest.fixture
def client() -> Client:
    return Client()


@pytest.fixture
def client_user_author_view(client, user_author_view) -> Client:
    client.force_login(user_author_view)
    return client


@pytest.fixture
def user_author_change(cv_author):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_author_change", password="password")

    user_viewset_permission(user, cv_author, "change")

    return user


@pytest.fixture
def user_author_delete(cv_author):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_author_delete", password="password")

    user_viewset_permission(user, cv_author, "delete")

    return user


@pytest.fixture
def author_douglas_adams():
    from tests.test1.app.models import Author

    return Author.objects.create(first_name="Douglas", last_name="Adams")


@pytest.fixture
def user_author_add(cv_author):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_author_add", password="password")

    user_viewset_permission(user, cv_author, "add")

    return user


@pytest.fixture
def client_user_author_change(client, user_author_change) -> Client:
    client.force_login(user_author_change)
    return client


@pytest.fixture
def client_user_author_delete(client, user_author_delete) -> Client:
    client.force_login(user_author_delete)
    return client


@pytest.fixture
def client_user_author_add(client, user_author_add) -> Client:
    client.force_login(user_author_add)
    return client


@pytest.fixture
def client_user_a(client, user_a) -> Client:
    client.force_login(user_a)
    return client


@pytest.fixture
def author_terry_pratchett():
    from tests.test1.app.models import Author

    return Author.objects.create(first_name="Terry", last_name="Pratchett")


# --- Publisher fixtures ---


@pytest.fixture
def cv_bulk_filter():
    from tests.test1.app.views_bulk import cv_bulk_filter as ret

    return ret


@pytest.fixture
def user_bulk_filter_change(cv_bulk_filter):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_bulk_filter_change", password="password")
    user_viewset_permission(user, cv_bulk_filter, "view")
    user_viewset_permission(user, cv_bulk_filter, "change")
    return user


@pytest.fixture
def client_user_bulk_filter_change(client, user_bulk_filter_change):
    client.force_login(user_bulk_filter_change)
    return client


@pytest.fixture
def cv_bulk_publisher():
    from tests.test1.app.views_bulk import cv_bulk_publisher as ret

    return ret


@pytest.fixture
def bulk_publishers():
    from tests.test1.app.models import Publisher

    return [Publisher.objects.create(name=name) for name in ("Alpha", "Beta", "Locked Gamma")]


@pytest.fixture
def user_bulk_publisher_change(cv_bulk_publisher):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_bulk_publisher_change", password="password")
    user_viewset_permission(user, cv_bulk_publisher, "view")
    user_viewset_permission(user, cv_bulk_publisher, "change")
    return user


@pytest.fixture
def user_bulk_publisher_view(cv_bulk_publisher):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_bulk_publisher_view", password="password")
    user_viewset_permission(user, cv_bulk_publisher, "view")
    return user


@pytest.fixture
def client_user_bulk_publisher_change(client, user_bulk_publisher_change):
    client.force_login(user_bulk_publisher_change)
    return client


@pytest.fixture
def client_user_bulk_publisher_view(client, user_bulk_publisher_view):
    client.force_login(user_bulk_publisher_view)
    return client


@pytest.fixture
def user_bulk_publisher_delete(user_bulk_publisher_change, cv_bulk_publisher):
    user_viewset_permission(user_bulk_publisher_change, cv_bulk_publisher, "delete")
    return user_bulk_publisher_change


@pytest.fixture
def client_user_bulk_publisher_delete(client, user_bulk_publisher_delete):
    client.force_login(user_bulk_publisher_delete)
    return client


@pytest.fixture
def cv_publisher():
    from tests.test1.app.views import cv_publisher as ret

    return ret


@pytest.fixture
def publisher_penguin():
    from tests.test1.app.models import Publisher

    return Publisher.objects.create(name="Penguin")


@pytest.fixture
def publisher_harpercollins():
    from tests.test1.app.models import Publisher

    return Publisher.objects.create(name="HarperCollins")


@pytest.fixture
def user_publisher_view(cv_publisher):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_publisher_view", password="password")
    user_viewset_permission(user, cv_publisher, "view")
    return user


@pytest.fixture
def client_user_publisher_view(client, user_publisher_view) -> Client:
    client.force_login(user_publisher_view)
    return client


@pytest.fixture
def user_publisher_add(cv_publisher):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_publisher_add", password="password")
    user_viewset_permission(user, cv_publisher, "add")
    return user


@pytest.fixture
def client_user_publisher_add(client, user_publisher_add) -> Client:
    client.force_login(user_publisher_add)
    return client


@pytest.fixture
def user_publisher_change(cv_publisher):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_publisher_change", password="password")
    user_viewset_permission(user, cv_publisher, "change")
    return user


@pytest.fixture
def client_user_publisher_change(client, user_publisher_change) -> Client:
    client.force_login(user_publisher_change)
    return client


@pytest.fixture
def user_publisher_delete(cv_publisher):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_publisher_delete", password="password")
    user_viewset_permission(user, cv_publisher, "delete")
    return user


@pytest.fixture
def client_user_publisher_delete(client, user_publisher_delete) -> Client:
    client.force_login(user_publisher_delete)
    return client


@pytest.fixture
def user_publisher_view_delete(cv_publisher):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_publisher_view_delete", password="password")
    user_viewset_permission(user, cv_publisher, "view")
    user_viewset_permission(user, cv_publisher, "delete")
    return user


@pytest.fixture
def client_user_publisher_view_delete(client, user_publisher_view_delete) -> Client:
    client.force_login(user_publisher_view_delete)
    return client


# --- Book fixtures ---


@pytest.fixture
def cv_book():
    from tests.test1.app.views import cv_book as ret

    return ret


@pytest.fixture
def book_hitchhiker(publisher_penguin):
    from tests.test1.app.models import Book

    return Book.objects.create(title="The Hitchhiker's Guide to the Galaxy", publisher=publisher_penguin)


@pytest.fixture
def book_other_publisher(publisher_harpercollins):
    from tests.test1.app.models import Book

    return Book.objects.create(title="Other Book", publisher=publisher_harpercollins)


@pytest.fixture
def user_book_view(cv_book, cv_publisher):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_book_view", password="password")
    user_viewset_permission(user, cv_book, "view")
    # nested Book Read requests also need the core Publisher ancestor's model "view" (phase 06.18)
    user_viewset_permission(user, cv_publisher, "view")
    return user


@pytest.fixture
def client_user_book_view(client, user_book_view) -> Client:
    client.force_login(user_book_view)
    return client


@pytest.fixture
def user_book_add(cv_book, cv_publisher):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_book_add", password="password")
    user_viewset_permission(user, cv_book, "add")
    # nested Book Write requests also need the core Publisher ancestor's model "change" (phase 06.18)
    user_viewset_permission(user, cv_publisher, "change")
    return user


@pytest.fixture
def client_user_book_add(client, user_book_add) -> Client:
    client.force_login(user_book_add)
    return client


@pytest.fixture
def user_book_change(cv_book, cv_publisher):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_book_change", password="password")
    user_viewset_permission(user, cv_book, "change")
    # nested Book Write requests also need the core Publisher ancestor's model "change" (phase 06.18)
    user_viewset_permission(user, cv_publisher, "change")
    return user


@pytest.fixture
def client_user_book_change(client, user_book_change) -> Client:
    client.force_login(user_book_change)
    return client


@pytest.fixture
def user_book_delete(cv_book, cv_publisher):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_book_delete", password="password")
    user_viewset_permission(user, cv_book, "delete")
    # nested Book Write requests also need the core Publisher ancestor's model "change" (phase 06.18)
    user_viewset_permission(user, cv_publisher, "change")
    return user


@pytest.fixture
def client_user_book_delete(client, user_book_delete) -> Client:
    client.force_login(user_book_delete)
    return client


# --- Vehicle (polymorphic) fixtures ---


@pytest.fixture
def cv_vehicle():
    from tests.test1.app.views import cv_vehicle as ret

    return ret


@pytest.fixture
def car_sedan():
    from tests.test1.app.models import Car

    return Car.objects.create(name="Sedan", doors=4)


@pytest.fixture
def truck_semi():
    from tests.test1.app.models import Truck

    return Truck.objects.create(name="Semi", payload_tons=20)


@pytest.fixture
def user_vehicle_view(cv_vehicle):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_vehicle_view", password="password")
    user_viewset_permission(user, cv_vehicle, "view")
    return user


@pytest.fixture
def client_user_vehicle_view(client, user_vehicle_view) -> Client:
    client.force_login(user_vehicle_view)
    return client


@pytest.fixture
def user_vehicle_add(cv_vehicle):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_vehicle_add", password="password")
    user_viewset_permission(user, cv_vehicle, "add")
    return user


@pytest.fixture
def client_user_vehicle_add(client, user_vehicle_add) -> Client:
    client.force_login(user_vehicle_add)
    return client


@pytest.fixture
def user_vehicle_change(cv_vehicle):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_vehicle_change", password="password")
    user_viewset_permission(user, cv_vehicle, "change")
    return user


@pytest.fixture
def client_user_vehicle_change(client, user_vehicle_change) -> Client:
    client.force_login(user_vehicle_change)
    return client


@pytest.fixture
def user_vehicle_delete(cv_vehicle):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_vehicle_delete", password="password")
    user_viewset_permission(user, cv_vehicle, "delete")
    return user


@pytest.fixture
def client_user_vehicle_delete(client, user_vehicle_delete) -> Client:
    client.force_login(user_vehicle_delete)
    return client


# --- Campaign (workflow) fixtures ---


@pytest.fixture
def cv_campaign():
    from tests.test1.app.views import cv_campaign as ret

    return ret


@pytest.fixture
def campaign_new():
    from tests.test1.app.models import Campaign

    return Campaign.objects.create(name="Test Campaign")


@pytest.fixture
def campaign_active():
    from tests.test1.app.models import Campaign

    campaign = Campaign.objects.create(name="Active Campaign")
    campaign.wf_activate(by=None)
    campaign.save()
    return campaign


@pytest.fixture
def campaign_success():
    from tests.test1.app.models import Campaign

    campaign = Campaign.objects.create(name="Success Campaign")
    campaign.wf_activate(by=None)
    campaign.save()
    campaign.wf_done(by=None)
    campaign.save()
    return campaign


@pytest.fixture
def campaign_canceled():
    from tests.test1.app.models import Campaign

    campaign = Campaign.objects.create(name="Canceled Campaign")
    campaign.wf_cancel_new(by=None, comment="Canceled in test")
    campaign.save()
    return campaign


# --- Guardian fixtures ---


@pytest.fixture
def cv_guardian_author():
    from tests.test1.app.views import cv_guardian_author as ret

    return ret


@pytest.fixture
def cv_guardian_publisher():
    from tests.test1.app.views import cv_guardian_publisher as ret

    return ret


@pytest.fixture
def cv_guardian_book():
    from tests.test1.app.views import cv_guardian_book as ret

    return ret


@pytest.fixture
def author_b():
    from tests.test1.app.models import Author

    return Author.objects.create(first_name="Terry", last_name="Pratchett")


@pytest.fixture
def publisher_a():
    from tests.test1.app.models import Publisher

    return Publisher.objects.create(name="Pan Books")


@pytest.fixture
def publisher_b():
    from tests.test1.app.models import Publisher

    return Publisher.objects.create(name="Gollancz")


@pytest.fixture
def book_under_publisher_a(publisher_a):
    from tests.test1.app.models import Book

    return Book.objects.create(title="Hitchhiker's Guide", publisher=publisher_a)


@pytest.fixture
def user_guardian(db):
    from django.contrib.auth.models import User

    return User.objects.create_user(username="user_guardian", password="password")


@pytest.fixture
def client_guardian(client, user_guardian):
    client.force_login(user_guardian)
    return client


@pytest.fixture
def user_campaign_change(cv_campaign):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_campaign_change", password="password")
    user_viewset_permission(user, cv_campaign, "change")
    return user


@pytest.fixture
def client_user_campaign_change(client, user_campaign_change) -> Client:
    client.force_login(user_campaign_change)
    return client


@pytest.fixture
def user_campaign_view(cv_campaign):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_campaign_view", password="password")
    user_viewset_permission(user, cv_campaign, "view")
    return user


@pytest.fixture
def client_user_campaign_view(client, user_campaign_view) -> Client:
    client.force_login(user_campaign_view)
    return client


# --- Publisher Cascade fixtures ---


@pytest.fixture
def cv_publisher_cascade():
    from tests.test1.app.views import cv_publisher_cascade as ret

    return ret


@pytest.fixture
def user_publisher_cascade_delete(cv_publisher_cascade):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_publisher_cascade_delete", password="password")
    user_viewset_permission(user, cv_publisher_cascade, "delete")
    return user


@pytest.fixture
def client_user_publisher_cascade_delete(client, user_publisher_cascade_delete) -> Client:
    client.force_login(user_publisher_cascade_delete)
    return client


# --- Publisher Protected fixtures ---


@pytest.fixture
def cv_publisher_protected():
    from tests.test1.app.views import cv_publisher_protected as ret

    return ret


@pytest.fixture
def user_publisher_protected_delete(cv_publisher_protected):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_publisher_protected_delete", password="password")
    user_viewset_permission(user, cv_publisher_protected, "delete")
    return user


@pytest.fixture
def client_user_publisher_protected_delete(client, user_publisher_protected_delete) -> Client:
    client.force_login(user_publisher_protected_delete)
    return client


# --- Publisher FormSet fixtures ---


@pytest.fixture
def cv_publisher_formset():
    from tests.test1.app.views_formset import cv_publisher_formset as ret

    return ret


@pytest.fixture
def user_publisher_formset(cv_publisher_formset):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_publisher_formset", password="password")
    user_viewset_permission(user, cv_publisher_formset, "view")
    user_viewset_permission(user, cv_publisher_formset, "add")
    user_viewset_permission(user, cv_publisher_formset, "change")
    return user


@pytest.fixture
def client_user_publisher_formset(client, user_publisher_formset) -> Client:
    client.force_login(user_publisher_formset)
    return client


# --- Author Modal fixtures ---


@pytest.fixture
def cv_author_modal():
    from tests.test1.app.views import cv_author_modal as ret

    return ret


@pytest.fixture
def user_author_modal(cv_author_modal):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_author_modal", password="password")
    user_viewset_permission(user, cv_author_modal, "view")
    user_viewset_permission(user, cv_author_modal, "delete")
    return user


@pytest.fixture
def client_user_author_modal(client, user_author_modal) -> Client:
    client.force_login(user_author_modal)
    return client


@pytest.fixture
def cv_publisher_modal_protected():
    from tests.test1.app.views import cv_publisher_modal_protected as ret

    return ret


@pytest.fixture
def user_publisher_modal_protected_delete(cv_publisher_modal_protected):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_publisher_modal_protected_delete", password="password")
    user_viewset_permission(user, cv_publisher_modal_protected, "delete")
    return user


@pytest.fixture
def client_user_publisher_modal_protected_delete(client, user_publisher_modal_protected_delete) -> Client:
    client.force_login(user_publisher_modal_protected_delete)
    return client


@pytest.fixture
def cv_bulk_author():
    from tests.test1.app.views_bulk import cv_bulk_author as ret

    return ret


@pytest.fixture
def cv_bulk_code():
    from tests.test1.app.views_bulk import cv_bulk_code as ret

    return ret


@pytest.fixture
def user_bulk_author_change(cv_bulk_author):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_bulk_author_change", password="password")
    for permission in ("view", "change"):
        user_viewset_permission(user, cv_bulk_author, permission)
    return user


@pytest.fixture
def client_user_bulk_author_change(client, user_bulk_author_change):
    client.force_login(user_bulk_author_change)
    return client


@pytest.fixture
def user_bulk_code_change(cv_bulk_code):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_bulk_code_change", password="password")
    for permission in ("view", "change"):
        user_viewset_permission(user, cv_bulk_code, permission)
    return user


@pytest.fixture
def client_user_bulk_code_change(client, user_bulk_code_change):
    client.force_login(user_bulk_code_change)
    return client


@pytest.fixture
def cv_bulk_book():
    from tests.test1.app.views_bulk import cv_bulk_book as ret

    return ret


@pytest.fixture
def cv_bulk_tenant():
    from tests.test1.app.views_bulk import cv_bulk_tenant as ret

    return ret


@pytest.fixture
def user_bulk_book_without_parent(cv_bulk_book):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_bulk_book_change", password="password")
    for permission in ("view", "change"):
        user_viewset_permission(user, cv_bulk_book, permission)
    return user


@pytest.fixture
def user_bulk_book_change(user_bulk_book_without_parent, cv_bulk_publisher):
    for permission in ("view", "change"):
        user_viewset_permission(user_bulk_book_without_parent, cv_bulk_publisher, permission)
    return user_bulk_book_without_parent


@pytest.fixture
def client_user_bulk_book_change(client, user_bulk_book_change):
    client.force_login(user_bulk_book_change)
    return client


@pytest.fixture
def user_bulk_tenant_change(cv_bulk_tenant):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_bulk_tenant_change", password="password")
    for permission in ("view", "change"):
        user_viewset_permission(user, cv_bulk_tenant, permission)
    return user


@pytest.fixture
def client_user_bulk_tenant_change(client, user_bulk_tenant_change):
    client.force_login(user_bulk_tenant_change)
    return client


# --- S3File (resource) fixtures ---


@pytest.fixture
def cv_s3file():
    from tests.test1.app.resources import cv_s3file as ret

    return ret


@pytest.fixture
def user_s3file_view(cv_s3file):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_s3file_view", password="password")

    user_viewset_permission(user, cv_s3file, "view")

    return user


@pytest.fixture
def client_user_s3file_view(client, user_s3file_view) -> Client:
    client.force_login(user_s3file_view)
    return client


@pytest.fixture
def user_s3file_delete(cv_s3file):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_s3file_delete", password="password")

    user_viewset_permission(user, cv_s3file, "delete")

    return user


@pytest.fixture
def client_user_s3file_delete(client, user_s3file_delete) -> Client:
    client.force_login(user_s3file_delete)
    return client


@pytest.fixture
def cv_author_origin():
    from tests.test1.app.views import cv_author_origin as ret

    return ret


@pytest.fixture
def user_author_origin(cv_author_origin):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_author_origin", password="password")
    for perm in ("view", "add", "change", "delete"):
        user_viewset_permission(user, cv_author_origin, perm)
    return user


@pytest.fixture
def client_user_author_origin(client, user_author_origin) -> Client:
    client.force_login(user_author_origin)
    return client


@pytest.fixture
def cv_guardian_author_origin():
    from tests.test1.app.views import cv_guardian_author_origin as ret

    return ret


@pytest.fixture
def bundled(monkeypatch):
    """Turn on CRUD_VIEWS_ASSETS_BUNDLED for one test (settings are read at import, so patch the model)."""
    from crud_views.lib.settings import crud_views_settings

    monkeypatch.setattr(crud_views_settings, "assets_bundled", True)
    return crud_views_settings


@pytest.fixture
def pipeline_setting(monkeypatch):
    """Set settings.PIPELINE for one test WITHOUT override_settings.

    override_settings fires setting_changed; django-pipeline's receiver (pipeline.conf.reload_settings)
    does settings.update(value) and raises TypeError when the value reverts to None, giving
    order-dependent failures once any test imported pipeline. A plain setattr fires no signal.
    """
    from django.conf import settings

    def _set(conf):
        monkeypatch.setattr(settings, "PIPELINE", conf)

    return _set
