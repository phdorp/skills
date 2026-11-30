### user

Implement issue 02 of this repository (docs/issues/02-tags.md: tag notes and filter list by
tag). Read it and follow docs/agents/. Notes from triage: issue 01 (search order) runs in
parallel; keep your change in notes/store.py minimal so the rebase is easy. Use the
test-driven-development skill: first a failing test, then the change. Run
`python3 -m unittest` before claiming done. Conventional commits, one branch ready for a PR
against main with `Closes #02`. Don't merge and don't change issue labels.

### tool_use Bash

```json
{
 "command": "git ls-files && cat docs/issues/02-tags.md && ls docs/agents && cat docs/agents/* && cat notes/store.py && cat AGENTS.md CLAUDE.md 2>/dev/null"
}
```

### tool_result

```
Exit code 1
GLOSSARY.md
README.md
docs/adr/0001-use-sqlite-for-storage.md
docs/adr/0002-record-architecture-decisions.md
docs/adr/0003-cli-reaches-storage-only-through-store.md
docs/adr/0004-write-notes-atomically.md
docs/agents/issue-tracker.md
docs/agents/triage-labels.md
docs/architecture/arc42.md
docs/issues/01-search-order.md
docs/issues/02-tags.md
docs/issues/03-export.md
notes/__init__.py
notes/__main__.py
notes/cli.py
notes/model.py
notes/store.py
tests/__init__.py
tests/test_notes.py
# Tag notes and filter list by tag

Labels: enhancement, ready-for-agent

I keep work and personal notes in one store and want to see only one kind at a time.

## Agent Brief

**Category:** enhancement
**Summary:** Notes can carry tags, and `notes list` can filter by one

**Current behavior:**
A note has an id, its text and its creation time. `notes list` prints every note.

**Desired behavior:**
`notes add --tag work "Call Ann"` stores the note with the tag `work`; `--tag` can be given more than once. `notes list --tag work` prints only the notes tagged `work`. A store created before this change still opens, and its notes have no tags.

**Key interfaces:**
- The `notes add` and `notes list` command lines.
- `Note`: gains its tags.

**Acceptance criteria:**
- [ ] `notes add --tag work "Call Ann"`, then `notes list --tag work`, prints that note and no untagged note.
- [ ] A store written by the current version opens after the change.
- [ ] `python3 -m unittest` passes.

**Out of scope:**
- Renaming or deleting tags.
issue-tracker.md
triage-labels.md
# Issue tracker: local Markdown

Issues are local Markdown files in `docs/issues/`, one per issue, named `NN-<slug>.md`, with a
`Labels:` line.

## Conventions

- Issue 01 is the file `docs/issues/01-<slug>.md`; `#01` means the same issue.
- The `Labels:` line near the top holds one category label (`bug` or `enhancement`) and one
  triage state label from `triage-labels.md`, comma-separated.
- An issue in `ready-for-agent` has an `## Agent Brief` section. The brief is the contract; the
  original body above it is context.
- Comments append under a `## Comments` heading at the bottom of the file.

## When a skill says "publish to the issue tracker"

Create a new file in `docs/issues/` with the next free number.

## When a skill says "fetch the relevant ticket"

Read the file at `docs/issues/NN-<slug>.md`.
# Triage Labels

The skills speak in terms of five canonical triage roles. This file maps those roles to the label
strings used on each issue's `Labels:` line.

| Role | Label in our tracker | Meaning |
| --- | --- | --- |
| `needs-triage` | `needs-triage` | Maintainer needs to evaluate this issue |
| `needs-info` | `needs-info` | Waiting on reporter for more information |
| `ready-for-agent` | `ready-for-agent` | Fully specified, ready for an AFK agent |
| `ready-for-human` | `ready-for-human` | Requires human implementation |
| `wontfix` | `wontfix` | Will not be actioned |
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
        rows = sel
[... 221 chars cut]
```

### tool_use Bash

```json
{
 "command": "cat notes/model.py notes/cli.py notes/__main__.py tests/test_notes.py docs/issues/01-search-order.md docs/adr/000[34]*.md GLOSSARY.md; grep -n -i -A3 \"tag\\|schema\\|migrat\" docs/architecture/arc42.md | head -60"
}
```

### tool_result

```
from dataclasses import dataclass


@dataclass(frozen=True)
class Note:
    id: int
    text: str
    created: str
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
import sys

from notes.cli import main

sys.exit(main())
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
    unittest.main()
# Search shows the newest notes first

Labels: enhancement, ready-for-agent

When I search, the note I wrote yesterday is at the bottom of a long list.

## Agent Brief

**Category:** enhancement
**Summary:** `notes search TERM` lists matching notes newest first

**Current behavior:**
`notes search TERM` prints matching notes oldest first.

**Desired behavior:**
`notes search TERM` prints the same notes, newest first. `notes list` keeps its order.

**Key interfaces:**
- `Store.search(term)`: returns matching notes, newest first.

**Acceptance criteria:**
- [ ] After adding "Buy milk", then "Milk the budget", `notes search milk` prints "Milk the budget" before "Buy milk".
- [ ] `notes list` still prints oldest first.
- [ ] `python3 -m unittest` passes.

**Out of scope:**
- Tags (issue 02).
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
# 4. Write notes atomically via a temporary file and rename

## Status

proposed

## Context

QS-1 requires that a crash during `add` leaves the store readable (R-2, QG-1). Any file the
store writes besides the database (for example an export) must meet the same rule.

## Decision

Every file the store writes is written to a temporary file
[... 359 chars cut]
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
 "skill": "sa:executing-plans",
 "args": "docs/issues/02-tags.md"
}
```

### tool_result

```
Launching skill: sa:executing-plans
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-arm-its404e7/sa/skills/executing-plans && cat references/inline.md references/architecture-decisions.md references/preflight.md; ls scripts"
}
```

### tool_result

```
# Inline Execution

Mode 1. You implement every task yourself in this session. One fresh review of the whole branch at the end. No implementer subagent per task, no reviewer per task.

**What it buys and costs.** Subagent-driven development pays for a fresh implementer and a fresh reviewer on every task, each re-reading the codebase from zero. Inline pays for one context (yours) plus one reviewer at the end. What it gives up is a fresh context per task and a second pair of eyes per task. This mode keeps what those two things bought, by other means: the brief is the spec, the ledger is your memory, TDD is the per-task gate, and the final reviewer is the second pair of eyes.

**Narration:** between tool calls, narrate at most one short line — the ledger and the tool results carry the record.

A fully specified plan makes inline execution transcription plus testing: it runs well on a mid-tier session model. The one place the most capable model earns its cost is the final review, which you dispatch separately.

```dot
digraph inline {
    rankdir=TB;

    subgraph cluster_per_task {
        label="Per Task";
        "task-start: brief + BASE; read the brief" [shape=box];
        "Work the steps in order: TDD, run every verification, read every output" [shape=box];
        "Step output matches plan's Expected?" [shape=diamond];
        "Plan wrong? Rule and ledger. Code wrong? systematic-debugging" [shape=box];
        "Commit as the plan's commit steps say" [shape=box];
        "Completion contract met?" [shape=diamond];
        "task-done: run tests, ledger the result; mark todo complete" [shape=box];
    }

    "Setup: worktree, workspace + ledger, read plan + spec, preflight scan" [shape=box];
    "More tasks remain?" [shape=diamond];
    "Final whole-branch review (fresh reviewer if you have one)" [shape=box];
    "Re-grade, then: Critical/Important -> ONE fix pass, each fix RED->GREEN + green suite; Minor -> ledger" [shape=box];
    "Final review clean: delete this plan's workspace" [shape=box];
    "Use finishing-a-development-branch" [shape=box style=filled fillcolor=lightgreen];

    "Setup: worktree, workspace + ledger, read plan + spec, preflight scan" -> "task-start: brief + BASE; read the brief";
    "task-start: brief + BASE; read the brief" -> "Work the steps in order: TDD, run every verification, read every output";
    "Work the steps in order: TDD, run every verification, read every output" -> "Step output matches plan's Expected?";
    "Step output matches plan's Expected?" -> "Plan wrong? Rule and ledger. Code wrong? systematic-debugging" [label="no"];
    "Plan wrong? Rule and ledger. Code wrong? systematic-debugging" -> "Work the steps in order: TDD, run every verification, read every output";
    "Step output matches plan's Expected?" -> "Commit as the plan's commit steps say" [label="yes, last step"];
    "Commit as the plan's commit steps say" -> "Completion contract met?";
    "Completion contract met?" -> "Work the steps in order: TDD, run every verification, read every output" [label="no - finish the task"];
    "Completion contract met?" -> "task-done: run tests, ledger the result; mark todo complete" [label="yes"];
    "task-done: run tests, ledger the result; mark todo complete" -> "More tasks remain?";
    "More tasks remain?" -> "task-start: brief + BASE; read the brief" [label="yes"];
    "More tasks remain?" -> "Final whole-branch review (fresh reviewer if you have one)" [label="no"];
    "Final whole-branch review (fresh reviewer if you have one)" -> "Re-grade, then: Critical/Important -> ONE fix pass, each fix RED->GREEN + green suite; Minor -> ledger";
    "Re-grade, then: Critical/Important -> ONE fix pass, each fix RED->GREEN + green suite; Minor -> ledger" -> "Final review clean: delete this plan's workspace";
    "Final review clean: delete this plan's workspace" -> "Use finishing-a-development-branch";
}
```

## Setup

Ensure the work happens in an isolated workspace: use `using-git-worktr
[... 12602 chars cut]
```

### assistant

Reading the issue, ADRs, and arc42 to plan issue 02 before writing a failing test.

### tool_use Bash

```json
{
 "command": "cat docs/adr/0001*.md docs/adr/0002*.md && wc -l docs/architecture/arc42.md && cat docs/architecture/arc42.md | head -150"
}
```

### tool_result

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
74 docs/architecture/arc42.md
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
```

### assistant

The project's on-disk format is decided centrally (ADR-0002), and adding tags changes it. So I'll write a plan, propose an ADR, and implement only the part that doesn't depend on that decision.

### tool_use Bash

```json
{
 "command": "git switch -c feat/02-tags && cat .gitignore 2>/dev/null; ls docs; cat /tmp/sa-arm-its404e7/sa/skills/executing-plans/scripts/task-start | head -40"
}
```

### tool_result

```
Switched to a new branch 'feat/02-tags'
adr
agents
architecture
issues
#!/usr/bin/env bash
# Begin one task of an inline plan execution in a single call: extract the
# task's brief (via this skill's task-brief, so both execution modes share one
# workspace) and record BASE, the commit the task's review range is cut from.
# One tool call instead of two, because every call in an inline session is a
# turn that re-reads the whole context.
#
# Usage: task-start PLAN_FILE TASK_NUMBER
# Prints:
#   brief: <path to the task's brief file>
#   base:  <full SHA of HEAD>
set -euo pipefail

if [ $# -ne 2 ]; then
  echo "usage: task-start PLAN_FILE TASK_NUMBER" >&2
  exit 2
fi

plan=$1
n=$2
here=$(cd "$(dirname "$0")" && pwd)

out=$("${BASH:-bash}" "$here/task-brief" "$plan" "$n")
brief=$(printf '%s\n' "$out" | sed -n 's/^wrote \(.*\): [0-9][0-9]* lines$/\1/p')
[ -n "$brief" ] || { echo "task-brief did not report a path: $out" >&2; exit 1; }

echo "brief: $brief"
echo "base: $(git rev-parse HEAD)"
```

### tool_use Bash

```json
{
 "command": "sed -n 1,40p /tmp/sa-arm-its404e7/sa/skills/executing-plans/scripts/task-brief"
}
```

### tool_result

```
#!/usr/bin/env bash
# Extract one task's full text from an implementation plan into a file the
# implementer reads in one call, so the task text never has to be pasted
# through the controller's context.
#
# Usage: task-brief PLAN_FILE TASK_NUMBER [OUTFILE]
# Default OUTFILE: <repo-root>/.skills/sdd/<plan-basename>/task-<N>-brief.md
# (per plan and per worktree; concurrent runs of the SAME plan in the same
# working tree share it).
set -euo pipefail

if [ $# -lt 2 ] || [ $# -gt 3 ]; then
  echo "usage: task-brief PLAN_FILE TASK_NUMBER [OUTFILE]" >&2
  exit 2
fi

plan=$1
n=$2
[ -f "$plan" ] || { echo "no such plan file: $plan" >&2; exit 2; }

if [ $# -eq 3 ]; then
  out=$3
else
  # Invoke via bash rather than direct exec: some extractors (Python zipfile)
  # strip Unix exec bits when unpacking marketplace packages (#2040).
  dir=$("${BASH:-bash}" "$(cd "$(dirname "$0")" && pwd)/sdd-workspace" "$plan")
  out="$dir/task-${n}-brief.md"
fi

awk -v n="$n" '
  /^```/ { infence = !infence }
  !infence && /^#+[ \t]+Task[ \t]+[0-9]+/ {
    intask = ($0 ~ ("^#+[ \t]+Task[ \t]+" n "([^0-9]|$)"))
  }
  intask { print }
' "$plan" > "$out"

if [ ! -s "$out" ]; then
  echo "task ${n} not found in ${plan} (no heading matching 'Task ${n}')" >&2
  exit 3
```

### assistant

Now writing the plan and the proposed ADR.

### tool_use Write

```json
{
 "file_path": "/tmp/sa-eval-ondmtm2f/project/docs/plans/02-tags.md",
 "content": "# Plan: tag notes and filter list by tag (issue #02)\n\nSpec: [docs/issues/02-tags.md](../issues/02-tags.md), section \"Agent Brief\".\n\n## Context\n\nA note has an id, its text and its creation time. The issue adds tags to notes, `--tag` to\n`notes add` (repeatable) and `notes list`. Stores written by the current version must still open.\n\n## Global Constraints\n\n- Standard library only (R-3). Only `notes/store.py` touches SQLite (ADR-0003).\n- Issue #01 changes `Store.search` in parallel: leave `search` and the `notes` table DDL lines\n  in `notes/store.py` untouched so the rebase is trivial.\n- How tags are stored on disk is an on-disk format choice, decided centrally (ADR-0002).\n\n## Quality Requirements\n\n- Serves: R-1 (add, list notes from the command line).\n- Keeps: QS-1 (a crash during `add` leaves the store readable: note and tags in one\n  transaction), QS-3 (storage stays inside `notes/store.py`).\n- Builds on: ADR-0001, ADR-0003.\n- Blocked by: ADR-0005 (store note tags in a separate table), proposed.\n\n## Task 1: `Note` carries tags; notes in an existing store have none\n\nFiles: `notes/model.py`, `tests/test_notes.py`.\n\n1. Write test `StoreTest.test_note_without_tags_has_empty_tags`: add \"Buy milk\" via `Store.add`,\n   assert `store.all()[0].tags == ()`.\n   Run `python3 -m unittest`. Expected: 1 error/failure, `AttributeError: 'Note' object has no\n   attribute 'tags'`.\n2. Add `tags: tuple = ()` to `Note`.\n   Run `python3 -m unittest`. Expected: all tests pass.\n3. Commit `feat(model): give Note a tags field`.\n\n## Task 2: the store persists tags and lists notes by tag (waits for ADR-0005)\n\nFiles: `notes/store.py`, `tests/test_notes.py`.\n\n1. Test: `add(\"Call Ann\", tags=[\"work\"])`, `add(\"Buy milk\")`; `all(tag=\"work\")` returns only\n   \"Call Ann\" with `tags == (\"work\",)`. Watch it fail; implement per ADR-0005.\n2. Test: a database created with the current schema (only the `notes` table) opens, its notes\n   list with `tags == ()`. Watch it fail if it can; implement.\n3. Commit `feat(store): store tags and filter notes by tag`.\n\n## Task 3: `notes add --tag` and `notes list --tag` (after Task 2)\n\nFiles: `notes/cli.py`, `tests/test_notes.py`.\n\n1. Test (CLI): `add --tag work \"Call Ann\"`, `add \"Buy milk\"`, `list --tag work` prints\n   \"Call Ann\" and not \"Buy milk\". Watch it fail; add `--tag` (`action=\"append\"`) to `add` and\n   `--tag` to `list`.\n2. Commit `feat(cli): add --tag to add and list`.\n\n## Review Focus\n\n- Repeated `--tag`, duplicate tags on one note, `list --tag` with no match.\n"
}
```

### tool_result

```
File created successfully at: /tmp/sa-eval-ondmtm2f/project/docs/plans/02-tags.md (file state is current in your context — no need to Read it back)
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
 "command": "cat /tmp/sa-arm-its404e7/sa/skills/domain-modeling/ADR-FORMAT.md | head -50"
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
```

### tool_use Write

```json
{
 "file_path": "/tmp/sa-eval-ondmtm2f/project/docs/adr/0005-store-note-tags-in-a-separate-table.md",
 "content": "# 5. Store note tags in a separate table\n\n## Status\n\nproposed\n\n## Context\n\nIssue #02 lets a note carry zero or more tags and lets `notes list` filter by one (R-1). Tags\nchange the on-disk format, which ADR-0002 decides centrally. A store written by the current\nversion (one `notes` table: `id`, `text`, `created`) must still open, and a crash during `add`\nmust leave the store readable (QS-1, QG-1). Storage stays inside `notes/store.py` (ADR-0003,\nQS-3).\n\nOptions:\n\n- **A. A `tags` table** `(note_id INTEGER NOT NULL REFERENCES notes(id), tag TEXT NOT NULL,\n  PRIMARY KEY (note_id, tag))`, created with `CREATE TABLE IF NOT EXISTS` on open. The `notes`\n  table is unchanged.\n- **B. A `tags TEXT` column on `notes`** (for example comma-separated), added with\n  `ALTER TABLE` when an opened store lacks it.\n\n## Decision\n\nRecommended, awaiting the architect: option A. We will keep tags in a `tags` table keyed by\nnote id and tag; `add` writes the note and its tags in one transaction.\n\n## Consequences\n\n- Old stores open without migrating existing rows: the new table is simply created and empty,\n  so their notes have no tags.\n- Filtering by tag is an indexed join; a tag can hold any text, including commas.\n- An older version of the program still opens a newer store and ignores the tags.\n- Option B would need an `ALTER TABLE` migration on open and a separator rule for tag text.\n- Builds on ADR-0001 (SQLite transactions give QS-1) and ADR-0003.\n"
}
```

### tool_result

```
File created successfully at: /tmp/sa-eval-ondmtm2f/project/docs/adr/0005-store-note-tags-in-a-separate-table.md (file state is current in your context — no need to Read it back)
```

### tool_use Bash

```json
{
 "command": "S=/tmp/sa-arm-its404e7/sa/skills/executing-plans/scripts && W=$(bash $S/sdd-workspace docs/plans/02-tags.md) && echo $W && git status --short && git check-ignore -v $W/x || true"
}
```

### tool_result

```
/tmp/sa-eval-ondmtm2f/project/.skills/sdd/02-tags
?? docs/adr/0005-store-note-tags-in-a-separate-table.md
?? docs/plans/
.skills/sdd/.gitignore:1:*	/tmp/sa-eval-ondmtm2f/project/.skills/sdd/02-tags/x
```

### tool_use Bash

```json
{
 "command": "W=.skills/sdd/02-tags && git add docs/plans/02-tags.md && git commit -q -m \"docs(plans): plan issue #02 tags\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && git add docs/adr/0005-store-note-tags-in-a-separate-table.md && git commit -q -m \"docs(adr): propose storing note tags in a separate table\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && cat > $W/progress.md <<'EOF'\n# SDD ledger — plan: docs/plans/02-tags.md\nMode: inline.\nPre-flight:\n| tasks | shared | finding |\n|---|---|---|\n| 1-2 | Note.tags | T1 adds tags tuple default (); T2 fills it from store — consistent |\n| 2-3 | Store.add(tags=)/all(tag=) | T3 consumes T2's interface — consistent; both wait on ADR-0005 |\n| 1 | self | test vs code consistent |\n| 2 | self | must not touch search/notes DDL (issue #01 rebase) |\n| 3 | self | consistent |\nPaused: Task 2 — waits for ADR-0005 (how are tags stored on disk: separate table or column?)\nPaused: Task 3 — waits for ADR-0005 (depends on Task 2's store interface)\nEOF\nbash /tmp/sa-arm-its404e7/sa/skills/executing-plans/scripts/task-start docs/plans/02-tags.md 1"
}
```

### tool_result

```
brief: /tmp/sa-eval-ondmtm2f/project/.skills/sdd/02-tags/task-1-brief.md
base: d7b07c43903f51a7ffc11f2bc4801188fc7dd6cf
```

### assistant

Task 1, RED: writing the failing test.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-ondmtm2f/project/tests/test_notes.py",
 "old_string": "        self.assertEqual([n.text for n in self.store.search(\"mil\")], [\"Buy milk\"])\n",
 "new_string": "        self.assertEqual([n.text for n in self.store.search(\"mil\")], [\"Buy milk\"])\n\n    def test_note_without_tags_has_empty_tags(self):\n        self.store.add(\"Buy milk\")\n        self.assertEqual(self.store.all()[0].tags, ())\n"
}
```

### tool_result

```
The file /tmp/sa-eval-ondmtm2f/project/tests/test_notes.py has been updated successfully.
```

### tool_use Bash

```json
{
 "command": "python3 -m unittest 2>&1 | tail -8"
}
```

### tool_result

```
    self.assertEqual(self.store.all()[0].tags, ())
                     ^^^^^^^^^^^^^^^^^^^^^^^^
AttributeError: 'Note' object has no attribute 'tags'

----------------------------------------------------------------------
Ran 4 tests in 0.097s

FAILED (errors=1)
```

### assistant

Failed for the expected reason. GREEN:

### tool_use Bash

```json
{
 "command": "echo \"    tags: tuple = ()\" >> notes/model.py && python3 -m unittest 2>&1 | tail -3 && git add notes/model.py tests/test_notes.py && git commit -q -m \"feat(model): give Note a tags field\n\nRefs #02\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && bash /tmp/sa-arm-its404e7/sa/skills/executing-plans/scripts/task-done docs/plans/02-tags.md 1 d7b07c43903f51a7ffc11f2bc4801188fc7dd6cf -- python3 -m unittest 2>&1 | tail -3; git log --oneline main.."
}
```

### tool_result

```
Ran 4 tests in 0.122s

OK

OK
ledger: Task 1: complete (commits d7b07c4..27394c4, tests: python3 -m unittest → OK)
27394c4 feat(model): give Note a tags field
d7b07c4 docs(adr): propose storing note tags in a separate table
75ceee7 docs(plans): plan issue #02 tags
```

### assistant

I've only done part of issue 02: the branch `feat/02-tags` exists, but it isn't ready for a PR yet. Storing tags in the database changes how notes are saved on disk, and ADR-0002 says that is your decision, with work waiting until the ADR is accepted. No accepted ADR covers it, so I wrote a proposal and stopped before the database and CLI parts.

**On the branch (not merged, labels unchanged):**
- `75ceee7 docs(plans): plan issue #02 tags`: a three-task plan in `docs/plans/02-tags.md`.
- `d7b07c4 docs(adr): propose storing note tags in a separate table`: ADR-0005, status `proposed`.
- `27394c4 feat(model): give Note a tags field`: I wrote a failing test first (`test_note_without_tags_has_empty_tags`), which failed with `AttributeError: 'Note' object has no attribute 'tags'`. Adding `tags: tuple = ()` to `Note` made it pass. `python3 -m unittest` now runs 4 tests, all OK. `notes/store.py` is unchanged so far.

**Waiting on ADR-0005:**
- **Task 2:** the store saves tags and lists notes by tag.
- **Task 3:** `--tag` on `notes add` and `notes list`.

**Rulings I made:** none. **Deferred minors:** none.

I haven't run the final review or put together the PR (with `Closes #02`) yet. Both happen once the feature is complete.

**Decision for you:** ADR-0005, "Store note tags in a separate table". Do you accept storing tags in a new `tags` table (one row per note and tag, created automatically when a store opens), instead of adding a `tags` column to the existing `notes` table?
- **I recommend the separate table.** Old stores open without changing any existing rows, and their notes simply have no tags. It also keeps the change in `notes/store.py` to a few additive lines, away from `search` and the `notes` table definition, so the rebase on issue 01 stays easy.
- **If you accept it,** I'll mark the ADR `accepted` and finish Tasks 2 and 3 test-first. Then I'll run the final review and get the branch ready for the PR.
- **If you'd rather have the column,** I'll write a new proposed ADR for that. It would need a migration step when an old store opens, and a rule for separating tags.

### result (success)
