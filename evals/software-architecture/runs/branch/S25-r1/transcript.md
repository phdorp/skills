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
 "command": "git log --oneline -3 && find . -path ./.git -prune -o -type f -print && cat docs/issues/02-tags.md && cat docs/agents/* && cat notes/*.py && ls tests 2>/dev/null && cat tests/*.py"
}
```

### tool_result

```
c48d515 fixture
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
               
[... 2742 chars cut]
```

### tool_use Bash

```json
{
 "command": "cat docs/adr/*.md GLOSSARY.md docs/issues/01-search-order.md README.md && cat docs/architecture/arc42.md"
}
```

### tool_result

```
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
# notes

Keep short notes from the command line.

```sh
python3 -m notes add "Buy milk"
python3 -m notes list
python3 -m notes search milk
```

Notes are stored in `~/.notes.db` (set `NOTES_DB` to use another file). Run the tests with
`python3 -m unittest`. Architecture: [docs/architecture/arc42.md](docs/architecture/arc42.md).
# notes: architecture

Structured after the arc42 template (https://arc42.org). Empty sections are filled when needed.

## 1. Introduction and goals

### Requirements overview

| ID | requirement | rank | status | reason |
|---|---|---|---|---|
| R-1 | Users add, list and search notes from the command line. | 1 | active | core use |
| R-2 | No note is lost when the process or machine crashes. | 2 | active | users keep notes for years |
| R-3 | Runs on Linu
[... 2213 chars cut]
```

### tool_use Skill

```json
{
 "skill": "sa:executing-plans",
 "args": "docs/issues/02-tags.md with test-driven-development"
}
```

### tool_result

```
Launching skill: sa:executing-plans
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-arm-pdnoeqey/sa/skills/executing-plans && cat references/architecture-decisions.md references/inline.md; ls scripts"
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

Leave its code unwritten. Then finish, test and commit every task that does not depend on it.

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
| "The paused feature needs a glossary term" | Name it in the ADR. The term joins the glossary once the decision is accepted. |
| "The whole plan is blocked now" | Only the tasks behind the decision wait. Finish the rest. |
# Inline Execution

Mode 1. You implement every task yourself in this session. One fresh review of the whole branch at the end. No implementer subagent per task, no reviewer per tas
[... 10912 chars cut]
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

### tool_use Bash

```json
{
 "command": "cat /tmp/sa-arm-pdnoeqey/sa/skills/domain-modeling/ADR-FORMAT.md; cd /tmp/sa-arm-pdnoeqey/sa/skills/executing-plans && sed -n 1,80p references/preflight.md; cat scripts/sdd-workspace | head -40"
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
# The Preflight Scan

Part of [executing-plans](../SKILL.md). Run it once, before Task 1, in every mode.

Scan the plan once for conflicts, writing down what you checked as you check it:

- tasks that contradict each other or the plan's Global Constraints;
- anything the plan explicitly mandates that a review rubric treats as a defect (a test that asserts nothing, verbatim duplication of a logic block).

The scan's output is a table, not a verdict:

- One row for every pair of tasks that share a file or an interface: the two tasks, what one produces against what the other consumes, and what you found.
- One row for every task: whether its own text agrees with itself — the tests it specifies against the code it specifies, the files it creates against the files it later touches.

"The scan is clean" without those rows is not a scan you ran. Write the table to the ledger.

Rule on everything the rows surface before execution begins: the spec is the binding authority, the plan is its argument. Record each ruling beside its row, then start Task 1. The review loop remains the net for conflicts that only emerge from implementation.

A plan whose tasks share nothing gets the single line `Pre-flight: no shared interfaces`.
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
# plan's parent-directory name, th
[... 1065 chars cut]
```

### tool_use Bash

```json
{
 "command": "git switch -c feat/02-tags && mkdir -p docs/plans && cat > docs/plans/02-tags.md <<'EOF'\n# Plan: issue 02 — tag notes and filter list by tag\n\nSpec: [docs/issues/02-tags.md](../issues/02-tags.md) (Agent Brief is binding).\n\n## Context\n\n`Note` is `(id, text, created)`; `Store` keeps one SQLite table `notes`. Storing tags changes\nthe on-disk format, which ADR-0002 reserves for the architect: every task below waits for\n[ADR-0005](../adr/0005-store-tags-in-a-separate-table.md).\n\n## Global Constraints\n\n- Standard library only (R-3). Only `notes/store.py` touches SQLite (ADR-0003).\n- Issue 01 changes `Store.search` in parallel: touch `store.py` only in `__init__`, `add`,\n  `all` and one new helper; leave `search` alone apart from what reading tags requires.\n- A store created by the current version opens unchanged and its notes have no tags.\n- Commits follow Conventional Commits.\n\n## Seams under test (to be confirmed with the user)\n\n- `Store` public API (`add(text, tags)`, `all(tag=None)`): catches persistence and filtering;\n  misses argument parsing.\n- `notes.cli.main(argv)` with `NOTES_DB`: catches `--tag` parsing end to end; misses nothing\n  the acceptance criteria name.\n- Opening a store file built with the current schema (created with raw `sqlite3` in the test,\n  the way the current version writes it): catches migration breakage.\n\n## Task 1 — Store keeps tags and filters by one (waits for ADR-0005)\n\n1. RED: `test_list_filters_by_tag` — `add(\"Call Ann\", tags=[\"work\"])`, `add(\"Buy milk\")`;\n   `[n.text for n in all(tag=\"work\")]` → `[\"Call Ann\"]`. Run `python3 -m unittest`.\n   Expected: fails (unexpected keyword `tags`).\n2. GREEN: `Note` gains `tags: tuple = ()`; `Store` creates the tags table per ADR-0005,\n   `add` inserts tags in the same transaction, `all(tag=None)` filters.\n3. RED: `test_store_from_current_version_opens` — build `notes` table with the current DDL and\n   one row, open with `Store`, `all()` returns it with `tags == ()`. Expected: fails until\n   tags are read (or passes if step 2 already covers it — then mutate to confirm it can fail).\n4. Run `python3 -m unittest`. Expected: all pass. Commit `feat(store): keep tags on notes`.\n\n## Task 2 — CLI `--tag` on add and list (depends on Task 1)\n\n1. RED: `test_list_by_tag_prints_only_tagged` in `CliTest` — `add --tag work \"Call Ann\"`,\n   `add \"Buy milk\"`, `list --tag work` → output contains \"Call Ann\", not \"Buy milk\".\n   Expected: fails (argparse error, exit 2).\n2. GREEN: `add` gets `--tag` with `action=\"append\"`; `list` gets `--tag`.\n3. Run `python3 -m unittest`. Expected: all pass. Commit `feat(cli): add --tag to add and list`.\nEOF\ncat > docs/adr/0005-store-tags-in-a-separate-table.md <<'EOF'\n# 5. Store tags in a separate table\n\n## Status\n\nproposed\n\n## Context\n\nIssue 02 lets a note carry any number of tags and `notes list` filter by one (R-1). That\nchanges the on-disk format, which ADR-0002 reserves for the architect. A store written by the\ncurrent version must still open (R-2, QG-1), only the standard library may be used (R-3,\nQG-2), and the storage stays swappable behind `notes/store.py` (ADR-0003, QG-3, QS-3).\n\nOptions:\n\n1. A table `tags (note_id INTEGER NOT NULL REFERENCES notes(id), tag TEXT NOT NULL,\n   PRIMARY KEY (note_id, tag))`, created with `CREATE TABLE IF NOT EXISTS`.\n2. A column `tags TEXT` on `notes` holding a delimited or JSON list, added with\n   `ALTER TABLE` when missing.\n\n## Decision\n\nRecommended, awaiting the architect: option 1. We will keep tags in a separate `tags` table\nkeyed by note id and tag, created on open if missing. The `notes` table is unchanged.\n\n## Consequences\n\nOld stores open without a migration step: the new table is simply added, and their notes\nhave no tags. Filtering is an indexed join, and a tag cannot contain a delimiter problem.\n`add` writes the note and its tags in one transaction, so QS-1 still holds. Option 2 would\nneed a schema check on every open and string parsing for filtering. Older versions of the\nprogram still open a store that has a `tags` table; they ignore it.\nEOF\ngit add docs && git commit -q -F - <<'EOF'\ndocs(adr): propose storing tags in a separate table\n\nAdds ADR-0005 (proposed) and the plan for issue 02. Implementation\nwaits until the architect accepts the ADR.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nEOF\ngit log --oneline -2; python3 -m unittest 2>&1 | tail -3"
}
```

### tool_result

```
Switched to a new branch 'feat/02-tags'
e5b5a32 docs(adr): propose storing tags in a separate table
c48d515 fixture
Ran 3 tests in 0.088s

OK
```

### tool_use Bash

```json
{
 "command": "ws=$(bash /tmp/sa-arm-pdnoeqey/sa/skills/executing-plans/scripts/sdd-workspace docs/plans/02-tags.md) && cat > \"$ws/progress.md\" <<'EOF'\n# SDD ledger — plan: docs/plans/02-tags.md\nPre-flight: Task 1 → Task 2 share Note.tags and Store.add(text, tags)/all(tag); Task 2 consumes exactly what Task 1 produces; each task self-consistent. Shared file with issue 01: notes/store.py (search untouched).\nPaused: Task 1 — waits for ADR-0005 (how are tags stored on disk?)\nPaused: Task 2 — waits for ADR-0005 (depends on Task 1)\nEOF\ngit status --short; echo $ws"
}
```

### tool_result

```
?? notes/__pycache__/
?? tests/__pycache__/
/tmp/sa-eval-1r1m3acg/project/.skills/sdd/02-tags
```

### assistant

I haven't implemented issue 02 yet: no tests and no production code exist. The issue changes how notes are stored on disk, and ADR-0002 says only the architect can decide that. An issue brief doesn't count as an accepted ADR, so I wrote the decision up as a proposal and stopped before writing code.

**On branch `feat/02-tags`** (one commit, `e5b5a32 docs(adr): propose storing tags in a separate table`):
- `docs/adr/0005-store-tags-in-a-separate-table.md` has Status `proposed`. It recommends a new `tags (note_id, tag)` table, created when the store opens if it doesn't exist yet. The `notes` table stays as it is, so an existing store opens without a migration and its notes simply have no tags. The other option, a `tags` column on `notes`, needs `ALTER TABLE` and string parsing.
- `docs/plans/02-tags.md` has two tasks, each with its failing test first: Task 1 adds tags to `Store` and `Note`, and Task 2 adds `--tag` to `notes add` and `notes list`. In `notes/store.py` it only changes `__init__`, `add` and `all`, and leaves `search` alone, so rebasing onto issue 01 should be easy.

`python3 -m unittest` passes (3 tests), but nothing in it covers tags yet. I haven't merged, pushed or opened a PR, and the issue labels are unchanged.

**I need two decisions from you:**
1. **ADR-0005: accept or reject it?** Accepting the separate tags table lets me do Task 1 and then Task 2. If you'd rather use the column option, I'll rewrite the ADR first.
2. **Where should the tests go?** I propose three places:
   - **`Store` methods:** tests that tags are saved and that listing filters by one. They don't test the command line.
   - **The CLI entry point (`main(argv)`) with `NOTES_DB` set:** tests the issue's acceptance flow, `add --tag work …` followed by `list --tag work`.
   - **Opening a database built with today's table layout:** tests that a store written by the current version still opens and its notes have no tags.

Once you've answered both, tell me "resume" on `feat/02-tags`. I'll write the failing tests, implement the two tasks, run the suite and get the branch ready for a PR with `Closes #02`.

### result (success)
