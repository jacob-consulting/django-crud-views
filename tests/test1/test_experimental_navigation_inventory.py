"""Bounded discovery of the experiment, compared with explicit stability rows.

This guards the shipped experiment, not every public API in the repository.
Source inspection keeps the guard usable without importing the demo or archives.
"""

import ast
import importlib.util
import io
import re
import shutil
import tarfile
import zipfile
from collections import defaultdict
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
DOCUMENT = "docs/development/stability.md"
PACKAGE = "src/crud_views_experimental"
TEMPLATES = f"{PACKAGE}/templates/crud_views_experimental"
STATIC = f"{PACKAGE}/static/crud_views_experimental"
TAGS = f"{PACKAGE}/templatetags/crud_views_experimental_navigation.py"
DEMO = "examples/bootstrap5/navigation_demo"
START = "<!-- navigation-inventory:start -->"
END = "<!-- navigation-inventory:end -->"


def _strings(tree):
    return {node.value for node in ast.walk(tree) if isinstance(node, ast.Constant) and isinstance(node.value, str)}


def _dictionary_keys(tree):
    return {
        key.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Dict)
        for key in node.keys
        if isinstance(key, ast.Constant) and isinstance(key.value, str)
    }


def discover(root=ROOT):
    """Finite entry points; unknown files, members and literal contracts are not exempt."""
    found = defaultdict(set)
    for kind, directory, suffixes in (
        ("module", PACKAGE, {".py"}),
        ("template", TEMPLATES, {".html"}),
        ("asset", STATIC, {".js", ".css"}),
        ("catalogue", f"{PACKAGE}/locale", {".po", ".mo"}),
        ("example-file", DEMO, {".py", ".html", ".js", ".css"}),
    ):
        found[kind] = {str(path.relative_to(root)) for path in (root / directory).rglob("*") if path.suffix in suffixes}
    # This one module has its own explicit tag-library row; classify the file once.
    found["module"].discard(TAGS)
    trees = {path: ast.parse((root / path).read_text()) for path in found["module"] | {TAGS}}
    public = trees[f"{PACKAGE}/navigation/__init__.py"]
    exports = next(
        node.value for node in public.body if isinstance(node, ast.Assign) and node.targets[0].id == "__all__"
    )
    found["export"] = set(ast.literal_eval(exports))
    for path, tree in trees.items():
        for node in tree.body:
            if isinstance(node, ast.ClassDef) and node.name in found["export"]:
                for member in node.body:
                    if isinstance(member, ast.AnnAssign):
                        found["field"].add(f"{node.name}.{member.target.id}")
                    elif isinstance(member, ast.FunctionDef):
                        if member.name == "__init__":
                            args = member.args.kwonlyargs
                            if member.args.kwarg:
                                args = [*args, member.args.kwarg]
                            found["field"].update(f"{node.name}.{arg.arg}" for arg in args)
                        elif not member.name.startswith("_"):
                            found["method"].add(f"{node.name}.{member.name}")
                            found["parameter"].update(
                                f"{node.name}.{member.name}.{arg.arg}"
                                for arg in member.args.args + member.args.kwonlyargs
                                if arg.arg not in {"self", "cls"}
                            )
            if (
                isinstance(node, ast.FunctionDef)
                and node.name in found["export"]
                and path in {f"{PACKAGE}/navigation/__init__.py", f"{PACKAGE}/navigation/_integration.py"}
            ):
                found["parameter"].update(f"{node.name}.{arg.arg}" for arg in node.args.args + node.args.kwonlyargs)
        found["setting"].update(value for value in _strings(tree) if re.fullmatch(r"CRUD_VIEWS_[A-Z_]+", value))
        found["check"].update(
            f"experimental_navigation.{value}" for value in _strings(tree) if re.fullmatch(r"E\d{3}", value)
        )
    for node in trees[TAGS].body:
        if isinstance(node, ast.FunctionDef) and any(
            isinstance(decorator, ast.Call) and getattr(decorator.func, "attr", None) == "simple_tag"
            for decorator in node.decorator_list
        ):
            found["tag"].add(node.name)
            found["tag-parameter"].update(f"{node.name}.{arg.arg}" for arg in node.args.args if arg.arg != "context")
    found["tag-library"] = {TAGS}
    render = trees[f"{PACKAGE}/navigation/_render.py"]
    found["display-field"] = _dictionary_keys(render)
    found["context"] = {
        keyword.arg
        for node in ast.walk(render)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "update"
        for keyword in node.keywords
    }
    integration = trees[f"{PACKAGE}/navigation/_integration.py"]
    found["context"].update(
        node.slice.value
        for tree in (render, integration)
        for node in ast.walk(tree)
        if isinstance(node, ast.Subscript)
        and isinstance(node.ctx, ast.Store)
        and isinstance(node.value, ast.Name)
        and node.value.id in {"context", "data"}
        and isinstance(node.slice, ast.Constant)
    )
    found["context"].add("node")
    for path in found["template"]:
        for include in re.findall(r"{% include .*? with (.*?) %}", (root / path).read_text()):
            found["context"].update(re.findall(r"(\w+)=", include))
    diagnostics = trees[f"{PACKAGE}/navigation/_diagnostics.py"]
    found["diagnostic-field"] = _dictionary_keys(diagnostics)
    apps = trees[f"{PACKAGE}/apps.py"]
    found["class-key"] = {key for key in _dictionary_keys(apps) if key.startswith("experimental-")}
    markup = "\n".join((root / path).read_text() for path in found["template"] | found["asset"])
    found["dom"] = set(re.findall(r"data-cv-experimental-[a-z]+(?:-[a-z]+)*", markup))
    # Strip prose comments so an API name mentioned only in commentary cannot pass.
    javascript = re.sub(r"//[^\n]*", "", (root / f"{STATIC}/navigation/tree.js").read_text())
    found["javascript"] = set(re.findall(r"\bcv\.experimentalNavigation\.[A-Za-z]+", javascript))
    declaration = javascript.split("cv.experimentalNavigation = {", 1)[1].split("\n    };", 1)[0]
    found["javascript"].update(
        f"cv.experimentalNavigation.{name}"
        for name in re.findall(r"^        (\w+)\([^\n]*\) \{", declaration, re.MULTILINE)
    )
    return dict(found)


def documented(text):
    assert START in text, "explicit experimental inventory is missing"
    assert END in text, "explicit experimental inventory is missing"
    rows = defaultdict(set)
    for line in text.split(START, 1)[1].split(END, 1)[0].splitlines():
        if not line.startswith("| ") or "`" not in line:
            continue
        _, kind, names, policy, _ = line.split("|")
        assert policy.strip() in {"Experimental", "Example only"}, line
        values = set(re.findall(r"`([^`]+)`", names))
        assert not rows[kind.strip()] & values, f"duplicate inventory row: {line}"
        rows[kind.strip()].update(values)
    return dict(rows)


def test_actual_experimental_surface_has_exact_inventory():
    assert documented((ROOT / DOCUMENT).read_text()) == discover()


def test_inventory_has_explicit_lifecycle_and_release_policy():
    text = (ROOT / DOCUMENT).read_text()
    for clause in (
        "navigation-import-lifecycle",
        "before Django settings",
        "direct and dotted",
        "after setup",
        "after URL registration",
        "../experimental/navigation.md",
        "minor release",
        "patch release",
        "Example-only surfaces",
        "explicit promotion",
        "cv.adapters.collapse",
        "page_count",
        "INSTALLED_APPS",
        "CrudViewsExperimentalConfig.ready()",
        "crud_views_experimental.navigation",
        "crud_views_experimental/locale/de/LC_MESSAGES",
        "Preview",
        "Help",
    ):
        assert clause in text, f"missing experimental policy: {clause}"


@pytest.mark.parametrize(
    "kind", ["export", "field", "template", "class-key", "dom", "asset", "context", "setting", "catalogue"]
)
def test_inventory_rejects_missing_or_stale_rows(kind):
    text = (ROOT / DOCUMENT).read_text()
    actual = discover()
    name = sorted(actual[kind])[0]
    assert documented(text.replace(f"| {kind} | `{name}` | Experimental |\n", "", 1)) != actual
    assert documented(text.replace(END, f"| {kind} | `not-a-real-surface` | Experimental |\n{END}")) != actual


@pytest.mark.parametrize(
    "mutation", ["module", "template", "asset", "catalogue", "example-file", "class-key", "field", "setting", "dom"]
)
def test_inventory_detects_unclassified_real_additions(tmp_path, mutation):
    baseline = discover()
    paths = set().union(*(baseline[kind] for kind in ("module", "template", "asset", "catalogue", "example-file")))
    paths.add(TAGS)
    for name in paths:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    if mutation in {"module", "template", "asset", "catalogue", "example-file"}:
        directory, suffix = {
            "module": (PACKAGE, ".py"),
            "template": (TEMPLATES, ".html"),
            "asset": (STATIC, ".css"),
            "catalogue": (f"{PACKAGE}/locale", ".po"),
            "example-file": (DEMO, ".html"),
        }[mutation]
        (tmp_path / directory / f"unclassified{suffix}").write_text("")
    else:
        name, old, new = {
            "class-key": (
                f"{PACKAGE}/apps.py",
                '"experimental-navigation-top:wrapper":',
                '"experimental-new:slot": "", "experimental-navigation-top:wrapper":',
            ),
            "field": (f"{PACKAGE}/navigation/__init__.py", "    request: Any", "    surprise: Any\n    request: Any"),
            "setting": (
                f"{PACKAGE}/navigation/__init__.py",
                "from typing import Any",
                'from typing import Any\nUNCLASSIFIED = "CRUD_VIEWS_SURPRISE"',
            ),
            "dom": (f"{TEMPLATES}/navigation/tree.html", "<nav ", '<nav data-cv-experimental-surprise="" '),
        }[mutation]
        path = tmp_path / name
        original = path.read_text()
        assert old in original
        path.write_text(original.replace(old, new, 1))
    assert discover(tmp_path) != baseline


def test_inventory_boundary_is_finite_and_retains_known_contracts():
    found = discover()
    assert len(found["export"]) == 9
    assert len(found["class-key"]) == 18
    assert len(found["template"]) == 4
    assert found["javascript"] == {"cv.experimentalNavigation.init"}
    assert found["setting"] == {"CRUD_VIEWS_NAVS", "CRUD_VIEWS_NAVIGATION_DIAGNOSTICS"}
    assert found["check"] == {f"experimental_navigation.E00{number}" for number in range(1, 6)}
    assert found["dom"] == {
        "data-cv-experimental-navigation",
        "data-cv-experimental-node",
        "data-cv-experimental-toggle",
        "data-cv-experimental-panel",
        "data-cv-experimental-initial-open",
    }


def test_package_session_requires_both_archive_guards():
    tree = ast.parse((ROOT / "noxfile.py").read_text())
    package = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "package")
    calls = [
        [ast.literal_eval(arg) if isinstance(arg, ast.Constant) else ast.unparse(arg) for arg in node.args]
        for node in ast.walk(package)
        if isinstance(node, ast.Call) and getattr(node.func, "attr", None) == "run"
    ]
    assert calls[0][:3] == ["python", "-m", "build"]
    assert [call[:2] for call in calls[1:]] == [
        ["python", "scripts/check_dist.py"],
        ["python", "scripts/check_navigation_dist.py"],
    ], "package must run the required-member check after its existing allowlist check"
    assert calls[0][4] == calls[1][2] == calls[2][2]


def _archive_checker(name="check_navigation_dist"):
    path = ROOT / f"scripts/{name}.py"
    assert path.is_file(), "required-member archive checker is missing"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_archive_manifest_matches_actual_package_files():
    found = discover()
    expected = {
        path.removeprefix("src/")
        for kind in ("module", "template", "asset", "tag-library", "catalogue")
        for path in found[kind]
    }
    assert expected == _archive_checker().REQUIRED_MEMBERS


@pytest.mark.parametrize("archive", ["wheel", "sdist"])
def test_archive_guard_rejects_each_missing_member(tmp_path, archive):
    checker = _archive_checker()
    path = tmp_path / ("demo.whl" if archive == "wheel" else "demo.tar.gz")
    check = checker.wheel_missing if archive == "wheel" else checker.sdist_missing
    for omitted in (None, *sorted(checker.REQUIRED_MEMBERS)):
        members = checker.REQUIRED_MEMBERS - {omitted}
        if archive == "wheel":
            with zipfile.ZipFile(path, "w") as output:
                for member in members:
                    output.writestr(member, "present")
        else:
            with tarfile.open(path, "w:gz") as output:
                for member in members:
                    info = tarfile.TarInfo(f"demo-1.0/src/{member}")
                    info.size = 7
                    output.addfile(info, io.BytesIO(b"present"))
        assert check(path) == ([] if omitted is None else [omitted])


def test_archive_guard_never_skips_missing_or_corrupt_evidence(tmp_path, capsys):
    checker = _archive_checker()
    assert checker.main(["check_navigation_dist.py"]) == 2
    assert checker.main(["check_navigation_dist.py", str(tmp_path)]) == 1
    (tmp_path / "broken.whl").write_bytes(b"not a zip")
    (tmp_path / "broken.tar.gz").write_bytes(b"not a tar")
    assert checker.main(["check_navigation_dist.py", str(tmp_path)]) == 1
    assert "FAIL" in capsys.readouterr().out


def test_old_import_template_and_static_locations_are_absent():
    from django.contrib.staticfiles import finders
    from django.template import TemplateDoesNotExist
    from django.template.loader import get_template

    # Ignored __pycache__ directories can leave an empty namespace in a reused checkout.
    # They must not make the removed API importable; installed-origin checks use a fresh wheel.
    with pytest.raises(ImportError):
        exec("from crud_views.experimental.navigation import Navigation")
    assert importlib.util.find_spec("crud_views.templatetags.crud_views_experimental_navigation") is None
    for template in ("navbar", "tree", "children", "node_content"):
        with pytest.raises(TemplateDoesNotExist):
            get_template(f"crud_views/experimental/navigation/{template}.html")
        assert get_template(f"crud_views_experimental/navigation/{template}.html")
    for asset in ("navigation.css", "tree.js"):
        assert finders.find(f"crud_views/experimental/navigation/{asset}") is None
        assert finders.find(f"crud_views_experimental/navigation/{asset}")
    for directory in (
        "src/crud_views/experimental",
        "src/crud_views/templates/crud_views/experimental",
        "src/crud_views/static/crud_views/experimental",
    ):
        assert not [path for path in (ROOT / directory).rglob("*") if path.suffix in {".py", ".html", ".css", ".js"}]


@pytest.mark.parametrize("archive", ["wheel", "sdist"])
def test_both_archive_guards_reject_every_old_moved_member(tmp_path, archive):
    checker = _archive_checker()
    allowlist = _archive_checker("check_dist")
    obsolete = {"crud_views/experimental/__init__.py", "crud_views/templatetags/crud_views_experimental_navigation.py"}
    for member in checker.REQUIRED_MEMBERS:
        for current, previous in (
            ("crud_views_experimental/navigation/", "crud_views/experimental/navigation/"),
            (
                "crud_views_experimental/templates/crud_views_experimental/",
                "crud_views/templates/crud_views/experimental/",
            ),
            ("crud_views_experimental/static/crud_views_experimental/", "crud_views/static/crud_views/experimental/"),
        ):
            if member.startswith(current):
                obsolete.add(previous + member.removeprefix(current))
    assert len(obsolete) == 15
    path = tmp_path / ("demo.whl" if archive == "wheel" else "demo.tar.gz")
    for member in sorted(obsolete):
        members = checker.REQUIRED_MEMBERS | {member}
        if archive == "wheel":
            with zipfile.ZipFile(path, "w") as output:
                for name in members:
                    output.writestr(name, "present")
            assert allowlist.wheel_violations(path) == [member]
            assert checker.wheel_missing(path) == []
        else:
            with tarfile.open(path, "w:gz") as output:
                for name in members:
                    info = tarfile.TarInfo(f"demo-1.0/src/{name}")
                    info.size = 7
                    output.addfile(info, io.BytesIO(b"present"))
            assert allowlist.sdist_violations(path) == [f"demo-1.0/src/{member}"]
            assert checker.sdist_missing(path) == []
        assert checker.obsolete_members(path) == [member]
