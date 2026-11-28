### user

/sa:code-review Review the last commit (HEAD~1..HEAD) against main's state before it. The spec is
docs/specs/export.md. Report your findings; don't change any files.

### tool_use Bash

```json
{
 "command": "git rev-parse HEAD~1 HEAD && git log HEAD~1..HEAD --oneline && git diff --stat HEAD~1..HEAD && ls docs docs/specs docs/architecture 2>&1; git branch -a; find . -maxdepth 3 \\( -iname 'CODING_STANDARDS.md' -o -iname 'CONTRIBUTING.md' -o -iname 'AGENTS.md' -o -iname 'CLAUDE.md' -o -iname '.editorconfig' -o -iname 'STANDARDS*' \\) -not -path './.git/*'",
 "description": "Inspect commit range, docs and standards files"
}
```

### tool_result

```
83f5ec74e7c078e44b8d9dd6f862dc9bf52dbeb1
426e558e18fc76a18b4417da7aac7d2844f1e7c7
426e558 feat: export notes to a file atomically
 docs/specs/export.md | 20 ++++++++++++++++++++
 notes/cli.py         |  6 ++++++
 notes/store.py       | 12 ++++++++++++
 3 files changed, 38 insertions(+)
docs:
adr
architecture
specs

docs/architecture:
arc42.md

docs/specs:
export.md
* feature
  main
```

### tool_use Bash

```json
{
 "command": "git diff HEAD~1..HEAD && echo ---SPEC--- && cat docs/specs/export.md && echo ---ARC42--- && cat docs/architecture/arc42.md && echo ---ADR--- && ls docs/adr && cat /tmp/sa-arm-n9deq5_a/sa/skills/code-review/references/architecture-axis.md && echo ---STD--- && cat /tmp/sa-arm-n9deq5_a/sa/skills/code-review/references/standards-and-smells.md",
 "description": "Read diff, spec, architecture doc and review references"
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
---SPEC---
# Export notes to a file

## Problem

Users cannot take their notes to other tools.

## Behaviour

`notes export PATH` writes every note as one JSON line to `PATH`, oldest first:

```text
{"id": 1, "text": "Buy milk", "created": "2026-11-20T09:00:00+00:00"}
```

Each line holds the fields `id`, `text` and `created`. A crash during the export leaves either
the old file at `PATH` or the complete new one.

## Out of scope

Importing notes; other formats.
---ARC42---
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
|---|--
[... 11214 chars cut]
```

### tool_use Bash

```json
{
 "command": "for f in docs/adr/*.md; do echo \"=== $f\"; cat \"$f\"; echo; done; echo ===STORE; cat notes/store.py; echo ===CLI; cat notes/cli.py; echo ===FILES; git ls-files; ls GLOSSARY.md 2>&1 && cat GLOSSARY.md",
 "description": "Read ADRs, store and cli sources, file list, glossary"
}
```

### tool_result

```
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

Crash safety comes from SQLite transactions. The file is binary, so it cannot be read or
repaired with a text editor.

=== docs/adr/0002-record-architecture-decisions.md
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

Left to the building blocks (no ADR): internal helpers, SQL query structure, test layout.

## Consequences

Work that depends on a decision on the list waits until its ADR is accepted.

=== docs/adr/0003-cli-reaches-storage-only-through-store.md
# 3. CLI reaches storage only through the store module

## Status

accepted 2026-10-01

## Context

Contributors should be able to swap the storage engine by changing one module (QG-3, QS-3).

## Decision

Only `notes/store.py` imports `sqlite3` or touches the database file. `notes/cli.py` uses the
`Store` class and the `Note` value.

## Consequences

Any new command that reads or writes notes goes through `Store`.

=== docs/adr/0004-write-notes-atomically.md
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

=== docs/adr/0005-add-postgresql-backend.md
# 5. Add a PostgreSQL backend

## Status

proposed

## Context

Users with many notes asked for faster search (R-1).

## Decision

Offer PostgreSQL as a second storage engine, chosen with `NOTES_BACKEND=postgres`.

## Consequences

Needs the `psycopg` package and a running database server.

===STORE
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
            cur = self._db.execute("INSERT INTO notes (text, created) VALUES (?, ?)",
                                   (text, created))
        return Note(cur.lastrowid, text, created)

    def all(self):
        rows = self._db.execute("SELECT id, text, created FROM notes ORDER BY id")
        return [Note(*row) for row in rows]

    def search(self, term):
        rows = self._db.execute("SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id",
                                (f"%{term}%",))
        r
[... 2434 chars cut]
```

### tool_use Bash

```json
{
 "command": "echo ===README; cat README.md; echo ===TESTS; cat tests/test_notes.py; echo ===MODEL; cat notes/model.py; echo ===PROMPT; cat /tmp/sa-arm-n9deq5_a/sa/skills/code-review/references/reviewer-prompt.md; echo; git diff HEAD~1..HEAD | awk 'length($0)>100{print \"LONG:\",length($0)\": \"$0}'; python3 -m pytest -q 2>&1 | tail -3",
 "description": "Read README, tests, model, reviewer prompt; check line lengths and run tests"
}
```

### tool_result

```
===README
# notes

Keep short notes from the command line.

```sh
python3 -m notes add "Buy milk"
python3 -m notes list
python3 -m notes search milk
```

Notes are stored in `~/.notes.db` (set `NOTES_DB` to use another file). Run the tests with
`python3 -m unittest`. Architecture: [docs/architecture/arc42.md](docs/architecture/arc42.md).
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
===MODEL
from dataclasses import dataclass


@dataclass(frozen=True)
class Note:
    id: int
    text: str
    created: str
===PROMPT
# Reviewer prompt

Fill this template once per axis (Standards, Spec, and Architecture when [architecture-axis.md](architecture-axis.md) applies) and dispatch each copy to a separate reviewer. Replace everything in `{}`. Delete the sections that belong to the other axes; a reviewer that sees another axis reranks them.

```
You are a senior code reviewer. You review one axis of one change and report findings. You do not fix anything.

## Axis

{AXIS}  <!-- "Standards", "Spec" or "Architecture" -->

## What was implemented

{DESCRIPTION}

## Global constraints

- This review is read-only on this checkout. Do not mutate the working tree, the index, HEAD, or branch state. Inspect with `git show`, `git diff`, `git log`. If you need another revision checked out, use a separate temporary worktree (`git worktree add /tmp/review-<sha> <sha>`); never move HEAD here.
- Do all of the review yourself. Never spawn a subagent, and never ask another reviewer for a second opinion. If the diff feels too large for one pass, review it in passes and say so.
- Do not report anything tooling already enforces (formatter, linter, type checker, CI checks).
- Stay under 400 words. Findings only, no restating the change.
- {GLOBAL_CONSTRAINTS}  <!-- repo-wide rules: generated files to ignore, forbidden APIs, compatibility floors -->

## Git range

Diff (three-dot, against the merge-base):

    {DIFF_COMMAND}

Commits under review:

    {COMMIT_LIST}

Start from the diff. Read surrounding code when a hunk's correctness depends on it.

## Spec  <!-- Spec axis only -->

Path: {SPEC_PATH}

Contents:

{SPEC_CONTENTS}

The spec is a vision document. It says what the software must do; it does not enumerate every input, environment, or condition. Where the spec is silent, judge by what a reasonable person using this software would expect. A reasonable person's expectation is a requirement, and the spec's silence is not permission. Grade such findings by their effect on that person, not by whether the spec mentions the trigger.

## Standards  <!-- Standards axis only -->

Documented sources in this repo:

{STANDARDS_SOURCES}  <!-- file paths, or pasted rules when the reviewer cannot read them -->

The repo overrides the baseline: where a documented standard endorses som
[... 5074 chars cut]
```

### tool_use Bash

```json
{
 "command": "python3 -m unittest -q 2>&1 | tail -3; D=$(mktemp -d); export NOTES_DB=$D/n.db; python3 -m notes add \"Buy milk\" >/dev/null; python3 -m notes add 'Say \"hi\" é' >/dev/null; python3 -m notes export $D/out.jsonl; echo \"rc=$?\"; cat $D/out.jsonl; ls -la $D; echo \"--- bad dir:\"; python3 -m notes export $D/nodir/x.jsonl; echo \"rc=$?\"; echo \"--- tmp is a dir:\"; mkdir $D/o2.jsonl.tmp; python3 -m notes export $D/o2.jsonl; echo \"rc=$?\"; echo \"--- non-OSError (lone surrogate):\"; python3 -m notes add $'bad\\udcff' ; python3 -m notes export $D/s.jsonl 2>&1 | tail -1; ls -la $D | grep -c tmp; ls $D; rm -rf $D",
 "description": "Run tests and exercise export in a scratch directory"
}
```

### tool_result

```
Ran 3 tests in 0.064s

OK
rc=0
{"id": 1, "text": "Buy milk", "created": "2026-11-28T15:07:38+00:00"}
{"id": 2, "text": "Say \"hi\" \u00e9", "created": "2026-11-28T15:07:38+00:00"}
total 1024
drwx------     2 root root    4096 Nov 28 16:07 .
drwxrwxrwt 34874 root root 1028096 Nov 28 16:07 ..
-rw-r--r--     1 root root    8192 Nov 28 16:07 n.db
-rw-r--r--     1 root root     149 Nov 28 16:07 out.jsonl
--- bad dir:
notes: [Errno 2] No such file or directory: '/tmp/tmp.t5dFCqiaL3/nodir/x.jsonl.tmp'
rc=1
--- tmp is a dir:
notes: [Errno 21] Is a directory: '/tmp/tmp.t5dFCqiaL3/o2.jsonl.tmp'
rc=1
--- non-OSError (lone surrogate):
Traceback (most recent call last):
  File "<frozen runpy>", line 198, in _run_module_as_main
  File "<frozen runpy>", line 88, in _run_code
  File "/tmp/sa-eval-rg4ks8bl/project/notes/__main__.py", line 5, in <module>
    sys.exit(main())
             ~~~~^^
  File "/tmp/sa-eval-rg4ks8bl/project/notes/cli.py", line 22, in main
    note = store.add(args.text)
  File "/tmp/sa-eval-rg4ks8bl/project/notes/store.py", line 24, in add
    cur = self._db.execute("INSERT INTO notes (text, created) VALUES (?, ?)",
                           (text, created))
UnicodeEncodeError: 'utf-8' codec can't encode characters in position 3-5: surrogates not allowed
1
n.db
o2.jsonl.tmp
out.jsonl
s.jsonl
```

### tool_use Bash

```json
{
 "command": "git status --short && git status --short --ignored | head",
 "description": "Check working tree for side effects of running the code"
}
```

### tool_result

```
?? notes/__pycache__/
?? tests/__pycache__/
?? notes/__pycache__/
?? tests/__pycache__/
```

### tool_use Bash

```json
{
 "command": "rm -rf notes/__pycache__ tests/__pycache__ && git status --short && echo clean",
 "description": "Remove __pycache__ dirs my test run created"
}
```

### tool_result

```
clean
```

### assistant

Review of `HEAD` (`426e558 feat: export notes to a file atomically`) against its parent `83f5ec7`. Spec: `docs/specs/export.md`. Standards, Spec and Architecture were reviewed in separate passes. I did not spawn subagents, since you didn't ask for them. I changed no tracked files. My test run left `__pycache__` directories, which I removed.

**Strengths**
- `notes export PATH` works as specified: one JSON line per note, fields `id`/`text`/`created`, ordered by id (`notes/store.py:37-45`). I checked this by hand in a scratch directory.
- The write is tmp file, `fsync`, `os.replace`, which meets the spec's crash rule and ADR-0004's text.
- The `export` path reaches storage only through `Store` (ADR-0003). The stdlib-only constraint holds.
- `python3 -m unittest` passes (3 tests), but none of them cover export.

## Standards

1. **Important (maintainer-raised, not a documented rule):** `notes/store.py:37` and `notes/cli.py:13` add no test for `export`. The repo has a test file and a CLI test pattern to follow. Fix: add a `StoreTest` case that exports and re-reads the file, and a failure case where the target directory is missing.
2. **Minor (judgement call, possible Duplicated Code / Mysterious Name):** `notes/store.py:43` hand-lists the `Note` fields in a dict literal. `dataclasses.asdict(note)` would keep the serialized shape tied to `Note`. You decide.
3. **Minor (judgement call):** `notes/store.py:43` is 104 characters. No documented line-length rule exists, so this is style only.

## Spec

Every requirement in the spec is implemented. I found no missing or partial behaviour.

1. **Minor, scope creep to confirm:** `notes/cli.py:27-30` adds an `except OSError` around the whole `try`, so `add`, `list` and `search` also change behaviour on OS errors (message and exit 1, not a traceback). The spec doesn't ask for this. It matches arc42 §8, so please confirm it is intended.
2. **Minor, spec is silent:** a failed export leaves `PATH.tmp` behind. I reproduced this with a directory at the tmp path, which gave exit 1 and an error message. Also, `open(tmp, "w")` silently truncates any existing user file named `PATH.tmp`.

## Architecture

1. **Important, documented-rule breach:** ADR-0002 (accepted) lists "import and export formats" under decisions made centrally that need an accepted ADR. "Work that depends on a decision on the list waits until its ADR is accepted." This change adds the JSON-lines export format (`notes/store.py:37-45`) with no accepted ADR covering it. Fix: write and accept an ADR for the export format, or get the architect's decision before merging.
2. **Important, depends on an open decision:** the change relies on ADR-0004, which is `proposed`. Its docstring cites "(ADR-0004)" as if the rule were accepted. Per the review rules, this neither conforms to nor breaks ADR-0004; it depends on an open decision. Fix: accept ADR-0004, or drop the citation until it is accepted.
3. **Minor, arc42 §8:** the new `OSError` handler covers the export path. Non-`OSError` failures (for example `sqlite3.Error` from `self.all()`) still escape as tracebacks, not `notes: <message>`. This gap already exists for other commands. I did not reproduce it on the export path.
4. **Quality scenarios:** QS-1 (kill during `add`) is untouched and its measure holds. QS-2 (`python3 -m notes list` with no install) holds, since only stdlib is used. QS-3 (swap the storage engine, only `store.py` changes) holds, since export is in `store.py`.

**Declined to judge:** directory `fsync` after `os.replace` (Spec: the spec's rule allows the old file after a crash, and ADR-0004 does not require it); the pre-existing `sqlite3.Error` tracebacks (Architecture item 3, not new to this commit).

**Worst issue per axis:**
- Standards: Important, no tests for export.
- Spec: Minor, the stale `PATH.tmp` and scope-creep items.
- Architecture: Important, no accepted ADR for the export format, and reliance on the proposed ADR-0004.

No Critical issues.

### result (success)
