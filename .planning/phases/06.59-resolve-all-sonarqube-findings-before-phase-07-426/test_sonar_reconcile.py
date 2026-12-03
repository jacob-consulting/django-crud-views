"""Synthetic evidence, HTTP and filesystem cases; no live network calls."""

import copy
import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location("sonar_reconcile", Path(__file__).with_name("sonar_reconcile.py"))
sonar = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(sonar)


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value))
    return {"path": path.name, "sha256": sonar.digest(path)}


def collection(rows, field="issues"):
    data = {field: rows, "paging": {"pageIndex": 1, "pageSize": 100, "total": len(rows)}}
    return {
        "total": len(rows),
        "pages": [{"status": 200, "url": "https://sonarcloud.io/api/test", "data": data}],
        field: rows,
    }


@pytest.fixture
def evidence(tmp_path):
    subprocess.run(["git", "init", "-q", "-b", "agent-evidence-test", str(tmp_path)], check=True)
    for path in ("source.py", "test_source.py", "run.log"):
        (tmp_path / path).write_text("verified content\n")
    config = ["noxfile.py", "package.json", "vitest.config.js", "vitest.integration.config.js"]
    for path in config:
        (tmp_path / path).write_text((sonar.ROOT / path).read_text())
    subprocess.run(["git", "-C", str(tmp_path), "add", "source.py", "test_source.py", "run.log", *config], check=True)
    subprocess.run(
        [
            "git",
            "-C",
            str(tmp_path),
            "-c",
            "user.name=Evidence",
            "-c",
            "user.email=evidence@example.test",
            "-c",
            "core.hooksPath=/dev/null",
            "commit",
            "-qm",
            "fixture",
        ],
        check=True,
    )
    sha = sonar.git("rev-parse", "HEAD", root=tmp_path)
    for path in ("source.py", "test_source.py"):
        (tmp_path / path).write_text("value = 1\n")
    issue = {
        "key": "main-one",
        "project": sonar.PROJECT,
        "component": sonar.PROJECT + ":source.py",
        "rule": "python:test",
        "textRange": {"startLine": 1, "endLine": 1},
        "status": "OPEN",
        "hash": "hash",
        "message": "one",
    }
    analysis = {"key": "analysis-one", "revision": sha, "date": "2026-12-02T18:00:00+00:00"}
    snapshot = {"main": {"analysis": analysis, "inventory": {"issues": [issue]}}, "pull_requests": {}}
    research = {
        "pr424_ambiguity_resolution": {
            "pr_key": "old",
            "main_key": "main-one",
            "excluded_candidate": "other",
            "evidence": "source proof",
        }
    }
    index = {
        "plans": [
            {
                "id": "01",
                "tasks": [
                    {
                        "id": "task-one",
                        "finding_files": ["source.py"],
                        "files_modified": ["source.py", "test_source.py"],
                        "record": "record.json",
                    }
                ],
            }
        ]
    }
    meta = {"main": analysis, "pull_requests": {}, "raw": []}
    capture = {
        "project": sonar.PROJECT,
        "local_head": sha,
        "captured_at": "2026-12-02T18:01:00+00:00",
        "before": meta,
        "after": copy.deepcopy(meta),
        "aliases": [],
        "scopes": {
            "main": {
                "issues": collection([issue]),
                "hotspots": collection([], "hotspots"),
                "tracked": [collection([issue])],
            }
        },
    }
    verification = {
        "argv": ["python", "-m", "pytest", "test_source.py"],
        "cwd": ".",
        "versions": {"python": "3.12"},
        "exit_code": 0,
        "count": 1,
        "implementation_revision": sha,
        "input_hashes": {name: sonar.digest(tmp_path / name) for name in ("source.py", "test_source.py")},
        "log": {"path": "run.log", "sha256": sonar.digest(tmp_path / "run.log")},
    }
    finding = {
        "key": "main-one",
        "scope": "main",
        "canonical_key": "main-one",
        "aliases": [],
        "owner_task": "task-one",
        "rule": "python:test",
        "baseline_revision": sha,
        "source": {"path": "source.py", "range": issue["textRange"], "sha256": sonar.digest(tmp_path / "source.py")},
        "classification": "fixed-local",
        "rationale": "Separate verified operation",
        "behavior_boundary": "Keep ordering",
        "evidence_refs": ["test_source.py#test_operation"],
        "implementation_revision": sha,
        "remote_status": "pending",
    }
    record = {"project": sonar.PROJECT, "owner_task": "task-one", "findings": [finding], "verification": [verification]}
    write(tmp_path / "06.59-PLAN-INDEX.json", index)
    write(tmp_path / "evidence/implementation-baseline.json", capture)
    return tmp_path, snapshot, research, index, capture, record


def test_local_positive_and_order_independent(evidence):
    root, snapshot, research, index, capture, record = evidence
    sonar.validate_capture(capture, snapshot, research, root)
    expected = sonar.check_local(record, snapshot, capture, index, root)
    record["verification"].reverse()
    assert sonar.check_local(record, snapshot, capture, index, root) == expected


@pytest.mark.parametrize(
    "mutation",
    [
        "empty",
        "null",
        "missing-key",
        "duplicate-key",
        "duplicate-owner",
        "wrong-owner",
        "alias-collision",
        "empty-reason",
        "empty-boundary",
        "missing-ref",
        "zero-tests",
        "failed-tests",
        "missing-tests",
        "stale-source",
        "stale-test",
        "missing-source",
        "missing-log",
        "remote-claimed",
        "unknown-revision",
        "wrong-range",
        "extra-key",
        "unowned-new-key",
        "missing-command",
        "missing-version",
    ],
)
def test_local_rejects_bad_evidence(evidence, mutation):
    root, snapshot, _, index, capture, record = evidence
    row = record["findings"][0]
    verify = record["verification"][0]
    if mutation == "empty":
        record = {}
    elif mutation == "null":
        record = None
    elif mutation == "missing-key":
        record["findings"] = []
    elif mutation == "duplicate-key":
        record["findings"].append(copy.deepcopy(row))
    elif mutation == "duplicate-owner":
        index["plans"].append(copy.deepcopy(index["plans"][0]))
    elif mutation == "wrong-owner":
        row["owner_task"] = "other"
    elif mutation == "alias-collision":
        row["aliases"] = [{"scope": "pr:424", "key": "x", "canonical_key": "other"}]
    elif mutation == "empty-reason":
        row["rationale"] = " "
    elif mutation == "empty-boundary":
        row["behavior_boundary"] = ""
    elif mutation == "missing-ref":
        row["evidence_refs"] = []
    elif mutation == "zero-tests":
        verify["count"] = 0
    elif mutation == "failed-tests":
        verify["exit_code"] = 1
    elif mutation == "missing-tests":
        del verify["input_hashes"]["test_source.py"]
    elif mutation in {"stale-source", "stale-test"}:
        (root / ("source.py" if mutation == "stale-source" else "test_source.py")).write_text("changed")
    elif mutation == "missing-source":
        del verify["input_hashes"]["source.py"]
    elif mutation == "missing-log":
        verify["log"]["path"] = "absent.log"
    elif mutation == "remote-claimed":
        row["remote_status"] = "fixed"
    elif mutation == "unknown-revision":
        row["implementation_revision"] = "0" * 40
    elif mutation == "wrong-range":
        row["source"]["range"] = {"startLine": 4}
    elif mutation == "extra-key":
        extra = copy.deepcopy(row)
        extra["canonical_key"] = "extra"
        record["findings"].append(extra)
    elif mutation == "unowned-new-key":
        extra = copy.deepcopy(snapshot["main"]["inventory"]["issues"][0])
        extra.update(key="new", component=sonar.PROJECT + ":unowned.py")
        capture["scopes"]["main"]["issues"]["issues"].append(extra)
    elif mutation == "missing-command":
        verify["argv"] = []
    else:
        verify["versions"] = {}
    with pytest.raises((ValueError, subprocess.CalledProcessError)):
        sonar.check_local(record, snapshot, capture, index, root)


def test_pages_preserve_raw_order_and_all_pages():
    rows = [{"key": str(i)} for i in range(101)]
    calls = []

    def fetch(endpoint, **params):
        calls.append(params)
        page = params["p"]
        return {
            "status": 200,
            "url": "https://sonarcloud.io/api/issues/search",
            "data": {
                "paging": {"pageIndex": page, "pageSize": 100, "total": 101},
                "issues": rows[(page - 1) * 100 : page * 100],
            },
        }

    result = sonar.pages(fetch, "issues/search", "issues", {})
    assert result["issues"] == rows
    assert len(result["pages"]) == len(calls) == 2
    sonar.validate_pages(result, "issues")


@pytest.mark.parametrize("bad", ["partial", "duplicate", "total-change", "wrong-page"])
def test_pages_reject_incomplete_or_changing_collection(bad):
    def fetch(endpoint, **params):
        page = params["p"]
        rows = [{"key": str(i + (page - 1) * 100)} for i in range(100 if page == 1 else 1)]
        total = 101
        if bad == "partial":
            rows.pop()
        elif bad == "duplicate":
            rows[-1] = rows[0]
        elif bad == "total-change" and page == 2:
            total = 102
        elif bad == "wrong-page":
            page = 2
        return {"status": 200, "data": {"paging": {"pageIndex": page, "pageSize": 100, "total": total}, "issues": rows}}

    with pytest.raises(ValueError):
        sonar.pages(fetch, "issues/search", "issues", {})


def test_zero_scope_requires_real_page_and_metadata():
    sonar.validate_pages(collection([]), "issues")
    with pytest.raises(StopIteration):
        sonar.validate_pages({"total": 0, "pages": [], "issues": []}, "issues")


@pytest.mark.parametrize(
    "bad", ["disappearance", "analysis-change", "missing-scope", "alias-change", "duplicate-tracked"]
)
def test_capture_rejects_bad_snapshot(evidence, bad):
    root, snapshot, research, _, capture, _ = evidence
    if bad == "disappearance":
        capture["scopes"]["main"]["tracked"] = []
    elif bad == "analysis-change":
        capture["after"]["main"]["key"] = "other"
    elif bad == "missing-scope":
        capture["scopes"] = {}
    elif bad == "alias-change":
        capture["aliases"] = [{"scope": "pr:424", "key": "unknown"}]
    else:
        capture["scopes"]["main"]["tracked"] *= 2
    with pytest.raises(ValueError):
        sonar.validate_capture(capture, snapshot, research, root)


def test_resolved_pr424_preserves_rejected_candidate(evidence):
    _, snapshot, research, _, _, _ = evidence
    snapshot["pull_requests"]["424"] = {
        "inventory": {"issues": [{"key": "old"}]},
        "main_match_candidates": [{"pr_issue_key": "old", "candidate_main_keys": ["other", "main-one"]}],
    }
    assert sonar.correspondence(snapshot, research) == [{"scope": "pr:424", "key": "old", "canonical_key": "main-one"}]
    snapshot["pull_requests"]["424"]["inventory"]["issues"][0]["key"] = "unresolved"
    snapshot["pull_requests"]["424"]["main_match_candidates"][0]["pr_issue_key"] = "unresolved"
    with pytest.raises(ValueError, match="unresolved"):
        sonar.correspondence(snapshot, research)


def remote_fixture(evidence):
    root, snapshot, _, _, capture, _ = evidence
    identity = write(root / "identity.json", {"login": "operator", "isLoggedIn": True})
    packet = write(
        root / "packet.json",
        {
            "project": sonar.PROJECT,
            "publish": True,
            "integrate": True,
            "issues": [
                {"scope": "main", "key": "main-one", "transition": "falsepositive", "comment": "specific evidence"}
            ],
        },
    )
    auth = {
        "project": sonar.PROJECT,
        "identity": {"authenticated": True, "login": "operator", "receipt": identity},
        "packet": packet,
        "approval": {
            "actor": "maintainer",
            "at": "2026-12-02T15:00:00Z",
            "packet_sha256": packet["sha256"],
            "actions": ["sonar-dispositions", "publish", "integrate"],
        },
        "issues": [
            {
                "scope": "main",
                "key": "main-one",
                "comment": "specific evidence",
                "transition": "falsepositive",
                "identity": "operator",
                "fetched_at": "2026-12-02T15:00:00Z",
                "raw_issue": {
                    "key": "main-one",
                    "project": sonar.PROJECT,
                    "actions": ["comment"],
                    "transitions": ["falsepositive"],
                },
            }
        ],
    }
    authorization = write(root / "authorization.json", auth)
    sha = capture["local_head"]
    published = {
        "project": sonar.PROJECT,
        "authorization": authorization,
        "head_sha": sha,
        "merge_sha": sha,
        "main_sha": sha,
        "pull_request": 500,
        "published_at": "2026-12-02T16:00:00Z",
        "merged_at": "2026-12-02T17:00:00Z",
        "github_pr": {
            "number": 500,
            "merged": True,
            "head": {"sha": sha},
            "base": {"ref": "main"},
            "merge_commit_sha": sha,
            "merged_at": "2026-12-02T17:00:00Z",
            "html_url": "https://github.com/jacob-consulting/django-crud-views/pull/500",
        },
        "github_main": {"sha": sha},
        "review_refs": [accepted_review(root, sha)],
    }
    live = {
        **snapshot["main"]["inventory"]["issues"][0],
        "status": "RESOLVED",
        "resolution": "FALSE-POSITIVE",
        "comments": [{"key": "comment-1", "markdown": "specific evidence", "login": "operator"}],
    }
    remote = {
        "project": sonar.PROJECT,
        "authorization": authorization,
        "issues": [
            {
                "scope": "main",
                "key": "main-one",
                "transition": "falsepositive",
                "transition_receipt": {"status": 204, "key": "main-one"},
                "at": "2026-12-02T17:30:00Z",
                "comment_key": "comment-1",
                "read_back": live,
            }
        ],
    }
    capture["processing"] = {
        "status": 200,
        "data": {
            "queue": [],
            "current": {"status": "SUCCESS", "analysisId": "analysis-one", "componentKey": sonar.PROJECT},
        },
    }
    capture["gate"] = {
        "status": 200,
        "url": sonar.API + "qualitygates/project_status?analysisId=analysis-one",
        "data": {
            "projectStatus": {
                "status": "OK",
                "ignoredConditions": False,
                "conditions": [
                    {
                        "metricKey": name,
                        "status": "OK",
                        "actualValue": value,
                        "errorThreshold": value,
                        "comparator": comparator,
                    }
                    for name, value, comparator in [
                        ("new_reliability_rating", "1", "GT"),
                        ("new_security_rating", "1", "GT"),
                        ("new_security_hotspots_reviewed", "100", "LT"),
                    ]
                ],
            }
        },
    }
    pr_meta = {"key": "500", "commit": {"sha": sha}, "analysisDate": "2026-12-02T16:30:00Z"}
    capture["before"]["pull_requests"]["500"] = pr_meta
    capture["after"]["pull_requests"]["500"] = copy.deepcopy(pr_meta)
    pr_gate = copy.deepcopy(capture["gate"])
    pr_gate["url"] = sonar.API + "qualitygates/project_status?projectKey=" + sonar.PROJECT + "&pullRequest=500"
    capture["scopes"]["pr:500"] = {
        "issues": collection([]),
        "hotspots": collection([], "hotspots"),
        "tracked": [],
        "gate": pr_gate,
    }
    return auth, published, remote


def test_remote_modes_accept_complete_synthetic_evidence(evidence):
    root, snapshot, research, _, capture, _ = evidence
    auth, published, remote = remote_fixture(evidence)
    assert sonar.check_authorization(auth, root)
    sonar.check_publication(published, root)
    assert sonar.check_remote_write(remote, root)
    assert sonar.gate(capture, published, snapshot, research, root)["key"] == "analysis-one"


def staged_fixture(evidence, mode="main-update"):
    """Synthetic chronology only: old PR, later issue approval, then approved main push."""
    root, _, _, _, capture, _ = evidence
    auth, published, remote = remote_fixture(evidence)
    auth["purpose"] = "sonar-dispositions"
    auth["approval"].update(at="2026-12-02T19:00:00Z", actions=["sonar-dispositions"])
    packet = sonar.read(root / "packet.json")
    packet.pop("publish")
    packet.pop("integrate")
    auth["packet"] = write(root / "packet.json", packet)
    auth["approval"]["packet_sha256"] = auth["packet"]["sha256"]
    published["authorization"] = remote["authorization"] = write(root / "authorization.json", auth)
    remote["issues"][0]["at"] = "2026-12-02T19:30:00Z"
    published["mode"] = mode
    if mode == "main-update":
        published["github_pr"]["base"]["sha"] = published["merge_sha"]
        # Commit actual changed source in the temporary repo, retaining the original PR commit.
        subprocess.run(["git", "-C", str(root), "add", "source.py", "test_source.py"], check=True)
        subprocess.run(
            [
                "git",
                "-C",
                str(root),
                "-c",
                "user.name=Evidence",
                "-c",
                "user.email=evidence@example.test",
                "-c",
                "core.hooksPath=/dev/null",
                "commit",
                "-qm",
                "main update",
            ],
            check=True,
        )
        sha = sonar.git("rev-parse", "HEAD", root=root)
        published.update(main_sha=sha, pr_published_at=published["published_at"], published_at="2026-12-02T21:00:00Z")
        published["historical_authorization"] = write(
            root / "historical.json", {"request": "create PR; merge when ready", "at": None}
        )
        published["github_main"] = {
            "sha": sha,
            "html_url": "https://github.com/jacob-consulting/django-crud-views/commit/" + sha,
            "parents": [{"sha": published["merge_sha"]}],
        }
        published["github_compare"] = {
            "status": "ahead",
            "base_commit": {"sha": published["merge_sha"]},
            "merge_base_commit": {"sha": published["merge_sha"]},
            "commits": [{"sha": sha}],
        }
        published["review_refs"] = [accepted_review(root, sha)]
        capture["before"]["main"].update(revision=sha, date="2026-12-02T22:00:00Z")
        capture["after"] = copy.deepcopy(capture["before"])
    approved_sha = published["main_sha"] if mode == "main-update" else published["head_sha"]
    approval_packet = write(
        root / "publication-packet.json",
        {
            "project": sonar.PROJECT,
            "mode": mode,
            "sha": approved_sha,
            "merge_sha": published["merge_sha"],
            "publish": True,
            "integrate": True,
        },
    )
    published["publication_approval"] = {
        "packet": approval_packet,
        "approval": {
            "actor": "maintainer",
            "at": "2026-12-02T20:00:00Z" if mode == "main-update" else "2026-12-02T15:00:00Z",
            "packet_sha256": approval_packet["sha256"],
            "actions": ["publish-main"] if mode == "main-update" else ["publish", "integrate"],
            "evidence": write(root / "publication-request.json", {"request": "approve exact publication packet"}),
        },
    }
    return auth, published, remote


@pytest.mark.parametrize("mode", ["pr-merge", "main-update"])
def test_staged_issue_and_publication_approvals_have_independent_chronology(evidence, mode):
    root, snapshot, research, _, capture, _ = evidence
    auth, published, remote = staged_fixture(evidence, mode)
    assert sonar.check_authorization(auth, root)
    sonar.check_publication(published, root)
    assert sonar.check_remote_write(remote, root)
    assert sonar.gate(capture, published, snapshot, research, root)["revision"] == published["main_sha"]


@pytest.mark.parametrize(
    "bad",
    [
        "mode",
        "no-approval",
        "wrong-project",
        "wrong-approved-sha",
        "wrong-packet-hash",
        "missing-permission",
        "late-approval",
        "missing-evidence",
        "unknown-history",
        "same-merge",
        "wrong-parent",
        "wrong-compare-base",
        "wrong-compare-tip",
        "wrong-main-url",
        "wrong-review",
        "missing-review",
        "stale-main",
        "wrong-main",
        "stale-pr",
        "wrong-pr",
        "late-pr-publication",
        "missing-pr-date",
        "stale-main-gate",
        "missing-pr-base",
        "nonancestor-merge",
        "wrong-compare-status",
        "wrong-compare-start",
    ],
)
def test_staged_main_update_rejects_unbound_or_stale_proof(evidence, bad):
    root, snapshot, research, _, capture, _ = evidence
    _, published, _ = staged_fixture(evidence)
    approval = published["publication_approval"]["approval"]
    if bad == "mode":
        published["mode"] = "unsupported"
    elif bad == "no-approval":
        published.pop("publication_approval")
    elif bad in {"wrong-project", "wrong-approved-sha"}:
        packet = sonar.read(root / "publication-packet.json")
        packet["project" if bad == "wrong-project" else "sha"] = (
            "other" if bad == "wrong-project" else published["head_sha"]
        )
        published["publication_approval"]["packet"] = write(root / "publication-packet.json", packet)
        approval["packet_sha256"] = published["publication_approval"]["packet"]["sha256"]
    elif bad == "wrong-packet-hash":
        approval["packet_sha256"] = "wrong"
    elif bad == "missing-permission":
        approval["actions"] = ["publish", "integrate"]
    elif bad == "late-approval":
        approval["at"] = "2026-12-02T21:01:00Z"
    elif bad == "missing-evidence":
        approval.pop("evidence")
    elif bad == "unknown-history":
        published.pop("historical_authorization")
    elif bad == "same-merge":
        published["main_sha"] = published["merge_sha"]
    elif bad == "wrong-parent":
        published["github_main"]["parents"] = [{"sha": "0" * 40}]
    elif bad == "wrong-compare-base":
        published["github_compare"]["merge_base_commit"]["sha"] = "0" * 40
    elif bad == "wrong-compare-start":
        published["github_compare"]["base_commit"]["sha"] = "0" * 40
    elif bad == "wrong-compare-status":
        published["github_compare"]["status"] = "diverged"
    elif bad == "missing-pr-base":
        published["github_pr"]["base"].pop("sha")
    elif bad == "nonancestor-merge":
        # A known descendant cannot serve as the historical merge ancestor of its parent.
        subprocess.run(
            [
                "git",
                "-C",
                str(root),
                "-c",
                "user.name=Evidence",
                "-c",
                "user.email=evidence@example.test",
                "-c",
                "core.hooksPath=/dev/null",
                "commit",
                "--allow-empty",
                "-qm",
                "later",
            ],
            check=True,
        )
        later = sonar.git("rev-parse", "HEAD", root=root)
        published["merge_sha"] = published["github_pr"]["merge_commit_sha"] = later
        packet = sonar.read(root / "publication-packet.json")
        packet["merge_sha"] = later
        published["publication_approval"]["packet"] = write(root / "publication-packet.json", packet)
        approval["packet_sha256"] = published["publication_approval"]["packet"]["sha256"]
    elif bad == "wrong-compare-tip":
        published["github_compare"]["commits"] = [{"sha": published["merge_sha"]}]
    elif bad == "wrong-main-url":
        published["github_main"]["html_url"] = "https://github.com/other/repo/commit/" + published["main_sha"]
    elif bad == "wrong-review":
        published["review_refs"] = [accepted_review(root, published["head_sha"])]
    elif bad == "missing-review":
        published["review_refs"] = []
    elif bad == "stale-main":
        capture["before"]["main"]["date"] = "2026-12-02T20:30:00Z"
    elif bad == "wrong-main":
        capture["before"]["main"]["revision"] = published["merge_sha"]
    elif bad == "stale-pr":
        capture["before"]["pull_requests"]["500"]["analysisDate"] = "2026-12-02T15:30:00Z"
    elif bad == "wrong-pr":
        capture["before"]["pull_requests"]["500"]["commit"]["sha"] = published["main_sha"]
    elif bad == "late-pr-publication":
        published["pr_published_at"] = "2026-12-02T18:00:00Z"
    elif bad == "missing-pr-date":
        published.pop("pr_published_at")
    else:
        capture["processing"]["data"]["current"]["analysisId"] = "old-analysis"
    capture["after"] = copy.deepcopy(capture["before"])
    with pytest.raises((ValueError, subprocess.CalledProcessError)):
        sonar.gate(capture, published, snapshot, research, root)


@pytest.mark.parametrize("bad", ["purpose", "project", "permission", "approval-action", "late-write", "changed-reason"])
def test_staged_issue_approval_preserves_exact_action_and_write_checks(evidence, bad):
    root = evidence[0]
    auth, _, remote = staged_fixture(evidence)
    if bad == "purpose":
        auth["purpose"] = "publish-main"
    elif bad == "project":
        auth["issues"][0]["raw_issue"]["project"] = "other"
    elif bad == "permission":
        auth["issues"][0]["raw_issue"]["actions"] = []
    elif bad == "approval-action":
        auth["approval"]["actions"] = ["publish-main"]
    elif bad == "late-write":
        auth["approval"]["at"] = "2026-12-02T20:00:00Z"
    else:
        auth["issues"][0]["comment"] = "unapproved reason"
    remote["authorization"] = write(root / "authorization.json", auth)
    with pytest.raises(ValueError):
        sonar.check_remote_write(remote, root)


@pytest.mark.parametrize("bad", ["late-approval", "wrong-head", "missing-permission"])
def test_staged_pr_publication_retains_strict_authority(evidence, bad):
    root = evidence[0]
    _, published, _ = staged_fixture(evidence, "pr-merge")
    if bad == "late-approval":
        published["publication_approval"]["approval"]["at"] = "2026-12-02T16:01:00Z"
    elif bad == "wrong-head":
        published["head_sha"] = "0" * 40
    else:
        published["publication_approval"]["approval"]["actions"] = ["sonar-dispositions"]
    with pytest.raises(ValueError):
        sonar.check_publication(published, root)


def test_staged_publication_does_not_depend_on_pending_issue_authority(evidence):
    root = evidence[0]
    _, published, _ = staged_fixture(evidence)
    published.pop("authorization")
    sonar.check_publication(published, root)


@pytest.mark.parametrize(
    "bad",
    [
        "identity",
        "permission",
        "approval",
        "packet",
        "missing-action",
        "extra-action",
        "comment",
        "transition",
        "readback",
        "pr-head",
        "main",
        "review",
        "publication-time",
    ],
)
def test_remote_authority_and_receipts_fail_closed(evidence, bad):
    root = evidence[0]
    auth, published, remote = remote_fixture(evidence)
    if bad in {"identity", "permission", "approval", "packet"}:
        if bad == "identity":
            auth["identity"]["authenticated"] = False
        elif bad == "permission":
            auth["issues"][0]["raw_issue"]["transitions"] = []
        elif bad == "approval":
            auth["approval"]["packet_sha256"] = "wrong"
        else:
            (root / "packet.json").write_text("changed")
        with pytest.raises(ValueError):
            sonar.check_authorization(auth, root)
    elif bad in {"missing-action", "extra-action", "comment", "transition", "readback"}:
        if bad == "missing-action":
            remote["issues"] = []
        elif bad == "extra-action":
            remote["issues"].append({"scope": "main", "key": "unprepared"})
        elif bad == "comment":
            remote["issues"][0]["read_back"]["comments"] = []
        elif bad == "transition":
            remote["issues"][0]["transition_receipt"] = {}
        else:
            remote["issues"][0]["read_back"]["status"] = "OPEN"
        with pytest.raises(ValueError):
            sonar.check_remote_write(remote, root)
    else:
        if bad == "pr-head":
            published["github_pr"]["head"]["sha"] = "0" * 40
        elif bad == "main":
            published["github_main"]["sha"] = "0" * 40
        elif bad == "review":
            published["review_refs"] = []
        else:
            published["published_at"] = "2026-12-01T00:00:00Z"
        with pytest.raises(ValueError):
            sonar.check_publication(published, root)


@pytest.mark.parametrize(
    "bad",
    [
        "project",
        "scope",
        "sha",
        "date",
        "identity",
        "unfinished",
        "failed-ce",
        "gate-error",
        "no-conditions",
        "failed-condition",
        "lying-condition",
        "no-rating",
        "rating-C",
        "hotspot",
        "unbound-gate",
    ],
)
def test_final_gate_rejects_invalid_receipts(evidence, bad):
    root, snapshot, research, _, capture, _ = evidence
    _, published, _ = remote_fixture(evidence)
    conditions = capture["gate"]["data"]["projectStatus"]["conditions"]
    if bad == "project":
        capture["project"] = "other"
    elif bad == "scope":
        capture["scopes"] = {"pr:500": capture["scopes"]["main"]}
    elif bad in {"sha", "date", "identity"}:
        field, value = {
            "sha": ("revision", "0" * 40),
            "date": ("date", "2026-12-01T00:00:00Z"),
            "identity": ("key", ""),
        }[bad]
        capture["before"]["main"][field] = value
        capture["after"] = copy.deepcopy(capture["before"])
    elif bad == "unfinished":
        capture["processing"]["data"]["queue"] = [{"status": "PENDING"}]
    elif bad == "failed-ce":
        capture["processing"]["data"]["current"]["status"] = "FAILED"
    elif bad == "gate-error":
        capture["gate"]["data"]["projectStatus"]["status"] = "ERROR"
    elif bad == "no-conditions":
        conditions.clear()
    elif bad == "failed-condition":
        conditions[0]["status"] = "ERROR"
    elif bad == "lying-condition":
        conditions[0]["actualValue"] = "3"
    elif bad == "no-rating":
        conditions.pop(0)
    elif bad == "rating-C":
        conditions[0].update(actualValue="3", errorThreshold="3")
    elif bad == "hotspot":
        capture["scopes"]["main"]["hotspots"] = collection([{"key": "hotspot", "status": "TO_REVIEW"}], "hotspots")
    else:
        capture["gate"]["url"] = sonar.API + "qualitygates/project_status?projectKey=" + sonar.PROJECT
    with pytest.raises(ValueError):
        sonar.gate(capture, published, snapshot, research, root)


def test_immutable_writer_refuses_replacement(tmp_path):
    path = tmp_path / "implementation-baseline.json"
    sonar.write_new(path, {"local_head": "original"})
    before = path.read_bytes()
    with pytest.raises(FileExistsError):
        sonar.write_new(path, {"local_head": "later"})
    assert path.read_bytes() == before


def test_aggregate_requires_every_record_and_final_acceptance(evidence):
    root, snapshot, _, index, capture, record = evidence
    with pytest.raises(ValueError, match="missing file"):
        sonar.aggregate(snapshot, capture, index, root, root)
    write(root / "record.json", record)
    with pytest.raises(FileNotFoundError):
        sonar.aggregate(snapshot, capture, index, root, root)


def test_cli_runs_from_any_directory_and_rejects_empty_record(tmp_path):
    path = tmp_path / "empty.json"
    path.write_text("null")
    result = subprocess.run(
        ["python3", str(Path(sonar.__file__)), "check", "--record", str(path), "--stage", "publication"],
        cwd=tmp_path,
        text=True,
        capture_output=True,
    )
    assert result.returncode == 1
    assert "empty/non-object evidence" in result.stderr


@pytest.mark.parametrize("changing", [False, True])
def test_collect_gets_recorded_keys_without_unresolved_filter_and_checks_analysis(evidence, changing):
    root, snapshot, research, _, _, _ = evidence
    issue = snapshot["main"]["inventory"]["issues"][0]
    calls = []
    metadata_calls = 0

    def fetch(endpoint, **params):
        nonlocal metadata_calls
        calls.append((endpoint, params))
        if endpoint == "project_analyses/search":
            metadata_calls += 1
            analysis = copy.deepcopy(snapshot["main"]["analysis"])
            if changing and metadata_calls == 2:
                analysis["key"] = "new-analysis"
            data = {"analyses": [analysis]}
        elif endpoint == "project_pull_requests/list":
            data = {"pullRequests": []}
        elif endpoint == "issues/search":
            data = collection([issue])["pages"][0]["data"]
        elif endpoint == "hotspots/search":
            data = collection([], "hotspots")["pages"][0]["data"]
        else:
            data = {"receipt": endpoint}
        return {"status": 200, "url": sonar.API + endpoint, "data": data}

    if changing:
        with pytest.raises(ValueError, match="analysis changed"):
            sonar.collect(snapshot, research, fetch, root=root)
    else:
        capture = sonar.collect(snapshot, research, fetch, root=root)
        sonar.validate_capture(capture, snapshot, research, root)
        assert capture["local_head"] == sonar.git("rev-parse", "HEAD", root=root)
    key_calls = [params for endpoint, params in calls if endpoint == "issues/search" and "issues" in params]
    assert key_calls
    assert all("resolved" not in params for params in key_calls)


def final_receipts(root, verification):
    """Independent expected matrix; each observation has a real-shaped run receipt."""
    cases = {
        "core-matrix.json": [
            f"python-{py}/django-{dj}/recorder-{mode}"
            for py, dj in [
                ("3.12", "4.2"),
                ("3.12", "5.2"),
                ("3.12", "6.0"),
                ("3.13", "4.2"),
                ("3.13", "5.2"),
                ("3.13", "6.0"),
                ("3.14", "5.2"),
                ("3.14", "6.0"),
                ("3.15", "5.2"),
                ("3.15", "6.0"),
            ]
            for mode in (0, 1)
        ],
        "examples-matrix.json": [
            f"python-{py}/django-{dj}"
            for py, dj in [
                ("3.12", "4.2"),
                ("3.12", "5.2"),
                ("3.12", "6.0"),
                ("3.13", "4.2"),
                ("3.13", "5.2"),
                ("3.13", "6.0"),
                ("3.14", "5.2"),
                ("3.14", "6.0"),
                ("3.15", "5.2"),
                ("3.15", "6.0"),
            ]
        ],
        "dependency-floors.json": [
            "crispy-2.0/bootstrap5-2023.10/django-4.2",
            "crispy-2.0/bootstrap5-2023.10/django-6.0",
            "pydantic-2.2.1",
            "independent-schema",
        ],
        "browser-package.json": ["javascript", "fragments", "browser-validator", "browser-all", "wheel", "sdist"],
        "local-checks.json": ["lint", "format", "whitespace", "review"],
    }
    for name, ids in cases.items():
        entries = []
        for id_ in ids:
            item = {
                **copy.deepcopy(verification),
                "id": id_,
                "env": {
                    "PYTHONPATH": "",
                    "PYTEST_ADDOPTS": None,
                    "PYTEST_PLUGINS": None,
                    "NODE_OPTIONS": None,
                    "npm_config_script_shell": None,
                },
                "versions": {"python": "3.12.1"},
            }
            if name in {"core-matrix.json", "examples-matrix.json"}:
                parts = id_.split("/")
                item["versions"] = {"python": parts[0][7:] + ".1", "django": parts[1][7:] + ".1"}
                item["argv"] = ["pytest", "tests", "-n", "4"]
                if name == "core-matrix.json":
                    item.update(
                        reinstalled=True,
                        import_origin="/environment/lib/site-packages/crud_views/__init__.py",
                        install_paths={"purelib": "/environment/lib/site-packages"},
                    )
                    item["env"]["CV_ACCESS_RECORD_REQUESTS"] = parts[2][-1]
                    item["argv"] = ["pytest", "tests", "-n", "auto"]
                    item["argv"] += (
                        [
                            "--cov",
                            "--cov-report=term-missing",
                            f"--cov-report=xml:coverage-py{parts[0][7:]}-dj{parts[1][7:]}.xml",
                        ]
                        if parts[2][-1] == "0"
                        else ["--no-cov"]
                    )
                    item["argv"] += ["-n", "4"]
                else:
                    item["cwd"] = "examples/bootstrap5"
                    item["argv"] = ["pytest", "-n", "4"]
            elif id_.startswith("crispy-"):
                item["versions"].update(
                    {
                        "django-crispy-forms": "2.0",
                        "crispy-bootstrap5": "2023.10",
                        "django": id_.rsplit("django-", 1)[1] + ".1",
                    }
                )
                tree = sonar.ast.parse((root / "noxfile.py").read_text())
                constants = {
                    node.targets[0].id: sonar.ast.literal_eval(node.value)
                    for node in tree.body
                    if isinstance(node, sonar.ast.Assign)
                    and isinstance(node.targets[0], sonar.ast.Name)
                    and node.targets[0].id in {"CRISPY_FLOOR_TESTS", "CRISPY_FLOOR_DESELECT"}
                }
                item["argv"] = ["pytest", *constants["CRISPY_FLOOR_TESTS"], *constants["CRISPY_FLOOR_DESELECT"]]
            elif id_ == "pydantic-2.2.1":
                item["versions"].update({"pydantic": "2.2.1", "django": "5.2.1"})
                tree = sonar.ast.parse((root / "noxfile.py").read_text())
                selection = next(
                    sonar.ast.literal_eval(node.value)
                    for node in tree.body
                    if isinstance(node, sonar.ast.Assign)
                    and isinstance(node.targets[0], sonar.ast.Name)
                    and node.targets[0].id == "MANAGE_REPORT_TESTS"
                )
                item["argv"] = ["pytest", *selection]
            else:
                item["argv"] = {
                    "independent-schema": ["python3", "tests/check_manage_schema.py", "/tmp/export"],
                    "javascript": ["npm", "test"],
                    "fragments": ["npm", "run", "test:integration"],
                    "browser-validator": ["node", "--test", "tests/browser/experimental-navigation.test.cjs"],
                    "browser-all": [
                        "node",
                        "tests/browser/experimental-navigation.cjs",
                        "--case",
                        "all",
                        "--output",
                        "/tmp/cv-navigation-0659/report.json",
                    ],
                    "wheel": [".venv/bin/nox", "-s", "package"],
                    "sdist": [".venv/bin/nox", "-s", "package"],
                    "lint": [".venv/bin/ruff", "check", "source.py"],
                    "format": [".venv/bin/ruff", "format", "--check", "source.py"],
                    "whitespace": plan34_command("whitespace", root),
                    "review": ["local-review"],
                }[id_]
            if id_ in {"lint", "format", "whitespace"}:
                item["final_diff"] = sonar.final_diff_scope(item, root, root)
                if id_ == "lint":
                    item["argv"] = [".venv/bin/ruff", "check", "--", *item["final_diff"]["python_paths"]]
                elif id_ == "format":
                    item["argv"] = [".venv/bin/ruff", "format", "--check", "--", *item["final_diff"]["python_paths"]]
            if id_ == "review":
                item["acceptance"] = accepted_review(root, verification["implementation_revision"])
            if id_ in {"wheel", "sdist"}:
                item["artifacts"] = [
                    write(root / ("package.whl" if id_ == "wheel" else "package.tar.gz"), {"built": True})
                ]
            item["required_inputs"] = sorted(sonar.required_inputs(name, root, root))
            item["input_hashes"] = {
                path: sonar.digest(root / path) if (root / path).is_file() else None for path in item["required_inputs"]
            }
            bind_observation(item)
            entries.append(item)
        write(root / "evidence" / name, {"project": sonar.PROJECT, "verification": entries})


def bind_observation(item):
    observed = {
        key: item.get(key)
        for key in ("argv", "cwd", "versions", "env", "reinstalled", "import_origin", "install_paths", "count")
    }
    output = item.pop("_run_output", "actual run output\n")
    if "final_diff" in item and "implementation_baseline=" not in output:
        scope = item["final_diff"]
        output += (
            f"implementation_baseline={scope['baseline_revision']} reviewed_revision={scope['reviewed_revision']}\n"
        )
        output += "".join(f"python_path={path}\n" for path in scope["python_paths"])
    output += json.dumps({"observation": observed}, sort_keys=True) + "\n"
    item["log"] = {"output": output, "sha256": sonar.hashlib.sha256(output.encode()).hexdigest()}


def plan34_command(kind, root):
    plan = (sonar.PHASE / "06.59-34-PLAN.md").read_text()
    commands = [
        sonar.shlex.split(text)
        for text in sonar.re.findall(r"<automated>(.*?)</automated>", plan, sonar.re.S)
        if text.startswith("bash -c")
    ]
    command = commands[kind == "whitespace"]
    return [*command[:4], str(root / "evidence/implementation-baseline.json"), str(root / "06.59-PLAN-INDEX.json")]


INVALID_OPERATIONS = [
    ("core-keyword", "core-matrix.json", 0, ["pytest", "tests", "-k", "test_one_case"]),
    ("core-marker", "core-matrix.json", 0, ["pytest", "tests", "-m", "one_marker"]),
    ("core-deselect", "core-matrix.json", 0, ["pytest", "tests", "--deselect", "tests/test1/test_delete.py"]),
    ("core-ignore", "core-matrix.json", 0, ["pytest", "tests", "--ignore", "tests/test1/test_delete.py"]),
    ("core-collect", "core-matrix.json", 0, ["pytest", "tests", "--collect-only"]),
    ("core-addopts", "core-matrix.json", 0, None),
    ("core-cwd", "core-matrix.json", 0, None),
    ("examples-target", "examples-matrix.json", 0, ["pytest", "test_unrelated.py"]),
    ("crispy-marker", "dependency-floors.json", 0, ["-m", "one_marker"]),
    ("pydantic-collect", "dependency-floors.json", 2, ["--collect-only"]),
    ("javascript-echo", "browser-package.json", 0, ["echo", "npm", "test"]),
    ("fragments-filter", "browser-package.json", 1, ["npm", "run", "test:integration", "--", "-t", "only-one"]),
    (
        "validator-filter",
        "browser-package.json",
        2,
        ["node", "--test", "--test-name-pattern=only-one", "tests/browser/experimental-navigation.test.cjs"],
    ),
    (
        "browser-override",
        "browser-package.json",
        3,
        ["node", "tests/browser/experimental-navigation.cjs", "--case", "all", "--case", "smoke"],
    ),
    ("schema-echo", "dependency-floors.json", 3, ["echo", "tests/check_manage_schema.py"]),
    ("package-echo", "browser-package.json", 4, ["echo", "-s", "package"]),
    ("lint-unrelated", "local-checks.json", 0, ["ruff", "check", "unrelated.py"]),
    ("format-unrelated", "local-checks.json", 1, ["ruff", "format", "--check", "unrelated.py"]),
    ("whitespace-no-range", "local-checks.json", 2, ["git", "diff", "--check"]),
]


@pytest.mark.parametrize("case,role,offset,argv", INVALID_OPERATIONS, ids=[row[0] for row in INVALID_OPERATIONS])
def test_operation_followup_rejects_all_review_probes(evidence, case, role, offset, argv):
    root, _, _, _, _, record = evidence
    final_receipts(root, record["verification"][0])
    item = sonar.read(root / "evidence" / role)["verification"][offset]
    if case == "core-addopts":
        item["env"]["PYTEST_ADDOPTS"] = "--collect-only"
    elif case == "core-cwd":
        item["cwd"] = "examples/bootstrap5"
    elif case.startswith(("crispy-", "pydantic-")):
        item["argv"].extend(argv)
    else:
        item["argv"] = argv
    bind_observation(item)
    with pytest.raises(ValueError):
        sonar.check_observation(item["id"], item, role, root, root)


@pytest.mark.parametrize(
    "extra",
    [
        ["-konly_one"],
        ["-monly_one"],
        ["--deselect=tests/test1/test_delete.py"],
        ["--ignore=tests/test1/test_delete.py"],
        ["--co"],
        ["--collectonly"],
        ["--lf"],
        ["-c", "other.ini"],
        ["-p", "other_plugin"],
        ["-o", "addopts=-kone"],
        ["--override-ini=addopts=--collect-only"],
        ["--rootdir=/other"],
        ["--pyargs"],
    ],
)
def test_operation_followup_rejects_equivalent_pytest_narrowing(evidence, extra):
    root, _, _, _, _, record = evidence
    final_receipts(root, record["verification"][0])
    item = sonar.read(root / "evidence/core-matrix.json")["verification"][0]
    item["argv"].extend(extra)
    bind_observation(item)
    with pytest.raises(ValueError):
        sonar.check_observation(item["id"], item, "core-matrix.json", root, root)


@pytest.mark.parametrize(
    "case",
    [
        "missing-addopts",
        "plugin-env",
        "missing-node-env",
        "npm-script",
        "vitest-config",
        "browser-output",
        "bash-script",
        "bash-args",
        "diff-scope",
        "diff-range",
    ],
)
def test_operation_followup_rejects_environment_and_scope_overrides(evidence, case):
    root, _, _, _, _, record = evidence
    final_receipts(root, record["verification"][0])
    role, offset = ("core-matrix.json", 0) if case in {"missing-addopts", "plugin-env"} else ("browser-package.json", 0)
    if case == "browser-output":
        offset = 3
    elif case.startswith(("bash-", "diff-")):
        role, offset = "local-checks.json", 2
    item = sonar.read(root / "evidence" / role)["verification"][offset]
    if case == "missing-addopts":
        item["env"].pop("PYTEST_ADDOPTS")
    elif case == "plugin-env":
        item["env"]["PYTEST_PLUGINS"] = "other_plugin"
    elif case == "missing-node-env":
        item["env"].pop("NODE_OPTIONS")
    elif case == "npm-script":
        package = sonar.read(root / "package.json")
        package["scripts"]["test"] = "echo vitest run"
        write(root / "package.json", package)
    elif case == "vitest-config":
        (root / "vitest.config.js").write_text("export default {test:{include:['one.test.js']}}")
    elif case == "browser-output":
        item["argv"] = item["argv"][:-2]
    elif case == "bash-script":
        item["argv"][2] += "\ntrue"
    elif case == "bash-args":
        item["argv"][5] = "other-index.json"
    elif case == "diff-scope":
        item["final_diff"]["owned_paths"] = []
    else:
        item["final_diff"]["baseline_revision"] = "f" * 40
    bind_observation(item)
    with pytest.raises(ValueError):
        sonar.check_observation(item["id"], item, role, root, root)


@pytest.mark.parametrize(
    "case,role,offset",
    [
        ("core-coverage", "core-matrix.json", 0),
        ("core-module", "core-matrix.json", 1),
        ("examples", "examples-matrix.json", 0),
        ("crispy", "dependency-floors.json", 0),
        ("pydantic", "dependency-floors.json", 2),
        ("schema", "dependency-floors.json", 3),
        ("npm", "browser-package.json", 0),
        ("node", "browser-package.json", 2),
        ("browser-output-order", "browser-package.json", 3),
        ("package-module", "browser-package.json", 4),
        ("ruff-module", "local-checks.json", 0),
    ],
)
def test_operation_followup_accepts_actual_command_families(evidence, case, role, offset):
    root, _, _, _, _, record = evidence
    final_receipts(root, record["verification"][0])
    item = sonar.read(root / "evidence" / role)["verification"][offset]
    if case == "core-coverage":
        item["argv"] = [
            "/environment/bin/pytest",
            "tests",
            "-n",
            "auto",
            "--cov",
            "--cov-report=term-missing",
            "--cov-report=xml:coverage-py3.12-dj4.2.xml",
            "-n",
            "4",
        ]
    elif case == "core-module":
        item["argv"] = ["/environment/bin/python3.12", "-m", "pytest", "tests", "-n", "auto", "--no-cov", "-n4"]
        item["env"]["PYTEST_ADDOPTS"] = "--strict-markers -ra"
    elif case in {"examples", "crispy", "pydantic"}:
        item["argv"][0] = "/environment/bin/pytest"
        item["argv"].extend(["-n", "auto", "-n", "4", "-q"])
    elif case == "schema":
        item["argv"][0] = "/usr/bin/python3.12"
    elif case in {"npm", "node"}:
        item["argv"][0] = "/usr/bin/" + case
    elif case == "browser-output-order":
        item["argv"][2:] = ["--output", "/tmp/browser.json", "--case", "all"]
    elif case == "package-module":
        item["argv"] = ["/environment/bin/python3.13", "-m", "nox", "-s", "package"]
    else:
        item["argv"] = ["/environment/bin/python3", "-m", "ruff", *item["argv"][1:]]
    bind_observation(item)
    sonar.check_observation(item["id"], item, role, root, root)


def test_operation_followup_runs_exact_required_plan34_scripts(evidence):
    root, _, _, _, _, record = evidence
    final_receipts(root, record["verification"][0])
    binary = root / ".venv/bin/ruff"
    binary.parent.mkdir(parents=True)
    binary.symlink_to(sonar.ROOT / ".venv/bin/ruff")
    entries = sonar.read(root / "evidence/local-checks.json")["verification"]
    for kind, offsets in (("lint", [0, 1]), ("whitespace", [2])):
        argv = plan34_command(kind, root)
        result = subprocess.run(argv, cwd=root, text=True, capture_output=True, check=True)
        for offset in offsets:
            item = entries[offset]
            item.update(argv=argv, _run_output=result.stdout + result.stderr)
            bind_observation(item)
            sonar.check_observation(item["id"], item, "local-checks.json", root, root)


@pytest.mark.parametrize(
    "case",
    [
        "omitted",
        "disabled",
        "appended-disable",
        "inherited-disable",
        "source-equals",
        "source-split",
        "inherited-source",
        "missing-term",
        "missing-xml",
        "wrong-xml",
        "empty-report",
        "duplicate-term",
        "duplicate-xml",
        "append",
        "branch",
        "duplicate-source",
        "threshold",
        "mode1-omitted",
        "mode1-enabled",
        "mode1-inherited-only",
    ],
)
def test_coverage_followup_rejects_mode_contract_overrides(evidence, case):
    root, _, _, _, _, record = evidence
    final_receipts(root, record["verification"][0])
    entries = sonar.read(root / "evidence/core-matrix.json")["verification"]
    item = entries[case.startswith("mode1-")]
    if case in {"omitted", "mode1-omitted", "mode1-inherited-only"}:
        item["argv"] = ["pytest", "tests"]
        if case == "mode1-inherited-only":
            item["env"]["PYTEST_ADDOPTS"] = "--no-cov"
    elif case == "disabled":
        item["argv"] = ["pytest", "tests", "--no-cov"]
    elif case == "mode1-enabled":
        item["argv"] = entries[0]["argv"]
    elif case == "inherited-disable":
        item["env"]["PYTEST_ADDOPTS"] = "--no-cov"
    elif case == "inherited-source":
        item["env"]["PYTEST_ADDOPTS"] = "--cov=unrelated"
    elif case in {"source-equals", "source-split"}:
        position = item["argv"].index("--cov")
        item["argv"][position : position + 1] = (
            ["--cov=unrelated"] if case == "source-equals" else ["--cov", "unrelated"]
        )
    elif case in {"missing-term", "missing-xml", "wrong-xml"}:
        value = "--cov-report=term-missing" if case == "missing-term" else "--cov-report=xml:coverage-py3.12-dj4.2.xml"
        position = item["argv"].index(value)
        if case == "wrong-xml":
            item["argv"][position] = "--cov-report=xml:coverage-py3.13-dj4.2.xml"
        else:
            item["argv"].pop(position)
    else:
        item["argv"].append(
            {
                "appended-disable": "--no-cov",
                "empty-report": "--cov-report=",
                "duplicate-term": "--cov-report=term-missing:skip-covered",
                "duplicate-xml": "--cov-report=xml:other.xml",
                "append": "--cov-append",
                "branch": "--cov-branch",
                "duplicate-source": "--cov",
                "threshold": "--cov-fail-under=0",
            }[case]
        )
    bind_observation(item)
    with pytest.raises(ValueError):
        sonar.check_observation(item["id"], item, "core-matrix.json", root, root)


@pytest.mark.parametrize("case", ["python-module", "split-reports", "inherited-reports", "mode1-inherited-coverage"])
def test_coverage_followup_accepts_actual_modes_and_effective_options(evidence, case):
    root, _, _, _, _, record = evidence
    final_receipts(root, record["verification"][0])
    entries = sonar.read(root / "evidence/core-matrix.json")["verification"]
    item = entries[case.startswith("mode1-")]
    if case == "python-module":
        item["argv"] = ["/environment/bin/python3.12", "-m", "pytest", *item["argv"][1:], "-vv"]
    elif case == "split-reports":
        item["argv"] = [
            "pytest",
            "tests",
            "--cov",
            "--cov-report",
            "xml:coverage-py3.12-dj4.2.xml",
            "--cov-report",
            "term-missing",
            "-n",
            "auto",
            "-n4",
            "-q",
        ]
    elif case == "inherited-reports":
        item["argv"] = ["pytest", "tests", "--cov", "-n", "4"]
        item["env"]["PYTEST_ADDOPTS"] = "--cov-report term-missing --cov-report=xml:coverage-py3.12-dj4.2.xml"
    else:
        item["env"]["PYTEST_ADDOPTS"] = "--cov=crud_views --cov-report=term-missing --strict-markers"
    bind_observation(item)
    sonar.check_observation(item["id"], item, "core-matrix.json", root, root)


def accepted_review(root, sha):
    report = write(root / "review-report.json", {"status": "accepted", "blockers": []})
    return write(
        root / "review-acceptance.json",
        {
            "project": sonar.PROJECT,
            "status": "accepted",
            "blockers": [],
            "reviewed_head": sha,
            "scope_hashes": {
                path: sonar.digest(root / path) if (root / path).is_file() else None
                for path in sonar.required_inputs("local-checks.json", root, root)
            },
            "reports": [report],
        },
    )


@pytest.mark.parametrize("bad", ["python", "django", "recorder", "operation", "floor", "floor-operation", "origin"])
def test_review_repair_rejects_relabelled_runs(evidence, bad):
    root, _, _, _, _, record = evidence
    final_receipts(root, record["verification"][0])
    path = root / "evidence" / ("dependency-floors.json" if bad.startswith("floor") else "core-matrix.json")
    data = sonar.read(path)
    item = data["verification"][0]
    if bad in {"python", "django"}:
        item["versions"][bad] = "0.0"
    elif bad == "recorder":
        item["env"] = {"CV_ACCESS_RECORD_REQUESTS": "1"}
    elif bad == "operation":
        item["argv"] = ["python", "-c", "print('unrelated')"]
    elif bad == "floor":
        item["versions"]["django-crispy-forms"] = "99.0"
    elif bad == "floor-operation":
        item["argv"] = ["pytest", "test_unrelated.py"]
    else:
        item["import_origin"] = str(root / "src/site-packages/crud_views/__init__.py")
    bind_observation(item)
    write(path, data)
    with pytest.raises(ValueError):
        sonar.final_checks(root, root)


def test_review_repair_rejects_omitted_changed_source(evidence):
    root, _, _, _, _, record = evidence
    final_receipts(root, record["verification"][0])
    for path in (root / "evidence").glob("*.json"):
        data = sonar.read(path)
        for item in data.get("verification", []):
            item["input_hashes"].pop("source.py", None)
        write(path, data)
    (root / "source.py").write_text("changed after final verification\n")
    with pytest.raises(ValueError):
        sonar.final_checks(root, root)


@pytest.mark.parametrize("bad", ["log", "blocker", "head", "scope"])
def test_review_repair_rejects_unaccepted_review(evidence, bad):
    root, _, _, _, _, _ = evidence
    _, publication, _ = remote_fixture(evidence)
    report = sonar.read(root / "review-acceptance.json")
    if bad == "log":
        publication["review_refs"] = [{"path": "run.log", "sha256": sonar.digest(root / "run.log")}]
    else:
        if bad == "blocker":
            report.update(status="issues_found", blockers=["unresolved"])
        elif bad == "head":
            report["reviewed_head"] = "f" * 40
        else:
            report["scope_hashes"].pop("source.py")
        publication["review_refs"] = [write(root / "bad-review.json", report)]
    with pytest.raises((ValueError, subprocess.CalledProcessError)):
        sonar.check_publication(publication, root)


def test_review_repair_retains_later_discovered_resolved_keys(evidence):
    root, snapshot, research, index, capture, record = evidence
    later = copy.deepcopy(capture)
    new = {**snapshot["main"]["inventory"]["issues"][0], "key": "new-on-owned-file"}
    later["scopes"]["main"]["issues"] = collection([*snapshot["main"]["inventory"]["issues"], new])
    later["scopes"]["main"]["tracked"] = [later["scopes"]["main"]["issues"]]
    merged = sonar.expanded_capture(snapshot, research, capture, [later], root)
    later["scopes"]["main"]["issues"] = collection([])
    later["scopes"]["main"]["tracked"] = [collection([*snapshot["main"]["inventory"]["issues"], new])]
    merged = sonar.expanded_capture(snapshot, research, merged, [later], root)
    assert set(sonar.inventory(snapshot, merged, index)[0]) == {"main-one", "new-on-owned-file"}
    extra = {**copy.deepcopy(record["findings"][0]), "key": new["key"], "canonical_key": new["key"]}
    record["findings"].append(extra)
    assert len(sonar.check_local(record, snapshot, merged, index, root)) == 2


def test_review_repair_collector_queries_new_key_after_resolution(evidence):
    root, snapshot, research, index, capture, _ = evidence
    new = {**snapshot["main"]["inventory"]["issues"][0], "key": "discovered", "status": "RESOLVED"}
    capture["scopes"]["main"]["issues"] = collection([*snapshot["main"]["inventory"]["issues"], new])
    capture["scopes"]["main"]["tracked"] = [capture["scopes"]["main"]["issues"]]
    prior = sonar.expanded_capture(snapshot, research, capture, [], root)
    calls = []

    def fetch(endpoint, **params):
        calls.append((endpoint, params))
        if endpoint == "project_analyses/search":
            data = {"analyses": [snapshot["main"]["analysis"]]}
        elif endpoint == "project_pull_requests/list":
            data = {"pullRequests": []}
        elif endpoint == "issues/search":
            data = collection([*snapshot["main"]["inventory"]["issues"], new] if "issues" in params else [])["pages"][
                0
            ]["data"]
        elif endpoint == "hotspots/search":
            data = collection([], "hotspots")["pages"][0]["data"]
        else:
            data = {"receipt": endpoint}
        return {"status": 200, "url": sonar.API + endpoint, "data": data}

    latest = sonar.collect(snapshot, research, fetch, root=root, prior=prior)
    assert set(sonar.inventory(snapshot, latest, index)[0]) == {"main-one", "discovered"}
    assert any("discovered" in params.get("issues", "") and "resolved" not in params for _, params in calls)
    assert (
        next(row for row in latest["discovered"] if row["issue"]["key"] == "discovered")["first_seen"]
        == prior["captured_at"]
    )


def test_review_repair_cli_discovery_to_terminal_aggregate(evidence):
    root, snapshot, research, _, capture, record = evidence
    _, publication, remote = remote_fixture(evidence)
    write(root / "06.59-SONAR-SNAPSHOT.json", snapshot)
    write(root / "06.59-RESEARCH-INVENTORY.json", research)
    original = (root / "evidence/implementation-baseline.json").read_bytes()
    new = {**snapshot["main"]["inventory"]["issues"][0], "key": "discovered"}
    later = copy.deepcopy(capture)
    later["scopes"]["main"]["issues"] = collection([*snapshot["main"]["inventory"]["issues"], new])
    later["scopes"]["main"]["tracked"] = [later["scopes"]["main"]["issues"]]
    later = sonar.expanded_capture(snapshot, research, capture, [later], root)
    write(root / "later.json", later)
    record["findings"].append(
        {**copy.deepcopy(record["findings"][0]), "key": "discovered", "canonical_key": "discovered"}
    )
    write(root / "record.json", record)
    assert sonar.main(["check", "--stage", "local", "--record", str(root / "record.json")], root, root) == 1
    extra = ["--capture", str(root / "later.json")]
    assert sonar.main(["check", "--stage", "local", "--record", str(root / "record.json"), *extra], root, root) == 0
    final_receipts(root, record["verification"][0])
    live = copy.deepcopy(later)
    live["scopes"]["main"]["issues"] = collection([])
    closed = [
        {**issue, "status": "RESOLVED", "resolution": "FIXED"}
        for issue in [snapshot["main"]["inventory"]["issues"][0], new]
    ]
    live["scopes"]["main"]["tracked"] = [collection(closed)]
    write(root / "evidence/final-sonar.json", live)
    write(root / "evidence/publication.json", publication)
    write(root / "evidence/remote-dispositions.json", remote)
    output = root / "terminal.json"
    assert sonar.main(["aggregate", "--stage", "remote", "--output", str(output), *extra], root, root) == 0
    assert {row["key"] for row in sonar.read(output)["findings"]} == {"main-one", "discovered"}
    assert (
        sonar.main(
            [
                "gate",
                "--receipt",
                str(root / "evidence/final-sonar.json"),
                "--publication",
                str(root / "evidence/publication.json"),
                *extra,
            ],
            root,
            root,
        )
        == 0
    )
    assert (root / "evidence/implementation-baseline.json").read_bytes() == original
    write(root / "06.59-LEDGER.json", sonar.read(output))
    completion = root / "06.59-COMPLETION.md"
    completion.write_text(f"06.59-LEDGER.json analysis-one {capture['local_head']}")
    roadmap = root / "ROADMAP.md"
    roadmap.write_text("### Phase 7: Theme stability\nRequires [completion](06.59-COMPLETION.md)\n")
    sonar.handoff(completion, roadmap, root, root)


def test_review_repair_deleted_inputs_and_metadata_review_reuse(evidence):
    root, _, _, _, _, record = evidence
    sha = record["verification"][0]["implementation_revision"]
    ref = accepted_review(root, sha)
    (root / "metadata.md").write_text("planning only\n")
    subprocess.run(["git", "-C", str(root), "add", "metadata.md"], check=True)
    subprocess.run(
        [
            "git",
            "-C",
            str(root),
            "-c",
            "user.name=Evidence",
            "-c",
            "user.email=evidence@example.test",
            "-c",
            "core.hooksPath=/dev/null",
            "commit",
            "-qm",
            "metadata",
        ],
        check=True,
    )
    sonar.check_review(sonar.read(root / ref["path"]), sonar.git("rev-parse", "HEAD", root=root), root, root)
    (root / "source.py").unlink()
    final_receipts(root, record["verification"][0])
    assert len(sonar.final_checks(root, root)) == 5
    (root / "source.py").write_text("restored after run")
    with pytest.raises(ValueError, match="stale deletion"):
        sonar.final_checks(root, root)


@pytest.mark.parametrize("bad", ["log-binding", "declared-scope", "new-config", "review-report"])
def test_review_repair_rejects_stale_bindings(evidence, bad):
    root, _, _, _, _, record = evidence
    final_receipts(root, record["verification"][0])
    path = root / "evidence/core-matrix.json"
    data = sonar.read(path)
    if bad == "log-binding":
        data["verification"][0]["versions"]["python"] = "3.13.1"
    elif bad == "declared-scope":
        data["verification"][0]["required_inputs"].remove("source.py")
    elif bad == "new-config":
        (root / "noxfile.py").write_text("changed config\n")
        subprocess.run(["git", "-C", str(root), "add", "noxfile.py"], check=True)
    else:
        (root / "review-report.json").write_text("changed review\n")
    write(path, data)
    with pytest.raises(ValueError):
        sonar.final_checks(root, root)


@pytest.mark.parametrize(
    ("classification", "status", "resolution", "with_receipt", "accepted"),
    [
        ("nonactionable-local", "CLOSED", "FIXED", False, True),
        ("nonactionable-local", "RESOLVED", "FIXED", False, True),
        ("nonactionable-local", "OPEN", "FIXED", False, False),
        ("nonactionable-local", "RESOLVED", "WONTFIX", False, False),
        ("fixed-local", "RESOLVED", "WONTFIX", True, False),
        ("fixed-local", "OPEN", "FIXED", False, False),
    ],
)
def test_terminal_fixed_capture_preserves_local_classification(
    evidence, classification, status, resolution, with_receipt, accepted
):
    root, snapshot, research, index, capture, record = evidence
    auth, publication, remote = remote_fixture(evidence)
    record["findings"][0]["classification"] = classification
    write(root / "record.json", record)
    final_receipts(root, record["verification"][0])
    if with_receipt:
        auth["issues"][0]["transition"] = "wontfix"
        auth["issues"][0]["raw_issue"]["transitions"] = ["wontfix"]
        packet = sonar.read(root / "packet.json")
        packet["issues"][0]["transition"] = "wontfix"
        auth["packet"] = write(root / "packet.json", packet)
        auth["approval"]["packet_sha256"] = auth["packet"]["sha256"]
        remote["authorization"] = publication["authorization"] = write(root / "authorization.json", auth)
        remote["issues"][0]["transition"] = "wontfix"
        remote["issues"][0]["read_back"]["resolution"] = "WONTFIX"
    if not with_receipt:
        # No exception action exists or is needed for an analyzer-FIXED key.
        packet = sonar.read(root / "packet.json")
        packet["issues"] = []
        auth["packet"] = write(root / "packet.json", packet)
        auth["approval"]["packet_sha256"] = auth["packet"]["sha256"]
        auth["issues"] = []
        remote["authorization"] = write(root / "authorization.json", auth)
        publication["authorization"] = remote["authorization"]
        remote["issues"] = []
    live = {**snapshot["main"]["inventory"]["issues"][0], "status": status, "resolution": resolution}
    if with_receipt:
        live = remote["issues"][0]["read_back"]
    capture["scopes"]["main"]["issues"] = collection([])
    capture["scopes"]["main"]["tracked"] = [collection([live])]
    write(root / "06.59-RESEARCH-INVENTORY.json", research)
    write(root / "evidence/publication.json", publication)
    write(root / "evidence/remote-dispositions.json", remote)
    write(root / "evidence/final-sonar.json", capture)
    if accepted:
        terminal = sonar.aggregate(snapshot, capture, index, root, root, "remote")
        assert terminal["terminal"] is True
        assert terminal["findings"][0]["classification"] == classification
        assert not sonar.check_remote_write(remote, root)
    else:
        with pytest.raises(ValueError):
            sonar.aggregate(snapshot, capture, index, root, root, "remote")


def test_aggregate_is_deterministic_and_remote_handoff_requires_live_closure(evidence):
    root, snapshot, research, index, capture, record = evidence
    _, publication, remote = remote_fixture(evidence)
    write(root / "record.json", record)
    final_receipts(root, record["verification"][0])
    first = sonar.aggregate(snapshot, capture, index, root, root)
    record["verification"].reverse()
    write(root / "record.json", record)
    assert sonar.aggregate(snapshot, capture, index, root, root) == first
    write(root / "06.59-SONAR-SNAPSHOT.json", snapshot)
    write(root / "06.59-RESEARCH-INVENTORY.json", research)
    write(root / "06.59-PLAN-INDEX.json", index)
    write(root / "evidence/implementation-baseline.json", capture)
    write(root / "evidence/publication.json", publication)
    write(root / "evidence/remote-dispositions.json", remote)
    write(root / "evidence/final-sonar.json", capture)
    with pytest.raises(ValueError, match="terminal analysis"):
        sonar.aggregate(snapshot, capture, index, root, root, "remote")
    live = copy.deepcopy(capture)
    closed = {**snapshot["main"]["inventory"]["issues"][0], "status": "RESOLVED", "resolution": "FIXED"}
    live["scopes"]["main"]["issues"] = collection([])
    live["scopes"]["main"]["tracked"] = [collection([closed])]
    write(root / "evidence/final-sonar.json", live)
    terminal = sonar.aggregate(snapshot, capture, index, root, root, "remote")
    assert terminal["terminal"] is True
    write(root / "06.59-LEDGER.json", terminal)
    completion = root / "06.59-COMPLETION.md"
    completion.write_text(f"06.59-LEDGER.json {terminal['analysis']['key']} {terminal['analysis']['revision']}")
    roadmap = root / "ROADMAP.md"
    roadmap.write_text("### Phase 7: Theme stability\nRequires [completion](06.59-COMPLETION.md)\n")
    sonar.handoff(completion, roadmap, root, root)
    roadmap.write_text("### Phase 7: Theme stability\nNo evidence\n")
    with pytest.raises(ValueError, match="prerequisite"):
        sonar.handoff(completion, roadmap, root, root)


@pytest.mark.parametrize("bad", ["matrix-mode", "floor", "browser", "package", "review", "stale", "zero", "origin"])
def test_final_aggregate_rejects_missing_or_stale_acceptance(evidence, bad):
    root, snapshot, _, index, capture, record = evidence
    write(root / "record.json", record)
    final_receipts(root, record["verification"][0])
    name = {
        "matrix-mode": "core-matrix.json",
        "floor": "dependency-floors.json",
        "browser": "browser-package.json",
        "package": "browser-package.json",
        "review": "local-checks.json",
    }.get(bad, "core-matrix.json")
    path = root / "evidence" / name
    data = sonar.read(path)
    if bad == "stale":
        data["verification"][0]["input_hashes"]["source.py"] = "stale"
    elif bad == "zero":
        data["verification"][0]["count"] = 0
    elif bad == "origin":
        data["verification"][0]["import_origin"] = "/checkout/src/crud_views/__init__.py"
    else:
        data["verification"].pop()
    write(path, data)
    with pytest.raises(ValueError):
        sonar.aggregate(snapshot, capture, index, root, root)


def test_unknown_new_pr_correspondence_is_not_silently_dropped(evidence):
    _, snapshot, research, _, capture, _ = evidence
    issue = copy.deepcopy(snapshot["main"]["inventory"]["issues"][0])
    issue["key"] = "pr-new"
    capture["scopes"]["pr:500"] = {"issues": collection([issue])}
    assert sonar.capture_aliases(capture, snapshot, research) == [
        {"scope": "pr:500", "key": "pr-new", "canonical_key": "main-one"}
    ]
    issue["message"] = "untriaged"
    with pytest.raises(ValueError, match="unresolved new PR"):
        sonar.capture_aliases(capture, snapshot, research)


def test_input_order_cannot_choose_between_distinct_findings(evidence):
    root, snapshot, _, index, capture, record = evidence
    second_issue = copy.deepcopy(snapshot["main"]["inventory"]["issues"][0])
    second_issue["key"] = "main-two"
    second_row = copy.deepcopy(record["findings"][0])
    second_row.update(key="main-two", canonical_key="main-two", rationale="Different reason")
    snapshot["main"]["inventory"]["issues"].append(second_issue)
    record["findings"].append(second_row)
    forward = sonar.check_local(record, snapshot, capture, index, root)
    snapshot["main"]["inventory"]["issues"].reverse()
    record["findings"].reverse()
    assert sonar.check_local(record, snapshot, capture, index, root) == forward
    assert forward[1]["rationale"] == "Different reason"
