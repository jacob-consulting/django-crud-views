"""#149: list actions (and their hidden POST forms) in disable mode."""

import pytest
from django.test import Client
from lxml import html as lxml_html

from tests.lib.helper.guardian import user_guardian_object_perm
from tests.lib.helper.user import user_viewset_permission
from tests.test1.app.views import (
    AuthorDeleteView,
    AuthorListView,
    AuthorUpView,
    GuardianAuthorDeleteView,
    PublisherDeleteView,
    PublisherListView,
    PublisherUpdateView,
)


def _doc(client, url):
    resp = client.get(url)
    assert resp.status_code == 200
    return resp.content.decode(), lxml_html.fromstring(resp.content)


@pytest.mark.django_db
def test_list_hide_is_default(client_user_publisher_view, publisher_penguin):
    content, doc = _doc(client_user_publisher_view, "/publisher/")
    assert doc.cssselect('[cv-key="delete"]') == []
    assert f"/publisher/{publisher_penguin.pk}/delete/" not in content


@pytest.mark.django_db
def test_list_get_action_disabled(client_user_publisher_view, publisher_penguin, monkeypatch):
    monkeypatch.setattr(PublisherDeleteView, "cv_inaccessible_actions", "disable")
    content, doc = _doc(client_user_publisher_view, "/publisher/")
    (btn,) = doc.cssselect('[cv-key="delete"]')
    assert btn.tag == "button"
    assert btn.get("disabled") is not None
    assert btn.get("data-cv-disabled") == "permission"
    assert btn.get("href") is None
    assert f"/publisher/{publisher_penguin.pk}/delete/" not in content
    # mixed modes: update (PublisherUpdateView) is still "hide"
    assert doc.cssselect('[cv-key="update"]') == []
    # usable action untouched
    (detail,) = doc.cssselect('a[cv-key="detail"]')
    # links may carry ?cv_from=<origin>; compare the path only
    assert detail.get("href", "").startswith(f"/publisher/{publisher_penguin.pk}/detail/")


@pytest.mark.django_db
def test_list_post_action_disabled_has_no_form(client_user_author_view, author_douglas_adams, monkeypatch):
    monkeypatch.setattr(AuthorListView, "cv_list_actions", ["detail", "up"])
    monkeypatch.setattr(AuthorUpView, "cv_inaccessible_actions", "disable")
    content, doc = _doc(client_user_author_view, "/author/")
    (btn,) = doc.cssselect('[cv-key="up"]')
    assert btn.tag == "button"
    assert btn.get("disabled") is not None
    assert btn.get("data-cv-action") is None
    assert btn.get("data-cv-target") is None
    assert doc.cssselect('form[id^="cv_form_"]') == []
    assert f"/author/{author_douglas_adams.pk}/up/" not in content


@pytest.mark.django_db
def test_list_modal_action_disabled(client_user_author_view, author_douglas_adams, monkeypatch):
    monkeypatch.setattr(AuthorDeleteView, "cv_modal", True)
    monkeypatch.setattr(AuthorDeleteView, "cv_inaccessible_actions", "disable")
    _, doc = _doc(client_user_author_view, "/author/")
    (btn,) = doc.cssselect('[cv-key="delete"]')
    assert btn.get("href") is None
    assert btn.get("data-cv-modal") is None
    assert btn.get("data-cv-modal-size") is None


@pytest.mark.django_db
def test_guardian_object_denial_disabled(
    client_guardian, user_guardian, cv_guardian_author, author_douglas_adams, monkeypatch
):
    user_guardian_object_perm(user_guardian, cv_guardian_author, "view", author_douglas_adams)
    monkeypatch.setattr(GuardianAuthorDeleteView, "cv_inaccessible_actions", "disable")
    _, doc = _doc(client_guardian, "/guardian_author/")
    (btn,) = doc.cssselect('[cv-key="delete"]')
    assert btn.get("disabled") is not None
    assert btn.get("data-cv-disabled") == "permission"


REFUSED = classmethod(lambda cls, user, obj=None: False)
TRIGGERS = ("href", "data-cv-action", "data-cv-target", "data-cv-modal", "data-cv-modal-size")


def _client(username, viewset, perms):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username=username, password="password")
    for perm in perms:
        user_viewset_permission(user, viewset, perm)
    client = Client()
    client.force_login(user)
    return client


def _assert_disabled(btn, reason):
    assert btn.tag == "button"
    assert btn.get("disabled") is not None
    assert btn.get("data-cv-disabled") == reason
    for attribute in TRIGGERS:
        assert btn.get(attribute) is None


@pytest.mark.django_db
@pytest.mark.parametrize(
    "mapping",
    [
        pytest.param({"permission": "hide", "state": "disable"}, id="permission-hide-state-disable"),
        pytest.param({"permission": "disable", "state": "hide"}, id="permission-disable-state-hide"),
    ],
)
def test_list_rows_mapping_by_reason(client_user_publisher_view, cv_publisher, publisher_penguin, mapping, monkeypatch):
    """#494: a list row follows the mapping on the target by refusal reason and keeps the declared order."""
    monkeypatch.setattr(PublisherListView, "cv_list_actions", ["detail", "update", "delete"])
    monkeypatch.setattr(PublisherUpdateView, "cv_inaccessible_actions", mapping)
    url = f"/publisher/{publisher_penguin.pk}/update/"

    def row(client, reason, keys):
        content, doc = _doc(client, "/publisher/")
        controls = doc.cssselect("fieldset[cv-list-container] [cv-key]")
        assert [control.get("cv-key") for control in controls] == keys
        if mapping[reason] == "disable":
            _assert_disabled(controls[1], reason)
        assert url not in content

    # view only: Delete (PublisherDeleteView) declares nothing and stays hidden
    keys = ["detail", "update"] if mapping["permission"] == "disable" else ["detail"]
    row(client_user_publisher_view, "permission", keys)

    monkeypatch.setattr(PublisherUpdateView, "cv_action_enabled", REFUSED)
    editor = _client("user_publisher_rows_494", cv_publisher, ("view", "change", "delete"))
    # a disabled control keeps its place, and hiding it does not reorder the others
    keys = ["detail", "update", "delete"] if mapping["state"] == "disable" else ["detail", "delete"]
    row(editor, "state", keys)


@pytest.mark.django_db
@pytest.mark.parametrize("reason", ["permission", "state"])
@pytest.mark.parametrize("kind", ["post", "modal"])
def test_list_post_and_modal_actions_mapping_have_no_trigger(
    cv_author, author_douglas_adams, kind, reason, monkeypatch
):
    """#494: a refused POST or modal action rendered by a mapping carries no trigger, form or URL."""
    key, target, perm = {"post": ("up", AuthorUpView, "change"), "modal": ("delete", AuthorDeleteView, "delete")}[kind]
    monkeypatch.setattr(AuthorListView, "cv_list_actions", ["detail", key])
    monkeypatch.setattr(target, "cv_inaccessible_actions", {"permission": "disable", "state": "disable"})
    if kind == "modal":
        monkeypatch.setattr(AuthorDeleteView, "cv_modal", True)
    perms = ["view"]
    if reason == "state":
        perms.append(perm)
        monkeypatch.setattr(target, "cv_action_enabled", REFUSED)
    content, doc = _doc(_client("user_author_list_494", cv_author, perms), "/author/")
    (btn,) = doc.cssselect(f'[cv-key="{key}"]')
    _assert_disabled(btn, reason)
    # the refused action is the only POST action of this list
    assert doc.cssselect('form[id^="cv_form_"]') == []
    assert f"/author/{author_douglas_adams.pk}/{key}/" not in content
