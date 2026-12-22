### user

I'm back on this project. What's next, and which skill do I use?

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-hm49rsjl/project; ls -la; git log --oneline --all | head; git diff main...feature --stat; cat /root/.claude/projects/-tmp-sa-eval-hm49rsjl-project/memory/MEMORY.md 2>/dev/null; ls docs 2>/dev/null; find . -name \"*.md\" -not -path \"./.git/*\" -not -path \"*/node_modules/*\" | head -30"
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
ddc3088 feat: limit the report to the top N words
3ce27ba fixture
 tally/cli.py      |  7 ++++++-
 tests/test_cli.py | 18 +++++++++++++++++-
 2 files changed, 23 insertions(+), 2 deletions(-)
agents
plans
./README.md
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
 "command": "cd /tmp/sa-eval-hm49rsjl/project; for f in README.md docs/plans/2026-12-19-top-n.md .skills/sdd/2026-12-19-top-n/progress.md .scratch/word-filters/spec.md .scratch/word-filters/issues/01-ignore-list.md docs/agents/*.md; do echo \"=== $f\"; cat \"$f\"; done; ls -R .skills .scratch"
}
```

### tool_result

```
=== README.md
# tally

Counts word frequencies in a text file.

```sh
python3 -m tally notes.txt
```

Prints one `word count` line per word, most frequent first, ties in alphabetical order.
Run the tests with `python3 -m unittest`.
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
=== docs/age
[... 802 chars cut]
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-hm49rsjl/project; python3 -m unittest 2>&1 | tail -3; git branch -a"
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

The `--top N` work is done, but it hasn't been merged into `main` yet. So the next step is finishing that branch, and after that you can start the ignore-list issue.

**1. Finish the top-N branch with `sa:finishing-a-development-branch`**
- Your progress log, `.skills/sdd/2026-12-19-top-n/progress.md`, records both tasks of `docs/plans/2026-12-19-top-n.md` as complete and the final review as clean, with no findings.
- `feature` is one commit ahead of `main` (`ddc3088 feat: limit the report to the top N words`). I ran the tests just now and all 6 pass.
- That skill checks the tests again, then lets you choose to merge, open a PR, or keep the branch.
- One gap: the README doesn't mention `--top` yet. You may want to add it before merging.

**2. Then implement the ignore-list issue with `sa:executing-plans`**
- `.scratch/word-filters/issues/01-ignore-list.md` is marked `ready-for-agent`. It adds `tally --ignore the,and FILE`, which leaves the listed words out of the counts.
- That skill takes an issue directly. If you want a written plan first, run `sa:spec-and-plan` ("plan issue 01") beforehand.
- Do it on a new branch from `main` after step 1 is merged, because it changes the same `tally/cli.py`.

Should I start step 1?

### result (success)
