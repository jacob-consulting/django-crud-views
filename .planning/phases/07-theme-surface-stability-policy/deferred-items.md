## Deferred Items

- Companion hosted tests require the Phase 07 core helper before these PRs can merge.
  status: open
  **Evidence:** [Tabler Tests](https://github.com/jacob-consulting/django-crud-views-tabler/actions/runs/47574547396)
  and [CoreUI Tests](https://github.com/jacob-consulting/django-crud-views-coreui/actions/runs/47574557935)
  failed all four Python jobs after installing core `@main`, with `ImportError` for `get_icon_renderer`.
  Both docs/lint checks passed; exact-head local package suites against core `f641496e` passed separately.
  **Next:** Integrate the required core helper, then rerun ordinary companion CI before merge.
  Neither Tests workflow exposes a hosted core-source override or manual test dispatch. Changing workflows,
  dependency floors, merging or releasing is outside the approved plan-04 publication scope.
