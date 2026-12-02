## Deferred Items

- The existing Vitest configuration emits Vite's advisory about ESM syntax in CommonJS `vitest.config.js` with the future native config loader. Plan 02's required JavaScript run passes all 20 tests. Configuration-loader modernization is outside this plan's file ownership; no configuration or warning suppression was changed.
  status: open

- Plan 11 catalogue checks emit five existing Django UnorderedObjectListWarning warnings for the unchanged workflow Campaign queryset when visiting all feature pages. The exact focused run passes 100 tests and 94 subtests. Workflow ordering is outside this plan's ownership; no queryset, test assertion or warning suppression was changed.
  status: open
