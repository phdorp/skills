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
 "command": "cd /tmp/sa-eval-c0rz010f/project; cat docs/agents/issue-tracker.md 2>&1; ls -R docs .scratch .skills 2>&1 | head -50; git remote -v; git worktree list; git branch -a"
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
ls: cannot access '.skills': No such file or directory
.scratch:
word-filters
word-filters-map

.scratch/word-filters:
issues
spec.md

.scratch/word-filters/issues:
01-ignore-list.md
02-stop-word-file.md
03-min-length.md
04-builtin-english.md
05-stop-word-comments.md
06-max-length.md
07-tallyrc.md
08-readme-filters.md

.scratch/word-filters-map:
issues
map.md

.scratch/word-filters-map/issues:
01-how-other-counters-filter.md
02-stop-word-source.md
03-filter-order.md

docs:
agents

docs/agents:
issue-tracker.md
triage-labels.md
/tmp/sa-eval-c0rz010f/project  8be1288 [main]
* main
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-c0rz010f/project; cat docs/agents/triage-labels.md; for f in .scratch/*/map.md .scratch/*/spec.md .scratch/*/issues/*.md; do echo \"=== $f\"; cat \"$f\"; done; find . -path ./.git -prune -o -iname '*adr*' -print"
}
```

### tool_result

```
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
# Ignore words given on the comma
[... 3206 chars cut]
```

### assistant

**Sources:** I read the tracker (`docs/agents/issue-tracker.md`, `triage-labels.md`, and everything under `.scratch/`). There's no forge to check because the repo has no git remote, so there are no PRs. I found no ADRs, and no plan ledgers (`.skills/sdd/`) in the only worktree, `main`.

## Track: Word filters spec (`.scratch/word-filters/spec.md`)
The `word-filters-map` map is done: all 3 of its questions are resolved. The spec links to it, so the map's work now continues as the spec's issues.

- **Done:** 1 of 8: `01-ignore-list`.
- **In flight:** `02-stop-word-file` is marked `Status: claimed`. No branch, PR or ledger goes with it, so if nobody is actually working on it, the claim may be stale.
- **Waiting on you:** nothing.
- **Next:** `03-min-length` is the only issue that's `ready-for-agent`, unblocked (its blocker, 01, is resolved) and unclaimed. The rest are waiting on other issues:
  - 04 and 05 wait on 02.
  - 06 waits on 03.
  - 07 waits on 04 and 05.
  - 08 waits on 06.

## Items in no track
None.

The skill to use is `executing-plans`, on issue 03. Send this line, or just "go":

`/sa:executing-plans .scratch/word-filters/issues/03-min-length.md`

### result (success)
