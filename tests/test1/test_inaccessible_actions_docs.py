"""#494: the reference of inaccessible actions, its published fences and the pages that point to it."""

from collections import OrderedDict
from types import MappingProxyType
from uuid import uuid4

import pytest

from crud_views.lib import check
from crud_views.lib.settings import CrudViewsSettings
from crud_views.lib.views import DeleteViewPermissionRequired, ListView
from crud_views.lib.viewset import _REGISTRY, _REGISTRY_LOCK, ViewSet
from tests.test1.app.models import Publisher
from tests.test1.changelog import current_release_section
from tests.test1.test_ancestor_docs import _fence
from tests.test1.test_label_mode_docs import DOCS, _anchors, _bullets, _flat, _row, _section

REFERENCE = DOCS / "reference"
PAGE = REFERENCE / "inaccessible_actions.md"
CONFIGURATION = "## Configuration"
BY_REASON = "## A mode for each reason"
ASKING = "## Asking for the mode"
DISABLED = '## What "disabled" renders'
MAPPING = {"permission": "hide", "state": "disable"}


@pytest.fixture
def restore_registry():
    """A ViewSet built for a fence registers views, and the vocabulary cache is keyed by their number."""
    with _REGISTRY_LOCK:
        registry = dict(_REGISTRY)
    vocabulary = dict(check._VOCAB_CACHE)
    yield
    with _REGISTRY_LOCK:
        _REGISTRY.clear()
        _REGISTRY.update(registry)
    check._VOCAB_CACHE.clear()
    check._VOCAB_CACHE.update(vocabulary)


def _viewset() -> ViewSet:
    """A fresh ViewSet with a list view: the delete view of a fence cancels to list (viewset.E256)."""
    viewset = ViewSet(model=Publisher, name="inaccessible_docs_" + uuid4().hex)
    type("PublisherListView", (ListView,), {"__module__": __name__, "cv_viewset": viewset})
    return viewset


def _namespace() -> dict:
    """The names the fences use without importing them, with a ViewSet of its own as cv_publisher."""
    return {
        "__name__": __name__,
        "DeleteViewPermissionRequired": DeleteViewPermissionRequired,
        "cv_publisher": _viewset(),
    }


def _run(heading: str, namespace: dict) -> dict:
    exec(compile(_fence(PAGE, heading), f"{PAGE}:{heading}", "exec"), namespace)
    return namespace


def _messages(view_cls) -> list[tuple[str, str]]:
    return [(m.id, m.msg) for c in view_cls.checks() for m in c.messages()]


def test_published_fences_run(restore_registry):
    # the second fence calls the class the first one defines, so both run in one namespace
    published = _run(BY_REASON, _namespace())
    view = published["PublisherDeleteView"]
    assert view.cv_viewset is published["cv_publisher"]
    assert view.cv_inaccessible_actions == MAPPING
    assert _messages(view) == []
    assert ViewSet(model=Publisher, name="inaccessible_docs_" + uuid4().hex, inaccessible_actions=MAPPING)
    assert CrudViewsSettings(inaccessible_actions=view.cv_inaccessible_actions).check_messages == []

    _run(ASKING, published)
    assert published["permission_mode"] == "hide"
    assert published["state_mode"] == "disable"

    # the Configuration fence defines a delete view too, so it gets a ViewSet of its own
    configured = _run(CONFIGURATION, _namespace())
    view = configured["PublisherDeleteView"]
    assert view.cv_viewset is configured["cv_publisher"] is not published["cv_publisher"]
    assert view.cv_inaccessible_actions == "disable"
    assert _messages(view) == []
    assert view.cv_get_inaccessible_action_mode("permission") == "disable"
    assert view.cv_get_inaccessible_action_mode("state") == "disable"


def test_configuration_table_shows_the_mapping_on_three_layers():
    table = _section(PAGE.read_text(), CONFIGURATION)
    for place, attribute, default in (
        ("Django settings", "CRUD_VIEWS_INACCESSIBLE_ACTIONS", '"hide" (default)'),
        ("`ViewSet`", "inaccessible_actions", "None (use the setting)"),
        ("`CrudView`", "cv_inaccessible_actions", "None (use the ViewSet)"),
    ):
        cells = _row(table, place)
        assert len(cells) == 3, place
        assert cells[1] == f"`{attribute}`", place
        values = _flat(cells[2])
        assert values.startswith(default), place
        for word in ('"hide"', '"disable"', "mapping", '"permission"', '"state"'):
            assert word in values, (place, word)


def test_reference_states_precedence_read_only_and_exceptions():
    text = PAGE.read_text()
    page = _flat(text)
    for phrase in (
        "The first layer that declares a value supplies the whole value",
        "A mapping is never completed from another layer",
        "Treat it as read-only",
        "With nothing declared on any layer, a refused control is hidden",
        "raises ValueError",
        "raises ImproperlyConfigured when a refused control is resolved",
        "A usable action never raises",
        "The mode decides only what is rendered",
        "the target view checks the request as before",
        "redeclares the field inaccessible_actions with a default",
    ):
        assert phrase in page, phrase
    # a published fence imports nothing private (T-08.6-11)
    assert "visibility" not in text


def test_existing_anchors_and_configuration_fence_remain():
    assert "cv_inaccessible_actions" in _fence(PAGE, CONFIGURATION)
    anchors = _anchors(PAGE)
    for anchor in (
        "configuration",
        "custom-button-templates",
        "missing-core-permission-declarations",
        "what-disabled-renders",
    ):
        assert anchor in anchors, anchor


def test_reference_names_places_and_dict_only_rule():
    text = PAGE.read_text()
    opening = _flat(text.split(f"\n{CONFIGURATION}\n", 1)[0])
    for place in (
        "context-button toolbar",
        "list row actions",
        "card actions",
        "action menu",
        "child table links (LinkChildColumn)",
        "detail-link column",
    ):
        assert place in opening, place

    by_reason = _flat(_section(text, BY_REASON))
    for phrase in (
        "A dict, or an instance of a subclass of dict, is accepted",
        "types.MappingProxyType, is rejected",
        "only when it is a plain dict with plain string keys and values",
        "StrEnum member, as an unsupported value",
    ):
        assert phrase in by_reason, phrase
    # the first two statements, checked against the setting check
    assert CrudViewsSettings(inaccessible_actions=OrderedDict(MAPPING)).check_messages == []
    rejected = CrudViewsSettings(inaccessible_actions=MappingProxyType(MAPPING)).check_messages
    assert [message.id for message in rejected] == ["crud_views.E104"]

    disabled = _section(text, DISABLED)
    for phrase in (
        "every disabled action button",
        "LinkChildColumn",
        "<span data-cv-disabled",
        "crud_views/columns/child_disabled.html",
        'button[data-cv-disabled="state"]',
    ):
        assert phrase in _flat(disabled), phrase
    assert "](templates.md#snippet-variables)" in disabled
    assert "snippet-variables" in _anchors(REFERENCE / "templates.md")

    copied = _flat(_section(text, "### Overridden tag templates"))
    assert "for a state refusal cv_access is True and cv_action_enabled is False" in copied
    assert "In disable mode cv_access stays False" not in copied


BY_REASON_LINK = "](inaccessible_actions.md#a-mode-for-each-reason)"


def test_settings_row_names_the_mapping():
    cells = _row((REFERENCE / "settings.md").read_text(), "CRUD_VIEWS_INACCESSIBLE_ACTIONS")
    # _row splits on pipes, so a raw pipe in the type cell would give a fifth cell
    assert len(cells) == 4
    description = _flat(cells[1])
    for word in ('"hide"', '"disable"', "mapping", '"permission"', '"state"'):
        assert word in description, word
    assert "](inaccessible_actions.md)" in cells[1]
    assert BY_REASON_LINK in cells[1]
    assert "a-mode-for-each-reason" in _anchors(PAGE)
    assert cells[2] == "`str` or `dict`"
    assert cells[3] == "`hide`"


def test_templates_and_manage_pages_describe_the_mapping():
    # written by task 08.6-02-03; this page is pinned here and not edited by this plan
    manage = _flat(_section((REFERENCE / "manage.md").read_text(), "## Templates and actions"))
    for phrase in (
        "{'permission': 'hide', 'state': 'disable'}",
        "one source label",
        "plain dict with plain string keys and values",
        "toolbar",
        "raises ImproperlyConfigured",
    ):
        assert phrase in manage, phrase

    snippets = _section((REFERENCE / "templates.md").read_text(), "## Snippet variables")
    child = snippets.split("- A `LinkChildColumn` template", 1)[1]
    assert "With a mapping, the cell follows the entry for the refusal reason" in _flat(child)
    assert BY_REASON_LINK in child

    columns = _section((REFERENCE / "list_view.md").read_text(), "### Column Types")
    assert "With a mapping on the child target, the entry for the refusal reason decides" in _flat(columns)
    assert BY_REASON_LINK in columns


def test_access_pages_point_to_the_mapping():
    guide = (REFERENCE / "permissions_and_access.md").read_text()
    links = (REFERENCE / "link_access.md").read_text()
    for passage in (
        _section(guide, "### Disable editing after publication"),
        # the part before the subsections: the link of a later subsection must not stand in for it
        _section(links, "## Permission by parent").split("\n### ", 1)[0],
    ):
        assert "may also declare a mapping that gives a mode for each refusal reason" in _flat(passage)
        assert BY_REASON_LINK in passage

    child_cell = _section(links, "### Built-in table links")
    assert "With a mapping on the child target, the entry for the refusal reason decides" in _flat(child_cell)
    assert BY_REASON_LINK in child_cell


def test_stability_inventory_names_the_method():
    stability = (DOCS / "development" / "stability.md").read_text()
    (inventory,) = (part for part in stability.split("\n\n") if "**Declared attributes and hooks**" in part)
    assert inventory.startswith("**Declared attributes and hooks**")
    promise = _flat(inventory)
    assert "CrudView.cv_get_inaccessible_action_mode(cls, reason: str) -> str" in promise
    for name in (
        "attribute cv_inaccessible_actions",
        "ViewSet argument inaccessible_actions",
        "setting CRUD_VIEWS_INACCESSIBLE_ACTIONS",
        '"hide", "disable" or a mapping with the keys "permission" and "state"',
    ):
        assert name in promise, name
    assert "](../reference/inaccessible_actions.md#asking-for-the-mode)" in inventory
    assert "asking-for-the-mode" in _anchors(PAGE)


def test_changelog_added_entry():
    release = current_release_section()
    assert release.count("#494") == 1
    (entry,) = [item for item in _bullets(_section(release, "### Added")) if "(#494)" in item]
    assert "](docs/reference/inaccessible_actions.md#a-mode-for-each-reason)" in entry
    assert "a-mode-for-each-reason" in _anchors(PAGE)
    text = _flat(entry)
    for phrase in (
        'a mapping with the keys "permission" and "state"',
        "CrudView.cv_get_inaccessible_action_mode(reason)",
        'The modes "hide" and "disable" and the defaults are unchanged',
        "ImproperlyConfigured when a refused control is resolved",
        "no longer falls through to a lower layer",
    ):
        assert phrase in text, phrase
    assert "#494" not in _section(release, "### Breaking")


STRICT_LINK = "[CRUD_VIEWS_STRICT](settings.md#basic-settings)"


def test_pages_limit_the_raise_to_strict_mode():
    # every passage that names the raise also names its condition, and says what happens with strict mode off
    text = PAGE.read_text()
    (entry,) = [item for item in _bullets(_section(current_release_section(), "### Added")) if "(#494)" in item]
    passages = (
        (
            "asking for the mode",
            _section(text, ASKING),
            (
                f"In strict mode ({STRICT_LINK}, default DEBUG), a value that is neither a mode nor a complete"
                " mapping raises ImproperlyConfigured when a refused control is resolved",
                "With strict mode off, such a value hides the refused control and logs a warning",
                'it raises ImproperlyConfigured in strict mode, and otherwise logs the warning and returns "hide"',
            ),
        ),
        (
            "system checks",
            _section(text, "## System checks"),
            (
                "In strict mode, a default there that is neither a mode nor a complete mapping raises"
                " ImproperlyConfigured when a refused control is resolved",
                "With strict mode off, the control is hidden and a warning is logged",
            ),
        ),
        (
            "manage page",
            _section((REFERENCE / "manage.md").read_text(), "## Templates and actions"),
            (
                f"In strict mode ({STRICT_LINK}) a request raises ImproperlyConfigured",
                "With strict mode off, that button is hidden and a warning is logged",
            ),
        ),
        (
            "changelog",
            entry,
            (
                "In strict mode (CRUD_VIEWS_STRICT), an invalid declaration",
                "now raises ImproperlyConfigured when a refused control is resolved. With strict mode off, the"
                " control is hidden and a warning is logged",
            ),
        ),
    )
    for name, passage, phrases in passages:
        for phrase in phrases:
            assert phrase in _flat(passage), (name, phrase)
    assert "basic-settings" in _anchors(REFERENCE / "settings.md")

    # the row of the setting names the refused control as one of the cases strict mode raises for
    strict = _row((REFERENCE / "settings.md").read_text(), "CRUD_VIEWS_STRICT")[1]
    assert "that are otherwise logged and skipped raise instead" in strict
    assert "an invalid [cv_inaccessible_actions](inaccessible_actions.md#asking-for-the-mode) value" in _flat(strict)
    assert "on a refused control" in strict
