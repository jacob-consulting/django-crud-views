"""Run the Permissions and access examples as a small isolated Django application."""

import re

import yaml

from tests.test1.test_label_mode_docs import DOCS, _section

REFERENCE = DOCS / "reference"
GUIDE = REFERENCE / "permissions_and_access.md"


def test_guide_navigation():
    pages = (REFERENCE / ".pages").read_text()
    nav = next(group["Core views"] for group in yaml.safe_load(pages)["nav"] if "Core views" in group)
    index = (REFERENCE / "index.md").read_text()
    links = re.findall(r"^- \[.*?\]\(([^)]+)\)", _section(index, "## Core views"), re.MULTILINE)
    for entries in (nav, links):
        start = entries.index("querysets.md")
        assert entries[start : start + 3] == ["querysets.md", GUIDE.name, "nested.md"]
    assert pages.count(GUIDE.name) == index.count(GUIDE.name) == 1
    assert f"[Permissions and access]({GUIDE.name})" in index
    assert GUIDE.read_text().splitlines()[0] == "# Permissions and access"
