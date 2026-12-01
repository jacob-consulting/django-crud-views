I'll verify the plans against the repository, starting with the contracts and guards they depend on.
The earlier findings are already written into the plans. I'll check the source mechanisms those fixes depend on.
The plans match the source contracts they depend on. Earlier findings are incorporated; the residual gaps below are new and non-blocking.

## 06.55-01

**Summary:** The shared resolver-first slice is sound. It keeps declaration construction data-only, routes CRUD access through the existing public checker, and treats reversal as an explicit coordinate problem rather than a relationship walk.

**Strengths:**
- `check_link_access` has no rendering-view argument and validates the registered class, own object, and nearest-first ancestors before delegating (`src/crud_views/lib/link_access.py:33-73`). The plan calls that function once and does not widen it.
- `get_view_class` / `get_router_name` already implement the list-to-card fallback (`src/crud_views/lib/viewset/__init__.py:375-388`). Retaining the selected key is the right reversal rule.
- Parent coordinates are not hard-coded `pk`: `ParentViewSet.get_pk_name()` uses the declared name or `{viewset}_pk` (`src/crud_views/lib/viewset/parentviewset.py:56-60`).
- Import-before-settings is a real constraint, and a missing `experimental/__init__.py` still imports under Python 3.12 namespace rules, so task 01.1's sequencing claim holds.

**Concerns:**
- LOW: Issue #423 allows an ordinary-item Django permission (`06.55-ISSUE-423.md:119`), and task 01.2 says `user.has_perm`, but it never says whether denial omits the node, unlinks it, or still exports the URL. AC6's "no denied URL" rule is stated for the shared checker, not this side path.

**Suggestions:**
- Pin ordinary-permission denial to the same retained-leaf rule as CRUD denial: no href and no exported URL.

**Risk Assessment:** LOW. The access and reversal boundaries are the existing ones, with tests aimed at real GETs rather than a second policy.

## 06.55-02

**Summary:** The retained-tree, metadata, and identity plan is the right place for branch policy and D-04/D-05. The Vehicle/Car and missing-`resolver_match` rules match the checker and the request objects that actually exist.

**Strengths:**
- ORM compatibility is the checker's rule: `viewset.model._meta.concrete_model` plus `isinstance` (`src/crud_views/lib/link_access.py:56-70`). Using that declared model, not the instance's concrete model, is what makes a saved `Car` match a `Vehicle` ViewSet.
- `Vehicle` / `Car` / `Truck` and `non_polymorphic()` already exist in the core test app (`tests/test1/app/models.py:228-244`).
- Resource rows are Pydantic instances with a per-subclass `pk` shim and no `_state` (`src/crud_views/lib/resource.py:79-107`). Skipping ORM state for them is required, not optional.
- Absent `resolver_match` is a real early-render input (`examples/bootstrap5/project/ratelimit.py:30-34` returns before the view). Treating it as "no named-route match" without disabling literal or CRUD matching is the correct split.

**Concerns:**
- LOW: Cycle detection is source-node identity. A child callable that rebuilds an equivalent cycle allocates new objects and will recurse until the stack overflows instead of raising `ImproperlyConfigured`, which is the visible failure the issue asks for (`06.55-ISSUE-423.md:355`).

**Suggestions:**
- Document reconstructed callable cycles as unsupported, or cap depth and raise. Do not add a general graph cache.

**Risk Assessment:** LOW. Identity, denial, and metadata are specified tightly enough to implement and test.

## 06.55-03

**Summary:** Named registration and owner attachment stay opt-in and demand-driven. The settings design correctly avoids the import-time settings singleton.

**Strengths:**
- `CrudViewsSettings` only reads declared fields (`src/crud_views/lib/settings.py:24-47`). A raw `CRUD_VIEWS_NAVS` mapping will not crash that model, so a call-time `getattr` is the right reader.
- URL readiness already has a non-importing mode (`src/crud_views/checks.py:175-205`, used by `src/crud_views/lib/navbar.py:178-181`). Metadata-only checks can follow that barrier.
- `AppConfig.ready` currently only imports checks (`src/crud_views/apps.py:8-9`). Registering a check there does not itself execute providers.
- The stable navbar memoizes through a lazy object; this plan explicitly does not copy that. Fresh resolve plus explicit result reuse matches NAV-D15/NAV-D22.

**Concerns:**
- None material. Unused-name zero-work, whole-name override, and missing-root failure are all assigned to tests.

**Suggestions:**
- Keep the fresh-process settings test on a local URL node, as written, so startup proof does not depend on the later migration.

**Risk Assessment:** LOW. The integration surface is small and the failure modes are configuration errors, not silent authorization.

## 06.55-04

**Summary:** Both stock renderers consume one resolved result. Flattening is correctly limited to the top-menu projection, and the 17 class slots fit the existing registry without a prefix exemption.

**Strengths:**
- The depth warning string is already fixed (`06.55-UI-SPEC.md:187`).
- AppConfig defaults merge into the recognized table and duplicate keys fail (`src/crud_views/lib/button_classes.py:211-221`). Unknown theme/settings keys still warn (`button_classes.py:428-458`).
- Empty output versus diagnostic comments is assigned here and in plan 06, so a zero-node menu cannot become an HTML comment.
- Current-page versus section ARIA matches the UI spec (`06.55-UI-SPEC.md:156-161`).

**Concerns:**
- None material. Default class strings are delegated, and value checks only require a string or None (`button_classes.py:386-393`).

**Suggestions:**
- Keep group-owned destinations as links separate from the dropdown toggle, as the plan already says. The current example shell uses a button toggle with no group URL (`examples/bootstrap5/project/templates/project/nav.html:15-18`).

**Risk Assessment:** LOW. This is presentation over a result built earlier.

## 06.55-05

**Summary:** Disclosure is a visibility layer over already-rendered markup, delegated to the existing collapse adapter. The experimental asset boundary and the Node fixture copy are both specified against files that exist.

**Strengths:**
- `cv.adapters.collapse.toggle` returns false while `collapsing` and true only after `Collapse.toggle()` (`src/crud_views/static/crud_views/js/adapters.js:123-131`). The plan's accepted-boolean rule matches that return value.
- The JS loader currently only maps stable `js/` directories (`tests/js/helpers/load.js:9-12`). Adding a narrow experimental mapping is necessary.
- `runtime-contract.test.js` copies `src/crud_views/static/crud_views/js` and not the experimental tree (`tests/js/runtime-contract.test.js:24-31`). Owning that copy list in this plan is the right fix.
- Head `{% cv_js %}` emits blocking scripts (`src/crud_views/templates/crud_views/shared/js.html:2`), so a later deferred experimental script still runs after the adapter.

**Concerns:**
- LOW: "Move focus before hiding" and "a refused toggle leaves focus unchanged" meet only if focus moves after a true return and before the panel is actually hidden. `toggle()` has already started Bootstrap's hide when it returns true.

**Suggestions:**
- Assert that order in the JS test: false return keeps `document.activeElement`; true return moves focus before the transition ends.

**Risk Assessment:** LOW. No new adapter, endpoint, or network path is introduced.

## 06.55-06

**Summary:** Diagnostics are count-only, call-time, and split by build, render, and export. Disabled mode is specified as a path that never installs a collector.

**Strengths:**
- `connection.execute_wrapper` is a Django API inside the 4.2 floor, so the plan does not depend on a newer runtime.
- The mode reader is raw and call-time, consistent with plan 03's settings rule. A Pydantic field would freeze `override_settings`.
- Empty HTML under every mode is repeated here, so comment mode cannot resurrect a wrapper.
- Guardian grant reuse stays in the existing checker. The plan reruns decisions without clearing grant caches.

**Concerns:**
- None material. Nested operations are documented as non-additive rather than hidden.

**Suggestions:**
- Keep production instrumentation from calling cache-clear helpers. The cost tests already separate cold and warm cases.

**Risk Assessment:** LOW. The main risk is mis-attribution, and the tests are aimed at that.

## 06.55-07

**Summary:** The questionnaire builder is an application-owned example, not a package policy. The two-SELECT budget is a measured provider claim, with permission and hook work kept outside it.

**Strengths:**
- The formsets questionnaire is a definition demo (`examples/bootstrap5/formsets/models.py` is a different hierarchy). A new app avoids mixing those records.
- Seed discovery is catalogue-driven later; this plan calls `seed()` directly and does not pretend the feature menu already includes it.
- `grant_model_perms` is idempotent (`examples/bootstrap5/project/seeding.py:35-40`). Alice/Bob grants can be explicit without a new permission system.

**Concerns:**
- LOW: Threat T-06.55-17 still says tasks 07.2/07.3 assert the developer allowlist, while the task text correctly defers that to plan 14. Following the threat row could add developer grants in the feature seed before `ensure_developer_read_access` knows those models (`seeding.py:51-71`).

**Suggestions:**
- Strike the developer assertion from this plan's threat row so the executor follows the task, not the stale mitigation.

**Risk Assessment:** LOW. Schema, seed, and query boundaries are separable from page wiring.

## 06.55-08

**Summary:** This is the first real page integration, and the Cancel, success, and review-path fixes match the live view machinery. Template placement matches the existing body order.

**Strengths:**
- Update's inherited success key is `list` (`src/crud_views/lib/views/update.py:14-15`). Child ViewSets have no list, so `cv_success_key="detail"` is required.
- Origin-free Cancel uses `cv_cancel_key or cv_key`, defaulting to `list` (`src/crud_views/lib/view/base.py:139,1062-1068`). Setting `cv_cancel_key="detail"` is the actual fallback, not an origin-candidate list.
- Custom keys do not inherit a usable path by themselves. `CustomerNotesView` sets both `cv_key` and `cv_path` (`examples/bootstrap5/navbar_demo/views.py:116-119`). The review classes must do the same; `DetailView.cv_path` is `"detail"` (`src/crud_views/lib/views/detail.py:11`).
- `project/crud_views.html:10-14` already places `cv_navbar` after the breadcrumb and before the card. Replacing that block without `block.super` avoids also rendering the stable navbar.

**Concerns:**
- None material. Direct denied GETs and the bare tree update link are both assigned.

**Suggestions:**
- Keep review as a normal detail render with a distinct registered class. Do not add a review action executor.

**Risk Assessment:** LOW. The risky fallbacks are named and tied to existing methods.

## 06.55-09

**Summary:** Main-menu adoption is a catalogue migration, not a second feature list. The 27-destination baseline matches the current code, and shell controls stay outside the resolver.

**Strengths:**
- `features.py` has 23 `url_name` entries. `example_tags.py:22-39` inserts checklist, conditional-complex, and two queryset-conditional variants. That is the 27-link set.
- `notice-compose` is a real no-object custom target with `cv_key="compose"` and `cv_permission="add"` (`examples/bootstrap5/flash_messages/views.py:44-49`). It must not be parsed from the route string.
- `nav.html:32-41` owns language, username, and the CSRF logout form. Replacing only the grouped list preserves that shell.
- The reciprocal-doc gap is staged instead of weakening `test_doc_links.py`.

**Concerns:**
- None material. Between this plan and plan 11, the full examples suite is expected to fail the doc-link guard. That is documented.

**Suggestions:**
- Do not run the full examples suite as this plan's done signal. Use the focused command until 11.1.

**Risk Assessment:** LOW. The migration is explicit and reversible at the example layer.

## 06.55-10

**Summary:** Browser acceptance is aimed at the real example server, with a fail-closed runtime and an owned temporary database. The 25 UI rows match the spec.

**Strengths:**
- `06.55-UI-SPEC.md:241-265` has 25 consideration rows. The plan's matrix count is exact.
- Existing runners discover cached Playwright/Chromium and fail if missing (`tests/browser/theme-adoption.cjs:382-384`). Reusing that pattern is correct.
- `queryset_conditional_server.py` is a real example-project server analog, so the source-import and disposable-database instructions have a local pattern.
- First-click Bootstrap behavior is assigned here, after plan 05's synchronous initial classes. That is the right split because `toggle()` uses `getOrCreateInstance` (`adapters.js:130`).

**Concerns:**
- LOW / UNCHECKABLE: The cached Playwright and Chromium binaries are outside this repository. The plan cannot prove they exist from source. It does require a non-passing result when they are missing, which is the right gate.

**Suggestions:**
- Record the discovered runtime paths in the report. Do not hard-code a home-directory Playwright path into the new runner.

**Risk Assessment:** MEDIUM for execution environment, LOW for design. A missing browser must fail the phase; it must not be marked passed.

## 06.55-11

**Summary:** Documentation is tied to executable recipes and the unchanged reciprocal-link guard. The settings, identity, and missing-resolver contracts are written down where later readers will look.

**Strengths:**
- The catalogue anchor and live-demo backlink are completed here, after plan 09 enrolls the feature, and `test_doc_links.py` is run unchanged.
- The Vehicle/Car rule is documented as declared-model compatibility, with alias and narrowed-model exclusions. That matches plan 02 and `link_access.py:56-58`.
- Fresh-process execution of the documented settings snippets is stronger than a keyword check.
- Theme and JavaScript docs are required to state the Bootstrap `Collapse` prerequisite instead of implying that replacing the adapter is enough.

**Concerns:**
- None material. Measurements are limited to what plans 06 and 07 actually record.

**Suggestions:**
- State the ordinary-permission denial outcome from plan 01 in the same reference, once that outcome is pinned.

**Risk Assessment:** LOW. The main failure mode is stale examples, and the plan executes them.

## 06.55-12

**Summary:** The closing plan classifies the experimental surface, preserves non-opt-in output, and checks built archives. Packaging layout already includes new package files if they live under `src/crud_views`.

**Strengths:**
- Wheel packages are `src/crud_views` and siblings (`pyproject.toml:100-107`). New Python, templates, and static files under that tree ship without a new include rule. The required-member check is still the right proof.
- `noxfile.py:224-230` builds then runs `check_dist.py`. Appending the navigation check, and asserting `calls[-2:]`, matches that sequence.
- There is no `tests/test1/test_stability_doc.py` to update. A bounded inventory guard is the honest Phase 7 handoff.
- Preservation tests are aimed at pages without the mixin, which is the actual non-opt-in boundary.

**Concerns:**
- LOW: The wiring command hard-codes `.venv/bin/python`, while `nox` is a test extra (`pyproject.toml:71`). `task dev` installs that extra, but the command does not say what to do if this venv lacks `nox`.

**Suggestions:**
- If `.venv` cannot import `nox`, run the same assertion with the interpreter that already runs nox sessions. Do not install anything during the wiring check.

**Risk Assessment:** LOW. The gate is large, but each command is an existing suite plus an explicit archive check.

## 06.55-13

**Summary:** Existing theme guards are updated in place, with stable counts kept separate from the new installed tier. The arithmetic matches the current tests.

**Strengths:**
- Core defaults are 142 and effective defaults with workflow are 160 (`tests/test1/test_button_classes.py:321-329`, `tests/test1/test_theme_adoption_docs.py:335-336`). Adding 17 keys yields 159 without workflow and 177 with workflow.
- The Bootstrap data-attribute guard compares paths relative to `src/crud_views/templates` (`tests/test1/test_alerts.py:377-386`). `crud_views/experimental/navigation/navbar.html` is the correct allowlist entry.
- The allowlist is three dropdown templates today (`test_alerts.py:25-31`). One additional path, plus retained forbidden-path mutations, keeps the fence closed.
- Canonical docs currently say 142/160 (`docs/reference/buttons.md:304-329`). The plan updates that split instead of silently redefining stable counts.

**Concerns:**
- None material. Broken links to the new reference are deferred to plans 11 and 12, and this plan's verify command does not run strict docs.

**Suggestions:**
- Do not assert that `experimental_navigation.md` exists in this plan's tests.

**Risk Assessment:** LOW. This is guard maintenance, not a new registry.

## 06.55-14

**Summary:** Developer grants and observable logging are extracted before main-menu adoption. Both sit on existing example mechanisms.

**Strengths:**
- Developer reads are an explicit app/model map, not "all installed models" (`examples/bootstrap5/project/seeding.py:51-71`). Five new view permissions belong in that map.
- `test_developer.py:32-48` asserts an exact permission string and that every permission starts with `view_`. Expanding the expected set is the right regression.
- The library logger is application-owned. Configuring a console handler in example settings, with `propagate=False`, does not make the package install a handler.

**Concerns:**
- None material. Catalogue-wide seed coverage stays in plan 09, after this allowlist exists.

**Suggestions:**
- Do not grant the same models from `navigation_demo/seed.py`. That would race the allowlist.

**Risk Assessment:** LOW. The permission change is exact and the logging change is example-local.

## 06.55-15

**Summary:** German catalogues are updated after the UI strings exist, and the early 429 path is tested against the adopted shell. That is the right order.

**Strengths:**
- `429.html` extends `project/base.html`, which includes `nav.html` (`examples/bootstrap5/project/templates/project/429.html:1`, `project/base.html:44`). After plan 09, that render resolves `main`.
- `WriteRateLimitMiddleware.__call__` returns the 429 template before `get_response` (`examples/bootstrap5/project/ratelimit.py:30-34`). `resolver_match` is therefore absent on that path. The new test exercises the real middleware instead of inventing a `ResolverMatch`.
- The rate-limit middleware is appended after authentication in demo settings (`examples/bootstrap5/project/settings_demo.py:24-30`), so production has `request.user`. The direct-render fixture does not, which is why `AnonymousUser` belongs on that request.
- `EXAMPLE_APPS` is a real model-label guard (`examples/bootstrap5/test_i18n.py:66-107`). Adding `navigation_demo` there is the existing enrollment point.
- `polib` is already a test extra (`pyproject.toml:81`). No new extractor is required for this finite catalogue update.

**Concerns:**
- None material. The early-429 test must touch the database once `main` runs permission checks; the module's existing `django_db` pattern covers that if the new test is marked the same way.

**Suggestions:**
- Mark the new middleware test with `django_db`. Resolution of CRUD catalogue nodes will query.

**Risk Assessment:** LOW. Locale work is bounded, and the 429 regression is tied to a real template chain.

## Cross-plan assessment

The 15 plans still implement one opt-in experimental navigation surface: shared resolver, then registration, then renderers, example, and inventory. Wave order matches those dependencies. Cancel, review paths, settings import timing, missing `resolver_match`, class-count arithmetic, and the 429 shell all match current code rather than only the plans' own claims.

No earlier finding needs to be reopened. The only changes worth making before execution are small: pin ordinary-permission denial, correct plan 07's stale developer threat row, and mark the new 429 test `django_db`. None of those changes the architecture.

Overall risk: LOW. The phase is large, and plan 10's browser gate depends on a cache this review cannot certify, but the plans fail that gate closed instead of treating a missing browser as success.
