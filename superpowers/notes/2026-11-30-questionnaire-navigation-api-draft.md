# Questionnaire navigation: usage draft for the stage 5 discussion

Status: **reviewed usage sketch, not implemented API or an approved implementation plan**.
The maintainer requested this example while discussing the stage 5 navigation issue. Keep it with the eventual
issue and GSD handover. After reading it, the maintainer approved supplying the target object and its ancestors
explicitly on each node. Exact new names and integration signatures are delegated to the GSD planner, within the
approved behavior; the example does not freeze their spelling.

Included in [issue #423 and its GSD handover](https://github.com/jacob-consulting/django-crud-views/issues/423).

The runnable example belongs in `examples/bootstrap5`. The maintainer additionally approved migrating the example
project's grouped top-menu links to a named `main` navigation using the same feature, fed by the existing feature
catalogue. Questionnaire pages will show `main` and the scoped questionnaire tree together; the navbar shell,
language selector and login/logout controls remain ordinary application templates.

Related: [navigation exploration](2026-11-02-navigation-concept-exploration.md),
[shared link-access design](../specs/2026-11-23-link-access-check-design.md),
[stage 5 design and handover](../specs/2026-11-30-experimental-navigation-design.md),
[current link-access API](../../docs/reference/link_access.md), and
[current ViewSet Navigation](../../docs/reference/navbar.md).

## Illustrative application model

Use concrete answer instances for the tree:

```text
QuestionnaireAnswer
  PageAnswer
    QuestionAnswer
```

`PageAnswer` here means the page instance belonging to this particular questionnaire answer, rather than a reusable
page definition. These illustrative application models and field names are not additions to django-crud-views:

| Model | Fields used by this example |
| --- | --- |
| `QuestionnaireAnswer` | `pk`, scalar `title` |
| `PageAnswer` | `pk`, FK `questionnaire_answer`, FK `page`, reverse relation `question_answers` |
| Page definition | scalar `title`, `position` |
| `QuestionAnswer` | `pk`, FK `page_answer`, FK `question`, boolean `is_answered` |
| Question definition | scalar `label`, `position` |

Existing application ViewSets are registered as `questionnaire_answer`, `page_answer`, and `question_answer`.
Their declared nesting is QuestionnaireAnswer -> PageAnswer -> QuestionAnswer, with parent attributes
`questionnaire_answer` and `page_answer` respectively. Each has ordinary detail and update views; additional
custom views are possible. The example needs no delete view. The questionnaire is a top-level ViewSet here.

The example assumes the builder may show the selected pages, question labels and their completion counts to the
current user. Projects own any narrower queryset scope, including tenant and role filtering. The resolver's link
checks do not replace that data selection or the destination's request authorization.

## Build the complete tree

Proposed node fields distinguish the destination (`viewset`, `key`), its object and known ancestors from arbitrary
metadata keywords. `id` is a stable identifier within this navigation; it does not change when the destination
changes from update to detail. `known_ancestors` follows the existing link-access convention, nearest first.

```python
# questionnaires/navigation.py -- illustrative future API
from django.db.models import Prefetch

from crud_views.experimental.navigation import Navigation, NavNode

from .models import PageAnswer, QuestionAnswer


def question_metadata(context, node):
    # The hook receives the source node and can use context.request when needed.
    # This scalar was loaded by the builder; reading it performs no query.
    return {"completed": bool(node.obj.is_answered)}


def build_questionnaire_tree(context):
    root = context.root  # The loaded QuestionnaireAnswer, even on a question page.

    pages = (
        PageAnswer.objects.filter(questionnaire_answer_id=root.pk)
        .select_related("page")
        .order_by("page__position", "pk")
        .prefetch_related(
            Prefetch(
                "question_answers",
                queryset=QuestionAnswer.objects.select_related("question").order_by(
                    "question__position", "pk"
                ),
                to_attr="navigation_questions",
            )
        )
    )

    page_nodes = []
    total_questions = 0
    total_answered = 0

    for page in pages:
        questions = page.navigation_questions  # An already-prefetched list.
        answered = sum(bool(answer.is_answered) for answer in questions)
        total_questions += len(questions)
        total_answered += answered

        question_nodes = [
            NavNode(
                id=f"question-answer:{answer.pk}",
                label=answer.question.label,
                viewset="question_answer",
                key="detail" if answer.is_answered else "update",
                obj=answer,
                known_ancestors=(page, root),
                completed=False,  # Metadata default, overridden by the hook.
                metadata_hook=question_metadata,
            )
            for answer in questions
        ]

        page_nodes.append(
            NavNode(
                id=f"page-answer:{page.pk}",
                label=page.page.title,
                viewset="page_answer",
                key="detail",
                obj=page,
                known_ancestors=(root,),
                children=question_nodes,
                answered=answered,
                total=len(questions),
                completed=bool(questions) and answered == len(questions),
            )
        )

    return [
        NavNode(
            id=f"questionnaire-answer:{root.pk}",
            label=root.title,
            viewset="questionnaire_answer",
            key="detail",
            obj=root,
            children=page_nodes,
            answered=total_answered,
            total=total_questions,
            completed=total_questions > 0 and total_answered == total_questions,
        )
    ]


questionnaire_navigation = Navigation(
    viewset="questionnaire_answer",  # Scope owner, following the NavBar precedent.
    items=build_questionnaire_tree,
    hide_denied_branches=False,
    template="crud_views/experimental/navigation/tree.html",
    node_content_template="questionnaires/navigation/node_content.html",
)
```

`answered`, `total` and `completed` are ordinary `**node_attrs`, collected into `metadata`. They have no
navigation-specific business meaning. The optional hook's mapping overrides matching supplied attributes.
The shared resolver still checks every selected CRUD destination; choosing `key="update"` does not grant access.

Two application choices in this draft are illustrative, not package rules:

- Answered questions select detail; unanswered questions select update. Closed/reopened states and other conditions
  belong in this application's selection code. This example does not settle what "closed" permits.
- An empty page or questionnaire is not marked complete. The project may choose a different definition.

The completion counts describe the builder's selected source objects. They are not recalculated after destination
visibility filtering. If the project wants a different aggregate, it computes that aggregate in its own code.

For a nonempty page queryset this builder normally needs two SELECTs: pages joined to their definitions, then all
question answers joined to their definitions. An empty page queryset needs only the page SELECT. The root is already
loaded. These are expected provider costs, not measured receipts or a promise about total navigation/request cost:
permission checks, other hooks, custom templates and prior request work have their own costs. No per-page relation
lookup, `.count()` or `.exists()` is needed inside this loop.

## Use the same scope on descendant views

The proposed attachment follows the existing `NavBar` owner rule, while allowing multiple named navigations:

```python
# questionnaires/views.py -- illustrative future integration
from crud_views.experimental.navigation import CrudViewNavigationMixin
from crud_views.lib.views import DetailViewPermissionRequired, UpdateViewPermissionRequired

from .forms import QuestionAnswerForm
from .navigation import questionnaire_navigation
from .viewsets import cv_page_answer, cv_question_answer


class QuestionnaireNavigationMixin(CrudViewNavigationMixin):
    cv_navigations = {"questionnaire": questionnaire_navigation}


class PageAnswerDetail(QuestionnaireNavigationMixin, DetailViewPermissionRequired):
    cv_viewset = cv_page_answer


class QuestionAnswerUpdate(QuestionnaireNavigationMixin, UpdateViewPermissionRequired):
    cv_viewset = cv_question_answer
    form_class = QuestionAnswerForm
```

Attach the same mixin to the application's other participating detail, update and custom views as well; the two
classes above are representative, not a complete application's view registration. `cv_navigations` is a proposed
per-view declaration mapping. It is separate from the stable `cv_navbar` API.

On a QuestionnaireAnswer object page, `context.root` is the page object. On a PageAnswer or QuestionAnswer page it is
the already-resolved QuestionnaireAnswer ancestor. A navigation provider receives the real request and, when present,
the real rendering view; neither is fabricated. How the mixin exposes the resolved result to templates remains a
planner-owned integration detail. The maintainer approved that attachment only declares availability: a provider,
its access checks and its metadata hooks run only when a template or Python consumer explicitly requests that
navigation. Unused attached navigations incur none of that work. Each resolution builds the full tree, with no
automatic memoization.

Each node's active identity is its ViewSet, object identity and route ancestry, independent of its selected action
key. If an answered question links to detail, that same question remains active when the user visits its update or
custom view. Its ancestors are marked as containing the active node. Stable node IDs are useful for JavaScript, but
do not replace the entity identity used for active matching.

The destination page retains its normal context buttons, state hooks and request gates. There is no per-node
collection of CRUD action buttons in this API.

## Resolve once and consume the result

An explicit Python call illustrates the shared resolver beneath the declarative navigation:

```python
from crud_views.experimental.navigation import NavigationContext

context = NavigationContext(request=request, root=questionnaire_answer, view=view)
tree = questionnaire_navigation.resolve(context)
template_context["questionnaire_tree"] = tree
template_context["questionnaire_tree_data"] = tree.to_data()
```

`request`, `questionnaire_answer`, `view` and `template_context` above are variables supplied by the caller; this is a
usage fragment, not an executable module. `view=None` is supported for a non-CRUD page with an explicitly supplied
root. The package mixin can supply the same inputs on CRUD pages without exposing private ancestor APIs to projects.

The proposed Python result can be passed to the HTML renderer and converted to JSON-compatible data without running
the provider or metadata hooks again. This is explicit reuse of one result, not an automatic tree cache. Calling the
resolver again performs a new build. No source model instances, QuerySets, callables or view objects go into the
exported payload.

Illustrative consumption, with tag/library names still to settle:

```django
{% load crud_views_experimental_navigation %}
{% render_navigation questionnaire_tree %}
{{ questionnaire_tree_data|json_script:"questionnaire-navigation-data" }}
```

A project-owned JavaScript tree can read the JSON script element. There is no bundled JavaScript tree library or
branch-loading protocol proposed by this example. Every child is supplied in the initial result.

For a retained question node, the exported data could look like this (field spelling is provisional):

```json
{
  "id": "question-answer:83",
  "label": "How many people are in your team?",
  "url": "/questionnaire_answer/12/page_answer/7/question_answer/83/update/",
  "active": true,
  "active_ancestor": false,
  "metadata": {"completed": false},
  "children": []
}
```

The URL above is illustrative. Actual URLs come from the explicitly selected registered ViewSet/key and supplied
object/ancestor coordinates. Navigation-tree nesting is not a source of route ancestry: grouping nodes and mixed
targets can make the two trees different. The resolver must not query object relationships merely to infer a route.

The resolver applies the agreed denied-branch policy before either renderer consumes the result. By default a denied
destination with surviving accessible descendants has no URL but remains a grouping; `hide_denied_branches=True`
removes the whole branch. Nothing in a JavaScript export should reinstate a destination removed from the HTML data.

## Render metadata without defining a badge API

The project can override only the node-content template. The structural renderer owns the surrounding link/group and
children; the content template is not responsible for nesting or access checks:

```django
{# questionnaires/templates/questionnaires/navigation/node_content.html #}
<span>{{ node.label }}</span>
{% if node.metadata.completed %}
  <span class="badge text-bg-success">Completed</span>
{% else %}
  <span class="badge text-bg-secondary">In progress</span>
{% endif %}
```

The metadata payload has ordinary text/numeric/boolean/list/mapping values, not pre-rendered HTML. A custom template
or JavaScript renderer decides whether to use badges, icons, progress text or another presentation.

The maintainer also approved experimental template paths for both stock renderers and styling slots in the existing
class registry (NAV-D24). Stock paths live under `crud_views/experimental/navigation/`; themes override those paths
normally. Class keys visibly identify the experiment and renderer, for example `experimental-navigation-tree:link`
and `experimental-navigation-top:link`. Registered defaults, theme registrations and project overrides retain their
usual precedence. The precise slot inventory is still a planner choice, and each actual key/template must be
classified as experimental in the stability inventory. Custom completion badges remain application-owned markup.

## Dynamic children use the same provider shape

The candidate API also accepts a provider at a node's `children` position:

```python
mixed_navigation = Navigation(
    viewset="questionnaire_answer",
    items=[
        NavNode(id="help", label="Help", url_name="questionnaires:help"),
        NavNode(
            id="current-questionnaire",
            label="Current questionnaire",
            children=build_questionnaire_tree,
        ),
    ],
)
```

This is server-side injection during the full build, not loading children on expansion. The questionnaire example
deliberately builds all page/question children in one provider so it can prefetch across the entire tree. It does not
force applications into one query per per-node provider.

## Review boundaries

Already agreed in discussion: complete trees in v1; application-owned queries and destination decisions; a shared
resolver; explicit target access checks; arbitrary metadata plus overriding hooks; entity-based active selection;
HTML and data consumers; configurable denied-branch behavior; no automatic navigation caching; no built-in `groups`
or `non_empty` option; query-cost diagnostics; and experimental release status.

Planning details illustrated by this example: exact class/field/method/tag names, stable
node IDs, callback signatures, owner-based mixin attachment, result exposure in template context, and the precise
export schema. Settle these in the phase plan and synchronize the example; they are not additional maintainer-locked
requirements. Revisit the maintainer only if the agreed behavior or scope must change. The existing
`crud_views.lib.link_access.check_link_access` and stable `NavBar` APIs already exist; the experimental imports above
do not.
