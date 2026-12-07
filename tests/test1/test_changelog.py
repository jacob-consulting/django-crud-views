"""Select the first literal release section without changing its body."""

from pathlib import Path

import pytest

from tests.test1.changelog import current_release_section


@pytest.mark.parametrize(
    "text, expected",
    [
        (
            "# Changelog\n\n## 1.0.0rc1 — 2026-12-07\n\n### Breaking\nGrüße 🚀\n\n## Older\nold\n",
            "\n### Breaking\nGrüße 🚀\n\n",
        ),
        ("## Future release\n  padded body  \n\tindented\n", "  padded body  \n\tindented\n"),
        ("## Empty\n## Older\nold\n", ""),
        ("## Empty\n\n## Older\nold\n", "\n"),
        ("## Empty", ""),
        ("## Release\nbody without trailing newline", "body without trailing newline"),
        ("### Preamble\n ## Indented\n##No space\n##\tTab\n## First\nbody\n", "body\n"),
        (
            "## First\n### Nested\n# Title\n ## Indented\n##No space\n##\tTab\n## Next\nold",
            "### Nested\n# Title\n ## Indented\n##No space\n##\tTab\n",
        ),
        ("## Édition\r\n\r\n### Modifications\r\nCafé\r\n## Older\r\nold", "\r\n### Modifications\r\nCafé\r\n"),
    ],
)
def test_current_release_section_preserves_first_body(text, expected):
    assert current_release_section(text) == expected


@pytest.mark.parametrize("text", ["", "# Changelog\nno release", "### Nested\n ## Indented\n##No space\n##\tTab\n"])
def test_current_release_section_requires_literal_heading(text):
    with pytest.raises(ValueError, match="release heading"):
        current_release_section(text)


@pytest.mark.parametrize("args", [(), (None,)])
def test_current_release_section_reads_repository_by_default(args):
    text = (Path(__file__).resolve().parents[2] / "CHANGELOG.md").read_text(encoding="utf-8")
    assert current_release_section(*args) == current_release_section(text)
    assert "### Maintenance\n" in current_release_section(*args)


@pytest.mark.parametrize("args", [(), (None,)])
def test_current_release_section_uses_utf8_repository_path(monkeypatch, args):
    def read_text(path, *, encoding):
        assert path == Path(__file__).resolve().parents[2] / "CHANGELOG.md"
        assert encoding == "utf-8"
        return "## Veröffentlichung 🚀\nGrüße\n"

    monkeypatch.setattr(Path, "read_text", read_text)
    assert current_release_section(*args) == "Grüße\n"


def test_current_release_section_never_rereads_supplied_text(monkeypatch):
    def unexpected_read(*args, **kwargs):
        raise AssertionError("Supplied changelog text must not read the repository")

    monkeypatch.setattr(Path, "read_text", unexpected_read)
    assert current_release_section("## Release\nchanged entry\n") == "changed entry\n"
    with pytest.raises(ValueError, match="release heading"):
        current_release_section("")
