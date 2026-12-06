# Phase 07: Theme-surface stability policy - Pattern Map

**Mapped:** 2026-12-05
**Files classified:** 15 existing edit locations, including the conditional catalogue edit
**Analogs found:** 15 / 15; five primary implementation/test analogs

Scope follows CONTEXT D-01–D-08 and VALIDATION. This maps existing patterns, not new tier decisions. Prefer extending `test_base_template_docs.py` for context coverage; a separate context-test module is optional and copies that fixture pattern. Stock templates and their producers below are read-only contract evidence, not proposed runtime edits.

## File Classification

Documentation is classified as config with file-I/O flow because the role vocabulary has no documentation role. Every existing analog/source path below was checked with `git ls-files -- <path>`; no runtime mirrors are used.

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|---|---|---|---|---|
| `src/crud_views/lib/icons.py` | utility | transform | Same file: `_get_renderers`, `get_libraries` | exact |
| `tests/test1/test_icons_registry.py` | test | transform | Same file: isolated registry and renderer cases | exact |
| `tests/test1/test_stability_doc.py` | test | file-I/O | Same file: finite parser, three-way guard, mutation tests | exact |
| `tests/test1/test_base_template_docs.py` | test | request-response | Same file: locmem overrides plus real stock request | exact |
| `tests/test1/test_template_tag_catalogue.py` (only if needed) | test | file-I/O | Same file: approved finite tier snapshot | exact |
| `docs/development/stability.md` | config | file-I/O | Same file: package declarations and category tables | exact |
| `docs/reference/icons.md` | config | file-I/O | Same file: Default table and registration recipes | exact |
| `docs/reference/buttons.md` | config | file-I/O | Same file: class, workflow, leaf and location inventories | exact |
| `docs/reference/theme.md` | config | file-I/O | Same file: registration and ownership sections | exact |
| `docs/reference/assets.md` | config | file-I/O | Existing reference; declaration grammar from stability policy | exact |
| `docs/reference/templates.md` | config | file-I/O | Existing reference and its executable recipe sections | exact |
| `docs/reference/javascript.md` | config | file-I/O | Existing adapter/event/attribute inventories | exact |
| `docs/reference/template_tags.md` (only if needed) | config | file-I/O | Existing library/name/kind/tier table | exact |
| `.planning/REQUIREMENTS.md` | config | file-I/O | Existing STAB-01–06 rows | exact |
| `CHANGELOG.md` | config | file-I/O | Existing unreleased Added entries | exact |

## Pattern Assignments

### `src/crud_views/lib/icons.py` and `tests/test1/test_icons_registry.py`

**Runtime analog:** `src/crud_views/lib/icons.py:3` already imports `Callable`; reuse the existing module, resolver and cache. No new export layer or cache is needed.

Existing error behavior (`icons.py:165–174`):

```python
if renderer == "font":
    return font_renderer
if isinstance(renderer, str):
    try:
        renderer = import_string(renderer)
    except Exception:
        return None
return renderer if callable(renderer) else None
```

Existing core (`icons.py:185–191`):

```python
renderers = {
    prefix: _resolve_renderer(config.get("renderer", "font"))
    for prefix, config in get_libraries().items()
    if isinstance(config, dict)
}
_renderers_cache = renderers
return renderers
```

Add only `get_icon_renderer(prefix: str) -> Callable | None`, returning `_get_renderers().get(prefix)`. Registration/settings invalidation already lives at lines 120–140; package/theme/project precedence at 152–162. A resolved font callable does not validate its class configuration. Preserve `resolve_icon` at 203–218, including one semantic lookup, first-colon splitting, empty values and raw classes.

**Test imports:** `test_icons_registry.py:1–18` uses direct public helper imports, the module alias for monkeypatch seams, and `override_settings`. Its autouse fixture at 25–35 snapshots theme registries, resets caches before the test, restores registries and resets again afterward. Extend that file so new tests inherit isolation.

Copy the dotted-path setup (`test_icons_registry.py:104–108`):

```python
with override_settings(
    CRUD_VIEWS_ICON_LIBRARIES={"xy": {"renderer": "tests.test1.test_icons_registry.xy_renderer"}}
):
    assert render_icon("xy:rocket", css="big") == '<svg data-icon="rocket" class="big"></svg>'
```

For new lookup assertions, compare callable identity rather than rendered HTML. Reuse cases at 82–113 (precedence/settings/registration), 135–154 (failed imports and import caching), and 192–210 (malformed/noncallable entries). Cover direct/dotted/default renderers, unknown prefix, registration/settings refresh and no renderer invocation. Keep parser assertions at 73–79 unchanged.

### `tests/test1/test_stability_doc.py`

**Analog:** extend this module; retain `ast`, `importlib`, `re`, `Path`, `pytest` imports at 8–16 and existing static consumer parsing. Do not execute discovered fences.

**Finite declaration grammar** at 26–29:

```python
IDENTIFIER = r"[A-Za-z_][A-Za-z_0-9]*"
MODULE = rf"{IDENTIFIER}(?:\.{IDENTIFIER})+"
HEADER = re.compile(rf"\*\*[^*\n]+\*\* — `({MODULE})`:")
NAMES = re.compile(rf"`{IDENTIFIER}`(?:\s*,\s*`{IDENTIFIER}`)*\.?")
```

Use the existing declaration parser/import checks at 649–710 as the reference for bounded sections, owners, whole-list validation, duplicate rejection and import failures with original causes. Preserve exact `## Public API` / `## Experimental navigation` boundaries. Add an explicit finite reference-page/section/owner map; combine reference declarations with app declarations for all three existing directions: import resolution, exported-name coverage (102–105), consumer imports (223–274). Retain real source paths and line numbers when combining them.

**Mutation pattern** (`test_stability_doc.py:364–371`):

```python
text = POLICY.read_text().replace("`FilterContextButton`", "`NonexistentPolicyObject`", 1)
line = next(line for _, name, line in parse_import_declarations(text) if name == "NonexistentPolicyObject")
with pytest.raises(
    AssertionError, match=rf"line {line}: cannot import crud_views.lib.view.NonexistentPolicyObject"
) as error:
    import_declarations(text)
assert isinstance(error.value.__cause__, AttributeError)
```

Copy this test-the-checker approach for unlisted/stale registry names, unknown or missing tag tiers, missing template files and malformed/duplicate inventory rows. The parameterized grammar mutations at 889–1029 show how to prove a malformed entry cannot silently disappear.

**Preserved exceptions:** remove `PENDING_PHASE_07` at 31–46, its uses in `assert_consumer_imports_listed`, and its old exemption test. Preserve `TEMPORARY_PATH_EXCEPTIONS` at 48–50 (the one tutorial-owned ListViewFilterFormHelper import until 06.69 removes it) and `RECIPE_SOURCE`/markers/`RECIPE_IMPORT_ALIASES` at 52–58. The fixture exceptions remain marker-range and alias constrained; do not broaden them.

### Canonical registry tables and `test_template_tag_catalogue.py`

**Five finite inventories:** use exact missing/extra set comparisons; validate nonempty sections, complete cells, duplicates and allowed tiers before comparing. Do not intersect parsed names with the registry first.

| Registry source | Existing canonical reference scope | Copy boundary |
|---|---|---|
| `DEFAULT_ICONS` in icons module | `docs/reference/icons.md:111–146`, Default table | First-column names, including several names in a cell; glyph column is presentation |
| Core button defaults | `docs/reference/buttons.md:102–281` | Main default table plus Breadcrumb, ViewSet Navigation and Bulk sections; skip later repeated explanations |
| Workflow defaults | `docs/reference/buttons.md:372–407` | Optional workflow defaults, compared with workflow AppConfig's own defaults |
| `LEAF_KEYS` | `docs/reference/buttons.md:730–757` | The leaf contract table; separate form/bulk projections do not enlarge it |
| `LOCATIONS` | `docs/reference/buttons.md:57–61` | Action variants and Form kinds location cells, not every location mentioned in prose |

Use core/workflow declaration dictionaries, not merged `get_button_classes()` state containing installed experimental/project additions. Public theme recipes continue to use `get_button_classes()`.

**Tier snapshot analog:** `tests/test1/test_template_tag_catalogue.py:66–82`:

```python
rows = CATALOGUE_ROW.findall(text)
assert len(rows) == len(set(rows)), "Duplicate catalogue rows"
assert not (missing := expected - set(rows)), f"Missing catalogue rows: {sorted(missing)}"
assert not (unexpected := set(rows) - expected), f"Unexpected catalogue rows: {sorted(unexpected)}"
```

Preserve its approved stable/provisional/internal snapshot. Add live `register.tags` / `register.filters` agreement for core and formset libraries in the existing stability module. A stricter reader must reject untiered/unknown-tier candidate rows rather than letting a tier-specific regex discard them. Catalogue edits, if necessary, are grammar-only; tiers are settled.

### `docs/reference/templates.md` and `tests/test1/test_base_template_docs.py`

**Test analog:** existing `_template_recipe` at 25–32 asserts one exact section and one nonempty Django fence. `_documented_templates` at 35–47 copies configured template settings, prepends a locmem loader, retains app loaders and patches the layout only within scope:

```python
templates = deepcopy(settings.TEMPLATES)
templates[0]["APP_DIRS"] = False
templates[0]["OPTIONS"]["loaders"] = [
    ("django.template.loaders.locmem.Loader", recipes),
    "django.template.loaders.app_directories.Loader",
]
```

For new context overrides, reuse this loader technique and real entry points. The existing stock request test at 120–131 uses `cv_author`, `client_user_author_view`, `author_douglas_adams`, `reverse` and lxml assertions. Keep published site/layout fences, headings and assertions at 70–104 intact.

Document and test these exact contracts; paths below are under `src/crud_views/templates/`:

| Stable loader name | Actual producer/source | Context and focused assertion |
|---|---|---|
| `crud_views/modal/shell.html` | Stock file:1–5 | Empty context works; assert three modal IDs, not default CSS bytes |
| `crud_views/snippets/form_frame.html` | Stock file:1 | Nested `cv_form_frame` / `cv_form_body` blocks; test inheritance/body output; frame supplies no form/helper/CSRF |
| `crud_views/table/bootstrap5.html` | Stock file:8–30,65–104; normal django-tables2 rendering | Real `table`, optional pagination/footer, request-based sorting/query links; keep upstream object semantics |
| `crud_views/tags/alert.html` | `src/crud_views/templatetags/crud_views.py:505–519` | `alert` mapping and caller context; body-template access and escaped text |
| `crud_views/tags/card.html` | Same tag module:695–705 | `object`, `view`, `request`; render with explicit request so CSRF context processors run |
| `crud_views/tags/list_filter.html` | `src/crud_views/lib/views/mixins.py:322–340`; tag module:611–613 | `cv_filter_pinned`, `cv_filter_expanded`, inherited filter/view; exercise pinned/expanded/collapsed branches |
| `crud_views/tags/list_filter.inner.html` | Same filter producer; stock file:4–18 | `filter.form`, optional helper, view heading; preserve separate native GET form |
| `crud_views/view_card.content.html` | Stock file:3–20; tag module:616–628,695–705 | `object_list`, view/request, pagination; empty and paginated rendering; retain ordering/bulk delegation |
| `crud_views/tags/breadcrumb.html` | Tag module:464–467; stock file:1–15 | `items` with title/optional URL only; empty list, title-only item, final current-page item |

Two producer excerpts show why context promises differ (`crud_views.py:464–467`, `701–705`):

```python
def cv_breadcrumb(context):
    breadcrumb = context.get("cv_breadcrumb")
    return {"items": breadcrumb.resolve_items() if breadcrumb else []}

card_context = {"object": obj, "view": view, "request": request}
# Existing implementation explicitly passes request for context processors.
return mark_safe(t.render(card_context, request=request))
```

The alert producer uses `context.push(alert=alert)`; the filter renderer uses `context.flatten()`. Do not generalize those to breadcrumb inclusion context. Keep an independent expected nine-name set and test stock source paths with `is_file()`; loader success can hide a missing stock file behind an override. Supported context does not expose producer constructors or internal bulk fields (`cv_bulk_form_id`, `cv_bulk_buttons`, `_cv_effective_bulk_actions`).

### Remaining documentation and release files

Apply the current declaration style from `docs/development/stability.md:34–45`, also accepted by the finite parser:

```markdown
**Context button defaults (stable)** — `crud_views.lib.viewset`:
`context_buttons_default`
```

Use equivalent owner-qualified bounded declarations in canonical icons/buttons/theme/assets sections, preserving existing canonical imports and uniqueness. Policy explains categories and links inventories instead of copying names from every reference. `docs/reference/icons.md:116–124` already separates Name from Default; `buttons.md:57–61` separates key grammar from values. Keep those structures.

In `theme.md`, add the reliance-policy link without disturbing registration/form/helper recipes. In `javascript.md`, annotate existing adapters/events/attributes and initializer/transport inventories; do not implement JS changes. For assets, use the existing page for `Asset`, registration, vendor and pipeline declarations. `template_tags.md` retains library/name/kind/tier tables. Requirements update only the agreed STAB wording/07.2 ownership; changelog adds the public lookup under Added and preserves wave additions.

## Shared Patterns

- **Compatibility:** apply approved D-07/D-08 exactly. Stable CSS names/fallback behavior differ from presentation literals; stable initializers/bootstrap factory and bundle key differ from provisional legacy hooks/transport/asset paths and internal warning text. Existing stable events/data attributes and experimental ownership remain intact.
- **Authentication and escaping:** no new guard/middleware is needed. Use authenticated client fixtures for actual requests and retain request/CSRF rendering, Django escaping and permission-filtered producers. Rendering or lookup does not authorize a request.
- **Diagnostics:** copy missing/extra source-aware assertions, not silent filtering. Preserve static AST/fence discovery and existing canonical-import/settings-fixture constraints.
- **Preservation:** run VALIDATION's focused and multicore preservation selections plus strict MkDocs. Protect bulk/link-access/experimental suites and existing migration/base-layout extraction boundaries. No new framework, browser harness, runtime registry or template crawler.
- **External evidence:** downstream follow-up branch scans and #89 disposition remain separate delivery receipts; local patterns/tests cannot establish those outcomes.

## No Analog Found

None. Every proposed edit has an existing owner and pattern. Optional new context-test file should copy the existing base-template documentation fixture; it must not become a second stability guard.

## Metadata

**Analog search scope:** existing tests, core icon/tag/filter/card producers, nine stock templates, canonical reference pages, three earlier PUBLIC-SURFACE handoffs.
**Primary analogs extracted:** five (stability guard, icons module, isolated icon tests, base-template docs tests, tag catalogue tests).
**Pattern extraction date:** 2026-12-05. Branch remains `gsd/phase-07`; this output changes no product source or release state.
