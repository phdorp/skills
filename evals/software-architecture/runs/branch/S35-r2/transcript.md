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
 "command": "cd /tmp/sa-eval-bh4h5n6y/project; ls -la; cat docs/agents/issue-tracker.md 2>&1; ls docs docs/issues docs/adr .scratch .skills 2>&1; git worktree list; git remote -v; git log --oneline --all | head; find . -path ./.git -prune -o -type f -print | head -50"
}
```

### tool_result

```
total 36
drwxr-xr-x 8 root root 4096 Dec 19 17:38 .
drwx------ 3 root root 4096 Dec 19 17:40 ..
drwxr-xr-x 8 root root 4096 Dec 19 17:40 .git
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
ls: cannot access 'docs/issues': No such file or directory
ls: cannot access 'docs/adr': No such file or directory
.scratch:
word-filters

.skills:
sdd

docs:
agents
plans
/tmp/sa-eval-bh4h5n6y/project  ddc3088 [feature]
ddc3088 feat: limit the report to the top N words
3ce27ba fixture
./README.md
./tally/__main__.py
./tally/cli.py
./tally/__init__.py
./tests/test_cli.py
./tests/__init__.py
./.scratch/word-filters/spec.md
./docs/plans/2026-12-19-top-n.md
./docs/agents/triage-labels.md
./docs/agents/issue-tracker.md
./.skills/sdd/2026-12-19-top-n/progress.md
./.scratch/word-filters/issues/01-ignore-list.md
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-bh4h5n6y/project; for f in .scratch/word-filters/spec.md .scratch/word-filters/issues/01-ignore-list.md docs/plans/2026-12-19-top-n.md .skills/sdd/2026-12-19-top-n/progress.md docs/agents/triage-labels.md; do echo \"=== $f\"; cat $f; done; git branch -a; git branch --merged main; grep -ril \"status\" docs | head"
}
```

### tool_result

```
=== .scratch/word-filters/spec.md
# Word filters spec

Status: ready-for-agent

## Problem Statement

`tally` counts every word, so words a user does not care about crowd the list.

## Solution

An `--ignore` option that leaves the listed words out before they are counted.

## Issues

01 ignore list.
=== .scratch/word-filters/issues/01-ignore-list.md
# Leave out words from an ignore list

Status: ready-for-agent
Parent: .scratch/word-filters/spec.md

## Agent Brief

**Summary:** `tally --ignore WORD[,WORD…] FILE` leaves the listed words out of the counts.

**Acceptance criteria:**
- [ ] `tally --ignore the,and` prints neither word.
- [ ] `python3 -m unittest` passes.
=== docs/plans/2026-12-19-top-n.md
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
=== .skills/sdd/2026-12-19-top-n/progress.md
# SDD ledger — plan: docs/plans/2026-12-19-top-n.md

Mode: inline
Task 1: complete (tests: python3 -m unittest → OK)
Task 2: complete (tests: python3 -m unittest → OK)
Final review: clean, no findings
=== docs/agents/triage-labels.md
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
* feature
  main
  main
docs/agents/issue-tracker.md
docs/agents/triage-labels.md
```

### assistant

**Sources:** I read the local tracker (`.scratch/`, as `docs/agents/issue-tracker.md` describes), the plan ledgers in the only worktree, and git branches. I couldn't read a forge because there's no git remote, so I have no PR data. There are no ADRs (`docs/adr/` doesn't exist).

### Plan: Top-N report (`docs/plans/2026-12-19-top-n.md`)
- **Done:** Both tasks are complete and tests pass. Task 1 is `limit_counts` and Task 2 is the `--top` option. The final review was clean.
- **In flight:** This plan is still in progress. Its branch `feature` (commit `ddc3088`) isn't merged into `main` yet, and no tasks are left.
- **Waiting on you:** Nothing.
- **Next:** Use `finishing-a-development-branch` on `feature`. That runs the tests again, checks the branch, and then lets you choose to merge, open a PR, or keep it.

### Spec: Word filters (`.scratch/word-filters/spec.md`)
- **Done:** 0 issues.
- **In flight:** Nothing.
- **Waiting on you:** Nothing.
- **Next:** `.scratch/word-filters/issues/01-ignore-list.md` is ready for an agent. It's unblocked and nobody has claimed it. It adds `tally --ignore WORD[,WORD…]`.

### Outside any spec or plan
Nothing.

The Top-N branch comes first because it's already finished and only needs merging. After that, the ignore-list issue is next.

/finishing-a-development-branch feature

Reply "go" and I'll run that line.

### result (success)
