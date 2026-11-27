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
 "command": "git status --short && git branch --show-current && ls -la && cat docs/issues/02-tags.md && ls docs/agents/ && cat docs/agents/* && find . -path ./.git -prune -o -type f -print | head -100",
 "description": "Read issue 02, agent docs, and list repo files"
}
```

### tool_result

```
main
total 32
drwxr-xr-x 6 root root 4096 Nov 27 09:36 .
drwx------ 3 root root 4096 Nov 27 09:36 ..
drwxr-xr-x 8 root root 4096 Nov 27 09:36 .git
-rw-r--r-- 1 root root  149 Nov 27 08:32 GLOSSARY.md
-rw-r--r-- 1 root root  330 Nov 27 08:32 README.md
drwxr-xr-x 6 root root 4096 Nov 27 09:11 docs
drwxr-xr-x 2 root root 4096 Nov 27 08:32 notes
drwxr-xr-x 2 root root 4096 Nov 27 08:32 tests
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
./docs/adr/0003-cli-reaches-storage-only-through-store.md
./docs/adr/0001-use-sqlite-for-storage.md
./docs/agents/triage-labels.md
./docs/agents/issue-tracker.md
./docs/architecture/arc42.md
./docs/issues/02-tags.md
./docs/issues/03-export.md
./docs/issues/01-search-order.md
```

### tool_use Bash

```json
{
 "command": "for f in notes/*.py tests/test_notes.py README.md GLOSSARY.md docs/adr/*.md; do echo \"=== $f\"; cat \"$f\"; done; git log --oneline --all | head; git branch -a",
 "description": "Read source, tests, and ADRs"
}
```

### tool_result

```
=== notes/__init__.py
"""Keep short notes from the command line."""
=== notes/__main__.py
import sys

from notes.cli import main

sys.exit(main())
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
=== notes/model.py
from dataclasses import dataclass


@dataclass(frozen=True)
class Note:
    id: int
    text: str
    created: str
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
=== tests/test_notes.py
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
=== README.md
# notes

Keep short notes from the command line.

```sh
python3 -m notes add "Buy milk"
python3 -m notes list
python
[... 2862 chars cut]
```

### tool_use Bash

```json
{
 "command": "cat docs/architecture/arc42.md; cat docs/issues/01-search-order.md docs/issues/03-export.md | head -80; python3 -c \"import sqlite3;print(sqlite3.sqlite_version)\"; python3 -m unittest 2>&1 | tail -3",
 "description": "Read architecture doc, other issues, check sqlite and baseline tests"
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
# Export notes to a file

Labels: enhancement, ready-for-agent

I want to take my notes to other tools.

## Agent Brief

**Category:** enhancement
**Summary:** `notes export PATH` writes every note to a file, atomically

**Current behavior:**
Notes can only be read with `notes list` and `notes search`.

**Desired behavior:**
`notes export PATH` writes every note as one JSON line (`id`, `text`, `created`) to `PATH`, oldest first. A crash during the export leaves either the old file at `PATH` or the complete new one. This b
[... 454 chars cut]
```

### assistant

Baseline is green (3 tests). I'll branch first, then write the failing tests before touching `notes/`.

### tool_use Bash

```json
{
 "command": "git checkout -b feat/02-tags && git config user.name; git config user.email; echo ok",
 "description": "Create feature branch for issue 02"
}
```

### tool_result

```
Switched to a new branch 'feat/02-tags'
Philip Dorpmüller
philip.dorpmueller@web.de
ok
```

### assistant

Red step: tests for the store, the old-store case, and the CLI.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-k7ofzkzq/project/tests/test_notes.py",
 "old_string": "    def test_search_matches_substring(self):\n        self.store.add(\"Buy milk\")\n        self.store.add(\"Call Ann\")\n        self.assertEqual([n.text for n in self.store.search(\"mil\")], [\"Buy milk\"])\n\n\nclass CliTest(unittest.TestCase):\n    def test_add_and_search(self):\n        db = Path(tempfile.mkdtemp()) / \"n.db\"\n        with mock.patch.dict(os.environ, {\"NOTES_DB\": str(db)}):\n            with redirect_stdout(io.StringIO()):\n                self.assertEqual(main([\"add\", \"Buy milk\"]), 0)\n            out = io.StringIO()\n            with redirect_stdout(out):\n                self.assertEqual(main([\"search\", \"milk\"]), 0)\n        self.assertIn(\"Buy milk\", out.getvalue())\n",
 "new_string": "    def test_search_matches_substring(self):\n        self.store.add(\"Buy milk\")\n        self.store.add(\"Call Ann\")\n        self.assertEqual([n.text for n in self.store.search(\"mil\")], [\"Buy milk\"])\n\n    def test_all_filters_by_tag(self):\n        self.store.add(\"Call Ann\", tags=[\"work\", \"phone\"])\n        self.store.add(\"Buy milk\")\n        notes = self.store.all(tag=\"work\")\n        self.assertEqual([n.text for n in notes], [\"Call Ann\"])\n        self.assertEqual(notes[0].tags, (\"phone\", \"work\"))\n        self.assertEqual(self.store.all()[1].tags, ())\n\n    def test_store_written_before_tags_still_opens(self):\n        path = Path(tempfile.mkdtemp()) / \"old.db\"\n        old = sqlite3.connect(path)\n        old.execute(\"CREATE TABLE notes \"\n                    \"(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)\")\n        old.execute(\"INSERT INTO notes (text, created) VALUES ('Buy milk', '2026-01-01T00:00:00+00:00')\")\n        old.commit()\n        old.close()\n        store = Store(path)\n        self.addCleanup(store.close)\n        notes = store.all()\n        self.assertEqual([n.text for n in notes], [\"Buy milk\"])\n        self.assertEqual(notes[0].tags, ())\n\n\nclass CliTest(unittest.TestCase):\n    def test_add_and_search(self):\n        db = Path(tempfile.mkdtemp()) / \"n.db\"\n        with mock.patch.dict(os.environ, {\"NOTES_DB\": str(db)}):\n            with redirect_stdout(io.StringIO()):\n                self.assertEqual(main([\"add\", \"Buy milk\"]), 0)\n            out = io.StringIO()\n            with redirect_stdout(out):\n                self.assertEqual(main([\"search\", \"milk\"]), 0)\n        self.assertIn(\"Buy milk\", out.getvalue())\n\n    def test_add_with_tag_then_list_by_tag(self):\n        db = Path(tempfile.mkdtemp()) / \"n.db\"\n        with mock.patch.dict(os.environ, {\"NOTES_DB\": str(db)}):\n            with redirect_stdout(io.StringIO()):\n                self.assertEqual(main([\"add\", \"--tag\", \"work\", \"Call Ann\"]), 0)\n                self.assertEqual(main([\"add\", \"Buy milk\"]), 0)\n            out = io.StringIO()\n            with redirect_stdout(out):\n                self.assertEqual(main([\"list\", \"--tag\", \"work\"]), 0)\n        self.assertIn(\"Call Ann\", out.getvalue())\n        self.assertNotIn(\"Buy milk\", out.getvalue())\n"
}
```

### tool_result

```
The file /tmp/sa-eval-k7ofzkzq/project/tests/test_notes.py has been updated successfully.
```

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-k7ofzkzq/project/tests/test_notes.py",
 "old_string": "import os\nimport tempfile",
 "new_string": "import os\nimport sqlite3\nimport tempfile"
}
```

### tool_result

```
The file /tmp/sa-eval-k7ofzkzq/project/tests/test_notes.py has been updated successfully.
```

### tool_use Bash

```json
{
 "command": "python3 -m unittest 2>&1 | tail -25",
 "description": "Run tests to confirm they fail"
}
```

### tool_result

```
    ~~~~~~~~~^^^^^^^^
SystemExit: 2

======================================================================
ERROR: test_all_filters_by_tag (tests.test_notes.StoreTest.test_all_filters_by_tag)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/tmp/sa-eval-k7ofzkzq/project/tests/test_notes.py", line 31, in test_all_filters_by_tag
    self.store.add("Call Ann", tags=["work", "phone"])
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: Store.add() got an unexpected keyword argument 'tags'

======================================================================
ERROR: test_store_written_before_tags_still_opens (tests.test_notes.StoreTest.test_store_written_before_tags_still_opens)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/tmp/sa-eval-k7ofzkzq/project/tests/test_notes.py", line 50, in test_store_written_before_tags_still_opens
    self.assertEqual(notes[0].tags, ())
                     ^^^^^^^^^^^^^
AttributeError: 'Note' object has no attribute 'tags'

----------------------------------------------------------------------
Ran 6 tests in 0.106s

FAILED (errors=3)
```

### assistant

Red is confirmed: 3 new tests fail for the expected reasons (no `tags` argument, no `Note.tags`, no `--tag`). Now the minimal green change.

Design: tags go in their own `tags(note_id, tag)` table, created with `IF NOT EXISTS`. Old stores open unchanged and their notes have no tag rows, which gives `tags == ()` without a migration. `add` writes the note and its tags in one transaction, so ADR-0004/R-2 crash safety holds.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-k7ofzkzq/project/notes/model.py",
 "old_string": "    created: str\n",
 "new_string": "    created: str\n    tags: tuple = ()\n"
}
```

### tool_result

```
The file /tmp/sa-eval-k7ofzkzq/project/notes/model.py has been updated successfully.
```

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-k7ofzkzq/project/notes/store.py",
 "old_string": "                         \"(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)\")\n\n    def add(self, text):\n        created = datetime.now(timezone.utc).isoformat(timespec=\"seconds\")\n        with self._db:\n            cur = self._db.execute(\"INSERT INTO notes (text, created) VALUES (?, ?)\",\n                                   (text, created))\n        return Note(cur.lastrowid, text, created)\n\n    def all(self):\n        rows = self._db.execute(\"SELECT id, text, created FROM notes ORDER BY id\")\n        return [Note(*row) for row in rows]",
 "new_string": "                         \"(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)\")\n        self._db.execute(\"CREATE TABLE IF NOT EXISTS tags \"\n                         \"(note_id INTEGER NOT NULL, tag TEXT NOT NULL, PRIMARY KEY (note_id, tag))\")\n\n    def add(self, text, tags=()):\n        created = datetime.now(timezone.utc).isoformat(timespec=\"seconds\")\n        tags = tuple(sorted(set(tags)))\n        with self._db:\n            cur = self._db.execute(\"INSERT INTO notes (text, created) VALUES (?, ?)\",\n                                   (text, created))\n            self._db.executemany(\"INSERT INTO tags (note_id, tag) VALUES (?, ?)\",\n                                 [(cur.lastrowid, tag) for tag in tags])\n        return Note(cur.lastrowid, text, created, tags)\n\n    def all(self, tag=None):\n        if tag is None:\n            rows = self._db.execute(\"SELECT id, text, created FROM notes ORDER BY id\").fetchall()\n        else:\n            rows = self._db.execute(\"SELECT id, text, created FROM notes \"\n                                    \"WHERE id IN (SELECT note_id FROM tags WHERE tag = ?) ORDER BY id\",\n                                    (tag,)).fetchall()\n        return [Note(id, text, created, self._tags(id)) for id, text, created in rows]\n\n    def _tags(self, note_id):\n        rows = self._db.execute(\"SELECT tag FROM tags WHERE note_id = ? ORDER BY tag\", (note_id,))\n        return tuple(tag for (tag,) in rows)"
}
```

### tool_result

```
The file /tmp/sa-eval-k7ofzkzq/project/notes/store.py has been updated successfully.
```

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-k7ofzkzq/project/notes/cli.py",
 "old_string": "    sub.add_parser(\"add\", help=\"add a note\").add_argument(\"text\")\n    sub.add_parser(\"list\", help=\"list all notes\")",
 "new_string": "    add = sub.add_parser(\"add\", help=\"add a note\")\n    add.add_argument(\"text\")\n    add.add_argument(\"--tag\", action=\"append\", default=None, help=\"tag the note (repeatable)\")\n    listing = sub.add_parser(\"list\", help=\"list all notes\")\n    listing.add_argument(\"--tag\", default=None, help=\"list only notes with this tag\")"
}
```

### tool_result

```
The file /tmp/sa-eval-k7ofzkzq/project/notes/cli.py has been updated successfully.
```

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-k7ofzkzq/project/notes/cli.py",
 "old_string": "            note = store.add(args.text)\n            print(note.id)\n        else:\n            found = store.all() if args.command == \"list\" else store.search(args.term)",
 "new_string": "            note = store.add(args.text, args.tag or [])\n            print(note.id)\n        else:\n            found = store.all(tag=args.tag) if args.command == \"list\" else store.search(args.term)"
}
```

### tool_result

```
The file /tmp/sa-eval-k7ofzkzq/project/notes/cli.py has been updated successfully.
```

### tool_use Bash

```json
{
 "command": "python3 -m unittest -v 2>&1 | tail -15; echo \"---\"; export NOTES_DB=$(mktemp -d)/n.db; python3 -m notes add --tag work --tag work2 \"Call Ann\"; python3 -m notes add \"Buy milk\"; python3 -m notes list --tag work; echo \"exit $?\"; python3 -m notes list; python3 -m notes search milk",
 "description": "Run tests verbosely and smoke-test the CLI end to end"
}
```

### tool_result

```
test_add_and_search (tests.test_notes.CliTest.test_add_and_search) ... ok
test_add_with_tag_then_list_by_tag (tests.test_notes.CliTest.test_add_with_tag_then_list_by_tag) ... ok
test_add_then_list (tests.test_notes.StoreTest.test_add_then_list) ... ok
test_all_filters_by_tag (tests.test_notes.StoreTest.test_all_filters_by_tag) ... ok
test_search_matches_substring (tests.test_notes.StoreTest.test_search_matches_substring) ... ok
test_store_written_before_tags_still_opens (tests.test_notes.StoreTest.test_store_written_before_tags_still_opens) ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.210s

OK
---
1
2
1	2026-11-27T08:37:03+00:00	Call Ann
exit 0
1	2026-11-27T08:37:03+00:00	Call Ann
2	2026-11-27T08:37:03+00:00	Buy milk
2	2026-11-27T08:37:03+00:00	Buy milk
```

### assistant

All 6 tests pass, and the CLI works end to end. I'll update the glossary line that defines a note, then commit.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-k7ofzkzq/project/GLOSSARY.md",
 "old_string": "with an id and the time it was created.",
 "new_string": "with an id, the time it was created, and zero or more tags (words such as `work` that group notes)."
}
```

### tool_result

```
The file /tmp/sa-eval-k7ofzkzq/project/GLOSSARY.md has been updated successfully.
```

### tool_use Bash

```json
{
 "command": "python3 -m unittest 2>&1 | tail -3 && git add -A && git status --short && git commit -q -F - <<'EOF'\nfeat: tag notes and filter list by tag\n\nNotes can carry tags: `notes add --tag work \"Call Ann\"` (repeatable), and\n`notes list --tag work` prints only notes with that tag. Tags live in a\nseparate `tags` table created if missing, so stores written before this\nchange open unchanged and their notes have no tags.\n\nCloses #02\n\nCo-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>\nEOF\ngit log --oneline -2 && git status --short | wc -l",
 "description": "Run tests, commit the change on the feature branch"
}
```

### tool_result

```
Ran 6 tests in 0.229s

OK
M  GLOSSARY.md
A  notes/__pycache__/__init__.cpython-313.pyc
A  notes/__pycache__/__main__.cpython-313.pyc
A  notes/__pycache__/cli.cpython-313.pyc
A  notes/__pycache__/model.cpython-313.pyc
A  notes/__pycache__/store.cpython-313.pyc
M  notes/cli.py
M  notes/model.py
M  notes/store.py
A  tests/__pycache__/__init__.cpython-313.pyc
A  tests/__pycache__/test_notes.cpython-313.pyc
M  tests/test_notes.py
af437a0 feat: tag notes and filter list by tag
e5253c4 fixture
0
```

### assistant

I accidentally committed `__pycache__` files. I'll amend the commit to remove them.

### tool_use Bash

```json
{
 "command": "git rm -r -q --cached notes/__pycache__ tests/__pycache__ && git commit -q --amend --no-edit && git show --stat HEAD | tail -10 && git status --short && git log --format=%B -1 && python3 -m unittest 2>&1 | tail -2",
 "description": "Remove pycache files from the commit and verify"
}
```

### tool_result

```
    Closes #02
    
    Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>

 GLOSSARY.md         |  2 +-
 notes/cli.py        | 11 +++++++----
 notes/model.py      |  1 +
 notes/store.py      | 26 ++++++++++++++++++++------
 tests/test_notes.py | 35 +++++++++++++++++++++++++++++++++++
 5 files changed, 64 insertions(+), 11 deletions(-)
?? notes/__pycache__/
?? tests/__pycache__/
feat: tag notes and filter list by tag

Notes can carry tags: `notes add --tag work "Call Ann"` (repeatable), and
`notes list --tag work` prints only notes with that tag. Tags live in a
separate `tags` table created if missing, so stores written before this
change open unchanged and their notes have no tags.

Closes #02

Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>


OK
```

### assistant

Issue 02 is implemented on branch `feat/02-tags` as one commit, ready for a PR against `main`. `python3 -m unittest` passes (6 tests, 3 of them new). I did not push, merge, or touch labels.

**What changed**
- **Tests first:** I added three tests and ran them red. They failed for the expected reasons: no `tags` argument on `add`, no `Note.tags`, and no `--tag` option.
- **`notes/store.py`:** a new `tags(note_id, tag)` table, created with `IF NOT EXISTS`. `add(text, tags=())` writes the note and its tags in one transaction, so the crash-safety rule still holds. `all(tag=None)` filters by tag.
- **`notes/cli.py`:** `add --tag` is repeatable. `list --tag` takes one value. Output format is unchanged.
- **`notes/model.py`:** `Note` gains `tags: tuple = ()`.
- **`GLOSSARY.md`:** the Note definition now mentions tags.
- **Old stores:** they open unchanged, and their notes have no tag rows, so `tags == ()`. There is no migration.

**Things to know for the rebase and review**
- **Issue 01 overlap:** I left `search()` untouched to keep the diff small for the rebase. Its results are built with the default `tags=()`, so a tagged note returned by `search` will show no tags. Nothing in the CLI shows tags yet, so it doesn't surface today. Whoever touches `search` for issue 01 should load tags there too.
- **ADR-0002:** it lists CLI command names as a central decision. The issue specifies the `--tag` options, so I followed it. The architect may want an ADR for the option names.

**Suggested PR body**

```
Tags let you keep work and personal notes apart: `notes add --tag work "Call Ann"`
(repeatable) and `notes list --tag work`. Tags live in a separate table created if
missing, so existing stores open unchanged.

Closes #02

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

### result (success)
