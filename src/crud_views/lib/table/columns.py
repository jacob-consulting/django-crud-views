import django_tables2 as tables
from django_tables2 import Column

from crud_views.lib.exceptions import ViewSetKeyFoundError, ignore_exception
from crud_views.lib.link_access import _LINK_ALLOWED, _known_link_ancestors, _link_access
from crud_views.lib.table.attrs import ColAttr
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


class LinkChildColumn(tables.TemplateColumn):
    def __init__(self, name: str, key: str = "list", **extra):
        self.name = name
        self.key = key
        if "orderable" not in extra:
            extra["orderable"] = False
        if "template_code" not in extra and "template_name" not in extra:
            extra["template_name"] = "crud_views/columns/child.html"
        super().__init__(**extra)

    def render(self, table, record, **kwargs):

        viewset = ViewSet.get_viewset(self.name)
        data = viewset.get_meta(table.view.cv_get_view_context())
        data.update({"url": table.view.cv_get_child_url(self.name, self.key, record)})
        self.extra_context.update(data)
        return super().render(table=table, record=record, **kwargs)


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
    pass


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
