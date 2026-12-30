from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import translation
from lxml import html as lxml_html
from project.seeding import grant_model_perms

from disabled_actions.models import Ticket
from disabled_actions.seed import TICKETS
from disabled_actions.views import TicketDuplicateView


class DisabledActionsTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username="disabled-actions-test", password="pw")
        grant_model_perms(cls.user, Ticket)
        cls.locked = Ticket.objects.create(title="Frozen ticket", locked=True)
        cls.open = Ticket.objects.create(title="Open ticket", locked=False)

    def setUp(self):
        self.client.force_login(self.user)

    def page(self, url):
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        return lxml_html.fromstring(resp.content)

    def row(self, ticket):
        (row,) = self.page(reverse("lockable_ticket-list")).xpath(f"//tr[td[normalize-space()='{ticket.title}']]")
        (fieldset,) = row.xpath(".//fieldset[@cv-list-container]")
        return fieldset

    def toolbar(self, ticket):
        url = reverse("lockable_ticket-detail", kwargs={"pk": ticket.pk})
        return self.page(url).xpath("//fieldset[@cv-context-container]")[0]

    @staticmethod
    def buttons(container, key):
        return container.xpath(f'.//*[@cv-key="{key}"]')

    def url(self, key, ticket):
        return reverse(f"lockable_ticket-{key}", kwargs={"pk": ticket.pk})


class LockedTicketTest(DisabledActionsTestCase):
    def assert_update_disabled_and_delete_hidden(self, container):
        (update,) = self.buttons(container, "update")
        self.assertIsNotNone(update.get("disabled"))
        self.assertEqual(update.get("data-cv-disabled"), "state")  # not "permission": the user may change
        self.assertIsNone(update.get("href"))
        self.assertEqual(self.buttons(container, "delete"), [])

    def test_list_row_disables_update_and_hides_delete(self):
        self.assert_update_disabled_and_delete_hidden(self.row(self.locked))

    def test_detail_toolbar_disables_update_and_hides_delete(self):
        self.assert_update_disabled_and_delete_hidden(self.toolbar(self.locked))

    def test_lock_toggle_stays_usable(self):
        (lock,) = self.buttons(self.row(self.locked), "lock")
        self.assertIsNone(lock.get("disabled"))

    # action_enabled.md "Enforcement Points": has_permission() returns False -> PermissionDenied (403)
    def test_update_get_and_post_are_refused(self):
        self.assertEqual(self.client.get(self.url("update", self.locked)).status_code, 403)
        resp = self.client.post(self.url("update", self.locked), {"title": "Thawed", "locked": ""})
        self.assertEqual(resp.status_code, 403)
        self.locked.refresh_from_db()
        self.assertEqual(self.locked.title, "Frozen ticket")

    def test_delete_get_and_post_are_refused(self):
        self.assertEqual(self.client.get(self.url("delete", self.locked)).status_code, 403)
        self.assertEqual(self.client.post(self.url("delete", self.locked)).status_code, 403)
        self.assertTrue(Ticket.objects.filter(pk=self.locked.pk).exists())


class OpenTicketTest(DisabledActionsTestCase):
    def assert_update_and_delete_enabled(self, container):
        for key in ("update", "delete"):
            with self.subTest(key=key):
                (button,) = self.buttons(container, key)
                self.assertIsNone(button.get("disabled"))
                self.assertEqual(button.get("href").split("?")[0], self.url(key, self.open))  # + cancel origin query

    def test_list_row_shows_update_and_delete(self):
        self.assert_update_and_delete_enabled(self.row(self.open))

    def test_detail_toolbar_shows_update_and_delete(self):
        self.assert_update_and_delete_enabled(self.toolbar(self.open))

    def test_update_page_renders(self):
        self.assertEqual(self.client.get(self.url("update", self.open)).status_code, 200)


class LockToggleTest(DisabledActionsTestCase):
    def test_lock_toggles_and_flips_the_buttons(self):
        resp = self.client.post(self.url("lock", self.open))
        self.assertEqual(resp.status_code, 302)
        self.open.refresh_from_db()
        self.assertTrue(self.open.locked)
        self.assertEqual(self.client.get(self.url("update", self.open)).status_code, 403)

        self.client.post(self.url("lock", self.open))
        self.open.refresh_from_db()
        self.assertFalse(self.open.locked)
        self.assertEqual(self.client.get(self.url("update", self.open)).status_code, 200)


class SeedTest(TestCase):
    def test_seed_is_idempotent_and_has_both_states(self):
        call_command("seed")
        call_command("seed")
        self.assertTrue(Ticket.objects.filter(locked=True).exists())
        self.assertTrue(Ticket.objects.filter(locked=False).exists())
        self.assertEqual(Ticket.objects.filter(title=Ticket.objects.first().title).count(), 1)

    def test_seed_grants_charlie_view_only(self):
        call_command("seed")
        call_command("seed")
        content_type = ContentType.objects.get_for_model(Ticket)

        def codenames(username):
            user = get_user_model().objects.get(username=username)
            return set(user.user_permissions.filter(content_type=content_type).values_list("codename", flat=True))

        # the seed only adds grants: charlie has no other grant on Ticket in the demo database, nor in this one
        self.assertEqual(codenames("charlie"), {"view_ticket"})
        for username in ("alice", "bob"):
            with self.subTest(username=username):
                self.assertEqual(codenames(username), {"view_ticket", "add_ticket", "change_ticket", "delete_ticket"})
        for title, _locked in TICKETS:
            with self.subTest(title=title):
                self.assertEqual(Ticket.objects.filter(title=title).count(), 1)


class ViewOnlyUserTest(DisabledActionsTestCase):
    """The view permission only: Update says "disable" and shows greyed out, Duplicate hides a permission refusal."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.viewer = get_user_model().objects.create_user(username="disabled-actions-viewer", password="pw")
        grant_model_perms(cls.viewer, Ticket, actions=("view",))

    def setUp(self):
        super().setUp()  # logs the user with all permissions in, so the view-only login comes after it
        self.client.force_login(self.viewer)

    def assert_update_disabled_and_duplicate_hidden(self, container):
        (update,) = self.buttons(container, "update")
        self.assertIsNotNone(update.get("disabled"))
        self.assertEqual(update.get("data-cv-disabled"), "permission")
        self.assertIsNone(update.get("href"))
        self.assertEqual(self.buttons(container, "duplicate"), [])

    # On the locked ticket permission and state both refuse. The permission is decided first, so Update keeps
    # "permission" and Duplicate stays hidden; it is not shown disabled for state.
    def test_list_rows_disable_update_and_hide_duplicate(self):
        for ticket in (self.open, self.locked):
            with self.subTest(ticket=ticket.title):
                self.assert_update_disabled_and_duplicate_hidden(self.row(ticket))

    def test_detail_toolbars_disable_update_and_hide_duplicate(self):
        for ticket in (self.open, self.locked):
            with self.subTest(ticket=ticket.title):
                self.assert_update_disabled_and_duplicate_hidden(self.toolbar(ticket))

    def test_no_page_renders_a_duplicate_url(self):
        # no hidden form and no link is left either
        for page in (reverse("lockable_ticket-list"), self.url("detail", self.open), self.url("detail", self.locked)):
            resp = self.client.get(page)
            self.assertEqual(resp.status_code, 200)
            for ticket in (self.open, self.locked):
                with self.subTest(page=page, ticket=ticket.title):
                    self.assertNotIn(self.url("duplicate", ticket), resp.content.decode())

    # has_permission() refuses before Django's dispatch looks the method up: 403 for GET too, never 405
    def test_duplicate_get_and_post_are_refused(self):
        count = Ticket.objects.count()
        self.assertEqual(self.client.post(self.url("duplicate", self.open)).status_code, 403)
        self.assertEqual(self.client.get(self.url("duplicate", self.open)).status_code, 403)
        self.assertEqual(Ticket.objects.count(), count)


class DuplicateTest(DisabledActionsTestCase):
    """All four permissions: Duplicate shows disabled for state on a locked ticket and works on an open one."""

    def test_duplicate_sits_between_update_and_lock(self):
        for container in (self.row(self.open), self.toolbar(self.open)):
            keys = [element.get("cv-key") for element in container.xpath(".//*[@cv-key]")]
            self.assertEqual(keys[keys.index("update") : keys.index("lock") + 1], ["update", "duplicate", "lock"])

    def assert_duplicate_disabled_for_state(self, container):
        (duplicate,) = self.buttons(container, "duplicate")
        self.assertIsNotNone(duplicate.get("disabled"))
        self.assertEqual(duplicate.get("data-cv-disabled"), "state")  # not "permission": the user may add
        # Duplicate is a POST action, so a missing href proves nothing: a usable control would name a form
        self.assertIsNone(duplicate.get("data-cv-action"))
        self.assertIsNone(duplicate.get("data-cv-target"))

    def test_list_row_disables_duplicate_on_locked_ticket(self):
        self.assert_duplicate_disabled_for_state(self.row(self.locked))

    def test_detail_toolbar_disables_duplicate_on_locked_ticket(self):
        self.assert_duplicate_disabled_for_state(self.toolbar(self.locked))

    def test_locked_ticket_renders_no_duplicate_url(self):
        # rules out a form with that action; the row still holds the form of the usable Lock action
        for page in (reverse("lockable_ticket-list"), self.url("detail", self.locked)):
            with self.subTest(page=page):
                resp = self.client.get(page)
                self.assertEqual(resp.status_code, 200)
                self.assertNotIn(self.url("duplicate", self.locked), resp.content.decode())

    def test_duplicate_get_and_post_are_refused_on_locked_ticket(self):
        count = Ticket.objects.count()
        self.assertEqual(self.client.post(self.url("duplicate", self.locked)).status_code, 403)
        self.assertEqual(self.client.get(self.url("duplicate", self.locked)).status_code, 403)
        self.assertEqual(Ticket.objects.count(), count)

    def assert_duplicate_works(self, container):
        (duplicate,) = self.buttons(container, "duplicate")
        self.assertIsNone(duplicate.get("disabled"))
        self.assertEqual(duplicate.get("data-cv-action"), "submit-form")
        target = duplicate.get("data-cv-target")
        self.assertTrue(target)
        # the hidden form is rendered outside the button container, so search the whole document
        forms = container.xpath(f'//form[@id="{target}"]')
        self.assertEqual(len(forms), 1)
        self.assertEqual(forms[0].get("method"), "post")
        action = forms[0].get("action")
        self.assertEqual(action.split("?")[0], self.url("duplicate", self.open))

        known = set(Ticket.objects.values_list("pk", flat=True))
        self.assertEqual(self.client.post(action).status_code, 302)  # the URL the form holds, not a reversed one
        (copy,) = Ticket.objects.exclude(pk__in=known)
        self.assertEqual(copy.title, "Open ticket (copy)")
        self.assertFalse(copy.locked)
        self.open.refresh_from_db()
        self.assertEqual((self.open.title, self.open.locked), ("Open ticket", False))

    def test_list_row_duplicate_works_on_open_ticket(self):
        self.assert_duplicate_works(self.row(self.open))

    def test_detail_toolbar_duplicate_works_on_open_ticket(self):
        self.assert_duplicate_works(self.toolbar(self.open))

    def test_copy_of_a_title_of_100_characters_has_100_characters(self):
        ticket = Ticket.objects.create(title="T" * 100)
        self.assertEqual(self.client.post(self.url("duplicate", ticket)).status_code, 302)
        (copy,) = Ticket.objects.exclude(pk__in=[self.locked.pk, self.open.pk, ticket.pk])
        self.assertEqual(copy.title, "T" * 93 + " (copy)")
        self.assertEqual(len(copy.title), 100)

    def test_copy_of_a_full_length_copy_repeats_the_title(self):
        # the one accepted case: the title has no unique constraint, so this copy is created like any other
        title = "T" * 93 + " (copy)"
        ticket = Ticket.objects.create(title=title)
        count = Ticket.objects.count()
        self.assertEqual(self.client.post(self.url("duplicate", ticket)).status_code, 302)
        self.assertEqual(Ticket.objects.count(), count + 1)
        # two tickets share the title now: read them with the ORM, row() unpacks exactly one table row per title
        self.assertEqual(Ticket.objects.filter(title=title).count(), 2)


class DuplicatePermissionTest(DisabledActionsTestCase):
    """Duplicate asks for add. An action view asks for change by default, so these two users tell them apart."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        users = get_user_model().objects
        cls.changer = users.create_user(username="disabled-actions-changer", password="pw")
        grant_model_perms(cls.changer, Ticket, actions=("view", "change"))
        cls.adder = users.create_user(username="disabled-actions-adder", password="pw")
        grant_model_perms(cls.adder, Ticket, actions=("view", "add"))

    def test_duplicate_asks_for_the_add_permission(self):
        self.assertEqual(TicketDuplicateView.cv_permission, "add")

    def test_view_and_change_without_add_is_refused(self):
        self.client.force_login(self.changer)
        self.assertEqual(self.buttons(self.row(self.open), "duplicate"), [])
        self.assertEqual(self.buttons(self.toolbar(self.open), "duplicate"), [])
        count = Ticket.objects.count()
        self.assertEqual(self.client.post(self.url("duplicate", self.open)).status_code, 403)
        self.assertEqual(Ticket.objects.count(), count)

    def test_view_and_add_without_change_duplicates(self):
        self.client.force_login(self.adder)
        count = Ticket.objects.count()
        self.assertEqual(self.client.post(self.url("duplicate", self.open)).status_code, 302)
        self.assertEqual(Ticket.objects.count(), count + 1)


class DuplicateCatalogTest(TestCase):
    """The German texts of Duplicate, read from the view class and not from literals written here: a msgid in
    views.py that differs from the catalog entry by one quotation mark stays untranslated and fails."""

    @staticmethod
    def text(name, language):
        with translation.override(language):
            return str(getattr(TicketDuplicateView, name))

    def test_labels_are_german(self):
        for name in ("cv_action_label_template_code", "cv_action_short_label_template_code"):
            self.assertEqual(self.text(name, "de"), "Duplizieren", name)

    def test_messages_are_german_and_keep_the_object(self):
        for name in ("cv_message_template_code", "cv_message_template_error_code"):
            msgid, german = self.text(name, "en"), self.text(name, "de")
            self.assertIn("{{ object }}", german, name)
            self.assertNotEqual(german, msgid, name)
