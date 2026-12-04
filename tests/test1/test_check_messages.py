import pytest

from crud_views.lib.check import REGS, CheckAttribute, CheckAttributeReg, CheckEitherAttribute, CheckTemplate


class BothSet:
    attr_a = "x"
    attr_b = "y"


class NeitherSet:
    attr_a = None
    attr_b = None


def test_check_either_attribute_both_set_emits_both_message():
    check = CheckEitherAttribute(context=BothSet, id="E999", attribute1="attr_a", attribute2="attr_b")
    messages = list(check.messages())
    assert len(messages) == 1
    assert "Both attributes" in messages[0].msg
    assert "attr_a" in messages[0].msg
    assert "attr_b" in messages[0].msg


def test_check_either_attribute_neither_set_emits_neither_message():
    check = CheckEitherAttribute(context=NeitherSet, id="E999", attribute1="attr_a", attribute2="attr_b")
    messages = list(check.messages())
    assert len(messages) == 1
    assert "Neither attribute" in messages[0].msg
    assert "nor" in messages[0].msg


def test_crud_views_checks_registered_under_crud_views_tag():
    from django.core.checks.registry import registry

    assert "crud_views" in registry.tags_available()
    assert "my_new_tag" not in registry.tags_available()


class ExtendsValid:
    extends = "app/index.html"  # exists in the test app


class ExtendsMissing:
    extends = "does-not-exist.html"


class ExtendsUnset:
    extends = None


def test_check_template_unset_emits_no_message():
    check = CheckTemplate(context=ExtendsUnset, id="E111", attribute="extends")
    assert list(check.messages()) == []


def test_check_template_existing_emits_no_message():
    check = CheckTemplate(context=ExtendsValid, id="E111", attribute="extends")
    assert list(check.messages()) == []


def test_check_template_missing_emits_error():
    check = CheckTemplate(context=ExtendsMissing, id="E111", attribute="extends")
    messages = list(check.messages())
    assert len(messages) == 1
    assert "does-not-exist.html" in messages[0].msg
    assert messages[0].id == "viewset.E111"


@pytest.mark.parametrize(
    ("check_id", "attribute", "rule", "context_kind"),
    [
        (check_id, attribute, rule, context_kind)
        for check_id, attribute, rule in (
            ("E002", "name", "name"),
            ("E003", "prefix", "path"),
            ("E200", "cv_key", "name"),
            ("E201", "cv_path", "path"),
        )
        for context_kind in ("absent", "none")
    ]
    + [("E100", "name", "name", "plain"), ("E003", "prefix", "path", "viewset")],
)
def test_naming_check_missing_attribute(monkeypatch, cv_author, check_id, attribute, rule, context_kind):
    class MissingNamingAttribute:
        pass

    context = MissingNamingAttribute
    if context_kind == "none":
        monkeypatch.setattr(context, attribute, None, raising=False)
    if context_kind == "viewset":
        context = cv_author
        monkeypatch.setattr(context, attribute, None)
        assert str(context) != repr(context)
        naming_check = next(item for item in context.checks() if item.id == check_id)
    elif context_kind == "plain":
        naming_check = CheckAttribute(context=context, id=check_id, attribute=attribute)
    else:
        naming_check = CheckAttributeReg(
            context=context, id=check_id, attribute=attribute, reg=REGS[rule]["reg"], explanation=REGS[rule]["msg"]
        )

    messages = list(naming_check.messages())

    assert len(messages) == 1
    assert messages[0].id == f"viewset.{check_id}"
    assert "does not exist or is not set" in messages[0].msg
    assert attribute in messages[0].msg
    assert repr(context) in messages[0].msg
    assert REGS[rule]["msg"] not in messages[0].msg
    if context_kind == "viewset":
        assert "ViewSet" in messages[0].msg


@pytest.mark.parametrize(
    ("rule", "value", "nullable"),
    [
        ("name", "library", False),
        ("name", "library_books2", False),
        ("path", "library/books-2", False),
        ("path", "library_books", False),
        ("path", "", False),
        ("name", None, True),
        ("path", None, True),
    ],
)
def test_naming_check_valid_values(rule, value, nullable):
    class ValidNamingAttribute:
        name = value

    naming_check = CheckAttributeReg(
        context=ValidNamingAttribute,
        attribute="name",
        reg=REGS[rule]["reg"],
        explanation=REGS[rule]["msg"],
        nullable=nullable,
    )
    assert list(naming_check.messages()) == []


@pytest.mark.parametrize("context_kind", ["invalid", "absent", "none"])
@pytest.mark.parametrize("message_kind", ["default", "explanation", "custom", "both"])
def test_naming_check_message_precedence(monkeypatch, context_kind, message_kind):
    class NamingContext:
        pass

    if context_kind != "absent":
        monkeypatch.setattr(NamingContext, "name", "Invalid-Name" if context_kind == "invalid" else None, raising=False)
    options = {}
    if message_kind in ("explanation", "both"):
        options["explanation"] = REGS["name"]["msg"]
    if message_kind in ("custom", "both"):
        options["msg"] = "Custom {attribute}={value} on {context} ({eid})"
    naming_check = CheckAttributeReg(
        context=NamingContext, id="E002", attribute="name", reg=REGS["name"]["reg"], **options
    )

    messages = list(naming_check.messages())

    assert len(messages) == 1
    assert messages[0].id == "viewset.E002"
    message = messages[0].msg
    assert "NamingContext" in message
    assert "name" in message
    if context_kind != "invalid":
        assert "does not exist or is not set" in message
        assert REGS["name"]["msg"] not in message
        assert "Custom" not in message
        return

    assert "Invalid-Name" in message
    assert naming_check.get_message() == message
    assert (
        naming_check.get_message("Override {attribute}={value} ({eid})") == "Override name=Invalid-Name (viewset.E002)"
    )
    if message_kind in ("custom", "both"):
        assert message == f"Custom name=Invalid-Name on {NamingContext} (viewset.E002)"
        assert REGS["name"]["msg"] not in message
    elif message_kind == "explanation":
        assert REGS["name"]["msg"] in message
    else:
        assert "does not match regex" in message
        assert str(REGS["name"]["reg"]) in message


@pytest.mark.parametrize(
    ("check_id", "attribute", "value", "rule"),
    [("E200", "cv_key", "Invalid-Key", "name"), ("E201", "cv_path", "/invalid-path/", "path")],
)
def test_crud_view_naming_check_context(monkeypatch, check_id, attribute, value, rule):
    from tests.test1.app.views import AuthorListView

    monkeypatch.setattr(AuthorListView, attribute, value)
    naming_check = next(item for item in AuthorListView.checks() if item.id == check_id)

    messages = list(naming_check.messages())

    assert len(messages) == 1
    message = messages[0]
    assert message.id == f"viewset.{check_id}"
    assert "AuthorListView" in message.msg
    assert repr(AuthorListView) in message.msg
    assert attribute in message.msg
    assert value in message.msg
    assert REGS[rule]["msg"] in message.msg
