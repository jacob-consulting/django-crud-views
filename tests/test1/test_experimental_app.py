"""Source-mode lifecycle regressions; installed-wheel proof lives in scripts/.

Each lifecycle starts a fresh interpreter, so Django's persistent check registry
cannot hide an accidental dependency on an earlier experimental app setup.
"""

import ast
import gettext
import os
import re
import shutil
import subprocess
import sys
import textwrap
from collections import Counter
from pathlib import Path

import polib
import pytest

from tests.lib.helper.i18n import catalogue_pair_errors

ROOT = Path(__file__).resolve().parents[2]
MESSAGES = {
    "Navigation for %(object)s": "Navigation für %(object)s",
    "Expand %(label)s": "%(label)s aufklappen",
    "Collapse %(label)s": "%(label)s zuklappen",
    "Current item": "Aktueller Eintrag",
    "Current section": "Aktueller Bereich",
}
MESSAGE_SOURCES = {
    "Navigation for %(object)s": {"navigation/_resolver.py"},
    "Expand %(label)s": {"navigation/_render.py", "templates/crud_views_experimental/navigation/navbar.html"},
    "Collapse %(label)s": {"navigation/_render.py"},
    "Current item": {
        "templates/crud_views_experimental/navigation/children.html",
        "templates/crud_views_experimental/navigation/navbar.html",
    },
    "Current section": {
        "templates/crud_views_experimental/navigation/children.html",
        "templates/crud_views_experimental/navigation/navbar.html",
    },
}
SETUP = """
from django.conf import settings
settings.configure(
    SECRET_KEY="source-lifecycle-check",
    INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes", "crud_views"] + experimental_apps,
    TEMPLATES=[{"BACKEND": "django.template.backends.django.DjangoTemplates", "APP_DIRS": True}],
    ROOT_URLCONF=__name__, USE_I18N=True, LANGUAGE_CODE="de",
    CRUD_VIEWS_EXTENDS="crud_views/modal/shell.html", CRUD_VIEWS_NAVIGATION_DIAGNOSTICS="off",
)
urlpatterns = []
import django
django.setup()
"""


def _child(code, marker, *, enabled=None):
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src"), "CV_ACCESS_RECORD_REQUESTS": "0"}
    env.pop("DJANGO_SETTINGS_MODULE", None)
    prefix = f"source_root = {str(ROOT / 'src')!r}\n"
    prefix += "from pathlib import Path\nimport sys\nimport crud_views\n"
    prefix += "assert Path(crud_views.__file__).resolve() == Path(source_root) / 'crud_views/__init__.py'\n"
    if enabled is not None:
        prefix += f"experimental_apps = {['crud_views_experimental'] if enabled else []!r}\n" + SETUP
    result = subprocess.run(
        [sys.executable, "-c", prefix + textwrap.dedent(code)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert marker in result.stdout


def test_core_omitted():
    _child(
        """
        from django.core.checks.registry import registry
        from django.template import Context, Template
        from django.template.response import TemplateResponse
        from django.test import RequestFactory
        from django.utils.translation import override
        from crud_views.lib.button_classes import get_button_classes
        response = TemplateResponse(RequestFactory().get('/'), 'crud_views/modal/shell.html').render()
        assert response.status_code == 200 and b'id="cv-modal"' in response.content
        with override('de'):
            assert Template('{% load i18n %}{% translate "Reset Filter" %}').render(Context()) == 'Filter zurücksetzen'
        assert not any('experimental_navigation' in getattr(check, 'tags', ()) for check in registry.get_checks())
        assert not any(key.startswith('experimental-navigation-') for key in get_button_classes())
        assert not any(name.startswith(('crud_views_experimental', 'crud_views.experimental')) for name in sys.modules)
        print('SOURCE_CORE_OMITTED_OK')
        """,
        "SOURCE_CORE_OMITTED_OK",
        enabled=False,
    )


def test_enabled_discovery():
    _child(
        """
        from django.apps import apps
        from django.core.checks.registry import registry
        from django.test import override_settings
        from crud_views.lib.button_classes import get_button_classes, register_button_classes
        from crud_views_experimental.navigation import Navigation, NavNode
        from crud_views_experimental.navigation._integration import check_navigations
        config = apps.get_app_config('crud_views_experimental')
        config.ready()
        config.ready()
        checks = [check for check in registry.get_checks() if 'experimental_navigation' in getattr(check, 'tags', ())]
        assert checks == [check_navigations]
        assert not hasattr(apps.get_app_config('crud_views'), 'crud_views_button_class_defaults')
        defaults = config.crud_views_button_class_defaults
        assert len(defaults) == 18
        assert {key: get_button_classes()[key] for key in defaults} == defaults
        key = 'experimental-navigation-tree:wrapper'
        register_button_classes({key: 'theme-wrapper'})
        assert get_button_classes()[key] == 'theme-wrapper'
        with override_settings(CRUD_VIEWS_BUTTON_CLASSES={key: 'project-wrapper'}):
            assert get_button_classes()[key] == 'project-wrapper'
        assert get_button_classes()[key] == 'theme-wrapper'
        with override_settings(CRUD_VIEWS_NAVS={'invalid': Navigation(items=[NavNode(id='')])}):
            assert 'experimental_navigation.E001' in {message.id for message in check_navigations()}
        import crud_views_experimental
        expected = Path(source_root) / 'crud_views_experimental/__init__.py'
        assert Path(crud_views_experimental.__file__).resolve() == expected
        print('SOURCE_ENABLED_DISCOVERY_OK')
        """,
        "SOURCE_ENABLED_DISCOVERY_OK",
        enabled=True,
    )


def test_declarations_before_settings():
    _child(
        """
        from django.conf import settings
        from django.utils.functional import lazy
        from crud_views_experimental.navigation import Navigation, NavNode, register_navigation
        def forbidden(*args):
            raise AssertionError('Eager application work')
        node = NavNode(id='later', label=lazy(forbidden, str)(), viewset='later', key='detail',
                       children=forbidden, metadata_hook=forbidden)
        register_navigation('early', Navigation(items=[node], label=lazy(forbidden, str)()))
        assert not settings.configured
        for module in ('_resolver', '_routes', '_identity', '_render', '_diagnostics'):
            assert 'crud_views_experimental.navigation.' + module not in sys.modules
        for module in ('settings', 'ancestors', 'viewset'):
            assert 'crud_views.lib.' + module not in sys.modules
        print('SOURCE_DECLARATIONS_INERT_OK')
        """,
        "SOURCE_DECLARATIONS_INERT_OK",
    )


def test_navigation_catalogue_ownership():
    experimental = ROOT / "src/crud_views_experimental/locale/de/LC_MESSAGES"
    core = ROOT / "src/crud_views/locale/de/LC_MESSAGES"
    assert (experimental / "django.po").is_file(), "Navigation needs an app-owned German catalogue"
    catalog = polib.pofile(str(experimental / "django.po"))
    core_catalog = polib.pofile(str(core / "django.po"))
    for msgid, german in MESSAGES.items():
        entry = catalog.find(msgid)
        assert entry is not None
        assert entry.translated()
        assert not entry.obsolete
        assert entry.msgstr == german
        assert core_catalog.find(msgid) is None
        assert Counter(re.findall(r"%\([^)]+\)[sd]", entry.msgstr)) == Counter(re.findall(r"%\([^)]+\)[sd]", msgid))
        assert MESSAGE_SOURCES[msgid] <= {source for source, _ in entry.occurrences}
        for source, _ in entry.occurrences:
            path = ROOT / "src/crud_views_experimental" / source
            if source.endswith(".html"):
                if "%(label)s" in msgid:
                    needle = re.escape(msgid.replace("%(label)s", "{{ label }}"))
                    marked = rf"{{%\s*blocktranslate\b[^%]*%}}\s*{needle}\s*{{%\s*endblocktranslate\s*%}}"
                else:
                    marked = rf"""{{%\s*translate\s+["']{re.escape(msgid)}["']\s*%}}"""
            else:
                marked = rf"""gettext\(\s*["']{re.escape(msgid)}["']\s*\)"""
            assert re.search(marked, path.read_text()), (source, msgid)
    assert core_catalog.find("Reset Filter").msgstr == "Filter zurücksetzen"
    for directory in (experimental, core):
        errors = catalogue_pair_errors(directory / "django.po", directory / "django.mo")
        assert not errors, errors
    with (experimental / "django.mo").open("rb") as stream:
        compiled = gettext.GNUTranslations(stream)
    assert all(compiled.gettext(msgid) == german for msgid, german in MESSAGES.items())


@pytest.mark.parametrize("change", ["timestamp", "source_lines"])
def test_navigation_catalogue_ownership_accepts_extraction_only_changes(tmp_path, monkeypatch, change):
    for package in ("crud_views", "crud_views_experimental"):
        shutil.copytree(ROOT / "src" / package, tmp_path / "src" / package)
    monkeypatch.setattr(sys.modules[__name__], "ROOT", tmp_path)
    if change == "timestamp":
        for package in ("crud_views", "crud_views_experimental"):
            directory = ROOT / "src" / package / "locale/de/LC_MESSAGES"
            catalog = polib.pofile(str(directory / "django.po"))
            catalog.metadata.pop("POT-Creation-Date", None)
            catalog.save_as_mofile(str(directory / "django.mo"))
    else:
        catalog = polib.pofile(str(ROOT / "src/crud_views_experimental/locale/de/LC_MESSAGES/django.po"))
        for source in {path for entry in catalog for path, _ in entry.occurrences}:
            path = ROOT / "src/crud_views_experimental" / source
            path.write_text("\n\n" + path.read_text())
    test_navigation_catalogue_ownership()


@pytest.mark.parametrize("change", ["unmarked", "missing_source", "stale_binary"])
def test_navigation_catalogue_ownership_rejects_semantic_changes(tmp_path, monkeypatch, change):
    for package in ("crud_views", "crud_views_experimental"):
        shutil.copytree(ROOT / "src" / package, tmp_path / "src" / package)
    monkeypatch.setattr(sys.modules[__name__], "ROOT", tmp_path)
    directory = ROOT / "src/crud_views_experimental/locale/de/LC_MESSAGES"
    catalog = polib.pofile(str(directory / "django.po"))
    if change == "unmarked":
        path = ROOT / "src/crud_views_experimental/navigation/_resolver.py"
        path.write_text(path.read_text().replace('gettext("Navigation for %(object)s")', '"Navigation for %(object)s"'))
    elif change == "missing_source":
        catalog.find("Expand %(label)s").occurrences = [("navigation/_render.py", "33")]
        catalog.save(str(directory / "django.po"))
    else:
        catalog.find("Current item").msgstr = "Veralteter Eintrag"
        catalog.save_as_mofile(str(directory / "django.mo"))
    with pytest.raises(AssertionError):
        test_navigation_catalogue_ownership()


@pytest.mark.parametrize("template", ["tree", "navbar"])
def test_enabled_german_render(template):
    _child(
        f"selected_template = {template!r}\n"
        + textwrap.dedent("""
        from django.test import RequestFactory
        from django.utils.translation import override
        from crud_views_experimental.navigation import Navigation, NavigationContext, NavNode
        request = RequestFactory().get('/child/')
        with override('de'):
            result = Navigation(
                items=[NavNode(id='owner', label='Fragen', url='/owner/',
                               children=[NavNode(id='child', label='Antwort', url='/child/')])],
                template=f'crud_views_experimental/navigation/{selected_template}.html',
            ).resolve(NavigationContext(request=request, root='Fragen'))
            rendered = result.render()
        assert 'Navigation für Fragen' in rendered
        assert 'Aktueller Bereich' in rendered
        assert 'Fragen aufklappen' in rendered
        if selected_template == 'tree':
            assert 'Fragen zuklappen' in rendered
        print('SOURCE_GERMAN_RENDER_OK')
        """),
        "SOURCE_GERMAN_RENDER_OK",
        enabled=True,
    )


def test_translation_workflow_enrolls_experimental_app():
    shipped = {path.parents[3].name for path in (ROOT / "src").glob("*/locale/de/LC_MESSAGES/django.po")}
    assert "crud_views_experimental" in shipped, "The bundled experimental catalogue must ship"
    taskfile = (ROOT / "taskfile.yaml").read_text()
    extraction = set(re.search(r'I18N_PACKAGES: "([^"]+)"', taskfile).group(1).split())
    tree = ast.parse((ROOT / "settings_i18n.py").read_text())
    installed = next(
        set(ast.literal_eval(node.value))
        for node in tree.body
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "INSTALLED_APPS" for target in node.targets)
    )
    documented = set(re.findall(r"\| `(crud_views[^`]*)` \|", (ROOT / "docs/development/i18n.md").read_text()))
    assert shipped == extraction == documented
    assert shipped == {name for name in installed if name.startswith("crud_views")}
