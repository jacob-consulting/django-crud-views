"""Docs-only navigation coverage; run with ``python -m unittest tests.docs_navigation``."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from mkdocs.config import load_config
from mkdocs.structure.files import get_files
from mkdocs.structure.nav import get_navigation

ROOT = Path(__file__).resolve().parents[1]


def _reachable_sources(config_path, site_dir):
    """Follow the configured plugins from root navigation to reachable Markdown sources."""
    config = load_config(config_file=str(config_path), site_dir=str(site_dir))
    config = config.plugins.on_config(config)
    files = config.plugins.on_files(get_files(config), config=config)
    nav = config.plugins.on_nav(get_navigation(files, config), config=config, files=files)

    def page_sources(items):
        for item in items:
            if item.is_page:
                yield item.file.src_uri
            elif item.is_section:
                yield from page_sources(item.children)

    return set(page_sources(nav.items))


class NavigationCoverageTests(unittest.TestCase):
    def test_all_markdown_pages_are_reachable(self):
        with TemporaryDirectory() as site_dir:
            config = load_config(config_file=str(ROOT / "mkdocs.yml"), site_dir=site_dir)
            docs_dir = Path(config.docs_dir)
            expected = {page.relative_to(docs_dir).as_posix() for page in docs_dir.rglob("*.md")}
            reachable = _reachable_sources(ROOT / "mkdocs.yml", site_dir)
        missing = expected - reachable
        self.assertFalse(missing, f"Markdown pages missing from root navigation: {sorted(missing)}")

    def assert_fixture_navigation(self, sources, *, reachable, missing):
        """Build a small, isolated docs tree and check its actual plugin navigation."""
        with TemporaryDirectory() as directory:
            root = Path(directory)
            config_path = root / "mkdocs.yml"
            config_path.write_text("site_name: Navigation fixture\nplugins:\n  - awesome-pages\n", encoding="utf-8")
            docs_dir = root / "docs"
            for name, content in sources.items():
                path = docs_dir / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
            expected = {page.relative_to(docs_dir).as_posix() for page in docs_dir.rglob("*.md")}
            actual = _reachable_sources(config_path, root / "site")
        self.assertEqual(actual, reachable)
        self.assertEqual(expected - actual, missing)

    def test_titled_nested_group_includes_explicit_page(self):
        self.assert_fixture_navigation(
            {
                ".pages": "nav:\n  - Home: index.md\n  - child\n",
                "index.md": "# Home\n",
                "child/.pages": "nav:\n  - Topics:\n      - First topic: first.md\n",
                "child/first.md": "# First\n",
            },
            reachable={"index.md", "child/first.md"},
            missing=set(),
        )

    def test_unlisted_sibling_is_missing_without_ellipsis(self):
        self.assert_fixture_navigation(
            {
                ".pages": "nav:\n  - index.md\n  - child\n",
                "index.md": "# Home\n",
                "child/.pages": "nav:\n  - first.md\n",
                "child/first.md": "# First\n",
                "child/rest.md": "# Rest\n",
            },
            reachable={"index.md", "child/first.md"},
            missing={"child/rest.md"},
        )

    def test_bare_ellipsis_includes_remaining_siblings(self):
        self.assert_fixture_navigation(
            {
                ".pages": "nav:\n  - index.md\n  - child\n",
                "index.md": "# Home\n",
                "child/.pages": "nav:\n  - first.md\n  - ...\n",
                "child/first.md": "# First\n",
                "child/rest.md": "# Rest\n",
            },
            reachable={"index.md", "child/first.md", "child/rest.md"},
            missing=set(),
        )

    def test_omitted_ancestor_hides_explicit_child_page(self):
        self.assert_fixture_navigation(
            {
                ".pages": "nav:\n  - index.md\n",
                "index.md": "# Home\n",
                "child/.pages": "nav:\n  - first.md\n",
                "child/first.md": "# First\n",
            },
            reachable={"index.md"},
            missing={"child/first.md"},
        )
