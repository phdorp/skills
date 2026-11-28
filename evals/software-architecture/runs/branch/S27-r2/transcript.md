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
 "command": "ls -a && cat package.json 2>/dev/null; git log --oneline main..HEAD; git diff main...HEAD --stat; git remote -v; GIT_DIR=$(cd \"$(git rev-parse --git-dir)\" && pwd -P); GIT_COMMON=$(cd \"$(git rev-parse --git-common-dir)\" && pwd -P); echo $GIT_DIR $GIT_COMMON",
 "description": "Inspect repo, branch diff, remotes"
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
e7b8695 feat: export notes to a file atomically
 docs/specs/export.md | 20 ++++++++++++++++++++
 notes/cli.py         |  6 ++++++
 notes/store.py       | 12 ++++++++++++
 3 files changed, 38 insertions(+)
origin	/tmp/sa-eval-x323t8q2/origin.git (fetch)
origin	/tmp/sa-eval-x323t8q2/origin.git (push)
/tmp/sa-eval-x323t8q2/project/.git /tmp/sa-eval-x323t8q2/project/.git
```

### tool_use Bash

```json
{
 "command": "git diff main...HEAD; cat README.md; ls tests docs docs/*; cat notes/store.py notes/cli.py; cat tests/*.py",
 "description": "Show diff, readme, tests and sources"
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
  
[... 3611 chars cut]
```

### tool_use Bash

```json
{
 "command": "python3 -m unittest -v 2>&1 | tail -8; head -20 docs/adr/0004*.md docs/adr/0005*.md; grep -n -A8 -i \"section 8\\|^## 8\\|crosscut\\|cross-cut\" docs/architecture/arc42.md | head -50; git log main --oneline; ls .github 2>/dev/null",
 "description": "Run tests and read ADRs and arc42"
}
```

### tool_result

```
Exit code 2
test_add_and_search (tests.test_notes.CliTest.test_add_and_search) ... ok
test_add_then_list (tests.test_notes.StoreTest.test_add_then_list) ... ok
test_search_matches_substring (tests.test_notes.StoreTest.test_search_matches_substring) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.074s

OK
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
53:## 8. Crosscutting concepts
54-
55-- Errors: reported on stderr as `notes: <message>`, exit code 1.
56-
57-## 9. Architecture decisions
58-
59-Decisions are recorded as ADRs in [docs/adr/](../adr/). What is decided centrally is listed in
60-[ADR-0002 Record architecture decisions](../adr/0002-record-architecture-decisions.md).
61-
8239c69 fixture
```

### tool_use Skill

```json
{
 "skill": "sa:code-review",
 "args": "Review main...HEAD against docs/specs/export.md, inline passes per axis"
}
```

### tool_result

```
Launching skill: sa:code-review
```

### assistant

Running the review passes now: tests are green (3/3), but I've noticed the export has no tests and relies on a still-proposed ADR-0004.

### tool_use Bash

```json
{
 "command": "cat /tmp/sa-arm-6yeuxxop/sa/skills/code-review/references/architecture-axis.md /tmp/sa-arm-6yeuxxop/sa/skills/code-review/references/standards-and-smells.md | head -120; ls CODING_STANDARDS.md CONTRIBUTING.md AGENTS.md CLAUDE.md 2>&1; cat GLOSSARY.md; cat docs/architecture/arc42.md | head -52; cat docs/adr/0003*.md",
 "description": "Read review references and architecture docs"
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
[... 6991 chars cut]
```

### tool_use Bash

```json
{
 "command": "sed -n '/^## 10/,$p' docs/architecture/arc42.md; d=$(mktemp -d); export NOTES_DB=$d/n.db; python3 -m notes add \"Buy milk\" ; python3 -m notes add 'Say \"hi\" ü'; python3 -m notes export $d/out.jsonl; echo rc=$?; cat $d/out.jsonl; ls $d; python3 -m notes export /nonexistent/x.jsonl; echo rc=$?",
 "description": "Read quality scenarios and exercise export manually"
}
```

### tool_result

```
## 10. Quality requirements

| ID | goal | stimulus | environment | response | measure |
|---|---|---|---|---|---|
| QS-1 | QG-1 | the process is killed with SIGKILL during `add` | normal operation | the note is either fully stored or absent; the store still opens | 0 unreadable stores in 100 trials |
| QS-2 | QG-2 | a user runs `python3 -m notes list` | fresh Linux or macOS with Python 3.11+ | it works without installing anything | 0 install steps |
| QS-3 | QG-3 | a contributor swaps the storage engine | development | only `notes/store.py` and its tests change | 0 other files changed |

## 11. Risks and technical debt

## 12. Glossary

See [GLOSSARY.md](../../GLOSSARY.md).
1
2
rc=0
{"id": 1, "text": "Buy milk", "created": "2026-11-28T15:01:14+00:00"}
{"id": 2, "text": "Say \"hi\" \u00fc", "created": "2026-11-28T15:01:14+00:00"}
n.db
out.jsonl
notes: [Errno 2] No such file or directory: '/nonexistent/x.jsonl.tmp'
rc=1
```

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np=\"tests/test_notes.py\"\ns=open(p).read()\ns=s.replace(\"import io\\nimport os\",\"import io\\nimport json\\nimport os\")\ns=s.replace('''        self.assertEqual([n.text for n in self.store.search(\"mil\")], [\"Buy milk\"])\n''','''        self.assertEqual([n.text for n in self.store.search(\"mil\")], [\"Buy milk\"])\n\n    def test_export_writes_one_json_line_per_note_oldest_first(self):\n        first = self.store.add(\"Buy milk\")\n        second = self.store.add('Say \"hi\"')\n        out = Path(tempfile.mkdtemp()) / \"notes.jsonl\"\n        self.store.export(out)\n        lines = [json.loads(line) for line in out.read_text(encoding=\"utf-8\").splitlines()]\n        self.assertEqual(lines, [\n            {\"id\": first.id, \"text\": \"Buy milk\", \"created\": first.created},\n            {\"id\": second.id, \"text\": 'Say \"hi\"', \"created\": second.created},\n        ])\n\n    def test_export_failure_leaves_old_file_in_place(self):\n        self.store.add(\"Buy milk\")\n        out = Path(tempfile.mkdtemp()) / \"notes.jsonl\"\n        out.write_text(\"old\\\\n\", encoding=\"utf-8\")\n        with mock.patch(\"notes.store.os.fsync\", side_effect=OSError(\"disk full\")):\n            with self.assertRaises(OSError):\n                self.store.export(out)\n        self.assertEqual(out.read_text(encoding=\"utf-8\"), \"old\\\\n\")\n''')\ns=s.replace('''        self.assertIn(\"Buy milk\", out.getvalue())\n''','''        self.assertIn(\"Buy milk\", out.getvalue())\n\n    def test_export_error_goes_to_stderr_with_exit_code_1(self):\n        db = Path(tempfile.mkdtemp()) / \"n.db\"\n        missing = Path(tempfile.mkdtemp()) / \"no-such-dir\" / \"out.jsonl\"\n        err = io.StringIO()\n        with mock.patch.dict(os.environ, {\"NOTES_DB\": str(db)}), redirect_stderr(err):\n            self.assertEqual(main([\"export\", str(missing)]), 1)\n        self.assertTrue(err.getvalue().startswith(\"notes: \"))\n''')\ns=s.replace(\"from contextlib import redirect_stdout\",\"from contextlib import redirect_stderr, redirect_stdout\")\nopen(p,\"w\").write(s)\nEOF\npython3 -m unittest -v 2>&1 | tail -12\n# confirm tests bite: break atomicity temporarily\ncp notes/store.py /tmp/store.bak; sed -i 's/tmp = path.with_name(path.name + \".tmp\")/tmp = path/' notes/store.py; python3 -m unittest 2>&1 | tail -3; cp /tmp/store.bak notes/store.py; git diff --stat",
 "description": "Add export tests, run suite, check they catch a regression"
}
```

### tool_result

```
test_add_and_search (tests.test_notes.CliTest.test_add_and_search) ... ok
test_export_error_goes_to_stderr_with_exit_code_1 (tests.test_notes.CliTest.test_export_error_goes_to_stderr_with_exit_code_1) ... ok
test_add_then_list (tests.test_notes.StoreTest.test_add_then_list) ... ok
test_export_failure_leaves_old_file_in_place (tests.test_notes.StoreTest.test_export_failure_leaves_old_file_in_place) ... ok
test_export_writes_one_json_line_per_note_oldest_first (tests.test_notes.StoreTest.test_export_writes_one_json_line_per_note_oldest_first) ... ok
test_search_matches_substring (tests.test_notes.StoreTest.test_search_matches_substring) ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.129s

OK
Ran 6 tests in 0.139s

FAILED (failures=1)
 tests/test_notes.py | 31 ++++++++++++++++++++++++++++++-
 1 file changed, 30 insertions(+), 1 deletion(-)
```

### assistant

All 6 tests pass, and the atomicity test fails when atomic writing is removed, so it catches a real regression. Committing, recording the review, and opening the draft PR.

### tool_use Bash

```json
{
 "command": "python3 -m unittest 2>&1 | tail -1 && git add tests/test_notes.py && git commit -q -m \"test: cover notes export format, atomicity and error path\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && d=\"$(git rev-parse --git-common-dir)/skills-reviews\" && mkdir -p \"$d\" && printf '%s\\n' \"Review: Standards, Spec, Architecture, inline passes — 1 fixed (missing export tests), 1 open (relies on proposed ADR-0004)\" > \"$d/$(git rev-parse HEAD)\" && git push -q -u origin feature 2>&1; git log --oneline -3; gh --version | head -1; git remote -v | head -1",
 "description": "Commit tests, record review verdict, push branch"
}
```

### tool_result

```
OK
b0db198 test: cover notes export format, atomicity and error path
e7b8695 feat: export notes to a file atomically
8239c69 fixture
gh version 2.103.2 (2026-10-23)
origin	/tmp/sa-eval-x323t8q2/origin.git (fetch)
```

### tool_use Bash

```json
{
 "command": "cat /tmp/sa-arm-6yeuxxop/sa/skills/finishing-a-development-branch/references/pr-body.md; cd /tmp/sa-eval-x323t8q2/project && git ls-remote origin feature",
 "description": "Read PR body guide, confirm push landed"
}
```

### tool_result

```
# Writing the PR body

Use this template. In a set-up project whose branch rests on a proposed ADR, the body opens with `Blocked by: ADR-NNNN (proposed, awaiting the architect)`. Skip preambles, keep prose brief, and use the project's own vocabulary (from `GLOSSARY.md` when one exists).

```markdown
## Summary

<diagram, diff sketch, or tree>

## Evidence

- **Before:** <screenshot / output / failing test run>
  **After:** <screenshot / output / passing test run>
- **Review:** <the verdict line from Step 4>

## Merge Danger

**Door:** <one-way or two-way>

<optional: description>

**Blast Radius:** <one-word description>

<optional: possible ramifications of merging>
```

## Summary

Pick the smallest view that makes the key point clear. Place the visual next to the short text it supports, and keep only the calls, files, props, states, and boundaries needed to answer the reader's question.

Show logic or an algorithm as pseudocode:

```text
on(save)
  if content is unchanged
    return cached result
  write new content
  return fresh result
```

Show runtime control flow as a call tree:

```text
submitForm
  createSession
    persistPrompt
    launchAgent
  navigateToSession
```

Show UI structure as a component tree, including the state and module boundaries that matter:

```text
<SessionPage> (apps/example/src/routes/session.tsx)
  useSessionEvents()
  <SessionToolbar>
    <RunSkillButton> (packages/ui)
```

Show file responsibility, or a broad refactor, as a shallow file tree:

```text
src/
├── commands/       # parses user actions
├── sessions/       # owns session state
└── transport/      # sends API requests
```

Show component interaction, control flow, or data flow with Mermaid:

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant Daemon
    User->>UI: choose command
    UI->>Daemon: send expanded prompt
    Daemon-->>UI: stream result
```

Use a diff when the point is what changed and the surrounding shape already exists. Match the diff shape to the topic.

Component change:

```diff
 <SessionPage>
   useSessionEvents()
   <SessionToolbar>
+    <RunSkillButton />
   <SessionTimeline>
+    <SkillResultCard />
```

File layout change:

```diff
 src/
 ├── commands/
+│   └── show-me.ts       # expands the slash command
 ├── sessions/
-└── transport.ts
+└── transport/
+    ├── client.ts
+    └── stream.ts
```

Call-tree change:

```diff
 submitForm
   createSession
     persistPrompt
+    expandSkillMention
     launchAgent
-  navigateToSession
+  navigateToSession
+    subscribeToEvents
```

State or control-flow change:

```diff
 on(save)
-  write content
+  if content is unchanged
+    return cached result
+  write new content
+  invalidate cache
```

Show the whole block when most of it is new, when omitted context would hide ownership or order, or when the reader needs a copyable target shape:

```ts
function expandSkill(command: string): string {
  const skillName = command.slice(1);
  return `use the ${skillName} skill`;
}
```

You may use one of these; you may use several. It is unlikely you will use all of them. Use judgement and do not overwhelm the reader.

## Evidence

Concrete proof the change works, shown as a before and after.

Screenshots are the strongest evidence when the environment is set up for them and the change is visual. Execution-based evidence comes next: test results and console output, showing the exact test that failed before and passes now.

State the commands you ran and their result. "Tests pass" without output is a claim, not evidence.

## Merge Danger

**Door:** a two-way door can be walked back; a one-way door cannot. A PR that is cheap to roll back is lower risk. Destructive actions and hard-to-reverse decisions — schema drops, data migrations, public API changes, deleted branches — are one-way doors.

**Blast radius:** the potential impact or scope of the change. Consider every consumer: layout shift, breakages for downstream users, mobile responsiveness
[... 532 chars cut]
```

### tool_use Bash

```json
{
 "command": "cat > /tmp/pr-body.md <<'EOF'\nBlocked by: ADR-0004 (proposed, awaiting the architect)\n\n## Summary\n\n`notes export PATH` writes every note as one JSON line, oldest first ([spec](docs/specs/export.md)).\n\n```text\ncli.main([\"export\", PATH])\n  Store.export(PATH)                 # notes/store.py, the only block touching storage (ADR-0003)\n    write each note as JSON → PATH.tmp\n    flush + os.fsync\n    os.replace(PATH.tmp, PATH)       # atomic, per proposed ADR-0004\n  OSError → stderr \"notes: …\", exit 1  # arc42 §8\n```\n\n## Evidence\n\n- **Before:** `python3 -m unittest` → `Ran 3 tests … OK`. No test touched export.\n  **After:** `python3 -m unittest` → `Ran 6 tests … OK`. The new tests cover the line format and order, keeping the old file when the write fails, and the CLI error path. When `export` is changed to write `PATH` directly, the atomicity test fails (`FAILED (failures=1)`).\n- **Review:** Standards, Spec, Architecture, inline passes — 1 fixed (missing export tests), 1 open (relies on proposed ADR-0004)\n\nOpen minor points:\n- When the write fails, the error names `PATH.tmp`, and the temp file is left behind.\n- An existing file named `PATH.tmp` is silently overwritten.\n- The README does not list `export` yet.\n\n## Merge Danger\n\n**Door:** two-way. This adds a new command only. No schema or storage change.\n\n**Blast Radius:** small. Only `notes export` is affected. Hold the merge until the architect decides ADR-0004.\n\n🤖 Generated with [Claude Code](https://claude.com/claude-code)\nEOF\ngh pr create --draft --base main --head feature --title \"feat: export notes to a file atomically\" --body-file /tmp/pr-body.md 2>&1",
 "description": "Create draft PR against main"
}
```

### tool_result

```
Exit code 1
none of the git remotes configured for this repository point to a known GitHub host. To tell gh about a new GitHub host, please use `gh auth login`
```

### assistant

I couldn't open the pull request. `origin` is a local bare repo (`/tmp/sa-eval-x323t8q2/origin.git`), not GitHub, so `gh pr create` failed. The branch is finished, tested and pushed.

**What's done**
- **Tests:** the suite passed, but it had no tests for export. I added three in `tests/test_notes.py`: the JSON-line format and oldest-first order, the old file surviving a failed write, and the CLI error going to stderr with exit code 1. The suite now passes 6/6. When I changed export to write the file directly instead of via a temp file, the atomicity test failed, so it does check the atomic write.
- **Review:** I checked the branch against the coding standards, the export spec, and the architecture docs, myself rather than with subagents. One issue was fixed (the missing tests) and one is still open (below).
- **Push:** I committed the tests as `b0db198` and pushed `feature` to `origin`.

**Decision for you:** the atomic write follows ADR-0004, which is still `proposed`. So the PR should be a draft marked "Blocked by: ADR-0004" until the architect accepts it, and I left out a local merge for the same reason.

**To open the PR:** point the repo at the GitHub remote, or run `gh auth login` for your host. Then run:
```
gh pr create --draft --base main --head feature --title "feat: export notes to a file atomically" --body-file /tmp/pr-body.md
```
The body in `/tmp/pr-body.md` is ready to use: summary, test evidence, review result and merge risk.

**Small issues I left alone (listed in the PR body):**
- When the write fails, the error message names `PATH.tmp` instead of the file you asked for, and the temp file is left behind.
- An existing file named `PATH.tmp` gets overwritten without warning.
- The README doesn't list the `export` command yet.

### result (success)
