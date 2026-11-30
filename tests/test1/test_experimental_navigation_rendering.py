"""Stock experimental renderers consume retained records without repeating resolution."""

import json
import warnings
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from django.template import Context, Template
from django.test import RequestFactory, override_settings
from django.utils.safestring import mark_safe
from lxml import html

from crud_views.experimental.navigation import Navigation, NavigationContext, NavNode

BASE = "crud_views/experimental/navigation/"
TOP = BASE + "navbar.html"
TREE = BASE + "tree.html"
CONTENT = BASE + "node_content.html"


def resolve(items, **kwargs):
    request = RequestFactory().get("/elsewhere/")
    request.user = SimpleNamespace(has_perm=Mock(return_value=False))
    kwargs.setdefault("label", "Main navigation")
    return Navigation(items=items, **kwargs).resolve(NavigationContext(request=request), name="main")


def render_tag(result, **context):
    return Template("{% load crud_views_experimental_navigation %}{% render_navigation result %}").render(
        Context({"result": result, **context})
    )


def templates(mapping):
    return override_settings(
        TEMPLATES=[
            {
                "BACKEND": "django.template.backends.django.DjangoTemplates",
                "OPTIONS": {
                    "loaders": [
                        ("django.template.loaders.locmem.Loader", mapping),
                        "django.template.loaders.app_directories.Loader",
                    ],
                },
            }
        ]
    )


def document(markup):
    return html.fragment_fromstring(markup, create_parent="div")


def links(markup):
    return document(markup).xpath(".//a/@href")


def test_content_wrapper_receives_common_render_context():
    result = resolve([NavNode(id="one", label="One", url="/one/")], template="custom.html")
    with templates({"custom.html": "{{ node_content_template }}|{{ render_id }}|{{ sentinel }}|{{ request.path }}"}):
        rendered = render_tag(result, sentinel="kept", request=RequestFactory().get("/caller/"))
    parts = rendered.split("|")
    assert parts[0] == CONTENT
    assert parts[1].startswith("cv-navigation-")
    assert parts[2:] == ["kept", "/caller/"]


@pytest.mark.parametrize("count", [0, 1, 5])
def test_top_zero_one_many(count):
    result = resolve([NavNode(id=str(i), label=f"Item {i}", url=f"/item/{i}/") for i in range(count)])
    rendered = render_tag(result)
    if count == 0:
        assert rendered == ""
        return
    tree = document(rendered)
    assert tree.xpath(".//nav/@aria-label") == ["Main navigation"]
    assert links(rendered) == [f"/item/{i}/" for i in range(count)]
    assert len(tree.xpath(".//nav/ul/li")) == count
    assert not tree.xpath(".//button | .//*[@role]")
    assert [a.text_content().strip() for a in tree.xpath(".//a")] == [f"Item {i}" for i in range(count)]


def deep_items():
    return [
        NavNode(
            id="root",
            label="Root",
            url="/root/",
            children=[
                NavNode(id="first", label="First", url="/first/"),
                NavNode(
                    id="group",
                    label="Group",
                    url="/group/",
                    children=[
                        NavNode(id="nested", label="Nested", children=[NavNode(id="deep", label="Deep", url="/deep/")]),
                        NavNode(id="second", label="Second", url="/second/"),
                    ],
                ),
                NavNode(id="last", label="Last", url="/last/"),
            ],
        ),
        NavNode(id="after", label="After", url="/after/"),
    ]


def test_top_deep_projection_preserves_links_order_and_export():
    result = resolve(deep_items())
    before = json.dumps(result.to_data(), sort_keys=True)
    with pytest.warns(RuntimeWarning) as recorded:
        rendered = render_tag(result)
    assert [str(item.message) for item in recorded] == [
        "Navigation 'main' exceeds one dropdown level; the top menu display was flattened. "
        "Use the tree renderer to retain visible nesting."
    ]
    assert links(rendered) == ["/root/", "/first/", "/group/", "/deep/", "/second/", "/last/", "/after/"]
    tree = document(rendered)
    assert len(tree.xpath(".//button")) == 1
    assert len(tree.xpath(".//nav/ul/li/ul")) == 1
    assert not tree.xpath(".//nav/ul/li/ul//ul")
    headings = tree.xpath(".//nav/ul/li/ul/li/span")
    assert [item.text_content().strip() for item in headings] == ["Group", "Nested"]
    assert json.dumps(result.to_data(), sort_keys=True) == before


def test_top_one_dropdown_uses_native_button_and_theme_data_prefix():
    from crud_views.lib import data_prefix

    result = resolve([NavNode(id="group", label="Group", children=[NavNode(id="leaf", label="Leaf", url="/leaf/")])])
    original = data_prefix.get_data_prefix()
    try:
        data_prefix.register_data_prefix("theme")
        with warnings.catch_warnings(record=True) as recorded:
            tree = document(render_tag(result))
        assert not recorded
        (button,) = tree.xpath(".//button")
        assert button.get("type") == "button"
        assert button.get("data-theme-toggle") == "dropdown"
        assert button.get("aria-expanded") == "false"
        assert tree.xpath(".//ul[@id=$target]", target=button.get("aria-controls"))
        assert not tree.xpath(".//*[@data-bs-toggle] | .//*[@role]")
    finally:
        data_prefix.register_data_prefix(original)


@pytest.mark.parametrize("prune", [False, True])
def test_top_denied_destinations_never_reach_markup(prune):
    result = resolve(
        [
            NavNode(
                id="secret",
                label="Restricted",
                url="/secret/",
                permission="secret",
                children=[NavNode(id="allowed", label="Allowed", url="/allowed/")],
            ),
            NavNode(id="denied", label="Denied", url="/hidden/", permission="secret"),
        ],
        hide_denied_branches=prune,
    )
    rendered = render_tag(result)
    assert "/secret/" not in rendered
    assert "/hidden/" not in rendered
    assert links(rendered) == ([] if prune else ["/allowed/"])
    if not prune:
        assert "Restricted" in rendered


def test_content_override_escape_and_reuse_without_callbacks(monkeypatch):
    from crud_views.lib import link_access

    hook = Mock(return_value={"status": mark_safe('<img src=x onerror="bad()">')})
    provider = Mock(
        return_value=[
            NavNode(
                id="unsafe",
                label=mark_safe("<script>bad()</script>"),
                icon=mark_safe('x" onmouseover="bad()'),
                url="/safe/",
                metadata_hook=hook,
            )
        ]
    )
    result = resolve(provider)
    exported = result.to_data()
    checker = Mock(side_effect=AssertionError("rendering must not check access"))
    monkeypatch.setattr(link_access, "check_link_access", checker)
    with templates({CONTENT: "{{ sentinel }} {{ request.path }} {{ node.label }} {{ node.metadata.status }}"}):
        rendered = render_tag(result, sentinel="caller", request=RequestFactory().get("/caller/"))
    assert not document(rendered).xpath(".//img | .//script")
    assert '<img src=x onerror="bad()">' in document(rendered).text_content()
    assert "caller /caller/" in document(rendered).text_content()
    assert links(rendered) == ["/safe/"]
    stock = document(render_tag(result))
    assert not stock.xpath(".//script | .//*[@onmouseover]")
    assert stock.xpath(".//i/@aria-hidden") == ["true"]
    assert "<script>bad()</script>" in stock.text_content()
    assert result.to_data() == exported
    provider.assert_called_once()
    hook.assert_called_once()
    checker.assert_not_called()


def test_content_errors_propagate():
    result = resolve([NavNode(id="one", label="One", url="/one/")])
    with templates({CONTENT: "{% invalid_template_tag %}"}), pytest.raises(Exception, match="invalid_template_tag"):
        render_tag(result)
