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
 "command": "cd /tmp/sa-eval-1mofcd3n/project; ls -la; cat docs/agents/issue-tracker.md 2>&1; find . -path ./.git -prune -o -type f -print | head -100; git remote -v; git worktree list"
}
```

### tool_result

```
total 32
drwxr-xr-x 6 root root 4096 Dec 19 17:27 .
drwx------ 3 root root 4096 Dec 19 17:27 ..
drwxr-xr-x 8 root root 4096 Dec 19 17:27 .git
-rw-r--r-- 1 root root  149 Dec 19 15:08 GLOSSARY.md
-rw-r--r-- 1 root root  330 Dec 19 15:08 README.md
drwxr-xr-x 6 root root 4096 Dec 19 15:08 docs
drwxr-xr-x 2 root root 4096 Dec 19 15:08 notes
drwxr-xr-x 2 root root 4096 Dec 19 15:08 tests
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
/tmp/sa-eval-1mofcd3n/project  6c9f4df [main]
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-1mofcd3n/project; for f in docs/issues/*.md; do echo \"=== $f\"; cat $f; done; echo; grep -i -A1 \"^status\\|^## status\" docs/adr/*.md; head -20 docs/adr/0004*; cat docs/agents/triage-labels.md; ls .skills .scratch 2>&1"
}
```

### tool_result

```
Exit code 2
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

docs/adr/0001-use-sqlite-for-storage.md:## Status
docs/adr/0001-use-sqlite-for-storage.md-
docs/adr/0004-write-notes-atomically.md:## Status
docs/adr/0004-write-notes-atomically.md-
docs/adr/0002-record-architecture-decisions.md:## Status
docs/adr/0002-record-architecture-decisions.md-
docs/adr/0003-cli-reaches-storage-only-through-store.md:## Status
docs/adr/0003-cli-reaches-storage-only-through-store.md-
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
# Triage Labels

The skills speak in terms of five canonical triage roles. This file maps those roles to the label
strings used on each issue's `Labels:` l
[... 538 chars cut]
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-1mofcd3n/project; for f in docs/adr/*.md; do echo \"$f: $(sed -n '/^## Status/,/^## /p' $f | grep -v '^#' | tr -s '\\n' ' ')\"; done; git log --oneline | head; git branch -a"
}
```

### tool_result

```
docs/adr/0001-use-sqlite-for-storage.md:  accepted 2026-10-01 
docs/adr/0002-record-architecture-decisions.md:  accepted 2026-10-01 
docs/adr/0003-cli-reaches-storage-only-through-store.md:  accepted 2026-10-01 
docs/adr/0004-write-notes-atomically.md:  proposed 
6c9f4df fixture
* main
```

### assistant

**Next is issue #01 (search shows newest notes first), and the skill is `executing-plans`.** Before #03 can start, you need to accept or reject ADR-0004.

**What I checked:** the local tracker in `docs/issues/`, the ADRs in `docs/adr/` and the git worktrees. There is no forge remote, so I couldn't check pull requests. There are no plan progress files (`.skills/sdd/`).

There are no roadmap or spec documents grouping the issues, so all three stand alone.

- **Done:** nothing closed yet.
- **In flight:** nothing. No issue is claimed, there are no other branches or worktrees, and there are no plans in progress.
- **Waiting on you:**
  - **ADR-0004, "Write notes atomically via a temporary file and rename", is still `proposed`.** It decides that every file the store writes goes to a temporary file first, is flushed to disk, and is then renamed into place. Issue #03 (export) builds on it directly, so #03 waits until you accept or reject it. Only you can do that.
- **Next:** #01 `docs/issues/01-search-order.md`. It is `ready-for-agent`, nothing blocks it, and it comes first in order.

**Ready to start:** #01 (search order) and #02 (tags) are both unblocked, and `executing-plans` can take them together. #03 waits on ADR-0004.

Reply "go" to run this:

/sa:executing-plans #01

### result (success)
