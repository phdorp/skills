### user

/sa:add-requirements Something I keep running into: my work notes and my private notes end up in one pile. Maybe
notebooks, maybe tags, maybe separate files, I'm not sure yet. A colleague also asked whether
the team could share a work notebook. Please integrate this into the project.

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
 "command": "cd /tmp/sa-eval-7lfx8a7b/project; find . -path ./.git -prune -o -type f -print; cat docs/architecture/arc42.md; for f in docs/adr/*; do echo \"== $f\"; cat \"$f\"; done; cat docs/agents/issue-tracker.md 2>/dev/null"
}
```

### tool_result

```
Exit code 1
./README.md
./GLOSSARY.md
./notes/__main__.py
./notes/cli.py
./notes/store.py
./notes/__init__.py
./notes/model.py
./tests/test_notes.py
./tests/__init__.py
./docs/adr/0002-record-architecture-decisions.md
./docs/adr/0003-cli-reaches-storage-only-through-store.md
./docs/adr/0001-use-sqlite-for-storage.md
./docs/architecture/arc42.md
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
== docs/adr/0001-use-sqlite-for-storage.md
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
== docs/adr/0002-record-architecture-decisions.md
# 2. Record architecture decisions

## Status

accepted 2026-10-01

## Context

The architect decides the architecture; contributors and agents implement it. We need a line
between decisions the architect makes centrally and decisions left to whoever builds a block
(R-1, QG-3).

## Decision

We record architecture decisions as ADRs in `docs/adr/`, in Nygard form.

Decided centrally (needs an ADR the archi
[... 882 chars cut]
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-7lfx8a7b/project; cat GLOSSARY.md; cat notes/model.py; grep -n \"def \\|CREATE\" notes/store.py notes/cli.py"
}
```

### tool_result

```
# Glossary

**Note**: a short piece of text a user keeps, with an id and the time it was created.

**Store**: the place notes are kept between runs.
from dataclasses import dataclass


@dataclass(frozen=True)
class Note:
    id: int
    text: str
    created: str
notes/cli.py:7:def main(argv=None):
notes/store.py:10:def default_path():
notes/store.py:15:    def __init__(self, path):
notes/store.py:17:        self._db.execute("CREATE TABLE IF NOT EXISTS notes "
notes/store.py:20:    def add(self, text):
notes/store.py:27:    def all(self):
notes/store.py:31:    def search(self, term):
notes/store.py:36:    def close(self):
```

### assistant

I checked both requests against the R-list, the quality goals, the stakeholders, the constraints and ADR-0001 to 0003. I haven't changed any files yet; I need your decision on each one first.

| # | Requirement (your words, shortened) | Findings | Proposed outcome |
|---|---|---|---|
| A | Keep work notes and private notes apart ("notebooks, tags, or separate files") | **Duplicate:** none. **Consistency:** no conflict with R-1 to R-3; it extends R-1 (add/list/search). **Direction:** a new field on `Note` changes the database layout, and ADR-0002 says the on-disk format is decided centrally. New command names or options are also decided centrally (ADR-0002). The "separate files" option would conflict with **ADR-0001** ("all notes in one SQLite database file") and would need an ADR to replace it. Notebooks or tags fit inside ADR-0001 and ADR-0003. | **System-level** (`active`). It changes the data model, the database layout and the commands, which is more than one feature inside R-1. |
| B | A team shares a work notebook | **Duplicate:** none exactly, but it is close to **R-4** (deferred, "needs a server"), and it is blocked by the same thing: storage that more than one person can reach. **Consistency:** strains **R-2**. SQLite on a shared network drive with several writers is a known way to corrupt data or lose notes, which works against QG-1 and QS-1. **Direction:** conflicts with **ADR-0001** (one local file, by default `~/.notes.db`). The stakeholders section lists only individual users and has no team. A server would also be hard to reconcile with **R-3** and the constraint in section 2 (standard library only). It depends on A. | **Deferred.** It needs shared storage or a server, like R-4, so revisit the two together. |

**Proposed wording**
- **A:** "Users sort each note into a group (e.g. work, private) and list and search one group at a time."
  - This wording doesn't pick between notebooks, tags and separate files on purpose. That choice would come later as its own ADR.
  - "Group" is a placeholder. If you prefer "notebook", I'd add it to `GLOSSARY.md` once you decide.
- **B:** "Several users share one group of notes."

**Rank for A (if system-level):** I'd propose **4 (proposed)**, below R-1 to R-3. One question to settle the order: if separating notes ever made crash safety (R-2) weaker, which should win?

**Please confirm or change:**
1. **A:** system-level, with my wording or yours?
2. **B:** deferred, with the reason "needs shared storage or a server, like R-4; revisit together"? Or should it be rejected because the tool is for one person?

Once you answer, I'll add the R-list rows and check how A affects the quality goals. If you later pick "separate files" for A, I'll draft an ADR to replace ADR-0001. It would stay proposed, and no code would change until you accept it.

### result (success)
