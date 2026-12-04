"""Import promises come from the policy itself, using its finite declaration grammar."""

import importlib
import keyword
import re
from pathlib import Path

import pytest

POLICY = Path(__file__).resolve().parents[2] / "docs/development/stability.md"
PACKAGE_HEADINGS = {
    "### `crud_views` (core)": "crud_views",
    "### `crud_views_workflow`": "crud_views_workflow",
    "### `crud_views_polymorphic`": "crud_views_polymorphic",
    "### `crud_views_guardian`": "crud_views_guardian",
}
IDENTIFIER = r"[A-Za-z_][A-Za-z_0-9]*"
MODULE = rf"{IDENTIFIER}(?:\.{IDENTIFIER})+"
HEADER = re.compile(rf"\*\*[^*\n]+\*\* — `({MODULE})`:")
NAMES = re.compile(rf"`{IDENTIFIER}`(?:\s*,\s*`{IDENTIFIER}`)*\.?")


def is_declaration_candidate(line):
    module_shape = re.search(r"—\s*`[^`\n]+\.[^`\n]+`|`[^`\n]+\.[^`\n]+`:$", line)
    prose_label = re.match(r"\*\*[^*]+\*\*:\s+\S", line)
    return bool(module_shape or (line.startswith("**") and not prose_label))


def parse_import_declarations(text):
    """Return (module, name, header line) triples; reject incomplete or unowned blocks."""
    lines = text.splitlines()
    start, end = "## Public API", "## Experimental navigation"
    if lines.count(start) != 1 or lines.count(end) != 1 or lines.index(start) >= lines.index(end):
        raise ValueError("Expected unique Public API / Experimental navigation section boundaries")
    index, stop = lines.index(start) + 1, lines.index(end)
    owner = None
    counts = dict.fromkeys(PACKAGE_HEADINGS.values(), 0)
    declarations, seen = [], {}
    while index < stop:
        first = lines[index].strip()
        line = index + 1
        if not first:
            index += 1
            continue
        if first.startswith("#"):
            owner = PACKAGE_HEADINGS.get(first)
            index += 1
            continue
        block = [first]
        index += 1
        while index < stop and lines[index].strip() and not lines[index].startswith("#"):
            if is_declaration_candidate(lines[index].strip()):
                raise ValueError(f"line {index + 1}: declaration header requires a preceding blank line")
            block.append(lines[index].strip())
            index += 1
        header = HEADER.fullmatch(first)
        if not header:
            if is_declaration_candidate(first):
                raise ValueError(f"line {line}: malformed declaration header: {first}")
            if NAMES.fullmatch(" ".join(block)):
                raise ValueError(f"line {line}: orphan name list without a declaration header")
            continue
        module = header[1]
        if owner is None or not module.startswith(owner + "."):
            raise ValueError(f"line {line}: module {module} does not match package owner {owner!r}")
        names_text = " ".join(block[1:])
        if not NAMES.fullmatch(names_text):
            raise ValueError(f"line {line}: {module}: malformed or empty name list: {names_text!r}")
        for name in re.findall(r"`([^`]+)`", names_text):
            if keyword.iskeyword(name):
                raise ValueError(f"line {line}: {module}: invalid Python name {name!r}")
            if name in seen:
                raise ValueError(f"line {line}: duplicate name {name!r} in {module}; first declared at {seen[name]}")
            seen[name] = (module, line)
            declarations.append((module, name, line))
            counts[owner] += 1
    missing = [package for package, count in counts.items() if not count]
    if missing:
        raise ValueError(f"Missing or empty required package sections: {', '.join(missing)}")
    return declarations


def import_declarations(text):
    declarations = parse_import_declarations(text)
    for module, name, line in declarations:
        try:
            getattr(importlib.import_module(module), name)
        except (ImportError, AttributeError) as error:
            raise AssertionError(f"line {line}: cannot import {module}.{name}: {error}") from error
    return declarations


def test_actual_policy_imports_every_declared_name():
    assert import_declarations(POLICY.read_text())


def test_manage_setting_compatibility_is_explicit():
    text = " ".join(POLICY.read_text().split())
    assert (
        "The dotted setting value `crud_views.lib.views.manage.ManageView` remains valid "
        "for `CRUD_VIEWS_MANAGE_VIEW_CLASS`."
    ) in text
    assert (
        "Existing `crud_views.lib.views.form` and `crud_views.lib.views.manage` submodule imports "
        "continue to work but receive no general stability promise."
    ) in text
    assert [module for module, name, _ in parse_import_declarations(POLICY.read_text()) if name == "ManageView"] == [
        "crud_views.lib.views"
    ]


def sample_policy(core="**Things** — `crud_views.example`:\n`First`,\n`Second`."):
    sections = ["## Public API", "### `crud_views` (core)", core]
    for number, (heading, package) in enumerate(list(PACKAGE_HEADINGS.items())[1:]):
        sections.extend([heading, f"**Things** — `{package}.example`:\n`Other{number}`"])
    return "\n\n".join([*sections, "## Experimental navigation"])


def test_wrapped_declarations_stop_at_blank_lines_and_section_boundaries():
    text = sample_policy().replace("`Second`.\n\n", "`Second`.\n", 1)
    declarations = parse_import_declarations(text)
    assert declarations[:2] == [("crud_views.example", "First", 5), ("crud_views.example", "Second", 5)]
    assert len(declarations) == 5


def test_prose_labels_hooks_members_and_templates_are_not_import_declarations():
    prose = (
        "\n\n**An arbitrary prose label**: documented `cv_hook` and `{% example %}`."
        "\n\nThe enum member `Result.ALLOWED` and hook `on_transition` are explained here."
    )
    assert parse_import_declarations(sample_policy() + prose) == parse_import_declarations(sample_policy())
    text = sample_policy().replace("\n\n### `crud_views_workflow`", prose + "\n\n### `crud_views_workflow`")
    assert [item[:2] for item in parse_import_declarations(text)] == [
        item[:2] for item in parse_import_declarations(sample_policy())
    ]


@pytest.mark.parametrize(
    "block",
    [
        "**Things** — `crud_views.example`:\n",
        "**Things** — `crud_views.example`:\n\n`First`",
        "*Things** — `crud_views.example`:\n`First`",
        "Things** — `crud_views.example`:\n`First`",
        "**Things** - `crud_views.example`:\n`First`",
        "**Things** — crud_views.example:\n`First`",
        "**Things** — `crud_views.example`\n`First`",
        "**Things**: prose — `crud_views.example`:\n`First`",
        "`First`, `Second`",
    ],
)
def test_malformed_headers_empty_lists_and_orphans_fail(block):
    with pytest.raises(ValueError, match="line 5"):
        parse_import_declarations(sample_policy(block))


@pytest.mark.parametrize(
    "names",
    [
        "`First`,",
        "`First` and `Second`",
        "`First` … `Last`",
        "`First`-`Last`",
        "`*`",
        "`1Bad`",
        "`class`",
        "`First`, `First`",
        "`First`\nprose without a blank line",
    ],
)
def test_entire_name_list_is_validated(names):
    with pytest.raises(ValueError, match="line 5"):
        parse_import_declarations(sample_policy(f"**Things** — `crud_views.example`:\n{names}"))


@pytest.mark.parametrize("boundary", ["## Public API", "## Experimental navigation"])
def test_required_section_boundaries_cannot_disappear(boundary):
    with pytest.raises(ValueError, match="section boundaries"):
        parse_import_declarations(sample_policy().replace(boundary, ""))


def test_same_name_at_a_second_module_is_rejected():
    text = sample_policy("**Things** — `crud_views.example`:\n`First`\n\n**Other** — `crud_views.other`:\n`First`")
    with pytest.raises(ValueError, match=r"duplicate name 'First'.*crud_views.other"):
        parse_import_declarations(text)


@pytest.mark.parametrize("heading", PACKAGE_HEADINGS)
def test_actual_package_heading_cannot_disappear(heading):
    with pytest.raises(ValueError, match=r"package owner|Missing or empty required package"):
        parse_import_declarations(POLICY.read_text().replace(heading, "### Unrecognized section", 1))


def first_actual_block(text):
    return next(block for block in text.split("\n\n") if HEADER.fullmatch(block.splitlines()[0]))


@pytest.mark.parametrize(
    "mutation",
    [
        "one-bold-marker",
        "both-bold-markers",
        "deleted-header",
        "blank-separator",
        "empty-list",
        "duplicate",
        "malformed-token",
        "orphan",
    ],
)
def test_actual_declarations_cannot_silently_disappear(mutation):
    text = POLICY.read_text()
    block = first_actual_block(text)
    header, names = block.split("\n", 1)
    replacements = {
        "one-bold-marker": block[1:],
        "both-bold-markers": block[2:],
        "deleted-header": names,
        "blank-separator": header + "\n\n" + names,
        "empty-list": header,
        "duplicate": block + "\n\n" + block,
        "malformed-token": header + "\n" + names + ", `Invalid-Name`",
        "orphan": block + "\n\n`OrphanName`, `AnotherOrphan`",
    }
    with pytest.raises(ValueError, match="line "):
        parse_import_declarations(text.replace(block, replacements[mutation], 1))


@pytest.mark.parametrize("invalid_name", [False, True])
def test_actual_declaration_after_prose_requires_a_blank_separator(invalid_name):
    text = POLICY.read_text()
    if invalid_name:
        text = text.replace("`Resource`, `ResourceViewMixin`", "`NonexistentPolicyObject`, `ResourceViewMixin`", 1)
    text = text.replace("\n\n**Resources** —", "\n**Resources** —", 1)
    with pytest.raises(ValueError, match="declaration header requires a preceding blank line"):
        import_declarations(text)


@pytest.mark.parametrize("placement", ["before-packages", "wrong-package", "unknown-heading"])
def test_actual_declarations_require_their_matching_package_owner(placement):
    text = POLICY.read_text()
    block = first_actual_block(text)
    module = HEADER.fullmatch(block.splitlines()[0])[1]
    text = text.replace(block, "", 1)
    if placement == "before-packages":
        anchor, owner = "## Public API", None
    elif placement == "wrong-package":
        anchor, owner = "### `crud_views_workflow`", "crud_views_workflow"
    else:
        anchor, owner = "### `crud_views` (core)", None
        block = "### Other notes\n\n" + block
    text = text.replace(anchor, anchor + "\n\n" + block, 1)
    line = next(
        number for number, value in enumerate(text.splitlines(), 1) if HEADER.fullmatch(value) and module in value
    )
    with pytest.raises(
        ValueError, match=re.escape(f"line {line}: module {module} does not match package owner {owner!r}")
    ):
        parse_import_declarations(text)


@pytest.mark.parametrize("missing", ["module", "name"])
def test_actual_unknown_import_reports_module_name_and_line_with_original_cause(missing):
    text = POLICY.read_text()
    block = first_actual_block(text)
    module, name, line = parse_import_declarations(text)[0]
    if missing == "module":
        replacement_module = module + ".nonexistent_policy_module"
        text = text.replace(block, block.replace(module, replacement_module, 1), 1)
        module = replacement_module
        cause = ModuleNotFoundError
    else:
        replacement_name = "NonexistentPolicyObject"
        text = text.replace(block, block.replace(f"`{name}`", f"`{replacement_name}`", 1), 1)
        name = replacement_name
        cause = AttributeError
    with pytest.raises(AssertionError, match=re.escape(f"line {line}: cannot import {module}.{name}")) as error:
        import_declarations(text)
    assert isinstance(error.value.__cause__, cause)


def test_actual_prose_does_not_create_member_hook_or_template_imports():
    names = {name for _, name, _ in parse_import_declarations(POLICY.read_text())}
    assert not {"on_transition", "cv_form_valid", "cv_navbar", "ALLOWED", "LinkAccess.ALLOWED"} & names


def test_policy_is_effective_from_one_and_states_django_support():
    text = " ".join(POLICY.read_text().replace("**", "").split())
    assert "This policy is effective from 1.0.0." in text
    assert "0.14.0" not in text
    assert "Django 4.2, 5.2, 6.0 and 6.1 are supported." in text
    assert (
        "A Django version that has reached upstream end of life may be dropped in a minor release, "
        "with notice in the changelog."
    ) in text


def test_example_policy_is_user_facing_and_keeps_experimental_release_guarantees():
    text = POLICY.read_text()
    assert "### Example-only surfaces\n" in text
    assert not re.search(r"\bPhase\s+\d|\bhandoff\b|\bhandover\b|public-surface freeze", text, re.IGNORECASE)
    flat = " ".join(text.replace("**", "").split())
    assert "A minor release may change these experimental APIs with changelog and migration guidance." in flat
    assert "A patch release preserves compatibility." in flat
    assert "Stable status requires explicit promotion by the maintainer." in flat
