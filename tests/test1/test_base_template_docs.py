"""Load the two published templates verbatim and render a real stock list."""

import re
from contextlib import contextmanager
from copy import deepcopy
from pathlib import Path

import pytest
from django.template.loader import get_template
from django.test import override_settings
from django.urls import reverse
from lxml import html

from crud_views.lib.settings import CrudViewsSettings, crud_views_settings

ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ROOT / "docs/reference/templates.md"
RECIPES = {
    "project/base.html": "### Site base template",
    "project/crud_views.html": "### CRUD layout template",
}
LAYOUT_BLOCKS = {"cv_content", "cv_filter", "cv_header", "cv_context", "cv_paragraph", "cv_breadcrumb", "cv_navbar"}


def _template_recipe(text, section):
    headings = list(re.finditer(rf"^{re.escape(section)}$", text, re.M))
    assert len(headings) == 1, f"Missing or duplicated section: {section}"
    content = re.split(r"^#{1,3} ", text[headings[0].end() :], maxsplit=1, flags=re.M)[0]
    fences = re.findall(r"^```django\n(.*?)^```$", content, re.M | re.S)
    assert len(fences) == 1, f"Expected one complete django fence in {section}"
    assert fences[0].strip(), f"Empty recipe: {section}"
    return fences[0]


@contextmanager
def _documented_templates(settings, monkeypatch):
    text = REFERENCE.read_text(encoding="utf-8")
    recipes = {name: _template_recipe(text, section) for name, section in RECIPES.items()}
    templates = deepcopy(settings.TEMPLATES)
    templates[0]["APP_DIRS"] = False
    templates[0]["OPTIONS"]["loaders"] = [
        ("django.template.loaders.locmem.Loader", recipes),
        "django.template.loaders.app_directories.Loader",
    ]
    with override_settings(TEMPLATES=templates):
        monkeypatch.setattr(crud_views_settings, "extends", "project/crud_views.html")
        yield recipes


@pytest.mark.parametrize(
    "text",
    [
        "",
        "### Site base template\n```django\n{% block content %}{% endblock %}\n```\n" * 2,
        "### Site base template\n```django\n \n```\n",
        "### Site base template\n```django\none\n```\n```django\ntwo\n```\n",
    ],
    ids=["missing", "duplicate-section", "empty", "duplicate-fence"],
)
def test_template_recipe_rejects_missing_duplicate_or_empty(text):
    with pytest.raises(AssertionError):
        _template_recipe(text, "### Site base template")


def test_template_recipe_preserves_whitespace():
    source = "  {% load crud_views %}\n\n    {{ title }}  \n"
    assert _template_recipe(f"### Site base template\n```django\n{source}```\n", "### Site base template") == source


def test_documented_template_contract(settings, monkeypatch):
    text = REFERENCE.read_text(encoding="utf-8")
    section = text.split("## What to put in it\n", 1)[1].split("\n## ", 1)[0]
    for name, heading in RECIPES.items():
        assert heading in section
        assert name in section
    assert 'CRUD_VIEWS_EXTENDS = "project/crud_views.html"' in section

    with _documented_templates(settings, monkeypatch) as recipes:
        for name, source in recipes.items():
            assert get_template(name).template.source == source
            assert "{% load crud_views %}" in source
        base, layout = recipes.values()
        assert base != layout
        assert '{% extends "project/base.html" %}' in layout
        assert set(re.findall(r"{% block (\w+) %}", layout)) >= LAYOUT_BLOCKS
        assert "{% block content %}" in base and "{% block content %}" in layout
        assert base.index("<head>") < base.index("{% cv_css %}") < base.index("</head>")
        assert base.index("<body>") < base.index("{% cv_config %}") < base.index("{% cv_js %}")
        assert base.index("<main") < base.index("{% cv_messages %}") < base.index("{% block content %}")
        assert base.index("<body>") < base.index("bootstrap.bundle.min.js") < base.index("{% cv_js %}")
        assert base.index("{% cv_js %}") < base.index("</body>")
        assert '{% cv_heading_icon view.cv_get_header_icon location="page" as title_icon %}' in layout
        assert "icon_class=title_icon.host_class" in layout
        assert "{{ title_icon.inline_html }}" in layout
        assert (
            layout.index("{% cv_heading ") < layout.index("{% block cv_header %}") < layout.index("{% endcv_heading %}")
        )
        assert layout.index("{% endcv_heading %}") < layout.index("{% block cv_context %}")
        flex = re.search(r'<div class="d-flex[^\"]*">(.*?)</div>', layout, re.S).group(1)
        assert "{% cv_heading " in flex and "{% cv_context_actions object %}" in flex
        for tag in ("cv_breadcrumb", "cv_navbar", "cv_header", "cv_paragraph"):
            assert f"{{% {tag} %}}" in layout
        for demo_only in ("example_tags", "example_about", "snippet_panels", "crud_views_experimental", "jquery"):
            assert demo_only not in base + layout

        example = html.fromstring((ROOT / "examples/bootstrap5/project/templates/project/base.html").read_text())
        documented = html.fromstring(base)
        expected_assets = {
            node.get("href") or node.get("src"): node.get("integrity")
            for node in example.xpath("//link[@integrity] | //script[@integrity]")
            if "jquery" not in (node.get("src") or "")
        }
        assets = documented.xpath("//link[@integrity] | //script[@integrity]")
        assert len(assets) == 3
        assert {node.get("href") or node.get("src"): node.get("integrity") for node in assets} == expected_assets
        assert all(node.get("crossorigin") == "anonymous" for node in assets)
        assert CrudViewsSettings(extends="project/crud_views.html").check_messages == []


@pytest.mark.django_db
def test_documented_templates_render_stock_list(
    settings, monkeypatch, cv_author, client_user_author_view, author_douglas_adams
):
    with _documented_templates(settings, monkeypatch):
        response = client_user_author_view.get(reverse(cv_author.get_router_name("list")))
    assert response.status_code == 200
    tables = html.fromstring(response.content).xpath("//table/tbody")
    assert tables
    table_content = " ".join(table.text_content() for table in tables)
    assert author_douglas_adams.first_name in table_content
    assert author_douglas_adams.last_name in table_content
