import re
from importlib import metadata
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from django.utils import translation

from project.features import FEATURES


@override_settings(DEBUG=False)
class ManageProjectionTest(TestCase):
    def test_only_explicit_members_see_and_open_diagnostics(self):
        from django.contrib.auth.models import Group
        from library.models import Author
        from lxml import html

        from crud_views.lib.settings import crud_views_settings
        from project.seeding import grant_model_perms

        ordinary = get_user_model().objects.create_user(username="ordinary-reader")
        member = get_user_model().objects.create_user(username="diagnostic-reader")
        member.groups.add(Group.objects.get_or_create(name=crud_views_settings.manage_group)[0])
        manage_url = reverse("author-manage")
        for actor, allowed in ((ordinary, False), (member, True)):
            with self.subTest(actor=actor.username):
                grant_model_perms(actor, Author, actions=("view",))
                self.client.force_login(actor)
                response = self.client.get(reverse("author-list"))
                self.assertEqual(response.status_code, 200)
                markup = response.content.decode().split('id="snippet-panels"')[0]
                links = html.fromstring(markup).cssselect('[cv-context-container] [cv-key="manage"]')
                self.assertEqual(len(links), int(allowed))
                if allowed:
                    self.assertEqual(links[0].get("href"), manage_url)
                else:
                    self.assertNotIn(manage_url, markup)
                self.assertEqual(self.client.get(manage_url).status_code, 200 if allowed else 403)


class FooterTest(TestCase):
    LINKS = (
        "https://django-crud-views.readthedocs.io/",
        "https://github.com/jacob-consulting/django-crud-views",
        "https://django-crud-views-demo.onrender.com/",
    )

    def assert_footer(self, resp):
        self.assertContains(resp, 'id="site-footer"')
        self.assertContains(resp, f"django-crud-views {metadata.version('django-crud-views')}")
        for url in self.LINKS:
            self.assertContains(resp, f'href="{url}"')

    def test_footer_on_home_and_login(self):
        for name in ("home", "login"):
            self.assert_footer(self.client.get(reverse(name)))

    @override_settings(DEMO_MODE=True)
    def test_footer_on_demo(self):
        self.assert_footer(self.client.get(reverse("login")))

    @override_settings(DEMO_MODE=True)
    def test_project_info_uses_distribution_metadata(self):
        from project.context_processors import project_info

        with patch.object(metadata, "version", return_value="test-metadata-version") as installed_version:
            self.assertEqual(
                project_info(None),
                {"demo_mode": True, "crud_views_version": "test-metadata-version"},
            )
            installed_version.assert_called_once_with("django-crud-views")
            for name in ("home", "login"):
                self.assert_footer(self.client.get(reverse(name)))


class HomePageTest(TestCase):
    def test_home_page_renders_anonymously(self):
        resp = self.client.get(reverse("home"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "django-crud-views")

    def test_home_page_links_every_feature(self):
        resp = self.client.get(reverse("home"))
        for feature in FEATURES:
            self.assertContains(resp, reverse(feature.url_name))

    def test_every_feature_landing_page_renders(self):
        User = get_user_model()
        admin = User.objects.create_superuser(username="test-admin", password="pw")
        self.client.force_login(admin)
        for feature in FEATURES:
            resp = self.client.get(reverse(feature.url_name))
            self.assertEqual(resp.status_code, 200, f"landing page of {feature.app} broke")

    def test_login_page_shows_demo_credentials(self):
        resp = self.client.get(reverse("login"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "alice")

    def test_pages_do_not_advertise_admin_user(self):
        for name in ("home", "login"):
            resp = self.client.get(reverse(name))
            self.assertNotContains(resp, "admin/admin")
            self.assertContains(resp, "alice/alice")
            self.assertContains(resp, "bob/bob")


class ObjectNavbarLandingTest(TestCase):
    def test_unseeded_authenticated_introduction_renders(self):
        admin = get_user_model().objects.create_superuser(username="navbar-admin", password="pw")
        self.client.force_login(admin)
        response = self.client.get(reverse("navbar-demo-home"))
        self.assertEqual(response.status_code, 200)
        for credential in ("alice/alice", "bob/bob", "charlie/charlie"):
            self.assertContains(response, credential)
        self.assertContains(response, f'href="{reverse("login")}"')
        self.assertContains(response, "No items found.")
        self.assertContains(response, "snippet-panels")
        self.assertContains(response, "example-about")
        self.assertContains(response, 'aria-label="breadcrumb"')

    def test_index_and_intro_follow_only_permitted_customer_paths(self):
        from lxml import html
        from navbar_demo.seed import seed

        seed()
        for username, tenant_id, customer_name in (
            ("alice", 101, "Acme Coffee"),
            ("bob", 202, "Bayside Books"),
            ("charlie", 101, "Acme Coffee"),
        ):
            with self.subTest(username=username):
                self.client.post(reverse("login"), {"username": username, "password": username})
                index = html.fromstring(self.client.get(reverse("home")).content)
                links = index.xpath("//a[@href=$url]", url=reverse("navbar-demo-home"))
                self.assertTrue(links)
                landing = self.client.get(links[0].get("href"))
                self.assertEqual(landing.status_code, 200)
                self.assertEqual({customer.tenant_id for customer in landing.context["customers"]}, {tenant_id})
                document = html.fromstring(landing.content.split(b'id="snippet-panels"')[0])
                entries = document.xpath('//a[normalize-space(text())="Explore ViewSet Navigation"]')
                self.assertTrue(entries)
                target = next(link for link in entries if customer_name in link.getparent().text_content())
                response = self.client.get(target.get("href"))
                self.assertEqual(response.status_code, 200)
                self.assertEqual(str(response.context["object"]), customer_name)
                sections = {item["label"]: item["url"] for item in response.context["cv_navbar"]["items"]}
                self.assertEqual(
                    list(sections), ["Details", "Notes", "Orders"] + ([] if username == "charlie" else ["Addresses"])
                )
                self.assertEqual(self.client.get(sections["Notes"]).status_code, 200)
                orders = self.client.get(sections["Orders"])
                self.assertEqual(orders.status_code, 200)
                order = orders.context["object_list"].first()
                item_list = reverse(
                    "navbar_item-list",
                    kwargs={
                        "navbar_tenant_pk": tenant_id,
                        "navbar_customer_pk": order.customer_id,
                        "navbar_order_pk": order.pk,
                    },
                )
                self.assertContains(orders, item_list)
                items = self.client.get(item_list)
                item = items.context["object_list"].first()
                item_detail = reverse(
                    "navbar_item-detail",
                    kwargs={
                        "navbar_tenant_pk": tenant_id,
                        "navbar_customer_pk": order.customer_id,
                        "navbar_order_pk": order.pk,
                        "pk": item.pk,
                    },
                )
                self.assertContains(items, item_detail)
                detail = self.client.get(item_detail)
                self.assertEqual(detail.status_code, 200)
                bar = detail.context["cv_navbar"]
                self.assertEqual({item["label"]: item["url"] for item in bar["items"]}, sections)
                self.assertEqual([item["label"] for item in bar["items"] if item["active"]], ["Orders"])
                self.client.logout()

    def test_empty_permitted_set_discloses_no_other_tenant_choices(self):
        from navbar_demo.models import Customer, Tenant
        from navbar_demo.seed import seed

        from project.seeding import grant_model_perms

        seed()
        reader = get_user_model().objects.create_user(username="unassigned")
        grant_model_perms(reader, Customer, actions=("view",))
        # Even a global Tenant read is not a strict Guardian object grant.
        grant_model_perms(reader, Tenant, actions=("view",))
        self.client.force_login(reader)
        response = self.client.get(reverse("navbar-demo-home"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["customers"]), [])
        markup = response.content.decode().split('id="snippet-panels"')[0]
        for secret in ("Acme Coffee", "Bayside Books", "Tenant Alice", "Tenant Bob", "Explore ViewSet Navigation"):
            self.assertNotIn(secret, markup)
        self.assertIn("No items found.", markup)

    def test_landing_uses_grants_instead_of_account_names(self):
        from guardian.shortcuts import assign_perm
        from navbar_demo.models import Customer, Tenant

        from project.seeding import grant_model_perms

        reader = get_user_model().objects.create_user(username="different-reader")
        tenant = Tenant.objects.create(name="Independent tenant")
        customer = Customer.objects.create(tenant=tenant, name="Independent customer")
        grant_model_perms(reader, Customer, actions=("view",))
        assign_perm("view_tenant", reader, tenant)
        self.client.force_login(reader)
        response = self.client.get(reverse("navbar-demo-home"))
        self.assertEqual(list(response.context["customers"]), [customer])
        reader.user_permissions.clear()
        self.assertEqual(list(self.client.get(reverse("navbar-demo-home")).context["customers"]), [])


class ObjectNavbarPlacementTest(TestCase):
    @staticmethod
    def without_navbar_settings():
        from copy import deepcopy
        from pathlib import Path

        from django.conf import settings

        source = (Path(__file__).parent / "templates/project/crud_views.html").read_text()
        block = "{% block cv_navbar %}{% cv_navbar %}{% endblock cv_navbar %}"
        assert source.count(block) == 1
        templates = deepcopy(settings.TEMPLATES)
        templates[0]["APP_DIRS"] = False
        templates[0]["OPTIONS"]["loaders"] = [
            ("django.template.loaders.locmem.Loader", {"project/crud_views.html": source.replace(block, "")}),
            "django.template.loaders.filesystem.Loader",
            "django.template.loaders.app_directories.Loader",
        ]
        return templates

    def test_nonparticipant_response_is_byte_identical_without_navbar_work(self):
        from unittest.mock import patch

        admin = get_user_model().objects.create_superuser(username="navbar-parity", password="pw")
        self.client.force_login(admin)
        templates = self.without_navbar_settings()
        with (
            patch("crud_views.lib.navbar._build", side_effect=AssertionError("nonparticipant navbar work")),
            patch("django.template.context_processors.get_token", return_value="fixed-test-csrf"),
        ):
            with override_settings(TEMPLATES=templates):
                before = self.client.get(reverse("author-list"))
            after = self.client.get(reverse("author-list"))
        self.assertEqual(before.status_code, 200)
        self.assertEqual(after.status_code, 200)
        self.assertEqual(after.content, before.content)

    def test_identity_links_precede_unchanged_heading_and_context_actions(self):
        from lxml import html
        from navbar_demo.seed import seed

        seed()
        templates = self.without_navbar_settings()
        for username in ("alice", "charlie"):
            with self.subTest(username=username):
                self.client.force_login(get_user_model().objects.get(username=username))
                url = reverse("navbar_customer-detail", kwargs={"navbar_tenant_pk": 101, "pk": 303})
                with override_settings(TEMPLATES=templates):
                    baseline = self.client.get(url)
                response = self.client.get(url)
                document = html.fromstring(response.content.split(b'id="snippet-panels"')[0])
                original = html.fromstring(baseline.content.split(b'id="snippet-panels"')[0])
                identity = document.cssselect(".cv-navbar-identity")[0]
                nav = document.xpath('//nav[starts-with(@aria-label,"Sections for ")]')[0]
                header = document.cssselect(".card-header")[0]
                self.assertEqual(identity.text_content().strip(), "Acme Coffee")
                self.assertLess(list(document.iter()).index(identity), list(document.iter()).index(nav))
                self.assertLess(list(document.iter()).index(nav), list(document.iter()).index(header))
                self.assertEqual(html.tostring(header), html.tostring(original.cssselect(".card-header")[0]))
                self.assertTrue(header.cssselect("[cv-context-container]"))
                keys = [control.get("cv-key") for control in header.cssselect("[cv-key]")]
                self.assertEqual("update" in keys, username == "alice")
                self.assertEqual("delete" in keys, username == "alice")
                links = nav.cssselect("a")
                self.assertEqual(
                    [link.text_content().strip() for link in links],
                    ["Details", "Notes", "Orders"] + ([] if username == "charlie" else ["Addresses"]),
                )
                self.assertEqual(len(nav.cssselect('[aria-current="true"]')), 1)


class SeedCommandTest(TestCase):
    def test_seed_twice_is_idempotent(self):
        from bulk_selection.models import Document

        call_command("seed")
        documents = list(Document.objects.values())
        self.assertEqual(len(documents), 24)
        call_command("seed")
        self.assertEqual(list(Document.objects.values()), documents)
        User = get_user_model()
        self.assertTrue(User.objects.filter(username="alice", is_superuser=False).exists())
        self.assertTrue(User.objects.filter(username="bob", is_superuser=False).exists())

    def test_seed_creates_no_admin_user(self):
        call_command("seed")
        User = get_user_model()
        self.assertFalse(User.objects.filter(username="admin").exists())
        self.assertFalse(User.objects.filter(is_superuser=True).exists())


class SnippetPanelsTest(TestCase):
    def test_highlight_produces_html(self):
        from project.templatetags.example_tags import _highlight

        html = _highlight("def foo():\n    return 1\n")
        self.assertIn("<span", html)
        self.assertIn("foo", html)

    def test_snippet_panels_empty_for_non_feature_view(self):
        from project.templatetags.example_tags import snippet_panels
        from project.views import HomeView

        result = snippet_panels({"view": HomeView()})
        self.assertEqual(result["panels"], [])


class SystemChecksTest(TestCase):
    def test_no_check_errors_with_every_viewset_registered(self):
        # `runserver` loads the full URLconf, which imports every feature app's
        # views.py and registers its ViewSets — so the crud_views ViewSet checks
        # run against all of them. Bare `manage.py check` does NOT import those
        # views.py modules, so it silently skips those checks and can pass while
        # `runserver` fails. Reproduce runserver's state here so this suite
        # catches ViewSet misconfiguration (e.g. a redirect-only action view
        # missing cv_backend_only) that a plain `check` would miss.
        from django.core import checks
        from django.urls import get_resolver

        # accessing url_patterns imports every app's views.py via the URLconf; assert non-empty so a
        # broken URLconf (e.g. an import error swallowed upstream) fails loudly here instead of silently
        # skipping the check below
        assert get_resolver().url_patterns, "URLconf resolved no patterns"
        errors = [e for e in checks.run_checks() if e.level >= checks.ERROR]
        self.assertEqual(errors, [], msg="\n".join(f"{e.id}: {e.msg}" for e in errors))


class FeatureRegistryTest(TestCase):
    def test_every_feature_declares_about_and_look_at(self):
        from project.features import FEATURES

        for feature in FEATURES:
            self.assertTrue(feature.about.strip(), f"{feature.app} has no about text")
            self.assertTrue(feature.look_at.strip(), f"{feature.app} has no look_at text")


class CompactFormsetsCatalogTest(TestCase):
    def test_checklist_pages_mark_checklist_navigation_and_keep_shared_about_and_source(self):
        from django.utils.html import escape
        from formsets.models import Checklist
        from lxml import html

        feature = next(feature for feature in FEATURES if feature.app == "formsets")
        self.assertIn("cv_checklist", feature.look_at)
        self.assertIn("Done", feature.about)
        self.assertEqual(len([feature for feature in FEATURES if feature.app == "formsets"]), 1)
        admin = get_user_model().objects.create_superuser(username="checklist-catalog", password="pw")
        self.client.force_login(admin)
        checklist = Checklist.objects.create(title="Catalog checklist")
        for action in ("list", "create", "update"):
            url = reverse(f"checklist-{action}", kwargs={"pk": checklist.pk} if action == "update" else None)
            page = self.client.get(url)
            self.assertContains(page, escape(feature.about))
            self.assertContains(page, escape(feature.look_at))
            self.assertEqual(active_nav_groups(navbar_html(page)), ["forms"])
            self.assertEqual(active_nav_items(navbar_html(page)), [reverse("checklist-list")])
            document = html.fromstring(page.content)
            models_code = document.cssselect("#snippet-formsets-models-py")[0].text_content()
            views_code = document.cssselect("#snippet-formsets-views-py")[0].text_content()
            for name in ("Checklist", "ChecklistItem", "BooleanField"):
                self.assertIn(name, models_code)
            for name in ("cv_checklist", "cv_checklist_formsets", "CompactColumn", '"done"'):
                self.assertIn(name, views_code)

    def test_unique_formsets_catalog_teaches_both_presentations(self):
        features = [feature for feature in FEATURES if feature.app == "formsets"]
        self.assertEqual(len(features), 1)
        feature = features[0]
        self.assertEqual((feature.title, feature.group, feature.url_name), ("Formsets", "forms", "questionnaire-list"))
        self.assertIn("compact", feature.description)
        self.assertIn("classic", feature.description)
        self.assertIn("shared desktop headings", feature.about)
        self.assertIn("labelled mobile cards", feature.about)
        self.assertTrue(any(ref.anchor == "compact-layout" for ref in feature.docs))
        home = self.client.get(reverse("home"))
        self.assertContains(home, feature.description)
        self.assertContains(home, f'href="{reverse(feature.url_name)}">Open</a>')

    def test_compact_pages_show_formsets_about_code_and_active_navigation(self):
        from django.utils.html import escape
        from formsets.models import Questionnaire
        from lxml import html

        admin = get_user_model().objects.create_superuser(username="compact-catalog", password="pw")
        self.client.force_login(admin)
        questionnaire = Questionnaire.objects.create(title="Catalog comparison")
        feature = next(feature for feature in FEATURES if feature.app == "formsets")
        for action in ("create", "update"):
            kwargs = {"pk": questionnaire.pk} if action == "update" else None
            page = self.client.get(reverse(f"questionnaire-compact_{action}", kwargs=kwargs))
            self.assertContains(page, escape(feature.about))
            self.assertContains(page, escape(feature.look_at))
            self.assertContains(page, "#compact-layout")
            nav = navbar_html(page)
            self.assertEqual(active_nav_groups(nav), ["forms"])
            self.assertEqual(active_nav_items(nav), [reverse("questionnaire-list")])
            document = html.fromstring(page.content)
            code = document.cssselect("#snippet-formsets-views-py")[0].text_content()
            for name in (
                "cv_formsets",
                "cv_compact_formsets",
                "CompactQuestionFormSet",
                "CompactChoiceFormSet",
                "CompactLayout",
            ):
                self.assertIn(name, code)
            classic_url = reverse(f"questionnaire-{action}", kwargs=kwargs)
            links = document.xpath("//a[@href=$url]", url=classic_url)
            label = "Create classic" if action == "create" else "Edit classic"
            self.assertTrue(any(label in link.text_content() for link in links))
            self.assertEqual(self.client.get(classic_url).status_code, 200)


class ExampleAboutTest(TestCase):
    def setUp(self):
        admin = get_user_model().objects.create_superuser(username="test-admin", password="pw")
        self.client.force_login(admin)

    def test_every_feature_page_shows_about(self):
        from django.utils.html import escape

        for feature in FEATURES:
            resp = self.client.get(reverse(feature.url_name))
            self.assertContains(resp, 'id="example-about"', msg_prefix=feature.app)
            # a distinctive slice of the prose actually reaches the page.
            # escape() because Django autoescapes the rendered {{ feature.about }}
            # (e.g. an apostrophe becomes &#x27;), so the raw substring would not match.
            self.assertContains(resp, escape(feature.about[:40]), msg_prefix=feature.app)

    def test_example_about_empty_for_non_feature_view(self):
        from project.templatetags.example_tags import example_about
        from project.views import HomeView

        result = example_about({"view": HomeView()})
        self.assertIsNone(result["feature"])


class LookAtTest(TestCase):
    def test_look_at_appears_with_the_code_panel(self):
        from django.utils.html import escape

        admin = get_user_model().objects.create_superuser(username="test-admin", password="pw")
        self.client.force_login(admin)
        feature = next(f for f in FEATURES if f.app == "polymorphic_demo")
        resp = self.client.get(reverse(feature.url_name))
        self.assertContains(resp, "Look at:")
        # escape() because {{ look_at }} is autoescaped in the rendered panel
        self.assertContains(resp, escape(feature.look_at[:40]))


class BreadcrumbAdoptionTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = get_user_model().objects.create_superuser(username="bc-admin", password="pw")

    def setUp(self):
        self.client.force_login(self.admin)

    def test_every_feature_landing_page_shows_breadcrumb(self):
        for feature in FEATURES:
            with self.subTest(app=feature.app):
                resp = self.client.get(reverse(feature.url_name))
                self.assertEqual(resp.status_code, 200)
                self.assertContains(resp, 'aria-label="breadcrumb"')
                self.assertContains(resp, "Home")  # global prefix from settings


class ChoiceConditionalLinksTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = get_user_model().objects.create_superuser(username="choice-docs", password="pw")

    def test_choice_reference_and_actual_routes(self):
        from pathlib import Path

        from conditional.views import CustomerForm, CustomerRadioForm

        from crud_views.lib.conditional import ValueToggle
        from project.features import DOCS_BASE

        self.client.force_login(self.admin)
        feature = next(feature for feature in FEATURES if feature.app == "conditional")
        expected = f"{DOCS_BASE}/reference/conditional/#choice-driven-groups"
        self.assertIn(expected, [ref.url for ref in feature.docs])
        docs = (Path(__file__).resolve().parents[3] / "docs/reference/conditional.md").read_text()
        for route in ("customer-list", "customer-radio_create"):
            path = reverse(route)
            self.assertIn(f"https://django-crud-views-demo.onrender.com{path}", docs)
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, f'href="{expected}"')
        self.assertIn("## Choice-driven groups", docs)
        self.assertIs(CustomerRadioForm.cv_conditional_groups, CustomerForm.cv_conditional_groups)
        self.assertEqual(
            [group.toggle.values for group in CustomerForm.cv_conditional_groups],
            [("consumer",), ("wholesale", "distributor"), ("wholesale",), ("distributor",)],
        )
        self.assertTrue(all(isinstance(group.toggle, ValueToggle) for group in CustomerForm.cv_conditional_groups))

    def test_published_recipe_matches_example_rules(self):
        from pathlib import Path

        from conditional.models import Customer
        from conditional.views import CustomerForm

        docs = (Path(__file__).resolve().parents[3] / "docs/reference/conditional.md").read_text()
        section = docs.split("## Choice-driven groups", 1)[1]
        recipe = section.split("```python\n", 1)[1].split("```", 1)[0]
        namespace = {"Customer": Customer}
        exec(compile(recipe, "docs/reference/conditional.md", "exec"), namespace)
        for documented, actual in zip(
            namespace["CustomerForm"].cv_conditional_groups, CustomerForm.cv_conditional_groups, strict=True
        ):
            self.assertEqual(documented.toggle.values, actual.toggle.values)
            self.assertEqual(documented.fields, actual.fields)
            self.assertEqual(documented.required_fields, actual.required_fields)
            self.assertEqual(documented.empty_values, actual.empty_values)
        for form_name in ("CustomerForm", "CustomerRadioForm"):
            form = namespace[form_name](None, data={"name": "Recipe", "kind": "consumer"})
            self.assertTrue(form.is_valid(), form.errors)
            customer = form.save()
            customer.refresh_from_db()
            self.assertIsNone(customer.price_tier)
            self.assertEqual(customer.payment_terms, "unset")


class DocRefTest(SimpleTestCase):
    def test_url_plain_page(self):
        from project.features import DOCS_BASE, DocRef

        ref = DocRef(page="reference/nested.md", label="Nested")
        self.assertEqual(ref.url, f"{DOCS_BASE}/reference/nested/")

    def test_url_with_anchor(self):
        from project.features import DOCS_BASE, DocRef

        ref = DocRef(page="reference/nested.md", label="Nested", anchor="creating-children")
        self.assertEqual(ref.url, f"{DOCS_BASE}/reference/nested/#creating-children")

    def test_url_index_pages(self):
        from project.features import DOCS_BASE, DocRef

        self.assertEqual(DocRef(page="getting_started/index.md", label="x").url, f"{DOCS_BASE}/getting_started/")
        self.assertEqual(DocRef(page="index.md", label="x").url, f"{DOCS_BASE}/")

    def test_docs_base_is_stable(self):
        from project.features import DOCS_BASE

        self.assertEqual(DOCS_BASE, "https://django-crud-views.readthedocs.io/en/stable")

    def test_feature_docs_defaults_to_empty_tuple(self):
        from project.features import Feature

        feature = Feature(
            app="x",
            group="basics",
            title="X",
            description="d",
            about="a",
            look_at="l",
            url_name="home",
            icon="fa-solid fa-x",
        )
        self.assertEqual(feature.docs, ())


class DocRefsPanelTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = get_user_model().objects.create_superuser(username="docs-admin", password="pw")

    def setUp(self):
        self.client.force_login(self.admin)

    def test_every_feature_page_lists_its_doc_refs(self):
        from django.utils.html import escape

        for feature in FEATURES:
            with self.subTest(app=feature.app):
                resp = self.client.get(reverse(feature.url_name))
                self.assertContains(resp, "References to documentation")
                for ref in feature.docs:
                    self.assertContains(resp, f'<a href="{ref.url}" target="_blank" rel="noopener">')
                    self.assertContains(resp, escape(ref.label))

    def test_heading_translated_de_labels_stay_english(self):
        from django.utils.html import escape

        feature = next(f for f in FEATURES if f.app == "nested")
        resp = self.client.get(reverse(feature.url_name), HTTP_ACCEPT_LANGUAGE="de")
        self.assertContains(resp, "Verweise auf die Dokumentation")
        self.assertNotContains(resp, "References to documentation")
        self.assertContains(resp, escape(feature.docs[1].label))
        self.assertContains(resp, f'href="{feature.docs[1].url}"')

    def test_doc_links_announce_new_tab(self):
        feature = next(f for f in FEATURES if f.app == "nested")
        resp = self.client.get(reverse(feature.url_name))
        self.assertContains(resp, '<span class="visually-hidden">(opens in a new tab)</span>', count=len(feature.docs))
        resp = self.client.get(reverse(feature.url_name), HTTP_ACCEPT_LANGUAGE="de")
        self.assertContains(
            resp, '<span class="visually-hidden">(öffnet in einem neuen Tab)</span>', count=len(feature.docs)
        )

    def test_docs_empty_for_non_feature_view(self):
        from project.templatetags.example_tags import snippet_panels
        from project.views import HomeView

        self.assertEqual(snippet_panels({"view": HomeView()})["docs"], ())

    def test_home_has_no_doc_refs_heading(self):
        resp = self.client.get(reverse("home"))
        self.assertNotContains(resp, "References to documentation")

    def test_no_heading_when_docs_empty(self):
        from django.template.loader import render_to_string

        html = render_to_string(
            "project/snippet_panels.html",
            {"panels": [{"id": "p", "title": "t", "html": "h"}], "look_at": "", "docs": ()},
        )
        self.assertIn("snippet-panels", html)
        self.assertNotIn("References to documentation", html)
        self.assertNotIn("<ul", html)


# The pre-migration inventory stays independent of new catalogue entries.
PREEXISTING_NAVIGATION = {
    "basics": [
        ("author-list", "Library", "author", "list"),
        ("author_card-card", "Card View", "author_card", "card"),
        ("company-list", "Nested", "company", "list"),
        ("s3file-list", "Resources", "s3file", "list"),
        ("project-list", "Delete", "project", "list"),
    ],
    "forms": [
        ("questionnaire-list", "Formsets", "questionnaire", "list"),
        ("checklist-list", "Formsets Compact Checklist", "checklist", "list"),
        ("service_request-list", "Queryset conditional standalone", "service_request", "list"),
        ("service_batch-list", "Queryset conditional ordinary rows", "service_batch", "list"),
        ("service_batch_compact-list", "Queryset conditional compact rows", "service_batch_compact", "list"),
        ("registration-list", "Conditional simple", "registration", "list"),
        ("customer-list", "Conditional complex", "customer", "list"),
        ("conference-list", "Formsets + Conditional", "conference", "list"),
        ("contact-list", "Custom Form View", "contact", "list"),
        ("bulk_document-list", "Bulk Actions", "bulk_document", "list"),
    ],
    "ui": [
        ("workspace-list", "Breadcrumbs", "workspace", "list"),
        ("ticket-list", "Context Buttons", "ticket", "list"),
        ("chore-list", "Action Menus", "chore", "list"),
        ("gadget-list", "Label Modes & Icons", "gadget", "list"),
        ("notice-compose", "Messages", "notice", "compose"),
        ("lockable_ticket-list", "Disabled Actions", "lockable_ticket", "list"),
        ("theming-index", "Theming", None, None),
        ("navbar-demo-home", "ViewSet Navigation", None, None),
    ],
    "extensions": [
        ("campaign-list", "Workflow", "campaign", "list"),
        ("vehicle-list", "Polymorphic", "vehicle", "list"),
        ("document-list", "Guardian", "document", "list"),
        ("product-list", "Object Detail", "product", "list"),
    ],
}


@override_settings(CRUD_VIEWS_NAVIGATION_DIAGNOSTICS="off")
class NavigationCatalogueTest(TestCase):
    @staticmethod
    def context(actor, name="home", **kwargs):
        from django.test import RequestFactory
        from django.urls import resolve

        from crud_views_experimental.navigation import NavigationContext

        request = RequestFactory().get(reverse(name, kwargs=kwargs))
        request.user = actor
        request.resolver_match = resolve(request.path)
        view = request.resolver_match.func.view_class()
        view.setup(request, **request.resolver_match.kwargs)
        return NavigationContext(request=request, view=view)

    def test_navigation_catalogue_enrolls_exact_documentation_and_landing(self):
        from project.features import DocRef

        entries = [feature for feature in FEATURES if feature.app == "navigation_demo"]
        self.assertEqual(len(entries), 1, "The single feature catalogue must enroll navigation_demo")
        feature = entries[0]
        self.assertEqual(feature.url_name, "questionnaire_answer-list")
        self.assertEqual(feature.group, "experimental")
        self.assertIn("Experimental", feature.title)
        self.assertEqual(
            feature.docs,
            (
                DocRef(
                    page="experimental/navigation.md",
                    label="Experimental navigation: questionnaire answer example",
                    anchor="questionnaire-answer-example",
                ),
            ),
        )
        for text in ("minor releases", "patch releases", "navigation.py"):
            self.assertIn(text, feature.about + feature.look_at)
        for text in ("answered question", "Open flat detail", "primary key", "nested"):
            self.assertIn(text, feature.about + feature.look_at)

    def test_navigation_catalogue_preserves_all_27_destinations_and_explicit_targets(self):
        from django.urls import resolve

        from project.features import navigation_groups
        from project.templatetags.example_tags import get_feature_groups

        groups = navigation_groups()
        self.assertEqual(get_feature_groups({})["groups"], groups)
        actual = {
            group.key: [
                (f.url_name, f.title, f.navigation_viewset, f.navigation_key)
                for f in features
                if f.app != "navigation_demo"
            ]
            for group, features in groups
            if group.key != "experimental"
        }
        self.assertEqual(actual, PREEXISTING_NAVIGATION)
        self.assertEqual(sum(map(len, actual.values())), 27)
        for _, features in groups:
            for feature in features:
                self.assertEqual(feature.icon, next(f.icon for f in FEATURES if f.app == feature.app))
                if feature.navigation_viewset:
                    target = resolve(reverse(feature.url_name)).func.view_class
                    self.assertEqual(target.cv_viewset.name, feature.navigation_viewset)
                    self.assertIs(target.cv_viewset.get_view_class(feature.navigation_key), target)
        # Home/source descriptions retain their original title and landing metadata.
        self.assertEqual(next(f.title for f in FEATURES if f.app == "conditional"), "Conditional")
        self.assertEqual(
            next(f.title for f in FEATURES if f.app == "queryset_conditional"), "Queryset conditional fields"
        )

    @translation.override("en")
    def test_navigation_allowed_inventory_uses_shared_checker_for_each_exact_target(self):
        from unittest.mock import patch

        from crud_views.lib import link_access
        from project.navigation import main_navigation

        admin = get_user_model().objects.create_superuser(username="navigation-allowed", password="pw")
        context = self.context(admin)
        with patch.object(link_access, "check_link_access", wraps=link_access.check_link_access) as checker:
            result = main_navigation.resolve(context, name="main")
        self.assertEqual(result.label, "Main navigation")
        self.assertEqual([node.id for node in result.nodes], [*PREEXISTING_NAVIGATION, "experimental", "theming-index"])
        for group in result.nodes:
            if group.id == "theming-index":
                self.assertEqual((group.url, group.label), (reverse("theming-index"), "Theming"))
                self.assertFalse(group.children)
                continue
            baseline = [node for node in group.children if node.id != "questionnaire_answer-list"]
            self.assertEqual(
                [(n.url, n.label) for n in baseline],
                [
                    (reverse(name), label)
                    for name, label, _, _ in PREEXISTING_NAVIGATION.get(group.id, [])
                    if name != "theming-index"
                ],
            )
        expected = [
            (viewset, key) for rows in PREEXISTING_NAVIGATION.values() for _, _, viewset, key in rows if viewset
        ]
        expected.append(("questionnaire_answer", "list"))
        self.assertEqual(
            [(call.args[0].cv_viewset.name, call.args[0].cv_key) for call in checker.call_args_list], expected
        )
        self.assertTrue(
            all(call.kwargs["obj"] is None and not call.kwargs["known_ancestors"] for call in checker.call_args_list)
        )

    def test_navigation_anonymous_readonly_and_compose_add_admission(self):
        from django.contrib.auth.models import AnonymousUser
        from flash_messages.models import Notice
        from library.models import Author

        from project.navigation import main_navigation
        from project.seeding import grant_model_perms

        def links(actor):
            result = main_navigation.resolve(self.context(actor), name="main")
            return {node.id: node for root in result.nodes for node in (root.children or (root,))}

        # Shared Guardian policy deliberately permits its anonymous top-level collection link.
        self.assertEqual(
            set(links(AnonymousUser())), {"project-list", "document-list", "theming-index", "navbar-demo-home"}
        )
        reader = get_user_model().objects.create_user(username="navigation-reader")
        grant_model_perms(reader, Author, actions=("view",))
        grant_model_perms(reader, Notice, actions=("view",))
        self.assertEqual(
            set(links(reader)),
            {"author-list", "author_card-card", "project-list", "document-list", "theming-index", "navbar-demo-home"},
        )
        self.assertNotIn("notice-compose", links(reader))
        grant_model_perms(reader, Notice, actions=("add",))
        reader = get_user_model().objects.get(pk=reader.pk)
        self.assertIn("notice-compose", links(reader))
        self.assertEqual(self.client.get(reverse("document-list")).status_code, 302)

    def test_navigation_collection_descendants_and_ordinary_exact_routes(self):
        from project.navigation import main_navigation

        admin = get_user_model().objects.create_superuser(username="navigation-active", password="pw")
        for route, kwargs, selected in (
            ("author-create", {}, "author-list"),
            ("department-create", {"company_pk": 91}, "company-list"),
            ("theming-index", {}, "theming-index"),
            ("navbar-demo-home", {}, "navbar-demo-home"),
            ("navbar_customer-create", {"navbar_tenant_pk": 91}, None),
        ):
            result = main_navigation.resolve(self.context(admin, route, **kwargs), name="main")
            nodes = [node for root in result.nodes for node in (root.children or (root,))]
            self.assertEqual([n.id for n in nodes if n.active or n.active_ancestor], [selected] if selected else [])
            if selected:
                node = next(n for n in nodes if n.id == selected)
                self.assertEqual(node.current_page, selected in {"theming-index", "navbar-demo-home"})


@override_settings(CRUD_VIEWS_NAVIGATION_DIAGNOSTICS="off")
class NavigationShellTest(TestCase):
    def test_public_theming_root_link_and_gallery_are_stable(self):
        from lxml import html

        expected_images = [
            "/static/theming/coreui-order-detail.png",
            "/static/theming/coreui-orders-overview.png",
            "/static/theming/tabler-order-detail.png",
            "/static/theming/tabler-orders-overview.png",
        ]
        for _ in range(2):
            home = self.client.get(reverse("home"))
            nav = html.fromstring(home.content).xpath('//nav[@data-cv-experimental-navigation="top"]')[0]
            links = nav.xpath('.//a[@href="/theming/"]')
            self.assertEqual(len(links), 1)
            self.assertEqual(nav.xpath('./ul/li/a[@href="/theming/"]'), links)
            self.assertEqual(links[0].text_content().strip(), "Theming")
            self.assertEqual(nav.xpath("./ul/li[last()]/@data-cv-experimental-node"), ["theming-index"])
            self.assertEqual(nav.xpath('./ul/li[@data-cv-experimental-node="ui"]//a[@href="/theming/"]'), [])
            page = self.client.get(links[0].get("href"))
            self.assertEqual(page.status_code, 200)
            document = html.fromstring(page.content)
            self.assertEqual(document.xpath('//*[@id="theme-showcase"]//img/@src'), expected_images)
            current_nav = navbar_html(page)
            self.assertEqual(active_nav_groups(current_nav), [])
            self.assertEqual(active_nav_items(current_nav), ["/theming/"])

    def test_navigation_shell_resolves_main_once_and_preserves_controls(self):
        from dataclasses import replace
        from unittest.mock import Mock

        from lxml import html

        from project.navigation import main_navigation

        provider = Mock(wraps=main_navigation.items)
        with override_settings(CRUD_VIEWS_NAVS={"main": replace(main_navigation, items=provider)}):
            response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        document = html.fromstring(response.content)
        mains = document.xpath('//nav[@data-cv-experimental-navigation="top"]')
        self.assertEqual(len(mains), 1, "The actual application shell must render named main")
        self.assertEqual(provider.call_count, 1)
        self.assertEqual(mains[0].get("aria-label"), "Main navigation")
        self.assertEqual(mains[0].xpath("./ul/ul|./ul/nav"), [])
        shell = document.xpath('//nav[contains(@class,"navbar-expand-xl")]')[0]
        self.assertEqual(shell.xpath('.//a[@class="navbar-brand"]/@href'), [reverse("home")])
        self.assertTrue(shell.xpath('.//button[@data-bs-target="#navbarCollapse"][@aria-controls="navbarCollapse"]'))
        self.assertTrue(shell.xpath('.//div[@id="navbarCollapse"]'))
        self.assertEqual(shell.xpath('.//a[normalize-space(.)="Log In"]/@href'), [reverse("login")])
        self.assertTrue(shell.xpath('.//form[@action=$url][@method="post"]', url=reverse("set_language")))
        self.assertFalse(shell.xpath(".//form[@action=$url]", url=reverse("logout")))
        self.assertEqual(
            document.xpath('//link[@href="/static/crud_views_experimental/navigation/navigation.css"]/@href'),
            ["/static/crud_views_experimental/navigation/navigation.css"],
        )
        self.assertFalse(document.xpath('//script[contains(@src,"experimental/navigation/tree.js")]'))
        self.assertTrue(document.xpath('//script[contains(@src,"bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js")]'))

    def test_navigation_authenticated_shell_keeps_real_csrf_logout(self):
        from django import VERSION
        from django.test import Client
        from lxml import html

        actor = get_user_model().objects.create_user(username="shell-reader")
        client = Client(enforce_csrf_checks=True)
        client.force_login(actor)
        page = client.get(reverse("home"))
        shell = html.fromstring(page.content).xpath('//nav[contains(@class,"navbar-expand-xl")]')[0]
        self.assertTrue(shell.xpath('.//span[normalize-space(.)="shell-reader"]'))
        forms = shell.xpath('.//form[@action=$url][@method="post"]', url=reverse("logout"))
        self.assertEqual(len(forms), 1)
        token = forms[0].xpath('.//input[@name="csrfmiddlewaretoken"]/@value')
        self.assertEqual(len(token), 1)
        self.assertEqual(client.post(reverse("logout")).status_code, 403)
        self.assertIn("_auth_user_id", client.session)
        self.assertEqual(client.post(reverse("logout"), {"csrfmiddlewaretoken": token[0]}).status_code, 302)
        self.assertNotIn("_auth_user_id", client.session)
        # Django 4.2 still allows GET logout; exercise POST before that legacy path.
        self.assertEqual(client.get(reverse("logout")).status_code, 302 if VERSION < (5, 0) else 405)

    def test_navigation_config_uses_lazy_named_main_declaration(self):
        from django.conf import settings

        self.assertEqual(settings.CRUD_VIEWS_NAVS["main"], "project.navigation.main_navigation")


class FeatureGroupsTest(SimpleTestCase):
    def test_every_feature_has_a_known_group_and_no_group_is_empty(self):
        from project.features import GROUPS, feature_groups

        keys = [group.key for group in GROUPS]
        self.assertEqual(keys, ["basics", "forms", "ui", "extensions", "experimental"])
        for feature in FEATURES:
            self.assertIn(feature.group, keys, feature.app)
        for group, features in feature_groups():
            self.assertTrue(features, f"group {group.key} is empty")

    def test_grouping_matches_spec(self):
        from project.features import feature_groups

        grouped = {group.key: [f.app for f in features] for group, features in feature_groups()}
        self.assertEqual(
            grouped,
            {
                "basics": ["library", "card_view", "nested", "resources", "delete_demo"],
                "forms": [
                    "formsets",
                    "queryset_conditional",
                    "conditional",
                    "formsets_conditional",
                    "custom_form",
                    "bulk_selection",
                ],
                "ui": [
                    "breadcrumbs",
                    "context_buttons",
                    "action_menus",
                    "label_modes",
                    "flash_messages",
                    "disabled_actions",
                    "theming",
                    "navbar_demo",
                ],
                "extensions": ["workflow", "polymorphic_demo", "guardian_demo", "object_detail"],
                "experimental": ["navigation_demo"],
            },
        )

    def test_unknown_group_raises(self):
        import dataclasses
        from unittest import mock

        from project.features import feature_groups

        bad = dataclasses.replace(FEATURES[0], group="nope")
        with (
            mock.patch("project.features.FEATURES", [*FEATURES, bad]),
            self.assertRaisesRegex(ValueError, "'library'.*'nope'"),
        ):
            feature_groups()


ICON_TAG = re.compile(r'<i class="fa[^"]*"[^>]*>')


def navbar_html(resp) -> str:
    """Only the top navbar: the breadcrumb is another <nav>, and some pages add their own dropdowns."""
    from lxml import html

    shell = html.fromstring(resp.content).xpath('//nav[contains(@class,"navbar-expand-xl")]')[0]
    return html.tostring(shell, encoding="unicode")


def nav_group_ids(markup):
    from lxml import html

    return html.fromstring(markup).xpath(
        '//nav[@data-cv-experimental-navigation="top"]/ul/li[button[@data-bs-toggle="dropdown"]]'
        "/@data-cv-experimental-node"
    )


def active_nav_groups(markup):
    from lxml import html

    return html.fromstring(markup).xpath(
        '//nav[@data-cv-experimental-navigation="top"]/ul/li'
        '[button[contains(@class,"text-decoration-underline") or contains(@class,"active")]]'
        "/@data-cv-experimental-node"
    )


def active_nav_items(markup):
    from lxml import html

    return html.fromstring(markup).xpath(
        '//nav[@data-cv-experimental-navigation="top"]//a'
        '[contains(@class,"text-decoration-underline") or contains(@class,"active")]/@href'
    )


class NavGroupsTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = get_user_model().objects.create_superuser(username="nav-admin", password="pw")

    def test_five_group_dropdowns_on_home_and_feature_page(self):
        self.client.force_login(self.admin)
        nav = navbar_html(self.client.get(reverse("home")))
        self.assertEqual(nav_group_ids(nav), ["basics", "forms", "ui", "extensions", "experimental"])
        self.client.force_login(self.admin)
        nav = navbar_html(self.client.get(reverse("author-list")))
        self.assertEqual(nav_group_ids(nav), ["basics", "forms", "ui", "extensions", "experimental"])

    def test_group_toggles_are_buttons(self):
        # a real <button>, not <a role="button">: keyboard accessible without extra handlers (Sonar Web:S6819)
        from lxml import html

        self.client.force_login(self.admin)
        nav = navbar_html(self.client.get(reverse("home")))
        for key in ("basics", "forms", "ui", "extensions", "experimental"):
            toggles = html.fromstring(nav).xpath(
                '//li[@data-cv-experimental-node=$key]/button[@type="button"][@data-bs-toggle="dropdown"]', key=key
            )
            self.assertEqual(len(toggles), 1)
        self.assertNotIn('role="button"', nav)

    def test_experimental_group_closed_toggle_and_open_dropdown_share_active_style(self):
        from lxml import html

        self.client.force_login(self.admin)
        nav = html.fromstring(navbar_html(self.client.get(reverse("questionnaire_answer-list"))))
        (group,) = nav.xpath('//li[@data-cv-experimental-node="experimental"]')
        (toggle,) = group.xpath("./button")
        self.assertIn("active", toggle.get("class").split())
        self.assertNotIn("text-decoration-underline", toggle.get("class").split())
        self.assertEqual(toggle.get("aria-expanded"), "false")
        self.assertIsNone(toggle.get("aria-current"))
        self.assertIn("Current section", toggle.text_content())
        (link,) = group.xpath("./ul/li/a")
        self.assertEqual(link.get("href"), "/experimental-navigation/questionnaire_answer/")
        self.assertTrue({"dropdown-item", "active"} <= set(link.get("class").split()))
        self.assertEqual(link.get("aria-current"), "page")

    def test_nav_links_every_feature(self):
        self.client.force_login(self.admin)
        nav = navbar_html(self.client.get(reverse("home")))
        for feature in FEATURES:
            self.assertIn(f'href="{reverse(feature.url_name)}"', nav, feature.app)
        from lxml import html

        checklist_link = html.fromstring(nav).xpath("//a[@href=$url]", url=reverse("checklist-list"))
        self.assertEqual(len(checklist_link), 1)
        self.assertEqual(checklist_link[0].text_content().strip(), "Formsets Compact Checklist")
        dropdown = checklist_link[0].getparent().getparent()
        self.assertEqual(dropdown.getparent().get("data-cv-experimental-node"), "forms")
        self.assertEqual(dropdown.get("aria-labelledby"), dropdown.getparent().xpath("./button/@id")[0])

    def test_feature_page_marks_its_group_active(self):
        self.client.force_login(self.admin)
        for feature in FEATURES:
            with self.subTest(app=feature.app):
                nav = navbar_html(self.client.get(reverse(feature.url_name)))
                self.assertEqual(active_nav_groups(nav), [] if feature.app == "theming" else [feature.group])
                self.assertEqual(nav.count('aria-current="true"'), 0)
                self.assertEqual(active_nav_items(nav), [reverse(feature.url_name)])
                self.assertEqual(nav.count('aria-current="page"'), 1)

    def test_non_landing_page_marks_its_group_active(self):
        self.client.force_login(self.admin)
        nav = navbar_html(self.client.get(reverse("author-create")))
        self.assertEqual(active_nav_groups(nav), ["basics"])
        self.assertEqual(active_nav_items(nav), [reverse("author-list")])
        self.assertNotIn('aria-current="page"', nav)
        self.assertIn("Current section", nav)

    def test_nav_icons_hidden_from_screen_readers(self):
        nav = navbar_html(self.client.get(reverse("home")))
        # only the feature-group menus: the language selector after them is the package's template
        groups = nav[nav.index('<ul class="navbar-nav') : nav.index('<div class="me-3">')]
        icons = ICON_TAG.findall(groups)
        self.assertTrue(icons)
        for icon in icons:
            self.assertIn('aria-hidden="true"', icon)

    def test_home_and_login_have_no_active_group(self):
        for name in ("home", "login"):
            with self.subTest(page=name):
                nav = navbar_html(self.client.get(reverse(name)))
                self.assertEqual(active_nav_groups(nav), [])
                self.assertNotIn('aria-current="true"', nav)
                self.assertNotIn('aria-current="page"', nav)
                self.assertEqual(active_nav_items(nav), [])

    def test_tag_without_view_in_context(self):
        from project.templatetags.example_tags import get_feature_groups

        result = get_feature_groups({})
        self.assertIsNone(result["active_group"])
        self.assertIsNone(result["active_app"])
        self.assertEqual(
            [group.key for group, _ in result["groups"]], ["basics", "forms", "ui", "extensions", "experimental"]
        )

    def test_no_badges_rendered(self):
        for url in (reverse("home"), reverse("chore-list")):
            self.assertNotIn('class="badge text-bg-success', self.client.get(url).content.decode())

    def test_empty_group_not_rendered_in_nav(self):
        from unittest import mock

        from project.features import GROUPS, FeatureGroup

        empty = FeatureGroup(key="empty", title="Empty", icon="fa-solid fa-ban")
        self.client.force_login(self.admin)
        with mock.patch("project.features.GROUPS", [*GROUPS, empty]):
            nav = navbar_html(self.client.get(reverse("home")))
        self.assertNotIn('data-cv-experimental-node="empty"', nav)
        self.assertEqual(len(nav_group_ids(nav)), 5)


class HomeGroupsTest(TestCase):
    def test_home_has_a_heading_per_group_in_order(self):
        from project.features import GROUPS

        body = self.client.get(reverse("home")).content.decode()
        positions = [body.index(f'id="group-{group.key}"') for group in GROUPS]
        self.assertEqual(positions, sorted(positions))

    def test_cards_sit_under_their_group_heading(self):
        from project.features import feature_groups

        body = self.client.get(reverse("home")).content.decode()
        # everything after the first heading, cut into one chunk per group (the navbar sits before it)
        sections = dict(chunk.split('"', 1) for chunk in body.split('<h2 id="group-')[1:])
        for group, features in feature_groups():
            for feature in features:
                card_link = f'href="{reverse(feature.url_name)}">Open</a>'
                self.assertIn(card_link, sections[group.key], feature.app)
                for other, section in sections.items():
                    if other != group.key:
                        self.assertNotIn(card_link, section, f"{feature.app} also under {other}")

    def test_home_icons_hidden_from_screen_readers(self):
        body = self.client.get(reverse("home")).content.decode()
        icons = ICON_TAG.findall(body[body.index('<main class="container">') :])
        self.assertTrue(icons)
        for icon in icons:
            self.assertIn('aria-hidden="true"', icon)

    def test_empty_group_has_no_heading(self):
        from unittest import mock

        from project.features import GROUPS, FeatureGroup

        empty = FeatureGroup(key="empty", title="Empty", icon="fa-solid fa-ban")
        with mock.patch("project.features.GROUPS", [*GROUPS, empty]):
            resp = self.client.get(reverse("home"))
        self.assertNotContains(resp, 'id="group-empty"')

    def test_group_titles_translated_de(self):
        resp = self.client.get(reverse("home"), HTTP_ACCEPT_LANGUAGE="de")
        for title in ("Grundlagen", "Formulare", "Oberfläche", "Erweiterungen"):
            self.assertContains(resp, title)
