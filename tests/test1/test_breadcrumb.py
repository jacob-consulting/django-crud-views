"""Breadcrumb models, mixin and template tag tests."""

import pytest
from django.contrib.auth.models import Permission, User
from django.http import Http404
from django.template import Context, Template
from django.test import RequestFactory, override_settings
from django.utils.safestring import SafeString, mark_safe
from django.utils.translation import gettext_lazy
from lxml import html as lxml_html
from pydantic import ValidationError

from crud_views.lib import button_classes as bc
from crud_views.lib.breadcrumb import Breadcrumb, BreadcrumbItem
from crud_views.lib.settings import crud_views_settings
from tests.test1.app.models import Book, BookNote, Publisher


class TestBreadcrumbItem:
    def test_plain_title_without_url(self):
        item = BreadcrumbItem(title="Home")
        assert item.title == "Home"
        assert item.url_name is None
        assert item.resolve() == {"title": "Home", "url": None}

    def test_lazy_title_is_coerced(self):
        item = BreadcrumbItem(title=gettext_lazy("Home"))
        assert isinstance(item.title, str)
        assert item.title == "Home"

    def test_safe_title_stays_safe(self):
        item = BreadcrumbItem(title=mark_safe("A &amp; B"))
        assert isinstance(item.title, SafeString)

    def test_safe_title_rendered_escaped_once(self):
        html = Template("{% load crud_views %}{% cv_breadcrumb %}").render(
            Context({"cv_breadcrumb": Breadcrumb(items=(BreadcrumbItem(title=mark_safe("A &amp; B")),))})
        )
        assert "A &amp; B" in html
        assert "&amp;amp;" not in html

    def test_plain_title_rendered_escaped(self):
        html = Template("{% load crud_views %}{% cv_breadcrumb %}").render(
            Context({"cv_breadcrumb": Breadcrumb(items=(BreadcrumbItem(title="R&D"),))})
        )
        assert "R&amp;D" in html

    def test_args_and_kwargs_cleared_without_url_name(self):
        item = BreadcrumbItem(title="Home", args=(1,), kwargs={"pk": 1})
        assert item.args == ()
        assert item.kwargs == {}

    def test_args_and_kwargs_are_mutually_exclusive(self):
        with pytest.raises(ValidationError):
            BreadcrumbItem(title="X", url_name="author-detail", args=(1,), kwargs={"pk": 1})

    @pytest.mark.django_db
    def test_resolve_with_kwargs(self, author_douglas_adams):
        item = BreadcrumbItem(title="Douglas", url_name="author-detail", kwargs={"pk": author_douglas_adams.pk})
        resolved = item.resolve()
        assert resolved["title"] == "Douglas"
        assert str(author_douglas_adams.pk) in resolved["url"]

    @pytest.mark.django_db
    def test_resolve_with_args(self, author_douglas_adams):
        item = BreadcrumbItem(title="Douglas", url_name="author-detail", args=(author_douglas_adams.pk,))
        assert str(author_douglas_adams.pk) in item.resolve()["url"]


class TestBreadcrumb:
    def test_empty(self):
        assert Breadcrumb().resolve_items() == []

    def test_resolve_items_order(self):
        bc = Breadcrumb(items=(BreadcrumbItem(title="A"), BreadcrumbItem(title="B")))
        assert [i["title"] for i in bc.resolve_items()] == ["A", "B"]

    def test_items_coerced_to_tuple(self):
        bc = Breadcrumb(items=[BreadcrumbItem(title="A")])
        assert isinstance(bc.items, tuple)


class TestBreadcrumbPrefixSetting:
    def test_default_is_empty(self):
        assert crud_views_settings.breadcrumb_prefix == []

    def test_valid_prefix_produces_no_e102(self, monkeypatch):
        monkeypatch.setattr(crud_views_settings, "breadcrumb_prefix", [{"title": "Home", "url_name": "author-list"}])
        assert not [m for m in crud_views_settings.check_messages if m.id == "crud_views.E102"]

    def test_malformed_prefix_produces_e102(self, monkeypatch):
        monkeypatch.setattr(crud_views_settings, "breadcrumb_prefix", [{"url_name": "author-list"}])  # no title
        assert [m for m in crud_views_settings.check_messages if m.id == "crud_views.E102"]

    def test_non_dict_prefix_entry_produces_e102(self, monkeypatch):
        monkeypatch.setattr(crud_views_settings, "breadcrumb_prefix", ["not-a-dict"])
        assert [m for m in crud_views_settings.check_messages if m.id == "crud_views.E102"]


@pytest.fixture
def breadcrumb_actor(db):
    """Explicit reader; warm model grants outside the ancestor-row query assertions."""
    from tests.test1.app.views import cv_book_bc, cv_publisher_bc

    user = User.objects.create_user(username="breadcrumb-builder")
    user.user_permissions.add(*Permission.objects.filter(codename__in=("view_publisher", "view_book", "view_booknote")))
    user.get_all_permissions()
    # Permission vocabulary reads are separate from the two scoped label reads.
    assert cv_publisher_bc.permissions["view"]
    assert cv_book_bc.permissions["view"]
    return user


def make_view(view_class, url, obj=None, *, user, **url_kwargs):
    """Instantiate a CrudView the way Django does for a GET request."""
    view = view_class()
    request = RequestFactory().get(url)
    request.user = user
    view.setup(request, **url_kwargs)
    if obj is not None:
        view.object = obj
    return view


def titles(breadcrumb):
    return [item.title for item in breadcrumb.items]


def urls(breadcrumb):
    return [item["url"] for item in breadcrumb.resolve_items()]


@pytest.mark.django_db
class TestBreadcrumbTopLevel:
    def test_list_view_trail(self, publisher_penguin, breadcrumb_actor):
        from tests.test1.app.views import PublisherBcListView

        view = make_view(PublisherBcListView, "/publisher_bc/", user=breadcrumb_actor)
        bc = view.cv_breadcrumb()
        assert titles(bc) == ["Publishers"]
        assert urls(bc) == ["/publisher_bc/"]

    def test_detail_view_trail(self, publisher_penguin, breadcrumb_actor):
        from tests.test1.app.views import PublisherBcDetailView

        view = make_view(
            PublisherBcDetailView,
            f"/publisher_bc/{publisher_penguin.pk}/detail",
            publisher_penguin,
            pk=publisher_penguin.pk,
            user=breadcrumb_actor,
        )
        bc = view.cv_breadcrumb()
        assert titles(bc) == ["Publishers", str(publisher_penguin)]

    def test_update_view_trail_links_object_to_detail(self, publisher_penguin, breadcrumb_actor):
        from tests.test1.app.views import PublisherBcUpdateView

        view = make_view(
            PublisherBcUpdateView,
            f"/publisher_bc/{publisher_penguin.pk}/update",
            publisher_penguin,
            pk=publisher_penguin.pk,
            user=breadcrumb_actor,
        )
        bc = view.cv_breadcrumb()
        # container, object (links to detail), action label (current page)
        assert len(bc.items) == 3
        assert titles(bc)[0] == "Publishers"
        assert titles(bc)[1] == str(publisher_penguin)
        assert f"/publisher_bc/{publisher_penguin.pk}/detail" in urls(bc)[1]

    def test_create_view_trail(self, breadcrumb_actor):
        from tests.test1.app.views import PublisherBcCreateView

        view = make_view(PublisherBcCreateView, "/publisher_bc/create", user=breadcrumb_actor)
        bc = view.cv_breadcrumb()
        assert titles(bc)[0] == "Publishers"
        assert len(bc.items) == 2  # container + action label
        assert bc.items[1].url_name is None  # action label (current page) is unlinked

    def test_no_detail_view_renders_object_unlinked(self, publisher_penguin, breadcrumb_actor):
        from tests.test1.app.views import PublisherBcNodetailUpdateView

        view = make_view(
            PublisherBcNodetailUpdateView,
            f"/publisher_bc_nodetail/{publisher_penguin.pk}/update",
            publisher_penguin,
            pk=publisher_penguin.pk,
            user=breadcrumb_actor,
        )
        bc = view.cv_breadcrumb()
        object_item = bc.items[1]
        assert object_item.title == str(publisher_penguin)
        assert object_item.url_name is None

    def test_card_container_fallback(self, publisher_penguin, breadcrumb_actor):
        from tests.test1.app.views import PublisherBcCardDetailView

        view = make_view(
            PublisherBcCardDetailView,
            f"/publisher_bc_card/{publisher_penguin.pk}/detail",
            publisher_penguin,
            pk=publisher_penguin.pk,
            user=breadcrumb_actor,
        )
        bc = view.cv_breadcrumb()
        assert bc.items[0].url_name == "publisher_bc_card-card"

    def test_memoization_returns_same_object(self, publisher_penguin, breadcrumb_actor):
        from tests.test1.app.views import PublisherBcListView

        view = make_view(PublisherBcListView, "/publisher_bc/", user=breadcrumb_actor)
        assert view.cv_breadcrumb() is view.cv_breadcrumb()

    def test_context_data_contains_breadcrumb(self, client, publisher_penguin):
        response = client.get("/publisher_bc/")
        assert response.status_code == 200
        assert "cv_breadcrumb" in response.context


@pytest.mark.django_db
class TestBreadcrumbPrefix:
    def test_prefix_from_setting(self, monkeypatch, publisher_penguin, breadcrumb_actor):
        from tests.test1.app.views import PublisherBcListView

        monkeypatch.setattr(
            crud_views_settings, "breadcrumb_prefix", [{"title": "Home", "url_name": "publisher_bc-list"}]
        )
        view = make_view(PublisherBcListView, "/publisher_bc/", user=breadcrumb_actor)
        assert titles(view.cv_breadcrumb())[0] == "Home"

    def test_prefix_method_override(self, publisher_penguin, breadcrumb_actor):
        from crud_views.lib.breadcrumb import BreadcrumbItem
        from tests.test1.app.views import PublisherBcListView

        class MyView(PublisherBcListView):
            def cv_breadcrumb_prefix(self):
                return [BreadcrumbItem(title="Host"), BreadcrumbItem(title="Section")]

        view = make_view(MyView, "/publisher_bc/", user=breadcrumb_actor)
        assert titles(view.cv_breadcrumb())[:2] == ["Host", "Section"]

    def test_container_label_override(self, monkeypatch, publisher_penguin, breadcrumb_actor):
        from tests.test1.app.views import PublisherBcDetailView, PublisherBcListView

        # the override lives on the viewset's registered container view class; patch it there
        monkeypatch.setattr(PublisherBcListView, "cv_breadcrumb_container_label", "All publishers")
        view = make_view(
            PublisherBcDetailView,
            f"/publisher_bc/{publisher_penguin.pk}/detail",
            publisher_penguin,
            pk=publisher_penguin.pk,
            user=breadcrumb_actor,
        )
        assert titles(view.cv_breadcrumb())[0] == "All publishers"


@pytest.fixture
def bc_chain(db):
    publisher = Publisher.objects.create(name="Penguin BC")
    book = Book.objects.create(title="Hitchhiker BC", publisher=publisher)
    note = BookNote.objects.create(book=book, note="First note")
    return publisher, book, note


@pytest.mark.django_db
class TestBreadcrumbAncestors:
    def _note_detail_view(self, publisher, book, note, *, user):
        from tests.test1.app.views import BookNoteBcDetailView

        url = f"/publisher_bc/{publisher.pk}/book_bc/{book.pk}/booknote_bc/{note.pk}/detail"
        return make_view(
            BookNoteBcDetailView, url, note, publisher_bc_pk=publisher.pk, book_bc_pk=book.pk, pk=note.pk, user=user
        )

    def test_deep_chain_titles(self, bc_chain, breadcrumb_actor):
        publisher, book, note = bc_chain
        bc = self._note_detail_view(publisher, book, note, user=breadcrumb_actor).cv_breadcrumb()
        assert titles(bc) == [
            "Publishers",
            str(publisher),
            "Books",
            str(book),
            "Book notes",
            str(note),
        ]

    def test_deep_chain_urls_resolve(self, bc_chain, breadcrumb_actor):
        publisher, book, note = bc_chain
        bc = self._note_detail_view(publisher, book, note, user=breadcrumb_actor).cv_breadcrumb()
        resolved = bc.resolve_items()
        # ancestor object items link to their detail views with full chain kwargs
        assert resolved[1]["url"] == f"/publisher_bc/{publisher.pk}/detail/"
        assert resolved[3]["url"] == f"/publisher_bc/{publisher.pk}/book_bc/{book.pk}/detail/"
        # container items carry the chain kwargs of their level
        assert resolved[2]["url"] == f"/publisher_bc/{publisher.pk}/book_bc/"
        assert resolved[4]["url"] == f"/publisher_bc/{publisher.pk}/book_bc/{book.pk}/booknote_bc/"

    def test_child_list_view_trail(self, bc_chain, breadcrumb_actor):
        from tests.test1.app.views import BookBcListView

        publisher, _book, _note = bc_chain
        view = make_view(
            BookBcListView,
            f"/publisher_bc/{publisher.pk}/book_bc/",
            publisher_bc_pk=publisher.pk,
            user=breadcrumb_actor,
        )
        assert titles(view.cv_breadcrumb()) == ["Publishers", str(publisher), "Books"]

    def test_tampered_parent_pk_raises_404(self, bc_chain, breadcrumb_actor):
        _publisher, book, note = bc_chain
        other = Publisher.objects.create(name="Other House")
        # note's real book under a foreign publisher pk: ancestor lookup must 404, not leak
        view = self._note_detail_view(other, book, note, user=breadcrumb_actor)
        with pytest.raises(Http404):
            view.cv_breadcrumb()

    def test_ancestor_query_count(self, bc_chain, django_assert_num_queries, breadcrumb_actor):
        publisher, book, note = bc_chain
        view = self._note_detail_view(publisher, book, note, user=breadcrumb_actor)
        with django_assert_num_queries(2):  # one per ancestor level: book, publisher
            view.cv_breadcrumb()
        with django_assert_num_queries(0):  # memoized
            view.cv_breadcrumb()

    def test_ancestor_without_detail_view_is_unlinked(self, monkeypatch, bc_chain, breadcrumb_actor):
        from tests.test1.app.views import BookBcDetailView, cv_publisher_bc

        publisher, book, _note = bc_chain
        # simulate an ancestor viewset without a detail view; monkeypatch restores _views
        monkeypatch.delitem(cv_publisher_bc._views, "detail")
        view = make_view(
            BookBcDetailView,
            f"/publisher_bc/{publisher.pk}/book_bc/{book.pk}/detail",
            book,
            publisher_bc_pk=publisher.pk,
            pk=book.pk,
            user=breadcrumb_actor,
        )
        bc = view.cv_breadcrumb()
        publisher_item = next(item for item in bc.items if item.title == str(publisher))
        assert publisher_item.url_name is None


def render_breadcrumb_tag(context_dict):
    template = Template("{% load crud_views %}{% cv_breadcrumb %}")
    return template.render(Context(context_dict))


@pytest.mark.django_db
class TestBreadcrumbTag:
    def test_renders_bootstrap_markup(self, publisher_penguin):
        bc = Breadcrumb(
            items=(
                BreadcrumbItem(title="Publishers", url_name="publisher_bc-list"),
                BreadcrumbItem(title="Penguin"),
            )
        )
        html = render_breadcrumb_tag({"cv_breadcrumb": bc})
        assert '<nav aria-label="breadcrumb">' in html
        assert 'class="breadcrumb"' in html
        assert '<a href="/publisher_bc/">Publishers</a>' in html

    def test_last_item_is_active_and_unlinked_even_with_url(self):
        bc = Breadcrumb(
            items=(
                BreadcrumbItem(title="Publishers", url_name="publisher_bc-list"),
                BreadcrumbItem(title="Current", url_name="publisher_bc-list"),
            )
        )
        html = render_breadcrumb_tag({"cv_breadcrumb": bc})
        assert 'aria-current="page"' in html
        # the active (last) item must not be a link
        active_part = html.split('aria-current="page"')[1]
        assert "<a " not in active_part.split("</li>")[0]

    def test_titles_are_escaped(self):
        bc = Breadcrumb(items=(BreadcrumbItem(title="<script>x</script>"),))
        html = render_breadcrumb_tag({"cv_breadcrumb": bc})
        assert "<script>" not in html
        assert "&lt;script&gt;" in html

    def test_empty_without_mixin_context(self):
        html = render_breadcrumb_tag({})
        assert "<nav" not in html

    def test_full_page_renders_breadcrumb(self, client, publisher_penguin):
        response = client.get(f"/publisher_bc/{publisher_penguin.pk}/detail/")
        assert response.status_code == 200
        assert b'aria-label="breadcrumb"' in response.content


@pytest.mark.django_db
class TestBreadcrumbCheck:
    def _messages(self, view_class):
        return [m for check in view_class.checks() for m in check.messages()]

    def test_overridden_unregistered_key_warns_w270(self):
        from tests.test1.app.views import PublisherBcDetailView

        class Typo(PublisherBcDetailView):
            cv_breadcrumb_key_object = "detials"  # typo

        assert any(m.id == "viewset.W270" for m in self._messages(Typo))

    def test_default_key_without_detail_view_stays_silent(self):
        from tests.test1.app.views import PublisherBcNodetailUpdateView

        assert not any(m.id == "viewset.W270" for m in self._messages(PublisherBcNodetailUpdateView))

    def test_registered_key_stays_silent(self):
        from tests.test1.app.views import PublisherBcDetailView

        assert not any(m.id == "viewset.W270" for m in self._messages(PublisherBcDetailView))


@pytest.mark.django_db
class TestBreadcrumbLabel:
    """cv_breadcrumb_label_template[_code] labels the current-page item only (#271)."""

    def test_create_uses_breadcrumb_label(self, breadcrumb_actor):
        from tests.test1.app.views import PublisherBcCreateView

        class View(PublisherBcCreateView):
            cv_breadcrumb_label_template_code = "New"  # default create short label is "Create"

        bc = make_view(View, "/publisher_bc/create", user=breadcrumb_actor).cv_breadcrumb()
        assert titles(bc) == ["Publishers", "New"]

    def test_update_with_detail_uses_breadcrumb_label(self, publisher_penguin, breadcrumb_actor):
        from tests.test1.app.views import PublisherBcUpdateView

        class View(PublisherBcUpdateView):
            cv_breadcrumb_label_template_code = "Edit"

        url = f"/publisher_bc/{publisher_penguin.pk}/update"
        bc = make_view(View, url, publisher_penguin, pk=publisher_penguin.pk, user=breadcrumb_actor).cv_breadcrumb()
        assert titles(bc) == ["Publishers", str(publisher_penguin), "Edit"]

    def test_update_without_detail_uses_breadcrumb_label(self, publisher_penguin, breadcrumb_actor):
        from tests.test1.app.views import PublisherBcNodetailUpdateView

        class View(PublisherBcNodetailUpdateView):
            cv_breadcrumb_label_template_code = "Edit"

        url = f"/publisher_bc_nodetail/{publisher_penguin.pk}/update"
        bc = make_view(View, url, publisher_penguin, pk=publisher_penguin.pk, user=breadcrumb_actor).cv_breadcrumb()
        assert titles(bc)[-1] == "Edit"
        assert bc.items[1].url_name is None

    def test_breadcrumb_label_template(self, breadcrumb_actor):
        from tests.test1.app.views import PublisherBcCreateView

        class View(PublisherBcCreateView):
            cv_breadcrumb_label_template = "app/breadcrumb_label.html"

        bc = make_view(View, "/publisher_bc/create", user=breadcrumb_actor).cv_breadcrumb()
        assert titles(bc)[-1] == "Edit Publisher"

    def test_code_wins_over_template(self, breadcrumb_actor):
        from tests.test1.app.views import PublisherBcCreateView

        class View(PublisherBcCreateView):
            cv_breadcrumb_label_template = "app/breadcrumb_label.html"
            cv_breadcrumb_label_template_code = "New"

        bc = make_view(View, "/publisher_bc/create", user=breadcrumb_actor).cv_breadcrumb()
        assert titles(bc)[-1] == "New"

    def test_object_in_template_code_escaped_once(self, breadcrumb_actor):
        from tests.test1.app.views import PublisherBcUpdateView

        class View(PublisherBcUpdateView):
            cv_breadcrumb_label_template_code = "Edit {{ object }}"

        publisher = Publisher.objects.create(name="A & B")
        url = f"/publisher_bc/{publisher.pk}/update"
        title = titles(make_view(View, url, publisher, pk=publisher.pk, user=breadcrumb_actor).cv_breadcrumb())[-1]
        assert title == "Edit A &amp; B"
        assert isinstance(title, SafeString)

    def test_short_label_unchanged(self, breadcrumb_actor):
        from tests.test1.app.views import PublisherBcCreateView

        class View(PublisherBcCreateView):
            cv_breadcrumb_label_template_code = "New"

        context = make_view(View, "/publisher_bc/create", user=breadcrumb_actor).cv_get_view_context()
        assert View.cv_get_action_short_label(context=context) == "Create"
        assert View.cv_get_breadcrumb_label(context=context) == "New"

    def test_detail_view_unaffected(self, publisher_penguin, breadcrumb_actor):
        from tests.test1.app.views import PublisherBcDetailView

        class View(PublisherBcDetailView):
            cv_breadcrumb_label_template_code = "XXX"

        url = f"/publisher_bc/{publisher_penguin.pk}/detail"
        bc = make_view(View, url, publisher_penguin, pk=publisher_penguin.pk, user=breadcrumb_actor).cv_breadcrumb()
        assert titles(bc) == ["Publishers", str(publisher_penguin)]

    def test_list_view_unaffected(self, breadcrumb_actor):
        from tests.test1.app.views import PublisherBcListView

        class View(PublisherBcListView):
            cv_breadcrumb_label_template_code = "XXX"

        bc = make_view(View, "/publisher_bc/", user=breadcrumb_actor).cv_breadcrumb()
        assert titles(bc) == ["Publishers"]


class TestBreadcrumbLabelCheck:
    @staticmethod
    def _e111(view_class):
        return [m for c in view_class.checks() for m in c.messages() if m.id == "viewset.E111"]

    def test_missing_breadcrumb_label_template(self):
        from tests.test1.app.views import PublisherBcCreateView

        class View(PublisherBcCreateView):
            cv_breadcrumb_label_template = "does-not-exist.html"

        messages = self._e111(View)
        assert len(messages) == 1
        assert "does-not-exist.html" in messages[0].msg

    def test_unset_breadcrumb_label_template(self):
        from tests.test1.app.views import PublisherBcCreateView

        assert self._e111(PublisherBcCreateView) == []


# Literal output captured from the original renderer before the class-key change.
BREADCRUMB_DEFAULT_OUTPUTS = [
    ("\n"),
    (
        "\n"
        '    <nav aria-label="breadcrumb">\n'
        '        <ol class="breadcrumb">\n'
        "            \n"
        "                \n"
        '                    <li class="breadcrumb-item active" aria-current="page">A &amp; B</li>\n'
        "                \n"
        "            \n"
        "        </ol>\n"
        "    </nav>\n"
        "\n"
    ),
    (
        "\n"
        '    <nav aria-label="breadcrumb">\n'
        '        <ol class="breadcrumb">\n'
        "            \n"
        "                \n"
        '                    <li class="breadcrumb-item">\n'
        '                        <a href="/publisher_bc/">Publishers</a>\n'
        "                    </li>\n"
        "                \n"
        "            \n"
        "                \n"
        '                    <li class="breadcrumb-item">\n'
        "                        Middle &lt;text&gt;\n"
        "                    </li>\n"
        "                \n"
        "            \n"
        "                \n"
        '                    <li class="breadcrumb-item active" aria-current="page">Current</li>\n'
        "                \n"
        "            \n"
        "        </ol>\n"
        "    </nav>\n"
        "\n"
    ),
]


@pytest.fixture
def breadcrumb_classes():
    snapshot = dict(bc._THEME_BUTTON_CLASSES)
    bc.reset_button_classes_cache()
    try:
        yield
    finally:
        bc._THEME_BUTTON_CLASSES.clear()
        bc._THEME_BUTTON_CLASSES.update(snapshot)
        bc.reset_button_classes_cache()


@pytest.mark.parametrize("index", range(3))
def test_breadcrumb_default_bytes(index):
    cases = [
        (),
        (BreadcrumbItem(title="A & B"),),
        (
            BreadcrumbItem(title="Publishers", url_name="publisher_bc-list"),
            BreadcrumbItem(title="Middle <text>"),
            BreadcrumbItem(title="Current", url_name="publisher_bc-list"),
        ),
    ]
    assert render_breadcrumb_tag({"cv_breadcrumb": Breadcrumb(items=cases[index])}) == BREADCRUMB_DEFAULT_OUTPUTS[index]


def test_breadcrumb_class_registration(breadcrumb_classes):
    bc.register_button_classes({"breadcrumb:list": "breadcrumb my-0"})
    tree = lxml_html.fromstring(
        render_breadcrumb_tag({"cv_breadcrumb": Breadcrumb(items=(BreadcrumbItem(title="Here"),))})
    )
    assert tree.find("ol").get("class") == "breadcrumb my-0"
    assert tree.find("ol/li").get("class") == "breadcrumb-item active"
    assert tree.find("ol/li").get("aria-current") == "page"


BREADCRUMB_CLASSES = {
    "breadcrumb:list": "breadcrumb",
    "breadcrumb:item": "breadcrumb-item",
    "breadcrumb:item-active": "active",
}


def assert_breadcrumb_classes(classes):
    breadcrumb = Breadcrumb(
        items=(
            BreadcrumbItem(title="A & B", url_name="publisher_bc-list"),
            BreadcrumbItem(title="Middle <text>"),
            BreadcrumbItem(title="Current", url_name="publisher_bc-list"),
        )
    )
    tree = lxml_html.fromstring(render_breadcrumb_tag({"cv_breadcrumb": breadcrumb}))
    assert tree.tag == "nav"
    assert tree.attrib == {"aria-label": "breadcrumb"}
    ol = tree.find("ol")
    assert ol.attrib == {"class": classes["breadcrumb:list"]}
    items = ol.findall("li")
    assert len(items) == 3
    for index, item in enumerate(items):
        expected = {"class": classes["breadcrumb:item"]}
        if index == 2:
            expected["class"] += " " + classes["breadcrumb:item-active"]
            expected["aria-current"] = "page"
        assert item.attrib == expected
    assert items[0].find("a").attrib == {"href": "/publisher_bc/"}
    assert items[0].find("a").text == "A & B"
    assert items[1].text.strip() == "Middle <text>"
    assert items[2].text == "Current"
    assert len(tree.xpath(".//a")) == 1
    assert len(list(tree.iter())) == 6


@pytest.mark.parametrize("key", BREADCRUMB_CLASSES)
@pytest.mark.parametrize("source", ["theme", "settings", "precedence"])
@pytest.mark.parametrize("value", ["custom classes", "", None, 42, 'quoted" onmouseover="bad'])
def test_breadcrumb_class_overrides(breadcrumb_classes, key, source, value):
    if source in {"theme", "precedence"}:
        bc.register_button_classes({key: value if source == "theme" else "losing-theme"})
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES={key: value} if source != "theme" else {}):
        assert_breadcrumb_classes({**BREADCRUMB_CLASSES, key: value if isinstance(value, str) else ""})


def test_breadcrumb_current_page_independent_of_classes(breadcrumb_classes):
    with override_settings(CRUD_VIEWS_BUTTON_CLASSES=dict.fromkeys(BREADCRUMB_CLASSES, "")):
        assert_breadcrumb_classes(dict.fromkeys(BREADCRUMB_CLASSES, ""))
