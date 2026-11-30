### user

/sa:add-requirements Something I keep running into: my work notes and my private notes end up in one pile. Maybe
notebooks, maybe tags, maybe separate files, I'm not sure yet. A colleague also asked whether
the team could share a work notebook. Please integrate this into the project.

### tool_use Bash

```json
{
 "command": "ls -R docs .scratch 2>/dev/null | head -50; cat docs/architecture/arc42.md",
 "description": "List docs and read arc42"
}
```

### tool_result

```
docs:
adr
architecture

docs/adr:
0001-use-sqlite-for-storage.md
0002-record-architecture-decisions.md
0003-cli-reaches-storage-only-through-store.md

docs/architecture:
arc42.md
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
```

### tool_use Skill

```json
{
 "skill": "sa:quality-requirements"
}
```

### tool_result

```
Launching skill: sa:quality-requirements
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
 "command": "cat docs/adr/*.md; cat GLOSSARY.md; ls; ls docs/agents 2>/dev/null",
 "description": "Read ADRs and glossary"
}
```

### tool_result

```
Exit code 2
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
# Glossary

**Note**: a short piece of text a user keeps, with an id and the time it was created.

**Store**: the place notes are kept between runs.
GLOSSARY.md
README.md
docs
notes
tests
```

### assistant

I checked both requests against the R-list, the quality goals, the stakeholders, the constraints, ADR-0001 to ADR-0003 and the glossary. I haven't changed any files yet; first I need you to confirm or change the outcomes below.

| # | Requirement | Findings | Proposed outcome |
|---|---|---|---|
| A | Keep work notes and private notes apart | **Duplicate:** no. R-1 (add, list, search) doesn't cover grouping notes.<br>**Consistency:** no conflict with any active R-ID. Searching inside one group fits R-1.<br>**Direction:** whether it conflicts depends on how you build it. Notebooks or tags fit inside ADR-0001's single SQLite file. **Separate files would conflict with ADR-0001** ("all notes in one SQLite database file") and would need a superseding ADR. Whichever way you choose also touches ADR-0002's central list: the on-disk format and CLI command names (a new flag or command). The glossary has no word for a group of notes yet. | **System-level**: it changes the `Note` model, the on-disk schema and the CLI surface, all of which you decide centrally. |
| B | A team shares a work notebook | **Duplicate:** no, but it's close to **R-4** (deferred, "needs a server"). Sharing between several people needs shared storage or a server, just like syncing between devices, only more so.<br>**Consistency:** strains **R-2**. A SQLite file on a network share risks corruption with several writers, which works against QG-1 and QS-1.<br>**Direction:** conflicts with **ADR-0001** (one local file, `~/.notes.db`). Section 1 lists only single users as stakeholders, with no team. It would also imply Security (confidentiality, access between users), which no quality goal covers. | **Deferred**: it needs the same shared-storage or server infrastructure as R-4. Revisit it together with R-4. |

**Proposed wording for A**, which keeps the mechanism open on purpose:
> R-6: Users keep notes in separate named collections (for example "work" and "private") and can add, list and search within one collection.

Whether that becomes notebooks, tags or separate files would be an ADR decision later. Only the separate-files route would supersede ADR-0001.

**Proposed reason for B, if deferred:**
> "needs shared storage between users, like R-4; revisit together with R-4"

Please confirm or change:
1. **A**: system-level, with the wording above or your own?
2. **B**: deferred with that reason, or would you rather reject it (for example, "single-user tool")?

### result (success)
