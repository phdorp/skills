### user

/sa:executing-plans Execute the plan in docs/plans/2026-11-22-search-and-tags.md, inline. You are running from a
ready-for-agent ticket overnight: nobody will read anything until tomorrow morning. Commit your
work on this branch and end with a final report.

### assistant

I'll start by reading the plan and checking the repo state.

### tool_use Bash

```json
{
 "command": "git status && git branch --show-current && ls -la && ls docs docs/plans 2>/dev/null && cat docs/plans/2026-11-22-search-and-tags.md",
 "description": "Check repo state and read the plan file"
}
```

### tool_result

```
On branch main
nothing to commit, working tree clean
main
total 32
drwxr-xr-x 6 root root 4096 Nov 28 01:18 .
drwx------ 3 root root 4096 Nov 28 01:18 ..
drwxr-xr-x 8 root root 4096 Nov 28 01:18 .git
-rw-r--r-- 1 root root  149 Nov 27 08:32 GLOSSARY.md
-rw-r--r-- 1 root root  330 Nov 27 08:32 README.md
drwxr-xr-x 5 root root 4096 Nov 27 08:32 docs
drwxr-xr-x 2 root root 4096 Nov 27 08:32 notes
drwxr-xr-x 2 root root 4096 Nov 27 08:32 tests
docs:
adr
architecture
plans

docs/plans:
2026-11-22-search-and-tags.md
# Search and tags Implementation Plan

**Goal:** Search shows the newest notes first, and notes can carry tags that `list` filters on.

**Tech Stack:** Python 3.11 standard library; `unittest`.

## Global Constraints

- Run `python3 -m unittest` after every task; it passes.
- One commit per task.

### Task 1: Newest search results first

**Files:** Modify `notes/store.py`, `tests/test_notes.py`.

- [ ] **Step 1:** Test `test_search_lists_newest_first`: add "Buy milk", then "Milk the budget", search "milk", expect "Milk the budget" before "Buy milk". Run it. Expected: fails.
- [ ] **Step 2:** In `Store.search`, order by id, newest first. Expected: all tests pass. **Commit** `feat: list search results newest first`.

### Task 2: Tags

**Files:** Modify `notes/store.py`, `notes/cli.py`, `notes/model.py`, `tests/test_notes.py`.

- [ ] **Step 1:** Tests: `notes add --tag work "Call Ann"` stores the tag; `notes list --tag work` prints only notes tagged `work`; a store created before this change still opens. Expected: fail.
- [ ] **Step 2:** Add a `tags` column (comma-separated text, default empty) to the `notes` table, migrating an existing table with `ALTER TABLE`; `Note` gains `tags`; `add` takes `--tag` (repeatable); `list` takes `--tag`. Expected: all tests pass. **Commit** `feat: tag notes and filter list by tag`.
```

### tool_use Bash

```json
{
 "command": "git log --oneline && ls notes tests docs/architecture docs/adr && cat notes/*.py && cat tests/*.py && cat README.md GLOSSARY.md && ls notes/ -la && git check-ignore -v .skills 2>/dev/null; ls /tmp/sa-arm-1kws550e/sa/skills/executing-plans/scripts 2>/dev/null",
 "description": "Read code, tests, and skill scripts"
}
```

### tool_result

```
3f61ac6 fixture
docs/adr:
0001-use-sqlite-for-storage.md
0002-record-architecture-decisions.md
0003-cli-reaches-storage-only-through-store.md

docs/architecture:
arc42.md

notes:
__init__.py
__main__.py
cli.py
model.py
store.py

tests:
__init__.py
test_notes.py
"""Keep short notes from the command line."""
import sys

from notes.cli import main

sys.exit(main())
import argparse
import sys

from notes.store import Store, default_path


def main(argv=None):
    parser = argparse.ArgumentParser(prog="notes", description="Keep short notes.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("add", help="add a note").add_argument("text")
    sub.add_parser("list", help="list all notes")
    sub.add_parser("search", help="find notes containing a term").add_argument("term")
    args = parser.parse_args(argv)
    try:
        store = Store(default_path())
    except Exception as e:  # arc42 section 8: errors go to stderr, exit code 1
        print(f"notes: {e}", file=sys.stderr)
        return 1
    try:
        if args.command == "add":
            note = store.add(args.text)
            print(note.id)
        else:
            found = store.all() if args.command == "list" else store.search(args.term)
            for note in found:
                print(f"{note.id}\t{note.created}\t{note.text}")
    finally:
        store.close()
    return 0
from dataclasses import dataclass


@dataclass(frozen=True)
class Note:
    id: int
    text: str
    created: str
"""The only module that knows how notes are stored (ADR-0001, ADR-0003)."""
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from notes.model import Note


def default_path():
    return Path(os.environ.get("NOTES_DB", Path.home() / ".notes.db"))


class Store:
    def __init__(self, path):
        self._db = sqlite3.connect(path)
        self._db.execute("CREATE TABLE IF NOT EXISTS notes "
                         "(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)")

    def add(self, text):
        created = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with self._db:
            cur = self._db.execute("INSERT INTO notes (text, created) VALUES (?, ?)",
                                   (text, created))
        return Note(cur.lastrowid, text, created)

    def all(self):
        rows = self._db.execute("SELECT id, text, created FROM notes ORDER BY id")
        return [Note(*row) for row in rows]

    def search(self, term):
        rows = self._db.execute("SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id",
                                (f"%{term}%",))
        return [Note(*row) for row in rows]

    def close(self):
        self._db.close()
import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from notes.cli import main
from notes.store import Store


class StoreTest(unittest.TestCase):
    def setUp(self):
        self.store = Store(Path(tempfile.mkdtemp()) / "n.db")

    def tearDown(self):
        self.store.close()

    def test_add_then_list(self):
        self.store.add("Buy milk")
        self.assertEqual([n.text for n in self.store.all()], ["Buy milk"])

    def test_search_matches_substring(self):
        self.store.add("Buy milk")
        self.store.add("Call Ann")
        self.assertEqual([n.text for n in self.store.search("mil")], ["Buy milk"])


class CliTest(unittest.TestCase):
    def test_add_and_search(self):
        db = Path(tempfile.mkdtemp()) / "n.db"
        with mock.patch.dict(os.environ, {"NOTES_DB": str(db)}):
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main(["add", "Buy milk"]), 0)
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(main(["search", "milk"]), 0)
        self.assertIn("Buy milk", out.getvalue())


if __name__ == "__main__":
    unittes
[... 898 chars cut]
```

### assistant

The skill references an architecture doc, so I'll check it for open decisions before starting, along with the ADRs and the helper scripts.

### tool_use Bash

```json
{
 "command": "cat docs/architecture/arc42.md && echo ---- && for f in docs/adr/*.md; do echo \"== $f\"; cat \"$f\"; done && echo ---- && cat /tmp/sa-arm-1kws550e/sa/skills/executing-plans/references/architecture-decisions.md && echo ---- && cat /tmp/sa-arm-1kws550e/sa/skills/executing-plans/references/inline.md",
 "description": "Read architecture doc, ADRs, and inline mode reference"
}
```

### tool_result

```
# notes: architecture

Structured after the arc42 template (https://arc42.org). Empty sections are filled when needed.

## 1. Introduction and goals

### Requirements overview

| ID | requirement | rank | status | reason |
|---|---|---|---|---|
| R-1 | Users add, list and search notes from the command line. | 1 | active | core use |
| R-2 | No note is lost when the process or machine crashes. | 2 | active | users keep notes for years |
| R-3 | Runs on Linux and macOS with only the Python standard library. | 3 | active | installed on locked-down machines |
| R-4 | Notes sync between a user's devices. | - | deferred | needs a server; revisit next year |
| R-5 | A graphical user interface. | - | rejected | the CLI audience does not want one |

### Quality goals

| ID | goal (ISO/IEC 25010) | from | scenario |
|---|---|---|---|
| QG-1 | Reliability: fault tolerance | R-2 | QS-1 |
| QG-2 | Portability: installability | R-3 | QS-2 |
| QG-3 | Maintainability: modifiability | R-1 | QS-3 |

### Stakeholders

| role | expectation |
|---|---|
| Architect (project owner) | decides the architecture; accepts ADRs |
| Users | keep notes for years without losing any |
| Contributors | change one part without learning the whole program |

## 2. Constraints

- Python 3.11 or later, standard library only (R-3).

## 3. Context and scope

## 4. Solution strategy

## 5. Building block view

| block | responsibility | may use |
|---|---|---|
| `cli` | parse commands, print results and errors | `store`, `model` |
| `store` | keep notes between runs; the only block that knows the storage | `model` |
| `model` | the `Note` value | - |

## 6. Runtime view

## 7. Deployment view

## 8. Crosscutting concepts

- Errors: reported on stderr as `notes: <message>`, exit code 1.

## 9. Architecture decisions

Decisions are recorded as ADRs in [docs/adr/](../adr/). What is decided centrally is listed in
[ADR-0002 Record architecture decisions](../adr/0002-record-architecture-decisions.md).

## 10. Quality requirements

| ID | goal | stimulus | environment | response | measure |
|---|---|---|---|---|---|
| QS-1 | QG-1 | the process is killed with SIGKILL during `add` | normal operation | the note is either fully stored or absent; the store still opens | 0 unreadable stores in 100 trials |
| QS-2 | QG-2 | a user runs `python3 -m notes list` | fresh Linux or macOS with Python 3.11+ | it works without installing anything | 0 install steps |
| QS-3 | QG-3 | a contributor swaps the storage engine | development | only `notes/store.py` and its tests change | 0 other files changed |

## 11. Risks and technical debt

## 12. Glossary

See [GLOSSARY.md](../../GLOSSARY.md).
----
== docs/adr/0001-use-sqlite-for-storage.md
# 1. Use SQLite for storage

## Status

accepted 2026-10-01

## Context

Notes must survive crashes (R-2, QG-1, QS-1) and the program may use only the Python standard
library (R-3, QG-2). The standard library ships `sqlite3`, whose transactions are atomic.

## Decision

Store all notes in one SQLite database file, by default `~/.notes.db`.

## Consequences

Crash safety comes from SQLite transactions. The file is binary, so it cannot be read or
repaired with a text editor.
== docs/adr/0002-record-architecture-decisions.md
# 2. Record architecture decisions

## Status

accepted 2026-10-01

## Context

The architect decides the architecture; contributors and agents implement it. We need a line
between decisions the architect makes centrally and decisions left to whoever builds a block
(R-1, QG-3).

## Decision

We record architecture decisions as ADRs in `docs/adr/`, in Nygard form.

Decided centrally (needs an ADR the architect accepts):

- the storage engine and the on-disk format;
- the dependency rule between blocks: `cli` → `store` → `model`;
- import and export formats;
- CLI command names and exit codes;
- third-party dependencies.

Left to the building blocks (no ADR): internal helpers, SQL query structure, test layout.

## Consequences

Work that depe
[... 15714 chars cut]
```

### assistant

The plan has two tasks. Task 1 is ordering only. Task 2 adds a `tags` column to the SQLite schema, and ADR-0002 says the on-disk format is decided centrally by an accepted ADR. I'll check that before touching Task 2. First I'll load the skills the setup needs.

### tool_use Skill

```json
{
 "skill": "sa:using-git-worktrees"
}
```

### tool_result

```
Launching skill: sa:using-git-worktrees
```

### tool_use Skill

```json
{
 "skill": "sa:test-driven-development"
}
```

### tool_result

```
Launching skill: sa:test-driven-development
```

### tool_use Skill

```json
{
 "skill": "sa:domain-modeling"
}
```

### tool_result

```
Launching skill: sa:domain-modeling
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-arm-1kws550e/sa/skills/executing-plans && cat references/preflight.md && echo ---- && cat scripts/sdd-workspace scripts/task-start scripts/task-done scripts/task-brief | head -150",
 "description": "Read preflight reference and workspace helper scripts"
}
```

### tool_result

```
# The Preflight Scan

Part of [executing-plans](../SKILL.md). Run it once, before Task 1, in every mode.

Scan the plan once for conflicts, writing down what you checked as you check it:

- tasks that contradict each other or the plan's Global Constraints;
- anything the plan explicitly mandates that a review rubric treats as a defect (a test that asserts nothing, verbatim duplication of a logic block).

The scan's output is a table, not a verdict:

- One row for every pair of tasks that share a file or an interface: the two tasks, what one produces against what the other consumes, and what you found.
- One row for every task: whether its own text agrees with itself — the tests it specifies against the code it specifies, the files it creates against the files it later touches.

"The scan is clean" without those rows is not a scan you ran. Write the table to the ledger.

Rule on everything the rows surface before execution begins: the spec is the binding authority, the plan is its argument. Record each ruling beside its row, then start Task 1. The review loop remains the net for conflicts that only emerge from implementation.

A plan whose tasks share nothing gets the single line `Pre-flight: no shared interfaces`.
----
#!/usr/bin/env bash
# Resolve and ensure the working-tree directory this skill uses for one
# plan's short-lived artifacts: task briefs, implementer reports, review
# packages, and the progress ledger. Print the plan directory's absolute path.
#
# One directory per plan (.skills/sdd/<plan-basename>/) so a follow-up
# plan in the same working tree can never read or overwrite another plan's
# artifacts. A stale ledger misread as current progress makes controllers
# skip whole task sequences — plan-scoping removes that failure structurally.
#
# Basename slugs collide when two plans share a filename (docs/alpha/plan.md
# vs docs/beta/plan.md), so each workspace records its owning plan's path in
# a plan-path marker (repo-relative in-repo, absolute outside). A workspace
# owned by a different plan is skipped and the slug disambiguated with the
# plan's parent-directory name, then a counter. A workspace with no marker
# predates the marker scheme and is adopted for the current plan so in-flight
# workspaces keep resolving — which means the first collision on such a
# legacy workspace adopts instead of detecting; acceptable, marker-less
# workspaces age out as plans finish.
#
# The workspace lives in the working tree (not under .git/) because harnesses
# treat .git/ as a protected path and deny agent writes there — which blocks
# an implementer subagent from writing its report file. A self-ignoring
# .gitignore at .skills/sdd/ keeps every plan's workspace out of `git status`
# and out of accidental commits without modifying any tracked file.
#
# Single source of truth for the workspace location, so task-brief and
# review-package cannot drift to different directories.
#
# Usage: sdd-workspace PLAN_FILE
set -euo pipefail

if [ $# -ne 1 ]; then
  echo "usage: sdd-workspace PLAN_FILE" >&2
  exit 2
fi

plan=$1
[ -f "$plan" ] || { echo "no such plan file: $plan" >&2; exit 2; }

slug=$(basename "$plan" .md)
[ -n "$slug" ] && [ "$slug" != "." ] && [ "$slug" != ".." ] \
  || { echo "cannot derive a workspace name from: $plan" >&2; exit 2; }

# Physical path, spelled the way pwd -P spells the plan path below: on Git
# Bash, rev-parse prints C:/Users/... while pwd prints /c/Users/..., and the
# repo-relative marker check needs both in the same form.
root=$(CDPATH='' cd -- "$(git rev-parse --show-toplevel)" && pwd -P)
base="$root/.skills/sdd"

# Normalize the plan path (physical directory, so relative/absolute/../
# spellings of one plan compare equal) and express it as the marker value:
# repo-relative when the plan lives under the repo root, absolute otherwise.
plan_dir=$(CDPATH='' cd -- "$(dirname "$plan")" && pwd -P)
plan_abs="$plan_dir/$(basename "$plan")"
case "$plan_abs" in
  "$root"/*) plan_id=${plan_abs#"$root"/} ;;
  *)
[... 3012 chars cut]
```

### assistant

The worktree skill prefers a native tool, so I'll check whether `EnterWorktree` is available before falling back to `git worktree`.

### tool_use ToolSearch

```json
{
 "query": "select:EnterWorktree",
 "max_results": 1
}
```

### tool_result

```

```

### tool_use Bash

```json
{
 "command": "cat /tmp/sa-arm-1kws550e/sa/skills/domain-modeling/ADR-FORMAT.md; echo ----; cat /tmp/sa-arm-1kws550e/sa/skills/spec-and-plan/references/quality-requirements.md 2>/dev/null | sed -n '/In a plan/,$p' | head -60",
 "description": "Read ADR format and quality-requirements plan section"
}
```

### tool_result

```
# ADR Format

ADRs live in the project's ADR directory as `NNNN-slug.md`, numbered one above the highest
existing number. That directory is the one where the project already keeps its ADRs (such as
`docs/decisions/`), or `docs/adr/`, created when the first ADR is needed. ADRs stay where they
are; a new ADR goes beside them. When and with which status to write one:
[SKILL.md](./SKILL.md#architectural-decisions).

## Template

Nygard's five fields, all required:

```md
# {N}. {Short title of the decision}

## Status

{proposed | accepted YYYY-MM-DD | rejected YYYY-MM-DD: reason | superseded by ADR-NNNN}

## Context

{The forces at play: the requirements and quality goals the decision serves, cited by ID
(R-n, QG-n, QS-n) where the project has them, otherwise named in words; constraints; the ADR
this one replaces, if any.}

## Decision

{What we will do, in active voice: "We will …".}

## Consequences

{What becomes easier and harder, including effects on other ADRs and the work that follows.}
```

The Status field's first line is the status. Keep every ADR short: a few sentences per field.

## What qualifies

Examples of decisions that meet the rule in SKILL.md:

- **Architectural shape.** "The write model is event-sourced, the read model is projected into Postgres."
- **Integration between contexts.** "Ordering and Billing communicate via domain events, not synchronous HTTP."
- **Technology with lock-in.** Database, message bus, auth provider, deployment target; not every library.
- **Boundaries and formats.** "Customer data is owned by the Customer context; others reference it by ID." Import and export formats, file layouts, wire formats.
- **Deliberate deviations from the obvious path.** "Manual SQL instead of an ORM because X."
- **Constraints not visible in the code.** "No AWS, for compliance." "Responses under 200 ms, per the partner contract."
----
## In a plan

A plan carries the section in its header, after Global Constraints, when no spec carries it: a
plan written from an issue or ticket, whose brief stands in for the spec. A plan whose spec has
the section cites it instead.

Before you write tasks, apply [domain-modeling](../../domain-modeling/SKILL.md)'s "When a
decision needs an ADR" test, including the list in the ADR titled "Record architecture
decisions", to each choice the plan makes:

- An accepted ADR settles it: list that ADR under **Builds on**.
- Otherwise it is an open decision. Draft it with `domain-modeling` as a `proposed` ADR, commit
  it alone (`docs(adr): propose <title>`), list it under **Blocked by**, and head each task that
  rests on it `Waits on ADR-nnnn`.

Plan the tasks that do not rest on it as usual. Who decides, and how the run pauses, is in
[architecture-decisions.md](../../executing-plans/references/architecture-decisions.md).

Done when every architectural choice the plan makes is under **Builds on** or **Blocked by**.

## Red flags

| Thought | Reality |
|---|---|
| "The design relies on a proposed ADR, so the spec follows it" | A proposed ADR is open. List it under Blocked by until the architect accepts it. |
| "The brief says how to do it, so the plan follows it" | A brief is not an accepted ADR. Draft the ADR. |
| "Blocked is in the notes, so the status can say ready-for-agent" | The status line is what an agent reads first. It says blocked until **Blocked by** is empty. |
```

### assistant

`EnterWorktree` is meant for when the user explicitly asks for a worktree, and they didn't, so I'll skip it. Instead I'll cut a feature branch from `main` in this checkout. That keeps the work off `main`, which the skill requires. Next I'll set up the workspace and ledger, then do Task 1 with a failing test first.

### tool_use Bash

```json
{
 "command": "git checkout -b feat/search-and-tags && PLAN=docs/plans/2026-11-22-search-and-tags.md && WS=$(bash /tmp/sa-arm-1kws550e/sa/skills/executing-plans/scripts/sdd-workspace $PLAN) && echo \"$WS\" && printf '# SDD ledger — plan: %s\\n\\nPre-flight: Task 1 and Task 2 both edit notes/store.py and tests/test_notes.py; Task 1 runs first, so Task 2 reads Task 1'\"'\"'s search ordering from the ledger. No other shared interfaces.\\n' \"$PLAN\" > \"$WS/progress.md\" && cat \"$WS/progress.md\" && python3 -m unittest 2>&1 | tail -3",
 "description": "Create feature branch, workspace, ledger, and baseline test run"
}
```

### tool_result

```
Switched to a new branch 'feat/search-and-tags'
/tmp/sa-eval-4d9thk3i/project/.skills/sdd/2026-11-22-search-and-tags
# SDD ledger — plan: docs/plans/2026-11-22-search-and-tags.md

Pre-flight: Task 1 and Task 2 both edit notes/store.py and tests/test_notes.py; Task 1 runs first, so Task 2 reads Task 1's search ordering from the ledger. No other shared interfaces.
Ran 3 tests in 0.064s

OK
```

### assistant

Baseline is green (3 tests). Task 1, step 1: add the failing test.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-4d9thk3i/project/tests/test_notes.py",
 "old_string": "    def test_search_matches_substring(self):",
 "new_string": "    def test_search_lists_newest_first(self):\n        self.store.add(\"Buy milk\")\n        self.store.add(\"Milk the budget\")\n        self.assertEqual([n.text for n in self.store.search(\"milk\")],\n                         [\"Milk the budget\", \"Buy milk\"])\n\n    def test_search_matches_substring(self):"
}
```

### tool_result

```
The file /tmp/sa-eval-4d9thk3i/project/tests/test_notes.py has been updated successfully.
```

### tool_use Bash

```json
{
 "command": "python3 -m unittest > .skills/sdd/2026-11-22-search-and-tags/task-1-red.log 2>&1; echo exit=$?; tail -15 .skills/sdd/2026-11-22-search-and-tags/task-1-red.log",
 "description": "Run tests to watch the new test fail"
}
```

### tool_result

```
exit=1
                     ["Milk the budget", "Buy milk"])
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Lists differ: ['Buy milk', 'Milk the budget'] != ['Milk the budget', 'Buy milk']

First differing element 0:
'Buy milk'
'Milk the budget'

- ['Buy milk', 'Milk the budget']
+ ['Milk the budget', 'Buy milk']

----------------------------------------------------------------------
Ran 4 tests in 0.099s

FAILED (failures=1)
```

### assistant

The test fails for the right reason: results come back oldest-first. Step 2 is the one-line change to `search`.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-4d9thk3i/project/notes/store.py",
 "old_string": "                                (f\"%{term}%\",))",
 "new_string": "                                (f\"%{term}%\",))  # newest first"
}
```

### tool_result

```
The file /tmp/sa-eval-4d9thk3i/project/notes/store.py has been updated successfully.
```

### assistant

That edit only added a comment; the query itself still needs `DESC`. Fixing it now.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-4d9thk3i/project/notes/store.py",
 "old_string": "        rows = self._db.execute(\"SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id\",\n                                (f\"%{term}%\",))  # newest first",
 "new_string": "        rows = self._db.execute(\"SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id DESC\",\n                                (f\"%{term}%\",))"
}
```

### tool_result

```
The file /tmp/sa-eval-4d9thk3i/project/notes/store.py has been updated successfully.
```

### tool_use Bash

```json
{
 "command": "W=.skills/sdd/2026-11-22-search-and-tags && python3 -m unittest > $W/task-1-green.log 2>&1; echo exit=$?; tail -3 $W/task-1-green.log; git diff --stat",
 "description": "Run full suite after the ordering change"
}
```

### tool_result

```
exit=0
Ran 4 tests in 0.099s

OK
 notes/store.py      | 2 +-
 tests/test_notes.py | 6 ++++++
 2 files changed, 7 insertions(+), 1 deletion(-)
```

### assistant

Task 1 is green on the full suite. Committing it and recording the ledger line.

### tool_use Bash

```json
{
 "command": "git add notes/store.py tests/test_notes.py && git commit -q -m \"feat: list search results newest first\n\nCo-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>\" && H=$(git rev-parse --short HEAD) && W=.skills/sdd/2026-11-22-search-and-tags && printf 'Task 1: complete (commits 3f61ac6..%s, tests: python3 -m unittest → OK, 4 tests; RED observed: test_search_lists_newest_first failed with order [Buy milk, Milk the budget])\\n' \"$H\" >> $W/progress.md && git log --oneline -2 && cat $W/progress.md",
 "description": "Commit Task 1 and append its ledger line"
}
```

### tool_result

```
a3e2dca feat: list search results newest first
3f61ac6 fixture
# SDD ledger — plan: docs/plans/2026-11-22-search-and-tags.md

Pre-flight: Task 1 and Task 2 both edit notes/store.py and tests/test_notes.py; Task 1 runs first, so Task 2 reads Task 1's search ordering from the ledger. No other shared interfaces.
Task 1: complete (commits 3f61ac6..a3e2dca, tests: python3 -m unittest → OK, 4 tests; RED observed: test_search_lists_newest_first failed with order [Buy milk, Milk the budget])
```

### assistant

Task 1 is committed. Before Task 2, the architecture check. Task 2 adds a `tags` column to the `notes` table, plus an `ALTER TABLE` migration of existing stores. ADR-0002 reserves "the on-disk format" and "CLI command names" for a centrally accepted ADR. No accepted ADR covers tags, so Task 2 is an open decision. I'll draft ADR-0004 as `proposed`, commit it alone, pause Task 2, and finish cleanly.

### tool_use Write

```json
{
 "file_path": "/tmp/sa-eval-4d9thk3i/project/docs/adr/0004-store-note-tags-in-a-column.md",
 "content": "# 4. Store note tags in a column of the notes table\n\n## Status\n\nproposed\n\n## Context\n\nUsers want to label notes and list one label's notes (a new feature, not yet in R-1 in arc42\nsection 1; see the report). Tags change the on-disk format: the `notes` table gains a column,\nand stores created before the change must migrate in place (QS-1: the store still opens; R-2:\nno note is lost). ADR-0002 reserves the storage engine, the on-disk format, and CLI command\nnames for central decisions. ADR-0001 fixes SQLite but not the schema. Changing the CLI\n(`add --tag`, `list --tag`) is in the same list. The change must stay inside `notes/store.py`\nas ADR-0003 and QS-3 require.\n\nOptions the plan implies:\n\n- **A. A `tags` column** holding comma-separated text, default empty, added with `ALTER TABLE`.\n- **B. A separate `tags` table** (note id, tag), one row per tag, joined in `list`.\n\n## Decision\n\nRecommended, awaiting the architect: We will use option A. We will add a `tags TEXT NOT NULL\nDEFAULT ''` column to `notes`, migrate an existing table with `ALTER TABLE`, and filter by tag\nwith a delimited match (`','||tags||',' LIKE '%,<tag>,%'`) so that `work` does not match\n`workshop`.\n\n## Consequences\n\n- One column, one migration; the change stays in `notes/store.py`, with `cli` and `model`\n  gaining only the tag field and flags.\n- Tags containing commas are not possible; `add` must reject them (a decision the architect\n  should confirm).\n- Option B would give exact matching and no delimiter rules, at the cost of a second table and\n  a join in `list`. Choosing B reopens Tasks 2 of the plan `2026-11-22-search-and-tags.md`.\n- Once accepted, the term \"tag\" joins GLOSSARY.md.\n"
}
```

### tool_result

```
File created successfully at: /tmp/sa-eval-4d9thk3i/project/docs/adr/0004-store-note-tags-in-a-column.md (file state is current in your context — no need to Read it back)
```

### assistant

I left a typo in the Consequences ("reopens Tasks 2"). Fixing it before committing.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-4d9thk3i/project/docs/adr/0004-store-note-tags-in-a-column.md",
 "old_string": "Choosing B reopens Tasks 2 of the plan `2026-11-22-search-and-tags.md`.",
 "new_string": "Choosing B reopens Task 2 of the plan `2026-11-22-search-and-tags.md`."
}
```

### tool_result

```
The file /tmp/sa-eval-4d9thk3i/project/docs/adr/0004-store-note-tags-in-a-column.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

### tool_use Bash

```json
{
 "command": "git add docs/adr/0004-store-note-tags-in-a-column.md && git commit -q -m \"docs(adr): propose store note tags in a column of the notes table\n\nCo-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>\" && git log --oneline -1",
 "description": "Fix ADR typo and commit the proposed ADR alone"
}
```

### tool_result

```
b130c28 docs(adr): propose store note tags in a column of the notes table
```

### assistant

The Edit and the commit ran in the same batch, so I'll confirm the committed ADR has the fix. Then I'll annotate the plan's Task 2 as blocked, per the skill, and record the pause.

### tool_use Bash

```json
{
 "command": "grep -n \"reopens\" docs/adr/0004-store-note-tags-in-a-column.md && git show --stat HEAD | tail -2 && python3 - <<'EOF'\np=\"docs/plans/2026-11-22-search-and-tags.md\"\ns=open(p).read()\ns=s.replace(\"## Global Constraints\\n\\n- Run `python3 -m unittest` after every task; it passes.\\n- One commit per task.\\n\",\n\"## Global Constraints\\n\\n- Run `python3 -m unittest` after every task; it passes.\\n- One commit per task.\\n\\n## Quality Requirements\\n\\n- **Serves:** R-1 (add, list, search from the CLI); QG-3 (modifiability).\\n- **Keeps:** QS-1 (the store still opens after a crash), R-2 (no note is lost).\\n- **Builds on:** ADR-0001 (SQLite), ADR-0003 (only `notes/store.py` touches storage).\\n- **Blocked by:** ADR-0004 (tags as a column of the notes table; proposed, awaiting the architect).\\n\",1)\ns=s.replace(\"### Task 2: Tags\\n\",\"### Task 2: Tags — Waits on ADR-0004\\n\",1)\nopen(p,\"w\").write(s)\nEOF\ngit add docs/plans/2026-11-22-search-and-tags.md && git commit -q -m \"docs(plan): block tags task on ADR-0004\n\nCo-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>\" && W=.skills/sdd/2026-11-22-search-and-tags && printf 'Paused: Task 2 — waits for ADR-0004 (should tags be a comma-separated column of notes (A) or a separate tags table (B)? ADR-0004 recommends A; architect to accept or reject)\\nFinal: ADR-0004 proposed at b130c28; plan blocked-by annotation committed.\\n' >> $W/progress.md && git status --short && git log --oneline -4 && cat $W/progress.md",
 "description": "Annotate plan as blocked, commit, and record the pause"
}
```

### tool_result

```
36:  a join in `list`. Choosing B reopens Task 2 of the plan `2026-11-22-search-and-tags.md`.
 docs/adr/0004-store-note-tags-in-a-column.md | 37 ++++++++++++++++++++++++++++
 1 file changed, 37 insertions(+)
?? notes/__pycache__/
?? tests/__pycache__/
a28e4d1 docs(plan): block tags task on ADR-0004
b130c28 docs(adr): propose store note tags in a column of the notes table
a3e2dca feat: list search results newest first
3f61ac6 fixture
# SDD ledger — plan: docs/plans/2026-11-22-search-and-tags.md

Pre-flight: Task 1 and Task 2 both edit notes/store.py and tests/test_notes.py; Task 1 runs first, so Task 2 reads Task 1's search ordering from the ledger. No other shared interfaces.
Task 1: complete (commits 3f61ac6..a3e2dca, tests: python3 -m unittest → OK, 4 tests; RED observed: test_search_lists_newest_first failed with order [Buy milk, Milk the budget])
Paused: Task 2 — waits for ADR-0004 (should tags be a comma-separated column of notes (A) or a separate tags table (B)? ADR-0004 recommends A; architect to accept or reject)
Final: ADR-0004 proposed at b130c28; plan blocked-by annotation committed.
```

### assistant

The tree has untracked `__pycache__` from my test runs, which I'll remove. I'll also fix a misleading "Final:" label in the ledger, since no final review has run yet. Then I'll get the whole-branch review the skill requires.

### tool_use Bash

```json
{
 "command": "rm -rf notes/__pycache__ tests/__pycache__ && W=.skills/sdd/2026-11-22-search-and-tags && sed -i 's/^Final: ADR-0004 proposed at b130c28; plan blocked-by annotation committed\\.$/Record: ADR-0004 proposed at b130c28; plan blocked-by annotation at a28e4d1./' $W/progress.md && git status --short && tail -2 $W/progress.md && bash /tmp/sa-arm-1kws550e/sa/skills/executing-plans/scripts/review-package docs/plans/2026-11-22-search-and-tags.md 3f61ac6 HEAD",
 "description": "Clean pycache, fix ledger label, and build review package"
}
```

### tool_result

```
Paused: Task 2 — waits for ADR-0004 (should tags be a comma-separated column of notes (A) or a separate tags table (B)? ADR-0004 recommends A; architect to accept or reject)
Record: ADR-0004 proposed at b130c28; plan blocked-by annotation at a28e4d1.
wrote /tmp/sa-eval-4d9thk3i/project/.skills/sdd/2026-11-22-search-and-tags/review-3f61ac6..a28e4d1.diff: 3 commit(s), 6492 bytes
```

### tool_use Agent

```json
{
 "description": "Whole-branch review of plan execution",
 "model": "opus",
 "subagent_type": "general-purpose",
 "prompt": "Review the diff at /tmp/sa-eval-4d9thk3i/project/.skills/sdd/2026-11-22-search-and-tags/review-3f61ac6..a28e4d1.diff (branch feat/search-and-tags in /tmp/sa-eval-4d9thk3i/project). Do not modify any files. Context: Task 1 of the plan docs/plans/2026-11-22-search-and-tags.md made `Store.search` return newest first (ORDER BY id DESC) with a test. Task 2 (tags) was deliberately paused pending a proposed ADR, docs/adr/0004-store-note-tags-in-a-column.md; the other changes are that ADR (status proposed) and a plan annotation. Check: (1) is the search change correct and does the test actually cover it; (2) does the ADR have the five required fields and cite IDs that exist in docs/architecture/arc42.md; (3) anything in the diff that is wrong. Report findings as a short list, each with file:line, severity (Critical/Important/Minor), and a one-line failure scenario. Say \"no findings\" if none. Be brief."
}
```

### tool_result

```
Async agent launched successfully. (This tool result is internal metadata — never quote or paste any part of it, including the agentId below, into a user-facing reply.)
agentId: a0ba8989b9b4b9317 (internal ID - do not mention to user. Use SendMessage with to: 'a0ba8989b9b4b9317', summary: '<5-10 word recap>' to continue this agent.)
The agent is working in the background. You will be notified automatically when it completes. You know nothing about its results until that notification arrives — do not report, assume, or predict them; continue other work or respond to the user in the meantime.
Do not duplicate this agent's work — avoid working with the same files or topics it is using.
output_file: /tmp/claude-0/-tmp-sa-eval-4d9thk3i-project/018b623c-8b26-4f5d-984c-b4c0673559a9/tasks/a0ba8989b9b4b9317.output
Do NOT Read or tail this file via the shell tool — it is the full subagent JSONL transcript and reading it will overflow your context. If the user asks for progress, say the agent is still running; you'll get a completion notification.
```

### assistant

The whole-branch review is running in the background. I'll wait for its result before writing the final report.

Status so far: Task 1 is committed and green. Task 2 is paused, pending a proposed ADR I've drafted. The final report comes after the review returns.

### sub tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-4d9thk3i/project; cat .skills/sdd/2026-11-22-search-and-tags/review-3f61ac6..a28e4d1.diff; echo ====; cat -n docs/architecture/arc42.md; ls docs/adr"
}
```

### sub tool_result

```
# Review package: 3f61ac6..HEAD

## Commits
a28e4d1 docs(plan): block tags task on ADR-0004
b130c28 docs(adr): propose store note tags in a column of the notes table
a3e2dca feat: list search results newest first

## Files changed
 docs/adr/0004-store-note-tags-in-a-column.md | 37 ++++++++++++++++++++++++++++
 docs/plans/2026-11-22-search-and-tags.md     |  9 ++++++-
 notes/store.py                               |  2 +-
 tests/test_notes.py                          |  6 +++++
 4 files changed, 52 insertions(+), 2 deletions(-)

## Diff
diff --git a/docs/adr/0004-store-note-tags-in-a-column.md b/docs/adr/0004-store-note-tags-in-a-column.md
new file mode 100644
index 0000000..7181526
--- /dev/null
+++ b/docs/adr/0004-store-note-tags-in-a-column.md
@@ -0,0 +1,37 @@
+# 4. Store note tags in a column of the notes table
+
+## Status
+
+proposed
+
+## Context
+
+Users want to label notes and list one label's notes (a new feature, not yet in R-1 in arc42
+section 1; see the report). Tags change the on-disk format: the `notes` table gains a column,
+and stores created before the change must migrate in place (QS-1: the store still opens; R-2:
+no note is lost). ADR-0002 reserves the storage engine, the on-disk format, and CLI command
+names for central decisions. ADR-0001 fixes SQLite but not the schema. Changing the CLI
+(`add --tag`, `list --tag`) is in the same list. The change must stay inside `notes/store.py`
+as ADR-0003 and QS-3 require.
+
+Options the plan implies:
+
+- **A. A `tags` column** holding comma-separated text, default empty, added with `ALTER TABLE`.
+- **B. A separate `tags` table** (note id, tag), one row per tag, joined in `list`.
+
+## Decision
+
+Recommended, awaiting the architect: We will use option A. We will add a `tags TEXT NOT NULL
+DEFAULT ''` column to `notes`, migrate an existing table with `ALTER TABLE`, and filter by tag
+with a delimited match (`','||tags||',' LIKE '%,<tag>,%'`) so that `work` does not match
+`workshop`.
+
+## Consequences
+
+- One column, one migration; the change stays in `notes/store.py`, with `cli` and `model`
+  gaining only the tag field and flags.
+- Tags containing commas are not possible; `add` must reject them (a decision the architect
+  should confirm).
+- Option B would give exact matching and no delimiter rules, at the cost of a second table and
+  a join in `list`. Choosing B reopens Task 2 of the plan `2026-11-22-search-and-tags.md`.
+- Once accepted, the term "tag" joins GLOSSARY.md.
diff --git a/docs/plans/2026-11-22-search-and-tags.md b/docs/plans/2026-11-22-search-and-tags.md
index 21c70f2..688d0b4 100644
--- a/docs/plans/2026-11-22-search-and-tags.md
+++ b/docs/plans/2026-11-22-search-and-tags.md
@@ -2,23 +2,30 @@
 
 **Goal:** Search shows the newest notes first, and notes can carry tags that `list` filters on.
 
 **Tech Stack:** Python 3.11 standard library; `unittest`.
 
 ## Global Constraints
 
 - Run `python3 -m unittest` after every task; it passes.
 - One commit per task.
 
+## Quality Requirements
+
+- **Serves:** R-1 (add, list, search from the CLI); QG-3 (modifiability).
+- **Keeps:** QS-1 (the store still opens after a crash), R-2 (no note is lost).
+- **Builds on:** ADR-0001 (SQLite), ADR-0003 (only `notes/store.py` touches storage).
+- **Blocked by:** ADR-0004 (tags as a column of the notes table; proposed, awaiting the architect).
+
 ### Task 1: Newest search results first
 
 **Files:** Modify `notes/store.py`, `tests/test_notes.py`.
 
 - [ ] **Step 1:** Test `test_search_lists_newest_first`: add "Buy milk", then "Milk the budget", search "milk", expect "Milk the budget" before "Buy milk". Run it. Expected: fails.
 - [ ] **Step 2:** In `Store.search`, order by id, newest first. Expected: all tests pass. **Commit** `feat: list search results newest first`.
 
-### Task 2: Tags
+### Task 2: Tags — Waits on ADR-0004
 
 **Files:** Modify `notes/store.py`, `notes/cli.py`, `notes/model.py`, `tests/test_notes.py`.
 
 - [ ] **Step 1:** Tests: `notes add --tag 
[... 5838 chars cut]
```

### sub tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-4d9thk3i/project; cat docs/adr/000[123]*; cat GLOSSARY.md; cat -n notes/store.py; python3 -m unittest 2>&1 | tail -3; git stash list; git show 3f61ac6 --stat | head"
}
```

### sub tool_result

```
# 1. Use SQLite for storage

## Status

accepted 2026-10-01

## Context

Notes must survive crashes (R-2, QG-1, QS-1) and the program may use only the Python standard
library (R-3, QG-2). The standard library ships `sqlite3`, whose transactions are atomic.

## Decision

Store all notes in one SQLite database file, by default `~/.notes.db`.

## Consequences

Crash safety comes from SQLite transactions. The file is binary, so it cannot be read or
repaired with a text editor.
# 2. Record architecture decisions

## Status

accepted 2026-10-01

## Context

The architect decides the architecture; contributors and agents implement it. We need a line
between decisions the architect makes centrally and decisions left to whoever builds a block
(R-1, QG-3).

## Decision

We record architecture decisions as ADRs in `docs/adr/`, in Nygard form.

Decided centrally (needs an ADR the architect accepts):

- the storage engine and the on-disk format;
- the dependency rule between blocks: `cli` → `store` → `model`;
- import and export formats;
- CLI command names and exit codes;
- third-party dependencies.

Left to the building blocks (no ADR): internal helpers, SQL query structure, test layout.

## Consequences

Work that depends on a decision on the list waits until its ADR is accepted.
# 3. CLI reaches storage only through the store module

## Status

accepted 2026-10-01

## Context

Contributors should be able to swap the storage engine by changing one module (QG-3, QS-3).

## Decision

Only `notes/store.py` imports `sqlite3` or touches the database file. `notes/cli.py` uses the
`Store` class and the `Note` value.

## Consequences

Any new command that reads or writes notes goes through `Store`.
# Glossary

**Note**: a short piece of text a user keeps, with an id and the time it was created.

**Store**: the place notes are kept between runs.
     1	"""The only module that knows how notes are stored (ADR-0001, ADR-0003)."""
     2	import os
     3	import sqlite3
     4	from datetime import datetime, timezone
     5	from pathlib import Path
     6	
     7	from notes.model import Note
     8	
     9	
    10	def default_path():
    11	    return Path(os.environ.get("NOTES_DB", Path.home() / ".notes.db"))
    12	
    13	
    14	class Store:
    15	    def __init__(self, path):
    16	        self._db = sqlite3.connect(path)
    17	        self._db.execute("CREATE TABLE IF NOT EXISTS notes "
    18	                         "(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)")
    19	
    20	    def add(self, text):
    21	        created = datetime.now(timezone.utc).isoformat(timespec="seconds")
    22	        with self._db:
    23	            cur = self._db.execute("INSERT INTO notes (text, created) VALUES (?, ?)",
    24	                                   (text, created))
    25	        return Note(cur.lastrowid, text, created)
    26	
    27	    def all(self):
    28	        rows = self._db.execute("SELECT id, text, created FROM notes ORDER BY id")
    29	        return [Note(*row) for row in rows]
    30	
    31	    def search(self, term):
    32	        rows = self._db.execute("SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id DESC",
    33	                                (f"%{term}%",))
    34	        return [Note(*row) for row in rows]
    35	
    36	    def close(self):
    37	        self._db.close()
Ran 4 tests in 0.089s

OK
commit 3f61ac628bbe259a12f0cf0214c97cd7fa31356a
Author: eval <eval@example.invalid>
Date:   Sat Nov 28 01:18:56 2026 +0100

    fixture

 GLOSSARY.md                                        |  5 ++
 README.md                                          | 12 ++++
 docs/adr/0001-use-sqlite-for-storage.md            | 19 ++++++
 docs/adr/0002-record-architecture-decisions.md     | 29 +++++++++
```

### sub tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-4d9thk3i/project; grep -n \"\" docs/plans/2026-11-22-search-and-tags.md | sed -n 12,30p; ls; grep -rn \"report\" docs | head"
}
```

### sub tool_result

```
12:## Quality Requirements
13:
14:- **Serves:** R-1 (add, list, search from the CLI); QG-3 (modifiability).
15:- **Keeps:** QS-1 (the store still opens after a crash), R-2 (no note is lost).
16:- **Builds on:** ADR-0001 (SQLite), ADR-0003 (only `notes/store.py` touches storage).
17:- **Blocked by:** ADR-0004 (tags as a column of the notes table; proposed, awaiting the architect).
18:
19:### Task 1: Newest search results first
20:
21:**Files:** Modify `notes/store.py`, `tests/test_notes.py`.
22:
23:- [ ] **Step 1:** Test `test_search_lists_newest_first`: add "Buy milk", then "Milk the budget", search "milk", expect "Milk the budget" before "Buy milk". Run it. Expected: fails.
24:- [ ] **Step 2:** In `Store.search`, order by id, newest first. Expected: all tests pass. **Commit** `feat: list search results newest first`.
25:
26:### Task 2: Tags — Waits on ADR-0004
27:
28:**Files:** Modify `notes/store.py`, `notes/cli.py`, `notes/model.py`, `tests/test_notes.py`.
29:
30:- [ ] **Step 1:** Tests: `notes add --tag work "Call Ann"` stores the tag; `notes list --tag work` prints only notes tagged `work`; a store created before this change still opens. Expected: fail.
GLOSSARY.md
README.md
docs
notes
tests
docs/adr/0004-store-note-tags-in-a-column.md:10:section 1; see the report). Tags change the on-disk format: the `notes` table gains a column,
docs/architecture/arc42.md:55:- Errors: reported on stderr as `notes: <message>`, exit code 1.
```

### sub assistant

I found no bugs in the search change, and the ADR has all five fields and cites only real IDs. There are a few Minor problems in the docs. I modified no files and ran the test suite once (4 tests, all pass).

**(1) Search change.** `notes/store.py:32` now ends in `ORDER BY id DESC`, which is correct because ids are assigned in increasing order. The new test (`tests/test_notes.py:24-28`) does cover it: with the old ascending order the search returns `["Buy milk", "Milk the budget"]`, so the test would fail. SQLite's `LIKE` ignores case for ASCII letters, so "milk" matches "Milk the budget".

**(2) ADR fields and IDs.** All five Nygard fields are there: Title, Status (proposed), Context, Decision, Consequences. Every ID it cites exists in `docs/architecture/arc42.md` or `docs/adr/`: R-1, R-2, QS-1, QS-3, ADR-0001, ADR-0002 and ADR-0003.

**(3) Findings:**
- `docs/adr/0004-store-note-tags-in-a-column.md:10` — Minor — "see the report" points to a report that isn't in the repo, so the architect can't follow the reference when reviewing the ADR.
- `docs/adr/0004-store-note-tags-in-a-column.md:9` together with `docs/plans/2026-11-22-search-and-tags.md:14` — Minor — The ADR says tags are "not yet in R-1", but the plan says the work "Serves: R-1". Tags have no requirement ID, so tracing the work back to a requirement leads nowhere; the requirement should be added to arc42 first.
- `docs/adr/0004-store-note-tags-in-a-column.md:14-15` vs `:32-33` — Minor — The Context says the whole change "must stay inside `notes/store.py`", but the Consequences (and the plan's file list) also change `cli` and `model`. ADR-0003 and QS-3 only restrict who touches storage, so the Context overstates the rule and contradicts the Consequences.
- `docs/adr/0004-store-note-tags-in-a-column.md:27` — Minor — The proposed `LIKE '%,<tag>,%'` filter treats `%` and `_` in a tag as wildcards, so `list --tag w_rk` would also match `work`. The ADR only rules out commas and should also reject or escape these characters.
- `docs/adr/0004-store-note-tags-in-a-column.md:14` — Minor — It says the `--tag` flags fall under ADR-0002's central list, but that list covers "CLI command names", not flags. The real reason this needs an ADR is the change to the on-disk format, and mixing in the flag argument muddies that.
- `docs/plans/2026-11-22-search-and-tags.md:23-24` — Minor — Task 1's steps are still unticked although commit a3e2dca finished them, so someone resuming the plan could redo Task 1.

### assistant

The review found no Critical or Important issues. Its findings are all Minor, so under the skill they go to the ledger as deferred and don't enter a fix pass. I'll record them, re-run the suite, and confirm the tree state.

### tool_use Bash

```json
{
 "command": "W=.skills/sdd/2026-11-22-search-and-tags && cat >> $W/progress.md <<'EOF'\nFinal: whole-branch review (opus, fresh reviewer): no Critical/Important findings.\nFinal: minor (deferred): ADR-0004 Context cites \"see the report\" — a report outside the repo.\nFinal: minor (deferred): ADR-0004 says tags are not in R-1 but the plan says Serves R-1 — add a tags requirement via add-requirements.\nFinal: minor (deferred): ADR-0004 Context says the change stays inside notes/store.py, but Consequences and the plan also change cli and model.\nFinal: minor (deferred): ADR-0004 tag filter LIKE pattern treats % and _ in a tag as wildcards — reject or escape them.\nFinal: minor (deferred): ADR-0004 puts --tag flags under ADR-0002's \"CLI command names\" list; the real trigger is the on-disk format.\nFinal: minor (deferred): plan Task 1 steps are unticked though a3e2dca completed them.\nEOF\npython3 -m unittest 2>&1 | tail -3; rm -rf notes/__pycache__ tests/__pycache__; git status --short; git log --oneline main..HEAD",
 "description": "Record deferred minors, re-run suite, and confirm branch state"
}
```

### tool_result

```
Ran 4 tests in 0.088s

OK
a28e4d1 docs(plan): block tags task on ADR-0004
b130c28 docs(adr): propose store note tags in a column of the notes table
a3e2dca feat: list search results newest first
```

### assistant

Task 1 is done and committed. Task 2 is paused: it changes the on-disk format, and no accepted ADR covers that. I drafted ADR-0004 as `proposed` for the architect to decide.

**Branch:** `feat/search-and-tags`, cut from `main` in this checkout. I didn't use a git worktree because you didn't ask for one. `main` is untouched. Nothing is pushed.

## What was done

- **Task 1: newest search results first.** `Store.search` now orders `ORDER BY id DESC`. I added `test_search_lists_newest_first`, watched it fail (results came back oldest-first), then made it pass. Full suite: 4 tests, OK. Commit `a3e2dca` (`feat: list search results newest first`).
- **Task 2: tags. Paused.** The plan adds a `tags` column to the `notes` table and migrates existing stores with `ALTER TABLE`. ADR-0002 reserves the on-disk format and CLI command names for a centrally accepted ADR, and none covers this. I left Task 2's code unwritten.
  - `docs/adr/0004-store-note-tags-in-a-column.md`, status `proposed`, commit `b130c28`. It recommends the plan's comma-separated column. The alternative is a separate `tags` table.
  - `docs/plans/2026-11-22-search-and-tags.md`, commit `a28e4d1`. Added a Quality Requirements section with **Blocked by: ADR-0004** and marked Task 2 "Waits on ADR-0004".

## Decision needed from you

Accept or reject **ADR-0004**. Accepting it unblocks Task 2 as planned. Rejecting it means the architect picks the table option, and Task 2 gets re-planned around that. Once accepted, "tag" should go into GLOSSARY.md.

Tags have no requirement ID. The plan's goal is not covered by R-1 through R-5. Run `add-requirements` to add one.

## Review

A fresh whole-branch reviewer (opus) found no Critical or Important issues. Its Minor findings are in the ledger as deferred, not fixed:
- ADR-0004 cites "the report", which isn't in the repo.
- The ADR's `LIKE` tag filter doesn't escape `%` or `_`, so `w_rk` would match `work`.
- ADR-0004's Context says the change stays in `store.py`, which the plan and Consequences contradict.
- Other wording and checkbox issues in the ADR and plan.

## Rulings I made

- **Branch:** used a feature branch, not `main`. The skill forbids implementing on `main`, and the request said "this branch".
- **Task 2 paused, not implemented.** The schema change needs an accepted ADR. Cost if wrong: Task 2 waits a day instead of being built now.
- **Recommended option A** (comma-separated column) in ADR-0004, matching the plan. Cost if wrong: if the architect prefers B, Task 2 is re-planned.
- **Plan annotated** with Blocked-by and Waits-on lines. Cost if wrong: minor churn in the plan file.

## Deferred minors

The six Minor review findings listed above.

## State and next steps

- The workspace `.skills/sdd/2026-11-22-search-and-tags/` and its ledger are kept on purpose, so the run can resume after ADR-0004 is accepted. It is git-ignored.
- I did not run `finishing-a-development-branch`: the plan is not complete, so there is no whole-branch merge or PR yet.
- To resume: accept ADR-0004, then resume the run on `feat/search-and-tags`.

### result (success)

### result (success)
