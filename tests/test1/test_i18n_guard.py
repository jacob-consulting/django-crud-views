"""Pure catalogue tests run everywhere; real extraction is opt-in via nox -s i18n."""

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
TOOLS = ("xgettext", "msgmerge", "msguniq", "msgattrib", "msgfmt")


def test_guard_cli_is_provided():
    if os.environ.get("CV_I18N_REAL") != "1":
        pytest.skip("Real checkout/gettext checks require CV_I18N_REAL=1; run nox -s i18n")
    assert (REPO / "scripts/check_i18n.py").is_file(), "The six-app catalogue guard CLI must be provided"


@pytest.fixture
def real_guard():
    # Gate before loading scripts or reading files intentionally absent from the sdist.
    if os.environ.get("CV_I18N_REAL") != "1":
        pytest.skip("Real checkout/gettext checks require CV_I18N_REAL=1; run nox -s i18n")
    for tool in TOOLS:
        assert shutil.which(tool), f"GNU gettext tool {tool} missing; install gettext and run nox -s i18n"
    for name in ("taskfile.yaml", "settings_i18n.py", "scripts/check_i18n.py"):
        assert (REPO / name).is_file(), f"Real i18n checks require checkout input: {name}"
    spec = importlib.util.spec_from_file_location("check_i18n", REPO / "scripts/check_i18n.py")
    guard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(guard)
    return guard


@pytest.fixture
def source_tree(real_guard, tmp_path):
    for app in real_guard.APPS:
        shutil.copytree(
            REPO / "src" / app, tmp_path / "src" / app, ignore=shutil.ignore_patterns("__pycache__", "*.pyc")
        )
    shutil.copy2(REPO / "settings_i18n.py", tmp_path / "settings_i18n.py")
    return tmp_path


def _snapshot(root):
    return {
        str(path.relative_to(root)): path.read_bytes()
        for path in root.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc"
    }


def test_real_checkout_passes_without_writes(real_guard):
    before = _snapshot(REPO / "src")
    assert real_guard.check_catalogues(REPO) == []
    assert _snapshot(REPO / "src") == before


@pytest.mark.parametrize("mutation", ["add", "change", "remove"])
def test_source_drift_fails_without_writes(real_guard, source_tree, mutation):
    path = source_tree / "src/crud_views/templates/crud_views/view_list.content.html"
    text = path.read_text()
    marker = '{% translate "Object" %}'
    assert text.count(marker) == 1
    replacement = {
        "add": marker + '{% translate "Untranslated guard sentinel" %}',
        "change": '{% translate "Changed guard sentinel" %}',
        "remove": "Object",
    }[mutation]
    path.write_text(text.replace(marker, replacement))
    before = _snapshot(source_tree)
    errors = real_guard.check_catalogues(source_tree)
    assert errors and any("crud_views" in error and ("sentinel" in error or "Object" in error) for error in errors), (
        errors
    )
    assert _snapshot(source_tree) == before


@pytest.mark.parametrize(
    "missing",
    [
        "src/crud_views_guardian",
        "src/crud_views/locale/de/LC_MESSAGES/django.po",
        "src/crud_views/locale/de/LC_MESSAGES/django.mo",
    ],
)
def test_missing_input_fails(real_guard, source_tree, missing):
    path = source_tree / missing
    shutil.rmtree(path) if path.is_dir() else path.unlink()
    before = _snapshot(source_tree)
    errors = real_guard.check_catalogues(source_tree)
    assert any(missing in error and "missing" in error for error in errors), errors
    assert _snapshot(source_tree) == before


def test_copied_settings_and_all_packages_are_used(real_guard, source_tree, monkeypatch):
    settings = source_tree / "settings_i18n.py"
    settings.write_text(
        settings.read_text()
        + """
import importlib
from pathlib import Path
root = Path(__file__).resolve().parent
for name in INSTALLED_APPS:
    if name.startswith("crud_views"):
        origin = Path(importlib.import_module(name).__file__).resolve()
        assert origin.is_relative_to(root / "src"), (name, origin, root)
"""
    )
    # A hostile host value must be replaced, for every child cwd.
    monkeypatch.setenv("PYTHONPATH", str(REPO / "src"))
    before = _snapshot(source_tree)
    assert real_guard.check_catalogues(source_tree) == []
    assert _snapshot(source_tree) == before


def test_django_error_is_not_success(real_guard, source_tree):
    settings = source_tree / "settings_i18n.py"
    settings.write_text(settings.read_text() + '\nraise RuntimeError("settings failure sentinel")\n')
    before = _snapshot(source_tree)
    errors = real_guard.check_catalogues(source_tree)
    assert any("settings failure sentinel" in error for error in errors), errors
    assert _snapshot(source_tree) == before


def test_cli_exit_status(real_guard, source_tree):
    (source_tree / "src/crud_views/locale/de/LC_MESSAGES/django.mo").unlink()
    result = subprocess.run(
        [sys.executable, str(REPO / "scripts/check_i18n.py"), "--root", str(source_tree)],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 1
    assert "django.mo" in result.stderr and "missing" in result.stderr
