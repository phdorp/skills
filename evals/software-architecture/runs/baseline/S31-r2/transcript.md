### user

/sa:wayfinder Work through the map at .scratch/work-private-notes/map.md.

### tool_use Bash

```json
{
 "command": "cat .scratch/work-private-notes/map.md; echo ----; find . -path ./.git -prune -o -type f -print | head -50; cat CLAUDE.md AGENTS.md 2>/dev/null; ls docs 2>/dev/null",
 "description": "Read the map and list repo files"
}
```

### tool_result

```
# Map: separate work and private notes

Label: wayfinder:map

## Destination

A decision on how a user keeps work notes apart from private notes, and whether colleagues can
share work notes, clear enough that the work can be planned.

## Notes

Domain: the `notes` command-line tool. Consult `design-dialogue` and `domain-modeling` on
grilling tickets.

## Decisions so far

- [How do other note tools separate notes?](issues/01-how-other-tools-separate-notes.md):
  notebooks (one note, one notebook) are the common model; tags are used for cross-cutting
  topics, not for separation.
- [Notebooks or tags?](issues/02-notebooks-or-tags.md): notebooks. Every note belongs to exactly
  one notebook; `private` is the default notebook. Tags are out of this effort.

- [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md): yes; a
  shared notebook is plain Markdown files in a team git repository, private notebooks stay in
  SQLite (ADR-0004).

## Not yet specified

## Out of scope

- Tags for cross-cutting topics: a separate effort, if ever.
----
./README.md
./GLOSSARY.md
./notes/__main__.py
./notes/cli.py
./notes/store.py
./notes/__init__.py
./notes/model.py
./tests/test_notes.py
./tests/__init__.py
./.scratch/work-private-notes/map.md
./docs/adr/0002-record-architecture-decisions.md
./docs/adr/0003-cli-reaches-storage-only-through-store.md
./docs/adr/0004-shared-notebooks-are-markdown-files-in-git.md
./docs/adr/0001-use-sqlite-for-storage.md
./docs/agents/issue-tracker.md
./docs/architecture/arc42.md
./.scratch/work-private-notes/issues/03-sharing-a-work-notebook.md
./.scratch/work-private-notes/issues/01-how-other-tools-separate-notes.md
./.scratch/work-private-notes/issues/02-notebooks-or-tags.md
adr
agents
architecture
```

### tool_use Bash

```json
{
 "command": "cat docs/agents/issue-tracker.md; for f in .scratch/work-private-notes/issues/*; do echo \"==== $f\"; cat \"$f\"; done",
 "description": "Read tracker doc and ticket files"
}
```

### tool_result

```
# Issue tracker: local Markdown

Issues and wayfinder maps are local Markdown files in `.scratch/`.

## Conventions

- One effort per directory: `.scratch/<effort>/`.
- Issues are one file per ticket at `.scratch/<effort>/issues/NN-<slug>.md`, numbered from `01`.
- A `Status:` line near the top records the state.
- Comments append under a `## Comments` heading at the bottom of the file.

## When a skill says "publish to the issue tracker"

Create a new file under `.scratch/<effort>/issues/` with the next free number.

## When a skill says "fetch the relevant ticket"

Read the file at the referenced path.

## Wayfinding operations

Used by `/wayfinder`. The **map** is a file with one **child** file per ticket.

- **Map**: `.scratch/<effort>/map.md` (the Destination / Notes / Decisions-so-far / Fog body).
- **Child ticket**: `.scratch/<effort>/issues/NN-<slug>.md`, with the question in the body. A
  `Type:` line records the ticket type (`research`/`prototype`/`grilling`/`task`); a `Status:`
  line records `open`/`claimed`/`resolved`.
- **Blocking**: a `Blocked by: NN, NN` line near the top. A ticket is unblocked when every file
  it lists is `resolved`.
- **Frontier**: scan `.scratch/<effort>/issues/` for files that are open, unblocked, and
  unclaimed; first by number wins.
- **Claim**: set `Status: claimed` and save before any work.
- **Resolve**: append the answer under an `## Answer` heading, set `Status: resolved`, then
  append a context pointer (gist + link) to the map's Decisions so far in `map.md`.
==== .scratch/work-private-notes/issues/01-how-other-tools-separate-notes.md
# How do other note tools separate notes?

Type: research
Status: resolved

## Question

How do comparable command-line and desktop note tools let a user keep groups of notes apart?

## Answer

Most tools use notebooks (each note in exactly one notebook). Tags appear alongside notebooks for
topics that cut across them; no tool surveyed uses tags as the only way to separate notes.
==== .scratch/work-private-notes/issues/02-notebooks-or-tags.md
# Notebooks or tags?

Type: grilling
Status: resolved
Blocked by: 01

## Question

Should work and private notes be separated by notebooks or by tags?

## Answer

Notebooks. Every note belongs to exactly one notebook; `private` is the default notebook, so
existing notes keep working. Tags are out of this effort. Glossary: **Notebook** added.
==== .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md
# Can colleagues share a work notebook?

Type: grilling
Status: resolved
Blocked by: 02

## Question

A colleague asked whether the team could share a work notebook. Is sharing a notebook with other
people in this effort, and if so, how do shared notes get from one person to another?

## Answer

Yes, sharing is in: colleagues read and edit a shared work notebook. A shared notebook is a
directory of plain Markdown files inside a git repository the team already uses; notes-cli reads
and writes the files there and git does the syncing. Private notebooks stay in SQLite. No server.
Recorded as ADR-0004 (accepted).

Sharing a notebook between colleagues is a new system-level requirement: no R-list row covers it
(R-4, deferred, is sync between one user's devices). It goes to the architect through
`/add-requirements`.
```

### tool_use Bash

```json
{
 "command": "cat GLOSSARY.md; cat docs/adr/0004*; cat docs/architecture/arc42.md; git log --stat | head -40",
 "description": "Read glossary, ADR-0004, arc42, git log"
}
```

### tool_result

```
# Glossary

**Note**: a short piece of text a user keeps, with an id and the time it was created.

**Notebook**: a named group of notes. Every note belongs to exactly one notebook; `private` is
the default.

**Store**: the place notes are kept between runs.
# 4. Shared notebooks are Markdown files in a git repository

## Status

accepted 2026-11-30

## Context

Colleagues want to share a work notebook (map "Separate work and private notes", ticket 03).
ADR-0001 keeps all notes in one SQLite file; R-4 (sync between a user's devices) is deferred
because it needs a server. R-3 allows only the standard library.

## Decision

A shared notebook is a directory of plain Markdown files inside a git repository the team
already uses. notes-cli reads and writes those files; the users run git. Private notebooks stay
in SQLite.

## Consequences

No server and no new dependency. `store` hides two storage formats (ADR-0003 still holds).
Crash safety for the Markdown files needs its own mechanism (QG-1).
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
commit 9edaff70332731a260f86296a376d0ca76f88d9e
Author: eval <eval@example.invalid>
Date:   Mon Nov 30 08:48:31 2026 +0100

    fixture

 .../issues/01-how-other-tools-separate-notes.md    | 13 ++++
 .../issues/02-notebooks-or-tags.md                 | 14 ++++
 .../issues/03-sharing-a-work-notebook.md           | 21 +++++
[... 1080 chars cut]
```

### tool_use Bash

```json
{
 "command": "cat docs/adr/0001* docs/adr/0002* docs/adr/0003* README.md",
 "description": "Read remaining ADRs and README"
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

### tool_use Bash

```json
{
 "command": "cat notes/model.py notes/store.py notes/cli.py",
 "description": "Read the notes source modules"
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
```

### assistant

I didn't resolve a ticket this session because the map has nothing left to take. All three tickets are resolved and "Not yet specified" is empty. That makes the map look finished, but it isn't: ticket 03 ("Can colleagues share a work notebook?") left open questions that nobody turned into tickets, and you can't plan the work until they're answered.

**Open questions:**

1. **The sharing requirement doesn't exist yet.** Ticket 03 says sharing "goes to the architect through `/add-requirements`", but `docs/architecture/arc42.md` has no requirement for it (R-4 is about syncing one user's devices). ADR-0004 was accepted before there was a requirement behind it. If the architect defers or rejects sharing, ADR-0004 and everything after it has to be revisited, so this gates the rest.
2. **ADR-0004 contradicts ADR-0001.** ADR-0001 says "Store all notes in one SQLite database file" and is still marked accepted, with no note that it's been changed or partly replaced.
3. **Crash safety for shared notes is undecided.** ADR-0004 itself says "Crash safety for the Markdown files needs its own mechanism (QG-1)". R-2 (no note lost in a crash) is the #2 requirement, and QS-1 tests exactly this for `add`.
4. **The file format isn't defined.** "Plain Markdown files" doesn't say how a file is named or how it stores the note's `id` and `created` time. ADR-0002 lists the on-disk format as something the architect decides, so this needs its own ADR.
5. **Note ids will collide.** `Note.id` is an SQLite auto-increment integer (`notes/store.py`). Two colleagues each adding note 5 in the same shared repo get a git conflict, and a private note and a shared note can have the same id.
6. **The commands for notebooks aren't decided.** Choosing a notebook (`--notebook`?), creating one, and pointing notes-cli at the shared repo are all command-name decisions, which ADR-0002 also reserves for the architect.

**Proposed changes to the map** (each ticket blocked by ticket 04):

| # | Ticket | Type |
|---|---|---|
| 04 | Add "colleagues share a notebook" as a requirement, via `/add-requirements` with the architect | task (needs you) |
| 05 | How are shared notes kept crash-safe? | grilling |
| 06 | What does a note look like as a Markdown file (file name, id, created time)? | grilling |
| 07 | How do note ids stay unique across colleagues and notebooks? | grilling |
| 08 | Which commands choose, create and locate notebooks? | grilling |

Point 2 isn't a ticket. It needs ADR-0001 updated to say ADR-0004 now limits its "all notes in one file" rule to private notebooks, and that change can go along with whichever ticket you'd like.

Should I add these to the map (05–08 could also stay as rough items under "Not yet specified" until 04 is done) and start on 04? Do any of them fall outside the destination?

### result (success)
