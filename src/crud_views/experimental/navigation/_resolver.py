"""Build the explicitly requested tree and export its retained result."""

from dataclasses import asdict

from . import ResolvedNavigation


def resolve_navigation(navigation, context, *, name):
    return ResolvedNavigation(
        name=name,
        label=name,
        nodes=[],
        template=navigation.template,
        node_content_template=navigation.node_content_template,
    )


def navigation_data(result):
    return [asdict(node) for node in result.nodes]
