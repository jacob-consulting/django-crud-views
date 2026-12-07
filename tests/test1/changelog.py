"""Shared current-release selection for documentation contracts."""

import re
from pathlib import Path


def current_release_section(text: str | None = None) -> str:
    """Return the first literal ``## `` section body, retaining its exact content."""
    if text is None:
        text = (Path(__file__).resolve().parents[2] / "CHANGELOG.md").read_text(encoding="utf-8")
    match = re.search(r"^## [^\n]*(?:\n|\Z)(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
    if match is None:
        raise ValueError("Changelog has no level-two release heading ('## ').")
    return match[1]
