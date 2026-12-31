import logging
import threading

from django.core.exceptions import ImproperlyConfigured

from ..exceptions import is_strict

logger = logging.getLogger(__name__)

_MODES = ("hide", "disable")
_REASONS = ("permission", "state")

# messages of unreadable values already warned about: once per process, renders are hot paths (as label_mode does)
_warned: set[str] = set()
_warned_lock = threading.Lock()


def _inaccessible_actions_problem(value) -> str | None:
    """What is wrong with a declared cv_inaccessible_actions value; None when it is readable (#494).

    Readable is "hide", "disable" or a dict with exactly the keys "permission" and "state", each mapped to
    "hide" or "disable". A dict is tested with isinstance(value, dict), as is_label_mode_map() does; another
    Mapping is not readable. None is reported like any other value: a caller for which None means "nothing
    declared" tests for it first.
    """
    if isinstance(value, str) and value in _MODES:
        return None
    if not isinstance(value, dict):
        expected = "not 'hide', 'disable' or a dict with the keys 'permission' and 'state'"
        # the repr of a str lookalike reads like a valid mode, so the type tells the reader why
        return expected if isinstance(value, str) else f"{expected} ({type(value).__name__})"
    for key in _REASONS:
        if key not in value:
            return f"missing key {key!r}"
    for key in value:
        if not isinstance(key, str):
            # such a key can equal a reason and have its hash; its repr reads like the repr of a str
            return f"unexpected key {key!r} ({type(key).__name__})"
        if key not in _REASONS:
            return f"unexpected key {key!r}"
    for key in _REASONS:
        mode = value[key]
        if not (isinstance(mode, str) and mode in _MODES):
            kind = "" if isinstance(mode, str) else f" ({type(mode).__name__})"
            return f"value for {key!r} must be 'hide' or 'disable', got {mode!r}{kind}"
    return None


def _inaccessible_action_mode(declared, reason: str) -> str:
    """The mode, "hide" or "disable", a declared value gives for a refusal reason, "permission" or "state" (#494).

    None, nothing declared, hides. A string is the mode for both reasons; a dict names the mode per reason.
    Any other value raises ImproperlyConfigured in strict mode and names it. With strict mode off it hides and
    is logged once per value, like a malformed label mode (label_mode._invalid_label_mode). Never copies or
    mutates the declared value.
    """
    if declared is None:
        return "hide"
    problem = _inaccessible_actions_problem(declared)
    if problem is not None:
        message = f"cv_inaccessible_actions: {problem}; got {declared!r}"
        if is_strict():
            raise ImproperlyConfigured(message)
        with _warned_lock:
            first = message not in _warned
            if first:
                _warned.add(message)
        if first:
            logger.warning("%s; the control is hidden", message)
        return "hide"
    return declared if isinstance(declared, str) else declared[reason]


def cv_resolve_action(ctx: dict | None) -> dict | None:
    """Resolve an action's button data to show / disable / hide (#149).

    An action is usable when the user may access its target (cv_access is True) and the action is
    enabled (cv_action_enabled is not False). An unusable action is refused for the reason "permission"
    (cv_access is not True) or else "state". The mode is looked up by that reason in the value the target
    view declared (cv_inaccessible_actions, see CrudView.cv_get_inaccessible_actions): "hide", "disable" or
    a dict with a mode for each reason (#494). The action is hidden unless that mode is "disable"; a missing
    or None value hides.

    Returns None to hide, a copy flagged cv_disabled=True (cv_url=None, cv_disabled_reason
    "permission" | "state") to render disabled, or a copy flagged cv_disabled=False to render
    normally. Never mutates ctx; resolving resolved data again gives the same result.

    In strict mode (CRUD_VIEWS_STRICT) raises ImproperlyConfigured when the action is refused and the declared
    value is present but is neither "hide", "disable" nor such a dict. With strict mode off such a value hides
    the action and is logged. A usable action is returned before the value is looked at.
    """
    if not ctx:
        return None
    usable = ctx.get("cv_access") is True and ctx.get("cv_action_enabled") is not False
    if usable:
        return {**ctx, "cv_disabled": False}
    reason = "permission" if ctx.get("cv_access") is not True else "state"
    if _inaccessible_action_mode(ctx.get("cv_inaccessible_actions"), reason) != "disable":
        return None
    return {**ctx, "cv_disabled": True, "cv_url": None, "cv_disabled_reason": reason}
