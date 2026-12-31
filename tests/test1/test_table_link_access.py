"""Built-in table links follow the target action even without an actions column."""

from collections import Counter
from inspect import Parameter, signature
from types import SimpleNamespace
from unittest.mock import Mock
from urllib.parse import urlsplit

import django
import django_tables2 as tables
import guardian
import pytest
from django.contrib.auth.models import AnonymousUser
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ImproperlyConfigured
from django.db import connection
from django.template import Context, RequestContext, Template
from django.test import RequestFactory
from django.test.utils import CaptureQueriesContext
from django.urls import NoReverseMatch, resolve, reverse
from django.utils import translation
from lxml import html

from crud_views.lib.exceptions import ViewSetKeyFoundError, ViewSetNotFoundError
from crud_views.lib.link_access import LinkAccess, check_link_access
from crud_views.lib.table import (
    LinkChildColumn,
    LinkDetailColumn,
    LinkDetailColumnMixin,
    TableWithViewContext,
    UUIDLinkDetailColumn,
    columns,
)
from crud_views.lib.view import CardAction, ChildContextButton, visibility
from crud_views.lib.view.visibility import cv_resolve_action
from crud_views.lib.viewset import AncestorPermissions, AncestorPolicy
from crud_views.templatetags.crud_views import cv_context_has_permission
from crud_views_guardian.lib.views import GuardianCardListViewPermissionRequired
from tests.lib.helper.guardian import user_guardian_object_perm
from tests.test1 import test_ancestor_helpers as ancestor_helpers
from tests.test1 import test_guardian_child_link_visibility as child_links
from tests.test1.app.models import Author, Book, Publisher
from tests.test1.app.views import AuthorListView, PublisherBcNodetailListView, PublisherListView
from tests.test1.test_ancestor_authorization import _user
from tests.test1.test_guardian_checker_costs import list_sql_category
from tests.test1.test_link_access import _page_view

pytestmark = pytest.mark.django_db
links = child_links.links
plain_links = child_links.plain_links
helpers = ancestor_helpers.helpers
data = ancestor_helpers.data
lookups = ancestor_helpers.lookups
provider_calls = ancestor_helpers.provider_calls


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


def _assert_link(cell, url):
    if url is None:
        assert not cell.xpath(".//a")
    else:
        assert cell.xpath(".//a/@href") == [url]


def _assert_detail_cell(cell, row, url):
    assert cell.text_content().strip() == str(row.pk).split("-")[0]
    _assert_link(cell, url)
    if isinstance(row, Author):
        assert cell.xpath(".//span/@title") == [str(row.pk)]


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


@pytest.mark.parametrize("mode", ["hide", "disable"])
@pytest.mark.parametrize("hook", ["cv_has_access", "cv_action_enabled"])
def test_uuid_override_after_denial(author_douglas_adams, user_a, settings, tmp_path, monkeypatch, mode, hook):
    (tmp_path / "identifier.html").write_text(
        '<span title="{{ value }}">'
        "{{ column.current_value|default:table.columns.id.current_value|default:uuid_short }}</span>"
    )
    settings.TEMPLATES = [{**settings.TEMPLATES[0], "DIRS": [tmp_path]}]
    host = _list_host(AuthorListView, user_a)
    target = host.cv_viewset.get_view_class("detail")
    monkeypatch.setattr(target, "cv_inaccessible_actions", mode)
    monkeypatch.setattr(target, "cv_has_access", lambda user, obj: True)
    monkeypatch.setattr(target, "cv_action_enabled", lambda user, obj: True)
    row = author_douglas_adams
    table = TableWithViewContext([row], view=host, extra_columns=[("id", UUIDLinkDetailColumn("identifier.html"))])
    _assert_detail_cell(_render_cells(table)[0][0], row, host.cv_get_url("detail", obj=row))

    monkeypatch.setattr(target, hook, lambda user, obj: False)
    _assert_detail_cell(_render_cells(table)[0][0], row, None)


def test_detail_denial_integer_formatting(settings, user_a, monkeypatch):
    settings.USE_THOUSAND_SEPARATOR = True
    host = _list_host(PublisherListView, user_a)
    monkeypatch.setattr(host.cv_viewset.get_view_class("detail"), "cv_has_access", lambda user, obj: False)
    row = Publisher(pk=13000)
    fields = [("id", LinkDetailColumn()), ("exact", LinkDetailColumn(accessor="id", localize=False))]
    with translation.override("en"):
        ((localized, exact),) = _render_cells(TableWithViewContext([row], view=host, extra_columns=fields))
    _assert_link(localized, None)
    assert localized.text_content().strip() == "13,000"
    _assert_detail_cell(exact, row, None)


def test_detail_compatibility_constructor():
    for column in (LinkDetailColumn, UUIDLinkDetailColumn):
        parameters = signature(column).parameters
        assert "check_access" in parameters
        assert parameters["check_access"].kind is Parameter.KEYWORD_ONLY
        assert parameters["check_access"].default is True
        assert column().check_access is True
        assert column(check_access=False).check_access is False


def _unexpected_call(*args, **kwargs):
    pytest.fail("This path should bypass the destination check")


@pytest.mark.parametrize("strict", [False, True])
@pytest.mark.parametrize("reason", ["permission", "state"])
def test_detail_compatibility(detail, strict, reason, settings, monkeypatch):
    settings.CRUD_VIEWS_STRICT = strict
    host, column, rows = detail
    allowed, denied = rows
    target = host.cv_viewset.get_view_class("detail")
    monkeypatch.setattr(target, "cv_has_access", lambda user, obj: obj is allowed or reason != "permission")
    monkeypatch.setattr(target, "cv_action_enabled", lambda user, obj: obj is allowed or reason != "state")

    class InheritedDetailColumn(LinkDetailColumnMixin, tables.Column):
        def __init__(self):
            tables.Column.__init__(self, accessor="pk")

    class TaggedDetailColumn(LinkDetailColumnMixin, tables.Column):
        def get_url(self, table, record, **kwargs):
            url = super().get_url(table, record, **kwargs)
            return None if url is None else url + "?source=table"

    class DetailTable(TableWithViewContext):
        checked = column(accessor="pk")
        opted_out = column(accessor="pk", check_access=False)
        inherited = InheritedDetailColumn()
        tagged = TaggedDetailColumn(accessor="pk")
        tagged_opt_out = TaggedDetailColumn(accessor="pk", check_access=False)

    forward = DetailTable(rows, view=host)
    backward = DetailTable(rows[::-1], view=host)
    for bound in forward.columns:
        other = backward.columns[bound.name]
        assert bound.column is not other.column
        for copy in (bound.column, other.column):
            assert copy.link.url.__self__ is copy
            assert getattr(copy, "check_access", None) is (bound.name not in {"opted_out", "tagged_opt_out"})

    for table, records in ((forward, rows), (backward, rows[::-1])):
        for row, cells in zip(records, _render_cells(table), strict=True):
            checked, opted_out, inherited, tagged, tagged_opt_out = cells
            url = host.cv_get_url("detail", obj=row)
            checked_url = url if row is allowed else None
            tagged_url = url + "?source=table"
            _assert_detail_cell(checked, row, checked_url)
            _assert_detail_cell(opted_out, row, url)
            for cell in (inherited, tagged, tagged_opt_out):
                assert cell.text_content().strip() == str(row.pk)
            _assert_link(inherited, checked_url)
            _assert_link(tagged, tagged_url if row is allowed else None)
            _assert_link(tagged_opt_out, tagged_url)

    tagged = forward.columns["tagged"].column
    assert tagged.get_url(forward, denied) is None
    assert tagged.get_url(forward, allowed) == host.cv_get_url("detail", obj=allowed) + "?source=table"
    unchecked = forward.columns["tagged_opt_out"].column
    assert unchecked.get_url(forward, denied) == host.cv_get_url("detail", obj=denied) + "?source=table"

    monkeypatch.setattr(host, "cv_get_url", _unexpected_call)
    monkeypatch.setattr(target, "cv_has_access", _unexpected_call)
    monkeypatch.setattr(target, "cv_action_enabled", _unexpected_call)
    assert _render_cells(DetailTable([], view=host)) == []


def test_detail_compatibility_bypass(detail, monkeypatch, django_assert_num_queries, settings, tmp_path):
    host, column, rows = detail
    target = host.cv_viewset.get_view_class("detail")
    monkeypatch.setattr(target, "cv_has_access", _unexpected_call)
    monkeypatch.setattr(target, "cv_action_enabled", _unexpected_call)
    if column is LinkDetailColumn:
        unchecked = column("Identifier", "pk", check_access=False)
        assert unchecked.verbose_name == "Identifier"
    else:
        (tmp_path / "identifier.html").write_text("<b>{{ uuid_short }}</b>")
        settings.TEMPLATES = [{**settings.TEMPLATES[0], "DIRS": [tmp_path]}]
        unchecked = column("identifier.html", accessor="pk", check_access=False)
    independent = column(accessor="pk", linkify=lambda record: f"/project/{record.pk}/")
    table = TableWithViewContext(rows, view=host, extra_columns=[("legacy", unchecked), ("project", independent)])
    with django_assert_num_queries(0):
        cells = _render_cells(table)
    for row, (legacy, project) in zip(rows, cells, strict=True):
        _assert_link(legacy, host.cv_get_url("detail", obj=row))
        assert legacy.text_content().strip() == str(row.pk).split("-")[0]
        if column is UUIDLinkDetailColumn:
            assert legacy.xpath(".//b/text()") == [str(row.pk).split("-")[0]]
        _assert_detail_cell(project, row, f"/project/{row.pk}/")


@pytest.mark.parametrize("check_access", [True, False])
def test_detail_compatibility_uuid_renderer(author_douglas_adams, user_a, monkeypatch, check_access):
    class ProjectUUIDColumn(columns.UUIDColumn):
        def render(self, **kwargs):
            return super().render(**kwargs)

    class ProjectLink(UUIDLinkDetailColumn, ProjectUUIDColumn):
        pass

    host = _list_host(AuthorListView, user_a)
    monkeypatch.setattr(host.cv_viewset.get_view_class("detail"), "cv_has_access", lambda user, obj: False)
    row = author_douglas_adams
    table = TableWithViewContext([row], view=host, extra_columns=[("id", ProjectLink(check_access=check_access))])
    _assert_detail_cell(_render_cells(table)[0][0], row, None if check_access else host.cv_get_url("detail", obj=row))


def test_detail_compatibility_requestless(detail, monkeypatch):
    bound, column, rows = detail
    host = type(bound)()
    host.kwargs = {}
    row = rows[0]
    target = host.cv_viewset.get_view_class("detail")
    monkeypatch.setattr(target, "cv_has_access", _unexpected_call)
    monkeypatch.setattr(target, "cv_action_enabled", _unexpected_call)
    table = TableWithViewContext(rows, view=host)
    url = host.cv_get_url("detail", obj=row)
    monkeypatch.setattr(host, "cv_get_url", Mock(wraps=host.cv_get_url))
    with pytest.raises(AttributeError, match="request"):
        column().get_url(table, row)
    host.cv_get_url.assert_called_once_with("detail", obj=row)
    assert column(check_access=False).get_url(table, row) == url


@pytest.mark.parametrize("strict", [False, True])
@pytest.mark.parametrize("check_access", [False, True])
def test_detail_compatibility_errors(strict, check_access, settings, monkeypatch, publisher_penguin, caplog):
    settings.CRUD_VIEWS_STRICT = strict
    missing = _list_host(PublisherBcNodetailListView, AnonymousUser())
    columns = [("id", LinkDetailColumn(check_access=check_access))]
    table = TableWithViewContext([publisher_penguin], view=missing, extra_columns=columns)
    if strict:
        with pytest.raises(ViewSetKeyFoundError):
            _render_cells(table)
    else:
        ((cell,),) = _render_cells(table)
        _assert_detail_cell(cell, publisher_penguin, None)
        assert "ignoring exception" in caplog.text

    host = _list_host(PublisherListView, AnonymousUser())
    target = host.cv_viewset.get_view_class("detail")
    permission = Mock(return_value=False)
    monkeypatch.setattr(target, "cv_has_access", permission)
    invalid = TableWithViewContext([Publisher(pk="bad")], view=host, extra_columns=columns)
    with pytest.raises(NoReverseMatch):
        _render_cells(invalid)
    permission.assert_not_called()


@pytest.mark.parametrize("strict", [False, True])
@pytest.mark.parametrize("hook", ["cv_has_access", "cv_action_enabled"])
@pytest.mark.parametrize("error", [ViewSetKeyFoundError, RuntimeError])
def test_detail_compatibility_hook_errors(strict, hook, error, settings, monkeypatch, publisher_penguin):
    settings.CRUD_VIEWS_STRICT = strict
    host = _list_host(PublisherListView, AnonymousUser())
    target = host.cv_viewset.get_view_class("detail")
    monkeypatch.setattr(target, "cv_has_access", lambda user, obj: True)
    monkeypatch.setattr(target, hook, Mock(side_effect=error("hook failed")))
    table = TableWithViewContext([publisher_penguin], view=host, extra_columns=[("id", LinkDetailColumn())])
    with pytest.raises(error, match="hook failed"):
        _render_cells(table)

    monkeypatch.setattr(target, "cv_has_access", _unexpected_call)
    monkeypatch.setattr(target, "cv_action_enabled", _unexpected_call)
    unchecked = LinkDetailColumn(check_access=False)
    ((cell,),) = _render_cells(TableWithViewContext([publisher_penguin], view=host, extra_columns=[("id", unchecked)]))
    _assert_detail_cell(cell, publisher_penguin, host.cv_get_url("detail", obj=publisher_penguin))


def _child_table(host, rows, name, key="list", **kwargs):
    child = LinkChildColumn(name, key, **kwargs)
    return TableWithViewContext(rows, view=host, extra_columns=[("children", child)])


def test_child_parity_denial_publisher_only(plain_links, user_publisher_view, publisher_penguin, monkeypatch):
    host = _list_host(PublisherListView, user_publisher_view)
    monkeypatch.setattr(plain_links.list, "cv_inaccessible_actions", "hide")
    ((cell,),) = _render_cells(_child_table(host, [publisher_penguin], plain_links.child.name))
    for renderer in ("context", "card"):
        assert child_links.rendered_data(plain_links, renderer, user_publisher_view, publisher_penguin) is None
    assert cell.xpath(".//a/@href") == []
    assert not len(cell) and not cell.text_content().strip()


def _assert_action(action, url, mode, reason):
    if reason is None:
        assert action["cv_url"] == url
        assert not action["cv_disabled"]
    elif mode == "disable":
        assert action["cv_disabled"]
        assert action["cv_disabled_reason"] == reason
        assert action["cv_url"] is None
    else:
        assert action is None


def _assert_child_cell(cell, label, url, mode, reason):
    _assert_link(cell, url if reason is None else None)
    if reason is None:
        assert cell.text_content().strip() == label
        assert not cell.xpath(".//*[@data-cv-disabled]")
    elif mode == "disable":
        (span,) = cell
        assert span.tag == "span" and not len(span)
        assert span.get("data-cv-disabled") == reason
        assert cell.text_content().strip() == label
    else:
        assert not len(cell) and not cell.text_content().strip()


@pytest.fixture
def publishers(publisher_penguin, publisher_harpercollins):
    return [publisher_penguin, publisher_harpercollins]


def test_parent_link_permission_rows(plain_links, user_publisher_view, publishers, client, monkeypatch):
    actor = user_publisher_view
    target = plain_links.list
    editor, guest = publishers
    host = _list_host(PublisherListView, actor)
    assert check_link_access(target, actor, known_ancestors=[editor]) is LinkAccess.DENIED_PERMISSION
    permission = Mock(side_effect=lambda user, parent: parent.pk == editor.pk)
    state = Mock(return_value=True)
    monkeypatch.setattr(target, "cv_inaccessible_actions", "disable")
    monkeypatch.setattr(target, "cv_has_access", _unexpected_call)
    monkeypatch.setattr(target, "cv_has_access_for_parent", permission)
    monkeypatch.setattr(target, "cv_action_enabled", state)

    def assert_calls(parents, enabled):
        for hook, expected in ((permission, parents), (state, enabled)):
            for call, parent in zip(hook.call_args_list, expected, strict=True):
                assert call.args[0] is actor
                assert call.args[1] is parent
            hook.reset_mock()

    assert check_link_access(target, actor, known_ancestors=[editor]) is LinkAccess.ALLOWED
    assert check_link_access(target, actor, known_ancestors=[guest]) is LinkAccess.DENIED_PERMISSION
    assert_calls(publishers, [editor])

    cells = _render_cells(_child_table(host, publishers, plain_links.child.name))
    assert_calls(publishers, [editor])
    card = Template("{% load crud_views %}{% cv_render_card_action data %}")
    for row, (cell,) in zip(publishers, cells, strict=True):
        url = child_links.child_url(plain_links, "list", row)
        reason = None if row is editor else "permission"
        _assert_child_cell(cell, "Books", url, "disable", reason)
        for renderer in ("context", "card"):
            action = child_links.rendered_data(plain_links, renderer, actor, row)
            _assert_action(action, url, "disable", reason)
            assert_calls([row], [row] if row is editor else [])
            if renderer == "card":
                document = html.fragment_fromstring(card.render(Context({"data": action})), create_parent="div")
                _assert_link(document, url if row is editor else None)
                if row is guest:
                    assert document.xpath(".//button[@disabled and @data-cv-disabled='permission' and not(@href)]")

        page = _page_view(target, actor, row)
        parent = page._cv_ancestor_state.parent
        assert parent.pk == row.pk
        assert cv_context_has_permission(page, "list") is (row is editor)
        assert_calls([parent], [])

    unchecked = _render_cells(_child_table(host, publishers, plain_links.child.name, check_access=False))
    for row, (cell,) in zip(publishers, unchecked, strict=True):
        _assert_link(cell, child_links.child_url(plain_links, "list", row))
    assert_calls([], [])

    client.force_login(actor)
    assert client.get(child_links.child_url(plain_links, "list", editor)).status_code == 403
    permission.assert_not_called()


@pytest.mark.parametrize("reason", ["permission", "state"])
@pytest.mark.parametrize("mode", ["hide", "disable"])
def test_child_parity_denial(links, publishers, user_a, reason, mode, monkeypatch):
    allowed, denied = publishers
    for row in publishers:
        user_guardian_object_perm(user_a, links.parent, "view", row)
        if row is allowed or reason == "state":
            user_guardian_object_perm(user_a, links.parent, "change", row)

    host = child_links.bound(links.card, user_a)
    target = links.target_card
    monkeypatch.setattr(links.card, "cv_inaccessible_actions", "hide" if mode == "disable" else "disable")
    monkeypatch.setattr(target, "cv_inaccessible_actions", mode)
    calls = []
    permission = target._cv_link_permission
    own = target.cv_has_access

    def parent_gate(user, obj, parent_obj, *, rendering_view):
        assert user is user_a and obj is None and rendering_view is None
        assert parent_obj is allowed or parent_obj is denied
        calls.append(("parent", parent_obj))
        return permission(user, obj, parent_obj, rendering_view=rendering_view)

    def own_gate(user, obj):
        assert user is user_a and obj is None
        calls.append(("own", obj))
        return own(user, obj)

    def enabled(user, obj):
        assert user is user_a and (obj is allowed or obj is denied)
        calls.append(("state", obj))
        return obj is allowed

    monkeypatch.setattr(target, "_cv_link_permission", parent_gate)
    monkeypatch.setattr(target, "cv_has_access", own_gate)
    monkeypatch.setattr(target, "cv_action_enabled", enabled)
    columns = [("id", LinkDetailColumn()), ("books", LinkChildColumn(links.child.name, "card"))]
    cells = _render_cells(TableWithViewContext(publishers, view=host, extra_columns=columns))
    expected = [("parent", allowed), ("own", None), ("state", allowed), ("parent", denied)]
    if reason == "state":
        expected.extend([("own", None), ("state", denied)])
    assert calls == expected

    for row, (detail_cell, child_cell) in zip(publishers, cells, strict=True):
        refusal = None if row is allowed else reason
        url = child_links.child_url(links, "card", row)
        _assert_detail_cell(detail_cell, row, host.cv_get_url("detail", obj=row))
        _assert_child_cell(child_cell, "Books", url, mode, refusal)
        for renderer in ("context", "card"):
            action = child_links.rendered_data(links, renderer, user_a, row, key="card")
            _assert_action(action, url, mode, refusal)


@pytest.mark.parametrize("reason", ["permission", "state"])
@pytest.mark.parametrize(
    "mapping",
    [
        pytest.param({"permission": "hide", "state": "disable"}, id="permission-hide-state-disable"),
        pytest.param({"permission": "disable", "state": "hide"}, id="permission-disable-state-hide"),
    ],
)
def test_child_parity_denial_mapping(links, publishers, user_a, reason, mapping, monkeypatch):
    """#494: the mapping on the target decides by refusal reason; both hosts declare the opposite string."""
    effective = mapping[reason]
    opposite = "hide" if effective == "disable" else "disable"
    allowed, denied = publishers
    for row in publishers:
        user_guardian_object_perm(user_a, links.parent, "view", row)
        if row is allowed or reason == "state":
            user_guardian_object_perm(user_a, links.parent, "change", row)

    host = child_links.bound(links.card, user_a)
    target = links.target_card
    # the table and the card renderer bind links.card, the context renderer binds links.detail
    monkeypatch.setattr(links.card, "cv_inaccessible_actions", opposite)
    monkeypatch.setattr(links.detail, "cv_inaccessible_actions", opposite)
    monkeypatch.setattr(target, "cv_inaccessible_actions", mapping)
    calls = []
    permission = target._cv_link_permission
    own = target.cv_has_access

    def parent_gate(user, obj, parent_obj, *, rendering_view):
        assert user is user_a and obj is None and rendering_view is None
        assert parent_obj is allowed or parent_obj is denied
        calls.append(("parent", parent_obj))
        return permission(user, obj, parent_obj, rendering_view=rendering_view)

    def own_gate(user, obj):
        assert user is user_a and obj is None
        calls.append(("own", obj))
        return own(user, obj)

    def enabled(user, obj):
        assert user is user_a and (obj is allowed or obj is denied)
        calls.append(("state", obj))
        return obj is allowed

    monkeypatch.setattr(target, "_cv_link_permission", parent_gate)
    monkeypatch.setattr(target, "cv_has_access", own_gate)
    monkeypatch.setattr(target, "cv_action_enabled", enabled)
    columns = [("id", LinkDetailColumn()), ("books", LinkChildColumn(links.child.name, "card"))]
    cells = _render_cells(TableWithViewContext(publishers, view=host, extra_columns=columns))
    expected = [("parent", allowed), ("own", None), ("state", allowed), ("parent", denied)]
    if reason == "state":
        expected.extend([("own", None), ("state", denied)])
    assert calls == expected

    for row, (detail_cell, child_cell) in zip(publishers, cells, strict=True):
        refusal = None if row is allowed else reason
        url = child_links.child_url(links, "card", row)
        _assert_detail_cell(detail_cell, row, host.cv_get_url("detail", obj=row))
        _assert_child_cell(child_cell, "Books", url, effective, refusal)
        for renderer in ("context", "card"):
            action = child_links.rendered_data(links, renderer, user_a, row, key="card")
            _assert_action(action, url, effective, refusal)

    # the context and the card renderer ran after the assertion on the calls above
    if reason == "permission":
        assert not [obj for stage, obj in calls if stage == "state" and obj is denied]


_GREY_DETAIL = "not 'hide', 'disable' or a dict with the keys 'permission' and 'state'; got 'grey'"


def test_child_link_unreadable_value_raises_only_when_refused(links, publishers, user_a, monkeypatch):
    """#494 (D-15, D-26): the column reads the declared value of its target only for a refused row."""
    allowed = publishers[0]
    for row in publishers:
        user_guardian_object_perm(user_a, links.parent, "view", row)
    user_guardian_object_perm(user_a, links.parent, "change", allowed)

    host = child_links.bound(links.card, user_a)
    monkeypatch.setattr(links.target_card, "cv_inaccessible_actions", "grey")

    def table(rows):
        columns = [("id", LinkDetailColumn()), ("books", LinkChildColumn(links.child.name, "card"))]
        return TableWithViewContext(rows, view=host, extra_columns=columns)

    ((detail_cell, child_cell),) = _render_cells(table([allowed]))
    _assert_detail_cell(detail_cell, allowed, host.cv_get_url("detail", obj=allowed))
    _assert_child_cell(child_cell, "Books", child_links.child_url(links, "card", allowed), "hide", None)

    with pytest.raises(ImproperlyConfigured) as error:
        _render_cells(table(publishers))
    assert repr("grey") in str(error.value)
    assert str(error.value) == f"cv_inaccessible_actions of view {links.target_card.__qualname__}: {_GREY_DETAIL}"


def test_child_link_unreadable_value_hides_and_warns_without_strict_mode(
    links, publishers, user_a, settings, caplog, monkeypatch
):
    """#494: with CRUD_VIEWS_STRICT off the refused cell is empty, and every refused render logs the value."""
    allowed = publishers[0]
    for row in publishers:
        user_guardian_object_perm(user_a, links.parent, "view", row)
    user_guardian_object_perm(user_a, links.parent, "change", allowed)

    host = child_links.bound(links.card, user_a)
    monkeypatch.setattr(links.target_card, "cv_inaccessible_actions", "grey")
    settings.CRUD_VIEWS_STRICT = False

    def table(rows):
        columns = [("id", LinkDetailColumn()), ("books", LinkChildColumn(links.child.name, "card"))]
        return TableWithViewContext(rows, view=host, extra_columns=columns)

    message = f"cv_inaccessible_actions of view {links.target_card.__qualname__}: {_GREY_DETAIL}"
    for renders in (1, 2):
        (_, allowed_cell), (_, denied_cell) = _render_cells(table(publishers))
        _assert_child_cell(allowed_cell, "Books", child_links.child_url(links, "card", allowed), "hide", None)
        _assert_child_cell(denied_cell, "Books", None, "hide", "permission")
        records = [record for record in caplog.records if record.name == visibility.logger.name]
        # one refused row in each render, and nothing is remembered from the render before
        assert len(records) == renders
        for record in records:
            assert record.levelname == "WARNING"
            assert repr("grey") in record.getMessage()
            assert record.getMessage() == f"{message}; using mode 'hide'"


@pytest.mark.parametrize("reason", ["permission", "state"])
def test_child_link_getter_override_decides(plain_links, publishers, user_book_view, reason, monkeypatch):
    """#494: the column reads cv_get_inaccessible_actions() of its target, as the buttons do."""
    mapping = {"permission": "hide", "state": "disable"}
    allowed = publishers[0]
    host = _list_host(PublisherListView, user_book_view)
    target = plain_links.list
    # the attribute declares the opposite for both reasons: the override of the getter decides
    monkeypatch.setattr(target, "cv_inaccessible_actions", {"permission": "disable", "state": "hide"})
    monkeypatch.setattr(target, "cv_get_inaccessible_actions", classmethod(lambda cls: mapping))
    # the mode method is a query: no renderer calls it, so an override that answers the opposite changes nothing
    opposite = classmethod(lambda cls, asked: "hide" if mapping[asked] == "disable" else "disable")
    monkeypatch.setattr(target, "cv_get_inaccessible_action_mode", opposite)
    monkeypatch.setattr(
        target, "_cv_link_permission", lambda user, obj, parent, **kw: parent is allowed or reason == "state"
    )
    monkeypatch.setattr(target, "cv_action_enabled", lambda user, obj: obj is allowed)

    cells = _render_cells(_child_table(host, publishers, plain_links.child.name))
    for row, (cell,) in zip(publishers, cells, strict=True):
        url = child_links.child_url(plain_links, "list", row)
        refusal = None if row is allowed else reason
        _assert_child_cell(cell, "Books", url, mapping[reason], refusal)
        for renderer in ("context", "card"):
            action = child_links.rendered_data(plain_links, renderer, user_book_view, row)
            _assert_action(action, url, mapping[reason], refusal)


@pytest.fixture
def child_templates(settings):
    context = (
        "{{ view.cv_key }}|{{ parent_object.pk }}|{{ object }}|{{ row_counter }}|{{ record.pk }}|"
        "{{ sentinel }}|{{ viewset.name }}|{{ verbose_name_plural }}"
    )
    normal = (
        '<a href="{{ url }}" data-extra="{{ column.column.extra_context.url }}">{{ normal_call }}|' + context + "</a>"
    )
    disabled = (
        "{{ disabled_call }}|{{ cv_disabled_reason }}|"
        '{% if url == "" %}empty{% else %}{{ url|default:"missing" }}{% endif %}|'
        "{{ column.current_record.pk }}|{{ column.current_value }}|{{ column.column.extra_context.url }}|"
        "{{ table.columns.children.current_record.pk }}|{{ table.columns.children.current_value }}|" + context
    )
    templates = {"project.html": normal, "crud_views/columns/child_disabled.html": disabled}
    backend = settings.TEMPLATES[0]
    loaders = [
        ("django.template.loaders.locmem.Loader", templates),
        "django.template.loaders.app_directories.Loader",
    ]
    settings.TEMPLATES = [{**backend, "APP_DIRS": False, "OPTIONS": {**backend.get("OPTIONS", {}), "loaders": loaders}}]
    return {"template_code": normal, "template_name": "project.html"}


@pytest.mark.parametrize("option", ["template_code", "template_name"])
@pytest.mark.parametrize("reason", ["permission", "state"])
@pytest.mark.parametrize("mode", ["hide", "disable"])
def test_child_template(plain_links, publishers, user_book_view, child_templates, option, reason, mode, monkeypatch):
    allowed = publishers[0]
    host = _list_host(PublisherListView, user_book_view)
    target = plain_links.list
    monkeypatch.setattr(target, "cv_inaccessible_actions", mode)
    monkeypatch.setattr(
        target, "_cv_link_permission", lambda user, obj, parent, **kw: parent is allowed or reason == "state"
    )
    monkeypatch.setattr(target, "cv_action_enabled", lambda user, obj: obj is allowed)
    extras = {"url": "/configured/", "sentinel": "project", "verbose_name_plural": "stale"}
    options = {option: child_templates[option]}
    table = _child_table(host, publishers, "book", extra_context=extras.copy(), **options)
    column = table.columns["children"].column
    configured = column.extra_context
    parent = {"parent_object": allowed} if reason == "state" else {}

    for offset in (0, 2):
        normal = Mock(spec=[], return_value="normal")
        disabled = Mock(spec=[], return_value="disabled")
        cells = _render_cells(table, **parent, url="/ambient/", normal_call=normal, disabled_call=disabled)
        normal.assert_called_once_with()
        assert disabled.call_count == int(mode == "disable")
        for counter, (row, (cell,)) in enumerate(zip(table.data, cells, strict=True), start=offset):
            context = f"list|{allowed.pk if parent else ''}|None|{counter}|{row.pk}|project|book|Books"
            if row is allowed:
                _assert_link(cell, child_links.child_url(plain_links, "list", row))
                assert cell.xpath(".//a/@data-extra") == cell.xpath(".//a/@href")
                assert cell.text_content().strip() == f"normal|{context}"
            elif mode == "disable":
                _assert_link(cell, None)
                assert cell.text_content().strip() == f"disabled|{reason}|empty|{row.pk}|||{row.pk}||{context}"
            else:
                assert not len(cell) and not cell.text_content().strip()
        assert column.template_name == options.get("template_name")
        assert column.template_code == options.get("template_code")
        assert column.extra_context is configured and configured == extras
        table.data.data.reverse()


def test_child_template_state_change(plain_links, user_book_view, publisher_penguin, child_templates, monkeypatch):
    shared = {"sentinel": "project"}

    class BooksTable(TableWithViewContext):
        children = LinkChildColumn("book", extra_context=shared)
        legacy = LinkChildColumn("book", extra_context=shared, check_access=False)

    table = BooksTable([publisher_penguin], view=_list_host(PublisherListView, user_book_view))
    url = child_links.child_url(plain_links, "list", publisher_penguin)
    ((checked, legacy),) = _render_cells(table)
    _assert_link(checked, url)
    _assert_link(legacy, url)
    monkeypatch.setattr(plain_links.list, "cv_action_enabled", lambda user, obj: False)
    monkeypatch.setattr(plain_links.list, "cv_inaccessible_actions", "disable")
    ((checked, legacy),) = _render_cells(table)
    _assert_link(legacy, url)
    _assert_link(checked, None)
    assert url not in checked.text_content()


def test_child_template_restores_binding_on_error(
    plain_links, user_publisher_view, publisher_penguin, child_templates, monkeypatch
):
    monkeypatch.setattr(plain_links.list, "cv_inaccessible_actions", "disable")
    table = _child_table(_list_host(PublisherListView, user_publisher_view), [publisher_penguin], "book")
    bound = table.columns["children"]
    original = vars(bound).copy()
    with pytest.raises(RuntimeError, match="broken override"):
        _render_cells(table, disabled_call=Mock(spec=[], side_effect=RuntimeError("broken override")))
    assert vars(bound) == original


def test_child_template_escaping(plain_links, user_publisher_view, publisher_penguin, monkeypatch):
    label = "Books & <em>Volumes</em>"
    monkeypatch.setattr(plain_links.child, "verbose_name_plural", label)
    monkeypatch.setattr(plain_links.list, "cv_inaccessible_actions", "disable")
    host = _list_host(PublisherListView, user_publisher_view)
    ((cell,),) = _render_cells(_child_table(host, [publisher_penguin], "book"))
    _assert_child_cell(cell, label, None, "disable", "permission")


@pytest.mark.parametrize("mode", ["hide", "disable"])
def test_child_compatibility_values(plain_links, publishers, user_book_view, mode, monkeypatch):
    host = _list_host(PublisherListView, user_book_view)
    monkeypatch.setattr(plain_links.list, "cv_inaccessible_actions", mode)
    monkeypatch.setattr(plain_links.list, "cv_action_enabled", lambda user, obj: obj is publishers[0])
    table = _child_table(host, publishers, "book")
    _, allowed, denied = table.as_values()
    assert allowed == ["Books"]
    assert denied == (["Books"] if mode == "disable" else [""])


def test_child_compatibility_callable(plain_links, publisher_penguin, user_book_view, monkeypatch):
    host = _list_host(PublisherListView, user_book_view)
    calls = []

    def extras(**kwargs):
        calls.append(kwargs)
        return {}

    for checked, error in ((True, TypeError), (False, AttributeError)):
        table = _child_table(host, [publisher_penguin], "book", check_access=checked, extra_context=extras)
        with pytest.raises(error):
            _render_cells(table)
    monkeypatch.setattr(plain_links.list, "cv_action_enabled", lambda user, obj: False)
    monkeypatch.setattr(plain_links.list, "cv_inaccessible_actions", "hide")
    ((hidden,),) = _render_cells(_child_table(host, [publisher_penguin], "book", extra_context=extras))
    assert not len(hidden) and not hidden.text_content().strip()
    assert calls == []


def test_child_compatibility_inherited(plain_links, publishers, user_book_view, monkeypatch):
    rendered = []

    class CooperativeRenderer(tables.TemplateColumn):
        def render(self, **kwargs):
            rendered.append(self)
            return super().render(**kwargs)

    class InheritedColumn(LinkChildColumn, CooperativeRenderer):
        def __init__(self):
            self.name = "book"
            self.key = "list"
            tables.TemplateColumn.__init__(self, template_name="crud_views/columns/child.html")

    allowed = publishers[0]
    host = _list_host(PublisherListView, user_book_view)
    monkeypatch.setattr(plain_links.list, "cv_action_enabled", lambda user, obj: obj is allowed)
    monkeypatch.setattr(plain_links.list, "cv_inaccessible_actions", "hide")
    table = TableWithViewContext(publishers, view=host, extra_columns=[("books", InheritedColumn())])
    ((linked,), (hidden,)) = _render_cells(table)
    url = child_links.child_url(plain_links, "list", allowed)
    _assert_child_cell(linked, "Books", url, "hide", None)
    _assert_child_cell(hidden, "Books", None, "hide", "state")
    (copy,) = rendered
    assert copy is not table.columns["books"].column
    assert copy.extra_context["url"] == url


def test_child_compatibility_requestless(plain_links, publisher_penguin):
    host = PublisherListView()
    host.kwargs = {}
    checked = _child_table(host, [publisher_penguin], "book")
    with pytest.raises(AttributeError, match="request"):
        next(iter(checked.rows)).get_cell("children")
    unchecked = _child_table(host, [publisher_penguin], "book", check_access=False)
    anchor = html.fromstring(next(iter(unchecked.rows)).get_cell("children"))
    assert anchor.get("href") == child_links.child_url(plain_links, "list", publisher_penguin)


@pytest.mark.parametrize("option", [None, "template_code", "template_name"])
def test_child_compatibility_bypass(
    plain_links, publishers, user_a, child_templates, option, monkeypatch, django_assert_num_queries
):
    flag = signature(LinkChildColumn).parameters["check_access"]
    assert flag.kind is Parameter.KEYWORD_ONLY and flag.default is True
    host = _list_host(PublisherListView, user_a)
    options = {option: child_templates[option]} if option else {}
    table = _child_table(host, publishers, "book", "list", check_access=False, **options)
    monkeypatch.setattr(plain_links.list, "_cv_link_permission", _unexpected_call)
    monkeypatch.setattr(plain_links.list, "cv_action_enabled", _unexpected_call)
    monkeypatch.setattr(type(plain_links.child), "get_view_class", _unexpected_call)
    marker = Mock(spec=[], return_value="opt-out")
    with django_assert_num_queries(0):
        cells = _render_cells(table, normal_call=marker, disabled_call=_unexpected_call)
    assert marker.call_count == (len(publishers) if option else 0)
    for row, (cell,) in zip(publishers, cells, strict=True):
        url = child_links.child_url(plain_links, "list", row)
        _assert_link(cell, url)
        if option:
            assert cell.text_content().strip().startswith("opt-out|list|")
        else:
            assert cell.text_content().strip() == "Books"
            assert cell.xpath("./a/@title") == ["Go to Books"]
    monkeypatch.setattr(host, "cv_get_child_url", _unexpected_call)
    assert _render_cells(_child_table(host, [], "book")) == []


def test_child_compatibility_copies(plain_links, publishers, user_book_view, user_a, monkeypatch):
    template = '<a href="{{ url }}">{{ label }}|{{ view.request.user.username }}</a>'

    class BooksTable(TableWithViewContext):
        checked = LinkChildColumn("book", template_code=template, extra_context={"label": "checked"})
        legacy = LinkChildColumn("book", template_code=template, extra_context={"label": "legacy"}, check_access=False)

    other_rows = [Publisher(pk=81), Publisher(pk=82)]
    allowed = [publishers[0], other_rows[0]]
    monkeypatch.setattr(plain_links.list, "_cv_link_permission", lambda user, obj, parent, **kw: parent in allowed)
    monkeypatch.setattr(plain_links.list, "cv_inaccessible_actions", "hide")
    first = BooksTable(publishers, view=_list_host(PublisherListView, user_book_view))
    second = BooksTable(other_rows[::-1], view=_list_host(PublisherListView, user_a))
    for name in ("checked", "legacy"):
        left = first.columns[name].column
        right = second.columns[name].column
        assert left is not right and left.extra_context is not right.extra_context

    for table in (first, second):
        for bound in table.columns:
            assert bound.column.check_access is (bound.name == "checked")
            assert bound.column.extra_context == {"label": bound.name}
        cells = _render_cells(table)
        for row, (checked, legacy) in zip(table.data, cells, strict=True):
            username = table.view.request.user.username
            url = child_links.child_url(plain_links, "list", row)
            _assert_link(legacy, url)
            assert legacy.text_content().strip() == f"legacy|{username}"
            _assert_link(checked, url if row in allowed else None)
            assert checked.text_content().strip() == (f"checked|{username}" if row in allowed else "")
        assert table.columns["checked"].column.extra_context == {"label": "checked"}


def test_child_compatibility_card_fallback(links, user_a, publisher_penguin, monkeypatch):
    monkeypatch.delitem(links.child._views, "list")
    user_guardian_object_perm(user_a, links.parent, "change", publisher_penguin)
    host = child_links.bound(links.card, user_a)
    enabled = Mock(return_value=True)
    monkeypatch.setattr(links.target_card, "cv_action_enabled", enabled)
    ((cell,),) = _render_cells(_child_table(host, [publisher_penguin], links.child.name))
    enabled.assert_called_once_with(user_a, publisher_penguin)
    _assert_link(cell, child_links.child_url(links, "card", publisher_penguin))


@pytest.mark.parametrize("strict", [False, True])
@pytest.mark.parametrize("checked", [False, True])
def test_child_compatibility_errors(plain_links, publisher_penguin, user_a, strict, checked, settings):
    settings.CRUD_VIEWS_STRICT = strict
    host = _list_host(PublisherListView, user_a)
    with pytest.raises(ViewSetNotFoundError):
        _render_cells(_child_table(host, [publisher_penguin], "unknown", check_access=checked))
    with pytest.raises(NoReverseMatch):
        _render_cells(_child_table(host, [publisher_penguin], "book", "unknown", check_access=checked))


@pytest.mark.parametrize("strict", [False, True])
def test_child_compatibility_unregistered_card(links, user_a, publisher_penguin, strict, monkeypatch, settings):
    settings.CRUD_VIEWS_STRICT = strict
    row = publisher_penguin
    button, action = child_links.configure(links, key="card")
    host = child_links.bound(links.detail, user_a, row)
    card = child_links.bound(links.card, user_a)
    url = child_links.child_url(links, "card", row)
    monkeypatch.delitem(links.child._views, "card")
    monkeypatch.setattr(links.target_card, "_cv_link_permission", _unexpected_call)
    monkeypatch.setattr(links.list, "_cv_link_permission", _unexpected_call)
    assert host.cv_get_child_url(links.child.name, "card", row) == url
    with pytest.raises(ViewSetKeyFoundError):
        _render_cells(_child_table(host, [row], links.child.name, "card"))
    ((cell,),) = _render_cells(_child_table(host, [row], links.child.name, "card", check_access=False))
    _assert_child_cell(cell, "Books", url, "hide", None)
    assert cell.xpath("./a/@title") == ["Go to Books"]

    with pytest.raises(ViewSetKeyFoundError):
        button.get_context(host.cv_get_view_context(object=row))
    with pytest.raises(ViewSetKeyFoundError):
        card.cv_get_card_action_data(action, row, user_a)
    assert host.cv_get_context_button("children") is button
    assert host.cv_get_context_buttons(keys=["children"], obj=row) == []


@pytest.mark.parametrize("hook", ["cv_has_access", "cv_action_enabled"])
def test_child_compatibility_hook_errors(plain_links, publisher_penguin, user_book_view, hook, monkeypatch):
    host = _list_host(PublisherListView, user_book_view)
    monkeypatch.setattr(plain_links.list, hook, Mock(side_effect=RuntimeError("child hook failed")))
    with pytest.raises(RuntimeError, match="child hook failed"):
        _render_cells(_child_table(host, [publisher_penguin], "book"))


def _book_host(cls, actor, helpers, publisher):
    host = ancestor_helpers._bound(cls, actor, **{helpers.pub.vs.name + "_pk": publisher.pk})
    host.request.resolver_match = SimpleNamespace(url_name=host.cv_viewset.get_router_name(host.cv_key))
    return host


@pytest.mark.parametrize("can_change", [False, True])
def test_nested_parity(helpers, data, lookups, provider_calls, can_change, monkeypatch):
    books = [data.book, Book.objects.create(title="Restaurant", publisher=data.penguin)]
    note = helpers.note
    policy = AncestorPolicy(cascade=True, read=AncestorPermissions(nearest="view", higher="change"))
    monkeypatch.setattr(note.vs, "ancestor_policy", policy)
    monkeypatch.setattr(note.vs, "inaccessible_actions", "disable")
    actor = _user("editor" if can_change else "reader")
    ancestor_helpers._grant(actor, helpers.pub, "view", data.penguin)
    for book in books:
        ancestor_helpers._grant(actor, helpers.book, "view", book)
    if can_change:
        ancestor_helpers._grant(actor, helpers.pub, "change", data.penguin)

    class BookCard(GuardianCardListViewPermissionRequired):
        cv_viewset = helpers.book.vs

    host = _book_host(helpers.book.List, actor, helpers, data.penguin)
    card = _book_host(BookCard, actor, helpers, data.penguin)
    for view in (host, card):
        assert view._cv_ancestor_guard() is None
    publisher = host.cv_get_parent_object()
    assert publisher == data.penguin
    lookups.clear()
    provider_calls.clear()

    # Observe the column's calls before either control can add its own checks.
    access = Mock(wraps=columns._link_access)
    own = Mock(wraps=note.List.cv_has_access)
    enabled = Mock(side_effect=lambda user, obj: obj is books[0])
    monkeypatch.setattr(columns, "_link_access", access)
    monkeypatch.setattr(note.List, "cv_has_access", own)
    monkeypatch.setattr(note.List, "cv_action_enabled", enabled)
    children = _render_cells(_child_table(host, books, note.vs.name))
    expected = []
    for book, check in zip(books, access.call_args_list, strict=True):
        assert check.args[0] is note.List and check.args[1] is actor
        assert check.kwargs["obj"] is None and check.kwargs["rendering_view"] is None
        parent, higher = check.kwargs["known_ancestors"]
        assert parent is book and higher is publisher
        expected.append((helpers.pub.vs.name, "app.change_publisher", publisher))
        if can_change:
            expected.append((helpers.book.vs.name, "app.view_book", book))
    assert provider_calls == expected
    assert all(call[2] is gate[2] for call, gate in zip(provider_calls, expected, strict=True))
    reached = books if can_change else []
    for book, permission, state in zip(reached, own.call_args_list, enabled.call_args_list, strict=True):
        assert permission.args == (actor, None)
        assert state.args[0] is actor and state.args[1] is book

    access.reset_mock()
    details = _render_cells(TableWithViewContext(books, view=host, extra_columns=[("id", LinkDetailColumn())]))
    for book, check in zip(books, access.call_args_list, strict=True):
        assert check.args[0] is helpers.book.Detail and check.args[1] is actor
        assert check.kwargs["obj"] is book and check.kwargs["rendering_view"] is host
        assert check.kwargs["known_ancestors"][0] is publisher
    assert lookups == []

    button = ChildContextButton(key="children", child_name=note.vs.name)
    action = CardAction(child_name=note.vs.name, label="Book notes")
    assert host.cv_get_context_button("detail") is None
    reasons = (None, "state") if can_change else ("permission", "permission")
    for book, (child,), (detail_cell,), reason in zip(books, children, details, reasons, strict=True):
        url = host.cv_get_child_url(note.vs.name, "list", book)
        _assert_child_cell(child, "Book notes", url, "disable", reason)
        context = button.get_context(host.cv_get_view_context(object=book))
        _assert_action(cv_resolve_action(context), url, "disable", reason)
        _assert_action(cv_resolve_action(card.cv_get_card_action_data(action, book, actor)), url, "disable", reason)

        detail_url = host.cv_get_url("detail", obj=book)
        detail_action = cv_resolve_action(host.cv_get_context("detail", obj=book, user=actor, location="list"))
        assert not detail_action["cv_disabled"]
        assert urlsplit(detail_action["cv_url"]).path == urlsplit(detail_url).path
        _assert_detail_cell(detail_cell, book, detail_url)
    assert lookups == []

    # URL kwargs alone cannot supply an authorized, already-resolved parent.
    unguarded = _book_host(helpers.book.List, actor, helpers, data.penguin)
    monkeypatch.setattr(unguarded, "cv_get_parent_object", _unexpected_call)
    monkeypatch.setattr(Book, "publisher", property(_unexpected_call))
    table = TableWithViewContext(books, view=unguarded, extra_columns=[("id", LinkDetailColumn())])
    for book, (cell,) in zip(books, _render_cells(table), strict=True):
        _assert_detail_cell(cell, book, None)
    assert lookups == []


def _measure_table_queries(table):
    with CaptureQueriesContext(connection) as capture:
        cells = _render_cells(table)
    queries = Counter(list_sql_category(query["sql"]) for query in capture)
    assert queries["list_filter"] == queries["other"] == 0, capture.captured_queries
    return cells, queries


def _prime_other_action(host, routes, rows, first):
    actor = host.request.user
    for row in rows:
        if first == "books":
            action = cv_resolve_action(host.cv_get_context("detail", obj=row, user=actor, location="list"))
        else:
            action = child_links.rendered_data(routes, "context", actor, row)
        assert (action is not None and not action["cv_disabled"]) == (row is rows[0])
    assert hasattr(actor, "_cv_guardian_checker")


def _assert_target_checks(target, actor, rows, state_rows):
    permission, state = target._cv_link_permission, target.cv_action_enabled
    for row, call in zip(rows, permission.call_args_list, strict=True):
        assert call.args[0] is actor
        assert call.args[1] is (row if target.cv_object else None)
        assert call.args[2] is (None if target.cv_object else row)
    for row, call in zip(state_rows, state.call_args_list, strict=True):
        assert call.args[0] is actor and call.args[1] is row
    permission.reset_mock()
    state.reset_mock()


@pytest.mark.parametrize("order", [("books",), ("id",), ("books", "id"), ("id", "books")], ids="-".join)
@pytest.mark.parametrize("grants", ["core", "cold", "action-primed"])
def test_rendered_table_queries(
    request, grants, order, publishers, lookups, django_user_model, monkeypatch, record_property
):
    allowed, denied = publishers
    if grants == "core":
        routes = request.getfixturevalue("plain_links")
        actor = request.getfixturevalue("user_book_view")
        assert actor.has_perms(["app.view_book", "app.view_publisher"])
        host = _list_host(PublisherListView, actor)
    else:
        routes = request.getfixturevalue("links")
        assert routes.child.ancestor_policy == child_links.CHANGE_READ
        actor = request.getfixturevalue("user_a")
        for key in ("view", "change"):
            user_guardian_object_perm(actor, routes.parent, key, allowed)
        actor = django_user_model.objects.get(pk=actor.pk)
        assert actor.is_active and not hasattr(actor, "_cv_guardian_checker")
        host = child_links.bound(routes.card, actor)

    def table(checked):
        fields = {
            "books": LinkChildColumn(routes.child.name, check_access=checked),
            "id": LinkDetailColumn(check_access=checked),
        }
        return TableWithViewContext(publishers, view=host, extra_columns=[(name, fields[name]) for name in order])

    child_links.reset_discovery(routes)
    with CaptureQueriesContext(connection) as discovery:
        _ = routes.parent.permissions, routes.child.permissions
    _render_cells(table(False))  # Prime routes and templates without touching object grants.
    if grants == "action-primed":
        _prime_other_action(host, routes, publishers, order[0])

    targets = {"books": routes.list, "id": routes.parent.get_view_class("detail")}
    for target in targets.values():
        monkeypatch.setattr(target, "_cv_link_permission", Mock(wraps=target._cv_link_permission))
        monkeypatch.setattr(target, "cv_action_enabled", Mock(side_effect=lambda user, obj: obj is allowed))
        monkeypatch.setattr(target, "cv_inaccessible_actions", "hide")

    lookups.clear()
    if grants == "cold":
        assert not hasattr(actor, "_cv_guardian_checker")
    off, on = table(False), table(True)
    results = {}
    reason = "state" if grants == "core" else "permission"
    for stage, current in (("off", off), ("on", on), ("repeat", on)):
        checked = stage != "off"
        cells, queries = _measure_table_queries(current)
        assert lookups == []
        if grants == "cold" and not checked:
            assert not hasattr(actor, "_cv_guardian_checker")
        for row, row_cells in zip(publishers, cells, strict=True):
            refused = checked and row is denied
            for name, cell in zip(order, row_cells, strict=True):
                if name == "books":
                    url = child_links.child_url(routes, "list", row)
                    _assert_child_cell(cell, "Books", url, "hide", reason if refused else None)
                else:
                    _assert_detail_cell(cell, row, None if refused else host.cv_get_url("detail", obj=row))

        for name, target in targets.items():
            reached = publishers if checked and name in order else []
            _assert_target_checks(target, actor, reached, reached if grants == "core" else reached[:1])
        results[stage] = queries

    child_links.report_measurement(
        record_property,
        provider="core" if grants == "core" else "guardian",
        versions=[django.get_version(), tables.__version__, guardian.get_version()],
        grants=grants,
        order=order,
        rows=len(publishers),
        discovery=Counter(list_sql_category(query["sql"]) for query in discovery),
        categories=results,
        totals={stage: counts.total() for stage, counts in results.items()},
        delta_per_row=(results["on"].total() - results["off"].total()) / len(publishers),
    )
    assert not results["off"] and not results["repeat"]
    expected = {"checker_user_grants": 2, "checker_group_grants": 2} if grants == "cold" else {}
    assert results["on"] == expected


def test_nested_table_queries(helpers, data, lookups, monkeypatch):
    actor = _user("nested-cost")
    book = data.book
    ancestor_helpers._grant(actor, helpers.pub, "view", data.penguin)
    ancestor_helpers._grant(actor, helpers.book, "view", book)
    host = _book_host(helpers.book.List, actor, helpers, data.penguin)
    assert host._cv_ancestor_guard() is None
    publisher = host.cv_get_parent_object()
    ContentType.objects.get_for_models(Publisher, Book, helpers.note.vs.model)
    _ = helpers.pub.vs.permissions, helpers.book.vs.permissions, helpers.note.vs.permissions
    action = cv_resolve_action(host.cv_get_context("detail", obj=book, user=actor, location="list"))
    assert action and not action["cv_disabled"]

    access = Mock(wraps=columns._link_access)
    monkeypatch.setattr(columns, "_link_access", access)
    lookups.clear()
    for checked in (False, True):
        fields = [
            ("id", LinkDetailColumn(check_access=checked)),
            ("notes", LinkChildColumn(helpers.note.vs.name, check_access=checked)),
        ]
        table = TableWithViewContext([book], view=host, extra_columns=fields)
        ((detail_cell, notes_cell),), queries = _measure_table_queries(table)
        assert not queries and not lookups
        _assert_detail_cell(detail_cell, book, host.cv_get_url("detail", obj=book))
        url = host.cv_get_child_url(helpers.note.vs.name, "list", book)
        _assert_child_cell(notes_cell, "Book notes", url, "hide", None)
        if not checked:
            access.assert_not_called()
    detail, notes = access.call_args_list
    assert detail.kwargs["obj"] is book and detail.kwargs["known_ancestors"][0] is publisher
    parent, higher = notes.kwargs["known_ancestors"]
    assert parent is book and higher is publisher
