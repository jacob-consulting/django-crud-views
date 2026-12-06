---
phase: 07
status: fixed
reported: 2026-12-06
pr: 464
---

# PR 464 — Missing filter helper across crispy-forms versions

The Python 3.12 job at core `a1493e9f` failed three cases of
`test_stable_filter_context_and_independent_get_form` (without a helper, in pinned/expanded/collapsed
states) during the Django 4.2 session. It reported **3 failed, 21,853 passed, 43 skipped**.
The Python 3.13 matrix job was cancelled by fail-fast; 3.14 and 3.15 passed. Docs, lint, JavaScript,
README examples and both advisory downstream jobs passed. The latter use companion default branches,
not the separately published public-icon follow-up PRs.

[Failed job](https://github.com/jacob-consulting/django-crud-views/actions/runs/47626770616/job/146009916437).

## Cause and bounded correction

The test and reference assumed that a missing explicit crispy helper always leaves the stock GET
wrapper empty. Actual crispy-forms 2.5 (compatible with Django 4.2) propagates `VariableDoesNotExist`;
2.7 (requiring Django >=5.2) catches it and returns `string_if_invalid`. Both installed implementations
were inspected, and the original six-case selection reproduced **3 failed / 3 passed** locally.

The test now accepts only the known missing-`helper` exception or the existing empty-field result for
this unsupported stock-rendering input. Every assertion for the supported stock/helper path and the
helper-free native override remains active: GET ownership, field values, no nested forms or page CSRF,
panel state and both override context probes. No skip/xfail or broad exception handler was added.
The reference states the compatible-helper requirement and the two dependency-specific failure outcomes.
No runtime code, dependency floor or template changed.

## Validation

Prepared Python 3.12 runtimes, bound to this checkout with `PYTHONPATH="$PWD/src"`, ran the complete
`test_base_template_docs.py` and `test_stability_doc.py` files with two workers, both with request recording
off and on:

| Django | crispy-forms | Recorder off | Recorder on |
| --- | --- | --- | --- |
| 4.2.30 | 2.5 | 394 passed | 394 passed |
| 5.2.20 | 2.7 | 394 passed | 394 passed |
| 6.0.11 | 2.7 | 394 passed | 394 passed |
| 6.1.2 | 2.7 | 394 passed | 394 passed |

Django 4.2 reports six existing native-form default-template deprecation warnings per run; newer series
report none. Strict MkDocs passes in 1.56 seconds. Changed-file Ruff check/format and whitespace checks pass.
No package was installed or upgraded. Logs: `/tmp/cv-phase07-pr464-filter-red.log`,
`/tmp/cv-phase07-pr464-django*-recorder*.log`, `/tmp/cv-phase07-pr464-fix-docs.log`.
The hosted full matrix must rerun on the corrective commit; these focused results do not replace it.
