# System check IDs

Each full ID identifies a configuration condition, even when several views or helpers check it.
Use the full ID in Django's `SILENCED_SYSTEM_CHECKS` to silence that condition. These IDs follow the
[stability policy](../development/stability.md#the-rule); message wording is not part of the promise.
Errors use `E`, warnings use `W`. Checks report only problems present in the configuration they can inspect.

The tables cover all four supported namespaces, including checks from optional apps. The owning app
does not determine the namespace: object-detail, polymorphic and workflow helpers also emit `viewset.*`.
Experimental navigation retains its [separate inventory and policy](../development/stability.md#experimental-navigation).
For the pre-1.0 icon alias split, see the [silencing migration](../migrating-1.0.md#system-check-identifiers).
IDs that extension packages emit in core's namespaces are [reserved](#reserved-for-extensions) and documented
by those packages.

## ViewSet and view configuration

| ID | Meaning |
|---|---|
| `viewset.E002` | ViewSet name does not satisfy the naming grammar. |
| `viewset.E003` | ViewSet URL prefix does not satisfy the path grammar. |
| `viewset.E100` | A required attribute is absent or unset. |
| `viewset.E101` | An attribute does not satisfy its required/type contract. |
| `viewset.E110` | A required template or template-code source is unset or unavailable. |
| `viewset.E111` | A configured optional template cannot be loaded. |
| `viewset.E200` | View key does not satisfy the naming grammar. |
| `viewset.E201` | View path does not satisfy the path grammar. |
| `viewset.E202` | A permission-required view has no permission configured. |
| `viewset.E204` | A formsets attribute is missing or is not a FormSets instance. |
| `viewset.E205` | A typed mapping, including a model-to-FormSets mapping, has invalid keys or values. |
| `viewset.E206` | The required formset declaration is unset. |
| `viewset.E207` | The inaccessible-action policy is invalid. |
| `viewset.E208` | An inline-action key declaration is invalid. |
| `viewset.E209` | A semantic variant is invalid. |
| `viewset.E210` | A scalar label mode is invalid, including an individual form mapping value. |
| `viewset.E211` | A view's own action-label-mode mapping is malformed. |
| `viewset.E220` | Polymorphic include and exclude are both configured. |
| `viewset.E230` | The workflow form class is unset. |
| `viewset.E231` | The workflow transition label is unset. |
| `viewset.E232` | The workflow comment label is unset. |
| `viewset.E233` | The workflow model does not inherit WorkflowModelMixin. |
| `viewset.E234` | Workflow state choices are unset. |
| `viewset.E235` | Workflow state badges are unset. |
| `viewset.E240` | Object-detail property display is unset. |
| `viewset.E241` | An object-detail property-group container has an invalid type. |
| `viewset.E242` | An object-detail group is not a dictionary with a title. |
| `viewset.E243` | An object-detail group is not a dictionary with properties. |
| `viewset.E244` | An object-detail group's properties are not a list. |
| `viewset.E245` | An object-detail property entry is not a supported string, dictionary or PropertyConfig. |
| `viewset.E247` | An object-detail display mapping key is not a Django model class. |
| `viewset.E250` | Modal size is invalid. |
| `viewset.E251` | Modal rendering is enabled on an unsupported view. |
| `viewset.E252` | Cancel-origin keys are invalid. |
| `viewset.E253` | Success-origin keys are invalid. |
| `viewset.E254` | Delete success points to a view requiring the deleted object. |
| `viewset.E255` | An explicitly configured context-button target is invalid. |
| `viewset.E256` | A configured Cancel control has no usable destination. |
| `viewset.E260` | A Resource permission key is undeclared. |
| `viewset.E261` | A Resource is used as a parent ViewSet. |
| `viewset.E262` | A Resource has an unsupported write view. |
| `viewset.E263` | A delete view overrides the unsupported legacy related-object hook. |
| `viewset.E264` | An inspectable delete method cannot bind the using argument. |
| `viewset.E265` | The view's delete-preview limit is invalid. |
| `viewset.E266` | ViewSet ancestry cannot be walked or expressed by the supported parent relationships. |
| `viewset.E267` | An ancestor-policy action key is not literally registered. |
| `viewset.E268` | A nested unclassified endpoint lacks its own ancestor-policy action entry. |
| `viewset.E269` | A selected permission key is undeclared on its model. |
| `viewset.E271` | A bulk-action tuple declaration is invalid. |
| `viewset.E272` | A bulk-action destination is invalid. |
| `viewset.E273` | A bulk selection view is unsupported. |
| `viewset.E276` | A bulk target lacks an ORM model with a scalar primary key. |
| `viewset.E277` | The bulk selection maximum is invalid. |
| `viewset.E278` | The bulk form class is invalid. |
| `viewset.E279` | A bulk destination does not satisfy the write/non-object view contract. |
| `viewset.E280` | A navbar declaration is invalid. |
| `viewset.E281` | A navbar is attached to an incompatible owner context. |
| `viewset.E282` | A navbar destination is invalid. |
| `viewset.E283` | A navbar repeats an owner key or child ViewSet. |
| `viewset.E284` | A configured navbar template cannot be loaded. |
| `viewset.W246` | An object-detail group icon uses an unregistered library prefix. |
| `viewset.W270` | An overridden object breadcrumb key is not registered. |
| `viewset.W274` | Page size exceeds the bulk selection maximum. |
| `viewset.W275` | A bulk destination does not accept its return origin. |
| `viewset.W280` | A custom view data attribute is unknown to the package. |
| `viewset.W290` | A view's own inline-action declaration names an unknown key. |
| `viewset.W291` | A view's own label-mode mapping names an unknown action or form kind. |
| `viewset.W292` | A statically inspectable icon-only control has no usable icon. |

## Core settings and integrations

| ID | Meaning |
|---|---|
| `crud_views.E100` | The required global layout is unset or cannot be loaded. |
| `crud_views.E101` | Manage-view enablement is invalid. |
| `crud_views.E102` | A breadcrumb prefix entry is invalid. |
| `crud_views.E103` | The origin parameter name is invalid. |
| `crud_views.E104` | The inaccessible-actions setting is invalid. |
| `crud_views.E105` | An inline-action key setting is invalid. |
| `crud_views.E106` | An action-label-mode mapping setting is invalid. |
| `crud_views.E107` | A heading-level setting is invalid. |
| `crud_views.E108` | The label-mode location-floor declaration is invalid. |
| `crud_views.E109` | The global delete-preview limit is invalid. |
| `crud_views.E300` | An ordered view or ordering-enabled formset requires django-ordered-model, which is unavailable. |
| `crud_views.E310` | Nested conditional formsets are unsupported. |
| `crud_views.E311` | A conditional group names a missing toggle field. |
| `crud_views.E312` | A conditional field has no supported automatic empty value. |
| `crud_views.E313` | A conditional value-group declaration is invalid. |
| `crud_views.E330` | An asset integrity value has an invalid hash prefix. |
| `crud_views.E350` | A removed icon setting is still defined. |
| `crud_views.E351` | An icon renderer's dotted path cannot be imported. |
| `crud_views.E354` | A font icon class or standalone format is unusable. |
| `crud_views.E355` | An icon-library configuration is invalid. |
| `crud_views.E356` | An icon value is neither a string nor None. |
| `crud_views.E360` | A removed button-class setting is still defined. |
| `crud_views.E361` | A button-class setting value has an invalid type. |
| `crud_views.E363` | An icon-host class format is invalid. |
| `crud_views.E364` | An action-container mode is invalid. |
| `crud_views.E365` | The Cancel control tag is invalid. |
| `crud_views.W110` | The theme setting is ignored. |
| `crud_views.W111` | A confirmed layout inheritance chain lacks the required content block. |
| `crud_views.W321` | Conditional formset purging conflicts with row-deletion restrictions. |
| `crud_views.W330` | Vendored asset stamps or files are missing. |
| `crud_views.W331` | A vendored asset version does not match the manifest. |
| `crud_views.W332` | An integrity value is set on a local static asset. |
| `crud_views.W340` | Bundled assets lack the source integration they require. |
| `crud_views.W341` | A local asset is not covered by the configured pipeline. |
| `crud_views.W342` | The asset configuration delivers an asset twice. |
| `crud_views.W343` | A pipeline bundle key is unknown. |
| `crud_views.W344` | A pipeline source kind does not match the asset kind. |
| `crud_views.W345` | A bundle mixes CDN and local delivery. |
| `crud_views.W352` | An icon-table entry uses an unregistered library prefix. |
| `crud_views.W353` | A view or ViewSet icon attribute uses an unregistered library prefix. |
| `crud_views.W357` | An icon-table entry points to another semantic name; alias chaining is unsupported. |
| `crud_views.W362` | A button-class key does not satisfy the key grammar. |

## Guardian

| ID | Meaning |
|---|---|
| `crud_views_guardian.E001` | A parent Guardian permission guard lacks its required child gate. |
| `crud_views_guardian.W002` | A Guardian bulk view has not overridden its permission hook. |

## Workflow dependencies

| ID | Meaning |
|---|---|
| `crud_views_workflow.E001` | The django-fsm module is unavailable. |
| `crud_views_workflow.E002` | The django-fsm admin module is unavailable. |

## Reserved for extensions

These IDs belong to extension packages that are named as if they lived in django-crud-views, so they can move into
it without changes for projects that use them. Core never assigns them to its own checks. Each extension documents
its checks. The `crud_views_widget_*` apps are maintained in
[django-crud-views-extensions](https://django-crud-views-extensions.readthedocs.io/en/stable/reference/datetimepicker/checks/).

| ID | Extension | Meaning |
|---|---|---|
| `crud_views.E332` | `crud_views_widget_datetimepicker` | `SOURCE` is `"vendored"` but `VENDOR_DIR` is not set. |
| `crud_views.E333` | `crud_views_widget_datetimepicker` | `SOURCE` is neither `"cdn"` nor `"vendored"`. |

## Writing a project check

Use `python manage.py check` to find views that lack your project's access mixin, even if you
don't know the names of all your ViewSets. Put this example in your app's `checks.py` and
provide your own `ProjectAccessMixin` in `access.py`. Import the checks module with
`from . import checks` inside your `AppConfig.ready()` so Django registers the check.

This check inspects class declarations. **Enforce access on each request** in your mixin,
for example with `cv_check_request()`. See [Request authorization](permissions_and_access.md#request-authorization).

<!-- Keep the approved #492 example verbatim. -->
<!-- fmt: off -->

```python
from django.core.checks import Error, register

from crud_views.checks import url_configuration_loaded
from crud_views.lib.viewset import ViewSet

from .access import ProjectAccessMixin


@register()
def check_project_access(app_configs=None, **kwargs):
    if not url_configuration_loaded():
        return [Error("Could not load the URL configuration to check view access.", id="myproject.E002")]

    errors = []
    for viewset in ViewSet.registered():
        for key, view in viewset.get_all_views().items():
            if key == "manage" or issubclass(view, ProjectAccessMixin):
                continue
            errors.append(
                Error(f"{viewset.name}.{key} is missing ProjectAccessMixin.", obj=view, id="myproject.E001")
            )
    return errors
```

<!-- fmt: on -->

Call `url_configuration_loaded()` first, with no arguments. Importing a URLconf can register
a new ViewSet or add a view to an existing one. If `ROOT_URLCONF` is missing or traversal fails
(for example, an included module fails to import), the project check returns `myproject.E002`
and stops to avoid auditing a partial registry. Django's own URL checks can raise the import
error before `manage.py check` displays `myproject.E002`.

`True` means Django could traverse the root and included URL patterns. During a reentrant import,
a module can already expose an empty `urlpatterns` and register more views later. Successful
traversal does not guarantee that registration has finished.

`ViewSet.registered()` never loads URLs. It returns a tuple of the original ViewSets, including
subclasses, in registration order. A new ViewSet appears only in the next snapshot. A view added
to an existing member is visible through that member's live `get_all_views()` mapping.

The example reports `myproject.E001` for each view missing the mixin. It skips the automatically
registered `manage` view because the stock view checks its own settings and group membership.
Review this exemption if you replace the view. The example skips every class with that key.

Your project owns both `myproject` IDs, the rule and its exemptions.
