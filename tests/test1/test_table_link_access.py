"""Built-in table links follow the target action even without an actions column."""

from urllib.parse import urlsplit

import pytest
from django.template import RequestContext, Template
from django.test import RequestFactory
from django.urls import resolve, reverse
from lxml import html

from crud_views.lib.table import LinkDetailColumn, TableWithViewContext, UUIDLinkDetailColumn
from crud_views.lib.view.visibility import cv_resolve_action
from tests.test1.app.models import Author
from tests.test1.app.views import AuthorListView, PublisherListView

pytestmark = pytest.mark.django_db


def _list_host(cls, actor):
    request = RequestFactory().get(reverse(cls.cv_viewset.get_router_name("list")))
    request.user = actor
    request.resolver_match = resolve(request.path)
    host = cls()
    host.setup(request)
    host.cv_list_actions = []
    return host


def _render_cells(table, **page_context):
    context = RequestContext(table.view.request, {"table": table, "view": table.view, **page_context})
    rendered = Template("{% load django_tables2 %}{% render_table table %}").render(context)
    return [row.xpath("./td") for row in html.fromstring(rendered).xpath("//tbody/tr")]


@pytest.fixture(params=["publisher", "author"])
def detail(request, user_a):
    if request.param == "publisher":
        rows = [request.getfixturevalue("publisher_penguin"), request.getfixturevalue("publisher_harpercollins")]
        return _list_host(PublisherListView, user_a), LinkDetailColumn, rows
    rows = [request.getfixturevalue("author_douglas_adams"), request.getfixturevalue("author_terry_pratchett")]
    return _list_host(AuthorListView, user_a), UUIDLinkDetailColumn, rows


def _assert_detail_cell(cell, row, url):
    assert cell.text_content().strip() == str(row.pk).split("-")[0]
    if isinstance(row, Author):
        assert cell.xpath(".//span/@title") == [str(row.pk)]
    if url is None:
        assert not cell.xpath(".//a")
    else:
        assert cell.xpath(".//a/@href") == [url]


@pytest.mark.parametrize("mode", ["hide", "disable"])
@pytest.mark.parametrize("reason", ["permission", "state"])
def test_detail_denial(detail, mode, reason, monkeypatch):
    host, column, rows = detail
    allowed, denied = rows
    actor = host.request.user
    target = host.cv_viewset.get_view_class("detail")
    calls = []

    def check(stage, user, obj):
        assert user is actor
        assert obj is allowed or obj is denied
        calls.append((stage, obj))
        return obj is allowed or stage != reason

    monkeypatch.setattr(target, "cv_has_access", lambda user, obj: check("permission", user, obj))
    monkeypatch.setattr(target, "cv_action_enabled", lambda user, obj: check("state", user, obj))
    monkeypatch.setattr(target, "cv_inaccessible_actions", mode)
    table = TableWithViewContext(rows, view=host, extra_columns=[("id", column())])
    cells = _render_cells(table)
    assert len(cells) == 2
    assert not cells[1][0].xpath(".//a")
    expected = [("permission", allowed), ("state", allowed), ("permission", denied)]
    if reason == "state":
        expected.append(("state", denied))
    assert calls == expected

    assert host.cv_get_context_button("detail") is None
    for row, (cell,) in zip(rows, cells, strict=True):
        action = cv_resolve_action(host.cv_get_context("detail", obj=row, user=actor, location="list"))
        usable = action is not None and not action["cv_disabled"]
        assert usable == (row is allowed)
        url = host.cv_get_url("detail", obj=row) if usable else None
        _assert_detail_cell(cell, row, url)
        if usable:
            assert urlsplit(action["cv_url"]).path == urlsplit(url).path
        elif mode == "disable":
            assert action["cv_disabled_reason"] == reason
            assert action["cv_url"] is None
        else:
            assert action is None
