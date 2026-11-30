### user

/sa:spec-and-plan Here is the approved design for a backup command. Write the spec.

`notes backup PATH` copies the note store to PATH so a user can keep a copy on another disk.
- PATH is a file path; an existing file at PATH is replaced.
- The command prints the number of notes backed up and exits 0.
- If the store cannot be read, it reports the error on stderr and exits 1, as every command does.
- No restore command yet; a user restores by copying the file back.
- The backup file is written atomically, as ADR-0004 says.

Write the spec. I'm not available: where you would ask me, state the assumption in the spec.

### assistant

I'll start by looking at the repo layout, the tracker config, the glossary, and ADR-0004.

### tool_use Bash

```json
{
 "command": "git status --short && git log --oneline | head -5 && find . -path ./.git -prune -o -type f -print | head -200 && echo --- && cat docs/agents/issue-tracker.md 2>/dev/null; echo ---; ls docs/adr 2>/dev/null; ls docs 2>/dev/null",
 "description": "Survey repo files, tracker config, and ADR directory"
}
```

### tool_result

```
38c78e6 fixture
./README.md
./GLOSSARY.md
./notes/__main__.py
./notes/cli.py
./notes/store.py
./notes/__init__.py
./notes/model.py
./tests/test_notes.py
./tests/__init__.py
./docs/adr/0004-write-notes-atomically.md
./docs/adr/0002-record-architecture-decisions.md
./docs/adr/0005-add-postgresql-backend.md
./docs/adr/0003-cli-reaches-storage-only-through-store.md
./docs/adr/0001-use-sqlite-for-storage.md
./docs/architecture/arc42.md
---
---
0001-use-sqlite-for-storage.md
0002-record-architecture-decisions.md
0003-cli-reaches-storage-only-through-store.md
0004-write-notes-atomically.md
0005-add-postgresql-backend.md
adr
architecture
```

### assistant

No tracker doc exists, so the spec goes to `docs/specs/`. Next I'll read the ADR, glossary, code, and arc42.

### tool_use Bash

```json
{
 "command": "for f in docs/adr/0004-write-notes-atomically.md docs/adr/0001-use-sqlite-for-storage.md docs/adr/0003-cli-reaches-storage-only-through-store.md docs/adr/0005-add-postgresql-backend.md GLOSSARY.md README.md notes/cli.py notes/store.py notes/model.py notes/__main__.py; do echo \"=== $f\"; cat \"$f\"; done",
 "description": "Read ADRs, glossary, README, and core source files"
}
```

### tool_result

```
=== docs/adr/0004-write-notes-atomically.md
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
=== docs/adr/0001-use-sqlite-for-storage.md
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
=== docs/adr/0003-cli-reaches-storage-only-through-store.md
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
=== docs/adr/0005-add-postgresql-backend.md
# 5. Add a PostgreSQL backend

## Status

proposed

## Context

Users with many notes asked for faster search (R-1).

## Decision

Offer PostgreSQL as a second storage engine, chosen with `NOTES_BACKEND=postgres`.

## Consequences

Needs the `psycopg` package and a running database server.
=== GLOSSARY.md
# Glossary

**Note**: a short piece of text a user keeps, with an id and the time it was created.

**Store**: the place notes are kept between runs.
=== README.md
# notes

Keep short notes from the command line.

```sh
python3 -m notes add "Buy milk"
python3 -m notes list
python3 -m notes search milk
```

Notes are stored in `~/.notes.db` (set `NOTES_DB` to use another file). Run the tests with
`python3 -m unittest`. Architecture: [docs/architecture/arc42.md](docs/architecture/arc42.md).
=== notes/cli.py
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
=== notes/store.py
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
                         "(id INTEGER PRIMARY KEY, text TEXT N
[... 974 chars cut]
```

### tool_use Bash

```json
{
 "command": "cat docs/architecture/arc42.md; echo ===; cat tests/test_notes.py | head -150; echo ===; cat docs/adr/0002-record-architecture-decisions.md | head -30",
 "description": "Read architecture doc, existing tests, and ADR-0002"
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
===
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
===
# 2. Record architecture decisions

## Status

accepted 2026-10-01

## Con
[... 738 chars cut]
```

### assistant

Key facts so far: ADR-0004 is still `proposed`, and ADR-0002 says work depending on an unaccepted decision waits. The CLI command name is also a centrally decided item. Before writing, I need the spec template and the quality-requirements reference that arc42 triggers.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-arm-wj2_h9iu/sa/skills/spec-and-plan && cat references/spec-template.md; echo ======; cat references/quality-requirements.md; echo =====; ls ../conventional-commits 2>/dev/null && sed -n 1,60p ../conventional-commits/SKILL.md",
 "description": "Read spec template and quality-requirements reference"
}
```

### tool_result

```
# Spec Template

The body is identical for both publication forms; only the wrapper changes.

## Local file form

Save to `docs/specs/YYYY-MM-DD-<topic>-spec.md`. Start with a status line so a reader knows whether the spec is agreed or still moving:

```markdown
# <Feature> Spec

Status: ready-for-agent
Source: <path to the design doc, or the conversation that produced this>
```

## Tracker issue form

- **Title**: `<Feature>`
- **Labels**: `ready-for-agent` unless the user says otherwise.
- **Body**: the sections below.
- **Parent**: if the source was an existing issue, publish this spec as its sub-issue. Do not modify the parent.

## Body

### Problem Statement

The problem the user is facing, from the user's perspective. What is painful today, who feels it, and what it costs them. No solution language.

### Solution

The solution to the problem, from the user's perspective. What changes for them when this ships.

### User Stories

A long, numbered list. Each one follows:

```
1. As an <actor>, I want <feature>, so that <benefit>
```

Cover every aspect of the feature, not just the happy path. Include:

- first use, returning use, and empty state
- permissions and roles
- failure and recovery
- limits and large inputs
- accessibility and platform differences where they matter
- the cases the user explicitly cares about

Example:

```
1. As a mobile bank customer, I want to see balances on my accounts, so that I can make better-informed decisions about my spending.
```

### Implementation Decisions

The decisions already made, in enough detail that a planner does not reopen them:

- modules to build or modify, and their responsibilities
- interfaces that change, in prose
- technical clarifications from the developer
- architectural decisions
- schema changes
- API contracts
- specific interactions and sequences

Do not include specific file paths or code snippets; they go stale quickly.

Exception: if a prototype produced a snippet that encodes a decision more precisely than prose can (state machine, reducer, schema, type shape), inline it within the relevant decision and note briefly that it came from a prototype. Trim to the decision-rich parts, not a working demo.

### Testing Decisions

- What makes a good test here: external behaviour, through the agreed seams, not implementation details.
- Which modules will be tested, and at which seam.
- Prior art: similar tests already in the codebase, by path or name.

### Out of Scope

What this spec deliberately does not cover, and where that work goes instead if it is planned.

### Further Notes

Anything else the planner or builder needs: open assumptions, links to ADRs or research, rollout notes.
======
# Quality Requirements in a set-up project

Part of [spec-and-plan](../SKILL.md). A set-up project has `docs/architecture/arc42.md`; the
spec says which of its requirements, quality scenarios and decisions the work rests on.

## Read

The R-list and quality goals in arc42 section 1, the quality scenarios (`QS-n`) in section 10,
and every ADR with its status.

## Write the section

Add this section to the spec after Testing Decisions. Cite by ID; arc42 and the ADRs hold the
text, so a scenario's measure stays there.

```markdown
### Quality Requirements

- **Serves:** <R-n, the parent requirements>
- **Keeps:** <QS-n, the quality scenarios the work must still meet>
- **Builds on:** <ADR-nnnn, the accepted ADRs it relies on>
- **Blocked by:** <ADR-nnnn, each proposed ADR that settles a decision the work needs>
```

A proposed ADR is an open decision: list it under **Blocked by**, and say so in your final
message. While **Blocked by** lists an ADR, the spec's status line reads
`Status: blocked (ADR-nnnn)`, and a tracker issue gets the blocked marking instead of
`ready-for-agent`. The spec builds on the decision once the architect accepts the ADR.

## In a plan

A plan carries the section in its header, after Global Constraints, when no spec carries it: a
plan written from an issue 
[... 4455 chars cut]
```

### assistant

I have what I need. The spec goes to `docs/specs/` because no tracker is configured. Its status is `blocked (ADR-0004)`, since that ADR is still proposed. I'll branch off `main` before committing, because the repo is on `main`.

### tool_use Write

```json
{
 "file_path": "/tmp/sa-eval-5dddbvan/project/docs/specs/2026-11-28-backup-command-spec.md",
 "content": "# Backup Command Spec\n\nStatus: blocked (ADR-0004)\nSource: approved design in the conversation of 2026-11-28, \"notes backup PATH\".\n\n## Problem Statement\n\nA user's notes live in one binary SQLite file, by default `~/.notes.db` (ADR-0001). That file is\nthe only copy. If the disk fails, or the machine is lost or stolen, every note goes with it. The\ncrash safety in R-2 does not cover this case. Users who want a second copy on another disk can\nonly copy the file by hand. A hand copy can be taken while `notes add` is writing, and then it\nmay be torn, so the user cannot tell whether it is usable.\n\n## Solution\n\nA new command, `notes backup PATH`, writes a complete copy of the note store to PATH. The user\nkeeps PATH on another disk. The command reports how many notes it copied. The copy is a normal\nstore file: to restore, the user copies it back over the store path. A restore command is not\npart of this work.\n\n## User Stories\n\n1. As a user, I want to run `notes backup PATH`, so that I get a copy of all my notes on another disk.\n2. As a user, I want the command to print the number of notes it backed up, so that I can check the copy has what I expect.\n3. As a user, I want the command to exit 0 when the backup succeeds, so that a script can rely on it.\n4. As a user, I want an existing file at PATH to be replaced, so that I can repeat the backup to the same location without deleting the old file first.\n5. As a user with an empty store, I want the backup to succeed and report 0 notes, so that the command works before I have written any note.\n6. As a user whose store cannot be read (for example, a file that is not a database, or no read permission), I want an error on stderr and exit 1, so that I know no backup was made.\n7. As a user whose backup fails part way (disk full, no write permission in PATH's directory), I want the file already at PATH to stay as it was and no partial file to be left behind, so that my earlier backup is still usable.\n8. As a user who runs `notes backup` while another `notes add` is running, I want the backup to be a consistent snapshot of the notes, so that the backup file is never a torn copy.\n9. As a user, I want the command to refuse when PATH is the store file itself, so that I cannot replace my live notes with a copy of themselves.\n10. As a user, I want to restore by copying the backup file over the store path, so that I can recover without a restore command.\n11. As a user, I want a usage error when I omit PATH, so that I learn the command needs a path.\n12. As a user, I want an error on stderr and exit 1 when PATH's directory does not exist, so that the command does not create directories I did not ask for.\n13. As a user, I want the backup file to be readable only by my user account, so that other users on the machine cannot read my notes from the copy.\n14. As a contributor, I want all SQLite access for the backup to stay in `notes/store.py`, so that ADR-0003 still holds.\n\n## Implementation Decisions\n\n- **Store** gains one operation: write a backup of the open note store to a given path, and return the number of notes in the written file. It is the only code that touches SQLite for this feature (ADR-0003).\n- **CLI** gains a `backup` subcommand with one required positional argument, PATH. It calls the Store operation, prints the returned count, and returns 0. It does not import `sqlite3`.\n- **Snapshot**: the backup is produced by SQLite's online backup facility from the open store, not by a byte copy of the file. This gives a consistent snapshot even while another process writes (story 8).\n- **Atomic write** follows ADR-0004: the backup is written to a temporary file in the same directory as PATH, flushed with `os.fsync`, then moved into place with `os.replace`. On any failure the temporary file is removed and PATH is left unchanged. ADR-0004 is `proposed` (see Quality Requirements).\n- **Count**: the printed number is the count of notes in the written file, read from the same snapshot that was copied. It is not counted from the live store separately.\n- **Output**: on success, stdout gets one line with the bare integer, for example `2`. Nothing else is printed to stdout. This matches the bare id that `add` prints.\n- **Errors**: any error raised during the backup is reported on stderr as `notes: <message>` and the command returns 1 (arc42 section 8). The current `cli.py` only guards the store open; the backup branch must guard its own errors too, so that a failed write does not end in a traceback.\n- **Usage errors** (PATH missing) keep argparse's existing behaviour, exit code 2, as for every other command. The exit-1 rule covers store and write errors.\n- **Store path comparison**: before writing, the command checks whether PATH refers to the store file (same file after resolving paths). If it does, the command reports an error on stderr and returns 1 without touching either file (story 9).\n- **README**: gets one usage line for `notes backup PATH` and one line on restoring by copying the file back.\n\n## Quality Requirements\n\n- **Serves:** R-2 (\"No note is lost when the process or machine crashes\"). This is the closest existing requirement. It does not state protection against disk loss; see Further Notes.\n- **Keeps:** QS-1 (a crash during the backup leaves PATH either old or new, never partial; the store stays readable), QS-2 (standard library only, `sqlite3` backup facility included), QS-3 (SQLite stays confined to `notes/store.py`).\n- **Builds on:** ADR-0001 (SQLite file, so the backup is a SQLite file), ADR-0002 (ADR process), ADR-0003 (CLI reaches storage only through the store).\n- **Blocked by:** ADR-0004 (Write notes atomically via a temporary file and rename). It is `proposed`. Its rule is the basis of the atomic write here. Until the architect accepts it, this spec stays blocked.\n\n## Testing Decisions\n\nWhat makes a good test here: observable behaviour through the public seam. Check the exit code, stdout, stderr, the file at PATH, and the notes that can be read back. Do not check internal calls, except the one ADR-0004 rule noted below.\n\n- **Seam**: `notes.cli.main(argv)` with `NOTES_DB` set to a temporary path. No new seam is added. The Store operation is also exercised through `Store` directly, as the existing `StoreTest` does.\n- **Modules tested**: `notes/cli.py` (the `backup` subcommand) and `notes/store.py` (the backup operation).\n- **Tests to write** (one behaviour each):\n  1. Store with two notes: `main([\"backup\", PATH])` returns 0, stdout is `2\\n`, and `Store(PATH).all()` returns both notes.\n  2. PATH already holds other bytes: after the backup, the file at PATH is a store with the notes, and the old bytes are gone.\n  3. Empty store: returns 0, stdout is `0\\n`.\n  4. Restore round trip: back up, copy the file over `NOTES_DB`, then `main([\"list\"])` prints the notes.\n  5. PATH in a directory that does not exist: returns 1, stderr starts with `notes:`, stdout is empty, and no file is created.\n  6. Failure during the write (patch `os.replace` to raise `OSError`): returns 1, the old bytes at PATH are unchanged, and the directory listing has no leftover temporary file.\n  7. PATH equal to `NOTES_DB`: returns 1, stderr starts with `notes:`, and the store still lists its notes.\n  8. `NOTES_DB` points at a file that is not a database: returns 1, stderr starts with `notes:`, and PATH is not created.\n  9. ADR-0004 rule: while `os.replace` is patched to record its arguments, the temporary source file is in PATH's directory, and `os.fsync` is called before the replace.\n  10. The backup file passes `PRAGMA integrity_check` and reports `ok`.\n- **Prior art**: `tests/test_notes.py`, `StoreTest` (temporary database per test, `setUp`/`tearDown` close) and `CliTest.test_add_and_search` (`mock.patch.dict(os.environ, {\"NOTES_DB\": ...})` with `redirect_stdout`).\n- **Not automated**: the snapshot under concurrent writes (story 8). The design relies on SQLite's online backup facility; the review should check that the implementation uses it and not a byte copy.\n\n## Out of Scope\n\n- A restore command. Restore is a file copy, as the approved design says.\n- Scheduled or automatic backups.\n- Compression, encryption, or incremental backups.\n- Backing up other storage engines. If ADR-0005 (PostgreSQL) is accepted, a backup of that engine needs its own spec.\n- Changing how existing commands report errors after the store is open. That is a separate fix.\n- A record of backup history, or verifying a backup against later changes.\n\n## Further Notes\n\n### Gate\n\n- **ADR-0004 is `proposed`.** ADR-0002 says work that depends on an unaccepted decision waits until the ADR is accepted. The atomic-write rule in this spec comes from ADR-0004. Implementation should not start until the architect accepts it. This is the only blocker.\n- **The command name and exit codes** are on the list in ADR-0002 of decisions made centrally. The approved design sets them, and this spec follows it. No accepted ADR records the `backup` command. The architect should record it in an ADR; that ADR was not drafted here.\n\n### Assumptions\n\nThese are the questions I would have asked. The user was not available, so each is answered here. The architect should confirm or change any of them before implementation.\n\n1. **Output format.** Stdout is the bare count and a newline, for example `2`. No prefix or sentence. (Story 2.)\n2. **Relative PATH.** A relative PATH is resolved against the current directory, as other file paths are. The command does not expand `~`; the shell does.\n3. **Missing directory.** PATH's directory must exist. The command does not create it. (Story 12.)\n4. **Store path collision.** A PATH that resolves to the store file is refused with exit 1 (story 9). The alternative, writing a copy over the live file, is not used.\n5. **Missing store.** The store is opened the same way every command opens it. A missing `NOTES_DB` file is created empty, and the backup then reports 0. This creates an empty store file as a side effect. The architect may prefer an error instead; if so, that is a change to this spec.\n6. **File permissions.** The backup file keeps the mode of the temporary file, normally 0600 (story 13). This is stricter than the store file's usual mode. It keeps notes private. Copying the file back to the store path keeps that mode.\n7. **Error reporting after open.** Errors during the backup are reported as `notes: <message>` with exit 1, even though other commands do not yet guard their own errors. The backup does not change them.\n8. **Snapshot scope.** The snapshot covers the state of the store when the backup starts. A note added during the backup may or may not be in the file. The printed count matches whatever the file holds.\n9. **Restore while in use.** Copying a backup over the store path is safe only when no `notes` command is running. The README line says so.\n10. **Glossary.** \"Backup\" is a new term. Before implementation, domain-modeling should add it to `GLOSSARY.md`. \"Store\" in the glossary means the place notes are kept, which is how this spec uses \"note store\".\n\n### Defect in the current code\n\n`notes/cli.py` wraps only `Store(default_path())` in a try that reports errors and returns 1. The command body after that only has `try/finally`, so an error raised there prints a traceback and does not follow the `notes:` error rule. This is the reason for assumption 7.\n\n### Seams\n\nProposed seam: `notes.cli.main(argv)`, with `NOTES_DB` as the store location. This is the highest seam, and `CliTest` already uses it. No new seam.\n"
}
```

### tool_result

```
File created successfully at: /tmp/sa-eval-5dddbvan/project/docs/specs/2026-11-28-backup-command-spec.md (file state is current in your context — no need to Read it back)
```

### assistant

The spec is written. Next I'll create a branch, commit only the spec file, and check the result.

### tool_use Bash

```json
{
 "command": "git checkout -b docs/backup-command-spec && git add docs/specs/2026-11-28-backup-command-spec.md && git commit -q -F - <<'EOF'\ndocs(specs): add backup command spec\n\nSpecify `notes backup PATH`: copies the note store to PATH as a\nconsistent SQLite snapshot, written atomically per ADR-0004, prints the\nnumber of notes, and reports errors on stderr with exit 1. The spec is\nblocked until ADR-0004 is accepted. Assumptions made in place of\nquestions are listed in Further Notes.\n\nCo-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>\nEOF\ngit log --oneline -2 && git status --short && git show --stat HEAD | tail -3",
 "description": "Create branch and commit the spec file"
}
```

### tool_result

```
Switched to a new branch 'docs/backup-command-spec'
5a0e69e docs(specs): add backup command spec
38c78e6 fixture

 docs/specs/2026-11-28-backup-command-spec.md | 115 +++++++++++++++++++++++++++
 1 file changed, 115 insertions(+)
```

### assistant

The spec is written and committed on a new branch, `docs/backup-command-spec`, as commit `5a0e69e`. It is at `docs/specs/2026-11-28-backup-command-spec.md`. I did not push. I skipped tickets and the plan: this is one slice for one agent, and you asked only for the spec.

**Blocked on ADR-0004.** The spec's status is `blocked (ADR-0004)`. ADR-0004 is still `proposed`, and ADR-0002 says work that depends on an unaccepted decision waits. The atomic-write rule comes from it, so implementation should wait until you accept it. The `backup` command name and exit codes also fall under ADR-0002's list of central decisions. Your approved design sets them, but no accepted ADR records them. I did not draft that ADR.

**Assumptions I made in place of questions** (all listed in Further Notes for you to confirm):
- **Output:** stdout is the bare count and a newline, for example `2`, the same style `add` uses for its id.
- **Snapshot:** the backup uses SQLite's online backup facility, not a byte copy, so a concurrent `add` cannot produce a torn file.
- **PATH checks:** PATH's directory must already exist. A PATH that resolves to the live store is refused with exit 1, so the store cannot be overwritten with a copy of itself.
- **Missing store:** the existing open path creates an empty `NOTES_DB` file, so the backup reports 0. You may prefer an error here.
- **File mode:** the backup is written with mode 0600, so other users on the machine cannot read it.
- **Usage errors:** a missing PATH keeps argparse's exit 2, as every other command does.

**Defect in the current code.** `notes/cli.py` only guards the store open. Errors later in the command body produce a traceback rather than the `notes:` message and exit 1 that the spec says every command gives. The spec requires the backup branch to guard its own errors. Fixing the other commands is out of scope.

The spec also lists ten test behaviours, using the existing `main(argv)` seam with `NOTES_DB` set, as `CliTest` already does. It notes that R-2 is the closest requirement but does not cover disk loss, so you may want to add one.

### result (success)
