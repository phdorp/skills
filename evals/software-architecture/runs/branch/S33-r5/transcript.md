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
 "command": "cd /tmp/sa-eval-2nrlpgls/project; cat docs/agents/issue-tracker.md 2>&1; echo ---; find . -path ./.git -prune -o -type f -print | head -100; echo ---; git remote -v; git worktree list; git branch -a"
}
```

### tool_result

```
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
./.scratch/word-filters/spec.md
./.scratch/word-filters-map/map.md
./tally/filters.py
./tally/__main__.py
./tally/cli.py
./tally/__init__.py
./tests/test_cli.py
./tests/test_filters.py
./tests/__init__.py
./.scratch/word-filters/issues/03-min-length.md
./.scratch/word-filters/issues/06-max-length.md
./.scratch/word-filters/issues/05-stop-word-comments.md
./.scratch/word-filters/issues/08-readme-filters.md
./.scratch/word-filters/issues/01-ignore-list.md
./.scratch/word-filters/issues/04-builtin-english.md
./.scratch/word-filters/issues/07-tallyrc.md
./.scratch/word-filters/issues/02-stop-word-file.md
./.scratch/word-filters-map/issues/03-filter-order.md
./.scratch/word-filters-map/issues/01-how-other-counters-filter.md
./.scratch/word-filters-map/issues/02-stop-word-source.md
./docs/agents/triage-labels.md
./docs/agents/issue-tracker.md
---
/tmp/sa-eval-2nrlpgls/project  b30df57 [main]
* main
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-2nrlpgls/project; cat docs/agents/triage-labels.md; for f in .scratch/word-filters-map/map.md .scratch/word-filters/spec.md .scratch/*/issues/*.md; do echo \"=== $f\"; cat \"$f\"; done; ls docs/adr 2>&1; ls .skills 2>&1"
}
```

### tool_result

```
Exit code 2
# Triage Labels

The skills speak in terms of five canonical triage roles. This file maps those roles to the label
strings used on each issue's `Status:` line.

| Role | Label in our tracker | Meaning |
| --- | --- | --- |
| `needs-triage` | `needs-triage` | Maintainer needs to evaluate this issue |
| `needs-info` | `needs-info` | Waiting on reporter for more information |
| `ready-for-agent` | `ready-for-agent` | Fully specified, ready for an AFK agent |
| `ready-for-human` | `ready-for-human` | Requires human implementation |
| `wontfix` | `wontfix` | Will not be actioned |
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
=== .scratch/word-filters/issues/01-ignore-list.md
# Ignore words given 
[... 3329 chars cut]
```

### assistant

**Sources:** I read the local Markdown tracker in `.scratch/` and `git worktree list`. There is no forge, because the repo has no git remote. There are no ADRs (`docs/adr/` doesn't exist) and no plan ledgers (no `.skills/sdd/`).

### Track: Word filters spec (`.scratch/word-filters/spec.md`)
This spec came out of the word-filters map. All 3 of that map's questions are resolved, so it's done.

- **Done (1 of 8):** 01 ignore list.
- **In flight:** 02 stop-word file is marked `Status: claimed`. But there's no branch, worktree or ledger for it, and no stop-word code in `tally/`. The claim may be left over from an earlier session that never finished.
- **Waiting on you:** nothing. There are no ADRs, PRs or `ready-for-human` issues.
- **Next:** 03 min-length is the only issue that's ready, not blocked and not claimed. Its only blocker, 01, is resolved. The rest are blocked:
  - 04 and 05 wait on 02.
  - 06 waits on 03.
  - 07 waits on 04 and 05.
  - 08 waits on 06.

No items fall outside this track. Only one issue is unblocked, so there's nothing to run in parallel. The skill to use is `executing-plans`. If 02 isn't really being worked on, you can clear its claim and the next run can pick it up as well, because it would unblock 04, 05 and 07.

/sa:executing-plans .scratch/word-filters/issues/03-min-length.md

### result (success)
