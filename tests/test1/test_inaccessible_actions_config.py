"""#149: CRUD_VIEWS_INACCESSIBLE_ACTIONS setting, ViewSet.inaccessible_actions, CrudView.cv_inaccessible_actions."""

from collections import UserString
from types import MappingProxyType

import pytest
from django.urls import reverse
from pydantic import ValidationError

from crud_views.lib.settings import CrudViewsSettings, crud_views_settings
from tests.test1.app.views import PublisherDeleteView, cv_publisher


def test_setting_default_is_hide():
    assert CrudViewsSettings().inaccessible_actions == "hide"


@pytest.mark.parametrize("value", ["grey", "Disable", ""])
def test_invalid_setting_reported_e104(value):
    messages = CrudViewsSettings(inaccessible_actions=value).check_messages
    assert [m.id for m in messages] == ["crud_views.E104"]
    assert "CRUD_VIEWS_INACCESSIBLE_ACTIONS" in messages[0].msg


def test_valid_setting_disable_has_no_messages():
    assert CrudViewsSettings(inaccessible_actions="disable").check_messages == []


def test_viewset_rejects_invalid_value():
    from crud_views.lib.viewset import ViewSet
    from tests.test1.app.models import Publisher

    with pytest.raises(ValidationError):
        ViewSet(model=Publisher, name="publisher_bad_mode_149", inaccessible_actions="Disable")


def test_default_resolves_to_hide():
    assert PublisherDeleteView.cv_get_inaccessible_actions() == "hide"


def test_resolution_falls_back_to_setting(monkeypatch):
    monkeypatch.setattr(crud_views_settings, "inaccessible_actions", "disable")
    assert PublisherDeleteView.cv_get_inaccessible_actions() == "disable"


def test_viewset_overrides_setting(monkeypatch):
    monkeypatch.setattr(cv_publisher, "inaccessible_actions", "disable")
    assert PublisherDeleteView.cv_get_inaccessible_actions() == "disable"


def test_view_overrides_viewset(monkeypatch):
    monkeypatch.setattr(cv_publisher, "inaccessible_actions", "disable")
    monkeypatch.setattr(PublisherDeleteView, "cv_inaccessible_actions", "hide")
    assert PublisherDeleteView.cv_get_inaccessible_actions() == "hide"


def _check_ids(view_cls) -> list[str]:
    return [m.id for c in view_cls.checks() for m in c.messages()]


@pytest.mark.parametrize("value", ["grey", "Disable"])
def test_e207_invalid_view_value(monkeypatch, value):
    monkeypatch.setattr(PublisherDeleteView, "cv_inaccessible_actions", value)
    assert "viewset.E207" in _check_ids(PublisherDeleteView)


@pytest.mark.parametrize("value", [None, "hide", "disable"])
def test_e207_valid_view_values(monkeypatch, value):
    monkeypatch.setattr(PublisherDeleteView, "cv_inaccessible_actions", value)
    assert "viewset.E207" not in _check_ids(PublisherDeleteView)


@pytest.mark.django_db
def test_button_data_carries_target_mode(client_user_publisher_view, publisher_penguin, monkeypatch):
    # the TARGET view's mode travels in the data (delete -> PublisherDeleteView), not the rendering view's
    monkeypatch.setattr(PublisherDeleteView, "cv_inaccessible_actions", "disable")
    resp = client_user_publisher_view.get(
        reverse(cv_publisher.get_router_name("detail"), kwargs={"pk": publisher_penguin.pk})
    )
    view, request = resp.context["view"], resp.context["request"]
    delete_ctx = view.cv_get_context(key="delete", obj=publisher_penguin, user=request.user, request=request)
    update_ctx = view.cv_get_context(key="update", obj=publisher_penguin, user=request.user, request=request)
    assert delete_ctx["cv_inaccessible_actions"] == "disable"
    assert update_ctx["cv_inaccessible_actions"] == "hide"


# #494: a mapping names a mode for each refusal reason

_NOT_A_MODE_OR_DICT = "or a dict with the keys 'permission' and 'state'"


def _e207_messages(view_cls) -> list[str]:
    return [m.msg for c in view_cls.checks() for m in c.messages() if m.id == "viewset.E207"]


@pytest.mark.parametrize(
    "value",
    [
        {"permission": "hide", "state": "hide"},
        {"permission": "hide", "state": "disable"},
        {"permission": "disable", "state": "hide"},
        {"permission": "disable", "state": "disable"},
    ],
    ids=["hide-hide", "hide-disable", "disable-hide", "disable-disable"],
)
def test_e207_valid_mapping_values(monkeypatch, value):
    monkeypatch.setattr(PublisherDeleteView, "cv_inaccessible_actions", value)
    assert "viewset.E207" not in _check_ids(PublisherDeleteView)


@pytest.mark.parametrize(
    "value, fragments",
    [
        pytest.param({}, ["missing key 'permission'"], id="empty-dict"),
        pytest.param({"permission": "hide"}, ["missing key 'state'"], id="only-permission"),
        pytest.param({"state": "disable"}, ["missing key 'permission'"], id="only-state"),
        pytest.param(
            {"permission": "hide", "state": "disable", "other": "hide"}, ["unexpected key 'other'"], id="extra-key"
        ),
        pytest.param(
            {"permission": "Hide", "state": "disable"}, ["value for 'permission'", "got 'Hide'"], id="wrong-value"
        ),
        pytest.param(
            {"permission": ["hide"], "state": "disable"}, ["value for 'permission'", "got ['hide']"], id="list-value"
        ),
        pytest.param(
            MappingProxyType({"permission": "hide", "state": "disable"}), [_NOT_A_MODE_OR_DICT], id="mappingproxy"
        ),
        pytest.param(
            {UserString("permission"): "hide", "state": "disable"}, ["unexpected key", "UserString"], id="key-not-str"
        ),
        pytest.param(
            {"permission": UserString("disable"), "state": "disable"},
            ["value for 'permission'", "UserString"],
            id="value-not-str",
        ),
        pytest.param("", [_NOT_A_MODE_OR_DICT], id="empty-string"),
        pytest.param(UserString("disable"), [_NOT_A_MODE_OR_DICT, "UserString"], id="userstring"),
    ],
)
def test_e207_unreadable_mapping_names_the_problem(monkeypatch, value, fragments):
    # the message also carries the repr of the declared value, so each fragment is one the problem text writes
    monkeypatch.setattr(PublisherDeleteView, "cv_inaccessible_actions", value)
    messages = _e207_messages(PublisherDeleteView)
    assert len(messages) == 1
    for fragment in fragments:
        assert fragment in messages[0]


@pytest.mark.django_db
def test_button_data_holds_the_declared_mapping(client_user_publisher_view, publisher_penguin, monkeypatch):
    # the button data holds the declared object itself: no copy per rendered control
    mapping = {"permission": "hide", "state": "disable"}
    monkeypatch.setattr(PublisherDeleteView, "cv_inaccessible_actions", mapping)
    resp = client_user_publisher_view.get(
        reverse(cv_publisher.get_router_name("detail"), kwargs={"pk": publisher_penguin.pk})
    )
    view, request = resp.context["view"], resp.context["request"]
    delete_ctx = view.cv_get_context(key="delete", obj=publisher_penguin, user=request.user, request=request)
    update_ctx = view.cv_get_context(key="update", obj=publisher_penguin, user=request.user, request=request)
    assert delete_ctx["cv_inaccessible_actions"] is mapping
    assert update_ctx["cv_inaccessible_actions"] == "hide"
