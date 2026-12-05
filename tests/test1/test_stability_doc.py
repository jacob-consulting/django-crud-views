"""Check policy declarations, exports, consumer imports and finite theme inventories.

Plain imports check module paths only, not subsequent attribute access or data flow (D-10).
Fragments use bounded import-statement extraction, not execution or a general Python lexer.
Only literal top-level __all__ declarations identify public modules; dir() is not an API list.
Registry comparisons use named reference tables and declared defaults, never merged app state.
"""

import ast
import importlib
import keyword
import re
import subprocess
import textwrap
from copy import deepcopy
from pathlib import Path

import pytest
from django.template.loader import get_template
from django.test import override_settings

POLICY = Path(__file__).resolve().parents[2] / "docs/development/stability.md"
PACKAGE_HEADINGS = {
    "### `crud_views` (core)": "crud_views",
    "### `crud_views_workflow`": "crud_views_workflow",
    "### `crud_views_polymorphic`": "crud_views_polymorphic",
    "### `crud_views_guardian`": "crud_views_guardian",
    "### `crud_views_object_detail`": "crud_views_object_detail",
}
IDENTIFIER = r"[A-Za-z_][A-Za-z_0-9]*"
MODULE = rf"{IDENTIFIER}(?:\.{IDENTIFIER})+"
HEADER = re.compile(rf"\*\*[^*\n]+\*\* — `({MODULE})`:")
NAMES = re.compile(rf"`{IDENTIFIER}`(?:\s*,\s*`{IDENTIFIER}`)*\.?")
ROOT = POLICY.parents[2]
REFERENCE_SECTIONS = {
    "docs/reference/icons.md": ("## Public theme API", "crud_views"),
    "docs/reference/buttons.md": ("## Public theme API", "crud_views"),
    "docs/reference/theme.md": ("## Public theme API", "crud_views"),
    "docs/reference/assets.md": ("## Public theme API", "crud_views"),
}
# (file, module, name) -> owner of the remaining canonical-import migration.
TEMPORARY_PATH_EXCEPTIONS = {
    ("examples/bootstrap5/library/views.py", "crud_views.lib.views.list", "ListViewFilterFormHelper"): "06.69",
}
HISTORICAL_SOURCES = {"CHANGELOG.md", "docs/migrating-1.0.md"}
RECIPE_SOURCE = "docs/reference/object_detail_settings.md"
RECIPE_START = "<!-- object-detail-settings-fixture:start -->"
RECIPE_END = "<!-- object-detail-settings-fixture:end -->"
RECIPE_IMPORT_ALIASES = {
    ("crud_views_object_detail.lib", "conf"): None,
    ("crud_views_object_detail.templatetags", "crud_views_object_detail"): "tags",
}
# Mask strings/comments before finding statement starts in incomplete fragments. Preserve
# newlines and offsets, including multiline quoted examples that happen to contain imports.
STRINGS_AND_COMMENTS = re.compile(
    r"\"\"\"(?:\\[\s\S]|(?!\"\"\")[^\\])*\"\"\""
    r"|'''(?:\\[\s\S]|(?!''')[^\\])*'''"
    r"|\"(?:\\[\s\S]|[^\"\\\n])*\"|'(?:\\[\s\S]|[^'\\\n])*'|\#[^\n]*"
)


def tracked_paths(root):
    output = subprocess.check_output(["git", "ls-files", "-z"], cwd=root, text=True)
    return [Path(path) for path in output.split("\0") if path]


def collect_public_exports(root):
    """Return (module, actual exported name, source file, __all__ line) records."""
    exports = []
    for path in tracked_paths(root):
        if path.suffix != ".py" or path.parts[0] != "src" or not path.parts[1].startswith("crud_views"):
            continue
        if path.parts[1] == "crud_views_experimental":
            continue
        tree = ast.parse((root / path).read_text(), filename=str(path))
        for node in tree.body:
            if not isinstance(node, (ast.Assign, ast.AnnAssign)):
                continue
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            if not any(isinstance(target, ast.Name) and target.id == "__all__" for target in targets):
                continue
            literal = ast.literal_eval(node.value)
            assert isinstance(literal, (list, tuple)) and all(isinstance(name, str) for name in literal), (
                f"{path}:{node.lineno}: expected a literal public __all__ list"
            )
            parts = list(path.with_suffix("").parts[1:])
            if parts[-1] == "__init__":
                parts.pop()
            module = ".".join(parts)
            exports.extend(
                (module, name, path.as_posix(), node.lineno) for name in importlib.import_module(module).__all__
            )
    return exports


def assert_public_exports_listed(exports, declarations):
    pairs = {(module, name) for module, name, *_ in declarations}
    for module, name, source, line in exports:
        assert (module, name) in pairs, f"{source}:{line}: unlisted public export {module}.{name}"


def iter_fences(text, source):
    """Yield every fence, regardless of its language label, retaining file line offsets."""
    opening = None
    lines = text.splitlines(keepends=True)
    for index, line in enumerate(lines):
        if opening is None:
            match = re.match(r"^((?:[ \t]*>[ \t]?)*)[ \t]*(`{3,}|~{3,})[^\n]*$", line)
            if match:
                opening, start = match[2], index + 1
                quote_depth = match[1].count(">")
                body = []
        else:
            # Remove only the quote containers enclosing this fence, not Python content.
            if quote_depth:
                line = re.sub(rf"^(?:[ \t]*>[ \t]?){{{quote_depth}}}", "", line)
            if re.fullmatch(rf"\s*{re.escape(opening[0])}{{{len(opening)},}}\s*", line):
                yield source, "".join(body), start + 1, True
                opening = None
            else:
                body.append(line)
    if opening is not None:
        raise ValueError(f"{source}:{start}: unclosed code fence")


def iter_consumer_sources(root):
    for path in tracked_paths(root):
        source = path.as_posix()
        if source in HISTORICAL_SOURCES or any(part in {"test", "tests"} for part in path.parts):
            continue
        if path.name == "tests.py" or path.name.startswith("test_") or path.name.endswith("_test.py"):
            continue
        if source == "README.md" or (path.parts[0] == "docs" and path.suffix == ".md"):
            yield from iter_fences((root / path).read_text(), source)
        elif path.parts[0] == "examples" and path.suffix == ".py":
            yield source, (root / path).read_text(), 1, False


def fragment_import_trees(text, source, start_line):
    """Isolate statement-start imports, including parenthesized/backslash continuations."""
    masked = STRINGS_AND_COMMENTS.sub(lambda match: re.sub(r"[^\n]", " ", match[0]), text)
    consumed = 0
    for match in re.finditer(r"(?m)(?:^[ \t]*|;[ \t]*)(?:from|import)\b", masked):
        begin = match.start()
        if begin < consumed:
            continue
        # A semicolon belongs to the preceding statement, not this import.
        if masked[begin] == ";":
            begin += 1
        end = masked.find("\n", begin)
        end = len(masked) if end < 0 else end
        while end < len(masked):
            statement = masked[begin:end]
            if statement.count("(") <= statement.count(")") and not statement.rstrip().endswith("\\"):
                break
            following = masked.find("\n", end + 1)
            end = len(masked) if following < 0 else following
        consumed = end
        # Other fence languages have their own import syntax (for example JS's
        # `import * as bootstrap`). Only crud_views Python imports are this guard's input.
        if not re.search(r"\bcrud_views\w*\b", masked[begin:end]):
            continue
        line = start_line + text.count("\n", 0, begin)
        try:
            yield ast.parse(textwrap.dedent(text[begin:end]).strip(), filename=source), line
        except SyntaxError as error:
            raise ValueError(f"{source}:{line}: malformed import statement: {text[begin:end].strip()}") from error


def parse_consumer_imports(text, source, start_line=1, fragment=False):
    """Return (kind, module, original name or None, source, line), never executing input."""
    try:
        trees = [(ast.parse(textwrap.dedent(text), filename=source), start_line)]
    except SyntaxError as error:
        if not fragment:
            raise ValueError(f"{source}:{start_line + error.lineno - 1}: invalid Python source") from error
        trees = fragment_import_trees(text, source, start_line)
    imports = []
    for tree, offset in trees:
        for node in ast.walk(tree):
            if not isinstance(node, (ast.Import, ast.ImportFrom)):
                continue
            for alias in node.names:
                module = node.module or "" if isinstance(node, ast.ImportFrom) else alias.name
                if not module.startswith("crud_views") or module.split(".")[0] == "crud_views_experimental":
                    continue
                line = offset + node.lineno - 1
                name = alias.name if isinstance(node, ast.ImportFrom) else None
                if name == "*":
                    raise ValueError(f"{source}:{line}: wildcard import from {module} is not checked")
                if isinstance(node, ast.ImportFrom) and node.level:
                    raise ValueError(f"{source}:{line}: relative import from {module} is not canonical")
                pair = (module, name)
                if pair in RECIPE_IMPORT_ALIASES and alias.asname != RECIPE_IMPORT_ALIASES[pair]:
                    raise ValueError(f"{source}:{line}: unexpected recipe alias for {module}.{name}")
                imports.append(("from" if name is not None else "import", module, name, source, line))
    return imports


def recipe_ranges(text, source):
    """Require exactly one ordered, whole-line marker pair in the one approved file."""
    if source != RECIPE_SOURCE:
        return {}
    lines = text.splitlines()
    if text.count(RECIPE_START) != 1 or text.count(RECIPE_END) != 1:
        raise ValueError(f"{source}: expected exactly one settings-fixture marker pair")
    if RECIPE_START not in lines or RECIPE_END not in lines or lines.index(RECIPE_START) >= lines.index(RECIPE_END):
        raise ValueError(f"{source}: malformed settings-fixture marker pair")
    return {source: (lines.index(RECIPE_START) + 1, lines.index(RECIPE_END) + 1)}


def module_ancestors(module):
    parts = module.split(".")
    return {".".join(parts[:end]) for end in range(1, len(parts) + 1)}


def assert_consumer_imports_listed(imports, declarations, recipe_ranges):
    pairs = {(module, name) for module, name, *_ in declarations}
    allowed_modules = set().union(*(module_ancestors(module) for module, _ in pairs))
    for kind, module, name, source, line in imports:
        location_pairs = {(path, symbol) for file, path, symbol in TEMPORARY_PATH_EXCEPTIONS if file == source}
        start, end = recipe_ranges.get(RECIPE_SOURCE, (0, 0))
        if source == RECIPE_SOURCE and start < line < end:
            location_pairs |= RECIPE_IMPORT_ALIASES.keys()
        if kind == "from":
            allowed = (module, name) in pairs | location_pairs
        else:
            location_modules = set().union(*(module_ancestors(path) for path, _ in location_pairs))
            allowed = module in allowed_modules | location_modules
        assert allowed, (
            f"{source}:{line}: unlisted consumer import {module}.{name}"
            if name
            else (f"{source}:{line}: unlisted consumer module {module}")
        )


def test_actual_public_exports_are_declared():
    exports = collect_public_exports(ROOT)
    assert exports
    assert_public_exports_listed(exports, collect_import_declarations(ROOT))


def test_context_button_reference_matches_policy():
    from crud_views.lib.view.buttons import FilterContextButton

    declarations = collect_import_declarations(ROOT)
    imports = [
        item
        for source, text, line, fragment in iter_consumer_sources(ROOT)
        if source == "docs/reference/context_buttons.md"
        for item in parse_consumer_imports(text, source, line, fragment)
    ]
    assert imports
    assert_consumer_imports_listed(imports, declarations, {})
    filters = [(module, name) for _, module, name, _, _ in imports if name == "FilterContextButton"]
    assert filters == [("crud_views.lib.view", "FilterContextButton")] * 2
    assert all(getattr(importlib.import_module(module), name) is FilterContextButton for module, name in filters)


def test_actual_consumer_imports_match_policy():
    imports = [
        item
        for source, text, line, fragment in iter_consumer_sources(ROOT)
        for item in parse_consumer_imports(text, source, line, fragment)
    ]
    assert imports
    ranges = recipe_ranges((ROOT / RECIPE_SOURCE).read_text(), RECIPE_SOURCE)
    assert_consumer_imports_listed(imports, collect_import_declarations(ROOT), ranges)


@pytest.mark.parametrize(
    "page,start,module,names",
    [
        ("object_detail_badges.md", 6, "crud_views_object_detail.lib", ["x", "BadgeConfig"]),
        ("object_detail_configuration.md", 22, "crud_views_object_detail.lib", ["x"]),
        ("object_detail_links.md", 6, "crud_views_object_detail.lib", ["x", "LinkConfig"]),
        ("workflow_view.md", 645, "crud_views_workflow.lib", ["WorkflowComment"]),
    ],
)
def test_actual_incomplete_fences_retain_imports_and_locations(page, start, module, names):
    source = f"docs/reference/{page}"
    text = next(text for file, text, line, _ in iter_consumer_sources(ROOT) if file == source and line == start)
    with pytest.raises(SyntaxError):
        ast.parse(text)
    imports = parse_consumer_imports(text, source, start, fragment=True)
    assert imports == [("from", module, name, source, start) for name in names]
    changed = text.replace(f"import {names[0]}", "import UnlistedFragmentName", 1)
    with pytest.raises(AssertionError, match=re.escape(f"{source}:{start}: unlisted consumer import")):
        assert_consumer_imports_listed(
            parse_consumer_imports(changed, source, start, fragment=True),
            parse_import_declarations(POLICY.read_text()),
            {},
        )


def consumer_fixture(tmp_path, sources):
    """Use a real tracked source set so discovery and parsing are exercised together."""
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    for source, text in sources.items():
        path = tmp_path / source
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    subprocess.run(["git", "add", "--", *sources], cwd=tmp_path, check=True)
    return [
        item
        for source, text, line, fragment in iter_consumer_sources(tmp_path)
        for item in parse_consumer_imports(text, source, line, fragment)
    ]


def test_guard_rejects_unlisted_documented_import(tmp_path):
    imports = consumer_fixture(
        tmp_path,
        {"docs/reference/added.md": "# Added\n\n```python\nfrom crud_views.lib.view import UnlistedName\n```\n"},
    )
    with pytest.raises(
        AssertionError,
        match=r"docs/reference/added.md:4: unlisted consumer import crud_views.lib.view.UnlistedName",
    ):
        assert_consumer_imports_listed(imports, parse_import_declarations(POLICY.read_text()), {})


@pytest.mark.parametrize("prefix", ["> ", ">> ", "> > "])
@pytest.mark.parametrize("fence", ["```", "~~~~"])
def test_blockquoted_fences_retain_imports_and_locations(tmp_path, prefix, fence):
    imports = consumer_fixture(
        tmp_path,
        {
            "docs/quoted.md": (
                f"# Quoted\n\n{prefix}{fence}python\n"
                f"{prefix}from crud_views.lib.view import ContextButton\n"
                f"{prefix}from crud_views.lib.view import UnlistedName\n{prefix}{fence}\n"
            )
        },
    )
    assert imports == [
        ("from", "crud_views.lib.view", "ContextButton", "docs/quoted.md", 4),
        ("from", "crud_views.lib.view", "UnlistedName", "docs/quoted.md", 5),
    ]
    declarations = parse_import_declarations(POLICY.read_text())
    assert_consumer_imports_listed(imports[:1], declarations, {})
    with pytest.raises(AssertionError, match=r"docs/quoted.md:5: unlisted consumer import"):
        assert_consumer_imports_listed(imports, declarations, {})


def test_guard_rejects_unlisted_public_export(monkeypatch):
    from crud_views.lib import view

    monkeypatch.setattr(view, "__all__", [*view.__all__, "UnlistedExport"])
    exports = collect_public_exports(ROOT)
    with pytest.raises(
        AssertionError,
        match=r"src/crud_views/lib/view/__init__.py:\d+: unlisted public export crud_views.lib.view.UnlistedExport",
    ):
        assert_public_exports_listed(exports, parse_import_declarations(POLICY.read_text()))


def test_guard_rejects_nonexistent_policy_name():
    text = POLICY.read_text().replace("`FilterContextButton`", "`NonexistentPolicyObject`", 1)
    line = next(line for _, name, line in parse_import_declarations(text) if name == "NonexistentPolicyObject")
    with pytest.raises(
        AssertionError, match=rf"line {line}: cannot import crud_views.lib.view.NonexistentPolicyObject"
    ) as error:
        import_declarations(text)
    assert isinstance(error.value.__cause__, AttributeError)


@pytest.mark.parametrize(
    "label", ["python", "bash", "", "django", "html", "html+django", "mermaid", "json", "js", "css", "text"]
)
@pytest.mark.parametrize("fence", ["```", "~~~~"])
def test_every_fence_label_and_delimiter_is_scanned(tmp_path, label, fence):
    imports = consumer_fixture(
        tmp_path,
        {
            "docs/recipe.md": (
                f"# Recipe\n\n    {fence}{label}\n    from crud_views.lib.view import ContextButton\n    {fence}\n"
            )
        },
    )
    assert imports == [("from", "crud_views.lib.view", "ContextButton", "docs/recipe.md", 4)]
    assert_consumer_imports_listed(imports, parse_import_declarations(POLICY.read_text()), {})


@pytest.mark.parametrize("fragment", [False, True])
@pytest.mark.parametrize(
    "statement",
    [
        "from crud_views.lib.view import ContextButton as Button, CardAction as Action",
        "from crud_views.lib.view import (\n    ContextButton as Button,\n    CardAction as Action,\n)",
        "from crud_views.lib.view import ContextButton as Button, \\\n    CardAction as Action",
        "from crud_views.lib.view import ContextButton as Button; from crud_views.lib.view import CardAction as Action",
    ],
)
def test_aliases_multiline_and_continuations_keep_original_names(statement, fragment):
    text = textwrap.indent(statement, "    ") + ('\n"properties": []\n' if fragment else "\n")
    imports = parse_consumer_imports(text, "docs/recipe.md", 20, fragment)
    assert imports == [
        ("from", "crud_views.lib.view", "ContextButton", "docs/recipe.md", 20),
        ("from", "crud_views.lib.view", "CardAction", "docs/recipe.md", 20),
    ]


@pytest.mark.parametrize("fragment", [False, True])
@pytest.mark.parametrize(
    "text",
    [
        "# from crud_views.unknown import Hidden\n",
        'example = "from crud_views.unknown import Hidden"\n',
        'example = """\nfrom crud_views.unknown import Hidden\n"""\n',
        "example = '''\nfrom crud_views.unknown import Hidden\n'''\n",
        'example = r"""an escaped quote: \\"\nfrom crud_views.unknown import Hidden\n"""\n',
    ],
)
def test_comments_and_string_content_are_not_imports(text, fragment):
    text += '\n"properties": []\n' if fragment else ""
    assert parse_consumer_imports(text, "docs/recipe.md", 30, fragment) == []


@pytest.mark.parametrize("fragment", [False, True])
@pytest.mark.parametrize(
    "statement",
    [
        "from crud_views.lib.view import *",
        "from crud_views.lib.view import",
        "from crud_views.lib.view import (ContextButton,",
        "from crud_views.lib.view import ContextButton as",
        "import crud_views.lib.view as",
        "from crud_views.lib.view ContextButton",
    ],
)
def test_wildcard_and_malformed_imports_fail_with_locations(statement, fragment):
    text = statement + ('\n"properties": []\n' if fragment else "\n")
    with pytest.raises(ValueError, match=r"docs/broken.md:40:.*(crud_views|invalid Python)"):
        parse_consumer_imports(text, "docs/broken.md", 40, fragment)


def test_other_languages_imports_do_not_hide_python_imports():
    text = 'import * as bootstrap from "bootstrap";\nfrom crud_views.lib.view import Unknown\n'
    imports = parse_consumer_imports(text, "docs/recipe.md", 10, fragment=True)
    assert imports == [("from", "crud_views.lib.view", "Unknown", "docs/recipe.md", 11)]
    with pytest.raises(AssertionError, match=r"docs/recipe.md:11:.*Unknown"):
        assert_consumer_imports_listed(imports, parse_import_declarations(POLICY.read_text()), {})


def test_consumer_snippets_are_never_executed(tmp_path):
    sentinel = tmp_path / "executed"
    text = f"from pathlib import Path\nPath({str(sentinel)!r}).touch()\nfrom crud_views.lib.view import ContextButton\n"
    imports = consumer_fixture(
        tmp_path,
        {
            "README.md": f"```python\n{text}```\n",
            "docs/fragment.md": f'~~~text\n{text}\n"properties": []\n~~~\n',
            "examples/app/views.py": text,
        },
    )
    assert len(imports) == 3
    assert_consumer_imports_listed(imports, parse_import_declarations(POLICY.read_text()), {})
    assert not sentinel.exists()


def test_reference_consumer_imports_require_exact_module_name_pairs():
    declarations = collect_import_declarations(ROOT)
    for module, name, source, _ in declarations:
        if source not in REFERENCE_SECTIONS:
            continue
        imports = parse_consumer_imports(f"from {module} import {name}", "docs/theme.md")
        assert_consumer_imports_listed(imports, declarations, {})
        for invalid_module, invalid_name in ((module + ".wrong", name), (module, "UnlistedSibling")):
            imports = parse_consumer_imports(f"from {invalid_module} import {invalid_name}", "docs/theme.md")
            with pytest.raises(
                AssertionError,
                match=re.escape(f"docs/theme.md:1: unlisted consumer import {invalid_module}.{invalid_name}"),
            ):
                assert_consumer_imports_listed(imports, declarations, {})


@pytest.mark.parametrize("source,module,name", TEMPORARY_PATH_EXCEPTIONS)
def test_temporary_import_exceptions_require_exact_file_module_and_name(source, module, name):
    declarations = parse_import_declarations(POLICY.read_text())
    imports = parse_consumer_imports(f"from {module} import {name}", source)
    assert_consumer_imports_listed(imports, declarations, {})
    for file, path, symbol in (
        ("docs/wrong.md", module, name),
        (source, module + ".wrong", name),
        (source, module, "UnlistedSibling"),
    ):
        imports = parse_consumer_imports(f"from {path} import {symbol}", file)
        with pytest.raises(AssertionError, match=re.escape(f"{file}:1: unlisted consumer import {path}.{symbol}")):
            assert_consumer_imports_listed(imports, declarations, {})


def settings_recipe(imports):
    return f"{RECIPE_START}\n```python\n{imports}\n```\n{RECIPE_END}\n"


@pytest.mark.parametrize(
    "statement",
    [
        "from crud_views_object_detail.lib import conf",
        "from crud_views_object_detail.templatetags import crud_views_object_detail as tags",
    ],
)
def test_internal_imports_require_the_exact_recipe_region(statement):
    text = settings_recipe(statement)
    ranges = recipe_ranges(text, RECIPE_SOURCE)
    declarations = parse_import_declarations(POLICY.read_text())
    imports = parse_consumer_imports(statement, RECIPE_SOURCE, 3)
    assert_consumer_imports_listed(imports, declarations, ranges)
    for source, line in ((RECIPE_SOURCE, 1), (RECIPE_SOURCE, 5), ("docs/wrong.md", 3)):
        imports = parse_consumer_imports(statement, source, line)
        with pytest.raises(AssertionError, match=re.escape(f"{source}:{line}: unlisted consumer import")):
            assert_consumer_imports_listed(imports, declarations, ranges)


@pytest.mark.parametrize(
    "statement",
    [
        "from crud_views_object_detail.lib import conf as settings",
        "from crud_views_object_detail.templatetags import crud_views_object_detail",
        "from crud_views_object_detail.templatetags import crud_views_object_detail as other",
    ],
)
def test_recipe_aliases_cannot_change(statement):
    with pytest.raises(ValueError, match=rf"{RECIPE_SOURCE}:3: unexpected recipe alias"):
        parse_consumer_imports(statement, RECIPE_SOURCE, 3)


@pytest.mark.parametrize(
    "statement",
    [
        "from crud_views_object_detail.lib import conf, UnlistedSibling",
        "from crud_views_object_detail.templatetags import crud_views_object_detail as tags, UnlistedSibling",
        "from crud_views_object_detail.lib.conf import crud_views_object_detail_settings",
        "from crud_views_object_detail.templatetags.crud_views_object_detail import crud_views_object_detail_settings",
        "from crud_views_object_detail.wrong import conf",
    ],
)
def test_recipe_does_not_allow_extra_symbols_or_module_contents(statement):
    ranges = recipe_ranges(settings_recipe(statement), RECIPE_SOURCE)
    with pytest.raises(AssertionError, match=rf"{RECIPE_SOURCE}:3: unlisted consumer import"):
        assert_consumer_imports_listed(
            parse_consumer_imports(statement, RECIPE_SOURCE, 3), parse_import_declarations(POLICY.read_text()), ranges
        )


@pytest.mark.parametrize(
    "text",
    [
        "",
        RECIPE_START,
        RECIPE_END,
        RECIPE_END + "\n" + RECIPE_START,
        RECIPE_START + "\n" + RECIPE_START + "\n" + RECIPE_END,
        RECIPE_START + "\n" + RECIPE_END + "\n" + RECIPE_END,
        "prefix " + RECIPE_START + "\n" + RECIPE_END,
    ],
)
def test_recipe_markers_fail_closed(text):
    with pytest.raises(ValueError, match=rf"{RECIPE_SOURCE}:.*marker pair"):
        recipe_ranges(text, RECIPE_SOURCE)
    assert recipe_ranges(settings_recipe(""), "docs/wrong.md") == {}


@pytest.mark.parametrize("module", ["crud_views", "crud_views.lib", "crud_views.lib.view", "crud_views.lib.icons"])
def test_plain_imports_validate_paths_without_attribute_analysis(module):
    text = f"import {module} as alias\nalias.unlisted_attribute()\n"
    imports = parse_consumer_imports(text, "docs/recipe.md")
    assert imports == [("import", module, None, "docs/recipe.md", 1)]
    assert_consumer_imports_listed(imports, collect_import_declarations(ROOT), {})
    with pytest.raises(AssertionError, match=rf"{module}.unlisted_attribute"):
        assert_consumer_imports_listed(
            parse_consumer_imports(f"from {module} import unlisted_attribute", "docs/recipe.md"),
            parse_import_declarations(POLICY.read_text()),
            {},
        )


@pytest.mark.parametrize(
    "module", ["crud_views.lib.view.buttons", "crud_views.lib.icons.private", "crud_views.lib.settings"]
)
def test_unapproved_deep_module_imports_fail(module):
    with pytest.raises(AssertionError, match=re.escape(f"docs/recipe.md:1: unlisted consumer module {module}")):
        assert_consumer_imports_listed(
            parse_consumer_imports(f"import {module}", "docs/recipe.md"),
            parse_import_declarations(POLICY.read_text()),
            {},
        )


def test_plain_module_location_exception_does_not_spread():
    text = "import crud_views.lib.views.list"
    declarations = parse_import_declarations(POLICY.read_text())
    assert_consumer_imports_listed(
        parse_consumer_imports(text, "examples/bootstrap5/library/views.py"), declarations, {}
    )
    with pytest.raises(AssertionError, match=r"docs/wrong.md:1:.*crud_views.lib.views.list"):
        assert_consumer_imports_listed(parse_consumer_imports(text, "docs/wrong.md"), declarations, {})


def test_only_named_test_and_historical_sources_are_excluded(tmp_path):
    ignored = [
        "CHANGELOG.md",
        "docs/migrating-1.0.md",
        "tests/test1/views.py",
        "examples/app/tests.py",
        "examples/app/test_views.py",
        "examples/app/views_test.py",
        "examples/app/tests/views.py",
        "examples/app/test/views.py",
        "docs/tests/example.md",
    ]
    included = ["README.md", "docs/guide.md", "examples/app/views.py", "examples/app/migrations/0001_initial.py"]
    sources = dict.fromkeys(ignored + included, "from crud_views.unknown import Hidden\n")
    sources = {source: f"```text\n{text}```\n" if source.endswith(".md") else text for source, text in sources.items()}
    imports = consumer_fixture(tmp_path, sources)
    assert {source for _, _, _, source, _ in imports} == set(included)
    real_sources = {source for source, _, _, _ in iter_consumer_sources(ROOT)}
    assert "examples/bootstrap5/workflow/migrations/0001_initial.py" in real_sources
    assert not set(ignored) & real_sources


def test_experimental_import_exclusion_is_an_exact_package_boundary():
    text = "from crud_views_experimental.navigation import Unknown\nimport crud_views_experimental.private\n"
    assert parse_consumer_imports(text, "docs/experiment.md") == []
    with pytest.raises(AssertionError, match=r"crud_views_experimental_extra.Unknown"):
        assert_consumer_imports_listed(
            parse_consumer_imports("from crud_views_experimental_extra import Unknown", "docs/experiment.md"),
            parse_import_declarations(POLICY.read_text()),
            {},
        )


def test_unclosed_fence_cannot_disappear():
    with pytest.raises(ValueError, match=r"docs/broken.md:2: unclosed code fence"):
        list(iter_fences("# Heading\n```python\nfrom crud_views.lib.view import Unknown\n", "docs/broken.md"))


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
    return parse_declaration_blocks(lines, index, stop, PACKAGE_HEADINGS)


def parse_declaration_blocks(lines, index, stop, headings, owner=None):
    """Parse the same finite declaration grammar in a policy or explicitly owned reference section."""
    counts = dict.fromkeys(headings.values() if headings else [owner], 0)
    declarations, seen = [], {}
    while index < stop:
        first = lines[index].strip()
        line = index + 1
        if not first:
            index += 1
            continue
        if first.startswith("#"):
            owner = headings.get(first)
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


def collect_import_declarations(root):
    """Return (module, name, source, header line) records from the finite declaration sources."""
    source = "docs/development/stability.md"
    try:
        policy = parse_import_declarations((root / source).read_text())
    except ValueError as error:
        raise ValueError(f"{source}: {error}") from error
    declarations = [(module, name, source, line) for module, name, line in policy]
    for source, (heading, owner) in REFERENCE_SECTIONS.items():
        lines = (root / source).read_text().splitlines()
        if lines.count(heading) != 1:
            raise ValueError(f"{source}: expected unique {heading} section")
        start = lines.index(heading) + 1
        stop = next((index for index in range(start, len(lines)) if lines[index].startswith("## ")), len(lines))
        try:
            reference = parse_declaration_blocks(lines, start, stop, {}, owner)
        except ValueError as error:
            raise ValueError(f"{source}: {error}") from error
        declarations.extend((module, name, source, line) for module, name, line in reference)
    seen = {}
    for module, name, source, line in declarations:
        if name in seen:
            raise ValueError(f"{source}:{line}: duplicate name {name!r} in {module}; first declared at {seen[name]}")
        seen[name] = f"{source}:{line}"
    return declarations


def assert_declared_imports(declarations):
    for module, name, source, line in declarations:
        try:
            getattr(importlib.import_module(module), name)
        except (ImportError, AttributeError) as error:
            raise AssertionError(f"{source}:{line}: cannot import {module}.{name}: {error}") from error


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
    assert_declared_imports(collect_import_declarations(ROOT))


def test_icon_reference_declarations_join_all_three_guard_directions():
    collect = globals().get("collect_import_declarations")
    assert callable(collect), "Reference declarations must join the existing policy collection"
    declarations = collect(ROOT)
    source = "docs/reference/icons.md"
    icons = [item for item in declarations if item[2] == source]
    assert {(module, name) for module, name, _, _ in icons} == {
        ("crud_views.lib.icons", name)
        for name in (
            "Icon",
            "BOOTSTRAP_ICONS",
            "register_icons",
            "register_icon_library",
            "get_icons",
            "get_libraries",
            "resolve_icon",
            "get_icon_renderer",
        )
    }
    assert all((ROOT / source).read_text().splitlines()[line - 1].startswith("**") for _, _, _, line in icons)
    assert_declared_imports(declarations)
    assert_public_exports_listed(
        [("crud_views.lib.icons", "get_icon_renderer", "src/crud_views/lib/icons.py", 1)], declarations
    )
    imports = parse_consumer_imports("from crud_views.lib.icons import get_icon_renderer", "docs/theme.md")
    assert_consumer_imports_listed(imports, declarations, {})


@pytest.mark.parametrize(
    "page,module,names",
    [
        ("buttons", "crud_views.lib.button_classes", "register_button_classes get_button_classes get_button_class"),
        ("theme", "crud_views.lib", "register_js_namespace register_tooltip_placements register_data_prefix"),
        ("theme", "crud_views.lib.view.label_mode", "register_label_mode_defaults"),
        ("assets", "crud_views.lib.assets", "Asset register_assets"),
        ("assets", "crud_views.lib.vendor", "vendor VendorSpec check_vendored"),
        ("assets", "crud_views.lib.pipeline", "cv_sources"),
    ],
)
def test_remaining_theme_declarations_are_canonical(page, module, names):
    declarations = collect_import_declarations(ROOT)
    source = f"docs/reference/{page}.md"
    expected = {(module, name) for name in names.split()}
    assert {(owner, name) for owner, name, file, _ in declarations if file == source and owner == module} == expected
    assert_declared_imports(declarations)
    for owner, name in expected:
        imports = parse_consumer_imports(f"from {owner} import {name}", "docs/theme.md")
        assert_consumer_imports_listed(imports, declarations, {})
        without = [item for item in declarations if item[:2] != (owner, name)]
        with pytest.raises(AssertionError, match="unlisted consumer import"):
            assert_consumer_imports_listed(imports, without, {})
        with pytest.raises(AssertionError, match="unlisted public export"):
            assert_public_exports_listed([(owner, name, "src/theme.py", 1)], without)


def test_theme_policy_has_category_and_prefix_boundaries():
    policy = POLICY.read_text()
    category = policy.split("## Theme and extension API\n", 1)[1].split("## Public API\n", 1)[0]
    for page in ("buttons", "theme", "assets", "icons"):
        assert f"../reference/{page}.md#" in category
    flat = " ".join(category.split())
    assert "Minor releases may add keys but may not rename or remove them." in flat
    assert "Default CSS class values and icon glyphs are presentation" in flat
    assert "Core reserves `data-cv-*`" in flat
    assert "`data-cv-typeahead-*`" in flat
    assert "`_REGISTRY` and `_get_default_button_classes` remain internal" in flat
    assert set(re.findall(r"`(data-cv-[a-z-]+)`", category)) == {
        "data-cv-access-results",
        "data-cv-access-row",
        "data-cv-access-trace",
        "data-cv-guardian-policy",
        "data-cv-trace-outcome",
        "data-cv-trace-result",
        "data-cv-trace-summary",
        "data-cv-url",
    }
    theme = (ROOT / "docs/reference/theme.md").read_text()
    assert "[what a theme may rely on](../development/stability.md#theme-and-extension-api)" in theme


def reference_fixture(tmp_path, text, source="docs/reference/icons.md"):
    for file, content in {
        "docs/development/stability.md": POLICY.read_text(),
        **{path: (ROOT / path).read_text() for path in REFERENCE_SECTIONS},
        source: text,
    }.items():
        path = tmp_path / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
    return tmp_path


def test_reference_guard_rejects_nonexistent_symbol_with_source_location(tmp_path):
    collect = globals().get("collect_import_declarations")
    assert callable(collect), "Reference declarations must join the existing policy collection"
    source = "docs/reference/icons.md"
    text = (ROOT / source).read_text().replace("`get_icon_renderer`", "`NonexistentIconLookup`", 1)
    declarations = collect(reference_fixture(tmp_path, text))
    line = next(line for _, name, _, line in declarations if name == "NonexistentIconLookup")
    with pytest.raises(
        AssertionError,
        match=rf"{source}:{line}: cannot import crud_views.lib.icons.NonexistentIconLookup",
    ) as error:
        assert_declared_imports(declarations)
    assert isinstance(error.value.__cause__, AttributeError)


@pytest.mark.parametrize("names", ["", "`get_icons`,", "`get_icons`, `get_icons`", "`get-icons`", "`class`"])
def test_reference_guard_rejects_malformed_declarations(tmp_path, names):
    collect = globals().get("collect_import_declarations")
    assert callable(collect), "Reference declarations must join the existing policy collection"
    text = f"# Icons\n\n## Public theme API\n\n**Icons (stable)** — `crud_views.lib.icons`:\n{names}\n"
    with pytest.raises(ValueError, match=r"docs/reference/icons.md:.*line 5"):
        collect(reference_fixture(tmp_path, text))


def test_reference_guard_is_bounded_and_rejects_wrong_owner(tmp_path):
    collect = globals().get("collect_import_declarations")
    assert callable(collect), "Reference declarations must join the existing policy collection"
    block = "**Icons (stable)** — `crud_views.lib.icons`:\n`get_icons`"
    outside = "**Not a declaration** — `crud_views.unlisted`:\n`Ignored`"
    text = f"# Icons\n\n{outside}\n\n## Public theme API\n\n{block}\n\n## Other\n\n{outside}\n"
    declarations = collect(reference_fixture(tmp_path, text))
    assert [name for _, name, source, _ in declarations if source == "docs/reference/icons.md"] == ["get_icons"]
    text = text.replace("crud_views.lib.icons", "crud_views_guardian.lib.icons")
    with pytest.raises(ValueError, match=r"docs/reference/icons.md:.*package owner"):
        collect(reference_fixture(tmp_path, text))


def test_reference_guard_rejects_duplicate_policy_names(tmp_path):
    collect = globals().get("collect_import_declarations")
    assert callable(collect), "Reference declarations must join the existing policy collection"
    text = "## Public theme API\n\n**Views** — `crud_views.lib.views`:\n`ListView`\n"
    with pytest.raises(ValueError, match=r"docs/reference/icons.md:3: duplicate name 'ListView'.*stability.md"):
        collect(reference_fixture(tmp_path, text))


@pytest.mark.parametrize("source", REFERENCE_SECTIONS)
@pytest.mark.parametrize(
    "mutation", ["missing-section", "duplicate-section", "empty-section", "wrong-owner", "duplicate"]
)
def test_each_reference_section_fails_closed(tmp_path, source, mutation):
    text = (ROOT / source).read_text()
    heading = REFERENCE_SECTIONS[source][0]
    block = first_actual_block(text)
    changed = {
        "missing-section": text.replace(heading, "## Not the inventory", 1),
        "duplicate-section": text + f"\n{heading}\n",
        "empty-section": text.replace(heading, heading + "\n\n## End inventory", 1),
        "wrong-owner": text.replace(block, block.replace("crud_views.", "crud_views_guardian.", 1), 1),
        "duplicate": text.replace(block, block + "\n\n" + block, 1),
    }[mutation]
    with pytest.raises(ValueError, match=re.escape(source)):
        collect_import_declarations(reference_fixture(tmp_path, changed, source))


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
    assert len(declarations) == len(PACKAGE_HEADINGS) + 1


@pytest.mark.parametrize("tier", ["stable", "provisional"])
def test_tier_labels_preserve_the_finite_declaration_grammar(tier):
    text = sample_policy(f"**Things ({tier})** — `crud_views.example`:\n`First`, `Second`.")
    assert parse_import_declarations(text)[:2] == [
        ("crud_views.example", "First", 5),
        ("crud_views.example", "Second", 5),
    ]


@pytest.mark.parametrize(
    "block",
    [
        "**Things** — `crud_views.example` (provisional):\n`First`",
        "**Things (stable)** — `crud_views.example`:\n`First` (stable)",
        "**Things (stable)** — `crud_views.example`:\n`First`\n\n"
        "**Other (provisional)** — `crud_views.other`:\n`First`",
    ],
)
def test_tiers_do_not_hide_malformed_or_duplicate_declarations(block):
    with pytest.raises(ValueError, match="line "):
        parse_import_declarations(sample_policy(block))


@pytest.mark.parametrize(
    "label,module,names",
    [
        (
            "Tables (stable)",
            "crud_views.lib.table",
            "Table LinkDetailColumn UUIDLinkDetailColumn LinkChildColumn LinkDetailColumnMixin "
            "ActionColumn TableWithViewContext UUIDColumn NaturalDayColumn NaturalTimeColumn",
        ),
        (
            "Context buttons (stable)",
            "crud_views.lib.view",
            "ContextButton ChildContextButton ParentContextButton SiblingContextButton FilterContextButton "
            "CardAction ViewContext",
        ),
        ("Context button defaults (stable)", "crud_views.lib.viewset", "context_buttons_default"),
        ("Ancestor configuration (stable)", "crud_views.lib.viewset", "AncestorPolicy AncestorPermissions"),
        ("Breadcrumbs (stable)", "crud_views.lib.breadcrumb", "Breadcrumb BreadcrumbItem CrudViewBreadcrumbMixin"),
        (
            "Compact formsets (stable)",
            "crud_views.lib.formsets",
            "CompactLayout CompactColumn CompactWidgetCompatible",
        ),
        ("App-developer view helpers (stable)", "crud_views.lib.views", "RedirectChildView ListViewFilterFormHelper"),
        ("ViewSet exceptions (stable)", "crud_views.lib.exceptions", "ViewSetKeyFoundError ViewSetNotFoundError"),
        (
            "Conditional forms (provisional)",
            "crud_views.lib.conditional",
            "ConditionalFormSet ConditionalGroup ConditionalGroupFormMixin ConditionalGroupModelForm "
            "ModelFieldToggle QuerysetConditions ToggleGroup ToggleSource UIFieldToggle ValueToggle",
        ),
        ("Modal requests (provisional)", "crud_views.lib.view", "cv_is_modal_request"),
        ("Transition execution (provisional)", "crud_views_workflow.lib", "run_transition"),
        (
            "Guardian permission mixins (stable)",
            "crud_views_guardian.lib.mixins",
            "GuardianObjectPermissionMixin GuardianParentPermissionMixin",
        ),
        (
            "Object detail (stable)",
            "crud_views_object_detail.lib",
            "ObjectDetailView ObjectDetailViewPermissionRequired ObjectDetailMixin PropertyConfig "
            "PropertyGroupConfig BadgeConfig LinkConfig x",
        ),
        (
            "Object-detail settings class (provisional)",
            "crud_views_object_detail.lib.conf",
            "CrudViewsObjectDetailSettings",
        ),
    ],
)
def test_policy_classifies_app_developer_groups(label, module, names):
    text = POLICY.read_text()
    lines = text.splitlines()
    header = f"**{label}** — `{module}`:"
    declarations = parse_import_declarations(text)
    assert {(path, name) for path, name, line in declarations if lines[line - 1] == header} == {
        (module, name) for name in names.split()
    }


def test_policy_preserves_base_template_contract():
    text = POLICY.read_text()
    blocks = ["cv_content", "cv_filter", "cv_header", "cv_context", "cv_paragraph", "cv_breadcrumb", "cv_navbar"]
    tags = ["cv_config", "cv_css", "cv_js", "cv_messages"]
    for kind, names in (("Layout blocks", blocks), ("Template tags", tags)):
        row = next(line for line in text.splitlines() if line.startswith(f"| {kind} |"))
        assert "| Stable |" in row
        assert re.findall(r"`([^`]+)`", row) == names
    assert "../reference/templates.md#base-template" in text
    assert not set(blocks + tags) & {name for _, name, _ in parse_import_declarations(text)}


def test_object_detail_configuration_is_stable_without_python_declarations():
    text = POLICY.read_text()
    contracts = {
        "Object-detail attributes": (
            "cv_property_display cv_object_detail_layout cv_object_detail_show_help_text cv_object_detail_id"
        ),
        "Object-detail ID hook": "cv_get_object_detail_id",
        "Object-detail settings": (
            "CRUD_VIEWS_OBJECT_DETAIL_SHOW_HELP_TEXT CRUD_VIEWS_OBJECT_DETAIL_TEMPLATE_PACK_LAYOUT "
            "CRUD_VIEWS_OBJECT_DETAIL_TEMPLATE_PACK_TYPES CRUD_VIEWS_OBJECT_DETAIL_PROPERTY_TEXT_NEWLINE"
        ),
        "Object-detail tags": (
            "render_object_detail render_group render_property render_property_value cv_icon cv_button_class"
        ),
    }
    declared = {name for _, name, _ in parse_import_declarations(text)}
    for kind, names in contracts.items():
        row = next(line for line in text.splitlines() if line.startswith(f"| {kind} |"))
        assert "| Stable |" in row
        assert re.findall(r"`([^`]+)`", row) == names.split()
        assert not set(names.split()) & declared


def test_tier_authority_does_not_promote_catalogued_or_internal_names():
    text = " ".join(POLICY.read_text().replace("**", "").split())
    assert "breaking changes to the stable public API" in text
    assert "A minor release may change provisional APIs with changelog and migration guidance." in text
    assert "A patch release preserves compatibility." in text
    assert "../reference/template_tags.md" in text
    assert "The explicit tiers on this page and in the catalogue are authoritative" in text
    assert "Documenting a provisional or internal tag does not make it stable." in text
    assert "crud_views.lib.settings.crud_views_settings` is internal" in text
    assert "crud_views_settings" not in {name for _, name, _ in parse_import_declarations(POLICY.read_text())}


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
    header = block.splitlines()[0]
    module = HEADER.fullmatch(header)[1]
    text = text.replace(block, "", 1)
    if placement == "before-packages":
        anchor, owner = "## Public API", None
    elif placement == "wrong-package":
        anchor, owner = "### `crud_views_workflow`", "crud_views_workflow"
    else:
        anchor, owner = "### `crud_views` (core)", None
        block = "### Other notes\n\n" + block
    text = text.replace(anchor, anchor + "\n\n" + block, 1)
    line = text.splitlines().index(header) + 1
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


CLASS_HEADER = "| Key | Default |"
COMPLETE_CLASS_HEADER = "| Key | Complete default classes |"
LOCATION_HEADER = "| Family | Locations | Second segment | Accepted shape |"
TAG_HEADER = "| Library | Exact name | Kind | Classification |"
# Only these finite tables are inventories. Examples, optional heading overrides and
# experimental defaults have separate owners and must not enter the core comparison.
INVENTORY_TABLES = {
    "icons": [("## Default table", "| Name | Default | Used for |")],
    "classes": [
        ("## The class table", CLASS_HEADER),
        ("### Breadcrumb classes", CLASS_HEADER),
        ("### ViewSet Navigation classes", COMPLETE_CLASS_HEADER),
        ("### Bulk selection classes", COMPLETE_CLASS_HEADER),
    ],
    "workflow": [("### Optional workflow defaults", COMPLETE_CLASS_HEADER)],
    "leaf": [("### The leaf contract", "| Key | Meaning |")],
    "locations": [("## The class table", LOCATION_HEADER)],
    "tags": [
        ("## `crud_views`: stable tags", TAG_HEADER),
        ("## `crud_views`: provisional tags", TAG_HEADER),
        ("## `crud_views`: stable filter", TAG_HEADER),
        ("## `crud_views_formsets`: internal tag", TAG_HEADER),
    ],
}


def inventory_source(family):
    page = {"icons": "icons", "tags": "template_tags"}.get(family, "buttons")
    return f"docs/reference/{page}.md"


def inventory_rows(text, source, heading, header):
    """Read one explicitly named table up to the next heading, retaining line numbers.

    This deliberately supports the inventory pages' simple pipe tables only. A table
    block must have its exact header, separator and whole rows; malformed candidates
    cannot disappear into prose or an unrecognised adjacent table.
    """
    lines = text.splitlines()
    starts = [i for i, line in enumerate(lines) if line == heading]
    assert len(starts) == 1, f"{source}: expected one inventory section {heading!r}"
    start = starts[0] + 1
    end = next((i for i in range(start, len(lines)) if re.match(r"#{2,6} ", lines[i])), len(lines))
    allowed = {header}
    if heading == "## The class table":
        allowed = {CLASS_HEADER, LOCATION_HEADER}
    tables = {}
    block = []
    fence = None
    for i in range(start, end + 1):
        line = lines[i] if i < end else ""
        if line.startswith(("```", "~~~")):
            fence = None if fence == line[:3] else line[:3]
            continue
        if fence:
            continue
        if line.strip():
            block.append((i + 1, line))
            continue
        if block and any("|" in row for _, row in block):
            number, title = block[0]
            assert title in allowed, f"{source}:{number}: malformed inventory table header {title!r}"
            assert title not in tables, f"{source}:{number}: duplicate inventory table {title!r}"
            columns = len(title.split("|")) - 2
            assert len(block) > 2, f"{source}:{number}: empty inventory table"
            assert re.fullmatch(r"\|(?:\s*:?-+:?\s*\|){" + str(columns) + r"}", block[1][1]), (
                f"{source}:{block[1][0]}: malformed inventory separator"
            )
            rows = []
            for row_number, row in block[2:]:
                assert row.startswith("|") and row.endswith("|") and len(row.split("|")) == columns + 2, (
                    f"{source}:{row_number}: malformed inventory row {row!r}"
                )
                rows.append((row_number, [cell.strip() for cell in row[1:-1].split("|")]))
            tables[title] = rows
        block = []
    assert header in tables, f"{source}:{start}: missing inventory table {header!r}"
    return tables[header]


def read_registry_inventory(family, text):
    """Map exact identities to source lines, validating before set comparison."""
    source = inventory_source(family)
    entries = {}
    for heading, header in INVENTORY_TABLES[family]:
        rows = inventory_rows(text, source, heading, header)
        if family == "locations":
            assert sorted(cells[0] for _, cells in rows) == [
                "Action variants",
                "Form kinds",
                "Structural and utility slots",
            ], f"{source}: malformed location families"
        for line, cells in rows:
            if family == "tags":
                assert re.fullmatch(rf"`{IDENTIFIER}`", cells[0]) and re.fullmatch(rf"`{IDENTIFIER}`", cells[1]), (
                    f"{source}:{line}: malformed tag identity"
                )
                assert cells[2] in {"tag", "filter"}, f"{source}:{line}: invalid tag kind {cells[2]!r}"
                assert cells[3] in {"Stable", "Provisional", "Internal"}, (
                    f"{source}:{line}: invalid tag tier {cells[3]!r}"
                )
                names = [(cells[0][1:-1], cells[1][1:-1], cells[2])]
            else:
                if family == "locations" and cells[0] == "Structural and utility slots":
                    continue
                cell = cells[1] if family == "locations" else cells[0]
                token = IDENTIFIER if family == "leaf" else r"[a-z][a-z0-9:-]*"
                separator = "," if family == "locations" else "/"
                assert re.fullmatch(rf"`{token}`(?:\s*{separator}\s*`{token}`)*", cell), (
                    f"{source}:{line}: malformed inventory names {cell!r}"
                )
                names = re.findall(r"`([^`]+)`", cell)
            for name in names:
                assert name not in entries, f"{source}:{line}: duplicate inventory name {name!r}"
                entries[name] = line
    return entries


def assert_inventory_matches(family, documented, live):
    missing, extra = sorted(live - documented.keys()), sorted(documented.keys() - live)
    assert not missing and not extra, f"{inventory_source(family)}: missing={missing!r}; extra={extra!r}"


def live_inventory(family):
    from crud_views.lib.button_classes import DEFAULT_BUTTON_CLASSES
    from crud_views.lib.icons import DEFAULT_ICONS
    from crud_views.lib.view.button_data import LEAF_KEYS, LOCATIONS
    from crud_views.templatetags import crud_views, crud_views_formsets
    from crud_views_workflow.apps import CrudViewsWorkflowConfig

    return {
        "icons": set(DEFAULT_ICONS),
        "classes": set(DEFAULT_BUTTON_CLASSES),
        "workflow": set(CrudViewsWorkflowConfig.crud_views_button_class_defaults),
        "leaf": set(LEAF_KEYS),
        "locations": set(LOCATIONS),
        "tags": {
            (library, name, kind)
            for library, register in (
                ("crud_views", crud_views.register),
                ("crud_views_formsets", crud_views_formsets.register),
            )
            for kind, members in (("tag", register.tags), ("filter", register.filters))
            for name in members
        },
    }[family]


def inventory_text(family):
    return (ROOT / inventory_source(family)).read_text()


STABLE_TEMPLATE_NAMES = {
    "crud_views/modal/shell.html",
    "crud_views/snippets/form_frame.html",
    "crud_views/table/bootstrap5.html",
    "crud_views/tags/alert.html",
    "crud_views/tags/card.html",
    "crud_views/tags/list_filter.html",
    "crud_views/tags/list_filter.inner.html",
    "crud_views/view_card.content.html",
    "crud_views/tags/breadcrumb.html",
}
TEMPLATE_REFERENCE = "docs/reference/templates.md"


def assert_stable_template_inventory(text, templates_root):
    rows = inventory_rows(
        text,
        TEMPLATE_REFERENCE,
        "## Stable theme template contexts",
        "| Template | Entry point | Supplied context |",
    )
    documented = {}
    for line, cells in rows:
        assert re.fullmatch(r"`crud_views/[a-zA-Z0-9_./-]+\.html`", cells[0]) and all(cells[1:]), (
            f"{TEMPLATE_REFERENCE}:{line}: malformed template context row"
        )
        name = cells[0][1:-1]
        assert name not in documented, f"{TEMPLATE_REFERENCE}:{line}: duplicate template {name!r}"
        documented[name] = line
    missing = sorted(STABLE_TEMPLATE_NAMES - documented.keys())
    extra = sorted(documented.keys() - STABLE_TEMPLATE_NAMES)
    assert not missing and not extra, f"{TEMPLATE_REFERENCE}: missing={missing!r}; extra={extra!r}"
    for name, line in documented.items():
        assert (templates_root / name).is_file(), f"{TEMPLATE_REFERENCE}:{line}: missing stock template {name}"


def test_stable_template_inventory_matches_reference_and_stock_files():
    assert_stable_template_inventory((ROOT / TEMPLATE_REFERENCE).read_text(), ROOT / "src/crud_views/templates")


@pytest.mark.parametrize("name", sorted(STABLE_TEMPLATE_NAMES))
def test_stable_template_inventory_rejects_each_missing_reference_row(name):
    text = (ROOT / TEMPLATE_REFERENCE).read_text()
    row = next(line for line in text.splitlines() if line.startswith(f"| `{name}` |"))
    with pytest.raises(AssertionError, match=rf"{TEMPLATE_REFERENCE}: missing=.*{re.escape(name)}"):
        assert_stable_template_inventory(text.replace(row + "\n", "", 1), ROOT / "src/crud_views/templates")


@pytest.mark.parametrize("name", sorted(STABLE_TEMPLATE_NAMES))
def test_stable_template_inventory_rejects_missing_stock_even_with_loader_override(tmp_path, settings, name):
    # Build a separate stock root with one omitted file; never mutate tracked source.
    for present in STABLE_TEMPLATE_NAMES - {name}:
        path = tmp_path / present
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("stock fixture", encoding="utf-8")
    templates = deepcopy(settings.TEMPLATES)
    templates[0]["APP_DIRS"] = False
    templates[0]["OPTIONS"]["loaders"] = [
        ("django.template.loaders.locmem.Loader", {name: "theme override"}),
    ]
    with override_settings(TEMPLATES=templates):
        assert get_template(name).render({}) == "theme override"
        with pytest.raises(
            AssertionError, match=rf"{TEMPLATE_REFERENCE}:\d+: missing stock template {re.escape(name)}"
        ):
            assert_stable_template_inventory((ROOT / TEMPLATE_REFERENCE).read_text(), tmp_path)


@pytest.mark.parametrize(
    "mutation",
    [
        "duplicate",
        "unknown",
        "unquoted",
        "partial-name",
        "missing-entry",
        "missing-context",
        "empty",
        "duplicate-section",
    ],
)
def test_stable_template_inventory_rejects_malformed_reference_rows(mutation):
    text = (ROOT / TEMPLATE_REFERENCE).read_text()
    row = next(line for line in text.splitlines() if line.startswith("| `crud_views/modal/shell.html` |"))
    cells = row.split("|")
    changed = {
        "duplicate": row + "\n" + row,
        "unknown": row + "\n" + row.replace("modal/shell.html", "tags/unknown.html"),
        "unquoted": row.replace("`crud_views/modal/shell.html`", "crud_views/modal/shell.html"),
        "partial-name": row.replace("`crud_views/modal/shell.html`", "`crud_views/modal/shell.html` extra"),
        "missing-entry": "|".join([*cells[:2], " ", *cells[3:]]),
        "missing-context": "|".join([*cells[:3], " ", cells[-1]]),
    }
    if mutation == "empty":
        text = re.sub(r"^\| `crud_views/[^`]+\.html` \|.*\n", "", text, flags=re.M)
    elif mutation == "duplicate-section":
        text += "\n## Stable theme template contexts\n"
    else:
        text = text.replace(row, changed[mutation], 1)
    with pytest.raises(AssertionError, match=re.escape(TEMPLATE_REFERENCE)):
        assert_stable_template_inventory(text, ROOT / "src/crud_views/templates")


def test_stable_template_inventory_allows_row_order_and_separate_navbar_contracts():
    text = (ROOT / TEMPLATE_REFERENCE).read_text()
    rows = [
        line for line in text.splitlines() if any(line.startswith(f"| `{name}` |") for name in STABLE_TEMPLATE_NAMES)
    ]
    assert len(rows) == 9
    text = text.replace("\n".join(rows), "\n".join(reversed(rows)))
    # The existing navbar table is outside the finite nine-template section.
    assert "| `crud_views/tags/navbar.html` |" in text
    assert_stable_template_inventory(text, ROOT / "src/crud_views/templates")


@pytest.mark.parametrize("family", ["icons", "classes", "workflow", "leaf", "locations", "tags"])
def test_live_registry_inventories_reject_both_drift_directions(family):
    read = globals().get("read_registry_inventory")
    compare = globals().get("assert_inventory_matches")
    assert callable(read) and callable(compare), "Finite inventory readers and bidirectional comparison are required"
    text = inventory_text(family)
    documented = read(family, text)
    live = live_inventory(family)
    compare(family, documented, live)
    invented = ("crud_views", "invented", "tag") if family == "tags" else "invented"
    with pytest.raises(AssertionError, match=r"docs/reference/.*missing=.*invented.*extra="):
        compare(family, documented, live | {invented})
    original = sorted(documented)[0]
    line = documented[original]
    name = original[1] if family == "tags" else original
    lines = text.splitlines()
    lines[line - 1] = lines[line - 1].replace(f"`{name}`", "`invented`", 1)
    with pytest.raises(AssertionError, match=r"docs/reference/.*missing=.*extra=.*invented"):
        compare(family, read(family, "\n".join(lines)), live)


@pytest.mark.parametrize("family", INVENTORY_TABLES)
@pytest.mark.parametrize(
    "mutation",
    [
        "missing-section",
        "duplicate-section",
        "empty-section",
        "missing-table",
        "duplicate-table",
        "empty-table",
        "separator",
        "unquoted-name",
        "partial-name",
        "row-shape",
        "duplicate-name",
        "detached-row",
        "missing-row",
    ],
)
def test_registry_inventory_rejects_malformed_and_incomplete_tables(family, mutation):
    text = inventory_text(family)
    documented = read_registry_inventory(family, text)
    heading, header = INVENTORY_TABLES[family][0]
    lines = text.splitlines()
    start = lines.index(heading)
    end = next((i for i in range(start + 1, len(lines)) if re.match(r"#{2,6} ", lines[i])), len(lines))
    table = lines.index(header, start, end)
    row = table + 2
    stop = next((i for i in range(row, end) if not lines[i].strip()), end)
    if mutation == "missing-section":
        del lines[start:end]
    elif mutation == "duplicate-section":
        lines[end:end] = [heading, ""]
    elif mutation == "empty-section":
        del lines[start + 1 : end]
    elif mutation == "missing-table":
        del lines[table:stop]
    elif mutation == "duplicate-table":
        lines[stop:stop] = ["", *lines[table:stop]]
    elif mutation == "empty-table":
        del lines[row:stop]
    elif mutation == "separator":
        lines[table + 1] = "| broken |"
    elif mutation == "unquoted-name":
        lines[row] = lines[row].replace("`", "", 2)
    elif mutation == "partial-name":
        lines[row] = lines[row].replace("`", "`!", 1)
    elif mutation == "row-shape":
        lines[row] += " extra |"
    elif mutation == "duplicate-name":
        lines[row:row] = [lines[row]]
    elif mutation == "detached-row":
        lines[stop:stop] = ["", lines[row]]
    else:
        del lines[row]
    with pytest.raises(AssertionError, match=re.escape(inventory_source(family))):
        parsed = read_registry_inventory(family, "\n".join(lines))
        assert_inventory_matches(family, parsed, live_inventory(family))
    # A rejected mutation must not poison the original or make every input fail.
    assert_inventory_matches(family, documented, live_inventory(family))


@pytest.mark.parametrize("family", INVENTORY_TABLES)
def test_registry_inventory_rejects_removed_code_key(family):
    documented = read_registry_inventory(family, inventory_text(family))
    removed = sorted(documented)[0]
    with pytest.raises(AssertionError, match=r"missing=\[\]; extra=\[") as failure:
        assert_inventory_matches(family, documented, live_inventory(family) - {removed})
    assert repr(removed) in str(failure.value)


@pytest.mark.parametrize(("heading", "header"), [table for tables in INVENTORY_TABLES.values() for table in tables])
def test_every_selected_inventory_section_is_required(heading, header):
    family = next(family for family, tables in INVENTORY_TABLES.items() if (heading, header) in tables)
    text = inventory_text(family).replace(heading, "## Renamed inventory section", 1)
    with pytest.raises(AssertionError, match="expected one inventory section"):
        read_registry_inventory(family, text)


@pytest.mark.parametrize("family", INVENTORY_TABLES)
def test_inventory_order_and_presentation_values_are_not_snapshots(family):
    text = inventory_text(family)
    lines = text.splitlines()
    for heading, header in INVENTORY_TABLES[family]:
        rows = inventory_rows(text, inventory_source(family), heading, header)
        replacements = [lines[number - 1] for number, _ in rows][::-1]
        for (number, _), replacement in zip(rows, replacements, strict=True):
            if family in {"icons", "classes", "workflow", "leaf"}:
                cells = replacement.split("|")
                cells[2] = " A different presentation value or explanation "
                replacement = "|".join(cells)
            lines[number - 1] = replacement
    assert_inventory_matches(family, read_registry_inventory(family, "\n".join(lines)), live_inventory(family))


@pytest.mark.parametrize("family", ["icons", "classes", "workflow", "leaf", "locations"])
def test_duplicate_names_inside_one_cell_are_rejected(family):
    text = inventory_text(family)
    documented = read_registry_inventory(family, text)
    name = sorted(documented)[0]
    lines = text.splitlines()
    index = documented[name] - 1
    separator = "," if family == "locations" else "/"
    lines[index] = lines[index].replace(f"`{name}`", f"`{name}` {separator} `{name}`", 1)
    with pytest.raises(AssertionError, match="duplicate inventory name"):
        read_registry_inventory(family, "\n".join(lines))


@pytest.mark.parametrize("replacement", ["", "stable", "Unknown"])
def test_tag_catalogue_rejects_missing_or_unknown_tier(replacement):
    text = inventory_text("tags").replace("| tag | Stable |", f"| tag | {replacement} |", 1)
    with pytest.raises(AssertionError, match=r"docs/reference/template_tags.md:\d+: invalid tag tier"):
        read_registry_inventory("tags", text)


@pytest.mark.parametrize(("column", "replacement"), [(0, "`other`"), (2, "filter"), (2, "unknown")])
def test_tag_library_and_kind_are_part_of_identity(column, replacement):
    text = inventory_text("tags")
    entries = read_registry_inventory("tags", text)
    number = entries[("crud_views", "cv_data_prefix", "tag")]
    lines = text.splitlines()
    cells = lines[number - 1].split("|")
    cells[column + 1] = f" {replacement} "
    lines[number - 1] = "|".join(cells)
    with pytest.raises(AssertionError, match=re.escape("docs/reference/template_tags.md")):
        assert_inventory_matches("tags", read_registry_inventory("tags", "\n".join(lines)), live_inventory("tags"))


def test_tag_duplicate_with_another_tier_is_still_a_duplicate():
    text = inventory_text("tags").replace("`cv_actions_menu`", "`cv_data_prefix`", 1)
    with pytest.raises(AssertionError, match=r"duplicate inventory name.*cv_data_prefix"):
        read_registry_inventory("tags", text)


def test_core_registry_inventory_excludes_experimental_and_example_defaults():
    text = inventory_text("classes").replace("`experimental-navigation-top:wrapper`", "`invented:experimental`")
    text += "\n## Example overrides\n\n| Key | Default |\n|---|---|\n| `invented:example` | anything |\n"
    assert_inventory_matches("classes", read_registry_inventory("classes", text), live_inventory("classes"))


def test_css_token_names_and_fallback_behavior_have_distinct_tiers():
    text = (ROOT / "docs/reference/theme.md").read_text()
    section = text.split("## CSS tokens\n", 1)[1].split("\n## ", 1)[0]
    flat = " ".join(section.split())
    assert "The six token names and their token → Bootstrap property → literal fallback behavior are **stable**" in flat
    assert "Literal fallback values are **presentation**" in flat
    names = set(re.findall(r"^\| `(--cv-[a-z-]+)`", section, re.MULTILINE))
    assert names == {
        "--cv-secondary-color",
        "--cv-secondary-text-emphasis",
        "--cv-body-bg",
        "--cv-border-color",
        "--cv-border-radius",
        "--cv-tertiary-bg",
    }
    assert "on every theme root" in flat
    assert "theme.md#css-tokens" in POLICY.read_text()


def test_browser_tiers_preserve_existing_behavior_limits():
    text = (ROOT / "docs/reference/javascript.md").read_text()
    assert "## Compatibility tiers\n" in text
    section = text.split("## Compatibility tiers\n", 1)[1].split("\n## ", 1)[0]
    for surface, tier in [
        ("Adapters and factory", "Stable"),
        ("Conditional, formset and object-detail initializers", "Stable"),
        ("Events and modal IDs", "Stable"),
        ("Documented core data attributes", "Stable"),
        ("Legacy conditional/formset hooks and fragment transport", "Provisional"),
        ("Exact diagnostic wording", "Internal"),
        ("Individual asset paths", "Provisional"),
    ]:
        assert f"| {surface} | {tier} |" in section
    for name in ["initConditional", "initFormsets", "initObjectDetailTabs"]:
        assert f"`cv.{name}(root=document)`" in text
    assert "`cv.bootstrapAdapters(ns)`" in text
    assert "## Data attributes\n" in text
    flat = " ".join(text.split())
    for retained in [
        "`hide` and `dispose` are optional",
        "return idempotent unsubscribe",
        "focus trap/inertness is released",
        "DocumentFragment",
        "schedules no retry",
        "detail remains exactly `{prefix, rows}`",
        "does not remove that dependency",
        "Both asset paths, `cv.experimentalNavigation.init` and the five navigation-specific DOM markers "
        "are experimental",
    ]:
        assert retained in flat


def test_handoff_categories_link_projections_without_promoting_producers():
    text = POLICY.read_text()
    assert "### Earlier rendering contracts\n" in text
    section = text.split("### Earlier rendering contracts\n", 1)[1].split("\n### ", 1)[0]
    for link in [
        "formsets.md#template-projection-and-native-controls",
        "formsets.md#exact-json-projections",
        "object_detail_layout_packs.md#template-projection-and-stable-targets",
        "object_detail_badges.md#resolution-and-template-context",
        "theme.md#copied-inner-form-template",
    ]:
        assert link in section
    flat = " ".join(section.split())
    assert "provisional" in flat
    assert "private producer" in flat
    assert "`CardAction.no_label` and `cv_no_label` remain removed" in flat
    assert "Check-ID policy" in flat and "historical evidence" in flat
