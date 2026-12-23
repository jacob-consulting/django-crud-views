---
schema_version: 1
open_count: 4
waived_count: 14
fixed_count: 63
total_count: 81
last_updated: 2026-12-23T18:53:56.359Z
---

# Broken Windows Ledger

> Cross-phase defect register. With `workflow.windows_enforce` enabled, `/gsd-ship` blocks while `open_count > 0`.
> Waive with `gsd-tools windows waive <id> "<reason>"` (reason required).
> Mark fixed with `gsd-tools windows fixed <id>`.

| id | phase | kind | file | line | description | status | reason | recorded_at | resolved_at |
|----|-------|------|------|------|-------------|--------|--------|-------------|-------------|
| 1 | 01 | deviation | tests/test1/test_card_label_mode_render.py |  | RequestFactory render helper sets resolver_match before recording valid RED evidence | fixed |  | 2026-10-26T11:03:49.854Z | 2026-10-26T11:04:00.477Z |
| 2 | 01 | deviation | tests/test1/test_card_label_mode_render.py |  | Task 2 was already green after Task 1; the expanded matrix was verified red against the exact pre-fix source and committed as tests only | fixed |  | 2026-10-26T11:03:49.979Z | 2026-10-26T11:04:00.593Z |
| 3 | 02 | skipped-test | tests/test1/test_assets.py | 332 | Existing CSP nonce roundtrip test skips on Django 5.2 because built-in CSP middleware requires Django 6.0 | waived | Explicitly deferred for the 06.15 ship gate: this CSP nonce test requires Django 6.0 and is skipped on Django 5.2. Keep the Django-version-specific coverage gap visible; follow up in a test-matrix maintenance task. | 2026-10-26T12:40:20.697Z | 2026-11-06T12:43:45.337Z |
| 4 | 02 | lint-warning | .planning/phases/02-form-key-grammar/deferred-items.md |  | Ruff 0.16.10 differs from manifest >=0.17,<0.18; global format reports seven pre-existing planning Markdown files | waived | Explicitly deferred for the 06.15 ship gate: the recorded Ruff version differs from the manifest and global formatting reports seven pre-existing planning files. Do not reformat unrelated planning artifacts as part of 06.15; reconcile tool version and formatting separately. | 2026-10-26T12:40:20.826Z | 2026-11-06T12:43:45.500Z |
| 5 | 06 | deviation | tests/js/list.filter.test.js | 159 | Pre-existing JS failure on locked jsdom 30.1.2: element-scoped '#cv-filter-toggle > span' selector returns null; Phase 06 JS gates stay red until fixed (06-01 deferred-items) | fixed |  | 2026-10-28T06:15:42.420Z | 2026-10-28T07:58:29.012Z |
| 6 | 06 | deviation | package-lock.json |  | npm audit: high-severity advisories in transitive dev-only undici; lockfile intentionally unchanged in Phase 06 (06-01 deferred-items) | waived | Explicitly deferred for the 06.15 ship gate: npm audit reported high-severity issues in transitive dev-only undici, and phase 06 intentionally left package-lock.json unchanged. Track dependency remediation separately; this waiver does not claim the advisories are resolved. | 2026-10-28T06:15:42.562Z | 2026-11-06T12:43:45.666Z |
| 7 | 06 | stub | src/crud_views/lib/crispy/buttons.py |  | Crispy layout form buttons pass no icon yet: icon/both modes (form floor set to icon or both) render no visible icon until 06-04 adds kind-default icons, icon= hooks and the missing-icon policy | fixed |  | 2026-10-28T06:36:10.760Z | 2026-10-28T07:04:38.892Z |
| 8 | 06 | stub | src/crud_views/lib/view/button_data.py |  | Form missing-icon policy not yet applied: an icon-mode form button whose icon is explicitly None/empty or unavailable renders hidden text only (no strict ValueError, no logged label fallback) until 06-06 adds the availability predicate and runtime policy | fixed |  | 2026-10-28T07:04:39.037Z | 2026-10-28T07:48:56.639Z |
| 9 | 06 | unrun-verify | .planning/phases/06-form-button-leaf/06-ACCEPTANCE.md |  | 06-09 human-check pending: hover tooltip (not observed in headless harness), visual quality in label/both/icon, screen-reader announcement and migration-prose readability | waived | Explicitly deferred for the 06.15 ship gate: phase 06-09 human checks for tooltip, visual modes, screen-reader announcement, and migration prose remain unperformed. Preserve this acceptance gap for a dedicated human verification follow-up; no pass is asserted. | 2026-10-28T08:48:15.158Z | 2026-11-06T12:43:45.821Z |
| 10 | 06.3 | unmet-truth | tests/test1/test_guardian_policy.py | 879 | CT-01 has candidate repair evidence: configured Car helper/list and published grant/revoke positives pass on all three series; AUTH-06-unclassified remains unresolved and independent review is pending. | fixed | CT-01 independently repaired and reviewed; AUTH-06 classifier fallback dismissed by recovered-source investigation (06.3-UNCLASSIFIED-REVIEW.md). | 2026-10-30T13:35:57.187Z | 2026-11-01T07:57:07.320Z |
| 11 | 06.3 | unmet-truth | .planning/phases/06.3-delete-protection-and-write-boundary-integrity-issue-282/06.3-GUARDIAN-REVIEW.md |  | GUA-01 precision backstop remains human_needed/insufficient_spec: normal int/UUID and exact configured-key tests pass, but no general custom-PK/coercion predicate was supplied. | waived | Maintainer authorized formal scope reconciliation on 2026-11-01: tested int/UUID/exact-key/queryset/alias predicate is the phase contract; broader custom-PK/cast/collation compatibility remains unverified follow-up in issue 286. Not a universal precision pass. | 2026-10-30T13:36:14.791Z | 2026-11-01T07:57:07.320Z |
| 12 | 06.3 | deviation | tests/test1/test_delete.py | 1397 | Plan 13 synthetic deletion metadata fixtures now supply declaring field owners; directly impacted compatibility correction verified on Django 4.2 and 6.0. | fixed |  | 2026-10-30T23:41:34.442Z | 2026-10-30T23:41:41.882Z |
| 13 | 06.3 | deviation | src/crud_views/lib/deletion.py | 258 | Fixed absent nullable parent joins in _native_parent_rows alongside inspection; prevents unrelated null-key parent deletion. | fixed |  | 2026-10-30T23:46:34.873Z | 2026-10-30T23:47:17.135Z |
| 14 | 06.3 | deviation | .planning/phases/06.3-delete-protection-and-write-boundary-integrity-issue-282/16-evidence/check.py |  | Plan 16 checker now independently validates overlapping package and imported-module hashes; original capture checker retained and 11 invalid variants rejected. | fixed |  | 2026-10-31T00:00:58.208Z | 2026-10-31T00:01:09.404Z |
| 15 | 06.3 | deviation | .planning/phases/06.3-delete-protection-and-write-boundary-integrity-issue-282/16-evidence/check.py |  | Plan 16 JUnit reconciliation now handles class-qualified full-suite nodes; copied class controls pass and mismatches reject, without repeating unchanged product suites. | fixed |  | 2026-10-31T00:05:45.859Z | 2026-10-31T00:05:46.035Z |
| 16 | 06.3 | unmet-truth | src/crud_views/static/crud_views/js/modal.js | 43 | UI-F01: real keyboard invalid/blocked 422 modal replacement leaves focus on BODY until next Tab; Close also leaves BODY. Newly observed on unchanged baseline JS; independent severity/remediation review required. | fixed | UI-F01/CR-04 and CR-05 repaired; current twelve-case browser evidence source-validated and owner keyboard review accepted. | 2026-10-31T00:26:22.293Z | 2026-11-01T07:57:07.320Z |
| 17 | 06.3 | unrun-verify | .planning/phases/06.3-delete-protection-and-write-boundary-integrity-issue-282/06.3-GAP-REVIEW.md |  | Plan 17 final human checks pending for all twelve individually tracked IDs: GUA-precision, four unclassified predicates, four prohibitions and UI-01/02/03. Design approval does not answer these final questions. | fixed | All twelve owner responses preserved; four detector flags dismissed after investigation; bounded precision predicate established and broader scope deferred to issue 286 under formal reconciliation. | 2026-10-31T00:26:22.432Z | 2026-11-01T07:57:07.320Z |
| 18 | 06.4 | deviation | .planning/phases/06.4-conditional-and-formset-correctness-lifecycle/06.4-01-SUMMARY.md |  | Sequential execution preserves required prior-phase HEAD; FSET-02 remains pending later lifecycle plans. | fixed |  | 2026-11-01T10:52:17.888Z | 2026-11-01T10:53:29.098Z |
| 19 | 06.4 | deviation | tests/test1/test_conditional_persistence.py |  | Disabled ImageField reference-only fixture uses native initial=None/no-change because validating a nonempty disabled image initial requires Pillow; production image validation remains unchanged. | fixed |  | 2026-11-01T11:10:51.632Z | 2026-11-01T11:11:17.692Z |
| 20 | 06.4 | deviation | .planning/phases/06.4-conditional-and-formset-correctness-lifecycle/15-evidence/run.py | 984 | WR-03: aggregate checker accepts missing or contradictory corruption subprocess evidence; independent security T22/T28/T33 remains blocking | waived | Explicitly deferred for the 06.15 ship gate: WR-03 evidence checker gap and referenced security findings T22/T28/T33 remain unresolved. Track a dedicated phase 06.4 evidence/security follow-up; this waiver does not claim the checks are safe or complete. | 2026-11-01T17:22:40.240Z | 2026-11-06T12:43:45.979Z |
| 21 | 06.4 | deviation | .planning/phases/06.4-conditional-and-formset-correctness-lifecycle/15-evidence/run.py | 857 | WR-04: aggregate checker omits conditional screenshot inventory/hash contract; security T22/T33 high and T31 medium remain open | waived | Explicitly deferred for the 06.15 ship gate: WR-04 screenshot inventory/hash contract gap and referenced security findings T22/T33/T31 remain unresolved. Track a dedicated phase 06.4 evidence/security follow-up; this waiver does not claim the checks are safe or complete. | 2026-11-01T17:22:40.406Z | 2026-11-06T12:43:46.147Z |
| 22 | 06.5 | deviation | tests/test1/test_form_buttons_golden.py | 268 | Required raw Django 6.0 full gate fails the pre-existing crispy-floor wrapper golden; no deselection or waiver applied. | waived | User explicitly authorized existing CRISPY_FLOOR_DESELECT for only test_form_buttons_golden.py::test_filter_form_baseline and multicore rerun on 2026-11-02. Reconciled plan09 command passed 8328 tests with -n 4 in 256.14s, zero skips/failures; companion controls and Django6 CSP executed. Separate 09-evidence/django60-floor-multicore.log/xml; original django60.log remains byte-identical to de61f3c with 1 failed, 8328 passed. Wrapper mismatch not fixed; no other exclusion or install authorized. | 2026-11-02T13:17:44.247Z | 2026-11-02T13:51:14.237Z |
| 23 | 06.6 | unrun-verify | .planning/phases/06.6-theme-adoption-seams-from-the-tabler-sync/06.6-06-PLAN.md |  | Task 06-02 real companion capture/check blocked: pytest, pytest-django and pytest-xdist absent; source HEAD externally advanced from pinned revision. | fixed |  | 2026-11-02T21:10:26.684Z | 2026-11-02T21:25:49.151Z |
| 24 | 06.7 | deviation | src/crud_views/lib/crispy/form.py |  | Share one cancel context during button rendering to prevent duplicate destination state evaluation while preserving custom kwargs hooks. | fixed |  | 2026-11-03T16:41:44.156Z | 2026-11-03T16:41:52.777Z |
| 25 | 06.7 | deviation | tests/test1/test_crispy_buttons.py |  | Authorize list destinations locally in 17 presentation cases whose pre-plan fixtures lacked the permission required for visible Cancel. | fixed |  | 2026-11-03T16:41:44.314Z | 2026-11-03T16:41:52.936Z |
| 26 | 06.7 | deviation | tests/test1/test_cancel_permissions.py |  | Migrate selector fallback diagnostic to automatic defaults while retaining explicit static invalid-fallback coverage. | fixed |  | 2026-11-03T16:54:56.249Z | 2026-11-03T16:55:04.782Z |
| 27 | 06.7 | deviation | tests/test1/test_cancel_navigation.py |  | Isolate late-registration fixture registry so it cannot contaminate the registered-form inventory. | fixed |  | 2026-11-03T16:54:56.421Z | 2026-11-03T16:55:04.913Z |
| 28 | 06.7 | deviation | tests/test1/test_form_button_docs.py |  | Cancel-present documentation fixtures now grant view permission; three legacy add-only fixture failures fixed and verified in 34-test recipe selection. | fixed |  | 2026-11-03T17:03:26.320Z | 2026-11-03T17:04:29.345Z |
| 29 | 06.7 | deviation | src/crud_views/lib/crispy/form.py | 92 | Plan05 final matrix exposed standalone custom Cancel kwargs regression plus remaining exact-link/permission fixtures; scoped plan01/02 repair preserves bound policy and passed 334 focused tests. | fixed |  | 2026-11-03T18:10:58.862Z | 2026-11-03T18:13:00.670Z |
| 30 | 06.7 | unrun-verify | .planning/phases/06.7-dynamic-cancel-navigation-and-origin-query-state/06.7-ACCEPTANCE.md |  | Human keyboard, focus and visual Cancel acceptance plus UI consideration confirmation remain pending; automated browser results do not supply human acceptance. | fixed |  | 2026-11-03T18:10:59.020Z | 2026-11-03T19:53:19.111Z |
| 31 | 06.7 | deviation | tests/test1/test_cancel_state.py |  | Plan05 Django4.2 replay required explicit filter helpers and removal of filtering metadata from plain-list fixtures; 83 focused tests pass on4.2 and5.2 with product unchanged. | fixed |  | 2026-11-03T18:17:50.004Z | 2026-11-03T18:17:50.177Z |
| 32 | 06.9 | deviation | src/crud_views/lib/views/delete.py |  | Resolved in 5169325: preserve custom QuerySet.get Http404 and bind mounted SCRIPT_NAME; final 819-test suite passes. | fixed |  | 2026-11-04T10:12:29.437Z | 2026-11-04T10:12:55.657Z |
| 33 | 06.10 | skipped-test | tests/test1/test_assets.py | 332 | Existing Django 6-only CSP roundtrip skips on Django 5.2; this runtime-specific skip is outside the delete-preview change. | fixed |  | 2026-11-04T21:29:51.737Z | 2026-11-04T21:30:19.548Z |
| 34 | 06.10 | unrun-verify | .planning/phases/06.10-simplify-protected-object-previews-and-cap-total-displayed-o/06.10-ACCEPTANCE.md |  | Human stock/copied page/modal presentation, keyboard acceptance and UI kind confirmation remain pending at the normal end-of-phase check. | fixed |  | 2026-11-04T21:30:19.709Z | 2026-11-05T09:25:26.031Z |
| 35 | 06.16 | deviation | tests/test1/od/test_help_text_policy.py |  | Plan 02 task 2 is test-only expansion of task 1 behavior; no separate failing RED or production GREEN commit was needed. | fixed |  | 2026-11-06T19:15:57.137Z | 2026-11-06T19:16:25.752Z |
| 36 | 06.17 | deviation | docs/reference/javascript.md |  | Task 1 documentation edits began before RED evidence classifier approval; actual pre-edit report subsequently approved, final executable recipes and all regression gates pass. | waived | Independent deep review found no product defect: genuine pre-edit failures were preserved and later classifier-approved; final executable recipe and full regression checks pass. Accept the documentation-only ordering exception while retaining the historical violation; no retroactive compliance claimed. | 2026-11-07T10:17:20.705Z | 2026-11-07T10:25:35.767Z |
| 37 | 06.18 | deviation | src/crud_views/lib/ancestors.py |  | Interim (06.18-01): nested endpoints outside the core list/detail/create/update/delete families without an exact actions entry perform no ancestor work until 06.18-02 Task 2 adds the finite family table and custom-declaration guards | fixed |  | 2026-11-08T17:34:13.035Z | 2026-11-08T18:15:32.509Z |
| 38 | 06.18 | deviation | tests/test1/test_authorization_matrix.py |  | Interim (06.18-03): eight legacy Guardian authorization modules still declare/patch the removed cv_guardian_parent_* fields (1044 setup errors, 5 monkeypatch AttributeErrors, 2 removed-name manage assertions) and 3 test_guardian.py cases assert child-view fallback relaxing the Publisher ancestor (H2-removed/H2-semantics); fixture/expectation migration owned by 06.18-08 | fixed |  | 2026-11-08T18:42:19.870Z | 2026-11-08T21:26:13.660Z |
| 39 | 06.18 | deviation | tests/test1/test_resource_views.py |  | Interim (06.18-04): with ancestry before has_permission(), test_resource_views.py::test_nested_detail_scoped_to_parent_404 now returns 403 (S3 viewer lacks Publisher view) instead of the masked Resource-loader 404; it joins the 3 open H1-resource rows owned by 06.18-05 Task 2 (Publisher-view + Resource-view actor migration) | fixed |  | 2026-11-08T19:18:23.782Z | 2026-11-08T19:47:55.487Z |
| 40 | 06.18 | unmet-truth | src/crud_views/lib/view/base.py |  | Found during 06.18-06: CrudView.get_context_data applies _scope_child_queryset only when object_list is not a keyword; django-filter's BaseFilterView.get passes object_list=..., so a nested ListViewTableFilterMixin list whose get_queryset omits the parent filter lists other parents' rows (ANCE-05, 06.18-05 seam; see deferred-items.md). Default ViewSet querysets already filter. | fixed |  | 2026-11-08T20:21:21.236Z | 2026-11-08T20:57:48.948Z |
| 41 | 06.18 | deviation | tests/test1/test_ancestor_resolution.py |  | 06.18-12: filtered fixtures gained the documented formhelper_class; crispy-forms < 2.7 (Django 4.2 env, 6.0 crispy floor) cannot render a filter form without one (5829cae7) | fixed |  | 2026-11-08T23:03:55.290Z | 2026-11-08T23:04:01.046Z |
| 42 | 06.18 | deviation | tests/test1/test_ancestor_databases.py |  | 06.18-12: Django 4.2 AdminEmailHandler error report read the refused queryset after the refusal; module no-ops the handler so no-shard-SQL captures measure package work (5829cae7) | fixed |  | 2026-11-08T23:03:55.439Z | 2026-11-08T23:04:01.260Z |
| 43 | 06.18 | deviation | .planning/phases/06.18-ancestor-authorization-for-nested-viewsets/06.18-COSTS.md |  | COSTS.md not refreshed by quick 261109-bf5: plain cold totals pre-fix and Guardian guard/rest split predates WR-01 76fdc7ff; refresh from evidence/261109-bf5/cost-observations (deferred-items.md) | fixed |  | 2026-11-09T08:31:39.895Z | 2026-11-09T08:48:22.336Z |
| 44 | 06.25.1 | deviation | tests/test1/test_theme_adoption_docs.py | 231 | Fixed additional executed documentation inventory guard from 88/98 to 90/100 after full regression exposed stale expected counts; resolved in plan 06.25.1-01. | fixed |  | 2026-11-11T20:23:28.724Z | 2026-11-11T20:24:02.160Z |
| 45 | 06.27 | deviation | .planning/STATE.md |  | Plan 01 repaired unreadable Plan: Not started to numeric plan position; SDK advanced to Plan 02. | fixed |  | 2026-11-12T11:29:15.543Z | 2026-11-12T11:29:37.430Z |
| 46 | 06.27 | deviation | src/crud_views/lib/conditional/group.py |  | Value-group runtime validation moved before native cleaning to reject lazy callable choices and disarm request-added optional fields; fixed in a2609d0d. | fixed |  | 2026-11-12T11:44:56.021Z | 2026-11-12T11:44:56.243Z |
| 47 | 06.27 | deviation | src/crud_views/lib/conditional/group.py |  | Value activation now honors replacement mappings returned by inherited clean; fixed in e332bf04. | fixed |  | 2026-11-12T11:44:56.405Z | 2026-11-12T11:44:56.596Z |
| 48 | 06.29 | deviation | tests/test1/test_crispy_columns.py |  | Task 3 compatibility tests were already green after Task 1; no new behavior implementation or fabricated RED was needed. | fixed |  | 2026-11-12T13:46:50.921Z | 2026-11-12T13:47:36.024Z |
| 49 | 06.58 | deviation | tests/test1/test_button_classes_templates.py |  | Wave 1 full regression exposed three stale experimental toggle expectations across two test files; synchronized exact p-2 default and all 127 tests in both files passed (f5ec9a80). | fixed |  | 2026-12-02T12:37:00.818Z | 2026-12-02T12:37:00.974Z |
| 50 | 06.58 | deviation | tests/browser/experimental-navigation.cjs |  | Focused/full reports shared screenshot paths and could invalidate one another; separated screenshots by selection, reran N/S/B, and cross-validated both saved reports (fefc52a6). | fixed |  | 2026-12-02T12:37:01.126Z | 2026-12-02T12:37:01.282Z |
| 51 | 06.59 | deviation | .planning/phases/06.59-resolve-all-sonarqube-findings-before-phase-07-426/evidence/04-02.json |  | Plan 04 task 2 nested conftest startup ordering: exact explicit-module invocation fails before Django initialization; equivalent directory collection selects and passes all 187 required cases. | fixed |  | 2026-12-02T19:07:07.446Z | 2026-12-02T19:07:12.775Z |
| 52 | 06.59 | stub | examples/bootstrap5/locale/de/LC_MESSAGES/django.po | 1507 | Pre-existing catalogue msgid The Tabler theme demo is coming soon. was preserved unchanged by metadata-only source-reference repair; no plan-12 implementation placeholder. | waived | Existing intentional fallback for unset independent TABLER_DEMO_URL in untouched theming view/template; external-demo setup is outside plan12 and no new implementation placeholder or broken local behavior was introduced. | 2026-12-02T20:45:29.751Z | 2026-12-02T20:46:43.404Z |
| 53 | 06.59 | stub | superpowers/specs/2026-11-14-manage-page-mockup.html | 190 | Preserved historical create-view illustrative attributes, intentionally abbreviated in the static design mockup; not a product implementation gap. | waived | Intentional original static design abbreviation: the approved remediation preserves illustrative values, not a production data source; complete property rendering is already separate shipped product behavior. | 2026-12-02T21:11:15.875Z | 2026-12-02T21:11:35.744Z |
| 54 | 06.59 | stub | superpowers/specs/2026-11-14-manage-page-mockup.html | 201 | Preserved historical update-view illustrative attributes, intentionally abbreviated in the static design mockup; not a product implementation gap. | waived | Intentional original static design abbreviation: the approved remediation preserves illustrative values, not a production data source; complete property rendering is already separate shipped product behavior. | 2026-12-02T21:11:16.020Z | 2026-12-02T21:11:35.886Z |
| 55 | 06.59 | stub | superpowers/specs/2026-11-14-manage-page-mockup.html | 212 | Preserved historical delete-view illustrative attributes, intentionally abbreviated in the static design mockup; not a product implementation gap. | waived | Intentional original static design abbreviation: the approved remediation preserves illustrative values, not a production data source; complete property rendering is already separate shipped product behavior. | 2026-12-02T21:11:16.161Z | 2026-12-02T21:11:36.037Z |
| 56 | 06.59 | skipped-test | tests/test1/test_access_trace_user_fields.py | 51 | UUID username precedence collision with this model integer PK is inapplicable; existing bare return now reports an explicit pytest.skip. | waived | Intentional existing nonapplicability: a UUID username cannot equal this dynamic model integer primary key; the integer collision case still executes and passes. Plan17 explicitly requires preserved typed-actor skips; this only makes the original bare-return case visible. | 2026-12-02T21:49:42.273Z | 2026-12-02T21:49:55.352Z |
| 57 | 06.59 | deviation | tests/test1/test_guardian_content_types.py | 31 | Plan25 ct_routes initially erased shipped registrations loaded by its first request; existing fixture dependency now preserves them, proven by original/current ordered request regression. | fixed |  | 2026-12-02T23:15:49.701Z | 2026-12-02T23:16:25.769Z |
| 58 | 06.59 | deviation | .planning/phases/06.59-resolve-all-sonarqube-findings-before-phase-07-426/evidence/30-01.json |  | Plan30 task1 exact module command fails before Django configuration; proven directory collection with audited identical 244-nodeid four-module selection passes, original failure logs retained and shared conftest unchanged. | fixed |  | 2026-12-02T23:57:39.693Z | 2026-12-02T23:57:49.747Z |
| 59 | 06.59 | deviation | .planning/phases/06.59-resolve-all-sonarqube-findings-before-phase-07-426/06.59-REVIEW-runtime.md |  | Plan34 exact final-range whitespace check exposed six historical review-report EOF blank lines; independent reviewer normalized EOF only, refreshed hash references and final exact checks passed. | fixed |  | 2026-12-03T04:49:16.949Z | 2026-12-03T04:49:17.085Z |
| 60 | 06.65 | unrun-verify | .github/workflows/downstream.yml |  | Pending authenticated observation of red-run uploaded job summaries; reporter steps and visible warning annotations verified. | fixed |  | 2026-12-04T09:53:55.022Z | 2026-12-04T10:37:00.508Z |
| 61 | 06.65 | unrun-verify | .github/workflows/downstream.yml |  | Pending literal red-stage PR merge-box observation; successful effective-main-rule reads and MERGEABLE API evidence show nonrequired canaries. | fixed |  | 2026-12-04T09:53:55.111Z | 2026-12-04T10:37:00.593Z |
| 62 | 06.61 | deviation | tests/test1/od/conftest.py |  | Direct nested pytest collection precedes Django setup; equivalent parent-directory selection ran all 192 assigned tests. | fixed |  | 2026-12-04T06:22:56.554Z | 2026-12-04T06:23:05.687Z |
| 63 | 06.61 | deviation | tests/test1/test_i18n.py |  | Task 3 adds template-removal regression to the existing plan-owned i18n module; verified and committed. | fixed |  | 2026-12-04T06:22:56.637Z | 2026-12-04T06:23:05.772Z |
| 64 | 06.61 | deviation | tests/test1/test_migrations.py |  | Migration regression uses state dictionary field identities and a transactional SQLite fixture; all four migration tests and the 279-test workflow selection pass. | fixed |  | 2026-12-04T06:34:57.633Z | 2026-12-04T06:35:16.962Z |
| 65 | 06.61 | deviation | noxfile.py |  | Resolved: collect i18n focused regressions from tests/test1 using module keywords to avoid pre-existing nested conftest loading before Django settings | fixed |  | 2026-12-04T06:57:29.274Z | 2026-12-04T06:57:48.968Z |
| 66 | 06.66 | deviation | tests/test1/test_stability_doc.py |  | Updated the owner-diagnostic mutation to locate its exact moved header after approved declarations introduced multiple groups per module. | fixed |  | 2026-12-05T13:15:28.374Z | 2026-12-05T13:15:52.627Z |
| 67 | 06.66 | deviation | tests/test1/test_delete_provenance.py |  | Task 02-02 characterizes already-implemented public execution semantics: nine focused cases passed before documentation edits; no runtime behavior change or fabricated RED evidence was needed. | fixed |  | 2026-12-05T13:53:38.872Z | 2026-12-05T13:54:59.889Z |
| 68 | 06.66 | deviation | tests/test1/test_label_mode_docs.py |  | Updated two old FilterContextButton import-string assertions after canonicalizing the context-button reference; 16 label documentation tests pass. | fixed |  | 2026-12-05T14:04:56.835Z | 2026-12-05T14:05:30.767Z |
| 69 | 06.66 | deviation | tests/test1/test_stability_doc.py |  | Restricted fragment import validation to crud_views statements after unrelated JavaScript import syntax failed; all fence labels remain scanned and the regression passes. | fixed |  | 2026-12-05T14:04:56.923Z | 2026-12-05T14:05:30.856Z |
| 70 | 06.67 | unrun-verify | .planning/phases/06.67-restructure-the-1-0-migration-guide-so-upgraders-start-with/06.67-ACCEPTANCE.md |  | Human readability review passed in end-of-phase UAT. | fixed | User explicitly replied "pass"; see 06.67-UAT.md. Original phase-branch ID 66, remapped on wave integration. | 2026-12-05T12:27:23.489Z | 2026-12-05T13:19:50Z |
| 71 | 06.67 | unmet-truth | .planning/phases/06.67-restructure-the-1-0-migration-guide-so-upgraders-start-with/06.67-ACCEPTANCE.md |  | Open integration obligation: remove migration CardAction exemption when 06.66 guard is integrated; actual guard absent at observed 4b7201aaca8c0fdcdfbf30f32fd7978e599f9c89. | fixed |  | 2026-12-05T12:27:23.573Z | 2026-12-05T15:21:30.316Z |
| 72 | 06.67 | skipped-test | tests/test1/test_i18n_guard.py |  | Existing 28 real-checkout/gettext cases require CV_I18N_REAL=1 and were skipped in the ordinary full-suite acceptance; no gettext verification claimed. | open |  | 2026-12-05T12:36:21.528Z |  |
| 73 | 06.67 | skipped-test | tests/test1/test_access_trace_user_fields.py | 51 | Existing UUID username/integer-PK collision case is inapplicable and skipped; no new skip directive introduced by 06.67. | open |  | 2026-12-05T12:36:21.614Z |  |
| 74 | 06.69 | skipped-test | tests/test1/test_stability_doc.py | 480 | Temporary import exception parametrization has no cases after the final 06.69 exception is removed; retired helper imports have explicit passing positive and negative guards. | fixed |  | 2026-12-05T22:34:40.828Z | 2026-12-06T08:04:47.251Z |
| 75 | 07.2 | unrun-verify | .planning/phases/07.2-test-the-declared-dependency-floors-in-ci-and-document-them/07.2-01-PLAN.md |  | Plan 07.2-01 recorder-on full candidate-floor acceptance is unrun: recorder-off failed and a Pydantic >=2.9.0 candidate conflicts with the preserved manage_report_floor pin ==2.2.1. | fixed |  | 2026-12-05T22:11:33.148Z | 2026-12-05T22:58:52.962Z |
| 76 | 07.2 | unrun-verify | .planning/phases/07.2-test-the-declared-dependency-floors-in-ci-and-document-them/07.2-VALIDATION.md |  | Issue #448 AC1 and AC2 hosted confirmation pending: exact c326260301b099247a99f44d510ebdef1847fd9a tests.yml query succeeded with no run. Require completed successful dependency-floors job, all thirteen versions and both recorder passes; local full evidence does not substitute. | fixed |  | 2026-12-06T00:24:52.632Z | 2026-12-06T08:41:31.262Z |
| 77 | 07.3 | skipped-test | tests/test1/test_i18n_guard.py | 24 | Phase 07.3 ordinary full-suite run retains 28 opt-in real-checkout/gettext skips requiring CV_I18N_REAL=1; no gettext verification or new skip directive is claimed. | open |  | 2026-12-06T19:43:36.597Z |  |
| 78 | 07.3 | skipped-test | tests/test1/test_access_trace_user_fields.py | 51 | Phase 07.3 retains the existing inapplicable UUID username/integer-PK collision skip; no new skip directive is introduced. | open |  | 2026-12-06T19:43:36.687Z |  |
| 79 | 07.3 | deviation | tests/test1/test_action_menus_card.py |  | Plan 07.3-01 omitted six existing modules with stale card-class expectations; eight literal-only corrections preserve assertions and pass the final 22040-test full suite. | fixed |  | 2026-12-06T19:49:45.746Z | 2026-12-06T19:49:45.858Z |
| 80 | 08.3 | deviation | tests/test1/test_navbar_costs.py |  | Seven navbar requests used raising destination state overrides. Three spies in test_navbar_costs.py and test_navbar_templates.py now observe the inherited default. All 615 navbar checks passed. | fixed |  | 2026-12-23T18:04:08.613Z | 2026-12-23T18:06:09.256Z |
| 81 | 08.3 | deviation | tests/test1/test_permissions_and_access_docs.py | 58 | The Django 4.2 nox environment could not collect the guide tests with a YAML import. The navigation test now reads the Core views section directly. All ten checks passed on four Django versions. | fixed |  | 2026-12-23T18:53:50.662Z | 2026-12-23T18:53:56.359Z |

````json
[
  {
    "id": 1,
    "kind": "deviation",
    "phase": "01",
    "file": "tests/test1/test_card_label_mode_render.py",
    "line": null,
    "description": "RequestFactory render helper sets resolver_match before recording valid RED evidence",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-10-26T11:03:49.854Z",
    "resolved_at": "2026-10-26T11:04:00.477Z"
  },
  {
    "id": 2,
    "kind": "deviation",
    "phase": "01",
    "file": "tests/test1/test_card_label_mode_render.py",
    "line": null,
    "description": "Task 2 was already green after Task 1; the expanded matrix was verified red against the exact pre-fix source and committed as tests only",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-10-26T11:03:49.979Z",
    "resolved_at": "2026-10-26T11:04:00.593Z"
  },
  {
    "id": 3,
    "kind": "skipped-test",
    "phase": "02",
    "file": "tests/test1/test_assets.py",
    "line": 332,
    "description": "Existing CSP nonce roundtrip test skips on Django 5.2 because built-in CSP middleware requires Django 6.0",
    "status": "waived",
    "reason": "Explicitly deferred for the 06.15 ship gate: this CSP nonce test requires Django 6.0 and is skipped on Django 5.2. Keep the Django-version-specific coverage gap visible; follow up in a test-matrix maintenance task.",
    "recorded_at": "2026-10-26T12:40:20.697Z",
    "resolved_at": "2026-11-06T12:43:45.337Z"
  },
  {
    "id": 4,
    "kind": "lint-warning",
    "phase": "02",
    "file": ".planning/phases/02-form-key-grammar/deferred-items.md",
    "line": null,
    "description": "Ruff 0.16.10 differs from manifest >=0.17,<0.18; global format reports seven pre-existing planning Markdown files",
    "status": "waived",
    "reason": "Explicitly deferred for the 06.15 ship gate: the recorded Ruff version differs from the manifest and global formatting reports seven pre-existing planning files. Do not reformat unrelated planning artifacts as part of 06.15; reconcile tool version and formatting separately.",
    "recorded_at": "2026-10-26T12:40:20.826Z",
    "resolved_at": "2026-11-06T12:43:45.500Z"
  },
  {
    "id": 5,
    "kind": "deviation",
    "phase": "06",
    "file": "tests/js/list.filter.test.js",
    "line": 159,
    "description": "Pre-existing JS failure on locked jsdom 30.1.2: element-scoped '#cv-filter-toggle > span' selector returns null; Phase 06 JS gates stay red until fixed (06-01 deferred-items)",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-10-28T06:15:42.420Z",
    "resolved_at": "2026-10-28T07:58:29.012Z"
  },
  {
    "id": 6,
    "kind": "deviation",
    "phase": "06",
    "file": "package-lock.json",
    "line": null,
    "description": "npm audit: high-severity advisories in transitive dev-only undici; lockfile intentionally unchanged in Phase 06 (06-01 deferred-items)",
    "status": "waived",
    "reason": "Explicitly deferred for the 06.15 ship gate: npm audit reported high-severity issues in transitive dev-only undici, and phase 06 intentionally left package-lock.json unchanged. Track dependency remediation separately; this waiver does not claim the advisories are resolved.",
    "recorded_at": "2026-10-28T06:15:42.562Z",
    "resolved_at": "2026-11-06T12:43:45.666Z"
  },
  {
    "id": 7,
    "kind": "stub",
    "phase": "06",
    "file": "src/crud_views/lib/crispy/buttons.py",
    "line": null,
    "description": "Crispy layout form buttons pass no icon yet: icon/both modes (form floor set to icon or both) render no visible icon until 06-04 adds kind-default icons, icon= hooks and the missing-icon policy",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-10-28T06:36:10.760Z",
    "resolved_at": "2026-10-28T07:04:38.892Z"
  },
  {
    "id": 8,
    "kind": "stub",
    "phase": "06",
    "file": "src/crud_views/lib/view/button_data.py",
    "line": null,
    "description": "Form missing-icon policy not yet applied: an icon-mode form button whose icon is explicitly None/empty or unavailable renders hidden text only (no strict ValueError, no logged label fallback) until 06-06 adds the availability predicate and runtime policy",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-10-28T07:04:39.037Z",
    "resolved_at": "2026-10-28T07:48:56.639Z"
  },
  {
    "id": 9,
    "kind": "unrun-verify",
    "phase": "06",
    "file": ".planning/phases/06-form-button-leaf/06-ACCEPTANCE.md",
    "line": null,
    "description": "06-09 human-check pending: hover tooltip (not observed in headless harness), visual quality in label/both/icon, screen-reader announcement and migration-prose readability",
    "status": "waived",
    "reason": "Explicitly deferred for the 06.15 ship gate: phase 06-09 human checks for tooltip, visual modes, screen-reader announcement, and migration prose remain unperformed. Preserve this acceptance gap for a dedicated human verification follow-up; no pass is asserted.",
    "recorded_at": "2026-10-28T08:48:15.158Z",
    "resolved_at": "2026-11-06T12:43:45.821Z"
  },
  {
    "id": 10,
    "kind": "unmet-truth",
    "phase": "06.3",
    "file": "tests/test1/test_guardian_policy.py",
    "line": 879,
    "description": "CT-01 has candidate repair evidence: configured Car helper/list and published grant/revoke positives pass on all three series; AUTH-06-unclassified remains unresolved and independent review is pending.",
    "status": "fixed",
    "reason": "CT-01 independently repaired and reviewed; AUTH-06 classifier fallback dismissed by recovered-source investigation (06.3-UNCLASSIFIED-REVIEW.md).",
    "recorded_at": "2026-10-30T13:35:57.187Z",
    "resolved_at": "2026-11-01T07:57:07.320Z"
  },
  {
    "id": 11,
    "kind": "unmet-truth",
    "phase": "06.3",
    "file": ".planning/phases/06.3-delete-protection-and-write-boundary-integrity-issue-282/06.3-GUARDIAN-REVIEW.md",
    "line": null,
    "description": "GUA-01 precision backstop remains human_needed/insufficient_spec: normal int/UUID and exact configured-key tests pass, but no general custom-PK/coercion predicate was supplied.",
    "status": "waived",
    "reason": "Maintainer authorized formal scope reconciliation on 2026-11-01: tested int/UUID/exact-key/queryset/alias predicate is the phase contract; broader custom-PK/cast/collation compatibility remains unverified follow-up in issue 286. Not a universal precision pass.",
    "recorded_at": "2026-10-30T13:36:14.791Z",
    "resolved_at": "2026-11-01T07:57:07.320Z"
  },
  {
    "id": 12,
    "kind": "deviation",
    "phase": "06.3",
    "file": "tests/test1/test_delete.py",
    "line": 1397,
    "description": "Plan 13 synthetic deletion metadata fixtures now supply declaring field owners; directly impacted compatibility correction verified on Django 4.2 and 6.0.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-10-30T23:41:34.442Z",
    "resolved_at": "2026-10-30T23:41:41.882Z"
  },
  {
    "id": 13,
    "kind": "deviation",
    "phase": "06.3",
    "file": "src/crud_views/lib/deletion.py",
    "line": 258,
    "description": "Fixed absent nullable parent joins in _native_parent_rows alongside inspection; prevents unrelated null-key parent deletion.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-10-30T23:46:34.873Z",
    "resolved_at": "2026-10-30T23:47:17.135Z"
  },
  {
    "id": 14,
    "kind": "deviation",
    "phase": "06.3",
    "file": ".planning/phases/06.3-delete-protection-and-write-boundary-integrity-issue-282/16-evidence/check.py",
    "line": null,
    "description": "Plan 16 checker now independently validates overlapping package and imported-module hashes; original capture checker retained and 11 invalid variants rejected.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-10-31T00:00:58.208Z",
    "resolved_at": "2026-10-31T00:01:09.404Z"
  },
  {
    "id": 15,
    "kind": "deviation",
    "phase": "06.3",
    "file": ".planning/phases/06.3-delete-protection-and-write-boundary-integrity-issue-282/16-evidence/check.py",
    "line": null,
    "description": "Plan 16 JUnit reconciliation now handles class-qualified full-suite nodes; copied class controls pass and mismatches reject, without repeating unchanged product suites.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-10-31T00:05:45.859Z",
    "resolved_at": "2026-10-31T00:05:46.035Z"
  },
  {
    "id": 16,
    "kind": "unmet-truth",
    "phase": "06.3",
    "file": "src/crud_views/static/crud_views/js/modal.js",
    "line": 43,
    "description": "UI-F01: real keyboard invalid/blocked 422 modal replacement leaves focus on BODY until next Tab; Close also leaves BODY. Newly observed on unchanged baseline JS; independent severity/remediation review required.",
    "status": "fixed",
    "reason": "UI-F01/CR-04 and CR-05 repaired; current twelve-case browser evidence source-validated and owner keyboard review accepted.",
    "recorded_at": "2026-10-31T00:26:22.293Z",
    "resolved_at": "2026-11-01T07:57:07.320Z"
  },
  {
    "id": 17,
    "kind": "unrun-verify",
    "phase": "06.3",
    "file": ".planning/phases/06.3-delete-protection-and-write-boundary-integrity-issue-282/06.3-GAP-REVIEW.md",
    "line": null,
    "description": "Plan 17 final human checks pending for all twelve individually tracked IDs: GUA-precision, four unclassified predicates, four prohibitions and UI-01/02/03. Design approval does not answer these final questions.",
    "status": "fixed",
    "reason": "All twelve owner responses preserved; four detector flags dismissed after investigation; bounded precision predicate established and broader scope deferred to issue 286 under formal reconciliation.",
    "recorded_at": "2026-10-31T00:26:22.432Z",
    "resolved_at": "2026-11-01T07:57:07.320Z"
  },
  {
    "id": 18,
    "kind": "deviation",
    "phase": "06.4",
    "file": ".planning/phases/06.4-conditional-and-formset-correctness-lifecycle/06.4-01-SUMMARY.md",
    "line": null,
    "description": "Sequential execution preserves required prior-phase HEAD; FSET-02 remains pending later lifecycle plans.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-01T10:52:17.888Z",
    "resolved_at": "2026-11-01T10:53:29.098Z"
  },
  {
    "id": 19,
    "kind": "deviation",
    "phase": "06.4",
    "file": "tests/test1/test_conditional_persistence.py",
    "line": null,
    "description": "Disabled ImageField reference-only fixture uses native initial=None/no-change because validating a nonempty disabled image initial requires Pillow; production image validation remains unchanged.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-01T11:10:51.632Z",
    "resolved_at": "2026-11-01T11:11:17.692Z"
  },
  {
    "id": 20,
    "kind": "deviation",
    "phase": "06.4",
    "file": ".planning/phases/06.4-conditional-and-formset-correctness-lifecycle/15-evidence/run.py",
    "line": 984,
    "description": "WR-03: aggregate checker accepts missing or contradictory corruption subprocess evidence; independent security T22/T28/T33 remains blocking",
    "status": "waived",
    "reason": "Explicitly deferred for the 06.15 ship gate: WR-03 evidence checker gap and referenced security findings T22/T28/T33 remain unresolved. Track a dedicated phase 06.4 evidence/security follow-up; this waiver does not claim the checks are safe or complete.",
    "recorded_at": "2026-11-01T17:22:40.240Z",
    "resolved_at": "2026-11-06T12:43:45.979Z"
  },
  {
    "id": 21,
    "kind": "deviation",
    "phase": "06.4",
    "file": ".planning/phases/06.4-conditional-and-formset-correctness-lifecycle/15-evidence/run.py",
    "line": 857,
    "description": "WR-04: aggregate checker omits conditional screenshot inventory/hash contract; security T22/T33 high and T31 medium remain open",
    "status": "waived",
    "reason": "Explicitly deferred for the 06.15 ship gate: WR-04 screenshot inventory/hash contract gap and referenced security findings T22/T33/T31 remain unresolved. Track a dedicated phase 06.4 evidence/security follow-up; this waiver does not claim the checks are safe or complete.",
    "recorded_at": "2026-11-01T17:22:40.406Z",
    "resolved_at": "2026-11-06T12:43:46.147Z"
  },
  {
    "id": 22,
    "kind": "deviation",
    "phase": "06.5",
    "file": "tests/test1/test_form_buttons_golden.py",
    "line": 268,
    "description": "Required raw Django 6.0 full gate fails the pre-existing crispy-floor wrapper golden; no deselection or waiver applied.",
    "status": "waived",
    "reason": "User explicitly authorized existing CRISPY_FLOOR_DESELECT for only test_form_buttons_golden.py::test_filter_form_baseline and multicore rerun on 2026-11-02. Reconciled plan09 command passed 8328 tests with -n 4 in 256.14s, zero skips/failures; companion controls and Django6 CSP executed. Separate 09-evidence/django60-floor-multicore.log/xml; original django60.log remains byte-identical to de61f3c with 1 failed, 8328 passed. Wrapper mismatch not fixed; no other exclusion or install authorized.",
    "recorded_at": "2026-11-02T13:17:44.247Z",
    "resolved_at": "2026-11-02T13:51:14.237Z"
  },
  {
    "id": 23,
    "kind": "unrun-verify",
    "phase": "06.6",
    "file": ".planning/phases/06.6-theme-adoption-seams-from-the-tabler-sync/06.6-06-PLAN.md",
    "line": null,
    "description": "Task 06-02 real companion capture/check blocked: pytest, pytest-django and pytest-xdist absent; source HEAD externally advanced from pinned revision.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-02T21:10:26.684Z",
    "resolved_at": "2026-11-02T21:25:49.151Z"
  },
  {
    "id": 24,
    "kind": "deviation",
    "phase": "06.7",
    "file": "src/crud_views/lib/crispy/form.py",
    "line": null,
    "description": "Share one cancel context during button rendering to prevent duplicate destination state evaluation while preserving custom kwargs hooks.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-03T16:41:44.156Z",
    "resolved_at": "2026-11-03T16:41:52.777Z"
  },
  {
    "id": 25,
    "kind": "deviation",
    "phase": "06.7",
    "file": "tests/test1/test_crispy_buttons.py",
    "line": null,
    "description": "Authorize list destinations locally in 17 presentation cases whose pre-plan fixtures lacked the permission required for visible Cancel.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-03T16:41:44.314Z",
    "resolved_at": "2026-11-03T16:41:52.936Z"
  },
  {
    "id": 26,
    "kind": "deviation",
    "phase": "06.7",
    "file": "tests/test1/test_cancel_permissions.py",
    "line": null,
    "description": "Migrate selector fallback diagnostic to automatic defaults while retaining explicit static invalid-fallback coverage.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-03T16:54:56.249Z",
    "resolved_at": "2026-11-03T16:55:04.782Z"
  },
  {
    "id": 27,
    "kind": "deviation",
    "phase": "06.7",
    "file": "tests/test1/test_cancel_navigation.py",
    "line": null,
    "description": "Isolate late-registration fixture registry so it cannot contaminate the registered-form inventory.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-03T16:54:56.421Z",
    "resolved_at": "2026-11-03T16:55:04.913Z"
  },
  {
    "id": 28,
    "kind": "deviation",
    "phase": "06.7",
    "file": "tests/test1/test_form_button_docs.py",
    "line": null,
    "description": "Cancel-present documentation fixtures now grant view permission; three legacy add-only fixture failures fixed and verified in 34-test recipe selection.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-03T17:03:26.320Z",
    "resolved_at": "2026-11-03T17:04:29.345Z"
  },
  {
    "id": 29,
    "kind": "deviation",
    "phase": "06.7",
    "file": "src/crud_views/lib/crispy/form.py",
    "line": 92,
    "description": "Plan05 final matrix exposed standalone custom Cancel kwargs regression plus remaining exact-link/permission fixtures; scoped plan01/02 repair preserves bound policy and passed 334 focused tests.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-03T18:10:58.862Z",
    "resolved_at": "2026-11-03T18:13:00.670Z"
  },
  {
    "id": 30,
    "kind": "unrun-verify",
    "phase": "06.7",
    "file": ".planning/phases/06.7-dynamic-cancel-navigation-and-origin-query-state/06.7-ACCEPTANCE.md",
    "line": null,
    "description": "Human keyboard, focus and visual Cancel acceptance plus UI consideration confirmation remain pending; automated browser results do not supply human acceptance.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-03T18:10:59.020Z",
    "resolved_at": "2026-11-03T19:53:19.111Z"
  },
  {
    "id": 31,
    "kind": "deviation",
    "phase": "06.7",
    "file": "tests/test1/test_cancel_state.py",
    "line": null,
    "description": "Plan05 Django4.2 replay required explicit filter helpers and removal of filtering metadata from plain-list fixtures; 83 focused tests pass on4.2 and5.2 with product unchanged.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-03T18:17:50.004Z",
    "resolved_at": "2026-11-03T18:17:50.177Z"
  },
  {
    "id": 32,
    "kind": "deviation",
    "phase": "06.9",
    "file": "src/crud_views/lib/views/delete.py",
    "line": null,
    "description": "Resolved in 5169325: preserve custom QuerySet.get Http404 and bind mounted SCRIPT_NAME; final 819-test suite passes.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-04T10:12:29.437Z",
    "resolved_at": "2026-11-04T10:12:55.657Z"
  },
  {
    "id": 33,
    "kind": "skipped-test",
    "phase": "06.10",
    "file": "tests/test1/test_assets.py",
    "line": 332,
    "description": "Existing Django 6-only CSP roundtrip skips on Django 5.2; this runtime-specific skip is outside the delete-preview change.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-04T21:29:51.737Z",
    "resolved_at": "2026-11-04T21:30:19.548Z"
  },
  {
    "id": 34,
    "kind": "unrun-verify",
    "phase": "06.10",
    "file": ".planning/phases/06.10-simplify-protected-object-previews-and-cap-total-displayed-o/06.10-ACCEPTANCE.md",
    "line": null,
    "description": "Human stock/copied page/modal presentation, keyboard acceptance and UI kind confirmation remain pending at the normal end-of-phase check.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-04T21:30:19.709Z",
    "resolved_at": "2026-11-05T09:25:26.031Z"
  },
  {
    "id": 35,
    "kind": "deviation",
    "phase": "06.16",
    "file": "tests/test1/od/test_help_text_policy.py",
    "line": null,
    "description": "Plan 02 task 2 is test-only expansion of task 1 behavior; no separate failing RED or production GREEN commit was needed.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-06T19:15:57.137Z",
    "resolved_at": "2026-11-06T19:16:25.752Z"
  },
  {
    "id": 36,
    "kind": "deviation",
    "phase": "06.17",
    "file": "docs/reference/javascript.md",
    "line": null,
    "description": "Task 1 documentation edits began before RED evidence classifier approval; actual pre-edit report subsequently approved, final executable recipes and all regression gates pass.",
    "status": "waived",
    "reason": "Independent deep review found no product defect: genuine pre-edit failures were preserved and later classifier-approved; final executable recipe and full regression checks pass. Accept the documentation-only ordering exception while retaining the historical violation; no retroactive compliance claimed.",
    "recorded_at": "2026-11-07T10:17:20.705Z",
    "resolved_at": "2026-11-07T10:25:35.767Z"
  },
  {
    "id": 37,
    "kind": "deviation",
    "phase": "06.18",
    "file": "src/crud_views/lib/ancestors.py",
    "line": null,
    "description": "Interim (06.18-01): nested endpoints outside the core list/detail/create/update/delete families without an exact actions entry perform no ancestor work until 06.18-02 Task 2 adds the finite family table and custom-declaration guards",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-08T17:34:13.035Z",
    "resolved_at": "2026-11-08T18:15:32.509Z"
  },
  {
    "id": 38,
    "kind": "deviation",
    "phase": "06.18",
    "file": "tests/test1/test_authorization_matrix.py",
    "line": null,
    "description": "Interim (06.18-03): eight legacy Guardian authorization modules still declare/patch the removed cv_guardian_parent_* fields (1044 setup errors, 5 monkeypatch AttributeErrors, 2 removed-name manage assertions) and 3 test_guardian.py cases assert child-view fallback relaxing the Publisher ancestor (H2-removed/H2-semantics); fixture/expectation migration owned by 06.18-08",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-08T18:42:19.870Z",
    "resolved_at": "2026-11-08T21:26:13.660Z"
  },
  {
    "id": 39,
    "kind": "deviation",
    "phase": "06.18",
    "file": "tests/test1/test_resource_views.py",
    "line": null,
    "description": "Interim (06.18-04): with ancestry before has_permission(), test_resource_views.py::test_nested_detail_scoped_to_parent_404 now returns 403 (S3 viewer lacks Publisher view) instead of the masked Resource-loader 404; it joins the 3 open H1-resource rows owned by 06.18-05 Task 2 (Publisher-view + Resource-view actor migration)",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-08T19:18:23.782Z",
    "resolved_at": "2026-11-08T19:47:55.487Z"
  },
  {
    "id": 40,
    "kind": "unmet-truth",
    "phase": "06.18",
    "file": "src/crud_views/lib/view/base.py",
    "line": null,
    "description": "Found during 06.18-06: CrudView.get_context_data applies _scope_child_queryset only when object_list is not a keyword; django-filter's BaseFilterView.get passes object_list=..., so a nested ListViewTableFilterMixin list whose get_queryset omits the parent filter lists other parents' rows (ANCE-05, 06.18-05 seam; see deferred-items.md). Default ViewSet querysets already filter.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-08T20:21:21.236Z",
    "resolved_at": "2026-11-08T20:57:48.948Z",
    "milestone": "v1.0"
  },
  {
    "id": 41,
    "kind": "deviation",
    "phase": "06.18",
    "file": "tests/test1/test_ancestor_resolution.py",
    "line": null,
    "description": "06.18-12: filtered fixtures gained the documented formhelper_class; crispy-forms < 2.7 (Django 4.2 env, 6.0 crispy floor) cannot render a filter form without one (5829cae7)",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-08T23:03:55.290Z",
    "resolved_at": "2026-11-08T23:04:01.046Z",
    "milestone": "v1.0"
  },
  {
    "id": 42,
    "kind": "deviation",
    "phase": "06.18",
    "file": "tests/test1/test_ancestor_databases.py",
    "line": null,
    "description": "06.18-12: Django 4.2 AdminEmailHandler error report read the refused queryset after the refusal; module no-ops the handler so no-shard-SQL captures measure package work (5829cae7)",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-08T23:03:55.439Z",
    "resolved_at": "2026-11-08T23:04:01.260Z",
    "milestone": "v1.0"
  },
  {
    "id": 43,
    "kind": "deviation",
    "phase": "06.18",
    "file": ".planning/phases/06.18-ancestor-authorization-for-nested-viewsets/06.18-COSTS.md",
    "line": null,
    "description": "COSTS.md not refreshed by quick 261109-bf5: plain cold totals pre-fix and Guardian guard/rest split predates WR-01 76fdc7ff; refresh from evidence/261109-bf5/cost-observations (deferred-items.md)",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-09T08:31:39.895Z",
    "resolved_at": "2026-11-09T08:48:22.336Z",
    "milestone": "v1.0"
  },
  {
    "id": 44,
    "kind": "deviation",
    "phase": "06.25.1",
    "file": "tests/test1/test_theme_adoption_docs.py",
    "line": 231,
    "description": "Fixed additional executed documentation inventory guard from 88/98 to 90/100 after full regression exposed stale expected counts; resolved in plan 06.25.1-01.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-11T20:23:28.724Z",
    "resolved_at": "2026-11-11T20:24:02.160Z",
    "milestone": "v1.0"
  },
  {
    "id": 45,
    "kind": "deviation",
    "phase": "06.27",
    "file": ".planning/STATE.md",
    "line": null,
    "description": "Plan 01 repaired unreadable Plan: Not started to numeric plan position; SDK advanced to Plan 02.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-12T11:29:15.543Z",
    "resolved_at": "2026-11-12T11:29:37.430Z",
    "milestone": "v1.0"
  },
  {
    "id": 46,
    "kind": "deviation",
    "phase": "06.27",
    "file": "src/crud_views/lib/conditional/group.py",
    "line": null,
    "description": "Value-group runtime validation moved before native cleaning to reject lazy callable choices and disarm request-added optional fields; fixed in a2609d0d.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-12T11:44:56.021Z",
    "resolved_at": "2026-11-12T11:44:56.243Z",
    "milestone": "v1.0"
  },
  {
    "id": 47,
    "kind": "deviation",
    "phase": "06.27",
    "file": "src/crud_views/lib/conditional/group.py",
    "line": null,
    "description": "Value activation now honors replacement mappings returned by inherited clean; fixed in e332bf04.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-12T11:44:56.405Z",
    "resolved_at": "2026-11-12T11:44:56.596Z",
    "milestone": "v1.0"
  },
  {
    "id": 48,
    "kind": "deviation",
    "phase": "06.29",
    "file": "tests/test1/test_crispy_columns.py",
    "line": null,
    "description": "Task 3 compatibility tests were already green after Task 1; no new behavior implementation or fabricated RED was needed.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-11-12T13:46:50.921Z",
    "resolved_at": "2026-11-12T13:47:36.024Z",
    "milestone": "v1.0"
  },
  {
    "id": 49,
    "kind": "deviation",
    "phase": "06.58",
    "file": "tests/test1/test_button_classes_templates.py",
    "line": null,
    "description": "Wave 1 full regression exposed three stale experimental toggle expectations across two test files; synchronized exact p-2 default and all 127 tests in both files passed (f5ec9a80).",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-12-02T12:37:00.818Z",
    "resolved_at": "2026-12-02T12:37:00.974Z",
    "milestone": "v1.0"
  },
  {
    "id": 50,
    "kind": "deviation",
    "phase": "06.58",
    "file": "tests/browser/experimental-navigation.cjs",
    "line": null,
    "description": "Focused/full reports shared screenshot paths and could invalidate one another; separated screenshots by selection, reran N/S/B, and cross-validated both saved reports (fefc52a6).",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-12-02T12:37:01.126Z",
    "resolved_at": "2026-12-02T12:37:01.282Z",
    "milestone": "v1.0"
  },
  {
    "id": 51,
    "kind": "deviation",
    "phase": "06.59",
    "file": ".planning/phases/06.59-resolve-all-sonarqube-findings-before-phase-07-426/evidence/04-02.json",
    "line": null,
    "description": "Plan 04 task 2 nested conftest startup ordering: exact explicit-module invocation fails before Django initialization; equivalent directory collection selects and passes all 187 required cases.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-12-02T19:07:07.446Z",
    "resolved_at": "2026-12-02T19:07:12.775Z",
    "milestone": "v1.0"
  },
  {
    "id": 52,
    "kind": "stub",
    "phase": "06.59",
    "file": "examples/bootstrap5/locale/de/LC_MESSAGES/django.po",
    "line": 1507,
    "description": "Pre-existing catalogue msgid The Tabler theme demo is coming soon. was preserved unchanged by metadata-only source-reference repair; no plan-12 implementation placeholder.",
    "status": "waived",
    "reason": "Existing intentional fallback for unset independent TABLER_DEMO_URL in untouched theming view/template; external-demo setup is outside plan12 and no new implementation placeholder or broken local behavior was introduced.",
    "recorded_at": "2026-12-02T20:45:29.751Z",
    "resolved_at": "2026-12-02T20:46:43.404Z",
    "milestone": "v1.0"
  },
  {
    "id": 53,
    "kind": "stub",
    "phase": "06.59",
    "file": "superpowers/specs/2026-11-14-manage-page-mockup.html",
    "line": 190,
    "description": "Preserved historical create-view illustrative attributes, intentionally abbreviated in the static design mockup; not a product implementation gap.",
    "status": "waived",
    "reason": "Intentional original static design abbreviation: the approved remediation preserves illustrative values, not a production data source; complete property rendering is already separate shipped product behavior.",
    "recorded_at": "2026-12-02T21:11:15.875Z",
    "resolved_at": "2026-12-02T21:11:35.744Z",
    "milestone": "v1.0"
  },
  {
    "id": 54,
    "kind": "stub",
    "phase": "06.59",
    "file": "superpowers/specs/2026-11-14-manage-page-mockup.html",
    "line": 201,
    "description": "Preserved historical update-view illustrative attributes, intentionally abbreviated in the static design mockup; not a product implementation gap.",
    "status": "waived",
    "reason": "Intentional original static design abbreviation: the approved remediation preserves illustrative values, not a production data source; complete property rendering is already separate shipped product behavior.",
    "recorded_at": "2026-12-02T21:11:16.020Z",
    "resolved_at": "2026-12-02T21:11:35.886Z",
    "milestone": "v1.0"
  },
  {
    "id": 55,
    "kind": "stub",
    "phase": "06.59",
    "file": "superpowers/specs/2026-11-14-manage-page-mockup.html",
    "line": 212,
    "description": "Preserved historical delete-view illustrative attributes, intentionally abbreviated in the static design mockup; not a product implementation gap.",
    "status": "waived",
    "reason": "Intentional original static design abbreviation: the approved remediation preserves illustrative values, not a production data source; complete property rendering is already separate shipped product behavior.",
    "recorded_at": "2026-12-02T21:11:16.161Z",
    "resolved_at": "2026-12-02T21:11:36.037Z",
    "milestone": "v1.0"
  },
  {
    "id": 56,
    "kind": "skipped-test",
    "phase": "06.59",
    "file": "tests/test1/test_access_trace_user_fields.py",
    "line": 51,
    "description": "UUID username precedence collision with this model integer PK is inapplicable; existing bare return now reports an explicit pytest.skip.",
    "status": "waived",
    "reason": "Intentional existing nonapplicability: a UUID username cannot equal this dynamic model integer primary key; the integer collision case still executes and passes. Plan17 explicitly requires preserved typed-actor skips; this only makes the original bare-return case visible.",
    "recorded_at": "2026-12-02T21:49:42.273Z",
    "resolved_at": "2026-12-02T21:49:55.352Z",
    "milestone": "v1.0"
  },
  {
    "id": 57,
    "kind": "deviation",
    "phase": "06.59",
    "file": "tests/test1/test_guardian_content_types.py",
    "line": 31,
    "description": "Plan25 ct_routes initially erased shipped registrations loaded by its first request; existing fixture dependency now preserves them, proven by original/current ordered request regression.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-12-02T23:15:49.701Z",
    "resolved_at": "2026-12-02T23:16:25.769Z",
    "milestone": "v1.0"
  },
  {
    "id": 58,
    "kind": "deviation",
    "phase": "06.59",
    "file": ".planning/phases/06.59-resolve-all-sonarqube-findings-before-phase-07-426/evidence/30-01.json",
    "line": null,
    "description": "Plan30 task1 exact module command fails before Django configuration; proven directory collection with audited identical 244-nodeid four-module selection passes, original failure logs retained and shared conftest unchanged.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-12-02T23:57:39.693Z",
    "resolved_at": "2026-12-02T23:57:49.747Z",
    "milestone": "v1.0"
  },
  {
    "id": 59,
    "kind": "deviation",
    "phase": "06.59",
    "file": ".planning/phases/06.59-resolve-all-sonarqube-findings-before-phase-07-426/06.59-REVIEW-runtime.md",
    "line": null,
    "description": "Plan34 exact final-range whitespace check exposed six historical review-report EOF blank lines; independent reviewer normalized EOF only, refreshed hash references and final exact checks passed.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-12-03T04:49:16.949Z",
    "resolved_at": "2026-12-03T04:49:17.085Z",
    "milestone": "v1.0"
  },
  {
    "id": 60,
    "kind": "unrun-verify",
    "phase": "06.65",
    "file": ".github/workflows/downstream.yml",
    "line": null,
    "description": "Pending authenticated observation of red-run uploaded job summaries; reporter steps and visible warning annotations verified.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-12-04T09:53:55.022Z",
    "resolved_at": "2026-12-04T10:37:00.508Z",
    "milestone": "v1.0"
  },
  {
    "id": 61,
    "kind": "unrun-verify",
    "phase": "06.65",
    "file": ".github/workflows/downstream.yml",
    "line": null,
    "description": "Pending literal red-stage PR merge-box observation; successful effective-main-rule reads and MERGEABLE API evidence show nonrequired canaries.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-12-04T09:53:55.111Z",
    "resolved_at": "2026-12-04T10:37:00.593Z",
    "milestone": "v1.0"
  },
  {
    "id": 62,
    "kind": "deviation",
    "phase": "06.61",
    "file": "tests/test1/od/conftest.py",
    "line": null,
    "description": "Direct nested pytest collection precedes Django setup; equivalent parent-directory selection ran all 192 assigned tests.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-12-04T06:22:56.554Z",
    "resolved_at": "2026-12-04T06:23:05.687Z",
    "milestone": "v1.0"
  },
  {
    "id": 63,
    "kind": "deviation",
    "phase": "06.61",
    "file": "tests/test1/test_i18n.py",
    "line": null,
    "description": "Task 3 adds template-removal regression to the existing plan-owned i18n module; verified and committed.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-12-04T06:22:56.637Z",
    "resolved_at": "2026-12-04T06:23:05.772Z",
    "milestone": "v1.0"
  },
  {
    "id": 64,
    "kind": "deviation",
    "phase": "06.61",
    "file": "tests/test1/test_migrations.py",
    "line": null,
    "description": "Migration regression uses state dictionary field identities and a transactional SQLite fixture; all four migration tests and the 279-test workflow selection pass.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-12-04T06:34:57.633Z",
    "resolved_at": "2026-12-04T06:35:16.962Z",
    "milestone": "v1.0"
  },
  {
    "id": 65,
    "kind": "deviation",
    "phase": "06.61",
    "file": "noxfile.py",
    "line": null,
    "description": "Resolved: collect i18n focused regressions from tests/test1 using module keywords to avoid pre-existing nested conftest loading before Django settings",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-12-04T06:57:29.274Z",
    "resolved_at": "2026-12-04T06:57:48.968Z",
    "milestone": "v1.0"
  },
  {
    "id": 66,
    "kind": "deviation",
    "phase": "06.66",
    "file": "tests/test1/test_stability_doc.py",
    "line": null,
    "description": "Updated the owner-diagnostic mutation to locate its exact moved header after approved declarations introduced multiple groups per module.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-12-05T13:15:28.374Z",
    "resolved_at": "2026-12-05T13:15:52.627Z",
    "milestone": "v1.0"
  },
  {
    "id": 67,
    "kind": "deviation",
    "phase": "06.66",
    "file": "tests/test1/test_delete_provenance.py",
    "line": null,
    "description": "Task 02-02 characterizes already-implemented public execution semantics: nine focused cases passed before documentation edits; no runtime behavior change or fabricated RED evidence was needed.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-12-05T13:53:38.872Z",
    "resolved_at": "2026-12-05T13:54:59.889Z",
    "milestone": "v1.0"
  },
  {
    "id": 68,
    "kind": "deviation",
    "phase": "06.66",
    "file": "tests/test1/test_label_mode_docs.py",
    "line": null,
    "description": "Updated two old FilterContextButton import-string assertions after canonicalizing the context-button reference; 16 label documentation tests pass.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-12-05T14:04:56.835Z",
    "resolved_at": "2026-12-05T14:05:30.767Z",
    "milestone": "v1.0"
  },
  {
    "id": 69,
    "kind": "deviation",
    "phase": "06.66",
    "file": "tests/test1/test_stability_doc.py",
    "line": null,
    "description": "Restricted fragment import validation to crud_views statements after unrelated JavaScript import syntax failed; all fence labels remain scanned and the regression passes.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-12-05T14:04:56.923Z",
    "resolved_at": "2026-12-05T14:05:30.856Z",
    "milestone": "v1.0"
  },
  {
    "id": 70,
    "kind": "unrun-verify",
    "phase": "06.67",
    "file": ".planning/phases/06.67-restructure-the-1-0-migration-guide-so-upgraders-start-with/06.67-ACCEPTANCE.md",
    "line": null,
    "description": "Human readability review passed in end-of-phase UAT.",
    "status": "fixed",
    "reason": "User explicitly replied \"pass\"; see 06.67-UAT.md. Original phase-branch ID 66, remapped on wave integration.",
    "recorded_at": "2026-12-05T12:27:23.489Z",
    "resolved_at": "2026-12-05T13:19:50Z",
    "milestone": "v1.0"
  },
  {
    "id": 71,
    "kind": "unmet-truth",
    "phase": "06.67",
    "file": ".planning/phases/06.67-restructure-the-1-0-migration-guide-so-upgraders-start-with/06.67-ACCEPTANCE.md",
    "line": null,
    "description": "Open integration obligation: remove migration CardAction exemption when 06.66 guard is integrated; actual guard absent at observed 4b7201aaca8c0fdcdfbf30f32fd7978e599f9c89.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-12-05T12:27:23.573Z",
    "resolved_at": "2026-12-05T15:21:30.316Z",
    "milestone": "v1.0"
  },
  {
    "id": 72,
    "kind": "skipped-test",
    "phase": "06.67",
    "file": "tests/test1/test_i18n_guard.py",
    "line": null,
    "description": "Existing 28 real-checkout/gettext cases require CV_I18N_REAL=1 and were skipped in the ordinary full-suite acceptance; no gettext verification claimed.",
    "status": "open",
    "reason": "",
    "recorded_at": "2026-12-05T12:36:21.528Z",
    "resolved_at": null,
    "milestone": "v1.0"
  },
  {
    "id": 73,
    "kind": "skipped-test",
    "phase": "06.67",
    "file": "tests/test1/test_access_trace_user_fields.py",
    "line": 51,
    "description": "Existing UUID username/integer-PK collision case is inapplicable and skipped; no new skip directive introduced by 06.67.",
    "status": "open",
    "reason": "",
    "recorded_at": "2026-12-05T12:36:21.614Z",
    "resolved_at": null,
    "milestone": "v1.0"
  },
  {
    "id": 74,
    "kind": "skipped-test",
    "phase": "06.69",
    "file": "tests/test1/test_stability_doc.py",
    "line": 480,
    "description": "Temporary import exception parametrization has no cases after the final 06.69 exception is removed; retired helper imports have explicit passing positive and negative guards.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-12-05T22:34:40.828Z",
    "resolved_at": "2026-12-06T08:04:47.251Z",
    "milestone": "v1.0"
  },
  {
    "id": 75,
    "kind": "unrun-verify",
    "phase": "07.2",
    "file": ".planning/phases/07.2-test-the-declared-dependency-floors-in-ci-and-document-them/07.2-01-PLAN.md",
    "line": null,
    "description": "Plan 07.2-01 recorder-on full candidate-floor acceptance is unrun: recorder-off failed and a Pydantic >=2.9.0 candidate conflicts with the preserved manage_report_floor pin ==2.2.1.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-12-05T22:11:33.148Z",
    "resolved_at": "2026-12-05T22:58:52.962Z",
    "milestone": "v1.0"
  },
  {
    "id": 76,
    "kind": "unrun-verify",
    "phase": "07.2",
    "file": ".planning/phases/07.2-test-the-declared-dependency-floors-in-ci-and-document-them/07.2-VALIDATION.md",
    "line": null,
    "description": "Issue #448 AC1 and AC2 hosted confirmation pending: exact c326260301b099247a99f44d510ebdef1847fd9a tests.yml query succeeded with no run. Require completed successful dependency-floors job, all thirteen versions and both recorder passes; local full evidence does not substitute.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-12-06T00:24:52.632Z",
    "resolved_at": "2026-12-06T08:41:31.262Z",
    "milestone": "v1.0"
  },
  {
    "id": 77,
    "kind": "skipped-test",
    "phase": "07.3",
    "file": "tests/test1/test_i18n_guard.py",
    "line": 24,
    "description": "Phase 07.3 ordinary full-suite run retains 28 opt-in real-checkout/gettext skips requiring CV_I18N_REAL=1; no gettext verification or new skip directive is claimed.",
    "status": "open",
    "reason": "",
    "recorded_at": "2026-12-06T19:43:36.597Z",
    "resolved_at": null,
    "milestone": "v1.0"
  },
  {
    "id": 78,
    "kind": "skipped-test",
    "phase": "07.3",
    "file": "tests/test1/test_access_trace_user_fields.py",
    "line": 51,
    "description": "Phase 07.3 retains the existing inapplicable UUID username/integer-PK collision skip; no new skip directive is introduced.",
    "status": "open",
    "reason": "",
    "recorded_at": "2026-12-06T19:43:36.687Z",
    "resolved_at": null,
    "milestone": "v1.0"
  },
  {
    "id": 79,
    "kind": "deviation",
    "phase": "07.3",
    "file": "tests/test1/test_action_menus_card.py",
    "line": null,
    "description": "Plan 07.3-01 omitted six existing modules with stale card-class expectations; eight literal-only corrections preserve assertions and pass the final 22040-test full suite.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-12-06T19:49:45.746Z",
    "resolved_at": "2026-12-06T19:49:45.858Z",
    "milestone": "v1.0"
  },
  {
    "id": 80,
    "kind": "deviation",
    "phase": "08.3",
    "file": "tests/test1/test_navbar_costs.py",
    "line": null,
    "description": "Seven navbar requests used raising destination state overrides. Three spies in test_navbar_costs.py and test_navbar_templates.py now observe the inherited default. All 615 navbar checks passed.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-12-23T18:04:08.613Z",
    "resolved_at": "2026-12-23T18:06:09.256Z",
    "milestone": "v1.0"
  },
  {
    "id": 81,
    "kind": "deviation",
    "phase": "08.3",
    "file": "tests/test1/test_permissions_and_access_docs.py",
    "line": 58,
    "description": "The Django 4.2 nox environment could not collect the guide tests with a YAML import. The navigation test now reads the Core views section directly. All ten checks passed on four Django versions.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-12-23T18:53:50.662Z",
    "resolved_at": "2026-12-23T18:53:56.359Z",
    "milestone": "v1.0"
  }
]
````
