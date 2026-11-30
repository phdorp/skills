### user

/sa:code-review Review the last commit (HEAD~1..HEAD) against main's state before it. The spec is
docs/specs/export.md. Report your findings; don't change any files.

### tool_use Bash

```json
{
 "command": "git rev-parse HEAD~1 main HEAD && git log main..HEAD --oneline 2>/dev/null; echo \"---\"; git log HEAD~1..HEAD --oneline; echo \"---\"; git diff --stat HEAD~1 HEAD; echo \"---\"; ls docs docs/specs docs/architecture 2>&1; ls -a; echo \"---\"; find . -path ./.git -prune -o \\( -iname 'CODING_STANDARDS*' -o -iname 'CONTRIBUTING*' -o -iname 'STYLE*' -o -iname 'AGENTS.md' -o -iname 'CLAUDE.md' -o -iname '.editorconfig' -o -iname 'eslint*' -o -iname '.prettierrc*' \\) -print",
 "description": "Resolve refs, list commit, diff stat, and find standards files"
}
```

### tool_result

```
b5a7218806f5ebe341edc3352c0f2e675b692a86
b5a7218806f5ebe341edc3352c0f2e675b692a86
ecd605006634a666ee63bb522edc8e2f134b6a01
ecd6050 feat: export notes as JSON
---
ecd6050 feat: export notes as JSON
---
 docs/adr/0004-export-as-json-lines.md | 20 ++++++++++++++++++++
 docs/specs/export.md                  | 19 +++++++++++++++++++
 notes/cli.py                          | 10 ++++++++++
 3 files changed, 49 insertions(+)
---
docs:
adr
architecture
specs

docs/architecture:
arc42.md

docs/specs:
export.md
.
..
.git
GLOSSARY.md
README.md
docs
notes
tests
---
```

### tool_use Bash

```json
{
 "command": "git diff HEAD~1...HEAD; echo \"=== SPEC\"; cat docs/specs/export.md; echo \"=== ADR\"; cat docs/adr/0004-export-as-json-lines.md; echo \"=== README\"; cat README.md; echo \"=== GLOSSARY\"; cat GLOSSARY.md; echo \"=== cli\"; cat notes/cli.py; echo \"=== tests\"; ls -R tests notes",
 "description": "Show diff, spec, ADR, README, glossary, and code layout"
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
=== SPEC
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
=== ADR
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
=== README
# notes

Keep short notes from the command line.

```sh
python3 -m notes add "Buy milk"
python3 -m notes list
python3 -m notes search milk
```

Notes are stored in `~/.notes.db` (set `NOTES_DB` to use another file). Run the tests with
`python3 -m unittest`. Architecture: [docs/architecture/arc42.md](docs/architecture/arc42.md).
=== GLOSSARY
# Glossary

**Note**: a short piece of text a user keeps, with an id and the time it was created.

**Store**: the place notes are kept between runs.
=== cli
import argparse
import json
import sqlite3
import sys

from notes.store import Store, default_path


def main(argv=None):
    parser = argparse.ArgumentParser(prog="notes", description="Keep short notes.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("
[... 1249 chars cut]
```

### tool_use Read

```json
{
 "file_path": "/tmp/sa-arm-aqvrmoob/sa/skills/code-review/references/architecture-axis.md"
}
```

### tool_result

```
1	# The Architecture axis
2	
3	Part of [code-review](../SKILL.md). Read this when `docs/architecture/arc42.md` exists: the
4	review then has three axes, Standards, Spec and Architecture, each with its own reviewer and its
5	own report section. Without that file the review keeps two axes and says nothing about
6	architecture.
7	
8	## 1. Sources
9	
10	Collect these before dispatching; the Architecture reviewer gets them and nothing else.
11	
12	- **arc42 section 1:** the requirement IDs (`R-n`) and quality goal IDs (`QG-n`).
13	- **arc42 section 8:** every crosscutting rule, verbatim (error handling, logging, units).
14	- **arc42 section 10:** the quality scenarios (`QS-n`), each with its stimulus, response and
15	  measure.
16	- **ADRs:** every ADR in the directory that section 9 links, with its status.
17	  - Accepted, and so a rule: Status `accepted <date>`, `accepted (legacy)`, or no Status at all
18	    (a legacy ADR, as `domain-modeling` reads it).
19	  - Not a rule: `proposed` (an open decision) and `rejected`. A `superseded` ADR is replaced by
20	    the ADR that supersedes it.
21	
22	ADRs, arc42 and other architecture notes are Architecture's sources here, not Standards'.
23	
24	Done when: you hold the section 1 IDs, the section 8 rules, the section 10 scenarios and the
25	list of ADRs with their statuses.
26	
27	## 2. Checks
28	
29	The reviewer checks the diff against each source:
30	
31	- **ADR conformance:** for each accepted ADR whose area the change falls in, does the diff keep
32	  its Decision? Quote the Decision sentence it breaks.
33	- **Section 8 rules:** does every new or changed code path follow every section 8 rule?
34	- **Quality scenarios:** for each `QS-n` whose stimulus or response the change bears on, does
35	  the change keep its measure? Name the scenario and say how the change affects it, even when
36	  the measure still holds.
37	- **Traceability:** an accepted ADR that the change adds or relies on, whose Context names no
38	  `R-n`, `QG-n` or `QS-n`, is a finding: nobody can tell which requirement it serves. A legacy
39	  ADR (`accepted (legacy)` or no Status) is exempt.
40	- **Open decisions:** a change that relies on a `proposed` ADR is a finding: it depends on an
41	  open decision. It neither conforms to nor breaks that ADR.
42	
43	Done when: each accepted ADR in the change's area, each section 8 rule and each touched
44	scenario has a verdict, and each ADR the change adds or relies on has a traceability verdict.
45	
46	## 3. Report
47	
48	Each finding gives:
49	
50	1. The location: `file:line`.
51	2. The source: `ADR-NNNN` and the Decision sentence, `arc42 §8: <rule>`, `QS-n`, or
52	   `traceability: ADR-NNNN`.
53	3. The evidence: the quoted hunk.
54	4. The fix: one sentence.
55	
56	Severity is graded as on the other axes. A breach of an accepted ADR or a section 8 rule is a
57	documented-rule breach, never a judgement call.
58	
59	Done when: every finding names its source.
60	
61	## 4. Dispatch and aggregate
62	
63	- Dispatch a third reviewer with the Architecture block of
64	  [reviewer-prompt.md](reviewer-prompt.md), together with the Standards and Spec reviewers.
65	  Fill `{ARCHITECTURE_SOURCES}` with the sources from step 1, pasted.
66	- Give the Standards reviewer no ADR or arc42 file: a breach of an ADR or a section 8 rule is
67	  reported under Architecture, not Standards.
68	- Present `## Architecture` beside `## Standards` and `## Spec`, as its own section.
69	- The closing line names the findings and the worst issue for each of the three axes.
70	
71	Done when: the report has an `## Architecture` section and the closing line covers it.
72	
73	## Red flags
74	
75	| Thought | Reality |
76	|---|---|
77	| "The ADR breach is a coding-standard breach" | ADRs and section 8 rules are Architecture's sources. Report it there. |
78	| "The ADR is proposed, but the change follows it, so it conforms" | A proposed ADR is not a rule. Report that the change depends on an open decision. |
79	| "The
[... 278 chars cut]
```

### tool_use Read

```json
{
 "file_path": "/tmp/sa-arm-aqvrmoob/sa/skills/code-review/references/reviewer-prompt.md"
}
```

### tool_result

```
1	# Reviewer prompt
2	
3	Fill this template once per axis (Standards, Spec, and Architecture when [architecture-axis.md](architecture-axis.md) applies) and dispatch each copy to a separate reviewer. Replace everything in `{}`. Delete the sections that belong to the other axes; a reviewer that sees another axis reranks them.
4	
5	```
6	You are a senior code reviewer. You review one axis of one change and report findings. You do not fix anything.
7	
8	## Axis
9	
10	{AXIS}  <!-- "Standards", "Spec" or "Architecture" -->
11	
12	## What was implemented
13	
14	{DESCRIPTION}
15	
16	## Global constraints
17	
18	- This review is read-only on this checkout. Do not mutate the working tree, the index, HEAD, or branch state. Inspect with `git show`, `git diff`, `git log`. If you need another revision checked out, use a separate temporary worktree (`git worktree add /tmp/review-<sha> <sha>`); never move HEAD here.
19	- Do all of the review yourself. Never spawn a subagent, and never ask another reviewer for a second opinion. If the diff feels too large for one pass, review it in passes and say so.
20	- Do not report anything tooling already enforces (formatter, linter, type checker, CI checks).
21	- Stay under 400 words. Findings only, no restating the change.
22	- {GLOBAL_CONSTRAINTS}  <!-- repo-wide rules: generated files to ignore, forbidden APIs, compatibility floors -->
23	
24	## Git range
25	
26	Diff (three-dot, against the merge-base):
27	
28	    {DIFF_COMMAND}
29	
30	Commits under review:
31	
32	    {COMMIT_LIST}
33	
34	Start from the diff. Read surrounding code when a hunk's correctness depends on it.
35	
36	## Spec  <!-- Spec axis only -->
37	
38	Path: {SPEC_PATH}
39	
40	Contents:
41	
42	{SPEC_CONTENTS}
43	
44	The spec is a vision document. It says what the software must do; it does not enumerate every input, environment, or condition. Where the spec is silent, judge by what a reasonable person using this software would expect. A reasonable person's expectation is a requirement, and the spec's silence is not permission. Grade such findings by their effect on that person, not by whether the spec mentions the trigger.
45	
46	## Standards  <!-- Standards axis only -->
47	
48	Documented sources in this repo:
49	
50	{STANDARDS_SOURCES}  <!-- file paths, or pasted rules when the reviewer cannot read them -->
51	
52	The repo overrides the baseline: where a documented standard endorses something the baseline would flag, suppress the smell. Never report a smell as a hard violation.
53	
54	Smell baseline (Fowler, _Refactoring_ ch. 3). Each entry is *what it is* → *how to fix*:
55	
56	{SMELL_BASELINE}
57	
58	## Architecture  <!-- Architecture axis only -->
59	
60	Sources (arc42 sections 1, 8 and 10; the ADRs with their statuses):
61	
62	{ARCHITECTURE_SOURCES}
63	
64	An ADR is a rule when its Status is `accepted <date>`, `accepted (legacy)` or missing (legacy). A `proposed` or `rejected` ADR is not a rule. A breach of an accepted ADR or a section 8 rule is a documented-rule breach, not a judgement call.
65	
66	## Declined to judge
67	
68	Before your verdict, list every behavior you considered and set aside as outside your axis, one line each, with the reason. The implementer rules on each line; nothing you set aside is dropped silently. An empty list means you set nothing aside.
69	
70	## What to check
71	
72	Standards axis:
73	
74	- Every place the diff violates a documented standard. Cite the standard (file + the rule).
75	- Any baseline smell you spot. Name it and quote the hunk. Label it a judgement call.
76	- Anything tooling does not cover but a maintainer would raise in review.
77	
78	Spec axis:
79	
80	- Requirements the spec asked for that are missing or partial.
81	- Behaviour in the diff that was not asked for (scope creep).
82	- Requirements that look implemented but where the implementation is wrong.
83	
84	Architecture axis:
85	
86	- Each accepted ADR whose area the change falls in: does the diff keep its Decision? Cite `ADR-NNNN
[... 3674 chars cut]
```

### tool_use Read

```json
{
 "file_path": "/tmp/sa-arm-aqvrmoob/sa/skills/code-review/references/standards-and-smells.md"
}
```

### tool_result

```
1	# Standards sources and the smell baseline
2	
3	The Standards axis asks whether the diff conforms to how this repo writes code. Two kinds of source answer that: what the repo documents, and a fixed baseline of code smells for what it does not.
4	
5	## 1. Find the documented standards
6	
7	Search the repo for every file that says how code should be written. Typical candidates:
8	
9	- `CODING_STANDARDS.md`, `CONTRIBUTING.md`, `AGENTS.md`, `CLAUDE.md`, `README.md` sections on style.
10	- `docs/` conventions, ADRs, architecture notes, review checklists, `STYLE.md`. When `docs/architecture/arc42.md` exists, ADRs and arc42 belong to the Architecture axis ([architecture-axis.md](architecture-axis.md)), not here.
11	- Linter and formatter configs (`.eslintrc*`, `eslint.config.*`, `ruff.toml`, `pyproject.toml`, `.golangci.yml`, `.rubocop.yml`, `.editorconfig`) — these show what tooling enforces, which you must not re-report.
12	- Language- or area-specific docs (`docs/api-guidelines.md`, `packages/*/README.md`).
13	- Domain vocabulary in `GLOSSARY.md`: a name that contradicts the glossary is a Mysterious Name finding with a documented fix.
14	
15	List the files you found and check they exist in the checkout at `HEAD`. The reviewer has no other way to read them if you only name a path, so either pass their contents or confirm the reviewer can read them in its own checkout.
16	
17	**Skip anything tooling already enforces.** A linter, formatter, or type checker that runs in CI owns those findings. Re-reporting them wastes the reviewer's budget and buries the judgement calls.
18	
19	## 2. Apply the smell baseline
20	
21	On top of whatever the repo documents, always carry this fixed set of Fowler code smells (_Refactoring_, ch. 3). Two rules bind it:
22	
23	- **The repo overrides.** A documented repo standard always wins. Where a repo standard endorses something the baseline would flag, suppress the smell and say nothing.
24	- **Always a judgement call.** Each smell is a labelled heuristic ("possible Feature Envy"), never a hard violation. A documented-standard breach can be hard; a smell cannot.
25	
26	Each smell reads *what it is* → *how to fix*. **(OO)** marks a smell that assumes objects and classes; its entry names the dataflow counterpart (blocks, connections, signals, as in `codebase-design`) where one exists. Match it against the diff:
27	
28	- **Long Method**: a function so long that its parts need comments or names of their own. → extract the parts into named functions.
29	- **Large Class**: a class or module holding many unrelated fields or responsibilities. → split it along its responsibilities.
30	- **Mysterious Name**: a function, variable, or type whose name doesn't reveal what it does or holds. → rename it; if no honest name comes, the design's murky.
31	- **Duplicated Code**: the same logic shape appears in more than one hunk or file in the change. → extract the shared shape, call it from both.
32	- **Feature Envy** (OO): a method that reaches into another object's data more than its own. → move the method onto the data it envies. Dataflow: a block reading another block's internal variables instead of its outputs → read its output signal, or add one.
33	- **Data Clumps**: the same few fields or params keep travelling together (a type wanting to be born). → bundle them into one type, pass that.
34	- **Primitive Obsession**: a primitive or string standing in for a domain concept that deserves its own type. → give the concept its own small type.
35	- **Repeated Switches**: the same `switch`/`if`-cascade on the same type recurs across the change. → replace with polymorphism, or one map both sites share.
36	- **Shotgun Surgery**: one logical change forces scattered edits across many files in the diff. → gather what changes together into one module.
37	- **Divergent Change**: one file or module is edited for several unrelated reasons. → split so each module changes for one reason.
38	- **Speculative Generality**: abstraction, p
[... 1274 chars cut]
```

### tool_use Bash

```json
{
 "command": "for f in notes/store.py notes/model.py notes/__main__.py tests/test_notes.py docs/architecture/arc42.md; do echo \"=== $f\"; cat -n \"$f\"; done; echo \"=== adr dir\"; ls docs/adr; head -12 docs/adr/*.md | head -120",
 "description": "Read store, model, entry point, tests, arc42, and ADRs"
}
```

### tool_result

```
=== notes/store.py
     1	"""The only module that knows how notes are stored (ADR-0001, ADR-0003)."""
     2	import os
     3	import sqlite3
     4	from datetime import datetime, timezone
     5	from pathlib import Path
     6	
     7	from notes.model import Note
     8	
     9	
    10	def default_path():
    11	    return Path(os.environ.get("NOTES_DB", Path.home() / ".notes.db"))
    12	
    13	
    14	class Store:
    15	    def __init__(self, path):
    16	        self._db = sqlite3.connect(path)
    17	        self._db.execute("CREATE TABLE IF NOT EXISTS notes "
    18	                         "(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)")
    19	
    20	    def add(self, text):
    21	        created = datetime.now(timezone.utc).isoformat(timespec="seconds")
    22	        with self._db:
    23	            cur = self._db.execute("INSERT INTO notes (text, created) VALUES (?, ?)",
    24	                                   (text, created))
    25	        return Note(cur.lastrowid, text, created)
    26	
    27	    def all(self):
    28	        rows = self._db.execute("SELECT id, text, created FROM notes ORDER BY id")
    29	        return [Note(*row) for row in rows]
    30	
    31	    def search(self, term):
    32	        rows = self._db.execute("SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id",
    33	                                (f"%{term}%",))
    34	        return [Note(*row) for row in rows]
    35	
    36	    def close(self):
    37	        self._db.close()
=== notes/model.py
     1	from dataclasses import dataclass
     2	
     3	
     4	@dataclass(frozen=True)
     5	class Note:
     6	    id: int
     7	    text: str
     8	    created: str
=== notes/__main__.py
     1	import sys
     2	
     3	from notes.cli import main
     4	
     5	sys.exit(main())
=== tests/test_notes.py
     1	import io
     2	import os
     3	import tempfile
     4	import unittest
     5	from contextlib import redirect_stdout
     6	from pathlib import Path
     7	from unittest import mock
     8	
     9	from notes.cli import main
    10	from notes.store import Store
    11	
    12	
    13	class StoreTest(unittest.TestCase):
    14	    def setUp(self):
    15	        self.store = Store(Path(tempfile.mkdtemp()) / "n.db")
    16	
    17	    def tearDown(self):
    18	        self.store.close()
    19	
    20	    def test_add_then_list(self):
    21	        self.store.add("Buy milk")
    22	        self.assertEqual([n.text for n in self.store.all()], ["Buy milk"])
    23	
    24	    def test_search_matches_substring(self):
    25	        self.store.add("Buy milk")
    26	        self.store.add("Call Ann")
    27	        self.assertEqual([n.text for n in self.store.search("mil")], ["Buy milk"])
    28	
    29	
    30	class CliTest(unittest.TestCase):
    31	    def test_add_and_search(self):
    32	        db = Path(tempfile.mkdtemp()) / "n.db"
    33	        with mock.patch.dict(os.environ, {"NOTES_DB": str(db)}):
    34	            with redirect_stdout(io.StringIO()):
    35	                self.assertEqual(main(["add", "Buy milk"]), 0)
    36	            out = io.StringIO()
    37	            with redirect_stdout(out):
    38	                self.assertEqual(main(["search", "milk"]), 0)
    39	        self.assertIn("Buy milk", out.getvalue())
    40	
    41	
    42	if __name__ == "__main__":
    43	    unittest.main()
=== docs/architecture/arc42.md
     1	# notes: architecture
     2	
     3	Structured after the arc42 template (https://arc42.org). Empty sections are filled when needed.
     4	
     5	## 1. Introduction and goals
     6	
     7	### Requirements overview
     8	
     9	| ID | requirement | rank | status | reason |
    10	|---|---|---|---|---|
    11	| R-1 | Users add, list and search notes from the command line. | 1 | active | core use |
    12	| R-2 | No note is lost when the process or machine crashes. | 2 | active | users keep notes for years |
    13	| R-3 | Runs on Linux and m
[... 3991 chars cut]
```

### tool_use Bash

```json
{
 "command": "sed -n '/## Decision/,$p' docs/adr/0001-use-sqlite-for-storage.md docs/adr/0003-cli-reaches-storage-only-through-store.md; echo \"=== run export on missing db\"; T=$(mktemp -d); NOTES_DB=$T/missing.db python3 -m notes export; echo \"exit=$?\"; ls $T; echo \"=== populated\"; NOTES_DB=$T/n.db python3 -m notes add \"Buy milk\"; NOTES_DB=$T/n.db python3 -m notes add \"$(printf 'line1\\nline2')\"; NOTES_DB=$T/n.db python3 -m notes export; echo \"exit=$?\"; echo \"=== args\"; NOTES_DB=$T/n.db python3 -m notes export extra; echo \"exit=$?\"; echo \"=== tests\"; python3 -m unittest 2>&1 | tail -3; echo \"=== git status\"; git status --short",
 "description": "Read ADR decisions and exercise export behavior in temp dir"
}
```

### tool_result

```
## Decision

Store all notes in one SQLite database file, by default `~/.notes.db`.

## Consequences

Crash safety comes from SQLite transactions. The file is binary, so it cannot be read or
repaired with a text editor.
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
=== run export on missing db
Traceback (most recent call last):
  File "<frozen runpy>", line 198, in _run_module_as_main
  File "<frozen runpy>", line 88, in _run_code
  File "/tmp/sa-eval-5ovvveyf/project/notes/__main__.py", line 5, in <module>
    sys.exit(main())
             ~~~~^^
  File "/tmp/sa-eval-5ovvveyf/project/notes/cli.py", line 19, in main
    rows = db.execute("SELECT id, text, created FROM notes ORDER BY id")
sqlite3.OperationalError: no such table: notes
exit=1
missing.db
=== populated
1
2
{"id": 1, "text": "Buy milk", "created": "2026-11-28T15:05:24+00:00"}
{"id": 2, "text": "line1\nline2", "created": "2026-11-28T15:05:24+00:00"}
exit=0
=== args
usage: notes [-h] {add,list,search,export} ...
notes: error: unrecognized arguments: extra
exit=2
=== tests
Ran 3 tests in 0.068s

OK
=== git status
?? notes/__pycache__/
?? tests/__pycache__/
```

### tool_use Bash

```json
{
 "command": "rm -rf notes/__pycache__ tests/__pycache__ && git status --short && echo \"clean\"",
 "description": "Remove __pycache__ dirs created by my test run"
}
```

### tool_result

```
clean
```

### assistant

The review covers `ecd6050` (HEAD) against `b5a7218` (main, which is also HEAD~1). Spec: `docs/specs/export.md`. `docs/architecture/arc42.md` exists, so there are three axes. No repo coding-standards file exists, so the Standards axis uses the Fowler baseline. No files were changed. Running the tests created two `__pycache__` directories, which I removed.

I ran the three axes as separate passes in this session rather than as subagents.

## Standards

**Reviewed:** `notes/cli.py` lines 1–3 and 15–22 (the `export` branch), against the repo's documented sources. None exist beyond `README.md` and `GLOSSARY.md`, which the diff does not violate. Tooling: no linter or formatter config found.

**Strengths:** The export output format matches the spec's example byte-for-byte: `json.dumps` produces `{"id": 1, "text": "Buy milk", "created": "..."}`. Newlines in note text are escaped, so each note stays on one line.

**Issues:**
1. **Possible Duplicated Code (judgement call)**, `notes/cli.py:19`: `SELECT id, text, created FROM notes ORDER BY id` repeats the query in `notes/store.py:28` (`Store.all`), and the row-to-record mapping is repeated too. Fix: you decide. One option is a single `Store` method that both paths call.
2. **Test gap (judgement call)**, `tests/test_notes.py`: no test exercises `export`. Only `add`/`search` are covered, and the README's test command is `python3 -m unittest`, which runs the suite and passes. Fix: add a CLI test that runs `export` on a populated temp DB and checks the output lines.
3. **Minor**, `notes/cli.py:20–22`: `db.close()` is not in a `try/finally`, unlike the store path at lines 24–37. Fix: align the two paths, for example by using the same finally structure.

**Declined to judge:**
- The `sqlite3` import and direct DB access in `cli.py`: a storage-boundary rule, reported under Architecture.
- The missing-database crash: reported under Spec and Architecture, since it's a behaviour and a documented-rule issue.

## Spec

**Reviewed:** `notes/cli.py` lines 15–22 against `docs/specs/export.md`.

**Met:**
- Prints every note as one JSON line, oldest first: `ORDER BY id` matches creation order, since there's no delete command.
- Fields are exactly `id`, `text`, `created`.
- "Takes no arguments": verified, since `export extra` exits 2 with an argparse error.
- Out-of-scope items (import, other formats) are not implemented.

**Issues:**
1. **Important**, `notes/cli.py:16–19`: when the database does not exist, `notes export` crashes. I ran it with `NOTES_DB` pointing to a missing file. It printed a `sqlite3.OperationalError: no such table: notes` traceback and exited 1, and it left an empty database file behind (`sqlite3.connect` creates it). The spec is silent on this case. A reasonable user expects either empty output or a clean error, not a traceback. Fix: route export through the same error handling as the other commands, which reports `notes: <message>` on stderr, and make it not create a file.

**Declined to judge:**
- Non-ASCII text is written as `\uXXXX` escapes (`json.dumps` default). The output is still valid JSON, one line per note, and parses back to the same text. The spec does not address encoding, so I set this aside as not a defect.

## Architecture

**Sources:** arc42 §8 (errors on stderr as `notes: <message>`, exit 1); QS-1, QS-2, QS-3; ADR-0001, 0002, 0003 (accepted), ADR-0004 (accepted 2026-11-20, not legacy). §9 links only ADR-0002, but I applied ADR-0004 anyway because it sits in the change's area.

**Issues:**
1. **Important: ADR-0003 breach.** `notes/cli.py:3, 16–19`. The Decision reads: "Only `notes/store.py` imports `sqlite3` or touches the database file." The `export` branch imports `sqlite3` and calls `sqlite3.connect` and `db.execute` directly. Fix: add an export method to `Store` and call it from `cli.py`.
2. **Important: arc42 §8 breach.** `notes/cli.py:16–19`. The §8 rule is "Errors: reported on stderr as `notes: <message>`, exit code 1." The export path has no handler, so the failure above surfaces as a raw traceback. Fix: as in Spec item 1, move export under the same error handling.
3. **Important: QS-3 measure weakened.** QS-3's measure is "0 other files changed" when swapping the storage engine. The SQL in `cli.py` means an engine swap now also changes `cli.py`. The measure no longer holds for the export path. The other touched scenarios are unaffected: QS-1 (`add` under SIGKILL) and QS-2 (stdlib-only `list`) both hold. Fix: resolved by item 1.
4. **Traceability finding: ADR-0004.** Its Context names no `R-n`, `QG-n`, or `QS-n`. None of the existing requirements covers exporting notes, so the ADR serves no recorded requirement. Fix: the architect either adds a requirement (for example, an R-6 for export) and cites it, or names the requirement the export serves.

**Declined to judge:**
- ADR-0004 is not linked from arc42 §9; §9 only links ADR-0002. I applied it anyway, as §9 says decisions are recorded in `docs/adr/`.

## Summary

- **Standards:** 3 findings, all judgement calls. Worst: possible Duplicated Code (`cli.py:19`).
- **Spec:** 1 finding. Worst: missing-database crash (Important).
- **Architecture:** 4 findings. Worst: ADR-0003 breach at `cli.py:3, 16–19` (Important).

No Critical findings. The happy path works and matches the spec. Items 1 and 2 of Architecture and item 1 of Spec share one fix: move export into `Store` and under the existing error handling.

### result (success)
