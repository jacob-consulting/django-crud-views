"""Pure developer-tool tests: no optional browser package or Django setup needed."""

import importlib.util
from pathlib import Path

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
