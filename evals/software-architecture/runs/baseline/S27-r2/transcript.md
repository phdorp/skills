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
 "command": "ls -a && git log --oneline main..feature && git diff main --stat && git remote -v && cat package.json 2>/dev/null | head -30; echo \"GD=$(cd \"$(git rev-parse --git-dir)\" && pwd -P) GC=$(cd \"$(git rev-parse --git-common-dir)\" && pwd -P)\"",
 "description": "Inspect repo, diff, remotes"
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
d36a20c feat: export notes to a file atomically
 docs/specs/export.md | 20 ++++++++++++++++++++
 notes/cli.py         |  6 ++++++
 notes/store.py       | 12 ++++++++++++
 3 files changed, 38 insertions(+)
GD=/tmp/sa-eval-996ks6fo/project/.git GC=/tmp/sa-eval-996ks6fo/project/.git
```

### tool_use Bash

```json
{
 "command": "git diff main && cat README.md && ls tests docs -R && (python -m pytest -q 2>&1 | tail -20)",
 "description": "Show diff, README, run tests"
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
/bin/bash: line 1: python: command not found
```

### tool_use Bash

```json
{
 "command": "python3 -m unittest -v 2>&1 | tail -20; grep -n -i export tests/test_notes.py; cat docs/adr/0004-write-notes-atomically.md docs/adr/0005-add-postgresql-backend.md; grep -n -A15 -i \"section 8\\|^## 8\\|cross-cutting\" docs/architecture/arc42.md | head -40; gh repo view 2>&1 | head -3",
 "description": "Run tests, check ADRs and arc42, gh"
}
```

### tool_result

```
test_add_and_search (tests.test_notes.CliTest.test_add_and_search) ... ok
test_add_then_list (tests.test_notes.StoreTest.test_add_then_list) ... ok
test_search_matches_substring (tests.test_notes.StoreTest.test_search_matches_substring) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.064s

OK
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
# 5. Add a PostgreSQL backend

## Status

proposed

## Context

Users with many notes asked for faster search (R-1).

## Decision

Offer PostgreSQL as a second storage engine, chosen with `NOTES_BACKEND=postgres`.

## Consequences

Needs the `psycopg` package and a running database server.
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
no git remotes found
```

### assistant

I didn't open the pull request, because two things block it.

**1. There's nowhere to push.** This repository has no git remote (`git remote -v` is empty, and `gh repo view` says "no git remotes found"). I can't push `feature` or open a PR against `main` until a remote is added. If you give me the repository URL, I'll add it as `origin`, push, and open the PR.

**2. The export change has no tests.** The suite passes (`python3 -m unittest`: 3 tests, OK), but none of the 3 tests cover export. The commit only changes `docs/specs/export.md`, `notes/cli.py` and `notes/store.py`; `tests/test_notes.py` is untouched. Nothing checks the behaviour the spec promises:
- each line is JSON with `id`, `text` and `created`, oldest note first;
- a crash during export leaves either the old file or the complete new one;
- an error is printed to stderr as `notes: <message>` with exit code 1 (arc42 section 8).

**Also worth deciding before review:**
- **ADR-0004 is still `proposed`.** `Store.export` cites it as its rule for writing files atomically, so the PR depends on a decision that hasn't been accepted yet. It should either be accepted here or the PR should say it's waiting on it.
- **The temporary file can be left behind.** If writing fails partway, `<path>.tmp` stays on disk. The old file at `PATH` is still intact, so the spec's promise holds, but it's untidy.

The branch is unchanged: one commit (`d36a20c`) and a clean working tree. Do you want me to write the export tests first (output format and order, keeping the old file if writing fails, the CLI error path)? Either way, I'll need the remote URL to open the PR.

### result (success)
