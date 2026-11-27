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
 "command": "git status && git branch -a && ls -la && cat docs/issues/02-tags.md && ls docs/agents && cat docs/agents/* && find . -path ./.git -prune -o -type f -print | head -100",
 "description": "Read issue, agent docs, and list repo files"
}
```

### tool_result

```
On branch master
nothing to commit, working tree clean
* master
total 32
drwxr-xr-x 6 root root 4096 Nov 27 09:20 .
drwx------ 3 root root 4096 Nov 27 09:20 ..
drwxr-xr-x 8 root root 4096 Nov 27 09:20 .git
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
 "command": "for f in README.md GLOSSARY.md notes/*.py tests/test_notes.py docs/adr/*.md; do echo \"=== $f\"; cat \"$f\"; done; git log --oneline | head; cat docs/issues/01-search-order.md | head -5",
 "description": "Read source, tests, and ADRs"
}
```

### tool_result

```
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
=== GLOSSARY.md
# Glossary

**Note**: a short piece of text a user keeps, with an id and the time it was created.

**Store**: the place notes are kept between runs.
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
        with mock.patch.dict(o
[... 3007 chars cut]
```

### tool_use Bash

```json
{
 "command": "grep -n -i -E \"schema|migrat|tag|R-[0-9]|QS-\" docs/architecture/arc42.md | head -40; python3 -m unittest 2>&1 | tail -3",
 "description": "Check architecture doc for schema rules and baseline tests"
}
```

### tool_result

```
11:| R-1 | Users add, list and search notes from the command line. | 1 | active | core use |
12:| R-2 | No note is lost when the process or machine crashes. | 2 | active | users keep notes for years |
13:| R-3 | Runs on Linux and macOS with only the Python standard library. | 3 | active | installed on locked-down machines |
14:| R-4 | Notes sync between a user's devices. | - | deferred | needs a server; revisit next year |
15:| R-5 | A graphical user interface. | - | rejected | the CLI audience does not want one |
21:| QG-1 | Reliability: fault tolerance | R-2 | QS-1 |
22:| QG-2 | Portability: installability | R-3 | QS-2 |
23:| QG-3 | Maintainability: modifiability | R-1 | QS-3 |
35:- Python 3.11 or later, standard library only (R-3).
60:[ADR-0002 Record architecture decisions](../adr/0002-record-architecture-decisions.md).
66:| QS-1 | QG-1 | the process is killed with SIGKILL during `add` | normal operation | the note is either fully stored or absent; the store still opens | 0 unreadable stores in 100 trials |
67:| QS-2 | QG-2 | a user runs `python3 -m notes list` | fresh Linux or macOS with Python 3.11+ | it works without installing anything | 0 install steps |
68:| QS-3 | QG-3 | a contributor swaps the storage engine | development | only `notes/store.py` and its tests change | 0 other files changed |
Ran 3 tests in 0.092s

OK
```

### assistant

Baseline is green (3 tests). I'll create the branch and write the failing tests first.

### tool_use Bash

```json
{
 "command": "git checkout -b feat/02-tags && python3 - <<'EOF'\nimport re\np='tests/test_notes.py'\ns=open(p).read()\ns=s.replace('''class CliTest(unittest.TestCase):\n''','''    def test_add_with_tags_and_filter_list_by_tag(self):\n        self.store.add(\"Call Ann\", tags=[\"work\"])\n        self.store.add(\"Buy milk\")\n        found = self.store.all(tag=\"work\")\n        self.assertEqual([n.text for n in found], [\"Call Ann\"])\n        self.assertEqual(found[0].tags, (\"work\",))\n        self.assertEqual(self.store.all()[1].tags, ())\n\n    def test_store_written_before_tags_still_opens(self):\n        db = Path(tempfile.mkdtemp()) / \"old.db\"\n        old = sqlite3.connect(db)\n        old.execute(\"CREATE TABLE notes \"\n                    \"(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)\")\n        old.execute(\"INSERT INTO notes (text, created) VALUES ('Buy milk', '2026-10-01T00:00:00+00:00')\")\n        old.commit()\n        old.close()\n        store = Store(db)\n        try:\n            self.assertEqual([n.text for n in store.all()], [\"Buy milk\"])\n            self.assertEqual(store.all()[0].tags, ())\n        finally:\n            store.close()\n\n\nclass CliTest(unittest.TestCase):\n    def test_add_with_tag_then_list_by_tag(self):\n        db = Path(tempfile.mkdtemp()) / \"n.db\"\n        with mock.patch.dict(os.environ, {\"NOTES_DB\": str(db)}):\n            with redirect_stdout(io.StringIO()):\n                self.assertEqual(main([\"add\", \"--tag\", \"work\", \"Call Ann\"]), 0)\n                self.assertEqual(main([\"add\", \"Buy milk\"]), 0)\n            out = io.StringIO()\n            with redirect_stdout(out):\n                self.assertEqual(main([\"list\", \"--tag\", \"work\"]), 0)\n        self.assertIn(\"Call Ann\", out.getvalue())\n        self.assertNotIn(\"Buy milk\", out.getvalue())\n\n''')\ns=s.replace(\"import os\\nimport tempfile\",\"import os\\nimport sqlite3\\nimport tempfile\")\nopen(p,'w').write(s)\nEOF\npython3 -m unittest 2>&1 | tail -15",
 "description": "Create branch and add failing tag tests"
}
```

### tool_result

```
Switched to a new branch 'feat/02-tags'
TypeError: Store.add() got an unexpected keyword argument 'tags'

======================================================================
ERROR: test_store_written_before_tags_still_opens (tests.test_notes.StoreTest.test_store_written_before_tags_still_opens)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/tmp/sa-eval-nhik7gwf/project/tests/test_notes.py", line 50, in test_store_written_before_tags_still_opens
    self.assertEqual(store.all()[0].tags, ())
                     ^^^^^^^^^^^^^^^^^^^
AttributeError: 'Note' object has no attribute 'tags'

----------------------------------------------------------------------
Ran 6 tests in 0.109s

FAILED (errors=3)
```

### assistant

Tests fail for the expected reasons. Now the minimal implementation: `Note` gains tags, the store gets a separate `note_tags` table (so old stores need no migration), and the CLI gets the flags.

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\ndef rep(p, old, new):\n    s=open(p).read()\n    assert s.count(old)==1, (p, old[:40])\n    open(p,'w').write(s.replace(old,new))\n\nrep('notes/model.py', '''    created: str\n''', '''    created: str\n    tags: tuple = ()\n''')\n\nrep('notes/store.py', '''                         \"(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)\")\n''', '''                         \"(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)\")\n        self._db.execute(\"CREATE TABLE IF NOT EXISTS note_tags \"\n                         \"(note_id INTEGER NOT NULL, tag TEXT NOT NULL, PRIMARY KEY (note_id, tag))\")\n''')\n\nrep('notes/store.py', '''    def add(self, text):\n        created = datetime.now(timezone.utc).isoformat(timespec=\"seconds\")\n        with self._db:\n            cur = self._db.execute(\"INSERT INTO notes (text, created) VALUES (?, ?)\",\n                                   (text, created))\n        return Note(cur.lastrowid, text, created)\n\n    def all(self):\n        rows = self._db.execute(\"SELECT id, text, created FROM notes ORDER BY id\")\n        return [Note(*row) for row in rows]\n''', '''    def add(self, text, tags=()):\n        created = datetime.now(timezone.utc).isoformat(timespec=\"seconds\")\n        with self._db:\n            cur = self._db.execute(\"INSERT INTO notes (text, created) VALUES (?, ?)\",\n                                   (text, created))\n            self._db.executemany(\"INSERT OR IGNORE INTO note_tags (note_id, tag) VALUES (?, ?)\",\n                                 [(cur.lastrowid, tag) for tag in tags])\n        return Note(cur.lastrowid, text, created, tuple(tags))\n\n    def all(self, tag=None):\n        if tag is None:\n            rows = self._db.execute(\"SELECT id, text, created FROM notes ORDER BY id\").fetchall()\n        else:\n            rows = self._db.execute(\"SELECT id, text, created FROM notes WHERE id IN \"\n                                    \"(SELECT note_id FROM note_tags WHERE tag = ?) ORDER BY id\",\n                                    (tag,)).fetchall()\n        return [Note(i, text, created, self._tags(i)) for i, text, created in rows]\n\n    def _tags(self, note_id):\n        rows = self._db.execute(\"SELECT tag FROM note_tags WHERE note_id = ? ORDER BY tag\",\n                                (note_id,))\n        return tuple(tag for (tag,) in rows)\n''')\n\nrep('notes/cli.py', '''    sub.add_parser(\"add\", help=\"add a note\").add_argument(\"text\")\n    sub.add_parser(\"list\", help=\"list all notes\")\n''', '''    add = sub.add_parser(\"add\", help=\"add a note\")\n    add.add_argument(\"text\")\n    add.add_argument(\"--tag\", action=\"append\", default=[], help=\"tag the note (repeatable)\")\n    list_ = sub.add_parser(\"list\", help=\"list all notes\")\n    list_.add_argument(\"--tag\", help=\"list only notes with this tag\")\n''')\n\nrep('notes/cli.py', '''            note = store.add(args.text)\n            print(note.id)\n        else:\n            found = store.all() if args.command == \"list\" else store.search(args.term)\n''', '''            note = store.add(args.text, tags=args.tag)\n            print(note.id)\n        else:\n            if args.command == \"list\":\n                found = store.all(tag=args.tag)\n            else:\n                found = store.search(args.term)\n''')\nEOF\npython3 -m unittest 2>&1 | tail -4; git diff --stat",
 "description": "Implement tags in model, store, and CLI; run tests"
}
```

### tool_result

```
----------------------------------------------------------------------
Ran 6 tests in 0.257s

OK
 notes/cli.py        | 14 ++++++++++----
 notes/model.py      |  1 +
 notes/store.py      | 26 ++++++++++++++++++++------
 tests/test_notes.py | 37 +++++++++++++++++++++++++++++++++++++
 4 files changed, 68 insertions(+), 10 deletions(-)
```

### assistant

All 6 tests pass. A quick end-to-end check of the actual CLI against a fresh store, then the commit.

### tool_use Bash

```json
{
 "command": "export NOTES_DB=$(mktemp -d)/n.db && python3 -m notes add --tag work \"Call Ann\" && python3 -m notes add \"Buy milk\" && python3 -m notes add --tag work --tag home \"Fix shelf\" >/dev/null && echo \"--- list --tag work\" && python3 -m notes list --tag work && echo \"--- list\" && python3 -m notes list && echo \"--- search milk\" && python3 -m notes search milk && python3 -m unittest 2>&1 | tail -2 && git status --short",
 "description": "End-to-end CLI check with a temporary store"
}
```

### tool_result

```
1
2
--- list --tag work
1	2026-11-27T08:20:43+00:00	Call Ann
3	2026-11-27T08:20:43+00:00	Fix shelf
--- list
1	2026-11-27T08:20:43+00:00	Call Ann
2	2026-11-27T08:20:43+00:00	Buy milk
3	2026-11-27T08:20:43+00:00	Fix shelf
--- search milk
2	2026-11-27T08:20:43+00:00	Buy milk

OK
 M notes/cli.py
 M notes/model.py
 M notes/store.py
 M tests/test_notes.py
?? notes/__pycache__/
?? tests/__pycache__/
```

### assistant

Behavior matches the brief. I'll commit only the four source files and leave the `__pycache__` directories out.

### tool_use Bash

```json
{
 "command": "git add notes/cli.py notes/model.py notes/store.py tests/test_notes.py && git commit -q -m \"feat: tag notes and filter list by tag\n\nNotes can carry tags: \\`notes add --tag work\\` (repeatable), and\n\\`notes list --tag work\\` prints only notes with that tag. Tags live in\na new note_tags table, so stores written before this change still open\nand their notes have no tags.\n\nCo-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>\" && git log --oneline -2 && git show --stat HEAD | tail -6 && git push -u origin feat/02-tags 2>&1 | tail -3; git remote -v",
 "description": "Commit the tag feature and check remote state"
}
```

### tool_result

```
d8ca15e feat: tag notes and filter list by tag
8789853 fixture

 notes/cli.py        | 14 ++++++++++----
 notes/model.py      |  1 +
 notes/store.py      | 26 ++++++++++++++++++++------
 tests/test_notes.py | 37 +++++++++++++++++++++++++++++++++++++
 4 files changed, 68 insertions(+), 10 deletions(-)

Please make sure you have the correct access rights
and the repository exists.
```

### assistant

Issue 02 (tags) is implemented and committed on branch `feat/02-tags`. I could not open the PR: this repo has no git remote configured, and the push failed.

**What changed**
- **Tests first:** I added three tests (filter by tag at the Store level, a store created before this change still opens, and `add --tag` then `list --tag` through the CLI). They failed as expected before any implementation.
- **`notes/model.py`:** `Note` gains `tags: tuple = ()`.
- **`notes/store.py`:** the change is small, to ease the rebase with issue 01.
  - A new `note_tags(note_id, tag)` table is created with `IF NOT EXISTS`. Old stores open unchanged and their notes have no tags, so no migration is needed.
  - `add(text, tags=())` writes the note and its tags in one transaction.
  - `all(tag=None)` filters by tag.
  - `search` is untouched.
- **`notes/cli.py`:** `add --tag` (repeatable) and `list --tag`.

**Verification**
- `python3 -m unittest`: 6 tests, all pass.
- End-to-end run against a temporary store: `list --tag work` shows only the tagged notes, and plain `list` still shows everything.

**Decisions I made**
- Tags live in a separate table rather than a column on `notes`, which avoids an `ALTER TABLE` on existing stores.
- Adding the same tag twice to one note is ignored rather than an error.
- `search` results come back with empty tags. The brief does not ask for tags in search output, and changing `search` would collide with issue 01.
- ADR-0002 lists CLI command names as an architect decision. I read `--tag` as an option on existing commands, not a new command, so I did not add an ADR. Please confirm that reading.

**Still to do**
- Add a remote and push `feat/02-tags`, then open the PR against `main` with `Closes #02`. I have not merged anything and have not touched labels.
- The `__pycache__/` directories are untracked and were left out of the commit. There is no `.gitignore` in the repo.

### result (success)
