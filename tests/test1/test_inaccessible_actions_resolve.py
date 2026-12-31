"""#149: cv_resolve_action decides show / disable / hide from an action's button data."""

import logging
from copy import deepcopy
from types import MappingProxyType

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.template import Context, Template
from django.urls import reverse

from crud_views.lib.link_access import LinkAccess
from crud_views.lib.settings import crud_views_settings
from crud_views.lib.view import visibility
from crud_views.lib.view.visibility import cv_resolve_action
from crud_views.lib.views.manage import ManageView
from tests.test1.app.views import PublisherDeleteView, cv_publisher


def _ctx(access=True, enabled=True, mode="hide", **extra):
    return {
        "cv_key": "delete",
        "cv_url": "/x/1/delete/",
        "cv_access": access,
        "cv_action_enabled": enabled,
        "cv_inaccessible_actions": mode,
        **extra,
    }


@pytest.mark.parametrize("ctx", [None, {}])
def test_empty_hides(ctx):
    assert cv_resolve_action(ctx) is None


@pytest.mark.parametrize("mode", ["hide", "disable"])
def test_usable_is_shown_unchanged(mode):
    out = cv_resolve_action(_ctx(mode=mode))
    assert out["cv_disabled"] is False
    assert out["cv_url"] == "/x/1/delete/"
    assert "cv_disabled_reason" not in out


@pytest.mark.parametrize("access, enabled", [(False, True), (True, False), (False, False)])
def test_hide_mode_hides_unusable(access, enabled):
    assert cv_resolve_action(_ctx(access=access, enabled=enabled, mode="hide")) is None


@pytest.mark.parametrize(
    "access, enabled, reason",
    [(False, True, "permission"), (True, False, "state"), (False, False, "permission")],
)
def test_disable_mode_flags_unusable(access, enabled, reason):
    out = cv_resolve_action(_ctx(access=access, enabled=enabled, mode="disable"))
    assert out["cv_disabled"] is True
    assert out["cv_url"] is None
    assert out["cv_disabled_reason"] == reason
    assert out["cv_key"] == "delete"


def test_missing_mode_key_hides():
    ctx = _ctx(access=False)
    del ctx["cv_inaccessible_actions"]
    assert cv_resolve_action(ctx) is None


def test_access_must_be_exactly_true():
    # a truthy non-True value is not access (same rule as the old _context_button_visible)
    assert cv_resolve_action(_ctx(access="yes", mode="hide")) is None


def test_input_is_not_mutated():
    ctx = _ctx(access=False, mode="disable")
    before = dict(ctx)
    cv_resolve_action(ctx)
    assert ctx == before


@pytest.mark.parametrize("access, enabled", [(True, True), (False, True), (True, False)])
def test_resolve_is_idempotent(access, enabled):
    once = cv_resolve_action(_ctx(access=access, enabled=enabled, mode="disable"))
    assert cv_resolve_action(once) == once


def test_old_template_condition_still_hides_disabled_data():
    # a project template overridden before #149 keeps today's condition: it must render nothing
    out = cv_resolve_action(_ctx(access=False, mode="disable"))
    tpl = Template('{% if cv_action_enabled is not False and cv_access is True %}<a href="{{ cv_url }}">{% endif %}')
    assert tpl.render(Context(out)) == ""


# #494: a mapping names a mode for each refusal reason; resolver and CrudView.cv_get_inaccessible_action_mode agree

_VALID = [  # declared value, its mode for "permission", its mode for "state"
    ("hide", "hide", "hide"),
    ("disable", "disable", "disable"),
    ({"permission": "hide", "state": "hide"}, "hide", "hide"),
    ({"permission": "hide", "state": "disable"}, "hide", "disable"),
    ({"permission": "disable", "state": "hide"}, "disable", "hide"),
    ({"permission": "disable", "state": "disable"}, "disable", "disable"),
]
_VALID_IDS = ["hide", "disable", "map-hide-hide", "map-hide-disable", "map-disable-hide", "map-disable-disable"]

_INVALID_MODE = "not 'hide', 'disable' or a dict with the keys 'permission' and 'state'"
_UNREADABLE = [
    ("grey", _INVALID_MODE),
    ({}, "missing key 'permission'"),
    ({"permission": "hide"}, "missing key 'state'"),
    ({"permission": "hide", "state": "disable", "other": "hide"}, "unexpected key 'other'"),
    ({"permission": "Hide", "state": "disable"}, "value for 'permission' must be 'hide' or 'disable', got 'Hide'"),
    (42, _INVALID_MODE),
]
_UNREADABLE_IDS = ["unknown-string", "empty-dict", "only-permission", "extra-key", "wrong-value", "integer"]

_REFUSALS = [(False, True, "permission"), (True, False, "state")]  # cv_access, cv_action_enabled, refusal reason


class _DictSubclass(dict):
    pass


@pytest.mark.parametrize("declared, permission_mode, state_mode", _VALID, ids=_VALID_IDS)
@pytest.mark.parametrize("access, enabled, reason", [*_REFUSALS, (False, False, "permission")])
def test_mode_truth_table(monkeypatch, declared, permission_mode, state_mode, access, enabled, reason):
    expected = {"permission": permission_mode, "state": state_mode}[reason]
    out = cv_resolve_action(_ctx(access=access, enabled=enabled, mode=declared))
    if expected == "hide":
        assert out is None
    else:
        assert out is not None
        assert out["cv_disabled"] is True
        assert out["cv_url"] is None
        assert out["cv_disabled_reason"] == reason
    monkeypatch.setattr(PublisherDeleteView, "cv_inaccessible_actions", declared)
    assert PublisherDeleteView.cv_get_inaccessible_action_mode(reason) == expected


@pytest.mark.parametrize(
    "declared",
    [*(value for value, _, _ in _VALID), *(value for value, _ in _UNREADABLE)],
    ids=[*_VALID_IDS, *_UNREADABLE_IDS],
)
def test_usable_action_unchanged_for_any_declared_value(declared):
    # D-26: the declared value is looked at only when the action is refused, so a usable action cannot raise
    ctx = _ctx(mode=declared)
    assert cv_resolve_action(ctx) == {**ctx, "cv_disabled": False}


@pytest.mark.parametrize("strict", [True, False])
@pytest.mark.parametrize(
    "keys, prefix",
    [
        ({"cv_action_key": "ArchiveCopy", "cv_key": "delete"}, "cv_inaccessible_actions of action 'ArchiveCopy'"),
        ({"cv_key": "delete"}, "cv_inaccessible_actions of action 'delete'"),
        ({}, "cv_inaccessible_actions"),
    ],
    ids=["configured", "target", "keyless"],
)
def test_unreadable_action_owner(settings, caplog, strict, keys, prefix):
    settings.CRUD_VIEWS_STRICT = strict
    ctx = _ctx(access=False, mode="grey")
    del ctx["cv_key"]
    ctx.update(keys)
    message = f"{prefix}: {_INVALID_MODE}; got 'grey'"
    if strict:
        with pytest.raises(ImproperlyConfigured) as raised:
            cv_resolve_action(ctx)
        assert str(raised.value) == message
        assert not caplog.records
    else:
        assert cv_resolve_action(ctx) is None
        assert caplog.record_tuples == [(visibility.logger.name, logging.WARNING, f"{message}; using mode 'hide'")]


@pytest.mark.parametrize(
    "declared, problem",
    [*_UNREADABLE, (MappingProxyType({"permission": "hide", "state": "disable"}), _INVALID_MODE)],
    ids=[*_UNREADABLE_IDS, "mappingproxy"],
)
@pytest.mark.parametrize("access, enabled, reason", _REFUSALS)
def test_unreadable_value_raises_only_when_refused(monkeypatch, declared, problem, access, enabled, reason):
    detail = f"{problem}; got {declared!r}"
    assert cv_resolve_action(_ctx(mode=declared))["cv_disabled"] is False
    with pytest.raises(ImproperlyConfigured) as resolved:
        cv_resolve_action(_ctx(access=access, enabled=enabled, mode=declared))
    assert repr(declared) in str(resolved.value)
    assert str(resolved.value) == f"cv_inaccessible_actions of action 'delete': {detail}"
    # the checks cannot see what an override of the getter returns: the classmethod fails the same way
    monkeypatch.setattr(PublisherDeleteView, "cv_get_inaccessible_actions", classmethod(lambda cls: declared))
    with pytest.raises(ImproperlyConfigured) as asked:
        PublisherDeleteView.cv_get_inaccessible_action_mode(reason)
    assert repr(declared) in str(asked.value)
    assert str(asked.value) == f"cv_inaccessible_actions of view {PublisherDeleteView.__qualname__}: {detail}"
    # a dict subclass with both keys is a dict (D-19) and resolves like one
    subclass = _DictSubclass(permission="disable", state="disable")
    out = cv_resolve_action(_ctx(access=access, enabled=enabled, mode=subclass))
    assert out["cv_disabled_reason"] == reason
    monkeypatch.setattr(PublisherDeleteView, "cv_get_inaccessible_actions", classmethod(lambda cls: subclass))
    assert PublisherDeleteView.cv_get_inaccessible_action_mode(reason) == "disable"


@pytest.mark.parametrize("access, enabled, reason", _REFUSALS)
def test_unreadable_value_hides_and_warns_without_strict_mode(settings, monkeypatch, caplog, access, enabled, reason):
    # CRUD_VIEWS_STRICT off: no exception, the refused control is hidden and every refusal logs the value
    settings.CRUD_VIEWS_STRICT = False
    for _ in range(2):
        assert cv_resolve_action(_ctx(access=access, enabled=enabled, mode="grey")) is None
    monkeypatch.setattr(PublisherDeleteView, "cv_get_inaccessible_actions", classmethod(lambda cls: "grey"))
    assert PublisherDeleteView.cv_get_inaccessible_action_mode(reason) == "hide"
    records = [record for record in caplog.records if record.name == visibility.logger.name]
    assert len(records) == 3  # two resolved controls and one call of the method: nothing is remembered
    for record in records:
        assert record.levelname == "WARNING"
        assert repr("grey") in record.getMessage()
    detail = f"{_INVALID_MODE}; got 'grey'; using mode 'hide'"
    action_warning = f"cv_inaccessible_actions of action 'delete': {detail}"
    assert [record.getMessage() for record in records] == [
        action_warning,
        action_warning,
        f"cv_inaccessible_actions of view {PublisherDeleteView.__qualname__}: {detail}",
    ]


@pytest.mark.parametrize("access, enabled, reason", _REFUSALS)
def test_nothing_declared_hides(caplog, access, enabled, reason):
    missing = _ctx(access=access, enabled=enabled)
    del missing["cv_inaccessible_actions"]
    assert cv_resolve_action(missing) is None
    assert cv_resolve_action(_ctx(access=access, enabled=enabled, mode=None)) is None
    # nothing declared on the view or its ViewSet: the setting's default decides
    assert PublisherDeleteView.cv_get_inaccessible_action_mode(reason) == "hide"
    assert not caplog.records


@pytest.mark.parametrize(
    "reason",
    ["allowed", "", None, 1, LinkAccess.DENIED_PERMISSION],
    ids=["allowed", "empty-string", "none", "integer", "link-access-member"],
)
def test_unknown_reason_raises_value_error(monkeypatch, reason):
    def getter(cls):
        pytest.fail("the reason is checked before the declared value is looked at (D-17)")

    monkeypatch.setattr(PublisherDeleteView, "cv_get_inaccessible_actions", classmethod(getter))
    with pytest.raises(ValueError) as raised:
        PublisherDeleteView.cv_get_inaccessible_action_mode(reason)
    assert repr(reason) in str(raised.value)


@pytest.mark.parametrize(
    "access, enabled, outcome",
    [(True, True, "usable"), (True, False, "disabled"), (False, True, "hidden")],
    ids=["usable", "state-refused", "permission-refused"],
)
def test_resolution_is_idempotent_and_leaves_input_untouched(access, enabled, outcome):
    mapping = {"permission": "hide", "state": "disable"}
    ctx = _ctx(access=access, enabled=enabled, mode=mapping)
    ctx_before, mapping_before = deepcopy(ctx), deepcopy(mapping)
    once = cv_resolve_action(ctx)
    assert cv_resolve_action(once) == once
    assert ctx == ctx_before
    assert mapping == mapping_before
    if outcome == "hidden":
        assert once is None  # the hidden result has no key to read
    else:
        assert once["cv_disabled"] is (outcome == "disabled")
        assert once["cv_inaccessible_actions"] is mapping


def test_getter_returns_the_declared_value_itself(monkeypatch):
    mapping = {"permission": "hide", "state": "disable"}
    monkeypatch.setattr(PublisherDeleteView, "cv_inaccessible_actions", mapping)
    assert PublisherDeleteView.cv_get_inaccessible_actions() is mapping
    # an empty value is a declared value (D-18): the view's is returned although the ViewSet says "disable"
    monkeypatch.setattr(cv_publisher, "inaccessible_actions", "disable")
    for empty in ({}, ""):
        monkeypatch.setattr(PublisherDeleteView, "cv_inaccessible_actions", empty)
        assert PublisherDeleteView.cv_get_inaccessible_actions() is empty
    # and the ViewSet's is returned although the setting says "disable"
    monkeypatch.setattr(PublisherDeleteView, "cv_inaccessible_actions", None)
    monkeypatch.setattr(crud_views_settings, "inaccessible_actions", "disable")
    for empty in ({}, ""):
        monkeypatch.setattr(cv_publisher, "inaccessible_actions", empty)
        assert PublisherDeleteView.cv_get_inaccessible_actions() is empty


@pytest.mark.django_db
def test_getter_override_decides_both(client_user_publisher_view, publisher_penguin, monkeypatch):
    mapping = {"permission": "hide", "state": "disable"}
    monkeypatch.setattr(PublisherDeleteView, "cv_inaccessible_actions", "disable")
    monkeypatch.setattr(PublisherDeleteView, "cv_get_inaccessible_actions", classmethod(lambda cls: mapping))
    assert PublisherDeleteView.cv_get_inaccessible_action_mode("permission") == "hide"
    assert PublisherDeleteView.cv_get_inaccessible_action_mode("state") == "disable"
    resp = client_user_publisher_view.get(
        reverse(cv_publisher.get_router_name("detail"), kwargs={"pk": publisher_penguin.pk})
    )
    view, request = resp.context["view"], resp.context["request"]
    delete_ctx = view.cv_get_context(key="delete", obj=publisher_penguin, user=request.user, request=request)
    assert delete_ctx["cv_inaccessible_actions"] is mapping
    # ManageView overrides the getter: its own action stays hidden for both reasons under any setting
    monkeypatch.setattr(crud_views_settings, "inaccessible_actions", {"permission": "disable", "state": "disable"})
    assert ManageView.cv_get_inaccessible_action_mode("permission") == "hide"
    assert ManageView.cv_get_inaccessible_action_mode("state") == "hide"
