"""
Audit task 2.4 (M9): settings validation must produce clear, idempotent
check messages — a missing CRUD_VIEWS_EXTENDS names the setting instead of
crashing on get_template(None), an invalid CRUD_VIEWS_MANAGE_VIEWS_ENABLED
value is reported, and repeated check runs do not accumulate duplicates.
"""

from copy import deepcopy

import pytest
from django.core.checks import Error
from django.core.checks import Warning as CheckWarning
from django.template import Library, TemplateSyntaxError
from django.test import override_settings

from crud_views.lib.settings import CrudViewsSettings, crud_views_settings


def _layout_templates(settings, sources):
    templates = deepcopy(settings.TEMPLATES)
    templates[0]["APP_DIRS"] = False
    templates[0]["OPTIONS"]["loaders"] = [
        ("django.template.loaders.locmem.Loader", sources),
        "django.template.loaders.app_directories.Loader",
    ]
    return templates


def test_layout_without_cv_content_warns(settings):
    with override_settings(TEMPLATES=_layout_templates(settings, {"layout.html": "{% block content %}{% endblock %}"})):
        configured = CrudViewsSettings(extends="layout.html")
        messages = configured.check_messages
        assert messages == configured.check_messages
    assert len(messages) == 1
    warning = messages[0]
    assert isinstance(warning, CheckWarning)
    assert warning.id == "crud_views.W111"
    assert "CRUD_VIEWS_EXTENDS" in warning.msg and "cv_content" in warning.msg and "empty" in warning.msg
    for block in ("cv_content", "cv_filter", "cv_header", "cv_context", "cv_paragraph", "cv_breadcrumb", "cv_navbar"):
        assert block in warning.hint
    assert "docs/reference/templates.md" in warning.hint


def test_layout_inherits_cv_content(settings):
    sources = {"layout.html": '{% extends "parent.html" %}', "parent.html": "{% block cv_content %}{% endblock %}"}
    with override_settings(TEMPLATES=_layout_templates(settings, sources)):
        assert CrudViewsSettings(extends="layout.html").check_messages == []


def test_w111_reaches_registered_system_check(settings, monkeypatch):
    from crud_views.checks import check_viewsets

    with override_settings(TEMPLATES=_layout_templates(settings, {"layout.html": "{% block content %}{% endblock %}"})):
        monkeypatch.setattr(crud_views_settings, "extends", "layout.html")
        warnings = [message for message in check_viewsets() if message.id == "crud_views.W111"]
    assert len(warnings) == 1
    assert isinstance(warnings[0], CheckWarning)


@pytest.mark.parametrize(
    "sources, warns",
    [
        ({"layout.html": "Plain HTML"}, True),
        ({"layout.html": ""}, True),
        ({"layout.html": "{% block cv_content %}{% endblock %}"}, False),
        ({"layout.html": "{% if show %}{% block cv_content %}{% endblock %}{% endif %}"}, False),
        (
            {
                "layout.html": '{% extends "middle.html" %}',
                "middle.html": '{% extends "base.html" %}',
                "base.html": "{% block cv_content %}{% endblock %}",
            },
            False,
        ),
        (
            {
                "layout.html": '{% extends "middle.html" %}',
                "middle.html": '{% extends "base.html" %}',
                "base.html": "{% block content %}{% endblock %}",
            },
            True,
        ),
        (
            {
                "layout.html": '{% extends "crud_views_tabler/page.html" %}',
                "crud_views_tabler/page.html": "{% block cv_content %}{% endblock %}",
            },
            False,
        ),
        (
            {
                "layout.html": '{% extends "crud_views_coreui/page.html" %}',
                "crud_views_coreui/page.html": "{% block cv_content %}{% endblock %}",
            },
            False,
        ),
        ({"layout.html": "{% extends parent %}"}, False),
        ({"layout.html": "{% extends 7 %}"}, False),
        ({"layout.html": '{% extends "" %}'}, False),
        ({"layout.html": '{% extends "parent.html" %}', "parent.html": '{% extends "" %}'}, False),
        ({"layout.html": '{% extends "missing.html" %}'}, False),
        ({"layout.html": '{% extends "invalid.html" %}', "invalid.html": "{% invalid %}"}, False),
        ({"layout.html": '{% extends "layout.html" %}'}, False),
        ({"layout.html": '{% extends "other.html" %}', "other.html": '{% extends "layout.html" %}'}, False),
        (
            {"layout.html": '{% include "included.html" %}', "included.html": "{% block cv_content %}{% endblock %}"},
            True,
        ),
        ({"layout.html": "{# {% block cv_content %}{% endblock %} #}"}, True),
        ({"layout.html": "{% comment %}{% block cv_content %}{% endblock %}{% endcomment %}"}, True),
        ({"layout.html": "cv_content"}, True),
    ],
    ids=[
        "plain",
        "empty",
        "direct",
        "nested",
        "deep-parent",
        "absent-chain",
        "tabler",
        "coreui",
        "dynamic",
        "non-string",
        "empty-parent",
        "empty-ancestor-parent",
        "missing-ancestor",
        "invalid-ancestor",
        "self-cycle",
        "two-template-cycle",
        "include-only",
        "inline-comment",
        "comment-block",
        "text-only",
    ],
)
def test_layout_content_inheritance_matrix(settings, sources, warns):
    with override_settings(TEMPLATES=_layout_templates(settings, sources)):
        configured = CrudViewsSettings(extends="layout.html")
        messages = configured.check_messages
        assert messages == configured.check_messages
    assert [message.id for message in messages] == (["crud_views.W111"] if warns else [])
    if warns:
        assert isinstance(messages[0], CheckWarning)


register = Library()


@register.filter
def forbidden_parent_filter(value):
    pytest.fail("The layout check must not evaluate an application filter")


def test_filtered_parent_is_not_evaluated(settings):
    templates = _layout_templates(
        settings,
        {
            "layout.html": '{% extends "parent.html"|forbidden_parent_filter %}',
            "parent.html": "No content block",
        },
    )
    templates[0]["OPTIONS"]["builtins"] = [__name__]
    with override_settings(TEMPLATES=templates):
        assert CrudViewsSettings(extends="layout.html").check_messages == []


def test_non_django_backend_is_not_inspected(monkeypatch):
    class OtherBackendTemplate:
        @property
        def template(self):
            pytest.fail("A non-Django backend must not be inspected")

    monkeypatch.setattr("crud_views.lib.settings.get_template", lambda name: OtherBackendTemplate())
    assert CrudViewsSettings(extends="layout.html").check_messages == []


def test_relative_literal_parent(settings):
    templates = _layout_templates(
        settings,
        {
            "project/layout.html": '{% extends "./base.html" %}',
            "project/base.html": "{% block cv_content %}{% endblock %}",
        },
    )
    with override_settings(TEMPLATES=templates):
        assert CrudViewsSettings(extends="project/layout.html").check_messages == []


def test_same_name_inheritance_uses_next_loader_origin(settings):
    templates = _layout_templates(settings, {"layout.html": '{% extends "layout.html" %}'})
    templates[0]["OPTIONS"]["loaders"].insert(
        1, ("django.template.loaders.locmem.Loader", {"layout.html": "{% block cv_content %}{% endblock %}"})
    )
    with override_settings(TEMPLATES=templates):
        configured = CrudViewsSettings(extends="layout.html")
        assert configured.check_messages == configured.check_messages == []


@pytest.mark.parametrize("selected_has_content", [True, False])
def test_inherited_parent_stays_in_selected_engine(settings, selected_has_content):
    present, absent = "{% block cv_content %}{% endblock %}", "No content block"
    first = _layout_templates(settings, {"parent.html": absent if selected_has_content else present})[0]
    first["NAME"] = "other"
    selected = _layout_templates(
        settings,
        {"layout.html": '{% extends "parent.html" %}', "parent.html": present if selected_has_content else absent},
    )[0]
    selected["NAME"] = "selected"
    with override_settings(TEMPLATES=[first, selected]):
        messages = CrudViewsSettings(extends="layout.html").check_messages
    assert [message.id for message in messages] == ([] if selected_has_content else ["crud_views.W111"])


@pytest.mark.parametrize("name", [None, "", "does-not-exist.html"])
def test_initial_layout_load_preserves_e100(name):
    messages = CrudViewsSettings(extends=name).check_messages
    assert len(messages) == 1
    assert isinstance(messages[0], Error)
    assert messages[0].id == "crud_views.E100"
    assert messages[0].msg == (f"template {name} not found" if name else "setting CRUD_VIEWS_EXTENDS is not set")


def test_initial_template_syntax_error_is_not_swallowed(settings):
    with (
        override_settings(TEMPLATES=_layout_templates(settings, {"layout.html": "{% invalid %}"})),
        pytest.raises(TemplateSyntaxError),
    ):
        _ = CrudViewsSettings(extends="layout.html").check_messages


def test_check_messages_are_idempotent():
    settings_obj = CrudViewsSettings(extends="does-not-exist.html")
    first = list(settings_obj.check_messages)
    second = list(settings_obj.check_messages)
    assert len(first) == 1
    assert len(second) == 1


def test_missing_extends_names_the_setting():
    settings_obj = CrudViewsSettings(extends=None)
    messages = settings_obj.check_messages
    assert len(messages) == 1
    assert "CRUD_VIEWS_EXTENDS" in messages[0].msg


def test_nonexistent_extends_template_reported():
    settings_obj = CrudViewsSettings(extends="does-not-exist.html")
    messages = settings_obj.check_messages
    assert len(messages) == 1
    assert "does-not-exist.html" in messages[0].msg


def test_invalid_manage_views_enabled_reported():
    settings_obj = CrudViewsSettings(manage_views_enabled="bogus")
    messages = settings_obj.check_messages
    assert any("CRUD_VIEWS_MANAGE_VIEWS_ENABLED" in m.msg for m in messages)


def test_valid_settings_produce_no_messages():
    # the test project configures a valid CRUD_VIEWS_EXTENDS template
    settings_obj = CrudViewsSettings()
    assert settings_obj.check_messages == []


def test_theme_setting_warns_it_is_ignored():
    # CRUD_VIEWS_THEME is not a supported setting; theming is done via template-override apps
    settings_obj = CrudViewsSettings(theme="bootstrap5")
    messages = settings_obj.check_messages
    assert any("CRUD_VIEWS_THEME" in m.msg for m in messages)


def test_origin_param_default():
    settings_obj = CrudViewsSettings()
    assert settings_obj.origin_param == "cv_from"


def test_origin_param_valid_name_no_message():
    settings_obj = CrudViewsSettings(origin_param="origin_2")
    assert settings_obj.check_messages == []


def test_origin_param_invalid_name_reported():
    for bad in ("bad param", "bad-param", "Bad", "2bad", "", "a/b", "a=b"):
        settings_obj = CrudViewsSettings(origin_param=bad)
        messages = settings_obj.check_messages
        assert len(messages) == 1, bad
        assert messages[0].id == "crud_views.E103"
        assert "CRUD_VIEWS_ORIGIN_PARAM" in messages[0].msg


@pytest.mark.parametrize("value", [None, 1, 3, 5])
def test_header_level_valid(value):
    assert CrudViewsSettings(header_level=value).check_messages == []


@pytest.mark.parametrize("value", [0, 6, "2", True, 2.0])
def test_header_level_invalid(value):
    messages = CrudViewsSettings(header_level=value).check_messages
    assert len(messages) == 1
    assert messages[0].id == "crud_views.E107"
    assert "CRUD_VIEWS_HEADER_LEVEL" in messages[0].msg


@pytest.mark.parametrize("configured", [None, [], {"form": "bad"}, {"typo": "both"}, {"form": None}])
def test_theme_floor_does_not_suppress_e108(configured):
    from django.test import override_settings

    from crud_views.lib.view.label_mode import register_label_mode_defaults

    register_label_mode_defaults({"form": "both"})
    with override_settings(CRUD_VIEWS_LABEL_MODE_DEFAULTS=configured):
        errors = [m for m in CrudViewsSettings().check_messages if m.id == "crud_views.E108"]
    assert len(errors) == 1
    assert "CRUD_VIEWS_LABEL_MODE_DEFAULTS" in errors[0].msg


def test_theme_and_valid_project_floors_are_quiet():
    from django.test import override_settings

    from crud_views.lib.view.label_mode import register_label_mode_defaults

    register_label_mode_defaults({"form": "both", "card": "icon"})
    with override_settings(CRUD_VIEWS_LABEL_MODE_DEFAULTS={"form": "label"}):
        assert CrudViewsSettings().check_messages == []


@pytest.mark.parametrize("value", [None, 1, 50, True, "4", 0, [], {}])
def test_delete_preview_limit_precedence_setting_load(settings, value):
    import runpy
    from pathlib import Path

    import crud_views.lib.settings as settings_module

    settings.CRUD_VIEWS_DELETE_PREVIEW_LIMIT = value
    # Execute an isolated settings model, without replacing the process-wide singleton.
    captured = runpy.run_path(str(Path(settings_module.__file__)))["crud_views_settings"]
    assert captured.delete_preview_limit == value
    assert type(captured.delete_preview_limit) is type(value)
    valid = value is None or (type(value) is int and value > 0)
    assert any(message.id == "crud_views.E109" for message in captured.check_messages) is not valid
