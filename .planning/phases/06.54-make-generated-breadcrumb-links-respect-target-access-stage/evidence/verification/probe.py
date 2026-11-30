"""Read-only final verifier: audit retained receipts and run bounded named tests."""

import ast
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[5]
PHASE = Path(__file__).resolve().parents[2]
POST = PHASE / "evidence/post-review"
BASE = "e95459fbb9e41d83b74bce94eb0381dad2a48d5c"
FROZEN = "6e8048ca40064e7e96600a11210124111ef764c1"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def junit(path, expected):
    root = ET.parse(path).getroot()
    counts = {
        key: sum(int(s.get(key, 0)) for s in root.findall(".//testsuite"))
        for key in ("tests", "failures", "errors", "skipped")
    }
    assert counts == expected, (path, counts, expected)
    assert counts["tests"] > 0
    assert all(counts[key] == 0 for key in ("failures", "errors", "skipped"))
    assert not any(root.findall(".//" + tag) for tag in ("failure", "error", "skipped"))
    return root.findall(".//testcase")


manifest = json.loads((POST / "manifest-before.json").read_text())
assert len(manifest) == 1165
assert all(digest(ROOT / path) == value for path, value in manifest.items())
for name in ("manifest-after-full.json", "manifest-after-all.json"):
    assert json.loads((POST / name).read_text()) == manifest
manifest_digest = hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()
assert not git("diff", FROZEN, "--name-only", "--", *manifest)
assert git("diff", BASE, "--name-only", "--", "src").splitlines() == [
    "src/crud_views/lib/breadcrumb.py", "src/crud_views_guardian/lib/mixins.py"
]
assert not git("diff", BASE, "--name-only", "--", "tests/test1/golden")
receipts, cases = {}, {}
for name in ("full", "examples", "focused", "recorder", "docs", "cancel-docs", "mkdocs", "ruff", "format"):
    receipt = json.loads((POST / (name + ".json")).read_text())
    assert receipt["exit_code"] == 0 and receipt["source_unchanged"]
    assert receipt["source_manifest_sha256"] == manifest_digest
    assert digest(POST / receipt["log"]) == receipt["log_sha256"]
    if "report" in receipt:
        assert digest(POST / receipt["report"]) == receipt["report_sha256"]
        cases[name] = junit(POST / receipt["report"], receipt["junit"])
        if name == "examples":
            assert len(cases[name]) == 637 and receipt["junit"]["tests"] == 937
            assert "300 subtests passed" in (POST / receipt["log"]).read_text()
        else:
            assert len(cases[name]) == receipt["junit"]["tests"]
        assert "-n" in receipt["command"] and "6" in receipt["command"]
    receipts[name] = receipt["console_summary"]
assert json.loads((POST / "recorder.json").read_text())["environment"]["CV_ACCESS_RECORD_REQUESTS"] == "1"
reuse = json.loads((POST / "affected-reuse.json").read_text())
assert reuse["source_manifest_sha256"] == manifest_digest and reuse["source_unchanged"]
assert digest(ROOT / reuse["reused_receipt"]) == reuse["reused_receipt_sha256"]
assert digest(ROOT / reuse["log"]) == reuse["log_sha256"]
assert digest(Path(reuse["report"])) == reuse["report_sha256"]
assert len(junit(Path(reuse["report"]), reuse["junit"])) == 3803
receipts["affected-reuse"] = reuse["console_summary"]
modules = {}
for lane, prefix in (("full", "tests/"), ("examples", "examples/bootstrap5/")):
    names = {case.get("classname") for case in cases[lane]}
    found = []
    for path in git("ls-tree", "-r", "--name-only", BASE, prefix).splitlines():
        filename = Path(path).name
        selected = filename.startswith("test") if lane == "full" else (
            filename == "tests.py" or filename.startswith("test_") or filename.endswith("_test.py")
        )
        if not (filename.endswith(".py") and selected):
            continue
        relative = path if lane == "full" else path.removeprefix(prefix)
        module = relative.removesuffix(".py").replace("/", ".")
        assert any(name == module or name.startswith(module + ".") for name in names), path
        found.append(path)
    modules[lane] = len(found)
assert modules == {"full": 315, "examples": 31}
new_nodes = []
for filename in ("test_breadcrumb_access.py", "test_breadcrumb_costs.py", "test_link_access_docs.py"):
    path = ROOT / "tests/test1" / filename
    for node in ast.parse(path.read_text()).body:
        if not isinstance(node, ast.FunctionDef) or not node.name.startswith("test_"):
            continue
        if filename == "test_link_access_docs.py" and not node.name.startswith("test_generated_breadcrumb_"):
            continue
        module = "tests.test1." + path.stem
        assert any(c.get("classname") == module and c.get("name").split("[", 1)[0] == node.name for c in cases["full"])
        new_nodes.append(node.name)
assert len(new_nodes) == 23
fix = json.loads((PHASE / "evidence/review-fix/green-focused.json").read_text())
assert digest(ROOT / fix["reportPath"]) == fix["reportSha256"]
fix_cases = {(c.get("classname"), c.get("name")) for c in ET.parse(ROOT / fix["reportPath"]).getroot().findall(".//testcase")}
assert len(fix_cases) == 16
for name in ("full", "focused", "recorder"):
    assert fix_cases <= {(c.get("classname"), c.get("name")) for c in cases[name]}
prerequisite = subprocess.run(["bash", str(PHASE / "evidence/01/prerequisite.sh")], cwd=ROOT, capture_output=True, text=True, timeout=10)
assert prerequisite.returncode == 0, prerequisite.stderr

# Each invocation is one named behavior; serial avoids xdist startup for these tiny checks.
# Test DB state is isolated and discarded; no server is started and no product file is written.
nodes = [
    "tests/test1/test_breadcrumb_access.py::test_library_permission_denial_page",
    "tests/test1/test_breadcrumb_access.py::test_guardian_higher_ancestor_denial[detail-update-5]",
    "tests/test1/test_breadcrumb_access.py::test_guardian_grants_reused_but_decisions_independent",
    "tests/test1/test_breadcrumb_costs.py::test_breadcrumb_repeat_is_memoized[guarded]",
    "tests/test1/test_breadcrumb_costs.py::test_first_guarded_build_has_no_ancestor_reads",
    "tests/test1/test_breadcrumb_access.py::test_anonymous_public_host_denies_disabled_guardian_identity[redirect-302-list]",
]
spots = []
for node in nodes:
    command = [str(ROOT / ".nox/tests-3-12-django-6-0/bin/python"), "-m", "pytest", node, "-q", "-p", "no:cacheprovider"]
    start = time.monotonic()
    run = subprocess.run(command, cwd=ROOT, env={**os.environ, "PYTHONPATH": "src:.", "CV_ACCESS_RECORD_REQUESTS": "0", "PYTHONDONTWRITEBYTECODE": "1"}, capture_output=True, text=True, timeout=10)
    result = {"node": node, "command": command, "exit": run.returncode, "seconds": round(time.monotonic() - start, 3), "stdout": run.stdout, "stderr": run.stderr}
    spots.append(result)
    assert run.returncode == 0 and "1 passed" in run.stdout, result
print(json.dumps({"head": git("rev-parse", "HEAD"), "source_inputs": len(manifest), "manifest_digest": manifest_digest, "receipts": receipts, "baseline_modules": modules, "new_functions": len(new_nodes), "cr01_cases": len(fix_cases), "prerequisite_exit": prerequisite.returncode, "spot_checks": spots}, indent=2))
