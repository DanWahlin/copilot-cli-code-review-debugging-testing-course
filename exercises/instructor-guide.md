# Instructor demo guide

Shelfmark deliberately contains defects. The exercises use fictional data and
local files. Do not use the training fixture as application code.

## Course sequence

This repository provides the following Git tags:

| Tag | State |
|---|---|
| `m1-start` | Initial app: validation, case-sensitive search, and remove-message defects |
| `m2-start` | Module 1 validation fix; search and remove defects remain |
| `m3-start` | Search fixed, tests expanded, and command dispatch refactored |
| `m4-start` | Same app as Module 3; ready for the issue and pull request |
| `m4-finish` | Example fix and regression test for the missing-title issue |

Use an isolated Git worktree for each recording. For example, from the
repository root:

```shell
git worktree add -b demo-m2 ../shelfmark-m2 m2-start
cd ../shelfmark-m2
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[test]'
python -m pytest
```

Use a new branch name and directory for each worktree.

## Module 1: review and critique

From `m1-start`, open Copilot in the repository root. Ask for a focused review of
`@books.py`, then a severity-ranked review of `@books.py` and `@book_app.py`.
Ask it to check blank titles, authors, and invalid years. Decide which findings
to act on. Make a small validation change, stage it, and run `/review`. Follow
up with `/review Focus on security implications of invalid input`.

Ask `/rubber-duck` to critique the validation plan or implementation. Discuss
its blocking and non-blocking findings, but do not assume any particular
finding will appear. The main agent or a human decides how to respond.

## Module 2: debug, test, refactor

From `m2-start`, run:

```shell
python book_app.py search Northbound
python book_app.py search northbound
```

The first search returns two books; the lowercase search returns none. Ask
Copilot to trace `@book_app.py` into `@books.py` and fix the case-sensitive
comparison. Verify both commands again.

Generate pytest tests for the fix and for command dispatch in `book_app.py`.
Include matching and nonmatching searches, empty collections, corrupt data,
and command error handling. Run the tests before replacing the `if`/`elif`
command selection with a dispatch table. Run them again after the refactor.
Stop and investigate any failure.

## Module 3: team standards and security

From `m3-start`, use `/agent` to select `standards-reviewer` and ask it to
review the app. Alternatively, ask Copilot to use `/quality-checklist`. Compare
its findings against the actual code and tests.

For `/security-review`, use a disposable worktree and stage the supplied
training fixture. It reads a user-supplied path beneath `exports` without
checking whether the path stays there.

```shell
cp exercises/import_preview.py.txt import_preview.py
git add -f import_preview.py
git diff --cached -- import_preview.py
```

Run `/security-review` in Copilot. Inspect the findings and suggested
remediation; findings are not guaranteed. Do not run this fixture against real
files or commit it as application code. It contains no credentials.

## Module 4: issue and PR

From `m4-start`, the `remove` command reports success even for a missing title.
Find the issue based on `remove-issue.md` and use its actual number. A fork
does not copy issues, so enable issues on your fork and create your own issue
from that file if you want to practice in your own repository.

Ask Copilot to inspect the issue, fix the behavior, and add tests for found and
missing titles. Run pytest and `/review`. Ask for a conventional commit message,
inspect the resulting diff, and commit only the intended files.

Use a branch in your source repository and `/pr create` or ask Copilot
to open a PR. Include `Closes #<actual-number>` after confirming the number.
Review the PR and CI status before taking any further action. PR creation
pushes commits; do not merge without approval.

## Demo safety

- Use worktrees and temporary data files so each demo starts from a known state.
- Never put a real secret into a training file or an MCP configuration.
- Inspect generated changes and run the relevant tests before committing.
- Do not assume agent findings or GitHub issue numbers are deterministic.
