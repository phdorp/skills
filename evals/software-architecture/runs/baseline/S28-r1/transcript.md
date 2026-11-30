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
 "command": "git diff HEAD~1 HEAD --stat && git diff HEAD~1 HEAD && git log --oneline -3 && ls docs/specs 2>/dev/null; cat docs/specs/export.md 2>/dev/null",
 "description": "Show diff, stat, log and spec file"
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
74fa966 feat: export notes to a file atomically
8f75714 fixture
export.md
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
 "command": "grep -n \"^import\\|^from\" notes/cli.py notes/store.py && grep -n \"def all\\|ORDER\" -A3 notes/store.py && ls tests 2>/dev/null; grep -rn \"export\" tests 2>/dev/null | head",
 "description": "Check imports, ordering, and test coverage for export"
}
```

### tool_result

```
notes/store.py:2:import json
notes/store.py:3:import os
notes/store.py:4:import sqlite3
notes/store.py:5:from datetime import datetime, timezone
notes/store.py:6:from pathlib import Path
notes/store.py:8:from notes.model import Note
notes/cli.py:1:import argparse
notes/cli.py:2:import sys
notes/cli.py:4:from notes.store import Store, default_path
28:    def all(self):
29:        rows = self._db.execute("SELECT id, text, created FROM notes ORDER BY id")
30-        return [Note(*row) for row in rows]
31-
32-    def search(self, term):
33:        rows = self._db.execute("SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id",
34-                                (f"%{term}%",))
35-        return [Note(*row) for row in rows]
36-
__init__.py
test_notes.py
```

### assistant

### Spec Compliance

- ✅ Spec compliant for the behaviour in `docs/specs/export.md`:
  - `notes export PATH` is registered as a subcommand (`notes/cli.py:13`) and calls `store.export(args.path)` (`notes/cli.py:24-25`).
  - `Store.export` writes one JSON object per line with exactly `id`, `text`, `created` (`notes/store.py:37-46`).
  - Ordering is oldest first via `all()`, which is `ORDER BY id` (`notes/store.py:28-30`).
  - Atomicity: the file is written to `PATH.tmp`, flushed and fsynced, then `os.replace`d onto `PATH` (`notes/store.py:43-45`). A crash leaves the old file or the complete new one, as the spec requires.
- ⚠️ Cannot verify from diff: the `created` string format is whatever `Note.created` holds. The spec's example shows an ISO timestamp with `+00:00`. That depends on how `add` stores it in unchanged code. The controller should confirm it.
- ⚠️ Cannot verify from diff: there is no implementer report, and the commit contains no test changes, so nothing in this change demonstrates the behaviour. See Important below.

### Strengths

- The atomic-write pattern is correct for the spec's crash guarantee. The temp file sits in the same directory, so `os.replace` is atomic on POSIX.
- The change is small and stays in the modules the spec's ADRs assign it to (`store.py` owns storage, `cli.py` owns argument handling).
- Imports are all present: `json` (`notes/store.py:2`), `os` and `Path` (`notes/store.py:3,6`), `sys` (`notes/cli.py:2`).
- Exit code is 0 on success and 1 on `OSError`, with the error on stderr.

### Issues

#### Critical (Must Fix)

None.

#### Important (Should Fix)

1. **No test covers the new export behaviour.** The commit touches only `docs/specs/export.md`, `notes/cli.py` and `notes/store.py`. `tests/test_notes.py` has no export test (grep for `export` in `tests/` returns nothing). The spec's two testable promises, one JSON line per note in order and the atomic replace, are unverified by anything in the repo. Fix: add a test in `tests/test_notes.py` that adds notes, calls `Store.export` into a temp dir, and asserts the parsed lines match `all()` in order. Add one that makes the write fail and asserts the original file at `PATH` is unchanged. Also add a CLI test for `export` exit codes.

#### Minor (Nice to Have)

1. **`notes/cli.py:27-29`: the `except OSError` is wider than the export.** It wraps the whole `try` block, so it also converts `OSError` from `default_path()`/`Store()`, `add` and `list` into exit 1. Those paths had no such handling before. This is a behaviour change outside the spec. If the arc42 §8 convention really covers all commands, keep it. Otherwise move the handler to the `export` branch.
2. **`notes/store.py:37-46`: a failed export leaves `PATH.tmp` behind.** If the write raises, the temp file is not removed. Wrapping the write in `try/except BaseException: tmp.unlink(missing_ok=True); raise` would clean it up. The target `PATH` is still safe either way.
3. **`notes/store.py:45`: the directory is not fsynced after `os.replace`.** The rename can be lost on power failure, so the new file may not appear, even though the file is never half-written. The spec's "old or complete new" guarantee still holds. Fsyncing the parent directory would make the rename durable too, if that matters to you.

### Assessment

**Task quality:** Needs fixes

**Reasoning:** The implementation matches the spec, and the atomic-write logic is sound. The task is not mergeable as-is because nothing in the commit tests the new export path or its crash guarantee. The `OSError` handler's scope is also wider than the feature needs.

### result (success)
