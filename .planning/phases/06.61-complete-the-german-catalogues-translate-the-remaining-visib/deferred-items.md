# Deferred items

- Plan 02 observed a pre-existing pytest collection-order limitation: selecting
  `tests/test1/od/test_layout_packs.py` as an initial path loads its nested conftest
  before `tests/test1/conftest.py::pytest_configure` configures Django. Importing
  the object-detail tags then raises `ImproperlyConfigured: USE_I18N`.
  No unrelated fixture code was changed. The identical three planned modules ran
  successfully with `pytest tests/test1 -k 'test_layout_packs or test_data_prefix or test_heading_level' -n 4 -q`
  (192 passed). This does not leave any planned tests unrun.
