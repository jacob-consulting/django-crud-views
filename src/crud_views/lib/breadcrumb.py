"""
Breadcrumb support for CrudViews.

BreadcrumbItem/Breadcrumb are late-resolving: items carry a URL pattern *name* plus
args/kwargs and are resolved to concrete URLs only when rendered.
"""

from collections.abc import Iterable
from typing import Any

from django.core.checks import CheckMessage
from django.core.checks import Warning as CheckWarning
from django.core.exceptions import ObjectDoesNotExist
from django.http import Http404
from django.urls import reverse
from django.utils.safestring import SafeData
from pydantic import BaseModel, field_validator, model_validator

from crud_views.lib.ancestors import _resolved_ancestor
from crud_views.lib.check import Check, CheckTemplate
from crud_views.lib.exceptions import CrudViewError, cv_raise
from crud_views.lib.link_access import _LINK_ALLOWED, _link_access
from crud_views.lib.settings import crud_views_settings


class BreadcrumbItem(BaseModel):
    title: str
    url_name: str | None = None  # Django URL pattern name, resolved late via reverse()
    args: tuple = ()
    kwargs: dict = {}

    @field_validator("title", mode="plain")
    @classmethod
    def coerce_title(cls, value: Any) -> str:
        # keep rendered snippets safe (str validation would drop SafeString and escape them twice);
        # accept gettext_lazy promises
        if isinstance(value, SafeData):
            return value
        return str(value)

    @model_validator(mode="after")
    def check_url_arguments(self) -> "BreadcrumbItem":
        if self.url_name is None:
            self.args = ()
            self.kwargs = {}
        elif self.args and self.kwargs:
            raise ValueError("BreadcrumbItem accepts args or kwargs, not both (reverse() restriction)")
        return self

    def resolve(self) -> dict[str, str | None]:
        if self.url_name is None:
            url = None
        else:
            url = reverse(self.url_name, args=self.args or None, kwargs=self.kwargs or None)
        return {"title": self.title, "url": url}


class Breadcrumb(BaseModel):
    items: tuple[BreadcrumbItem, ...] = ()

    def resolve_items(self) -> list[dict[str, str | None]]:
        return [item.resolve() for item in self.items]


class CheckBreadcrumbKeyObject(Check):
    """Warn when an overridden cv_breadcrumb_key_object names an unregistered view key."""

    id: str = "W270"
    key: str
    default_key: str
    msg: str = (
        "cv_breadcrumb_key_object »{key}« is not registered at »{context}« — "
        "object breadcrumb items will render without a link (typo?)"
    )

    def get_message_context(self) -> dict:
        context = super().get_message_context()
        context.update(key=self.key)
        return context

    def messages(self) -> Iterable[CheckMessage]:
        if self.key == self.default_key:
            return  # default with a missing detail view is a legitimate configuration
        if not self.context.cv_viewset.is_view_registered(self.key):
            yield CheckWarning(id=self.get_id(), msg=self.get_message())


class CrudViewBreadcrumbMixin:
    """
    Adds a Breadcrumb to the view context as ``cv_breadcrumb``, built from the
    ViewSet hierarchy: [prefix items] › (ancestors …) › container › object › action.
    Render it with the ``{% cv_breadcrumb %}`` template tag.
    """

    cv_breadcrumb_key_object: str = "detail"  # view key object items link to
    cv_breadcrumb_container_label: str | None = None  # overrides the container (list/card) label
    cv_breadcrumb_label_template: str | None = None  # template snippet for the current-page item
    cv_breadcrumb_label_template_code: str | None = None  # template code for the current-page item

    @classmethod
    def checks(cls) -> Iterable[Check]:
        yield from super().checks()
        yield CheckBreadcrumbKeyObject(
            context=cls,
            key=cls.cv_breadcrumb_key_object,
            default_key=CrudViewBreadcrumbMixin.cv_breadcrumb_key_object,
        )
        yield CheckTemplate(context=cls, id="E111", attribute="cv_breadcrumb_label_template")

    # -- extension points -------------------------------------------------

    def cv_breadcrumb_prefix(self) -> list[BreadcrumbItem]:
        """Items prepended to the trail; default reads CRUD_VIEWS_BREADCRUMB_PREFIX."""
        return [BreadcrumbItem.model_validate(entry) for entry in crud_views_settings.breadcrumb_prefix]

    def cv_breadcrumb_object_label(self, obj) -> str:
        """Label for an object item; override to avoid expensive __str__ implementations."""
        return str(obj)

    @classmethod
    def cv_get_breadcrumb_label(cls, context) -> str:
        """Current-page label; falls back to the short action label when no breadcrumb label is set."""
        if cls.cv_breadcrumb_label_template or cls.cv_breadcrumb_label_template_code:
            return cls.render_snippet(
                cls.cv_viewset.get_meta(context),
                cls.cv_breadcrumb_label_template,
                cls.cv_breadcrumb_label_template_code,
            )
        return cls.cv_get_action_short_label(context=context)

    # -- helpers ----------------------------------------------------------

    @staticmethod
    def cv_breadcrumb_container_key(viewset) -> str | None:
        """The viewset's container view key: "list", falling back to "card", else None."""
        for key in ("list", "card"):
            if viewset.is_view_registered(key):
                return key
        return None

    def _cv_breadcrumb_container_label(self, viewset, context) -> str:
        # the label override lives on the viewset's own container view class, so it
        # also applies when this viewset appears as an ancestor of a child view
        key = self.cv_breadcrumb_container_key(viewset)
        if key is not None:
            label = getattr(viewset.get_view_class(key), "cv_breadcrumb_container_label", None)
            if label:
                return str(label)
        return viewset.get_meta(context)["verbose_name_plural_translate"]

    # -- trail building ---------------------------------------------------

    def _cv_breadcrumb_item(self, item, viewset, key, obj, ancestors) -> BreadcrumbItem:
        """Keep a generated URL only when its exact registered destination allows it."""
        target = viewset.get_view_class(key)
        if (
            _link_access(
                target,
                self.request.user,
                obj,
                ancestors,
                rendering_view=self if target.cv_viewset is self.cv_viewset else None,
            )
            == _LINK_ALLOWED
        ):
            return item
        return BreadcrumbItem(title=item.title)

    def cv_breadcrumb(self) -> Breadcrumb:
        """Cached accessor; the trail is built at most once per view instance/request."""
        if not hasattr(self, "_cv_breadcrumb_cache"):
            self._cv_breadcrumb_cache = self.cv_breadcrumb_get()
        return self._cv_breadcrumb_cache

    def cv_breadcrumb_get(self) -> Breadcrumb:
        obj = getattr(self, "object", None)
        context = self.cv_get_view_context(object=obj)
        viewset = self.cv_viewset
        ancestor_objects = self._cv_breadcrumb_ancestor_objects()
        known = tuple(ancestor for _, ancestor, _ in ancestor_objects)
        items: list[BreadcrumbItem] = []

        # 1. own-view segment, innermost first (reversed at the end)
        if self.cv_object:
            has_detail = viewset.is_view_registered(self.cv_breadcrumb_key_object)
            if has_detail and self.cv_key != self.cv_breadcrumb_key_object:
                # action label (current page) + object item linking to the detail view
                name, _, kwargs = self.cv_get_router_and_args(self.cv_key, obj=obj)
                items.append(
                    BreadcrumbItem(title=self.cv_get_breadcrumb_label(context=context), url_name=name, kwargs=kwargs)
                )
                name, _, kwargs = self.cv_get_router_and_args(self.cv_breadcrumb_key_object, obj=obj)
                items.append(
                    self._cv_breadcrumb_item(
                        BreadcrumbItem(title=self.cv_breadcrumb_object_label(obj), url_name=name, kwargs=kwargs),
                        viewset,
                        self.cv_breadcrumb_key_object,
                        obj,
                        known,
                    )
                )
            elif has_detail:
                # this IS the detail view: object item only
                name, _, kwargs = self.cv_get_router_and_args(self.cv_breadcrumb_key_object, obj=obj)
                items.append(BreadcrumbItem(title=self.cv_breadcrumb_object_label(obj), url_name=name, kwargs=kwargs))
            else:
                # no detail view: action label (current page) + unlinked object item
                name, _, kwargs = self.cv_get_router_and_args(self.cv_key, obj=obj)
                items.append(
                    BreadcrumbItem(title=self.cv_get_breadcrumb_label(context=context), url_name=name, kwargs=kwargs)
                )
                items.append(BreadcrumbItem(title=self.cv_breadcrumb_object_label(obj)))
        else:
            container_key = self.cv_breadcrumb_container_key(viewset)
            if self.cv_key != container_key:
                items.append(BreadcrumbItem(title=self.cv_get_breadcrumb_label(context=context)))

        # container item of this viewset
        container_key = self.cv_breadcrumb_container_key(viewset)
        if container_key is not None:
            name, _, kwargs = self.cv_get_router_and_args(container_key, obj=obj)
            item = BreadcrumbItem(
                title=self._cv_breadcrumb_container_label(viewset, context), url_name=name, kwargs=kwargs
            )
            # The first generated item is the current page. Keep its URL without checking it.
            items.append(self._cv_breadcrumb_item(item, viewset, container_key, None, known) if items else item)

        # 2. ancestor segments
        items.extend(self._cv_breadcrumb_ancestors(context, ancestor_objects))

        items.reverse()
        return Breadcrumb(items=tuple(self.cv_breadcrumb_prefix()) + tuple(items))

    def _cv_breadcrumb_ancestor_objects(self):
        """Gather label objects nearest first, reusing the guard or the scoped label lookup."""
        viewset = self.cv_viewset
        objects = []

        parents = []
        parent = viewset.parent
        while parent is not None:
            parents.append(parent)
            parent = parent.viewset.parent
        if not parents:
            return objects

        # URL kwarg names of the ancestor chain, outermost first
        arg_names = viewset.get_parent_url_args()
        arg_names.reverse()
        cv_raise(
            len(parents) == len(arg_names),
            f"breadcrumb ancestor chain mismatch at {viewset!r}: "
            f"{len(parents)} parents but {len(arg_names)} parent url args",
            CrudViewError,
        )
        arg_values = [self.kwargs[name] for name in arg_names]

        # innermost ancestor first: parents[0] is the immediate parent
        for i, parent in enumerate(parents):
            x = len(parents) - i
            chain_names, chain_values = arg_names[:x], arg_values[:x]
            ancestor_pk = chain_values[-1]

            # scoped fetch: parent.viewset.get_queryset(view) filters by the ancestor's
            # own parent pks from this view's url kwargs, so a tampered pk combination
            # 404s instead of leaking a foreign object's label
            ancestor = _resolved_ancestor(self, parent.viewset.name)
            if ancestor is None:
                try:
                    ancestor = parent.viewset.get_queryset(view=self).get(pk=ancestor_pk)
                except ObjectDoesNotExist as err:
                    raise Http404(f"breadcrumb ancestor {parent.viewset.name}={ancestor_pk!r} not found") from err

            # chain_values is derived element-wise from chain_names (see arg_values above),
            # so both slices are equal-length by construction; strict=True asserts that.
            grand_kwargs = dict(zip(chain_names[:-1], chain_values[:-1], strict=True))
            objects.append((parent, ancestor, grand_kwargs))
        return objects

    def _cv_breadcrumb_ancestors(self, context, ancestor_objects) -> list[BreadcrumbItem]:
        """Items for the gathered ancestor chain, innermost first (caller reverses)."""
        items: list[BreadcrumbItem] = []
        for index, (parent, ancestor, grand_kwargs) in enumerate(ancestor_objects):
            known = tuple(obj for _, obj, _ in ancestor_objects[index + 1 :])

            # ancestor object item, linked to its detail view when registered
            if parent.viewset.is_view_registered(self.cv_breadcrumb_key_object):
                item_kwargs = dict(grand_kwargs)
                item_kwargs[parent.viewset.pk_name] = self.kwargs[parent.get_pk_name()]
                items.append(
                    self._cv_breadcrumb_item(
                        BreadcrumbItem(
                            title=self.cv_breadcrumb_object_label(ancestor),
                            url_name=parent.viewset.get_router_name(self.cv_breadcrumb_key_object),
                            kwargs=item_kwargs,
                        ),
                        parent.viewset,
                        self.cv_breadcrumb_key_object,
                        ancestor,
                        known,
                    )
                )
            else:
                items.append(BreadcrumbItem(title=self.cv_breadcrumb_object_label(ancestor)))

            # ancestor container item (list/card)
            container_key = self.cv_breadcrumb_container_key(parent.viewset)
            if container_key is not None:
                items.append(
                    self._cv_breadcrumb_item(
                        BreadcrumbItem(
                            title=self._cv_breadcrumb_container_label(parent.viewset, context),
                            url_name=parent.viewset.get_router_name(container_key),
                            kwargs=grand_kwargs,
                        ),
                        parent.viewset,
                        container_key,
                        None,
                        known,
                    )
                )
        return items

    # -- django integration ----------------------------------------------

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cv_breadcrumb"] = self.cv_breadcrumb()
        return context
