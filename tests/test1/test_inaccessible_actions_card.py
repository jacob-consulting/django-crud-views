"""#149: card actions (key and child) in disable mode; child card actions check child permission."""

import pytest
from django.test import Client
from lxml import html as lxml_html

from crud_views.lib.view import CardAction
from tests.lib.helper.user import user_viewset_permission
from tests.test1.app.views import AuthorCardListView, AuthorUpdateView, AuthorUpView, BookListView


def _card(client, url):
    resp = client.get(url)
    assert resp.status_code == 200
    doc = lxml_html.fromstring(resp.content)
    return resp.content.decode(), doc.cssselect(".card.mb-3")[0]


def _by_text(card, text):
    return [a for a in card.cssselect(".btn") if text in a.text_content()]


@pytest.mark.django_db
def test_card_hide_is_default(client_user_author_view, author_douglas_adams):
    _, card = _card(client_user_author_view, "/author/card/")
    assert _by_text(card, "Edit") == []


@pytest.mark.django_db
def test_card_key_action_disabled(client_user_author_view, author_douglas_adams, monkeypatch):
    monkeypatch.setattr(AuthorUpdateView, "cv_inaccessible_actions", "disable")
    content, card = _card(client_user_author_view, "/author/card/")
    (btn,) = _by_text(card, "Edit")
    assert btn.tag == "button"
    assert btn.get("disabled") is not None
    assert btn.get("data-cv-disabled") == "permission"
    assert btn.get("href") is None
    assert f"/author/{author_douglas_adams.pk}/update/" not in content


@pytest.mark.django_db
def test_card_post_action_disabled_has_no_form(client_user_author_view, author_douglas_adams, monkeypatch):
    monkeypatch.setattr(
        AuthorCardListView,
        "cv_card_actions",
        [CardAction(key="detail", label="Details"), CardAction(key="up", label="Up")],
    )
    monkeypatch.setattr(AuthorUpView, "cv_inaccessible_actions", "disable")
    _, card = _card(client_user_author_view, "/author/card/")
    (btn,) = _by_text(card, "Up")
    assert btn.get("href") is None
    assert btn.get("data-cv-action") is None
    assert card.cssselect('form[id^="cv_form_"]') == []


@pytest.fixture
def client_publisher_view_only(cv_publisher):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_pub_no_book_149", password="password")
    user_viewset_permission(user, cv_publisher, "view")
    client = Client()
    client.force_login(user)
    return client


@pytest.mark.django_db
def test_child_card_action_disabled_without_child_permission(
    client_publisher_view_only, cv_book, publisher_penguin, monkeypatch
):
    monkeypatch.setattr(BookListView, "cv_inaccessible_actions", "disable")
    content, card = _card(client_publisher_view_only, "/publisher/card/")
    (btn,) = _by_text(card, "Books")
    assert btn.get("disabled") is not None
    assert btn.get("data-cv-disabled") == "permission"
    assert btn.get("href") is None
    assert f"/publisher/{publisher_penguin.pk}/book/" not in content


@pytest.fixture
def client_user_publisher_card_149(cv_publisher, cv_book):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_pub_card_149", password="password")
    user_viewset_permission(user, cv_publisher, "view")
    user_viewset_permission(user, cv_book, "view")
    client = Client()
    client.force_login(user)
    return client


@pytest.mark.django_db
def test_child_card_action_disabled_for_state(client_user_publisher_card_149, cv_book, publisher_penguin, monkeypatch):
    monkeypatch.setattr(BookListView, "cv_inaccessible_actions", "disable")
    monkeypatch.setattr(BookListView, "cv_action_enabled", classmethod(lambda cls, user, obj=None: False))
    _, card = _card(client_user_publisher_card_149, "/publisher/card/")
    (btn,) = _by_text(card, "Books")
    assert btn.get("data-cv-disabled") == "state"


@pytest.mark.django_db
def test_card_action_truthy_non_bool_access_renders_normal_link(
    client_user_author_view, author_douglas_adams, monkeypatch
):
    from tests.test1.test_cancel_navigation import checked_action_url

    monkeypatch.setattr(AuthorUpdateView, "cv_has_access", classmethod(lambda cls, user, obj=None: 1))
    response = client_user_author_view.get("/author/card/")
    assert response.status_code == 200
    card = lxml_html.fromstring(response.content).cssselect(".card.mb-3")[0]
    (btn,) = _by_text(card, "Edit")
    assert checked_action_url(btn.get("href"), response.context["view"]) == f"/author/{author_douglas_adams.pk}/update/"
    assert "disabled" not in btn.get("class").split()
    assert btn.get("disabled") is None


MAPPINGS = [
    pytest.param({"permission": "hide", "state": "disable"}, id="permission-hide-state-disable"),
    pytest.param({"permission": "disable", "state": "hide"}, id="permission-disable-state-hide"),
]
REFUSED = classmethod(lambda cls, user, obj=None: False)


def _client(username, *grants):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username=username, password="password")
    for viewset, perm in grants:
        user_viewset_permission(user, viewset, perm)
    client = Client()
    client.force_login(user)
    return client


def _assert_card_action(client, page, text, key, mode, reason, target_url):
    """#494: no control for "hide"; for "disable" a button for the reason, without href, trigger, form or URL."""
    content, card = _card(client, page)
    controls = _by_text(card, text)
    if mode == "hide":
        assert controls == []
        assert card.cssselect(f'[cv-key="{key}"]') == []
    else:
        (btn,) = controls
        assert btn.tag == "button"
        assert btn.get("cv-key") == key
        assert btn.get("disabled") is not None
        assert btn.get("data-cv-disabled") == reason
        for attribute in ("href", "data-cv-action", "data-cv-target", "data-cv-modal"):
            assert btn.get(attribute) is None
    assert card.cssselect("form") == []
    assert target_url not in content


@pytest.mark.django_db
@pytest.mark.parametrize("mapping", MAPPINGS)
def test_own_card_action_mapping_by_reason(
    client_user_author_view, cv_author, author_douglas_adams, mapping, monkeypatch
):
    monkeypatch.setattr(AuthorUpdateView, "cv_inaccessible_actions", mapping)
    url = f"/author/{author_douglas_adams.pk}/update/"
    edit = ("/author/card/", "Edit", "update")
    _assert_card_action(client_user_author_view, *edit, mapping["permission"], "permission", url)

    monkeypatch.setattr(AuthorUpdateView, "cv_action_enabled", REFUSED)
    # without the permission the permission entry decides, even when the state would refuse as well (D-08)
    _assert_card_action(client_user_author_view, *edit, mapping["permission"], "permission", url)
    editor = _client("user_author_card_494", (cv_author, "view"), (cv_author, "change"))
    _assert_card_action(editor, *edit, mapping["state"], "state", url)


@pytest.mark.django_db
@pytest.mark.parametrize("mapping", MAPPINGS)
def test_child_card_action_mapping_by_reason(
    client_publisher_view_only, client_user_publisher_card_149, publisher_penguin, mapping, monkeypatch
):
    monkeypatch.setattr(BookListView, "cv_inaccessible_actions", mapping)
    url = f"/publisher/{publisher_penguin.pk}/book/"
    books = ("/publisher/card/", "Books", "book")
    _assert_card_action(client_publisher_view_only, *books, mapping["permission"], "permission", url)

    monkeypatch.setattr(BookListView, "cv_action_enabled", REFUSED)
    _assert_card_action(client_publisher_view_only, *books, mapping["permission"], "permission", url)
    _assert_card_action(client_user_publisher_card_149, *books, mapping["state"], "state", url)

    # the dict the card view builds for the child card action holds the declared mapping itself (D-07, D-20)
    response = client_user_publisher_card_149.get("/publisher/card/")
    view = response.context["view"]
    (action,) = [action for action in view.cv_card_actions if action.child_name]
    data = view.cv_get_card_action_data(action, publisher_penguin, view.request.user)
    assert data["cv_inaccessible_actions"] is mapping
