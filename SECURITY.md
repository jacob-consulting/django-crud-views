# Security Policy

## Supported Versions

During the release-candidate (rc) period, `django-crud-views` provides security
fixes for 0.30.x and the latest 1.0.0 pre-release. Please upgrade to the latest
release in a supported series before reporting a problem.

| Version                  | Supported          |
| ------------------------ | ------------------ |
| 0.30.x                   | :white_check_mark: |
| Latest 1.0.0 pre-release  | :white_check_mark: |
| < 0.30                   | :x:                |

## Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

Report a vulnerability privately using GitHub's
[private vulnerability reporting](https://github.com/jacob-consulting/django-crud-views/security/advisories/new)
(the "Report a vulnerability" button on the repository's **Security** tab).

If you cannot use GitHub's private reporting, email
**alexander.jacob@jacob-consulting.de** instead.

Please include, as far as you can:

- a description of the vulnerability and its impact,
- the affected version(s) and, if relevant, which app (`crud_views`,
  `crud_views_object_detail`, `crud_views_workflow`, `crud_views_polymorphic`,
  `crud_views_guardian`, `crud_views_experimental`),
- steps to reproduce or a proof of concept.

We aim to acknowledge reports within a few business days and will keep you
informed as we work on a fix. Once a fix is released, we are happy to credit
reporters who wish to be named.
