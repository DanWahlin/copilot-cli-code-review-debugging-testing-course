# Shelfmark: Copilot CLI course app

Shelfmark is a Python terminal app for the course **GitHub Copilot CLI: Code
Review, Debugging, and Testing**. Use it to practice reviewing changes, tracing
bugs, writing tests, and working with issues and pull requests. The app stores
a book collection in JSON and uses fictional titles and authors.

> **Training project:** The starting version contains deliberate defects.
> Use it for the exercises, not for production.

## Get started

Clone the repository and create a virtual environment. Python 3.9 or later is
required.

```shell
git clone https://github.com/DanWahlin/copilot-cli-code-review-debugging-testing-course.git
cd copilot-cli-code-review-debugging-testing-course
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[test]'
python book_app.py
python book_app.py list
python book_app.py search Northbound
python -m pytest
```

On Windows, activate the environment with `.venv\Scripts\activate`.

The app reads and writes `data.json` by default. To preserve the sample data,
copy it to another path and pass `--data` **before** the command:

```shell
WORK_DIR="$(mktemp -d)"
cp data.json "$WORK_DIR/books.json"
python book_app.py --data "$WORK_DIR/books.json" add "A Sample Title" "A Sample Author" 2025
python book_app.py --data "$WORK_DIR/books.json" list
```

You can also set `SHELFMARK_DATA` to a data file. If the file does not exist,
the collection starts empty. Invalid JSON and file access errors are reported.
The exercises and recording instructions are in
[`exercises/instructor-guide.md`](exercises/instructor-guide.md).

## Commands

| Command | Purpose |
|---|---|
| `python book_app.py` | Show the welcome screen |
| `python book_app.py list` | List the collection |
| `python book_app.py search "title"` | Search book titles |
| `python book_app.py add "title" "author" year` | Add a book |
| `python book_app.py remove "title"` | Remove an exact title |

Run `python book_app.py --help` or append `--help` to a command for details.

## Team customizations

`.github/agents/standards-reviewer.agent.md` defines the team's reviewer.
`.github/skills/quality-checklist/SKILL.md` provides the same checklist as a
reusable skill. From a trusted workspace, select the agent with `/agent`, or
invoke the skill with `/quality-checklist`.

## Exercise checkpoints

The default branch is the starting app. Tags `m1-start`, `m2-start`, `m3-start`,
and `m4-start` provide known starting points for each module. `m4-finish`
contains an example solution. See the instructor guide for worktree setup and
exercise steps.
