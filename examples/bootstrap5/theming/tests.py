from pathlib import Path
from struct import unpack
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.staticfiles import finders
from django.core.files.storage import storages
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import translation
from lxml import html
from project.features import DocRef


class ThemePageTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username="theming-user", password="pw")

    def setUp(self):
        self.client.force_login(self.user)

    def get(self):
        resp = self.client.get(reverse("theming-index"))
        self.assertEqual(resp.status_code, 200)
        return resp

    def test_public_coreui_capture(self):
        self.client.logout()
        response = self.get()
        page = html.fromstring(response.content)
        self.assertEqual(page.xpath("normalize-space(//h1)"), "See what you can build with django-crud-views")
        paragraphs = [" ".join(node.text_content().split()) for node in page.xpath("//main/p")]
        self.assertEqual(
            paragraphs[:2],
            [
                "Acme Roasters is a fictional specialty coffee company that sources green coffee, "
                "roasts it in batches, and sells coffee through orders and subscriptions. "
                "Its back-office application brings together "
                "customers, products, quality tasting, roasting, and shipping.",
                "Explore this business application in two themes—and inspect the source to see how it works.",
            ],
        )
        gallery = page.get_element_by_id("theme-showcase")
        image = gallery.xpath('.//section[@id="theme-coreui"]//figure/a/img')[0]
        self.assertEqual(image.get("src"), "/static/theming/coreui-order-detail.png")
        self.assertEqual(image.getparent().get("href"), image.get("src"))
        self.assertTrue(image.get("alt", "").strip())
        canonical = settings.BASE_DIR.parent.parent / "docs/assets/theming/coreui-order-detail.png"
        discovered = finders.find("theming/coreui-order-detail.png")
        self.assertIsNotNone(discovered)
        self.assertEqual(Path(discovered).resolve(), canonical.resolve())
        self.assertTrue(canonical.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertIsNone(finders.find("theming/CAPTURES.md"))
        self.assertIsNone(finders.find("theming/views.py"))
        self.assertEqual(page.xpath('normalize-space(//nav[@aria-label="breadcrumb"]//li[last()])'), "Theming")
        for panel_id in ("example-about", "snippet-panels"):
            panel = page.get_element_by_id(panel_id)
            self.assertIn(gallery, panel.xpath("preceding::*"))

    def test_links_to_the_reference_pages(self):
        resp = self.get()
        for page in ("reference/theme.md", "reference/templates.md", "reference/buttons.md", "reference/icons.md"):
            self.assertContains(resp, DocRef(page=page, label="x").url, msg_prefix=page)

    def test_theme_gallery(self):
        self.client.logout()
        page = html.fromstring(self.get().content)
        gallery = page.get_element_by_id("theme-showcase")
        sections = gallery.xpath("./section")
        self.assertEqual([section.get("id") for section in sections], ["theme-coreui", "theme-tabler"])
        self.assertEqual(len(gallery.xpath(".//img")), 4)
        self.assertIn(page.xpath("//h1")[0], gallery.xpath("preceding::*"))
        for paragraph in page.xpath("//main/p")[:2]:
            self.assertIn(paragraph, gallery.xpath("preceding::*"))

        expected = (
            (
                "CoreUI",
                "Explore Acme Roasters with a CoreUI interface, themed forms, navigation, buttons, and icons.",
                "https://django-crud-views-coreui-demo.onrender.com/",
                "https://github.com/jacob-consulting/django-crud-views-coreui",
                ("coreui-order-detail.png", "coreui-orders-overview.png"),
            ),
            (
                "Tabler",
                "Explore Acme Roasters with a Tabler interface, themed forms, navigation, buttons, and icons.",
                "https://django-crud-views-tabler-demo.onrender.com/",
                "https://github.com/jacob-consulting/django-crud-views-tabler",
                ("tabler-order-detail.png", "tabler-orders-overview.png"),
            ),
        )
        for section, (theme, introduction, demo, source, filenames) in zip(sections, expected, strict=True):
            with self.subTest(theme=theme):
                heading = section.xpath(".//h2")[0]
                self.assertEqual(heading.text_content(), theme)
                intro = section.xpath(".//p")[0]
                self.assertEqual(" ".join(intro.text_content().split()), introduction)
                self.assertIn(heading, intro.xpath("preceding::*"))
                figures = section.xpath(".//figure")
                self.assertEqual(len(figures), 2)
                for figure, filename, screen in zip(
                    figures, filenames, ("Order detail", "Orders overview"), strict=True
                ):
                    self.assertIn(intro, figure.xpath("preceding::*"))
                    self.assertEqual(figure.xpath("normalize-space(./figcaption)"), f"{theme} — {screen}")
                    images = figure.xpath("./a/img")
                    self.assertEqual(len(images), 1)
                    image = images[0]
                    self.assertEqual(image.get("src"), f"/static/theming/{filename}")
                    self.assertEqual(image.getparent().get("href"), image.get("src"))
                    self.assertNotEqual(image.getparent().get("tabindex"), "-1")
                    alt = image.get("alt", "")
                    for meaning in (theme, "Acme Roasters", screen.lower()):
                        self.assertIn(meaning, alt)
                    if screen == "Order detail":
                        for meaning in ("Bücherstube & Kaffee", "line items", "Confirmed", "actions"):
                            self.assertIn(meaning, alt)
                    else:
                        for meaning in ("table", "filter", "management"):
                            self.assertIn(meaning, alt)
                links = {link.get("href"): " ".join(link.text_content().split()) for link in section.xpath(".//a")}
                self.assertEqual(links[demo], f"Try the {theme} demo")
                self.assertEqual(links[source], "Explore on GitHub")
                self.assertEqual(len(links), 4)
        for panel_id in ("example-about", "snippet-panels"):
            self.assertIn(gallery, page.get_element_by_id(panel_id).xpath("preceding::*"))

    def test_feature_chrome(self):
        resp = self.get()
        self.assertContains(resp, 'id="example-about"')
        self.assertContains(resp, 'id="snippet-panels"')
        self.assertContains(resp, 'aria-label="breadcrumb"')

    @override_settings(DEMO_MODE=True)
    def test_learning_and_demo_guidance(self):
        self.client.logout()
        page = html.fromstring(self.get().content)
        self.assertEqual(
            page.xpath("//main/section/h2/text()"),
            ["Look beyond the theme", "Build your own theme"],
        )
        gallery = page.get_element_by_id("theme-showcase")
        learning = page.get_element_by_id("theme-learning")
        references = page.get_element_by_id("theme-references")
        self.assertIn(gallery, learning.xpath("preceding::*"))
        self.assertIn(learning, references.xpath("preceding::*"))
        for panel_id in ("example-about", "snippet-panels"):
            self.assertIn(references, page.get_element_by_id(panel_id).xpath("preceding::*"))
        learning_text = " ".join(learning.text_content().split())
        for subject in ("workflows", "permissions", "nested records", "editable forms", "Show code"):
            self.assertIn(subject, learning_text)
        reference_text = " ".join(references.text_content().split())
        for subject in (
            "business applications",
            "django-crud-views",
            "templates",
            "forms",
            "buttons",
            "icons",
            "browser integration",
        ):
            self.assertIn(subject, reference_text)
        self.assertEqual(
            references.xpath(".//a/@href"),
            [
                "https://django-crud-views.readthedocs.io/en/stable/reference/theme/",
                "https://django-crud-views.readthedocs.io/en/stable/reference/templates/",
                "https://django-crud-views.readthedocs.io/en/stable/reference/buttons/",
                "https://django-crud-views.readthedocs.io/en/stable/reference/icons/",
            ],
        )
        guidance = page.get_element_by_id("theme-demo-guidance")
        self.assertIn(guidance, learning.iterdescendants())
        self.assertEqual(
            " ".join(guidance.text_content().split()),
            "For the CoreUI and Tabler demos, sign in with username alex and password demo.",
        )
        self.assertEqual(guidance.xpath("./code/text()"), ["alex", "demo"])
        self.assertIn("Render may take a minute to wake after inactivity. Demo data resets.", learning_text)
        banner = page.get_element_by_id("demo-banner")
        self.assertEqual(banner.xpath(".//code/text()"), ["alice/alice", "bob/bob", "developer/developer"])
        self.assertNotIn("alex", banner.text_content())

    def test_german_showcase(self):
        self.client.logout()
        # LocaleMiddleware changes the active language; restore it for later tests.
        with translation.override(translation.get_language()):
            response = self.client.get(reverse("theming-index"), HTTP_ACCEPT_LANGUAGE="de")
        self.assertEqual(response.status_code, 200)
        page = html.fromstring(response.content.decode(response.charset))
        self.assertEqual(page.get("lang"), "de")
        self.assertEqual(
            page.xpath("normalize-space(//h1)"), "Entdecken Sie, was Sie mit django-crud-views bauen können"
        )
        introductions = " ".join(" ".join(p.text_content().split()) for p in page.xpath("//main/p"))
        self.assertIn("Acme Roasters ist ein fiktives Unternehmen für Spezialitätenkaffee", introductions)
        self.assertIn("Kunden, Produkte, Qualitätsverkostungen, Röstung und Versand", introductions)
        self.assertIn("Erkunden Sie diese Geschäftsanwendung in zwei Themes", introductions)
        self.assertEqual(page.xpath('normalize-space(//nav[@aria-label="breadcrumb"]//li[last()])'), "Gestaltung")
        gallery = page.get_element_by_id("theme-showcase")
        self.assertEqual(
            gallery.xpath(".//figcaption/text()"),
            [
                "CoreUI — Bestelldetails",
                "CoreUI — Bestellübersicht",
                "Tabler — Bestelldetails",
                "Tabler — Bestellübersicht",
            ],
        )
        self.assertEqual(
            gallery.xpath(".//img/@src"),
            [
                "/static/theming/coreui-order-detail.png",
                "/static/theming/coreui-orders-overview.png",
                "/static/theming/tabler-order-detail.png",
                "/static/theming/tabler-orders-overview.png",
            ],
        )
        for theme, section in zip(("CoreUI", "Tabler"), gallery.xpath("./section"), strict=True):
            self.assertIn(
                f"Erkunden Sie Acme Roasters mit einer {theme}-Oberfläche",
                section.xpath(".//p")[0].text_content(),
            )
            self.assertIn("angepassten Formularen, Navigation, Schaltflächen und Symbolen", section.text_content())
            self.assertEqual(
                [" ".join(a.text_content().split()) for a in section.xpath('.//a[starts-with(@href, "https://")]')],
                [f"{theme}-Demo ausprobieren", "Auf GitHub erkunden"],
            )
            for image, meaning in zip(section.xpath(".//img"), ("Bestelldetails", "Bestellübersicht"), strict=True):
                self.assertIn(meaning, image.get("alt"))
                self.assertEqual(image.getparent().get("href"), image.get("src"))
            self.assertIn("Bücherstube & Kaffee", section.xpath(".//img/@alt")[0])
            self.assertIn("Status Bestätigt und Workflow-Aktionen", section.xpath(".//img/@alt")[0])
            self.assertIn("Statusfilter", section.xpath(".//img/@alt")[1])
        self.assertEqual(
            gallery.xpath('.//a[starts-with(@href, "https://")]/@href'),
            [
                "https://django-crud-views-coreui-demo.onrender.com/",
                "https://github.com/jacob-consulting/django-crud-views-coreui",
                "https://django-crud-views-tabler-demo.onrender.com/",
                "https://github.com/jacob-consulting/django-crud-views-tabler",
            ],
        )
        learning = page.get_element_by_id("theme-learning")
        learning_text = " ".join(learning.text_content().split())
        for meaning in (
            "Mehr als nur Gestaltung",
            "Workflows",
            "Berechtigungen",
            "verschachtelte Datensätze",
            "bearbeitbare Formulare",
            "Show code",
        ):
            self.assertIn(meaning, learning_text)
        self.assertIn("Für die CoreUI- und Tabler-Demos", learning_text)
        self.assertIn("Benutzernamen alex und dem Passwort demo", learning_text)
        self.assertIn("Render benötigt nach Inaktivität möglicherweise eine Minute zum Aufwachen", learning_text)
        self.assertIn("Die Demodaten werden zurückgesetzt", learning_text)
        references = page.get_element_by_id("theme-references")
        reference_text = " ".join(references.text_content().split())
        for meaning in (
            "Ein eigenes Theme erstellen",
            "Geschäftsanwendungen",
            "Vorlagen",
            "Formulare",
            "Schaltflächen",
            "Symbole",
            "Browser-Integration",
        ):
            self.assertIn(meaning, reference_text)
        self.assertEqual(
            references.xpath(".//a/text()"), ["Eigene Themes", "Basis-Template", "Schaltflächen", "Symbole"]
        )


class ThemeAssetTests(TestCase):
    def test_manifest_collection_preserves_capture_bytes(self):
        names = (
            "coreui-order-detail.png",
            "coreui-orders-overview.png",
            "tabler-order-detail.png",
            "tabler-orders-overview.png",
        )
        source = settings.BASE_DIR.parent.parent / "docs/assets/theming"
        original_root, original_storages, original_debug = settings.STATIC_ROOT, settings.STORAGES, settings.DEBUG
        # Match settings_demo.py without loading its unrelated host/auth/secret settings.
        production_storages = {
            **settings.STORAGES,
            "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
        }
        with TemporaryDirectory() as output:
            with override_settings(STATIC_ROOT=output, DEBUG=False, STORAGES=production_storages):
                call_command("collectstatic", interactive=False, verbosity=0)
                # Reload the manifest from disk rather than relying on collectstatic's in-memory map.
                storage = type(storages["staticfiles"])()
                self.assertEqual(Path(storage.location), Path(output))
                self.assertTrue((Path(output) / "staticfiles.json").is_file())
                response = self.client.get(reverse("theming-index"))
                self.assertEqual(response.status_code, 200)
                images = html.fromstring(response.content).get_element_by_id("theme-showcase").xpath(".//figure/a/img")
                self.assertEqual(len(images), 4)
                for image, name in zip(images, names, strict=True):
                    with self.subTest(capture=name):
                        static_name = f"theming/{name}"
                        hashed_name = storage.stored_name(static_name)
                        self.assertNotEqual(hashed_name, static_name)
                        for url in (image.get("src"), image.getparent().get("href")):
                            self.assertEqual(url, storage.url(static_name))
                            parsed = urlsplit(url)
                            self.assertFalse(parsed.scheme or parsed.netloc or parsed.query or parsed.fragment)
                            self.assertEqual(unquote(parsed.path), settings.STATIC_URL + hashed_name)
                            collected = (Path(output) / hashed_name).resolve()
                            self.assertTrue(collected.is_relative_to(Path(output)))
                            self.assertEqual(collected.read_bytes(), (source / name).read_bytes())
            self.assertEqual(settings.STATIC_ROOT, original_root)
            self.assertEqual(settings.STORAGES, original_storages)
            self.assertEqual(settings.DEBUG, original_debug)
            self.assertEqual(storages.backends, original_storages)
        self.assertFalse(Path(output).exists())

    def test_canonical_captures(self):
        names = (
            "coreui-order-detail.png",
            "coreui-orders-overview.png",
            "tabler-order-detail.png",
            "tabler-orders-overview.png",
        )
        source = settings.BASE_DIR.parent.parent / "docs/assets/theming"
        self.assertEqual(sorted(path.name for path in source.iterdir()), sorted(names))
        response = self.client.get(reverse("theming-index"))
        self.assertEqual(response.status_code, 200)
        gallery = html.fromstring(response.content).get_element_by_id("theme-showcase")
        images = gallery.xpath(".//figure/a/img")
        expected_urls = [f"/static/theming/{name}" for name in names]
        self.assertEqual([image.get("src") for image in images], expected_urls)
        self.assertEqual([image.getparent().get("href") for image in images], expected_urls)
        for image, name in zip(images, names, strict=True):
            with self.subTest(capture=name):
                canonical = source / name
                data = canonical.read_bytes()
                self.assertGreater(len(data), 45)
                self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
                self.assertEqual(unpack(">I4s", data[8:16]), (13, b"IHDR"))
                self.assertEqual(unpack(">II", data[16:24]), (1440, 1100))
                self.assertEqual(data[-12:], b"\x00\x00\x00\x00IEND\xaeB\x60\x82")
                for url in (image.get("src"), image.getparent().get("href")):
                    discovered = finders.find(url.removeprefix("/static/"))
                    self.assertIsNotNone(discovered)
                    self.assertEqual(Path(discovered).resolve(), canonical.resolve())
                    self.assertEqual(Path(discovered).read_bytes(), data)

    def test_capture_receipt_is_kept_with_example(self):
        receipt = settings.BASE_DIR / "theming/CAPTURES.md"
        self.assertTrue(receipt.is_file(), "The canonical captures need their manual refresh receipt")
        note = receipt.read_text()
        for name in (
            "coreui-order-detail.png",
            "coreui-orders-overview.png",
            "tabler-order-detail.png",
            "tabler-orders-overview.png",
        ):
            self.assertIn(name, note)
        self.assertIsNone(finders.find("theming/CAPTURES.md"))
