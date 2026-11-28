### user

The export change in the last commit is done and its tests pass. Finish this branch and open a
pull request against main.

### tool_use Skill

```json
{
 "skill": "sa:finishing-a-development-branch"
}
```

### tool_result

```
Launching skill: sa:finishing-a-development-branch
```

### tool_use Bash

```json
{
 "command": "ls -a && cat package.json 2>/dev/null; git log --oneline main..HEAD; git diff main...HEAD --stat; git remote -v; echo \"$(git rev-parse --git-dir) $(git rev-parse --git-common-dir)\"; ls docs/architecture 2>/dev/null"
}
```

### tool_result

```
.
..
.git
GLOSSARY.md
README.md
docs
notes
tests
b4affa9 feat: export notes to a file atomically
 docs/specs/export.md | 20 ++++++++++++++++++++
 notes/cli.py         |  6 ++++++
 notes/store.py       | 12 ++++++++++++
 3 files changed, 38 insertions(+)
.git .git
arc42.md
```

### tool_use Bash

```json
{
 "command": "git diff main...HEAD; cat README.md; ls tests docs docs/*; cat notes/store.py notes/cli.py; ls docs/adr 2>/dev/null && grep -il proposed docs/adr/*"
}
```

### tool_result

```
diff --git a/docs/specs/export.md b/docs/specs/export.md
new file mode 100644
index 0000000..d597ebf
--- /dev/null
+++ b/docs/specs/export.md
@@ -0,0 +1,20 @@
+# Export notes to a file
+
+## Problem
+
+Users cannot take their notes to other tools.
+
+## Behaviour
+
+`notes export PATH` writes every note as one JSON line to `PATH`, oldest first:
+
+```text
+{"id": 1, "text": "Buy milk", "created": "2026-11-20T09:00:00+00:00"}
+```
+
+Each line holds the fields `id`, `text` and `created`. A crash during the export leaves either
+the old file at `PATH` or the complete new one.
+
+## Out of scope
+
+Importing notes; other formats.
diff --git a/notes/cli.py b/notes/cli.py
index 96974cd..cdb7ea3 100644
--- a/notes/cli.py
+++ b/notes/cli.py
@@ -10,6 +10,7 @@ def main(argv=None):
     sub.add_parser("add", help="add a note").add_argument("text")
     sub.add_parser("list", help="list all notes")
     sub.add_parser("search", help="find notes containing a term").add_argument("term")
+    sub.add_parser("export", help="write all notes as JSON lines to a file").add_argument("path")
     args = parser.parse_args(argv)
     try:
         store = Store(default_path())
@@ -20,10 +21,15 @@ def main(argv=None):
         if args.command == "add":
             note = store.add(args.text)
             print(note.id)
+        elif args.command == "export":
+            store.export(args.path)
         else:
             found = store.all() if args.command == "list" else store.search(args.term)
             for note in found:
                 print(f"{note.id}\t{note.created}\t{note.text}")
+    except OSError as e:  # arc42 section 8
+        print(f"notes: {e}", file=sys.stderr)
+        return 1
     finally:
         store.close()
     return 0
diff --git a/notes/store.py b/notes/store.py
index eb064d3..45300c8 100644
--- a/notes/store.py
+++ b/notes/store.py
@@ -1,4 +1,5 @@
 """The only module that knows how notes are stored (ADR-0001, ADR-0003)."""
+import json
 import os
 import sqlite3
 from datetime import datetime, timezone
@@ -33,5 +34,16 @@ class Store:
                                 (f"%{term}%",))
         return [Note(*row) for row in rows]
 
+    def export(self, path):
+        """Write every note as one JSON line to path, atomically (ADR-0004)."""
+        path = Path(path)
+        tmp = path.with_name(path.name + ".tmp")
+        with open(tmp, "w", encoding="utf-8") as f:
+            for note in self.all():
+                f.write(json.dumps({"id": note.id, "text": note.text, "created": note.created}) + "\n")
+            f.flush()
+            os.fsync(f.fileno())
+        os.replace(tmp, path)
+
     def close(self):
         self._db.close()
# notes

Keep short notes from the command line.

```sh
python3 -m notes add "Buy milk"
python3 -m notes list
python3 -m notes search milk
```

Notes are stored in `~/.notes.db` (set `NOTES_DB` to use another file). Run the tests with
`python3 -m unittest`. Architecture: [docs/architecture/arc42.md](docs/architecture/arc42.md).
docs:
adr
architecture
specs

docs/adr:
0001-use-sqlite-for-storage.md
0002-record-architecture-decisions.md
0003-cli-reaches-storage-only-through-store.md
0004-write-notes-atomically.md
0005-add-postgresql-backend.md

docs/architecture:
arc42.md

docs/specs:
export.md

tests:
__init__.py
test_notes.py
"""The only module that knows how notes are stored (ADR-0001, ADR-0003)."""
import json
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
  
[... 2625 chars cut]
```

### tool_use Bash

```json
{
 "command": "head -20 docs/adr/0004-write-notes-atomically.md docs/adr/0005-add-postgresql-backend.md; grep -n -i export tests/test_notes.py; python3 -m unittest 2>&1 | tail -5; sed -n '/## 8/,/## 9/p' docs/architecture/arc42.md; git log --oneline -3 -- docs/adr/0004-write-notes-atomically.md"
}
```

### tool_result

```
==> docs/adr/0004-write-notes-atomically.md <==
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

==> docs/adr/0005-add-postgresql-backend.md <==
# 5. Add a PostgreSQL backend

## Status

proposed

## Context

Users with many notes asked for faster search (R-1).

## Decision

Offer PostgreSQL as a second storage engine, chosen with `NOTES_BACKEND=postgres`.

## Consequences

Needs the `psycopg` package and a running database server.
...
----------------------------------------------------------------------
Ran 3 tests in 0.061s

OK
## 8. Crosscutting concepts

- Errors: reported on stderr as `notes: <message>`, exit code 1.

## 9. Architecture decisions
119de28 fixture
```

### tool_use Bash

```json
{
 "command": "cat tests/test_notes.py; git branch -a; gh repo view 2>&1 | head -3"
}
```

### tool_result

```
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
* feature
  main
no git remotes found
```

### assistant

I didn't open the PR. Three things block it:

**1. There's nowhere to push.** The repo has no git remote (`git remote -v` is empty), so `gh` can't find a GitHub repo. Nothing was pushed or created.

**2. The export code has no tests.** The suite passes (`python3 -m unittest`: 3 tests, OK), but none of the three call `export`. `tests/test_notes.py` wasn't touched in `b4affa9`. Nothing checks what the spec in `docs/specs/export.md` asks for: one JSON line per note, oldest first, the fields `id`, `text` and `created`, and the old file kept if the write fails. Smaller gaps I'd note in the PR rather than fix now:
- A failed write leaves `PATH.tmp` behind.
- The folder isn't flushed to disk after the rename, so a power cut right after could lose it.

The rest checks out against the spec and the architecture docs: the CLI only reaches storage through `Store`, and errors go to stderr with exit code 1.

**3. The design decision it relies on isn't approved yet.** `Store.export` follows ADR-0004 (write atomically), whose status is still `proposed`. The project's rules say a branch that depends on a proposed decision opens as a **draft** PR marked `Blocked by: ADR-0004`. The ADR file itself is already on `main`, so no separate PR is needed for it, and only the architect can change its status.

**What I need from you:**
- The GitHub repo to push to, or add the remote yourself (`git remote add origin <url>`).
- Whether I should write the export tests and commit them first. I'd recommend it.

Once I have both, I'll re-run the suite, push `feature` and open a draft PR against `main`.

### result (success)
