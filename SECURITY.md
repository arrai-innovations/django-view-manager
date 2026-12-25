# Security Policy

## Reporting a vulnerability

Do not report a security vulnerability in a public issue or pull request.

Report it privately through GitHub instead:

1. Open the
   [new advisory form](https://github.com/arrai-innovations/django-view-manager/security/advisories/new).
2. Describe the problem and the version or commit that it affects.
3. Include the steps to reproduce it and the impact you expect.

Only the maintainers can read the report. We discuss the fix with you in the
advisory's private thread. We credit you in the advisory unless you ask us not
to.

Please give us time to release a fix before you disclose the problem publicly.

## Supported versions

We fix security problems in the latest release. We do not backport fixes to
older releases.

## Scope

In scope:

- The `django-view-manager` package that we publish to PyPI.
- The migrations and SQL files that `makeviewmigration` generates.

Out of scope:

- The SQL that a project writes in its own view files.
- A vulnerability in Django or another dependency. Report it to that project.
  Tell us too if django-view-manager makes it exploitable.
