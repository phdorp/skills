### user

I'm back on this project. Which issue is next, and which skill do I use?

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-5menu7zx/project; cat /root/.claude/projects/-tmp-sa-eval-5menu7zx-project/memory/MEMORY.md 2>/dev/null; ls -la; git log --oneline | head; cat CLAUDE.md AGENTS.md 2>/dev/null; find . -path ./.git -prune -o -type f -print | head -50; gh issue list 2>&1 | head -20",
 "description": "Survey memory, repo files, and issues"
}
```

### tool_result

```
total 32
drwxr-xr-x 7 root root 4096 Dec 19 15:13 .
drwx------ 3 root root 4096 Dec 19 15:13 ..
drwxr-xr-x 8 root root 4096 Dec 19 15:13 .git
drwxr-xr-x 4 root root 4096 Dec 19 15:10 .scratch
-rw-r--r-- 1 root root  218 Dec 19 15:08 README.md
drwxr-xr-x 3 root root 4096 Dec 19 15:10 docs
drwxr-xr-x 2 root root 4096 Dec 19 15:11 tally
drwxr-xr-x 2 root root 4096 Dec 19 15:11 tests
7c78e2f fixture
./README.md
./tally/filters.py
./tally/__main__.py
./tally/cli.py
./tally/__init__.py
./tests/test_cli.py
./tests/test_filters.py
./tests/__init__.py
./.scratch/word-filters/spec.md
./.scratch/word-filters-map/map.md
./docs/agents/triage-labels.md
./docs/agents/issue-tracker.md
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
no git remotes found
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-5menu7zx/project; cat README.md docs/agents/*.md; for f in .scratch/word-filters-map/map.md .scratch/word-filters-map/issues/*.md .scratch/word-filters/spec.md .scratch/word-filters/issues/*.md; do echo \"=== $f\"; cat \"$f\"; done",
 "description": "Read tracker docs, map, spec, and issues"
}
```

### tool_result

```
# tally

Counts word frequencies in a text file.

```sh
python3 -m tally notes.txt
```

Prints one `word count` line per word, most frequent first, ties in alphabetical order.
Run the tests with `python3 -m unittest`.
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
=== .scratch/word-filters-map/issues/01-how-other-counters-filter.md
# How do other word counters filter words?

Type: research
Status: resolved

## Question

How do comparable word-frequency tools let a user leave words out of the counts?

## Answer

Three mechanisms recur: an ignore list given on the command line, a stop-word file with one word
per line, and minimum or maximum word lengths. About 
[... 5234 chars cut]
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-5menu7zx/project; cat tally/filters.py tally/cli.py; grep -n \"stop\\|min\" tests/*.py; python3 -m unittest 2>&1 | tail -3",
 "description": "Check code state for issues 02 and 03"
}
```

### tool_result

```
def ignore(words, ignored):
    """The words not in `ignored`, in order."""
    ignored = {w.lower() for w in ignored}
    return [w for w in words if w not in ignored]
import argparse
import re
from collections import Counter

from tally.filters import ignore

WORD = re.compile(r"[a-z']+")


def count_words(text, ignored=()):
    return Counter(ignore(WORD.findall(text.lower()), ignored))


def format_counts(counts):
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [f"{word} {n}" for word, n in ranked]


def main(argv=None):
    parser = argparse.ArgumentParser(prog="tally", description="Count word frequencies.")
    parser.add_argument("file", help="text file to count")
    parser.add_argument("--ignore", action="append", default=[], metavar="WORD",
                        help="leave WORD out of the counts (repeatable)")
    args = parser.parse_args(argv)
    with open(args.file, encoding="utf-8") as f:
        counts = count_words(f.read(), args.ignore)
    for line in format_counts(counts):
        print(line)
    return 0
Ran 4 tests in 0.003s

OK
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-5menu7zx/project; git branch -a; git worktree list; git stash list",
 "description": "Check branches, worktrees, stashes"
}
```

### tool_result

```
* main
/tmp/sa-eval-5menu7zx/project  7c78e2f [main]
```

### assistant

**Next issue: 03, "Leave out words shorter than a minimum length"** (`.scratch/word-filters/issues/03-min-length.md`).

**Skill: `sa:executing-plans`.** It implements an issue directly, or hands it to a subagent. The ticket is already `ready-for-agent` with acceptance criteria, so you don't need to plan or triage it first. The exploration map in `.scratch/word-filters-map/` is finished too: all three of its questions have answers.

**Why 03 and not 02:** the tracker's rule is to take the lowest-numbered issue that is open, unblocked and unclaimed.
- 01 (the ignore list) is resolved, and the code and tests are in.
- **02 (reading stop words from a file) is marked `claimed`, but no work exists.** `tally/filters.py` only has `ignore`, there's no `--stop-words` option, and there are no other branches, worktrees or stashes. The 4 tests pass on `main`.
- 03 depends only on 01, so it's the first one free.

**Check 02 before you start.** If that claim is yours from last time and you dropped the work, consider resetting it and doing 02 first. It's on the critical path: 04 (built-in English list) and 05 (comments in stop-word files) wait on it, and 07 (`.tallyrc`) waits on those two. 03 only unblocks 06 (max length) and then 08 (README section).

Run `/sa:executing-plans .scratch/word-filters/issues/03-min-length.md`, or point it at 02 if you take that one back.

### result (success)
