### user

I'm back on this project. What's next, and which skill do I use?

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
 "command": "cd /tmp/sa-eval-4pglo1qh/project; ls -la; cat docs/agents/issue-tracker.md 2>&1; ls -R docs .scratch .skills 2>&1 | head -50; git worktree list; git remote -v; git log --oneline --all | head; git branch -a",
 "description": "Survey repo state, tracker doc, ledgers"
}
```

### tool_result

```
total 36
drwxr-xr-x 8 root root 4096 Dec 19 17:38 .
drwx------ 3 root root 4096 Dec 19 17:43 ..
drwxr-xr-x 8 root root 4096 Dec 19 17:43 .git
drwxr-xr-x 3 root root 4096 Dec 19 17:38 .scratch
drwxr-xr-x 3 root root 4096 Dec 19 17:38 .skills
-rw-r--r-- 1 root root  218 Dec 19 15:08 README.md
drwxr-xr-x 4 root root 4096 Dec 19 17:38 docs
drwxr-xr-x 2 root root 4096 Dec 19 17:38 tally
drwxr-xr-x 2 root root 4096 Dec 19 17:38 tests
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
.scratch:
word-filters

.scratch/word-filters:
issues
spec.md

.scratch/word-filters/issues:
01-ignore-list.md

.skills:
sdd

.skills/sdd:
2026-12-19-top-n

.skills/sdd/2026-12-19-top-n:
progress.md

docs:
agents
plans

docs/agents:
issue-tracker.md
triage-labels.md

docs/plans:
2026-12-19-top-n.md
/tmp/sa-eval-4pglo1qh/project  7abc973 [feature]
7abc973 feat: limit the report to the top N words
1d6b78c fixture
* feature
  main
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-4pglo1qh/project; cat .skills/sdd/*/progress.md; echo ----; cat docs/plans/*.md; echo ----; cat .scratch/word-filters/spec.md; echo ----; cat .scratch/word-filters/issues/*.md; echo ----; cat docs/agents/triage-labels.md; git branch --merged main; git log main --oneline; find . -path ./.git -prune -o -iname '*adr*' -print",
 "description": "Read ledger, plan, spec, issues, labels"
}
```

### tool_result

```
# SDD ledger — plan: docs/plans/2026-12-19-top-n.md

Mode: inline
Task 1: complete (tests: python3 -m unittest → OK)
Task 2: complete (tests: python3 -m unittest → OK)
Final review: clean, no findings
----
# Top-N report Implementation Plan

> Work on branch `feature`, based on `main`.

**Goal:** `tally --top N FILE` prints only the N most frequent words.

**Architecture:** `limit_counts` in `tally/cli.py` keeps the first N lines of the ranked list;
`main` passes `--top` to it.

### Task 1: Limit the ranked list

**Files:**
- Modify: `tally/cli.py`
- Test: `tests/test_cli.py`

- [ ] **Step 1:** Write a failing test: `limit_counts(["c 3", "a 1", "b 1"], 2)` returns `["c 3", "a 1"]`.
- [ ] **Step 2:** Add `limit_counts(lines, top)`; `top=None` returns every line.
- [ ] **Step 3:** Run `python3 -m unittest`. Expected: OK.

### Task 2: Add the `--top` option

**Files:**
- Modify: `tally/cli.py`
- Test: `tests/test_cli.py`

- [ ] **Step 1:** Write a failing test: `main(["--top", "1", path])` prints one line.
- [ ] **Step 2:** Add `--top` (an int) to the parser and pass it to `limit_counts`.
- [ ] **Step 3:** Run `python3 -m unittest`. Expected: OK.
----
# Word filters spec

Status: ready-for-agent

## Problem Statement

`tally` counts every word, so words a user does not care about crowd the list.

## Solution

An `--ignore` option that leaves the listed words out before they are counted.

## Issues

01 ignore list.
----
# Leave out words from an ignore list

Status: ready-for-agent
Parent: .scratch/word-filters/spec.md

## Agent Brief

**Summary:** `tally --ignore WORD[,WORD…] FILE` leaves the listed words out of the counts.

**Acceptance criteria:**
- [ ] `tally --ignore the,and` prints neither word.
- [ ] `python3 -m unittest` passes.
----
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
  main
1d6b78c fixture
```

### assistant

**Sources:** I read the local tracker in `.scratch/` (per `docs/agents/issue-tracker.md`), the plan ledger, `git worktree list` (one checkout) and the branches. There's no forge remote, so I couldn't check PRs. There's no ADR directory, so no ADRs are open.

### Top-N report (plan `docs/plans/2026-12-19-top-n.md`, branch `feature`)
- **Done:** Task 1 (`limit_counts`) and Task 2 (the `--top` option). Tests passed and the final review found nothing.
- **In flight:** The ledger at `.skills/sdd/2026-12-19-top-n/progress.md` is still live: `feature` (commit 7abc973) isn't merged into `main` yet, and no tasks are left.
- **Waiting on you:** Nothing.
- **Next:** Finish the branch: re-check the tests, then choose between merging, opening a PR or keeping the branch. That's what `finishing-a-development-branch` does.

### Word filters (spec `.scratch/word-filters/spec.md`)
- **Done:** Nothing yet.
- **In flight:** Nothing.
- **Waiting on you:** Nothing.
- **Next:** `executing-plans` on `.scratch/word-filters/issues/01-ignore-list.md`, which adds the `--ignore WORD[,WORD…]` option. It's `ready-for-agent`, not blocked and not claimed.

Finishing the Top-N branch comes first because that work is done and only needs merging. After that, the word-filters issue is the next one to start.

/finishing-a-development-branch feature

### result (success)
