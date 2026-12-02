import pytest

from tests.lib.helper.guardian import user_guardian_object_perm

# ── Object-level enforcement: detail/update/delete ──────────────────────────


@pytest.mark.django_db
def test_object_perm_granted_detail(client_guardian, user_guardian, cv_guardian_author, author_douglas_adams):
    user_guardian_object_perm(user_guardian, cv_guardian_author, "view", author_douglas_adams)
    pk = author_douglas_adams.pk
    response = client_guardian.get(f"/guardian_author/{pk}/detail/")
    assert response.status_code == 200


@pytest.mark.django_db
def test_object_perm_denied_detail(client_guardian, author_douglas_adams):
    pk = author_douglas_adams.pk
    response = client_guardian.get(f"/guardian_author/{pk}/detail/")
    assert response.status_code == 403


@pytest.mark.django_db
def test_object_perm_granted_update(client_guardian, user_guardian, cv_guardian_author, author_douglas_adams):
    user_guardian_object_perm(user_guardian, cv_guardian_author, "change", author_douglas_adams)
    pk = author_douglas_adams.pk
    response = client_guardian.get(f"/guardian_author/{pk}/update/")
    assert response.status_code == 200


@pytest.mark.django_db
def test_object_perm_denied_update(client_guardian, author_douglas_adams):
    pk = author_douglas_adams.pk
    response = client_guardian.get(f"/guardian_author/{pk}/update/")
    assert response.status_code == 403


@pytest.mark.django_db
def test_object_perm_granted_delete(client_guardian, user_guardian, cv_guardian_author, author_douglas_adams):
    user_guardian_object_perm(user_guardian, cv_guardian_author, "delete", author_douglas_adams)
    pk = author_douglas_adams.pk
    response = client_guardian.get(f"/guardian_author/{pk}/delete/")
    assert response.status_code == 200


@pytest.mark.django_db
def test_object_perm_denied_delete(client_guardian, author_douglas_adams):
    pk = author_douglas_adams.pk
    response = client_guardian.get(f"/guardian_author/{pk}/delete/")
    assert response.status_code == 403


@pytest.mark.django_db
def test_model_level_perm_only_is_denied_in_strict_mode(
    client_guardian, user_guardian, cv_guardian_author, author_douglas_adams
):
    """User with model-level view_author but no per-object grant is denied (strict mode)."""
    from tests.lib.helper.user import user_viewset_permission

    user_viewset_permission(user_guardian, cv_guardian_author, "view")
    pk = author_douglas_adams.pk
    response = client_guardian.get(f"/guardian_author/{pk}/detail/")
    assert response.status_code == 403


# ── List queryset filtering ──────────────────────────────────────────────────


@pytest.mark.django_db
def test_list_shows_only_permitted_objects(
    client_guardian, user_guardian, cv_guardian_author, author_douglas_adams, author_b
):
    """User sees only authors they have per-object view permission on."""
    user_guardian_object_perm(user_guardian, cv_guardian_author, "view", author_douglas_adams)
    response = client_guardian.get("/guardian_author/")
    assert response.status_code == 200
    assert "Douglas" in response.content.decode()
    assert "Pratchett" not in response.content.decode()


@pytest.mark.django_db
def test_list_empty_when_no_object_perms(client_guardian, author_douglas_adams, author_b):
    """User with no per-object grants sees empty list."""
    response = client_guardian.get("/guardian_author/")
    assert response.status_code == 200
    assert "Douglas" not in response.content.decode()
    assert "Pratchett" not in response.content.decode()


@pytest.mark.django_db
def test_list_respects_group_permissions(
    client_guardian, user_guardian, cv_guardian_author, author_douglas_adams, author_b
):
    """User in a group with per-object perm sees the object."""
    from django.contrib.auth.models import Group
    from guardian.shortcuts import assign_perm

    group = Group.objects.create(name="editors")
    user_guardian.groups.add(group)
    assign_perm(cv_guardian_author.permissions["view"], group, author_douglas_adams)
    response = client_guardian.get("/guardian_author/")
    assert response.status_code == 200
    assert "Douglas" in response.content.decode()
    assert "Pratchett" not in response.content.decode()


# ── Create views ─────────────────────────────────────────────────────────────


@pytest.fixture
def cv_proxy_create(request, monkeypatch):
    """Register a real create under a proxy parent with fixture-local Guardian policy."""
    from types import SimpleNamespace

    from django.contrib.contenttypes.models import ContentType
    from guardian.conf import settings as guardian_settings

    from crud_views.lib.viewset import AncestorPolicy, ParentViewSet
    from crud_views_guardian.lib.views import GuardianCreateViewPermissionRequired
    from crud_views_guardian.lib.viewset import GuardianViewSet
    from tests.test1.app.models import Book, PublisherProxy
    from tests.test1.test_ancestor_authorization import isolated_routes

    provider, content_type = getattr(request, "param", ("none", "guardian.ctypes.get_default_content_type"))
    with monkeypatch.context() as patch:
        patch.setattr(guardian_settings, "GET_CONTENT_TYPE", content_type)
        ContentType.objects.clear_cache()

        def build(sfx):
            parent = GuardianViewSet(
                model=PublisherProxy, name=f"proxyparent{sfx}", ancestor_policy=AncestorPolicy(provider=provider)
            )
            child = GuardianViewSet(
                model=Book, name=f"proxybook{sfx}", parent=ParentViewSet(name=parent.name, attribute="publisher")
            )
            events = []

            class ProxyBookCreate(GuardianCreateViewPermissionRequired):
                cv_viewset = child
                cv_key = "create"
                cv_path = "create"

            class DenyCreate(GuardianCreateViewPermissionRequired):
                cv_viewset = child
                cv_key = "deny_create"
                cv_path = "deny_create"

                @classmethod
                def cv_create_has_access(cls, user, rendering_view, parent_obj):
                    events.append(("override", user, rendering_view, parent_obj))
                    return False

            return SimpleNamespace(
                parent=parent,
                child=child,
                Create=ProxyBookCreate,
                DenyCreate=DenyCreate,
                content_type=content_type,
                events=events,
            ), [parent, child]

        try:
            with isolated_routes(build) as routes:
                yield routes
        finally:
            ContentType.objects.clear_cache()


@pytest.mark.django_db
@pytest.mark.parametrize("representation", ["concrete", "proxy"])
@pytest.mark.parametrize("entry_point", ["public", "default_hook"])
def test_guardian_proxy_create_parent_parity(cv_proxy_create, publisher_a, representation, entry_point):
    """Both representations of one saved row pass the real public and default create paths."""
    from crud_views.lib.link_access import LinkAccess, check_link_access
    from tests.test1.app.models import Publisher, PublisherProxy
    from tests.test1.test_ancestor_authorization import _user

    actor = _user("proxy_create_parity")
    model = Publisher if representation == "concrete" else PublisherProxy
    supplied = model.objects.get(pk=publisher_a.pk)
    target = cv_proxy_create.Create
    if entry_point == "public":
        assert cv_proxy_create.child.get_all_views()["create"] is target
        assert check_link_access(target, actor, known_ancestors=(supplied,)) is LinkAccess.ALLOWED
    else:
        assert target.cv_create_has_access(actor, None, supplied) is True


@pytest.mark.django_db
def test_guardian_proxy_create_child_fallback(cv_proxy_create, book_under_publisher_a, monkeypatch):
    """A child-only saved Book still resolves its cold FK to a compatible concrete parent."""
    from crud_views_guardian.lib import views as guardian_views
    from tests.test1.app.models import Book, Publisher
    from tests.test1.test_ancestor_authorization import _user

    actor = _user("proxy_create_child")
    book = Book.objects.get(pk=book_under_publisher_a.pk)
    supplied_parent = Publisher.objects.get(pk=book.publisher_id)
    assert book._state.fields_cache == {}
    observed = []
    original = guardian_views._immediate_parent_access

    def parent_access(view_class, user, parent_obj, *, rendering_view=None):
        observed.append((parent_obj, rendering_view))
        return original(view_class, user, parent_obj, rendering_view=rendering_view)

    monkeypatch.setattr(guardian_views, "_immediate_parent_access", parent_access)
    assert cv_proxy_create.Create.cv_create_has_access(actor, None, book) is True
    assert len(observed) == 1
    resolved, rendering_view = observed[0]
    assert type(resolved) is Publisher
    assert resolved.pk == supplied_parent.pk
    assert resolved is book._state.fields_cache["publisher"]
    assert rendering_view is None
    assert cv_proxy_create.Create.cv_create_has_access(actor, None, supplied_parent) is True
    assert len(observed) == 2
    assert observed[1][0] is supplied_parent
    assert observed[1][1] is None


@pytest.mark.django_db
def test_guardian_proxy_create_override_denial(cv_proxy_create, publisher_a, monkeypatch):
    """A real permitted parent gate precedes a project denial, which prevents state evaluation."""
    from unittest.mock import Mock

    from crud_views.lib.link_access import LinkAccess, check_link_access
    from crud_views_guardian.lib import views as guardian_views
    from tests.test1.test_ancestor_authorization import _user

    actor = _user("proxy_create_denial")
    target = cv_proxy_create.DenyCreate
    events = cv_proxy_create.events
    original = guardian_views._immediate_parent_access

    def parent_access(view_class, user, parent_obj, *, rendering_view=None):
        result = original(view_class, user, parent_obj, rendering_view=rendering_view)
        assert result is True
        events.append(("parent", user, rendering_view, parent_obj))
        return result

    monkeypatch.setattr(guardian_views, "_immediate_parent_access", parent_access)
    state = Mock(return_value=True)
    monkeypatch.setattr(target, "cv_action_enabled", state)
    assert cv_proxy_create.child.get_all_views()["deny_create"] is target
    assert check_link_access(target, actor, known_ancestors=(publisher_a,)) is LinkAccess.DENIED_PERMISSION
    assert [event[0] for event in events] == ["parent", "override"]
    for _, user, rendering_view, parent_obj in events:
        assert user is actor
        assert rendering_view is None
        assert parent_obj is publisher_a
    state.assert_not_called()


@pytest.mark.django_db
@pytest.mark.parametrize(
    "cv_proxy_create",
    [
        ("guardian", "guardian.ctypes.get_default_content_type"),
        ("guardian", "tests.test1.test_ancestor_guardian.proxy_content_type"),
    ],
    indirect=True,
    ids=["default_ct", "proxy_ct"],
)
@pytest.mark.parametrize(
    ("representation", "entry_point"),
    [
        ("concrete", "public"),
        ("proxy", "public"),
        ("concrete", "default_hook"),
        ("proxy", "default_hook"),
        ("child", "default_hook"),
    ],
)
def test_guardian_proxy_create_parent_grants(
    cv_proxy_create, publisher_a, publisher_b, book_under_publisher_a, representation, entry_point
):
    """Parent compatibility preserves wrong-row denial and configured content-type grant semantics."""
    from django.contrib.auth.models import User
    from guardian.shortcuts import assign_perm

    from crud_views.lib.link_access import LinkAccess, check_link_access
    from tests.test1.app.models import Book, Publisher, PublisherProxy
    from tests.test1.test_ancestor_authorization import _user
    from tests.test1.test_ancestor_guardian import PROXY_CT

    actor = _user("proxy_create_grants")
    proxy_specific = cv_proxy_create.content_type == PROXY_CT
    grant_model = PublisherProxy if proxy_specific else Publisher
    permission = cv_proxy_create.parent.permissions["change"]
    assert permission == ("app.change_publisherproxy" if proxy_specific else "app.change_publisher")
    target = cv_proxy_create.Create
    # Each mutation and independent decision uses a fresh User, not a retained grant checker.
    for granted_parent, intended_row in ((publisher_b, False), (publisher_a, True)):
        grant_parent = grant_model.objects.get(pk=granted_parent.pk)
        assign_perm(permission, actor, grant_parent)
        actor = User.objects.get(pk=actor.pk)
        if representation == "child":
            supplied = Book.objects.get(pk=book_under_publisher_a.pk)
            assert supplied._state.fields_cache == {}
        else:
            model = Publisher if representation == "concrete" else PublisherProxy
            supplied = model.objects.get(pk=publisher_a.pk)
        allowed = intended_row and (not proxy_specific or representation == "proxy")
        if entry_point == "public":
            assert cv_proxy_create.child.get_all_views()["create"] is target
            expected = LinkAccess.ALLOWED if allowed else LinkAccess.DENIED_PERMISSION
            assert check_link_access(target, actor, known_ancestors=(supplied,)) is expected
        else:
            assert target.cv_create_has_access(actor, None, supplied) is allowed


@pytest.fixture
def cv_folder_create(transactional_db):
    """Keep self-referential models, their one table and both create registrations local."""
    from types import SimpleNamespace

    from django.db import connection, models
    from django.test.utils import isolate_apps

    from crud_views.lib.viewset import AncestorPolicy, ParentViewSet
    from crud_views_guardian.lib.views import GuardianCreateViewPermissionRequired
    from crud_views_guardian.lib.viewset import GuardianViewSet
    from tests.test1.test_ancestor_authorization import isolated_routes

    with isolate_apps("tests.test1.app"):

        class Folder(models.Model):
            parent = models.ForeignKey("self", null=True, on_delete=models.CASCADE)

            class Meta:
                app_label = "app"

        class FolderProxy(Folder):
            class Meta:
                app_label = "app"
                proxy = True

        with connection.schema_editor() as editor:
            editor.create_model(Folder)
        try:

            def build(sfx):
                parent = GuardianViewSet(
                    model=FolderProxy, name=f"folderparent{sfx}", ancestor_policy=AncestorPolicy(provider="none")
                )
                child = GuardianViewSet(
                    model=Folder, name=f"folderchild{sfx}", parent=ParentViewSet(name=parent.name, attribute="parent")
                )
                delegated = []

                class FolderCreate(GuardianCreateViewPermissionRequired):
                    cv_viewset = child
                    cv_key = "create"
                    cv_path = "create"

                class DelegatingFolderCreate(GuardianCreateViewPermissionRequired):
                    cv_viewset = child
                    cv_key = "delegating_create"
                    cv_path = "delegating_create"

                    @classmethod
                    def cv_create_has_access(cls, user, rendering_view, parent_obj):
                        delegated.append((user, rendering_view, parent_obj))
                        return super().cv_create_has_access(user, rendering_view, parent_obj)

                return SimpleNamespace(
                    child=child,
                    Folder=Folder,
                    FolderProxy=FolderProxy,
                    Create=FolderCreate,
                    DelegatingCreate=DelegatingFolderCreate,
                    delegated=delegated,
                ), [parent, child]

            with isolated_routes(build) as routes:
                yield routes
        finally:
            with connection.schema_editor() as editor:
                editor.delete_model(Folder)


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("representation", ["concrete", "proxy"])
@pytest.mark.parametrize("delegating", [False, True], ids=["stock", "delegating"])
@pytest.mark.parametrize("entry_point", ["public", "default_hook"])
def test_guardian_supplied_folder_identity(cv_folder_create, monkeypatch, representation, delegating, entry_point):
    """Overlapping parent/child models preserve the exact supplied row without following its cold FK."""
    from django.db import connection
    from django.test.utils import CaptureQueriesContext

    from crud_views.lib.link_access import LinkAccess, check_link_access
    from crud_views_guardian.lib import views as guardian_views
    from tests.test1.test_ancestor_authorization import _user

    routes = cv_folder_create
    actor = _user("supplied_folder_identity")
    containing = routes.Folder.objects.create()
    folder = routes.Folder.objects.create(parent=containing)
    assert folder.pk != containing.pk
    model = routes.Folder if representation == "concrete" else routes.FolderProxy
    target = routes.DelegatingCreate if delegating else routes.Create
    assert routes.Create.cv_key != routes.DelegatingCreate.cv_key
    assert routes.Create.cv_path != routes.DelegatingCreate.cv_path
    observed = []
    original = guardian_views._immediate_parent_access

    def parent_access(view_class, user, parent_obj, *, rendering_view=None):
        observed.append(
            (view_class, user, parent_obj, parent_obj.pk if parent_obj is not None else None, rendering_view)
        )
        return original(view_class, user, parent_obj, rendering_view=rendering_view)

    monkeypatch.setattr(guardian_views, "_immediate_parent_access", parent_access)
    # Explicitly supplying the containing row is a separate, freshly loaded control.
    for supplied_pk in (folder.pk, containing.pk):
        supplied = model.objects.get(pk=supplied_pk)
        assert supplied._state.fields_cache == {}
        observed.clear()
        routes.delegated.clear()
        if entry_point == "public":
            assert routes.child.get_all_views()[target.cv_key] is target
        with CaptureQueriesContext(connection) as captured:
            if entry_point == "public":
                result = check_link_access(target, actor, known_ancestors=(supplied,))
            else:
                result = target.cv_create_has_access(actor, None, supplied)
        assert result is (LinkAccess.ALLOWED if entry_point == "public" else True)
        assert len(observed) == (2 if entry_point == "public" else 1)
        for view_class, user, parent_obj, parent_pk, rendering_view in observed:
            assert view_class is target
            assert user is actor
            assert parent_obj is supplied
            assert parent_pk == supplied_pk
            assert rendering_view is None
        assert len(routes.delegated) == int(delegating)
        for user, rendering_view, parent_obj in routes.delegated:
            assert user is actor
            assert rendering_view is None
            assert parent_obj is supplied
        for query in captured.captured_queries:
            for clause in ("from", "join"):
                assert f'{clause} "{routes.Folder._meta.db_table}"' not in query["sql"].lower()
        assert supplied._state.fields_cache == {}


@pytest.mark.django_db
def test_top_level_create_requires_model_level_add_perm(client_guardian, user_guardian, cv_guardian_author):
    """Top-level create uses model-level add permission (no object exists yet)."""
    from tests.lib.helper.user import user_viewset_permission

    user_viewset_permission(user_guardian, cv_guardian_author, "add")
    response = client_guardian.get("/guardian_author/create/")
    assert response.status_code == 200


@pytest.mark.django_db
def test_top_level_create_denied_without_model_level_perm(client_guardian):
    """Top-level create is denied when user has no add permission."""
    response = client_guardian.get("/guardian_author/create/")
    assert response.status_code == 403


@pytest.mark.django_db
def test_child_create_requires_parent_change_perm(client_guardian, user_guardian, cv_guardian_publisher, publisher_a):
    """Child create requires 'change' on the parent: the default Write pair of the ancestor policy."""
    user_guardian_object_perm(user_guardian, cv_guardian_publisher, "change", publisher_a)
    pk = publisher_a.pk
    response = client_guardian.get(f"/guardian_publisher/{pk}/guardian_book/create/")
    assert response.status_code == 200


@pytest.mark.django_db
def test_child_create_denied_with_only_view_perm_on_parent(
    client_guardian, user_guardian, cv_guardian_publisher, publisher_a
):
    """Child create is denied when user only has 'view' on parent (needs 'change')."""
    user_guardian_object_perm(user_guardian, cv_guardian_publisher, "view", publisher_a)
    pk = publisher_a.pk
    response = client_guardian.get(f"/guardian_publisher/{pk}/guardian_book/create/")
    assert response.status_code == 403


@pytest.mark.django_db
def test_child_create_denied_without_parent_perm(client_guardian, publisher_a):
    """Child create is denied when user has no permission on parent."""
    pk = publisher_a.pk
    response = client_guardian.get(f"/guardian_publisher/{pk}/guardian_book/create/")
    assert response.status_code == 403


# ── Parent permission (child list/detail/update/delete) ──────────────────────


@pytest.mark.django_db
def test_child_list_requires_parent_view_perm(client_guardian, user_guardian, cv_guardian_publisher, publisher_a):
    """Child list requires 'view' on the parent: the default Read pair of the ancestor policy."""
    user_guardian_object_perm(user_guardian, cv_guardian_publisher, "view", publisher_a)
    pk = publisher_a.pk
    response = client_guardian.get(f"/guardian_publisher/{pk}/guardian_book/")
    assert response.status_code == 200


@pytest.mark.django_db
def test_child_list_denied_without_parent_perm(client_guardian, publisher_a):
    """Child list is denied when user has no view permission on parent."""
    pk = publisher_a.pk
    response = client_guardian.get(f"/guardian_publisher/{pk}/guardian_book/")
    assert response.status_code == 403


@pytest.mark.django_db
def test_child_detail_denied_without_parent_view_perm(
    client_guardian, user_guardian, cv_guardian_book, publisher_a, book_under_publisher_a
):
    """Child detail denied even with per-object book perm if parent perm missing."""
    user_guardian_object_perm(user_guardian, cv_guardian_book, "view", book_under_publisher_a)
    pub_pk = publisher_a.pk
    book_pk = book_under_publisher_a.pk
    response = client_guardian.get(f"/guardian_publisher/{pub_pk}/guardian_book/{book_pk}/detail/")
    assert response.status_code == 403


# ── cv_has_access ─────────────────────────────────────────────────────────────


@pytest.mark.django_db
def test_cv_has_access_with_grant(user_guardian, cv_guardian_author, author_douglas_adams):
    from tests.test1.app.views import GuardianAuthorDetailView

    user_guardian_object_perm(user_guardian, cv_guardian_author, "view", author_douglas_adams)
    assert GuardianAuthorDetailView.cv_has_access(user_guardian, author_douglas_adams) is True


@pytest.mark.django_db
def test_cv_has_access_without_grant(user_guardian, author_douglas_adams):
    from tests.test1.app.views import GuardianAuthorDetailView

    assert GuardianAuthorDetailView.cv_has_access(user_guardian, author_douglas_adams) is False


@pytest.mark.django_db
def test_cv_has_access_no_object_returns_false(user_guardian):
    from tests.test1.app.views import GuardianAuthorDetailView

    assert GuardianAuthorDetailView.cv_has_access(user_guardian) is False


# ── accept_global_perms = True ───────────────────────────────────────────────


@pytest.mark.django_db
def test_accept_global_perms_allows_model_level_on_detail(client, cv_guardian_author, author_douglas_adams):
    """With accept_global_perms=True, model-level perm grants object access."""
    from django.contrib.auth.models import User

    from tests.lib.helper.user import user_viewset_permission
    from tests.test1.app.views import GuardianAuthorDetailView

    user = User.objects.create_user(username="global_perm_user", password="password")
    user_viewset_permission(user, cv_guardian_author, "view")
    # Refresh from DB to clear Django's permission cache after granting permissions
    user = User.objects.get(pk=user.pk)

    original = GuardianAuthorDetailView.cv_guardian_accept_global_perms
    GuardianAuthorDetailView.cv_guardian_accept_global_perms = True
    client.force_login(user)
    try:
        pk = author_douglas_adams.pk
        response = client.get(f"/guardian_author/{pk}/detail/")
        assert response.status_code == 200
    finally:
        GuardianAuthorDetailView.cv_guardian_accept_global_perms = original


# ── cv_has_access for list views ──────────────────────────────────────────────


@pytest.mark.django_db
def test_list_cv_has_access_no_object_returns_true(user_guardian):
    """List cv_has_access returns True when no object — list is always accessible."""
    from tests.test1.app.views import GuardianAuthorListView

    assert GuardianAuthorListView.cv_has_access(user_guardian) is True


@pytest.mark.django_db
def test_list_cv_has_access_with_object_returns_true(user_guardian, author_douglas_adams):
    """List cv_has_access returns True even with a non-None obj — buttons always visible."""
    from tests.test1.app.views import GuardianAuthorListView

    assert GuardianAuthorListView.cv_has_access(user_guardian, author_douglas_adams) is True


@pytest.mark.django_db
def test_non_guardian_cv_has_access_with_model_perm(author_douglas_adams):
    """Non-guardian cv_has_access returns True when user has model-level perm (base.py revert check)."""
    from django.contrib.auth.models import User

    from tests.lib.helper.user import user_viewset_permission
    from tests.test1.app.views import AuthorDetailView, cv_author

    user = User.objects.create_user(username="model_perm_user", password="password")
    user_viewset_permission(user, cv_author, "view")
    user = User.objects.get(pk=user.pk)

    assert AuthorDetailView.cv_has_access(user, author_douglas_adams) is True


# ── cv_has_access for create views ────────────────────────────────────────────


@pytest.mark.django_db
def test_create_cv_has_access_top_level_with_add_perm(user_guardian, cv_guardian_author):
    """Top-level create: True when user has model-level add perm."""
    from django.contrib.auth.models import User

    from tests.lib.helper.user import user_viewset_permission
    from tests.test1.app.views import GuardianAuthorCreateView

    user_viewset_permission(user_guardian, cv_guardian_author, "add")
    user_guardian = User.objects.get(pk=user_guardian.pk)
    assert GuardianAuthorCreateView.cv_has_access(user_guardian) is True


@pytest.mark.django_db
def test_create_cv_has_access_top_level_without_add_perm(user_guardian):
    """Top-level create: False when user has no model-level add perm."""
    from tests.test1.app.views import GuardianAuthorCreateView

    assert GuardianAuthorCreateView.cv_has_access(user_guardian) is False


@pytest.mark.django_db
def test_create_cv_has_access_child_no_object_with_parent_perm(user_guardian, cv_guardian_publisher, publisher_a):
    """Child create, obj=None: False regardless of parent perm — parent obj is not available so access
    cannot be confirmed."""
    from tests.test1.app.views import GuardianBookCreateView

    user_guardian_object_perm(user_guardian, cv_guardian_publisher, "change", publisher_a)
    # Permission state does not matter here: this branch returns False unconditionally.
    # Shared link admission checks the known route parent before cv_create_has_access.
    assert GuardianBookCreateView.cv_has_access(user_guardian, None) is False


@pytest.mark.django_db
def test_create_cv_has_access_child_no_object_without_parent_perm(user_guardian):
    """Child create, obj=None: False — no parent obj, cannot determine access."""
    from tests.test1.app.views import GuardianBookCreateView

    assert GuardianBookCreateView.cv_has_access(user_guardian, None) is False


@pytest.mark.django_db
def test_create_cv_has_access_child_with_parent_obj_and_perm(user_guardian, cv_guardian_publisher, publisher_a):
    """The parent helper allows a change grant; own-access denies even with that grant."""
    from tests.test1.app.views import GuardianBookCreateView

    user_guardian_object_perm(user_guardian, cv_guardian_publisher, "change", publisher_a)
    assert GuardianBookCreateView.cv_create_has_access(user_guardian, None, publisher_a) is True
    assert GuardianBookCreateView.cv_has_access(user_guardian, publisher_a) is False


@pytest.mark.django_db
def test_create_cv_has_access_child_with_parent_obj_without_perm(user_guardian, publisher_a):
    """The parent helper denies a missing change grant, as does the narrowed own-access hook."""
    from tests.test1.app.views import GuardianBookCreateView

    assert GuardianBookCreateView.cv_has_access(user_guardian, publisher_a) is False
    assert GuardianBookCreateView.cv_create_has_access(user_guardian, None, publisher_a) is False


@pytest.mark.django_db
def test_create_cv_has_access_child_own_child_obj_uses_fk_parent(
    user_guardian, cv_guardian_publisher, publisher_a, publisher_b, book_under_publisher_a
):
    """Child create, obj=own-child instance (a Book on a Book detail page): the configured FK parent
    (``ParentViewSet.attribute="publisher"``) is resolved and its create permission decides. This supersedes
    the former wrong-type fallback to True (Phase 6.2 H03): no parent grant is no access."""
    from django.contrib.auth.models import User

    from tests.test1.app.views import GuardianBookCreateView

    book = book_under_publisher_a
    assert GuardianBookCreateView.cv_has_access(user_guardian, book) is False
    assert GuardianBookCreateView.cv_create_has_access(user_guardian, None, book) is False

    # a grant on ANOTHER parent does not authorize a child of publisher_a
    user_guardian_object_perm(user_guardian, cv_guardian_publisher, "change", publisher_b)
    user = User.objects.get(pk=user_guardian.pk)
    assert GuardianBookCreateView.cv_has_access(user, book) is False
    assert GuardianBookCreateView.cv_create_has_access(user, None, book) is False

    # the correct parent's create grant authorizes — the same answer as passing that parent directly
    user_guardian_object_perm(user_guardian, cv_guardian_publisher, "change", publisher_a)
    user = User.objects.get(pk=user_guardian.pk)
    assert GuardianBookCreateView.cv_has_access(user, book) is False
    assert GuardianBookCreateView.cv_create_has_access(user, None, book) is True
    assert GuardianBookCreateView.cv_create_has_access(user, None, publisher_a) is True


@pytest.mark.django_db
def test_create_cv_has_access_child_unrelated_obj_denied_even_for_superuser(author_douglas_adams):
    """An object that is neither the configured parent nor an own child cannot establish a parent."""
    from django.contrib.auth.models import User

    from tests.test1.app.views import GuardianBookCreateView

    root = User.objects.create_superuser(username="root", password="password")
    assert GuardianBookCreateView.cv_has_access(root, author_douglas_adams) is False
    assert GuardianBookCreateView.cv_create_has_access(root, None, author_douglas_adams) is False


@pytest.mark.django_db
def test_create_cv_has_access_child_missing_relation_denied(user_guardian):
    """An own-child instance without its parent relation (unsaved, FK unset) is denied, not guessed."""
    from tests.test1.app.models import Book
    from tests.test1.app.views import GuardianBookCreateView

    assert GuardianBookCreateView.cv_has_access(user_guardian, Book(title="no parent")) is False
    assert GuardianBookCreateView.cv_create_has_access(user_guardian, None, Book(title="no parent")) is False


@pytest.mark.django_db
def test_create_cv_has_access_parent_none_policy_resolves_without_permission(
    user_guardian, cv_guardian_book, publisher_a, book_under_publisher_a, author_douglas_adams, monkeypatch
):
    """Unprotected parent: a resolvable parent (direct or via own child) needs no grant; None and
    unrelated inputs still deny (B6).

    Phase 06.18 (D-28/D-41): the removed child-side None policy is now the parent ViewSet's
    ``AncestorPolicy(provider="none")``. That choice belongs to the Publisher across every descendant selecting it
    (here only guardian_book), so it is switched on the parent for this test only."""
    from crud_views.lib.viewset import AncestorPolicy
    from tests.test1.app.views import GuardianBookCreateView, cv_guardian_publisher

    # control: the strict (default) Guardian Publisher denies the same actor without a grant
    assert GuardianBookCreateView.cv_has_access(user_guardian, publisher_a) is False
    assert GuardianBookCreateView.cv_create_has_access(user_guardian, None, publisher_a) is False
    assert GuardianBookCreateView.cv_create_has_access(user_guardian, None, book_under_publisher_a) is False

    monkeypatch.setattr(cv_guardian_publisher, "ancestor_policy", AncestorPolicy(provider="none"))

    assert GuardianBookCreateView.cv_has_access(user_guardian, publisher_a) is False
    assert GuardianBookCreateView.cv_create_has_access(user_guardian, None, publisher_a) is True
    assert GuardianBookCreateView.cv_has_access(user_guardian, book_under_publisher_a) is False
    assert GuardianBookCreateView.cv_create_has_access(user_guardian, None, book_under_publisher_a) is True
    assert GuardianBookCreateView.cv_has_access(user_guardian, None) is False
    assert GuardianBookCreateView.cv_create_has_access(user_guardian, None, None) is False
    assert GuardianBookCreateView.cv_has_access(user_guardian, author_douglas_adams) is False
    assert GuardianBookCreateView.cv_create_has_access(user_guardian, None, author_douglas_adams) is False


# ── cv_create_has_access ──────────────────────────────────────────────────────


@pytest.mark.django_db
def test_cv_create_has_access_returns_false_when_parent_obj_is_none(user_guardian):
    """Default cv_create_has_access returns False when parent_obj is None."""
    from tests.test1.app.views import GuardianBookCreateView

    assert GuardianBookCreateView.cv_create_has_access(user_guardian, None, None) is False


@pytest.mark.django_db
def test_cv_create_has_access_returns_true_with_parent_perm(user_guardian, cv_guardian_publisher, publisher_a):
    """Default cv_create_has_access returns True when user has required guardian perm on parent."""
    from tests.test1.app.views import GuardianBookCreateView

    user_guardian_object_perm(user_guardian, cv_guardian_publisher, "change", publisher_a)
    assert GuardianBookCreateView.cv_create_has_access(user_guardian, None, publisher_a) is True


@pytest.mark.django_db
def test_cv_create_has_access_returns_false_without_parent_perm(user_guardian, publisher_a):
    """Default cv_create_has_access returns False when user lacks required guardian perm on parent."""
    from tests.test1.app.views import GuardianBookCreateView

    assert GuardianBookCreateView.cv_create_has_access(user_guardian, None, publisher_a) is False


# ── Guardian list context uses actual-target shared admission ────────────────


def _make_book_list_view(user_guardian, publisher_a, *, guarded=False):
    """Instantiate GuardianBookListView with request and URL kwargs for publisher_a."""
    from unittest.mock import MagicMock

    from django.test import RequestFactory

    from tests.test1.app.views import GuardianBookListView, cv_guardian_book

    rf = RequestFactory()
    request = rf.get(f"/guardian_publisher/{publisher_a.pk}/guardian_book/")
    request.user = user_guardian
    # cv_get_context uses resolver_match.url_name for cv_is_active; provide a stub
    resolver_match = MagicMock()
    resolver_match.url_name = cv_guardian_book.get_router_name("list")
    request.resolver_match = resolver_match

    view = GuardianBookListView()
    if guarded:
        view.setup(request, guardian_publisher_pk=str(publisher_a.pk))
        assert view._cv_ancestor_guard() is None
        return view
    view.request = request
    view.args = []
    view.kwargs = {"guardian_publisher_pk": str(publisher_a.pk)}
    return view


@pytest.mark.django_db
def test_cv_get_context_create_with_parent_perm_shows_button(user_guardian, cv_guardian_publisher, publisher_a):
    """cv_get_context uses the guarded parent and grants access with change permission."""
    user_guardian_object_perm(user_guardian, cv_guardian_publisher, "change", publisher_a)
    user_guardian_object_perm(user_guardian, cv_guardian_publisher, "view", publisher_a)
    view = _make_book_list_view(user_guardian, publisher_a, guarded=True)
    ctx = view.cv_get_context(key="create", obj=None, user=user_guardian)
    assert ctx["cv_access"] is True


@pytest.mark.django_db
def test_cv_get_context_create_without_parent_perm_hides_button(user_guardian, cv_guardian_publisher, publisher_a):
    """The list's parent view grant does not grant the create control's change permission."""
    user_guardian_object_perm(user_guardian, cv_guardian_publisher, "view", publisher_a)
    view = _make_book_list_view(user_guardian, publisher_a, guarded=True)
    ctx = view.cv_get_context(key="create", obj=None, user=user_guardian)
    assert ctx["cv_access"] is False


@pytest.mark.django_db
def test_cv_get_context_list_uses_own_access_with_none_object(
    user_guardian, cv_guardian_publisher, publisher_a, monkeypatch
):
    """The shared check gates the list's parent before asking own access with no object."""
    user_guardian_object_perm(user_guardian, cv_guardian_publisher, "view", publisher_a)
    from unittest.mock import Mock

    from tests.test1.app.views import GuardianBookListView

    view = _make_book_list_view(user_guardian, publisher_a, guarded=True)
    own = Mock(wraps=GuardianBookListView.cv_has_access)
    monkeypatch.setattr(GuardianBookListView, "cv_has_access", own)
    # A list target has no own object.
    ctx = view.cv_get_context(key="list", obj=None, user=user_guardian)
    # Guard state supplies the authorized parent; the list keeps its own permission step.
    assert ctx["cv_access"] is True
    own.assert_called_once_with(user_guardian, None)


@pytest.mark.django_db
def test_cv_get_context_respects_cv_create_has_access_override(
    user_guardian, cv_guardian_publisher, publisher_a, monkeypatch
):
    """An override can deny after the parent gate, but cannot replace that gate."""
    from unittest.mock import Mock

    from django.contrib.auth.models import User

    from tests.test1.app.views import GuardianBookCreateView

    access = Mock(return_value=True)
    monkeypatch.setattr(GuardianBookCreateView, "cv_create_has_access", access)
    user_guardian_object_perm(user_guardian, cv_guardian_publisher, "view", publisher_a)
    view = _make_book_list_view(user_guardian, publisher_a, guarded=True)
    assert view.cv_get_context(key="create", obj=None, user=user_guardian)["cv_access"] is False
    access.assert_not_called()

    user_guardian_object_perm(user_guardian, cv_guardian_publisher, "change", publisher_a)
    fresh = User.objects.get(pk=user_guardian.pk)
    view = _make_book_list_view(fresh, publisher_a, guarded=True)
    parent = view.cv_get_parent_object()
    for allowed in (True, False):
        access.reset_mock()
        access.return_value = allowed
        assert view.cv_get_context(key="create", obj=None, user=fresh)["cv_access"] is allowed
        access.assert_called_once_with(fresh, view, parent)
        assert access.call_args.args[1] is view
        assert access.call_args.args[2] is parent


# ── ParentContextButton targeting an object-gated parent view ─────────────────


@pytest.mark.django_db
def test_parent_detail_button_visible_with_parent_view_perm(
    user_guardian, cv_guardian_publisher, publisher_a, monkeypatch
):
    """A ParentContextButton → parent detail is visible when the user can view the parent object."""
    user_guardian_object_perm(user_guardian, cv_guardian_publisher, "view", publisher_a)
    from unittest.mock import Mock

    from tests.test1.app.views import GuardianPublisherDetailView

    view = _make_book_list_view(user_guardian, publisher_a, guarded=True)
    own = Mock(wraps=GuardianPublisherDetailView.cv_has_access)
    monkeypatch.setattr(GuardianPublisherDetailView, "cv_has_access", own)
    ctx = view.cv_get_context(key="publisher_detail", obj=None, user=user_guardian)
    assert ctx["cv_access"] is True
    own.assert_called_once_with(user_guardian, view._cv_ancestor_state.parent)
    assert own.call_args.args[1] is view._cv_ancestor_state.parent


@pytest.mark.django_db
def test_parent_detail_button_hidden_without_parent_view_perm(user_guardian, publisher_a):
    """A ParentContextButton → parent detail is hidden when the user cannot view the parent object."""
    view = _make_book_list_view(user_guardian, publisher_a)
    ctx = view.cv_get_context(key="publisher_detail", obj=None, user=user_guardian)
    assert ctx["cv_access"] is False


@pytest.mark.django_db
def test_default_parent_button_visible_regardless_of_object_perm(user_guardian, cv_guardian_publisher, publisher_a):
    """Regression: the default parent→list button stays visible with and without parent view perm."""
    view = _make_book_list_view(user_guardian, publisher_a)
    # without perm — parent list access is unconditional
    without = view.cv_get_context(key="parent", obj=None, user=user_guardian)
    assert without["cv_access"] is True
    # with perm — still visible
    user_guardian_object_perm(user_guardian, cv_guardian_publisher, "view", publisher_a)
    with_perm = view.cv_get_context(key="parent", obj=None, user=user_guardian)
    assert with_perm["cv_access"] is True


@pytest.mark.django_db
def test_parent_detail_button_unresolvable_parent_hidden(user_guardian, publisher_a):
    """Unresolvable parent PK → parent-detail button hidden, no exception raised."""
    from unittest.mock import MagicMock

    from django.test import RequestFactory

    from tests.test1.app.views import GuardianBookListView, cv_guardian_book

    rf = RequestFactory()
    request = rf.get("/guardian_publisher/999999/guardian_book/")
    request.user = user_guardian
    resolver_match = MagicMock()
    resolver_match.url_name = cv_guardian_book.get_router_name("list")
    request.resolver_match = resolver_match

    view = GuardianBookListView()
    view.request = request
    view.args = []
    view.kwargs = {"guardian_publisher_pk": "999999"}  # no such publisher

    ctx = view.cv_get_context(key="publisher_detail", obj=None, user=user_guardian)
    assert ctx["cv_access"] is False


# ── ParentContextButton label rendering ───────────────────────────────────────


@pytest.mark.django_db
def test_parent_button_renders_custom_label(user_guardian, publisher_a):
    """A ParentContextButton with label_template_code renders that label, like its sibling classes."""
    view = _make_book_list_view(user_guardian, publisher_a)
    ctx = view.cv_get_context(key="publisher_detail_labeled", obj=None, user=user_guardian)
    assert ctx["cv_action_label"] == "Publisher Home"


@pytest.mark.django_db
def test_parent_button_without_label_uses_target_default(user_guardian, publisher_a):
    """Regression: a ParentContextButton with no label field falls back to the target view's default label."""
    view = _make_book_list_view(user_guardian, publisher_a)
    ctx = view.cv_get_context(key="publisher_detail", obj=None, user=user_guardian)
    # falls back to the parent detail view's default action label, not the custom one
    assert ctx["cv_action_label"]
    assert ctx["cv_action_label"] != "Publisher Home"


@pytest.mark.django_db
def test_sibling_classes_render_custom_label_like_parent(user_guardian, publisher_a):
    """Cross-check: ContextButton renders label_template_code so ParentContextButton must match it."""
    view = _make_book_list_view(user_guardian, publisher_a)
    ctx = view.cv_get_context(key="create_button", obj=None, user=user_guardian)
    # create_button has no custom label → default; key point is the render path is exercised and non-empty
    assert ctx["cv_action_label"]


# ── ContextButton key != key_target targeting child create ────────────────────


@pytest.mark.django_db
def test_create_button_matches_create_with_parent_perm(user_guardian, cv_guardian_publisher, publisher_a):
    """create_button (key != key_target) matches built-in create when parent perm is granted."""
    user_guardian_object_perm(user_guardian, cv_guardian_publisher, "change", publisher_a)
    user_guardian_object_perm(user_guardian, cv_guardian_publisher, "view", publisher_a)
    view = _make_book_list_view(user_guardian, publisher_a, guarded=True)
    create = view.cv_get_context(key="create", obj=None, user=user_guardian)
    button = view.cv_get_context(key="create_button", obj=None, user=user_guardian)
    assert create["cv_access"] is True
    assert button["cv_access"] == create["cv_access"]
    assert button["cv_action_enabled"] == create["cv_action_enabled"]


@pytest.mark.django_db
def test_create_button_matches_create_without_parent_perm(user_guardian, cv_guardian_publisher, publisher_a):
    """create_button is hidden, exactly like built-in create, without parent perm."""
    user_guardian_object_perm(user_guardian, cv_guardian_publisher, "view", publisher_a)
    view = _make_book_list_view(user_guardian, publisher_a, guarded=True)
    create = view.cv_get_context(key="create", obj=None, user=user_guardian)
    button = view.cv_get_context(key="create_button", obj=None, user=user_guardian)
    assert create["cv_access"] is False
    assert button["cv_access"] == create["cv_access"]
    assert button["cv_action_enabled"] == create["cv_action_enabled"]


@pytest.mark.django_db
def test_create_button_unresolvable_parent_denied(user_guardian):
    """Unresolvable parent → create_button denied, no exception raised."""
    from unittest.mock import MagicMock

    from django.test import RequestFactory

    from tests.test1.app.views import GuardianBookListView, cv_guardian_book

    rf = RequestFactory()
    request = rf.get("/guardian_publisher/999999/guardian_book/")
    request.user = user_guardian
    resolver_match = MagicMock()
    resolver_match.url_name = cv_guardian_book.get_router_name("list")
    request.resolver_match = resolver_match

    view = GuardianBookListView()
    view.request = request
    view.args = []
    view.kwargs = {"guardian_publisher_pk": "999999"}  # no such publisher

    ctx = view.cv_get_context(key="create_button", obj=None, user=user_guardian)
    assert ctx["cv_access"] is False


@pytest.mark.django_db
def test_top_level_create_uses_model_add_permission(user_guardian, cv_guardian_author):
    """Top-level create uses its model add permission through inherited context rendering."""
    from unittest.mock import MagicMock

    from django.contrib.auth.models import User
    from django.test import RequestFactory

    from tests.lib.helper.user import user_viewset_permission
    from tests.test1.app.views import GuardianAuthorListView
    from tests.test1.app.views import cv_guardian_author as author_vs

    rf = RequestFactory()
    request = rf.get("/guardian_author/")
    request.user = user_guardian
    resolver_match = MagicMock()
    resolver_match.url_name = author_vs.get_router_name("list")
    request.resolver_match = resolver_match

    view = GuardianAuthorListView()
    view.request = request
    view.args = []
    view.kwargs = {}

    # without model-level add perm → denied
    denied = view.cv_get_context(key="create", obj=None, user=user_guardian)
    assert denied["cv_access"] is False

    # with model-level add perm → granted (refetch user to bust the perm cache)
    user_viewset_permission(user_guardian, cv_guardian_author, "add")
    granted_user = User.objects.get(pk=user_guardian.pk)
    request.user = granted_user
    granted = view.cv_get_context(key="create", obj=None, user=granted_user)
    assert granted["cv_access"] is True


@pytest.fixture
def client_guardian_developer(client_guardian, user_guardian):
    from django.contrib.auth.models import Group

    from crud_views.lib.settings import crud_views_settings

    user_guardian.groups.add(Group.objects.get_or_create(name=crud_views_settings.manage_group)[0])
    return client_guardian


@pytest.mark.django_db
def test_guardian_manage_revocation_on_fresh_request(client_guardian_developer, user_guardian, cv_guardian_author):
    from django.contrib.auth.models import Group

    from crud_views.lib.settings import crud_views_settings

    assert client_guardian_developer.get("/guardian_author/manage/").status_code == 200
    assert b"/guardian_author/manage/" in client_guardian_developer.get("/guardian_author/").content
    user_guardian.groups.remove(Group.objects.get(name=crud_views_settings.manage_group))
    assert client_guardian_developer.get("/guardian_author/manage/").status_code == 403
    assert b"/guardian_author/manage/" not in client_guardian_developer.get("/guardian_author/").content


# ── GuardianManageView ────────────────────────────────────────────────────────


@pytest.mark.django_db
def test_guardian_manage_view_registered(cv_guardian_author):
    """GuardianManageView should be auto-registered on guardian viewsets."""
    from crud_views_guardian.lib.views import GuardianManageView

    assert cv_guardian_author.has_view("manage")
    assert issubclass(cv_guardian_author.get_all_views()["manage"], GuardianManageView)


@pytest.mark.django_db
def test_guardian_manage_context_has_guardian_config(client_guardian_developer, cv_guardian_author):
    """GuardianManageView context includes guardian_config dict."""
    response = client_guardian_developer.get("/guardian_author/manage/")
    assert response.status_code == 200
    assert "guardian_config" in response.context
    config = response.context["guardian_config"]
    # phase 06.18 (D-28/D-34/D-41): the declared ancestor policy replaces the removed parent fields ...
    assert config["ancestor_policy"] == {"provider": "guardian", "accept_global_perms": False}
    assert "cv_guardian_parent_permission" not in config
    assert "cv_guardian_parent_create_permission" not in config
    # ... and remaining local Guardian diagnostics are reported separately, per view (not as ancestor fallback)
    views = response.context["views"]
    assert dict(views["detail"]["guardian_policy"]) == {
        "global_fallback_applicable": True,
        "cv_guardian_accept_global_perms": False,
        "effective_policy": "strict",
    }
    assert dict(views["create"]["guardian_policy"])["global_fallback_applicable"] is False
    assert all("ancestor_policy" not in view["guardian_policy"] for view in views.values())
    # the removed ViewSet flag is gone (D-04); the ViewSet helper's own strict policy is reported (D-05)
    assert "cv_guardian_accept_global_perms" not in config
    assert config["get_objects_for_user"] == {"policy": "strict", "accept_global_perms": False, "use_groups": True}
    assert "parent_viewset" in config
    # cv_guardian_author has no parent, so parent_viewset should be None
    assert config["parent_viewset"] is None


@pytest.mark.django_db
def test_guardian_manage_shared_cards_avoid_legacy_queries(client_guardian_developer, cv_guardian_author, monkeypatch):
    from lxml import html

    from tests.test1.test_manage_cards import TableWrappers

    response = client_guardian_developer.get("/guardian_author/manage/")
    doc = html.fromstring(response.content)
    assert len(doc.xpath("//*[@id='cv-manage-permissions']")) == 1, "Guardian uses the shared Permissions card"
    assert len(doc.xpath("//*[@id='cv-manage-guardian']")) == 1
    card = doc.get_element_by_id("cv-manage-guardian")
    assert "card" in card.get("class").split()
    assert not card.xpath("ancestor-or-self::*[@role='alert']")
    assert "GuardianViewSet.get_objects_for_user()" in card.text_content()
    assert "global model permissions are not accepted" in card.text_content()
    assert "active superuser" in card.text_content()
    for duplicate in ("parent_viewset", "ancestor_policy.provider", "ancestor_policy.accept_global_perms"):
        assert duplicate not in card.text_content()
    assert not doc.xpath("//h4[text()='Global permission fallback']")
    assert all(TableWrappers(response.content.decode()).tables)
    for key, policy in (("create", "not applicable"), ("detail", "strict")):
        badge = doc.get_element_by_id("cv-view-" + key).xpath("./summary/*[@data-cv-guardian-policy]")[0]
        assert badge.text_content().strip() == policy
        assert badge.get("title")
        assert "data-cv-tooltip" in badge.attrib
    cls = cv_guardian_author.get_view_class("manage")

    def forbidden(self):
        raise AssertionError("Stock Guardian page evaluated a legacy getter")

    for name in ("get_view_data", "get_permission_holders", "_get_permission_data"):
        monkeypatch.setattr(cls, name, forbidden)
    assert client_guardian_developer.get("/guardian_author/manage/").status_code == 200


@pytest.mark.django_db
def test_guardian_manage_permission_holders_has_object_count(client_guardian_developer, cv_guardian_author):
    """Permission holders includes guardian object count after assigning per-object group perm."""
    from django.contrib.auth.models import Group
    from guardian.shortcuts import assign_perm

    from tests.test1.app.models import Author

    group = Group.objects.create(name="editors")
    author = Author.objects.create(first_name="Test", last_name="Author")
    assign_perm("app.change_author", group, author)

    response = client_guardian_developer.get("/guardian_author/manage/")
    holders = response.context["permission_holders"]

    editor_rows = [r for r in holders if r["group"] == "editors" and r["permission"] == "change"]
    assert len(editor_rows) == 1
    assert editor_rows[0]["object_count"] == 1
    assert editor_rows[0]["has_model_perm"] is False


@pytest.mark.django_db
def test_guardian_manage_views_have_mixin_info(client_guardian_developer, cv_guardian_author):
    """Each view in context includes guardian_mixin info derived from MRO."""
    response = client_guardian_developer.get("/guardian_author/manage/")
    views = response.context["views"]
    assert "list" in views
    assert "guardian_mixin" in views["list"]["base"]
    assert "QuerysetMixin" in views["list"]["base"]["guardian_mixin"]
    assert "guardian_mixin" in views["detail"]["base"]
    assert "ObjectPermissionMixin" in views["detail"]["base"]["guardian_mixin"]


# ── Anonymous user behavior ───────────────────────────────────────────────────


@pytest.mark.django_db
def test_guardian_anonymous_list_redirects(client, cv_guardian_author):
    """Anonymous user on list view gets redirect to login (not 500)."""
    response = client.get("/guardian_author/")
    assert response.status_code == 302
    assert "/accounts/login/" in response["Location"]


@pytest.mark.django_db
def test_guardian_anonymous_detail_redirects(client, cv_guardian_author, author_douglas_adams):
    """Anonymous user on detail view gets redirect to login (not 500)."""
    pk = author_douglas_adams.pk
    response = client.get(f"/guardian_author/{pk}/detail/")
    assert response.status_code == 302
    assert "/accounts/login/" in response["Location"]


@pytest.mark.django_db
def test_guardian_anonymous_child_list_redirects(client, cv_guardian_publisher, publisher_a):
    """Anonymous user on child list view gets redirect to login (not 500)."""
    pk = publisher_a.pk
    response = client.get(f"/guardian_publisher/{pk}/guardian_book/")
    assert response.status_code == 302
    assert "/accounts/login/" in response["Location"]


@pytest.mark.django_db
def test_guardian_anonymous_behavior_404(client, cv_guardian_author, monkeypatch):
    """cv_guardian_anonymous_behavior='404' returns 404 for anonymous users."""
    from crud_views_guardian.lib.mixins import GuardianQuerysetMixin

    monkeypatch.setattr(GuardianQuerysetMixin, "cv_guardian_anonymous_behavior", "404")
    response = client.get("/guardian_author/")
    assert response.status_code == 404


@pytest.mark.django_db
def test_guardian_anonymous_create_redirects(client, cv_guardian_author):
    """Anonymous user on top-level create view gets redirect to login (not 500)."""
    response = client.get("/guardian_author/create/")
    assert response.status_code == 302
    assert "/accounts/login/" in response["Location"]


@pytest.mark.django_db
def test_guardian_anonymous_behavior_403(client, cv_guardian_publisher, publisher_a, monkeypatch):
    """cv_guardian_anonymous_behavior='403' returns 403 for anonymous users on child list (dispatch path)."""
    from tests.test1.app.views import GuardianBookListView

    monkeypatch.setattr(GuardianBookListView, "cv_guardian_anonymous_behavior", "403")
    pk = publisher_a.pk
    response = client.get(f"/guardian_publisher/{pk}/guardian_book/")
    assert response.status_code == 403


# ── manage_view_class customization ───────────────────────────────────────────


def test_guardian_get_manage_view_class_default(cv_guardian_author):
    """Default: GuardianViewSet.get_manage_view_class() returns GuardianManageView."""
    from crud_views_guardian.lib.views import GuardianManageView

    assert cv_guardian_author.get_manage_view_class() is GuardianManageView


def test_guardian_get_manage_view_class_global_setting(cv_guardian_author, monkeypatch):
    """Global guardian setting: get_manage_view_class() returns the named class."""
    from crud_views.lib.settings import crud_views_settings

    monkeypatch.setattr(
        crud_views_settings, "guardian_manage_view_class", "tests.test1.app.views.CustomGuardianManageViewForTest"
    )
    from tests.test1.app.views import CustomGuardianManageViewForTest

    assert cv_guardian_author.get_manage_view_class() is CustomGuardianManageViewForTest


def test_guardian_get_manage_view_class_per_viewset_field(cv_guardian_author, monkeypatch):
    """Per-viewset field on GuardianViewSet: get_manage_view_class() returns the named class."""
    monkeypatch.setattr(
        cv_guardian_author, "manage_view_class", "tests.test1.app.views.CustomGuardianManageViewForTest"
    )
    from tests.test1.app.views import CustomGuardianManageViewForTest

    assert cv_guardian_author.get_manage_view_class() is CustomGuardianManageViewForTest


def test_guardian_get_manage_view_class_field_wins_over_setting(cv_guardian_author, monkeypatch):
    """Priority: per-viewset field beats guardian global setting."""
    from crud_views.lib.settings import crud_views_settings
    from crud_views_guardian.lib.views import GuardianManageView

    monkeypatch.setattr(
        crud_views_settings, "guardian_manage_view_class", "crud_views_guardian.lib.views.GuardianManageView"
    )
    monkeypatch.setattr(
        cv_guardian_author, "manage_view_class", "tests.test1.app.views.CustomGuardianManageViewForTest"
    )
    from tests.test1.app.views import CustomGuardianManageViewForTest

    result = cv_guardian_author.get_manage_view_class()
    assert result is CustomGuardianManageViewForTest
    assert result is not GuardianManageView


@pytest.mark.django_db
def test_guardian_register_uses_custom_manage_view_class():
    """GuardianViewSet.register() wires up the class specified by manage_view_class."""
    import uuid

    from crud_views.lib.viewset import _REGISTRY, _REGISTRY_LOCK
    from crud_views_guardian.lib.viewset import GuardianViewSet
    from tests.test1.app.models import Author
    from tests.test1.app.views import CustomGuardianManageViewForTest

    name = f"test_gv_custom_{uuid.uuid4().hex[:8]}"
    try:
        vs = GuardianViewSet(
            model=Author,
            name=name,
            manage_view_class="tests.test1.app.views.CustomGuardianManageViewForTest",
        )
        manage_class = vs.get_all_views()["manage"]
        assert issubclass(manage_class, CustomGuardianManageViewForTest)
    finally:
        with _REGISTRY_LOCK:
            _REGISTRY.pop(name, None)


@pytest.mark.django_db
def test_child_list_with_accept_global_allows_object_perm_on_parent(
    client_guardian, user_guardian, cv_guardian_publisher, publisher_a, monkeypatch
):
    """With cv_guardian_accept_global_perms=True an object permission on the parent
    still grants access (the global permission is only an additional fallback)."""
    from tests.test1.app.views import GuardianBookListView

    monkeypatch.setattr(GuardianBookListView, "cv_guardian_accept_global_perms", True)
    user_guardian_object_perm(user_guardian, cv_guardian_publisher, "view", publisher_a)
    response = client_guardian.get(f"/guardian_publisher/{publisher_a.pk}/guardian_book/")
    assert response.status_code == 200


@pytest.mark.django_db
def test_child_list_with_accept_global_denies_without_any_parent_perm(client_guardian, publisher_a, monkeypatch):
    from tests.test1.app.views import GuardianBookListView

    monkeypatch.setattr(GuardianBookListView, "cv_guardian_accept_global_perms", True)
    response = client_guardian.get(f"/guardian_publisher/{publisher_a.pk}/guardian_book/")
    assert response.status_code == 403


# ── #121 migrated (phase 06.18, D-41): parent fallback is the Publisher's own ancestor policy ──────────
#
# The child view's cv_guardian_accept_global_perms used to relax the parent gate too. It now covers only that
# view's applicable local gate; a model-only Publisher grant is accepted only by
# cv_guardian_publisher.ancestor_policy.accept_global_perms, which applies to every descendant selecting Publisher.


@pytest.fixture
def publisher_ancestor_fallback(monkeypatch):
    from crud_views.lib.viewset import AncestorPolicy
    from tests.test1.app.views import cv_guardian_publisher

    monkeypatch.setattr(cv_guardian_publisher, "ancestor_policy", AncestorPolicy(accept_global_perms=True))


def _grant_global(user, *codenames):
    from django.contrib.auth.models import Permission, User

    for codename in codenames:
        user.user_permissions.add(Permission.objects.get(codename=codename))
    return User.objects.get(pk=user.pk)  # drop Django's per-instance permission cache


@pytest.mark.django_db
def test_child_list_flag_alone_no_longer_relaxes_parent(client, user_guardian, publisher_a, monkeypatch):
    from tests.test1.app.views import GuardianBookListView

    monkeypatch.setattr(GuardianBookListView, "cv_guardian_accept_global_perms", True)
    client.force_login(_grant_global(user_guardian, "view_publisher"))
    response = client.get(f"/guardian_publisher/{publisher_a.pk}/guardian_book/")
    assert response.status_code == 403


@pytest.mark.django_db
def test_accept_global_parent_global_perm_grants_child_list(
    client, user_guardian, publisher_a, publisher_ancestor_fallback
):
    client.force_login(_grant_global(user_guardian, "view_publisher"))
    response = client.get(f"/guardian_publisher/{publisher_a.pk}/guardian_book/")
    assert response.status_code == 200


@pytest.mark.django_db
def test_accept_global_parent_global_perm_grants_child_detail(
    client, user_guardian, cv_guardian_book, publisher_a, book_under_publisher_a, publisher_ancestor_fallback
):
    """Parent: global view perm only. The book itself still needs its own grant (the Publisher fallback cannot
    relax the strict Book object gate)."""
    url = f"/guardian_publisher/{publisher_a.pk}/guardian_book/{book_under_publisher_a.pk}/detail/"
    user = _grant_global(user_guardian, "view_publisher", "view_book")
    client.force_login(user)
    assert client.get(url).status_code == 403  # strict Book view: the global view_book does not count

    user_guardian_object_perm(user, cv_guardian_book, "view", book_under_publisher_a)
    client.force_login(_grant_global(user))
    assert client.get(url).status_code == 200


@pytest.mark.parametrize("child_flag", [True, False])
@pytest.mark.parametrize("parent_fallback", [True, False])
@pytest.mark.django_db
def test_accept_global_parent_global_perm_grants_child_create(
    client, user_guardian, publisher_a, monkeypatch, parent_fallback, child_flag
):
    """Create needs 'change' on the parent (default Write pair); a global grant counts only with the Publisher's
    ancestor fallback, whatever the create view's own flag. Nested create gains no model-add gate."""
    from crud_views.lib.viewset import AncestorPolicy
    from tests.test1.app.views import GuardianBookCreateView, cv_guardian_publisher

    monkeypatch.setattr(cv_guardian_publisher, "ancestor_policy", AncestorPolicy(accept_global_perms=parent_fallback))
    monkeypatch.setattr(GuardianBookCreateView, "cv_guardian_accept_global_perms", child_flag, raising=False)
    client.force_login(_grant_global(user_guardian, "change_publisher"))
    response = client.get(f"/guardian_publisher/{publisher_a.pk}/guardian_book/create/")
    assert response.status_code == (200 if parent_fallback else 403)


@pytest.mark.django_db
def test_accept_global_parent_wrong_global_perm_still_denies_create(
    client, user_guardian, publisher_a, publisher_ancestor_fallback
):
    """A global 'view' on the parent does not satisfy the create gate's 'change'."""
    client.force_login(_grant_global(user_guardian, "view_publisher"))
    response = client.get(f"/guardian_publisher/{publisher_a.pk}/guardian_book/create/")
    assert response.status_code == 403


@pytest.mark.django_db
def test_strict_mode_ignores_global_parent_perm(client, user_guardian, publisher_a):
    """Default (flag off): a global permission on the parent is not enough."""
    client.force_login(_grant_global(user_guardian, "view_publisher"))
    response = client.get(f"/guardian_publisher/{publisher_a.pk}/guardian_book/")
    assert response.status_code == 403


@pytest.mark.django_db
def test_accept_global_parent_perm_still_runs_action_enabled_gate(
    client, user_guardian, publisher_a, monkeypatch, publisher_ancestor_fallback
):
    """The state gate for no-object child views applies after the permission check."""
    from tests.test1.app.views import GuardianBookCreateView

    monkeypatch.setattr(GuardianBookCreateView, "cv_action_enabled", classmethod(lambda cls, user, obj=None: False))
    client.force_login(_grant_global(user_guardian, "change_publisher"))
    response = client.get(f"/guardian_publisher/{publisher_a.pk}/guardian_book/create/")
    assert response.status_code == 403
