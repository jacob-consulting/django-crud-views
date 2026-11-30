"""Experimental navigation resolves once for a real response and data export."""

import importlib
import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from django.http import HttpResponse
from django.template import Context, Template
from django.urls import reverse
from django.utils.safestring import mark_safe
from lxml import html

from crud_views.lib import link_access
from crud_views.lib.views import DetailView, DetailViewPermissionRequired
from crud_views.lib.viewset import ViewSet
from tests.test1.app.models import Publisher
from tests.test1.test_ancestor_authorization import _user, isolated_routes


def navigation_api():
    """Report the new public API as an assertion until the package exists."""
    try:
        api = importlib.import_module("crud_views.experimental.navigation")
    except ModuleNotFoundError as exc:
        if exc.name not in {"crud_views.experimental", "crud_views.experimental.navigation"}:
            raise
        api = None
    assert api is not None, "The experimental shared navigation resolver must be available"
    return api


@pytest.mark.django_db
def test_registered_destination_tracer(client, monkeypatch):
    api = navigation_api()
    provider_calls = []
    retained = []

    def build(suffix):
        vs = ViewSet(model=Publisher, name=f"navtracer{suffix}")

        class Destination(DetailViewPermissionRequired):
            cv_viewset = vs
            cv_context_actions = []

        def provider(context):
            provider_calls.append(context)
            return [api.NavNode(id="publisher", viewset=vs, key="detail", obj=context.view.object)]

        navigation = api.Navigation(items=provider, template="crud_views/experimental/navigation/tree.html")

        class Host(DetailView):
            cv_viewset = vs
            cv_key = "host"
            cv_path = "host"
            cv_context_actions = []

            def render_to_response(self, context, **kwargs):
                result = navigation.resolve(api.NavigationContext(request=self.request, view=self), name="tracer")
                retained.append(result)
                markup = Template(
                    '{% load crud_views_experimental_navigation %}{% render_navigation result %}'
                    '{{ exported|json_script:"navigation-data" }}'
                ).render(Context({**context, "result": result, "exported": result.to_data()}))
                return HttpResponse(markup)

        return SimpleNamespace(vs=vs, target=Destination, navigation=navigation), [vs]

    with isolated_routes(build) as routes:
        publisher = Publisher.objects.create(name='<script>alert("caption")</script>')
        allowed = _user("nav_allowed", (Publisher, "view"))
        client.force_login(allowed)
        checker = Mock(wraps=link_access.check_link_access)
        monkeypatch.setattr(link_access, "check_link_access", checker)
        response = client.get(reverse(routes.vs.get_router_name("host"), kwargs={"pk": publisher.pk}))
        assert response.status_code == 200
        document = html.fromstring(response.content)
        anchors = document.xpath("//a")
        url = reverse(routes.vs.get_router_name("detail"), kwargs={"pk": publisher.pk})
        assert [(anchor.text_content(), anchor.get("href")) for anchor in anchors] == [(publisher.name, url)]
        assert not document.xpath("//script[not(@type='application/json')]")
        exported = json.loads(document.xpath("//script[@id='navigation-data']/text()")[0])
        assert exported == retained[-1].to_data()
        assert exported[0]["url"] == url
        assert len(provider_calls) == checker.call_count == 1
        checker.assert_called_once_with(
            routes.target, provider_calls[0].request.user, obj=provider_calls[0].view.object, known_ancestors=()
        )
        retained[-1].render()
        retained[-1].to_data()
        assert len(provider_calls) == checker.call_count == 1

        denied = _user("nav_denied")
        client.force_login(denied)
        response = client.get(reverse(routes.vs.get_router_name("host"), kwargs={"pk": publisher.pk}))
        assert response.status_code == 200
        assert not html.fromstring(response.content).xpath("//a")
        assert retained[-1].to_data() == []
        assert len(provider_calls) == checker.call_count == 2
        assert client.get(url).status_code == 403


def test_declarations_preserve_values_until_resolution():
    api = navigation_api()
    provider = Mock(side_effect=AssertionError("eager provider"))
    caption = mark_safe("<b>caption</b>")
    node = api.NavNode(id="later", label=caption, children=provider, progress={"count": 3})
    navigation = api.Navigation(items=provider)
    assert node.label is caption
    assert node.children is provider
    assert navigation.items is provider
    provider.assert_not_called()
