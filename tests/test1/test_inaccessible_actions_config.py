"""#149: CRUD_VIEWS_INACCESSIBLE_ACTIONS setting, ViewSet.inaccessible_actions, CrudView.cv_inaccessible_actions."""

from collections import UserString
from enum import Enum, StrEnum
from types import MappingProxyType

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.urls import reverse
from pydantic import ValidationError

from crud_views.lib import check
from crud_views.lib.settings import CrudViewsSettings, crud_views_settings
from crud_views.lib.viewset import _REGISTRY, _REGISTRY_LOCK, ViewSet
from tests.test1.app.models import Publisher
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


# #494: the mapping on the ViewSet


@pytest.fixture
def restore_viewset_registry():
    # a ViewSet that is constructed registers its name and its manage view; the vocabulary cache counts the views
    with _REGISTRY_LOCK:
        registry = dict(_REGISTRY)
    vocabulary = dict(check._VOCAB_CACHE)
    yield
    with _REGISTRY_LOCK:
        _REGISTRY.clear()
        _REGISTRY.update(registry)
    check._VOCAB_CACHE.clear()
    check._VOCAB_CACHE.update(vocabulary)


class _ModeDict494(dict):
    pass


class _ModeStrEnum494(StrEnum):
    HIDE = "hide"
    DISABLE = "disable"


class _ModeStrMixin494(str, Enum):  # noqa: UP042 - the Enum with a str mixin is the type under test
    HIDE = "hide"
    DISABLE = "disable"


class _ModeStr494(str):
    pass


@pytest.mark.parametrize(
    "name, value",
    [
        pytest.param("hide_hide", {"permission": "hide", "state": "hide"}, id="hide-hide"),
        pytest.param("hide_disable", {"permission": "hide", "state": "disable"}, id="hide-disable"),
        pytest.param("disable_hide", {"permission": "disable", "state": "hide"}, id="disable-hide"),
        pytest.param("disable_disable", {"permission": "disable", "state": "disable"}, id="disable-disable"),
        pytest.param("state_first", {"state": "disable", "permission": "hide"}, id="state-first"),
        pytest.param("subclass", _ModeDict494(permission="hide", state="disable"), id="dict-subclass"),
        pytest.param("none", None, id="none"),
        pytest.param("hide", "hide", id="hide"),
        pytest.param("disable", "disable", id="disable"),
    ],
)
def test_viewset_mapping_keeps_identity(restore_viewset_registry, name, value):
    viewset = ViewSet(model=Publisher, name=f"publisher_identity_{name}_494", inaccessible_actions=value)
    assert viewset.inaccessible_actions == value
    if isinstance(value, dict):
        # the declared object: not a copy, and a subclass is not turned into a plain dict
        assert viewset.inaccessible_actions is value


@pytest.mark.parametrize(
    "name, value, mode",
    [
        pytest.param("strenum_hide", _ModeStrEnum494.HIDE, "hide", id="strenum-hide"),
        pytest.param("strenum_disable", _ModeStrEnum494.DISABLE, "disable", id="strenum-disable"),
        pytest.param("mixin_hide", _ModeStrMixin494.HIDE, "hide", id="str-mixin-hide"),
        pytest.param("mixin_disable", _ModeStrMixin494.DISABLE, "disable", id="str-mixin-disable"),
        pytest.param("subclass_hide", _ModeStr494("hide"), "hide", id="str-subclass-hide"),
        pytest.param("subclass_disable", _ModeStr494("disable"), "disable", id="str-subclass-disable"),
        pytest.param("plain_hide", "hide", "hide", id="str-hide"),
        pytest.param("plain_disable", "disable", "disable", id="str-disable"),
    ],
)
def test_viewset_string_is_held_as_plain_str(restore_viewset_registry, name, value, mode):
    # the manage row prints the repr of the held value and the export projects exact str only
    viewset = ViewSet(model=Publisher, name=f"publisher_plain_{name}_494", inaccessible_actions=value)
    assert viewset.inaccessible_actions == mode
    # not isinstance: a StrEnum member passes that as well
    assert type(viewset.inaccessible_actions) is str


@pytest.mark.parametrize(
    "name, value, fragments",
    [
        pytest.param("empty", {}, ["missing key 'permission'"], id="empty-dict"),
        pytest.param("only_state", {"state": "disable"}, ["missing key 'permission'"], id="only-state"),
        pytest.param(
            "extra",
            {"permission": "hide", "state": "disable", "other": "hide"},
            ["unexpected key 'other'"],
            id="extra-key",
        ),
        pytest.param(
            "wrong_value",
            {"permission": "Hide", "state": "disable"},
            ["value for 'permission'", "got 'Hide'"],
            id="wrong-value",
        ),
        pytest.param(
            "list_value",
            {"permission": ["hide"], "state": "disable"},
            ["value for 'permission'", f"got {['hide']!r}"],
            id="list-value",
        ),
        pytest.param(
            "key_1", {"permission": "hide", "state": "disable", 1: "hide"}, ["unexpected key 1"], id="key-not-str"
        ),
        pytest.param(
            "userstring_key",
            {UserString("permission"): "hide", "state": "disable"},
            ["unexpected key", "UserString"],
            id="key-userstring",
        ),
        pytest.param(
            "proxy",
            MappingProxyType({"permission": "hide", "state": "disable"}),
            [_NOT_A_MODE_OR_DICT],
            id="mappingproxy",
        ),
        pytest.param("empty_string", "", [_NOT_A_MODE_OR_DICT], id="empty-string"),
        pytest.param("int", 1, [_NOT_A_MODE_OR_DICT], id="int"),
    ],
)
def test_viewset_rejects_unreadable_mapping(restore_viewset_registry, name, value, fragments):
    with pytest.raises(ValidationError) as caught:
        ViewSet(model=Publisher, name=f"publisher_unreadable_{name}_494", inaccessible_actions=value)
    errors = caught.value.errors()
    assert [error["loc"] for error in errors] == [("inaccessible_actions",)]
    # not str(exc): that text also prints the input value, which holds every key and value
    for fragment in fragments:
        assert fragment in errors[0]["msg"]


def _modes(view_cls) -> dict[str, str]:
    return {reason: view_cls.cv_get_inaccessible_action_mode(reason) for reason in ("permission", "state")}


def _declare(monkeypatch, *, view=None, viewset=None, setting="hide"):
    monkeypatch.setattr(PublisherDeleteView, "cv_inaccessible_actions", view)
    monkeypatch.setattr(cv_publisher, "inaccessible_actions", viewset)
    monkeypatch.setattr(crud_views_settings, "inaccessible_actions", setting)


@pytest.mark.parametrize(
    "mapping",
    [{"permission": "hide", "state": "disable"}, {"state": "disable", "permission": "hide"}],
    ids=["permission-first", "state-first"],
)
def test_viewset_mapping_resolves_by_reason(monkeypatch, mapping):
    _declare(monkeypatch, viewset=mapping)
    assert PublisherDeleteView.cv_get_inaccessible_actions() is mapping
    assert _modes(PublisherDeleteView) == {"permission": "hide", "state": "disable"}


def test_higher_layer_replaces_lower_whole(monkeypatch):
    hide_disable = {"permission": "hide", "state": "disable"}
    disable_hide = {"permission": "disable", "state": "hide"}

    # a string on the view beats a mapping on the ViewSet
    _declare(monkeypatch, view="disable", viewset=hide_disable)
    assert PublisherDeleteView.cv_get_inaccessible_actions() == "disable"
    assert _modes(PublisherDeleteView) == {"permission": "disable", "state": "disable"}

    # a mapping on the view beats a string on the ViewSet
    _declare(monkeypatch, view=hide_disable, viewset="disable")
    assert PublisherDeleteView.cv_get_inaccessible_actions() is hide_disable
    assert _modes(PublisherDeleteView) == {"permission": "hide", "state": "disable"}

    # a mapping on the ViewSet beats a mapping on the setting and takes no key from it
    _declare(monkeypatch, viewset=hide_disable, setting=disable_hide)
    assert PublisherDeleteView.cv_get_inaccessible_actions() is hide_disable
    assert _modes(PublisherDeleteView) == {"permission": "hide", "state": "disable"}

    # a partial mapping on the view is not completed from the ViewSet below it
    partial = {"permission": "hide"}
    _declare(monkeypatch, view=partial, viewset=disable_hide)
    assert PublisherDeleteView.cv_get_inaccessible_actions() is partial
    assert "viewset.E207" in _check_ids(PublisherDeleteView)
    with pytest.raises(ImproperlyConfigured, match="missing key 'state'"):
        PublisherDeleteView.cv_get_inaccessible_action_mode("state")


# #494: the mapping on the setting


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
def test_mapping_setting_has_no_messages(value):
    assert CrudViewsSettings(inaccessible_actions=value).check_messages == []


@pytest.mark.parametrize(
    "value, fragments",
    [
        pytest.param({}, ["missing key 'permission'"], id="empty-dict"),
        pytest.param({"permission": "hide"}, ["missing key 'state'"], id="only-permission"),
        pytest.param(
            {"permission": "hide", "state": "disable", "other": "hide"}, ["unexpected key 'other'"], id="extra-key"
        ),
        pytest.param(
            {"permission": "Hide", "state": "disable"}, ["value for 'permission'", "got 'Hide'"], id="wrong-value"
        ),
        pytest.param(
            MappingProxyType({"permission": "hide", "state": "disable"}), [_NOT_A_MODE_OR_DICT], id="mappingproxy"
        ),
        pytest.param(None, [_NOT_A_MODE_OR_DICT], id="none"),
    ],
)
def test_unreadable_mapping_setting_reported_e104(value, fragments):
    # the message also holds the repr of the whole setting, so a bare key or value is not asserted
    messages = CrudViewsSettings(inaccessible_actions=value).check_messages
    assert [m.id for m in messages] == ["crud_views.E104"]
    assert "CRUD_VIEWS_INACCESSIBLE_ACTIONS" in messages[0].msg
    for fragment in fragments:
        assert fragment in messages[0].msg


def test_mapping_setting_resolves_by_reason(monkeypatch):
    mapping = {"permission": "disable", "state": "hide"}
    _declare(monkeypatch, setting=mapping)
    assert PublisherDeleteView.cv_get_inaccessible_actions() is mapping
    assert _modes(PublisherDeleteView) == {"permission": "disable", "state": "hide"}


def test_setting_default_path_keeps_the_declared_object(settings):
    # no constructor argument: the field default reads the Django setting when the settings object is built
    assert CrudViewsSettings().inaccessible_actions == "hide"

    mapping = {"permission": "hide", "state": "disable"}
    settings.CRUD_VIEWS_INACCESSIBLE_ACTIONS = mapping
    built = CrudViewsSettings()
    assert built.inaccessible_actions is mapping
    assert built.check_messages == []

    proxy = MappingProxyType({"permission": "hide", "state": "disable"})
    settings.CRUD_VIEWS_INACCESSIBLE_ACTIONS = proxy
    built = CrudViewsSettings()
    assert built.inaccessible_actions is proxy
    messages = built.check_messages
    assert [m.id for m in messages] == ["crud_views.E104"]
    assert "CRUD_VIEWS_INACCESSIBLE_ACTIONS" in messages[0].msg

    settings.CRUD_VIEWS_INACCESSIBLE_ACTIONS = {"permission": "hide"}
    assert [m.id for m in CrudViewsSettings().check_messages] == ["crud_views.E104"]


@pytest.mark.parametrize(
    "source",
    [
        pytest.param('{"permission": "hide", "state": "disable"}', id="dict"),
        pytest.param('types.MappingProxyType({"permission": "hide", "state": "disable"})', id="proxy"),
    ],
)
def test_mapping_setting_survives_first_import(source):
    import os
    import subprocess
    import sys
    from pathlib import Path

    env = os.environ.copy()
    env.pop("DJANGO_SETTINGS_MODULE", None)
    env["PYTHONPATH"] = str(Path(__file__).resolve().parents[2] / "src")
    # the child builds the value itself from source text; it does not call check_messages, which needs the app registry
    code = f"""
import types
from django.conf import settings
value = {source}
settings.configure(SECRET_KEY="isolated-inaccessible-actions", CRUD_VIEWS_INACCESSIBLE_ACTIONS=value)
assert settings.CRUD_VIEWS_INACCESSIBLE_ACTIONS is value
from crud_views.lib.settings import crud_views_settings
assert crud_views_settings.inaccessible_actions is settings.CRUD_VIEWS_INACCESSIBLE_ACTIONS
"""
    result = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
