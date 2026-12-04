"""Application-owned answer selection, real destination checks and measured data costs."""

import importlib
import json
import os
import re
import shutil
import subprocess
from collections import Counter
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
from urllib.parse import urlsplit

import pytest
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import PermissionDenied
from django.db import connection
from django.template.loader import render_to_string
from django.test import override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import clear_url_caches, resolve, reverse
from django.utils.safestring import mark_safe
from lxml import html
from project.seeding import grant_model_perms

from crud_views.lib import button_classes as bc
from crud_views.lib import check as check_module
from crud_views.lib import link_access
from crud_views.lib.views import DetailViewPermissionRequired, UpdateViewPermissionRequired
from crud_views.lib.viewset import _REGISTRY, _REGISTRY_LOCK, ParentViewSet, ViewSet
from crud_views_experimental.navigation import NavigationContext

pytestmark = pytest.mark.django_db


def page_views():
    try:
        views = importlib.import_module("navigation_demo.views")
    except ModuleNotFoundError as exc:
        if exc.name != "navigation_demo.views":
            raise
        views = None
    assert views is not None, "Prepared answers must have real registered request views"
    return views


def page_target(views, data, kind):
    if kind == "owner":
        return views.cv_questionnaire_answer, data.root, {"pk": data.root.pk}
    kwargs = {"questionnaire_answer_pk": data.root.pk, "pk": data.first.pk}
    if kind == "page":
        return views.cv_page_answer, data.first, kwargs
    kwargs.update(page_answer_pk=data.first.pk, pk=data.questions[0].pk)
    return views.cv_question_answer, data.questions[0], kwargs


def walk_nodes(nodes):
    for node in nodes:
        yield node
        yield from walk_nodes(node.children)


def assert_owner_context(response, data):
    view = response.context["view"]
    context = view.cv_get_navigation_context("questionnaire")
    assert context.root == data.root
    assert context.known_ancestors == ()
    if view.cv_viewset.name == "questionnaire_answer":
        assert context.root is view.object
    else:
        from crud_views.lib.ancestors import _resolved_ancestor

        assert context.root is _resolved_ancestor(view, "questionnaire_answer")
        if view.cv_viewset.name == "question_answer":
            assert _resolved_ancestor(view, "page_answer") == data.first
    return view


def cancel_href(response):
    links = html.fromstring(response.content).xpath('//form//a[normalize-space(.)="Cancel"]/@href')
    assert len(links) == 1, "The actual crispy form must render one native Cancel link"
    return links[0]


@pytest.mark.parametrize("modal", [False, True])
@pytest.mark.parametrize("readonly", [False, True])
def test_help_instances(client, modal, readonly):
    views = page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    client.force_login(actor_for(models, actions=("view",) if readonly else ("view", "change")))
    assert views.cv_page_answer.is_view_registered("help"), "Each page needs a registered Help sibling"
    assert views.cv_question_answer.is_view_registered("help"), "Each question needs a registered Help sibling"
    targets = [page_target(views, data, "page"), page_target(views, data, "question")]
    viewset, _, kwargs = targets[-1]
    targets.append((viewset, data.questions[1], {**kwargs, "pk": data.questions[1].pk}))
    bodies = []
    urls = []
    for viewset, obj, kwargs in targets:
        url = reverse(viewset.get_router_name("help"), kwargs=kwargs)
        urls.append(url)
        match = resolve(url)
        assert match.func.view_class is viewset.get_view_class("help")
        assert match.kwargs == {key: str(value) for key, value in kwargs.items()}
        response = client.get(url, headers={"X-CV-Modal": "true"} if modal else {})
        assert response.status_code == 200
        assert response["Content-Type"] == "text/html; charset=utf-8"
        assert "x-cv-modal" in response.get("Vary", "").lower()
        assert response.context["object"] == obj
        assert not response.context_data.get("object_detail_groups")
        document = html.fromstring(response.content)
        heading = f"Help for {obj.page.title if viewset is views.cv_page_answer else obj.question.label}"
        headings = document.xpath("//*[self::h1 or self::h2 or self::h3 or self::h4 or self::h5]")
        assert heading in [node.text_content().strip() for node in headings]
        (faq,) = document.xpath('//*[@class="navigation-demo-help"]')
        bodies.append(faq.text_content().strip())
        assert "Can I finish this later?" in bodies[-1]
        assert faq.xpath("./p")[0].text_content() == (
            "Your saved answers remain available in Preview. If you are currently editing an answer, "
            "close Help and save before leaving."
        )
        assert not faq.xpath(".//form | .//input | .//textarea")
        if modal:
            assert document.xpath('//*[contains(@class,"modal-title")]')[0].text_content().strip() == heading
            assert not document.xpath('//header[@class="navigation-demo-owner"]')
        else:
            assert_owner_context(response, data)
            tree_element(response)
            (owner,) = document.xpath('//header[@class="navigation-demo-owner"]')
            assert owner.xpath(".//nav//a/@href") == [
                reverse(f"questionnaire_answer-{key}", kwargs={"pk": data.root.pk})
                for key in ("detail", "preview", "workflow", "history")
            ]
            assert not owner.xpath(".//nav//a[@aria-current]")
    assert len(set(urls)) == 3
    assert len(set(bodies)) == 1


@pytest.mark.parametrize("kind", ["page", "question"])
@pytest.mark.parametrize("key", ["detail", "update", "review"])
def test_help_presentation(client, caplog, kind, key):
    views = page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    client.force_login(actor_for(models))
    viewset, _, kwargs = page_target(views, data, kind)
    assert viewset.is_view_registered("help"), "The current object needs an explicit Help action"
    help_url = reverse(viewset.get_router_name("help"), kwargs=kwargs)
    with override_settings(CRUD_VIEWS_STRICT=True):
        response = client.get(reverse(viewset.get_router_name(key), kwargs=kwargs))
    assert response.status_code == 200
    document = html.fromstring(response.content)
    actions = document.xpath('//div[contains(@class,"card-header")]//a')
    (help_link,) = [link for link in actions if urlsplit(link.get("href")).path == help_url]
    assert help_link.text_content().strip() == "Help"
    assert help_link.get("aria-label", "Help") == "Help"
    assert help_link.get("data-cv-modal") is not None
    assert not help_link.xpath(".//i | .//svg")
    assert not [record for record in caplog.records if record.levelno >= 30 and "icon" in record.message.lower()]
    detail_url = reverse(viewset.get_router_name("detail"), kwargs=kwargs)
    (detail_link,) = [link for link in actions if urlsplit(link.get("href")).path == detail_url]
    assert detail_link.xpath(".//i | .//svg"), "Existing context actions keep the icon-only example floor"
    assert not detail_link.get("data-cv-modal")
    assert viewset.get_view_class("update").cv_modal is False
    if key == "update":
        assert document.xpath("//form[@method='post']")
        response = client.get(reverse(viewset.get_router_name(key), kwargs=kwargs), headers={"X-CV-Modal": "true"})
        assert response.status_code == 200
        assert html.fromstring(response.content).xpath("//form[@method='post']")
        assert_owner_context(response, data)


@pytest.mark.parametrize("modal", [False, True])
@pytest.mark.parametrize(
    "kind, denied",
    [(kind, denied) for kind in ("page", "question") for denied in ("target", "owner")] + [("question", "page")],
)
def test_help_permissions_each_model_grant(client, kind, denied, modal):
    views = page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    models.QuestionAnswer.objects.filter(pk=data.questions[0].pk).update(answer="Private saved answer")
    viewset, _, kwargs = page_target(views, data, kind)
    target_model = models.PageAnswer if kind == "page" else models.QuestionAnswer
    denied_model = {"target": target_model, "owner": models.QuestionnaireAnswer, "page": models.PageAnswer}[denied]
    actor = get_user_model().objects.create_user(username="help-partial-grants")
    for model in (models.QuestionnaireAnswer, models.PageAnswer, models.QuestionAnswer):
        if model is not denied_model:
            grant_model_perms(actor, model, actions=("view",))
    client.force_login(actor)
    response = client.get(
        reverse(viewset.get_router_name("help"), kwargs=kwargs), headers={"X-CV-Modal": "true"} if modal else {}
    )
    assert response.status_code == 403
    assert_help_undisclosed(response, data)


@pytest.mark.parametrize("kind", ["page", "question"])
@pytest.mark.parametrize("modal", [False, True])
@pytest.mark.parametrize("actor_kind, status", [("anonymous", 302), ("inactive", 302), ("no-grants", 403)])
def test_help_permissions_actor_admission(client, kind, modal, actor_kind, status):
    views = page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    models.QuestionAnswer.objects.filter(pk=data.questions[0].pk).update(answer="Private saved answer")
    if actor_kind != "anonymous":
        actor = (
            actor_for(models) if actor_kind == "inactive" else get_user_model().objects.create_user(username="denied")
        )
        if actor_kind == "inactive":
            actor.is_active = False
            actor.save(update_fields=["is_active"])
        client.force_login(actor)
    viewset, _, kwargs = page_target(views, data, kind)
    response = client.get(
        reverse(viewset.get_router_name("help"), kwargs=kwargs), headers={"X-CV-Modal": "true"} if modal else {}
    )
    assert response.status_code == status
    if status == 302:
        assert response["Location"].startswith("/login/")
    assert_help_undisclosed(response, data)


@pytest.mark.parametrize("kind", ["page", "question"])
@pytest.mark.parametrize("modal", [False, True])
def test_help_permissions_authenticated_inactive_actor(rf, monkeypatch, kind, modal):
    views = page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    actor = actor_for(models)
    actor.is_active = False
    # ModelBackend rejects inactive sessions; exercise the guard with an authenticated inactive actor too.
    viewset, _, kwargs = page_target(views, data, kind)
    target = viewset.get_view_class("help")
    render = Mock(side_effect=AssertionError("Inactive actors must not reach instance rendering"))
    monkeypatch.setattr(target, "get_context_data", render)
    request = rf.get(
        reverse(viewset.get_router_name("help"), kwargs=kwargs), headers={"X-CV-Modal": "true"} if modal else {}
    )
    request.user = actor
    view = target.as_view()
    with pytest.raises(PermissionDenied):
        view(request, **kwargs)
    render.assert_not_called()


def assert_help_undisclosed(response, data):
    body = response.content.decode()
    for protected in (
        data.root.title,
        data.first.page.title,
        data.questions[0].question.label,
        "Help for",
        "Can I finish this later?",
        "Private saved answer",
    ):
        assert protected not in body


@pytest.mark.parametrize("modal", [False, True])
@pytest.mark.parametrize(
    "kind, coordinate",
    [(kind, coordinate) for kind in ("page", "question") for coordinate in ("target", "owner", "wrong-owner")]
    + [("question", coordinate) for coordinate in ("page", "wrong-page", "other-owner-page")],
)
def test_help_permissions_nested_coordinates(client, kind, coordinate, modal):
    views = page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    data.questions[0].answer = "Private saved answer"
    data.questions[0].save(update_fields=["answer"])
    client.force_login(actor_for(models, actions=("view",)))
    viewset, _, kwargs = page_target(views, data, kind)
    if coordinate == "target":
        kwargs["pk"] = 999999
    elif coordinate == "owner":
        kwargs["questionnaire_answer_pk"] = 999999
    elif coordinate == "wrong-owner":
        kwargs["questionnaire_answer_pk"] = data.other.pk
    elif coordinate == "page":
        kwargs["page_answer_pk"] = 999999
    elif coordinate == "wrong-page":
        kwargs["page_answer_pk"] = data.later.pk
    else:
        kwargs["page_answer_pk"] = models.PageAnswer.objects.get(questionnaire_answer=data.other).pk
    response = client.get(
        reverse(viewset.get_router_name("help"), kwargs=kwargs), headers={"X-CV-Modal": "true"} if modal else {}
    )
    assert response.status_code == 404
    assert_help_undisclosed(response, data)


@pytest.mark.parametrize("kind", ["page", "question"])
@pytest.mark.parametrize("modal", [False, True])
def test_help_permissions_local_view_gate(client, monkeypatch, kind, modal):
    views = page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    models.QuestionAnswer.objects.filter(pk=data.questions[0].pk).update(answer="Private saved answer")
    client.force_login(actor_for(models))
    viewset, _, kwargs = page_target(views, data, kind)
    target = viewset.get_view_class("help")
    monkeypatch.setattr(target, "has_permission", lambda self: False)
    render = Mock(side_effect=AssertionError("Denied Help must not render protected instance content"))
    monkeypatch.setattr(target, "get_context_data", render)
    response = client.get(
        reverse(viewset.get_router_name("help"), kwargs=kwargs), headers={"X-CV-Modal": "true"} if modal else {}
    )
    assert response.status_code == 403
    render.assert_not_called()
    assert_help_undisclosed(response, data)


@pytest.mark.parametrize("kind", ["page", "question"])
@pytest.mark.parametrize("modal", [False, True])
def test_help_permissions_readonly_and_no_writes(client, kind, modal):
    views = page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    data.questions[0].answer = "Private saved answer"
    data.questions[0].save(update_fields=["answer"])
    client.force_login(actor_for(models, actions=("view",)))
    viewset, _, kwargs = page_target(views, data, kind)
    help_url = reverse(viewset.get_router_name("help"), kwargs=kwargs)
    update_url = reverse(viewset.get_router_name("update"), kwargs=kwargs)
    snapshot = {model: list(model.objects.order_by("pk").values()) for model in all_demo_models(models)}
    headers = {"X-CV-Modal": "true"} if modal else {}
    assert client.get(help_url, headers=headers).status_code == 200
    response = client.get(reverse(viewset.get_router_name("detail"), kwargs=kwargs))
    assert response.status_code == 200
    actions = html.fromstring(response.content).xpath('//div[contains(@class,"card-header")]//a')
    (help_link,) = [link for link in actions if urlsplit(link.get("href")).path == help_url]
    assert help_link.text_content().strip() == "Help"
    assert update_url not in [urlsplit(link.get("href")).path for link in actions]
    assert client.get(update_url).status_code == 403
    payload = {"answer": "Forbidden change", "is_answered": "on", "title": "Forbidden title"}
    assert client.post(help_url, payload, headers=headers).status_code == 405
    assert client.post(update_url, payload).status_code == 403
    assert snapshot == {model: list(model.objects.order_by("pk").values()) for model in all_demo_models(models)}


@pytest.mark.parametrize("kind", ["page", "question"])
@pytest.mark.parametrize("modal", [False, True])
def test_help_render_hostile_instance_headings(client, kind, modal):
    from django.utils.html import escape

    views = page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    viewset, obj, kwargs = page_target(views, data, kind)
    hostile = '<img src=x onerror="alert(1)"> & <script>private()</script>'
    if kind == "page":
        obj.page.title = hostile
        obj.page.save(update_fields=["title"])
        other = data.later
        other_label = other.page.title
    else:
        obj.question.label = hostile
        obj.question.save(update_fields=["label"])
        other = data.questions[1]
        other_label = other.question.label
    client.force_login(actor_for(models, actions=("view",)))
    bodies = []
    for current, label in ((obj, hostile), (other, other_label)):
        response = client.get(
            reverse(viewset.get_router_name("help"), kwargs={**kwargs, "pk": current.pk}),
            headers={"X-CV-Modal": "true"} if modal else {},
        )
        assert response.status_code == 200
        document = html.fromstring(response.content)
        selector = '//*[contains(@class,"modal-title")]' if modal else '//div[contains(@class,"card-header")]//h1'
        (heading,) = document.xpath(selector)
        assert heading.text_content().strip() == f"Help for {label}"
        assert not heading.xpath(".//img | .//script")
        if current == obj:
            assert str(escape(hostile)) in response.content.decode()
            assert hostile not in response.content.decode()
        bodies.append(document.xpath('//*[@class="navigation-demo-help"]')[0].text_content())
    assert bodies[0] == bodies[1]


@pytest.mark.parametrize("kind", ["owner", "page", "question"])
@pytest.mark.parametrize("key", ["detail", "update", "review"])
def test_actions_exact_routes_and_owner_context(client, kind, key):
    views = page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    client.force_login(actor_for(models))
    viewset, obj, kwargs = page_target(views, data, kind)
    urls = {key: reverse(viewset.get_router_name(key), kwargs=kwargs) for key in ("detail", "update", "review")}
    assert len(set(urls.values())) == 3
    assert urls["review"].endswith("/review/")
    match = resolve(urls[key])
    assert match.func.view_class is viewset.get_view_class(key)
    assert match.kwargs == {name: str(value) for name, value in kwargs.items()}
    response = client.get(urls[key])
    assert response.status_code == 200
    view = assert_owner_context(response, data)
    assert type(view) is viewset.get_view_class(key)
    assert view.cv_key == key
    assert response.context["object"] == obj
    document = html.fromstring(response.content)
    (header,) = document.xpath('//header[@class="navigation-demo-owner"]')
    assert header.xpath('.//*[contains(@class,"cv-navbar-identity")]/text()') == [data.root.title]
    assert header.xpath(".//nav//a/@href") == [
        reverse(f"questionnaire_answer-{action}", kwargs={"pk": data.root.pk})
        for action in ("detail", "preview", "workflow", "history")
    ]
    assert [link.text_content().strip() for link in header.xpath(".//nav//a")] == [
        "Detail",
        "Preview",
        "Workflow",
        "History",
    ]
    assert not header.xpath(".//nav//a//i | .//nav//a//svg")
    assert header.xpath('.//nav//a[@aria-current="true"]/@href') == (
        [urls["detail"]] if kind == "owner" and key == "detail" else []
    )
    if key == "detail":
        assert urls["update"] in [
            urlsplit(url).path for url in document.xpath('//div[contains(@class,"card-header")]//a/@href')
        ]
    result = view.cv_resolve_navigation("questionnaire")
    selected = [node for node in walk_nodes(result.nodes) if node.active]
    assert [node.id for node in selected] == [f"{viewset.name.replace('_', '-')}:{obj.pk}"]
    assert selected[0].current_page is (key == ("update" if kind == "question" else "detail"))
    assert [node.id for node in walk_nodes(result.nodes) if node.active_ancestor] == (
        []
        if kind == "owner"
        else [f"questionnaire-answer:{data.root.pk}"] + ([f"page-answer:{data.first.pk}"] if kind == "question" else [])
    )
    assert not viewset.is_view_registered("delete")
    if kind != "owner":
        assert not viewset.is_view_registered("list")


@pytest.mark.parametrize("kind", ["page", "question"])
def test_update_bare_get_cancel_and_scalar_post(client, kind):
    views = page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    client.force_login(actor_for(models))
    viewset, obj, kwargs = page_target(views, data, kind)
    update = reverse(viewset.get_router_name("update"), kwargs=kwargs)
    detail = reverse(viewset.get_router_name("detail"), kwargs=kwargs)
    assert "?" not in update
    response = client.get(update)
    assert response.status_code == 200
    assert_owner_context(response, data)
    assert cancel_href(response) == detail
    fields = set(response.context["form"].fields)
    assert fields == ({"answer", "is_answered"} if kind == "question" else set())
    before = (
        data.first.questionnaire_answer_id,
        data.first.page_id,
        data.questions[0].page_answer_id,
        data.questions[0].question_id,
    )
    response = client.post(
        update,
        {
            "answer": "Saved answer",
            "is_answered": "on",
            "page": 999999,
            "questionnaire_answer": data.other.pk,
            "page_answer": data.later.pk,
            "question": data.questions[1].question_id,
        },
    )
    assert response.status_code == 302
    assert response["Location"] == detail
    response = client.get(response["Location"])
    assert response.status_code == 200
    assert response.context["object"] == obj
    view = assert_owner_context(response, data)
    data.first.refresh_from_db()
    data.questions[0].refresh_from_db()
    assert before == (
        data.first.questionnaire_answer_id,
        data.first.page_id,
        data.questions[0].page_answer_id,
        data.questions[0].question_id,
    )
    if kind == "question":
        assert data.questions[0].answer == "Saved answer"
        assert data.questions[0].is_answered is True
        node = next(
            node
            for node in walk_nodes(view.cv_resolve_navigation("questionnaire").nodes)
            if node.id == f"question-answer:{obj.pk}"
        )
        assert node.url == detail


@pytest.mark.parametrize("kind", ["owner", "page", "question"])
@pytest.mark.parametrize("key", ["detail", "update", "review"])
def test_request_gate_authentication_denied_and_missing(client, kind, key):
    views = page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    viewset, _, kwargs = page_target(views, data, kind)
    url = reverse(viewset.get_router_name(key), kwargs=kwargs)
    response = client.get(url)
    assert response.status_code == 302 and response["Location"].startswith("/login/")
    client.force_login(get_user_model().objects.create_user(username="no-grants"))
    assert client.get(url).status_code == 403
    client.force_login(actor_for(models))
    assert client.get(reverse(viewset.get_router_name(key), kwargs={**kwargs, "pk": 999999})).status_code == 404
    if kind != "owner":
        wrong = reverse(viewset.get_router_name(key), kwargs={**kwargs, "questionnaire_answer_pk": data.other.pk})
        assert client.get(wrong).status_code == 404
        if key == "update":
            assert client.post(wrong, {"answer": "Forbidden", "is_answered": "on"}).status_code == 404
    if kind == "question":
        wrong = reverse(viewset.get_router_name(key), kwargs={**kwargs, "page_answer_pk": data.later.pk})
        assert client.get(wrong).status_code == 404


def test_request_gate_read_only_update_does_not_write(client):
    views = page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    client.force_login(actor_for(models, actions=("view",)))
    viewset, answer, kwargs = page_target(views, data, "question")
    update = reverse(viewset.get_router_name("update"), kwargs=kwargs)
    assert client.get(update).status_code == 403
    assert client.post(update, {"answer": "Forbidden", "is_answered": "on"}).status_code == 403
    answer.refresh_from_db()
    assert answer.answer == "" and answer.is_answered is False


@pytest.mark.parametrize("missing_ancestor", ["owner", "page"])
@pytest.mark.parametrize("key", ["detail", "update", "review"])
def test_request_gate_requires_each_ancestor_permission(client, missing_ancestor, key):
    views = page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    actor = get_user_model().objects.create_user(username="child-only")
    grant_model_perms(actor, models.QuestionAnswer, actions=("view", "change"))
    permitted_ancestor = models.PageAnswer if missing_ancestor == "owner" else models.QuestionnaireAnswer
    grant_model_perms(actor, permitted_ancestor, actions=("view", "change"))
    client.force_login(actor)
    viewset, answer, kwargs = page_target(views, data, "question")
    url = reverse(viewset.get_router_name(key), kwargs=kwargs)
    assert client.get(url).status_code == 403
    if key == "update":
        assert client.post(url, {"answer": "Forbidden", "is_answered": "on"}).status_code == 403
        answer.refresh_from_db()
        assert answer.answer == "" and answer.is_answered is False


def tree_element(response):
    trees = html.fromstring(response.content).xpath('//nav[@data-cv-experimental-navigation="tree"]')
    assert len(trees) == 1, "Object pages must render one complete scoped answer tree"
    return trees[0]


def test_render_tree_placement_controls_and_bare_update_link(client):
    views = page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    client.force_login(actor_for(models))
    response = client.get(reverse("questionnaire_answer-detail", kwargs={"pk": data.root.pk}))
    assert response.status_code == 200
    tree = tree_element(response)
    document = html.fromstring(response.content)
    assert tree.attrib["aria-label"] == f"Navigation for {data.root.title}"
    assert len(tree.xpath(".//li[@data-cv-experimental-node]")) == 8
    assert len(tree.xpath('.//button[@hidden][@aria-expanded="true"]')) == 3
    assert not tree.xpath(".//ul[@hidden]")
    assert len(document.xpath("//h1")) == 1
    ordered = list(document.iter())
    scoped = document.xpath('//nav[@data-cv-experimental-navigation="tree"]')[0]
    breadcrumb = document.xpath('//nav[@aria-label="breadcrumb"]')[0]
    shell = document.xpath('//main/div[@class="navigation-demo"]')[0]
    header = shell.xpath('./header[@class="navigation-demo-owner"]')[0]
    split = shell.xpath('./div[@class="navigation-demo-split"]')[0]
    card = split.xpath('./div[contains(concat(" ",normalize-space(@class)," ")," card ")]')[0]
    assert scoped in split.xpath("./aside//nav")
    assert ordered.index(breadcrumb) < ordered.index(header) < ordered.index(split)
    assert ordered.index(breadcrumb) < ordered.index(scoped) < ordered.index(card)
    assert card.xpath('.//a[contains(@href,"/update/")]')
    assert "3 of 4 answered" in tree.text_content()
    assert "Completed" in tree.text_content() and "In progress" in tree.text_content()
    styles = document.xpath('//link[@rel="stylesheet"]/@href')
    assert "/static/crud_views_experimental/navigation/navigation.css" in styles
    assert "/static/navigation_demo/navigation.css" in styles
    scripts = document.xpath("//script[@src]/@src")
    assert scripts.index("/static/crud_views/js/viewset.js") < scripts.index(
        "/static/crud_views_experimental/navigation/tree.js"
    )
    assert document.xpath('//script[@src="/static/crud_views_experimental/navigation/tree.js"][@defer]')
    _, question, kwargs = page_target(views, data, "question")
    link = tree.xpath(f'.//li[@data-cv-experimental-node="question-answer:{question.pk}"]/a/@href')
    assert link == [reverse("question_answer-update", kwargs=kwargs)]
    assert "?" not in link[0]
    form = client.get(link[0])
    assert form.status_code == 200
    assert form.context["object"] == question
    assert_owner_context(form, data)
    assert cancel_href(form) == reverse("question_answer-detail", kwargs=kwargs)
    assert tree_element(form).xpath('.//a[@aria-current="page"]/@href') == link


def test_shared_owner_header_omits_denied_edit_on_descendant(client):
    views = page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    client.force_login(actor_for(models, actions=("view",)))
    _, _, kwargs = page_target(views, data, "question")
    response = client.get(reverse("question_answer-detail", kwargs=kwargs))
    assert response.status_code == 200
    (header,) = html.fromstring(response.content).xpath('//header[@class="navigation-demo-owner"]')
    assert data.root.title in header.text_content()
    assert header.xpath(".//nav//a/@href") == [
        reverse(f"questionnaire_answer-{key}", kwargs={"pk": data.root.pk})
        for key in ("detail", "preview", "workflow", "history")
    ]
    assert not html.fromstring(response.content).xpath(
        '//div[contains(@class,"card-header")]//a[contains(@href,"/update/")]'
    )


@pytest.mark.parametrize(
    "key, paragraph",
    [
        ("preview", "Read saved answers together, including unanswered questions."),
        ("workflow", "Explore an illustrative questionnaire workflow."),
        ("history", "Read sample changes illustrating a questionnaire history."),
    ],
)
@pytest.mark.parametrize("readonly", [False, True])
def test_owner_sections_preserve_header_and_context_actions(client, key, paragraph, readonly):
    views = page_views()
    assert views.cv_questionnaire_answer.is_view_registered(key), f"Owner {key} section must be registered"
    models, _ = demo_modules()
    data = prepared_answers(models)
    client.force_login(actor_for(models, actions=("view",) if readonly else ("view", "change")))
    url = reverse(f"questionnaire_answer-{key}", kwargs={"pk": data.root.pk})
    response = client.get(url)
    assert response.status_code == 200
    assert_owner_context(response, data)
    document = html.fromstring(response.content)
    (header,) = document.xpath('//header[@class="navigation-demo-owner"]')
    assert header.xpath('.//*[contains(@class,"cv-navbar-identity")]/text()') == [data.root.title]
    assert [link.text_content().strip() for link in header.xpath(".//nav//a")] == [
        "Detail",
        "Preview",
        "Workflow",
        "History",
    ]
    assert header.xpath('.//nav//a[@aria-current="true"]/@href') == [url]
    assert not header.xpath(".//nav//a//i | .//nav//a//svg")
    (card_header,) = document.cssselect(".navigation-demo-content > .card-header")
    assert paragraph in card_header.text_content()
    assert response.context["view"].cv_paragraph == paragraph
    (content,) = document.xpath('//div[contains(@class,"card-body")]')
    assert content.xpath("./h2/text()") == [key.title()]
    assert not content.xpath(".//form | .//input | .//button")
    actions = [urlsplit(url).path for url in document.xpath('//div[contains(@class,"card-header")]//a/@href')]
    assert (reverse("questionnaire_answer-update", kwargs={"pk": data.root.pk}) in actions) is not readonly
    if key == "workflow":
        assert "illustrative" in content.text_content().lower()
    if key == "history":
        assert all("sample" in item.text_content().lower() for item in content.xpath(".//li"))
        assert content.xpath(".//li")


@pytest.mark.parametrize("key", ["preview", "workflow", "history"])
def test_owner_section_heading_contract(client, key):
    page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    client.force_login(actor_for(models, actions=("view",)))
    response = client.get(reverse(f"questionnaire_answer-{key}", kwargs={"pk": data.root.pk}))
    assert response.status_code == 200
    document = html.fromstring(response.content)
    (panel,) = document.cssselect(".navigation-demo-content > .card-header h1")
    assert panel.get("class").split() == ["h3", "mb-0"]
    (content,) = document.cssselect(".navigation-demo-content > .card-body")
    (section,) = content.xpath("./h2")
    assert section.text_content() == key.title()
    assert section.get("class") == "h4"
    if key == "preview":
        pages = content.xpath("./section/h3")
        assert [page.text_content() for page in pages] == ["First page", "Later page", "Empty page"]
        assert all(page.get("class") == "h5" for page in pages)


@pytest.mark.parametrize(
    "project_values, expected",
    [
        ({}, ("theme-section", "theme-page")),
        ({"heading:size-4": "project-section", "heading:size-5": "project-page"}, ("project-section", "project-page")),
        ({"heading:size-4": None, "heading:size-5": None}, ("", "")),
        ({"heading:size-4": "", "heading:size-5": ""}, ("", "")),
        (
            {"heading:size-4": 'section" onclick="alert(1)', "heading:size-5": 'page" onmouseover="alert(2)'},
            ('section" onclick="alert(1)', 'page" onmouseover="alert(2)'),
        ),
    ],
    ids=["theme", "project", "none", "empty", "escaped"],
)
def test_preview_heading_registry_and_escaping(client, project_values, expected):
    page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    title = '<img src=x onerror="alert(3)"> & page'
    models.PageDefinition.objects.filter(pk=data.first.page_id).update(title=title)
    client.force_login(actor_for(models, actions=("view",)))
    snapshot = dict(bc._THEME_BUTTON_CLASSES)
    bc.reset_button_classes_cache()
    try:
        bc.register_button_classes({"heading:size-4": "theme-section", "heading:size-5": "theme-page"})
        with override_settings(CRUD_VIEWS_BUTTON_CLASSES=project_values):
            response = client.get(reverse("questionnaire_answer-preview", kwargs={"pk": data.root.pk}))
            content = preview_content(response)
            (section,) = content.xpath("./h2")
            pages = content.xpath("./section/h3")
            assert section.get("class", "") == expected[0]
            assert len(pages) == 3
            assert all(page.get("class", "") == expected[1] for page in pages)
            assert pages[0].text_content() == title
            for heading in [section, *pages]:
                assert set(heading.attrib) <= {"class"}
                assert not heading.xpath("./*")
    finally:
        bc._THEME_BUTTON_CLASSES.clear()
        bc._THEME_BUTTON_CLASSES.update(snapshot)
        bc.reset_button_classes_cache()


def test_preview_saved_answers_independent_of_completion(client):
    views = page_views()
    assert views.cv_questionnaire_answer.is_view_registered("preview"), "Saved answers need a Preview section"
    models, _ = demo_modules()
    data = prepared_answers(models)
    models.QuestionAnswer.objects.filter(pk=data.questions[0].pk).update(answer="A saved draft")
    models.QuestionAnswer.objects.filter(pk=data.questions[1].pk).update(answer="   \n\t")
    client.force_login(actor_for(models, actions=("view",)))
    response = client.get(reverse("questionnaire_answer-preview", kwargs={"pk": data.root.pk}))
    assert response.status_code == 200
    (content,) = html.fromstring(response.content).xpath('//div[contains(@class,"card-body")]')
    assert content.xpath(".//h3/text()") == ["First page", "Later page", "Empty page"]
    assert content.xpath(".//dt/text()") == ["Answered first", "Answered tie", "Unanswered", "Later answer"]
    assert [answer.text_content().strip() for answer in content.xpath(".//dd")] == [
        "Not answered",
        "Yes",
        "A saved draft",
        "Yes",
    ]
    assert "No readable questions on this page." in content.text_content()


def preview_content(response):
    assert response.status_code == 200
    (content,) = html.fromstring(response.content).xpath('//div[contains(@class,"card-body")]')
    return content


def test_preview_saved_answers_order_escape_isolation_and_no_writes(client):
    page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    # Equal definition positions must use answer PKs, not insertion/prefetch accidents.
    models.PageDefinition.objects.filter(pk=data.later.page_id).update(position=10)
    page_title = '<script>alert("page")</script>'
    question_label = '<img src=x onerror="question()">'
    saved_answer = "  <script>answer()</script>\nSecond line & more  "
    models.PageDefinition.objects.filter(pk=data.first.page_id).update(title=page_title)
    models.QuestionDefinition.objects.filter(pk=data.questions[0].question_id).update(label=question_label)
    models.QuestionAnswer.objects.filter(pk=data.questions[0].pk).update(answer=saved_answer, is_answered=False)
    other_definition = models.PageDefinition.objects.create(title="Private other-owner page")
    other_question = models.QuestionDefinition.objects.create(
        page=other_definition, label="Private other-owner question"
    )
    other_page = models.PageAnswer.objects.create(questionnaire_answer=data.other, page=other_definition)
    models.QuestionAnswer.objects.create(
        page_answer=other_page, question=other_question, answer="Private other-owner saved answer"
    )
    before = {model: list(model.objects.order_by("pk").values()) for model in all_demo_models(models)}
    client.force_login(actor_for(models, actions=("view",)))
    response = client.get(reverse("questionnaire_answer-preview", kwargs={"pk": data.root.pk}))
    content = preview_content(response)
    assert content.xpath(".//h3/text()") == ["Later page", page_title, "Empty page"]
    assert content.xpath(".//dt/text()") == ["Later answer", "Answered first", "Answered tie", question_label]
    assert not content.xpath(".//script | .//img | .//form | .//input")
    (saved,) = content.xpath(".//dd[br]")
    assert len(saved.xpath("./br")) == 1
    assert saved.text_content() == saved_answer.replace("\n", "")
    assert content.xpath(".//section[2]//dt[last()]/text()") == [question_label]
    for denied in (data.other.title, other_definition.title, other_question.label, "Private other-owner saved answer"):
        assert denied not in response.content.decode()
    assert {model: list(model.objects.order_by("pk").values()) for model in all_demo_models(models)} == before


@pytest.mark.parametrize("answer", ["", " \n\t ", "  Saved text  "])
@pytest.mark.parametrize("answered", [False, True])
def test_preview_saved_answers_blankness_ignores_flags(client, answer, answered):
    page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    models.QuestionAnswer.objects.filter(pk=data.questions[0].pk).update(answer=answer, is_answered=answered)
    client.force_login(actor_for(models, actions=("view",)))
    content = preview_content(client.get(reverse("questionnaire_answer-preview", kwargs={"pk": data.root.pk})))
    (shown,) = content.xpath('.//dt[normalize-space(.)="Unanswered"]/following-sibling::dd[1]')
    assert shown.text_content() == (answer if answer.strip() else "Not answered")


def test_preview_saved_answers_no_pages(client):
    page_views()
    models, _ = demo_modules()
    root = models.QuestionnaireAnswer.objects.create(title="No pages")
    client.force_login(actor_for(models, actions=("view",)))
    content = preview_content(client.get(reverse("questionnaire_answer-preview", kwargs={"pk": root.pk})))
    assert not content.xpath(".//h3 | .//dt | .//dd")
    assert "No readable pages are available for this questionnaire." in content.text_content()


@pytest.mark.parametrize("missing", ["page", "question"])
def test_preview_permissions_model_grants_filter_readout(client, missing):
    page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    actor = get_user_model().objects.create_user(username="partial-preview")
    grant_model_perms(actor, models.QuestionnaireAnswer, actions=("view",))
    permitted = models.QuestionAnswer if missing == "page" else models.PageAnswer
    grant_model_perms(actor, permitted, actions=("view",))
    client.force_login(actor)
    response = client.get(reverse("questionnaire_answer-preview", kwargs={"pk": data.root.pk}))
    content = preview_content(response)
    assert not content.xpath(".//dt | .//dd")
    for answer in data.questions:
        assert answer.question.label not in content.text_content()
    if missing == "page":
        assert not content.xpath(".//h3")
        assert "No readable pages are available for this questionnaire." in content.text_content()
        assert not response.context["preview_pages"]
    else:
        assert content.xpath(".//h3/text()") == ["First page", "Later page", "Empty page"]
        assert content.text_content().count("No readable questions on this page.") == 3


@pytest.mark.parametrize("kind", ["page", "question"])
@pytest.mark.parametrize("hook", ["cv_has_access", "cv_action_enabled"])
def test_preview_permissions_per_target_denial(client, monkeypatch, kind, hook):
    views = page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    denied = data.first if kind == "page" else data.questions[1]
    target = views.cv_page_answer if kind == "page" else views.cv_question_answer
    monkeypatch.setattr(
        target.get_view_class("detail"),
        hook,
        classmethod(lambda cls, user, obj=None: obj is not None and obj.pk != denied.pk),
    )
    # Unique answer values make leakage assertions independent of other allowed rows.
    for answer in data.questions:
        models.QuestionAnswer.objects.filter(pk=answer.pk).update(answer=f"Saved answer {answer.pk} secret")
    client.force_login(actor_for(models))
    response = client.get(reverse("questionnaire_answer-preview", kwargs={"pk": data.root.pk}))
    content = preview_content(response)
    denied_questions = data.questions[:3] if kind == "page" else [denied]
    for answer in denied_questions:
        assert answer.question.label not in content.text_content()
        assert f"Saved answer {answer.pk} secret" not in response.content.decode()
    if kind == "page":
        assert data.first.page.title not in content.text_content()
        assert [page.pk for page in response.context["preview_pages"]] == [data.later.pk, data.empty.pk]
    assert "Later answer" in content.text_content()


@pytest.mark.parametrize("actor_kind, status", [("anonymous", 302), ("inactive", 302), ("no-grants", 403)])
def test_preview_permissions_request_gate(client, monkeypatch, actor_kind, status):
    views = page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    if actor_kind != "anonymous":
        actor = (
            actor_for(models) if actor_kind == "inactive" else get_user_model().objects.create_user(username="denied")
        )
        if actor_kind == "inactive":
            actor.is_active = False
            actor.save(update_fields=["is_active"])
        client.force_login(actor)
    projection = Mock(side_effect=AssertionError("Denied requests must not project child content"))
    monkeypatch.setattr(views.QuestionnaireAnswerPreviewView, "get_context_data", projection)
    response = client.get(reverse("questionnaire_answer-preview", kwargs={"pk": data.root.pk}))
    assert response.status_code == status
    projection.assert_not_called()
    for title in (data.root.title, data.first.page.title, data.questions[0].question.label):
        assert title not in response.content.decode()


def test_preview_permissions_root_gate_and_post_remain_authoritative(client, monkeypatch):
    views = page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    client.force_login(actor_for(models))
    url = reverse("questionnaire_answer-preview", kwargs={"pk": data.root.pk})
    before = list(models.QuestionAnswer.objects.order_by("pk").values())
    assert client.post(url, {"answer": "Unexpected write", "is_answered": "on"}).status_code == 405
    assert list(models.QuestionAnswer.objects.order_by("pk").values()) == before
    assert client.get(reverse("questionnaire_answer-preview", kwargs={"pk": 999999})).status_code == 404
    monkeypatch.setattr(views.QuestionnaireAnswerPreviewView, "has_permission", lambda self: False)
    checker = Mock(side_effect=AssertionError("Child link eligibility cannot admit the root request"))
    monkeypatch.setattr(views, "check_link_access", checker)
    assert client.get(url).status_code == 403
    checker.assert_not_called()


@pytest.mark.parametrize("page_count", [0, 1, 8])
def test_preview_projection_two_queries_and_loaded_ancestors(rf, monkeypatch, page_count):
    views = page_views()
    models, _ = demo_modules()
    root = models.QuestionnaireAnswer.objects.create(title="Projection costs")
    for index in range(page_count):
        definition = models.PageDefinition.objects.create(title=f"Page {index}", position=index)
        page = models.PageAnswer.objects.create(questionnaire_answer=root, page=definition)
        for position in range(3):
            question = models.QuestionDefinition.objects.create(
                page=definition, label=f"Question {position}", position=position
            )
            models.QuestionAnswer.objects.create(page_answer=page, question=question, answer="Saved")
    actor = actor_for(models, actions=("view",))
    actor.get_all_permissions()
    request = rf.get(reverse("questionnaire_answer-preview", kwargs={"pk": root.pk}))
    request.user = actor
    view = views.QuestionnaireAnswerPreviewView()
    view.setup(request, pk=str(root.pk))
    view.object = root
    checker = Mock(wraps=link_access.check_link_access)
    monkeypatch.setattr(views, "check_link_access", checker)
    # Isolate the explicit projection from request admission, navbar and tree rendering.
    with CaptureQueriesContext(connection) as projection_queries:
        context = view.get_context_data()
        pages = context["preview_pages"]
        values = [
            (page.page.title, [(answer.question.label, answer.answer) for answer in page.preview_questions])
            for page in pages
        ]
    assert len(projection_queries) == (2 if page_count else 1)
    assert len(values) == page_count
    assert checker.call_count == page_count * 4
    for call in checker.call_args_list:
        obj = call.kwargs["obj"]
        known = call.kwargs["known_ancestors"]
        assert known[-1] is root
        if call.args[0] is views.cv_page_answer.get_view_class("detail"):
            assert known == (root,)
            assert obj.questionnaire_answer_id == root.pk
        else:
            assert call.args[0] is views.cv_question_answer.get_view_class("detail")
            assert len(known) == 2
            assert any(known[0] is page for page in pages)
            assert obj.page_answer_id == known[0].pk
    with CaptureQueriesContext(connection) as rendering_queries:
        rendered = render_to_string("navigation_demo/preview.html", context)
    assert len(rendering_queries) == 0
    assert rendered.count("<dt>") == page_count * 3


@pytest.mark.parametrize("count", [0, 1, 3])
def test_render_empty_one_many_answer_entry(client, count):
    page_views()
    models, _ = demo_modules()
    client.force_login(actor_for(models))
    roots = [models.QuestionnaireAnswer.objects.create(title=f"Prepared {i}") for i in range(count)]
    response = client.get(reverse("questionnaire_answer-list"))
    assert response.status_code == 200
    document = html.fromstring(response.content)
    assert not document.xpath('//*[@data-cv-experimental-navigation="tree"]')
    assert "cv_navigations" not in response.context
    assert len(document.xpath("//main//table")) == 1
    if not count:
        assert "No questionnaire answers are available. Return to the examples home page." in document.text_content()
        assert document.xpath('//a[normalize-space(.)="Examples home"]/@href') == [reverse("home")]
    else:
        links = document.xpath("//main//table/tbody/tr/td[2]/a/@href")
        assert links == [reverse("questionnaire_answer-detail", kwargs={"pk": root.pk}) for root in roots]


def test_answer_list_sorts_titles_and_hides_denied_row_actions(client):
    page_views()
    models, _ = demo_modules()
    client.force_login(actor_for(models, actions=("view",)))
    models.QuestionnaireAnswer.objects.create(title="Zulu")
    models.QuestionnaireAnswer.objects.create(title="Alpha")
    response = client.get(reverse("questionnaire_answer-list"), {"sort": "title"})
    assert response.status_code == 200
    document = html.fromstring(response.content)
    assert document.xpath("//main//table/tbody/tr/td[2]/a/text()") == ["Alpha", "Zulu"]
    assert document.xpath('//main//table/tbody//a[contains(@href,"/detail/")]')
    assert not document.xpath('//main//table/tbody//a[contains(@href,"/update/")]')


def test_render_no_pages_owner_leaf_and_explanation(client):
    page_views()
    models, _ = demo_modules()
    root = models.QuestionnaireAnswer.objects.create(title="Empty questionnaire")
    client.force_login(actor_for(models))
    response = client.get(reverse("questionnaire_answer-detail", kwargs={"pk": root.pk}))
    tree = tree_element(response)
    assert len(tree.xpath(".//li")) == 1
    assert not tree.xpath(".//button")
    assert "This questionnaire has no pages yet." in response.content.decode()
    assert "Experimental navigation. APIs may change in minor releases; patch releases preserve compatibility." in (
        html.fromstring(response.content).text_content()
    )


@pytest.mark.parametrize("prune", [False, True])
def test_render_denied_parent_group_or_prune(client, monkeypatch, prune):
    views = page_views()
    models, navigation = demo_modules()
    data = prepared_answers(models)
    client.force_login(actor_for(models))
    monkeypatch.setattr(views.PageAnswerDetailView, "cv_action_enabled", classmethod(lambda cls, user, obj=None: False))
    monkeypatch.setattr(
        views.QuestionnaireNavigationMixin,
        "cv_navigations",
        {"questionnaire": replace(navigation.questionnaire_navigation, hide_denied_branches=prune)},
    )
    response = client.get(reverse("questionnaire_answer-detail", kwargs={"pk": data.root.pk}))
    tree = tree_element(response)
    assert not tree.xpath('.//a[contains(@href,"/page_answer/") and not(contains(@href,"/question_answer/"))]')
    first = tree.xpath(f'.//li[@data-cv-experimental-node="page-answer:{data.first.pk}"]')
    if prune:
        assert not first
        assert len(tree.xpath(".//li")) == 1
    else:
        assert len(first) == 1 and not first[0].xpath("./a")
        assert len(first[0].xpath(".//a")) == 3
        assert not tree.xpath(f'.//li[@data-cv-experimental-node="page-answer:{data.empty.pk}"]')


def test_render_empty_result_and_no_matching_entity(client, monkeypatch):
    views = page_views()
    models, navigation = demo_modules()
    data = prepared_answers(models)
    client.force_login(actor_for(models))
    url = reverse("questionnaire_answer-detail", kwargs={"pk": data.root.pk})
    monkeypatch.setattr(
        views.QuestionnaireNavigationMixin,
        "cv_navigations",
        {"questionnaire": replace(navigation.questionnaire_navigation, items=[])},
    )
    response = client.get(url)
    assert response.status_code == 200
    assert not html.fromstring(response.content).xpath('//*[@data-cv-experimental-navigation="tree"]')
    from crud_views_experimental.navigation import NavNode

    monkeypatch.setattr(
        views.QuestionnaireNavigationMixin,
        "cv_navigations",
        {
            "questionnaire": replace(
                navigation.questionnaire_navigation, items=[NavNode(id="home", label="Home", url="/")]
            )
        },
    )
    tree = tree_element(client.get(url))
    assert not tree.xpath(".//*[@aria-current]")


def test_render_metadata_and_labels_escape_upstream_safe_strings(client, monkeypatch):
    views = page_views()
    models, navigation = demo_modules()
    data = prepared_answers(models)
    client.force_login(actor_for(models))
    attack = '<img src=x onerror="alert(1)">'

    def supplied(context):
        nodes = navigation.build_questionnaire_tree(context)
        nodes[0].label = mark_safe(attack)
        nodes[0].node_attrs["answered"] = mark_safe(attack)
        return nodes

    monkeypatch.setattr(
        views.QuestionnaireNavigationMixin,
        "cv_navigations",
        {"questionnaire": replace(navigation.questionnaire_navigation, items=supplied)},
    )
    tree = tree_element(client.get(reverse("questionnaire_answer-detail", kwargs={"pk": data.root.pk})))
    assert not tree.xpath(".//img")
    assert tree.text_content().count(attack) == 2
    assert f"{attack} of 4 answered" in tree.text_content()


def test_render_denied_empty_pages_do_not_claim_no_source_pages(client, monkeypatch):
    views = page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    models.QuestionAnswer.objects.all().delete()
    client.force_login(actor_for(models))
    monkeypatch.setattr(views.PageAnswerDetailView, "cv_action_enabled", classmethod(lambda cls, user, obj=None: False))
    response = client.get(reverse("questionnaire_answer-detail", kwargs={"pk": data.root.pk}))
    tree = tree_element(response)
    assert len(tree.xpath(".//li")) == 1
    # The source panel legitimately displays this conditional's literal copy.
    assert not html.fromstring(response.content).xpath(
        '//main//p[normalize-space(.)="This questionnaire has no pages yet."]'
    )
    assert "0 of 0 answered" in tree.text_content()


def test_render_collection_entry_respects_destination_state(client, monkeypatch):
    views = page_views()
    models, _ = demo_modules()
    root = models.QuestionnaireAnswer.objects.create(title="Readable title")
    client.force_login(actor_for(models))
    monkeypatch.setattr(
        views.QuestionnaireAnswerDetailView, "cv_action_enabled", classmethod(lambda cls, user, obj=None: False)
    )
    response = client.get(reverse("questionnaire_answer-list"))
    assert response.status_code == 200 and root.title in response.content.decode()
    document = html.fromstring(response.content)
    assert document.xpath("//main//table/tbody/tr/td[2]/text()") == [root.title]
    assert not document.xpath(
        "//main//a[@href=$url]", url=reverse("questionnaire_answer-detail", kwargs={"pk": root.pk})
    )


def exported_page(response):
    document = html.fromstring(response.content)
    payloads = document.xpath('//script[@id="navigation-demo-questionnaire-data"][@type="application/json"]')
    assert len(payloads) == 1, "The actual page must embed its saved tree with json_script"
    return document, payloads[0], json.loads(payloads[0].text)


def test_flat_comparison_catalogue_flow(client):
    from project.features import FEATURES

    page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    client.force_login(actor_for(models))
    feature = next(feature for feature in FEATURES if feature.app == "navigation_demo")
    landing = client.get(reverse(feature.url_name))
    assert landing.status_code == 200
    owner_url = reverse("questionnaire_answer-detail", kwargs={"pk": data.root.pk})
    assert html.fromstring(landing.content).xpath("//a[@href=$url]", url=owner_url)
    owner = client.get(owner_url)
    assert owner.status_code == 200
    nested_url = reverse(
        "question_answer-detail",
        kwargs={
            "questionnaire_answer_pk": data.root.pk,
            "page_answer_pk": data.questions[1].page_answer_id,
            "pk": data.questions[1].pk,
        },
    )
    assert tree_element(owner).xpath(".//a[@href=$url]", url=nested_url)
    nested = client.get(nested_url)
    assert nested.status_code == 200
    document = html.fromstring(nested.content)
    sections = document.xpath('//section[@class="navigation-demo-comparison"]')
    assert len(sections) == 1, "Nested detail must expose an explanatory flat comparison section"
    (section,) = sections
    assert section.xpath('ancestor::div[contains(@class,"card-body")]')
    assert not section.xpath('ancestor::div[contains(@class,"card-header")]')
    assert "same answer using only its primary key" in section.text_content()
    (link,) = section.xpath('.//a[normalize-space(.)="Open flat detail"]')
    flat_url = reverse("flat_question_answer-detail", kwargs={"pk": data.questions[1].pk})
    assert link.get("href") == flat_url
    assert nested.context["open_flat_detail_url"] == flat_url
    assert not document.xpath('//div[contains(@class,"card-header")]//a[@href=$url]', url=flat_url)
    (heading,) = document.xpath('//header[@class="navigation-demo-owner"]')
    assert heading.xpath(".//nav//a/@href") == [
        reverse(f"questionnaire_answer-{key}", kwargs={"pk": data.root.pk})
        for key in ("detail", "preview", "workflow", "history")
    ]
    flat = client.get(link.get("href"))
    assert flat.status_code == 200
    assert flat.context["object"] == nested.context["object"] == data.questions[1]
    assert flat.resolver_match.kwargs == {"pk": str(data.questions[1].pk)}
    assert tree_element(flat).xpath('.//a[@aria-current="page"]/@href') == [flat_url]
    assert not html.fromstring(flat.content).xpath('//section[@class="navigation-demo-comparison"]')


def test_flat_comparison_checks_actual_destination(client, monkeypatch):
    views = page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    client.force_login(actor_for(models))
    _, _, kwargs = page_target(views, data, "question")
    kwargs["pk"] = data.questions[1].pk
    monkeypatch.setattr(
        views.FlatQuestionAnswerDetailView, "cv_action_enabled", classmethod(lambda cls, user, obj: False)
    )
    checker = Mock(wraps=views.check_link_access)
    monkeypatch.setattr(views, "check_link_access", checker)
    response = client.get(reverse("question_answer-detail", kwargs=kwargs))
    assert response.status_code == 200
    checker.assert_called_once_with(
        views.cv_flat_question_answer.get_view_class("detail"),
        user=response.context["view"].request.user,
        obj=data.questions[1],
        known_ancestors=(),
    )
    assert not response.context.get("open_flat_detail_url")
    document = html.fromstring(response.content)
    assert not document.xpath('//section[@class="navigation-demo-comparison"]')
    assert not document.xpath('//a[normalize-space(.)="Open flat detail"]')


@pytest.mark.parametrize("key", ["help", "review", "update"])
def test_flat_comparison_omitted_from_other_nested_operations(client, monkeypatch, key):
    views = page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    client.force_login(actor_for(models))
    _, _, kwargs = page_target(views, data, "question")
    checker = Mock(wraps=views.check_link_access)
    monkeypatch.setattr(views, "check_link_access", checker)
    response = client.get(reverse(f"question_answer-{key}", kwargs=kwargs))
    assert response.status_code == 200
    assert not response.context.get("open_flat_detail_url")
    assert not html.fromstring(response.content).xpath('//section[@class="navigation-demo-comparison"]')
    checker.assert_not_called()


def test_flat_question_detail_reuses_explicit_tree(client, monkeypatch):
    views = page_views()
    models, navigation = demo_modules()
    data = prepared_answers(models)
    client.force_login(actor_for(models, actions=("view",)))
    assert "flat_question_answer" in _REGISTRY, "The flat question detail must have a registered ViewSet"
    provider = Mock(wraps=navigation.build_questionnaire_tree)
    monkeypatch.setattr(views, "questionnaire_navigation", replace(navigation.questionnaire_navigation, items=provider))
    url = reverse("flat_question_answer-detail", kwargs={"pk": data.questions[1].pk})
    response = client.get(url)
    assert response.status_code == 200
    assert response.context["object"] == data.questions[1]
    assert response.resolver_match.kwargs == {"pk": str(data.questions[1].pk)}
    view = response.context["view"]
    assert not isinstance(view, views.QuestionnaireNavigationMixin)
    assert provider.call_count == 1
    (context,) = provider.call_args.args
    assert context.request is view.request and context.view is view
    assert context.root is view.object.page_answer.questionnaire_answer
    assert context.root == data.root
    result = response.context["tree"]
    document, _, payload = exported_page(response)
    assert payload == result.to_data()
    assert payload[0]["id"] == f"questionnaire-answer:{data.root.pk}"
    tree = tree_element(response)
    assert tree.xpath('.//a[@aria-current="page"]/@href') == [url]
    (owner,) = document.xpath('//header[@class="navigation-demo-owner"]')
    assert data.root.title in owner.text_content()
    assert owner.xpath(".//a/@href") == [reverse("questionnaire_answer-detail", kwargs={"pk": data.root.pk})]
    assert not owner.xpath(".//nav")
    assert "3 of 4 answered" in owner.text_content()
    assert document.xpath('//div[@class="navigation-demo-split"]/aside//nav')
    assert document.xpath('//div[@class="navigation-demo-split"]/div[contains(@class,"card")]')


@pytest.mark.parametrize("source_grants", [(), ("owner",), ("page",)], ids=["question-only", "no-page", "no-owner"])
def test_flat_question_only_reader_has_no_owner_output(client, monkeypatch, source_grants):
    views = page_views()
    models, navigation = demo_modules()
    data = prepared_answers(models)
    actor = get_user_model().objects.create_user(username="question-only")
    grant_model_perms(actor, models.QuestionAnswer, actions=("view",))
    for grant in source_grants:
        grant_model_perms(
            actor, {"owner": models.QuestionnaireAnswer, "page": models.PageAnswer}[grant], actions=("view",)
        )
    client.force_login(actor)
    assert "flat_question_answer" in _REGISTRY, "The flat question detail must have a registered ViewSet"
    provider = Mock(wraps=navigation.build_questionnaire_tree)
    monkeypatch.setattr(views, "questionnaire_navigation", replace(navigation.questionnaire_navigation, items=provider))
    response = client.get(reverse("flat_question_answer-detail", kwargs={"pk": data.questions[1].pk}))
    assert response.status_code == 200
    provider.assert_not_called()
    assert not response.context.get("tree")
    document = html.fromstring(response.content)
    for panel in document.xpath('//*[@id="snippet-panels"]'):
        panel.drop_tree()
    assert not document.xpath('//header[@class="navigation-demo-owner"]')
    assert not document.xpath('//*[@id="navigation-demo-sidebar"] | //*[@class="navigation-demo-split"]')
    assert not document.xpath('//*[@data-navigation-demo-toggle] | //*[@data-cv-experimental-navigation="tree"]')
    assert not document.xpath('//*[@id="navigation-demo-questionnaire-data"] | //*[@data-navigation-demo-export]')
    assert not document.xpath(
        "//main//a[@href=$url]", url=reverse("questionnaire_answer-detail", kwargs={"pk": data.root.pk})
    )
    live_text = document.xpath("//main")[0].text_content()
    assert data.root.title not in live_text and data.first.page.title not in live_text
    assert "3 of 4 answered" not in live_text
    (card,) = document.xpath('//div[contains(@class,"navigation-demo-content")]')
    assert data.questions[1].question.label in card.text_content() and "Yes" in card.text_content()
    assert "Page answer" not in card.text_content()


@pytest.mark.parametrize("source_grants", [False, True], ids=["no-grants", "source-grants-only"])
def test_flat_question_no_grants_denied(client, monkeypatch, source_grants):
    views = page_views()
    models, navigation = demo_modules()
    data = prepared_answers(models)
    actor = get_user_model().objects.create_user(username="flat-no-grants")
    if source_grants:
        for model in (models.QuestionnaireAnswer, models.PageAnswer):
            grant_model_perms(actor, model, actions=("view",))
    client.force_login(actor)
    assert "flat_question_answer" in _REGISTRY, "The flat question detail must have a registered ViewSet"
    provider = Mock(wraps=navigation.build_questionnaire_tree)
    monkeypatch.setattr(views, "questionnaire_navigation", replace(navigation.questionnaire_navigation, items=provider))
    response = client.get(reverse("flat_question_answer-detail", kwargs={"pk": data.questions[1].pk}))
    assert response.status_code == 403
    provider.assert_not_called()


@pytest.mark.parametrize("family", ["question_answer", "flat_question_answer"])
def test_flat_question_route_family_and_owner_isolation(client, family):
    page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    client.force_login(actor_for(models))

    def destination(answer, key="detail"):
        kwargs = {"pk": answer.pk}
        if family == "question_answer":
            kwargs.update(questionnaire_answer_pk=data.root.pk, page_answer_pk=answer.page_answer_id)
        return reverse(f"{family}-{key}", kwargs=kwargs)

    other_ids = set(
        models.QuestionAnswer.objects.filter(page_answer__questionnaire_answer=data.other).values_list("pk", flat=True)
    )
    other_node_ids = {f"question-answer:{pk}" for pk in other_ids}
    url = destination(data.questions[1])
    for current in (data.questions[1], data.questions[2]):
        response = client.get(url)
        assert response.status_code == 200 and response.context["object"] == current
        assert response.resolver_match.url_name == f"{family}-detail"
        assert response.resolver_match.kwargs["pk"] == str(current.pk)
        tree = tree_element(response)
        assert tree.get("aria-label") == f"Navigation for {data.root.title}"
        assert tree.xpath('.//a[@aria-current="page"]/@href') == [destination(current)]
        document, _, payload = exported_page(response)
        assert payload[0]["id"] == f"questionnaire-answer:{data.root.pk}"
        assert payload[0]["label"] == data.root.title
        question_nodes = [node for page in payload[0]["children"] for node in page["children"]]
        assert {node["id"] for node in question_nodes} == {f"question-answer:{answer.pk}" for answer in data.questions}
        assert not other_node_ids.intersection(tree.xpath(".//li/@data-cv-experimental-node"))
        assert not other_node_ids.intersection(node["id"] for node in question_nodes)
        assert [node["id"] for node in question_nodes if node["active"]] == [f"question-answer:{current.pk}"]
        assert [node["url"] for node in question_nodes if node["current_page"]] == [destination(current)]
        by_id = {node["id"]: node for node in question_nodes}
        for answer in data.questions:
            key = "update" if family == "question_answer" and not answer.is_answered else "detail"
            node = by_id[f"question-answer:{answer.pk}"]
            assert node["url"] == destination(answer, key)
            assert tree.xpath(".//li[@data-cv-experimental-node=$id]/a/@href", id=node["id"]) == [node["url"]]
        (owner,) = document.xpath('//header[@class="navigation-demo-owner"]')
        assert data.root.title in owner.text_content()
        if family == "question_answer":
            assert_owner_context(response, data)
            assert owner.xpath(".//nav//a/@href") == [
                reverse(f"questionnaire_answer-{key}", kwargs={"pk": data.root.pk})
                for key in ("detail", "preview", "workflow", "history")
            ]
        else:
            assert not owner.xpath(".//nav")
        (url,) = tree.xpath(
            ".//li[@data-cv-experimental-node=$id]/a/@href", id=f"question-answer:{data.questions[2].pk}"
        )
        assert url == destination(data.questions[2])


@pytest.mark.parametrize("denied", ["sibling", "owner"])
def test_flat_question_filtered_destinations_share_html_and_export(client, monkeypatch, denied):
    views = page_views()
    models, navigation = demo_modules()
    data = prepared_answers(models)
    client.force_login(actor_for(models, actions=("view",)))
    provider = Mock(wraps=navigation.build_questionnaire_tree)
    monkeypatch.setattr(views, "questionnaire_navigation", replace(navigation.questionnaire_navigation, items=provider))
    target = views.FlatQuestionAnswerDetailView if denied == "sibling" else views.QuestionnaireAnswerDetailView
    denied_object = data.questions[2] if denied == "sibling" else data.root
    monkeypatch.setattr(
        target, "cv_action_enabled", classmethod(lambda cls, user, obj=None: obj.pk != denied_object.pk)
    )
    response = client.get(reverse("flat_question_answer-detail", kwargs={"pk": data.questions[1].pk}))
    assert response.status_code == 200
    assert provider.call_count == 1
    document, _, payload = exported_page(response)
    result = response.context["tree"]
    assert payload == result.to_data()
    tree = tree_element(response)
    nodes = list(walk_nodes(result.nodes))
    assert tree.xpath(".//li/@data-cv-experimental-node") == [node.id for node in nodes]
    for node in nodes:
        assert tree.xpath(".//li[@data-cv-experimental-node=$id]/a/@href", id=node.id) == (
            [node.url] if node.url else []
        )
    assert payload[0]["metadata"] == {"page_count": 3, "answered": 3, "total": 4, "completed": False}
    (owner,) = document.xpath('//header[@class="navigation-demo-owner"]')
    assert data.root.title in owner.text_content() and "3 of 4 answered" in owner.text_content()
    if denied == "sibling":
        assert f"question-answer:{denied_object.pk}" not in [node.id for node in nodes]
        denied_url = reverse("flat_question_answer-detail", kwargs={"pk": denied_object.pk})
        assert not document.xpath("//main//a[@href=$url]", url=denied_url)
        assert denied_url not in json.dumps(payload)
        assert any(node.id == f"question-answer:{data.questions[1].pk}" for node in nodes)
    else:
        assert payload[0]["url"] is None
        assert not owner.xpath(".//a")
        assert not tree.xpath("./ul/li/a")
        assert tree.xpath('.//li[starts-with(@data-cv-experimental-node,"question-answer:")]/a')


@pytest.mark.parametrize("readonly", [False, True])
def test_export_reuse_same_result_on_real_page(client, monkeypatch, readonly):
    views = page_views()
    models, navigation = demo_modules()
    data = prepared_answers(models)
    client.force_login(actor_for(models, actions=("view",) if readonly else ("view", "change")))
    provider = Mock(wraps=navigation.build_questionnaire_tree)
    hook = Mock(wraps=navigation.question_metadata)
    monkeypatch.setattr(navigation, "question_metadata", hook)
    monkeypatch.setattr(
        views.QuestionnaireNavigationMixin,
        "cv_navigations",
        {"questionnaire": replace(navigation.questionnaire_navigation, items=provider)},
    )
    saved = []
    original = views.QuestionnaireNavigationMixin.cv_resolve_navigation

    def remember(view, name):
        result = original(view, name)
        saved.append(result)
        return result

    monkeypatch.setattr(views.QuestionnaireNavigationMixin, "cv_resolve_navigation", remember)
    response = client.get(reverse("questionnaire_answer-detail", kwargs={"pk": data.root.pk}))
    assert response.status_code == 200
    document, _, payload = exported_page(response)
    assert len(saved) == 1
    result = saved[0]
    assert payload == result.to_data()
    assert provider.call_count == 1
    assert hook.call_count == (3 if readonly else 4)

    def verify_hierarchy(items, container):
        rows = container.xpath("./li")
        assert [row.attrib["data-cv-experimental-node"] for row in rows] == [node["id"] for node in items]
        for node, row in zip(items, rows, strict=True):
            assert set(node) == {
                "id",
                "label",
                "icon",
                "url",
                "active",
                "active_ancestor",
                "current_page",
                "metadata",
                "children",
            }
            assert row.xpath("./a/@href") == ([node["url"]] if node["url"] else [])
            if node["children"]:
                verify_hierarchy(node["children"], row.xpath("./ul")[0])

    verify_hierarchy(payload, tree_element(response).xpath("./ul")[0])
    assert len(document.xpath('//*[@id="navigation-demo-questionnaire-data"]')) == 1
    if readonly:
        _, _, kwargs = page_target(views, data, "question")
        assert reverse("question_answer-update", kwargs=kwargs) not in json.dumps(payload)
    for template in ("tree", "navbar"):
        if template == "navbar":
            with pytest.warns(RuntimeWarning, match="exceeds one dropdown level"):
                result.render(template=f"crud_views_experimental/navigation/{template}.html")
        else:
            result.render(template=f"crud_views_experimental/navigation/{template}.html")
        assert result.to_data() == payload
    assert provider.call_count == 1 and hook.call_count == (3 if readonly else 4)


@pytest.mark.parametrize("flat", [False, True])
def test_export_json_script_keeps_hostile_label_and_metadata_passive(client, monkeypatch, flat):
    views = page_views()
    models, navigation = demo_modules()
    data = prepared_answers(models)
    client.force_login(actor_for(models))
    attack = '</script><img src=x onerror="alert(1)">&'

    def supplied(context):
        nodes = navigation.build_questionnaire_tree(context)
        nodes[0].label = mark_safe(attack)
        nodes[0].node_attrs["note"] = mark_safe(attack)
        return nodes

    declaration = replace(navigation.questionnaire_navigation, items=supplied)
    if flat:
        monkeypatch.setattr(views, "questionnaire_navigation", declaration)
        url = reverse("flat_question_answer-detail", kwargs={"pk": data.questions[1].pk})
    else:
        monkeypatch.setattr(views.QuestionnaireNavigationMixin, "cv_navigations", {"questionnaire": declaration})
        url = reverse("questionnaire_answer-detail", kwargs={"pk": data.root.pk})
    response = client.get(url)
    document, script, payload = exported_page(response)
    assert payload[0]["label"] == attack and payload[0]["metadata"]["note"] == attack
    assert "<" not in script.text and "&" not in script.text
    assert not document.xpath("//img[@onerror]")


def _require_node_and_jsdom(repo_root):
    found_node = shutil.which("node")
    missing = "Node executable is missing"
    if found_node is not None:
        node = str(Path(found_node).absolute())
        resolver = r"""
try {
    require.resolve('jsdom');
} catch (error) {
    if (error.code === 'MODULE_NOT_FOUND' && error.message.split('\n')[0] === "Cannot find module 'jsdom'") {
        process.exit(42);
    }
    throw error;
}
"""
        run = subprocess.run([node, "-e", resolver], text=True, capture_output=True, timeout=10, cwd=repo_root)
        if run.returncode == 0:
            return node
        if run.returncode != 42:
            pytest.fail("jsdom resolver failed:\n" + run.stdout + run.stderr)
        missing = "jsdom cannot be resolved"
    message = f"{missing}; install a compatible Node version and run `npm ci` in the repository root."
    if "CI" in os.environ:
        pytest.fail(message)
    pytest.skip(message)


@pytest.mark.parametrize("ci", [None, "true", ""], ids=["local", "ci-true", "ci-empty"])
@pytest.mark.parametrize("missing", ["node", "jsdom"])
def test_js_prerequisite_missing(monkeypatch, tmp_path, ci, missing):
    monkeypatch.delenv("CI", raising=False)
    if ci is not None:
        monkeypatch.setenv("CI", ci)
    which = Mock(return_value=None if missing == "node" else str(tmp_path / "node"))
    resolver = Mock(return_value=subprocess.CompletedProcess([], 42, "", ""))
    monkeypatch.setattr(shutil, "which", which)
    monkeypatch.setattr(subprocess, "run", resolver)
    expected = pytest.skip.Exception if ci is None else pytest.fail.Exception
    with pytest.raises(expected, match=r"npm ci.*repository root"):
        _require_node_and_jsdom(tmp_path)
    which.assert_called_once_with("node")
    assert resolver.call_count == (0 if missing == "node" else 1)


def test_js_prerequisite_unexpected_resolver_error(monkeypatch, tmp_path):
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.setattr(shutil, "which", Mock(return_value=str(tmp_path / "node")))
    result = subprocess.CompletedProcess([], 1, "", "phase-06.63-unexpected-resolver")
    monkeypatch.setattr(subprocess, "run", Mock(return_value=result))
    with pytest.raises(pytest.fail.Exception, match=re.escape("phase-06.63-unexpected-resolver")) as failure:
        _require_node_and_jsdom(tmp_path)
    assert "npm ci" not in str(failure.value)


@pytest.mark.parametrize("relative", [False, True], ids=["absolute-node", "relative-node"])
def test_js_prerequisite_resolved_executable_and_environment(monkeypatch, tmp_path, relative):
    lookup_cwd = tmp_path / "lookup"
    lookup_cwd.mkdir()
    repo_root = tmp_path / "repo"
    repo_root.mkdir()
    monkeypatch.chdir(lookup_cwd)
    monkeypatch.setenv("NODE_PATH", str(tmp_path / "custom_modules"))
    absolute_node = str(lookup_cwd / "relative-bin/node")
    which = Mock(return_value="relative-bin/node" if relative else absolute_node)
    resolver = Mock(return_value=subprocess.CompletedProcess([], 0, "", ""))
    monkeypatch.setattr(shutil, "which", which)
    monkeypatch.setattr(subprocess, "run", resolver)
    assert _require_node_and_jsdom(repo_root) == absolute_node
    which.assert_called_once_with("node")
    resolver.assert_called_once()
    assert resolver.call_args.args[0][:2] == [absolute_node, "-e"]
    assert resolver.call_args.kwargs["cwd"] == repo_root
    assert resolver.call_args.kwargs["timeout"] == 10
    assert "env" not in resolver.call_args.kwargs


def test_export_script_consumes_real_page_and_empty_data_with_text_content(client):
    page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    client.force_login(actor_for(models))
    response = client.get(reverse("questionnaire_answer-detail", kwargs={"pk": data.root.pk}))
    document, _, _ = exported_page(response)
    assert document.xpath('//script[@defer][@src="/static/navigation_demo/export.js"]')
    example_dir = Path(__file__).parent
    source = example_dir / "static/navigation_demo/export.js"
    assert source.is_file(), "The project-owned export consumer must exist"
    node = _require_node_and_jsdom(example_dir.parents[2])
    runner = """
const fs = require('node:fs');
const assert = require('node:assert/strict');
const {JSDOM} = require('jsdom');
const dom = new JSDOM(fs.readFileSync(0, 'utf8'), {runScripts: 'outside-only'});
const window = dom.window;
window.fetch = () => { throw new Error('Export must not fetch'); };
Object.defineProperty(window.Element.prototype, 'innerHTML', {set() { throw new Error('Use textContent'); }});
const source = fs.readFileSync(process.argv[1], 'utf8');
window.eval(source);
window.document.dispatchEvent(new window.Event('DOMContentLoaded'));
const count = window.document.querySelector('[data-navigation-demo-count]');
assert.equal(count.textContent, '8');
assert.equal(count.closest('[data-navigation-demo-export]').hidden, false);
window.document.getElementById('navigation-demo-questionnaire-data').textContent = '[]';
window.eval(source);
window.document.dispatchEvent(new window.Event('DOMContentLoaded'));
assert.equal(count.textContent, '0');
dom.window.close();
"""
    run = subprocess.run(
        [node, "-e", runner, str(source)],
        input=response.content.decode(),
        text=True,
        capture_output=True,
        timeout=30,
        cwd=example_dir.parents[2],
    )
    assert run.returncode == 0, run.stdout + run.stderr


def test_export_source_selection_is_explicit_and_app_relative():
    views = page_views()
    expected = (
        "models.py",
        "views.py",
        "forms.py",
        "navigation.py",
        "templates/navigation_demo/node_content.html",
        "templates/navigation_demo/base.html",
        "templates/navigation_demo/crud_base.html",
        "templates/navigation_demo/answer_list.html",
        "templates/navigation_demo/preview.html",
        "templates/navigation_demo/workflow.html",
        "templates/navigation_demo/history.html",
        "templates/navigation_demo/help.html",
        "static/navigation_demo/export.js",
        "static/navigation_demo/navigation.css",
    )
    for viewset, keys in (
        (views.cv_questionnaire_answer, ("list", "detail", "update", "review", "preview", "workflow", "history")),
        (views.cv_page_answer, ("detail", "update", "review", "help")),
        (views.cv_question_answer, ("detail", "update", "review", "help")),
        (views.cv_flat_question_answer, ("detail",)),
    ):
        assert set(viewset.get_all_views()) - {"manage"} == set(keys)
        for key in keys:
            assert viewset.get_view_class(key).example_source_files == expected
    for name in expected:
        path = Path(name)
        assert not path.is_absolute() and ".." not in path.parts
        assert (Path(__file__).parent / path).is_file()


def test_navigation_main_and_questionnaire_resolve_independently_on_real_descendant(client, monkeypatch):
    from project.navigation import main_navigation

    from crud_views_experimental.navigation import Navigation, resolve_navigation

    views = page_views()
    models, navigation = demo_modules()
    data = prepared_answers(models)
    actor = actor_for(models)
    client.force_login(actor)
    main_provider = Mock(wraps=main_navigation.items)
    tree_provider = Mock(wraps=navigation.build_questionnaire_tree)
    unused = Mock(side_effect=AssertionError("Unused attached/global navigation must not build"))
    monkeypatch.setattr(
        views.QuestionnaireNavigationMixin,
        "cv_navigations",
        {
            "questionnaire": replace(navigation.questionnaire_navigation, items=tree_provider),
            "unused": Navigation(items=unused),
        },
    )
    _, _, kwargs = page_target(views, data, "question")
    with override_settings(
        CRUD_VIEWS_NAVS={
            "main": replace(main_navigation, items=main_provider),
            "unused": Navigation(items=unused),
        }
    ):
        response = client.get(reverse("question_answer-update", kwargs=kwargs))
        assert response.status_code == 200
        document, _, payload = exported_page(response)
        main = document.xpath('//nav[@data-cv-experimental-navigation="top"]')
        assert len(main) == 1, "The scoped questionnaire page must also render named main"
        tree = tree_element(response)
        assert main[0].get("aria-label") == "Main navigation"
        assert tree.get("aria-label") == f"Navigation for {data.root.title}"
        assert main[0].get("id") != tree.get("id")
        ids = document.xpath("//*[@id]/@id")
        assert len(ids) == len(set(ids))
        assert main[0].xpath('.//li[@data-cv-experimental-node="questionnaire_answer-list"]/a/@href') == [
            reverse("questionnaire_answer-list")
        ]
        assert tree.xpath('.//a[@aria-current="page"]/@href') == [reverse("question_answer-update", kwargs=kwargs)]
        assert main_provider.call_count == tree_provider.call_count == 1
        unused.assert_not_called()
        assert payload[0]["id"] == f"questionnaire-answer:{data.root.pk}"
        assert document.xpath('//link[@href="/static/crud_views_experimental/navigation/navigation.css"]/@href') == [
            "/static/crud_views_experimental/navigation/navigation.css"
        ]
        assert len(document.xpath('//script[@src="/static/crud_views_experimental/navigation/tree.js"]')) == 1
        assert len(document.xpath('//script[@src="/static/navigation_demo/export.js"]')) == 1
        view = response.context["view"]
        resolve_navigation("main", NavigationContext(request=view.request, view=view))
        assert main_provider.call_count == 2 and tree_provider.call_count == 1
        view.cv_resolve_navigation("questionnaire")
        assert main_provider.call_count == tree_provider.call_count == 2
        unused.assert_not_called()


@pytest.mark.parametrize(
    "route",
    [
        "questionnaire_answer-list",
        "question_answer-update",
        "questionnaire_answer-preview",
        "questionnaire_answer-workflow",
        "questionnaire_answer-history",
        "page_answer-help",
        "question_answer-help",
        "flat_question_answer-detail",
    ],
)
def test_navigation_source_panels_render_actual_selected_files(client, route):
    from project.features import FEATURES

    views = page_views()
    models, _ = demo_modules()
    data = prepared_answers(models)
    client.force_login(actor_for(models))
    kwargs = page_target(views, data, "question")[2] if route == "question_answer-update" else {}
    if route == "flat_question_answer-detail":
        kwargs = {"pk": data.questions[1].pk}
    if route in {"page_answer-help", "question_answer-help"}:
        kind = "page" if route == "page_answer-help" else "question"
        viewset, _, kwargs = page_target(views, data, kind)
        assert viewset.is_view_registered("help")
    if route in {"questionnaire_answer-preview", "questionnaire_answer-workflow", "questionnaire_answer-history"}:
        assert views.cv_questionnaire_answer.is_view_registered(route.split("-")[-1])
        kwargs = {"pk": data.root.pk}
    response = client.get(reverse(route, kwargs=kwargs))
    assert response.status_code == 200
    document = html.fromstring(response.content)
    feature = next(feature for feature in FEATURES if feature.app == "navigation_demo")
    assert document.xpath('//*[@id="example-about"]')
    panels = document.xpath('//*[@id="snippet-panels"]')
    assert len(panels) == 1, "Catalogue enrollment must expose the actual selected source panels"
    shown = panels[0].xpath('.//div[contains(concat(" ",normalize-space(@class)," ")," accordion-collapse ")]')
    assert [panel.get("id") for panel in shown] == [
        "snippet-navigation_demo-" + name.replace(".", "-").replace("/", "-") for name in views.EXAMPLE_SOURCE_FILES
    ]
    for panel, name in zip(shown, views.EXAMPLE_SOURCE_FILES, strict=True):
        assert panel.xpath(".//pre")[0].text_content().strip() == (Path(__file__).parent / name).read_text().strip()
    assert panels[0].xpath(".//a[@href=$url]", url=feature.docs[0].url)


def test_navigation_full_catalogue_seed_twice_preserves_existing_scenarios():
    from io import StringIO

    from django.apps import apps
    from django.core.management import call_command
    from formsets.models import Questionnaire
    from project.features import FEATURES

    models, _ = demo_modules()
    first = StringIO()
    call_command("seed", stdout=first)
    assert first.getvalue().count("seeded navigation_demo\n") == 1
    assert models.QuestionnaireAnswer.objects.count() == 3
    assert Questionnaire.objects.exists()
    root = models.QuestionnaireAnswer.objects.first()
    root.title = "User edited answer title"
    root.save(update_fields=["title"])
    answer = models.QuestionAnswer.objects.first()
    answer.answer = "User edited response"
    answer.save(update_fields=["answer"])
    feature_apps = {feature.app for feature in FEATURES}
    seeded_models = [
        model for model in apps.get_models() if model._meta.app_label in feature_apps and model._meta.managed
    ]

    def snapshot():
        return {model._meta.label: list(model.objects.order_by("pk").values()) for model in seeded_models}

    before = snapshot()
    second = StringIO()
    call_command("seed", stdout=second)
    assert second.getvalue().splitlines() == first.getvalue().splitlines()
    assert snapshot() == before
    developer = get_user_model().objects.get(username="developer")
    assert all(
        developer.has_perm(f"navigation_demo.view_{model._meta.model_name}") for model in all_demo_models(models)
    )
    assert not any(
        developer.has_perm(f"navigation_demo.{action}_{model._meta.model_name}")
        for model in all_demo_models(models)
        for action in ("add", "change", "delete")
    )


def demo_modules():
    """Keep the initial missing app an explicit feature assertion, not a collection error."""
    try:
        models = importlib.import_module("navigation_demo.models")
        navigation = importlib.import_module("navigation_demo.navigation")
    except ModuleNotFoundError as exc:
        if exc.name not in {"navigation_demo.models", "navigation_demo.navigation"}:
            raise
        models = navigation = None
    assert models is not None and navigation is not None, "The prepared-answer navigation provider must exist"
    return models, navigation


def prepared_answers(models):
    root = models.QuestionnaireAnswer.objects.create(title="Prepared answers")
    later_definition = models.PageDefinition.objects.create(title="Later page", position=20)
    first_definition = models.PageDefinition.objects.create(title="First page", position=10)
    empty_definition = models.PageDefinition.objects.create(title="Empty page", position=30)
    later = models.PageAnswer.objects.create(questionnaire_answer=root, page=later_definition)
    first = models.PageAnswer.objects.create(questionnaire_answer=root, page=first_definition)
    empty = models.PageAnswer.objects.create(questionnaire_answer=root, page=empty_definition)
    questions = []
    for page, label, position, answered in (
        (first, "Unanswered", 20, False),
        (first, "Answered first", 10, True),
        (first, "Answered tie", 10, True),
        (later, "Later answer", 10, True),
    ):
        definition = models.QuestionDefinition.objects.create(page=page.page, label=label, position=position)
        questions.append(
            models.QuestionAnswer.objects.create(
                page_answer=page, question=definition, is_answered=answered, answer="Yes" if answered else ""
            )
        )
    other = models.QuestionnaireAnswer.objects.create(title="Other owner's answers")
    other_page = models.PageAnswer.objects.create(questionnaire_answer=other, page=first_definition)
    models.QuestionAnswer.objects.create(page_answer=other_page, question=questions[0].question)
    return SimpleNamespace(root=root, first=first, later=later, empty=empty, questions=questions, other=other)


@contextmanager
def registered_targets(models):
    """Use the production checker and routing with isolated example registrations."""
    import project.urls  # noqa: F401 -- establish normal registrations before the snapshot

    with _REGISTRY_LOCK:
        snapshot = dict(_REGISTRY)
        for name in ("questionnaire_answer", "page_answer", "question_answer"):
            _REGISTRY.pop(name, None)
    vocabulary = dict(check_module._VOCAB_CACHE)
    try:
        owner = ViewSet(model=models.QuestionnaireAnswer, name="questionnaire_answer")
        page = ViewSet(
            model=models.PageAnswer,
            name="page_answer",
            parent=ParentViewSet(name=owner.name, attribute="questionnaire_answer"),
        )
        question = ViewSet(
            model=models.QuestionAnswer,
            name="question_answer",
            parent=ParentViewSet(name=page.name, attribute="page_answer"),
        )
        for viewset in (owner, page, question):
            type(f"{viewset.name}Detail", (DetailViewPermissionRequired,), {"cv_viewset": viewset})
            type(f"{viewset.name}Update", (UpdateViewPermissionRequired,), {"cv_viewset": viewset})
        urls = SimpleNamespace(urlpatterns=[pattern for vs in (owner, page, question) for pattern in vs.urlpatterns])
        # Django's resolver cache requires a hashable URLconf.
        from types import ModuleType

        module = ModuleType("navigation_demo_test_urls")
        module.urlpatterns = urls.urlpatterns
        with override_settings(ROOT_URLCONF=module):
            clear_url_caches()
            yield SimpleNamespace(owner=owner, page=page, question=question)
    finally:
        with _REGISTRY_LOCK:
            _REGISTRY.clear()
            _REGISTRY.update(snapshot)
        check_module._VOCAB_CACHE.clear()
        check_module._VOCAB_CACHE.update(vocabulary)
        ContentType.objects.clear_cache()
        clear_url_caches()


def actor_for(models, actions=("view", "change")):
    actor = get_user_model().objects.create_user(username="navigation-actor")
    for model in (models.QuestionnaireAnswer, models.PageAnswer, models.QuestionAnswer):
        grant_model_perms(actor, model, actions=actions)
    return actor


def navigation_context(rf, actor, root):
    request = rf.get("/elsewhere/")
    request.user = actor
    return NavigationContext(request=request, root=root)


def test_provider_prepared_answers_resolve_real_destinations(rf):
    models, navigation = demo_modules()
    data = prepared_answers(models)
    context = navigation_context(rf, actor_for(models), data.root)
    with registered_targets(models) as targets:
        result = navigation.questionnaire_navigation.resolve(context, name="questionnaire")
        root = result.nodes[0]
        assert root.id == f"questionnaire-answer:{data.root.pk}"
        assert root.label == data.root.title
        assert root.url == reverse(targets.owner.get_router_name("detail"), kwargs={"pk": data.root.pk})
        assert root.metadata == {"page_count": 3, "answered": 3, "total": 4, "completed": False}
        assert [page.label for page in root.children] == ["First page", "Later page", "Empty page"]
        assert [page.metadata for page in root.children] == [
            {"answered": 2, "total": 3, "completed": False},
            {"answered": 1, "total": 1, "completed": True},
            {"answered": 0, "total": 0, "completed": False},
        ]
        for node, page in zip(root.children, (data.first, data.later, data.empty), strict=True):
            assert node.url == reverse(
                targets.page.get_router_name("detail"), kwargs={"questionnaire_answer_pk": data.root.pk, "pk": page.pk}
            )
        first_questions = root.children[0].children
        assert [node.label for node in first_questions] == ["Answered first", "Answered tie", "Unanswered"]
        for node, answer in zip(
            first_questions, (data.questions[1], data.questions[2], data.questions[0]), strict=True
        ):
            assert node.id == f"question-answer:{answer.pk}"
            assert node.metadata == {"completed": answer.is_answered}
            assert node.url == reverse(
                targets.question.get_router_name("detail" if answer.is_answered else "update"),
                kwargs={"questionnaire_answer_pk": data.root.pk, "page_answer_pk": data.first.pk, "pk": answer.pk},
            )
        assert result.template == "crud_views_experimental/navigation/tree.html"
        assert result.node_content_template == "navigation_demo/node_content.html"
        assert navigation.questionnaire_navigation.viewset == "questionnaire_answer"


@pytest.mark.parametrize("page_count", [0, 1, 7])
def test_provider_batches_data_and_reuses_loaded_root(rf, page_count):
    models, navigation = demo_modules()
    root = models.QuestionnaireAnswer.objects.create(title="Batch root")
    for number in range(page_count):
        definition = models.PageDefinition.objects.create(title=f"Page {number}", position=number)
        page = models.PageAnswer.objects.create(questionnaire_answer=root, page=definition)
        for position in range(4):
            question = models.QuestionDefinition.objects.create(
                page=definition, label=f"Q {position}", position=position
            )
            models.QuestionAnswer.objects.create(page_answer=page, question=question)
    context = navigation_context(rf, None, root)
    with CaptureQueriesContext(connection) as queries:
        nodes = navigation.build_questionnaire_tree(context)
    assert len(queries) == (2 if page_count else 1)
    assert all(query["sql"].lstrip().upper().startswith("SELECT") for query in queries)
    assert nodes[0].obj is root
    assert len(nodes[0].children) == page_count
    assert nodes[0].node_attrs == {"page_count": page_count, "answered": 0, "total": page_count * 4, "completed": False}
    for page in nodes[0].children:
        assert page.known_ancestors == (root,)
        for question in page.children:
            assert question.known_ancestors[0] is page.obj
            assert question.known_ancestors[1] is root


def test_metadata_hook_overrides_default_without_queries(rf):
    models, navigation = demo_modules()
    data = prepared_answers(models)
    context = navigation_context(rf, None, data.root)
    nodes = navigation.build_questionnaire_tree(context)
    completed = nodes[0].children[0].children[0]
    assert completed.node_attrs == {"completed": False}
    with CaptureQueriesContext(connection) as queries:
        metadata = navigation.question_metadata(context, completed)
    assert metadata == {"completed": True}
    assert len(queries) == 0


def test_provider_denied_question_does_not_recalculate_source_totals(rf):
    models, navigation = demo_modules()
    data = prepared_answers(models)
    context = navigation_context(rf, actor_for(models, actions=("view",)), data.root)
    with registered_targets(models):
        result = navigation.questionnaire_navigation.resolve(context)
    root = result.nodes[0]
    assert root.metadata == {"page_count": 3, "answered": 3, "total": 4, "completed": False}
    assert root.children[0].metadata == {"answered": 2, "total": 3, "completed": False}
    assert [node.label for node in root.children[0].children] == ["Answered first", "Answered tie"]
    assert all(node.id != f"question-answer:{data.questions[0].pk}" for node in root.children[0].children)


def seed_function():
    try:
        module = importlib.import_module("navigation_demo.seed")
    except ModuleNotFoundError as exc:
        if exc.name != "navigation_demo.seed":
            raise
        module = None
    assert module is not None, "The reproducible prepared-answer seed must exist"
    return module.seed


def answer_models(models):
    return (models.QuestionnaireAnswer, models.PageAnswer, models.QuestionAnswer)


def all_demo_models(models):
    return (models.PageDefinition, models.QuestionDefinition, *answer_models(models))


def test_seed_idempotent_relationships_and_scalar_edits():
    seed = seed_function()
    models, _ = demo_modules()
    seed()
    roots = models.QuestionnaireAnswer.objects.order_by("pk")
    assert roots.count() == 3
    prepared, other, empty = roots
    assert prepared.page_answers.count() == 2
    assert other.page_answers.count() == 1
    assert empty.page_answers.count() == 0
    answers = models.QuestionAnswer.objects.filter(page_answer__questionnaire_answer=prepared)
    assert answers.count() == 4
    assert set(answers.values_list("is_answered", flat=True)) == {False, True}
    assert all(answer.question.page_id == answer.page_answer.page_id for answer in models.QuestionAnswer.objects.all())
    # Re-seeding is safe after an ordinary user edits a title or response.
    prepared.title = "Edited title"
    prepared.save(update_fields=["title"])
    answer = answers.filter(is_answered=False).first()
    answer.answer = "My own response"
    answer.is_answered = True
    answer.save(update_fields=["answer", "is_answered"])
    before = {model._meta.label: list(model.objects.order_by("pk").values()) for model in all_demo_models(models)}
    seed()
    after = {model._meta.label: list(model.objects.order_by("pk").values()) for model in all_demo_models(models)}
    assert after == before


def test_seed_grants_only_explicit_answer_permissions():
    models, _ = demo_modules()
    seed_function()()
    for username, actions in (("alice", ("view", "change")), ("bob", ("view",)), ("charlie", ()), ("developer", ())):
        user = get_user_model().objects.get(username=username)
        expected = {
            f"navigation_demo.{action}_{model._meta.model_name}"
            for action in actions
            for model in answer_models(models)
        }
        assert {
            permission for permission in user.get_all_permissions() if permission.startswith("navigation_demo.")
        } == expected
        assert not user.is_staff and not user.is_superuser
    seed_function()()
    bob = get_user_model().objects.get(username="bob")
    assert not bob.has_perm("navigation_demo.change_questionanswer")


def test_migration_is_applied_and_matches_all_model_tables():
    from django.db.migrations.loader import MigrationLoader
    from django.db.migrations.recorder import MigrationRecorder

    models, _ = demo_modules()
    key = ("navigation_demo", "0001_initial")
    assert key in MigrationLoader(connection).disk_migrations
    assert key in MigrationRecorder(connection).applied_migrations()
    tables = connection.introspection.table_names()
    for model in all_demo_models(models):
        assert model._meta.db_table in tables
    data = prepared_answers(models)
    assert models.QuestionAnswer.objects.filter(page_answer__questionnaire_answer=data.root).count() == 4


def test_migration_answer_uniqueness_and_cascade():
    from django.db import IntegrityError, transaction

    models, _ = demo_modules()
    data = prepared_answers(models)
    with pytest.raises(IntegrityError), transaction.atomic():
        models.PageAnswer.objects.create(questionnaire_answer=data.root, page=data.first.page)
    with pytest.raises(IntegrityError), transaction.atomic():
        models.QuestionAnswer.objects.create(page_answer=data.first, question=data.questions[0].question)
    data.root.delete()
    assert models.PageAnswer.objects.count() == 1
    assert models.QuestionAnswer.objects.count() == 1
    assert models.PageDefinition.objects.count() == 3
    assert models.QuestionDefinition.objects.count() == 4


def sql_category(sql):
    """Attribute the outer SELECT, separately from joined definitions and auth work."""
    outer = re.search(r'\bfrom "([^"]+)"', sql.lower())
    table = outer.group(1) if outer else None
    if table and table.startswith("navigation_demo_"):
        return "answer_data"
    return {
        "auth_permission": "permission",
        "django_content_type": "content_type",
        "auth_user": "actor",
        "auth_group": "group",
    }.get(table, "other")


@pytest.mark.parametrize("warm", [False, True], ids=["cold", "warm"])
@pytest.mark.parametrize("page_count, questions_per_page", [(0, 0), (1, 0), (1, 1), (3, 8), (12, 12)])
def test_cost_provider_checker_and_hook_boundaries(rf, monkeypatch, request, warm, page_count, questions_per_page):
    models, navigation = demo_modules()
    owner = models.QuestionnaireAnswer.objects.create(title="Measured owner")
    for number in range(page_count):
        # Duplicate positions also prove the PK tie-break remains deterministic.
        definition = models.PageDefinition.objects.create(title=f"Page {number}", position=number // 2)
        page = models.PageAnswer.objects.create(questionnaire_answer=owner, page=definition)
        for position in range(questions_per_page):
            question = models.QuestionDefinition.objects.create(
                page=definition, label=f"Question {position}", position=position // 2
            )
            models.QuestionAnswer.objects.create(page_answer=page, question=question, is_answered=position % 2 == 0)
    actor = actor_for(models)
    # The application's already-loaded owner is an explicit boundary: one lookup
    # here, never charged to the provider or hidden inside URL reversal.
    with CaptureQueriesContext(connection) as root_queries:
        root = models.QuestionnaireAnswer.objects.get(pk=owner.pk)
    assert len(root_queries) == 1
    context = navigation_context(rf, actor, root)
    provider_queries, hook_queries, supplied_nodes = [], [], []
    original_hook = navigation.question_metadata

    def measured_hook(context, node):
        with CaptureQueriesContext(connection) as queries:
            result = original_hook(context, node)
        hook_queries.append(list(queries))
        return result

    def measured_provider(context):
        with CaptureQueriesContext(connection) as queries:
            nodes = navigation.build_questionnaire_tree(context)
        provider_queries.extend(queries)
        supplied_nodes.extend(nodes)
        return nodes

    with registered_targets(models):
        check_module._VOCAB_CACHE.clear()
        ContentType.objects.clear_cache()
        if warm:
            navigation.questionnaire_navigation.resolve(context)
        monkeypatch.setattr(navigation, "question_metadata", measured_hook)
        checker = Mock(wraps=link_access.check_link_access)
        monkeypatch.setattr(link_access, "check_link_access", checker)
        declaration = replace(navigation.questionnaire_navigation, items=measured_provider)
        with CaptureQueriesContext(connection) as resolution_queries:
            result = declaration.resolve(context)
        with CaptureQueriesContext(connection) as export_queries:
            first_export = result.to_data()
            assert result.to_data() == first_export

    data_queries = [query for query in resolution_queries if sql_category(query["sql"]) == "answer_data"]
    categories = dict(Counter(sql_category(query["sql"]) for query in resolution_queries))
    assert len(provider_queries) == (2 if page_count else 1)
    assert data_queries == provider_queries  # No additional relationship read in checking/reversal.
    assert all(query["sql"].lstrip().upper().startswith("SELECT") for query in provider_queries)
    assert all(
        "COUNT(" not in query["sql"].upper() and "LIMIT 1" not in query["sql"].upper() for query in provider_queries
    )
    assert len(hook_queries) == page_count * questions_per_page
    assert all(queries == [] for queries in hook_queries)
    assert len(export_queries) == 0
    assert categories.get("other", 0) == 0, list(resolution_queries)
    if warm:
        assert len(resolution_queries) == len(provider_queries)
    else:
        assert categories.get("permission", 0) > 0
    source_root = supplied_nodes[0]
    assert source_root.obj is root
    source_nodes = [source_root]
    for page in source_root.children:
        source_nodes.append(page)
        source_nodes.extend(page.children)
    assert checker.call_count == len(source_nodes) == 1 + page_count + page_count * questions_per_page
    for call, node in zip(checker.call_args_list, source_nodes, strict=True):
        assert call.kwargs["obj"] is node.obj
        assert len(call.kwargs["known_ancestors"]) == len(node.known_ancestors)
        assert all(
            actual is expected
            for actual, expected in zip(call.kwargs["known_ancestors"], node.known_ancestors, strict=True)
        )
    assert [page.label for page in result.nodes[0].children] == [f"Page {number}" for number in range(page_count)]
    for page in result.nodes[0].children:
        assert [node.label for node in page.children] == [
            f"Question {position}" for position in range(questions_per_page)
        ]
    request.node.user_properties.append(
        (
            "query_costs",
            json.dumps(
                {
                    "pages": page_count,
                    "questions_per_page": questions_per_page,
                    "warm": warm,
                    "prior_owner_lookup": len(root_queries),
                    "provider": len(provider_queries),
                    "hook": sum(map(len, hook_queries)),
                    "resolver_relationship_reads": len(data_queries) - len(provider_queries),
                    "export": len(export_queries),
                    "resolution_categories": categories,
                    "resolution_total": len(resolution_queries),
                },
                sort_keys=True,
            ),
        )
    )


def test_provider_fresh_completion_changes_destination_and_preserves_id(rf):
    models, navigation = demo_modules()
    data = prepared_answers(models)
    context = navigation_context(rf, actor_for(models), data.root)
    answer = data.questions[0]
    with registered_targets(models) as targets:
        original = navigation.questionnaire_navigation.resolve(context)
        original_question = original.nodes[0].children[0].children[2]
        assert original_question.url.endswith("/update/")
        models.QuestionAnswer.objects.filter(pk=answer.pk).update(is_answered=True, answer="A new answer")
        with CaptureQueriesContext(connection) as queries:
            fresh = navigation.questionnaire_navigation.resolve(context)
        fresh_question = fresh.nodes[0].children[0].children[2]
        assert fresh_question.url == reverse(
            targets.question.get_router_name("detail"),
            kwargs={"questionnaire_answer_pk": data.root.pk, "page_answer_pk": data.first.pk, "pk": answer.pk},
        )
    assert len(queries) == 2
    assert fresh_question.id == original_question.id == f"question-answer:{answer.pk}"
    assert fresh_question.metadata == {"completed": True}
    assert fresh.nodes[0].metadata == {"page_count": 3, "answered": 4, "total": 4, "completed": True}
    assert original.nodes[0].metadata == {"page_count": 3, "answered": 3, "total": 4, "completed": False}
    assert original_question.metadata == {"completed": False}
    assert original_question.url.endswith("/update/")
