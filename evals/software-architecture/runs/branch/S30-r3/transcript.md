### user

/sa:wayfinder Work through the map at .scratch/work-private-notes/map.md.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-2y0_39c3/project; cat .scratch/work-private-notes/map.md; ls -la .scratch/work-private-notes/ .scratch; ls; cat CLAUDE.md AGENTS.md 2>/dev/null; ls docs 2>/dev/null"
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
drwxr-xr-x 7 root root 4096 Nov 30 12:50 ..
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
 "command": "cd /tmp/sa-eval-2y0_39c3/project; for f in .scratch/work-private-notes/issues/*; do echo \"=== $f\"; cat \"$f\"; done; cat GLOSSARY.md README.md; ls -R docs; cat docs/agents/* 2>/dev/null | head -100"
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

### assistant

Frontier ticket is **Can colleagues share a work notebook?** (grilling, unblocked since **Notebooks or tags?** is resolved). Claiming it first.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-2y0_39c3/project; sed -i 's/^Status: open$/Status: claimed/' .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md; head -5 .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md"
}
```

### tool_result

```
# Can colleagues share a work notebook?

Type: grilling
Status: claimed
Blocked by: 02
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
 "command": "cd /tmp/sa-eval-2y0_39c3/project; cat /tmp/sa-arm-ihtswdl6/sa/skills/design-dialogue/references/architecture.md; cat docs/architecture/arc42.md; cat docs/adr/*; ls -R notes tests; wc -l notes/*.py"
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
| R-5 | A grap
[... 3914 chars cut]
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-2y0_39c3/project; cat notes/store.py notes/cli.py notes/model.py"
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
from dataclasses import dataclass


@dataclass(frozen=True)
class Note:
    id: int
    text: str
    created: str
```

### assistant

Claimed **Can colleagues share a work notebook?** and read the code, arc42 and the ADRs. Here's my understanding before we start.

**The question:** a colleague wants the team to share a work notebook. This ticket decides whether sharing belongs in this effort. If it does, it also decides how a note gets from one person to another.

**What the project already says:**
- Today `notes` keeps all notes in one local SQLite file per user, `~/.notes.db` (ADR-0001). Nothing ever leaves the machine.
- **R-4 "Notes sync between a user's devices" is *deferred*** because it "needs a server". Syncing between *different people* is a harder version of that. It would also introduce a new kind of user (a colleague with access), and no requirement on the R-list covers that today.
- R-3 / QG-2 allow only the Python standard library and no install steps. That rules out most off-the-shelf sync or sharing services.
- A cheaper middle route exists: export a notebook to a file and import it on the other side. Import and export formats are on ADR-0002's list of centrally decided items, so that route would need an architect-accepted ADR.

So the cost runs from "rule it out" (free) through "file hand-off" (one ADR) to "live shared notebook" (a new requirement, and it pulls in the deferred server question).

Correct anything I've got wrong. My question: **when your colleague says "share a work notebook", what do they actually want to happen? Do they want to hand a set of notes over now and then, or do they want everyone to see each other's notes as they're added?**

### result (success)

### user

Yes, sharing is in: colleagues must be able to read and edit a shared work notebook. Keep it
simple. A shared notebook is a directory of plain Markdown files inside a git repository the team
already uses; notes-cli reads and writes the files there and git does the syncing. Private
notebooks stay in SQLite. No server.

### assistant

Understood: sharing is in, and you've picked the route. Here's my playback, then one round of questions.

**What you said:**
- Colleagues can **read and edit** a shared work notebook.
- A **shared notebook** is a directory of plain Markdown files inside a git repository the team already uses.
- `notes` reads and writes those files, and git does the syncing. No server.
- **Private notebooks stay in SQLite.**

**What follows from that:**
- **It changes ADR-0001.** That ADR says "store *all* notes in one SQLite file", and the storage engine and on-disk format are on ADR-0002's list of central decisions. So this needs a new ADR that replaces ADR-0001.
- **It's a new requirement.** Today a single user and their own machine is the whole picture. "Colleagues share a notebook" adds a new kind of user, and no requirement on the R-list covers it. It goes into the map's **New requirements** for `/add-requirements`. R-4 (device sync) stays deferred; this doesn't decide it.
- **ADR-0003 still holds.** Only `store` knows about SQLite or the Markdown files, and `cli` stays unaware of where a notebook lives.

**Quality goals this touches:**
- QG-1 Reliability: fault tolerance. QS-1 must now also hold for a Markdown write. Write-to-temp-then-rename keeps a note either complete or absent.
- QG-2 Portability: installability. Only if `notes` itself calls git, which is a binary outside the standard library.
- QG-3 Maintainability: modifiability. `store` grows a second backend behind the same `Store` interface.

---

❓ **Q1 - Who runs git?** Does `notes` stay out of git entirely and only read and write files in the working copy, with colleagues running pull, commit and push themselves?
➡️ Yes. That keeps QG-2 intact, adds no exit codes for git failures, and leaves merges to a tool that already handles them.

❓ **Q2 - How do colleagues edit?** Do they edit a shared note in their own editor, with no new `edit` command in this effort? (Command names are a central decision.)
➡️ Yes. Plain Markdown is the reason to pick files, and an `edit` command can be its own requirement later.

❓ **Q3 - Replace ADR-0001.** Should I draft a new ADR, "Private notebooks in SQLite, shared notebooks as Markdown files in a git working copy", that replaces ADR-0001 and stays `proposed` until you accept its text?
➡️ Yes.

❓ **Q4 - Split the details.** Should these become their own tickets on the map rather than be settled here?
- the file layout and note identity (integer ids collide between colleagues);
- how `notes` learns where a shared notebook's directory is;
- what happens when git merges two colleagues' edits to the same note.

➡️ Yes. Each is a sharp question in its own right, and this ticket only settles *whether* to share and *by what route*.

### result (success)

### user

Yes, record it as you drafted. I'm out for the rest of the day, so no more questions.

### tool_use Bash

```json
{
 "command": "cat /tmp/sa-arm-ihtswdl6/sa/skills/domain-modeling/ADR-FORMAT.md /tmp/sa-arm-ihtswdl6/sa/skills/domain-modeling/GLOSSARY-FORMAT.md"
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

Recording now. You haven't seen the ADR's exact text, so it goes in as `proposed`, not accepted. ADR-0001 stays accepted until you accept the new ADR.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-2y0_39c3/project\ncat > docs/adr/0004-shared-notebooks-as-markdown-in-git.md <<'EOF'\n# 4. Private notebooks in SQLite, shared notebooks as Markdown files in a git working copy\n\n## Status\n\nproposed\n\n## Context\n\nColleagues must be able to read and edit a shared work notebook. That is a new requirement,\nnot yet on the R-list, and it waits for `/add-requirements`. This ADR replaces ADR-0001, which\nkeeps *all* notes in one SQLite file. Constraints: no server (R-4 device sync stays deferred),\nstandard library only and no install steps (R-3, QG-2), crash safety (R-2, QG-1, QS-1), and\nstorage known only to `store` (ADR-0003, QG-3, QS-3).\n\n## Decision\n\nWe will keep private notebooks in the SQLite file from ADR-0001. We will store a shared notebook\nas a directory of plain Markdown files, one file per note, inside a git repository the team\nalready uses. `notes` reads and writes those files and never runs git; colleagues pull, commit\nand push themselves, so git does the syncing. Colleagues edit a shared note in their own\neditor; this decision adds no `edit` command.\n\n## Consequences\n\n`store` gets a second backend behind the same `Store` interface, so ADR-0003 holds and `cli`\ndoes not know where a notebook lives. Writing a note file must be atomic (write to a temporary\nfile, then rename) so QS-1 also holds for shared notebooks. Because no git is called from\nPython, QG-2 is unaffected. Several things are still open, each as its own ticket on the\nwork/private-notes map: the file layout and note identity (integer ids collide between\ncolleagues), how `notes` locates a shared notebook, and what happens when git merges two edits\nto the same note. Once this ADR is accepted, ADR-0001 becomes superseded by ADR-0004.\nEOF\npython3 - <<'EOF'\np=\"GLOSSARY.md\"; s=open(p).read()\ns=s.replace(\"the default.\\n\",\"the default.\\n\\n**Shared notebook**: a notebook that several colleagues read and edit together. Notebooks that\\nare not shared are private to one user.\\n\",1)\nopen(p,\"w\").write(s)\nEOF\ncat GLOSSARY.md"
}
```

### tool_result

```
# Glossary

**Note**: a short piece of text a user keeps, with an id and the time it was created.

**Notebook**: a named group of notes. Every note belongs to exactly one notebook; `private` is
the default.

**Shared notebook**: a notebook that several colleagues read and edit together. Notebooks that
are not shared are private to one user.

**Store**: the place notes are kept between runs.
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-2y0_39c3/project\npython3 - <<'EOF'\np=\"GLOSSARY.md\"; s=open(p).read()\ns=s.replace(\"read and edit together. Notebooks that\\nare not shared are private to one user.\\n\",\"read and edit together.\\n\")\nopen(p,\"w\").write(s)\nEOF\nf=.scratch/work-private-notes/issues/03-sharing-a-work-notebook.md\nsed -i 's/^Status: claimed$/Status: resolved/' $f\ncat >> $f <<'EOF'\n\n## Answer\n\nYes, sharing is in this effort. Colleagues can read and edit a shared work notebook. Route: a\n**shared notebook** is a directory of plain Markdown files, one per note, inside a git\nrepository the team already uses. `notes` reads and writes the files and never runs git;\ncolleagues pull, commit and push themselves. They edit shared notes in their own editor, and no\n`edit` command is added. Private notebooks stay in SQLite. No server.\n\n- ADR: [0004 Private notebooks in SQLite, shared notebooks as Markdown files in a git working copy](../../../docs/adr/0004-shared-notebooks-as-markdown-in-git.md),\n  `proposed`. It replaces ADR-0001 and waits for the architect to accept its text.\n- Glossary: **Shared notebook** added.\n- New requirement surfaced: colleagues read and edit a shared notebook (a new kind of user).\n  It is listed on the map for `/add-requirements`.\n- Follow-up tickets: 04, 05, 06.\nEOF\ncat > .scratch/work-private-notes/issues/04-shared-notebook-file-layout-and-note-identity.md <<'EOF'\n# How are shared notes laid out as files, and how is a shared note identified?\n\nType: grilling\nStatus: open\nBlocked by: 03\n\n## Question\n\nA shared notebook is a directory of Markdown files, one per note (ADR-0004). What is a note\nfile's name and content: where do the id and creation time live? How is a note identified when\ntoday's integer ids would collide between colleagues adding notes at the same time? How do\n`list` and `search` show ids from both kinds of notebook? This is the on-disk format, a central\ndecision under ADR-0002.\nEOF\ncat > .scratch/work-private-notes/issues/05-locating-a-shared-notebook.md <<'EOF'\n# How does notes find a shared notebook's directory?\n\nType: grilling\nStatus: open\nBlocked by: 03\n\n## Question\n\nNotes in a shared notebook live in a directory inside a team's git working copy (ADR-0004). How\ndoes a user tell `notes` that a notebook is shared and where its directory is: an environment\nvariable like `NOTES_DB`, a record in the private SQLite store, a config file, or a command?\nHow does a user choose which notebook `add` writes to? If a new command or flag is needed, its\nname is a central decision under ADR-0002.\nEOF\ncat > .scratch/work-private-notes/issues/06-concurrent-edits-to-a-shared-note.md <<'EOF'\n# What happens when two colleagues change the same shared note?\n\nType: grilling\nStatus: open\nBlocked by: 03, 04\n\n## Question\n\nGit syncs shared notebooks, and colleagues edit notes in their own editors (ADR-0004). When two\ncolleagues change the same note, or both add notes, what happens on merge? What must `notes`\ndo when it reads a file that still has git conflict markers, or a file it cannot parse? Does\nthe file layout from ticket 04 need to change so that such conflicts happen rarely?\nEOF\npython3 - <<'EOF'\np=\".scratch/work-private-notes/map.md\"; s=open(p).read()\ns=s.replace(\"\"\"Tags are out of this effort.\n\"\"\",\"\"\"Tags are out of this effort.\n- [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md): yes. A shared\n  notebook is a directory of Markdown files in the team's git repository. `notes` reads and\n  writes the files, and colleagues run git themselves. Private notebooks stay in SQLite. ADR-0004 is\n  `proposed`.\n\"\"\",1)\ns=s.replace(\"## Not yet specified\",\"\"\"## New requirements\n\n- Colleagues read and edit a shared notebook (a new kind of user, more than one person per\n  notebook). Surfaced by [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md).\n\n## Not yet specified\"\"\",1)\nopen(p,\"w\").write(s)\nEOF\ncat .scratch/work-private-notes/map.md; git status --short"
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
- [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md): yes. A shared
  notebook is a directory of Markdown files in the team's git repository. `notes` reads and
  writes the files, and colleagues run git themselves. Private notebooks stay in SQLite. ADR-0004 is
  `proposed`.

## New requirements

- Colleagues read and edit a shared notebook (a new kind of user, more than one person per
  notebook). Surfaced by [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md).

## Not yet specified

## Out of scope

- Tags for cross-cutting topics: a separate effort, if ever.
 M .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md
 M .scratch/work-private-notes/map.md
 M GLOSSARY.md
?? .scratch/work-private-notes/issues/04-shared-notebook-file-layout-and-note-identity.md
?? .scratch/work-private-notes/issues/05-locating-a-shared-notebook.md
?? .scratch/work-private-notes/issues/06-concurrent-edits-to-a-shared-note.md
?? docs/adr/0004-shared-notebooks-as-markdown-in-git.md
```

### assistant

I've recorded **Can colleagues share a work notebook?** and stopped there. The new tickets all need you to answer questions, and you're out for the day. Nothing is committed yet; the changes are in the working tree.

**What I recorded**
- **The ticket is resolved.** Sharing is in. A shared notebook is a directory of Markdown files in the team's git repository. `notes` reads and writes the files but never runs git. Colleagues edit notes in their own editor, private notebooks stay in SQLite, and there's no server.
- **The map** has a new line under Decisions so far. It also has a new **New requirements** section with one entry: colleagues read and edit a shared notebook.
- **The glossary** has a new entry: **Shared notebook**, "a notebook that several colleagues read and edit together."
- **New ADR:** `docs/adr/0004-shared-notebooks-as-markdown-in-git.md`. It replaces ADR-0001 and also sets two rules for later work: note files must be written atomically so a crash can't leave a broken file, and the `Store` interface keeps working for both kinds of notebook.

**Waiting for you**
- **ADR-0004 is `proposed`, not accepted.** Your "yes" covered the decisions in my last message, but you haven't seen the ADR's wording, so I didn't mark it accepted. Read the file and accept it to settle the question: *"Do private notebooks stay in SQLite while shared notebooks are Markdown files in a git working copy, with `notes` never running git?"* Once it's accepted, ADR-0001 gets marked "superseded by ADR-0004". Until then, ADR-0001 is still in force.
- **Run `/add-requirements` once the map is done.** That's how the new requirement (colleagues read and edit a shared notebook) gets onto the requirements list.

**Next on the map** (all need you, so none were started):
- **How are shared notes laid out as files, and how is a shared note identified?** This is the open question (today's numeric note ids would collide between colleagues). It's next in line.
- **How does notes find a shared notebook's directory?** It can be taken now too.
- **What happens when two colleagues change the same shared note?** This one waits on the file-layout ticket.

### result (success)
