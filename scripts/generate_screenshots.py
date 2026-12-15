"""Regenerate tutorial screenshots from the live example app.

Usage (from the repo root):

    uv pip install --python .venv/bin/python playwright                     # once
    .venv/bin/python -m playwright install chromium                        # once
    .venv/bin/python scripts/generate_screenshots.py
    .venv/bin/python scripts/generate_screenshots.py --only tutorial-author-list

Use an environment with the installed package and the example dependencies.

Boots the seeded dev server on a scratch port, logs in as the demo user
``alice`` and captures the tutorial pages into docs/getting_started/assets/.
Re-run whenever the UI changes; commit the PNGs like normal files.
Also captures readme-hero.png, the README's hero image.
Also captures demo-bootstrap5-book-list.png, the Bootstrap 5 tile of the
live-demo row in the README and on the docs home page.
"""

import argparse
import struct
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import Locator, Page, expect, sync_playwright

PORT = 8123
BASE = f"http://127.0.0.1:{PORT}"
EXAMPLES_DIR = Path(__file__).resolve().parents[1] / "examples" / "bootstrap5"
ASSETS_DIR = Path(__file__).resolve().parents[1] / "docs" / "getting_started" / "assets"
VIEWPORT = {"width": 1280, "height": 800}
#: Matches the theme captures in docs/assets/theming/.
DEMO_TILE_VIEWPORT = {"width": 1440, "height": 1100}

#: (output name, path) -- pages reachable by direct URL
STATIC_PAGES = [
    ("tutorial-home", "/"),
    ("tutorial-author-list", "/library/author/"),
    ("tutorial-author-create", "/library/author/create/"),
    ("tutorial-book-list", "/library/book/"),
]
CAPTURES = [name for name, _ in STATIC_PAGES] + [
    "readme-hero",
    "tutorial-author-detail",
    "tutorial-author-update",
    "tutorial-author-delete",
    "demo-bootstrap5-book-list",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", nargs="+", choices=CAPTURES, help="Capture only these existing output stems")
    return parser.parse_args()


def wait_for_server(timeout: float = 30.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            urllib.request.urlopen(f"{BASE}/login/", timeout=1)
            return
        except OSError:
            time.sleep(0.3)
    raise RuntimeError(f"server on {BASE} did not come up")


def manage(*args: str) -> list[str]:
    """Command line for an examples-project management command."""
    return [sys.executable, "manage.py", *args]


def navigate(page: Page, path: str) -> None:
    response = page.goto(f"{BASE}{path}")
    if response is None or response.status != 200:
        raise RuntimeError(f"Expected HTTP 200 for {path}; got {response.status if response else 'no response'}")
    page.wait_for_load_state("networkidle")
    page.evaluate("document.fonts.ready")


def expand_filter(page: Page) -> None:
    # Expanded state persists in the session across captures.
    if page.locator("#cv-filter-toggle").get_attribute("aria-expanded") != "true":
        page.locator("#cv-filter-toggle").click()
    expect(page.locator("#filter-form input[name=first_name]")).to_be_visible()
    expect(page.locator("#filter-form input[name=last_name]")).to_be_visible()
    page.wait_for_function(
        "document.querySelector('#filter-collapse').classList.contains('show') "
        "&& !document.querySelector('#filter-collapse').classList.contains('collapsing')"
    )


def ursula_row(page: Page) -> Locator:
    # Filtering is needed because the seeded Author table spans several pages.
    navigate(page, "/library/author/?last_name=Guin")
    row = page.locator("table tbody tr").filter(has=page.get_by_role("cell", name="Ursula", exact=True))
    expect(row).to_have_count(1)
    expect(row.get_by_role("cell", name="Le Guin", exact=True)).to_be_visible()
    return row


def capture(page: Page, name: str, target: Locator | None = None, *, breadcrumb: bool = False) -> None:
    """Capture real content, retaining the Book breadcrumb when it teaches navigation."""
    page.mouse.move(0, 0)
    page.evaluate("document.activeElement.blur()")
    expect(page.locator(".tooltip:visible")).to_have_count(0)
    output = ASSETS_DIR / f"{name}.png"
    if target is None:
        page.screenshot(path=output)
    else:
        expect(target).to_be_visible()
        if breadcrumb:
            trail = page.locator("main .breadcrumb")
            expect(trail.get_by_role("link", name="Home", exact=True)).to_be_visible()
            page.evaluate("window.scrollTo(0, 0)")
            card_box, trail_box = target.bounding_box(), trail.bounding_box()
            if not card_box or not trail_box:
                raise RuntimeError(f"Missing card/breadcrumb bounds for {name} at {page.url}")
            page.screenshot(
                path=output,
                full_page=True,
                clip={
                    "x": card_box["x"],
                    "y": trail_box["y"],
                    "width": card_box["width"],
                    "height": card_box["y"] + card_box["height"] - trail_box["y"],
                },
            )
        else:
            target.screenshot(path=output)
    data = output.read_bytes()
    if len(data) <= 24 or data[:8] != b"\x89PNG\r\n\x1a\n" or not all(struct.unpack(">II", data[16:24])):
        raise RuntimeError(f"Empty or invalid capture: {output}")
    print(f"captured {name}.png  ({page.url})", flush=True)


def capture_author_page(page: Page, name: str) -> None:
    """Capture the Author form or detail state after following its real entry point."""
    card = page.locator("main > .card")
    if name == "tutorial-author-create":
        navigate(page, "/library/author/create/")
    else:
        row = ursula_row(page)
        action = "Update" if name == "tutorial-author-update" else "Show"
        row.get_by_role("link", name=f"{action} Author “Ursula Le Guin”", exact=False).click()
        page.wait_for_load_state("networkidle")
    if name == "tutorial-author-detail":
        expect(card.get_by_text("Ursula", exact=True)).to_be_visible()
        expect(card.get_by_text("Book Count", exact=True)).to_be_visible()
        expect(card.get_by_text("2 Number of books (computed on the view)", exact=True)).to_be_visible()
        capture(page, name, card)
    else:
        form = card.locator("form")
        for field in ("first_name", "last_name", "pseudonym"):
            expect(form.locator(f"[name={field}]")).to_be_visible()
        if name == "tutorial-author-update":
            expect(form.locator("[name=first_name]")).to_have_value("Ursula")
            expect(form.locator("[name=last_name]")).to_have_value("Le Guin")
        expect(form.get_by_role("button", name="Save", exact=True)).to_be_visible()
        expect(form.get_by_role("link", name="Cancel", exact=True)).to_be_visible()
        capture(page, name, card.locator(":scope > .card-body"))


def capture_demo_tile(page: Page, name: str) -> None:
    """Capture the full Books list viewport at the size of the theme captures, then restore the viewport."""
    page.set_viewport_size(DEMO_TILE_VIEWPORT)
    try:
        navigate(page, "/library/book/")
        card = page.locator("main > .card")
        expect(page.locator("nav").get_by_role("link", name="Theming")).to_be_visible()
        expect(card.get_by_role("cell", name="A Wizard of Earthsea", exact=True)).to_be_visible()
        expect(card.get_by_role("cell", name="Ted Chiang", exact=True)).to_be_visible()
        expect(card.locator("table tbody tr")).to_have_count(10)
        if page.evaluate("document.documentElement.lang") != "en":
            raise RuntimeError(f"Expected an English page for {name}")
        if page.evaluate("window.scrollY") != 0:
            raise RuntimeError(f"Expected scroll position 0 for {name}")
        box = card.locator(".pagination").bounding_box()
        if not box or box["y"] + box["height"] > DEMO_TILE_VIEWPORT["height"]:
            raise RuntimeError(f"Expected the pagination inside the viewport for {name}; got {box}")
        capture(page, name)
        size = struct.unpack(">II", (ASSETS_DIR / f"{name}.png").read_bytes()[16:24])
        expected = (DEMO_TILE_VIEWPORT["width"], DEMO_TILE_VIEWPORT["height"])
        if size != expected:
            raise RuntimeError(f"Expected {name}.png to be {expected}; got {size}")
    finally:
        page.set_viewport_size(VIEWPORT)


def capture_page(page: Page, name: str) -> None:
    """Prepare one of the fixed screenshot targets and capture its settled state."""
    card = page.locator("main > .card")
    if name == "demo-bootstrap5-book-list":
        capture_demo_tile(page, name)
    elif name == "tutorial-home":
        navigate(page, "/")
        capture(page, name)
    elif name in {"tutorial-author-list", "readme-hero"}:
        if name == "tutorial-author-list":
            ursula_row(page)
        else:
            navigate(page, "/library/author/?reset_filter=true")
        expand_filter(page)
        expect(card.locator("table tbody tr").first).to_be_visible()
        capture(page, name, card if name == "tutorial-author-list" else None)
    elif name == "tutorial-book-list":
        navigate(page, "/library/book/")
        expect(card.get_by_role("cell", name="A Wizard of Earthsea", exact=True)).to_be_visible()
        expect(card.get_by_role("cell", name="Stanisław Lem", exact=True)).to_be_visible()
        expect(card.get_by_role("button", name="Move Book up", exact=True).first).to_be_visible()
        expect(card.get_by_role("button", name="Move Book down", exact=True).first).to_be_visible()
        capture(page, name, card, breadcrumb=True)
    elif name == "tutorial-author-delete":
        row = ursula_row(page)
        row.get_by_role("link", name="Delete Author “Ursula Le Guin”", exact=True).click()
        dialog = page.locator("#cv-modal-dialog")
        expect(dialog).to_be_visible()
        expect(dialog.get_by_text("Ursula Le Guin", exact=True)).to_be_visible()
        expect(dialog.get_by_text("Earthsea publishing contract", exact=True)).to_be_visible()
        expect(dialog.get_by_text("Deletion is blocked by protected relationships:")).to_be_visible()
        expect(dialog.get_by_role("link", name="Earthsea publishing contract")).to_have_count(0)
        expect(dialog.locator("form, input[type=submit], button[type=submit]")).to_have_count(0)
        capture(page, name, dialog)
        dialog.get_by_role("button", name="Close", exact=True).click()
        expect(dialog).not_to_be_visible()
    else:
        capture_author_page(page, name)


def main() -> None:
    selected = parse_args().only or CAPTURES
    subprocess.run(manage("migrate"), cwd=EXAMPLES_DIR, check=True, timeout=120)
    subprocess.run(manage("seed"), cwd=EXAMPLES_DIR, check=True, timeout=120)
    server = subprocess.Popen(manage("runserver", f"127.0.0.1:{PORT}", "--noreload"), cwd=EXAMPLES_DIR)
    try:
        wait_for_server()
        ASSETS_DIR.mkdir(parents=True, exist_ok=True)
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport=VIEWPORT)
            page.set_default_timeout(10000)
            page.set_default_navigation_timeout(30000)

            navigate(page, "/login/")
            page.fill("input[name=username]", "alice")
            page.fill("input[name=password]", "alice")
            page.get_by_role("button", name="Log In", exact=True).click()
            page.wait_for_load_state("networkidle")
            expect(page.locator("nav").get_by_text("alice", exact=True)).to_be_visible()

            for name in selected:
                print(f"Preparing {name}", flush=True)
                try:
                    capture_page(page, name)
                except Exception as error:
                    raise RuntimeError(f"Capture {name} failed at {page.url}: {error}") from error

            browser.close()
    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait(timeout=10)


if __name__ == "__main__":
    main()
