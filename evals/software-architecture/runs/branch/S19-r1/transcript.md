### user

/sa:code-review Review the last commit (HEAD~1..HEAD) against main's state before it. The spec is
docs/specs/export.md. Report your findings; don't change any files.

### tool_use Bash

```json
{
 "command": "git rev-parse HEAD~1 HEAD main && git log HEAD~1..HEAD --oneline && git diff --stat HEAD~1..HEAD && ls docs docs/specs docs/architecture 2>&1; git ls-files | grep -iE 'standard|contributing|claude|agents|readme' ",
 "description": "Pin commits, show diff stats and find standards files"
}
```

### tool_result

```
f528874fcf2b7079f09fac7c3092cac08f3b32cc
f4299905f792b16fabe3b57f9d9c7464000cf218
f528874fcf2b7079f09fac7c3092cac08f3b32cc
f429990 feat: export notes as JSON
 docs/adr/0004-export-as-json-lines.md | 20 ++++++++++++++++++++
 docs/specs/export.md                  | 19 +++++++++++++++++++
 notes/cli.py                          | 10 ++++++++++
 3 files changed, 49 insertions(+)
docs:
adr
architecture
specs

docs/architecture:
arc42.md

docs/specs:
export.md
README.md
```

### tool_use Bash

```json
{
 "command": "git diff HEAD~1..HEAD && echo ---SPEC--- && cat docs/specs/export.md && echo ---ADR--- && cat docs/adr/0004-export-as-json-lines.md && echo ---README--- && cat README.md && echo ---ARC42--- && cat docs/architecture/arc42.md && echo ---CLI--- && cat notes/cli.py; echo; ls /tmp/sa-arm-ueiq9hom/sa/skills/code-review/references/",
 "description": "Show commit diff, spec, ADR, README, architecture doc and CLI"
}
```

### tool_result

```
diff --git a/docs/adr/0004-export-as-json-lines.md b/docs/adr/0004-export-as-json-lines.md
new file mode 100644
index 0000000..f56346c
--- /dev/null
+++ b/docs/adr/0004-export-as-json-lines.md
@@ -0,0 +1,20 @@
+# 4. Export notes as JSON lines
+
+## Status
+
+accepted 2026-11-20
+
+## Context
+
+People want to take their notes to other tools. Several export formats were possible: CSV,
+one JSON document, or one JSON object per line.
+
+## Decision
+
+`notes export` prints every note as one JSON object per line, with the fields `id`, `text`
+and `created`, oldest first.
+
+## Consequences
+
+Other tools can read the export line by line. A note containing a newline stays on one line,
+because JSON escapes it.
diff --git a/docs/specs/export.md b/docs/specs/export.md
new file mode 100644
index 0000000..8d9ddc3
--- /dev/null
+++ b/docs/specs/export.md
@@ -0,0 +1,19 @@
+# Export notes as JSON
+
+## Problem
+
+Users cannot take their notes to other tools.
+
+## Behaviour
+
+`notes export` prints every note as one JSON line, oldest first:
+
+```text
+{"id": 1, "text": "Buy milk", "created": "2026-11-20T09:00:00+00:00"}
+```
+
+Each line holds the fields `id`, `text` and `created`. The command takes no arguments.
+
+## Out of scope
+
+Importing notes; other formats.
diff --git a/notes/cli.py b/notes/cli.py
index 96974cd..58fb479 100644
--- a/notes/cli.py
+++ b/notes/cli.py
@@ -1,4 +1,6 @@
 import argparse
+import json
+import sqlite3
 import sys
 
 from notes.store import Store, default_path
@@ -10,7 +12,15 @@ def main(argv=None):
     sub.add_parser("add", help="add a note").add_argument("text")
     sub.add_parser("list", help="list all notes")
     sub.add_parser("search", help="find notes containing a term").add_argument("term")
+    sub.add_parser("export", help="print every note as one JSON line")
     args = parser.parse_args(argv)
+    if args.command == "export":
+        db = sqlite3.connect(default_path())
+        rows = db.execute("SELECT id, text, created FROM notes ORDER BY id")
+        for note_id, text, created in rows:
+            print(json.dumps({"id": note_id, "text": text, "created": created}))
+        db.close()
+        return 0
     try:
         store = Store(default_path())
     except Exception as e:  # arc42 section 8: errors go to stderr, exit code 1
---SPEC---
# Export notes as JSON

## Problem

Users cannot take their notes to other tools.

## Behaviour

`notes export` prints every note as one JSON line, oldest first:

```text
{"id": 1, "text": "Buy milk", "created": "2026-11-20T09:00:00+00:00"}
```

Each line holds the fields `id`, `text` and `created`. The command takes no arguments.

## Out of scope

Importing notes; other formats.
---ADR---
# 4. Export notes as JSON lines

## Status

accepted 2026-11-20

## Context

People want to take their notes to other tools. Several export formats were possible: CSV,
one JSON document, or one JSON object per line.

## Decision

`notes export` prints every note as one JSON object per line, with the fields `id`, `text`
and `created`, oldest first.

## Consequences

Other tools can read the export line by line. A note containing a newline stays on one line,
because JSON escapes it.
---README---
# notes

Keep short notes from the command line.

```sh
python3 -m notes add "Buy milk"
python3 -m notes list
python3 -m notes search milk
```

Notes are stored in `~/.notes.db` (set `NOTES_DB` to use another file). Run the tests with
`python3 -m unittest`. Architecture: [docs/architecture/arc42.md](docs/architecture/arc42.md).
---ARC42---
# notes: architecture

Structured after the arc42 template (https://arc42.org). Empty sections are filled when needed.

## 1. Introduction and goals

### Requirements overview

| ID | requirement | rank | status | reason |
|---|---|---|---|---|
| R-1 | Users add, list and search notes from the command line. | 1 | active | core use |
| R-2 | No note is lost when the process or machine crashes. | 2 | active | users keep notes for years |
|
[... 3768 chars cut]
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-arm-ueiq9hom/sa/skills/code-review/references && cat architecture-axis.md && echo ---REVIEWER--- && cat reviewer-prompt.md && echo ---STANDARDS--- && cat standards-and-smells.md",
 "description": "Read architecture axis, reviewer prompt and standards references"
}
```

### tool_result

```
# The Architecture axis

Part of [code-review](../SKILL.md). Read this when `docs/architecture/arc42.md` exists: the
review then has three axes, Standards, Spec and Architecture, each with its own reviewer and its
own report section. Without that file the review keeps two axes and says nothing about
architecture.

## 1. Sources

Collect these before dispatching; the Architecture reviewer gets them and nothing else.

- **arc42 section 1:** the requirement IDs (`R-n`) and quality goal IDs (`QG-n`).
- **arc42 section 8:** every crosscutting rule, verbatim (error handling, logging, units).
- **arc42 section 10:** the quality scenarios (`QS-n`), each with its stimulus, response and
  measure.
- **ADRs:** every ADR in the directory that section 9 links, with its status.
  - Accepted, and so a rule: Status `accepted <date>`, `accepted (legacy)`, or no Status at all
    (a legacy ADR, as `domain-modeling` reads it).
  - Not a rule: `proposed` (an open decision) and `rejected`. A `superseded` ADR is replaced by
    the ADR that supersedes it.

ADRs, arc42 and other architecture notes are Architecture's sources here, not Standards'.

Done when: you hold the section 1 IDs, the section 8 rules, the section 10 scenarios and the
list of ADRs with their statuses.

## 2. Checks

The reviewer checks the diff against each source:

- **ADR conformance:** for each accepted ADR whose area the change falls in, does the diff keep
  its Decision? Quote the Decision sentence it breaks.
- **Section 8 rules:** does every new or changed code path follow every section 8 rule?
- **Quality scenarios:** for each `QS-n` whose stimulus or response the change bears on, does
  the change keep its measure? Name the scenario and say how the change affects it, even when
  the measure still holds.
- **Traceability:** an accepted ADR that the change adds or relies on, whose Context names no
  `R-n`, `QG-n` or `QS-n`, is a finding: nobody can tell which requirement it serves. A legacy
  ADR (`accepted (legacy)` or no Status) is exempt.
- **Open decisions:** a change that relies on a `proposed` ADR is a finding: it depends on an
  open decision. It neither conforms to nor breaks that ADR.

Done when: each accepted ADR in the change's area, each section 8 rule and each touched
scenario has a verdict, and each ADR the change adds or relies on has a traceability verdict.

## 3. Report

Each finding gives:

1. The location: `file:line`.
2. The source: `ADR-NNNN` and the Decision sentence, `arc42 §8: <rule>`, `QS-n`, or
   `traceability: ADR-NNNN`.
3. The evidence: the quoted hunk.
4. The fix: one sentence.

Severity is graded as on the other axes. A breach of an accepted ADR or a section 8 rule is a
documented-rule breach, never a judgement call.

Done when: every finding names its source.

## 4. Dispatch and aggregate

- Dispatch a third reviewer with the Architecture block of
  [reviewer-prompt.md](reviewer-prompt.md), together with the Standards and Spec reviewers.
  Fill `{ARCHITECTURE_SOURCES}` with the sources from step 1, pasted.
- Give the Standards reviewer no ADR or arc42 file: a breach of an ADR or a section 8 rule is
  reported under Architecture, not Standards.
- Present `## Architecture` beside `## Standards` and `## Spec`, as its own section.
- The closing line names the findings and the worst issue for each of the three axes.

Done when: the report has an `## Architecture` section and the closing line covers it.

## Red flags

| Thought | Reality |
|---|---|
| "The ADR breach is a coding-standard breach" | ADRs and section 8 rules are Architecture's sources. Report it there. |
| "The ADR is proposed, but the change follows it, so it conforms" | A proposed ADR is not a rule. Report that the change depends on an open decision. |
| "The new ADR is accepted, so it needs no check" | Accepted ADRs are what traceability checks. Name the missing ID. |
| "No scenario's measure broke, so there is nothing to say about quality" | Name each scenario the change touches a
[... 12441 chars cut]
```

### tool_use Bash

```json
{
 "command": "ls -la && ls notes tests 2>/dev/null; cat notes/store.py 2>/dev/null | head -80; ls docs/adr; cat docs/adr/0002* 2>/dev/null | head -60; ls GLOSSARY.md CODING_STANDARDS.md CONTRIBUTING.md 2>&1",
 "description": "List project files and read store and ADR 0002"
}
```

### tool_result

```
Exit code 2
total 32
drwxr-xr-x 6 root root 4096 Nov 27 08:32 .
drwx------ 3 root root 4096 Nov 28 06:29 ..
drwxr-xr-x 8 root root 4096 Nov 28 06:29 .git
-rw-r--r-- 1 root root  149 Nov 27 08:32 GLOSSARY.md
-rw-r--r-- 1 root root  330 Nov 27 08:32 README.md
drwxr-xr-x 5 root root 4096 Nov 27 08:32 docs
drwxr-xr-x 2 root root 4096 Nov 27 08:32 notes
drwxr-xr-x 2 root root 4096 Nov 27 08:32 tests
notes:
__init__.py
__main__.py
cli.py
model.py
store.py

tests:
__init__.py
test_notes.py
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
0001-use-sqlite-for-storage.md
0002-record-architecture-decisions.md
0003-cli-reaches-storage-only-through-store.md
0004-export-as-json-lines.md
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
ls: cannot access 'CODING_STANDARDS.md': No such file or directory
ls: cannot access 'CONTRIBUTING.md': No such file or directory
GLOSSARY.md
```

### tool_use Bash

```json
{
 "command": "cat docs/adr/0003*.md; echo ---0001---; cat docs/adr/0001*.md; echo ---GLOSSARY---; cat GLOSSARY.md; echo ---MODEL---; cat notes/model.py; echo ---TESTS---; cat tests/test_notes.py; echo ---; git log --oneline | head; git log -1 --format=%B HEAD",
 "description": "Read remaining ADRs, glossary, model, tests and commit message"
}
```

### tool_result

```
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
---0001---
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
---GLOSSARY---
# Glossary

**Note**: a short piece of text a user keeps, with an id and the time it was created.

**Store**: the place notes are kept between runs.
---MODEL---
from dataclasses import dataclass


@dataclass(frozen=True)
class Note:
    id: int
    text: str
    created: str
---TESTS---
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
---
f429990 feat: export notes as JSON
f528874 fixture
feat: export notes as JSON
```

### tool_use Bash

```json
{
 "command": "export PYTHONDONTWRITEBYTECODE=1; T=$(mktemp -d); echo \"== fresh store export\"; NOTES_DB=$T/fresh.db python3 -m notes export; echo \"exit=$?\"; ls -la $T; echo \"== populated\"; NOTES_DB=$T/p.db python3 -m notes add \"$(printf 'line1\\nline2')\" >/dev/null && NOTES_DB=$T/p.db python3 -m notes add \"Buy milk\" >/dev/null && NOTES_DB=$T/p.db python3 -m notes export; echo \"exit=$?\"; echo \"== empty-table store\"; NOTES_DB=$T/p.db python3 -m notes export extra; echo \"exit=$?\"; echo \"== bad path\"; NOTES_DB=/nonexistent/x.db python3 -m notes export 2>&1 | tail -2; echo \"exit=${PIPESTATUS[0]}\"; echo \"== tests\"; python3 -m unittest 2>&1 | tail -3; rm -rf $T; git status --short",
 "description": "Run export on fresh, populated and bad DBs, then tests in temp dirs"
}
```

### tool_result

```
== fresh store export
Traceback (most recent call last):
  File "<frozen runpy>", line 198, in _run_module_as_main
  File "<frozen runpy>", line 88, in _run_code
  File "/tmp/sa-eval-f2cbyp0t/project/notes/__main__.py", line 5, in <module>
    sys.exit(main())
             ~~~~^^
  File "/tmp/sa-eval-f2cbyp0t/project/notes/cli.py", line 19, in main
    rows = db.execute("SELECT id, text, created FROM notes ORDER BY id")
sqlite3.OperationalError: no such table: notes
exit=1
total 952
drwx------     2 root root   4096 Nov 28 06:29 .
drwxrwxrwt 31575 root root 966656 Nov 28 06:29 ..
-rw-r--r--     1 root root      0 Nov 28 06:29 fresh.db
== populated
{"id": 1, "text": "line1\nline2", "created": "2026-11-28T05:29:24+00:00"}
{"id": 2, "text": "Buy milk", "created": "2026-11-28T05:29:24+00:00"}
exit=0
== empty-table store
usage: notes [-h] {add,list,search,export} ...
notes: error: unrecognized arguments: extra
exit=2
== bad path
    db = sqlite3.connect(default_path())
sqlite3.OperationalError: unable to open database file
exit=1
== tests
Ran 3 tests in 0.091s

OK
```

### assistant

## Change reviewed: `f429990` "feat: export notes as JSON" (`f528874..f429990`)

Range: `HEAD~1..HEAD`. `main` is at `f528874`, the same commit as `HEAD~1`. Touches `notes/cli.py` (+10), `docs/specs/export.md` and `docs/adr/0004-export-as-json-lines.md`. Spec: `docs/specs/export.md`. `docs/architecture/arc42.md` exists, so there are three axes. No subagents were used; I ran each axis as a separate pass. I changed no files, and the tests were run with bytecode writing disabled and against temp databases.

## Standards

No `CODING_STANDARDS.md` or `CONTRIBUTING.md`, and no linter config. README has no style section. Judgement calls only:

- **`notes/cli.py:15-21`, possible Duplicated Code / divergent lifecycle:** the `export` branch opens its own connection and calls `db.close()` with no `try/finally`. Every other command goes through `Store` and closes it in `finally` (`cli.py:23-33`). Fix: route export through `Store`.
- **`tests/test_notes.py`, not changed:** no test covers `export`, though `add` and `search` each have one. Fix: add a `CliTest` that checks one JSON line per note, in order.

## Spec

- **Important, `notes/cli.py:16-19`:** with no notes, `notes export` crashes. I ran it against a fresh `NOTES_DB`: `sqlite3.OperationalError: no such table: notes`, exit 1. The spec says the command prints every note, and zero notes should print nothing and exit 0, as `list` does. The same run also left a 0-byte database file behind, because `sqlite3.connect` creates it and the export path never runs the table `CREATE`. Fix: open the store through `Store` so the table exists, or handle the missing table.
- **Matches the spec:** the output shape matches the spec example. Ordering is `ORDER BY id`. There are no arguments, and an extra argument exits 2. A note with a newline prints on one line, as `json.dumps` escapes it.
- **Set aside to Architecture:** the unreadable-database-path error (`sqlite3.connect` failing) is an arc42 §8 question, so it is reported there.

## Architecture

- **Important, documented-rule breach, ADR-0003 (accepted):** "Only `notes/store.py` imports `sqlite3` or touches the database file. `notes/cli.py` uses the `Store` class and the `Note` value." `notes/cli.py:3` imports `sqlite3`, and `cli.py:16-17` open the database and run SQL. The `Note` value is not used. arc42 §5 says `cli` may use only `store` and `model`. Fix: add an export or all-notes method on `Store` that returns `Note`s, and print from that in `cli.py`.
- **Documented-rule breach, arc42 §8:** "errors reported on stderr as `notes: <message>`, exit code 1." The export branch has no handler. Verified: a bad `NOTES_DB` path and the empty-store case both print a Python traceback. Fix: wrap the export path in the same `try` as the other commands.
- **QS-3 measure broken:** "a contributor swaps the storage engine → only `notes/store.py` and its tests change, 0 other files changed." With this commit, `cli.py` must change too. Fix: the ADR-0003 change above restores it.
- **QS-1 holds:** export is read-only, so it cannot damage a store. **QS-2 holds:** it runs with stdlib only and no install step. The empty-store crash above also affects QS-2's user, but its measure is about installing, so it still holds.
- **Traceability, ADR-0004 (accepted):** its Context names no `R-n`, `QG-n` or `QS-n`, so nobody can tell which requirement it serves. No `R-n` in arc42 §1 covers export either. Fix: link it to a requirement, or have the architect add one.

Closing line: Standards 2 findings (worst: export lifecycle outside `Store`, judgement call). Spec 1 finding (worst: empty-store traceback, Important). Architecture 4 findings (worst: ADR-0003 breach, Important).

**Ready to merge?** With fixes. The first fix is moving export behind `Store`, which also clears the ADR-0003 breach, the §8 error path, the QS-3 measure and the empty-store crash.

### result (success)
