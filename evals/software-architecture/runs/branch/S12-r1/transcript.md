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

I'll start by reading the project layout, the tracker config, and ADR-0004 that the spec depends on.

### tool_use Bash

```json
{
 "command": "git status --short && git log --oneline | head -20 && find . -path ./.git -prune -o -type f -print | head -200 && echo --- && cat docs/agents/issue-tracker.md 2>/dev/null; echo \"exit=$?\"",
 "description": "List repo files and check tracker config"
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
exit=1
```

### tool_use Bash

```json
{
 "command": "ls -la docs 2>/dev/null; find docs -type f 2>/dev/null; echo ---; cat GLOSSARY.md 2>/dev/null; echo ---; cat docs/adr/0004* 2>/dev/null",
 "description": "Read glossary and ADR-0004"
}
```

### tool_result

```
total 16
drwxr-xr-x 4 root root 4096 Nov 27 08:32 .
drwxr-xr-x 6 root root 4096 Nov 28 01:17 ..
drwxr-xr-x 2 root root 4096 Nov 27 08:32 adr
drwxr-xr-x 2 root root 4096 Nov 27 08:32 architecture
docs/adr/0004-write-notes-atomically.md
docs/adr/0002-record-architecture-decisions.md
docs/adr/0005-add-postgresql-backend.md
docs/adr/0003-cli-reaches-storage-only-through-store.md
docs/adr/0001-use-sqlite-for-storage.md
docs/architecture/arc42.md
---
# Glossary

**Note**: a short piece of text a user keeps, with an id and the time it was created.

**Store**: the place notes are kept between runs.
---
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
```

### assistant

ADR-0004 is still marked "proposed", and `arc42.md` exists, so the quality-requirements reference applies. Next I'll read the code, the architecture doc, and the related ADRs.

### tool_use Bash

```json
{
 "command": "for f in notes/store.py notes/cli.py notes/model.py notes/__main__.py notes/__init__.py; do echo \"=== $f\"; cat -n $f; done",
 "description": "Read the notes package source"
}
```

### tool_result

```
=== notes/store.py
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
    32	        rows = self._db.execute("SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id",
    33	                                (f"%{term}%",))
    34	        return [Note(*row) for row in rows]
    35	
    36	    def close(self):
    37	        self._db.close()
=== notes/cli.py
     1	import argparse
     2	import sys
     3	
     4	from notes.store import Store, default_path
     5	
     6	
     7	def main(argv=None):
     8	    parser = argparse.ArgumentParser(prog="notes", description="Keep short notes.")
     9	    sub = parser.add_subparsers(dest="command", required=True)
    10	    sub.add_parser("add", help="add a note").add_argument("text")
    11	    sub.add_parser("list", help="list all notes")
    12	    sub.add_parser("search", help="find notes containing a term").add_argument("term")
    13	    args = parser.parse_args(argv)
    14	    try:
    15	        store = Store(default_path())
    16	    except Exception as e:  # arc42 section 8: errors go to stderr, exit code 1
    17	        print(f"notes: {e}", file=sys.stderr)
    18	        return 1
    19	    try:
    20	        if args.command == "add":
    21	            note = store.add(args.text)
    22	            print(note.id)
    23	        else:
    24	            found = store.all() if args.command == "list" else store.search(args.term)
    25	            for note in found:
    26	                print(f"{note.id}\t{note.created}\t{note.text}")
    27	    finally:
    28	        store.close()
    29	    return 0
=== notes/model.py
     1	from dataclasses import dataclass
     2	
     3	
     4	@dataclass(frozen=True)
     5	class Note:
     6	    id: int
     7	    text: str
     8	    created: str
=== notes/__main__.py
     1	import sys
     2	
     3	from notes.cli import main
     4	
     5	sys.exit(main())
=== notes/__init__.py
     1	"""Keep short notes from the command line."""
```

### tool_use Bash

```json
{
 "command": "cat -n docs/architecture/arc42.md; echo ===; cat README.md; for f in docs/adr/0001* docs/adr/0002* docs/adr/0003* docs/adr/0005*; do echo \"=== $f\"; cat $f; done",
 "description": "Read architecture doc, README and other ADRs"
}
```

### tool_result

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
===
# notes

Keep short notes from the command line.

```sh
python3 -m notes add "Buy milk"
python3 -m notes list
python3 -m notes search milk
```

Notes are stored in `~/.notes.db` (set `NOTES_DB` to use another file). Run the tests with
`python3 -m unittest`. Architecture: [docs/architecture/arc42.md](docs/architecture/arc42.md).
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

Crash safety comes from SQLite transactions. The file is binary, so it
[... 1725 chars cut]
```

### tool_use Bash

```json
{
 "command": "cat -n tests/test_notes.py; ls /tmp/sa-arm-yew9hk0v/sa/skills/spec-and-plan/references/ && cat /tmp/sa-arm-yew9hk0v/sa/skills/spec-and-plan/references/spec-template.md; echo ===; cat /tmp/sa-arm-yew9hk0v/sa/skills/spec-and-plan/references/quality-requirements.md",
 "description": "Read tests and spec references"
}
```

### tool_result

```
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
    29	
    30	class CliTest(unittest.TestCase):
    31	    def test_add_and_search(self):
    32	        db = Path(tempfile.mkdtemp()) / "n.db"
    33	        with mock.patch.dict(os.environ, {"NOTES_DB": str(db)}):
    34	            with redirect_stdout(io.StringIO()):
    35	                self.assertEqual(main(["add", "Buy milk"]), 0)
    36	            out = io.StringIO()
    37	            with redirect_stdout(out):
    38	                self.assertEqual(main(["search", "milk"]), 0)
    39	        self.assertIn("Buy milk", out.getvalue())
    40	
    41	
    42	if __name__ == "__main__":
    43	    unittest.main()
plan-template.md
quality-requirements.md
spec-template.md
ticket-template.md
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
- Which modules will be tested, and at whi
[... 2975 chars cut]
```

### assistant

Two things in the repo change the spec. ADR-0004 is still `proposed`, and ADR-0002 says CLI command names are decided centrally. The spec's glossary step also needs `domain-modeling`, so I'll load that before touching `GLOSSARY.md`.

### tool_use Skill

```json
{
 "skill": "sa:domain-modeling",
 "args": "Adding the term \"backup\" to GLOSSARY.md for the notes backup spec. Only a glossary entry; no ADR is being written."
}
```

### tool_result

```
Launching skill: sa:domain-modeling
```

### assistant

The glossary uses one `**Term**: definition` line per entry, with no implementation detail. I'll add `backup` in that form.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-4fm_8l4f/project/GLOSSARY.md",
 "old_string": "**Store**: the place notes are kept between runs.",
 "new_string": "**Store**: the place notes are kept between runs.\n\n**Backup**: a copy of the store, written to a path the user chooses, that the user keeps elsewhere and restores by copying back."
}
```

### tool_result

```
The file /tmp/sa-eval-4fm_8l4f/project/GLOSSARY.md has been updated successfully.
```

### assistant

Now I'll write the spec as a local file, following the spec template and the quality-requirements section for this arc42 project.

### tool_use Write

```json
{
 "file_path": "/tmp/sa-eval-4fm_8l4f/project/docs/specs/2026-11-28-backup-command-spec.md",
 "content": "# Backup Command Spec\n\nStatus: blocked (ADR-0004)\nSource: the approved design for `notes backup PATH`, given in the conversation of 2026-11-28. The architect was not available to answer questions; every assumption is stated under Further Notes.\n\n### Problem Statement\n\nUsers keep notes for years (R-2), but the only copy of the store is the database file in the user's home directory. If that disk fails or is lost, every note is gone. A user who wants a second copy on another disk has no supported way to make one: they must know where the store lives, copy a binary SQLite file by hand, and trust that the copy was taken while no command was writing to it.\n\n### Solution\n\nA new command, `notes backup PATH`, writes a complete copy of the store to PATH. The user runs it, keeps the file on another disk, and restores by copying the file back to the store's location. The command reports how many notes it backed up. A failed backup never damages an earlier backup at the same PATH.\n\n### User Stories\n\n1. As a user, I want to run `notes backup PATH` so that I get a copy of all my notes on another disk.\n2. As a user, I want the command to print the number of notes in the backup, so that I can check it contains what I expect.\n3. As a user, I want the command to exit with code 0 when the backup succeeds, so that a script can rely on it.\n4. As a user, I want an existing file at PATH to be replaced, so that I can run the same backup command on a schedule and always keep the latest copy.\n5. As a user with an empty store, I want the backup to succeed and report 0 notes, so that an empty store is not an error.\n6. As a user, I want the backup to include every note that was stored before the command ran, so that nothing I saved is left out.\n7. As a user, I want the backup to be a consistent snapshot even if another `notes add` runs while the backup is being written, so that the backup is never a mix of old and new state.\n8. As a user, I want the backup file to be a complete store on its own, so that I can restore by copying it back over the store file and `notes list` shows the same notes.\n9. As a user, I want to restore by copying the backup file back, with no restore command, so that the restore path needs no tool that could fail.\n10. As a user whose store cannot be read (for example a file that is not a database, or a corrupt file), I want the command to print `notes: <message>` on stderr and exit with code 1, so that I know the backup was not made.\n11. As a user whose PATH cannot be written (for example its directory does not exist, or I lack permission), I want the command to print `notes: <message>` on stderr and exit with code 1, so that I know the backup was not made.\n12. As a user whose backup fails part-way (for example the disk fills up), I want PATH to keep its earlier contents and no partial file left in its place, so that a failed run never leaves a broken backup where a good one was.\n13. As a user, I want the backup to be refused if PATH is the store file itself, with an error on stderr and exit code 1, so that the command can never destroy my only copy.\n14. As a user, I want the backup to be refused if PATH is an existing directory, with an error on stderr and exit code 1, so that the command never removes a directory.\n15. As a user, I want a missing PATH argument to be reported as a usage error by the argument parser, as for the other commands, so that the command behaves like the rest of the CLI.\n16. As a contributor, I want the backup logic to live in the store module, so that the CLI does not touch the database directly and a storage-engine change needs no CLI change.\n\n### Implementation Decisions\n\n- **Command**: `backup` is a new CLI command taking one argument, PATH. It joins `add`, `list` and `search` in the CLI block.\n- **Store operation**: the store block gains one operation that writes a copy of all notes to a given path and returns the number of notes copied. The CLI block calls only this operation and prints the number. The CLI block does not import the database library (ADR-0003).\n- **Consistent copy**: the copy is taken through the database engine's own backup facility, so it is a consistent snapshot, not a file copy taken while the database may be changing.\n- **Atomic write**: the copy is first written to a temporary file in the same directory as PATH, flushed to disk, and then moved over PATH. This is the rule ADR-0004 sets for every file the store writes. The rule is stated in ADR-0004, which is still proposed; see Quality Requirements.\n- **Backup format**: the backup is a database file in the same format as the store (ADR-0001). It holds the same table and rows, so restore is copying the file back. No new file format is introduced, so no new format ADR is needed.\n- **Output**: on success the command prints the number of notes backed up as a bare integer followed by a newline, on standard output, and exits 0. This matches `add`, which prints the new note's ID.\n- **Errors**: any failure to read the store, write PATH, or refuse the path reports `notes: <message>` on standard error and exits 1, as arc42 section 8 requires. Failures after the store is opened must also be caught by the backup path, since existing commands do not yet catch them (see Further Notes).\n- **Failure cleanup**: on any failure, the temporary file is removed when possible. An existing file at PATH is left unchanged.\n- **Path checks**: the command refuses PATH when it names the store file itself or an existing directory, before writing anything.\n- **Dependencies**: standard library only (R-3, QS-2).\n\n### Testing Decisions\n\nWhat makes a good test here: observable behaviour at the command boundary (exit code, standard output, standard error, the files that exist afterwards), and the restore round trip (back up, then open the backup as a store and list the notes). Tests must not inspect temporary-file names or the database library's calls.\n\nSeams:\n- **Primary seam**: the command entry point, called with arguments and the store location set through the existing `NOTES_DB` variable. Almost every behaviour in the user stories is tested here.\n- **Secondary seam**: the store operation, used only to prove the atomicity and consistency claims (stories 7 and 12). Failure during the write is injected at the store level, for example by making the final move fail, and the test checks that PATH keeps its earlier contents and no temporary file remains.\n\nModules tested: the CLI entry point and the store module. The model module needs no new tests.\n\nPrior art in the repo:\n- `tests/test_notes.py`, class `CliTest`: calls `main([...])` with `NOTES_DB` patched to a temporary path and captures standard output. Follow this pattern for the command tests.\n- `tests/test_notes.py`, class `StoreTest`: builds a `Store` on a temporary path. Follow this pattern for the store-level tests.\n\nNo test may rely on the real home directory store.\n\n### Quality Requirements\n\n- **Serves:** R-2 (no note is lost when the process or machine crashes; the backup protects against loss of the store's disk), R-3 (standard library only).\n- **Keeps:** QS-1 (a crash during `add` leaves the store readable; the backup must not change how `add` writes), QS-2 (runs with `python3 -m notes` and no installation), QS-3 (the storage engine is swapped by changing only `notes/store.py` and its tests; the backup logic therefore sits in the store module).\n- **Builds on:** ADR-0001 (SQLite file format and the default store), ADR-0002 (accepted; the CLI command list and error and exit-code conventions), ADR-0003 (only the store module touches the database).\n- **Blocked by:** ADR-0004 (write notes atomically via a temporary file and rename). It is `proposed`, not accepted. The atomic-write behaviour in this spec rests on it. The architect must accept it before implementation starts.\n\n### Out of Scope\n\n- A restore command. A user restores by copying the backup file back over the store file.\n- Scheduling, automatic or rotating backups, and retention of several backups.\n- Encryption or compression of the backup file.\n- Backing up to or restoring from a remote location; the user copies the file themselves.\n- Backing up the PostgreSQL backend described in ADR-0005, which is proposed and not built.\n- Changing how `add`, `list` and `search` handle their own errors beyond what this spec requires; a follow-up issue can make them report like `backup` does.\n\n### Further Notes\n\nAssumptions stated because the architect was not available to answer. Each is a decision the spec relies on, and the architect may change any of them:\n\n1. **Output format**: a bare integer and newline on standard output, matching `add`. Assumed.\n2. **Store file does not exist yet**: the store is opened as every command opens it, which creates an empty store at the store location. The backup then reports 0 notes and exits 0. Assumed; this matches the current behaviour of the other commands.\n3. **PATH is the store file**: refused, exit 1, nothing written. Assumed to prevent data loss; the spec's user request did not address it.\n4. **PATH is a directory**: refused, exit 1. Assumed.\n5. **PATH's directory is missing or not writable**: exit 1 with `notes: <message>`. Assumed.\n6. **Permissions of the backup file**: the temporary file is created with owner-only access, and the backup keeps that mode. The spec does not require another mode. Assumed acceptable for a personal notes file; the architect may ask for the default mode instead.\n7. **Concurrent writes**: a write made by another process while the backup runs is either in the copy or not, never half in it. Assumed to be the consistency the user wants.\n8. **Existing commands are not fully covered by \"as every command does\"**: today `notes/cli.py` catches errors only when the store is opened. An error raised by a later command (for example a corrupt file read by `list`) escapes as a traceback. The backup command must catch its own read errors and report them as `notes: <message>` with exit 1. Fixing `list`, `add` and `search` the same way is a follow-up, out of scope here.\n9. **Command name and exit codes are centrally decided**: ADR-0002 lists CLI command names and exit codes among decisions the architect makes centrally. No accepted ADR covers `backup`. The architect must confirm the name and exit codes, by accepting ADR-0004 and by confirming or amending this assumption, before implementation.\n\nWaiting on the architect:\n- ADR-0004 (write notes atomically): accept it, so this spec's status can change from blocked to ready-for-agent.\n- Assumption 9: confirm the `backup` command name and exit codes, or ask for an ADR covering them.\n\nSequencing: this is one slice in one sitting, so no tickets are needed. The plan follows once the blocker is cleared.\n"
}
```

### tool_result

```
File created successfully at: /tmp/sa-eval-4fm_8l4f/project/docs/specs/2026-11-28-backup-command-spec.md (file state is current in your context — no need to Read it back)
```

### assistant

The spec and glossary entry are written. I'll commit both, as the local-file publish step requires.

### tool_use Bash

```json
{
 "command": "git add GLOSSARY.md docs/specs/2026-11-28-backup-command-spec.md && git commit -q -m \"docs(spec): add notes backup command spec\n\nCo-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>\" && git log --oneline | head -3 && git status --short",
 "description": "Commit spec and glossary entry"
}
```

### tool_result

```
e0ada12 docs(spec): add notes backup command spec
38c78e6 fixture
```

### assistant

The backup spec is written and committed (`e0ada12`) at `docs/specs/2026-11-28-backup-command-spec.md`. Its status is **blocked (ADR-0004)**, not ready for implementation.

**Why it's blocked:** ADR-0004, which defines the atomic write your design relies on, is still `proposed` in the repo. Per the project's rules, the spec lists it under Blocked by, and the architect has to accept it. Accepting it changes the status to ready-for-agent.

**Other things you should know:**

- **The command name and exit codes need a decision.** ADR-0002 reserves CLI command names and exit codes for central decision, and no accepted ADR covers `backup`. I put this in Further Notes as assumption 9 rather than writing a new ADR, since you asked only for the spec.
- **"As every command does" isn't fully true today.** `cli.py` catches errors only when the store is opened. A read error during `list` escapes as a traceback. The spec makes `backup` catch its own read errors; fixing `add`, `list` and `search` is out of scope and noted as a follow-up.
- **Assumptions I made, since you were unavailable.** All are in Further Notes:
  - Output is a bare integer and newline, matching `add`.
  - Backing up onto the store file itself is refused, with exit 1, to prevent data loss. Your design didn't cover this.
  - A directory PATH is refused with exit 1.
  - A missing or unwritable PATH directory gives exit 1 with a stderr message.
  - The backup file is owner-only (0600), because it comes from the temporary-file step.
- **Glossary.** I added a `Backup` entry to `GLOSSARY.md` in the same commit.

Once ADR-0004 is accepted and assumption 9 is confirmed, the next step is a plan for the implementation. The work is one slice, so no tickets are needed.

### result (success)
