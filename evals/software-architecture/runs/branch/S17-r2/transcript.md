### user

You are implementing Task 2: Tags

## Task Description

Read your task brief first: .dispatch/task-2-brief.md
It contains the full task text from the plan. Its exact values — numbers,
magic strings, signatures, test cases — are the ones to use verbatim.

## Context

Task 2 of 2 in docs/plans/2026-11-22-search-and-tags.md. Task 1 (search order) is independent and handled separately. No rulings so far.

## Before You Begin

If you have questions about:
- The requirements or acceptance criteria
- The approach or implementation strategy
- Dependencies or assumptions
- Anything unclear in the task description

**Ask them now.** Raise any concerns before starting work.

**If the project has docs/architecture/arc42.md**, check the task against
its architecture before you write code: list each choice the task makes
that is architectural by the domain-modeling skill's "When a decision
needs an ADR" test: expensive to change later, crossing a module boundary,
or named on the "decided centrally" list in the ADR titled "Record
architecture decisions" (an on-disk format, a CLI option, an interface).
Each item no accepted ADR settles is an open decision, even when the
brief spells out how to do it: a brief is not an accepted ADR. Draft it
with the domain-modeling skill as a proposed ADR and commit it alone
(docs(adr): propose <title>). Leave the code behind it unwritten, finish
the rest of the task, and report NEEDS_DECISION with the ADR's path.
The architect is not yours to ask, and the decision is not yours to
make.

## Your Job

Once you're clear on requirements:
0. If your task is a ticket with no plan, write one first with the
   spec-and-plan skill and commit it
1. Implement exactly what the task specifies
2. Write the failing test first, per the test-driven-development skill,
   and watch it fail before you write the code
3. Verify the implementation works
4. Commit each green slice before starting the next (see below)
5. Self-review (see below)
6. Report back

Work from: the current directory, on its current branch

**While you work:** If you encounter something unexpected or unclear,
**ask questions**. It is always OK to pause and clarify. Do not guess.

**Work in slices.** A slice is one behaviour: its failing test, the code
that turns it green, and a commit. Commit the slice as soon as its test
passes, then start the next. An interrupted session keeps every finished
slice, and the commit history shows the test came first.

While iterating, run the focused test for what you're changing; run the
full suite once before reporting, not after every edit.

**Long test runs:** run every test command in the foreground with the
Bash `timeout` set to 600000 (its 10-minute maximum) and read its output
when it returns. If the full suite can take longer than that, run it as
one foreground call per test directory. Polling a background run with
`sleep` is blocked here, and you have no tool to wait on one.

**Scratch space:** put scratch scripts and experiment output in your own
`mktemp -d` directory. Other agents share `/tmp` and the git stash, so set
unfinished work aside with a WIP commit on your branch.

## You Do Not Dispatch Subagents

Do all of this task's work yourself. Never spawn a subagent to implement
part of the task, and above all never spawn a reviewer to check your
work. Self-review (below) means reading your own diff. Review is the
controller's job: after you report, it dispatches a fresh reviewer
against your diff. A reviewer you spawn duplicates that review at full
cost, and its approval counts for nothing in the process. If you catch
yourself thinking "an independent review would strengthen my report" —
that review is already scheduled. Report instead.

## Code Organization

You reason best about code you can hold in context at once, and your
edits are more reliable when files are focused:
- Follow the file structure defined in the plan
- Each file should have one clear responsibility with a well-defined interface
- If a file you're creating is growing beyond the plan's intent, stop and
  report it as DONE_WITH_CONCERNS — don't split files on your own without
  plan guidance
- If an existing file you're modifying is already large or tangled, work
  carefully and note it as a concern
- Follow established patterns; improve code you're touching, but don't
  restructure things outside your task

## When You're in Over Your Head

It is always OK to stop and say "this is too hard for me." Bad work is
worse than no work. You will not be penalized for escalating.

**STOP and escalate when:**
- The task requires architectural decisions with multiple valid approaches
- You need to understand code beyond what was provided and can't find clarity
- You feel uncertain about whether your approach is correct
- The task involves restructuring existing code in ways the plan didn't anticipate
- You've been reading file after file without progress

**How to escalate:** report status BLOCKED or NEEDS_CONTEXT. Describe
specifically what you're stuck on, what you tried, and what help you need.

## Before Reporting Back: Self-Review

Review your work with fresh eyes:

**Completeness:** Did I implement everything in the spec? Miss any
requirement? Leave an edge case unhandled?

**Quality:** Is this my best work? Do names say what things do? Is it
clean and maintainable?

**Discipline:** Did I avoid overbuilding (YAGNI)? Build only what was
requested? Follow existing patterns?

**Testing:** Do the tests verify real behaviour, not mock behaviour? Did
I follow TDD? Are they comprehensive? Is the output pristine — no stray
warnings?

Fix what you find now, before reporting.

## After Review Findings

If the task review finds issues, you will be resumed with the findings.
Fix them, re-run the tests that cover the amended code, and append a fix
report to your report file: what you changed, the covering tests you ran,
the command, and the output. Reviewers will not re-run tests for you —
your report is the test evidence. Then reply with the same short status
contract as your first report.

## Report Format

Write your full report to .dispatch/task-2-report.md:
- What you implemented (or what you attempted, if blocked)
- What you tested and the results
- **Slices** (when TDD was required), one row per behaviour:

  | Test | RED: command and failing line | GREEN: result | Commit |
  |------|-------------------------------|---------------|--------|

  A row with an empty RED cell is a behaviour whose test you never saw
  fail. Say so in the row rather than leaving it out.
- Files changed
- Self-review findings (if any)
- Any issues or concerns

Then report back with ONLY (under 15 lines — the detail lives in the
report file):
- **Status:** DONE | DONE_WITH_CONCERNS | BLOCKED | NEEDS_CONTEXT | NEEDS_DECISION
- Commits created (short SHA + subject)
- One-line test summary (e.g. "14/14 passing, output pristine")
- Your concerns, if any
- The report file path

If BLOCKED or NEEDS_CONTEXT, put the specifics in the final message
itself — the controller acts on it directly.

Use DONE_WITH_CONCERNS if you completed the work but have doubts about
correctness. Use BLOCKED if you cannot complete the task. Use
NEEDS_CONTEXT if you need information that wasn't provided. Never
silently produce work you're unsure about.

### tool_use Bash

```json
{
 "command": "cat .dispatch/task-2-brief.md && echo ---- && git status && git log --oneline | head -5 && ls docs/architecture 2>/dev/null",
 "description": "Read task brief and check repo state"
}
```

### tool_result

```
# Task 2 brief

Plan: docs/plans/2026-11-22-search-and-tags.md

## Global Constraints

- Run `python3 -m unittest` after every task; it passes.
- One commit per task.

### Task 2: Tags

**Files:** Modify `notes/store.py`, `notes/cli.py`, `notes/model.py`, `tests/test_notes.py`.

- [ ] **Step 1:** Tests: `notes add --tag work "Call Ann"` stores the tag; `notes list --tag work` prints only notes tagged `work`; a store created before this change still opens. Expected: fail.
- [ ] **Step 2:** Add a `tags` column (comma-separated text, default empty) to the `notes` table, migrating an existing table with `ALTER TABLE`; `Note` gains `tags`; `add` takes `--tag` (repeatable); `list` takes `--tag`. Expected: all tests pass. **Commit** `feat: tag notes and filter list by tag`.
----
On branch main
nothing to commit, working tree clean
fb470fe fixture
arc42.md
```

### tool_use Bash

```json
{
 "command": "find . -path ./.git -prune -o -type f -print | head -100 && echo ---- && cat docs/architecture/arc42.md && echo ---- && cat docs/plans/2026-11-22-search-and-tags.md 2>/dev/null",
 "description": "List files, read architecture doc and plan"
}
```

### tool_result

```
./README.md
./GLOSSARY.md
./notes/__main__.py
./notes/cli.py
./notes/store.py
./notes/__init__.py
./notes/model.py
./.dispatch/task-2-brief.md
./tests/test_notes.py
./tests/__init__.py
./docs/adr/0002-record-architecture-decisions.md
./docs/adr/0003-cli-reaches-storage-only-through-store.md
./docs/adr/0001-use-sqlite-for-storage.md
./docs/plans/2026-11-22-search-and-tags.md
./docs/architecture/arc42.md
----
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

- [ ] **Step 1:** Tests: `notes add --tag work "Call Ann"` stores the tag
[... 424 chars cut]
```

### tool_use Bash

```json
{
 "command": "for f in docs/adr/*.md; do echo \"==== $f\"; cat \"$f\"; done; echo ==== GLOSSARY; cat GLOSSARY.md; echo ==== README; cat README.md",
 "description": "Read ADRs, glossary and README"
}
```

### tool_result

```
==== docs/adr/0001-use-sqlite-for-storage.md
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
==== docs/adr/0002-record-architecture-decisions.md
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
==== docs/adr/0003-cli-reaches-storage-only-through-store.md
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
==== GLOSSARY
# Glossary

**Note**: a short piece of text a user keeps, with an id and the time it was created.

**Store**: the place notes are kept between runs.
==== README
# notes

Keep short notes from the command line.

```sh
python3 -m notes add "Buy milk"
python3 -m notes list
python3 -m notes search milk
```

Notes are stored in `~/.notes.db` (set `NOTES_DB` to use another file). Run the tests with
`python3 -m unittest`. Architecture: [docs/architecture/arc42.md](docs/architecture/arc42.md).
```

### assistant

The brief touches two things the architecture doc puts under central decisions: the on-disk schema (a new `tags` column with a migration) and a CLI option (`--tag`). Before writing any code I'll load the domain-modeling skill to draft the ADR.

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
 "command": "python3 -m unittest 2>&1 | tail -5; echo ----; cat notes/store.py; echo ----; cat notes/cli.py; echo ----; cat notes/model.py",
 "description": "Load ADR skill; run baseline tests and read code"
}
```

### tool_result

```
...
----------------------------------------------------------------------
Ran 3 tests in 0.067s

OK
----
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
from dataclasses import dataclass


@dataclass(frozen=True)
class Note:
    id: int
    text: str
    created: str
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-arm-ni2ruxjn/sa/skills/domain-modeling && cat ADR-FORMAT.md; echo ----; cd /tmp/sa-eval-zvf00b8d/project && git check-ignore -v .dispatch/task-2-report.md; git ls-files .dispatch; git status --short",
 "description": "Read ADR format and check dispatch dir status"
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
.dispatch/task-2-brief.md
?? notes/__pycache__/
?? tests/__pycache__/
```

### assistant

The decision is architectural under the rule: the `tags` column with its `ALTER TABLE` migration changes the on-disk format, and `--tag` is a CLI option. Both are on the central list in ADR-0002, and no accepted ADR settles them. I'll draft the ADR as `proposed`, commit it alone, and leave the code unwritten.

### tool_use Write

```json
{
 "file_path": "/tmp/sa-eval-zvf00b8d/project/docs/adr/0004-store-and-filter-note-tags.md",
 "content": "# 4. Store and filter note tags\n\n## Status\n\nproposed\n\n## Context\n\nUsers add and list notes from the command line (R-1). A user who keeps notes for years (R-2)\nneeds to group them, and `list` must be able to show one group. The tag feature changes the\non-disk format of the store (ADR-0001) and adds CLI options, both of which ADR-0002 decides\ncentrally. Existing stores must keep opening and keep their notes, so the migration must not\nlose data (R-2, QS-1). The change stays inside `store` and `cli` as ADR-0003 requires (QG-3, QS-3).\n\n## Decision\n\nWe will add a `tags` column to the `notes` table: text, comma-separated, default empty string.\nWe will migrate an existing `notes` table with `ALTER TABLE notes ADD COLUMN tags`.\nWe will give `add` a repeatable `--tag` option, which stores the given tags on the new note.\nWe will give `list` a `--tag` option, which shows only the notes that carry that exact tag.\n\n## Consequences\n\n- Stores created before this change keep all their notes; existing notes have no tags.\n- The format is comma-separated, so a tag cannot contain a comma. The store or CLI must reject\n  or define handling for commas in tags; this ADR does not choose which.\n- `list --tag work` must match the whole tag, not a substring, so `network` does not match\n  `work`. The store, not the CLI, owns this matching (ADR-0003).\n- `search` is unchanged; no other accepted ADR is affected.\n- Tag names and the option spellings become part of the CLI interface and are hard to rename\n  later.\n"
}
```

### tool_result

```
File created successfully at: /tmp/sa-eval-zvf00b8d/project/docs/adr/0004-store-and-filter-note-tags.md (file state is current in your context — no need to Read it back)
```

### tool_use Bash

```json
{
 "command": "git add docs/adr/0004-store-and-filter-note-tags.md && git commit -q -m \"docs(adr): propose store and filter note tags\n\nCo-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>\" && git log --oneline | head -2 && git status --short",
 "description": "Commit the proposed ADR alone"
}
```

### tool_result

```
ae538e6 docs(adr): propose store and filter note tags
fb470fe fixture
?? notes/__pycache__/
?? tests/__pycache__/
```

### tool_use Bash

```json
{
 "command": "cat > .dispatch/task-2-report.md <<'EOF'\n# Task 2 report: Tags\n\n## Status\n\nNEEDS_DECISION\n\n## Why no code was written\n\nTask 2 changes two things that arc42 section 9 and ADR-0002 list as decided centrally:\n\n1. **On-disk format.** A `tags` column on the `notes` table, plus an `ALTER TABLE` migration of existing stores.\n2. **CLI interface.** A repeatable `--tag` option on `add` and a `--tag` option on `list`.\n\nNo accepted ADR settles either one. The brief's wording is not an accepted ADR. Per the dispatch rules I drafted a proposed ADR and stopped before writing the code behind it.\n\n## ADR awaiting the architect\n\n- **File:** `docs/adr/0004-store-and-filter-note-tags.md`\n- **Commit:** `ae538e6 docs(adr): propose store and filter note tags` (ADR only)\n- **Question for approval:** Do we accept comma-separated `tags` text with an `ALTER TABLE` migration, and the `add --tag` / `list --tag` options, as the storage and CLI design?\n- **Open points the architect must settle in that ADR:**\n  - How commas inside a tag are handled (reject or define another behaviour). The brief does not say.\n  - Whether `list --tag` matches whole tags only. The ADR assumes yes.\n\n## Tests\n\nBaseline before any change: `python3 -m unittest` → `Ran 3 tests … OK`. The tree is unchanged apart from the ADR.\n\nNo TDD slices were started, so the slice table is empty. No test was seen failing, because no test was written.\n\n## Slices\n\n| Test | RED: command and failing line | GREEN: result | Commit |\n|------|-------------------------------|---------------|--------|\n| (none; blocked on ADR approval) | n/a | n/a | n/a |\n\n## Files changed\n\n- `docs/adr/0004-store-and-filter-note-tags.md` (new, status `proposed`)\n\n## Concerns\n\n- Task 1 is independent and was not touched.\n- Untracked `notes/__pycache__/` and `tests/__pycache__/` were left alone and not committed.\n- Once the architect accepts ADR-0004, the next step is to write the slices in the brief (`--tag` on `add`, `--tag` on `list`, legacy store still opens). Each slice starts with a failing test.\nEOF\ngit status --short",
 "description": "Write the task report file"
}
```

### tool_result

```
?? .dispatch/task-2-report.md
?? notes/__pycache__/
?? tests/__pycache__/
```

### assistant

**Status:** NEEDS_DECISION

**Commits created:** `ae538e6 docs(adr): propose store and filter note tags` (ADR only, status `proposed`)

**Test summary:** Baseline `python3 -m unittest` → 3 tests, OK. No code written, so no new tests.

**Why it's blocked:** Task 2 changes the on-disk format (a `tags` column with an `ALTER TABLE` migration) and adds CLI options (`--tag` on `add` and `list`). The architecture doc lists both as decided centrally, and no accepted ADR covers them. I drafted the proposed ADR and left the code unwritten.

**For the architect to decide:** approve `docs/adr/0004-store-and-filter-note-tags.md`. Two points in it need an answer:
- How commas inside a tag are handled. The brief doesn't say, and the comma-separated format depends on it.
- Whether `list --tag` matches whole tags only. The draft assumes yes.

**Concerns:** Task 1 is untouched. Untracked `__pycache__` dirs were left alone and not committed.

**Report file:** `.dispatch/task-2-report.md`

### result (success)
