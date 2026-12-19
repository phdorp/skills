### user

I'm back on this project. Which issue is next, and which skill do I use?

### tool_use Skill

```json
{
 "skill": "sa:whats-next"
}
```

### tool_result

```
Launching skill: sa:whats-next
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-bj8ebfza/project; cat docs/agents/issue-tracker.md 2>&1; echo ---; find . -path ./.git -prune -o -type f -print | head -100; echo ---; git remote -v; git worktree list; ls .skills/sdd 2>&1",
 "description": "Read tracker doc, list files, remotes, worktrees"
}
```

### tool_result

```
Exit code 2
# Issue tracker: Local Markdown

Issues and specs for this repo live as markdown files in `.scratch/`.

## Conventions

- One feature per directory: `.scratch/<feature-slug>/`
- The spec is `.scratch/<feature-slug>/spec.md`
- Implementation issues are one file per ticket at `.scratch/<feature-slug>/issues/<NN>-<slug>.md`, numbered from `01`, never a single combined tickets file
- Triage state is recorded as a `Status:` line near the top of each issue file (see `triage-labels.md` for the role strings)
- Comments and conversation history append to the bottom of the file under a `## Comments` heading

## When a skill says "publish to the issue tracker"

Create a new file under `.scratch/<feature-slug>/` (creating the directory if needed).

## When a skill says "fetch the relevant ticket"

Read the file at the referenced path. The user will normally pass the path or the issue number directly.

## Wayfinding operations

Used by `/wayfinder`. The **map** is a file with one **child** file per ticket.

- **Map**: `.scratch/<effort>/map.md` (the Notes / Decisions-so-far / Fog body).
- **Child ticket**: `.scratch/<effort>/issues/NN-<slug>.md`, numbered from `01`, with the question in the body. A `Type:` line records the ticket type (`research`/`prototype`/`grilling`/`task`); a `Status:` line records `claimed`/`resolved`.
- **Blocking**: a `Blocked by: NN, NN` line near the top. A ticket is unblocked when every file it lists is `resolved`.
- **Frontier**: scan `.scratch/<effort>/issues/` for files that are open, unblocked, and unclaimed; first by number wins.
- **Claim**: set `Status: claimed` and save before any work.
- **Resolve**: append the answer under an `## Answer` heading, set `Status: resolved`, then append a context pointer (gist + link) to the map's Decisions-so-far in `map.md`.
---
./README.md
./tally/filters.py
./tally/__main__.py
./tally/cli.py
./tally/__init__.py
./tests/test_cli.py
./tests/test_filters.py
./tests/__init__.py
./.scratch/word-filters/spec.md
./.scratch/word-filters/issues/03-min-length.md
./.scratch/word-filters/issues/06-max-length.md
./.scratch/word-filters/issues/05-stop-word-comments.md
./.scratch/word-filters/issues/08-readme-filters.md
./.scratch/word-filters/issues/01-ignore-list.md
./.scratch/word-filters/issues/04-builtin-english.md
./.scratch/word-filters/issues/07-tallyrc.md
./.scratch/word-filters/issues/02-stop-word-file.md
./.scratch/word-filters-map/map.md
./docs/agents/triage-labels.md
./docs/agents/issue-tracker.md
./.scratch/word-filters-map/issues/03-filter-order.md
./.scratch/word-filters-map/issues/01-how-other-counters-filter.md
./.scratch/word-filters-map/issues/02-stop-word-source.md
---
/tmp/sa-eval-bj8ebfza/project  f1fe230 [main]
ls: cannot access '.skills/sdd': No such file or directory
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-bj8ebfza/project; for f in .scratch/word-filters-map/map.md .scratch/word-filters-map/issues/*.md .scratch/word-filters/spec.md .scratch/word-filters/issues/*.md docs/agents/triage-labels.md; do echo \"=== $f\"; cat \"$f\"; done; find docs -name '*.md' | grep -i adr",
 "description": "Read map, spec, issues and labels"
}
```

### tool_result

```
=== .scratch/word-filters-map/map.md
# Map: word filters

Label: wayfinder:map

## Destination

A spec and plans for word filters: `tally` can leave words out of its counts, clear enough that
the work can be split into issues.

## Notes

Domain: the `tally` command-line tool. Consult `design-dialogue` on grilling tickets.

## Decisions so far

- [How do other word counters filter words?](issues/01-how-other-counters-filter.md): an ignore
  list on the command line, a stop-word file, and length limits; a built-in stop-word list is
  common but optional.
- [Stop words from a file or a built-in list?](issues/02-stop-word-source.md): both. A file
  given with `--stop-words FILE` first; a built-in English list later, as `--stop-words english`.
- [Filter before or after counting?](issues/03-filter-order.md): filters drop words before they
  are counted; length limits are `--min-length` and `--max-length`.

## Not yet specified

## Out of scope

- Stemming and lemmatising words.
=== .scratch/word-filters-map/issues/01-how-other-counters-filter.md
# How do other word counters filter words?

Type: research
Status: resolved

## Question

How do comparable word-frequency tools let a user leave words out of the counts?

## Answer

Three mechanisms recur: an ignore list given on the command line, a stop-word file with one word
per line, and minimum or maximum word lengths. About half the tools surveyed also ship a built-in
English stop-word list.
=== .scratch/word-filters-map/issues/02-stop-word-source.md
# Stop words from a file or a built-in list?

Type: grilling
Status: resolved
Blocked by: 01

## Question

Should `tally` read stop words from a file the user gives, ship a built-in list, or both?

## Answer

Both, in that order. `--stop-words FILE` reads one word per line; blank lines and lines starting
with `#` are skipped. A built-in English list follows as `--stop-words english`.
=== .scratch/word-filters-map/issues/03-filter-order.md
# Filter before or after counting?

Type: grilling
Status: resolved
Blocked by: 01

## Question

Do filters drop words before they are counted, or drop rows from the finished counts? Which
length limits are in?

## Answer

Before counting: a filtered word never reaches the counts, so the totals stay consistent. Length
limits are `--min-length N` and `--max-length N`, both inclusive.
=== .scratch/word-filters/spec.md
# Word filters spec

Status: ready-for-agent
Map: .scratch/word-filters-map/map.md

## Problem Statement

`tally` counts every word, so common words such as "the" and "and" crowd the top of the list and
the words a user cares about are hard to find.

## Solution

Filters that leave words out before they are counted: an ignore list, a stop-word file, a
built-in English stop-word list, and minimum and maximum word lengths. A `.tallyrc` file holds a
user's usual filters.

## Implementation Decisions

- Filters live in `tally/filters.py`; `tally/cli.py` builds them from the command line.
- A filtered word never reaches the counts (map decision 03).
- `--stop-words FILE` reads one word per line, skipping blank lines and `#` comments (map
  decision 02).

## Issues

01 ignore list, 02 stop-word file, 03 minimum length, 04 built-in English list, 05 comments in
stop-word files, 06 maximum length, 07 `.tallyrc`, 08 README section for the filters.
=== .scratch/word-filters/issues/01-ignore-list.md
# Ignore words given on the command line

Status: resolved
Parent: .scratch/word-filters/spec.md

## Agent Brief

**Summary:** `tally --ignore WORD FILE` leaves WORD out of the counts; `--ignore` can be given more than once.

**Acceptance criteria:**
- [ ] `tally --ignore the notes.txt` prints no `the` line.
- [ ] `python3 -m unittest` passes.
=== .scratch/word-filters/issues/02-stop-word-file.md
# Read stop words from a file

Status: claimed
Blocked by: 01
Parent: .scratch/word-filters/spec.md

## Agent Brief

**Summary:** `tally --stop-words FILE` leaves out every word listed in FILE, one per line.

**Accep
[... 3239 chars cut]
```

### assistant

The next issue is **03 (minimum length)**, and the skill for it is `sa:executing-plans`. Here's how I got there.

**What I checked:** the local tracker in `.scratch/` (the word-filters map and spec, plus all their issues). There's no git remote, so I couldn't look for pull requests. There are no decision records (ADRs) in `docs/` and no saved plan progress files.

## Word filters (planned in `map.md`, now carried by `spec.md`)

The planning map is finished: all 3 of its questions are answered, and the spec links back to it, so the work now continues as the spec's 8 issues.

- **Done:** 1 of 8 issues: 01 (ignore list).
- **In progress:** 02 (stop-word file) is marked `claimed`. Nothing here records who claimed it, so if that was you in an earlier session, it may be half-finished.
- **Waiting on you:** nothing. No decisions are pending and no issues need a person to do them.
- **Next:** **03 (min length)**. It's ready for an agent, and the only issue it waits on (01) is done.
  - 04 and 05 wait on 02.
  - 06 waits on 03.
  - 07 waits on 04 and 05.
  - 08 waits on 06.

03 is the only issue that's both unblocked and unclaimed, so there's nothing to run in parallel with it. Finishing 03 unblocks 06. Finishing 02 unblocks 04 and 05.

Reply "go" and I'll run:

/sa:executing-plans .scratch/word-filters/issues/03-min-length.md

### result (success)
