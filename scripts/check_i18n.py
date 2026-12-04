"""Check six German catalogues using Django/gettext, writing only to a temporary copy.

Run with the project's test dependencies and GNU gettext: nox -s i18n.
This detects marked-message drift; focused render tests cover repaired UI labels.
"""

import argparse
import gettext
import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import polib

ROOT = Path(__file__).resolve().parents[1]
APPS = (
    "crud_views",
    "crud_views_experimental",
    "crud_views_workflow",
    "crud_views_polymorphic",
    "crud_views_guardian",
    "crud_views_object_detail",
)
GETTEXT_TOOLS = ("xgettext", "msgmerge", "msguniq", "msgattrib", "msgfmt")
CATALOGUE = Path("locale/de/LC_MESSAGES/django.po")

# The mutation --root never supplies executable comparison code. The same helper
# ships in the sdist for pure tests; this script remains checkout tooling.
_spec = importlib.util.spec_from_file_location("i18n_comparator", ROOT / "tests/lib/helper/i18n.py")
_helper = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_helper)
catalogue_pair_errors = _helper.catalogue_pair_errors

_ORIGINS = """
import importlib
import sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
settings = Path(importlib.import_module("settings_i18n").__file__).resolve()
assert settings == root / "settings_i18n.py", ("settings_i18n", settings, root)
for name in sys.argv[2:]:
    origin = Path(importlib.import_module(name).__file__).resolve()
    assert origin.is_relative_to(root / "src"), (name, origin, root / "src")
"""


def _run(arguments, cwd, env):
    """Return a diagnostic on failure; never let a failed child become success."""
    try:
        result = subprocess.run(arguments, cwd=cwd, env=env, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as error:
        return f"{cwd}: {' '.join(arguments)}: {error}"
    if result.returncode:
        return f"{cwd}: {' '.join(arguments)} exited {result.returncode}\n{result.stdout}{result.stderr}"
    return None


def _runtime_errors(po_path, mo_path):
    """Check GNU runtime loading and German plural selection independently."""
    try:
        with mo_path.open("rb") as stream:
            runtime = gettext.GNUTranslations(stream)
        for entry in polib.pofile(str(po_path)):
            if entry.obsolete:
                continue
            if entry.msgid_plural:
                for count, slot in ((1, 0), (2, 1)):
                    actual = (
                        runtime.npgettext(entry.msgctxt, entry.msgid, entry.msgid_plural, count)
                        if entry.msgctxt is not None
                        else runtime.ngettext(entry.msgid, entry.msgid_plural, count)
                    )
                    if actual != entry.msgstr_plural[slot]:
                        return [f"{mo_path}: {entry.msgid!r}: incorrect German runtime plural slot {slot}"]
            else:
                actual = (
                    runtime.pgettext(entry.msgctxt, entry.msgid)
                    if entry.msgctxt is not None
                    else runtime.gettext(entry.msgid)
                )
                if actual != entry.msgstr:
                    return [f"{mo_path}: {entry.msgid!r}: incorrect runtime translation"]
    except (OSError, ValueError, UnicodeError, KeyError) as error:
        return [f"{mo_path}: cannot load GNU translations: {error}"]
    return []


def check_catalogues(root: Path) -> list[str]:
    """Require every pair, regenerate in isolation and return semantic errors."""
    root = root.resolve()
    errors = []
    for tool in GETTEXT_TOOLS:
        if not shutil.which(tool):
            errors.append(f"Missing GNU gettext tool {tool}; install gettext, then run nox -s i18n")
    if not (root / "settings_i18n.py").is_file():
        errors.append(f"{root / 'settings_i18n.py'}: missing settings")
    for app in APPS:
        directory = root / "src" / app
        if not directory.is_dir():
            errors.append(f"{directory}: missing app directory")
        errors.extend(catalogue_pair_errors(directory / CATALOGUE, (directory / CATALOGUE).with_suffix(".mo")))
    if errors:
        return errors

    # Snapshot before extraction. PO flags have no MO representation; compare
    # those separately, and delegate all message/metadata comparisons below.
    flags = {
        app: {
            (e.msgctxt, e.msgid): set(e.flags)
            for e in polib.pofile(str(root / "src" / app / CATALOGUE))
            if not e.obsolete
        }
        for app in APPS
    }
    for app in APPS:
        po = root / "src" / app / CATALOGUE
        errors.extend(_runtime_errors(po, po.with_suffix(".mo")))
    if errors:
        return errors

    with TemporaryDirectory(prefix="crud-views-i18n-") as temporary:
        copied = Path(temporary)
        try:
            for app in APPS:
                shutil.copytree(
                    root / "src" / app,
                    copied / "src" / app,
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo"),
                )
            shutil.copy2(root / "settings_i18n.py", copied / "settings_i18n.py")
        except OSError as error:
            return [f"{root}: cannot copy i18n inputs: {error}"]
        env = {**os.environ, "PYTHONPATH": os.pathsep.join((str(copied / "src"), str(copied)))}
        env["PYTHONDONTWRITEBYTECODE"] = "1"

        # Match taskfile.yaml's command arguments and working directories. Both
        # source and settings must resolve inside this copy for every command.
        for cwd in [*(copied / "src" / app for app in APPS), copied / "src"]:
            error = _run([sys.executable, "-c", _ORIGINS, str(copied), *APPS], cwd, env)
            if error:
                return [error]
        for app in APPS:
            error = _run(
                [sys.executable, "-m", "django", "makemessages", "-l", "de", "--settings=settings_i18n"],
                copied / "src" / app,
                env,
            )
            if error:
                return [error]
        for app in APPS:
            (copied / "src" / app / CATALOGUE).with_suffix(".mo").unlink()
        error = _run(
            [sys.executable, "-m", "django", "compilemessages", "--settings=settings_i18n"], copied / "src", env
        )
        if error:
            return [error]
        for app in APPS:
            committed = root / "src" / app / CATALOGUE
            regenerated = copied / "src" / app / CATALOGUE
            compiled = regenerated.with_suffix(".mo")
            errors.extend(catalogue_pair_errors(regenerated, compiled))
            errors.extend(catalogue_pair_errors(committed, compiled))
            errors.extend(catalogue_pair_errors(regenerated, committed.with_suffix(".mo")))
            errors.extend(_runtime_errors(regenerated, compiled))
            for entry in polib.pofile(str(regenerated)):
                identity = (entry.msgctxt, entry.msgid)
                if not entry.obsolete and identity in flags[app] and set(entry.flags) != flags[app][identity]:
                    errors.append(f"{committed}: {identity!r}: extraction changed translation flags")
    return sorted(errors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Source tree to check (default: this checkout)")
    errors = check_catalogues(parser.parse_args().root)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("i18n: all six German catalogue pairs are complete and fresh; original files unchanged")
    return 0


if __name__ == "__main__":
    sys.exit(main())
