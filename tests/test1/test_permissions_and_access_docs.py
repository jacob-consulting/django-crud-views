"""Run the Permissions and access examples as a small isolated Django application."""

import re
import sys
from contextlib import ExitStack, contextmanager
from textwrap import indent
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock

import pytest
from django import forms
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import PermissionDenied
from django.db import connection, models
from django.http import Http404, HttpResponse
from django.test.utils import CaptureQueriesContext, isolate_apps
from django.urls import NoReverseMatch, resolve, reverse
from lxml import html

from crud_views.lib.link_access import LinkAccess, check_link_access
from crud_views.lib.table import LinkChildColumn, TableWithViewContext
from crud_views.lib.view import CrudView
from crud_views.lib.views import (
    CreateView,
    CreateViewParentMixin,
    DeleteView,
    DetailView,
    ListViewPermissionRequired,
    ListViewTableMixin,
)
from crud_views.lib.viewset import ParentViewSet, ViewSet
from tests.test1 import test_ancestor_authorization as routes
from tests.test1.changelog import current_release_section
from tests.test1.test_ancestor_docs import _fence
from tests.test1.test_check_request import selects
from tests.test1.test_label_mode_docs import (
    CHANGELOG_MD,
    DOCS,
    FENCE,
    MIGRATING_MD,
    _anchors,
    _bullets,
    _flat,
    _headings,
    _row,
    _section,
)

REFERENCE = DOCS / "reference"
GUIDE = REFERENCE / "permissions_and_access.md"
RULES = "### Define the business rules"
COLLECTION = "### Protect the nested collection"
UPDATE = "### Protect an individual document"
STATE = "### Disable editing after publication"
DEFAULT = "## Request authorization"
DJANGO = "### Keep Django permissions and add a project rule"
MIXIN = "### Share identical link and request permission rules"
CONCEAL = "### Return 404 for a project refusal"
REDIRECT = "### Return a custom response"
RECIPES = (DJANGO, MIXIN, CONCEAL, REDIRECT)
LABEL = "permissions_guide"
User = get_user_model()


def test_guide_navigation():
    pages = (REFERENCE / ".pages").read_text()
    core = pages.split("- Core views:", 1)[1].split("- Object detail:", 1)[0]
    nav = re.findall(r"^        - (.+)$", core, re.MULTILINE)
    index = (REFERENCE / "index.md").read_text()
    links = re.findall(r"^- \[.*?\]\(([^)]+)\)", _section(index, "## Core views"), re.MULTILINE)
    for entries in (nav, links):
        start = entries.index("querysets.md")
        assert entries[start : start + 3] == ["querysets.md", GUIDE.name, "nested.md"]
    assert pages.count(GUIDE.name) == index.count(GUIDE.name) == 1
    assert f"[Permissions and access]({GUIDE.name})" in index
    assert GUIDE.read_text().splitlines()[0] == "# Permissions and access"


def _drop_table(model):
    with connection.schema_editor() as editor:
        editor.delete_model(model)


def _models(stack):
    class Project(models.Model):
        name = models.CharField(max_length=80)

        class Meta:
            app_label = LABEL

    class Document(models.Model):
        project = models.ForeignKey(Project, on_delete=models.CASCADE)
        title = models.CharField(max_length=80)
        published = models.BooleanField(default=False)

        class Meta:
            app_label = LABEL

    class ProjectMembership(models.Model):
        user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="+")
        project = models.ForeignKey(Project, on_delete=models.CASCADE)
        role = models.CharField(max_length=20)

        class Meta:
            app_label = LABEL

    for model in (Project, Document, ProjectMembership):
        with connection.schema_editor() as editor:
            editor.create_model(model)
        stack.callback(_drop_table, model)
    return Project, Document, ProjectMembership


def _permissions(stack, *model_classes):
    # The temporary tables have no post_migrate signal to populate Django's permissions.
    stack.callback(ContentType.objects.clear_cache)
    stack.callback(ContentType.objects.filter(app_label=LABEL).delete)
    stack.callback(Permission.objects.filter(content_type__app_label=LABEL).delete)
    grants = {}
    for model in model_classes:
        content_type = ContentType.objects.get_for_model(model)
        for action in ("view", "add", "change", "delete"):
            code = f"{action}_{content_type.model}"
            grants[code] = Permission.objects.create(content_type=content_type, codename=code, name=code)
    assert Permission.objects.filter(content_type__app_label=LABEL).count() == 8
    return grants


def _replace_check(source, recipe):
    """Replace the final method before registration so zero-argument super() keeps its class scope."""
    imports, signature, body = _fence(GUIDE, recipe).partition("def cv_check_request(self):")
    original, found, _ = source.partition("    def cv_check_request(self):")
    assert signature and found
    return imports + original + indent(signature + body, "    ")


def _guide_modules(patch, app, recipe):
    """Give the printed relative imports real module boundaries."""
    package = ModuleType(LABEL)
    package.__package__ = LABEL
    package.__path__ = []
    patch.setitem(sys.modules, LABEL, package)
    for name in ("models", "permissions", "viewsets", "forms", "views"):
        module = ModuleType(f"{LABEL}.{name}")
        module.__package__ = LABEL
        patch.setitem(sys.modules, module.__name__, module)
        setattr(package, name, module)

    class DocumentForm(forms.ModelForm):
        class Meta:
            model = app.Document
            fields = ["title"]

    package.forms.DocumentForm = DocumentForm
    package.models.ProjectMembership = app.Membership
    package.viewsets.cv_document = app.documents
    exec(compile(_fence(GUIDE, RULES), str(GUIDE), "exec"), vars(package.permissions))
    rules = package.permissions
    original = rules.has_project_role

    def counted_role(user, project_id, *roles):
        with CaptureQueriesContext(connection) as queries:
            result = original(user, project_id, *roles)
        assert selects(queries, app.Membership) == int(user.is_authenticated and user.is_active)
        return result

    rules.has_project_role = counted_role
    rules.can_open_documents = Mock(wraps=rules.can_open_documents)
    collection = _fence(GUIDE, COLLECTION)
    if recipe == REDIRECT:
        collection = _replace_check(collection, recipe)
    exec(compile(collection, str(GUIDE), "exec"), vars(package.views))
    if recipe in (DJANGO, MIXIN):
        update = _fence(GUIDE, recipe)
    else:
        update = _fence(GUIDE, UPDATE)
        if recipe == CONCEAL:
            update = _replace_check(update, recipe)
        update += "\n" + indent(_fence(GUIDE, STATE), "    ")
    exec(compile(update, str(GUIDE), "exec"), vars(package.views))
    return package


def _other_destinations(app):
    """Supply the three policies described in prose beside the executable update."""

    class DocumentDetail(DetailView):
        cv_viewset = app.documents

        @classmethod
        def cv_has_access(cls, user, obj=None):
            return obj is not None and app.rules.can_open_documents(user, obj.project)

        def cv_check_request(self):
            if not app.rules.can_open_documents(self.request.user, self.cv_get_parent_object()):
                raise PermissionDenied

    class DocumentCreate(CreateViewParentMixin, CreateView):
        cv_viewset = app.documents
        form_class = app.views.DocumentForm

        @classmethod
        def cv_has_access_for_parent(cls, user, parent_obj):
            return app.rules.can_create_document(user, parent_obj)

        def cv_check_request(self):
            if not app.rules.can_create_document(self.request.user, self.cv_get_parent_object()):
                raise PermissionDenied

    class DocumentDelete(DeleteView):
        cv_viewset = app.documents

        @classmethod
        def cv_has_access(cls, user, obj=None):
            return obj is not None and app.rules.can_delete_document(user, obj)

        def cv_check_request(self):
            if not app.rules.can_delete_document(self.request.user, self.cv_get_action_object()):
                raise PermissionDenied

        @classmethod
        def cv_action_enabled(cls, user, obj=None):
            return app.views.DocumentUpdate.cv_action_enabled(user, obj)


@pytest.fixture
def guide_app(transactional_db, monkeypatch):
    @contextmanager
    def open_app(*, interrupt=False, recipe=None):
        with isolate_apps(), monkeypatch.context() as patch, ExitStack() as stack:
            # Drop dependent tables before deleting users, including on partial setup.
            actor_ids = set()
            stack.callback(lambda: User.objects.filter(pk__in=actor_ids).delete())
            Project, Document, Membership = _models(stack)
            grants = _permissions(stack, Project, Document)
            a = Project.objects.create(name="A")
            b = Project.objects.create(name="B")
            actors = {}
            for role in ("guest", "member", "editor", "manager"):
                actor = routes._user(f"guide_{role}")
                actor_ids.add(actor.pk)
                actor.user_permissions.add(grants["view_project"], grants["change_project"])
                actors[role] = User.objects.get(pk=actor.pk)
                Membership.objects.create(user=actor, project=a, role=role)
            alice = actors["editor"]
            Membership.objects.create(user=alice, project=b, role="guest")
            app = SimpleNamespace(
                Document=Document, Membership=Membership, a=a, b=b, alice=alice, actors=actors, grants=grants
            )

            def build(suffix):
                projects = ViewSet(name="project", model=Project, ordering="pk", icon_header="fa-solid fa-folder")
                app.documents = ViewSet(
                    name=f"documents{suffix}", model=Document, parent=ParentViewSet(name="project", attribute="project")
                )

                class ProjectTable(TableWithViewContext):
                    documents = LinkChildColumn(app.documents.name)

                    class Meta:
                        model = Project
                        fields = ("name",)

                class ProjectList(ListViewTableMixin, ListViewPermissionRequired):
                    cv_viewset = projects
                    table_class = ProjectTable

                package = _guide_modules(patch, app, recipe)
                app.views = package.views
                app.rules = package.permissions
                _other_destinations(app)
                return app, [projects, app.documents]

            with routes.isolated_routes(build):
                if interrupt:
                    raise RuntimeError("interrupted guide setup")
                yield app

    return open_app


def _baseline():
    with pytest.raises(NoReverseMatch):
        reverse("project-list")
    return (
        set(User.objects.values_list("pk", "username")),
        set(connection.introspection.table_names()),
        set(Permission.objects.filter(content_type__app_label=LABEL).values_list("pk", "codename")),
        set(ContentType.objects.filter(app_label=LABEL).values_list("pk", "model")),
        dict(routes._REGISTRY),
        settings.ROOT_URLCONF,
        resolve("/i18n/setlang/").func,
        getattr(User, "projectmembership_set", None),
        {name for name in sys.modules if name.startswith(LABEL)},
    )


def _url(app, key, project, document=None):
    kwargs = {"project_pk": project.pk}
    if document is not None:
        kwargs["pk"] = document.pk
    return reverse(app.documents.get_router_name(key), kwargs=kwargs)


@contextmanager
def _observe(target, project, *, collection_rule=None):
    """Observe the destination checks separately from links in the rendered response."""
    events = []
    guard = target._cv_ancestor_guard
    check = target.cv_check_request

    def admitted(self):
        first = getattr(self, "_cv_ancestor_state", None) is None
        response = guard(self)
        if first and response is None:
            assert self._cv_ancestor_state.parent == project
            events.append("ancestor")
        return response

    def checked(self):
        if collection_rule is not None:
            collection_rule.reset_mock()
        try:
            response = check(self)
        except PermissionDenied:
            events.append("denied")
            raise
        except Http404:
            events.append("concealed")
            raise
        finally:
            # The response can render fresh links using the very same rule.
            if collection_rule is not None:
                collection_rule.assert_called_once_with(self.request.user, project)
        events.append("allowed" if response is None else "response")
        return response

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(target, "_cv_ancestor_guard", admitted)
        patch.setattr(target, "cv_check_request", checked)
        if target.cv_key in ("update", "delete"):
            rule = target.cv_action_enabled
            gate_name = "has_permission" if hasattr(target, "has_permission") else "_cv_check_dispatch_state"
            gate = getattr(target, gate_name)

            def state(user, obj):
                result = rule(user, obj)
                events.append("enabled" if result else "disabled")
                return result

            def observe_gate(self, *args, **kwargs):
                with patch.context() as checks:
                    checks.setattr(target, "cv_action_enabled", staticmethod(state))
                    return gate(self, *args, **kwargs)

            patch.setattr(target, gate_name, observe_gate)
        yield events


def _assert_roles(app):
    draft = app.Document(title="Draft", project=app.a)
    rules = app.rules
    for role, actor in app.actors.items():
        assert actor.has_perms([f"{LABEL}.view_project", f"{LABEL}.change_project"])
        assert rules.can_open_documents(actor, app.a) is (role != "guest")
        assert rules.can_create_document(actor, app.a) is (role in ("editor", "manager"))
        assert rules.can_edit_document(actor, draft) is (role in ("editor", "manager"))
        assert rules.can_delete_document(actor, draft) is (role == "manager")
    inactive = User.objects.get(pk=app.alice.pk)
    inactive.is_active = False
    for user in (AnonymousUser(), inactive):
        assert not rules.can_open_documents(user, app.a)


def test_guide_collection(guide_app):
    assert RULES in GUIDE.read_text() and COLLECTION in GUIDE.read_text()
    before = _baseline()
    with pytest.raises(RuntimeError, match="interrupted guide setup"), guide_app(interrupt=True):
        pytest.fail("setup should have stopped")
    assert _baseline() == before

    with guide_app() as app:
        assert not hasattr(User, "projectmembership_set")
        _assert_roles(app)
        rule = app.rules.can_open_documents
        assert app.views.can_open_documents is rule
        client = routes._client(app.alice)
        for _ in range(2):
            rule.reset_mock()
            response = client.get(reverse("project-list"))
            assert response.status_code == 200
            rows = html.fromstring(response.content).xpath("//tbody/tr")
            assert [row.xpath("./td[1]/text()")[0].strip() for row in rows] == ["A", "B"]
            (link,) = rows[0].xpath(".//a")
            assert link.text_content().strip() == "Documents"
            assert link.get("href") == _url(app, "list", app.a)
            assert not rows[1].xpath(".//a")
            assert [call.args for call in rule.call_args_list] == [(app.alice, app.a), (app.alice, app.b)]
            for project, status in ((app.a, 200), (app.b, 403)):
                with _observe(app.views.DocumentList, project, collection_rule=rule) as events:
                    assert client.get(_url(app, "list", project)).status_code == status
                assert events == ["ancestor", "allowed" if status == 200 else "denied"]
    assert _baseline() == before


def _request(app, actor, key, project, document, status, decisions, *, post=None):
    target = app.documents.get_view_class(key)
    url = _url(app, key, project, document)
    client = routes._client(actor)
    with _observe(target, project) as events:
        response = client.get(url) if post is None else client.post(url, post)
    assert response.status_code == status
    assert events == ["ancestor", *decisions]
    return response


def _control(app, actor, key, document, expected):
    target = app.documents.get_view_class(key)
    assert check_link_access(target, actor, obj=document, known_ancestors=[app.a]) is expected
    client = routes._client(actor)
    url = _url(app, key, app.a, document)
    for mode in ("hide", "disable"):
        with pytest.MonkeyPatch.context() as patch:
            if mode == "disable":
                patch.setattr(target, "cv_inaccessible_actions", mode)
            response = client.get(_url(app, "list", app.a))
            assert response.status_code == 200
            (row,) = html.fromstring(response.content).xpath("//tr[td]")
            controls = row.xpath(".//*[@cv-key=$key]", key=key)
            if expected is LinkAccess.ALLOWED:
                assert len(controls) == 1 and controls[0].get("href", "").partition("?")[0] == url
            elif mode == "hide":
                assert controls == []
            else:
                (button,) = controls
                reason = "permission" if expected is LinkAccess.DENIED_PERMISSION else "state"
                assert button.tag == "button" and "disabled" in button.attrib
                assert button.get("data-cv-disabled") == reason
                assert {"href", "data-cv-action", "data-cv-modal"}.isdisjoint(button.attrib)
                assert url not in html.tostring(row, encoding="unicode")


def _edit_matrix(app):
    document = app.Document.objects.create(title="Draft", project=app.a)
    for role, published, expected, order in (
        ("member", False, LinkAccess.DENIED_PERMISSION, ["denied"]),
        ("editor", False, LinkAccess.ALLOWED, ["allowed", "enabled"]),
        ("editor", True, LinkAccess.DENIED_STATE, ["allowed", "disabled"]),
        ("manager", True, LinkAccess.DENIED_STATE, ["allowed", "disabled"]),
    ):
        actor = app.actors[role]
        document.published = published
        document.save(update_fields=["published"])
        for _ in range(2):
            _control(app, actor, "update", document, expected)
            response = _request(app, actor, "update", app.a, document, 200 if expected else 403, order)
        if expected:
            assert list(response.context["form"].fields) == ["title"]
            assert html.fromstring(response.content).xpath("//form//input[@name='title']/@value") == [document.title]
        previous = document.title
        payload = {"title": f"Edit by {role} on {previous}", "project": app.b.pk, "published": "on"}
        _request(app, actor, "update", app.a, document, 302 if expected else 403, order, post=payload)
        document.refresh_from_db()
        assert document.title == (payload["title"] if expected else previous)
        assert document.project_id == app.a.pk and document.published is published
    return document


def test_guide_document_roles(guide_app):
    assert UPDATE in GUIDE.read_text() and STATE in GUIDE.read_text()
    with guide_app() as app:
        published = _edit_matrix(app)
        manager = app.actors["manager"]
        member = app.actors["member"]
        _control(app, manager, "delete", published, LinkAccess.DENIED_STATE)
        for payload in (None, {}):
            _request(app, manager, "delete", app.a, published, 403, ["allowed", "disabled"], post=payload)
        published.refresh_from_db()
        assert published.published

        other = app.Document.objects.create(project=app.b, title="Other project")
        for key in ("detail", "create", "update", "delete"):
            obj = None if key == "create" else other
            target = app.documents.get_view_class(key)
            assert (
                check_link_access(target, app.alice, obj=obj, known_ancestors=[app.b]) is LinkAccess.DENIED_PERMISSION
            )
            _request(app, app.alice, key, app.b, obj, 403, ["denied"])
            if key != "detail":
                _request(app, app.alice, key, app.b, obj, 403, ["denied"], post={"title": "Changed"})
        assert list(app.Document.objects.filter(project=app.b).values_list("title", flat=True)) == ["Other project"]

        _request(app, member, "detail", app.a, published, 200, ["allowed"])
        data = {"title": "Created", "project": app.b.pk, "published": "on"}
        _request(app, member, "create", app.a, None, 403, ["denied"], post=data)
        assert not app.Document.objects.filter(title="Created").exists()
        _request(app, app.alice, "create", app.a, None, 302, ["allowed"], post=data)
        draft = app.Document.objects.get(title="Created")
        assert draft.project_id == app.a.pk and not draft.published
        for actor, status, decisions in ((app.alice, 403, ["denied"]), (manager, 302, ["allowed", "enabled"])):
            _request(app, actor, "delete", app.a, draft, status, decisions, post={})
            assert app.Document.objects.filter(pk=draft.pk, title="Created").exists() is (status == 403)


def test_guide_stale_form(guide_app):
    with guide_app() as app:
        draft = app.Document.objects.create(title="Original", project=app.a)
        form = _request(app, app.alice, "update", app.a, draft, 200, ["allowed", "enabled"])
        assert form.context["form"].initial["title"] == "Original"

        # Bob publishes in the database while Alice still has the old form open.
        assert app.Document.objects.filter(pk=draft.pk).update(published=True) == 1
        data = {"title": "Alice's edit"}
        assert app.views.DocumentForm(data, instance=draft).is_valid()
        _request(app, app.alice, "update", app.a, draft, 403, ["allowed", "disabled"], post=data)
        draft.refresh_from_db()
        assert draft.published and draft.title == "Original"


def _doc_link(page, text, target, destination=GUIDE):
    assert f"]({target})" in text
    path, _, fragment = target.partition("#")
    assert (page.parent / path).resolve() == destination.resolve()
    assert destination.is_file()
    if fragment:
        assert fragment in _anchors(destination)


def _discovery_links():
    faq = DOCS / "faq.md"
    for heading in (
        "### Gate surrounding markup by permission",
        "## Where does each hook run, and which one should I override?",
    ):
        answer = _section(faq.read_text(), heading)
        assert "cv_check_request" in answer and "direct URL" in answer
        _doc_link(faq, answer, "reference/permissions_and_access.md")

    stability = DOCS / "development/stability.md"
    (inventory,) = (p for p in stability.read_text().split("\n\n") if "**Declared attributes and hooks**" in p)
    _doc_link(stability, inventory, "../reference/permissions_and_access.md#request-authorization")
    return _flat(inventory)


def test_guide_discovery():
    lifecycle = REFERENCE / "request_lifecycle.md"
    for heading in ("## Overview", "## Hook reference"):
        body = _section(lifecycle.read_text(), heading)
        text = _flat(body)
        assert "cv_check_request()" in text
        assert "after ancestor admission and before the handler" in text
        for word in ("POST validation", "write transaction", "cv_on_commit"):
            assert word in text
        if heading == "## Overview":
            _doc_link(lifecycle, body, "permissions_and_access.md#order-by-view-family")

    inventory = _discovery_links()
    for phrase in (
        "CrudView.cv_check_request(self) -> HttpResponse | None",
        "once when reached",
        "after ancestor admission and before the handler",
        "None to continue",
        "response to stop",
        "PermissionDenied",
        "Http404",
        "Other exceptions propagate",
        "cv_has_access_for_parent",
        "BulkFormViewPermissionRequired",
    ):
        assert phrase in inventory


def test_request_specialist_links():
    inventory = _discovery_links()
    further = _section(GUIDE.read_text(), "## Further reading")
    for name, heading, anchor in (
        ("link_access", "## Permission by parent", "protect-the-nested-collection"),
        ("action_enabled", "## Enforcement Points", "order-by-view-family"),
        ("nested", "### Request order and responses", "order-by-view-family"),
        ("guardian", "## Request checks and row filtering", "order-by-view-family"),
        ("request_lifecycle", "## Overview", "order-by-view-family"),
        ("manage", "### Step fields", "request-authorization"),
    ):
        page = REFERENCE / f"{name}.md"
        _doc_link(page, _section(page.read_text(), heading), f"permissions_and_access.md#{anchor}")
        _doc_link(GUIDE, further, page.name + ("#access-check" if name == "manage" else ""), page)

    lifecycle = (REFERENCE / "request_lifecycle.md").read_text()
    manage = (REFERENCE / "manage.md").read_text()
    fields = _flat(_section(manage, "### Step fields"))
    timing = "after ancestor admission and before the handler"
    assert timing in inventory and timing in fields
    for heading in ("## Overview", "## Hook reference"):
        introduction = _flat(_section(lifecycle, heading).strip().split("\n\n")[0])
        assert "cv_check_request()" in introduction and timing in introduction
        for later in ("POST validation", "write transaction", "cv_on_commit"):
            assert introduction.index(timing) < introduction.index(later)
    assert _row(_section(lifecycle, "## Hook reference"), "`cv_check_request()`")[2] == "before the handler"

    examples = fields.split("Observed how values include", 1)[1].split("and Guardian's", 1)[0]
    assert "cv_check_request" in examples and "dispatch_action_state" in examples
    for phrase in (
        'custom_gate with how="cv_check_request"',
        "source names the outer bound hook",
        "result records",
        "decided_by points to its step number",
        "separate action_state",
    ):
        assert phrase in fields, phrase

    boundaries = _flat(_section(manage, "### Custom method boundaries"))
    for phrase in (
        "Returning None adds no hook step",
        "forwards to super().cv_check_request()",
        "self.cv_get_action_object() reaches the wrapped self.get_object()",
        "same PermissionDenied escapes, decided_by points to own_permission",
        "super().get_object() still runs Guardian but bypasses the instance wrapper",
        "keeps the denied own_permission row and decided_by points to cv_check_request",
        "cannot distinguish a bare re-raise from a fresh PermissionDenied",
        "where the trace observed the escaping exception",
        "replaces the denial",
        "returning HTTP 404 or raising Http404 gives not_found",
        "unsupported response gives error on the hook",
        "captured handle_no_permission() response",
        "login_redirect",
        "redirect_to_login",
        "early 200",
        "project-list redirect",
        "UnsupportedTraceResponse",
        "cv_get_requirement()",
        'kind="none"',
        "no planned action_state",
    ):
        assert phrase in boundaries, phrase

    limits = _flat(_section(manage, "### Diagnostic limits"))
    for phrase in (
        "actor and ancestor admission before filtering",
        "empty list",
        "unchanged default adds no live action_state",
        "after cv_check_request()",
        "None for a top-level list",
        "immediate parent for a nested queryset-only list",
        "GuardianParentPermissionMixin checks state earlier",
        "get in http_method_names and a callable get handler before the stub",
        "POST-only ActionView",
        "inherited method names",
        "post and options only",
        "can load an object",
        "skips dispatch state",
        "earlier state checks and cv_check_request()",
        "custom POST-only view",
        "listed and callable post handler",
        "PUT-only view",
        "no POST limitation",
        'key="method"',
        'result="not_evaluated"',
        'how="dispatch_action_state"',
        "neither real GET success nor a POST decision",
    ):
        assert phrase in limits, phrase


def test_request_release_and_migration():
    release = current_release_section(version="Unreleased")
    assert release == current_release_section()
    assert release.count("(#489)") == 2
    (added,) = [item for item in _bullets(_section(release, "### Added")) if "(#489)" in item]
    assert "cv_check_request" in added
    (target,) = re.findall(r"\]\((docs/reference/permissions_and_access\.md(?:#[\w-]+)?)\)", added)
    _doc_link(CHANGELOG_MD, added, target)

    anchor = "#request-checks-and-action-state"
    (breaking,) = [item for item in _bullets(_section(release, "### Breaking")) if "(#489)" in item]
    _doc_link(CHANGELOG_MD, breaking, f"docs/migrating-1.0.md{anchor}", MIGRATING_MD)
    migration = MIGRATING_MD.read_text()
    toc = migration.split("\n## ", 1)[0].split("**Views and Python code**", 1)[1]
    link = f"[Request checks and action state]({anchor})"
    assert toc.strip().startswith(f"- {link}\n- [Link access hooks](#link-access-hooks)")
    headings = [m.group() for m in _headings(migration) if m.group(1) == "##"]
    heading = "## Request checks and action state"
    assert headings[headings.index("## Link access hooks") - 1] == heading
    (check,) = [item for item in _bullets(_section(migration, "## Silent breaks")) if link in item]
    assert check.startswith("- [ ]") and "cv_action_enabled" in check and "403" in check

    advice = _section(migration, heading)
    _doc_link(MIGRATING_MD, advice, "reference/permissions_and_access.md#request-authorization")
    _doc_link(MIGRATING_MD, advice, "reference/manage.md#diagnostic-limits", REFERENCE / "manage.md")
    assert "](#request-authorization-and-guardian-configuration)" in advice
    assert "request-authorization-and-guardian-configuration" in _anchors(MIGRATING_MD)
    for passage in (breaking, advice):
        for phrase in (
            "plain views",
            "top-level Guardian lists",
            "nested queryset-only Guardian lists",
            "card lists",
            "cv_action_enabled",
            "403",
        ):
            assert phrase in _flat(passage), phrase
    for phrase in (
        "supported action methods",
        "OPTIONS",
        "405",
        "Earlier denials",
        "presentation-only",
        "rename",
        "cv_check_request(self) -> HttpResponse | None",
        "None to continue",
        "Boolean",
        "private guard calls",
        "repeated handler checks",
        "same rule on links and direct requests",
        "redundant manual state checks",
        "has_permission() without delegating to super() skips its model permission and state checks",
        "Bypassing Guardian get_object() skips its object permission and state checks",
        "plain Resource",
        "remote loader",
        "ManageView",
        "group gate",
        "static policy descriptions",
        "opaque redirects",
    ):
        assert phrase in _flat(advice), phrase


def _combined_grants(app):
    draft = app.Document.objects.create(title="Draft", project=app.a)
    assert not app.alice.has_perm(f"{LABEL}.change_document")
    _control(app, app.alice, "update", draft, LinkAccess.DENIED_PERMISSION)
    _request(app, app.alice, "update", app.a, draft, 403, [])

    def grant_change(actor):
        actor.user_permissions.add(app.grants["change_document"])
        actor = User.objects.get(pk=actor.pk)
        assert actor.has_perm(f"{LABEL}.change_document")
        return actor

    member = grant_change(app.actors["member"])
    _control(app, member, "update", draft, LinkAccess.DENIED_PERMISSION)
    _request(app, member, "update", app.a, draft, 403, ["enabled", "denied"])

    editor = grant_change(app.alice)
    _control(app, editor, "update", draft, LinkAccess.ALLOWED)
    _request(app, editor, "update", app.a, draft, 200, ["enabled", "allowed"])

    draft.published = True
    draft.save(update_fields=["published"])
    _control(app, editor, "update", draft, LinkAccess.DENIED_STATE)
    _request(app, editor, "update", app.a, draft, 403, ["disabled"])


def _project_refusal(app, recipe):
    draft = app.Document.objects.create(title="Draft", project=app.a)
    actor = app.actors["member"]
    if recipe == CONCEAL:
        _control(app, actor, "update", draft, LinkAccess.DENIED_PERMISSION)
        _request(app, actor, "update", app.a, draft, 404, ["concealed"])
        _request(app, app.alice, "update", app.a, draft, 200, ["allowed", "enabled"])
        draft.published = True
        draft.save(update_fields=["published"])
        _request(app, app.alice, "update", app.a, draft, 403, ["allowed", "disabled"])
        target, project, obj = app.views.DocumentUpdate, app.a, draft
    else:
        actor = app.alice
        target, project, obj = app.views.DocumentList, app.b, None
        assert check_link_access(target, actor, known_ancestors=[app.b]) is LinkAccess.DENIED_PERMISSION
        _request(app, actor, "list", app.a, None, 200, ["allowed"])
        response = _request(app, actor, "list", app.b, None, 302, ["response"])
        assert response.url == reverse("project-list")

    # The project recipe cannot replace an earlier ancestor denial.
    actor.user_permissions.clear()
    client = routes._client(User.objects.get(pk=actor.pk))
    with _observe(target, project) as events:
        assert client.get(_url(app, target.cv_key, project, obj)).status_code == 403
    assert events == []


@pytest.mark.parametrize("recipe", RECIPES, ids=["django", "mixin", "404", "redirect"])
def test_guide_recipes(guide_app, recipe):
    with guide_app(recipe=recipe) as app:
        if recipe == DJANGO:
            _combined_grants(app)
        elif recipe == MIXIN:
            _edit_matrix(app)
        else:
            _project_refusal(app, recipe)


def test_guide_contract():
    text = GUIDE.read_text()
    headings = [m.group() for m in _headings(text) if m.group(1) == "##"]
    assert "## Practical recipes" in headings
    assert headings[headings.index(DEFAULT) + 1] == "## Order by view family"
    recipes = _section(text, "## Practical recipes")
    assert [m.group() for m in _headings(recipes) if m.group(1) == "###"] == list(RECIPES)
    inventory = (RULES, COLLECTION, UPDATE, STATE, DEFAULT, *RECIPES)
    assert FENCE.findall(text) == [_fence(GUIDE, heading) for heading in inventory]
    assert text.count("```python") == len(inventory) == 9
    namespace = {"HttpResponse": HttpResponse}
    exec(compile(_fence(GUIDE, DEFAULT), str(GUIDE), "exec"), namespace)
    assert namespace["cv_check_request"](CrudView()) is None

    orders = _section(text, "## Order by view family")
    for family, sequence in (
        ("Plain view", "Project check → state → handler"),
        (
            "Core `PermissionRequired`, including the built-in bulk destination",
            "model permission then state → project check → handler",
        ),
        ("Guardian object view", "Each `get_object()` checks object permission then state"),
        (
            "Nested Guardian collection using the parent mixin, including nested create",
            "state on the resolved parent → project check → handler",
        ),
        (
            "Top-level Guardian list or nested queryset-only Guardian list",
            "Project check → state on `None` or the resolved immediate parent",
        ),
        (
            "Top-level Guardian create using core permission checks",
            "Model permission and state → project check → handler",
        ),
    ):
        assert sequence in _row(orders, family)[1]
    contract = _flat(orders)
    for phrase in (
        "skips its model permission and state checks",
        "skips that lookup's object permission and state checks",
        "Dispatch adds no replacement",
        "can disclose whether a document exists before object authorization",
        "unguarded lookup by primary key",
        "calls the overridable cv_get_parent_object()",
        "takes the resolved parent directly",
        "runs once for OPTIONS and unsupported methods",
        "GET on a POST-only ActionView returns 405",
        "rejects HTTP DELETE with 405",
        "grants no right to write",
    ):
        assert phrase in contract
    assert 'kind="none" from cv_get_requirement()' in _flat(_section(text, DEFAULT))
    assert "three document reads" in _flat(_section(text, STATE))
    redirect = _section(recipes, REDIRECT)
    for phrase in ("cv_access", "error", "UnsupportedTraceResponse", "(manage.md#diagnostic-limits)"):
        assert phrase in redirect

    further = _section(text, "## Further reading")
    for page in ("link_access", "action_enabled", "nested", "guardian", "request_lifecycle", "manage"):
        fragment = "#access-check" if page == "manage" else ""
        assert f"]({page}.md{fragment})" in further
        assert (REFERENCE / f"{page}.md").is_file()
    assert {"access-check", "diagnostic-limits"} <= _anchors(REFERENCE / "manage.md")
