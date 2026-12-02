"""Stock experimental renderers consume retained records without repeating resolution."""

import json
import warnings
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.template import Context, RequestContext, Template
from django.test import RequestFactory, override_settings
from django.utils.safestring import mark_safe
from lxml import html

from crud_views.checks import check_button_classes
from crud_views.lib import button_classes as bc
from crud_views_experimental.apps import CrudViewsExperimentalConfig
from crud_views_experimental.navigation import Navigation, NavigationContext, NavNode
from tests.test1.test_experimental_navigation_identity import node_for, view_context, world  # noqa: F401

BASE = "crud_views_experimental/navigation/"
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


@pytest.mark.parametrize("consumer", ["link", "toggle", "dropdown-link", "group"])
def test_top_containing_section_uses_active_text_without_false_page_current(consumer):
    result = resolve(
        [
            NavNode(
                id="section",
                label="Section",
                url="/section/" if consumer == "link" else None,
                children=[
                    NavNode(id="collection", label="Collection", url="/collection/"),
                    NavNode(id="group", label="Group", children=[NavNode(id="leaf", label="Leaf", url="/leaf/")]),
                    NavNode(id="current", label="Current", url="/current/"),
                ],
            )
        ]
    )
    section = result.nodes[0]
    section.active_ancestor = True
    section.children[0].active_ancestor = True
    section.children[1].active_ancestor = True
    section.children[2].current_page = True
    with pytest.warns(RuntimeWarning, match="flattened"):
        rendered = render_tag(result)
    tree = document(rendered)
    selectors = {
        "link": ".//li[@data-cv-experimental-node='section']/a",
        "toggle": ".//li[@data-cv-experimental-node='section']/button",
        "dropdown-link": ".//li[@data-cv-experimental-node='collection']/a",
        "group": ".//li[@data-cv-experimental-node='group']/span",
    }
    (element,) = tree.xpath(selectors[consumer])
    assert "active" in element.get("class").split()
    assert "text-decoration-underline" not in element.get("class").split()
    assert element.get("aria-current") is None
    assert "Current section" in element.text_content()
    assert element.xpath("./span[contains(@class, 'visually-hidden')]")
    assert tree.xpath(".//*[@aria-current='page']/@href") == ["/current/"]
    assert tree.xpath(".//button/@aria-expanded") == ["false"]
    if consumer == "dropdown-link":
        assert "dropdown-item" in element.get("class").split()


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


def test_tree_complete_initial_dom_and_hidden_disclosure():
    result = resolve(deep_items(), template=TREE)
    tree = document(render_tag(result))
    buttons = tree.xpath(".//button")
    assert len(buttons) == 3
    assert links(render_tag(result)) == ["/root/", "/first/", "/group/", "/deep/", "/second/", "/last/", "/after/"]
    assert not tree.xpath(".//ul[@hidden] | .//ul[@style] | .//*[@role] | .//h1")
    for button in buttons:
        assert button.get("type") == "button"
        assert "hidden" in button.attrib
        assert button.get("aria-expanded") == "true"
        panel = tree.xpath(".//ul[@id=$target]", target=button.get("aria-controls"))
        assert len(panel) == 1
        assert "data-cv-experimental-panel" in panel[0].attrib
        assert not panel[0].get("class", "").split().count("collapse")
        labels = json.loads(button.get("data-cv-experimental-toggle"))
        assert labels["expand"].startswith("Expand ")
        assert labels["collapse"] == button.get("aria-label")
        assert button.get("data-bs-toggle") is None
    assert not tree.xpath(".//li[@data-cv-experimental-node='first']/button")
    assert len(tree.xpath(".//nav/ul/li/ul/li/ul/li/ul/li")) == 1


def test_tree_aria_disclosure_names_preserve_translation_long_labels_and_instance_scope(monkeypatch):
    from crud_views_experimental.navigation import _render

    translated = {"Expand %(label)s": "Öffnen: %(label)s", "Collapse %(label)s": "Schließen: %(label)s"}
    monkeypatch.setattr(_render, "gettext", lambda text: translated.get(text, text))
    label = mark_safe('Ein langer Name <img src=x onerror=alert(1)> " & ' * 8)
    result = resolve(
        [NavNode(id="root", label=label, children=[NavNode(id="leaf", label="Leaf", url="/leaf/")])],
        template=TREE,
    )
    rendered = result.render(instance_id="left") + result.render(instance_id="right")
    dom = document(rendered)
    assert not dom.xpath(".//img | .//script | .//style | .//link | .//*[@tabindex]")
    targets = []
    for nav in dom.xpath(".//nav"):
        (button,) = nav.xpath(".//button")
        labels = json.loads(button.get("data-cv-experimental-toggle"))
        assert labels == {"expand": f"Öffnen: {label}", "collapse": f"Schließen: {label}"}
        assert button.get("aria-label") == labels["collapse"]
        assert button.get("aria-expanded") == "true"
        assert "hidden" in button.attrib
        target = button.get("aria-controls")
        assert len(nav.xpath(".//ul[@id=$target]", target=target)) == 1
        targets.append(target)
        assert nav.xpath(".//a/@href") == ["/leaf/"]
    assert len(set(targets)) == 2


def test_tree_keeps_assets_explicitly_opt_in(asset_registry):
    from django.contrib.staticfiles import finders

    assets = Template("{% load crud_views %}{% cv_js %}{% cv_css %}")
    before = assets.render(Context({}))
    rendered = render_tag(resolve(deep_items(), template=TREE))
    assert assets.render(Context({})) == before
    assert "crud_views_experimental/navigation" not in before
    assert not document(rendered).xpath(".//script | .//style | .//link")
    for name in ("tree.js", "navigation.css"):
        assert finders.find(f"crud_views_experimental/navigation/{name}")


def test_tree_initial_root_and_current_path_markers():
    result = resolve(deep_items(), template=TREE)
    result.nodes[0].active_ancestor = True
    result.nodes[0].children[1].active_ancestor = True
    result.nodes[0].children[1].children[0].active_ancestor = True
    result.nodes[0].children[1].children[0].children[0].active = True
    tree = document(render_tag(result))
    assert tree.xpath(".//ul[@data-cv-experimental-panel]/@data-cv-experimental-initial-open") == ["true"] * 3


def test_tree_no_active_match_opens_only_roots_and_invents_no_selection():
    result = resolve(deep_items(), template=TREE)
    tree = document(render_tag(result))
    assert tree.xpath(".//ul[@data-cv-experimental-panel]/@data-cv-experimental-initial-open") == [
        "true",
        "false",
        "false",
    ]
    assert not tree.xpath(".//*[@aria-current] | .//*[@aria-selected]")
    assert "Current item" not in tree.text_content()
    assert "Current section" not in tree.text_content()


@pytest.mark.parametrize("template", [TOP, TREE])
@pytest.mark.parametrize("mode", ["off", "log", "comment", "both"])
def test_empty_result_has_no_wrapper_even_with_diagnostics(template, mode):
    result = resolve([], template=template)
    with override_settings(CRUD_VIEWS_NAVIGATION_DIAGNOSTICS=mode):
        assert render_tag(result) == result.render() == ""


def test_tree_owner_only_and_optional_metadata_have_plain_label_without_toggle():
    result = resolve([NavNode(id="owner", label="Owner", url="/owner/")], template=TREE)
    tree = document(render_tag(result))
    assert tree.xpath(".//nav/ul/li/a/@href") == ["/owner/"]
    assert "Owner" in tree.text_content()
    assert not tree.xpath(".//button | .//i | .//h1 | .//h2")


@pytest.mark.parametrize("prune", [False, True])
def test_tree_denied_group_or_pruned_branch(prune):
    result = resolve(
        [
            NavNode(
                id="denied",
                label="Denied owner",
                url="/denied/",
                permission="secret",
                children=[NavNode(id="allowed", label="Allowed", url="/allowed/")],
            )
        ],
        template=TREE,
        hide_denied_branches=prune,
    )
    rendered = render_tag(result)
    assert "/denied/" not in rendered
    if prune:
        assert rendered == ""
    else:
        tree = document(rendered)
        assert links(rendered) == ["/allowed/"]
        assert tree.xpath(".//li[@data-cv-experimental-node='denied']/span")
        assert not tree.xpath(".//li[@data-cv-experimental-node='denied']/a")


@pytest.mark.parametrize("template", [TOP, TREE])
@pytest.mark.parametrize("key", ["detail", "update", "review"])
def test_aria_entity_page_and_scoped_section_are_distinct(world, template, key):  # noqa: F811
    context = view_context(world.book, world.book_obj, (world.publisher,), key=key)
    result = Navigation(
        items=[
            NavNode(
                id="root",
                label="Owner",
                children=[
                    node_for(world.book, known=(world.publisher,), id="collection"),
                    node_for(world.book, world.book_obj, (world.publisher,), id="entity"),
                    node_for(world.book, known=(world.other_publisher,), id="other-scope"),
                ],
            )
        ],
        template=template,
    ).resolve(context)
    tree = document(render_tag(result))
    entity = tree.xpath(".//li[@data-cv-experimental-node='entity']/a")[0]
    assert entity.get("aria-current") == ("page" if key == "detail" else "true")
    assert ("Current item" in entity.text_content()) is (key != "detail")
    section = tree.xpath(".//li[@data-cv-experimental-node='collection']/a")[0]
    assert section.get("aria-current") is None
    assert "Current section" in section.text_content()
    other = tree.xpath(".//li[@data-cv-experimental-node='other-scope']/a")[0]
    assert other.get("aria-current") is None
    assert "Current section" not in other.text_content()
    assert not tree.xpath(".//*[@aria-selected]")


def test_instance_ids_are_safe_unique_and_do_not_change_export():
    items = [
        NavNode(id=name, label=name, children=[NavNode(id=name + " leaf", label="Leaf", url="/leaf/")])
        for name in ("a b", "a-b", "a_b", 'ä<>"', "61")
    ]
    result = resolve(items, template=TREE)
    before = result.to_data()
    tree = document(render_tag(result) + render_tag(result))
    ids = tree.xpath(".//*[@id]/@id")
    assert len(ids) == len(set(ids))
    assert all(value.isascii() and all(c.isalnum() or c == "-" for c in value) for value in ids)
    assert all(tree.xpath(".//*[@id=$target]", target=target) for target in tree.xpath(".//button/@aria-controls"))
    for nav in tree.xpath(".//nav"):
        assert all(nav.xpath(".//*[@id=$target]", target=target) for target in nav.xpath(".//button/@aria-controls"))
    assert result.to_data() == before
    assert result.render(instance_id="left") != result.render(instance_id="right")


@pytest.mark.parametrize("instance_id", ["", " ", 3, [], False])
def test_instance_id_rejects_invalid_explicit_values(instance_id):
    result = resolve([NavNode(id="one", label="One", url="/one/")])
    with pytest.raises(ImproperlyConfigured, match="instance_id"):
        result.render(instance_id=instance_id)


@pytest.mark.parametrize("template", [TOP, TREE])
def test_tree_and_top_direct_render_match_tag_context_and_content_override(template):
    result = resolve([NavNode(id="one", label="One", url="/one/")], template=template)
    request = RequestFactory().get("/caller/")
    request_context = RequestContext(request, {"sentinel": "retained"})
    with templates({CONTENT: "{{ sentinel }} {{ request.path }} {{ node.label }}"}):
        direct = result.render(context=request_context, instance_id="same")
        tagged = Template(
            "{% load crud_views_experimental_navigation %}{% render_navigation result instance_id='same' %}"
        ).render(RequestContext(request, {"sentinel": "retained", "result": result}))
    assert direct == tagged
    assert "retained /caller/ One" in document(direct).text_content()


def test_tree_recursive_override_receives_depth_panel_state_and_caller():
    result = resolve(deep_items(), template=TREE)
    with templates(
        {
            BASE + "children.html": (
                "{{ node.label }}|{{ depth }}|{{ panel_id }}|{{ initial_open }}|{{ sentinel }}|{{ render_id }}"
            )
        }
    ):
        rendered = render_tag(result, sentinel="caller")
    assert "Root|0|cv-navigation-" in rendered
    assert "|True|caller|cv-navigation-" in rendered


def test_tree_escape_upstream_safety_after_result_reuse():
    result = resolve(
        [NavNode(id="root", label="Root", children=[NavNode(id="child", label="Child", url="/ok/")])], template=TREE
    )
    result.label = mark_safe('<img src=x onerror="boom()">')
    result.nodes[0].label = mark_safe("<script>boom()</script>")
    result.nodes[0].metadata = {"status": mark_safe('<svg onload="boom()">')}
    with templates({CONTENT: "{{ node.label }} {{ node.metadata.status }}"}):
        tree = document(render_tag(result))
    assert not tree.xpath(".//img | .//script | .//svg")
    assert tree.xpath(".//nav/@aria-label") == [str(result.label)]
    labels = json.loads(tree.xpath(".//button/@data-cv-experimental-toggle")[0])
    assert labels["expand"] == "Expand <script>boom()</script>"


CLASS_KEYS = [
    f"experimental-navigation-{renderer}:{slot}"
    for renderer, slots in (
        (
            "top",
            (
                "wrapper",
                "list",
                "item",
                "link",
                "dropdown-link",
                "link-active",
                "link-section",
                "toggle",
                "group",
                "dropdown",
            ),
        ),
        ("tree", ("wrapper", "list", "item", "link", "link-active", "link-section", "toggle", "group")),
    )
    for slot in slots
]


def class_sample(key):
    renderer = "top" if "-top:" in key else "tree"
    result = resolve(deep_items(), template=TOP if renderer == "top" else TREE)
    result.nodes[0].children[0].active = True
    result.nodes[0].children[2].active_ancestor = True
    if renderer == "top":
        with pytest.warns(RuntimeWarning, match="flattened"):
            rendered = render_tag(result)
        return document(rendered)
    return document(render_tag(result))


class TestExperimentalNavigationClasses:
    @pytest.fixture(autouse=True)
    def isolate_registry(self):
        snapshot = dict(bc._THEME_BUTTON_CLASSES)
        bc._THEME_BUTTON_CLASSES.clear()
        bc.reset_button_classes_cache()
        with override_settings(CRUD_VIEWS_BUTTON_CLASSES={}):
            yield
        bc._THEME_BUTTON_CLASSES.clear()
        bc._THEME_BUTTON_CLASSES.update(snapshot)
        bc.reset_button_classes_cache()

    def test_exact_finite_installed_app_defaults(self):
        defaults = getattr(CrudViewsExperimentalConfig, "crud_views_button_class_defaults", {})
        assert set(defaults) == set(CLASS_KEYS)
        assert len(CLASS_KEYS) == 18
        assert not any(key.startswith("experimental-navigation-") for key in bc.DEFAULT_BUTTON_CLASSES)
        assert check_button_classes() == []

    def test_ordinary_group_default_and_replacement(self):
        result = resolve(
            [NavNode(id="group", label="Group", children=[NavNode(id="leaf", label="Leaf", url="/leaf/")])],
            template=TREE,
        )

        def classes():
            tree = document(render_tag(result))
            return (
                tree.xpath(".//li[@data-cv-experimental-node='group']/span/@class"),
                tree.xpath(".//li[@data-cv-experimental-node='leaf']/a/@class"),
            )

        assert not result.nodes[0].active_ancestor
        assert classes() == (["fw-medium text-decoration-underline"], ["text-decoration-none"])
        keys = ["experimental-navigation-tree:group", "experimental-navigation-tree:link"]
        bc.register_button_classes(dict.fromkeys(keys, "compact-tree-row"))
        assert classes() == (["compact-tree-row"], ["compact-tree-row"])
        with override_settings(CRUD_VIEWS_BUTTON_CLASSES=dict.fromkeys(keys, "project-row")):
            assert classes() == (["project-row"], ["project-row"])
        assert classes() == (["compact-tree-row"], ["compact-tree-row"])

    def test_group_override_preserves_active_ancestor_section(self):
        result = resolve(
            [
                NavNode(id="ordinary", label="Ordinary", children=[NavNode(id="leaf", label="Leaf", url="/leaf/")]),
                NavNode(
                    id="ancestor",
                    label="Ancestor",
                    children=[NavNode(id="current", label="Current", url="/elsewhere/")],
                ),
            ],
            template=TREE,
        )
        assert not result.nodes[0].active_ancestor
        assert result.nodes[1].active_ancestor
        bc.register_button_classes({"experimental-navigation-tree:group": "compact-tree-row"})
        tree = document(render_tag(result))
        (ordinary,) = tree.xpath(".//li[@data-cv-experimental-node='ordinary']/span")
        (ancestor,) = tree.xpath(".//li[@data-cv-experimental-node='ancestor']/span")
        assert ordinary.get("class") == "compact-tree-row"
        assert "Current section" not in ordinary.text_content()
        assert ancestor.get("class") == "compact-tree-row fw-medium text-decoration-underline"
        assert "Current section" in ancestor.text_content()
        assert ancestor.xpath("./span[@class='visually-hidden']")
        assert ancestor.get("aria-current") is None
        assert tree.xpath(".//*[@aria-current='page']/@href") == ["/elsewhere/"]
        assert tree.xpath(".//li[@data-cv-experimental-node='leaf']/a/@class") == ["text-decoration-none"]
        assert (
            bc.get_button_class("experimental-navigation-tree", "link-section") == "fw-medium text-decoration-underline"
        )

    @pytest.mark.parametrize("key", CLASS_KEYS)
    def test_each_default_theme_and_project_slot_changes_rendered_classes(self, key):
        location, slot = key.split(":")
        default = bc.get_button_class(location, slot)
        assert default
        assert any(set(default.split()) <= set(classes.split()) for classes in class_sample(key).xpath(".//@class"))
        bc.register_button_classes({key: "theme-marker"})
        assert class_sample(key).xpath(".//*[contains(concat(' ', @class, ' '), ' theme-marker ')]")
        with override_settings(CRUD_VIEWS_BUTTON_CLASSES={key: "project-marker"}):
            tree = class_sample(key)
            assert tree.xpath(".//*[contains(concat(' ', @class, ' '), ' project-marker ')]")
            assert not tree.xpath(".//*[contains(concat(' ', @class, ' '), ' theme-marker ')]")
            assert check_button_classes() == []
        assert bc.get_button_class(location, slot) == "theme-marker"

    @pytest.mark.parametrize("source", ["theme", "settings"])
    @pytest.mark.parametrize("key", CLASS_KEYS)
    @pytest.mark.parametrize("value", ["chosen", "", None, 42])
    def test_all_slots_recognized_without_widening_value_validation(self, source, key, value):
        if source == "theme":
            bc.register_button_classes({key: value})
        with override_settings(CRUD_VIEWS_BUTTON_CLASSES={key: value} if source == "settings" else {}):
            assert [message.id for message in check_button_classes()] == (["crud_views.E361"] if value == 42 else [])
            assert bc.get_button_class(*key.split(":")) == (value if isinstance(value, str) else "")

    @pytest.mark.parametrize("source", ["theme", "settings"])
    @pytest.mark.parametrize(
        "key",
        [
            "experimental-navigation-top:lnik",
            "experimental-navigation-tree:lnik",
            "experimental-navigation-tree:dropdown",
            "experimental-navigation-top:link:icon",
            "experimental-navigation-tree:link:label",
            "experimental-navigation-other:wrapper",
            "experimental-navigation-top:future",
            "experimental-navigation-tree:group ",
        ],
    )
    def test_unknown_experimental_keys_still_warn(self, source, key):
        if source == "theme":
            bc.register_button_classes({key: "typo"})
        with override_settings(CRUD_VIEWS_BUTTON_CLASSES={key: "typo"} if source == "settings" else {}):
            (message,) = check_button_classes()
            assert message.id == "crud_views.W362"
            assert message.msg == f"Button class {key!r} is not a known key (typo?)."

    def test_stock_top_dropdown_retains_bootstrap_keyboard_selectors(self):
        tree = class_sample("experimental-navigation-top:link")
        assert tree.xpath(".//button[contains(concat(' ', @class, ' '), ' dropdown-toggle ')]")
        dropdown = tree.xpath(".//ul[contains(concat(' ', @class, ' '), ' dropdown-menu ')]")
        assert len(dropdown) == 1
        assert len(dropdown[0].xpath(".//a[contains(concat(' ', @class, ' '), ' dropdown-item ')]")) == 5

    def test_experimental_classes_do_not_change_stable_navbar_output(self):
        template = Template('{% include "crud_views/tags/navbar_items.html" %}')
        context = Context(
            {
                "cv_navbar": SimpleNamespace(
                    label="Owner", items=[SimpleNamespace(label="Books", icon=None, url="/books/", active=True)]
                )
            }
        )
        before = template.render(context)
        bc.register_button_classes(dict.fromkeys(CLASS_KEYS, "experimental-only"))
        assert template.render(context) == before
        assert "experimental" not in before
