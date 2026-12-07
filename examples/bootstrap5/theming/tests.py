from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.staticfiles import finders
from django.test import TestCase
from django.urls import reverse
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

    def test_feature_chrome(self):
        resp = self.get()
        self.assertContains(resp, 'id="example-about"')
        self.assertContains(resp, 'id="snippet-panels"')
        self.assertContains(resp, 'aria-label="breadcrumb"')
