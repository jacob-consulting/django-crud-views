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
    def test_navbar_is_reachable(self):
        with TemporaryDirectory() as site_dir:
            reachable = _reachable_sources(ROOT / "mkdocs.yml", site_dir)
        self.assertIn("reference/navbar.md", reachable)
