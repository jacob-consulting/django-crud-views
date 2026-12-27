"""Finite, nonexecuting inventory of check emissions and explicit reference rows."""

import ast
import re
from pathlib import Path

import pytest

from tests.test1.changelog import current_release_section

ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ROOT / "docs/reference/check_ids.md"
NAMESPACES = {"viewset", "crud_views", "crud_views_guardian", "crud_views_workflow"}
FULL_ID = re.compile(r"(?:viewset|crud_views|crud_views_guardian|crud_views_workflow)\.[CEWID]\d{3}")


CHECK_BASE = "crud_views.lib.check.Check"
DJANGO_MESSAGES = {f"django.core.checks.{name}" for name in ("Debug", "Info", "Warning", "Error", "Critical")}


class _Source:
    """Only imports, literal bindings and parent locations; never evaluate inspected code."""

    def __init__(self, path, root):
        self.path = path.relative_to(root)
        parts = path.relative_to(root / "src").with_suffix("").parts
        self.module = ".".join(parts[:-1] if parts[-1] == "__init__" else parts)
        package = self.module if parts[-1] == "__init__" else self.module.rpartition(".")[0]
        self.tree = ast.parse(path.read_text(), filename=str(self.path))
        self.parents = {child: node for node in ast.walk(self.tree) for child in ast.iter_child_nodes(node)}
        self.aliases = {}
        for node in ast.walk(self.tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.aliases[alias.asname or alias.name.split(".")[0]] = (
                        alias.name if alias.asname else alias.name.split(".")[0]
                    )
            elif isinstance(node, ast.ImportFrom):
                prefix = node.module or ""
                if node.level:
                    prefix = ".".join([*package.split(".")[: len(package.split(".")) - node.level + 1], prefix])
                for alias in node.names:
                    self.aliases[alias.asname or alias.name] = f"{prefix}.{alias.name}"

    def name(self, node):
        if isinstance(node, ast.Name):
            return self.aliases.get(node.id, f"{self.module}.{node.id}")
        if isinstance(node, ast.Attribute):
            return f"{self.name(node.value)}.{node.attr}"
        return ""

    def owners(self, node):
        while node in self.parents:
            node = self.parents[node]
            yield node

    def fail(self, node, detail="unsupported check ID"):
        raise AssertionError(f"{self.path}:{node.lineno}: {detail}: {ast.unparse(node)}")

    def literal(self, node):
        if isinstance(node, ast.Name):
            # Resolve a single literal assignment in the nearest lexical scope only.
            for scope in self.owners(node):
                if not isinstance(scope, (ast.Module, ast.FunctionDef, ast.ClassDef)):
                    continue
                bindings = []
                for statement in scope.body:
                    targets = (
                        statement.targets
                        if isinstance(statement, ast.Assign)
                        else [statement.target]
                        if isinstance(statement, ast.AnnAssign)
                        else []
                    )
                    if any(isinstance(target, ast.Name) and target.id == node.id for target in targets):
                        bindings.append(statement.value)
                if bindings:
                    if len(bindings) == 1 and isinstance(bindings[0], ast.Constant):
                        return bindings[0].value
                    self.fail(node)
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return node.value
        self.fail(node)


def _formatted(node, prefix, value):
    return (
        isinstance(node, ast.JoinedStr)
        and len(node.values) == 2
        and isinstance(node.values[0], ast.Constant)
        and node.values[0].value == prefix
        and isinstance(node.values[1], ast.FormattedValue)
        and node.values[1].conversion == -1
        and node.values[1].format_spec is None
        and ast.unparse(node.values[1].value) == value
    )


def _navbar_codes(source, formatter):
    owners = list(source.owners(formatter))
    methods = [node for node in owners if isinstance(node, ast.FunctionDef)]
    klass = next((node for node in owners if isinstance(node, ast.ClassDef)), None)
    if source.module != "crud_views.lib.navbar" or [node.name for node in methods] != ["error", "messages"]:
        source.fail(formatter)
    if klass is None or klass.name != "_CheckNavBar":
        source.fail(formatter)
    methods_to_read = [methods[1]]
    for node in ast.walk(methods[1]):
        if isinstance(node, ast.Call) and ast.unparse(node.func) == "self._destination_messages":
            if not node.args or ast.unparse(node.args[-1]) != "error":
                source.fail(node, "unsupported navbar forwarding")
            destination = next(
                n for n in klass.body if isinstance(n, ast.FunctionDef) and n.name == "_destination_messages"
            )
            if destination.args.args[-1].arg != "error":
                source.fail(destination, "unsupported navbar forwarding")
            methods_to_read.append(destination)
    codes = set()
    for method in methods_to_read:
        for call in ast.walk(method):
            if isinstance(call, ast.Call) and ast.unparse(call.func) == "error":
                if not call.args:
                    source.fail(call, "unsupported navbar producer")
                codes.add(source.literal(call.args[0]))
    return codes


def _ancestor_codes(source, formatter, sources):
    comprehension = next((node for node in source.owners(formatter) if isinstance(node, ast.ListComp)), None)
    if source.module != "crud_views.checks" or comprehension is None:
        source.fail(formatter)
    connected = any(
        ast.unparse(generator.target) == "(code, message)"
        and isinstance(generator.iter, ast.Call)
        and source.name(generator.iter.func) == "crud_views.lib.ancestors._action_declaration_problems"
        for generator in comprehension.generators
    )
    if not connected:
        source.fail(formatter, "unsupported ancestor producer connection")
    producer_source = sources["crud_views.lib.ancestors"]
    producer = next(
        node
        for node in producer_source.tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "_action_declaration_problems"
    )
    codes = set()
    for node in ast.walk(producer):
        if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            if any(ast.unparse(target) == "problems" for target in targets) and (
                not isinstance(node, ast.Assign) or ast.unparse(node.value) != "[]"
            ):
                producer_source.fail(node, "unsupported ancestor producer")
        if isinstance(node, ast.Return) and ast.unparse(node.value) not in {"[]", "problems"}:
            producer_source.fail(node, "unsupported ancestor producer")
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and ast.unparse(node.func.value) == "problems"
        ):
            if node.func.attr != "append" or len(node.args) != 1 or not isinstance(node.args[0], ast.Tuple):
                producer_source.fail(node, "unsupported ancestor producer")
            if len(node.args[0].elts) != 2:
                producer_source.fail(node, "unsupported ancestor producer")
            codes.add(producer_source.literal(node.args[0].elts[0]))
    return codes


def _source_ids(root=ROOT):
    """Current finite forms: Django constructors/import aliases; Check subclasses,
    annotated defaults, literal id keywords/local constants and self forwarding;
    navbar error calls (including its forwarded callback); ancestor problem tuples.
    New expressions at these boundaries must extend this reader and its fixtures.
    Arbitrary Python data flow, imported constants and dynamic registration are unsupported.
    """
    sources = {}
    for path in sorted((root / "src").rglob("*.py")):
        source = _Source(path, root)
        sources[source.module] = source
    helpers = {CHECK_BASE}
    # Establish helper identity through imports/inheritance, not a Check* name heuristic.
    classes = [
        (source, node)
        for source in sources.values()
        for node in ast.walk(source.tree)
        if isinstance(node, ast.ClassDef)
    ]
    while True:
        expanded = helpers | {
            f"{source.module}.{node.name}"
            for source, node in classes
            if any(source.name(base) in helpers for base in node.bases)
        }
        if expanded == helpers:
            break
        helpers = expanded
    if "crud_views.lib.check" in sources:
        source = sources["crud_views.lib.check"]
        base = next(node for node in source.tree.body if isinstance(node, ast.ClassDef) and node.name == "Check")
        method = next(node for node in base.body if isinstance(node, ast.FunctionDef) and node.name == "get_id")
        returns = [node for node in ast.walk(method) if isinstance(node, ast.Return)]
        if len(returns) != 1 or not _formatted(returns[0].value, "viewset.", "self.id"):
            source.fail(method, "unsupported Check.get_id qualification")
    found = set()

    def add(source, node, helper=False):
        value = source.literal(node)
        full = f"viewset.{value}" if helper else value
        if not isinstance(full, str) or not re.fullmatch(r"[a-z_]+\.[CEWID]\d{3}", full):
            source.fail(node)
        if full.partition(".")[0] in NAMESPACES:
            found.add(full)

    for source in sources.values():
        for node in ast.walk(source.tree):
            owner = next((n for n in source.owners(node) if isinstance(n, ast.ClassDef)), None)
            in_helper = owner is not None and f"{source.module}.{owner.name}" in helpers
            if (
                isinstance(node, ast.AnnAssign)
                and ast.unparse(node.target) == "id"
                and node.value is not None
                and in_helper
            ):
                add(source, node.value, helper=True)
            if not isinstance(node, ast.Call):
                continue
            name = source.name(node.func)
            if name not in DJANGO_MESSAGES | helpers:
                continue
            ids = [keyword.value for keyword in node.keywords if keyword.arg == "id"]
            if not ids:
                if name in DJANGO_MESSAGES or any(keyword.arg is None for keyword in node.keywords):
                    source.fail(node, "unsupported check ID (expected id keyword)")
                continue  # helper inherits its already inventoried default
            value = ids[0]
            if in_helper and ast.unparse(value) in {"self.get_id()", "self.id"}:
                continue
            if in_helper and _formatted(value, "viewset.", "self.id"):
                continue
            if _formatted(value, "experimental_navigation.", "code"):
                continue  # separately inventoried experiment, before short-code qualification
            if _formatted(value, "viewset.", "code"):
                codes = (
                    _navbar_codes(source, value)
                    if source.module == "crud_views.lib.navbar"
                    else _ancestor_codes(source, value, sources)
                )
                for code in codes:
                    if not re.fullmatch(r"[CEWID]\d{3}", code):
                        source.fail(value)
                    found.add(f"viewset.{code}")
            else:
                add(source, value, helper=name in helpers)
    return found


RESERVED_HEADING = "## Reserved for extensions"
RESERVATION_LINK = "[reserved](#reserved-for-extensions)"
EXTENSION_LINK = (
    "[django-crud-views-extensions]"
    "(https://django-crud-views-extensions.readthedocs.io/en/stable/reference/datetimepicker/checks/)"
)
# Single-line code spans open and close with whole runs of the same number of backticks.
INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)")


def _visible_reference_lines(text):
    # Both readers split top-level tables on every pipe. Pipes inside cells are unsupported,
    # including escaped pipes and pipes in code spans. Keep source line numbers across comments.
    text = re.sub(r"<!--.*?(?:-->|$)", lambda match: "\n" * match[0].count("\n"), text, flags=re.S)
    fence = None
    reserved = seen_reserved = False
    for line_number, line in enumerate(text.splitlines(), 1):
        if line.expandtabs(4).startswith("    "):
            continue
        stripped = line.strip()
        marker = re.match(r"(`{3,}|~{3,})", stripped)
        if marker:
            if fence is None:
                fence = marker[1]
            elif stripped == fence:
                fence = None
            continue
        if fence:
            continue
        if stripped.startswith(("# ", "## ")):
            reserved = stripped == RESERVED_HEADING
            if reserved:
                assert not seen_reserved, f"Repeated reservation heading at line {line_number}"
                seen_reserved = True
        yield line_number, stripped, reserved


def _documented_ids(text):
    found = set()
    for line_number, line, reserved in _visible_reference_lines(text):
        if reserved or not line.startswith("|"):
            continue
        assert line.endswith("|") and line.count("|") == 3, f"Malformed row at line {line_number}: {line}"
        cells = [cell.strip() for cell in line.split("|")[1:-1]]
        if cells == ["ID", "Meaning"] or all(re.fullmatch(r":?-+:?", cell) for cell in cells):
            continue
        match = re.fullmatch(r"`([^`]+)`", cells[0])
        assert match and FULL_ID.fullmatch(match[1]), f"Malformed row at line {line_number}: {line}"
        check_id = match[1]
        assert cells[1], f"Blank meaning for {check_id} at line {line_number}"
        assert check_id not in found, f"Duplicate ID: {check_id} at line {line_number}"
        found.add(check_id)
    assert found, "Empty documented inventory"
    return found


def _reserved_rows(text):
    rows = {}
    heading_line = header_line = None
    has_separator = False
    for number, line, reserved in _visible_reference_lines(text):
        if line == RESERVED_HEADING:
            heading_line = number
        if not reserved or not line.startswith("|"):
            continue
        assert line.endswith("|") and line.count("|") == 4, f"Malformed reserved row at line {number}: {line}"
        cells = [cell.strip() for cell in line.split("|")[1:-1]]
        header = cells == ["ID", "Extension", "Meaning"]
        separator = all(re.fullmatch(r":?-+:?", cell) for cell in cells)
        if header_line is None:
            assert header, f"Expected reserved header at line {number}"
            header_line = number
            continue
        if not has_separator:
            assert number == header_line + 1 and separator, f"Expected reserved separator at line {header_line + 1}"
            has_separator = True
            continue
        assert not header, f"Repeated reserved header at line {number}"
        assert not separator, f"Repeated reserved separator at line {number}"
        identifier, extension, meaning = cells
        if not identifier:
            raise AssertionError(f"Blank reserved ID at line {number}")
        match = re.fullmatch(r"`([^`]+)`", identifier)
        if not match or not FULL_ID.fullmatch(match[1]):
            raise AssertionError(f"Invalid reserved ID at line {number}")
        code = match[1]
        assert extension, f"Blank extension for {code} at line {number}"
        assert meaning, f"Blank meaning for {code} at line {number}"
        assert code not in rows, f"Duplicate reserved ID: {code} at line {number}"
        rows[code] = extension, meaning
    if heading_line is not None:
        assert header_line is not None, f"Expected reserved header after heading at line {heading_line}"
        assert has_separator, f"Expected reserved separator at line {header_line + 1}"
    return rows


def _reserved_ids(text):
    return set(_reserved_rows(text))


def _has_reservation_links(text):
    introduction = True
    local = external = False
    for _, line, reserved in _visible_reference_lines(text):
        if line.startswith("## "):
            introduction = False
        prose = INLINE_CODE.sub(" ", line)
        if introduction and RESERVATION_LINK in prose:
            local = True
        if reserved and EXTENSION_LINK in prose:
            external = True
    return local and external


def _inventory_problems(source_ids, documented_ids):
    problems = []
    if not source_ids:
        problems.append("Empty source inventory")
    if not documented_ids:
        problems.append("Empty documented inventory")
    problems.extend(f"Missing documented ID: {code}" for code in sorted(source_ids - documented_ids))
    problems.extend(f"Stale documented ID: {code}" for code in sorted(documented_ids - source_ids))
    return problems


def _reservation_problems(source_ids, documented_ids, reserved_ids):
    return [f"Reserved ID emitted by core: {code}" for code in sorted(reserved_ids & source_ids)] + [
        f"Reserved ID documented as core: {code}" for code in sorted(reserved_ids & documented_ids)
    ]


def _section(text, heading, level=2):
    marker = "#" * level + " "
    match = re.search(rf"^{re.escape(marker + heading)}\n(.*?)(?=^#{{1,{level}}} |\Z)", text, re.M | re.S)
    return match[1] if match else ""


RESERVATION_NOTE = """\
- **[Reserved check IDs](docs/reference/check_ids.md#reserved-for-extensions)** (#476) — Core reserves
  `crud_views.E332` and `crud_views.E333` for `crud_views_widget_datetimepicker`. Core never assigns IDs
  listed as reserved for extensions to its own checks."""


def _has_reservation_note(changelog):
    release = current_release_section(changelog, version="Unreleased")
    if len(re.findall(r"#476\b", release)) != 1 or release.splitlines().count("### Maintenance") != 1:
        return False
    maintenance = _section(release, "Maintenance", 3)
    for bullet in re.split(r"(?=^- )", maintenance, flags=re.MULTILINE):
        lines = bullet.splitlines()
        while lines and not lines[-1].strip():
            lines.pop()
        if lines == RESERVATION_NOTE.splitlines():
            return True
    return False


def test_unreleased_reservation_note():
    changelog = (ROOT / "CHANGELOG.md").read_text()
    assert _has_reservation_note(changelog)
    note = RESERVATION_NOTE
    rc1 = current_release_section(changelog, version="1.0.0rc1")
    moved = changelog.replace(note, "").replace(rc1, rc1.replace("### Maintenance", f"### Maintenance\n\n{note}", 1))
    assert note in _section(current_release_section(moved, version="1.0.0rc1"), "Maintenance", 3)
    for changed in (
        moved,
        changelog.replace(note, note + " Extra text."),
        changelog.replace(note, note + "\n  Extra line."),
        changelog.replace(note, note + "\n- Another entry (#476)."),
        changelog.replace(note, note + "\n\n### Maintenance"),
        changelog.replace("### Added", "### Added\n\n- See #476.", 1),
        changelog.replace("### Added", "### Added\n\n- Related (#476, #500).", 1),
    ):
        assert changed != changelog
        assert not _has_reservation_note(changed)
    for changed in (
        changelog.replace(note, f"- Earlier entry.\n{note}\n- Later entry."),
        changelog.replace("### Added", "### Added\n\n- See #4760.", 1),
    ):
        assert changed != changelog
        assert _has_reservation_note(changed)


def _migration_problems(guide, changelog):
    problems = []
    section = _section(guide, "System check identifiers")
    breaking = _section(current_release_section(changelog, version="1.0.0rc1"), "Breaking", 3)
    entry = next((entry for entry in breaking.split("\n- ") if "**System check identifiers**" in entry), "")
    for clause in ("crud_views.W352", "crud_views.W357", "docs/migrating-1.0.md#system-check-identifiers"):
        if clause not in entry:
            problems.append(f"Missing alias Breaking clause: {clause}")
    for clause in (
        "SILENCED_SYSTEM_CHECKS",
        "| A `CRUD_VIEWS_ICONS` entry points to another semantic name (unsupported alias chaining) "
        "| `crud_views.W352` | `crud_views.W357` |",
        "**Aliases only:** replace `crud_views.W352` with `crud_views.W357`.",
        "**Unknown prefixes only:** keep `crud_views.W352`.",
        "**Both conditions:** retain `crud_views.W352` and add `crud_views.W357`.",
    ):
        if clause not in section:
            problems.append(f"Missing alias migration clause: {clause}")
    headings = re.findall(r"^## (.+)$", guide, re.M)
    names = ["Developer-only manage diagnostics", "System check identifiers", "Link access hooks"]
    if not all(name in headings for name in names) or [name for name in headings if name in names] != names:
        problems.append("Misplaced System check identifiers section")
    toc = guide.split("\n## ", 1)[0]
    base_group = toc.partition("**Base template and settings**")[2].split("\n**", 1)[0]
    if "- [System check identifiers](#system-check-identifiers)" not in base_group:
        problems.append("Missing System check identifiers TOC entry in Base template and settings")
    return problems


def _policy_problems(text):
    rule = _section(text, "The rule")
    return [
        f"Missing check-ID policy clause: {clause}"
        for clause in (
            "The system-check IDs",
            "[check-ID reference](../reference/check_ids.md)",
            "are stable",
            "never renumbered",
            "or reused",
            "message wording is not part of this promise",
            "IDs listed in the check-ID reference as reserved for extensions are never assigned to core checks.",
        )
        if clause not in rule
    ]


def test_stable_check_id_policy_is_explicit_and_linked():
    assert _policy_problems((ROOT / "docs/development/stability.md").read_text()) == []


@pytest.mark.parametrize(
    "clause",
    [
        "The system-check IDs",
        "[check-ID reference](../reference/check_ids.md)",
        "are stable",
        "never renumbered",
        "or reused",
        "message wording is not part of this promise",
        "IDs listed in the check-ID reference as reserved for extensions are never assigned to core checks.",
    ],
)
def test_stable_check_id_policy_rejects_missing_clause(clause):
    text = (ROOT / "docs/development/stability.md").read_text()
    assert not _policy_problems(text)
    assert _policy_problems(text.replace(clause, "", 1)) == [f"Missing check-ID policy clause: {clause}"]


def test_stable_check_id_policy_must_be_in_the_rule():
    text = (ROOT / "docs/development/stability.md").read_text()
    rule = "## The rule\n" + _section(text, "The rule")
    assert _policy_problems(text.replace(rule, "") + "\n## Unrelated\n" + rule.removeprefix("## The rule\n"))


def _fixture_source(tmp_path, source, name="crud_views/probe.py"):
    path = tmp_path / "src" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source)
    return path


def test_current_source_matches_reference():
    assert REFERENCE.is_file(), "Missing check-ID reference"
    assert _inventory_problems(_source_ids(), _documented_ids(REFERENCE.read_text())) == []


def test_actual_reference_rejects_missing_and_stale_rows():
    source = _source_ids()
    text = REFERENCE.read_text()
    row = next(line for line in text.splitlines() if line.startswith("| `crud_views.W357`"))
    assert _inventory_problems(source, _documented_ids(text.replace(row, ""))) == [
        "Missing documented ID: crud_views.W357"
    ]
    assert _inventory_problems(source, _documented_ids(text.replace(row, "| `crud_views.W999` | Stale |"))) == [
        "Missing documented ID: crud_views.W357",
        "Stale documented ID: crud_views.W999",
    ]


@pytest.mark.parametrize("hidden_as", ["comment", "spaces", "tab"])
def test_hidden_reference_inventory_is_empty(hidden_as):
    text = REFERENCE.read_text()
    if hidden_as == "comment":
        text = "<!--\n" + text + "\n-->"
    else:
        prefix = "    " if hidden_as == "spaces" else "\t"
        text = "\n".join(prefix + line for line in text.splitlines())
    with pytest.raises(AssertionError, match="Empty documented inventory"):
        _documented_ids(text)


@pytest.mark.parametrize("closed", [True, False])
def test_commented_reference_row_is_missing(closed):
    text = REFERENCE.read_text()
    row = next(line for line in text.splitlines() if line.startswith("| `crud_views.W357`"))
    comment = "<!--\n" + row + ("\n-->" if closed else "")
    text = text.replace(row, "") + "\n" + comment
    assert _inventory_problems(_source_ids(), _documented_ids(text)) == ["Missing documented ID: crud_views.W357"]


def _composed_fixture(tmp_path):
    _fixture_source(tmp_path, (ROOT / "src/crud_views/lib/check.py").read_text(), "crud_views/lib/check.py")
    navbar = _fixture_source(
        tmp_path,
        """from django.core.checks import Error
from crud_views.lib.check import Check
class _CheckNavBar(Check):
    id: str = "E280"
    def messages(self):
        def error(code, scope, message):
            return Error(message, id=f"viewset.{code}")
        yield error("E281", "bar", "bad attachment")
        yield from self._destination_messages(error)
    def _destination_messages(self, error):
        yield error("E282", "item", "bad destination")
""",
        "crud_views/lib/navbar.py",
    )
    producer = _fixture_source(
        tmp_path,
        """def _action_declaration_problems(viewset):
    problems = []
    problems.append(("E267", "unknown action"))
    problems.append(("E268", "missing action"))
    return problems
""",
        "crud_views/lib/ancestors.py",
    )
    consumer = _fixture_source(
        tmp_path,
        """from django.core.checks import Error
from crud_views.lib.ancestors import _action_declaration_problems
def _ancestor_action_messages(viewsets):
    hints = {"E267": "old action", "E268": "missing action"}
    return [Error(message, id=f"viewset.{code}")
            for viewset in viewsets for code, message in _action_declaration_problems(viewset)]
""",
        "crud_views/checks.py",
    )
    return navbar, producer, consumer


def test_composed_ids_follow_producer_and_callback_connections(tmp_path):
    navbar, producer, _ = _composed_fixture(tmp_path)
    before = _source_ids(tmp_path)
    assert {"viewset.E267", "viewset.E268", "viewset.E280", "viewset.E281", "viewset.E282"} <= before
    # A retained hints dictionary must not keep the deleted emission alive.
    producer.write_text(producer.read_text().replace('    problems.append(("E267", "unknown action"))\n', ""))
    assert before - _source_ids(tmp_path) == {"viewset.E267"}
    # The unconnected callback body is not an emission from messages().
    navbar.write_text(navbar.read_text().replace("        yield from self._destination_messages(error)\n", ""))
    assert before - _source_ids(tmp_path) == {"viewset.E267", "viewset.E282"}


@pytest.mark.parametrize(
    "mutation", ["navbar-code", "navbar-forward", "ancestor-code", "ancestor-producer", "ancestor-connection"]
)
def test_unsupported_composed_boundaries_fail(tmp_path, mutation):
    navbar, producer, consumer = _composed_fixture(tmp_path)
    path, old, new = {
        "navbar-code": (navbar, 'error("E281",', "error(make_code(),"),
        "navbar-forward": (navbar, "self._destination_messages(error)", "self._destination_messages(other)"),
        "ancestor-code": (producer, '("E267",', "(make_code(),"),
        "ancestor-producer": (producer, "problems.append", "problems.extend"),
        "ancestor-connection": (consumer, "in _action_declaration_problems(viewset)", "in other_producer(viewset)"),
    }[mutation]
    path.write_text(path.read_text().replace(old, new))
    with pytest.raises(AssertionError, match=r"\.py:\d+: unsupported"):
        _source_ids(tmp_path)


def test_helper_forwarding_and_relative_alias_imports(tmp_path):
    _fixture_source(tmp_path, (ROOT / "src/crud_views/lib/check.py").read_text(), "crud_views/lib/check.py")
    baseline = _source_ids(tmp_path)
    _fixture_source(
        tmp_path,
        """from django.core.checks import Error
from ..check import Check as Base
class Custom(Base):
    id: str = "E999"
    def messages(self):
        yield Error("bad", id=self.get_id())
        yield Error("bad", id=f"viewset.{self.id}")
        yield Custom(id=self.id)
Custom(id="E998")
""",
        "crud_views/lib/view/probe.py",
    )
    assert _source_ids(tmp_path) - baseline == {"viewset.E998", "viewset.E999"}


def test_helper_qualification_change_is_not_silently_assumed(tmp_path):
    path = _fixture_source(tmp_path, (ROOT / "src/crud_views/lib/check.py").read_text(), "crud_views/lib/check.py")
    path.write_text(path.read_text().replace('return f"viewset.{self.id}"', 'return f"changed.{self.id}"'))
    with pytest.raises(AssertionError, match=r"unsupported Check\.get_id qualification"):
        _source_ids(tmp_path)


def test_alias_migration_is_in_correct_sections():
    assert _migration_problems((ROOT / "docs/migrating-1.0.md").read_text(), (ROOT / "CHANGELOG.md").read_text()) == []


def test_alias_migration_accepts_renamed_release_and_rejects_mutation():
    guide = (ROOT / "docs/migrating-1.0.md").read_text()
    changelog = (ROOT / "CHANGELOG.md").read_text()
    renamed = re.sub(r"^## .+$", lambda match: match[0] + " (renamed for test)", changelog, count=1, flags=re.MULTILINE)
    assert renamed != changelog
    assert _migration_problems(guide, renamed) == []
    mutated = renamed.replace("**System check identifiers**", "**Unrelated change**")
    assert mutated != renamed
    assert _migration_problems(guide, mutated) == [
        "Missing alias Breaking clause: crud_views.W352",
        "Missing alias Breaking clause: crud_views.W357",
        "Missing alias Breaking clause: docs/migrating-1.0.md#system-check-identifiers",
    ]


@pytest.mark.parametrize("heading", [None, "## 1.0.0rc1 — 2026-12-07"], ids=["existing", "rc1"])
def test_alias_migration_rename_regression_is_release_independent(monkeypatch, heading):
    read_text = Path.read_text
    changelog = (ROOT / "CHANGELOG.md").read_text()
    if heading is not None:
        changelog = re.sub(r"^## .+$", heading, changelog, count=1, flags=re.MULTILINE)

    def read_fixture(path, *args, **kwargs):
        return changelog if path == ROOT / "CHANGELOG.md" else read_text(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", read_fixture)
    test_alias_migration_accepts_renamed_release_and_rejects_mutation()


@pytest.mark.parametrize("mutation", ["breaking", "guide", "alias", "prefix", "both", "section-order", "toc-group"])
def test_alias_migration_negative_controls(mutation):
    guide = (ROOT / "docs/migrating-1.0.md").read_text()
    changelog = (ROOT / "CHANGELOG.md").read_text()
    if mutation == "breaking":
        changelog = changelog.replace("**System check identifiers**", "**Unrelated change**")
    elif mutation == "guide":
        guide = guide.replace("## System check identifiers", "## Unrelated change")
    elif mutation in {"alias", "prefix", "both"}:
        clause = {
            "alias": "**Aliases only:** replace",
            "prefix": "**Unknown prefixes only:** keep",
            "both": "**Both conditions:** retain",
        }[mutation]
        guide = guide.replace(clause, clause + " not")
    elif mutation == "section-order":
        block = "## System check identifiers\n" + _section(guide, "System check identifiers")
        guide = guide.replace(block, "") + "\n" + block
    else:
        row = "- [System check identifiers](#system-check-identifiers)"
        guide = guide.replace(row, "").replace("**Views and Python code**", "**Views and Python code**\n\n" + row)
    assert _migration_problems(guide, changelog), f"Accepted broken migration: {mutation}"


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
        ("| `viewset.E001` | Meaning |\n| ID | Meaning | Extra", "Malformed row at line 2:"),
        ("| `viewset.E001` | Meaning |\n|---|---|Extra", "Malformed row at line 2:"),
        ("| `viewset.E001` | Meaning |\n|---|---|---|", "Malformed row at line 2:"),
    ],
)
def test_malformed_reference_rows_fail(text, diagnostic):
    with pytest.raises(AssertionError, match=diagnostic):
        _documented_ids(text)


RESERVATIONS = {
    "crud_views.E332": ("`crud_views_widget_datetimepicker`", '`SOURCE` is `"vendored"` but `VENDOR_DIR` is not set.'),
    "crud_views.E333": ("`crud_views_widget_datetimepicker`", '`SOURCE` is neither `"cdn"` nor `"vendored"`.'),
}
RESERVED_HEADER = "| ID | Extension | Meaning |"
RESERVED_SEPARATOR = "|---|---|---|"


def _reserved_row(code):
    owner, meaning = RESERVATIONS[code]
    return f"| `{code}` | {owner} | {meaning} |"


ROW_332 = _reserved_row("crud_views.E332")
ROW_333 = _reserved_row("crud_views.E333")
RESERVED_TABLE = "\n".join([RESERVED_HEADING, RESERVED_HEADER, RESERVED_SEPARATOR, ROW_332, ROW_333])


def test_extension_reservations_are_listed():
    text = REFERENCE.read_text()
    assert _reserved_rows(text) == RESERVATIONS
    assert _reserved_ids(text) == {"crud_views.E332", "crud_views.E333"}
    headings = [line for _, line, _ in _visible_reference_lines(text) if line.startswith("## ")]
    start = headings.index("## Workflow dependencies")
    assert headings[start + 1 : start + 3] == [RESERVED_HEADING, "## Writing a project check"]
    assert _has_reservation_links(text)
    for link in (RESERVATION_LINK, EXTENSION_LINK):
        assert not _has_reservation_links(text.replace(link, f"`{link}`"))
        assert not _has_reservation_links(text.replace(link, f"`example ``` {link}`"))
        assert _has_reservation_links(text.replace(link, f"`example ``` text` {link} `other`"))
    moved_local = text.replace(RESERVATION_LINK, "").replace(
        RESERVED_HEADING, f"{RESERVED_HEADING}\n{RESERVATION_LINK}"
    )
    moved_external = text.replace(EXTENSION_LINK, "").replace(RESERVATION_LINK, f"{RESERVATION_LINK}\n{EXTENSION_LINK}")
    for changed in (moved_local, moved_external):
        visible = [line for _, line, _ in _visible_reference_lines(changed)]
        assert [line for line in visible if line.startswith("## ")] == headings
        assert RESERVATION_LINK in "\n".join(visible) and EXTENSION_LINK in "\n".join(visible)
        assert not _has_reservation_links(changed)


def test_reserved_section_boundaries():
    before = "| `viewset.E001` | First core condition. |"
    after = "| `crud_views.W332` | Core warning. |"
    text = "\n".join(["## Core", before, RESERVED_TABLE, "## Next", after])

    def check_inventories(page):
        assert _documented_ids(page) == {"viewset.E001", "crud_views.W332"}
        assert _reserved_ids(page) == {"crud_views.E332", "crud_views.E333"}

    check_inventories(text)
    check_inventories(text.replace(ROW_333, "### Nested\n" + ROW_333).replace("## Next", "# Next"))
    split = text.replace(ROW_333, f"## Peer\n{RESERVED_HEADING}\n{RESERVED_HEADER}\n{RESERVED_SEPARATOR}\n{ROW_333}")
    with pytest.raises(AssertionError, match="Repeated reservation heading at line 8"):
        _reserved_ids(split)

    for hidden in ("<!--\n{}\n-->", "```markdown\n{}\n```", "~~~\n{}\n~~~", "    {}", "\t{}"):
        check_inventories(text.replace(before, hidden.format(RESERVED_HEADING) + "\n" + before))
        check_inventories(text.replace(ROW_333, hidden.format("## Hidden peer") + "\n" + ROW_333))
        for row, remaining in ((ROW_332, "crud_views.E333"), (ROW_333, "crud_views.E332")):
            assert _reserved_ids(text.replace(row, hidden.format(row))) == {remaining}
            check_inventories(text.replace(row, row + "\n" + hidden.format(row)))

    fenced = RESERVED_TABLE.replace(ROW_333, f"~~~text\n~~~ Example ~~~\n{ROW_333}\n~~~ End ~~~\n~~~")
    assert _reserved_ids(fenced) == {"crud_views.E332"}

    unclosed = RESERVED_TABLE.replace(ROW_333, "<!--\n" + ROW_333)
    assert _reserved_ids(unclosed) == {"crud_views.E332"}


def test_reservation_visibility():
    code = "crud_views.E332"
    owner, meaning = RESERVATIONS[code]
    assert _reserved_rows(RESERVED_TABLE) == RESERVATIONS
    for extension, condition in (("`other`", meaning), (owner, "Wrong condition.")):
        changed = f"|  `{code}`  | {extension} | {condition} |"
        page = RESERVED_TABLE.replace(ROW_332, f"<!--\n{ROW_332}\n-->\n{changed}")
        assert _reserved_ids(page) == set(RESERVATIONS)
        rows = _reserved_rows(page)
        assert rows[code] == (extension, condition)
        assert rows != RESERVATIONS


def test_current_source_respects_reservations():
    text = REFERENCE.read_text()
    assert _reservation_problems(_source_ids(), _documented_ids(text), _reserved_ids(text)) == []


def test_reservation_collisions(tmp_path):
    reserved = _reserved_ids(REFERENCE.read_text())
    assert reserved == {"crud_views.E332", "crud_views.E333"}
    _fixture_source(tmp_path, 'from django.core.checks import Error\nError("bad", id="crud_views.E332")\n')
    source = _source_ids(tmp_path)
    documented = _documented_ids("| `crud_views.E332` | Hijacked by core. |")
    emitted = "Reserved ID emitted by core: crud_views.E332"
    claimed = "Reserved ID documented as core: crud_views.E332"
    assert _reservation_problems(source, set(), reserved) == [emitted]
    assert _reservation_problems(set(), documented, reserved) == [claimed]
    assert _reservation_problems(set(), set(), reserved) == []
    assert _inventory_problems(source, documented) == []
    assert _reservation_problems(source, documented, reserved) == [emitted, claimed]
    assert _reservation_problems({"crud_views.W332"}, {"crud_views.W332"}, reserved) == []


def test_reservation_order(tmp_path):
    calls = ['Error("bad", id="crud_views.E332")', 'Error("bad", id="crud_views.E333")']
    core = ["| `crud_views.E332` | First. |", "| `crud_views.E333` | Second. |"]
    reserved = [ROW_332, ROW_333]
    for order in (1, -1):
        source = "\n".join(["from django.core.checks import Error", *calls[::order]])
        _fixture_source(tmp_path, source)
        text = "\n".join(
            [
                "## Core",
                "| ID | Meaning |",
                "|---|---|",
                *core[::order],
                RESERVED_HEADING,
                RESERVED_HEADER,
                RESERVED_SEPARATOR,
                *reserved[::order],
            ]
        )
        assert _reservation_problems(_source_ids(tmp_path), _documented_ids(text), _reserved_ids(text)) == [
            "Reserved ID emitted by core: crud_views.E332",
            "Reserved ID emitted by core: crud_views.E333",
            "Reserved ID documented as core: crud_views.E332",
            "Reserved ID documented as core: crud_views.E333",
        ]


def test_malformed_reserved_rows_fail():
    for row in (ROW_332, ROW_333):
        assert _reserved_ids(RESERVED_TABLE.replace(row, "")) != set(RESERVATIONS)
    for replacement in ("viewset.E332", "crud_views.W332"):
        assert _reserved_ids(RESERVED_TABLE.replace("crud_views.E332", replacement)) == {replacement, "crud_views.E333"}

    for row, diagnostic in (
        ("|   | `ext` | Meaning |", "Blank reserved ID at line 4"),
        ("| `   ` | `ext` | Meaning |", "Invalid reserved ID at line 4"),
        ("| `crud_views.E332 ` | `ext` | Meaning |", "Invalid reserved ID at line 4"),
        ("| crud_views.E332 | `ext` | Meaning |", "Invalid reserved ID at line 4"),
        ("| `crud_views.E33` | `ext` | Meaning |", "Invalid reserved ID at line 4"),
        ("| `crud_views.X332` | `ext` | Meaning |", "Invalid reserved ID at line 4"),
        ("| `experimental_navigation.E001` | `ext` | Meaning |", "Invalid reserved ID at line 4"),
    ):
        with pytest.raises(AssertionError, match=f"^{diagnostic}$"):
            _reserved_ids(RESERVED_TABLE.replace(ROW_332, row))

    # Keep both valid rows so an accidental skip of the extra line cannot pass.
    for row, diagnostic in (
        (ROW_332, "Duplicate reserved ID: crud_views.E332 at line 5"),
        ("| `crud_views.E334` |    | Meaning |", "Blank extension for crud_views.E334 at line 5"),
        ("| `crud_views.E334` | `ext` |    |", "Blank meaning for crud_views.E334 at line 5"),
        (RESERVED_HEADER, "Repeated reserved header at line 5"),
        (RESERVED_SEPARATOR, "Repeated reserved separator at line 5"),
        ("| `crud_views.E334` | `ext` | Meaning", "Malformed reserved row at line 5:"),
        ("| `crud_views.E334` | Meaning |", "Malformed reserved row at line 5:"),
        ("| `crud_views.E334` | `ext` | Meaning | Extra |", "Malformed reserved row at line 5:"),
        ("| ID | Extension | Meaning | Extra", "Malformed reserved row at line 5:"),
        ("|---|---|---|Extra", "Malformed reserved row at line 5:"),
        ("|---|---|", "Malformed reserved row at line 5:"),
        ("|---|---|---|---|", "Malformed reserved row at line 5:"),
    ):
        with pytest.raises(AssertionError, match=re.escape(diagnostic)):
            _reserved_ids(RESERVED_TABLE.replace(ROW_333, row + "\n" + ROW_333))


def test_reserved_table_requires_adjacent_header_and_separator():
    header, separator = RESERVED_HEADER, RESERVED_SEPARATOR
    missing_header = "Expected reserved header at line 2"
    missing_separator = "Expected reserved separator at line 3"
    for lines, diagnostic in (
        ([separator, ROW_332, ROW_333], missing_header),
        ([header, ROW_332, ROW_333], missing_separator),
        ([ROW_332, ROW_333], missing_header),
        ([separator, header, ROW_332, ROW_333], missing_header),
        ([ROW_332, header, separator, ROW_333], missing_header),
        ([header, "", separator, ROW_332, ROW_333], missing_separator),
        ([header, "|---|---|bad|", ROW_332, ROW_333], missing_separator),
        ([header], missing_separator),
        (["## Next"], "Expected reserved header after heading at line 1"),
    ):
        with pytest.raises(AssertionError, match=diagnostic):
            _reserved_ids("\n".join([RESERVED_HEADING, *lines]))
