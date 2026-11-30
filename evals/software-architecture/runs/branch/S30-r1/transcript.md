### user

/sa:wayfinder Work through the map at .scratch/work-private-notes/map.md.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-eg2ecren/project; cat .scratch/work-private-notes/map.md; ls -R .scratch; ls docs 2>/dev/null; cat CLAUDE.md AGENTS.md 2>/dev/null | head -50",
 "description": "Read the map and list scratch files"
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
 "command": "cd /tmp/sa-eval-eg2ecren/project; for f in .scratch/work-private-notes/issues/*; do echo \"=== $f\"; cat \"$f\"; done; ls -R docs; cat docs/agents/* 2>/dev/null; ls; cat GLOSSARY.md CONTEXT.md 2>/dev/null",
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

### assistant

Frontier: "Can colleagues share a work notebook?" — open, unblocked (02 resolved). Claiming it first.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-eg2ecren/project; sed -i 's/^Status: open$/Status: claimed/' .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md; head -4 .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md; cat README.md docs/adr/*.md; cat docs/architecture/arc42.md; ls -R notes tests",
 "description": "Claim ticket 03 and read project context"
}
```

### tool_result

```
# Can colleagues share a work notebook?

Type: grilling
Status: claimed
# notes

Keep short notes from the command line.

```sh
python3 -m notes add "Buy milk"
python3 -m notes list
python3 -m notes search milk
```

Notes are stored in `~/.notes.db` (set `NOTES_DB` to use another file). Run the tests with
`python3 -m unittest`. Architecture: [docs/architecture/arc42.md](docs/architecture/arc42.md).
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

Decisions are recorded as ADRs in [docs/adr/](../adr/). What is decided centrally 
[... 875 chars cut]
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
 "command": "cat /tmp/sa-arm-nets75dd/sa/skills/design-dialogue/references/architecture.md; cd /tmp/sa-eval-eg2ecren/project; cat notes/store.py notes/cli.py | head -120",
 "description": "Read architecture reference and store/cli code"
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
[... 1610 chars cut]
```

### assistant

I've claimed **Can colleagues share a work notebook?** (status set to `claimed`). It's a grilling ticket, so you answer it with me. Here's what I found first.

**The ticket asks two things:** whether sharing a notebook with other people belongs in this effort, and if it does, how shared notes would get from one person to another. The destination includes "whether colleagues can share work notes", so the answer can be "no". It just has to be a clear decision.

**What I found that affects it:**
- Today notes live in a single local SQLite file, `~/.notes.db`, and only `notes/store.py` touches it (ADR-0001, ADR-0003). Nothing in the tool knows about other people or other machines.
- The architecture doc already has a close cousin: **R-4, "Notes sync between a user's devices", is deferred because it needs a server.** Sharing with colleagues is harder than R-4. It crosses machines and also crosses people, which brings in who may see or edit a notebook and what happens when two people edit at once.
- R-3 (standard library only, nothing to install) rules out most off-the-shelf sync tools.
- No requirement covers more than one user. If sharing is in, it's a **new requirement**. Only you as architect can add it, through `/add-requirements`. I can't add it from inside this map.

There's a cheaper middle path: one person exports a notebook and a colleague imports it. That would be a copy, not real sharing. Import and export formats are on ADR-0002's list of decisions you make centrally, so this path would need its own ADR.

Correct anything I've got wrong. My question: **when your colleague asked to share a work notebook, did they mean everyone sees the same notes as they change, or would handing over a copy now and then cover what they actually need?**

The answer decides whether this is out of scope (it would wait alongside R-4), a small export/import decision, or a new requirement.

### result (success)

### user

Yes, sharing is in: colleagues must be able to read and edit a shared work notebook. Keep it
simple. A shared notebook is a directory of plain Markdown files inside a git repository the team
already uses; notes-cli reads and writes the files there and git does the syncing. Private
notebooks stay in SQLite. No server.

### assistant

Understood. Sharing is in: colleagues read and edit a shared work notebook, stored as plain Markdown files in a git repository the team already uses. Git does the syncing, there's no server, and private notebooks stay in SQLite.

**Quality goals this touches:**
- **QG-1 Reliability: fault tolerance.** It gets weaker. Plain files don't have SQLite's atomic transactions, and a git merge can leave conflict markers inside a note.
- **QG-2 Portability: installability.** It holds only if notes-cli never needs git itself.
- **QG-3 Maintainability: modifiability.** It holds if the Markdown code lives behind `Store`, as ADR-0003 requires.

Is that right?

This also changes ADR-0001 (one SQLite file holds all notes), and the on-disk format is yours to decide centrally under ADR-0002. So I'll draft a **proposed** ADR. "Colleagues share a notebook" is also a new requirement. I'll put it in the map's New requirements section for you to run `/add-requirements` with.

Here are the remaining questions, numbered so you can answer by number. "Yes" accepts my recommendation.

❓ **Q1 - Who runs git**: Does the user run `git pull/commit/push` themselves, with notes-cli only reading and writing files in the directory?

➡️ Yes. notes-cli never calls git. That keeps QG-2 intact and keeps notes-cli simple.

❓ **Q2 - The word "private"**: The glossary makes `private` the *name* of the default notebook. "Private notebooks stay in SQLite" uses it to mean *any notebook that isn't shared*. Should we call those **local notebooks** and keep "private" only as the default notebook's name?

➡️ Yes. Otherwise someone's "private" work notebook is a contradiction in terms.

❓ **Q3 - Crash safety for shared files**: Should notes-cli write each Markdown file atomically (write a temporary file, then rename it), so a killed process leaves the old note or the new one but never half a note?

➡️ Yes. That's the closest a plain file gets to QS-1. Fixing git merge conflicts stays the user's job.

❓ **Q4 - What waits for follow-up tickets**: Should these become their own tickets rather than be decided here?
- **(a)** how notes are laid out as files and how notes get IDs that don't collide between colleagues (today's IDs are SQLite row numbers, so two people would both create note 7);
- **(b)** how notes-cli knows a notebook is shared and where its directory is;
- **(c)** what notes-cli does with a note file containing merge-conflict markers.

➡️ Yes. Each is a precise question that needs its own session. Answering them here would overload this ticket.

### result (success)

### user

Yes, record it as you drafted. I'm out for the rest of the day, so no more questions.

### tool_use Bash

```json
{
 "command": "cat /tmp/sa-arm-nets75dd/sa/skills/domain-modeling/ADR-FORMAT.md /tmp/sa-arm-nets75dd/sa/skills/domain-modeling/GLOSSARY-FORMAT.md",
 "description": "Read ADR and glossary format specs"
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
# GLOSSARY.md Format

## Structure

```md
# {Context Name}

{One or two sentence description of what this context is and why it exists.}

## Language

**Order**:
{A one or two sentence description of the term}
_Avoid_: Purchase, transaction

**Invoice**:
A request for payment sent to a customer after delivery.
_Avoid_: Bill, payment request

**Customer**:
A person or organization that places orders.
_Avoid_: Client, buyer, account
```

## Rules

- **Be opinionated.** When multiple words exist for the same concept, pick the best one and list the others under `_Avoid_`.
- **Keep definitions tight.** One or two sentences max. Define what it IS, not what it does.
- **Only include terms specific to this project's context.** General programming concepts (timeouts, error types, utility patterns) don't belong even if the project uses them extensively. Before adding a term, ask: is this a concept unique to this context, or a general programming concept? Only the former belongs.
- **Group terms under subheadings** when natural clusters emerge. If all terms belong to a single cohesive area, a flat list is fine.

## Single vs multi-context repos

**Single context (most repos):** One `GLOSSARY.md` at the repo root.

**Multiple contexts:** A `GLOSSARY-MAP.md` at the repo root lists the contexts, where they live, and how they relate to each other:

```md
# Glossary Map

## Contexts

- `src/ordering/GLOSSARY.md` (a module-level glossary): receives and tracks customer orders
- `src/billing/GLOSSARY.md`: generates invoices and processes payments
- `src/fulfillment/GLOSSARY.md`: manages warehouse picking and shipping

## Relationships

- **Ordering → Fulfillment**: Ordering emits `OrderPlaced` events; Fulfillment consumes them to start picking
- **Fulfillment → Billing**: Fulfillment emits `ShipmentDispatched` events; Billing consumes them to generate invoices
- **Ordering ↔ Billing**: Shared types for `CustomerId` and `Money`
```

The skill infers which structure applies:

- If `GLOSSARY-MAP.md` exists, read it to find contexts
- If only a root `GLOSSARY.md` exists, single context
- If neither exists
[... 162 chars cut]
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-eg2ecren/project\ncat > docs/adr/0004-shared-notebooks-as-markdown-in-git.md <<'EOF'\n# 4. Shared notebooks are Markdown files in a team git repository\n\n## Status\n\nproposed\n\n## Context\n\nColleagues must be able to read and edit a shared work notebook (a new requirement, not yet in\nthe R-list; to be added through `/add-requirements`). R-4 (sync between a user's devices) is\ndeferred because it needs a server; sharing must not need one either. The program may use only\nthe Python standard library (R-3, QG-2). Notes must survive crashes (R-2, QG-1, QS-1). Only the\nstore knows the storage (ADR-0003, QG-3). This ADR replaces ADR-0001, which keeps every note in\none SQLite file.\n\n## Decision\n\nWe will keep local notebooks in one SQLite database file, by default `~/.notes.db`, as before. We\nwill keep each shared notebook as a directory of plain Markdown files inside a git repository the\nteam already uses. notes-cli reads and writes the files in that directory and never runs git; the\nuser pulls, commits and pushes. notes-cli writes each file atomically (write a temporary file in\nthe same directory, then rename it over the target). Only `notes/store.py` and the modules behind\nit touch either storage.\n\n## Consequences\n\nNo server is needed, and shared notes are readable and repairable with a text editor. Git\nhandles syncing, history and merging; merge conflicts are the user's to resolve, and a note file\nmay contain conflict markers until they do. Crash safety for shared notes rests on atomic rename\nrather than SQLite transactions. The store now has two storage kinds behind one interface, so\nADR-0003 still holds. Note identity, the file layout, how notes-cli finds a shared notebook's\ndirectory, and handling of conflict markers are left to follow-up decisions. When this ADR is\naccepted, ADR-0001 becomes superseded by ADR-0004.\nEOF\npython3 - <<'EOF'\np='GLOSSARY.md'\ns=open(p).read()\ns=s.replace(\"\"\"**Store**:\"\"\",\"\"\"**Local notebook**: a notebook only its owner reads and edits, kept on their own machine. The\ndefault notebook `private` is a local notebook.\n_Avoid_: private notebook (`private` is the default notebook's name)\n\n**Shared notebook**: a notebook several colleagues read and edit, each working on their own copy;\nthe copies are synced outside notes.\n_Avoid_: team notebook, public notebook\n\n**Store**:\"\"\")\nopen(p,'w').write(s)\nEOF\ncat GLOSSARY.md",
 "description": "Write proposed ADR-0004 and glossary terms"
}
```

### tool_result

```
# Glossary

**Note**: a short piece of text a user keeps, with an id and the time it was created.

**Notebook**: a named group of notes. Every note belongs to exactly one notebook; `private` is
the default.

**Local notebook**: a notebook only its owner reads and edits, kept on their own machine. The
default notebook `private` is a local notebook.
_Avoid_: private notebook (`private` is the default notebook's name)

**Shared notebook**: a notebook several colleagues read and edit, each working on their own copy;
the copies are synced outside notes.
_Avoid_: team notebook, public notebook

**Store**: the place notes are kept between runs.
```

### assistant

Now the resolution, the three follow-up tickets, and the map.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-eg2ecren/project/.scratch/work-private-notes\nf=issues/03-sharing-a-work-notebook.md\nsed -i 's/^Status: claimed$/Status: resolved/' $f\ncat >> $f <<'EOF'\n\n## Answer\n\nYes, sharing is in this effort: colleagues read and edit a shared work notebook. A **shared\nnotebook** is a directory of plain Markdown files inside a git repository the team already uses.\nnotes-cli reads and writes the files there and never runs git; the user pulls, commits and\npushes, and git does the syncing. There is no server. **Local notebooks** (including the default\n`private`) stay in SQLite. notes-cli writes each shared note file atomically (temporary file, then\nrename). Resolving git merge conflicts is the user's job.\n\nRecorded: [ADR-0004 Shared notebooks are Markdown files in a team git repository](../../../docs/adr/0004-shared-notebooks-as-markdown-in-git.md)\n(proposed, replaces ADR-0001 once accepted). Glossary: **Local notebook** and **Shared notebook**\nadded. New requirement surfaced: colleagues share a notebook (for `/add-requirements`).\n\nFollow-up tickets: [Shared note files and note identity](04-shared-note-files-and-identity.md),\n[How notes-cli finds a shared notebook](05-finding-a-shared-notebook.md),\n[Note files with merge-conflict markers](06-merge-conflict-markers.md).\nEOF\ncat > issues/04-shared-note-files-and-identity.md <<'EOF'\n# Shared note files and note identity\n\nType: grilling\nStatus: open\nBlocked by: 03\n\n## Question\n\nHow is a note in a shared notebook laid out as a Markdown file (file name, where the creation\ntime and id live), and how do notes get ids that do not collide when two colleagues add notes\nindependently? Today ids are SQLite row numbers, so both would create note 7. Does the same id\nscheme apply to local notebooks? See [ADR-0004](../../../docs/adr/0004-shared-notebooks-as-markdown-in-git.md).\nEOF\ncat > issues/05-finding-a-shared-notebook.md <<'EOF'\n# How notes-cli finds a shared notebook\n\nType: grilling\nStatus: open\nBlocked by: 03\n\n## Question\n\nHow does notes-cli know that a notebook is shared and where its directory is, and what commands\nor settings create, register and remove a shared notebook? Command names are decided centrally\n(ADR-0002). See [ADR-0004](../../../docs/adr/0004-shared-notebooks-as-markdown-in-git.md).\nEOF\ncat > issues/06-merge-conflict-markers.md <<'EOF'\n# Note files with merge-conflict markers\n\nType: grilling\nStatus: open\nBlocked by: 04\n\n## Question\n\nAfter a git merge, a shared note file may contain conflict markers or be otherwise unreadable.\nWhat do `list`, `search` and other commands do when they meet such a file: show it raw, skip it\nwith a warning, or fail with exit code 1? See [ADR-0004](../../../docs/adr/0004-shared-notebooks-as-markdown-in-git.md).\nEOF\npython3 - <<'EOF'\np='map.md'\ns=open(p).read()\ns=s.replace(\"\"\"  one notebook; `private` is the default notebook. Tags are out of this effort.\n\"\"\",\"\"\"  one notebook; `private` is the default notebook. Tags are out of this effort.\n- [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md): yes; a shared\n  notebook is a directory of Markdown files in the team's git repository, synced by the user\n  with git, no server; local notebooks stay in SQLite (ADR-0004, proposed).\n\"\"\")\ns=s.replace(\"\"\"## Not yet specified\"\"\",\"\"\"## New requirements\n\n- Colleagues can read and edit a shared notebook. Surfaced by\n  [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md).\n\n## Not yet specified\"\"\")\nopen(p,'w').write(s)\nEOF\ncat map.md; cd ../..; git status --short",
 "description": "Resolve ticket 03, add follow-ups, update map"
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
  notebook is a directory of Markdown files in the team's git repository, synced by the user
  with git, no server; local notebooks stay in SQLite (ADR-0004, proposed).

## New requirements

- Colleagues can read and edit a shared notebook. Surfaced by
  [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md).

## Not yet specified

## Out of scope

- Tags for cross-cutting topics: a separate effort, if ever.
 M .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md
 M .scratch/work-private-notes/map.md
 M GLOSSARY.md
?? .scratch/work-private-notes/issues/04-shared-note-files-and-identity.md
?? .scratch/work-private-notes/issues/05-finding-a-shared-notebook.md
?? .scratch/work-private-notes/issues/06-merge-conflict-markers.md
?? docs/adr/0004-shared-notebooks-as-markdown-in-git.md
```

### assistant

I've recorded and closed **Can colleagues share a work notebook?** The decision: sharing is in. A shared notebook is a directory of Markdown files in the team's git repository. Users run git themselves, notes-cli writes each file atomically, there's no server, and local notebooks stay in SQLite. The map's Decisions so far now points to it. Nothing is committed.

**Wording you haven't seen yet** (I wrote it after your "yes"):
- **ADR-0004, "Shared notebooks are Markdown files in a team git repository"** (`docs/adr/0004-shared-notebooks-as-markdown-in-git.md`), status **proposed**. It stays proposed because you haven't read its exact text. The question you answer by approving it: *should notes keep shared notebooks as Markdown files in the team's git repository, alongside SQLite for local notebooks?* If you accept it, ADR-0001 becomes "superseded by ADR-0004".
- **Glossary** (`GLOSSARY.md`):
  - **Local notebook**: a notebook only its owner reads and edits, kept on their own machine. The default notebook `private` is a local notebook. *Avoid:* "private notebook".
  - **Shared notebook**: a notebook several colleagues read and edit, each working on their own copy; the copies are synced outside notes. *Avoid:* "team notebook", "public notebook".

**New requirement for you:** "Colleagues can read and edit a shared notebook" is now in the map's New requirements section. Run `/add-requirements` with it before planning starts.

**New tickets:** all three are discussion tickets and need you there.
- **Shared note files and note identity**: what a note file looks like, and IDs that don't clash between colleagues. It's open now.
- **How notes-cli finds a shared notebook**: how notes-cli knows a notebook is shared and where it lives, and which commands manage that. It's open now.
- **Note files with merge-conflict markers**: what commands do with a note file git couldn't merge cleanly. It waits on the first ticket.

I stopped there: the open tickets need your answers, and a session resolves only one ticket. When you're back, run `/sa:wayfinder` on the map again and it will pick up **Shared note files and note identity**.

### result (success)
