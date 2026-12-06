# Instructor demo guide

BookApp deliberately contains defects. The exercises use fictional data and
local files. Do not use the training fixture as application code.

## Course sequence

This repository provides the following Git tags:

| Tag | State |
|---|---|
| `m1-start` | Initial app: validation, author sort crash, case-sensitive search, and remove-message defects |
| `m2-start` | Module 1 validation fix; sort, search, and remove defects remain |
| `m3-start` | Sort and search fixed, tests expanded, and book action dispatch refactored |
| `m4-start` | Same app as Module 3; ready for the issue and pull request |
| `m4-finish` | Example fix and regression test for the missing-title issue |

Use an isolated Git worktree for each recording. For example, from the
repository root:

```shell
git worktree add -b demo-m2 ../bookapp-m2 m2-start
cd ../bookapp-m2
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[test]'
python -m pytest
WORK_DIR="$(mktemp -d)"
cp data.json "$WORK_DIR/books.json"
BOOKAPP_DATA="$WORK_DIR/books.json" python book_app.py
```

Open `http://127.0.0.1:8000` in a browser. Use another terminal in the
worktree for Copilot CLI and tests. Use a new branch name, directory, and data
copy for each worktree.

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

From `m2-start`, select **Author** in **Sort by**. The browser shows
`Internal Server Error`, and the server terminal shows a `KeyError: 'author'`
traceback. Paste the traceback into Copilot with `@book_app.py`,
`@books.py`, and `@templates/index.html`. Ask it to find the root cause and
fix the sort. Verify every sort option in the browser.

Next, search for `Northbound` in the web app, then search for `northbound`.
The first search returns two books; the lowercase search returns none. This
defect has no error, so describe the expected and actual results. Ask Copilot
to trace `@book_app.py` into `@books.py` and fix the case-sensitive
comparison. Verify both searches again in the browser.

Generate pytest tests for the fixes and for book action handling in
`book_app.py`. Include every sort option and an unknown sort value, matching
and nonmatching searches, empty collections, corrupt data, and action error
handling. Run the tests before replacing the
`if`/`elif` action selection with a dispatch table. Run them again after the
refactor. Stop and investigate any failure.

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

From `m4-start`, open the collection in two browser tabs. Remove the same book
in the first tab, then remove it from the still-open second tab. The app
reports success again even though the book is no longer there. Ask Copilot CLI
to create a GitHub issue for this bug (`remove-issue.md` is a sample issue
text). Read the issue title and text before you approve the action, then use
the actual issue number. A fork does not copy issues, so enable issues on your
fork if you want to practice in your own repository.

Ask Copilot to inspect the issue, fix the behavior, and add tests for found and
missing titles. The app should show a clear message when the book is missing
instead of reporting success. Run pytest and `/review`. Ask for a conventional
commit message, inspect the resulting diff, and commit only the intended files.

Use a branch in your source repository and `/pr create` or ask Copilot
to open a PR. Include `Closes #<actual-number>` after confirming the number.
Review the PR and CI status before taking any further action. PR creation
pushes commits; do not merge without approval.

## Demo safety

- Use worktrees and temporary data files so each demo starts from a known state.
- Never put a real secret into a training file or an MCP configuration.
- Inspect generated changes and run the relevant tests before committing.
- Do not assume agent findings or GitHub issue numbers are deterministic.
