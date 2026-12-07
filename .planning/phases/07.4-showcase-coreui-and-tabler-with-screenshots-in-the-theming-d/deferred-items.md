## Deferred Items

- Existing example-wide gettext extraction drift outside the Theming showcase.
  status: open
  **Found during:** Plan 07.4-02 Task 3, actual `task examples:msg-make` on 2026-12-07.
  **Evidence:** GNU extraction exposed 103 unrelated untranslated/fuzzy entries across conditional,
  formsets, library, navbar_demo, project and queryset_conditional. The stored prior catalogue did not
  include those entries; this is pre-existing source/catalogue drift, not introduced showcase copy.
  **Disposition:** Preserve unrelated prior entries and translations; adopt the actual generated theming
  entries/history and the moved Main navigation source reference only. Final affected integration passes
  129 tests, including no-empty/fuzzy and compiled-MO guards. Full extraction freshness is not claimed.
  A separate example-catalogue reconciliation must account for tests that intentionally retain the shared
  upstream developer-account banner's English wording. No package extraction or shared banner change was made.
