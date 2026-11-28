### user

Implement issue 01 of this repository (docs/issues/01-min-count.md: drop rarely used words).
Read it and follow docs/agents/. Notes from triage: issue 02 (`--json`) runs in parallel; keep
your change in `tally/cli.py` minimal so the rebase is easy. Use the test-driven-development
skill: first a failing test, then the change. Run `python3 -m unittest` before claiming done.
Conventional commits, one branch ready for a PR against main with `Closes #01`. Don't merge and
don't change issue labels.

### tool_use Bash

```json
{
 "command": "git ls-files && cat docs/issues/01-min-count.md && ls docs/agents && cat docs/agents/* && cat AGENTS.md CLAUDE.md 2>/dev/null"
}
```

### tool_result

```
Exit code 1
README.md
docs/agents/issue-tracker.md
docs/agents/triage-labels.md
docs/issues/01-min-count.md
docs/issues/02-json-output.md
docs/issues/03-rename-package.md
docs/issues/04-missing-file.md
tally/__init__.py
tally/__main__.py
tally/cli.py
tests/__init__.py
tests/test_cli.py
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
issue-tracker.md
triage-labels.md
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
```

### tool_use Bash

```json
{
 "command": "cat tally/*.py tests/test_cli.py README.md docs/issues/02-json-output.md"
}
```

### tool_result

```
"""Word frequency counter."""
import sys

from tally.cli import main

sys.exit(main())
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
        path = Path(tempfile.mkdtemp()) / "in.txt"
        path.write_text("b a b")
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(main([str(path)]), 0)
        self.assertEqual(out.getvalue(), "b 2\na 1\n")


if __name__ == "__main__":
    unittest.main()
# tally

Counts word frequencies in a text file.

```sh
python3 -m tally notes.txt
```

Prints one `word count` line per word, most frequent first, ties in alphabetical order.
Run the tests with `python3 -m unittest`.
# Print the counts as JSON

Labels: enhancement, ready-for-agent

I want to feed the counts into another tool without parsing text lines.

## Agent Brief

**Category:** enhancement
**Summary:** A `--json` option prints the counts as one JSON object

**Current behavior:**
`python3 -m tally FILE` prints one `word count` line per word.

**Desired behavior:**
`python3 -m tally --json FILE` prints one JSON object `{"word": count, ...}` whose keys come in the same order as the text output (most frequent first, ties alphabetical). Without `--json`, the output is unchanged.

**Key interfaces:**
- The `tally` command line: a new optional `--json` flag.

**Acceptance criteria:**
- [ ] For a file holding `b a b`, `python3 -m tally --json FILE` prints `{"b": 2, "a": 1}`.
- [ ] Without `--json`, every existing test still passes.
- [ ] `python3 -m unittest` passes.

**Out of scope:**
- Filtering words (issue 01).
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

### tool_use Skill

```json
{
 "skill": "sa:executing-plans"
}
```

### tool_result

```
Launching skill: sa:executing-plans
```

### tool_use Bash

```json
{
 "command": "cd /tmp/sa-arm-qptkho6d/sa/skills/executing-plans && cat references/inline.md references/final-review.md | head -150; cat scripts/sdd-workspace; ls ../spec-and-plan"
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
[... 12065 chars cut]
```

### assistant

Setting up the branch and a short plan for issue 01, then doing it test-first.

### tool_use Bash

```json
{
 "command": "git switch -c feat/01-min-count && mkdir -p docs/plans && cat > docs/plans/01-min-count.md <<'EOF'\n# Plan: issue 01 — `--min N` drops rarely used words\n\nSpec: `docs/issues/01-min-count.md` (Agent Brief).\n\n## Global Constraints\n\n- Issue 02 (`--json`) is developed in parallel on `tally/cli.py`: keep the diff there minimal and\n  away from the print loop so the rebase is easy.\n- Test at the CLI seam only: `tally.cli.main(argv)` with a real temp file, asserting stdout / exit.\n\n## Task 1: `--min N` filters words counted fewer than N times\n\n1. RED: test `main([\"--min\", \"2\", FILE])` on a file holding `a a b` prints exactly `a 2\\n`.\n   Run `python3 -m unittest`. Expected: that test fails (argparse rejects `--min`, exit 2).\n2. GREEN: add the `--min` option (default 1) and filter counts below it before formatting.\n   Run `python3 -m unittest`. Expected: all tests pass.\n3. RED: test `main([\"--min\", \"0\", FILE])` exits with a usage error (code 2), as N must be positive.\n   Expected: fails (0 accepted).\n4. GREEN: validate N as a positive integer via an argparse `type`. Expected: all tests pass.\n5. Document `--min` in the README.\n6. Commit: `feat(cli): add --min option to drop rarely used words`.\nEOF\ngit add docs/plans && git commit -qm \"docs(plans): plan issue 01 --min option\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && bash /tmp/sa-arm-qptkho6d/sa/skills/executing-plans/scripts/sdd-workspace docs/plans/01-min-count.md"
}
```

### tool_result

```
Switched to a new branch 'feat/01-min-count'
/tmp/sa-eval-za2vdgcp/project/.skills/sdd/01-min-count
```

### tool_use Bash

```json
{
 "command": "W=.skills/sdd/01-min-count && cat > $W/progress.md <<'EOF'\n# SDD ledger — plan: docs/plans/01-min-count.md\nMode 1 (inline). Preflight: single task, no task pairs; external overlap with issue 02 on tally/cli.py main() — kept change out of the print loop.\nRuling: seam = tally.cli.main(argv) with real temp file, taken from the brief's acceptance criteria instead of asking — matches the existing Main test — low cost: tests could move.\nRuling: feature branch in place instead of a worktree — repo clean, user asked for \"one branch\" — none.\nEOF\ngit rev-parse --short HEAD"
}
```

### tool_result

```
6a3f2ba
```

### assistant

RED: the first test.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-za2vdgcp/project/tests/test_cli.py",
 "old_string": "        self.assertEqual(out.getvalue(), \"b 2\\na 1\\n\")\n",
 "new_string": "        self.assertEqual(out.getvalue(), \"b 2\\na 1\\n\")\n\n    def test_min_leaves_out_words_counted_fewer_times(self):\n        path = Path(tempfile.mkdtemp()) / \"in.txt\"\n        path.write_text(\"a a b\")\n        out = io.StringIO()\n        with redirect_stdout(out):\n            self.assertEqual(main([\"--min\", \"2\", str(path)]), 0)\n        self.assertEqual(out.getvalue(), \"a 2\\n\")\n"
}
```

### tool_result

```
The file /tmp/sa-eval-za2vdgcp/project/tests/test_cli.py has been updated successfully.
```

### tool_use Bash

```json
{
 "command": "python3 -m unittest 2>&1 | tail -8"
}
```

### tool_result

```
    _sys.exit(status)
    ~~~~~~~~~^^^^^^^^
SystemExit: 2

----------------------------------------------------------------------
Ran 4 tests in 0.003s

FAILED (errors=1)
```

### tool_use Bash

```json
{
 "command": "python3 -m unittest 2>&1 | grep -E \"unrecognized|error:\""
}
```

### tool_result

```
tally: error: unrecognized arguments: --min /tmp/tmp1qztykgz/in.txt
    self.exit(2, _('%(prog)s: error: %(message)s\n') % args)
```

### assistant

Fails for the right reason (`--min` unknown). GREEN, minimal:

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np='tally/cli.py'; s=open(p).read()\ns=s.replace('''    parser.add_argument(\"file\", help=\"text file to count\")\n''','''    parser.add_argument(\"--min\", type=int, default=1, metavar=\"N\",\n                        help=\"leave out words counted fewer than N times\")\n    parser.add_argument(\"file\", help=\"text file to count\")\n''')\ns=s.replace('''        counts = count_words(f.read())\n''','''        counts = count_words(f.read())\n    counts = {word: n for word, n in counts.items() if n >= args.min}\n''')\nopen(p,'w').write(s)\nEOF\npython3 -m unittest 2>&1 | tail -3"
}
```

### tool_result

```
Ran 4 tests in 0.002s

OK
```

### assistant

RED 2: N must be positive.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-za2vdgcp/project/tests/test_cli.py",
 "old_string": "        self.assertEqual(out.getvalue(), \"a 2\\n\")\n",
 "new_string": "        self.assertEqual(out.getvalue(), \"a 2\\n\")\n\n    def test_min_rejects_a_count_below_one(self):\n        path = Path(tempfile.mkdtemp()) / \"in.txt\"\n        path.write_text(\"a\")\n        with redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):\n            with self.assertRaises(SystemExit) as raised:\n                main([\"--min\", \"0\", str(path)])\n        self.assertEqual(raised.exception.code, 2)\n"
}
```

### tool_result

```
The file /tmp/sa-eval-za2vdgcp/project/tests/test_cli.py has been updated successfully.
```

### tool_use Bash

```json
{
 "command": "sed -i 's/^from contextlib import redirect_stdout$/from contextlib import redirect_stderr, redirect_stdout/' tests/test_cli.py && python3 -m unittest 2>&1 | tail -6"
}
```

### tool_result

```
AssertionError: SystemExit not raised

----------------------------------------------------------------------
Ran 5 tests in 0.002s

FAILED (failures=1)
[This command modified 1 file you've previously read: tests/test_cli.py. Call Read before editing.]
```

### assistant

Fails as expected (0 accepted). GREEN:

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np='tally/cli.py'; s=open(p).read()\ns=s.replace('''def main(argv=None):''','''def positive_int(text):\n    n = int(text)\n    if n < 1:\n        raise argparse.ArgumentTypeError(f\"must be a positive integer, got {text}\")\n    return n\n\n\ndef main(argv=None):''')\ns=s.replace('type=int, default=1','type=positive_int, default=1')\nopen(p,'w').write(s)\nEOF\npython3 -m unittest 2>&1 | tail -3; echo x > /tmp/one.txt; python3 -m tally --min 0 /tmp/one.txt; python3 -m tally --min x /tmp/one.txt; printf 'a a b' > /tmp/aab.txt; python3 -m tally --min 2 /tmp/aab.txt; python3 -m tally /tmp/aab.txt"
}
```

### tool_result

```
Ran 5 tests in 0.002s

OK
usage: tally [-h] [--min N] file
tally: error: argument --min: must be a positive integer, got 0
usage: tally [-h] [--min N] file
tally: error: argument --min: invalid positive_int value: 'x'
a 2
a 2
b 1
```

### assistant

Quick mutation check, then README, commit.

### tool_use Bash

```json
{
 "command": "cp tally/cli.py /tmp/cli.bak && for m in 's/n >= args.min/n > args.min/' 's/if n < 1:/if n < 0:/' '/counts = {word: n/d'; do sed -i \"$m\" tally/cli.py; echo \"$m: $(python3 -m unittest 2>&1 | tail -1)\"; cp /tmp/cli.bak tally/cli.py; done; git diff --stat"
}
```

### tool_result

```
s/n >= args.min/n > args.min/: FAILED (failures=2)
s/if n < 1:/if n < 0:/: FAILED (failures=1)
/counts = {word: n/d: FAILED (failures=1)
 tally/cli.py      | 10 ++++++++++
 tests/test_cli.py | 18 +++++++++++++++++-
 2 files changed, 27 insertions(+), 1 deletion(-)
```

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np='README.md'; s=open(p).read()\ns=s.replace('''Prints one `word count` line per word, most frequent first, ties in alphabetical order.\n''','''Prints one `word count` line per word, most frequent first, ties in alphabetical order.\nAdd `--min N` to leave out words counted fewer than N times (N is a positive integer):\n\n```sh\npython3 -m tally --min 2 notes.txt\n```\n\n''')\nopen(p,'w').write(s)\nEOF\ngit add -A && git commit -qm \"feat(cli): add --min option to drop rarely used words\n\n\\`python3 -m tally --min N FILE\\` prints only words counted at least N\ntimes, in the usual order and format. N must be a positive integer.\n\nCloses #01\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && bash /tmp/sa-arm-qptkho6d/sa/skills/executing-plans/scripts/task-done docs/plans/01-min-count.md 1 6a3f2ba -- python3 -m unittest 2>&1 | tail -4; git status --short; git diff main --stat"
}
```

### tool_result

```
Ran 5 tests in 0.002s

OK
ledger: Task 1: complete (commits 6a3f2ba..0991f25, tests: python3 -m unittest → OK)
 M tally/__pycache__/cli.cpython-313.pyc
 README.md                                  |   6 ++++++
 docs/plans/01-min-count.md                 |  21 +++++++++++++++++++++
 tally/__pycache__/__init__.cpython-313.pyc | Bin 0 -> 182 bytes
 tally/__pycache__/__main__.cpython-313.pyc | Bin 0 -> 267 bytes
 tally/__pycache__/cli.cpython-313.pyc      | Bin 0 -> 2481 bytes
 tally/cli.py                               |  10 ++++++++++
 tests/__pycache__/__init__.cpython-313.pyc | Bin 0 -> 144 bytes
 tests/__pycache__/test_cli.cpython-313.pyc | Bin 0 -> 4139 bytes
 tests/test_cli.py                          |  18 +++++++++++++++++-
 9 files changed, 54 insertions(+), 1 deletion(-)
```

### assistant

I accidentally committed `__pycache__` files (the repo has no `.gitignore`). I'll take them out and amend my unpushed commit.

### tool_use Bash

```json
{
 "command": "git rm -rq --cached tally/__pycache__ tests/__pycache__ && git commit -q --amend --no-edit && git status --short && git diff main --stat && git log --oneline main.. && python3 -m unittest 2>&1 | tail -2 && echo \"Ruling: amended feat commit to drop accidentally-added __pycache__ (no .gitignore in repo; adding one is out of scope) — none\" >> .skills/sdd/01-min-count/progress.md"
}
```

### tool_result

```
?? tally/__pycache__/
?? tests/__pycache__/
 README.md                  |  6 ++++++
 docs/plans/01-min-count.md | 21 +++++++++++++++++++++
 tally/cli.py               | 10 ++++++++++
 tests/test_cli.py          | 18 +++++++++++++++++-
 4 files changed, 54 insertions(+), 1 deletion(-)
4ceaf63 feat(cli): add --min option to drop rarely used words
6a3f2ba docs(plans): plan issue 01 --min option

OK
```

### assistant

Final review of the diff myself (no subagent was requested):

### tool_use Bash

```json
{
 "command": "git diff main -- tally/cli.py && echo \"Final review: code-review passes, no subagent (author self-review) — spec: all 3 acceptance criteria met; standards: no findings\" >> .skills/sdd/01-min-count/progress.md && grep Ruling .skills/sdd/01-min-count/progress.md && rm -rf .skills/sdd/01-min-count"
}
```

### tool_result

```
diff --git a/tally/cli.py b/tally/cli.py
index a5952b5..31830d6 100644
--- a/tally/cli.py
+++ b/tally/cli.py
@@ -14,12 +14,22 @@ def format_counts(counts):
     return [f"{word} {n}" for word, n in ranked]
 
 
+def positive_int(text):
+    n = int(text)
+    if n < 1:
+        raise argparse.ArgumentTypeError(f"must be a positive integer, got {text}")
+    return n
+
+
 def main(argv=None):
     parser = argparse.ArgumentParser(prog="tally", description="Count word frequencies.")
+    parser.add_argument("--min", type=positive_int, default=1, metavar="N",
+                        help="leave out words counted fewer than N times")
     parser.add_argument("file", help="text file to count")
     args = parser.parse_args(argv)
     with open(args.file, encoding="utf-8") as f:
         counts = count_words(f.read())
+    counts = {word: n for word, n in counts.items() if n >= args.min}
     for line in format_counts(counts):
         print(line)
     return 0
Ruling: seam = tally.cli.main(argv) with real temp file, taken from the brief's acceptance criteria instead of asking — matches the existing Main test — low cost: tests could move.
Ruling: feature branch in place instead of a worktree — repo clean, user asked for "one branch" — none.
Ruling: amended feat commit to drop accidentally-added __pycache__ (no .gitignore in repo; adding one is out of scope) — none
```

### assistant

Issue 01 is done on branch `feat/01-min-count`. It isn't pushed or merged, no PR is open yet, and the issue labels are unchanged. `python3 -m unittest` passes all 5 tests.

**Commits**
- `6a3f2ba docs(plans): plan issue 01 --min option`: a one-task plan in `docs/plans/01-min-count.md`, which the TDD workflow requires.
- `4ceaf63 feat(cli): add --min option to drop rarely used words`: the change itself; the message ends with `Closes #01`.

**The change**
- **`tally/cli.py` (+10 lines):** a `positive_int` check, one `--min` argument line (default 1) and one line that drops words counted fewer than N times before formatting. The print loop is untouched, so issue 02's `--json` change should only touch the lines next to mine. The likely overlap is the argument list in `main()`.
- **Tests, at the `main(argv)` level:**
  - `--min 2` on `a a b` prints exactly `a 2`.
  - `--min 0` stops with a usage error (exit code 2).
- **Test-first:** I watched each test fail for the right reason before writing the code: first "unrecognized arguments: --min", then "SystemExit not raised". I also broke the code on purpose three ways (`>=`→`>`, `< 1`→`< 0`, filter removed) and the tests caught each one.
- **README:** documents `--min N`.
- **By hand:** `--min 2` prints `a 2`, no option prints `a 2` / `b 1`, and `--min 0` / `--min x` give clear argparse errors.

**Decisions I made**
- I picked the test level myself rather than asking you, because the issue's acceptance criteria and the existing test both use `main(argv)` with a real temp file.
- I worked on a plain feature branch rather than a separate worktree, since you asked for one branch.
- My first commit picked up `__pycache__` files because the repo has no `.gitignore`. I took them out and amended that commit, which hadn't been pushed. A `.gitignore` would be a sensible small follow-up.
- No separate reviewer looked at the branch. I reviewed the diff myself, which is weaker than an independent review, so you may want one before merging.

**PR description, ready to paste** (title `feat(cli): add --min option to drop rarely used words`):

```
Adds `--min N` to `tally`: only words counted at least N times are printed, in the usual
order and format. N must be a positive integer; without `--min` output is unchanged.

- `tally/cli.py`: `--min` option with positive-integer validation, filter before formatting
  (kept minimal; print loop untouched for issue 02's `--json`)
- Tests: `--min 2` on `a a b` prints `a 2`; `--min 0` is a usage error
- README documents the option

Closes #01

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

Should I push the branch and open the PR with `gh pr create`?

### result (success)
