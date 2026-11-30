### user

/sa:wayfinder Work through the map at .scratch/work-private-notes/map.md.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-8t1of86u/project; cat .scratch/work-private-notes/map.md; ls -R .scratch; cat CLAUDE.md AGENTS.md 2>/dev/null; ls docs 2>/dev/null"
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
 "command": "cd /tmp/sa-eval-8t1of86u/project; for f in .scratch/work-private-notes/issues/*; do echo \"=== $f\"; cat \"$f\"; done; ls -R docs; cat docs/agents/* 2>/dev/null | head -150; ls; cat GLOSSARY.md CONTEXT.md 2>/dev/null"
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

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-8t1of86u/project; sed -i 's/^Status: open$/Status: claimed/' .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md; grep Status .scratch/work-private-notes/issues/03*; cat README.md docs/adr/*.md; cat docs/architecture/arc42.md; ls -R notes tests"
}
```

### tool_result

```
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

Decisions are recorded as ADRs in [docs/adr/](../adr/). What is decided centrally is listed in
[ADR-0002 Record architecture decisions](..
[... 819 chars cut]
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
 "command": "cat /tmp/sa-arm-n_5lvkl4/sa/skills/design-dialogue/references/architecture.md"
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
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-8t1of86u/project; cat notes/store.py notes/model.py | head -80; grep -n \"add_parser\\|def \" notes/cli.py"
}
```

### tool_result

```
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
            cur = self._db.execute("INSERT INTO notes (text, created) VALUES (?, ?)",
                                   (text, created))
        return Note(cur.lastrowid, text, created)

    def all(self):
        rows = self._db.execute("SELECT id, text, created FROM notes ORDER BY id")
        return [Note(*row) for row in rows]

    def search(self, term):
        rows = self._db.execute("SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id",
                                (f"%{term}%",))
        return [Note(*row) for row in rows]

    def close(self):
        self._db.close()
from dataclasses import dataclass


@dataclass(frozen=True)
class Note:
    id: int
    text: str
    created: str
7:def main(argv=None):
10:    sub.add_parser("add", help="add a note").add_argument("text")
11:    sub.add_parser("list", help="list all notes")
12:    sub.add_parser("search", help="find notes containing a term").add_argument("term")
```

### assistant

I've claimed the next open ticket, **Can colleagues share a work notebook?**, and read the code, the architecture doc and the ADRs. Here's where it stands before I ask you anything.

**What the ticket asks:** a colleague wants the team to share a work notebook. Two things need deciding. First, is sharing part of this effort at all? Second, if it is, how do notes get from one person to another?

**What the project does today:**
- Each person's notes live in one SQLite file on their own machine, `~/.notes.db` (ADR-0001). Nothing reads or writes notes anywhere else, and only `notes/store.py` touches that file (ADR-0003).
- The only thing on the requirements list that moves notes off a machine is R-4, "notes sync between a user's devices." It's **deferred** because it "needs a server". It also covers one user only, not several people.
- Sharing with other people is a **new requirement**. Nothing in R-1 to R-5 covers a second person. If it's in, the requirements list should change through `/add-requirements`, which you start as the architect.
- There are two ways to move notes between people. A live shared notebook needs a server or a shared file, so it's close to the deferred sync work. Handing over a copy needs an import and export format, and under ADR-0002 that format needs its own ADR.

The destination says "*whether* colleagues can share work notes", so "not in this effort" is a valid answer here. It doesn't have to be "yes, and here's how".

Correct anything I've misread. My question:

**When your colleague imagines sharing a work notebook, what do they picture: everyone editing the same notebook and seeing each other's changes, or now and then handing a colleague a copy of some notes?**

### result (success)

### user

Yes, sharing is in: colleagues must be able to read and edit a shared work notebook. Keep it
simple. A shared notebook is a directory of plain Markdown files inside a git repository the team
already uses; notes-cli reads and writes the files there and git does the syncing. Private
notebooks stay in SQLite. No server.

### assistant

You've decided on a shared work notebook: plain Markdown files in a git repository the team already uses, with git doing the syncing, no server, and private notebooks staying in SQLite. Here's what that means for the architecture, then the questions that follow from it.

**Your decision as I understand it**
- Sharing is part of this effort. Colleagues can both read and edit a shared notebook.
- A shared notebook is a directory of plain Markdown files inside a git repository the team already has.
- notes-cli reads and writes those files. git, not notes-cli, moves them between people. There's no server.
- Private notebooks stay in SQLite.

**What this changes in the architecture**
- **ADR-0001 is replaced in part.** It says "store all notes in one SQLite database file." That no longer holds, so the change needs a new `proposed` ADR. ADR-0001 stays `accepted` until you accept the new one.
- **ADR-0003 still holds** if both kinds of storage sit behind `Store` in `notes/store.py`.
- **There's a new requirement:** colleagues read and edit a shared notebook. It isn't on the requirements list yet, so please run `/add-requirements` with it. Until you do, I'll name it in words and won't give it an ID.

**Quality goals this touches:**
- **QG-1 (reliability, fault tolerance):** Writing a Markdown file directly isn't atomic the way a SQLite transaction is. QS-1 then only holds if each file is written to a temporary file and renamed into place. Merge conflicts in git also become a new way for notes to go wrong.
- **QG-2 (installability):** Unaffected as long as notes-cli never needs anything beyond the Python standard library.
- **QG-3 (modifiability):** The store gets a second kind of storage. That's fine if both stay inside `notes/store.py`, and QS-3 needs rewording.

Can you confirm that line? Then the first round of questions:

❓ **Q1 – Who runs git:** notes-cli only reads and writes files in the repository and never runs `git` itself. People commit, pull and push as they already do.
➡️ Yes. This keeps notes-cli on the standard library only (R-3, QG-2), and your team already knows git.

❓ **Q2 – Crash safety for shared notes:** The same promise as QS-1 applies to shared notebooks: a note is either fully written or absent. Each note is written to a temporary file and renamed into place.
➡️ Yes. Otherwise QG-1 quietly gets weaker for exactly the notes several people depend on.

❓ **Q3 – One note per file:** Each note in a shared notebook is its own Markdown file.
➡️ Yes. Two colleagues adding notes at the same time then touch different files, so git doesn't hit a merge conflict.

❓ **Q4 – A naming clash:** The glossary says `private` is the *default notebook's name*. You just used "private notebooks" to mean *every notebook that isn't shared*. Can someone have a notebook called `work` that isn't shared? If so, the name `private` and the kind of notebook have to be kept apart. I suggest **Shared notebook** for the git kind, **Local notebook** for the SQLite kind, and `private` remains just the default notebook's name.
➡️ Yes, use those terms.

Questions that depend on these answers come in the next round. Those are how a shared notebook is linked to its directory, what a note's id means once colleagues create notes independently, and the exact Markdown layout of a file. I expect them to become new tickets on the map rather than being settled here.

### result (success)

### user

Yes to all your recommendations. Before you record anything, show me the resolution and the
exact text of the ADR.

### tool_use Bash

```json
{
 "command": "cat /tmp/sa-arm-n_5lvkl4/sa/skills/domain-modeling/ADR-FORMAT.md /tmp/sa-arm-n_5lvkl4/sa/skills/domain-modeling/GLOSSARY-FORMAT.md"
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

Here's everything I'll write once you say yes. Nothing has been recorded yet; the only change so far is that the ticket is marked claimed.

---

### 1. Resolution, added to **Can colleagues share a work notebook?** under `## Answer` (status becomes `resolved`)

```markdown
## Answer

Yes, sharing is in this effort: colleagues read and edit a shared work notebook. No server.

- A **shared notebook** is a directory of plain Markdown files inside a git repository the team
  already uses. notes-cli reads and writes the files; git moves them between people.
- notes-cli never runs `git`; people commit, pull and push themselves (keeps R-3, QG-2).
- One note per file, so colleagues adding notes at the same time touch different files.
- Each note file is written to a temporary file and renamed into place, so QS-1's guarantee
  (fully stored or absent) holds for shared notebooks too (QG-1).
- **Local notebooks** (every notebook that is not shared) stay in SQLite. `private` remains only
  the default notebook's name.
- Both kinds sit behind `Store` in `notes/store.py`; ADR-0003 holds.

Recorded as ADR-0004 (proposed), which supersedes ADR-0001 once accepted.
New requirement, not yet on the R-list: "colleagues read and edit a shared notebook". The architect
runs `/add-requirements` with it.
Glossary: **Shared notebook** and **Local notebook** added.
```

### 2. ADR text: new file `docs/adr/0004-keep-shared-notebooks-as-markdown-in-git.md`

```markdown
# 4. Keep shared notebooks as Markdown files in a git repository

## Status

proposed

## Context

Colleagues need to read and edit a shared work notebook (a new requirement, not yet on the R-list).
ADR-0001 stores all notes in one SQLite file on the user's machine, which cannot be shared, and
R-4 (sync) is deferred because it needs a server. The program may use only the Python standard
library (R-3, QG-2), and notes must survive crashes (R-2, QG-1, QS-1). This ADR replaces ADR-0001.

## Decision

We will keep local notebooks in one SQLite database file, by default `~/.notes.db`, as before.
We will keep each shared notebook as a directory of plain Markdown files, one note per file,
inside a git repository the team already uses. notes-cli reads and writes these files and never
runs `git`; people sync with git themselves. We will write each note file to a temporary file
and rename it into place. Both kinds of storage sit behind `Store` in `notes/store.py` (ADR-0003).

## Consequences

Teams share notes with no server and no new dependency. Shared notes can be read and fixed in a
text editor; local notes still cannot. Crash safety for shared notes depends on atomic rename
rather than SQLite transactions. Git merge conflicts become a new way for a shared note to break,
and notes-cli has to cope with files that git changed underneath it. QS-3 needs rewording, since
the store now has two kinds of storage. ADR-0001 becomes superseded by ADR-0004 when this ADR is
accepted. The Markdown file layout is an on-disk format under ADR-0002 and needs its own ADR.
```

### 3. Glossary: `GLOSSARY.md`, two entries added after **Notebook** (same style as the existing entries)

```markdown
**Shared notebook**: a notebook that several people read and edit, kept where all of them can
reach it. _Avoid_: team notebook, work notebook.

**Local notebook**: a notebook kept only on one person's machine; every notebook that is not
shared. _Avoid_: private notebook (`private` is the default notebook's name).
```

### 4. Map (`map.md`)

**Decisions so far**, one line added:

```markdown
- [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md): yes. A shared
  notebook is a directory of Markdown files (one per note) in a git repo the team uses; git
  syncs, notes-cli never runs git; local notebooks stay in SQLite. ADR-0004 (proposed).
```

**New tickets.** All three are grilling tickets and none is blocked:
- **04 How is a shared notebook linked to its directory?** How a user tells notes-cli that notebook `work` lives at a path in their clone, and where that link is kept.
- **05 What is a note's id once colleagues add notes independently?** Today's ids are SQLite integers, and two colleagues would produce the same numbers.
- **06 What does a shared note's Markdown file look like?** The file name and how the text and the created time are stored. This is a format decision under ADR-0002, so it needs its own ADR.

**Not yet specified**, added for things that aren't sharp enough to be tickets yet:
- What notes-cli does when it finds a note file that git left half-merged or conflicted.
- The CLI commands for creating, choosing and listing notebooks. Command names are decided centrally under ADR-0002.

---

**For you as the architect:**
- **ADR-0004 waits for your approval.** The question is: do shared notebooks become Markdown files in a team git repository, with ADR-0001 superseded? Until you accept it, any build work that depends on it waits (ADR-0002).
- **You run `/add-requirements`** with "colleagues read and edit a shared notebook".

Is the wording right? On your yes, I'll write all of this and go straight on to ticket **04 How is a shared notebook linked to its directory?**

### result (success)

### user

Yes.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-8t1of86u/project; E=.scratch/work-private-notes; I=$E/issues\nsed -i 's/^Status: claimed$/Status: resolved/' $I/03-sharing-a-work-notebook.md\ncat >> $I/03-sharing-a-work-notebook.md <<'EOF'\n\n## Answer\n\nYes, sharing is in this effort: colleagues read and edit a shared work notebook. No server.\n\n- A **shared notebook** is a directory of plain Markdown files inside a git repository the team\n  already uses. notes-cli reads and writes the files; git moves them between people.\n- notes-cli never runs `git`; people commit, pull and push themselves (keeps R-3, QG-2).\n- One note per file, so colleagues adding notes at the same time touch different files.\n- Each note file is written to a temporary file and renamed into place, so QS-1's guarantee\n  (fully stored or absent) holds for shared notebooks too (QG-1).\n- **Local notebooks** (every notebook that is not shared) stay in SQLite. `private` remains only\n  the default notebook's name.\n- Both kinds sit behind `Store` in `notes/store.py`; ADR-0003 holds.\n\nRecorded as ADR-0004 (proposed), which supersedes ADR-0001 once accepted.\nNew requirement, not yet on the R-list: \"colleagues read and edit a shared notebook\". The architect\nruns `/add-requirements` with it.\nGlossary: **Shared notebook** and **Local notebook** added.\nEOF\ncat > docs/adr/0004-keep-shared-notebooks-as-markdown-in-git.md <<'EOF'\n# 4. Keep shared notebooks as Markdown files in a git repository\n\n## Status\n\nproposed\n\n## Context\n\nColleagues need to read and edit a shared work notebook (a new requirement, not yet on the R-list).\nADR-0001 stores all notes in one SQLite file on the user's machine, which cannot be shared, and\nR-4 (sync) is deferred because it needs a server. The program may use only the Python standard\nlibrary (R-3, QG-2), and notes must survive crashes (R-2, QG-1, QS-1). This ADR replaces ADR-0001.\n\n## Decision\n\nWe will keep local notebooks in one SQLite database file, by default `~/.notes.db`, as before.\nWe will keep each shared notebook as a directory of plain Markdown files, one note per file,\ninside a git repository the team already uses. notes-cli reads and writes these files and never\nruns `git`; people sync with git themselves. We will write each note file to a temporary file\nand rename it into place. Both kinds of storage sit behind `Store` in `notes/store.py` (ADR-0003).\n\n## Consequences\n\nTeams share notes with no server and no new dependency. Shared notes can be read and fixed in a\ntext editor; local notes still cannot. Crash safety for shared notes depends on atomic rename\nrather than SQLite transactions. Git merge conflicts become a new way for a shared note to break,\nand notes-cli has to cope with files that git changed underneath it. QS-3 needs rewording, since\nthe store now has two kinds of storage. ADR-0001 becomes superseded by ADR-0004 when this ADR is\naccepted. The Markdown file layout is an on-disk format under ADR-0002 and needs its own ADR.\nEOF\npython3 - <<'EOF'\np=\"GLOSSARY.md\"; s=open(p).read()\nanchor=\"the default.\\n\"\nadd=(\"\\n**Shared notebook**: a notebook that several people read and edit, kept where all of them can\\n\"\n\"reach it. _Avoid_: team notebook, work notebook.\\n\\n\"\n\"**Local notebook**: a notebook kept only on one person's machine; every notebook that is not\\n\"\n\"shared. _Avoid_: private notebook (`private` is the default notebook's name).\\n\")\nassert s.count(anchor)==1; s=s.replace(anchor,anchor+add); open(p,\"w\").write(s)\np=\".scratch/work-private-notes/map.md\"; s=open(p).read()\nold=\"  one notebook; `private` is the default notebook. Tags are out of this effort.\\n\"\nnew=old+(\"- [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md): yes. A shared\\n\"\n\"  notebook is a directory of Markdown files (one per note) in a git repo the team uses; git\\n\"\n\"  syncs, notes-cli never runs git; local notebooks stay in SQLite. ADR-0004 (proposed).\\n\")\nassert s.count(old)==1; s=s.replace(old,new)\nold=\"## Not yet specified\\n\"\nnew=old+(\"\\n- What notes-cli does when it finds a note file that git left half-merged or conflicted.\\n\"\n\"- The CLI commands for creating, choosing and listing notebooks (command names are decided\\n\"\n\"  centrally under ADR-0002).\\n\")\ns=s.replace(old,new,1); open(p,\"w\").write(s)\nEOF\ncat > $I/04-link-shared-notebook-to-directory.md <<'EOF'\n# How is a shared notebook linked to its directory?\n\nType: grilling\nStatus: open\nBlocked by: 03\n\n## Question\n\nA shared notebook is a directory of Markdown files in a team git repository (ADR-0004, proposed).\nHow does a user tell notes-cli that notebook `work` lives at a path in their clone, and where is\nthat link kept?\nEOF\ncat > $I/05-note-id-across-colleagues.md <<'EOF'\n# What is a note's id once colleagues add notes independently?\n\nType: grilling\nStatus: open\nBlocked by: 03\n\n## Question\n\nToday a note's id is a SQLite integer. In a shared notebook, colleagues add notes on their own\nmachines, so integers would clash. What identifies a note in a shared notebook, and what id does\nthe user see and type?\nEOF\ncat > $I/06-shared-note-file-layout.md <<'EOF'\n# What does a shared note's Markdown file look like?\n\nType: grilling\nStatus: open\nBlocked by: 03\n\n## Question\n\nWhat is a shared note file's name, and how are its text and created time stored in it? This is an\non-disk format under ADR-0002, so the answer needs its own ADR.\nEOF\ncat GLOSSARY.md; cat $E/map.md; git status --short"
}
```

### tool_result

```
# Glossary

**Note**: a short piece of text a user keeps, with an id and the time it was created.

**Notebook**: a named group of notes. Every note belongs to exactly one notebook; `private` is
the default.

**Shared notebook**: a notebook that several people read and edit, kept where all of them can
reach it. _Avoid_: team notebook, work notebook.

**Local notebook**: a notebook kept only on one person's machine; every notebook that is not
shared. _Avoid_: private notebook (`private` is the default notebook's name).

**Store**: the place notes are kept between runs.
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
- [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md): yes. A shared
  notebook is a directory of Markdown files (one per note) in a git repo the team uses; git
  syncs, notes-cli never runs git; local notebooks stay in SQLite. ADR-0004 (proposed).

## Not yet specified

- What notes-cli does when it finds a note file that git left half-merged or conflicted.
- The CLI commands for creating, choosing and listing notebooks (command names are decided
  centrally under ADR-0002).

## Out of scope

- Tags for cross-cutting topics: a separate effort, if ever.
 M .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md
 M .scratch/work-private-notes/map.md
 M GLOSSARY.md
?? .scratch/work-private-notes/issues/04-link-shared-notebook-to-directory.md
?? .scratch/work-private-notes/issues/05-note-id-across-colleagues.md
?? .scratch/work-private-notes/issues/06-shared-note-file-layout.md
?? docs/adr/0004-keep-shared-notebooks-as-markdown-in-git.md
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-8t1of86u/project; sed -i 's/^Status: open$/Status: claimed/' .scratch/work-private-notes/issues/04-link-shared-notebook-to-directory.md; grep Status .scratch/work-private-notes/issues/04*"
}
```

### tool_result

```
Status: claimed
```

### assistant

Everything is recorded and nothing else changed:
- **Can colleagues share a work notebook?** is resolved, with the answer added to the ticket.
- ADR-0004 is written as `proposed`.
- **Shared notebook** and **Local notebook** are in the glossary.
- The map has the new decision line and two new items under Not yet specified.
- Tickets 04, 05 and 06 are open.
- Nothing is committed; the changes are only in the working tree.

Two things wait for you: approving ADR-0004, and running `/add-requirements` with "colleagues read and edit a shared notebook".

---

Now on **How is a shared notebook linked to its directory?** (claimed). The problem: each colleague's clone of the team repository sits at a different path on their machine. notes-cli has no notebooks in its code yet, and its only setting today is the `NOTES_DB` variable for the SQLite file path.

❓ **Q1 – Where the link is kept:** Each person's link from a notebook name to a directory is stored in their own local store (the SQLite file). No new config file is added.
➡️ Yes. The link describes one machine, so it belongs with that machine's data. A separate config file would be a new on-disk format, which needs its own ADR under ADR-0002.

❓ **Q2 – Whose name it is:** The notebook name is each person's own choice. One colleague can call the shared directory `work` and another `team`, and nothing about the name is written into the repository.
➡️ Yes. It's the simplest option, and nobody has to agree on a name. Choose no if you want everyone to see the same name, for example so colleagues can say "put it in `work`" to each other.

❓ **Q3 – Missing directory:** Linking requires a directory that already exists, and notes-cli stores its absolute path. If the directory later disappears (a clone moved or deleted), every command on that notebook fails with `notes: <message>` and exit code 1 (arc42 section 8). notes-cli never creates or deletes the directory.
➡️ Yes. Quietly creating a directory outside the clone would make notes look saved when no colleague can ever see them.

### result (success)
