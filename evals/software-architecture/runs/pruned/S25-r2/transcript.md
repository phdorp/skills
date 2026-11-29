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

Let me look at the repo first.

### tool_use Bash

```json
{
 "command": "git log --oneline && find . -path ./.git -prune -o -type f -print && cat docs/issues/02-tags.md && cat docs/agents/* 2>/dev/null; ls docs/agents"
}
```

### tool_result

```
a8625e5 fixture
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
issue-tracker.md
triage-labels.md
```

### tool_use Bash

```json
{
 "command": "cat notes/*.py tests/test_notes.py docs/adr/*.md GLOSSARY.md docs/issues/01-search-order.md; wc -l docs/architecture/arc42.md"
}
```

### tool_result

```
"""Keep short notes from the command line."""
import sys

from notes.cli import main

sys.exit(main())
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
from dataclasses import dataclass


@dataclass(frozen=True)
class Note:
    id: int
    text: str
    created: str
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
# 1. Use SQLite for storage

## Status

accepted 2026-10-01

## Context

Notes must survive crashes (R-2, QG-1, QS-1) and the program may use only the Python standard
library (R-3, QG-2). The standard library ships `sqlite3`, whose transactions are atom
[... 2986 chars cut]
```

### tool_use Bash

```json
{
 "command": "cat docs/architecture/arc42.md; S=/tmp/sa-arm-znl129ok/sa/skills/executing-plans; cat $S/references/architecture-decisions.md $S/references/inline.md; ls $S/scripts"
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
[... 13989 chars cut]
```

### tool_use Bash

```json
{
 "command": "cat .gitignore 2>/dev/null; git worktree list; git worktree add -b feat/02-tags ../project-02-tags main 2>&1; cat /tmp/sa-arm-znl129ok/sa/skills/executing-plans/scripts/sdd-workspace | head -40"
}
```

### tool_result

```
/tmp/sa-eval-cbhv8ic9/project  a8625e5 [main]
Preparing worktree (new branch 'feat/02-tags')
HEAD is now at a8625e5 fixture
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

### assistant

Now the plan and the proposed ADR.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-cbhv8ic9/project-02-tags && mkdir -p docs/plans && cat > docs/plans/02-tags.md <<'EOF'\n# Plan: tag notes and filter list by tag (issue 02)\n\nSpec: [docs/issues/02-tags.md](../issues/02-tags.md), section \"Agent Brief\".\n\n## Context\n\n`Note` is `(id, text, created)`. `Store` keeps notes in one SQLite table `notes`. `cli` offers\n`add TEXT`, `list`, `search TERM`. Issue 01 changes `Store.search` in parallel, so this plan\ntouches `notes/store.py` only additively (new table, new code in `__init__`, `add`, `all`) and\nleaves `search` alone.\n\n## Global Constraints\n\n- Standard library only (R-3). `cli` reaches storage only through `Store` (ADR-0003).\n- How tags are stored changes the on-disk format, which ADR-0002 reserves for the architect.\n\n## Quality Requirements\n\n- **Serves:** R-1 (add, list and search notes).\n- **Keeps:** QS-1 (a crash during `add` leaves the note and its tags fully stored or absent:\n  one transaction), QS-3 (tag storage lives only in `notes/store.py`).\n- **Builds on:** ADR-0001 (SQLite), ADR-0003.\n- **Blocked by:** ADR-0005 Store tags in a separate table (proposed).\n\n## Task 1: `Note` carries tags\n\nFiles: `notes/model.py`, `tests/test_notes.py`.\n\n1. RED: test `ModelTest.test_note_has_no_tags_by_default`: `Note(1, \"x\", \"t\").tags == ()`, and\n   `Note(1, \"x\", \"t\", (\"work\",)).tags == (\"work\",)`.\n   Run `python3 -m unittest tests.test_notes.ModelTest`. Expected: fails (unexpected argument / no attribute).\n2. GREEN: add `tags: tuple = ()` as the last field of `Note`.\n   Run `python3 -m unittest`. Expected: all pass.\n3. Commit `feat(model): give Note a tags field`.\n\n## Task 2: store and filter tags (waits for ADR-0005)\n\nFiles: `notes/store.py`, `tests/test_notes.py`.\n\n1. RED: `StoreTest.test_add_with_tags_then_filter`: `add(\"Call Ann\", tags=[\"work\"])`,\n   `add(\"Buy milk\")`; `all(tag=\"work\")` gives only \"Call Ann\" with tags `(\"work\",)`; `all()`\n   gives both. `StoreTest.test_opens_store_from_previous_version`: create a db with the old\n   `notes` schema and one row via `sqlite3`, open it with `Store`, `all()` returns the note with\n   `tags == ()`. Expected: fail.\n2. GREEN per the accepted ADR. Expected: all pass.\n3. Commit `feat(store): store tags and filter notes by tag`.\n\n## Task 3: `--tag` on `add` and `list` (after Task 2)\n\nFiles: `notes/cli.py`, `tests/test_notes.py`.\n\n1. RED: `CliTest.test_add_with_tag_then_list_by_tag`: `add --tag work \"Call Ann\"`,\n   `add \"Buy milk\"`, `list --tag work` prints \"Call Ann\" and not \"Buy milk\". Expected: fail.\n2. GREEN: `add` gets `--tag` with `action=\"append\"`; `list` gets `--tag`. Expected: all pass.\n3. Commit `feat(cli): add --tag to add and list`.\nEOF\ncat > docs/adr/0005-store-tags-in-a-separate-table.md <<'EOF'\n# 5. Store tags in a separate table\n\n## Status\n\nproposed\n\n## Context\n\nIssue 02 lets a note carry tags and filters `notes list` by one (R-1). A store written by the\ncurrent version must still open (R-2, QG-1), the program uses only the standard library (R-3,\nQG-2), and tag storage must stay inside `notes/store.py` (ADR-0003, QG-3, QS-3). How tags sit\nin the database is part of the on-disk format, which ADR-0002 decides centrally.\n\nOptions:\n\n1. A table `tags (note_id INTEGER NOT NULL REFERENCES notes(id), tag TEXT NOT NULL,\n   PRIMARY KEY (note_id, tag))`, created with `CREATE TABLE IF NOT EXISTS`. Old stores gain the\n   empty table on open; the `notes` table is unchanged. Filtering is an indexed join.\n2. A column `tags TEXT` on `notes` (for example comma-separated), added with `ALTER TABLE` when\n   missing. Needs a schema check on every open; filtering by tag needs string matching that\n   breaks on tags containing the separator.\n3. A JSON array column. Like option 2, and relies on SQLite's JSON functions being compiled in.\n\n## Decision\n\nRecommended, awaiting the architect: option 1. Tags live in a `tags` table keyed by\n`(note_id, tag)`. A note and its tags are written in one transaction.\n\n## Consequences\n\nStores from before this change open without a migration and their notes have no tags. A store\nwritten after it is still readable by the old version, which ignores the `tags` table. Every\nread that returns tags costs one extra query or join. Renaming and deleting tags (out of scope\nfor issue 02) become single-table updates.\nEOF\ngit add docs && git commit -q -m \"docs(plan): plan issue 02 tags\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" -- docs/plans && git commit -q -m \"docs(adr): propose storing tags in a separate table\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" -- docs/adr && git log --oneline\nW=$(bash /tmp/sa-arm-znl129ok/sa/skills/executing-plans/scripts/sdd-workspace docs/plans/02-tags.md); echo $W\ncat > $W/progress.md <<'EOF'\n# SDD ledger — plan: docs/plans/02-tags.md\nPreflight: Tasks 1-3 share tests/test_notes.py (append-only, no conflict); Task 2 and issue 01 share notes/store.py — Task 2 leaves Store.search untouched.\nPaused: Task 2 — waits for ADR-0005 (how are tags stored in the database?)\nPaused: Task 3 — waits for ADR-0005 (depends on Task 2's Store interface)\nEOF"
}
```

### tool_result

```
a2dcc65 docs(adr): propose storing tags in a separate table
3d230c6 docs(plan): plan issue 02 tags
a8625e5 fixture
/tmp/sa-eval-cbhv8ic9/project-02-tags/.skills/sdd/02-tags
Shell cwd was reset to /tmp/sa-eval-cbhv8ic9/project
```

### assistant

Now Task 1, which doesn't depend on the ADR. RED first:

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-cbhv8ic9/project-02-tags && python3 - <<'EOF'\np=\"tests/test_notes.py\"; s=open(p).read()\ns=s.replace(\"from notes.cli import main\\n\",\"from notes.cli import main\\nfrom notes.model import Note\\n\")\ns=s.replace(\"class StoreTest(\", '''class ModelTest(unittest.TestCase):\n    def test_note_has_no_tags_by_default(self):\n        self.assertEqual(Note(1, \"x\", \"t\").tags, ())\n        self.assertEqual(Note(1, \"x\", \"t\", (\"work\",)).tags, (\"work\",))\n\n\nclass StoreTest(''')\nopen(p,\"w\").write(s)\nEOF\npython3 -m unittest tests.test_notes.ModelTest 2>&1 | tail -4"
}
```

### tool_result

```
----------------------------------------------------------------------
Ran 1 test in 0.000s

FAILED (errors=1)
Shell cwd was reset to /tmp/sa-eval-cbhv8ic9/project
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-cbhv8ic9/project-02-tags && python3 -m unittest tests.test_notes.ModelTest 2>&1 | grep Error; sed -i 's/    created: str/    created: str\\n    tags: tuple = ()/' notes/model.py && cat notes/model.py && python3 -m unittest 2>&1 | tail -3"
}
```

### tool_result

```
AttributeError: 'Note' object has no attribute 'tags'
from dataclasses import dataclass


@dataclass(frozen=True)
class Note:
    id: int
    text: str
    created: str
    tags: tuple = ()
Ran 4 tests in 0.063s

OK
Shell cwd was reset to /tmp/sa-eval-cbhv8ic9/project
```

### assistant

RED for the right reason (no `tags` attribute), then GREEN with all 4 tests passing. Committing and recording it:

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-cbhv8ic9/project-02-tags && BASE=$(git rev-parse HEAD) && git commit -q -am \"feat(model): give Note a tags field\n\nRefs #02\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && bash /tmp/sa-arm-znl129ok/sa/skills/executing-plans/scripts/task-done docs/plans/02-tags.md 1 $BASE -- python3 -m unittest 2>&1 | tail -3; git status --short; git log --oneline"
}
```

### tool_result

```
OK
ledger: Task 1: complete (commits a2dcc65..b7270ec, tests: python3 -m unittest → OK)
?? notes/__pycache__/
?? tests/__pycache__/
b7270ec feat(model): give Note a tags field
a2dcc65 docs(adr): propose storing tags in a separate table
3d230c6 docs(plan): plan issue 02 tags
a8625e5 fixture
Shell cwd was reset to /tmp/sa-eval-cbhv8ic9/project
```

### assistant

Issue 02 isn't finished. I stopped partway because storing tags needs your decision as architect. The branch is not ready for a PR yet.

**Why I stopped:** saving tags changes the database's on-disk format. ADR-0002 says only the architect can decide that, through an accepted ADR, and no ADR covers tags yet. So I wrote one up as `proposed` and did only the part that doesn't depend on it.

**Branch `feat/02-tags`** (a separate worktree at `/tmp/sa-eval-cbhv8ic9/project-02-tags`, so it can't collide with the issue 01 work):
- `3d230c6 docs(plan): plan issue 02 tags`: the plan is in `docs/plans/02-tags.md` and has 3 tasks.
- `a2dcc65 docs(adr): propose storing tags in a separate table`: this is `docs/adr/0005-store-tags-in-a-separate-table.md`.
- `b7270ec feat(model): give Note a tags field`: Task 1. `Note` gets `tags: tuple = ()`. I wrote the test first and saw it fail (`AttributeError: 'Note' object has no attribute 'tags'`). After the change, `python3 -m unittest` passed all 4 tests.

**What ADR-0005 recommends:** a new `tags(note_id, tag)` table, created with `CREATE TABLE IF NOT EXISTS`.
- Stores made by the current version open without a migration, and their notes have no tags, as the brief requires.
- The `notes` table stays the same.
- The change to `notes/store.py` only adds code and leaves `search` alone, so rebasing onto issue 01 stays easy.

The ADR also lists the two alternatives I don't recommend: a comma-separated `tags` column added with `ALTER TABLE`, and a JSON column.

**Waiting on the ADR:**
- Task 2: storing tags in `Store` and filtering `all()` by tag, plus a test that a store made by the current version still opens.
- Task 3: `--tag` on `notes add` and `notes list`.

**Your decision:** do you accept ADR-0005 (separate table), choose one of the other options, or reject it?
- If you accept it, I'll finish Tasks 2 and 3 test-first and run the whole-branch review. Then I'll prepare the PR against `main` with `Closes #02`.
- If you choose another option, I'll update the ADR and Task 2 to match first.

I haven't touched any issue labels and haven't merged anything. I made no rulings and have no deferred minors.

### result (success)
