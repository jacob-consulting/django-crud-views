"""Record the plan's source-only gates without embedding JUnit in JSON."""

import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import time
from datetime import datetime, timezone
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).resolve().parent
PYTHON = ".nox/tests-3-12-django-6-0/bin/python"
DOCS = ["tests/test1/test_link_access_docs.py"]
BREADCRUMBS = [f"tests/test1/{name}.py" for name in (
    "test_breadcrumb", "test_breadcrumb_access", "test_breadcrumb_costs",
)]
SCOPED = ["src/crud_views/lib/breadcrumb.py", *BREADCRUMBS,
          "tests/test1/test_viewset_verbose_name_render.py", *DOCS]
AFFECTED = [f"tests/test1/{name}.py" for name in (
    "test_public_link_access", "test_guardian", "test_guardian_parent_none",
    "test_guardian_child_link_visibility", "test_guardian_content_types", "test_link_access",
    "test_link_consumers", "test_link_access_docs", "test_cancel_docs",
)]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot():
    paths = subprocess.check_output([
        "git", "ls-files", "src", "tests", "docs", "examples", "requirements", "scripts",
        "pyproject.toml", "noxfile.py", "mkdocs.yml", "README.md", "CHANGELOG.md",
    ], cwd=ROOT, text=True).splitlines()
    return {name: digest(ROOT / name) for name in paths if (ROOT / name).is_file()}


name = sys.argv[1]
assert Path.cwd().resolve() == ROOT
if name.startswith("manifest-"):
    data = snapshot()
    (OUT / f"{name}.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps({"manifest": name, "files": len(data)}))
    if name != "manifest-before":
        assert data == json.loads((OUT / "manifest-before.json").read_text()), "Source inputs changed"
    sys.exit(0)

cwd = ROOT
environment = {"PYTHONPATH": "src:.", "CV_ACCESS_RECORD_REQUESTS": "1" if name == "recorder" else "0"}
is_pytest = True
if name in ("task1-docs", "task1-postcommit-docs", "task2-docs", "task2-docs-green"):
    selection = DOCS
elif name == "focused":
    selection = [*BREADCRUMBS, "tests/test1/test_viewset_verbose_name_render.py", *DOCS]
elif name == "recorder":
    selection = BREADCRUMBS
elif name == "affected":
    selection = AFFECTED
elif name == "full":
    selection = ["tests"]
elif name == "examples":
    cwd = ROOT / "examples/bootstrap5"
    PYTHON = "../../.nox/examples-3-12-django-6-0/bin/python"
    assert (cwd / PYTHON).is_file(), "Required cached examples interpreter missing"
    environment["PYTHONPATH"] = "../../src:../.."
    selection = []
else:
    is_pytest = False
    commands = {
        "task1-mkdocs": [".venv/bin/mkdocs", "build", "--strict"],
        "task1-postcommit-mkdocs": [".venv/bin/mkdocs", "build", "--strict"],
        "mkdocs": [".venv/bin/mkdocs", "build", "--strict"],
        "ruff": [".venv/bin/ruff", "check", *SCOPED],
        "format": [".venv/bin/ruff", "format", "--check", *SCOPED],
    }
    command = commands[name]
    environment = {}
if is_pytest:
    command = [PYTHON, "-m", "pytest", *selection, "-n", "6", "-q",
               "-o", "junit_family=legacy", f"--junitxml={OUT / (name + '.xml')}"]
before = snapshot()
start = datetime.now(timezone.utc).isoformat()
tick = time.monotonic()
with (OUT / f"{name}.log").open("w") as log:
    result = subprocess.run(command, cwd=cwd, env={**os.environ, **environment}, stdout=log, stderr=subprocess.STDOUT)
elapsed = time.monotonic() - tick
output = (OUT / f"{name}.log").read_text()
data = {
    "command": command, "shell_command": shlex.join(command), "cwd": str(cwd),
    "environment": environment, "started_at": start, "elapsed_seconds": round(elapsed, 3),
    "exit_code": result.returncode, "head": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
    "source_manifest_sha256": hashlib.sha256(json.dumps(before, sort_keys=True).encode()).hexdigest(),
    "source_unchanged": before == snapshot(), "log": f"{name}.log", "log_sha256": digest(OUT / f"{name}.log"),
    "console_summary": [line for line in output.splitlines() if re.search(r"\d+ passed|Documentation built|All checks passed|files? (already )?formatted", line)],
}
if is_pytest and (OUT / f"{name}.xml").is_file():
    suites = ElementTree.parse(OUT / f"{name}.xml").getroot().findall("testsuite")
    data["junit"] = {key: sum(int(suite.get(key, 0)) for suite in suites) for key in ("tests", "failures", "errors", "skipped")}
    data["junit_seconds"] = sum(float(suite.get("time", 0)) for suite in suites)
    data["report"] = f"{name}.xml"
    data["report_sha256"] = digest(OUT / f"{name}.xml")
(OUT / f"{name}.json").write_text(json.dumps(data, indent=2) + "\n")
print(json.dumps(data, indent=2))
assert data["source_unchanged"], "Source inputs changed during gate"
if is_pytest and result.returncode == 0:
    assert data["junit"]["tests"] > 0
    assert all(data["junit"][key] == 0 for key in ("failures", "errors", "skipped"))
sys.exit(result.returncode)
