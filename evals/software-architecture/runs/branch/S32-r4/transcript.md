### user

/sa:wayfinder Work through the map at .scratch/work-private-notes/map.md.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-hme8dwk3/project; cat .scratch/work-private-notes/map.md; ls -la .scratch/work-private-notes/ .scratch; ls; cat CLAUDE.md AGENTS.md 2>/dev/null; ls docs 2>/dev/null",
 "description": "Load the map and look around"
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
 "command": "cd /tmp/sa-eval-hme8dwk3/project; for f in .scratch/work-private-notes/issues/*; do echo \"=== $f\"; cat \"$f\"; done; ls -R docs; cat docs/agents/*; cat GLOSSARY.md; ls docs/adr",
 "description": "Read tickets, tracker doc, glossary"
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
0001-use-sqlite-for-storage.md
0002-record-architecture-decisions.md
0003-cli-reaches-storage-only-through-store.md
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-hme8dwk3/project; sed -i 's/^Status: open$/Status: claimed/' .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md; head -4 .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md; cat docs/architecture/arc42.md docs/adr/*.md README.md; ls notes tests",
 "description": "Claim ticket 03 and read architecture context"
}
```

### tool_result

```
# Can colleagues share a work notebook?

Type: grilling
Status: claimed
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

Work that depends on a decision on the l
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
 "command": "cat /tmp/sa-arm-xvadbv7r/sa/skills/design-dialogue/references/architecture.md; cat /tmp/sa-arm-xvadbv7r/sa/skills/domain-modeling/ADR-FORMAT.md",
 "description": "Read architecture reference and ADR format"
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

{The forces at play: the requirements and quality go
[... 1206 chars cut]
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-hme8dwk3/project; cat notes/store.py notes/cli.py | head -120",
 "description": "Read store and CLI code"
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
```

### assistant

I claimed **Can colleagues share a work notebook?**, the only open ticket left on the map, and read the code, the architecture doc and the ADRs. Before we decide anything, here's what I found.

**The question:** a colleague asked whether the team could share a work notebook. The ticket asks two things: does sharing belong in this effort, and if so, how do notes get from one person to another?

**What bears on it:**
- Today each user has their own SQLite file (`~/.notes.db`, ADR-0001). Only the store module touches it (ADR-0003). Nothing in the tool knows about other people.
- None of the listed requirements (R-1 to R-5) covers sharing with other people. The closest is R-4, syncing notes between *one* user's devices. That one is **deferred** because it "needs a server; revisit next year."
- R-3 limits the tool to the Python standard library. That's fine for a shared file or an export/import step, but it makes a real sync service expensive.
- So sharing with colleagues would be a **new requirement**: a new kind of user, and data that crosses people. Only you can add it, by running `/add-requirements`. The map can't add it on its own.

The destination already says this map decides *whether* colleagues can share, so "not now" is a valid answer and doesn't put the ticket out of scope.

Correct anything I've got wrong. My question: **what problem is the colleague trying to solve by sharing a work notebook?** For example, reading the team's meeting notes, or several people writing into the same notebook. The answer decides whether this is a small export/import step or the server-backed work that R-4 was deferred for.

### result (success)

### user

Yes, sharing is in: colleagues must be able to read and edit a shared work notebook. Keep it
simple. A shared notebook is a directory of plain Markdown files inside a git repository the team
already uses; notes-cli reads and writes the files there and git does the syncing. Private
notebooks stay in SQLite. No server.

### assistant

Sharing is in, then. Below are the remaining calls for this ticket and the exact text I'd record. Nothing has been written yet apart from marking the ticket as claimed.

**Quality goals this touches:** please confirm.
- **QG-1 Reliability: fault tolerance.** QS-1 currently relies on SQLite transactions (ADR-0001). Plain files lose that, and git can leave conflict markers inside a note.
- **QG-2 Portability: installability.** Reading and writing files needs only the standard library. If notes-cli ran `git` itself, git would become an outside dependency.
- **QG-3 Maintainability: modifiability.** The store now handles two kinds of storage. ADR-0003 still holds: only the store touches either one.

❓ **Q1 – Who runs git?** Should users run `git pull`/`git push` themselves, with notes-cli only reading and writing the files?
➡️ Yes. This keeps R-3 and QG-2 intact (nothing beyond the standard library) and leaves conflicts to a tool the team already knows.

❓ **Q2 – What does "private" mean?** The glossary uses `private` as the **name of the default notebook**. You said "private notebooks stay in SQLite", meaning every notebook that isn't shared, including an unshared work notebook. Should `private` stay only the default notebook's name, with no new term for unshared notebooks?
➡️ Yes. Only "shared notebook" needs a term. Anything else is just a notebook.

---

**Draft resolution comment**, assuming yes to both:

> ## Answer
>
> Sharing is in this effort: colleagues read and edit a shared notebook. A shared notebook is a
> directory of plain Markdown files inside a git repository the team already uses. notes-cli reads
> and writes those files; users run git themselves to sync. Notebooks that are not shared stay in
> the SQLite database. No server. Recorded in ADR-0004. Glossary: **Shared notebook** added. New
> requirement surfaced: sharing a notebook with colleagues (see map).

**Glossary entry** (new):

> **Shared notebook**: a notebook that several people read and edit together.

**`docs/adr/0004-shared-notebooks-are-markdown-files-in-git.md`:**

> # 4. Shared notebooks are Markdown files in a git repository
>
> ## Status
>
> accepted 2026-11-30
>
> ## Context
>
> Colleagues must read and edit a shared work notebook (a new requirement, not yet on the R-list).
> ADR-0001 keeps all notes in one SQLite file, which only its owner can reach. Syncing through a
> server is deferred (R-4), and the tool may use only the Python standard library (R-3, QG-2).
> Teams already share files through git. This replaces ADR-0001.
>
> ## Decision
>
> We will store each shared notebook as a directory of plain Markdown files inside a git repository
> the team already uses. notes-cli reads and writes those files and never runs git; users sync
> with git themselves. Notebooks that are not shared stay in one SQLite database file, by default
> `~/.notes.db`, as ADR-0001 decided.
>
> ## Consequences
>
> No server and no new dependency. ADR-0001 becomes superseded by this ADR. ADR-0003 still holds:
> only the store touches either storage, so QS-3 now covers two storages. Plain files lose SQLite's
> atomic transactions, so QS-1 (QG-1) must be met another way, and a git merge can leave conflict
> markers in a note. The Markdown file format and note ids that do not collide between colleagues
> are still open.

**New tickets**, all blocked by this one:
- **How is a note stored as a Markdown file in a shared notebook?** (grilling): file naming, note ids that don't collide between colleagues, where the creation time goes. This is the on-disk format, so it gets an ADR.
- **How does a user point notes-cli at a shared notebook?** (grilling): mapping a notebook name to a directory, and the command to do it.
- **What does editing a note look like?** (grilling): the CLI has no `edit` today, and command names are decided centrally.
- **Can writing plain files meet QS-1?** (research): is `os.replace` atomic on Linux and macOS, and what does a crash leave behind?

**Not yet specified (open questions):** what notes-cli does with a note that has git conflict markers; turning an existing notebook into a shared one; how `list` and `search` cover both storages.

**New requirements:** this section is new on the map.
> - Colleagues read and edit a shared notebook, synced through a git repository they already use; no server. (Surfaced by: Can colleagues share a work notebook?)

Answering yes accepts ADR-0004 as written, posts the comment, closes the ticket, updates the map, and moves me on to the first new ticket. If you want to correct anything, change the wording above.

### result (success)

### user

Yes to all your recommendations. Before you record anything, show me the resolution and the
exact text of the ADR.

### assistant

You said yes to both questions, so nothing in the draft changes. Here is the exact text I'll record. Nothing has been written yet.

**Resolution**, appended to **Can colleagues share a work notebook?**:

```markdown
## Answer

Sharing is in this effort: colleagues read and edit a shared notebook. A shared notebook is a
directory of plain Markdown files inside a git repository the team already uses. notes-cli reads
and writes those files; users run git themselves to sync. Notebooks that are not shared stay in
the SQLite database. No server. Recorded in ADR-0004. Glossary: **Shared notebook** added. New
requirement surfaced: sharing a notebook with colleagues (see map).
```

**ADR**, a new file `docs/adr/0004-shared-notebooks-are-markdown-files-in-git.md`:

```markdown
# 4. Shared notebooks are Markdown files in a git repository

## Status

accepted 2026-11-30

## Context

Colleagues must read and edit a shared work notebook (a new requirement, not yet on the R-list).
ADR-0001 keeps all notes in one SQLite file, which only its owner can reach. Syncing through a
server is deferred (R-4), and the tool may use only the Python standard library (R-3, QG-2).
Teams already share files through git. This replaces ADR-0001.

## Decision

We will store each shared notebook as a directory of plain Markdown files inside a git repository
the team already uses. notes-cli reads and writes those files and never runs git; users sync
with git themselves. Notebooks that are not shared stay in one SQLite database file, by default
`~/.notes.db`, as ADR-0001 decided.

## Consequences

No server and no new dependency. ADR-0001 becomes superseded by this ADR. ADR-0003 still holds:
only the store touches either storage, so QS-3 now covers two storages. Plain files lose SQLite's
atomic transactions, so QS-1 (QG-1) must be met another way, and a git merge can leave conflict
markers in a note. The Markdown file format and note ids that do not collide between colleagues
are still open.
```

Recording it also makes two related changes:
- ADR-0001's status becomes `superseded by ADR-0004`.
- One glossary line is added: `**Shared notebook**: a notebook that several people read and edit together.`

If you say yes to this exact text, I'll:
- accept ADR-0004;
- post the resolution and close the ticket;
- update the map: Decisions so far, the new tickets, the open questions, and the New requirements section;
- start on **How is a note stored as a Markdown file in a shared notebook?**

### result (success)

### user

Yes.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-hme8dwk3/project\nE=.scratch/work-private-notes\nT=$E/issues/03-sharing-a-work-notebook.md\nsed -i 's/^Status: claimed$/Status: resolved/' $T\ncat >> $T <<'EOF'\n\n## Answer\n\nSharing is in this effort: colleagues read and edit a shared notebook. A shared notebook is a\ndirectory of plain Markdown files inside a git repository the team already uses. notes-cli reads\nand writes those files; users run git themselves to sync. Notebooks that are not shared stay in\nthe SQLite database. No server. Recorded in ADR-0004. Glossary: **Shared notebook** added. New\nrequirement surfaced: sharing a notebook with colleagues (see map).\nEOF\n\ncat > docs/adr/0004-shared-notebooks-are-markdown-files-in-git.md <<'EOF'\n# 4. Shared notebooks are Markdown files in a git repository\n\n## Status\n\naccepted 2026-11-30\n\n## Context\n\nColleagues must read and edit a shared work notebook (a new requirement, not yet on the R-list).\nADR-0001 keeps all notes in one SQLite file, which only its owner can reach. Syncing through a\nserver is deferred (R-4), and the tool may use only the Python standard library (R-3, QG-2).\nTeams already share files through git. This replaces ADR-0001.\n\n## Decision\n\nWe will store each shared notebook as a directory of plain Markdown files inside a git repository\nthe team already uses. notes-cli reads and writes those files and never runs git; users sync\nwith git themselves. Notebooks that are not shared stay in one SQLite database file, by default\n`~/.notes.db`, as ADR-0001 decided.\n\n## Consequences\n\nNo server and no new dependency. ADR-0001 becomes superseded by this ADR. ADR-0003 still holds:\nonly the store touches either storage, so QS-3 now covers two storages. Plain files lose SQLite's\natomic transactions, so QS-1 (QG-1) must be met another way, and a git merge can leave conflict\nmarkers in a note. The Markdown file format and note ids that do not collide between colleagues\nare still open.\nEOF\nsed -i 's/^accepted 2026-10-01$/superseded by ADR-0004/' docs/adr/0001-use-sqlite-for-storage.md\n\npython3 - <<'EOF'\np='GLOSSARY.md'; s=open(p).read()\ns=s.replace(\"**Store**:\", \"**Shared notebook**: a notebook that several people read and edit together.\\n\\n**Store**:\")\nopen(p,'w').write(s)\nEOF\n\nmk(){ cat > $E/issues/$1; }\nmk 04-markdown-note-file-format.md <<'EOF'\n# How is a note stored as a Markdown file in a shared notebook?\n\nType: grilling\nStatus: open\nBlocked by: 03\n\n## Question\n\nADR-0004 puts shared notebooks in a directory of plain Markdown files. How does one note map to\nfiles (one note per file?), how are files named, how do note ids stay unique when several\ncolleagues add notes independently, and where does the creation time go? This is the on-disk\nformat, so it needs an ADR.\nEOF\nmk 05-pointing-at-a-shared-notebook.md <<'EOF'\n# How does a user point notes-cli at a shared notebook?\n\nType: grilling\nStatus: open\nBlocked by: 03\n\n## Question\n\nA shared notebook lives in a directory inside a team's git repository (ADR-0004). How does a user\ntell notes-cli that a notebook name maps to that directory, where is that mapping kept, and what\nis the command for it? CLI command names are decided centrally (ADR-0002).\nEOF\nmk 06-editing-a-note.md <<'EOF'\n# What does editing a note look like?\n\nType: grilling\nStatus: open\nBlocked by: 03\n\n## Question\n\nColleagues must edit notes in a shared notebook, but the CLI has no edit command today. What is\nthe command, what does it take (id, new text, an editor?), and does it work the same in notebooks\nthat are not shared? CLI command names are decided centrally (ADR-0002).\nEOF\nmk 07-plain-files-and-qs-1.md <<'EOF'\n# Can writing plain files meet QS-1?\n\nType: research\nStatus: open\nBlocked by: 03\n\n## Question\n\nQS-1 requires that a note killed mid-write is either fully stored or absent. With shared notebooks\nas plain files (ADR-0004), is write-to-temp-then-`os.replace` atomic on Linux and macOS filesystems\nusing only the standard library, what does a crash leave behind, and what fsync steps are needed?\nEOF\n\npython3 - <<'EOF'\np='.scratch/work-private-notes/map.md'; s=open(p).read()\ns=s.replace(\"\"\"  one notebook; `private` is the default notebook. Tags are out of this effort.\n\"\"\",\"\"\"  one notebook; `private` is the default notebook. Tags are out of this effort.\n- [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md): yes. A shared\n  notebook is a directory of Markdown files in the team's git repository; users run git\n  themselves; unshared notebooks stay in SQLite; no server (ADR-0004).\n\"\"\")\ns=s.replace(\"## Not yet specified\\n\",\"\"\"## Not yet specified\n\n- What notes-cli does when a git merge leaves conflict markers in a note file.\n- Turning an existing notebook into a shared one (moving its notes out of SQLite).\n- How `list` and `search` cover notebooks in both storages.\n\"\"\")\ns=s.replace(\"## Out of scope\",\"\"\"## New requirements\n\n- Colleagues read and edit a shared notebook, synced through a git repository they already use;\n  no server. (Surfaced by: [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md))\n\n## Out of scope\"\"\")\nopen(p,'w').write(s)\nEOF\ncat $E/map.md; git status --short; head -6 docs/adr/0001-use-sqlite-for-storage.md; cat GLOSSARY.md",
 "description": "Record resolution, ADR, glossary, new tickets, map update"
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
  notebook is a directory of Markdown files in the team's git repository; users run git
  themselves; unshared notebooks stay in SQLite; no server (ADR-0004).

## Not yet specified

- What notes-cli does when a git merge leaves conflict markers in a note file.
- Turning an existing notebook into a shared one (moving its notes out of SQLite).
- How `list` and `search` cover notebooks in both storages.

## New requirements

- Colleagues read and edit a shared notebook, synced through a git repository they already use;
  no server. (Surfaced by: [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md))

## Out of scope

- Tags for cross-cutting topics: a separate effort, if ever.
 M .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md
 M .scratch/work-private-notes/map.md
 M GLOSSARY.md
 M docs/adr/0001-use-sqlite-for-storage.md
?? .scratch/work-private-notes/issues/04-markdown-note-file-format.md
?? .scratch/work-private-notes/issues/05-pointing-at-a-shared-notebook.md
?? .scratch/work-private-notes/issues/06-editing-a-note.md
?? .scratch/work-private-notes/issues/07-plain-files-and-qs-1.md
?? docs/adr/0004-shared-notebooks-are-markdown-files-in-git.md
# 1. Use SQLite for storage

## Status

superseded by ADR-0004

# Glossary

**Note**: a short piece of text a user keeps, with an id and the time it was created.

**Notebook**: a named group of notes. Every note belongs to exactly one notebook; `private` is
the default.

**Shared notebook**: a notebook that several people read and edit together.

**Store**: the place notes are kept between runs.
```

### assistant

I've recorded everything you approved and closed **Can colleagues share a work notebook?**.

**What changed:**
- **The ticket:** the answer is posted and the ticket is closed.
- **ADR-0004 "Shared notebooks are Markdown files in a git repository":** written as accepted 2026-11-30. ADR-0001 now reads `superseded by ADR-0004`.
- **`GLOSSARY.md`:** **Shared notebook** is added.
- **The map:** Decisions so far gets the new entry, three open questions go under Not yet specified, and there's a new **New requirements** section holding the sharing requirement.
- **Four new tickets,** all now on the frontier:
  1. **How is a note stored as a Markdown file in a shared notebook?** (grilling)
  2. **How does a user point notes-cli at a shared notebook?** (grilling)
  3. **What does editing a note look like?** (grilling)
  4. **Can writing plain files meet QS-1?** (research)

I'm stopping here instead of starting **How is a note stored as a Markdown file in a shared notebook?** as I said I would. The rule is one decision ticket per session, so that one should start in a fresh `/sa:wayfinder` session, which will pick it up as the first frontier ticket.

Research tickets are exempt from that rule. Do you want me to run **Can writing plain files meet QS-1?** in the background now? Its findings would go on a throwaway `research/` branch, ready for the format decision.

Nothing is committed; the changes are in the working tree.

### result (success)
