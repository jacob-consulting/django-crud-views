---
phase: quick-261215-iuw
plan: "01"
type: execute
wave: 1
depends_on: []
files_modified:
  - src/crud_views/lib/viewset/__init__.py
  - src/crud_views_guardian/lib/viewset.py
  - tests/test1/test_default_managers.py
  - CHANGELOG.md
  - tests/test1/changelog.py
  - tests/test1/test_changelog.py
  - tests/test1/test_access_trace_docs.py
  - tests/test1/test_ancestor_docs.py
  - tests/test1/test_bulk_docs.py
  - tests/test1/test_check_ids.py
  - tests/test1/test_delete_migration_docs.py
  - tests/test1/test_experimental_navigation_docs.py
  - tests/test1/test_label_mode_docs.py
  - tests/test1/test_link_access_docs.py
  - tests/test1/test_manage_command_docs.py
  - tests/test1/test_manage_docs.py
  - tests/test1/test_pagination_docs.py
  - tests/test1/test_presentation_migration_docs.py
  - tests/test1/test_theme_adoption_docs.py
autonomous: true
requirements:
  - ISSUE-481
estimate:
  tokens: 26000
  raw_tokens: 26000
  tasks: 2
  confidence: low
must_haves:
  truths:
    - Core ViewSets query models without an objects manager through the configured default manager, with and without a parent.
    - A filtered default manager excludes hidden rows even when an unfiltered objects manager exists; parent restrictions and explicit ordering still apply.
    - Guardian's omitted-queryset path honors the default manager, while caller-supplied querysets retain their hidden rows, restrictions, ordering and empty scope under the existing permission policy.
    - Issue 481 has an Unreleased Fixed entry and all published release text beginning with 1.0.0rc1 remains byte-for-byte unchanged.
    - Historical release-documentation assertions still examine the intended rc1 section and preserve their existing conditions and parameter cases.
  artifacts:
    - path: src/crud_views/lib/viewset/__init__.py
      provides: Default-manager selection in both ViewSet.get_queryset branches
    - path: src/crud_views_guardian/lib/viewset.py
      provides: Default-manager fallback only when get_objects_for_user receives qs=None
    - path: tests/test1/test_default_managers.py
      provides: Real database regressions for renamed and filtered managers, parent scope, ordering and explicit Guardian scope
    - path: tests/test1/changelog.py
      provides: Explicit release-version selection while retaining default first-section behavior
    - path: tests/test1/test_changelog.py
      provides: Existing selector contracts plus named-release and Unreleased coverage
    - path: tests/test1/test_label_mode_docs.py
      provides: Explicit rc1 form-button selection and preserved card release-rollover checks
    - path: CHANGELOG.md
      provides: Unreleased Fixed entry for issue 481 above the untouched published releases
  key_links:
    - from: tests/test1/test_default_managers.py
      to: src/crud_views/lib/viewset/__init__.py
      via: Public get_queryset calls evaluate real ORM results for both parent branches
    - from: tests/test1/test_default_managers.py
      to: src/crud_views_guardian/lib/viewset.py
      via: Public get_objects_for_user calls compare omitted, explicit unfiltered, restricted and empty querysets
    - from: tests/test1/test_changelog.py
      to: tests/test1/changelog.py
      via: current_release_section tests cover unchanged default selection and keyword-only version selection
    - from: tests/test1/test_label_mode_docs.py
      to: tests/test1/changelog.py
      via: Form-button assertions select version 1.0.0rc1 from the supplied changelog text
    - from: tests/test1/changelog.py
      to: CHANGELOG.md
      via: UTF-8 repository reads return the exact requested release body independently of its position
---

<objective>
Fix issue #481 by using Django's configured default model manager at exactly the three approved runtime access sites. Prove the fix with real querysets and preserve default scope, parent filtering, ordering and Guardian's supplied-queryset contract. Publish the fix in a new Unreleased section while keeping historical documentation assertions attached to rc1.

Purpose: reusable ViewSets must work with renamed and filtered default managers without bypassing the model's intended row scope.
Output: two atomic implementation commits: runtime changes with regressions, then changelog with bounded test-selector/caller maintenance.
</objective>

<context>
@CLAUDE.md
@.planning/STATE.md
@.planning/quick/261215-iuw-fix-issue-481-default-model-managers/261215-iuw-RESEARCH.md
@src/crud_views/lib/viewset/__init__.py
@src/crud_views_guardian/lib/viewset.py
@tests/test1/changelog.py
@tests/test1/test_changelog.py

Approved scope is the orchestrator's issue #481 handoff; the user answered “All clear.” This quick task has no phase requirement allocation or CONTEXT.md. ISSUE-481 is an issue-local identifier, not a new roadmap requirement. Discovery is complete through the supplied research and existing repository patterns. No external dependencies, production model/schema changes, migrations or new API abstraction are needed.

Runtime: existing .venv, Python 3.12.3 / Django 6.1.2. Run commands from the repository root. Broad selections use four workers. A tiny helper-only test selection may run serially because worker startup dominates it. Preserve unrelated edits and untracked files; stage only task-owned paths.

Baseline commit for published-text comparison: 694b2a25c6b17bdb34fa52d30873669ee5db569d. Calibration returned factor 1, sample_count 0 and confidence low. Assumption-delta returned phase_unresolved and was skipped as instructed.
</context>

<tasks>

<task type="tracer" tdd="true">
  <name>Task 1: Prove and fix default-manager selection through core and Guardian query paths</name>
  <files>src/crud_views/lib/viewset/__init__.py, src/crud_views_guardian/lib/viewset.py, tests/test1/test_default_managers.py</files>
  <read_first>Read the two affected methods; tests/test1/app/models.py for Book/Publisher fields; tests/test1/test_viewset.py for finally-based registry cleanup; tests/test1/test_ancestor_resolution.py for isolate_apps usage; tests/test1/test_guardian_policy.py for existing supplied-scope and actor-policy coverage. Follow the fixture probe in the research.</read_first>
  <behavior>
    - Parameterize a model with no objects attribute and a model with an unfiltered objects manager declared before a filtered manager selected by Meta.default_manager_name. Assert these fixture properties explicitly.
    - The no-parent core query returns only default-visible rows in the configured descending title order; it succeeds when objects is absent.
    - The parent core query returns only the selected publisher's default-visible children, in descending title order; a visible child of another publisher and hidden children are excluded.
    - Guardian with qs omitted, and explicitly qs=None, returns only default-visible rows for an active superuser under both manager configurations.
    - For the same active superuser, an explicitly supplied unfiltered queryset retains default-hidden rows and its ordering; a restricted queryset remains restricted; an explicit .none() remains empty.
    - Existing Guardian object/group/global/inactive actor-policy tests continue to pass unchanged.
  </behavior>
  <action>
Create one focused regression module using function-local unmanaged Django models inside isolate_apps("tests.test1.app"). Map the model's db_table to Book._meta.db_table, mirror Book's title and publisher columns, use related_name="+" on the test-only foreign key, and seed actual rows through the existing Book model. Declare a filtered manager excluding hidden-title rows and an unfiltered manager for explicit scopes. In the objects-present case, declare objects first and select the filtered default by Meta.default_manager_name so the test discriminates against declaration-order selection. Use two publishers, at least two visible children under one publisher, a hidden child and a visible child under the other. Keep these model declarations out of the shared test app and avoid schema-editor operations. For Guardian, create the temporary model's ContentType and view Permission through the normal ORM so permission discovery exercises its real model namespace; use a real active superuser. Construct uniquely named ViewSets, a real ParentViewSet for the nested case, and a view argument carrying the proper kwargs. Clean up every registered ViewSet in finally blocks, including failures during fixture setup; retain application isolation.

Write and run the manager cases before editing runtime code. Record which omitted/default-scope cases fail and why: missing-manager AttributeError or hidden-row leakage. The explicit-queryset controls are preservation checks and may already pass; do not claim every test starts red. Then change only the manager attribute at the two self.model.objects accesses in ViewSet.get_queryset and the qs=None fallback in GuardianViewSet.get_objects_for_user to self.model._default_manager. Retain the exact None condition, ancestor walk/Q construction, ordering and Guardian policy arguments. Do not add a resolver, base-manager fallback, extra queries or changes to permission handling. Re-run the same regression command to record passing-after evidence, then the existing related tests. Commit these three files together as the runtime/regression fix after their checks pass.
  </action>
  <verify>
    <automated>.venv/bin/pytest tests/test1/test_default_managers.py tests/test1/test_viewset.py tests/test1/test_guardian_policy.py tests/test1/test_nested_viewset.py -n 4 -q</automated>
    <automated>.venv/bin/ruff check src/crud_views/lib/viewset/__init__.py src/crud_views_guardian/lib/viewset.py tests/test1/test_default_managers.py</automated>
    <automated>.venv/bin/ruff format --check src/crud_views/lib/viewset/__init__.py src/crud_views_guardian/lib/viewset.py tests/test1/test_default_managers.py</automated>
  </verify>
  <done>Exactly three production manager lookups change. The new database-backed regressions prove both manager configurations through core parent/no-parent and Guardian default/supplied paths. The summary records failing-before and passing-after evidence for the defect cases and passing preservation controls. Existing parent and Guardian policy tests pass.</done>
</task>

<task type="auto" tdd="true">
  <name>Task 2: Add the Unreleased fix and preserve explicit rc1 documentation contracts</name>
  <files>CHANGELOG.md, tests/test1/changelog.py, tests/test1/test_changelog.py, tests/test1/test_access_trace_docs.py, tests/test1/test_ancestor_docs.py, tests/test1/test_bulk_docs.py, tests/test1/test_check_ids.py, tests/test1/test_delete_migration_docs.py, tests/test1/test_experimental_navigation_docs.py, tests/test1/test_label_mode_docs.py, tests/test1/test_link_access_docs.py, tests/test1/test_manage_command_docs.py, tests/test1/test_manage_docs.py, tests/test1/test_pagination_docs.py, tests/test1/test_presentation_migration_docs.py, tests/test1/test_theme_adoption_docs.py</files>
  <read_first>Read the shared changelog helper and its full tests, the top release heading in CHANGELOG.md, every current_release_section call in the listed documentation modules, and test_card_migration_contract plus test_form_buttons_breaking_entry_pairs_with_migration in tests/test1/test_label_mode_docs.py.</read_first>
  <behavior>
    - Calling current_release_section without a version still returns the exact first literal level-two body, including an empty or populated Unreleased section.
    - Requesting version="1.0.0rc1" returns only that release's unchanged body when Unreleased and later releases precede it, with or without the existing em-dash date suffix.
    - Exact version selection rejects misleading prefixes such as 1.0.0rc10, preserves Unicode/whitespace/line endings, and raises ValueError when the requested release is absent.
    - Existing repository-reading, UTF-8, supplied-text/no-reread, literal-heading and parameterized cases remain covered; the Maintenance assertion explicitly selects rc1.
    - Published-release documentation checks retain all assertions and parameters when a new Unreleased Fixed entry appears first.
  </behavior>
  <action>
Extend the existing test-only current_release_section helper with a keyword-only version: str | None = None argument. Preserve positional text input, the no-version first-section contract, UTF-8 repository reads, exact returned body and useful missing-heading errors. When version is given, match the complete literal version with only the optional existing em-dash date suffix; do not infer a release from the expected entry prose. Keep the implementation local to this helper. Add focused selector cases first and retain every existing case in tests/test1/test_changelog.py. Keep its default-repository equivalence assertion and move its historical Maintenance check to an explicit rc1 selection, preserving the assertion itself.

Update every historical current_release_section call in the twelve listed existing caller modules to pass version="1.0.0rc1", including the supplied-text call in test_check_ids.py. Keep imports, assertions, parameters and unrelated helper behavior intact. In test_label_mode_docs.py, replace the form-button test's direct first-section slice with the same explicit rc1 selector. Preserve _card_release_contract's existing release uniqueness search and all its assertions. Keep its rollover simulation meaningful after adding Unreleased by targeting the rc1 heading explicitly when constructing the renamed release with an empty Unreleased above it; do not merely rename the new first heading. Do not broaden this maintenance into renaming tests/variables or refactoring other documentation parsers.

Add a new ## Unreleased section and ### Fixed entry for #481 above the published rc1 heading, explaining that core and Guardian ViewSets use the configured default manager and support renamed/filtered managers. Preserve every byte from the published rc1 heading onward. Add a focused assertion that the first section contains this fix and the named rc1 selector still reaches its historical Maintenance content. This is a fix entry, so no migration-guide or version change is required. Run the selector tests, all affected documentation modules and the final integration checks below. Commit the changelog, helper, helper tests and mechanical caller adjustments together as the second implementation commit. The many caller paths are one bounded selector update required by this approved single quick plan; they are not permission to redesign the test suite.
  </action>
  <verify>
    <automated>.venv/bin/pytest tests/test1/test_changelog.py -q</automated>
    <automated>.venv/bin/pytest tests/test1/test_access_trace_docs.py tests/test1/test_ancestor_docs.py tests/test1/test_bulk_docs.py tests/test1/test_check_ids.py tests/test1/test_delete_migration_docs.py tests/test1/test_experimental_navigation_docs.py tests/test1/test_label_mode_docs.py tests/test1/test_link_access_docs.py tests/test1/test_manage_command_docs.py tests/test1/test_manage_docs.py tests/test1/test_pagination_docs.py tests/test1/test_presentation_migration_docs.py tests/test1/test_theme_adoption_docs.py -n 4 -q</automated>
    <automated>.venv/bin/python -c 'from pathlib import Path; import subprocess; marker=b"## 1.0.0rc1 \xe2\x80\x94 2026-12-07\n"; before=subprocess.check_output(["git", "show", "694b2a25c6b17bdb34fa52d30873669ee5db569d:CHANGELOG.md"]); after=Path("CHANGELOG.md").read_bytes(); assert marker in before and marker in after; assert before[before.index(marker):] == after[after.index(marker):]'</automated>
  </verify>
  <done>The new Unreleased Fixed entry is present; published release text is byte-for-byte unchanged; historical helper callers and the direct form-button slice explicitly select rc1; all prior assertions and parameter cases remain. Selector and affected documentation tests pass, followed by one broad suite and Ruff checks on the final tree.</done>
</task>

</tasks>

<threat_model>
Security configuration: ASVS level 1; unresolved high/critical findings block completion. This is a bounded row-scope assessment, not an ASVS compliance claim.

## Trust Boundaries

| Boundary | Description |
|----------|-------------|
| Model default scope to reusable ViewSet | Choosing the wrong manager may reveal rows intentionally hidden by the model. |
| Parent kwargs to child queryset | Parent filtering must compose with default scope and preserve sibling-parent isolation. |
| Caller queryset to Guardian permission filter | A supplied scope, including an empty scope, must remain authoritative while existing permissions are applied. |

## STRIDE Threat Register

| Threat ID | Category | Component | Severity | Disposition | Mitigation Plan |
|-----------|----------|-----------|----------|-------------|-----------------|
| T-261215-iuw-01 | Information disclosure | ViewSet.get_queryset and Guardian default fallback | high | mitigate | Task 1 uses _default_manager at exactly the three sites; real filtered-manager tests exclude hidden rows even when objects is present. |
| T-261215-iuw-02 | Information disclosure | ViewSet parent branch | high | mitigate | Preserve the ancestor filter composition and test two publishers with hidden/visible children and exact ordered results. |
| T-261215-iuw-03 | Elevation of privilege | GuardianViewSet.get_objects_for_user qs argument | high | mitigate | Preserve the qs is not None decision and policy arguments; test explicit hidden-row eligibility, restricted and empty scopes, and run unchanged actor-policy tests. |
| T-261215-iuw-SC | Tampering | Dependency inputs | low | accept | No package installation or dependency changes occur in this task; the existing environment is reused. |
</threat_model>

<verification>
Record red/green manager-regression evidence from Task 1, exact commands, runtime versions, pass/skip totals and any limitations in the summary. Do not misreport preservation checks that already passed as failing-before evidence.

Run the final broad Python suite once after both tasks are complete: `.venv/bin/pytest tests -n 4`. Investigate failures attributable to this task; preserve unrelated changes. Do not substitute targeted tests for the broad run or claim a Django-version matrix result from this environment.

Run `.venv/bin/ruff check` and `.venv/bin/ruff format --check` with the explicit changed Python paths from files_modified, excluding CHANGELOG.md. Run `git diff --check 694b2a25c6b17bdb34fa52d30873669ee5db569d --` followed by the same nineteen owned paths so committed work is included. Review the scoped diff against that baseline: exactly three manager substitutions are the entire production change; historical assertion bodies and parameter cases survive; dependency/schema/version files are untouched. Repeat testing only for subsequent fixes or unresolved failures.
</verification>

<source_audit>
| Source | ID | Scope item | Coverage | Status |
|--------|----|------------|----------|--------|
| GOAL | Approved quick-task goal | Correct default manager behavior for issue #481 | Task 1 | COVERED |
| REQ | ISSUE-481 | Exactly three runtime substitutions; no new dependencies, schema or abstraction | Task 1 and final diff review | COVERED |
| REQ | Approved acceptance | No objects, filtered default with objects, parent scope and ordering | Task 1 parameterized real ORM regressions | COVERED |
| REQ | Approved acceptance | Guardian explicit hidden rows, restricted scope, ordering and empty scope | Task 1 and existing policy tests | COVERED |
| REQ | Approved acceptance | Unreleased fix; unchanged published rc1; retain release assertions | Task 2 and published-text comparison | COVERED |
| RESEARCH | Fixture probe | Isolated unmanaged model over Book table, real permissions, registry cleanup | Task 1 | COVERED |
| RESEARCH | Release-selection pitfalls | Exact version/date selection, prefix/error/body cases, all callers, direct form-button slice, meaningful card rollover | Task 2 | COVERED |
| RESEARCH | Validation/security | Red/green evidence, affected docs, four-worker broad suite, Ruff, row-scope threats | Both tasks and final verification | COVERED |
| CONTEXT | Approved handoff | User answered All clear; no CONTEXT.md or D-numbered decisions exist | Full approved scope in Tasks 1–2; no phase requirement reassignment | COVERED |
</source_audit>

<success_criteria>
1. Both manager configurations work through both core branches and Guardian's omitted-queryset path without changing caller-supplied Guardian scope.
2. Regression evidence distinguishes the original manager defect from preservation controls; existing parent/permission checks pass.
3. Changelog rollover preserves every historical documentation assertion and published release byte.
4. The affected documentation selection, one broad Python suite with four workers, Ruff check/format-check and scoped diff checks pass.
5. Two coherent implementation commits contain only the approved runtime/regression and changelog/test-maintenance changes. No roadmap, phase scope or unrelated file is modified by this implementation.
</success_criteria>

<output>
Create `.planning/quick/261215-iuw-fix-issue-481-default-model-managers/261215-iuw-SUMMARY.md` with the two commit references, changed-file inventory, red/green evidence, validation results and limitations. Leave quick-task tracking updates to the orchestrator.
</output>
