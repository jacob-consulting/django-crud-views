# Phase 06.67 deferred observations

These are pre-existing, out-of-scope conditions observed in the full Python run on Python 3.12.3 /
Django 6.1.2. No runtime source, skip directive or warning filter was changed for this documentation plan.

- 28 `tests/test1/test_i18n_guard.py` cases require `CV_I18N_REAL=1` and the separate real-checkout/gettext
  workflow. They remain skipped in this ordinary full-suite invocation; no gettext acceptance is claimed.
- `tests/test1/test_access_trace_user_fields.py:51` skips the UUID-username/integer-PK collision case
  because those values cannot collide. This is an intentional inapplicable parameter case.
- Two `test_campaign_list_sort_by_state` cases in `tests/test1/test_workflow.py` emit
  `UnorderedObjectListWarning` for Campaign pagination.
- Four `test_delete_collection_loader_error_propagates_unchanged` cases in `tests/test1/test_delete.py`
  emit `RemovedInDjango2028Warning` because the Book fixture's `from_db` override lacks `fetch_mode`.

Evidence: `/tmp/cv-0667-full-pytest-final.log` (21,445 passed, 29 skipped, six warnings) and
`/tmp/cv-0667-skip-provenance.log` (bounded skip-reason confirmation: 28 passed, 29 skipped).
The human readability check passed explicitly on 2026-12-05 in `06.67-UAT.md`, closing WINDOWS entry 70
(original phase-branch entry 66). The actual 06.66 guard integration obligation is now resolved after
merging PR #459 and removing the migration CardAction exemption; WINDOWS entry 71 (original 67) is closed.
See `06.67-INTEGRATION.md`. Existing skipped-test entries remain open as 72/73 (original 68/69).
