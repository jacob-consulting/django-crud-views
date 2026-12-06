# JavaScript

crud_views ships a handful of classic scripts (no modules, no build step, no inline code, so they work under a strict
CSP). Core pages need **neither jQuery nor a global named `bootstrap`**: every call into a UI library goes through
a small adapter object on `cv.adapters`, pre-filled with a Bootstrap 5 default.

## Compatibility tiers

The [stability policy](../development/stability.md#theme-and-extension-api) applies to these existing contracts
at their documented supported behavior and limits:

| Surface | Tier | Canonical inventory |
| --- | --- | --- |
| Adapters and factory | Stable | [Exact adapter methods](#cvadapters) and [Bootstrap adapter factory](#bootstrap-under-another-name) |
| Conditional, formset and object-detail initializers | Stable | [Conditional/formset initialization](#conditional-and-formset-initialization) and [object-detail initialization](#object-detail-tabs) |
| Events and modal IDs | Stable | [Events](#events) and [modal shell IDs](#a-non-bootstrap-modal) |
| Documented core data attributes | Stable | [Data attributes](#data-attributes) and the linked contracts |
| Legacy conditional/formset hooks and fragment transport | Provisional | [Legacy hooks and fragment transport](#legacy-hooks-and-fragment-transport) |
| Exact diagnostic wording | Internal | Failure, logging, fallback and recovery behavior remains as documented below; applications must not depend on warning text |
| Individual asset paths | Provisional | [Script inventory](#what-the-scripts-need); the [object-detail bundle key](assets.md#object-detail-tab-initialization-order) is stable |

Minor releases may change provisional integration contracts with changelog and migration guidance;
patch releases preserve compatibility. Optional tooltip methods remain optional. Stable adapters retain their
current error/fallback behavior, modal unsubscribe and completed-hide/focus-release ownership. Stable initializers
retain the supported roots, repeat/late initialization and explicit retry limits below. No automatic retry,
arbitrary provider compatibility or new keyboard fallback is implied.
The [namespace, placement and data-prefix registrations](theme.md#public-theme-api) are stable too.
Experimental navigation retains its separately documented experimental assets, initializer and markers.

## Data attributes

Documented core attributes are stable at the exact names and behavior in these inventories:

| Use | Canonical inventory |
| --- | --- |
| Action/modal activation and disabled reasons | [Action leaves](buttons.md#the-leaf-contract), [form leaves](buttons.md#the-form-leaf-contract), [disabled actions](inaccessible_actions.md#what-disabled-renders), [modal dismissal](#a-non-bootstrap-modal) |
| Tooltip ownership and location | [Tooltips](#tooltips) |
| Filter icon state | [Filter toggle contract](#the-filter-toggle-contract) |
| Alert dismissal | [Dismissible alerts](#dismissible-alerts) |
| Formset delete styling | [Formset control classes](buttons.md#formsets) |
| Object-detail tab ownership | [Object-detail tabs](#object-detail-tabs) |
| Bulk selection | [Bulk toolbar markers](#bulk-selection-toolbar) |
| Manage rows and default disclosure | [Manage class registration](theme.md#manage-class-registration) |

The [eight internal attributes and prefix ownership rule](../development/stability.md#data-attribute-ownership)
remain separate. Experimental navigation markers keep their experimental tier. A native provider's registered
data prefix is independent of the reserved core prefix; changing it does not rename core attributes or events.

## Legacy hooks and fragment transport

The older `cv-data-*` and `cv-form-*` conditional/formset integration hooks are **provisional**.
Their exact inventories remain in [conditional metadata](#queryset-conditional-metadata) and
[native formset hooks](formsets.md#template-projection-and-native-controls). The formset
[fragment GET parameters and JSON response](formsets.md#the-ajax-template-endpoint) are also provisional.
This includes their documented wire shapes, without relaxing permission/ancestry checks, integer/UUID limits,
owning-form isolation, native DELETE eligibility, escaped JSON or server validation before saves.
The stable events and documented core data attributes above retain their tiers.
Private controllers, owner/baseline maps, rendering constructors and collision-scope transport remain internal.

## What the scripts need

The scripts render in this order from `{% cv_js %}` (and `cv_sources("js")` for django-pipeline):

| Script | Needs at load | Needs at use |
|---|---|---|
| `adapters.js` | nothing | optional `#cv-config` and its selected compatible provider; absent namespace/placements/prefix attributes default to `bootstrap` / `{}` / `bs` |
| `viewset.js` | nothing | `cv.adapters.alert`, when an alert's close control is clicked, see [Dismissible alerts](#dismissible-alerts) |
| `formset.js` | nothing | jQuery, on pages with formsets |
| `list.filter.js` | nothing | `cvGetConfig`, `cv.adapters.collapse` |
| `modal.js` | nothing | `cv.adapters.modal` |
| `toggle.js` | nothing | nothing |
| `tooltip.js` | nothing | `cv.adapters.tooltip` (does nothing without it) |
| `manage.js` | nothing | nothing |
| `bulk.js` | nothing | nothing |
| object-detail `tabs.js` (extension) | nothing | `cv.adapters.tab`, at initialization/disposal; absent entry is a no-op |

The namespace is resolved when an adapter is called, not when the script loads. For
[startup registration](theme.md#javascript-namespace-and-tooltip-placements), render the config and load the selected
library before initialization, including immediate initialization on an already-ready document. A custom wiring script
is required only for explicit factory/adapter overrides, and must also be ready before initialization.
Call-time resolution permits late config or bundles on a subsequent existing call; it schedules no retry and does not
recreate existing instances. The selected library must also be present for its own data-API components. jQuery is
needed only on pages with formsets and by jQuery-based extensions, see [jQuery](#jquery).

## Experimental navigation

The [experimental navigation API](../experimental/navigation.md) adds two **opt-in** static assets outside the
stable core script list. Neither is automatically included by `cv_js`/`cv_css`; a participating application
enables `crud_views_experimental` in `INSTALLED_APPS` and includes them explicitly
(or deliberately registers its own bundle):

<!-- recipe: navigation-assets -->
```django
{% load static crud_views %}
{% cv_css %}
<link rel="stylesheet" href="{% static 'crud_views_experimental/navigation/navigation.css' %}">
{% cv_js %}
<script src="{% static 'crud_views_experimental/navigation/tree.js' %}"></script>
```

Keep CSS in the head and scripts in the base template's normal script area. Render `cv_config` and load the
selected UI library and adapters before tree initialization, including immediate initialization when the
document is already ready. A project-owned script can call `cv.experimentalNavigation.init(root=document)`
again after inserting markup. Initialization is idempotent and automatic at DOMContentLoaded/ready; the
initializer also accepts a tree root itself. It does not listen for modal insertion automatically.

Stock tree enhancement requires **both** callable `cv.adapters.collapse.toggle` and a Bootstrap-compatible
`Collapse` on the namespace configured by `#cv-config` `data-js-namespace` (default `bootstrap`). Checking for
that component is only a presence check; interactive library calls go through the existing adapter. The
stock enhancer sets initial `collapse`/`show` classes synchronously without a toggle or animation. These CSS
classes belong to the bounded Bootstrap-compatible stock renderer. A theme with only a custom collapse adapter
and no compatible `Collapse` leaves all branches readable and controls hidden. For another library, use the
experimental tree-template and script override route described in [theme overrides](theme.md#experimental-navigation-overrides).
Replacing the adapter alone does not establish compatibility. The shared `cv.adapters` contract stays unchanged.

The root and current-entity path start open; unrelated branches start collapsed. The **complete retained tree**
is already in the DOM: disclosure makes no fetch/XHR/request and does not resolve or authorize again.
Only `true` from `cv.adapters.collapse.toggle(panel)` changes accepted open state, ARIA and translated names;
`false` preserves state/focus during a refused transition. An accepted close returns focus to the control before
hiding its focused descendant. Throws restore readable lists and hide controls in that tree, log the real error
and leave other trees independent. Missing script/adapter/component likewise leaves readable links.

| Experimental DOM marker | Contract |
| --- | --- |
| `data-cv-experimental-navigation` | Wrapper value `tree` or `top`; tree behavior is scoped to its own wrapper |
| `data-cv-experimental-node` | Application node ID, separate from render-local DOM IDs |
| `data-cv-experimental-toggle` | Escaped JSON object containing translated `expand` and `collapse` accessible names |
| `data-cv-experimental-panel` | Complete child list; connected by the control's `aria-controls` |
| `data-cv-experimental-initial-open` | `true`/`false` on panels for initial root/current-path visibility |

Do not also put native `data-{prefix}-toggle`/target attributes on tree controls: the enhancer owns disclosure.
The **top menu** uses the registered native data prefix for its Bootstrap dropdowns; its shell and library bundle
remain application-owned. It supports one dropdown level. Deeper input produces group headings and retained
links in a flattened display with a developer warning; saved/exported hierarchy is unchanged.

`navigation.css` scopes wrapping, focus, indentation and viewport/scroll limits to experimental wrappers; it
introduces no fixed-height tree. Labelled landmarks, native links/buttons, current-page versus current-entity
ARIA and section text are described in the [template contract](theme.md#stock-renderer-and-browser-boundaries).
Application export consumers use `json_script`, `JSON.parse` and `textContent`; no bundled tree library or
server branch endpoint is provided.

Both asset paths, `cv.experimentalNavigation.init` and the five navigation-specific DOM markers are experimental.
Minor changes require changelog and migration guidance, patches preserve compatibility, and stable promotion
requires an explicit decision. This exception does not reclassify shared adapters or other existing scripts.

## Manage defaults

The external `crud_views/js/manage.js` script enhances the shared core/Guardian diagnostic page. It binds a
delegated `change` handler on each `[data-cv-manage]` root before hiding default rows and revealing the
`[data-cv-show-defaults]` switch. One switch controls both Views and Presentation. Counts are translated in
server markup; the script changes visibility rather than building HTML. It leaves native disclosures and focus
in place, has **no persistence**, and neither evaluates permissions nor fetches data.

Initialization runs at `DOMContentLoaded`, immediately when the document is already ready, and on
`cv:modal:loaded`. `cv.initManageDefaults(root)` supports explicit initialization of a newly inserted root;
initializing the same page twice is harmless. A page without the matching control stays fully readable.
The script has no direct third-party-global dependency. Marked tooltips remain owned by the existing
tooltip adapter; `manage.js` does not initialize or dispose them.

The companion external `crud_views/css/manage.css` scopes layout, responsive tables, focus/help controls and
registered default styling to the manage page. **Without JavaScript**, all values remain visible after opening
native disclosures and the nonfunctional switch stays hidden. No inline script, handler or style is required.
See [manage behavior](manage.md#views) and [theme contracts](theme.md#structured-manage-contracts).

## Bulk selection toolbar

The external `crud_views/js/bulk.js` script enhances the toolbar of a list or card view that offers bulk actions.
It reveals the translated "Select this page" control and selected count rendered hidden by the server, keeps
the count current, and disables the action buttons while nothing is selected. The same toolbar control selects
all current-page record checkboxes for either layout; native submit buttons remain the submission mechanism.

The script reads `data-cv-bulk`, `data-cv-bulk-item`, `data-cv-bulk-all`, `data-cv-bulk-count`,
`data-cv-bulk-action` and `data-cv-bulk-enhanced`. Record checkboxes belong to the toolbar through their native
`form` attribute. Initialization runs at `DOMContentLoaded` and immediately when the document is already ready;
each form is initialized once. A `pageshow` event recomputes the controls from restored checked values.

It has **no persistence**, sends no request and has no third-party dependency. It creates no label text and does
nothing on a page without a bulk form. **Without JavaScript**, the toolbar stays visible with enabled action
buttons and submits natively; the server answers an empty submission with a warning. If the page-selection
checkbox or count element is missing, the script leaves that plain toolbar in place.

See [Bulk actions](bulk_actions.md) for opting in and implementing the registered action forms.

## `cv.adapters`

`adapters.js` defines `cv.adapters`. Core calls adapters only through `cv.adapters.<name>`, looked up at call time, so an
assignment before the relevant call takes effect. Wire initialization adapters before initialization, not just before
the first user action. Stock adapters use the configured compatible namespace (`bootstrap` by default). Namespace
registration changes component lookup, placement registration changes tooltip placement, and the data prefix names the
modal events the stock adapter observes (see `onHidden` below). Other methods and lifecycle limits are unchanged.

| Adapter | Method | Called by core when | Stock adapter (configured namespace) |
|---|---|---|---|
| `modal` | `show(modalEl)` | the partial is injected | `Modal.getOrCreateInstance(modalEl).show()`; throws a clear error when the namespace has no `Modal` |
| `modal` | `onHidden(modalEl, callback)` | subscribe before showing; return idempotent unsubscribe | listens to this modal’s `hidden.{prefix}.modal` event after hiding and focus-trap release; `{prefix}` is the registered [data prefix](theme.md#data-attribute-prefix), so `hidden.bs.modal` by default |
| `modal` | `hide(modalEl)` | a `[data-cv-modal-dismiss]` element inside the shell is clicked | `Modal.getInstance(modalEl)?.hide()` |
| `modal` | `setSize(dialogEl, size)` | before `show`, with the view's `cv_modal_size` token | ensures `modal-dialog` and swaps the size class: `modal-sm` / `modal-lg` / `modal-xl` for `sm` / `lg` / `xl`; `""` and unknown tokens remove it. Other classes on the dialog (a shell override's `modal-dialog-centered`) are kept |
| `tooltip` | `init(el, {location})` | for every `[data-cv-tooltip]` under a root: page load, `cv:modal:loaded`, `cv:formset:row-added`; `location` is the marker's value, see [Tooltips](#tooltips) | passes registered `{placement}` for the location unless the trigger has `data-{prefix}-placement` (even empty); otherwise retains `Tooltip.getOrCreateInstance(el)` with one argument; does nothing without `Tooltip` |
| `tooltip` | `hide(el)` (optional) | a click lands on or inside a `[data-cv-tooltip]`, see [Tooltips](#tooltips) | `Tooltip.getInstance(el)?.hide()`; does nothing without `Tooltip` or without an instance |
| `tooltip` | `dispose(el)` (optional) | for every `[data-cv-tooltip]` under `#cv-modal` on `cv:modal:unload`, before the content is replaced | `Tooltip.getInstance(el)?.dispose()`; does nothing without `Tooltip` or without an instance |
| `collapse` | `toggle(el)` | the filter toggle button is clicked, with `#filter-collapse` | `Collapse.getOrCreateInstance(el).toggle()`; throws a clear error when the namespace has no `Collapse`; returns `false` without toggling while the panel is still animating (`.collapsing`), because Bootstrap ignores a toggle then |
| `alert` | `close(el)` | a click lands on or inside a `[data-cv-alert-dismiss]` element, with its nearest `role="alert"` ancestor, see [Dismissible alerts](#dismissible-alerts) | `Alert.getOrCreateInstance(el).close()`; removes `el` from the page when the namespace has no `Alert` |
| `tab` | `init(el)` | each owned object-detail trigger on page/modal initialization | `Tab.getOrCreateInstance(el)`; no-op without `Tab`, never calls `show()` or focuses |
| `tab` | `dispose(el)` | owned modal triggers on unload, while still attached | `Tab.getInstance(el)?.dispose()`; no-op without `Tab` or an instance, never constructs one |

A failing `modal.show` is logged with `console.error` and the modal flow falls back to opening the full page. A
`collapse.toggle` that throws or returns exactly `false` leaves the filter toggle's icon, `aria-expanded` and persisted
state untouched; any other return value counts as toggled, so a custom adapter may simply return nothing. An
`alert.close` that throws is not caught, see [Dismissible alerts](#dismissible-alerts).

Replace an adapter from any script that loads after core:

```javascript
cv.adapters.tooltip = {init(el, {location}) { /* your tooltip library */ }};
```

Adapters assigned **before** `adapters.js` loads are kept, so a hand-written object may also be set earlier. Create the
namespace first: `globalThis.cv ??= {}; cv.adapters ??= {};`. The merge is
shallow, per adapter: assigning `cv.adapters.modal = {...}` replaces the whole default `modal` adapter, so provide
`show`, `hide`, `setSize` and `onHidden` together. Every adapter such an early map leaves out gets its default while
`adapters.js` loads, so a partial map assigned before core needs nothing else.

Replacing the **whole map after** core loads is different: `cv.adapters = {...}` discards the defaults, and core never
fills them in again. Such a map must provide every adapter core calls, `alert` with `close(el)` included; without it,
a click on an alert's close control throws a `TypeError` and the alert stays. Prefer replacing single entries
(`cv.adapters.modal = {...}`) or merging into the existing map (`Object.assign(cv.adapters, {...})`). A theme that
builds its own map for a Bootstrap-compatible namespace takes the alert and tab entries from the factory.
A complete custom tab entry must provide both callable `init(el)` and `dispose(el)` methods:

<!-- cv-tab-adapter-complete-map -->

```javascript
cv.adapters = {
    modal: myModalAdapter,
    tooltip: myTooltipAdapter,
    collapse: myCollapseAdapter,
    alert: cv.bootstrapAdapters(() => globalThis.tabler).alert,
    tab: cv.bootstrapAdapters(() => globalThis.tabler).tab,
};
```

## Bootstrap under another name

For a compatible library exposed as a global, use
[JavaScript namespace and tooltip placements](theme.md#javascript-namespace-and-tooltip-placements) in
`AppConfig.ready()`. This is the primary namespace/placement recipe; no theme wiring script is needed.
The data prefix remains independently registered. It also names the modal events the stock adapter observes,
`hide.{prefix}.modal` and `hidden.{prefix}.modal`: `bs` for Bootstrap and Tabler, `coreui` for CoreUI. The prefix is
read from `#cv-config` once per modal element, when the adapter first attaches its listeners (the first `onHidden` or
`show`); a later change is not followed. A library whose event names differ from its data prefix needs its own
`cv.adapters.modal`. A selected missing bundle does not fall back to Bootstrap; modal and collapse then throw an error
naming the missing component. Only absent config/attributes request namespace/prefix defaults;
present empty values are not valid registration outputs. Missing or malformed placements JSON means `{}`.

`cv.bootstrapAdapters(ns)` builds all five adapters for a Bootstrap-compatible namespace. `ns` is an object or a
function returning one; a function is resolved on every call. This explicit provider takes precedence over registered
namespace selection, while its tooltip adapter still reads registered placement defaults and its modal adapter the
registered data prefix. This permits late availability on a subsequent call, but does not schedule initialization when
a library loads later or reconfigure existing instances.

For custom factory wiring to **Tabler**'s `window.tabler`, the following remains supported. Register the script as an
asset after core (see [Assets](assets.md#object-detail-tab-initialization-order)) and before tab initialization:

<!-- cv-tab-adapter-namespace -->

```javascript
Object.assign(cv.adapters, cv.bootstrapAdapters(() => globalThis.tabler));
```

**ES modules / bundlers** have no global at all. In your bundle entry point:

```javascript
import * as bootstrap from "bootstrap";

Object.assign(cv.adapters, cv.bootstrapAdapters(bootstrap));
```

## Object-detail tabs

The shipped `#cv-config` always carries `data-data-prefix`, including the default `bs`, from the theme's
[startup registration](theme.md#data-attribute-prefix). Prefix support added that config attribute; namespace/placement
registration adds `data-js-namespace` and `data-tooltip-placements`. Default component markup stays unchanged.
Both `cv_config` and `cv_const_js` supply `data_prefix`, `js_namespace` and `tooltip_placements_json` inclusion keys.

On each initialization and disposal scan, `tabs.js` reads `data-data-prefix` from the global document's
`#cv-config`, even when the scanned root is a modal fragment. It matches `data-<prefix>-toggle="tab"`, `"pill"`
or `"list"`. Lookup happens at call time, not script load. An absent config element or absent attribute falls
back to `bs` for legacy Bootstrap compatibility; this does not detect custom-prefix triggers automatically.
Themes copying `crud_views/tags/cv_config.html` must carry the current registered `data-data-prefix` value:
see the [copied-config adoption note](theme.md#javascript-namespace-and-tooltip-placements). An older copy without it cannot discover
`data-coreui-toggle` triggers. This is startup configuration, not a runtime theme-switching guarantee.

`cv.initObjectDetailTabs(root=document)` initializes only triggers owned by `data-cv-od-tabs` tablists,
including a marked root and respecting nested tablist boundaries. It is repeat-safe. The extension calls it on
DOMContentLoaded, immediately for an already-ready document, and on `cv:modal:loaded`. On `cv:modal:unload`
it disposes old owned triggers while attached, before replacement; newly loaded content initializes afterward.
For custom insertion, call `cv.initObjectDetailTabs(root)` after inserting your markup and loading the library.
If a provider becomes available late, call this existing initializer again: call-time resolution alone schedules no retry.

Missing `cv`, adapter map, tab entry or `Tab` is a no-op; cleanup also tolerates an absent instance. A present tab
entry must supply both callable methods. Malformed entries and errors from present providers, components or custom
adapters propagate. These rules do not change the alert entry's missing-entry error contract.

Initialization does not show a tab or take focus. First-tab selection and panel `tabindex="0"` remain server-rendered;
the UI library owns keyboard navigation, activation and panel switching. Missing Tab provides no keyboard fallback.
The factory supports Bootstrap-compatible component APIs; it does not adapt arbitrary tab libraries automatically.

## Tooltips

`tooltip.js` initialises every element marked `data-cv-tooltip` through `cv.adapters.tooltip.init(el, {location})`,
on page load, after `cv:modal:loaded` and after `cv:formset:row-added`. The tooltip text is the element's `title`;
the marker's value names where the trigger sits:

| `location` | Trigger |
|---|---|
| `context` | icon-only context toolbar buttons, the filter toggle included (in `"icon"` mode only) |
| `list` | icon-only list row buttons with nonempty titles |
| `card` | icon-only card buttons (a card button with a visible label has no marker) |
| `card-order` | the ascending / descending toggles of the card ordering bar |
| `formset` | the formset row controls (move up, move down, add, delete) |
| `object-detail` | the property-detail button of `crud_views_object_detail` |
| `form` | icon-only crispy form buttons (in `"icon"` mode only, see [Forms](buttons.md#forms)) |
| `""` | a bare `data-cv-tooltip` in your own templates |

Context/list icon-only actions use the existing short caption with full-caption fallback for `title`, while their
full hidden caption stays unchanged. Effective visible modes and empty titles emit no generated tooltip attributes.
Cards keep their resolved card captions; form buttons keep their resolved form labels and extra-attribute ownership.
This caption rule does not change filter toggles, property detail, formset controls or card-order controls.
Application-owned tooltips and custom-template attributes remain application-owned; the package does not strip them.
Copied action/menu leaves must follow the [immediate migration](../migrating-1.0.md#action-tooltips).

Menu items carry neither an automatic `title` nor a marker, regardless of inline mode; the `⋯` toggle is unchanged
and carries no marker. With Bootstrap's JavaScript loaded, the default adapter turns every
marked `title` into a Bootstrap tooltip. To keep the browser's native tooltips instead:

```javascript
cv.adapters.tooltip = {init() {}};
```

For markup you inject yourself, call `cv.initTooltips(root)` on the inserted element.

Two optional lifecycle methods complete the adapter. A click on a trigger (with the mouse, or Enter / Space on a
focused one) calls `hide(el)`, and the tooltip stays hidden until the next hover or focus; without it Bootstrap keeps
the tooltip up for as long as the clicked button has focus. Before the modal's content is replaced, `cv:modal:unload`
calls `dispose(el)` on every marker under `#cv-modal`, so Bootstrap's per-tooltip modal handlers and instances do not
accumulate over repeated opens. An adapter without `hide` or `dispose` is simply not called for that step: the
native-tooltip opt-out above stays a no-op throughout. Registered placements use the stock initializer, preserving its
guard against stale transition callbacks and both factory cleanup methods. Custom initializers must preserve their own
initialization-time safeguards; keeping `hide` and `dispose` alone is not enough. For marked markup you remove yourself, call
`cv.adapters.tooltip.dispose?.(el)` first.

For per-location defaults, call `register_tooltip_placements({"context": "bottom"})` in your theme's
[startup recipe](theme.md#javascript-namespace-and-tooltip-placements). The last valid call replaces the whole map;
`{}` resets it to library defaults. A matching location supplies `{placement}` only when the trigger lacks
`data-{prefix}-placement`, using the independent prefix from `#cv-config` (default `bs`). An explicit attribute wins
even when empty. Unmatched locations keep the original one-argument library call. Have config and the selected
library ready before initialization; later changes do not recreate or reconfigure existing tooltip instances.

An adapter written as `init(el)` keeps working; the context is an extra argument.

## A non-Bootstrap modal

To use a native `<dialog>`, override the shell template `crud_views/modal/shell.html`. The three ids
`cv-modal`, `cv-modal-dialog` and `cv-modal-content` are the contract, core finds the shell through them:

```html
<dialog id="cv-modal">
    <div id="cv-modal-dialog">
        <div id="cv-modal-content"></div>
    </div>
</dialog>
```

Then assign the modal adapter in a script loaded after core:

```javascript
cv.adapters.modal = {
    onHidden(modalEl, callback) {
        const closed = event => { if (event.target === modalEl && !modalEl.open) callback(); };
        modalEl.addEventListener("close", closed);
        return () => modalEl.removeEventListener("close", closed);
    },
    show(modalEl) { modalEl.showModal(); },
    hide(modalEl) { modalEl.close(); },
    setSize(dialogEl, size) { dialogEl.dataset.size = size; },
};
```

`onHidden` is required. It must not call back during subscription. It reports completed dismissal from
Close, Escape, backdrop or an adapter API only after the dialog is hidden and its focus trap/inertness is
released. A prevented hide does not notify. Core unsubscribes on hide, failed opening or replacement by a
new session. Custom asynchronous adapters must wait for completion; synchronous adapters may notify after
hiding completes. The native `close` event above covers Escape as well as `close()`.

Missing hooks or a non-function cleanup return log an error and fall back to full-page navigation before
content injection/showing. Factory consumers receive the method automatically; custom adapters must
[migrate immediately](../migrating-1.0.md#modal-adapter-completed-hide-lifecycle).

The partial's close button carries `data-cv-modal-dismiss`, which calls `hide`. See [Modals](modals.md) for the
partial and the size tokens.

## A non-Bootstrap tooltip

The stock markup carries only `title` and the marker, so any tooltip library fits. Read the text from `title` and
remove the attribute, otherwise the browser shows its native tooltip as well (Bootstrap does the same internally). With
a Tippy-style library:

```javascript
cv.adapters.tooltip = {
    init(el, {location} = {}) {
        const text = el.getAttribute("title");
        if (!text) {
            return; // already initialised, or nothing to show
        }
        el.removeAttribute("title");
        tippy(el, {content: text, placement: location === "context" ? "bottom" : "top"});
    },
    hide(el) { el._tippy?.hide(); },
    dispose(el) { el._tippy?.destroy(); },
};
```

`hide` and `dispose` are optional; leave them out and core skips those steps. A hidden label
(`<location>:hidden-label`) or an `aria-label` on every stock trigger keeps the accessible name once `title` is gone.

## Dismissible alerts

The close control of a dismissible alert ([flash messages](messages.md) and `{% cv_alert ... dismissible=True %}`)
carries `data-cv-alert-dismiss`, and the alert frame carries `role="alert"`. `viewset.js` handles every such control
through one delegated `click` listener on `document`. A click on or inside a marked control finds the control's
nearest `role="alert"` ancestor and calls `cv.adapters.alert.close(frame)`, looking the adapter up at the time of the
click. Alerts inserted after page load, modal content included, therefore close without any initialisation, and an
adapter replaced at any point before the click takes effect. A marked control with no `role="alert"` ancestor is
ignored. Classes play no part, so a [custom frame](theme.md#custom-alert-frame) keeps working as long as it keeps both
hooks.

The default adapter closes the frame with Bootstrap's `Alert` component, transition included, when the namespace has
one. Only when there is no `Alert` (no Bootstrap JavaScript, or a build without the component) does it remove the frame
itself with `el.remove()`. That removal belongs to the default adapter alone; core has no second closing path:

- An error thrown by a present `Alert` component, or by your own adapter, is not caught. It surfaces as an uncaught
  error of the click; core does not log it, does not remove the frame and does not undo what the adapter already
  changed.
- An adapter that does nothing leaves the alert on the page.
- A missing `cv.adapters.alert` is not repaired: the click throws a `TypeError` (see the whole-map note under
  [`cv.adapters`](#cvadapters)).

A theme closes alerts its own way by replacing the entry from a script loaded after core:

```javascript
cv.adapters.alert = {
    close(el) {
        el.classList.add("is-leaving");
        el.addEventListener("transitionend", () => el.remove(), {once: true});
    },
};
```

## jQuery

Core scripts do not use jQuery, except `formset.js`. Pages with formsets need jQuery loaded by `DOMContentLoaded`
(before or after `{% cv_js %}`); without it `formset.js` logs one `console.error` naming jQuery. jQuery-based
extensions (the datetimepicker and typeahead apps) document their own requirement. The asset registry does not manage
jQuery, see [Assets](assets.md).

## Events

All three are bubbling `CustomEvent`s you can listen for on `document`:

| Event | Dispatched on | When |
|---|---|---|
| `cv:modal:unload` | `#cv-modal` | before every content replacement in the modal, while the previous content is still attached, see [Modals](modals.md#extending) |
| `cv:modal:loaded` | `#cv-modal` | after every content injection into the modal, see [Modals](modals.md#extending) |
| `cv:formset:row-added` | the new `div.cv-formset-row` | after a formset row was inserted, see [Formsets](formsets.md#initializing-widgets-in-added-rows) |

## Conditional and formset initialization

`cv.initConditional(root=document)` and `cv.initFormsets(root=document)` are public, repeat-safe initializers.
Accepted roots are a `Document`, an `Element` (including the form, group or controller itself), or a `DocumentFragment`.
They discover the root/descendant/owning forms; formset controllers are scoped to each actual form. Calling again
does not duplicate handlers and conditional initialization synchronizes current state. An initially unresolved
conditional group leaves its own presentation unmanaged; a formerly bound group retains its last owned state while
missing or ambiguous. Ancestor and external disabled ownership still compose. Restore exactly one checkbox before
retrying to apply its current checked state. A late-loaded script also initializes an already-ready document.

Value groups carry escaped JSON `cv-data-toggle-values`. They resolve one native single select or the complete
same-name native radio set through actual owning-form identity, including `form=` controls. Mixed kinds or duplicate
selects are ambiguous and unmanaged; separate forms remain independent. An unchecked radio set is inactive.
Every peer participates in rebinding and unload cleanup. Exact string membership includes numeric `"0"`; changing
between two matching choices retains shared fields and their disabled ownership. Native reset resynchronizes after
defaults are restored; canceled resets leave state untouched. Hiding focused content returns focus to the usable
controller (checked radio first, then a usable peer), then an ancestor controller or the owning form. Existing modal
Cancel/focus behavior remains in place. This adds no events; use the same initializers and lifecycle hooks below.

### Queryset conditional metadata

[Queryset-driven groups](conditional.md#queryset-driven-conditional-fields) use the same `cv.initConditional`
initializer and lifecycle. Preserve these server-rendered attributes in theme overrides:

| Attribute | Value / meaning |
|---|---|
| `cv-data-toggle-group` | Existing conditional group marker |
| `cv-data-toggle-field` | Exact bound controller name, e.g. `service` or `requests-None-0-2-service` |
| `cv-data-toggle-kind` | `queryset` identifies dynamic model-choice membership |
| `cv-data-toggle-values` | Escaped JSON array of native option-key strings belonging to this group |
| `cv-data-toggle-disable-only` | Presence marker on compact conditional cells; disable controls while keeping the cell visible |

The values are selection keys, not labels or category codes. Resolve the **entire** prefixed name within the actual
owning form; do not strip a prefix, use suffix matching, or bind to another row's selector. A queryset controller
is one native single select. Ordinary wrappers hide when inactive; compact cells preserve their display/grid space,
labels and errors. Both retain unsaved input values and independent disabled ownership; only the server's successful
save clears inactive values. Inactivation can still return focus from an inactive control to its usable controller.

`cv-data-toggle-kind="queryset"` with `cv-data-toggle-values="[]"` is valid: there are currently no offered options
matching that group, so it is inactive. An empty static `ValueToggle` array is malformed and remains unmanaged,
as do invalid JSON/non-array metadata; do not remove the kind marker or turn malformed static data into a dynamic
empty group. Empty all-no-fields guards check server coverage without requiring a visible browser wrapper.

Page load, late script initialization, `cv:modal:loaded`, `cv:formset:row-added`, modal unload cleanup and native reset
use the existing entry points. Added rows initialize within their own row subtree. No new event, observer, public
controller object or application category registry is needed. Conditional metadata guides presentation only;
native selection and category coverage are checked again on POST.

For markup inserted by your own code, run this from an external script after both package scripts are loaded, with
`root` referring to your inserted element or its owning form:

```javascript
cv.initConditional(root);
cv.initFormsets(root);
```

For a DocumentFragment you can initialize its contained forms before insertion; after inserting loose controls into
an existing form, initialize the inserted root or owning form so it has actual form ancestry. Formset initialization
still requires jQuery, with the existing missing-jQuery diagnostic/retry; it does not remove that dependency.

Package startup, `cv:modal:loaded` (including invalid 422 replacements) and `cv:formset:row-added` already call these
initializers. On `cv:modal:unload`, while old content is still attached, conditional observers/bindings and formset
controllers are released; retained content can be reinserted and initialized again. Custom widgets should initialize
once per inserted root using their own guard. Row-added detail remains exactly `{prefix, rows}`, with one bubbling
event per outer inserted row; that root contains nested rows. No additional event per descendant is needed.

Use the [bound conditional markers](conditional.md#copied-conditional-wrapper) and
[native formset hooks/projections](formsets.md#template-projection-and-native-controls) in overrides. The
controller/owner/render-tree helpers behind these entry points remain internal. This preserves existing form-leaf
label/escaping and Cancel behavior, and the modal adapter's completed `onHidden`/focus lifecycle. Final reset policy
for dynamically added formset rows (A8) and a jQuery port remain deferred.

## JavaScript test commands

See the development guide's [JS tests](../development/index.md#js-tests) for contributor commands and prerequisites.

## The filter toggle contract

`list.filter.js` drives the element with id `filter-collapse` from the button `#cv-filter-toggle`, like the modal shell
ids this id is a contract. A project or theme overriding `crud_views/tags/context_action_filter.html` should render the
toggle with `aria-expanded` and `aria-controls="filter-collapse"`. Without `aria-expanded` the script falls back to the
panel's visibility (`hidden` or computed `display: none`) to decide the state it persists, then writes `aria-expanded`
back.

The script collapses first: a `cv.adapters.collapse.toggle` that throws or returns `false` changes nothing, neither
`aria-expanded`, nor the icon, nor the persisted state. After a successful toggle it updates `aria-expanded` and the
icon, then posts the new state; a failed request does not undo the toggle. The reset button `#filter-button-reset`
is unaffected by the label mode.

Icons are optional. The button follows its resolved [label mode](context_buttons.md#the-filter-toggle), which decides
whether it has an icon at all, and the icon switch has two forms:

- **Element icons:** the button holds two spans, `[data-cv-filter-icon="open"]` and `[data-cv-filter-icon="close"]`,
  and the script flips their `hidden` attributes.
- **Host icons:** with a [host-placed](icons.md#host-placement) icon library the button carries
  `data-cv-filter-icon-open` and `data-cv-filter-icon-close` (each a class string) and the current state's classes in
  `class`; the script removes one and adds the other. The presence of `data-cv-filter-icon-open` picks this form.

The stock template uses host icons only when both `filter` and `filter-close` resolve to usable host classes at
`context`. Any other combination (one host icon and one element icon, or `context:icon-host` switched off) renders the
two element spans, in `"icon"` and `"both"` mode alike. In `"label"` mode the button has neither form: no spans, no
host classes and no `data-cv-filter-icon-*` attributes, and the script only toggles the panel, updates
`aria-expanded` and persists the state.

The label never changes with the state. In `"icon"` mode it is visually hidden text, the `title` and the tooltip
(the button carries `data-cv-tooltip="context"`); in `"both"` and `"label"` mode it is visible text with no `title` and
no tooltip marker. The default `Filter` label and custom labels alike stay constant; a label is never an icon hook,
so keep `data-cv-filter-icon` attributes out of custom label markup. A template override owns its markup: it may
render either icon form or none, as long as it keeps the ids and ARIA attributes above.
