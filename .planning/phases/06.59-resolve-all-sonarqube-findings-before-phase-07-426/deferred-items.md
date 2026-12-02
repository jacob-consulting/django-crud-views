## Deferred Items

- The existing Vitest configuration emits Vite's advisory about ESM syntax in CommonJS `vitest.config.js` with the future native config loader. Plan 02's required JavaScript run passes all 20 tests. Configuration-loader modernization is outside this plan's file ownership; no configuration or warning suppression was changed.
  status: open

- Plan 12 prerequisite inspection found older `formsets/views.py` occurrence line numbers in the example German catalogue that do not point to the current literal calls (for example Questions references line 87; current calls are at 100 and 145). This predates plan 11's shifts and the demonstrated Experimental assertion failure. The bounded repair corrects only plan-11-shifted feature-group/object-detail references; no formset scenario, catalogue text, compiled translation or assertion was changed. Broader catalogue occurrence refresh remains separate work.
  status: open

- Plan 11 catalogue checks emit five existing Django UnorderedObjectListWarning warnings for the unchanged workflow Campaign queryset when visiting all feature pages. The exact focused run passes 100 tests and 94 subtests. Workflow ordering is outside this plan's ownership; no queryset, test assertion or warning suppression was changed.
  status: open
