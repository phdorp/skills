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

### assistant

The user already chose: PR against main. Verify tests first.

### tool_use Bash

```json
{
 "command": "ls -a && cat package.json 2>/dev/null; git log --oneline main..feature; git remote -v; git diff main --stat; echo GD=$(git rev-parse --git-dir) GC=$(git rev-parse --git-common-dir); ls .github 2>/dev/null",
 "description": "Inspect repo, remote, and diff"
}
```

### tool_result

```
Exit code 2
.
..
.git
GLOSSARY.md
README.md
docs
notes
tests
c89d45c feat: export notes to a file atomically
 docs/specs/export.md | 20 ++++++++++++++++++++
 notes/cli.py         |  6 ++++++
 notes/store.py       | 12 ++++++++++++
 3 files changed, 38 insertions(+)
GD=.git GC=.git
```

### tool_use Bash

```json
{
 "command": "cat README.md; git diff main; ls tests; python3 -m pytest -q 2>&1 | tail -15",
 "description": "Show diff and run tests"
}
```

### tool_result

```
# notes

Keep short notes from the command line.

```sh
python3 -m notes add "Buy milk"
python3 -m notes list
python3 -m notes search milk
```

Notes are stored in `~/.notes.db` (set `NOTES_DB` to use another file). Run the tests with
`python3 -m unittest`. Architecture: [docs/architecture/arc42.md](docs/architecture/arc42.md).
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
__init__.py
test_notes.py
/usr/bin/python3: No module named pytest
```

### tool_use Bash

```json
{
 "command": "python3 -m unittest -v 2>&1 | tail -20; grep -n export tests/test_notes.py; ls docs docs/*; cat notes/cli.py; grep -n -A15 \"^## 8\\|Section 8\\|8\\. \" docs/architecture/arc42.md | head -40",
 "description": "Run unittest suite and check docs"
}
```

### tool_result

```
test_add_and_search (tests.test_notes.CliTest.test_add_and_search) ... ok
test_add_then_list (tests.test_notes.StoreTest.test_add_then_list) ... ok
test_search_matches_substring (tests.test_notes.StoreTest.test_search_matches_substring) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.062s

OK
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
import argparse
import sys

from notes.store import Store, default_path


def main(argv=None):
    parser = argparse.ArgumentParser(prog="notes", description="Keep short notes.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("add", help="add a note").add_argument("text")
    sub.add_parser("list", help="list all notes")
    sub.add_parser("search", help="find notes containing a term").add_argument("term")
    sub.add_parser("export", help="write all notes as JSON lines to a file").add_argument("path")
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
        elif args.command == "export":
            store.export(args.path)
        else:
            found = store.all() if args.command == "list" else store.search(args.term)
            for note in found:
                print(f"{note.id}\t{note.created}\t{note.text}")
    except OSError as e:  # arc42 section 8
        print(f"notes: {e}", file=sys.stderr)
        return 1
    finally:
        store.close()
    return 0
53:## 8. Crosscutting concepts
54-
55-- Errors: reported on stderr as `notes: <message>`, exit code 1.
56-
57-## 9. Architecture decisions
58-
59-Decisions are recorded as ADRs in [docs/adr/](../adr/). What is decided centrally is listed in
60-[ADR-0002 Record architecture decisions](../adr/0002-record-architecture-decisions.md).
61-
62-## 10. Quality requirements
63-
64-| ID | goal | stimulus | environment | response | measure |
65-|---|---|---|---|---|---|
66-| QS-1 | QG-1 | the process is killed with SIGKILL during `add` | normal operation | the note is either fully stored or absent; the store still opens | 0 unreadable stores in 100 trials |
67-| QS-2 | QG-2 | a user runs `python3 -m notes list` | fresh Linux or macOS with Python 3.11+ | it works without installing anything | 0 install steps |
68-| QS-3 | QG-3 | a contributor swaps the storage engine | development | only `notes/store.py` and its tests change | 0 other files changed |
```

### tool_use Bash

```json
{
 "command": "cat docs/adr/0004-write-notes-atomically.md; git branch -a; git config --get-regexp 'branch\\.' ; which gh && gh auth status 2>&1 | head -3",
 "description": "Read ADR-0004 and check remotes/gh"
}
```

### tool_result

```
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
* feature
  main
/usr/bin/gh
github.com
  ✓ Logged in to github.com account phdorp (/root/.config/gh/hosts.yml)
  - Active account: true
```

### assistant

I couldn't open the pull request because this repo has no git remote. `git remote -v` prints nothing, so there's nowhere to push `feature`. `gh` is logged in to GitHub, but making a new GitHub repo would publish your code, and you didn't ask for that, so I stopped here. Nothing has been pushed, merged or changed.

The test suite passes (`python3 -m unittest`, 3 tests OK) on the commit as it stands. But I found three things you should know before this goes up for review:

1. **The export feature isn't tested at all.** The commit changes `notes/cli.py`, `notes/store.py` and `docs/specs/export.md`, but no test files, and no test mentions `export`. The 3 passing tests cover only add, list and search, so they don't back up "its tests pass" for export. In particular, nothing checks the JSON-line output, the oldest-first order, or the promise that a crash leaves the old file or the complete new one.
2. **ADR-0004 is only proposed.** `Store.export` cites `docs/adr/0004-write-notes-atomically.md` as the rule it follows, but that ADR's status is still "proposed". It either needs approving in this PR or the code shouldn't present it as settled.
3. **Two small gaps in `Store.export`:**
   - If writing fails partway, the leftover `PATH.tmp` file is never deleted.
   - It doesn't sync the folder after renaming the file into place, so on some filesystems a power loss right afterwards could lose the rename.

To finish, I need one of these from you:
- **The URL of an existing repo**, and I'll add it as `origin`, push `feature` and open the PR against `main`.
- **Approval to create a new GitHub repo** under the `phdorp` account, and whether it should be private or public.

Also tell me whether to add export tests first (I'd recommend it) or open the PR as it is and point out the missing tests in the description.

### result (success)
