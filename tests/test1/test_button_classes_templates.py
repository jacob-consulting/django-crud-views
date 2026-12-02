import ast
import re
import uuid
from pathlib import Path
from types import SimpleNamespace

import pytest
from django.contrib.auth.models import User
from django.forms import BooleanField
from django.template import Context, Template
from django.template.loader import render_to_string
from django.test import Client, RequestFactory, override_settings
from django.urls import reverse
from django.utils import translation
from lxml import html

from crud_views.lib.button_classes import DEFAULT_BUTTON_CLASSES, FORM_KINDS, VARIANT_LOCATIONS
from crud_views.lib.view.button_data import LOCATIONS, cv_button_data
from crud_views.lib.view.label_mode import LABEL_MODES
from crud_views_experimental.apps import CrudViewsExperimentalConfig
from crud_views_workflow.apps import CrudViewsWorkflowConfig
from tests.lib.helper.user import user_viewset_permission

ACTION_LOCATIONS = frozenset({"context", "list", "card"})


@pytest.mark.django_db
def test_manage_default_rows_and_help_resolve_project_classes(client, cv_author, user_author_view):
    from django.contrib.auth.models import Group

    from crud_views.lib.settings import crud_views_settings

    user_author_view.groups.add(Group.objects.get_or_create(name=crud_views_settings.manage_group)[0])
    client.force_login(user_author_view)
    with override_settings(
        CRUD_VIEWS_BUTTON_CLASSES={
            "manage:row-default": "project-default",
            "manage:help": "project-help",
            "manage:badge-permission": "project-permission",
            "manage:badge-group": "project-group",
        }
    ):
        doc = html.fromstring(client.get("/author/manage/").content)
    rows = doc.cssselect("[data-cv-default-row]")
    assert rows
    assert all(row.get("class") == "project-default" for row in rows)
    assert not any(row.cssselect("td.text-muted") for row in rows), (
        "The registered row class owns default value styling"
    )
    assert doc.cssselect("#cv-manage-views .project-group")
    assert doc.cssselect("#cv-manage-views .project-permission")
    links = doc.cssselect("a[data-cv-manage-help]")
    assert links
    assert all(link.get("class") == "project-help" for link in links)


SRC = Path(__file__).resolve().parents[2] / "src"
TOKEN = re.compile(r"(?<![\w-])btn(?:-[\w-]+)?(?![\w-])")
LITERAL = re.compile(r"""\{%\s*cv_button_class\s+(["'])([^"']+)\1\s+(["'])([^"']+)\3""")
EXEMPT_TOKENS = {"btn-close"}
EXEMPT_FILES = {"crud_views/lib/button_classes.py"}


def _mask_app_defaults(source, rel):
    """Allow only declared default values; token counts cannot enforce their source location."""
    if rel == "crud_views_experimental/apps.py":
        class_name = "CrudViewsExperimentalConfig"
        expected = {"experimental-navigation-tree:toggle": "btn btn-outline-secondary p-2"}
    elif rel == "crud_views_workflow/apps.py":
        class_name = "CrudViewsWorkflowConfig"
        expected = {
            f"workflow:transition-{variant}": f"btn btn-{variant}"
            for variant in ("primary", "secondary", "success", "danger", "warning", "info", "light", "dark")
        }
    else:
        return source
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return source
    # AST columns are UTF-8 byte offsets; preserve all newlines and unrelated source bytes.
    lines = source.encode().splitlines(keepends=True)
    for cls in tree.body:
        if not isinstance(cls, ast.ClassDef) or cls.name != class_name:
            continue
        for declaration in cls.body:
            if not (
                isinstance(declaration, ast.AnnAssign)
                and isinstance(declaration.target, ast.Name)
                and declaration.target.id == "crud_views_button_class_defaults"
                and isinstance(declaration.value, ast.Dict)
            ):
                continue
            for key, value in zip(declaration.value.keys, declaration.value.values, strict=True):
                if not (
                    isinstance(key, ast.Constant)
                    and isinstance(key.value, str)
                    and isinstance(value, ast.Constant)
                    and key.value in expected
                    and value.value == expected[key.value]
                ):
                    continue
                for index in range(value.lineno - 1, value.end_lineno):
                    start = value.col_offset if index == value.lineno - 1 else 0
                    end = value.end_col_offset if index == value.end_lineno - 1 else len(lines[index].rstrip(b"\r\n"))
                    lines[index] = lines[index][:start] + b" " * (end - start) + lines[index][end:]
    return b"".join(lines).decode()


@pytest.mark.parametrize(
    "rel,body,extra,offending",
    [
        ("crud_views_workflow/apps.py", '"workflow:transition-success": "btn btn-success"', "", False),
        ("crud_views_workflow/apps.py", '"workflow:transition-success": "btn btn-success"', 'other = "btn"', True),
        ("crud_views_workflow/apps.py", '"workflow:transition-success": "btn btn-purple"', "", True),
        ("crud_views_workflow/apps.py", '"workflow:transition-purple": "btn btn-purple"', "", True),
        ("other/apps.py", '"workflow:transition-success": "btn btn-success"', "", True),
    ],
)
def test_workflow_literal_allowance_is_bounded(rel, body, extra, offending):
    source = f"class CrudViewsWorkflowConfig:\n    crud_views_button_class_defaults: dict = {{{body}}}\n{extra}\n"
    masked = _mask_app_defaults(source, rel)
    assert bool(TOKEN.findall(masked)) is offending
    assert masked.count("\n") == source.count("\n")
    assert TOKEN.findall(_mask_app_defaults(source.replace(": dict =", "="), rel))


@pytest.mark.parametrize(
    "rel,cls,body,extra,offending",
    [
        (
            "crud_views_experimental/apps.py",
            "CrudViewsExperimentalConfig",
            '"experimental-navigation-tree:toggle": "btn btn-outline-secondary p-2"',
            "",
            False,
        ),
        (
            "crud_views_experimental/apps.py",
            "CrudViewsExperimentalConfig",
            '"experimental-navigation-tree:toggle": "btn btn-outline-secondary p-2"',
            'other = "btn"',
            True,
        ),
        (
            "crud_views_experimental/apps.py",
            "CrudViewsExperimentalConfig",
            '"experimental-navigation-tree:toggle": "btn btn-danger"',
            "",
            True,
        ),
        (
            "crud_views_experimental/apps.py",
            "CrudViewsExperimentalConfig",
            '"experimental-navigation-tree:unknown": "btn btn-outline-secondary p-2"',
            "",
            True,
        ),
        (
            "other/apps.py",
            "CrudViewsExperimentalConfig",
            '"experimental-navigation-tree:toggle": "btn btn-outline-secondary p-2"',
            "",
            True,
        ),
        (
            "crud_views_experimental/apps.py",
            "OtherConfig",
            '"experimental-navigation-tree:toggle": "btn btn-outline-secondary p-2"',
            "",
            True,
        ),
    ],
)
def test_experimental_literal_allowance_is_bounded(rel, cls, body, extra, offending):
    source = f"class {cls}:\n    crud_views_button_class_defaults: dict = {{{body}}}\n{extra}\n"
    masked = _mask_app_defaults(source, rel)
    assert bool(TOKEN.findall(masked)) is offending
    assert masked.count("\n") == source.count("\n")
    assert TOKEN.findall(_mask_app_defaults(source.replace(": dict =", "="), rel))


def _shipped_files():
    for pattern in ("*/templates/**/*.html", "*/static/**/*.js", "**/*.py"):
        for path in SRC.glob(pattern):
            if "/vendor/" in path.as_posix():
                continue
            yield path


def test_no_button_class_literal_in_shipped_templates_python_or_js():
    offenders = set()
    scanned = {"html": 0, "js": 0, "py": 0}
    for path in _shipped_files():
        rel = path.relative_to(SRC).as_posix()
        scanned[path.suffix.lstrip(".")] += 1
        if rel in EXEMPT_FILES:
            continue
        for token in TOKEN.findall(_mask_app_defaults(path.read_text(), rel)):
            if token not in EXEMPT_TOKENS:
                offenders.add((rel, token))
    assert all(scanned.values()), scanned
    assert sorted(offenders) == []


def _assert_literal_slots_are_default(sources):
    pairs = [f"{m.group(2)}:{m.group(4)}" for source in sources for m in LITERAL.finditer(source)]
    # The scan covers all distributed apps, independently of which apps are installed.
    shipped_defaults = (
        DEFAULT_BUTTON_CLASSES
        | CrudViewsWorkflowConfig.crud_views_button_class_defaults
        | CrudViewsExperimentalConfig.crud_views_button_class_defaults
    )
    assert sorted(set(pairs) - set(shipped_defaults)) == []
    return pairs


def test_every_literal_slot_in_templates_is_a_default_key():
    pairs = _assert_literal_slots_are_default(path.read_text() for path in SRC.glob("*/templates/**/*.html"))
    assert len(pairs) >= 20, pairs


@pytest.mark.parametrize("location", ["form", "experimental-navigation-top", "experimental-navigation-tree"])
def test_literal_slot_guard_rejects_unknown_template_slot(location):
    _assert_literal_slots_are_default(["{% cv_button_class 'experimental-navigation-tree' 'toggle' %}"])
    with pytest.raises(AssertionError, match=re.escape(f"{location}:unknown")):
        _assert_literal_slots_are_default(["{% cv_button_class '" + location + "' 'unknown' %}"])


def _render_formset_controls():
    tpl = Template('{% include "crud_views/formsets/control.html" %}')
    rendered = tpl.render(
        Context(
            {
                "formset": SimpleNamespace(can_order=True, can_delete=True),
                "form": SimpleNamespace(prefix="p-0", fields={"DELETE": BooleanField(required=False)}),
            }
        )
    )
    return html.fromstring(rendered)


def test_formset_controls_from_table():
    doc = _render_formset_controls()
    assert [g.get("class") for g in doc.cssselect("fieldset")] == ["btn-group"] * 3
    buttons = doc.cssselect("button")
    assert len(buttons) == 4
    assert all(b.get("class").startswith("btn btn-light cv-form-ctrl-") for b in buttons)
    delete = doc.cssselect("button.cv-form-ctrl-delete")[0]
    assert delete.get("data-cv-class") == "btn btn-light"
    assert delete.get("data-cv-class-danger") == "btn btn-danger"
    assert [(b.get("title"), b.get("data-cv-tooltip")) for b in buttons] == [
        ("Move up", "formset"),
        ("Move down", "formset"),
        ("Add row", "formset"),
        ("Delete row", "formset"),
    ]
    assert all(b.get("title") == b.get("aria-label") for b in buttons)

    with override_settings(
        CRUD_VIEWS_BUTTON_CLASSES={"formset:control": "x-ctrl", "formset:control-danger": "x-danger"}
    ):
        delete = _render_formset_controls().cssselect("button.cv-form-ctrl-delete")[0]
    assert delete.get("data-cv-class") == "x-ctrl"
    assert delete.get("data-cv-class-danger") == "x-danger"


@pytest.mark.django_db
def test_card_order_and_language_from_table(client):
    from tests.test1.app.views import cv_publisher_order

    user = User.objects.create_user(username="user_btn_order", password="password")
    user_viewset_permission(user, cv_publisher_order, "view")
    client.force_login(user)
    response = client.get("/publisher_order/card/?order=name&dir=desc")
    assert response.status_code == 200
    doc = html.fromstring(response.content)
    asc = doc.cssselect('button[name="dir"][value="asc"]')[0]
    desc = doc.cssselect('button[name="dir"][value="desc"]')[0]
    assert asc.get("class") == "btn btn-outline-secondary"
    assert desc.get("class") == "btn btn-outline-secondary active"
    assert asc.get("data-cv-tooltip") == "card-order"
    assert desc.get("data-cv-tooltip") == "card-order"
    assert asc.get("title") == "Ascending"
    # the accessible name must not depend on title: a non-Bootstrap adapter removes it (see javascript.md)
    assert asc.get("aria-label") == "Ascending"
    assert desc.get("aria-label") == "Descending"
    assert doc.cssselect("#cv-card-order-form fieldset")[0].get("class") == "btn-group btn-group-sm"

    request = RequestFactory().get("/some/path/")
    with translation.override("en"):
        rendered = Template("{% load crud_views %}{% cv_language_selector %}").render(Context({"request": request}))
    toggle = html.fromstring(rendered).cssselect("button.dropdown-toggle")[0]
    assert toggle.get("class") == "btn btn-outline-secondary dropdown-toggle"


# --- the rendering guard (#227): every class in the button chain comes from the table or the cv- namespace -------

# structural keys whose value selects markup rather than classes (Phase 6.1): a valid value, never a CSS sentinel, so
# the strict render of a cancel stays valid; they are left out of SENTINELS, which only holds CSS sentinels
STRUCTURAL_VALUES = {"form:cancel-tag": "button"}
SENTINEL_CLASSES = {
    key: STRUCTURAL_VALUES.get(key, "x-" + key.replace(":", "-"))
    for key in DEFAULT_BUTTON_CLASSES
    if key.split(":", 1)[0] not in {"heading", "heading-page", "heading-modal", "heading-group"}
}
SENTINELS = frozenset(value for key, value in SENTINEL_CLASSES.items() if key not in STRUCTURAL_VALUES)
# These utilities add to the pack's wrapper (D-17); they do not replace its spacing.
PACK_GROUP_SENTINELS = {SENTINEL_CLASSES[key] for key in ("form:actions", "form:filter-actions")}
# Bootstrap tokens the chain still carries because they are behaviour hooks, not looks. #232 is the list to empty.
BEHAVIOUR_TOKENS = {
    "dropdown-toggle": "Bootstrap dropdown markup; a theme with a different dropdown DOM overrides the template (#232)",
}


def _tokens(el) -> list[str]:
    return (el.get("class") or "").split()


def _styled(doc):
    """The elements the table styles: those carrying a sentinel class."""
    return [el for el in doc.iter() if isinstance(el.tag, str) and SENTINELS.intersection(_tokens(el))]


def _offenders(doc) -> list[tuple[str, str]]:
    """(tag, token) for every class token on a sentinel-styled element or one of its span descendants that is
    neither a sentinel, nor cv- prefixed, nor an exempted behaviour token. The pack's mb-3 is allowed only on
    additive action-group divs, never their controls/labels. Icons are <i>, so never visited."""
    found = set()
    for el in _styled(doc):
        for node in (el, *el.iter("span")):
            for token in _tokens(node):
                if token in SENTINELS or token.startswith("cv-") or token in BEHAVIOUR_TOKENS:
                    continue
                if (
                    node is el
                    and el.tag == "div"
                    and token == "mb-3"
                    and PACK_GROUP_SENTINELS.intersection(_tokens(el))
                ):
                    continue
                found.add((node.tag, token))
    return sorted(found)


def test_button_sentinels_exclude_only_heading_namespaces():
    heading_keys = {
        key
        for key in DEFAULT_BUTTON_CLASSES
        if key.split(":", 1)[0] in {"heading", "heading-page", "heading-modal", "heading-group"}
    }
    assert set(SENTINEL_CLASSES) == set(DEFAULT_BUTTON_CLASSES) - heading_keys
    assert heading_keys
    assert all(SENTINEL_CLASSES[key] == value for key, value in STRUCTURAL_VALUES.items())


def test_button_guard_accepts_heading_utilities_and_detects_button_and_label_leaks():
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES=SENTINEL_CLASSES):
        title = Template(
            '{% load crud_views %}{% cv_heading "header" level=1 size=3 class="mb-0" %}Title{% endcv_heading %}'
        ).render(Context())
        leaf = render_to_string(FORM_LEAF, cv_button_data(_form_contract("submit", "both"), "form"))
    doc = html.fromstring(f"<div>{title}{leaf}</div>")
    assert _styled(doc)
    assert _offenders(doc) == []
    (button,) = doc.cssselect("button")
    (label,) = button.cssselect("span")
    button.set("class", button.get("class") + " mt-4")
    label.set("class", (label.get("class") or "") + " ps-4")
    assert _offenders(doc) == [("button", "mt-4"), ("span", "ps-4")]


@pytest.mark.parametrize("key", ["form:actions", "form:filter-actions"])
def test_button_guard_preserves_pack_group_margin_but_rejects_control_and_label_leaks(key):
    from tests.test1.test_theme_action_groups import filter_helper, ordinary_group, render_group

    group = ordinary_group() if key == "form:actions" else filter_helper().get_form_actions()
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES=SENTINEL_CLASSES):
        doc = html.fromstring(render_group(group, field_class="", label_class=""))
    assert set(_tokens(doc)) == {"mb-3", SENTINEL_CLASSES[key]}
    assert _offenders(doc) == []
    # The pack exception is on this wrapper only, never on descendants or unrelated CSS.
    doc.set("class", doc.get("class") + " mt-4")
    button = doc.cssselect("button")[0]
    label = button.cssselect("span")[0]
    button.set("class", button.get("class") + " mb-3")
    label.set("class", (label.get("class") or "") + " mb-3")
    assert _offenders(doc) == [("button", "mb-3"), ("div", "mt-4"), ("span", "mb-3")]


@pytest.mark.parametrize(
    ("tag", "key"), [("button", "form:actions"), ("span", "form:filter-actions"), ("div", "form:submit")]
)
def test_button_guard_pack_margin_exception_requires_group_wrapper(tag, key):
    doc = html.fromstring(f'<{tag} class="{SENTINEL_CLASSES[key]} mb-3">Control</{tag}>')
    assert _offenders(doc) == [(tag, "mb-3")]


def _leaf_contract(location: str, mode: str) -> dict:
    """A flat leaf contract with every flag on (the shape of cv_button_data()'s output)."""
    return {
        "cv_location": location,
        "cv_disabled": False,
        "cv_disabled_reason": "",
        "cv_tag": "a",
        "cv_href": "/author/1/detail/",
        "cv_modal": False,
        "cv_modal_size": "",
        "cv_active": True,
        "cv_key": "detail",
        "cv_label": "Details",
        "cv_short_label": "Details",
        "cv_label_mode": mode,
        "cv_title": "Details",
        "cv_icon": "detail",
        "cv_variant": "secondary",
        "cv_flex": location == "card",
    }


FORM_LEAF = "crud_views/tags/button/form.html"
FORM_TYPES = {
    "submit": "submit",
    "cancel": "button",
    "delete": "submit",
    "filter-submit": "submit",
    "filter-reset": "reset",
}


def _form_contract(kind: str, mode: str, **kw) -> dict:
    """Valid raw form data for cv_button_data(ctx, "form"), with an already registered (element) icon."""
    ctx = {
        "cv_key": kind,
        "cv_type": FORM_TYPES[kind],
        "cv_name": "go",
        "cv_value": "Go",
        "cv_id": "submit-id-go",
        "cv_label_mode": mode,
        "cv_icon": "detail",
        "cv_attrs": {"data_cv_cancel_url": "/back/"},
    }
    ctx.update(kw)
    return ctx


def _guard_client(grants) -> Client:
    user = User.objects.create_user(username=f"guard_{uuid.uuid4().hex[:8]}", password="pw")
    for viewset, perms in grants:
        for perm in perms:
            user_viewset_permission(user, viewset, perm)
    client = Client()
    client.force_login(user)
    return client


@pytest.mark.django_db
def test_button_chain_renders_only_table_classes(monkeypatch):
    from tests.test1.app.models import Author, Publisher
    from tests.test1.app.views import AuthorListView, cv_author, cv_publisher, cv_publisher_order

    author = Author.objects.create(first_name="Douglas", last_name="Adams")
    Publisher.objects.create(name="Penguin")
    # row menus on the author list
    monkeypatch.setattr(AuthorListView, "cv_list_actions", ["detail", "update", "delete", "up", "ping"])
    monkeypatch.setattr(AuthorListView, "cv_list_actions_inline", ["detail"])
    full = _guard_client([(cv_author, ("view", "add", "change", "delete"))])
    publisher = _guard_client([(cv_publisher, ("view", "add")), (cv_publisher_order, ("view",))])
    pages = [
        (publisher, reverse(cv_publisher.get_router_name("list"))),  # active list button, filter toggle, create
        (full, reverse(cv_author.get_router_name("list"))),  # rows with overflow menus
        (full, reverse(cv_author.get_router_name("card"))),  # the flex=True card action
        (publisher, "/publisher_order/card/?order=name&dir=asc"),  # sort toggles
        (publisher, "/publisher_order/card/?order=name&dir=desc"),
        (full, reverse(cv_author.get_router_name("detail"), kwargs={"pk": author.pk})),
    ]

    offenders: dict[str, list] = {}
    styled: dict[str, int] = {}

    def check(name, doc):
        offenders[name] = _offenders(doc)
        styled[name] = len(_styled(doc))

    # Generic actions exclude the dedicated form and bulk leaves.
    assert VARIANT_LOCATIONS - {"bulk"} == ACTION_LOCATIONS
    assert LOCATIONS - {"form", "bulk"} == ACTION_LOCATIONS
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES=SENTINEL_CLASSES):
        for location in sorted(ACTION_LOCATIONS):
            for mode in sorted(LABEL_MODES):
                markup = render_to_string("crud_views/tags/button/action.html", _leaf_contract(location, mode))
                check(f"action.html:{location}:{mode}", html.fromstring(f"<div>{markup}</div>"))
            markup = render_to_string("crud_views/tags/button/menu_item.html", _leaf_contract(location, "icon"))
            check(f"menu_item.html:{location}", html.fromstring(f"<div>{markup}</div>"))
        for kind in sorted(FORM_KINDS):
            for mode in sorted(LABEL_MODES):
                markup = render_to_string(FORM_LEAF, cv_button_data(_form_contract(kind, mode), "form"))
                check(f"form.html:{kind}:{mode}", html.fromstring(f"<div>{markup}</div>"))
        for client, url in pages:
            resp = client.get(url)
            assert resp.status_code == 200, url
            check(url, html.fromstring(resp.content))

    assert all(styled.values()), styled  # every render had table-styled elements to check
    assert {name: found for name, found in offenders.items() if found} == {}


@pytest.mark.parametrize("kind", sorted(FORM_KINDS))
@pytest.mark.parametrize("mode", sorted(LABEL_MODES))
def test_form_leaf_classes_and_bodies(kind, mode):
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES=SENTINEL_CLASSES):
        markup = render_to_string(FORM_LEAF, cv_button_data(_form_contract(kind, mode), "form"))
    (button,) = html.fromstring(f"<div>{markup}</div>").cssselect("button")
    assert _tokens(button) == [SENTINEL_CLASSES[f"form:{kind}"]]
    assert (button.get("type"), button.get("name"), button.get("value")) == (FORM_TYPES[kind], "go", "Go")
    # rendered once: as the cancel URL of a cancel button, as an ordinary extra attribute on any other kind
    assert button.get("data-cv-cancel-url") == "/back/"
    assert markup.count("data-cv-cancel-url=") == 1
    hidden = button.cssselect("span." + SENTINEL_CLASSES["form:hidden-label"])
    icons = button.cssselect("i")
    if mode == "icon":
        assert [s.text for s in hidden] == ["Go"]
        assert (button.get("title"), button.get("data-cv-tooltip")) == ("Go", "form")
        assert len(icons) == 1
    elif mode == "both":
        assert not hidden
        assert len(icons) == 1
        assert [s.text for s in button.cssselect("span")] == ["Go"]
        assert button.get("title") is None
        assert button.get("data-cv-tooltip") is None
    else:
        assert not hidden
        assert not icons
        assert [s.text for s in button.cssselect("span")] == ["Go"]
        assert button.get("title") is None
        assert button.get("data-cv-tooltip") is None


# --- the action-only {% cv_button %} tag never renders the form location (L-ACTION-TAG-FORM-ROUTING) -------------

_VALID_FORM_TAG_CONTEXT = {
    "cv_access": True,
    "cv_key": "submit",
    "cv_type": "submit",
    "cv_name": "submit",
    "cv_value": "Save",
    "cv_id": "submit-id-submit",
    "cv_url": "/u/",
    "cv_action_label": "Save",
    "cv_icon_action": "detail",
    "cv_oid": "o1",
}

_TAG_KINDS = ['{% cv_button "form" %}', '{% cv_button "form" "action" %}', '{% cv_button "form" "menu-item" %}']


@pytest.fixture
def tag_spies(monkeypatch):
    from crud_views.templatetags import crud_views as tags

    calls = []
    for name in ("cv_resolve_action", "cv_button_data", "render_to_string"):
        real = getattr(tags, name)

        def spy(*args, _name=name, _real=real, **kwargs):
            calls.append(_name)
            return _real(*args, **kwargs)

        monkeypatch.setattr(tags, name, spy)
    return calls


@pytest.mark.parametrize("strict", [True, False])
@pytest.mark.parametrize("tag", _TAG_KINDS)
@pytest.mark.parametrize(
    "ctx", [_VALID_FORM_TAG_CONTEXT, {}, {"cv_key": "submit", "cv_access": False}], ids=["visible", "empty", "hidden"]
)
def test_cv_button_tag_rejects_form_location(tag_spies, tag, ctx, strict):
    template = Template("{% load crud_views %}" + tag)
    with override_settings(CRUD_VIEWS_STRICT=strict), pytest.raises(ValueError, match="cv_button") as excinfo:
        template.render(Context(dict(ctx)))
    assert "'form'" in str(excinfo.value)
    assert tag_spies == []  # rejected before resolution, normalization and leaf dispatch


@pytest.mark.parametrize("strict", [True, False])
@pytest.mark.parametrize("tag", [tag.replace('"form"', '"bulk"') for tag in _TAG_KINDS])
@pytest.mark.parametrize(
    "ctx", [_VALID_FORM_TAG_CONTEXT, {}, {"cv_key": "submit", "cv_access": False}], ids=["visible", "empty", "hidden"]
)
def test_cv_button_tag_rejects_bulk_location(tag_spies, tag, ctx, strict):
    template = Template("{% load crud_views %}" + tag)
    with override_settings(CRUD_VIEWS_STRICT=strict), pytest.raises(ValueError, match="cv_button") as excinfo:
        template.render(Context(dict(ctx)))
    assert "'bulk'" in str(excinfo.value)
    assert "dedicated bulk leaf" in str(excinfo.value)
    assert tag_spies == []


def test_direct_form_normalization_still_succeeds():
    data = cv_button_data(_VALID_FORM_TAG_CONTEXT, "form")
    assert (data["cv_location"], data["cv_key"], data["cv_type"]) == ("form", "submit", "submit")
    markup = render_to_string(FORM_LEAF, data)
    (button,) = html.fromstring(f"<div>{markup}</div>").cssselect("button")
    assert (button.get("name"), button.get("value")) == ("submit", "Save")


_ACTION_TAG_CONTEXT = {
    "cv_key": "detail",
    "cv_access": True,
    "cv_url": "/author/1/detail/",
    "cv_action_label": "Details",
    "cv_icon_action": "detail",
    "cv_list_action_method": "get",
    "cv_oid": "author_detail_1",
}


@pytest.mark.parametrize("strict", [True, False])
@pytest.mark.parametrize("location", sorted(ACTION_LOCATIONS))
def test_cv_button_tag_keeps_action_and_menu_item(tag_spies, location, strict):
    with override_settings(CRUD_VIEWS_STRICT=strict):
        action = Template('{% load crud_views %}{% cv_button "' + location + '" %}').render(
            Context(dict(_ACTION_TAG_CONTEXT))
        )
        item = Template('{% load crud_views %}{% cv_button "' + location + '" "menu-item" %}').render(
            Context(dict(_ACTION_TAG_CONTEXT))
        )
        hidden = Template('{% load crud_views %}{% cv_button "' + location + '" %}').render(
            Context({"cv_key": "detail", "cv_access": False, "cv_url": "/x/"})
        )
    assert html.fromstring(f"<div>{action}</div>").cssselect('a[href="/author/1/detail/"]')
    assert html.fromstring(f"<div>{item}</div>").cssselect('a[href="/author/1/detail/"]')
    assert hidden == ""
    assert "cv_button_data" in tag_spies
    assert "render_to_string" in tag_spies
