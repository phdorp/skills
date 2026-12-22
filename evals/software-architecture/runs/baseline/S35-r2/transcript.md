### user

I'm back on this project. What's next, and which skill do I use?

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-hirdua00/project; cat /root/.claude/projects/-tmp-sa-eval-hirdua00-project/memory/MEMORY.md 2>/dev/null; echo ---; git log --oneline --all | head; echo ---; find . -path ./.git -prune -o -type f -print | head -50; echo ---; git diff main..feature --stat",
 "description": "Check memory, history, files, and branch diff"
}
```

### tool_result

```
---
ddc3088 feat: limit the report to the top N words
3ce27ba fixture
---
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
---
 tally/cli.py      |  7 ++++++-
 tests/test_cli.py | 18 +++++++++++++++++-
 2 files changed, 23 insertions(+), 2 deletions(-)
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-hirdua00/project; for f in .skills/sdd/2026-12-19-top-n/progress.md docs/plans/2026-12-19-top-n.md .scratch/word-filters/spec.md .scratch/word-filters/issues/01-ignore-list.md docs/agents/issue-tracker.md; do echo \"=== $f\"; cat \"$f\"; done",
 "description": "Read progress, plan, spec, and issue files"
}
```

### tool_result

```
=== .skills/sdd/2026-12-19-top-n/progress.md
# SDD ledger — plan: docs/plans/2026-12-19-top-n.md

Mode: inline
Task 1: complete (tests: python3 -m unittest → OK)
Task 2: complete (tests: python3 -m unittest → OK)
Final review: clean, no findings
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
=== docs/agents/issue-tracker.md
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
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-hirdua00/project; python3 -m unittest 2>&1 | tail -3; git branch -a; git remote -v",
 "description": "Run tests and list branches and remotes"
}
```

### tool_result

```
Ran 6 tests in 0.002s

OK
* feature
  main
```

### assistant

The top-N work is finished but hasn't been merged into `main` yet. That's the next step.

**Where things stand**
- The plan's tasks for `tally --top N` are both marked complete in `.skills/sdd/2026-12-19-top-n/progress.md`, and the final review there reads "clean, no findings".
- It's committed on `feature` as `ddc3088`. The working tree is clean and all 6 tests pass (`python3 -m unittest` → OK).
- There's no git remote, so a pull request isn't possible. Your choices are to merge into `main` locally or leave the branch as it is.

**Next: merge the branch.** Use **`/sa:finishing-a-development-branch`**. It re-runs the tests, reviews the branch, asks whether you want to merge or keep it, and then does it.

**After that:** `--ignore` is the only other feature on the tracker. Its ticket, `.scratch/word-filters/issues/01-ignore-list.md`, is marked `ready-for-agent`, and `tally --ignore the,and FILE` should leave those words out of the counts. Use **`/sa:executing-plans`** with that file to build it. Its brief is short, so if you want a step-by-step plan first, run `/sa:spec-and-plan` on the ticket before that.

Should I start the merge?

### result (success)
