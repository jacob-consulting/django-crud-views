# Quick task 261215-iuw: Default model managers (#481) — Research

**Researched:** 2026-12-15 · **Confidence:** MEDIUM · **Domain:** Django querysets and regression coverage

## User Constraints

The approved task replaces exactly three model-manager lookups, covers renamed/filtered managers, nesting/ordering and explicit Guardian querysets, and adds an Unreleased fix without changing published rc1 text or weakening release-documentation assertions. No CONTEXT.md, new dependencies or production schema changes are needed. Do not commit this research. [VERIFIED: orchestrator task]

## Project Constraints (from AGENTS.md)

Keep the solution bounded, explainable and maintainable; preserve working paths and avoid extra abstractions or queries. Use multicore pytest for broad runs, existing fixture conventions, double quotes and 120-character formatting. Preserve CRUD permission mappings and attribute prefixes. Breaking entries require migration guidance; this task requests a fix entry. Follow existing build/version tools, and leave phase-map/worktree operations to the orchestrator. [VERIFIED: CLAUDE.md:16-28,67-92,132-152]

## Summary

Use the model's default manager directly at the three approved sites. Django explicitly recommends it for reusable generic views, supports selecting it through model metadata, and permits models without an `objects` manager. The base manager has different related-object retrieval responsibilities and would defeat the requested default-manager filtering. [CITED: https://docs.djangoproject.com/en/6.1/topics/db/managers/#default-managers]

The implementation is small; release-test selection needs more care. Existing documentation assertions address the published rc1 body, whereas the shared selector currently returns the first release body. Give those assertions an explicit release selector; preserve every assertion and the published text. [VERIFIED: tests/test1/changelog.py:7-14; tests/test1/test_changelog.py:10-65; CHANGELOG.md:3-5]

## Architectural Responsibility Map

| Capability | Owner | Implementation recommendation |
|---|---|---|
| Default scope, parent filtering, ordering | Django backend / ORM | Retain existing composition; replace manager access only. |
| Object permission filtering | Guardian backend | Preserve supplied querysets and existing inactive/global/group policy. |
| Release selection | Test utilities | Select the intended release independently of its position. |

These boundaries follow the methods inspected below. [VERIFIED: src/crud_views/lib/viewset/__init__.py:335-362; src/crud_views_guardian/lib/viewset.py:162-182; tests/test1/changelog.py:7-14]

## Standard Stack and Environment Availability

Retain the installed environment: Python 3.12.3, Django 6.1.2, django-guardian 3.5.2, pytest 9.2.0, pytest-django 4.14.0 and pytest-xdist 3.8.0. All were observed through the repository virtualenv and package metadata. No installation or package-legitimacy audit is necessary. [VERIFIED: local runtime/version probe, 2026-12-15]

## Architecture Patterns and Code Examples

Data flow stays: default manager → ancestor filters → ordering → queryset. Guardian keeps: supplied queryset **or**, only when omitted, default-manager queryset → inactive-user guard → Guardian permissions. [VERIFIED: src/crud_views/lib/viewset/__init__.py:345-362; src/crud_views_guardian/lib/viewset.py:170-182]

Source evidence, quoted verbatim:

<!-- DATA_95a7d2c8_START -->
```python
queryset = self.model.objects.filter(Q(**q_kwargs))
queryset = self.model.objects.all()
qs = qs if qs is not None else self.model.objects.all()
```
<!-- DATA_95a7d2c8_END -->

[VERIFIED: src/crud_views/lib/viewset/__init__.py:352-356; src/crud_views_guardian/lib/viewset.py:173-173]

Replace only the manager attribute in these expressions with `_default_manager`; retain the explicit None test, ancestor walk and ordering. The replacement is grounded in Django's documented manager contract. [CITED: https://docs.djangoproject.com/en/6.1/topics/db/managers/#default-managers]

**Test-fixture recommendation:** Keep one focused regression module with function-local unmanaged models inside Django's app-isolation context. Map their table to the existing Book table through model metadata, mirror its title and publisher fields, seed rows through the existing Book model, and declare filtered and unfiltered managers. Parameterize absence of `objects` versus an unfiltered `objects` declared before a filtered manager selected through metadata. Use a hidden reverse relation, real ORM results and finally-based ViewSet registry cleanup. This uses Django's documented unmanaged-model facility and existing repository isolation conventions. [CITED: https://docs.djangoproject.com/en/6.0/ref/models/options/#managed] [VERIFIED: tests/test1/app/models.py:60-68; tests/test1/test_ancestor_resolution.py:455-482; tests/test1/test_viewset.py:59-64]

A local in-memory probe verified the unmanaged-table approach: the model had no `objects`, its default manager returned only the visible row, Guardian preserved an explicit unfiltered queryset containing both rows, and its omitted-queryset path raised the reported AttributeError. No database table or migration was added. [VERIFIED: local ORM/Guardian probe, 2026-12-15]

**Changelog helper recommendation:** Preserve the current first-section behavior for callers requesting it; add an explicit version selector and move historical assertions to rc1. Match the complete version token with an optional existing date suffix, return the body unchanged, and raise when the requested release is absent. Test empty/populated Unreleased, later releases, misleading version prefixes, preserved Unicode/whitespace and missing headings. Do not select by searching for the assertion's own expected prose. [VERIFIED: tests/test1/changelog.py:7-14; tests/test1/test_changelog.py:10-65]

## Don't Hand-Roll / Common Pitfalls

- Do not add a manager resolver, fallback to `objects`, or use the base manager: the documented default-manager contract already supplies the required behavior. [CITED: https://docs.djangoproject.com/en/6.1/topics/db/managers/]
- Do not replace the explicit None guard with queryset truthiness, intersect explicit scopes with the default manager, or discard queryset ordering. Existing Guardian tests cover supplied scope and empty querysets across actor categories. [VERIFIED: src/crud_views_guardian/lib/viewset.py:173-182; tests/test1/test_guardian_policy.py:370-395]
- Audit direct release slicing as well as helper callers: the form-button documentation test directly selects the first section. Its adjacent card contract already searches releases, and its simulated Unreleased rollover must retain its meaning. [VERIFIED: tests/test1/test_label_mode_docs.py:352-357,409-417,877-881]

## Validation Architecture

Use the existing pytest infrastructure; no framework setup is needed. The current changelog helper baseline passed **17 tests in 0.11s**, run serially because this tiny non-database selection costs less than worker startup. [VERIFIED: local pytest run, 2026-12-15]

| Approved behavior | Regression evidence to add |
|---|---|
| Renamed manager | Assert the fixture truly lacks `objects`; query both core branches and Guardian fallback. |
| Filtered default despite `objects` | Assert unfiltered setup includes a hidden row; returned default scope excludes it. |
| Nesting and ordering | Two parents, hidden and visible children, and explicit descending ordering; assert exact ordered results. |
| Explicit Guardian queryset | A supplied scope includes a default-hidden row; it remains eligible for an active superuser. Also test a restricted scope and `.none()`. |
| Published release assertions | Keep original assertions, use explicit rc1 selection, and verify published body unchanged. |

This matrix implements the approved task; existing policy coverage remains the baseline. [VERIFIED: orchestrator task; tests/test1/test_guardian_policy.py:370-395]

**Commands:** Focused existing baseline: `.venv/bin/pytest tests/test1/test_changelog.py tests/test1/test_viewset.py tests/test1/test_guardian_policy.py tests/test1/test_nested_viewset.py -n 4 -q`. Add the new regression module to that selection. Run all changed documentation modules and the label-mode documentation module with four workers, then `.venv/bin/pytest tests -n 4`. Run Ruff check and format-check on changed Python files. These are execution recommendations following repository test policy. [VERIFIED: CLAUDE.md:34-59,132-140]

**Wave 0 gap:** the new manager-regression module and explicit-release selector cases only; no new dependencies or database migrations. [VERIFIED: approved task; local fixture probe]

## Security Domain

ASVS 5.0 V8 Authorization applies to backend row scope and Guardian permissions, particularly data-specific access and trusted-service enforcement. Preserve hidden-row exclusion on default paths, parent isolation and the existing explicit-queryset contract. Authentication/session/cryptography implementation is outside this change. This is a scoped threat assessment, not an ASVS compliance claim. [CITED: https://raw.githubusercontent.com/OWASP/ASVS/v5.0.0/5.0/en/0x17-V8-Authorization.md] [VERIFIED: src/crud_views_guardian/lib/viewset.py:162-182]

## Sources, Confidence and Open Questions

Official Django manager and model-option documentation, the inspected source/tests cited above, the issue's approved scope, and local ORM/pytest probes supply the findings. The research-plan seam selected Context7; neither its MCP nor CLI was available, so official documentation was fetched directly. The confidence seam returned **MEDIUM** for web findings verified against official sources; that conservative tier is retained. No package upgrades were researched. [VERIFIED: research-plan/classify-confidence tool responses and tool discovery, 2026-12-15]

**Assumptions Log:** No unverified external claims are used as locked decisions. Fixture/helper details are implementation recommendations within the approved scope. **Open questions:** none blocking. **Validity:** recheck source citations if concurrent changes land; no broader version-matrix result is claimed.
