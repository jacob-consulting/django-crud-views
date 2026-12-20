"""Execute the published navigation recipes, including cold settings startup."""

import json
import os
import re
import subprocess
import sys
import textwrap
import unicodedata
from pathlib import Path
from types import ModuleType
from urllib.parse import unquote, urlsplit

import pytest
from django.contrib.auth.models import AnonymousUser, User
from django.template import Context, Template
from django.test import RequestFactory, override_settings
from django.urls import resolve, reverse
from lxml import html

from crud_views.lib.views import DetailView, UpdateView
from crud_views.lib.viewset import ViewSet
from crud_views_experimental import navigation as api
from tests.test1.app.models import Car, Vehicle
from tests.test1.changelog import current_release_section
from tests.test1.test_ancestor_authorization import isolated_routes

ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ROOT / "docs/experimental/navigation.md"
DOCS_BASE = "https://django-crud-views.readthedocs.io/en/latest/"


def _unfenced_lines(markdown):
    """The README/docs use backtick or tilde fences and ATX headings."""
    fence = ""
    for line in markdown.splitlines():
        if fence:
            closing = line.strip()
            if set(closing) == {fence[0]} and len(closing) >= len(fence):
                fence = ""
            continue
        if match := re.match(r"^\s*(`{3,}|~{3,})", line):
            fence = match[1]
            continue
        yield line


def _heading_slugs(markdown):
    # MkDocs' default Python-Markdown slug algorithm, without a docs dependency.
    slugs = set()
    for line in _unfenced_lines(markdown):
        if match := re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", line):
            text = unicodedata.normalize("NFKD", match[1]).encode("ascii", "ignore").decode("ascii")
            text = re.sub(r"[^\w\s-]", "", text).strip().lower()
            slugs.add(re.sub(r"[-\s]+", "-", text))
    return slugs


def _assert_readme_doc_links(text):
    """Validate the README's inline links/autolinks against this checkout only."""
    inventory = set()
    for line in _unfenced_lines(text):
        for inline, autolink in re.findall(r"\]\(([^)\s]+)\)|<(https?://[^<>\s]+)>", line):
            url = inline or autolink
            parsed = urlsplit(url)
            if not parsed.scheme and not parsed.netloc:
                assert not parsed.path.lstrip("./").startswith("docs/"), f"Relative README docs URL: {url}"
            if parsed.hostname != "django-crud-views.readthedocs.io":
                continue
            assert url.startswith(DOCS_BASE), f"README docs URL must start with {DOCS_BASE}: {url}"
            page = parsed.path.removeprefix("/en/latest/")
            assert not page or page.endswith("/"), f"README docs page URL must end in '/': {url}"
            docs = ROOT / "docs"
            candidates = (docs / f"{page.rstrip('/')}.md", docs / page / "index.md") if page else (docs / "index.md",)
            target = next((candidate for candidate in candidates if candidate.is_file()), None)
            assert target is not None, f"README docs URL {url} has no local page: {candidates}"
            if parsed.fragment:
                assert unquote(parsed.fragment) in _heading_slugs(target.read_text(encoding="utf-8")), (
                    f"README docs URL {url} has no matching heading in {target}"
                )
            inventory.add(url)
    required = {
        DOCS_BASE + page
        for page in (
            "",
            "reference/resources/",
            "reference/theme/",
            "reference/templates/",
            "experimental/navigation/",
            "migrating-1.0/#experimental-navigation-app-move",
            "getting_started/demo/",
        )
    }
    assert required <= inventory, f"Missing README documentation links: {sorted(required - inventory)}"


def test_readme_project_documentation_links_resolve():
    _assert_readme_doc_links((ROOT / "README.md").read_text(encoding="utf-8"))


@pytest.mark.parametrize(
    "broken",
    [
        DOCS_BASE + "missing-readme-page/",
        DOCS_BASE + "reference/templates/#missing-readme-heading",
        "docs/reference/templates.md",
    ],
    ids=["missing-page", "missing-fragment", "relative-url"],
)
def test_readme_project_documentation_links_reject_broken_targets(broken):
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    target = DOCS_BASE + "reference/templates/"
    assert text.count(target) == 1
    with pytest.raises(AssertionError, match=re.escape(broken)):
        _assert_readme_doc_links(text.replace(target, broken, 1))


def recipe(name, language="python", path=REFERENCE):
    match = re.search(rf"<!-- recipe: {re.escape(name)} -->\n```{language}\n(.*?)\n```", path.read_text(), re.DOTALL)
    assert match, f"Missing published recipe: {name}"
    return match[1]


def execute(name, **context):
    namespace = {"Navigation": api.Navigation, "NavNode": api.NavNode, "NavigationContext": api.NavigationContext}
    namespace.update(context)
    exec(compile(recipe(name), f"{REFERENCE}#{name}", "exec"), namespace)
    return namespace


@pytest.fixture(autouse=True)
def navigation_settings(monkeypatch):
    from crud_views_experimental.navigation import _integration

    monkeypatch.setattr(_integration, "_REGISTRY", {})
    with override_settings(CRUD_VIEWS_NAVS={}, CRUD_VIEWS_NAVIGATION_DIAGNOSTICS="off"):
        yield


@pytest.fixture
def request_with_user():
    request = RequestFactory().get("/help/")
    request.user = AnonymousUser()
    return request


def test_documented_static_template_and_metadata_recipes(request_with_user):
    values = execute("static-menu", request=request_with_user)
    rendered = Template(recipe("saved-result", "django")).render(Context(values))
    document = html.fromstring(rendered)
    assert document.xpath('//a[@href="/help/"][@aria-current="page"]')
    assert document.xpath('//a[@href="https://example.com/manual/"]')
    exported = json.loads(document.xpath('//script[@id="support-navigation-data"]')[0].text)
    assert exported == values["payload"] == values["result"].to_data()
    assert set(exported[0]) == {
        "id",
        "label",
        "icon",
        "url",
        "active",
        "active_ancestor",
        "current_page",
        "metadata",
        "children",
    }
    dynamic = execute("dynamic-metadata", request=request_with_user)
    assert dynamic["events"] == ["children", "hook"]
    payload = dynamic["data"]
    payload[0]["children"][0]["metadata"]["completed"] = False
    assert dynamic["tree"].to_data()[0]["children"][0]["metadata"]["completed"] is True
    dynamic["dynamic"].resolve(api.NavigationContext(request=request_with_user))
    assert dynamic["events"] == ["children", "hook", "children", "hook"]


def test_documented_whole_name_override_and_local_attachment(request_with_user):
    values = execute("static-menu", request=request_with_user)
    execute("name-override", menu=values["menu"])

    class Attached(api.CrudViewNavigationMixin):
        cv_navigations = {"local": values["menu"], "global": "support"}

    view = Attached()
    view.request = request_with_user
    with override_settings(CRUD_VIEWS_NAVS={"support": api.Navigation(items=[]), "local": api.Navigation(items=[])}):
        assert view.cv_get_navigation_context("local").request is request_with_user
        assert view.cv_resolve_navigation("local").nodes[0].id == "help"
        assert view.cv_resolve_navigation("global").nodes == []
        rendered = Template(
            '{% load crud_views_experimental_navigation %}{% resolve_navigation "local" as menu %}'
            '{% render_navigation menu %}{{ menu.to_data|json_script:"local-data" }}'
        ).render(Context({"request": request_with_user, "view": view}))
        assert 'href="/help/"' in rendered
        assert 'id="local-data"' in rendered
    assert api.get_navigation("support") is values["menu"]


@pytest.mark.django_db
def test_documented_saved_base_subclass_identity_recipe(django_assert_num_queries):
    def build(suffix):
        viewset = ViewSet(name=f"docvehicle{suffix}", model=Vehicle)
        for base in (DetailView, UpdateView):
            type(f"Doc{base.__name__}", (base,), {"cv_viewset": viewset})
        _ = viewset.permissions
        return viewset, [viewset]

    with isolated_routes(build) as viewset:
        car = Car.objects.create(name="Documentation car")
        vehicle_base = Vehicle.objects.non_polymorphic().get(pk=car.pk)
        user = User(is_superuser=True, is_active=True)
        with django_assert_num_queries(0):
            values = execute("saved-identity", vehicle_viewset=viewset, car=car, vehicle_base=vehicle_base, user=user)
        same, other = values["identity_result"].nodes
        assert same.active
        assert not other.active
        assert same.url == other.url == reverse(viewset.get_router_name("detail"), kwargs={"pk": car.pk})
        assert resolve(same.url).func.view_class is viewset.get_view_class("detail")
        assert vehicle_base._state.db == "default"


@pytest.mark.parametrize("remove_match", [False, True])
@pytest.mark.django_db
def test_documented_missing_resolver_recipe(remove_match, django_assert_num_queries):
    # A real ordinary Django route from the test URLconf, not a fabricated resolver result.
    from django.http import HttpResponse
    from django.urls import path

    routes = ModuleType("documented_ordinary_routes")
    routes.urlpatterns = [path("help/", lambda request: HttpResponse(), name="docs-help")]
    with override_settings(ROOT_URLCONF=routes):
        with django_assert_num_queries(0):
            values = execute("missing-resolver", help_url_name="docs-help", user=AnonymousUser())
            if remove_match:
                del values["request"].resolver_match
                repeated = api.Navigation(
                    items=[
                        api.NavNode(id="named", label="Help", url_name="docs-help"),
                        api.NavNode(id="literal", label="Help", url="/help/"),
                    ]
                ).resolve(api.NavigationContext(request=values["request"]))
                assert not repeated.nodes[0].active
                assert repeated.nodes[1].current_page
        assert values["ordinary"].nodes[0].url == "/help/"


@pytest.mark.parametrize("kind", ["direct", "dotted"])
def test_documented_settings_startup_recipes(tmp_path, kind):
    """The actual published settings bodies run before late settings and django.setup."""
    settings_code = recipe(f"{kind}-settings") + textwrap.dedent("""
        SECRET_KEY = 'documentation-test'
        ROOT_URLCONF = 'docs_urls'
        TEMPLATES = [{'BACKEND': 'django.template.backends.django.DjangoTemplates', 'APP_DIRS': True}]
        CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = 'off'
    """)
    (tmp_path / "docs_settings.py").write_text(settings_code)
    (tmp_path / "site_navigation.py").write_text(recipe("dotted-declaration"))
    (tmp_path / "unused_navigation.py").write_text("raise AssertionError('unused dotted import')\n")
    (tmp_path / "docs_urls.py").write_text(
        textwrap.dedent("""
        from django.contrib.auth.models import User
        from crud_views.lib.viewset import ViewSet
        from crud_views.lib.views import ListView
        users = ViewSet(name='users', model=User)
        class Users(ListView):
            cv_viewset = users
        urlpatterns = users.urlpatterns
    """)
    )
    code = textwrap.dedent(f"""
        import sys
        from pathlib import Path
        import crud_views
        assert Path(crud_views.__file__).resolve() == Path({str(ROOT / "src/crud_views/__init__.py")!r})
        from django.conf import settings
        from crud_views_experimental.navigation import (
            Navigation, NavNode, NavigationContext, ResolvedNode, ResolvedNavigation,
            get_navigation, register_navigation, resolve_navigation, CrudViewNavigationMixin,
        )
        assert not settings.configured
        assert 'crud_views_experimental.navigation._resolver' not in sys.modules
        import django
        django.setup()
        from django.apps import apps
        assert apps.get_app_config('crud_views_experimental').name == 'crud_views_experimental'
        import docs_settings
        from crud_views.lib.settings import crud_views_settings
        assert crud_views_settings.manage_group == 'navigation-docs-final-setting'
        assert 'site_navigation' not in sys.modules and 'unused_navigation' not in sys.modules
        assert getattr(docs_settings, 'CALLS', []) == []
        from django.urls import get_resolver, reverse
        get_resolver().url_patterns
        from django.contrib.auth.models import AnonymousUser
        from django.test import RequestFactory
        request = RequestFactory().get('/')
        request.user = AnonymousUser()
        declaration = get_navigation('main')
        assert getattr(docs_settings, 'CALLS', []) == []
        if {kind!r} == 'dotted':
            import site_navigation
            assert site_navigation.CALLS == []
        data = resolve_navigation('main', NavigationContext(request=request)).to_data()
        if {kind!r} == 'direct':
            assert data[0]['id'] == 'directory' and data[0]['url'] is None
            node = data[0]['children'][0]
            assert node['metadata'] == {{'source': 'direct'}}
            assert docs_settings.CALLS == ['provider', 'hook']
        else:
            node = data[0]
            assert site_navigation.CALLS == ['provider']
        assert (node['id'], node['url']) == ('users', reverse('users-list'))
        assert node['url'] == '/users/'
        assert 'unused_navigation' not in sys.modules
        print('DOCUMENTED-STARTUP-OK')
    """)
    env = {
        **os.environ,
        "DJANGO_SETTINGS_MODULE": "docs_settings",
        "PYTHONPATH": os.pathsep.join((str(ROOT / "src"), str(tmp_path))),
    }
    child = subprocess.run(
        [sys.executable, "-c", code], env=env, cwd=tmp_path, capture_output=True, text=True, timeout=20
    )
    assert child.returncode == 0, child.stdout + child.stderr
    assert "DOCUMENTED-STARTUP-OK" in child.stdout


def test_documented_logging_matches_example_configuration():
    import ast

    config = execute("logging")["LOGGING"]
    module = ast.parse((ROOT / "examples/bootstrap5/project/settings.py").read_text())
    example = next(
        node.value
        for node in module.body
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "LOGGING" for target in node.targets)
    )
    assert config == ast.literal_eval(example)


@pytest.mark.parametrize("renderer", ["navbar", "tree"])
def test_documented_renderer_content_and_class_overrides(renderer, request_with_user, monkeypatch):
    from django.http import HttpResponse
    from django.urls import path

    from crud_views.lib import button_classes
    from tests.test1.test_experimental_navigation_rendering import templates

    monkeypatch.setattr(button_classes, "_THEME_BUTTON_CLASSES", {})
    routes = ModuleType("documented_render_routes")
    routes.urlpatterns = [path("help/", lambda request: HttpResponse(), name="docs-help")]
    stock_path = f"crud_views_experimental/navigation/{renderer}.html"
    key = f"experimental-navigation-{'top' if renderer == 'navbar' else 'tree'}:link"
    theme_doc = ROOT / "docs/reference/theme.md"
    with override_settings(ROOT_URLCONF=routes, CRUD_VIEWS_BUTTON_CLASSES={}):
        tree = api.Navigation(
            items=[api.NavNode(id="help", label="<Help>", url_name="docs-help", completed=True)],
            template=stock_path,
        ).resolve(api.NavigationContext(request=request_with_user))
        original = tree.to_data()
        default = html.fromstring(tree.render())
        assert default.xpath('//a[@href="/help/"]')
        assert resolve(default.xpath("//a/@href")[0]).url_name == "docs-help"
        # Execute the actual theme recipe, then exercise the same documented mechanism for top.
        exec(compile(recipe("navigation-classes", path=theme_doc), str(theme_doc), "exec"), {})
        if renderer == "navbar":
            button_classes.register_button_classes({key: "theme-tree-link"})
        assert html.fromstring(tree.render()).xpath('//a[@class="theme-tree-link"]')
        with override_settings(CRUD_VIEWS_BUTTON_CLASSES={key: "project-tree-link"}):
            assert html.fromstring(tree.render()).xpath('//a[@class="project-tree-link"]')
        assert html.fromstring(tree.render()).xpath('//a[@class="theme-tree-link"]')
        tree.node_content_template = "myapp/navigation_content.html"
        with templates({tree.node_content_template: recipe("navigation-content", "django", theme_doc)}):
            rendered = html.fromstring(tree.render())
            assert rendered.xpath('//a[@href="/help/"]/span')[0].text == "<Help>"
            assert rendered.xpath('//a/span[text()="Completed"]')
            assert not rendered.xpath("//help")
        # Same-name normal loader override for each stock path, retaining caller/render context.
        custom = (
            '<section data-doc-custom="{{ render_id }}">{{ marker }} {{ navigation.label }}'
            '{% for node in nodes %}<a href="{{ node.url }}">{{ node.label }}</a>{% endfor %}</section>'
        )
        with templates({stock_path: custom}):
            rendered = html.fromstring(tree.render(context={"marker": "Caller"}))
            assert rendered.get("data-doc-custom").startswith("cv-navigation-")
            assert "Caller" in rendered.text_content()
            assert rendered.xpath('//a[@href="/help/"]')[0].text == "<Help>"
        with templates({"myapp/custom_navigation.html": custom}):
            rendered = tree.render(template="myapp/custom_navigation.html", context={"marker": "Custom path"})
            assert "Custom path" in rendered
        assert tree.to_data() == original


def test_documented_template_class_and_dom_inventories():
    from crud_views_experimental.apps import CrudViewsExperimentalConfig

    theme = (ROOT / "docs/reference/theme.md").read_text().split("## Experimental navigation overrides", 1)[1]
    theme = theme.split("## INSTALLED_APPS ordering", 1)[0]
    buttons = (ROOT / "docs/reference/buttons.md").read_text().split("### Experimental navigation defaults", 1)[1]
    buttons = buttons.split("### Optional workflow defaults", 1)[0]
    expected = CrudViewsExperimentalConfig.crud_views_button_class_defaults
    pattern = r"\| `(experimental-navigation-[^`]+)` \| `([^`]+)` \|"
    assert dict(re.findall(pattern, theme)) == expected
    assert dict(re.findall(pattern, buttons)) == expected
    paths = re.findall(r"`(crud_views_experimental/navigation/[a-z_]+\.html)`", theme)
    assert set(paths) == {
        f"crud_views_experimental/navigation/{name}.html" for name in ("navbar", "tree", "children", "node_content")
    }
    for path in paths:
        assert (ROOT / "src/crud_views_experimental/templates" / path).is_file()
    javascript = (ROOT / "docs/reference/javascript.md").read_text().split("## Experimental navigation", 1)[1]
    javascript = javascript.split("## Manage defaults", 1)[0]
    documented = set(re.findall(r"\| `(data-cv-experimental-[a-z-]+)` \|", javascript))
    templates_source = "\n".join((ROOT / "src/crud_views_experimental/templates" / path).read_text() for path in paths)
    assert documented == set(re.findall(r"data-cv-experimental-[a-z-]+", templates_source))
    assets = recipe("navigation-assets", "django", ROOT / "docs/reference/javascript.md")
    for path in re.findall(r"static '(crud_views_experimental/navigation/[^']+)'", assets):
        assert (ROOT / "src/crud_views_experimental/static" / path).is_file()
    source = (ROOT / "src/crud_views_experimental/static/crud_views_experimental/navigation/tree.js").read_text()
    assert "cv.experimentalNavigation =" in source
    assert "init(root = document)" in source
    for document in (javascript, theme):
        for requirement in (
            "data-js-namespace",
            "Collapse",
            "bootstrap",
            "cv.adapters.collapse.toggle",
            "controls hidden",
            "tree-template and script override",
            "unchanged",
        ):
            assert requirement in document
    assert "globalThis[namespace]?.Collapse" in source


def test_documented_explicit_root_recipe_and_walkthrough_order():
    import ast

    source = recipe("explicit-root-current-view")
    module = ast.parse(source)
    compile(module, f"{REFERENCE}#explicit-root-current-view", "exec")
    assert "from crud_views_experimental.navigation import NavigationContext" in source
    assert "ObjectDetailViewPermissionRequired" in source
    assert 'select_related("question", "page_answer__questionnaire_answer")' in source
    (guard,) = [node for node in ast.walk(module) if isinstance(node, ast.If)]
    assert ast.unparse(guard.test.func) == "self.request.user.has_perms"
    assert ast.literal_eval(guard.test.args[0]) == (
        "navigation_demo.view_questionnaireanswer",
        "navigation_demo.view_pageanswer",
    )
    (resolution,) = [
        node
        for node in ast.walk(guard)
        if isinstance(node, ast.Call) and ast.unparse(node.func) == "questionnaire_navigation.resolve"
    ]
    assert ast.unparse(resolution.args[0]) == "NavigationContext(request=self.request, view=self, root=root)"
    assert {keyword.arg: ast.literal_eval(keyword.value) for keyword in resolution.keywords} == {
        "name": "questionnaire"
    }
    assert "root = self.object.page_answer.questionnaire_answer" in ast.unparse(guard)
    saved = recipe("explicit-root-saved-result", "django")
    assert "{% if tree %}" in saved
    assert "{% render_navigation tree %}" in saved
    assert '{{ tree.to_data|json_script:"questionnaire-navigation-data" }}' in saved
    assert "resolve_navigation" not in saved

    text = REFERENCE.read_text()
    assert text.index("<!-- recipe: explicit-root-current-view -->") < text.index("## Questionnaire answer example")
    section = text.split("## Explicit root and real current view\n", 1)[1].split("## Supported bounds", 1)[0]
    normalized = " ".join(section.split())
    for phrase in (
        "root grants no permissions",
        "real current `view` preserves route-family choice",
        "validate the declared owner ancestry",
        'getattr(context.view, "cv_viewset", None)',
        "`view=None`",
        "`(page, root)`",
        "nearest first",
        "Ordinary question request admission",
        "Application source authorization",
        "Resolver destination checks",
        "before executing the provider",
        "rows, titles and counts before destination filtering",
        "no owner heading/link, relationship field, tree, progress counts or exported tree data",
        "denied destination is not restored by the heading or export",
        "Experimental → Experimental Navigation",
        "**Open flat detail**",
        "same answer using only its primary key",
        "follow an answered sibling",
        "omits the owner NavBar",
    ):
        assert phrase in normalized


def test_documented_experimental_reference_links_and_settings():
    documents = ["index.md", "settings.md", "buttons.md", "theme.md", "javascript.md"]
    for name in documents:
        text = (ROOT / "docs/reference" / name).read_text()
        assert re.search(r"\]\(\.\./experimental/navigation\.md(?:#[^)]+)?\)", text)
    assert "experimental_navigation.md" not in (ROOT / "docs/reference/.pages").read_text()
    assert "docs/reference/.pages" in (ROOT / "mkdocs.yml").read_text()
    settings_doc = (ROOT / "docs/reference/settings.md").read_text().split("## Experimental navigation settings")[1]
    settings_doc = settings_doc.split("## Manage diagnostics")[0]
    assert "call-time" in settings_doc
    assert "whole-name" in settings_doc
    for setting in ("CRUD_VIEWS_NAVS", "CRUD_VIEWS_NAVIGATION_DIAGNOSTICS"):
        assert setting in settings_doc
        assert setting in REFERENCE.read_text()

    # Resolve links introduced by these sections, including exact heading anchors.
    for file, text in (
        (REFERENCE, REFERENCE.read_text()),
        (
            ROOT / "docs/reference/theme.md",
            (ROOT / "docs/reference/theme.md")
            .read_text()
            .split("## Experimental navigation overrides")[1]
            .split("## INSTALLED_APPS ordering")[0],
        ),
        (
            ROOT / "docs/reference/javascript.md",
            (ROOT / "docs/reference/javascript.md")
            .read_text()
            .split("## Experimental navigation")[1]
            .split("## Manage defaults")[0],
        ),
    ):
        for link in re.findall(r"\]\(([^)]+\.md(?:#[^)]+)?)\)", text):
            path, _, anchor = link.partition("#")
            target = (file.parent / path).resolve()
            assert target.is_file(), link
            if anchor:
                headings = re.findall(r"^#{1,6}\s+(.+)$", target.read_text(), re.MULTILINE)
                slugs = {re.sub(r"[^\w\s-]", "", heading).strip().lower().replace(" ", "-") for heading in headings}
                assert anchor in slugs, link


def test_documented_experimental_section_and_catalogue_have_reciprocal_links():
    import ast

    assert "    - experimental\n" in (ROOT / "docs/.pages").read_text()
    pages = (ROOT / "docs/experimental/.pages").read_text()
    assert "title: Experimental" in pages
    assert "- index.md" in pages
    assert "Navigation: navigation.md" in pages
    assert not (ROOT / "docs/reference/experimental_navigation.md").exists()
    index = (ROOT / "docs/experimental/index.md").read_text()
    assert "(navigation.md#questionnaire-answer-example)" in index
    assert "(index.md)" in REFERENCE.read_text()
    apps = execute("activation")["INSTALLED_APPS"]
    assert "crud_views" in apps
    assert "crud_views_experimental" in apps
    module = ast.parse((ROOT / "examples/bootstrap5/project/features.py").read_text())
    (feature,) = [
        node
        for node in ast.walk(module)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "Feature"
        and any(kw.arg == "app" and ast.literal_eval(kw.value) == "navigation_demo" for kw in node.keywords)
    ]
    values = {kw.arg: kw.value for kw in feature.keywords}
    assert ast.literal_eval(values["group"]) == "experimental"
    assert ast.literal_eval(values["url_name"]) == "questionnaire_answer-list"
    (reference,) = values["docs"].elts
    doc = {kw.arg: ast.literal_eval(kw.value) for kw in reference.keywords}
    assert ROOT / "docs" / doc["page"] == REFERENCE
    assert doc["anchor"] == "questionnaire-answer-example"
    live = "https://django-crud-views-demo.onrender.com/experimental-navigation/questionnaire_answer/"
    assert f"]({live})" in REFERENCE.read_text()
    assert f"]({live})" in index


@pytest.mark.parametrize(
    "document", [REFERENCE, ROOT / "superpowers/notes/2026-11-30-questionnaire-navigation-api-draft.md"]
)
def test_documented_questionnaire_example_narrative(document):
    section = document.read_text().split("## Questionnaire answer example\n", 1)[1].split("\n## ", 1)[0]
    assert re.findall(r"^\d\. \*\*(\w+)\*\*", section, re.MULTILINE) == ["Detail", "Preview", "Workflow", "History"]
    normalized = " ".join(section.split())
    for phrase in (
        "same `QuestionnaireAnswer`",
        "saved answers grouped by page",
        "**Not answered**",
        "useful before completion",
        "completion flag",
        "illustrative",
        "samples",
        "**Edit** belongs to the current object's context toolbar",
        "question edit page the tree identifies the question",
        "none of the four owner sections is selected",
        "Review is not an owner section",
        "`PageAnswer` and `QuestionAnswer`",
        "own nested, read-only **Help** URL",
        "**Help for ‹page title or question label›**",  # noqa: RUF001 - match the documented heading notation
        "share one FAQ body",
        "Modal and direct Help requests enforce",
        "complete parent chain",
        "direct Help URL renders a readable full page",
        "preserves the edit URL and unsaved answer",
    ):
        assert phrase in normalized
    for name in ("navbar", "modals"):
        (link,) = re.findall(rf"\]\(([^)]+/{name}\.md)\)", section)
        assert (document.parent / link).resolve() == ROOT / f"docs/reference/{name}.md"


def test_documented_direct_app_migration_and_current_adoption():
    migration = (ROOT / "docs/migrating-1.0.md").read_text().split("## Experimental navigation adoption", 1)[1]
    migration = migration.split("## Link access hooks", 1)[0]
    unreleased = current_release_section(version="1.0.0rc1")
    breaking = unreleased.split("### Breaking\n", 1)[1].split("\n### ", 1)[0]
    added = unreleased.split("- **Experimental navigation** (#423):", 1)[1].split("\n- ", 1)[0]
    for text in (migration, breaking):
        for token in (
            "crud_views_experimental",
            "INSTALLED_APPS",
            "crud_views_experimental.navigation",
            "crud_views_experimental/navigation/",
            "same",
            "dependencies",
            "logger",
            "Restart",
        ):
            assert token.lower() in text.lower()
    for token in (
        "navbar.html",
        "tree.html",
        "children.html",
        "node_content.html",
        "navigation.css",
        "tree.js",
        "collectstatic",
    ):
        assert token in migration
    assert "#experimental-navigation-app-move)" in breaking
    assert "crud_views_experimental.navigation" in added
    assert "crud_views.experimental.navigation" not in added
    assert "docs/experimental/navigation.md" in added
    assert "reference/experimental_navigation.md" not in added
    readme = (ROOT / "README.md").read_text()
    assert "INSTALLED_APPS" in readme
    assert "crud_views_experimental.navigation" in readme
    assert f"({DOCS_BASE}experimental/navigation/)" in readme
    assert "six separate Django apps" in (ROOT / "CLAUDE.md").read_text()
    assert "docs/experimental/.pages" in (ROOT / "mkdocs.yml").read_text()


def test_documented_compatibility_covers_each_public_surface():
    reference = REFERENCE.read_text().split("## Experimental compatibility")[1]
    for symbol in api.__all__:
        assert f"`{symbol}`" in reference
    for kind in (
        "Settings",
        "Template tags",
        "Templates and contexts",
        "Class slots",
        "Static assets",
        "JavaScript API and DOM markers",
        "System-check IDs",
    ):
        assert f"| {kind} |" in reference
    texts = (
        reference,
        (ROOT / "CHANGELOG.md").read_text().split("- **Experimental navigation** (#423):")[1].split("\n- ")[0],
        (ROOT / "docs/migrating-1.0.md")
        .read_text()
        .split("## Experimental navigation adoption")[1]
        .split("## Link access hooks")[0],
    )
    for text in texts:
        normalized = " ".join(text.lower().split())
        for phrase in (
            "minor releases",
            "changelog and migration guidance",
            "patch releases preserve compatibility",
            "separate explicit maintainer decision",
            "1.0.0",
            "opt-in",
        ):
            assert phrase in normalized
        for surface in ("python", "settings", "tags", "templates", "contexts", "class", "javascript", "system-check"):
            assert surface in normalized
        assert "stability" in normalized
        assert "navbar" in normalized
        assert "check_link_access" in normalized


def test_documented_opt_in_keeps_unused_declarations_and_assets_inert(request_with_user, asset_registry):
    calls = []

    def unused(context):
        calls.append("unused")
        raise AssertionError("An unused attached name must not build")

    class Parent:
        def get_context_data(self, **kwargs):
            return kwargs

    class Attached(api.CrudViewNavigationMixin, Parent):
        cv_navigations = {"unused": api.Navigation(items=unused)}

    view = Attached()
    view.request = request_with_user
    context = view.get_context_data(request=request_with_user)
    assert context["cv_navigations"] is view.cv_navigations
    assert calls == []
    assets = Template("{% load crud_views %}{% cv_css %}{% cv_js %}")
    before = assets.render(Context(context))
    assert "crud_views_experimental/navigation" not in before
    result = execute("static-menu", request=request_with_user)["result"]
    assert result.render()
    assert assets.render(Context(context)) == before
    assert calls == []
