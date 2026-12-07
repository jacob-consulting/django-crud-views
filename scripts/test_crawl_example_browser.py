"""Manual real-Chromium controls for crawl_example.py (outside ordinary pytest).

Run with the isolated crawl interpreter::

    /tmp/crud-crawl/bin/python scripts/test_crawl_example_browser.py --report /tmp/controls.json

Exit zero means both passing and deliberately failing controls behaved as expected.
Receipts include observed fixture requests, never passwords or cookie headers.
The fixture uses the production session, login, traversal and classification paths.
"""

import argparse
import io
import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
from contextlib import contextmanager, redirect_stdout, suppress
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import crawl_example as crawl


@contextmanager
def _fixture():
    requests = []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def respond(self, status=200, body="<p>Ready</p>", **headers):
            encoded = body.encode()
            self.send_response(status)
            for name, value in {"Content-Type": "text/html", "Content-Length": str(len(encoded)), **headers}.items():
                self.send_header(name, value)
            self.end_headers()
            # The timeout control deliberately closes its connection.
            with suppress(BrokenPipeError, ConnectionResetError):
                self.wfile.write(encoded)

        def do_GET(self):
            cookies = SimpleCookie(self.headers.get("Cookie", ""))
            actor = cookies["actor"].value if "actor" in cookies else None
            requests.append({"server": self.server.server_port, "method": "GET", "path": self.path, "actor": actor})
            path = urlsplit(self.path).path
            external = f"http://127.0.0.1:{other.server_port}"
            redirects = {
                "/redirect/": "/hop/",
                "/hop/": "/final/path/",
                "/redirect-admin/": "/admin/",
                "/redirect-logout/": "/logout/",
                "/redirect-encoded/": "/safe/%2e%2e/%61dmin/",
                "/redirect-external/": external + "/forbidden-target/",
                "/multi-forbidden/": "/redirect-external/",
                "/loop/": "/loop/",
            }
            if path in redirects:
                self.respond(302, "", Location=redirects[path])
            elif path.startswith("/hops/"):
                number = int(path.strip("/").split("/")[1])
                self.respond(302, "", Location=f"/hops/{number + 1}/")
            elif path == "/login/":
                self.respond(
                    body='<form method="post"><input name="username"><input name="password">'
                    '<button name="login">Login</button></form>'
                )
            elif path == "/":
                self.respond(body=f'<span class="navbar-text">{actor or "anonymous"}</span><p>Home</p>')
            elif path == "/403/":
                self.respond(403, '<img src="/403-resource/">Denied')
            elif path == "/403-resource/":
                self.respond(403)
            elif path == "/500/":
                self.respond(500)
            elif path == "/500-resource/":
                self.respond(body='<img src="/500/">')
            elif path == "/console/":
                self.respond(
                    body="<script>console.error('Failed to load resource: "
                    "the server responded with a status of 403 (Forbidden)')</script>"
                )
            elif path == "/exception/":
                self.respond(body="<script>throw new Error('uncaught control')</script>")
            elif path == "/passive/":
                self.respond(body=f'<script src="{external}/passive.js"></script>')
            elif path == "/passive.js":
                self.respond(body="window.passiveLoaded = true;", **{"Content-Type": "application/javascript"})
            elif path == "/teaching/":
                self.respond(body='<div id="snippet-panels"><pre>{% source %}</pre></div><p>{{ uncertain }}</p>')
            elif path == "/technical/":
                self.respond(body='<title>TemplateSyntaxError at /</title><div id="traceback">bad template</div>')
            elif path == "/final/path/":
                self.respond(body='<a href="child/">Relative child</a>')
            elif path == "/anchors/":
                self.respond(
                    body=f'<a href="/admin/">admin</a><a href="/logout/">logout</a>'
                    f'<a href="{external}/forbidden-target/">off origin</a>'
                    '<a href="/safe/%2e%2e/%61dmin/">encoded</a>'
                )
            elif path == "/meta/":
                self.respond(body='<meta http-equiv="refresh" content="0;url=/admin/">')
            elif path == "/script-nav/":
                self.respond(body=f"<script>location.href={json.dumps(external + '/forbidden-target/')}</script>")
            elif path == "/script-redirect/":
                self.respond(body='<script>location.href="/redirect-admin/"</script>')
            elif path == "/script-encoded/":
                self.respond(body='<script>location.href="/safe/%2e%2e/%61dmin/"</script>')
            elif path == "/methods/":
                self.respond(
                    body="""<script>
                    for (const method of ['POST', 'PUT', 'PATCH', 'DELETE'])
                        fetch('/write/', {method}).catch(() => {});
                    fetch('/login/', {method: 'POST'}).catch(() => {});
                    navigator.sendBeacon('/beacon/', 'control');
                    </script>"""
                )
            elif path == "/slow/":
                time.sleep(2)
                self.respond()
            elif path.startswith("/depth/"):
                number = int(path.strip("/").split("/")[1])
                self.respond(body=f'<a href="/depth/{number + 1}/">Next</a>')
            elif path == "/clean/":
                self.respond(
                    body='<a href="/depth/1/#one">One</a><a href="/depth/1/#two">Again</a>'
                    '<a href="/query/?x=1">Q1</a><a href="/query/?x=2">Q2</a>'
                )
            else:
                self.respond()

        def do_POST(self):
            requests.append({"server": self.server.server_port, "method": self.command, "path": self.path})
            body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            values = parse_qs(body.decode())
            actor = values.get("username", [""])[0]
            if self.path == "/login/" and actor in crawl.ACTORS and values.get("password") == [actor]:
                self.respond(302, "", Location="/", **{"Set-Cookie": f"actor={actor}; Path=/; HttpOnly"})
            else:
                self.respond(403)

        do_PUT = do_POST
        do_PATCH = do_POST
        do_DELETE = do_POST

    server, other = (ThreadingHTTPServer(("127.0.0.1", 0), Handler) for _ in range(2))
    threads = [threading.Thread(target=item.serve_forever, daemon=True) for item in (server, other)]
    for thread in threads:
        thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}", requests
    finally:
        for item, thread in zip((server, other), threads, strict=True):
            item.shutdown()
            item.server_close()
            thread.join(timeout=3)


def _browser_controls(browser, origin, requests):
    controls = []
    cases = [
        ("clean", "/clean/", 0),
        ("anchors", "/anchors/", 0),
        ("permission", "/403/", 0),
        ("server-error", "/500/", 1),
        ("resource-error", "/500-resource/", 1),
        ("console-mimics-network", "/console/", 1),
        ("uncaught", "/exception/", 1),
        ("external-passive-script", "/passive/", 0),
        ("teaching-and-remnant", "/teaching/", 0),
        ("technical-template", "/technical/", 0),
        ("redirect-relative", "/redirect/", 0),
        ("direct-admin", "/redirect-admin/", 2),
        ("direct-logout", "/redirect-logout/", 2),
        ("encoded-redirect", "/redirect-encoded/", 2),
        ("external-redirect", "/redirect-external/", 2),
        ("multi-hop-forbidden", "/multi-forbidden/", 2),
        ("meta-navigation", "/meta/", 2),
        ("javascript-navigation", "/script-nav/", 2),
        ("javascript-redirect", "/script-redirect/", 2),
        ("javascript-encoded", "/script-encoded/", 2),
        ("automatic-writes", "/methods/", 2),
        ("redirect-loop", "/loop/", 2),
        ("redirect-hop-cap", "/hops/0/", 2),
        ("page-cap", "/clean/", 2),
        ("timeout", "/slow/", 2),
    ]
    for name, path, expected in cases:
        start = len(requests)
        context = browser.new_context(service_workers="block")
        try:
            page = context.new_page()
            session = crawl._Session(page, origin, "alice", timeout=0.8 if name == "timeout" else 10)
            page._crawl_session = session
            row = crawl.crawl_pages(
                page, origin + path, actor="alice", max_depth=3, max_pages=1 if name == "page-cap" else 100
            )
            report = crawl._finish({"complete": row["complete"], "actors": [row], "findings": session.findings})
            report.update(name=name, expected_exit=expected, requests=requests[start:])
            assert report["exit_code"] == expected, report
            if name == "permission":
                assert sum(f["category"] == "http" and f["status"] == 403 for f in session.findings) == 2, report
                assert not any(f["category"] == "javascript" for f in session.findings), report
            if name == "console-mimics-network":
                assert any(f["category"] == "javascript" for f in session.findings), report
            if name == "teaching-and-remnant":
                assert {"teaching-source", "template-marker"} <= set(report["counts"]), report
            if name == "technical-template":
                assert "template-error" in report["counts"], report
            if name == "redirect-relative":
                assert any(r["path"] == "/final/path/child/" for r in report["requests"]), report
                assert row["visited"][0]["final_url"] == origin + "/final/path/", report
            if name == "clean":
                assert [v["depth"] for v in row["visited"]] == [0, 1, 1, 1, 2, 3], report
            if name == "external-passive-script":
                assert page.evaluate("window.passiveLoaded") is True, report
            assert all(r["method"] == "GET" for r in report["requests"]), report
            assert all(
                r["server"] == urlsplit(origin).port
                or (name == "external-passive-script" and r["path"] == "/passive.js")
                for r in report["requests"]
            ), report
            assert not any(r["path"] in {"/admin/", "/logout/", "/write/", "/beacon/"} for r in report["requests"]), (
                report
            )
            controls.append(report)
        finally:
            context.close()
        assert context not in browser.contexts
        print(f"PASS {name}: exit {expected}", flush=True)

    for actor in crawl.ACTORS:
        context = browser.new_context(service_workers="block")
        try:
            assert not context.cookies()
            page = context.new_page()
            session = crawl._Session(page, origin, actor, 10)
            crawl._login(session, actor)
            assert page.locator(".navbar-text").inner_text() == actor
            controls.append({"name": f"isolated-login-{actor}", "complete": session.complete})
        finally:
            context.close()

    row, findings = crawl._crawl_actor(browser, origin, "alice", "wrong", timeout=2, max_depth=0, max_pages=1)
    failed_login = crawl._finish({"complete": row["complete"], "actors": [row], "findings": findings})
    assert failed_login["exit_code"] == 2, failed_login
    controls.append({"name": "failed-login", **failed_login})
    assert not browser.contexts
    return controls


def _lifecycle_controls():
    """Use actual owned Django children, not a second implementation of launch."""
    controls = []
    original_popen = subprocess.Popen
    children, storage = [], []

    def observe(*args, **kwargs):
        child = original_popen(*args, **kwargs)
        if "runserver" in args[0]:
            children.append(child)
            storage.append(Path(kwargs["env"]["PYTHONPATH"].split(os.pathsep)[-1]))
        return child

    with tempfile.TemporaryDirectory(prefix="crawl-stale-") as temporary:
        stale = Path(temporary) / "crud_views"
        stale.mkdir()
        (stale / "__init__.py").write_text('__version__ = "stale-installed-control"\n')
        with (
            patch.dict(os.environ, {"PYTHONPATH": temporary}),
            patch.object(crawl.subprocess, "Popen", observe),
        ):
            receipt = _main_receipt()
            runtime = receipt["runtime_core"]
            assert receipt["complete"] and receipt["exit_code"] == 0, receipt
            assert runtime["origin"] == str(crawl.ROOT / "src/crud_views/__init__.py")
            assert runtime["version"] != "stale-installed-control"
            controls.append({"name": "ambient-stale-core", **receipt})
    assert children and all(child.poll() is not None for child in children)
    assert all(not path.exists() for path in storage)

    # Each altered field passes through the very same readiness check used by main.
    for field in ("origin", "version", "source_sha", "process_id"):
        real_check = crawl._check_runtime

        def reject(receipt, expected, pid, field=field, real_check=real_check):
            real_check({**receipt, field: "mismatch-control"}, expected, pid)

        with patch.object(crawl, "_check_runtime", reject), patch.object(crawl.subprocess, "Popen", observe):
            receipt = _main_receipt()
            assert not receipt["complete"] and receipt["exit_code"] == 2, receipt
            assert field in receipt["findings"][-1]["message"], receipt
            controls.append({"name": f"server-mismatch-{field}", **receipt})
        assert all(child.poll() is not None for child in children)
        assert all(not path.exists() for path in storage)

    for mode in ("launch-failure", "bind-failure", "interrupted-login"):
        reservations = []

        def faulty_launch(command, *args, mode=mode, reservations=reservations, **kwargs):
            is_server = "runserver" in command
            if is_server and mode == "bind-failure":
                reservation = socket.socket()
                reservation.bind(("127.0.0.1", int(command[-2].split(":")[-1])))
                reservation.listen()
                reservations.append(reservation)
            actual = (
                [sys.executable, "-c", "raise SystemExit(4)"] if is_server and mode == "launch-failure" else command
            )
            child = original_popen(actual, *args, **kwargs)
            if is_server:
                children.append(child)
                storage.append(Path(kwargs["env"]["PYTHONPATH"].split(os.pathsep)[-1]))
            return child

        try:
            with patch.object(crawl.subprocess, "Popen", faulty_launch):
                if mode == "interrupted-login":
                    with patch.object(crawl, "_login", side_effect=KeyboardInterrupt):
                        receipt = _main_receipt()
                else:
                    receipt = _main_receipt()
            assert not receipt["complete"] and receipt["exit_code"] == 2, receipt
            controls.append({"name": mode, **receipt})
        finally:
            for reservation in reservations:
                reservation.close()
        assert all(child.poll() is not None for child in children)
        assert all(not path.exists() for path in storage)
    controls.append(
        {
            "name": "owned-cleanup",
            "processes": [child.pid for child in children],
            "reaped": True,
            "temporary_storage_removed": True,
        }
    )
    return controls


def _main_receipt():
    """Capture the real CLI return value and JSON, including setup failures."""
    output = io.StringIO()
    with redirect_stdout(output):
        code = crawl.main(["--user", "alice", "--max-depth", "0"])
    receipt = json.loads(output.getvalue())
    assert receipt["exit_code"] == code
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    from playwright.sync_api import sync_playwright

    report = {"complete": False, "controls": []}
    try:
        with _fixture() as (origin, requests), sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            report["browser_version"] = browser.version
            try:
                report["controls"] = _browser_controls(browser, origin, requests)
            finally:
                browser.close()
        report["controls"].extend(_lifecycle_controls())
        report["complete"] = True
    except Exception as error:
        report["error"] = str(error)
        raise
    finally:
        if args.report:
            args.report.write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS {len(report['controls'])} controls; Chromium {report['browser_version']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
