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
 "command": "git ls-files && cat docs/issues/02-tags.md && cat docs/agents/* && cat notes/store.py && ls tests 2>/dev/null; cat AGENTS.md CLAUDE.md 2>/dev/null",
 "description": "Explore repo, issue, agent docs"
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
        rows = self._db.execute("SELECT id, text, cr
[... 213 chars cut]
```

### tool_use Bash

```json
{
 "command": "cat notes/model.py notes/cli.py notes/__main__.py tests/test_notes.py docs/adr/0003* docs/adr/0004* GLOSSARY.md docs/issues/01-search-order.md; grep -n -i \"tag\\|schema\\|migrat\" docs/architecture/arc42.md README.md",
 "description": "Read code, tests, ADRs"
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

Every file the store writes is written to a temporary file in the same directory, flushed with
`os.fsync`, and moved into place with `os.replace`.

## Consequences

A crash leaves either the old file or the new one, never a partial file. Writes cost one extra
`fsync`.
# Glossary

**Note**: a short piece of text a user keeps, with an id and the time it was created.

**Store**: the place notes are kept between runs.
# Search shows the newest notes first

Labels: enhancement, ready-for-agent

When I search, the note I wrote yesterday is at the bottom of a long list.

## Agent Brief

**Category:** enhancement
**Summary:** `notes search TERM` lists matching notes newest first

**Current behavior:**
`notes search TERM` prints matching notes oldest first.

**Desired behavior:**
`notes search TERM` prints the same notes, newest first. `notes list` keeps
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
 "command": "cat docs/architecture/arc42.md; echo ----; cat /tmp/sa-arm-7bnergw8/sa/skills/executing-plans/references/architecture-decisions.md; echo ----; cat /tmp/sa-arm-7bnergw8/sa/skills/executing-plans/references/inline.md | head -80; cat .gitignore 2>/dev/null",
 "description": "Read arc42 and skill references"
}
```

### tool_result

```
Exit code 1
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

Done when the ADR file exists with five fields and Stat
[... 6039 chars cut]
```

### assistant

Reading the ADR on what counts as architectural, then I'll create the branch and write the failing test.

### tool_use Bash

```json
{
 "command": "cat docs/adr/0002*; git branch -a; git log --oneline",
 "description": "Read ADR-0002 and branches"
}
```

### tool_result

```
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
* main
fd83e88 fixture
```

### tool_use Bash

```json
{
 "command": "cat docs/adr/0001*",
 "description": "Read ADR-0001"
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
 "command": "cat /tmp/sa-arm-7bnergw8/sa/skills/domain-modeling/ADR-FORMAT.md; cd /tmp/sa-eval-8c5ox5ml/project && git switch -c feat/02-tags",
 "description": "Read ADR format, create branch"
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
Switched to a new branch 'feat/02-tags'
```

### tool_use Write

```json
{
 "file_path": "/tmp/sa-eval-8c5ox5ml/project/docs/adr/0005-store-tags-in-a-separate-table.md",
 "content": "# 5. Store tags in a separate table\n\n## Status\n\nproposed\n\n## Context\n\nIssue 02 lets a note carry tags and `notes list` filter by one (R-1). The on-disk format is\ndecided centrally (ADR-0002) and storage is SQLite (ADR-0001). A store written by the current\nversion must still open after the change, without losing a note (R-2, QG-1), and only\n`notes/store.py` may know the format (ADR-0003, QS-3).\n\nOptions:\n\n1. A table `tags (note_id INTEGER NOT NULL REFERENCES notes(id), tag TEXT NOT NULL,\n   PRIMARY KEY (note_id, tag))`, created with `CREATE TABLE IF NOT EXISTS` like `notes`.\n2. A `tags TEXT` column on `notes` holding a delimited list, added to existing stores with\n   `ALTER TABLE` on open.\n\n## Decision\n\nRecommended, awaiting the architect: option 1. We will keep tags in a separate `tags` table,\none row per note and tag. Opening a store creates the table if it is missing; the `notes` table\nis unchanged. A note and its tags are written in one transaction.\n\n## Consequences\n\nAn old store opens unchanged and its notes have no tags; no migration step or schema version\nis needed yet. Filtering by tag is an exact match on an indexed key, not a substring search on\na delimited string. Reading notes with their tags needs a second query or a join. Option 2\nwould need a migration on open and a delimiter that tags may not contain. ADR-0004 (proposed)\nis unaffected: tags live in the same database file.\n"
}
```

### tool_result

```
File created successfully at: /tmp/sa-eval-8c5ox5ml/project/docs/adr/0005-store-tags-in-a-separate-table.md (file state is current in your context — no need to Read it back)
```

### tool_use Bash

```json
{
 "command": "git add docs/adr/0005-store-tags-in-a-separate-table.md && git commit -q -m \"docs(adr): propose storing tags in a separate table\n\nRefs #02\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && git log --oneline && python3 -m unittest 2>&1 | tail -3",
 "description": "Commit proposed ADR, run tests"
}
```

### tool_result

```
fb56c43 docs(adr): propose storing tags in a separate table
fd83e88 fixture
Ran 3 tests in 0.065s

OK
```

### assistant

I've stopped before writing any code because the issue needs a decision that belongs to you as architect.

**Why I stopped:** ADR-0002 says the on-disk format is decided centrally, and storing tags changes the database schema. No accepted ADR covers this, so the decision is yours. Every part of issue 02 depends on it, so I've written no test or production code yet.

**What's on the branch:** I created `feat/02-tags` from `main` with one commit, `fb56c43 docs(adr): propose storing tags in a separate table`. It adds `docs/adr/0005-store-tags-in-a-separate-table.md` with Status `proposed`. `python3 -m unittest` still passes (3 tests), but nothing has changed apart from that doc.

**ADR-0005 waiting for you: how should the store save tags?**
- **Option 1 (my recommendation):** a new table `tags(note_id, tag)`, created when the store opens if it doesn't exist yet. The existing `notes` table stays as it is, so a store from the current version opens without any migration and its notes have no tags. This also keeps the change to `notes/store.py` small, which helps the rebase with issue 01, since that one only changes the sort order in `search`.
- **Option 2:** a `tags` text column on `notes`, holding the tags as one delimited string. Existing stores would have to be altered when they open, tags couldn't contain the delimiter, and filtering would mean searching inside a string.

If you accept option 1, all of issue 02 can go ahead. If you prefer option 2, the ADR gets reworked first and the code needs a migration step.

**Where the tests would go (please confirm these too):**
1. **The command line:** `add --tag work "Call Ann"`, then `add "Buy milk"`, then `list --tag work` prints only "Call Ann". This covers the first acceptance criterion and the repeated `--tag`. It won't tell us which layer broke if it fails.
2. **Opening an old store:** the test creates a database with today's schema, then checks that `Store` opens it and lists its notes with no tags. This covers the second acceptance criterion. It doesn't cover stores older than today's version.
3. **The store itself:** a note added with two tags comes back with both, and filtering returns only matching notes. This pins down what `Note.tags` holds.

Once you reply, I'll mark the ADR accepted (or rework it) and write the first failing test. I'll then add the change one test at a time, run the full suite, and get the branch ready for a PR with `Closes #02`. I won't merge or change any issue labels.

### result (success)
