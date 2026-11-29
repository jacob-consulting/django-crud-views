# Phase 06.53 cycle 1 source-grounding inventory

Effective authority: `intel`. `.planning/intel/API-SURFACE.md:5` explicitly reports an empty JS-only map. Direct file/declaration observations below are supplementary evidence, never a VERIFIED intel or signature verdict.

Phase-status seam: `{"verdict": "uncheckable", "reason": "phase_not_in_roadmap", "phase": "06.53", "stateStatus": "Ready to plan", "roadmapStatus": null, "stateRank": 0, "roadmapRank": null, "authority": "STATE.md"}`.

The command-path probe does not apply to Python/MkDocs commands. Requirement-ID and phase-local decision-ID probes skip because none were assigned. New regression symbols and execution summaries are future artifacts.

## Per-symbol verdicts

| Symbol | Kind | Verdict / seam | Plan anchors | Supplementary direct-source evidence |
|---|---|---|---|---|
| `GuardianCreateViewPermissionRequired` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:83, 06.53-01-PLAN.md:88 | src/crud_views_guardian/lib/views.py:263 |
| `_cv_guardian_create_parent` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:27, 06.53-01-PLAN.md:88, 06.53-01-PLAN.md:145 | src/crud_views_guardian/lib/views.py:282 |
| `check_link_access` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:37, 06.53-01-PLAN.md:83, 06.53-02-PLAN.md:26, 06.53-02-PLAN.md:34, 06.53-02-PLAN.md:83, 06.53-02-PLAN.md:89, 06.53-02-PLAN.md:90, 06.53-02-PLAN.md:130, 06.53-03-PLAN.md:33 | src/crud_views/lib/link_access.py:33 |
| `LinkAccess` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:85, 06.53-01-PLAN.md:124 | src/crud_views/lib/link_access.py:22 |
| `cv_create_has_access` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:34, 06.53-01-PLAN.md:106, 06.53-01-PLAN.md:146 | src/crud_views_guardian/lib/views.py:306; tests/test1/test_cancel_permissions.py:475 |
| `_immediate_parent_access` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:34, 06.53-01-PLAN.md:74, 06.53-01-PLAN.md:100, 06.53-01-PLAN.md:106 | src/crud_views/lib/ancestors.py:654 |
| `_same_row` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:100 | src/crud_views/lib/ancestors.py:649 |
| `_user` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:74, 06.53-01-PLAN.md:83, 06.53-01-PLAN.md:88 | tests/test1/test_guardian_parent_none.py:271; tests/test1/test_ancestor_authorization.py:83; tests/test1/test_authorization_templates.py:398; tests/test1/test_guardian_policy.py:168; tests/test1/test_ancestor_docs.py:174; tests/test1/test_fragment_authorization.py:398 |
| `isolated_routes` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:74, 06.53-01-PLAN.md:83, 06.53-01-PLAN.md:88, 06.53-01-PLAN.md:106, 06.53-02-PLAN.md:70, 06.53-02-PLAN.md:83, 06.53-02-PLAN.md:107 | tests/test1/test_ancestor_authorization.py:47 |
| `Publisher` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:74, 06.53-01-PLAN.md:85, 06.53-01-PLAN.md:120, 06.53-01-PLAN.md:124, 06.53-02-PLAN.md:89 | tests/test1/app/models.py:32 |
| `PublisherProxy` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:74, 06.53-01-PLAN.md:83, 06.53-01-PLAN.md:85, 06.53-01-PLAN.md:88 | tests/test1/app/models.py:53 |
| `Book` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:74, 06.53-01-PLAN.md:83, 06.53-01-PLAN.md:88, 06.53-01-PLAN.md:120, 06.53-01-PLAN.md:124 | tests/test1/app/models.py:60 |
| `ParentViewSet` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:88, 06.53-01-PLAN.md:106 | src/crud_views/lib/viewset/parentviewset.py:13 |
| `GuardianViewSet` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:88 | src/crud_views_guardian/lib/viewset.py:46 |
| `AncestorPolicy` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:85, 06.53-01-PLAN.md:88 | src/crud_views/lib/ancestor_policy.py:46 |
| `CaptureQueriesContext` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:100 | .nox/tests-3-12-django-6-0/lib/python3.12/site-packages/django/test/utils.py:706 |
| `ObjectDoesNotExist` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:88 | .nox/tests-3-12-django-6-0/lib/python3.12/site-packages/django/core/exceptions.py:22 |
| `ImproperlyConfigured` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:86, 06.53-02-PLAN.md:89, 06.53-03-PLAN.md:89 | .nox/tests-3-12-django-6-0/lib/python3.12/site-packages/django/core/exceptions.py:123 |
| `CrudViewMetaClass` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:74, 06.53-02-PLAN.md:83 | src/crud_views/lib/view/meta.py:8 |
| `ViewSet` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:88, 06.53-01-PLAN.md:106, 06.53-02-PLAN.md:20, 06.53-02-PLAN.md:63, 06.53-02-PLAN.md:74, 06.53-02-PLAN.md:87, 06.53-02-PLAN.md:89, 06.53-02-PLAN.md:90, 06.53-02-PLAN.md:103, 06.53-02-PLAN.md:105, 06.53-02-PLAN.md:107, 06.53-03-PLAN.md:89, 06.53-03-PLAN.md:163 | src/crud_views/lib/viewset/__init__.py:51 |
| `get_all_views` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:27, 06.53-02-PLAN.md:34, 06.53-02-PLAN.md:74, 06.53-02-PLAN.md:83, 06.53-02-PLAN.md:89 | src/crud_views/lib/viewset/__init__.py:237 |
| `register_view_class` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:74, 06.53-02-PLAN.md:83, 06.53-02-PLAN.md:101, 06.53-02-PLAN.md:107 | src/crud_views/lib/viewset/__init__.py:352 |
| `get_view_class` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:74, 06.53-02-PLAN.md:101, 06.53-02-PLAN.md:105 | src/crud_views/lib/viewset/__init__.py:375 |
| `_registered_key` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:89 | src/crud_views/lib/ancestors.py:256 |
| `_watch_authorization` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:74, 06.53-02-PLAN.md:83, 06.53-02-PLAN.md:89 | tests/test1/test_public_link_access.py:80 |
| `public_actor` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:74, 06.53-02-PLAN.md:83, 06.53-02-PLAN.md:89 | tests/test1/test_public_link_access.py:74 |
| `_flat` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:81 | tests/test1/test_label_mode_docs.py:64; tests/test1/test_guardian_policy.py:491; tests/test1/test_ancestor_manage.py:339 |
| `_section` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:81 | src/crud_views/lib/navbar.py:40; tests/test1/test_snippet_docs.py:27; tests/test1/test_label_mode_docs.py:35 |
| `isolate_apps` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:106 | .nox/tests-3-12-django-6-0/lib/python3.12/site-packages/django/test/utils.py:915 |
| `schema_editor` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:106 | .nox/tests-3-12-django-6-0/lib/python3.12/site-packages/django/db/backends/base/base.py:717 |
| `test_native_restrict_closure_and_cycles_use_real_rows` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:100 | tests/test1/test_delete_inspection.py:1216 |
| `test_public_guardian_create_admission` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:118 | tests/test1/test_public_link_access.py:449 |
| `ViewSet.get_all_views` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:74 | src/crud_views/lib/viewset/__init__.py:237 |
| `CrudViewMetaClass.__new__` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:83 | src/crud_views/lib/view/meta.py:15 |
| `super().cv_create_has_access` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:106 | src/crud_views_guardian/lib/views.py:306; tests/test1/test_cancel_permissions.py:475 |
| `get_all_views().values()` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:34, 06.53-02-PLAN.md:89 | src/crud_views/lib/viewset/__init__.py:237 |
| `cv_viewset` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:37, 06.53-02-PLAN.md:86, 06.53-02-PLAN.md:89, 06.53-02-PLAN.md:107 | src/crud_views_workflow/lib/views.py:53; src/crud_views_workflow/lib/views.py:54; src/crud_views/templatetags/crud_views.py:653; src/crud_views/templatetags/crud_views.py:663 |
| `cv_key` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:63, 06.53-02-PLAN.md:86, 06.53-02-PLAN.md:89, 06.53-02-PLAN.md:104, 06.53-02-PLAN.md:107, 06.53-03-PLAN.md:89 | src/crud_views_polymorphic/lib/create_select.py:33; src/crud_views_workflow/lib/views.py:25; src/crud_views/lib/breadcrumb.py:166; src/crud_views/lib/breadcrumb.py:168 |
| `known_ancestors` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:37, 06.53-02-PLAN.md:89 | src/crud_views/lib/link_access.py:33; src/crud_views/lib/link_access.py:46; src/crud_views/lib/link_access.py:47; src/crud_views/lib/link_access.py:59 |
| `rendering_view` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:124 | src/crud_views/templatetags/crud_views.py:663; src/crud_views/lib/navbar.py:95; src/crud_views/lib/link_access.py:70; src/crud_views/lib/link_access.py:73 |
| `_meta.concrete_model` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:88 | src/crud_views/lib/link_access.py:53; src/crud_views/lib/link_access.py:64; src/crud_views/lib/ancestors.py:309; src/crud_views/lib/ancestors.py:651 |
| `db_table` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:106 | tests/browser/conditional_formsets_server.py:147; tests/browser/queryset_downstream_server.py:61; tests/browser/queryset_conditional_server.py:65; tests/test1/test_public_link_access.py:637 |
| `provider` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:85, 06.53-01-PLAN.md:88, 06.53-01-PLAN.md:106, 06.53-01-PLAN.md:116, 06.53-01-PLAN.md:125, 06.53-01-PLAN.md:130, 06.53-01-PLAN.md:140, 06.53-01-PLAN.md:146, 06.53-03-PLAN.md:89, 06.53-03-PLAN.md:162, 06.53-03-PLAN.md:167 | tests/test1/test_ancestor_auth_databases.py:381; tests/test1/test_delete_inspection.py:38; tests/test1/test_delete_inspection.py:570; tests/test1/test_guardian_delete.py:258; tests/test1/test_authorization_templates.py:911; tests/test1/test_polymorphic.py:129; tests/test1/test_link_consumer_costs.py:467; tests/test1/test_link_consumers.py:1367 |
| `attribute` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:88, 06.53-01-PLAN.md:106, 06.53-02-PLAN.md:101 | src/crud_views_workflow/models.py:20; src/crud_views/checks.py:74; src/crud_views/checks.py:490; src/crud_views/checks.py:609 |
| `app_label` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:106 | src/crud_views/lib/session.py:48 |
| `proxy` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:20, 06.53-01-PLAN.md:79, 06.53-01-PLAN.md:85, 06.53-01-PLAN.md:88, 06.53-01-PLAN.md:106, 06.53-01-PLAN.md:120, 06.53-03-PLAN.md:89 | src/crud_views/lib/manage_report.py:106; src/crud_views/lib/manage_report.py:109; src/crud_views/lib/ancestors.py:307; src/crud_views/lib/deletion.py:65 |
| `folder.parent` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:23, 06.53-03-PLAN.md:30, 06.53-03-PLAN.md:36, 06.53-03-PLAN.md:89, 06.53-03-PLAN.md:103 | Not asserted: future artifact or unsupported external/runtime kind. |
| `parent` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:2, 06.53-01-PLAN.md:20, 06.53-01-PLAN.md:21, 06.53-01-PLAN.md:22, 06.53-01-PLAN.md:26, 06.53-01-PLAN.md:41, 06.53-01-PLAN.md:56, 06.53-01-PLAN.md:57, 06.53-01-PLAN.md:58, 06.53-01-PLAN.md:59, 06.53-01-PLAN.md:64, 06.53-01-PLAN.md:79, 06.53-01-PLAN.md:85, 06.53-01-PLAN.md:88, 06.53-01-PLAN.md:98, 06.53-01-PLAN.md:103, 06.53-01-PLAN.md:106, 06.53-01-PLAN.md:107, 06.53-01-PLAN.md:110, 06.53-01-PLAN.md:118, 06.53-01-PLAN.md:120, 06.53-01-PLAN.md:122, 06.53-01-PLAN.md:124, 06.53-01-PLAN.md:125, 06.53-01-PLAN.md:140, 06.53-01-PLAN.md:141, 06.53-01-PLAN.md:156, 06.53-01-PLAN.md:160, 06.53-02-PLAN.md:2, 06.53-02-PLAN.md:54, 06.53-02-PLAN.md:55, 06.53-02-PLAN.md:56, 06.53-02-PLAN.md:57, 06.53-02-PLAN.md:89, 06.53-02-PLAN.md:144, 06.53-03-PLAN.md:2, 06.53-03-PLAN.md:23, 06.53-03-PLAN.md:29, 06.53-03-PLAN.md:30, 06.53-03-PLAN.md:36, 06.53-03-PLAN.md:70, 06.53-03-PLAN.md:71, 06.53-03-PLAN.md:72, 06.53-03-PLAN.md:73, 06.53-03-PLAN.md:74, 06.53-03-PLAN.md:75, 06.53-03-PLAN.md:76, 06.53-03-PLAN.md:89, 06.53-03-PLAN.md:90, 06.53-03-PLAN.md:103, 06.53-03-PLAN.md:133, 06.53-03-PLAN.md:156, 06.53-03-PLAN.md:159, 06.53-03-PLAN.md:183 | src/crud_views/lib/ancestors.py:75 |
| `.nox/tests-3-12-django-6-0/bin/python` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:80, 06.53-01-PLAN.md:91, 06.53-01-PLAN.md:109, 06.53-01-PLAN.md:127, 06.53-02-PLAN.md:80, 06.53-02-PLAN.md:92, 06.53-02-PLAN.md:110, 06.53-02-PLAN.md:112, 06.53-03-PLAN.md:92, 06.53-03-PLAN.md:106, 06.53-03-PLAN.md:108, 06.53-03-PLAN.md:110, 06.53-03-PLAN.md:112 | .nox/tests-3-12-django-6-0/bin/python:1 (filesystem exists) |
| `.planning/PROJECT.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:53, 06.53-02-PLAN.md:51, 06.53-03-PLAN.md:66 | .planning/PROJECT.md:1 (filesystem exists) |
| `.planning/REQUIREMENTS.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:69 | .planning/REQUIREMENTS.md:1 (filesystem exists) |
| `.planning/ROADMAP.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:54, 06.53-02-PLAN.md:52, 06.53-03-PLAN.md:67 | .planning/ROADMAP.md:1 (filesystem exists) |
| `.planning/STATE.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:55, 06.53-02-PLAN.md:53, 06.53-03-PLAN.md:68 | .planning/STATE.md:1 (filesystem exists) |
| `.planning/phases/06.52-publish-check-link-access-as-the-documented-way-to-decide-a/06.52-CONTEXT.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:58 | .planning/phases/06.52-publish-check-link-access-as-the-documented-way-to-decide-a/06.52-CONTEXT.md:1 (filesystem exists) |
| `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-SUMMARY.md` | file/path | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:160, 06.53-03-PLAN.md:75 | Expected future artifact; not checked. |
| `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-SUMMARY.md` | file/path | SKIPPED / not_applicable; hardBlock=False | 06.53-02-PLAN.md:144, 06.53-03-PLAN.md:76 | Expected future artifact; not checked. |
| `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-SUMMARY.md` | file/path | SKIPPED / not_applicable; hardBlock=False | 06.53-03-PLAN.md:183 | Expected future artifact; not checked. |
| `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-CONTEXT.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:56, 06.53-02-PLAN.md:54, 06.53-03-PLAN.md:70 | .planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-CONTEXT.md:1 (filesystem exists) |
| `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-ISSUE-418.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:57, 06.53-02-PLAN.md:55, 06.53-03-PLAN.md:71 | .planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-ISSUE-418.md:1 (filesystem exists) |
| `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-PATTERNS.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:59, 06.53-02-PLAN.md:57, 06.53-03-PLAN.md:73 | .planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-PATTERNS.md:1 (filesystem exists) |
| `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-RESEARCH.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:58, 06.53-02-PLAN.md:56, 06.53-03-PLAN.md:72 | .planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-RESEARCH.md:1 (filesystem exists) |
| `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-VALIDATION.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:74 | .planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-VALIDATION.md:1 (filesystem exists) |
| `.venv/bin/mkdocs` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:100, 06.53-03-PLAN.md:114 | .venv/bin/mkdocs:1 (filesystem exists) |
| `/home/alex/.codex/gsd-core/templates/summary.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:48, 06.53-02-PLAN.md:46, 06.53-03-PLAN.md:61 | /home/alex/.codex/gsd-core/templates/summary.md:1 (filesystem exists) |
| `/home/alex/.codex/gsd-core/workflows/execute-plan.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:47, 06.53-02-PLAN.md:45, 06.53-03-PLAN.md:60 | /home/alex/.codex/gsd-core/workflows/execute-plan.md:1 (filesystem exists) |
| `CHANGELOG.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:11, 06.53-03-PLAN.md:37, 06.53-03-PLAN.md:101, 06.53-03-PLAN.md:102 | CHANGELOG.md:1 (filesystem exists) |
| `CLAUDE.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:52, 06.53-02-PLAN.md:50, 06.53-03-PLAN.md:65 | CLAUDE.md:1 (filesystem exists) |
| `docs/migrating-1.0.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:10, 06.53-03-PLAN.md:34, 06.53-03-PLAN.md:45, 06.53-03-PLAN.md:101, 06.53-03-PLAN.md:102 | docs/migrating-1.0.md:1 (filesystem exists) |
| `docs/reference/guardian.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:8, 06.53-03-PLAN.md:28, 06.53-03-PLAN.md:44, 06.53-03-PLAN.md:51, 06.53-03-PLAN.md:87, 06.53-03-PLAN.md:88 | docs/reference/guardian.md:1 (filesystem exists) |
| `docs/reference/link_access.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:9, 06.53-03-PLAN.md:31, 06.53-03-PLAN.md:47, 06.53-03-PLAN.md:87, 06.53-03-PLAN.md:88 | docs/reference/link_access.md:1 (filesystem exists) |
| `src/crud_views/lib/ancestors.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:33, 06.53-01-PLAN.md:100 | src/crud_views/lib/ancestors.py:1 (filesystem exists) |
| `src/crud_views/lib/link_access.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:36, 06.53-01-PLAN.md:83, 06.53-02-PLAN.md:8, 06.53-02-PLAN.md:25, 06.53-02-PLAN.md:32, 06.53-02-PLAN.md:82, 06.53-02-PLAN.md:83, 06.53-03-PLAN.md:48 | src/crud_views/lib/link_access.py:1 (filesystem exists) |
| `src/crud_views/lib/view/meta.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:36, 06.53-02-PLAN.md:83, 06.53-02-PLAN.md:101 | src/crud_views/lib/view/meta.py:1 (filesystem exists) |
| `src/crud_views/lib/viewset/__init__.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:33, 06.53-02-PLAN.md:83, 06.53-02-PLAN.md:101 | src/crud_views/lib/viewset/__init__.py:1 (filesystem exists) |
| `src/crud_views_guardian/lib/views.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:8, 06.53-01-PLAN.md:25, 06.53-01-PLAN.md:32, 06.53-01-PLAN.md:82, 06.53-01-PLAN.md:83 | src/crud_views_guardian/lib/views.py:1 (filesystem exists) |
| `superpowers/specs/2026-11-23-link-access-check-design.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:60, 06.53-02-PLAN.md:59 | superpowers/specs/2026-11-23-link-access-check-design.md:1 (filesystem exists) |
| `tests/test1/app/models.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:83 | tests/test1/app/models.py:1 (filesystem exists) |
| `tests/test1/test_access_trace*.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:110 | tests/test1/test_access_trace_docs.py; tests/test1/test_access_trace_contract.py; tests/test1/test_access_trace_validation.py; tests/test1/test_access_trace_user_fields.py; tests/test1/test_access_trace_recorder.py; tests/test1/test_access_trace_ci.py; tests/test1/test_access_trace_safety.py; tests/test1/test_access_trace_command.py; tests/test1/test_access_trace_limits.py; tests/test1/test_access_trace.py; tests/test1/test_access_trace_resources.py; tests/test1/test_access_trace_manage.py; tests/test1/test_access_trace_locales.py; tests/test1/test_access_trace_paths.py; tests/test1/test_access_trace_guardian.py; tests/test1/test_access_trace_ancestors.py; tests/test1/test_access_trace_middleware.py; tests/test1/test_access_trace_grid.py |
| `tests/test1/test_ancestor_*.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:110 | tests/test1/test_ancestor_resources.py; tests/test1/test_ancestor_auth_databases.py; tests/test1/test_ancestor_structure.py; tests/test1/test_ancestor_actors.py; tests/test1/test_ancestor_migration.py; tests/test1/test_ancestor_policy.py; tests/test1/test_ancestor_resolution.py; tests/test1/test_ancestor_helpers.py; tests/test1/test_ancestor_boundaries.py; tests/test1/test_ancestor_authorization.py; tests/test1/test_ancestor_docs.py; tests/test1/test_ancestor_ordering.py; tests/test1/test_ancestor_operations.py; tests/test1/test_ancestor_databases.py; tests/test1/test_ancestor_redirect.py; tests/test1/test_ancestor_costs.py; tests/test1/test_ancestor_guardian.py; tests/test1/test_ancestor_manage.py |
| `tests/test1/test_ancestor_authorization.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:83, 06.53-02-PLAN.md:83 | tests/test1/test_ancestor_authorization.py:1 (filesystem exists) |
| `tests/test1/test_ancestor_helpers.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:118, 06.53-01-PLAN.md:127 | tests/test1/test_ancestor_helpers.py:1 (filesystem exists) |
| `tests/test1/test_authorization_matrix.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:110 | tests/test1/test_authorization_matrix.py:1 (filesystem exists) |
| `tests/test1/test_delete_inspection.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:100 | tests/test1/test_delete_inspection.py:1 (filesystem exists) |
| `tests/test1/test_guardian.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:9, 06.53-01-PLAN.md:28, 06.53-01-PLAN.md:35, 06.53-01-PLAN.md:71, 06.53-01-PLAN.md:82, 06.53-01-PLAN.md:83, 06.53-01-PLAN.md:91, 06.53-01-PLAN.md:99, 06.53-01-PLAN.md:109, 06.53-01-PLAN.md:117, 06.53-01-PLAN.md:118, 06.53-01-PLAN.md:127, 06.53-03-PLAN.md:108 | tests/test1/test_guardian.py:1 (filesystem exists) |
| `tests/test1/test_guardian_checker_costs.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:110 | tests/test1/test_guardian_checker_costs.py:1 (filesystem exists) |
| `tests/test1/test_guardian_child_link_visibility.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:127, 06.53-03-PLAN.md:108 | tests/test1/test_guardian_child_link_visibility.py:1 (filesystem exists) |
| `tests/test1/test_guardian_content_types.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:118, 06.53-01-PLAN.md:127, 06.53-03-PLAN.md:108 | tests/test1/test_guardian_content_types.py:1 (filesystem exists) |
| `tests/test1/test_guardian_inactive.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:110 | tests/test1/test_guardian_inactive.py:1 (filesystem exists) |
| `tests/test1/test_guardian_parent_none.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:118, 06.53-01-PLAN.md:127, 06.53-03-PLAN.md:108 | tests/test1/test_guardian_parent_none.py:1 (filesystem exists) |
| `tests/test1/test_link_access.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:112, 06.53-03-PLAN.md:108 | tests/test1/test_link_access.py:1 (filesystem exists) |
| `tests/test1/test_link_access_docs.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:12, 06.53-03-PLAN.md:40, 06.53-03-PLAN.md:50, 06.53-03-PLAN.md:81, 06.53-03-PLAN.md:87, 06.53-03-PLAN.md:88, 06.53-03-PLAN.md:92, 06.53-03-PLAN.md:101, 06.53-03-PLAN.md:102, 06.53-03-PLAN.md:106, 06.53-03-PLAN.md:108 | tests/test1/test_link_access_docs.py:1 (filesystem exists) |
| `tests/test1/test_link_access_matrix.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:110 | tests/test1/test_link_access_matrix.py:1 (filesystem exists) |
| `tests/test1/test_link_consumer_costs.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:110 | tests/test1/test_link_consumer_costs.py:1 (filesystem exists) |
| `tests/test1/test_link_consumers.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:112, 06.53-03-PLAN.md:108 | tests/test1/test_link_consumers.py:1 (filesystem exists) |
| `tests/test1/test_navbar_costs.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:110 | tests/test1/test_navbar_costs.py:1 (filesystem exists) |
| `tests/test1/test_public_link_access.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:100, 06.53-01-PLAN.md:118, 06.53-02-PLAN.md:9, 06.53-02-PLAN.md:28, 06.53-02-PLAN.md:35, 06.53-02-PLAN.md:68, 06.53-02-PLAN.md:82, 06.53-02-PLAN.md:83, 06.53-02-PLAN.md:92, 06.53-02-PLAN.md:100, 06.53-02-PLAN.md:101, 06.53-02-PLAN.md:110, 06.53-03-PLAN.md:108 | tests/test1/test_public_link_access.py:1 (filesystem exists) |
| `-m` | CLI flag | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:91, 06.53-01-PLAN.md:109, 06.53-01-PLAN.md:127, 06.53-02-PLAN.md:92, 06.53-02-PLAN.md:110, 06.53-02-PLAN.md:112, 06.53-03-PLAN.md:92, 06.53-03-PLAN.md:106, 06.53-03-PLAN.md:108, 06.53-03-PLAN.md:110, 06.53-03-PLAN.md:112 | Not asserted: future artifact or unsupported external/runtime kind. |
| `-n` | CLI flag | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:109, 06.53-01-PLAN.md:127, 06.53-02-PLAN.md:110, 06.53-02-PLAN.md:112, 06.53-03-PLAN.md:92, 06.53-03-PLAN.md:106, 06.53-03-PLAN.md:108, 06.53-03-PLAN.md:110, 06.53-03-PLAN.md:112 | Not asserted: future artifact or unsupported external/runtime kind. |
| `-q` | CLI flag | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:91, 06.53-01-PLAN.md:109, 06.53-01-PLAN.md:127, 06.53-02-PLAN.md:92, 06.53-02-PLAN.md:110, 06.53-02-PLAN.md:112, 06.53-03-PLAN.md:92, 06.53-03-PLAN.md:106, 06.53-03-PLAN.md:108, 06.53-03-PLAN.md:110, 06.53-03-PLAN.md:112 | Not asserted: future artifact or unsupported external/runtime kind. |
| `--strict` | CLI flag | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:114 | Not asserted: future artifact or unsupported external/runtime kind. |
| `cv_proxy_create` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:71, 06.53-01-PLAN.md:88 | Not asserted: future artifact or unsupported external/runtime kind. |
| `ProxyBookCreate` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:71, 06.53-01-PLAN.md:88 | Not asserted: future artifact or unsupported external/runtime kind. |
| `test_guardian_proxy_create_parent_parity` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:30, 06.53-01-PLAN.md:71, 06.53-01-PLAN.md:88, 06.53-01-PLAN.md:91 | Not asserted: future artifact or unsupported external/runtime kind. |
| `cv_folder_create` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:72, 06.53-01-PLAN.md:106 | Not asserted: future artifact or unsupported external/runtime kind. |
| `Folder` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:21, 06.53-01-PLAN.md:72, 06.53-01-PLAN.md:102, 06.53-01-PLAN.md:103, 06.53-01-PLAN.md:106, 06.53-01-PLAN.md:107, 06.53-01-PLAN.md:110, 06.53-01-PLAN.md:147, 06.53-03-PLAN.md:89, 06.53-03-PLAN.md:103, 06.53-03-PLAN.md:104, 06.53-03-PLAN.md:116, 06.53-03-PLAN.md:161 | Not asserted: future artifact or unsupported external/runtime kind. |
| `FolderProxy` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:72, 06.53-01-PLAN.md:102, 06.53-01-PLAN.md:106 | Not asserted: future artifact or unsupported external/runtime kind. |
| `FolderCreate` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:72, 06.53-01-PLAN.md:106 | Not asserted: future artifact or unsupported external/runtime kind. |
| `DelegatingFolderCreate` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:72, 06.53-01-PLAN.md:106 | Not asserted: future artifact or unsupported external/runtime kind. |
| `test_guardian_supplied_folder_identity` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:72, 06.53-01-PLAN.md:106, 06.53-01-PLAN.md:109 | Not asserted: future artifact or unsupported external/runtime kind. |
| `test_guardian_proxy_create_child_fallback` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:73, 06.53-01-PLAN.md:124 | Not asserted: future artifact or unsupported external/runtime kind. |
| `test_guardian_proxy_create_override_denial` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:73, 06.53-01-PLAN.md:124 | Not asserted: future artifact or unsupported external/runtime kind. |
| `test_guardian_proxy_create_parent_grants` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:73, 06.53-01-PLAN.md:124 | Not asserted: future artifact or unsupported external/runtime kind. |
| `DenyCreate` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:73, 06.53-01-PLAN.md:124 | Not asserted: future artifact or unsupported external/runtime kind. |
| `registered_public_targets` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-02-PLAN.md:70, 06.53-02-PLAN.md:89, 06.53-02-PLAN.md:107 | Not asserted: future artifact or unsupported external/runtime kind. |
| `RegisteredList` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-02-PLAN.md:70, 06.53-02-PLAN.md:89 | Not asserted: future artifact or unsupported external/runtime kind. |
| `UnregisteredList` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-02-PLAN.md:70, 06.53-02-PLAN.md:89 | Not asserted: future artifact or unsupported external/runtime kind. |
| `ExplicitList` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-02-PLAN.md:70, 06.53-02-PLAN.md:103, 06.53-02-PLAN.md:107 | Not asserted: future artifact or unsupported external/runtime kind. |
| `CustomList` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-02-PLAN.md:70, 06.53-02-PLAN.md:104, 06.53-02-PLAN.md:107 | Not asserted: future artifact or unsupported external/runtime kind. |
| `RegisteredCard` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-02-PLAN.md:70, 06.53-02-PLAN.md:105, 06.53-02-PLAN.md:107 | Not asserted: future artifact or unsupported external/runtime kind. |
| `test_public_unregistered_target_before_hooks` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-02-PLAN.md:30, 06.53-02-PLAN.md:71, 06.53-02-PLAN.md:89, 06.53-02-PLAN.md:92 | Not asserted: future artifact or unsupported external/runtime kind. |
| `test_public_registered_base_target` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-02-PLAN.md:71, 06.53-02-PLAN.md:89, 06.53-02-PLAN.md:92 | Not asserted: future artifact or unsupported external/runtime kind. |
| `test_public_registered_subclass_and_custom_key` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-02-PLAN.md:72, 06.53-02-PLAN.md:107 | Not asserted: future artifact or unsupported external/runtime kind. |
| `test_public_registered_card_alias` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-02-PLAN.md:72, 06.53-02-PLAN.md:107 | Not asserted: future artifact or unsupported external/runtime kind. |
| `test_issue418_reference_contract` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-03-PLAN.md:42, 06.53-03-PLAN.md:81, 06.53-03-PLAN.md:89 | Not asserted: future artifact or unsupported external/runtime kind. |
| `test_issue418_migration_and_release` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-03-PLAN.md:81, 06.53-03-PLAN.md:103 | Not asserted: future artifact or unsupported external/runtime kind. |
| `PYTHONPATH` | environment setting | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:80, 06.53-01-PLAN.md:91, 06.53-01-PLAN.md:109, 06.53-01-PLAN.md:127, 06.53-02-PLAN.md:80, 06.53-02-PLAN.md:92, 06.53-02-PLAN.md:110, 06.53-02-PLAN.md:112, 06.53-02-PLAN.md:136, 06.53-03-PLAN.md:92, 06.53-03-PLAN.md:106, 06.53-03-PLAN.md:108, 06.53-03-PLAN.md:110, 06.53-03-PLAN.md:112 | noxfile.py:30 (source-mode environment strategy); tests/conftest.py:10 (recorder environment gate) |
| `CV_ACCESS_RECORD_REQUESTS` | environment setting | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:91, 06.53-01-PLAN.md:109, 06.53-01-PLAN.md:127, 06.53-02-PLAN.md:92, 06.53-02-PLAN.md:110, 06.53-02-PLAN.md:112, 06.53-03-PLAN.md:92, 06.53-03-PLAN.md:106, 06.53-03-PLAN.md:108, 06.53-03-PLAN.md:110, 06.53-03-PLAN.md:112 | noxfile.py:30 (source-mode environment strategy); tests/conftest.py:10 (recorder environment gate) |

All UNCHECKABLE Python rows: empty JS-only intel cannot resolve Python declarations, fields, or signatures. All UNCHECKABLE file rows: intel has no path entry; real filesystem evidence is separately listed. CLI/environment rows are outside intel. SKIPPED rows are declared future artifacts. No MISSING verdict or needs-acknowledgement/hard-block result was produced.

## Exact quoted plan lines

The table above maps every symbol to these auditable original plan lines. Shared long task lines are quoted once.

### 06.53-01-PLAN.md:2
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:2`

> phase: 06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject

### 06.53-01-PLAN.md:8
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:8`

>   - src/crud_views_guardian/lib/views.py

### 06.53-01-PLAN.md:9
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:9`

>   - tests/test1/test_guardian.py

### 06.53-01-PLAN.md:20
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:20`

>     - A stock Guardian create accepts the same saved parent row as concrete or proxy through the public checker and default hook.

### 06.53-01-PLAN.md:21
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:21`

>     - A cold self-referential supplied parent reaches permission checks with its own PK and zero Folder SELECTs, including through super().

### 06.53-01-PLAN.md:22
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:22`

>     - Child-only single-FK input still resolves its compatible parent; unsupported input and project-hook denials remain denied.

### 06.53-01-PLAN.md:25
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:25`

>     - path: src/crud_views_guardian/lib/views.py

### 06.53-01-PLAN.md:26
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:26`

>       provides: Concrete-compatible supplied-parent precedence in the existing resolver

### 06.53-01-PLAN.md:27
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:27`

>       contains: _cv_guardian_create_parent

### 06.53-01-PLAN.md:28
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:28`

>     - path: tests/test1/test_guardian.py

### 06.53-01-PLAN.md:30
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:30`

>       contains: test_guardian_proxy_create_parent_parity

### 06.53-01-PLAN.md:32
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:32`

>     - from: src/crud_views_guardian/lib/views.py

### 06.53-01-PLAN.md:33
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:33`

>       to: src/crud_views/lib/ancestors.py

### 06.53-01-PLAN.md:34
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:34`

>       via: cv_create_has_access passes the resolver result to the unchanged _immediate_parent_access

### 06.53-01-PLAN.md:35
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:35`

>     - from: tests/test1/test_guardian.py

### 06.53-01-PLAN.md:36
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:36`

>       to: src/crud_views/lib/link_access.py

### 06.53-01-PLAN.md:37
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:37`

>       via: check_link_access calls a registered stock Guardian create with known_ancestors

### 06.53-01-PLAN.md:41
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:41`

> Correct Guardian parent interpretation for issue #418 AC1–AC3 while preserving D-40/D-41/D-46/D-49 and D-53/D-54.

### 06.53-01-PLAN.md:47
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:47`

> @/home/alex/.codex/gsd-core/workflows/execute-plan.md

### 06.53-01-PLAN.md:48
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:48`

> @/home/alex/.codex/gsd-core/templates/summary.md

### 06.53-01-PLAN.md:52
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:52`

> @CLAUDE.md

### 06.53-01-PLAN.md:53
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:53`

> @.planning/PROJECT.md

### 06.53-01-PLAN.md:54
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:54`

> @.planning/ROADMAP.md

### 06.53-01-PLAN.md:55
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:55`

> @.planning/STATE.md

### 06.53-01-PLAN.md:56
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:56`

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-CONTEXT.md

### 06.53-01-PLAN.md:57
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:57`

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-ISSUE-418.md

### 06.53-01-PLAN.md:58
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:58`

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-RESEARCH.md

### 06.53-01-PLAN.md:59
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:59`

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-PATTERNS.md

### 06.53-01-PLAN.md:60
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:60`

> @superpowers/specs/2026-11-23-link-access-check-design.md

### 06.53-01-PLAN.md:64
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:64`

> Primary noun: supplied parent row, identified by concrete-model compatibility. Decision: no-change. The detected fallback/custom terms do not reopen the approved identity model: compatible supplied parents take priority, and the child fallback applies only to child-only input. The correction belongs in the existing default resolver. No schema-push pattern applies to the isolated Python test table.

### 06.53-01-PLAN.md:71
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:71`

> - `tests/test1/test_guardian.py`: `cv_proxy_create` fixture, containing registered stock `ProxyBookCreate`; `test_guardian_proxy_create_parent_parity` (task 1).

### 06.53-01-PLAN.md:72
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:72`

> - Same file: `cv_folder_create` transactional fixture, its isolated `Folder` and `FolderProxy` model classes and registered `FolderCreate`/`DelegatingFolderCreate` classes; `test_guardian_supplied_folder_identity` (task 2). Only Folder has a temporary table; no production model, shared catalogue edit or migration.

### 06.53-01-PLAN.md:73
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:73`

> - Same file: `test_guardian_proxy_create_child_fallback`, `test_guardian_proxy_create_override_denial`, `test_guardian_proxy_create_parent_grants`, and the fixture-local registered `DenyCreate` (task 3).

### 06.53-01-PLAN.md:74
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:74`

> - Existing references reused unchanged: Publisher/PublisherProxy/Book, `_user`, `isolated_routes`, `_immediate_parent_access`, existing M2M/missing/unrelated tests. Local build callbacks remain inside their owning fixture rather than becoming shared helpers.

### 06.53-01-PLAN.md:79
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:79`

>   <name>Task 1: Allow one saved proxy-declared parent through the real public and default paths</name>

### 06.53-01-PLAN.md:80
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:80`

>   <precondition>The existing .nox/tests-3-12-django-6-0/bin/python executes with pytest and Django; PYTHONPATH=src:. resolves both packages into this checkout.</precondition>

### 06.53-01-PLAN.md:82
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:82`

>   <files>src/crud_views_guardian/lib/views.py, tests/test1/test_guardian.py</files>

### 06.53-01-PLAN.md:83
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:83`

>   <read_first>src/crud_views_guardian/lib/views.py: GuardianCreateViewPermissionRequired and its resolver; src/crud_views/lib/link_access.py: check_link_access; tests/test1/test_guardian.py: direct create helper cases; tests/test1/test_ancestor_authorization.py: isolated_routes and _user; tests/test1/app/models.py: PublisherProxy and Book.</read_first>

### 06.53-01-PLAN.md:85
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:85`

>     - With the parent declared as PublisherProxy and parent AncestorPolicy(provider="none"), an active persisted actor and the same saved Publisher row produce LinkAccess.ALLOWED for public calls and True for default-hook calls, for concrete and proxy representations.

### 06.53-01-PLAN.md:88
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:88`

>   <action>Per CONTEXT's supplied-parent decision and AC1, add cv_proxy_create using isolated_routes, unique names, explicit ParentViewSet attribute="publisher", a GuardianViewSet parent with PublisherProxy and AncestorPolicy(provider="none"), and Book as child. Register ProxyBookCreate on the child ViewSet using GuardianCreateViewPermissionRequired. Create the actor and saved row through existing fixtures/_user. Add test_guardian_proxy_create_parent_parity parametrized by concrete/proxy representation and public/default-hook entry point, asserting each entry point's actual return contract. Run it before the correction and retain the real failing evidence. In _cv_guardian_create_parent, normalize the local declared parent model to its _meta.concrete_model so both existing supplied-object and resolved-candidate checks use the same predicate as public validation (D-54). Preserve the supplied instance and the existing child predicate, M2M exclusion and ObjectDoesNotExist handling. Clarify the resolver docstring's parent-first and child-only behavior. Leave every other production function, private renderer path, router, cache and configuration unchanged. Run the regression again; do not fabricate RED if the source was already corrected by concurrent work.</action>

### 06.53-01-PLAN.md:91
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:91`

>     <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_guardian.py::test_guardian_proxy_create_parent_parity -q</automated>

### 06.53-01-PLAN.md:98
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:98`

>   <name>Task 2: Prove cold self-FK precedence and zero parent-row loading</name>

### 06.53-01-PLAN.md:99
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:99`

>   <files>tests/test1/test_guardian.py</files>

### 06.53-01-PLAN.md:100
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:100`

>   <read_first>tests/test1/test_delete_inspection.py: test_native_restrict_closure_and_cycles_use_real_rows; tests/test1/test_public_link_access.py: cold-row CaptureQueriesContext assertions; src/crud_views/lib/ancestors.py: _immediate_parent_access and _same_row; the fixture and test authored in task 1.</read_first>

### 06.53-01-PLAN.md:102
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:102`

>     - A Folder with a different containing-folder PK is itself the permission input when supplied as Folder or FolderProxy.

### 06.53-01-PLAN.md:103
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:103`

>     - Each freshly reloaded input has an uncached parent relation before and after each measured public/default/delegating call; no SELECT/JOIN reads Folder's table.

### 06.53-01-PLAN.md:106
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:106`

>   <action>Implement AC2 with cv_folder_create under isolate_apps("tests.test1.app"), a nullable self-FK Folder.parent, FolderProxy(proxy=True), app_label="app", and one temporary table created/deleted in schema_editor with finally cleanup. Use transaction-enabled database tests for schema editing. Use isolated_routes for a proxy-declared parent and concrete child ViewSet with explicit ParentViewSet attribute="parent"; register stock FolderCreate and DelegatingFolderCreate, whose hook records its arguments then calls the real super().cv_create_has_access. Build distinct containing and supplied rows before measurement and assert their PKs differ. For test_guardian_supplied_folder_identity, parameterize concrete/proxy representation, stock/delegating target and public/direct-default invocation. Reload the supplied row separately before EVERY measured call; assert no cached parent relation before or after. Wrap the Guardian views module's imported _immediate_parent_access at its use site and forward to the real helper. Capture every non-null input object's identity/PK and rendering-view argument, then capture SQL only around the call. Public calls must check the supplied row twice, direct calls once; use None rendering view for these public/direct controls. Assert the enum/boolean result separately, supplied PK rather than containing PK, and zero SELECT/JOIN references to Folder's db_table. Include an explicitly loaded containing-folder control outside measurement. Do not replace the parent provider, warm the descriptor, or use only a state spy as row evidence. Task 1 can already make these expansion cases pass; record that honestly rather than introducing an artificial failure.</action>

### 06.53-01-PLAN.md:107
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:107`

>   <acceptance_criteria>Every representation/target/entry-point case observes only the supplied row at the real immediate-parent boundary, has zero Folder SELECTs and retains the cold relation cache. Delegating overrides really call super(); explicit containing input remains supported. Temporary tables and registries clean up on failure.</acceptance_criteria>

### 06.53-01-PLAN.md:109
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:109`

>     <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_guardian.py::test_guardian_supplied_folder_identity -n 6 -q</automated>

### 06.53-01-PLAN.md:110
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:110`

>     <fails_when>Nonzero exit, no collected cases, containing-folder PK observed for supplied input, an unexpected helper call count, a warmed parent cache, or any Folder SELECT/JOIN.</fails_when>

### 06.53-01-PLAN.md:116
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:116`

>   <name>Task 3: Preserve child fallback, independent denial and provider semantics</name>

### 06.53-01-PLAN.md:117
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:117`

>   <files>tests/test1/test_guardian.py</files>

### 06.53-01-PLAN.md:118
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:118`

>   <read_first>tests/test1/test_guardian.py: existing own-child, missing-parent and unrelated-input cases; tests/test1/test_guardian_parent_none.py: M2M/default-hook cases; tests/test1/test_public_link_access.py: test_public_guardian_create_admission; tests/test1/test_guardian_content_types.py; tests/test1/test_ancestor_helpers.py: request-resolved parent identity coverage.</read_first>

### 06.53-01-PLAN.md:120
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:120`

>     - A saved Book supplied only as a child resolves its Publisher FK and passes the proxy-declared parent's compatibility test.

### 06.53-01-PLAN.md:122
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:122`

>     - Existing explicit parent/M2M, ambiguous child, missing relation, unrelated object, inactive actor, content-type and same-row substitution controls retain their results.

### 06.53-01-PLAN.md:124
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:124`

>   <action>Implement AC3 and retain D-40/D-46/D-49: add test_guardian_proxy_create_child_fallback using the task-1 ViewSets and a saved Book reloaded with a cold publisher relation; call the default hook directly, observe its resolved concrete Publisher at the real helper, and compare with an explicit parent. Add test_guardian_proxy_create_override_denial using a registered DenyCreate class whose override returns False; record actor/parent gates before the hook, assert LinkAccess.DENIED_PERMISSION, hook rendering_view None and no state call. Add test_guardian_proxy_create_parent_grants under a protected Guardian parent: use existing object-grant helpers and configured content type, with different saved Publishers; an active actor holding only another row's grant denies and the correct row's grant allows. Re-fetch the actor after granting to respect existing grant lifetime. Keep all existing request, missing/unrelated, explicit M2M/ambiguous M2M child and content-type expectations intact and execute their existing suites. Preserve same-row substitution and rendering-view behavior by executing test_ancestor_helpers.py, without editing that helper or inventing fake views. Keep further production work within the resolver if a regression reveals a defect attributable to this correction; surface evidence for any required broader change.</action>

### 06.53-01-PLAN.md:125
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:125`

>   <acceptance_criteria>Proxy-declared single-FK fallback permits the correct parent; wrong-row grants and false overrides deny. Existing M2M/invalid-input/request/provider/content-type/rendering-view tests pass without weakened assertions or changed pins.</acceptance_criteria>

### 06.53-01-PLAN.md:127
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:127`

>     <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_guardian.py tests/test1/test_guardian_parent_none.py tests/test1/test_guardian_child_link_visibility.py tests/test1/test_guardian_content_types.py tests/test1/test_ancestor_helpers.py -n 6 -q</automated>

### 06.53-01-PLAN.md:130
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:130`

>   <done>AC3 and the Guardian portion of AC6 pass with existing provider, ordering and request behavior intact.</done>

### 06.53-01-PLAN.md:140
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:140`

> | Caller object → parent resolver → provider | Object representation must preserve the supplied authorization row. |

### 06.53-01-PLAN.md:141
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:141`

> | Actor/declared gates → project hook | Overrides cannot bypass actor or parent admission, and may still deny. |

### 06.53-01-PLAN.md:145
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:145`

> | T-06.53-01 | Elevation of privilege | _cv_guardian_create_parent | high | mitigate | Tasks 1–2 prefer compatible supplied rows and observe exact PK plus cold SQL for self-FK overlap. |

### 06.53-01-PLAN.md:146
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:146`

> | T-06.53-02 | Elevation of privilege | cv_create_has_access and provider | high | mitigate | Task 3 proves wrong-row grant and false-hook denial; preserved actor/provider/content-type/request suites remain mandatory. |

### 06.53-01-PLAN.md:147
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:147`

> | T-06.53-03 | Denial of service | Parent normalization | medium | mitigate | Task 2 asserts zero Folder domain reads without masking legitimate permission queries. |

### 06.53-01-PLAN.md:156
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:156`

> AC1–AC3 are executable and passing; only the existing resolver changes in production. A supplied parent never follows its relation, child-only fallback remains bounded, and request authorization stays authoritative.

### 06.53-01-PLAN.md:160
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-PLAN.md:160`

> Create `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-SUMMARY.md` with new node IDs, actual RED/GREEN evidence, verification results and limitations. Do not claim the final full-suite gate before plan 03 runs it.

### 06.53-02-PLAN.md:2
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:2`

> phase: 06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject

### 06.53-02-PLAN.md:8
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:8`

>   - src/crud_views/lib/link_access.py

### 06.53-02-PLAN.md:9
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:9`

>   - tests/test1/test_public_link_access.py

### 06.53-02-PLAN.md:20
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:20`

>     - An unregistered subclass inheriting its ViewSet/key raises the prefixed configuration error before delegation, permission or state.

### 06.53-02-PLAN.md:25
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:25`

>     - path: src/crud_views/lib/link_access.py

### 06.53-02-PLAN.md:26
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:26`

>       provides: Inline exact target membership validation in check_link_access

### 06.53-02-PLAN.md:27
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:27`

>       contains: get_all_views

### 06.53-02-PLAN.md:28
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:28`

>     - path: tests/test1/test_public_link_access.py

### 06.53-02-PLAN.md:30
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:30`

>       contains: test_public_unregistered_target_before_hooks

### 06.53-02-PLAN.md:32
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:32`

>     - from: src/crud_views/lib/link_access.py

### 06.53-02-PLAN.md:33
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:33`

>       to: src/crud_views/lib/viewset/__init__.py

### 06.53-02-PLAN.md:34
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:34`

>       via: check_link_access inspects get_all_views().values() by class identity

### 06.53-02-PLAN.md:35
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:35`

>     - from: tests/test1/test_public_link_access.py

### 06.53-02-PLAN.md:36
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:36`

>       to: src/crud_views/lib/view/meta.py

### 06.53-02-PLAN.md:37
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:37`

>       via: Unregistered inherited attributes differ from metaclass registration with declared cv_viewset

### 06.53-02-PLAN.md:45
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:45`

> @/home/alex/.codex/gsd-core/workflows/execute-plan.md

### 06.53-02-PLAN.md:46
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:46`

> @/home/alex/.codex/gsd-core/templates/summary.md

### 06.53-02-PLAN.md:50
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:50`

> @CLAUDE.md

### 06.53-02-PLAN.md:51
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:51`

> @.planning/PROJECT.md

### 06.53-02-PLAN.md:52
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:52`

> @.planning/ROADMAP.md

### 06.53-02-PLAN.md:53
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:53`

> @.planning/STATE.md

### 06.53-02-PLAN.md:54
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:54`

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-CONTEXT.md

### 06.53-02-PLAN.md:55
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:55`

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-ISSUE-418.md

### 06.53-02-PLAN.md:56
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:56`

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-RESEARCH.md

### 06.53-02-PLAN.md:57
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:57`

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-PATTERNS.md

### 06.53-02-PLAN.md:58
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:58`

> @.planning/phases/06.52-publish-check-link-access-as-the-documented-way-to-decide-a/06.52-CONTEXT.md

### 06.53-02-PLAN.md:59
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:59`

> @superpowers/specs/2026-11-23-link-access-check-design.md

### 06.53-02-PLAN.md:63
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:63`

> Primary noun: exact registered destination class. Decision: no-change. Custom keys do not introduce another identity system; identity among this ViewSet's existing registry values is authoritative independently of cv_key. The approved issue settles this boundary, so no new decision checkpoint is needed.

### 06.53-02-PLAN.md:68
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:68`

> Only the two existing files in files_modified change. New symbols in `tests/test1/test_public_link_access.py`:

### 06.53-02-PLAN.md:70
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:70`

> - `registered_public_targets` fixture, with local `RegisteredList`, `UnregisteredList`, `ExplicitList`, `CustomList`, and `RegisteredCard` classes isolated by existing `isolated_routes` (tasks 1–2).

### 06.53-02-PLAN.md:71
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:71`

> - `test_public_unregistered_target_before_hooks` and `test_public_registered_base_target` (task 1).

### 06.53-02-PLAN.md:72
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:72`

> - `test_public_registered_subclass_and_custom_key` and `test_public_registered_card_alias` (task 2).

### 06.53-02-PLAN.md:74
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:74`

> Existing references reused unchanged: `_watch_authorization`, `public_actor`, `ViewSet.get_all_views`, `register_view_class`, `get_view_class`, and `CrudViewMetaClass`. No new registry helper or production file.

### 06.53-02-PLAN.md:80
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:80`

>   <precondition>The existing .nox/tests-3-12-django-6-0/bin/python executes with pytest and PYTHONPATH=src:. imports checkout source.</precondition>

### 06.53-02-PLAN.md:82
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:82`

>   <files>src/crud_views/lib/link_access.py, tests/test1/test_public_link_access.py</files>

### 06.53-02-PLAN.md:83
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:83`

>   <read_first>src/crud_views/lib/link_access.py: check_link_access and private engine; src/crud_views/lib/viewset/__init__.py: get_all_views/register_view_class; src/crud_views/lib/view/meta.py: CrudViewMetaClass.__new__; tests/test1/test_public_link_access.py: _watch_authorization and public_actor; tests/test1/test_ancestor_authorization.py: isolated_routes.</read_first>

### 06.53-02-PLAN.md:86
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:86`

>     - A subclass inheriting cv_viewset/cv_key without declaring or explicitly registering itself raises ImproperlyConfigured before every watched delegation/permission/state method for ordinary, anonymous and superuser actors.

### 06.53-02-PLAN.md:87
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:87`

>     - Existing non-class and missing-ViewSet errors retain priority; an unregistered class is rejected before container/object validation and delegation.

### 06.53-02-PLAN.md:89
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:89`

>   <action>Per CONTEXT's exact-registered-target decision and AC4, build registered_public_targets with the existing route isolation helper, a top-level Publisher ViewSet and a real RegisteredList. Derive UnregisteredList without a class-local cv_viewset and give it a differing state hook as in the issue; assert its inherited ViewSet/key and absence by identity from registry values before the call. Add test_public_registered_base_target using the real engine and test_public_unregistered_target_before_hooks using _watch_authorization and public_actor. Include a malformed known_ancestors control to pin membership validation immediately after class/ViewSet presence. Run the failing rejection test, then add one inline identity-membership check over viewset.get_all_views().values() directly after the current class/missing-ViewSet checks. Raise ImproperlyConfigured with the message "check_link_access requires a target registered with its own ViewSet." Use identity, not equality, cv_key matching or _registered_key's fallback. Clarify the public docstring's target-registration rule while distinguishing object-parent membership, which remains unchecked. Preserve every private function/constant, public signature/enum and subsequent validation/delegation. Re-run the focused cases; record actual RED/GREEN evidence.</action>

### 06.53-02-PLAN.md:90
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:90`

>   <acceptance_criteria>Unregistered inherited targets fail with the required prefix and all watched calls uncalled for every actor; the registered base still uses the actual engine. Class/missing-ViewSet validation remains first. Only check_link_access and its docstring change in production.</acceptance_criteria>

### 06.53-02-PLAN.md:92
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:92`

>     <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_public_link_access.py::test_public_unregistered_target_before_hooks tests/test1/test_public_link_access.py::test_public_registered_base_target -q</automated>

### 06.53-02-PLAN.md:100
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:100`

>   <files>tests/test1/test_public_link_access.py</files>

### 06.53-02-PLAN.md:101
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:101`

>   <read_first>tests/test1/test_public_link_access.py: task-1 fixture, existing signature/validation/compatible-object cases; src/crud_views/lib/viewset/__init__.py: register_view_class and get_view_class; src/crud_views/lib/view/meta.py: declared-attribute registration.</read_first>

### 06.53-02-PLAN.md:103
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:103`

>     - ExplicitList declares its ViewSet and a fresh key, registers normally and is accepted.

### 06.53-02-PLAN.md:104
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:104`

>     - CustomList inherits the base cv_key but is explicitly registered under a distinct custom key and is accepted without changing that cv_key.

### 06.53-02-PLAN.md:105
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:105`

>     - A separate card-only ViewSet resolves get_view_class("list") to RegisteredCard, whose identity is accepted by the public checker.

### 06.53-02-PLAN.md:107
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:107`

>   <action>Expand registered_public_targets with ExplicitList explicitly declaring cv_viewset and an unused cv_key, CustomList inheriting its key and registered through register_view_class under a different fresh key, and RegisteredCard on a separate card-only ViewSet. Keep setup inside existing isolated_routes so registries/cache state are restored. Add test_public_registered_subclass_and_custom_key and test_public_registered_card_alias. For all accepted cases call the real public checker/private engine with a valid actor, assert ALLOWED, and record that permission/state evaluate the selected class; do not mock delegation to manufacture acceptance. Assert custom registration key differs from cv_key and the alias returns the exact registered card identity. Preserve P52-01–P52-08 and D-53/D-54 by running the full public module and unchanged private/consumer modules using the established commands below. Do not edit registry/metaclass/router implementation or move package consumers to the public wrapper. Tests may already pass after task 1; report expansion coverage without inventing a failure.</action>

### 06.53-02-PLAN.md:110
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:110`

>     <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_public_link_access.py -n 6 -q</automated>

### 06.53-02-PLAN.md:112
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:112`

>     <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_link_access.py tests/test1/test_link_consumers.py -n 6 -q</automated>

### 06.53-02-PLAN.md:130
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:130`

> | T-06.53-04 | Tampering | check_link_access target | high | mitigate | Task 1 requires exact registry value identity and tests inherited unregistered classes before all hooks. |

### 06.53-02-PLAN.md:136
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:136`

> All commands run from checkout root with PYTHONPATH=src:. and recorder disabled. Broad public and private/consumer commands are inherited verbatim from prior successful plans. Source/test paths were confirmed with git ls-files at a98d1e3f. Plan 01 owns separate files and may execute concurrently; no SUMMARY from it is needed. Plan 03 performs combined final validation after both finish.

### 06.53-02-PLAN.md:144
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-PLAN.md:144`

> Create `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-SUMMARY.md` with named regression coverage, actual RED/GREEN evidence and preserved public/private contracts.

### 06.53-03-PLAN.md:2
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:2`

> phase: 06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject

### 06.53-03-PLAN.md:8
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:8`

>   - docs/reference/guardian.md

### 06.53-03-PLAN.md:9
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:9`

>   - docs/reference/link_access.md

### 06.53-03-PLAN.md:10
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:10`

>   - docs/migrating-1.0.md

### 06.53-03-PLAN.md:11
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:11`

>   - CHANGELOG.md

### 06.53-03-PLAN.md:12
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:12`

>   - tests/test1/test_link_access_docs.py

### 06.53-03-PLAN.md:23
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:23`

>     - Readers can distinguish supplied-parent precedence from child-only FK fallback and explicitly pass folder.parent for the containing row.

### 06.53-03-PLAN.md:28
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:28`

>     - path: docs/reference/guardian.md

### 06.53-03-PLAN.md:29
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:29`

>       provides: Correct parent-first create input contract

### 06.53-03-PLAN.md:30
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:30`

>       contains: folder.parent

### 06.53-03-PLAN.md:31
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:31`

>     - path: docs/reference/link_access.md

### 06.53-03-PLAN.md:33
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:33`

>       contains: check_link_access

### 06.53-03-PLAN.md:34
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:34`

>     - path: docs/migrating-1.0.md

### 06.53-03-PLAN.md:36
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:36`

>       contains: folder.parent

### 06.53-03-PLAN.md:37
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:37`

>     - path: CHANGELOG.md

### 06.53-03-PLAN.md:40
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:40`

>     - path: tests/test1/test_link_access_docs.py

### 06.53-03-PLAN.md:42
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:42`

>       contains: test_issue418_reference_contract

### 06.53-03-PLAN.md:44
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:44`

>     - from: docs/reference/guardian.md

### 06.53-03-PLAN.md:45
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:45`

>       to: docs/migrating-1.0.md

### 06.53-03-PLAN.md:47
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:47`

>     - from: docs/reference/link_access.md

### 06.53-03-PLAN.md:48
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:48`

>       to: src/crud_views/lib/link_access.py

### 06.53-03-PLAN.md:50
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:50`

>     - from: tests/test1/test_link_access_docs.py

### 06.53-03-PLAN.md:51
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:51`

>       to: docs/reference/guardian.md

### 06.53-03-PLAN.md:60
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:60`

> @/home/alex/.codex/gsd-core/workflows/execute-plan.md

### 06.53-03-PLAN.md:61
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:61`

> @/home/alex/.codex/gsd-core/templates/summary.md

### 06.53-03-PLAN.md:65
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:65`

> @CLAUDE.md

### 06.53-03-PLAN.md:66
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:66`

> @.planning/PROJECT.md

### 06.53-03-PLAN.md:67
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:67`

> @.planning/ROADMAP.md

### 06.53-03-PLAN.md:68
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:68`

> @.planning/STATE.md

### 06.53-03-PLAN.md:69
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:69`

> @.planning/REQUIREMENTS.md

### 06.53-03-PLAN.md:70
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:70`

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-CONTEXT.md

### 06.53-03-PLAN.md:71
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:71`

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-ISSUE-418.md

### 06.53-03-PLAN.md:72
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:72`

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-RESEARCH.md

### 06.53-03-PLAN.md:73
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:73`

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-PATTERNS.md

### 06.53-03-PLAN.md:74
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:74`

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-VALIDATION.md

### 06.53-03-PLAN.md:75
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:75`

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-SUMMARY.md

### 06.53-03-PLAN.md:76
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:76`

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-SUMMARY.md

### 06.53-03-PLAN.md:81
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:81`

> The five files in files_modified already exist. New symbols are `test_issue418_reference_contract` (task 1) and `test_issue418_migration_and_release` (task 2), both in `tests/test1/test_link_access_docs.py`. Reuse `_flat`, `_section`, existing path constants and executable examples; introduce no new parser, fixture framework, production symbol or source path. Existing tests/source are inputs; `.nox` and `.venv` are verification tools only. The plan SUMMARY records actual command results and final revision, not a generated baseline or certification of unrun environments.

### 06.53-03-PLAN.md:87
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:87`

>   <files>docs/reference/guardian.md, docs/reference/link_access.md, tests/test1/test_link_access_docs.py</files>

### 06.53-03-PLAN.md:88
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:88`

>   <read_first>docs/reference/guardian.md: Create button visibility, Known ancestry, What the create access helpers accept; docs/reference/link_access.md: Caller inputs and validation, Evaluation and errors, Limits and custom callers; tests/test1/test_link_access_docs.py: existing contract/section/example tests; completed plan 01/02 summaries and their two corrected entry points.</read_first>

### 06.53-03-PLAN.md:89
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:89`

>   <action>Implement AC5 from CONTEXT's documentation decision. In the Guardian input table and adjacent explanation, describe concrete-model-compatible supplied parents first, including proxy-declared parents, and retain the original instance. Restrict own-child FK convenience to input fitting solely as a child and apply the same compatibility to its resolved parent. Use a concrete Folder overlap example: with folder.parent holding a different row, supplying folder checks folder, while callers intending the containing row explicitly pass folder.parent. Retain explicit M2M parent acceptance, ambiguous M2M child/missing/unrelated denials, actor/declared gates before hooks, project false denial, provider/content-type behavior, bounded direct hooks, request-resolved same-row substitution and rendering-view differences (D-40/D-41/D-46/D-49/D-53). Explain zero ancestor-row lookups for an already supplied compatible parent without promising zero permission queries. In the public reference's caller section, require the exact class in its own ViewSet registry values; inherited attributes alone fail, explicit registration and custom keys qualify independently of cv_key, and the existing list-to-card alias returns a valid registered class. State prefixed ImproperlyConfigured occurs after class/missing-ViewSet validation and before delegation/hooks. Preserve P52-01–P52-08, enum/signature, all six object/container validations and the three executable examples. Add test_issue418_reference_contract using existing section helpers for the new contract; amend an existing assertion only if its exact sentence contradicts #418 and record why. Keep unrelated headings and request-authority wording intact.</action>

### 06.53-03-PLAN.md:90
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:90`

>   <acceptance_criteria>Both reference pages match the implemented behavior; exact registration is distinguished from unchecked child-parent membership. The overlap example and query distinction are explicit. New documentation checks and existing executable public examples pass.</acceptance_criteria>

### 06.53-03-PLAN.md:92
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:92`

>     <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_link_access_docs.py -n 6 -q</automated>

### 06.53-03-PLAN.md:100
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:100`

>   <precondition>The existing .venv/bin/mkdocs executes; the available pytest runtime imports checkout source with the declared source-mode prefix.</precondition>

### 06.53-03-PLAN.md:101
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:101`

>   <files>docs/migrating-1.0.md, CHANGELOG.md, tests/test1/test_link_access_docs.py</files>

### 06.53-03-PLAN.md:102
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:102`

>   <read_first>docs/migrating-1.0.md: Link access hooks and Nested Guardian create access; CHANGELOG.md: Unreleased Link access hooks and existing correction sections; tests/test1/test_link_access_docs.py: migration/changelog expectations; phase VALIDATION.md and plan 01/02 summaries for exact new node IDs.</read_first>

### 06.53-03-PLAN.md:103
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:103`

>   <action>Finish AC5 by placing the Folder overlap and explicit folder.parent migration advice beside the existing pre-1.0 Link access hooks/Nested Guardian create access guidance. Explain how an inherited unregistered public target must use the registered destination or be explicitly registered, including custom-key independence. Retain the child-only single-FK convenience and direct-hook limits. Record both #418 corrections under Unreleased, preferably the existing Fixed section; qualify the existing Link access hooks sentence about own-child input so it agrees with the parent-first rule. Any new Breaking entry must have matching migrating-1.0 guidance in this same task. Add test_issue418_migration_and_release using existing section helpers to assert adjacent migration guidance and both unreleased corrections. Complete AC6 by running the commands below in order: documentation contract checks, affected behavior, request/trace/query/matrix preservation, full source suite with six workers, then strict MkDocs. Record command, exit, pass/fail/skip counts, elapsed time and source revision in the SUMMARY. Preserve all existing request expectations, goldens, matrix cells, historical receipts and query pins. If any fails, diagnose the failure and repair only the owned documentation/tests or return the concrete defect to the owning implementation plan; do not absorb unexplained behavior into a baseline or work on the excluded receipt line-ending issue. Repeat only gates affected by a subsequent correction, ensuring the final full run covers the final product source. Report unrun version-matrix, installed-distribution, recorder-enabled or downstream lanes honestly. No install, push, PR open, merge or issue closure belongs to this plan.</action>

### 06.53-03-PLAN.md:104
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:104`

>   <acceptance_criteria>Migration and changelog name both corrections and the Folder caller action; all AC1–AC6 new tests collect. Affected and request/cost preservation gates pass before the full six-worker run. Full suite and strict docs pass on final product source with no weakened baselines.</acceptance_criteria>

### 06.53-03-PLAN.md:106
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:106`

>     <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_link_access_docs.py -n 6 -q</automated>

### 06.53-03-PLAN.md:108
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:108`

>     <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_public_link_access.py tests/test1/test_guardian.py tests/test1/test_guardian_parent_none.py tests/test1/test_guardian_child_link_visibility.py tests/test1/test_guardian_content_types.py tests/test1/test_link_access.py tests/test1/test_link_consumers.py tests/test1/test_link_access_docs.py -n 6 -q</automated>

### 06.53-03-PLAN.md:110
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:110`

>     <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_authorization_matrix.py tests/test1/test_guardian_inactive.py tests/test1/test_ancestor_*.py tests/test1/test_access_trace*.py tests/test1/test_link_access_matrix.py tests/test1/test_link_consumer_costs.py tests/test1/test_guardian_checker_costs.py tests/test1/test_navbar_costs.py -n 6 -q</automated>

### 06.53-03-PLAN.md:112
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:112`

>     <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests -n 6 -q</automated>

### 06.53-03-PLAN.md:114
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:114`

>     <automated>.venv/bin/mkdocs build --strict</automated>

### 06.53-03-PLAN.md:116
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:116`

>     <human-check>Review the two references, adjacent Folder migration advice and both release corrections against the approved issue. This is an executor text review, not an added approval checkpoint.</human-check>

### 06.53-03-PLAN.md:133
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:133`

> | T-06.53-06 | Information disclosure | Reference/migration guidance | medium | mitigate | Tasks 1–2 explain exact parent row, caller action, registration and independent request authorization. |

### 06.53-03-PLAN.md:156
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:156`

> | GOAL | ROADMAP 06.53 | Supplied compatible parent parity and registered public destinations | 01/1–3, 02/1–2 | COVERED |

### 06.53-03-PLAN.md:159
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:159`

> | CONTEXT | Supplied-parent precedence | Concrete-compatible instance first, both parent checks, original row, direct/super/package agreement | 01/1–2 | COVERED |

### 06.53-03-PLAN.md:161
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:161`

> | CONTEXT | Self-FK overlap/query cost | Supplied Folder PK, cold relation, zero Folder SELECTs, explicit containing row | 01/2, 03/1–2 | COVERED |

### 06.53-03-PLAN.md:162
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:162`

> | CONTEXT | Ordering/provider/view preservation | Actor/ancestor/permission/state order, false override, configured content type, same-row rendering-view substitution, bounded direct hook | 01/3, 02/2, 03/2 | COVERED |

### 06.53-03-PLAN.md:163
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:163`

> | CONTEXT | Exact registered targets | Identity among own registry values after class/ViewSet checks, prefixed error before hooks; custom key/subclass/card alias | 02/1–2 | COVERED |

### 06.53-03-PLAN.md:167
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:167`

> | RESEARCH | Fixture pitfalls | Real stock hook/provider none, persisted actors/rows, cold SQL and actual permission input, grants on correct row | 01/1–3 | COVERED |

### 06.53-03-PLAN.md:183
Full anchor: `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-PLAN.md:183`

> Create `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-SUMMARY.md` mapping AC1–AC6 to actual evidence and reporting command results, source revision, preserved contracts and unrun lanes. Refresh the phase VALIDATION.md statuses from actual results only.
