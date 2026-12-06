"""Execute nox's wiring with a recording session; never install or launch nox."""

import json
import os
import platform
import re
import runpy
import subprocess
import sys
import sysconfig
import tomllib
from contextlib import contextmanager, suppress
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace

import django
import pytest
import yaml
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name
from packaging.version import Version

ROOT = Path(__file__).resolve().parents[2]


class SkippedSession(Exception):
    pass


def nox_namespace(monkeypatch, *, configurations=None, parametrizations=None):
    def session(**options):
        def decorate(function):
            if configurations is not None:
                configurations[function.__name__] = options
            return function

        return decorate

    def parametrize(*args):
        def decorate(function):
            if parametrizations is not None:
                parametrizations[function.__name__] = args
            return function

        return decorate

    monkeypatch.setitem(sys.modules, "nox", SimpleNamespace(session=session, parametrize=parametrize))
    return runpy.run_path(str(ROOT / "noxfile.py"))


def session_calls(monkeypatch, *, python="3.12", django="5.2", posargs=()):
    namespace = nox_namespace(monkeypatch)
    calls = []

    def record(kind):
        def invoke(*args, **kwargs):
            calls.append((kind, args, deepcopy(kwargs)))
            if kind == "skip":
                raise SkippedSession

        return invoke

    session = SimpleNamespace(
        python=python, posargs=posargs, install=record("install"), run=record("run"), skip=record("skip")
    )
    with suppress(SkippedSession):
        namespace["tests"](session, django)
    return calls


def examples_session(monkeypatch):
    namespace = nox_namespace(monkeypatch)
    calls = []
    diagnostics = []

    def install(*args, **kwargs):
        calls.append(("install", args, deepcopy(kwargs)))

    def run(*args, **kwargs):
        calls.append(("run", args, deepcopy(kwargs)))
        if args[0] == "python":
            diagnostics.append(
                subprocess.run(
                    [sys.executable, *args[1:]],
                    env={**os.environ, **kwargs.get("env", {})},
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                    check=True,
                    timeout=30,
                )
            )

    @contextmanager
    def chdir(path):
        calls.append(("chdir", (path,), {}))
        try:
            yield
        finally:
            calls.append(("chdir_exit", (path,), {}))

    def skip(reason):
        calls.append(("skip", (reason,), {}))
        raise SkippedSession

    session = SimpleNamespace(python="3.12", posargs=("-q",), install=install, run=run, chdir=chdir, skip=skip)
    return namespace["examples"], session, calls, diagnostics


@pytest.mark.parametrize("optimized", [False, True])
@pytest.mark.parametrize("matching", [True, False])
def test_examples_verify_resolved_series_before_pytest(monkeypatch, tmp_path, optimized, matching):
    # A caller's import override must affect neither the diagnostic nor the suite.
    (tmp_path / "django.py").write_text('raise RuntimeError("shadow Django must not be imported")\n')
    monkeypatch.setenv("PYTHONPATH", str(tmp_path))
    if optimized:
        monkeypatch.setenv("PYTHONOPTIMIZE", "1")
    else:
        monkeypatch.delenv("PYTHONOPTIMIZE", raising=False)
    installed_series = ".".join(map(str, django.VERSION[:2]))
    mismatch = "5.2" if installed_series != "5.2" else "6.1"
    requested = installed_series if matching else mismatch
    examples, session, calls, diagnostics = examples_session(monkeypatch)

    if matching:
        examples(session, requested)
        assert [kind for kind, _, _ in calls] == ["install", "install", "run", "chdir", "run", "chdir_exit"]
        assert calls[3] == ("chdir", ("./examples/bootstrap5",), {})
        assert calls[4] == ("run", ("pytest", *session.posargs), {"env": {"PYTHONPATH": ""}})
        assert calls[5] == ("chdir_exit", ("./examples/bootstrap5",), {})
        output = diagnostics[0].stdout
    else:
        with pytest.raises(subprocess.CalledProcessError) as failure:
            examples(session, requested)
        assert [kind for kind, _, _ in calls] == ["install", "install", "run"]
        assert f"installed Django {django.get_version()}" in failure.value.stderr
        assert f"requested series {requested}" in failure.value.stderr
        output = failure.value.stdout

    assert calls[0] == ("install", (f"django~={requested}.0",), {})
    assert calls[1] == ("install", ("--only-binary=lxml", ".[all,test,examples]", "-r", "requirements/demo.txt"), {})
    _, diagnostic, options = calls[2]
    assert diagnostic[:2] == ("python", "-c")
    assert len(diagnostic) == 4
    assert diagnostic[3] == requested
    assert options == {"env": {"PYTHONPATH": ""}}
    assert f"Python {platform.python_version()}" in output
    assert f"installed Django {django.get_version()}" in output
    assert f"requested series {requested}" in output


@pytest.mark.parametrize("python", ["3.14", "3.15"])
def test_examples_unsupported_django_skips_before_install(monkeypatch, python):
    examples, session, calls, diagnostics = examples_session(monkeypatch)
    session.python = python
    with pytest.raises(SkippedSession):
        examples(session, "4.2")
    assert calls == [("skip", (f"Django 4.2 does not support Python {python}",), {})]
    assert diagnostics == []


def assert_suite_contract(calls, *, python, django, posargs):
    assert [kind for kind, _, _ in calls] == ["install", "install", "run", "run", "run"]
    assert calls[0][1:] == ((f"django~={django}.0",), {})
    assert calls[1][1:] == (("--only-binary=lxml", ".[polymorphic,workflow,ordered,test]"), {})
    _, probe, probe_options = calls[2]
    _, normal, normal_options = calls[3]
    _, recorded, recorded_options = calls[4]
    assert probe[:2] == ("python", "-c")
    assert len(probe) == 3
    assert probe_options == {"env": {"PYTHONPATH": "", "CV_ACCESS_RECORD_REQUESTS": "0"}}
    assert normal_options == probe_options
    assert recorded_options == {"env": {"PYTHONPATH": "", "CV_ACCESS_RECORD_REQUESTS": "1"}}
    assert normal == (
        "pytest",
        "tests",
        "-n",
        "auto",
        "--cov",
        "--cov-report=term-missing",
        f"--cov-report=xml:coverage-py{python}-dj{django}.xml",
        *posargs,
    )
    assert recorded == ("pytest", "tests", "-n", "auto", "--no-cov", *posargs)


@pytest.mark.parametrize("python", ["3.12", "3.13", "3.14", "3.15"])
@pytest.mark.parametrize("django", ["4.2", "5.2", "6.0", "6.1"])
def test_nox_complete_off_on_runs_same_installed_origin(monkeypatch, python, django):
    # Neither an inherited source override nor inherited recording may leak into the normal run.
    monkeypatch.setenv("PYTHONPATH", "src:.")
    monkeypatch.setenv("CV_ACCESS_RECORD_REQUESTS", "1")
    posargs = ("--maxfail=3", "--durations=5")
    calls = session_calls(monkeypatch, python=python, django=django, posargs=posargs)
    if django == "4.2" and python in {"3.14", "3.15"}:
        assert calls == [("skip", (f"Django 4.2 does not support Python {python}",), {})]
    else:
        assert_suite_contract(calls, python=python, django=django, posargs=posargs)


@pytest.mark.parametrize("mutation", ["checkout", "mismatched_environment", "same_flags", "narrowed", "coverage"])
def test_wiring_assertions_reject_regressions(monkeypatch, mutation):
    calls = session_calls(monkeypatch)
    assert_suite_contract(calls, python="3.12", django="5.2", posargs=())
    if mutation == "checkout":
        for _, _, options in calls[2:]:
            options["env"]["PYTHONPATH"] = "src:."
    elif mutation == "mismatched_environment":
        calls[4][2]["env"]["OTHER_CONTEXT"] = "different"
    elif mutation == "same_flags":
        calls[3][2]["env"]["CV_ACCESS_RECORD_REQUESTS"] = "1"
    elif mutation == "narrowed":
        calls[4] = ("run", ("pytest", "tests/test1/test_access_trace.py", "-n", "auto", "--no-cov"), calls[4][2])
    else:
        calls[4] = ("run", ("pytest", "tests", "-n", "auto", "--cov"), calls[4][2])
    with pytest.raises(AssertionError):
        assert_suite_contract(calls, python="3.12", django="5.2", posargs=())


@pytest.mark.parametrize(
    "location", ["purelib", "platlib", "checkout", "checkout_install_root", "sibling", "elsewhere"]
)
def test_installed_origin_probe_checks_real_path_boundaries(monkeypatch, tmp_path, capsys, location):
    calls = session_calls(monkeypatch)
    assert_suite_contract(calls, python="3.12", django="5.2", posargs=())
    purelib, platlib = tmp_path / "purelib", tmp_path / "platlib"
    roots = {
        "purelib": purelib,
        "platlib": platlib,
        "checkout": ROOT / "src",
        "checkout_install_root": ROOT / "src",
        "sibling": tmp_path / "purelib-neighbor",
        "elsewhere": tmp_path / "unrelated",
    }
    origin = roots[location] / "crud_views" / "__init__.py"
    if location == "checkout_install_root":
        purelib = ROOT / "src"  # The explicit checkout exclusion must fail even if the install-root test passes.
    monkeypatch.setitem(sys.modules, "crud_views", SimpleNamespace(__file__=str(origin)))
    monkeypatch.setattr(sysconfig, "get_paths", lambda: {"purelib": str(purelib), "platlib": str(platlib)})
    probe = calls[2][1][2]
    if location in {"purelib", "platlib"}:
        exec(probe, {})
        assert str(origin) in capsys.readouterr().out
    else:
        with pytest.raises(AssertionError):
            exec(probe, {})


def test_workflow_labels_both_runs_and_preserves_coverage_accounting(monkeypatch):
    workflow = (ROOT / ".github/workflows/tests.yml").read_text()
    publish = (ROOT / ".github/workflows/publish.yml").read_text()
    for series in nox_namespace(monkeypatch)["DJANGO_VERSIONS"]:
        for family in ("tests", "examples"):
            assert f"\"{family}-${{{{ matrix.python-version }}}}(django='{series}')\"" in workflow
        assert f"\"tests-${{{{ matrix.python-version }}}}(django='{series}')\"" in publish
    assert "examples-" not in publish
    assert "crispy_floor" not in workflow
    assert "crispy_floor" not in publish
    assert "name: Full suite (recorder off and on)" in workflow
    assert "ls coverage-py*.xml" in workflow
    assert "files: ${{ steps.coverage-files.outputs.files }}" in workflow
    assert "disable_search: true" in workflow
    assert "flags: py${{ matrix.python-version }}" in workflow
    config = (ROOT / "pyproject.toml").read_text()
    assert "[tool.coverage.paths]" in config
    assert '"src/"' in config
    assert '"*/site-packages/"' in config


RUNTIME_EXTRAS = ("workflow", "polymorphic", "ordered", "guardian")


def _declared_floors():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    declarations = project["dependencies"] + [
        item for extra in RUNTIME_EXTRAS for item in project["optional-dependencies"][extra]
    ]
    return {
        canonicalize_name(requirement.name): Version(next(iter(requirement.specifier)).version)
        for requirement in map(Requirement, declarations)
    }


def _dependency_floor_section(text):
    sections = re.findall(r"^## Dependency floors\n(.*?)(?=^## |\Z)", text, flags=re.MULTILINE | re.DOTALL)
    assert len(sections) == 1, "Expected one Dependency floors section"
    return sections[0]


def _documented_dependency_floors(text):
    rows = [line for line in _dependency_floor_section(text).splitlines() if line.startswith("|")]
    assert len(rows) > 2, "Missing runtime minima table"
    assert [cell.strip() for cell in rows[0].strip("|").split("|")] == ["Distribution", "Minimum", "Scope"]
    assert re.fullmatch(r"\|[\s:|-]+\|", rows[1]), "Missing table separator"
    floors = {}
    for row in rows[2:]:
        cells = [cell.strip().strip("`") for cell in row.strip("|").split("|")]
        assert len(cells) == 3, f"Malformed runtime row: {row}"
        name, minimum, scope = cells
        name = canonicalize_name(name)
        assert name not in floors, f"Duplicate runtime distribution: {name}"
        floors[name] = (Version(minimum), frozenset(part.strip() for part in scope.split(",")))
    return floors


def _assert_dependency_floor_policy(text, namespace):
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    expected = namespace["_runtime_dependency_floors"](project)
    documented = _documented_dependency_floors(text)
    assert {name: version for name, (version, _) in documented.items()} == {
        name: Version(version) for name, version in expected.items()
    }, "Documented runtime minima differ from metadata"
    groups = {"core": project["dependencies"]}
    groups.update({extra: project["optional-dependencies"][extra] for extra in RUNTIME_EXTRAS})
    for name, (_, scopes) in documented.items():
        assert scopes == frozenset(
            group
            for group, declarations in groups.items()
            if any(canonicalize_name(Requirement(item).name) == name for item in declarations)
        ), f"Wrong runtime scope for {name}"
    section = " ".join(_dependency_floor_section(text).split())
    assert "Bootstrap **5.3.3** is the current template reference target" in section
    assert "../reference/templates.md#site-base-template" in section
    for path in ("docs/reference/templates.md", "examples/bootstrap5/project/templates/project/base.html"):
        assets = re.findall(
            r"bootstrap@([^/]+)/dist/(?:css/bootstrap.min.css|js/bootstrap.bundle.min.js)", (ROOT / path).read_text()
        )
        assert assets == ["5.3.3", "5.3.3"], f"Bootstrap reference assets changed in {path}"


def test_dependency_floor_policy_matches_metadata(monkeypatch):
    _assert_dependency_floor_policy((ROOT / "docs/development/stability.md").read_text(), nox_namespace(monkeypatch))


def test_dependency_floor_policy_accepts_semantic_spelling_and_ignores_other_sections(monkeypatch):
    text = (ROOT / "docs/development/stability.md").read_text()
    for name, (minimum, scopes) in _documented_dependency_floors(text).items():
        row = f"| {name} | {minimum} | {', '.join(sorted(scopes))} |"
        assert row in text
        text = text.replace(row, f"| {name.upper().replace('-', '_')} | {minimum}.0 | {', '.join(sorted(scopes))} |")
    unrelated = "## Unrelated policy\n\n| pytest | 9999 | test |\n"
    _assert_dependency_floor_policy(unrelated + text + "\n" + unrelated, nox_namespace(monkeypatch))


@pytest.mark.parametrize("name", sorted(_declared_floors()))
def test_dependency_floor_policy_rejects_missing_distribution(monkeypatch, name):
    text = (ROOT / "docs/development/stability.md").read_text()
    namespace = nox_namespace(monkeypatch)
    _assert_dependency_floor_policy(text, namespace)
    mutated = re.sub(rf"^\| {re.escape(name)} \|.*\n", "", text, flags=re.MULTILINE)
    assert mutated != text
    with pytest.raises(AssertionError, match="minima differ"):
        _assert_dependency_floor_policy(mutated, namespace)


@pytest.mark.parametrize("mutation", ["tool", "version", "duplicate", "scope", "bootstrap", "heading"])
def test_dependency_floor_policy_rejects_drift(monkeypatch, mutation):
    text = (ROOT / "docs/development/stability.md").read_text()
    namespace = nox_namespace(monkeypatch)
    _assert_dependency_floor_policy(text, namespace)
    row = next(line for line in _dependency_floor_section(text).splitlines() if line.startswith("| django-guardian |"))
    if mutation == "tool":
        mutated = text.replace(row, row + "\n| pytest | 9999 | test |")
    elif mutation == "version":
        mutated = text.replace(row, "| django-guardian | 9999 | guardian |")
    elif mutation == "duplicate":
        mutated = text.replace(row, row + "\n" + row.replace("django-guardian", "Django_Guardian"))
    elif mutation == "scope":
        mutated = text.replace(row, row.replace("| guardian |", "| test |"))
    elif mutation == "heading":
        mutated = text.replace("## Dependency floors\n", "### Dependency floors\n")
    else:
        mutated = text.replace("Bootstrap **5.3.3**", "Bootstrap **5.2.0**")
    assert mutated != text
    with pytest.raises(AssertionError):
        _assert_dependency_floor_policy(mutated, namespace)


def _floor_session_calls(monkeypatch, tmp_path, *, posargs=(), on_call=None):
    configurations = {}
    namespace = nox_namespace(monkeypatch, configurations=configurations)
    assert callable(namespace.get("dependency_floors")), "Missing executable dependency-floor session"
    calls, environments = [], []
    session_env = {}

    def create_tmp():
        # Match nox's real side effect: tests must not inherit this in-repository TMPDIR.
        session_env["TMPDIR"] = str(tmp_path)
        return str(tmp_path)

    def record(kind):
        def invoke(*args, **kwargs):
            calls.append((kind, args, deepcopy(kwargs)))
            environments.append({**os.environ, **session_env, **kwargs.get("env", {})})
            if on_call is not None:
                on_call(kind, args, kwargs)
            if kind == "error":
                raise RuntimeError(args[0])

        return invoke

    session = SimpleNamespace(
        python="3.12",
        virtualenv=SimpleNamespace(location=str(tmp_path / "venv")),
        create_tmp=create_tmp,
        env=session_env,
        posargs=posargs,
        install=record("install"),
        run=record("run"),
        error=record("error"),
        log=lambda message: None,
    )
    namespace["dependency_floors"](session)
    return configurations, namespace, calls, environments


def assert_dependency_floor_contract(configurations, namespace, calls, environments, tmp_path):
    assert configurations["dependency_floors"] == {"python": "3.12", "venv_backend": "uv", "default": False}
    assert tuple(namespace["RUNTIME_FLOOR_EXTRAS"]) == RUNTIME_EXTRAS
    assert [kind for kind, _, _ in calls] == ["install", "install", "run", "run", "run", "run", "run"]
    assert calls[0][1:] == (("--resolution", "lowest-direct", ".[workflow,polymorphic,ordered,guardian]"), {})
    _, tooling, options = calls[1]
    assert options == {}
    assert tooling[:2] == ("--only-binary=lxml", "--constraint")
    assert tooling[3:] == (".[test]",)
    constraints = Path(tooling[2])
    assert constraints.is_relative_to(tmp_path)
    pins = [Requirement(line) for line in constraints.read_text().splitlines()]
    assert len(pins) == len(_declared_floors())
    assert all(len(pin.specifier) == 1 and next(iter(pin.specifier)).operator == "==" for pin in pins)
    assert {pin.name: Version(next(iter(pin.specifier)).version) for pin in pins} == _declared_floors()
    assert [pin.name for pin in pins] == sorted(_declared_floors())
    import_env = {"PYTHONPATH": "", "PYTEST_ADDOPTS": "", "CV_ACCESS_RECORD_REQUESTS": "0"}
    assert calls[2] == (
        "run",
        ("uv", "pip", "check", "--python", str(tmp_path / "venv/bin/python")),
        {"external": True, "env": import_env},
    )
    _, versions, options = calls[3]
    assert versions[:4] == ("python", "-I", "-c", namespace["_DEPENDENCY_FLOOR_VERSIONS"])
    assert len(versions) == 5
    assert {name: Version(value) for name, value in json.loads(versions[4]).items()} == _declared_floors()
    assert options == {"env": import_env}
    assert calls[4] == ("run", ("python", "-I", "-c", namespace["_INSTALLED_PROJECT_ORIGIN"]), options)
    workers = namespace["DEPENDENCY_FLOOR_WORKERS"]
    assert workers == 4
    for index, mode in ((5, "0"), (6, "1")):
        assert environments[index]["PYTEST_ADDOPTS"] == ""
        assert calls[index] == (
            "run",
            ("pytest", "tests", "-n", str(workers), "--no-cov"),
            {"env": {**import_env, "CV_ACCESS_RECORD_REQUESTS": mode}},
        )
    assert all("CV_MANAGE_SCHEMA_EXPORT_DIR" not in env for env in environments)
    assert all(env.get("TMPDIR") == os.environ.get("TMPDIR") for env in environments)
    # Executing the captured diagnostic must reject a tooling-driven upgrade. Merely
    # comparing it with the nox constant would also accept a weakened constant.
    expected = json.loads(versions[4])
    upgraded = {**expected, "pydantic": "9999"}
    rejected = _run_floor_diagnostic(versions[3], expected, upgraded)
    assert rejected.returncode != 0
    assert "pydantic 9999 != declared floor" in rejected.stderr


def test_dependency_floors_session(monkeypatch, tmp_path):
    export = tmp_path / "already-populated"
    export.mkdir()
    (export / "existing.json").write_text("{}")
    monkeypatch.setenv("PYTHONPATH", "src:.")
    selection = "-k test_dependency_floor_policy_matches_metadata -q"
    monkeypatch.setenv("PYTEST_ADDOPTS", selection)
    monkeypatch.setenv("CV_ACCESS_RECORD_REQUESTS", "1")
    monkeypatch.setenv("CV_MANAGE_SCHEMA_EXPORT_DIR", str(export))
    monkeypatch.setenv("TMPDIR", str(tmp_path / "caller-temporary-root"))
    assert_dependency_floor_contract(*_floor_session_calls(monkeypatch, tmp_path), tmp_path)
    assert os.environ["PYTEST_ADDOPTS"] == selection
    assert os.environ["CV_MANAGE_SCHEMA_EXPORT_DIR"] == str(export)
    assert (export / "existing.json").read_text() == "{}"


def _assert_dependency_floor_workflow(workflow):
    # PyYAML follows YAML 1.1 and interprets an unquoted `on` key as True.
    triggers = workflow.get("on", workflow.get(True))
    assert set(triggers) == {"push", "pull_request"}
    assert triggers == {"push": {"branches": ["main"]}, "pull_request": {"branches": ["main"]}}
    assert "dependency-floors" in workflow["jobs"], "Missing blocking dependency-floors job"
    job = workflow["jobs"]["dependency-floors"]
    assert job["runs-on"] == "ubuntu-latest"
    assert isinstance(job["timeout-minutes"], int) and job["timeout-minutes"] >= 20
    assert job["env"] == {"FORCE_JAVASCRIPT_ACTIONS_TO_NODE24": True}
    assert not job.get("continue-on-error") and "if" not in job
    assert all(not step.get("continue-on-error") and "if" not in step for step in job["steps"])
    actions = {step["uses"]: step for step in job["steps"] if "uses" in step}
    assert set(actions) == {"actions/checkout@v7", "actions/setup-python@v7", "actions/setup-node@v7"}
    assert actions["actions/setup-python@v7"]["with"]["python-version"] == "3.12"
    assert actions["actions/setup-node@v7"]["with"] == {"node-version": 22, "cache": "npm"}
    commands = [step["run"] for step in job["steps"] if "run" in step]
    assert commands == [
        "npm ci --ignore-scripts",
        "pip install --require-hashes --only-binary :all: -r .github/requirements/ci.txt",
        "nox -s dependency_floors",
    ]


def test_dependency_floors_workflow():
    _assert_dependency_floor_workflow(yaml.safe_load((ROOT / ".github/workflows/tests.yml").read_text()))


def _floor_project():
    # One unique dependency, repeated with equivalent spelling in every selected group.
    return {
        "dependencies": ["Base_Pkg>=1.0"],
        "optional-dependencies": {extra: ["base-pkg>=1.0.0"] for extra in RUNTIME_EXTRAS},
    }


@pytest.mark.parametrize("case", ["singleton", "ordered", "reversed", "real"])
def test_dependency_floors_metadata(monkeypatch, case):
    namespace = nox_namespace(monkeypatch)
    project = _floor_project()
    expected = {"base-pkg": Version("1")}
    if case in {"ordered", "reversed"}:
        project["dependencies"] += ["Zeta>=2.4", "alpha.pkg>=4.2.0", "ALPHA_PKG>=4.2"]
        expected.update({"zeta": Version("2.4.0"), "alpha-pkg": Version("4.2")})
        if case == "reversed":
            project["dependencies"].reverse()
    if case == "real":
        project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
        expected = _declared_floors()
    # Unselected tooling and recursive [all] declarations are outside this parser's scope.
    project["optional-dependencies"].update({"test": ["unbounded"], "all": ["project[workflow]"]})
    floors = namespace["_runtime_dependency_floors"](project)
    assert {name: Version(value) for name, value in floors.items()} == expected
    assert list(floors) == sorted(expected)


@pytest.mark.parametrize("group", ["core", *RUNTIME_EXTRAS])
@pytest.mark.parametrize("missing", [False, True])
def test_dependency_floors_metadata_rejects_empty_groups_before_install(monkeypatch, tmp_path, group, missing):
    project = _floor_project()
    target, key = (project, "dependencies") if group == "core" else (project["optional-dependencies"], group)
    if missing:
        target.pop(key)
    else:
        target[key] = []
    monkeypatch.setattr(tomllib, "loads", lambda text: {"project": project})
    calls = []
    with pytest.raises(ValueError, match=group):
        _floor_session_calls(monkeypatch, tmp_path, on_call=lambda *args: calls.append(args))
    assert calls == []


@pytest.mark.parametrize(
    "declaration",
    [
        "unbounded",
        "pkg>1",
        "pkg==1",
        "pkg<2",
        "pkg~=1.0",
        "pkg>=1,<2",
        "pkg>=1,>=2",
        "pkg>=1,!=1.1",
        "pkg[extra]>=1",
        "pkg>=1; python_version>'3'",
        "pkg @ https://example.invalid/pkg.whl",
        "not a requirement",
    ],
)
def test_dependency_floors_metadata_rejects_unsupported_declarations(monkeypatch, declaration):
    project = _floor_project()
    project["dependencies"] = [declaration]
    with pytest.raises(ValueError) as failure:
        nox_namespace(monkeypatch)["_runtime_dependency_floors"](project)
    assert declaration in str(failure.value)


def test_dependency_floors_metadata_rejects_conflicting_normalized_names(monkeypatch):
    project = _floor_project()
    project["optional-dependencies"]["guardian"] = ["BASE.PKG>=2"]
    with pytest.raises(ValueError, match=r"conflicting floor.*BASE.PKG>=2"):
        nox_namespace(monkeypatch)["_runtime_dependency_floors"](project)


def _run_floor_diagnostic(probe, expected, installed, *, optimized=False):
    # Control distribution metadata inside a real isolated interpreter. This exercises
    # exit status even with -O, rather than looking for assertion source strings.
    preamble = """
import importlib.metadata as metadata
import json, sys

versions = json.loads(sys.argv[2])
def installed_version(name):
    if name not in versions:
        raise metadata.PackageNotFoundError(name)
    return versions[name]
metadata.version = installed_version
"""
    return subprocess.run(
        [
            sys.executable,
            "-I",
            *(["-O"] if optimized else []),
            "-c",
            preamble + probe,
            json.dumps(expected),
            json.dumps(installed),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=30,
    )


@pytest.mark.parametrize("optimized", [False, True])
@pytest.mark.parametrize("case", ["equivalent", "exact", "higher", "lower", "missing"])
def test_dependency_floors_diagnostic(monkeypatch, tmp_path, optimized, case):
    expected = {"django-guardian": "2.4", "django": "4.2.0"}
    installed = {"django": "4.2", "django-guardian": "2.4.0"}
    if case == "exact":
        installed = expected.copy()
    elif case in {"higher", "lower"}:
        installed["django"] = "4.2.1" if case == "higher" else "4.1.9"
    elif case == "missing":
        installed.pop("django")
    # -I must ignore these caller settings; -O above separately exercises optimized bytecode.
    (tmp_path / "packaging.py").write_text('raise RuntimeError("shadow packaging")')
    monkeypatch.setenv("PYTHONPATH", str(tmp_path))
    monkeypatch.setenv("PYTHONOPTIMIZE", "1")
    result = _run_floor_diagnostic(
        nox_namespace(monkeypatch)["_DEPENDENCY_FLOOR_VERSIONS"], expected, installed, optimized=optimized
    )
    lines = result.stdout.splitlines()
    assert lines[0] == f"dependency_floors: python {platform.python_version()}"
    assert lines[1:] == [f"{name} {version}" for name, version in sorted(installed.items())]
    if case in {"exact", "equivalent"}:
        assert result.returncode == 0, result.stderr
        assert result.stderr == ""
    else:
        assert result.returncode != 0
        assert "django" in result.stderr
        assert ("is not installed" if case == "missing" else "!= declared floor") in result.stderr


@pytest.mark.parametrize("failure", ["tool_install", "upgraded_runtime"])
def test_dependency_floors_stops_before_pytest_and_restores_environment(monkeypatch, tmp_path, failure):
    monkeypatch.setenv("CV_MANAGE_SCHEMA_EXPORT_DIR", str(tmp_path))
    calls = []

    def invoke(kind, args, options):
        calls.append((kind, args))
        assert "CV_MANAGE_SCHEMA_EXPORT_DIR" not in os.environ
        if failure == "tool_install" and kind == "install" and "--constraint" in args:
            raise RuntimeError("resolver rejected conflicting runtime constraints")
        if failure == "upgraded_runtime" and args[:3] == ("python", "-I", "-c") and len(args) == 5:
            expected = json.loads(args[4])
            result = _run_floor_diagnostic(args[3], expected, {**expected, "pydantic": "9999"})
            result.check_returncode()

    with pytest.raises((RuntimeError, subprocess.CalledProcessError)):
        _floor_session_calls(monkeypatch, tmp_path, on_call=invoke)
    assert all(args[0] != "pytest" for _, args in calls)
    assert len(calls) == (2 if failure == "tool_install" else 4)
    assert os.environ["CV_MANAGE_SCHEMA_EXPORT_DIR"] == str(tmp_path)


def test_dependency_floors_rejects_selection_arguments_before_install(monkeypatch, tmp_path):
    calls = []
    with pytest.raises(RuntimeError, match="positional arguments are not supported"):
        _floor_session_calls(monkeypatch, tmp_path, posargs=("-k", "subset"), on_call=lambda *args: calls.append(args))
    assert [kind for kind, _, _ in calls] == ["error"]


@pytest.mark.parametrize(
    "mutation",
    [
        "missing_recorder",
        "unconstrained_tools",
        "corrupt_constraints",
        "missing_extra",
        "leaked_export",
        "checkout",
        "nonisolated_probe",
        "missing_origin",
        "narrowed",
        "example",
        "advisory_run",
        "same_modes",
        "disabled_version_check",
    ],
)
def test_dependency_floors_reject_mutations(monkeypatch, tmp_path, mutation):
    configurations, namespace, original_calls, original_environments = _floor_session_calls(monkeypatch, tmp_path)
    assert_dependency_floor_contract(configurations, namespace, original_calls, original_environments, tmp_path)
    calls, environments = deepcopy(original_calls), deepcopy(original_environments)
    namespace = dict(namespace)
    if mutation == "missing_recorder":
        calls.pop()
    elif mutation == "unconstrained_tools":
        calls[1] = ("install", ("--only-binary=lxml", ".[test]"), {})
    elif mutation == "corrupt_constraints":
        path = Path(calls[1][1][2])
        content = path.read_text()
        first = content.splitlines()[0]
        path.write_text(content.replace(first, first.split("==")[0] + "==9999"))
    elif mutation == "missing_extra":
        calls[0] = ("install", ("--resolution", "lowest-direct", ".[workflow,polymorphic,ordered]"), {})
    elif mutation == "leaked_export":
        environments[-1]["CV_MANAGE_SCHEMA_EXPORT_DIR"] = str(tmp_path)
    elif mutation == "checkout":
        calls[-1][2]["env"]["PYTHONPATH"] = "src"
    elif mutation == "nonisolated_probe":
        calls[3] = ("run", ("python", *calls[3][1][2:]), calls[3][2])
    elif mutation == "missing_origin":
        calls.pop(4)
    elif mutation in {"narrowed", "example"}:
        target = "tests/test1/test_access_trace.py" if mutation == "narrowed" else "examples/bootstrap5"
        calls[-1] = ("run", ("pytest", target, *calls[-1][1][2:]), calls[-1][2])
    elif mutation == "advisory_run":
        calls[-1][2]["success_codes"] = [0, 1]
    elif mutation == "same_modes":
        calls[-1][2]["env"]["CV_ACCESS_RECORD_REQUESTS"] = "0"
    else:
        probe = namespace["_DEPENDENCY_FLOOR_VERSIONS"].replace(
            "if Version(installed) != Version(minimum):", "if False:"
        )
        namespace["_DEPENDENCY_FLOOR_VERSIONS"] = probe
        calls[3] = ("run", ("python", "-I", "-c", probe, calls[3][1][4]), calls[3][2])
    with pytest.raises(AssertionError):
        assert_dependency_floor_contract(configurations, namespace, calls, environments, tmp_path)


@pytest.mark.parametrize(
    "mutation",
    ["advisory_job", "advisory_step", "no_pr", "no_main", "conditional", "example", "manual", "short_timeout"],
)
def test_dependency_floors_workflow_rejects_mutations(mutation):
    original = yaml.safe_load((ROOT / ".github/workflows/tests.yml").read_text())
    _assert_dependency_floor_workflow(original)
    workflow = deepcopy(original)
    triggers, job = workflow.get("on", workflow.get(True)), workflow["jobs"]["dependency-floors"]
    if mutation == "advisory_job":
        job["continue-on-error"] = True
    elif mutation == "advisory_step":
        job["steps"][-1]["continue-on-error"] = True
    elif mutation == "no_pr":
        triggers.pop("pull_request")
    elif mutation == "no_main":
        triggers["push"]["branches"] = ["develop"]
    elif mutation == "conditional":
        job["if"] = "github.event_name == 'push'"
    elif mutation in {"example", "manual"}:
        job["steps"].append({"run": "nox -s " + ("examples" if mutation == "example" else "manage_report_floor")})
    else:
        job["timeout-minutes"] = 10
    with pytest.raises(AssertionError):
        _assert_dependency_floor_workflow(workflow)


@pytest.mark.parametrize("django_series", ["4.2", "6.0"])
def test_dependency_floors_retains_manual_crispy_contract(monkeypatch, django_series):
    configurations, parametrizations = {}, {}
    namespace = nox_namespace(monkeypatch, configurations=configurations, parametrizations=parametrizations)
    assert configurations["crispy_floor"] == {"python": ["3.12"], "venv_backend": "uv"}
    assert parametrizations["crispy_floor"] == ("django", ["4.2", "6.0"])
    calls = []
    session = SimpleNamespace(
        install=lambda *args: calls.append(("install", args)),
        run=lambda *args: calls.append(("run", args)),
        posargs=("-q",),
    )
    namespace["crispy_floor"](session, django_series)
    assert calls == [
        (
            "install",
            (
                f"django~={django_series}.0",
                ".[polymorphic,workflow,ordered,test]",
                "django-crispy-forms==2.0",
                "crispy-bootstrap5==2023.10",
            ),
        ),
        (
            "run",
            ("python", "-I", "-c", namespace["_FLOOR_VERSIONS"], json.dumps(namespace["CRISPY_FLOOR"]), django_series),
        ),
        ("run", ("python", "-I", "-c", namespace["_FORMAT_HTML_AUDIT"])),
        (
            "run",
            ("pytest", *namespace["CRISPY_FLOOR_TESTS"], *namespace["CRISPY_FLOOR_DESELECT"], "-n", "auto", "-q"),
        ),
    ]
