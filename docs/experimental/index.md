# Experimental

Experimental features ship in the same `django-crud-views` wheel as the core apps.
Enable their Django integration explicitly by adding `"crud_views_experimental"`
alongside `"crud_views"` in `INSTALLED_APPS`. No separate distribution or
`[experimental]` extra is required. Core runs without this optional app; its
checks, defaults, template tags, templates and static assets belong to the app.

Use the [navigation guide](navigation.md#enable-the-app) for executable setup,
named menus, entity trees and supported override paths. The
[Questionnaire answer example](navigation.md#questionnaire-answer-example)
explains owner sections, saved Preview, current-object Edit and instance Help.
Try it through **Experimental → Experimental Navigation** in the
[running example](https://django-crud-views-demo.onrender.com/experimental-navigation/questionnaire_answer/).
Its catalogue links back to that guide section.

These APIs remain opt-in and experimental in 1.0.0. **Minor releases may make
experimental breaking changes with changelog and migration guidance; patch
releases preserve compatibility.** Promotion to stable requires a separate
explicit maintainer decision. The [stability inventory](../development/stability.md)
and the guide's [surface list](navigation.md#experimental-compatibility) define
the boundary. Stable [ViewSet Navigation](../reference/navbar.md),
[link access](../reference/link_access.md) and [modal behavior](../reference/modals.md)
retain their own contracts.
