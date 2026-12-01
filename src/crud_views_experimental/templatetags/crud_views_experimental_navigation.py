"""Render an explicitly resolved experimental navigation without rebuilding it."""

from django import template

register = template.Library()
_UNSET = object()


@register.simple_tag(takes_context=True)
def resolve_navigation(context, name, root=None, view=_UNSET):
    """Resolve a local attachment or global name, normally with ``as result``."""
    from crud_views_experimental.navigation import CrudViewNavigationMixin, NavigationContext
    from crud_views_experimental.navigation import resolve_navigation as resolve_named_navigation

    if view is _UNSET:
        view = context.get("view")
    if isinstance(view, CrudViewNavigationMixin) and name in view.cv_navigations:
        return view.cv_resolve_navigation(name)
    request = context.get("request", getattr(context, "request", None))
    if request is None and view is not None:
        request = getattr(view, "request", None)
    return resolve_named_navigation(name, NavigationContext(request=request, view=view, root=root))


@register.simple_tag(takes_context=True)
def render_navigation(context, result, template=None, instance_id=None):
    from crud_views_experimental.navigation._render import render_result

    return render_result(result, context=context, template=template, instance_id=instance_id)
