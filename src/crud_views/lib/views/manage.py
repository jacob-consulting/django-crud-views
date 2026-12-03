import inspect
from collections import OrderedDict
from contextlib import contextmanager
from types import SimpleNamespace
from urllib.parse import urlsplit

from django.contrib.auth.mixins import PermissionRequiredMixin
from django.core.exceptions import ImproperlyConfigured
from django.db.models import Count, Q
from django.urls import NoReverseMatch, reverse
from django.utils.functional import SimpleLazyObject
from django.utils.translation import gettext as _
from django.views import generic

from crud_views.lib.access_trace import get_recorder, resolve_trace_user, trace_access
from crud_views.lib.ancestor_db import _check_nested_auth
from crud_views.lib.check import (
    CheckUnknownAttributes,
    _collect_cv_names,
    _is_config_value,
    _project_cv_declarations,
    _registry_vocabulary,
)
from crud_views.lib.exceptions import ViewSetError, ViewSetNotFoundError
from crud_views.lib.manage_report import SourceRecord, normalize_value
from crud_views.lib.settings import crud_views_settings
from crud_views.lib.view import CrudView


class ManageView(PermissionRequiredMixin, CrudView, generic.TemplateView):
    @contextmanager
    def manage_export(self):
        """Opt in to complete machine metadata on this collector instance only."""
        missing = object()
        previous = self.__dict__.get("_manage_export_enabled", missing)
        self._manage_export_enabled = True
        try:
            yield self
        finally:
            if previous is missing:
                del self._manage_export_enabled
            else:
                self._manage_export_enabled = previous

    template_name = "crud_views/view_manage.html"
    manage_docs_base_url = "https://django-crud-views.readthedocs.io/en/stable/reference/manage/"

    cv_pk: bool = False  # does not need primary key
    cv_key = "manage"
    cv_path = "manage"
    cv_object = False

    cv_context_actions = crud_views_settings.manage_context_actions

    # texts and labels
    cv_header_template: str | None = "crud_views/snippets/header/manage.html"
    cv_paragraph_template: str | None = "crud_views/snippets/paragraph/manage.html"
    cv_action_label_template: str | None = "crud_views/snippets/action/manage.html"
    cv_action_short_label_template: str | None = "crud_views/snippets/action_short/manage.html"

    # icons
    cv_icon_action = "manage"
    cv_icon_header = "manage"

    def dispatch(self, request, *args, **kwargs):
        # Nested manage: ancestry first (phase 06.18), then the local settings/group gate that
        # PermissionRequiredMixin.dispatch runs through has_permission().
        response = self._cv_ancestor_guard()
        if response is not None:
            return response
        return super().dispatch(request, *args, **kwargs)

    @classmethod
    def _cv_manage_allowed(cls, user) -> bool:
        """Diagnostics require an active developer in every enabled mode."""
        from django.conf import settings as django_settings

        recorder = get_recorder()
        if recorder is not None:
            owner = object()  # One invocation, even when class and actor repeat.
            facts = {
                "viewset": getattr(cls.cv_viewset, "name", None),
                "group": crud_views_settings.manage_group,
                "provider": "none",
                "source": "ManageView._cv_manage_allowed",
                "message": _("Manage mode: %(mode)s; DEBUG: %(debug)s")
                % {"mode": crud_views_settings.manage_views_enabled, "debug": django_settings.DEBUG},
            }
        if not user.is_authenticated or not user.is_active:
            if recorder is not None:
                recorder.record(
                    owner,
                    "manage_gate",
                    **facts,
                    result="denied",
                    how="anonymous" if not user.is_authenticated else "inactive",
                )
            return False
        mode = crud_views_settings.manage_views_enabled
        if mode == "no" or (mode == "debug_only" and not django_settings.DEBUG):
            if recorder is not None:
                recorder.record(owner, "manage_gate", **facts, result="denied", how="disabled")
            return False
        # Validate reached nested auth reads before the membership query, including action projection.
        try:
            _check_nested_auth(cls, actor=user, model=cls.cv_viewset.model)
            allowed = user.groups.filter(name=crud_views_settings.manage_group).exists()
        except Exception as exc:
            if recorder is not None:
                recorder.record(
                    owner,
                    "manage_gate",
                    **facts,
                    result="error",
                    exception={"class": type(exc).__name__, "message": str(exc)},
                )
            raise
        if recorder is not None:
            recorder.record(
                owner,
                "manage_gate",
                **facts,
                result="passed" if allowed else "denied",
                how="group_member" if allowed else "not_member",
            )
        return allowed

    def _cv_ancestor_actor_response(self, *, protected: bool):
        """Reject anonymous/inactive actors before lookup, including all-none ancestry."""
        from crud_views.lib.ancestors import _protected_actor_response

        return _protected_actor_response(self)

    def has_permission(self):
        return self._cv_manage_allowed(self.request.user)

    @classmethod
    def cv_get_requirement(cls) -> dict:
        custom = cls._cv_requirement_is_custom()
        return {
            "kind": "custom" if custom else "group",
            "value": None if custom else crud_views_settings.manage_group,
            "ancestor_applies": True,
        }

    @classmethod
    def cv_has_access(cls, user, obj=None) -> bool:
        return cls._cv_manage_allowed(user)

    @classmethod
    def cv_get_inaccessible_actions(cls) -> str:
        return "hide"

    def get_permission_holders(self):
        from django.contrib.auth import get_user_model
        from django.contrib.auth.models import Group

        _check_nested_auth(self, actor=self.request.user, model=self.cv_viewset.model)
        user_model = get_user_model()
        rows = []
        for key, perm in self.cv_viewset.permissions.items():
            app_label, codename = perm.split(".")
            users = []
            if crud_views_settings.manage_show_users:
                users = list(
                    user_model.objects.filter(
                        user_permissions__codename=codename,
                        user_permissions__content_type__app_label=app_label,
                    )
                    .values_list("username", flat=True)
                    .order_by("username")
                )
            for group in Group.objects.filter(
                permissions__codename=codename,
                permissions__content_type__app_label=app_label,
            ).order_by("name"):
                rows.append(
                    {
                        "group": group.name,
                        "permission": key,
                        "has_model_perm": True,
                        "object_count": None,
                        "users": users,
                    }
                )
        return rows

    def _guard_manage_auth(self, viewset, user):
        """Use the supplied ViewSet's routing contract before reading diagnostic auth data."""
        manage_class = viewset.get_all_views().get("manage")
        if manage_class is None:
            raise ImproperlyConfigured("Manage diagnostics require a registered manage view")
        _check_nested_auth(manage_class, actor=user, model=viewset.model)

    def get_manage_actor_row(self, viewset, user):
        """The supplied actor's effective grants; this does not authorize a request."""
        self._guard_manage_auth(viewset, user)
        return {
            "id": user.pk,
            "label": user.get_username(),
            "member_count": None,
            "cells": [
                {"key": key, "model": user.has_perm(permission), "object_count": None}
                for key, permission in viewset.permissions.items()
            ],
        }

    def get_manage_permissions(self, viewset, user):
        """Prepare ordered matrix data without depending on a request instance."""
        from django.contrib.auth import get_user_model
        from django.contrib.auth.models import Group

        self._guard_manage_auth(viewset, user)
        columns = [
            {"key": key, "permission": permission, "codename": permission.split(".", 1)[1]}
            for key, permission in viewset.permissions.items()
        ]
        groups = self._manage_direct_rows(columns, Group.objects.all(), "permissions", "name")
        member_counts = dict(
            Group.objects.filter(pk__in=[row["id"] for row in groups])
            .annotate(member_count=Count("user"))
            .values_list("pk", "member_count")
        )
        for row in groups:
            row["member_count"] = member_counts[row["id"]]
        user_model = get_user_model()
        show_users = crud_views_settings.manage_show_users
        users = (
            self._manage_direct_rows(columns, user_model.objects.all(), "user_permissions", user_model.USERNAME_FIELD)
            if show_users
            else []
        )
        superusers = user_model.objects.filter(is_active=True, is_superuser=True)
        return {
            "columns": columns,
            "actor": self.get_manage_actor_row(viewset, user) if user is not None else None,
            "groups": groups,
            "users": users[:20],
            "show_users": show_users,
            "superusers": {
                "count": superusers.count(),
                "names": list(
                    superusers.order_by(user_model.USERNAME_FIELD, "pk").values_list(
                        user_model.USERNAME_FIELD, flat=True
                    )
                )
                if show_users
                else [],
            },
            "users_overflow": users[20:],
        }

    @staticmethod
    def _manage_direct_rows(columns, queryset, relation, label_field):
        """One query per holder kind; labels sort rows, primary keys identify them."""
        if not columns:
            return []
        matching = Q()
        for column in columns:
            app, codename = column["permission"].split(".", 1)
            matching |= Q(**{f"{relation}__content_type__app_label": app, f"{relation}__codename": codename})
        holders = {}
        for pk, label, app, codename in (
            queryset.filter(matching)
            .order_by(label_field, "pk")
            .values_list("pk", label_field, f"{relation}__content_type__app_label", f"{relation}__codename")
        ):
            holder = holders.setdefault(pk, {"id": pk, "label": label, "grants": set()})
            holder["grants"].add(f"{app}.{codename}")
        return [
            {
                "id": holder["id"],
                "label": holder["label"],
                "member_count": None,
                "cells": [
                    {"key": col["key"], "model": col["permission"] in holder["grants"], "object_count": None}
                    for col in columns
                ],
            }
            for holder in holders.values()
        ]

    def get_manage_routes(self, viewset, user):
        """One display projection of generated routes; never reverse example object URLs."""
        from django.contrib.admindocs.views import simplify_regex

        views = viewset.get_all_views()
        if not views:
            return []
        try:
            patterns = {pattern.name: str(pattern.pattern) for pattern in viewset.urlpatterns}
        except (ImproperlyConfigured, ViewSetError):
            patterns = {}
        rows = []
        for key in views:
            name = viewset.get_router_name(key)
            pattern = patterns.get(name)
            rows.append(
                {
                    "key": key,
                    "name": name,
                    "route": simplify_regex(pattern) if pattern is not None else None,
                    "route_error": None if pattern is not None else _("Route unavailable; review system checks"),
                }
            )
        return rows

    @staticmethod
    def _manage_display(value):
        if isinstance(value, type):
            return f"{value.__module__}.{value.__qualname__}"
        display = repr(value)
        return display[:200] + "…" if len(display) > 200 else display

    def _manage_field(self, viewset, key, value, source=None):
        is_default = key not in viewset._manage_constructor_fields
        if getattr(self, "_manage_export_enabled", False):
            if not isinstance(source, SourceRecord):
                if source and source.startswith("CRUD_VIEWS_"):
                    source = SourceRecord(code="global_setting", setting=source)
                else:
                    source = SourceRecord(code="default" if is_default else "set")
            record = self._manage_value(value)
            return {
                "key": key,
                "value": record.value,
                "source": source.code,
                "is_default": is_default,
                "_export": {"value": record, "source": source, "declared_value": None},
            }
        return {
            "key": key,
            "value": self._manage_display(value),
            "source": source or (_("default") if is_default else _("set")),
            "is_default": is_default,
        }

    def get_manage_facts(self, viewset, user):
        """Effective identity with constructor provenance independent of value source."""
        rows = []
        metadata_source = _("Resource metadata") if viewset.is_resource else _("model Meta")
        if getattr(self, "_manage_export_enabled", False):
            metadata_source = SourceRecord(code="resource_meta" if viewset.is_resource else "model_meta")
        for key in (
            "name",
            "prefix",
            "pk",
            "pk_name",
            "app",
            "model",
            "parent",
            "verbose_name",
            "verbose_name_plural",
            "ordering",
            "icon_header",
        ):
            row = self._manage_fact(viewset, key, metadata_source)
            rows.append(row)
        if viewset.is_resource:
            for key in ("app_label", "pk_field", "pk_type"):
                rows.append(self._manage_field(viewset, key, getattr(viewset.model._meta, key), metadata_source))
        return rows

    def _manage_fact(self, viewset, key, metadata_source):
        value = getattr(viewset, key)
        source = None
        if key in {"verbose_name", "verbose_name_plural", "ordering"} and value is None:
            value = getattr(viewset.model._meta, key, None)
            source = metadata_source
        elif key == "pk" and key not in viewset._manage_constructor_fields:
            source = metadata_source
        row = self._manage_field(viewset, key, value, source)
        if key in {"verbose_name", "verbose_name_plural"} and not getattr(self, "_manage_export_enabled", False):
            row["value"] = str(value)
        if key == "icon_header":
            row["icon"] = value if not getattr(self, "_manage_export_enabled", False) or type(value) is str else None
        return row

    def _manage_hierarchy_item(self, viewset, user):
        route = next((row for row in self.get_manage_routes(viewset, user) if row["key"] == "manage"), None)
        return {
            "name": viewset.name,
            "model": self._manage_display(viewset.model),
            "resource": viewset.is_resource,
            "route_name": route["name"] if route else None,
            "route": route["route"] if route else None,
            "route_error": route["route_error"] if route else None,
            "url": None,
        }

    def get_manage_hierarchy(self, viewset, user, *, route_kwargs=None):
        """Only upward links, using supplied URL coordinates and no object reads."""
        from crud_views.lib.ancestors import _walk_ancestors
        from crud_views.lib.viewset import _REGISTRY, _REGISTRY_LOCK

        data = {"parents": [], "children": [], "route_error": None}
        try:
            chain = _walk_ancestors(viewset)
        except (ImproperlyConfigured, ViewSetError):
            chain = []
            data["route_error"] = _("Route unavailable; review system checks")
        for _edge, parent in chain:
            item = self._manage_parent_item(parent, user, route_kwargs)
            data["parents"].append(item)
        with _REGISTRY_LOCK:
            children = [child for child in _REGISTRY.values() if child.parent and child.parent.name == viewset.name]
        data["children"] = [self._manage_hierarchy_item(child, user) for child in children]
        return data

    def _manage_parent_item(self, parent, user, route_kwargs):
        item = self._manage_hierarchy_item(parent, user)
        if item["route_name"] and not item["route_error"]:
            try:
                required = parent.get_parent_url_args()
                if all(key in (route_kwargs or {}) for key in required):
                    item["url"] = reverse(item["route_name"], kwargs={key: route_kwargs[key] for key in required})
            except (NoReverseMatch, ImproperlyConfigured, ViewSetError):
                item["route_error"] = _("Route unavailable; review system checks")
        return item

    def _manage_context_button(self, viewset, user, button):
        """Describe known static target rules; never execute a button or label template."""
        from crud_views.lib.view.buttons import (
            ChildContextButton,
            ContextButton,
            FilterContextButton,
            ParentContextButton,
            SiblingContextButton,
        )

        builtins = (ParentContextButton, ChildContextButton, SiblingContextButton, FilterContextButton, ContextButton)
        hooks = (
            "get_context",
            "render_label",
            "_apply_label",
            "_apply_variant",
            "_inject_template",
            "_resolve_container_key",
        )
        builtin = next(
            (
                base
                for base in builtins
                if isinstance(button, base)
                and all(
                    inspect.getattr_static(type(button), hook) is inspect.getattr_static(base, hook) for hook in hooks
                )
            ),
            None,
        )
        export = getattr(self, "_manage_export_enabled", False)
        display = self._manage_export_display if export else self._manage_display
        row = self._manage_field(viewset, "context_buttons", button)
        if export:
            record = row["_export"]["value"]
            if record.kind != "native":
                # Unknown behavior and descriptors remain opaque, including their
                # label and target descriptions. Never execute them for export.
                key = inspect.getattr_static(button, "key", None)
                row.update(
                    key=key if type(key) is str else "context_buttons", type=display(type(button)), is_button=True
                )
                return row
            # The owned raw projection is also the safe input to descriptions.
            button_type = type(button)
            button = SimpleNamespace(**record.value)
        else:
            button_type = type(button)
        row.update(key=button.key, type=display(button_type), is_button=True)
        target = None
        unavailable = _("Target unavailable; review this button's configuration.")
        if builtin is None:
            points_to = _("custom button: %(type)s · template: %(template)s") % {
                "type": row["type"],
                "template": display(button.template),
            }
        elif builtin is FilterContextButton:
            points_to = _("toggles the list filter") + " · " + str(button.template)
        elif builtin is ParentContextButton and viewset.parent is None:
            points_to = _("top level, never shown")
        else:
            target, points_to = self._manage_button_route(viewset, user, button, builtin, unavailable)
        if button.label_template:
            label = _("Template: %(template)s") % {"template": button.label_template}
        elif button.label_template_code:
            label = _("Inline template: %(code)s") % {"code": display(button.label_template_code)}
        else:
            label = _("Target view label") if target is not None else _("Dynamic/custom label")
        row.update(points_to=points_to, label=label)
        return row

    def _manage_button_route(self, viewset, user, button, builtin, unavailable):
        """Resolve only the built-in button routing declaration, without rendering it."""
        from crud_views.lib.view.buttons import ChildContextButton, ParentContextButton, SiblingContextButton

        target = None
        points_to = unavailable
        try:
            target_viewset, key = viewset, button.key_target
            if builtin is ParentContextButton:
                target_viewset = viewset.parent.viewset
            elif builtin is ChildContextButton:
                target_viewset, key = viewset.get_viewset(button.child_name), button.child_key
                if target_viewset.parent is None or target_viewset.parent.name != viewset.name:
                    target_viewset = None
            elif builtin is SiblingContextButton:
                target_viewset, key = viewset.get_viewset(button.sibling_name), button.sibling_key
                if not viewset.parent or not target_viewset.parent or viewset.parent.name != target_viewset.parent.name:
                    target_viewset = None
            if target_viewset is not None and key is not None:
                # The existing list-to-card alias is a static routing rule.
                name = target_viewset.get_router_name(key)
                target = next(
                    (route for route in self.get_manage_routes(target_viewset, user) if route["name"] == name), None
                )
                if target:
                    points_to = name + " → " + (target["route_error"] or target["route"])
        except (ImproperlyConfigured, ViewSetError, ViewSetNotFoundError):
            points_to = unavailable
        return target, points_to

    def _manage_presentation_field(self, viewset, field, resolver):
        declared = getattr(viewset, field)
        inherited = declared is None
        if getattr(self, "_manage_export_enabled", False) and self._manage_value(declared).kind == "unsupported":
            value = declared
        elif field == "extends":
            value = CrudView.cv_get_extends_template(resolver)
            inherited = not declared
        elif field == "inaccessible_actions":
            value = CrudView.cv_get_inaccessible_actions.__func__(resolver)
        else:
            value = CrudView.cv_first_inline_keys.__func__(resolver, None, field)
        source = "CRUD_VIEWS_" + field.upper() if inherited else None
        row = self._manage_field(viewset, field, value, source)
        if field == "extends" and (
            (type(declared) is str and declared == "")
            if getattr(self, "_manage_export_enabled", False)
            else declared == ""
        ):
            row["declared_value"] = "''"
            if getattr(self, "_manage_export_enabled", False):
                row["_export"]["declared_value"] = normalize_value(declared)
        return row

    def get_manage_presentation(self, viewset, user):
        """Static ViewSet presentation values, sharing the Views default-row contract."""
        buttons = [self._manage_context_button(viewset, user, button) for button in viewset.context_buttons]
        if not buttons:
            buttons = [{**self._manage_field(viewset, "context_buttons", []), "empty_buttons": True}]
        sections = [
            {
                "key": "context-buttons",
                "label": _("Context buttons"),
                "entries": buttons,
            }
        ]
        # Reuse runtime getters without creating a request or registered view.
        resolver = SimpleNamespace(cv_viewset=viewset, cv_extends_template=None, cv_inaccessible_actions=None)
        for key, label, fields in (
            (
                "templates-and-actions",
                _("Templates and actions"),
                (
                    "extends",
                    "inaccessible_actions",
                    "context_actions_inline",
                    "list_actions_inline",
                    "card_actions_inline",
                ),
            ),
            (
                "label-modes",
                _("Label modes"),
                (
                    "context_actions_label_mode",
                    "list_actions_label_mode",
                    "form_actions_label_mode",
                ),
            ),
        ):
            rows = [self._manage_presentation_field(viewset, field, resolver) for field in fields]
            sections.append({"key": key, "label": label, "entries": rows})
        source = self._manage_class_source(viewset)
        sections.append(
            {
                "key": "other",
                "label": _("Other"),
                "entries": [self._manage_field(viewset, "manage_view_class", viewset.get_manage_view_class(), source)],
            }
        )
        if viewset.is_resource:
            sections[-1]["entries"].append(
                self._manage_field(viewset, "resource_permissions", viewset.resource_permissions)
            )
        for section in sections:
            section["default_count"] = sum(entry["is_default"] for entry in section["entries"])
        entries = [entry for section in sections for entry in section["entries"]]
        return {
            "sections": sections,
            "default_count": sum(entry["is_default"] for entry in entries),
            "set_count": sum(not entry["is_default"] for entry in entries),
        }

    def _manage_class_source(self, viewset):
        if viewset.manage_view_class:
            return None
        if crud_views_settings.manage_view_class:
            return "CRUD_VIEWS_MANAGE_VIEW_CLASS"
        return SourceRecord(code="default") if getattr(self, "_manage_export_enabled", False) else _("default")

    def _manage_requirement(self, viewset, user, view):
        """Resolve presentation metadata narrowly; auth/database failures remain visible."""
        from crud_views.lib.ancestors import _operation_requirements, _selected_gates, _validate_ancestor_structure

        errors = []
        parent = None
        requirement = {"kind": "custom", "value": None, "ancestor_applies": True}
        try:
            requirement = view.cv_get_requirement()
            if requirement["ancestor_applies"] and viewset.parent is not None:
                chain = _validate_ancestor_structure(viewset)
                pair = _operation_requirements(view)
                selected = _selected_gates(viewset, chain)
                if selected:
                    index = next(iter(selected))
                    key = getattr(pair, selected[index])
                    if key is not None:
                        parent = {"key": key, "ancestor": chain[index][1]}
        except ImproperlyConfigured:
            errors.append(_("Requirement unavailable; review system checks"))

        # Keep routing guards and permission map access outside the presentation-only catch.
        permission = None
        if requirement["kind"] == "permission":
            self._guard_manage_auth(viewset, user)
            permission = viewset.permissions.get(requirement["value"])
            if permission is None:
                errors.append(_("Undeclared permission key: %(key)s") % {"key": requirement["value"]})
        if parent is not None:
            self._guard_manage_auth(viewset, user)
            ancestor = parent.pop("ancestor")
            _check_nested_auth(view, actor=user, model=ancestor.model)
            parent["permission"] = ancestor.permissions.get(parent["key"])
            if parent["permission"] is None:
                errors.append(_("Undeclared ancestor permission key: %(key)s") % {"key": parent["key"]})
        return {
            "requirement": requirement,
            "permission": permission,
            "parent_requirement": parent,
            "requirement_metadata_error": "; ".join(errors) or None,
        }

    def get_manage_views(self, viewset, user):
        """Project registered class facts directly; legacy overrides remain independent."""
        routes = {row["key"]: row for row in self.get_manage_routes(viewset, user)}
        return [
            {
                "key": key,
                "route_name": routes[key]["name"],
                "route": routes[key]["route"],
                "route_error": routes[key]["route_error"],
                **self._manage_requirement(viewset, user, view),
                "guardian_policy": None,
                "class_path": f"{view.__module__}.{view.__qualname__}",
                "sections": self._manage_view_sections(view),
            }
            for key, view in viewset.get_all_views().items()
        ]

    def _manage_view_sections(self, view):
        all_names, data_names = set(), set()
        for klass in view.__mro__:
            _collect_cv_names(klass, all_names, data_names, include_classes=True)
        # An overriding descriptor/method must not expose a base's data or be invoked.
        missing = object()
        values = {name: inspect.getattr_static(view, name, missing) for name in data_names - {"cv_viewset"}}
        values = {name: value for name, value in values.items() if _is_config_value(value) or isinstance(value, type)}
        declarations = _project_cv_declarations(view, include_classes=True, exclude_generated=True)
        checker = CheckUnknownAttributes(context=view)
        registry_names = _registry_vocabulary()[0]
        context_names = checker._context_names()[0]
        unknown = checker._suspects() - registry_names - context_names - checker._allowlist()
        navigation = [
            "cv_context_actions",
            "cv_list_actions",
            "cv_home_key",
            "cv_success_key",
            "cv_success_keys",
            "cv_cancel_key",
            "cv_cancel_keys",
            "cv_list_action_method",
            "cv_backend_only",
        ]
        groups = [
            ("navigation", _("Navigation"), navigation),
            ("templates", _("Templates"), sorted(name for name in values if "_template" in name)),
            ("icons", _("Icons"), ["cv_icon_action", "cv_icon_header"]),
        ]
        guardian = sorted(name for name in values if name.startswith("cv_guardian_"))
        if guardian:
            groups.append(("guardian", _("Guardian"), guardian))
        curated = {name for _, _, names in groups for name in names}
        groups.append(("other", _("Other"), sorted(values.keys() - curated)))
        sections = []
        entry_helper = self._manage_view_entry
        if getattr(self, "_manage_export_enabled", False) and entry_helper is ManageView._manage_view_entry:

            def entry_helper(view, name, value, declarations, unknown, missing):
                return ManageView._manage_view_entry_data(
                    view, name, value, declarations, unknown, missing, export=True
                )

        for key, label, names in groups:
            entries = [
                entry_helper(view, name, values[name], declarations, unknown, missing)
                for name in names
                if name in values
            ]
            sections.append(
                {
                    "key": key,
                    "label": label,
                    "entries": entries,
                    "default_count": sum(entry["is_default"] for entry in entries),
                }
            )
        return sections

    @staticmethod
    def _manage_view_entry(view, name, value, declarations, unknown, missing):
        return ManageView._manage_view_entry_data(view, name, value, declarations, unknown, missing)

    @staticmethod
    def _manage_owned_projection(value):
        """Only shipped stored declarations; no model dumps, properties or registry reads."""
        from crud_views.lib.view.buttons import (
            ChildContextButton,
            ContextButton,
            FilterContextButton,
            ParentContextButton,
            SiblingContextButton,
        )
        from crud_views.lib.viewset.parentviewset import ParentViewSet

        cls = type(value)
        if cls is ParentViewSet:
            fields = ("name", "attribute", "pk_name", "many_to_many_through_attribute")
        elif cls in (ContextButton, ParentContextButton, ChildContextButton, SiblingContextButton, FilterContextButton):
            fields = (
                "key",
                "key_target",
                "label_template",
                "label_template_code",
                "template",
                "template_code",
                "variant",
                "label_mode",
            )
            if cls is ChildContextButton:
                fields += ("child_name", "child_key")
            elif cls is SiblingContextButton:
                fields += ("sibling_name", "sibling_key")
        else:
            return None
        stored = object.__getattribute__(value, "__dict__")
        if any(field not in stored or inspect.getattr_static(cls, field, None) is not None for field in fields):
            return None
        return {field: stored[field] for field in fields}

    @staticmethod
    def _manage_value(value, *, not_declared=False):
        return normalize_value(value, not_declared=not_declared, _projection=ManageView._manage_owned_projection)

    @staticmethod
    def _manage_export_display(value):
        record = ManageView._manage_value(value)
        if record.kind == "class_path":
            return record.value
        return repr(record.value) if record.kind == "native" else record.kind

    @staticmethod
    def _manage_view_entry_data(view, name, value, declarations, unknown, missing, export=False):
        owner = declarations.get(name)
        if owner is None:
            source, source_code = _("default"), "default"
        elif owner is view:
            source, source_code = _("set"), "set"
        else:
            source, source_code = _("inherited"), "inherited"
        setting = None
        declared_value = value
        # Only known, request-independent fallback paths. Empty/False are values, not missing data.
        field = name.removeprefix("cv_")
        layered = {
            "list_actions_inline",
            "context_actions_inline",
            "card_actions_inline",
            "list_actions_label_mode",
            "context_actions_label_mode",
            "form_actions_label_mode",
            "inaccessible_actions",
        }
        if field == "inaccessible_actions" and inspect.getattr_static(
            view, "cv_get_inaccessible_actions"
        ) is inspect.getattr_static(ManageView, "cv_get_inaccessible_actions"):
            value = ManageView.cv_get_inaccessible_actions()
            source = "ManageView.cv_get_inaccessible_actions"
            source_code = "fixed"
        elif value is None and field in layered:
            viewset_value = getattr(view.cv_viewset, field)
            value = (
                CrudView.cv_get_inaccessible_actions.__func__(view)
                if field == "inaccessible_actions"
                else CrudView.cv_first_inline_keys.__func__(view, value, field)
            )
            source = _("from ViewSet") if viewset_value is not None else _("global setting")
            source_code = "viewset" if viewset_value is not None else "global_setting"
            setting = "CRUD_VIEWS_" + field.upper() if viewset_value is None else None
        elif field == "extends_template" and (
            (value is None or (type(value) is str and value == "")) if export else not value
        ):
            if export and ManageView._manage_value(view.cv_viewset.extends).kind == "unsupported":
                value = view.cv_viewset.extends
                source, source_code = _("from ViewSet"), "viewset"
            else:
                resolver = SimpleNamespace(cv_viewset=view.cv_viewset, cv_extends_template=value)
                value = CrudView.cv_get_extends_template(resolver)
                source = _("from ViewSet") if view.cv_viewset.extends else _("global setting")
                source_code = "viewset" if view.cv_viewset.extends else "global_setting"
                setting = None if view.cv_viewset.extends else "CRUD_VIEWS_EXTENDS"
        elif value is None and field in {"icon_header", "context_buttons"}:
            value = getattr(view.cv_viewset, field)
            source = _("from ViewSet")
            source_code = "viewset"
        if export:
            record = ManageView._manage_value(value, not_declared=value is missing)
            return {
                "key": field,
                "value": record.value,
                "source": source,
                "is_default": owner is None,
                "unknown": name in unknown,
                "_export": {
                    "value": record,
                    "source": SourceRecord(
                        code="not_declared" if value is missing else source_code,
                        setting=setting,
                        declaring_class=f"{owner.__module__}.{owner.__qualname__}" if owner else None,
                    ),
                    "declared_value": normalize_value(declared_value)
                    if field == "extends_template" and type(declared_value) is str and declared_value == ""
                    else None,
                },
            }
        if value is missing:
            display = _("not declared")
            source = _("not declared")
        elif isinstance(value, type):
            display = f"{value.__module__}.{value.__qualname__}"
        else:
            display = repr(value)
            if len(display) > 200:
                display = display[:200] + "…"
        row = {
            "key": field,
            "value": display,
            "source": source,
            "is_default": owner is None,
            "unknown": name in unknown,
        }
        if field == "extends_template" and declared_value == "":
            row["declared_value"] = "''"
        return row

    def _get_permission_data(self):
        _check_nested_auth(self, actor=self.request.user, model=self.cv_viewset.model)
        return [
            {"viewset": key, "django": permission, "has_permission": self.request.user.has_perm(permission)}
            for key, permission in self.cv_viewset.permissions.items()
        ]

    @staticmethod
    def _manage_check_messages(messages):
        return ManageView._manage_check_message_data(messages)

    @staticmethod
    def _manage_check_message_data(messages, export=False):
        """Prepare Django messages without hiding collector or database failures."""
        from django.core.checks import CRITICAL, DEBUG, ERROR, INFO, WARNING

        severity = {
            DEBUG: _("Debug"),
            INFO: _("Info"),
            WARNING: _("Warning"),
            ERROR: _("Error"),
            CRITICAL: _("Critical"),
        }
        codes = {DEBUG: "debug", INFO: "info", WARNING: "warning", ERROR: "error", CRITICAL: "critical"}
        return [
            {
                "id": message.id,
                "severity": severity.get(message.level, str(message.level)),
                "message": message.msg,
                "hint": message.hint,
                **({"level": message.level, "severity_code": codes.get(message.level, "unknown")} if export else {}),
            }
            for message in messages
            if not message.is_silenced()
        ]

    def get_manage_checks(self, viewset, user):
        """Describe only this ViewSet's checks, separately from global startup diagnostics."""
        from crud_views.checks import collect_ancestor_checks, collect_conditional_checks, collect_viewset_icon_checks

        checks = list(viewset.checks())
        messages = [message for check in checks for message in check.messages()]
        messages += collect_ancestor_checks([viewset])
        messages += collect_conditional_checks([viewset])
        messages += collect_viewset_icon_checks([viewset])
        helper = self._manage_check_messages
        rows = (
            self._manage_check_message_data(messages, export=True)
            if getattr(self, "_manage_export_enabled", False) and helper is ManageView._manage_check_messages
            else helper(messages)
        )
        return {"count": len(checks), "messages": rows}

    def get_manage_access_trace(self, viewset, user, *, mode, object_pk=None, path=None, route_kwargs=None):
        """Prepare scalar diagnostics from explicit inputs; never change the hosting actor."""
        data = {
            "mode": mode,
            "user_input": user.get_username(),
            "pk_input": object_pk or "",
            "path_input": path or "",
            "error": None,
            "actor": {
                "pk": str(user.pk),
                "username": str(user.get_username()),
                "active": bool(user.is_active),
                "anonymous": bool(user.is_anonymous),
            },
            "rows": [],
            "trace": None,
        }
        if mode == "path":
            data["trace"] = trace_access(path, user).to_dict()
        elif mode == "viewset":
            supplied = route_kwargs or {}
            parents = {name: supplied[name] for name in viewset.get_parent_url_args() if name in supplied}
            for key, view_class in viewset.get_all_views().items():
                row = {"key": key, "path": None, "instruction": None, "trace": None}
                data["rows"].append(row)
                self._manage_access_trace_row(row, viewset, user, view_class, object_pk, parents)
        return data

    def _manage_access_trace_row(self, row, viewset, user, view_class, object_pk, parents):
        """Populate one already ordered row; unsupported coordinates stay local to it."""
        # Match ViewSet.get_path_pk: cv_object owns the standard PK segment.
        if view_class.cv_object and (object_pk is None or object_pk == ""):
            row["instruction"] = _("needs an object pk")
            return
        coordinates = dict(parents)
        if view_class.cv_object:
            coordinates[viewset.pk_name] = object_pk
        try:
            row["path"] = reverse(viewset.get_router_name(row["key"]), kwargs=coordinates)
        except NoReverseMatch:
            # Extra contributed arguments and invalid converter values remain local to this row.
            row["instruction"] = _("use the path field")
            return
        row["trace"] = trace_access(row["path"], user).to_dict()

    def _manage_access_query(self, permissions):
        """Read GET only after the opt-in switch and the normal hosting dispatch gates."""
        if not crud_views_settings.manage_access_trace:
            return None
        query = self.request.GET
        data = {
            "mode": query.get("cv_access_mode", ""),
            "user_input": query.get("cv_access_user", ""),
            "pk_input": query.get("cv_access_pk", ""),
            "path_input": query.get("cv_access_path", ""),
            "error": None,
            "actor": None,
            "rows": [],
            "trace": None,
        }
        if "cv_access_mode" not in query:
            return data
        self._validate_manage_access_query(data)
        if data["error"]:
            return data
        actor = resolve_trace_user(data["user_input"])
        if actor is None:
            data["error"] = _("Unknown user: %(user)s") % {"user": data["user_input"]}
            data["error_field"] = "user"
            return data
        result = self.get_manage_access_trace(
            self.cv_viewset,
            actor,
            mode=data["mode"],
            object_pk=data["pk_input"],
            path=data["path_input"],
            route_kwargs=self.kwargs,
        )
        result["user_input"] = data["user_input"]
        if data["mode"] == "viewset":
            permissions["actor"] = self.get_manage_actor_row(self.cv_viewset, actor)
        return result

    @staticmethod
    def _validate_manage_access_query(data):
        """Validate submitted coordinates before actor resolution or tracing."""
        if data["mode"] not in {"path", "viewset"}:
            data["error"] = _("Choose this ViewSet or any URL.")
        elif not data["user_input"]:
            data["error"] = _("Enter a username or primary key.")
            data["error_field"] = "user"
        elif data["mode"] == "path" and not data["path_input"].strip():
            data["error"] = _("Enter a path to check.")
            data["error_field"] = "path"
        elif data["mode"] == "path":
            try:
                urlsplit(data["path_input"])
            except ValueError:
                data["error"] = _("Enter a valid path or URL.")
                data["error_field"] = "path"

    def get_context_data(self, **kwargs):
        # nested: the permission rows and holder diagnostics read auth records, which must be on default (06.18)
        _check_nested_auth(self, actor=self.request.user, model=self.cv_viewset.model)
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "cv": self.cv_viewset,
                "data": SimpleLazyObject(self._get_permission_data),
                "views": SimpleLazyObject(self.get_view_data),
                "permission_holders": SimpleLazyObject(self.get_permission_holders),
                "show_users": crud_views_settings.manage_show_users,
                "ancestor_policy": self.get_ancestor_policy_data(),
                "manage_permissions": self.get_manage_permissions(self.cv_viewset, self.request.user),
                "manage_views": self.get_manage_views(self.cv_viewset, self.request.user),
                "manage_checks": self.get_manage_checks(self.cv_viewset, self.request.user),
                "manage_facts": self.get_manage_facts(self.cv_viewset, self.request.user),
                "manage_hierarchy": self.get_manage_hierarchy(
                    self.cv_viewset, self.request.user, route_kwargs=self.kwargs
                ),
                "manage_routes": self.get_manage_routes(self.cv_viewset, self.request.user),
                "manage_ancestor_policy": self.get_manage_ancestor_policy(self.cv_viewset, self.request.user),
                "manage_presentation": self.get_manage_presentation(self.cv_viewset, self.request.user),
                "manage_docs_base_url": self.manage_docs_base_url,
            }
        )
        context["manage_access_trace"] = self._manage_access_query(context["manage_permissions"])
        return context

    def get_ancestor_policy_data(self) -> dict:
        return self.get_manage_ancestor_policy(self.cv_viewset, None)

    def get_manage_ancestor_policy(self, viewset, user) -> dict:
        """The ViewSet's declared ancestor policy, for display (phase 06.18).

        Configuration only, not an authorization result: nothing is evaluated for the actor and no ancestor is
        loaded. The two scopes stay apart:

        * ``as_ancestor``: provider and ancestor fallback, used when this ViewSet is the ancestor of a nested
          request;
        * ``requests``: cascade, Read/Write pairs and exact action entries for nested requests that target this
          ViewSet. None at top level, where no ancestry applies.

        Each inheritable value shows the declared value (None = inherited) next to the effective one. Guardian's
        per-view ``cv_guardian_accept_global_perms`` is a separate, endpoint-local option (see GuardianManageView).
        """
        from crud_views.lib.ancestors import _READ, _WRITE, _effective_cascade, _effective_pair, _effective_provider

        policy = viewset.ancestor_policy

        def pair(value):
            return value.model_dump() if value is not None else None

        requests = None
        if viewset.parent is not None:
            requests = {
                "cascade": {"declared": policy.cascade, "effective": _effective_cascade(viewset)},
                "read": {"declared": pair(policy.read), "effective": pair(_effective_pair(viewset, _READ))},
                "write": {"declared": pair(policy.write), "effective": pair(_effective_pair(viewset, _WRITE))},
                "actions": {key: pair(value) for key, value in policy.actions.items()},
            }
        return {
            "as_ancestor": {
                "provider": policy.provider,
                "effective_provider": _effective_provider(viewset),
                "accept_global_perms": policy.accept_global_perms,
            },
            "requests": requests,
        }

    def get_view_data(self):
        return self._get_view_data(self.cv_viewset)

    @staticmethod
    def _get_view_data(viewset):
        data = OrderedDict()
        for key, view in viewset.get_all_views().items():
            view_data = OrderedDict(
                {
                    "base": OrderedDict(
                        {
                            "class": f"{view.__module__}.{view.__qualname__}",
                            "cv_key": view.cv_key,
                            "cv_path": view.cv_path,
                            "cv_backend_only": view.cv_backend_only,
                            "cv_list_actions": view.cv_list_actions,
                            "cv_list_action_method": view.cv_list_action_method,
                            "cv_context_actions": view.cv_context_actions,
                            "cv_home_key": view.cv_home_key,
                            "cv_success_key": view.cv_success_key,
                            "cv_success_keys": view.cv_success_keys,
                            "cv_cancel_key": view.cv_cancel_key,
                            "cv_cancel_keys": view.cv_cancel_keys,
                        }
                    ),
                    "templates": OrderedDict(
                        {
                            "cv_header_template": view.cv_header_template,
                            "cv_header_template_code": view.cv_header_template_code,
                            "cv_paragraph_template": view.cv_paragraph_template,
                            "cv_paragraph_template_code": view.cv_paragraph_template_code,
                            "cv_action_label_template": view.cv_action_label_template,
                            "cv_action_label_template_code": view.cv_action_label_template_code,
                            "cv_action_short_label_template": view.cv_action_short_label_template,
                            "cv_action_short_label_template_code": view.cv_action_short_label_template_code,
                        }
                    ),
                    "icons": OrderedDict(
                        {
                            "cv_icon_action": view.cv_icon_action,
                            "cv_icon_header": view.cv_icon_header,
                        }
                    ),
                }
            )
            data[key] = view_data
        return data
