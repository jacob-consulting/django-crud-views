"""Check final receipts, retained modules and the approved source edit boundary."""

import ast
import hashlib
import json
import os
from pathlib import Path
import subprocess
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).resolve().parent
BASE = "e95459fbb9e41d83b74bce94eb0381dad2a48d5c"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def functions(text):
    return {node.name: ast.dump(node) for node in ast.parse(text).body if isinstance(node, ast.FunctionDef)}


source_changes = git("diff", BASE, "--name-only", "--", "src").splitlines()
assert source_changes == ["src/crud_views/lib/breadcrumb.py"]
doc_path = "tests/test1/test_link_access_docs.py"
original = git("show", f"{BASE}:{doc_path}")
expected = original.replace('"DataPanel/DataView", "breadcrumbs", "site menus"', '"DataPanel/DataView", "site menus"')
old_defs, new_defs = functions(expected), functions((ROOT / doc_path).read_text())
assert all(new_defs.get(name) == body for name, body in old_defs.items())
assert set(new_defs) - set(old_defs) == {
    "test_generated_breadcrumb_reference_contract", "test_generated_breadcrumb_migration_contract",
}
manifest = json.loads((OUT / "manifest-before.json").read_text())
assert all(hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == value for path, value in manifest.items())
manifest_hash = hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()
receipts = {}
for name in ("task2-docs-green", "focused", "recorder", "affected", "full", "examples", "mkdocs", "ruff", "format"):
    receipt = json.loads((OUT / f"{name}.json").read_text())
    assert receipt["exit_code"] == 0 and receipt["source_unchanged"]
    assert receipt["source_manifest_sha256"] == manifest_hash
    assert hashlib.sha256((OUT / receipt["log"]).read_bytes()).hexdigest() == receipt["log_sha256"]
    if "junit" in receipt:
        assert receipt["junit"]["tests"] > 0
        assert all(receipt["junit"][key] == 0 for key in ("failures", "errors", "skipped"))
        assert hashlib.sha256((OUT / receipt["report"]).read_bytes()).hexdigest() == receipt["report_sha256"]
    receipts[name] = {key: receipt[key] for key in ("exit_code", "elapsed_seconds", "console_summary")}
assert json.loads((OUT / "recorder.json").read_text())["environment"]["CV_ACCESS_RECORD_REQUESTS"] == "1"
cases = ElementTree.parse(OUT / "full.xml").getroot().findall(".//testcase")
class_names = {case.get("classname") for case in cases}
baseline_modules = []
for path in git("ls-tree", "-r", "--name-only", BASE, "tests").splitlines():
    if not path.endswith(".py") or not Path(path).name.startswith("test"):
        continue
    module = path.removesuffix(".py").replace("/", ".")
    assert any(name == module or name.startswith(module + ".") for name in class_names), path
    baseline_modules.append(path)
example_classes = {case.get("classname") for case in ElementTree.parse(OUT / "examples.xml").getroot().findall(".//testcase")}
example_modules = []
for path in git("ls-tree", "-r", "--name-only", BASE, "examples/bootstrap5").splitlines():
    filename = Path(path).name
    if not (filename == "tests.py" or filename.startswith("test_") and filename.endswith(".py") or filename.endswith("_test.py")):
        continue
    module = path.removeprefix("examples/bootstrap5/").removesuffix(".py").replace("/", ".")
    assert any(name == module or name.startswith(module + ".") for name in example_classes), path
    example_modules.append(path)
new_nodes = set()
for path in ("tests/test1/test_breadcrumb_access.py", "tests/test1/test_breadcrumb_costs.py"):
    new_nodes.update((path.removesuffix(".py").replace("/", "."), name)
                     for name in functions((ROOT / path).read_text()) if name.startswith("test_"))
new_nodes.update((doc_path.removesuffix(".py").replace("/", "."), name) for name in set(new_defs) - set(old_defs))
assert all(any(case.get("classname") == module and case.get("name").split("[", 1)[0] == name
               for case in cases) for module, name in new_nodes)
runtimes = {}
for lane, cwd, executable, pythonpath in (
    ("core", ROOT, ".nox/tests-3-12-django-6-0/bin/python", "src:."),
    ("examples", ROOT / "examples/bootstrap5", "../../.nox/examples-3-12-django-6-0/bin/python", "../../src:../.."),
):
    probe = "import json, platform, django, crud_views; print(json.dumps({'python': platform.python_version(), 'django': django.get_version(), 'origin': crud_views.__file__}))"
    runtimes[lane] = json.loads(subprocess.check_output([executable, "-c", probe], cwd=cwd,
        env={**os.environ, "PYTHONPATH": pythonpath, "CV_ACCESS_RECORD_REQUESTS": "0"}, text=True))
    assert Path(runtimes[lane]["origin"]).resolve() == ROOT / "src/crud_views/__init__.py"
result = {
    "base": BASE, "head": git("rev-parse", "HEAD"), "production_changes": source_changes,
    "prior_docs_definitions_preserved": len(old_defs), "only_prior_docs_change": "Remove breadcrumb exclusion",
    "new_documentation_functions": sorted(set(new_defs) - set(old_defs)), "baseline_modules_in_full": baseline_modules,
    "baseline_module_count": len(baseline_modules), "baseline_example_modules": example_modules,
    "baseline_example_module_count": len(example_modules), "new_nodes_in_full": sorted(new_nodes),
    "source_input_count": len(manifest), "source_unchanged": True, "receipts": receipts, "runtimes": runtimes,
}
(OUT / "audit.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({key: value for key, value in result.items() if key != "baseline_modules_in_full"}, indent=2))
