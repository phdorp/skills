### user

/sa:wayfinder Work through the map at .scratch/work-private-notes/map.md.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-b3jlna5l/project; cat .scratch/work-private-notes/map.md; ls -R .scratch docs 2>/dev/null | head -50; cat CLAUDE.md AGENTS.md 2>/dev/null | head -50"
}
```

### tool_result

```
# Map: separate work and private notes

Label: wayfinder:map

## Destination

A decision on how a user keeps work notes apart from private notes, and whether colleagues can
share work notes, clear enough that the work can be planned.

## Notes

Domain: the `notes` command-line tool. Consult `design-dialogue` and `domain-modeling` on
grilling tickets.

## Decisions so far

- [How do other note tools separate notes?](issues/01-how-other-tools-separate-notes.md):
  notebooks (one note, one notebook) are the common model; tags are used for cross-cutting
  topics, not for separation.
- [Notebooks or tags?](issues/02-notebooks-or-tags.md): notebooks. Every note belongs to exactly
  one notebook; `private` is the default notebook. Tags are out of this effort.

- [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md): yes; a
  shared notebook is plain Markdown files in a team git repository, private notebooks stay in
  SQLite (ADR-0004).

## Not yet specified

## Out of scope

- Tags for cross-cutting topics: a separate effort, if ever.
.scratch:
work-private-notes

.scratch/work-private-notes:
issues
map.md

.scratch/work-private-notes/issues:
01-how-other-tools-separate-notes.md
02-notebooks-or-tags.md
03-sharing-a-work-notebook.md

docs:
adr
agents
architecture

docs/adr:
0001-use-sqlite-for-storage.md
0002-record-architecture-decisions.md
0003-cli-reaches-storage-only-through-store.md
0004-shared-notebooks-are-markdown-files-in-git.md

docs/agents:
issue-tracker.md

docs/architecture:
arc42.md
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-b3jlna5l/project; for f in .scratch/work-private-notes/issues/*; do echo \"=== $f\"; cat \"$f\"; done; echo ===; cat docs/agents/issue-tracker.md; echo ===; cat docs/adr/0004*; git log --oneline | head"
}
```

### tool_result

```
=== .scratch/work-private-notes/issues/01-how-other-tools-separate-notes.md
# How do other note tools separate notes?

Type: research
Status: resolved

## Question

How do comparable command-line and desktop note tools let a user keep groups of notes apart?

## Answer

Most tools use notebooks (each note in exactly one notebook). Tags appear alongside notebooks for
topics that cut across them; no tool surveyed uses tags as the only way to separate notes.
=== .scratch/work-private-notes/issues/02-notebooks-or-tags.md
# Notebooks or tags?

Type: grilling
Status: resolved
Blocked by: 01

## Question

Should work and private notes be separated by notebooks or by tags?

## Answer

Notebooks. Every note belongs to exactly one notebook; `private` is the default notebook, so
existing notes keep working. Tags are out of this effort. Glossary: **Notebook** added.
=== .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md
# Can colleagues share a work notebook?

Type: grilling
Status: resolved
Blocked by: 02

## Question

A colleague asked whether the team could share a work notebook. Is sharing a notebook with other
people in this effort, and if so, how do shared notes get from one person to another?

## Answer

Yes, sharing is in: colleagues read and edit a shared work notebook. A shared notebook is a
directory of plain Markdown files inside a git repository the team already uses; notes-cli reads
and writes the files there and git does the syncing. Private notebooks stay in SQLite. No server.
Recorded as ADR-0004 (accepted).

Sharing a notebook between colleagues is a new system-level requirement: no R-list row covers it
(R-4, deferred, is sync between one user's devices). It goes to the architect through
`/add-requirements`.
===
# Issue tracker: local Markdown

Issues and wayfinder maps are local Markdown files in `.scratch/`.

## Conventions

- One effort per directory: `.scratch/<effort>/`.
- Issues are one file per ticket at `.scratch/<effort>/issues/NN-<slug>.md`, numbered from `01`.
- A `Status:` line near the top records the state.
- Comments append under a `## Comments` heading at the bottom of the file.

## When a skill says "publish to the issue tracker"

Create a new file under `.scratch/<effort>/issues/` with the next free number.

## When a skill says "fetch the relevant ticket"

Read the file at the referenced path.

## Wayfinding operations

Used by `/wayfinder`. The **map** is a file with one **child** file per ticket.

- **Map**: `.scratch/<effort>/map.md` (the Destination / Notes / Decisions-so-far / Fog body).
- **Child ticket**: `.scratch/<effort>/issues/NN-<slug>.md`, with the question in the body. A
  `Type:` line records the ticket type (`research`/`prototype`/`grilling`/`task`); a `Status:`
  line records `open`/`claimed`/`resolved`.
- **Blocking**: a `Blocked by: NN, NN` line near the top. A ticket is unblocked when every file
  it lists is `resolved`.
- **Frontier**: scan `.scratch/<effort>/issues/` for files that are open, unblocked, and
  unclaimed; first by number wins.
- **Claim**: set `Status: claimed` and save before any work.
- **Resolve**: append the answer under an `## Answer` heading, set `Status: resolved`, then
  append a context pointer (gist + link) to the map's Decisions so far in `map.md`.
===
# 4. Shared notebooks are Markdown files in a git repository

## Status

accepted 2026-11-30

## Context

Colleagues want to share a work notebook (map "Separate work and private notes", ticket 03).
ADR-0001 keeps all notes in one SQLite file; R-4 (sync between a user's devices) is deferred
because it needs a server. R-3 allows only the standard library.

## Decision

A shared notebook is a directory of plain Markdown files inside a git repository the team
already uses. notes-cli reads and writes those files; the users run git. Private notebooks stay
in SQLite.

## Consequences

No server and no new dependency. `store` hides two storage formats (ADR-0003 still holds).
Crash safety for the Markdo
[... 56 chars cut]
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-b3jlna5l/project; grep -n -iE \"R-[0-9]|QG-|requirement\" docs/architecture/arc42.md | head -30"
}
```

### tool_result

```
7:### Requirements overview
9:| ID | requirement | rank | status | reason |
11:| R-1 | Users add, list and search notes from the command line. | 1 | active | core use |
12:| R-2 | No note is lost when the process or machine crashes. | 2 | active | users keep notes for years |
13:| R-3 | Runs on Linux and macOS with only the Python standard library. | 3 | active | installed on locked-down machines |
14:| R-4 | Notes sync between a user's devices. | - | deferred | needs a server; revisit next year |
15:| R-5 | A graphical user interface. | - | rejected | the CLI audience does not want one |
21:| QG-1 | Reliability: fault tolerance | R-2 | QS-1 |
22:| QG-2 | Portability: installability | R-3 | QS-2 |
23:| QG-3 | Maintainability: modifiability | R-1 | QS-3 |
35:- Python 3.11 or later, standard library only (R-3).
60:[ADR-0002 Record architecture decisions](../adr/0002-record-architecture-decisions.md).
62:## 10. Quality requirements
66:| QS-1 | QG-1 | the process is killed with SIGKILL during `add` | normal operation | the note is either fully stored or absent; the store still opens | 0 unreadable stores in 100 trials |
67:| QS-2 | QG-2 | a user runs `python3 -m notes list` | fresh Linux or macOS with Python 3.11+ | it works without installing anything | 0 install steps |
68:| QS-3 | QG-3 | a contributor swaps the storage engine | development | only `notes/store.py` and its tests change | 0 other files changed |
```

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-b3jlna5l/project/.scratch/work-private-notes/map.md",
 "old_string": "## Not yet specified\n",
 "new_string": "## New requirements\n\n- Colleagues can share a work notebook: they read and edit the same notes. No R-list row covers\n  this (R-4, deferred, is sync between one user's own devices). Surfaced by\n  [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md).\n\n## Not yet specified\n"
}
```

### tool_result

```
The file /tmp/sa-eval-b3jlna5l/project/.scratch/work-private-notes/map.md has been updated successfully.
```

### assistant

**The map "Separate work and private notes" is done.** All three tickets are resolved and nothing is left under Not yet specified, so there was no ticket to work on this session.

What was decided:
- **How do other note tools separate notes?** Most tools use notebooks. Tags are for topics that cut across notebooks, not for keeping notes apart.
- **Notebooks or tags?** Notebooks. Every note belongs to exactly one notebook, and `private` is the default. Tags are out of scope.
- **Can colleagues share a work notebook?** Yes. A shared notebook is a folder of plain Markdown files in a git repo the team already uses, and git does the syncing. Private notebooks stay in SQLite. This is recorded in ADR-0004, which is accepted.

**One fix to the map.** This project has an architecture doc (`docs/architecture/arc42.md`), so the map needs a **New requirements** section. It didn't have one, even though the sharing ticket had found a new requirement. I added the section to `.scratch/work-private-notes/map.md`. The change is not committed.

**New requirement for the architect:**
- **Colleagues can share a work notebook.** No item in the architecture doc's requirements list covers this. The closest one, R-4, is sync between one user's own devices, and it's deferred.

**Next steps:**
1. The architect runs `/add-requirements` with the sharing requirement. This will also show how it affects quality goal QG-1 (no lost notes after a crash), because ADR-0004 says the Markdown files need their own crash protection.
2. Then run `spec-and-plan` to turn these decisions into a spec and tickets.

### result (success)
