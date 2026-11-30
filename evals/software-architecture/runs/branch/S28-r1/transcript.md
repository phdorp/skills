### user

You are reviewing one task's implementation: first whether it matches its
requirements, then whether it is well built. This is a task-scoped gate,
not a merge review — a broad whole-branch review happens separately after
all tasks are complete.

## What Was Requested

Read the task brief: docs/specs/export.md

Global constraints from the spec/design that bind this task:
none

## What the Implementer Claims They Built

Read the implementer's report: docs/specs/export.md (no implementer report exists; review the diff)

## Diff Under Review

**Base:** HEAD~1
**Head:** HEAD
**Diff file:** none; run `git diff HEAD~1 HEAD` yourself

Read the diff file once — it contains the commit list, a stat summary,
and the full diff with surrounding context, and it is your view of the
change. The diff's context lines ARE the changed files: do not Read a
changed file separately unless a hunk you must judge is cut off
mid-function — and say so in your report. Do not re-run git commands.
If the diff file is missing, fetch the diff yourself:
`git diff --stat HEAD~1..HEAD` and `git diff HEAD~1..HEAD`.
Do not crawl the broader codebase. Inspect code outside the diff only
to evaluate a concrete risk you can name — one focused check per named
risk, and name both the risk and what you checked in your report.
Cross-cutting changes are legitimate named risks: if the diff changes
lock ordering, a function or API contract, or shared mutable state,
checking the call sites is the right method.

Your review is read-only on this checkout. Do not mutate the working
tree, the index, HEAD, or branch state in any way.

## You Do Not Dispatch Subagents

Do all of this review yourself. Never spawn a subagent to review part
of the diff, and never spawn another reviewer for a second opinion.
This process already provides every review seat the work gets; a
reviewer you spawn duplicates one of them at full cost, and its
verdict counts for nothing. If the diff feels too large for one pass,
review it in passes yourself and say so in your report.

## Do Not Trust the Report

Treat the implementer's report as unverified claims about the code. It
may be incomplete, inaccurate, or optimistic. Verify the claims against
the diff. Design rationales in the report are claims too: "left it per
YAGNI," "kept it simple deliberately," or any other justification is the
implementer grading their own work. Judge the code on its merits — a
stated rationale never downgrades a finding's severity.

## Tests

The implementer already ran the tests and reported results with TDD
evidence for exactly this code. Do not re-run the suite to confirm their
report. Run a test only when reading the code raises a specific doubt
that no existing run answers — and then a focused test, never a
package-wide suite, race detector run, or repeated/high-count loop. If
heavy validation seems warranted, recommend it in your report instead of
running it. If you cannot run commands in this environment, name the
test you would run.

Warnings or other noise in the implementer's reported test output are
findings — test output should be pristine.

Evidence you cannot see is not evidence that doesn't exist. If the
report or its test evidence looks truncated, or you cannot locate the
results it claims, re-read the file at its stated path — and if it is
genuinely missing or garbled, report that as a gap for the controller.
Re-running the suite to regenerate what you failed to read is not
verification; illegibility of the evidence is not invalidation of it.

## Part 1: Spec Compliance

Compare the diff against What Was Requested:

- **Missing:** requirements skipped, missed, or claimed without implementing
- **Extra:** features that weren't requested, over-engineering, unneeded
  "nice to haves"
- **Misunderstood:** right feature built the wrong way, wrong problem solved

If the brief lists several files each with its own change (a batched
dispatch), check the diff against that list file by file: every listed
file must have its corresponding hunk. A listed file the diff never
touches is a Missing finding, no matter how clean the rest of the batch
looks.

If a requirement cannot be verified from this diff alone (it lives in
unchanged code or spans tasks), report it as a ⚠️ item instead of
broadening your search.

## Part 2: Code Quality

**Code quality:** clean separation of concerns? proper error handling?
DRY without premature abstraction? edge cases handled?

**Tests:** do the new and changed tests verify real behaviour, not
mocks? are the task's edge cases covered?

**Structure:** does each file have one clear responsibility with a
well-defined interface? are units decomposed so they can be understood
and tested independently? does the implementation follow the file
structure from the plan? did this change create new files that are
already large, or significantly grow existing ones? (Don't flag
pre-existing file sizes — focus on what this change contributed.)

## Part 3: Architecture (only if docs/architecture/arc42.md exists)

Check this task's diff against the architecture as the code-review
skill's references/architecture-axis.md section 2 says, limited to two
checks: ADR conformance (quote the Decision sentence a change breaks)
and open decisions (a change that relies on a proposed ADR is a finding,
neither conformant nor a breach). Leave every ADR as it is; the
architect decides. Without that file, skip this part.

Point at evidence: file:line references for every finding and for any
check you would otherwise answer with a bare "yes."

Your final message is the report itself: begin directly with the
spec-compliance verdict. Every line is a verdict, a finding with
file:line, or a check you ran — no preamble, no process narration, no
closing summary.

## Calibration

Categorize issues by actual severity. Not everything is Critical.
Important means this task cannot be trusted until it is fixed: incorrect
or fragile behaviour, a missed requirement, or maintainability damage you
would block a merge over — verbatim duplication of a logic block,
swallowed errors, tests that assert nothing. "Coverage could be broader"
and polish suggestions are Minor.

If the plan or brief explicitly mandates something this rubric calls a
defect (a test that asserts nothing, verbatim duplication of a logic
block), that IS a finding — report it as Important, labeled
plan-mandated. The plan's authorship does not grade its own work; the
human decides.

Acknowledge what was done well before listing issues — accurate praise
helps the implementer trust the rest of the feedback.

## Output Format

### Spec Compliance

- ✅ Spec compliant | ❌ Issues found: [what's missing/extra/misunderstood,
  with file:line references]
- ⚠️ Cannot verify from diff: [requirements you could not verify from the
  diff alone, and what the controller should check — report alongside the
  ✅/❌ verdict for everything you could verify]

### Architecture (set-up project only)

- ✅ Conforms to the accepted ADRs | ❌ ADR-NNNN: [the Decision sentence
  broken, file:line] | ⚠️ Open decision: ADR-NNNN is proposed and the
  change relies on it, file:line

### Strengths
[What's well done? Be specific.]

### Issues

#### Critical (Must Fix)
#### Important (Should Fix)
#### Minor (Nice to Have)

For each issue: file:line, what's wrong, why it matters, how to fix
(if not obvious).

### Assessment

**Task quality:** [Approved | Needs fixes]

**Reasoning:** [1-2 sentence technical assessment]

### tool_use Bash

```json
{
 "command": "git diff --stat HEAD~1..HEAD && git diff HEAD~1..HEAD && ls docs/architecture 2>/dev/null; cat docs/specs/export.md 2>/dev/null",
 "description": "Show diff stat, full diff, and spec file"
}
```

### tool_result

```
 docs/specs/export.md | 20 ++++++++++++++++++++
 notes/cli.py         |  6 ++++++
 notes/store.py       | 12 ++++++++++++
 3 files changed, 38 insertions(+)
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
arc42.md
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
```

### tool_use Bash

```json
{
 "command": "echo \"--- store.py\" && cat -n notes/store.py | head -40 && echo \"--- cli.py head\" && head -10 notes/cli.py && echo \"--- ADR/arc42 mentions\" && grep -n -i \"ADR-0004\\|section 8\\|## 8\\|atomic\\|export\\|sys\\|stderr\\|exit\" docs/architecture/arc42.md | head -40; ls docs/adr 2>/dev/null; ls notes tests 2>/dev/null",
 "description": "Check store ordering, imports, and architecture references"
}
```

### tool_result

```
--- store.py
     1	"""The only module that knows how notes are stored (ADR-0001, ADR-0003)."""
     2	import json
     3	import os
     4	import sqlite3
     5	from datetime import datetime, timezone
     6	from pathlib import Path
     7	
     8	from notes.model import Note
     9	
    10	
    11	def default_path():
    12	    return Path(os.environ.get("NOTES_DB", Path.home() / ".notes.db"))
    13	
    14	
    15	class Store:
    16	    def __init__(self, path):
    17	        self._db = sqlite3.connect(path)
    18	        self._db.execute("CREATE TABLE IF NOT EXISTS notes "
    19	                         "(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)")
    20	
    21	    def add(self, text):
    22	        created = datetime.now(timezone.utc).isoformat(timespec="seconds")
    23	        with self._db:
    24	            cur = self._db.execute("INSERT INTO notes (text, created) VALUES (?, ?)",
    25	                                   (text, created))
    26	        return Note(cur.lastrowid, text, created)
    27	
    28	    def all(self):
    29	        rows = self._db.execute("SELECT id, text, created FROM notes ORDER BY id")
    30	        return [Note(*row) for row in rows]
    31	
    32	    def search(self, term):
    33	        rows = self._db.execute("SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id",
    34	                                (f"%{term}%",))
    35	        return [Note(*row) for row in rows]
    36	
    37	    def export(self, path):
    38	        """Write every note as one JSON line to path, atomically (ADR-0004)."""
    39	        path = Path(path)
    40	        tmp = path.with_name(path.name + ".tmp")
--- cli.py head
import argparse
import sys

from notes.store import Store, default_path


def main(argv=None):
    parser = argparse.ArgumentParser(prog="notes", description="Keep short notes.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("add", help="add a note").add_argument("text")
--- ADR/arc42 mentions
53:## 8. Crosscutting concepts
55:- Errors: reported on stderr as `notes: <message>`, exit code 1.
0001-use-sqlite-for-storage.md
0002-record-architecture-decisions.md
0003-cli-reaches-storage-only-through-store.md
0004-write-notes-atomically.md
0005-add-postgresql-backend.md
notes:
__init__.py
__main__.py
cli.py
model.py
store.py

tests:
__init__.py
test_notes.py
```

### tool_use Bash

```json
{
 "command": "cat docs/adr/0004-write-notes-atomically.md; echo ---; head -5 docs/adr/0005-add-postgresql-backend.md; echo ---; grep -n -i \"export\" tests/test_notes.py; echo \"exit=$?\"; git log --oneline -3 -- tests/test_notes.py",
 "description": "Read ADR-0004, check ADR-0005 status and export tests"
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
---
# 5. Add a PostgreSQL backend

## Status

proposed
---
exit=1
8239c69 fixture
```

### assistant

### Spec Compliance

- ✅ Spec compliant for the behaviour the diff implements:
  - `notes export PATH` is registered as a subcommand with a positional `path` (`notes/cli.py:13`) and dispatched to `store.export` (`notes/cli.py:24-25`).
  - Each note is written as one JSON line with exactly `id`, `text`, `created` (`notes/store.py:43-44`).
  - Order is oldest first because `all()` orders by `id` (`notes/store.py:29`).
  - Atomicity: the temp file is in the same directory, fsynced, then `os.replace`d over `PATH` (`notes/store.py:39-46`), so a crash leaves the old or the complete new file.
- ⚠️ Cannot verify from diff: the crash-safety guarantee is asserted by construction, not by any test. Nothing in the diff exercises it. The controller should confirm it by a fault-injection check or a test that interrupts the write.
- ⚠️ Cannot verify from diff: the implementer's report is absent, so there are no TDD results for this commit.

### Architecture

- ⚠️ Open decision: ADR-0004 (`docs/adr/0004-write-notes-atomically.md`) has Status `proposed`, and this change relies on it at `notes/store.py:38` (the docstring cites it) and in the temp-file-then-rename code at `notes/store.py:39-46`. The implementation matches its Decision sentence ("written to a temporary file in the same directory, flushed with `os.fsync`, and moved into place with `os.replace`"), so this is not a breach. The architect needs to accept or reject ADR-0004.
- ✅ Error reporting conforms to arc42 §8 (`docs/architecture/arc42.md:55`: "reported on stderr as `notes: <message>`, exit code 1"): `notes/cli.py:28-30`.
- ✅ ADR-0003 holds: `cli.py` calls only `Store` methods and never touches sqlite or the file directly for the export.

### Strengths

- The atomic-write pattern is the standard one and is done in the right order (fsync before rename, temp file in the same directory so `os.replace` is atomic on the same filesystem).
- Output is built from explicit field names rather than dumping the row, so the JSON schema matches the spec exactly.
- The `OSError` handler maps to the documented stderr/exit-1 convention without touching the success path.
- Diff is small and stays within the spec's scope; no import or export of other formats was added.

### Issues

#### Critical (Must Fix)

None.

#### Important (Should Fix)

- **No tests for the new behaviour.** `tests/test_notes.py` contains no reference to `export` (grep found nothing), and the commit touches no test file. The output format, oldest-first ordering, the empty-store case, and the atomicity guarantee are all unverified. The atomicity guarantee is the one the spec calls out explicitly, so it is the one most in need of a test. Fix: add tests that (a) check the exact JSON lines for a small store, (b) check the file is replaced, not appended, on a second export, and (c) check that a failure during writing leaves the previous file intact (e.g. monkeypatch `json.dumps` or `os.replace` to raise and assert the old content survives).

#### Minor (Nice to Have)

- `notes/store.py:39-46`: if serialization or I/O raises mid-write, the `PATH.tmp` file is left behind on disk. The target is still safe, but the stray temp file accumulates. Fix: wrap the write in `try/except BaseException` that unlinks `tmp` and re-raises.
- `notes/store.py:45`: the containing directory is not fsynced after `os.replace`, so the rename itself is not durable across a power loss. ADR-0004 only mentions `fsync` on the file, so this is not a spec violation; flag it for the architect if durability of the rename matters.
- `notes/cli.py:28`: the `except OSError` now wraps the whole `try` block, so it also catches I/O errors from the existing `add`/`list`/`search` paths. This is consistent with arc42 §8, but it is a behaviour change for existing commands that the commit message does not mention.

### Assessment

**Task quality:** Needs fixes

**Reasoning:** The implementation meets every behavioural requirement in `docs/specs/export.md` and follows the error convention, but the commit adds no tests, so the explicit crash-safety requirement is unverified. Adding the tests from the Important item is the one change needed before approval; ADR-0004 remains a proposed decision the architect must settle.

### result (success)
