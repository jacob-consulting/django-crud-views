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
        ("## Unreleased\n\n## 1.0.0rc1\nold\n", "\n"),
        ("## Unreleased\n### Fixed\nnew fix\n## 1.0.0rc1\nold\n", "### Fixed\nnew fix\n"),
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
    assert "### Maintenance\n" in current_release_section(*args, version="1.0.0rc1")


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


@pytest.mark.parametrize(
    "text, expected",
    [
        ("## 1.0.0rc1\nbody\n", "body\n"),
        ("## 1.0.0rc1 — 2026-12-07\nbody\n", "body\n"),
        ("## Unreleased\n\n## 1.0.0rc1\nbody\n## Older\nold\n", "body\n"),
        (
            "## Unreleased\n### Fixed\nnew\n## 1.0.0\nreleased\n## 1.0.0rc1 — 2026-12-07\nbody\n## Older\nold",
            "body\n",
        ),
        ("## 1.0.0rc10\nwrong prefix\n## 1.0.0rc1\nright version\n", "right version\n"),
        (
            "## Unreleased\r\n\r\n## 1.0.0rc1 — 2026-12-07\r\n\r\n  Grüße 🚀  \r\n\tCafé\r\n## Older\r\nold",
            "\r\n  Grüße 🚀  \r\n\tCafé\r\n",
        ),
        ("## 1.0.0rc1", ""),
        ("## 1.0.0rc1\nbody without trailing newline", "body without trailing newline"),
    ],
)
def test_current_release_section_selects_exact_version(text, expected):
    assert current_release_section(text, version="1.0.0rc1") == expected


@pytest.mark.parametrize(
    "text",
    [
        "",
        "## Unreleased\nnew\n## 1.0.0\nreleased\n",
        "## 1.0.0rc10\nwrong prefix\n",
        "## 1x0x0rc1\nnot a literal version\n",
        "## 1.0.0rc1 extra\nwrong suffix\n",
        "### 1.0.0rc1\n ## 1.0.0rc1\n##1.0.0rc1\n",
    ],
)
def test_current_release_section_requires_requested_version(text):
    with pytest.raises(ValueError, match=r"1\.0\.0rc1"):
        current_release_section(text, version="1.0.0rc1")


def test_current_release_section_never_rereads_supplied_text_for_version(monkeypatch):
    def unexpected_read(*args, **kwargs):
        raise AssertionError("Supplied changelog text must not read the repository")

    monkeypatch.setattr(Path, "read_text", unexpected_read)
    assert current_release_section("## 1.0.0rc1\nGrüße\n", version="1.0.0rc1") == "Grüße\n"


def test_current_release_section_version_is_keyword_only():
    with pytest.raises(TypeError):
        current_release_section("## 1.0.0rc1\nbody\n", "1.0.0rc1")


def test_unreleased_default_manager_fix_keeps_published_release_accessible():
    release = current_release_section()
    assert release == current_release_section(version="Unreleased")
    breaking = release.split("### Breaking\n", 1)[1].split("\n### ", 1)[0]
    assert "(#481)" in breaking
    assert "docs/migrating-1.0.md#default-model-managers" in breaking
    assert "### Fixed\n" in release
    assert "(#481)" in release
    assert "configured default manager" in release
    assert "renamed" in release
    assert "filtered" in release
    assert "Guardian" in release
    assert "### Maintenance\n" in current_release_section(version="1.0.0rc1")
