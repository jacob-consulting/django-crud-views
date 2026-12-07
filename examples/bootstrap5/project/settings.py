"""
Django settings for the django-crud-views example project.

One self-contained example app per crud_views feature — see the home page.
"""

import os
from pathlib import Path

from django.utils.translation import gettext_lazy as _

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-example-project-do-not-use-in-production"
DEBUG = True  # NOSONAR S4507: local example only; settings_demo.py sets DEBUG = False

# Navigation emits count-only INFO records; the example owns their console output.
# Enable this explicitly for the examples, including runs with DEBUG disabled.
CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = "log"
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "navigation_console": {"class": "logging.StreamHandler", "level": "INFO"},
    },
    "loggers": {
        "crud_views.experimental.navigation": {
            "handlers": ["navigation_console"],
            "level": "INFO",
            "propagate": False,
        },
    },
}

# Set when developing through the Cloudflare tunnel, see dev/docker-compose.yaml
_tunnel_host = os.environ.get("DEV_TUNNEL_HOSTNAME", "")
ALLOWED_HOSTS = ["localhost", "127.0.0.1", _tunnel_host] if _tunnel_host else []
CSRF_TRUSTED_ORIGINS = [f"https://{_tunnel_host}"] if _tunnel_host else []

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    "crispy_forms",
    "crispy_bootstrap5",
    "ordered_model",
    "django_fsm",
    "django_tables2",
    "django_filters",  # its locale/ catalog (e.g. "contains" in filter labels) only loads when installed
    "crud_views_object_detail",
    "polymorphic",
    "guardian",
    "crud_views.apps.CrudViewsConfig",
    "crud_views_experimental",
    "crud_views_workflow.apps.CrudViewsWorkflowConfig",
    "crud_views_polymorphic.apps.CrudViewsPolymorphicConfig",
    "crud_views_guardian.apps.CrudViewsGuardianConfig",
    "project",
    # example feature apps (one per crud_views feature)
    "library",
    "card_view",
    "nested",
    "navbar_demo",
    "navigation_demo",
    "formsets",
    "workflow",
    "polymorphic_demo",
    "guardian_demo",
    "resources",
    "object_detail",
    "conditional",
    "formsets_conditional",
    "queryset_conditional",
    "breadcrumbs",
    "context_buttons",
    "action_menus",
    "delete_demo",
    "custom_form",
    "bulk_selection",
    "label_modes",
    "flash_messages",
    "disabled_actions",
    "theming",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "project.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "django.template.context_processors.i18n",
                "crud_views.lib.context_processor.crud_views_context",
                "project.context_processors.project_info",
            ],
        },
    },
]

WSGI_APPLICATION = "project.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"

LANGUAGES = [
    ("en", _("English")),
    ("de", _("German")),
]
LOCALE_PATHS = [BASE_DIR / "locale"]

TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [("theming", BASE_DIR.parent.parent / "docs" / "assets" / "theming")]

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "/login/"
LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = "/"
SESSION_EXPIRE_AT_BROWSER_CLOSE = True

# django-crud-views
CRUD_VIEWS_EXTENDS = "project/crud_views.html"
CRUD_VIEWS_NAVS = {"main": "project.navigation.main_navigation"}
CRUD_VIEWS_BREADCRUMB_PREFIX = [{"title": _("Home"), "url_name": "home"}]
# the view title in project/crud_views.html is the page h1; the package's headings render as h2
CRUD_VIEWS_HEADER_LEVEL = 1
# Enable the Access check forms on local manage pages.
CRUD_VIEWS_MANAGE_ACCESS_TRACE = True
# form buttons (save, delete, cancel, filter apply / reset) show icon and text; merged per location, so the
# toolbar, row and card buttons keep their package floors
CRUD_VIEWS_LABEL_MODE_DEFAULTS = {"form": "both"}
# Native Cancel links work even when JavaScript is disabled.
CRUD_VIEWS_BUTTON_CLASSES = {"form:cancel-tag": "a"}

# public demo (see settings_demo.py); False for local runs
DEMO_MODE = False

# crispy forms
CRISPY_TEMPLATE_PACK = "bootstrap5"
CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"

# django-tables2
DJANGO_TABLES2_TEMPLATE = "crud_views/table/bootstrap5.html"

# crud_views_object_detail
CRUD_VIEWS_OBJECT_DETAIL_TEMPLATE_PACK_LAYOUT = "split-card"
CRUD_VIEWS_OBJECT_DETAIL_TEMPLATE_PACK_TYPES = "default"

# django-guardian
AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
    "guardian.backends.ObjectPermissionBackend",
]
ANONYMOUS_USER_NAME = None
