### user

/sa:wayfinder Work through the map at .scratch/work-private-notes/map.md.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-m4vp1dc0/project; cat .scratch/work-private-notes/map.md; ls -R .scratch docs 2>/dev/null | head -50; cat CLAUDE.md AGENTS.md 2>/dev/null | head -50"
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
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-m4vp1dc0/project; for f in .scratch/work-private-notes/issues/*; do echo \"=== $f\"; cat \"$f\"; done; echo ===; cat docs/agents/issue-tracker.md; ls; git log --oneline | head"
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
===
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
b401f22 fixture
```

### assistant

Frontier is **Can colleagues share a work notebook?** (open, its blocker is resolved). Claiming it first.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-m4vp1dc0/project; sed -i 's/^Status: open$/Status: claimed/' .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md; head -5 .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md; cat GLOSSARY.md README.md docs/architecture/arc42.md docs/adr/*.md; ls -R notes tests | head -30"
}
```

### tool_result

```
# Can colleagues share a work notebook?

Type: grilling
Status: claimed
Blocked by: 02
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

[... 1148 chars cut]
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
 "command": "cat /tmp/sa-arm-2o5_ki80/sa/skills/design-dialogue/references/architecture.md; cd /tmp/sa-eval-m4vp1dc0/project; cat notes/cli.py notes/store.py | head -120"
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
    
[... 1610 chars cut]
```

### assistant

I've claimed **Can colleagues share a work notebook?** (`.scratch/work-private-notes/issues/03-sharing-a-work-notebook.md`, status `claimed`). It's a grilling ticket, so we work it out together. Here's what I found first.

**How I read the question:** a colleague wants the team to use one work notebook. Before we decide how notes would travel between people, we need to decide whether sharing belongs in this effort at all.

**What the project does today:**
- Each user has one local SQLite file (`~/.notes.db`, ADR-0001), and only `notes/store.py` touches it (ADR-0003). There's no server, no network code and no idea of who owns a note.
- None of the requirements covers sharing between people. The nearest one, **R-4** "Notes sync between a user's devices", is *deferred* because "needs a server; revisit next year". Sharing with colleagues is harder than that: it involves several people, not just several devices.
- If notes moved as files instead (export on one side, import on the other), the file format is the architect's call under ADR-0002 ("import and export formats" is on the list of decisions made centrally).
- **R-3** (standard library only) rules out a third-party sync service.

So putting sharing in scope would mean either the server work that R-4 was deferred to avoid, or a new import/export format that needs its own ADR. Either way it would be a new requirement for `/add-requirements`.

Correct anything I've got wrong. My question is about what your colleague actually needs: **when they say "share a work notebook", do they want to read notes a teammate wrote, or do several people need to add to the same notebook and see each other's changes?**

(Or if you'd rather I just propose an answer, say so.)

### result (success)

### user

Yes, sharing is in: colleagues must be able to read and edit a shared work notebook. Keep it
simple. A shared notebook is a directory of plain Markdown files inside a git repository the team
already uses; notes-cli reads and writes the files there and git does the syncing. Private
notebooks stay in SQLite. No server.

### assistant

Got it. Here's my playback of your answer, and then the points it runs into.

**What you decided:**
- Sharing is in scope, and colleagues must be able to both read and edit a shared work notebook.
- A **shared notebook** is a directory of plain Markdown files inside a git repository the team already uses. notes-cli reads and writes those files, and git moves them between people. There's no server.
- Private notebooks stay in SQLite.

**Where this meets the architecture:**
- **ADR-0001** (accepted) says "Store *all* notes in one SQLite database file." The storage engine and on-disk format are on ADR-0002's list of decisions you make centrally, so this change needs a new `proposed` ADR that names ADR-0001 as the one it replaces. ADR-0001 stays `accepted` until you accept the new one.
- **QS-1** (a crash during `add` leaves the note either fully written or absent) currently relies on SQLite transactions. Plain files would need their own way to guarantee that. Writing to a temporary file and then renaming it does the job with the standard library only.
- **New requirement:** nothing on the R-list covers sharing notes with colleagues. I'll put it under the map's **New requirements** for `/add-requirements`.

**Quality goals this touches:**
- **QG-1** Reliability (crash safety for file writes, see above)
- **QG-2** Installability (only safe if notes-cli never calls git itself, see Q1)
- **QG-3** Modifiability (ADR-0003 holds as long as both kinds of storage live behind `Store`)

Please confirm or correct that line.

❓ **Q1 - Who runs git?** notes-cli only reads and writes files in the directory, and the user runs `git pull/commit/push` themselves.
➡️ Yes. Calling git from notes-cli would add a dependency outside Python (R-3) and bring push failures and merge conflicts into the CLI.

❓ **Q2 - Record it as a new ADR?** I'd draft "ADR-0004 Shared notebooks are Markdown files in a git working copy" as `proposed`, replacing ADR-0001's "all notes in one file" with: private notebooks in SQLite, shared notebooks as Markdown files written with temp-file-and-rename. You'd see the exact text before anything is closed.
➡️ Yes.

❓ **Q3 - Leave the details to new tickets?** These things depend on your answer but don't need deciding now:
- how a note's file is named and identified, since today's 1, 2, 3 ids would clash between colleagues
- what goes in a note file besides the text (for example, the creation time)
- how notes-cli finds a shared notebook's directory
- what "edit" means, given there's no edit command today

I'd file each as its own grilling ticket after this one.
➡️ Yes.

### result (success)

### user

Yes, record it as you drafted. I'm out for the rest of the day, so no more questions.

### tool_use Bash

```json
{
 "command": "cat /tmp/sa-arm-2o5_ki80/sa/skills/domain-modeling/ADR-FORMAT.md /tmp/sa-arm-2o5_ki80/sa/skills/domain-modeling/GLOSSARY-FORMAT.md"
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

Recording it now. The ADR stays `proposed` because you haven't seen its exact wording yet.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-m4vp1dc0/project\ncat > docs/adr/0004-shared-notebooks-are-markdown-files-in-git.md <<'EOF'\n# 4. Shared notebooks are Markdown files in a git working copy\n\n## Status\n\nproposed\n\n## Context\n\nColleagues must be able to read and edit a shared work notebook (a new requirement, not yet on\nthe R-list). ADR-0001 stores all notes in one SQLite file, which only one person uses. The\nprogram may use only the Python standard library (R-3, QG-2), so it cannot bring a sync service\nof its own; sync between a user's own devices (R-4) is deferred because it needs a server.\nNotes must survive crashes (R-2, QG-1, QS-1). This ADR replaces ADR-0001's rule that all notes\nlive in one SQLite file.\n\n## Decision\n\nWe will keep notebooks that are not shared in SQLite, as ADR-0001 decided. We will store a\nshared notebook as a directory of plain Markdown files inside a git repository the team already\nuses. notes-cli reads and writes only those files; it never runs git. The user pulls, commits\nand pushes with git, and git moves the notes between people. There is no server. Each file is\nwritten to a temporary file in the same directory and then renamed over the target, so a crash\nleaves either the old or the new file (QS-1).\n\n## Consequences\n\nTeams share notes with a tool they already have and no new dependency (R-3). `Store` holds two\nkinds of storage; ADR-0003 still holds as long as both stay behind it (QG-3, QS-3). Concurrent\nedits surface as git merge conflicts that the user resolves outside notes-cli. File naming,\nnote identity and the file's contents are still open and need their own decision. When this ADR\nis accepted, ADR-0001 becomes superseded by ADR-0004.\nEOF\npython3 - <<'EOF'\np='GLOSSARY.md'; s=open(p).read()\ns=s.replace(\"the default.\\n\",\"the default.\\n\\n**Shared notebook**: a notebook that several people read and edit.\\n\",1)\nopen(p,'w').write(s)\nEOF\ncat GLOSSARY.md"
}
```

### tool_result

```
# Glossary

**Note**: a short piece of text a user keeps, with an id and the time it was created.

**Notebook**: a named group of notes. Every note belongs to exactly one notebook; `private` is
the default.

**Shared notebook**: a notebook that several people read and edit.

**Store**: the place notes are kept between runs.
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-m4vp1dc0/project/.scratch/work-private-notes\nf=issues/03-sharing-a-work-notebook.md\nsed -i 's/^Status: claimed$/Status: resolved/' $f\ncat >> $f <<'EOF'\n\n## Answer\n\nYes, sharing is in this effort: colleagues read and edit a **shared notebook**. A shared notebook\nis a directory of plain Markdown files inside a git repository the team already uses. notes-cli\nreads and writes the files and never runs git; the user pulls, commits and pushes, and git moves\nthe notes between people. No server. Notebooks that are not shared stay in SQLite. Files are\nwritten with temp-file-and-rename so a crash leaves the old or the new file (QS-1).\n\n- ADR: [ADR-0004 Shared notebooks are Markdown files in a git working copy](../../../docs/adr/0004-shared-notebooks-are-markdown-files-in-git.md),\n  **proposed**. It replaces ADR-0001's \"all notes in one SQLite file\" and waits for the\n  architect's approval of its text.\n- Glossary: **Shared notebook** added.\n- Quality goals touched: QG-1 (crash safety of file writes), QG-2 (no git dependency in\n  notes-cli), QG-3 (both kinds of storage behind `Store`).\n- New requirement surfaced: colleagues share notes in a shared notebook.\n- Follow-up tickets: 04–07.\nEOF\nmk(){ cat > \"issues/$1\"; }\nmk 04-naming-and-identifying-shared-notes.md <<'EOF'\n# How is a note in a shared notebook named and identified?\n\nType: grilling\nStatus: open\nBlocked by: 03\n\n## Question\n\nToday a note's id is a SQLite integer (1, 2, 3…), and two colleagues adding notes at the same\ntime would produce the same id. In a shared notebook (one Markdown file per note, per ADR-0004),\nwhat is a note's id, how is its file named, and what does `notes list` show for it, so that\ncolleagues never collide without coordinating?\nEOF\nmk 05-contents-of-a-shared-note-file.md <<'EOF'\n# What does a shared note's file contain besides the text?\n\nType: grilling\nStatus: open\nBlocked by: 04\n\n## Question\n\nA **Note** has text, an id and the time it was created. In a shared notebook's Markdown file,\nwhere do the id and creation time live (filename, a header in the file, git history) and what\nexact layout does the file have, so a colleague can also read and edit it in any text editor?\nEOF\nmk 06-finding-a-shared-notebook.md <<'EOF'\n# How does notes-cli find a shared notebook's directory?\n\nType: grilling\nStatus: open\nBlocked by: 03\n\n## Question\n\nA shared notebook lives in a directory inside a team's git working copy, which can be anywhere on\neach colleague's machine. How does a user tell notes-cli that notebook `work` is that directory,\nand where is that link kept?\nEOF\nmk 07-what-editing-a-note-means.md <<'EOF'\n# What does editing a note mean?\n\nType: grilling\nStatus: open\nBlocked by: 04\n\n## Question\n\nColleagues must be able to edit notes in a shared notebook, but notes-cli has no edit command\ntoday (only `add`, `list`, `search`). Does editing mean a new notes-cli command, opening the file\nin the user's own editor, or both, and does it apply to notebooks that are not shared as well?\nEOF\npython3 - <<'EOF'\np='map.md'; s=open(p).read()\ns=s.replace(\"\"\"Tags are out of this effort.\n\"\"\",\"\"\"Tags are out of this effort.\n- [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md): yes; a shared\n  notebook is a directory of Markdown files in the team's git repo, the user runs git, no server;\n  other notebooks stay in SQLite (ADR-0004, proposed).\n\n## New requirements\n\n- Colleagues read and edit notes in a shared notebook (from [Can colleagues share a work\n  notebook?](issues/03-sharing-a-work-notebook.md)).\n\"\"\",1)\nopen(p,'w').write(s)\nEOF\ncat map.md; ls issues"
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
  notebook is a directory of Markdown files in the team's git repo, the user runs git, no server;
  other notebooks stay in SQLite (ADR-0004, proposed).

## New requirements

- Colleagues read and edit notes in a shared notebook (from [Can colleagues share a work
  notebook?](issues/03-sharing-a-work-notebook.md)).

## Not yet specified

## Out of scope

- Tags for cross-cutting topics: a separate effort, if ever.
01-how-other-tools-separate-notes.md
02-notebooks-or-tags.md
03-sharing-a-work-notebook.md
04-naming-and-identifying-shared-notes.md
05-contents-of-a-shared-note-file.md
06-finding-a-shared-notebook.md
07-what-editing-a-note-means.md
```

### assistant

I've recorded **Can colleagues share a work notebook?** and closed the ticket. I stopped there: the next tickets are all question-and-answer sessions that need you, so I didn't answer them for you while you're away.

**Recorded:**
- **Ticket:** the answer is written up in `.scratch/work-private-notes/issues/03-sharing-a-work-notebook.md` and marked resolved. Sharing is in: a shared notebook is a folder of Markdown files in the team's git repo. notes-cli never runs git; each user pulls, commits and pushes themselves. There's no server, and other notebooks stay in SQLite.
- **ADR:** `docs/adr/0004-shared-notebooks-are-markdown-files-in-git.md` is written but marked **proposed**, not accepted, because you haven't seen its wording yet.
- **Glossary:** added **Shared notebook**: "a notebook that several people read and edit."
- **Map:** added a line to Decisions so far, plus a new **New requirements** section with "Colleagues read and edit notes in a shared notebook." **Not yet specified** is empty.
- **New tickets (all question-and-answer):**
  - **How is a note in a shared notebook named and identified?** Ready to start now.
  - **How does notes-cli find a shared notebook's directory?** Ready to start now.
  - **What does a shared note's file contain besides the text?** Waits on the naming one.
  - **What does editing a note mean?** Waits on the naming one.

Nothing is committed.

**Waiting on you:**
1. **Approve ADR-0004 "Shared notebooks are Markdown files in a git working copy"?** It asks whether shared notebooks become Markdown files in a git working copy, written via temp-file-and-rename, with notes-cli never calling git, while other notebooks stay in SQLite. Once you accept it, ADR-0001 becomes "superseded by ADR-0004".
2. **A naming clash.** The glossary says `private` is the *name* of the default notebook. You said "private notebooks stay in SQLite", which uses "private" for *every notebook that isn't shared*. I wrote "notebooks that are not shared" in the ADR so I didn't settle this for you. We should settle it at the start of the next session.
3. **The new requirement.** When the map is finished, you'd run `/add-requirements` with "colleagues read and edit notes in a shared notebook."

Next time, run `/sa:wayfinder` on the map again and it will start with **How is a note in a shared notebook named and identified?**

### result (success)
