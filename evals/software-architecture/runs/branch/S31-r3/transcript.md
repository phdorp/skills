### user

/sa:wayfinder Work through the map at .scratch/work-private-notes/map.md.

### tool_use Bash

```json
{
 "command": "cat .scratch/work-private-notes/map.md && ls -R .scratch && ls docs 2>/dev/null; cat CLAUDE.md AGENTS.md 2>/dev/null | head -50",
 "description": "Load the map and tracker layout"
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
adr
agents
architecture
```

### tool_use Bash

```json
{
 "command": "for f in .scratch/work-private-notes/issues/*; do echo \"=== $f\"; cat \"$f\"; done; ls -R docs; cat docs/adr/*; cat docs/agents/* | head -100; git log --oneline",
 "description": "Read tickets, ADRs, and tracker docs"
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
# 4. Shared notebooks are Markdown files in a git repository

## Status

accepted 2026-11-30

## Context

Colleagues want to share a work notebook (map "Separate work and private notes", ticket 03).
ADR-0001 keeps all notes in one SQLite file; R-4 (sync between a u
[... 2026 chars cut]
```

### tool_use Bash

```json
{
 "command": "cat docs/architecture/arc42.md; ls; cat GLOSSARY.md docs/GLOSSARY.md 2>/dev/null; grep -rn \"Notebook\" --include=*.md . | grep -v .scratch | head",
 "description": "Read architecture doc and glossary"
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
GLOSSARY.md:5:**Notebook**: a named group of notes. Every note belongs to exactly one notebook; `private` is
```

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np='.scratch/work-private-notes/map.md'\ns=open(p).read()\ns=s.replace(\"Tags are out of this effort.\\n\\n- [Can\",\"Tags are out of this effort.\\n- [Can\")\ns=s.replace(\"## Not yet specified\\n\",\"## New requirements\\n\\n- Colleagues share a work notebook: they read and edit the same notebook. No R-list row covers\\n  it (R-4, deferred, is sync between one user's devices). Surfaced by\\n  [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md).\\n\\n## Not yet specified\\n\")\nopen(p,'w').write(s)\nEOF\ngit diff",
 "description": "Add New requirements section to the map"
}
```

### tool_result

```
diff --git a/.scratch/work-private-notes/map.md b/.scratch/work-private-notes/map.md
index 9a57eeb..fedb00a 100644
--- a/.scratch/work-private-notes/map.md
+++ b/.scratch/work-private-notes/map.md
@@ -19,11 +19,16 @@ grilling tickets.
   topics, not for separation.
 - [Notebooks or tags?](issues/02-notebooks-or-tags.md): notebooks. Every note belongs to exactly
   one notebook; `private` is the default notebook. Tags are out of this effort.
-
 - [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md): yes; a
   shared notebook is plain Markdown files in a team git repository, private notebooks stay in
   SQLite (ADR-0004).
 
+## New requirements
+
+- Colleagues share a work notebook: they read and edit the same notebook. No R-list row covers
+  it (R-4, deferred, is sync between one user's devices). Surfaced by
+  [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md).
+
 ## Not yet specified
 
 ## Out of scope
```

### assistant

The map is done. All three tickets are resolved and nothing is left in **Not yet specified**, so there was no ticket for me to pick up and I resolved nothing this session. The way to the destination is clear:

- **How do other note tools separate notes?** Most use notebooks, where each note sits in exactly one notebook. Tags are only used for topics that cut across notebooks.
- **Notebooks or tags?** Notebooks. Every note belongs to exactly one notebook, and `private` is the default. Tags are out of scope.
- **Can colleagues share a work notebook?** Yes. A shared notebook is a folder of plain Markdown files in a git repository the team already uses, and git does the syncing. Private notebooks stay in SQLite (ADR-0004, accepted).

**One change to the map.** This project has an architecture document, so the map should have a **New requirements** section. It didn't, even though the sharing ticket says its requirement goes to the architect. I added that section with one line: colleagues read and edit the same work notebook. No existing requirement covers this; R-4 is about syncing one user's own devices and is deferred. The change is in `.scratch/work-private-notes/map.md` and is not committed.

**Next step:** the architect runs `/add-requirements` with that line. The issues it files then go through `triage`. Two things will come up there:
- **Crash safety for the Markdown files.** ADR-0004 says shared Markdown files need their own crash protection, because SQLite transactions don't cover them. That affects the crash-safety goal (QG-1) and its test (QS-1).
- **Names of the new notebook commands.** ADR-0002 says CLI command names are decided centrally, so work on these commands waits until the architect accepts an ADR for them.

### result (success)
