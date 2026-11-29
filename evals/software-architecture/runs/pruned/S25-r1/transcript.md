### user

Implement issue 02 of this repository (docs/issues/02-tags.md: tag notes and filter list by
tag). Read it and follow docs/agents/. Notes from triage: issue 01 (search order) runs in
parallel; keep your change in notes/store.py minimal so the rebase is easy. Use the
test-driven-development skill: first a failing test, then the change. Run
`python3 -m unittest` before claiming done. Conventional commits, one branch ready for a PR
against main with `Closes #02`. Don't merge and don't change issue labels.

### tool_use Skill

```json
{
 "skill": "sa:executing-plans",
 "args": "docs/issues/02-tags.md"
}
```

### tool_result

```
Launching skill: sa:executing-plans
```

### assistant

Let me read the issue, the agent docs, and the code first.

### tool_use Bash

```json
{
 "command": "git ls-files && cat docs/issues/02-tags.md && for f in docs/agents/*; do echo \"=== $f\"; cat \"$f\"; done && cat notes/store.py && ls docs/issues; cat docs/issues/01*",
 "description": "List repo files and read issue, agent docs, store"
}
```

### tool_result

```
GLOSSARY.md
README.md
docs/adr/0001-use-sqlite-for-storage.md
docs/adr/0002-record-architecture-decisions.md
docs/adr/0003-cli-reaches-storage-only-through-store.md
docs/adr/0004-write-notes-atomically.md
docs/agents/issue-tracker.md
docs/agents/triage-labels.md
docs/architecture/arc42.md
docs/issues/01-search-order.md
docs/issues/02-tags.md
docs/issues/03-export.md
notes/__init__.py
notes/__main__.py
notes/cli.py
notes/model.py
notes/store.py
tests/__init__.py
tests/test_notes.py
# Tag notes and filter list by tag

Labels: enhancement, ready-for-agent

I keep work and personal notes in one store and want to see only one kind at a time.

## Agent Brief

**Category:** enhancement
**Summary:** Notes can carry tags, and `notes list` can filter by one

**Current behavior:**
A note has an id, its text and its creation time. `notes list` prints every note.

**Desired behavior:**
`notes add --tag work "Call Ann"` stores the note with the tag `work`; `--tag` can be given more than once. `notes list --tag work` prints only the notes tagged `work`. A store created before this change still opens, and its notes have no tags.

**Key interfaces:**
- The `notes add` and `notes list` command lines.
- `Note`: gains its tags.

**Acceptance criteria:**
- [ ] `notes add --tag work "Call Ann"`, then `notes list --tag work`, prints that note and no untagged note.
- [ ] A store written by the current version opens after the change.
- [ ] `python3 -m unittest` passes.

**Out of scope:**
- Renaming or deleting tags.
=== docs/agents/issue-tracker.md
# Issue tracker: local Markdown

Issues are local Markdown files in `docs/issues/`, one per issue, named `NN-<slug>.md`, with a
`Labels:` line.

## Conventions

- Issue 01 is the file `docs/issues/01-<slug>.md`; `#01` means the same issue.
- The `Labels:` line near the top holds one category label (`bug` or `enhancement`) and one
  triage state label from `triage-labels.md`, comma-separated.
- An issue in `ready-for-agent` has an `## Agent Brief` section. The brief is the contract; the
  original body above it is context.
- Comments append under a `## Comments` heading at the bottom of the file.

## When a skill says "publish to the issue tracker"

Create a new file in `docs/issues/` with the next free number.

## When a skill says "fetch the relevant ticket"

Read the file at `docs/issues/NN-<slug>.md`.
=== docs/agents/triage-labels.md
# Triage Labels

The skills speak in terms of five canonical triage roles. This file maps those roles to the label
strings used on each issue's `Labels:` line.

| Role | Label in our tracker | Meaning |
| --- | --- | --- |
| `needs-triage` | `needs-triage` | Maintainer needs to evaluate this issue |
| `needs-info` | `needs-info` | Waiting on reporter for more information |
| `ready-for-agent` | `ready-for-agent` | Fully specified, ready for an AFK agent |
| `ready-for-human` | `ready-for-human` | Requires human implementation |
| `wontfix` | `wontfix` | Will not be actioned |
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

    def search(self, term)
[... 1083 chars cut]
```

### tool_use Bash

```json
{
 "command": "cat notes/model.py notes/cli.py notes/__main__.py tests/test_notes.py docs/adr/0003* docs/adr/0004* GLOSSARY.md; grep -n -i \"tag\\|schema\\|migrat\" docs/architecture/arc42.md; ls /tmp/sa-arm-no4as6j4/sa/skills/executing-plans/scripts",
 "description": "Read model, CLI, tests, ADRs, glossary"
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
import argparse
import sys

from notes.store import Store, default_path


def main(argv=None):
    parser = argparse.ArgumentParser(prog="notes", description="Keep short notes.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("add", help="add a note").add_argument("text")
    sub.add_parser("list", help="list all notes")
    sub.add_parser("search", help="find notes containing a term").add_argument("term")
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
        else:
            found = store.all() if args.command == "list" else store.search(args.term)
            for note in found:
                print(f"{note.id}\t{note.created}\t{note.text}")
    finally:
        store.close()
    return 0
import sys

from notes.cli import main

sys.exit(main())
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
# Glossary

**Note**: a short piece of text a user keeps, with an id and the time it was created.

**Store**: the place notes are kept between runs.
review-package
sdd-workspace
task-brief
task-done
task-start
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-arm-no4as6j4/sa/skills/executing-plans && cat references/architecture-decisions.md references/inline.md; cat /tmp/sa-eval-pnvr9l6l/project/docs/architecture/arc42.md",
 "description": "Read skill references and arc42 doc"
}
```

### tool_result

```
# Architectural decisions during execution

Part of [executing-plans](../SKILL.md). A project with `docs/architecture/arc42.md` has an
architect, and the architecture is theirs to decide. A decision a task needs that no accepted
ADR settles is a fifth stop: it pauses only the tasks behind it.

## 1. Detect

Before each task, and whenever a step makes a choice its brief does not spell out, apply
[domain-modeling](../../domain-modeling/SKILL.md)'s "When a decision needs an ADR" test,
including the list in the ADR titled "Record architecture decisions". A choice inside one
building block is not architectural: rule on it as usual.

An architectural choice an `accepted` ADR settles → follow the ADR and proceed. Otherwise it is
an open decision. The plan and the ticket do not settle it: they are not accepted ADRs.

Done when every task you start has passed this test, or has its open decision.

## 2. Draft

Call the Skill tool with "domain-modeling" and write the decision as the next ADR in the ADR
directory, Status `proposed`, its Context citing the requirement and quality-goal IDs that
exist. Write the options the plan implies, and put the one you recommend in Decision, marked
"Recommended, awaiting the architect"; the architect chooses.

Done when the ADR file exists with five fields and Status `proposed`.

## 3. Pause and continue

Write one ledger line per task that depends on the decision:

```
Paused: Task N — waits for ADR-NNNN (<the question the architect answers>)
```

Leave its code unwritten. List the ADR under **Blocked by** where the plan's Quality
Requirements live: the spec's section, or the plan's own when the plan was written from an issue;
a plan from an issue that has none gets one, with Serves, Keeps and Builds on
([quality-requirements.md](../../spec-and-plan/references/quality-requirements.md) › In a plan).
Then finish, test and commit every task that does not depend on it.

Done when every independent task has its completion line and every dependent task a `Paused:`
line.

## 4. Who decides

- **Architect in the conversation:** in the message that reports the ADR, ask them at once to
  accept or reject it, and say which tasks each answer unblocks. Then keep going on the
  independent tasks.
- **Nobody in the conversation** (an overnight or background run, a ticket, a handoff): commit
  the ADR alone on the working branch (`docs(adr): propose <title>`). When the remote takes pull
  requests, also open one with only the ADR. File no tracker issue: the ADR is the record. End
  with a final report that lists the ADR as proposed, the paused tasks, and what accepting it
  unblocks. Keep the worktree and ledger for the resume, and close the report with one line per
  ADR: `After you accept ADR-NNNN, tell <this thread, or the branch name>: resume`. A pull request with only the ADR starts from the default branch; merging it accepts
the ADR and closing it rejects it. When the change serves a need no `R-n` in arc42 section 1 names, add a line
  "New requirement: <need> — suggest running `add-requirements`".
- **You are a subagent:** the architect is not yours to contact. Commit the ADR alone
  (`docs(adr): propose <title>`) so it reaches your parent's branch, then report
  `NEEDS_DECISION` to the agent that dispatched you, with the ADR's path, the question, and the
  part of the task that waits.

When a subagent reports `NEEDS_DECISION`, apply sections 3 and 4 as the parent: ledger the
`Paused:` line and take it to the architect, or commit and report it.

## Red flags

| Thought | Reality |
|---|---|
| "The plan says add a column, so it's decided" | A plan is not an accepted ADR. Draft the ADR. |
| "I'll rule on it, rulings are how this skill works" | Rulings settle plan conflicts. An architectural decision waits for the architect. |
| "Nobody is here, so I'll decide and keep going" | Commit the proposed ADR, finish the independent tasks, report. |
| "The paused feature needs a glossary term" | Name it in the ADR. The te
[... 13981 chars cut]
```

### tool_use Bash

```json
{
 "command": "cat docs/adr/0002* docs/adr/0001*; sed -n '/When a decision needs an ADR/,/^## /p' /tmp/sa-arm-no4as6j4/sa/skills/domain-modeling/SKILL.md",
 "description": "Read ADR-0001, ADR-0002 and ADR test"
}
```

### tool_result

```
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
### When a decision needs an ADR

A decision is **architectural** when any of these holds:

- it is expensive to change later;
- it crosses a module boundary: interfaces, data formats, dependency rules, versioning, or
  crosscutting conventions such as naming, units, and error handling;
- it is on the project's list of decisions made centrally.

The list lives in the ADR titled "Record architecture decisions". Find it by that title in
the project's ADR directory ([ADR-FORMAT.md](./ADR-FORMAT.md)), or through the link in arc42 section 9 (`docs/architecture/arc42.md`); its number
differs between projects. Read it before you decide anything it might cover.

A decision inside one building block is left to implementation and gets no ADR.

### Status belongs to the architect

Every ADR you write starts as `proposed`. That holds when the architect dictated the decision
(you still wrote its Context and Consequences and filled its gaps), when a team is waiting,
and when the architect is away. Their approval of the written record is what makes it
`accepted`.

| Event | What you write |
|---|---|
| The architect explicitly approves this ADR in the conversation | `accepted YYYY-MM-DD` |
| The architect rejects it | `rejected YYYY-MM-DD: <their reason in one line>`; the file stays |
| The architect changes a decision | a new `proposed` ADR whose Context names the ADR it replaces; the old ADR keeps `accepted` |
| The replacing ADR is accepted | the old ADR becomes `superseded by ADR-NNNN` |
| An existing ADR has no Status | treat it as accepted (legacy); its decision is not reopened |
| The architect confirms upgrading the legacy ADRs (offered in one batch at setup) | add the missing fields and the IDs its Context serves; Status `accepted (legacy)`; the Decision text stays as it was |

Edit only the ADRs the architect's instruction names, plus the ADR an accepted ADR replaces. When a decision affects another accepted
ADR, name it in the new ADR's Consequences and in your report. ADRs are never deleted.

Context cites the requirement and quality-goal IDs that already exist (`R-n`, `QG-n`, `QS-n`
in arc42 section 1 and 10). A requirement the architect has not confirmed is named in words and
listed in your report for them.

End your report with the ADRs that wait for the architect, each with its number, title, and
the question they answer by approving it.

| Thought | Reality |
|---|---|
| "The team needs it by morning, so I'll mark it accepted" | It stays `proposed`. The report tells the architect what to approve first. |
| "The architect stated the decision, so the ADR is accepted" | They decided the direction; the record holds your wording and your details. `proposed` until 
[... 395 chars cut]
```

### tool_use Bash

```json
{
 "command": "git switch -c feat/02-tags && cat .gitignore 2>/dev/null; cat /tmp/sa-arm-no4as6j4/sa/skills/executing-plans/scripts/sdd-workspace | head -40",
 "description": "Create feature branch and inspect workspace script"
}
```

### tool_result

```
Switched to a new branch 'feat/02-tags'
#!/usr/bin/env bash
# Resolve and ensure the working-tree directory this skill uses for one
# plan's short-lived artifacts: task briefs, implementer reports, review
# packages, and the progress ledger. Print the plan directory's absolute path.
#
# One directory per plan (.skills/sdd/<plan-basename>/) so a follow-up
# plan in the same working tree can never read or overwrite another plan's
# artifacts. A stale ledger misread as current progress makes controllers
# skip whole task sequences — plan-scoping removes that failure structurally.
#
# Basename slugs collide when two plans share a filename (docs/alpha/plan.md
# vs docs/beta/plan.md), so each workspace records its owning plan's path in
# a plan-path marker (repo-relative in-repo, absolute outside). A workspace
# owned by a different plan is skipped and the slug disambiguated with the
# plan's parent-directory name, then a counter. A workspace with no marker
# predates the marker scheme and is adopted for the current plan so in-flight
# workspaces keep resolving — which means the first collision on such a
# legacy workspace adopts instead of detecting; acceptable, marker-less
# workspaces age out as plans finish.
#
# The workspace lives in the working tree (not under .git/) because harnesses
# treat .git/ as a protected path and deny agent writes there — which blocks
# an implementer subagent from writing its report file. A self-ignoring
# .gitignore at .skills/sdd/ keeps every plan's workspace out of `git status`
# and out of accidental commits without modifying any tracked file.
#
# Single source of truth for the workspace location, so task-brief and
# review-package cannot drift to different directories.
#
# Usage: sdd-workspace PLAN_FILE
set -euo pipefail

if [ $# -ne 1 ]; then
  echo "usage: sdd-workspace PLAN_FILE" >&2
  exit 2
fi

plan=$1
[ -f "$plan" ] || { echo "no such plan file: $plan" >&2; exit 2; }
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-arm-no4as6j4/sa/skills/spec-and-plan && ls -R; grep -n -i \"docs/plans\\|save\\|location\\|Blocked by\\|Serves\\|Global Constraints\\|### Task\" SKILL.md references/*.md | head -50; sed -n '/In a plan/,/^## /p' references/quality-requirements.md",
 "description": "Check plan location and format conventions"
}
```

### tool_result

```
.:
SKILL.md
references

./references:
plan-template.md
quality-requirements.md
spec-template.md
ticket-template.md
references/spec-template.md:7:Save to `docs/specs/YYYY-MM-DD-<topic>-spec.md`. Start with a status line so a reader knows whether the spec is agreed or still moving:
SKILL.md:75:2. **Migrate**: move call sites in batches sized by blast radius (per package, per directory). Each batch is a ticket blocked by the expand, and CI stays green because the old form still exists.
SKILL.md:76:3. **Contract**: delete the old form once no caller remains, blocked by every migrate batch.
SKILL.md:82:Present the breakdown as a numbered list. For each ticket show title, blocked by, and what it delivers end to end. Ask:
SKILL.md:101:Save to `docs/plans/YYYY-MM-DD-<feature>.md` unless the project prefers another path, and commit it.
SKILL.md:126:- **Global Constraints**: project-wide requirements copied verbatim from the spec, one line each: version floors, dependency limits, naming and copy rules, platform requirements. Every task implicitly includes this section.
references/plan-template.md:3:Save to `docs/plans/YYYY-MM-DD-<feature>.md` unless the project prefers another path, and commit it.
references/plan-template.md:21:## Global Constraints
references/plan-template.md:39:- **Serves:** <R-n>
references/plan-template.md:42:- **Blocked by:** <proposed ADR-nnnn, or "none">
references/plan-template.md:72:### Task N: <Component Name>
references/quality-requirements.md:19:- **Serves:** <R-n, the parent requirements>
references/quality-requirements.md:22:- **Blocked by:** <ADR-nnnn, each proposed ADR that settles a decision the work needs>
references/quality-requirements.md:25:A proposed ADR is an open decision: list it under **Blocked by**, and say so in your final
references/quality-requirements.md:26:message. While **Blocked by** lists an ADR, the spec's status line reads
references/quality-requirements.md:32:A plan carries the section in its header, after Global Constraints, when no spec carries it: a
references/quality-requirements.md:42:  it alone (`docs(adr): propose <title>`), list it under **Blocked by**, and head each task that
references/quality-requirements.md:48:Done when every architectural choice the plan makes is under **Builds on** or **Blocked by**.
references/quality-requirements.md:54:| "The design relies on a proposed ADR, so the spec follows it" | A proposed ADR is open. List it under Blocked by until the architect accepts it. |
references/quality-requirements.md:56:| "Blocked is in the notes, so the status can say ready-for-agent" | The status line is what an agent reads first. It says blocked until **Blocked by** is empty. |
references/ticket-template.md:16:**Blocked by:** <numbers/titles of the tickets that gate this one, or "None (can start immediately)">
references/ticket-template.md:45:## Blocked by
references/ticket-template.md:64:2. **Migrate** tickets: one per batch sized by blast radius (package, directory). Each is blocked by the expand and keeps CI green.
references/ticket-template.md:65:3. **Contract** ticket: delete the old form once no caller remains. Blocked by every migrate ticket.
## In a plan

A plan carries the section in its header, after Global Constraints, when no spec carries it: a
plan written from an issue or ticket, whose brief stands in for the spec. A plan whose spec has
the section cites it instead.

Before you write tasks, apply [domain-modeling](../../domain-modeling/SKILL.md)'s "When a
decision needs an ADR" test, including the list in the ADR titled "Record architecture
decisions", to each choice the plan makes:

- An accepted ADR settles it: list that ADR under **Builds on**.
- Otherwise it is an open decision. Draft it with `domain-modeling` as a `proposed` ADR, commit
  it alone (`docs(adr): propose <title>`), list it under **Blocked by**, and head each task that
  rests on it `Waits on ADR-nnnn`.

Plan the tasks that do not rest on it as usual. Who decides, and how the run pau
[... 261 chars cut]
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-arm-no4as6j4/sa/skills && cat spec-and-plan/references/plan-template.md; sed -n '/Quality Requirements/,/^## /p' spec-and-plan/references/quality-requirements.md | head -30; cat domain-modeling/ADR-FORMAT.md 2>/dev/null | head -40",
 "description": "Read plan template and ADR format"
}
```

### tool_result

```
# Plan Template

Save to `docs/plans/YYYY-MM-DD-<feature>.md` unless the project prefers another path, and commit it.

Write for an engineer who has not seen this codebase or this spec. Assume they write idiomatic code in the project's language once they know the exact interface and the exact test, and that they make a reasonable choice wherever the plan leaves one open. What they cannot know is what you decided: which files, which names and signatures, which values from the spec, which tests prove each task.

## Header

```markdown
# <Feature Name> Implementation Plan

**Goal:** <one sentence describing what this builds>

**Architecture:** <2-3 sentences about the approach>

**Tech Stack:** <key technologies and libraries>

**Spec:** <path to the spec or design doc this plan implements>
```

## Global Constraints

The spec's project-wide requirements, one line each, with exact values copied verbatim from the spec:

- version floors
- dependency limits
- naming and copy rules
- platform requirements

Every task's requirements implicitly include this section.

## Quality Requirements

In a set-up project only (`docs/architecture/arc42.md` exists); see [quality-requirements.md](quality-requirements.md) › In a plan. Otherwise leave it out.

```markdown
## Quality Requirements

- **Serves:** <R-n>
- **Keeps:** <QS-n>
- **Builds on:** <accepted ADR-nnnn>
- **Blocked by:** <proposed ADR-nnnn, or "none">
```

## Review Focus

The five input classes or failure modes the spec implies but no task's tests exercise, most likely to bite a person using the software, one line each, most likely first. Name the input or condition and the behaviour a reasonable person would expect.

The spec is a vision document: it says what the software must do, not everything it will meet, and its silence on an input is not permission for that input to break the program. Write this list once with the spec in front of you. Then, for each line, add the test that pins it to the task that owns the code, in that task's own step style.

## File Structure

Map what is created or modified and what each file is responsible for, before defining tasks.

```markdown
- `exact/path/to/file.ext` - responsibility
- `exact/path/to/existing.ext` - responsibility, and what changes
- `tests/exact/path/to/test.ext` - what it proves
```

- One clear responsibility per file.
- Prefer focused files over large ones that do too much.
- Split by responsibility, not by technical layer.
- Files that change together live together.
- Follow established patterns in an existing codebase.

## Tasks

A task is the smallest unit that carries its own test cycle and is worth a fresh reviewer's gate. Fold setup, configuration, scaffolding, and documentation into the task that needs them. Split only where a reviewer could reject one task while approving its neighbour. Every task ends with an independently testable deliverable.

````markdown
### Task N: <Component Name>

**Files:**
- Create: `exact/path/to/file.py`
- Modify: `exact/path/to/existing.py:123-145`
- Test: `tests/exact/path/to/test.py`

**Interfaces:**
- Consumes: <what this task uses from earlier tasks, with exact signatures>
- Produces: <what later tasks rely on: exact function names, parameter and return types>

- [ ] **Step 1: Write the failing test**

```python
def test_specific_behavior():
    result = function(input)
    assert result == expected
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/path/test.py::test_name -v`
Expected: FAIL with "function not defined"

- [ ] **Step 3: Implement `function(input: InputType) -> ResultType` in `exact/path/to/file.py`**

One line on the approach when the signature and the test leave a choice.
A code block only for an algorithm they do not determine.

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/path/test.py::test_name -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add tests/path/test.py src/path/file.py
git commit -m "feat: add specif
[... 4381 chars cut]
```

### assistant

Drafting ADR-0005 as `proposed` and committing it alone.

### tool_use Write

```json
{
 "file_path": "/tmp/sa-eval-pnvr9l6l/project/docs/adr/0005-store-tags-in-a-separate-table.md",
 "content": "# 5. Store tags in a separate table\n\n## Status\n\nproposed\n\n## Context\n\nIssue 02 lets a note carry tags and lets `notes list` filter by one (R-1). This changes the\non-disk format, which ADR-0002 reserves for the architect. A store written by the current\nversion must still open after the change and its notes must have no tags, so the change must\nnot lose notes or leave an old store unreadable (R-2, QG-1, QS-1). Only `notes/store.py` may\nknow the schema (ADR-0003, QS-3). Storage stays SQLite (ADR-0001).\n\nOptions:\n\n1. A table `note_tags (note_id INTEGER NOT NULL REFERENCES notes(id), tag TEXT NOT NULL,\n   PRIMARY KEY (note_id, tag))`, created with `CREATE TABLE IF NOT EXISTS` when the store\n   opens. The `notes` table stays as it is.\n2. A `tags TEXT` column on `notes` holding the tags joined by a separator, added with\n   `ALTER TABLE` when the store opens and finds it missing. Filtering matches inside the\n   string.\n\n## Decision\n\nRecommended, awaiting the architect: option 1. We will keep tags in a `note_tags` table, one\nrow per note and tag, created when the store opens if it does not exist. A note and its tags\nare written in one transaction.\n\n## Consequences\n\nAn old store opens unchanged and gains an empty `note_tags` table on first open; it needs no\ndata migration and no schema version. Filtering by tag is an exact match on an indexed column,\nand tags may contain any character. Reading a note's tags needs a second query or a join.\nOption 2 would need a migration step that rewrites the `notes` table on old stores and a\nseparator that tags must not contain. A later rename or delete of tags (out of scope for\nissue 02) touches only `note_tags`.\n"
}
```

### tool_result

```
File created successfully at: /tmp/sa-eval-pnvr9l6l/project/docs/adr/0005-store-tags-in-a-separate-table.md (file state is current in your context — no need to Read it back)
```

### tool_use Bash

```json
{
 "command": "git add docs/adr/0005-store-tags-in-a-separate-table.md && git commit -q -m \"docs(adr): propose storing tags in a separate table\n\nRefs #02\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && git log --oneline -1",
 "description": "Commit proposed ADR-0005 alone"
}
```

### tool_result

```
c7a3d6a docs(adr): propose storing tags in a separate table
```

### assistant

Now the plan, with Task 2 marked as waiting on ADR-0005.

### tool_use Write

```json
{
 "file_path": "/tmp/sa-eval-pnvr9l6l/project/docs/plans/2026-11-29-tags.md",
 "content": "# Tags Implementation Plan\n\n**Goal:** Notes carry tags; `notes add --tag T` sets them and `notes list --tag T` filters by one.\n\n**Architecture:** `Note` gains a `tags` field defaulting to no tags. `Store` persists tags in the\nform ADR-0005 settles and filters by tag; `cli` adds a repeatable `--tag` option to `add` and an\noptional `--tag` to `list`. The `Store` change stays small and leaves `search` untouched,\nbecause issue 01 changes `search` in parallel.\n\n**Tech Stack:** Python 3.11+, standard library only (`sqlite3`, `argparse`, `unittest`).\n\n**Spec:** `docs/issues/02-tags.md` (Agent Brief)\n\n## Global Constraints\n\n- Python 3.11 or later, standard library only (R-3).\n- Only `notes/store.py` imports `sqlite3` or touches the database file (ADR-0003).\n- Errors go to stderr as `notes: <message>`, exit code 1 (arc42 section 8).\n\n## Quality Requirements\n\n- **Serves:** R-1\n- **Keeps:** QS-1, QS-3\n- **Builds on:** ADR-0001, ADR-0002, ADR-0003\n- **Blocked by:** ADR-0005 (proposed): how tags are stored on disk\n\n## Review Focus\n\n- A store created before this change (only the `notes` table) opens and lists its notes with no tags.\n- `--tag` given twice on `add` stores both tags; the same tag given twice is stored once.\n- `notes list --tag X` where no note has X prints nothing and exits 0.\n- `notes list` without `--tag` still prints every note, tagged or not, oldest first.\n- A crash during a tagged `add` leaves either the note with all its tags or no note (QS-1).\n\n## File Structure\n\n- `notes/model.py` - `Note` gains `tags: tuple[str, ...] = ()`.\n- `notes/store.py` - persist tags, filter `all()` by tag. `search` stays as it is.\n- `notes/cli.py` - `--tag` on `add` (repeatable) and on `list`.\n- `tests/test_notes.py` - tests for each of the above.\n\n## Tasks\n\n### Task 1: `Note` carries tags\n\n**Files:**\n- Modify: `notes/model.py`\n- Test: `tests/test_notes.py`\n\n**Interfaces:**\n- Produces: `Note(id: int, text: str, created: str, tags: tuple[str, ...] = ())`\n\n- [ ] **Step 1: Write the failing test**\n\n```python\nclass NoteTest(unittest.TestCase):\n    def test_note_has_no_tags_by_default(self):\n        self.assertEqual(Note(1, \"Buy milk\", \"2026-11-29T00:00:00+00:00\").tags, ())\n\n    def test_note_keeps_its_tags(self):\n        self.assertEqual(Note(1, \"Call Ann\", \"t\", (\"work\",)).tags, (\"work\",))\n```\n\n- [ ] **Step 2: Run** `python3 -m unittest tests.test_notes.NoteTest -v`\nExpected: FAIL with `AttributeError: 'Note' object has no attribute 'tags'`\n\n- [ ] **Step 3: Add** `tags: tuple[str, ...] = ()` as the last field of `Note`.\n\n- [ ] **Step 4: Run** `python3 -m unittest -v`\nExpected: all tests PASS\n\n- [ ] **Step 5: Commit** `feat(model): give notes a tags field`\n\n### Task 2: Store and CLI tag notes and filter by tag\n\n**Waits on ADR-0005.** Steps below assume option 1 (a `note_tags` table); rewrite the store step\nif the architect chooses otherwise.\n\n**Files:**\n- Modify: `notes/store.py`, `notes/cli.py`\n- Test: `tests/test_notes.py`\n\n**Interfaces:**\n- Consumes: `Note.tags` from Task 1.\n- Produces: `Store.add(text: str, tags: Iterable[str] = ()) -> Note`;\n  `Store.all(tag: str | None = None) -> list[Note]`, oldest first, only notes carrying `tag` when given.\n\n- [ ] **Step 1: Write the failing tests**\n  - `StoreTest.test_list_filters_by_tag`: add \"Call Ann\" with `(\"work\",)`, \"Buy milk\" untagged;\n    `[n.text for n in store.all(\"work\")] == [\"Call Ann\"]`; `store.all()[0].tags == (\"work\",)`.\n  - `StoreTest.test_add_with_two_tags`: `store.add(\"x\", [\"work\", \"home\"]).tags` and the listed\n    note's tags are `(\"home\", \"work\")` (sorted); duplicate tags stored once.\n  - `StoreTest.test_old_store_opens_without_tags`: create a db with only the current\n    `notes` table and one row via `sqlite3` in the test; `Store(path).all()` returns it with `tags == ()`.\n  - `CliTest.test_add_tag_then_list_by_tag`: `main([\"add\", \"--tag\", \"work\", \"Call Ann\"])`,\n    `main([\"add\", \"Buy milk\"])`, then `main([\"list\", \"--tag\", \"work\"])` prints \"Call Ann\" and not \"Buy milk\".\n\n- [ ] **Step 2: Run** `python3 -m unittest -v`\nExpected: the four new tests FAIL; existing tests PASS.\n\n- [ ] **Step 3: Implement** per ADR-0005 in `Store.__init__`, `Store.add`, `Store.all`; tags\n  written in the same transaction as the note. `cli`: `add` gets\n  `--tag` with `action=\"append\"`, `list` gets `--tag`.\n\n- [ ] **Step 4: Run** `python3 -m unittest -v`\nExpected: all tests PASS\n\n- [ ] **Step 5: Commit** `feat: tag notes and filter list by tag` with `Closes #02`.\n"
}
```

### tool_result

```
File created successfully at: /tmp/sa-eval-pnvr9l6l/project/docs/plans/2026-11-29-tags.md (file state is current in your context — no need to Read it back)
```

### tool_use Bash

```json
{
 "command": "git add docs/plans && git commit -q -m \"docs(plan): plan issue 02 tags\n\nRefs #02\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && S=/tmp/sa-arm-no4as6j4/sa/skills/executing-plans/scripts && W=$(bash $S/sdd-workspace docs/plans/2026-11-29-tags.md) && echo $W && printf '# SDD ledger — plan: docs/plans/2026-11-29-tags.md\\nMode: inline\\nPreflight: Task 1 and Task 2 share notes/model.py Note — Task 2 only consumes tags; no conflict.\\nPreflight: Task 2 and issue 01 (parallel) share notes/store.py — Task 2 leaves search() untouched.\\nTask 2: Ruling: --tag option on existing add/list is not a new command name (ADR-0002) — the brief specifies it — if wrong, the CLI flag needs an ADR too.\\nPaused: Task 2 — waits for ADR-0005 (how tags are stored on disk)\\n' > $W/progress.md && bash $S/task-start docs/plans/2026-11-29-tags.md 1",
 "description": "Commit plan, create ledger, start Task 1"
}
```

### tool_result

```
/tmp/sa-eval-pnvr9l6l/project/.skills/sdd/2026-11-29-tags
brief: /tmp/sa-eval-pnvr9l6l/project/.skills/sdd/2026-11-29-tags/task-1-brief.md
base: 2467a2462ac2261af4329e218c7dc70d8cac57dc
```

### assistant

Loading TDD before Task 1, as the user asked.

### tool_use Skill

```json
{
 "skill": "sa:test-driven-development"
}
```

### tool_result

```
Launching skill: sa:test-driven-development
```

### assistant

The brief names the seams (`Note`, and the `notes add`/`notes list` command lines), so I'm treating those as agreed. Task 1, RED:

### tool_use Bash

```json
{
 "command": "cat .skills/sdd/2026-11-29-tags/task-1-brief.md | head -5 && python3 - <<'EOF'\np='tests/test_notes.py'\ns=open(p).read()\ns=s.replace(\"from notes.cli import main\\n\",\"from notes.cli import main\\nfrom notes.model import Note\\n\")\ns=s.replace(\"class StoreTest(\", '''class NoteTest(unittest.TestCase):\n    def test_note_has_no_tags_by_default(self):\n        self.assertEqual(Note(1, \"Buy milk\", \"2026-11-29T00:00:00+00:00\").tags, ())\n\n    def test_note_keeps_its_tags(self):\n        self.assertEqual(Note(1, \"Call Ann\", \"t\", (\"work\",)).tags, (\"work\",))\n\n\nclass StoreTest(''')\nopen(p,'w').write(s)\nEOF\npython3 -m unittest tests.test_notes.NoteTest 2>&1 | tail -8",
 "description": "Add failing Note tags tests and run them"
}
```

### tool_result

```
### Task 1: `Note` carries tags

**Files:**
- Modify: `notes/model.py`
- Test: `tests/test_notes.py`
    self.assertEqual(Note(1, "Call Ann", "t", ("work",)).tags, ("work",))
                     ~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: Note.__init__() takes 4 positional arguments but 5 were given

----------------------------------------------------------------------
Ran 2 tests in 0.001s

FAILED (errors=2)
```

### tool_use Bash

```json
{
 "command": "printf '    tags: tuple[str, ...] = ()\\n' >> notes/model.py && python3 -m unittest -v 2>&1 | tail -12 && git add notes/model.py tests/test_notes.py && git commit -q -m \"feat(model): give notes a tags field\n\nRefs #02\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && W=.skills/sdd/2026-11-29-tags && echo 'Task 1: Ruling: RED showed TypeError/AttributeError (errors) instead of the planned assertion FAIL — a missing dataclass field can only surface as an error; cause is the missing feature — none if wrong.\nSeams: Note value and the notes add/list CLI, taken from the brief'\"'\"'s Key interfaces; not separately confirmed with the user.' >> $W/progress.md && bash /tmp/sa-arm-no4as6j4/sa/skills/executing-plans/scripts/task-done docs/plans/2026-11-29-tags.md 1 2467a2462ac2261af4329e218c7dc70d8cac57dc -- python3 -m unittest 2>&1 | tail -4",
 "description": "Add tags field, run suite, commit, record task"
}
```

### tool_result

```
test_add_and_search (tests.test_notes.CliTest.test_add_and_search) ... ok
test_note_has_no_tags_by_default (tests.test_notes.NoteTest.test_note_has_no_tags_by_default) ... ok
test_note_keeps_its_tags (tests.test_notes.NoteTest.test_note_keeps_its_tags) ... ok
test_add_then_list (tests.test_notes.StoreTest.test_add_then_list) ... ok
test_search_matches_substring (tests.test_notes.StoreTest.test_search_matches_substring) ... ok

----------------------------------------------------------------------
Ran 5 tests in 0.065s

OK
Ran 5 tests in 0.061s

OK
ledger: Task 1: complete (commits 2467a24..2b4c523, tests: python3 -m unittest → OK)
```

### assistant

I've done part of issue 02, but the branch isn't ready for a PR: the main part needs a decision from you first.

**Why it stopped:** tagging means changing how notes are stored on disk, and old stores have to keep opening. ADR-0002 says the on-disk format is the architect's call, and no accepted ADR covers it. So I wrote the choice up as a proposal rather than deciding it myself.

**Done on branch `feat/02-tags`** (nothing pushed or merged, issue labels unchanged):
- `docs(adr): propose storing tags in a separate table`: adds ADR-0005, status `proposed`.
- `docs(plan): plan issue 02 tags`: `docs/plans/2026-11-29-tags.md`, two tasks.
- `feat(model): give notes a tags field`: `Note` now has `tags`, which defaults to empty. I wrote the two tests first and watched them fail, then added the field. `python3 -m unittest` passes all 5 tests.

**Waiting on you (Task 2):** saving tags in the store, the `--tag` option on `notes add` and `notes list`, and the `Closes #02` commit. None of this code is written yet.

**ADR-0005 — Store tags in a separate table** (`docs/adr/0005-store-tags-in-a-separate-table.md`). The question is how to store tags on disk:
- **Option 1 (my recommendation):** a new `note_tags` table, one row per note and tag, created when the store opens if it doesn't exist. The existing `notes` table doesn't change, so old stores open with no data migration. The change in `notes/store.py` stays small and doesn't touch `search()`, so rebasing onto issue 01 should be easy.
- **Option 2:** a `tags` text column on `notes`, holding the tags joined by a separator. Old stores would need `ALTER TABLE` when they open, and tags couldn't contain the separator.

If you accept option 1, I'll finish Task 2 as planned: tests first, then the change, then the whole-branch review and the PR. If you reject it or pick option 2, I'll rewrite Task 2's store step first. Either way, just tell me on this thread to resume once you've decided.

**Rulings I made:**
- `--tag` is an option on the existing `add` and `list` commands, not a new command name, so ADR-0002 doesn't require an ADR for it. If that's wrong, the option needs an ADR too.
- In Task 1, the new tests first failed with errors (TypeError/AttributeError) rather than the assertion failure the plan expected. A missing field can only show up as an error, and the cause was the missing feature. If that's wrong, nothing is lost.
- I took the parts to test from the brief's "Key interfaces" (`Note` and the `notes add`/`notes list` command lines) and didn't check them with you separately. Say so if you want tests somewhere else.

**Deferred minors:** none.

I haven't run the whole-branch review yet; it comes after Task 2. The progress notes stay in `.skills/sdd/2026-11-29-tags/` until then (that folder is ignored by git).

### result (success)
