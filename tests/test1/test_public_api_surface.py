"""Curated public-API surface for core views and the workflow & polymorphic extensions."""

import ast
import importlib
import re

from tests.test1.test_stability_doc import POLICY, parse_import_declarations


def test_deletion_public_exports_match_policy():
    from dataclasses import is_dataclass

    from crud_views.lib import deletion
    from crud_views.lib.views import delete as delete_view

    names = {
        "inspect_deletion",
        "DeleteInspection",
        "RelatedObjects",
        "DeletePreviewContribution",
        "DeletePreviewBoundary",
        "merge_delete_preview",
        "execute_deletion",
        "NativeDeleteBlocked",
    }
    assert set(getattr(deletion, "__all__", ())) == names
    text = POLICY.read_text()
    declarations = [
        (name, line) for module, name, line in parse_import_declarations(text) if module == deletion.__name__
    ]
    assert {name for name, _ in declarations} == names
    for name, line in declarations:
        assert getattr(deletion, name, None) is not None
        assert "(provisional)" in text.splitlines()[line - 1]
    for name in ("RelatedObjects", "inspect_deletion", "merge_delete_preview", "execute_deletion"):
        assert getattr(deletion, name) is getattr(delete_view, name)
    assert deletion.NativeDeleteBlocked is deletion._NativeDeleteBlocked is delete_view._NativeDeleteBlocked
    assert issubclass(deletion.RelatedObjects, tuple)
    assert deletion.RelatedObjects._fields == ("tree", "summary", "protected")
    for record in (deletion.DeleteInspection, deletion.DeletePreviewContribution, deletion.DeletePreviewBoundary):
        assert is_dataclass(record)
        assert record.__dataclass_params__.frozen


def test_app_developer_reexports_preserve_identity():
    import crud_views.lib.table as table
    import crud_views.lib.view as view
    import crud_views.lib.views as views
    from crud_views.lib.table.columns import NaturalDayColumn, NaturalTimeColumn
    from crud_views.lib.view.base import cv_is_modal_request
    from crud_views.lib.view.buttons import FilterContextButton
    from crud_views.lib.views.list import ListViewFilterFormHelper

    policy_text = POLICY.read_text()
    declarations = parse_import_declarations(policy_text)
    for package, implementation, tier in (
        (table, NaturalDayColumn, "stable"),
        (table, NaturalTimeColumn, "stable"),
        (view, FilterContextButton, "stable"),
        (view, cv_is_modal_request, "provisional"),
        (views, ListViewFilterFormHelper, "stable"),
    ):
        name = implementation.__name__
        assert name in package.__all__, f"{name} is missing from {package.__name__}.__all__"
        assert getattr(package, name, None) is implementation, f"{name} must preserve its defining identity"
        matches = [line for path, declared, line in declarations if (path, declared) == (package.__name__, name)]
        assert len(matches) == 1, f"{package.__name__}.{name} must have one canonical policy declaration"
        assert f"({tier})" in policy_text.splitlines()[matches[0] - 1].lower()


def test_list_reference_natural_columns_match_policy_and_package():
    from crud_views.lib.table.columns import NaturalDayColumn, NaturalTimeColumn

    reference = POLICY.parents[1] / "reference/list_view.md"
    implementations = {column.__name__: column for column in (NaturalDayColumn, NaturalTimeColumn)}
    imports = [
        (node.module, alias.name)
        for fence in re.findall(r"```python\n(.*?)```", reference.read_text(), re.DOTALL)
        for node in ast.walk(ast.parse(fence))
        if isinstance(node, ast.ImportFrom)
        for alias in node.names
        if alias.name in implementations
    ]
    assert set(imports) == {("crud_views.lib.table", name) for name in implementations}
    policy_text = POLICY.read_text()
    declarations = parse_import_declarations(policy_text)
    for module, name in imports:
        matches = [line for path, declared, line in declarations if (path, declared) == (module, name)]
        assert len(matches) == 1, f"{module}.{name} must have one canonical policy declaration"
        assert "stable" in policy_text.splitlines()[matches[0] - 1].lower()
        assert getattr(importlib.import_module(module), name, None) is implementations[name]


def test_core_views_exports_every_name_in_all():
    import crud_views.lib.views as views

    for name in views.__all__:
        assert getattr(views, name, None) is not None, (
            f"{name} is in __all__ but not resolvable from crud_views.lib.views"
        )


def test_core_form_and_manage_exports_preserve_identity():
    import crud_views.lib.views as views
    from crud_views.lib.views.form import (
        CustomFormNoObjectView,
        CustomFormNoObjectViewPermissionRequired,
        CustomFormView,
        CustomFormViewPermissionRequired,
    )
    from crud_views.lib.views.manage import ManageView

    for implementation in (
        CustomFormView,
        CustomFormNoObjectView,
        CustomFormViewPermissionRequired,
        CustomFormNoObjectViewPermissionRequired,
        ManageView,
    ):
        name = implementation.__name__
        assert name in views.__all__, f"{name} is missing from crud_views.lib.views.__all__"
        assert getattr(views, name, None) is implementation, f"{name} must preserve its defining class identity"


def test_manage_class_dotted_setting_path_remains_valid():
    from django.utils.module_loading import import_string

    from crud_views.lib.settings import CrudViewsSettings
    from crud_views.lib.views.manage import ManageView

    assert import_string("crud_views.lib.views.manage.ManageView") is ManageView
    assert CrudViewsSettings.model_fields["manage_view_class"].default is None


def test_ordered_down_export_preserves_class_and_permission_contract():
    from crud_views.lib.view import CrudViewPermissionRequiredMixin
    from crud_views.lib.views import OrderedDownViewPermissionRequired
    from crud_views.lib.views.action_ordered import OrderedDownView
    from crud_views.lib.views.action_ordered import OrderedDownViewPermissionRequired as implementation

    assert OrderedDownViewPermissionRequired is implementation
    assert implementation.__bases__ == (CrudViewPermissionRequiredMixin, OrderedDownView)
    assert implementation.cv_permission == "change"


def test_ordered_down_former_name_not_exported():
    import crud_views.lib.views as views
    from crud_views.lib.views import action_ordered

    former_name = "OrderedUp" + "DownPermissionRequired"
    assert not hasattr(views, former_name)
    assert not hasattr(action_ordered, former_name)
    assert former_name not in views.__all__


def test_polymorphic_lib_exports_every_name_in_all():
    import crud_views_polymorphic.lib as poly_lib

    for name in poly_lib.__all__:
        assert hasattr(poly_lib, name), f"{name} is in __all__ but not importable from crud_views_polymorphic.lib"


def test_polymorphic_lib_exposes_delete_and_content_type_form():
    from crud_views_polymorphic.lib import (
        PolymorphicContentTypeForm,
        PolymorphicDeleteView,
        PolymorphicDeleteViewPermissionRequired,
    )
    from crud_views_polymorphic.lib.create_select import PolymorphicContentTypeForm as _form
    from crud_views_polymorphic.lib.delete import (
        PolymorphicDeleteView as _delete,
    )
    from crud_views_polymorphic.lib.delete import (
        PolymorphicDeleteViewPermissionRequired as _delete_perm,
    )

    assert PolymorphicContentTypeForm is _form
    assert PolymorphicDeleteView is _delete
    assert PolymorphicDeleteViewPermissionRequired is _delete_perm


def test_workflow_lib_exports_every_name_in_all():
    import crud_views_workflow.lib as wf_lib

    for name in wf_lib.__all__:
        assert getattr(wf_lib, name) is not None, (
            f"{name} is in __all__ but not resolvable from crud_views_workflow.lib"
        )


def test_workflow_lib_names_resolve_to_the_same_objects_as_deep_paths():
    from crud_views_workflow.lib import (
        BadgeEnum,
        WorkflowComment,
        WorkflowForm,
        WorkflowModelMixin,
        WorkflowView,
        WorkflowViewPermissionRequired,
    )
    from crud_views_workflow.lib.enums import BadgeEnum as _badge
    from crud_views_workflow.lib.enums import WorkflowComment as _comment
    from crud_views_workflow.lib.forms import WorkflowForm as _form
    from crud_views_workflow.lib.mixins import WorkflowModelMixin as _mixin
    from crud_views_workflow.lib.views import WorkflowView as _view
    from crud_views_workflow.lib.views import WorkflowViewPermissionRequired as _view_perm

    assert BadgeEnum is _badge
    assert WorkflowComment is _comment
    assert WorkflowForm is _form
    assert WorkflowModelMixin is _mixin
    assert not hasattr(WorkflowModelMixin, "state_increment")
    assert WorkflowView is _view
    assert WorkflowViewPermissionRequired is _view_perm


def test_workflow_lib_unknown_attribute_raises_attribute_error():
    import pytest

    import crud_views_workflow.lib as wf_lib

    with pytest.raises(AttributeError):
        _ = wf_lib.NoSuchName


def test_workflow_lib_exports_map_matches_all():
    """Drift guard: the lazy _EXPORTS map and __all__ must stay in sync so star-import,
    __dir__, and __getattr__ never disagree about the public surface."""
    import crud_views_workflow.lib as wf_lib

    assert set(wf_lib._EXPORTS) == set(wf_lib.__all__)
