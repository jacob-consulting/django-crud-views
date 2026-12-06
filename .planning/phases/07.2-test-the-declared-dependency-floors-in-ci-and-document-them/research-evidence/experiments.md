# Phase 07.2 research experiments — 2026-12-05

Research-only scratch environments; product files were not edited. These excerpts are observations, not acceptance of final dependency floors. Commands ran from the repository root on Linux x86_64. The managed interpreter reported Python 3.12.14. Global uv was 0.12.19; a scratch tool environment installed CI's uv 0.13.7 and nox 2026.10.20.

## E1: Runtime-only local project lowest-direct, including extras

Command:
`uv pip install --python /tmp/cv-07-2-probe/bin/python --resolution lowest-direct '.[workflow,polymorphic,ordered,guardian]'`

<!-- DATA_9crafu1z_START -->
```text
Using Python 3.12.14 environment at: /tmp/cv-07-2-probe
Resolved 18 packages in 6ms
   Building django-crud-views @ file:///home/alex/projects/workspaces/cv-phase-07-2/django-crud-views
Downloading django (7.6MiB)
 Downloaded django
      Built django-crud-views @ file:///home/alex/projects/workspaces/cv-phase-07-2/django-crud-views
Prepared 10 packages in 412ms
Installed 18 packages in 175ms
 + annotated-types==0.8.0
 + asgiref==3.13.0
 + crispy-bootstrap5==2023.10
 + django==4.2
 + django-crispy-forms==2.0
 + django-crud-views==0.30.0 (from file:///home/alex/projects/workspaces/cv-phase-07-2/django-crud-views)
 + django-filter==21.1
 + django-fsm-2==4.0.0
 + django-fsm-2-admin==2.0.1
 + django-guardian==2.4.0
 + django-ordered-model==3.4.3
 + django-polymorphic==3.1.0
 + django-tables2==2.5.3
 + pydantic==2.2.1
 + pydantic-core==2.6.1
 + python-box==6.0.2
 + sqlparse==0.6.1
 + typing-extensions==4.7.1
```
<!-- DATA_9crafu1z_END -->

## E2: Including test extras minimizes test tools too

Command:
`uv pip install --python /tmp/cv-07-2-probe/bin/python --dry-run --resolution lowest-direct --only-binary=lxml '.[workflow,polymorphic,ordered,guardian,test]'`

Build failure, not a package test result. First and final relevant output:
<!-- DATA_7ydant3a_START -->
```text
Using Python 3.12.14 environment at: /tmp/cv-07-2-probe
error: Failed to build `pytest==2.0.0`
  cause: The build backend returned an error
  cause: Call to `setuptools.build_meta:__legacy__.get_requires_for_build_wheel` failed (exit status: 1)

         [stderr]
         Downloading http://pypi.python.org/packages/source/d/distribute/distribute-0.6.14.tar.gz
         Traceback (most recent call last):
           File "/home/alex/.cache/uv/sdists-v9/pypi/pytest/2.0.0/tv6H5EABB5p1XAd2/src/distribute_setup.py", line 139, in use_setuptools
             import pkg_resources
         ModuleNotFoundError: No module named 'pkg_resources'

         During handling of the above exception, another exception occurred:

...
             raise HTTPError(req.full_url, code, msg, hdrs, fp)
         urllib.error.HTTPError: HTTP Error 403: SSL is required

hint: `pytest` (v2.0.0) was included because `django-crud-views[test]` (v0.30.0) depends on `pytest`

hint: Build failures usually indicate a problem with the package or the build environment
```
<!-- DATA_7ydant3a_END -->

## E3: Separate tooling installation with runtime constraints

Research froze the runtime environment to a temporary constraints file, then ran:
`uv pip install --python /tmp/cv-07-2-probe/bin/python --constraint /tmp/cv-07-2-runtime-constraints.txt --only-binary=lxml '.[test]'`

This proves constrained staging; production should constrain the declared direct floors rather than unnecessarily freeze all transitive packages.

<!-- DATA_icgdj44u_START -->
```text
Using Python 3.12.14 environment at: /tmp/cv-07-2-probe
Resolved 44 packages in 11ms
   Building django-crud-views @ file:///home/alex/projects/workspaces/cv-phase-07-2/django-crud-views
Downloading virtualenv (2.9MiB)
 Downloaded virtualenv
      Built django-crud-views @ file:///home/alex/projects/workspaces/cv-phase-07-2/django-crud-views
Prepared 3 packages in 328ms
Uninstalled 1 package in 8ms
Installed 31 packages in 16ms
 + argcomplete==3.8.0
 + attrs==26.1.0
 + colorlog==6.12.0
 + coverage==7.18.0
 + cssselect==1.6.0
 + dependency-groups==1.3.2
 + distlib==0.4.4
 ~ django-crud-views==0.30.0 (from file:///home/alex/projects/workspaces/cv-phase-07-2/django-crud-views)
 + django-pipeline==4.2.0
 + execnet==2.1.2
 + filelock==4.3.3
 + humanize==4.17.0
 + iniconfig==2.3.1
 + lxml==6.2.1
 + nox==2026.10.20
 + packaging==26.4
 + platformdirs==4.14.9
 + pluggy==1.7.0
 + polib==1.2.0
 + pygments==2.21.0
 + pytest==9.2.0
 + pytest-cov==7.1.0
 + pytest-django==4.14.0
 + pytest-mock==3.17.0
 + pytest-random-order==1.2.0
 + pytest-xdist==3.8.0
 + python-discovery==1.9.10
 + pyyaml==6.0.4
 + setuptools==84.2.1
 + virtualenv==21.16.0
 + wheel==0.48.0
```
<!-- DATA_icgdj44u_END -->

## E4: Real suite startup failure at polymorphic 3.1.0

Command:
`PYTHONPATH='' CV_ACCESS_RECORD_REQUESTS=0 /tmp/cv-07-2-probe/bin/python -m pytest tests/test1/test_form_buttons_golden.py tests/test1/test_access_trace_ci.py tests/test1/test_manage_command_ci.py -n 2 -q --maxfail=2`

<!-- DATA_mhnuloji_START -->
```text
INTERNALERROR> Traceback (most recent call last):
INTERNALERROR>   File "/tmp/cv-07-2-probe/lib/python3.12/site-packages/_pytest/main.py", line 329, in wrap_session
INTERNALERROR>     config._do_configure()
INTERNALERROR>   File "/tmp/cv-07-2-probe/lib/python3.12/site-packages/_pytest/config/__init__.py", line 1370, in _do_configure
INTERNALERROR>     self.hook.pytest_configure.call_historic(kwargs=dict(config=self))
INTERNALERROR>   File "/tmp/cv-07-2-probe/lib/python3.12/site-packages/pluggy/_caller.py", line 222, in call_historic
INTERNALERROR>     res = self._hookexec(self.name, self._hookimpls.copy(), kwargs, False)
INTERNALERROR>           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
INTERNALERROR>   File "/tmp/cv-07-2-probe/lib/python3.12/site-packages/pluggy/_manager.py", line 183, in _hookexec
INTERNALERROR>     return self._inner_hookexec(hook_name, methods, kwargs, firstresult)
INTERNALERROR>            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
INTERNALERROR>   File "/tmp/cv-07-2-probe/lib/python3.12/site-packages/pluggy/_execution.py", line 195, in _multicall
INTERNALERROR>     raise exception
INTERNALERROR>   File "/tmp/cv-07-2-probe/lib/python3.12/site-packages/pluggy/_execution.py", line 147, in _multicall
INTERNALERROR>     res = hook_impl.function(*args)
INTERNALERROR>           ^^^^^^^^^^^^^^^^^^^^^^^^^
INTERNALERROR>   File "/home/alex/projects/workspaces/cv-phase-07-2/django-crud-views/tests/test1/conftest.py", line 142, in pytest_configure
INTERNALERROR>     django.setup()
INTERNALERROR>   File "/tmp/cv-07-2-probe/lib/python3.12/site-packages/django/__init__.py", line 24, in setup
INTERNALERROR>     apps.populate(settings.INSTALLED_APPS)
INTERNALERROR>   File "/tmp/cv-07-2-probe/lib/python3.12/site-packages/django/apps/registry.py", line 91, in populate
INTERNALERROR>     app_config = AppConfig.create(entry)
INTERNALERROR>                  ^^^^^^^^^^^^^^^^^^^^^^^
INTERNALERROR>   File "/tmp/cv-07-2-probe/lib/python3.12/site-packages/django/apps/config.py", line 193, in create
INTERNALERROR>     import_module(entry)
INTERNALERROR>   File "/home/alex/.local/share/uv/python/cpython-3.12.14-linux-x86_64-gnu/lib/python3.12/importlib/__init__.py", line 90, in import_module
INTERNALERROR>     return _bootstrap._gcd_import(name[level:], package, level)
INTERNALERROR>            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
INTERNALERROR>   File "<frozen importlib._bootstrap>", line 1387, in _gcd_import
INTERNALERROR>   File "<frozen importlib._bootstrap>", line 1360, in _find_and_load
INTERNALERROR>   File "<frozen importlib._bootstrap>", line 1331, in _find_and_load_unlocked
INTERNALERROR>   File "<frozen importlib._bootstrap>", line 935, in _load_unlocked
INTERNALERROR>   File "<frozen importlib._bootstrap_external>", line 999, in exec_module
INTERNALERROR>   File "<frozen importlib._bootstrap>", line 488, in _call_with_frames_removed
INTERNALERROR>   File "/tmp/cv-07-2-probe/lib/python3.12/site-packages/polymorphic/__init__.py", line 9, in <module>
INTERNALERROR>     import pkg_resources
INTERNALERROR> ModuleNotFoundError: No module named 'pkg_resources'
```
<!-- DATA_mhnuloji_END -->

## E5: Diagnostic-only legacy helper exposes known golden difference

After scratch-only `uv pip install --python /tmp/cv-07-2-probe/bin/python 'setuptools<81'` selected setuptools 80.10.2, the E4 test command ran. This temporary helper is not the recommended permanent implementation and does not change repository requirements.

<!-- DATA_ql34kqco_START -->
```text
bringing up nodes...
bringing up nodes...

..................F..................................................... [ 92%]
......                                                                   [100%]
=================================== FAILURES ===================================
__________________________ test_filter_form_baseline ___________________________
[gw1] linux -- Python 3.12.14 /tmp/cv-07-2-probe/bin/python

client_user_publisher_view = <django.test.client.Client object at 0x7565a14f5010>
cv_publisher = ViewSet(publisher), publisher_penguin = <Publisher: Penguin>

    @pytest.mark.django_db
    def test_filter_form_baseline(client_user_publisher_view, cv_publisher, publisher_penguin):
        """The raw filter-form region of the real publisher list equals its committed golden."""
>       assert _filter_region(client_user_publisher_view).encode("utf-8") == (GOLDEN_DIR / "filter.html").read_bytes()
E       assert b'<form id="f...      </form>' == b'<form id="f...      </form>'
E         
E         At index 144 diff: b' ' != b'\n'
E         Use -v to get more diff

tests/test1/test_form_buttons_golden.py:282: AssertionError
=========================== short test summary info ============================
FAILED tests/test1/test_form_buttons_golden.py::test_filter_form_baseline - a...
1 failed, 77 passed in 4.32s
```
<!-- DATA_ql34kqco_END -->

Additional bounded baseline selection:
`PYTHONPATH='' CV_ACCESS_RECORD_REQUESTS=0 /tmp/cv-07-2-probe/bin/python -m pytest tests/test1/test_crud.py tests/test1/test_workflow.py tests/test1/test_filter.py tests/test1/test_manage_report.py -n 4 -q --maxfail=4`

<!-- DATA_lg0w3uds_START -->
```text
bringing up nodes...
bringing up nodes...

........................................................................ [ 32%]
........................................................................ [ 65%]
........................................................................ [ 98%]
....                                                                     [100%]
=============================== warnings summary ===============================
tests/test1/test_workflow.py::test_campaign_list_sort_by_state[state]
tests/test1/test_workflow.py::test_campaign_list_sort_by_state[-state]
  /tmp/cv-07-2-probe/lib/python3.12/site-packages/django/views/generic/list.py:91: UnorderedObjectListWarning: Pagination may yield inconsistent results with an unordered object_list: <class 'tests.test1.app.models.Campaign'> QuerySet.
    return self.paginator_class(

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
220 passed, 2 warnings in 4.22s
```
<!-- DATA_lg0w3uds_END -->

A separate single-test verbose run isolated these two wrapper opening-tag differences:
- Live floor label: `<label for="id_name" class="form-label">`; existing fixture inserts a newline and indentation before `for`.
- Live floor action wrapper: `<div class="mb-3">`; existing fixture is `<div\n     \n    class="mb-3  " \n    >`.
The separate byte-exact control test passed in E5. No broad whitespace normalization was applied.

## E6: CI-pinned uv cold installation succeeds at all declared runtime floors

Command:
`/tmp/cv-07-2-tooling/bin/uv pip install --no-cache --python /tmp/cv-07-2-ci-probe/bin/python --resolution lowest-direct '.[workflow,polymorphic,ordered,guardian]'`

<!-- DATA_zdy0ms3o_START -->
```text
Using Python 3.12.14 environment at: /tmp/cv-07-2-ci-probe
Resolved 18 packages in 245ms
   Building django-crud-views @ file:///home/alex/projects/workspaces/cv-phase-07-2/django-crud-views
Downloading pydantic-core (1.8MiB)
Downloading django (7.6MiB)
 Downloaded pydantic-core
      Built django-crud-views @ file:///home/alex/projects/workspaces/cv-phase-07-2/django-crud-views
 Downloaded django
Prepared 18 packages in 402ms
Installed 18 packages in 172ms
 + annotated-types==0.8.0
 + asgiref==3.13.0
 + crispy-bootstrap5==2023.10
 + django==4.2
 + django-crispy-forms==2.0
 + django-crud-views==0.30.0 (from file:///home/alex/projects/workspaces/cv-phase-07-2/django-crud-views)
 + django-filter==21.1
 + django-fsm-2==4.0.0
 + django-fsm-2-admin==2.0.1
 + django-guardian==2.4.0
 + django-ordered-model==3.4.3
 + django-polymorphic==3.1.0
 + django-tables2==2.5.3
 + pydantic==2.2.1
 + pydantic-core==2.6.1
 + python-box==6.0.2
 + sqlparse==0.6.1
 + typing-extensions==4.7.1
```
<!-- DATA_zdy0ms3o_END -->

Registry positive wheel observations:
- python-box 6.0.2 includes `python_box-6.0.2-py3-none-any.whl`.
- pydantic-core 2.6.1 includes `pydantic_core-2.6.1-cp312-cp312-manylinux_2_17_x86_64.manylinux2014_x86_64.whl`.
- These are not inferred from missing classifiers; E6 actually installed them.

The existing installed-origin diagnostic, read from noxfile.py and executed with empty PYTHONPATH, printed:
<!-- DATA_cf33ex9b_START -->
```text
Installed crud_views: /tmp/cv-07-2-probe/lib/python3.12/site-packages/crud_views/__init__.py
PEP440 equivalents: True True
Checked 48 packages in 1ms
All installed packages are compatible
```
<!-- DATA_cf33ex9b_END -->
The equivalence expressions were `Version("4.2.0") == Version("4.2")` and `Version("2.4") == Version("2.4.0")`.

## E7: Runtime-only reproduction and earliest stable candidate

Command: `PYTHONPATH='' /tmp/cv-07-2-ci-probe/bin/python -c 'import polymorphic'`
<!-- DATA_be4kgv25_START -->
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/tmp/cv-07-2-ci-probe/lib/python3.12/site-packages/polymorphic/__init__.py", line 9, in <module>
    import pkg_resources
ModuleNotFoundError: No module named 'pkg_resources'
```
<!-- DATA_be4kgv25_END -->

Installed polymorphic 3.1.0 source was opened: `polymorphic/__init__.py:9-14` unconditionally imports `pkg_resources`, then calls `pkg_resources.require("django-polymorphic")[0].version`. Its complete Requires-Dist list is `['Django (>=2.1)']`. This is a runtime dependency defect; a latest-tooling failure made it visible but did not create the dependency.

PyPI lists 4.0.0 immediately after 3.1.0 among stable releases. Official changelog: https://django-polymorphic.readthedocs.io/en/stable/changelog/index.html#v4-0-0-2025-05-20 confirms removal of deprecated package_resources usage. The published 4.0.0 wheel was downloaded as bytes and inspected: `polymorphic/__init__.py` sets `VERSION = "4.0.0"` and `__version__ = VERSION`; Requires-Dist is `['Django>=3.2']`.

Command: `uv pip install --python /tmp/cv-07-2-ci-probe/bin/python 'django-polymorphic==4.0.0'`, then import polymorphic:
<!-- DATA_d51z267i_START -->
```text
Using Python 3.12.14 environment at: /tmp/cv-07-2-ci-probe
Resolved 4 packages in 48ms
Prepared 1 package in 23ms
Uninstalled 1 package in 2ms
Installed 1 package in 2ms
 - django-polymorphic==3.1.0
 + django-polymorphic==4.0.0

4.0.0
```
<!-- DATA_d51z267i_END -->

This runtime-only environment had no setuptools installation. No other runtime floor was changed by this transaction.

## E8: Candidate focused regression result with current tools

The test environment was changed only as follows:
<!-- DATA_xofcsc7q_START -->
```text
Using Python 3.12.14 environment at: /tmp/cv-07-2-probe
Resolved 5 packages in 91ms
Prepared 1 package in 36ms
Uninstalled 2 packages in 10ms
Installed 2 packages in 8ms
 - django-polymorphic==3.1.0
 + django-polymorphic==4.0.0
 - setuptools==80.10.2
 + setuptools==84.2.1
```
<!-- DATA_xofcsc7q_END -->

Command:
`PYTHONPATH='' CV_ACCESS_RECORD_REQUESTS=0 /tmp/cv-07-2-probe/bin/python -m pytest tests/test1/test_access_trace_ci.py tests/test1/test_polymorphic.py tests/test1/test_optional_polymorphic.py tests/test1/test_cancel_polymorphic.py tests/test1/test_guardian_composition.py tests/test1/test_optional_ordered.py -n 2 -q --maxfail=3`

<!-- DATA_skvax8v5_START -->
```text
bringing up nodes...
bringing up nodes...

........................................................................ [ 36%]
........................................................................ [ 73%]
.....................................................                    [100%]
197 passed in 8.93s
```
<!-- DATA_skvax8v5_END -->

This is candidate evidence only. Neither a full-suite result nor recorder-on coverage was obtained.

## E9: Registry verification and release dates

All names below were looked up using `python -m pip index versions NAME` and the version-specific PyPI JSON endpoint `https://pypi.org/pypi/NAME/VERSION/json`. Latest versions are observations, not upgrade recommendations.

| Package | Observed version | Publish time (UTC) | Latest registry observation |
|---|---|---|---|
| django | 4.2.0 | 2023-04-03T08:36:11.797877Z | django (6.1.4) |
| pydantic | 2.2.1 | 2023-08-18T16:47:39.583999Z | pydantic (2.14.4) |
| python-box | 6.0.2 | 2022-04-02T02:27:02.558650Z | python-box (8.1.0) |
| django-tables2 | 2.5.3 | 2023-03-06T06:18:57.075458Z | django-tables2 (3.0.1) |
| django-filter | 21.1 | 2021-09-24T14:08:37.152475Z | django-filter (26.2) |
| typing-extensions | 4.7.1 | 2023-07-02T14:20:53.275715Z | typing-extensions (4.16.0) |
| django-crispy-forms | 2.0 | 2023-02-13T19:14:52.387019Z | django-crispy-forms (2.7) |
| crispy-bootstrap5 | 2023.10 | 2023-10-31T05:58:25.954837Z | crispy-bootstrap5 (2026.9) |
| django-fsm-2 | 4.0.0 | 2024-09-02T16:02:59.182102Z | django-fsm-2 (4.3.0) |
| django-fsm-2-admin | 2.0.1 | 2024-07-11T06:42:26.160898Z | django-fsm-2-admin (2.0.1) |
| django-polymorphic | 3.1.0 | 2021-11-18T11:55:38.663786Z | django-polymorphic (4.11.7) |
| django-ordered-model | 3.4.3 | 2021-04-20T21:03:10.039066Z | django-ordered-model (3.7.4) |
| django-guardian | 2.4 | 2021-05-23T22:11:22.750116Z | django-guardian (3.5.2) |
| uv | 0.13.7 | 2026-11-03T02:41:43.776511Z | uv (0.13.13) |
| nox | 2026.10.20 | 2026-10-20T22:07:42.255451Z | nox (2026.10.20) |
| setuptools | 80.10.2 | 2026-01-25T22:38:15.216865Z | setuptools (84.2.1) |

## E10: Legitimacy seam

Command: `node /home/alex/.codex/gsd-core/bin/gsd-tools.cjs query package-legitimacy check --ecosystem pypi uv nox django pydantic python-box django-tables2 django-filter typing-extensions django-crispy-forms crispy-bootstrap5 django-fsm-2 django-fsm-2-admin django-polymorphic django-ordered-model django-guardian`

Every result was SUS; none was SLOP. Every result reported weeklyDownloads=null. The seam's publishedAt values refer to the current release, not the package's original age. Report the signals as such; they do not prove compromise.

| Package | Verdict | Reasons | Repository reported by seam |
|---|---|---|---|
| uv | SUS | too-new, unknown-downloads | https://pypi.org/project/uv/ |
| nox | SUS | unknown-downloads, no-repository | not supplied |
| django | SUS | too-new, unknown-downloads | https://github.com/django/django |
| pydantic | SUS | too-new, unknown-downloads | https://github.com/pydantic/pydantic |
| python-box | SUS | too-new, unknown-downloads | https://github.com/cdgriffith/Box |
| django-tables2 | SUS | unknown-downloads | https://github.com/jieter/django-tables2/ |
| django-filter | SUS | unknown-downloads | https://github.com/carltongibson/django-filter/tree/main |
| typing-extensions | SUS | unknown-downloads, no-repository | not supplied |
| django-crispy-forms | SUS | unknown-downloads | https://github.com/django-crispy-forms/django-crispy-forms |
| crispy-bootstrap5 | SUS | unknown-downloads | https://github.com/django-crispy-forms/crispy-bootstrap5 |
| django-fsm-2 | SUS | unknown-downloads | http://github.com/django-commons/django-fsm-2 |
| django-fsm-2-admin | SUS | unknown-downloads | https://github.com/coral-li/django-fsm-2-admin |
| django-polymorphic | SUS | unknown-downloads | https://github.com/django-commons/django-polymorphic |
| django-ordered-model | SUS | unknown-downloads | http://github.com/django-ordered-model/django-ordered-model |
| django-guardian | SUS | unknown-downloads | https://github.com/django-guardian/django-guardian |

## Evidence limits

No full package suite, recorder-on pass, hosted CI run, complete retained manual session, or final timeout measurement was performed. No product, test, workflow, pyproject, CONTEXT, or STATE edits were made. Temporary environments and logs remained under /tmp. A cold installation success refutes a blanket Python 3.12 old-wheel/build-blocker claim for the tested Linux baseline.

