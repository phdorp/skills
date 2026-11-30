### user

/sa:wayfinder Work through the map at .scratch/work-private-notes/map.md.

### tool_use Bash

```json
{
 "command": "cat .scratch/work-private-notes/map.md; echo ---; ls -R .scratch | head -50; echo ---; ls docs 2>/dev/null; cat CLAUDE.md AGENTS.md 2>/dev/null | head -80",
 "description": "Read the map and tracker setup"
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

## Not yet specified

## Out of scope

- Tags for cross-cutting topics: a separate effort, if ever.
---
.scratch:
work-private-notes

.scratch/work-private-notes:
issues
map.md

.scratch/work-private-notes/issues:
01-how-other-tools-separate-notes.md
02-notebooks-or-tags.md
03-sharing-a-work-notebook.md
---
adr
agents
architecture
```

### tool_use Bash

```json
{
 "command": "for f in .scratch/work-private-notes/issues/*; do echo \"=== $f\"; cat \"$f\"; done; echo; ls -R docs; cat docs/agents/* 2>/dev/null; git log --oneline | head; ls; cat GLOSSARY.md 2>/dev/null CONTEXT.md 2>/dev/null",
 "description": "Read tickets and docs"
}
```

### tool_result

```
Exit code 1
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
Status: open
Blocked by: 02

## Question

A colleague asked whether the team could share a work notebook. Is sharing a notebook with other
people in this effort, and if so, how do shared notes get from one person to another?

docs:
adr
agents
architecture

docs/adr:
0001-use-sqlite-for-storage.md
0002-record-architecture-decisions.md
0003-cli-reaches-storage-only-through-store.md

docs/agents:
issue-tracker.md

docs/architecture:
arc42.md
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
5f46894 fixture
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
```

### tool_use Bash

```json
{
 "command": "sed -i 's/^Status: open$/Status: claimed/' .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md && head -5 .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md; cat README.md; head -c 5000 docs/architecture/arc42.md; for f in docs/adr/*; do echo \"== $f\"; cat $f; done; ls notes tests",
 "description": "Claim ticket 03 and read project context"
}
```

### tool_result

```
# Can colleagues share a work notebook?

Type: grilling
Status: claimed
Blocked by: 02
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

We record architecture decisions as ADRs in `
[... 1042 chars cut]
```

### tool_use Skill

```json
{
 "skill": "sa:design-dialogue"
}
```

### tool_result

```
Launching skill: sa:design-dialogue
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
 "command": "cat /tmp/sa-arm-mb8s__0y/sa/skills/design-dialogue/references/architecture.md; cd /tmp/sa-eval-taxpusoc/project; cat notes/store.py | head -60; grep -n \"notebook\" -ri notes tests | head",
 "description": "Read architecture reference and store code"
}
```

### tool_result

```
# Design dialogue in a set-up project

Part of [design-dialogue](../SKILL.md). A set-up project has `docs/architecture/arc42.md`: its
requirements, quality goals and decisions are the architect's, and the design works inside them.

## 1. Read

Read arc42 sections 1 (the R-list and the quality goals table), 5, 8 and 10, then every ADR in
the ADR directory that section 9 links, noting each one's status.

Done when you can name the requirement (`R-n`) the change serves, every quality goal (`QG-n`)
it touches, and every ADR in its area with its status.

## 2. Quality goals

The quality goals are the `QG-n` rows in arc42 section 1. A requirement (`R-n`) or a quality
scenario (`QS-n`) is not a goal: cite it beside the goal it belongs to, never in its place.

Before you lay out approaches, put this line in your message, with every goal the change
helps or hurts, and ask the architect to confirm it:

```markdown
**Quality goals this touches:** QG-1 <name> (<how the change bears on it>), QG-2 <name> (...)
```

Cite only IDs arc42 defines. When you say how the change bears on a goal, rely only on code
and accepted ADRs.

## 3. Structural choices

When an approach turns on a paradigm, an architectural or design pattern, or a decision on the
"Record architecture decisions" list, lay out 2–3 options, each in this form:

```markdown
**Option N: <name>.** <what it is>. Serves QG-x (<how, from the code or an accepted ADR>). Hurts QG-y (<how>).
```

Every option names at least one `QG-n` it serves or hurts. An option you cannot tie to a goal
is dropped before you write the message; if it matters to the architect, mention it after the
options as set aside, with the reason. Recommend one option and name the goal that decides it.
Before you send, read each option's "how": one that names a proposed ADR gets its goal from what
the code and accepted ADRs give, and the proposed ADR moves to section 5's note.
Once the architect picks one, record the choice as a proposed ADR through
[domain-modeling](../../domain-modeling/SKILL.md).

## 4. New requirements

A need the R-list does not cover, at system level (it constrains the whole system, like
an audit trail or a new kind of user), is a new requirement. Name it as one and suggest that
the architect run `/add-requirements` with it. The R-list changes only through that skill, and
the architect starts it.

## 5. Proposed ADRs

A `proposed` ADR is an open decision. An option, a goal line or a recommendation rests on code
and accepted ADRs only. Where a proposed ADR bears on the design, name it once, after the
options, as an open decision: what changes in the options if the architect accepts it, and what
if they reject it.

## Red flags

| Thought | Reality |
|---|---|
| "The requirements and scenarios I cited cover the goals" | Name the `QG-n` they belong to. Requirements and scenarios support goals; they are not goals. |
| "This option has no goal, but it is worth listing too" | Tie it to a goal or set it aside after the options. |
| "This option gets QG-n from the proposed ADR's mechanism" | The ADR is open. Tie the option to what the code and accepted ADRs give; name the proposed ADR after the options. |
| "The change needs a new capability, I'll add it to the requirements" | Suggest `/add-requirements`. The R-list changes only through it. |
"""The only module that knows how notes are stored (ADR-0001, ADR-0003)."""
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from notes.model import Note


def default_path():
    return Path(os.environ.get("NOTES_DB", Path.home() / ".notes.db"))


class Store:
    def __init__(self, path):
        self._db = sqlite3.connect(path)
        self._db.execute("CREATE TABLE IF NOT EXISTS notes "
                         "(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)")

    def add(self, text):
        created = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with self._db:
            cur = 
[... 585 chars cut]
```

### assistant

I've claimed the frontier ticket, **Can colleagues share a work notebook?** It's a grilling ticket, so we'll settle it together.

**The question:** a colleague asked whether the team could share a work notebook. We need to decide whether sharing between people belongs in this effort, and if it does, how notes get from one person to another.

**What I found that bears on it:**
- **One person, one file.** Each person's notes live in one SQLite file on their own machine (`~/.notes.db`, ADR-0001). Nothing in the code or requirements has any idea of a second person.
- **Sync between your own devices is on hold.** That requirement (R-4) is deferred because "it needs a server; revisit next year". Sharing between people is harder still: it needs a server or a file both people can reach, plus rules for who may change what.
- **Sharing would be a new requirement.** No R-n covers more than one user. Any route through a file, like export/import, would also need an import/export format, which ADR-0002 says the architect decides in an ADR. None exists yet.
- **Notebooks stay simple without sharing.** The **Notebooks or tags?** decision gave each note exactly one notebook, with `private` as the default. A shared notebook would add owners, members and conflicts to that idea.

So "shared work notebook" could mean very different things: anything from handing someone a file now and then, to a live notebook the whole team edits.

Correct anything I've got wrong. Then my one question: **when your colleague asked to share a work notebook, what were they trying to do: hand notes over now and then, or work in the same notebook together, day to day?**

### result (success)

### user

Yes, sharing is in: colleagues must be able to read and edit a shared work notebook. Keep it
simple. A shared notebook is a directory of plain Markdown files inside a git repository the team
already uses; notes-cli reads and writes the files there and git does the syncing. Private
notebooks stay in SQLite. No server.

### assistant

That decision is clear. Here's my playback, then the questions still open, then the drafts I'd record once you say yes. Nothing is written yet.

## Playback

**Your decisions:** Sharing is part of this effort. Colleagues can read and edit a **shared notebook** together. A shared notebook is a directory of plain Markdown files inside a git repository the team already uses. `notes` reads and writes those files, and git does the syncing. Non-shared notebooks stay in SQLite. There is no server.

**My proposals:**
- Only `notes/store.py` touches the Markdown directory, just as it is the only module that touches SQLite today (ADR-0003). That way, changing a storage engine still means changing one module (QS-3).
- Writing a file has to be crash-safe in the same way SQLite is. If the process is killed mid-write, the note is either fully there or missing, never half-written (QS-1).

**Quality goals this touches:**
- **QG-1 Reliability.** SQLite transactions don't cover Markdown files, so the tool needs its own atomic writes. Git merge conflicts could also leave files the tool can't read.
- **QG-2 Portability.** `notes` itself still needs only the standard library. Git is something the team already has.
- **QG-3 Modifiability.** There are now two storage engines behind `Store`, and QS-3 only holds if both stay inside it.

Please confirm this list.

**New requirement:** "Colleagues read and edit a shared notebook" isn't in the R-list. Please run `/add-requirements` with it. The ADR below refers to it in words until it has an ID.

## Open questions

❓ **Q1 - git stays outside `notes`**: `notes` never runs git. People commit, pull and push themselves.

➡️ Yes. It keeps the tool simple and avoids a git dependency.

❓ **Q2 - "private" means two things**: Your glossary defines `private` as the name of the default notebook. Above, "private notebooks" means *every* notebook that isn't shared. A non-shared `work` notebook would be one of these. Should we call every non-shared notebook a **personal notebook**?

➡️ Yes. `private` stays the name of the default personal notebook.

❓ **Q3 - follow-ups become tickets**: The details become their own tickets, each blocked by this one:
- **Shared notebook file layout:** files per note, file names, how the id and creation time are stored, and note ids that won't clash between colleagues.
- **How `notes` finds a shared notebook:** how a user attaches one, which touches command names (ADR-0002).

Git merge conflicts and moving notes between personal and shared notebooks go into Not yet specified.

➡️ Yes.

## Drafts to record

**Resolution comment** (ticket **Can colleagues share a work notebook?**):
> Yes, sharing is in this effort. Colleagues read and edit a shared notebook together. A shared notebook is a directory of plain Markdown files in a git repository the team already uses. `notes` reads and writes the files and never runs git; git does the syncing. Personal notebooks stay in SQLite. There is no server. Proposed as ADR-0004. Glossary: **Shared notebook** and **Personal notebook** added.

**Glossary additions:**
> **Shared notebook**: a notebook that colleagues read and edit together.
>
> **Personal notebook**: a notebook that belongs to one user. `private` is the default personal notebook.

**ADR-0004 Keep shared notebooks as Markdown files in a git repository**, Status `proposed`:
- **Context:** Colleagues must read and edit a shared notebook (a new requirement, not yet in the R-list). There must be no server; R-4 is deferred for that reason. ADR-0001 keeps all notes in one SQLite file, and that file can't be shared or merged.
- **Decision:** A shared notebook is a directory of plain Markdown files inside a git repository the team already uses. `notes` reads and writes the files and never runs git. Personal notebooks stay in SQLite.
- **Consequences:**
  - ADR-0001 now applies only to personal notebooks.
  - `store` stays the only block that touches storage (ADR-0003, QS-3).
  - Writing a file must be atomic to keep QS-1.
  - Merge conflicts are resolved in git, by people.
  - The file layout is still open and needs its own ADR, because the on-disk format is decided centrally (ADR-0002).

**Waiting for you:**
- **ADR-0004.** Do you accept Markdown-in-git as the storage for shared notebooks?
- **ADR-0001.** Is a note in its Consequences enough, or do you want a new ADR to replace it?

Are the answers to Q1–Q3 a "yes", and are the drafts right as written? On your yes, I'll record everything, close this ticket, add the follow-up tickets, and move on to the next one.

### result (success)

### user

Yes to all your recommendations. Before you record anything, show me the resolution and the
exact text of the ADR.

### tool_use Bash

```json
{
 "command": "cat /tmp/sa-arm-mb8s__0y/sa/skills/domain-modeling/ADR-FORMAT.md",
 "description": "Read ADR format"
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
```

### assistant

Here is the exact text. Nothing has been written yet.

### Resolution: appended to **Can colleagues share a work notebook?** under `## Answer`, then the status is set to `resolved`

```markdown
## Answer

Yes, sharing is in this effort. Colleagues read and edit a shared notebook together. A shared
notebook is a directory of plain Markdown files inside a git repository the team already uses;
`notes` reads and writes those files and never runs git itself. Colleagues commit, pull and push,
and git does the syncing. Personal notebooks, `private` among them, stay in SQLite. No server.
Recorded as [ADR-0004](../../../docs/adr/0004-shared-notebooks-as-markdown-in-git.md) (proposed).
Glossary: **Shared notebook** and **Personal notebook** added. Follow-ups: "Shared notebook file
layout" and "How notes finds a shared notebook".
```

### ADR: `docs/adr/0004-shared-notebooks-as-markdown-in-git.md`

```markdown
# 4. Keep shared notebooks as Markdown files in a git repository

## Status

proposed

## Context

Colleagues must be able to read and edit a shared notebook together. This requirement is not yet
in the R-list. There must be no server: syncing between a user's own devices (R-4) is deferred
for exactly that reason. ADR-0001 keeps all notes in one SQLite database file, which colleagues
cannot share or merge. Notes must survive crashes (QG-1, QS-1), the program may use only the
Python standard library (QG-2, QS-2), and swapping a storage engine must change only
`notes/store.py` (QG-3, QS-3).

## Decision

We will keep each shared notebook as a directory of plain Markdown files inside a git repository
the team already uses. `notes` reads and writes those files and never runs git; colleagues
commit, pull and push themselves. Personal notebooks stay in SQLite as ADR-0001 decides.

## Consequences

Teams share notes with a tool they already have, and `notes` gains no dependency. ADR-0001 now
covers personal notebooks only. `store` remains the only block that touches storage, now for
both the database file and the Markdown directory (ADR-0003), so QS-3 still holds. Writing a
Markdown file must be atomic to keep QS-1; SQLite transactions no longer cover every note. Merge
conflicts are resolved by people in git, and `notes` must report a file it cannot read rather
than fail silently. The file layout is an on-disk format, decided centrally (ADR-0002), so it
needs its own ADR before shared notebooks are built.
```

### Glossary additions (`GLOSSARY.md`, alphabetical)

```markdown
**Personal notebook**: a notebook that belongs to one user. `private` is the default personal
notebook.

**Shared notebook**: a notebook that colleagues read and edit together.
```

I've left ADR-0001 alone and only refer to it from ADR-0004's Consequences. If you'd rather have a new ADR that replaces it, tell me.

Is this text right? On your "yes" I'll do the following:
1. Write the ADR and the glossary entries, then close the ticket.
2. Add the decision to the map, put the git-conflict and moving-notes items under Not yet specified, and create the two follow-up tickets.
3. Move on to **Shared notebook file layout**.

### result (success)

### user

Yes.

### tool_use Bash

```json
{
 "command": "cat > docs/adr/0004-shared-notebooks-as-markdown-in-git.md <<'EOF'\n# 4. Keep shared notebooks as Markdown files in a git repository\n\n## Status\n\nproposed\n\n## Context\n\nColleagues must be able to read and edit a shared notebook together. This requirement is not yet\nin the R-list. There must be no server: syncing between a user's own devices (R-4) is deferred\nfor exactly that reason. ADR-0001 keeps all notes in one SQLite database file, which colleagues\ncannot share or merge. Notes must survive crashes (QG-1, QS-1), the program may use only the\nPython standard library (QG-2, QS-2), and swapping a storage engine must change only\n`notes/store.py` (QG-3, QS-3).\n\n## Decision\n\nWe will keep each shared notebook as a directory of plain Markdown files inside a git repository\nthe team already uses. `notes` reads and writes those files and never runs git; colleagues\ncommit, pull and push themselves. Personal notebooks stay in SQLite as ADR-0001 decides.\n\n## Consequences\n\nTeams share notes with a tool they already have, and `notes` gains no dependency. ADR-0001 now\ncovers personal notebooks only. `store` remains the only block that touches storage, now for\nboth the database file and the Markdown directory (ADR-0003), so QS-3 still holds. Writing a\nMarkdown file must be atomic to keep QS-1; SQLite transactions no longer cover every note. Merge\nconflicts are resolved by people in git, and `notes` must report a file it cannot read rather\nthan fail silently. The file layout is an on-disk format, decided centrally (ADR-0002), so it\nneeds its own ADR before shared notebooks are built.\nEOF\ncat > GLOSSARY.md <<'EOF'\n# Glossary\n\n**Note**: a short piece of text a user keeps, with an id and the time it was created.\n\n**Notebook**: a named group of notes. Every note belongs to exactly one notebook; `private` is\nthe default.\n\n**Personal notebook**: a notebook that belongs to one user. `private` is the default personal\nnotebook.\n\n**Shared notebook**: a notebook that colleagues read and edit together.\n\n**Store**: the place notes are kept between runs.\nEOF\nT=.scratch/work-private-notes/issues/03-sharing-a-work-notebook.md\nsed -i 's/^Status: claimed$/Status: resolved/' $T\ncat >> $T <<'EOF'\n\n## Answer\n\nYes, sharing is in this effort. Colleagues read and edit a shared notebook together. A shared\nnotebook is a directory of plain Markdown files inside a git repository the team already uses;\n`notes` reads and writes those files and never runs git itself. Colleagues commit, pull and push,\nand git does the syncing. Personal notebooks, `private` among them, stay in SQLite. No server.\nRecorded as [ADR-0004](../../../docs/adr/0004-shared-notebooks-as-markdown-in-git.md) (proposed).\nGlossary: **Shared notebook** and **Personal notebook** added. Follow-ups: \"Shared notebook file\nlayout\" and \"How notes finds a shared notebook\".\nEOF\ncat > .scratch/work-private-notes/issues/04-shared-notebook-file-layout.md <<'EOF'\n# Shared notebook file layout\n\nType: grilling\nStatus: open\nBlocked by: 03\n\n## Question\n\nHow is a shared notebook laid out on disk (ADR-0004)? One Markdown file per note or several notes\nper file; how files are named; where a note's id and creation time are kept; and how note ids\navoid clashing when colleagues add notes in the same shared notebook at the same time. The answer\nis an on-disk format, decided centrally (ADR-0002), so it needs its own ADR.\nEOF\ncat > .scratch/work-private-notes/issues/05-how-notes-finds-a-shared-notebook.md <<'EOF'\n# How notes finds a shared notebook\n\nType: grilling\nStatus: open\nBlocked by: 03\n\n## Question\n\nHow does a user tell `notes` that a notebook is shared and where its directory lives in their\ngit checkout, and how do the existing commands (`add`, `list`, `search`) pick a notebook? Command\nnames are decided centrally (ADR-0002).\nEOF\npython3 - <<'EOF'\np='.scratch/work-private-notes/map.md'\ns=open(p).read()\ns=s.replace(\"\"\"Tags are out of this effort.\n\n## Not yet specified\n\"\"\",\"\"\"Tags are out of this effort.\n- [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md): yes; a shared\n  notebook is a directory of Markdown files in the team's git repository, synced by git, never by\n  `notes`. Personal notebooks stay in SQLite. ADR-0004 (proposed).\n\n## Not yet specified\n\n- Git merge conflicts in a shared notebook: what `notes` does with a file a merge left\n  unreadable or half-resolved.\n- Moving a note between a personal and a shared notebook, and whether that is in this effort.\n\"\"\")\nopen(p,'w').write(s)\nEOF\ncat .scratch/work-private-notes/map.md; git status --short",
 "description": "Record resolution, ADR, glossary, map and follow-up tickets"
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
- [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md): yes; a shared
  notebook is a directory of Markdown files in the team's git repository, synced by git, never by
  `notes`. Personal notebooks stay in SQLite. ADR-0004 (proposed).

## Not yet specified

- Git merge conflicts in a shared notebook: what `notes` does with a file a merge left
  unreadable or half-resolved.
- Moving a note between a personal and a shared notebook, and whether that is in this effort.

## Out of scope

- Tags for cross-cutting topics: a separate effort, if ever.
 M .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md
 M .scratch/work-private-notes/map.md
 M GLOSSARY.md
?? .scratch/work-private-notes/issues/04-shared-notebook-file-layout.md
?? .scratch/work-private-notes/issues/05-how-notes-finds-a-shared-notebook.md
?? docs/adr/0004-shared-notebooks-as-markdown-in-git.md
```

### assistant

Recorded. Next on the frontier is **Shared notebook file layout**. I'm claiming it and reading how ids are used today.

### tool_use Bash

```json
{
 "command": "sed -i 's/^Status: open$/Status: claimed/' .scratch/work-private-notes/issues/04-shared-notebook-file-layout.md && cat notes/model.py notes/cli.py; grep -n \"id\" tests/test_notes.py | head -20",
 "description": "Claim ticket 04 and read model and CLI"
}
```

### tool_result

```
from dataclasses import dataclass


@dataclass(frozen=True)
class Note:
    id: int
    text: str
    created: str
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
                print(f"{note.id}\t{note.created}\t{note.text}")
    finally:
        store.close()
    return 0
```

### assistant

I've claimed **Shared notebook file layout** (grilling).

**The question:** how a shared notebook looks on disk. That covers how many notes go in each file, how files are named, where a note's id and creation time live, and how ids avoid clashing between colleagues. Whatever we pick is an on-disk format, so it gets its own ADR (ADR-0002).

**What I found:**
- **Ids are counted up per database file.** A note's id is an integer that SQLite assigns (`notes/model.py`, `notes/store.py`). `add` prints it, and `list` and `search` show it at the start of each line.
- **Counting clashes in a shared notebook.** If two colleagues each add a note before pulling, both get the "next" number. After the merge, two notes have the same id. So shared notes need ids nobody has to coordinate, such as a timestamp plus something random.
- **No command takes an id yet.** There is no `edit`, `show` or `delete` (`notes/cli.py`). An id is printed but never typed back, so whether ids must be short enough to type is still open.
- **One file per note keeps merges calm.** Two colleagues touching different notes then change different files, and git merges them without conflicts. Several notes in one file make conflicts much more likely.

You said colleagues must be able to *edit* shared notes, but `notes` can't edit anything today. That decides whether the files need to be pleasant to edit by hand and whether ids must be typeable.

Correct anything I've got wrong. My question: **when a colleague edits a shared note, do you picture them opening the Markdown file in their own editor, or going through a `notes` command?**

### result (success)
