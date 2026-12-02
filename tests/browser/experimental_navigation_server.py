"""Actual Bootstrap example with a runner-owned database; loopback only.

No authentication shortcut: the browser uses the project's CSRF-protected login.
Fixture scenarios are confined to this process and never touch the developer DB.
"""

# ruff: noqa: E402 -- bind settings and disposable storage before django.setup().
import argparse
import copy
import importlib
import json
import os
import platform
import sys
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch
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
settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = "off"
django.setup()

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.contrib.staticfiles.handlers import StaticFilesHandler
from django.core.management import call_command
from django.core.wsgi import get_wsgi_application
from django.http import HttpResponse
from django.template.response import TemplateResponse
from django.test import override_settings
from django.urls import include, path, reverse
from navigation_demo.models import PageAnswer, QuestionAnswer, QuestionnaireAnswer
from navigation_demo.navigation import build_questionnaire_tree, questionnaire_navigation
from navigation_demo.seed import seed
from navigation_demo.views import QuestionnaireAnswerListView, QuestionnaireNavigationMixin

import crud_views
import crud_views_experimental
from crud_views_experimental.navigation import Navigation, NavNode

assert Path(crud_views.__file__).resolve() == ROOT / "src/crud_views/__init__.py"
assert Path(crud_views_experimental.__file__).resolve() == ROOT / "src/crud_views_experimental/__init__.py"
call_command("migrate", verbosity=0, interactive=False)
get_user_model().objects.create_superuser(username="browser", password="browser-only-password", email="")
get_user_model().objects.create_user(username="ungranted", password="browser-only-password")
seed()
first_page = PageAnswer.objects.filter(questionnaire_answer_id=101).order_by("page__position").first()
question = QuestionAnswer.objects.get(page_answer=first_page, is_answered=False)
second_question = QuestionAnswer.objects.filter(page_answer=first_page).exclude(pk=question.pk).get()
readonly = get_user_model().objects.create_user(username="readonly", password="browser-only-password")
readonly.user_permissions.add(
    *Permission.objects.filter(
        content_type__app_label="navigation_demo",
        codename__in=["view_questionnaireanswer", "view_pageanswer", "view_questionanswer"],
    )
)


def action_urls(name, kwargs):
    keys = ["detail", "update", "review"]
    keys.extend(["preview", "workflow", "history"] if name == "questionnaire_answer" else ["help"])
    return {key: reverse(f"{name}-{key}", kwargs=kwargs, urlconf="project.urls") for key in keys}


urls = {
    "login": reverse("login", urlconf="project.urls"),
    "entry": reverse("questionnaire_answer-list", urlconf="project.urls"),
    "owner": action_urls("questionnaire_answer", {"pk": 101}),
    "emptyOwner": action_urls("questionnaire_answer", {"pk": 303}),
    "page": action_urls("page_answer", {"questionnaire_answer_pk": 101, "pk": first_page.pk}),
    "question": action_urls(
        "question_answer", {"questionnaire_answer_pk": 101, "page_answer_pk": first_page.pk, "pk": question.pk}
    ),
    "secondQuestion": action_urls(
        "question_answer", {"questionnaire_answer_pk": 101, "page_answer_pk": first_page.pk, "pk": second_question.pk}
    ),
}
urlpatterns = [path("favicon.ico", lambda request: HttpResponse(status=204)), path("", include("project.urls"))]

LONG = 'Übersicht und ausführliche Beschreibung "<img src=x onerror=alert(1)>" & ' + "Langwort" * 28


def fixture_templates(overrides):
    templates = copy.deepcopy(settings.TEMPLATES)
    templates[0]["APP_DIRS"] = False
    templates[0]["OPTIONS"]["loaders"] = [
        ("django.template.loaders.locmem.Loader", overrides),
        "django.template.loaders.filesystem.Loader",
        "django.template.loaders.app_directories.Loader",
    ]
    return override_settings(TEMPLATES=templates)


def nodes_for(scenario, context):
    """Only declarations vary; actual routes, resolver, renderers and gates run."""
    if scenario in {"styles-stock", "styles-theme"}:
        return [
            NavNode(
                id="ordinary-group",
                label="Ordinary group",
                children=[
                    NavNode(
                        id="nested-group",
                        label="Nested group",
                        children=[NavNode(id="long-link", label=LONG, url=urls["owner"]["preview"])],
                    )
                ],
            ),
            NavNode(id="ordinary-link", label="Ordinary link", url=urls["owner"]["history"]),
            NavNode(id="current-group", label="Current branch", children=build_questionnaire_tree(context)),
        ]
    if scenario == "provider-error":
        raise RuntimeError("Intentional navigation provider error")
    if scenario == "reversal-error":
        return [NavNode(id="bad-route", label="Bad route", url_name="fixture-nonexistent-route")]
    if scenario == "configuration-error":
        return [NavNode(id="duplicate", label="First"), NavNode(id="duplicate", label="Second")]
    if scenario == "empty":
        return []
    if scenario == "one":
        return [NavNode(id="one", label="Ein vollständiges Ziel", url=urls["owner"]["detail"], icon="")]
    if scenario in {"denied-group", "denied-prune"}:
        return [
            NavNode(
                id="denied-parent",
                label="Denied destination, retained group",
                url=urls["owner"]["update"],
                permission="navigation_demo.nonexistent_permission",
                children=[NavNode(id="allowed-child", label="Allowed child", url=urls["owner"]["detail"])],
            ),
            NavNode(
                id="denied-leaf",
                label="Denied leaf",
                url=urls["question"]["update"],
                permission="navigation_demo.nonexistent_permission",
            ),
        ]
    if scenario == "no-match":
        return [NavNode(id="unmatched", label="Different ordinary path", url="/login/")]
    if scenario == "equal-pk":
        root = context.root
        other_root = QuestionnaireAnswer.objects.get(pk=202)
        other_parent = PageAnswer(pk=first_page.pk, page_id=first_page.page_id, questionnaire_answer=other_root)
        return [
            *build_questionnaire_tree(context),
            NavNode(
                id="equal-other-scope",
                label="Same question PK in different ancestry",
                viewset="question_answer",
                key="detail",
                obj=question,
                known_ancestors=(other_parent, other_root),
            ),
            NavNode(
                id="equal-other-viewset",
                label="Same PK in another ViewSet",
                viewset="questionnaire_answer",
                key="detail",
                obj=QuestionnaireAnswer(pk=question.pk, title="Other ViewSet"),
            ),
            NavNode(id="collection", viewset="questionnaire_answer", key="list", label="Collection section"),
            NavNode(
                id="exact-named",
                label="Exact named destination",
                url_name="question_answer-review",
                url_kwargs={"questionnaire_answer_pk": root.pk, "page_answer_pk": first_page.pk, "pk": question.pk},
            ),
            NavNode(id="literal-prefix", label="Prefix is not exact", url="/experimental-navigation/"),
        ]
    # Six nested groups, their own retained destinations, and enough leaves to scroll.
    leaves = [
        NavNode(
            id=f"leaf-{i}",
            label=f"{i}: {LONG}",
            url=f"{urls['owner']['detail']}?leaf={i}",
            icon="",
            answered=LONG,
            total=30,
        )
        for i in range(30)
    ]
    for level in reversed(range(6)):
        leaves = [
            NavNode(
                id=f"group-{level}",
                label=f"Gruppe {level}: {LONG}",
                url=f"{urls['owner']['detail']}?group={level}",
                children=leaves,
            )
        ]
    return leaves


class FixtureMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        scenario = request.COOKIES.get("navigation_scenario", "stock")
        if scenario == "stock" or not request.user.is_authenticated or request.META.get("REMOTE_ADDR") != "127.0.0.1":
            return self.get_response(request)
        with ExitStack() as stack:
            if scenario in {"styles-stock", "styles-theme"}:
                from crud_views.lib import button_classes

                tree = copy.copy(questionnaire_navigation)
                tree.items = lambda context: nodes_for(scenario, context)
                tree.node_content_template = "crud_views_experimental/navigation/node_content.html"
                stack.enter_context(
                    patch.object(QuestionnaireNavigationMixin, "cv_navigations", {"questionnaire": tree})
                )
                stack.enter_context(
                    patch.object(QuestionnaireNavigationMixin, "cv_extends_template", "browser/styles.html")
                )
                stack.enter_context(
                    fixture_templates(
                        {
                            "browser/styles.html": (
                                ROOT / "tests/browser/templates/experimental_navigation/styles.html"
                            ).read_text()
                        }
                    )
                )
                classes = {
                    "experimental-navigation-tree:wrapper": "compact-tree",
                    "experimental-navigation-tree:item": "compact-tree-item",
                    "experimental-navigation-tree:link": "compact-tree-row",
                    "experimental-navigation-tree:group": "compact-tree-row",
                    "experimental-navigation-tree:toggle": "btn btn-outline-secondary compact-tree-toggle",
                }
                stack.enter_context(
                    patch.dict(
                        button_classes._THEME_BUTTON_CLASSES, classes if scenario == "styles-theme" else {}, clear=True
                    )
                )
                stack.enter_context(override_settings(CRUD_VIEWS_BUTTON_CLASSES={}))
            elif scenario == "section-group":
                main = Navigation(
                    items=[
                        NavNode(
                            id="containing-menu",
                            label="Containing menu",
                            children=[
                                NavNode(
                                    id="containing-group",
                                    label="Containing group",
                                    children=[
                                        NavNode(
                                            id="collection",
                                            label="Questionnaires",
                                            viewset="questionnaire_answer",
                                            key="list",
                                        )
                                    ],
                                )
                            ],
                        )
                    ]
                )
                stack.enter_context(override_settings(CRUD_VIEWS_NAVS={"main": main}))
            elif scenario == "missing-adapter":
                # Remove the prerequisite before the real deferred enhancer executes.
                template = (
                    ROOT / "examples/bootstrap5/navigation_demo/templates/navigation_demo/crud_base.html"
                ).read_text()
                marker = "<script defer src=\"{% static 'crud_views_experimental/navigation/tree.js' %}\"></script>"
                assert template.count(marker) == 1
                stack.enter_context(
                    fixture_templates(
                        {
                            "navigation_demo/crud_base.html": template.replace(
                                marker, "<script>delete window.cv.adapters.collapse;</script>" + marker
                            ),
                        }
                    )
                )
            elif scenario == "empty-entry":

                def empty_queryset(view):
                    return QuestionnaireAnswer.objects.none()

                stack.enter_context(patch.object(QuestionnaireAnswerListView, "get_queryset", empty_queryset))
            elif scenario == "prefix":
                # The actual UI library namespace stays bootstrap; tree events must not derive from this prefix.
                from crud_views.lib import data_prefix

                stack.enter_context(patch.object(data_prefix, "_data_prefix", "theme"))
            elif scenario in {"overrides", "theme"}:
                from crud_views.lib import button_classes

                stack.enter_context(
                    patch.dict(
                        button_classes._THEME_BUTTON_CLASSES,
                        {"experimental-navigation-tree:wrapper": "browser-theme-wrapper"},
                    )
                )
                stack.enter_context(
                    override_settings(
                        CRUD_VIEWS_BUTTON_CLASSES={"experimental-navigation-tree:wrapper": "browser-project-wrapper"}
                        if scenario == "overrides"
                        else {}
                    )
                )
                templates = copy.deepcopy(settings.TEMPLATES)
                templates[0]["APP_DIRS"] = False
                templates[0]["OPTIONS"]["loaders"] = [
                    (
                        "django.template.loaders.locmem.Loader",
                        {
                            "browser/tree.html": "<div data-browser-structure>"
                            '{% include "crud_views_experimental/navigation/tree.html" %}</div>',
                            "browser/navbar.html": "<div data-browser-top>"
                            '{% include "crud_views_experimental/navigation/navbar.html" %}</div>',
                            "browser/content.html": "<span data-browser-content>"
                            "{{ node.label }} — custom content</span>",
                        },
                    ),
                    "django.template.loaders.filesystem.Loader",
                    "django.template.loaders.app_directories.Loader",
                ]
                stack.enter_context(override_settings(TEMPLATES=templates))
                declaration = copy.copy(questionnaire_navigation)
                declaration.template = "browser/tree.html"
                declaration.node_content_template = "browser/content.html"
                from project.navigation import main_navigation

                main = copy.copy(main_navigation)
                main.template = "browser/navbar.html"
                main.node_content_template = "browser/content.html"
                stack.enter_context(override_settings(CRUD_VIEWS_NAVS={"main": main}))
                stack.enter_context(
                    patch.object(QuestionnaireNavigationMixin, "cv_navigations", {"questionnaire": declaration})
                )
            elif scenario in {
                "deep",
                "deep-tree",
                "empty",
                "one",
                "denied-group",
                "denied-prune",
                "no-match",
                "equal-pk",
                "provider-error",
                "reversal-error",
                "configuration-error",
            }:

                def provider(context):
                    return nodes_for(scenario, context)

                tree = copy.copy(questionnaire_navigation)
                tree.items = provider
                tree.hide_denied_branches = scenario == "denied-prune"
                stack.enter_context(
                    patch.object(QuestionnaireNavigationMixin, "cv_navigations", {"questionnaire": tree})
                )
                if scenario not in {"equal-pk", "deep-tree"}:
                    main = Navigation(
                        items=provider, label="Hauptnavigation", hide_denied_branches=tree.hide_denied_branches
                    )
                    stack.enter_context(override_settings(CRUD_VIEWS_NAVS={"main": main}))
            response = self.get_response(request)
            if isinstance(response, TemplateResponse):
                response.render()
            response["X-Navigation-Fixture"] = scenario
            return response


settings.MIDDLEWARE = [*settings.MIDDLEWARE, "__main__.FixtureMiddleware"]

with make_server("127.0.0.1", 0, StaticFilesHandler(get_wsgi_application())) as server:
    print(
        json.dumps(
            {
                "ready": server.server_port,
                "database": str(TEMP),
                "pid": os.getpid(),
                "urls": urls,
                "ids": {"owner": 101, "page": first_page.pk, "question": question.pk},
                "headings": {
                    "page": f"Help for {first_page.page.title}",
                    "question": f"Help for {question.question.label}",
                    "secondQuestion": f"Help for {second_question.question.label}",
                },
                "preview": [
                    {
                        "title": page.page.title,
                        "questions": [
                            {"label": answer.question.label, "answer": answer.answer or "Not answered"}
                            for answer in page.question_answers.select_related("question").order_by(
                                "question__position", "pk"
                            )
                        ],
                    }
                    for page in PageAnswer.objects.filter(questionnaire_answer_id=101)
                    .select_related("page")
                    .order_by("page__position", "pk")
                ],
                "runtime": {
                    "python": platform.python_version(),
                    "django": django.get_version(),
                    "pythonPath": sys.executable,
                    "packagePath": str(Path(crud_views.__file__).resolve()),
                    "experimentalPackagePath": str(Path(crud_views_experimental.__file__).resolve()),
                    "settingsPath": str(settings_path),
                },
            }
        ),
        flush=True,
    )
    server.serve_forever()
