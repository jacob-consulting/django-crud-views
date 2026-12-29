---
phase: quick-261228-qtp
verified: 2026-12-28T21:13:40Z
status: human_needed
score: 7/8 issue criteria verified
human_verification:
  - test: Review the qualified ChatGPT Guardian result for the final acceptance criterion.
    expected: The generated views passed browser tests with locally supplied setup.
    why_human: The original Guardian setup was missing from both exports. All eight results are on the issue.
---

# Issue 477 verification

## Local results

| Check | Evidence |
| --- | --- |
| Page and navigation | The three sections appear in order. AI assistants follows Getting started and precedes Reference. All five raw skill URLs returned HTTP 200. |
| Exact text | In Chromium, each displayed prompt matched its source. All eight clicks opened isolated tabs. Locally intercepted requests contained exactly the trimmed prompt in `q`. All four clipboard values matched. |
| Encoded length | `encodeURIComponent` produced the lengths below on both builds. All are under 2,000. |
| Sending behavior | The signed-out warning precedes the first prompt and appears above each row of buttons. Each ChatGPT link references its warning through `aria-describedby`. Direct links to all four prompts passed at 320, 375 and 1,366 px. |
| Script and clipboard fallback | At 375 px with scripts disabled, all four blocks were selectable with intact text. With scripts enabled, denied and unavailable clipboard access both produced a manual copy instruction. |
| Builds and tests | Both strict builds and both pytest runs passed. Details follow below. |
| Entry points | Checked the README destination and the rendered home and development links. Each quick start changed by one linked sentence plus spacing. |

| Prompt | Encoded characters | Claude signed in | ChatGPT signed in |
| --- | ---: | --- | --- |
| Author | 1,582 | [Passed](#claude-basic-crud) | [Passed](#chatgpt-basic-crud) |
| Publisher and Book | 1,964 | [Passed](#claude-nested-crud) | [Passed](#chatgpt-nested-crud) |
| Document with django-guardian | 1,919 | [Passed](#claude-guardian) | [CRUD passed with local setup](#chatgpt-guardian) |
| Campaign workflow | 1,967 | [Passed](#claude-workflow) | [Passed with display issue](#chatgpt-workflow) |

- `mkdocs build --strict` passed with the project environment and a clean environment installed
  from `docs/requirements.txt`. Chromium checked both layouts at 1,280 and 375 px. The prompt text
  wraps without horizontal scrolling and the installation block has no prompt controls.
- After review, both strict builds, Chromium checks, `node --check docs/js/ai-prompts.js` and
  `git diff --check` passed. Django setup and imports passed in separate clean rc1 environments
  with the Guardian and workflow extras. The pytest results below are from the original implementation.
- `pytest tests/test1/test_readme_snippet.py -p no:cacheprovider -q` passed all six checks.
- `pytest tests -n auto` ran on eight workers with Python 3.12.3 and Django 6.1.2 in 440.94 seconds.
  22,642 passed and 29 skipped. Two warnings concerned unordered Campaign pagination and four concerned
  Django's upcoming `from_db` signature change.

## Signed-in acceptance

The maintainer confirmed that the responses labeled Codex came from chatgpt.com. Each response
reported reading or cited the linked pages. Fresh projects used the published rc1 package with
the Guardian extra for Document and the workflow extra for Campaign. Checks included
`python manage.py check` and Chromium CRUD tests. The [eight results](https://github.com/jacob-consulting/django-crud-views/issues/477#issuecomment-8164492652)
include the ChatGPT Guardian setup caveat.

### Claude Basic CRUD

**Passed on 2026-12-28.** Claude reported opening both references. Both supplied templates match
the quickstart exactly. The supplied Author model, settings, views, URL configurations and templates
ran unchanged with the published `django-crud-views==1.0.0rc1` on Python 3.13.15 / Django 6.0.11
and Python 3.12.3 / Django 6.1.4.

- Both projects migrated and passed `manage.py check`. Chromium listed the seed author, created a
  second author, opened the property grid from the ID link, edited the name and cleared the birth
  date. An unconfirmed delete kept the row. Confirming removed only the second author. SQLite checks
  verified each write.
- Anonymous requests redirected to login. The five pages returned 403 without the corresponding
  permission. The individual view, add, change and delete grants each opened the expected pages.
- An add-only user saved successfully and then got 403 on the list. Grant `view_author` as well for
  this redirect. The unordered list emitted `UnorderedObjectListWarning` on both versions.

### Claude nested CRUD

**Passed on 2026-12-28.** Claude reported reading all three references. The supplied Publisher and
Book code ran unchanged in fresh projects with the published `django-crud-views==1.0.0rc1` on
Python 3.13.15 / Django 6.0.11 and Python 3.12.3 / Django 6.1.4.

- Both projects migrated and passed `manage.py check`. Chromium exercised all ten pages and followed
  Books links from the publisher list, detail, update and delete pages. Each list showed only its own
  books. Creating, editing, cancelling a deletion and deleting a book returned to the scoped list.
- SQLite confirmed the URL supplied the publisher. A different publisher ID in either the create or
  update POST had no effect. A book under the wrong publisher returned 404 for detail, update and
  delete, including writes. The original rows stayed intact.
- Anonymous requests redirected to login. Book reads required `view_publisher`, and write forms and
  submissions required `change_publisher`, alongside the matching Book permission. Missing either
  permission returned 403.
- The delete preview showed the affected books to the fully authorized user. A user with only
  `delete_publisher` saw the count alone and could delete the publisher and its books through
  Django's cascade.
- With only `view_publisher`, the Books toolbar button disappeared but the table link remained
  visible and led to 403. The [unreleased change for #487](../../../CHANGELOG.md#breaking) covers
  this rc1 limitation. Both lists emitted `UnorderedObjectListWarning`.

### Claude Guardian

**Passed on 2026-12-28.** Claude cited all three references and included the Guardian extra with
`--pre`. The supplied code ran in fresh projects on Python 3.13.15 with Django 6.0.11 and 6.1.4,
`django-crud-views[guardian]==1.0.0rc1` and `django-guardian==3.5.4`. Both projects migrated
and passed `manage.py check`.

- Chromium created, listed, opened, edited and deleted a document. Two users saw separate lists.
  The detail template escaped markup in the body. Deletion required confirmation.
- Creation required model-level `add_document`. The creator received all four object grants.
  Submitting a different creator during creation or editing left the correct owner in place.
  Forcing the second grant to fail rolled back both the document and the first grant.
- Anonymous requests redirected to login. Model permissions alone gave ordinary users an empty
  list and 403 on existing documents. Direct and group grants worked. View, change and delete
  were independent, including for direct requests. Revoking the creator's grants removed access.
  Active superusers retained access.
- Confirmed deletion left four Guardian permission rows for the deleted document. In each scratch
  database, `python manage.py clean_orphan_obj_perms` removed exactly those four entries and
  preserved grants on existing documents.

### Claude workflow

**Passed on 2026-12-28.** Claude reported reading all three references and included the workflow
extra with `--pre`. The supplied Campaign project migrated and passed `manage.py check` on
Python 3.13.15 with Django 6.0.11 and 6.1.4, `django-crud-views[workflow]==1.0.0rc1` and
`django-fsm-2==4.3.0`.

- Chromium exercised CRUD and all seven transitions. The buttons matched the current state.
  Activation, pause, resume and completion worked without comments. Cancellation from new, active
  and paused rejected empty and whitespace-only comments, then accepted a reason.
- Each successful transition wrote exactly one audit row with the actor, timestamp, transition,
  old and new states and any comment. Invalid and repeated requests left state and history intact.
  Done and cancelled showed history without actions. Deleting a campaign preserved the audit rows.
- Ordinary create and update forms excluded state and ignored a submitted state. All six pages
  enforced the expected model permissions. A user with only `change_campaign` could transition
  directly, then received 403 on the list redirect because it requires `view_campaign`.

### ChatGPT Basic CRUD

**Passed on 2026-12-28.** ChatGPT reported reading both references.
The supplied code ran unchanged in fresh projects using the published `django-crud-views==1.0.0rc1`
on Python 3.13.15 / Django 6.0.11 and Python 3.12.3 / Django 6.1.4.

- Both projects passed `manage.py check` before and after migration. Chromium exercised the list,
  create, property-grid detail, update and delete pages. Breadcrumbs and success messages rendered.
  An unchecked confirmation prevented deletion. SQLite checks verified all three writes.
- Reader, Editor and Manager saw the expected buttons. Unauthorized requests returned 403 and
  anonymous requests redirected to login. With only the matching write permission, each write
  succeeded before the redirect to the list returned 403. The list requires `view_author`.
- Sorting by first name worked in both directions across 13 records on two pages. The default
  unordered queryset emitted `UnorderedObjectListWarning` on both versions.

### ChatGPT nested CRUD

**Passed on 2026-12-28.** ChatGPT reported reading all three references. Its unchanged code passed the same
[CRUD and permission checks](#claude-nested-crud) in two separate rc1 projects on Django 6.0.11 and 6.1.4.

- Both projects migrated and passed `manage.py check`. Chromium confirmed the breadcrumbs, scoped
  redirects and Books links on both publisher form pages. All ten pages worked. SQLite confirmed
  parent assignment, writes and cascading deletion. The permission and wrong-publisher checks passed.
- ChatGPT omitted the optional delete preview and added a book count to publisher detail. A user with
  only `view_publisher` could see that count even though the book list returned 403. The same rc1
  table link behavior and unordered pagination warnings appeared in both projects.

### ChatGPT Guardian

**Partially verified on 2026-12-28.** ChatGPT reported reading all three references. Both exports
omitted the install command, settings and template contents. The second also omitted database
initialization. Both sets of model, view and URL code ran unchanged in fresh projects on the
[Claude Guardian](#claude-guardian) versions. The missing setup was supplied locally.

- The first export used Claude's settings and templates with `CRUD_VIEWS_MANAGE_VIEWS_ENABLED = "no"`.
  Its `migrate` and `check` commands succeeded without creating the Document table. Running
  `makemigrations documents` followed by `migrate` created it.
- The second export added breadcrumbs, a title-based object label and Django's `LoginView`.
  Used Claude's settings and templates with `LOGIN_URL = "login"`, moved the detail template
  into the project template directory and supplied a login template. Generated the app migration
  before migrating. Both projects passed `manage.py check`. Chromium signed in a non-staff user,
  opened detail through the row action and exercised create, update and confirmed deletion.
- Both exports passed the object permission, ownership, revocation and rollback checks. The second
  export's direct and group sharing examples worked. Deactivating a user blocked subsequent reads
  and writes. Both lists emitted `UnorderedObjectListWarning`. Guardian's cleanup command removed
  the four orphaned grants after each deletion.

### ChatGPT workflow

**Functional checks passed on 2026-12-28.** The Markdown adaptation reported reading all three
references and included the workflow extra with `--pre`. The supplied project passed the same
[workflow checks](#claude-workflow) on both Django versions, including audit retention after
deletion. The `run_transition` example and both history accessors also worked.

- The supplied layout left all six page headings empty and omitted the workflow description.
  In a separate template override, restoring `{% cv_header %}` and `{% cv_paragraph %}` inside
  their respective blocks fixed both issues on both versions. The functional checks used the
  original layout.
