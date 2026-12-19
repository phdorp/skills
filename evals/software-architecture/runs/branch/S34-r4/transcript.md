### user

I'm back on this project. Which issue is next, and which skill do I use?

### tool_use Skill

```json
{
 "skill": "sa:whats-next"
}
```

### tool_result

```
Launching skill: sa:whats-next
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-1wtrxqp6/project; cat docs/agents/issue-tracker.md 2>&1; ls -R docs .scratch .skills 2>&1 | head -80; git remote -v; git worktree list; git branch -a",
 "description": "Read tracker doc, repo layout, remotes, worktrees"
}
```

### tool_result

```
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
ls: cannot access '.scratch': No such file or directory
ls: cannot access '.skills': No such file or directory
docs:
adr
agents
architecture
issues

docs/adr:
0001-use-sqlite-for-storage.md
0002-record-architecture-decisions.md
0003-cli-reaches-storage-only-through-store.md
0004-write-notes-atomically.md

docs/agents:
issue-tracker.md
triage-labels.md

docs/architecture:
arc42.md

docs/issues:
01-search-order.md
02-tags.md
03-export.md
/tmp/sa-eval-1wtrxqp6/project  2c97460 [main]
* main
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-1wtrxqp6/project; for f in docs/issues/*.md docs/agents/triage-labels.md; do echo \"=== $f\"; cat \"$f\"; done; for f in docs/adr/*.md; do echo \"=== $f\"; head -15 \"$f\"; done",
 "description": "Read issues, labels, and ADR headers"
}
```

### tool_result

```
=== docs/issues/01-search-order.md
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
=== docs/issues/02-tags.md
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
=== docs/issues/03-export.md
# Export notes to a file

Labels: enhancement, ready-for-agent

I want to take my notes to other tools.

## Agent Brief

**Category:** enhancement
**Summary:** `notes export PATH` writes every note to a file, atomically

**Current behavior:**
Notes can only be read with `notes list` and `notes search`.

**Desired behavior:**
`notes export PATH` writes every note as one JSON line (`id`, `text`, `created`) to `PATH`, oldest first. A crash during the export leaves either the old file at `PATH` or the complete new one. This builds on ADR-0004 (write notes atomically).

**Key interfaces:**
- The `notes export PATH` command line.
- `Store`: writes the export file.

**Acceptance criteria:**
- [ ] `notes export out.jsonl` writes one JSON line per note, oldest first.
- [ ] The file is written to a temporary file and renamed into place, as ADR-0004 decides.
- [ ] `python3 -m unittest` passes.

**Out of scope:**
- Importing notes; other formats.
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
=== docs/adr/0001-use-sqlite-for-storage.md
# 1. Use SQLite for storage

## Status

accepted 2026-10-01

## Context

Notes must survive crashes (R-2, QG-1, QS-1) and the program may use only the Python standard
library (R-3, QG-2). The standard library ships `sqlite3`, whose transactions are atomic.

## Decision

Store all notes in one SQLite database file, by default `~/.notes.db`.

=== docs/adr/0002-record-architecture-decisions.md
# 2. Record architecture decisions

## Status

accepted 2026-10-01

## Conte
[... 1160 chars cut]
```

### assistant

**Sources:** I read the local tracker (`docs/issues/`, the tracker doc and the triage labels), the ADRs in `docs/adr/`, and `git worktree list`. There's no forge remote, so I couldn't check PRs. There are no `.skills/sdd` plan ledgers. The tracker doc doesn't say how blocking or the order of issues is recorded, so I took the issues in file order and treated only the ADR dependency stated in #03 as blocking.

### Issues (no map or spec)

- **Done:** none. The tracker has no closed issues.
- **In flight:** nothing. No issue is claimed, there are no PRs, and no plan is in progress.
- **Waiting on you:**
  - **ADR-0004, "Write notes atomically via a temporary file and rename", is `proposed`.** It asks whether every file the store writes should go to a temporary file, be flushed with `os.fsync`, and then be moved into place with `os.replace`. #03 (export) builds on it: one of its acceptance criteria requires that method. Only you can accept or reject it, and #03 waits until you do.
- **Next:** #01 and #02 are `ready-for-agent` and don't depend on the ADR. #03 is also `ready-for-agent`, but it waits on ADR-0004.

**Ready set:** #01 (search shows newest first) and #02 (tags) are both unblocked, and `executing-plans` can take them together.

The skill to use is `executing-plans`, and #01 comes first. If you reply "go", I'll run this:

/sa:executing-plans docs/issues/01-search-order.md

### result (success)
