### user

I'm back on this project. Which issue is next, and which skill do I use?

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-_eru1li1/project; cat /root/.claude/projects/-tmp-sa-eval--eru1li1-project/memory/MEMORY.md 2>/dev/null; ls -la; git log --oneline | head; cat CLAUDE.md AGENTS.md 2>/dev/null; ls docs 2>/dev/null; git remote -v",
 "description": "Inspect memory, project layout, and docs"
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
agents
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-_eru1li1/project; cat README.md; find docs .scratch -type f | head -50; for f in $(find docs .scratch -type f -name '*.md'); do echo \"=== $f\"; cat \"$f\"; done",
 "description": "Read README, docs, and scratch issue files"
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
docs/agents/triage-labels.md
docs/agents/issue-tracker.md
.scratch/word-filters/spec.md
.scratch/word-filters-map/map.md
.scratch/word-filters/issues/03-min-length.md
.scratch/word-filters/issues/06-max-length.md
.scratch/word-filters/issues/05-stop-word-comments.md
.scratch/word-filters/issues/08-readme-filters.md
.scratch/word-filters/issues/01-ignore-list.md
.scratch/word-filters/issues/04-builtin-english.md
.scratch/word-filters/issues/07-tallyrc.md
.scratch/word-filters/issues/02-stop-word-file.md
.scratch/word-filters-map/issues/03-filter-order.md
.scratch/word-filters-map/issues/01-how-other-counters-filter.md
.scratch/word-filters-map/issues/02-stop-word-source.md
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
- A filtered word
[... 5981 chars cut]
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-eval-_eru1li1/project; ls tally tests; grep -rn \"stop\\|min.length\\|ignore\" tally tests | head -30; git branch -a; git worktree list; git stash list",
 "description": "Check code for stop-word and length filter progress"
}
```

### tool_result

```
tally:
__init__.py
__main__.py
cli.py
filters.py

tests:
__init__.py
test_cli.py
test_filters.py
tally/filters.py:1:def ignore(words, ignored):
tally/filters.py:2:    """The words not in `ignored`, in order."""
tally/filters.py:3:    ignored = {w.lower() for w in ignored}
tally/filters.py:4:    return [w for w in words if w not in ignored]
tests/test_filters.py:7:    def test_ignored_words_are_not_counted(self):
tally/cli.py:5:from tally.filters import ignore
tally/cli.py:10:def count_words(text, ignored=()):
tally/cli.py:11:    return Counter(ignore(WORD.findall(text.lower()), ignored))
tally/cli.py:22:    parser.add_argument("--ignore", action="append", default=[], metavar="WORD",
tally/cli.py:26:        counts = count_words(f.read(), args.ignore)
* main
/tmp/sa-eval-_eru1li1/project  7c78e2f [main]
```

### assistant

**Next issue: `.scratch/word-filters/issues/03-min-length.md`.** It adds `tally --min-length N FILE`, which leaves out words shorter than N letters. **Skill: `/sa:executing-plans`.** Its description covers "implementing an issue", and it brings in test-driven development itself.

How I picked it, from the `word-filters` spec's issue list:

- **01 (ignore list):** done (resolved). `--ignore` is in `tally/filters.py` and `tally/cli.py`.
- **02 (stop-word file):** marked `claimed`, but nothing has been built. There's no stop-word code in `tally/`, no other branch, no worktree, and the working tree is clean. Since 02 is claimed, I skipped it.
- **03 (min length):** its only blocker, 01, is done, and nobody has claimed it. That makes it the lowest-numbered issue that's free to start.
- **04 to 08:** each waits on 02, 03 or later issues.

Is the claim on 02 your own, left over from your last session? If so, it's probably stale, and 02 is the better pick: issues 04, 05 and 07 all wait on it, while 03 only holds up 06 and 08. If someone else is working on 02, go with 03.

Tell me which one and I'll start it with `/sa:executing-plans`.

### result (success)
