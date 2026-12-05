"""Icon registry checks, including independent prefix and semantic-alias warnings."""

import pytest
from django.test import override_settings

from crud_views.checks import check_icons
from crud_views.lib.icons import Icon
from crud_views.lib.viewset import _REGISTRY, ViewSet
from tests.lib.helper.icons import HOST_LIBRARY
from tests.test1.app.models import Publisher


def ids(messages) -> list[str]:
    return [m.id for m in messages]


def test_default_config_has_no_icon_messages():
    assert check_icons() == []


@pytest.mark.parametrize("value", [Icon.VIEWSET_DEFAULT, Icon.NONE], ids=["default", "suppress"])
def test_public_icon_constants_pass_existing_checks(monkeypatch, value):
    from tests.test1.app.views import AuthorListView, cv_author

    monkeypatch.setattr(cv_author, "icon_header", value)
    monkeypatch.setattr(AuthorListView, "cv_icon_header", value)
    monkeypatch.setattr(AuthorListView, "cv_icon_action", value)
    with override_settings(CRUD_VIEWS_ICONS={"detail": value}):
        assert check_icons() == []


@pytest.mark.parametrize(
    "name",
    [
        "CRUD_VIEWS_ACTIONS_MENU_ICON",
        "CRUD_VIEWS_FILTER_ICON",
        "CRUD_VIEWS_OBJECT_DETAIL_ICONS_LIBRARY",
        "CRUD_VIEWS_OBJECT_DETAIL_ICONS_CLASS",
        "CRUD_VIEWS_OBJECT_DETAIL_ICONS_TYPE",
        "CRUD_VIEWS_OBJECT_DETAIL_ICONS_PREFIX",
        "CRUD_VIEWS_OBJECT_DETAIL_NAMED_ICONS",
    ],
)
def test_e350_removed_setting(name):
    with override_settings(**{name: "x"}):
        messages = check_icons()
    assert ids(messages) == ["crud_views.E350"]
    assert name in messages[0].msg


def test_e350_one_message_per_setting():
    with override_settings(CRUD_VIEWS_ACTIONS_MENU_ICON="x", CRUD_VIEWS_FILTER_ICON="y"):
        assert ids(check_icons()) == ["crud_views.E350", "crud_views.E350"]


def test_e350_hint_points_to_icons_setting():
    with override_settings(CRUD_VIEWS_FILTER_ICON="x"):
        assert 'CRUD_VIEWS_ICONS["filter"]' in check_icons()[0].hint


def test_e351_renderer_not_importable():
    with override_settings(CRUD_VIEWS_ICON_LIBRARIES={"xy": {"renderer": "no.such.module.render"}}):
        messages = check_icons()
    assert ids(messages) == ["crud_views.E351"]
    assert "no.such.module.render" in messages[0].msg


def test_e351_importable_renderer_ok():
    with override_settings(CRUD_VIEWS_ICON_LIBRARIES={"xy": {"renderer": "crud_views.lib.icons.font_renderer"}}):
        assert check_icons() == []


def test_w352_unregistered_prefix():
    with override_settings(CRUD_VIEWS_ICONS={"list": "zz:rows"}):
        messages = check_icons()
    assert ids(messages) == ["crud_views.W352"]
    assert "zz" in messages[0].msg


def test_w352_registered_prefix_ok():
    with override_settings(
        CRUD_VIEWS_ICON_LIBRARIES={"zz": {"renderer": "font", "class": "zz-{name}"}},
        CRUD_VIEWS_ICONS={"list": "zz:rows"},
    ):
        assert check_icons() == []


def test_w357_name_to_name():
    with override_settings(CRUD_VIEWS_ICONS={"list": "detail"}):
        messages = check_icons()
    assert ids(messages) == ["crud_views.W357"]
    assert "detail" in messages[0].msg


def test_icon_warning_conditions_are_independently_silenced():
    with override_settings(CRUD_VIEWS_ICONS={"list": "zz:rows", "create": "detail"}):
        messages = check_icons()
    assert [(m.id, m.level, m.msg, m.hint, m.obj) for m in messages] == [
        (
            "crud_views.W352",
            30,
            "Icon 'list' = 'zz:rows' uses unregistered library prefix 'zz'.",
            "Register the library in CRUD_VIEWS_ICON_LIBRARIES.",
            None,
        ),
        (
            "crud_views.W357",
            30,
            "Icon 'create' = 'detail' refers to another icon name; use 'prefix:name' or a raw class.",
            "Use a 'prefix:name' value or a raw CSS class.",
            None,
        ),
    ]
    for silenced, expected in (
        ([], [False, False]),
        (["crud_views.W352"], [True, False]),
        (["crud_views.W357"], [False, True]),
        (["crud_views.W352", "crud_views.W357"], [True, True]),
    ):
        with override_settings(SILENCED_SYSTEM_CHECKS=silenced):
            assert [message.is_silenced() for message in messages] == expected


def test_w352_raw_class_ok():
    with override_settings(CRUD_VIEWS_ICONS={"list": "fa-solid fa-list"}):
        assert check_icons() == []


def test_w353_viewset_and_view_attributes():
    from crud_views.lib.view import CrudView

    name = "icon_check_probe"
    viewset = ViewSet(model=Publisher, name=name, icon_header="xy:truck")
    try:

        class ProbeView(CrudView):
            cv_viewset = viewset
            cv_key = "probe"
            cv_path = "probe"
            cv_icon_action = "xy:eye"
            cv_icon_header = "fa-regular fa-eye"

        messages = [m for m in check_icons() if m.id == "crud_views.W353"]
        assert len(messages) == 2
        text = " ".join(m.msg for m in messages)
        assert name in text
        assert "icon_header" in text
        assert "cv_icon_action" in text
        assert "cv_icon_header" not in text
    finally:
        _REGISTRY.pop(name, None)


def test_e354_font_library_without_class():
    with override_settings(CRUD_VIEWS_ICON_LIBRARIES={"xy": {"renderer": "font"}}):
        messages = check_icons()
    assert ids(messages) == ["crud_views.E354"]
    assert "'xy'" in messages[0].msg


def test_e354_not_for_custom_renderer_or_with_class():
    libs = {"xy": {"renderer": "crud_views.lib.icons.font_renderer"}, "ab": {"renderer": "font", "class": "a-{name}"}}
    with override_settings(CRUD_VIEWS_ICON_LIBRARIES=libs):
        assert "crud_views.E354" not in ids(check_icons())


def test_e356_non_str_view_attributes():
    from crud_views.lib.view import CrudView

    name = "icon_check_probe_nonstr"
    viewset = ViewSet(model=Publisher, name=name)
    try:

        class ProbeView(CrudView):
            cv_viewset = viewset
            cv_key = "probe"
            cv_path = "probe"
            cv_icon_action = 5
            cv_icon_header = ("xy:eye",)

        messages = [m for m in check_icons() if m.id in ("crud_views.E356", "crud_views.W353")]
        assert ids(messages) == ["crud_views.E356", "crud_views.E356"]
        text = " ".join(m.msg for m in messages)
        assert "cv_icon_action" in text
        assert "cv_icon_header" in text
    finally:
        _REGISTRY.pop(name, None)


def test_e356_non_str_table_value():
    with override_settings(CRUD_VIEWS_ICONS={"list": 5}):
        messages = check_icons()
    assert ids(messages) == ["crud_views.E356"]
    assert "'list'" in messages[0].msg


def test_table_value_none_is_allowed():
    with override_settings(CRUD_VIEWS_ICONS={"filter-close": None}):
        assert check_icons() == []


def _boom(path):
    raise RuntimeError("boom")


def test_e355_library_config_not_a_dict():
    with override_settings(CRUD_VIEWS_ICON_LIBRARIES={"xy": "font"}):
        messages = check_icons()
    assert ids(messages) == ["crud_views.E355"]
    assert "'xy'" in messages[0].msg


def test_e355_renderer_not_callable():
    with override_settings(CRUD_VIEWS_ICON_LIBRARIES={"xy": {"renderer": None}}):
        assert ids(check_icons()) == ["crud_views.E355"]


def test_e355_via_register_icon_library(monkeypatch):
    from crud_views.lib import icons as icons_module

    monkeypatch.setattr(icons_module, "_THEME_LIBRARIES", {})
    icons_module.register_icon_library("xy", renderer=None)
    try:
        assert ids(check_icons()) == ["crud_views.E355"]
    finally:
        icons_module.reset_icon_cache()


@pytest.mark.parametrize("template", ["x-{} {name}", "x-{size} {name}", "x-{"])
def test_e354_class_not_a_format_string(template):
    with override_settings(CRUD_VIEWS_ICON_LIBRARIES={"xy": {"renderer": "font", "class": template}}):
        messages = check_icons()
    assert ids(messages) == ["crud_views.E354"]
    assert "format string" in messages[0].msg


def test_e351_renderer_import_raises_other_exception(monkeypatch):
    from crud_views.lib import icons as icons_module

    monkeypatch.setattr(icons_module, "import_string", _boom)
    with override_settings(CRUD_VIEWS_ICON_LIBRARIES={"xy": {"renderer": "some.module.render"}}):
        messages = check_icons()
    assert ids(messages) == ["crud_views.E351"]
    assert "RuntimeError: boom" in messages[0].msg


def test_e355_dotted_path_to_non_callable():
    """Pins the ruling: a dotted path that imports to a non-callable (os.sep is a str) is E355."""
    with override_settings(CRUD_VIEWS_ICON_LIBRARIES={"xy": {"renderer": "os.sep"}}):
        messages = check_icons()
    assert ids(messages) == ["crud_views.E355"]
    assert "callable" in messages[0].msg


def test_e354_non_str_class_names_the_type():
    with override_settings(CRUD_VIEWS_ICON_LIBRARIES={"xy": {"renderer": "font", "class": 5}}):
        messages = check_icons()
    assert ids(messages) == ["crud_views.E354"]
    assert "got int" in messages[0].msg


def test_e355_unknown_placement():
    libs = {"ui": {"renderer": "font", "class": "icon-{name}", "placement": "inline"}}
    with override_settings(CRUD_VIEWS_ICON_LIBRARIES=libs):
        messages = check_icons()
    assert ids(messages) == ["crud_views.E355"]
    assert "'inline'" in messages[0].msg


def test_e355_host_needs_font_renderer():
    libs = {"ui": {"renderer": "crud_views.lib.icons.font_renderer", "placement": "host"}}
    with override_settings(CRUD_VIEWS_ICON_LIBRARIES=libs):
        assert ids(check_icons()) == ["crud_views.E355"]


def test_e354_standalone_not_str():
    libs = {"ui": {"renderer": "font", "class": "icon-{name}", "placement": "host", "standalone": 5}}
    with override_settings(CRUD_VIEWS_ICON_LIBRARIES=libs):
        assert ids(check_icons()) == ["crud_views.E354"]


def test_e354_standalone_bad_placeholder():
    libs = {"ui": {"renderer": "font", "class": "icon-{name}", "placement": "host", "standalone": "icon {name}"}}
    with override_settings(CRUD_VIEWS_ICON_LIBRARIES=libs):
        messages = check_icons()
    assert ids(messages) == ["crud_views.E354"]
    assert "{name_class}" in messages[0].hint


def test_host_library_ok():
    with override_settings(CRUD_VIEWS_ICON_LIBRARIES=HOST_LIBRARY):
        assert check_icons() == []
