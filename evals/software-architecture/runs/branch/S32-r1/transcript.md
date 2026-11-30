### user

/sa:wayfinder Work through the map at .scratch/work-private-notes/map.md.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-6qugfib1/project; cat .scratch/work-private-notes/map.md; ls -la .scratch/work-private-notes/ .scratch; ls; cat CLAUDE.md AGENTS.md 2>/dev/null; ls docs 2>/dev/null"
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
GLOSSARY.md
README.md
docs
notes
tests
adr
agents
architecture
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-6qugfib1/project; for f in .scratch/work-private-notes/issues/*; do echo \"=== $f\"; cat \"$f\"; done; ls -R docs; cat docs/agents/*; cat GLOSSARY.md README.md; ls docs/adr; "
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
0001-use-sqlite-for-storage.md
0002-record-architecture-decisions.md
0003-cli-reaches-storage-only-through-store.md
```

### assistant

Ticket "Can colleagues share a work notebook?" is the only frontier ticket. Claiming it first.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-6qugfib1/project; sed -i 's/^Status: open$/Status: claimed/' .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md; head -5 .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md; cat docs/architecture/arc42.md docs/adr/*; ls notes tests; git log --oneline | head"
}
```

### tool_result

```
# Can colleagues share a work notebook?

Type: grilling
Status: claimed
Blocked by: 02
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

Work that depends on a de
[... 576 chars cut]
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
 "command": "cat /tmp/sa-arm-wz9871m8/sa/skills/design-dialogue/references/architecture.md; cd /tmp/sa-eval-6qugfib1/project; cat notes/store.py notes/cli.py | head -120"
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

I've claimed **Can colleagues share a work notebook?**. It's the only ticket on the frontier, since **Notebooks or tags?** is resolved. Here is what I found before we start.

**The question:** a colleague wants the team to share a work notebook. Should this effort include sharing, and if it does, how do notes get from one person to another?

**What the project says today:**
- `notes` is a single-user tool. All notes live in one SQLite file (`~/.notes.db`), and you can point `NOTES_DB` at a different file. There is no concept of a user or an owner anywhere.
- None of the requirements cover sharing between *people*. The closest is R-4, "notes sync between a user's devices", which is **deferred** because "it needs a server." Sharing between colleagues is a harder version of that problem.
- Under the "Record architecture decisions" ADR, any sharing route lands on a decision you make centrally. Export/import formats and the on-disk format are both on that list. Several people writing to one shared SQLite file would also put QG-1 (crash safety) at risk.
- That makes sharing a **new requirement**, not just a feature. If you want it, it goes through `/add-requirements`; I can only record that it surfaced.

So we have two clean outcomes: rule sharing out of scope, like tags, or keep it in and decide the route.

Correct me if I've misread anything. My question: **what did the colleague actually want to do with a shared notebook? For example, read the team's notes, add to them, or just hand notes over now and then?**

Or if you'd rather I just make a recommendation, say so.

### result (success)

### user

Yes, sharing is in: colleagues must be able to read and edit a shared work notebook. Keep it
simple. A shared notebook is a directory of plain Markdown files inside a git repository the team
already uses; notes-cli reads and writes the files there and git does the syncing. Private
notebooks stay in SQLite. No server.

### assistant

Here's what I heard, with your words kept separate from what I've added.

**What you decided:**
- Sharing is in scope. Colleagues can both **read and edit** a shared work notebook.
- A **shared notebook** is a directory of plain Markdown files inside a git repository the team already uses.
- notes-cli reads and writes those files. git does the syncing. There is no server.
- **Private notebooks** stay in SQLite, as they are now.

**What this means for the architecture:**
- This changes the "Use SQLite for storage" ADR, which says "store *all* notes in one SQLite database file." It needs a new ADR that replaces it. That ADR stays `proposed` until you approve its wording.
- The on-disk format of a shared notebook is on the list of decisions made centrally, so it needs its own decision.
- "Colleagues share a notebook" is a **new requirement**. No existing requirement covers it, and R-4 only covers one user's own devices. I'll list it under New requirements on the map so you can run `/add-requirements` with it.

**Quality goals this touches:**
- **QG-1 Reliability: fault tolerance.** Markdown files don't get SQLite transactions, so a crash in the middle of `add` could leave a half-written file unless writes are made atomic.
- **QG-2 Portability: installability.** This is fine as long as notes-cli never calls git itself.
- **QG-3 Maintainability: modifiability.** The store now has two kinds of backend. The "CLI reaches storage only through the store module" ADR still holds if `store` stays the only block that touches the files.

Is that line right?

❓ **Q1 – Who runs git?** notes-cli only reads and writes files in the directory, and each colleague runs `git pull`/`git push` themselves. notes-cli never calls git.

➡️ Yes. This keeps R-3 (standard library only) and adds no dependency.

❓ **Q2 – What does "edit" mean?** Colleagues edit shared notes by opening the Markdown files in their own editor. This ticket doesn't add an `edit` command, and notes-cli has to cope with files that were edited by hand.

➡️ Yes. The files are plain text so that people can edit them directly.

❓ **Q3 – Where do the details get settled?** File layout and note ids, how a notebook gets registered as shared, and atomic writes under QG-1 each become a new ticket on the map, not something we settle in this one.

➡️ Yes. Each is its own decision, and the id question needs care: today's ids are SQLite integers, which would collide between colleagues.

### result (success)

### user

Yes to all your recommendations. Before you record anything, show me the resolution and the
exact text of the ADR.

### tool_use Bash

```json
{
 "command": "cat /tmp/sa-arm-wz9871m8/sa/skills/domain-modeling/ADR-FORMAT.md /tmp/sa-arm-wz9871m8/sa/skills/domain-modeling/GLOSSARY-FORMAT.md"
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

Here's everything I'll write once you say yes. Nothing has been recorded yet; the ticket is still `claimed`.

---

### 1. Resolution: appended to "Can colleagues share a work notebook?" under `## Answer`

```markdown
## Answer

Yes, sharing is in this effort: colleagues read and edit a shared work notebook.

- A **shared notebook** is a directory of plain Markdown files inside a git repository the team
  already uses. notes-cli reads and writes the files; each colleague syncs with git themselves
  (`git pull` / `git push`). notes-cli never calls git, and there is no server.
- Private notebooks stay in SQLite.
- Colleagues edit shared notes by opening the Markdown files in their own editor; this effort
  adds no `edit` command, and notes-cli must cope with hand-edited files.
- The storage change is recorded as ADR-0004 (replaces ADR-0001).
- Follow-ups graduated to tickets: the file layout and note ids of a shared notebook, how a
  notebook is registered as shared, and crash-safe writes to shared notes (QG-1).
- New requirement surfaced (not in the R-list): colleagues share a notebook, reading and editing
  it. For the architect to add with `/add-requirements`.

Glossary: **Shared notebook** and **Private notebook** added.
```

### 2. New ADR: `docs/adr/0004-store-shared-notebooks-as-markdown-in-git.md`

```markdown
# 4. Store shared notebooks as Markdown files in a git repository

## Status

accepted 2026-11-30

## Context

Colleagues must read and edit a shared work notebook (a new requirement, not yet in the R-list).
ADR-0001 stores all notes in one SQLite database file, which a team cannot share without a server,
and a server is out (R-4 is deferred for that reason). The team already uses a git repository.
The program may use only the Python standard library (R-3, QG-2). Notes must survive crashes
(R-2, QG-1, QS-1). Contributors must be able to change storage in one module (QG-3, QS-3).
This ADR replaces ADR-0001.

## Decision

We will store each private notebook in the SQLite database file, by default `~/.notes.db`, as
ADR-0001 decided. We will store each shared notebook as a directory of plain Markdown files
inside a git repository the team already uses. notes-cli reads and writes those files; users
sync them with git themselves. notes-cli does not call git and adds no dependency.

## Consequences

Teams share notes without a server, and shared notes can be read, edited and repaired in a text
editor. Shared notes get no SQLite transactions: crash safety for them must come from how files
are written, still to be decided against QS-1. notes-cli must accept hand-edited files and notes
created by colleagues, so note ids can no longer be SQLite integers alone; the file layout and id
scheme need their own ADR. ADR-0003 still holds: `notes/store.py` stays the only module that
touches either the database or the notebook files, and it now has two backends. Merge conflicts
are resolved in git, outside notes-cli.
```

Your "yes" to this text accepts it, which is why the Status reads `accepted 2026-11-30`. If you'd rather approve it separately, say so and it goes in as `proposed`.

### 3. ADR-0001's Status changes to

```markdown
superseded by ADR-0004
```

Only the Status changes. The rest of ADR-0001 stays as it is.

### 4. Glossary entries, added under **Notebook** in `GLOSSARY.md`

```markdown
**Shared notebook**: a notebook that colleagues read and edit together; its notes are plain text
files in a repository the team already uses.

**Private notebook**: a notebook only its owner sees. `private` is the default private notebook.
```

### 5. Map updates

- **Decisions so far** gets this line:
  `- [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md): yes; a shared notebook is a directory of Markdown files in the team's git repo, synced by git, no server; private notebooks stay in SQLite (ADR-0004).`
- A new **New requirements** section gets this line:
  `- Colleagues share a notebook, reading and editing it (surfaced by [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md)).`

### 6. New tickets (all `Type: grilling`, `Status: open`, `Blocked by: 03`)

- **04 – How are shared notes laid out and identified?** What file layout and note-id scheme does a shared notebook use, so notes created by different colleagues never collide and hand-edited files stay readable?
- **05 – How does a notebook become shared?** How does a user tell notes-cli that a notebook lives in a git-repository directory? Which command does it, and where is that link remembered?
- **06 – How are shared notes written crash-safely?** How does notes-cli write a Markdown note so that a kill during `add` leaves the note either fully stored or absent (QS-1)? *(Also `Blocked by: 04`.)*

Is this text right? On your "yes" I'll record it all, close this ticket, and move on to **How are shared notes laid out and identified?**

### result (success)

### user

Yes.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-6qugfib1/project\nD=.scratch/work-private-notes\nf=$D/issues/03-sharing-a-work-notebook.md\nsed -i 's/^Status: claimed$/Status: resolved/' $f\ncat >> $f <<'EOF'\n\n## Answer\n\nYes, sharing is in this effort: colleagues read and edit a shared work notebook.\n\n- A **shared notebook** is a directory of plain Markdown files inside a git repository the team\n  already uses. notes-cli reads and writes the files; each colleague syncs with git themselves\n  (`git pull` / `git push`). notes-cli never calls git, and there is no server.\n- Private notebooks stay in SQLite.\n- Colleagues edit shared notes by opening the Markdown files in their own editor; this effort\n  adds no `edit` command, and notes-cli must cope with hand-edited files.\n- The storage change is recorded as ADR-0004 (replaces ADR-0001).\n- Follow-ups graduated to tickets: the file layout and note ids of a shared notebook, how a\n  notebook is registered as shared, and crash-safe writes to shared notes (QG-1).\n- New requirement surfaced (not in the R-list): colleagues share a notebook, reading and editing\n  it. For the architect to add with `/add-requirements`.\n\nGlossary: **Shared notebook** and **Private notebook** added.\nEOF\ncat > docs/adr/0004-store-shared-notebooks-as-markdown-in-git.md <<'EOF'\n# 4. Store shared notebooks as Markdown files in a git repository\n\n## Status\n\naccepted 2026-11-30\n\n## Context\n\nColleagues must read and edit a shared work notebook (a new requirement, not yet in the R-list).\nADR-0001 stores all notes in one SQLite database file, which a team cannot share without a server,\nand a server is out (R-4 is deferred for that reason). The team already uses a git repository.\nThe program may use only the Python standard library (R-3, QG-2). Notes must survive crashes\n(R-2, QG-1, QS-1). Contributors must be able to change storage in one module (QG-3, QS-3).\nThis ADR replaces ADR-0001.\n\n## Decision\n\nWe will store each private notebook in the SQLite database file, by default `~/.notes.db`, as\nADR-0001 decided. We will store each shared notebook as a directory of plain Markdown files\ninside a git repository the team already uses. notes-cli reads and writes those files; users\nsync them with git themselves. notes-cli does not call git and adds no dependency.\n\n## Consequences\n\nTeams share notes without a server, and shared notes can be read, edited and repaired in a text\neditor. Shared notes get no SQLite transactions: crash safety for them must come from how files\nare written, still to be decided against QS-1. notes-cli must accept hand-edited files and notes\ncreated by colleagues, so note ids can no longer be SQLite integers alone; the file layout and id\nscheme need their own ADR. ADR-0003 still holds: `notes/store.py` stays the only module that\ntouches either the database or the notebook files, and it now has two backends. Merge conflicts\nare resolved in git, outside notes-cli.\nEOF\npython3 - <<'EOF'\nimport re\np='docs/adr/0001-use-sqlite-for-storage.md'\ns=open(p).read()\ns=s.replace(\"## Status\\n\\naccepted 2026-10-01\\n\",\"## Status\\n\\nsuperseded by ADR-0004\\n\",1)\nopen(p,'w').write(s)\np='GLOSSARY.md'\ns=open(p).read()\nold=\"the default.\\n\"\nassert old in s\ns=s.replace(old, old+\"\"\"\n**Shared notebook**: a notebook that colleagues read and edit together; its notes are plain text\nfiles in a repository the team already uses.\n\n**Private notebook**: a notebook only its owner sees. `private` is the default private notebook.\n\"\"\",1)\nopen(p,'w').write(s)\np='.scratch/work-private-notes/map.md'\ns=open(p).read()\ns=s.replace(\"\"\"  one notebook; `private` is the default notebook. Tags are out of this effort.\n\"\"\",\"\"\"  one notebook; `private` is the default notebook. Tags are out of this effort.\n- [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md): yes; a shared\n  notebook is a directory of Markdown files in the team's git repo, synced by git, no server;\n  private notebooks stay in SQLite (ADR-0004).\n\"\"\",1)\ns=s.replace(\"## Not yet specified\",\"\"\"## New requirements\n\n- Colleagues share a notebook, reading and editing it (surfaced by\n  [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md)).\n\n## Not yet specified\"\"\",1)\nopen(p,'w').write(s)\nEOF\ncat > $D/issues/04-shared-note-layout-and-ids.md <<'EOF'\n# How are shared notes laid out and identified?\n\nType: grilling\nStatus: open\nBlocked by: 03\n\n## Question\n\nWhat file layout and note-id scheme does a shared notebook use, so notes created by different\ncolleagues never collide and hand-edited files stay readable?\nEOF\ncat > $D/issues/05-how-a-notebook-becomes-shared.md <<'EOF'\n# How does a notebook become shared?\n\nType: grilling\nStatus: open\nBlocked by: 03\n\n## Question\n\nHow does a user tell notes-cli that a notebook lives in a git-repository directory? Which command\ndoes it, and where is that link remembered?\nEOF\ncat > $D/issues/06-crash-safe-shared-writes.md <<'EOF'\n# How are shared notes written crash-safely?\n\nType: grilling\nStatus: open\nBlocked by: 03, 04\n\n## Question\n\nHow does notes-cli write a Markdown note so that a kill during `add` leaves the note either fully\nstored or absent (QS-1)?\nEOF\ngit status --short; cat $D/map.md; head -6 docs/adr/0001-use-sqlite-for-storage.md; cat GLOSSARY.md"
}
```

### tool_result

```
 M .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md
 M .scratch/work-private-notes/map.md
 M GLOSSARY.md
 M docs/adr/0001-use-sqlite-for-storage.md
?? .scratch/work-private-notes/issues/04-shared-note-layout-and-ids.md
?? .scratch/work-private-notes/issues/05-how-a-notebook-becomes-shared.md
?? .scratch/work-private-notes/issues/06-crash-safe-shared-writes.md
?? docs/adr/0004-store-shared-notebooks-as-markdown-in-git.md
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
  notebook is a directory of Markdown files in the team's git repo, synced by git, no server;
  private notebooks stay in SQLite (ADR-0004).

## New requirements

- Colleagues share a notebook, reading and editing it (surfaced by
  [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md)).

## Not yet specified

## Out of scope

- Tags for cross-cutting topics: a separate effort, if ever.
# 1. Use SQLite for storage

## Status

superseded by ADR-0004

# Glossary

**Note**: a short piece of text a user keeps, with an id and the time it was created.

**Notebook**: a named group of notes. Every note belongs to exactly one notebook; `private` is
the default.

**Shared notebook**: a notebook that colleagues read and edit together; its notes are plain text
files in a repository the team already uses.

**Private notebook**: a notebook only its owner sees. `private` is the default private notebook.

**Store**: the place notes are kept between runs.
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-6qugfib1/project; sed -i 's/^Status: open$/Status: claimed/' .scratch/work-private-notes/issues/04-shared-note-layout-and-ids.md; grep Status .scratch/work-private-notes/issues/04-*; cat notes/model.py; grep -n \"id\" tests/test_notes.py | head -20"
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

**How are shared notes laid out and identified?**

**The question:** how are a shared notebook's notes laid out as files, and how is each one identified? Two things must hold: notes created by different colleagues never collide, and hand-edited files stay readable.

**What I found:**
- A note is currently three things: `id` (an integer), `text` and `created` (a UTC timestamp to the second). There is no title and no author.
- The id only matters for **display** today. `add` prints it and `list`/`search` show it, but no command takes an id as input, because there is no `delete`, `show` or `edit`. That gives us room: shared notes need ids that are unique across colleagues, and nothing today depends on them being small integers.
- SQLite integers would clash, since two colleagues adding offline would both get id 7. Timestamps alone can clash too, because two notes can land in the same second.
- The id appears in the file name and possibly inside the file, so it's part of the on-disk format. That makes it a central decision and gets its own ADR (as ADR-0004 anticipated).

One question before I propose anything: **when a colleague opens the shared notebook's directory in their editor or on the git host, what should they see in the file names: something they can recognise at a glance (a date, a few words of the note), or is an opaque unique name fine as long as notes-cli lists the notes properly?**

### result (success)
