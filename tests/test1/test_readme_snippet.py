"""Execute the published README declarations against the existing Author fixtures."""

import re
from pathlib import Path

import pytest
from django.core.checks import ERROR
from django.urls import include, path, reverse

README = Path(__file__).resolve().parents[2] / "README.md"


def _readme_source():
    text = README.read_text(encoding="utf-8")
    heading = "## This is all you write\n"
    assert text.count(heading) == 1, f"Missing or duplicated README heading: {heading.strip()}"
    section = text.split(heading, 1)[1].split("\n## ", 1)[0]
    fence = re.search(r"^```python\n(.*?)^```$", section, re.M | re.S)
    assert fence is not None, f"Missing README Python fence under {heading.strip()}"
    source = fence.group(1)
    # These are the only adaptations: fixture model import and unique registry name.
    for old, new in ((".models", "tests.test1.app.models"), ('name="author"', 'name="readme"')):
        assert source.count(old) == 1, f"Missing or ambiguous README replacement target: {old}"
        source = source.replace(old, new)
    return source


# Execute once at import time; repeated registration would collide in the global registry.
_namespace = {"__name__": __name__}
exec(compile(_readme_source(), str(README), "exec"), _namespace)
cv_readme = _namespace["cv_author"]


urlpatterns = [path("", include(cv_readme.urlpatterns))]


def test_readme_system_checks():
    errors = [message for check in cv_readme.checks() for message in check.messages() if message.level >= ERROR]
    assert not errors, "\n".join(str(message) for message in errors)


@pytest.mark.urls("tests.test1.test_readme_snippet")
@pytest.mark.django_db
@pytest.mark.parametrize(
    ("key", "permission"),
    [("list", "view"), ("detail", "view"), ("create", "add"), ("update", "change"), ("delete", "delete")],
)
def test_readme_crud_pages_render(request, author_douglas_adams, key, permission):
    client = request.getfixturevalue(f"client_user_author_{permission}")
    kwargs = {"pk": author_douglas_adams.pk} if key in {"detail", "update", "delete"} else {}
    response = client.get(reverse(cv_readme.get_router_name(key), kwargs=kwargs))
    assert response.status_code == 200
    content = response.content.decode()
    if key in {"list", "detail", "delete"}:
        assert author_douglas_adams.first_name in content
        assert author_douglas_adams.last_name in content
    if key in {"create", "update"}:
        for field in ("first_name", "last_name"):
            assert f'name="{field}"' in content
            if key == "update":
                assert f'value="{getattr(author_douglas_adams, field)}"' in content
    if key == "delete":
        assert str(author_douglas_adams) in content
        assert re.search(r'<form\b[^>]*\bmethod="post"', content)
        assert 'name="csrfmiddlewaretoken"' in content
