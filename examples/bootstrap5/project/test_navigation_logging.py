"""Exercise the example's installed console handler, including its real formatting."""

import json
import logging
from contextlib import contextmanager
from io import StringIO

import pytest
from django.conf import settings as django_settings
from django.contrib.auth.models import AnonymousUser
from django.test import RequestFactory

from crud_views_experimental.navigation import Navigation, NavigationContext, NavNode

LOGGER = "crud_views.experimental.navigation"
NAME = "example-counts\nsecond-line"


def configured_handlers():
    # Pytest also attaches capture handlers to non-propagating loggers. Observe
    # only the named handlers that Django installed from the example settings.
    names = django_settings.LOGGING.get("loggers", {}).get(LOGGER, {}).get("handlers", ())
    return [handler for handler in logging.getLogger(LOGGER).handlers if handler.name in names]


@contextmanager
def configured_stream():
    """Redirect application-owned handlers without installing or reconfiguring them."""
    stream = StringIO()
    originals = []
    try:
        for handler in configured_handlers():
            if isinstance(handler, logging.StreamHandler):
                originals.append((handler, handler.setStream(stream)))
        yield stream
    finally:
        for handler, original in originals:
            handler.setStream(original)


def consume_navigation():
    request = RequestFactory().get("/current/")
    request.user = AnonymousUser()
    result = Navigation(
        items=[
            NavNode(
                id="ordinary",
                label="private-navigation-label",
                url="/private-navigation-destination/",
                private_value="private-metadata-value",
            )
        ],
    ).resolve(NavigationContext(request=request), name=NAME)
    assert "private-navigation-label" in result.render()
    assert result.to_data()[0]["metadata"] == {"private_value": "private-metadata-value"}
    return result


def expected_counts():
    return [
        {"name": NAME, "operation": operation, "queries": 0, "databases": {}}
        for operation in ("build", "render", "export")
    ]


def test_default_debug_navigation_counts_reach_configured_console(settings):
    settings.DEBUG = True
    if hasattr(settings, "CRUD_VIEWS_NAVIGATION_DIAGNOSTICS"):
        del settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS
    with configured_stream() as output:
        consume_navigation()
    assert [json.loads(line) for line in output.getvalue().splitlines()] == expected_counts()


@pytest.mark.parametrize("debug", [False, True])
@pytest.mark.parametrize("mode", ["unset", None, "off", "log", "comment", "both"])
def test_configured_console_respects_debug_and_explicit_modes(debug, mode, settings):
    settings.DEBUG = debug
    if mode == "unset":
        if hasattr(settings, "CRUD_VIEWS_NAVIGATION_DIAGNOSTICS"):
            del settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS
    else:
        settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = mode
    effective = ("log" if debug else "off") if mode in ("unset", None) else mode
    with configured_stream() as output:
        result = consume_navigation()
    text = output.getvalue()
    # Exact three JSON lines pin count-only output and exclude duplicated records,
    # node labels, destinations, metadata, SQL and injected physical log lines.
    expected = expected_counts() if effective in ("log", "both") else []
    assert [json.loads(line) for line in text.splitlines()] == expected
    assert result.diagnostics == (
        {record["operation"]: record for record in expected_counts()} if effective != "off" else {}
    )
    assert "SELECT" not in text
    assert "private-" not in text


def test_example_logger_preserves_other_logging_and_does_not_propagate(settings):
    settings.CRUD_VIEWS_NAVIGATION_DIAGNOSTICS = "log"
    logger = logging.getLogger(LOGGER)
    assert settings.LOGGING["disable_existing_loggers"] is False
    assert logger.level == logging.INFO
    assert logger.propagate is False
    assert logger.disabled is False
    handlers = configured_handlers()
    assert len(handlers) == 1
    assert type(handlers[0]) is logging.StreamHandler
    assert handlers[0].level == logging.INFO
    assert logging.getLogger("django").disabled is False
    assert logging.getLogger("django.server").handlers

    root = logging.getLogger()
    root_output = StringIO()
    probe = logging.StreamHandler(root_output)
    root.addHandler(probe)
    try:
        with configured_stream() as output:
            consume_navigation()
        assert [json.loads(line) for line in output.getvalue().splitlines()] == expected_counts()
        assert root_output.getvalue() == ""
        logging.getLogger("example.unrelated").warning("unrelated logger remains visible")
        assert root_output.getvalue() == "unrelated logger remains visible\n"
    finally:
        root.removeHandler(probe)
        probe.close()


def test_console_stream_is_restored_even_on_failure():
    handler = configured_handlers()[0]
    original = handler.stream
    with pytest.raises(RuntimeError, match="test failure"), configured_stream() as output:
        assert handler.stream is output
        raise RuntimeError("test failure")
    assert handler.stream is original
