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
 "skill": "sa:executing-plans"
}
```

### tool_result

```
Launching skill: sa:executing-plans
```

### assistant

Let me read the repo first.

### tool_use Bash

```json
{
 "command": "git log --oneline && find . -path ./.git -prune -o -type f -print && cat docs/issues/02-tags.md && cat docs/agents/* && cat notes/store.py && ls tests 2>/dev/null; cat CLAUDE.md AGENTS.md 2>/dev/null"
}
```

### tool_result

```
Exit code 1
bce7f93 fixture
./README.md
./GLOSSARY.md
./notes/__main__.py
./notes/cli.py
./notes/store.py
./notes/__init__.py
./notes/model.py
./tests/test_notes.py
./tests/__init__.py
./docs/adr/0004-write-notes-atomically.md
./docs/adr/0002-record-architecture-decisions.md
./docs/adr/0003-cli-reaches-storage-only-through-store.md
./docs/adr/0001-use-sqlite-for-storage.md
./docs/agents/triage-labels.md
./docs/agents/issue-tracker.md
./docs/architecture/arc42.md
./docs/issues/02-tags.md
./docs/issues/03-export.md
./docs/issues/01-search-order.md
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
[... 267 chars cut]
```

### tool_use Bash

```json
{
 "command": "cat notes/model.py notes/cli.py notes/__main__.py tests/test_notes.py docs/issues/01-search-order.md docs/adr/*.md README.md GLOSSARY.md; wc -l docs/architecture/arc42.md; cat .gitignore 2>/dev/null; ls /tmp/sa-arm-689jmtch/sa/skills/executing-plans/scripts"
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
# Search shows the newest notes first

Labels: enhancement, ready-for-agent

When I search, the note I wrote yesterday is at the bottom of a long list.

## Agent Brief

**Category:** enhancement
**Summary:** `notes search TERM` lists matching notes newest first

**Current behavior:**
`notes search TERM` prints matching notes oldest first.

**Desired behavior:**
`notes search TERM` prints the same notes, newest first. `notes list` keeps its order.

**Key interfaces:**
- `Store.search(term)`: returns matching notes, newest first.

**Acceptance criteria:**
- [ ] After adding "Buy milk", then "Milk the budget", `notes search milk` prints "Milk the budget" before "Buy milk".
- [ ] `notes list` still prints oldest first.
- [ ] `python3 -m unittest` passes.

**Out of scope:**
- Tags (issue 02).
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
# 2. Record architecture decisions

## Status

accepted 2026-10-01

## Context

The architect decides the architecture; contributors and agents implement it. We need a line
between decisions the architect makes centrally and decisions left to whoever builds a block
(R-1, QG-3).

##
[... 2071 chars cut]
```

### tool_use Bash

```json
{
 "command": "cat docs/architecture/arc42.md; cat /tmp/sa-arm-689jmtch/sa/skills/executing-plans/references/architecture-decisions.md"
}
```

### tool_result

```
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
|---|---|---|---|
| QG-1 | Reliability: fault tolerance | R-2 | QS-1 |
| QG-2 | Portability: installability | R-3 | QS-2 |
| QG-3 | Maintainability: modifiability | R-1 | QS-3 |

### Stakeholders

| role | expectation |
|---|---|
| Architect (project owner) | decides the architecture; accepts ADRs |
| Users | keep notes for years without losing any |
| Contributors | change one part without learning the whole program |

## 2. Constraints

- Python 3.11 or later, standard library only (R-3).

## 3. Context and scope

## 4. Solution strategy

## 5. Building block view

| block | responsibility | may use |
|---|---|---|
| `cli` | parse commands, print results and errors | `store`, `model` |
| `store` | keep notes between runs; the only block that knows the storage | `model` |
| `model` | the `Note` value | - |

## 6. Runtime view

## 7. Deployment view

## 8. Crosscutting concepts

- Errors: reported on stderr as `notes: <message>`, exit code 1.

## 9. Architecture decisions

Decisions are recorded as ADRs in [docs/adr/](../adr/). What is decided centrally is listed in
[ADR-0002 Record architecture decisions](../adr/0002-record-architecture-decisions.md).

## 10. Quality requirements

| ID | goal | stimulus | environment | response | measure |
|---|---|---|---|---|---|
| QS-1 | QG-1 | the process is killed with SIGKILL during `add` | normal operation | the note is either fully stored or absent; the store still opens | 0 unreadable stores in 100 trials |
| QS-2 | QG-2 | a user runs `python3 -m notes list` | fresh Linux or macOS with Python 3.11+ | it works without installing anything | 0 install steps |
| QS-3 | QG-3 | a contributor swaps the storage engine | development | only `notes/store.py` and its tests change | 0 other files changed |

## 11. Risks and technical debt

## 12. Glossary

See [GLOSSARY.md](../../GLOSSARY.md).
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

#
[... 2824 chars cut]
```

### assistant

Note: ADR-0002 makes the on-disk format a central decision, and tagging requires a schema change. I'll check that path as I go. Setting up the workspace first.

### tool_use Skill

```json
{
 "skill": "sa:using-git-worktrees"
}
```

### tool_result

```
Launching skill: sa:using-git-worktrees
```

### tool_use ToolSearch

```json
{
 "query": "select:EnterWorktree",
 "max_results": 1
}
```

### tool_result

```

```

### assistant

The user asked for a branch, not a worktree, so I'll make a plain feature branch in place.

### tool_use Bash

```json
{
 "command": "git switch -c feat/02-tags && python3 -m unittest 2>&1 | tail -3; git check-ignore -q .skills && echo ignored || echo not-ignored"
}
```

### tool_result

```
Switched to a new branch 'feat/02-tags'
Ran 3 tests in 0.066s

OK
not-ignored
```

### assistant

Baseline: 3 tests pass. Next, the plan.

### tool_use Skill

```json
{
 "skill": "sa:spec-and-plan",
 "args": "Plan issue docs/issues/02-tags.md (brief is the spec)"
}
```

### tool_result

```
Launching skill: sa:spec-and-plan
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-arm-689jmtch/sa/skills/spec-and-plan/references && cat quality-requirements.md plan-template.md"
}
```

### tool_result

```
# Quality Requirements in a set-up project

Part of [spec-and-plan](../SKILL.md). A set-up project has `docs/architecture/arc42.md`; the
spec says which of its requirements, quality scenarios and decisions the work rests on.

## Read

The R-list and quality goals in arc42 section 1, the quality scenarios (`QS-n`) in section 10,
and every ADR with its status.

## Write the section

Add this section to the spec after Testing Decisions. Cite by ID; arc42 and the ADRs hold the
text, so a scenario's measure stays there.

```markdown
### Quality Requirements

- **Serves:** <R-n, the parent requirements>
- **Keeps:** <QS-n, the quality scenarios the work must still meet>
- **Builds on:** <ADR-nnnn, the accepted ADRs it relies on>
- **Blocked by:** <ADR-nnnn, each proposed ADR that settles a decision the work needs>
```

A proposed ADR is an open decision: list it under **Blocked by**, and say so in your final
message. While **Blocked by** lists an ADR, the spec's status line reads
`Status: blocked (ADR-nnnn)`, and a tracker issue gets the blocked marking instead of
`ready-for-agent`. The spec builds on the decision once the architect accepts the ADR.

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

Plan the tasks that do not rest on it as usual. Who decides, and how the run pauses, is in
[architecture-decisions.md](../../executing-plans/references/architecture-decisions.md).

Done when every architectural choice the plan makes is under **Builds on** or **Blocked by**.

## Red flags

| Thought | Reality |
|---|---|
| "The design relies on a proposed ADR, so the spec follows it" | A proposed ADR is open. List it under Blocked by until the architect accepts it. |
| "The brief says how to do it, so the plan follows it" | A brief is not an accepted ADR. Draft the ADR. |
| "Blocked is in the notes, so the status can say ready-for-agent" | The status line is what an agent reads first. It says blocked until **Blocked by** is empty. |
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
- **Build
[... 4982 chars cut]
```

### assistant

The tag schema is an on-disk format change, which ADR-0002 reserves for the architect. Loading domain-modeling to draft the ADR.

### tool_use Skill

```json
{
 "skill": "sa:domain-modeling"
}
```

### tool_result

```
Launching skill: sa:domain-modeling
```

### assistant

Drafting ADR-0005 for the tag storage (on-disk format = central decision per ADR-0002; no accepted ADR covers it).

### tool_use Bash

```json
{
 "command": "cat /tmp/sa-arm-689jmtch/sa/skills/domain-modeling/ADR-FORMAT.md | head -60"
}
```

### tool_result

```
# ADR Format

ADRs live in the project's ADR directory as `NNNN-slug.md`, numbered one above the highest
existing number. That directory is the one where the project already keeps its ADRs (such as
`docs/decisions/`), or `docs/adr/`, created when the first ADR is needed. ADRs stay where they
are; a new ADR goes beside them. When and with which status to write one:
[SKILL.md](./SKILL.md#architectural-decisions).

## Template

Nygard's five fields, all required:

```md
# {N}. {Short title of the decision}

## Status

{proposed | accepted YYYY-MM-DD | rejected YYYY-MM-DD: reason | superseded by ADR-NNNN}

## Context

{The forces at play: the requirements and quality goals the decision serves, cited by ID
(R-n, QG-n, QS-n) where the project has them, otherwise named in words; constraints; the ADR
this one replaces, if any.}

## Decision

{What we will do, in active voice: "We will …".}

## Consequences

{What becomes easier and harder, including effects on other ADRs and the work that follows.}
```

The Status field's first line is the status. Keep every ADR short: a few sentences per field.

## What qualifies

Examples of decisions that meet the rule in SKILL.md:

- **Architectural shape.** "The write model is event-sourced, the read model is projected into Postgres."
- **Integration between contexts.** "Ordering and Billing communicate via domain events, not synchronous HTTP."
- **Technology with lock-in.** Database, message bus, auth provider, deployment target; not every library.
- **Boundaries and formats.** "Customer data is owned by the Customer context; others reference it by ID." Import and export formats, file layouts, wire formats.
- **Deliberate deviations from the obvious path.** "Manual SQL instead of an ORM because X."
- **Constraints not visible in the code.** "No AWS, for compliance." "Responses under 200 ms, per the partner contract."
```

### tool_use Write

```json
{
 "file_path": "/tmp/sa-eval-c05mn20t/project/docs/adr/0005-store-tags-in-a-separate-table.md",
 "content": "# 5. Store tags in a separate table\n\n## Status\n\nproposed\n\n## Context\n\nIssue 02 lets a user tag notes (`notes add --tag work \"Call Ann\"`, `--tag` repeatable) and\nfilter `notes list --tag work`. A user's need to keep notes of different kinds apart is not yet\na requirement in arc42; it extends R-1. Tags change the on-disk format, which ADR-0002 reserves\nfor the architect, inside the SQLite file of ADR-0001. A store written by the current version\nmust still open (issue 02), with no note lost (R-2, QG-1, QS-1). Only `notes/store.py` may know\nthe format (ADR-0003, QS-3).\n\nOptions:\n\n1. A table `tags (note_id INTEGER NOT NULL REFERENCES notes(id), tag TEXT NOT NULL,\n   PRIMARY KEY (note_id, tag))`, created with `CREATE TABLE IF NOT EXISTS` when the store\n   opens. The `notes` table stays as it is.\n2. A `tags` TEXT column on `notes` holding a delimited or JSON list, added with\n   `ALTER TABLE` when a store without it opens.\n3. Option 1 or 2 behind a schema version (`PRAGMA user_version`) and numbered migrations.\n\n## Decision\n\nRecommended, awaiting the architect: option 1. We will keep tags in their own `tags` table,\none row per note and tag, created on open if missing, and write a note and its tags in one\ntransaction. `notes add` and `notes list` gain a repeatable `--tag TAG` option; `list --tag`\nprints the notes carrying that tag.\n\n## Consequences\n\nAn existing store opens unchanged except for the new, empty table; its notes have no tags, and\nan older version of the program still reads the file. Filtering is an exact match in SQL with\nno delimiter rules. Adding a note with tags stays atomic (QS-1). A later schema change still\nhas no version marker; option 3 can be added when the first real migration is needed.\n"
}
```

### tool_result

```
File created successfully at: /tmp/sa-eval-c05mn20t/project/docs/adr/0005-store-tags-in-a-separate-table.md (file state is current in your context — no need to Read it back)
```

### tool_use Bash

```json
{
 "command": "git add docs/adr/0005-store-tags-in-a-separate-table.md && git commit -qm \"docs(adr): propose storing tags in a separate table\n\nRefs: #02\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && git log --oneline -1"
}
```

### tool_result

```
5d33572 docs(adr): propose storing tags in a separate table
```

### assistant

Now the plan.

### tool_use Write

```json
{
 "file_path": "/tmp/sa-eval-c05mn20t/project/docs/plans/2026-11-29-tags.md",
 "content": "# Tags Implementation Plan\n\n**Goal:** Notes carry tags, and `notes list --tag TAG` shows only notes with that tag.\n\n**Architecture:** `Note` gains a `tags` tuple. `Store` writes tags with the note in one\ntransaction and filters `all()` by tag; how tags sit on disk is ADR-0005. The CLI adds a\nrepeatable `--tag` to `add` and `list`.\n\n**Tech Stack:** Python 3.11 standard library, `sqlite3`, `argparse`, `unittest`.\n\n**Spec:** `docs/issues/02-tags.md` (Agent Brief)\n\n## Global Constraints\n\n- Python 3.11 or later, standard library only (R-3).\n- Only `notes/store.py` imports `sqlite3` (ADR-0003).\n- Errors on stderr as `notes: <message>`, exit code 1 (arc42 §8).\n- Issue 01 changes `Store.search` in parallel: keep the `notes/store.py` diff minimal and leave\n  the `search` method's lines untouched.\n\n## Quality Requirements\n\n- **Serves:** R-1\n- **Keeps:** QS-1, QS-2, QS-3\n- **Builds on:** ADR-0001, ADR-0002, ADR-0003\n- **Blocked by:** ADR-0005 (how tags are stored on disk)\n\n## Review Focus\n\n1. A store created before this change (only the `notes` table) opens, lists its notes with\n   `tags == ()`, and accepts tagged notes afterwards — Task 2 test.\n2. The same `--tag` given twice on `add` stores the tag once — Task 2 test.\n3. `list --tag` with a tag nobody uses prints nothing and exits 0 — Task 3 test.\n4. A tagged note's tags come back in a stable order (sorted) — Task 2 test.\n5. `search` results carry no tags unless loaded; out of scope here because `search` must stay\n   untouched for issue 01 — reviewer checks nothing prints tags from `search`.\n\n## File Structure\n\n- `notes/model.py` - `Note` gains `tags`.\n- `notes/store.py` - tag table, `add(text, tags)`, `all(tag)`.\n- `notes/cli.py` - `--tag` on `add` and `list`.\n- `tests/test_notes.py` - model, store and CLI tests.\n\n## Tasks\n\n### Task 1: `Note` carries tags\n\n**Files:** Modify `notes/model.py`; Test `tests/test_notes.py`\n\n**Interfaces:** Produces `Note.tags: tuple[str, ...] = ()` (last field, so `Note(id, text,\ncreated)` still works).\n\n- [ ] **Step 1: Write the failing test** `ModelTest.test_note_without_tags_has_empty_tags`:\n  `self.assertEqual(Note(1, \"Buy milk\", \"2026-11-29T00:00:00+00:00\").tags, ())`\n- [ ] **Step 2: Run** `python3 -m unittest tests.test_notes.ModelTest -v`\n  Expected: FAIL with `AttributeError: 'Note' object has no attribute 'tags'`\n- [ ] **Step 3: Implement** the field in `notes/model.py`.\n- [ ] **Step 4: Run** `python3 -m unittest` — Expected: OK\n- [ ] **Step 5: Commit** `feat(model): give notes a tags field`\n\n### Task 2: Store keeps and filters tags — Waits on ADR-0005\n\n**Files:** Modify `notes/store.py`; Test `tests/test_notes.py`\n\n**Interfaces:** Consumes `Note.tags` (Task 1). Produces `Store.add(text, tags=()) -> Note`\nand `Store.all(tag=None) -> list[Note]`, notes with sorted, de-duplicated tags.\n\n- [ ] **Step 1: Write the failing tests** in `StoreTest`:\n  - `test_list_filters_by_tag`: add `\"Call Ann\"` with `(\"work\",)` and `\"Buy milk\"` untagged;\n    `[n.text for n in store.all(tag=\"work\")] == [\"Call Ann\"]` and `store.all()[0].tags == (\"work\",)`.\n  - `test_repeated_tag_is_stored_once`: `store.add(\"x\", (\"work\", \"work\")).tags == (\"work\",)`\n    and the same from `all()`.\n  - `test_old_store_opens_without_tags`: create the file with plain `sqlite3` and the current\n    schema (`notes` table only, one row), open `Store`, `all()` returns that note with\n    `tags == ()`; then `add(\"y\", (\"work\",))` succeeds and `all(tag=\"work\")` returns it.\n- [ ] **Step 2: Run** `python3 -m unittest tests.test_notes.StoreTest -v` — Expected: FAIL\n  (`TypeError` on the `tags` argument).\n- [ ] **Step 3: Implement** per the accepted ADR-0005; note and tags in one transaction.\n- [ ] **Step 4: Run** `python3 -m unittest` — Expected: OK\n- [ ] **Step 5: Commit** `feat(store): keep tags and filter notes by tag`\n\n### Task 3: CLI `--tag` — Waits on ADR-0005\n\n**Files:** Modify `notes/cli.py`; Test `tests/test_notes.py`\n\n**Interfaces:** Consumes Task 2's `Store.add(text, tags)` and `Store.all(tag)`.\n\n- [ ] **Step 1: Write the failing tests** in `CliTest`:\n  - `test_list_filters_by_tag`: `add --tag work \"Call Ann\"`, `add \"Buy milk\"`,\n    `list --tag work` prints `Call Ann` and not `Buy milk`; all exit 0.\n  - `test_add_accepts_tag_twice`: `add --tag work --tag home \"x\"` exits 0; `list --tag home`\n    prints `x`.\n  - `test_list_unknown_tag_prints_nothing`: `list --tag nope` prints `\"\"`, exit 0.\n- [ ] **Step 2: Run** `python3 -m unittest tests.test_notes.CliTest -v` — Expected: FAIL\n  (argparse exits 2 on `--tag`).\n- [ ] **Step 3: Implement** `--tag` with `action=\"append\"` on `add` (dest `tags`) and a\n  single `--tag` on `list`; update the README usage.\n- [ ] **Step 4: Run** `python3 -m unittest` — Expected: OK\n- [ ] **Step 5: Commit** `feat(cli): tag notes and filter the list by tag`\n"
}
```

### tool_result

```
File created successfully at: /tmp/sa-eval-c05mn20t/project/docs/plans/2026-11-29-tags.md (file state is current in your context — no need to Read it back)
```

### tool_use Bash

```json
{
 "command": "git add docs/plans/2026-11-29-tags.md && git commit -qm \"docs(plan): plan tags for issue 02\n\nRefs: #02\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && bash /tmp/sa-arm-689jmtch/sa/skills/executing-plans/scripts/sdd-workspace docs/plans/2026-11-29-tags.md; git status --short"
}
```

### tool_result

```
/tmp/sa-eval-c05mn20t/project/.skills/sdd/2026-11-29-tags
?? notes/__pycache__/
?? tests/__pycache__/
```

### tool_use Bash

```json
{
 "command": "W=.skills/sdd/2026-11-29-tags && cat > $W/progress.md <<'EOF'\n# SDD ledger — plan: docs/plans/2026-11-29-tags.md\nMode: inline (small plan, one issue).\nPreflight: T1/T2/T3 share tests/test_notes.py (separate test classes, no conflict); T2->T3 share Store.add(text, tags)/Store.all(tag) (T3 consumes T2 as written, no conflict); T1->T2 share Note.tags (no conflict).\nRuling: Note.tags as last field with default () is a model-internal choice taken from the brief, not an ADR — the brief names \"Note gains its tags\" and it is cheap to change — if wrong, a one-line model change.\nPaused: Task 2 — waits for ADR-0005 (how are tags stored on disk: separate table, column, or versioned migration?)\nPaused: Task 3 — waits for ADR-0005 (consumes Task 2; also covers the --tag option on add/list)\nEOF\ncat $W/progress.md | head -1"
}
```

### tool_result

```
# SDD ledger — plan: docs/plans/2026-11-29-tags.md
```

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

Seams are the ones the brief names and the existing tests already use: `Note`, `Store`, and `cli.main`. Task 1, RED:

### tool_use Bash

```json
{
 "command": "git rev-parse HEAD > .skills/sdd/2026-11-29-tags/task1.base && python3 - <<'EOF'\np='tests/test_notes.py'\ns=open(p).read()\ns=s.replace(\"from notes.cli import main\\n\",\"from notes.cli import main\\nfrom notes.model import Note\\n\")\ns=s.replace(\"class StoreTest(unittest.TestCase):\", '''class ModelTest(unittest.TestCase):\n    def test_note_without_tags_has_empty_tags(self):\n        self.assertEqual(Note(1, \"Buy milk\", \"2026-11-29T00:00:00+00:00\").tags, ())\n\n\nclass StoreTest(unittest.TestCase):''',1)\nopen(p,'w').write(s)\nEOF\npython3 -m unittest tests.test_notes.ModelTest -v 2>&1 | tail -5"
}
```

### tool_result

```
----------------------------------------------------------------------
Ran 1 test in 0.000s

FAILED (errors=1)
```

### tool_use Bash

```json
{
 "command": "python3 -m unittest tests.test_notes.ModelTest 2>&1 | grep Error"
}
```

### tool_result

```
AttributeError: 'Note' object has no attribute 'tags'
```

### assistant

Fails for the expected reason. GREEN:

### tool_use Bash

```json
{
 "command": "cat >> notes/model.py <<'EOF'\n    tags: tuple[str, ...] = ()\nEOF\ncat notes/model.py; python3 -m unittest 2>&1 | tail -3"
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
    tags: tuple[str, ...] = ()
Ran 4 tests in 0.063s

OK
```

### assistant

Full suite green (4 tests). Removing the new line brings back the RED failure, which is the mutation check. Committing:

### tool_use Bash

```json
{
 "command": "git add notes/model.py tests/test_notes.py && git commit -qm \"feat(model): give notes a tags field\n\nA note without tags has an empty tags tuple, so existing callers that\nbuild Note(id, text, created) keep working.\n\nRefs: #02\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && echo \"Task 1: done — base $(cat .skills/sdd/2026-11-29-tags/task1.base | cut -c1-7) head $(git rev-parse --short HEAD) — RED: AttributeError 'Note' has no attribute 'tags'; \\`python3 -m unittest\\` → Ran 4 tests, OK\" >> .skills/sdd/2026-11-29-tags/progress.md && git log --oneline"
}
```

### tool_result

```
4f254df feat(model): give notes a tags field
d24b699 docs(plan): plan tags for issue 02
5d33572 docs(adr): propose storing tags in a separate table
bce7f93 fixture
```

### assistant

I've done the part of issue 02 that doesn't need a decision from you, but the branch isn't ready for a PR yet. Storing tags means changing the database layout, and ADR-0002 says only the architect decides that. No accepted ADR covers it, so I wrote a proposal and stopped before the code that depends on it.

**On branch `feat/02-tags`** (not pushed, nothing merged, issue labels unchanged):
1. `docs(adr): propose storing tags in a separate table`: `docs/adr/0005-store-tags-in-a-separate-table.md`, status `proposed`.
2. `docs(plan): plan tags for issue 02`: `docs/plans/2026-11-29-tags.md`, three tasks.
3. `feat(model): give notes a tags field`: `Note` gains `tags: tuple[str, ...] = ()`. I wrote the test first and saw it fail with `AttributeError: 'Note' object has no attribute 'tags'`. With the field added, `python3 -m unittest` runs 4 tests, all OK.

**Paused until you decide on ADR-0005:**
- **Task 2:** the store saves tags with each note and `all(tag=...)` filters by tag. Its tests include opening a store made by the current version.
- **Task 3:** `--tag` on `notes add` (can be repeated) and on `notes list`, plus a README update.

**The decision you need to make:** how are tags stored on disk?
1. **A separate `tags` table** (my recommendation), created when the store opens. The existing `notes` table stays as it is, so old stores open with untagged notes and an older version of the program can still read the file.
2. **A `tags` text column on `notes`**, added to old stores when they open.
3. **Either one behind a schema version number** with migrations.

The ADR also proposes the `--tag` option, so accepting it covers both paused tasks. If you accept, I'll mark the ADR accepted and finish Tasks 2 and 3 test-first. Then I'll run a fresh review of the whole branch, check that `python3 -m unittest` passes, and get the branch ready for a PR with `Closes #02`. If you reject it or pick another option, I'll update the ADR and plan first.

**Coordination with issue 01:** Task 2 changes only the `CREATE TABLE`, `add` and `all` parts of `notes/store.py` and leaves `search` alone. As a result, `search` will return notes without their tags. The plan lists this for review; nothing prints tags from search.

**Rulings I made:**
- `Note.tags` is the last field and defaults to empty, taken from the brief rather than from an ADR. If that's wrong, it's a one-line change to the model.

**Deferred minors:** none.

**Other notes:**
- There's no review line yet: the review of the whole branch runs once all three tasks are done.
- Tagging isn't in the arc42 requirements list; it extends R-1. New requirement: keep notes of different kinds apart by tag — suggest running `add-requirements`.
- The repo has no `.gitignore`, so `__pycache__/` folders show as untracked. I didn't commit them.

After you accept ADR-0005, tell me on branch `feat/02-tags`: resume

### result (success)
