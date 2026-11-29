# Phase 06.53 cycle 3 source-grounding inventory

Effective authority: `intel`. API-SURFACE.md:5 reports an empty JS-only map. Python declarations/fields, paths, CLI flags and revisions are outside effective adapter coverage and remain UNCHECKABLE. Direct source and filesystem observations are supplementary, never VERIFIED intel verdicts. Every non-skipped entry has its own drift-guard severity result (INFO, hardBlock=false); signatures are uncheckable.

Phase-status seam: `{"verdict": "uncheckable", "reason": "phase_not_in_roadmap", "phase": "06.53", "stateStatus": "Ready to plan", "roadmapStatus": null, "stateRank": 0, "roadmapRank": null, "authority": "STATE.md"}`. This is uncheckable, not consistent.

Declared future fixtures/tests/models/SUMMARY files are excluded from present-existence checks. Inherited D/P52 and local AC identifiers are not newly invented global requirements. The strings tests/source and docs/tests occur as prose categories rather than literal file promises; their lexical path inventory entries are uncheckable.

## Per-symbol verdicts

| Symbol | Kind | Verdict / seam | Current plan anchors | Supplementary evidence |
|---|---|---|---|---|
| `GuardianCreateViewPermissionRequired` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:85 | src/crud_views_guardian/lib/views.py:263 (direct declaration scan; not an intel verdict) |
| `_cv_guardian_create_parent` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:27, 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:150 | src/crud_views_guardian/lib/views.py:282 (direct declaration scan; not an intel verdict) |
| `check_link_access` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:37, 06.53-01-PLAN.md:85, 06.53-02-PLAN.md:26, 06.53-02-PLAN.md:34, 06.53-02-PLAN.md:83, 06.53-02-PLAN.md:89, 06.53-02-PLAN.md:90, 06.53-02-PLAN.md:130, 06.53-03-PLAN.md:34, 06.53-03-PLAN.md:105 | src/crud_views/lib/link_access.py:33 (direct declaration scan; not an intel verdict) |
| `LinkAccess` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:87, 06.53-01-PLAN.md:129 | src/crud_views/lib/link_access.py:22 (direct declaration scan; not an intel verdict) |
| `cv_create_has_access` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:34, 06.53-01-PLAN.md:85, 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:110, 06.53-01-PLAN.md:151 | src/crud_views_guardian/lib/views.py:306; tests/test1/test_cancel_permissions.py:475 (direct declaration scan; not an intel verdict) |
| `_immediate_parent_access` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:34, 06.53-01-PLAN.md:74, 06.53-01-PLAN.md:104, 06.53-01-PLAN.md:110 | src/crud_views/lib/ancestors.py:654 (direct declaration scan; not an intel verdict) |
| `_same_row` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:104 | src/crud_views/lib/ancestors.py:649 (direct declaration scan; not an intel verdict) |
| `_user` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:74, 06.53-01-PLAN.md:85, 06.53-01-PLAN.md:90 | tests/test1/test_guardian_parent_none.py:271; tests/test1/test_ancestor_authorization.py:83; tests/test1/test_authorization_templates.py:398; tests/test1/test_guardian_policy.py:168; tests/test1/test_ancestor_docs.py:174; tests/test1/test_fragment_authorization.py:398 (direct declaration scan; not an intel verdict) |
| `isolated_routes` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:74, 06.53-01-PLAN.md:85, 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:110, 06.53-02-PLAN.md:70, 06.53-02-PLAN.md:83, 06.53-02-PLAN.md:89, 06.53-02-PLAN.md:107 | tests/test1/test_ancestor_authorization.py:47 (direct declaration scan; not an intel verdict) |
| `Publisher` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:74, 06.53-01-PLAN.md:85, 06.53-01-PLAN.md:87, 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:124, 06.53-01-PLAN.md:129, 06.53-02-PLAN.md:89 | tests/test1/app/models.py:32 (direct declaration scan; not an intel verdict) |
| `PublisherProxy` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:74, 06.53-01-PLAN.md:85, 06.53-01-PLAN.md:87, 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:129 | tests/test1/app/models.py:53 (direct declaration scan; not an intel verdict) |
| `Book` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:71, 06.53-01-PLAN.md:74, 06.53-01-PLAN.md:85, 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:124, 06.53-01-PLAN.md:125, 06.53-01-PLAN.md:129, 06.53-01-PLAN.md:166, 06.53-03-PLAN.md:90 | tests/test1/app/models.py:60 (direct declaration scan; not an intel verdict) |
| `ParentViewSet` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:110 | src/crud_views/lib/viewset/parentviewset.py:13 (direct declaration scan; not an intel verdict) |
| `GuardianViewSet` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:110 | src/crud_views_guardian/lib/viewset.py:46 (direct declaration scan; not an intel verdict) |
| `AncestorPolicy` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:87, 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:110 | src/crud_views/lib/ancestor_policy.py:46 (direct declaration scan; not an intel verdict) |
| `CaptureQueriesContext` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:104 | .nox/tests-3-12-django-6-0/lib/python3.12/site-packages/django/test/utils.py:706 |
| `ObjectDoesNotExist` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:90 | .nox/tests-3-12-django-6-0/lib/python3.12/site-packages/django/core/exceptions.py:22 |
| `ImproperlyConfigured` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:86, 06.53-02-PLAN.md:89 | .nox/tests-3-12-django-6-0/lib/python3.12/site-packages/django/core/exceptions.py:123 |
| `CrudViewMetaClass` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:74, 06.53-02-PLAN.md:83 | src/crud_views/lib/view/meta.py:8 (direct declaration scan; not an intel verdict) |
| `ViewSet` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:110, 06.53-01-PLAN.md:129, 06.53-02-PLAN.md:20, 06.53-02-PLAN.md:63, 06.53-02-PLAN.md:74, 06.53-02-PLAN.md:87, 06.53-02-PLAN.md:89, 06.53-02-PLAN.md:90, 06.53-02-PLAN.md:103, 06.53-02-PLAN.md:105, 06.53-02-PLAN.md:107, 06.53-02-PLAN.md:144, 06.53-02-PLAN.md:153, 06.53-03-PLAN.md:90, 06.53-03-PLAN.md:163 | src/crud_views/lib/viewset/__init__.py:51 (direct declaration scan; not an intel verdict) |
| `get_all_views` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:27, 06.53-02-PLAN.md:34, 06.53-02-PLAN.md:74, 06.53-02-PLAN.md:83, 06.53-02-PLAN.md:89 | src/crud_views/lib/viewset/__init__.py:237 (direct declaration scan; not an intel verdict) |
| `register_view_class` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:74, 06.53-02-PLAN.md:83, 06.53-02-PLAN.md:101, 06.53-02-PLAN.md:107 | src/crud_views/lib/viewset/__init__.py:352 (direct declaration scan; not an intel verdict) |
| `get_view_class` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:74, 06.53-02-PLAN.md:101, 06.53-02-PLAN.md:105, 06.53-02-PLAN.md:107 | src/crud_views/lib/viewset/__init__.py:375 (direct declaration scan; not an intel verdict) |
| `_registered_key` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:89 | src/crud_views/lib/ancestors.py:256 (direct declaration scan; not an intel verdict) |
| `_watch_authorization` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:74, 06.53-02-PLAN.md:83, 06.53-02-PLAN.md:89 | tests/test1/test_public_link_access.py:80 (direct declaration scan; not an intel verdict) |
| `public_actor` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:74, 06.53-02-PLAN.md:83, 06.53-02-PLAN.md:89 | tests/test1/test_public_link_access.py:74 (direct declaration scan; not an intel verdict) |
| `_flat` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:82 | tests/test1/test_label_mode_docs.py:64; tests/test1/test_guardian_policy.py:491; tests/test1/test_ancestor_manage.py:339 (direct declaration scan; not an intel verdict) |
| `_section` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:191, 06.53-03-PLAN.md:82 | src/crud_views/lib/navbar.py:40; tests/test1/test_snippet_docs.py:27; tests/test1/test_label_mode_docs.py:35 (direct declaration scan; not an intel verdict) |
| `isolate_apps` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:110 | .nox/tests-3-12-django-6-0/lib/python3.12/site-packages/django/test/utils.py:915 |
| `schema_editor` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:110 | .nox/tests-3-12-django-6-0/lib/python3.12/site-packages/django/db/backends/base/base.py:717 |
| `test_native_restrict_closure_and_cycles_use_real_rows` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:104 | tests/test1/test_delete_inspection.py:1216 (direct declaration scan; not an intel verdict) |
| `test_public_guardian_create_admission` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:122 | tests/test1/test_public_link_access.py:449 (direct declaration scan; not an intel verdict) |
| `ViewSet.get_all_views` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:74 | src/crud_views/lib/viewset/__init__.py:237 (direct declaration scan; not an intel verdict) |
| `CrudViewMetaClass.__new__` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:83 | src/crud_views/lib/view/meta.py:15 (direct declaration scan; not an intel verdict) |
| `super().cv_create_has_access` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:110 | src/crud_views_guardian/lib/views.py:306; tests/test1/test_cancel_permissions.py:475 (direct declaration scan; not an intel verdict) |
| `get_all_views().values()` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:34, 06.53-02-PLAN.md:89 | src/crud_views/lib/viewset/__init__.py:237 |
| `cv_viewset` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:110, 06.53-01-PLAN.md:129, 06.53-02-PLAN.md:37, 06.53-02-PLAN.md:86, 06.53-02-PLAN.md:89, 06.53-02-PLAN.md:107 | src/crud_views_workflow/lib/views.py:53; src/crud_views_workflow/lib/views.py:54; src/crud_views/templatetags/crud_views.py:653; src/crud_views/templatetags/crud_views.py:663 |
| `cv_key` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:110, 06.53-01-PLAN.md:129, 06.53-02-PLAN.md:63, 06.53-02-PLAN.md:86, 06.53-02-PLAN.md:89, 06.53-02-PLAN.md:104, 06.53-02-PLAN.md:107, 06.53-02-PLAN.md:108, 06.53-03-PLAN.md:90 | src/crud_views_polymorphic/lib/create_select.py:33; src/crud_views_workflow/lib/views.py:25; src/crud_views/lib/breadcrumb.py:166; src/crud_views/lib/breadcrumb.py:168 |
| `known_ancestors` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:37, 06.53-02-PLAN.md:89 | src/crud_views/lib/link_access.py:33; src/crud_views/lib/link_access.py:46; src/crud_views/lib/link_access.py:47; src/crud_views/lib/link_access.py:59 |
| `rendering_view` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:110, 06.53-01-PLAN.md:129 | src/crud_views/templatetags/crud_views.py:663; src/crud_views/lib/navbar.py:95; src/crud_views/lib/link_access.py:70; src/crud_views/lib/link_access.py:73 |
| `_meta.concrete_model` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:90 | src/crud_views/lib/link_access.py:53; src/crud_views/lib/link_access.py:64; src/crud_views/lib/ancestors.py:309; src/crud_views/lib/ancestors.py:651 |
| `db_table` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:110 | tests/browser/conditional_formsets_server.py:147; tests/browser/queryset_downstream_server.py:61; tests/browser/queryset_conditional_server.py:65; tests/test1/test_public_link_access.py:637 |
| `provider` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:20, 06.53-01-PLAN.md:23, 06.53-01-PLAN.md:87, 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:110, 06.53-01-PLAN.md:120, 06.53-01-PLAN.md:129, 06.53-01-PLAN.md:130, 06.53-01-PLAN.md:135, 06.53-01-PLAN.md:145, 06.53-01-PLAN.md:151, 06.53-01-PLAN.md:165, 06.53-01-PLAN.md:166, 06.53-01-PLAN.md:168, 06.53-03-PLAN.md:90, 06.53-03-PLAN.md:103, 06.53-03-PLAN.md:104, 06.53-03-PLAN.md:162, 06.53-03-PLAN.md:167, 06.53-03-PLAN.md:183 | tests/test1/test_ancestor_auth_databases.py:381; tests/test1/test_delete_inspection.py:38; tests/test1/test_delete_inspection.py:570; tests/test1/test_guardian_delete.py:258; tests/test1/test_authorization_templates.py:911; tests/test1/test_polymorphic.py:129; tests/test1/test_link_consumer_costs.py:467; tests/test1/test_link_consumers.py:1367 |
| `attribute` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:110, 06.53-02-PLAN.md:37, 06.53-02-PLAN.md:101, 06.53-02-PLAN.md:107, 06.53-02-PLAN.md:125, 06.53-02-PLAN.md:143 | src/crud_views_workflow/models.py:20; src/crud_views/checks.py:74; src/crud_views/checks.py:490; src/crud_views/checks.py:609 |
| `app_label` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:110 | src/crud_views/lib/session.py:48 |
| `proxy` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:20, 06.53-01-PLAN.md:30, 06.53-01-PLAN.md:71, 06.53-01-PLAN.md:73, 06.53-01-PLAN.md:74, 06.53-01-PLAN.md:81, 06.53-01-PLAN.md:85, 06.53-01-PLAN.md:87, 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:93, 06.53-01-PLAN.md:110, 06.53-01-PLAN.md:122, 06.53-01-PLAN.md:124, 06.53-01-PLAN.md:125, 06.53-01-PLAN.md:129, 06.53-01-PLAN.md:130, 06.53-01-PLAN.md:166, 06.53-01-PLAN.md:176, 06.53-03-PLAN.md:90, 06.53-03-PLAN.md:91, 06.53-03-PLAN.md:182 | src/crud_views/lib/manage_report.py:106; src/crud_views/lib/manage_report.py:109; src/crud_views/lib/ancestors.py:307; src/crud_views/lib/deletion.py:65 |
| `folder.parent` | Python field/parameter | SKIPPED / not_applicable; hardBlock=False | 06.53-03-PLAN.md:24, 06.53-03-PLAN.md:31, 06.53-03-PLAN.md:37, 06.53-03-PLAN.md:90, 06.53-03-PLAN.md:104 | Declared future artifact; intentionally not checked for present existence. |
| `parent` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:2, 06.53-01-PLAN.md:20, 06.53-01-PLAN.md:21, 06.53-01-PLAN.md:22, 06.53-01-PLAN.md:26, 06.53-01-PLAN.md:27, 06.53-01-PLAN.md:30, 06.53-01-PLAN.md:34, 06.53-01-PLAN.md:41, 06.53-01-PLAN.md:56, 06.53-01-PLAN.md:57, 06.53-01-PLAN.md:58, 06.53-01-PLAN.md:59, 06.53-01-PLAN.md:64, 06.53-01-PLAN.md:71, 06.53-01-PLAN.md:73, 06.53-01-PLAN.md:74, 06.53-01-PLAN.md:81, 06.53-01-PLAN.md:87, 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:93, 06.53-01-PLAN.md:102, 06.53-01-PLAN.md:104, 06.53-01-PLAN.md:107, 06.53-01-PLAN.md:110, 06.53-01-PLAN.md:111, 06.53-01-PLAN.md:114, 06.53-01-PLAN.md:122, 06.53-01-PLAN.md:124, 06.53-01-PLAN.md:125, 06.53-01-PLAN.md:127, 06.53-01-PLAN.md:129, 06.53-01-PLAN.md:130, 06.53-01-PLAN.md:132, 06.53-01-PLAN.md:145, 06.53-01-PLAN.md:146, 06.53-01-PLAN.md:150, 06.53-01-PLAN.md:165, 06.53-01-PLAN.md:166, 06.53-01-PLAN.md:176, 06.53-01-PLAN.md:191, 06.53-01-PLAN.md:198, 06.53-01-PLAN.md:202, 06.53-02-PLAN.md:2, 06.53-02-PLAN.md:54, 06.53-02-PLAN.md:55, 06.53-02-PLAN.md:56, 06.53-02-PLAN.md:57, 06.53-02-PLAN.md:89, 06.53-02-PLAN.md:179, 06.53-03-PLAN.md:2, 06.53-03-PLAN.md:13, 06.53-03-PLAN.md:24, 06.53-03-PLAN.md:30, 06.53-03-PLAN.md:31, 06.53-03-PLAN.md:37, 06.53-03-PLAN.md:71, 06.53-03-PLAN.md:72, 06.53-03-PLAN.md:73, 06.53-03-PLAN.md:74, 06.53-03-PLAN.md:75, 06.53-03-PLAN.md:76, 06.53-03-PLAN.md:77, 06.53-03-PLAN.md:90, 06.53-03-PLAN.md:91, 06.53-03-PLAN.md:102, 06.53-03-PLAN.md:104, 06.53-03-PLAN.md:109, 06.53-03-PLAN.md:133, 06.53-03-PLAN.md:156, 06.53-03-PLAN.md:159, 06.53-03-PLAN.md:182, 06.53-03-PLAN.md:183, 06.53-03-PLAN.md:207 | src/crud_views/lib/ancestors.py:75 |
| `.nox/tests-3-12-django-6-0/bin/python` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:82, 06.53-01-PLAN.md:93, 06.53-01-PLAN.md:95, 06.53-01-PLAN.md:113, 06.53-01-PLAN.md:132, 06.53-02-PLAN.md:80, 06.53-02-PLAN.md:92, 06.53-02-PLAN.md:110, 06.53-02-PLAN.md:112, 06.53-03-PLAN.md:93, 06.53-03-PLAN.md:107, 06.53-03-PLAN.md:109, 06.53-03-PLAN.md:111, 06.53-03-PLAN.md:113 | .nox/tests-3-12-django-6-0/bin/python:1 (filesystem exists) |
| `.planning/PROJECT.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:53, 06.53-02-PLAN.md:51, 06.53-03-PLAN.md:67 | .planning/PROJECT.md:1 (filesystem exists) |
| `.planning/REQUIREMENTS.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:70 | .planning/REQUIREMENTS.md:1 (filesystem exists) |
| `.planning/ROADMAP.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:54, 06.53-02-PLAN.md:52, 06.53-03-PLAN.md:68 | .planning/ROADMAP.md:1 (filesystem exists) |
| `.planning/STATE.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:55, 06.53-02-PLAN.md:53, 06.53-03-PLAN.md:69 | .planning/STATE.md:1 (filesystem exists) |
| `.planning/phases/06.52-publish-check-link-access-as-the-documented-way-to-decide-a/06.52-CONTEXT.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:58 | .planning/phases/06.52-publish-check-link-access-as-the-documented-way-to-decide-a/06.52-CONTEXT.md:1 (filesystem exists) |
| `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-SUMMARY.md` | file/path | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:202, 06.53-03-PLAN.md:76 | Declared future artifact; intentionally not checked for present existence. |
| `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-SUMMARY.md` | file/path | SKIPPED / not_applicable; hardBlock=False | 06.53-02-PLAN.md:179, 06.53-03-PLAN.md:77 | Declared future artifact; intentionally not checked for present existence. |
| `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-SUMMARY.md` | file/path | SKIPPED / not_applicable; hardBlock=False | 06.53-03-PLAN.md:207 | Declared future artifact; intentionally not checked for present existence. |
| `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-CONTEXT.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:56, 06.53-02-PLAN.md:54, 06.53-03-PLAN.md:71 | .planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-CONTEXT.md:1 (filesystem exists) |
| `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-ISSUE-418.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:57, 06.53-02-PLAN.md:55, 06.53-03-PLAN.md:72 | .planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-ISSUE-418.md:1 (filesystem exists) |
| `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-PATTERNS.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:59, 06.53-02-PLAN.md:57, 06.53-03-PLAN.md:74 | .planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-PATTERNS.md:1 (filesystem exists) |
| `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-RESEARCH.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:58, 06.53-02-PLAN.md:56, 06.53-03-PLAN.md:73 | .planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-RESEARCH.md:1 (filesystem exists) |
| `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-VALIDATION.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:13, 06.53-03-PLAN.md:75, 06.53-03-PLAN.md:102 | .planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-VALIDATION.md:1 (filesystem exists) |
| `.venv/bin/mkdocs` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:101, 06.53-03-PLAN.md:115 | .venv/bin/mkdocs:1 (filesystem exists) |
| `/home/alex/.codex/gsd-core/templates/summary.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:48, 06.53-02-PLAN.md:46, 06.53-03-PLAN.md:62 | /home/alex/.codex/gsd-core/templates/summary.md:1 (filesystem exists) |
| `/home/alex/.codex/gsd-core/workflows/execute-plan.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:47, 06.53-02-PLAN.md:45, 06.53-03-PLAN.md:61 | /home/alex/.codex/gsd-core/workflows/execute-plan.md:1 (filesystem exists) |
| `CHANGELOG.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:11, 06.53-03-PLAN.md:38, 06.53-03-PLAN.md:102, 06.53-03-PLAN.md:103 | CHANGELOG.md:1 (filesystem exists) |
| `CLAUDE.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:52, 06.53-02-PLAN.md:50, 06.53-03-PLAN.md:66 | CLAUDE.md:1 (filesystem exists) |
| `docs/migrating-1.0.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:10, 06.53-03-PLAN.md:35, 06.53-03-PLAN.md:46, 06.53-03-PLAN.md:102, 06.53-03-PLAN.md:103 | docs/migrating-1.0.md:1 (filesystem exists) |
| `docs/reference/guardian.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:8, 06.53-03-PLAN.md:29, 06.53-03-PLAN.md:45, 06.53-03-PLAN.md:52, 06.53-03-PLAN.md:88, 06.53-03-PLAN.md:89 | docs/reference/guardian.md:1 (filesystem exists) |
| `docs/reference/link_access.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:9, 06.53-03-PLAN.md:32, 06.53-03-PLAN.md:48, 06.53-03-PLAN.md:88, 06.53-03-PLAN.md:89 | docs/reference/link_access.md:1 (filesystem exists) |
| `src/crud_views/lib/ancestors.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:33, 06.53-01-PLAN.md:104 | src/crud_views/lib/ancestors.py:1 (filesystem exists) |
| `src/crud_views/lib/link_access.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:36, 06.53-01-PLAN.md:85, 06.53-02-PLAN.md:8, 06.53-02-PLAN.md:25, 06.53-02-PLAN.md:32, 06.53-02-PLAN.md:82, 06.53-02-PLAN.md:83, 06.53-03-PLAN.md:49 | src/crud_views/lib/link_access.py:1 (filesystem exists) |
| `src/crud_views/lib/view/meta.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:36, 06.53-02-PLAN.md:83, 06.53-02-PLAN.md:101 | src/crud_views/lib/view/meta.py:1 (filesystem exists) |
| `src/crud_views/lib/viewset/__init__.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:33, 06.53-02-PLAN.md:83, 06.53-02-PLAN.md:101 | src/crud_views/lib/viewset/__init__.py:1 (filesystem exists) |
| `src/crud_views_guardian/lib/views.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:8, 06.53-01-PLAN.md:25, 06.53-01-PLAN.md:32, 06.53-01-PLAN.md:84, 06.53-01-PLAN.md:85 | src/crud_views_guardian/lib/views.py:1 (filesystem exists) |
| `superpowers/specs/2026-11-23-link-access-check-design.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:60, 06.53-02-PLAN.md:59 | superpowers/specs/2026-11-23-link-access-check-design.md:1 (filesystem exists) |
| `tests/test1/app/models.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:85 | tests/test1/app/models.py:1 (filesystem exists) |
| `tests/test1/test_access_trace*.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:111 | tests/test1/test_access_trace_docs.py:1 (filesystem exists); tests/test1/test_access_trace_contract.py:1 (filesystem exists); tests/test1/test_access_trace_validation.py:1 (filesystem exists); tests/test1/test_access_trace_user_fields.py:1 (filesystem exists); tests/test1/test_access_trace_recorder.py:1 (filesystem exists); tests/test1/test_access_trace_ci.py:1 (filesystem exists); tests/test1/test_access_trace_safety.py:1 (filesystem exists); tests/test1/test_access_trace_command.py:1 (filesystem exists); tests/test1/test_access_trace_limits.py:1 (filesystem exists); tests/test1/test_access_trace.py:1 (filesystem exists); tests/test1/test_access_trace_resources.py:1 (filesystem exists); tests/test1/test_access_trace_manage.py:1 (filesystem exists); tests/test1/test_access_trace_locales.py:1 (filesystem exists); tests/test1/test_access_trace_paths.py:1 (filesystem exists); tests/test1/test_access_trace_guardian.py:1 (filesystem exists); tests/test1/test_access_trace_ancestors.py:1 (filesystem exists); tests/test1/test_access_trace_middleware.py:1 (filesystem exists); tests/test1/test_access_trace_grid.py:1 (filesystem exists) |
| `tests/test1/test_ancestor_*.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:111 | tests/test1/test_ancestor_resources.py:1 (filesystem exists); tests/test1/test_ancestor_auth_databases.py:1 (filesystem exists); tests/test1/test_ancestor_structure.py:1 (filesystem exists); tests/test1/test_ancestor_actors.py:1 (filesystem exists); tests/test1/test_ancestor_migration.py:1 (filesystem exists); tests/test1/test_ancestor_policy.py:1 (filesystem exists); tests/test1/test_ancestor_resolution.py:1 (filesystem exists); tests/test1/test_ancestor_helpers.py:1 (filesystem exists); tests/test1/test_ancestor_boundaries.py:1 (filesystem exists); tests/test1/test_ancestor_authorization.py:1 (filesystem exists); tests/test1/test_ancestor_docs.py:1 (filesystem exists); tests/test1/test_ancestor_ordering.py:1 (filesystem exists); tests/test1/test_ancestor_operations.py:1 (filesystem exists); tests/test1/test_ancestor_databases.py:1 (filesystem exists); tests/test1/test_ancestor_redirect.py:1 (filesystem exists); tests/test1/test_ancestor_costs.py:1 (filesystem exists); tests/test1/test_ancestor_guardian.py:1 (filesystem exists); tests/test1/test_ancestor_manage.py:1 (filesystem exists) |
| `tests/test1/test_ancestor_authorization.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:85, 06.53-02-PLAN.md:83 | tests/test1/test_ancestor_authorization.py:1 (filesystem exists) |
| `tests/test1/test_ancestor_helpers.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:122, 06.53-01-PLAN.md:132 | tests/test1/test_ancestor_helpers.py:1 (filesystem exists) |
| `tests/test1/test_authorization_matrix.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:111 | tests/test1/test_authorization_matrix.py:1 (filesystem exists) |
| `tests/test1/test_delete_inspection.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:104 | tests/test1/test_delete_inspection.py:1 (filesystem exists) |
| `tests/test1/test_guardian.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:9, 06.53-01-PLAN.md:28, 06.53-01-PLAN.md:35, 06.53-01-PLAN.md:71, 06.53-01-PLAN.md:84, 06.53-01-PLAN.md:85, 06.53-01-PLAN.md:93, 06.53-01-PLAN.md:103, 06.53-01-PLAN.md:113, 06.53-01-PLAN.md:121, 06.53-01-PLAN.md:122, 06.53-01-PLAN.md:132, 06.53-03-PLAN.md:109 | tests/test1/test_guardian.py:1 (filesystem exists) |
| `tests/test1/test_guardian_checker_costs.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:111 | tests/test1/test_guardian_checker_costs.py:1 (filesystem exists) |
| `tests/test1/test_guardian_child_link_visibility.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:132, 06.53-03-PLAN.md:109 | tests/test1/test_guardian_child_link_visibility.py:1 (filesystem exists) |
| `tests/test1/test_guardian_content_types.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:122, 06.53-01-PLAN.md:132, 06.53-03-PLAN.md:109 | tests/test1/test_guardian_content_types.py:1 (filesystem exists) |
| `tests/test1/test_guardian_inactive.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:111 | tests/test1/test_guardian_inactive.py:1 (filesystem exists) |
| `tests/test1/test_guardian_parent_none.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:122, 06.53-01-PLAN.md:132, 06.53-03-PLAN.md:109 | tests/test1/test_guardian_parent_none.py:1 (filesystem exists) |
| `tests/test1/test_link_access.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:112, 06.53-03-PLAN.md:109 | tests/test1/test_link_access.py:1 (filesystem exists) |
| `tests/test1/test_link_access_docs.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:12, 06.53-03-PLAN.md:41, 06.53-03-PLAN.md:51, 06.53-03-PLAN.md:82, 06.53-03-PLAN.md:88, 06.53-03-PLAN.md:89, 06.53-03-PLAN.md:93, 06.53-03-PLAN.md:102, 06.53-03-PLAN.md:103, 06.53-03-PLAN.md:107, 06.53-03-PLAN.md:109 | tests/test1/test_link_access_docs.py:1 (filesystem exists) |
| `tests/test1/test_link_access_matrix.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:111 | tests/test1/test_link_access_matrix.py:1 (filesystem exists) |
| `tests/test1/test_link_consumer_costs.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:111 | tests/test1/test_link_consumer_costs.py:1 (filesystem exists) |
| `tests/test1/test_link_consumers.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:112, 06.53-03-PLAN.md:109 | tests/test1/test_link_consumers.py:1 (filesystem exists) |
| `tests/test1/test_navbar_costs.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:111 | tests/test1/test_navbar_costs.py:1 (filesystem exists) |
| `tests/test1/test_public_link_access.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:104, 06.53-01-PLAN.md:122, 06.53-02-PLAN.md:9, 06.53-02-PLAN.md:28, 06.53-02-PLAN.md:35, 06.53-02-PLAN.md:68, 06.53-02-PLAN.md:82, 06.53-02-PLAN.md:83, 06.53-02-PLAN.md:92, 06.53-02-PLAN.md:100, 06.53-02-PLAN.md:101, 06.53-02-PLAN.md:110, 06.53-03-PLAN.md:109 | tests/test1/test_public_link_access.py:1 (filesystem exists) |
| `-m` | CLI flag | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:64, 06.53-01-PLAN.md:93, 06.53-01-PLAN.md:95, 06.53-01-PLAN.md:110, 06.53-01-PLAN.md:113, 06.53-01-PLAN.md:132, 06.53-02-PLAN.md:92, 06.53-02-PLAN.md:110, 06.53-02-PLAN.md:112, 06.53-03-PLAN.md:90, 06.53-03-PLAN.md:93, 06.53-03-PLAN.md:101, 06.53-03-PLAN.md:107, 06.53-03-PLAN.md:109, 06.53-03-PLAN.md:111, 06.53-03-PLAN.md:113 | Not asserted: future artifact or unsupported external/runtime kind. |
| `-n` | CLI flag | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:113, 06.53-01-PLAN.md:129, 06.53-01-PLAN.md:132, 06.53-01-PLAN.md:168, 06.53-02-PLAN.md:110, 06.53-02-PLAN.md:112, 06.53-03-PLAN.md:93, 06.53-03-PLAN.md:103, 06.53-03-PLAN.md:104, 06.53-03-PLAN.md:107, 06.53-03-PLAN.md:109, 06.53-03-PLAN.md:111, 06.53-03-PLAN.md:113, 06.53-03-PLAN.md:183 | Not asserted: future artifact or unsupported external/runtime kind. |
| `-q` | CLI flag | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:93, 06.53-01-PLAN.md:95, 06.53-01-PLAN.md:113, 06.53-01-PLAN.md:132, 06.53-02-PLAN.md:92, 06.53-02-PLAN.md:110, 06.53-02-PLAN.md:112, 06.53-03-PLAN.md:26, 06.53-03-PLAN.md:90, 06.53-03-PLAN.md:93, 06.53-03-PLAN.md:107, 06.53-03-PLAN.md:109, 06.53-03-PLAN.md:111, 06.53-03-PLAN.md:113 | Not asserted: future artifact or unsupported external/runtime kind. |
| `--strict` | CLI flag | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:115 | Not asserted: future artifact or unsupported external/runtime kind. |
| `cv_proxy_create` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:71, 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:129 | Declared future artifact; intentionally not checked for present existence. |
| `ProxyBookCreate` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:71, 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:129 | Declared future artifact; intentionally not checked for present existence. |
| `test_guardian_proxy_create_parent_parity` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:30, 06.53-01-PLAN.md:71, 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:93 | Declared future artifact; intentionally not checked for present existence. |
| `cv_folder_create` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:72, 06.53-01-PLAN.md:110 | Declared future artifact; intentionally not checked for present existence. |
| `Folder` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:21, 06.53-01-PLAN.md:72, 06.53-01-PLAN.md:106, 06.53-01-PLAN.md:107, 06.53-01-PLAN.md:110, 06.53-01-PLAN.md:111, 06.53-01-PLAN.md:114, 06.53-01-PLAN.md:152, 06.53-01-PLAN.md:165, 06.53-03-PLAN.md:90, 06.53-03-PLAN.md:91, 06.53-03-PLAN.md:104, 06.53-03-PLAN.md:161 | Declared future artifact; intentionally not checked for present existence. |
| `FolderProxy` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:72, 06.53-01-PLAN.md:106, 06.53-01-PLAN.md:110 | Declared future artifact; intentionally not checked for present existence. |
| `FolderCreate` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:72, 06.53-01-PLAN.md:110 | Declared future artifact; intentionally not checked for present existence. |
| `DelegatingFolderCreate` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:72, 06.53-01-PLAN.md:110 | Declared future artifact; intentionally not checked for present existence. |
| `test_guardian_supplied_folder_identity` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:72, 06.53-01-PLAN.md:110, 06.53-01-PLAN.md:113 | Declared future artifact; intentionally not checked for present existence. |
| `test_guardian_proxy_create_child_fallback` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:73, 06.53-01-PLAN.md:129 | Declared future artifact; intentionally not checked for present existence. |
| `test_guardian_proxy_create_override_denial` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:73, 06.53-01-PLAN.md:129 | Declared future artifact; intentionally not checked for present existence. |
| `test_guardian_proxy_create_parent_grants` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:73, 06.53-01-PLAN.md:129 | Declared future artifact; intentionally not checked for present existence. |
| `DenyCreate` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-01-PLAN.md:73, 06.53-01-PLAN.md:129 | Declared future artifact; intentionally not checked for present existence. |
| `registered_public_targets` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-02-PLAN.md:70, 06.53-02-PLAN.md:89, 06.53-02-PLAN.md:107 | Declared future artifact; intentionally not checked for present existence. |
| `RegisteredList` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-02-PLAN.md:70, 06.53-02-PLAN.md:89, 06.53-02-PLAN.md:107 | Declared future artifact; intentionally not checked for present existence. |
| `UnregisteredList` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-02-PLAN.md:70, 06.53-02-PLAN.md:89 | Declared future artifact; intentionally not checked for present existence. |
| `ExplicitList` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-02-PLAN.md:70, 06.53-02-PLAN.md:103, 06.53-02-PLAN.md:107 | Declared future artifact; intentionally not checked for present existence. |
| `CustomList` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-02-PLAN.md:70, 06.53-02-PLAN.md:104, 06.53-02-PLAN.md:107, 06.53-02-PLAN.md:143 | Declared future artifact; intentionally not checked for present existence. |
| `RegisteredCard` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-02-PLAN.md:70, 06.53-02-PLAN.md:105, 06.53-02-PLAN.md:107 | Declared future artifact; intentionally not checked for present existence. |
| `test_public_unregistered_target_before_hooks` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-02-PLAN.md:30, 06.53-02-PLAN.md:71, 06.53-02-PLAN.md:89, 06.53-02-PLAN.md:92 | Declared future artifact; intentionally not checked for present existence. |
| `test_public_registered_base_target` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-02-PLAN.md:71, 06.53-02-PLAN.md:89, 06.53-02-PLAN.md:92 | Declared future artifact; intentionally not checked for present existence. |
| `test_public_registered_subclass_and_custom_key` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-02-PLAN.md:72, 06.53-02-PLAN.md:107 | Declared future artifact; intentionally not checked for present existence. |
| `test_public_registered_card_alias` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-02-PLAN.md:72, 06.53-02-PLAN.md:107 | Declared future artifact; intentionally not checked for present existence. |
| `test_issue418_reference_contract` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-03-PLAN.md:43, 06.53-03-PLAN.md:82, 06.53-03-PLAN.md:90 | Declared future artifact; intentionally not checked for present existence. |
| `test_issue418_migration_and_release` | new phase artifact | SKIPPED / not_applicable; hardBlock=False | 06.53-03-PLAN.md:82, 06.53-03-PLAN.md:104 | Declared future artifact; intentionally not checked for present existence. |
| `PYTHONPATH` | environment setting | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:82, 06.53-01-PLAN.md:93, 06.53-01-PLAN.md:95, 06.53-01-PLAN.md:113, 06.53-01-PLAN.md:132, 06.53-02-PLAN.md:80, 06.53-02-PLAN.md:92, 06.53-02-PLAN.md:110, 06.53-02-PLAN.md:112, 06.53-02-PLAN.md:171, 06.53-03-PLAN.md:93, 06.53-03-PLAN.md:107, 06.53-03-PLAN.md:109, 06.53-03-PLAN.md:111, 06.53-03-PLAN.md:113 | noxfile.py:30 (source-mode environment strategy); tests/conftest.py:10 (recorder environment gate) |
| `CV_ACCESS_RECORD_REQUESTS` | environment setting | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:93, 06.53-01-PLAN.md:95, 06.53-01-PLAN.md:113, 06.53-01-PLAN.md:132, 06.53-02-PLAN.md:92, 06.53-02-PLAN.md:110, 06.53-02-PLAN.md:112, 06.53-03-PLAN.md:93, 06.53-03-PLAN.md:107, 06.53-03-PLAN.md:109, 06.53-03-PLAN.md:111, 06.53-03-PLAN.md:113 | noxfile.py:30 (source-mode environment strategy); tests/conftest.py:10 (recorder environment gate) |
| `DEFAULT_CT` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:129, 06.53-01-PLAN.md:185 | tests/test1/test_guardian_content_types.py:26 (direct declaration scan; not an intel verdict) |
| `ContentType` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:90 | .nox/tests-3-12-django-6-0/lib/python3.12/site-packages/django/contrib/contenttypes/models.py:134 (installed source; not an intel verdict) |
| `User` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:129 | tests/test1/test_factory.py:8; tests/test1/test_permissions.py:7; tests/test1/test_basic.py:7; tests/test1/od_app/models.py:4 (direct declaration scan; not an intel verdict) |
| `ListView` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:89, 06.53-02-PLAN.md:107, 06.53-02-PLAN.md:145 | src/crud_views/lib/views/list.py:19 (direct declaration scan; not an intel verdict) |
| `CardListView` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-02-PLAN.md:107, 06.53-02-PLAN.md:145 | src/crud_views/lib/views/card.py:18 (direct declaration scan; not an intel verdict) |
| `GET_CONTENT_TYPE` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:74, 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:129, 06.53-01-PLAN.md:185 | .nox/tests-3-12-django-6-0/lib/python3.12/site-packages/guardian/conf/settings.py:41 (installed source; not an intel verdict) |
| `guardian.conf.settings.GET_CONTENT_TYPE` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:74 | .nox/tests-3-12-django-6-0/lib/python3.12/site-packages/guardian/conf/settings.py:41 (installed source; not an intel verdict) |
| `guardian.ctypes.get_default_content_type` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:129, 06.53-01-PLAN.md:185 | .nox/tests-3-12-django-6-0/lib/python3.12/site-packages/guardian/ctypes.py:15 (installed source; not an intel verdict) |
| `get_default_content_type` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:129, 06.53-01-PLAN.md:185 | .nox/tests-3-12-django-6-0/lib/python3.12/site-packages/guardian/ctypes.py:15 (installed source; not an intel verdict) |
| `PROXY_CT` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:74, 06.53-01-PLAN.md:85, 06.53-01-PLAN.md:129, 06.53-01-PLAN.md:185 | tests/test1/test_ancestor_guardian.py:36 (direct declaration scan; not an intel verdict) |
| `proxy_content_type` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:74, 06.53-01-PLAN.md:85, 06.53-01-PLAN.md:122 | tests/test1/test_ancestor_guardian.py:39 (direct declaration scan; not an intel verdict) |
| `proxy_content_types` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:85, 06.53-01-PLAN.md:122 | tests/test1/test_ancestor_guardian.py:320 (direct declaration scan; not an intel verdict) |
| `tests.test1.test_ancestor_guardian.PROXY_CT` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:74, 06.53-01-PLAN.md:129 | tests/test1/test_ancestor_guardian.py:36 (direct declaration scan; not an intel verdict) |
| `test_guardian_create_hook_documents_same_viewset_or_none` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:85, 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:95 | tests/test1/test_cancel_docs.py:196 (direct declaration scan; not an intel verdict) |
| `test_configured_content_type_drives_the_ancestor_permission` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:122 | tests/test1/test_ancestor_guardian.py:328 (direct declaration scan; not an intel verdict) |
| `test_public_reference_contract` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:89, 06.53-03-PLAN.md:90 | tests/test1/test_link_access_docs.py:30 (direct declaration scan; not an intel verdict) |
| `test_public_checker_migration_pointers` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:89, 06.53-03-PLAN.md:90, 06.53-03-PLAN.md:103 | tests/test1/test_link_access_docs.py:306 (direct declaration scan; not an intel verdict) |
| `test_public_checker_added_entry` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:103, 06.53-03-PLAN.md:104, 06.53-03-PLAN.md:105 | tests/test1/test_link_access_docs.py:179 (direct declaration scan; not an intel verdict) |
| `test_link_access_breaking_entry_names_both_hooks_and_links_the_migration_anchor` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:103 | tests/test1/test_link_access_docs.py:149 (direct declaration scan; not an intel verdict) |
| `ContextButton.get_context` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:104 | src/crud_views_workflow/lib/widgets.py:22; src/crud_views/lib/view/buttons.py:96; src/crud_views/lib/view/buttons.py:147; src/crud_views/lib/view/buttons.py:218; src/crud_views/lib/view/buttons.py:278; src/crud_views/lib/view/buttons.py:330; tests/test1/test_manage_presentation.py:166; tests/test1/test_context_button_check.py:115 (direct declaration scan; not an intel verdict) |
| `cv_path` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:110, 06.53-01-PLAN.md:129, 06.53-02-PLAN.md:89, 06.53-02-PLAN.md:107, 06.53-02-PLAN.md:162 | Python metadata/configuration remains outside intel coverage. |
| `permissions` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:90 | Python metadata/configuration remains outside intel coverage. |
| `publisher` | Python field/parameter | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:90, 06.53-01-PLAN.md:129 | Python metadata/configuration remains outside intel coverage. |
| `--is-ancestor` | CLI flag | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:76 | Git ancestry inspected separately; flag semantics outside intel coverage. |
| `8abd1e8b927b867f39a684a57ead31e6a62350d9` | commit/branch | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:76 | Git ancestry inspected separately; flag semantics outside intel coverage. |
| `feature/link-access-check-design` | commit/branch | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:76, 06.53-03-PLAN.md:165, 06.53-03-PLAN.md:203 | Git ancestry inspected separately; flag semantics outside intel coverage. |
| `tests/test1/test_cancel_docs.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:85, 06.53-01-PLAN.md:95, 06.53-03-PLAN.md:103, 06.53-03-PLAN.md:109 | tests/test1/test_cancel_docs.py:1 (filesystem exists) |
| `tests/test1/test_ancestor_guardian.py` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:85, 06.53-01-PLAN.md:122 | tests/test1/test_ancestor_guardian.py:1 (filesystem exists) |
| `tests/source` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:82 | No filesystem observation; authority cannot infer absence. |
| `docs/development/stability.md` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:89 | docs/development/stability.md:1 (filesystem exists) |
| `docs/tests` | file/path | UNCHECKABLE / INFO; hardBlock=False | 06.53-03-PLAN.md:104 | No filesystem observation; authority cannot infer absence. |
| `get_path_view` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:110, 06.53-01-PLAN.md:184 | src/crud_views/lib/viewset/__init__.py:425 (direct declaration scan; not an intel verdict) |
| `test_link_access_migration_bounds_create_overrides_and_parent_only_cancel` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:191 | tests/test1/test_link_access_docs.py:390 (direct declaration scan; not an intel verdict) |
| `test_nested_guardian_create_migration_section_is_rewritten` | Python declaration/method | UNCHECKABLE / INFO; hardBlock=False | 06.53-01-PLAN.md:191 | tests/test1/test_link_access_docs.py:237 (direct declaration scan; not an intel verdict) |

## Exact current plan line quotes

These quotes describe planned work, not executed implementation.

### 06.53-01-PLAN.md:2

> phase: 06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject

### 06.53-01-PLAN.md:8

>   - src/crud_views_guardian/lib/views.py

### 06.53-01-PLAN.md:9

>   - tests/test1/test_guardian.py

### 06.53-01-PLAN.md:20

>     - A stock Guardian create with parent provider none accepts the same saved row as concrete or proxy through the public checker and default hook; protected-parent grants retain configured content-type semantics.

### 06.53-01-PLAN.md:21

>     - A cold self-referential supplied parent reaches permission checks with its own PK and zero Folder SELECTs, including through super().

### 06.53-01-PLAN.md:22

>     - Child-only single-FK input still resolves its compatible parent; unsupported input and project-hook denials remain denied.

### 06.53-01-PLAN.md:23

>     - Actor admission, configured providers/content types, rendering-view identity and request-resolved same-row substitution remain effective.

### 06.53-01-PLAN.md:25

>     - path: src/crud_views_guardian/lib/views.py

### 06.53-01-PLAN.md:26

>       provides: Concrete-compatible supplied-parent precedence in the existing resolver

### 06.53-01-PLAN.md:27

>       contains: _cv_guardian_create_parent

### 06.53-01-PLAN.md:28

>     - path: tests/test1/test_guardian.py

### 06.53-01-PLAN.md:30

>       contains: test_guardian_proxy_create_parent_parity

### 06.53-01-PLAN.md:32

>     - from: src/crud_views_guardian/lib/views.py

### 06.53-01-PLAN.md:33

>       to: src/crud_views/lib/ancestors.py

### 06.53-01-PLAN.md:34

>       via: cv_create_has_access passes the resolver result to the unchanged _immediate_parent_access

### 06.53-01-PLAN.md:35

>     - from: tests/test1/test_guardian.py

### 06.53-01-PLAN.md:36

>       to: src/crud_views/lib/link_access.py

### 06.53-01-PLAN.md:37

>       via: check_link_access calls a registered stock Guardian create with known_ancestors

### 06.53-01-PLAN.md:41

> Correct Guardian parent interpretation for issue #418 AC1–AC3 while preserving D-40/D-41/D-46/D-49 and D-53/D-54.

### 06.53-01-PLAN.md:47

> @/home/alex/.codex/gsd-core/workflows/execute-plan.md

### 06.53-01-PLAN.md:48

> @/home/alex/.codex/gsd-core/templates/summary.md

### 06.53-01-PLAN.md:52

> @CLAUDE.md

### 06.53-01-PLAN.md:53

> @.planning/PROJECT.md

### 06.53-01-PLAN.md:54

> @.planning/ROADMAP.md

### 06.53-01-PLAN.md:55

> @.planning/STATE.md

### 06.53-01-PLAN.md:56

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-CONTEXT.md

### 06.53-01-PLAN.md:57

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-ISSUE-418.md

### 06.53-01-PLAN.md:58

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-RESEARCH.md

### 06.53-01-PLAN.md:59

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-PATTERNS.md

### 06.53-01-PLAN.md:60

> @superpowers/specs/2026-11-23-link-access-check-design.md

### 06.53-01-PLAN.md:64

> Primary noun: supplied parent row, identified by concrete-model compatibility. Decision: no-change. The detected fallback/custom terms do not reopen the approved identity model: compatible supplied parents take priority, and the child fallback applies only to child-only input. The correction belongs in the existing default resolver. No schema-push pattern applies to the isolated Python test table.

### 06.53-01-PLAN.md:71

> - `tests/test1/test_guardian.py`: `cv_proxy_create` fixture, containing registered stock `ProxyBookCreate`; `test_guardian_proxy_create_parent_parity` (task 1).

### 06.53-01-PLAN.md:72

> - Same file: `cv_folder_create` transactional fixture, its isolated `Folder` and `FolderProxy` model classes and registered `FolderCreate`/`DelegatingFolderCreate` classes; `test_guardian_supplied_folder_identity` (task 2). Only Folder has a temporary table; no production model, shared catalogue edit or migration.

### 06.53-01-PLAN.md:73

> - Same file: `test_guardian_proxy_create_child_fallback`, `test_guardian_proxy_create_override_denial`, `test_guardian_proxy_create_parent_grants`, and the fixture-local registered `DenyCreate` (task 3).

### 06.53-01-PLAN.md:74

> - Existing references reused unchanged: Publisher/PublisherProxy/Book, `_user`, `isolated_routes`, `_immediate_parent_access`, `guardian.conf.settings.GET_CONTENT_TYPE`, and `tests.test1.test_ancestor_guardian.PROXY_CT`/`proxy_content_type`. Local build callbacks remain inside their owning fixture rather than becoming shared helpers.

### 06.53-01-PLAN.md:76

> The tracer checks `git merge-base --is-ancestor 8abd1e8b927b867f39a684a57ead31e6a62350d9 HEAD` before editing. A phase worktree may use its own branch; the approved integration target remains `feature/link-access-check-design`. Do not switch branches or integrate as part of this plan.

### 06.53-01-PLAN.md:81

>   <name>Task 1: Allow one saved proxy-declared parent through the real public and default paths</name>

### 06.53-01-PLAN.md:82

>   <precondition>The existing .nox/tests-3-12-django-6-0/bin/python executes with pytest and Django; PYTHONPATH=src:. resolves both packages into this checkout.</precondition>

### 06.53-01-PLAN.md:84

>   <files>src/crud_views_guardian/lib/views.py, tests/test1/test_guardian.py</files>

### 06.53-01-PLAN.md:85

>   <read_first>src/crud_views_guardian/lib/views.py: GuardianCreateViewPermissionRequired, its resolver and cv_create_has_access docstring; src/crud_views/lib/link_access.py: check_link_access; tests/test1/test_guardian.py: direct create helper cases; tests/test1/test_ancestor_authorization.py: isolated_routes and _user; tests/test1/app/models.py: PublisherProxy and Book; tests/test1/test_cancel_docs.py: test_guardian_create_hook_documents_same_viewset_or_none; tests/test1/test_ancestor_guardian.py: proxy_content_types and PROXY_CT.</read_first>

### 06.53-01-PLAN.md:87

>     - With the parent declared as PublisherProxy and parent AncestorPolicy(provider="none"), an active persisted actor and the same saved Publisher row produce LinkAccess.ALLOWED for public calls and True for default-hook calls, for concrete and proxy representations.

### 06.53-01-PLAN.md:90

>   <action>Per CONTEXT's supplied-parent decision and AC1, add cv_proxy_create using isolated_routes, unique names, explicit ParentViewSet attribute="publisher", a GuardianViewSet parent with PublisherProxy and AncestorPolicy(provider="none"), and Book as child. Register stock ProxyBookCreate with a class-local cv_viewset, cv_key="create" and cv_path="create". Assert registry membership by identity before every public target call (C1). Let the fixture accept an optional indirect (provider, content-type resolver) pair for task 3, defaulting to none and the dotted import string "guardian.ctypes.get_default_content_type" (the existing DEFAULT_CT value in tests/test1/test_guardian_content_types.py), never a function object (C7). Set the test-local Guardian GET_CONTENT_TYPE before constructing ViewSets or reading permissions; restore it and clear ContentType cache at teardown. Create the actor and saved row through existing fixtures/_user. Add test_guardian_proxy_create_parent_parity parametrized by concrete/proxy representation and public/default-hook entry point, asserting each entry point's actual return contract. Run it before the correction and retain the real failing evidence. In _cv_guardian_create_parent, normalize the local declared parent model to its _meta.concrete_model so both existing supplied-object and resolved-candidate checks use public validation's predicate (D-54). Preserve the supplied instance and the existing declared-child predicate, M2M exclusion and ObjectDoesNotExist handling. Align three docstrings in this class: the class explanation, resolver, and cv_create_has_access parent_obj argument. Explain parent-first precedence, and child-only fallback for an instance of the create view's declared model. Retain every phrase asserted by test_guardian_create_hook_documents_same_viewset_or_none, including "own child of a single-foreign-key nesting" and "M2M own children remain ambiguous and deny"; qualify them in adjacent prose. No other production body, private renderer path, router, cache or configuration changes. Run the regression and docstring pin; do not fabricate RED if concurrent work already corrected the source.</action>

### 06.53-01-PLAN.md:93

>     <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_guardian.py::test_guardian_proxy_create_parent_parity -q</automated>

### 06.53-01-PLAN.md:95

>     <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_cancel_docs.py::test_guardian_create_hook_documents_same_viewset_or_none -q</automated>

### 06.53-01-PLAN.md:102

>   <name>Task 2: Prove cold self-FK precedence and zero parent-row loading</name>

### 06.53-01-PLAN.md:103

>   <files>tests/test1/test_guardian.py</files>

### 06.53-01-PLAN.md:104

>   <read_first>tests/test1/test_delete_inspection.py: test_native_restrict_closure_and_cycles_use_real_rows; tests/test1/test_public_link_access.py: cold-row CaptureQueriesContext assertions; src/crud_views/lib/ancestors.py: _immediate_parent_access and _same_row; the fixture and test authored in task 1.</read_first>

### 06.53-01-PLAN.md:106

>     - A Folder with a different containing-folder PK is itself the permission input when supplied as Folder or FolderProxy.

### 06.53-01-PLAN.md:107

>     - Each freshly reloaded input has an uncached parent relation before and after each measured public/default/delegating call; no SELECT/JOIN reads Folder's table.

### 06.53-01-PLAN.md:110

>   <action>Implement AC2 with cv_folder_create under isolate_apps("tests.test1.app"), a nullable self-FK Folder.parent, FolderProxy(proxy=True), app_label="app", and one temporary table created/deleted in schema_editor with finally cleanup. Use transaction-enabled database tests for schema editing. Address C2: configure the parent GuardianViewSet(model=FolderProxy) with AncestorPolicy(provider="none") at construction, so the real public parent gate reaches the resolver without temporary-model permission rows. Use isolated_routes and a concrete Folder child ViewSet with explicit ParentViewSet attribute="parent". Address C1: both create classes declare their child cv_viewset locally; stock FolderCreate has cv_key="create" and cv_path="create", DelegatingFolderCreate has cv_key="delegating_create" and cv_path="delegating_create". All fixture cv_path values omit terminal slashes because get_path_view appends them (C6). The latter records arguments then calls real super().cv_create_has_access. Assert distinct keys/paths and exact registry identity before public calls. Build containing and supplied rows with distinct PKs. In test_guardian_supplied_folder_identity, parameterize concrete/proxy representation, stock/delegating target and public/direct invocation. Reload the supplied row outside capture before EVERY call; assert its parent relation is uncached before and after. Wrap the Guardian views module's imported _immediate_parent_access, forwarding to the real helper, and record every argument (including None), object identity/PK and rendering_view. Capture SQL only around the call. Public calls must check the supplied row twice, direct calls once; require every observed parent to be the supplied instance, never None or the containing row, with rendering_view None. Assert each result's enum/boolean contract and zero SELECT/JOIN references to Folder's db_table. Include an explicitly loaded containing-folder control. Do not monkeypatch the provider or its answer during measurement, warm the descriptor, or substitute a state spy for row evidence. Task 1 may already make these cases pass; record that honestly.</action>

### 06.53-01-PLAN.md:111

>   <acceptance_criteria>Provider none is configured before measurement and the real resolver is reached. Every registered representation/target/entry-point case observes the supplied instance at every real immediate-parent call, has zero Folder SELECTs and retains the cold relation cache. Delegating overrides call super(); explicit containing input works. Tables and registries clean up on failure.</acceptance_criteria>

### 06.53-01-PLAN.md:113

>     <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_guardian.py::test_guardian_supplied_folder_identity -n 6 -q</automated>

### 06.53-01-PLAN.md:114

>     <fails_when>Nonzero exit, no collected cases, containing-folder PK observed for supplied input, an unexpected helper call count, a warmed parent cache, or any Folder SELECT/JOIN.</fails_when>

### 06.53-01-PLAN.md:120

>   <name>Task 3: Preserve child fallback, independent denial and provider semantics</name>

### 06.53-01-PLAN.md:121

>   <files>tests/test1/test_guardian.py</files>

### 06.53-01-PLAN.md:122

>   <read_first>tests/test1/test_guardian.py: existing own-child, missing-parent and unrelated-input cases; tests/test1/test_guardian_parent_none.py: M2M/default-hook cases; tests/test1/test_public_link_access.py: test_public_guardian_create_admission; tests/test1/test_guardian_content_types.py; tests/test1/test_ancestor_guardian.py: proxy_content_types and test_configured_content_type_drives_the_ancestor_permission; tests/test1/test_ancestor_helpers.py: request-resolved parent identity coverage.</read_first>

### 06.53-01-PLAN.md:124

>     - A saved Book supplied only as a child resolves its Publisher FK and passes the proxy-declared parent's compatibility test.

### 06.53-01-PLAN.md:125

>     - Under the default content type, wrong-row grants deny and right-row grants allow for concrete/proxy parent inputs and direct Book fallback; a proxy-distinguishing resolver retains its representation-dependent grant lookup.

### 06.53-01-PLAN.md:127

>     - Existing explicit parent/M2M, ambiguous child, missing relation, unrelated object, inactive actor, content-type and same-row substitution controls retain their results.

### 06.53-01-PLAN.md:129

>   <action>Implement AC3 and retain D-40/D-46/D-49. Add test_guardian_proxy_create_child_fallback using cv_proxy_create's default provider-none setup and a saved Book reloaded with a cold publisher relation; invoke the default hook directly, observe its resolved concrete Publisher at the real helper, and compare with explicit parent input. Address C1: add DenyCreate beside ProxyBookCreate with class-local cv_viewset, cv_key="deny_create", cv_path="deny_create" and exact registry identity assertions. In test_guardian_proxy_create_override_denial reuse that active-actor/provider-none setup, wrap and forward the real parent gate, record gate then False override, require LinkAccess.DENIED_PERMISSION, rendering_view None and no state call. Address C3 in test_guardian_proxy_create_parent_grants using the fixture's indirect configuration before ViewSet creation. With provider guardian and GET_CONTENT_TYPE set to the dotted import string "guardian.ctypes.get_default_content_type" (or existing DEFAULT_CT), never a function object (C7), parameterize saved concrete and proxy parent inputs through public/default paths, plus saved Book input through the default hook only. Assert the parent change permission is app.change_publisher; grant it on a different Publisher and require denial, then grant it on the intended Publisher and require ALLOWED/True. Reload User after every grant mutation and before independent calls. With the existing tests.test1.test_ancestor_guardian.PROXY_CT resolver, assert the declared parent permission is app.change_publisherproxy; grant that permission on a PublisherProxy representation of the intended row. The proxy input allows through public/default calls; the concrete input denies through both, and direct Book fallback denies because its FK resolves concrete Publisher. Wrong-row proxy grants deny all these inputs. This pins existing provider semantics, not broader parity: preserve the supplied instance, do not cast/refetch it or change production providers/content-type configuration. Retain existing explicit M2M/ambiguous child, missing/unrelated, actor, content-type and request-resolved rendering-view tests unchanged. Surface evidence if a failure requires work outside the one resolver body.</action>

### 06.53-01-PLAN.md:130

>   <acceptance_criteria>Proxy-declared single-FK fallback and both protected-parent representations allow with the correct default-content-type grant; wrong-row grants deny. The proxy-specific resolver keeps its documented concrete/proxy distinction, and the false override is reached after passing gates and denies before state. Existing M2M/invalid-input/request/provider/rendering-view tests pass without weakened assertions or changed pins.</acceptance_criteria>

### 06.53-01-PLAN.md:132

>     <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_guardian.py tests/test1/test_guardian_parent_none.py tests/test1/test_guardian_child_link_visibility.py tests/test1/test_guardian_content_types.py tests/test1/test_ancestor_helpers.py -n 6 -q</automated>

### 06.53-01-PLAN.md:135

>   <done>AC3 and the Guardian portion of AC6 pass with existing provider, ordering and request behavior intact.</done>

### 06.53-01-PLAN.md:145

> | Caller object → parent resolver → provider | Object representation must preserve the supplied authorization row. |

### 06.53-01-PLAN.md:146

> | Actor/declared gates → project hook | Overrides cannot bypass actor or parent admission, and may still deny. |

### 06.53-01-PLAN.md:150

> | T-06.53-01 | Elevation of privilege | _cv_guardian_create_parent | high | mitigate | Tasks 1–2 prefer compatible supplied rows and observe exact PK plus cold SQL for self-FK overlap. |

### 06.53-01-PLAN.md:151

> | T-06.53-02 | Elevation of privilege | cv_create_has_access and provider | high | mitigate | Task 3 proves wrong-row grant and false-hook denial; preserved actor/provider/content-type/request suites remain mandatory. |

### 06.53-01-PLAN.md:152

> | T-06.53-03 | Denial of service | Parent normalization | medium | mitigate | Task 2 asserts zero Folder domain reads without masking legitimate permission queries. |

### 06.53-01-PLAN.md:165

> | C2 — isolated Folder cannot reach the real resolver under implicit protection | HIGH | Task 2 constructs the parent with provider none; provider answers remain real during measurement, with all observed arguments checked. |

### 06.53-01-PLAN.md:166

> | C3 — protected-parent representation/content-type contract | MEDIUM | Task 3 covers concrete/proxy/default grants and direct Book fallback, then pins the existing proxy-specific resolver limit without casting or provider changes. |

### 06.53-01-PLAN.md:168

> | Grok — override may be skipped before its denial | LOW | Task 3 reuses active actor/provider-none admission and records gate-before-override with no state call. |

### 06.53-01-PLAN.md:176

> | Fable — add a proxy-declared explicit M2M parent matrix | Not added: the unchanged M2M controls and the same parent-first branch are already exercised. A further cross-product fixture is not needed for the six approved AC; no M2M behavior is dropped. |

### 06.53-01-PLAN.md:184

> | C6 — fixture paths include terminal slashes | LOW | Tasks 1–3 use create, delegating_create and deny_create without terminal slashes; distinct keys/paths and identity assertions remain intact. E201 rejects terminal slashes and get_path_view appends them. |

### 06.53-01-PLAN.md:185

> | C7 — default content-type setting may be interpreted as a callable | LOW | Tasks 1 and 3 require the dotted import string "guardian.ctypes.get_default_content_type", matching existing DEFAULT_CT. The configured GET_CONTENT_TYPE consumes a string; default grant parity and existing PROXY_CT distinctions remain unchanged. |

### 06.53-01-PLAN.md:191

> | Gemini — add two migration prose-pin tests to plan 03 read_first | No scope expansion: plan 03 already preserves existing assertions and runs the full test_link_access_docs.py module immediately. This covers test_link_access_migration_bounds_create_overrides_and_parent_only_cancel and test_nested_guardian_create_migration_section_is_rewritten; the review snapshot already classifies this as navigation advice. |

### 06.53-01-PLAN.md:198

> AC1–AC3 are executable and passing; only the existing resolver changes in production. A supplied parent never follows its relation, child-only fallback remains bounded, and request authorization stays authoritative.

### 06.53-01-PLAN.md:202

> Create `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-SUMMARY.md` with new node IDs, actual RED/GREEN evidence, verification results and limitations. Do not claim the final full-suite gate before plan 03 runs it.

### 06.53-02-PLAN.md:2

> phase: 06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject

### 06.53-02-PLAN.md:8

>   - src/crud_views/lib/link_access.py

### 06.53-02-PLAN.md:9

>   - tests/test1/test_public_link_access.py

### 06.53-02-PLAN.md:20

>     - An unregistered subclass inheriting its ViewSet/key raises the prefixed configuration error before delegation, permission or state.

### 06.53-02-PLAN.md:25

>     - path: src/crud_views/lib/link_access.py

### 06.53-02-PLAN.md:26

>       provides: Inline exact target membership validation in check_link_access

### 06.53-02-PLAN.md:27

>       contains: get_all_views

### 06.53-02-PLAN.md:28

>     - path: tests/test1/test_public_link_access.py

### 06.53-02-PLAN.md:30

>       contains: test_public_unregistered_target_before_hooks

### 06.53-02-PLAN.md:32

>     - from: src/crud_views/lib/link_access.py

### 06.53-02-PLAN.md:33

>       to: src/crud_views/lib/viewset/__init__.py

### 06.53-02-PLAN.md:34

>       via: check_link_access inspects get_all_views().values() by class identity

### 06.53-02-PLAN.md:35

>     - from: tests/test1/test_public_link_access.py

### 06.53-02-PLAN.md:36

>       to: src/crud_views/lib/view/meta.py

### 06.53-02-PLAN.md:37

>       via: Unregistered inherited attributes differ from metaclass registration with declared cv_viewset

### 06.53-02-PLAN.md:45

> @/home/alex/.codex/gsd-core/workflows/execute-plan.md

### 06.53-02-PLAN.md:46

> @/home/alex/.codex/gsd-core/templates/summary.md

### 06.53-02-PLAN.md:50

> @CLAUDE.md

### 06.53-02-PLAN.md:51

> @.planning/PROJECT.md

### 06.53-02-PLAN.md:52

> @.planning/ROADMAP.md

### 06.53-02-PLAN.md:53

> @.planning/STATE.md

### 06.53-02-PLAN.md:54

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-CONTEXT.md

### 06.53-02-PLAN.md:55

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-ISSUE-418.md

### 06.53-02-PLAN.md:56

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-RESEARCH.md

### 06.53-02-PLAN.md:57

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-PATTERNS.md

### 06.53-02-PLAN.md:58

> @.planning/phases/06.52-publish-check-link-access-as-the-documented-way-to-decide-a/06.52-CONTEXT.md

### 06.53-02-PLAN.md:59

> @superpowers/specs/2026-11-23-link-access-check-design.md

### 06.53-02-PLAN.md:63

> Primary noun: exact registered destination class. Decision: no-change. Custom keys do not introduce another identity system; identity among this ViewSet's existing registry values is authoritative independently of cv_key. The approved issue settles this boundary, so no new decision checkpoint is needed.

### 06.53-02-PLAN.md:68

> Only the two existing files in files_modified change. New symbols in `tests/test1/test_public_link_access.py`:

### 06.53-02-PLAN.md:70

> - `registered_public_targets` fixture, with local `RegisteredList`, `UnregisteredList`, `ExplicitList`, `CustomList`, and `RegisteredCard` classes isolated by existing `isolated_routes` (tasks 1–2).

### 06.53-02-PLAN.md:71

> - `test_public_unregistered_target_before_hooks` and `test_public_registered_base_target` (task 1).

### 06.53-02-PLAN.md:72

> - `test_public_registered_subclass_and_custom_key` and `test_public_registered_card_alias` (task 2).

### 06.53-02-PLAN.md:74

> Existing references reused unchanged: `_watch_authorization`, `public_actor`, `ViewSet.get_all_views`, `register_view_class`, `get_view_class`, and `CrudViewMetaClass`. No new registry helper or production file.

### 06.53-02-PLAN.md:80

>   <precondition>The existing .nox/tests-3-12-django-6-0/bin/python executes with pytest and PYTHONPATH=src:. imports checkout source.</precondition>

### 06.53-02-PLAN.md:82

>   <files>src/crud_views/lib/link_access.py, tests/test1/test_public_link_access.py</files>

### 06.53-02-PLAN.md:83

>   <read_first>src/crud_views/lib/link_access.py: check_link_access and private engine; src/crud_views/lib/viewset/__init__.py: get_all_views/register_view_class; src/crud_views/lib/view/meta.py: CrudViewMetaClass.__new__; tests/test1/test_public_link_access.py: _watch_authorization and public_actor; tests/test1/test_ancestor_authorization.py: isolated_routes.</read_first>

### 06.53-02-PLAN.md:86

>     - A subclass inheriting cv_viewset/cv_key without declaring or explicitly registering itself raises ImproperlyConfigured before every watched delegation/permission/state method for ordinary, anonymous and superuser actors.

### 06.53-02-PLAN.md:87

>     - Existing non-class and missing-ViewSet errors retain priority; an unregistered class is rejected before container/object validation and delegation.

### 06.53-02-PLAN.md:89

>   <action>Per CONTEXT's exact-registered-target decision and AC4, build registered_public_targets with isolated_routes, a top-level Publisher ViewSet and RegisteredList using plain ListView with class-local cv_viewset, cv_key="list" and cv_path="". Its stock permission/state permit a real ALLOWED control with an active persisted actor. Derive UnregisteredList without a class-local cv_viewset and give it the differing state hook from the issue. Address C1: before patching or calling, assert its inherited ViewSet/key, RegisteredList's exact registry identity, and UnregisteredList's absence by identity. Add test_public_registered_base_target using the real engine and test_public_unregistered_target_before_hooks using _watch_authorization and public_actor. Match the complete proposed registration-error sentence, not just its common prefix, and include malformed known_ancestors to pin placement after class/ViewSet presence. Run the failing rejection test; its RED evidence is the missing configuration error, because the watcher deliberately replaces delegation/hooks. Do not require the watched call to reproduce DENIED_STATE. Add one inline predicate that returns true only when any registered value is the identical target (use the is operator for each value in viewset.get_all_views().values()); do not use dict-values containment/equality, cv_key or _registered_key. Place it directly after current class/missing-ViewSet checks and raise ImproperlyConfigured with "check_link_access requires a target registered with its own ViewSet." Clarify the public docstring while distinguishing object-parent membership, which remains unchecked. Preserve private functions/constants, public signature/enum and subsequent validation/delegation; record actual RED/GREEN evidence.</action>

### 06.53-02-PLAN.md:90

>   <acceptance_criteria>Unregistered inherited targets fail with the exact registration error and all watched calls uncalled for every actor; identity preconditions rule out the missing-ViewSet error. The registered plain-list base uses the actual engine. Class/missing-ViewSet validation remains first. Only check_link_access and its docstring change in production.</acceptance_criteria>

### 06.53-02-PLAN.md:92

>     <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_public_link_access.py::test_public_unregistered_target_before_hooks tests/test1/test_public_link_access.py::test_public_registered_base_target -q</automated>

### 06.53-02-PLAN.md:100

>   <files>tests/test1/test_public_link_access.py</files>

### 06.53-02-PLAN.md:101

>   <read_first>tests/test1/test_public_link_access.py: task-1 fixture, existing signature/validation/compatible-object cases; src/crud_views/lib/viewset/__init__.py: register_view_class and get_view_class; src/crud_views/lib/view/meta.py: declared-attribute registration.</read_first>

### 06.53-02-PLAN.md:103

>     - ExplicitList declares its ViewSet and a fresh key, registers normally and is accepted.

### 06.53-02-PLAN.md:104

>     - CustomList inherits the base cv_key but is explicitly registered under a distinct custom key and is accepted without changing that cv_key.

### 06.53-02-PLAN.md:105

>     - A separate card-only ViewSet resolves get_view_class("list") to RegisteredCard, whose identity is accepted by the public checker.

### 06.53-02-PLAN.md:107

>   <action>Address C1 by expanding registered_public_targets precisely. ExplicitList subclasses RegisteredList, declares cv_viewset locally and uses cv_key="explicit_list", cv_path="explicit". CustomList subclasses RegisteredList, inherits cv_viewset/cv_key without either attribute in its class body, declares only cv_path="custom", and registers solely through register_view_class("custom_list", CustomList). Assert it is absent before that explicit call and present by identity afterwards, still with cv_key="list" and a different registration key; do not auto-register it or overwrite RegisteredList. RegisteredCard uses plain CardListView with class-local cv_viewset on a separate card-only ViewSet. Keep all setup in isolated_routes. Add test_public_registered_subclass_and_custom_key and test_public_registered_card_alias. Assert identity membership for each accepted class, distinct routed paths with cv_path values omitting terminal slashes (C6), and that get_view_class("list") is the registered card class. Use an active persisted actor and the real public/private engine; wrap and forward permission/state hooks if observing them, so acceptance is not a mocked answer. Preserve P52-01–P52-08 and D-53/D-54 by running the full public module and unchanged private/consumer modules below. No registry/metaclass/router edit or public-wrapper migration of package consumers. Report already-passing expansion coverage honestly.</action>

### 06.53-02-PLAN.md:108

>   <acceptance_criteria>Registered base/subclass/custom-key/card targets pass real evaluation; unique paths, identity preconditions, manual-only custom registration and unchanged inherited cv_key are asserted. All public signature, enum, unsaved-compatible inputs and private/consumer cases pass unchanged.</acceptance_criteria>

### 06.53-02-PLAN.md:110

>     <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_public_link_access.py -n 6 -q</automated>

### 06.53-02-PLAN.md:112

>     <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_link_access.py tests/test1/test_link_consumers.py -n 6 -q</automated>

### 06.53-02-PLAN.md:125

> | Caller target → registered destination | Inherited Python attributes cannot represent a destination the registry does not serve. |

### 06.53-02-PLAN.md:130

> | T-06.53-04 | Tampering | check_link_access target | high | mitigate | Task 1 requires exact registry value identity and tests inherited unregistered classes before all hooks. |

### 06.53-02-PLAN.md:143

> | C1 — duplicate keys/paths and unintended CustomList auto-registration | MEDIUM | Task 2 names unique keys/paths; CustomList inherits both attributes and is registered only by the custom-key call, with before/after identity assertions. |

### 06.53-02-PLAN.md:144

> | Fable — rejection could match the wrong ViewSet error | LOW | Task 1 pins the full registration error and inherited-ViewSet/membership preconditions. |

### 06.53-02-PLAN.md:145

> | Grok — positive controls could deny on permission or actor | LOW | Tasks 1–2 use plain ListView/CardListView, an active persisted actor and real forwarded evaluation. |

### 06.53-02-PLAN.md:153

> | Fable — add a class registered elsewhere but absent from its own ViewSet | Not added: current AC4 rejection and identity preconditions exercise the own-ViewSet boundary with the prescribed implementation. An artificial inconsistent-registry fixture adds no required capability; the production guard must still inspect the target's own ViewSet only. |

### 06.53-02-PLAN.md:162

> | C6 — explicit/custom fixture paths include terminal slashes | LOW | Task 2 uses cv_path="explicit" and cv_path="custom", preserving distinct routed paths, custom-key independence and registry identity requirements. |

### 06.53-02-PLAN.md:171

> All commands run from checkout root with PYTHONPATH=src:. and recorder disabled. Broad public and private/consumer commands are inherited verbatim from prior successful plans. Source/test paths were confirmed with git ls-files at a98d1e3f. Plan 01 owns separate files and may execute concurrently; no SUMMARY from it is needed. Plan 03 performs combined final validation after both finish.

### 06.53-02-PLAN.md:179

> Create `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-SUMMARY.md` with named regression coverage, actual RED/GREEN evidence and preserved public/private contracts.

### 06.53-03-PLAN.md:2

> phase: 06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject

### 06.53-03-PLAN.md:8

>   - docs/reference/guardian.md

### 06.53-03-PLAN.md:9

>   - docs/reference/link_access.md

### 06.53-03-PLAN.md:10

>   - docs/migrating-1.0.md

### 06.53-03-PLAN.md:11

>   - CHANGELOG.md

### 06.53-03-PLAN.md:12

>   - tests/test1/test_link_access_docs.py

### 06.53-03-PLAN.md:13

>   - .planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-VALIDATION.md

### 06.53-03-PLAN.md:24

>     - Readers can distinguish supplied-parent precedence from child-only FK fallback and explicitly pass folder.parent for the containing row.

### 06.53-03-PLAN.md:26

>     - References, pre-1.0 migration guidance and both unreleased correction notes agree without implying request authorization or zero permission-query cost.

### 06.53-03-PLAN.md:29

>     - path: docs/reference/guardian.md

### 06.53-03-PLAN.md:30

>       provides: Correct parent-first create input contract

### 06.53-03-PLAN.md:31

>       contains: folder.parent

### 06.53-03-PLAN.md:32

>     - path: docs/reference/link_access.md

### 06.53-03-PLAN.md:34

>       contains: check_link_access

### 06.53-03-PLAN.md:35

>     - path: docs/migrating-1.0.md

### 06.53-03-PLAN.md:37

>       contains: folder.parent

### 06.53-03-PLAN.md:38

>     - path: CHANGELOG.md

### 06.53-03-PLAN.md:41

>     - path: tests/test1/test_link_access_docs.py

### 06.53-03-PLAN.md:43

>       contains: test_issue418_reference_contract

### 06.53-03-PLAN.md:45

>     - from: docs/reference/guardian.md

### 06.53-03-PLAN.md:46

>       to: docs/migrating-1.0.md

### 06.53-03-PLAN.md:48

>     - from: docs/reference/link_access.md

### 06.53-03-PLAN.md:49

>       to: src/crud_views/lib/link_access.py

### 06.53-03-PLAN.md:51

>     - from: tests/test1/test_link_access_docs.py

### 06.53-03-PLAN.md:52

>       to: docs/reference/guardian.md

### 06.53-03-PLAN.md:61

> @/home/alex/.codex/gsd-core/workflows/execute-plan.md

### 06.53-03-PLAN.md:62

> @/home/alex/.codex/gsd-core/templates/summary.md

### 06.53-03-PLAN.md:66

> @CLAUDE.md

### 06.53-03-PLAN.md:67

> @.planning/PROJECT.md

### 06.53-03-PLAN.md:68

> @.planning/ROADMAP.md

### 06.53-03-PLAN.md:69

> @.planning/STATE.md

### 06.53-03-PLAN.md:70

> @.planning/REQUIREMENTS.md

### 06.53-03-PLAN.md:71

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-CONTEXT.md

### 06.53-03-PLAN.md:72

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-ISSUE-418.md

### 06.53-03-PLAN.md:73

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-RESEARCH.md

### 06.53-03-PLAN.md:74

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-PATTERNS.md

### 06.53-03-PLAN.md:75

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-VALIDATION.md

### 06.53-03-PLAN.md:76

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-01-SUMMARY.md

### 06.53-03-PLAN.md:77

> @.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-02-SUMMARY.md

### 06.53-03-PLAN.md:82

> The six files in files_modified already exist: five product/docs-test files and the phase validation record. New symbols are `test_issue418_reference_contract` (task 1) and `test_issue418_migration_and_release` (task 2), both in `tests/test1/test_link_access_docs.py`. Reuse `_flat`, `_section`, existing path constants and executable examples; introduce no new parser, fixture framework, production symbol or source path. Existing tests/source are inputs; `.nox` and `.venv` are verification tools only. The plan SUMMARY and VALIDATION.md record actual command results, not generated baselines or certification of unrun environments.

### 06.53-03-PLAN.md:88

>   <files>docs/reference/guardian.md, docs/reference/link_access.md, tests/test1/test_link_access_docs.py</files>

### 06.53-03-PLAN.md:89

>   <read_first>docs/reference/guardian.md: Create button visibility, Known ancestry, What the create access helpers accept; docs/reference/link_access.md: Caller inputs and validation, Evaluation and errors, Limits and custom callers; docs/development/stability.md: Link access inventory; tests/test1/test_link_access_docs.py: test_public_reference_contract, test_public_checker_migration_pointers and section/example tests; completed plan 01/02 summaries and their two corrected entry points.</read_first>

### 06.53-03-PLAN.md:90

>   <action>Implement AC5 from CONTEXT's documentation decision. In the Guardian input table and adjacent prose, describe concrete-model-compatible supplied parents first, including proxy-declared parents, preserving the supplied instance. Restrict FK convenience to an instance of the create view's declared model fitting solely as a child; apply concrete compatibility to its resolved parent. Use Folder with a different containing row: supplying folder checks folder, while callers intending the containing row pass folder.parent. Address C3: compatibility does not normalize permission content types. With default Guardian content types, concrete/proxy representations share the parent grant namespace; a resolver distinguishing proxy and concrete still looks up grants using the supplied representation. Describe the plan-01 pin: under a proxy-declared parent with a proxy-specific grant, the proxy input allows, concrete input and Book's concrete FK result deny. Advise callers to supply the declared parent representation for that configuration; do not promise casting or broaden providers. Retain explicit M2M parent acceptance, ambiguous M2M child/missing/unrelated denial, actor/declared gates before hooks, false overrides, bounded direct hooks, same-row request substitution and rendering-view differences (D-40/D-41/D-46/D-49/D-53). Distinguish zero ancestor-row lookups from permission-query cost. In the public caller section require exact identity among its own ViewSet registry values; inheritance alone fails, explicit/custom-key registration qualifies independently of cv_key, and the list-to-card alias remains valid. Add registration to the class/ViewSet/container requirements sentence while retaining all six mismatch items. State the prefixed configuration error precedes hooks after class/missing-ViewSet checks. Address C5 by retaining test_public_reference_contract's flattened phrases "target must be a view class", "target without a ViewSet" and "view instances and other non-class inputs"; add adjacent clarification. Keep the paragraph beginning "Each button follows its actual target." intact for test_public_checker_migration_pointers, plus P52-01–P52-08, the enum/signature and three executable fences. Add test_issue418_reference_contract using existing section helpers to pin the new parent/registry semantics and content-type limit. The stability inventory already links validation cases to this reference and needs no edit. Preserve existing assertions; any genuine #418 contradiction must be recorded before changing a pin.</action>

### 06.53-03-PLAN.md:91

>   <acceptance_criteria>References match the corrected resolver and exact registry boundary; supplied-row compatibility is distinct from configured grant lookup and child-parent membership. Folder advice, declared-child limit and the concrete/proxy content-type pin are explicit. Existing phrase, paragraph and executable-example checks pass unchanged.</acceptance_criteria>

### 06.53-03-PLAN.md:93

>     <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_link_access_docs.py -n 6 -q</automated>

### 06.53-03-PLAN.md:101

>   <precondition>The existing .venv/bin/mkdocs executes; the available pytest runtime imports checkout source with the declared source-mode prefix.</precondition>

### 06.53-03-PLAN.md:102

>   <files>docs/migrating-1.0.md, CHANGELOG.md, tests/test1/test_link_access_docs.py, .planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-VALIDATION.md</files>

### 06.53-03-PLAN.md:103

>   <read_first>docs/migrating-1.0.md: Link access hooks/Nested Guardian create controls (own-child descriptions near lines 117 and 156), Nested Guardian create access (input bullets and provider-none paragraph near lines 2083 and 2113); CHANGELOG.md: Unreleased Link access hooks, Nested Guardian create access helpers, Fixed and Public link access Added entry; tests/test1/test_link_access_docs.py: test_public_checker_added_entry, test_link_access_breaking_entry_names_both_hooks_and_links_the_migration_anchor and test_public_checker_migration_pointers; tests/test1/test_cancel_docs.py: hook-docstring pins; phase VALIDATION.md and plan 01/02 summaries.</read_first>

### 06.53-03-PLAN.md:104

>   <action>Finish AC5 and address C4/C5. Qualify every own-child description in both migrating-1.0 sections named in read_first with concrete-compatible parent priority and child-only FK fallback, including the later provider-none paragraph. Put the Folder overlap and explicit folder.parent advice beside the pre-1.0 hook guidance and cross-link the later section. Explain exact registered targets and custom-key independence while retaining bounded direct-hook limits. Keep the paragraph-sliced migration anchors "6. Review a custom" and "Custom `ContextButton.get_context` output" intact with their required complete/custom-permission/bounded terms and reference links; add new prose outside those paragraphs. Put both #418 correction notes in the existing Unreleased Fixed section. Qualify own-child wording in both existing Breaking bullets, Link access hooks and Nested Guardian create access helpers, without expanding those historical entries into the public-checker release note. Preserve test_public_checker_added_entry unchanged: the Breaking subsection contains no public function identifier, and the stage-3c issue citation occurs exactly once across Unreleased. Keep the existing Public link access Added entry intact and retain all 16 pinned Link access hooks substrings plus its migration anchor. Add test_issue418_migration_and_release asserting both Fixed corrections, overlap guidance in both migration sections and parent-first qualifications in both older helper passages; use the existing section helpers. Perform an executor text review against the approved issue; this requires no approval checkpoint. Run the gates below in order: documentation contracts, affected behavior including cancel-docstring pins, preservation, full six-worker suite, strict MkDocs. Execute R through the shell so its existing globs expand; an unmatched glob or absent expected module is a failure. Record command, exit, counts, elapsed time and revision in SUMMARY; update only actual evidence/statuses in VALIDATION.md. Preserve all request expectations, goldens, matrix cells, historical receipts and query pins. Repair owned docs/tests on failure; send source/test defects with command, node and cause to plan 01 or 02's owner, who retains ownership. Do not regenerate baselines or work on the excluded receipt issue. Re-run affected gates after repairs and ensure the final full run covers final product source. Report unrun matrix/distribution/recorder/downstream lanes honestly; no installation or shipping action belongs here.</action>

### 06.53-03-PLAN.md:105

>   <acceptance_criteria>Both #418 notes are under Fixed; existing test_public_checker_added_entry still proves check_link_access absent from Breaking and exactly one #414 in Unreleased. All 16 retained Link access hooks phrases, reference phrases and paragraph-sliced pointers remain asserted. Both migration sections and both older own-child helper passages agree. All AC1–AC6 nodes collect; affected/preservation/full six-worker/strict-doc gates pass without weaker baselines, and VALIDATION.md records only actual results.</acceptance_criteria>

### 06.53-03-PLAN.md:107

>     <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_link_access_docs.py -n 6 -q</automated>

### 06.53-03-PLAN.md:109

>     <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_public_link_access.py tests/test1/test_guardian.py tests/test1/test_guardian_parent_none.py tests/test1/test_guardian_child_link_visibility.py tests/test1/test_guardian_content_types.py tests/test1/test_link_access.py tests/test1/test_link_consumers.py tests/test1/test_link_access_docs.py tests/test1/test_cancel_docs.py -n 6 -q</automated>

### 06.53-03-PLAN.md:111

>     <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_authorization_matrix.py tests/test1/test_guardian_inactive.py tests/test1/test_ancestor_*.py tests/test1/test_access_trace*.py tests/test1/test_link_access_matrix.py tests/test1/test_link_consumer_costs.py tests/test1/test_guardian_checker_costs.py tests/test1/test_navbar_costs.py -n 6 -q</automated>

### 06.53-03-PLAN.md:113

>     <automated>PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests -n 6 -q</automated>

### 06.53-03-PLAN.md:115

>     <automated>.venv/bin/mkdocs build --strict</automated>

### 06.53-03-PLAN.md:133

> | T-06.53-06 | Information disclosure | Reference/migration guidance | medium | mitigate | Tasks 1–2 explain exact parent row, caller action, registration and independent request authorization. |

### 06.53-03-PLAN.md:156

> | GOAL | ROADMAP 06.53 | Supplied compatible parent parity and registered public destinations | 01/1–3, 02/1–2 | COVERED |

### 06.53-03-PLAN.md:159

> | CONTEXT | Supplied-parent precedence | Concrete-compatible instance first, both parent checks, original row, direct/super/package agreement | 01/1–2 | COVERED |

### 06.53-03-PLAN.md:161

> | CONTEXT | Self-FK overlap/query cost | Supplied Folder PK, cold relation, zero Folder SELECTs, explicit containing row | 01/2, 03/1–2 | COVERED |

### 06.53-03-PLAN.md:162

> | CONTEXT | Ordering/provider/view preservation | Actor/ancestor/permission/state order, false override, configured content type, same-row rendering-view substitution, bounded direct hook | 01/3, 02/2, 03/2 | COVERED |

### 06.53-03-PLAN.md:163

> | CONTEXT | Exact registered targets | Identity among own registry values after class/ViewSet checks, prefixed error before hooks; custom key/subclass/card alias | 02/1–2 | COVERED |

### 06.53-03-PLAN.md:165

> | CONTEXT | Delivery order | After 06.52, before feature branch merges to main/Phase 7; PR target feature/link-access-check-design | 03 success criteria/handoff | COVERED |

### 06.53-03-PLAN.md:167

> | RESEARCH | Fixture pitfalls | Real stock hook/provider none, persisted actors/rows, cold SQL and actual permission input, grants on correct row | 01/1–3 | COVERED |

### 06.53-03-PLAN.md:182

> | C3 — documentation over-promises representation parity | MEDIUM | Task 1 distinguishes parent compatibility from supplied-instance grant content types and pins the proxy-specific resolver limit from plan 01. |

### 06.53-03-PLAN.md:183

> | C4 — later migration and Unreleased helper passages remain unqualified | MEDIUM | Task 2 names both migration sections, the later provider-none paragraph and both old Breaking helper bullets for bounded parent-first qualifications. |

### 06.53-03-PLAN.md:203

> All six local issue criteria pass. The two reference pages, migration advice and both release notes agree. Only the two approved entry points change in production, private consumers/router/request gates and protected baselines remain intact, and final evidence uses multiple pytest workers. Handoff retains the approved delivery order: target feature/link-access-check-design, land both corrections before that feature branch merges to main and before Phase 7. Shipping/integration remains a later workflow.

### 06.53-03-PLAN.md:207

> Create `.planning/phases/06.53-fix-guardian-create-parent-resolution-for-proxies-and-reject/06.53-03-SUMMARY.md` mapping AC1–AC6 to actual evidence and reporting command results, source revision, preserved contracts and unrun lanes. Refresh the phase VALIDATION.md statuses from actual results only.
