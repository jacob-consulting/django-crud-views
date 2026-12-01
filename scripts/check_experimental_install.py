"""Build and probe this distribution in fresh, non-editable Django processes.

Run with a populated test environment: python scripts/check_experimental_install.py.
Only our newly built wheel is installed; dependencies come from that interpreter.
All build/install output lives in one temporary directory, removed on every exit.
"""

import json
import os
import subprocess
import sys
import sysconfig
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Executed with -I -S, outside the checkout: no editable .pth file is processed.
PROBE = r"""
import importlib
import json
import sys
from pathlib import Path

installation, dependencies, checkout, enabled = json.loads(sys.argv[1])
installation, checkout = Path(installation), Path(checkout)
sys.path[:0] = [str(installation), *dependencies]

def installed(path):
    assert path is not None, "Missing installed origin"
    path = Path(path).resolve()
    assert path.is_relative_to(installation), f"Outside fresh installation: {path}"
    return path

def module_origin(name):
    return installed(importlib.import_module(name).__file__)

def no_source_loaders():
    assert all(not Path(path).resolve().is_relative_to(checkout / "src") for path in sys.path if path)
    assert not any("editable" in str(finder).lower() for finder in sys.meta_path)
    assert not any("editable" in name.lower() for name in sys.modules)
    for name, module in tuple(sys.modules.items()):
        if name == "crud_views" or name.startswith(("crud_views.", "crud_views_")):
            installed(module.__file__)

from django.conf import settings
settings.configure(
    SECRET_KEY="isolated-package-check",
    INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes", "django.contrib.staticfiles", "crud_views"]
        + (["crud_views_experimental"] if enabled else []),
    TEMPLATES=[{"BACKEND": "django.template.backends.django.DjangoTemplates", "APP_DIRS": True}],
    DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
    STATIC_URL="/static/", ROOT_URLCONF=__name__, USE_I18N=True,
    CRUD_VIEWS_EXTENDS="crud_views/modal/shell.html", CRUD_VIEWS_NAVIGATION_DIAGNOSTICS="off",
)
urlpatterns = []
import django
django.setup()

from django.apps import apps
from django.contrib.staticfiles import finders
from django.core.checks.registry import registry
from django.template import Context, Template, TemplateDoesNotExist
from django.template.loader import get_template
from django.template.response import TemplateResponse
from django.test import RequestFactory, override_settings
from crud_views.lib.button_classes import get_button_classes

module_origin("crud_views")
module_origin("crud_views.apps")
installed(get_template("crud_views/modal/shell.html").origin.name)
response = TemplateResponse(RequestFactory().get("/"), "crud_views/modal/shell.html").render()
assert response.status_code == 200 and b'id="cv-modal"' in response.content
assert (installation / "crud_views_experimental/apps.py").is_file()
checks = [check for check in registry.get_checks() if "experimental_navigation" in getattr(check, "tags", ())]
defaults = {key for key in get_button_classes() if key.startswith("experimental-navigation-")}

if not enabled:
    assert not checks, checks
    assert not defaults, defaults
    assert not any(name.startswith("crud_views_experimental") for name in sys.modules)
    assert not any(name.startswith("crud_views.experimental") for name in sys.modules)
    no_source_loaders()
    print("CORE_OMITTED_OK")
else:
    from crud_views_experimental.navigation import Navigation, NavigationContext, NavNode
    from crud_views_experimental.navigation._integration import check_navigations
    assert apps.get_app_config("crud_views_experimental").name == "crud_views_experimental"
    assert checks == [check_navigations], checks
    assert len(defaults) == 18, defaults
    for name in ("", ".apps", ".navigation", ".templatetags.crud_views_experimental_navigation"):
        module_origin("crud_views_experimental" + name)
    for name in ("children", "navbar", "node_content", "tree"):
        installed(get_template(f"crud_views_experimental/navigation/{name}.html").origin.name)
    for name in ("navigation.css", "tree.js"):
        installed(finders.find(f"crud_views_experimental/navigation/{name}"))
    with override_settings(CRUD_VIEWS_NAVS={"invalid": Navigation(items=[NavNode(id="")])}):
        assert "experimental_navigation.E001" in {message.id for message in check_navigations()}
    request = RequestFactory().get("/destination/")
    result = Navigation(items=[NavNode(id="destination", label="Installed destination", url="/destination/")]).resolve(
        NavigationContext(request=request), name="installed"
    )
    rendered = Template("{% load crud_views_experimental_navigation %}{% render_navigation result %}").render(
        Context({"request": request, "result": result})
    )
    assert 'href="/destination/"' in rendered and "Installed destination" in rendered
    assert result.to_data()[0]["url"] == "/destination/"
    assert result.to_data()[0]["current_page"] is True
    for name in ("crud_views.experimental", "crud_views.experimental.navigation",
                 "crud_views.templatetags.crud_views_experimental_navigation"):
        try:
            importlib.import_module(name)
        except ModuleNotFoundError as error:
            assert error.name in (name, "crud_views.experimental"), error
        else:
            raise AssertionError(f"Old import still exists: {name}")
    for name in ("children", "navbar", "node_content", "tree"):
        try:
            get_template(f"crud_views/experimental/navigation/{name}.html")
        except TemplateDoesNotExist:
            pass
        else:
            raise AssertionError(f"Old template still exists: {name}")
    for name in ("navigation.css", "tree.js"):
        assert finders.find(f"crud_views/experimental/navigation/{name}") is None
    no_source_loaders()
    print("EXPERIMENTAL_ENABLED_OK")
"""


class InstalledAppAcceptance(unittest.TestCase):
    def test_installed_app(self):
        dependencies = sorted({sysconfig.get_path("purelib"), sysconfig.get_path("platlib")})
        env = dict(os.environ)
        env.pop("PYTHONPATH", None)
        env.pop("DJANGO_SETTINGS_MODULE", None)
        env["CV_ACCESS_RECORD_REQUESTS"] = "0"

        def run(command, cwd):
            completed = subprocess.run(command, cwd=cwd, env=env, capture_output=True, text=True, timeout=180)
            self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
            return completed.stdout

        with tempfile.TemporaryDirectory(prefix="crud-views-installed-") as temporary:
            directory = Path(temporary)
            archives = directory / "dist"
            run(["uv", "build", "--offline", "--out-dir", str(archives)], ROOT)
            wheels, sdists = list(archives.glob("*.whl")), list(archives.glob("*.tar.gz"))
            self.assertEqual(len(wheels), 1, wheels)
            self.assertEqual(len(sdists), 1, sdists)
            with zipfile.ZipFile(wheels[0]) as wheel:
                self.assertTrue(
                    "crud_views_experimental/apps.py" in wheel.namelist(), "Experimental app absent from wheel"
                )
            for inspector in ("check_dist.py", "check_navigation_dist.py"):
                print(run([sys.executable, str(ROOT / "scripts" / inspector), str(archives)], directory), end="")
            installation = directory / "site-packages"
            run(
                [
                    "uv",
                    "pip",
                    "install",
                    "--python",
                    sys.executable,
                    "--no-deps",
                    "--no-index",
                    "--target",
                    str(installation),
                    str(wheels[0]),
                ],
                directory,
            )
            for enabled, marker in ((False, "CORE_OMITTED_OK"), (True, "EXPERIMENTAL_ENABLED_OK")):
                payload = json.dumps([str(installation), dependencies, str(ROOT), enabled])
                output = run([sys.executable, "-I", "-S", "-c", PROBE, payload], directory)
                self.assertIn(marker, output)
                print(output, end="")


def main():
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(InstalledAppAcceptance)
    return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
