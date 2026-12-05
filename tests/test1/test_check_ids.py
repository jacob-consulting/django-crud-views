"""Finite, nonexecuting inventory of check emissions and explicit reference rows."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ROOT / "docs/reference/check_ids.md"
NAMESPACES = {"viewset", "crud_views", "crud_views_guardian", "crud_views_workflow"}
FULL_ID = re.compile(r"(?:viewset|crud_views|crud_views_guardian|crud_views_workflow)\.[CEWID]\d{3}")


def _source_ids(root=ROOT):
    return set()


def _documented_ids(text):
    return set()


def _inventory_problems(source_ids, documented_ids):
    return []


def _fixture_source(tmp_path, source, name="crud_views/probe.py"):
    path = tmp_path / "src" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source)
    return path


def test_current_source_matches_reference():
    assert REFERENCE.is_file(), "Missing check-ID reference"
    assert _inventory_problems(_source_ids(), _documented_ids(REFERENCE.read_text())) == []


@pytest.mark.parametrize(
    "source, expected",
    [
        ('from django.core.checks import Error as Problem\nProblem("bad", id="crud_views.E001")', {"crud_views.E001"}),
        ('import django.core.checks as checks\nchecks.Warning("bad", id="crud_views.W001")', {"crud_views.W001"}),
        ('from django.core import checks\nchecks.Error("bad", id="crud_views.E001")', {"crud_views.E001"}),
        ('from django.core.checks import Error\nCODE = "crud_views.E354"\nError("bad", id=CODE)', {"crud_views.E354"}),
        ('from crud_views.lib.check import CheckExpression as C\nC(id="E220")', {"viewset.E220"}),
        ('from crud_views.lib.check import Check\nclass C(Check):\n    id: str = "E230"', {"viewset.E230"}),
        ('from django.core.checks import Error\nError("bad", id=f"experimental_navigation.{code}")', set()),
    ],
)
def test_supported_emission_forms(tmp_path, source, expected):
    # Use the actual helper declaration to establish the qualified namespace.
    _fixture_source(tmp_path, (ROOT / "src/crud_views/lib/check.py").read_text(), "crud_views/lib/check.py")
    baseline = _source_ids(tmp_path)
    _fixture_source(tmp_path, source, "crud_views_polymorphic/probe.py")
    assert _source_ids(tmp_path) - baseline == expected


def test_deleted_emitter_cannot_survive_as_decoy_text(tmp_path):
    source = '''from django.core.checks import Error
"""crud_views.E999"""
# crud_views.E999
UNUSED = "crud_views.E999"
hints = {"crud_views.E999": "old diagnostic"}
def unrelated(**kwargs): pass
unrelated(id="crud_views.E999")
class Other:
    id: str = "crud_views.E999"
'''
    path = _fixture_source(tmp_path, source + 'Error("bad", id="crud_views.E999")\n')
    assert _source_ids(tmp_path) == {"crud_views.E999"}
    path.write_text(source)
    assert _inventory_problems(_source_ids(tmp_path), {"crud_views.E999"}) == [
        "Empty source inventory",
        "Stale documented ID: crud_views.E999",
    ]


@pytest.mark.parametrize("expression", ["make_id()", '"crud_views." + code', "UNKNOWN", 'f"crud_views.{code}"'])
def test_unresolved_emission_fails_with_location(tmp_path, expression):
    _fixture_source(tmp_path, f'from django.core.checks import Error\nError("bad", id={expression})\n')
    with pytest.raises(AssertionError, match=r"probe.py:2: unsupported check ID"):
        _source_ids(tmp_path)


def test_source_is_never_executed(tmp_path):
    marker = tmp_path / "executed"
    _fixture_source(
        tmp_path,
        f"from pathlib import Path\nPath({str(marker)!r}).touch()\n"
        'raise RuntimeError("never run")\nfrom django.core.checks import Error\n'
        'Error("bad", id="crud_views.E999")',
    )
    assert _source_ids(tmp_path) == {"crud_views.E999"}
    assert not marker.exists()


def test_inventory_differences_are_sorted_and_not_count_based():
    assert _inventory_problems({"viewset.E001", "viewset.E002"}, {"viewset.E003", "viewset.E004"}) == [
        "Missing documented ID: viewset.E001",
        "Missing documented ID: viewset.E002",
        "Stale documented ID: viewset.E003",
        "Stale documented ID: viewset.E004",
    ]
    assert _inventory_problems(set(), set()) == ["Empty source inventory", "Empty documented inventory"]


def test_document_rows_are_explicit_and_order_independent():
    rows = ["| `viewset.E001` | First condition |", "| `crud_views.W001` | Second condition |"]
    for ordering in (rows, list(reversed(rows))):
        text = "| ID | Meaning |\n|---|---|\n" + "\n".join(ordering)
        text += "\nMention `crud_views.E999`.\n```markdown\n| `crud_views.E999` | Fenced |\n```"
        assert _documented_ids(text) == {"viewset.E001", "crud_views.W001"}


@pytest.mark.parametrize(
    "text, diagnostic",
    [
        ("", "Empty documented inventory"),
        ("| `viewset.E001` | Meaning |\n| `viewset.E001` | Again |", "Duplicate ID"),
        ("| `viewset.E001` | |", "Blank meaning"),
        ("| `viewset.E01` | Meaning |", "Malformed row"),
        ("| `viewset.E001` `viewset.E002` | Meaning |", "Malformed row"),
        ("| `viewset.E001` | Meaning | Extra |", "Malformed row"),
        ("| `viewset.E001` | Meaning", "Malformed row"),
        ("| `experimental_navigation.E001` | Separate |", "Malformed row"),
    ],
)
def test_malformed_reference_rows_fail(text, diagnostic):
    with pytest.raises(AssertionError, match=diagnostic):
        _documented_ids(text)
