from io import StringIO

import pytest
from django.core.management import call_command
from django.db import connection, migrations, models
from django.db.migrations.loader import MigrationLoader
from django.utils import translation

from crud_views_workflow.models import WorkflowInfo

WORKFLOW_FIELD_LABELS = {
    "transition": "Transition",
    "state_old": "Old state",
    "state_new": "New state",
    "comment": "Comment",
    "user": "Actor",
    "timestamp": "Timestamp",
    "data": "Data",
    "workflow_object_content_type": "Workflow object content type",
    "workflow_object_pk": "Workflow object primary key",
}


def _assert_no_missing_workflow_migrations():
    out = StringIO()
    try:
        call_command("makemigrations", "cvw", check=True, dry_run=True, stdout=out, stderr=out)
    except SystemExit as exc:
        if exc.code:
            raise AssertionError(f"cvw has missing migrations:\n{out.getvalue()}") from exc
    assert "No changes detected" in out.getvalue(), f"cvw has missing migrations:\n{out.getvalue()}"


@pytest.mark.django_db
def test_workflow_app_has_no_missing_migrations():
    """`makemigrations --check` must be clean for the cvw app.

    Regression: the WorkflowInfo Meta index had no explicit name, so Django auto-generated a
    hashed name that differed from the name shipped in migration 0002, making `makemigrations`
    perpetually propose a RenameIndex for consumers.
    """
    _assert_no_missing_workflow_migrations()


@pytest.mark.django_db
def test_workflow_migration_drift_preserves_command_diagnostic(monkeypatch):
    # A model-option change exercises the real autodetector and its nonzero check-mode exit.
    monkeypatch.setitem(WorkflowInfo._meta.original_attrs, "verbose_name", "Injected workflow label")
    with pytest.raises(AssertionError, match="cvw has missing migrations:") as failure:
        _assert_no_missing_workflow_migrations()
    assert isinstance(failure.value.__cause__, SystemExit)
    assert failure.value.__cause__.code == 1
    assert "Change Meta options on workflowinfo" in str(failure.value)


def test_workflow_model_labels_english():
    with translation.override("en"):
        assert WorkflowInfo.__name__ == "WorkflowInfo"
        assert str(WorkflowInfo._meta.verbose_name) == "Workflow entry"
        assert str(WorkflowInfo._meta.verbose_name_plural) == "Workflow entries"
        assert {
            field.name: str(field.verbose_name) for field in WorkflowInfo._meta.fields if not field.auto_created
        } == WORKFLOW_FIELD_LABELS
    assert isinstance(WorkflowInfo._meta.pk, models.BigAutoField)
    assert WorkflowInfo._meta.pk.auto_created
    generic_key = WorkflowInfo._meta.get_field("workflow_object")
    assert (generic_key.ct_field, generic_key.fk_field) == ("workflow_object_content_type", "workflow_object_pk")


@pytest.mark.django_db(transaction=True)
def test_workflow_metadata_only_migration():
    loader = MigrationLoader(connection)
    predecessor = ("cvw", "0002_rename_workflow_object_id_to_pk")
    target = ("cvw", "0003_workflowinfo_verbose_names")
    assert target in loader.disk_migrations
    migration = loader.disk_migrations[target]
    assert predecessor in migration.dependencies
    assert len(migration.operations) == 10
    assert sum(isinstance(operation, migrations.AlterModelOptions) for operation in migration.operations) == 1
    field_operations = [operation for operation in migration.operations if isinstance(operation, migrations.AlterField)]
    assert {operation.name for operation in field_operations} == WORKFLOW_FIELD_LABELS.keys()
    assert all(operation.model_name == "workflowinfo" for operation in field_operations)
    assert all(
        operation.name == "workflowinfo"
        for operation in migration.operations
        if isinstance(operation, migrations.AlterModelOptions)
    )

    before = loader.project_state([predecessor])
    after = loader.project_state([target])
    model_key = ("cvw", "workflowinfo")
    old_model = before.models.pop(model_key)
    new_model = after.models.pop(model_key)
    assert before.models == after.models
    assert old_model.bases == new_model.bases
    assert old_model.managers == new_model.managers
    options = dict(new_model.options)
    assert options.pop("verbose_name") == "Workflow entry"
    assert options.pop("verbose_name_plural") == "Workflow entries"
    assert options == old_model.options
    assert [index.name for index in options["indexes"]] == ["cvw_workflo_workflo_idx"]
    assert new_model.fields.keys() == old_model.fields.keys()
    for name, old_field in old_model.fields.items():
        # State dictionary keys carry field identity; rendered fields may also acquire .name.
        old_path, old_args, old_kwargs = old_field.deconstruct()[1:]
        new_path, new_args, new_kwargs = new_model.fields[name].deconstruct()[1:]
        if name in WORKFLOW_FIELD_LABELS:
            assert new_kwargs.pop("verbose_name") == WORKFLOW_FIELD_LABELS[name]
        assert (new_path, new_args, new_kwargs) == (old_path, old_args, old_kwargs)

    out = StringIO()
    call_command("sqlmigrate", *target, stdout=out, stderr=out)
    statements = [
        line.strip()
        for line in out.getvalue().splitlines()
        if line.strip() and not line.strip().startswith("--") and line.strip() not in {"BEGIN;", "COMMIT;"}
    ]
    assert statements == [], out.getvalue()
