"""Render an explicitly resolved experimental navigation without rebuilding it."""

from django import template

register = template.Library()


@register.simple_tag(takes_context=True)
def render_navigation(context, result, template=None, instance_id=None):
    return result.render(context=context, template=template, instance_id=instance_id)
