"""System checks crud_views.E360/E361/W362/E363/E364/E365 for the button class table."""

import pytest
from django.core.checks import Warning as DjangoWarning
from django.test import override_settings

from crud_views.checks import check_button_classes
from crud_views.lib import button_classes as bc
from crud_views.lib.button_classes import register_button_classes, reset_button_classes_cache


@pytest.fixture(autouse=True)
def _isolate_registry():
    snapshot = dict(bc._THEME_BUTTON_CLASSES)
    reset_button_classes_cache()
    yield
    bc._THEME_BUTTON_CLASSES.clear()
    bc._THEME_BUTTON_CLASSES.update(snapshot)
    reset_button_classes_cache()


def ids(messages) -> list[str]:
    return [m.id for m in messages]


def test_default_config_has_no_messages():
    assert check_button_classes() == []


@pytest.mark.parametrize("source", ["settings", "theme"])
@pytest.mark.parametrize("slot", ["wrapper", "identity", "nav", "item", "link", "link-active"])
@pytest.mark.parametrize("value", ["theme-navbar", "", None, 42])
def test_navbar_ordinary_keys_accept_classes_and_clear_invalid_values(source, slot, value):
    key = f"navbar:{slot}"
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={key: value} if source == "settings" else {}):
        if source == "theme":
            register_button_classes({key: value})
        assert ids(check_button_classes()) == (["crud_views.E361"] if value == 42 else [])
        assert bc.get_button_class("navbar", slot) == (value if isinstance(value, str) else "")
    assert "navbar" not in bc.VARIANT_LOCATIONS


@pytest.mark.parametrize("source", ["settings", "theme"])
@pytest.mark.parametrize("key", ["navbar:lnik", "navbar:link:icon"])
def test_navbar_typos_and_mode_suffixes_warn(source, key):
    assert ids(messages_for({key: "theme-navbar"}, source)) == ["crud_views.W362"]


@pytest.mark.parametrize("source", ["settings", "theme"])
@pytest.mark.parametrize(
    "slot", ["toolbar", "controls", "select-all", "checkbox", "actions", "card-cell", "card-select"]
)
@pytest.mark.parametrize("value", ["theme-bulk", "", None, 42])
def test_bulk_ordinary_keys_accept_classes_and_clear_invalid_values(source, slot, value):
    assert ids(messages_for({f"bulk:{slot}": value}, source)) == (["crud_views.E361"] if value == 42 else [])
    assert {"context", "list", "card", "bulk"} == bc.VARIANT_LOCATIONS
    assert {"submit", "cancel", "delete", "filter-submit", "filter-reset"} == bc.FORM_KINDS


@pytest.mark.parametrize("source", ["settings", "theme"])
@pytest.mark.parametrize("key", ["bulk:toolbarr", "bulk:checkbox:icon"])
def test_bulk_typos_and_mode_suffixes_warn(source, key):
    assert ids(messages_for({key: "theme-bulk"}, source)) == ["crud_views.W362"]


@pytest.mark.parametrize("source", ["settings", "theme"])
@pytest.mark.parametrize("width", range(1, 13))
@pytest.mark.parametrize("value", ["span-6", "", None, 42])
def test_column_utility_checks(source, width, value):
    key = f"form:column-{width}"
    assert ids(messages_for({key: value}, source)) == (["crud_views.E361"] if value == 42 else [])
    assert f"column-{width}" not in bc.FORM_KINDS


@pytest.mark.parametrize("source", ["settings", "theme"])
@pytest.mark.parametrize("width", range(1, 13))
@pytest.mark.parametrize("mode", ["icon", "text", "both"])
def test_column_utility_modes_warn(source, width, mode):
    assert ids(messages_for({f"form:column-{width}:{mode}": "span"}, source)) == ["crud_views.W362"]


@pytest.mark.parametrize("source", ["settings", "theme"])
@pytest.mark.parametrize("key", ["conditional:legend", "formset:legend"])
@pytest.mark.parametrize("value", ["theme-section-legend", ""])
def test_legend_keys_are_recognized(source, key, value):
    assert messages_for({key: value}, source) == []


@pytest.mark.parametrize("source", ["settings", "theme"])
@pytest.mark.parametrize("active", [True, False])
@pytest.mark.parametrize(
    "key,valid",
    [
        ("workflow:badge-info", True),
        ("workflow:history-wrapper", True),
        ("workflow:history-table", True),
        ("workflow:badge-purple", True),
        ("workflow:badge-icon-host", True),
        ("workflow:badge-container-single", True),
        ("workflow:badge-", False),
        ("workflow:badge-purple:icon", False),
        ("workflow:badge-pur ple", False),
        ("workflow:badge-purple\t", False),
        ("workflow:badge-\u00a0", False),
        ("workflow:badges-purple", False),
    ],
)
@pytest.mark.parametrize("value", [None, "", "literal {bad}", 42])
def test_workflow_badge_key_checks(source, active, key, valid, value):
    from django.conf import settings

    installed = (
        settings.INSTALLED_APPS
        if active
        else [app for app in settings.INSTALLED_APPS if not app.startswith("crud_views_workflow")]
    )
    with override_settings(INSTALLED_APPS=installed):
        messages = messages_for({key: value}, source)
        expected = [] if value is None or isinstance(value, str) else ["crud_views.E361"]
        if not (active and valid):
            expected.append("crud_views.W362")
        assert ids(messages) == expected


def test_optional_heading_keys_are_recognized():
    values = {
        f"heading-{location}:{slot}": "{name_class}" if slot == "icon-host" else "spacing"
        for location in ("page", "modal", "group")
        for slot in ("icon-host", "icon-inline")
    }
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES=values):
        assert check_button_classes() == []
    register_button_classes(values)
    assert check_button_classes() == []


@pytest.mark.parametrize(
    "key", ["heading:size-0", "heading:size-7", "heading-other:icon-host", "heading:icon-host:icon"]
)
def test_unknown_heading_keys_warn(key):
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={key: ""}):
        assert ids(check_button_classes()) == ["crud_views.W362"]


@pytest.mark.parametrize("key", ["heading:icon-host", "heading-page:icon-host", "heading-group:icon-host"])
@pytest.mark.parametrize("value,error", [("{bad}", "crud_views.E363"), (42, "crud_views.E361")])
def test_heading_host_validation(key, value, error):
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={key: value}):
        assert ids(check_button_classes()) == [error]


def test_form_submit_icon_key_reaches_checks_and_lookup():
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"form:submit:icon": "btn-form-submit-icon"}):
        assert check_button_classes() == []
        assert bc.get_button_class("form", "submit", "icon") == "btn-form-submit-icon"


def test_e360_removed_setting():
    with override_settings(CRUD_VIEWS_FILTER_RESET_BUTTON_CSS_CLASS="x"):
        messages = check_button_classes()
    assert ids(messages) == ["crud_views.E360"]
    assert "CRUD_VIEWS_FILTER_RESET_BUTTON_CSS_CLASS" in messages[0].msg
    assert "form:filter-reset" in messages[0].hint


def test_e361_non_str():
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"form:submit": 3}):
        messages = check_button_classes()
    assert ids(messages) == ["crud_views.E361"]
    assert "form:submit" in messages[0].msg


def test_none_is_valid():
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"form:submit": None}):
        assert check_button_classes() == []


def test_w362_unknown_key_in_settings():
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"form:sumbit": "btn"}):
        messages = check_button_classes()
    assert ids(messages) == ["crud_views.W362"]
    assert "form:sumbit" in messages[0].msg


def test_w362_unknown_key_in_theme():
    register_button_classes({"form:sumbit": "btn"})
    messages = check_button_classes()
    assert ids(messages) == ["crud_views.W362"]
    assert "form:sumbit" in messages[0].msg


@pytest.mark.parametrize("key", ["card:tertiary:icon", "context:primary:both", "list:danger:label"])
def test_w362_accepts_action_mode_keys(key):
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={key: "btn"}):
        assert check_button_classes() == []
    register_button_classes({key: "btn"})
    assert check_button_classes() == []


@pytest.mark.parametrize(
    "key",
    [
        "card:tertiary:iconn",
        "card:container:icon",
        "menu:item:both",
        "card:tertiary:icon:extra",
        "card:tertiary:",
        "context:active:icon",
        "card:flex:both",
        "list:hidden-label:icon",
        "context:flex",
    ],
)
def test_w362_rejects_bad_mode_shape(key):
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={key: "btn"}):
        messages = check_button_classes()
    assert ids(messages) == ["crud_views.W362"]
    assert key in messages[0].msg


def test_w362_names_the_bad_mode():
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"card:tertiary:iconn": "btn"}):
        (message,) = check_button_classes()
    assert "'iconn'" in message.msg
    assert "both" in message.hint
    assert "icon" in message.hint
    assert "label" in message.hint


def test_mode_key_non_str_is_e361_only():
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"card:tertiary:icon": 3}):
        assert ids(check_button_classes()) == ["crud_views.E361"]


FORM_KINDS = ("submit", "cancel", "delete", "filter-submit", "filter-reset")
MODES = ("icon", "both", "label")
VARIANTS = ("primary", "secondary", "tertiary", "danger")


def messages_for(classes, source):
    if source == "settings":
        with override_settings(CRUD_VIEWS_BUTTON_CLASSES=classes):
            return check_button_classes()
    register_button_classes(classes)
    return check_button_classes()


@pytest.mark.parametrize("source", ["theme", "settings"])
@pytest.mark.parametrize("key", ["alert:dismissible", "alert:close"])
@pytest.mark.parametrize("value", ["theme-class", "", None])
def test_alert_utilities_are_valid_without_label_modes(source, key, value):
    from crud_views.lib.view.button_data import LOCATIONS

    assert "alert" not in LOCATIONS
    assert messages_for({key: value}, source) == []


@pytest.mark.parametrize("source", ["theme", "settings"])
@pytest.mark.parametrize("key", ["alert:dismissible", "alert:close"])
@pytest.mark.parametrize("mode", MODES)
def test_alert_utilities_reject_mode_suffixes(source, key, mode):
    suffixed = f"{key}:{mode}"
    messages = messages_for({suffixed: "theme-class"}, source)
    assert ids(messages) == ["crud_views.W362"]
    assert suffixed in messages[0].msg


def test_class_key_vocabularies_are_finite_and_immutable():
    assert isinstance(bc.VARIANT_LOCATIONS, frozenset)
    assert {"context", "list", "card", "bulk"} == bc.VARIANT_LOCATIONS
    assert isinstance(bc.FORM_KINDS, frozenset)
    assert set(FORM_KINDS) == bc.FORM_KINDS


@pytest.mark.parametrize("source", ["settings", "theme"])
@pytest.mark.parametrize("kind", FORM_KINDS)
@pytest.mark.parametrize("mode", MODES)
def test_all_form_kind_modes_are_accepted_without_icons(source, kind, mode):
    assert messages_for({f"form:{kind}:{mode}": "btn-form-mode"}, source) == []


@pytest.mark.parametrize("source", ["settings", "theme"])
@pytest.mark.parametrize("kind", FORM_KINDS)
@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize("value", [None, ""])
def test_form_mode_none_and_empty_values_are_valid(source, kind, mode, value):
    assert messages_for({f"form:{kind}:{mode}": value}, source) == []


@pytest.mark.parametrize("source", ["settings", "theme"])
@pytest.mark.parametrize("location", ["context", "list", "card"])
@pytest.mark.parametrize("variant", VARIANTS)
@pytest.mark.parametrize("mode", MODES)
def test_all_action_variant_modes_remain_accepted(source, location, variant, mode):
    assert messages_for({f"{location}:{variant}:{mode}": "btn-action-mode"}, source) == []


@pytest.mark.parametrize("source", ["settings", "theme"])
@pytest.mark.parametrize(
    "key",
    [
        *(f"form:{variant}:icon" for variant in VARIANTS),
        "form:submitt:icon",
        "form:container:icon",
        "form:menu-toggle:icon",
        "form:active:icon",
        "form:hidden-label:icon",
        "form:icon-host:icon",
        "card:container:icon",
        "card:flex:both",
        "list:hidden-label:icon",
        "menu:item:both",
        "form",
        "form:",
        "form:submitt",
        "form::icon",
        ":submit:icon",
        "form:submit:icon:extra",
        "Form:submit:icon",
        "form:Submit:icon",
        " form:submit:icon",
        "form:submit :icon",
        3,
        None,
        ("form", "submit", "icon"),
    ],
)
def test_unknown_shapes_retain_exact_warning(source, key):
    (message,) = messages_for({key: "btn"}, source)
    assert type(message) is DjangoWarning
    assert message.id == "crud_views.W362"
    assert message.msg == f"Button class {key!r} is not a known key (typo?)."
    assert message.hint == "See the buttons documentation page for the list of keys."


@pytest.mark.parametrize("source", ["settings", "theme"])
@pytest.mark.parametrize("kind", FORM_KINDS)
@pytest.mark.parametrize("mode", ["iconn", "", "Icon", "icon "])
def test_known_form_kind_with_bad_mode_retains_exact_warning(source, kind, mode):
    key = f"form:{kind}:{mode}"
    (message,) = messages_for({key: "btn"}, source)
    assert type(message) is DjangoWarning
    assert message.id == "crud_views.W362"
    assert message.msg == f"Button class {key!r} has an unknown label mode {mode!r}."
    assert message.hint == "Use one of ['both', 'icon', 'label']."


@pytest.mark.parametrize("source", ["settings", "theme"])
@pytest.mark.parametrize("kind", FORM_KINDS)
def test_valid_form_mode_bad_value_is_e361_only(source, kind):
    assert ids(messages_for({f"form:{kind}:icon": 3}, source)) == ["crud_views.E361"]


@pytest.mark.parametrize("configured", [None, {}])
def test_none_or_empty_settings_add_no_overrides(configured):
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES=configured):
        assert bc.get_button_classes() == bc._get_default_button_classes()
        assert check_button_classes() == []


@pytest.mark.parametrize("source", ["settings", "theme"])
@pytest.mark.parametrize("reverse", [False, True])
def test_unknown_mode_hint_is_sorted_independently_of_registration(source, reverse):
    modes = reversed(MODES) if reverse else MODES
    classes = {f"form:submit:{mode}": "btn" for mode in modes}
    classes["form:submit:iconn"] = "btn"
    (message,) = messages_for(classes, source)
    assert message.hint == "Use one of ['both', 'icon', 'label']."


@pytest.mark.parametrize("source", ["settings", "theme"])
def test_future_button_data_locations_cannot_widen_class_key_grammar(monkeypatch, source):
    from crud_views.lib.view import button_data

    monkeypatch.setattr(button_data, "LOCATIONS", button_data.LOCATIONS | {"form", "test-location"})
    invalid = [f"{location}:{variant}:icon" for location in ("form", "test-location") for variant in VARIANTS]
    valid = [f"form:{kind}:{mode}" for kind in FORM_KINDS for mode in MODES]
    valid += [
        f"{location}:{variant}:{mode}"
        for location in ("context", "list", "card")
        for variant in VARIANTS
        for mode in MODES
    ]
    messages = messages_for(dict.fromkeys([*invalid, *valid], "btn"), source)
    assert len(messages) == len(invalid)
    for key, message in zip(invalid, messages, strict=True):
        assert type(message) is DjangoWarning
        assert message.id == "crud_views.W362"
        assert message.msg == f"Button class {key!r} is not a known key (typo?)."
        assert message.hint == "See the buttons documentation page for the list of keys."


@pytest.mark.parametrize("key", [3, None, ("card", "tertiary")])
def test_w362_non_str_key_warns_instead_of_raising(key):
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={key: "btn"}):
        messages = check_button_classes()
    assert ids(messages) == ["crud_views.W362"]


def test_e363_icon_host_bad_placeholder():
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"list:icon-host": "{name}"}):
        messages = check_button_classes()
    assert ids(messages) == ["crud_views.E363"]
    assert "'list:icon-host'" in messages[0].msg


def test_icon_host_none_and_base_are_valid():
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"list:icon-host": None, "card:icon-host": "icon {name_class}"}):
        assert check_button_classes() == []


def test_e364_container_single_bad_value():
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"list:container-single": "naked"}):
        messages = check_button_classes()
    assert ids(messages) == ["crud_views.E364"]
    assert "'list:container-single'" in messages[0].msg
    assert "bare" in messages[0].hint
    assert "container" in messages[0].hint


def test_container_keys_valid_no_messages():
    register_button_classes(
        {
            "context:container-list": "",
            "context:container-item": "li",
            "context:container-single": "bare",
            "card:container-single": None,
        }
    )
    assert check_button_classes() == []


# --- crud_views.E365: the form:cancel-tag value (Phase 6.1, D-01/D-02/D-03/D-12/D-13) ---------------------------


@pytest.mark.parametrize("source", ["settings", "theme"])
@pytest.mark.parametrize("value", ["button", "a", None])
def test_cancel_tag_valid_values_have_no_messages(source, value):
    assert messages_for({"form:cancel-tag": value}, source) == []


@pytest.mark.parametrize("source", ["settings", "theme"])
@pytest.mark.parametrize("value", ["", " ", " a", "a ", "A", "Button", "BUTTON", "link", "anchor", "btn btn-link"])
def test_e365_cancel_tag_invalid_string(source, value):
    (message,) = messages_for({"form:cancel-tag": value}, source)
    assert message.id == "crud_views.E365"
    assert message.level == 40  # an Error
    assert message.msg == f"Button class 'form:cancel-tag' = {value!r} is not a form button tag."
    assert "'button'" in message.hint
    assert "'a'" in message.hint
    assert "None" in message.hint


@pytest.mark.parametrize("source", ["settings", "theme"])
@pytest.mark.parametrize("value", [0, 1, True, False, ["a"], {"a": 1}, b"a"], ids=repr)
def test_cancel_tag_non_str_is_e361_only(source, value):
    assert ids(messages_for({"form:cancel-tag": value}, source)) == ["crud_views.E361"]


def test_project_cancel_tag_error_wins_over_a_valid_theme_value_and_vice_versa():
    register_button_classes({"form:cancel-tag": "a"})
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"form:cancel-tag": "link"}):
        assert ids(check_button_classes()) == ["crud_views.E365"]
    register_button_classes({"form:cancel-tag": "link"})
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"form:cancel-tag": "button"}):
        assert check_button_classes() == []


def _registered_button_class_ids() -> list[str]:
    from django.core.checks import run_checks

    return [m.id for m in run_checks(tags=["crud_views"]) if m.id.startswith("crud_views.E36")]


@pytest.mark.parametrize("value,check_id", [("link", "crud_views.E365"), (3, "crud_views.E361")])
@pytest.mark.parametrize("explicit", ["button", "a"])
def test_cancel_tag_errors_surface_although_an_explicit_tag_renders(value, check_id, explicit):
    """D-12: a valid explicit tag renders despite the invalid table value; the registered check still reports it."""
    from crispy_forms.bootstrap import FormActions
    from crispy_forms.helper import FormHelper
    from crispy_forms.layout import Layout
    from django import forms
    from django.template import Context, Template

    from crud_views.lib.crispy import Button

    helper = FormHelper()
    helper.form_tag = False
    helper.layout = Layout(FormActions(Button("reset", "Back", tag=explicit, data_cv_cancel_url="/b/")))
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"form:cancel-tag": value}, CRUD_VIEWS_STRICT=True):
        markup = Template("{% load crispy_forms_tags %}{% crispy form helper %}").render(
            Context({"form": forms.Form(), "helper": helper})
        )
        assert f"<{explicit} " in markup
        assert _registered_button_class_ids() == [check_id]
    assert _registered_button_class_ids() == []


@pytest.mark.parametrize("source", ["settings", "theme"])
def test_w362_accepts_the_exact_cancel_tag_key(source):
    assert messages_for({"form:cancel-tag": "a"}, source) == []


@pytest.mark.parametrize("source", ["settings", "theme"])
@pytest.mark.parametrize(
    "key",
    [
        "form:cancel-tag:icon",
        "form:cancel-tag:both",
        "form:cancel-tag:label",
        "form:cancel-tag:a",
        "form:cancel-tags",
        "form:cancel_tag",
        "form:cancle-tag",
        "form:submit-tag",
        "form:delete-tag",
        "form:filter-reset-tag",
        "form:cancel-tag ",
        "Form:cancel-tag",
        "list:cancel-tag",
        "context:cancel-tag",
        "formset:cancel-tag",
    ],
)
def test_w362_rejects_cancel_tag_neighbours(source, key):
    (message,) = messages_for({key: "a"}, source)
    assert type(message) is DjangoWarning
    assert message.id == "crud_views.W362"
    assert message.msg == f"Button class {key!r} is not a known key (typo?)."


@pytest.mark.parametrize("source", ["settings", "theme"])
@pytest.mark.parametrize("mode", ["tag", "a", "button"])
def test_w362_cancel_kind_with_a_tag_mode_names_the_bad_mode(source, mode):
    key = f"form:cancel:{mode}"
    (message,) = messages_for({key: "a"}, source)
    assert message.id == "crud_views.W362"
    assert message.msg == f"Button class {key!r} has an unknown label mode {mode!r}."


def test_cancel_tag_does_not_widen_the_form_kind_grammar():
    assert "cancel-tag" not in bc.FORM_KINDS
    assert bc._action_key_parts("form:cancel-tag") is None
    assert bc._action_key_parts("form:cancel-tag:icon") is None
