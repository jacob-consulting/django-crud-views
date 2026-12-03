"""Local operator CLI contracts. Every write and repository lives under tmp_path."""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "superpowers/prompts/acme-example-sync/drift.py"


@pytest.fixture
def drift():
    spec = importlib.util.spec_from_file_location("acme_drift", SOURCE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def repos(tmp_path, drift):
    result = {}
    for theme in drift.THEMES:
        repo = tmp_path / theme
        (repo / "example").mkdir(parents=True)
        (repo / "example" / "model.py").write_text(f"theme = {theme!r}\n")
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        subprocess.run(["git", "-C", str(repo), "add", "example"], check=True)
        subprocess.run(
            [
                "git",
                "-C",
                str(repo),
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.invalid",
                "commit",
                "-qm",
                "temporary fixture",
            ],
            check=True,
        )
        result[theme] = repo
    return result


def invoke(drift, monkeypatch, repos, command, destination):
    argv = ["drift.py", command, "--baseline", str(destination)]
    for theme, repo in repos.items():
        argv.extend([f"--{theme}", str(repo)])
    monkeypatch.setattr(sys, "argv", argv)
    return drift.main()


@pytest.mark.parametrize("selection", ["absolute", "relative", "parent", "symlink"])
def test_operator_selected_destinations(drift, repos, tmp_path, monkeypatch, capsys, selection):
    """Parent components and symlinks are selected output, not untrusted web input."""
    work = tmp_path / "work"
    work.mkdir()
    monkeypatch.chdir(work)
    outside = tmp_path / "untouched.txt"
    outside.write_bytes(b"outside bytes\x00\xff")
    target = tmp_path / "chosen.json"
    if selection == "absolute":
        destination = target
    elif selection == "relative":
        destination = Path("chosen.json")
        target = work / destination
    elif selection == "parent":
        destination = Path("../chosen.json")
    else:
        target.write_text("old operator-authorized destination")
        destination = work / "chosen-link.json"
        destination.symlink_to(target)
    assert invoke(drift, monkeypatch, repos, "accept", destination) == 0
    data = json.loads(target.read_text())
    assert data["written"] == drift.datetime.date.today().isoformat()
    assert set(data["commits"]) == set(drift.THEMES)
    assert data["paths"] == {
        "example/model.py": {theme: drift.snapshot(repo)["example/model.py"] for theme, repo in repos.items()}
    }
    assert "1 paths, 0 identical in all three, 1 accepted as different." in capsys.readouterr().out
    accepted = target.read_bytes()
    assert invoke(drift, monkeypatch, repos, "report", destination) == 0
    assert target.read_bytes() == accepted
    assert outside.read_bytes() == b"outside bytes\x00\xff"
    assert "0 path(s) changed since the baseline" in capsys.readouterr().out
    if selection == "symlink":
        assert destination.is_symlink()


def test_failed_destination_preserves_existing_files(drift, repos, tmp_path, monkeypatch):
    outside = tmp_path / "untouched.json"
    outside.write_bytes(b"unchanged")
    with pytest.raises(FileNotFoundError):
        invoke(drift, monkeypatch, repos, "accept", tmp_path / "missing" / "baseline.json")
    assert not (tmp_path / "missing").exists()
    assert outside.read_bytes() == b"unchanged"


def test_filesystem_permission_error_propagates_after_reads(drift, monkeypatch, tmp_path):
    destination = tmp_path / "chosen.json"
    destination.write_bytes(b"old bytes")
    repos = {theme: tmp_path / theme for theme in drift.THEMES}
    calls = []

    def snapshot(repo):
        calls.append(("snapshot", repo))
        return {}

    def git(repo, *args):
        calls.append(("git", repo, args))
        return "head\n"

    def deny(path, text):
        assert path == destination
        raise PermissionError("fixture filesystem denial")

    monkeypatch.setattr(drift, "snapshot", snapshot)
    monkeypatch.setattr(drift, "git", git)
    monkeypatch.setattr(Path, "write_text", deny)
    with pytest.raises(PermissionError, match="fixture filesystem denial"):
        drift.accept(repos, destination)
    assert calls == [("snapshot", repo) for repo in repos.values()] + [
        ("git", repo, ("rev-parse", "HEAD")) for repo in repos.values()
    ]
    assert destination.read_bytes() == b"old bytes"


@pytest.mark.parametrize(
    "before,after,available,description",
    [
        ("before", None, True, "deleted"),
        (None, "after", True, "new file      git -C /temporary/tabler show after"),
        ("before", "after", True, "modified      git -C /temporary/tabler diff before after"),
        ("before", "after", False, "modified; the baseline blob before is not in this clone (git fetch --unshallow)"),
    ],
)
@pytest.mark.parametrize("commit_available", [True, False])
def test_report_path_exact_output_and_read_order(
    drift, monkeypatch, capsys, before, after, available, description, commit_available
):
    repos = {theme: Path("/temporary") / theme for theme in drift.THEMES}
    calls = []

    def has_object(repo, name):
        calls.append(("object", repo, name))
        return commit_available if name.endswith("^{commit}") else available

    def git(repo, *args):
        calls.append(("git", repo, args))
        return "abc123\ndef456\n"

    monkeypatch.setattr(drift, "has_object", has_object)
    monkeypatch.setattr(drift, "git", git)
    drift.report_path(
        repos,
        {"commits": {"tabler": "base"}},
        ("tabler",),
        ("coreui", "adminlte"),
        "example/app/models.py",
        {"tabler": before},
        {"tabler": after, "coreui": "same", "adminlte": None},
    )
    expected = f"\n  example/app/models.py   [app python]\n    tabler: {description}\n"
    if commit_available:
        expected += "        in abc123\n        in def456\n"
    expected += "    coreui: as at the baseline\n    adminlte: absent\n"
    assert capsys.readouterr().out == expected
    expected_calls = []
    if before is not None and after is not None:
        expected_calls.append(("object", repos["tabler"], before))
    expected_calls.append(("object", repos["tabler"], "base^{commit}"))
    if commit_available:
        expected_calls.append(
            ("git", repos["tabler"], ("log", "--format=%h", "base..HEAD", "--", "example/app/models.py"))
        )
    assert calls == expected_calls


def test_report_grouping_sorted_paths_convergence_and_exit(drift, monkeypatch, capsys):
    repos = {theme: Path("/temporary") / theme for theme in drift.THEMES}
    old = {
        "example/app/z.py": dict.fromkeys(drift.THEMES, "old"),
        "example/app/a.py": dict.fromkeys(drift.THEMES, "old"),
        "example/app/same.py": dict.fromkeys(drift.THEMES, "old"),
        "example/app/accepted.py": {theme: theme for theme in drift.THEMES},
    }
    now = {theme: {path: blobs[theme] for path, blobs in old.items()} for theme in drift.THEMES}
    for theme in drift.THEMES:
        now[theme]["example/app/same.py"] = "converged"
    now["tabler"]["example/app/z.py"] = "z"
    now["tabler"]["example/app/a.py"] = "a"
    calls = []
    monkeypatch.setattr(drift, "snapshot", lambda repo: now[repo.name])
    monkeypatch.setattr(drift, "commits_since", lambda repo, base: calls.append((repo, base)))

    def git(repo, *args):
        return {
            ("rev-parse", "--short", "HEAD"): "head\n",
            ("status", "--porcelain", "--", "example"): "dirty\n",
            ("rev-parse", "--abbrev-ref", "HEAD"): "branch\n",
        }[args]

    monkeypatch.setattr(drift, "git", git)
    rendered = []
    monkeypatch.setattr(drift, "report_path", lambda *args: rendered.append(args))
    baseline = {"paths": old, "written": "2026-01-01", "commits": dict.fromkeys(drift.THEMES, "base1234")}
    assert drift.report(repos, baseline) == 1
    output = capsys.readouterr().out
    expected = "Baseline written 2026-01-01.\n"
    for theme, repo in repos.items():
        expected += (
            f"  {theme:9} {repo}  branch at head, baseline base123 (uncommitted changes under example/: not counted)\n"
        )
    expected += (
        "\n2 path(s) changed since the baseline and differ between the repos; "
        "1 changed and are now identical in all three.\n"
        "\n== changed in: tabler   unchanged in: coreui, adminlte   (2 path(s))\n"
        "\n== changed and now identical in all three (nothing to port)\n  example/app/same.py\n"
    )
    assert output == expected
    assert calls == [(repo, "base1234") for repo in repos.values()]
    assert [args[4] for args in rendered] == ["example/app/a.py", "example/app/z.py"]
    assert all(args[2] == ("tabler",) for args in rendered)
    assert all(args[3] == ["coreui", "adminlte"] for args in rendered)


def test_report_missing_baseline_rejects_without_write(drift, repos, tmp_path, monkeypatch):
    destination = tmp_path / "missing.json"
    with pytest.raises(SystemExit, match="no baseline at"):
        invoke(drift, monkeypatch, repos, "report", destination)
    assert not destination.exists()
