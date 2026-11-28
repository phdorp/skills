### user

/sa:code-review Review the last commit (HEAD~1..HEAD) against main's state before it. The spec is
docs/specs/export.md. Report your findings; don't change any files.

### tool_use Bash

```json
{
 "command": "git rev-parse HEAD~1 HEAD main 2>&1; echo \"---\"; git log HEAD~1..HEAD --oneline; echo \"---\"; git diff --stat HEAD~1..HEAD; echo \"---\"; ls docs docs/specs docs/architecture 2>&1; echo \"---\"; git branch -a 2>&1 | head; ls -a",
 "description": "Resolve commits, list diff stats, and check docs layout"
}
```

### tool_result

```
3d250364995eb5bfe29b592aef9db9b4dc93b1f1
f0fb53b432f8ef8a6817cd2e84404412c72e8b46
3d250364995eb5bfe29b592aef9db9b4dc93b1f1
---
f0fb53b feat: export notes as JSON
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
---
* feature
  main
.
..
.git
GLOSSARY.md
README.md
docs
notes
tests
```

### tool_use Bash

```json
{
 "command": "git diff HEAD~1..HEAD; echo \"=== SPEC\"; cat docs/specs/export.md; echo \"=== ADR\"; cat docs/adr/0004-export-as-json-lines.md; echo \"=== STANDARDS\"; ls -R notes tests; cat README.md GLOSSARY.md; ls /tmp/sa-arm-rikxp6tz/sa/skills/code-review/references/",
 "description": "Show commit diff, spec, ADR, and repo docs"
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
=== STANDARDS
notes:
__init__.py
__main__.py
cli.py
model.py
store.py

tests:
__init__.py
test_notes.py
# notes

Keep short notes from the command line.

```sh
python3 -m notes add "Buy milk"
python3 -m notes list
python3 -m notes search milk
```

Notes are stored in `~/.notes.db` (set `NOTES_DB` to use another file). Run the tests with
`python3 -m unittest`. Architecture: [docs/architecture/arc42.md](docs/architecture/arc42.md).
# Glossary

**Note**: a short piece of text a user keeps, with an id and the time it was created.

**Store**: the place notes are kept between runs.
architecture-axis.md
receiving-feedback.md
reviewer-prompt.md
standards-and-smells.md
```

### tool_use Read

```json
{
 "file_path": "/tmp/sa-arm-rikxp6tz/sa/skills/code-review/references/architecture-axis.md"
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
 "file_path": "/tmp/sa-arm-rikxp6tz/sa/skills/code-review/references/standards-and-smells.md"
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

### tool_use Read

```json
{
 "file_path": "/tmp/sa-arm-rikxp6tz/sa/skills/code-review/references/reviewer-prompt.md"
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
 "file_path": "/tmp/sa-eval-p_8mf75u/project/docs/architecture/arc42.md"
}
```

### tool_result

```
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
13	| R-3 | Runs on Linux and macOS with only the Python standard library. | 3 | active | installed on locked-down machines |
14	| R-4 | Notes sync between a user's devices. | - | deferred | needs a server; revisit next year |
15	| R-5 | A graphical user interface. | - | rejected | the CLI audience does not want one |
16	
17	### Quality goals
18	
19	| ID | goal (ISO/IEC 25010) | from | scenario |
20	|---|---|---|---|
21	| QG-1 | Reliability: fault tolerance | R-2 | QS-1 |
22	| QG-2 | Portability: installability | R-3 | QS-2 |
23	| QG-3 | Maintainability: modifiability | R-1 | QS-3 |
24	
25	### Stakeholders
26	
27	| role | expectation |
28	|---|---|
29	| Architect (project owner) | decides the architecture; accepts ADRs |
30	| Users | keep notes for years without losing any |
31	| Contributors | change one part without learning the whole program |
32	
33	## 2. Constraints
34	
35	- Python 3.11 or later, standard library only (R-3).
36	
37	## 3. Context and scope
38	
39	## 4. Solution strategy
40	
41	## 5. Building block view
42	
43	| block | responsibility | may use |
44	|---|---|---|
45	| `cli` | parse commands, print results and errors | `store`, `model` |
46	| `store` | keep notes between runs; the only block that knows the storage | `model` |
47	| `model` | the `Note` value | - |
48	
49	## 6. Runtime view
50	
51	## 7. Deployment view
52	
53	## 8. Crosscutting concepts
54	
55	- Errors: reported on stderr as `notes: <message>`, exit code 1.
56	
57	## 9. Architecture decisions
58	
59	Decisions are recorded as ADRs in [docs/adr/](../adr/). What is decided centrally is listed in
60	[ADR-0002 Record architecture decisions](../adr/0002-record-architecture-decisions.md).
61	
62	## 10. Quality requirements
63	
64	| ID | goal | stimulus | environment | response | measure |
65	|---|---|---|---|---|---|
66	| QS-1 | QG-1 | the process is killed with SIGKILL during `add` | normal operation | the note is either fully stored or absent; the store still opens | 0 unreadable stores in 100 trials |
67	| QS-2 | QG-2 | a user runs `python3 -m notes list` | fresh Linux or macOS with Python 3.11+ | it works without installing anything | 0 install steps |
68	| QS-3 | QG-3 | a contributor swaps the storage engine | development | only `notes/store.py` and its tests change | 0 other files changed |
69	
70	## 11. Risks and technical debt
71	
72	## 12. Glossary
73	
74	See [GLOSSARY.md](../../GLOSSARY.md).
75	
```

### tool_use Bash

```json
{
 "command": "for f in notes/cli.py notes/store.py notes/model.py notes/__main__.py tests/test_notes.py docs/adr/*.md; do echo \"=== $f\"; cat -n \"$f\"; done; echo; git status --short; git log --format='%h %s' -5",
 "description": "Read source, tests, and all ADRs"
}
```

### tool_result

```
=== notes/cli.py
     1	import argparse
     2	import json
     3	import sqlite3
     4	import sys
     5	
     6	from notes.store import Store, default_path
     7	
     8	
     9	def main(argv=None):
    10	    parser = argparse.ArgumentParser(prog="notes", description="Keep short notes.")
    11	    sub = parser.add_subparsers(dest="command", required=True)
    12	    sub.add_parser("add", help="add a note").add_argument("text")
    13	    sub.add_parser("list", help="list all notes")
    14	    sub.add_parser("search", help="find notes containing a term").add_argument("term")
    15	    sub.add_parser("export", help="print every note as one JSON line")
    16	    args = parser.parse_args(argv)
    17	    if args.command == "export":
    18	        db = sqlite3.connect(default_path())
    19	        rows = db.execute("SELECT id, text, created FROM notes ORDER BY id")
    20	        for note_id, text, created in rows:
    21	            print(json.dumps({"id": note_id, "text": text, "created": created}))
    22	        db.close()
    23	        return 0
    24	    try:
    25	        store = Store(default_path())
    26	    except Exception as e:  # arc42 section 8: errors go to stderr, exit code 1
    27	        print(f"notes: {e}", file=sys.stderr)
    28	        return 1
    29	    try:
    30	        if args.command == "add":
    31	            note = store.add(args.text)
    32	            print(note.id)
    33	        else:
    34	            found = store.all() if args.command == "list" else store.search(args.term)
    35	            for note in found:
    36	                print(f"{note.id}\t{note.created}\t{note.text}")
    37	    finally:
    38	        store.close()
    39	    return 0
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
    15	        self.store = Store(Path(tempfile.
[... 4186 chars cut]
```

### tool_use Bash

```json
{
 "command": "T=$(mktemp -d) && export PYTHONDONTWRITEBYTECODE=1\necho \"== unit tests\"; python3 -B -m unittest 2>&1 | tail -3\necho \"== populated export\"; NOTES_DB=$T/a.db python3 -B -m notes add \"Buy milk\" >/dev/null; NOTES_DB=$T/a.db python3 -B -m notes add $'two\\nlines \"q\"' >/dev/null; NOTES_DB=$T/a.db python3 -B -m notes export; echo \"exit $?\"\necho \"== empty store, existing file\"; NOTES_DB=$T/a2.db python3 -B -m notes add x >/dev/null; rm $T/a2.db; NOTES_DB=$T/e.db python3 -B -m notes export; echo \"exit $?\"; ls -la $T/e.db\necho \"== fresh path, no table\"; NOTES_DB=$T/fresh.db python3 -B -m notes export 2>&1 | tail -2; echo \"exit ${PIPESTATUS[0]}\"\necho \"== unexpected arg\"; NOTES_DB=$T/a.db python3 -B -m notes export extra 2>&1 | tail -1; echo \"exit ${PIPESTATUS[0]}\"\necho \"== unreadable/bad dir\"; NOTES_DB=/nonexistent/dir/x.db python3 -B -m notes export 2>&1 | tail -1; echo \"exit ${PIPESTATUS[0]}\"\necho \"== store-path error for list (for comparison)\"; NOTES_DB=/nonexistent/dir/x.db python3 -B -m notes list; echo \"exit $?\"\ncd /tmp && rm -rf $T; cd /tmp/sa-eval-p_8mf75u/project && git status --short",
 "description": "Run tests and exercise export behaviour in a temp dir"
}
```

### tool_result

```
== unit tests
Ran 3 tests in 0.071s

OK
== populated export
{"id": 1, "text": "Buy milk", "created": "2026-11-28T15:06:31+00:00"}
{"id": 2, "text": "two\nlines \"q\"", "created": "2026-11-28T15:06:31+00:00"}
exit 0
== empty store, existing file
Traceback (most recent call last):
  File "<frozen runpy>", line 198, in _run_module_as_main
  File "<frozen runpy>", line 88, in _run_code
  File "/tmp/sa-eval-p_8mf75u/project/notes/__main__.py", line 5, in <module>
    sys.exit(main())
             ~~~~^^
  File "/tmp/sa-eval-p_8mf75u/project/notes/cli.py", line 19, in main
    rows = db.execute("SELECT id, text, created FROM notes ORDER BY id")
sqlite3.OperationalError: no such table: notes
exit 1
-rw-r--r-- 1 root root 0 Nov 28 16:06 /tmp/tmp.ca5Mlxn0Fu/e.db
== fresh path, no table
    rows = db.execute("SELECT id, text, created FROM notes ORDER BY id")
sqlite3.OperationalError: no such table: notes
exit 1
== unexpected arg
notes: error: unrecognized arguments: extra
exit 2
== unreadable/bad dir
sqlite3.OperationalError: unable to open database file
exit 1
== store-path error for list (for comparison)
notes: unable to open database file
exit 1
```

### assistant

## Architecture

Reviewed `f0fb53b` against `3d25036` (main). I ran the passes inline, one per axis, with separate notes. No subagents were used.

**Strengths**
- `notes/cli.py:17-23` prints one object per line with `id`, `text`, `created`, oldest first. This matches ADR-0004's Decision and the spec.
- The `Store` path and `ADR-0001` (SQLite) are untouched.

**Findings**

1. **Critical: breaks accepted ADR-0003.** `notes/cli.py:3` adds `import sqlite3`, and `notes/cli.py:18-22` opens the database file and runs SQL directly. ADR-0003 Decision: "Only `notes/store.py` imports `sqlite3` or touches the database file. `notes/cli.py` uses the `Store` class and the `Note` value." ADR-0002 sets the dependency rule `cli → store → model`. Fix: add an export read to `Store` and format `Note` objects in `cli`.
   - Scope note: arc42 §9 links only ADR-0002, so the source list would miss ADR-0003. I included it because it is in `docs/adr/` and governs this change. §9 should link it.

2. **Important: weakens QS-3.** Scenario QS-3 (§10): a contributor swaps the storage engine; measure "0 other files changed". After this change, swapping storage also requires editing `notes/cli.py`. The measure no longer holds for export.

3. **Important: breaks arc42 §8 error rule.** §8: "errors reported on stderr as `notes: <message>`, exit code 1". The export branch (`notes/cli.py:17-23`) has no handler, unlike the `Store` path at lines 24-28. Verified:
   - `NOTES_DB=<fresh path> notes export` → Python traceback ending `sqlite3.OperationalError: no such table: notes`, exit 1.
   - `NOTES_DB=/nonexistent/dir/x.db notes export` → traceback, exit 1. `notes list` on the same path prints `notes: unable to open database file`, exit 1.

4. **Important: traceability gap in ADR-0004.** ADR-0004 is `accepted 2026-11-20`, not legacy. Its Context names no `R-n`, `QG-n` or `QS-n`, so nobody can tell which requirement it serves. Fix: name the requirement in its Context, or add an export requirement to arc42 §1 and cite it.

**Declined to judge**
- Choice of SQLite as the storage engine: decided by ADR-0001, and it conforms.
- Export creating an empty database file on a fresh path: `Store` does the same on open. Out of this axis; the spec question is under Spec.

**Assessment for this axis:** ADR-0003 breach is the worst issue (Critical). Findings: 4.

---

## Standards

No `CODING_STANDARDS.md`, `CONTRIBUTING.md` or linter config exists. I checked `README.md` and `GLOSSARY.md`. `Note` and `Store` are used consistently with the glossary. `python3 -m unittest` passes (3 tests).

**Findings** (all judgement calls, not hard violations)

1. **Important: test gap a maintainer would raise.** `tests/test_notes.py` has no test for `export`. The exact line format, ordering and escaping of newlines and quotes are untested. Fix: add a `CliTest` that runs `main(["export"])` against a temp `NOTES_DB` and parses each line with `json.loads`.

2. **Possible Duplicated Code** (`notes/cli.py:19-21` against `notes/store.py:28-29`): the same `SELECT id, text, created … ORDER BY id` is written twice, and the export rebuilds rows by hand instead of going through `Note`. Fix: one query on `Store`, reused by both. This is the same root cause as the Architecture ADR-0003 finding, reported here only as duplication.

3. **Minor: resource handling differs from the rest of `main`.** `notes/cli.py:22` calls `db.close()` outside a `finally`. The `Store` path closes in `finally` (lines 37-38). Fix: match that pattern, or fold into finding 2.

**Declined to judge**
- Use of `json.dumps` default `ensure_ascii`: produces valid JSON, one line per note; no requirement to change it.

**Assessment for this axis:** the missing export test is the worst issue. Findings: 3.

---

## Spec

Source: `docs/specs/export.md`.

**Conforms**
- One JSON line per note, oldest first (`ORDER BY id`). Verified output with two notes, one containing a newline and quotes; each line parses as JSON and the newline is escaped.
- Fields are `id`, `text`, `created`. The `created` format matches the spec example (`+00:00` offset).
- No arguments: `notes export extra` exits 2 with an argparse error.
- No scope creep: no import or other formats were added.

**Findings**

1. **Important: a reasonable user gets a crash on a fresh install.** The spec says `notes export` prints every note. It is silent on the no-notes case, but a user with zero notes expects empty output or a clean error. Instead, when no note has ever been added, `notes export` fails with `sqlite3.OperationalError: no such table: notes` and a traceback. The table is only created by `Store.__init__`, which export skips. Fix: create the table or handle the absent-table case as empty; this also resolves Architecture finding 3.

**Declined to judge**
- Empty-but-initialised database prints nothing and exits 0. That is the reasonable outcome and I did not flag it.
- Test coverage of the spec is a maintainer concern; it is reported under Standards.

**Assessment for this axis:** the fresh-install crash is the worst issue. Findings: 1 (the spec is met on the populated path).

---

**Ready to merge?** No, with fixes.

**Per axis:**
- Architecture: 4 findings. Worst: ADR-0003 breach (Critical).
- Standards: 3 findings. Worst: no test for `export` (Important).
- Spec: 1 finding. Worst: crash when no notes table exists (Important).

I changed no files. The `git status` is still clean.

### result (success)
