# Contributing to django-view-manager

The maintainers write most changes to django-view-manager. We welcome outside
pull requests from people who use the package in their own projects and need a
fix or a feature in it.

## Who can contribute

- Work on an issue that has the `good first issue` or `help wanted` label, or
  on a problem that you found while using django-view-manager in your own
  project. The maintainers handle all other issues, and they may close a pull
  request for one of them without review.
- When no issue describes your problem, open one before you write code.
  Describe what your project needs and what django-view-manager does instead.
  Wait for a maintainer to agree on an approach.
- Do not ask a maintainer to assign an issue to you. Ask questions about the
  work in the issue, and open a pull request when the change is ready.
- A pull request must complete the steps in [Make a change](#make-a-change).
  The maintainers may close a pull request that does not.

Report a security problem privately, as [SECURITY.md](SECURITY.md) describes.
Do not describe it in a public issue, pull request, or commit message.

## Make a change

The test suite needs Linux or macOS. On Windows, use WSL, because the tests
expect paths with forward slashes.

1. Fork and clone the repository. Create a virtual environment, then install
   the requirements for one of the supported Django versions:

   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   pip install -r test_requirements_django_5.2.txt
   ```

2. Install [pre-commit](https://pre-commit.com/#install) and both of its hooks.
   The first hook checks files, and the second checks commit messages. The
   hooks need Python 3.12.

   ```bash
   pre-commit install --hook-type pre-commit --hook-type commit-msg
   ```

3. Run the tests to confirm that they pass before you change anything:

   ```bash
   python manage.py test
   ```

   The tests write migrations and SQL files under `tests/`, and remove them at
   the end. Run one copy of the suite at a time.

4. Write a test that fails without your change. Each app under `tests/` covers
   a different starting state, and its tests are in `tests/<app>/tests.py`.
5. Make the change until the tests pass. Update the README when the change
   affects how someone uses the command.
6. Stage your changes, then run the hooks on them. When a hook changes a file,
   stage that file and run the hooks again.

   ```bash
   pre-commit run
   ```

7. Commit, then open the pull request. In the description, explain the problem
   and the result. List the Python and Django versions that you tested, because
   CI does not run on pull requests from forks.

## Pull request titles and commit messages

Write pull request titles and commit messages in the Conventional Commit
format:

```text
<type>(<optional-scope>): <outcome>
```

The allowed types are:

```text
build, ci, chore, content, docs, feat, fix, perf, refactor, remove, revert, style, test, wip
```

Start the outcome with a lowercase verb, and describe the concrete result. Do
not end it with a period. A pull request title should account for the whole
branch.

Examples:

- `fix: locate generated view SQL relative to the migration file`
- `test: tolerate argparse choice formatting in invalid table test`

An issue title describes the outcome too, but it has no type prefix.
