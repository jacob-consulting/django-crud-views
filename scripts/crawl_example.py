"""Manually crawl the seeded example using disposable data and real Chromium.

Setup from the checkout root (Playwright is developer tooling, not a dependency)::

    uv venv /tmp/crud-crawl
    uv pip install --python /tmp/crud-crawl/bin/python '.[all,test,examples]' \
        -r requirements/demo.txt playwright
    /tmp/crud-crawl/bin/python -m playwright install chromium
    /tmp/crud-crawl/bin/python scripts/crawl_example.py --report /tmp/crawl.json

The child imports this checkout's src, regardless of the installed core version.
Only ordinary links in this example are covered, not arbitrary websites, delayed
interactions, form submission, or every application state. Each actor gets a new
nonpersistent context. No user browser profile or checkout database is used.
Redirected passive assets and extra browser windows are reported as incomplete;
the example's pinned passive assets are fetched and executed normally.
Exit 0: complete, no 5xx/JavaScript errors; 1: those errors; 2: incomplete/setup.
All helpers are private developer tooling, not a supported package API.
"""

import argparse
import json
import os
import posixpath
import secrets
import signal
import socket
import subprocess
import sys
import tempfile
import time
import tomllib
from collections import Counter, deque
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import unquote, urldefrag, urljoin, urlsplit
from urllib.request import ProxyHandler, build_opener

ROOT = Path(__file__).resolve().parents[1]
ACTORS = ("alice", "bob", "charlie", "developer")
REDIRECTS = {301, 302, 303, 307, 308}


def _origin(url):
    parsed = urlsplit(url)
    if (
        parsed.scheme not in {"http", "https"}
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
    ):
        raise ValueError("Not an ordinary HTTP origin")
    port = parsed.port if parsed.port is not None else (443 if parsed.scheme == "https" else 80)
    return parsed.scheme, parsed.hostname.lower(), port


def _path(url):
    path = urlsplit(url).path
    # Reject ambiguous encoded separators as well as decoded traversal. Repeated
    # decoding is bounded and fails closed, rather than guessing server behavior.
    for _ in range(5):
        decoded = unquote(path, errors="strict")
        if decoded == path:
            break
        path = decoded
    else:
        raise ValueError("Excessively encoded path")
    if "\\" in path or any(ord(char) < 32 for char in path):
        raise ValueError("Ambiguous path")
    return posixpath.normpath("/" + path.lstrip("/"))


def allowed_navigation(url: str, origin: str) -> bool:
    """Exact HTTP origin and normalized route boundary, before any request."""
    try:
        if any(ord(char) < 32 for char in url) or "\\" in url or _origin(url) != _origin(origin):
            return False
        return not {"admin", "logout"}.intersection(_path(url).split("/"))
    except (ValueError, UnicodeError):
        return False


def _finding(
    actor, url, category, message, *, parent_url=None, depth=0, final_url=None, redirect_chain=(), status=None
):
    return {
        "actor": actor,
        "url": url,
        "parent_url": parent_url,
        "depth": depth,
        "final_url": final_url or url,
        "redirect_chain": list(redirect_chain),
        "status": status,
        "category": category,
        "message": message,
    }


def _finish(report):
    report["counts"] = dict(Counter(item["category"] for item in report["findings"]))
    fatal = any(
        item["category"] in {"javascript", "pageerror"} or (item["status"] or 0) >= 500 for item in report["findings"]
    )
    report["exit_code"] = 2 if not report["complete"] else int(fatal)
    return report


def _check_runtime(receipt, expected, pid):
    for name, value in {**expected, "process_id": pid}.items():
        if receipt.get(name) != value:
            raise RuntimeError(f"Owned server provenance mismatch: {name}")


def _stop_child(child):
    if child is not None:
        if child.poll() is None:
            child.terminate()
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait(timeout=5)
        else:
            child.wait()


@contextmanager
def _example_server(source_sha, timeout):
    """Own the entire migrate → seed → serve lifetime, including failed setup."""
    with tempfile.TemporaryDirectory(prefix="crud-crawl-") as temporary:
        scratch = Path(temporary)
        expected = {
            "origin": str((ROOT / "src/crud_views/__init__.py").resolve()),
            "version": tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"],
            "source_sha": source_sha,
        }
        receipt_path = scratch / "runtime.json"
        # This executes inside *each actual Django process*, not the controller.
        settings = f"""from project.settings import *
import json, os, subprocess
from pathlib import Path
import crud_views
DATABASES = {{"default": {{"ENGINE": "django.db.backends.sqlite3", "NAME": {str(scratch / "db.sqlite3")!r}}}}}
MEDIA_ROOT = {str(scratch / "media")!r}
ALLOWED_HOSTS = ["127.0.0.1"]
CSRF_TRUSTED_ORIGINS = []
Path({str(receipt_path)!r}).write_text(json.dumps({{
    "origin": str(Path(crud_views.__file__).resolve()),
    "version": crud_views.__version__,
    "source_sha": subprocess.check_output(["git", "-C", {str(ROOT)!r}, "rev-parse", "HEAD"], text=True).strip(),
    "process_id": os.getpid(),
}}))
"""
        (scratch / "crawl_settings.py").write_text(settings)
        health_path = "__crawl_ready_" + secrets.token_hex(16) + "/"
        (scratch / "crawl_urls.py").write_text(
            "import json, os\nfrom pathlib import Path\nfrom django.http import JsonResponse\n"
            "from django.urls import path\nfrom project.urls import urlpatterns\n"
            "def ready(request):\n"
            f"    receipt = json.loads(Path({str(receipt_path)!r}).read_text())\n"
            "    receipt['process_id'] = os.getpid()\n    return JsonResponse(receipt)\n"
            f"urlpatterns = [path({health_path!r}, ready), *urlpatterns]\n"
        )
        with (scratch / "crawl_settings.py").open("a") as settings_file:
            settings_file.write("ROOT_URLCONF = 'crawl_urls'\n")
        environment = dict(os.environ)
        environment.update(
            PYTHONPATH=os.pathsep.join(map(str, (ROOT / "src", ROOT / "examples/bootstrap5", scratch))),
            DJANGO_SETTINGS_MODULE="crawl_settings",
            PYTHONUNBUFFERED="1",
        )
        command = [sys.executable, str(ROOT / "examples/bootstrap5/manage.py")]
        child = None
        ready = False
        # Seed stdout contains demo passwords; never include it in diagnostics.
        with (scratch / "server.stderr").open("w+b") as stderr:
            try:
                for args in (("migrate", "--noinput"), ("seed",)):
                    subprocess.run(
                        command + list(args),
                        env=environment,
                        cwd=ROOT,
                        stdout=subprocess.DEVNULL,
                        stderr=stderr,
                        check=True,
                        timeout=max(120, timeout),
                    )
                users = subprocess.check_output(
                    [
                        sys.executable,
                        "-c",
                        "import django; django.setup(); import json; "
                        "from project.seeding import DEMO_USERS; print(json.dumps(DEMO_USERS))",
                    ],
                    env=environment,
                    cwd=ROOT,
                    stderr=stderr,
                    text=True,
                    timeout=timeout,
                )
                accounts = {name: password for name, password, superuser in json.loads(users) if not superuser}
                if set(accounts) != set(ACTORS):
                    raise RuntimeError("Seeded actor contract changed")
                receipt_path.unlink(missing_ok=True)
                with socket.socket() as reservation:
                    reservation.bind(("127.0.0.1", 0))
                    port = reservation.getsockname()[1]
                origin = f"http://127.0.0.1:{port}"
                child = subprocess.Popen(
                    [*command, "runserver", f"127.0.0.1:{port}", "--noreload"],
                    env=environment,
                    cwd=ROOT,
                    stdout=subprocess.DEVNULL,
                    stderr=stderr,
                )
                deadline = time.monotonic() + timeout
                opener = build_opener(ProxyHandler({}))
                while True:
                    if child.poll() is not None:
                        raise RuntimeError("Owned server exited before readiness (including bind failure)")
                    if receipt_path.exists():
                        runtime = json.loads(receipt_path.read_text())
                        _check_runtime(runtime, expected, child.pid)
                        try:
                            with opener.open(origin + "/" + health_path, timeout=0.5) as response:
                                observed = json.load(response)
                            _check_runtime(observed, expected, child.pid)
                            if child.poll() is None:
                                break
                        except OSError:
                            pass
                    if time.monotonic() >= deadline:
                        raise RuntimeError("Owned server readiness timed out")
                    time.sleep(0.05)
                ready = True
                yield origin, accounts, runtime
            except Exception as error:
                _stop_child(child)
                child = None
                if not ready:
                    stderr.flush()
                    stderr.seek(0, os.SEEK_END)
                    stderr.seek(max(0, stderr.tell() - 4096))
                    diagnostic = stderr.read().decode("utf-8", errors="replace").strip()
                    if diagnostic:
                        raise RuntimeError(f"{error}\nSetup stderr (last 4096 bytes):\n{diagnostic}") from error
                raise
            finally:
                _stop_child(child)


class _Session:
    """One actor, one context, one bounded navigation at a time."""

    def __init__(self, page, origin, actor, timeout=30):
        self.page, self.origin, self.actor, self.timeout = page, origin, actor, timeout
        self.findings = []
        self.complete = True
        self.login_post = False
        self.url, self.parent, self.depth = origin + "/", None, 0
        self.chain = []
        self.pending = None
        self.deadline = time.monotonic() + timeout
        page.set_default_timeout(timeout * 1000)
        page.context.route("**/*", self._route)
        page.on("response", self._response)
        page.on("requestfailed", lambda request: self.add("network", request.failure, url=request.url))
        page.on("pageerror", lambda error: self.add("pageerror", str(error)))
        # Runtime events identify executed console calls even when the text mimics
        # Chrome's resource diagnostics. No text-based suppression of errors.
        self.cdp = page.context.new_cdp_session(page)
        self.cdp.on("Runtime.consoleAPICalled", self._console)
        self.cdp.on("Log.entryAdded", self._browser_log)
        self.cdp.send("Runtime.enable")
        self.cdp.send("Log.enable")

    def add(self, category, message, *, url=None, status=None):
        self.findings.append(
            _finding(
                self.actor,
                url or self.url,
                category,
                message,
                parent_url=self.parent,
                depth=self.depth,
                final_url=self.page.url if self.page.url != "about:blank" else self.url,
                redirect_chain=self.chain,
                status=status,
            )
        )

    def fail(self, message, url=None):
        self.complete = False
        self.add("protocol", message, url=url)

    def _response(self, response):
        if response.status >= 400:
            self.add("http", f"HTTP {response.status}", url=response.url, status=response.status)

    def _console(self, event):
        if event["type"] in {"error", "assert"}:
            message = " ".join(str(arg.get("value", arg.get("description", arg["type"]))) for arg in event["args"])
            self.add("javascript", message)

    def _browser_log(self, event):
        entry = event["entry"]
        if entry["level"] == "error":
            self.add("network" if entry["source"] == "network" else "browser", entry["text"], url=entry.get("url"))

    def _route(self, route):
        request = route.request
        document = request.is_navigation_request()
        url = request.url
        login = self.login_post and document and request.method == "POST" and url == self.origin + "/login/"
        if request.method not in {"GET", "HEAD"} and not login:
            self.fail(f"Blocked method {request.method}", url)
            route.abort()
            return
        if document and not allowed_navigation(url, self.origin):
            self.fail("Blocked document navigation", url)
            route.abort()
            return
        if document and request.frame.page != self.page:
            self.fail("Additional browser window is outside this crawl", url)
            route.abort()
            return
        if not document and _origin(url) == _origin(self.origin) and not allowed_navigation(url, self.origin):
            self.fail("Blocked resource route", url)
            route.abort()
            return
        if login:
            self.login_post = False
        if document:
            if url in self.chain or len(self.chain) >= 11:
                self.fail("Document redirect loop or hop limit", url)
                route.abort()
                return
            self.chain.append(url)
        try:
            response = route.fetch(max_redirects=0, timeout=self.remaining())
            if response.status in REDIRECTS:
                target = urldefrag(urljoin(url, response.headers.get("location", "")))[0]
                if not allowed_navigation(target, self.origin):
                    self.fail("Blocked redirect destination", target)
                    route.abort()
                elif document:
                    self.pending = target
                    # The browser never receives an unchecked 3xx. The controller
                    # performs a fresh guarded GET, preserving the final page URL.
                    route.fulfill(status=200, content_type="text/html", body="")
                else:
                    self.fail("Unsupported passive-asset redirect", target)
                    route.abort()
                return
            route.fulfill(response=response)
        except Exception as error:
            self.fail(f"Request failed: {error}", url)
            route.abort()

    def settle(self):
        for _ in range(11):
            self.page.wait_for_load_state("networkidle", timeout=self.remaining())
            if self.pending is None:
                return
            target, self.pending = self.pending, None
            self.page.goto(target, wait_until="load", timeout=self.remaining())
        raise RuntimeError("Redirect hop limit")

    def remaining(self):
        remaining = self.deadline - time.monotonic()
        if remaining <= 0:
            raise RuntimeError("Navigation timed out")
        return remaining * 1000

    def navigate(self, url, parent=None, depth=0):
        self.url, self.parent, self.depth, self.chain, self.pending = url, parent, depth, [], None
        self.deadline = time.monotonic() + self.timeout
        first_finding = len(self.findings)
        try:
            self.page.goto(url, wait_until="load", timeout=self.remaining())
            self.settle()
            if not allowed_navigation(self.page.url, self.origin):
                raise RuntimeError("Unexpected final document URL")
        finally:
            for finding in self.findings[first_finding:]:
                finding.update(final_url=self.page.url, redirect_chain=list(self.chain))


def _login(session, password):
    session.navigate(session.origin + "/login/")
    session.page.locator('[name="username"]').fill(session.actor)
    session.page.locator('[name="password"]').fill(password)
    session.chain = []
    session.deadline = time.monotonic() + session.timeout
    session.login_post = True
    try:
        session.page.locator('[name="login"]').click()
        session.settle()
    finally:
        session.login_post = False
    if (
        urlsplit(session.page.url).path != "/"
        or session.page.locator(".navbar-text").inner_text().strip() != session.actor
    ):
        raise RuntimeError(f"Login failed for {session.actor}")


def crawl_pages(page, start_url: str, *, actor: str, max_depth: int, max_pages: int) -> dict:
    session = page._crawl_session
    if not allowed_navigation(start_url, session.origin):
        session.fail("Forbidden crawl start", start_url)
        return {"actor": actor, "visited": [], "complete": False}
    queue = deque([(urldefrag(start_url)[0], None, 0)])
    seen, visited = set(), []
    while queue:
        url, parent, depth = queue.popleft()
        if url in seen or not allowed_navigation(url, session.origin):
            continue
        if len(visited) >= max_pages:
            session.fail("Page cap exhausted with unvisited links", url)
            break
        seen.add(url)
        try:
            session.navigate(url, parent, depth)
            final_url = urldefrag(page.url)[0]
            seen.add(final_url)
            visited.append({"url": url, "final_url": final_url, "parent_url": parent, "depth": depth})
            snapshot = page.evaluate("""() => {
                const body = document.body.cloneNode(true);
                const teaching = body.querySelector('#snippet-panels');
                const teachingText = teaching?.textContent || '';
                teaching?.remove();
                body.querySelectorAll('script, style').forEach(node => node.remove());
                return {
                    links: Array.from(document.querySelectorAll('a[href]:not([download])'), a => a.href),
                    text: body.textContent, teaching: teachingText, title: document.title,
                    traceback: !!document.querySelector('#traceback, .traceback')
                };
            }""")
            _template_findings(session, snapshot)
            if not session.complete:
                break
            if depth < max_depth:
                for link in snapshot["links"]:
                    target = urldefrag(urljoin(final_url, link))[0]
                    if target not in seen and allowed_navigation(target, session.origin):
                        queue.append((target, final_url, depth + 1))
        except Exception as error:
            session.fail(f"Navigation failed: {error}", url)
            break
    return {"actor": actor, "visited": visited, "complete": session.complete}


def _template_findings(session, snapshot):
    markers = ("{%", "{{", "TemplateSyntaxError", "TemplateDoesNotExist", "VariableDoesNotExist")
    if any(marker in snapshot["teaching"] for marker in markers):
        session.add("teaching-source", "Template source inside #snippet-panels")
    if snapshot["traceback"] and any(marker in snapshot["title"] for marker in markers[2:]):
        session.add("template-error", "Rendered Django technical template error")
    elif any(marker in snapshot["text"] for marker in markers):
        session.add("template-marker", "Uncertain template remnant outside #snippet-panels")


def _positive(value):
    number = float(value)
    if not 0 < number < float("inf"):
        raise argparse.ArgumentTypeError("must be positive and finite")
    return number


def _crawl_actor(browser, origin, actor, password, *, timeout, max_depth, max_pages):
    context = browser.new_context(service_workers="block")
    session = None
    findings = []
    try:
        page = context.new_page()
        session = _Session(page, origin, actor, timeout)
        page._crawl_session = session
        _login(session, password)
        row = crawl_pages(page, origin + "/", actor=actor, max_depth=max_depth, max_pages=max_pages)
    except Exception as error:
        row = {"actor": actor, "visited": [], "complete": False}
        findings.append(_finding(actor, origin, "execution", str(error)))
    finally:
        if session:
            findings.extend(session.findings)
        context.close()
    return row, findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--user", action="append", choices=ACTORS)
    parser.add_argument("--max-depth", type=int, choices=range(4), default=3)
    parser.add_argument("--max-pages", type=int, default=2000)
    parser.add_argument("--timeout", type=_positive, default=30)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args(argv)
    if args.max_pages < 1:
        parser.error("--max-pages must be positive")
    report = {"source_sha": None, "runtime_core": None, "complete": False, "actors": [], "findings": []}
    try:
        from playwright.sync_api import sync_playwright

        report["source_sha"] = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
        with _example_server(report["source_sha"], args.timeout) as (origin, accounts, runtime):
            report["runtime_core"] = runtime
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch()
                try:
                    for actor in dict.fromkeys(args.user or ACTORS):
                        print(
                            f"Crawling {actor} (depth {args.max_depth}, cap {args.max_pages})...",
                            file=sys.stderr,
                            flush=True,
                        )
                        row, findings = _crawl_actor(
                            browser,
                            origin,
                            actor,
                            accounts[actor],
                            timeout=args.timeout,
                            max_depth=args.max_depth,
                            max_pages=args.max_pages,
                        )
                        report["actors"].append(row)
                        report["findings"].extend(findings)
                        print(
                            f"{actor}: {len(row['visited'])} pages, complete={row['complete']}, "
                            f"{len(findings)} findings",
                            file=sys.stderr,
                            flush=True,
                        )
                finally:
                    browser.close()
        report["complete"] = bool(report["actors"]) and all(row["complete"] for row in report["actors"])
    except (Exception, KeyboardInterrupt) as error:
        report["findings"].append(_finding(None, "", "setup", str(error) or "Interrupted"))
    _finish(report)
    if args.report:
        try:
            args.report.write_text(json.dumps(report, indent=2) + "\n")
        except OSError as error:
            report["complete"] = False
            report["findings"].append(_finding(None, "", "setup", f"Cannot write report: {error}"))
            _finish(report)
    print(json.dumps(report, indent=2))
    return report["exit_code"]


def _interrupt(_signum, _frame):
    raise KeyboardInterrupt


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, _interrupt)
    raise SystemExit(main())
