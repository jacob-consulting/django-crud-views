import gettext as gettext_mod
import json
import re
from io import StringIO
from pathlib import Path

import pytest
from django.test import Client

LOCALE_DIR = Path(__file__).resolve().parent / "locale"
LOCALES = ["de"]


@pytest.fixture(autouse=True)
def restore_active_language():
    # LocaleMiddleware activates the client language but does not restore it after a request.
    # Keep real client/session behavior inside each test without leaking it to later modules.
    from django.utils import translation

    with translation.override(translation.get_language()):
        yield


@pytest.mark.django_db
def test_browser_language_default_de():
    client = Client()
    resp = client.get("/", HTTP_ACCEPT_LANGUAGE="de")
    assert resp.status_code == 200
    assert '<html lang="de"' in resp.content.decode()


@pytest.mark.django_db
def test_set_language_switches_and_persists():
    client = Client()
    resp = client.post("/i18n/setlang/", {"language": "de", "next": "/"}, follow=True)
    assert resp.status_code == 200
    assert '<html lang="de"' in resp.content.decode()


@pytest.mark.django_db
def test_selector_present_in_nav():
    resp = Client().get("/")
    body = resp.content.decode()
    assert 'name="language"' in body  # selector form field rendered


@pytest.mark.django_db
def test_nav_logout_translated_de(client, django_user_model):
    user = django_user_model.objects.create_user("u", password="p")
    client.force_login(user)
    resp = client.get("/", HTTP_ACCEPT_LANGUAGE="de")
    assert "Abmelden" in resp.content.decode()  # "Log Out" -> German


# NOTE: mirrors tests/test1/test_i18n.py's package-catalog guards, applied to the
# example app's own locale/ catalogs (#88 final review, Task 9).
def test_no_empty_or_fuzzy_msgstr():
    polib = pytest.importorskip("polib")  # pip/uv add polib to the dev deps if missing
    for loc in LOCALES:
        po = polib.pofile(str(LOCALE_DIR / loc / "LC_MESSAGES" / "django.po"))
        # polib .translated() correctly handles plurals (msgstr[0..n]) and multi-line strings:
        untranslated = [e.msgid for e in po if not e.obsolete and not e.translated()]
        assert not untranslated, f"{loc}: untranslated {untranslated}"
        fuzzy = [e.msgid for e in po if "fuzzy" in e.flags]
        assert not fuzzy, f"{loc}: fuzzy entries render as English: {fuzzy}"


def test_mo_files_load():
    for loc in LOCALES:
        mo = LOCALE_DIR / loc / "LC_MESSAGES" / "django.mo"
        assert mo.exists(), f"missing {mo}"
        with mo.open("rb") as fh:
            gettext_mod.GNUTranslations(fh)  # raises if corrupt


# Demo apps translate everything shown in their UI (models -> table headers, form and filter
# labels; choices; buttons; messages). About/Look-at panels and seed data stay English.
EXAMPLE_APPS = [
    "library",
    "nested",
    "formsets",
    "workflow",
    "polymorphic_demo",
    "guardian_demo",
    "resources",
    "object_detail",
    "breadcrumbs",
    "conditional",
    "formsets_conditional",
    "delete_demo",
    "custom_form",
    "bulk_selection",
    "label_modes",
    "flash_messages",
    "disabled_actions",
    "theming",
    "navigation_demo",
]


def _example_models():
    from django.apps import apps

    for label in EXAMPLE_APPS:
        yield from apps.get_app_config(label).get_models()


# fields contributed by third-party abstract bases, never rendered by the demos
THIRD_PARTY_FIELDS = {"polymorphic_ctype"}


def test_example_models_mark_names_for_translation():
    from django.utils.functional import Promise

    missing = []
    for model in _example_models():
        opts = model._meta
        for attr in ("verbose_name", "verbose_name_plural"):
            if not isinstance(opts.original_attrs.get(attr), Promise):
                missing.append(f"{opts.label}.Meta.{attr}")
        for field in opts.get_fields(include_parents=False):
            if field.auto_created or not field.concrete or field.name in THIRD_PARTY_FIELDS:
                continue
            if not isinstance(field._verbose_name, Promise):
                missing.append(f"{opts.label}.{field.name}")
    assert not missing, f"not marked with gettext_lazy: {missing}"


def test_example_choices_mark_labels_for_translation():
    from django.utils.functional import Promise

    missing = []
    for model in _example_models():
        for field in model._meta.get_fields(include_parents=False):
            for value, label in getattr(field, "flatchoices", None) or []:
                if not isinstance(label, Promise):
                    missing.append(f"{model._meta.label}.{field.name}={value}")
    assert not missing, f"choice labels not marked with gettext_lazy: {missing}"


@pytest.mark.django_db
def test_demo_pages_render_german(client, django_user_model):
    from library.models import Author

    Author.objects.create(first_name="Ursula", last_name="Le Guin")
    client.force_login(django_user_model.objects.create_superuser("admin-de", password="p"))

    html = client.get("/library/author/", HTTP_ACCEPT_LANGUAGE="de").content.decode()
    assert "Vorname" in html
    assert "Nachname" in html
    assert "First name" not in html

    # the package's lazy "Save" default (no English override in the examples); Django admin's de
    # catalog wins over crud_views' and renders "Sichern"
    html = client.get("/library/author/create/", HTTP_ACCEPT_LANGUAGE="de").content.decode()
    assert 'value="Sichern"' in html


def test_bulk_selection_msgids_are_translated():
    import polib

    msgids = [
        "document",
        "documents",
        "title",
        "status",
        "locked",
        "owner",
        "Owner",
        "Draft",
        "Published",
        "Archived",
        "Delete selected documents",
        "Delete",
        "Archive selected documents",
        "Archive",
        "Assign owner to selected documents",
        "Assign owner",
        "Assign",
        "Locked documents cannot be deleted.",
        "Locked documents cannot be archived.",
        "Only drafts can be archived.",
        "Locked documents cannot be reassigned.",
    ]
    catalog = polib.pofile(str(LOCALE_DIR / "de" / "LC_MESSAGES" / "django.po"))
    for msgid in msgids:
        entry = catalog.find(msgid)
        assert entry is not None, f"missing German entry: {msgid}"
        assert entry.translated(), msgid
        assert "fuzzy" not in entry.flags, msgid
    for singular, plural in (
        ("%(count)s document deleted.", "%(count)s documents deleted."),
        ("%(count)s document archived.", "%(count)s documents archived."),
        ("Owner assigned to %(count)s document.", "Owner assigned to %(count)s documents."),
    ):
        entry = catalog.find(singular)
        assert entry is not None
        assert entry.msgid_plural == plural
        assert entry.translated()
        assert "fuzzy" not in entry.flags
        assert set(entry.msgstr_plural) == {0, 1}
        assert all("%(count)s" in message for message in entry.msgstr_plural.values())


@pytest.mark.django_db
def test_bulk_selection_pages_render_german(client, django_user_model):
    from bulk_selection.models import Document
    from django.urls import reverse
    from lxml import html

    first = Document.objects.create(title="First draft")
    second = Document.objects.create(title="Second draft")
    locked = Document.objects.create(title="Locked draft", is_locked=True)
    client.force_login(django_user_model.objects.create_superuser("bulk-admin-de", password="p"))

    response = client.get(reverse("bulk_document-list"), HTTP_ACCEPT_LANGUAGE="de")
    assert response.status_code == 200
    tree = html.fromstring(response.content)
    destinations = {}
    for key, label in (("bulk_delete", "Löschen"), ("archive", "Archivieren"), ("assign_owner", "Eigentümer zuweisen")):
        button = tree.xpath(f'//*[@data-cv-bulk-action="{key}"]')[0]
        assert button.text_content().strip() == label
        destinations[key] = button.attrib["formaction"]

    response = client.post(
        destinations["archive"],
        {"cv_bulk_stage": "review", "cv_bulk_ids": [first.pk, locked.pk]},
        HTTP_ACCEPT_LANGUAGE="de",
    )
    assert response.status_code == 200
    assert "Gesperrte Dokumente können nicht archiviert werden." in response.content.decode()
    assert Document.objects.filter(status="draft").count() == 3

    response = client.post(
        destinations["archive"],
        {"cv_bulk_stage": "review", "cv_bulk_ids": [first.pk, second.pk]},
        follow=True,
        HTTP_ACCEPT_LANGUAGE="de",
    )
    assert response.status_code == 200
    assert response.redirect_chain
    assert "2 Dokumente archiviert." in response.content.decode()
    assert Document.objects.filter(status="archived").count() == 2


@pytest.mark.django_db
@pytest.mark.parametrize("language", ["en", "de"])
@pytest.mark.parametrize("count", [1, 2])
@pytest.mark.parametrize(
    "action, english, german",
    [
        (
            "bulk_delete",
            ("1 document deleted.", "2 documents deleted."),
            ("1 Dokument gelöscht.", "2 Dokumente gelöscht."),
        ),
        (
            "archive",
            ("1 document archived.", "2 documents archived."),
            ("1 Dokument archiviert.", "2 Dokumente archiviert."),
        ),
        (
            "assign_owner",
            ("Owner assigned to 1 document.", "Owner assigned to 2 documents."),
            ("Eigentümer 1 Dokument zugewiesen.", "Eigentümer 2 Dokumenten zugewiesen."),
        ),
    ],
)
def test_bulk_success_counts_only_eligible_documents(
    client, django_user_model, language, count, action, english, german
):
    from bulk_selection.models import Document
    from django.contrib.messages import get_messages
    from django.urls import reverse
    from lxml import html

    client.force_login(django_user_model.objects.create_superuser("bulk-admin", password="p"))
    owner = django_user_model.objects.create_user("owner")
    selected = [Document.objects.create(title=f"Draft {index}").pk for index in range(count)]
    locked = Document.objects.create(title="Locked draft", is_locked=True)
    destination = reverse(f"bulk_document-{action}")
    review = client.post(
        destination,
        {"cv_bulk_stage": "review", "cv_bulk_ids": [*selected, locked.pk]},
        HTTP_ACCEPT_LANGUAGE=language,
    )
    assert review.status_code == 200
    assert not list(get_messages(review.wsgi_request))
    tree = html.fromstring(review.content)
    data = {
        name: tree.xpath(f'//form//input[@name="{name}"]/@value')
        for name in ("cv_bulk_stage", "cv_bulk_ids", "cv_bulk_blocked_ids")
    }
    response = client.post(destination, {**data, "owner": owner.pk}, HTTP_ACCEPT_LANGUAGE=language)
    assert response.status_code == 302
    expected = (german if language == "de" else english)[count - 1]
    assert [str(message) for message in get_messages(response.wsgi_request)] == [expected]
    locked.refresh_from_db()
    assert locked.status == "draft"
    assert locked.owner is None


def test_example_table_columns_mark_headers_for_translation():
    # explicit column verbose_names bypass the model's (translated) field names
    import importlib
    import inspect

    import django_tables2 as tables
    from django.utils.functional import Promise

    missing = []
    for label in EXAMPLE_APPS:
        module = importlib.import_module(f"{label}.views")
        for name, cls in inspect.getmembers(module, inspect.isclass):
            if not issubclass(cls, tables.Table) or cls.__module__ != module.__name__:
                continue
            for col_name, column in cls.base_columns.items():
                header = column.verbose_name
                if header is not None and not isinstance(header, Promise):
                    missing.append(f"{label}.{name}.{col_name}={header!r}")
    assert not missing, f"table headers not marked with gettext_lazy: {missing}"


@pytest.mark.django_db
def test_demo_chrome_renders_german(client, settings):
    # demo banner, home-page user hint, footer and the rate-limit page
    from django.contrib.auth.models import AnonymousUser
    from django.template.loader import render_to_string
    from django.test import RequestFactory
    from django.utils import translation

    settings.DEMO_MODE = True
    html = client.get("/", HTTP_ACCEPT_LANGUAGE="de").content.decode()
    assert "Öffentliche Demo" in html
    assert "Demo-Benutzer" in html
    assert "Live-Demo" in html
    assert "Doku" in html

    request = RequestFactory().get("/")
    request.user = AnonymousUser()
    assert getattr(request, "resolver_match", None) is None
    with translation.override("de"):
        html = render_to_string("project/429.html", request=request)
    assert "Zu viele Änderungen" in html
    assert getattr(request, "resolver_match", None) is None


def test_navigation_demo_models_are_in_translation_guard():
    models = {model.__name__ for model in _example_models() if model._meta.app_label == "navigation_demo"}
    assert models == {"PageDefinition", "QuestionDefinition", "QuestionnaireAnswer", "PageAnswer", "QuestionAnswer"}


NAVIGATION_MESSAGES = {
    "Open flat detail": (
        "Flache Detailansicht öffnen",
        ["navigation_demo/templates/navigation_demo/crud_base.html"],
    ),
    "Compare the nested and flat routes: open the same answer using only its primary key.": (
        "Vergleichen Sie die verschachtelte und die flache Route: "
        "Öffnen Sie dieselbe Antwort nur mit ihrem Primärschlüssel.",
        ["navigation_demo/templates/navigation_demo/crud_base.html"],
    ),
    "Main navigation": ("Hauptnavigation", ["project/navigation.py"]),
    "title": ("Titel", ["navigation_demo/models.py"]),
    "position": ("Position", ["navigation_demo/models.py"]),
    "page": ("Seite", ["navigation_demo/models.py"]),
    "label": ("Bezeichnung", ["navigation_demo/models.py"]),
    "question": ("Frage", ["navigation_demo/models.py"]),
    "answer": ("Antwort", ["navigation_demo/models.py"]),
    "answered": ("beantwortet", ["navigation_demo/models.py"]),
    "page definition": ("Seitendefinition", ["navigation_demo/models.py"]),
    "page definitions": ("Seitendefinitionen", ["navigation_demo/models.py"]),
    "question definition": ("Fragendefinition", ["navigation_demo/models.py"]),
    "question definitions": ("Fragendefinitionen", ["navigation_demo/models.py"]),
    "questionnaire answer": ("Fragebogenantwort", ["navigation_demo/models.py"]),
    "questionnaire answers": ("Fragebogenantworten", ["navigation_demo/models.py"]),
    "page answer": ("Seitenantwort", ["navigation_demo/models.py"]),
    "page answers": ("Seitenantworten", ["navigation_demo/models.py"]),
    "question answer": ("Fragenantwort", ["navigation_demo/models.py"]),
    "question answers": ("Fragenantworten", ["navigation_demo/models.py"]),
    "Questionnaire answer": ("Fragebogenantwort", ["navigation_demo/views.py"]),
    "Page answer": ("Seitenantwort", ["navigation_demo/views.py"]),
    "Question answer": ("Fragenantwort", ["navigation_demo/views.py"]),
    "Review": ("Prüfen", ["navigation_demo/views.py"]),
    "Detail": ("Details", ["navigation_demo/views.py"]),
    "Preview": ("Vorschau", ["navigation_demo/views.py", "navigation_demo/templates/navigation_demo/preview.html"]),
    "Workflow": ("Ablauf", ["navigation_demo/views.py", "navigation_demo/templates/navigation_demo/workflow.html"]),
    "History": ("Verlauf", ["navigation_demo/views.py", "navigation_demo/templates/navigation_demo/history.html"]),
    "Help": ("Hilfe", ["navigation_demo/views.py"]),
    "Help for {{ object.page.title }}": ("Hilfe für {{ object.page.title }}", ["navigation_demo/views.py"]),
    "Help for {{ object.question.label }}": ("Hilfe für {{ object.question.label }}", ["navigation_demo/views.py"]),
    "Questionnaire navigation": ("Fragebogennavigation", ["navigation_demo/templates/navigation_demo/crud_base.html"]),
    "Completed": ("Abgeschlossen", ["navigation_demo/templates/navigation_demo/node_content.html"]),
    "In progress": ("In Bearbeitung", ["navigation_demo/templates/navigation_demo/node_content.html"]),
    "%(answered)s of %(total)s answered": (
        "%(answered)s von %(total)s beantwortet",
        ["navigation_demo/templates/navigation_demo/node_content.html"],
    ),
    "Exported navigation nodes:": (
        "Exportierte Navigationseinträge:",
        ["navigation_demo/templates/navigation_demo/crud_base.html"],
    ),
    "This questionnaire has no pages yet.": (
        "Dieser Fragebogen hat noch keine Seiten.",
        ["navigation_demo/templates/navigation_demo/crud_base.html"],
    ),
    "Experimental navigation. APIs may change in minor releases; patch releases preserve compatibility.": (
        "Experimentelle Navigation. APIs können sich in Minor-Releases ändern; Patch-Releases bleiben kompatibel.",
        [
            "navigation_demo/templates/navigation_demo/crud_base.html",
            "navigation_demo/templates/navigation_demo/answer_list.html",
        ],
    ),
    "No questionnaire answers are available. Return to the examples home page.": (
        "Keine Fragebogenantworten vorhanden. Zurück zur Startseite der Beispiele.",
        ["navigation_demo/templates/navigation_demo/answer_list.html"],
    ),
    "Examples home": ("Startseite der Beispiele", ["navigation_demo/templates/navigation_demo/answer_list.html"]),
}

SECTION_PARAGRAPHS = {
    "preview": (
        "Read saved answers together, including unanswered questions.",
        "Lesen Sie gespeicherte Antworten gemeinsam, einschließlich unbeantworteter Fragen.",
    ),
    "workflow": (
        "Explore an illustrative questionnaire workflow.",
        "Erkunden Sie einen beispielhaften Fragebogenablauf.",
    ),
    "history": (
        "Read sample changes illustrating a questionnaire history.",
        "Lesen Sie Beispieländerungen, die einen Fragebogenverlauf veranschaulichen.",
    ),
}
for _msgid, _german in SECTION_PARAGRAPHS.values():
    NAVIGATION_MESSAGES[_msgid] = (_german, ["navigation_demo/views.py"])

SECTION_MESSAGES = {
    "preview": {
        "Not answered": "Nicht beantwortet",
        "No readable questions on this page.": "Keine lesbaren Fragen auf dieser Seite.",
        ("No readable pages are available for this questionnaire."): (
            "Für diesen Fragebogen sind keine lesbaren Seiten verfügbar."
        ),
    },
    "workflow": {
        ("This illustrative workflow shows how a questionnaire could progress. No transitions are performed."): (
            "Dieser beispielhafte Ablauf zeigt, wie ein Fragebogen bearbeitet werden könnte. Es werden "
            "keine Übergänge ausgeführt."
        ),
        ("Draft: save answers while working through the pages."): (
            "Entwurf: Antworten während der Bearbeitung der Seiten speichern."
        ),
        ("Review: read the saved answers together in Preview."): (
            "Prüfung: Die gespeicherten Antworten gemeinsam in der Vorschau lesen."
        ),
        "Complete: confirm the questionnaire is ready.": "Abschluss: Bestätigen, dass der Fragebogen fertig ist.",
    },
    "history": {
        ("These sample changes illustrate a history. They are not recorded events for this questionnaire."): (
            "Diese Beispieländerungen veranschaulichen einen Verlauf. Sie sind keine aufgezeichneten "
            "Ereignisse dieses Fragebogens."
        ),
        "Sample change: a questionnaire was prepared.": "Beispieländerung: Ein Fragebogen wurde vorbereitet.",
        "Sample change: an answer was saved.": "Beispieländerung: Eine Antwort wurde gespeichert.",
        "Sample change: saved answers were reviewed.": "Beispieländerung: Gespeicherte Antworten wurden geprüft.",
    },
    "help": {
        "Can I finish this later?": "Kann ich später weitermachen?",
        (
            "Your saved answers remain available in Preview. If you are currently editing an answer, "
            "close Help and save before leaving."
        ): (
            "Ihre gespeicherten Antworten bleiben in der Vorschau verfügbar. Wenn Sie gerade eine Antwort "
            "bearbeiten, schließen Sie die Hilfe und speichern Sie, bevor Sie die Seite verlassen."
        ),
        "Where can I see all my answers together?": "Wo kann ich alle meine Antworten zusammen sehen?",
        (
            "Open Preview on the questionnaire to read your saved answers together, including questions "
            "you have not answered yet."
        ): (
            "Öffnen Sie die Vorschau des Fragebogens, um Ihre gespeicherten Antworten gemeinsam zu "
            "lesen, einschließlich noch unbeantworteter Fragen."
        ),
    },
}
for _section, _messages in SECTION_MESSAGES.items():
    for _msgid, _german in _messages.items():
        NAVIGATION_MESSAGES[_msgid] = (_german, [f"navigation_demo/templates/navigation_demo/{_section}.html"])


def test_navigation_demo_catalog_entries():
    import polib

    directory = LOCALE_DIR / "de" / "LC_MESSAGES"
    catalog = polib.pofile(str(directory / "django.po"))
    with (directory / "django.mo").open("rb") as stream:
        compiled = gettext_mod.GNUTranslations(stream)
    assert catalog.to_binary() == (directory / "django.mo").read_bytes()
    group = catalog.find("Experimental", msgctxt="feature group")
    assert group is not None
    assert group.msgstr == "Experimentell"
    assert compiled.pgettext("feature group", "Experimental") == "Experimentell"
    for path, line in group.occurrences:
        assert (
            'pgettext_lazy("feature group", "Experimental")'
            in (LOCALE_DIR.parent / path).read_text().splitlines()[int(line) - 1]
        )
    for msgid, (german, paths) in NAVIGATION_MESSAGES.items():
        entry = catalog.find(msgid)
        assert entry is not None, f"missing German navigation entry: {msgid}"
        assert not entry.obsolete
        assert entry.translated()
        assert "fuzzy" not in entry.flags
        assert entry.msgstr == german
        assert sorted(re.findall(r"%\([^)]+\)s", entry.msgstr)) == sorted(re.findall(r"%\([^)]+\)s", msgid))
        assert compiled._catalog[msgid] == german
        for path in paths:
            occurrences = [line for source, line in entry.occurrences if source == path]
            assert occurrences, (msgid, path)
            lines = (LOCALE_DIR.parent / path).read_text().splitlines()
            source_text = re.sub(r"%\(([^)]+)\)s", r"{{ \1 }}", msgid) if path.endswith(".html") else f'_("{msgid}")'
            assert all(source_text in lines[int(line) - 1] for line in occurrences)


@pytest.mark.django_db
@pytest.mark.parametrize("kind", ["owner", "page", "question"])
@pytest.mark.parametrize("key", ["detail", "update", "review"])
def test_navigation_demo_pages_render_german(client, django_user_model, kind, key):
    from django.urls import reverse
    from lxml import html
    from navigation_demo.models import (
        PageAnswer,
        PageDefinition,
        QuestionAnswer,
        QuestionDefinition,
        QuestionnaireAnswer,
    )

    owner = QuestionnaireAnswer.objects.create(title='Prepared answers & <b title="unsafe">scope</b>')
    page = PageAnswer.objects.create(
        questionnaire_answer=owner, page=PageDefinition.objects.create(title="Page <em>one</em>")
    )
    question = QuestionAnswer.objects.create(
        page_answer=page, question=QuestionDefinition.objects.create(page=page.page, label="Unanswered question")
    )
    QuestionAnswer.objects.create(
        page_answer=page,
        question=QuestionDefinition.objects.create(page=page.page, label="Completed question"),
        is_answered=True,
    )
    actor = django_user_model.objects.create_superuser("navigation-admin-de", password="p")
    client.force_login(actor)
    targets = {
        "owner": ("questionnaire_answer", {"pk": owner.pk}),
        "page": ("page_answer", {"questionnaire_answer_pk": owner.pk, "pk": page.pk}),
        "question": (
            "question_answer",
            {"questionnaire_answer_pk": owner.pk, "page_answer_pk": page.pk, "pk": question.pk},
        ),
    }
    viewset, kwargs = targets[kind]
    response = client.get(reverse(f"{viewset}-{key}", kwargs=kwargs), HTTP_ACCEPT_LANGUAGE="de")
    assert response.status_code == 200
    assert response.wsgi_request.user == actor
    assert response.wsgi_request.resolver_match.view_name == f"{viewset}-{key}"
    document = html.fromstring(response.content)
    (main,) = document.xpath('//nav[@data-cv-experimental-navigation="top"]')
    (tree,) = document.xpath('//nav[@data-cv-experimental-navigation="tree"]')
    (owner_header,) = document.xpath('//header[@class="navigation-demo-owner"]')
    assert owner.title in owner_header.text_content()
    assert "Fragebogenantwort" in owner_header.text_content()
    assert "1 von 2 beantwortet" in owner_header.text_content()
    assert owner_header.xpath(".//nav//a/text()") == ["Details", "Vorschau", "Ablauf", "Verlauf"]
    assert not owner_header.xpath(".//b | .//*[@title='unsafe']")
    assert "Fragebogennavigation" in document.xpath("//button[@data-navigation-demo-toggle]")[0].text_content()
    assert main.get("aria-label") == "Hauptnavigation"
    assert tree.get("aria-label") == f"Navigation für {owner.title}"
    assert "Aktueller Bereich" in main.text_content()
    assert tree.text_content().count("1 von 2 beantwortet") == 2
    assert "Abgeschlossen" in tree.text_content()
    assert "In Bearbeitung" in tree.text_content()
    assert not tree.xpath(".//b | .//em | .//*[@title='unsafe']")
    assert owner.title in tree.text_content()
    assert page.page.title in tree.text_content()
    selected = tree.xpath(".//a[@aria-current]")
    assert len(selected) == 1
    is_current_page = key == ("update" if kind == "question" else "detail")
    assert selected[0].get("aria-current") == ("page" if is_current_page else "true")
    assert ("Aktueller Eintrag" in selected[0].text_content()) is not is_current_page
    if kind != "owner":
        assert "Aktueller Bereich" in tree.text_content()
    for button, label in zip(tree.xpath(".//button"), [owner.title, page.page.title], strict=True):
        assert button.get("aria-label") == f"{label} zuklappen"
        assert json.loads(button.get("data-cv-experimental-toggle")) == {
            "expand": f"{label} aufklappen",
            "collapse": f"{label} zuklappen",
        }
    paragraphs = " ".join(document.xpath("//main//p//text()"))
    assert (
        NAVIGATION_MESSAGES[
            "Experimental navigation. APIs may change in minor releases; patch releases preserve compatibility."
        ][0]
        in paragraphs
    )
    assert "Exportierte Navigationseinträge:" in paragraphs
    assert document.xpath('//form[@action=$url]//input[@name="language"]/@value', url=reverse("set_language")) == [
        "en",
        "de",
    ]
    (logout,) = document.xpath("//form[@action=$url]", url=reverse("logout"))
    assert logout.get("method") == "post"
    assert "Abmelden" in logout.text_content()
    assert logout.xpath('.//input[@name="csrfmiddlewaretoken"]/@value')


@pytest.mark.django_db
@pytest.mark.parametrize(
    "kind,key,modal",
    [
        ("owner", "preview", False),
        ("owner", "workflow", False),
        ("owner", "history", False),
        ("page", "help", False),
        ("page", "help", True),
        ("question", "help", False),
        ("question", "help", True),
    ],
)
def test_experimental_sections_and_help_translations(client, django_user_model, kind, key, modal):
    from django.urls import reverse
    from lxml import html
    from navigation_demo.models import (
        PageAnswer,
        PageDefinition,
        QuestionAnswer,
        QuestionDefinition,
        QuestionnaireAnswer,
    )

    owner = QuestionnaireAnswer.objects.create(title='Owner & <b title="unsafe">scope</b>')
    page = PageAnswer.objects.create(
        questionnaire_answer=owner, page=PageDefinition.objects.create(title="Page <em>one</em>")
    )
    question = QuestionAnswer.objects.create(
        page_answer=page,
        question=QuestionDefinition.objects.create(page=page.page, label="Question <script>bad()</script>"),
    )
    QuestionAnswer.objects.create(
        page_answer=page,
        question=QuestionDefinition.objects.create(page=page.page, label="Saved question"),
        answer="Saved <strong>text</strong>",
    )
    client.force_login(django_user_model.objects.create_superuser("sections-de", password="p"))
    targets = {
        "owner": ("questionnaire_answer", {"pk": owner.pk}),
        "page": ("page_answer", {"questionnaire_answer_pk": owner.pk, "pk": page.pk}),
        "question": (
            "question_answer",
            {"questionnaire_answer_pk": owner.pk, "page_answer_pk": page.pk, "pk": question.pk},
        ),
    }
    viewset, kwargs = targets[kind]
    url = reverse(f"{viewset}-{key}", kwargs=kwargs)
    response = client.get(url, HTTP_ACCEPT_LANGUAGE="de", **({"HTTP_X_CV_MODAL": "true"} if modal else {}))
    assert response.status_code == 200
    # Modal fragments have no HTML meta charset; decode using the HTTP response charset.
    document = html.fromstring(response.content.decode(response.charset))
    if kind == "owner":
        (card_header,) = document.cssselect(".navigation-demo-content > .card-header")
        english, german = SECTION_PARAGRAPHS[key]
        assert german in card_header.text_content()
        assert english not in card_header.text_content()
        assert response.context["view"].cv_paragraph == german
    content = document.cssselect(".navigation-demo-help")[0] if key == "help" else document.cssselect(".card-body")[0]
    text = content.text_content()
    if key == "preview":
        assert "Vorschau" in text
        assert "Nicht beantwortet" in text
        assert page.page.title in text
        assert question.question.label in text
        assert "Saved <strong>text</strong>" in text
        assert not content.xpath(".//em | .//script | .//strong")
        question.delete()
        QuestionAnswer.objects.filter(page_answer=page).delete()
        empty_page = html.fromstring(client.get(url, HTTP_ACCEPT_LANGUAGE="de").content)
        assert (
            SECTION_MESSAGES["preview"]["No readable questions on this page."]
            in empty_page.cssselect(".card-body")[0].text_content()
        )
        page.delete()
        empty_owner = html.fromstring(client.get(url, HTTP_ACCEPT_LANGUAGE="de").content)
        assert (
            SECTION_MESSAGES["preview"]["No readable pages are available for this questionnaire."]
            in empty_owner.cssselect(".card-body")[0].text_content()
        )
    else:
        for german in SECTION_MESSAGES[key].values():
            assert german in text
    if key == "help":
        expected = f"Hilfe für {page.page.title if kind == 'page' else question.question.label}"
        heading = document.cssselect(".modal-title") if modal else document.xpath("//h1")
        assert any(node.text_content().strip() == expected for node in heading)
        assert all(not node.xpath(".//em | .//script") for node in heading)
    if not modal:
        main = document.xpath('//nav[@data-cv-experimental-navigation="top"]')[0]
        assert "Experimentell" in main.text_content()
        assert document.xpath('//header[@class="navigation-demo-owner"]//nav//a/text()') == [
            "Details",
            "Vorschau",
            "Ablauf",
            "Verlauf",
        ]
        assert document.xpath('//form//input[@name="language"]/@value') == ["en", "de"]
        logout = document.xpath("//form[@action=$url]", url=reverse("logout"))[0]
        assert "Abmelden" in logout.text_content()
        assert logout.xpath('.//input[@name="csrfmiddlewaretoken"]')
        if kind != "owner":
            assert document.xpath('//a[@href=$url][normalize-space(.)="Hilfe"]', url=url)


@pytest.mark.django_db
def test_navigation_demo_entry_and_recovery_render_german(client, django_user_model):
    from django.urls import reverse
    from lxml import html
    from navigation_demo.models import QuestionnaireAnswer

    client.force_login(django_user_model.objects.create_superuser("navigation-empty-de", password="p"))
    listing = reverse("questionnaire_answer-list")

    def page(url):
        response = client.get(url, HTTP_ACCEPT_LANGUAGE="de")
        assert response.status_code == 200
        return html.fromstring(response.content)

    empty = page(listing)
    assert "Keine Fragebogenantworten vorhanden. Zurück zur Startseite der Beispiele." in " ".join(
        empty.xpath("//main//p//text()")
    )
    assert empty.xpath('//main//a[@href=$home][normalize-space(.)="Startseite der Beispiele"]', home=reverse("home"))
    owner = QuestionnaireAnswer.objects.create(title="Prepared answers stay English")
    detail = reverse("questionnaire_answer-detail", kwargs={"pk": owner.pk})
    populated = page(listing)
    assert populated.xpath(
        "//main//table/tbody//a[@href=$url][normalize-space(.)=$title]", url=detail, title=owner.title
    )
    assert "Titel" in populated.xpath("//main//table/thead")[0].text_content()
    no_pages = page(detail)
    assert "Dieser Fragebogen hat noch keine Seiten." in " ".join(no_pages.xpath("//main//p//text()"))
    (tree,) = no_pages.xpath('//nav[@data-cv-experimental-navigation="tree"]')
    assert owner.title in tree.text_content()
    assert "0 von 0 beantwortet" in tree.text_content()
    assert not tree.xpath(".//button")


@pytest.mark.django_db
def test_demo_early_429_navigation_without_resolver_match(monkeypatch):
    from unittest.mock import Mock

    from django.contrib.auth.models import AnonymousUser
    from django.test import RequestFactory
    from django.urls import reverse
    from django.utils import translation
    from lxml import html
    from project.ratelimit import WriteRateLimitMiddleware

    path = reverse("login")
    request = RequestFactory().post(path, {"username": "limited"})
    request.user = AnonymousUser()
    request.resolver_match = None
    downstream = Mock(side_effect=AssertionError("Limited requests must not reach the downstream handler"))
    middleware = WriteRateLimitMiddleware(downstream)
    limited = Mock(return_value=True)
    monkeypatch.setattr(middleware, "_limited", limited)
    with translation.override("de"):
        response = middleware(request)
    downstream.assert_not_called()
    limited.assert_called_once_with(request)
    assert response.status_code == 429
    assert request.path == path
    assert request.resolver_match is None
    assert "Zu viele Änderungen" in response.content.decode()
    (main,) = html.fromstring(response.content).xpath('//nav[@data-cv-experimental-navigation="top"]')
    assert main.get("aria-label") == "Hauptnavigation"
    assert main.xpath(".//a"), "The real anonymous main declaration must retain its allowed destinations"
    assert not main.xpath('.//*[@aria-current] | .//*[contains(concat(" ", @class, " "), " active ")]')


@pytest.mark.django_db
@pytest.mark.parametrize("language", ["en", "de"])
@pytest.mark.parametrize("surface", ["login", "home", "banner"])
def test_demo_account_notices_include_developer(client, settings, language, surface):
    from django.urls import reverse
    from lxml import html

    settings.DEMO_MODE = surface == "banner"
    response = client.get(reverse("login" if surface == "login" else "home"), HTTP_ACCEPT_LANGUAGE=language)
    assert response.status_code == 200
    document = html.fromstring(response.content)
    notice = document.cssselect("#demo-banner" if surface == "banner" else ".alert-info")[0]
    assert notice.xpath(".//code/text()")[-1] == "developer/developer"
    for credentials in ("alice/alice", "bob/bob", "developer/developer"):
        assert credentials in notice.xpath(".//code/text()")
    assert "read access and developer diagnostics" in notice.text_content()


@pytest.mark.django_db
def test_published_demo_credentials_match_seed_output(client, django_user_model):
    from django.core.management import call_command
    from django.urls import reverse
    from lxml import html

    output = StringIO()
    call_command("seed", stdout=output)
    document = html.fromstring(client.get(reverse("login")).content)
    credentials = document.cssselect(".alert-info")[0].xpath(".//code/text()")
    for username in ("alice", "bob", "developer"):
        credential = f"{username}/{username}"
        assert credential in output.getvalue()
        assert credential in credentials
        assert django_user_model.objects.get(username=username).check_password(username)
