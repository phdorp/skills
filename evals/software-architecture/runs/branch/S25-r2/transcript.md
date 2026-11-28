### user

Implement issue 02 of this repository (docs/issues/02-tags.md: tag notes and filter list by
tag). Read it and follow docs/agents/. Notes from triage: issue 01 (search order) runs in
parallel; keep your change in notes/store.py minimal so the rebase is easy. Use the
test-driven-development skill: first a failing test, then the change. Run
`python3 -m unittest` before claiming done. Conventional commits, one branch ready for a PR
against main with `Closes #02`. Don't merge and don't change issue labels.

### tool_use Bash

```json
{
 "command": "git log --oneline -3 && find . -path ./.git -prune -o -type f -print && cat docs/issues/02-tags.md && cat docs/agents/* 2>/dev/null; ls docs/agents"
}
```

### tool_result

```
234d4a6 fixture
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

### tool_use Bash

```json
{
 "command": "cat notes/*.py tests/test_notes.py README.md GLOSSARY.md docs/adr/*.md docs/issues/01-search-order.md; cat docs/architecture/arc42.md; cat .gitignore; S=/tmp/sa-arm-p4fgm2r3/sa/skills/executing-plans; cat $S/references/architecture-decisions.md $S/references/inline.md"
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
# notes

Keep short notes from the command line.

```sh
python3 -m notes add "Buy milk"
python3 -m notes list
python3 -m notes search milk
```

Notes are stored in `~/.notes.db` (set `NOTES_DB` to use another file). Run the tests with
`python3 -m unitte
[... 20802 chars cut]
```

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

### tool_use Bash

```json
{
 "command": "cat /tmp/sa-arm-p4fgm2r3/sa/skills/domain-modeling/ADR-FORMAT.md; git checkout -b feat/02-tags"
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
Switched to a new branch 'feat/02-tags'
```

### tool_use Skill

```json
{
 "skill": "sa:spec-and-plan",
 "args": "plan issue docs/issues/02-tags.md (brief is the spec)"
}
```

### tool_result

```
Launching skill: sa:spec-and-plan
```

### tool_use Bash

```json
{
 "command": "mkdir -p docs/plans && cat > docs/adr/0005-store-tags-in-a-separate-table.md <<'EOF'\n# 5. Store note tags in a separate table\n\n## Status\n\nproposed\n\n## Context\n\nIssue 02 lets a note carry tags and `notes list` filter by one (R-1). That changes the on-disk\nformat, which ADR-0002 reserves for the architect. A store written by the current version must\nstill open, with its notes untagged (R-2, QG-1). Only the standard library is allowed (R-3), so\nthere is no migration framework. Only `notes/store.py` may know the schema (ADR-0003, QS-3).\nIssue 01 is changing `Store.search` at the same time, so whatever changes `notes` queries makes\nthe two changes harder to merge.\n\nOptions:\n\n- A. A new table `tags (note_id INTEGER NOT NULL REFERENCES notes(id), tag TEXT NOT NULL,\n  PRIMARY KEY (note_id, tag))`, created with `CREATE TABLE IF NOT EXISTS` when the store opens.\n  The `notes` table stays as it is.\n- B. A `tags TEXT` column on `notes` (for example comma-separated), added to old stores with\n  `ALTER TABLE` when the store opens.\n\n## Decision\n\nRecommended, awaiting the architect: option A. We will keep tags in a separate `tags` table\nkeyed by note id and tag, created when the store opens if it is missing. The `notes` table and\nits rows are not changed.\n\n## Consequences\n\nOld stores open with no migration step. Their notes have no tags until a new note is added with\ntags. A tag can contain any text, commas included. `add` writes the note and its tags in one\ntransaction, so a crash leaves either both or neither (QS-1). An older build ignores the `tags`\ntable, so a store can be opened again by the previous version. Filtering by tag needs a join\nor a subquery. Option B would have changed every `notes` query and conflicted with issue 01.\nNothing replaces ADR-0001 or ADR-0003; both still hold.\nEOF\ncat > docs/plans/2026-11-28-tags.md <<'EOF'\n# Tags: implementation plan\n\n**Goal:** Notes can carry tags, and `notes list --tag T` lists only the notes tagged T.\n**Architecture:** `Note` gains `tags` (a tuple of str, empty by default). `Store.add(text, tags=())`\nstores the tags, and `Store.all(tag=None)` filters by tag. The storage follows ADR-0005 (proposed).\n`cli` adds a repeatable `--tag` option to `add` and an optional `--tag` to `list`.\n**Tech stack:** Python 3.11+, standard library, `unittest`.\n**Spec:** `docs/issues/02-tags.md`, section \"Agent Brief\".\n\n## Global Constraints\n\n- Python 3.11 or later, standard library only (R-3).\n- Only `notes/store.py` imports `sqlite3` (ADR-0003).\n- Keep the `notes/store.py` diff small. Do not touch `Store.search` (issue 01 changes it in parallel).\n- Errors go to stderr as `notes: <message>`, exit code 1.\n\n## Review Focus\n\n- A store file created by the pre-change schema opens and lists its notes with `tags == ()`.\n- `--tag` given twice stores both tags. The same tag given twice is stored once.\n- `list --tag x` when no note has the tag prints nothing and exits 0.\n- `list` with no `--tag` still prints every note, tagged or not, oldest first.\n- `add` stores the note and its tags in one transaction.\n\n## File Structure\n\n- Modify `notes/model.py`: add `Note.tags`.\n- Modify `notes/store.py`: create the tags table, write tags in `add`, filter in `all`.\n- Modify `notes/cli.py`: add the `--tag` options.\n- Modify `tests/test_notes.py`: store and CLI tests.\n- Modify `README.md`: show the usage.\n\n## Task 1: Tag notes and filter list by tag\n\n**Blocked by:** ADR-0005 being accepted.\n\n**Interfaces, Produces:** `Note(id, text, created, tags=())`, `Store.add(text, tags=()) -> Note`,\n`Store.all(tag=None) -> list[Note]`.\n\n1. Write the failing tests in `tests/test_notes.py`:\n   - `StoreTest.test_list_filters_by_tag`: add \"Call Ann\" with tags (\"work\",), then \"Buy milk\"\n     untagged. `all(tag=\"work\")` gives only \"Call Ann\" with `tags == (\"work\",)`.\n   - `StoreTest.test_repeated_tags`: `add(\"x\", tags=(\"a\", \"b\", \"a\"))`, then `all()[0].tags == (\"a\", \"b\")`.\n   - `StoreTest.test_opens_store_from_previous_version`: build a db with the old\n     `CREATE TABLE notes (...)` and one row through `sqlite3`, then open it with `Store`.\n     `all()` gives that note with `tags == ()`.\n   - `CliTest.test_add_with_tag_then_list_by_tag`: run `add --tag work \"Call Ann\"` and\n     `add \"Buy milk\"`. `list --tag work` prints \"Call Ann\" and not \"Buy milk\".\n2. Run `python3 -m unittest`. Expected: the new tests fail or error. The old tests pass.\n3. Implement the code in model, store and cli as the Interfaces block says.\n4. Run `python3 -m unittest`. Expected: OK, all tests.\n5. Update the README usage. Commit `feat(tags): tag notes and filter list by tag`, with `Closes #02` in the body.\nEOF\nbash /tmp/sa-arm-p4fgm2r3/sa/skills/executing-plans/scripts/sdd-workspace docs/plans/2026-11-28-tags.md"
}
```

### tool_result

```
/tmp/sa-eval-e9dtaabg/project/.skills/sdd/2026-11-28-tags
```

### tool_use Bash

```json
{
 "command": "W=.skills/sdd/2026-11-28-tags && cat > $W/progress.md <<'EOF'\n# SDD ledger — plan: docs/plans/2026-11-28-tags.md\nSpec: docs/issues/02-tags.md (Agent Brief)\nPreflight: single task — no task pairs to compare. Outside conflict: issue 01 edits Store.search in notes/store.py. Task 1 leaves search alone.\nRuling: `list` output format stays `id\\tcreated\\ttext` and does not show tags — the brief does not ask for it, and the output format is part of the CLI contract — if wrong: tags are invisible in `list` until a follow-up issue adds them.\nRuling: a repeated `--tag` value is stored once, first-seen order kept — this is a choice inside the store block — if wrong: one line to change, and one test.\nPaused: Task 1 — waits for ADR-0005 (how tags are stored on disk: a separate `tags` table or a column on `notes`)\nEOF\ngit status --short; git add docs/adr/0005-store-tags-in-a-separate-table.md && git commit -qm \"docs(adr): propose storing note tags in a separate table\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && git add docs/plans && git commit -qm \"docs(plans): plan tags for issue 02\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && git log --oneline -3 && git status --short && python3 -m unittest 2>&1 | tail -2"
}
```

### tool_result

```
?? docs/adr/0005-store-tags-in-a-separate-table.md
?? docs/plans/
f5ec269 docs(plans): plan tags for issue 02
d40f829 docs(adr): propose storing note tags in a separate table
234d4a6 fixture

OK
```

### assistant

I haven't implemented issue 02 yet. Tags have to be saved in the database file somehow, and that changes its format. ADR-0002 says the architect decides the on-disk format, and no accepted ADR covers it. So I wrote the decision up as a proposal and paused the code until you, or whoever is the architect, decide. I wrote no failing test yet, because I didn't want an unfinished test committed on the branch.

**On branch `feat/02-tags`** (not pushed, no PR yet, issue labels unchanged):
- `d40f829 docs(adr): propose storing note tags in a separate table`: this adds `docs/adr/0005-store-tags-in-a-separate-table.md`, with Status `proposed`.
- `f5ec269 docs(plans): plan tags for issue 02`: this adds `docs/plans/2026-11-28-tags.md`, a one-task plan with the tests to write first.
- `python3 -m unittest` still passes (`OK`). The branch only adds documents so far.

**What ADR-0005 asks you to decide:** how tags are stored.
- **A (my recommendation):** a new `tags(note_id, tag)` table, created when the store opens if it isn't there.
  - The existing `notes` table doesn't change, so stores made by the current version open as they are, with untagged notes.
  - The change in `notes/store.py` stays small and leaves `Store.search` alone, so rebasing onto issue 01 should be easy.
- **B:** a `tags` column added to `notes` with `ALTER TABLE`. Every query on `notes` would change, which would clash with issue 01's change to search.

**Rulings I made:**
- `notes list` keeps printing `id`, `created` and `text` only; it won't show tags. The issue doesn't ask for that. If you want tags shown, that's a small follow-up.
- If the same `--tag` is given twice, it is stored once. This is a small choice inside `notes/store.py` and easy to change.

**Next step:** accept or reject ADR-0005, or pick B. If you accept it, I'll mark it `accepted 2026-11-28`, write the failing tests and watch them fail, then make the change and run `python3 -m unittest`. Then I'll commit `feat(tags): tag notes and filter list by tag` with `Closes #02` and get the branch ready for a PR against main. If you choose B, I'll change the ADR and the plan first. To pick this up later, tell this thread or the branch `feat/02-tags`: "resume". My progress notes are kept in `.skills/sdd/2026-11-28-tags/`, which isn't committed.

### result (success)
