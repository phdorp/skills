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
 "command": "cd /tmp/sa-eval-hkp0b3z1/project; cat docs/agents/issue-tracker.md 2>&1; ls -R docs .scratch .skills 2>&1 | head -80; git worktree list; git remote -v; ls",
 "description": "Read tracker doc and repo layout"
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
/tmp/sa-eval-hkp0b3z1/project  08f397a [main]
GLOSSARY.md
README.md
docs
notes
tests
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-hkp0b3z1/project; for f in docs/issues/*.md; do echo \"=== $f\"; cat $f; done; for f in docs/adr/*.md; do echo \"=== $f\"; head -15 $f; done; cat docs/agents/triage-labels.md",
 "description": "Read issues, ADR headers, triage labels"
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

## Context

The architect decides the architecture; contributors and agents implement it. We need a line
between decisions the architect makes centrally and decisions left to whoever builds a block
(R-1, QG-3).

## Decision

We record architecture decisions as ADRs in `docs/adr/`, in Nygard form.
=== docs/adr/0003-cli-reaches-storage-only-through-store.md
# 3. CLI reaches storage only through the store module

## Status

accepted 2026-10-01

## Context

Contributors should be able to swap the storage engine by changing one module (QG-3, QS-3).

## Decision

Only `notes/store.py` imports `sqlite3` or touches the datab
[... 1127 chars cut]
```

### assistant

The next issue is **#01, search newest first**, and the skill is **`sa:executing-plans`**. There's one decision only you can make: ADR-0004 is still `proposed`, and issue #03 depends on it.

**What I checked:** the tracker doc, the three issues in `docs/issues/`, the four ADRs, and the worktrees (only `main`). There's no forge remote, so there are no PRs to check. There's no `.skills/sdd/` directory, so there are no plan ledgers. No maps or specs exist, so all three issues sit in one group.

**Done:** nothing yet. The only commit is the initial `fixture`.

**In flight:** nothing. No issue is claimed, there are no PRs, and no plan is half-finished.

**Waiting on you:**
- **ADR-0004, "Write notes atomically via a temporary file and rename"**, is `proposed`. It asks whether every file the store writes should go to a temporary file in the same directory, be flushed with `os.fsync`, and then be moved into place with `os.replace`. Issue #03 (export) depends on it: one of its acceptance criteria says "as ADR-0004 decides". Accepting or rejecting it is your call, and nothing else is held up by it.

**Next:**
1. `docs/issues/01-search-order.md`: `notes search` lists newest first. It's `ready-for-agent` and nothing blocks it.
2. `docs/issues/02-tags.md`: tags, and `notes list --tag`. It's `ready-for-agent` and nothing blocks it.
3. `docs/issues/03-export.md`: export. It's `ready-for-agent`, but it should wait until you've decided ADR-0004.

Issues #01 and #02 are both unblocked, so `executing-plans` can take them together if you'd like.

Reply "go" to start on #01, or send this:

/sa:executing-plans docs/issues/01-search-order.md

### result (success)
