"""ViewSets respect model default managers without narrowing explicit Guardian scopes."""

import uuid
from types import SimpleNamespace

import pytest
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.db import models
from django.test.utils import isolate_apps

from crud_views.lib.viewset import _REGISTRY, ParentViewSet, ViewSet
from crud_views_guardian.lib.viewset import GuardianViewSet
from tests.test1.app.models import Book, Publisher


@pytest.fixture(params=["renamed", "filtered-default"])
def manager_scope(request, db, django_user_model):
    """Reuse Book's table without adding models to the shared test application."""
    with isolate_apps("tests.test1.app"):

        class VisibleManager(models.Manager):
            def get_queryset(self):
                return super().get_queryset().exclude(title__startswith="hidden")

        class ManagedBook(models.Model):
            title = models.CharField(max_length=200)
            publisher = models.ForeignKey(Publisher, on_delete=models.CASCADE, related_name="+")
            if request.param == "filtered-default":
                objects = models.Manager()
            visible = VisibleManager()
            all_rows = models.Manager()

            class Meta:
                app_label = "app"
                managed = False
                db_table = Book._meta.db_table
                default_manager_name = "visible"

        publisher = Publisher.objects.create(name="Selected publisher")
        other_publisher = Publisher.objects.create(name="Other publisher")
        for title, owner in (
            ("Alpha", publisher),
            ("Zulu", publisher),
            ("hidden child", publisher),
            ("Other", other_publisher),
            ("hidden other", other_publisher),
        ):
            Book.objects.create(title=title, publisher=owner)

        assert ManagedBook._default_manager.name == "visible"
        assert ManagedBook.all_rows.count() == 5
        assert ManagedBook.visible.count() == 3
        if request.param == "renamed":
            assert not hasattr(ManagedBook, "objects")
        else:
            assert ManagedBook._meta.managers[0].name == "objects"
            assert ManagedBook.objects.count() == 5

        ContentType.objects.clear_cache()
        content_type = ContentType.objects.get_for_model(ManagedBook)
        Permission.objects.create(
            content_type=content_type,
            codename="view_managedbook",
            name="Can view managed book",
        )
        user = django_user_model.objects.create(username="manager_superuser", is_superuser=True, is_active=True)
        suffix = uuid.uuid4().hex
        names = [f"manager_{kind}_{suffix}" for kind in ("parent", "core", "nested", "guardian")]
        try:
            parent = ViewSet(model=Publisher, name=names[0])
            core = ViewSet(model=ManagedBook, name=names[1], ordering="-title")
            nested = ViewSet(
                model=ManagedBook,
                name=names[2],
                ordering="-title",
                parent=ParentViewSet(name=parent.name, attribute="publisher"),
            )
            guardian = GuardianViewSet(model=ManagedBook, name=names[3])
            yield SimpleNamespace(
                model=ManagedBook,
                publisher=publisher,
                user=user,
                core=core,
                nested=nested,
                guardian=guardian,
            )
        finally:
            for name in names:
                _REGISTRY.pop(name, None)
            ContentType.objects.clear_cache()


def test_core_default_manager_without_parent_preserves_ordering(manager_scope):
    queryset = manager_scope.core.get_queryset(SimpleNamespace(kwargs={}))
    assert list(queryset.values_list("title", flat=True)) == ["Zulu", "Other", "Alpha"]


def test_core_default_manager_with_parent_preserves_scope_and_ordering(manager_scope):
    view = SimpleNamespace(kwargs={manager_scope.nested.parent.get_pk_name(): manager_scope.publisher.pk})
    queryset = manager_scope.nested.get_queryset(view)
    assert list(queryset.values_list("title", flat=True)) == ["Zulu", "Alpha"]


@pytest.mark.parametrize("explicit_none", [False, True], ids=["omitted", "none"])
def test_guardian_default_manager_scope(manager_scope, explicit_none):
    kwargs = {"qs": None} if explicit_none else {}
    queryset = manager_scope.guardian.get_objects_for_user(manager_scope.user, "view", **kwargs)
    assert list(queryset.order_by("title").values_list("title", flat=True)) == ["Alpha", "Other", "Zulu"]


@pytest.mark.parametrize("scope", ["unfiltered", "restricted", "empty"])
def test_guardian_preserves_supplied_queryset_scope_and_ordering(manager_scope, scope):
    queryset = manager_scope.model.all_rows.order_by("-title")
    expected = ["hidden other", "hidden child", "Zulu", "Other", "Alpha"]
    if scope == "restricted":
        queryset = queryset.filter(publisher=manager_scope.publisher)
        expected = ["hidden child", "Zulu", "Alpha"]
    elif scope == "empty":
        queryset = queryset.none()
        expected = []

    result = manager_scope.guardian.get_objects_for_user(manager_scope.user, "view", qs=queryset)
    assert list(result.values_list("title", flat=True)) == expected
