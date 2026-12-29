"""Migration guidance for narrowed hooks and shared consumers before the 1.0 freeze."""

import ast
import re
from unittest.mock import Mock

import pytest
from django.core.exceptions import PermissionDenied

from crud_views.lib.link_access import LinkAccess, check_link_access
from crud_views.lib.views import ListView
from crud_views.lib.viewset import AncestorPolicy, ParentViewSet, ViewSet
from tests.test1 import test_link_access as private_link_tests
from tests.test1.app.models import Book, Publisher
from tests.test1.changelog import current_release_section
from tests.test1.test_ancestor_authorization import _client, _url, _user, isolated_routes
from tests.test1.test_ancestor_docs import _fence
from tests.test1.test_ancestor_helpers import _grant
from tests.test1.test_label_mode_docs import DOCS, MIGRATING_MD, _anchors, _bullets, _flat, _section
from tests.test1.test_permissions_and_access_docs import COLLECTION, GUIDE, _observe

core_targets = private_link_tests.core_targets
data = private_link_tests.data
helpers = private_link_tests.helpers
LINK_ACCESS_MD = DOCS / "reference/link_access.md"


def _run_public_example(heading, namespace):
    """Execute the complete published fence with only its documented caller inputs."""
    source = _fence(LINK_ACCESS_MD, heading)
    assert "from crud_views.lib.link_access import LinkAccess, check_link_access" in source
    exec(compile(source, f"{LINK_ACCESS_MD}:{heading}", "exec"), namespace)
    return namespace


def test_public_reference_contract():
    page = LINK_ACCESS_MD.read_text()
    flat = _flat(page)
    for phrase in (
        "check_link_access(target, user, *, obj=None, known_ancestors=()) -> LinkAccess",
        "target and user can be positional or keyword arguments",
        "obj and known_ancestors are keyword-only",
        "regular enum",
        "LinkAccess.ALLOWED",
        "LinkAccess.DENIED_PERMISSION",
        "LinkAccess.DENIED_STATE",
        "Both denial members are false",
        "not interchangeable with raw strings",
        "not a supported serialization contract",
        "stable at 1.0",
        "target must be a view class",
        "view instances and other non-class inputs",
        "finite ordered list or tuple",
        "None, iterators and QuerySets",
        "before inspection or evaluation",
        "complete validation before authorization",
        "messages start with check_link_access",
        "target without a ViewSet",
        "ancestor does not fit its declared level",
        "own object does not fit",
        "no own object for an object target",
        "own object for a collection target",
        "more ancestor slots than declared levels",
        "any ancestor slot for a top-level target",
        "trailing None",
        "nearest first",
        "isinstance",
        "concrete model",
        "proxy",
        "multi-table",
        "polymorphic",
        "Resource class",
        "unsaved",
        "does not guarantee permission or request success",
        "parent gates → own permission → state",
        "missing immediate parent",
        "unknown higher slots",
        "cv_action_enabled(user, obj)",
        "immediate parent",
        "Top-level collection",
        "None",
        "no object or ancestor loading",
        "authorization queries and project hook work",
        "broken declared ancestry",
        "its own message",
        "missing ancestor permission key",
        "operation requirements",
        "project hook exceptions propagate",
        "missing own permission key denies",
        "signed-in, active user",
        "provider none",
        "anonymous top-level Guardian list",
        "does not authorize a request",
        "ViewSet querysets",
        "dispatch",
        "has_permission",
        "middleware",
        "membership",
        "another parent",
        "404",
        "cv_get_parent_object",
        "no public accessor for resolved higher ancestors",
        "stricter higher-level permission",
        "cv_create_has_access",
        "rendering-view-dependent override",
        "permission-only function stays private",
        "cv_context_has_permission",
    ):
        assert phrase in flat, phrase
    database = _flat(_section(page, "### Database checks at reached gates"))
    for phrase in (
        "nested ViewSets support only the 'default' database",
        "Nested ancestor gate with a non-none provider | Actor and authorization tables | Supplied ancestor object",
        "Nested permission-enforcing core own gate | Actor and authorization tables | No own-object database check",
        "Nested permission-enforcing Guardian own gate | Actor and authorization tables | Supplied own object",
        "Core own permission does not inspect its own object's database",
        "Top-level targets do not run these nested database checks",
        "a denied actor or earlier gate can stop evaluation before a later check",
        "Unknown or unselected ancestor gates do not perform these checks",
    ):
        assert phrase in database, phrase
    assert "guardian.md#parent-only-non-create-limitation" in page
    assert "parent-only-non-create-limitation" in _anchors(DOCS / "reference/guardian.md")
    assert "context_buttons.md#cv_context_has_permission-gate-surrounding-markup" in page
    assert "cv_context_has_permission-gate-surrounding-markup" in _anchors(DOCS / "reference/context_buttons.md")
    index = _section((DOCS / "reference/index.md").read_text(), "## Actions & navigation")
    assert "[Link access](link_access.md)" in index
    nav = (DOCS / "reference/.pages").read_text().split("- Actions & navigation:", 1)[1].split("- Extensions:", 1)[0]
    assert "- link_access.md" in nav


@pytest.mark.django_db
@pytest.mark.parametrize("example", ["object", "nested", "off-page"])
def test_public_documented_examples(core_targets, helpers, data, monkeypatch, example):
    if example == "object":
        actor = _user("docs_object", (Publisher, "view"))
        namespace = {"TargetView": core_targets.Detail, "user": actor, "book": data.book, "publisher": data.penguin}
        heading = "## Object target"
    elif example == "nested":
        actor = _user("docs_nested", (Publisher, "view"))
        namespace = {"BookList": core_targets.List, "user": actor, "publisher": data.penguin}
        heading = "## Nested collection"
    else:
        actor = _user("docs_off_page")
        _grant(actor, helpers.pub, "view", data.penguin)
        _grant(actor, helpers.book, "view", data.book)
        monkeypatch.setattr(helpers.note.vs, "ancestor_policy", AncestorPolicy(cascade=True))
        namespace = {"NoteList": helpers.note.List, "user": actor, "book": data.book, "publisher": data.penguin}
        heading = "## Off-page caller"
    result = _run_public_example(heading, namespace)
    assert result["result"] is LinkAccess.ALLOWED
    assert result["show_link"] is True


def _document_viewsets(suffix):
    projects = ViewSet(model=Publisher, name=f"projects{suffix}")
    documents = ViewSet(
        model=Book,
        name=f"documents{suffix}",
        parent=ParentViewSet(name=projects.name, attribute="publisher"),
    )
    return projects, documents


@pytest.mark.django_db
def test_parent_link_permission_example(data, monkeypatch):
    actor = _user("docs_editor", (Publisher, "view"))
    calls = []

    def can_open_documents(user, parent_obj):
        calls.append((user, parent_obj))
        return parent_obj is data.penguin

    def build(suffix):
        projects, documents = _document_viewsets(suffix)
        namespace = {"cv_document": documents, "can_open_documents": can_open_documents}
        source = _fence(LINK_ACCESS_MD, "## Permission by parent")
        exec(compile(source, str(LINK_ACCESS_MD), "exec"), namespace)
        return namespace["DocumentList"], [projects, documents]

    with isolated_routes(build) as DocumentList:
        legacy = Mock(return_value=False)
        monkeypatch.setattr(DocumentList, "cv_has_access", legacy)
        assert super(DocumentList, DocumentList).cv_has_access_for_parent(actor, data.penguin) is False
        legacy.assert_called_once_with(actor, None)
        legacy.reset_mock()

        for project, expected in ((data.penguin, LinkAccess.ALLOWED), (data.other, LinkAccess.DENIED_PERMISSION)):
            assert check_link_access(DocumentList, actor, known_ancestors=[project]) is expected
            legacy.assert_not_called()
            assert len(calls) == 1
            user, parent = calls.pop()
            assert user is actor
            assert parent is project


@pytest.mark.django_db
def test_request_rule_example(data):
    actor = _user("docs_alice", (Publisher, "view"))
    client = _client(actor)
    roles = {data.penguin.pk: "editor", data.other.pk: "guest"}
    rule = Mock(side_effect=lambda user, project: user.pk == actor.pk and roles[project.pk] == "editor")

    # Keep the guide's relative imports from replacing the shared policy and fresh registration.
    module = ast.parse(_fence(GUIDE, COLLECTION))
    (view,) = [node for node in module.body if isinstance(node, ast.ClassDef) and node.name == "DocumentList"]
    for page, source in (
        (LINK_ACCESS_MD, _fence(LINK_ACCESS_MD, "## Permission by parent")),
        (GUIDE, ast.Module(body=[view], type_ignores=[])),
    ):

        def build(suffix, page=page, source=source):
            projects, documents = _document_viewsets(suffix)
            namespace = {"__name__": __name__, "cv_document": documents, "can_open_documents": rule}
            if page == GUIDE:
                namespace.update(ListView=ListView, PermissionDenied=PermissionDenied)
            exec(compile(source, str(page), "exec"), namespace)
            return namespace["DocumentList"], [projects, documents]

        with isolated_routes(build) as target:
            documents = target.cv_viewset
            for project, link, status in (
                (data.penguin, LinkAccess.ALLOWED, 200),
                (data.other, LinkAccess.DENIED_PERMISSION, 403),
            ):
                assert check_link_access(target, actor, known_ancestors=[project]) is link
                url = _url(documents, "list", **{f"{documents.parent.name}_pk": project.pk})
                with _observe(target, project, collection_rule=rule) as events:
                    assert client.get(url).status_code == status
                assert events == ["ancestor", "allowed" if status == 200 else "denied"]


def test_request_reference_order():
    nested = (DOCS / "reference/nested.md").read_text()
    visible = _flat(_section(nested, "### Visible links and buttons"))
    assert "This guarantee applies only to link evaluation. No request response or login redirect changes" in visible
    order = _section(nested, "### Request order and responses")
    steps, responses = order.strip().split("\n\n")[1:3]
    assert "cv_check_request() after ancestor admission and before the handler" in _flat(steps)
    assert "(permissions_and_access.md#order-by-view-family)" in steps
    assert (
        "When a supported direct request reaches action state, a disabled action now returns 403 on plain views "
        "and nested queryset-only Guardian lists." in _flat(responses)
    )
    assert "answers as before" not in responses
    assert "missing child" in responses and "404" in responses and "invalid form" in responses
    parent = _flat(_section(nested, "### Ancestor querysets and the resolved parent"))
    assert "cv_get_parent_object() in cv_check_request()" in parent
    assert "unless it belongs to the URL parent" in parent

    state = (DOCS / "reference/action_enabled.md").read_text()
    behavior = _flat(_section(state, "## Behavior When `False`"))
    assert "supported direct request" in behavior and "403" in behavior
    assert "anonymous user" in behavior and "redirects the user to login by default" in behavior
    enforcement = _flat(_section(state, "## Enforcement Points"))
    for phrase in (
        "(permissions_and_access.md#order-by-view-family)",
        "cv_check_request() before state",
        "model permission then state before cv_check_request()",
        "unchanged always-true default",
        "Inherited overrides",
        "supported action methods",
        "OPTIONS",
        "Allow",
        "405",
        "POST-only ActionView",
        "HTTP DELETE",
        "scoped object",
        "immediate parent",
        "None for a top-level collection",
    ):
        assert phrase in enforcement, phrase

    guardian = (DOCS / "reference/guardian.md").read_text()
    limits = _section(guardian, "#### Limits and configuration failures")
    assert "\n\nGeneral direct" in limits and "\n\nOrdinary generated" in limits
    assert "For link evaluation only, request authorization responses and login redirects remain unchanged." in _flat(
        limits
    )
    assert "disabled top-level and nested queryset-only lists now return 403" in _flat(limits)
    admission = _flat(_section(guardian, "## Request checks and row filtering"))
    for phrase in (
        "(permissions_and_access.md#order-by-view-family)",
        "actor and ancestor admission",
        "card lists",
        "after cv_check_request()",
        "None on a top-level list",
        "immediate parent on a nested queryset-only list",
        "GuardianParentPermissionMixin",
        "before cv_check_request()",
        "nested create",
        "top-level create",
        "empty list",
        "object permission then state",
        "each lookup independently",
    ):
        assert phrase in admission, phrase


def test_parent_link_permission_guidance():
    page = LINK_ACCESS_MD.read_text()
    assert "permission-by-parent" in _anchors(LINK_ACCESS_MD)
    example = _flat(_section(page, "## Permission by parent"))
    nested = _flat(_section((DOCS / "reference/nested.md").read_text(), "### Visible links and buttons"))
    migration = _flat(_section(MIGRATING_MD.read_text(), "## Link access hooks"))
    for passage in (example, nested, migration):
        assert (
            "For #407 overrides, move parent-based permission for nested collections from cv_has_access "
            "to cv_has_access_for_parent." in passage
        )
    assert "(reference/link_access.md#permission-by-parent)" in migration
    for passage in (example, nested):
        assert "hook decides links only" in passage
        assert "must enforce the same project rule on every request, including direct URLs" in passage
        assert "cv_create_has_access(user, rendering_view, parent_obj)" in passage
    assert "(link_access.md#permission-by-parent)" in nested
    assert "Parent-only non-create Cancel omits cv_has_access" in nested
    assert "It also skips cv_has_access_for_parent" in nested
    assert "[Permission by parent](#permission-by-parent)" in _section(page, "### Built-in table links")

    for phrase in (
        "actor and known ancestor checks pass",
        "replaces that entire own permission check",
        'provider="none"',
        "both plain and permission-required core collections can pass anonymous or inactive users",
        "After ancestor admission, cv_check_request() applies can_open_documents to the resolved parent.",
        "On ListViewPermissionRequired, model permission and action state run before cv_check_request().",
        "Avoid reading the parent in dispatch() before super().dispatch()",
        "cv_get_parent_object() can fall back to a model lookup by PK",
        "403 for a signed-in user who lacks model permission",
        "skips both cv_has_access_for_parent and cv_has_access",
    ):
        assert phrase in example, phrase

    guardian = (DOCS / "reference/guardian.md").read_text()
    limitation = _flat(_section(guardian, "### Parent-only non-create limitation"))
    collections = _flat(_section(guardian, "### Parent-to-child collection links"))
    for passage in (limitation, collections):
        assert re.search(r"By default, [^.]*call cv_has_access\(user, None\)", passage)
        assert "Override cv_has_access_for_parent(user, parent_obj)" in passage
    assert "It also skips cv_has_access_for_parent" in limitation
    assert "(link_access.md#permission-by-parent)" in collections
    assert "Queryset filtering still requires a valid permission key" in collections
    assert "GuardianManageView inherits the core Manage link check" in _flat(guardian)

    state = (DOCS / "reference/action_enabled.md").read_text()
    parameter = _flat(_section(state, "## The `obj` Parameter"))
    assert "By default, collections pass None to cv_has_access" in parameter
    assert "cv_has_access_for_parent(user, parent_obj)" in parameter
    assert "cv_action_enabled(user, parent_obj)" in parameter
    assert "(link_access.md#permission-by-parent)" in parameter
    enforcement = _flat(_section(state, "## Enforcement Points"))
    assert "Plain ListView" in enforcement and "cv_check_request()" in enforcement
    assert (
        "Parent-only non-create Guardian Cancel omits cv_has_access, including overrides. "
        "It also skips cv_has_access_for_parent" in enforcement
    )

    stability = (DOCS / "development/stability.md").read_text()
    hooks = [part for part in stability.split("\n\n") if "**Declared attributes and hooks**" in part]
    assert len(hooks) == 1
    assert "cv_has_access_for_parent(cls, user, parent_obj)" in hooks[0]
    assert "BulkFormViewPermissionRequired" in hooks[0]
    inventory = stability.split("**Link access**", 1)[1].split("\n\n**", 1)[0]
    assert "(../reference/link_access.md#permission-by-parent)" in inventory

    release = current_release_section()
    assert release.count("(#488)") == 1
    entries = [item for item in _bullets(_section(release, "### Added")) if "(#488)" in item]
    assert len(entries) == 1
    assert "cv_has_access_for_parent" in entries[0]
    assert "(docs/reference/link_access.md#permission-by-parent)" in entries[0]


@pytest.mark.parametrize(
    "path, heading, legacy_phrase",
    [
        pytest.param("reference/context_buttons.md", "## ContextButton", "None for a collection", id="ordinary"),
        pytest.param("reference/context_buttons.md", "## ParentContextButton", "None for a collection", id="parent"),
        pytest.param("reference/context_buttons.md", "## ChildContextButton", "cv_has_access(user, None)", id="child"),
        pytest.param(
            "reference/context_buttons.md", "## SiblingContextButton", "cv_has_access(user, None)", id="sibling"
        ),
        pytest.param(
            "reference/context_buttons.md",
            "### `cv_context_has_permission` — gate surrounding markup",
            "None for a collection",
            id="filter",
        ),
        pytest.param("faq.md", "### Gate surrounding markup by permission", "None for a collection", id="faq"),
        pytest.param(
            "reference/card-list-view.md", "## Child ViewSet Actions", "cv_has_access(user, None)", id="child-card"
        ),
        pytest.param(
            "reference/card-list-view.md",
            "## Child ViewSet Actions",
            "non-object targets receive None for own permission and the URL parent for state",
            id="own-card",
        ),
        pytest.param("reference/navbar.md", "## Labels, access and empty output", "None in cv_has_access", id="navbar"),
        pytest.param(
            "reference/theme.md",
            "## Authorized data in overridden templates",
            "own permission (cv_has_access)",
            id="theme",
        ),
        pytest.param(
            "reference/bulk_actions.md", "### Which actions a user sees", "cv_has_access(user, None)", id="bulk-order"
        ),
        pytest.param(
            "reference/bulk_actions.md", "## Scope and permissions", "toolbar uses cv_has_access", id="bulk-toolbar"
        ),
        pytest.param(
            "reference/bulk_actions.md", "## Result message and return", "None for a collection", id="bulk-return"
        ),
    ],
)
def test_parent_link_permission_reference_defaults(path, heading, legacy_phrase):
    section = _flat(_section((DOCS / path).read_text(), heading))
    claims = [sentence for sentence in section.split(". ") if legacy_phrase in sentence]
    assert len(claims) == 1
    assert "by default" in claims[0].lower()
    assert "cv_has_access_for_parent" in section
    if path == "faq.md":
        assert "(reference/link_access.md#permission-by-parent)" in section
    if heading.startswith("### `cv_context_has_permission`"):
        assert "(link_access.md#permission-by-parent)" in section
    if heading == "## Scope and permissions":
        assert re.search(
            r"has_permission admits more users[^.]*cv_has_access_for_parent for nested collections", section
        )


def test_link_access_breaking_entry_names_both_hooks_and_links_the_migration_anchor():
    breaking = _section(current_release_section(version="1.0.0rc1"), "### Breaking")
    heading = "- **Link access hooks**"
    assert breaking.count(heading) == 1
    entry = breaking[breaking.index(heading) :]
    if "\n- **" in entry[1:]:
        entry = entry[: entry.index("\n- **", 1)]
    for name in (
        "cv_has_access",
        "cv_action_enabled",
        "cv_create_has_access",
        "ParentContextButton",
        "cv_context_has_permission",
        "#412 stage 3a",
        "#413 stage 3b",
        "Bulk toolbar eligibility",
        "Nested-object Cancel",
        "guard state",
        "Navbar child items",
        "ContextButton.get_context",
        'key_target="create"',
        "signed-in and active",
        "Parent-only non-create",
        "repeats its bounded immediate-parent check",
    ):
        assert name in entry
    assert "docs/migrating-1.0.md#link-access-hooks" in entry
    assert "link-access-hooks" in _anchors(MIGRATING_MD)


def test_issue418_reference_contract():
    caller = _flat(_section(LINK_ACCESS_MD.read_text(), "## Caller inputs and validation"))
    for phrase in (
        "exact class by identity",
        "own ViewSet's get_all_views().values()",
        "Inheriting cv_viewset and cv_key alone does not register a subclass",
        "explicitly registered subclass",
        "custom key",
        "registry key need not equal cv_key",
        "list-to-card alias",
        "resolves to the registered card class",
        "check_link_access prefix after the class and missing-ViewSet checks",
        "before any permission or state hook or delegation",
        "class, ViewSet, registration and container requirements",
    ):
        assert phrase in caller, phrase
    guardian = _flat(
        _section((DOCS / "reference/guardian.md").read_text(), "### What the create access helpers accept")
    )
    for phrase in (
        "declared parent's concrete model",
        "supplied parent takes priority",
        "proxy-declared parent",
        "preserves the supplied instance",
        "create view's declared model fitting solely as a child",
        "resolved parent must fit the same concrete model",
        "containing folder is a different row",
        "supplying folder checks that Folder's own PK",
        "Pass folder.parent explicitly",
        "overrides delegating to super()",
        "zero ancestor-row lookups",
        "not a promise of zero permission queries",
        "same-row substitution with the request-resolved parent",
        "does not normalize permission content types or cast the supplied object",
        "share the parent grant namespace",
        "supplied representation",
        "proxy input allows, while concrete input and Book's concrete FK result deny",
        "Supply the declared parent representation",
    ):
        assert phrase in guardian, phrase


def test_issue418_migration_and_release():
    migration = MIGRATING_MD.read_text()
    for heading in ("### Nested Guardian create controls", "### Nested Guardian create access"):
        section = _flat(_section(migration, heading))
        for phrase in (
            "concrete-compatible supplied parent",
            "priority",
            "proxy-declared parent",
            "create view's declared model",
            "solely as a child",
            "same concrete model",
            "supplying folder checks that Folder's own PK",
            "Pass folder.parent explicitly to check the containing row",
        ):
            assert phrase in section, (heading, phrase)
    controls = _flat(_section(migration, "### Nested Guardian create controls"))
    for phrase in (
        "exact registered class by identity in its own ViewSet",
        "custom-key registrations qualify independently of cv_key",
        "before permission or state hooks",
        "does not authorize a request or establish child-parent membership",
    ):
        assert phrase in controls, phrase
    access = _flat(_section(migration, "### Nested Guardian create access"))
    provider_none = access.split('AncestorPolicy(provider="none")', 1)[1]
    for phrase in ("supplied parent priority", "declared model fitting solely as a child", "same concrete model"):
        assert phrase in provider_none, phrase
    unreleased = current_release_section(version="1.0.0rc1")
    fixed = _section(unreleased, "### Fixed")
    for heading, phrases in (
        (
            "- **Guardian create supplied parents**",
            ("#418", "concrete-compatible", "row identity", "folder.parent", "child-only", "ancestor-row lookups"),
        ),
        (
            "- **Registered public link targets**",
            ("#418", "exact class identity", "before permission or state hooks", "custom keys", "list-to-card"),
        ),
    ):
        assert fixed.count(heading) == 1
        entry = _flat(fixed.split(heading, 1)[1].split("\n\n", 1)[0])
        for phrase in phrases:
            assert phrase in entry, (heading, phrase)
    breaking = _section(unreleased, "### Breaking")
    for heading in ("- **Link access hooks**", "- **Nested Guardian create access helpers.**"):
        entry = _flat(breaking.split(heading, 1)[1].split("\n- **", 1)[0])
        for phrase in (
            "concrete-compatible supplied parent",
            "priority",
            "create view's declared model",
            "solely as a child",
            "same concrete model",
        ):
            assert phrase in entry, (heading, phrase)


def test_public_checker_added_entry():
    unreleased = current_release_section(version="1.0.0rc1")
    added = _section(unreleased, "### Added")
    heading = "- **Public link access**"
    assert added.count(heading) == 1
    entry = added[added.index(heading) :].split("\n\n", 1)[0]
    for phrase in ("check_link_access", "LinkAccess", "stable", "supplied", "permission", "state"):
        assert phrase in entry, phrase
    assert "docs/reference/link_access.md" in entry
    assert "[#414](https://github.com/jacob-consulting/django-crud-views/issues/414)" in entry
    assert unreleased.count("#414") == 1
    breaking = _section(unreleased, "### Breaking")
    assert heading not in breaking
    assert "check_link_access" not in breaking
    assert breaking.count("- **Link access hooks**") == 1


def test_link_access_migration_section_names_the_override_cases():
    section = _flat(_section(MIGRATING_MD.read_text(), "## Link access hooks"))
    for phrase in (
        "parent from obj",
        "page object from obj",
        "cv_create_has_access(user, rendering_view, parent_obj)",
        "rendering_view is None",
        "ancestor guard",
        "without a resolved parent",
        "GuardianQuerysetMixin",
        "GuardianParentPermissionMixin",
        "cv_has_access override receives None",
        "cv_get_parent_object()",
        "no longer decides the list page's create control",
    ):
        assert phrase in section


def test_link_access_migration_section_lists_the_create_hook_sites():
    section = _flat(_section(MIGRATING_MD.read_text(), "## Link access hooks"))
    for phrase in (
        "ChildContextButton",
        "CardAction",
        "navbar",
        "ParentContextButton",
        "cv_context_has_permission",
        "child object page",
        "child list page",
        "SiblingContextButton",
        "create page itself",
        "ManyToMany child page with a known route parent",
        "cv_has_access on a nested Guardian create no longer affects package links",
        "key_target",
        "actual target's result",
        "ContextButton.get_context implementation",
        "output is no longer corrected by key",
        "Move custom create permission logic to cv_create_has_access",
    ):
        assert phrase in section


def test_nested_guardian_create_migration_section_is_rewritten():
    section = _flat(_section(MIGRATING_MD.read_text(), "### Nested Guardian create access"))
    assert "cv_has_access" in section
    assert "denies every argument" in section
    assert "cv_create_has_access" in section
    assert "replacement" in section
    assert "works as before" not in section
    assert "Keep passing the page object" not in section
    assert {"child-link-parent-permissions", "nested-guardian-create-access"} <= _anchors(MIGRATING_MD)


def test_link_check_is_in_the_stability_inventory():
    text = (DOCS / "development/stability.md").read_text()
    assert "**Link access**" in text
    inventory = _flat(text.split("**Link access**", 1)[1].split("\n\n**", 1)[0])
    for phrase in (
        "crud_views.lib.link_access",
        "check_link_access",
        "LinkAccess",
        "LinkAccess.ALLOWED",
        "LinkAccess.DENIED_PERMISSION",
        "LinkAccess.DENIED_STATE",
        "stable at 1.0",
        "regular enum",
        "Both denial members are false",
        "../reference/link_access.md",
        "keyword-only",
        "input validation cases",
        "current behavior that is not part of this promise",
        "which reached gate checks which database",
    ):
        assert phrase in inventory, phrase
    assert "the behavior in the" not in inventory
    reference = _flat(LINK_ACCESS_MD.read_text())
    assert "describe current behavior and can change in a minor release" in reference
    assert "all names prefixed with an underscore" in text
    assert "`_link_access`" not in text
    assert "`_link_permission`" not in text


@pytest.mark.parametrize(
    "path, heading, marker, link",
    [
        (
            "migrating-1.0.md",
            "## Link access hooks",
            "6. Review a custom",
            "reference/link_access.md",
        ),
        (
            "reference/guardian.md",
            "### Create button visibility for child viewsets",
            "Each button follows its actual target.",
            "link_access.md",
        ),
        (
            "reference/context_buttons.md",
            "## ContextButton",
            "Custom `ContextButton.get_context` output",
            "link_access.md",
        ),
        (
            "migrating-1.0.md",
            "### Nested Guardian create access",
            "Custom `ContextButton.get_context` output",
            "reference/link_access.md",
        ),
    ],
)
def test_public_checker_migration_pointers(path, heading, marker, link):
    section = _section((DOCS / path).read_text(), heading)
    paragraph = section[section.index(marker) :].split("\n\n", 1)[0]
    flat = _flat(paragraph)
    for phrase in ("check_link_access", "complete", "cv_create_has_access", "custom create permission"):
        assert phrase in flat, (path, heading, phrase)
    assert f"]({link})" in paragraph, (path, heading, link)
    assert ((DOCS / path).parent / link).resolve() == LINK_ACCESS_MD.resolve()
    assert "bounded" in flat or "direct-hook bounds" in flat, (path, heading, flat)


def test_table_link_migration():
    release = current_release_section()
    assert release.count("(#487)") == 1
    breaking = _section(release, "### Breaking")
    # Only indented continuation lines belong to this entry.
    entries = re.findall(r"^- .*\(#487\).*(?:\n  .*)*", breaking, re.MULTILINE)
    assert len(entries) == 1
    assert "check_access=False" in entries[0]
    assert "(docs/migrating-1.0.md#built-in-table-links)" in entries[0]

    migration = MIGRATING_MD.read_text()
    link = "[Built-in table links](#built-in-table-links)"
    assert "    - " + link in migration.split("\n## ", 1)[0].splitlines()
    assert any(item.startswith("- [ ]") and link in item for item in _bullets(_section(migration, "## Silent breaks")))
    section = _section(migration, "### Built-in table links")
    assert section.strip() and section in _section(migration, "## Link access hooks")
    for name in ("LinkChildColumn", "LinkDetailColumn", "UUIDLinkDetailColumn"):
        assert f"`{name}`" in section
    for phrase in (
        "check_access=True",
        "check_access=False",
        "LinkDetailColumnMixin.get_url",
        "full UUID",
        "URL arguments alone",
        "no parent lookup",
        "checked column raises ViewSetKeyFoundError",
        "either strict setting",
        "keeps the rc1 link",
        "ChildContextButton.get_context",
        "cv_get_card_action_data",
        "toolbar catches",
        "omits the button",
    ):
        assert phrase in _flat(section), phrase

    guardian = _section((DOCS / "reference/guardian.md").read_text(), "### Built-in table links")
    for guide in (section, guardian):
        for phrase in (
            "two preloaded Publishers",
            "warm metadata",
            "Django 6.1.2",
            "django-tables2 3.0.1",
            "Django 4.2.30",
            "django-tables2 2.5.3",
            "Guardian 3.5.2",
            "get_objects_for_user",
            "ObjectPermissionChecker",
            "one user and one group",
            "per distinct",
            "either order",
            "zero extra queries",
            "The destination still authorizes each request",
            "Resource loader",
            "resources.md#ancestor-authorization-of-a-resource-leaf",
        ):
            assert phrase in _flat(guide), phrase


def test_table_link_references():
    def require(section, *phrases):
        prose = _flat(section)
        for phrase in phrases:
            assert phrase in prose, phrase

    reference = DOCS / "reference"
    list_page = reference / "list_view.md"
    columns = _section(list_page.read_text(), "### Column Types")
    require(
        columns,
        "LinkChildColumn, LinkDetailColumn and UUIDLinkDetailColumn all require "
        "table.view bound to a request with request.user",
        "keyword-only check_access=True",
        "stable constructor option",
        "check_access=False",
        "registered detail view",
        "LinkDetailColumn(localize=False)",
        "short UUID",
        "full UUID",
        "without an actions column",
        "NoReverseMatch",
        "ViewSetKeyFoundError",
        "as_values()",
        "linkify",
        "mixin first",
        "consume check_access",
    )
    example = _fence(list_page, "### Column Types")
    ast.parse(example)
    require(
        example,
        "from crud_views.lib.table import LinkDetailColumnMixin",
        "(LinkDetailColumnMixin, tables.Column)",
        "url = super().get_url(table, record, **kwargs) if url is None: return None return url +",
        "check_access=False",
    )

    leaf = "crud_views/columns/child_disabled.html"
    snippets = _section((reference / "templates.md").read_text(), "## Snippet variables")
    child = snippets.split("- A `LinkChildColumn` template", 1)[1]
    require(
        child,
        "view",
        "parent_object",
        "object",
        "record",
        "verbose_name_plural",
        "hide",
        "disable",
        "template_code",
        "template_name",
        leaf,
        'url=""',
        '<span data-cv-disabled="{{ cv_disabled_reason }}">{{ verbose_name_plural }}</span>',
        "permission",
        "state",
        "extra_context",
        "get_context_data",
        "provisional",
    )
    policy = (DOCS / "development/stability.md").read_text()
    tables = policy.split("**Tables (stable)**", 1)[1].split("**Views**", 1)[0]
    require(
        tables,
        "check_access is a stable constructor option",
        leaf,
        "override and its context, including cv_disabled_reason, are provisional",
    )

    card = _section((reference / "card-list-view.md").read_text(), "## Child ViewSet Actions")
    assert "still renders without this permission check" not in _flat(card)
    require(
        card,
        "LinkChildColumn",
        "same registered child destination",
        "check_access=False",
        "ChildContextButton.get_context",
        "cv_get_card_action_data",
        "raise ViewSetKeyFoundError",
        "toolbar catches",
        "omits the button",
    )
    for path in (LINK_ACCESS_MD, reference / "guardian.md"):
        links = _section(path.read_text(), "### Built-in table links")
        for name in ("LinkChildColumn", "LinkDetailColumn", "UUIDLinkDetailColumn"):
            assert f"`{name}`" in links, path
        require(
            links,
            "check_access=True",
            "check_access=False",
            "own permission",
            "state",
            "The destination still authorizes each request",
            "Resource loader",
            "resources.md#ancestor-authorization-of-a-resource-leaf",
        )


def test_documentation_public_checker_claims():
    obsolete = re.compile(
        r"\bno public (?:link )?checker\b"
        r"|\bpublic (?:link )?checker\b[^.]*\b(?:not available|not published|later work|future work|pending)\b"
        r"|\bno\b[^.]*\bpublic checker\b[^.]*\bintroduced\b"
        r"|\bpublication(?: and validation)? of a standalone function remains? later work\b",
        re.IGNORECASE,
    )
    offending = []
    for path in sorted(DOCS.rglob("*.md")):
        prose = _flat(re.sub(r"```.*?```", "", path.read_text(), flags=re.DOTALL))
        offending.extend((str(path.relative_to(DOCS)), match.group()) for match in obsolete.finditer(prose))
    assert not offending, offending
    for path in (MIGRATING_MD, DOCS / "reference/guardian.md", DOCS / "reference/nested.md"):
        assert "no public accessor for resolved ancestors" in _flat(path.read_text()), path
    guardian = (DOCS / "reference/guardian.md").read_text()
    limits = _section(guardian, "#### Limits and configuration failures")
    direct = limits.split("\n\nGeneral direct", 1)[1].split("\n\n", 1)[0]
    for phrase in ("independent table columns", "DataPanel/DataView", "site menus", "opt-in"):
        assert phrase in _flat(direct), phrase
    assert "LinkChildColumn" not in direct
    assert "LinkChildColumn" in _section(guardian, "### Built-in table links")
    filter_section = _section(
        (DOCS / "reference/context_buttons.md").read_text(),
        "### `cv_context_has_permission` — gate surrounding markup",
    )
    assert "[check_link_access](link_access.md)" in filter_section
    assert "they remain permission-only and never ask state" in _flat(filter_section)


def test_generated_breadcrumb_migration_contract():
    breaking = _section(current_release_section(version="1.0.0rc1"), "### Breaking")
    entry = _flat(breaking.split("- **Link access hooks**", 1)[1].split("\n- **", 1)[0])
    for phrase in (
        "#419 stage 4",
        "Generated non-active breadcrumb container and object destinations",
        "permission and state hooks",
        "url_name=None",
        "url=None",
        "exact ancestor instances",
        "scoped label-loaded ancestors",
        "Missing guard state denies ordinary stage-3 nested links",
        "Cancel's existing parent-hook path",
        "Project prefixes",
        "active-item URL data/self URLs",
        "request authorization are unchanged",
        "Replacing cv_breadcrumb_get() without super()",
        "super().cv_breadcrumb_get() supplies already-decided library items",
        "fragment omits breadcrumb markup",
        "per-view memoization",
    ):
        assert phrase in entry, phrase
    assert "docs/migrating-1.0.md#generated-breadcrumb-links" in entry
    migration = MIGRATING_MD.read_text()
    stage4 = _section(_section(migration, "## Link access hooks"), "### Generated breadcrumb links")
    for phrase in (
        "exact registered target's permission and state hooks",
        "current ViewSet and every ancestor",
        "permission denial skips state",
        "url_name=None and resolved url=None",
        "Breadcrumb.resolve_items() receive no denied URL",
        "Projects own prefixes",
        "same denied destination",
        "active item retains its URL data and self URL",
        'aria-current="page"',
        "Request authorization and membership checks remain authoritative",
        "parent-only Guardian limitation",
        "Guarded builds reuse the exact ancestor instances",
        "zero additional ancestor-row reads",
        "one parent-scoped read per required label ancestor",
        "mismatched Book/Publisher chain still raises 404",
        "ordinary link consumers' guard ancestry",
        "Cancel's retained parent-hook path",
        "cv_breadcrumb_object_label(obj)",
        "parent ViewSet's get_queryset()",
        "Replacing cv_breadcrumb_get() without delegating to super() bypasses library generation and checks",
        "project owns checks for its replacement trail",
        "super().cv_breadcrumb_get() returns already-decided library items",
        "Project-added or rewritten items remain project-owned",
        "custom renderer",
        "get_context_data() eagerly obtains cv_breadcrumb",
        "modal/content fragment omits breadcrumb markup",
        "per-view memoization",
        "explicit cv_breadcrumb_get() calls rebuild",
        "Independent table columns",
        "DataPanel/DataView, site menus",
        "remain opt-in",
    ):
        assert phrase in _flat(stage4), phrase
    assert "reference/breadcrumb.md#generated-link-access" in stage4
    assert "LinkChildColumn" not in stage4
    assert "LinkChildColumn" in _section(migration, "### Built-in table links")
    stage3 = _flat(_section(migration, "### Link-consumer changes"))
    for phrase in (
        "For these controls, higher objects come only from the ancestor guard",
        "For these controls, a nested target without a resolved parent is unavailable",
        "Direct breadcrumb builders retain their scoped label-loaded ancestors",
    ):
        assert phrase in stage3, phrase


def test_generated_breadcrumb_reference_contract():
    page = (DOCS / "reference/breadcrumb.md").read_text()
    access = _flat(_section(page, "## Generated link access"))
    for phrase in (
        "generated non-active container and object destination",
        "current ViewSet and every ancestor",
        "exact registered target",
        "private full check (_link_access)",
        "parent gates → own permission → state",
        "Permission denial skips the state hook",
        "configuration errors and project hook exceptions propagate",
        "Both permission denial and state denial keep the label in place",
        "url_name=None",
        "resolved url is None",
        "Breadcrumb.resolve_items()",
        "late URL reversal",
        "Containers prefer list, falling back to card",
        "registered custom key",
        "missing object target leaves an unlinked object label",
    ):
        assert phrase in access, phrase
    ownership = _flat(_section(page, "### Prefixes, active items and overrides"))
    for phrase in (
        "CRUD_VIEWS_BREADCRUMB_PREFIX and cv_breadcrumb_prefix()",
        "same denied destination",
        "self URL where present",
        "without invoking its target's access hooks",
        'aria-current="page"',
        "Replacing cv_breadcrumb_get() without delegating to super()",
        "bypasses its generated-item checks",
        "project owns checks for the replacement trail",
        "super().cv_breadcrumb_get() receives already-decided library items",
        "project-added or rewritten items remain project-owned",
        "Customizing only the renderer",
        "retains the denied-URL guarantee",
    ):
        assert phrase in ownership, phrase
    assert "Replacing it without super() makes access checks project-owned" in _flat(_section(page, "## Reference"))
    ancestry = _flat(_section(page, "### Objects and ancestry"))
    for phrase in (
        "request user",
        "Book detail | Book | Publisher",
        "Book list | None | Publisher",
        "rendering_view.cv_viewset is target.cv_viewset",
        "Each destination decides independently",
        "zero additional ancestor-row reads",
        "one parent-scoped read per required label ancestor",
        "supplies those same objects to the checker",
        "mismatched Book/Publisher chain still raises 404",
        "Permission SQL and project hooks or labels have separate costs",
        "Request authorization and membership checks remain authoritative",
        "parent-only non-create Guardian limitation",
    ):
        assert phrase in ancestry, phrase
    lifecycle = _flat(_section(page, "### Context construction and memoization"))
    for phrase in (
        "get_context_data() eagerly obtains cv_breadcrumb",
        "modal/content fragment omits breadcrumb markup",
        "per-view memoization",
        "without additional reads or checks",
        "Explicit cv_breadcrumb_get() calls rebuild",
    ):
        assert phrase in lifecycle, phrase
    link_page = LINK_ACCESS_MD.read_text()
    guardian = _section((DOCS / "reference/guardian.md").read_text(), "#### Limits and configuration failures")
    for adoption in (_section(link_page, "### Generated breadcrumbs"), guardian.split("\n\nGeneral direct", 1)[0]):
        assert "breadcrumb.md#generated-link-access" in adoption
        assert "private full check (_link_access)" in _flat(adoption)
        assert "non-active container and object destinations" in _flat(adoption)
        assert "Project prefixes and the active item are exempt" in _flat(adoption)
    for exclusions in (
        _section(link_page, "## Limits and custom callers").split("### Generated breadcrumbs", 1)[0],
        guardian.split("\n\nGeneral direct", 1)[1].split("\n\nOrdinary generated", 1)[0],
    ):
        assert "breadcrumbs" not in exclusions.lower()
        assert "LinkChildColumn" not in exclusions
        for phrase in ("table columns", "callbacks", "DataPanel/DataView", "site menus", "opt-in"):
            assert phrase in _flat(exclusions), phrase
    assert "LinkChildColumn" in _section(link_page, "### Built-in table links")
    for phrase in (
        "Ordinary generated consumers still need known guard ancestry",
        "Cancel retains its hook-based parent path",
        "higher ancestors only from guard state",
        "Breadcrumbs additionally supply their existing scoped label-loaded ancestors",
        "one scoped read per required label ancestor and mismatch404",
        "read budgets exclude permission SQL",
    ):
        assert phrase in _flat(guardian), phrase


@pytest.mark.parametrize(
    "change",
    (
        "Permission denial skips state",
        "Nested targets check known ancestors",
        "Missing guard state denies nested links",
        "Bulk toolbar eligibility uses the check directly",
        "Bulk returns follow Cancel eligibility",
        "Create hooks receive the matching rendering view",
        "Nested-object Cancel asks for the parent",
        "Core create state and parent-button objects use guard state",
    ),
)
def test_link_access_migration_names_each_approved_consumer_change(change):
    section = _flat(_section(MIGRATING_MD.read_text(), "### Link-consumer changes"))
    assert change in section


def test_link_access_migration_has_exact_view_identity_parent_hook_and_return_guidance():
    section = _flat(_section(MIGRATING_MD.read_text(), "## Link access hooks"))
    for phrase in (
        "rendering_view.cv_viewset is target.cv_viewset",
        "origin, fallback, success URL",
        "authorization responses and login redirects do not change",
        "parent ViewSet's get_queryset()",
        "rather than a parent view's queryset",
        "Exceptions from a custom parent hook propagate, including its Http404",
        "unknown level stays None, unchecked",
        "parent view without change",
    ):
        assert phrase in section


def test_link_access_direct_call_actor_guidance_does_not_imply_request_fallback():
    section = _flat(_section(MIGRATING_MD.read_text(), "### Direct calls must supply the actor"))
    for phrase in (
        "view.cv_get_context(key, obj=obj, user=request.user)",
        "omitted user or explicit user=None",
        "may raise even when view.request.user exists",
        "does not infer it",
        "separate from the valid own-object None",
        "ContextButton uses its request-bound path",
    ):
        assert phrase in section


def test_link_access_migration_bounds_create_overrides_and_parent_only_cancel():
    section = _flat(_section(MIGRATING_MD.read_text(), "## Link access hooks"))
    for phrase in (
        "Guardian permission mixins require a signed-in, active actor for nested links",
        "GuardianManageView inherits the core Manage checks",
        "Actor admission and declared parent gates run before cv_create_has_access",
        "A denied gate skips the override",
        "a false override still denies after the gates pass",
        "default hook deliberately repeats its bounded immediate-parent check",
        "It does not discover or check higher ancestors and never evaluates state",
        "ambiguous M2M own child denies",
        "explicit route-known M2M parent is accepted",
        "now checks its declared immediate-parent policy as well as known higher ancestors",
        "Navbar child items already used aligned ancestors on every page",
        "page create controls now apply those same known higher gates",
        "Guardian object/list/create Cancel also checks known higher ancestors",
        "link can be hidden when the request allows",
        "A plain base follows its ordinary own hook",
        "Cancel does not ask cv_has_access for this shape, whether inherited or overridden",
        "No explicit-versus-inherited override distinction is supported",
    ):
        assert phrase in section


def test_primary_guardian_guidance_removes_ended_denials_with_bounded_direct_hook_advice():
    migration = MIGRATING_MD.read_text()
    guardian = (DOCS / "reference/guardian.md").read_text()
    passages = (
        _section(migration, "## Link access hooks"),
        _section(migration, "### Nested Guardian create access"),
        _section(guardian, "### Create button visibility for child viewsets"),
        _section(guardian, "### What the create access helpers accept"),
        _section(guardian, "### Parent-to-child collection links"),
        _section((DOCS / "faq.md").read_text(), "### Gate surrounding markup by permission"),
    )
    for passage in passages:
        flat = _flat(passage)
        for obsolete in (
            "create page itself stay hidden",
            "filter stays False",
            "still skips the immediate-parent gate",
            "retains its separate immediate-only path",
            "retained-create-and-cancel-mechanisms",
            "possible future enhancement",
        ):
            assert obsolete not in flat
    create = _flat(_section(guardian, "### Create button visibility for child viewsets"))
    for phrase in (
        "signed-in, active actor",
        "Actor admission and declared parent gates run before cv_create_has_access at every consumer",
        "A denied gate skips even a true override without super()",
        "false override still denies",
        "default cv_create_has_access deliberately repeats the bounded immediate-parent check",
        "do not discover or check higher ancestors and never evaluate state",
        "ContextButton.get_context output",
        "Move custom create permission logic to cv_create_has_access",
        "rendering_view.cv_viewset is target.cv_viewset",
    ):
        assert phrase in create
    limitation = _flat(_section(guardian, "### Parent-only non-create limitation"))
    for phrase in (
        "PermissionRequired base",
        "child model permission that the request does not require",
        "A plain base follows its ordinary own hook",
        "Cancel omits cv_has_access entirely",
        "including both inherited and custom overrides",
        "known higher ancestors, the immediate parent and state",
        "No explicit-versus-inherited override distinction is supported",
    ):
        assert phrase in limitation


def test_link_access_owned_sections_do_not_retain_stage_one_consumer_limits():
    sections = (
        _section(MIGRATING_MD.read_text(), "## Link access hooks"),
        _section(MIGRATING_MD.read_text(), "## Child-link parent permissions"),
        (DOCS / "reference/context_buttons.md").read_text(),
    )
    for section in sections:
        for obsolete in (
            "evaluate state independently",
            "evaluated independently of permission",
            "Sibling links and ordinary row actions still have no parent gate",
            "Core controls do not disappear",
            "Rendering checks only the supplied immediate parent",
        ):
            assert obsolete not in section


def test_reference_pages_state_the_narrowed_meaning():
    passages = (
        (
            "reference/guardian.md",
            "### What the create access helpers accept",
            ("cv_create_has_access", "cv_has_access", "denies every argument"),
        ),
        (
            "reference/context_buttons.md",
            "### `cv_context_has_permission` — gate surrounding markup",
            (
                "Child-list and M2M filters can return True",
                "they remain permission-only and never ask state",
                "known higher gates precede this hook",
                "ambiguous M2M own child denies",
            ),
        ),
        (
            "reference/action_enabled.md",
            "## The `obj` Parameter",
            (
                "nested list",
                "Cancel (core and Guardian) alone retains",
                "Higher ancestors still come only from guard state",
            ),
        ),
        (
            "reference/navbar.md",
            "## Labels, access and empty output",
            ("link check", "parent gate, own access, state hook"),
        ),
        (
            "reference/card-list-view.md",
            "## Child ViewSet Actions",
            (
                "cv_create_has_access",
                "Own card create actions use the resolved URL parent",
                "child card actions use the row their URL is built from",
                "Both check all known declared higher gates before the create hook",
            ),
        ),
        (
            "faq.md",
            "### Gate surrounding markup by permission",
            (
                "cv_create_has_access",
                "parent the request resolved from the URL",
                "Child-list and M2M filters can now return True",
                "independently of state",
                "ambiguous M2M child still denies",
            ),
        ),
    )
    for path, heading, statements in passages:
        section = _flat(_section((DOCS / path).read_text(), heading))
        for statement in statements:
            assert statement in section, (path, statement)
