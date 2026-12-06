import re
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from django.apps import apps
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.template import Context, Template
from django.test import override_settings

from crud_views.lib import button_classes as bc
from crud_views.lib.button_classes import (
    DEFAULT_BUTTON_CLASSES,
    VARIANT_LOCATIONS,
    button_class_check_messages,
    get_button_class,
    get_button_classes,
    get_icon_host_class,
    register_button_classes,
    reset_button_classes_cache,
)
from crud_views_experimental.apps import CrudViewsExperimentalConfig
from tests.lib.helper.icons import HOST_ICONS, HOST_LIBRARY

EXPECTED_KEYS = {
    *(f"bulk:{variant}" for variant in ("primary", "secondary", "tertiary", "danger")),
    "bulk:toolbar",
    "bulk:controls",
    "bulk:select-all",
    "bulk:checkbox",
    "bulk:actions",
    "bulk:card-cell",
    "bulk:card-select",
    "breadcrumb:list",
    "breadcrumb:item",
    "breadcrumb:item-active",
    "navbar:wrapper",
    "navbar:identity",
    "navbar:nav",
    "navbar:item",
    "navbar:link",
    "navbar:link-active",
    "manage:badge-model",
    "manage:badge-resource",
    "manage:badge-objects",
    "manage:badge-permission",
    "manage:badge-group",
    "manage:badge-policy-global",
    "manage:badge-policy-strict",
    "manage:badge-policy-na",
    "manage:row-default",
    "manage:help",
    "manage:trace-allowed",
    "manage:trace-denied",
    "manage:trace-not-found",
    "manage:trace-login-redirect",
    "manage:trace-error",
    "manage:trace-no-such-route",
    "manage:trace-passed",
    "manage:trace-skipped",
    "manage:trace-not-reached",
    "manage:trace-not-evaluated",
    *(f"form:column-{width}" for width in range(1, 13)),
    *(f"{loc}:{slot}" for loc in ("context", "list") for slot in ("primary", "secondary", "tertiary", "danger")),
    "card:primary",
    "card:secondary",
    "card:danger",
    "card:tertiary",
    "context:container",
    "list:container",
    "card:container",
    *(
        f"{loc}:container-{slot}"
        for loc in ("context", "list", "card")
        for slot in ("list", "item", "single", "tag", "label")
    ),
    "context:menu-toggle",
    "list:menu-toggle",
    "card:menu-toggle",
    "context:menu-wrapper",
    "list:menu-wrapper",
    "card:menu-wrapper",
    "menu:item",
    "form:submit",
    "form:cancel",
    "form:delete",
    "form:filter-submit",
    "form:filter-reset",
    "form:actions",
    "form:filter-actions",
    # the element of an eligible cancel (Phase 6.1): a structural value, "button" or "a", never classes
    "form:cancel-tag",
    "conditional:legend",
    "formset:legend",
    "formset:control",
    "formset:container",
    "formset:control-danger",
    "card-order:toggle",
    "card-order:container",
    "language:toggle",
    "object-detail:property-detail",
    "context:active",
    "list:active",
    "card:active",
    "menu:active",
    "card-order:active",
    "card:flex",
    "context:hidden-label",
    "list:hidden-label",
    "card:hidden-label",
    "pagination:hidden-label",
    # the form leaf's utilities (Phase 6): never a mode suffix
    "form:hidden-label",
    "card:root",
    "card:body",
    "card:title",
    "alert:error",
    "alert:warning",
    "alert:success",
    "alert:info",
    "alert:debug",
    "alert:dismissible",
    "alert:close",
    "context:icon-host",
    "list:icon-host",
    "card:icon-host",
    "menu:icon-host",
    "form:icon-host",
    "heading:size-1",
    "heading:size-2",
    "heading:size-3",
    "heading:size-4",
    "heading:size-5",
    "heading:size-6",
    "heading:icon-host",
    "heading:icon-inline",
    "heading-page:icon-inline",
    "heading-modal:icon-inline",
}

EXPERIMENTAL_KEYS = {
    "experimental-navigation-top:wrapper",
    "experimental-navigation-top:list",
    "experimental-navigation-top:item",
    "experimental-navigation-top:link",
    "experimental-navigation-top:dropdown-link",
    "experimental-navigation-top:link-active",
    "experimental-navigation-top:link-section",
    "experimental-navigation-top:toggle",
    "experimental-navigation-top:group",
    "experimental-navigation-top:dropdown",
    "experimental-navigation-tree:wrapper",
    "experimental-navigation-tree:list",
    "experimental-navigation-tree:item",
    "experimental-navigation-tree:link",
    "experimental-navigation-tree:link-active",
    "experimental-navigation-tree:link-section",
    "experimental-navigation-tree:toggle",
    "experimental-navigation-tree:group",
}


def test_experimental_defaults_are_a_separate_finite_inventory():
    assert len(EXPERIMENTAL_KEYS) == 18
    assert set(CrudViewsExperimentalConfig.crud_views_button_class_defaults) == EXPERIMENTAL_KEYS
    assert EXPECTED_KEYS.isdisjoint(EXPERIMENTAL_KEYS)
    assert set(DEFAULT_BUTTON_CLASSES) == EXPECTED_KEYS


@pytest.mark.parametrize("source", ["theme", "settings"])
@pytest.mark.parametrize(
    "key,valid",
    [
        *((key, True) for key in sorted(EXPERIMENTAL_KEYS)),
        ("experimental-navigation-top:unknown", False),
        ("experimental-navigation-tree:toggle:icon", False),
        ("experimental-navigation-other:link", False),
    ],
)
def test_experimental_class_keys_do_not_allow_arbitrary_prefixes(source, key, valid):
    values = {key: "custom"}
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES=values if source == "settings" else {}):
        if source == "theme":
            register_button_classes(values)
        assert [message.id for message in button_class_check_messages()] == ([] if valid else ["crud_views.W362"])


@pytest.fixture(autouse=True)
def _isolate_registry():
    snapshot = dict(bc._THEME_BUTTON_CLASSES)
    reset_button_classes_cache()
    yield
    bc._THEME_BUTTON_CLASSES.clear()
    bc._THEME_BUTTON_CLASSES.update(snapshot)
    reset_button_classes_cache()


def test_default_table_is_complete():
    assert len(EXPECTED_KEYS) == 142
    assert set(DEFAULT_BUTTON_CLASSES) == EXPECTED_KEYS
    assert get_button_class("context", "primary") == "btn btn-outline-primary btn-lg"
    classes = get_button_classes()
    assert classes["card:primary"] == "btn btn-outline-primary btn-sm"
    assert classes["card:secondary"] == "btn btn-outline-secondary btn-sm"
    assert classes["card:danger"] == "btn btn-outline-secondary btn-sm"
    assert classes["card:menu-toggle"] == "btn btn-outline-secondary btn-sm"
    assert classes["card:tertiary"] == "btn btn-outline-secondary btn-sm"
    assert get_button_class("menu", "item") == "dropdown-item"
    assert DEFAULT_BUTTON_CLASSES["conditional:legend"] == ""
    assert DEFAULT_BUTTON_CLASSES["formset:legend"] == ""


@pytest.mark.parametrize("value", ["theme-bulk", "", None])
@pytest.mark.parametrize(
    "key,valid",
    [
        *(
            (f"bulk:{variant}:{mode}", True)
            for variant in ("primary", "secondary", "tertiary", "danger")
            for mode in ("label", "icon", "both")
        ),
        *(
            (f"bulk:{slot}:{mode}", False)
            for slot in ("toolbar", "controls", "select-all", "checkbox", "actions", "card-cell", "card-select")
            for mode in ("label", "icon", "both")
        ),
        ("bulk:unknown:icon", False),
        ("bulk:danger:unknown", False),
    ],
)
def test_bulk_variant_mode_keys(key, valid, value):
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={key: value}):
        assert [message.id for message in button_class_check_messages()] == ([] if valid else ["crud_views.W362"])
    for variant in ("primary", "secondary", "tertiary", "danger"):
        assert DEFAULT_BUTTON_CLASSES[f"bulk:{variant}"] == "btn btn-primary"


@pytest.mark.parametrize("width", range(1, 13))
def test_numbered_column_defaults(width):
    assert DEFAULT_BUTTON_CLASSES[f"form:column-{width}"] == f"col-md-{width}"
    assert get_button_class("form", f"column-{width}") == f"col-md-{width}"


@pytest.mark.parametrize(
    "slot,default",
    [
        ("toolbar", "mb-3"),
        ("controls", "d-flex align-items-center gap-3 mb-2"),
        ("select-all", "form-check mb-0"),
        ("checkbox", "form-check-input"),
        ("actions", "d-flex flex-wrap gap-2"),
        ("card-cell", "position-relative"),
        ("card-select", "form-check-input position-absolute top-0 start-0 translate-middle z-1"),
    ],
)
def test_bulk_class_defaults_and_override_precedence(slot, default):
    assert get_button_class("bulk", slot) == default
    key = f"bulk:{slot}"
    register_button_classes({key: "theme-bulk"})
    assert get_button_class("bulk", slot) == "theme-bulk"
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={key: "project-bulk"}):
        assert get_button_class("bulk", slot) == "project-bulk"
    for empty in (None, ""):
        with override_settings(CRUD_VIEWS_BUTTON_CLASSES={key: empty}):
            assert get_button_class("bulk", slot) == ""
    assert get_button_class("bulk", slot) == "theme-bulk"


def test_manage_registry_defaults_and_overrides():
    defaults = {
        "badge-model": "badge bg-secondary",
        "badge-resource": "badge bg-info text-dark",
        "badge-objects": "badge bg-light text-dark border",
        "badge-permission": "badge bg-primary",
        "badge-group": "badge cv-manage-badge-group",
        "badge-policy-global": "badge bg-success",
        "badge-policy-strict": "badge bg-success",
        "badge-policy-na": "badge bg-secondary",
        "row-default": "cv-manage-default",
        "help": "btn btn-sm btn-outline-secondary",
        "trace-allowed": "badge bg-success",
        "trace-denied": "badge bg-danger",
        "trace-not-found": "badge bg-warning text-dark",
        "trace-login-redirect": "badge bg-warning text-dark",
        "trace-error": "badge bg-warning text-dark",
        "trace-no-such-route": "badge bg-warning text-dark",
        "trace-passed": "badge bg-success",
        "trace-skipped": "badge bg-secondary",
        "trace-not-reached": "badge bg-secondary",
        "trace-not-evaluated": "badge bg-warning text-dark",
    }
    assert len(defaults) == 20
    assert {key: value for key, value in DEFAULT_BUTTON_CLASSES.items() if key.startswith("manage:")} == {
        f"manage:{key}": value for key, value in defaults.items()
    }
    for key, value in defaults.items():
        assert get_button_class("manage", key) == value
    register_button_classes({"manage:help": "theme-help"})
    assert get_button_class("manage", "help") == "theme-help"
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"manage:help": "project-help"}):
        assert get_button_class("manage", "help") == "project-help"
        assert not [m for m in button_class_check_messages() if m.id == "crud_views.W362"]
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"manage:undeclared": "invalid"}):
        assert [m for m in button_class_check_messages() if m.id == "crud_views.W362"]


@pytest.mark.parametrize(
    "slot",
    [
        "badge-model",
        "badge-resource",
        "badge-objects",
        "badge-permission",
        "badge-group",
        "badge-policy-global",
        "badge-policy-strict",
        "badge-policy-na",
        "row-default",
        "help",
        "trace-allowed",
        "trace-denied",
        "trace-not-found",
        "trace-login-redirect",
        "trace-error",
        "trace-no-such-route",
        "trace-passed",
        "trace-skipped",
        "trace-not-reached",
        "trace-not-evaluated",
    ],
)
def test_every_manage_class_family_preserves_override_precedence(slot):
    register_button_classes({f"manage:{slot}": "theme-value"})
    assert get_button_class("manage", slot) == "theme-value"
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={f"manage:{slot}": "project-value"}):
        assert get_button_class("manage", slot) == "project-value"
        assert not [m for m in button_class_check_messages() if m.id == "crud_views.W362"]
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={f"manage:{slot}": ""}):
        assert get_button_class("manage", slot) == ""


@pytest.mark.django_db
def test_core_manage_card_resolves_registry_classes(client, cv_author, user_author_view):
    from django.contrib.auth.models import Group
    from lxml import html

    from crud_views.lib.settings import crud_views_settings

    user_author_view.groups.add(Group.objects.get_or_create(name=crud_views_settings.manage_group)[0])
    client.force_login(user_author_view)
    register_button_classes({"manage:badge-model": "theme-model", "manage:help": "theme-help"})
    response = client.get("/author/manage/")
    doc = html.fromstring(response.content)
    assert doc.cssselect("#cv-manage-permissions .theme-model")
    assert doc.cssselect("#cv-manage-permissions a.theme-help")
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"manage:badge-model": "project-model"}):
        doc = html.fromstring(client.get("/author/manage/").content)
        assert doc.cssselect("#cv-manage-permissions .project-model")
        assert doc.cssselect("#cv-manage-permissions a.theme-help")
        assert not doc.cssselect("#cv-manage-permissions .theme-model")


def test_workflow_app_defaults_lifecycle(monkeypatch):
    from crud_views_workflow.apps import CrudViewsWorkflowConfig

    core = dict(DEFAULT_BUTTON_CLASSES)
    workflow = dict(CrudViewsWorkflowConfig.crud_views_button_class_defaults)
    experimental = dict(CrudViewsExperimentalConfig.crud_views_button_class_defaults)
    installed_core = core | experimental
    assert len(core) == 142
    assert len(workflow) == 18
    assert len(experimental) == 18
    assert len(installed_core) == 160
    transitions = {key: value for key, value in workflow.items() if key.startswith("workflow:transition-")}
    assert transitions == {
        f"workflow:transition-{variant}": f"btn btn-{variant}"
        for variant in ("primary", "secondary", "success", "danger", "warning", "info", "light", "dark")
    }
    assert bc._get_default_button_classes() == installed_core | workflow
    assert len(get_button_classes()) == 178
    register_button_classes({"workflow:badge-purple": "theme-purple"})
    seen = []
    original_ready = CrudViewsExperimentalConfig.ready

    def ready(config):
        # Population runs this before override_settings emits setting_changed.
        seen.append(dict(bc._get_default_button_classes()))
        assert "workflow:badge-info" not in get_button_classes()
        original_ready(config)

    monkeypatch.setattr(CrudViewsExperimentalConfig, "ready", ready)
    installed = [app for app in settings.INSTALLED_APPS if not app.startswith("crud_views_workflow")]
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"workflow:badge-light": "project-light"}):
        for _ in range(2):
            assert "workflow:badge-info" in get_button_classes()
            with override_settings(INSTALLED_APPS=installed):
                assert bc._get_default_button_classes() == installed_core
                assert len(bc._get_default_button_classes()) == 160
                assert get_button_class("workflow", "badge-purple") == "theme-purple"
                assert get_button_class("workflow", "badge-light") == "project-light"
                assert "workflow:badge-info" not in get_button_classes()
                assert not set(transitions) & get_button_classes().keys()
            assert bc._get_default_button_classes() == installed_core | workflow
            assert transitions.items() <= get_button_classes().items()
            assert get_button_class("workflow", "badge-info") == workflow["workflow:badge-info"]
    assert seen == [installed_core, installed_core]
    # Restoration before any setting_changed signal also invalidates a warmed resolved map.
    apps.set_installed_apps(installed)
    try:
        assert "workflow:badge-info" not in get_button_classes()
    finally:
        apps.unset_installed_apps()
    assert "workflow:badge-info" in get_button_classes()
    warm = get_button_classes()
    with patch.object(apps, "get_app_configs", side_effect=AssertionError("warm lookup rescanned apps")):
        assert get_button_classes() is warm
        assert bc._heading_class("group", "icon-inline") == "me-2"
    assert core == DEFAULT_BUTTON_CLASSES
    assert CrudViewsWorkflowConfig.crud_views_button_class_defaults == workflow
    assert CrudViewsExperimentalConfig.crud_views_button_class_defaults == experimental


@pytest.mark.parametrize("source", ["theme", "settings"])
@pytest.mark.parametrize(
    "slot",
    [
        "transition-primary",
        "transition-secondary",
        "transition-success",
        "transition-danger",
        "transition-warning",
        "transition-info",
        "transition-light",
        "transition-dark",
        "transition-purple",
        "transition-success:icon",
    ],
)
def test_workflow_transition_key_checks(source, slot):
    values = {f"workflow:{slot}": "custom"}
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES=values if source == "settings" else {}):
        if source == "theme":
            register_button_classes(values)
        messages = button_class_check_messages()
    unsupported = slot in ("transition-purple", "transition-success:icon")
    assert [message.id for message in messages] == (["crud_views.W362"] if unsupported else [])


@pytest.mark.parametrize(
    "declarations,app,key",
    [
        ([{"form:submit": "collision"}], "provider0", "form:submit"),
        ([{"custom:slot": "first"}, {"custom:slot": "second"}], "provider1", "custom:slot"),
        (
            [
                CrudViewsExperimentalConfig.crud_views_button_class_defaults,
                {"experimental-navigation-tree:toggle": "collision"},
            ],
            "provider1",
            "experimental-navigation-tree:toggle",
        ),
        ([None], "provider0", "mapping"),
        ([[]], "provider0", "mapping"),
        ([{42: "class"}], "provider0", "42"),
    ],
)
@pytest.mark.parametrize("via_check", [False, True])
def test_app_default_collisions(monkeypatch, declarations, app, key, via_check):
    from copy import deepcopy

    from crud_views.checks import check_button_classes

    before = deepcopy(declarations)
    core = dict(DEFAULT_BUTTON_CLASSES)
    providers = {
        f"provider{i}": SimpleNamespace(name=f"provider{i}", crud_views_button_class_defaults=value)
        for i, value in enumerate(declarations)
    }
    get_button_classes()  # prove invalid declarations cannot hide behind the old resolved cache
    monkeypatch.setattr(apps, "app_configs", providers)
    with pytest.raises(ImproperlyConfigured) as error:
        (check_button_classes if via_check else get_button_classes)()
    assert app in str(error.value)
    assert key in str(error.value)
    assert declarations == before
    assert core == DEFAULT_BUTTON_CLASSES


def test_app_default_values_keep_e361(monkeypatch):
    monkeypatch.setattr(
        apps,
        "app_configs",
        {"provider": SimpleNamespace(name="provider", crud_views_button_class_defaults={"custom:slot": 42})},
    )
    assert [message.id for message in button_class_check_messages()] == ["crud_views.E361"]


@pytest.mark.parametrize("workflow_installed,workflow_first", [(False, False), (True, False), (True, True)])
def test_workflow_app_defaults_fresh_setup(workflow_installed, workflow_first):
    # Isolate model registration and ready ordering from the already-populated pytest registry.
    source = """
import sys
from types import ModuleType
import django
from django.apps import AppConfig
from django.conf import settings

theme = ModuleType("badge_theme_probe")
theme.__file__ = "badge_theme_probe.py"
sys.modules[theme.__name__] = theme
seen = []
class ThemeConfig(AppConfig):
    name = "badge_theme_probe"
    path = "."
    def ready(self):
        assert len(bc._get_default_button_classes()) == (178 if WORKFLOW_INSTALLED else 160)
        bc.register_button_classes({"experimental-navigation-tree:toggle": "theme-toggle"})
        if WORKFLOW_INSTALLED:
            bc.register_button_classes({"workflow:badge-info": "theme-info"})
        seen.append(bc.get_button_class("workflow", "badge-info"))
theme.ThemeConfig = ThemeConfig
providers = ["badge_theme_probe.ThemeConfig"]
if WORKFLOW_INSTALLED:
    providers.insert(0, "crud_views_workflow")
if not WORKFLOW_FIRST:
    providers.reverse()
settings.configure(
    SECRET_KEY="probe",
    INSTALLED_APPS=[
        "django.contrib.auth", "django.contrib.contenttypes", "crud_views", "crud_views_experimental", *providers
    ],
    CRUD_VIEWS_BUTTON_CLASSES={"workflow:badge-light": "project-light"},
)
from crud_views.lib import button_classes as bc
assert len(bc.DEFAULT_BUTTON_CLASSES) == 142
assert bc.get_button_classes() == {**bc.DEFAULT_BUTTON_CLASSES, "workflow:badge-light": "project-light"}
django.setup()
from crud_views_experimental.apps import CrudViewsExperimentalConfig
from crud_views_workflow.apps import CrudViewsWorkflowConfig
assert len(CrudViewsExperimentalConfig.crud_views_button_class_defaults) == 18
assert len(CrudViewsWorkflowConfig.crud_views_button_class_defaults) == 18
defaults = bc.DEFAULT_BUTTON_CLASSES | CrudViewsExperimentalConfig.crud_views_button_class_defaults
if WORKFLOW_INSTALLED:
    defaults |= CrudViewsWorkflowConfig.crud_views_button_class_defaults
assert bc._get_default_button_classes() == defaults
assert seen == (["theme-info"] if WORKFLOW_INSTALLED else [""])
assert len(defaults) == (178 if WORKFLOW_INSTALLED else 160)
assert bc.get_button_class("experimental-navigation-tree", "toggle") == "theme-toggle"
assert bc.get_button_class("workflow", "badge-info") == ("theme-info" if WORKFLOW_INSTALLED else "")
assert bc.get_button_class("workflow", "badge-light") == "project-light"
"""
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            f"WORKFLOW_FIRST = {workflow_first!r}\nWORKFLOW_INSTALLED = {workflow_installed!r}\n" + source,
        ],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_documented_default_key_count_matches_table():
    document = (Path(__file__).resolve().parents[2] / "docs/reference/buttons.md").read_text()
    counts = re.findall(r"The default table has (\d+) keys\b", document)
    assert len(counts) == 1, "Expected exactly one canonical default-key count sentence"
    assert int(counts[0]) == len(DEFAULT_BUTTON_CLASSES)


@pytest.mark.parametrize(
    ("location", "slot", "default"),
    [
        ("context", "active", "active"),
        ("list", "active", "active"),
        ("card", "active", "active"),
        ("menu", "active", "active"),
        ("card-order", "active", "active"),
        ("card", "flex", "flex-grow-1"),
        ("context", "hidden-label", "visually-hidden"),
        ("list", "hidden-label", "visually-hidden"),
        ("card", "hidden-label", "visually-hidden"),
        ("pagination", "hidden-label", "visually-hidden"),
        ("form", "hidden-label", "visually-hidden"),
        ("form", "icon-host", "{name_class}"),
    ],
)
def test_utility_slots_default_to_the_bootstrap_word(location, slot, default):
    # the words the leaves used to hard-code (#227)
    assert get_button_class(location, slot) == default


def test_pagination_hidden_label_registry_contract():
    """pagination:hidden-label is a plain utility key: per-key default -> theme -> project, None/"" switch off."""
    from crud_views.lib.view.button_data import LOCATIONS

    def key_messages():
        return [m for m in button_class_check_messages() if "pagination:hidden-label" in m.msg]

    assert get_button_class("pagination", "hidden-label") == "visually-hidden"
    register_button_classes({"pagination:hidden-label": "is-sr-only"})
    assert get_button_class("pagination", "hidden-label") == "is-sr-only"
    assert key_messages() == []
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"pagination:hidden-label": "sr-only"}):
        assert get_button_class("pagination", "hidden-label") == "sr-only"
        assert key_messages() == []
    assert get_button_class("pagination", "hidden-label") == "is-sr-only"
    for value in (None, ""):
        with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"pagination:hidden-label": value}):
            assert get_button_class("pagination", "hidden-label") == ""
            assert key_messages() == []

    # no grammar expansion: a mode suffix is still an unknown key, and pagination is no button location
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"pagination:hidden-label:icon": "sr-only"}):
        assert [m.id for m in key_messages()] == ["crud_views.W362"]
    assert "pagination" not in LOCATIONS
    assert "pagination" not in VARIANT_LOCATIONS


@pytest.mark.parametrize(
    ("level", "default"),
    [
        ("error", "alert alert-danger"),
        ("warning", "alert alert-warning"),
        ("success", "alert alert-success"),
        ("info", "alert alert-info"),
        ("debug", "alert alert-secondary"),
    ],
)
def test_alert_levels_default_to_bootstrap_alerts(level, default):
    # the alert frame's colours (#250); the level is the slot
    assert get_button_class("alert", level) == default


def test_unknown_key_renders_nothing():
    assert get_button_class("context", "nope") == ""


def test_none_and_empty_switch_off():
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"form:submit": None, "form:cancel": ""}):
        assert get_button_class("form", "submit") == ""
        assert get_button_class("form", "cancel") == ""


def test_non_str_value_renders_nothing():
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"form:submit": 3}):
        assert get_button_class("form", "submit") == ""


def test_theme_layer_then_settings_win():
    register_button_classes({"list:danger": "btn btn-ghost-danger"})
    assert get_button_class("list", "danger") == "btn btn-ghost-danger"
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"list:danger": "btn btn-x"}):
        assert get_button_class("list", "danger") == "btn btn-x"
    assert get_button_class("list", "danger") == "btn btn-ghost-danger"


def test_cache_resets_on_registration():
    get_button_classes()
    register_button_classes({"form:submit": "btn btn-new"})
    assert get_button_class("form", "submit") == "btn btn-new"


def test_tag_in_both_libraries_escapes():
    for lib in ("crud_views", "crud_views_object_detail"):
        tpl = Template("{% load " + lib + ' %}{% cv_button_class "form" "submit" %}')
        assert tpl.render(Context()) == "btn btn-primary"
        with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"form:submit": '"><x'}):
            assert tpl.render(Context()) == "&quot;&gt;&lt;x"


def test_tag_accepts_variables():
    tpl = Template("{% load crud_views %}{% cv_button_class cv_location cv_variant %}")
    assert tpl.render(Context({"cv_location": "card", "cv_variant": "primary"})) == "btn btn-outline-primary btn-sm"


def test_mode_key_wins_when_present_else_base():
    register_button_classes({"card:tertiary:icon": "btn btn-sm btn-icon"})
    assert get_button_class("card", "tertiary", "icon") == "btn btn-sm btn-icon"
    assert get_button_class("card", "tertiary", "both") == "btn btn-outline-secondary btn-sm"
    assert get_button_class("card", "tertiary") == "btn btn-outline-secondary btn-sm"


def test_mode_key_none_switches_off_and_does_not_fall_through():
    register_button_classes({"card:tertiary:icon": "btn btn-sm btn-icon"})
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"card:tertiary:icon": None}):
        assert get_button_class("card", "tertiary", "icon") == ""
        assert get_button_class("card", "tertiary") == "btn btn-outline-secondary btn-sm"


@pytest.mark.parametrize("mode", ["", "iconn", None, True, 3])
def test_unknown_or_empty_mode_falls_back(mode):
    register_button_classes({"card:tertiary:icon": "btn btn-sm btn-icon"})
    assert get_button_class("card", "tertiary", mode) == "btn btn-outline-secondary btn-sm"


def test_settings_base_key_does_not_beat_theme_mode_key():
    register_button_classes({"card:tertiary:icon": "btn btn-sm btn-icon"})
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"card:tertiary": "btn btn-sm btn-success"}):
        assert get_button_class("card", "tertiary", "icon") == "btn btn-sm btn-icon"
        assert get_button_class("card", "tertiary", "both") == "btn btn-sm btn-success"
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"card:tertiary:icon": "btn x"}):
        assert get_button_class("card", "tertiary", "icon") == "btn x"


@pytest.mark.parametrize("kind", ["submit", "cancel", "delete", "filter-submit", "filter-reset"])
def test_form_mode_presence_and_base_fallback(kind):
    register_button_classes({f"form:{kind}": "theme-base", f"form:{kind}:icon": "theme-icon"})
    assert get_button_class("form", kind, "icon") == "theme-icon"
    assert get_button_class("form", kind, "both") == "theme-base"
    assert get_button_class("form", kind) == "theme-base"


@pytest.mark.parametrize("value", [None, ""])
def test_form_mode_none_or_empty_suppresses_base(value):
    register_button_classes({"form:submit": "theme-base", "form:submit:icon": value})
    assert get_button_class("form", "submit", "icon") == ""
    assert get_button_class("form", "submit", "label") == "theme-base"
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"form:submit:icon": "settings-icon"}):
        assert get_button_class("form", "submit", "icon") == "settings-icon"
    register_button_classes({"form:submit:icon": "theme-icon"})
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"form:submit:icon": value}):
        assert get_button_class("form", "submit", "icon") == ""
        assert get_button_class("form", "submit", "label") == "theme-base"


def test_form_theme_mode_beats_settings_base_and_settings_wins_same_key():
    register_button_classes({"form:submit": "theme-base", "form:submit:icon": "theme-icon"})
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"form:submit": "settings-base"}):
        assert get_button_class("form", "submit", "icon") == "theme-icon"
        assert get_button_class("form", "submit", "both") == "settings-base"
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"form:submit:icon": "settings-icon"}):
        assert get_button_class("form", "submit", "icon") == "settings-icon"
        assert get_button_class("form", "submit", "both") == "theme-base"


def test_tag_third_argument_in_both_libraries():
    for lib in ("crud_views", "crud_views_object_detail"):
        tpl = Template("{% load " + lib + ' %}{% cv_button_class "card" "tertiary" "icon" %}')
        assert tpl.render(Context()) == "btn btn-outline-secondary btn-sm"
        with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"card:tertiary:icon": "x-icon"}):
            assert tpl.render(Context()) == "x-icon"


def test_tag_accepts_mode_variable():
    tpl = Template("{% load crud_views %}{% cv_button_class cv_location cv_variant cv_label_mode %}")
    ctx = {"cv_location": "card", "cv_variant": "tertiary", "cv_label_mode": "icon"}
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"card:tertiary:icon": "x-icon"}):
        assert tpl.render(Context(ctx)) == "x-icon"
        assert tpl.render(Context({**ctx, "cv_label_mode": "both"})) == "btn btn-outline-secondary btn-sm"


def test_button_classes_module_has_no_module_level_view_import():
    import ast
    from pathlib import Path

    tree = ast.parse(Path(bc.__file__).read_text())
    offenders = [
        node.module
        for node in tree.body
        if isinstance(node, ast.ImportFrom)
        and ("lib.view" in (node.module or "") or (node.level and (node.module or "").split(".")[0] == "view"))
    ]
    assert offenders == []


# icon-host slots (#258)

host_icons = override_settings(CRUD_VIEWS_ICON_LIBRARIES=HOST_LIBRARY, CRUD_VIEWS_ICONS=HOST_ICONS)


def test_icon_host_default_slots():
    for location in ("context", "list", "card", "menu", "form", "heading"):
        assert DEFAULT_BUTTON_CLASSES[f"{location}:icon-host"] == "{name_class}"
    assert {key for key in DEFAULT_BUTTON_CLASSES if key.endswith(":icon-host")} == {
        "context:icon-host",
        "list:icon-host",
        "card:icon-host",
        "menu:icon-host",
        "form:icon-host",
        "heading:icon-host",
    }


@host_icons
def test_get_icon_host_class():
    assert get_icon_host_class("context", "update") == "icon-edit"
    assert get_icon_host_class("menu", "ui:trash") == "icon-trash"
    assert get_icon_host_class("context", "fas:pen") == ""
    assert get_icon_host_class("context", "create") == ""  # the default table: an element icon
    assert get_icon_host_class("context", None) == ""


@host_icons
def test_get_icon_host_class_with_base():
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"card:icon-host": "icon {name_class}"}):
        assert get_icon_host_class("card", "update") == "icon icon-edit"
        assert get_icon_host_class("list", "update") == "icon-edit"


@host_icons
def test_get_icon_host_class_slot_none():
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"menu:icon-host": None}):
        assert get_icon_host_class("menu", "update") == ""


@host_icons
def test_get_icon_host_class_unusable_slot():
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"list:icon-host": "{name}"}):
        assert get_icon_host_class("list", "update") == ""


@pytest.mark.parametrize("slot", ["hidden-label", "icon-host"])
@pytest.mark.parametrize("mode", ["label", "icon", "both"])
def test_form_utility_keys_take_no_mode_suffix(slot, mode):
    # a utility key is location:slot only; a mode suffix is an unknown key (W362), never a form-kind mode key
    key = f"form:{slot}:{mode}"
    assert not bc._is_action_mode_key(key)
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={key: "x"}):
        assert [m.id for m in button_class_check_messages() if key in m.msg] == ["crud_views.W362"]
        assert get_button_class("form", slot, mode) == "x"  # addressable, but reported
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={f"form:{slot}": "y"}):
        assert [m for m in button_class_check_messages() if f"form:{slot}" in m.msg] == []


@host_icons
def test_form_icon_host_class():
    assert get_icon_host_class("form", "update") == "icon-edit"
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"form:icon-host": "icon {name_class}"}):
        assert get_icon_host_class("form", "update") == "icon icon-edit"
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"form:icon-host": None}):
        assert get_icon_host_class("form", "update") == ""


# --- form:cancel-tag (Phase 6.1, D-13): the element of an eligible cancel, through both registration paths --------


def _cancel_tag(**ctx) -> str:
    """The effective tag the form normalizer gives an enabled cancel with a destination."""
    from crud_views.lib.view.button_data import cv_button_data

    raw = {"cv_key": "cancel", "cv_type": "button", "cv_attrs": {"data-cv-cancel-url": "/back/"}, **ctx}
    return cv_button_data(raw, "form")["cv_tag"]


def _rendered_cancel(**ctx) -> str:
    """The element name of the bundled leaf's render of that cancel."""
    from django.template.loader import render_to_string

    from crud_views.lib.view.button_data import cv_button_data

    raw = {"cv_key": "cancel", "cv_type": "button", "cv_value": "Back", "cv_attrs": {"data-cv-cancel-url": "/b/"}}
    markup = render_to_string("crud_views/tags/button/form.html", cv_button_data({**raw, **ctx}, "form"))
    return re.match(r"<(\w+)", markup).group(1)


def test_cancel_tag_defaults_to_button():
    assert DEFAULT_BUTTON_CLASSES["form:cancel-tag"] == "button"
    assert get_button_classes()["form:cancel-tag"] == "button"
    assert _cancel_tag() == "button"
    assert _rendered_cancel() == "button"


def test_theme_registers_the_cancel_tag():
    register_button_classes({"form:cancel-tag": "a"})
    assert _cancel_tag() == "a"
    assert _rendered_cancel() == "a"


@pytest.mark.parametrize(
    "theme,project,expected",
    [("a", "button", "button"), ("button", "a", "a"), ("a", None, "button"), (None, "a", "a")],
    ids=["project-button", "project-a", "project-none", "theme-none"],
)
def test_project_cancel_tag_wins_over_the_theme(theme, project, expected):
    register_button_classes({"form:cancel-tag": theme})
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"form:cancel-tag": project}):
        assert get_button_classes()["form:cancel-tag"] == project
        assert _cancel_tag() == expected
        assert _rendered_cancel() == expected
        # an explicit tag beats both layers (D-14)
        assert _cancel_tag(cv_tag="button") == "button"
        assert _cancel_tag(cv_tag="a") == "a"


def test_cancel_tag_follows_cache_invalidation():
    seen = [_cancel_tag()]
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={"form:cancel-tag": "a"}):
        seen.append(_cancel_tag())
    seen.append(_cancel_tag())
    register_button_classes({"form:cancel-tag": "a"})
    seen.append(_cancel_tag())
    register_button_classes({"form:cancel-tag": "button"})
    seen.append(_cancel_tag())
    assert seen == ["button", "a", "button", "a", "button"]


def test_cancel_tag_is_not_a_css_class():
    # the CSS accessor never treats the structural key as a class source of any leaf
    assert "form:cancel-tag" not in {f"form:{kind}" for kind in bc.FORM_KINDS}
    assert get_button_class("form", "cancel") == "btn btn-secondary"


def test_breadcrumb_class_defaults():
    assert {key: value for key, value in DEFAULT_BUTTON_CLASSES.items() if key.startswith("breadcrumb:")} == {
        "breadcrumb:list": "breadcrumb",
        "breadcrumb:item": "breadcrumb-item",
        "breadcrumb:item-active": "active",
    }
