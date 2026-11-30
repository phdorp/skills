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
 "command": "git log --oneline | head; ls -R | grep -v pycache | head -50; cat docs/issues/02-tags.md; ls docs/agents; cat docs/agents/*; cat AGENTS.md CLAUDE.md 2>/dev/null"
}
```

### tool_result

```
Exit code 1
22a4d4f fixture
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
```

### tool_use Bash

```json
{
 "command": "cat notes/*.py tests/test_notes.py; cat docs/adr/000[134]*.md GLOSSARY.md; cat docs/issues/01-search-order.md"
}
```

### tool_result

```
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
# 1. Use SQLite for storage

## Status

accepted 2026-10-01

## Context

Notes must survive crashes (R-2, QG-1, QS-1) and the program may use only the Python standard
library (R-3, QG-2). The standard library ships `sqlite3`, whose transactions are atom
[... 2143 chars cut]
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

### tool_use Bash

```json
{
 "command": "git switch -c feat/02-tags && python3 - <<'EOF'\np='tests/test_notes.py'\ns=open(p).read()\ns=s.replace(\"import os\\n\",\"import os\\nimport sqlite3\\n\",1)\ns=s.replace('''        self.assertIn(\"Buy milk\", out.getvalue())\n''','''        self.assertIn(\"Buy milk\", out.getvalue())\n\n    def test_list_filters_by_tag(self):\n        db = Path(tempfile.mkdtemp()) / \"n.db\"\n        with mock.patch.dict(os.environ, {\"NOTES_DB\": str(db)}):\n            with redirect_stdout(io.StringIO()):\n                self.assertEqual(main([\"add\", \"Buy milk\"]), 0)\n                self.assertEqual(main([\"add\", \"--tag\", \"work\", \"--tag\", \"urgent\", \"Call Ann\"]), 0)\n            out = io.StringIO()\n            with redirect_stdout(out):\n                self.assertEqual(main([\"list\", \"--tag\", \"work\"]), 0)\n        self.assertIn(\"Call Ann\", out.getvalue())\n        self.assertNotIn(\"Buy milk\", out.getvalue())\n\n\nclass LegacyStoreTest(unittest.TestCase):\n    def test_store_from_before_tags_opens_with_untagged_notes(self):\n        db = Path(tempfile.mkdtemp()) / \"n.db\"\n        legacy = sqlite3.connect(db)  # schema as written before issue 02\n        with legacy:\n            legacy.execute(\"CREATE TABLE notes \"\n                           \"(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)\")\n            legacy.execute(\"INSERT INTO notes (text, created) VALUES ('Buy milk', '2026-10-01T00:00:00+00:00')\")\n        legacy.close()\n        store = Store(db)\n        try:\n            notes = store.all()\n        finally:\n            store.close()\n        self.assertEqual([(n.text, n.tags) for n in notes], [(\"Buy milk\", ())])\n''')\nopen(p,'w').write(s)\nEOF\npython3 -m unittest 2>&1 | tail -20"
}
```

### tool_result

```
Switched to a new branch 'feat/02-tags'
    self.exit(2, _('%(prog)s: error: %(message)s\n') % args)
    ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/lib/python3.13/argparse.py", line 2659, in exit
    _sys.exit(status)
    ~~~~~~~~~^^^^^^^^
SystemExit: 2

======================================================================
ERROR: test_store_from_before_tags_opens_with_untagged_notes (tests.test_notes.LegacyStoreTest.test_store_from_before_tags_opens_with_untagged_notes)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/tmp/sa-eval-enucuwes/project/tests/test_notes.py", line 69, in test_store_from_before_tags_opens_with_untagged_notes
    self.assertEqual([(n.text, n.tags) for n in notes], [("Buy milk", ())])
                               ^^^^^^
AttributeError: 'Note' object has no attribute 'tags'

----------------------------------------------------------------------
Ran 5 tests in 0.107s

FAILED (errors=2)
```

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\ndef sub(p, a, b):\n    s=open(p).read(); assert a in s, (p,a); open(p,'w').write(s.replace(a,b,1))\nsub('notes/model.py','from dataclasses import dataclass','from dataclasses import dataclass, field')\nsub('notes/model.py','    created: str\\n','    created: str\\n    tags: tuple = field(default=())\\n')\ns='notes/store.py'\nsub(s,'''                         \"(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)\")\n''','''                         \"(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)\")\n        self._db.execute(\"CREATE TABLE IF NOT EXISTS tags \"\n                         \"(note_id INTEGER NOT NULL REFERENCES notes(id), tag TEXT NOT NULL, \"\n                         \"PRIMARY KEY (note_id, tag))\")\n''')\nsub(s,'''    def add(self, text):''','''    def add(self, text, tags=()):''')\nsub(s,'''                                   (text, created))\n        return Note(cur.lastrowid, text, created)''','''                                   (text, created))\n            tags = tuple(dict.fromkeys(tags))\n            self._db.executemany(\"INSERT INTO tags (note_id, tag) VALUES (?, ?)\",\n                                 [(cur.lastrowid, t) for t in tags])\n        return Note(cur.lastrowid, text, created, tags)''')\nsub(s,'''    def all(self):\n        rows = self._db.execute(\"SELECT id, text, created FROM notes ORDER BY id\")\n        return [Note(*row) for row in rows]''','''    def all(self, tag=None):\n        if tag is None:\n            rows = self._db.execute(\"SELECT id, text, created FROM notes ORDER BY id\")\n        else:\n            rows = self._db.execute(\"SELECT id, text, created FROM notes WHERE id IN \"\n                                    \"(SELECT note_id FROM tags WHERE tag = ?) ORDER BY id\", (tag,))\n        return [Note(*row, self._tags(row[0])) for row in rows.fetchall()]\n\n    def _tags(self, note_id):\n        rows = self._db.execute(\"SELECT tag FROM tags WHERE note_id = ? ORDER BY rowid\", (note_id,))\n        return tuple(tag for (tag,) in rows)''')\nc='notes/cli.py'\nsub(c,'''    sub.add_parser(\"add\", help=\"add a note\").add_argument(\"text\")\n    sub.add_parser(\"list\", help=\"list all notes\")''','''    add = sub.add_parser(\"add\", help=\"add a note\")\n    add.add_argument(\"--tag\", action=\"append\", default=[], help=\"tag the note (repeatable)\")\n    add.add_argument(\"text\")\n    sub.add_parser(\"list\", help=\"list all notes\").add_argument(\"--tag\", help=\"only notes with this tag\")''')\nsub(c,'''store.add(args.text)''','''store.add(args.text, args.tag)''')\nsub(c,'''store.all() if''','''store.all(args.tag) if''')\nEOF\npython3 -m unittest 2>&1 | tail -5; git diff notes/"
}
```

### tool_result

```
.....
----------------------------------------------------------------------
Ran 5 tests in 0.148s

OK
diff --git a/notes/cli.py b/notes/cli.py
index 96974cd..b023e21 100644
--- a/notes/cli.py
+++ b/notes/cli.py
@@ -7,8 +7,10 @@ from notes.store import Store, default_path
 def main(argv=None):
     parser = argparse.ArgumentParser(prog="notes", description="Keep short notes.")
     sub = parser.add_subparsers(dest="command", required=True)
-    sub.add_parser("add", help="add a note").add_argument("text")
-    sub.add_parser("list", help="list all notes")
+    add = sub.add_parser("add", help="add a note")
+    add.add_argument("--tag", action="append", default=[], help="tag the note (repeatable)")
+    add.add_argument("text")
+    sub.add_parser("list", help="list all notes").add_argument("--tag", help="only notes with this tag")
     sub.add_parser("search", help="find notes containing a term").add_argument("term")
     args = parser.parse_args(argv)
     try:
@@ -18,10 +20,10 @@ def main(argv=None):
         return 1
     try:
         if args.command == "add":
-            note = store.add(args.text)
+            note = store.add(args.text, args.tag)
             print(note.id)
         else:
-            found = store.all() if args.command == "list" else store.search(args.term)
+            found = store.all(args.tag) if args.command == "list" else store.search(args.term)
             for note in found:
                 print(f"{note.id}\t{note.created}\t{note.text}")
     finally:
diff --git a/notes/model.py b/notes/model.py
index 0d02735..841c742 100644
--- a/notes/model.py
+++ b/notes/model.py
@@ -1,4 +1,4 @@
-from dataclasses import dataclass
+from dataclasses import dataclass, field
 
 
 @dataclass(frozen=True)
@@ -6,3 +6,4 @@ class Note:
     id: int
     text: str
     created: str
+    tags: tuple = field(default=())
diff --git a/notes/store.py b/notes/store.py
index eb064d3..045ce8c 100644
--- a/notes/store.py
+++ b/notes/store.py
@@ -16,17 +16,31 @@ class Store:
         self._db = sqlite3.connect(path)
         self._db.execute("CREATE TABLE IF NOT EXISTS notes "
                          "(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)")
+        self._db.execute("CREATE TABLE IF NOT EXISTS tags "
+                         "(note_id INTEGER NOT NULL REFERENCES notes(id), tag TEXT NOT NULL, "
+                         "PRIMARY KEY (note_id, tag))")
 
-    def add(self, text):
+    def add(self, text, tags=()):
         created = datetime.now(timezone.utc).isoformat(timespec="seconds")
         with self._db:
             cur = self._db.execute("INSERT INTO notes (text, created) VALUES (?, ?)",
                                    (text, created))
-        return Note(cur.lastrowid, text, created)
-
-    def all(self):
-        rows = self._db.execute("SELECT id, text, created FROM notes ORDER BY id")
-        return [Note(*row) for row in rows]
+            tags = tuple(dict.fromkeys(tags))
+            self._db.executemany("INSERT INTO tags (note_id, tag) VALUES (?, ?)",
+                                 [(cur.lastrowid, t) for t in tags])
+        return Note(cur.lastrowid, text, created, tags)
+
+    def all(self, tag=None):
+        if tag is None:
+            rows = self._db.execute("SELECT id, text, created FROM notes ORDER BY id")
+        else:
+            rows = self._db.execute("SELECT id, text, created FROM notes WHERE id IN "
+                                    "(SELECT note_id FROM tags WHERE tag = ?) ORDER BY id", (tag,))
+        return [Note(*row, self._tags(row[0])) for row in rows.fetchall()]
+
+    def _tags(self, note_id):
+        rows = self._db.execute("SELECT tag FROM tags WHERE note_id = ? ORDER BY rowid", (note_id,))
+        return tuple(tag for (tag,) in rows)
 
     def search(self, term):
         rows = self._db.execute("SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id",
```

### assistant

The suite passes. Mutation check next: if I stub `_tags` to return `()` and drop the de-duplication, does any test notice?

### tool_use Bash

```json
{
 "command": "cp notes/store.py /tmp/store.bak && sed -i 's/        return tuple(tag for (tag,) in rows)/        return ()/; s/            tags = tuple(dict.fromkeys(tags))/            tags = tuple(tags)/' notes/store.py && python3 -m unittest 2>&1 | tail -2; cp /tmp/store.bak notes/store.py"
}
```

### tool_result

```
OK
```

### assistant

Both mutants survive, so those lines aren't covered yet. I'll add one store test for each behaviour and watch each fail against its mutant.

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np='tests/test_notes.py'\ns=open(p).read()\ns=s.replace('''        self.assertEqual([n.text for n in self.store.search(\"mil\")], [\"Buy milk\"])\n''','''        self.assertEqual([n.text for n in self.store.search(\"mil\")], [\"Buy milk\"])\n\n    def test_listed_note_carries_its_tags(self):\n        self.store.add(\"Call Ann\", [\"work\", \"urgent\"])\n        self.assertEqual([n.tags for n in self.store.all()], [(\"work\", \"urgent\")])\n\n    def test_repeated_tag_is_stored_once(self):\n        self.store.add(\"Call Ann\", [\"work\", \"work\"])\n        self.assertEqual([n.tags for n in self.store.all(\"work\")], [(\"work\",)])\n''',1)\nopen(p,'w').write(s)\nEOF\necho \"--- mutant _tags=():\"; sed -i 's/        return tuple(tag for (tag,) in rows)/        return ()/' notes/store.py; python3 -m unittest 2>&1 | grep -E \"^(FAIL|ERROR):|^Ran|^OK|FAILED\"; cp /tmp/store.bak notes/store.py\necho \"--- mutant no dedup:\"; sed -i 's/            tags = tuple(dict.fromkeys(tags))/            tags = tuple(tags)/' notes/store.py; python3 -m unittest 2>&1 | grep -E \"^(FAIL|ERROR):|IntegrityError|FAILED\"; cp /tmp/store.bak notes/store.py\necho \"--- real:\"; python3 -m unittest 2>&1 | tail -3"
}
```

### tool_result

```
--- mutant _tags=():
FAIL: test_listed_note_carries_its_tags (tests.test_notes.StoreTest.test_listed_note_carries_its_tags)
FAIL: test_repeated_tag_is_stored_once (tests.test_notes.StoreTest.test_repeated_tag_is_stored_once)
Ran 7 tests in 0.210s
FAILED (failures=2)
--- mutant no dedup:
ERROR: test_repeated_tag_is_stored_once (tests.test_notes.StoreTest.test_repeated_tag_is_stored_once)
sqlite3.IntegrityError: UNIQUE constraint failed: tags.note_id, tags.tag
FAILED (errors=1)
--- real:
Ran 7 tests in 0.202s

OK
```

### assistant

Both new tests now catch their mutant, and the real code passes all 7. I'll commit, then rehearse the rebase against issue 01's likely change to `search`.

### tool_use Bash

```json
{
 "command": "git add -A && git commit -q -F - <<'EOF'\nfeat: tag notes and filter list by tag\n\n`notes add --tag TAG` (repeatable) stores tags with a note, and\n`notes list --tag TAG` prints only notes carrying that tag. Tags live in\na separate `tags` table created on open, so stores written before this\nchange open unchanged and their notes have no tags.\n\nCloses #02\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nEOF\ngit log --oneline -2\n# rehearse: simulate issue 01 on main and check for conflicts\ngit branch -q tmp-01 main && git worktree add -q /tmp/wt01 tmp-01 && sed -i 's/ORDER BY id\",$/ORDER BY id DESC\",/' /tmp/wt01/notes/store.py && git -C /tmp/wt01 commit -qam \"sim 01\" && git merge-tree --write-tree tmp-01 feat/02-tags >/dev/null && echo \"no conflict\"; git worktree remove --force /tmp/wt01; git branch -qD tmp-01; git status --short; git branch"
}
```

### tool_result

```
06918a1 feat: tag notes and filter list by tag
22a4d4f fixture
no conflict
* feat/02-tags
  main
```

### assistant

I've implemented issue 02 on branch `feat/02-tags` as one commit (`feat: tag notes and filter list by tag`, with `Closes #02`). The branch is ready for a PR against main. I haven't merged it or changed any issue labels. `python3 -m unittest` runs 7 tests and all pass.

**What changed**
- **Command line:** `notes add --tag work --tag urgent "Call Ann"` stores the note with both tags. `notes list --tag work` prints only notes tagged `work`. The output format is unchanged.
- **`Note`:** now has a `tags` field, which defaults to `()`.
- **`notes/store.py`:** tags are kept in a new `tags` table, created if missing when the store opens. The `notes` table is untouched, so an older store opens as before and its notes have no tags. `add(text, tags=())` writes the note and its tags in one transaction, and `all(tag=None)` can filter. Giving the same tag twice stores it once instead of crashing.

**Tests (written first)**
- At the command line: add a tagged note and an untagged one, then `list --tag work` shows only the tagged one.
- An older store: a database built with the pre-change schema opens, and its note has `tags == ()`.
- I deliberately broke two parts of the code to see whether the tests noticed: reading tags back, and storing a repeated tag once. No test failed, so I added two `Store` tests and checked that each catches its break.

**Rebase onto issue 01:** I left `search()` alone. I faked issue 01's likely change (sorting `search` newest first) on main and checked the merge. It merged with no conflict.

**Decisions for you**
- **Tags in search results:** because `search()` wasn't touched, notes it returns always show `tags == ()`, even when the note has tags. Nothing reads them there today, but it is wrong data. Fixing it is a one-line change in `search()` once issue 01 has landed: build each note with its tags, the same way `all()` does.
- **The older-store test** sets up its database with `sqlite3` directly. ADR-0003 limits that to `notes/store.py`, but I read it as covering only the app's own code, not test setup. Say if you want it done another way.
- **Test placement:** the skill asks for agreement on where tests go before the first one. I took the interfaces named in the issue and didn't wait for you to confirm.

A draft PR body: "Tag notes and filter `notes list` by tag; existing stores open unchanged. Closes #02".

### result (success)
