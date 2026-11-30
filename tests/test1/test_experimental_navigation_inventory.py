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
PACKAGE = "src/crud_views/experimental"
TEMPLATES = "src/crud_views/templates/crud_views/experimental"
STATIC = "src/crud_views/static/crud_views/experimental"
TAGS = "src/crud_views/templatetags/crud_views_experimental_navigation.py"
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
        ("example-file", DEMO, {".py", ".html", ".js", ".css"}),
    ):
        found[kind] = {str(path.relative_to(root)) for path in (root / directory).rglob("*") if path.suffix in suffixes}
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
    apps = ast.parse((root / "src/crud_views/apps.py").read_text())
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
    assert START in text and END in text, "explicit experimental inventory is missing"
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
        "../reference/experimental_navigation.md",
        "minor release",
        "patch release",
        "Phase 7",
        "explicit promotion",
        "cv.adapters.collapse",
        "page_count",
    ):
        assert clause in text, f"missing experimental policy: {clause}"


@pytest.mark.parametrize("kind", ["export", "field", "template", "class-key", "dom", "asset", "context", "setting"])
def test_inventory_rejects_missing_or_stale_rows(kind):
    text = (ROOT / DOCUMENT).read_text()
    actual = discover()
    name = sorted(actual[kind])[0]
    assert documented(text.replace(f"| {kind} | `{name}` | Experimental |\n", "", 1)) != actual
    assert documented(text.replace(END, f"| {kind} | `not-a-real-surface` | Experimental |\n{END}")) != actual


@pytest.mark.parametrize("mutation", ["module", "template", "asset", "class-key", "field", "setting", "dom"])
def test_inventory_detects_unclassified_real_additions(tmp_path, mutation):
    baseline = discover()
    paths = set().union(*(baseline[kind] for kind in ("module", "template", "asset", "example-file")))
    paths.update({TAGS, "src/crud_views/apps.py"})
    for name in paths:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    if mutation in {"module", "template", "asset"}:
        directory, suffix = {"module": (PACKAGE, ".py"), "template": (TEMPLATES, ".html"), "asset": (STATIC, ".css")}[
            mutation
        ]
        (tmp_path / directory / f"unclassified{suffix}").write_text("")
    else:
        name, old, new = {
            "class-key": (
                "src/crud_views/apps.py",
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
    assert len(found["class-key"]) == 17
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


def _archive_checker():
    path = ROOT / "scripts/check_navigation_dist.py"
    assert path.is_file(), "required-member archive checker is missing"
    spec = importlib.util.spec_from_file_location("check_navigation_dist", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_archive_manifest_matches_actual_package_files():
    found = discover()
    expected = {
        path.removeprefix("src/") for kind in ("module", "template", "asset", "tag-library") for path in found[kind]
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
