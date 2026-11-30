"""Actual Bootstrap example with a runner-owned database; loopback only.

No authentication shortcut: the browser uses the project's CSRF-protected login.
Fixture scenarios are confined to this process and never touch the developer DB.
"""

# ruff: noqa: E402 -- bind settings and disposable storage before django.setup().
import argparse
import importlib
import json
import os
import platform
import sys
from pathlib import Path
from wsgiref.simple_server import make_server

ROOT = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser()
parser.add_argument("--directory", required=True)
TEMP = Path(parser.parse_args().directory).resolve()
assert TEMP.is_dir() and TEMP.name.startswith("cv-manage-")
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "examples/bootstrap5"), str(ROOT)]
os.environ["DJANGO_SETTINGS_MODULE"] = "project.settings"
os.environ["CV_ACCESS_RECORD_REQUESTS"] = "0"

import django
from django.conf import settings

settings_path = Path(importlib.import_module("project.settings").__file__).resolve()
assert settings_path == ROOT / "examples/bootstrap5/project/settings.py"
settings.DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": str(TEMP / "db.sqlite3")}}
settings.MEDIA_ROOT = TEMP / "media"
settings.ALLOWED_HOSTS = ["127.0.0.1"]
settings.ROOT_URLCONF = __name__
settings.CRUD_VIEWS_NAVIGATION_QUERY_DEBUG = "off"
django.setup()

from django.contrib.auth import get_user_model
from django.contrib.staticfiles.handlers import StaticFilesHandler
from django.core.management import call_command
from django.core.wsgi import get_wsgi_application
from django.http import HttpResponse
from django.urls import include, path, reverse
from navigation_demo.models import PageAnswer, QuestionAnswer
from navigation_demo.seed import seed

import crud_views

assert Path(crud_views.__file__).resolve() == ROOT / "src/crud_views/__init__.py"
call_command("migrate", verbosity=0, interactive=False)
get_user_model().objects.create_superuser(username="browser", password="browser-only-password", email="")
get_user_model().objects.create_user(username="ungranted", password="browser-only-password")
seed()
first_page = PageAnswer.objects.filter(questionnaire_answer_id=101).order_by("page__position").first()
question = QuestionAnswer.objects.get(page_answer=first_page, is_answered=False)


def action_urls(name, kwargs):
    return {
        key: reverse(f"{name}-{key}", kwargs=kwargs, urlconf="project.urls") for key in ("detail", "update", "review")
    }


urls = {
    "login": reverse("login", urlconf="project.urls"),
    "entry": reverse("questionnaire_answer-list", urlconf="project.urls"),
    "owner": action_urls("questionnaire_answer", {"pk": 101}),
    "emptyOwner": action_urls("questionnaire_answer", {"pk": 303}),
    "page": action_urls("page_answer", {"questionnaire_answer_pk": 101, "pk": first_page.pk}),
    "question": action_urls(
        "question_answer", {"questionnaire_answer_pk": 101, "page_answer_pk": first_page.pk, "pk": question.pk}
    ),
}
urlpatterns = [path("favicon.ico", lambda request: HttpResponse(status=204)), path("", include("project.urls"))]

with make_server("127.0.0.1", 0, StaticFilesHandler(get_wsgi_application())) as server:
    print(
        json.dumps(
            {
                "ready": server.server_port,
                "database": str(TEMP),
                "pid": os.getpid(),
                "urls": urls,
                "ids": {"owner": 101, "page": first_page.pk, "question": question.pk},
                "runtime": {
                    "python": platform.python_version(),
                    "django": django.get_version(),
                    "pythonPath": sys.executable,
                    "packagePath": str(Path(crud_views.__file__).resolve()),
                    "settingsPath": str(settings_path),
                },
            }
        ),
        flush=True,
    )
    server.serve_forever()
