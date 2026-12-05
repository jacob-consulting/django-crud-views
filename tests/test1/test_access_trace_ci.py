"""Execute nox's wiring with a recording session; never install or launch nox."""

import json
import os
import platform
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


def _floor_session_calls(monkeypatch, tmp_path, *, posargs=()):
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
    import_env = {"PYTHONPATH": "", "CV_ACCESS_RECORD_REQUESTS": "0"}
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
        assert calls[index] == (
            "run",
            ("pytest", "tests", "-n", str(workers), "--no-cov"),
            {"env": {**import_env, "CV_ACCESS_RECORD_REQUESTS": mode}},
        )
    assert all("CV_MANAGE_SCHEMA_EXPORT_DIR" not in env for env in environments)
    assert all(env.get("TMPDIR") == os.environ.get("TMPDIR") for env in environments)


def test_dependency_floors_session(monkeypatch, tmp_path):
    monkeypatch.setenv("PYTHONPATH", "src:.")
    monkeypatch.setenv("CV_ACCESS_RECORD_REQUESTS", "1")
    monkeypatch.setenv("CV_MANAGE_SCHEMA_EXPORT_DIR", str(tmp_path / "already-populated"))
    assert_dependency_floor_contract(*_floor_session_calls(monkeypatch, tmp_path), tmp_path)
    assert os.environ["CV_MANAGE_SCHEMA_EXPORT_DIR"] == str(tmp_path / "already-populated")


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
