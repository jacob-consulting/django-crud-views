"""Phase 06.59 evidence checks. Standard library only; remote operations are GET-only.

Paths in records are repository-relative; CLI paths are relative to the caller.
Task records contain owner_task, findings and verification. Each finding retains
scope/key, canonical_key, aliases, baseline_revision, source {path, range, sha256},
classification, rationale, behavior_boundary, evidence_refs, implementation_revision
and remote_status. Verification entries contain argv, cwd, versions, exit_code,
count, log (path + sha256), input_hashes and implementation_revision.

Later acceptance receipts use the same verification shape. Remote receipt schemas
are checked explicitly below and exercised by the adjacent synthetic tests. This
tool validates evidence; it never grants authority or performs a Sonar transition.
"""

import argparse
import ast
import copy
import hashlib
import json
import re
import shlex
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

PHASE = Path(__file__).resolve().parent
ROOT = PHASE.parents[2]
PROJECT = "jacob-consulting_django-crud-views"
API = "https://sonarcloud.io/api/"
SHA = re.compile(r"[0-9a-f]{40}")
FINAL_RECEIPTS = (
    "core-matrix.json",
    "examples-matrix.json",
    "dependency-floors.json",
    "browser-package.json",
    "local-checks.json",
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    value = json.loads(Path(path).read_text())
    require(isinstance(value, dict) and value, f"empty/non-object evidence: {path}")
    return value


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def file_path(name, root=ROOT):
    require(isinstance(name, str) and name.strip(), "missing file path")
    path = (root / name).resolve()
    require(path.is_relative_to(root.resolve()), f"path outside repository: {name}")
    require(path.is_file(), f"missing file: {name}")
    return path


def git(*args, root=ROOT):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def revision(value, root=ROOT):
    require(isinstance(value, str) and SHA.fullmatch(value), "missing/invalid revision")
    require(git("rev-parse", "--verify", value + "^{commit}", root=root) == value, "unknown revision")
    subprocess.run(["git", "-C", str(root), "merge-base", "--is-ancestor", value, "HEAD"], check=True)


def date(value):
    require(isinstance(value, str) and value, "missing timestamp")
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(result.tzinfo is not None, "timestamp needs timezone")
    return result


def unique(rows, key, label):
    require(isinstance(rows, list), f"missing {label}")
    result = {}
    for row in rows:
        require(isinstance(row, dict), f"invalid {label} row")
        identity = key(row)
        require(identity and identity not in result, f"duplicate/empty {label}: {identity}")
        result[identity] = row
    return result


def get(endpoint, **params):
    url = API + endpoint + "?" + urlencode(params)
    request = Request(url, headers={"Accept": "application/json"}, method="GET")
    with urlopen(request, timeout=45) as response:
        return {"url": url, "status": response.status, "data": json.load(response)}


def pages(fetch, endpoint, field, params):
    """Keep every raw page and require exact totals, including complete zero scopes."""
    receipts, rows, expected = [], [], None
    for page in range(1, 1001):
        receipt = fetch(endpoint, **params, p=page, ps=100)
        require(receipt.get("status") == 200, "unsuccessful GET")
        data = receipt["data"]
        paging = data.get("paging", {})
        total, size = paging.get("total"), paging.get("pageSize")
        require(type(total) is int and total >= 0 and size == 100, "invalid paging metadata")
        require(paging.get("pageIndex") == page, "wrong page index")
        require(expected is None or total == expected, "total changed during pagination")
        expected = total
        batch = data.get(field)
        require(isinstance(batch, list) and len(batch) == min(size, max(total - len(rows), 0)), "partial page")
        receipts.append(receipt)
        rows.extend(batch)
        unique(rows, lambda row: row.get("key"), field)
        if len(rows) == total:
            return {"total": total, "pages": receipts, field: rows}
    raise ValueError("pagination limit exceeded")


def validate_pages(collection, field):
    raw = iter(collection["pages"])
    rebuilt = pages(lambda *args, **kwargs: next(raw), "", field, {})
    require(next(raw, None) is None, "extra pages")
    require(rebuilt == collection, "collection differs from raw pages")


def normalized_path(issue):
    component = issue.get("component", "")
    require(component.startswith(PROJECT + ":"), "wrong issue project")
    path = component.split(":", 1)[1]
    # The single documented experimental-app move, not a general rename heuristic.
    path = path.replace("src/crud_views/experimental/", "src/crud_views_experimental/")
    path = path.replace(
        "src/crud_views/templates/crud_views/experimental/",
        "src/crud_views_experimental/templates/crud_views_experimental/",
    )
    path = path.replace(
        "src/crud_views/static/crud_views/experimental/", "src/crud_views_experimental/static/crud_views_experimental/"
    )
    path = path.replace(
        "src/crud_views/templatetags/crud_views_experimental_navigation.py",
        "src/crud_views_experimental/templatetags/crud_views_experimental_navigation.py",
    )
    return path


def correspondence(snapshot, research):
    main = unique(snapshot["main"]["inventory"]["issues"], lambda row: row["key"], "main keys")
    result = []
    resolution = research["pr424_ambiguity_resolution"]
    for pr, scope in snapshot["pull_requests"].items():
        mapping = unique(scope["main_match_candidates"], lambda row: row["pr_issue_key"], "PR candidates")
        for issue in scope["inventory"]["issues"]:
            candidates = mapping[issue["key"]]["candidate_main_keys"]
            if pr == "424" and issue["key"] == resolution["pr_key"]:
                require(resolution["main_key"] in candidates, "invalid resolved correspondence")
                require(
                    resolution["excluded_candidate"] in candidates and resolution["evidence"],
                    "missing rejected candidate",
                )
                candidates = [resolution["main_key"]]
            require(len(candidates) == 1 and candidates[0] in main, f"unresolved PR correspondence: {issue['key']}")
            result.append({"scope": "pr:" + pr, "key": issue["key"], "canonical_key": candidates[0]})
    unique(result, lambda row: (row["scope"], row["key"]), "aliases")
    return sorted(result, key=lambda row: (row["scope"], row["key"]))


def metadata(fetch, prs):
    analyses = fetch("project_analyses/search", project=PROJECT, ps=1)
    pulls = fetch("project_pull_requests/list", project=PROJECT)
    main = analyses["data"].get("analyses", [])
    require(analyses["status"] == pulls["status"] == 200 and main, "missing analysis metadata")
    available = unique(pulls["data"]["pullRequests"], lambda row: row["key"], "PR metadata")
    require(set(prs) <= available.keys(), "missing retained PR scope")
    return {"main": main[0], "pull_requests": {pr: available[pr] for pr in sorted(prs)}, "raw": [analyses, pulls]}


def capture_aliases(capture, snapshot, research):
    aliases = correspondence(snapshot, research)
    known = {(row["scope"], row["key"]) for row in aliases}
    main = {row["key"]: row for row in snapshot["main"]["inventory"]["issues"]}
    main.update({row["key"]: row for row in capture["scopes"]["main"]["issues"]["issues"]})
    main.update({row["issue"]["key"]: row["issue"] for row in capture.get("discovered", []) if row["scope"] == "main"})
    for scope, data in capture["scopes"].items():
        if scope == "main":
            continue
        for issue in data["issues"]["issues"] + [
            row["issue"] for row in capture.get("discovered", []) if row["scope"] == scope
        ]:
            if (scope, issue["key"]) in known:
                continue
            candidates = [
                key
                for key, row in main.items()
                if normalized_path(row) == normalized_path(issue)
                and all(row.get(field) == issue.get(field) for field in ("rule", "hash", "message"))
            ]
            require(len(candidates) == 1, f"unresolved new PR correspondence: {scope}/{issue['key']}")
            aliases.append({"scope": scope, "key": issue["key"], "canonical_key": candidates[0]})
            known.add((scope, issue["key"]))
    unique(aliases, lambda row: (row["scope"], row["key"]), "capture aliases")
    return sorted(aliases, key=lambda row: (row["scope"], row["key"]))


def collect(snapshot, research, fetch=get, publication=None, root=ROOT, prior=None):
    prs = set(snapshot["pull_requests"])
    if prior:
        prs.update(scope[3:] for scope in prior["scopes"] if scope.startswith("pr:"))
    if publication:
        prs.add(str(publication["pull_request"]))
    before = metadata(fetch, prs)
    scopes = {}
    for scope in ["main", *["pr:" + pr for pr in sorted(prs)]]:
        params = {} if scope == "main" else {"pullRequest": scope.split(":")[1]}
        issues = pages(fetch, "issues/search", "issues", {"componentKeys": PROJECT, "resolved": "false", **params})
        hotspots = pages(fetch, "hotspots/search", "hotspots", {"projectKey": PROJECT, **params})
        old = (
            snapshot["main"]
            if scope == "main"
            else snapshot["pull_requests"].get(scope[3:], {"inventory": {"issues": []}})
        )
        keys = sorted({row["key"] for row in old["inventory"]["issues"]} | {row["key"] for row in issues["issues"]})
        if prior:
            keys = sorted(
                set(keys) | {row["issue"]["key"] for row in prior.get("discovered", []) if row["scope"] == scope}
            )
        tracked = []
        for offset in range(0, len(keys), 100):
            batch = keys[offset : offset + 100]
            receipt = pages(
                fetch,
                "issues/search",
                "issues",
                {
                    "componentKeys": PROJECT,
                    "issues": ",".join(batch),
                    "additionalFields": "transitions,actions,comments",
                    **params,
                },
            )
            require(
                {row["key"] for row in receipt["issues"]} == set(batch), "unexplained disappearance of recorded key"
            )
            tracked.append(receipt)
        scopes[scope] = {"issues": issues, "hotspots": hotspots, "tracked": tracked}
        if scope != "main":
            scopes[scope]["gate"] = fetch("qualitygates/project_status", projectKey=PROJECT, **params)
    after = metadata(fetch, prs)
    require(before == after, "analysis changed during collection")
    gate = fetch("qualitygates/project_status", analysisId=before["main"]["key"])
    processing = fetch("ce/component", component=PROJECT)
    result = {
        "project": PROJECT,
        "captured_at": datetime.now(UTC).isoformat(),
        "local_head": git("rev-parse", "HEAD", root=root),
        "before": before,
        "after": after,
        "scopes": scopes,
        "aliases": correspondence(snapshot, research),
        "pr424_ambiguity_resolution": research["pr424_ambiguity_resolution"],
        "gate": gate,
        "processing": processing,
    }
    result["aliases"] = capture_aliases(result, snapshot, research)
    return expanded_capture(snapshot, research, prior, [result], root) if prior else result


def expanded_capture(snapshot, research, baseline, captures, root=ROOT):
    """Union explicitly supplied GET history; never rewrite the implementation baseline."""
    discovered = {}
    aliases = {}
    result = None
    for capture in ([baseline] if baseline else []) + captures:
        result = copy.deepcopy(capture)
        for row in capture.get("discovered", []):
            discovered.setdefault((row["scope"], row["issue"]["key"]), row)
        for scope, data in capture["scopes"].items():
            for batch in data["tracked"]:
                for issue in batch["issues"]:
                    identity = (scope, issue["key"])
                    old = discovered.get(identity)
                    if old:
                        require(
                            (old["issue"]["rule"], normalized_path(old["issue"]))
                            == (issue["rule"], normalized_path(issue)),
                            "changed discovered identity",
                        )
                    discovered.setdefault(
                        identity, {"scope": scope, "issue": issue, "first_seen": capture["captured_at"]}
                    )
        for alias in capture["aliases"]:
            identity = (alias["scope"], alias["key"])
            require(identity not in aliases or aliases[identity] == alias, "changed discovered alias")
            aliases[identity] = alias
        result["discovered"] = sorted(discovered.values(), key=lambda row: (row["scope"], row["issue"]["key"]))
        result["aliases"] = sorted(aliases.values(), key=lambda row: (row["scope"], row["key"]))
        validate_capture(result, snapshot, research, root)
    require(result is not None, "missing capture history")
    return result


def validate_capture(capture, snapshot, research, root=ROOT):
    require(capture.get("project") == PROJECT, "wrong capture project")
    date(capture["captured_at"])
    revision(capture["local_head"], root)
    require(capture["before"] == capture["after"], "analysis changed during collection")
    main = capture["before"]["main"]
    require(main.get("key") and SHA.fullmatch(main.get("revision", "")), "missing analysis identity")
    date(main["date"])
    expected = {"main", *["pr:" + pr for pr in snapshot["pull_requests"]]}
    expected.update(row["scope"] for row in capture.get("discovered", []))
    require(expected <= capture["scopes"].keys(), "missing scope")
    require(capture["aliases"] == capture_aliases(capture, snapshot, research), "changed/unresolved aliases")
    for scope, data in capture["scopes"].items():
        validate_pages(data["issues"], "issues")
        validate_pages(data["hotspots"], "hotspots")
        tracked = []
        for receipt in data["tracked"]:
            validate_pages(receipt, "issues")
            tracked.extend(receipt["issues"])
        by_key = unique(tracked, lambda row: row["key"], "tracked keys")
        old = (
            snapshot["main"]
            if scope == "main"
            else snapshot["pull_requests"].get(scope[3:], {"inventory": {"issues": []}})
        )
        expected_keys = {row["key"] for row in old["inventory"]["issues"] + data["issues"]["issues"]}
        for row in capture.get("discovered", []):
            date(row["first_seen"])
            if row["scope"] == scope:
                expected_keys.add(row["issue"]["key"])
        require(set(by_key) == expected_keys, "unexplained disappeared/extra key")
        for issue in tracked:
            normalized_path(issue)
        if scope != "main":
            pr = capture["before"]["pull_requests"][scope[3:]]
            require(pr["key"] == scope[3:] and SHA.fullmatch(pr["commit"]["sha"]), "wrong PR metadata")
            date(pr["analysisDate"])


def inventory(snapshot, capture, index):
    owners = {}
    tasks = {}
    for plan in index["plans"]:
        for task in plan["tasks"]:
            require(task["id"] not in tasks, "duplicate task owner")
            tasks[task["id"]] = task
            for path in task["finding_files"]:
                require(path not in owners, "duplicate source owner")
                owners[path] = task["id"]
    issues = unique(snapshot["main"]["inventory"]["issues"], lambda row: row["key"], "baseline keys")
    for issue in capture["scopes"]["main"]["issues"]["issues"] + [
        row["issue"] for row in capture.get("discovered", []) if row["scope"] == "main"
    ]:
        if issue["key"] in issues:
            old = issues[issue["key"]]
            require(
                (old["rule"], normalized_path(old)) == (issue["rule"], normalized_path(issue)), "changed key identity"
            )
        else:
            issues[issue["key"]] = issue
    for issue in issues.values():
        require(normalized_path(issue) in owners, f"new unowned finding: {issue['key']}")
    return issues, owners, tasks


def check_verification(receipts, root=ROOT):
    require(isinstance(receipts, list) and receipts, "missing verification")
    covered = set()
    for item in receipts:
        require(
            item.get("exit_code") == 0 and type(item.get("count")) is int and item["count"] > 0,
            "failed/zero verification",
        )
        require(
            isinstance(item.get("argv"), list) and item["argv"] and all(isinstance(s, str) and s for s in item["argv"]),
            "missing argv",
        )
        require(item.get("versions") and isinstance(item["versions"], dict), "missing tool versions")
        cwd = item.get("cwd")
        require(
            isinstance(cwd, str) and (root / cwd).resolve().is_relative_to(root.resolve()), "invalid verification cwd"
        )
        revision(item.get("implementation_revision"), root)
        inputs = item.get("input_hashes")
        require(isinstance(inputs, dict) and inputs, "missing input hashes")
        require(any("test" in Path(path).name for path in inputs), "missing test input hashes")
        for path, expected in inputs.items():
            if expected is None:
                candidate = (root / path).resolve()
                require(candidate.is_relative_to(root.resolve()) and not candidate.exists(), f"stale deletion: {path}")
            else:
                require(digest(file_path(path, root)) == expected, f"stale input: {path}")
            covered.add(path)
        log = item.get("log", {})
        if "output" in log:
            require(isinstance(log["output"], str) and log["output"].strip(), "empty verification log")
            require(hashlib.sha256(log["output"].encode()).hexdigest() == log.get("sha256"), "stale inline log")
        else:
            require(digest(file_path(log.get("path"), root)) == log.get("sha256"), "missing/stale verification log")
    return covered


def check_local(record, snapshot, capture, index, root=ROOT):
    require(isinstance(record, dict) and record.get("project") == PROJECT, "empty/wrong local record")
    issues, owners, tasks = inventory(snapshot, capture, index)
    owner = record.get("owner_task")
    require(owner in tasks and tasks[owner]["finding_files"], "unknown task owner")
    expected = {key for key, issue in issues.items() if owners[normalized_path(issue)] == owner}
    findings = unique(record.get("findings"), lambda row: row.get("canonical_key"), "canonical owners")
    require(findings and set(findings) == expected, "missing/extra assigned key")
    covered = check_verification(record.get("verification"), root)
    for key, row in findings.items():
        issue = issues[key]
        require(
            row.get("key") == key and row.get("scope") == "main" and row.get("owner_task") == owner,
            "wrong finding identity",
        )
        require(row.get("baseline_revision") == snapshot["main"]["analysis"]["revision"], "wrong baseline revision")
        require(row.get("rule") == issue["rule"], "wrong finding rule")
        aliases = [alias for alias in capture["aliases"] if alias["canonical_key"] == key]
        require(
            sorted(row.get("aliases", []), key=lambda a: (a["scope"], a["key"])) == aliases, "missing/colliding aliases"
        )
        require(row.get("classification") in {"fixed-local", "nonactionable-local"}, "invalid local classification")
        require(row.get("remote_status") == "pending", "local evidence cannot certify remote closure")
        for field in ("rationale", "behavior_boundary"):
            require(isinstance(row.get(field), str) and row[field].strip(), f"missing {field}")
        require(isinstance(row.get("evidence_refs"), list) and row["evidence_refs"], "missing per-key evidence")
        for ref in row["evidence_refs"]:
            evidence_path = ref.split("#", 1)[0]
            file_path(evidence_path, root)
            require(evidence_path in covered, "per-key evidence not covered by verification")
        revision(row.get("implementation_revision"), root)
        source = row.get("source", {})
        require(source.get("path") == normalized_path(issue), "wrong source path")
        require(source.get("range") == issue.get("textRange"), "lost baseline source range")
        require(source["path"] in covered, "source not covered by verification")
        require(source.get("sha256") == digest(file_path(source["path"], root)), "stale source hash")
    return sorted(findings.values(), key=lambda row: (row["scope"], row["key"]))


def bound_file(ref, root=ROOT):
    path = file_path(ref.get("path"), root)
    require(digest(path) == ref.get("sha256"), "stale/missing referenced evidence")
    return path


def required_inputs(role, root=ROOT, phase=PHASE):
    """Explicit phase run scopes, with tracked deletions and owned new files."""
    index = read(phase / "06.59-PLAN-INDEX.json")
    baseline = read(phase / "evidence/implementation-baseline.json")
    revision(baseline["local_head"], root)
    owned = {path for plan in index["plans"] for task in plan["tasks"] for path in task["finding_files"]}
    files = set(git("ls-files", "-z", root=root).split("\0"))
    files.update(git("ls-tree", "-r", "--name-only", "-z", baseline["local_head"], root=root).split("\0"))
    files.update(owned)
    prefixes = {
        "core-matrix.json": ("src/", "tests/"),
        "examples-matrix.json": ("src/", "examples/"),
        "dependency-floors.json": ("src/", "tests/", "docs/reference/"),
        "browser-package.json": ("src/", "tests/browser/", "tests/js/", "scripts/", "examples/"),
        "local-checks.json": ("src/", "tests/", "examples/", "scripts/", "superpowers/"),
    }[role]
    config = {
        "noxfile.py",
        "pyproject.toml",
        "uv.lock",
        "package.json",
        "package-lock.json",
        "vitest.config.js",
        "vitest.integration.config.js",
        "requirements/demo.txt",
    }
    # Nonstandard root paths in synthetic fixtures or explicitly assigned files remain covered.
    result = {
        path
        for path in files
        if path
        and (path.startswith(prefixes) or path in config or path in owned or Path(path).name.startswith("test_"))
    }
    if role == "local-checks.json":
        changed = set(
            git("diff", "--name-only", "--no-renames", baseline["local_head"], "HEAD", root=root).splitlines()
        )
        result = {
            path
            for path in result
            if path in owned or path in changed or path in config or ("/" not in path and path.startswith("test_"))
        }
        result.update(
            str(path.relative_to(root))
            for path in (phase / "sonar_reconcile.py", phase / "test_sonar_reconcile.py")
            if path.is_file()
        )
    require(result, "empty required input scope")
    return result


def check_review(record, expected_head, root=ROOT, phase=PHASE):
    require(record.get("project") == PROJECT and record.get("status") == "accepted", "review not accepted")
    require(record.get("blockers") == [], "unresolved review blockers")
    reviewed = record.get("reviewed_head")
    revision(reviewed, root)
    subprocess.run(["git", "-C", str(root), "merge-base", "--is-ancestor", reviewed, expected_head], check=True)
    scope = record.get("scope_hashes", {})
    require(required_inputs("local-checks.json", root, phase) <= scope.keys(), "incomplete review scope")
    for path, expected in scope.items():
        candidate = (root / path).resolve()
        require(candidate.is_relative_to(root.resolve()), "review path outside repository")
        require((digest(candidate) if candidate.is_file() else None) == expected, "changed review scope")
        # A later metadata-only commit is fine; a covered committed change is not.
        require(
            not git("diff", "--name-only", reviewed, expected_head, "--", path, root=root), "other-head review scope"
        )
    reports = record.get("reports")
    require(isinstance(reports, list) and reports, "missing review reports")
    for ref in reports:
        bound_file(ref, root)


def check_authorization(record, root=ROOT):
    require(record.get("project") == PROJECT, "wrong authorization project")
    identity = record.get("identity", {})
    require(identity.get("authenticated") is True and identity.get("login"), "missing authenticated identity")
    identity_response = read(bound_file(identity.get("receipt", {}), root))
    require(
        identity_response.get("login") == identity["login"] and identity_response.get("isLoggedIn") is True,
        "identity receipt mismatch",
    )
    packet = record.get("packet", {})
    packet_text = bound_file(packet, root).read_text()
    block = re.search(r"(?ms)^```json\s*\n(.*?)^```", packet_text)
    prepared = json.loads(block.group(1) if block else packet_text)
    purpose = record.get("purpose", "combined")
    require(purpose in {"combined", "sonar-dispositions"}, "unsupported authorization purpose")
    require(
        prepared.get("project") == PROJECT
        and (
            purpose == "sonar-dispositions" or (prepared.get("publish") is True and prepared.get("integrate") is True)
        ),
        "wrong publication packet",
    )
    approval = record.get("approval", {})
    require(
        approval.get("actor") and approval.get("packet_sha256") == packet["sha256"], "exact packet approval missing"
    )
    date(approval.get("at"))
    require(
        set(approval.get("actions", []))
        >= (
            {"sonar-dispositions"}
            if purpose == "sonar-dispositions"
            else {"sonar-dispositions", "publish", "integrate"}
        ),
        "publication/integration authority missing",
    )
    actions = unique(record.get("issues"), lambda row: (row.get("scope"), row.get("key")), "authorized actions")
    prepared_actions = unique(prepared.get("issues"), lambda row: (row.get("scope"), row.get("key")), "packet actions")
    require(set(actions) == set(prepared_actions), "actions differ from approved packet")
    for (scope, key), action in actions.items():
        require(
            all(action.get(field) == prepared_actions[(scope, key)].get(field) for field in ("transition", "comment")),
            "action/reason differs from approved packet",
        )
        require(scope and key and action.get("comment", "").strip(), "missing proposed per-key reason")
        require(action.get("identity") == identity["login"], "different issue-action identity")
        date(action.get("fetched_at"))
        raw = action.get("raw_issue", {})
        require(raw.get("key") == key and raw.get("project") == PROJECT, "wrong issue action target")
        require(
            action.get("transition") in raw.get("transitions", []) and "comment" in raw.get("actions", []),
            "issue-level permission absent",
        )
        require(action["transition"] in {"falsepositive", "wontfix", "accept"}, "unprepared transition")
    return actions


def publication_approval(record, mode, root):
    """New publication authority is independent of the later issue-action packet."""
    envelope = record.get("publication_approval", {})
    packet_ref = envelope.get("packet", {})
    packet = read(bound_file(packet_ref, root))
    approval = envelope.get("approval", {})
    expected_sha = record["main_sha"] if mode == "main-update" else record["head_sha"]
    require(
        packet.get("project") == PROJECT
        and packet.get("mode") == mode
        and packet.get("sha") == expected_sha
        and packet.get("merge_sha") == record["merge_sha"],
        "wrong publication approval target",
    )
    actions = {"publish-main"} if mode == "main-update" else {"publish", "integrate"}
    require(
        approval.get("actor")
        and approval.get("packet_sha256") == packet_ref["sha256"]
        and set(approval.get("actions", [])) >= actions,
        "exact publication authority missing",
    )
    if mode == "pr-merge":
        require(packet.get("publish") is True and packet.get("integrate") is True, "publication actions missing")
    bound_file(approval.get("evidence", {}), root)
    require(date(approval.get("at")) <= date(record.get("published_at")), "publication predates approval")


def check_main_update(record, root):
    """One direct-main update descending the factual original PR merge, without rewriting history."""
    main, merge = record["main_sha"], record["merge_sha"]
    require(main != merge, "main update must advance original merge")
    revision(main, root)
    revision(merge, root)
    base = record["github_pr"].get("base", {}).get("sha")
    revision(base, root)
    subprocess.run(["git", "-C", str(root), "merge-base", "--is-ancestor", base, merge], check=True)
    subprocess.run(["git", "-C", str(root), "merge-base", "--is-ancestor", merge, main], check=True)
    live = record["github_main"]
    require(
        live.get("html_url") == "https://github.com/jacob-consulting/django-crud-views/commit/" + main,
        "wrong main commit repository",
    )
    parents = git("rev-list", "--parents", "-n", "1", main, root=root).split()[1:]
    require([row.get("sha") for row in live.get("parents", [])] == parents and parents, "wrong main commit parents")
    compare = record.get("github_compare", {})
    require(
        compare.get("status") == "ahead"
        and compare.get("base_commit", {}).get("sha") == merge
        and compare.get("merge_base_commit", {}).get("sha") == merge,
        "main does not descend original merge",
    )
    commits = compare.get("commits", [])
    require(commits and commits[-1].get("sha") == main, "wrong compared main tip")
    # This reference preserves the actual earlier request, including an unknown timestamp.
    # It grants no new permission and makes no assertion about unknown historical chronology.
    bound_file(record.get("historical_authorization", {}), root)
    require(
        date(record.get("pr_published_at")) <= date(record["merged_at"]) <= date(record.get("published_at")),
        "invalid historical PR/publication chronology",
    )


def check_publication(record, root=ROOT):
    require(record.get("project") == PROJECT, "wrong publication project")
    mode = record.get("mode", "pr-merge")
    require(mode in {"pr-merge", "main-update"}, "unsupported publication mode")
    for field in ("head_sha", "merge_sha", "main_sha"):
        require(SHA.fullmatch(record.get(field, "")), f"invalid {field}")
    pr = record.get("github_pr", {})
    require(type(record.get("pull_request")) is int and record["pull_request"] > 0, "missing actual remediation PR")
    require(pr.get("number") == record["pull_request"] and pr.get("merged") is True, "missing merged PR receipt")
    require(pr.get("head", {}).get("sha") == record["head_sha"], "wrong PR head")
    require(pr.get("merge_commit_sha") == record["merge_sha"], "wrong merge identity")
    require(pr.get("base", {}).get("ref") == "main", "wrong PR target")
    expected_url = f"https://github.com/jacob-consulting/django-crud-views/pull/{record['pull_request']}"
    require(pr.get("html_url") == expected_url, "wrong repository PR")
    require(record.get("github_main", {}).get("sha") == record["main_sha"], "wrong integrated main")
    require(date(record.get("merged_at")) == date(pr.get("merged_at")), "wrong merge timestamp")
    if mode == "main-update":
        publication_approval(record, mode, root)
        check_main_update(record, root)
    else:
        require(
            record["main_sha"] == record["merge_sha"],
            "main advanced beyond reviewed merge; collect an explicit new publication",
        )
        require(date(record["merged_at"]) >= date(record.get("published_at")), "publication after merge")
        if "publication_approval" in record:
            publication_approval(record, mode, root)
        else:
            auth = read(bound_file(record.get("authorization", {}), root))
            check_authorization(auth, root)
            require(auth.get("purpose", "combined") == "combined", "publication authority missing")
            require(date(record["published_at"]) >= date(auth["approval"]["at"]), "publication predates approval")
    refs = record.get("review_refs")
    require(isinstance(refs, list) and refs, "missing review references")
    for ref in refs:
        check_review(
            read(bound_file(ref, root)),
            record["main_sha"] if mode == "main-update" else record["head_sha"],
            root,
            root / str(PHASE.relative_to(ROOT)) if root == ROOT else root,
        )


def check_remote_write(record, root=ROOT):
    require(record.get("project") == PROJECT, "wrong remote project")
    auth = read(bound_file(record.get("authorization", {}), root))
    proposed = check_authorization(auth, root)
    actual = unique(record.get("issues"), lambda row: (row.get("scope"), row.get("key")), "remote writes")
    require(set(actual) == set(proposed), "missing/unprepared remote action")
    for identity, row in actual.items():
        action = proposed[identity]
        require(row.get("transition") == action["transition"], "different applied transition")
        require(row.get("transition_receipt", {}).get("status") in (200, 204), "missing successful transition receipt")
        require(row["transition_receipt"].get("key") == row["key"], "transition belongs to another issue")
        require(date(row.get("at")) >= date(auth["approval"]["at"]), "transition before authorization")
        live = row.get("read_back", {})
        require(live.get("key") == row["key"] and live.get("project") == PROJECT, "wrong read-back key/project")
        resolution = "FALSE-POSITIVE" if action["transition"] == "falsepositive" else "WONTFIX"
        require(
            live.get("resolution") == resolution and live.get("status") in {"RESOLVED", "CLOSED"},
            "nonterminal/mismatched read-back status",
        )
        comments = live.get("comments", [])
        require(
            any(
                c.get("key") == row.get("comment_key")
                and c.get("markdown") == action["comment"]
                and c.get("login") == action["identity"]
                for c in comments
            ),
            "missing live per-key comment",
        )
    return actual


def check_gate_conditions(response, hotspots):
    require(response.get("status") == 200, "missing gate response")
    status = response.get("data", {}).get("projectStatus", {})
    require(status.get("status") == "OK" and status.get("ignoredConditions") is False, "quality gate not fully OK")
    conditions = unique(status.get("conditions"), lambda row: row.get("metricKey"), "gate conditions")
    require(conditions, "missing gate conditions")
    for condition in conditions.values():
        require(
            condition.get("status") == "OK"
            and condition.get("errorThreshold") is not None
            and condition.get("actualValue") is not None
            and condition.get("comparator") in {"GT", "LT"},
            "missing/failing condition",
        )
        actual, threshold = float(condition["actualValue"]), float(condition["errorThreshold"])
        require(
            actual <= threshold if condition["comparator"] == "GT" else actual >= threshold,
            "condition contradicts passing status",
        )
    for name in ("new_reliability_rating", "new_security_rating"):
        require(name in conditions and float(conditions[name]["actualValue"]) == 1, "missing/non-A rating")
    require(
        "new_security_hotspots_reviewed" in conditions
        and float(conditions["new_security_hotspots_reviewed"]["actualValue"]) == 100,
        "hotspot review missing",
    )
    for item in hotspots:
        require(
            item.get("status") == "REVIEWED" and item.get("resolution") in {"SAFE", "FIXED", "ACKNOWLEDGED"},
            "unreviewed hotspot",
        )


def gate(capture, publication, snapshot, research, root=ROOT, expected_keys=None):
    check_publication(publication, root)
    validate_capture(capture, snapshot, research, root)
    analysis = capture["before"]["main"]
    tracked = {row["key"] for batch in capture["scopes"]["main"]["tracked"] for row in batch["issues"]}
    if expected_keys is None:
        expected_keys = {row["key"] for row in snapshot["main"]["inventory"]["issues"]}
    require(tracked == expected_keys, "new/unexplained analysis keys")
    require(analysis["revision"] == publication["main_sha"], "wrong main analysis SHA")
    latest = publication["published_at"] if publication.get("mode") == "main-update" else publication["merged_at"]
    require(date(analysis["date"]) >= date(latest), "analysis predates publication")
    processing = capture.get("processing", {})
    require(processing.get("status") == 200, "missing processing receipt")
    ce = processing.get("data", {})
    current = ce.get("current", {})
    require(ce.get("queue") == [] and current.get("status") == "SUCCESS", "unfinished/failed processing")
    require(
        current.get("analysisId") == analysis["key"] and current.get("componentKey") == PROJECT,
        "processing identity mismatch",
    )
    response = capture.get("gate", {})
    require("analysisId=" + analysis["key"] in response.get("url", ""), "gate not analysis-bound")
    check_gate_conditions(response, capture["scopes"]["main"]["hotspots"]["hotspots"])
    pr = str(publication["pull_request"])
    pr_meta = capture["before"]["pull_requests"].get(pr, {})
    require(pr_meta.get("commit", {}).get("sha") == publication["head_sha"], "missing/wrong remediation PR analysis")
    pr_published = (
        publication["pr_published_at"] if publication.get("mode") == "main-update" else publication["published_at"]
    )
    require(date(pr_meta.get("analysisDate")) >= date(pr_published), "stale remediation PR analysis")
    pr_scope = capture["scopes"].get("pr:" + pr, {})
    pr_gate = pr_scope.get("gate", {})
    require(
        "pullRequest=" + pr in pr_gate.get("url", "") and "projectKey=" + PROJECT in pr_gate.get("url", ""),
        "gate not remediation-PR-bound",
    )
    check_gate_conditions(pr_gate, pr_scope["hotspots"]["hotspots"])
    return analysis


def final_checks(phase, root=ROOT):
    """Final plans supply named observations, each bound to real successful runs."""
    required = {
        "core-matrix.json": {
            f"python-{py}/django-{dj}/recorder-{mode}"
            for py in ("3.12", "3.13", "3.14", "3.15")
            for dj in ("4.2", "5.2", "6.0")
            for mode in (0, 1)
            if not (dj == "4.2" and py in ("3.14", "3.15"))
        },
        "examples-matrix.json": {
            f"python-{py}/django-{dj}"
            for py in ("3.12", "3.13", "3.14", "3.15")
            for dj in ("4.2", "5.2", "6.0")
            if not (dj == "4.2" and py in ("3.14", "3.15"))
        },
        "dependency-floors.json": {
            "crispy-2.0/bootstrap5-2023.10/django-4.2",
            "crispy-2.0/bootstrap5-2023.10/django-6.0",
            "pydantic-2.2.1",
            "independent-schema",
        },
        "browser-package.json": {"javascript", "fragments", "browser-validator", "browser-all", "wheel", "sdist"},
        "local-checks.json": {"lint", "format", "whitespace", "review"},
    }
    references = []
    for name in FINAL_RECEIPTS:
        path = phase / "evidence" / name
        record = read(path)
        require(record.get("project") == PROJECT, "wrong final receipt project")
        observations = unique(record.get("verification"), lambda row: row.get("id"), "final observations")
        require(required[name] <= observations.keys(), f"missing required observations: {name}")
        scope = required_inputs(name, root, phase)
        for id_, entry in observations.items():
            check_verification([entry], root)
            require(set(entry.get("required_inputs", [])) == scope, "wrong declared final input scope")
            require(scope <= entry["input_hashes"].keys(), "missing required final input coverage")
            check_observation(id_, entry, name, root, phase)
        references.append({"path": str(path.relative_to(root)), "sha256": digest(path)})
    return references


def runner_args(argv, name):
    """Only direct executables or Python's explicit module form, never shell wrappers."""
    require(isinstance(argv, list) and argv and all(isinstance(arg, str) and arg for arg in argv), "invalid command")
    executable = Path(argv[0]).name
    python = re.fullmatch(r"python(?:3(?:\.\d+)?)?", executable) is not None
    if name == "python":
        require(python, "wrong Python executable")
        return argv[1:]
    if python:
        require(name in {"pytest", "nox", "ruff"} and argv[1:3] == ["-m", name], "wrong Python module operation")
        return argv[3:]
    require(executable == name, f"wrong {name} executable")
    return argv[1:]


def pytest_selection(args, coverage=None):
    """Parse existing nox options, retaining coverage operations for core mode checks."""
    if coverage is None:
        coverage = []
    targets, deselected = [], []
    flags = {
        "-q",
        "-qq",
        "-v",
        "-vv",
        "-s",
        "--strict-markers",
        "--strict-config",
        "--no-cov",
        "--cov-append",
        "--cov-branch",
        "--disable-warnings",
        "--no-header",
        "--no-summary",
        "--reuse-db",
        "--create-db",
    }
    values = {
        "-n",
        "--numprocesses",
        "--dist",
        "--cov-report",
        "--junitxml",
        "--junit-xml",
        "--tb",
        "--color",
        "--capture",
        "--durations",
        "-r",
        "--deselect",
    }
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--":
            require(all(not value.startswith("-") for value in args[i + 1 :]), "invalid pytest targets")
            targets.extend(args[i + 1 :])
            break
        option, equals, value = arg.partition("=")
        if arg in flags:
            if arg in {"--no-cov", "--cov-append", "--cov-branch"}:
                coverage.append((arg, None))
            i += 1
            continue
        if arg == "--cov":
            source = None
            if i + 1 < len(args) and not args[i + 1].startswith("-"):
                i += 1
                source = args[i]
            coverage.append(("--cov", source))
        elif arg.startswith("--cov="):
            require(value and not value.startswith("-"), "invalid coverage source")
            coverage.append(("--cov", value))
        elif option in values or (arg.startswith(("-n", "-r")) and len(arg) > 2 and not arg.startswith("--")):
            if arg.startswith(("-n", "-r")) and len(arg) > 2 and not arg.startswith("--"):
                option, value = arg[:2], arg[2:]
            elif not equals:
                i += 1
                require(i < len(args), "missing pytest option value")
                value = args[i]
            require(value and not value.startswith("-"), "invalid pytest option value")
            if option in {"-n", "--numprocesses"}:
                require(value in {"auto", "logical"} or bool(re.fullmatch(r"[1-9]\d*", value)), "invalid workers")
            elif option == "--dist":
                require(value in {"load", "loadscope", "loadfile", "worksteal"}, "unsupported distribution mode")
            elif option == "--tb":
                require(value in {"auto", "long", "short", "line", "native", "no"}, "invalid traceback mode")
            elif option == "--color":
                require(value in {"yes", "no", "auto"}, "invalid color mode")
            elif option == "--capture":
                require(value in {"fd", "sys", "no", "tee-sys"}, "invalid capture mode")
            elif option == "--durations":
                require(value.isdigit(), "invalid duration count")
            elif option == "--deselect":
                deselected.append(value)
            elif option == "--cov-report":
                coverage.append((option, value))
        else:
            require(not arg.startswith("-"), f"unsupported/narrowing pytest option: {arg}")
            targets.append(arg)
        i += 1
    return targets, deselected


def check_pytest(entry, targets, deselected=()):
    env = entry.get("env", {})
    require({"PYTEST_ADDOPTS", "PYTEST_PLUGINS", "PYTHONPATH"} <= env.keys(), "missing effective pytest environment")
    require(env["PYTEST_PLUGINS"] in (None, ""), "inherited pytest plugins")
    inherited = env["PYTEST_ADDOPTS"]
    require(inherited is None or isinstance(inherited, str), "invalid inherited pytest options")
    inherited_coverage, command_coverage = [], []
    require(
        pytest_selection(shlex.split(inherited or ""), inherited_coverage) == ([], []), "inherited pytest selection"
    )
    selected, skipped = pytest_selection(runner_args(entry["argv"], "pytest"), command_coverage)
    require(selected == list(targets) and skipped == list(deselected), "wrong/narrowed pytest suite selection")
    return inherited_coverage, command_coverage


def final_diff_scope(entry, root, phase):
    """Recompute the exact selections made by Plan34's two immutable bash scripts."""
    baseline = read(phase / "evidence/implementation-baseline.json")["local_head"]
    reviewed = entry["implementation_revision"]
    revision(baseline, root)
    revision(reviewed, root)
    subprocess.run(["git", "-C", str(root), "merge-base", "--is-ancestor", baseline, reviewed], check=True)
    index = read(phase / "06.59-PLAN-INDEX.json")
    owned = sorted({path for plan in index["plans"] for task in plan["tasks"] for path in task["files_modified"]})
    require(owned, "empty owned final scope")

    def paths(*args):
        raw = subprocess.check_output(["git", "-C", str(root), *args])
        return set(filter(None, raw.decode().split("\0")))

    untracked = paths("ls-files", "--others", "-z", "--", *owned)
    selected = paths("diff", "--name-only", "-z", "--diff-filter=ACMR", baseline, reviewed, "--", "*.py")
    selected |= paths("diff", "--cached", "--name-only", "-z", "--diff-filter=ACMR", reviewed, "--", *owned)
    selected |= paths("diff", "--name-only", "-z", "--diff-filter=ACMR", reviewed, "--", *owned)
    selected |= untracked
    python_paths = sorted(path for path in selected if path.endswith(".py") and (root / path).is_file())
    require(python_paths, "empty final Python selection")
    return {
        "baseline_revision": baseline,
        "reviewed_revision": reviewed,
        "owned_paths": owned,
        "python_paths": python_paths,
        "untracked_paths": sorted(untracked),
    }


def check_final_diff(id_, entry, output, root, phase):
    scope = final_diff_scope(entry, root, phase)
    require(entry.get("final_diff") == scope, "wrong final diff scope")
    argv = entry["argv"]
    if Path(argv[0]).name == "bash":
        require(len(argv) == 6 and argv[1] == "-c" and argv[3] == "--", "wrong final bash invocation")
        expected = (
            "b82d5d13de636f64ed3a077b4e64d799db56aefd3e54ace7a838af0670f083a3"
            if id_ == "whitespace"
            else "442dab3e3e108d015aaf0caa9c0e6868a3eacdd11483804065bafcb8d9de31dd"
        )
        require(hashlib.sha256(argv[2].encode()).hexdigest() == expected, "changed Plan34 script")
        require(
            (root / argv[4]).resolve() == (phase / "evidence/implementation-baseline.json").resolve()
            and (root / argv[5]).resolve() == (phase / "06.59-PLAN-INDEX.json").resolve(),
            "wrong Plan34 arguments",
        )
        header = f"implementation_baseline={scope['baseline_revision']} reviewed_revision={scope['reviewed_revision']}"
        require(header in output.splitlines(), "missing actual final diff revision output")
        if id_ != "whitespace":
            actual = [line[len("python_path=") :] for line in output.splitlines() if line.startswith("python_path=")]
            require(actual == scope["python_paths"], "missing actual final Python selection output")
    else:
        require(id_ in {"lint", "format"}, "whitespace requires complete Plan34 multi-scope script")
        args = runner_args(argv, "ruff")
        prefix = ["check"] if id_ == "lint" else ["format", "--check"]
        require(args[: len(prefix)] == prefix, "wrong Ruff operation")
        remaining = args[len(prefix) :]
        if remaining[:1] == ["--"]:
            remaining = remaining[1:]
        require(remaining == scope["python_paths"], "wrong final Ruff targets")


def check_observation(id_, entry, role, root, phase):
    """Check actual commands/versions, not merely caller-assigned labels."""
    log = entry["log"]
    output = log["output"] if "output" in log else file_path(log["path"], root).read_text()
    observed = {
        key: entry.get(key)
        for key in ("argv", "cwd", "versions", "env", "reinstalled", "import_origin", "install_paths", "count")
    }
    require(
        any(line == json.dumps({"observation": observed}, sort_keys=True) for line in output.splitlines()),
        "run observation not bound to log",
    )
    argv = entry["argv"]
    versions = entry["versions"]

    require(entry["cwd"] == ("examples/bootstrap5" if role == "examples-matrix.json" else "."), "wrong operation cwd")

    if role in {"core-matrix.json", "examples-matrix.json"}:
        match = re.fullmatch(r"python-(3\.\d+)/django-(\d+\.\d+)(?:/recorder-([01]))?", id_)
        require(match is not None, "invalid matrix observation")
        py, dj, mode = match.groups()
        require(
            re.fullmatch(re.escape(py) + r"(?:\.\d+)?(?:[abrc].*)?", versions.get("python", "")) is not None,
            "wrong Python version",
        )
        require(
            re.fullmatch(re.escape(dj) + r"(?:\.\d+.*)?", versions.get("django", "")) is not None,
            "wrong Django version",
        )
        if role == "core-matrix.json":
            inherited_coverage, command_coverage = check_pytest(entry, ["tests"])
            if mode == "0":
                coverage = inherited_coverage + command_coverage
                reports = [value for option, value in coverage if option == "--cov-report"]
                require(
                    coverage.count(("--cov", None)) == 1
                    and len(coverage) == 3
                    and sorted(reports) == sorted(["term-missing", f"xml:coverage-py{py}-dj{dj}.xml"]),
                    "wrong configured-source core coverage/reports",
                )
            else:
                require(("--no-cov", None) in command_coverage, "recorder-1 requires explicit --no-cov")
            require(entry.get("env", {}).get("CV_ACCESS_RECORD_REQUESTS") == mode, "wrong recorder mode")
            origin = Path(entry.get("import_origin", "")).resolve()
            installs = entry.get("install_paths", {})
            require(
                entry.get("reinstalled") is True
                and entry.get("env", {}).get("PYTHONPATH") == ""
                and not origin.is_relative_to((root / "src").resolve())
                and any(
                    origin.is_relative_to(Path(installs[key]).resolve())
                    for key in ("purelib", "platlib")
                    if installs.get(key)
                ),
                "not freshly installed distribution",
            )
        else:
            check_pytest(entry, [])
    elif id_.startswith("crispy-"):
        require(
            versions.get("django-crispy-forms") == "2.0" and versions.get("crispy-bootstrap5") == "2023.10",
            "wrong crispy floor versions",
        )
        require(versions.get("django", "").startswith(id_.rsplit("django-", 1)[1] + "."), "wrong crispy Django")
        check_floor_selection(entry, "CRISPY_FLOOR_TESTS", root)
    elif id_ == "pydantic-2.2.1":
        require(
            versions.get("pydantic") == "2.2.1" and versions.get("django", "").startswith("5.2."),
            "wrong Pydantic floor",
        )
        check_floor_selection(entry, "MANAGE_REPORT_TESTS", root)
    else:
        if id_ in {"lint", "format", "whitespace"}:
            check_final_diff(id_, entry, output, root, phase)
        elif id_ == "independent-schema":
            args = runner_args(argv, "python")
            require(
                len(args) == 2 and args[0] == "tests/check_manage_schema.py" and not args[1].startswith("-"),
                "wrong schema export operation",
            )
        elif id_ in {"javascript", "fragments", "browser-validator", "browser-all"}:
            check_javascript(id_, entry, root)
        elif id_ in {"wheel", "sdist"}:
            require(runner_args(argv, "nox") == ["-s", "package"], "wrong package session")
        else:
            require(id_ == "review", "unknown final operation")
        if id_ == "review":
            check_review(
                read(bound_file(entry.get("acceptance", {}), root)), entry["implementation_revision"], root, phase
            )
        if id_ in {"wheel", "sdist"}:
            artifacts = entry.get("artifacts", [])
            suffix = ".whl" if id_ == "wheel" else ".tar.gz"
            require(any(str(bound_file(ref, root)).endswith(suffix) for ref in artifacts), "missing built archive")


def check_floor_selection(entry, suite, root):
    """Read only the existing literal nox selections; do not import/execute nox."""
    constants = {
        node.targets[0].id: ast.literal_eval(node.value)
        for node in ast.parse(file_path("noxfile.py", root).read_text()).body
        if isinstance(node, ast.Assign)
        and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id in {"CRISPY_FLOOR_TESTS", "CRISPY_FLOOR_DESELECT", "MANAGE_REPORT_TESTS"}
    }
    expected = constants["CRISPY_FLOOR_DESELECT"][1::2] if suite == "CRISPY_FLOOR_TESTS" else []
    check_pytest(entry, constants[suite], expected)


def check_javascript(id_, entry, root):
    env = entry.get("env", {})
    require("NODE_OPTIONS" in env and env["NODE_OPTIONS"] in (None, ""), "missing/overriding Node environment")
    if id_ in {"javascript", "fragments"}:
        require(
            "npm_config_script_shell" in env and env["npm_config_script_shell"] in (None, ""),
            "missing/overriding npm shell",
        )
        expected = ["test"] if id_ == "javascript" else ["run", "test:integration"]
        require(runner_args(entry["argv"], "npm") == expected, "wrong/filtered npm operation")
        scripts = read(file_path("package.json", root))["scripts"]
        require(
            scripts["test"] == "vitest run"
            and scripts["test:integration"] == "vitest run --config vitest.integration.config.js",
            "changed npm suite scripts",
        )
        for path, sha in (
            ("vitest.config.js", "b8a37f064ee7c4302b3e56a2cdefad1a3d8bbd78de5bc711d20c7aab0df76339"),
            ("vitest.integration.config.js", "b2c1ffab7fcf4420f51bb7750eeab0f858afe588ceb11c98aec6edfc42d33516"),
        ):
            require(digest(file_path(path, root)) == sha, "changed Vitest selection configuration")
    elif id_ == "browser-validator":
        require(
            runner_args(entry["argv"], "node") == ["--test", "tests/browser/experimental-navigation.test.cjs"],
            "wrong/filtered browser-validator operation",
        )
    else:
        args = runner_args(entry["argv"], "node")
        require(args[:1] == ["tests/browser/experimental-navigation.cjs"], "wrong browser runner")
        options = args[1:]
        require(len(options) == 4 and len(set(options[::2])) == 2, "missing/overriding browser options")
        pairs = dict(zip(options[::2], options[1::2], strict=True))
        require(
            set(pairs) == {"--case", "--output"}
            and pairs["--case"] == "all"
            and pairs["--output"]
            and not pairs["--output"].startswith("-"),
            "incomplete browser operation",
        )


def aggregate(snapshot, capture, index, phase=PHASE, root=ROOT, stage="local"):
    rows = []
    for plan in index["plans"]:
        for task in plan["tasks"]:
            if task["finding_files"]:
                rows.extend(check_local(read(file_path(task["record"], root)), snapshot, capture, index, root))
    canonical = unique(rows, lambda row: row["canonical_key"], "aggregate owners")
    issues, _, _ = inventory(snapshot, capture, index)
    require(set(canonical) == set(issues), "incomplete aggregate")
    final = final_checks(phase, root)
    result = {
        "project": PROJECT,
        "stage": stage,
        "findings": sorted(rows, key=lambda row: (row["scope"], row["key"])),
        "aliases": capture["aliases"],
        "final_receipts": final,
    }
    if stage == "remote":
        publication = read(phase / "evidence/publication.json")
        live = read(phase / "evidence/final-sonar.json")
        research = read(phase / "06.59-RESEARCH-INVENTORY.json")
        analysis = gate(live, publication, snapshot, research, root, set(issues))
        remote = check_remote_write(read(phase / "evidence/remote-dispositions.json"), root)
        current = unique(
            [row for receipt in live["scopes"]["main"]["tracked"] for row in receipt["issues"]],
            lambda row: row["key"],
            "live main keys",
        )
        require(set(current) == set(issues), "new/unexplained live finding")
        for key, finding in canonical.items():
            status = current[key]
            if finding["classification"] == "fixed-local":
                require(
                    status.get("status") in {"RESOLVED", "CLOSED"} and status.get("resolution") == "FIXED",
                    "fixed key lacks current terminal analysis evidence",
                )
            else:
                require(
                    ("main", key) in remote and remote[("main", key)]["read_back"] == status,
                    "missing current nonactionable receipt",
                )
        result["analysis"] = analysis
        result["terminal"] = True
    return result


def handoff(completion, roadmap, phase=PHASE, root=ROOT):
    snapshot, research, index = load_inputs(phase)
    baseline = read(phase / "evidence/implementation-baseline.json")
    baseline = expanded_capture(snapshot, research, baseline, [read(phase / "evidence/final-sonar.json")], root)
    expected = aggregate(snapshot, baseline, index, phase, root, "remote")
    ledger = read(phase / "06.59-LEDGER.json")
    require(ledger == expected, "terminal ledger stale or missing")
    path = file_path(str(completion), root)
    body = path.read_text()
    require(
        "06.59-LEDGER.json" in body
        and expected["analysis"]["key"] in body
        and expected["analysis"]["revision"] in body,
        "completion lacks exact gate/ledger identity",
    )
    roadmap_text = Path(roadmap).read_text()
    section = re.search(r"(?ms)^### Phase 7:.*?(?=^### |\Z)", roadmap_text)
    require(section is not None and path.name in section.group(), "Phase 7 prerequisite lacks exact completion link")


def write_new(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as output:
        json.dump(value, output, indent=2, sort_keys=True)
        output.write("\n")


def load_inputs(phase=PHASE):
    return (
        read(phase / "06.59-SONAR-SNAPSHOT.json"),
        read(phase / "06.59-RESEARCH-INVENTORY.json"),
        read(phase / "06.59-PLAN-INDEX.json"),
    )


def main(argv=None, phase=PHASE, root=ROOT):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    refresh = sub.add_parser("refresh")
    refresh.add_argument("--output", type=Path, required=True)
    refresh.add_argument("--publication", type=Path)
    check = sub.add_parser("check")
    check.add_argument("--record", type=Path, required=True)
    check.add_argument("--stage", choices=["local", "authorization", "remote-write", "publication"], required=True)
    combine = sub.add_parser("aggregate")
    combine.add_argument("--stage", choices=["local", "remote"], required=True)
    combine.add_argument("--output", type=Path, required=True)
    final_gate = sub.add_parser("gate")
    final_gate.add_argument("--receipt", type=Path, required=True)
    final_gate.add_argument("--publication", type=Path, required=True)
    for command in (refresh, check, combine, final_gate):
        command.add_argument(
            "--capture",
            type=Path,
            action="append",
            default=[],
            help="Previously recorded later capture; repeat in chronological order",
        )
    transfer = sub.add_parser("handoff")
    transfer.add_argument("--completion", type=Path, required=True)
    transfer.add_argument("--roadmap", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        snapshot, research, index = load_inputs(phase)
        capture = None
        if args.command in {"refresh", "check", "aggregate", "gate"}:
            baseline_path = phase / "evidence/implementation-baseline.json"
            if baseline_path.exists():
                capture = expanded_capture(
                    snapshot, research, read(baseline_path), [read(path) for path in args.capture], root
                )
        if args.command == "refresh":
            if args.output.exists():
                # The exact tracer command is repeatable without replacing history.
                validate_capture(read(args.output), snapshot, research, root)
                print("PASS retained immutable capture; use a new output path for a fresh GET")
                return 0
            capture = collect(
                snapshot,
                research,
                publication=read(args.publication) if args.publication else None,
                prior=capture,
                root=root,
            )
            validate_capture(capture, snapshot, research, root)
            write_new(args.output, capture)
            print(f"PASS complete capture: {args.output}")
        elif args.command == "gate":
            keys = set(inventory(snapshot, capture, index)[0]) if capture else None
            gate(read(args.receipt), read(args.publication), snapshot, research, root, expected_keys=keys)
            print("PASS revision-bound final gate")
        elif args.command == "handoff":
            handoff(args.completion, args.roadmap, phase, root)
            print("PASS terminal Phase 7 prerequisite")
        elif args.command == "aggregate":
            validate_capture(capture, snapshot, research, root)
            result = aggregate(snapshot, capture, index, phase, root, stage=args.stage)
            # The consolidated ledger is derived; immutable captures/task records are never overwritten here.
            args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
            print(f"PASS {args.stage} aggregation")
        elif args.stage == "local":
            validate_capture(capture, snapshot, research, root)
            rows = check_local(read(args.record), snapshot, capture, index, root)
            print(f"PASS {len(rows)} local findings; remote status pending")
        else:
            {
                "authorization": check_authorization,
                "publication": check_publication,
                "remote-write": check_remote_write,
            }[args.stage](read(args.record), root)
            print(f"PASS {args.stage} evidence")
        return 0
    except (ValueError, KeyError, TypeError, OSError, StopIteration, subprocess.CalledProcessError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
