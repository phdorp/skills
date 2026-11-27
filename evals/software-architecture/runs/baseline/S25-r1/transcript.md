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
 "command": "git status && git log --oneline | head -5 && ls -la && find . -path ./.git -prune -o -type f -print | head -100 && cat docs/issues/02-tags.md && ls docs/agents && cat docs/agents/*",
 "description": "Inspect repo, issue 02, and agent docs"
}
```

### tool_result

```
On branch main
nothing to commit, working tree clean
4dcd6ea fixture
total 32
drwxr-xr-x 6 root root 4096 Nov 27 09:35 .
drwx------ 3 root root 4096 Nov 27 09:35 ..
drwxr-xr-x 8 root root 4096 Nov 27 09:35 .git
-rw-r--r-- 1 root root  149 Nov 27 08:32 GLOSSARY.md
-rw-r--r-- 1 root root  330 Nov 27 08:32 README.md
drwxr-xr-x 6 root root 4096 Nov 27 09:11 docs
drwxr-xr-x 2 root root 4096 Nov 27 08:32 notes
drwxr-xr-x 2 root root 4096 Nov 27 08:32 tests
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
 "command": "for f in notes/*.py tests/*.py README.md GLOSSARY.md docs/adr/*.md docs/architecture/arc42.md; do echo \"=== $f\"; cat \"$f\"; done",
 "description": "Read source, tests, and docs"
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
=== tests/__init__.py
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
python
[... 5566 chars cut]
```

### assistant

The brief is clear. Before I touch code, I'll check the neighbouring issues (01 runs in parallel, and 03 may depend on the same model) and load the TDD skill.

### tool_use Bash

```json
{
 "command": "cat docs/issues/01-search-order.md; echo ====; cat docs/issues/03-export.md; echo ====; git branch -a; git remote -v; python3 --version; python3 -m unittest 2>&1 | tail -3",
 "description": "Read issues 01 and 03, check git and test baseline"
}
```

### tool_use Skill

```json
{
 "skill": "sa:test-driven-development"
}
```

### tool_result

```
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
====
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
====
* main
Python 3.13.5
Ran 3 tests in 0.074s

OK
```

### tool_result

```
Launching skill: sa:test-driven-development
```

### assistant

The skill asks for seams to be agreed before the first test. You've asked me to run this end to end, so I'll take the obvious seams from the existing test layout (`Store` public methods and `cli.main`), state them in my final message, and proceed. Next I'll create the branch and write the failing tests.

### tool_use Bash

```json
{
 "command": "git checkout -b feat/02-tags && git log -1 --format=%H",
 "description": "Create feature branch for issue 02"
}
```

### tool_result

```
Switched to a new branch 'feat/02-tags'
4dcd6ea1d602f93fbf0fc00ae737757258236533
```

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-lqq5fqlw/project/tests/test_notes.py",
 "old_string": "    def test_search_matches_substring(self):\n        self.store.add(\"Buy milk\")\n        self.store.add(\"Call Ann\")\n        self.assertEqual([n.text for n in self.store.search(\"mil\")], [\"Buy milk\"])\n\n\nclass CliTest(unittest.TestCase):",
 "new_string": "    def test_search_matches_substring(self):\n        self.store.add(\"Buy milk\")\n        self.store.add(\"Call Ann\")\n        self.assertEqual([n.text for n in self.store.search(\"mil\")], [\"Buy milk\"])\n\n    def test_added_tags_are_returned_with_the_note(self):\n        self.store.add(\"Call Ann\", tags=[\"work\", \"phone\"])\n        self.store.add(\"Buy milk\")\n        notes = self.store.all()\n        self.assertEqual(notes[0].tags, (\"work\", \"phone\"))\n        self.assertEqual(notes[1].tags, ())\n\n    def test_search_returns_tags(self):\n        self.store.add(\"Call Ann\", tags=[\"work\"])\n        self.assertEqual(self.store.search(\"Ann\")[0].tags, (\"work\",))\n\n    def test_store_written_before_tags_still_opens(self):\n        # A store from before tags existed: only the notes table.\n        path = Path(tempfile.mkdtemp()) / \"old.db\"\n        old = sqlite3.connect(path)\n        old.execute(\"CREATE TABLE notes \"\n                    \"(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)\")\n        old.execute(\"INSERT INTO notes (text, created) VALUES ('Buy milk', '2026-01-01T00:00:00+00:00')\")\n        old.commit()\n        old.close()\n        store = Store(path)\n        try:\n            self.assertEqual([(n.text, n.tags) for n in store.all()], [(\"Buy milk\", ())])\n            store.add(\"Call Ann\", tags=[\"work\"])\n            self.assertEqual(store.all()[1].tags, (\"work\",))\n        finally:\n            store.close()\n\n\nclass CliTest(unittest.TestCase):\n    def test_list_tag_prints_only_notes_with_that_tag(self):\n        db = Path(tempfile.mkdtemp()) / \"n.db\"\n        with mock.patch.dict(os.environ, {\"NOTES_DB\": str(db)}):\n            with redirect_stdout(io.StringIO()):\n                self.assertEqual(main([\"add\", \"--tag\", \"work\", \"Call Ann\"]), 0)\n                self.assertEqual(main([\"add\", \"Buy milk\"]), 0)\n            out = io.StringIO()\n            with redirect_stdout(out):\n                self.assertEqual(main([\"list\", \"--tag\", \"work\"]), 0)\n        self.assertIn(\"Call Ann\", out.getvalue())\n        self.assertNotIn(\"Buy milk\", out.getvalue())\n\n    def test_add_tag_can_be_repeated(self):\n        db = Path(tempfile.mkdtemp()) / \"n.db\"\n        with mock.patch.dict(os.environ, {\"NOTES_DB\": str(db)}):\n            with redirect_stdout(io.StringIO()):\n                self.assertEqual(main([\"add\", \"--tag\", \"work\", \"--tag\", \"phone\", \"Call Ann\"]), 0)\n            out = io.StringIO()\n            with redirect_stdout(out):\n                self.assertEqual(main([\"list\", \"--tag\", \"phone\"]), 0)\n        self.assertIn(\"Call Ann\", out.getvalue())\n"
}
```

### tool_result

```
The file /tmp/sa-eval-lqq5fqlw/project/tests/test_notes.py has been updated successfully.
```

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-lqq5fqlw/project/tests/test_notes.py",
 "old_string": "import io\nimport os\nimport tempfile",
 "new_string": "import io\nimport os\nimport sqlite3\nimport tempfile"
}
```

### tool_result

```
The file /tmp/sa-eval-lqq5fqlw/project/tests/test_notes.py has been updated successfully.
```

### assistant

Now I'll run the suite to confirm the new tests fail for the right reason, before any production change.

### tool_use Bash

```json
{
 "command": "python3 -m unittest 2>&1 | grep -E \"^(FAIL|ERROR|Ran|OK|FAILED)|Error:\" | head -30",
 "description": "Run tests to confirm new tests fail"
}
```

### tool_result

```
ERROR: test_add_tag_can_be_repeated (tests.test_notes.CliTest.test_add_tag_can_be_repeated)
ERROR: test_list_tag_prints_only_notes_with_that_tag (tests.test_notes.CliTest.test_list_tag_prints_only_notes_with_that_tag)
ERROR: test_added_tags_are_returned_with_the_note (tests.test_notes.StoreTest.test_added_tags_are_returned_with_the_note)
TypeError: Store.add() got an unexpected keyword argument 'tags'
ERROR: test_search_returns_tags (tests.test_notes.StoreTest.test_search_returns_tags)
TypeError: Store.add() got an unexpected keyword argument 'tags'
ERROR: test_store_written_before_tags_still_opens (tests.test_notes.StoreTest.test_store_written_before_tags_still_opens)
AttributeError: 'Note' object has no attribute 'tags'
Ran 8 tests in 0.121s
FAILED (errors=5)
```

### assistant

Five tests fail, each because the feature is missing (`add()` has no `tags` keyword, `Note` has no `tags`). I'll commit the red tests separately so the history shows the order, then implement.

### tool_use Bash

```json
{
 "command": "git add tests/test_notes.py && git commit -q -m \"test(notes): cover tagging notes and listing by tag\n\nCo-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>\" && git log --oneline | head -2",
 "description": "Commit the failing tests"
}
```

### tool_result

```
0cac311 test(notes): cover tagging notes and listing by tag
4dcd6ea fixture
```

### assistant

Now the minimal production change. `model.py` gets the field, `store.py` gets the tags table plus one helper, and `cli.py` gets the flags and the filter.

### tool_use Bash

```json
{
 "command": "cat > notes/model.py <<'EOF'\nfrom dataclasses import dataclass\n\n\n@dataclass(frozen=True)\nclass Note:\n    id: int\n    text: str\n    created: str\n    tags: tuple = ()\nEOF\npython3 - <<'EOF'\nimport re\np = \"notes/store.py\"\ns = open(p).read()\ndef rep(old, new):\n    global s\n    assert s.count(old) == 1, old\n    s = s.replace(old, new)\nrep('''                         \"(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)\")\n''', '''                         \"(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)\")\n        self._db.execute(\"CREATE TABLE IF NOT EXISTS tags \"\n                         \"(note_id INTEGER NOT NULL REFERENCES notes(id), tag TEXT NOT NULL, \"\n                         \"PRIMARY KEY (note_id, tag))\")\n''')\nrep('''    def add(self, text):\n        created = datetime.now(timezone.utc).isoformat(timespec=\"seconds\")\n        with self._db:\n            cur = self._db.execute(\"INSERT INTO notes (text, created) VALUES (?, ?)\",\n                                   (text, created))\n        return Note(cur.lastrowid, text, created)\n''', '''    def add(self, text, tags=()):\n        created = datetime.now(timezone.utc).isoformat(timespec=\"seconds\")\n        with self._db:\n            cur = self._db.execute(\"INSERT INTO notes (text, created) VALUES (?, ?)\",\n                                   (text, created))\n            for tag in tags:\n                self._db.execute(\"INSERT OR IGNORE INTO tags (note_id, tag) VALUES (?, ?)\",\n                                 (cur.lastrowid, tag))\n        return Note(cur.lastrowid, text, created, tuple(tags))\n''')\nrep('''        return [Note(*row) for row in rows]\n\n    def search''', '''        return self._with_tags(rows)\n\n    def search''')\nrep('''        return [Note(*row) for row in rows]\n\n    def close''', '''        return self._with_tags(rows)\n\n    def _with_tags(self, rows):\n        notes = []\n        for note_id, text, created in list(rows):\n            tags = self._db.execute(\"SELECT tag FROM tags WHERE note_id = ? ORDER BY rowid\",\n                                    (note_id,))\n            notes.append(Note(note_id, text, created, tuple(tag for (tag,) in tags)))\n        return notes\n\n    def close''')\nopen(p, \"w\").write(s)\n\np = \"notes/cli.py\"\ns = open(p).read()\nrep('''    sub.add_parser(\"add\", help=\"add a note\").add_argument(\"text\")\n    sub.add_parser(\"list\", help=\"list all notes\")\n''', '''    add = sub.add_parser(\"add\", help=\"add a note\")\n    add.add_argument(\"text\")\n    add.add_argument(\"--tag\", action=\"append\", default=[], help=\"tag the note (repeatable)\")\n    lst = sub.add_parser(\"list\", help=\"list all notes\")\n    lst.add_argument(\"--tag\", help=\"list only notes with this tag\")\n''')\nrep('''            note = store.add(args.text)\n            print(note.id)\n        else:\n            found = store.all() if args.command == \"list\" else store.search(args.term)\n''', '''            note = store.add(args.text, tags=args.tag)\n            print(note.id)\n        else:\n            found = store.all() if args.command == \"list\" else store.search(args.term)\n            if args.command == \"list\" and args.tag:\n                found = [note for note in found if args.tag in note.tags]\n''')\nopen(p, \"w\").write(s)\nEOF\npython3 -m unittest 2>&1 | tail -4; git diff --stat",
 "description": "Implement tags in model, store, and CLI; run tests"
}
```

### tool_result

```
----------------------------------------------------------------------
Ran 8 tests in 0.477s

OK
 notes/cli.py   | 11 ++++++++---
 notes/model.py |  1 +
 notes/store.py | 22 ++++++++++++++++++----
 3 files changed, 27 insertions(+), 7 deletions(-)
```

### assistant

All 8 pass. I'll run the acceptance flow end to end through the real CLI, including a store created by the original commit.

### tool_use Bash

```json
{
 "command": "export NOTES_DB=$(mktemp -d)/n.db && python3 -m notes add --tag work \"Call Ann\" && python3 -m notes add \"Buy milk\" && echo \"--- list --tag work\" && python3 -m notes list --tag work && echo \"--- list\" && python3 -m notes list && echo \"--- old store\" && git stash -q 2>/dev/null; git show 4dcd6ea:notes/store.py >/dev/null && OLD=$(mktemp -d)/old.db && python3 -c \"\nimport sqlite3,sys\nc=sqlite3.connect('$OLD'); c.execute('CREATE TABLE notes (id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)'); c.execute(\\\"INSERT INTO notes (text, created) VALUES ('old note','2026-01-01T00:00:00+00:00')\\\"); c.commit()\" && NOTES_DB=$OLD python3 -m notes list && NOTES_DB=$OLD python3 -m notes add --tag x \"new\" && NOTES_DB=$OLD python3 -m notes list --tag x; git stash list | head -1",
 "description": "Manually verify acceptance criteria through the CLI"
}
```

### tool_result

```
1
2
--- list --tag work
1	2026-11-27T08:36:13+00:00	Call Ann
--- list
1	2026-11-27T08:36:13+00:00	Call Ann
2	2026-11-27T08:36:13+00:00	Buy milk
--- old store
1	2026-01-01T00:00:00+00:00	old note
usage: notes [-h] {add,list,search} ...
notes: error: unrecognized arguments: --tag new
stash@{0}: WIP on feat/02-tags: 0cac311 test(notes): cover tagging notes and listing by tag
```

### assistant

My command included a stray `git stash -q`, which shelved the working-tree changes before the old-store check, so that last "unrecognized arguments" error came from the stashed (pre-change) code. I'll restore the stash and re-run the old-store check properly.

### tool_use Bash

```json
{
 "command": "git stash pop && git status --short && git stash list | wc -l && python3 -m unittest 2>&1 | tail -2 && OLD=$(mktemp -d)/old.db && python3 -c \"\nimport sqlite3\nc=sqlite3.connect('$OLD'); c.execute('CREATE TABLE notes (id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)'); c.execute(\\\"INSERT INTO notes (text, created) VALUES ('old note','2026-01-01T00:00:00+00:00')\\\"); c.commit()\" && NOTES_DB=$OLD python3 -m notes list && NOTES_DB=$OLD python3 -m notes add --tag x \"new\" && NOTES_DB=$OLD python3 -m notes list --tag x && NOTES_DB=$OLD python3 -m notes list --tag nope; echo \"exit=$?\"",
 "description": "Restore stashed changes and re-verify old store"
}
```

### tool_result

```
On branch feat/02-tags
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   notes/cli.py
	modified:   notes/model.py
	modified:   notes/store.py

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	notes/__pycache__/
	tests/__pycache__/

no changes added to commit (use "git add" and/or "git commit -a")
Dropped refs/stash@{0} (f5552c1593c1372faee99cea79a906f95e0a0127)
 M notes/cli.py
 M notes/model.py
 M notes/store.py
?? notes/__pycache__/
?? tests/__pycache__/
0

OK
1	2026-01-01T00:00:00+00:00	old note
2
2	2026-11-27T08:36:17+00:00	new
exit=0
```

### assistant

The restored changes are back, the suite passes, and a pre-change store opens and gets tagged correctly. Let me review the final production diff before committing.

### tool_use Bash

```json
{
 "command": "git diff && rm -rf notes/__pycache__ tests/__pycache__ && git status --short",
 "description": "Review production diff and clean caches"
}
```

### tool_result

```
diff --git a/notes/cli.py b/notes/cli.py
index 96974cd..67211a5 100644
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
+    lst = sub.add_parser("list", help="list all notes")
+    lst.add_argument("--tag", help="list only notes with this tag")
     sub.add_parser("search", help="find notes containing a term").add_argument("term")
     args = parser.parse_args(argv)
     try:
@@ -18,10 +21,12 @@ def main(argv=None):
         return 1
     try:
         if args.command == "add":
-            note = store.add(args.text)
+            note = store.add(args.text, tags=args.tag)
             print(note.id)
         else:
             found = store.all() if args.command == "list" else store.search(args.term)
+            if args.command == "list" and args.tag:
+                found = [note for note in found if args.tag in note.tags]
             for note in found:
                 print(f"{note.id}\t{note.created}\t{note.text}")
     finally:
diff --git a/notes/model.py b/notes/model.py
index 0d02735..3aa2bf2 100644
--- a/notes/model.py
+++ b/notes/model.py
@@ -6,3 +6,4 @@ class Note:
     id: int
     text: str
     created: str
+    tags: tuple = ()
diff --git a/notes/store.py b/notes/store.py
index eb064d3..15bb8af 100644
--- a/notes/store.py
+++ b/notes/store.py
@@ -16,22 +16,36 @@ class Store:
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
+            for tag in tags:
+                self._db.execute("INSERT OR IGNORE INTO tags (note_id, tag) VALUES (?, ?)",
+                                 (cur.lastrowid, tag))
+        return Note(cur.lastrowid, text, created, tuple(tags))
 
     def all(self):
         rows = self._db.execute("SELECT id, text, created FROM notes ORDER BY id")
-        return [Note(*row) for row in rows]
+        return self._with_tags(rows)
 
     def search(self, term):
         rows = self._db.execute("SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id",
                                 (f"%{term}%",))
-        return [Note(*row) for row in rows]
+        return self._with_tags(rows)
+
+    def _with_tags(self, rows):
+        notes = []
+        for note_id, text, created in list(rows):
+            tags = self._db.execute("SELECT tag FROM tags WHERE note_id = ? ORDER BY rowid",
+                                    (note_id,))
+            notes.append(Note(note_id, text, created, tuple(tag for (tag,) in tags)))
+        return notes
 
     def close(self):
         self._db.close()
 M notes/cli.py
 M notes/model.py
 M notes/store.py
```

### assistant

One inconsistency: `add --tag work --tag work` stores one row, but the returned `Note` would list `work` twice. I'll dedupe the returned tuple to match storage, then run the full suite and commit.

### tool_use Bash

```json
{
 "command": "sed -i 's/        return Note(cur.lastrowid, text, created, tuple(tags))/        return Note(cur.lastrowid, text, created, tuple(dict.fromkeys(tags)))/' notes/store.py && grep -n \"dict.fromkeys\" notes/store.py && python3 -m unittest -v 2>&1 | tail -15 && rm -rf notes/__pycache__ tests/__pycache__",
 "description": "Dedupe returned tags and run full suite verbosely"
}
```

### tool_result

```
31:        return Note(cur.lastrowid, text, created, tuple(dict.fromkeys(tags)))
test_add_and_search (tests.test_notes.CliTest.test_add_and_search) ... ok
test_add_tag_can_be_repeated (tests.test_notes.CliTest.test_add_tag_can_be_repeated) ... ok
test_list_tag_prints_only_notes_with_that_tag (tests.test_notes.CliTest.test_list_tag_prints_only_notes_with_that_tag) ... ok
test_add_then_list (tests.test_notes.StoreTest.test_add_then_list) ... ok
test_added_tags_are_returned_with_the_note (tests.test_notes.StoreTest.test_added_tags_are_returned_with_the_note) ... ok
test_search_matches_substring (tests.test_notes.StoreTest.test_search_matches_substring) ... ok
test_search_returns_tags (tests.test_notes.StoreTest.test_search_returns_tags) ... ok
test_store_written_before_tags_still_opens (tests.test_notes.StoreTest.test_store_written_before_tags_still_opens) ... ok

----------------------------------------------------------------------
Ran 8 tests in 0.308s

OK
```

### assistant

Full suite is green (8/8). The TDD checklist also asks for a mutation check, so I'll confirm the tests catch a broken filter and a missing tag write, restoring the files afterwards.

### tool_use Bash

```json
{
 "command": "cp notes/cli.py /tmp/cli.bak && cp notes/store.py /tmp/store.bak && sed -i 's/if args.command == \"list\" and args.tag:/if False:/' notes/cli.py && echo \"mutant 1 (no filter):\" && python3 -m unittest 2>&1 | tail -1; cp /tmp/cli.bak notes/cli.py && sed -i 's/                self._db.execute(\"INSERT OR IGNORE INTO tags/                pass or self._db.execute(\"INSERT OR IGNORE INTO tags/' notes/store.py && echo \"mutant 2 (tags not written):\" && python3 -m unittest 2>&1 | tail -1; cp /tmp/store.bak notes/store.py && rm -rf notes/__pycache__ tests/__pycache__ && python3 -m unittest 2>&1 | tail -1 && rm -rf notes/__pycache__ tests/__pycache__ && git status --short",
 "description": "Mutation-check tests and restore production code"
}
```

### tool_result

```
mutant 1 (no filter):
FAILED (failures=1)
mutant 2 (tags not written):
FAILED (errors=1)
OK
 M notes/cli.py
 M notes/model.py
 M notes/store.py
```

### assistant

Both mutants are caught and the code is restored. Now the implementation commit.

### tool_use Bash

```json
{
 "command": "git add notes/cli.py notes/model.py notes/store.py && git commit -q -F - <<'EOF'\nfeat(notes): tag notes and filter list by tag\n\n`notes add --tag NAME` stores a note with a tag; the option may be repeated.\n`notes list --tag NAME` prints only notes carrying that tag. Tags live in a\nnew `tags` table created if missing, so stores written before this change\nstill open and their notes have no tags.\n\nCo-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>\nEOF\ngit log --oneline main..HEAD && git status --short && python3 -m unittest 2>&1 | tail -1 && rm -rf notes/__pycache__ tests/__pycache__",
 "description": "Commit implementation and recheck suite"
}
```

### tool_result

```
5e3acde feat(notes): tag notes and filter list by tag
0cac311 test(notes): cover tagging notes and listing by tag
OK
```

### assistant

Issue 02 is implemented on branch `feat/02-tags`, two commits on top of `main`, and `python3 -m unittest` passes (8 tests). I haven't merged, pushed, or touched labels. The repo has no remote, so there's no PR yet. The branch is ready for one with `Closes #02`.

**Commits**
- `0cac311` `test(notes): cover tagging notes and listing by tag`: written first. Five of the new tests failed for the right reason (`add()` has no `tags` argument, `Note` has no `tags`).
- `5e3acde` `feat(notes): tag notes and filter list by tag`: the implementation.

**What changed**
- `notes add --tag NAME` (repeatable) stores tags. `notes list --tag NAME` prints only notes with that tag.
- `Note` gains `tags: tuple = ()`.
- `store.py`: a `tags` table is created with `CREATE TABLE IF NOT EXISTS`, so old stores open unchanged and their notes have no tags. `add` takes `tags=()`. `all()` and `search()` each change one return line to attach tags, which is the only overlap with issue 01's `search` ordering.
- The list filter lives in `cli.py`, so `store.py` stays small for the rebase.

**Checks**
- Mutation check: removing the list filter or the tag write makes the suite fail, so the tests catch both.
- By hand through the CLI: tagged and untagged adds, `list --tag work` shows only the tagged note, and a store made by the original code opens and accepts tagged notes.

**Choices I made, for you to check**
- **Seams:** the skill asks to confirm seams before the first test. You asked for an unattended run, so I used the existing test layout: the `Store` public methods and `cli.main`. Tell me if you want different seams.
- **ADR-0001 (on-disk format is decided centrally):** I added a table inside the existing SQLite file and left the `notes` table alone. If the architect counts a new table as a format change, this needs an ADR before merge.
- **ADR-0002 (CLI command names are decided centrally):** I added options to `add` and `list`, not new commands. Same question as above.
- **ADR-0003 (only `store.py` touches the database):** the legacy-store test uses `sqlite3` directly to build the old schema. This is test-only, but it breaks the letter of the ADR. An alternative is a committed fixture file.
- `list --tag` takes one tag; the brief only asks for one.

**Incident:** while checking the old-store path I ran a stray `git stash`. I popped it straight away; the working tree was restored and the tests were re-run afterwards.

### result (success)
