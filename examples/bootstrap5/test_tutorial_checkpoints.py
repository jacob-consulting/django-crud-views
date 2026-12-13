"""Execute the published tutorial files in independent, installed-package projects.

This is a finite checkpoint format, not a general Markdown execution engine.
Only the integration test consumes the session fixture, including its negative
proof, so xdist builds each project once. All tutorial Django work runs in children.
"""

import ast
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

import pytest

DOCS_DIR = Path(__file__).resolve().parents[2] / "docs/getting_started"
# This is the fixed tutorial corpus; never infer required stages from found markers.
REQUIRED_STAGES = (1, 2, 3, 4, 5, 6)
ALLOWED_PATHS = {
    "library/models.py",
    "library/views.py",
    "library/urls.py",
    "project/views.py",
    "project/urls.py",
    "templates/project/base.html",
    "templates/project/crud_views.html",
    "templates/project/home.html",
}
MARKER_RE = re.compile(r"<!-- cv-tutorial(?P<settings>-settings)?: part-(?P<stage>[0-9]+)(?: (?P<path>\S+))? -->")


@dataclass
class Checkpoint:
    files: dict[str, str] = field(default_factory=dict)
    settings: str | None = None


def extract_checkpoints(documents, required_stages=REQUIRED_STAGES):
    """Return numerically ordered stages; reject bad input before any file writes."""
    checkpoints = {}
    for document, markdown in documents.items():
        lines = markdown.splitlines(keepends=True)
        index = 0
        while index < len(lines):
            line = lines[index]
            index += 1
            if "<!--" not in line or "cv-tutorial" not in line:
                continue
            label = f"{document}:{index} {line.strip()}"
            marker = MARKER_RE.fullmatch(line.rstrip("\r\n"))
            if marker is None:
                raise ValueError(f"{label}: malformed checkpoint marker")
            stage = int(marker["stage"])
            path = marker["path"]
            settings = bool(marker["settings"])
            if marker["stage"] != str(stage) or stage not in range(1, 7):
                raise ValueError(f"{label}: unsupported stage")
            if (settings and path is not None) or (not settings and path not in ALLOWED_PATHS):
                raise ValueError(f"{label}: unsupported path")
            if index == len(lines) or not re.fullmatch(r"```(?:python|django|html)\r?\n", lines[index]):
                raise ValueError(f"{label}: orphan marker; expected an immediate code fence")
            index += 1
            start = index
            while index < len(lines) and lines[index].rstrip("\r\n") != "```":
                if "<!--" in lines[index] and "cv-tutorial" in lines[index]:
                    raise ValueError(f"{label}: nested marker or unclosed fence")
                index += 1
            if index == len(lines):
                raise ValueError(f"{label}: unclosed fence")
            code = "".join(lines[start:index])
            index += 1
            if not code.strip():
                raise ValueError(f"{label}: empty fenced body")
            checkpoint = checkpoints.setdefault(stage, Checkpoint())
            if settings:
                if checkpoint.settings is not None:
                    raise ValueError(f"{label}: duplicate settings")
                checkpoint.settings = code
            else:
                if path in checkpoint.files:
                    raise ValueError(f"{label}: duplicate path")
                checkpoint.files[path] = code
    missing = set(required_stages) - checkpoints.keys()
    if missing:
        raise ValueError(
            f"{', '.join(map(str, documents)) or 'tutorial corpus'}: missing required stages {sorted(missing)}"
        )
    return dict(sorted(checkpoints.items()))


def tutorial_documents():
    return {path.name: path.read_bytes().decode("utf-8") for path in sorted(DOCS_DIR.glob("tutorial-*.md"))}


def apply_checkpoint(project, checkpoint):
    for relative, code in checkpoint.files.items():
        target = project / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(code.encode("utf-8"))
    if checkpoint.settings is not None:
        with (project / "project/settings.py").open("ab") as settings:
            settings.write(b"\n" + checkpoint.settings.encode("utf-8"))


def run_child(project, stage, *arguments):
    env = os.environ.copy()
    env.pop("DJANGO_SETTINGS_MODULE", None)
    env.pop("PYTHONPATH", None)
    command = [sys.executable, *arguments]
    try:
        child = subprocess.run(command, cwd=project, env=env, capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired as error:
        error.add_note(f"Part {stage}: {command!r} timed out\nstdout: {error.stdout}\nstderr: {error.stderr}")
        raise
    return child


def child_diagnostic(stage, child):
    return f"Part {stage}: {child.args!r}\nexit: {child.returncode}\nstdout:\n{child.stdout}\nstderr:\n{child.stderr}"


def require_success(stage, child):
    assert child.returncode == 0, child_diagnostic(stage, child)


def require_clean_check(stage, child):
    require_success(stage, child)
    assert "crud_views.W111" not in child.stdout + child.stderr, child_diagnostic(stage, child)


PAGE_CHECK = r"""
import os
import sys
import sysconfig
from pathlib import Path
from urllib.parse import urljoin, urlsplit

os.environ["DJANGO_SETTINGS_MODULE"] = "project.settings"
import django
django.setup()

import crud_views
import library
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import NoReverseMatch, resolve, reverse
from library.models import Author
from lxml import html

origin = Path(crud_views.__file__).resolve()
assert any(origin.is_relative_to(Path(sysconfig.get_path(key)).resolve()) for key in ("purelib", "platlib")), origin
assert Path(library.__file__).resolve().is_relative_to(Path.cwd()), library.__file__


def action_link(response, key, pk=None):
    document = html.fromstring(response.content)
    links = document.xpath('//a[@cv-key=$key]/@href', key=key)
    if pk is not None:
        links = [link for link in links if str(pk) in urlsplit(link).path]
    assert links, (key, pk, response.content.decode())
    return links[0]


def author_form(client, url, fields, values=None):
    response = client.get(url)
    assert response.status_code == 200, url
    document = html.fromstring(response.content)
    (form,) = document.xpath('//form[.//*[@name=$field]]', field=fields[0])
    assert form.get("method").lower() == "post"
    for field in fields:
        (control,) = form.xpath('.//*[@name=$field]', field=field)
        if values is not None:
            assert control.get("value", "") == values[field]
    (cancel,) = form.xpath('.//*[@data-cv-cancel-url]')
    destination = cancel.get("href") or cancel.get("data-cv-cancel-url")
    assert urlsplit(destination).path == "/library/author/", destination
    assert client.get(destination, follow=True).status_code == 200
    assert form.xpath('.//*[@type="submit"]')
    return urljoin(url, form.get("action") or url)


def assert_author_crud(client):
    fields = ["first_name", "last_name", "pseudonym"]
    values = {"first_name": "Mary", "last_name": "Shelley", "pseudonym": "M.S."}
    before = Author.objects.count()
    listing = client.get("/library/author/", follow=True)
    create = action_link(listing, "create")
    target = author_form(client, create, fields)
    created = client.post(target, values)
    assert created.status_code == 302
    assert urlsplit(created.url).path == "/library/author/", created.url
    assert client.get(created.url, follow=True).status_code == 200
    author = Author.objects.get(**values)
    assert Author.objects.count() == before + 1

    listing = client.get("/library/author/", follow=True)
    update = action_link(listing, "update", author.pk)
    target = author_form(client, update, fields, values)
    values["first_name"] = "Mary Wollstonecraft"
    updated = client.post(target, values)
    assert updated.status_code == 302
    assert urlsplit(updated.url).path == "/library/author/", updated.url
    assert client.get(updated.url, follow=True).status_code == 200
    author.refresh_from_db()
    assert all(getattr(author, key) == value for key, value in values.items())
    assert Author.objects.count() == before + 1

    listing = client.get("/library/author/", follow=True)
    delete = action_link(listing, "delete", author.pk)
    target = author_form(client, delete, ["confirm"])
    deleted = client.post(target, {"confirm": True})
    assert deleted.status_code == 302
    assert urlsplit(deleted.url).path == "/library/author/", deleted.url
    assert client.get(deleted.url, follow=True).status_code == 200
    assert not Author.objects.filter(pk=author.pk).exists()
    assert Author.objects.count() == before
    assert Author.objects.filter(first_name="Octavia", last_name="Butler").exists()


def assert_author_detail(client, stage):
    author = Author.objects.get(first_name="Octavia", last_name="Butler")
    listing = client.get("/library/author/", follow=True)
    document = html.fromstring(listing.content)
    (detail,) = document.xpath('//td[1]/a[contains(@href, $pk)]/@href', pk=str(author.pk))
    assert urlsplit(detail).path == reverse("author-detail", kwargs={"pk": author.pk})
    assert str(resolve(urlsplit(detail).path).kwargs["pk"]) == str(author.pk)
    response = client.get(detail)
    assert response.status_code == 200
    text = html.fromstring(response.content).text_content()
    for value in (str(author.pk), author.first_name, author.last_name, author.pseudonym):
        assert value in text, value
    if stage == 4:
        from django.apps import apps

        assert [model.__name__ for model in apps.get_app_config("library").get_models()] == ["Author"]
        assert not Author._meta.related_objects
        assert "Number of books" not in text
        for name in ("book-list", "contract-detail"):
            try:
                reverse(name, kwargs={"pk": 1} if name == "contract-detail" else {})
            except NoReverseMatch:
                pass
            else:
                raise AssertionError(f"Part 4 prematurely exposes {name}")


def assert_author_permissions(client):
    from django.contrib.auth.models import Permission

    reader = get_user_model().objects.create_user(
        username="reader", password="checkpoint-reader-password",
        is_active=True, is_staff=True, is_superuser=False,
    )
    reader.user_permissions.set([
        Permission.objects.get(content_type__app_label="library", codename="view_author")
    ])
    assert reader.is_active and reader.is_staff and not reader.is_superuser
    assert reader.get_all_permissions() == {"library.view_author"}
    client.logout()
    login = client.post("/admin/login/?next=/library/author/", {
        "username": "reader", "password": "checkpoint-reader-password", "next": "/library/author/",
    })
    assert login.status_code == 302 and login.url == "/library/author/"
    create_url = reverse("author-create")
    listing = client.get("/library/author/", follow=True)
    assert listing.status_code == 200
    assert create_url not in {
        urlsplit(link).path for link in html.fromstring(listing.content).xpath("//a/@href")
    }
    assert client.get(create_url).status_code == 403
    filtered = client.get("/library/author/", {"last_name": "GUIN"})
    assert filtered.status_code == 200
    rows = html.fromstring(filtered.content).xpath("//tbody//tr")
    text = " ".join(row.text_content() for row in rows)
    assert "Ursula" in text and "Le Guin" in text
    assert "Octavia" not in text and "Butler" not in text

    reader.user_permissions.add(
        Permission.objects.get(content_type__app_label="library", codename="add_author")
    )
    reader = get_user_model().objects.get(pk=reader.pk)
    assert reader.get_all_permissions() == {"library.view_author", "library.add_author"}
    listing = client.get("/library/author/", follow=True)
    create_link = action_link(listing, "create")
    assert urlsplit(create_link).path == create_url
    assert resolve(urlsplit(create_link).path).url_name == "author-create"
    assert client.get(create_link).status_code == 200
    assert client.get(create_url).status_code == 200
    codenames = [f"{action}_author" for action in ("view", "add", "change", "delete")]
    reader.user_permissions.add(*Permission.objects.filter(
        content_type__app_label="library", codename__in=codenames,
    ))
    reader = get_user_model().objects.get(pk=reader.pk)
    assert reader.get_all_permissions() == {f"library.{name}" for name in codenames}
    assert not reader.is_superuser
    return reader


def assert_books_and_protection(client, reader):
    from decimal import Decimal
    from django.contrib.auth.models import Permission
    from django.db import connection
    from django.db.migrations.recorder import MigrationRecorder
    from library.models import Book, Contract

    survivor = Author.objects.get(pk="00000000-0000-0000-0000-000000000669")
    assert (survivor.first_name, survivor.last_name) == ("Migration", "Survivor")
    assert MigrationRecorder(connection).migration_qs.filter(app="library").count() == 2
    codenames = ["view_book", "add_book", "change_book", "delete_book", "view_contract"]
    reader.user_permissions.add(*Permission.objects.filter(
        content_type__app_label="library", codename__in=codenames,
    ))
    reader = get_user_model().objects.get(pk=reader.pk)
    expected = {f"library.{action}_author" for action in ("view", "add", "change", "delete")}
    assert reader.get_all_permissions() == expected | {f"library.{name}" for name in codenames}
    assert reader.is_active and reader.is_staff and not reader.is_superuser
    assert client.session["_auth_user_id"] == str(reader.pk)
    ursula = Author.objects.get(first_name="Ursula", last_name="Le Guin")
    first = Book.objects.create(title="A Wizard of Earthsea", price="7.99", author=ursula)
    second = Book.objects.create(title="The Dispossessed", price="9.99", author=ursula)
    contract = Contract.objects.create(title="Earthsea publishing contract", author=ursula)
    mary = Author.objects.create(first_name="Mary", last_name="Shelley")
    cascade = Book.objects.create(title="Frankenstein", price="5.99", author=mary)
    listing_url = reverse("book-list")
    listing = client.get(listing_url)
    assert listing.status_code == 200
    document = html.fromstring(listing.content)
    for book in (first, second, cascade):
        assert book.title in document.text_content()
        detail = action_link(listing, "detail", book.pk)
        response = client.get(detail)
        assert response.status_code == 200
        text = html.fromstring(response.content).text_content()
        assert book.title in text and str(book.author) in text and book.price in text
    (home,) = document.xpath('//ol[contains(@class, "breadcrumb")]//a[normalize-space(.)="Home"]/@href')
    assert home == reverse("home") == "/"
    assert client.get(home).status_code == 200

    create = action_link(listing, "create")
    form_page = client.get(create)
    assert form_page.status_code == 200
    (form,) = html.fromstring(form_page.content).xpath('//form[.//*[@name="title"]]')
    for name in ("title", "author", "price"):
        assert form.xpath('.//*[@name=$name]', name=name)
    created = client.post(urljoin(create, form.get("action") or create), {
        "title": "Temporary notebook", "author": str(mary.pk), "price": "3.50",
    })
    assert created.status_code == 302 and client.get(created.url).status_code == 200
    book = Book.objects.get(title="Temporary notebook", author=mary, price=Decimal("3.50"))
    update = action_link(client.get(listing_url), "update", book.pk)
    update_page = client.get(update)
    assert update_page.status_code == 200
    (form,) = html.fromstring(update_page.content).xpath('//form[.//*[@name="title"]]')
    assert form.xpath('.//*[@name="title"]/@value') == ["Temporary notebook"]
    assert form.xpath('.//*[@name="price"]/@value') == ["3.50"]
    assert form.xpath('.//select[@name="author"]/option[@selected]/@value') == [str(mary.pk)]
    updated = client.post(urljoin(update, form.get("action") or update), {
        "title": "Revised notebook", "author": str(mary.pk), "price": "4.50",
    })
    assert updated.status_code == 302 and client.get(updated.url).status_code == 200
    book.refresh_from_db()
    assert (book.title, book.price, book.author_id) == ("Revised notebook", Decimal("4.50"), mary.pk)
    delete = action_link(client.get(listing_url), "delete", book.pk)
    delete_page = client.get(delete)
    assert delete_page.status_code == 200 and book.title in delete_page.content.decode()
    (form,) = html.fromstring(delete_page.content).xpath('//form[.//*[@name="confirm"]]')
    deleted = client.post(urljoin(delete, form.get("action") or delete), {"confirm": True})
    assert deleted.status_code == 302 and client.get(deleted.url).status_code == 200
    assert not Book.objects.filter(pk=book.pk).exists()
    assert Author.objects.filter(pk=mary.pk).exists()

    for action, expected_order in (("up", [second.pk, first.pk]), ("down", [first.pk, second.pk])):
        listing = client.get(listing_url)
        assert listing.status_code == 200
        document = html.fromstring(listing.content)
        detail_url = reverse("book-detail", kwargs={"pk": second.pk})
        rows = [
            row for row in document.xpath("//tbody/tr")
            if detail_url in {urlsplit(link).path for link in row.xpath(".//a/@href")}
        ]
        assert len(rows) == 1, "Missing rendered row for the second Book"
        buttons = rows[0].xpath('.//button[@cv-key=$action]', action=action)
        assert len(buttons) == 1, f"Missing rendered Book {action} button"
        button = buttons[0]
        assert "disabled" not in button.attrib
        assert button.get("data-cv-action") == "submit-form"
        target = button.get("data-cv-target")
        assert target, f"Missing associated Book {action} form target"
        forms = document.xpath('//form[@id=$target]', target=target)
        assert len(forms) == 1, f"Missing associated Book {action} form"
        form = forms[0]
        assert form.get("method", "").lower() == "post"
        assert form.get("action"), f"Missing Book {action} form destination"
        destination = urljoin(listing_url, form.get("action"))
        match = resolve(urlsplit(destination).path)
        assert match.url_name == f"book-{action}" and str(match.kwargs["pk"]) == str(second.pk)
        before = list(Book.objects.filter(author=ursula).values_list("pk", "order"))
        moved = client.post(destination)
        assert moved.status_code == 302 and urlsplit(moved.url).path == listing_url
        assert client.get(moved.url).status_code == 200
        after = list(Book.objects.filter(author=ursula).values_list("pk", "order"))
        assert after != before and [pk for pk, order in after] == expected_order
    detail = client.get(reverse("author-detail", kwargs={"pk": ursula.pk}))
    assert detail.status_code == 200
    document = html.fromstring(detail.content)
    (count_value,) = document.xpath(
        '//small[normalize-space(.)="Number of books (computed on the view)"]/parent::div'
    )
    assert count_value.text.strip() == str(ursula.book_set.count())
    assert ursula.book_set.count() == 2

    contract_url = reverse("contract-detail", kwargs={"pk": contract.pk})
    detail = client.get(contract_url)
    assert detail.status_code == 200
    assert contract.title in detail.content.decode() and str(ursula) in detail.content.decode()
    protected_url = reverse("author-delete", kwargs={"pk": ursula.pk})
    listing = client.get(reverse("author-list"), follow=True)
    assert listing.status_code == 200
    protected_link = action_link(listing, "delete", ursula.pk)
    assert urlsplit(protected_link).path == protected_url
    (delete_link,) = html.fromstring(listing.content).xpath(
        '//a[@cv-key="delete" and @href=$url]', url=protected_link
    )
    assert delete_link.get("data-cv-modal") == "true", "Missing modal attribute on Ursula Delete link"
    assert "data-cv-modal-size" in delete_link.attrib
    before = {model: list(model.objects.order_by("pk").values()) for model in (Author, Book, Contract)}
    for modal, destination in ((False, protected_url), (True, protected_link)):
        for method in ("get", "post"):
            response = getattr(client, method)(
                destination, {"confirm": True} if method == "post" else {},
                **({"HTTP_X_CV_MODAL": "true"} if modal else {}),
            )
            assert response.status_code == (422 if modal and method == "post" else 200)
            assert (b"<!DOCTYPE html>" in response.content) == (not modal)
            document = html.fromstring(response.content)
            if modal:
                assert len(document.xpath('//div[@class="modal-body"]')) == 1
            assert contract.title in document.text_content()
            assert "Deletion is blocked" in document.text_content()
            assert not document.xpath('//a[@href=$url]', url=contract_url)
            assert not document.xpath('//a[contains(., $title)]', title=contract.title)
            assert not document.xpath('//form[.//*[@name="confirm"]]')
            assert {model: list(model.objects.order_by("pk").values()) for model in before} == before

    unprotected_url = reverse("author-delete", kwargs={"pk": mary.pk})
    preview = client.get(unprotected_url)
    assert preview.status_code == 200
    document = html.fromstring(preview.content)
    (link,) = document.xpath('//a[@href=$url]', url=reverse("book-detail", kwargs={"pk": cascade.pk}))
    assert not any(key.startswith("data-cv-modal") for key in link.attrib)
    assert b"<!DOCTYPE html>" in client.get(link.get("href")).content
    assert document.xpath('//form[.//*[@name="confirm"]]')
    assert client.post(unprotected_url, {"confirm": True}).status_code == 302
    assert not Author.objects.filter(pk=mary.pk).exists()
    assert not Book.objects.filter(pk=cascade.pk).exists()
    assert Author.objects.filter(pk=ursula.pk).exists()
    assert Book.objects.filter(author=ursula).count() == 2
    assert Contract.objects.filter(pk=contract.pk).exists()


client = Client(HTTP_HOST="localhost")
assert client.get("/").status_code == 200
assert client.get("/admin/login/").status_code == 200
anonymous = client.get("/library/author/")
assert anonymous.status_code == 302
assert anonymous.url == "/admin/login/?next=/library/author/"

user, _ = get_user_model().objects.get_or_create(
    username="tutorial-admin", defaults={"is_staff": True, "is_superuser": True}
)
user.set_password("checkpoint-only-password")
user.save()
assert client.login(username=user.username, password="checkpoint-only-password")
Author.objects.get_or_create(first_name="Ursula", last_name="Le Guin")
stage = int(sys.argv[1])
if stage >= 2:
    Author.objects.get_or_create(first_name="Octavia", last_name="Butler", defaults={"pseudonym": "Junie"})
response = client.get("/library/author/")
assert response.status_code == 200
assert "Ursula" in response.content.decode() and "Le Guin" in response.content.decode()
if stage >= 2:
    content = response.content.decode()
    assert "<table" in content
    assert "Octavia" in content and "Butler" in content and "Junie" in content
    ascending = client.get("/library/author/?sort=first_name")
    descending = client.get("/library/author/?sort=-first_name")
    assert ascending.status_code == descending.status_code == 200
    assert ascending.content.index(b"Octavia") < ascending.content.index(b"Ursula")
    assert descending.content.index(b"Ursula") < descending.content.index(b"Octavia")
if stage >= 3:
    assert_author_crud(client)
if stage >= 4:
    assert_author_detail(client, stage)
if stage >= 5:
    reader = assert_author_permissions(client)
if stage == 6:
    assert_books_and_protection(client, reader)
print("CHECKPOINT-PAGES-OK")
"""


def check_project(project, stage):
    """The clean and deliberately broken projects use precisely this same path."""
    require_clean_check(stage, run_child(project, stage, "manage.py", "check"))
    require_success(stage, run_child(project, stage, "manage.py", "makemigrations", "library", "--noinput"))
    require_success(stage, run_child(project, stage, "manage.py", "migrate", "--noinput"))
    return run_child(project, stage, "-c", PAGE_CHECK, str(stage))


@pytest.fixture(scope="session")
def checkpoint_projects(tmp_path_factory):
    checkpoints = extract_checkpoints(tutorial_documents())
    projects = {}
    for stage in REQUIRED_STAGES:
        project = tmp_path_factory.mktemp(f"tutorial-part-{stage}")
        require_success(stage, run_child(project, stage, "-m", "django", "startproject", "project", "."))
        require_success(stage, run_child(project, stage, "-m", "django", "startapp", "library"))
        for earlier, checkpoint in checkpoints.items():
            if earlier <= stage:
                apply_checkpoint(project, checkpoint)
                if "library/models.py" in checkpoint.files:
                    require_clean_check(stage, run_child(project, stage, "manage.py", "check"))
                    require_success(
                        stage, run_child(project, stage, "manage.py", "makemigrations", "library", "--noinput")
                    )
                    require_success(stage, run_child(project, stage, "manage.py", "migrate", "--noinput"))
                    if stage == 6 and earlier == 1:
                        require_success(
                            stage,
                            run_child(
                                project,
                                stage,
                                "manage.py",
                                "shell",
                                "-c",
                                "from library.models import Author; Author.objects.create("
                                "pk='00000000-0000-0000-0000-000000000669', "
                                "first_name='Migration', last_name='Survivor')",
                            ),
                        )
        projects[stage] = project
    return projects


def test_checkpoint_projects(checkpoint_projects, tmp_path):
    assert tuple(checkpoint_projects) == (1, 2, 3, 4, 5, 6)
    for stage, project in checkpoint_projects.items():
        child = check_project(project, stage)
        require_success(stage, child)
        assert "CHECKPOINT-PAGES-OK" in child.stdout, child_diagnostic(stage, child)

    broken = tmp_path / "premature-detail"
    shutil.copytree(checkpoint_projects[2], broken)
    views_path = broken / "library/views.py"
    views = views_path.read_text(encoding="utf-8")
    plain_column = "id = UUIDColumn(attrs=Table.ca.ID)"
    table_import = "from crud_views.lib.table import Table, UUIDColumn\n"
    assert views.count(plain_column) == views.count(table_import) == 1
    views = views.replace(table_import, "from crud_views.lib.table import Table, UUIDLinkDetailColumn\n")
    views = views.replace(plain_column, "id = UUIDLinkDetailColumn(attrs=Table.ca.ID)")
    views_path.write_text(views, encoding="utf-8")
    failed = check_project(broken, 2)
    assert failed.returncode != 0, child_diagnostic(2, failed)
    assert "key detail not registered at author" in failed.stderr, child_diagnostic(2, failed)
    require_success(2, check_project(checkpoint_projects[2], 2))
    print("CHECKPOINT-BUILDS: 6 fresh projects; 1 copied Part 2 mutation; clean Part 2 recheck")


def marked(stage=1, path="library/views.py", code="value = 1\n", settings=False):
    marker = f"cv-tutorial-settings: part-{stage}" if settings else f"cv-tutorial: part-{stage} {path}"
    return f"<!-- {marker} -->\n```python\n{code}```\n"


def test_extraction_published_stages():
    checkpoints = extract_checkpoints(tutorial_documents(), required_stages=())
    assert set(REQUIRED_STAGES) <= checkpoints.keys(), "Published tutorial is missing required runnable checkpoints"
    assert checkpoints[1].files.keys() == ALLOWED_PATHS
    assert checkpoints[1].settings
    for stage in REQUIRED_STAGES:
        markdown = next(text for name, text in tutorial_documents().items() if name.startswith(f"tutorial-{stage}-"))
        assert markdown.count(f"<summary>Checkpoint: your project after Part {stage}</summary>") == 1
        assert markdown.count("<details>") == markdown.count("</details>") == 1


@pytest.mark.parametrize("missing", REQUIRED_STAGES)
def test_extraction_requires_each_of_the_fixed_six_stages(missing):
    documents = {
        name: text for name, text in tutorial_documents().items() if not name.startswith(f"tutorial-{missing}-")
    }
    with pytest.raises(ValueError, match=rf"missing required stages \[{missing}\]"):
        extract_checkpoints(documents)


def test_published_checkpoints_keep_later_models_and_detail_out_of_early_parts():
    checkpoints = extract_checkpoints(tutorial_documents())
    for stage in range(1, 6):
        code = "\n".join(checkpoints[stage].files.values())
        assert not re.search(r"\b(Book|Contract|book_set|book_count|cv_book|cv_contract)\b", code)
    for stage in (1, 2, 3):
        code = checkpoints[stage].files["library/views.py"]
        assert "UUIDLinkDetailColumn" not in code
        assert "AuthorDetailView" not in code


def test_tutorial_retains_substantive_original_source_sync_fragments():
    from test_docs_sync import contains_contiguous, find_sync_blocks, significant_lines

    expected = {
        "library/models.py": ("Author", "Book", "Contract"),
        "library/seed.py": ("seed",),
        "project/views.py": ("BreadcrumbMixin",),
        "library/views.py": (
            "cv_author",
            "AuthorForm",
            "AuthorTable",
            "AuthorFilter",
            "AuthorFilterFormHelper",
            "AuthorListView",
            "AuthorCreateView",
            "AuthorUpdateView",
            "AuthorDeleteView",
            "AuthorDetailView",
            "cv_book",
            "BookForm",
            "BookTable",
            "BookListView",
            "BookUpView",
            "BookDownView",
            "cv_contract",
            "ContractDetailView",
        ),
    }
    blocks = [block for text in tutorial_documents().values() for block in find_sync_blocks(text)]
    for path, names in expected.items():
        source = (Path(__file__).parent / path).read_text()
        for node in ast.parse(source).body:
            name = node.targets[0].id if isinstance(node, ast.Assign) else getattr(node, "name", None)
            if name in names:
                end = node.end_lineno
                if name == "AuthorUpdateView":
                    # The original Part 3 fragment ends before the finished
                    # example's origin-aware success setting, which stays intact.
                    end = node.body[-2].end_lineno
                complete = significant_lines("\n".join(source.splitlines()[node.lineno - 1 : end]))
                assert any(
                    target == path and contains_contiguous(significant_lines(code), complete) for target, code in blocks
                ), (path, name)
        assert set(names) <= {
            node.targets[0].id if isinstance(node, ast.Assign) else getattr(node, "name", None)
            for node in ast.parse(source).body
        }
    source = (Path(__file__).parent / "library/urls.py").read_text()
    assert any(
        target == "library/urls.py" and contains_contiguous(significant_lines(code), significant_lines(source))
        for target, code in blocks
    )


@pytest.mark.parametrize(
    "path", ["/tmp/escape.py", "../escape.py", "library/../views.py", "project/settings.py", "other.py"]
)
def test_extraction_rejects_unsafe_or_unsupported_paths(path):
    documents = {"fixture.md": marked(path=path)}
    with pytest.raises(ValueError, match=r"fixture\.md.*part-1.*unsupported path"):
        extract_checkpoints(documents)


@pytest.mark.parametrize("stage", [0, 7, "01"])
def test_extraction_rejects_unsupported_stages(stage):
    documents = {"fixture.md": marked(stage=stage)}
    with pytest.raises(ValueError, match="unsupported stage"):
        extract_checkpoints(documents)


@pytest.mark.parametrize(
    "markdown, message",
    [
        (marked() + marked(), "duplicate path"),
        (marked(settings=True) * 2, "duplicate settings"),
        (marked(code=""), "empty fenced body"),
        (marked(code=" \n\t\n"), "empty fenced body"),
        (marked().replace("part-1", "part-one"), "malformed checkpoint marker"),
        (marked().replace("-->\n", "-->\n\n"), "orphan marker"),
        ("<!-- cv-tutorial: part-1 library/views.py -->\n", "orphan marker"),
        (marked().rsplit("```", 1)[0], "unclosed fence"),
        (marked().replace("value = 1", "<!-- cv-tutorial: part-2 library/views.py -->"), "nested marker"),
        (marked(settings=True).replace("part-1", "part-1 project/settings.py"), "unsupported path"),
    ],
)
def test_extraction_rejects_malformed_or_empty_blocks(markdown, message):
    with pytest.raises(ValueError, match=message):
        extract_checkpoints({"fixture.md": markdown})


def test_extraction_requires_stages_even_for_empty_input():
    with pytest.raises(ValueError, match="missing required stages"):
        extract_checkpoints({})


def test_extraction_rejects_missing_later_stage():
    documents = {"fixture.md": marked()}
    with pytest.raises(ValueError, match=r"fixture\.md: missing required stages \[2\]"):
        extract_checkpoints(documents, required_stages=(1, 2))


def test_extraction_preserves_text_and_applies_ordered_replacements_once(tmp_path):
    original = 'label = "José 東京"  \r\n\r\n'
    replacement = 'label = "Octavia"\n'
    documents = {
        "part-2.md": marked(2, code=replacement) + marked(2, code="SECOND = 2\n", settings=True),
        "part-1.md": marked(code=original) + marked(code="FIRST = 1\n", settings=True),
    }
    checkpoints = extract_checkpoints(documents, required_stages=(1, 2))
    assert list(checkpoints) == [1, 2]
    assert checkpoints[1].files["library/views.py"] == original
    (tmp_path / "project").mkdir()
    settings = tmp_path / "project/settings.py"
    settings.write_bytes(b"GENERATED = True\n")
    for checkpoint in checkpoints.values():
        apply_checkpoint(tmp_path, checkpoint)
    assert (tmp_path / "library/views.py").read_bytes() == replacement.encode("utf-8")
    assert settings.read_bytes() == b"GENERATED = True\n\nFIRST = 1\n\nSECOND = 2\n"


def test_extraction_rejects_collisions_across_documents_in_same_stage():
    documents = {"first.md": marked(), "second.md": marked()}
    with pytest.raises(ValueError, match=r"second\.md.*part-1.*duplicate path"):
        extract_checkpoints(documents)


def test_check_rejects_w111_even_with_success_exit():
    child = subprocess.CompletedProcess(["manage.py", "check"], 0, "", "Warning: crud_views.W111")
    with pytest.raises(AssertionError, match=r"crud_views\.W111"):
        require_clean_check(1, child)


def test_child_timeout_preserves_exception_and_stage_output(tmp_path, monkeypatch):
    timeout = subprocess.TimeoutExpired(["manage.py", "check"], 60, output="partial output", stderr="child error")

    def time_out(*args, **kwargs):
        raise timeout

    monkeypatch.setattr(subprocess, "run", time_out)
    with pytest.raises(subprocess.TimeoutExpired) as caught:
        run_child(tmp_path, 3, "manage.py", "check")
    assert caught.value is timeout
    diagnostic = "\n".join(caught.value.__notes__)
    assert "Part 3" in diagnostic
    assert "partial output" in diagnostic
    assert "child error" in diagnostic
