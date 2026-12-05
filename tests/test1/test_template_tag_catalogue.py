"""Finite acceptance snapshot for the approved app-developer tag catalogue.

Ongoing comparison with live template-library registries belongs to Phase 07.
"""

import re
from pathlib import Path

import pytest
import yaml

REFERENCE = Path(__file__).resolve().parents[2] / "docs" / "reference"
CATALOGUE = REFERENCE / "template_tags.md"
STABLE_TAGS = {
    "cv_data_prefix",
    "cv_css",
    "cv_js",
    "cv_const_js",
    "cv_config",
    "cv_render_list_action_form",
    "cv_container_layout",
    "cv_button",
    "cv_render_button",
    "cv_context_action_form",
    "cv_context_button",
    "cv_cancel_url",
    "cv_context_url",
    "cv_querystring",
    "cv_context_actions",
    "cv_header_icon",
    "cv_filter_header",
    "cv_header",
    "cv_heading_icon",
    "cv_heading",
    "cv_breadcrumb",
    "cv_navbar",
    "cv_navbar_identity",
    "cv_navbar_items",
    "cv_messages",
    "cv_alert",
    "cv_paragraph",
    "cv_render_form",
    "cv_pagination",
    "cv_card_action_group",
    "cv_card",
    "cv_icon",
    "cv_icon_class",
    "cv_button_class",
}
PROVISIONAL_TAGS = {
    "cv_actions_menu",
    "cv_card_action",
    "cv_context_action",
    "cv_language_selector",
    "cv_list_action",
    "cv_list_action_form",
    "cv_list_action_group",
    "cv_render_card_action",
    "cv_render_context_action",
    "cv_render_context_button",
    "cv_render_filter",
    "cv_render_list_action",
    "cv_render_menu_item",
    "cv_user_in_group",
}
CATALOGUE_ROW = re.compile(
    r"^\| `(crud_views(?:_formsets)?)` \| `(\w+)` \| (tag|filter) \| (Stable|Provisional|Internal) \|$",
    re.MULTILINE,
)


def assert_approved_catalogue(text):
    expected = {
        *(("crud_views", name, "tag", "Stable") for name in STABLE_TAGS),
        *(("crud_views", name, "tag", "Provisional") for name in PROVISIONAL_TAGS),
        ("crud_views", "cv_context_has_permission", "filter", "Stable"),
        ("crud_views_formsets", "cv_x_formset", "tag", "Internal"),
    }
    rows = CATALOGUE_ROW.findall(text)
    assert len(rows) == len(set(rows)), "Duplicate catalogue rows"
    assert not (missing := expected - set(rows)), f"Missing catalogue rows: {sorted(missing)}"
    assert not (unexpected := set(rows) - expected), f"Unexpected catalogue rows: {sorted(unexpected)}"


def test_catalogue_has_exact_approved_names_and_tiers():
    assert len(STABLE_TAGS) == 34
    assert len(PROVISIONAL_TAGS) == 14
    assert_approved_catalogue(CATALOGUE.read_text())


def test_catalogue_requires_whole_names():
    text = CATALOGUE.read_text().replace("| `cv_filter_header` |", "| `cv_filter_header_template` |")
    with pytest.raises(AssertionError, match=r"Missing catalogue rows:.*'cv_filter_header'"):
        assert_approved_catalogue(text)


def test_catalogue_is_in_reference_sidebar():
    navigation = yaml.safe_load((REFERENCE / ".pages").read_text())["nav"]
    theming = next(entry["Theming"] for entry in navigation if isinstance(entry, dict) and "Theming" in entry)
    page = next(entry["Template tags"] for entry in theming if isinstance(entry, dict) and "Template tags" in entry)
    assert (REFERENCE / page).resolve() == CATALOGUE.resolve()
    assert CATALOGUE.is_file()
