"""Verify the unchanged-source CR-01 affected receipt instead of rerunning it."""

import hashlib
import json
import shlex
import subprocess
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).resolve().parent
FROZEN = "6e8048ca40064e7e96600a11210124111ef764c1"
original_path = OUT.parent / "review-fix/green-affected.json"
original = json.loads(original_path.read_text())
assert original["sourceHead"] == FROZEN and original["exitCode"] == 0
manifest = json.loads((OUT / "manifest-before.json").read_text())
assert not subprocess.check_output(
    [
        "git",
        "diff",
        FROZEN,
        "--name-only",
        "--",
        *manifest,
    ],
    cwd=ROOT,
    text=True,
).strip()
for path, value in manifest.items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == value
for path, value in original["sourceFileHashes"].items():
    assert manifest[path] == value
report = Path(original["reportPath"])
assert hashlib.sha256(report.read_bytes()).hexdigest() == original["reportSha256"]
suites = ElementTree.parse(report).getroot().findall("testsuite")
counts = {key: sum(int(suite.get(key, 0)) for suite in suites) for key in ("tests", "failures", "errors", "skipped")}
assert counts == {"tests": 3803, "failures": 0, "errors": 0, "skipped": 0}
original_modules = {
    f"tests/test1/{name}.py"
    for name in (
        "test_public_link_access",
        "test_guardian",
        "test_guardian_parent_none",
        "test_guardian_child_link_visibility",
        "test_guardian_content_types",
        "test_link_access",
        "test_link_consumers",
        "test_link_access_docs",
        "test_cancel_docs",
    )
}
selected_modules = {part for part in shlex.split(original["command"]) if part.endswith(".py")}
result = {
    "reused_receipt": str(original_path.relative_to(ROOT)),
    "reused_receipt_sha256": hashlib.sha256(original_path.read_bytes()).hexdigest(),
    "command": original["command"],
    "cwd": str(ROOT),
    "environment": {"PYTHONPATH": "src:.", "CV_ACCESS_RECORD_REQUESTS": "0"},
    "source_head": FROZEN,
    "exit_code": 0,
    "junit": counts,
    "console_summary": original["actual"],
    "junit_seconds": float(original["counts"]["time"]),
    "source_manifest_sha256": hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest(),
    "source_unchanged": True,
    "source_equivalence": "All manifest paths have no diff from the committed affected-run source head",
    "report": str(report),
    "report_sha256": original["reportSha256"],
    "log": original["logPath"],
    "log_sha256": hashlib.sha256((ROOT / original["logPath"]).read_bytes()).hexdigest(),
    "original_affected_modules_covered": sorted(original_modules & selected_modules),
    "original_affected_modules_missing": sorted(original_modules - selected_modules),
    "remaining_module_gate": "cancel-docs.json",
}
(OUT / "affected-reuse.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, indent=2))
