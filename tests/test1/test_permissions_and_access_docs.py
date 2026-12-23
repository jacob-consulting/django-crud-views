"""Run the Permissions and access examples as a small isolated Django application."""

import re
import sys
from contextlib import ExitStack, contextmanager
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock

import pytest
import yaml
from django import forms
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import PermissionDenied
from django.db import connection, models
from django.test.utils import CaptureQueriesContext, isolate_apps
from django.urls import NoReverseMatch, resolve, reverse
from lxml import html

from crud_views.lib.table import LinkChildColumn, TableWithViewContext
from crud_views.lib.views import ListViewPermissionRequired, ListViewTableMixin
from crud_views.lib.viewset import ParentViewSet, ViewSet
from tests.test1 import test_ancestor_authorization as routes
from tests.test1.test_ancestor_docs import _fence
from tests.test1.test_check_request import selects
from tests.test1.test_label_mode_docs import DOCS, _section

REFERENCE = DOCS / "reference"
GUIDE = REFERENCE / "permissions_and_access.md"
RULES = "### Define the business rules"
COLLECTION = "### Protect the nested collection"
LABEL = "permissions_guide"
User = get_user_model()


def test_guide_navigation():
    pages = (REFERENCE / ".pages").read_text()
    nav = next(group["Core views"] for group in yaml.safe_load(pages)["nav"] if "Core views" in group)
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


def _guide_modules(patch, app):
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
    exec(compile(_fence(GUIDE, COLLECTION), str(GUIDE), "exec"), vars(package.views))
    return package


@pytest.fixture
def guide_app(transactional_db, monkeypatch):
    @contextmanager
    def open_app(*, interrupt=False):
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

                package = _guide_modules(patch, app)
                app.views = package.views
                app.rules = package.permissions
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
    """Only log successful ancestor resolution and the real project decision."""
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
        finally:
            # The response can render fresh links using the very same rule.
            if collection_rule is not None:
                collection_rule.assert_called_once_with(self.request.user, project)
        events.append("allowed" if response is None else "response")
        return response

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(target, "_cv_ancestor_guard", admitted)
        patch.setattr(target, "cv_check_request", checked)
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
