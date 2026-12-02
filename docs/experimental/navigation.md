# Experimental navigation

Build named site menus and entity trees with `crud_views_experimental.navigation`.
Applications select the data, order, destinations and metadata; the package checks explicit CRUD links and
produces one complete result for HTML and data consumers. This is opt-in and ships experimentally in 1.0.0.
The existing [ViewSet Navigation](../reference/navbar.md), [public link checker](../reference/link_access.md) and destination request
authorization keep their own contracts.

## Enable the app

Install the ordinary `django-crud-views` distribution: the same wheel contains
`crud_views_experimental`. No separate package or dependency extra is needed.
Add the app to `INSTALLED_APPS` to enable its checks, defaults, template tags,
templates and static assets:

<!-- recipe: activation -->
```python
INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "crud_views",
    "crud_views_experimental",
]
```

Append other apps your project needs. Omitting `crud_views_experimental` leaves
core running without experimental checks or defaults. Enabling the app does not
resolve menus or include their assets: both remain explicit per-page choices.
Use `crud_views_experimental.navigation` imports and
`crud_views_experimental/navigation/` template/static override paths. These
direct replacement paths have no compatibility aliases. See the
[Experimental overview](index.md) for the minor-release migration and patch
compatibility policy.

## Declarations and results

All constructors below use keyword arguments. Public imports come from `crud_views_experimental.navigation`.

| Record | Fields and defaults |
| --- | --- |
| `Navigation` | Required `items`; `viewset=None`, `hide_denied_branches=False`, `template="crud_views_experimental/navigation/navbar.html"`, `node_content_template="crud_views_experimental/navigation/node_content.html"`, `label=None` |
| `NavNode` | Required `id`; `label=None`, `icon=None`, `viewset=None`, `key=None`, `obj=None`, `known_ancestors=()`, `url_name=None`, `url_args=()`, `url_kwargs=None`, `url=None`, `permission=None`, `children=()`, `metadata_hook=None`, arbitrary `**node_attrs` |
| `NavigationContext` | Required real `request`; `view=None`, `root=None`, `known_ancestors=()` |
| `ResolvedNavigation` | `name`, `label`, `nodes`, `template`, `node_content_template`, `diagnostics` |
| `ResolvedNode` | `id`, `label`, `icon`, `url`, `active`, `active_ancestor`, `current_page`, `metadata`, `children` |

`items` and `children` accept finite iterables of `NavNode` or synchronous `provider(context)` callables.
Every explicit resolution builds the whole tree. Use reusable sequences or providers returning fresh iterables;
a consumed generator is not cached or rewound. IDs are nonempty strings, unique within a built navigation,
including evaluated nodes that are subsequently omitted. Stable IDs are application identifiers, not active-state keys.

`declaration.resolve(context, name="navigation")` returns a `ResolvedNavigation`.
`result.to_data()` returns a fresh list of recursively copied node dictionaries with the nine fields above.
It excludes source models, QuerySets, callables, the current view and diagnostics.
`result.render(context=None, template=None, instance_id=None)` renders that same result. These render arguments
are keyword-only. Neither consumer reruns providers, access checks or metadata hooks. Calling resolve again
does fresh work; there is no implicit request or cross-request tree cache.

An explicit/lazy `label` names the navigation landmark. Otherwise an owner context uses the translated
`Navigation for %(object)s`; an unscoped context uses the resolution name. Node labels default to `str(obj)`
for CRUD object targets or the ViewSet plural label for collections. Ordinary URLs and groups need explicit
labels. `icon=None` inherits the ViewSet header icon; `icon=""` suppresses it.

## A static menu and one reusable result

The caller supplies `request`, including its real `user`. This recipe resolves once:

<!-- recipe: static-menu -->
```python
from crud_views_experimental.navigation import Navigation, NavigationContext, NavNode

menu = Navigation(
    label="Support",
    items=[
        NavNode(id="help", label="Help", url="/help/"),
        NavNode(
            id="guides",
            label="Guides",
            children=[
                NavNode(id="manual", label="Manual", url="https://example.com/manual/"),
            ],
        ),
    ],
)
result = menu.resolve(NavigationContext(request=request), name="support")
payload = result.to_data()
```

Pass `result` and `payload` into the normal template context:

<!-- recipe: saved-result -->
```django
{% load crud_views_experimental_navigation %}
{% render_navigation result %}
{{ payload|json_script:"support-navigation-data" }}
```

Read passive JSON using `JSON.parse(document.getElementById("support-navigation-data").textContent)`.
Use `textContent` for application labels. Do not mark metadata safe or concatenate it into HTML.
The result is a detached snapshot of retained nodes; there is no browser branch-loading endpoint.

## Explicit destinations and authorization

Choose exactly one form per node:

| Form | Inputs |
| --- | --- |
| CRUD | Registered ViewSet name/instance plus registered `key`; `obj` exactly when the target requires one; `known_ancestors` nearest first; optional explicit `url_kwargs` |
| Named Django URL | `url_name` with either `url_args` or `url_kwargs`; optional Django `permission` |
| Literal | Root-relative local path or absolute HTTP(S) `url`; optional Django `permission` |
| Group | No destination, with children and an explicit label |

CRUD targets must be exact registrations in their own ViewSet and support GET. The selected key is retained,
including the existing list-to-card alias; denied update never becomes detail. Each selected CRUD node calls
`check_link_access(target, request.user, obj=..., known_ancestors=...)`. Its parent → own permission → state
order and Guardian grant reuse remain unchanged. The checker receives no rendering-view argument.
Ordinary URL permissions use `request.user.has_perm`; otherwise their inclusion belongs to the application.
The package does not infer a CRUD target or authorization from an arbitrary URL.

Supply the target object's PK and nearest-first ancestors explicitly. Navigation nesting is presentation,
not route ancestry. Reversal uses target extra kwargs and explicit `url_kwargs`, with supplied object/ancestor
coordinates authoritative. Conflicting coordinates raise; missing immediate parents follow the checker's
denial, and missing higher coordinates for an otherwise allowed link raise. No relationship is loaded to fill
a route, and unrelated request kwargs are not used as a fallback.

**An allowed link does not authorize a request.** It does not prove queryset visibility, parent membership,
middleware admission or request success. Destination views keep their normal request gates. The anonymous
Guardian top-level-list exception remains: a visible list link can still lead to login. See the complete
[checker limits](../reference/link_access.md#limits-and-custom-callers), including parent-only cases and reached database gates.

By default, a denied parent with retained children becomes a URL-free group; denied leaves and empty groups
disappear. `hide_denied_branches=True` prunes the entire denied branch without running child providers or hooks.
Both HTML and export receive that same filtered result. Selected source aggregates are not recalculated.

Malformed destinations, duplicate IDs, cycles and unsupported metadata raise `ImproperlyConfigured` with
navigation/node context. Provider/hook exceptions and `NoReverseMatch` propagate; errors are not permission
denials. Protocol-relative URLs, executable schemes, backslashes and control characters are rejected.
System checks `experimental_navigation.E001`–`E005` inspect declaration shape, targets, attachment, templates
and diagnostics. They do not execute providers/hooks, consume QuerySets or import dotted declarations.

## Application-owned providers and metadata

For example, an application with Customer fields `tenant_id`, `account_manager_id` and `name` can select its
manager's five customers before making nodes. The application supplies a trusted `request.tenant` and owns
authorization of that tenant. This fragment runs in the application after Django setup:

```python
def manager_customers(context):
    from .models import Customer

    customers = Customer.objects.filter(
        tenant_id=context.request.tenant.pk,
        account_manager_id=context.request.user.pk,
    ).order_by("name", "pk")[:5]
    return [
        NavNode(id=f"customer:{customer.pk}", viewset="customer", key="detail", obj=customer) for customer in customers
    ]


main = Navigation(
    items=[
        NavNode(id="customers", label="My customers", children=manager_customers),
    ]
)
# Navigation(items=manager_customers) uses the identical whole-tree provider contract.
```

Batch joins/prefetches across the whole tree when appropriate. There are no built-in `groups` or `non_empty`
selection options and no query-per-node requirement. Business completion and choice of detail/update/custom
destination remain in the provider; other actions stay on the destination page.

Extra node keywords become `metadata`. `metadata_hook(context, source_node)` returns a mapping whose values
shallowly override those keywords. Hooks run once only for retained nodes, after child filtering. Supported
values are null, booleans, integers, finite floats, strings, lists and dictionaries with string keys, recursively.
Tuples, model objects, QuerySets, dates, lazy metadata values, callables, non-finite numbers and cycles are rejected.
Labels/icons and metadata strings lose upstream HTML-safe trust. Rendering escapes them normally.

<!-- recipe: dynamic-metadata -->
```python
events = []


def metadata(context, node):
    events.append("hook")
    return {"completed": True, "caption": "<ready>"}


def children(context):
    events.append("children")
    return [NavNode(id="answer", label="Answer", url="/answer/", completed=False, metadata_hook=metadata)]


dynamic = Navigation(items=[NavNode(id="answers", label="Answers", children=children)])
tree = dynamic.resolve(NavigationContext(request=request), name="answers")
data = tree.to_data()
html = tree.render()
assert events == ["children", "hook"]
assert data[0]["children"][0]["metadata"]["completed"] is True
```

## Registration and settings startup

`register_navigation(name, declaration)` installs an app/theme default. Re-registering the same object is
harmless; a different object under that name is an error. `get_navigation(name)` selects a declaration without
building it. `resolve_navigation(name, context)` selects and builds a fresh result.

`CRUD_VIEWS_NAVS` is a raw Django setting, read at each lookup. Each entry replaces a **whole name**, with no
tree merge or mutation. Values are `Navigation` objects or dotted paths to them. Only the requested dotted
value is imported; unused names do no import/provider/access/hook work. Restoring settings restores the default:

<!-- recipe: name-override -->
```python
from django.test import override_settings
from crud_views_experimental.navigation import get_navigation, register_navigation

register_navigation("support", menu)
replacement = Navigation(items=[NavNode(id="contact", label="Contact", url="/contact/")])
with override_settings(CRUD_VIEWS_NAVS={"support": replacement}):
    assert get_navigation("support") is replacement
assert get_navigation("support") is menu
```

Public records, functions and `CrudViewNavigationMixin` can be imported before settings configuration.
Construction/registration does not read settings, coerce lazy labels or look up ViewSets. Use string ViewSet
names and import-safe callable definitions in settings. Lookup/resolve/render/export belong **after
`django.setup()`**; CRUD resolution also requires URL registration. The library cannot make an application's
eager model/ViewSet imports safe. Operational calls during settings evaluation are unsupported.

This direct declaration is legal near the beginning of `settings.py`, before its remaining assignments.
The example URLconf registers a `users` ViewSet with a plain GET list view; production projects choose their
own permission-enforcing destination. `CALLS` is only instrumentation to illustrate deferred work:

<!-- recipe: direct-settings -->
```python
INSTALLED_APPS = ["django.contrib.contenttypes", "django.contrib.auth", "crud_views", "crud_views_experimental"]
from crud_views_experimental.navigation import Navigation, NavNode

CALLS = []


def user_metadata(context, node):
    CALLS.append("hook")
    return {"source": "direct"}


def users(context):
    from django.contrib.auth.models import User

    CALLS.append("provider")
    return [
        NavNode(
            id="users",
            label=str(User._meta.verbose_name_plural),
            viewset="users",
            key="list",
            metadata_hook=user_metadata,
        )
    ]


CRUD_VIEWS_NAVS = {
    "main": Navigation(
        items=[
            NavNode(id="directory", label="Directory", children=users),
        ]
    )
}
# Remaining project settings follow this declaration.
CRUD_VIEWS_MANAGE_GROUP = "navigation-docs-final-setting"
```

Alternatively put only dotted paths in settings:

<!-- recipe: dotted-settings -->
```python
INSTALLED_APPS = ["django.contrib.contenttypes", "django.contrib.auth", "crud_views", "crud_views_experimental"]
CRUD_VIEWS_NAVS = {
    "main": "site_navigation.main",
    "unused": "unused_navigation.main",
}
CRUD_VIEWS_MANAGE_GROUP = "navigation-docs-final-setting"
```

The lazily requested app module may import models once setup has completed:

<!-- recipe: dotted-declaration -->
```python
# site_navigation.py
from django.contrib.auth.models import User
from crud_views_experimental.navigation import Navigation, NavNode

CALLS = []


def users(context):
    CALLS.append("provider")
    return [NavNode(id="users", label=str(User._meta.verbose_name_plural), viewset="users", key="list")]


main = Navigation(items=users)
```

An app/theme can instead register its default in `AppConfig.ready()`:

```python
def ready(self):
    from crud_views_experimental.navigation import register_navigation
    from .navigation import main

    register_navigation("main", main)
```

Registration does not run providers, hooks, access checks or dotted targets. Importing `.navigation` remains
application-owned: keep its module body declarative. Constructing a QuerySet does not evaluate it, but a
fresh provider is preferable to a consumed iterable for repeatable builds.

## Attach to an owner and its descendants

Use the mixin before the concrete view class:

```python
from crud_views_experimental.navigation import CrudViewNavigationMixin
from crud_views.lib.views import DetailViewPermissionRequired
from .navigation import questionnaire_navigation
from .viewsets import cv_question_answer


class QuestionDetail(CrudViewNavigationMixin, DetailViewPermissionRequired):
    cv_viewset = cv_question_answer
    cv_navigations = {"questionnaire": questionnaire_navigation, "main": "main"}
```

`cv_navigations` maps local names to direct declarations or registry-name strings. Direct declarations remain
direct; a global setting with the same local name does not override them. `get_context_data()` exposes that
mapping without resolving it. `view.cv_get_navigation_context(name)` returns the real request/view, owner
`root` and nearest-first higher ancestors; `view.cv_resolve_navigation(name)` builds it explicitly.
On an owner's object view the root is `view.object`; on descendants it is the already guard-resolved owner.
A missing owner, an owner collection attachment or a view outside that ancestry is an error. No lookup is
performed to recover a missing root. Off-page callers supply `NavigationContext(request=request, root=owner,
known_ancestors=higher)` explicitly to the named resolver, or call a direct declaration with that context.

The template tag uses a matching local attachment first, otherwise global lookup:

```django
{% load crud_views_experimental_navigation %}
{% resolve_navigation "main" as main %}
{% render_navigation main %}
{% resolve_navigation "questionnaire" as tree %}
{% render_navigation tree %}
{{ tree.to_data|json_script:"questionnaire-navigation-data" }}
```

`resolve_navigation name root=owner view=off_page as tree` supports explicit global/off-page use; set
`off_page=None` to omit the current view. An attached local name uses its view's context method. The module-level
and tag name is `resolve_navigation`; the view methods retain their `cv_` prefix. Resolve each desired menu once;
unused attachments stay inert. Multiple renders use independent DOM IDs unless a caller supplies `instance_id`,
whose uniqueness is then the caller's responsibility.

## Current entity, section and exact page

| Flag | Meaning |
| --- | --- |
| `active` | Same current CRUD object entity across detail/update/custom actions; or an exact ordinary URL |
| `active_ancestor` | A retained containing path or a collection section on its own or nested descendant pages |
| `current_page` | Exact destination route/arguments, or exact local-literal path |

ORM identity uses the **declared ViewSet's concrete model**, compatible saved objects' equal supplied PKs,
database aliases and complete ordered declared ancestry. Each ancestor slot uses its own declared ViewSet's
same rule. Python-instance identity and the instance's concrete model are not the comparison rule: a saved Car
and its saved Vehicle base row match under a Vehicle ViewSet. A narrowed Car ViewSet excludes a Vehicle base
or Truck sibling. Distinct aliases, including primary/replica reads, remain distinct. Resource identity uses
the concrete Resource type and PK, with declared scope; it does not require ORM state. Non-object pages and
unsaved ORM objects, including preassigned UUIDs, never select an object node.

For this executable recipe, `vehicle_viewset` is a registered Vehicle ViewSet with detail/update GET views,
`car` and `vehicle_base` are already fetched saved representations of the same row, and `user` is supplied by
the caller. Prepare those fixtures before measuring the recipe; the identity comparison itself needs no SQL:

<!-- recipe: saved-identity -->
```python
from copy import copy
from django.test import RequestFactory
from django.urls import resolve, reverse

request = RequestFactory().get(reverse(vehicle_viewset.get_router_name("update"), kwargs={"pk": car.pk}))
request.user = user
request.resolver_match = resolve(request.path_info)
view = vehicle_viewset.get_view_class("update")()
view.setup(request, pk=car.pk)
view.object = car
replica = copy(vehicle_base)
replica._state.db = "replica"  # Identity input only; no replica query is made.
identity_menu = Navigation(
    items=[
        NavNode(id="same-row", viewset=vehicle_viewset, key="detail", obj=vehicle_base),
        NavNode(id="other-alias", viewset=vehicle_viewset, key="detail", obj=replica),
    ]
)
identity_result = identity_menu.resolve(NavigationContext(request=request, view=view))
assert identity_result.nodes[0].active and not identity_result.nodes[0].current_page
assert not identity_result.nodes[1].active
```

This example uses plain top-level destinations; permission-enforcing gates may have separate database rules
and queries. Identity performs no polymorphic discovery, inheritance-PK translation, ContentType/relationship
loading or inference of missing scope. Independent URL mounts with identical ViewSet/object/ancestry are not
distinct entity scopes. Incomplete scope cannot establish a collection or entity match.

Named ordinary URLs compare namespace-qualified route and normalized arguments. Local literals compare
`request.path_info` exactly, excluding query/fragment; external URLs never become active. There is no prefix
section matching. Missing or `None` `request.resolver_match` is supported: named-route flags stay false even
when its path equals the named destination. No current-path resolve or synthetic authorization fills the gap.
Exact local-literal matching and explicitly supplied CRUD entity/section matching remain independent:

<!-- recipe: missing-resolver -->
```python
from django.test import RequestFactory
from django.urls import reverse

# help_url_name is a registered ordinary Django route supplied by this application.
request = RequestFactory().get(reverse(help_url_name))
request.user = user
request.resolver_match = None
ordinary = Navigation(
    items=[
        NavNode(id="named", label="Help", url_name=help_url_name),
        NavNode(id="literal", label="Help", url=request.path_info),
    ]
).resolve(NavigationContext(request=request))
assert not ordinary.nodes[0].active and not ordinary.nodes[0].current_page
assert ordinary.nodes[1].active and ordinary.nodes[1].current_page
```

## Query diagnostics

`CRUD_VIEWS_NAVIGATION_DIAGNOSTICS` is read raw at each build/render/export operation. Absent or `None` means
`log` with `DEBUG=True`, `off` otherwise. Explicit values work under either DEBUG value:

| Mode | Output |
| --- | --- |
| `off` | No collector or connection wrappers |
| `log` | Count-only INFO JSON to `crud_views.experimental.navigation` |
| `comment` | Safe HTML comment on nonempty render output |
| `both` | Logging and render comments |

`result.diagnostics` retains the latest record per measured operation: `name`, `operation`, total `queries`
and `databases` counts by alias. An absent build record means unmeasured, not zero. Render comments distinguish
the current render count from `original_build_queries` (null when unmeasured). Empty retained results render
exactly `""` in every mode: no landmark and no diagnostic comment; requested logging remains available.
Logs/comments contain counts, never SQL or parameters. The library installs no handler. Log delivery follows
application logging configuration; the working example explicitly enables `log` mode and configures both
logger and console handler at INFO, including when its DEBUG setting is disabled:

<!-- recipe: logging -->
```python
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "navigation_console": {"class": "logging.StreamHandler", "level": "INFO"},
    },
    "loggers": {
        "crud_views.experimental.navigation": {
            "handlers": ["navigation_console"],
            "level": "INFO",
            "propagate": False,
        },
    },
}
```

Measurements cover synchronous work inside each operation, including lazy providers, labels, access and hooks;
custom template queries belong to render. Earlier owner/query work is outside the measurement. Nested scopes
overlap and are not additive whole-request totals. Async/cross-thread attribution is unsupported.

The example's provider tests measured two SELECTs for nonempty page sets through 12 pages/144 questions,
and one SELECT when no pages exist. The previously fetched owner costs one separate SELECT; metadata hooks,
export and relationship work solely for reversal measured zero. Controlled cold complete builds measured
5 queries for no pages, 8 for an empty page, and 10 for nonempty questions, including permission vocabulary,
user grants and ContentType work; warmed builds measured the provider's one/two queries.
Separate Guardian tests measured first builds at 6 cold/4 warm queries, including two deliberately querying
metadata hooks; a fresh resolution on the same actor measured only those two hook queries while rechecking
destinations. Reusing the saved result for stock rendering/export measured zero. These are fixture observations,
not constant total-query or HTTP-request guarantees. Application hooks and templates can add work per node.

## Explicit root and real current view

A flat question URL contains only the answer PK, but its tree can still describe the owning questionnaire.
Call the existing declaration directly with `NavigationContext(request=self.request, view=self, root=root)`.
The explicit `root` selects the source scope; the real current `view` preserves route-family choice and
current-question identity. Supplying a root grants no permissions and does not make an unrelated flat ViewSet
an attached descendant. Named resolution, mixin attachment and the `resolve_navigation` template tag still
validate the declared owner ancestry. Do not attach the owner declaration to the flat ViewSet or replace the
real view with a synthetic owner view to bypass that validation.

For example, after defining the top-level `cv_flat_question_answer` ViewSet for `QuestionAnswer`, use an
independent permission-required detail view. Import your existing `questionnaire_navigation` declaration from
your application. This fragment uses the demo's shared template, whose `navigation_demo_flat` branch consumes
the supplied `tree` and omits the nested owner NavBar:

<!-- recipe: explicit-root-current-view -->
```python
from django.utils.translation import gettext_lazy as _

from crud_views_experimental.navigation import NavigationContext
from crud_views_object_detail.lib import ObjectDetailViewPermissionRequired


class FlatQuestionAnswerDetailView(ObjectDetailViewPermissionRequired):
    cv_viewset = cv_flat_question_answer
    cv_extends_template = "navigation_demo/crud_base.html"
    cv_property_display = [{"title": _("Question answer"), "properties": ["id", "question", "answer", "is_answered"]}]

    def get_queryset(self):
        return super().get_queryset().select_related("question", "page_answer__questionnaire_answer")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["navigation_demo_flat"] = True
        if self.request.user.has_perms(("navigation_demo.view_questionnaireanswer", "navigation_demo.view_pageanswer")):
            root = self.object.page_answer.questionnaire_answer
            context["tree"] = questionnaire_navigation.resolve(
                NavigationContext(request=self.request, view=self, root=root), name="questionnaire"
            )
        return context
```

Reuse that saved result for rendering and passive export; neither operation rebuilds it. The shared demo
template also takes the flat owner heading's label and optional link from the filtered `tree.nodes.0`.
Do not resolve the attached name again in the flat template or reconstruct a denied destination for the heading.

<!-- recipe: explicit-root-saved-result -->
```django
{% load crud_views_experimental_navigation %}
{% if tree %}
    {% render_navigation tree %}
    {{ tree.to_data|json_script:"questionnaire-navigation-data" }}
{% endif %}
```

The shared provider reads `current_viewset = getattr(context.view, "cv_viewset", None)` once and selects flat
question destinations when `getattr(current_viewset, "name", None) == "flat_question_answer"`. This safely
accepts `view=None` for existing off-page consumers, using nested targets without inventing a current view.
Keep the same question IDs, ordering and metadata; change only the question destination and its coordinates:

| Target | ViewSet and key | `known_ancestors` |
| --- | --- | --- |
| Flat question, answered or unanswered | `flat_question_answer`, `detail` | `()` |
| Nested answered question | `question_answer`, `detail` | `(page, root)` |
| Nested unanswered question | `question_answer`, `update` | `(page, root)` |
| Page, unchanged on both routes | `page_answer`, `detail` | `(root,)` |
| Questionnaire, unchanged on both routes | `questionnaire_answer`, `detail` | `()` |

The node's `obj` is the actual destination object. Ancestors are nearest first: page, then questionnaire for a
nested question. An explicit navigation root is not automatically a route ancestor for a flat target. There are
no flat write routes. A nested unanswered update link still requires the editor's destination grant.

Keep these three authorization boundaries distinct:

1. Ordinary question request admission: the permission-required view checks the question-view grant and its
   queryset controls which answer can be loaded. A reader without question permission receives the usual denial.
2. Application source authorization: before executing the provider, require both questionnaire and page view
   grants. The provider reads owner-wide rows, titles and counts before destination filtering. Applications with
   tenant or object restrictions must also scope and authorize those source rows; a model grant alone does not
   establish tenant membership. A question-only reader sees question detail alone, with no owner heading/link,
   relationship field, tree, progress counts or exported tree data.
3. Resolver destination checks: the existing `check_link_access` filters selected nodes using their explicit
   objects and ancestors. A denied destination is not restored by the heading or export. These checks do not
   authorize the provider's source data, and an allowed link still does not guarantee request admission.

## Questionnaire answer example

!!! example "Try it live"
    Open **Experimental → Experimental Navigation** in the example catalogue, or
    [try the questionnaire answer navigation](https://django-crud-views-demo.onrender.com/experimental-navigation/questionnaire_answer/).
    Alice can edit answers; Bob has read access. See the [demo accounts](../getting_started/demo.md).

To compare the route families with the recipe above:

1. Open Experimental → Experimental Navigation and select a questionnaire answer from the list.
2. Select an answered question in its tree to open nested detail. The owner heading, four-section NavBar and
   current question identify the questionnaire you entered.
3. In the explanatory section below the question details, select **Open flat detail**. This checked link opens
   the same answer using only its primary key; it is separate from the Edit/Help action toolbar. The section
   appears only on nested question detail when the flat target allows access, never on Help, Review or flat detail.
4. On each route, follow an answered sibling in the tree. Nested question links keep their owner/page coordinates;
   flat question links stay flat. Both show the same questionnaire and exactly one current question. Page and
   questionnaire destinations remain unchanged.

The standard [owner NavBar](../reference/navbar.md) stays anchored to the same
`QuestionnaireAnswer` on owner and nested page/question routes. Its ordered sections are:

1. **Detail** — the root answer's detail page.
2. **Preview** — a read-only question-and-answer readout of saved answers grouped
   by page, in questionnaire/page order. Blank answers say **Not answered**.
   Preview remains useful before completion; saved text is independent of the
   question's completion flag.
3. **Workflow** — an explicitly illustrative page, without real transitions.
4. **History** — an illustrative page whose changes are labelled as samples,
   without persisted audit history.

Each section opens a destination for that same owner. **Edit** belongs to the
current object's context toolbar: on a question page it edits that question,
not the owning answer. On a question edit page the tree identifies the question
and none of the four owner sections is selected. Read-only users see only
permitted navigation and actions. The actual custom **Review** routes remain
separate examples; Review is not an owner section.

Each `PageAnswer` and `QuestionAnswer` has its own nested, read-only **Help** URL.
Its context-toolbar button opens a [modal](../reference/modals.md) headed
**Help for ‹page title or question label›**. Both instance types share one FAQ
body. Modal and direct Help requests enforce the target's view permission and
the complete parent chain; wrong-parent or unauthorized requests disclose
neither the object nor its heading. A direct Help URL renders a readable full
page. Opening and closing Help from an edit page preserves the edit URL and
unsaved answer; the edit view remains a regular form.

`examples/bootstrap5/navigation_demo/` contains separate definitions and concrete
QuestionnaireAnswer → PageAnswer → QuestionAnswer instances, real detail/update
and separate Review routes, forms, migration and repeatable seed. Its provider
joins definitions and prefetches all questions once. On nested routes, answered questions link to
detail, unanswered questions to update. Empty pages/owners are incomplete by
application choice. Metadata `answered`, `total`, `completed` and root
`page_count` describe selected source rows before access filtering; `page_count`
distinguishes truly absent pages from pages whose destinations were denied
without another query.

The questionnaire-only template places a shared root-instance header above a
left tree and the ordinary Bootstrap content card on the right. Authorized flat detail keeps this shared
heading and tree/detail presentation but omits the owner NavBar. Question-only flat detail has just the
question card, without an empty sidebar or owner presentation. Progress uses
the already-resolved tree metadata. On narrow screens a Bootstrap toggle reveals
the navigation; without JavaScript it stays expanded. Small unboxed chevrons
retain 40px targets and visible keyboard focus. These layout and color rules
belong to the example stylesheet; the shared CRUD shell and stock library
renderer keep their existing responsibilities.

The global named `main` menu uses the single feature catalogue. Its top-level
Experimental group uses Bootstrap active text without an underline while
containing the current page, including when its dropdown is closed. Containment
keeps hidden **Current section** text without claiming `aria-current="page"`;
the shared section class also gives containing dropdown links Bootstrap's
`dropdown-item active` appearance when opened. Language and CSRF-protected
authentication controls stay in the ordinary navbar shell.

One saved questionnaire result supplies HTML and passive `json_script` data;
the optional export panel reads text without fetch or `innerHTML`. This example
is independent of the existing formsets questionnaire demo.

The questionnaire-answer overview uses the standard `ListViewTableMixin` and
`Table` with ID/title columns, sortable headers, pagination and ordinary row
actions. The title link retains a target access check; denied detail
destinations remain plain text. Selecting an answer opens the shared-header
split layout described above.

## Supported bounds

Use synchronous finite trees, explicit registered GET targets and supplied route coordinates. POST-only
navigation targets, missing required owners/coordinates, ambiguous M2M or inferred relationships, general
polymorphic discovery, inheritance-PK translation, independent identical URL-mount scopes, async providers,
automatic tree/decision caches and deferred child loading are unsupported. There is no bundled JS tree library,
standard badge/completion engine or per-node CRUD action collection. Templates and application providers remain
the extension points. The existing stable NavBar is available independently.

## Experimental compatibility

This opt-in experiment ships in 1.0.0 outside the stable compatibility contract. **Minor releases may make
experimental breaking API changes with changelog and migration guidance; patch releases preserve compatibility.**
Promotion to stable requires a separate explicit maintainer decision. Neither documentation, registration in
the shared class table nor inclusion in a 1.0.0 distribution automatically graduates it. A Python namespace
alone cannot classify settings, tags or theme surfaces; the exception explicitly includes all of these:

| Surface | Experimental contract |
| --- | --- |
| Python declarations and results | `Navigation`, `NavNode`, `NavigationContext`, `ResolvedNavigation`, `ResolvedNode`; their fields and resolve/render/export behavior |
| Python integration | `register_navigation`, `get_navigation`, `resolve_navigation`, `CrudViewNavigationMixin`, `cv_navigations`, `cv_get_navigation_context`, `cv_resolve_navigation` |
| Settings | Raw call-time `CRUD_VIEWS_NAVS` and `CRUD_VIEWS_NAVIGATION_DIAGNOSTICS` |
| Template tags | `resolve_navigation` and `render_navigation` in `crud_views_experimental_navigation` |
| Templates and contexts | Four `crud_views_experimental/navigation/*.html` paths and the documented [render context](../reference/theme.md#templates-and-render-context) |
| Class slots | Exactly 18 `experimental-navigation-top:*` / `experimental-navigation-tree:*` keys in the [finite table](../reference/theme.md#finite-class-slots) |
| Static assets | `crud_views_experimental/navigation/tree.js` and `crud_views_experimental/navigation/navigation.css` |
| JavaScript API and DOM markers | `cv.experimentalNavigation.init` and the [five experimental markers](../reference/javascript.md#experimental-navigation) |
| System-check IDs | `experimental_navigation.E001` through `experimental_navigation.E005` |

The [stability inventory](../development/stability.md) governs classification alongside this explicit exception;
the [settings](../reference/settings.md#experimental-navigation-settings), [buttons](../reference/buttons.md#experimental-navigation-defaults),
[theme](../reference/theme.md#experimental-navigation-overrides) and [JavaScript](../reference/javascript.md#experimental-navigation)
references identify their experimental entries separately. Stable `NavBar`, `check_link_access`, shared adapters
and request gates retain their own promises. See [adoption and migration](../migrating-1.0.md#experimental-navigation-adoption).
This reference describes the implemented contract; it does not certify every runtime/theme combination.
