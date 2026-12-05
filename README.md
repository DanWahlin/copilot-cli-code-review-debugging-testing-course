# BookApp: Copilot CLI course app

BookApp is a Python web app for the course **GitHub Copilot CLI: Code Review,
Debugging, and Testing**. Use it to practice reviewing changes, tracing bugs,
writing tests, and working with issues and pull requests. The app stores a book
collection in JSON and uses fictional titles and authors.

> **Training project:** The starting version contains deliberate defects.
> Run it locally for the exercises, not in production.

## Known defects

The default branch and `m1-start` include these intentional defects:

- **Book validation (Module 1):** A title or author made only of spaces is
  saved as blank. The server also accepts out-of-range publication years if
  a request bypasses the browser's checks.
- **Sort by author (Module 2):** Selecting **Author** in **Sort by** shows an
  `Internal Server Error` page. The server terminal shows a `KeyError: 'author'`
  traceback.
- **Title search (Module 2):** Search is case-sensitive. With the sample data,
  `Atlas` returns two books, but `atlas` returns none.
- **Removal message (Module 4):** If you open the collection in two tabs and
  remove the same book in each tab, the second tab reports success even
  though the book is already gone.

The [exercise checkpoints](#exercise-checkpoints) fix these defects in
stages. The Module 3
[security exercise](exercises/instructor-guide.md#module-3-team-standards-and-security)
uses a separate training file that can read files outside its intended folder.
The running app does not use this file.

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
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in a browser. Stop the
server with Ctrl+C. On Windows, activate the environment with
`.venv\Scripts\activate`.

The app reads and writes `data.json` by default. To keep the sample data
unchanged, start it with a copy outside the repository:

```shell
WORK_DIR="$(mktemp -d)"
cp data.json "$WORK_DIR/books.json"
BOOKAPP_DATA="$WORK_DIR/books.json" python book_app.py
```

On Windows PowerShell, use:

```powershell
Copy-Item data.json "$env:TEMP\bookapp-data.json"
$env:BOOKAPP_DATA = "$env:TEMP\bookapp-data.json"
python book_app.py
```

If the data file does not exist, the collection starts empty. Invalid JSON and
file access errors are reported. When the collection is saved, the app adds
IDs to older records that do not have them. The app creates a new session key
each time it starts.

In another terminal, activate the same virtual environment and run the tests
from the repository:

```shell
python -m pytest
```

## Use the app

Search book titles, sort the collection, add a book, change its reading status,
or remove it from the collection. The exercises and recording instructions are in
[`exercises/instructor-guide.md`](exercises/instructor-guide.md).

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
