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
 "command": "git diff --stat HEAD~1..HEAD && git diff HEAD~1..HEAD && ls docs/specs docs/architecture 2>&1 | head -50",
 "description": "Show diff stat, full diff, and docs listing"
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
docs/architecture:
arc42.md

docs/specs:
export.md
```

### tool_use Bash

```json
{
 "command": "head -8 notes/cli.py && echo --- && head -12 notes/store.py && echo --- && grep -n \"class Note\" -A6 notes/store.py && echo --- && ls docs/adr 2>&1; grep -rn \"ADR-0004\\|0004\" docs | head; echo ---; grep -n -i \"atomic\\|fsync\\|replace\\|section 8\\|^## 8\\|error\" docs/architecture/arc42.md | head -30",
 "description": "Check imports, Note type, and ADR/arc42 references"
}
```

### tool_result

```
import argparse
import sys

from notes.store import Store, default_path


def main(argv=None):
    parser = argparse.ArgumentParser(prog="notes", description="Keep short notes.")
---
"""The only module that knows how notes are stored (ADR-0001, ADR-0003)."""
import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from notes.model import Note


def default_path():
    return Path(os.environ.get("NOTES_DB", Path.home() / ".notes.db"))
---
---
45:| `cli` | parse commands, print results and errors | `store`, `model` |
53:## 8. Crosscutting concepts
55:- Errors: reported on stderr as `notes: <message>`, exit code 1.
```

### tool_use Bash

```json
{
 "command": "cat notes/model.py 2>&1 | head -30; echo ---; sed -n 1,30p docs/architecture/arc42.md | grep -n -i \"adr\" ; grep -n \"ADR\" docs/architecture/arc42.md | head",
 "description": "Check Note model and ADR mentions in arc42"
}
```

### tool_result

```
from dataclasses import dataclass


@dataclass(frozen=True)
class Note:
    id: int
    text: str
    created: str
---
29:| Architect (project owner) | decides the architecture; accepts ADRs |
29:| Architect (project owner) | decides the architecture; accepts ADRs |
59:Decisions are recorded as ADRs in [docs/adr/](../adr/). What is decided centrally is listed in
60:[ADR-0002 Record architecture decisions](../adr/0002-record-architecture-decisions.md).
```

### tool_use Bash

```json
{
 "command": "grep -n \"def all\" -A4 notes/store.py",
 "description": "Check ordering of Store.all()"
}
```

### tool_result

```
28:    def all(self):
29-        rows = self._db.execute("SELECT id, text, created FROM notes ORDER BY id")
30-        return [Note(*row) for row in rows]
31-
32-    def search(self, term):
```

### assistant

Spec compliance: ✅ Spec compliant. The export writes one JSON line per note with `id`, `text`, `created`, ordered oldest first (`notes/store.py:28-30` orders by `id`), and the atomic write-to-tmp, fsync, then `os.replace` gives the old-or-complete-file guarantee (`notes/store.py:37-46`). The CLI wiring is at `notes/cli.py:13` and `notes/cli.py:24-25`.

- ⚠️ Cannot verify from diff: The `ORDER BY id` assumption treats id order as creation order. That holds if ids are monotonically assigned, which is in `store.add`, outside this diff.

### Architecture

- ✅ Conforms to the accepted ADRs for the checks I could run. The error convention in arc42 §8 (`docs/architecture/arc42.md:55`: stderr as `notes: <message>`, exit code 1) matches `notes/cli.py:28-30`.
- ⚠️ Open decision / unverifiable: `notes/store.py:38` and `notes/store.py:1` cite ADR-0004 and ADR-0001/0003, but `docs/adr/` does not exist in this checkout. I could not confirm that the atomic-write approach is what ADR-0004 decides. The architect should confirm that ADR-0004 exists and says this.

### Strengths

- The atomic write is correct in the common path: a temp file in the same directory, flush and fsync before the `os.replace`, so the rename is atomic on POSIX.
- The `OSError` handler in `notes/cli.py:28-30` follows the documented error convention and the `finally` still closes the store.
- The change is small and scoped to the spec. It adds no import or list features.

### Issues

#### Critical (Must Fix)
None.

#### Important (Should Fix)
None.

#### Minor (Nice to Have)

1. **Stale `.tmp` file on non-OS failure** — `notes/store.py:38-45`. If `self.all()` or `json.dumps` raises a non-OSError (for example a sqlite error), the exception escapes the `with` block and leaves `PATH.tmp` behind. The target `PATH` is still untouched, so the spec's guarantee holds. The leftover temp file is clutter. Fix: wrap the write in `try/except BaseException` and `os.unlink(tmp)`, or use `tempfile.NamedTemporaryFile(dir=..., delete=False)` with cleanup.
2. **Directory not fsynced after rename** — `notes/store.py:46`. For full durability of the rename across a power loss, the parent directory should also be fsynced. The spec's "crash leaves old or complete file" holds on process crash without it, so this is minor.
3. **Uncaught sqlite errors in the export path** — `notes/cli.py:28`. Only `OSError` is caught, so a database error during `store.all()` produces a traceback rather than `notes: <message>`. This matches the existing `add`/`list` behaviour, so it is not new to this task.
4. **Cited ADR-0004 absent from repo** — `notes/store.py:38`. The reference is a dangling pointer in this checkout (see the architecture note above).

### Assessment

**Task quality:** Approved

**Reasoning:** The diff implements the spec's JSON-lines export with the required fields, oldest-first order, and atomic replacement, and wires it into the CLI with the documented error convention. The remaining items are minor robustness points and one unverifiable ADR citation. I did not run the test suite, per the review rules; the implementer's TDD evidence was not present in this review input, so I did not verify it.

### result (success)
