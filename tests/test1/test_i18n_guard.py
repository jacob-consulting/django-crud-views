"""Pure catalogue tests run everywhere; real extraction is opt-in via nox -s i18n."""

import ast
import gettext
import importlib.util
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import polib
import pytest

from tests.lib.helper.i18n import catalogue_pair_errors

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


@pytest.fixture
def catalogue(tmp_path):
    po = polib.POFile()
    po.metadata = {
        "Language": "de",
        "Content-Type": "text/plain; charset=UTF-8",
        "Plural-Forms": "nplurals=2; plural=(n != 1);",
        "POT-Creation-Date": "2026-12-04 10:00+0000",
    }
    po.extend(
        [
            polib.POEntry(msgctxt="verb", msgid="Open", msgstr="Öffnen"),
            polib.POEntry(msgctxt="state", msgid="Open", msgstr="Offen"),
            polib.POEntry(
                msgctxt="rows",
                msgid="%(count)s row",
                msgid_plural="%(count)s rows",
                msgstr_plural={0: "%(count)s Zeile", 1: "%(count)s Zeilen"},
                flags=["python-format"],
            ),
        ]
    )
    po_path, mo_path = tmp_path / "django.po", tmp_path / "django.mo"
    po.save(str(po_path))
    po.save_as_mofile(str(mo_path))
    return po, po_path, mo_path


def test_contextual_singulars_and_plural_runtime(catalogue):
    po, po_path, mo_path = catalogue
    assert catalogue_pair_errors(po_path, mo_path) == []
    with mo_path.open("rb") as stream:
        runtime = gettext.GNUTranslations(stream)
    assert runtime.pgettext("verb", "Open") == "Öffnen"
    assert runtime.pgettext("state", "Open") == "Offen"
    for count in (0, 1, 2, 21):
        assert runtime.npgettext("rows", po[2].msgid, po[2].msgid_plural, count) == po[2].msgstr_plural[int(count != 1)]


@pytest.mark.parametrize(
    "mutation,diagnostic",
    [
        ("untranslated", "untranslated message"),
        ("fuzzy", "active fuzzy translation"),
        ("missing-slot", "exactly slots 0 and 1"),
        ("empty-slot", "untranslated plural form"),
        ("context", "missing compiled message"),
        ("plural-id", "compiled message differs"),
        ("translation", "compiled message differs"),
        ("plural-translation", "compiled message differs"),
        ("duplicate", "duplicate message identity"),
        ("corrupt-mo", "cannot read catalogue"),
        ("missing-mo", "catalogue file is missing"),
        ("Language", "metadata 'Language' differs"),
        ("Content-Type", "metadata 'Content-Type' differs"),
        ("Plural-Forms", "metadata 'Plural-Forms' differs"),
        ("PO-Revision-Date", "metadata 'PO-Revision-Date' differs"),
    ],
)
def test_independent_bad_catalogue_mutations(catalogue, mutation, diagnostic):
    po, po_path, mo_path = catalogue
    if mutation == "untranslated":
        po[0].msgstr = ""
    elif mutation == "fuzzy":
        po[0].flags = ["fuzzy"]
    elif mutation == "missing-slot":
        del po[2].msgstr_plural[1]
    elif mutation == "empty-slot":
        po[2].msgstr_plural[1] = ""
    elif mutation == "context":
        po[0].msgctxt = "different"
    elif mutation == "plural-id":
        po[2].msgid_plural = "%(count)s lines"
    elif mutation == "translation":
        po[0].msgstr = "Aufmachen"
    elif mutation == "plural-translation":
        po[2].msgstr_plural[1] = "%(count)s Reihen"
    elif mutation == "duplicate":
        po.append(polib.POEntry(msgctxt="verb", msgid="Open", msgstr="Öffnen"))
    elif mutation == "corrupt-mo":
        mo_path.write_bytes(b"corrupt compiled catalogue")
    elif mutation == "missing-mo":
        mo_path.unlink()
    else:
        po.metadata[mutation] = {
            "Language": "fr",
            "Content-Type": "text/plain; charset=ISO-8859-1",
            "Plural-Forms": "nplurals=2; plural=(n > 1);",
            "PO-Revision-Date": "2026-12-05 10:00+0000",
        }[mutation]
    po.save(str(po_path))
    errors = catalogue_pair_errors(po_path, mo_path)
    assert any(diagnostic in error for error in errors), errors


def test_comparison_ignores_only_extraction_noise(catalogue):
    po, po_path, mo_path = catalogue
    po.metadata["POT-Creation-Date"] = "2027-01-01 10:00+0000"
    po[0].occurrences = [("moved.py", "999")]
    po[0].comment = "Translator comment"
    po.reverse()
    po.append(polib.POEntry(msgid="Old history", msgstr="Alte Geschichte", obsolete=True))
    po.save(str(po_path))
    assert catalogue_pair_errors(po_path, mo_path) == []


def test_gnu_and_polib_compile_equivalent_semantics(real_guard, catalogue):
    _po, po_path, mo_path = catalogue
    result = subprocess.run(
        ["msgfmt", "--check-format", "-o", str(mo_path), str(po_path)], capture_output=True, text=True, timeout=30
    )
    assert result.returncode == 0, result.stderr
    assert catalogue_pair_errors(po_path, mo_path) == []
    assert real_guard._runtime_errors(po_path, mo_path) == []


def test_real_source_line_and_timestamp_changes_pass(real_guard, source_tree):
    path = source_tree / "src/crud_views/templates/crud_views/view_list.content.html"
    path.write_text("\n\n" + path.read_text())
    po_path = source_tree / "src/crud_views/locale/de/LC_MESSAGES/django.po"
    po = polib.pofile(str(po_path))
    po.metadata["POT-Creation-Date"] = "2027-01-01 10:00+0000"
    po.save(str(po_path))
    before = _snapshot(source_tree)
    assert real_guard.check_catalogues(source_tree) == []
    assert _snapshot(source_tree) == before


def test_changed_format_flags_fail(real_guard, source_tree):
    po_path = source_tree / "src/crud_views/locale/de/LC_MESSAGES/django.po"
    po = polib.pofile(str(po_path))
    po.find("Object").flags = ["python-format"]
    po.save(str(po_path))
    errors = real_guard.check_catalogues(source_tree)
    assert any("Object" in error and "translation flags" in error for error in errors), errors


def test_forced_compile_rejects_bad_placeholder_despite_newer_mo(real_guard, source_tree):
    po_path = source_tree / "src/crud_views_object_detail/locale/de/LC_MESSAGES/django.po"
    po = polib.pofile(str(po_path))
    po.find("%(count)s property").msgstr_plural[1] = "%(wrong)s Eigenschaften"
    po.save(str(po_path))
    mo_path = po_path.with_suffix(".mo")
    po.save_as_mofile(str(mo_path))
    os.utime(mo_path, (4102444800, 4102444800))
    before = _snapshot(source_tree)
    errors = real_guard.check_catalogues(source_tree)
    assert any("compilemessages" in error and "format" in error for error in errors), errors
    assert _snapshot(source_tree) == before


def test_real_extraction_error_fails(real_guard, source_tree):
    path = source_tree / "src/crud_views/templates/broken.html"
    path.write_text("{% load i18n %}{% blocktranslate %}{% if invalid %}broken{% endif %}{% endblocktranslate %}")
    before = _snapshot(source_tree)
    errors = real_guard.check_catalogues(source_tree)
    assert any("makemessages" in error and "broken.html" in error for error in errors), errors
    assert _snapshot(source_tree) == before


def test_missing_gettext_diagnostic(real_guard, monkeypatch):
    monkeypatch.setattr(real_guard.shutil, "which", lambda _tool: None)
    errors = real_guard.check_catalogues(REPO)
    for tool in TOOLS:
        assert any(tool in error and "install gettext" in error for error in errors), errors


@pytest.mark.parametrize("failure", ["timeout", "oserror"])
def test_child_failures_are_reported(real_guard, source_tree, monkeypatch, failure):
    def fail(arguments, **kwargs):
        if failure == "timeout":
            raise subprocess.TimeoutExpired(arguments, kwargs["timeout"])
        raise OSError("child launch sentinel")

    monkeypatch.setattr(real_guard.subprocess, "run", fail)
    before = _snapshot(source_tree)
    errors = real_guard.check_catalogues(source_tree)
    assert any(("timed out" if failure == "timeout" else "child launch sentinel") in error for error in errors), errors
    assert _snapshot(source_tree) == before


def _assert_inventories_equal(inventories):
    for inventory in inventories:
        assert len(inventory) == len(set(inventory)) == 6, inventory
        assert set(inventory) == set(inventories[0]), inventories


def test_six_app_inventories_agree(real_guard):
    from tests.test1.test_i18n import SHIPPED

    taskfile = (REPO / "taskfile.yaml").read_text()
    (packages,) = re.findall(r'^  I18N_PACKAGES: "([^"]+)"$', taskfile, re.MULTILINE)
    spec = importlib.util.spec_from_file_location("guard_inventory_settings", REPO / "settings_i18n.py")
    settings = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(settings)
    inventories = [
        real_guard.APPS,
        packages.split(),
        [name for name in settings.INSTALLED_APPS if name.startswith("crud_views")],
        list(SHIPPED),
    ]
    _assert_inventories_equal(inventories)
    for changed in (
        packages.split()[:-1],
        [*packages.split()[:-1], "crud_views_missing"],
        [*packages.split()[:-1], packages.split()[0]],
    ):
        with pytest.raises(AssertionError):
            _assert_inventories_equal([real_guard.APPS, changed, *inventories[2:]])


@pytest.mark.parametrize(
    "counts,success",
    [
        ({"tests": "1", "skipped": "0", "errors": "0", "failures": "0"}, True),
        ({"tests": "0"}, False),
        ({"tests": "1", "skipped": "1"}, False),
        ({"tests": "1", "errors": "1"}, False),
        ({"tests": "1", "failures": "1"}, False),
    ],
)
def test_nox_report_requires_executed_unskipped_tests(real_guard, tmp_path, counts, success):
    # Execute the actual Nox child program without requiring nox in the test venv.
    import xml.etree.ElementTree as ET

    tree = ast.parse((REPO / "noxfile.py").read_text())
    checks = [
        ast.literal_eval(node.value)
        for node in tree.body
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "_I18N_REPORT_CHECK" for target in node.targets)
    ]
    assert len(checks) == 1, "Nox must reject empty/skipped real-tool reports"
    report = tmp_path / "report.xml"
    ET.ElementTree(ET.Element("testsuite", counts)).write(report)
    result = subprocess.run([sys.executable, "-c", checks[0], str(report)], capture_output=True, text=True, timeout=30)
    assert (result.returncode == 0) == success, result.stdout + result.stderr


@pytest.mark.parametrize("mode", ["disabled", "missing-tools", "missing-input"])
def test_real_tool_opt_in_boundary_without_checkout(real_guard, tmp_path, mode):
    # Simulate shipped tests: no scripts/settings/taskfile and, separately, no
    # gettext on PATH. The parent gate ensures this child never runs ordinarily.
    for relative in (
        "tests/__init__.py",
        "tests/lib/__init__.py",
        "tests/lib/helper/__init__.py",
        "tests/lib/helper/i18n.py",
        "tests/test1/__init__.py",
        "tests/test1/test_i18n_guard.py",
    ):
        destination = tmp_path / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO / relative, destination)
    env = {**os.environ, "PYTHONPATH": "", "CV_I18N_REAL": "0" if mode == "disabled" else "1"}
    if mode != "missing-input":
        env["PATH"] = ""
    selection = [] if mode == "disabled" else ["-k", "test_real_checkout_passes_without_writes"]
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/test1/test_i18n_guard.py", "-q", *selection],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    output = result.stdout + result.stderr
    if mode == "disabled":
        assert result.returncode == 0 and "17 passed" in output and "skipped" in output, output
    else:
        assert result.returncode != 0, output
        assert ("GNU gettext tool" if mode == "missing-tools" else "checkout input: taskfile.yaml") in output, output
