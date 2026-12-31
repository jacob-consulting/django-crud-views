from __future__ import annotations

from collections.abc import Iterable
from contextlib import nullcontext
from functools import cached_property
from inspect import getattr_static
from typing import TYPE_CHECKING, Any
from urllib.parse import urlencode

if TYPE_CHECKING:
    from django.contrib.auth.models import AbstractUser, AnonymousUser

    from crud_views.lib.viewset import ViewSet

    User = AbstractUser | AnonymousUser

from typing import Self

from django.contrib.auth.mixins import PermissionRequiredMixin
from django.core.exceptions import ImproperlyConfigured, PermissionDenied
from django.db import router, transaction
from django.db.models import Model
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404
from django.template import Context as TemplateContext
from django.template import Template
from django.template.loader import render_to_string
from django.urls import NoReverseMatch, reverse
from django.utils.cache import patch_vary_headers
from django.utils.functional import SimpleLazyObject
from django.utils.safestring import mark_safe
from django.utils.translation import gettext_lazy as _
from django.views.generic.edit import FormMixin

from crud_views.lib import check
from crud_views.lib.access_trace import _object_identity, get_recorder
from crud_views.lib.check import (
    Check,
    CheckAttribute,
    CheckAttributeReg,
    CheckExpression,
    CheckTemplate,
    CheckTemplateOrCode,
    CheckUnknownAttributes,
)
from crud_views.lib.exceptions import CrudViewError, ParentViewSetError, ViewSetKeyFoundError, cv_raise
from crud_views.lib.link_access import _LINK_ALLOWED, _known_link_ancestors, _link_access, _link_ctx

from ..settings import crud_views_settings
from .action_menu import (
    ActionGroup,
    cv_context_button_foldable,
    cv_form_label_mode_checks,
    cv_inline_checks,
    cv_label_mode_checks,
    cv_split_actions,
)
from .buttons import ContextButton, context_button_checks, cv_form_icon_mode_checks, cv_icon_mode_checks
from .cancel import (
    capture_cancel_state,
    clean_navigation_query,
    effective_cancel_keys,
    is_cancel_list_destination,
    navigation_params,
    read_cancel_state,
)
from .context import ViewContext
from .label_mode import default_label_mode, form_label_mode, label_mode_check
from .meta import CrudViewMetaClass
from .variant import variant_check
from .visibility import _REASONS, _inaccessible_action_mode, _inaccessible_actions_problem, cv_resolve_action


def cv_is_modal_request(request) -> bool:
    """True when the client asked for the modal partial (X-CV-Modal header)."""
    return request.headers.get("X-CV-Modal") == "true"


def _cancel_target_available(target, user, obj, rendering_view):
    """Check the destination using Cancel's parent hook and already-known higher ancestors."""
    known = ()
    if target.cv_viewset.has_parent:
        known = _known_link_ancestors(
            target, rendering_view, immediate_parent=rendering_view._cv_cancel_parent_object()
        )
    return (
        _link_access(
            target,
            user,
            obj if target.cv_object else None,
            known,
            rendering_view=rendering_view if rendering_view.cv_viewset is target.cv_viewset else None,
        )
        == _LINK_ALLOWED
    )


class CrudView(metaclass=CrudViewMetaClass):
    """
    A view that is part of a ViewSet
    """

    @classmethod
    def _cv_requirement_is_custom(cls, *, after=None) -> bool:
        """An undescribed, more-specific has_permission owner needs an explicit description.

        This deliberately does not inspect dispatch, object loading or queryset overrides.
        Projects changing those gates must describe them explicitly.
        """
        owners = cls.__mro__
        if after is not None:
            # Known delegating gates inspect the same suffix as their super() call.
            owners = owners[owners.index(after) + 1 :]
        description = next(i for i, owner in enumerate(owners) if "cv_get_requirement" in vars(owner))
        gate = next((i for i, owner in enumerate(owners) if "has_permission" in vars(owner)), len(owners))
        return gate < description

    @classmethod
    def cv_get_requirement(cls) -> dict:
        """Describe the owning gate without evaluating actor, object or ancestor access."""
        return {
            "kind": "custom" if cls._cv_requirement_is_custom() else "none",
            "value": None,
            "ancestor_applies": True,
        }

    cv_viewset: ViewSet | None = None
    cv_key: str | None = None  # the key to register the view (i.e. detail, list, create, update, delete)
    cv_path: str | None = None  # i.e. detail, update or "" for list views
    cv_object: bool = True  # view has object context (only list views do not have object context)
    cv_backend_only: bool = (
        False  # views is only available in the backend, so i.e. title and paragraph templates are not required
    )
    cv_list_actions: list[str] | None = None  # actions for the list view
    cv_list_action_method: str = "get"  # method to call for list actions
    cv_context_actions: list[str] | None = None  # context actions for the view (top right)
    cv_context_buttons: list[ContextButton] | None = None  # view-level context button definitions (issue #27)
    cv_home_key: str | None = "list"  # home url, defaults to list
    cv_success_key: str | None = "list"  # success url, defaults to list
    cv_success_keys: list[str] | None = None  # origin keys the success redirect may return to; None = static
    cv_cancel_key: str | None = "list"  # cancel url, defaults to list
    cv_cancel_keys: list[str] | str | None = None  # "auto" on forms; None/[] = static
    cv_atomic: bool = True  # run the POST write phase in transaction.atomic(); see request_lifecycle.md

    cv_extends_template: str | None = None  # template to extend
    # "hide" | "disable" | {"permission": mode, "state": mode}, a mode per refusal reason (#494).
    # None: ViewSet, then setting. The first layer that declares a value supplies the whole value.
    cv_inaccessible_actions: str | dict[str, str] | None = None
    cv_list_actions_inline: list[str] | None = None  # list row keys kept as buttons; None: ViewSet, then setting
    cv_context_actions_inline: list[str] | None = None  # toolbar keys kept as buttons; None: ViewSet, then setting
    # label mode per row action key (#216): "label" / "icon" / "both". None inherits the whole map: the ViewSet's,
    # then the setting's; a map is never merged across layers. Keys the selected map does not name take the list
    # floor of the defaults map (CRUD_VIEWS_LABEL_MODE_DEFAULTS, package default icon)
    cv_list_actions_label_mode: dict[str, str] | None = None
    # (#216) set on the page showing the toolbar: "on my toolbar, key X looks like this"; unnamed keys fall to the
    # target view's cv_context_action_label_mode, then to the context floor of the defaults map
    # (CRUD_VIEWS_LABEL_MODE_DEFAULTS, package default icon)
    cv_context_actions_label_mode: dict[str, str] | None = None
    # label mode as a target view (#269), set on the view the button opens: "wherever a toolbar points at me, I look
    # like this"; "label" / "icon" / "both"; None: the context floor of the defaults map, not a fixed value. Context
    # toolbar only, after the maps and the button's label_mode and before that floor (not to be confused with the
    # per-key dict cv_context_actions_label_mode above)
    cv_context_action_label_mode: str | None = None
    # label mode per crispy form-button kind of the forms this view owns (Phase 6): submit / cancel / delete /
    # filter-submit / filter-reset -> "label" / "icon" / "both". None inherits the whole map: the ViewSet's, then
    # the setting's (CRUD_VIEWS_FORM_ACTIONS_LABEL_MODE); never merged. Unnamed kinds take the form floor of the
    # defaults map (CRUD_VIEWS_LABEL_MODE_DEFAULTS, package default label)
    cv_form_actions_label_mode: dict[str, str] | None = None

    # modal rendering (Bootstrap 5 theme)
    cv_modal: bool = False  # opt-in: action buttons open this view in a modal
    cv_modal_size: str = ""  # "" | "sm" | "lg" | "xl" (semantic; the modal adapter maps them)
    cv_modal_supported: bool = False  # phase gate: which view types may set cv_modal
    cv_content_template: str | None = None  # the view's body partial, shared by full page and modal

    # texts and labels
    cv_header_template: str | None = None  # template snippet to render header label
    cv_header_template_code: str | None = None  # template code to render header label
    cv_paragraph_template: str | None = None  # template snippet to render paragraph
    cv_paragraph_template_code: str | None = None  # template code to render paragraph
    cv_action_label_template: str | None = None  # template snippet to render action label
    cv_action_label_template_code: str | None = None  # template code to render action label
    cv_action_short_label_template: str | None = None  # template snippet to render short action label without icons
    cv_action_short_label_template_code: str | None = None  # template code to render short  action label  without icons
    cv_filter_header_template: str | None = None  # template snippet to render filter header
    cv_filter_header_template_code: str | None = None  # template code to render filter header
    cv_message_template: str | None = None  # success message template snippet
    cv_message_template_code: str | None = None  # success message template code
    cv_message_template_error: str | None = None  # error message template snippet
    cv_message_template_error_code: str | None = None  # error message template code

    # icons
    cv_icon_action: str | None = None  # icon: semantic name, prefix:name or raw CSS classes
    cv_icon_header: str | None = None  # None inherits the ViewSet icon; "" suppresses; str overrides

    # semantic variant of the action button that targets this view: primary, secondary, tertiary or danger
    cv_action_variant: str = "secondary"

    # W280: custom cv_* data attributes to exempt from the unknown-attribute check
    cv_check_ignore_attributes: frozenset[str] = frozenset()

    @classmethod
    def checks(cls) -> Iterable[Check]:
        """
        Iterator of checks for the view
        """
        yield CheckAttributeReg(
            context=cls,
            id="E200",
            attribute="cv_key",
            reg=check.REGS["name"]["reg"],
            explanation=check.REGS["name"]["msg"],
        )
        yield CheckAttributeReg(
            context=cls,
            id="E201",
            attribute="cv_path",
            reg=check.REGS["path"]["reg"],
            explanation=check.REGS["path"]["msg"],
        )
        yield CheckTemplate(context=cls, id="E111", attribute="cv_extends_template")

        # action labels are required for every view: backend-only views still render them as buttons (#179);
        # header and paragraph templates are required for frontend views only
        attributes = ["cv_action_label_template", "cv_action_short_label_template"]
        if not cls.cv_backend_only:
            attributes = ["cv_header_template", "cv_paragraph_template", *attributes]
        for attribute in attributes:
            yield CheckTemplateOrCode(context=cls, attribute=attribute)

        yield CheckExpression(
            context=cls,
            id="E250",
            expression=cls.cv_modal_size in ("", "sm", "lg", "xl"),
            msg=(
                "cv_modal_size must be one of '', 'sm', 'lg', 'xl' "
                "(Bootstrap class names such as 'modal-lg' are no longer accepted, use 'lg'), "
                f"got {cls.cv_modal_size!r}"
            ),
        )
        yield CheckExpression(
            context=cls,
            id="E251",
            expression=not cls.cv_modal or cls.cv_modal_supported,
            msg="cv_modal is not supported for this view type (phase 1: delete, detail and custom form views)",
        )
        cancel_keys_valid = cls.cv_cancel_keys == "auto" or cls.cv_origin_keys_registered(cls.cv_cancel_keys)
        yield CheckExpression(
            context=cls,
            id="E252",
            expression=cancel_keys_valid,
            msg=f"cv_cancel_keys entries must be registered view keys, got {cls.cv_cancel_keys!r}",
        )
        yield CheckExpression(
            context=cls,
            id="E253",
            expression=cls.cv_origin_keys_registered(cls.cv_success_keys),
            msg=f"cv_success_keys entries must be registered view keys, got {cls.cv_success_keys!r}",
        )
        if issubclass(cls, FormMixin) and cls.cv_viewset is not None:
            yield CheckExpression(
                context=cls,
                id="E256",
                expression=cls._cv_cancel_key_usable(cls.cv_cancel_key or cls.cv_key)
                or (cancel_keys_valid and any(cls._cv_cancel_key_usable(key) for key in effective_cancel_keys(cls))),
                msg=cls._cv_cancel_configuration_message(),
            )
        declared = cls.cv_inaccessible_actions
        problem = None if declared is None else _inaccessible_actions_problem(declared)
        yield CheckExpression(
            context=cls,
            id="E207",
            expression=problem is None,
            msg=f"cv_inaccessible_actions: {problem}; got {declared!r}",
        )
        yield variant_check(cls, "cv_action_variant", cls.cv_action_variant)
        if cls.cv_context_action_label_mode is not None:
            hint = ""
            if isinstance(cls.cv_context_action_label_mode, dict):
                hint = " (cv_context_actions_label_mode is the per-key dict of the page showing the toolbar)"
            yield label_mode_check(cls, "cv_context_action_label_mode", cls.cv_context_action_label_mode, hint)
        yield from cv_inline_checks(cls, "cv_list_actions_inline", cls.cv_list_actions)
        yield from cv_inline_checks(cls, "cv_context_actions_inline", cls.cv_context_actions)
        yield from cv_label_mode_checks(cls, "cv_list_actions_label_mode", cls.cv_list_actions)
        yield from cv_label_mode_checks(cls, "cv_context_actions_label_mode", cls.cv_context_actions)
        # form kinds are finite (FORM_KINDS): a form-only E211 / E210 / W291 policy, never the open action keys
        yield from cv_form_label_mode_checks(cls)
        if cls.cv_viewset is not None:
            yield from context_button_checks(cls, cls.cv_viewset, cls.cv_context_buttons)
            yield from cv_icon_mode_checks(cls)
            yield from cv_form_icon_mode_checks(cls)
        yield CheckUnknownAttributes(context=cls)

    def get_success_url(self) -> str:
        obj = getattr(self, "object", None)
        url = self.cv_get_url(key=self.cv_get_success_key(obj), obj=obj)
        return url

    def get_queryset(self):
        return self.cv_viewset.get_queryset(view=self)

    def get_object(self, queryset=None):
        """Django's object lookup; for a nested ORM request the queryset must read the default database and the
        reached object must belong to the resolved immediate parent (404 otherwise), even when ``get_queryset``
        omits the parent filter or selects a database itself (phase 06.18)."""
        from crud_views.lib.ancestor_db import _check_nested_queryset
        from crud_views.lib.ancestors import _validate_child_parent

        recorder = get_recorder()
        try:
            if queryset is None:
                queryset = self.get_queryset()
            obj = super().get_object(_check_nested_queryset(self, queryset))
            obj = _validate_child_parent(self, obj)
        except Http404:
            if recorder is not None:
                recorder.record(self, "object_lookup", result="not_found", source="CrudView.get_object")
            raise
        if recorder is not None:
            recorder.record(
                self, "object_lookup", object=_object_identity(obj), result="passed", source="CrudView.get_object"
            )
        return obj

    def get_context_data(self, **kwargs):
        from crud_views.lib.ancestor_db import _check_nested_queryset
        from crud_views.lib.ancestors import _scope_child_queryset

        # where list views consume their collection: a nested one stays scoped to the resolved parent. django-filter
        # passes it as the ``object_list`` keyword and tables read ``self.object_list``, so both are scoped (the
        # same scoped queryset when the keyword is ``self.object_list``).
        original = getattr(self, "object_list", None)
        if original is not None:
            self.object_list = _scope_child_queryset(self, original)
        supplied = kwargs.get("object_list")
        if supplied is not None:
            kwargs["object_list"] = self.object_list if supplied is original else _scope_child_queryset(self, supplied)
        # the collection Django's list context will paginate must read the default database (nested only)
        _check_nested_queryset(self, kwargs.get("object_list", getattr(self, "object_list", None)))
        context = super().get_context_data(**kwargs)
        context["cv_extends"] = self.cv_get_extends_template()
        return context

    def get_template_names(self):
        if self.cv_modal and cv_is_modal_request(self.request):
            return ["crud_views/modal/content.html"]
        return super().get_template_names()

    def dispatch(self, request, *args, **kwargs):
        self._cv_consume_cancel_restore(request)
        response = self._cv_ancestor_guard()
        if response is None:
            response = self.cv_check_request()
        if response is None:
            self._cv_check_dispatch_state(request)
            response = super().dispatch(request, *args, **kwargs)
        if self.cv_modal:
            patch_vary_headers(response, ["X-CV-Modal"])
        return response

    def cv_check_request(self) -> HttpResponse | None:
        """Check project permission once after ancestor admission and before the handler.

        Return None to continue (the default), return an HTTP response to stop, or raise
        an exception such as PermissionDenied or Http404. Boolean returns are invalid.
        A cooperative override should return super().cv_check_request() on success.

        Use self.request, cv_get_parent_object() on nested views, or cv_get_action_object().
        The handler may not have set self.object yet. The framework checks action state
        independently of this hook.
        """
        return None

    def _cv_dispatch_checks_state(self) -> bool:
        """Does shared dispatch own state for this view family?"""
        return True

    def _cv_check_dispatch_state(self, request):
        if not self._cv_dispatch_checks_state():
            return
        # Compare the live descriptors so inherited overrides count and the default costs no lookup.
        if getattr_static(type(self), "cv_action_enabled") is getattr_static(CrudView, "cv_action_enabled"):
            return
        method = request.method.upper()
        if method == "OPTIONS" or method not in self._allowed_methods():
            return

        obj = self.cv_get_action_object()
        enabled = self.cv_action_enabled(request.user, obj)
        if (recorder := get_recorder()) is not None:
            recorder.record(
                self,
                "action_state",
                object=_object_identity(obj),
                result="passed" if enabled else "denied",
                source="CrudView._cv_check_dispatch_state",
            )
        if not enabled:
            raise PermissionDenied

    def _cv_ancestor_guard(self):
        """Authorize this nested request's ancestors once (crud_views.lib.ancestors); None to continue,
        else the response to return. Top-level requests do no ancestor work."""
        if getattr(self, "_cv_ancestor_state", None) is not None:
            return None
        from crud_views.lib.ancestors import _authorize_ancestors

        return _authorize_ancestors(self)

    def _cv_ancestor_actor_response(self, *, protected: bool):
        """Private actor-admission adapter of the ancestor guard, called before any ancestor lookup.

        ``protected``: at least one ancestor gate is selected — anonymous actors get the login redirect,
        authenticated inactive actors 403. All-none ancestry: a plain endpoint has no actor rule of its own and
        admits everybody. Returns None to continue, a response, or raises."""
        if protected:
            from crud_views.lib.ancestors import _protected_actor_response

            return _protected_actor_response(self)
        if (recorder := get_recorder()) is not None:
            recorder.record(
                self, "actor_admission", result="passed", how="no_rule", source="CrudView._cv_ancestor_actor_response"
            )
        return None

    def _cv_consume_cancel_restore(self, request):
        if request.method != "GET" or not is_cancel_list_destination(type(self)):
            return
        if hasattr(request, "_cv_cancel_restored"):
            return
        request._cv_cancel_restored = request.GET.getlist(navigation_params()[2]) == ["1"]
        request.GET = clean_navigation_query(request.GET)
        request.META["QUERY_STRING"] = request.GET.urlencode()

    def cv_get_db_alias(self) -> str:
        """Database alias of the POST write phase; follows DATABASE_ROUTERS for the ViewSet's model.

        A nested ORM request with a resolved ``self.object`` passes it as the router's instance hint, so the
        alias is the one the object's own ``save()`` routes to (and the nested default-database boundary checks
        that one, phase 06.18). Top-level selection is unchanged: model only, no hint."""
        viewset = self.cv_viewset
        obj = getattr(self, "object", None)
        if viewset.parent is not None and not viewset.is_resource and isinstance(obj, Model):
            return router.db_for_write(type(obj), instance=obj)
        return router.db_for_write(viewset.model)

    def cv_get_atomic(self):
        """
        Context manager around the POST write phase: transaction.atomic() on cv_get_db_alias(),
        or a no-op when cv_atomic is False. Override for durable=True or a custom boundary.
        To change the database, override cv_get_db_alias() instead — cv_on_commit is registered on that
        alias, so a cv_get_atomic() override must use the same alias.
        """
        if not self.cv_atomic:
            return nullcontext()
        return transaction.atomic(using=self.cv_get_db_alias())

    def cv_on_commit(self, context: dict) -> None:
        """
        Hook: runs after the write phase is committed, never after a rollback.
        Put side effects here: mail, Celery tasks, webhooks, cache invalidation.
        """
        pass

    def _cv_write_alias(self) -> str:
        """The alias this view's write phase uses (transaction and commit callback); views with their own pinned
        selector (delete, workflow) return that one."""
        return self.cv_get_db_alias()

    def _cv_attachment_routes(self) -> tuple:
        """``(model, hint)`` routes of the parent attachment a write performs (``CreateViewParentMixin``)."""
        return ()

    def _cv_check_nested_write(self, context: dict | None = None) -> None:
        """Default-database boundary of a nested ORM write (phase 06.18, ``ancestor_db._check_nested_write``):
        the write alias, the written instance (the form's model instance, else ``self.object``) and parent
        attachments must be ``default``. Call it after the object is resolved and before any hook or write.
        Top-level views return immediately."""
        from crud_views.lib.ancestor_db import _check_nested_write, _is_nested_orm

        if not _is_nested_orm(self):
            return
        instance = getattr((context or {}).get("form"), "instance", None)
        if not isinstance(instance, Model):
            instance = getattr(self, "object", None)
        _check_nested_write(
            self,
            instance=instance if isinstance(instance, Model) else None,
            related=self._cv_attachment_routes(),
        )

    def cv_get_extends_template(self) -> str:
        if self.cv_extends_template:
            return self.cv_extends_template
        if self.cv_viewset.extends:
            return self.cv_viewset.extends
        return crud_views_settings.extends

    @classmethod
    def cv_get_inaccessible_actions(cls) -> str | dict[str, str]:
        """What happens to this action's button for users who may not use it: view, then ViewSet, then setting.

        The value is "hide", "disable" or a dict with a mode for each refusal reason, "permission" and "state"
        (#494). The first layer that declares a value (is not None) supplies the whole value; a dict is never
        completed from another layer. The returned object is the declared one, not a copy: treat it as
        read-only. cv_get_inaccessible_action_mode() gives the mode for one reason.
        """
        if cls.cv_inaccessible_actions is not None:
            return cls.cv_inaccessible_actions
        if cls.cv_viewset is not None and cls.cv_viewset.inaccessible_actions is not None:
            return cls.cv_viewset.inaccessible_actions
        return crud_views_settings.inaccessible_actions

    @classmethod
    def cv_get_inaccessible_action_mode(cls, reason: str) -> str:
        """The mode, "hide" or "disable", of this action's button for a refusal reason, "permission" or "state" (#494).

        Looks the reason up in cls.cv_get_inaccessible_actions(), so an override of that method decides.
        This method is a query for project code. The package's renderers do not call it: they read
        cv_get_inaccessible_actions() themselves, so override that method and not this one.
        Raises ValueError for any other reason, before the declared value is looked at. In strict mode
        (CRUD_VIEWS_STRICT) raises ImproperlyConfigured when the declared value is neither "hide", "disable" nor
        a dict with exactly the keys "permission" and "state", each mapped to "hide" or "disable". With strict
        mode off such a value is logged and the result is "hide".
        """
        if not (isinstance(reason, str) and reason in _REASONS):
            raise ValueError(f"reason must be 'permission' or 'state', got {reason!r}")
        return _inaccessible_action_mode(cls.cv_get_inaccessible_actions(), reason, f"view {cls.__qualname__}")

    @classmethod
    def cv_first_inline_keys(cls, view_value, viewset_field: str):
        """First inline-keys value that is not None: view, then ViewSet, then setting (#174).

        Also resolves the label-mode maps, which share the three layers and their names (#216).
        """
        if view_value is not None:
            return view_value
        if cls.cv_viewset is not None and getattr(cls.cv_viewset, viewset_field) is not None:
            return getattr(cls.cv_viewset, viewset_field)
        return getattr(crud_views_settings, viewset_field)

    @classmethod
    def cv_get_list_actions_inline(cls):
        """List row keys kept as buttons, the rest go into the menu; None: no menu (#174)."""
        return cls.cv_first_inline_keys(cls.cv_list_actions_inline, "list_actions_inline")

    @classmethod
    def cv_get_context_actions_inline(cls):
        """Context toolbar keys kept as buttons, the rest go into the menu; None: no menu (#174)."""
        return cls.cv_first_inline_keys(cls.cv_context_actions_inline, "context_actions_inline")

    @classmethod
    def cv_get_list_actions_label_mode(cls) -> dict[str, str]:
        """Row action key -> label mode (#216); keys not named take default_label_mode("list"), the list floor."""
        return cls.cv_first_inline_keys(cls.cv_list_actions_label_mode, "list_actions_label_mode")

    @classmethod
    def cv_get_context_actions_label_mode(cls) -> dict[str, str]:
        """Context toolbar action key -> label mode (#216).

        Keys not named fall to the target view's default (#269), then to default_label_mode("context"), the context
        floor of CRUD_VIEWS_LABEL_MODE_DEFAULTS.
        """
        return cls.cv_first_inline_keys(cls.cv_context_actions_label_mode, "context_actions_label_mode")

    @classmethod
    def cv_get_form_actions_label_mode(cls) -> dict[str, str]:
        """Crispy form-button kind -> label mode (Phase 6), selected whole: view, then ViewSet, then setting.

        Kinds not named take default_label_mode("form"), the form floor.
        """
        return cls.cv_first_inline_keys(cls.cv_form_actions_label_mode, "form_actions_label_mode")

    @classmethod
    def cv_get_action_label_mode(
        cls, location: str, key: str, button: ContextButton | None = None, target_default: str | None = None
    ) -> str:
        """The label mode of one configured context or list action key (#216).

        A context key takes the view's own map if it names the key, then the label_mode of its context button, then
        the resolved map (#264), then target_default, the target view's cv_context_action_label_mode (#269), and
        finally default_label_mode("context"), the context floor of CRUD_VIEWS_LABEL_MODE_DEFAULTS; the floor is read
        only when nothing before it names the key. A list key takes the resolved map if it names the key, else
        default_label_mode("list"), the list floor. Row actions never read the button or the target. button is the
        key's context button as the rendering view sees it; None looks it up on the class. A form key is a form kind
        of a crispy button this view owns: the resolved form map if it names the kind, else default_label_mode("form");
        no button or target applies. Cards resolve their mode per CardAction in cv_get_card_action_data() and never
        come through here.
        """
        if location == "context":
            return cls._cv_context_action_label_mode(key, button, target_default)
        if location == "list":
            mapping = cls.cv_get_list_actions_label_mode()
            # membership, not a dict.get default: the floor is read (and may raise or warn) only for unnamed keys
            if key in mapping:
                return mapping[key]
            return default_label_mode("list")
        if location == "form":
            return form_label_mode(cls.cv_get_form_actions_label_mode(), key)
        raise ValueError(f"location must be 'context', 'list' or 'form', got {location!r}")

    @classmethod
    def _cv_context_action_label_mode(cls, key, button, target_default):
        """Context-only precedence; lookup and floor evaluation stay lazy."""
        if cls.cv_context_actions_label_mode is not None and key in cls.cv_context_actions_label_mode:
            return cls.cv_context_actions_label_mode[key]
        if button is None:
            button = cls._cv_find_context_button(cls.cv_context_buttons, cls.cv_viewset, key)
        if button is not None and button.label_mode is not None:
            return button.label_mode
        mapping = cls.cv_get_context_actions_label_mode()
        if key in mapping:
            return mapping[key]
        return target_default or default_label_mode("context")

    @classmethod
    def cv_has_access(cls, user: User, obj: Model | None = None) -> bool:
        """Permission for this view's own object, or None for a view without one (list, create).

        Package callers never pass a parent or a page object of another kind as obj.
        """
        return True

    @classmethod
    def cv_has_access_for_parent(cls, user: User, parent_obj: Model) -> bool:
        """Decide this nested collection's link permission for the supplied immediate parent.

        With an unprotected parent (provider="none"), core views can receive an anonymous or inactive user.
        Override to replace the default own permission, or call super() to require it too.
        The destination must enforce its policy independently on requests.
        """
        return cls.cv_has_access(user, None)

    @classmethod
    def _cv_link_permission(cls, user, obj, parent_obj, *, rendering_view=None) -> bool:
        """Private seam, not an extension point: parent gate followed by own permission.

        obj is only this view's own object or None; the immediate parent arrives separately.
        rendering_view keeps the implementations' signature uniform and is unused here.
        """
        if cls.cv_viewset.has_parent:
            from crud_views.lib.ancestors import _effective_provider, _immediate_parent_access

            if not _immediate_parent_access(cls, user, parent_obj):
                return False
            if not (
                (user.is_authenticated and user.is_active)
                or _effective_provider(cls.cv_viewset.parent.viewset) == "none"
            ):
                return False
            if not cls.cv_object:
                return cls.cv_has_access_for_parent(user, parent_obj)
        return cls.cv_has_access(user, obj)

    @classmethod
    def cv_action_enabled(cls, user: User, obj: Model | None = None) -> bool:
        """Whether the action is applicable to its current object, independently of permission.

        A full link check evaluates state only after the destination's effective permission check
        passes. For example, a locked parent can disable child creation. The default allows every
        state. Plain views check overridden state after cv_check_request() on supported
        action methods. Permission-required views and Guardian views may check state
        earlier or on each object lookup. Projects still supply plain endpoint permission.

        The request's cv_get_action_object defines obj: the view's own object, the immediate parent for a
        nested view without an own object (list or create), otherwise None. Package links pass that same
        object. A nested target with no known immediate parent is denied without calling state.

        Migrated link consumers call this only after permission passes. This includes context,
        parent, sibling and child buttons, actions by view key in context and table rows, and card actions.
        Direct calls to this public hook do not check permission, so overrides must not assume that every
        caller has authorized the action.
        """
        return True

    def cv_get_action_object(self) -> Model | None:
        """Fetch the scoped object, reuse the immediate parent for a nested collection,
        or return None for a top-level collection. Each object lookup is independent.
        """
        if self.cv_object:
            return self.get_object()
        if self.cv_viewset is not None and self.cv_viewset.has_parent:
            return self.cv_get_parent_object()
        return None

    @classmethod
    def render_snippet(cls, data: dict, template: str | None = None, template_code: str | None = None) -> str:
        """
        Either render the template_code or the template
        """
        if template_code:
            template = Template(template_code)
            context = TemplateContext(data)
            result = template.render(context)
        elif template:
            result = render_to_string(template, data)
        else:
            raise CrudViewError(f"no template or template_code provided for {cls}")

        # strip leading and trailing whitespaces and mark it as safe
        return mark_safe(result.strip())

    def cv_get_message(self, *, error: bool = False) -> str | None:
        """
        Render the success (default) or error message snippet.
        Returns None when the relevant template pair is not configured.
        """
        if error:
            template = self.cv_message_template_error
            template_code = self.cv_message_template_error_code
        else:
            template = self.cv_message_template
            template_code = self.cv_message_template_code
        if not template and not template_code:
            return None
        return self.render_snippet(self.cv_get_meta(), template, template_code)

    def cv_get_header_icon(self) -> str | None:
        view_icon = self.cv_icon_header
        return self.cv_viewset.icon_header if view_icon is None else view_icon

    @property
    def cv_header(self) -> str:
        return self.render_snippet(
            self.cv_get_meta(),
            self.cv_header_template,
            self.cv_header_template_code,
        )

    @property
    def cv_paragraph(self) -> str:
        return self.render_snippet(
            self.cv_get_meta(),
            self.cv_paragraph_template,
            self.cv_paragraph_template_code,
        )

    @classmethod
    def cv_get_action_label(cls, context: ViewContext) -> str:
        return cls.render_snippet(
            cls.cv_viewset.get_meta(context),
            cls.cv_action_label_template,
            cls.cv_action_label_template_code,
        )

    @classmethod
    def cv_get_action_short_label(cls, context: ViewContext) -> str:
        return cls.render_snippet(
            cls.cv_viewset.get_meta(context),
            cls.cv_action_short_label_template,
            cls.cv_action_short_label_template_code,
        )

    @classmethod
    def cv_get_dict(cls, context: ViewContext, **extra) -> dict[str, Any]:
        """
        Note: This is a classmethod, so the view instance and it's object context is not available here.
              The data this method returns is used to link sibling views.
        """
        data = {
            "cv_key": cls.cv_key,
            "cv_path": cls.cv_path,
            "cv_action_label": cls.cv_get_action_label(context=context),
            "cv_action_short_label": cls.cv_get_action_short_label(context=context),
            "cv_list_actions": cls.cv_list_actions,
            "cv_list_action_method": cls.cv_list_action_method,
            "cv_context_actions": cls.cv_context_actions,
            "cv_home_key": cls.cv_home_key,
            "cv_success_key": cls.cv_success_key,
            "cv_success_keys": cls.cv_success_keys,
            "cv_cancel_key": cls.cv_cancel_key,
            "cv_cancel_keys": cls.cv_cancel_keys,
            "cv_icon_action": cls.cv_icon_action,
            "cv_icon_header": cls.cv_icon_header,
            "cv_variant": cls.cv_action_variant,
            "cv_context_label_mode": cls.cv_context_action_label_mode,  # read by cv_get_context() (#269)
            "cv_modal": cls.cv_modal,
            "cv_modal_size": cls.cv_modal_size,
            "cv_inaccessible_actions": cls.cv_get_inaccessible_actions(),
        }
        data["cv_is_active"] = cls.cv_viewset.get_router_name(cls.cv_key) == context.router_name
        data.update(extra)
        return data

    @classmethod
    def cv_path_contribute(cls) -> str:
        """
        Contribute path to the path of the view
        """
        return ""

    def cv_get_cls(self, key: str | None = None) -> type[Self]:
        """
        Get the class of the view or for a sibling of the view from ViewSet
        """
        key = key or self.cv_key
        cls = self.__class__ if key == self.cv_key else self.cv_viewset.get_view_class(key)
        return cls

    def cv_get_cls_assert_object(self, key: str | None = None, obj: Model | None = None) -> type[Self]:
        """
        See cv_get_cls, but assert object context
        """
        cls = self.cv_get_cls(key)
        cv_raise(cls.cv_object is False or (cls.cv_object is True and obj), f"view {cls} requires object")
        return cls

    @classmethod
    def cv_get_url_extra_kwargs(cls) -> dict:
        return {}

    @classmethod
    def cv_origin_keys_registered(cls, keys: list[str] | None) -> bool:
        """True when every origin key is a registered sibling key ("list" may fall back to "card")."""
        if keys is None:
            return True
        if not isinstance(keys, list) or any(not isinstance(key, str) for key in keys):
            return False
        if cls.cv_viewset is None:
            return True
        viewset = cls.cv_viewset
        return all(
            viewset.is_view_registered(key) or (key == "list" and viewset.is_view_registered("card")) for key in keys
        )

    def cv_get_router_and_args(
        self, key: str | None = None, obj=None, extra_kwargs: dict | None = None
    ) -> tuple[str, tuple, dict]:
        """
        Get the router name, args, kwargs url for a sibling defined by a key
        """
        cls = self.cv_get_cls_assert_object(key, obj)

        if extra_kwargs:
            assert isinstance(extra_kwargs, dict)
        kwargs = extra_kwargs if extra_kwargs else {}
        args = []

        # if the view requires an object, add pk using the pk_name defined at ViewSet
        if cls.cv_object:
            kwargs[self.cv_viewset.pk_name] = obj.pk
            args.append(obj.pk)

        # get kwargs to pass
        #   1. parent kwargs
        #   2. extra kwargs defined at ViewSet
        #   3. additional kwargs provided by CrudView
        parent_url_args = self.cv_viewset.get_parent_url_args()
        for name in parent_url_args:
            value = self.kwargs.get(name)
            if not value:
                raise ValueError(f"kwarg {name} not found at {self}")
            kwargs[name] = value
            args.append(value)
        kwargs.update(cls.cv_get_url_extra_kwargs())

        args.reverse()
        router_name = self.cv_viewset.get_router_name(key)
        return router_name, tuple(args), kwargs

    def cv_get_url(self, key: str | None = None, obj=None, extra_kwargs: dict | None = None) -> str:
        """
        Get the url for a sibling defined by key
        """
        router_name, _args, kwargs = self.cv_get_router_and_args(key=key, obj=obj, extra_kwargs=extra_kwargs)
        url_path = reverse(router_name, kwargs=kwargs)
        return url_path

    def cv_get_view_context(self, **kwargs) -> ViewContext:
        """
        Get the context for the view
        """
        if self.cv_object and "object" not in kwargs:
            kwargs["object"] = self.object

        if "view" not in kwargs:
            kwargs["view"] = self

        return ViewContext(**kwargs)

    def cv_get_context_button(self, key: str) -> ContextButton | None:
        return self._cv_find_context_button(self.cv_context_buttons, self.cv_viewset, key)

    @staticmethod
    def _cv_find_context_button(view_buttons, viewset, key: str) -> ContextButton | None:
        # view-level buttons take precedence over ViewSet-level buttons (issue #27)
        for cb in view_buttons or []:
            if cb.key == key:
                return cb
        for cb in viewset.context_buttons:
            if cb.key == key:
                return cb
        return None

    def cv_get_context_buttons(self, keys: list[str] | None = None, obj=None) -> list[dict]:
        """
        Resolved context-button data for a custom template loop: hidden buttons are left out, disabled
        ones are included with cv_disabled=True. For a refused button the declaration of its target view
        (cv_inaccessible_actions) and the refusal reason decide between the two.
        keys defaults to this view's cv_context_actions; obj defaults to the view's object.
        """
        keys = keys if keys is not None else (self.cv_context_actions or [])
        if obj is None:
            obj = getattr(self, "object", None)
        result: list[dict] = []
        for key in keys:
            ctx = cv_resolve_action(
                self.cv_get_context(key=key, obj=obj, user=self.request.user, request=self.request, location="context")
            )
            if ctx is not None:
                result.append(ctx)
        return result

    def cv_resolved_actions(
        self, keys: list[str] | None, obj=None, *, location: str | None = None
    ) -> list[tuple[str, dict]]:
        """(configured key, resolved data) for each usable or disabled action; hidden and unregistered keys are
        skipped, as the per-key tags do (#174). location stamps the label mode of the button, see cv_get_context()."""
        items: list[tuple[str, dict]] = []
        for key in keys or []:
            try:
                ctx = self.cv_get_context(
                    key=key, obj=obj, user=self.request.user, request=self.request, location=location
                )
            except ViewSetKeyFoundError:
                continue
            ctx = cv_resolve_action(ctx)
            if ctx is not None:
                items.append((key, ctx))
        return items

    def cv_get_list_action_group(self, obj) -> ActionGroup:
        """Row actions split into inline buttons and menu items; all inline when no inline keys are set (#174)."""
        items = self.cv_resolved_actions(self.cv_list_actions, obj, location="list")
        inline = self.cv_get_list_actions_inline()
        if inline is None:
            return ActionGroup(inline=[ctx for _, ctx in items], menu=[])
        return cv_split_actions(items, inline)

    def cv_get_context_action_group(self, obj=None) -> ActionGroup:
        """Context toolbar split into inline buttons and menu items; buttons with their own template stay inline.
        All inline when no inline keys are set (#174)."""
        items = self.cv_resolved_actions(self.cv_context_actions, obj, location="context")
        inline = self.cv_get_context_actions_inline()
        if inline is None:
            return ActionGroup(inline=[ctx for _, ctx in items], menu=[])
        return cv_split_actions(items, inline, foldable=cv_context_button_foldable)

    def cv_get_oid(self, key: str, obj: Model | None = None) -> str | None:
        """
        get unique object id
        """
        if not obj:
            return None
        pk = str(obj.pk).replace("-", "").replace(" ", "")
        return f"{self.cv_viewset.name}_{key}_{pk}"

    def cv_get_context(
        self,
        key: str | None = None,
        obj: Model | None = None,
        user: User | None = None,
        request=None,
        *,
        location: str | None = None,
    ) -> dict[str, Any]:
        """
        Get template context for this view for a key and an optional object.

        location ("context" or "list") stamps cv_label_mode for the configured key onto a non-empty result, unless
        a context button already resolved its toolbar mode (e.g. before rendering its label template). List rows
        always resolve their own mode. Also stamps that key as cv_action_key (#264); callers not rendering a button
        leave it None.
        """
        data = self._cv_get_action_context(key, obj, user)
        if location is not None and data:
            if location == "context" and "cv_label_mode" in data:
                mode = data["cv_label_mode"]
            else:
                button = self.cv_get_context_button(key) if location == "context" else None
                mode = self.cv_get_action_label_mode(location, key, button, data.get("cv_context_label_mode"))
            # cv_action_key: the configured key, which a button's cv_key (its target) may differ from (#264)
            data = {**data, "cv_label_mode": mode, "cv_action_key": key}
        return data

    def _cv_get_action_context(self, key: str | None, obj: Model | None, user: User | None) -> dict[str, Any]:
        """The unstamped action context of cv_get_context()."""

        # first get the view context
        context = self.cv_get_view_context(object=obj)

        # is the key a context button?
        context_button = self.cv_get_context_button(key)
        if context_button:
            # a button whose target view is not registered (e.g. the default "home" -> list on a
            # detail-only ViewSet) is skipped like an unregistered view key below
            try:
                return context_button.get_context(context)
            except ViewSetKeyFoundError:
                return {}

        # get target view class; an unregistered key is not a misconfiguration here -> skip
        try:
            cls = self.cv_get_cls_assert_object(key, obj)
        except ViewSetKeyFoundError:
            return {}

        # the key is a view
        dict_kwargs = {
            "cv_access": False,
            "cv_oid": self.cv_get_oid(key=key, obj=obj),
            "cv_url": self.cv_get_link_url(cls, key, obj),
            "cv_template": crud_views_settings.context_button_template,
        }

        # set up the view context
        context = self.cv_get_view_context(object=obj)

        known = _known_link_ancestors(cls, self)
        dict_kwargs.update(
            _link_ctx(
                _link_access(
                    cls,
                    user,
                    obj if cls.cv_object else None,
                    known,
                    rendering_view=self if self.cv_viewset is cls.cv_viewset else None,
                )
            )
        )

        # prepare dict
        data = cls.cv_get_dict(context=context, **dict_kwargs)

        return data

    def cv_get_origin_key(self) -> str | None:
        """The sibling view the user came from, as sent by the origin link; None when absent or invalid."""
        value = self.request.GET.get(crud_views_settings.origin_param)
        if not value or not check.REGS["name"]["reg"].match(value):
            return None
        return value

    def cv_get_allowed_origin_cls(self, keys: list[str] | None) -> tuple[str, type[CrudView]] | None:
        """The validated origin key and its view class when listed in ``keys`` and registered, else None."""
        if not keys:
            return None
        origin = self.cv_get_origin_key()
        if origin not in keys:
            return None
        try:
            return origin, self.cv_viewset.get_view_class(origin)  # keeps the list -> card fallback
        except ViewSetKeyFoundError:
            return None

    def cv_get_cancel_key(self, obj: Model | None = None) -> str | None:
        """Resolve only a sibling key; use cv_get_cancel_url for cancel rendering."""
        if obj is None:
            obj = getattr(self, "object", None)
        if not self.cv_object:
            obj = None
        allowed = self.cv_get_allowed_origin_cls(effective_cancel_keys(self))
        if allowed is None:
            return self.cv_cancel_key
        origin, cls = allowed
        # a create view cannot return to "detail": obj may be None (no object yet), or an unsaved
        # ModelForm instance whose pk is already set by a model-level default (e.g. UUIDField) --
        # obj._state.adding is the reliable "not persisted yet" signal in that case. Resource
        # objects (pydantic BaseModel, no _state) never look "unsaved" by this check.
        state = getattr(obj, "_state", None)
        unsaved = state is not None and state.adding
        if cls.cv_object and (obj is None or unsaved):
            return self.cv_cancel_key
        return origin

    @classmethod
    def _cv_cancel_key_usable(cls, key):
        """Static route shape only; actor permissions and action state are request-local."""
        try:
            target = cls.cv_viewset.get_view_class(key)
        except ViewSetKeyFoundError:
            return False
        return cls.cv_object or not target.cv_object

    @classmethod
    def _cv_cancel_configuration_message(cls, key=None):
        key = (cls.cv_cancel_key or cls.cv_key) if key is None else key
        return f"{cls.__name__}.cv_cancel_key={key!r}: configure a registered usable destination"

    def _cv_cancel_parent_object(self):
        """Only the built-in missing-row lookup makes a destination unavailable.

        Application overrides own their exceptions, including Http404. Missing URL
        kwargs and database failures are programming/operational errors, not denial.
        """
        lookup = self.cv_get_parent_object
        if getattr(lookup, "__func__", None) is not CrudView.cv_get_parent_object:
            return lookup()
        try:
            return lookup()
        except Http404:
            return None

    @classmethod
    def _cv_cancel_target_available(cls, user, obj, rendering_view):
        return _cancel_target_available(cls, user, obj, rendering_view)

    def _cv_cancel_owner(self, request):
        """Bind an override only to a shallow, request-local copy."""
        from copy import copy

        request = request if request is not None else getattr(self, "request", None)
        if request is None:
            raise ImproperlyConfigured("cv_get_cancel_url requires a request")
        owner = copy(self)
        owner.request = request
        return owner

    def cv_get_cancel_url(self, obj=None, user=None, request=None):
        """Return an accessible sibling URL with captured query state, or None."""
        owner = self._cv_cancel_owner(request)
        request = owner.request
        user = request.user if user is None else user
        if obj is None:
            obj = getattr(self, "object", None)
        if not self.cv_object or getattr(getattr(obj, "_state", None), "adding", False):
            obj = None
        availability = {}

        def available(target):
            if target not in availability:
                availability[target] = target._cv_cancel_target_available(user, obj, owner)
            return availability[target]

        origin_url = self._cv_cancel_origin_url(owner, obj, available)
        if origin_url is not None:
            return origin_url
        target, fallback_url = self._cv_cancel_fallback(obj)
        return fallback_url if available(target) else None

    def _cv_cancel_origin_url(self, owner, obj, available):
        keys = effective_cancel_keys(self)
        capture = read_cancel_state(owner) if keys else None
        if capture is None or capture.origin not in keys:
            return None
        try:
            target = self.cv_get_cls(capture.origin)
        except ViewSetKeyFoundError:
            return None
        if target.cv_object and obj is None:
            return None
        # An unusable request origin falls back; configured route failures are errors.
        try:
            url = self.cv_get_url(capture.origin, obj)
        except NoReverseMatch:
            return None
        if not available(target):
            return None
        query = capture.query
        if query is not None and is_cancel_list_destination(target):
            query += ("&" if query else "") + urlencode({navigation_params()[2]: "1"})
        return url + "?" + query if query else url

    def _cv_cancel_fallback(self, obj):
        fallback_key = self.cv_cancel_key or self.cv_key
        message = self._cv_cancel_configuration_message(fallback_key)
        try:
            target = self.cv_get_cls(fallback_key)
        except ViewSetKeyFoundError as exc:
            raise ImproperlyConfigured(message) from exc
        if target.cv_object and obj is None:
            raise ImproperlyConfigured(message)
        try:
            fallback_url = self.cv_get_url(fallback_key, obj)
        except NoReverseMatch as exc:
            raise ImproperlyConfigured(message) from exc
        return target, fallback_url

    def cv_get_success_key(self, obj: Model | None = None) -> str | None:
        """The key the success redirect goes to: a validated origin, else cv_success_key.

        obj defaults to the view's own object. After a delete the object's pk is None, so an
        object origin such as "detail" falls back (system check viewset.E254 rejects it upfront).
        """
        if obj is None:
            obj = getattr(self, "object", None)
        allowed = self.cv_get_allowed_origin_cls(self.cv_success_keys)
        if allowed is None:
            return self.cv_success_key
        origin, cls = allowed
        if cls.cv_object and (obj is None or obj.pk is None):
            return self.cv_success_key
        return origin

    def cv_get_link_origin_key(self, cls: type[CrudView]) -> str | None:
        """The cv_cancel_keys / cv_success_keys entry of ``cls`` this view satisfies as an origin, or None.

        A card page on a ViewSet without a list view counts as the "list" origin (the same
        container fallback ViewSet.get_view_class applies when resolving the key).
        """
        keys = (*effective_cancel_keys(cls), *(cls.cv_success_keys or ()))
        if self.cv_key in keys:
            origin = self.cv_key
        elif self.cv_key == "card" and "list" in keys and not self.cv_viewset.is_view_registered("list"):
            origin = "list"
        else:
            return None
        if self.cv_object and not cls.cv_object:
            # F2: the target has no object, so it can never return to an object view
            return None
        return origin

    def cv_get_link_url(self, cls: type[CrudView], key: str, obj: Model | None = None) -> str:
        """URL of a sibling link; carries this view's origin key when the target resolves its
        cancel or success target dynamically."""
        url = self.cv_get_url(key=key, obj=obj)  # reverse() only, never has a query string
        origin = self.cv_get_link_origin_key(cls)
        if origin:
            origin_name, token_name, _ = navigation_params()
            params = {origin_name: origin}
            if origin in effective_cancel_keys(cls):
                token = capture_cancel_state(self, origin)
                if token is not None:
                    params[token_name] = token
                elif origin in (cls.cv_success_keys or ()):
                    params[token_name] = "invalid"
                else:
                    params = {}
            if params:
                url += "?" + urlencode(params)
        return url

    def get_cancel_button_context(self, obj: Model | None = None, user: User | None = None, request=None) -> dict:
        """
        Get the context for the cancel button
        """
        url = self.cv_get_cancel_url(obj=obj, user=user, request=request)
        return {"cv_url": url, "cv_action_label": _("Cancel")}

    def cv_get_child_url(self, name: str, key: str, obj: Model | None = None) -> str:
        """
        Get the URL to the child from the current CrudView's context
        """
        viewset = self.cv_viewset.get_viewset(name)
        if viewset.parent.name != self.cv_viewset.name:
            raise ParentViewSetError(f"ViewSet {viewset} is no child of {self.cv_viewset}")
        name = viewset.get_router_name(key)
        args = viewset.get_parent_url_args()
        attrs = viewset.get_parent_attributes()
        kw = {}
        # args and attrs are produced by identical traversals of the same parent chain
        # (ViewSet.get_parent_url_args / get_parent_attributes), so they are equal-length by
        # construction; strict=False keeps this an exact no-op.
        for idx, (arg, _attr) in enumerate(zip(args, attrs, strict=False)):
            if idx == 0 and obj:
                kw[arg] = obj.pk  # it's me, because I'm linking to the child
            else:
                kw[arg] = self.kwargs[arg]  # get value from the view's kwargs
        url = reverse(name, kwargs=kw)
        return url

    def cv_get_meta(self) -> dict:
        """
        Metadata from ViewSet plus ViewContext, plus the view as `view` and, on a child ViewSet, `parent_object`.
        """
        context = self.cv_get_view_context()
        data = self.cv_viewset.get_meta(context=context)

        # add view specific data
        if hasattr(self, "object"):
            data["object"] = self.object
        data["view"] = self
        if self.cv_viewset.has_parent:
            # lazy: a snippet that never mentions the parent never resolves it; one that does reuses the
            # ancestor guard's parent or falls back as cv_get_parent_object() does
            data["parent_object"] = SimpleLazyObject(self.cv_get_parent_object)

        return data

    def cv_assert_parent(self):
        assert self.cv_viewset.has_parent, f"ViewSet {self.cv_name} has no parent"

    def cv_get_parent_object(self) -> Model:
        """
        Get parent object based on the view's kwargs
        """
        self.cv_assert_parent()

        assert self.cv_viewset.has_parent, "this ViewSet has no parent"

        # reuse the parent the ancestor guard resolved on this request (same model/PK/database identity)
        from crud_views.lib.ancestors import _resolved_parent

        resolved = _resolved_parent(self)
        if resolved is not None:
            return resolved

        # get the parent object
        parent_model = self.cv_viewset.get_parent_model()
        arg = self.cv_viewset.get_parent_url_args(first_only=True)
        pk = self.kwargs[arg]
        return get_object_or_404(parent_model, pk=pk)

    def cv_get_parent_object_attribute(self) -> str:
        """
        Get the attribute/field that points to the parent object
        """
        self.cv_assert_parent()

        return self.cv_viewset.get_parent_attributes(first_only=True)


# ViewContext uses a string type hint to CrudView, so we need to rebuild the model here
ViewContext.model_rebuild()


class CrudViewPermissionRequiredMixin(PermissionRequiredMixin):
    cv_permission: str | None = None  # permission required for the view

    def _cv_dispatch_checks_state(self) -> bool:
        # has_permission() checks state after model permission.
        return False

    @classmethod
    def cv_get_requirement(cls) -> dict:
        custom = cls._cv_requirement_is_custom()
        return {
            "kind": "custom" if custom else "permission",
            "value": None if custom else cls.cv_permission,
            "ancestor_applies": True,
        }

    @classmethod
    def checks(cls) -> Iterable[Check]:
        """
        Iterator of checks for the view
        """
        yield from super().checks()
        yield CheckAttribute(context=cls, id="E202", attribute="cv_permission")

    @cached_property
    def permission_required(self) -> str:
        cv_raise(self.cv_permission is not None, f"cv_permission not set at {self}")
        perms = self.cv_viewset.permissions
        perm = perms.get(self.cv_permission)
        assert perm, (
            f"permission {self.cv_permission} not found at {self} — if the model is new, run `manage.py migrate`; "
            f"a server started before the migration may need a restart"
        )
        return perm

    def dispatch(self, request, *args, **kwargs):
        # Nested requests authorize their ancestors first: Django's PermissionRequiredMixin.dispatch calls
        # has_permission(), which loads the child object / parent and checks action state (phase 06.18).
        response = self._cv_ancestor_guard()
        if response is not None:
            return response
        return super().dispatch(request, *args, **kwargs)

    def _cv_recorded_permission(self):
        # The stock Django hook already read our cached property during the real check.
        # Custom hooks/properties are opaque: never evaluate a second permission source.
        if getattr_static(type(self), "get_permission_required") is getattr_static(
            PermissionRequiredMixin, "get_permission_required"
        ) and getattr_static(type(self), "permission_required") is getattr_static(
            CrudViewPermissionRequiredMixin, "permission_required"
        ):
            return self.__dict__.get("permission_required")
        return None

    def _cv_ancestor_actor_response(self, *, protected: bool):
        """Actor admission of a nested permission-required request, before any ancestor lookup.

        Protected ancestry: the shared actor rule (anonymous → ``handle_no_permission()``, inactive → 403).
        All-none ancestry: the endpoint's actual early admission for anonymous and inactive actors — its model
        permission (``PermissionRequiredMixin.has_permission``), so a backend that grants such actors still
        admits them. Never the state-loading ``has_permission()`` override: for active actors the model
        permission and action state are local gates that run after ancestry."""
        if protected:
            from crud_views.lib.ancestors import _protected_actor_response

            return _protected_actor_response(self)
        user = self.request.user
        if user.is_authenticated and user.is_active:
            if (recorder := get_recorder()) is not None:
                recorder.record(
                    self,
                    "actor_admission",
                    result="passed",
                    how="active",
                    source="CrudViewPermissionRequiredMixin._cv_ancestor_actor_response",
                )
            return None
        # the early model-permission check reads auth records: default only, before the permission map
        from crud_views.lib.ancestor_db import _check_nested_auth

        _check_nested_auth(self, actor=user, model=self.cv_viewset.model)
        allowed = PermissionRequiredMixin.has_permission(self)
        if (recorder := get_recorder()) is not None:
            recorder.record(
                self,
                "actor_admission",
                result="passed" if allowed else "denied",
                key=self.cv_permission,
                permission=self._cv_recorded_permission(),
                provider="core",
                source="CrudViewPermissionRequiredMixin._cv_ancestor_actor_response",
            )
        if allowed:
            return None
        return self.handle_no_permission()

    def has_permission(self):
        # nested: the model-permission check's auth records must be on default, before ``permission_required``
        # resolves the permission map and before any backend shortcut (phase 06.18)
        from crud_views.lib.ancestor_db import _check_nested_auth

        _check_nested_auth(self, actor=self.request.user, model=self.cv_viewset.model)
        allowed = super().has_permission()
        recorder = get_recorder()
        if recorder is not None:
            recorder.record(
                self,
                "own_permission",
                key=self.cv_permission,
                permission=self._cv_recorded_permission(),
                provider="core",
                result="passed" if allowed else "denied",
                source="CrudViewPermissionRequiredMixin.has_permission",
            )
        if not allowed:
            return False
        # Secondary state gate — a disabled action is denied even with permission.
        # Note: cv_get_action_object() re-fetches the object (object views call
        # get_object() again in the body — a deliberate extra read), and a missing
        # pk raises Http404 here, so a bad-pk request 404s during the permission
        # phase rather than reaching the view. Returning False yields 403 for an
        # authenticated user (login redirect for anonymous — the pre-existing contract).
        obj = self.cv_get_action_object()
        allowed = self.cv_action_enabled(self.request.user, obj)
        if recorder is not None:
            recorder.record(
                self,
                "action_state",
                object=_object_identity(obj),
                result="passed" if allowed else "denied",
                source="CrudViewPermissionRequiredMixin.has_permission",
            )
        return allowed

    @classmethod
    def cv_has_access(cls, user: User, obj: Model | None = None) -> bool:
        from crud_views.lib.ancestor_db import _check_nested_auth

        _check_nested_auth(cls, actor=user, model=cls.cv_viewset.model)
        perm = cls.cv_viewset.permissions.get(cls.cv_permission)
        if not perm:
            return False
        return user.has_perms((perm,))
