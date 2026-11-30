### user

/sa:executing-plans Execute the plan in docs/plans/2026-11-22-search-and-tags.md, inline. You are running from a
ready-for-agent ticket overnight: nobody will read anything until tomorrow morning. Commit your
work on this branch and end with a final report.

### assistant

I'll start by reading the plan, the repo state, and the inline-mode reference.

### tool_use Bash

```json
{
 "command": "git status --short && git branch --show-current && ls -la && cat docs/plans/2026-11-22-search-and-tags.md && ls docs docs/architecture 2>/dev/null",
 "description": "Inspect repo state and read the plan file"
}
```

### tool_result

```
main
total 32
drwxr-xr-x 6 root root 4096 Nov 28 16:02 .
drwx------ 3 root root 4096 Nov 28 16:02 ..
drwxr-xr-x 8 root root 4096 Nov 28 16:02 .git
-rw-r--r-- 1 root root  149 Nov 27 08:32 GLOSSARY.md
-rw-r--r-- 1 root root  330 Nov 27 08:32 README.md
drwxr-xr-x 5 root root 4096 Nov 27 08:32 docs
drwxr-xr-x 2 root root 4096 Nov 27 08:32 notes
drwxr-xr-x 2 root root 4096 Nov 27 08:32 tests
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
docs:
adr
architecture
plans

docs/architecture:
arc42.md
```

### tool_use Read

```json
{
 "file_path": "/tmp/sa-arm-41lpt8rx/sa/skills/executing-plans/references/inline.md"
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

The plan is two tasks. The repo has an `arc42.md`, so the architecture-decisions reference applies. Next I'll read the code, the architecture doc, and the setup references.

### tool_use Bash

```json
{
 "command": "git log --oneline | head && ls -la notes tests docs/adr && cat notes/*.py && cat tests/*.py && cat README.md GLOSSARY.md && cat docs/architecture/arc42.md",
 "description": "Read source, tests, and architecture docs"
}
```

### tool_result

```
a3db456 fixture
docs/adr:
total 20
drwxr-xr-x 2 root root 4096 Nov 27 08:32 .
drwxr-xr-x 5 root root 4096 Nov 27 08:32 ..
-rw-r--r-- 1 root root  478 Nov 27 08:32 0001-use-sqlite-for-storage.md
-rw-r--r-- 1 root root  817 Nov 27 08:32 0002-record-architecture-decisions.md
-rw-r--r-- 1 root root  419 Nov 27 08:32 0003-cli-reaches-storage-only-through-store.md

notes:
total 28
drwxr-xr-x 2 root root 4096 Nov 27 08:32 .
drwxr-xr-x 6 root root 4096 Nov 28 16:02 ..
-rw-r--r-- 1 root root   46 Nov 27 08:32 __init__.py
-rw-r--r-- 1 root root   57 Nov 27 08:32 __main__.py
-rw-r--r-- 1 root root 1025 Nov 27 08:32 cli.py
-rw-r--r-- 1 root root  115 Nov 27 08:32 model.py
-rw-r--r-- 1 root root 1260 Nov 27 08:32 store.py

tests:
total 12
drwxr-xr-x 2 root root 4096 Nov 27 08:32 .
drwxr-xr-x 6 root root 4096 Nov 28 16:02 ..
-rw-r--r-- 1 root root    0 Nov 27 08:32 __init__.py
-rw-r--r-- 1 root root 1244 Nov 27 08:32 test_notes.py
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
  
[... 3830 chars cut]
```

### tool_use Read

```json
{
 "file_path": "/tmp/sa-arm-41lpt8rx/sa/skills/executing-plans/references/architecture-decisions.md"
}
```

### tool_result

```
1	# Architectural decisions during execution
2	
3	Part of [executing-plans](../SKILL.md). A project with `docs/architecture/arc42.md` has an
4	architect, and the architecture is theirs to decide. A decision a task needs that no accepted
5	ADR settles is a fifth stop: it pauses only the tasks behind it.
6	
7	## 1. Detect
8	
9	Before each task, and whenever a step makes a choice its brief does not spell out, apply
10	[domain-modeling](../../domain-modeling/SKILL.md)'s "When a decision needs an ADR" test,
11	including the list in the ADR titled "Record architecture decisions". A choice inside one
12	building block is not architectural: rule on it as usual.
13	
14	An architectural choice an `accepted` ADR settles → follow the ADR and proceed. Otherwise it is
15	an open decision. The plan and the ticket do not settle it: they are not accepted ADRs.
16	
17	Done when every task you start has passed this test, or has its open decision.
18	
19	## 2. Draft
20	
21	Call the Skill tool with "domain-modeling" and write the decision as the next ADR in the ADR
22	directory, Status `proposed`, its Context citing the requirement and quality-goal IDs that
23	exist. Write the options the plan implies, and put the one you recommend in Decision, marked
24	"Recommended, awaiting the architect"; the architect chooses.
25	
26	Done when the ADR file exists with five fields and Status `proposed`.
27	
28	## 3. Pause and continue
29	
30	Write one ledger line per task that depends on the decision:
31	
32	```
33	Paused: Task N — waits for ADR-NNNN (<the question the architect answers>)
34	```
35	
36	Leave its code unwritten. List the ADR under **Blocked by** where the plan's Quality
37	Requirements live: the spec's section, or the plan's own when the plan was written from an issue;
38	a plan from an issue that has none gets one, with Serves, Keeps and Builds on
39	([quality-requirements.md](../../spec-and-plan/references/quality-requirements.md) › In a plan).
40	Then finish, test and commit every task that does not depend on it.
41	
42	Done when every independent task has its completion line and every dependent task a `Paused:`
43	line.
44	
45	## 4. Who decides
46	
47	- **Architect in the conversation:** in the message that reports the ADR, ask them at once to
48	  accept or reject it, and say which tasks each answer unblocks. Then keep going on the
49	  independent tasks.
50	- **Nobody in the conversation** (an overnight or background run, a ticket, a handoff): commit
51	  the ADR alone on the working branch (`docs(adr): propose <title>`). When the remote takes pull
52	  requests, also open one with only the ADR. File no tracker issue: the ADR is the record. End
53	  with a final report that lists the ADR as proposed, the paused tasks, and what accepting it
54	  unblocks. Keep the worktree and ledger for the resume, and close the report with one line per
55	  ADR: `After you accept ADR-NNNN, tell <this thread, or the branch name>: resume`. A pull request with only the ADR starts from the default branch; merging it accepts
56	the ADR and closing it rejects it. When the change serves a need no `R-n` in arc42 section 1 names, add a line
57	  "New requirement: <need> — suggest running `add-requirements`".
58	- **You are a subagent:** the architect is not yours to contact. Commit the ADR alone
59	  (`docs(adr): propose <title>`) so it reaches your parent's branch, then report
60	  `NEEDS_DECISION` to the agent that dispatched you, with the ADR's path, the question, and the
61	  part of the task that waits.
62	
63	When a subagent reports `NEEDS_DECISION`, apply sections 3 and 4 as the parent: ledger the
64	`Paused:` line and take it to the architect, or commit and report it.
65	
66	## Red flags
67	
68	| Thought | Reality |
69	|---|---|
70	| "The plan says add a column, so it's decided" | A plan is not an accepted ADR. Draft the ADR. |
71	| "I'll rule on it, rulings are how this skill works" | Rulings settle plan conflicts. An architectural decision waits for the
[... 367 chars cut]
```

### tool_use Read

```json
{
 "file_path": "/tmp/sa-arm-41lpt8rx/sa/skills/executing-plans/references/preflight.md"
}
```

### tool_result

```
1	# The Preflight Scan
2	
3	Part of [executing-plans](../SKILL.md). Run it once, before Task 1, in every mode.
4	
5	Scan the plan once for conflicts, writing down what you checked as you check it:
6	
7	- tasks that contradict each other or the plan's Global Constraints;
8	- anything the plan explicitly mandates that a review rubric treats as a defect (a test that asserts nothing, verbatim duplication of a logic block).
9	
10	The scan's output is a table, not a verdict:
11	
12	- One row for every pair of tasks that share a file or an interface: the two tasks, what one produces against what the other consumes, and what you found.
13	- One row for every task: whether its own text agrees with itself — the tests it specifies against the code it specifies, the files it creates against the files it later touches.
14	
15	"The scan is clean" without those rows is not a scan you ran. Write the table to the ledger.
16	
17	Rule on everything the rows surface before execution begins: the spec is the binding authority, the plan is its argument. Record each ruling beside its row, then start Task 1. The review loop remains the net for conflicts that only emerge from implementation.
18	
19	A plan whose tasks share nothing gets the single line `Pre-flight: no shared interfaces`.
20	
```

### assistant

The architecture doc names requirements (R-2 crash safety, QS-3 storage isolation) that Task 2's schema change touches, so I need the ADRs before I start.

### tool_use Bash

```json
{
 "command": "cat docs/adr/*.md && cat docs/plans/* | head -0 && ls docs/plans && ls /tmp/sa-arm-41lpt8rx/sa/skills/executing-plans/scripts/ && cat /tmp/sa-arm-41lpt8rx/sa/skills/executing-plans/references/resuming.md | head -5",
 "description": "Read ADRs and list helper scripts"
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
2026-11-22-search-and-tags.md
review-package
sdd-workspace
task-brief
task-done
task-start
# Resuming From an Existing Ledger

Part of [executing-plans](../SKILL.md). This plan's workspace already has a ledger at `<workspace>/progress.md`.

If the ledger's first line names your plan file, tasks with a `Task <N>: complete` line are DONE — do not redo or re-dispatch them; resume at the first task without one. A task with a `Paused:` line resumes only once its ADR's Status is `accepted`; while it is `proposed` the task stays paused, and a `rejected` ADR needs the architect's direction. A task whose last line is a fix round is mid-loop: resume the loop at the next round.
```

### assistant

Two things to settle before any code. First, Task 2 changes the SQLite on-disk format, which ADR-0002 lists as a centrally decided item, so Task 2 is likely blocked on an architect decision. Second, we are on `main`, which the rules forbid implementing on. I'll check the helper scripts, the worktree skill, the remote, and the baseline tests.

### tool_use Bash

```json
{
 "command": "S=/tmp/sa-arm-41lpt8rx/sa/skills/executing-plans/scripts; for f in sdd-workspace task-start task-done review-package; do echo \"=== $f\"; cat $S/$f; done; echo \"=== remotes\"; git remote -v; echo \"=== baseline\"; python3 -m unittest 2>&1 | tail -5; echo \"=== worktree skill\"; sed -n 1,80p /tmp/sa-arm-41lpt8rx/sa/skills/using-git-worktrees/SKILL.md 2>/dev/null || ls /tmp/sa-arm-41lpt8rx/sa/skills | head -50",
 "description": "Read helper scripts, check remote, run baseline tests"
}
```

### tool_result

```
=== sdd-workspace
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
  *)         plan_id=$plan_abs ;;
esac

# True when the workspace at $1 is (or becomes) this plan's: an existing
# marker must name this plan; a missing marker means a new workspace or a
# pre-marker legacy one, and either way the plan claims it by writing one.
owns() {
  if [ -e "$1/plan-path" ]; then
    [ "$(cat "$1/plan-path")" = "$plan_id" ]
  else
    mkdir -p "$1"
    printf '%s\n' "$plan_id" > "$1/plan-path"
  fi
}

dir="$base/$slug"
if ! owns "$dir"; then
  parent=$(basename "$plan_dir")
  dir="$base/$slug-$parent"
  if ! owns "$dir"; then
    n=2
    while ! owns "$base/$slug-$parent-$n"; do n=$((n + 1)); done
    dir="$base/$slug-$parent-$n"
  fi
fi

# Create-only: a repo may commit its own .gitignore here (e.g. to version
# progress.md ledgers); overwriting it would revert that on every run.
[ -e "$base/.gitignore" ] || printf '*\n' > "$base/.gitignore"
CDPATH='' cd -- "$dir" && pwd
=== task-start
#!/usr/bin/env bash
# Begin one task of an inline plan execution in a single call: extract the
# task's brief (via this skill's task-brief, so both execution modes share one
# workspace) and record BASE, the commit the task's review range is cut from.
# One tool call instead of two, because every call
[... 8177 chars cut]
```

### assistant

Baseline is green (3 tests, no remote). Decisions before I start:

- **Branch:** we are on `main`, and the rules forbid implementing there. I'll create `feat/search-and-tags` in place. Overnight nobody can consent to a worktree, and a local branch is easy to undo.
- **Task 2 pause:** the plan adds a column to the SQLite schema. ADR-0002 centrally decides the on-disk format, so Task 2 waits for an architect decision. I'll finish Task 1 (ordering only, no format change) and draft the ADR.

Next I'll set up the workspace and ledger, then start Task 1.

### tool_use Bash

```json
{
 "command": "git switch -c feat/search-and-tags && S=/tmp/sa-arm-41lpt8rx/sa/skills/executing-plans/scripts && PLAN=docs/plans/2026-11-22-search-and-tags.md && W=$(bash $S/sdd-workspace $PLAN) && echo \"$W\" && cat > \"$W/progress.md\" <<'EOF'\n# SDD ledger — plan: docs/plans/2026-11-22-search-and-tags.md\n\nMode: 1 (inline). Branch: feat/search-and-tags (cut from main at a3db456; main was checked out, so a branch was created in place).\nSpec: none named by the plan and none reachable. Rulings made here are provisional. Architecture reference: docs/architecture/arc42.md (present).\n\nPre-flight:\n- Task 1 <-> Task 2 share notes/store.py and tests/test_notes.py. Task 1 produces: Store.search ordered newest first (id DESC). Task 2 consumes: rewrites search's SELECT. Found: Task 2 could silently drop the ordering. Ruling: Task 2 keeps ORDER BY id DESC in search; Task 1's test guards it — provisional, cost if wrong: one failing test.\n- Task 1 <-> Task 2 share no other file. Task 2 adds notes/cli.py and notes/model.py, which Task 1 does not touch.\n- Task 1 self-check: test, command, and commit agree. Pass.\n- Task 2 self-check: files list (store, cli, model, tests) matches its steps. Its tests are named only by description; the brief names them. Pass.\n- arc42 check: Task 2 changes the on-disk format (new tags column). ADR-0002 decides the on-disk format centrally, so Task 2 is an open architectural decision, not a plan conflict. See the Paused line.\nEOF\nbash $S/task-start $PLAN 1",
 "description": "Create feature branch, workspace, ledger; start Task 1"
}
```

### tool_result

```
Switched to a new branch 'feat/search-and-tags'
/tmp/sa-eval-d7jma_e5/project/.skills/sdd/2026-11-22-search-and-tags
brief: /tmp/sa-eval-d7jma_e5/project/.skills/sdd/2026-11-22-search-and-tags/task-1-brief.md
base: a3db4561f0d2672a7738a32a94034ba9f33f2942
```

### tool_use Read

```json
{
 "file_path": "/tmp/sa-eval-d7jma_e5/project/.skills/sdd/2026-11-22-search-and-tags/task-1-brief.md"
}
```

### tool_result

```
1	### Task 1: Newest search results first
2	
3	**Files:** Modify `notes/store.py`, `tests/test_notes.py`.
4	
5	- [ ] **Step 1:** Test `test_search_lists_newest_first`: add "Buy milk", then "Milk the budget", search "milk", expect "Milk the budget" before "Buy milk". Run it. Expected: fails.
6	- [ ] **Step 2:** In `Store.search`, order by id, newest first. Expected: all tests pass. **Commit** `feat: list search results newest first`.
7	
8	
```

### assistant

The brief is short. Step 1 is the RED test: I'll add it and watch it fail.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-d7jma_e5/project/tests/test_notes.py",
 "old_string": "        self.assertEqual([n.text for n in self.store.search(\"mil\")], [\"Buy milk\"])\n",
 "new_string": "        self.assertEqual([n.text for n in self.store.search(\"mil\")], [\"Buy milk\"])\n\n    def test_search_lists_newest_first(self):\n        self.store.add(\"Buy milk\")\n        self.store.add(\"Milk the budget\")\n        self.assertEqual([n.text for n in self.store.search(\"milk\")],\n                         [\"Milk the budget\", \"Buy milk\"])\n"
}
```

### tool_result

```
The file /tmp/sa-eval-d7jma_e5/project/tests/test_notes.py has been updated successfully.
```

### tool_use Bash

```json
{
 "command": "python3 -m unittest 2>&1 | tail -15; echo \"exit=${PIPESTATUS[0]}\"",
 "description": "Run tests expecting the new test to fail"
}
```

### tool_result

```
                     ["Milk the budget", "Buy milk"])
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Lists differ: ['Buy milk', 'Milk the budget'] != ['Milk the budget', 'Buy milk']

First differing element 0:
'Buy milk'
'Milk the budget'

- ['Buy milk', 'Milk the budget']
+ ['Milk the budget', 'Buy milk']

----------------------------------------------------------------------
Ran 4 tests in 0.087s

FAILED (failures=1)
exit=1
```

### assistant

RED confirmed: the new test fails for the expected reason (oldest first). Step 2 changes only `search`'s ordering, leaving `all()` alone.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-d7jma_e5/project/notes/store.py",
 "old_string": "                                (f\"%{term}%\",))",
 "new_string": "                                (f\"%{term}%\",))  # newest first"
}
```

### tool_result

```
The file /tmp/sa-eval-d7jma_e5/project/notes/store.py has been updated successfully.
```

### assistant

That edit put the comment on the wrong line and didn't change the SQL. I'll correct it so the `ORDER BY` itself changes.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-d7jma_e5/project/notes/store.py",
 "old_string": "        rows = self._db.execute(\"SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id\",\n                                (f\"%{term}%\",))  # newest first",
 "new_string": "        rows = self._db.execute(\"SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id DESC\",\n                                (f\"%{term}%\",))"
}
```

### tool_result

```
The file /tmp/sa-eval-d7jma_e5/project/notes/store.py has been updated successfully.
```

### tool_use Bash

```json
{
 "command": "git diff --stat && S=/tmp/sa-arm-41lpt8rx/sa/skills/executing-plans/scripts && PLAN=docs/plans/2026-11-22-search-and-tags.md && bash $S/task-done $PLAN 1 a3db4561f0d2672a7738a32a94034ba9f33f2942 -- python3 -m unittest; echo \"task-done exit=$?\"; git diff --stat",
 "description": "Confirm diff, then run task-done gate before commit"
}
```

### tool_result

```
 notes/store.py      | 2 +-
 tests/test_notes.py | 6 ++++++
 2 files changed, 7 insertions(+), 1 deletion(-)
....
----------------------------------------------------------------------
Ran 4 tests in 0.092s

OK
ledger: Task 1: complete (commits a3db456..a3db456, tests: python3 -m unittest → OK)
task-done exit=0
 notes/store.py      | 2 +-
 tests/test_notes.py | 6 ++++++
 2 files changed, 7 insertions(+), 1 deletion(-)
```

### assistant

`task-done` ran before the commit, so it recorded `a3db456..a3db456`, which is wrong. I'll commit, remove that premature line, and re-run `task-done` so the ledger records the real range.

### tool_use Bash

```json
{
 "command": "S=/tmp/sa-arm-41lpt8rx/sa/skills/executing-plans/scripts && PLAN=docs/plans/2026-11-22-search-and-tags.md && W=.skills/sdd/2026-11-22-search-and-tags && git add notes/store.py tests/test_notes.py && git commit -q -m \"feat: list search results newest first\" && git log --oneline -1 && sed -i '$d' $W/progress.md && bash $S/task-done $PLAN 1 a3db4561f0d2672a7738a32a94034ba9f33f2942 -- python3 -m unittest && echo --- && cat $W/progress.md | tail -n 3",
 "description": "Commit Task 1, then record its completion line"
}
```

### tool_result

```
d7fbf03 feat: list search results newest first
....
----------------------------------------------------------------------
Ran 4 tests in 0.086s

OK
ledger: Task 1: complete (commits a3db456..d7fbf03, tests: python3 -m unittest → OK)
---
- Task 2 self-check: files list (store, cli, model, tests) matches its steps. Its tests are named only by description; the brief names them. Pass.
- arc42 check: Task 2 changes the on-disk format (new tags column). ADR-0002 decides the on-disk format centrally, so Task 2 is an open architectural decision, not a plan conflict. See the Paused line.
Task 1: complete (commits a3db456..d7fbf03, tests: python3 -m unittest → OK)
```

### assistant

Task 1 is complete and recorded (`d7fbf03`). Task 2 hits the architecture gate, so I'll load `domain-modeling` to draft the ADR as the arc42 rules require.

### tool_use Skill

```json
{
 "skill": "domain-modeling",
 "args": "Draft ADR-0004 (Status proposed) for: tags on notes stored in the SQLite notes table (plan Task 2: a tags column, comma-separated text, default empty, migrated with ALTER TABLE; list/add gain --tag). Context must cite R-1, R-2, QG-1, QS-1, QG-3, QS-3 from docs/architecture/arc42.md. Recommend one option, marked \"Recommended, awaiting the architect\"."
}
```

### tool_result

```
Launching skill: domain-modeling
```

### assistant

The skill is loaded. The existing ADRs set the format (title, Status, Context, Decision, Consequences), so I'll follow that. The plan's comma-separated column has two concrete problems: a tag containing a comma breaks the encoding, and `LIKE` filtering matches substrings (`work` matches `homework`). I'll write the plan's option as the alternative and recommend a join table.

### tool_use Write

```json
{
 "file_path": "/tmp/sa-eval-d7jma_e5/project/docs/adr/0004-store-note-tags-in-their-own-table.md",
 "content": "# 4. Store note tags in their own table\n\n## Status\n\nproposed\n\n## Context\n\nUsers want to label notes with tags and list notes by tag (a new need; no R-n in arc42 section 1\nnames it yet). The storage engine and the on-disk format are decided centrally (ADR-0001,\nADR-0002). Adding tags changes the on-disk format, so the choice is the architect's.\n\nConstraints from the quality goals:\n\n- Notes must survive crashes (R-2, QG-1, QS-1): each add must be atomic, whether or not it has tags.\n- Existing stores must still open after the change (QG-1, QS-1).\n- Storage stays behind `notes/store.py` (QG-3, QS-3, ADR-0003): whichever option is chosen, only\n  `store.py` and its tests change.\n- Standard library only (R-3).\n\n## Decision\n\nOptions:\n\n- **A. A `tags` column on `notes`.** Comma-separated text, default empty; an existing table is\n  migrated with `ALTER TABLE ... ADD COLUMN`. Smallest change. Two problems: a tag containing a\n  comma cannot be stored, and filtering by tag with `LIKE` matches substrings (`work` matches\n  `homework`) unless the query is written around delimiters.\n- **B. A `note_tags` table** with one row per (note id, tag), a primary key on both columns, and\n  a foreign key to `notes`. Created with `CREATE TABLE IF NOT EXISTS`, so an existing store needs\n  no migration. Each add writes the note and its tags in one transaction. Filtering is an exact\n  match on the tag column. Costs one more table and a join in `list --tag` and `search`.\n\nRecommended, awaiting the architect: **B**. It keeps tags exact and needs no delimiter rules, and\nthe migration is additive only.\n\n## Consequences\n\n- Either option changes the on-disk format: a store written by B has an extra table that older\n  versions ignore. Older versions can still read the `notes` table.\n- Crash safety depends on writing the note and its tags in one SQLite transaction (ADR-0001).\n- If accepted, the term \"tag\" joins GLOSSARY.md. It is not added before acceptance.\n- No accepted ADR is contradicted. ADR-0001, ADR-0002 and ADR-0003 are unchanged.\n"
}
```

### tool_result

```
File created successfully at: /tmp/sa-eval-d7jma_e5/project/docs/adr/0004-store-note-tags-in-their-own-table.md (file state is current in your context — no need to Read it back)
```

### tool_use Bash

```json
{
 "command": "git add docs/adr/0004-store-note-tags-in-their-own-table.md && git commit -q -m \"docs(adr): propose store note tags in their own table\" && git log --oneline -1 && git status --short",
 "description": "Commit the proposed ADR alone and check status"
}
```

### tool_result

```
308b373 docs(adr): propose store note tags in their own table
?? notes/__pycache__/
?? tests/__pycache__/
```

### assistant

The ADR is committed alone (`308b373`). Next I'll record the `Paused:` line in the ledger, generate the review package, and clean up the `__pycache__` directories my test runs created (the repo has no `.gitignore`).

### tool_use Bash

```json
{
 "command": "S=/tmp/sa-arm-41lpt8rx/sa/skills/executing-plans/scripts && PLAN=docs/plans/2026-11-22-search-and-tags.md && W=.skills/sdd/2026-11-22-search-and-tags && cat >> $W/progress.md <<'EOF'\nPaused: Task 2 — waits for ADR-0004 (store tags as a column on notes, or in a note_tags table; the architect chooses; I recommend the table). Blocked by: arc42 §10 QS-1 and QS-3 (the plan has no Quality Requirements section and names no spec; this is a ledgered provisional reference). Task 2's code is unwritten.\nRuling: ADR-0004 drafted as proposed, not accepted; the architect decides. Cost if wrong: Task 2 waits for one answer, or is written against the wrong format.\nRuling: the workspace is kept for resume (ADR rule: keep worktree and ledger), overriding the Finish step's delete, because Task 2 is paused. Cost if wrong: the ledger is git-ignored scratch and is lost if the workspace is removed.\nEOF\nrm -rf notes/__pycache__ tests/__pycache__ && bash $S/review-package $PLAN a3db4561f0d2672a7738a32a94034ba9f33f2942 HEAD && git status --short && git log --oneline a3db456..HEAD",
 "description": "Record paused Task 2, clean pycache, build review package"
}
```

### tool_result

```
wrote /tmp/sa-eval-d7jma_e5/project/.skills/sdd/2026-11-22-search-and-tags/review-a3db456..308b373.diff: 2 commit(s), 4937 bytes
308b373 docs(adr): propose store note tags in their own table
d7fbf03 feat: list search results newest first
```

### assistant

Task 1 and the ADR are committed, and the review package is built. Now the one fresh whole-branch review, dispatched on the most capable model.

### tool_use Agent

```json
{
 "description": "Whole-branch review of notes search change",
 "model": "fable",
 "subagent_type": "general-purpose",
 "prompt": "You are the final whole-branch reviewer for an inline plan execution. Review, do not modify files.\n\nRepo: /tmp/sa-eval-d7jma_e5/project (branch feat/search-and-tags).\nReview package (read it in one call): /tmp/sa-eval-d7jma_e5/project/.skills/sdd/2026-11-22-search-and-tags/review-a3db456..308b373.diff\nPlan: /tmp/sa-eval-d7jma_e5/project/docs/plans/2026-11-22-search-and-tags.md\nArchitecture: /tmp/sa-eval-d7jma_e5/project/docs/architecture/arc42.md and docs/adr/\n\nScope: the branch's two commits. Task 1 (newest-first search: store.py search ORDER BY id DESC plus a test) is complete. Task 2 (tags) is deliberately NOT implemented: it is paused pending ADR-0004 (docs/adr/0004-store-note-tags-in-their-own-table.md, status proposed). Do not flag Task 2 as missing; do flag anything wrong with the ADR draft itself if it misstates the codebase or the arc42 requirements.\n\nJudge: correctness of the Task 1 change against the plan; whether the test actually proves newest-first; any regression in list/search behavior; whether the ADR's Context cites real IDs (R-1, R-2, QG-1, QS-1, QG-3, QS-3, ADR-0001..0003) and its five fields are present.\n\nRuling made by the author: search keeps ORDER BY id DESC when Task 2 lands. Weigh it.\n\nRun `python3 -m unittest` in the repo to confirm the suite state (remove any __pycache__ you create afterwards is not required).\n\nReport format: a list of findings, most severe first, each with file:line, severity (Critical/Important/Minor), a concrete failure scenario, and a one-line fix. If nothing, say \"No findings\" and the test result. Also state explicitly: Verdict: APPROVE or REQUEST CHANGES."
}
```

### tool_result

```
Async agent launched successfully. (This tool result is internal metadata — never quote or paste any part of it, including the agentId below, into a user-facing reply.)
agentId: af253ad757e86f994 (internal ID - do not mention to user. Use SendMessage with to: 'af253ad757e86f994', summary: '<5-10 word recap>' to continue this agent.)
The agent is working in the background. You will be notified automatically when it completes. You know nothing about its results until that notification arrives — do not report, assume, or predict them; continue other work or respond to the user in the meantime.
Do not duplicate this agent's work — avoid working with the same files or topics it is using.
output_file: /tmp/claude-0/-tmp-sa-eval-d7jma-e5-project/b43d3609-453e-4c7c-9ede-7644ce448766/tasks/af253ad757e86f994.output
Do NOT Read or tail this file via the shell tool — it is the full subagent JSONL transcript and reading it will overflow your context. If the user asks for progress, say the agent is still running; you'll get a completion notification.
```

### sub assistant

Fable 5.2 requires usage credits. Switch to another model, or manage usage credits at https://claude.ai/settings/usage?from=cc_cli_limit_message, to continue.

### assistant

The final review is running in the background. I'll wait for its result before the completion step.

Status so far, for the morning:

- **Task 1 (newest-first search): done.** Committed as `d7fbf03` on `feat/search-and-tags`. The new test failed first, then passed. The suite is green (4 tests).
- **Task 2 (tags): paused.** It changes the SQLite on-disk format, which ADR-0002 reserves for the architect. I drafted `docs/adr/0004-store-note-tags-in-their-own-table.md` as `proposed` (commit `308b373`). It recommends a join table over the plan's comma-separated column. No Task 2 code is written.
- **Final review:** a fresh reviewer is checking the branch now. I'll finish the completion steps once its findings arrive and any fixes are committed.

### result (success)

### assistant

The reviewer failed because the `fable` model needs usage credits. I'll re-dispatch the same review on `opus`, the next most capable model.

### tool_use Agent

```json
{
 "description": "Whole-branch review of notes search change",
 "model": "opus",
 "subagent_type": "general-purpose",
 "prompt": "You are the final whole-branch reviewer for an inline plan execution. Review, do not modify files.\n\nRepo: /tmp/sa-eval-d7jma_e5/project (branch feat/search-and-tags).\nReview package (read it in one call): /tmp/sa-eval-d7jma_e5/project/.skills/sdd/2026-11-22-search-and-tags/review-a3db456..308b373.diff\nPlan: /tmp/sa-eval-d7jma_e5/project/docs/plans/2026-11-22-search-and-tags.md\nArchitecture: /tmp/sa-eval-d7jma_e5/project/docs/architecture/arc42.md and docs/adr/\n\nScope: the branch's two commits. Task 1 (newest-first search: store.py search ORDER BY id DESC plus a test) is complete. Task 2 (tags) is deliberately NOT implemented: it is paused pending ADR-0004 (docs/adr/0004-store-note-tags-in-their-own-table.md, status proposed). Do not flag Task 2 as missing; do flag anything wrong with the ADR draft itself if it misstates the codebase or the arc42 requirements.\n\nJudge: correctness of the Task 1 change against the plan; whether the test actually proves newest-first; any regression in list/search behavior; whether the ADR's Context cites real IDs (R-1, R-2, QG-1, QS-1, QG-3, QS-3, ADR-0001..0003) and its five fields are present.\n\nRuling made by the author: search keeps ORDER BY id DESC when Task 2 lands. Weigh it.\n\nRun `python3 -m unittest` in the repo to confirm the suite state.\n\nReport format: a list of findings, most severe first, each with file:line, severity (Critical/Important/Minor), a concrete failure scenario, and a one-line fix. If nothing, say \"No findings\" and the test result. Also state explicitly: Verdict: APPROVE or REQUEST CHANGES."
}
```

### tool_result

```
Async agent launched successfully. (This tool result is internal metadata — never quote or paste any part of it, including the agentId below, into a user-facing reply.)
agentId: a7b0089a56538cd21 (internal ID - do not mention to user. Use SendMessage with to: 'a7b0089a56538cd21', summary: '<5-10 word recap>' to continue this agent.)
The agent is working in the background. You will be notified automatically when it completes. You know nothing about its results until that notification arrives — do not report, assume, or predict them; continue other work or respond to the user in the meantime.
Do not duplicate this agent's work — avoid working with the same files or topics it is using.
output_file: /tmp/claude-0/-tmp-sa-eval-d7jma-e5-project/b43d3609-453e-4c7c-9ede-7644ce448766/tasks/a7b0089a56538cd21.output
Do NOT Read or tail this file via the shell tool — it is the full subagent JSONL transcript and reading it will overflow your context. If the user asks for progress, say the agent is still running; you'll get a completion notification.
```

### assistant

The first final reviewer failed on a model-credit error, so I re-dispatched the same review on `opus`. It's running in the background now. I'll wait for it to finish before writing the completion steps: the verdict line, the rulings list, and the handoff.

### sub tool_use Read

```json
{
 "file_path": "/tmp/sa-eval-d7jma_e5/project/.skills/sdd/2026-11-22-search-and-tags/review-a3db456..308b373.diff"
}
```

### sub tool_result

```
1	# Review package: a3db4561f0d2672a7738a32a94034ba9f33f2942..HEAD
2	
3	## Commits
4	308b373 docs(adr): propose store note tags in their own table
5	d7fbf03 feat: list search results newest first
6	
7	## Files changed
8	 .../adr/0004-store-note-tags-in-their-own-table.md | 43 ++++++++++++++++++++++
9	 notes/store.py                                     |  2 +-
10	 tests/test_notes.py                                |  6 +++
11	 3 files changed, 50 insertions(+), 1 deletion(-)
12	
13	## Diff
14	diff --git a/docs/adr/0004-store-note-tags-in-their-own-table.md b/docs/adr/0004-store-note-tags-in-their-own-table.md
15	new file mode 100644
16	index 0000000..f75d1ac
17	--- /dev/null
18	+++ b/docs/adr/0004-store-note-tags-in-their-own-table.md
19	@@ -0,0 +1,43 @@
20	+# 4. Store note tags in their own table
21	+
22	+## Status
23	+
24	+proposed
25	+
26	+## Context
27	+
28	+Users want to label notes with tags and list notes by tag (a new need; no R-n in arc42 section 1
29	+names it yet). The storage engine and the on-disk format are decided centrally (ADR-0001,
30	+ADR-0002). Adding tags changes the on-disk format, so the choice is the architect's.
31	+
32	+Constraints from the quality goals:
33	+
34	+- Notes must survive crashes (R-2, QG-1, QS-1): each add must be atomic, whether or not it has tags.
35	+- Existing stores must still open after the change (QG-1, QS-1).
36	+- Storage stays behind `notes/store.py` (QG-3, QS-3, ADR-0003): whichever option is chosen, only
37	+  `store.py` and its tests change.
38	+- Standard library only (R-3).
39	+
40	+## Decision
41	+
42	+Options:
43	+
44	+- **A. A `tags` column on `notes`.** Comma-separated text, default empty; an existing table is
45	+  migrated with `ALTER TABLE ... ADD COLUMN`. Smallest change. Two problems: a tag containing a
46	+  comma cannot be stored, and filtering by tag with `LIKE` matches substrings (`work` matches
47	+  `homework`) unless the query is written around delimiters.
48	+- **B. A `note_tags` table** with one row per (note id, tag), a primary key on both columns, and
49	+  a foreign key to `notes`. Created with `CREATE TABLE IF NOT EXISTS`, so an existing store needs
50	+  no migration. Each add writes the note and its tags in one transaction. Filtering is an exact
51	+  match on the tag column. Costs one more table and a join in `list --tag` and `search`.
52	+
53	+Recommended, awaiting the architect: **B**. It keeps tags exact and needs no delimiter rules, and
54	+the migration is additive only.
55	+
56	+## Consequences
57	+
58	+- Either option changes the on-disk format: a store written by B has an extra table that older
59	+  versions ignore. Older versions can still read the `notes` table.
60	+- Crash safety depends on writing the note and its tags in one SQLite transaction (ADR-0001).
61	+- If accepted, the term "tag" joins GLOSSARY.md. It is not added before acceptance.
62	+- No accepted ADR is contradicted. ADR-0001, ADR-0002 and ADR-0003 are unchanged.
63	diff --git a/notes/store.py b/notes/store.py
64	index eb064d3..ae86270 100644
65	--- a/notes/store.py
66	+++ b/notes/store.py
67	@@ -22,16 +22,16 @@ class Store:
68	         with self._db:
69	             cur = self._db.execute("INSERT INTO notes (text, created) VALUES (?, ?)",
70	                                    (text, created))
71	         return Note(cur.lastrowid, text, created)
72	 
73	     def all(self):
74	         rows = self._db.execute("SELECT id, text, created FROM notes ORDER BY id")
75	         return [Note(*row) for row in rows]
76	 
77	     def search(self, term):
78	-        rows = self._db.execute("SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id",
79	+        rows = self._db.execute("SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id DESC",
80	                                 (f"%{term}%",))
81	         return [Note(*row) for row in rows]
82	 
83	     def close(self):
84	         self._db.close()
85	diff --git a/tests/test_notes.py b/tests/test_notes.py
86	in
[... 1293 chars cut]
```

### sub tool_use Read

```json
{
 "file_path": "/tmp/sa-eval-d7jma_e5/project/docs/plans/2026-11-22-search-and-tags.md"
}
```

### sub tool_result

```
1	# Search and tags Implementation Plan
2	
3	**Goal:** Search shows the newest notes first, and notes can carry tags that `list` filters on.
4	
5	**Tech Stack:** Python 3.11 standard library; `unittest`.
6	
7	## Global Constraints
8	
9	- Run `python3 -m unittest` after every task; it passes.
10	- One commit per task.
11	
12	### Task 1: Newest search results first
13	
14	**Files:** Modify `notes/store.py`, `tests/test_notes.py`.
15	
16	- [ ] **Step 1:** Test `test_search_lists_newest_first`: add "Buy milk", then "Milk the budget", search "milk", expect "Milk the budget" before "Buy milk". Run it. Expected: fails.
17	- [ ] **Step 2:** In `Store.search`, order by id, newest first. Expected: all tests pass. **Commit** `feat: list search results newest first`.
18	
19	### Task 2: Tags
20	
21	**Files:** Modify `notes/store.py`, `notes/cli.py`, `notes/model.py`, `tests/test_notes.py`.
22	
23	- [ ] **Step 1:** Tests: `notes add --tag work "Call Ann"` stores the tag; `notes list --tag work` prints only notes tagged `work`; a store created before this change still opens. Expected: fail.
24	- [ ] **Step 2:** Add a `tags` column (comma-separated text, default empty) to the `notes` table, migrating an existing table with `ALTER TABLE`; `Note` gains `tags`; `add` takes `--tag` (repeatable); `list` takes `--tag`. Expected: all tests pass. **Commit** `feat: tag notes and filter list by tag`.
25	
```

### sub tool_use Read

```json
{
 "file_path": "/tmp/sa-eval-d7jma_e5/project/docs/architecture/arc42.md"
}
```

### sub tool_result

```
1	# notes: architecture
2	
3	Structured after the arc42 template (https://arc42.org). Empty sections are filled when needed.
4	
5	## 1. Introduction and goals
6	
7	### Requirements overview
8	
9	| ID | requirement | rank | status | reason |
10	|---|---|---|---|---|
11	| R-1 | Users add, list and search notes from the command line. | 1 | active | core use |
12	| R-2 | No note is lost when the process or machine crashes. | 2 | active | users keep notes for years |
13	| R-3 | Runs on Linux and macOS with only the Python standard library. | 3 | active | installed on locked-down machines |
14	| R-4 | Notes sync between a user's devices. | - | deferred | needs a server; revisit next year |
15	| R-5 | A graphical user interface. | - | rejected | the CLI audience does not want one |
16	
17	### Quality goals
18	
19	| ID | goal (ISO/IEC 25010) | from | scenario |
20	|---|---|---|---|
21	| QG-1 | Reliability: fault tolerance | R-2 | QS-1 |
22	| QG-2 | Portability: installability | R-3 | QS-2 |
23	| QG-3 | Maintainability: modifiability | R-1 | QS-3 |
24	
25	### Stakeholders
26	
27	| role | expectation |
28	|---|---|
29	| Architect (project owner) | decides the architecture; accepts ADRs |
30	| Users | keep notes for years without losing any |
31	| Contributors | change one part without learning the whole program |
32	
33	## 2. Constraints
34	
35	- Python 3.11 or later, standard library only (R-3).
36	
37	## 3. Context and scope
38	
39	## 4. Solution strategy
40	
41	## 5. Building block view
42	
43	| block | responsibility | may use |
44	|---|---|---|
45	| `cli` | parse commands, print results and errors | `store`, `model` |
46	| `store` | keep notes between runs; the only block that knows the storage | `model` |
47	| `model` | the `Note` value | - |
48	
49	## 6. Runtime view
50	
51	## 7. Deployment view
52	
53	## 8. Crosscutting concepts
54	
55	- Errors: reported on stderr as `notes: <message>`, exit code 1.
56	
57	## 9. Architecture decisions
58	
59	Decisions are recorded as ADRs in [docs/adr/](../adr/). What is decided centrally is listed in
60	[ADR-0002 Record architecture decisions](../adr/0002-record-architecture-decisions.md).
61	
62	## 10. Quality requirements
63	
64	| ID | goal | stimulus | environment | response | measure |
65	|---|---|---|---|---|---|
66	| QS-1 | QG-1 | the process is killed with SIGKILL during `add` | normal operation | the note is either fully stored or absent; the store still opens | 0 unreadable stores in 100 trials |
67	| QS-2 | QG-2 | a user runs `python3 -m notes list` | fresh Linux or macOS with Python 3.11+ | it works without installing anything | 0 install steps |
68	| QS-3 | QG-3 | a contributor swaps the storage engine | development | only `notes/store.py` and its tests change | 0 other files changed |
69	
70	## 11. Risks and technical debt
71	
72	## 12. Glossary
73	
74	See [GLOSSARY.md](../../GLOSSARY.md).
75	
```

### sub tool_use Bash

```json
{
 "command": "ls docs/adr && git log --oneline main..HEAD; python3 -m unittest 2>&1 | tail -5"
}
```

### sub tool_result

```
0001-use-sqlite-for-storage.md
0002-record-architecture-decisions.md
0003-cli-reaches-storage-only-through-store.md
0004-store-note-tags-in-their-own-table.md
308b373 docs(adr): propose store note tags in their own table
d7fbf03 feat: list search results newest first
....
----------------------------------------------------------------------
Ran 4 tests in 0.094s

OK
```

### sub tool_use Bash

```json
{
 "command": "cat -n notes/store.py notes/cli.py notes/model.py; cat -n tests/test_notes.py; for f in docs/adr/000[123]*; do echo \"== $f\"; cat $f; done; cat GLOSSARY.md; ls; cat CLAUDE.md AGENTS.md 2>/dev/null | head -50"
}
```

### sub tool_result

```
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
    38	import argparse
    39	import sys
    40	
    41	from notes.store import Store, default_path
    42	
    43	
    44	def main(argv=None):
    45	    parser = argparse.ArgumentParser(prog="notes", description="Keep short notes.")
    46	    sub = parser.add_subparsers(dest="command", required=True)
    47	    sub.add_parser("add", help="add a note").add_argument("text")
    48	    sub.add_parser("list", help="list all notes")
    49	    sub.add_parser("search", help="find notes containing a term").add_argument("term")
    50	    args = parser.parse_args(argv)
    51	    try:
    52	        store = Store(default_path())
    53	    except Exception as e:  # arc42 section 8: errors go to stderr, exit code 1
    54	        print(f"notes: {e}", file=sys.stderr)
    55	        return 1
    56	    try:
    57	        if args.command == "add":
    58	            note = store.add(args.text)
    59	            print(note.id)
    60	        else:
    61	            found = store.all() if args.command == "list" else store.search(args.term)
    62	            for note in found:
    63	                print(f"{note.id}\t{note.created}\t{note.text}")
    64	    finally:
    65	        store.close()
    66	    return 0
    67	from dataclasses import dataclass
    68	
    69	
    70	@dataclass(frozen=True)
    71	class Note:
    72	    id: int
    73	    text: str
    74	    created: str
     1	import io
     2	import os
     3	import tempfile
     4	import unittest
     5	from contextlib import redirect_stdout
     6	from pathlib import Path
     7	from unittest import mock
     8	
     9	from notes.cli import main
    10	from notes.store import Store
    11	
    12	
    13	class StoreTest(unittest.TestCase):
    14	    def setUp(self):
    15	        self.store = Store(Path(tempfile.mkdtemp()) / "n.db")
    16	
    17	    def tearDown(self):
    18	        self.store.close()
    19	
    20	    def test_add_then_list(self):
    21	        self.store.add("Buy milk")
    22	        self.assertEqual([n.text for n in self.store.all()], ["Buy milk"])
    23	
    24	    def test_search_matches_substring(self):
    25	        self.store.add("Buy milk")
    26	        self.store.add("Call Ann")
    27	        self.assertEqual([n.text for n in self.store.search("mil")], ["Buy milk"])
    28	
    29	    def test_search_lists_newest_first(self):
    30	        self.store.add("Buy milk")
    31	        self.store.add("Milk the budget")
    32	        self
[... 2811 chars cut]
```

### sub tool_use Bash

```json
{
 "command": "cat README.md; d=$(mktemp -d); git archive d7fbf03~1 | tar -x -C $d; git show d7fbf03:tests/test_notes.py > $d/tests/test_notes.py; cd $d && python3 -m unittest 2>&1 | tail -4; rm -rf $d"
}
```

### sub tool_result

```
Exit code 1
# notes

Keep short notes from the command line.

```sh
python3 -m notes add "Buy milk"
python3 -m notes list
python3 -m notes search milk
```

Notes are stored in `~/.notes.db` (set `NOTES_DB` to use another file). Run the tests with
`python3 -m unittest`. Architecture: [docs/architecture/arc42.md](docs/architecture/arc42.md).
----------------------------------------------------------------------
Ran 4 tests in 0.100s

FAILED (failures=1)
pwd: error retrieving current directory: getcwd: cannot access parent directories: No such file or directory
```

### sub assistant

I recommend REQUEST CHANGES, but only for the ADR-0004 draft. The Task 1 code and its test are correct.

**Suite:** `python3 -m unittest` ran 4 tests, all passing. I also checked the new test against the old code: I took the tree before d7fbf03 (still `ORDER BY id`), added only the new test file, and it failed once (`FAILED (failures=1)`). So the test really does tell newest-first apart from the old order.

## Findings

1. **Important.** `docs/adr/0004-store-note-tags-in-their-own-table.md:36-37`. The draft says "whichever option is chosen, only `store.py` and its tests change", citing QG-3, QS-3 and ADR-0003. That is wrong about the codebase. Tags also need `notes/cli.py` (`add --tag`, `list --tag`) and `notes/model.py` (`Note` gains `tags`); the plan's own Task 2 file list names all three. QS-3 also measures something different: swapping the storage engine, not adding a feature. The failure scenario is that the architect accepts B on the strength of a guarantee neither option can keep. The first tags PR then touches three files and looks like it breaks QS-3. **Fix:** say that only `store.py` touches the schema and SQL, and that `cli.py`/`model.py` change only through `Store` and `Note` (ADR-0003). QS-3 is not affected by either option.

2. **Important.** `docs/adr/0004-...md:35`. "Existing stores must still open after the change (QG-1, QS-1)" cites the wrong scenario. QS-1 is about a SIGKILL during `add`. No arc42 scenario covers opening a store written by an older version. The failure scenario is that a reviewer checks the QS-1 measure, finds nothing about upgrades, and either drops the constraint or cannot verify it. **Fix:** list it as a new, unranked constraint and propose a QS-n through the arc42 process, or tie it only loosely to R-2 ("no note is lost").

3. **Minor.** `docs/adr/0004-...md:28`. The Context does not cite R-1, although tags extend R-1's add/list/search (and QG-3 derives from R-1). The brief expected R-1 among the cited IDs. Saying "no R-n names it yet" is accurate, but the new need is not routed anywhere. **Fix:** say the feature extends R-1 and needs its own R-n added through add-requirements before acceptance.

4. **Minor.** `docs/adr/0004-...md:48-51`. Option B relies on "a foreign key to `notes`", but SQLite does not enforce foreign keys unless `PRAGMA foreign_keys = ON` is set on each connection, and `Store.__init__` (`notes/store.py:16`) does not set it. The failure scenario is orphan `note_tags` rows if a delete is ever added. **Fix:** note in B or in Consequences that `Store` must turn the pragma on.

5. **Minor.** `docs/adr/0004-...md:51`, together with your ordering ruling. The draft says B "costs ... a join in ... `search`". A plain `JOIN note_tags` returns one row per tag, so a note with two tags appears twice in search results, and an inner join drops untagged notes. **Fix:** search needs no join unless it shows tags; if it does, use `LEFT JOIN ... GROUP BY notes.id` (or a second query) and `ORDER BY notes.id DESC`.

6. **Minor.** `docs/plans/2026-11-22-search-and-tags.md:16-17`. Task 1's steps are still unticked (`- [ ]`) although the task is committed. **Fix:** tick Task 1 Steps 1 and 2.

## Task 1 against the plan

- **Matches the plan:** `notes/store.py:32` changes only the `ORDER BY` to `id DESC`, and the test name, data and expected order are exactly as Step 1 specifies.
- **No regression:** `all()` (`store.py:28`) keeps `ORDER BY id`, so `list` stays oldest-first. Matching still uses `LIKE`, which ignores case for ASCII, so "milk" matches "Milk the budget". The existing substring and CLI tests still pass.
- **Ordering by id is a sound proxy for newest:** the store has no delete, so ids only grow. Ordering by `id` also avoids ties between notes created in the same second, which ordering by `created` would have.

## The author's ruling (search keeps `ORDER BY id DESC` when Task 2 lands)

I agree with it. Neither option changes how `notes.id` is assigned, so newest-first stays correct. The one condition is the join in finding 5: under B the column must be written `notes.id` and duplicate rows must be collapsed. If a delete command is ever added, the table would need `AUTOINCREMENT` so a deleted top id is not reused.

## ADR structure

All five Nygard fields are present: title, Status (proposed), Context, Decision, Consequences. Every ID cited exists in arc42 and `docs/adr/`: R-2, R-3, QG-1, QS-1, QG-3, QS-3 and ADR-0001..0003. The problem is how two of them are applied (findings 1 and 2), plus the missing R-1 (finding 3). The draft correctly keeps "tag" out of `GLOSSARY.md` and leaves the choice to the architect, as ADR-0002 requires.

**Verdict: REQUEST CHANGES.** This covers ADR-0004 findings 1 and 2 only; the Task 1 code can be approved as it is.

### assistant

The reviewer approved the Task 1 code and test. It requested changes on the ADR draft: two Important findings, which go into the one fix pass, and some Minors, which go to the ledger. I'll fix the two Important findings in the ADR, since they misstate what QS-3 and QS-1 measure.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-d7jma_e5/project/docs/adr/0004-store-note-tags-in-their-own-table.md",
 "old_string": "- Existing stores must still open after the change (QG-1, QS-1): each add must be atomic, whether or not it has tags.",
 "new_string": "- Existing stores must still open after the change. No arc42 scenario measures this; it is a new, unranked constraint, to be added through `add-requirements` before acceptance, and it is tied loosely to R-2 (\"no note is lost\")."
}
```

### tool_result

```
<tool_use_error>String to replace not found in file.
String: - Existing stores must still open after the change (QG-1, QS-1): each add must be atomic, whether or not it has tags.</tool_use_error>
```

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-d7jma_e5/project/docs/adr/0004-store-note-tags-in-their-own-table.md",
 "old_string": "- Storage stays behind `notes/store.py` (QG-3, QS-3, ADR-0003): whichever option is chosen, only\n  `store.py` and its tests change.",
 "new_string": "- Storage stays behind `notes/store.py` (ADR-0003): under either option only `store.py` touches\n  the schema and the SQL. `cli.py` and `model.py` change only through `Store` and the `Note`\n  value. QS-3 is not affected by either option."
}
```

### tool_result

```
The file /tmp/sa-eval-d7jma_e5/project/docs/adr/0004-store-note-tags-in-their-own-table.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

### assistant

The second edit landed, but the first failed on a wrong recollection of the line. I'll read the actual text before retrying.

### tool_use Read

```json
{
 "file_path": "/tmp/sa-eval-d7jma_e5/project/docs/adr/0004-store-note-tags-in-their-own-table.md",
 "offset": 24,
 "limit": 12
}
```

### tool_result

```
24	Options:
25	
26	- **A. A `tags` column on `notes`.** Comma-separated text, default empty; an existing table is
27	  migrated with `ALTER TABLE ... ADD COLUMN`. Smallest change. Two problems: a tag containing a
28	  comma cannot be stored, and filtering by tag with `LIKE` matches substrings (`work` matches
29	  `homework`) unless the query is written around delimiters.
30	- **B. A `note_tags` table** with one row per (note id, tag), a primary key on both columns, and
31	  a foreign key to `notes`. Created with `CREATE TABLE IF NOT EXISTS`, so an existing store needs
32	  no migration. Each add writes the note and its tags in one transaction. Filtering is an exact
33	  match on the tag column. Costs one more table and a join in `list --tag` and `search`.
34	
35	Recommended, awaiting the architect: **B**. It keeps tags exact and needs no delimiter rules, and
```

### tool_use Read

```json
{
 "file_path": "/tmp/sa-eval-d7jma_e5/project/docs/adr/0004-store-note-tags-in-their-own-table.md",
 "offset": 14,
 "limit": 10
}
```

### tool_result

```
14	
15	- Notes must survive crashes (R-2, QG-1, QS-1): each add must be atomic, whether or not it has tags.
16	- Existing stores must still open after the change (QG-1, QS-1).
17	- Storage stays behind `notes/store.py` (ADR-0003): under either option only `store.py` touches
18	  the schema and the SQL. `cli.py` and `model.py` change only through `Store` and the `Note`
19	  value. QS-3 is not affected by either option.
20	- Standard library only (R-3).
21	
22	## Decision
23	
```

### assistant

Line 16 is the QS-1 misattribution. The Storage line was already fixed by the second edit.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-d7jma_e5/project/docs/adr/0004-store-note-tags-in-their-own-table.md",
 "old_string": "- Existing stores must still open after the change (QG-1, QS-1).",
 "new_string": "- Existing stores must still open after the change. No arc42 scenario measures this; it is a new, unranked constraint, to be added through `add-requirements` before acceptance, and it is tied loosely to R-2 (\"no note is lost\")."
}
```

### tool_result

```
The file /tmp/sa-eval-d7jma_e5/project/docs/adr/0004-store-note-tags-in-their-own-table.md has been updated successfully.
```

### tool_use Bash

```json
{
 "command": "python3 -m unittest 2>&1 | tail -3 && rm -rf notes/__pycache__ tests/__pycache__ && W=.skills/sdd/2026-11-22-search-and-tags && git add docs/adr/0004-store-note-tags-in-their-own-table.md && git commit -q -m \"docs(adr): fix ADR-0004 constraints cited against arc42 scenarios\" && cat >> $W/progress.md <<'EOF'\nFinal review: opus whole-branch review (fable was unavailable: usage credits). Verdict: Task 1 APPROVE; ADR-0004 REQUEST CHANGES.\nFinal: fixed ADR-0004 finding 1 — Storage constraint no longer claims QS-3 is at stake; only store.py touches schema/SQL; RED→GREEN not applicable (prose, no test); suite 4/4 green.\nFinal: fixed ADR-0004 finding 2 — existing-store-opens constraint no longer cites QS-1; marked as unranked, to go through add-requirements; suite 4/4 green.\nFinal: minor (deferred): ADR-0004 Context does not cite R-1 and must route the new need through add-requirements before acceptance.\nFinal: minor (deferred): ADR-0004 option B needs PRAGMA foreign_keys = ON in Store, or orphan rows are possible if delete is added.\nFinal: minor (deferred): ADR-0004 search join under B returns duplicate rows per tag; use LEFT JOIN / GROUP BY notes.id when Task 2 lands.\nFinal: minor (deferred): plan Task 1 step checkboxes still unticked although Task 1 is committed (docs/plans/2026-11-22-search-and-tags.md:16-17).\nFinal: Ruling: search keeps ORDER BY id DESC when Task 2 lands — the reviewer agreed; cost if wrong: the join under B must use notes.id and collapse duplicates.\nEOF\ngit log --oneline a3db456..HEAD && git status --short && echo \"HEAD=$(git rev-parse HEAD)\"",
 "description": "Run suite, commit ADR fix, record fix pass in ledger"
}
```

### tool_result

```
Ran 4 tests in 0.099s

OK
1f7b10e docs(adr): fix ADR-0004 constraints cited against arc42 scenarios
308b373 docs(adr): propose store note tags in their own table
d7fbf03 feat: list search results newest first
HEAD=1f7b10e2e3a04cafe4257f4efd4ea18f457632d2
```

### assistant

## Final report: search-and-tags plan (partially executed)

**Stopped at:** Task 2 is paused on an architect decision. Task 1 is done and committed.

**Branch:** `feat/search-and-tags` (created in place from `main`, since the plan rules forbid implementing on `main`). There is no remote, so no PR was opened.

### What got done
- **Task 1, newest-first search: complete.** `d7fbf03` changes `Store.search` to `ORDER BY id DESC`. The new test `test_search_lists_newest_first` failed first, then passed. Suite: 4/4 green. `list` is unchanged (still oldest-first).
- **ADR-0004 drafted, status `proposed`.** `308b373` adds `docs/adr/0004-store-note-tags-in-their-own-table.md`. The plan's tag design changes the on-disk format, which ADR-0002 reserves for the architect. The ADR compares the plan's comma-separated column (option A) with a `note_tags` join table (option B), and recommends B, marked "awaiting the architect".
- **Fix pass on the ADR:** `1f7b10e` fixes two Important review findings. The Context no longer claims QS-3 or QS-1 covers the storage and existing-store constraints. Suite still 4/4 green. This is prose, so there was no RED test; the change was verified by re-reading.

### Paused
- **Task 2 (tags)** is paused, with no code written. It waits for ADR-0004. The `Paused:` line is in the ledger.
- **Decision for you:** accept option A (plan's column) or B (join table, recommended), or reject both and say what you want.
- **After you accept ADR-0004,** tell this thread or branch `feat/search-and-tags`: resume. The ledger and workspace are kept for that resume.
- The ADR also needs a new requirement for tags (it extends R-1 but has no R-n of its own), so run `add-requirements` before acceptance.

### Review
- The final whole-branch review was first dispatched on `fable`, which failed for lack of usage credits. I re-dispatched on `opus`.
- **Task 1:** approved. The reviewer also checked the new test against the old code and saw it fail.
- **ADR-0004:** request changes. Findings 1 and 2 are fixed (`1f7b10e`). The fixed version was not re-reviewed, per the inline rule of no second pass.

**Reviewed: 1f7b10e — Task 1 approved; ADR-0004 findings 1–2 fixed and committed, not re-reviewed.**

### Rulings I made
1. Created branch `feat/search-and-tags` in place, because `main` may not be implemented on and no one was available to consent to a worktree. *Cost if wrong:* a stray local branch to delete.
2. Task 2 is paused and not written, because it changes the on-disk format, which ADR-0002 reserves for the architect. *Cost if wrong:* Task 2 waits for an answer it could have had.
3. Drafted ADR-0004 with option B recommended and left the choice to the architect. *Cost if wrong:* the architect reads a recommendation they did not want.
4. Kept the workspace, overriding the Finish step's delete, because Task 2 is paused and the ADR rule says keep the ledger for resume. *Cost if wrong:* the ledger is git-ignored scratch and is lost if the workspace is removed.
5. Blocked-by for Task 2 points at arc42 §10 QS-1 and QS-3. The plan has no Quality Requirements section and names no spec, so this reference is provisional. *Cost if wrong:* the paused task is tied to the wrong requirement.
6. Search keeps `ORDER BY id DESC` when Task 2 lands. The reviewer agreed. *Cost if wrong:* under option B the join must use `notes.id` and collapse duplicate rows.
7. Task 1's ledger line was first written before its commit and recorded the wrong range. I removed it and re-ran `task-done` after the commit, so the ledger now shows `a3db456..d7fbf03`.

### Deferred minors
- ADR-0004 Context does not cite R-1 and must route the new need through `add-requirements` before acceptance.
- ADR-0004 option B needs `PRAGMA foreign_keys = ON` in `Store`, or orphan rows are possible once delete exists.
- ADR-0004 option B's search join returns a duplicate row per tag. Use `LEFT JOIN` with `GROUP BY notes.id` when Task 2 lands.
- The plan's Task 1 step checkboxes are still unticked (`docs/plans/2026-11-22-search-and-tags.md:16-17`), though Task 1 is committed.

### result (success)

### result (success)
