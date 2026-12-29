# AI assistants for Django CRUD Views

## Findings

[Issue #477](https://github.com/jacob-consulting/django-crud-views/issues/477) specifies the four tasks,
sample models and chat destinations. The [skills README](https://github.com/jacob-consulting/skills#readme)
confirms the commands and session restart. Its official directory listing is pending, so refer readers
there for availability. The plugin metadata reports `1.0.0-rc.1`. All five raw Markdown URLs on
`main` returned HTTP 200 on 2026-12-28.

## Implementation

- With the project's PyMdown Extensions 12.3, a text fence with the extra class `ai-prompt` produces
  a wrapper with that class around `pre > code`. A lone class inside braces becomes the language.
  Use an explicit text language and keep each action row outside the wrapper.
- The Read the Docs theme loads extra scripts after the article. Its `btn btn-neutral` classes work
  on links and buttons. A short script can enhance only marked fences without a build hook or dependency.
  Use each wrapper's trimmed text for all three actions. Show a manual copy instruction if the browser
  cannot write to the clipboard.
- The README uses hosted documentation URLs. MkDocs pages use relative Markdown links. The snippet test
  extracts the first Python fence under “This is all you write”. Keep both examples intact.

## Verification

The supplied prompts encode to 1,582, 1,964, 1,811 and 1,859 characters. Check the browser output
against the source and verify clipboard behavior and no-script access. The mobile limit applies before
merging and requires no runtime logic. Both provider sites presented browser verification pages here.
The issue reserves the eight signed-in runs and fresh rc1 app checks for the maintainer in that case.
