"""The label-mode configuration contract in the reference docs: an executable recipe and canonical cross-links."""

import ast
import re
from pathlib import Path

from django.template import Context, Template
from django.test import override_settings
from lxml import html as lxml_html

from crud_views.lib.view import label_mode
from tests.test1.changelog import current_release_section

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
SETTINGS_MD = DOCS / "reference" / "settings.md"
ACTION_MENUS_MD = DOCS / "reference" / "action_menus.md"
BUTTONS_MD = DOCS / "reference" / "buttons.md"
CARD_MD = DOCS / "reference" / "card-list-view.md"
CONTEXT_BUTTONS_MD = DOCS / "reference" / "context_buttons.md"
MIGRATING_MD = DOCS / "migrating-1.0.md"
CHANGELOG_MD = ROOT / "CHANGELOG.md"

SETTING = "CRUD_VIEWS_LABEL_MODE_DEFAULTS"
FENCE = re.compile(r"^```python\n(.*?)^```", re.MULTILINE | re.DOTALL)
HEADING = re.compile(r"^(#{1,6}) (.+)$", re.MULTILINE)
ANY_FENCE = re.compile(r"^```.*?^```", re.MULTILINE | re.DOTALL)


def _headings(text: str) -> list[re.Match]:
    """The markdown headings of a page, ignoring "# comment" lines inside fenced code."""
    fences = [m.span() for m in ANY_FENCE.finditer(text)]
    return [m for m in HEADING.finditer(text) if not any(a <= m.start() < b for a, b in fences)]


def _section(text: str, heading: str) -> str:
    """The body below a markdown heading, up to the next heading of the same or a higher level."""
    level = len(heading) - len(heading.lstrip("#"))
    headings = _headings(text)
    matches = [m for m in headings if m.group(0) == heading]
    assert len(matches) == 1, f"{heading!r} must appear exactly once, found {len(matches)}"
    start = matches[0].end()
    for m in headings:
        if m.start() >= start and len(m.group(1)) <= level:
            return text[start : m.start()]
    return text[start:]


def _row(text: str, first_cell: str) -> list[str]:
    """The cells of the unique table row whose first cell is first_cell."""
    rows = [line for line in text.splitlines() if line.startswith(f"| {first_cell} |")]
    assert len(rows) == 1, f"row {first_cell!r} must appear exactly once, found {len(rows)}"
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", rows[0])[1:-1]]


def _anchors(path: Path) -> set[str]:
    """The anchors mkdocs derives from the headings of a page (toc slugify of the heading text)."""
    anchors = set()
    for m in _headings(path.read_text()):
        slug = re.sub(r"[^\w\s-]", "", m.group(2).strip().lower())
        anchors.add(re.sub(r"[\s]+", "-", slug))
    return anchors


def _flat(text: str) -> str:
    """Text without inline-code backticks and with whitespace normalized, for wrap-independent phrase checks."""
    return " ".join(text.replace("`", "").split())


def _bullets(text: str) -> list[str]:
    """The top-level list items of a markdown block, each up to the next unindented item or heading."""
    return re.findall(r"^- .*?(?=^- |^#|\Z)", text, re.MULTILINE | re.DOTALL)


def _subsection(release: str, heading: str) -> str:
    """A "### " subsection of a changelog release body, bounded at the next level-three heading."""
    found = re.findall(rf"^{re.escape(heading)}\n(.*?)(?=^### |\Z)", release, re.MULTILINE | re.DOTALL)
    assert len(found) <= 1, heading
    return found[0] if found else ""


def _render_card_button(defaults: dict):
    raw = {"cv_access": True, "cv_url": "/u/", "cv_key": "detail", "cv_label": "Details", "cv_icon_action": "detail"}
    with override_settings(CRUD_VIEWS_LABEL_MODE_DEFAULTS=defaults):
        markup = Template('{% load crud_views %}{% cv_button "card" %}').render(Context(raw))
    return lxml_html.fragment_fromstring(markup, create_parent="div")


def test_documented_card_floor_renders_label_only():
    # select by content: the one standalone assignment of the setting whose literal dict has a card key
    examples = []
    for block in FENCE.findall(SETTINGS_MD.read_text()):
        if SETTING not in block:
            continue
        for node in ast.parse(block).body:  # a relevant block must parse: no swallowed SyntaxError
            if isinstance(node, ast.Assign) and [getattr(t, "id", None) for t in node.targets] == [SETTING]:
                value = ast.literal_eval(node.value)  # data only, never exec
                if isinstance(value, dict) and "card" in value:
                    examples.append(value)
    assert len(examples) == 1, examples
    assert examples[0] == {"card": "label"}

    root = _render_card_button(examples[0])
    actions = root.cssselect("a")
    assert len(actions) == 1
    a = actions[0]
    assert a.get("href") == "/u/"
    assert a.text_content().strip() == "Details"
    assert [span.text for span in a.cssselect("span")] == ["Details"]
    assert not a.cssselect("span.visually-hidden")
    assert not a.cssselect("i, svg")
    assert a.get("title") is None

    # the same raw data under empty defaults renders the package card floor "both": the setting removed the icon
    root = _render_card_button({})
    a = root.cssselect("a")[0]
    assert len(a.cssselect("i")) == 1
    assert a.text_content().strip() == "Details"


def test_label_mode_configuration_table():
    text = SETTINGS_MD.read_text()
    menus = _section(text, "## Action menus")

    # the setting row of the Action menus table: exact effective defaults and its check
    cells = _row(menus, SETTING)
    assert ast.literal_eval(cells[3].strip("`")) == dict(label_mode.LABEL_MODE_DEFAULTS)
    assert cells[2] == "`dict[str, str]`"
    assert "crud_views.E108" in cells[1]
    assert "merged per location" in cells[1]

    # the existing map rows: configurable floor, no fixed icon floor; the list row has no target-view step
    context = _row(menus, "CRUD_VIEWS_CONTEXT_ACTIONS_LABEL_MODE")[1]
    assert "keys not named are `icon`" not in context
    assert context.index("cv_context_action_label_mode") < context.index(f'"context"` entry of `{SETTING}')
    assert "(#label-mode-configuration)" in context
    listing = _row(menus, "CRUD_VIEWS_LIST_ACTIONS_LABEL_MODE")[1]
    assert f'"list"` entry of `{SETTING}' in listing
    assert "cv_context_action_label_mode" not in listing
    assert "The same for" not in listing
    assert "(#label-mode-configuration)" in listing

    config = _section(text, "### Label-mode configuration")
    assert "| Knob | merge or replace | layer | keys |" in config
    assert "Existing per-action maps keep whole-dict replacement semantics." in config
    expected = {
        f"`{SETTING}`": ("merged per location", "project floor", '"card"'),
        "`CRUD_VIEWS_CONTEXT_ACTIONS_LABEL_MODE`": ("replace", "setting", "context toolbar action key"),
        "`CRUD_VIEWS_LIST_ACTIONS_LABEL_MODE`": ("replace", "setting", "list row action key"),
        "`ViewSet` `context_actions_label_mode` / `list_actions_label_mode`": ("replace", "ViewSet", "action key"),
        "`CrudView` `cv_context_actions_label_mode` / `cv_list_actions_label_mode`": ("replace", "view", "action key"),
        "`cv_context_action_label_mode`": ("scalar", "target view", "one string"),
        "`cv_card_actions_label_mode`": ("scalar", "card view", "one string"),
    }
    for knob, (merge, layer, keys) in expected.items():
        cells = _row(config, knob)
        assert merge in cells[1], (knob, cells)
        assert layer in cells[2], (knob, cells)
        assert keys in cells[3], (knob, cells)
    for knob in list(expected)[3:5]:
        assert "`None` inherits" in _row(config, knob)[1]
        assert "`{}` selects an empty map" in _row(config, knob)[1]
    assert '`None` means the `"card"` floor' in _row(config, "`cv_card_actions_label_mode`")[1]

    # the public API at its exact module path, with lazy reads and the strict / non-strict distinction
    flat = " ".join(config.split())
    for name in ("default_label_mode", "LABEL_MODE_DEFAULTS", "register_label_mode_defaults"):
        assert hasattr(label_mode, name)
        assert f"`crud_views.lib.view.label_mode.{name}" in flat
    for phrase in (
        "`CardListView.cv_get_card_actions_label_mode()`",
        "`override_settings`",
        "on every call",
        "read-only",
        "`crud_views.E108` (error)",
        "raises `ValueError` in every mode",
        "raises `ValueError` in strict mode",
        "logs one warning",
        "unknown key is ignored",
    ):
        assert phrase in flat, phrase


def test_canonical_label_mode_resolution_sections():
    text = ACTION_MENUS_MD.read_text()
    label_section = _section(text, "## Label mode")
    for heading in ("Context", "List", "Card"):
        assert f"\n### {heading} label-mode resolution\n" in label_section
    assert "\n### Target-view default\n" in label_section
    assert "Any key not named is" not in label_section
    assert 'then `"icon"`.' not in label_section
    assert "(settings.md#label-mode-configuration)" in label_section

    def steps(heading: str) -> list[str]:
        body = _section(text, heading)
        return [item.replace("\n", " ") for item in re.findall(r"^\d+\. (.+?)(?=^\d+\. |\n\n)", body, re.M | re.S)]

    context = steps("### Context label-mode resolution")
    markers = (
        "own `cv_context_actions_label_mode`",
        "`ContextButton.label_mode`",
        "selected whole",
        "`cv_context_action_label_mode`",
        '`default_label_mode("context")`',
    )
    assert len(context) == len(markers)
    for step, marker in zip(context, markers, strict=True):
        assert marker in step, (marker, step)
    assert "if it names the key" in context[2]
    assert "`CRUD_VIEWS_CONTEXT_ACTIONS_LABEL_MODE`" in context[2]

    listing = steps("### List label-mode resolution")
    assert len(listing) == 2
    assert "selected whole" in listing[0]
    assert "if it names the key" in listing[0]
    assert '`default_label_mode("list")`' in listing[1]
    assert "never read" in _section(text, "### List label-mode resolution")

    card = steps("### Card label-mode resolution")
    markers = (
        "`CardAction.label_mode`",
        "`cv_card_actions_label_mode`",
        '`default_label_mode("card")`',
    )
    assert len(card) == len(markers)
    for step, marker in zip(card, markers, strict=True):
        assert marker in step, (marker, step)
    assert '"both"' in card[2]
    for floor in (context[-1], listing[-1], card[-1]):
        assert floor.index("project") < floor.index("theme registration") < floor.index("package default")
    card_body = _section(text, "### Card label-mode resolution")
    assert "`CardListView.cv_get_card_actions_label_mode()`" in card_body
    assert "own instance" in _flat(card[1])
    assert "class-level" in _flat(card[1])
    for marker in ("own instance None", "inherited class", "fallback hooks", "cv_label_mode"):
        assert marker in _flat(card_body), marker

    target = _section(text, "### Target-view default")
    assert "above the project floor" in target
    assert "| `cv_context_actions_label_mode` | dict |" in target
    assert "| `cv_context_action_label_mode` | str |" in target

    # the filter toggle follows the resolved mode of its key (#262), without a target-view default
    rendering = _section(text, "### Rendering")
    flat_rendering = _flat(rendering)
    assert "outside this configuration" not in rendering
    assert "filter toggle" in rendering
    assert "follows the resolved mode of its key" in flat_rendering
    assert "passes it to the class lookup" in flat_rendering
    assert "no [target-view default](#target-view-default)" in flat_rendering
    assert "(context_buttons.md#the-filter-toggle)" in rendering
    assert "icon and short label in every mode" in rendering
    never = _bullets(_section(text, "## What is never folded"))
    assert any("template=" in b and "template_code=" in b for b in never)
    toggle = [b for b in never if "filter toggle" in b]
    assert len(toggle) == 1
    assert "resolved label mode" in toggle[0]

    checks = _section(text, "## System checks")
    assert "error" in _row(checks, "`crud_views.E108`")[1]
    assert _row(checks, "`viewset.E211`")[1].count("string or None") == 2


def test_label_mode_reference_links_and_diagram():
    # phase-owned links point at the canonical sections, and those sections exist as headings; the changelog is
    # outside the mkdocs build, so nothing else checks its links
    links = {
        CARD_MD: (
            "(settings.md#label-mode-configuration)",
            "(action_menus.md#card-label-mode-resolution)",
        ),
        MIGRATING_MD: (
            "(reference/settings.md#label-mode-configuration)",
            "(reference/action_menus.md#card-label-mode-resolution)",
        ),
        CHANGELOG_MD: (
            "(docs/reference/settings.md#label-mode-configuration)",
            "(docs/reference/action_menus.md#card-label-mode-resolution)",
        ),
        CONTEXT_BUTTONS_MD: ("(action_menus.md#context-label-mode-resolution)",),
        BUTTONS_MD: (
            "(action_menus.md#context-label-mode-resolution)",
            "(action_menus.md#list-label-mode-resolution)",
            "(action_menus.md#card-label-mode-resolution)",
        ),
    }
    for source, targets in links.items():
        text = source.read_text()
        for target in targets:
            assert target in text, (source.name, target)
            page, anchor = target.strip("()").split("#")
            assert anchor in _anchors((source.parent / page).resolve()), (source.name, target)
    assert {"label-mode", "target-view-default"} <= _anchors(ACTION_MENUS_MD)

    # the diagram keeps node MICON, now labelled as the defaults map; the prose below it names the setting and links
    rendered = _section(CONTEXT_BUTTONS_MD.read_text(), "## How a context button is rendered")
    diagram, below = rendered.split("```mermaid", 1)[1].split("```", 1)
    assert '        M4 -- "no" --> MICON["defaults map (default icon)"]\n' in diagram
    assert "MICON --> L1" in diagram
    assert re.search(r"^    class .*\bMICON\b.* step$", diagram, re.MULTILINE)
    label = re.search(r'MICON\["([^"]*)"\]', diagram).group(1)
    assert "[" not in label
    assert "]" not in label
    paragraph = _flat(below.strip().split("\n\n")[0])
    assert '"context" entry of CRUD_VIEWS_LABEL_MODE_DEFAULTS' in paragraph
    assert "(action_menus.md#context-label-mode-resolution)" in paragraph
    assert "plural cv_context_actions_label_mode" in paragraph
    assert "singular cv_context_action_label_mode" in paragraph

    # buttons.md, leaf contract: the cv_label_mode cell links both resolutions instead of restating a fixed floor
    buttons = BUTTONS_MD.read_text()
    leaf = _row(_section(buttons, "### The leaf contract"), "`cv_label_mode`")[1]
    for anchor in ("context-label-mode-resolution", "list-label-mode-resolution"):
        assert f"(action_menus.md#{anchor})" in leaf
    assert '"icon" unless a map' not in _flat(leaf)
    assert "always present" in leaf
    assert "empty label forces" in leaf
    assert "CRUD_VIEWS_STRICT" in leaf
    assert "(card-list-view.md#label-mode)" in leaf

    # buttons.md, class table introduction: icon is the package floor, mode keys apply to resolved modes today
    intro = _section(buttons, "## The class table").split("\n| Key | Default |")[0]
    for anchor in ("context-label-mode-resolution", "list-label-mode-resolution"):
        assert f"(action_menus.md#{anchor})" in intro
    flat_intro = _flat(intro)
    assert "icon as the package floor" in flat_intro
    assert "toolbar and row buttons are icon)" not in flat_intro
    assert "#216" not in flat_intro
    assert "today" not in flat_intro
    assert "whose mode resolves to that mode" in flat_intro

    # card reference: the raw attribute is None, the floor is the setting's card entry, the resolver gives the mode
    card = CARD_MD.read_text()
    attribute = _row(card, "`cv_card_actions_label_mode`")
    assert attribute[1:3] == ["`str \\| None`", "`None`"]
    assert '"card"` entry of `CRUD_VIEWS_LABEL_MODE_DEFAULTS`' in attribute[3]
    field = _row(_section(card, "## CardAction Fields"), "`label_mode`")
    assert "`cv_get_card_actions_label_mode()`" in field[3]
    assert "cv_label_mode" in field[3]
    assert "instance" in field[3]
    card_mode = _section(card, "## Label mode")
    assert "cv_get_card_actions_label_mode()" in card_mode
    assert 'as_view(cv_card_actions_label_mode="label")' in card_mode
    for marker in ("class-level", "through an instance", "cv_label_mode", "setup", "dispatch", "get_queryset"):
        assert marker in _flat(card_mode), marker
    recipe = _flat(_section(buttons, "## A theme recipe"))
    assert 'cv_card_actions_label_mode = "both" (the default)' not in recipe
    assert 'package card floor in CRUD_VIEWS_LABEL_MODE_DEFAULTS is "both"' in recipe
    assert "is None unless a view sets it" in recipe
    assert "cv_get_card_actions_label_mode()" in recipe


def _card_release_contract(changelog: str) -> None:
    """The card label-mode disclosure of the release that carries it, wherever that release's heading points."""
    releases = re.split(r"^## ", changelog, flags=re.MULTILINE)[1:]
    selected = [r for r in releases if "**Card label-mode attribute:**" in _subsection(r, "### Breaking")]
    assert len(selected) == 1, [r.splitlines()[0] for r in selected]
    release = selected[0]

    breaking = _bullets(_subsection(release, "### Breaking"))
    recipe = [b for b in breaking if "(#213)" in b]
    assert len(recipe) == 1
    recipe = recipe[0]
    setting = recipe.index('CRUD_VIEWS_LABEL_MODE_DEFAULTS = {"card": "label"}')
    view = recipe.index('cv_card_actions_label_mode = "label"')
    button = recipe.index('CardAction(label_mode="label")')
    assert setting < view < button

    attribute = [b for b in breaking if "**Card label-mode attribute:**" in b]
    assert len(attribute) == 1
    flat = _flat(attribute[0])
    assert "reads None by default" in flat
    assert 'resolved string "both"' in flat
    assert "cv_get_card_actions_label_mode()" in flat
    assert "class-level" in flat
    assert "cv_label_mode" in flat
    assert "class or instance" in flat

    instance_fix = [b for b in _bullets(_subsection(release, "### Fixed")) if "**Instance card label modes:**" in b]
    assert len(instance_fix) == 1
    assert "as_view" in instance_fix[0]
    assert "per-request" in instance_fix[0]

    fixed = [b for b in _bullets(_subsection(release, "### Fixed")) if "**Malformed stamped label modes:**" in b]
    assert len(fixed) == 1
    assert "non-strict" in fixed[0]
    assert "one warning" in fixed[0]
    assert "configured floor" in fixed[0]

    added = _bullets(_subsection(release, "### Added"))
    names = [b for b in added if b.startswith(f"- `{SETTING}` sets")]
    assert len(names) == 1
    for name in (
        "default_label_mode(location)",
        "crud_views.lib.view.label_mode.LABEL_MODE_DEFAULTS",
        "CardListView.cv_get_card_actions_label_mode()",
        "crud_views.E108",
    ):
        assert name in names[0], name
    target = [b for b in added if "(#269)" in b and "cv_context_action_label_mode" in b]
    assert len(target) == 1
    flat = _flat(target[0])
    assert 'CRUD_VIEWS_LABEL_MODE_DEFAULTS["context"] (package default "icon")' in flat
    assert 'last fallback before "icon"' not in flat
    assert "Table rows never read it" in flat
    assert "viewset.E210" in flat
    assert "viewset.W292" in flat


def test_card_migration_contract():
    changelog = CHANGELOG_MD.read_text()
    assert changelog.startswith("# Django CRUD Views - Changelog\n\n## ")
    _card_release_contract(changelog)
    # the release keeps passing once it is named and an empty Unreleased section opens above it (in memory only)
    top = re.search(r"^## 1\.0\.0rc1(?: — [^\n]+)?\n", changelog, re.MULTILINE).group(0)
    renamed = changelog.replace(top, "## Unreleased\n\n## 1.0.0\n", 1)
    assert renamed != changelog
    _card_release_contract(renamed)

    # the migration guide: the same setting-first recipe and the same attribute disclosure
    views = _bullets(_section(MIGRATING_MD.read_text(), "### Views and Python code"))
    recipe = [b for b in views if "[#213](https://github.com/jacob-consulting/django-crud-views/issues/213)" in b]
    assert len(recipe) == 1
    recipe = recipe[0]
    setting = recipe.index('CRUD_VIEWS_LABEL_MODE_DEFAULTS = {"card": "label"}')
    view = recipe.index('cv_card_actions_label_mode = "label"')
    button = recipe.index('CardAction(label_mode="label")')
    assert setting < view < button
    attribute = [b for b in views if "**Card label-mode attribute:**" in b]
    assert len(attribute) == 1
    flat = _flat(attribute[0])
    assert "reads None by default" in flat
    assert 'resolved string "both"' in flat
    assert "cv_get_card_actions_label_mode()" in flat
    assert "Python-level change" in flat
    assert "class-level" in flat
    assert "cv_label_mode" in flat
    assert "class or instance" in flat


def test_button_label_mode_check_reference():
    checks = _section(BUTTONS_MD.read_text(), "## System checks")
    assert "| ID | Level | Meaning |" in checks
    for check_id, setting in (("E106", "CRUD_VIEWS_CONTEXT_ACTIONS_LABEL_MODE"), ("E108", SETTING)):
        cells = _row(checks, f"`crud_views.{check_id}`")
        assert cells[1] == "error", check_id
        assert setting in cells[2], check_id
    e210 = _row(checks, "`viewset.E210`")
    assert e210[1] == "error"
    assert "`None` is accepted as unset" in e210[2]
    assert "`cv_card_actions_label_mode`" in e210[2]
    e211 = _row(checks, "`viewset.E211`")[2]
    assert e211.count("string or None") == 2
    menus = _row(_section(ACTION_MENUS_MD.read_text(), "## System checks"), "`viewset.E211`")[1]
    for scalar in ("cv_card_actions_label_mode", "cv_context_action_label_mode"):
        assert re.search(rf"`{scalar}` (is )?the string or None ", e211), scalar
        assert re.search(rf"`{scalar}` (is )?the string or None ", menus), scalar


def test_filter_toggle_reference_contract():
    """The compact filter-toggle contract (#262): declared key, no target-view default, three modes, real import."""
    text = CONTEXT_BUTTONS_MD.read_text()
    section = _section(text, "### The filter toggle")
    flat = _flat(section)
    assert "no target-view default" in flat
    assert "singular cv_context_action_label_mode does not change it" in flat
    assert "the steps of [Context label-mode resolution](action_menus.md#context-label-mode-resolution)" in flat
    # the resolution order is linked, not restated: no numbered steps in the compact contract
    assert not re.search(r"^\d+\. ", section, re.MULTILINE)

    # the examples use the existing API and the import path that actually works
    code = "\n".join(FENCE.findall(section))
    for fence in FENCE.findall(section):
        ast.parse(fence)
    assert 'CRUD_VIEWS_CONTEXT_ACTIONS_LABEL_MODE = {"filter": "both"}' in code
    assert 'FilterContextButton(label_mode="label")' in code
    assert "from crud_views.lib.view import FilterContextButton" in code
    assert 'FilterContextButton(key="search")' in section
    assert '{"search": "label"}' in section
    import crud_views.lib.view as view_package
    from crud_views.lib.view.buttons import FilterContextButton

    assert FilterContextButton().key == "filter"
    assert "FilterContextButton" in view_package.__all__
    assert view_package.FilterContextButton is FilterContextButton
    imports = _section(text, "## Import Paths")
    assert "from crud_views.lib.view import FilterContextButton" in imports

    # the captured setting map and the lazily read floor are told apart, with the existing-floor impact
    assert "read at startup" in flat
    assert "replaced whole" in flat
    assert "read on each render" in flat
    assert "already sets it" in flat
    assert "now changes the stock toggle" in flat

    # three modes: icon keeps title/tooltip, both shows icon and label, label has no icon hooks
    assert "unchanged markup" in _row(section, '`"icon"` (package floor)')[1]
    both = _row(section, '`"both"`')[1]
    assert "visible label" in both
    assert "no `title`, no tooltip" in both
    label = _row(section, '`"label"`')[1]
    for marker in ("no icon spans", "no host icon classes", "no icon-swap attributes"):
        assert marker in label, marker
    for marker in (
        "The label stays the same",
        "The default label Filter is translated",
        "label_template / label_template_code replace it",
        "receives the resolved cv_label_mode and owns its markup",
    ):
        assert marker in flat, marker

    # links: canonical resolution, settings table, JS contract, never folded, host placement; all anchors exist
    for target in (
        "(action_menus.md#context-label-mode-resolution)",
        "(settings.md#label-mode-configuration)",
        "(javascript.md#the-filter-toggle-contract)",
        "(action_menus.md#what-is-never-folded)",
        "(icons.md#host-placement)",
    ):
        assert target in section, target
        page, anchor = target.strip("()").split("#")
        assert anchor in _anchors(CONTEXT_BUTTONS_MD.parent / page), target
    assert "the-filter-toggle" in _anchors(CONTEXT_BUTTONS_MD)

    # the custom-template paragraph no longer names the filter as icon-only by construction
    custom = _flat(_section(text, "## ContextButton").split("### The filter toggle")[0])
    assert "the way the bundled" not in custom
    assert "context_action_filter.html passes its resolved cv_label_mode" in custom

    # the diagram's CUSTOM node: a whole-button template gets the resolved data and owns its markup
    rendered = _section(text, "## How a context button is rendered")
    node = re.search(r'CUSTOM\(\["([^"]*)"\]\)', rendered).group(1)
    assert "nothing below applies" not in node
    assert "cv_label_mode" in node
    assert "owns the markup" in node
    assert "filter toggle" in node

    # buttons.md: the filter passes its resolved mode to the class lookup; child fallback is icon-bearing only
    buttons = _flat(BUTTONS_MD.read_text())
    assert 'passes "icon", so context:<variant>:icon' not in buttons
    assert "and so does the filter toggle" in buttons
    assert "context:<variant>:<mode> reaches it" in buttons
    host = _flat(_section(BUTTONS_MD.read_text(), "### Container element and label"))
    assert 'icon-bearing modes ("icon" and "both")' in host
    assert 'In "label" mode it renders no icons at all' in host
    assert 'None and "" included' in host


def test_label_mode_defaults_document_every_location():
    # Phase 6 adds the "form" location (floor "label"); the full form-map documentation lands with 06-08
    from crud_views.lib.view.button_data import LOCATIONS

    text = SETTINGS_MD.read_text()
    menus = _section(text, "## Action menus")
    row = _row(menus, SETTING)
    config_row = _row(_section(text, "### Label-mode configuration"), f"`{SETTING}`")
    for location in sorted(LOCATIONS):
        assert f'`"{location}"`' in row[1], location
        assert f'`"{location}"`' in config_row[3], location
        assert f'"{location}": "{label_mode.LABEL_MODE_DEFAULTS[location]}"' in config_row[1], location
    flat = " ".join(_section(text, "### Label-mode configuration").split())
    assert (
        '.default_label_mode(location)` returns the floor of `"context"`, `"list"`, `"card"`, `"form"` or `"bulk"`'
        in flat
    )


# --- Phase 6: the form location, its whole-map resolution and its diagnostics (06-08) ---

E108_LOCATIONS = re.compile(r"button location \(([^)]*)\)")
FORM_MAP = "CRUD_VIEWS_FORM_ACTIONS_LABEL_MODE"


def _e108_locations(cell: str) -> set[str]:
    """The accepted-location clause of one E108 description: the parenthesized list after "button location"."""
    clauses = E108_LOCATIONS.findall(cell)
    assert len(clauses) == 1, clauses
    clause = clauses[0]
    # only quoted location names separated by commas: no mode token or prose may enter the location set
    assert re.fullmatch(r'`"[a-z-]+"`(, `"[a-z-]+"`)*', clause), clause
    return set(re.findall(r'`"([a-z-]+)"`', clause))


def test_e108_rows_list_exactly_the_button_locations():
    from crud_views.lib.view.button_data import LOCATIONS

    rows = {
        BUTTONS_MD: lambda checks: _row(checks, "`crud_views.E108`")[2],
        ACTION_MENUS_MD: lambda checks: _row(checks, "`crud_views.E108`")[1],
    }
    for page, cell_of in rows.items():
        checks = _section(page.read_text(), "## System checks")
        cell = cell_of(checks)
        assert _e108_locations(cell) == set(LOCATIONS), page.name
        # severity, meaning and the separate mode vocabulary are unchanged
        assert "error" in _row(checks, "`crud_views.E108`")[1]
        assert f"`{SETTING}` is not a dict" in cell, page.name
        assert 'not exactly `"label"`, `"icon"` or `"both"`' in cell, page.name
        # the guard is row-scoped: dropping form from the row, or adding an unknown location, must fail it
        assert _e108_locations(cell.replace(', `"form"`', "")) != set(LOCATIONS)
        assert _e108_locations(cell.replace('`"form"`', '`"form"`, `"menu"`')) != set(LOCATIONS)


def _crispy_form_buttons(form, actions):
    """The <button> elements of a real {% crispy form helper %} render of one FormActions group."""
    from crispy_forms.bootstrap import FormActions
    from crispy_forms.helper import FormHelper
    from crispy_forms.layout import Layout

    helper = FormHelper()
    helper.form_tag = False
    helper.layout = Layout(FormActions(*actions))
    markup = Template("{% load crispy_forms_tags %}{% crispy form helper %}").render(
        Context({"form": form, "helper": helper})
    )
    doc = lxml_html.fragment_fromstring(markup, create_parent="div")
    return {el.get("name"): el for el in doc.cssselect("button")}


def _mode_of(button) -> str:
    """The rendered label mode of a bundled form leaf, read from its DOM."""
    hidden = button.cssselect("span.visually-hidden")
    if hidden:
        assert button.get("title") == hidden[0].text
        assert button.get("data-cv-tooltip") == "form"
        assert len(button.cssselect("i")) == 1
        return "icon"
    assert button.get("title") is None
    assert button.get("data-cv-tooltip") is None
    return "both" if button.cssselect("i") else "label"


def _documented_assignments(text: str, name: str) -> list:
    found = []
    for block in FENCE.findall(text):
        if name not in block:
            continue
        for node in ast.parse(block).body:
            if isinstance(node, ast.Assign) and [getattr(t, "id", None) for t in node.targets] == [name]:
                found.append(ast.literal_eval(node.value))
    return found


def test_documented_form_map_renders_and_only_the_floor_is_live(monkeypatch):
    """The settings.md form recipe through real crispy rendering, with the startup snapshot vs the lazy floor."""
    from django import forms

    from crud_views.lib.crispy import Button, Submit
    from crud_views.lib.settings import crud_views_settings

    (documented,) = _documented_assignments(SETTINGS_MD.read_text(), FORM_MAP)
    assert documented == {"submit": "both", "cancel": "icon"}

    def modes():
        buttons = _crispy_form_buttons(
            forms.Form(),
            [
                Submit("submit", "Save"),
                Button("reset", "Back", data_cv_cancel_url="/back/"),
                Submit("delete", "Delete", slot="form:delete"),
            ],
        )
        assert buttons["reset"].get("data-cv-cancel-url") == "/back/"
        assert [b.text_content().strip() for b in buttons.values()] == ["Save", "Back", "Delete"]
        return {name: _mode_of(button) for name, button in buttons.items()}

    # the map is a startup snapshot: tests set it on the settings singleton, as the docs say
    monkeypatch.setattr(crud_views_settings, "form_actions_label_mode", documented)
    assert modes() == {"submit": "both", "reset": "icon", "delete": "label"}
    with override_settings(**{FORM_MAP: {"submit": "label"}}):
        assert modes() == {"submit": "both", "reset": "icon", "delete": "label"}
        # the floor is read per render, for the kind the selected map does not name only
        with override_settings(CRUD_VIEWS_LABEL_MODE_DEFAULTS={"form": "both"}):
            assert modes() == {"submit": "both", "reset": "icon", "delete": "both"}
    assert modes() == {"submit": "both", "reset": "icon", "delete": "label"}


def test_documented_view_form_map_renders(monkeypatch):
    """The action_menus.md owner example: the view's whole map wins over the setting, unnamed kinds take the floor."""
    from django import forms

    from crud_views.lib.crispy import Button, Submit
    from crud_views.lib.settings import crud_views_settings
    from tests.test1.app.views import AuthorCreateView, cv_author

    section = _section(ACTION_MENUS_MD.read_text(), "### Form label-mode resolution")
    (documented,) = [
        ast.literal_eval(node.value)
        for block in FENCE.findall(section)
        for cls in ast.parse(block).body
        if isinstance(cls, ast.ClassDef)
        for node in cls.body
        if isinstance(node, ast.Assign) and [t.id for t in node.targets] == ["cv_form_actions_label_mode"]
    ]
    assert documented == {"submit": "both"}

    class Owned(forms.Form):
        cv_view = AuthorCreateView

    monkeypatch.setattr(cv_author, "form_actions_label_mode", None)
    monkeypatch.setattr(crud_views_settings, "form_actions_label_mode", {"cancel": "icon"})
    monkeypatch.setattr(AuthorCreateView, "cv_form_actions_label_mode", documented)
    buttons = _crispy_form_buttons(Owned(), [Submit("submit", "Save"), Button("reset", "Back")])
    # selected whole: the setting's cancel entry is not read, cancel takes the "form" floor
    assert {name: _mode_of(b) for name, b in buttons.items()} == {"submit": "both", "reset": "label"}
    # {} selects an empty map: every kind takes the floor
    monkeypatch.setattr(AuthorCreateView, "cv_form_actions_label_mode", {})
    buttons = _crispy_form_buttons(Owned(), [Submit("submit", "Save"), Button("reset", "Back")])
    assert {name: _mode_of(b) for name, b in buttons.items()} == {"submit": "label", "reset": "label"}


def test_form_label_mode_reference_contract():
    from crud_views.lib.button_classes import FORM_KINDS

    settings_text = SETTINGS_MD.read_text()
    row = _row(_section(settings_text, "## Action menus"), FORM_MAP)
    assert row[2] == "`dict[str, str]`"
    assert row[3] == "`{}`"
    for kind in FORM_KINDS:
        assert f"`{kind}`" in row[1], kind
    for marker in ('`"form"` entry of `CRUD_VIEWS_LABEL_MODE_DEFAULTS`', '`"label"`', "Read at startup", "E106"):
        assert marker in row[1], marker

    config = _section(settings_text, "### Label-mode configuration")
    expected = {
        f"`{FORM_MAP}`": ("replace", "setting", "form kind"),
        "`ViewSet` `form_actions_label_mode`": ("replace", "ViewSet", "form kind"),
        "`CrudView` `cv_form_actions_label_mode`": ("replace", "view owning the form", "form kind"),
    }
    for knob, (merge, layer, keys) in expected.items():
        cells = _row(config, knob)
        assert merge in cells[1], (knob, cells)
        assert layer in cells[2], (knob, cells)
        assert keys in cells[3], (knob, cells)
    for knob in list(expected)[1:]:
        assert "`None` inherits" in _row(config, knob)[1]
        assert "`{}` selects an empty map" in _row(config, knob)[1]
    flat = _flat(config)
    assert "(action_menus.md#form-label-mode-resolution)" in config
    for marker in (
        "CRUD_VIEWS_LABEL_MODE_DEFAULTS is read on every call",
        "read once at startup into the crud_views_settings object",
        "An override_settings of one of these maps in a test does not change rendering",
        "monkeypatch.setattr",
        "override_settings(CRUD_VIEWS_LABEL_MODE_DEFAULTS=...) does change the floor",
        'cv_get_action_label_mode("form", kind)',
    ):
        assert marker in flat, marker

    menus = ACTION_MENUS_MD.read_text()
    label = _section(menus, "## Label mode")
    for cells in (
        ("Django settings", f"`{FORM_MAP}`"),
        ("`ViewSet`", "`form_actions_label_mode`"),
        ("`CrudView`", "`cv_form_actions_label_mode`"),
        ("Getter", "`cv_get_form_actions_label_mode()`"),
    ):
        assert _row(label, cells[0])[3] == cells[1], cells
    assert "\n### Form label-mode resolution\n" in label

    section = _section(menus, "### Form label-mode resolution")
    steps = [s.replace("\n", " ") for s in re.findall(r"^\d+\. (.+?)(?=^\d+\. |\n\n)", section, re.M | re.S)]
    owner, mode = steps[:3], steps[3:]
    for step, marker in zip(owner, ("`cv_view` of the form", "helper of the current", "of the page"), strict=True):
        assert marker in step, (marker, step)
    assert len(mode) == 2
    assert "selected whole" in mode[0]
    assert "if it names the kind" in mode[0]
    assert FORM_MAP in mode[0]
    assert '`default_label_mode("form")`' in mode[1]
    assert '`"label"`' in mode[1]
    flat = _flat(section)
    for marker in (
        "is not None; the lookup stops there",
        "falsey object is an owner",
        "An ordinary Django view as owner, or no owner at all",
        "never borrowed",
        "never reported",
        "{} selects an empty map",
        "never a lower map",
        'cv_get_action_label_mode("form", kind)',
    ):
        assert marker in flat, marker

    # the form-only diagnostic policy, with the unchanged context / list rule named
    checks = _bullets(_section(menus, "### Form checks"))
    by_id = {re.match(r"- `([^`]+)`", b).group(1): _flat(b) for b in checks}
    assert set(by_id) == {"viewset.E211", "viewset.E210", "viewset.W291", "crud_views.E106", "crud_views.E108"}
    assert "not None or a dict" in by_id["viewset.E211"]
    assert "not a string" in by_id["viewset.E211"]
    assert "one error per entry" in by_id["viewset.E210"]
    assert "map order" in by_id["viewset.E210"]
    assert "valid mode" in by_id["viewset.W291"]
    assert "own map" in by_id["viewset.W291"]
    assert "unknown kind is an error" in by_id["crud_views.E106"]
    assert "construction" in by_id["crud_views.E106"]
    assert "Neither emits W291" in by_id["crud_views.E106"]
    body = _flat(_section(menus, "### Form checks"))
    assert "whole map one viewset.E211" in body
    for marker in (
        "CrispyDeleteForm checks delete (delete_icon) and cancel",
        "checks submit (submit_icon) and cancel",
        "filter helper checks filter-submit and filter-reset",
        "never instantiated",
        'submit_icon="unknown:save"',
        "maps its name to None",
        "raises ValueError naming its form kind",
    ):
        assert marker in body, marker

    # buttons.md: the form contract, its finite slot rule and the separate key set
    buttons = BUTTONS_MD.read_text()
    forms_section = _section(buttons, "## Forms")
    assert "\n### The form leaf contract\n" in forms_section
    assert "\n### Literal text\n" in forms_section
    from crud_views.lib.view.button_data import FORM_LEAF_KEYS

    leaf = _section(buttons, "### The form leaf contract")
    documented_keys = {
        re.match(r"\| `(cv_[a-z_]+)` \|", line).group(1)
        for line in leaf.splitlines()
        if re.match(r"\| `cv_[a-z_]+` \|", line)
    }
    assert documented_keys == set(FORM_LEAF_KEYS)
    flat = _flat(forms_section)
    for marker in (
        "raises ValueError when it renders",
        "stays a crispy input",
        "never rendered as template code",
        "{{ request.user }}",
        'present only in "icon" mode',
        "present only for kind cancel",
    ):
        assert marker in flat, marker


def _migration_e108_paragraph(text: str) -> str:
    """The unique Step zero paragraph that begins with the E108 reports clause, whitespace-normalized."""
    step_zero = _section(text, "## Step zero: run the checks")
    paragraphs = [" ".join(p.split()) for p in step_zero.split("\n\n")]
    found = [p for p in paragraphs if p.startswith(f"`crud_views.E108` reports a `{SETTING}`")]
    assert len(found) == 1, found
    return found[0]


def test_migration_e108_location_inventory():
    from crud_views.lib.view.button_data import LOCATIONS

    text = MIGRATING_MD.read_text()
    paragraph = _migration_e108_paragraph(text)
    assert _e108_locations(paragraph) == set(LOCATIONS)
    # the separate mode vocabulary and the strict / non-strict runtime guidance are unchanged
    for marker in (
        'a mode that is not exactly `"label"`, `"icon"` or `"both"`',
        "At render an unknown key is ignored.",
        "An invalid mode raises `ValueError` in strict mode (`CRUD_VIEWS_STRICT`, which defaults to `DEBUG`)",
        "otherwise it logs one warning and the location falls back to its theme registration, then its package floor.",
    ):
        assert marker in paragraph, marker
    # paragraph-scoped: a form mention elsewhere (the Form buttons section, the reference tables) cannot satisfy it
    assert "## Form buttons" in text
    for broken in (
        text.replace('`"card"`, `"form"`, `"bulk"`) and a mode', '`"card"`, `"bulk"`) and a mode'),
        text.replace('`"form"`, `"bulk"`) and a mode', '`"form"`, `"bulk"`, `"menu"`) and a mode'),
    ):
        assert broken != text
        assert _e108_locations(_migration_e108_paragraph(broken)) != set(LOCATIONS)
    gone = text.replace(paragraph.split(" (")[0], "Run the checks.", 1)
    assert gone != text
    try:
        _migration_e108_paragraph(gone)
    except AssertionError:
        pass
    else:
        raise AssertionError("a missing E108 paragraph must fail the guard")


def test_form_buttons_breaking_entry_pairs_with_migration():
    changelog = CHANGELOG_MD.read_text()
    release = current_release_section(changelog, version="1.0.0rc1")
    entries = [b for b in _bullets(_subsection(release, "### Breaking")) if b.startswith("- **Form buttons**")]
    assert len(entries) == 1
    entry = _flat(entries[0])
    for marker in (
        "<button>",
        'input[type="submit"]',
        "delete=Delete",
        "confirmation field",
        "search-the-site",
        "{{ request.user }}",
        "input.value becomes cv_value",
        "raises ValueError when it renders",
        "helper.add_input()",
        "helper.inputs = [] no longer removes them; override the filter helper's get_form_actions() to return None",
        "CRUD_VIEWS_STRICT",
        "(docs/migrating-1.0.md#form-buttons)",
    ):
        assert marker in entry, marker
    assert "form-buttons" in _anchors(MIGRATING_MD)

    section = _flat(_section(MIGRATING_MD.read_text(), "## Form buttons"))
    for marker in (
        'input[type="submit"]',
        "delete=Delete",
        '{"confirm": True} alone keeps working',
        "search-the-site",
        "{{ request.user }}",
        "{{ cv_value }}",
        "raises ValueError when the button renders",
        "form:<kind>:<mode>",
        "helper.inputs = []",
        "get_form_actions() to return None",
        "Nothing warns",
        "add_input(Submit(...))",
        "mb-3",
        "(reference/theme.md#custom-form-button-templates)",
        "(reference/list_view.md#removing-the-filter-buttons)",
        "(reference/buttons.md#literal-text)",
        "(reference/icons.md#form-buttons)",
    ):
        assert marker in section, marker
    # one Added entry names the new public API; the existing Added-bullet prefix stays unique
    added = _bullets(_subsection(release, "### Added"))
    assert len([b for b in added if b.startswith(f"- `{FORM_MAP}`")]) == 1
    assert len([b for b in added if b.startswith(f"- `{SETTING}` sets")]) == 1


def test_removed_card_alias_reference_contract():
    card = CARD_MD.read_text()
    assert "| `no_label` |" not in card
    assert "CardAction.no_label has been removed" in _flat(card)
    assert "False" in card
    assert "None" in card
    assert 'label_mode="icon"' in card
    assert "currently still renders icon-only" not in card
    assert "and `no_label` is not set" not in card
    assert "unrelated extra" in card
    menus = ACTION_MENUS_MD.read_text()
    assert "no_label" not in _section(menus, "### Card label-mode resolution")
    assert "superseded alias" not in menus
    buttons = _flat(BUTTONS_MD.read_text())
    assert "A stray cv_no_label key is ignored" in buttons
    assert "absent from the projected leaf data" in buttons


def test_example_enables_form_both_only():
    tree = ast.parse((ROOT / "examples" / "bootstrap5" / "project" / "settings.py").read_text())
    values = [
        ast.literal_eval(node.value)
        for node in tree.body
        if isinstance(node, ast.Assign) and [getattr(t, "id", None) for t in node.targets] == [SETTING]
    ]
    assert values == [{"form": "both"}]
