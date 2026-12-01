# Deferred Items

- **Plan 01, 2026-12-01 — existing optional WINDOWS ledger mismatch:** `gsd-tools windows append` refuses the existing table header/separator because it disagrees with its fenced JSON source (no data-row mismatch). The attempt to record the resolved local hook setup adjustment made no change. Repairing this cross-phase ledger is outside the product/app-move task; no product check is blocked.

- **Plan 04, 2026-12-01 — existing Campaign pagination warning:** the catalogue's all-feature rendering test emits Django's `UnorderedObjectListWarning` for the workflow Campaign queryset. All 29 selected tests and 26 subtests pass. This pre-existing workflow ordering issue is outside the Experimental catalogue/guide changes.
