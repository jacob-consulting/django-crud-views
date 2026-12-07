"""The example explicitly adopts experimental navigation using its single feature catalogue."""

from django.utils.translation import gettext_lazy as _

from crud_views_experimental.navigation import Navigation, NavNode
from project.features import navigation_groups


def build_main(context):
    """Keep selection and ordering here; the resolver applies shared target access checks."""
    groups = []
    theming = None
    for group, features in navigation_groups():
        children = []
        for feature in features:
            target = (
                {"viewset": feature.navigation_viewset, "key": feature.navigation_key}
                if feature.navigation_viewset is not None
                else {"url_name": feature.url_name}
            )
            node = NavNode(id=feature.url_name, label=feature.title, icon=feature.icon, **target)
            if feature.url_name == "theming-index":
                theming = node
            else:
                children.append(node)
        if children:
            groups.append(NavNode(id=group.key, label=group.title, icon=group.icon, children=children))
    if theming is not None:
        groups.append(theming)
    return groups


main_navigation = Navigation(items=build_main, label=_("Main navigation"))
