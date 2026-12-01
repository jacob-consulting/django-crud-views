"""Synchronous, operation-local execution counts; never retain SQL or parameters.

Each nested navigation scope observes the executions inside it too. These records
attribute work, not additive whole-request totals. No async/thread attribution or
permission-cache management is attempted here.
"""

import json
import logging
from contextlib import ExitStack, contextmanager

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.db import connections

_LOGGER = logging.getLogger("crud_views.experimental.navigation")
_MODES = ("off", "log", "comment", "both")


def get_mode():
    """Read raw settings at invocation; importing declarations never captures them."""
    mode = getattr(settings, "CRUD_VIEWS_NAVIGATION_DIAGNOSTICS", None)
    if mode is None:
        return "log" if settings.DEBUG else "off"
    if not isinstance(mode, str) or mode not in _MODES:
        raise ImproperlyConfigured("CRUD_VIEWS_NAVIGATION_DIAGNOSTICS must be None, off, log, comment or both.")
    return mode


@contextmanager
def collect(name, operation, mode):
    """Install only for enabled operations; count execute/executemany invocations."""
    record = {"name": name, "operation": operation, "queries": 0, "databases": {}}

    def count(execute, sql, params, many, context):
        alias = context["connection"].alias
        record["queries"] += 1
        record["databases"][alias] = record["databases"].get(alias, 0) + 1
        return execute(sql, params, many, context)

    with ExitStack() as stack:
        for connection in connections.all():
            stack.enter_context(connection.execute_wrapper(count))
        yield record
    # Logging is outside this scope. JSON escapes control characters in names,
    # so a caller cannot inject another log line. The library installs no handler.
    if mode in ("log", "both"):
        _LOGGER.info("%s", json.dumps(record, ensure_ascii=True, sort_keys=True))


def render_comment(record, build_record):
    """Historical build cost is labelled separately and never added to render cost."""
    summary = {**record, "original_build_queries": build_record["queries"] if build_record is not None else None}
    encoded = json.dumps(summary, ensure_ascii=True, sort_keys=True)
    # JSON handles control characters; escape HTML comment delimiters too.
    encoded = encoded.replace("-", "\\u002d").replace("<", "\\u003c").replace(">", "\\u003e")
    return f"<!-- navigation {encoded} -->"
