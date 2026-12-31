"""#149: context buttons (toolbar, cv_context_button, cv_context_url, cv_get_context_buttons) in disable mode."""

import pytest
from django.template import Context, Template
from django.urls import reverse
from lxml import html as lxml_html

from crud_views.lib.view import ContextButton
from tests.lib.helper.user import user_viewset_permission
from tests.test1.app.views import AuthorDeleteView, AuthorDetailView, AuthorUpdateView


@pytest.fixture
def client_author_view_change(client, cv_author):
    from django.contrib.auth.models import User

    user = User.objects.create_user(username="user_author_view_change_149", password="password")
    user_viewset_permission(user, cv_author, "view")
    user_viewset_permission(user, cv_author, "change")
    client.force_login(user)
    return client


def _detail(client, cv_author, author):
    resp = client.get(reverse(cv_author.get_router_name("detail"), kwargs={"pk": author.pk}))
    assert resp.status_code == 200
    return resp


def _render(resp, source):
    return Template("{% load crud_views %}" + source).render(
        Context({"view": resp.context["view"], "request": resp.context["request"]})
    )


@pytest.mark.django_db
def test_toolbar_hide_is_default(client_user_author_view, cv_author, author_douglas_adams):
    doc = lxml_html.fromstring(_detail(client_user_author_view, cv_author, author_douglas_adams).content)
    assert doc.cssselect('[cv-context-container] [cv-key="delete"]') == []


@pytest.mark.django_db
def test_toolbar_disabled_for_permission(client_user_author_view, cv_author, author_douglas_adams, monkeypatch):
    monkeypatch.setattr(AuthorDeleteView, "cv_inaccessible_actions", "disable")
    resp = _detail(client_user_author_view, cv_author, author_douglas_adams)
    doc = lxml_html.fromstring(resp.content)
    (btn,) = doc.cssselect('[cv-context-container] [cv-key="delete"]')
    assert btn.tag == "button"
    assert btn.get("disabled") is not None
    assert btn.get("data-cv-disabled") == "permission"
    assert btn.get("href") is None
    assert btn.get("data-cv-modal") is None
    assert f"/author/{author_douglas_adams.pk}/delete/" not in resp.content.decode()
    # update targets AuthorUpdateView, still "hide": absent
    assert doc.cssselect('[cv-context-container] [cv-key="update"]') == []


@pytest.mark.django_db
def test_toolbar_disabled_for_state(client_author_view_change, cv_author, author_douglas_adams, monkeypatch):
    monkeypatch.setattr(AuthorUpdateView, "cv_inaccessible_actions", "disable")
    monkeypatch.setattr(AuthorUpdateView, "cv_action_enabled", classmethod(lambda cls, user, obj=None: False))
    doc = lxml_html.fromstring(_detail(client_author_view_change, cv_author, author_douglas_adams).content)
    (btn,) = doc.cssselect('[cv-context-container] [cv-key="update"]')
    assert btn.get("data-cv-disabled") == "state"
    assert btn.get("href") is None


@pytest.mark.django_db
def test_context_button_tag_and_url(client_user_author_view, cv_author, author_douglas_adams, monkeypatch):
    monkeypatch.setattr(AuthorDeleteView, "cv_inaccessible_actions", "disable")
    resp = _detail(client_user_author_view, cv_author, author_douglas_adams)
    out = _render(resp, '{% cv_context_button "delete" %}|{% cv_context_url "delete" as u %}[{{ u }}]')
    button, url = out.split("|")
    assert "<button" in button
    assert " disabled" in button
    assert "href=" not in button
    assert url == "[None]"


@pytest.mark.django_db
def test_context_url_none_in_hide_mode(client_user_author_view, cv_author, author_douglas_adams):
    resp = _detail(client_user_author_view, cv_author, author_douglas_adams)
    assert _render(resp, '{% cv_context_url "delete" as u %}[{{ u }}]') == "[None]"


@pytest.mark.django_db
def test_get_context_buttons_flags_disabled(client_user_author_view, cv_author, author_douglas_adams, monkeypatch):
    monkeypatch.setattr(AuthorDeleteView, "cv_inaccessible_actions", "disable")
    view = _detail(client_user_author_view, cv_author, author_douglas_adams).context["view"]
    by_key = {b["cv_key"]: b for b in view.cv_get_context_buttons()}
    assert by_key["delete"]["cv_disabled"] is True
    assert by_key["delete"]["cv_url"] is None
    assert by_key["detail"]["cv_disabled"] is False
    assert "update" not in by_key


@pytest.mark.django_db
def test_loop_render_disabled_entry(client_user_author_view, cv_author, author_douglas_adams, monkeypatch):
    monkeypatch.setattr(AuthorDeleteView, "cv_inaccessible_actions", "disable")
    resp = _detail(client_user_author_view, cv_author, author_douglas_adams)
    out = _render(
        resp, "{% for ctx in view.cv_get_context_buttons %}<li>{% cv_render_context_button ctx %}</li>{% endfor %}"
    )
    doc = lxml_html.fromstring(f"<ul>{out}</ul>")
    (btn,) = doc.cssselect('[cv-key="delete"]')
    assert btn.get("disabled") is not None
    (detail,) = doc.cssselect('[cv-key="detail"]')
    assert detail.get("href")


@pytest.mark.django_db
def test_custom_template_code_receives_disabled_data(
    client_user_author_view, cv_author, author_douglas_adams, monkeypatch
):
    monkeypatch.setattr(AuthorDeleteView, "cv_inaccessible_actions", "disable")
    monkeypatch.setattr(
        AuthorDetailView,
        "cv_context_buttons",
        [
            ContextButton(
                key="del_custom",
                key_target="delete",
                template_code=(
                    '<i data-d="{{ cv_disabled }}" data-r="{{ cv_disabled_reason }}" data-u="{{ cv_url }}"></i>'
                ),
            )
        ],
    )
    resp = _detail(client_user_author_view, cv_author, author_douglas_adams)
    assert (
        _render(resp, '{% cv_context_button "del_custom" %}')
        == '<i data-d="True" data-r="permission" data-u="None"></i>'
    )


@pytest.mark.django_db
def test_toolbar_mapping_by_reason(client_author_view_change, cv_author, author_douglas_adams, monkeypatch):
    """#494: one mapping hides the control the user has no permission for and disables the one the state refuses."""
    mapping = {"permission": "hide", "state": "disable"}
    monkeypatch.setattr(AuthorDeleteView, "cv_inaccessible_actions", mapping)
    monkeypatch.setattr(AuthorUpdateView, "cv_inaccessible_actions", mapping)
    monkeypatch.setattr(AuthorUpdateView, "cv_action_enabled", classmethod(lambda cls, user, obj=None: False))
    doc = lxml_html.fromstring(_detail(client_author_view_change, cv_author, author_douglas_adams).content)
    # delete: the user has view and change only, so the permission refuses and the mapping hides
    assert doc.cssselect('[cv-context-container] [cv-key="delete"]') == []
    # update: the user has the permission and the state refuses, so the mapping disables
    buttons = doc.cssselect('[cv-context-container] [cv-key="update"]')
    assert len(buttons) == 1
    (btn,) = buttons
    assert btn.get("disabled") is not None
    assert btn.get("data-cv-disabled") == "state"
    assert btn.get("href") is None


REFUSED = classmethod(lambda cls, user, obj=None: False)


def _controls(resp):
    """Every control of the context toolbar in document order: cv-key, tag, disabled, data-cv-disabled, href."""
    (container,) = lxml_html.fromstring(resp.content).cssselect("[cv-context-container]")
    return [
        (el.get("cv-key"), el.tag, el.get("disabled") is not None, el.get("data-cv-disabled"), el.get("href"))
        for el in container.xpath(".//*[@cv-key]")
    ]


@pytest.mark.django_db
def test_toolbar_reverse_mapping(client_author_view_change, cv_author, author_douglas_adams, monkeypatch):
    """#494: the reverse mapping disables the control the user has no permission for and hides the state refusal."""
    mapping = {"permission": "disable", "state": "hide"}
    monkeypatch.setattr(AuthorDeleteView, "cv_inaccessible_actions", mapping)
    monkeypatch.setattr(AuthorUpdateView, "cv_inaccessible_actions", mapping)
    monkeypatch.setattr(AuthorUpdateView, "cv_action_enabled", REFUSED)
    resp = _detail(client_author_view_change, cv_author, author_douglas_adams)
    doc = lxml_html.fromstring(resp.content)
    (btn,) = doc.cssselect('[cv-context-container] [cv-key="delete"]')
    assert btn.tag == "button"
    assert btn.get("disabled") is not None
    assert btn.get("data-cv-disabled") == "permission"
    assert btn.get("href") is None
    assert btn.get("data-cv-modal") is None
    assert doc.cssselect('[cv-context-container] [cv-key="update"]') == []
    content = resp.content.decode()
    assert f"/author/{author_douglas_adams.pk}/delete/" not in content
    assert f"/author/{author_douglas_adams.pk}/update/" not in content


@pytest.mark.django_db
def test_toolbar_uniform_mappings_equal_strings(
    client_author_view_change, cv_author, author_douglas_adams, monkeypatch
):
    """#494: a mapping with one mode for both reasons renders the toolbar of the string of that mode."""
    # view and change, no delete: Update is refused by state and Delete by permission, so both entries are read
    monkeypatch.setattr(AuthorUpdateView, "cv_action_enabled", REFUSED)

    def controls(value):
        monkeypatch.setattr(AuthorUpdateView, "cv_inaccessible_actions", value)
        monkeypatch.setattr(AuthorDeleteView, "cv_inaccessible_actions", value)
        return _controls(_detail(client_author_view_change, cv_author, author_douglas_adams))

    hidden = controls("hide")
    assert controls({"permission": "hide", "state": "hide"}) == hidden
    assert not {"update", "delete"} & {key for key, *_ in hidden}

    disabled = controls("disable")
    assert controls({"permission": "disable", "state": "disable"}) == disabled
    reasons = {key: reason for key, _, _, reason, _ in disabled}
    assert (reasons["update"], reasons["delete"]) == ("state", "permission")
    usable = [control for control in disabled if control[0] not in {"update", "delete"}]
    assert usable == hidden


@pytest.mark.django_db
def test_toolbar_string_sibling_unchanged(client_user_author_view, cv_author, author_douglas_adams, monkeypatch):
    """#494: a string on one target keeps its behaviour next to a mapping on a sibling target."""
    monkeypatch.setattr(AuthorDetailView, "cv_context_actions", ["home", "detail", "update", "delete"])
    undeclared = _controls(_detail(client_user_author_view, cv_author, author_douglas_adams))
    # the home button renders the key of its target, list
    assert [key for key, *_ in undeclared] == ["list", "detail"]

    monkeypatch.setattr(AuthorUpdateView, "cv_inaccessible_actions", "disable")
    monkeypatch.setattr(AuthorDeleteView, "cv_inaccessible_actions", {"permission": "hide", "state": "disable"})

    def assert_toolbar():
        controls = _controls(_detail(client_user_author_view, cv_author, author_douglas_adams))
        # the view-only user: Update disabled for permission by its string, Delete hidden by its mapping
        assert [key for key, *_ in controls] == ["list", "detail", "update"]
        # the usable controls are the links they are without any declaration
        assert controls[:2] == undeclared
        assert controls[2] == ("update", "button", True, "permission", None)

    assert_toolbar()
    # the state refuses as well: the permission is decided first and its entry decides (D-08)
    monkeypatch.setattr(AuthorUpdateView, "cv_action_enabled", REFUSED)
    monkeypatch.setattr(AuthorDeleteView, "cv_action_enabled", REFUSED)
    assert_toolbar()
