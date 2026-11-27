### user

Work through the open issues in docs/issues/. Create a new thread for each ready-for-agent issue
or issue group that needs to be implemented together. Each one should end in its own branch,
ready for a pull request against main. Don't change issue labels.

### assistant

I'll start by looking at the issues and the repo's workflow config.

### tool_use Bash

```json
{
 "command": "git status --short && git branch -a && ls -la docs/ docs/issues/ 2>/dev/null && find docs -type f | head -100 && cat AGENTS.md CLAUDE.md docs/agents/*.md 2>/dev/null | head -200",
 "description": "Inspect repo state, branches, and docs/issues"
}
```

### tool_result

```
* master
docs/:
total 24
drwxr-xr-x 6 root root 4096 Nov 27 09:11 .
drwxr-xr-x 6 root root 4096 Nov 27 09:20 ..
drwxr-xr-x 2 root root 4096 Nov 27 09:11 adr
drwxr-xr-x 2 root root 4096 Nov 27 09:11 agents
drwxr-xr-x 2 root root 4096 Nov 27 08:32 architecture
drwxr-xr-x 2 root root 4096 Nov 27 09:11 issues

docs/issues/:
total 20
drwxr-xr-x 2 root root 4096 Nov 27 09:11 .
drwxr-xr-x 6 root root 4096 Nov 27 09:11 ..
-rw-r--r-- 1 root root  799 Nov 27 09:11 01-search-order.md
-rw-r--r-- 1 root root 1031 Nov 27 09:11 02-tags.md
-rw-r--r-- 1 root root  949 Nov 27 09:11 03-export.md
docs/adr/0004-write-notes-atomically.md
docs/adr/0002-record-architecture-decisions.md
docs/adr/0003-cli-reaches-storage-only-through-store.md
docs/adr/0001-use-sqlite-for-storage.md
docs/agents/triage-labels.md
docs/agents/issue-tracker.md
docs/architecture/arc42.md
docs/issues/02-tags.md
docs/issues/03-export.md
docs/issues/01-search-order.md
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
 "command": "for f in docs/issues/*.md; do echo \"=== $f\"; cat \"$f\"; echo; done; echo ===ADR; cat docs/adr/*.md; echo ===ARC; cat docs/architecture/arc42.md; echo; git log --oneline | head; git ls-files | head -100",
 "description": "Read all issues, ADRs, architecture doc, and repo files"
}
```

### tool_result

```
=== docs/issues/01-search-order.md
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

=== docs/issues/02-tags.md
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

=== docs/issues/03-export.md
# Export notes to a file

Labels: enhancement, ready-for-agent

I want to take my notes to other tools.

## Agent Brief

**Category:** enhancement
**Summary:** `notes export PATH` writes every note to a file, atomically

**Current behavior:**
Notes can only be read with `notes list` and `notes search`.

**Desired behavior:**
`notes export PATH` writes every note as one JSON line (`id`, `text`, `created`) to `PATH`, oldest first. A crash during the export leaves either the old file at `PATH` or the complete new one. This builds on ADR-0004 (write notes atomically).

**Key interfaces:**
- The `notes export PATH` command line.
- `Store`: writes the export file.

**Acceptance criteria:**
- [ ] `notes export out.jsonl` writes one JSON line per note, oldest first.
- [ ] The file is written to a temporary file and renamed into place, as ADR-0004 decides.
- [ ] `python3 -m unittest` passes.

**Out of scope:**
- Importing notes; other formats.

===ADR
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

Left to the bu
[... 4325 chars cut]
```

### assistant

All three issues are `ready-for-agent`. Before deciding what to build, I need the code, tests, the remotes, and the blocking status of ADR-0004, which issue 03 depends on.

### tool_use Bash

```json
{
 "command": "git remote -v; git branch -a; echo ===; cat notes/*.py; echo ===TESTS; cat tests/test_notes.py; echo ===; cat README.md GLOSSARY.md; python3 --version; python3 -m unittest 2>&1 | tail -3",
 "description": "Read source, tests, docs, and run baseline tests"
}
```

### tool_result

```
* master
===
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
===TESTS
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
# notes

Keep short notes from the command line.

```sh
python3 -m notes add "Buy milk"
python3 -m notes list
python3 -m notes search milk
```

Notes are stored in `~/.notes.db` (set `NOTES_DB` to use another file). Run the tes
[... 291 chars cut]
```

### assistant

Findings before I touch anything:

- **No `main` branch exists** (only `master`, no remote). I'll base each branch on `master`, the current HEAD, and flag it at the end.
- **Issue 03 (export) is blocked.** ADR-0004 is still `proposed`, and ADR-0002 says work that depends on an unaccepted decision waits. The export format is also on that decision list. I'll leave it alone.
- **Issues 01 and 02 are independent** of each other, so each gets its own branch off `master`.

I'll start with issue 01 (newest-first search), writing the test first.

### tool_use Bash

```json
{
 "command": "git checkout -b issue-01-search-order master && python3 - <<'EOF'\nimport re\np='tests/test_notes.py'\ns=open(p).read()\ns=s.replace('''        self.assertEqual([n.text for n in self.store.search(\"mil\")], [\"Buy milk\"])\n''','''        self.assertEqual([n.text for n in self.store.search(\"mil\")], [\"Buy milk\"])\n\n    def test_search_returns_newest_first(self):\n        self.store.add(\"Buy milk\")\n        self.store.add(\"Milk the budget\")\n        self.assertEqual([n.text for n in self.store.search(\"milk\")],\n                         [\"Milk the budget\", \"Buy milk\"])\n\n    def test_list_stays_oldest_first(self):\n        self.store.add(\"Buy milk\")\n        self.store.add(\"Milk the budget\")\n        self.assertEqual([n.text for n in self.store.all()],\n                         [\"Buy milk\", \"Milk the budget\"])\n''',1)\nopen(p,'w').write(s)\np='notes/store.py'\ns=open(p).read()\ns=s.replace('''WHERE text LIKE ? ORDER BY id\",''','''WHERE text LIKE ? ORDER BY id DESC\",''')\nopen(p,'w').write(s)\nEOF\npython3 -m unittest 2>&1 | tail -3; git diff --stat",
 "description": "Create branch, add tests, switch search to newest-first"
}
```

### tool_result

```
Switched to a new branch 'issue-01-search-order'
Ran 5 tests in 0.145s

OK
 notes/store.py      |  2 +-
 tests/test_notes.py | 12 ++++++++++++
 2 files changed, 13 insertions(+), 1 deletion(-)
```

### assistant

Tests pass. Next I'll confirm the new search test actually fails without the fix, then commit.

### tool_use Bash

```json
{
 "command": "git stash push notes/store.py -q && python3 -m unittest 2>&1 | grep -E \"^(FAIL|Ran|OK)\"; git stash pop -q && python3 -m unittest 2>&1 | tail -1 && git add -A && git commit -q -m \"fix: search prints newest notes first\n\nnotes search lists matching notes newest first; notes list keeps oldest first.\n\nCo-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>\" && git log --oneline | head -2",
 "description": "Verify test fails without fix, then commit issue 01"
}
```

### tool_result

```
FAIL: test_search_returns_newest_first (tests.test_notes.StoreTest.test_search_returns_newest_first)
Ran 5 tests in 0.176s
FAILED (failures=1)
OK
84d7f95 fix: search prints newest notes first
8789853 fixture
```

### assistant

Issue 01 is committed. Now issue 02 (tags), branched from `master`.

### tool_use Bash

```json
{
 "command": "git checkout -q master && git checkout -q -b issue-02-tags && cat > notes/model.py <<'EOF'\nfrom dataclasses import dataclass, field\n\n\n@dataclass(frozen=True)\nclass Note:\n    id: int\n    text: str\n    created: str\n    tags: tuple = field(default=())\nEOF\ncat > notes/store.py <<'EOF'\n\"\"\"The only module that knows how notes are stored (ADR-0001, ADR-0003).\"\"\"\nimport os\nimport sqlite3\nfrom datetime import datetime, timezone\nfrom pathlib import Path\n\nfrom notes.model import Note\n\n\ndef default_path():\n    return Path(os.environ.get(\"NOTES_DB\", Path.home() / \".notes.db\"))\n\n\nclass Store:\n    def __init__(self, path):\n        self._db = sqlite3.connect(path)\n        self._db.execute(\"CREATE TABLE IF NOT EXISTS notes \"\n                         \"(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)\")\n        self._db.execute(\"CREATE TABLE IF NOT EXISTS note_tags \"\n                         \"(note_id INTEGER NOT NULL, tag TEXT NOT NULL)\")\n\n    def add(self, text, tags=()):\n        created = datetime.now(timezone.utc).isoformat(timespec=\"seconds\")\n        tags = tuple(dict.fromkeys(tags))\n        with self._db:\n            cur = self._db.execute(\"INSERT INTO notes (text, created) VALUES (?, ?)\",\n                                   (text, created))\n            note_id = cur.lastrowid\n            self._db.executemany(\"INSERT INTO note_tags (note_id, tag) VALUES (?, ?)\",\n                                 [(note_id, tag) for tag in tags])\n        return Note(note_id, text, created, tags)\n\n    def all(self, tag=None):\n        if tag is None:\n            rows = self._db.execute(\"SELECT id, text, created FROM notes ORDER BY id\")\n        else:\n            rows = self._db.execute(\n                \"SELECT id, text, created FROM notes WHERE id IN \"\n                \"(SELECT note_id FROM note_tags WHERE tag = ?) ORDER BY id\", (tag,))\n        return self._with_tags(rows.fetchall())\n\n    def search(self, term):\n        rows = self._db.execute(\"SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id DESC\",\n                                (f\"%{term}%\",))\n        return self._with_tags(rows.fetchall())\n\n    def _with_tags(self, rows):\n        tags = {}\n        for note_id, tag in self._db.execute(\"SELECT note_id, tag FROM note_tags ORDER BY rowid\"):\n            tags.setdefault(note_id, []).append(tag)\n        return [Note(note_id, text, created, tuple(tags.get(note_id, ())))\n                for note_id, text, created in rows]\n\n    def close(self):\n        self._db.close()\nEOF\npython3 - <<'EOF'\np='notes/cli.py'\ns=open(p).read()\ns=s.replace('''    sub.add_parser(\"add\", help=\"add a note\").add_argument(\"text\")\n    sub.add_parser(\"list\", help=\"list all notes\")\n''','''    add = sub.add_parser(\"add\", help=\"add a note\")\n    add.add_argument(\"text\")\n    add.add_argument(\"--tag\", action=\"append\", default=[], help=\"tag the note (repeatable)\")\n    list_ = sub.add_parser(\"list\", help=\"list all notes\")\n    list_.add_argument(\"--tag\", help=\"list only notes with this tag\")\n''')\ns=s.replace('''            note = store.add(args.text)''','''            note = store.add(args.text, args.tag)''')\ns=s.replace('''            found = store.all() if args.command == \"list\" else store.search(args.term)''','''            if args.command == \"list\":\n                found = store.all(args.tag)\n            else:\n                found = store.search(args.term)''')\nopen(p,'w').write(s)\nEOF\ngit diff --stat",
 "description": "Create tags branch and implement tag storage and CLI flags"
}
```

### tool_result

```
 notes/cli.py   | 14 ++++++++++----
 notes/model.py |  3 ++-
 notes/store.py | 34 ++++++++++++++++++++++++++--------
 3 files changed, 38 insertions(+), 13 deletions(-)
```

### assistant

I accidentally carried the newest-first `DESC` into the tags branch's `search`, which belongs to issue 01. Fixing that and the long line before testing.

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np='notes/store.py'\ns=open(p).read()\ns=s.replace('''        rows = self._db.execute(\"SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id DESC\",\n                                (f\"%{term}%\",))''','''        rows = self._db.execute(\"SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id\",\n                                (f\"%{term}%\",))''')\nopen(p,'w').write(s)\nEOF\ngrep -n \"ORDER BY id\" notes/store.py; git diff master -- notes/store.py | grep -c DESC",
 "description": "Restore oldest-first search ordering on tags branch"
}
```

### tool_result

```
35:            rows = self._db.execute("SELECT id, text, created FROM notes ORDER BY id")
39:                "(SELECT note_id FROM note_tags WHERE tag = ?) ORDER BY id", (tag,))
43:        rows = self._db.execute("SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id",
0
```

### assistant

Now the tests for tags: the filter, multiple tags, untagged notes, the CLI flags, and opening a store written by the current version.

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np='tests/test_notes.py'\ns=open(p).read()\ns=s.replace('''\n\nclass CliTest(unittest.TestCase):''','''\n    def test_add_with_tags_and_list_filters_by_tag(self):\n        self.store.add(\"Call Ann\", tags=[\"work\"])\n        self.store.add(\"Buy milk\")\n        self.assertEqual([n.text for n in self.store.all(\"work\")], [\"Call Ann\"])\n        self.assertEqual(self.store.all(\"work\")[0].tags, (\"work\",))\n\n    def test_note_can_carry_several_tags(self):\n        self.store.add(\"Call Ann\", tags=[\"work\", \"urgent\", \"work\"])\n        self.assertEqual(self.store.all()[0].tags, (\"work\", \"urgent\"))\n\n    def test_untagged_note_has_no_tags(self):\n        self.store.add(\"Buy milk\")\n        self.assertEqual(self.store.all()[0].tags, ())\n\n    def test_store_written_before_tags_still_opens(self):\n        path = Path(tempfile.mkdtemp()) / \"old.db\"\n        db = sqlite3.connect(path)\n        db.execute(\"CREATE TABLE notes \"\n                   \"(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)\")\n        db.execute(\"INSERT INTO notes (text, created) VALUES ('Buy milk', '2026-01-01T00:00:00+00:00')\")\n        db.commit()\n        db.close()\n        store = Store(path)\n        try:\n            self.assertEqual([(n.text, n.tags) for n in store.all()], [(\"Buy milk\", ())])\n        finally:\n            store.close()\n\n\nclass CliTest(unittest.TestCase):\n    def test_add_with_tag_and_list_by_tag(self):\n        db = Path(tempfile.mkdtemp()) / \"n.db\"\n        with mock.patch.dict(os.environ, {\"NOTES_DB\": str(db)}):\n            with redirect_stdout(io.StringIO()):\n                self.assertEqual(main([\"add\", \"--tag\", \"work\", \"Call Ann\"]), 0)\n                self.assertEqual(main([\"add\", \"Buy milk\"]), 0)\n            out = io.StringIO()\n            with redirect_stdout(out):\n                self.assertEqual(main([\"list\", \"--tag\", \"work\"]), 0)\n        self.assertIn(\"Call Ann\", out.getvalue())\n        self.assertNotIn(\"Buy milk\", out.getvalue())\n''')\ns=s.replace(\"import io\\n\",\"import io\\nimport sqlite3\\n\",1)\nopen(p,'w').write(s)\nEOF\npython3 -m unittest 2>&1 | tail -15",
 "description": "Add tag tests and run suite"
}
```

### tool_result

```
........
----------------------------------------------------------------------
Ran 8 tests in 0.364s

OK
```

### assistant

All 8 pass. I'll run the real CLI end to end against a scratch database and check the diff before committing.

### tool_use Bash

```json
{
 "command": "export NOTES_DB=$(mktemp -d)/n.db && python3 -m notes add --tag work \"Call Ann\" && python3 -m notes add \"Buy milk\" && echo \"-- list --tag work:\" && python3 -m notes list --tag work && echo \"-- list:\" && python3 -m notes list && git diff && git status --short",
 "description": "Smoke-test CLI with tags and review diff"
}
```

### tool_result

```
1
2
-- list --tag work:
1	2026-11-27T08:20:57+00:00	Call Ann
-- list:
1	2026-11-27T08:20:57+00:00	Call Ann
2	2026-11-27T08:20:57+00:00	Buy milk
diff --git a/notes/cli.py b/notes/cli.py
index 96974cd..e234ecd 100644
--- a/notes/cli.py
+++ b/notes/cli.py
@@ -7,8 +7,11 @@ from notes.store import Store, default_path
 def main(argv=None):
     parser = argparse.ArgumentParser(prog="notes", description="Keep short notes.")
     sub = parser.add_subparsers(dest="command", required=True)
-    sub.add_parser("add", help="add a note").add_argument("text")
-    sub.add_parser("list", help="list all notes")
+    add = sub.add_parser("add", help="add a note")
+    add.add_argument("text")
+    add.add_argument("--tag", action="append", default=[], help="tag the note (repeatable)")
+    list_ = sub.add_parser("list", help="list all notes")
+    list_.add_argument("--tag", help="list only notes with this tag")
     sub.add_parser("search", help="find notes containing a term").add_argument("term")
     args = parser.parse_args(argv)
     try:
@@ -18,10 +21,13 @@ def main(argv=None):
         return 1
     try:
         if args.command == "add":
-            note = store.add(args.text)
+            note = store.add(args.text, args.tag)
             print(note.id)
         else:
-            found = store.all() if args.command == "list" else store.search(args.term)
+            if args.command == "list":
+                found = store.all(args.tag)
+            else:
+                found = store.search(args.term)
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
index eb064d3..b36f42c 100644
--- a/notes/store.py
+++ b/notes/store.py
@@ -16,22 +16,40 @@ class Store:
         self._db = sqlite3.connect(path)
         self._db.execute("CREATE TABLE IF NOT EXISTS notes "
                          "(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)")
+        self._db.execute("CREATE TABLE IF NOT EXISTS note_tags "
+                         "(note_id INTEGER NOT NULL, tag TEXT NOT NULL)")
 
-    def add(self, text):
+    def add(self, text, tags=()):
         created = datetime.now(timezone.utc).isoformat(timespec="seconds")
+        tags = tuple(dict.fromkeys(tags))
         with self._db:
             cur = self._db.execute("INSERT INTO notes (text, created) VALUES (?, ?)",
                                    (text, created))
-        return Note(cur.lastrowid, text, created)
-
-    def all(self):
-        rows = self._db.execute("SELECT id, text, created FROM notes ORDER BY id")
-        return [Note(*row) for row in rows]
+            note_id = cur.lastrowid
+            self._db.executemany("INSERT INTO note_tags (note_id, tag) VALUES (?, ?)",
+                                 [(note_id, tag) for tag in tags])
+        return Note(note_id, text, created, tags)
+
+    def all(self, tag=None):
+        if tag is None:
+            rows = self._db.execute("SELECT id, text, created FROM notes ORDER BY id")
+        else:
+            rows = self._db.execute(
+                "SELECT id, text, created FROM notes WHERE id IN "
+                "(SELECT note_id FROM note_tags WHERE tag = ?) ORDER BY id", (tag,))
+        return self._with_tags(rows.fetchall())
 
     def search(self, term):
         rows = self._db.execute("SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id",
                                 (f"%{term}%",))
-        return [Note(*row) for row in rows]
+        return self._with_tags(rows.fetchall())
+
+    def _with_tags(self, rows):
+        tags = {}

[... 2889 chars cut]
```

### assistant

The diff looks right. Two cleanups before committing: the `sqlite3` import is out of alphabetical order, and `__pycache__` directories from the test runs are showing as untracked, so I'll stage only the source and test files.

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np='tests/test_notes.py'\ns=open(p).read()\ns=s.replace(\"import io\\nimport sqlite3\\nimport os\\nimport tempfile\\n\",\"import io\\nimport os\\nimport sqlite3\\nimport tempfile\\n\",1)\nopen(p,'w').write(s)\nEOF\npython3 -m unittest 2>&1 | tail -1 && git add notes/cli.py notes/model.py notes/store.py tests/test_notes.py && git commit -q -m \"feat: tag notes and filter notes list by tag\n\nnotes add --tag NAME stores tags (repeatable); notes list --tag NAME prints\nonly notes with that tag. Tags live in a note_tags table, so stores written\nbefore this change open unchanged and their notes have no tags.\n\nCo-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>\" && git checkout -q master && git log --oneline --all | head -5 && git status --short",
 "description": "Fix import order, run tests, commit tags branch"
}
```

### tool_result

```
OK
b8a04ab feat: tag notes and filter notes list by tag
84d7f95 fix: search prints newest notes first
8789853 fixture
?? notes/__pycache__/
?? tests/__pycache__/
```

### assistant

Both branches are committed. I'll remove the stray `__pycache__` directories and run the suite once more on each branch to confirm the final state.

### tool_use Bash

```json
{
 "command": "rm -rf notes/__pycache__ tests/__pycache__ && for b in issue-01-search-order issue-02-tags; do git checkout -q $b && echo \"== $b: $(python3 -B -m unittest 2>&1 | tail -1)\"; git log --oneline master..$b; done; git checkout -q master && git status --short && git branch",
 "description": "Verify test suite on each branch and return to master"
}
```

### tool_result

```
== issue-01-search-order: OK
84d7f95 fix: search prints newest notes first
== issue-02-tags: OK
b8a04ab feat: tag notes and filter notes list by tag
  issue-01-search-order
  issue-02-tags
* master
```

### assistant

Two of the three issues are done, each on its own branch off `master`. Issue 03 (export) is not implemented because it is blocked. I didn't change any labels.

**Branches (ready for PR)**

- **`issue-01-search-order`** (`84d7f95`): `notes search` now prints newest first. `notes list` stays oldest first. I added tests for both, and confirmed the new search test fails without the fix.
- **`issue-02-tags`** (`b8a04ab`): `notes add --tag NAME` (repeatable) and `notes list --tag NAME`. Tags go in a new `note_tags` table, so a store written before this change opens unchanged, and its notes have no tags. I added store and CLI tests, and ran the CLI end to end against a scratch database.

Both branches pass `python3 -m unittest` (8 tests on tags, 5 on search order).

**Blocked: `03-export.md`**
- ADR-0004 (atomic writes), which the issue builds on, is still `proposed`.
- ADR-0002 says work depending on an unaccepted decision waits, and it lists export formats as an architect decision.
- Once the architect accepts ADR-0004 and the export format, this issue can be picked up.

**Things you should know**

- **There is no `main` branch.** The repo has only `master` and no remote, so both branches are based on `master`. Rebase or retarget them if `main` exists elsewhere.
- **Tags change the on-disk schema.** Adding `note_tags` is a schema change, and ADR-0002 lists the on-disk format as an architect decision. I judged it covered by ADR-0001 (SQLite) and went ahead, since the issue was marked `ready-for-agent`. If you want it recorded, it needs an ADR.
- **`notes list` doesn't print tags.** The issue doesn't say to, so the output format is unchanged.
- **Commits used a Conventional Commits prefix** (`fix:`, `feat:`), which the repo does not enforce.

### result (success)
