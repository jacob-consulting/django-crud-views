from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db import models
from django.utils.translation import gettext_lazy as _


class WorkflowInfo(models.Model):
    transition = models.CharField(_("Transition"), max_length=255)
    state_old = models.CharField(_("Old state"), max_length=255)
    state_new = models.CharField(_("New state"), max_length=255)
    # NULL = no comment given, kept for existing rows.
    comment = models.TextField(_("Comment"), null=True, blank=True)  # NOSONAR S6553
    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name=_("Actor"), on_delete=models.SET_NULL, null=True)
    timestamp = models.DateTimeField(_("Timestamp"), auto_now_add=True)
    data = models.JSONField(_("Data"), default=dict, blank=True, null=True)
    workflow_object_content_type = models.ForeignKey(
        ContentType, verbose_name=_("Workflow object content type"), on_delete=models.CASCADE
    )
    workflow_object_pk = models.CharField(_("Workflow object primary key"), max_length=255)
    workflow_object = GenericForeignKey("workflow_object_content_type", "workflow_object_pk")

    class Meta:
        verbose_name = _("Workflow entry")
        verbose_name_plural = _("Workflow entries")
        # RUF012: Django Meta option, not a typed class attribute
        indexes = [  # noqa: RUF012
            # Explicit name matches migration 0002 (AddIndex). Without it, Django auto-generates a
            # hashed name that differs from the shipped migration, causing perpetual RenameIndex drift.
            models.Index(
                fields=["workflow_object_pk", "workflow_object_content_type"],
                name="cvw_workflo_workflo_idx",
            ),
        ]
