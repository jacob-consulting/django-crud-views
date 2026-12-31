from contextlib import contextmanager
from copy import copy

import django_tables2 as tables
from django_tables2 import Column

from crud_views.lib.exceptions import ViewSetKeyFoundError, ignore_exception
from crud_views.lib.link_access import _LINK_ALLOWED, _known_link_ancestors, _link_access
from crud_views.lib.table.attrs import ColAttr
from crud_views.lib.view.visibility import _inaccessible_action_mode
from crud_views.lib.viewset import ViewSet


class ViewAwareColumnMixin:
    pass


class ActionColumn(tables.TemplateColumn):
    def __init__(self, **extra):
        if "orderable" not in extra:
            extra["orderable"] = False
        if "template_name" not in extra:
            extra["template_name"] = "crud_views/columns/actions.html"
        if "attrs" not in extra:
            extra["attrs"] = ColAttr.action
        super().__init__(**extra)

    def render(self, table, **kwargs):
        self.extra_context["view"] = table.view
        return super().render(table=table, **kwargs)


@contextmanager
def _bind_template_cell(bound, column, record):
    # BoundRow.items() leaves the previous cell's HTML in place until render returns.
    # Templates reach the same binding via "column" and "table.columns.<name>".
    previous_column, previous_value = bound.column, bound.current_value
    missing = object()
    previous_record = getattr(bound, "current_record", missing)
    try:
        bound.column, bound.current_record, bound.current_value = column, record, ""
        yield
    finally:
        bound.column, bound.current_value = previous_column, previous_value
        if previous_record is missing:
            del bound.current_record
        else:
            bound.current_record = previous_record


class LinkChildColumn(tables.TemplateColumn):
    # Keep inherited render checked even when a subclass initializes TemplateColumn directly.
    check_access = True

    def __init__(self, name: str, key: str = "list", *, check_access=True, **extra):
        self.name = name
        self.key = key
        self.check_access = check_access
        if "orderable" not in extra:
            extra["orderable"] = False
        if "template_code" not in extra and "template_name" not in extra:
            extra["template_name"] = "crud_views/columns/child.html"
        super().__init__(**extra)

    def render(self, table, record, **kwargs):
        host = table.view
        viewset = ViewSet.get_viewset(self.name)
        data = viewset.get_meta(host.cv_get_view_context())
        data["url"] = host.cv_get_child_url(self.name, self.key, record)
        if not self.check_access:
            self.extra_context.update(data)
            return super().render(table=table, record=record, **kwargs)

        target = viewset.get_view_class(self.key)
        known = _known_link_ancestors(target, host, immediate_parent=record)
        outcome = _link_access(
            target,
            host.request.user,
            obj=None,
            known_ancestors=known,
            rendering_view=host if host.cv_viewset is target.cv_viewset else None,
        )
        # the same lookup as every button: the value the target declares, by the refusal reason
        refused = outcome != _LINK_ALLOWED
        if refused:
            owner = f"view {target.__qualname__}"
            if _inaccessible_action_mode(target.cv_get_inaccessible_actions(), outcome, owner) != "disable":
                return ""
        return self._render_child_cell(table, record, data, outcome, **kwargs)

    def _render_child_cell(self, table, record, data, outcome, **kwargs):
        # Both TemplateColumn versions read these attributes at render time and prefer inline code.
        # Keep template selection and the destination local to this cell.
        cell = copy(self)
        cell.extra_context = {**self.extra_context, **data}
        if outcome != _LINK_ALLOWED:
            cell.template_code = None
            cell.template_name = "crud_views/columns/child_disabled.html"
            cell.extra_context.update(record=record, cv_disabled_reason=outcome, url="")

        kwargs["column"] = cell
        with _bind_template_cell(kwargs["bound_column"], cell, record):
            return super(LinkChildColumn, cell).render(table=table, record=record, **kwargs)


@ignore_exception(ViewSetKeyFoundError)
def _detail_destination(host, record, check_access):
    """Keep missing-view handling local to lookup so errors in access hooks propagate."""
    url = host.cv_get_url("detail", obj=record)
    target = host.cv_viewset.get_view_class("detail") if check_access else None
    return url, target


class LinkDetailColumnMixin:
    # Subclasses that initialize Column directly still inherit a checked get_url.
    check_access = True

    def __init__(self, *args, check_access=True, **kwargs):
        self.check_access = check_access
        super().__init__(*args, **kwargs)

    def get_url(self, table, record, **kwargs):
        host = table.view
        destination = _detail_destination(host, record, self.check_access)
        if destination is None:
            return None
        url, target = destination
        if not self.check_access:
            return url

        known = _known_link_ancestors(target, host)
        outcome = _link_access(
            target,
            host.request.user,
            obj=record,
            known_ancestors=known,
            rendering_view=host if host.cv_viewset is target.cv_viewset else None,
        )
        return url if outcome == _LINK_ALLOWED else None


class LinkDetailColumn(LinkDetailColumnMixin, Column):
    pass


class UUIDColumn(tables.TemplateColumn):
    def __init__(self, template_name="crud_views/columns/uuid.html", **extra):
        if "orderable" not in extra:
            extra["orderable"] = True
        super().__init__(template_name=template_name, **extra)

    def render(self, table, value, **kwargs):
        self.extra_context["view"] = table.view
        self.extra_context["uuid_short"] = str(value).split("-")[0]
        return super().render(table=table, value=value, **kwargs)


class UUIDLinkDetailColumn(LinkDetailColumnMixin, UUIDColumn):
    def render(self, table, value, **kwargs):
        if not self.check_access:
            return super().render(table=table, value=value, **kwargs)
        with _bind_template_cell(kwargs["bound_column"], self, kwargs["record"]):
            return super().render(table=table, value=value, **kwargs)


class NaturalTimeColumn(tables.TemplateColumn):
    def __init__(self, template_code=None, template_name="crud_views/columns/naturaltime.html", **extra):
        from .table import Table

        if "attrs" not in extra:
            extra["attrs"] = Table.ca.w10

        super().__init__(template_code=template_code, template_name=template_name, **extra)


class NaturalDayColumn(tables.TemplateColumn):
    def __init__(self, template_code=None, template_name="crud_views/columns/naturalday.html", **extra):
        from .table import Table

        if "attrs" not in extra:
            extra["attrs"] = Table.ca.w10

        super().__init__(template_code=template_code, template_name=template_name, **extra)
