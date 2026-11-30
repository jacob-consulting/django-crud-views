# Plan 06.55-15 verification receipts

Final verification on 2026-11-30; cached Python 3.12 / Django 6.0 environments, no installs.

## Exact task commands

```bash
.nox/tests-3-12-django-6-0/bin/python -c 'import polib; polib.pofile("src/crud_views/locale/de/LC_MESSAGES/django.po").save_as_mofile("src/crud_views/locale/de/LC_MESSAGES/django.mo")' && PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_i18n.py -n 6 -q
```

Exit 0: **22 passed in 2.37s**.

```bash
.nox/tests-3-12-django-6-0/bin/python -c 'import polib; polib.pofile("examples/bootstrap5/locale/de/LC_MESSAGES/django.po").save_as_mofile("examples/bootstrap5/locale/de/LC_MESSAGES/django.mo")' && bash -eu -c 'cd examples/bootstrap5
PYTHONPATH=../../src:../.. CV_ACCESS_RECORD_REQUESTS=0 ../../.nox/examples-3-12-django-6-0/bin/python -m pytest test_i18n.py -n 6 -q'
```

Exit 0: **45 passed in 8.34s**. Includes both the preserved `test_demo_chrome_renders_german` direct-render assertion and the new real middleware `test_demo_early_429_navigation_without_resolver_match`.

## Affected regressions

- Root: `PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_i18n.py tests/test1/test_experimental_navigation_rendering.py -n 6 -q --junitxml=.planning/phases/06.55-add-experimental-navigation-with-dynamic-menus-and-entity-tr/evidence/15/library-green.xml`: **236 passed in 5.26s**, exit 0.
- From `examples/bootstrap5`: `PYTHONPATH=../../src:../.. CV_ACCESS_RECORD_REQUESTS=0 ../../.nox/examples-3-12-django-6-0/bin/python -m pytest test_i18n.py navigation_demo/tests.py project/tests.py -n 6 -q --junitxml=../../.planning/phases/06.55-add-experimental-navigation-with-dynamic-menus-and-entity-tr/evidence/15/example-green.xml`: **179 passed plus 81 subtests in 16.80s**, exit 0. Five existing unordered Campaign pagination warnings remain as previously recorded in deferred-items.md.
- Same example environment, serial diagnostic pair `test_i18n.py::test_demo_pages_render_german project/tests.py::NavigationCatalogueTest::test_navigation_allowed_inventory_uses_shared_checker_for_each_exact_target`: before fixture isolation **1 failed, 1 passed in 1.73s** (expected Main navigation, observed Hauptnavigation); after isolation **2 passed in 1.87s**. Serial order is required to reproduce the leaked active language. The initial combined failure report is preserved as `example-before-isolation-fix.xml`; successful ordered report is `language-isolation-green.xml`.
- `.venv/bin/ruff check tests/test1/test_i18n.py examples/bootstrap5/test_i18n.py` and matching `ruff format --check`: pass.
- `git diff --check`: pass.
- Postcommit range check: product, test and Markdown changes pass `git diff --check 881658a4 HEAD -- <changed product/test/Markdown paths>`. The unrestricted range check flags only runner-emitted whitespace-only lines in `task1-red.xml:3`, `task2-red.xml:3` and `example-before-isolation-fix.xml:5,8`. These raw failure reports are deliberately preserved unchanged for RED/reproduction evidence; no code or catalogue whitespace error remains.

## Catalogue preservation

Compared parsed entries against the persisted plan ledger base. Every pre-existing msgid/context, translation/plural, obsolete/fuzzy flag and source occurrence is retained. No duplicate keys. Core: **341 existing entries preserved, 5 added**. Example: **405 existing entries preserved, 27 added**; four shared entries gain navigation source occurrences. For both catalogues, tracked MO bytes exactly equal `polib.pofile(path).to_binary()`.

## RED gates

- `task1-red.json` / XML: `test_navigation_catalog_entries` intentionally fails the missing `Navigation for %(object)s` entry assertion. Machine verdict **RED_EVIDENCE_OK**, semantic inspection passed before GREEN.
- `task2-red.json` / XML: `test_navigation_demo_catalog_entries` intentionally fails the missing `Main navigation` entry assertion. Machine verdict **RED_EVIDENCE_OK**, semantic inspection passed before GREEN.

No skipped or unrun task verification. Real browser behavior remains plan10; complete phase/runtime/distribution acceptance remains plan12. Existing German locale extended; no native-speaker review claimed.
