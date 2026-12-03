import pytest

from tests.lib.helper.guardian import user_guardian_object_perm


@pytest.fixture
def guardian_protected_destination(monkeypatch, settings):
    """Real nested Guardian callback, selected by the unchanged public URL hook."""
    from types import ModuleType, SimpleNamespace

    from django.http import HttpResponse
    from django.test import RequestFactory
    from django.urls import clear_url_caches, resolve

    from crud_views.lib.viewset import _REGISTRY, ParentViewSet
    from crud_views_guardian.lib.views import GuardianDetailViewPermissionRequired
    from crud_views_guardian.lib.viewset import GuardianViewSet
    from tests.test1.app.models import Contract
    from tests.test1.app.views import PublisherCascadeDeleteView, cv_publisher

    monkeypatch.setattr(
        "crud_views.lib.viewset._REGISTRY",
        {name: viewset for name, viewset in _REGISTRY.items() if viewset.model is not Contract},
    )
    viewset = GuardianViewSet(
        model=Contract,
        name="protected_guardian_target",
        parent=ParentViewSet(name=cv_publisher.name, attribute="publisher"),
    )
    calls = []

    class Detail(GuardianDetailViewPermissionRequired):
        cv_viewset = viewset

        @classmethod
        def cv_action_enabled(cls, user, obj=None):
            calls.append((user, obj))
            return True

        def render_to_response(self, context, **kwargs):
            return HttpResponse(f"contract:{self.object.pk}:{self.object._state.db}")

    urlconf = ModuleType("protected_guardian_urls")
    urlconf.urlpatterns = viewset.urlpatterns
    settings.ROOT_URLCONF = urlconf
    clear_url_caches()

    def bind(actor, blocker):
        request = RequestFactory().post("/different-source/?original=yes", {"confirm": "on"}, HTTP_X_CV_MODAL="true")
        request.user = actor
        request.urlconf = urlconf
        source = PublisherCascadeDeleteView()
        source.setup(request, unrelated_parent=999)
        source.object = blocker.publisher
        source.cv_link_related_objects = True
        url = source.cv_get_related_object_url(blocker)
        assert resolve(url).func.view_class is Detail
        return SimpleNamespace(source=source, target=Detail, blocker=blocker, url=url, calls=calls, viewset=viewset)

    yield bind
    clear_url_caches()


@pytest.mark.django_db
@pytest.mark.parametrize("source_global", [False, True])
@pytest.mark.parametrize("target_global", [False, True])
def test_plain_protected_guardian_independent_source_policy(
    guardian_protected_destination, user_guardian, publisher_a, monkeypatch, source_global, target_global
):
    from types import MethodType

    from django.contrib.auth.models import Permission
    from guardian.shortcuts import assign_perm

    from crud_views.lib.deletion import RelatedObjects
    from crud_views_guardian.lib.views import GuardianDeleteRelatedObjectsMixin
    from tests.test1.app.models import Contract

    blocker = Contract.objects.create(title="Source-visible", publisher=publisher_a)
    actor = user_guardian
    actor.user_permissions.add(Permission.objects.get(codename="view_contract"))
    assign_perm("view_publisher", actor, publisher_a)
    if not source_global:
        assign_perm("view_contract", actor, blocker)
    case = guardian_protected_destination(actor, blocker)
    case.source.cv_guardian_accept_global_perms = source_global
    case.source.cv_filter_related_objects = MethodType(
        GuardianDeleteRelatedObjectsMixin.cv_filter_related_objects, case.source
    )
    monkeypatch.setattr(case.target, "cv_guardian_accept_global_perms", target_global)
    assert case.source.cv_filter_related_objects(actor, RelatedObjects([], {}, [blocker])).protected == [blocker]
    monkeypatch.setattr(case.target, "setup", lambda *a, **kw: pytest.fail("Protected destination constructed"))
    assert case.source.get_context_data()["protected_objects"] == [{"obj": blocker, "url": None}]
    assert case.calls == []


@pytest.mark.django_db
@pytest.mark.parametrize("preview", [False, True])
@pytest.mark.parametrize("link", [False, True])
@pytest.mark.parametrize("modal", [False, True])
def test_plain_protected_guardian_requests(
    client_guardian, user_guardian, publisher_a, monkeypatch, preview, link, modal
):
    from django.utils.html import escape

    from tests.test1.app.models import Contract
    from tests.test1.app.views import GuardianPublisherCascadeDeleteView, cv_guardian_publisher_cascade

    user_guardian_object_perm(user_guardian, cv_guardian_publisher_cascade, "delete", publisher_a)
    visible = _contract(publisher_a, '<script>alert("visible")</script>')
    hidden = _contract(publisher_a, "Secret hidden label")
    _grant_contract(user_guardian, visible)
    view = GuardianPublisherCascadeDeleteView
    monkeypatch.setattr(view, "cv_show_related_objects", preview)
    monkeypatch.setattr(view, "cv_link_related_objects", link)
    monkeypatch.setattr(view, "cv_modal", modal)
    native = view.cv_get_related_object_url

    def url(self, obj):
        assert not isinstance(obj, Contract), "Protected blocker reached shared URL hook"
        return native(self, obj)

    monkeypatch.setattr(view, "cv_get_related_object_url", url)
    headers = {"HTTP_X_CV_MODAL": "true"} if modal else {}
    for method in ("get", "get", "post"):
        response = getattr(client_guardian, method)(
            f"/guardian_publisher_cascade/{publisher_a.pk}/delete/", {"confirm": "on"}, **headers
        )
        assert response.status_code == (422 if modal and method == "post" else 200)
        assert response.context["has_protected_objects"] is True
        if preview:
            assert response.context["protected_objects"] == [{"obj": visible, "url": None}]
        else:
            assert "protected_objects" not in response.context
        content = response.content.decode()
        assert (str(escape(visible.title)) in content) is preview
        assert "<script>alert" not in content
        assert hidden.title not in content
        assert "<form" not in content
        publisher_a.refresh_from_db()
        visible.refresh_from_db()
        hidden.refresh_from_db()


@pytest.mark.django_db
@pytest.mark.parametrize("limit", [50, None])
@pytest.mark.parametrize("visible", [False, True])
@pytest.mark.parametrize("preview", [False, True])
@pytest.mark.parametrize("modal", [False, True])
def test_guardian_delete_preview_limit_blocking(
    client_guardian, user_guardian, publisher_a, monkeypatch, limit, visible, preview, modal
):
    from tests.test1.app.models import Contract
    from tests.test1.app.views import GuardianPublisherCascadeDeleteView, cv_guardian_publisher_cascade

    user_guardian_object_perm(user_guardian, cv_guardian_publisher_cascade, "delete", publisher_a)
    blockers = [_contract(publisher_a, f"BLOCKER-{i:03d}") for i in range(60)]
    if visible:
        for obj in blockers:
            _grant_contract(user_guardian, obj)
    hidden = _contract(publisher_a, "HIDDEN-BLOCKER")
    view = GuardianPublisherCascadeDeleteView
    monkeypatch.setattr(view, "cv_delete_preview_limit", limit)
    monkeypatch.setattr(view, "cv_show_related_objects", preview)
    monkeypatch.setattr(view, "cv_link_related_objects", True)
    monkeypatch.setattr(view, "cv_modal", modal)
    monkeypatch.setattr(view, "cv_get_related_object_url", lambda *a: pytest.fail("No cascade row is visible"))
    if not preview:
        monkeypatch.setattr(view, "cv_filter_related_objects", lambda *a: pytest.fail("Preview-off filtering"))
        monkeypatch.setattr(view, "_cv_select_delete_preview", lambda *a: pytest.fail("Preview-off selection"))
    for method in ("get", "get", "post"):
        response = getattr(client_guardian, method)(
            f"/guardian_publisher_cascade/{publisher_a.pk}/delete/",
            {"confirm": "on"},
            HTTP_X_CV_MODAL="true" if modal else "false",
        )
        assert response.status_code == (422 if modal and method == "post" else 200)
        assert response.context["has_protected_objects"] is True
        content = response.content.decode()
        assert "<form" not in content
        assert hidden.title not in content
        expected = blockers[:limit] if preview and visible else []
        if preview:
            assert response.context["protected_objects"] == [{"obj": obj, "url": None} for obj in expected]
            assert response.context["related_objects"] == []
            assert response.context["delete_preview_truncated"] is (visible and limit == 50)
        else:
            for key in ("protected_objects", "related_objects", "related_summary", "delete_preview_truncated"):
                assert key not in response.context
        for obj in blockers:
            assert (obj.title in content) is (obj in expected)
        publisher_a.refresh_from_db()
        assert Contract.objects.filter(publisher=publisher_a).count() == 61


@pytest.mark.django_db
def test_delete_preview_selection_interleaved_guardian_actors(user_guardian, publisher_a):
    from django.contrib.auth.models import User
    from django.test import RequestFactory

    from tests.test1.app.views import GuardianPublisherCascadeDeleteView

    other = User.objects.create_user(username="other-preview-actor")
    blockers = [_contract(publisher_a, f"Actor-specific {i}") for i in range(3)]
    for obj in blockers[:2]:
        _grant_contract(user_guardian, obj)
    _grant_contract(other, blockers[2])
    views = []
    for actor, limit in ((user_guardian, 1), (other, None)):
        request = RequestFactory().get("/preview/")
        request.user = actor
        view = GuardianPublisherCascadeDeleteView()
        view.setup(request, pk=publisher_a.pk)
        view.object = publisher_a
        view.cv_delete_preview_limit = limit
        views.append(view)
    for view, expected, shortened in [(views[0], blockers[:1], True), (views[1], blockers[2:], False)] * 2:
        context = view.get_context_data()
        assert context["protected_objects"] == [{"obj": obj, "url": None} for obj in expected]
        assert context["related_objects"] == []
        assert context["delete_preview_truncated"] is shortened
        assert context["has_protected_objects"] is True
        assert len(view._cv_inspect_deletion().related.protected) == 3


@pytest.mark.django_db
@pytest.mark.parametrize("superuser", [False, True])
@pytest.mark.parametrize("details", [False, True])
def test_partial_provider_no_view_and_through_projection(
    client_guardian, user_guardian, publisher_a, monkeypatch, superuser, details
):
    """Provider-only blockers and through rows cannot manufacture ordinary-user view authority."""
    from django.contrib.auth.models import Permission
    from django.contrib.contenttypes.models import ContentType

    from crud_views.lib.deletion import DeletePreviewContribution
    from tests.test1.app.models import Genre, Publisher, Royalty
    from tests.test1.app.views import GuardianPublisherCascadeDeleteView, cv_guardian_publisher_cascade

    genre = Genre.objects.create(name="Surviving provider genre")
    genre.publishers.add(publisher_a)
    through = Genre.publishers.through
    row = through.objects.get(publisher=publisher_a)
    other = Publisher.objects.create(name="Provider owner")
    royalty = Royalty.objects.create(publisher=other, title="<i>Secret</i> 权利")
    assert not Permission.objects.filter(codename="view_royalty").exists()
    through_ct = ContentType.objects.filter(app_label="app", model=through._meta.model_name)
    assert not through_ct.exists()
    user_guardian.is_superuser = superuser
    user_guardian.save(update_fields=["is_superuser"])
    client_guardian.force_login(user_guardian)
    user_guardian_object_perm(user_guardian, cv_guardian_publisher_cascade, "delete", publisher_a)
    events = []

    def delete(self, *, using):
        events.append("delete")
        raise AssertionError("provider protection must block mutation")

    def provider(self, boundaries, *, using):
        assert using == "default"
        assert len(boundaries) == 1
        return [DeletePreviewContribution(boundaries[0], deleted=(row,), protected=(royalty,))]

    monkeypatch.setattr(Publisher, "delete", delete)
    monkeypatch.setattr(GuardianPublisherCascadeDeleteView, "cv_get_delete_preview", provider)
    monkeypatch.setattr(GuardianPublisherCascadeDeleteView, "cv_show_related_objects", details)
    url = f"/guardian_publisher_cascade/{publisher_a.pk}/delete/"
    for method in ("get", "get", "post"):
        response = getattr(client_guardian, method)(url, {"confirm": True} if method == "post" else {})
        assert response.status_code == 200
        assert response.context["has_protected_objects"] is True
        assert response.context["delete_preview_incomplete"] is True
        visible_royalties = _response_instances(response, Royalty)
        assert set(visible_royalties) == ({royalty} if details and superuser else set())
        if details:
            assert response.context["protected_objects"] == ([{"obj": royalty, "url": None}] if superuser else [])
            assert response.context["related_summary"] == {str(through._meta.verbose_name): 1}
            assert bool(_response_instances(response, through)) is superuser
        else:
            assert "protected_objects" not in response.context
            assert _response_instances(response, through) == []
        assert "This preview is incomplete." in response.content.decode()
        assert "<form" not in response.content.decode()
        assert "<i>Secret</i>" not in response.content.decode()
        assert ("&lt;i&gt;Secret&lt;/i&gt; 权利" in response.content.decode()) is (details and superuser)
        assert not through_ct.exists()
        assert events == []


@pytest.mark.django_db
def test_guardian_per_object_filtering(client_guardian, user_guardian, cv_guardian_publisher, publisher_a):
    """Guardian delete view filters related objects by per-object view permission."""
    from tests.test1.app.models import Book
    from tests.test1.app.views import cv_guardian_book, cv_guardian_publisher_cascade

    book_visible = Book.objects.create(title="Visible Book", publisher=publisher_a)
    Book.objects.create(title="Hidden Book", publisher=publisher_a)

    # Grant per-object delete on publisher (needed to access the delete page)
    user_guardian_object_perm(user_guardian, cv_guardian_publisher_cascade, "delete", publisher_a)
    # Grant per-object view on only one book
    user_guardian_object_perm(user_guardian, cv_guardian_book, "view", book_visible)

    pk = publisher_a.pk
    response = client_guardian.get(f"/guardian_publisher_cascade/{pk}/delete/")
    assert response.status_code == 200
    content = response.content.decode()
    assert "Visible Book" in content
    assert "Hidden Book" not in content


@pytest.mark.django_db
def test_guardian_delete_still_works(client_guardian, user_guardian, cv_guardian_publisher, publisher_a):
    """Guardian delete with cv_show_related_objects=True still deletes successfully."""
    from tests.test1.app.models import Publisher
    from tests.test1.app.views import cv_guardian_publisher_cascade

    user_guardian_object_perm(user_guardian, cv_guardian_publisher_cascade, "delete", publisher_a)
    pk = publisher_a.pk
    response = client_guardian.post(f"/guardian_publisher_cascade/{pk}/delete/", {"confirm": True})
    assert response.status_code == 302
    assert not Publisher.objects.filter(pk=pk).exists()


# ── cv_filter_related_objects, called directly ────────────────────────────────


@pytest.mark.django_db
@pytest.mark.parametrize("actor_mode", ["ordinary", "superuser", "inactive-superuser", "unauthenticated-superuser"])
def test_permitted_pks_through_actor_modes_never_create_content_type(user_guardian, publisher_a, actor_mode):
    """Through-table projection must neither grant spoofed authority nor insert a ContentType on a read."""
    from types import SimpleNamespace

    from django.contrib.contenttypes.models import ContentType

    from crud_views_guardian.lib.views import _PermittedPks
    from tests.test1.app.models import Genre

    genre = Genre.objects.create(name="Through Genre")
    genre.publishers.add(publisher_a)
    through = Genre.publishers.through
    through_pk = through.objects.get(publisher=publisher_a).pk
    content_types = ContentType.objects.filter(app_label=Genre._meta.app_label, model=through._meta.model_name)
    assert not content_types.exists()
    actor = user_guardian
    if actor_mode == "unauthenticated-superuser":
        actor = SimpleNamespace(is_authenticated=False, is_superuser=True)
    elif actor_mode in {"superuser", "inactive-superuser"}:
        actor.is_superuser = True
        actor.is_active = actor_mode == "superuser"
        actor.save(update_fields=["is_superuser", "is_active"])

    permitted = _PermittedPks(actor, False)
    assert permitted(through, using="default") == ({through_pk} if actor_mode == "superuser" else set())
    assert not content_types.exists()


@pytest.mark.django_db
@pytest.mark.parametrize("superuser", [False, True])
def test_permitted_pks_model_without_view_permission(user_guardian, publisher_a, superuser):
    """A missing view permission denies ordinary users without breaking superuser authority."""
    from crud_views_guardian.lib.views import _PermittedPks
    from tests.test1.app.models import Royalty

    royalty = Royalty.objects.create(publisher=publisher_a, title="No View Royalty")
    user_guardian.is_superuser = superuser
    user_guardian.save(update_fields=["is_superuser"])
    assert _PermittedPks(user_guardian, False)(Royalty, using="default") == ({royalty.pk} if superuser else set())


@pytest.mark.django_db
def test_permitted_pks_proxy_uses_concrete_object_grant(user_guardian, publisher_a):
    """Proxy roots must use guardian's concrete content type for object grants."""
    from guardian.shortcuts import assign_perm

    from crud_views_guardian.lib.views import _PermittedPks
    from tests.test1.app.models import PublisherProxy

    assert _PermittedPks(user_guardian, False)(PublisherProxy, using="default") == set()
    assign_perm("view_publisher", user_guardian, publisher_a)
    assert _PermittedPks(user_guardian, False)(PublisherProxy, using="default") == {publisher_a.pk}


@pytest.mark.django_db
def test_permitted_pks_polymorphic_uses_base_object_grant(user_guardian, monkeypatch):
    """A configured polymorphic base content type must select view_vehicle for a Car."""
    from guardian.conf import settings as guardian_settings
    from guardian.shortcuts import assign_perm

    from crud_views_guardian.lib.views import _PermittedPks
    from tests.test1.app.models import Car

    monkeypatch.setattr(
        guardian_settings, "GET_CONTENT_TYPE", "polymorphic.contrib.guardian.get_polymorphic_base_content_type"
    )
    car = Car.objects.create(name="Permitted Car", doors=4)
    assert _PermittedPks(user_guardian, False)(Car, using="default") == set()
    assign_perm("view_vehicle", user_guardian, car)
    assert _PermittedPks(user_guardian, False)(Car, using="default") == {car.pk}


@pytest.mark.django_db
def test_permitted_pks_cache_is_projection_local(user_guardian, publisher_a):
    """A cached set stays stable within a projection; a fresh projection observes a new grant."""
    from guardian.shortcuts import assign_perm

    from crud_views_guardian.lib.views import _PermittedPks
    from tests.test1.app.models import Publisher

    permitted = _PermittedPks(user_guardian, False)
    initial = permitted(Publisher, using="default")
    assert initial == set()
    assert permitted(Publisher, using="default") is initial
    assign_perm("view_publisher", user_guardian, publisher_a)
    assert permitted(Publisher, using="default") is initial
    assert initial == set()
    assert _PermittedPks(user_guardian, False)(Publisher, using="default") == {publisher_a.pk}


@pytest.mark.django_db
@pytest.mark.parametrize("accept_global", [False, True])
@pytest.mark.parametrize("proxy_only", [False, True], ids=["concrete-permission", "proxy-only-permission"])
def test_permitted_pks_proxy_global_fallback(user_guardian, publisher_a, accept_global, proxy_only):
    """Fallback accepts concrete global authority; a proxy-only global permission never grants it."""
    from django.contrib.auth.models import Permission
    from django.contrib.contenttypes.models import ContentType

    from crud_views_guardian.lib.views import _PermittedPks
    from tests.test1.app.models import Publisher, PublisherProxy

    if proxy_only:
        ct = ContentType.objects.get_for_model(PublisherProxy, for_concrete_model=False)
        codename = "view_publisherproxy"
    else:
        ct = ContentType.objects.get_for_model(Publisher)
        codename = "view_publisher"
    permission = Permission.objects.get(content_type=ct, codename=codename)
    user_guardian.user_permissions.add(permission)
    assert set(user_guardian.user_permissions.all()) == {permission}
    expected = {publisher_a.pk} if accept_global and not proxy_only else set()
    assert _PermittedPks(user_guardian, accept_global)(PublisherProxy, using="default") == expected


@pytest.mark.django_db
@pytest.mark.parametrize("accept_global", [False, True])
def test_permitted_pks_polymorphic_global_fallback(user_guardian, monkeypatch, accept_global):
    """Only base-model global view authority participates in configured polymorphic fallback."""
    from django.contrib.auth.models import Permission
    from django.contrib.contenttypes.models import ContentType
    from guardian.conf import settings as guardian_settings

    from crud_views_guardian.lib.views import _PermittedPks
    from tests.test1.app.models import Car, Vehicle

    monkeypatch.setattr(
        guardian_settings, "GET_CONTENT_TYPE", "polymorphic.contrib.guardian.get_polymorphic_base_content_type"
    )
    car = Car.objects.create(name="Global Car", doors=4)
    ct = ContentType.objects.get_for_model(Vehicle)
    permission = Permission.objects.get(content_type=ct, codename="view_vehicle")
    user_guardian.user_permissions.add(permission)
    assert set(user_guardian.user_permissions.all()) == {permission}
    assert _PermittedPks(user_guardian, accept_global)(Car, using="default") == ({car.pk} if accept_global else set())


def _contract(publisher, title):
    from tests.test1.app.models import Contract

    return Contract.objects.create(title=title, publisher=publisher)


def _grant_contract(user, contract):
    from tests.test1.app.views import cv_contract

    user_guardian_object_perm(user, cv_contract, "view", contract)


@pytest.mark.django_db
def test_filter_related_objects_empty_tree_still_filters_protected(user_guardian, publisher_a):
    """No empty-tree shortcut: a protected-only projection is filtered by object permission, in order,
    without mutating the source collection."""
    from crud_views.lib.views.delete import RelatedObjects
    from crud_views_guardian.lib.views import GuardianDeleteRelatedObjectsMixin

    first, hidden, last = _contract(publisher_a, "C"), _contract(publisher_a, "A"), _contract(publisher_a, "B")
    _grant_contract(user_guardian, first)
    _grant_contract(user_guardian, last)
    source = [first, hidden, last]
    related = RelatedObjects(tree=[], summary={}, protected=source)

    mixin = GuardianDeleteRelatedObjectsMixin()
    result = mixin.cv_filter_related_objects(user_guardian, related)

    assert result.tree == []
    assert result.summary == {}
    assert result.protected == [first, last]
    assert related.protected is source
    assert source == [first, hidden, last]
    # idempotent: a second projection yields the same permitted subsequence
    assert mixin.cv_filter_related_objects(user_guardian, related).protected == [first, last]

    empty = RelatedObjects(tree=[], summary={}, protected=[])
    assert mixin.cv_filter_related_objects(user_guardian, empty) == RelatedObjects(tree=[], summary={}, protected=[])


@pytest.mark.django_db
def test_filter_related_objects_hides_unpermitted_and_keeps_structure(
    user_guardian, cv_guardian_publisher, publisher_a, publisher_b
):
    """Permitted objects stay, unpermitted ones become None, non-model entries
    (e.g. the string labels Django's collector emits) and nesting are preserved;
    protected objects are projected by their own object permission."""
    from crud_views.lib.views.delete import RelatedObjects
    from crud_views_guardian.lib.views import GuardianDeleteRelatedObjectsMixin

    user_guardian_object_perm(user_guardian, cv_guardian_publisher, "view", publisher_a)
    visible, hidden = _contract(publisher_a, "Visible Contract"), _contract(publisher_b, "Hidden Contract")
    _grant_contract(user_guardian, visible)
    related = RelatedObjects(
        tree=[publisher_a, ["label", publisher_b, [publisher_a]], None],
        summary={"x": 1},
        protected=[hidden, visible],
    )

    result = GuardianDeleteRelatedObjectsMixin().cv_filter_related_objects(user_guardian, related)

    assert result.tree == [publisher_a, ["label", None, [publisher_a]], None]
    assert result.summary == {"x": 1}
    assert result.protected == [visible]
    assert related.protected == [hidden, visible]


@pytest.mark.django_db
def test_filter_related_objects_identical_labels_keep_object_identity(user_guardian, publisher_a):
    """Two protected objects with the same label: only the granted one (by pk) survives."""
    from crud_views.lib.views.delete import RelatedObjects
    from crud_views_guardian.lib.views import GuardianDeleteRelatedObjectsMixin

    granted, ungranted = _contract(publisher_a, "Same Title"), _contract(publisher_a, "Same Title")
    _grant_contract(user_guardian, granted)
    related = RelatedObjects(tree=[], summary={}, protected=[ungranted, granted])
    result = GuardianDeleteRelatedObjectsMixin().cv_filter_related_objects(user_guardian, related)
    assert [obj.pk for obj in result.protected] == [granted.pk]


# ── protected previews through real Guardian requests (D-07/D-08) ─────────────

DANGER_ALERT = 'class="alert alert-danger" role="alert"'
BLOCKED_HEADING = "Deletion is blocked by protected relationships"
BLOCKED_LIST_HEADING = BLOCKED_HEADING + ":"
BLOCKED_SENTENCE = "Other objects still reference this one; remove or reassign them before deleting it."


def _norm(html: str) -> str:
    import re

    return re.sub(r"\s+", " ", html)


def _response_instances(response, model) -> list:
    def walk(value, depth=0):
        if depth > 8:
            return []
        if isinstance(value, model):
            return [value]
        if isinstance(value, dict):
            return [hit for v in value.values() for hit in walk(v, depth + 1)]
        if isinstance(value, (list, tuple, set)):
            return [hit for v in value for hit in walk(v, depth + 1)]
        return []

    return [hit for layer in response.context for hit in walk(layer.flatten())]


def _context_contracts(response) -> list:
    from tests.test1.app.models import Contract

    return _response_instances(response, Contract)


def _delete_page(client, publisher, **kwargs):
    return client.get(f"/guardian_publisher_cascade/{publisher.pk}/delete/", **kwargs)


@pytest.mark.django_db
@pytest.mark.parametrize("operation", ["get", "modal", "post"])
@pytest.mark.parametrize("superuser", [False, True], ids=["object-granted", "superuser"])
def test_guardian_m2m_delete_preview_and_post(
    client_guardian, user_guardian, cv_guardian_publisher, publisher_a, monkeypatch, superuser, operation
):
    """M2M through rows cannot crash previews or POST; only active superusers see their labels."""
    from django.contrib.auth.models import User

    from tests.test1.app.models import Genre, Publisher
    from tests.test1.app.views import GuardianPublisherCascadeDeleteView, cv_guardian_publisher_cascade

    if superuser:
        actor = User.objects.create_superuser(username="m2m_superuser", email="", password="password")
        client_guardian.force_login(actor)
    else:
        user_guardian_object_perm(user_guardian, cv_guardian_publisher_cascade, "delete", publisher_a)
    genre = Genre.objects.create(name="Surviving Genre")
    genre.publishers.add(publisher_a)
    through = Genre.publishers.through
    through_row = through.objects.get(publisher=publisher_a)
    publisher_pk, through_pk = publisher_a.pk, through_row.pk

    if operation == "post":
        response = client_guardian.post(f"/guardian_publisher_cascade/{publisher_pk}/delete/", {"confirm": True})
        assert response.status_code == 302
        assert not Publisher.objects.filter(pk=publisher_pk).exists()
        assert not through.objects.filter(pk=through_pk).exists()
        assert Genre.objects.filter(pk=genre.pk).exists()
    else:
        headers = {}
        if operation == "modal":
            monkeypatch.setattr(GuardianPublisherCascadeDeleteView, "cv_modal", True)
            headers["X-CV-Modal"] = "true"
        response = _delete_page(client_guardian, publisher_a, headers=headers)
        assert response.status_code == 200
        assert response.context["has_protected_objects"] is False
        content = _norm(response.content.decode())
        if superuser:
            assert through_row in _response_instances(response, through)
            assert str(through_row) in content
        else:
            assert _response_instances(response, through) == []
            assert str(through_row) not in content


@pytest.mark.django_db
@pytest.mark.parametrize("superuser", [False, True], ids=["object-granted", "superuser"])
def test_guardian_protected_model_without_view_permission(
    client_guardian, user_guardian, cv_guardian_publisher, publisher_a, superuser
):
    """A no-view model stays blocked, with labels hidden for ordinary users and visible to superusers."""
    from django.contrib.auth.models import Permission, User

    from tests.test1.app.models import Royalty
    from tests.test1.app.views import cv_guardian_publisher_cascade

    royalty = Royalty.objects.create(publisher=publisher_a, title="Secret Royalty")
    assert not Permission.objects.filter(
        content_type__app_label=Royalty._meta.app_label,
        content_type__model=Royalty._meta.model_name,
        codename="view_royalty",
    ).exists()
    if superuser:
        actor = User.objects.create_superuser(username="royalty_superuser", email="", password="password")
        client_guardian.force_login(actor)
    else:
        user_guardian_object_perm(user_guardian, cv_guardian_publisher_cascade, "delete", publisher_a)
    response = _delete_page(client_guardian, publisher_a)
    assert response.status_code == 200
    assert response.context["has_protected_objects"] is True
    content = _norm(response.content.decode())
    if superuser:
        assert response.context["protected_objects"] == [{"obj": royalty, "url": None}]
        assert royalty in _response_instances(response, Royalty)
        assert royalty.title in content
    else:
        assert response.context["protected_objects"] == []
        assert _response_instances(response, Royalty) == []
        assert royalty.title not in content
    assert content.count(DANGER_ALERT) == 1


@pytest.mark.django_db
def test_guardian_protected_only_hidden_keeps_single_notice(
    client_guardian, user_guardian, cv_guardian_publisher, publisher_a
):
    from tests.test1.app.views import cv_guardian_publisher_cascade

    user_guardian_object_perm(user_guardian, cv_guardian_publisher_cascade, "delete", publisher_a)
    _contract(publisher_a, "Secret Contract")
    response = _delete_page(client_guardian, publisher_a)
    assert response.status_code == 200
    assert response.context["related_summary"] == {}
    assert response.context["protected_objects"] == []
    assert response.context["has_protected_objects"] is True
    assert _context_contracts(response) == []
    content = _norm(response.content.decode())
    assert content.count(DANGER_ALERT) == 1
    assert BLOCKED_HEADING in content
    assert BLOCKED_LIST_HEADING not in content
    assert BLOCKED_SENTENCE in content
    assert "<form" not in content
    assert "Secret Contract" not in content


@pytest.mark.django_db
def test_guardian_protected_only_hidden_modal(
    client_guardian, user_guardian, cv_guardian_publisher, publisher_a, monkeypatch
):
    from tests.test1.app.views import GuardianPublisherCascadeDeleteView, cv_guardian_publisher_cascade

    monkeypatch.setattr(GuardianPublisherCascadeDeleteView, "cv_modal", True)
    user_guardian_object_perm(user_guardian, cv_guardian_publisher_cascade, "delete", publisher_a)
    _contract(publisher_a, "Secret Contract")
    response = _delete_page(client_guardian, publisher_a, headers={"X-CV-Modal": "true"})
    assert response.status_code == 200
    assert response.context["has_protected_objects"] is True
    assert _context_contracts(response) == []
    content = _norm(response.content.decode())
    assert content.count(DANGER_ALERT) == 1
    assert BLOCKED_LIST_HEADING not in content
    assert BLOCKED_SENTENCE in content
    assert "<form" not in content
    assert "Secret Contract" not in content


@pytest.mark.django_db
def test_guardian_protected_partial_grant_keeps_order_and_aggregates(
    client_guardian, user_guardian, cv_guardian_publisher, publisher_a
):
    from tests.test1.app.models import Book
    from tests.test1.app.views import cv_guardian_publisher_cascade

    user_guardian_object_perm(user_guardian, cv_guardian_publisher_cascade, "delete", publisher_a)
    Book.objects.create(title="Cascade Book", publisher=publisher_a)
    visible = _contract(publisher_a, "Visible Contract")
    _contract(publisher_a, "Hidden Contract")
    _grant_contract(user_guardian, visible)
    response = _delete_page(client_guardian, publisher_a)
    assert response.status_code == 200
    assert response.context["protected_objects"] == [{"obj": visible, "url": None}]
    assert response.context["has_protected_objects"] is True
    assert response.context["related_summary"] == {"book": 1}
    content = _norm(response.content.decode())
    assert content.count(DANGER_ALERT) == 1
    assert "<li>Visible Contract</li>" in content
    assert BLOCKED_LIST_HEADING in content
    assert BLOCKED_SENTENCE not in content
    assert "<form" not in content
    assert "Hidden Contract" not in content


@pytest.mark.django_db
def test_guardian_protected_full_grant_and_group_grant(
    client_guardian, user_guardian, cv_guardian_publisher, publisher_a
):
    from django.contrib.auth.models import Group
    from guardian.shortcuts import assign_perm

    from tests.test1.app.views import cv_contract, cv_guardian_publisher_cascade

    user_guardian_object_perm(user_guardian, cv_guardian_publisher_cascade, "delete", publisher_a)
    by_user, by_group = _contract(publisher_a, "User Contract"), _contract(publisher_a, "Group Contract")
    _grant_contract(user_guardian, by_user)
    group = Group.objects.create(name="contract_viewers")
    user_guardian.groups.add(group)
    assign_perm(cv_contract.permissions["view"], group, by_group)
    response = _delete_page(client_guardian, publisher_a)
    assert sorted(response.context["protected_objects"], key=lambda entry: entry["obj"].pk) == [
        {"obj": by_user, "url": None},
        {"obj": by_group, "url": None},
    ]
    content = _norm(response.content.decode())
    assert content.count(DANGER_ALERT) == 1
    assert "User Contract" in content
    assert "Group Contract" in content


@pytest.mark.django_db
def test_guardian_protected_object_grant_needs_no_global_permission(
    client_guardian, user_guardian, cv_guardian_publisher, publisher_a
):
    """An object grant keeps its label even without the model-level view permission (no core re-filter)."""
    from tests.test1.app.views import cv_guardian_publisher_cascade

    user_guardian_object_perm(user_guardian, cv_guardian_publisher_cascade, "delete", publisher_a)
    contract = _contract(publisher_a, "Object Granted Contract")
    _grant_contract(user_guardian, contract)
    assert not user_guardian.has_perm("app.view_contract")
    response = _delete_page(client_guardian, publisher_a)
    assert response.context["protected_objects"] == [{"obj": contract, "url": None}]


@pytest.mark.django_db
def test_guardian_protected_global_permission_follows_view_fallback(
    client_guardian, user_guardian, cv_guardian_publisher, publisher_a, monkeypatch
):
    """A global view_contract only reveals labels when the delete view accepts global permissions."""
    from django.contrib.auth.models import Permission

    from tests.test1.app.views import GuardianPublisherCascadeDeleteView, cv_guardian_publisher_cascade

    user_guardian_object_perm(user_guardian, cv_guardian_publisher_cascade, "delete", publisher_a)
    contract = _contract(publisher_a, "Globally Visible Contract")
    user_guardian.user_permissions.add(Permission.objects.get(codename="view_contract"))

    strict = _delete_page(client_guardian, publisher_a)
    assert strict.context["protected_objects"] == []
    assert strict.context["has_protected_objects"] is True
    assert "Globally Visible Contract" not in strict.content.decode()

    monkeypatch.setattr(GuardianPublisherCascadeDeleteView, "cv_guardian_accept_global_perms", True)
    fallback = _delete_page(client_guardian, publisher_a)
    assert fallback.context["protected_objects"] == [{"obj": contract, "url": None}]
    assert "Globally Visible Contract" in fallback.content.decode()


@pytest.mark.django_db
def test_guardian_protected_label_escaped(client_guardian, user_guardian, cv_guardian_publisher, publisher_a):
    from tests.test1.app.views import cv_guardian_publisher_cascade

    user_guardian_object_perm(user_guardian, cv_guardian_publisher_cascade, "delete", publisher_a)
    contract = _contract(publisher_a, "<script>alert('Ünïcødé')</script>")
    _grant_contract(user_guardian, contract)
    content = _delete_page(client_guardian, publisher_a).content.decode()
    assert "<script>alert(" not in content
    assert "&lt;script&gt;alert(&#x27;Ünïcødé&#x27;)&lt;/script&gt;" in content


@pytest.mark.django_db
def test_guardian_protected_revocation_applies_next_request(
    client_guardian, user_guardian, cv_guardian_publisher, publisher_a
):
    from guardian.shortcuts import remove_perm

    from tests.test1.app.views import cv_contract, cv_guardian_publisher_cascade

    user_guardian_object_perm(user_guardian, cv_guardian_publisher_cascade, "delete", publisher_a)
    contract = _contract(publisher_a, "Revocable Contract")
    _grant_contract(user_guardian, contract)
    assert "Revocable Contract" in _delete_page(client_guardian, publisher_a).content.decode()

    remove_perm(cv_contract.permissions["view"], user_guardian, contract)
    response = _delete_page(client_guardian, publisher_a)
    assert response.context["protected_objects"] == []
    assert response.context["has_protected_objects"] is True
    content = _norm(response.content.decode())
    assert "Revocable Contract" not in content
    assert content.count(DANGER_ALERT) == 1


@pytest.mark.django_db
@pytest.mark.parametrize("modal", [False, True])
def test_guardian_database_protect_post_returns_blocked_response_and_keeps_storage(
    client_guardian, user_guardian, cv_guardian_publisher, publisher_a, monkeypatch, modal
):
    from tests.test1.app.models import Contract, Publisher
    from tests.test1.app.views import GuardianPublisherCascadeDeleteView, cv_guardian_publisher_cascade

    monkeypatch.setattr(GuardianPublisherCascadeDeleteView, "cv_modal", True)
    calls = []
    monkeypatch.setattr(
        GuardianPublisherCascadeDeleteView, "cv_form_valid_hook", lambda self, context: calls.append("success")
    )
    monkeypatch.setattr(
        GuardianPublisherCascadeDeleteView, "cv_on_commit", lambda self, context: calls.append("commit")
    )
    user_guardian_object_perm(user_guardian, cv_guardian_publisher_cascade, "delete", publisher_a)
    contract = _contract(publisher_a, "Secret Contract")
    response = client_guardian.post(
        f"/guardian_publisher_cascade/{publisher_a.pk}/delete/",
        {"confirm": True},
        headers={"X-CV-Modal": "true"} if modal else {},
    )
    assert response.status_code == (422 if modal else 200)
    assert "<form" not in response.content.decode()
    assert BLOCKED_SENTENCE in response.content.decode()
    assert calls == []
    assert Publisher.objects.filter(pk=publisher_a.pk).exists()
    assert Contract.objects.filter(pk=contract.pk).exists()


# ── AUTH-01: HTTP DELETE is rejected before object lookup (D-01/D-02) ─────────


def _allow(response) -> set[str]:
    return {m.strip() for m in response.headers.get("Allow", "").split(",") if m.strip()}


def _spy_get_object(monkeypatch, view_class) -> list:
    calls = []
    original = view_class.get_object

    def spy(self, *args, **kwargs):
        calls.append(self.request.method)
        return original(self, *args, **kwargs)

    monkeypatch.setattr(view_class, "get_object", spy)
    return calls


@pytest.mark.django_db
def test_guardian_http_delete_rejected_with_grant(
    client_guardian, user_guardian, cv_guardian_publisher, publisher_a, monkeypatch
):
    from tests.test1.app.models import Publisher
    from tests.test1.app.views import GuardianPublisherCascadeDeleteView, cv_guardian_publisher_cascade

    user_guardian_object_perm(user_guardian, cv_guardian_publisher_cascade, "delete", publisher_a)
    lookups = _spy_get_object(monkeypatch, GuardianPublisherCascadeDeleteView)
    response = client_guardian.delete(f"/guardian_publisher_cascade/{publisher_a.pk}/delete/")
    assert response.status_code == 405
    assert "DELETE" not in _allow(response)
    assert {"GET", "POST", "OPTIONS"} <= _allow(response)
    assert lookups == []
    assert Publisher.objects.filter(pk=publisher_a.pk).exists()


@pytest.mark.django_db
def test_guardian_http_delete_rejected_without_grant_or_target(
    client_guardian, user_guardian, cv_guardian_publisher, publisher_a, monkeypatch
):
    """Active top-level Guardian actors reach 405 before object lookup, regardless of grant or target existence."""
    from tests.test1.app.models import Publisher
    from tests.test1.app.views import GuardianPublisherCascadeDeleteView

    lookups = _spy_get_object(monkeypatch, GuardianPublisherCascadeDeleteView)
    assert client_guardian.delete(f"/guardian_publisher_cascade/{publisher_a.pk}/delete/").status_code == 405
    assert client_guardian.delete("/guardian_publisher_cascade/999999/delete/").status_code == 405
    assert lookups == []
    assert Publisher.objects.filter(pk=publisher_a.pk).exists()


@pytest.mark.django_db
def test_guardian_http_delete_anonymous_keeps_login_redirect(client, cv_guardian_publisher, publisher_a):
    from tests.test1.app.models import Publisher

    response = client.delete(f"/guardian_publisher_cascade/{publisher_a.pk}/delete/")
    assert response.status_code == 302
    assert "login" in response.headers["Location"]
    assert Publisher.objects.filter(pk=publisher_a.pk).exists()


@pytest.mark.django_db
def test_guardian_options_and_restored_method_omit_delete(
    client_guardian, user_guardian, cv_guardian_publisher, publisher_a, monkeypatch
):
    from django.views.generic import View

    from tests.test1.app.models import Publisher
    from tests.test1.app.views import GuardianPublisherCascadeDeleteView, cv_guardian_publisher_cascade

    user_guardian_object_perm(user_guardian, cv_guardian_publisher_cascade, "delete", publisher_a)
    url = f"/guardian_publisher_cascade/{publisher_a.pk}/delete/"
    default_options = client_guardian.options(url)
    assert default_options.status_code == 200
    assert "DELETE" not in _allow(default_options)

    monkeypatch.setattr(GuardianPublisherCascadeDeleteView, "http_method_names", list(View.http_method_names))
    lookups = _spy_get_object(monkeypatch, GuardianPublisherCascadeDeleteView)
    response = client_guardian.delete(url)
    assert response.status_code == 405
    assert "DELETE" not in _allow(response)
    options = client_guardian.options(url)
    assert "DELETE" not in _allow(options)
    assert _allow(options) == _allow(response) == _allow(default_options)
    assert lookups == []
    assert Publisher.objects.filter(pk=publisher_a.pk).exists()


@pytest.mark.django_db
def test_registered_guardian_class_restoring_delete_stays_guarded(
    client_guardian, user_guardian, cv_guardian_publisher, publisher_a, monkeypatch
):
    """A18/A22: the registered Guardian delete class, patched to list "delete" again, inherits the guard."""
    from django.views import generic
    from django.views.generic import View
    from django.views.generic.edit import DeletionMixin

    from crud_views.lib.view import CrudView
    from crud_views.lib.views.delete import _DeleteMethodGuardMixin
    from tests.test1.app.models import Publisher
    from tests.test1.app.views import GuardianPublisherCascadeDeleteView, cv_guardian_publisher_cascade

    mro = GuardianPublisherCascadeDeleteView.__mro__
    assert mro.index(CrudView) < mro.index(_DeleteMethodGuardMixin) < mro.index(generic.DeleteView)
    user_guardian_object_perm(user_guardian, cv_guardian_publisher_cascade, "delete", publisher_a)
    original = GuardianPublisherCascadeDeleteView.http_method_names
    url = f"/guardian_publisher_cascade/{publisher_a.pk}/delete/"
    with monkeypatch.context() as patch:
        patch.setattr(GuardianPublisherCascadeDeleteView, "http_method_names", [*View.http_method_names])
        entered = []
        raw_delete = DeletionMixin.delete
        patch.setattr(
            DeletionMixin,
            "delete",
            lambda self, request, *a, **kw: entered.append(1) or raw_delete(self, request, *a, **kw),
        )
        lookups = _spy_get_object(patch, GuardianPublisherCascadeDeleteView)
        for _ in range(2):
            response = client_guardian.delete(url)
            assert response.status_code == 405
            assert "DELETE" not in _allow(response)
        assert "DELETE" not in _allow(client_guardian.options(url))
        assert entered == []
        assert lookups == []
    assert GuardianPublisherCascadeDeleteView.http_method_names is original
    assert "delete" not in GuardianPublisherCascadeDeleteView.http_method_names
    assert Publisher.objects.filter(pk=publisher_a.pk).exists()
