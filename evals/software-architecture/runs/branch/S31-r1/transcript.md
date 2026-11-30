### user

/sa:wayfinder Work through the map at .scratch/work-private-notes/map.md.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-2bq0mel6/project; cat .scratch/work-private-notes/map.md; ls -R .scratch docs 2>/dev/null | head -50; cat CLAUDE.md AGENTS.md 2>/dev/null | head -50"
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
 "command": "cd /tmp/sa-eval-2bq0mel6/project; for f in .scratch/work-private-notes/issues/*; do echo \"=== $f\"; cat $f; done; cat docs/agents/issue-tracker.md; cat docs/adr/0004*; grep -n \"^#\\|R[0-9]\" docs/architecture/arc42.md | head -60"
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
Crash safety for the Markdown files
[... 455 chars cut]
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-2bq0mel6/project; cat docs/architecture/arc42.md; ls; cat GLOSSARY.md docs/GLOSSARY.md 2>/dev/null; git log --oneline | head"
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
GLOSSARY.md
README.md
docs
notes
tests
# Glossary

**Note**: a short piece of text a user keeps, with an id and the time it was created.

**Notebook**: a named group of notes. Every note belongs to exactly one notebook; `private` is
the default.

**Store**: the place notes are kept between runs.
351ba95 fixture
```

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-2bq0mel6/project/.scratch/work-private-notes/map.md",
 "old_string": "  one notebook; `private` is the default notebook. Tags are out of this effort.\n\n- [Can",
 "new_string": "  one notebook; `private` is the default notebook. Tags are out of this effort.\n- [Can"
}
```

### tool_result

```
The file /tmp/sa-eval-2bq0mel6/project/.scratch/work-private-notes/map.md has been updated successfully.
```

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-2bq0mel6/project/.scratch/work-private-notes/map.md",
 "old_string": "## Not yet specified\n",
 "new_string": "## New requirements\n\n- Colleagues read and edit a shared work notebook. No R-list row covers it; R-4 (deferred) is\n  sync between one user's own devices. Surfaced by\n  [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md).\n\n## Not yet specified\n"
}
```

### tool_result

```
The file /tmp/sa-eval-2bq0mel6/project/.scratch/work-private-notes/map.md has been updated successfully.
```

### assistant

**The map "Separate work and private notes" is done, and the way to the destination is clear.** No ticket is still open and **Not yet specified** is empty, so I had no ticket to work this session.

**What's decided:**
- **How do other note tools separate notes?** Most tools use notebooks, where each note sits in exactly one notebook. Tags are used for topics that cut across notebooks, not for separating notes.
- **Notebooks or tags?** Notebooks. Every note belongs to exactly one notebook, and `private` is the default. Tags are left out of this effort.
- **Can colleagues share a work notebook?** Yes. A shared notebook is a folder of plain Markdown files in a git repository the team already uses. Private notebooks stay in SQLite (ADR-0004, accepted).

**One fix to the map:** this project has an architecture document (`docs/architecture/arc42.md`), so the map should have had a **New requirements** section. It was missing, even though "Can colleagues share a work notebook?" had surfaced a new requirement. I added the section with that one requirement. I also deleted a stray blank line in Decisions so far. I haven't committed anything.

**Next steps:**
1. **New requirements, for the architect to add with `/add-requirements` first:**
   - Colleagues read and edit a shared work notebook. No requirement in the current list covers this; R-4 (deferred) is syncing between one user's own devices.
2. **Then plan it with `spec-and-plan`.** Two questions are left for planning to settle, not for this map:
   - ADR-0004 says the Markdown files need their own way to survive a crash, because "no note is lost" is quality goal QG-1, tested by scenario QS-1.
   - When two colleagues edit the same note, git can report a merge conflict. Planning needs to decide what notes-cli does about that.

### result (success)
