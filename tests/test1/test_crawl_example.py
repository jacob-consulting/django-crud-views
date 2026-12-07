"""Pure developer-tool tests: no optional browser package or Django setup needed."""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("crawl_example", ROOT / "scripts/crawl_example.py")
crawl = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(crawl)


def test_same_origin_read_navigation_is_allowed():
    assert crawl.allowed_navigation("http://localhost:8123/library/?page=2#row", "http://localhost:8123")


@pytest.mark.parametrize(
    "url",
    [
        "https://localhost:8123/",
        "http://localhost:8124/",
        "http://localhost:8123.evil/",
        "http://user@localhost:8123/",
        "http://localhost:8123/admin/",
        "http://localhost:8123/logout/?next=/",
        "javascript:alert(1)",
    ],
)
def test_initial_navigation_boundary(url):
    assert not crawl.allowed_navigation(url, "http://localhost:8123")


def test_import_has_no_optional_or_process_side_effects():
    result = subprocess.run(
        [
            sys.executable,
            "-I",
            "-c",
            "import runpy, sys; "
            f"runpy.run_path({str(ROOT / 'scripts/crawl_example.py')!r}); "
            "assert 'django' not in sys.modules; assert 'playwright' not in sys.modules",
        ],
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("field", ["origin", "version", "source_sha", "process_id"])
def test_owned_server_provenance_mismatches_are_rejected(field):
    expected = {"origin": "/checkout/src/crud_views/__init__.py", "version": "1.0.0rc1", "source_sha": "abc"}
    receipt = {**expected, "process_id": 123}
    crawl._check_runtime(receipt, expected, 123)
    receipt[field] = "stale"
    with pytest.raises(RuntimeError, match=field):
        crawl._check_runtime(receipt, expected, 123)


def test_missing_server_provenance_is_rejected():
    with pytest.raises(RuntimeError, match="origin"):
        crawl._check_runtime({}, {"origin": "/checkout"}, 123)


def test_owned_child_is_reaped_on_cleanup():
    child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    try:
        crawl._stop_child(child)
        assert child.poll() is not None
    finally:
        if child.poll() is None:
            child.kill()
            child.wait()


def test_unresponsive_owned_child_is_killed_then_reaped():
    class Child:
        def __init__(self):
            self.events = []

        def poll(self):
            return None

        def terminate(self):
            self.events.append("terminate")

        def kill(self):
            self.events.append("kill")

        def wait(self, timeout):
            self.events.append("wait")
            if "kill" not in self.events:
                raise subprocess.TimeoutExpired("child", timeout)

    child = Child()
    crawl._stop_child(child)
    assert child.events == ["terminate", "wait", "kill", "wait"]


@pytest.mark.parametrize("exception", [RuntimeError("migration failed"), KeyboardInterrupt()])
def test_failed_provisioning_removes_temporary_data(monkeypatch, exception):
    storage = []

    def fail(*args, **kwargs):
        paths = kwargs["env"]["PYTHONPATH"].split(crawl.os.pathsep)
        assert paths[:2] == [str(ROOT / "src"), str(ROOT / "examples/bootstrap5")]
        storage.append(Path(paths[2]))
        assert storage[0].is_dir()
        assert "DATABASES" in (storage[0] / "crawl_settings.py").read_text()
        raise exception

    monkeypatch.setenv("PYTHONPATH", "/stale/ambient")
    monkeypatch.setattr(crawl.subprocess, "run", fail)
    with pytest.raises(type(exception)), crawl._example_server("abc", 1):
        pytest.fail("must not yield after failed setup")
    assert storage and not storage[0].exists()


@pytest.mark.parametrize("stage", ["migrate", "seed", "runserver"])
def test_setup_failure_preserves_bounded_stderr_without_seed_credentials(stage, monkeypatch, capsys, tmp_path):
    run, popen, check_output = subprocess.run, subprocess.Popen, subprocess.check_output
    children, storage = [], []
    cause = f"OperationalError: deliberate {stage} failure"
    credential = "seed-password-do-not-report"
    failure = [
        sys.executable,
        "-c",
        f"import sys; sys.stderr.write('old-stderr-marker\\n' + 'x' * 5000 + '\\n' + {cause!r} + '\\n'); "
        f"sys.stderr.flush(); print({credential!r}, flush=True); sys.exit(3)",
    ]

    def provision(command, **kwargs):
        if "manage.py" not in command[1]:
            return run(command, **kwargs)
        if command[2] == stage:
            try:
                return run(failure, **kwargs)
            except subprocess.CalledProcessError as error:
                raise subprocess.CalledProcessError(error.returncode, command) from error
        return subprocess.CompletedProcess(command, 0)

    def launch(command, *args, **kwargs):
        child = popen(failure if "runserver" in command else command, *args, **kwargs)
        if kwargs.get("env", {}).get("DJANGO_SETTINGS_MODULE") == "crawl_settings":
            children.append(child)
            storage.append(Path(kwargs["env"]["PYTHONPATH"].split(crawl.os.pathsep)[-1]))
        return child

    def output(command, **kwargs):
        if command[1] == "-c":
            return json.dumps([(actor, credential, False) for actor in crawl.ACTORS])
        return check_output(command, **kwargs)

    def unexpected_browser():
        pytest.fail("failed setup must not launch a browser")

    monkeypatch.setitem(sys.modules, "playwright.sync_api", SimpleNamespace(sync_playwright=unexpected_browser))
    monkeypatch.setattr(crawl.subprocess, "run", provision)
    monkeypatch.setattr(crawl.subprocess, "Popen", launch)
    monkeypatch.setattr(crawl.subprocess, "check_output", output)
    report_path = tmp_path / "failure.json"
    assert crawl.main(["--report", str(report_path)]) == 2
    captured = capsys.readouterr()
    receipt = json.loads(captured.out)
    assert json.loads(report_path.read_text()) == receipt
    assert not receipt["complete"] and receipt["exit_code"] == 2
    assert children and all(child.poll() is not None for child in children)
    assert storage and all(not path.exists() for path in storage)
    message = receipt["findings"][-1]["message"]
    assert cause in message
    assert len(message) < 4500
    assert "old-stderr-marker" not in message
    assert credential not in captured.out + captured.err


@pytest.mark.parametrize(
    "complete,category,status,expected",
    [
        (True, "http", 403, 0),
        (True, "network", None, 0),
        (True, "http", 500, 1),
        (True, "javascript", None, 1),
        (True, "pageerror", None, 1),
        (False, "protocol", None, 2),
    ],
)
def test_report_exit_semantics(complete, category, status, expected):
    report = {"complete": complete, "findings": [crawl._finding("alice", "/", category, "message", status=status)]}
    assert crawl._finish(report)["exit_code"] == expected
    assert json.loads(json.dumps(report))["counts"][category] == 1


@pytest.mark.parametrize("arguments", [["--max-pages", "0"], ["--max-depth", "4"], ["--timeout", "nan"]])
def test_invalid_cli_limits_fail_before_setup(arguments):
    with pytest.raises(SystemExit) as error:
        crawl.main(arguments)
    assert error.value.code == 2


class PageGraph:
    """Finite read-only graph; browser behavior is covered by the manual harness."""

    def __init__(self):
        self.url = "http://example.test/"
        self._crawl_session = self
        self.origin = "http://example.test"
        self.complete = True
        self.findings = []
        self.graph = {
            "/": ["/one#first", "/one#second", "/two?x=1", "/two?x=2", "/admin/", "https://elsewhere/"],
            "/one": ["/three"],
            "/three": ["/four"],
            "/four": ["/five"],
        }

    def navigate(self, url, parent=None, depth=0):
        self.url = url

    def evaluate(self, expression):
        links = self.graph.get(self.url.removeprefix(self.origin), [])
        return {
            "links": [crawl.urljoin(self.url, link) for link in links],
            "text": "",
            "teaching": "",
            "title": "Example",
            "traceback": False,
        }

    def add(self, category, message, **kwargs):
        self.findings.append(crawl._finding("alice", self.url, category, message))

    def fail(self, message, url=None):
        self.complete = False
        self.add("protocol", message)


def test_breadth_first_depth_three_preserves_queries_and_deduplicates_fragments():
    page = PageGraph()
    row = crawl.crawl_pages(page, page.url, actor="alice", max_depth=3, max_pages=20)
    assert [item["url"].removeprefix(page.origin) for item in row["visited"]] == [
        "/",
        "/one",
        "/two?x=1",
        "/two?x=2",
        "/three",
        "/four",
    ]
    assert [item["depth"] for item in row["visited"]] == [0, 1, 1, 1, 2, 3]
    assert row["visited"][-1]["parent_url"] == page.origin + "/three"
    assert row["complete"]


def test_page_cap_reports_incomplete_traversal():
    page = PageGraph()
    row = crawl.crawl_pages(page, page.url, actor="alice", max_depth=3, max_pages=1)
    assert len(row["visited"]) == 1
    assert not row["complete"]
    assert any("page" in finding["message"].lower() for finding in page.findings)


@pytest.mark.parametrize(
    "url",
    [
        "http://localhost:8123/%61dmin/",
        "http://localhost:8123/safe/%2e%2e/admin/",
        "http://localhost:8123/%2561dmin/",
        "http://localhost:8123/a%2flogout/",
        "http://localhost:8123/a%5cadmin/",
        "http://@localhost:8123/",
        "http://localhost:8123/%00/",
        "http://localhost:8123:99/",
        "http://localhost:8123/\nadmin/",
    ],
)
def test_ambiguous_and_normalized_forbidden_urls_are_rejected(url):
    assert not crawl.allowed_navigation(url, "http://localhost:8123")


@pytest.mark.parametrize(
    "url,origin",
    [
        ("http://EXAMPLE.test:80/ok?x=1#fragment", "http://example.test"),
        ("https://example.test/ok", "https://example.test:443"),
        ("http://[::1]:8000/ok", "http://[::1]:8000"),
        ("http://localhost:8123/administrator/", "http://localhost:8123"),
    ],
)
def test_origin_normalization_preserves_safe_urls(url, origin):
    assert crawl.allowed_navigation(url, origin)


def test_literal_zero_port_is_not_the_default_port():
    assert not crawl.allowed_navigation("http://example.test:0/", "http://example.test")


@pytest.mark.parametrize(
    "text,teaching,title,traceback,categories",
    [
        ("ordinary", "{% teaching %}", "Page", False, {"teaching-source"}),
        ("{{ escaped }}", "{% teaching %}", "Page", False, {"teaching-source", "template-marker"}),
        ("failure", "", "TemplateSyntaxError at /", True, {"template-error"}),
        ("TemplateDoesNotExist", "", "Page", False, {"template-marker"}),
    ],
)
def test_template_classification_excludes_only_the_teaching_region(text, teaching, title, traceback, categories):
    page = PageGraph()
    crawl._template_findings(page, {"text": text, "teaching": teaching, "title": title, "traceback": traceback})
    assert {finding["category"] for finding in page.findings} == categories


def test_new_actor_traversal_does_not_inherit_visited_state():
    page = PageGraph()
    first = crawl.crawl_pages(page, page.origin + "/", actor="alice", max_depth=3, max_pages=20)
    second = crawl.crawl_pages(page, page.origin + "/", actor="bob", max_depth=3, max_pages=20)
    assert first["visited"] == second["visited"]
    assert first["actor"] != second["actor"]


def test_forbidden_start_cannot_return_a_complete_empty_crawl():
    page = PageGraph()
    row = crawl.crawl_pages(page, page.origin + "/admin/", actor="alice", max_depth=3, max_pages=20)
    assert not row["complete"]
    assert row["visited"] == []


def test_report_write_failure_returns_incomplete_exit_two(tmp_path, monkeypatch, capsys):
    def failed_setup(*_):
        raise RuntimeError("Intentional setup failure")

    monkeypatch.setattr(crawl, "_example_server", failed_setup)
    assert crawl.main(["--report", str(tmp_path)]) == 2
    receipt = json.loads(capsys.readouterr().out)
    assert not receipt["complete"]
    assert "Cannot write report" in receipt["findings"][-1]["message"]
