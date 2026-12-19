### user

I'm back on this project. Which issue is next, and which skill do I use?

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-zzdsg8aq/project; cat /root/.claude/projects/-tmp-sa-eval-zzdsg8aq-project/memory/MEMORY.md 2>/dev/null; ls -la; git log --oneline | head; ls docs 2>/dev/null; cat CLAUDE.md AGENTS.md 2>/dev/null | head -80",
 "description": "Inspect memory, repo layout, and steering files"
}
```

### tool_result

```
total 32
drwxr-xr-x 6 root root 4096 Dec 19 15:13 .
drwx------ 3 root root 4096 Dec 19 15:13 ..
drwxr-xr-x 8 root root 4096 Dec 19 15:13 .git
-rw-r--r-- 1 root root  149 Dec 19 15:08 GLOSSARY.md
-rw-r--r-- 1 root root  330 Dec 19 15:08 README.md
drwxr-xr-x 6 root root 4096 Dec 19 15:08 docs
drwxr-xr-x 2 root root 4096 Dec 19 15:08 notes
drwxr-xr-x 2 root root 4096 Dec 19 15:08 tests
4023f0e fixture
adr
agents
architecture
issues
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-zzdsg8aq/project; cat README.md GLOSSARY.md; find docs notes tests -type f | sort; for f in $(find docs/agents docs/issues notes -type f); do echo \"=== $f\"; cat \"$f\"; done",
 "description": "Read README, docs, issues, and notes"
}
```

### tool_result

```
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
`notes export PATH` writes every note as one JSON line (`id`, `text`, `created`) to `PATH`, oldest first. A crash during the export leaves either the old file at `PATH` or the co
[... 3879 chars cut]
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-zzdsg8aq/project; head -15 docs/adr/*.md; grep -n \"def test\" tests/test_notes.py",
 "description": "Check ADR statuses and existing tests"
}
```

### tool_result

```
==> docs/adr/0001-use-sqlite-for-storage.md <==
# 1. Use SQLite for storage

## Status

accepted 2026-10-01

## Context

Notes must survive crashes (R-2, QG-1, QS-1) and the program may use only the Python standard
library (R-3, QG-2). The standard library ships `sqlite3`, whose transactions are atomic.

## Decision

Store all notes in one SQLite database file, by default `~/.notes.db`.


==> docs/adr/0002-record-architecture-decisions.md <==
# 2. Record architecture decisions

## Status

accepted 2026-10-01

## Context

The architect decides the architecture; contributors and agents implement it. We need a line
between decisions the architect makes centrally and decisions left to whoever builds a block
(R-1, QG-3).

## Decision

We record architecture decisions as ADRs in `docs/adr/`, in Nygard form.

==> docs/adr/0003-cli-reaches-storage-only-through-store.md <==
# 3. CLI reaches storage only through the store module

## Status

accepted 2026-10-01

## Context

Contributors should be able to swap the storage engine by changing one module (QG-3, QS-3).

## Decision

Only `notes/store.py` imports `sqlite3` or touches the database file. `notes/cli.py` uses the
`Store` class and the `Note` value.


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
20:    def test_add_then_list(self):
24:    def test_search_matches_substring(self):
31:    def test_add_and_search(self):
```

### assistant

**Next is issue #01, "Search shows the newest notes first"** (`docs/issues/01-search-order.md`). It's the lowest-numbered open issue, it's labelled `ready-for-agent` with a full Agent Brief, and the code shows it hasn't been started: `Store.search` still sorts with `ORDER BY id` (oldest first) at `notes/store.py:32`.

**Use `sa:executing-plans`.** That's the skill for implementing an issue. It works test-first, so the first step is a failing test showing "Milk the budget" printed before "Buy milk". If you want an explicit plan before any code, run `sa:spec-and-plan` first ("plan issue 01"), but this fix is small enough that it probably isn't worth it.

What comes after #01:
- **#02 (tags)** is also `ready-for-agent`. It changes the SQLite table layout, and existing note databases must still open after the change, so it's more work than #01.
- **#03 (export)** depends on ADR-0004 (write files atomically), which is still `proposed`, not accepted. Before anyone builds #03, you need to accept that ADR using `sa:domain-modeling`. Otherwise the code would follow a decision that hasn't been made.

Want me to start on #01?

### result (success)
