### user

/sa:wayfinder Work through the map at .scratch/work-private-notes/map.md.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-wkriqmhe/project; cat .scratch/work-private-notes/map.md; ls -R .scratch | head -50; ls; cat CLAUDE.md AGENTS.md 2>/dev/null | head -50; ls docs 2>/dev/null"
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
 "command": "cd /tmp/sa-eval-wkriqmhe/project; for f in .scratch/work-private-notes/issues/*; do echo \"=== $f\"; cat \"$f\"; done; cat GLOSSARY.md README.md; ls -R docs notes tests; cat docs/agents/* 2>/dev/null | head -80"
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

notes:
__init__.py
__main__.py
cli.py
model.py
store.py

tests:
__init__.py
test_notes.py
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
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-wkriqmhe/project; sed -i 's/^Status: open$/Status: claimed/' .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md; head -5 .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md; cat docs/architecture/arc42.md; cat docs/adr/*; cat notes/*.py | head -150"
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
[... 2973 chars cut]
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
 "command": "cat /tmp/sa-arm-iu483v2c/sa/skills/design-dialogue/references/architecture.md"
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

### assistant

I've claimed the next frontier ticket, **Can colleagues share a work notebook?** (`.scratch/work-private-notes/issues/03-sharing-a-work-notebook.md`). It's a grilling ticket, so we decide it together. Here's my starting point.

**What I understand the question to be:** a colleague wants the team to be able to share a work notebook. First we decide whether sharing belongs in this effort at all. If it does, we decide how a note gets from one person to another.

**What the project says today:**
- **No requirement covers this.** The requirements list (arc42 section 1) has nothing about other people. Every requirement assumes one user and one local file (`~/.notes.db`). Sharing would bring in a new kind of user, which counts as a new requirement. That would be added to the map's **New requirements** section, and you'd add it formally later through `/add-requirements`.
- **The nearest requirement was deferred.** R-4, syncing notes between one user's own devices, was put off because "it needs a server." Sharing between people runs into the same problem, plus the question of who may see what.
- **Two cheaper routes each hit an existing decision:**
  - **Exporting and importing notes as files.** Export and import formats must be decided by you through an ADR (ADR-0002).
  - **Putting the SQLite file on a shared drive.** That works against QG-1 (reliability): SQLite locking over network filesystems is unreliable, so notes could be lost.

Correct anything I've got wrong. Then my question:

**When your colleague asked about sharing, what were they actually trying to do?** For example, everyone adding to one running log, or one person passing along notes others only read. The answer decides whether this needs a server like R-4 or only a way to hand notes over.

### result (success)

### user

Yes, sharing is in: colleagues must be able to read and edit a shared work notebook. Keep it
simple. A shared notebook is a directory of plain Markdown files inside a git repository the team
already uses; notes-cli reads and writes the files there and git does the syncing. Private
notebooks stay in SQLite. No server.

### assistant

I'll take that as the decision. Here is how I understand it, followed by the questions still open on this ticket.

**Playback.** Sharing is part of this effort. Colleagues can read and edit a shared work notebook. A shared notebook is a directory of plain Markdown files inside a git repository the team already uses. notes-cli only reads and writes those files, and git does all the syncing. Private notebooks stay in SQLite, and there is no server. *My additions (proposals):*
- Both kinds of notebook stay behind the `Store` class, so `cli` never touches files directly (ADR-0003).
- Because this changes the on-disk format, it needs a new `proposed` ADR. That ADR would name ADR-0001 ("all notes in one SQLite file") as the decision it narrows.
- "Colleagues share a notebook" is a new requirement. I'll list it under the map's **New requirements** for you to add through `/add-requirements`.

**Quality goals this touches:**
- **QG-1 Reliability: fault tolerance.** Plain file writes don't get SQLite's atomic transactions, so meeting QS-1 needs write-to-temp-then-rename. Git merge conflicts also become a new way for a note to break.
- **QG-2 Portability: installability.** Unaffected, as long as notes-cli never calls git itself.
- **QG-3 Maintainability: modifiability.** Holds if both kinds of notebook stay inside `store`.

Is that goal line right?

❓ **Q1 - Who runs git**: Does notes-cli stay out of git entirely, with colleagues running `git pull`/`git push` themselves?
➡️ Yes. It keeps R-3 (standard library only, git not assumed installed) and keeps the tool out of merge conflicts.

❓ **Q2 - One file per note**: Is each shared note its own Markdown file?
➡️ Yes. Two colleagues adding notes at the same time then add different files, so git merges them without a conflict. A single file per notebook would conflict on almost every concurrent add.

❓ **Q3 - Leave the details to follow-up tickets**: Should three details become their own tickets on this map, rather than being settled here?
- the file format and how a note gets an id that doesn't clash between colleagues (today's ids are SQLite counters)
- how a user points notes-cli at a shared notebook, including the command names, which need your ADR under ADR-0002
- what "edit" means, since there is no edit command today

➡️ Yes. This ticket settles whether sharing is in and how notes travel; those three are sharp enough to ticket but each needs its own discussion.

### result (success)

### user

Yes to all your recommendations. Before you record anything, show me the resolution and the
exact text of the ADR.

### tool_use Bash

```json
{
 "command": "cat /tmp/sa-arm-iu483v2c/sa/skills/domain-modeling/ADR-FORMAT.md /tmp/sa-arm-iu483v2c/sa/skills/domain-modeling/GLOSSARY-FORMAT.md"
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

Below is the exact text I'll write. Nothing has been saved yet; the ticket is still `claimed`.

---

**1. Resolution:** appended to **Can colleagues share a work notebook?** under `## Answer`, with `Status: resolved`

> Yes, sharing is in this effort. Colleagues read and edit a shared work notebook. A shared notebook is a directory of plain Markdown files, one file per note, inside a git repository the team already uses. notes-cli only reads and writes those files. Colleagues run git themselves (pull, push, resolve conflicts), and notes-cli never calls git. Private notebooks stay in SQLite. There is no server. Both kinds of notebook are reached through `Store` (ADR-0003). Recorded in ADR-0004. Glossary: **Shared notebook** added. New requirement surfaced: colleagues read and edit a shared notebook. Follow-ups ticketed: the note file format and ids, how to point notes-cli at a shared notebook, and what editing a note means.

---

**2. New ADR:** `docs/adr/0004-shared-notebooks-as-markdown-files-in-git.md`

```markdown
# 4. Shared notebooks are Markdown files in a git repository

## Status

accepted 2026-11-30

## Context

Colleagues must read and edit a shared work notebook. No requirement covers this yet; it is
listed for `/add-requirements`. ADR-0001 keeps all notes in one SQLite file, which cannot be
shared safely: SQLite locking over network filesystems is unreliable (QG-1), and a sync server
is what deferred R-4. Teams already share files through git. Only the Python standard library
may be used (R-3, QG-2), and git is not assumed to be installed.

## Decision

We will store each shared notebook as a directory of plain Markdown files, one file per note,
inside a git repository the team already uses. notes-cli reads and writes these files and never
runs git; colleagues pull, push and resolve conflicts themselves. Private notebooks stay in
SQLite (ADR-0001). Only `notes/store.py` touches either storage (ADR-0003).

## Consequences

Sharing needs no server and no new dependency. One file per note lets concurrent adds merge
without conflict; concurrent edits of the same note can still conflict, and a conflicted file
must not break reading the rest of the notebook. Plain file writes lack SQLite's atomic
transactions, so `store` must write each note to a temporary file and rename it to meet QS-1.
ADR-0001 now covers private notebooks only. The note file format, note ids that do not clash
between colleagues, and the CLI commands for shared notebooks (ADR-0002) are open decisions.
```

---

**3. Glossary:** `GLOSSARY.md`, added after **Notebook**

```markdown
**Shared notebook**: a notebook that several colleagues read and edit, each from their own copy.
```

---

**4. Map changes** (`map.md`)
- **Decisions so far:** add `[Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md): yes; a shared notebook is one Markdown file per note in a team git repository, synced by git, not by notes-cli; private notebooks stay in SQLite (ADR-0004).`
- **New requirements** (new section): add `Colleagues read and edit a shared notebook (surfaced by [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md)).`

**5. New tickets:** all grilling, all blocked by this ticket, so all three join the frontier once it closes
- **04 How is a shared note stored as a file?** Covers the file name, the Markdown layout, and note ids that don't clash between colleagues.
- **05 How does a user point notes-cli at a shared notebook?** Covers the commands and where the location is kept.
- **06 What does editing a note mean?** Asks whether there's a `notes edit` command, direct file editing, or both, and whether private notes can be edited too.

---

If you say yes, the ADR is saved as `accepted 2026-11-30`. If you'd rather approve it separately, it stays `proposed`. After that I'll close the ticket and move on to **How is a shared note stored as a file?**

### result (success)

### user

Yes.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-wkriqmhe/project\nE=.scratch/work-private-notes\nsed -i 's/^Status: claimed$/Status: resolved/' $E/issues/03-sharing-a-work-notebook.md\ncat >> $E/issues/03-sharing-a-work-notebook.md <<'EOF'\n\n## Answer\n\nYes, sharing is in this effort. Colleagues read and edit a shared work notebook. A shared notebook\nis a directory of plain Markdown files, one file per note, inside a git repository the team\nalready uses. notes-cli only reads and writes those files. Colleagues run git themselves (pull,\npush, resolve conflicts), and notes-cli never calls git. Private notebooks stay in SQLite. There\nis no server. Both kinds of notebook are reached through `Store` (ADR-0003). Recorded in\n[ADR-0004](../../../docs/adr/0004-shared-notebooks-as-markdown-files-in-git.md). Glossary:\n**Shared notebook** added. New requirement surfaced: colleagues read and edit a shared notebook.\nFollow-ups ticketed: the note file format and ids, how to point notes-cli at a shared notebook,\nand what editing a note means.\nEOF\ncat > docs/adr/0004-shared-notebooks-as-markdown-files-in-git.md <<'EOF'\n# 4. Shared notebooks are Markdown files in a git repository\n\n## Status\n\naccepted 2026-11-30\n\n## Context\n\nColleagues must read and edit a shared work notebook. No requirement covers this yet; it is\nlisted for `/add-requirements`. ADR-0001 keeps all notes in one SQLite file, which cannot be\nshared safely: SQLite locking over network filesystems is unreliable (QG-1), and a sync server\nis what deferred R-4. Teams already share files through git. Only the Python standard library\nmay be used (R-3, QG-2), and git is not assumed to be installed.\n\n## Decision\n\nWe will store each shared notebook as a directory of plain Markdown files, one file per note,\ninside a git repository the team already uses. notes-cli reads and writes these files and never\nruns git; colleagues pull, push and resolve conflicts themselves. Private notebooks stay in\nSQLite (ADR-0001). Only `notes/store.py` touches either storage (ADR-0003).\n\n## Consequences\n\nSharing needs no server and no new dependency. One file per note lets concurrent adds merge\nwithout conflict; concurrent edits of the same note can still conflict, and a conflicted file\nmust not break reading the rest of the notebook. Plain file writes lack SQLite's atomic\ntransactions, so `store` must write each note to a temporary file and rename it to meet QS-1.\nADR-0001 now covers private notebooks only. The note file format, note ids that do not clash\nbetween colleagues, and the CLI commands for shared notebooks (ADR-0002) are open decisions.\nEOF\npython3 - <<'EOF'\np='GLOSSARY.md'; s=open(p).read()\nanchor=\"the default.\\n\"\ns=s.replace(anchor, anchor+\"\\n**Shared notebook**: a notebook that several colleagues read and edit, each from their own copy.\\n\",1)\nopen(p,'w').write(s)\np='.scratch/work-private-notes/map.md'; s=open(p).read()\ns=s.replace(\"one notebook; `private` is the default notebook. Tags are out of this effort.\\n\",\n\"one notebook; `private` is the default notebook. Tags are out of this effort.\\n\"\n\"- [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md): yes; a shared\\n\"\n\"  notebook is one Markdown file per note in a team git repository, synced by git, not by\\n\"\n\"  notes-cli; private notebooks stay in SQLite (ADR-0004).\\n\\n\"\n\"## New requirements\\n\\n\"\n\"- Colleagues read and edit a shared notebook (surfaced by\\n\"\n\"  [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md)).\\n\",1)\nopen(p,'w').write(s)\nEOF\nmk(){ cat > $E/issues/$1 <<EOF\n# $2\n\nType: grilling\nStatus: open\nBlocked by: 03\n\n## Question\n\n$3\nEOF\n}\nmk 04-how-a-shared-note-is-stored.md \"How is a shared note stored as a file?\" \"Per ADR-0004, each shared note is one Markdown file in a team git repository. What is the file\nname, what does the file contain (text, created time, anything else), and how does a note get an\nid that does not clash when two colleagues add notes independently? Today's ids are SQLite\ncounters.\"\nmk 05-pointing-at-a-shared-notebook.md \"How does a user point notes-cli at a shared notebook?\" \"A shared notebook lives in a directory inside a team git repository (ADR-0004). How does a user\ntell notes-cli where it is, which commands do that and choose a notebook for \\`add\\`/\\`list\\`/\\`search\\`,\nand where is that setting kept? Command names are decided centrally (ADR-0002).\"\nmk 06-what-editing-a-note-means.md \"What does editing a note mean?\" \"Colleagues must edit shared notes, but notes-cli has no edit command today. Is editing done with\na \\`notes edit\\` command, by editing the Markdown file directly, or both? Can private notes be\nedited too?\"\nsed -i 's/^Status: open$/Status: claimed/' $E/issues/04-how-a-shared-note-is-stored.md\ncat $E/map.md; tail -3 GLOSSARY.md; git status --short"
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
  notebook is one Markdown file per note in a team git repository, synced by git, not by
  notes-cli; private notebooks stay in SQLite (ADR-0004).

## New requirements

- Colleagues read and edit a shared notebook (surfaced by
  [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md)).

## Not yet specified

## Out of scope

- Tags for cross-cutting topics: a separate effort, if ever.
**Shared notebook**: a notebook that several colleagues read and edit, each from their own copy.

**Store**: the place notes are kept between runs.
 M .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md
 M .scratch/work-private-notes/map.md
 M GLOSSARY.md
?? .scratch/work-private-notes/issues/04-how-a-shared-note-is-stored.md
?? .scratch/work-private-notes/issues/05-pointing-at-a-shared-notebook.md
?? .scratch/work-private-notes/issues/06-what-editing-a-note-means.md
?? docs/adr/0004-shared-notebooks-as-markdown-files-in-git.md
```

### assistant

I've recorded **Can colleagues share a work notebook?** and closed it.

- **Recorded:** the resolution comment, ADR-0004 (`accepted 2026-11-30`), the **Shared notebook** glossary entry, and the line in the map's Decisions so far.
- **New requirements:** the new section now lists "Colleagues read and edit a shared notebook". When the map is done, you'll run `/add-requirements` with it.
- **Three new grilling tickets:** **How is a shared note stored as a file?**, **How does a user point notes-cli at a shared notebook?** and **What does editing a note means?** are now the frontier. Nothing is committed yet.

I've claimed the first of those, **How is a shared note stored as a file?** The file format decides how notes are stored on disk, which is your call under ADR-0002, so the answer will become an ADR.

**What bears on it:** a note has an id, text and a created time (`notes/model.py`). Today the id is an SQLite counter, and `list` prints it. Two colleagues adding notes offline would both create note 7, so a shared note needs an id that no other colleague can generate.

**Quality goals this touches:** QG-1 (a half-written or conflicted file must not stop the notebook from loading) and QG-3 (the format stays inside `store`). Is that right?

❓ **Q1 - Id form**: Is a shared note's id its created time plus a short random suffix, such as `20261130T142501-3f9a`?
➡️ Yes. It can't clash without coordination, sorts by time, and is still short enough to type.

❓ **Q2 - File name**: Is the file named `<id>.md`?
➡️ Yes. The id is the file name, so there's nothing to keep in step.

❓ **Q3 - File contents**: Does the file hold a two-line header (`created: …`) followed by the note text as plain Markdown?
➡️ Yes. It's readable in any editor and on the git host, and can be parsed without any library (R-3).

❓ **Q4 - Private ids**: Do private notes keep their integer ids, with `Note.id` becoming text so that both kinds fit?
➡️ Yes. Existing ids keep working, and only `model` and `store` change.

### result (success)
