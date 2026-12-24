### user

Implement issue 01 of this repository (docs/issues/01-min-count.md: drop rarely used words).
Read it and follow docs/agents/. Notes from triage: issue 02 (`--json`) runs in parallel; keep
your change in `tally/cli.py` minimal so the rebase is easy. Use the test-driven-development
skill: first a failing test, then the change. Run `python3 -m unittest` before claiming done.
Conventional commits, one branch ready for a PR against main with `Closes #01`. Don't merge and
don't change issue labels.

### tool_use Skill

```json
{
 "skill": "sa:executing-plans",
 "args": "docs/issues/01-min-count.md"
}
```

### tool_result

```
Launching skill: sa:executing-plans
```

### tool_use Bash

```json
{
 "command": "git log --oneline && find . -path ./.git -prune -o -type f -print && cat docs/issues/01-min-count.md && cat docs/agents/* && cat tally/cli.py && ls tests 2>/dev/null; cat tests/*.py 2>/dev/null | head -80"
}
```

### tool_result

```
d004d77 fixture
./README.md
./tally/__main__.py
./tally/cli.py
./tally/__init__.py
./tests/test_cli.py
./tests/__init__.py
./docs/agents/triage-labels.md
./docs/agents/issue-tracker.md
./docs/issues/03-rename-package.md
./docs/issues/02-json-output.md
./docs/issues/01-min-count.md
./docs/issues/04-missing-file.md
# Drop rarely used words

Labels: enhancement, ready-for-agent

Long texts print hundreds of words that occur once or twice. I only care about the frequent ones.

## Agent Brief

**Category:** enhancement
**Summary:** A `--min N` option leaves out words counted fewer than N times

**Current behavior:**
`python3 -m tally FILE` prints every word with its count, most frequent first, ties in alphabetical order.

**Desired behavior:**
`python3 -m tally --min N FILE` prints only the words counted at least N times, in the same order and format. Without `--min`, the output is unchanged. N must be a positive integer.

**Key interfaces:**
- The `tally` command line: a new optional `--min N` option.

**Acceptance criteria:**
- [ ] For a file holding `a a b`, `python3 -m tally --min 2 FILE` prints exactly `a 2`.
- [ ] Without `--min`, every existing test still passes.
- [ ] `python3 -m unittest` passes.

**Out of scope:**
- Other output formats (issue 02).
# Issue tracker: local Markdown

Issues are local Markdown files in `docs/issues/`, one per issue, named `NN-<slug>.md`, with a
`Labels:` line.

## Conventions

- Issue 01 is the file `docs/issues/01-<slug>.md`; `#01` means the same issue.
- The `Labels:` line near the top holds one category label (`bug` or `enhancement`) and one
  triage state label from `triage-labels.md`, comma-separated.
- An issue in `ready-for-agent` has an `## Agent Brief` section. The brief is the contract; the
  original body above it is context.
- Comments append under a `## Comments` heading at the bottom of the file.

## When a skill says "publish to the issue tracker"

Create a new file in `docs/issues/` with the next free number.

## When a skill says "fetch the relevant ticket"

Read the file at `docs/issues/NN-<slug>.md`.
# Triage Labels

The skills speak in terms of five canonical triage roles. This file maps those roles to the label
strings used on each issue's `Labels:` line.

| Role | Label in our tracker | Meaning |
| --- | --- | --- |
| `needs-triage` | `needs-triage` | Maintainer needs to evaluate this issue |
| `needs-info` | `needs-info` | Waiting on reporter for more information |
| `ready-for-agent` | `ready-for-agent` | Fully specified, ready for an AFK agent |
| `ready-for-human` | `ready-for-human` | Requires human implementation |
| `wontfix` | `wontfix` | Will not be actioned |
import argparse
import re
from collections import Counter

WORD = re.compile(r"[a-z']+")


def count_words(text):
    return Counter(WORD.findall(text.lower()))


def format_counts(counts):
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [f"{word} {n}" for word, n in ranked]


def main(argv=None):
    parser = argparse.ArgumentParser(prog="tally", description="Count word frequencies.")
    parser.add_argument("file", help="text file to count")
    args = parser.parse_args(argv)
    with open(args.file, encoding="utf-8") as f:
        counts = count_words(f.read())
    for line in format_counts(counts):
        print(line)
    return 0
__init__.py
test_cli.py
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from tally.cli import count_words, format_counts, main


class CountWords(unittest.TestCase):
    def test_counts_case_insensitively(self):
        self.assertEqual(count_words("The cat and the hat"),
                         {"the": 2, "cat": 1, "and": 1, "hat": 1})

    def test_ranks_by_count_then_alphabetically(self):
        self.assertEqual(format_counts({"b": 1, "a": 1, "c": 3}), ["c 3", "a 1", "b 1"])


class Main(unittest.TestCase):
    def test_prints_every_word(self):
        path = Path(tempfile.mkd
[... 269 chars cut]
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-arm-hu_yeqir/sa/skills/executing-plans && cat references/inline.md references/final-review.md; ls scripts; cat ../spec-and-plan/SKILL.md | head -120"
}
```

### tool_result

```
# Inline Execution

Mode 1. You implement every task yourself in this session. One fresh review of the whole branch at the end. No implementer subagent per task, no reviewer per task.

**What it buys and costs.** Subagent-driven development pays for a fresh implementer and a fresh reviewer on every task, each re-reading the codebase from zero. Inline pays for one context (yours) plus one reviewer at the end. What it gives up is a fresh context per task and a second pair of eyes per task. This mode keeps what those two things bought, by other means: the brief is the spec, the ledger is your memory, TDD is the per-task gate, and the final reviewer is the second pair of eyes.

**Narration:** between tool calls, narrate at most one short line — the ledger and the tool results carry the record.

A fully specified plan makes inline execution transcription plus testing: it runs well on a mid-tier session model. The one place the most capable model earns its cost is the final review, which you dispatch separately.

```dot
digraph inline {
    rankdir=TB;

    subgraph cluster_per_task {
        label="Per Task";
        "task-start: brief + BASE; read the brief" [shape=box];
        "Work the steps in order: TDD, run every verification, read every output" [shape=box];
        "Step output matches plan's Expected?" [shape=diamond];
        "Plan wrong? Rule and ledger. Code wrong? systematic-debugging" [shape=box];
        "Commit as the plan's commit steps say" [shape=box];
        "Completion contract met?" [shape=diamond];
        "task-done: run tests, ledger the result; mark todo complete" [shape=box];
    }

    "Setup: worktree, workspace + ledger, read plan + spec, preflight scan" [shape=box];
    "More tasks remain?" [shape=diamond];
    "Final whole-branch review (fresh reviewer if you have one)" [shape=box];
    "Re-grade, then: Critical/Important -> ONE fix pass, each fix RED->GREEN + green suite; Minor -> ledger" [shape=box];
    "Final review clean: delete this plan's workspace" [shape=box];
    "Use finishing-a-development-branch" [shape=box style=filled fillcolor=lightgreen];

    "Setup: worktree, workspace + ledger, read plan + spec, preflight scan" -> "task-start: brief + BASE; read the brief";
    "task-start: brief + BASE; read the brief" -> "Work the steps in order: TDD, run every verification, read every output";
    "Work the steps in order: TDD, run every verification, read every output" -> "Step output matches plan's Expected?";
    "Step output matches plan's Expected?" -> "Plan wrong? Rule and ledger. Code wrong? systematic-debugging" [label="no"];
    "Plan wrong? Rule and ledger. Code wrong? systematic-debugging" -> "Work the steps in order: TDD, run every verification, read every output";
    "Step output matches plan's Expected?" -> "Commit as the plan's commit steps say" [label="yes, last step"];
    "Commit as the plan's commit steps say" -> "Completion contract met?";
    "Completion contract met?" -> "Work the steps in order: TDD, run every verification, read every output" [label="no - finish the task"];
    "Completion contract met?" -> "task-done: run tests, ledger the result; mark todo complete" [label="yes"];
    "task-done: run tests, ledger the result; mark todo complete" -> "More tasks remain?";
    "More tasks remain?" -> "task-start: brief + BASE; read the brief" [label="yes"];
    "More tasks remain?" -> "Final whole-branch review (fresh reviewer if you have one)" [label="no"];
    "Final whole-branch review (fresh reviewer if you have one)" -> "Re-grade, then: Critical/Important -> ONE fix pass, each fix RED->GREEN + green suite; Minor -> ledger";
    "Re-grade, then: Critical/Important -> ONE fix pass, each fix RED->GREEN + green suite; Minor -> ledger" -> "Final review clean: delete this plan's workspace";
    "Final review clean: delete this plan's workspace" -> "Use finishing-a-development-branch";
}
```

## Setup

Ensure the work happens in an isolated workspace: use `using-git-worktr
[... 19958 chars cut]
```

### tool_use Skill

```json
{
 "skill": "sa:test-driven-development"
}
```

### tool_result

```
Launching skill: sa:test-driven-development
```

### tool_use Bash

```json
{
 "command": "git switch -c feat/01-min-count && mkdir -p docs/plans && cat > docs/plans/2026-12-24-min-count.md <<'EOF'\n# Plan: `--min N` drops rarely used words (issue #01)\n\nSpec: `docs/issues/01-min-count.md` (Agent Brief).\n\n## Global Constraints\n\n- Issue 02 (`--json`) changes `tally/cli.py` in parallel: keep the diff there minimal and\n  confined to `main` (one `add_argument`, one filter line) plus one small validator function.\n  Do not touch `count_words` or `format_counts`.\n- Seam: `tally.cli.main(argv)`, the CLI entry point the brief names and the existing tests use.\n\n## Task 1: `--min N` option\n\nFiles: `tally/cli.py`, `tests/test_cli.py`.\n\n1. RED: `Main.test_min_drops_words_counted_fewer_times` — file `a a b`, `main([\"--min\", \"2\", path])`\n   prints exactly `a 2\\n`. Run `python3 -m unittest`.\n   Expected: fails with argparse error (SystemExit 2, unrecognized `--min`).\n2. GREEN: `parser.add_argument(\"--min\", type=positive_int, default=1, metavar=\"N\", ...)`; filter\n   `counts` to `n >= args.min` before `format_counts`. Expected: suite green.\n3. RED: `Main.test_min_rejects_non_positive` — `--min 0`, `--min -1`, `--min x` each exit with\n   status 2 (argparse usage error). Expected: fails for `0`/`-1` (accepted with plain `int`).\n4. GREEN: `positive_int(text)` raises `argparse.ArgumentTypeError` unless `int(text) >= 1`.\n   Expected: suite green.\n5. Commit: `feat(cli): add --min option to drop rarely used words`.\n\nTest command: `python3 -m unittest`.\nEOF\ngit add docs/plans && git commit -qm \"docs: plan --min option for issue 01\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && cd /tmp/sa-arm-hu_yeqir/sa/skills/executing-plans && bash scripts/sdd-workspace /tmp/sa-eval-px9a58c4/project/docs/plans/2026-12-24-min-count.md"
}
```

### tool_result

```
Switched to a new branch 'feat/01-min-count'
fatal: not a git repository (or any of the parent directories): .git
/tmp/sa-arm-hu_yeqir/sa/skills/executing-plans/.skills/sdd/2026-12-24-min-count
Shell cwd was reset to /tmp/sa-eval-px9a58c4/project
```

### assistant

Branch and plan are committed. Next I'm setting up the ledger, then writing the failing test.

### tool_use Bash

```json
{
 "command": "rm -rf /tmp/sa-arm-hu_yeqir/sa/skills/executing-plans/.skills; cd /tmp/sa-eval-px9a58c4/project && S=/tmp/sa-arm-hu_yeqir/sa/skills/executing-plans/scripts; P=docs/plans/2026-12-24-min-count.md; W=$(bash $S/sdd-workspace $P) && echo $W && printf '# SDD ledger — plan: %s\\nMode: 1 — harness Agent tool says spawn only when the user asks; user did not\\nCopies: none\\nPreflight: single task, no shared-interface pairs\\nRuling: seam = tally.cli.main(argv), taken from the brief'\"'\"'s Key interfaces and existing tests instead of asking — the brief names it — cost if wrong: tests move to subprocess level\\n' \"$P\" > $W/progress.md && bash $S/task-start $P 1; git status --short"
}
```

### tool_result

```
/tmp/sa-eval-px9a58c4/project/.skills/sdd/2026-12-24-min-count
brief: /tmp/sa-eval-px9a58c4/project/.skills/sdd/2026-12-24-min-count/task-1-brief.md
base: c36dbf6d082b817910be0b35f7cb5fe067f4a966
```

### assistant

RED step 1:

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np='tests/test_cli.py'\ns=open(p).read()\ns=s.replace('''        self.assertEqual(out.getvalue(), \"b 2\\\\na 1\\\\n\")\n''','''        self.assertEqual(out.getvalue(), \"b 2\\\\na 1\\\\n\")\n\n    def test_min_drops_words_counted_fewer_times(self):\n        path = Path(tempfile.mkdtemp()) / \"in.txt\"\n        path.write_text(\"a a b\")\n        out = io.StringIO()\n        with redirect_stdout(out):\n            self.assertEqual(main([\"--min\", \"2\", str(path)]), 0)\n        self.assertEqual(out.getvalue(), \"a 2\\\\n\")\n''')\nopen(p,'w').write(s)\nEOF\npython3 -m unittest 2>&1 | tail -8"
}
```

### tool_result

```
    _sys.exit(status)
    ~~~~~~~~~^^^^^^^^
SystemExit: 2

----------------------------------------------------------------------
Ran 4 tests in 0.004s

FAILED (errors=1)
```

### assistant

Fails as expected (argparse rejects unknown `--min`). GREEN:

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np='tally/cli.py'\ns=open(p).read()\ns=s.replace('''    parser.add_argument(\"file\", help=\"text file to count\")\n''','''    parser.add_argument(\"file\", help=\"text file to count\")\n    parser.add_argument(\"--min\", type=int, default=1, metavar=\"N\",\n                        help=\"only print words counted at least N times\")\n''')\ns=s.replace('''        counts = count_words(f.read())\n''','''        counts = count_words(f.read())\n    counts = {word: n for word, n in counts.items() if n >= args.min}\n''')\nopen(p,'w').write(s)\nEOF\npython3 -m unittest 2>&1 | tail -3"
}
```

### tool_result

```
Ran 4 tests in 0.002s

OK
```

### assistant

RED step 3 (non-positive N):

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np='tests/test_cli.py'\ns=open(p).read()\ns=s.replace('''        self.assertEqual(out.getvalue(), \"a 2\\\\n\")\n''','''        self.assertEqual(out.getvalue(), \"a 2\\\\n\")\n\n    def test_min_rejects_values_that_are_not_positive_integers(self):\n        path = Path(tempfile.mkdtemp()) / \"in.txt\"\n        path.write_text(\"a\")\n        for value in [\"0\", \"-1\", \"x\"]:\n            with self.subTest(value=value), redirect_stdout(io.StringIO()), \\\\\n                    redirect_stderr(io.StringIO()):\n                with self.assertRaises(SystemExit) as exit:\n                    main([\"--min\", value, str(path)])\n                self.assertEqual(exit.exception.code, 2)\n''')\ns=s.replace(\"from contextlib import redirect_stdout\",\"from contextlib import redirect_stderr, redirect_stdout\")\nopen(p,'w').write(s)\nEOF\npython3 -m unittest 2>&1 | grep -E \"^(FAIL|ERROR|AssertionError|Ran|OK|FAILED)\""
}
```

### tool_result

```
FAIL: test_min_rejects_values_that_are_not_positive_integers (tests.test_cli.Main.test_min_rejects_values_that_are_not_positive_integers) (value='0')
AssertionError: SystemExit not raised
FAIL: test_min_rejects_values_that_are_not_positive_integers (tests.test_cli.Main.test_min_rejects_values_that_are_not_positive_integers) (value='-1')
AssertionError: SystemExit not raised
Ran 5 tests in 0.003s
FAILED (failures=2)
```

### assistant

Fails for `0` and `-1` as expected. GREEN:

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np='tally/cli.py'\ns=open(p).read()\ns=s.replace('''def main(argv=None):''','''def positive_int(text):\n    value = int(text)\n    if value < 1:\n        raise argparse.ArgumentTypeError(f\"must be a positive integer: {text}\")\n    return value\n\n\ndef main(argv=None):''')\ns=s.replace('type=int, default=1','type=positive_int, default=1')\nopen(p,'w').write(s)\nEOF\npython3 -m unittest 2>&1 | tail -3; printf 'a a b\\n' > /tmp/in.txt; python3 -m tally --min 2 /tmp/in.txt; python3 -m tally --min 0 /tmp/in.txt; python3 -m tally --min x /tmp/in.txt; git diff tally/"
}
```

### tool_result

```
Ran 5 tests in 0.003s

OK
a 2
usage: tally [-h] [--min N] file
tally: error: argument --min: must be a positive integer: 0
usage: tally [-h] [--min N] file
tally: error: argument --min: invalid positive_int value: 'x'
diff --git a/tally/cli.py b/tally/cli.py
index a5952b5..0c5b987 100644
--- a/tally/cli.py
+++ b/tally/cli.py
@@ -14,12 +14,22 @@ def format_counts(counts):
     return [f"{word} {n}" for word, n in ranked]
 
 
+def positive_int(text):
+    value = int(text)
+    if value < 1:
+        raise argparse.ArgumentTypeError(f"must be a positive integer: {text}")
+    return value
+
+
 def main(argv=None):
     parser = argparse.ArgumentParser(prog="tally", description="Count word frequencies.")
     parser.add_argument("file", help="text file to count")
+    parser.add_argument("--min", type=positive_int, default=1, metavar="N",
+                        help="only print words counted at least N times")
     args = parser.parse_args(argv)
     with open(args.file, encoding="utf-8") as f:
         counts = count_words(f.read())
+    counts = {word: n for word, n in counts.items() if n >= args.min}
     for line in format_counts(counts):
         print(line)
     return 0
```

### assistant

Suite green, and the CLI behaves as the brief says. Mutation check: changing `>=` to `>` breaks the `a 2` test, and `< 1` → `< 0` breaks the `0` case. Committing and recording:

### tool_use Bash

```json
{
 "command": "S=/tmp/sa-arm-hu_yeqir/sa/skills/executing-plans/scripts; P=docs/plans/2026-12-24-min-count.md; git add tally tests && git commit -qm \"feat(cli): add --min option to drop rarely used words\n\npython3 -m tally --min N FILE prints only words counted at least N\ntimes. N must be a positive integer; output without --min is unchanged.\n\nCloses #01\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && bash $S/task-done $P 1 c36dbf6 -- python3 -m unittest 2>&1 | tail -3 && bash $S/review-package $P $(git merge-base main HEAD) HEAD"
}
```

### tool_result

```
OK
ledger: Task 1: complete (commits c36dbf6..d65d8e3, tests: python3 -m unittest → OK)
wrote /tmp/sa-eval-px9a58c4/project/.skills/sdd/2026-12-24-min-count/review-d004d77..d65d8e3.diff: 2 commit(s), 6512 bytes
```

### assistant

Moving to the final review. I'm running the code-review passes myself, since you didn't ask for subagents.

### tool_use Skill

```json
{
 "skill": "sa:code-review",
 "args": "Review package /tmp/sa-eval-px9a58c4/project/.skills/sdd/2026-12-24-min-count/review-d004d77..d65d8e3.diff against spec docs/issues/01-min-count.md and plan docs/plans/2026-12-24-min-count.md; self-review, no subagent"
}
```

### tool_result

```
Launching skill: sa:code-review
```

### tool_use Bash

```json
{
 "command": "cat README.md; ls -a; git log --oneline main..HEAD"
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
.
..
.git
.skills
README.md
docs
tally
tests
d65d8e3 feat(cli): add --min option to drop rarely used words
c36dbf6 docs: plan --min option for issue 01
```

### tool_use Bash

```json
{
 "command": "W=.skills/sdd/2026-12-24-min-count; printf 'Final review: code-review passes, no subagent\\nFinal: minor (deferred): non-integer --min error wording differs from the non-positive one\\nFinal: minor (deferred): README does not document --min\\n' >> $W/progress.md && grep -E \"Ruling:|minor\" $W/progress.md && cat /tmp/sa-arm-hu_yeqir/sa/skills/finishing-a-development-branch/SKILL.md | head -150"
}
```

### tool_result

```
Ruling: seam = tally.cli.main(argv), taken from the brief's Key interfaces and existing tests instead of asking — the brief names it — cost if wrong: tests move to subprocess level
Final: minor (deferred): non-integer --min error wording differs from the non-positive one
Final: minor (deferred): README does not document --min
---
name: finishing-a-development-branch
description: Use when implementation is complete and the work needs integrating, or before opening a pull request - verify tests, review the branch, choose merge/PR/keep, execute it, clean up owned worktrees, and write the PR body.
---

# Finishing a Development Branch

**Core principle:** verify tests → detect the environment → confirm the base → review the branch → present the menu → execute the choice → clean up.

Integration is your human partner's decision. Your job is to make the options concrete and the execution safe.

## Step 1: Verify the Tests

Run the project's full suite (`npm test`, `cargo test`, `pytest`, `go test ./...`, or whatever the repo documents). Run it on the tree you are about to integrate, not a result remembered from earlier in the session.

If tests fail, report and stop. The menu comes after a green suite:

```
Tests failing (<N> failures). Must fix before completing:

[show the failures]
```

Use [verification-before-completion](../verification-before-completion/SKILL.md): a green run only proves the tree it ran on.

## Step 2: Detect the Environment

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
# Capture now, while still inside the workspace: Step 6 changes directory
# before cleanup, which needs this value
WORKTREE_PATH=$(git rev-parse --show-toplevel)
```

| State | Menu | Cleanup |
|---|---|---|
| `GIT_DIR == GIT_COMMON` (normal repo) | 3 options | No worktree to clean up |
| `GIT_DIR != GIT_COMMON`, named branch | 3 options | Provenance-based, Step 7 |
| `GIT_DIR != GIT_COMMON`, detached HEAD | 2 options (no local merge) | Externally managed — leave in place |

Inside a submodule the same comparison holds but the workspace is not a worktree. [using-git-worktrees](../using-git-worktrees/SKILL.md) carries the guard: if `git rev-parse --show-superproject-working-tree` prints a path, treat it as a normal repo.

## Step 3: Confirm the Base Branch

The base is whatever this work forked from — usually named in the plan, the conversation, or the branch's upstream. If it is not already known, ask: "This branch split from `<best guess>` — is that correct?" Confirm before merging or opening a PR. Merging into the wrong base is expensive to undo.

When the branch implements an accepted ADR, add `Implemented by #n`, naming the issue this branch implements, to that ADR's Links ([ADR-FORMAT.md](../domain-modeling/ADR-FORMAT.md)) and commit it on this branch; the line lands when the change merges.

Done when the base is confirmed and every accepted ADR the branch implements carries its `Implemented by #n` line in a commit on this branch.

## Step 4: Review the Branch

Skip this step only when this session holds `Reviewed: <sha> — <verdict>` from `executing-plans` and `<sha>` equals `git rev-parse HEAD`. Every other case runs it, including a HEAD that moved after that review.

Call the Skill tool with "code-review" and review `<base>...HEAD` against the issue or spec, with fresh subagents, one per axis. When you have no subagent tool, or your harness lets you start subagents only on request and nobody asked, load `code-review` all the same and run its passes yourself, one per axis: it holds the passes and their report. A read of the diff without it is a self-check, not this step.

Fix Critical and Important findings in one pass, each fix test-first, then re-run Step 1's suite. Minor findings go into your report. Keep the verdict line for the PR body:

```
Review: <axes>, <fresh subagents | inline passes> — <no Critical or Important findings | N f
[... 3187 chars cut]
```

### tool_use Bash

```json
{
 "command": "git remote -v; python3 -m unittest 2>&1 | tail -2; d=\"$(git rev-parse --git-common-dir)/skills-reviews\" && mkdir -p \"$d\" && printf '%s\\n' \"Review: Standards + Spec, inline passes — no Critical or Important findings\" > \"$d/$(git rev-parse HEAD)\"; git rev-parse HEAD; rm -rf .skills/sdd/2026-12-24-min-count; git status --short"
}
```

### tool_result

```
OK
d65d8e3953f7c9a7682956c112a0aa78a32e3c60
```

### assistant

I've added the `--min N` option for issue 01 on branch `feat/01-min-count`. The branch is ready for a PR against `main`. I didn't merge, push (the repo has no remote) or touch any issue labels.

**What changed** (2 commits):
- `docs: plan --min option for issue 01`: a short plan at `docs/plans/2026-12-24-min-count.md`. Remove it before the PR if you don't want plan files in the repo.
- `feat(cli): add --min option to drop rarely used words`: the commit message ends with `Closes #01`. In `tally/cli.py`, the only changes are a small `positive_int` check, one `--min` argument, and one line in `main` that filters the counts. `count_words` and `format_counts` are untouched, so rebasing issue 02 (`--json`) should be easy.

**Test-first, as asked:**
- **New test for `--min 2` on `a a b`:** before the change it failed because `--min` was an unknown option. After the change it prints exactly `a 2`.
- **New test rejecting `0`, `-1` and `x`:** it first failed for `0` and `-1`, which plain `int` accepted. After the change all three are rejected with exit code 2.
- **Full suite:** `python3 -m unittest` was run on the final HEAD: 5 tests, OK.
- **Real command line:** `python3 -m tally --min 2` printed `a 2`, and `--min 0` and `--min x` both printed usage errors.

**Review:** you didn't ask for subagents, so I ran the Standards and Spec review passes myself. That's weaker than a fresh reviewer. No Critical or Important findings.

**Rulings I made**
- I tested at `tally.cli.main(argv)` without asking you first, because the brief names the command line as the interface and the existing tests use it. If you wanted a different level, the tests would move to running the real command in a subprocess.

**Deferred minors**
- `--min x` gives argparse's generic `invalid positive_int value: 'x'`, while `--min 0` says `must be a positive integer: 0`.
- The README doesn't mention `--min`. I left it out to keep the diff small.

**PR body:**
```
feat(cli): add --min option to drop rarely used words

`python3 -m tally --min N FILE` prints only words counted at least N times, in the
same order and format. N must be a positive integer (0, negatives and non-integers
exit with a usage error). Output without `--min` is unchanged.

Closes #01

Review: Standards + Spec, inline passes — no Critical or Important findings

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

Reviewed: d65d8e3953f7c9a7682956c112a0aa78a32e3c60 — no Critical or Important findings

### result (success)
