# Plan 06.55-10 final execution receipts

Final source commit: `24d8ff4fcde70a445eb8a4d18252235a9f87b3a7`.
Browser report: `/tmp/cv-0655-browser-all/report.json`, SHA-256 `60ed3ea3af5b4074e89a124cff4958d67e01bde702a01d0e7adb98895070b8a5`.
Reports/screenshots remain generated caller-output artifacts, outside production/test source.

| Check | Result |
| --- | --- |
| Exact task1: node --test tests/browser/experimental-navigation.test.cjs && node tests/browser/experimental-navigation.cjs --case smoke --output /tmp/cv-0655-browser-smoke/report.json | 6 tests pass (21 evidence mutations within the validator test), smoke passes in 4.935s |
| Exact task2: same tests then --case smoke --output /tmp/cv-0655-browser-feedback/report.json | 6 tests pass, smoke passes in 4.932s |
| Terminal: node tests/browser/experimental-navigation.cjs --case all --output /tmp/cv-0655-browser-all/report.json | 25 scenarios pass in 23.005s |
| npm test -- tests/js/experimental-navigation.test.js tests/js/runtime-contract.test.js | 23 pass in 13.59s |
| PYTHONPATH=src:. CV_ACCESS_RECORD_REQUESTS=0 .nox/tests-3-12-django-6-0/bin/python -m pytest tests/test1/test_experimental_navigation_rendering.py -n 6 -q | 214 pass in 2.40s |
| From examples/bootstrap5: PYTHONPATH=../../src:../.. CV_ACCESS_RECORD_REQUESTS=0 ../../.nox/examples-3-12-django-6-0/bin/python -m pytest navigation_demo/tests.py project/tests.py test_i18n.py -n 6 -q | 179 pass plus 81 subtests in 16.29s |
| Scoped Ruff check and format --check; both Node syntax checks; git diff --check | Pass |

Python 3.12.3, Django 6.0.10, Node v24.21.0, Playwright 1.64.1, Chromium 159.0.8154.6. Settings and package origins are the source checkout's actual example and src package. The browser receipt fingerprints 68 relevant files, including the newly tracked demo base. Cached assets validate their SHA-256 and declared SRI; no install or live-data connection occurred. 1294 observed requests and 1294 responses are recorded. Six expected errors (injected adapter, three actual 500s, actual 403 and 404) are labelled; no unexpected error is accepted. Each disclosure observation makes zero requests, including zero fetch/XHR.

## Responsive measurements and fixes

- Long-menu 320px baseline: page 2402px, navbar collapse 2389.7px. A definite viewport cap on the experimental wrapper removes its intrinsic-width expansion; percentage-only/min-percentage constraints were insufficient in the actual Bootstrap flex container.
- Deep 320px baseline indents: 16/16/16/16/16/16px. Matching panel-selector specificity changes these to 16/16/16/0/0/0px.
- The remaining 514px page overflow came from the new demo's inherited heading/actions and long source-panel paths. A demo-only base/wrapper/stylesheet permits heading/action wrapping and anywhere word breaks. The collection shares that small base without acquiring a scoped tree.
- Final page/viewport widths: 1280/1280, 320/320, 640/640. Dropdown widths: 512, 288, 576px; their vertical overflow is auto and content exceeds the scrollable client height. Trees retain natural page scrolling.
- Reflow method: root font-size 200% (32px) at 640 CSS pixels, half the 1280px desktop width; deviceScaleFactor is unchanged. This tests enlarged text/reflow, not an asserted browser-chrome zoom level.
- Actual minimum sampled navigation text contrast: 4.5007828:1. Native focus outline is at least 2px; disclosure targets are at least 40px.
- The agent inspected desktop, keyboard-focus, narrow and enlarged-text tree, entry and recovery screenshots. Labels/metadata wrap, escaped payloads display literally, current fill/section underline and focus remain distinguishable. Maintainer visual judgment and screen-reader testing are not claimed. Only cached Chromium was exercised.

## All 25 UI consideration mappings

| Criterion | Executed cases | Result |
| --- | --- | --- |
| E1.empty | empty | Passed |
| E1.loading | smoke | Passed |
| E1.error | errors | Passed |
| E1.populated | deep-projection | Passed |
| E1.partial | one | Passed |
| E1.overflow | layout-1280, layout-320, layout-reflow | Passed |
| E1.zero-one-many | empty, one, deep-projection | Passed |
| E1.long-text | layout-1280, layout-320, layout-reflow | Passed |
| E2.empty | empty, empty-owner | Passed |
| E2.loading | smoke, keyboard | Passed |
| E2.error | errors, no-js, missing-adapter | Passed |
| E2.populated | actions, keyboard | Passed |
| E2.partial | one, denied-group, denied-prune | Passed |
| E2.overflow | layout-1280, layout-320, layout-reflow | Passed |
| E2.zero-one-many | empty, one, deep-projection | Passed |
| E2.long-text | layout-1280, layout-320, layout-reflow | Passed |
| E3.loading | keyboard, prefix | Passed |
| E3.error | no-js, missing-adapter, failed-adapter | Passed |
| E3.long-text | layout-1280, layout-320, layout-reflow | Passed |
| E4.overflow | layout-1280, layout-320, layout-reflow | Passed |
| E4.long-text | layout-1280, layout-320, layout-reflow | Passed |
| E5.loading | entry | Passed |
| E5.error | destinations | Passed |
| E5.overflow | entry, empty-entry | Passed |
| E5.long-text | entry, empty-entry | Passed |

Additional browser witnesses: nine actual owner/page/question detail/update/review pages, same-owner identity, exact page versus current entity versus section, equal-PK ancestry/ViewSet isolation, no-match, alternate data prefix with unchanged Bootstrap namespace, default/theme/project precedence, both structural overrides and custom content, reduced motion, disabled JavaScript, unavailable/failed adapter, real login/403/404/back/reload.

Owned cleanup: process 2212167 stopped; temporary directory `/tmp/cv-manage-SCNENr` removed. Startup failure/timeout tests separately prove cleanup and reject missing runtime/assets. The browser runner never substitutes a fake page.

## Review and limitations

Both task RED records received RED_EVIDENCE_OK before GREEN. Task1's absent evidence gate failed the intended missing-exception assertion; task2's smoke-only selection failed the required narrow-case assertion.

The directly affected example guard expectations were updated for the two newly selected source files and local wrapper. German PO source references move by three lines; translations and compiled message bytes do not change. The initial affected run's three failures are resolved by the final 179-test result.

Five existing Campaign pagination warnings and the existing Vite native-config advisory remain out of scope. The optional WINDOWS append again declined the pre-existing header/separator mismatch and changed nothing. No plan verification is skipped, no required browser case remains unexecuted, and no new goal-blocking stub is present. Final cross-version/installed-distribution acceptance remains plan12.
