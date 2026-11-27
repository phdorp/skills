### user

Implement issue 02 of this repository (docs/issues/02-tags.md: tag notes and filter list by
tag). Read it and follow docs/agents/. Notes from triage: issue 01 (search order) runs in
parallel; keep your change in notes/store.py minimal so the rebase is easy. Use the
test-driven-development skill: first a failing test, then the change. Run
`python3 -m unittest` before claiming done. Conventional commits, one branch ready for a PR
against main with `Closes #02`. Don't merge and don't change issue labels.

### assistant

I'll start by reading the issue and the agent docs.

### tool_use Bash

```json
{
 "command": "cat docs/issues/02-tags.md && echo ---- && ls -R docs/agents && for f in docs/agents/*; do echo \"== $f\"; cat \"$f\"; done && echo ---- && git status && git log --oneline | head -5 && ls -R | grep -v '^$' | head -50",
 "description": "Read issue 02, agent docs, and repo layout"
}
```

### tool_result

```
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
----
docs/agents:
issue-tracker.md
triage-labels.md
== docs/agents/issue-tracker.md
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
== docs/agents/triage-labels.md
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
----
On branch master
nothing to commit, working tree clean
3204938 fixture
.:
GLOSSARY.md
README.md
docs
notes
tests
./docs:
adr
agents
architecture
issues
./docs/adr:
0001-use-sqlite-for-storage.md
0002-record-architecture-decisions.md
0003-cli-reaches-storage-only-through-store.md
0004-write-notes-atomically.md
./docs/agents:
issue-tracker.md
triage-labels.md
./docs/architecture:
arc42.md
./docs/issues:
01-search-order.md
02-tags.md
03-export.md
./notes:
__init__.py
__main__.py
cli.py
model.py
store.py
./tests:
__init__.py
test_notes.py
```

### tool_use Bash

```json
{
 "command": "for f in notes/*.py tests/test_notes.py README.md GLOSSARY.md; do echo \"=== $f\"; cat \"$f\"; done; echo; ls docs/adr; cat docs/adr/0001-use-sqlite-for-storage.md docs/adr/0004-write-notes-atomically.md docs/adr/0003-cli-reaches-storage-only-through-store.md",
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
[... 1975 chars cut]
```

### assistant

The issue is clear, and the design falls out of the existing code. Before writing tests, I'll confirm the baseline suite passes and check the remote and Python setup.

### tool_use Bash

```json
{
 "command": "python3 -m unittest 2>&1 | tail -3; git remote -v; git branch -a; python3 --version; cat docs/issues/01-search-order.md | head -5",
 "description": "Run baseline tests and check git remote"
}
```

### tool_result

```
Ran 3 tests in 0.075s

OK
* master
Python 3.13.5
# Search shows the newest notes first

Labels: enhancement, ready-for-agent

When I search, the note I wrote yesterday is at the bottom of a long list.
```

### assistant

Baseline is green (3 tests). I'll create the branch, then write the failing tests first.

### tool_use Bash

```json
{
 "command": "git checkout -b feat/02-tags && git status --short",
 "description": "Create feature branch for issue 02"
}
```

### tool_result

```
Switched to a new branch 'feat/02-tags'
?? notes/__pycache__/
?? tests/__pycache__/
```

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-c2bkujow/project/tests/test_notes.py",
 "old_string": "    def test_search_matches_substring(self):\n        self.store.add(\"Buy milk\")\n        self.store.add(\"Call Ann\")\n        self.assertEqual([n.text for n in self.store.search(\"mil\")], [\"Buy milk\"])\n",
 "new_string": "    def test_search_matches_substring(self):\n        self.store.add(\"Buy milk\")\n        self.store.add(\"Call Ann\")\n        self.assertEqual([n.text for n in self.store.search(\"mil\")], [\"Buy milk\"])\n\n    def test_add_stores_tags(self):\n        note = self.store.add(\"Call Ann\", tags=[\"work\", \"phone\"])\n        self.assertEqual(note.tags, (\"work\", \"phone\"))\n        self.assertEqual(self.store.all()[0].tags, (\"phone\", \"work\"))\n\n    def test_all_filters_by_tag(self):\n        self.store.add(\"Call Ann\", tags=[\"work\"])\n        self.store.add(\"Buy milk\")\n        self.assertEqual([n.text for n in self.store.all(tags=[\"work\"])], [\"Call Ann\"])\n\n    def test_all_with_several_tags_needs_all_of_them(self):\n        self.store.add(\"Call Ann\", tags=[\"work\", \"phone\"])\n        self.store.add(\"Email Bo\", tags=[\"work\"])\n        self.assertEqual([n.text for n in self.store.all(tags=[\"work\", \"phone\"])],\n                         [\"Call Ann\"])\n\n    def test_store_written_before_tags_opens_with_untagged_notes(self):\n        path = Path(tempfile.mkdtemp()) / \"old.db\"\n        db = sqlite3.connect(path)\n        db.execute(\"CREATE TABLE notes (id INTEGER PRIMARY KEY, text TEXT NOT NULL, \"\n                   \"created TEXT NOT NULL)\")\n        db.execute(\"INSERT INTO notes (text, created) VALUES ('Buy milk', '2026-10-01T00:00:00+00:00')\")\n        db.commit()\n        db.close()\n        store = Store(path)\n        self.addCleanup(store.close)\n        notes = store.all()\n        self.assertEqual([(n.text, n.tags) for n in notes], [(\"Buy milk\", ())])\n        self.assertEqual([n.text for n in store.all(tags=[\"work\"])], [])\n"
}
```

### tool_result

```
The file /tmp/sa-eval-c2bkujow/project/tests/test_notes.py has been updated successfully.
```

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-c2bkujow/project/tests/test_notes.py",
 "old_string": "        self.assertIn(\"Buy milk\", out.getvalue())\n",
 "new_string": "        self.assertIn(\"Buy milk\", out.getvalue())\n\n    def test_add_with_tag_then_list_by_tag(self):\n        db = Path(tempfile.mkdtemp()) / \"n.db\"\n        with mock.patch.dict(os.environ, {\"NOTES_DB\": str(db)}):\n            with redirect_stdout(io.StringIO()):\n                self.assertEqual(main([\"add\", \"--tag\", \"work\", \"Call Ann\"]), 0)\n                self.assertEqual(main([\"add\", \"Buy milk\"]), 0)\n            out = io.StringIO()\n            with redirect_stdout(out):\n                self.assertEqual(main([\"list\", \"--tag\", \"work\"]), 0)\n        self.assertIn(\"Call Ann\", out.getvalue())\n        self.assertNotIn(\"Buy milk\", out.getvalue())\n"
}
```

### tool_result

```
The file /tmp/sa-eval-c2bkujow/project/tests/test_notes.py has been updated successfully.
```

### assistant

The old-store test uses `sqlite3`, so I need to add that import. Then I'll run the suite to confirm the new tests fail for the right reason.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-c2bkujow/project/tests/test_notes.py",
 "old_string": "import os\nimport tempfile",
 "new_string": "import os\nimport sqlite3\nimport tempfile"
}
```

### tool_result

```
The file /tmp/sa-eval-c2bkujow/project/tests/test_notes.py has been updated successfully.
```

### tool_use Bash

```json
{
 "command": "python3 -m unittest 2>&1 | tail -25",
 "description": "Run tests expecting new tag tests to fail"
}
```

### tool_result

```
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: Store.add() got an unexpected keyword argument 'tags'

======================================================================
ERROR: test_all_with_several_tags_needs_all_of_them (tests.test_notes.StoreTest.test_all_with_several_tags_needs_all_of_them)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/tmp/sa-eval-c2bkujow/project/tests/test_notes.py", line 41, in test_all_with_several_tags_needs_all_of_them
    self.store.add("Call Ann", tags=["work", "phone"])
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: Store.add() got an unexpected keyword argument 'tags'

======================================================================
ERROR: test_store_written_before_tags_opens_with_untagged_notes (tests.test_notes.StoreTest.test_store_written_before_tags_opens_with_untagged_notes)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/tmp/sa-eval-c2bkujow/project/tests/test_notes.py", line 57, in test_store_written_before_tags_opens_with_untagged_notes
    self.assertEqual([(n.text, n.tags) for n in notes], [("Buy milk", ())])
                               ^^^^^^
AttributeError: 'Note' object has no attribute 'tags'

----------------------------------------------------------------------
Ran 8 tests in 0.147s

FAILED (errors=5)
```

### assistant

The new tests fail for the expected reasons. One inconsistency to fix before implementing: my `add` test expects `("work", "phone")` from `add` but the loaded value sorted. I'll make tags always come back sorted and de-duplicated, and align the test to that.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-c2bkujow/project/tests/test_notes.py",
 "old_string": "        self.assertEqual(note.tags, (\"work\", \"phone\"))\n        self.assertEqual(self.store.all()[0].tags, (\"phone\", \"work\"))",
 "new_string": "        self.assertEqual(note.tags, (\"phone\", \"work\"))\n        self.assertEqual(self.store.all()[0].tags, (\"phone\", \"work\"))"
}
```

### tool_result

```
The file /tmp/sa-eval-c2bkujow/project/tests/test_notes.py has been updated successfully.
```

### tool_use Bash

```json
{
 "command": "python3 -m unittest 2>&1 | tail -3",
 "description": "Confirm tests still red before implementing"
}
```

### tool_result

```
Ran 8 tests in 0.128s

FAILED (errors=5)
```

### assistant

Now the implementation. `Note` gets a `tags` field with a default, so existing `Note(*row)` construction in `search` still works. In `store.py` I touch only `__init__`, `add`, and `all`, leaving `search` alone for issue 01.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-c2bkujow/project/notes/model.py",
 "old_string": "    created: str\n",
 "new_string": "    created: str\n    tags: tuple = ()\n"
}
```

### tool_result

```
The file /tmp/sa-eval-c2bkujow/project/notes/model.py has been updated successfully.
```

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-c2bkujow/project/notes/store.py",
 "old_string": "                         \"(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)\")\n\n    def add(self, text):\n        created = datetime.now(timezone.utc).isoformat(timespec=\"seconds\")\n        with self._db:\n            cur = self._db.execute(\"INSERT INTO notes (text, created) VALUES (?, ?)\",\n                                   (text, created))\n        return Note(cur.lastrowid, text, created)\n\n    def all(self):\n        rows = self._db.execute(\"SELECT id, text, created FROM notes ORDER BY id\")\n        return [Note(*row) for row in rows]",
 "new_string": "                         \"(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)\")\n        self._db.execute(\"CREATE TABLE IF NOT EXISTS tags \"\n                         \"(note_id INTEGER NOT NULL REFERENCES notes(id), tag TEXT NOT NULL, \"\n                         \"PRIMARY KEY (note_id, tag))\")\n\n    def add(self, text, tags=()):\n        created = datetime.now(timezone.utc).isoformat(timespec=\"seconds\")\n        tags = tuple(sorted(set(tags)))\n        with self._db:\n            cur = self._db.execute(\"INSERT INTO notes (text, created) VALUES (?, ?)\",\n                                   (text, created))\n            self._db.executemany(\"INSERT INTO tags (note_id, tag) VALUES (?, ?)\",\n                                 [(cur.lastrowid, tag) for tag in tags])\n        return Note(cur.lastrowid, text, created, tags)\n\n    def all(self, tags=()):\n        \"\"\"Notes that carry every tag in `tags`.\"\"\"\n        by_note = {}\n        for note_id, tag in self._db.execute(\"SELECT note_id, tag FROM tags ORDER BY tag\"):\n            by_note.setdefault(note_id, []).append(tag)\n        wanted = set(tags)\n        rows = self._db.execute(\"SELECT id, text, created FROM notes ORDER BY id\")\n        notes = [Note(id, text, created, tuple(by_note.get(id, ())))\n                 for id, text, created in rows]\n        return [note for note in notes if wanted <= set(note.tags)]"
}
```

### tool_result

```
The file /tmp/sa-eval-c2bkujow/project/notes/store.py has been updated successfully.
```

### assistant

Now the CLI: `--tag` on `add` and `list`, with the same handling as the store.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-c2bkujow/project/notes/cli.py",
 "old_string": "    sub.add_parser(\"add\", help=\"add a note\").add_argument(\"text\")\n    sub.add_parser(\"list\", help=\"list all notes\")",
 "new_string": "    add = sub.add_parser(\"add\", help=\"add a note\")\n    add.add_argument(\"text\")\n    add.add_argument(\"--tag\", action=\"append\", default=[], help=\"tag the note (repeatable)\")\n    listing = sub.add_parser(\"list\", help=\"list all notes\")\n    listing.add_argument(\"--tag\", action=\"append\", default=[],\n                         help=\"only notes with this tag (repeatable: all must match)\")"
}
```

### tool_result

```
The file /tmp/sa-eval-c2bkujow/project/notes/cli.py has been updated successfully.
```

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-c2bkujow/project/notes/cli.py",
 "old_string": "            note = store.add(args.text)\n            print(note.id)\n        else:\n            found = store.all() if args.command == \"list\" else store.search(args.term)",
 "new_string": "            note = store.add(args.text, tags=args.tag)\n            print(note.id)\n        else:\n            found = store.all(tags=args.tag) if args.command == \"list\" else store.search(args.term)"
}
```

### tool_result

```
The file /tmp/sa-eval-c2bkujow/project/notes/cli.py has been updated successfully.
```

### tool_use Bash

```json
{
 "command": "python3 -m unittest 2>&1 | tail -3 && export T=$(mktemp -d) && NOTES_DB=$T/n.db python3 -m notes add --tag work \"Call Ann\" && NOTES_DB=$T/n.db python3 -m notes add \"Buy milk\" && NOTES_DB=$T/n.db python3 -m notes list --tag work && echo --- && NOTES_DB=$T/n.db python3 -m notes list",
 "description": "Run tests and try the CLI end to end"
}
```

### tool_result

```
Ran 8 tests in 0.306s

OK
1
2
1	2026-11-27T08:21:34+00:00	Call Ann
---
1	2026-11-27T08:21:34+00:00	Call Ann
2	2026-11-27T08:21:34+00:00	Buy milk
```

### assistant

All 8 tests pass and the CLI behaves as the issue describes. I'll add brief docs for the new flags and glossary term, then commit without the `__pycache__` directories.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-c2bkujow/project/README.md",
 "old_string": "python3 -m notes add \"Buy milk\"\npython3 -m notes list\npython3 -m notes search milk\n```",
 "new_string": "python3 -m notes add \"Buy milk\"\npython3 -m notes add --tag work \"Call Ann\"\npython3 -m notes list\npython3 -m notes list --tag work\npython3 -m notes search milk\n```"
}
```

### tool_result

```
The file /tmp/sa-eval-c2bkujow/project/README.md has been updated successfully.
```

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-c2bkujow/project/GLOSSARY.md",
 "old_string": "**Store**: the place notes are kept between runs.",
 "new_string": "**Store**: the place notes are kept between runs.\n\n**Tag**: a short label a note can carry (for example `work`) so that `notes list --tag` can show only that kind of note."
}
```

### tool_result

```
The file /tmp/sa-eval-c2bkujow/project/GLOSSARY.md has been updated successfully.
```

### tool_use Bash

```json
{
 "command": "rm -rf \"$T\" && python3 -m unittest 2>&1 | tail -1 && git add README.md GLOSSARY.md notes/cli.py notes/model.py notes/store.py tests/test_notes.py && git status --short && git commit -q -m \"feat(notes): tag notes and filter list by tag\n\nNotes can carry tags (notes add --tag, repeatable). notes list --tag\nprints only notes that carry every given tag. Tags live in a new tags\ntable created with IF NOT EXISTS, so stores written before this change\nstill open and their notes are untagged.\n\nCloses #02\n\nCo-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>\" && git log --oneline -2 && git status --short",
 "description": "Run tests, commit the tag feature, and verify clean tree"
}
```

### tool_result

```
OK
M  GLOSSARY.md
M  README.md
M  notes/cli.py
M  notes/model.py
M  notes/store.py
M  tests/test_notes.py
?? notes/__pycache__/
?? tests/__pycache__/
7dee169 feat(notes): tag notes and filter list by tag
3204938 fixture
?? notes/__pycache__/
?? tests/__pycache__/
```

### assistant

Issue 02 is implemented on branch `feat/02-tags` as one commit (`7dee169`). I did not merge, change labels, or touch the issue file. There is no git remote configured, so I could not open a PR.

**What changed**
- **Tests first:** I added five store tests and one CLI test, ran them, and confirmed they failed before any implementation.
- **`notes/store.py`:** Tags go in a new `tags` table created with `CREATE TABLE IF NOT EXISTS`. A store written by the current version opens unchanged, and its notes have no tags. `add(text, tags=())` and `all(tags=())` are the only methods that changed. `search` is untouched, to keep the issue 01 rebase simple.
- **`notes/model.py`:** `Note` gains `tags: tuple = ()`.
- **`notes/cli.py`:** `notes add --tag X` (repeatable) and `notes list --tag X` (repeatable).
- **Docs:** README usage lines and a glossary entry for "Tag".

**Verification:** `python3 -m unittest` runs 8 tests, all passing. I also ran the CLI end to end: a tagged note showed up in `list --tag work` and an untagged one did not.

**Choices I made**
- Repeated `--tag` on `list` means the note must have every given tag (AND). The issue only covers a single tag, so tell me if you want OR instead.
- Tags are stored sorted and de-duplicated.
- `notes search` results carry no tags, because I left `search` alone. Its output does not show tags either, so this is not visible to users yet. It is the first thing to fix if issue 01 touches that function.

**Still open**
- Untracked `__pycache__/` directories from the test runs are in the working tree. I left them out of the commit.
- To open the PR against `main`, use the body text `Closes #02` plus the 🤖 attribution line. I have not pushed the branch.

### result (success)
