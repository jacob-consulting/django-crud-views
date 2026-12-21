import gettext as gettext_mod
import importlib
import json
import os
import re
import shutil
import subprocess
import sys
import sysconfig
import textwrap
from pathlib import Path

import pytest
from django.test import override_settings
from django.utils import translation

REPO = Path(__file__).resolve().parents[2]
GUARDIAN_DE = REPO / "src/crud_views_guardian/locale/de/LC_MESSAGES"
GUARDIAN_POLICY_MESSAGES = {
    False: (
        "strict: object and group grants only; global model permissions are not accepted",
        "strikt: nur Objekt- und Gruppenberechtigungen; globale Modellberechtigungen werden nicht akzeptiert",
    ),
    True: ("accepts global model permissions", "akzeptiert globale Modellberechtigungen"),
}


def _po(pkg: str, loc: str = "de") -> str:
    return (REPO / "src" / pkg / "locale" / loc / "LC_MESSAGES" / "django.po").read_text(encoding="utf-8")


def test_guardian_policy_catalog_entries():
    import polib

    from tests.lib.helper.i18n import catalogue_pair_errors

    catalog = polib.pofile(str(GUARDIAN_DE / "django.po"))
    binary = polib.mofile(str(GUARDIAN_DE / "django.mo"))
    with (GUARDIAN_DE / "django.mo").open("rb") as stream:
        compiled = gettext_mod.GNUTranslations(stream)
    for source, german in GUARDIAN_POLICY_MESSAGES.values():
        entry = catalog.find(source)
        assert entry is not None and not entry.obsolete, f"missing active Guardian policy: {source}"
        assert entry.translated()
        assert entry.msgstr == german
        assert "templates/crud_views/snippets/guardian/config_table.html" in {path for path, _line in entry.occurrences}
        compiled_entry = binary.find(source)
        assert compiled_entry is not None, source
        assert compiled_entry.msgstr == compiled.gettext(source) == german
    assert not catalogue_pair_errors(GUARDIAN_DE / "django.po", GUARDIAN_DE / "django.mo")


@pytest.mark.parametrize("accept_global_perms", [False, True])
def test_guardian_policy_catalog_rejects_obsolete_only(tmp_path, monkeypatch, accept_global_perms):
    import polib

    shutil.copy2(GUARDIAN_DE / "django.mo", tmp_path / "django.mo")
    catalog = polib.pofile(str(GUARDIAN_DE / "django.po"))
    source, _german = GUARDIAN_POLICY_MESSAGES[accept_global_perms]
    entry = catalog.find(source)
    assert entry is not None
    entry.obsolete = True
    catalog.save(str(tmp_path / "django.po"))
    monkeypatch.setattr(sys.modules[__name__], "GUARDIAN_DE", tmp_path)
    with pytest.raises(AssertionError, match="missing active Guardian policy"):
        test_guardian_policy_catalog_entries()


def test_polymorphic_type_label_extracted():
    assert 'msgid "Type"' in _po("crud_views_polymorphic")


def test_object_detail_verbose_name_extracted():
    assert 'msgid "Crud Views Object Detail"' in _po("crud_views_object_detail")


def test_unused_configuration_template_removed():
    from django.template import TemplateDoesNotExist
    from django.template.loader import get_template

    with pytest.raises(TemplateDoesNotExist):
        get_template("crud_views/shared/config.html")


def _assert_list_render(rendered, headers):
    from lxml import html

    table = html.fromstring(rendered)
    assert [node.text_content() for node in table.cssselect("th")] == headers
    assert table.cssselect("td")[0].text_content().strip() == "<unsafe>"
    assert not table.cssselect("unsafe")


def test_list_headers_german():
    import polib
    from django.template.loader import render_to_string

    for language, headers in (("de", ["Objekt", "Aktion"]), ("en", ["Object", "Action"])):
        with translation.override(language):
            rendered = render_to_string(
                "crud_views/view_list.content.html",
                {"object_list": ["<unsafe>"], "view": {"cv_list_actions": []}},
            )
        _assert_list_render(rendered, headers)

    catalog = polib.pofile(str(CORE_DE / "django.po"))
    with (CORE_DE / "django.mo").open("rb") as stream:
        compiled = gettext_mod.GNUTranslations(stream)
    for source, german in (("Object", "Objekt"), ("Action", "Aktion")):
        entry = catalog.find(source)
        assert entry is not None
        assert not entry.obsolete
        assert entry.translated()
        assert entry.msgstr == german
        assert "templates/crud_views/view_list.content.html" in {path for path, _ in entry.occurrences}
        assert compiled.gettext(source) == german


def test_repaired_header_unwrap_is_detected(tmp_path):
    from django.template.loader import get_template, render_to_string

    name = "crud_views/view_list.content.html"
    original = Path(get_template(name).origin.name).read_text()
    marker = '{% translate "Object" %}'
    assert original.count(marker) == 1, "Mutation must unwrap exactly the repaired Object header"
    changed = original.replace(marker, "Object")
    assert changed != original
    override = tmp_path / name
    override.parent.mkdir(parents=True)
    override.write_text(changed)
    context = {"object_list": ["<unsafe>"], "view": {"cv_list_actions": []}}
    with translation.override("de"):
        _assert_list_render(render_to_string(name, context), ["Objekt", "Aktion"])
        with override_settings(
            TEMPLATES=[
                {
                    "BACKEND": "django.template.backends.django.DjangoTemplates",
                    "DIRS": [str(tmp_path)],
                    "APP_DIRS": True,
                }
            ]
        ):
            assert Path(get_template(name).origin.name) == override
            rendered = render_to_string(name, context)
            with pytest.raises(AssertionError):
                _assert_list_render(rendered, ["Objekt", "Aktion"])
            _assert_list_render(rendered, ["Object", "Aktion"])
        _assert_list_render(render_to_string(name, context), ["Objekt", "Aktion"])


def test_object_detail_without_guardian():
    # Follow the parent's source/installed mode; never import a sibling checkout.
    packages = ("crud_views", "crud_views_object_detail")
    origins = {name: Path(importlib.import_module(name).__file__).resolve().parent for name in packages}
    installed = {Path(sysconfig.get_path(key)).resolve() for key in ("purelib", "platlib")}
    for name, origin in origins.items():
        assert origin == REPO / "src" / name or origin in {root / name for root in installed}, origin
    env = {
        **os.environ,
        "PYTHONPATH": os.pathsep.join(dict.fromkeys(str(path.parent) for path in origins.values())),
        "CV_ACCESS_RECORD_REQUESTS": "0",
    }
    env.pop("DJANGO_SETTINGS_MODULE", None)
    code = textwrap.dedent("""
        import gettext
        import importlib
        import json
        import sys
        from pathlib import Path
        import polib
        from django.conf import settings
        from lxml import html

        origins = json.loads(sys.argv[1])
        for name, expected in origins.items():
            actual = Path(importlib.import_module(name).__file__).resolve().parent
            assert str(actual) == expected, (name, actual, expected)
        settings.configure(
            SECRET_KEY="isolated-object-detail-i18n",
            INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes",
                            "crud_views", "crud_views_object_detail"],
            TEMPLATES=[{"BACKEND": "django.template.backends.django.DjangoTemplates", "APP_DIRS": True}],
            USE_I18N=True, LANGUAGE_CODE="en",
        )
        import django
        django.setup()
        from django.apps import apps
        from django.template import Context, Template
        from django.test import override_settings
        from django.utils.translation import override
        from crud_views_object_detail.lib.resolvers import ResolvedGroup, ResolvedProperty

        assert not apps.is_installed("guardian")
        assert not apps.is_installed("crud_views_guardian")
        template = Template("{% load crud_views_object_detail %}{% render_group group %}")
        for language, headers in (("de", ["Eigenschaft", "Wert"]), ("en", ["Property", "Value"])):
            for pack in ("accordion", "striped-rows", "table-inline"):
                for count in (1, 2):
                    group = ResolvedGroup(title="General", properties=[
                        ResolvedProperty(path=f"name{i}", label="Name", value="<unsafe>", type="char")
                        for i in range(count)
                    ])
                    with override(language), override_settings(CRUD_VIEWS_OBJECT_DETAIL_TEMPLATE_PACK_LAYOUT=pack):
                        rendered = template.render(Context({"group": group}))
                    document = html.fromstring(rendered)
                    assert [th.text_content() for th in document.cssselect("thead th")] == headers, rendered
                    assert "<unsafe>" in document.text_content()
                    assert not document.cssselect("unsafe")
                    if pack == "accordion":
                        words = ("Eigenschaft", "Eigenschaften") if language == "de" else ("property", "properties")
                        assert document.cssselect(".badge")[0].text_content() == f"{count} {words[count - 1]}"

        directory = Path(origins["crud_views_object_detail"]) / "locale/de/LC_MESSAGES"
        catalog = polib.pofile(str(directory / "django.po"))
        binary = polib.mofile(str(directory / "django.mo"))
        with (directory / "django.mo").open("rb") as stream:
            compiled = gettext.GNUTranslations(stream)
        for source, german in (("Property", "Eigenschaft"), ("Value", "Wert")):
            entry = catalog.find(source)
            assert entry is not None and not entry.obsolete and entry.translated()
            assert entry.msgstr == binary.find(source).msgstr == compiled.gettext(source) == german
            for pack in ("accordion", "striped-rows", "table-inline"):
                assert f"templates/crud_views_object_detail/layouts/{pack}/group.html" in {
                    path for path, _ in entry.occurrences
                }
        singular, plural = "%(count)s property", "%(count)s properties"
        entry = catalog.find(singular)
        assert entry is not None and not entry.obsolete and entry.translated()
        assert entry.msgid_plural == binary.find(singular).msgid_plural == plural
        expected = {0: "%(count)s Eigenschaft", 1: "%(count)s Eigenschaften"}
        assert entry.msgstr_plural == binary.find(singular).msgstr_plural == expected
        assert compiled.ngettext(singular, plural, 1) % {"count": 1} == "1 Eigenschaft"
        assert compiled.ngettext(singular, plural, 2) % {"count": 2} == "2 Eigenschaften"
        print("OBJECT_DETAIL_WITHOUT_GUARDIAN_OK", json.dumps(origins, sort_keys=True))
    """)
    result = subprocess.run(
        [sys.executable, "-c", code, json.dumps({name: str(path) for name, path in origins.items()})],
        cwd=REPO,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "OBJECT_DETAIL_WITHOUT_GUARDIAN_OK" in result.stdout


@pytest.mark.django_db
@override_settings(
    LANGUAGE_CODE="de",
    LANGUAGES=[("en", "English"), ("de", "German")],
)
def test_german_translations_load():
    """Verify German .mo files are compiled and load correctly."""
    translation.activate("de")
    try:
        from django.utils.translation import gettext as _

        assert _("Reset Filter") == "Filter zurücksetzen"
        assert _("Apply Filter") == "Filter anwenden"
        assert _("Save") == "Sichern"  # Django admin's de translation takes precedence
        assert _("Confirm deletion") == "Löschen bestätigen"
    finally:
        translation.deactivate()


# NOTE: covers all shipped packages (#88 Task 4 + Task 5), each with
# a fully translated de catalog.
SHIPPED = {
    "crud_views_polymorphic": ["de"],
    "crud_views_guardian": ["de"],
    "crud_views_object_detail": ["de"],
    "crud_views": ["de"],
    "crud_views_workflow": ["de"],
    "crud_views_experimental": ["de"],
}


def _iter_po():
    for pkg, locs in SHIPPED.items():
        for loc in locs:
            yield pkg, loc, REPO / "src" / pkg / "locale" / loc / "LC_MESSAGES"


def test_no_empty_or_fuzzy_msgstr():
    polib = pytest.importorskip("polib")  # pip/uv add polib to the dev deps if missing
    for pkg, loc, d in _iter_po():
        po = polib.pofile(str(d / "django.po"))
        # polib .translated() correctly handles plurals (msgstr[0..n]) and multi-line strings:
        untranslated = [e.msgid for e in po if not e.obsolete and not e.translated()]
        assert not untranslated, f"{pkg}/{loc}: untranslated {untranslated}"
        fuzzy = [e.msgid for e in po if not e.obsolete and "fuzzy" in e.flags]
        assert not fuzzy, f"{pkg}/{loc}: fuzzy entries render as English: {fuzzy}"


def test_catalogue_completeness_ignores_only_obsolete_fuzzy_history(tmp_path, monkeypatch):
    import polib

    directory = tmp_path / "LC_MESSAGES"
    directory.mkdir()
    catalog = polib.POFile()
    catalog.metadata = {"Content-Type": "text/plain; charset=UTF-8"}
    entry = polib.POEntry(msgid="Retired draft", msgstr="Alter Entwurf", obsolete=True, flags=["fuzzy"])
    catalog.append(entry)
    catalog.save(str(directory / "django.po"))
    monkeypatch.setitem(globals(), "_iter_po", lambda: iter([("crud_views", "de", directory)]))

    test_no_empty_or_fuzzy_msgstr()

    entry.obsolete = False
    catalog.save(str(directory / "django.po"))
    with pytest.raises(AssertionError, match="Retired draft"):
        test_no_empty_or_fuzzy_msgstr()


def test_mo_files_load():
    for _pkg, _loc, d in _iter_po():
        mo = d / "django.mo"
        assert mo.exists(), f"missing {mo}"
        with mo.open("rb") as fh:
            gettext_mod.GNUTranslations(fh)  # raises if corrupt


def test_workflow_required_comment_catalog():
    import polib

    directory = REPO / "src" / "crud_views_workflow" / "locale" / "de" / "LC_MESSAGES"
    catalog = polib.pofile(str(directory / "django.po"))
    with (directory / "django.mo").open("rb") as stream:
        compiled = gettext_mod.GNUTranslations(stream)
    for source, translated in (
        ("Comment required", "Kommentar erforderlich"),
        ("* Comment required", "* Kommentar erforderlich"),
    ):
        entry = catalog.find(source)
        assert entry is not None
        assert not entry.obsolete
        assert "fuzzy" not in entry.flags
        assert entry.msgstr == translated
        assert any(path == "templates/crud_views_workflow/widgets/transitions.html" for path, _ in entry.occurrences)
        assert source in compiled._catalog
        assert compiled._catalog[source] == translated


def test_workflow_conflict_catalog():
    import polib

    package = Path(importlib.import_module("crud_views_workflow").__file__).resolve().parent
    directory = package / "locale/de/LC_MESSAGES"
    english = "This object was changed in the meantime."
    german = "Dieses Objekt wurde inzwischen geändert."
    entry = polib.pofile(str(directory / "django.po")).find(english)
    assert entry is not None
    assert not entry.obsolete
    assert "fuzzy" not in entry.flags
    assert any(path == "lib/execution.py" for path, _ in entry.occurrences)
    assert entry.msgstr == german
    with (directory / "django.mo").open("rb") as stream:
        assert gettext_mod.GNUTranslations(stream).gettext(english) == german


def test_workflow_model_labels_german():
    import polib

    from crud_views_workflow.models import WorkflowInfo
    from tests.lib.helper.i18n import catalogue_pair_errors

    fields = {
        "transition": ("Transition", "Übergang"),
        "state_old": ("Old state", "Alter Zustand"),
        "state_new": ("New state", "Neuer Zustand"),
        "comment": ("Comment", "Kommentar"),
        "user": ("Actor", "Akteur"),
        "timestamp": ("Timestamp", "Zeitstempel"),
        "data": ("Data", "Daten"),
        "workflow_object_content_type": ("Workflow object content type", "Inhaltstyp des Workflow-Objekts"),
        "workflow_object_pk": ("Workflow object primary key", "Primärschlüssel des Workflow-Objekts"),
    }
    labels = [
        (WorkflowInfo._meta.verbose_name, "Workflow entry", "Workflow-Eintrag"),
        (WorkflowInfo._meta.verbose_name_plural, "Workflow entries", "Workflow-Einträge"),
        *((WorkflowInfo._meta.get_field(name).verbose_name, *values) for name, values in fields.items()),
    ]
    original_language = translation.get_language()
    # Evaluate the same model metadata across language changes, without reimporting the model.
    for language in ("en", "de", "en"):
        with translation.override(language):
            for label, english, german in labels:
                assert str(label) == (german if language == "de" else english)
        assert translation.get_language() == original_language

    # Use this interpreter's owning app, whether pytest runs from source or an installed wheel.
    package = Path(importlib.import_module("crud_views_workflow").__file__).resolve().parent
    directory = package / "locale/de/LC_MESSAGES"
    catalog = polib.pofile(str(directory / "django.po"))
    binary = polib.mofile(str(directory / "django.mo"))
    with (directory / "django.mo").open("rb") as stream:
        compiled = gettext_mod.GNUTranslations(stream)
    assert not catalogue_pair_errors(directory / "django.po", directory / "django.mo")
    for _label, english, german in labels:
        entry = catalog.find(english)
        assert entry is not None, english
        assert not entry.obsolete
        assert "fuzzy" not in entry.flags
        assert entry.msgstr == german
        assert "models.py" in {path for path, _line in entry.occurrences}
        compiled_entry = binary.find(english)
        assert compiled_entry is not None, english
        assert compiled_entry.msgstr == compiled.gettext(english) == german


@pytest.mark.django_db
@pytest.mark.parametrize("policy", ["NONE", "OPTIONAL", "REQUIRED"])
@pytest.mark.parametrize("modal", [False, True])
def test_workflow_required_comment_german_render(client_user_campaign_change, campaign_new, monkeypatch, policy, modal):
    from lxml import html

    from crud_views_workflow.lib.enums import WorkflowComment
    from tests.test1.app.views import CampaignWorkflowView

    monkeypatch.setattr(CampaignWorkflowView, "cv_transition_presentation", "buttons")
    monkeypatch.setattr(CampaignWorkflowView, "cv_modal", modal)
    for step in campaign_new.get_all_state_transitions():
        monkeypatch.setitem(step.custom, "comment", WorkflowComment[policy])
    with translation.override("de"):
        response = client_user_campaign_change.get(
            f"/campaign/{campaign_new.pk}/workflow/", headers={"X-CV-Modal": "true"} if modal else {}
        )
    assert response.status_code == 200
    (group,) = html.fromstring(response.content.decode(response.charset)).cssselect('[role="group"]')
    assert group.get("aria-label") == "Mögliche Workflow-Aktion auswählen"
    markers = group.cssselect("button .visually-hidden")
    legends = group.xpath('./div[normalize-space(.)="* Kommentar erforderlich"]')
    if policy == "REQUIRED":
        assert len(markers) == len(group.cssselect("button")) == 2
        assert [marker.text_content() for marker in markers] == ["Kommentar erforderlich"] * 2
        assert len(legends) == 1
    else:
        assert not markers
        assert not legends
        assert "Kommentar erforderlich" not in group.text_content()


@pytest.mark.parametrize("accept_global_perms", [False, True])
def test_guardian_policy_german_render(accept_global_perms):
    from django.template.loader import get_template
    from lxml import html

    template = get_template("crud_views/snippets/guardian/config_table.html")
    guardian_config = {
        "parent_viewset": "publisher (ancestor provider: guardian)",
        "ancestor_policy": {"provider": "guardian", "accept_global_perms": not accept_global_perms},
        "get_objects_for_user": {"accept_global_perms": accept_global_perms},
    }
    with translation.override("de"):
        rendered = template.render({"guardian_config": guardian_config})
    document = html.fromstring(rendered)
    rows = {row[0].text_content(): row[1].text_content().strip() for row in document.cssselect("tr")[1:]}
    assert rows["parent_viewset"] == guardian_config["parent_viewset"]
    assert rows["ancestor_policy.provider"] == "guardian"
    assert rows["ancestor_policy.accept_global_perms"] == str(not accept_global_perms)
    assert rows["GuardianViewSet.get_objects_for_user()"] == GUARDIAN_POLICY_MESSAGES[accept_global_perms][1]
    assert GUARDIAN_POLICY_MESSAGES[not accept_global_perms][1] not in rendered


# the translated default label of the filter toggle (#262, FILT-04). Three separate claims: the PO / MO checks prove
# the shipped entry, the gettext sentinel proves the label is translated at render time, and the German page proves
# active-language integration. German spells it "Filter" too, so no rendered word can tell which merged catalog
# supplied it, and an equality-only assertion would pass through gettext's identical-string fallback.

CORE_DE = REPO / "src" / "crud_views" / "locale" / "de" / "LC_MESSAGES"
EXPERIMENTAL_DE = REPO / "src" / "crud_views_experimental" / "locale" / "de" / "LC_MESSAGES"

NAVIGATION_MESSAGES = {
    "Navigation for %(object)s": ("Navigation für %(object)s", ["navigation/_resolver.py"]),
    "Expand %(label)s": (
        "%(label)s aufklappen",
        ["navigation/_render.py", "templates/crud_views_experimental/navigation/navbar.html"],
    ),
    "Collapse %(label)s": ("%(label)s zuklappen", ["navigation/_render.py"]),
    "Current item": (
        "Aktueller Eintrag",
        [
            "templates/crud_views_experimental/navigation/children.html",
            "templates/crud_views_experimental/navigation/navbar.html",
        ],
    ),
    "Current section": (
        "Aktueller Bereich",
        [
            "templates/crud_views_experimental/navigation/children.html",
            "templates/crud_views_experimental/navigation/navbar.html",
        ],
    ),
}


def test_navigation_catalog_entries():
    import polib

    catalog = polib.pofile(str(EXPERIMENTAL_DE / "django.po"))
    with (EXPERIMENTAL_DE / "django.mo").open("rb") as stream:
        compiled = gettext_mod.GNUTranslations(stream)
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
            assert path in {source for source, _ in entry.occurrences}, (msgid, path)
            source = (REPO / "src" / "crud_views_experimental" / path).read_text()
            if path.endswith(".html"):
                if "%(label)s" in msgid:
                    needle = re.escape(msgid.replace("%(label)s", "{{ label }}"))
                    marked = rf"{{%\s*blocktranslate\b[^%]*%}}\s*{needle}\s*{{%\s*endblocktranslate\s*%}}"
                else:
                    marked = rf"""{{%\s*translate\s+["']{re.escape(msgid)}["']\s*%}}"""
            else:
                marked = rf"""gettext\(\s*["']{re.escape(msgid)}["']\s*\)"""
            assert re.search(marked, source), (msgid, path)


@pytest.mark.parametrize("change", ["line_movement", "wrong_path", "unmarked"])
def test_navigation_catalog_entries_source_changes(tmp_path, monkeypatch, change):
    import polib

    package = tmp_path / "src/crud_views_experimental"
    shutil.copytree(REPO / "src/crud_views_experimental", package)
    directory = package / "locale/de/LC_MESSAGES"
    source = package / "navigation/_resolver.py"
    if change == "line_movement":
        source.write_text("\n\n" + source.read_text())
    elif change == "wrong_path":
        catalog = polib.pofile(str(directory / "django.po"))
        catalog.find("Navigation for %(object)s").occurrences = [("navigation/_render.py", "1")]
        catalog.save(str(directory / "django.po"))
    else:
        source.write_text(
            source.read_text().replace('gettext("Navigation for %(object)s")', '"Navigation for %(object)s"')
        )
    monkeypatch.setattr(sys.modules[__name__], "REPO", tmp_path)
    monkeypatch.setattr(sys.modules[__name__], "EXPERIMENTAL_DE", directory)
    if change == "line_movement":
        test_navigation_catalog_entries()
    else:
        with pytest.raises(AssertionError):
            test_navigation_catalog_entries()


@pytest.mark.parametrize("template", ["tree.html", "navbar.html"])
def test_navigation_german_render(template):
    from django.contrib.auth.models import AnonymousUser
    from django.test import RequestFactory
    from django.utils.safestring import mark_safe
    from lxml import html

    from crud_views_experimental.navigation import Navigation, NavigationContext, NavNode, ResolvedNode

    label = mark_safe('<em title="unsafe">Fragen & Antworten</em>')
    request = RequestFactory().get("/elsewhere/")
    request.user = AnonymousUser()
    with translation.override("de"):
        result = Navigation(
            items=[NavNode(id="owner", label=label, url="/owner/")],
            template=f"crud_views_experimental/navigation/{template}",
        ).resolve(NavigationContext(request=request, root=label))
        # Render the public resolved state contract; identity decisions have their own tests.
        result.nodes[0].active_ancestor = True
        result.nodes[0].children = [
            ResolvedNode(id="item", label="Antwort", url="/item/", active=True),
            ResolvedNode(id="page", label="Seite", url="/page/", active=True, current_page=True),
        ]
        rendered = result.render()
    document = html.fromstring(rendered)
    assert document.get("aria-label") == f"Navigation für {label}"
    assert not document.xpath(".//em | .//*[@title='unsafe']")
    assert document.xpath(".//a[@href='/owner/']/span[last()]/text()") == [" Aktueller Bereich"]
    assert document.xpath(".//a[@href='/item/']/span[last()]/text()") == [" Aktueller Eintrag"]
    assert document.xpath(".//a[@href='/item/']/@aria-current") == ["true"]
    assert document.xpath(".//a[@href='/page/']/@aria-current") == ["page"]
    assert document.xpath(".//a[@href='/page/']")[0].text_content().strip() == "Seite"
    (button,) = document.xpath(".//button")
    if template == "tree.html":
        assert button.get("aria-label") == f"{label} zuklappen"
        assert json.loads(button.get("data-cv-experimental-toggle")) == {
            "expand": f"{label} aufklappen",
            "collapse": f"{label} zuklappen",
        }
    else:
        assert button.text_content() == f"{label} aufklappen"


def test_filter_catalog_entry():
    polib = pytest.importorskip("polib")
    entry = polib.pofile(str(CORE_DE / "django.po")).find("Filter")
    assert entry is not None, "msgid 'Filter' missing from the core German catalog"
    assert not entry.obsolete
    assert "fuzzy" not in entry.flags
    assert entry.msgstr == "Filter"
    assert any(path == "lib/view/buttons.py" for path, _line in entry.occurrences)
    with (CORE_DE / "django.mo").open("rb") as fh:
        compiled = gettext_mod.GNUTranslations(fh)
    assert "Filter" in compiled._catalog  # the compiled key itself, not the fallback for a missing one
    assert compiled.gettext("Filter") == "Filter"


@pytest.mark.django_db
def test_filter_gettext_at_render_time(client_user_publisher_view, cv_publisher, monkeypatch):
    from django.urls import reverse

    from crud_views.lib.view import buttons
    from crud_views.lib.view.buttons import FilterContextButton

    resp = client_user_publisher_view.get(reverse(cv_publisher.get_router_name("list")))
    context = resp.context["view"].cv_get_view_context()
    calls = []

    def sentinel(result):
        def _(msgid):
            calls.append(msgid)
            return result

        return _

    monkeypatch.setattr(buttons, "_", sentinel("Ƒiltər ✓"))
    assert FilterContextButton().get_context(context)["cv_action_label"] == "Ƒiltər ✓"
    monkeypatch.setattr(buttons, "_", sentinel("Ⓕ 过滤"))
    assert FilterContextButton().get_context(context)["cv_action_label"] == "Ⓕ 过滤"  # on every call, not at import
    assert calls == ["Filter", "Filter"]
    # a custom label still wins over the translated seed; an empty custom result keeps it
    assert FilterContextButton(label_template_code="Suchen").get_context(context)["cv_action_label"] == "Suchen"
    empty = FilterContextButton(label_template_code="{% if False %}x{% endif %}")
    assert empty.get_context(context)["cv_action_label"] == "Ⓕ 过滤"


@pytest.mark.django_db
@override_settings(LANGUAGE_CODE="de", LANGUAGES=[("en", "English"), ("de", "German")])
@pytest.mark.parametrize("mode", ["icon", "both", "label"])
def test_filter_german_render(client_user_publisher_view, cv_publisher, monkeypatch, mode):
    from django.urls import reverse
    from lxml import html as lxml_html

    from crud_views.lib.settings import crud_views_settings
    from crud_views.lib.view.buttons import FilterContextButton
    from tests.test1.app.views import PublisherListView

    monkeypatch.setattr(PublisherListView, "cv_context_actions_label_mode", None)
    monkeypatch.setattr(cv_publisher, "context_actions_label_mode", None)
    monkeypatch.setattr(crud_views_settings, "context_actions_label_mode", {"filter": mode})
    url = reverse(cv_publisher.get_router_name("list"))

    def toggle():
        doc = lxml_html.fromstring(client_user_publisher_view.get(url).content)
        # the page really is German: the toolbar's container label comes from the same active language
        assert doc.xpath("//fieldset[@cv-context-container]")[0].get("aria-label") == "Aktionen"
        (button,) = doc.xpath("//button[@id='cv-filter-toggle']")
        return button

    with translation.override("en"):
        with translation.override("de"):
            button = toggle()
            label = button.xpath("./span[not(@data-cv-filter-icon)]")[-1].text
            assert label == "Filter"
            assert button.get("title") == ("Filter" if mode == "icon" else None)
            # custom labels still override the translated default
            monkeypatch.setattr(
                cv_publisher,
                "context_buttons",
                [FilterContextButton(label_template_code="Suchen"), *cv_publisher.context_buttons],
            )
            assert toggle().xpath("./span[not(@data-cv-filter-icon)]")[-1].text == "Suchen"
        assert translation.get_language() == "en"  # the German override is undone
