"""Shared current-release selection for documentation contracts."""

import re
from pathlib import Path


def current_release_section(text: str | None = None, *, version: str | None = None) -> str:
    """Return the first or explicitly named literal release body, retaining its exact content."""
    if text is None:
        text = (Path(__file__).resolve().parents[2] / "CHANGELOG.md").read_text(encoding="utf-8")
    heading = r"[^\n]*" if version is None else rf"{re.escape(version)}(?: — \d{{4}}-\d{{2}}-\d{{2}})?\r?"
    match = re.search(rf"^## {heading}(?:\n|\Z)(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
    if match is None:
        if version is not None:
            raise ValueError(f"Changelog has no level-two release heading for {version!r}.")
        raise ValueError("Changelog has no level-two release heading ('## ').")
    return match[1]
