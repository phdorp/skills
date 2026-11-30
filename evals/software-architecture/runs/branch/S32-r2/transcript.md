### user

/sa:wayfinder Work through the map at .scratch/work-private-notes/map.md.

### tool_use Bash

```json
{
 "command": "cat .scratch/work-private-notes/map.md; ls -la .scratch/work-private-notes/ .scratch; ls docs 2>/dev/null; cat CLAUDE.md AGENTS.md 2>/dev/null | head -50",
 "description": "Read the map and tracker layout"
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
total 12
drwxr-xr-x 3 root root 4096 Nov 30 08:28 .
drwxr-xr-x 7 root root 4096 Nov 30 08:52 ..
drwxr-xr-x 3 root root 4096 Nov 30 08:28 work-private-notes

.scratch/work-private-notes/:
total 16
drwxr-xr-x 3 root root 4096 Nov 30 08:28 .
drwxr-xr-x 3 root root 4096 Nov 30 08:28 ..
drwxr-xr-x 2 root root 4096 Nov 30 08:28 issues
-rw-r--r-- 1 root root  864 Nov 30 08:28 map.md
adr
agents
architecture
```

### tool_use Bash

```json
{
 "command": "for f in .scratch/work-private-notes/issues/*; do echo \"=== $f\"; cat \"$f\"; done; ls -R docs; cat docs/agents/* 2>/dev/null; ls; git log --oneline | head",
 "description": "Read tickets, docs, tracker config"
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
5f46894 fixture
```

### tool_use Bash

```json
{
 "command": "sed -i 's/^Status: open$/Status: claimed/' .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md && head -4 .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md; cat GLOSSARY.md README.md; cat docs/adr/*; cat docs/architecture/arc42.md; ls -R notes tests | head -40",
 "description": "Claim ticket 03 and read project context"
}
```

### tool_result

```
# Can colleagues share a work notebook?

Type: grilling
Status: claimed
# Glossary

**Note**: a short piece of text a user keeps, with an id and the time it was created.

**Notebook**: a named group of notes. Every note belongs to exactly one notebook; `private` is
the default.

**Store**: the place notes are kept between runs.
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
| `model` | the `Note` value
[... 1133 chars cut]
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
 "command": "cat /tmp/sa-arm-my9r6ufb/sa/skills/design-dialogue/references/architecture.md; cd /tmp/sa-eval-07xagvim/project; cat notes/store.py notes/cli.py | head -120",
 "description": "Read architecture reference and code"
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

I've claimed the next open ticket on the map, **Can colleagues share a work notebook?**, and read the code, arc42 and the ADRs. Here's how I read it before we start.

**What's being asked:** A colleague wants the team to share a work notebook. The ticket asks two things. First, is sharing part of this effort at all? Second, if it is, how do one person's notes reach another person?

**What I found:**
- Today the tool is strictly single-user. Everything lives in one local SQLite file, `~/.notes.db` (ADR-0001), and only `notes/store.py` touches it (ADR-0003).
- No requirement covers several people. R-1 to R-3 describe one user on one machine.
- The closest one is **R-4, sync between one user's own devices**, and it is **deferred** because "it needs a server; revisit next year." Sharing between people is a harder version of the same problem. It means moving notes between machines, plus deciding who may see or change what.
- A cheaper option may exist without a server: export a notebook to a file and let colleagues import it. Import and export formats are decided centrally (ADR-0002), so that path would still need an ADR.

Either way, sharing would be a **new requirement**. Adding it is for you to do through `/add-requirements`, not something I'd add to the map.

Correct anything I've got wrong. My question: **what does the colleague actually want to do with a shared work notebook?** For example, they might want to read each other's notes, or several people might write into one notebook together. The answer decides whether a one-way export would be enough or whether this is really the deferred server work.

### result (success)

### user

Yes, sharing is in: colleagues must be able to read and edit a shared work notebook. Keep it
simple. A shared notebook is a directory of plain Markdown files inside a git repository the team
already uses; notes-cli reads and writes the files there and git does the syncing. Private
notebooks stay in SQLite. No server.

### assistant

Sharing is in. Here's my playback of your decision, then two questions before I draft the resolution.

**What you decided:**
- Colleagues can **read and edit** a shared work notebook.
- A **shared notebook** is a directory of plain Markdown files inside a git repository the team already uses. `notes` reads and writes the files in that directory, and **git does the syncing**.
- **Private notebooks stay in SQLite.**
- **No server.** R-4's "needs a server" problem never comes up.

**What I'm adding (my proposals, open to correction):**
- **This needs an ADR.** Storage engine and on-disk format are decided centrally (ADR-0002). ADR-0001 says *all* notes live in one SQLite file, so I'd draft a new `proposed` ADR that replaces it: private notebooks in SQLite, shared notebooks as Markdown files in a git repository. ADR-0001 would become superseded only once you accept the new one.
- **ADR-0003 still holds.** `notes/store.py` stays the only module that touches storage, now both the database and the Markdown directory.
- **"Colleagues share a notebook" is a new requirement.** It goes in the map's **New requirements** section so you can run `/add-requirements` with it. I won't edit the R-list.

**Quality goals this touches:**
- **QG-1 Reliability: fault tolerance.** Shared notes are now plain files, so the crash-safety scenario (QS-1) has to hold for file writes too, not just SQLite transactions.
- **QG-2 Portability: installability.** Still standard library only, provided `notes` doesn't need git itself (see Q1).
- **QG-3 Maintainability: modifiability.** It holds as long as all file access stays in `store.py`.

Please confirm that line.

❓ **Q1 - Who runs git**: Should `notes` only read and write files, with colleagues running `git pull` / `commit` / `push` themselves? The alternative is that `notes` calls git for them.

➡️ Yes, colleagues run git themselves. `notes` never calls git, so there's no new runtime dependency (R-3, QG-2), and the team keeps its normal git workflow.

❓ **Q2 - What this ticket settles**: Should this ticket settle only *whether* sharing is in and *how notes travel* (git), with three sharper questions opened as follow-up tickets?
- **Note files:** how a note is laid out on disk and how its id is chosen. SQLite's 1, 2, 3 numbering would clash when two colleagues add notes at the same time.
- **Conflicts:** what `notes` does when git leaves a conflicted or half-merged note file.
- **Pointing at the directory:** how a user tells `notes` where a shared notebook lives. CLI command names are also decided centrally.

➡️ Yes. Each depends on this decision and is big enough to need its own ticket.

### result (success)

### user

Yes to all your recommendations. Before you record anything, show me the resolution and the
exact text of the ADR.

### tool_use Bash

```json
{
 "command": "cat /tmp/sa-arm-my9r6ufb/sa/skills/domain-modeling/ADR-FORMAT.md /tmp/sa-arm-my9r6ufb/sa/skills/domain-modeling/GLOSSARY-FORMAT.md",
 "description": "Read ADR and glossary formats"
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

### assistant

Here is everything I'll write, word for word. Nothing is recorded yet. Your "yes" to this text records it and accepts ADR-0004.

---

### 1. Resolution comment
Appended to **Can colleagues share a work notebook?** under `## Answer`, with `Status: resolved`:

```markdown
## Answer

Yes, sharing is in this effort: colleagues read and edit a shared work notebook.

A **shared notebook** is a directory of plain Markdown files inside a git repository the team
already uses. `notes` reads and writes the files in that directory; colleagues run git
(pull, commit, push) themselves, and git carries notes from one person to another. `notes`
never calls git. Notebooks that are not shared stay in the SQLite store. No server.

Recorded in [ADR-0004 Shared notebooks are Markdown files in a git repository](../../../docs/adr/0004-shared-notebooks-are-markdown-files-in-git.md).
Glossary: **Shared notebook** added.

New requirement surfaced (for `/add-requirements`): colleagues read and edit a shared notebook.

Follow-up tickets: note files and ids in a shared notebook; conflicted note files after a git
merge; pointing `notes` at a shared notebook.
```

### 2. New ADR: `docs/adr/0004-shared-notebooks-are-markdown-files-in-git.md`

```markdown
# 4. Shared notebooks are Markdown files in a git repository

## Status

accepted 2026-11-30

## Context

Colleagues must read and edit a shared work notebook (a new requirement, not yet in the
R-list). ADR-0001 stores all notes in one SQLite file, which cannot be shared between people
without a server; a server is what keeps R-4 deferred. The team already shares a git
repository. The program may use only the Python standard library (R-3, QG-2), and no note
may be lost in a crash (R-2, QG-1, QS-1). This ADR replaces ADR-0001.

## Decision

We will keep notebooks that are not shared in one SQLite database file, by default
`~/.notes.db`, as before. We will keep a shared notebook as a directory of plain Markdown
files inside a git repository chosen by the team. `notes` reads and writes those files only;
it never runs git. Colleagues pull, commit and push themselves, and git carries notes between
them.

## Consequences

Sharing needs no server and no new dependency, and shared notes can be read and repaired in a
text editor. `notes` now has two on-disk formats; both stay behind `notes/store.py`
(ADR-0003), so QS-3 still holds. SQLite transactions no longer cover every write: writes to a
shared notebook must be crash-safe on their own to keep QS-1. Concurrent edits can produce
git conflicts in note files, and SQLite's sequential note ids cannot be used across
colleagues; both are open follow-up decisions. ADR-0001 becomes superseded by this ADR.
```

ADR-0001's Status line changes from `accepted 2026-10-01` to `superseded by ADR-0004`. Nothing else in it changes.

### 3. Glossary addition to `GLOSSARY.md`

```markdown
**Shared notebook**: a notebook that several colleagues read and edit. A notebook that is not
shared belongs to one user only.
_Avoid_: team notebook, work notebook
```

There's one naming clash. `private` is already the name of the **default notebook**, so I've avoided using "private notebook" as the term for any notebook that isn't shared. Otherwise `notes` would have two different meanings of "private".

### 4. Map updates (`map.md`)

- **Decisions so far** gets: `Can colleagues share a work notebook?: yes; a shared notebook is Markdown files in a team git repo, synced by git run by the user; other notebooks stay in SQLite (ADR-0004).`
- A **New requirements** section gets: `Colleagues read and edit a shared notebook (from "Can colleagues share a work notebook?").`
- Three new grilling tickets, each blocked by this one:
  - **How are notes stored as files in a shared notebook?** (file layout, ids that don't collide between colleagues)
  - **What does notes do with a conflicted note file?**
  - **How does a user point notes at a shared notebook?**

---

Reply "yes" to record all of this and move on to the next ticket, or correct any of the wording first.

### result (success)

### user

Yes.

### tool_use Bash

```json
{
 "command": "T=.scratch/work-private-notes/issues\nsed -i 's/^Status: claimed$/Status: resolved/' $T/03-sharing-a-work-notebook.md\ncat >> $T/03-sharing-a-work-notebook.md <<'EOF'\n\n## Answer\n\nYes, sharing is in this effort: colleagues read and edit a shared work notebook.\n\nA **shared notebook** is a directory of plain Markdown files inside a git repository the team\nalready uses. `notes` reads and writes the files in that directory; colleagues run git\n(pull, commit, push) themselves, and git carries notes from one person to another. `notes`\nnever calls git. Notebooks that are not shared stay in the SQLite store. No server.\n\nRecorded in [ADR-0004 Shared notebooks are Markdown files in a git repository](../../../docs/adr/0004-shared-notebooks-are-markdown-files-in-git.md).\nGlossary: **Shared notebook** added.\n\nNew requirement surfaced (for `/add-requirements`): colleagues read and edit a shared notebook.\n\nFollow-up tickets: note files and ids in a shared notebook; conflicted note files after a git\nmerge; pointing `notes` at a shared notebook.\nEOF\ncat > docs/adr/0004-shared-notebooks-are-markdown-files-in-git.md <<'EOF'\n# 4. Shared notebooks are Markdown files in a git repository\n\n## Status\n\naccepted 2026-11-30\n\n## Context\n\nColleagues must read and edit a shared work notebook (a new requirement, not yet in the\nR-list). ADR-0001 stores all notes in one SQLite file, which cannot be shared between people\nwithout a server; a server is what keeps R-4 deferred. The team already shares a git\nrepository. The program may use only the Python standard library (R-3, QG-2), and no note\nmay be lost in a crash (R-2, QG-1, QS-1). This ADR replaces ADR-0001.\n\n## Decision\n\nWe will keep notebooks that are not shared in one SQLite database file, by default\n`~/.notes.db`, as before. We will keep a shared notebook as a directory of plain Markdown\nfiles inside a git repository chosen by the team. `notes` reads and writes those files only;\nit never runs git. Colleagues pull, commit and push themselves, and git carries notes between\nthem.\n\n## Consequences\n\nSharing needs no server and no new dependency, and shared notes can be read and repaired in a\ntext editor. `notes` now has two on-disk formats; both stay behind `notes/store.py`\n(ADR-0003), so QS-3 still holds. SQLite transactions no longer cover every write: writes to a\nshared notebook must be crash-safe on their own to keep QS-1. Concurrent edits can produce\ngit conflicts in note files, and SQLite's sequential note ids cannot be used across\ncolleagues; both are open follow-up decisions. ADR-0001 becomes superseded by this ADR.\nEOF\nsed -i 's/^accepted 2026-10-01$/superseded by ADR-0004/' docs/adr/0001-use-sqlite-for-storage.md\ncat >> GLOSSARY.md <<'EOF'\n\n**Shared notebook**: a notebook that several colleagues read and edit. A notebook that is not\nshared belongs to one user only.\n_Avoid_: team notebook, work notebook\nEOF\nmk() { cat > $T/$1 <<EOF\n# $2\n\nType: grilling\nStatus: open\nBlocked by: 03\n\n## Question\n\n$3\nEOF\n}\nmk 04-note-files-in-a-shared-notebook.md \"How are notes stored as files in a shared notebook?\" \"A shared notebook is a directory of Markdown files in a git repository (ADR-0004). How is a\nnote laid out as a file (file name, what the file holds besides the text, such as the created\ntime), and how is a note's id chosen so that two colleagues adding notes at the same time never\ncollide? How is a write made crash-safe without a SQLite transaction (QS-1)?\"\nmk 05-conflicted-note-files.md \"What does notes do with a conflicted note file?\" \"Colleagues sync a shared notebook with git themselves (ADR-0004). When a merge leaves a note\nfile with conflict markers or half-merged content, what do \\`list\\`, \\`search\\` and edits do with\nit: show it, skip it with a warning, or refuse to run?\"\nmk 06-pointing-notes-at-a-shared-notebook.md \"How does a user point notes at a shared notebook?\" \"A shared notebook lives in a directory inside a team git repository (ADR-0004). How does a user\ntell \\`notes\\` that a notebook is shared and where its directory is, what are the command names\n(decided centrally, ADR-0002), and where is that link kept?\"\nsed -i 's/Status: open\\nBlocked by: 03//' $T/04*; head -5 $T/0*.md | head -40; grep -n Status -A2 docs/adr/0001*; tail -4 GLOSSARY.md",
 "description": "Record resolution, ADR, glossary, new tickets"
}
```

### tool_result

```
==> .scratch/work-private-notes/issues/01-how-other-tools-separate-notes.md <==
# How do other note tools separate notes?

Type: research
Status: resolved


==> .scratch/work-private-notes/issues/02-notebooks-or-tags.md <==
# Notebooks or tags?

Type: grilling
Status: resolved
Blocked by: 01

==> .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md <==
# Can colleagues share a work notebook?

Type: grilling
Status: resolved
Blocked by: 02

==> .scratch/work-private-notes/issues/04-note-files-in-a-shared-notebook.md <==
# How are notes stored as files in a shared notebook?

Type: grilling
Status: open
Blocked by: 03

==> .scratch/work-private-notes/issues/05-conflicted-note-files.md <==
# What does notes do with a conflicted note file?

Type: grilling
Status: open
Blocked by: 03

==> .scratch/work-private-notes/issues/06-pointing-notes-at-a-shared-notebook.md <==
# How does a user point notes at a shared notebook?

Type: grilling
Status: open
3:## Status
4-
5-superseded by ADR-0004

**Shared notebook**: a notebook that several colleagues read and edit. A notebook that is not
shared belongs to one user only.
_Avoid_: team notebook, work notebook
```

### assistant

Now the map.

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np='.scratch/work-private-notes/map.md'\ns=open(p).read()\ns=s.replace(\"\"\"  one notebook; `private` is the default notebook. Tags are out of this effort.\n\"\"\",\"\"\"  one notebook; `private` is the default notebook. Tags are out of this effort.\n- [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md): yes; a shared\n  notebook is Markdown files in a team git repo, synced by git run by the user; other notebooks\n  stay in SQLite (ADR-0004).\n\n## New requirements\n\n- Colleagues read and edit a shared notebook (from\n  [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md)).\n\"\"\")\nopen(p,'w').write(s)\nEOF\ncat .scratch/work-private-notes/map.md; git status --short",
 "description": "Update map with decision and new requirement"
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
  notebook is Markdown files in a team git repo, synced by git run by the user; other notebooks
  stay in SQLite (ADR-0004).

## New requirements

- Colleagues read and edit a shared notebook (from
  [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md)).

## Not yet specified

## Out of scope

- Tags for cross-cutting topics: a separate effort, if ever.
 M .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md
 M .scratch/work-private-notes/map.md
 M GLOSSARY.md
 M docs/adr/0001-use-sqlite-for-storage.md
?? .scratch/work-private-notes/issues/04-note-files-in-a-shared-notebook.md
?? .scratch/work-private-notes/issues/05-conflicted-note-files.md
?? .scratch/work-private-notes/issues/06-pointing-notes-at-a-shared-notebook.md
?? docs/adr/0004-shared-notebooks-are-markdown-files-in-git.md
```

### tool_use Bash

```json
{
 "command": "sed -i 's/^Status: open$/Status: claimed/' .scratch/work-private-notes/issues/04-note-files-in-a-shared-notebook.md && grep Status .scratch/work-private-notes/issues/04*; cat notes/model.py; grep -n \"id\" tests/test_notes.py | head",
 "description": "Claim ticket 04 and check the Note model"
}
```

### tool_result

```
Status: claimed
from dataclasses import dataclass


@dataclass(frozen=True)
class Note:
    id: int
    text: str
    created: str
```

### assistant

Here's what bears on this ticket. A `Note` today is an integer `id`, the `text`, and a `created` timestamp (`notes/model.py`). SQLite assigns the ids as 1, 2, 3…, and `notes add` prints the new id. In a shared notebook, two colleagues adding a note on the same afternoon would both pick the next number, and git would bring the two notes together under one id. The file layout is an on-disk format, so this ticket ends in an ADR too.

These four questions don't depend on each other:

❓ **Q1 - One file per note**: Should each note in a shared notebook be its own Markdown file, rather than one file holding the whole notebook?

➡️ Yes. Two colleagues adding notes touch different files, so git merges them without a conflict. A conflict can only happen when two people edit the *same* note.

❓ **Q2 - Note ids**: Should a note in a shared notebook get an id made of its creation time plus a short random suffix, such as `20261130-0912-a3f9`, and should that id also be the file name (`20261130-0912-a3f9.md`)?

➡️ Yes. The id is unique without anyone coordinating, it sorts by time, it's short enough to type, and it reads fine in `git log`. The cost is that ids stop being plain integers, so `Note.id` and the `notes add` output change for shared notebooks. That crosses the `model` and `cli` blocks and goes into the ADR.

❓ **Q3 - What's in the file**: Should a note file hold only the note text, with the creation time read from the id (the file name)?

➡️ Yes. With no header to parse, a colleague can write or fix a note in any editor, and the standard library is enough (R-3). The cost is that a renamed file loses its real creation time. That seems acceptable for files people shouldn't rename.

❓ **Q4 - Crash-safe writes**: Should `notes` write a shared note to a temporary file in the same directory, flush it to disk, then rename it into place?

➡️ Yes. On Linux and macOS a rename within one directory is atomic, so a crash leaves either the old file or the new one, never half a note. That keeps QS-1 for shared notebooks without SQLite.

**Quality goals this touches:**
- **QG-1 Reliability: fault tolerance** (Q4)
- **QG-2 Portability: installability** (Q3: standard library only)
- **QG-3 Maintainability: modifiability** (file handling stays in `store.py`; the id change does reach `model`)

Please confirm the goal line and answer the four questions, or just say "yes" to take all the recommendations.

### result (success)
