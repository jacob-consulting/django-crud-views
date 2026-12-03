"""Run the workflow's actual status loop without credentials, network or deployment."""

import json
import os
import subprocess
import textwrap
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
WORKFLOW = ROOT / ".github/workflows/demo.yml"
PENDING = ("created", "queued", "build_in_progress", "pre_deploy_in_progress", "update_in_progress")
FAILED = ("build_failed", "update_failed", "pre_deploy_failed", "canceled", "deactivated")


def poll(tmp_path, statuses):
    source = WORKFLOW.read_text()
    block = source[source.index("          for _ in $(seq 1 100);") : source.index("\n\n  reset:")]
    script = textwrap.dedent(block)
    # Shell functions shadow external commands. curl only reads a local fixture;
    # the real jq parses its response, and sleep records the requested interval.
    fixture = tmp_path / "statuses"
    fixture.write_text("\n".join(json.dumps({"status": status}) for status in statuses) + "\n")
    harness = """set -euo pipefail
curl() {
  head -n 1 statuses
  tail -n +2 statuses > remaining
  mv remaining statuses
  echo poll >> calls
}
sleep() { echo "$1" >> sleeps; }
RENDER_API=https://invalid.example
RENDER_SERVICE_ID=fixture
deploy_id=fixture
auth=fixture
"""
    env = {"PATH": os.defpath, "LANG": "C"}
    result = subprocess.run(
        ["bash", "-c", harness + script], cwd=tmp_path, env=env, capture_output=True, text=True, timeout=10
    )
    assert (tmp_path / "calls").exists(), result.stdout + result.stderr
    calls = (tmp_path / "calls").read_text().splitlines()
    sleeps = (tmp_path / "sleeps").read_text().splitlines() if (tmp_path / "sleeps").exists() else []
    return result, calls, sleeps


@pytest.mark.parametrize("pending", PENDING)
def test_pending_status_reaches_live(tmp_path, pending):
    result, calls, sleeps = poll(tmp_path, [pending, "live"])
    assert result.returncode == 0, result.stdout + result.stderr
    assert len(calls) == 2
    assert sleeps == ["10"]


def test_all_pending_stages_reach_live(tmp_path):
    result, calls, sleeps = poll(tmp_path, [*PENDING, "live"])
    assert result.returncode == 0, result.stdout + result.stderr
    assert len(calls) == 6
    assert sleeps == ["10"] * 5


@pytest.mark.parametrize("status", FAILED)
def test_terminal_failure_stops_immediately(tmp_path, status):
    result, calls, sleeps = poll(tmp_path, ["queued", status, "live"])
    assert result.returncode == 1
    assert f"::error::deploy ended as {status}" in result.stdout
    assert len(calls) == 2
    assert sleeps == ["10"]


@pytest.mark.parametrize("status", ["unknown", "", None, "LIVE", "live; exit 0"])
def test_unsupported_status_stops_immediately(tmp_path, status):
    result, calls, sleeps = poll(tmp_path, [status, "live"])
    assert result.returncode == 1
    assert "::error::unexpected deploy status:" in result.stdout
    assert len(calls) == 1
    assert sleeps == []


def test_live_stops_without_sleep(tmp_path):
    result, calls, sleeps = poll(tmp_path, ["live", "build_failed"])
    assert result.returncode == 0
    assert len(calls) == 1
    assert sleeps == []


def test_pending_timeout_retains_poll_budget_and_interval(tmp_path):
    result, calls, sleeps = poll(tmp_path, ["queued"] * 100 + ["live"])
    assert result.returncode == 1
    assert "::error::deploy not live after ~17 minutes" in result.stdout
    assert len(calls) == 100
    assert sleeps == ["10"] * 100
