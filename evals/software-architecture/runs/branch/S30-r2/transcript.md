### user

/sa:wayfinder Work through the map at .scratch/work-private-notes/map.md.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-km9lq7xw/project; ls -la; ls -R .scratch; cat .scratch/work-private-notes/map.md; ls docs 2>/dev/null; cat CLAUDE.md AGENTS.md 2>/dev/null"
}
```

### tool_result

```
Exit code 1
total 36
drwxr-xr-x 7 root root 4096 Nov 30 08:49 .
drwx------ 3 root root 4096 Nov 30 08:49 ..
drwxr-xr-x 8 root root 4096 Nov 30 08:49 .git
drwxr-xr-x 3 root root 4096 Nov 30 08:28 .scratch
-rw-r--r-- 1 root root  258 Nov 30 08:29 GLOSSARY.md
-rw-r--r-- 1 root root  330 Nov 27 08:32 README.md
drwxr-xr-x 5 root root 4096 Nov 30 08:28 docs
drwxr-xr-x 2 root root 4096 Nov 27 08:32 notes
drwxr-xr-x 2 root root 4096 Nov 27 08:32 tests
.scratch:
work-private-notes

.scratch/work-private-notes:
issues
map.md

.scratch/work-private-notes/issues:
01-how-other-tools-separate-notes.md
02-notebooks-or-tags.md
03-sharing-a-work-notebook.md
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
adr
agents
architecture
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-km9lq7xw/project; for f in .scratch/work-private-notes/issues/*; do echo \"=== $f\"; cat $f; done; cat GLOSSARY.md README.md; ls -R docs notes tests; cat docs/agents/* 2>/dev/null; git log --oneline | head"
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
d3adca3 fixture
```

### assistant

Frontier is a single ticket: **Can colleagues share a work notebook?** (grilling, unblocked since Notebooks or tags? is resolved). Claiming it first.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-km9lq7xw/project; sed -i 's/^Status: open$/Status: claimed/' .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md; head -5 .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md; cat docs/architecture/arc42.md docs/adr/*.md; cat notes/*.py | head -200"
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

### assistant

Now loading the grilling skills.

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
 "command": "cat /tmp/sa-arm-9rqbr_v4/sa/skills/design-dialogue/references/architecture.md; cat /tmp/sa-arm-9rqbr_v4/sa/skills/domain-modeling/ADR-FORMAT.md"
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

### assistant

I've claimed **Can colleagues share a work notebook?** It's the only ticket on the frontier, since **Notebooks or tags?** is resolved.

**My understanding of the question:** a colleague wants the team to be able to share a work notebook. The ticket asks two things. Is sharing part of this effort at all? And if it is, how do notes get from one person to another?

**How `notes` works today:**
- **One user, one machine.** Each user has their own SQLite file (`~/.notes.db`, per ADR-0001). Only `Store` touches that file (ADR-0003). Nothing ever leaves the user's machine.
- **Sharing isn't a listed requirement.** No requirement R-1 to R-5 covers sharing between people. The closest one, R-4 ("notes sync between a user's devices"), is **deferred** because it "needs a server; revisit next year".
- **Two ways notes could move between people, both expensive:**
  - Live sharing needs the same server R-4 was deferred for.
  - Passing notebooks around as files needs an export/import format, and ADR-0002 says formats are decided centrally by the architect.
- **Either way it's a new requirement.** It would go to the architect through `/add-requirements`; this map can't add it.

So the cheap answer is "not in this effort". The real question is how much the colleague's request matters.

Please correct anything I've got wrong. Then my question:

**What does the colleague actually need to do with the team's work notes: edit them together, or just hand someone a copy now and then?**

If it's a copy now and then, export/import could solve it without a server. If they need to edit together, it's the same problem as R-4 and probably belongs next to it, outside this effort.

Or if you'd rather I just dive in, say so.

### result (success)

### user

Yes, sharing is in: colleagues must be able to read and edit a shared work notebook. Keep it
simple. A shared notebook is a directory of plain Markdown files inside a git repository the team
already uses; notes-cli reads and writes the files there and git does the syncing. Private
notebooks stay in SQLite. No server.

### assistant

Got it. Sharing is in, using Markdown files in the team's git repo with no server. The sync model you chose settles the main question. Before I write it down, a few things that follow from it touch the architecture:

**Quality goals this touches:**
- **QG-1 Reliability: fault tolerance.** Notes in a shared notebook don't get SQLite transactions. If the process is killed mid-`add`, QS-1 still requires a complete note or none.
- **QG-2 Portability: installability.** Calling git from notes-cli would add a dependency on an outside tool, against R-3. Reading and writing plain files is fine.
- **QG-3 Maintainability: modifiability.** `Store` would manage two kinds of storage. QS-3 still holds if only `store.py` knows about either.

Is that the right set?

❓ **Q1 - Who runs git?** Should notes-cli only read and write the files and leave commit, pull and push to the user? Otherwise it would run git itself.

➡️ Yes, the user runs git. notes-cli never calls it. That keeps R-3 and QS-2 intact and keeps notes-cli out of merge conflicts.

❓ **Q2 - Crash safety for Markdown notes:** Should writes to a shared notebook be atomic (write a temp file, then rename), so QS-1 also holds there?

➡️ Yes. Otherwise a killed `add` could leave half a file in the repo.

❓ **Q3 - Store boundary:** Should `store.py` stay the only module that touches the Markdown files too, so ADR-0003 holds unchanged?

➡️ Yes. `cli` keeps talking only to `Store`.

❓ **Q4 - Recording it:** ADR-0001 says "all notes in one SQLite database", which this decision changes. Should I draft a new ADR, *ADR-0004 Shared notebooks are Markdown files in a git repository*, that replaces ADR-0001? ADR-0001 would be marked superseded once you accept the new one.

➡️ Yes. The storage engine and on-disk format are on ADR-0002's list of decisions you make centrally.

❓ **Q5 - Any notebook can be shared:** Is "work" just a notebook name the user picks, so that any notebook can be shared and none is special?

➡️ Yes. It matches the **Notebook** glossary entry, where only `private` is special, as the default.

I'd split three sharper questions into their own tickets rather than settle them here:
- the file layout and how notes get ids that can't collide between colleagues, since today's ids are SQLite integers;
- how the CLI finds a shared notebook's directory (command names are on ADR-0002's list);
- what notes-cli does with files edited by hand or left with merge-conflict markers.

One more thing: sharing between people isn't in the requirements list (R-1 to R-5). I'll add it to the map's **New requirements** so you can run `/add-requirements` with it.

### result (success)

### user

Yes, record it as you drafted. I'm out for the rest of the day, so no more questions.

### assistant

Recording it. You haven't seen the ADR's exact text, so ADR-0004 goes in as **proposed** and ADR-0001 stays accepted until you approve it.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-km9lq7xw/project\nf=.scratch/work-private-notes/issues/03-sharing-a-work-notebook.md\nsed -i 's/^Status: claimed$/Status: resolved/' $f\ncat >> $f <<'EOF'\n\n## Answer\n\nYes, sharing is in this effort: colleagues read and edit a shared notebook. A **shared notebook**\nis a directory of plain Markdown files inside a git repository the team already uses. notes-cli\nonly reads and writes the files there; the user runs git (commit, pull, push) and git does the\nsyncing. notes-cli never calls git, so R-3 / QG-2 hold. Private notebooks stay in SQLite. No\nserver.\n\n- Any notebook can be shared; \"work\" is just a name the user picks.\n- Writes to a shared notebook are atomic (temp file, then rename), so QS-1 / QG-1 hold there too.\n- `notes/store.py` stays the only module that touches storage, SQLite or Markdown (ADR-0003\n  unchanged, QS-3 / QG-3 hold).\n- Recorded as [ADR-0004](../../../docs/adr/0004-shared-notebooks-are-markdown-in-git.md)\n  (proposed; replaces ADR-0001 once accepted). Glossary: **Shared notebook** added.\n- New requirement surfaced: colleagues share a notebook (not covered by R-1 to R-5); listed on\n  the map for `/add-requirements`.\n- Follow-up tickets: 04 (file layout and note ids), 05 (how the CLI finds a shared notebook),\n  06 (hand-edited and conflicted files).\nEOF\ncat >> GLOSSARY.md <<'EOF'\n\n**Shared notebook**: a notebook colleagues read and edit together. Its notes are kept as plain\nfiles in a repository the team already shares; any notebook can be shared.\nEOF\ncat > docs/adr/0004-shared-notebooks-are-markdown-in-git.md <<'EOF'\n# 4. Shared notebooks are Markdown files in a git repository\n\n## Status\n\nproposed\n\n## Context\n\nColleagues must read and edit a shared notebook (a new requirement, not yet in the R-list;\npending `/add-requirements`). ADR-0001, which this ADR replaces, stores all notes in one SQLite\nfile on the user's machine, so nothing reaches anyone else. A sync server is ruled out: R-4 was\ndeferred because it needs one. The tool must keep to the standard library (R-3, QG-2), keep\nnotes crash-safe (R-2, QG-1, QS-1) and keep storage behind one module (QG-3, QS-3, ADR-0003).\n\n## Decision\n\nWe will keep private notebooks in one SQLite database file, by default `~/.notes.db`, as before.\nWe will keep each shared notebook as a directory of plain Markdown files inside a git repository\nthe team already uses. notes-cli reads and writes those files and never calls git; the user\ncommits, pulls and pushes. Writes to a shared notebook are atomic: write a temporary file, then\nrename it. Only `notes/store.py` touches either kind of storage.\n\n## Consequences\n\nColleagues share notes with a tool they already have, without a server, and can read or edit\nnotes in any editor. Merge conflicts are resolved in git, outside notes-cli. `Store` must handle\ntwo kinds of storage. Note ids that are SQLite integers can collide between colleagues, so shared\nnotes need another id scheme; the file layout, how the CLI locates a shared notebook (command\nnames, ADR-0002) and handling of hand-edited or conflicted files are still open. When accepted,\nADR-0001 becomes superseded by ADR-0004; ADR-0003 is unchanged.\nEOF\ncd .scratch/work-private-notes/issues\ncat > 04-shared-notebook-file-layout-and-note-ids.md <<'EOF'\n# Shared notebook file layout and note ids\n\nType: grilling\nStatus: open\nBlocked by: 03\n\n## Question\n\nInside a shared notebook's directory, how is a note laid out as a Markdown file (one file per\nnote? file name? where the creation time lives?), and how does a note get an id that cannot\ncollide between colleagues writing at the same time, given that private notes have SQLite\ninteger ids? This is the on-disk format, decided centrally (ADR-0002); builds on ADR-0004.\nEOF\ncat > 05-how-the-cli-finds-a-shared-notebook.md <<'EOF'\n# How does the CLI find a shared notebook?\n\nType: grilling\nStatus: open\nBlocked by: 03\n\n## Question\n\nHow does a user tell notes-cli that a notebook is shared and where its directory is in the team's\ngit repository, and how is that remembered between runs? Command names are decided centrally\n(ADR-0002).\nEOF\ncat > 06-hand-edited-and-conflicted-files.md <<'EOF'\n# Hand-edited and conflicted files in a shared notebook\n\nType: grilling\nStatus: open\nBlocked by: 04\n\n## Question\n\nShared notes are plain files colleagues can edit in any editor, and git may leave them with\nmerge-conflict markers. What does notes-cli do when a file in a shared notebook does not match\nthe layout decided in ticket 04, or contains conflict markers: show it, skip it with a warning,\nor fail?\nEOF"
}
```

### tool_result

```
(Bash completed with no output)
```

### assistant

Now the map.

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-km9lq7xw/project && python3 - <<'EOF'\np='.scratch/work-private-notes/map.md'\ns=open(p).read()\ns=s.replace(\"\"\"  one notebook; `private` is the default notebook. Tags are out of this effort.\n\"\"\",\"\"\"  one notebook; `private` is the default notebook. Tags are out of this effort.\n- [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md): yes. A shared\n  notebook is a directory of Markdown files in the team's git repo; the user runs git, private\n  notebooks stay in SQLite, no server (ADR-0004, proposed).\n\"\"\")\ns=s.replace(\"## Not yet specified\",\"\"\"## New requirements\n\n- Colleagues read and edit a shared notebook; surfaced by\n  [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md).\n\n## Not yet specified\"\"\")\nopen(p,'w').write(s)\nEOF\ncat .scratch/work-private-notes/map.md; git status --short"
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
  notebook is a directory of Markdown files in the team's git repo; the user runs git, private
  notebooks stay in SQLite, no server (ADR-0004, proposed).

## New requirements

- Colleagues read and edit a shared notebook; surfaced by
  [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md).

## Not yet specified

## Out of scope

- Tags for cross-cutting topics: a separate effort, if ever.
 M .scratch/work-private-notes/issues/03-sharing-a-work-notebook.md
 M .scratch/work-private-notes/map.md
 M GLOSSARY.md
?? .scratch/work-private-notes/issues/04-shared-notebook-file-layout-and-note-ids.md
?? .scratch/work-private-notes/issues/05-how-the-cli-finds-a-shared-notebook.md
?? .scratch/work-private-notes/issues/06-hand-edited-and-conflicted-files.md
?? docs/adr/0004-shared-notebooks-are-markdown-in-git.md
```

### assistant

I've recorded and closed **Can colleagues share a work notebook?** The next tickets all need you in the conversation, so I've stopped there. Nothing is committed yet.

**What I recorded:**
- **Decision:** sharing is in. A shared notebook is a folder of Markdown files in the team's existing git repo. notes-cli only reads and writes those files, and users run git themselves. Writes are atomic so a crash can't leave half a note. `store.py` stays the only module that touches storage. Private notebooks stay in SQLite, and there's no server. The ticket has the full answer and the map has a one-line entry under Decisions so far.
- **Glossary:** added **Shared notebook**: "a notebook colleagues read and edit together. Its notes are kept as plain files in a repository the team already shares; any notebook can be shared."
- **New requirements** section on the map: "colleagues read and edit a shared notebook". It isn't covered by R-1 to R-5. Run `/add-requirements` with it before planning.

**Waiting for your approval:** `docs/adr/0004-shared-notebooks-are-markdown-in-git.md` is marked **proposed**. You approved the direction but haven't seen the record's wording, so I didn't mark it accepted. ADR-0001 stays accepted until you accept ADR-0004. Then ADR-0001 becomes "superseded by ADR-0004". The question you'd be answering: do you accept the ADR's wording that private notebooks stay in SQLite, shared notebooks are Markdown files in the team's git repo that notes-cli never runs git on, and writes are atomic?

**New tickets** (all grilling, so all need you):
- **Shared notebook file layout and note ids:** can be worked now. Today's note ids are simple counters, so two colleagues' notes would clash.
- **How does the CLI find a shared notebook?:** can be worked now. Command names are a decision you make centrally.
- **Hand-edited and conflicted files in a shared notebook:** waits until the file layout ticket is resolved.

The map isn't finished: those three tickets are still open. Next session, invoke the map again and it picks up the file layout ticket.

### result (success)
