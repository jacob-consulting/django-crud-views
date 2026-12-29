---
phase: quick-261228-qtp
plan: "01"
type: execute
wave: 1
depends_on: []
files_modified:
  - docs/ai.md
  - docs/.pages
  - docs/js/ai-prompts.js
  - mkdocs.yml
  - README.md
  - docs/index.md
  - docs/development/index.md
  - CHANGELOG.md
autonomous: true
requirements: ["#477"]
must_haves:
  truths:
    - Readers can find installation instructions, five requests and four complete prompts in that order.
    - The signed-out ChatGPT warning precedes every prompt. The page explains web access, main and link limitations.
    - Each prompt stays selectable without scripts and encodes to fewer than 2000 characters.
    - Claude, ChatGPT and Copy all receive the same trimmed visible text for each prompt.
    - The strict docs build, executable README example and full pytest suite pass.
  artifacts:
    - path: docs/ai.md
      provides: AI assistants guide and four prompts
    - path: docs/js/ai-prompts.js
      provides: Two new-tab links and clipboard support for each marked block
  key_links:
    - from: docs/.pages
      to: docs/ai.md
      via: top-level navigation after getting_started
    - from: mkdocs.yml
      to: docs/js/ai-prompts.js
      via: extra_javascript
    - from: docs/js/ai-prompts.js
      to: docs/ai.md
      via: ai-prompt fence class
    - from: README.md
      to: docs/ai.md
      via: hosted docs link
    - from: docs/index.md
      to: docs/ai.md
      via: relative link
    - from: docs/development/index.md
      to: docs/ai.md
      via: relative link
---

<objective>
Help a Django developer install the skill or try a complete prompt from issue #477.
Keep the change within documentation and its browser assets.
</objective>

<threat_model>
ASVS level 1, high severity blocks release. Use fixed provider URLs, encode the visible text as one
query parameter, and isolate new tabs. Clipboard writes require a click. Warn about immediate sends
before the first link and keep the sample text readable when scripts or clipboard access fail.
</threat_model>

<tasks>
<task type="tracer">
  <name>Publish the AI assistants page and its prompt controls</name>
  <files>docs/ai.md, docs/.pages, docs/js/ai-prompts.js, mkdocs.yml</files>
  <action>Follow #477 for plugin setup, example requests, behavior note, four tasks and sample models,
  complete raw URLs and limitations. Add the page after getting_started and enhance only its marked
  text fences using the existing theme. Keep checks for the encoded length outside the script.</action>
  <verify>
    <automated>mkdocs build --strict</automated>
    In Chromium compare each rendered block to its Markdown and both decoded destinations to its
    trimmed text. Check the length, clipboard success and refusal, no-script selection, small screens
    and an unmarked page. Verify the signed-out note appears before the prompts.
  </verify>
  <done>Four visible prompts, eight correct destinations and four copy actions meet #477.</done>
</task>
<task type="auto">
  <name>Link the guide and announce it under Unreleased</name>
  <files>README.md, docs/index.md, docs/development/index.md, CHANGELOG.md</files>
  <action>Add one link below each quick start, replace the development skill description with a
  pointer, and add one documentation entry. Preserve the tagline, examples and feature lists.</action>
  <verify>
    <automated>mkdocs build --strict</automated>
    <automated>pytest tests/test1/test_readme_snippet.py</automated>
    <automated>pytest tests -n auto</automated>
    Check the three destinations and surrounding diff. Run all four prompts on each signed-in service
    if available and exercise each generated rc1 project. Otherwise record that maintainer check as open.
  </verify>
  <done>Readers can reach the guide from all three entry points. Report local checks separately from
  signed-in service results and keep the report local.</done>
</task>
</tasks>
