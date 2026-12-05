## Deferred Items

- The pre-existing STATE milestone `v1.0` has no corresponding milestone heading in ROADMAP, so `state.update-progress` declines to recalculate overall progress.
  status: open
  **Found during:** Plan 06.62-01 tracking updates, after its summary commit.
  **Impact:** Roadmap plan progress and the state plan pointer/counts update successfully; the overall progress handler leaves its display unchanged. Bounded current-plan display values were aligned from SDK results without changing historical milestone structure.
  **Scope:** Existing planning metadata mismatch; implementation and all prescribed task checks pass. Resolve centrally rather than rewriting milestone structure inside this plan.

- The example workflow Campaign queryset emits six existing `UnorderedObjectListWarning` warnings during the full example suite.
  status: open
  **Found during:** Plan 06.62-03 final verification (879 passed, 350 subtests passed; no failures).
  **Affected tests:** `project/tests.py` cases `HomePageTest.test_every_feature_landing_page_renders`, `ExampleAboutTest.test_every_feature_page_shows_about`, `BreadcrumbAdoptionTest.test_every_feature_landing_page_shows_breadcrumb`, `DocRefsPanelTest.test_every_feature_page_lists_its_doc_refs`, `NavGroupsTest.test_feature_page_marks_its_group_active`, and `workflow/tests.py::CampaignWorkflowTest::test_list_renders_with_snippets`.
  **Scope:** The warning concerns pagination of an unordered workflow Campaign queryset. This phase did not change `examples/bootstrap5/workflow/models.py` or `examples/bootstrap5/workflow/views.py`; correcting their ordering is outside the public-import/stability-policy task.
