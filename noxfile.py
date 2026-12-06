import nox

DJANGO_VERSIONS = ["4.2", "5.2", "6.0", "6.1"]
CORE_TEST_EXTRAS = ".[polymorphic,workflow,ordered,test]"

# Both complete suites must exercise the freshly installed distribution. Cached
# local checks use checkout PYTHONPATH explicitly; CI must catch packaging defects.
_INSTALLED_PROJECT_ORIGIN = """
from pathlib import Path
import sysconfig
import crud_views

origin = Path(crud_views.__file__).resolve()
paths = sysconfig.get_paths()
print(f"Installed crud_views: {origin}")
assert any(origin.is_relative_to(Path(paths[key]).resolve()) for key in ("purelib", "platlib")), origin
assert not origin.is_relative_to(Path("src").resolve()), origin
"""


@nox.session(python=["3.12", "3.13", "3.14", "3.15"], venv_backend="uv")
@nox.parametrize("django", DJANGO_VERSIONS)
def tests(session, django):
    # Django 4.2 does not support Python 3.14+
    if django == "4.2" and session.python in ("3.14", "3.15"):
        session.skip(f"Django 4.2 does not support Python {session.python}")

    session.install(f"django~={django}.0")
    # CI has no libxml2/libxslt headers when a new lxml release lacks a wheel.
    session.install("--only-binary=lxml", CORE_TEST_EXTRAS)

    import_env = {"PYTHONPATH": "", "CV_ACCESS_RECORD_REQUESTS": "0"}
    session.run("python", "-c", _INSTALLED_PROJECT_ORIGIN, env=import_env)

    # One XML report per session: all sessions run from the repo root, so a shared
    # coverage.xml would be overwritten by each session in turn. See issue #105.
    xml_report = f"--cov-report=xml:coverage-py{session.python}-dj{django}.xml"
    session.run(
        "pytest",
        "tests",
        "-n",
        "auto",
        "--cov",
        "--cov-report=term-missing",
        xml_report,
        *session.posargs,
        env=import_env,
    )
    # Observe every existing request again, with the same package and assertions.
    # --no-cov also overrides coverage options supplied through pytest addopts.
    session.run(
        "pytest",
        "tests",
        "-n",
        "auto",
        "--no-cov",
        *session.posargs,
        env={**import_env, "CV_ACCESS_RECORD_REQUESTS": "1"},
    )


RUNTIME_FLOOR_EXTRAS = ("workflow", "polymorphic", "ordered", "guardian")
# Two complete candidate runs took about five minutes each on four workers.
DEPENDENCY_FLOOR_WORKERS = 4


def _runtime_dependency_floors(project):
    """Read our bounded runtime declarations; unsupported metadata must fail loudly."""
    from packaging.requirements import Requirement
    from packaging.utils import canonicalize_name
    from packaging.version import Version

    groups = {"core": project.get("dependencies")}
    extras = project.get("optional-dependencies", {})
    groups.update({extra: extras.get(extra) for extra in RUNTIME_FLOOR_EXTRAS})
    floors = {}
    for group, declarations in groups.items():
        if not declarations:
            raise ValueError(f"dependency_floors: missing or empty runtime group {group!r}")
        for declaration in declarations:
            requirement = Requirement(declaration)
            bounds = list(requirement.specifier)
            if (
                requirement.url
                or requirement.marker
                or requirement.extras
                or len(bounds) != 1
                or bounds[0].operator != ">="
            ):
                raise ValueError(f"dependency_floors: expected one inclusive >= floor in {declaration!r}")
            name, version = canonicalize_name(requirement.name), bounds[0].version
            if name in floors and Version(floors[name]) != Version(version):
                raise ValueError(f"dependency_floors: conflicting floor in {declaration!r} (already {floors[name]})")
            floors[name] = version
    return dict(sorted(floors.items()))


_DEPENDENCY_FLOOR_VERSIONS = """
import importlib.metadata as metadata
import json, platform, sys
from packaging.version import Version

expected = json.loads(sys.argv[1])
print(f"dependency_floors: python {platform.python_version()}")
errors = []
for name, minimum in sorted(expected.items()):
    try:
        installed = metadata.version(name)
    except metadata.PackageNotFoundError:
        errors.append(f"{name} is not installed (expected {minimum})")
        continue
    print(f"{name} {installed}")
    if Version(installed) != Version(minimum):
        errors.append(f"{name} {installed} != declared floor {minimum}")
if errors:
    sys.exit("dependency_floors: " + "; ".join(errors))
"""


@nox.session(python="3.12", venv_backend="uv", default=False)
def dependency_floors(session):
    """Run all package tests twice at the declared core and optional runtime minima."""
    import json
    import os
    import tomllib
    from pathlib import Path

    if session.posargs:
        session.error("dependency_floors runs all tests in both recorder modes; positional arguments are not supported")
    project = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))["project"]
    floors = _runtime_dependency_floors(project)
    # create_tmp also sets TMPDIR; preserve pytest's external temporary roots for
    # the repository-provenance tests rather than moving them inside this checkout.
    original_env = session.env.copy()
    constraints = Path(session.create_tmp()) / "runtime-floors.txt"
    session.env.clear()
    session.env.update(original_env)
    constraints.write_text("".join(f"{name}=={version}\n" for name, version in floors.items()), encoding="utf-8")

    # Each complete suite must get its own pytest-managed schema corpus. Restore
    # the caller's override even if installation or verification fails.
    export_directory = os.environ.pop("CV_MANAGE_SCHEMA_EXPORT_DIR", None)
    try:
        session.install("--resolution", "lowest-direct", f".[{','.join(RUNTIME_FLOOR_EXTRAS)}]")
        session.install("--only-binary=lxml", "--constraint", str(constraints), ".[test]")
        # A caller's pytest selection must not narrow either complete suite.
        import_env = {"PYTHONPATH": "", "PYTEST_ADDOPTS": "", "CV_ACCESS_RECORD_REQUESTS": "0"}
        # The external uv comes from CI's hashed tools, not from test dependencies.
        interpreter = str(Path(session.virtualenv.location) / "bin" / "python")
        session.run("uv", "pip", "check", "--python", interpreter, external=True, env=import_env)
        session.run("python", "-I", "-c", _DEPENDENCY_FLOOR_VERSIONS, json.dumps(floors), env=import_env)
        session.run("python", "-I", "-c", _INSTALLED_PROJECT_ORIGIN, env=import_env)
        for mode in ("0", "1"):
            session.log(f"dependency_floors: CV_ACCESS_RECORD_REQUESTS={mode}")
            session.run(
                "pytest",
                "tests",
                "-n",
                str(DEPENDENCY_FLOOR_WORKERS),
                "--no-cov",
                env={**import_env, "CV_ACCESS_RECORD_REQUESTS": mode},
            )
    finally:
        if export_directory is not None:
            os.environ["CV_MANAGE_SCHEMA_EXPORT_DIR"] = export_directory


# The declared floors in pyproject.toml ("django-crispy-forms (>=2.0)", "crispy-bootstrap5 (>=2023.10)"). The pins are
# installed in the same resolver transaction as the project and its extras, so nothing can upgrade them.
CRISPY_FLOOR = {"django-crispy-forms": "2.0", "crispy-bootstrap5": "2023.10"}

# Real command/model, builder preservation, documentation and bilingual delivery tests. The list also proves the
# cv_access trace contract (#375) at the Pydantic floor. manage_report_floor is a manual gate: CI does not run it.
MANAGE_REPORT_TESTS = [
    "tests/test1/test_manage_report.py",
    "tests/test1/test_manage_command.py",
    "tests/test1/test_manage_export.py",
    "tests/test1/test_manage_preservation.py",
    "tests/test1/test_manage_command_docs.py",
    "tests/test1/test_manage_command_locales.py",
    "tests/test1/test_access_trace_contract.py",
]

_MANAGE_FLOOR_VERSIONS = """
import importlib.metadata as metadata
import platform
import pydantic

found = {name: metadata.version(name) for name in ("django", "pydantic", "typing-extensions")}
print(f"manage_report_floor: python {platform.python_version()}; " + "; ".join(f"{n} {v}" for n, v in found.items()))
assert found["pydantic"] == pydantic.__version__ == "2.9.0", found
assert found["django"].startswith("5.2."), found
"""


@nox.session(python="3.12", venv_backend="uv", default=False)
def manage_report_floor(session):
    """Prove report behavior at Pydantic 2.9.0; independently check the exported corpus afterwards."""
    import os

    directory = os.environ.get("CV_MANAGE_SCHEMA_EXPORT_DIR")
    if not directory:
        session.error("Create a fresh directory and set CV_MANAGE_SCHEMA_EXPORT_DIR before running this session")
    session.install("django~=5.2.0", CORE_TEST_EXTRAS, "pydantic==2.9.0")
    import_env = {"PYTHONPATH": "", "CV_ACCESS_RECORD_REQUESTS": "0"}
    session.run("python", "-c", _MANAGE_FLOOR_VERSIONS + _INSTALLED_PROJECT_ORIGIN, env=import_env)
    session.run(
        "pytest",
        *MANAGE_REPORT_TESTS,
        "-n",
        "4",
        "-q",
        *session.posargs,
        env={**import_env, "CV_MANAGE_SCHEMA_EXPORT_DIR": directory},
    )


# The form-button leaf feature suite (Phase 06): crispy adapters and goldens, the normalizer, host icons, the filter
# helper, owner/config resolution, system checks, workflow forms, CRUD pages, modals and cancel origins.
# Phase 06.6 adds page ownership, theme defaults/groups, request/migration contracts, alerts and the full key table.
# Phase 06.41 covers bulk review forms, cancel-only forms and non-field errors at the crispy floor.
CRISPY_FLOOR_TESTS = [
    "tests/test1/test_theme_form_ownership.py",
    "tests/test1/test_theme_label_modes.py",
    "tests/test1/test_theme_action_groups.py",
    "tests/test1/test_theme_form_requests.py",
    "tests/test1/test_theme_adoption_docs.py",
    "tests/test1/test_alerts.py",
    "tests/test1/test_button_classes.py",
    "tests/test1/test_crispy_buttons.py",
    "tests/test1/test_crispy_columns.py",
    "tests/test1/test_form_buttons_golden.py",
    "tests/test1/test_button_data.py",
    "tests/test1/test_icon_host_leaves.py",
    "tests/test1/test_icons_registry.py",
    "tests/test1/test_filter.py",
    "tests/test1/test_filter_pinned.py",
    "tests/test1/test_filter_toggle_label_mode.py",
    "tests/test1/test_action_label_mode_config.py",
    "tests/test1/test_label_mode.py",
    "tests/test1/test_label_mode_docs.py",
    "tests/test1/test_button_classes_templates.py",
    "tests/test1/test_form_button_checks.py",
    "tests/test1/test_settings_checks.py",
    "tests/test1/test_button_classes_checks.py",
    "tests/test1/test_icons_checks.py",
    "tests/test1/test_workflow.py",
    "tests/test1/test_crud.py",
    "tests/test1/test_delete.py",
    "tests/test1/test_custom_form_view.py",
    "tests/test1/test_form_frame.py",
    "tests/test1/test_modal.py",
    "tests/test1/test_cancel_origin.py",
    "tests/test1/test_bulk_flow.py",
    "tests/test1/test_bulk_execution.py",
    "tests/test1/test_bulk_source.py",
    "tests/test1/test_bulk_variants.py",
    "tests/test1/test_bulk_scope.py",
    "tests/test1/test_bulk_return.py",
]

# The filter region golden is byte-exact over the template pack's own wrapper markup (field label, FormActions
# <div>), whose whitespace changed after crispy-bootstrap5 2023.10. At the floor the leaf-owned controls are proven
# byte for byte by test_filter_form_controls_match_golden instead; nothing else is deselected.
CRISPY_FLOOR_DESELECT = ["--deselect", "tests/test1/test_form_buttons_golden.py::test_filter_form_baseline"]

# Runs inside the session venv: prints the resolved versions and fails unless the floor pins and the requested Django
# series are what is actually installed (metadata alone proves nothing, so the suite runs afterwards).
_FLOOR_VERSIONS = """
import importlib.metadata as metadata, json, platform, sys

expected, django_series = json.loads(sys.argv[1]), sys.argv[2]
names = ["django", *expected, "django-filter", "django-tables2", "django-fsm-2", "django-polymorphic"]
found = {name: metadata.version(name) for name in names}
print(f"crispy_floor: python {platform.python_version()}; " + "; ".join(f"{n} {v}" for n, v in found.items()))
errors = [f"{n} {found[n]} != {v}" for n, v in expected.items() if found[n] != v]
if not (found["django"] == django_series or found["django"].startswith(django_series + ".")):
    errors.append(f"django {found['django']} is not the {django_series} series")
if errors:
    sys.exit("crispy_floor: " + "; ".join(errors))
"""

# Django 6.0 removed format_html() without arguments: every call in the package must pass at least one argument, and
# the one-argument form must still escape on the installed Django.
_FORMAT_HTML_AUDIT = """
import ast, pathlib, sys
from django.utils.html import format_html

assert format_html('<i class="{}"></i>', '"x<&') == '<i class="&quot;x&lt;&amp;"></i>'
calls = bad = 0
for path in sorted(pathlib.Path("src").rglob("*.py")):
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        func = getattr(node, "func", None)
        if isinstance(node, ast.Call) and getattr(func, "id", getattr(func, "attr", None)) == "format_html":
            calls += 1
            if len(node.args) + len(node.keywords) < 2:
                bad += 1
                print(f"{path}:{node.lineno}: format_html() without arguments")
print(f"crispy_floor: {calls} format_html call(s) in src, all with arguments" if not bad else "")
sys.exit(1 if bad else 0)
"""


@nox.session(python=["3.12"], venv_backend="uv")
@nox.parametrize("django", ["4.2", "6.0"])
def crispy_floor(session, django):
    """The form-button leaf feature suite at the declared crispy floors, on the oldest and newest Django series."""
    import json

    pins = [f"{name}=={version}" for name, version in CRISPY_FLOOR.items()]
    session.install(f"django~={django}.0", CORE_TEST_EXTRAS, *pins)
    session.run("python", "-I", "-c", _FLOOR_VERSIONS, json.dumps(CRISPY_FLOOR), django)
    session.run("python", "-I", "-c", _FORMAT_HTML_AUDIT)
    session.run("pytest", *CRISPY_FLOOR_TESTS, *CRISPY_FLOOR_DESELECT, "-n", "auto", *session.posargs)


@nox.session(python=["3.12", "3.13", "3.14", "3.15"], venv_backend="uv")
@nox.parametrize("django", DJANGO_VERSIONS)
def examples(session, django):
    # Django 4.2 does not support Python 3.14+
    if django == "4.2" and session.python in ("3.14", "3.15"):
        session.skip(f"Django 4.2 does not support Python {session.python}")

    session.install(f"django~={django}.0")
    session.install("--only-binary=lxml", ".[all,test,examples]", "-r", "requirements/demo.txt")

    import_env = {"PYTHONPATH": ""}
    session.run(
        "python",
        "-c",
        """
import django, platform, sys

requested = sys.argv[1]
installed = django.get_version()
print(f"examples: Python {platform.python_version()}; installed Django {installed}; requested series {requested}")
if django.VERSION[:2] != tuple(map(int, requested.split("."))):
    sys.exit(f"examples: installed Django {installed} does not match requested series {requested}")
""",
        django,
        env=import_env,
    )

    with session.chdir("./examples/bootstrap5"):
        session.run("pytest", *session.posargs, env=import_env)


@nox.session(python="3.13", venv_backend="uv")
def package(session):
    """Build the wheel and sdist and check that nothing outside the allowlist ships (scripts/check_dist.py)."""
    session.install("build")
    tmp = session.create_tmp()
    session.run("python", "-m", "build", "--outdir", f"{tmp}/dist", ".")
    session.run("python", "scripts/check_dist.py", f"{tmp}/dist")
    session.run("python", "scripts/check_navigation_dist.py", f"{tmp}/dist")


_I18N_REPORT_CHECK = """
import sys
import xml.etree.ElementTree as ET

root = ET.parse(sys.argv[1]).getroot()
suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
counts = {key: sum(int(suite.get(key, "0")) for suite in suites)
          for key in ("tests", "skipped", "errors", "failures")}
assert counts["tests"] > 0 and not any(counts[key] for key in ("skipped", "errors", "failures")), counts
print("i18n real-tool report:", counts)
"""


@nox.session(python="3.13", venv_backend="uv")
def i18n(session):
    """Check all German catalogues and focused acceptance regressions with GNU gettext."""
    session.install("--only-binary=lxml", "django~=5.2.0", CORE_TEST_EXTRAS)
    import_env = {"PYTHONPATH": "", "CV_ACCESS_RECORD_REQUESTS": "0", "CV_I18N_REAL": "1"}
    session.run("python", "-c", _INSTALLED_PROJECT_ORIGIN, env=import_env)
    session.run("python", "scripts/check_i18n.py", env=import_env)
    report = f"{session.create_tmp()}/i18n-guard.xml"
    session.run(
        "python",
        "-m",
        "pytest",
        "tests/test1/test_i18n_guard.py",
        "-n",
        "4",
        "-q",
        f"--junitxml={report}",
        env=import_env,
    )
    session.run("python", "-c", _I18N_REPORT_CHECK, report, env=import_env)
    # Collect from the parent so its pytest_configure runs before the nested
    # od/conftest.py imports Django code. Filename keywords keep this focused.
    focused = (
        "test_i18n.py",
        "test_experimental_app.py",
        "test_manage_locales.py",
        "test_manage_command_locales.py",
        "test_formsets_policy.py",
        "test_migrations.py",
        "test_layout_packs.py",
    )
    session.run(
        "python",
        "-m",
        "pytest",
        "tests/test1",
        "-k",
        " or ".join(focused),
        "-n",
        "4",
        "-q",
        env=import_env,
    )
