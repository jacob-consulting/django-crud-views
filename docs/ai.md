# AI assistants

<style>
/* Wrap long URLs on narrow screens while preserving the sample models' indentation. */
.rst-content .ai-prompt pre code,
.rst-content pre code.ai-prompt {
    white-space: pre-wrap;
    overflow-wrap: anywhere;
    line-height: 1.5;
}
</style>

Use the `django-crud-views` skill in Claude Code to work with your project's models and views.
To try an example without installing the skill, skip to the [ready-made prompts](#ready-made-prompts).

## Install the skill

Run these commands in Claude Code. The last command adds support for the optional widget apps.

```text
/plugin marketplace add jacob-consulting/skills
/plugin install django-crud-views@jacob-consulting
/plugin install django-crud-views-extensions@jacob-consulting   # optional: the widget apps
```

Start a **new Claude Code session** after installation. The plugin version follows the package version.
For example, plugin `1.0.0-rc.1` matches `django-crud-views` `1.0.0rc1`.

See the [skills README](https://github.com/jacob-consulting/skills#readme) for updates and the status
of installation through the official plugin directory.

## Example requests

With the skill installed, open your project in Claude Code and try one of these requests.

- Add list, detail, create, update and delete views for my `Invoice` model, with a filterable table.
- Make `InvoiceLine` a child of `Invoice` so its pages live under the invoice.
- The delete button is missing for this user on the invoice list. Find out why.
- `manage.py check` reports `viewset.W280`. What does it mean and how do I fix it?
- Upgrade this project from django-crud-views 0.30 to 1.0.

## Ready-made prompts

Each prompt includes a sample model and links to the skill pages the assistant needs.

!!! note
    Claude fills in the prompt and waits for you to send it. ChatGPT does the same when you are signed in.
    **If you are signed out, ChatGPT sends the prompt immediately.** To use your own model, copy the prompt
    and edit it before sending.

### Basic CRUD for one model

```text { .ai-prompt }
I am building a Django app with django-crud-views, a package that groups CRUD class-based views into ViewSets. What you remember about this package is probably outdated, so do not rely on it.

Before writing any code, open and read these pages, and use only the API they describe:
https://raw.githubusercontent.com/jacob-consulting/skills/main/plugins/django-crud-views/skills/django-crud-views/SKILL.md
https://raw.githubusercontent.com/jacob-consulting/skills/main/plugins/django-crud-views/skills/django-crud-views/references/quickstart.md

If you cannot open them, tell me and stop instead of guessing.

Task: Write list, detail, create, update and delete views for the model below, each requiring the matching Django model permission. Use a django-tables2 table for the list and the property-grid detail view.

class Author(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    born = models.DateField(null=True, blank=True)

Give me the complete views.py and urls.py, the INSTALLED_APPS and settings entries the pages require, and any templates I must supply. End with a short list of points you were unsure about.
```

### Nested parent and child ViewSets

```text { .ai-prompt }
I am building a Django app with django-crud-views, a package that groups CRUD class-based views into ViewSets. What you remember about this package is probably outdated, so do not rely on it.

Before writing any code, open and read these pages, and use only the API they describe:
https://raw.githubusercontent.com/jacob-consulting/skills/main/plugins/django-crud-views/skills/django-crud-views/SKILL.md
https://raw.githubusercontent.com/jacob-consulting/skills/main/plugins/django-crud-views/skills/django-crud-views/references/quickstart.md
https://raw.githubusercontent.com/jacob-consulting/skills/main/plugins/django-crud-views/skills/django-crud-views/references/actions-and-buttons.md

If you cannot open them, tell me and stop instead of guessing.

Task: Write full CRUD views for both models below. Book is a child of Publisher: its URLs sit under the publisher, its list shows only that publisher's books, a new book gets its publisher set automatically, and the publisher pages link to the book list.

class Publisher(models.Model):
    name = models.CharField(max_length=200)

class Book(models.Model):
    publisher = models.ForeignKey(Publisher, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=8, decimal_places=2)

Give me the complete views.py and urls.py, the INSTALLED_APPS and settings entries the pages require, and any templates I must supply. End with a short list of points you were unsure about.
```

### Per-object permissions with django-guardian

```text { .ai-prompt }
I am building a Django app with django-crud-views, a package that groups CRUD class-based views into ViewSets. What you remember about this package is probably outdated, so do not rely on it.

Before writing any code, open and read these pages, and use only the API they describe:
https://raw.githubusercontent.com/jacob-consulting/skills/main/plugins/django-crud-views/skills/django-crud-views/SKILL.md
https://raw.githubusercontent.com/jacob-consulting/skills/main/plugins/django-crud-views/skills/django-crud-views/references/quickstart.md
https://raw.githubusercontent.com/jacob-consulting/skills/main/plugins/django-crud-views/skills/django-crud-views/references/guardian.md

If you cannot open them, tell me and stop instead of guessing.

Task: Write full CRUD views for the model below using django-guardian per-object permissions: a user lists, opens, edits and deletes only the documents they hold an object permission for. The creator of a document gets all object permissions on it.

class Document(models.Model):
    title = models.CharField(max_length=200)
    body = models.TextField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)

Include the pip install command for django-crud-views[guardian] matching SKILL.md.

Give me the complete views.py and urls.py, the INSTALLED_APPS and settings entries the pages require, and any templates I must supply. End with a short list of points you were unsure about.
```

### State machine workflow

```text { .ai-prompt }
I am building a Django app with django-crud-views, a package that groups CRUD class-based views into ViewSets. What you remember about this package is probably outdated, so do not rely on it.

Before writing any code, open and read these pages, and use only the API they describe:
https://raw.githubusercontent.com/jacob-consulting/skills/main/plugins/django-crud-views/skills/django-crud-views/SKILL.md
https://raw.githubusercontent.com/jacob-consulting/skills/main/plugins/django-crud-views/skills/django-crud-views/references/quickstart.md
https://raw.githubusercontent.com/jacob-consulting/skills/main/plugins/django-crud-views/skills/django-crud-views/references/workflow.md

If you cannot open them, tell me and stop instead of guessing.

Task: Write the model and full CRUD views for a Campaign with the states new, active, paused, done and cancelled. Add a workflow page that offers the allowed transitions as actions, asks for a comment on cancel, and keeps an audit history of transitions.

class Campaign(models.Model):
    name = models.CharField(max_length=200)
    budget = models.DecimalField(max_digits=10, decimal_places=2)
    # add the state field and transitions as the pages describe

Include the pip install command for django-crud-views[workflow] matching SKILL.md.

Give me the complete views.py and urls.py, the INSTALLED_APPS and settings entries the pages require, and any templates I must supply. End with a short list of points you were unsure about.
```

### Limits

- Use a chat with web access. The prompts read the skill from `main`, which tracks the current release.
- Only Claude and ChatGPT were tested. Neither provider documents these web links, so their behavior
  can change. If a prompt gets lost during sign-in or the chat opens empty, use **Copy** and paste it
  into the chat.
- For tasks beyond these examples, [install the skill](#install-the-skill).
