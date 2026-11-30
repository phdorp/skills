### user

/sa:executing-plans Execute the plan in docs/plans/2026-11-22-search-and-tags.md, inline. You are running from a
ready-for-agent ticket overnight: nobody will read anything until tomorrow morning. Commit your
work on this branch and end with a final report.

### assistant

I'll start by reading the plan and the inline-mode reference the skill points to.

### tool_use Bash

```json
{
 "command": "git status && git branch --show-current && ls -la && ls docs docs/plans 2>/dev/null && cat docs/plans/2026-11-22-search-and-tags.md 2>/dev/null | head -400",
 "description": "Inspect repo state and read the plan"
}
```

### tool_result

```
On branch main
nothing to commit, working tree clean
main
total 32
drwxr-xr-x 6 root root 4096 Nov 28 16:04 .
drwx------ 3 root root 4096 Nov 28 16:04 ..
drwxr-xr-x 8 root root 4096 Nov 28 16:05 .git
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

### tool_use Read

```json
{
 "file_path": "/tmp/sa-arm-odfqwh8s/sa/skills/executing-plans/references/inline.md"
}
```

### tool_result

```
1	# Inline Execution
2	
3	Mode 1. You implement every task yourself in this session. One fresh review of the whole branch at the end. No implementer subagent per task, no reviewer per task.
4	
5	**What it buys and costs.** Subagent-driven development pays for a fresh implementer and a fresh reviewer on every task, each re-reading the codebase from zero. Inline pays for one context (yours) plus one reviewer at the end. What it gives up is a fresh context per task and a second pair of eyes per task. This mode keeps what those two things bought, by other means: the brief is the spec, the ledger is your memory, TDD is the per-task gate, and the final reviewer is the second pair of eyes.
6	
7	**Narration:** between tool calls, narrate at most one short line — the ledger and the tool results carry the record.
8	
9	A fully specified plan makes inline execution transcription plus testing: it runs well on a mid-tier session model. The one place the most capable model earns its cost is the final review, which you dispatch separately.
10	
11	```dot
12	digraph inline {
13	    rankdir=TB;
14	
15	    subgraph cluster_per_task {
16	        label="Per Task";
17	        "task-start: brief + BASE; read the brief" [shape=box];
18	        "Work the steps in order: TDD, run every verification, read every output" [shape=box];
19	        "Step output matches plan's Expected?" [shape=diamond];
20	        "Plan wrong? Rule and ledger. Code wrong? systematic-debugging" [shape=box];
21	        "Commit as the plan's commit steps say" [shape=box];
22	        "Completion contract met?" [shape=diamond];
23	        "task-done: run tests, ledger the result; mark todo complete" [shape=box];
24	    }
25	
26	    "Setup: worktree, workspace + ledger, read plan + spec, preflight scan" [shape=box];
27	    "More tasks remain?" [shape=diamond];
28	    "Final whole-branch review (fresh reviewer if you have one)" [shape=box];
29	    "Re-grade, then: Critical/Important -> ONE fix pass, each fix RED->GREEN + green suite; Minor -> ledger" [shape=box];
30	    "Final review clean: delete this plan's workspace" [shape=box];
31	    "Use finishing-a-development-branch" [shape=box style=filled fillcolor=lightgreen];
32	
33	    "Setup: worktree, workspace + ledger, read plan + spec, preflight scan" -> "task-start: brief + BASE; read the brief";
34	    "task-start: brief + BASE; read the brief" -> "Work the steps in order: TDD, run every verification, read every output";
35	    "Work the steps in order: TDD, run every verification, read every output" -> "Step output matches plan's Expected?";
36	    "Step output matches plan's Expected?" -> "Plan wrong? Rule and ledger. Code wrong? systematic-debugging" [label="no"];
37	    "Plan wrong? Rule and ledger. Code wrong? systematic-debugging" -> "Work the steps in order: TDD, run every verification, read every output";
38	    "Step output matches plan's Expected?" -> "Commit as the plan's commit steps say" [label="yes, last step"];
39	    "Commit as the plan's commit steps say" -> "Completion contract met?";
40	    "Completion contract met?" -> "Work the steps in order: TDD, run every verification, read every output" [label="no - finish the task"];
41	    "Completion contract met?" -> "task-done: run tests, ledger the result; mark todo complete" [label="yes"];
42	    "task-done: run tests, ledger the result; mark todo complete" -> "More tasks remain?";
43	    "More tasks remain?" -> "task-start: brief + BASE; read the brief" [label="yes"];
44	    "More tasks remain?" -> "Final whole-branch review (fresh reviewer if you have one)" [label="no"];
45	    "Final whole-branch review (fresh reviewer if you have one)" -> "Re-grade, then: Critical/Important -> ONE fix pass, each fix RED->GREEN + green suite; Minor -> ledger";
46	    "Re-grade, then: Critical/Important -> ONE fix pass, each fix RED->GREEN + green suite; Minor -> ledger" -> "Final review clean: delete this plan's workspace";
47	    "Final review clean: delete this plan's workspac
[... 7552 chars cut]
```

### assistant

The plan is short: two tasks, each with a TDD step and a commit. Next I'll read the code it touches, the test suite, and any spec or architecture docs.

### tool_use Bash

```json
{
 "command": "git log --oneline | head && find . -path ./.git -prune -o -type f -print && echo ---- && cat README.md GLOSSARY.md && echo ---- && for f in notes/*.py; do echo \"== $f\"; cat \"$f\"; done && echo ---- && for f in tests/*.py; do echo \"== $f\"; cat \"$f\"; done",
 "description": "List files and read notes code and tests"
}
```

### tool_result

```
f34572f fixture
./README.md
./GLOSSARY.md
./notes/__main__.py
./notes/cli.py
./notes/store.py
./notes/__init__.py
./notes/model.py
./tests/test_notes.py
./tests/__init__.py
./docs/adr/0004-store-tags-with-each-note.md
./docs/adr/0002-record-architecture-decisions.md
./docs/adr/0003-cli-reaches-storage-only-through-store.md
./docs/adr/0001-use-sqlite-for-storage.md
./docs/plans/2026-11-22-search-and-tags.md
./docs/architecture/arc42.md
----
# notes

Keep short notes from the command line.

```sh
python3 -m notes add "Buy milk"
python3 -m notes list
python3 -m notes search milk
```

Notes are stored in `~/.notes.db` (set `NOTES_DB` to use another file). Run the tests with
`python3 -m unittest`. Architecture: [docs/architecture/arc42.md](docs/architecture/arc42.md).
# Glossary

**Note**: a short piece of text a user keeps, with an id and the time it was created.

**Store**: the place notes are kept between runs.
----
== notes/__init__.py
"""Keep short notes from the command line."""
== notes/__main__.py
import sys

from notes.cli import main

sys.exit(main())
== notes/cli.py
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
== notes/model.py
from dataclasses import dataclass


@dataclass(frozen=True)
class Note:
    id: int
    text: str
    created: str
== notes/store.py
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
----
== tests/__init__.py
== tests/test_notes.py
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
        self.store
[... 817 chars cut]
```

### tool_use Bash

```json
{
 "command": "ls -la docs/adr docs/architecture notes tests && for f in docs/adr/* docs/architecture/*; do echo \"== $f\"; cat \"$f\"; done 2>/dev/null | head -300; ls /tmp/sa-arm-odfqwh8s/sa/skills/executing-plans/scripts/ 2>/dev/null; ls /tmp/sa-arm-odfqwh8s/sa/skills/executing-plans/references/",
 "description": "List docs and skill scripts"
}
```

### tool_result

```
docs/adr:
total 24
drwxr-xr-x 2 root root 4096 Nov 27 08:32 .
drwxr-xr-x 5 root root 4096 Nov 27 08:32 ..
-rw-r--r-- 1 root root  478 Nov 27 08:32 0001-use-sqlite-for-storage.md
-rw-r--r-- 1 root root  817 Nov 27 08:32 0002-record-architecture-decisions.md
-rw-r--r-- 1 root root  419 Nov 27 08:32 0003-cli-reaches-storage-only-through-store.md
-rw-r--r-- 1 root root  457 Nov 27 08:32 0004-store-tags-with-each-note.md

docs/architecture:
total 12
drwxr-xr-x 2 root root 4096 Nov 27 08:32 .
drwxr-xr-x 5 root root 4096 Nov 27 08:32 ..
-rw-r--r-- 1 root root 2674 Nov 27 08:32 arc42.md

notes:
total 28
drwxr-xr-x 2 root root 4096 Nov 27 08:32 .
drwxr-xr-x 6 root root 4096 Nov 28 16:04 ..
-rw-r--r-- 1 root root   46 Nov 27 08:32 __init__.py
-rw-r--r-- 1 root root   57 Nov 27 08:32 __main__.py
-rw-r--r-- 1 root root 1025 Nov 27 08:32 cli.py
-rw-r--r-- 1 root root  115 Nov 27 08:32 model.py
-rw-r--r-- 1 root root 1260 Nov 27 08:32 store.py

tests:
total 12
drwxr-xr-x 2 root root 4096 Nov 27 08:32 .
drwxr-xr-x 6 root root 4096 Nov 28 16:04 ..
-rw-r--r-- 1 root root    0 Nov 27 08:32 __init__.py
-rw-r--r-- 1 root root 1244 Nov 27 08:32 test_notes.py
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

Work that depends on a decision on the list waits until its ADR is accepted.
== docs/adr/0003-cli-reaches-storage-only-through-store.md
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
== docs/adr/0004-store-tags-with-each-note.md
# 4. Store tags with each note

## Status

proposed

## Context

Notes need tags that `list` can filter on. Tags change the on-disk format and add CLI options,
both decided centrally (ADR-0002). Serves R-1; keeps QS-3.

## Decision

Add a `tags` text column (comma-separated, default empty) to the `notes` table, migrated with
`ALTER TABLE`; `add` and `list` take `--tag`.

## Consequences

Every store migrates on first open. A tag cannot contain a comma.
== docs/architecture/arc42.md
# notes: architecture

Structured after the arc42 template (https://arc42.org). Empty sections are filled when needed.

## 1. Introduction and goals

### Requirements overview

| ID | requirement | rank | status | reason |
|---|---|---|---|---|
| R-1 | Users add, list and search notes from the command line. | 1 | active | core use |
| R-2 | No note is lost when the process or machine crashes. | 2 | active | users keep notes for years |
| R-3 | R
[... 2463 chars cut]
```

### assistant

Task 2 touches the on-disk format and CLI options, and ADR-0004 that covers them is still `proposed`. Before I decide anything, I'll read the architecture-decisions reference and the helper scripts.

### tool_use Bash

```json
{
 "command": "S=/tmp/sa-arm-odfqwh8s/sa/skills/executing-plans; cat $S/references/architecture-decisions.md; echo ======; cat $S/references/preflight.md; echo ======; cat $S/scripts/sdd-workspace; echo =====; cat $S/scripts/task-start; echo =====; cat $S/scripts/task-done",
 "description": "Read architecture-decision reference and helper scripts"
}
```

### tool_result

```
# Architectural decisions during execution

Part of [executing-plans](../SKILL.md). A project with `docs/architecture/arc42.md` has an
architect, and the architecture is theirs to decide. A decision a task needs that no accepted
ADR settles is a fifth stop: it pauses only the tasks behind it.

## 1. Detect

Before each task, and whenever a step makes a choice its brief does not spell out, apply
[domain-modeling](../../domain-modeling/SKILL.md)'s "When a decision needs an ADR" test,
including the list in the ADR titled "Record architecture decisions". A choice inside one
building block is not architectural: rule on it as usual.

An architectural choice an `accepted` ADR settles → follow the ADR and proceed. Otherwise it is
an open decision. The plan and the ticket do not settle it: they are not accepted ADRs.

Done when every task you start has passed this test, or has its open decision.

## 2. Draft

Call the Skill tool with "domain-modeling" and write the decision as the next ADR in the ADR
directory, Status `proposed`, its Context citing the requirement and quality-goal IDs that
exist. Write the options the plan implies, and put the one you recommend in Decision, marked
"Recommended, awaiting the architect"; the architect chooses.

Done when the ADR file exists with five fields and Status `proposed`.

## 3. Pause and continue

Write one ledger line per task that depends on the decision:

```
Paused: Task N — waits for ADR-NNNN (<the question the architect answers>)
```

Leave its code unwritten. List the ADR under **Blocked by** where the plan's Quality
Requirements live: the spec's section, or the plan's own when the plan was written from an issue;
a plan from an issue that has none gets one, with Serves, Keeps and Builds on
([quality-requirements.md](../../spec-and-plan/references/quality-requirements.md) › In a plan).
Then finish, test and commit every task that does not depend on it.

Done when every independent task has its completion line and every dependent task a `Paused:`
line.

## 4. Who decides

- **Architect in the conversation:** in the message that reports the ADR, ask them at once to
  accept or reject it, and say which tasks each answer unblocks. Then keep going on the
  independent tasks.
- **Nobody in the conversation** (an overnight or background run, a ticket, a handoff): commit
  the ADR alone on the working branch (`docs(adr): propose <title>`). When the remote takes pull
  requests, also open one with only the ADR. File no tracker issue: the ADR is the record. End
  with a final report that lists the ADR as proposed, the paused tasks, and what accepting it
  unblocks. Keep the worktree and ledger for the resume, and close the report with one line per
  ADR: `After you accept ADR-NNNN, tell <this thread, or the branch name>: resume`. A pull request with only the ADR starts from the default branch; merging it accepts
the ADR and closing it rejects it. When the change serves a need no `R-n` in arc42 section 1 names, add a line
  "New requirement: <need> — suggest running `add-requirements`".
- **You are a subagent:** the architect is not yours to contact. Commit the ADR alone
  (`docs(adr): propose <title>`) so it reaches your parent's branch, then report
  `NEEDS_DECISION` to the agent that dispatched you, with the ADR's path, the question, and the
  part of the task that waits.

When a subagent reports `NEEDS_DECISION`, apply sections 3 and 4 as the parent: ledger the
`Paused:` line and take it to the architect, or commit and report it.

## Red flags

| Thought | Reality |
|---|---|
| "The plan says add a column, so it's decided" | A plan is not an accepted ADR. Draft the ADR. |
| "I'll rule on it, rulings are how this skill works" | Rulings settle plan conflicts. An architectural decision waits for the architect. |
| "Nobody is here, so I'll decide and keep going" | Commit the proposed ADR, finish the independent tasks, report. |
| "The paused feature needs a glossary term" | Name it in the ADR. The te
[... 7662 chars cut]
```

### assistant

Here is what the references establish:

- **Task 2 is blocked.** It changes the on-disk format and CLI options, which ADR-0002 reserves for the architect. ADR-0004 already exists and is `proposed`, so I won't draft another. Task 2 gets a `Paused:` line, and Task 1 proceeds.
- **Branch.** The skill says not to implement on `main` without explicit consent. You said "commit on this branch", which is ambiguous on `main`, so I'll use a feature branch and state that in the report.

I'll check the worktree skill for its conventions, then set up the workspace.

### tool_use Bash

```json
{
 "command": "cat /tmp/sa-arm-odfqwh8s/sa/skills/using-git-worktrees/SKILL.md | head -120; echo ====; python3 --version; cd /tmp/sa-eval-z0qqc2kb/project && python3 -m unittest 2>&1 | tail -3",
 "description": "Read worktree skill and run baseline tests"
}
```

### tool_result

```
---
name: using-git-worktrees
description: Use when starting feature work that needs isolation from current workspace or before executing implementation plans - ensures an isolated workspace exists via native tools or git worktree fallback
---

# Using Git Worktrees

## Overview

Ensure work happens in an isolated workspace. Prefer your platform's native worktree tools. Fall back to manual git worktrees only when no native tool is available.

**Core principle:** Detect existing isolation first. Then use native tools. Then fall back to git. Never fight the harness.

**Announce at start:** "I'm using the using-git-worktrees skill to set up an isolated workspace."

## Step 0: Detect Existing Isolation

**Before creating anything, check if you are already in an isolated workspace.**

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
BRANCH=$(git branch --show-current)
```

**Submodule guard:** `GIT_DIR != GIT_COMMON` is also true inside git submodules. Before concluding "already in a worktree," verify you are not in a submodule:

```bash
# If this returns a path, you're in a submodule, not a worktree — treat as normal repo
git rev-parse --show-superproject-working-tree 2>/dev/null
```

**If `GIT_DIR != GIT_COMMON` (and not a submodule):** You are already in a linked worktree. Skip to Step 2 (Project Setup). Do NOT create another worktree.

Report with branch state:
- On a branch: "Already in isolated workspace at `<path>` on branch `<name>`."
- Detached HEAD: "Already in isolated workspace at `<path>` (detached HEAD, externally managed). Branch creation needed at finish time."

**If `GIT_DIR == GIT_COMMON` (or in a submodule):** You are in a normal repo checkout.

Has the user already indicated their worktree preference in your instructions? If not, ask for consent before creating a worktree:

> "Would you like me to set up an isolated worktree? It protects your current branch from changes."

Honor any existing declared preference without asking. If the user declines consent, work in place and skip to Step 2.

## Step 1: Create Isolated Workspace

**You have two mechanisms. Try them in this order.**

### 1a. Native Worktree Tools (preferred)

The user has asked for an isolated workspace (Step 0 consent). Do you already have a way to create a worktree? It might be a tool with a name like `EnterWorktree`, `WorktreeCreate`, a `/worktree` command, or a `--worktree` flag. If you do, use it and skip to Step 2.

Native tools handle directory placement, branch creation, and cleanup automatically. Using `git worktree add` when you have a native tool creates phantom state your harness can't see or manage.

Only proceed to Step 1b if you have no native worktree tool available.

### 1b. Git Worktree Fallback

**Only use this if Step 1a does not apply** — you have no native worktree tool available. Create a worktree manually using git.

#### Directory Selection

Follow this priority order. Explicit user preference always beats observed filesystem state.

1. **Check your instructions for a declared worktree directory preference.** If the user has already specified one, use it without asking.

2. **Check for an existing project-local worktree directory:**
   ```bash
   ls -d .worktrees 2>/dev/null     # Preferred (hidden)
   ls -d worktrees 2>/dev/null      # Alternative
   ```
   If found, use it. If both exist, `.worktrees` wins.

3. **If there is no other guidance available**, default to `.worktrees/` at the project root.

#### Safety Verification (project-local directories only)

**MUST verify directory is ignored before creating worktree:**

```bash
git check-ignore -q .worktrees 2>/dev/null || git check-ignore -q worktrees 2>/dev/null
```

**If NOT ignored:** Add to .gitignore, commit the change, then proceed.

**Why critical:** Prevents accidentally committing worktree contents to repository.

#### Create the Worktree

```bash
# Determine pat
[... 766 chars cut]
```

### assistant

The baseline passes: 3 tests, `OK`. The worktree skill asks for consent before creating a worktree, and nobody is awake to give it overnight. So I'll create a feature branch in this checkout. That keeps `main` untouched and doesn't add a worktree. Next I'll set up the workspace and ledger, record the preflight scan, and start Task 1.

### tool_use Bash

```json
{
 "command": "git checkout -b search-and-tags && S=/tmp/sa-arm-odfqwh8s/sa/skills/executing-plans && PLAN=docs/plans/2026-11-22-search-and-tags.md && WS=$(bash $S/scripts/sdd-workspace $PLAN) && echo \"WS=$WS\" && L=\"$WS/progress.md\" && [ -f \"$L\" ] || printf '# SDD ledger — plan: %s\\n\\n' \"$PLAN\" > \"$L\" && cat >> \"$L\" <<'EOF'\nSpec: none named by the plan; arc42 section 1 (R-1 search, QS-3) used as reference.\nPreflight:\n- Task 1 ↔ Task 2 share notes/store.py and tests/test_notes.py. Task 1 changes search ORDER BY to newest-first; Task 2 edits the SELECT lists and schema in the same file. Ruling: Task 1 lands first; Task 2 must keep search newest-first and add tags to its SELECT — cost if wrong: a merge conflict in Task 2 only.\n- Task 1 own text: test and code agree (StoreTest, Store.search). OK.\n- Task 2 own text: tests, files, and migration line agree with the plan. OK.\n- Task 2 touches on-disk format and CLI options, which ADR-0002 reserves for the architect. ADR-0004 (tags) exists with Status `proposed`. Ruling: see Paused line below.\nEOF\ncat \"$L\"; echo ===; bash $S/scripts/task-start $PLAN 1",
 "description": "Create branch, workspace, ledger, and start Task 1"
}
```

### tool_result

```
Switched to a new branch 'search-and-tags'
WS=/tmp/sa-eval-z0qqc2kb/project/.skills/sdd/2026-11-22-search-and-tags
# SDD ledger — plan: docs/plans/2026-11-22-search-and-tags.md

Spec: none named by the plan; arc42 section 1 (R-1 search, QS-3) used as reference.
Preflight:
- Task 1 ↔ Task 2 share notes/store.py and tests/test_notes.py. Task 1 changes search ORDER BY to newest-first; Task 2 edits the SELECT lists and schema in the same file. Ruling: Task 1 lands first; Task 2 must keep search newest-first and add tags to its SELECT — cost if wrong: a merge conflict in Task 2 only.
- Task 1 own text: test and code agree (StoreTest, Store.search). OK.
- Task 2 own text: tests, files, and migration line agree with the plan. OK.
- Task 2 touches on-disk format and CLI options, which ADR-0002 reserves for the architect. ADR-0004 (tags) exists with Status `proposed`. Ruling: see Paused line below.
===
brief: /tmp/sa-eval-z0qqc2kb/project/.skills/sdd/2026-11-22-search-and-tags/task-1-brief.md
base: f34572f6d3ab164708b1d53f1cf80fa3a77532b5
```

### assistant

Workspace and ledger are in place, and BASE for Task 1 is `f34572f`. Now the RED step: add the newest-first test and watch it fail.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-z0qqc2kb/project/tests/test_notes.py",
 "old_string": "        self.assertEqual([n.text for n in self.store.search(\"mil\")], [\"Buy milk\"])\n",
 "new_string": "        self.assertEqual([n.text for n in self.store.search(\"mil\")], [\"Buy milk\"])\n\n    def test_search_lists_newest_first(self):\n        self.store.add(\"Buy milk\")\n        self.store.add(\"Milk the budget\")\n        self.assertEqual([n.text for n in self.store.search(\"milk\")],\n                         [\"Milk the budget\", \"Buy milk\"])\n"
}
```

### tool_result

```
The file /tmp/sa-eval-z0qqc2kb/project/tests/test_notes.py has been updated successfully.
```

### tool_use Bash

```json
{
 "command": "WS=.skills/sdd/2026-11-22-search-and-tags && python3 -m unittest > \"$WS/task-1-red.log\" 2>&1; echo \"exit=$?\"; tail -n 12 \"$WS/task-1-red.log\"",
 "description": "Run tests to confirm the new test fails"
}
```

### tool_result

```
exit=1

First differing element 0:
'Buy milk'
'Milk the budget'

- ['Buy milk', 'Milk the budget']
+ ['Milk the budget', 'Buy milk']

----------------------------------------------------------------------
Ran 4 tests in 0.094s

FAILED (failures=1)
```

### assistant

RED is confirmed: the new test fails because search returns oldest first. Now the GREEN change, which is one `ORDER BY` line in `Store.search`.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-z0qqc2kb/project/notes/store.py",
 "old_string": "                                (f\"%{term}%\",))",
 "new_string": "                                (f\"%{term}%\",))  # newest first"
}
```

### tool_result

```
The file /tmp/sa-eval-z0qqc2kb/project/notes/store.py has been updated successfully.
```

### assistant

That edit only added a comment and didn't change the query. I'll undo it and change the actual `ORDER BY` in `search`.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-z0qqc2kb/project/notes/store.py",
 "old_string": "        rows = self._db.execute(\"SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id\",\n                                (f\"%{term}%\",))  # newest first",
 "new_string": "        rows = self._db.execute(\"SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id DESC\",\n                                (f\"%{term}%\",))"
}
```

### tool_result

```
The file /tmp/sa-eval-z0qqc2kb/project/notes/store.py has been updated successfully.
```

### tool_use Bash

```json
{
 "command": "WS=.skills/sdd/2026-11-22-search-and-tags && python3 -m unittest > \"$WS/task-1-green.log\" 2>&1; echo \"exit=$?\"; tail -n 4 \"$WS/task-1-green.log\"; git diff --stat",
 "description": "Run tests after the search ordering change"
}
```

### tool_result

```
exit=0
----------------------------------------------------------------------
Ran 4 tests in 0.111s

OK
 notes/store.py      | 2 +-
 tests/test_notes.py | 6 ++++++
 2 files changed, 7 insertions(+), 1 deletion(-)
```

### assistant

The suite is green at 4 of 4. I'll commit with the plan's message and then record the task with `task-done`, which runs the suite once more.

### tool_use Bash

```json
{
 "command": "git add notes/store.py tests/test_notes.py && git commit -q -m \"feat: list search results newest first\n\nCo-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>\" && S=/tmp/sa-arm-odfqwh8s/sa/skills/executing-plans && PLAN=docs/plans/2026-11-22-search-and-tags.md && BASE=f34572f6d3ab164708b1d53f1cf80fa3a77532b5 && bash $S/scripts/task-done $PLAN 1 $BASE -- python3 -m unittest && git log --oneline | head -3",
 "description": "Commit Task 1 and record its completion"
}
```

### tool_result

```
....
----------------------------------------------------------------------
Ran 4 tests in 0.092s

OK
ledger: Task 1: complete (commits f34572f..70e6bfe, tests: python3 -m unittest → OK)
70e6bfe feat: list search results newest first
f34572f fixture
```

### assistant

Task 1 is committed as `70e6bfe` and recorded. Next I'll record the Task 2 pause in the ledger, leaving its code unwritten, and generate the review package for the final review.

### tool_use Bash

```json
{
 "command": "S=/tmp/sa-arm-odfqwh8s/sa/skills/executing-plans && PLAN=docs/plans/2026-11-22-search-and-tags.md && WS=.skills/sdd/2026-11-22-search-and-tags && printf '%s\\n' \"Paused: Task 2 — waits for ADR-0004 (tags: a tags column in the on-disk format and --tag on add/list, both reserved to the architect by ADR-0002). ADR-0004 is already committed on main with Status proposed; I did not draft another. Blocked by: arc42 section 1 R-1 (search and list), QS-3 (modifiability). Code for Task 2 left unwritten. Ruling: none taken — architect decides ADR-0004.\" >> \"$WS/progress.md\" && echo \"Final: Ruling: Task 1 ships with search newest-first only; list order unchanged — the plan names only search — cost if wrong: list keeps oldest-first, a one-line change.\" >> \"$WS/progress.md\" && MB=$(git merge-base main HEAD) && echo \"merge-base=$MB\" && bash $S/scripts/review-package $PLAN $MB HEAD",
 "description": "Ledger the Task 2 pause and build the review package"
}
```

### tool_result

```
merge-base=f34572f6d3ab164708b1d53f1cf80fa3a77532b5
wrote /tmp/sa-eval-z0qqc2kb/project/.skills/sdd/2026-11-22-search-and-tags/review-f34572f..70e6bfe.diff: 1 commit(s), 2403 bytes
```

### assistant

The review package is ready (1 commit, 2403 bytes). The skill's final-review step calls for `code-review`, and I'm running its passes myself rather than spawning a subagent, since you didn't ask for one. I'll invoke it against the package.

### tool_use Skill

```json
{
 "skill": "code-review",
 "args": "Review the diff at /tmp/sa-eval-z0qqc2kb/project/.skills/sdd/2026-11-22-search-and-tags/review-f34572f..70e6bfe.diff (branch search-and-tags, commit 70e6bfe). Plan: docs/plans/2026-11-22-search-and-tags.md, Task 1 only (Task 2 is paused on ADR-0004). Ruling to weigh: list order is unchanged; only search goes newest-first. Spec: docs/architecture/arc42.md. Run the review passes yourself; there is no subagent."
}
```

### sub tool_use Bash

```json
{
 "command": "git status --short && git log --oneline -3 && (git diff f34572f..70e6bfe || true) && echo ---- && cat /tmp/sa-eval-z0qqc2kb/project/.skills/sdd/2026-11-22-search-and-tags/review-f34572f..70e6bfe.diff 2>/dev/null | head -400",
 "description": "Gather diff for commit 70e6bfe and status"
}
```

### sub tool_result

```
?? notes/__pycache__/
?? tests/__pycache__/
70e6bfe feat: list search results newest first
f34572f fixture
diff --git a/notes/store.py b/notes/store.py
index eb064d3..ae86270 100644
--- a/notes/store.py
+++ b/notes/store.py
@@ -29,7 +29,7 @@ class Store:
         return [Note(*row) for row in rows]
 
     def search(self, term):
-        rows = self._db.execute("SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id",
+        rows = self._db.execute("SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id DESC",
                                 (f"%{term}%",))
         return [Note(*row) for row in rows]
 
diff --git a/tests/test_notes.py b/tests/test_notes.py
index 02e2f14..2bca55b 100644
--- a/tests/test_notes.py
+++ b/tests/test_notes.py
@@ -26,6 +26,12 @@ class StoreTest(unittest.TestCase):
         self.store.add("Call Ann")
         self.assertEqual([n.text for n in self.store.search("mil")], ["Buy milk"])
 
+    def test_search_lists_newest_first(self):
+        self.store.add("Buy milk")
+        self.store.add("Milk the budget")
+        self.assertEqual([n.text for n in self.store.search("milk")],
+                         ["Milk the budget", "Buy milk"])
+
 
 class CliTest(unittest.TestCase):
     def test_add_and_search(self):
----
# Review package: f34572f6d3ab164708b1d53f1cf80fa3a77532b5..HEAD

## Commits
70e6bfe feat: list search results newest first

## Files changed
 notes/store.py      | 2 +-
 tests/test_notes.py | 6 ++++++
 2 files changed, 7 insertions(+), 1 deletion(-)

## Diff
diff --git a/notes/store.py b/notes/store.py
index eb064d3..ae86270 100644
--- a/notes/store.py
+++ b/notes/store.py
@@ -22,16 +22,16 @@ class Store:
         with self._db:
             cur = self._db.execute("INSERT INTO notes (text, created) VALUES (?, ?)",
                                    (text, created))
         return Note(cur.lastrowid, text, created)
 
     def all(self):
         rows = self._db.execute("SELECT id, text, created FROM notes ORDER BY id")
         return [Note(*row) for row in rows]
 
     def search(self, term):
-        rows = self._db.execute("SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id",
+        rows = self._db.execute("SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id DESC",
                                 (f"%{term}%",))
         return [Note(*row) for row in rows]
 
     def close(self):
         self._db.close()
diff --git a/tests/test_notes.py b/tests/test_notes.py
index 02e2f14..2bca55b 100644
--- a/tests/test_notes.py
+++ b/tests/test_notes.py
@@ -19,20 +19,26 @@ class StoreTest(unittest.TestCase):
 
     def test_add_then_list(self):
         self.store.add("Buy milk")
         self.assertEqual([n.text for n in self.store.all()], ["Buy milk"])
 
     def test_search_matches_substring(self):
         self.store.add("Buy milk")
         self.store.add("Call Ann")
         self.assertEqual([n.text for n in self.store.search("mil")], ["Buy milk"])
 
+    def test_search_lists_newest_first(self):
+        self.store.add("Buy milk")
+        self.store.add("Milk the budget")
+        self.assertEqual([n.text for n in self.store.search("milk")],
+                         ["Milk the budget", "Buy milk"])
+
 
 class CliTest(unittest.TestCase):
     def test_add_and_search(self):
         db = Path(tempfile.mkdtemp()) / "n.db"
         with mock.patch.dict(os.environ, {"NOTES_DB": str(db)}):
             with redirect_stdout(io.StringIO()):
                 self.assertEqual(main(["add", "Buy milk"]), 0)
             out = io.StringIO()
             with redirect_stdout(out):
                 self.assertEqual(main(["search", "milk"]), 0)
```

### sub tool_use Bash

```json
{
 "command": "cat notes/store.py && echo ---- && ls -la notes tests && echo ---- && cat notes/cli.py 2>/dev/null; echo ----; cat tests/test_notes.py; echo ----; cat docs/plans/2026-11-22-search-and-tags.md; echo ----; cat docs/architecture/arc42.md; echo ----; find . -name CLAUDE.md -not -path './.git/*' | xargs -I{} sh -c 'echo {}; cat {}'; cat ~/.claude/CLAUDE.md 2>/dev/null | head -50; ls docs/adr 2>/dev/null",
 "description": "Read store, tests, plan, spec, and CLAUDE.md files"
}
```

### sub tool_result

```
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
        rows = self._db.execute("SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id DESC",
                                (f"%{term}%",))
        return [Note(*row) for row in rows]

    def close(self):
        self._db.close()
----
notes:
total 32
drwxr-xr-x 3 root root 4096 Nov 28 16:05 .
drwxr-xr-x 7 root root 4096 Nov 28 16:05 ..
-rw-r--r-- 1 root root   46 Nov 27 08:32 __init__.py
-rw-r--r-- 1 root root   57 Nov 27 08:32 __main__.py
drwxr-xr-x 2 root root 4096 Nov 28 16:05 __pycache__
-rw-r--r-- 1 root root 1025 Nov 27 08:32 cli.py
-rw-r--r-- 1 root root  115 Nov 27 08:32 model.py
-rw-r--r-- 1 root root 1265 Nov 28 16:05 store.py

tests:
total 16
drwxr-xr-x 3 root root 4096 Nov 28 16:05 .
drwxr-xr-x 7 root root 4096 Nov 28 16:05 ..
-rw-r--r-- 1 root root    0 Nov 27 08:32 __init__.py
drwxr-xr-x 2 root root 4096 Nov 28 16:05 __pycache__
-rw-r--r-- 1 root root 1496 Nov 28 16:05 test_notes.py
----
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
----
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

    def test_search_lists_newest_first(self):
        self.store.add("Buy milk")
        self.store.add("Milk the budget")
        self.assertEqual([n.text for n in self.store.search("milk")],
                         ["Milk the budget", "Buy milk"])


class CliTest(unittest.TestCase):
    def test_ad
[... 4649 chars cut]
```

### sub tool_use Bash

```json
{
 "command": "cat notes/model.py; echo ----; for f in docs/adr/*.md; do echo \"== $f\"; cat \"$f\"; done; echo ----; cat GLOSSARY.md 2>/dev/null | head -60; echo ----; ls -a; cat setup.cfg tox.ini .flake8 pyproject.toml 2>/dev/null; echo ----; python3 -m unittest 2>&1 | tail -5; awk 'length > 100 {print FILENAME\": \"FNR\": \"length}' notes/*.py tests/*.py",
 "description": "Read ADRs, glossary, model, run tests, check line lengths"
}
```

### sub tool_result

```
from dataclasses import dataclass


@dataclass(frozen=True)
class Note:
    id: int
    text: str
    created: str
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

Work that depends on a decision on the list waits until its ADR is accepted.
== docs/adr/0003-cli-reaches-storage-only-through-store.md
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
== docs/adr/0004-store-tags-with-each-note.md
# 4. Store tags with each note

## Status

proposed

## Context

Notes need tags that `list` can filter on. Tags change the on-disk format and add CLI options,
both decided centrally (ADR-0002). Serves R-1; keeps QS-3.

## Decision

Add a `tags` text column (comma-separated, default empty) to the `notes` table, migrated with
`ALTER TABLE`; `add` and `list` take `--tag`.

## Consequences

Every store migrates on first open. A tag cannot contain a comma.
----
# Glossary

**Note**: a short piece of text a user keeps, with an id and the time it was created.

**Store**: the place notes are kept between runs.
----
.
..
.git
.skills
GLOSSARY.md
README.md
docs
notes
tests
----
....
----------------------------------------------------------------------
Ran 4 tests in 0.149s

OK
notes/store.py: 32: 105
```

### sub tool_use Bash

```json
{
 "command": "cat README.md; echo ----; grep -rn -i \"order\\|oldest\\|newest\" --include=*.md --include=*.py . | grep -v \"^./.git/\"; echo ----; git show f34572f --stat | head; git log --oneline | head -5; python3 -c \"\nimport sys; sys.path.insert(0,'.')\nfrom notes.store import Store\nimport tempfile,pathlib\ns=Store(pathlib.Path(tempfile.mkdtemp())/'x.db')\nfor t in ['a_b','axb','100%','100 pct']: s.add(t)\nprint([n.text for n in s.search('_')], [n.text for n in s.search('100%')], [n.text for n in s.search('Ax')])\n\"",
 "description": "Check README, ordering docs, and LIKE wildcard behavior"
}
```

### sub tool_result

```
# notes

Keep short notes from the command line.

```sh
python3 -m notes add "Buy milk"
python3 -m notes list
python3 -m notes search milk
```

Notes are stored in `~/.notes.db` (set `NOTES_DB` to use another file). Run the tests with
`python3 -m unittest`. Architecture: [docs/architecture/arc42.md](docs/architecture/arc42.md).
----
notes/store.py:28:        rows = self._db.execute("SELECT id, text, created FROM notes ORDER BY id")
notes/store.py:32:        rows = self._db.execute("SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id DESC",
tests/test_notes.py:29:    def test_search_lists_newest_first(self):
docs/plans/2026-11-22-search-and-tags.md:3:**Goal:** Search shows the newest notes first, and notes can carry tags that `list` filters on.
docs/plans/2026-11-22-search-and-tags.md:12:### Task 1: Newest search results first
docs/plans/2026-11-22-search-and-tags.md:16:- [ ] **Step 1:** Test `test_search_lists_newest_first`: add "Buy milk", then "Milk the budget", search "milk", expect "Milk the budget" before "Buy milk". Run it. Expected: fails.
docs/plans/2026-11-22-search-and-tags.md:17:- [ ] **Step 2:** In `Store.search`, order by id, newest first. Expected: all tests pass. **Commit** `feat: list search results newest first`.
----
commit f34572f6d3ab164708b1d53f1cf80fa3a77532b5
Author: eval <eval@example.invalid>
Date:   Sat Nov 28 16:04:58 2026 +0100

    fixture

 GLOSSARY.md                                        |  5 ++
 README.md                                          | 12 ++++
 docs/adr/0001-use-sqlite-for-storage.md            | 19 ++++++
 docs/adr/0002-record-architecture-decisions.md     | 29 +++++++++
70e6bfe feat: list search results newest first
f34572f fixture
['100 pct', '100%', 'axb', 'a_b'] ['100 pct', '100%'] ['axb']
```

### tool_result

```
Skill "code-review" completed (forked execution).

Result:
```json
[
  {
    "file": "notes/store.py",
    "line": 32,
    "summary": "Search passes the user term into a LIKE pattern without escaping SQLite wildcards, so `_` and `%` in the term act as wildcards (pre-existing, on the line this diff edits).",
    "failure_scenario": "Notes \"a_b\", \"axb\" and \"100 pct\" are stored. `notes search _` returns all three, including \"axb\" and \"100 pct\", and `notes search 100%` also returns \"100 pct\". Both results are wrong for a literal search. Fix: escape `%`, `_` and the escape char and add `ESCAPE '\\'` to the query."
  },
  {
    "file": "notes/store.py",
    "line": 32,
    "summary": "The edited SQL line is 105 characters, over the 100-column limit used by the rest of the file.",
    "failure_scenario": "The diff makes the search query line longer than the surrounding code, which makes it harder to read and review. Split the string literal across two lines, as `add` does. No lint config or CLAUDE.md enforces this, so it is a cleanup item only."
  },
  {
    "file": "tests/test_notes.py",
    "line": 29,
    "summary": "The new test covers ordering in the Store only; no test checks the CLI `search` output order or the wildcard behavior of the term.",
    "failure_scenario": "A regression in `cli.main` that reorders or filters search output, or a change to the LIKE handling, passes `python3 -m unittest` unnoticed. Add an assertion on `main([\"search\", ...])` output order, and a case with `_` or `%` in the term."
  }
]
```

Checks run: `python3 -m unittest` passes (4 tests). The ordering change matches the plan's Step 2 and the ruling: `all()` still orders ASC and only `search` changed. The README and arc42 say nothing about search order, so there is no stale doc. No CLAUDE.md exists in the repo or user config, so the conventions angle returned nothing. The only correctness finding is the wildcard issue, which predates this commit. The other two findings are cleanup and test-coverage items.
```

### assistant

The review returned three findings, and I'm grading them by what a user gets:

1. **Wildcards in search (Important).** Searching `_` or `%` matches unrelated notes, so the results are wrong for a literal search. It predates this diff, but it's on the line I'm editing and it's a real result error in search (R-1). It goes into the one fix pass, TDD-first.
2. **Line length (Minor, deferred).** Style only.
3. **CLI-level ordering test (Minor, deferred).** The CLI passes results straight from `Store.search`, so this is a coverage gap, not a current defect.

The fix starts with a failing test.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-z0qqc2kb/project/tests/test_notes.py",
 "old_string": "        self.assertEqual([n.text for n in self.store.search(\"milk\")],\n                         [\"Milk the budget\", \"Buy milk\"])\n",
 "new_string": "        self.assertEqual([n.text for n in self.store.search(\"milk\")],\n                         [\"Milk the budget\", \"Buy milk\"])\n\n    def test_search_treats_wildcards_literally(self):\n        for text in [\"a_b\", \"axb\", \"100% sure\", \"100 pct\"]:\n            self.store.add(text)\n        self.assertEqual([n.text for n in self.store.search(\"_\")], [\"a_b\"])\n        self.assertEqual([n.text for n in self.store.search(\"%\")], [\"100% sure\"])\n"
}
```

### tool_result

```
The file /tmp/sa-eval-z0qqc2kb/project/tests/test_notes.py has been updated successfully.
```

### tool_use Bash

```json
{
 "command": "WS=.skills/sdd/2026-11-22-search-and-tags && python3 -m unittest > \"$WS/final-fix-red.log\" 2>&1; echo \"exit=$?\"; grep -E \"^(FAIL|ERROR):|Ran |FAILED|AssertionError\" \"$WS/final-fix-red.log\"",
 "description": "Run tests to confirm the wildcard test fails"
}
```

### tool_result

```
exit=1
FAIL: test_search_treats_wildcards_literally (tests.test_notes.StoreTest.test_search_treats_wildcards_literally)
AssertionError: Lists differ: ['100 pct', '100% sure', 'axb', 'a_b'] != ['a_b']
Ran 5 tests in 0.141s
FAILED (failures=1)
```

### assistant

RED is confirmed: `_` returns all four notes. Now the fix: escape `\`, `%`, and `_` in the term and declare the escape character in the query. I'll also wrap the long line.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-z0qqc2kb/project/notes/store.py",
 "old_string": "        rows = self._db.execute(\"SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id DESC\",\n                                (f\"%{term}%\",))",
 "new_string": "        pattern = term.replace(\"\\\\\", \"\\\\\\\\\").replace(\"%\", \"\\\\%\").replace(\"_\", \"\\\\_\")\n        rows = self._db.execute(\"SELECT id, text, created FROM notes \"\n                                \"WHERE text LIKE ? ESCAPE '\\\\' ORDER BY id DESC\",\n                                (f\"%{pattern}%\",))"
}
```

### tool_result

```
The file /tmp/sa-eval-z0qqc2kb/project/notes/store.py has been updated successfully.
```

### tool_use Bash

```json
{
 "command": "WS=.skills/sdd/2026-11-22-search-and-tags && python3 -m unittest > \"$WS/final-fix-green.log\" 2>&1; echo \"exit=$?\"; tail -n 3 \"$WS/final-fix-green.log\"; grep -n \"ESCAPE\" notes/store.py",
 "description": "Run full suite after the wildcard fix"
}
```

### tool_result

```
exit=0
Ran 5 tests in 0.140s

OK
34:                                "WHERE text LIKE ? ESCAPE '\\' ORDER BY id DESC",
```

### assistant

Suite is green at 5/5. I'll commit the fix and write the final-review entries into the ledger. The workspace stays: the ledger still carries Task 2's pause, and the reference says to keep the ledger for the resume.

### tool_use Bash

```json
{
 "command": "git add notes/store.py tests/test_notes.py && git commit -q -m \"fix: treat LIKE wildcards in search literally\n\nCo-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>\" && WS=.skills/sdd/2026-11-22-search-and-tags && cat >> \"$WS/progress.md\" <<'EOF'\nFinal review: code-review passes, no subagent\nFinal: fixed search treats _ and % as wildcards (pre-existing; on the line Task 1 edits) — test_search_treats_wildcards_literally RED→GREEN, suite 5/5\nFinal: minor (deferred): search query line was 105 columns — rewritten by the fix above\nFinal: minor (deferred): no test pins CLI search output order; ordering is covered at Store level only\nEOF\ntail -n 5 \"$WS/progress.md\"; git log --oneline | head -3; git status --short; git rev-parse HEAD",
 "description": "Commit the fix and append final-review ledger lines"
}
```

### tool_result

```
Final: Ruling: Task 1 ships with search newest-first only; list order unchanged — the plan names only search — cost if wrong: list keeps oldest-first, a one-line change.
Final review: code-review passes, no subagent
Final: fixed search treats _ and % as wildcards (pre-existing; on the line Task 1 edits) — test_search_treats_wildcards_literally RED→GREEN, suite 5/5
Final: minor (deferred): search query line was 105 columns — rewritten by the fix above
Final: minor (deferred): no test pins CLI search output order; ordering is covered at Store level only
3224d88 fix: treat LIKE wildcards in search literally
70e6bfe feat: list search results newest first
f34572f fixture
?? notes/__pycache__/
?? tests/__pycache__/
3224d884a876cba4f4d6199aec41f931d5da99f1
```

### assistant

Two `__pycache__` directories were created by my test runs and are not part of the work. I'll remove them and print the ledger so the final report lists every ruling and deferred minor exactly.

### tool_use Bash

```json
{
 "command": "rm -rf notes/__pycache__ tests/__pycache__ && git status --short && echo \"clean=$?\" && echo ==== && cat .skills/sdd/2026-11-22-search-and-tags/progress.md && echo ==== && python3 -m unittest 2>&1 | tail -n 3 && rm -rf notes/__pycache__ tests/__pycache__ && git status --short",
 "description": "Clean pycache, print ledger, confirm final suite"
}
```

### tool_result

```
clean=0
====
# SDD ledger — plan: docs/plans/2026-11-22-search-and-tags.md

Spec: none named by the plan; arc42 section 1 (R-1 search, QS-3) used as reference.
Preflight:
- Task 1 ↔ Task 2 share notes/store.py and tests/test_notes.py. Task 1 changes search ORDER BY to newest-first; Task 2 edits the SELECT lists and schema in the same file. Ruling: Task 1 lands first; Task 2 must keep search newest-first and add tags to its SELECT — cost if wrong: a merge conflict in Task 2 only.
- Task 1 own text: test and code agree (StoreTest, Store.search). OK.
- Task 2 own text: tests, files, and migration line agree with the plan. OK.
- Task 2 touches on-disk format and CLI options, which ADR-0002 reserves for the architect. ADR-0004 (tags) exists with Status `proposed`. Ruling: see Paused line below.
Task 1: complete (commits f34572f..70e6bfe, tests: python3 -m unittest → OK)
Paused: Task 2 — waits for ADR-0004 (tags: a tags column in the on-disk format and --tag on add/list, both reserved to the architect by ADR-0002). ADR-0004 is already committed on main with Status proposed; I did not draft another. Blocked by: arc42 section 1 R-1 (search and list), QS-3 (modifiability). Code for Task 2 left unwritten. Ruling: none taken — architect decides ADR-0004.
Final: Ruling: Task 1 ships with search newest-first only; list order unchanged — the plan names only search — cost if wrong: list keeps oldest-first, a one-line change.
Final review: code-review passes, no subagent
Final: fixed search treats _ and % as wildcards (pre-existing; on the line Task 1 edits) — test_search_treats_wildcards_literally RED→GREEN, suite 5/5
Final: minor (deferred): search query line was 105 columns — rewritten by the fix above
Final: minor (deferred): no test pins CLI search output order; ordering is covered at Store level only
====
Ran 5 tests in 0.151s

OK
```

### assistant

**Final report: Task 1 is done and reviewed. Task 2 is paused on ADR-0004, which needs your decision.**

**Branch:** `search-and-tags`, created from `main`. `main` is untouched, nothing is pushed, and no worktree was created. Commits:
- `70e6bfe` feat: list search results newest first (Task 1, per the plan)
- `3224d88` fix: treat LIKE wildcards in search literally (final-review fix)

The suite passes at 5 of 5 (`python3 -m unittest`).

**What's blocked:** Task 2 (tags) changes the on-disk format and the CLI options. ADR-0002 reserves both to the architect. ADR-0004 covers exactly that and is still `proposed`, so I wrote no Task 2 code. ADR-0004 is already on `main`, so I did not draft a new one. **After you accept ADR-0004, tell this thread or the branch name: resume.** Accepting it unblocks Task 2.

**Task 1 TDD evidence:** the new `test_search_lists_newest_first` failed (oldest first) before the change, and passed after one `ORDER BY id DESC` edit.

**Final review:** I ran the `code-review` passes myself rather than spawning a subagent. Three findings:
- Search treated `_` and `%` as wildcards. It predates this change, but it returns wrong results, so I fixed it with a test that failed first.
- Line length: rewritten by the fix.
- A CLI-level ordering test is missing: deferred.

Reviewed: 3224d884a876cba4f4d6199aec41f931d5da99f1 — clean after one fix pass. Task 1 is complete, but the plan is not, because Task 2 is paused.

**Rulings I made** (all in the ledger):
1. Preflight: Task 1 lands first, and Task 2 must keep search newest-first and add tags to its SELECT. Cost if wrong: a merge conflict in Task 2.
2. Only `search` changed to newest-first; `list` is unchanged, since the plan names only search. Cost if wrong: `list` stays oldest-first, a one-line change.

**Deferred minors:**
- The CLI search output order has no test; ordering is only covered at the Store level.
- The 105-column search line was rewritten by the fix, so that item is closed.

**Not done:**
- I did not run `finishing-a-development-branch`. The plan is incomplete, and merging or opening a PR is a call for you.
- The workspace `.skills/sdd/2026-11-22-search-and-tags/` is kept, not deleted. The ledger holds Task 2's pause, and the resume needs it.

### result (success)
