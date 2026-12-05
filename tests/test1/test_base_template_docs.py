"""Execute the published layout recipes and stable theme template contexts."""

import re
from contextlib import contextmanager
from copy import deepcopy
from pathlib import Path

import pytest
from django.template import Context, Template
from django.template.loader import get_template
from django.test import override_settings
from django.urls import resolve, reverse
from lxml import html

from crud_views.lib.breadcrumb import Breadcrumb, BreadcrumbItem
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


@contextmanager
def _template_overrides(settings, overrides):
    templates = deepcopy(settings.TEMPLATES)
    templates[0]["APP_DIRS"] = False
    templates[0]["OPTIONS"]["loaders"] = [
        ("django.template.loaders.locmem.Loader", overrides),
        "django.template.loaders.app_directories.Loader",
    ]
    with override_settings(TEMPLATES=templates):
        yield


@pytest.mark.parametrize(
    ("heading", "terms"),
    [
        ("Modal shell", ("no context variables", "cv-modal", "cv-modal-dialog", "cv-modal-content")),
        ("Form frame", ("cv_form_frame", "cv_form_body", "form", "helper", "CSRF")),
        (
            "Alert",
            ("level", "icon_name", "heading", "text", "items", "body_template", "dismissible", "extra_tags", "caller"),
        ),
        ("Card", ("object", "view", "request", "CSRF", "inline", "menu", "caller")),
        ("Breadcrumb", ("items", "title", "url", "final", "request", "view")),
    ],
)
def test_stable_template_context_is_documented(heading, terms):
    text = REFERENCE.read_text(encoding="utf-8")
    assert "## Stable theme template contexts\n" in text
    section = text.split("## Stable theme template contexts\n", 1)[1].split("\n## ", 1)[0]
    assert f"### {heading}\n" in section
    contract = section.split(f"### {heading}\n", 1)[1].split("\n### ", 1)[0]
    for term in terms:
        assert term in contract, f"{heading}: missing context/limit {term}"


def test_stable_modal_shell_needs_no_context():
    document = html.fromstring(get_template("crud_views/modal/shell.html").render({}))
    assert set(document.xpath("descendant-or-self::*/@id")) == {"cv-modal", "cv-modal-dialog", "cv-modal-content"}
    assert not document.xpath('//*[@id="cv-modal-content"]/*')


def test_stable_form_frame_preserves_inherited_body(settings):
    assert get_template("crud_views/snippets/form_frame.html").render({}).strip() == ""
    overrides = {
        "theme/frame.html": '{% extends "crud_views/snippets/form_frame.html" %}'
        "{% block cv_form_frame %}<section>{{ block.super }}</section>{% endblock %}",
        "project/form.html": '{% extends "theme/frame.html" %}{% block cv_form_body %}<p>{{ body }}</p>{% endblock %}',
    }
    with _template_overrides(settings, overrides):
        rendered = get_template("project/form.html").render({"body": "<body>"})
    assert rendered.strip() == "<section><p>&lt;body&gt;</p></section>"
    assert "<form" not in rendered and "csrfmiddlewaretoken" not in rendered


def test_stable_alert_tag_supplies_mapping_and_restores_caller_context(settings):
    probe = (
        "{{ alert.level }}|{{ alert.icon_name }}|{{ alert.heading }}|{{ alert.text }}|"
        "{{ alert.items|join:',' }}|{{ alert.body_template }}|{{ alert.dismissible }}|"
        "{{ alert.extra_tags }}|{{ caller }}"
    )
    context = Context({"caller": "caller-value", "alert": "outer-alert", "items": ["one", "two"]})
    with _template_overrides(settings, {"crud_views/tags/alert.html": probe}):
        rendered = Template(
            '{% load crud_views %}{% cv_alert "warning" heading="Heading" text="Text" items=items '
            'body_template="project/body.html" dismissible=True extra_tags="extra" %}'
        ).render(context)
    assert rendered == "warning|message-warning|Heading|Text|one,two|project/body.html|True|extra|caller-value"
    assert context["alert"] == "outer-alert"


@pytest.mark.parametrize("body", ["text", "items", "custom"])
def test_stable_alert_stock_render_preserves_escaping_and_body_context(settings, body):
    hostile = '<script>alert("unsafe")</script>'
    argument = {
        "text": "text=hostile",
        "items": "items=items",
        "custom": 'text=hostile body_template="project/alert_body.html"',
    }[body]
    with _template_overrides(settings, {"project/alert_body.html": "{{ caller }}: {{ alert.text }}"}):
        rendered = Template(
            '{% load crud_views %}{% autoescape off %}{% cv_alert "warning" heading=hostile '
            + argument
            + " dismissible=True %}{% endautoescape %}"
        ).render(Context({"hostile": hostile, "items": [hostile], "caller": "body-context"}))
    document = html.fromstring(rendered)
    assert not document.xpath(".//script")
    assert hostile in document.text_content()
    assert document.xpath(".//button[@data-cv-alert-dismiss]")
    if body == "items":
        assert document.xpath(".//li")[0].text_content() == hostile
    if body == "custom":
        assert "body-context: " in document.text_content()


@pytest.mark.django_db
def test_stable_card_tag_passes_request_processors_and_csrf_without_caller_keys(
    settings, rf, cv_author, user_author_view, author_douglas_adams
):
    request = rf.get(reverse(cv_author.get_router_name("card")))
    request.resolver_match = resolve(request.path)
    request.user = user_author_view
    view = cv_author.get_view_class("card")()
    view.setup(request)
    context = Context({"object": author_douglas_adams, "view": view, "request": request, "caller": "private-value"})
    tag = Template("{% load crud_views %}{% cv_card object %}")
    stock = html.fromstring(tag.render(context))
    assert str(author_douglas_adams) in stock.text_content()
    assert stock.xpath(".//a[@href]")

    probe = (
        '<article data-object="{{ object.pk }}" data-view="{{ view.cv_key }}" '
        'data-request="{{ request.path }}" data-user="{{ user.pk }}" data-caller="{{ caller }}">'
        '<form method="post">{% csrf_token %}</form></article>'
    )
    with _template_overrides(settings, {"crud_views/tags/card.html": probe}):
        document = html.fromstring(tag.render(context))
    assert document.get("data-object") == str(author_douglas_adams.pk)
    assert document.get("data-view") == "card"
    assert document.get("data-request") == request.path
    assert document.get("data-user") == str(user_author_view.pk)
    assert document.get("data-caller") == ""
    tokens = document.xpath('.//form[@method="post"]/input[@name="csrfmiddlewaretoken"]/@value')
    assert len(tokens) == 1 and len(tokens[0]) == 64


def test_stable_breadcrumb_tag_renders_empty_title_only_and_final_current_item(cv_author):
    tag = Template("{% load crud_views %}{% cv_breadcrumb %}")
    assert tag.render(Context({})).strip() == ""
    assert tag.render(Context({"cv_breadcrumb": Breadcrumb()})).strip() == ""
    route = cv_author.get_router_name("list")
    breadcrumb = Breadcrumb(
        items=(
            BreadcrumbItem(title="Authors", url_name=route),
            BreadcrumbItem(title="Title only"),
            BreadcrumbItem(title="<Current>", url_name=route),
        )
    )
    document = html.fromstring(tag.render(Context({"cv_breadcrumb": breadcrumb})))
    items = document.xpath(".//li")
    assert items[0].xpath("./a/@href") == [reverse(route)]
    assert not items[1].xpath("./a") and items[1].text_content().strip() == "Title only"
    assert items[2].get("aria-current") == "page" and not items[2].xpath("./a")
    assert items[2].text_content() == "<Current>" and not items[2].xpath("./*")


def test_stable_breadcrumb_override_receives_items_without_caller_context(settings, rf):
    probe = "{{ items.0.title }}|{{ items.0.url }}|{{ request }}|{{ view }}|{{ caller }}"
    with _template_overrides(
        settings,
        {"crud_views/tags/breadcrumb.html": probe},
    ):
        rendered = Template("{% load crud_views %}{% cv_breadcrumb %}").render(
            Context(
                {
                    "cv_breadcrumb": Breadcrumb(items=(BreadcrumbItem(title="Only"),)),
                    "request": rf.get("/private/"),
                    "view": "private-view",
                    "caller": "private-value",
                }
            )
        )
    assert rendered == "Only|None|||"
