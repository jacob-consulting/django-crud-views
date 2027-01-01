"""Docs-only navigation coverage; run with ``python -m unittest tests.docs_navigation``."""

import json
import re
import unicodedata
import unittest
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit
from xml.etree.ElementTree import TreeBuilder

from markdown import Markdown
from mkdocs.commands.build import build
from mkdocs.config import load_config
from mkdocs.structure.files import get_files
from mkdocs.structure.nav import get_navigation

ROOT = Path(__file__).resolve().parents[1]


class _ThemeReferencePage(HTMLParser):
    """Inspect the published reference, keeping the introductory gallery separate."""

    def __init__(self, source):
        super().__init__()
        self.headings = []
        self.links = []
        self.images = []
        self.paragraphs = []
        self.in_gallery = False
        self.href = None
        self.paragraph = None
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.headings.append(attrs.get("id"))
            if tag == "h2":
                self.in_gallery = attrs.get("id") == "acme-roasters-showcase"
        if tag == "a":
            self.href = attrs.get("href")
            self.links.append(self.href)
        if self.in_gallery and tag == "img":
            self.images.append((attrs, self.href))
        if self.in_gallery and tag == "p":
            self.paragraph = []

    def handle_endtag(self, tag):
        if tag == "a":
            self.href = None
        if tag == "p" and self.paragraph is not None:
            self.paragraphs.append(" ".join("".join(self.paragraph).split()))
            self.paragraph = None

    def handle_data(self, data):
        if self.paragraph is not None:
            self.paragraph.append(data)


class _BuiltDocsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = TemporaryDirectory()
        cls.addClassCleanup(cls.output.cleanup)
        cls.site = Path(cls.output.name)
        config = load_config(config_file=str(ROOT / "mkdocs.yml"), site_dir=str(cls.site), strict=True)
        build(config)

    def local_file(self, page, url):
        self.assertTrue(url and url.strip(), url)
        parsed = urlsplit(url)
        self.assertFalse(parsed.scheme or parsed.netloc or parsed.query, url)
        self.assertTrue(parsed.path and not parsed.path.startswith("/"), url)
        path = (page.parent / unquote(parsed.path)).resolve()
        self.assertTrue(path.is_relative_to(self.site), url)
        if path.is_dir():
            path /= "index.html"
        self.assertTrue(path.is_file(), url)
        return path


class ThemeGalleryDocsTests(_BuiltDocsTests):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.theme_path = cls.site / "reference/theme/index.html"
        cls.templates_path = cls.site / "reference/templates/index.html"
        cls.theme = _ThemeReferencePage(cls.theme_path.read_text(encoding="utf-8"))
        cls.templates = _ThemeReferencePage(cls.templates_path.read_text(encoding="utf-8"))

    def test_built_gallery(self):
        gallery = self.theme
        self.assertEqual(len(gallery.images), 4)
        expected = (
            ("coreui-order-detail.png", "CoreUI — Order detail"),
            ("coreui-orders-overview.png", "CoreUI — Orders overview"),
            ("tabler-order-detail.png", "Tabler — Order detail"),
            ("tabler-orders-overview.png", "Tabler — Orders overview"),
        )
        for (image, href), (filename, caption) in zip(gallery.images, expected, strict=True):
            with self.subTest(filename=filename):
                canonical = ROOT / "docs/assets/theming" / filename
                self.assertEqual(image["src"], href)
                for url in (image["src"], href):
                    published = self.local_file(self.theme_path, url)
                    self.assertEqual(published, self.site / "assets/theming" / filename)
                    self.assertEqual(published.read_bytes(), canonical.read_bytes())
                self.assertIn(caption, gallery.paragraphs)
                for meaning in (caption.split(" — ")[0], "Acme Roasters", caption.split(" — ")[1].lower()):
                    self.assertIn(meaning, image["alt"])
        captions = [text for text in gallery.paragraphs if " — " in text]
        self.assertEqual(captions, [caption for _, caption in expected])
        for text in (
            "Acme Roasters is a fictional specialty coffee company that sources green coffee, roasts it in batches, "
            "and sells coffee through orders and subscriptions. Its back-office application brings together customers, "
            "products, quality tasting, roasting, and shipping.",
            "Explore this business application in two themes—and inspect the source to see how it works.",
            "Explore Acme Roasters with a CoreUI interface, themed forms, navigation, buttons, and icons.",
            "Explore Acme Roasters with a Tabler interface, themed forms, navigation, buttons, and icons.",
        ):
            self.assertIn(text, gallery.paragraphs)
        for url in (
            "https://django-crud-views-coreui-demo.onrender.com/",
            "https://github.com/jacob-consulting/django-crud-views-coreui",
            "https://django-crud-views-tabler-demo.onrender.com/",
            "https://github.com/jacob-consulting/django-crud-views-tabler",
            "https://django-crud-views-demo.onrender.com/theming/",
        ):
            self.assertIn(url, gallery.links)
        copy = " ".join(gallery.paragraphs)
        for meaning in (
            "workflows",
            "permissions",
            "nested records",
            "editable forms",
            "Show code",
            "alex",
            "demo",
            "Render",
            "resets",
            "templates",
            "buttons",
            "icons",
            "browser integration",
        ):
            self.assertIn(meaning, copy)
        self.assertLess(gallery.headings.index("acme-roasters-showcase"), gallery.headings.index("public-theme-api"))
        for path in (self.theme_path, self.templates_path):
            self.assertNotIn("once it is live", path.read_text(encoding="utf-8"))

    def test_reference_anchors(self):
        # Independent publishing-renderer inventory taken before the showcase edit (f4f60d61).
        theme_ids = [
            "custom-themes-bring-your-own-theme",
            "public-theme-api",
            "how-resolution-works",
            "what-a-theme-app-must-provide",
            "css-tokens",
            "javascript",
            "data-attribute-prefix",
            "javascript-namespace-and-tooltip-placements",
            "experimental-navigation-overrides",
            "templates-and-render-context",
            "finite-class-slots",
            "stock-renderer-and-browser-boundaries",
            "installed_apps-ordering-the-one-rule-that-matters",
            "icons",
            "buttons",
            "themeable-column-helpers",
            "column-theme-registration",
            "column-project-overrides",
            "column-ownership-boundaries",
            "theme-label-defaults",
            "register-theme-defaults",
            "heading-presentation",
            "native-heading-class-table",
            "worked-example-restyle-the-buttons",
            "custom-form-button-templates",
            "cancel-links-in-custom-form-button-templates",
            "framing-the-form-pages",
            "workflow-transition-widget",
            "optional-workflow-classes",
            "page-owned-form-helpers",
            "computed-helper-recipe",
            "page-owned-form-recipe",
            "copied-inner-form-template",
            "copied-workflow-action-template",
            "wrapper-diagnostics",
            "standalone-library-form-recipe",
            "action-group-classes",
            "custom-action-group-opt-in",
            "alerts",
            "custom-alert-frame",
            "templates-that-follow-bootstraps-dom",
            "disabled-actions-in-overridden-templates",
            "authorized-data-in-overridden-templates",
            "viewset-navigation-templates",
            "navbar-class-registration",
            "breadcrumb-class-registration",
            "structured-manage-contracts",
            "manage-blocks",
            "prepared-manage-context",
            "manage-identity-fields",
            "manage-presentation-fields",
            "access-trace-mapping",
            "access-trace-rows",
            "request-free-manage-builders",
            "configuration-export-customization",
            "requirement-descriptions",
            "shared-access-trace-partial",
            "legacy-manage-context-and-includes",
            "manage-class-registration",
        ]
        templates_ids = [
            "base-template",
            "what-to-put-in-it",
            "site-base-template",
            "crud-layout-template",
            "heading-levels",
            "page-title-recipe",
            "modal-title-recipe",
            "migrating-copied-heading-templates",
            "resolution-order",
            "per-viewset",
            "per-view",
            "shared-base-via-a-mixin",
            "stable-theme-template-contexts",
            "modal-shell",
            "form-frame",
            "alert",
            "table",
            "card",
            "filter-panel",
            "filter-form",
            "card-list",
            "breadcrumb",
            "viewset-navigation-context",
            "snippet-variables",
            "validation",
        ]
        self.assertEqual([heading for heading in self.theme.headings if heading in theme_ids], theme_ids)
        self.assertEqual(self.templates.headings, templates_ids)
        links = [url for url in self.templates.links if urlsplit(url).fragment == "acme-roasters-showcase"]
        self.assertEqual(len(links), 1)
        self.assertEqual(self.local_file(self.templates_path, links[0]), self.theme_path)
        self.assertIn(urlsplit(links[0]).fragment, self.theme.headings)

    def test_bad_gallery_targets_are_rejected(self):
        for url in ("../../assets/theming/missing.png", "https://example.com/image.png", "../../../outside.png"):
            with self.subTest(url=url), self.assertRaises(AssertionError):
                self.local_file(self.theme_path, url)


class _AnatomyPage(HTMLParser):
    """Keep the rendered article or sidebar separate from the rest of the theme."""

    def __init__(self, source, *, region=("itemprop", "articleBody")):
        super().__init__()
        self.region = region
        self.depth = 0
        self.tree = TreeBuilder()
        self.styles = []
        self.scripts = []
        self.feed(source)
        self.close()
        self.root = self.tree.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "link" and attrs.get("rel") == "stylesheet":
            self.styles.append(attrs["href"])
        if tag == "script" and "src" in attrs:
            self.scripts.append(attrs["src"])
        key, value = self.region
        if self.depth or attrs.get(key) == value:
            self.depth += 1
            self.tree.start(tag, attrs)

    def handle_data(self, data):
        if self.depth:
            self.tree.data(data)

    def handle_endtag(self, tag):
        if self.depth:
            self.tree.end(tag)
            self.depth -= 1


class AnatomyDocsTests(_BuiltDocsTests):
    # Each crop has its own subject and pins. Each component has a single reference destination.
    figures = {
        "Page anatomy": (
            "Acme Coffee · Orders",
            [("orders", "Acme Coffee", "12345678")],
            {
                "Breadcrumb": "breadcrumb",
                "Customer identity": "navbar",
                "Section links": "navbar",
                "Heading": "templates#crud-layout-template",
                "Context buttons": "context_buttons",
                "Page paragraph": "templates#snippet-variables",
                "Main content": "templates#crud-layout-template",
                "Row actions": "list_view#customizing-list-actions",
            },
        ),
        "List view": (
            "Documents",
            [("documents", "Document 01", "12345"), ("authors", "Authors", "6")],
            {
                "Bulk toolbar": "bulk_actions#selection-on-tables-and-cards",
                "Table": "list_view#table-with-django-tables2",
                "Row selection": "bulk_actions#selection-on-tables-and-cards",
                "Row action": "list_view#customizing-list-actions",
                "Pagination": "list_view#pagination",
                "Filter panel": "list_view#filtering-with-django-filter",
            },
        ),
        "Card list": (
            "Chores",
            [("chores", "Take out the trash", "1234")],
            {
                "Grid": "card-list-view#card-container-class",
                "Body and title": "card-list-view",
                "Inline action": "card-list-view",
                "Overflow menu": "action_menus#configuration",
            },
        ),
        "Object detail": (
            "Trail Runner Backpack",
            [("product", "Trail Runner Backpack", "12345")],
            {
                "Property group": "object_detail_configuration#groups",
                "Label": "object_detail_configuration#the-x-helper",
                "Value": "object_detail_field_types",
                "Badge": "object_detail_badges",
                "Related link": "object_detail_links",
            },
        ),
        "Form view": (
            "Create product",
            [("form", "invalid SKU", "123"), ("footer", "Save and Cancel", "45")],
            {
                "Field group": "create_view#form-classes",
                "Field": "create_view#form-classes",
                "Validation message": "create_view#form-processing-hooks",
                "Save": "buttons#forms",
                "Cancel": "buttons#cancel-links",
            },
        ),
    }

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.guide = cls.site / "reference/anatomy/index.html"
        cls.page = _AnatomyPage(cls.guide.read_text(encoding="utf-8"))
        cls.article = cls.page.root

    def test_assets(self):
        def asset(urls, name):
            matches = [url for url in urls if urlsplit(url).path.endswith(name)]
            self.assertEqual(len(matches), 1, name)
            published = self.local_file(self.guide, matches[0])
            self.assertEqual(published, self.site / name)
            self.assertEqual(published.read_bytes(), (ROOT / "docs" / name).read_bytes())
            return urls.index(matches[0])

        asset(self.page.styles, "css/anatomy.css")
        prompts = asset(self.page.scripts, "js/ai-prompts.js")
        self.assertGreater(asset(self.page.scripts, "js/anatomy.js"), prompts)

    def test_entrances(self):
        home = self.site / "index.html"
        sidebar = _AnatomyPage(home.read_text(encoding="utf-8"), region=("aria-label", "Navigation menu")).root
        links = [a.get("href") for a in sidebar.iter("a")]
        self.assertEqual(links.count("reference/anatomy/"), 1)
        destination = links[links.index("reference/") + 1]
        self.assertEqual(destination, "reference/anatomy/")
        self.assertEqual(self.local_file(home, destination), self.guide)

        for source, preceding, heading in (
            ("reference", "Reference", "core-views"),
            ("getting_started", "Try it live", "follow-the-tutorial"),
            ("getting_started/tutorial-1-setup", "flash messages", "the-model"),
        ):
            with self.subTest(article=source):
                page = self.site / source / "index.html"
                article = _AnatomyPage(page.read_text(encoding="utf-8")).root
                links = [a for a in article.iter("a") if urlsplit(a.get("href", "")).path.endswith("anatomy/")]
                self.assertEqual(len(links), 1)
                self.assertEqual(links[0].text, "Anatomy of a CRUD page")
                self.assertFalse(urlsplit(links[0].get("href")).fragment)
                self.assertEqual(self.local_file(page, links[0].get("href")), self.guide)
                position = list(article).index(article.find(f"h2[@id='{heading}']"))
                self.assertIn(links[0], article[position - 1].findall("a"))
                context = "".join(article[position - 2].itertext())
                self.assertIn(preceding, context)
                if heading == "the-model":
                    self.assertLess(list(article).index(article.find("h2[@id='settings']")), position - 2)
                    self.assertIn("project/crud_views.html", context)
                    self.assertIn("cv_content", context)
                if heading == "follow-the-tutorial":
                    self.assertEqual(article[position + 1].tag, "ol")
                    self.assertEqual(article[position + 2].tag, "h2")
                    parts = [self.local_file(page, a.get("href")) for a in article[position + 1].iter("a")]
                    expected = [
                        "tutorial-1-setup",
                        "tutorial-2-list",
                        "tutorial-3-forms",
                        "tutorial-4-detail",
                        "tutorial-5-filters-permissions",
                        "tutorial-6-books",
                    ]
                    self.assertEqual(parts, [page.parent / part / "index.html" for part in expected])

        self.assertEqual(
            self.local_file(self.guide, self.article.find(".//img").get("src")), self.site / "assets/anatomy/orders.png"
        )
        orders = " ".join("".join(self.article.find("div").itertext()).split())
        for text in (
            "Library tutorial",
            "first Author list",
            "sibling views",
            "users with access",
            "{% cv_navbar %}",
            "no ViewSet navbar configured",
        ):
            self.assertIn(text, orders)

    def assert_crops(self, section, crops):
        shots = [el for el in section.iter("span") if "shot" in el.get("class", "").split()]
        self.assertEqual(len(section.findall(".//img")), len(crops))
        self.assertEqual(len(shots), len(crops))
        numbers = []
        for shot, (name, subject, pins) in zip(shots, crops, strict=True):
            self.assertEqual(len(shot.findall("a")), 1, name)
            link = shot.find("a")
            image = link.find("img")
            self.assertIsNotNone(image, name)
            self.assertIn(subject, image.get("alt", ""))
            self.assertIsNone(link.find(".//span[@class='pin']"))
            expected = Path(f"assets/anatomy/{name}.png")
            self.assertEqual(image.get("src"), link.get("href"))
            for url in (image.get("src"), link.get("href")):
                published = self.local_file(self.guide, url)
                self.assertEqual(published, self.site / expected)
                self.assertEqual(published.read_bytes(), (ROOT / "docs" / expected).read_bytes())
            actual = [el.text for el in shot.findall("span[@class='pin']")]
            self.assertEqual(actual, list(pins), name)
            numbers.extend(actual)
        self.assertEqual([el.text for el in section.findall(".//span[@class='pin']")], numbers)
        return numbers

    def assert_table(self, section, components, numbers):
        (table,) = section.findall("table")
        self.assertEqual(
            [cell.text for cell in table.findall("thead/tr/th")],
            ["#", "Component", "Purpose", "Container", "Configuration", "Styling"],
        )
        rows = table.findall("tbody/tr")
        self.assertEqual(len(rows), len(components))
        self.assertEqual([unicodedata.normalize("NFKC", row[0].text) for row in rows], numbers)
        for row, (name, target) in zip(rows, components.items(), strict=True):
            self.assertEqual(len(row.findall("td")), 6, name)
            self.assertTrue(all("".join(cell.itertext()).strip() for cell in row), name)
            self.assertEqual(len(row[1].findall("a")), 1, name)
            link = row[1].find("a")
            self.assertEqual(link.text, name)
            page, _, fragment = target.partition("#")
            url = link.get("href")
            published = self.local_file(self.guide, url)
            self.assertEqual(published, self.site / f"reference/{page}/index.html")
            self.assertEqual(urlsplit(url).fragment, fragment)
            if fragment:
                self.assertIn(f'id="{fragment}"', published.read_text(encoding="utf-8"))

    def test_figures(self):
        body = list(self.article)
        headings = self.article.findall("h2")
        self.assertEqual([heading.text for heading in headings], list(self.figures))
        sections = [el for el in body if "crud-anatomy" in el.get("class", "").split()]
        self.assertEqual(len(sections), len(headings))
        for heading, section in zip(headings, sections, strict=True):
            with self.subTest(section=heading.text):
                caption, crops, components = self.figures[heading.text]
                self.assertIs(body[body.index(heading) + 1], section)
                self.assertEqual(section.findtext("p[@class='admonition-title']"), caption)
                numbers = self.assert_crops(section, crops)
                self.assert_table(section, components, numbers)

        orders = sections[0].findall("table/tbody/tr")
        code = [[el.text for el in row.iter("code")] for row in orders]
        self.assertIn("Create", "".join(orders[4][2].itertext()))
        for text in ("{% cv_context_actions object %}", "cv_context_actions", "context:container"):
            self.assertIn(text, code[4])
        for text in (
            'cv_paragraph_template_code = "Orders for {{ parent_object }}"',
            "cv_paragraph_template",
            "{% cv_paragraph %}",
        ):
            self.assertIn(text, code[5])
        purpose = "".join(orders[5][2].itertext())
        self.assertIn("List of all Orders", purpose)
        self.assertIn("“Orders”", purpose)
        self.assertIn("Orders for Acme Coffee", "".join(orders[5][4].itertext()))
        self.assertIn("Update", "".join(orders[7][2].itertext()))
        for text in ("{% cv_list_action_group record as group %}", "cv_list_actions", "list:container"):
            self.assertIn(text, code[7])
        for section, label in (
            (sections[1], "Filters on the Authors list"),
            (sections[4], "Form footer · Intermediate fields omitted"),
        ):
            paragraphs = section.findall("p")
            first, second = [i for i, p in enumerate(paragraphs) if p.find(".//img") is not None]
            self.assertEqual(second, first + 2)
            self.assertIn(label, "".join(paragraphs[first + 1].itertext()))

        product = sections[3].findall("table/tbody/tr")
        form = sections[4].findall("table/tbody/tr")
        self.assertIn("is_active", "".join(product[3].itertext()))
        self.assertIn('x("supplier", link="supplier-detail")', "".join(product[4].itertext()))
        self.assertIn('Column4("sku")', "".join(form[1].itertext()))
        self.assertIn("form:column-4", "".join(form[1][5].itertext()))
        self.assertIn("trail-runner", "".join(form[2].itertext()))
        self.assertIn("form:submit", "".join(form[3].itertext()))
        self.assertIn("form:cancel-tag", "".join(form[4].itertext()))

    def test_search(self):
        index = json.loads((self.site / "search/search_index.json").read_text(encoding="utf-8"))
        entries = {entry["location"]: entry["text"] for entry in index["docs"]}
        for heading, (_, _, components) in self.figures.items():
            location = "reference/anatomy/#" + heading.lower().replace(" ", "-")
            text = " ".join(unicodedata.normalize("NFKC", entries[location]).split())
            for number, name in enumerate(components, 1):
                self.assertIn(f"{number} {name}", text, location)


def _migration_inventory(source, config):
    """Use the publishing renderer for heading levels and unique IDs."""
    parser = Markdown(extensions=config.markdown_extensions, extension_configs=config.mdx_configs)
    rendered = parser.convert(source)

    def flatten(tokens):
        for token in tokens:
            yield token
            yield from flatten(token["children"])

    return rendered, list(flatten(parser.toc_tokens))


class _LeadingTocLinks(HTMLParser):
    """Collect only local list links before the first rendered H2."""

    def __init__(self):
        super().__init__()
        self.fragments = set()
        self.list_item_depth = 0
        self.before_h2 = True

    def handle_starttag(self, tag, attrs):
        if tag == "h2":
            self.before_h2 = False
        if not self.before_h2:
            return
        if tag == "li":
            self.list_item_depth += 1
        if tag == "a" and self.list_item_depth:
            href = dict(attrs).get("href", "")
            if href.startswith("#") and len(href) > 1:
                self.fragments.add(href[1:])

    def handle_endtag(self, tag):
        if self.before_h2 and tag == "li":
            self.list_item_depth -= 1


def _migration_navigation_problems(guide, changelog, config):
    rendered, headings = _migration_inventory(guide, config)
    ids = {heading["id"] for heading in headings}
    h2_ids = {heading["id"] for heading in headings if heading["level"] == 2}
    changelog_ids = set(re.findall(r"docs/migrating-1\.0\.md#([^\s)\]<>\"']+)", changelog))
    toc = _LeadingTocLinks()
    toc.feed(rendered)
    problems = []
    for label, inventory in (
        ("heading", ids),
        ("H2", h2_ids),
        ("changelog link", changelog_ids),
        ("leading TOC", toc.fragments),
    ):
        if not inventory:
            problems.append(f"Empty {label} inventory")
    for fragment in sorted(changelog_ids - ids):
        problems.append(f"Unresolved changelog fragment: #{fragment}")
    for fragment in sorted(h2_ids - toc.fragments):
        problems.append(f"Missing leading TOC entry: #{fragment}")
    for fragment in sorted(toc.fragments - ids):
        problems.append(f"Unresolved leading TOC fragment: #{fragment}")
    return problems


class MigrationNavigationTests(unittest.TestCase):
    def setUp(self):
        self.config = load_config(config_file=str(ROOT / "mkdocs.yml"))

    def test_repository_migration_links_and_toc(self):
        problems = _migration_navigation_problems(
            (ROOT / "docs/migrating-1.0.md").read_text(encoding="utf-8"),
            (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"),
            self.config,
        )
        self.assertEqual(problems, [])

    def test_missing_changelog_fragment_is_reported(self):
        guide = "- [One](#one)\n\n## One\n"
        problems = _migration_navigation_problems(guide, "[Missing](docs/migrating-1.0.md#missing)", self.config)
        self.assertEqual(problems, ["Unresolved changelog fragment: #missing"])

    def test_missing_toc_entry_is_reported_despite_body_link(self):
        guide = (
            "[Two in an intro paragraph](#two)\n\n- [One](#one)\n\n"
            "```markdown\n- [Two in a fence](#two)\n```\n\n"
            "## One\n\n- [Two in the body](#two)\n\n## Two\n"
        )
        problems = _migration_navigation_problems(guide, "[One](docs/migrating-1.0.md#one)", self.config)
        self.assertEqual(problems, ["Missing leading TOC entry: #two"])

    def test_empty_inventories_are_rejected(self):
        guide = "- [One](#one)\n\n## One\n"
        changelog = "[One](docs/migrating-1.0.md#one)"
        self.assertEqual(_migration_navigation_problems(guide, changelog, self.config), [])
        for source, links, expected in (
            ("", changelog, "Empty heading inventory"),
            ("# One\n", changelog, "Empty H2 inventory"),
            (guide, "", "Empty changelog link inventory"),
            ("## One\n", changelog, "Empty leading TOC inventory"),
        ):
            with self.subTest(expected=expected):
                self.assertIn(expected, _migration_navigation_problems(source, links, self.config))

    def test_renderer_owns_duplicate_and_fenced_heading_ids(self):
        guide = (
            "- [First](#same)\n- [Second](#same_1)\n\n## Same\n\n### Child\n\n```markdown\n## Fake\n```\n\n## Same\n"
        )
        rendered, headings = _migration_inventory(guide, self.config)
        self.assertEqual([(h["level"], h["id"]) for h in headings], [(2, "same"), (3, "child"), (2, "same_1")])
        self.assertIn('<h2 id="same_1">', rendered)
        changelog = "[Second](docs/migrating-1.0.md#same_1) [Child](docs/migrating-1.0.md#child)"
        self.assertEqual(_migration_navigation_problems(guide, changelog, self.config), [])
        problems = _migration_navigation_problems(guide, changelog + " [Fake](docs/migrating-1.0.md#fake)", self.config)
        self.assertEqual(problems, ["Unresolved changelog fragment: #fake"])

    def test_entry_and_area_order(self):
        guide = (ROOT / "docs/migrating-1.0.md").read_text(encoding="utf-8")
        rendered, headings = _migration_inventory(guide, self.config)
        h2s = [h["name"] for h in headings if h["level"] == 2]
        self.assertEqual(h2s[:3], ["Who this is for", "Step zero: run the checks", "Silent breaks"])
        self.assertEqual(h2s[-1], "Experimental navigation adoption")
        areas = {
            "Base template and settings": ["An app on the stock bootstrap5 theme", "Developer-only manage diagnostics"],
            "Views and Python code": [
                "Link access hooks",
                "Child-link parent permissions",
                "Resource manage registration",
                "Numbered column custom renderers",
                "Workflow validation and database alignment",
                "Dynamic Cancel navigation",
                "Conditional groups and formset lifecycle",
                "Request authorization and Guardian configuration",
                "Ordered-view permission class rename",
            ],
            "Templates and markup": [
                "Ordinary formset row cards",
                "Structured manage cards",
                "Explicit header-icon suppression",
                "Object-detail values and help",
                "Action tooltips",
                "Presentation contracts",
                "Form ownership and theme adoption",
                "Form buttons",
            ],
            "JavaScript": ["Modal adapter completed-hide lifecycle"],
            "Downstream themes": ["A downstream theme"],
            "Experimental": ["Experimental navigation adoption"],
        }
        expected = [heading for group in areas.values() for heading in group]
        self.assertEqual([heading for heading in h2s if heading in expected], expected)
        prefix = rendered.split("<h2", 1)[0]
        labels = re.findall(r"<p><strong>([^<]+)</strong></p>", prefix)
        self.assertEqual(labels, list(areas))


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
    def test_all_markdown_pages_are_reachable(self):
        with TemporaryDirectory() as site_dir:
            config = load_config(config_file=str(ROOT / "mkdocs.yml"), site_dir=site_dir)
            docs_dir = Path(config.docs_dir)
            expected = {page.relative_to(docs_dir).as_posix() for page in docs_dir.rglob("*.md")}
            reachable = _reachable_sources(ROOT / "mkdocs.yml", site_dir)
        missing = expected - reachable
        self.assertFalse(missing, f"Markdown pages missing from root navigation: {sorted(missing)}")

    def assert_fixture_navigation(self, sources, *, reachable, missing):
        """Build a small, isolated docs tree and check its actual plugin navigation."""
        with TemporaryDirectory() as directory:
            root = Path(directory)
            config_path = root / "mkdocs.yml"
            config_path.write_text("site_name: Navigation fixture\nplugins:\n  - awesome-pages\n", encoding="utf-8")
            docs_dir = root / "docs"
            for name, content in sources.items():
                path = docs_dir / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
            expected = {page.relative_to(docs_dir).as_posix() for page in docs_dir.rglob("*.md")}
            actual = _reachable_sources(config_path, root / "site")
        self.assertEqual(actual, reachable)
        self.assertEqual(expected - actual, missing)

    def test_titled_nested_group_includes_explicit_page(self):
        self.assert_fixture_navigation(
            {
                ".pages": "nav:\n  - Home: index.md\n  - child\n",
                "index.md": "# Home\n",
                "child/.pages": "nav:\n  - Topics:\n      - First topic: first.md\n",
                "child/first.md": "# First\n",
            },
            reachable={"index.md", "child/first.md"},
            missing=set(),
        )

    def test_unlisted_sibling_is_missing_without_ellipsis(self):
        self.assert_fixture_navigation(
            {
                ".pages": "nav:\n  - index.md\n  - child\n",
                "index.md": "# Home\n",
                "child/.pages": "nav:\n  - first.md\n",
                "child/first.md": "# First\n",
                "child/rest.md": "# Rest\n",
            },
            reachable={"index.md", "child/first.md"},
            missing={"child/rest.md"},
        )

    def test_bare_ellipsis_includes_remaining_siblings(self):
        self.assert_fixture_navigation(
            {
                ".pages": "nav:\n  - index.md\n  - child\n",
                "index.md": "# Home\n",
                "child/.pages": "nav:\n  - first.md\n  - ...\n",
                "child/first.md": "# First\n",
                "child/rest.md": "# Rest\n",
            },
            reachable={"index.md", "child/first.md", "child/rest.md"},
            missing=set(),
        )

    def test_omitted_ancestor_hides_explicit_child_page(self):
        self.assert_fixture_navigation(
            {
                ".pages": "nav:\n  - index.md\n",
                "index.md": "# Home\n",
                "child/.pages": "nav:\n  - first.md\n",
                "child/first.md": "# First\n",
            },
            reachable={"index.md"},
            missing={"child/first.md"},
        )
