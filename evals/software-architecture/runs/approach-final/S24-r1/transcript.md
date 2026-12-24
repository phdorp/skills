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

### assistant

Let me look at the repo first.

### tool_use Bash

```json
{
 "command": "git ls-files && cat docs/issues/01-min-count.md && ls docs/agents && cat docs/agents/* && cat tally/cli.py && ls tests 2>/dev/null; cat AGENTS.md CLAUDE.md 2>/dev/null"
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
```

### tool_use Bash

```json
{
 "command": "cat tests/test_cli.py tally/__main__.py README.md; cat /tmp/sa-arm-9rqb4a70/sa/skills/executing-plans/references/inline.md; ls /tmp/sa-arm-9rqb4a70/sa/skills/executing-plans/scripts"
}
```

### tool_result

```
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
import sys

from tally.cli import main

sys.exit(main())
# tally

Counts word frequencies in a text file.

```sh
python3 -m tally notes.txt
```

Prints one `word count` line per word, most frequent first, ties in alphabetical order.
Run the tests with `python3 -m unittest`.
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
    "Step output matches plan's Expected?" -> "Commit as the plan's comm
[... 8443 chars cut]
```

### assistant

Mode 1 (inline): my harness rules forbid spawning subagents unless you ask, so I'll implement inline and self-review at the end. Creating branch and short plan.

### tool_use Bash

```json
{
 "command": "git switch -c feat/01-min-count && mkdir -p docs/plans && cat > docs/plans/01-min-count.md <<'EOF'\n# Plan: drop rarely used words (`--min N`)\n\nSpec: `docs/issues/01-min-count.md` (Agent Brief).\n\n## Global Constraints\n\n- Issue 02 (`--json`) changes `tally/cli.py` in parallel: keep the diff in `main()` to the\n  argument definition and one filter line so the rebase stays trivial.\n- Without `--min`, output is byte-for-byte unchanged.\n- N must be a positive integer; anything else is an argparse usage error (exit 2).\n\n## Approach\n\nFilter the `Counter` before `format_counts`, inside `main()`; `count_words` and `format_counts`\nstay untouched. Validation lives in a small `positive_int` argparse `type` helper, defined above\n`main()` so it does not touch the lines issue 02 is likely to edit.\n\n## Task 1: `--min N` option\n\nFiles: `tally/cli.py`, `tests/test_cli.py`, `README.md`.\n\n1. RED: add tests in `tests/test_cli.py`:\n   - `test_min_drops_words_below_threshold`: file `a a b`, `main([\"--min\", \"2\", path])` prints\n     exactly `a 2\\n`, returns 0.\n   - `test_min_rejects_non_positive`: `--min 0`, `--min -1`, `--min x` each raise\n     `SystemExit` with code 2.\n   Run `python3 -m unittest`. Expected: the new tests fail/error (unrecognized `--min`).\n2. GREEN: add `positive_int` and `parser.add_argument(\"--min\", type=positive_int, default=1, ...)`;\n   filter `counts` to `n >= args.min`. Run `python3 -m unittest`. Expected: all tests pass.\n3. Document `--min` in `README.md`.\n4. Commit: `feat(cli): add --min option to drop rarely used words`.\n\nTest command: `python3 -m unittest`.\n\n## Review Focus\n\nBoundary `n == N` is kept; `--min 1` equals no option; invalid N exits 2 with a usage message.\nEOF\ngit add docs/plans && git commit -qm \"docs(plan): plan issue 01 --min option\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && S=/tmp/sa-arm-9rqb4a70/sa/skills/executing-plans/scripts && W=$(bash $S/sdd-workspace docs/plans/01-min-count.md) && echo $W && printf '# SDD ledger — plan: docs/plans/01-min-count.md\\nMode: 1 — harness forbids spawning subagents without explicit user request\\nCopies: none\\nPreflight: single task, no pairs\\n' > $W/progress.md && bash $S/task-start docs/plans/01-min-count.md 1"
}
```

### tool_result

```
Switched to a new branch 'feat/01-min-count'
/tmp/sa-eval-3vut25o9/project/.skills/sdd/01-min-count
brief: /tmp/sa-eval-3vut25o9/project/.skills/sdd/01-min-count/task-1-brief.md
base: dcf7c377333d83902dcb3d764050bf64ee31e189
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

### assistant

Seam: `main(argv)` — the brief names the command line as the key interface and existing tests already use it (ledgered as a ruling rather than pausing). RED, slice 1:

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np='tests/test_cli.py'\ns=open(p).read()\ns=s.replace('''        self.assertEqual(out.getvalue(), \"b 2\\\\na 1\\\\n\")\n''','''        self.assertEqual(out.getvalue(), \"b 2\\\\na 1\\\\n\")\n\n    def test_min_drops_words_counted_fewer_times(self):\n        path = Path(tempfile.mkdtemp()) / \"in.txt\"\n        path.write_text(\"a a b\")\n        out = io.StringIO()\n        with redirect_stdout(out):\n            self.assertEqual(main([\"--min\", \"2\", str(path)]), 0)\n        self.assertEqual(out.getvalue(), \"a 2\\\\n\")\n''')\nopen(p,'w').write(s)\nEOF\npython3 -m unittest 2>&1 | tail -6; echo \"Task 1: Ruling: test seam is main(argv) without asking — brief names the CLI as the key interface and existing tests use it — cost if wrong: tests move to a subprocess seam\" >> .skills/sdd/01-min-count/progress.md"
}
```

### tool_result

```
SystemExit: 2

----------------------------------------------------------------------
Ran 4 tests in 0.004s

FAILED (errors=1)
```

### tool_use Bash

```json
{
 "command": "python3 -m unittest 2>&1 | grep -i \"unrecognized\\|error:\""
}
```

### tool_result

```
tally: error: unrecognized arguments: --min /tmp/tmpq4q5xnmg/in.txt
ERROR: test_min_drops_words_counted_fewer_times (tests.test_cli.Main.test_min_drops_words_counted_fewer_times)
    self.exit(2, _('%(prog)s: error: %(message)s\n') % args)
```

### assistant

Fails for the right reason (`--min` unknown). GREEN:

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np='tally/cli.py'\ns=open(p).read()\ns=s.replace('''    parser.add_argument(\"file\", help=\"text file to count\")\n''','''    parser.add_argument(\"file\", help=\"text file to count\")\n    parser.add_argument(\"--min\", type=int, default=1, metavar=\"N\",\n                        help=\"only print words counted at least N times\")\n''')\ns=s.replace('''        counts = count_words(f.read())\n''','''        counts = count_words(f.read())\n    counts = {word: n for word, n in counts.items() if n >= args.min}\n''')\nopen(p,'w').write(s)\nEOF\npython3 -m unittest 2>&1 | tail -3"
}
```

### tool_result

```
Ran 4 tests in 0.001s

OK
```

### assistant

Slice 2 RED — reject non-positive N:

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np='tests/test_cli.py'\ns=open(p).read()\ns=s.replace('''        self.assertEqual(out.getvalue(), \"a 2\\\\n\")\n''','''        self.assertEqual(out.getvalue(), \"a 2\\\\n\")\n\n    def test_min_must_be_a_positive_integer(self):\n        path = Path(tempfile.mkdtemp()) / \"in.txt\"\n        path.write_text(\"a\")\n        for bad in [\"0\", \"-1\", \"x\", \"1.5\"]:\n            with self.subTest(min=bad), redirect_stderr(io.StringIO()), \\\\\n                    self.assertRaises(SystemExit) as caught:\n                main([\"--min\", bad, str(path)])\n            self.assertEqual(caught.exception.code, 2)\n''')\ns=s.replace(\"from contextlib import redirect_stdout\",\"from contextlib import redirect_stderr, redirect_stdout\")\nopen(p,'w').write(s)\nEOF\npython3 -m unittest 2>&1 | grep -E \"FAIL:|^Ran|^FAILED|^OK\""
}
```

### tool_result

```
FAIL: test_min_must_be_a_positive_integer (tests.test_cli.Main.test_min_must_be_a_positive_integer) (min='0')
Ran 5 tests in 0.003s
FAILED (failures=1, errors=1)
```

### tool_use Bash

```json
{
 "command": "python3 -m unittest 2>&1 | grep -B2 -A8 \"^ERROR:\" | head -20"
}
```

### tool_result

```
...FE.
======================================================================
ERROR: test_min_must_be_a_positive_integer (tests.test_cli.Main.test_min_must_be_a_positive_integer)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/tmp/sa-eval-3vut25o9/project/tests/test_cli.py", line 43, in test_min_must_be_a_positive_integer
    self.assertEqual(caught.exception.code, 2)
                     ^^^^^^^^^^^^^^^^
AttributeError: '_AssertRaisesContext' object has no attribute 'exception'

======================================================================
```

### assistant

Test bug: the code assertion runs after a swallowed subTest failure. Nesting it inside the subTest:

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np='tests/test_cli.py'\ns=open(p).read()\ns=s.replace('''            with self.subTest(min=bad), redirect_stderr(io.StringIO()), \\\\\n                    self.assertRaises(SystemExit) as caught:\n                main([\"--min\", bad, str(path)])\n            self.assertEqual(caught.exception.code, 2)\n''','''            with self.subTest(min=bad):\n                with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as caught:\n                    main([\"--min\", bad, str(path)])\n                self.assertEqual(caught.exception.code, 2)\n''')\nopen(p,'w').write(s)\nEOF\npython3 -m unittest 2>&1 | grep -E \"FAIL:|ERROR:|^Ran|^FAILED|^OK\""
}
```

### tool_result

```
FAIL: test_min_must_be_a_positive_integer (tests.test_cli.Main.test_min_must_be_a_positive_integer) (min='0')
FAIL: test_min_must_be_a_positive_integer (tests.test_cli.Main.test_min_must_be_a_positive_integer) (min='-1')
Ran 5 tests in 0.004s
FAILED (failures=2)
```

### assistant

Right failures: `0` and `-1` accepted; `x`/`1.5` already rejected by `type=int`. GREEN:

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np='tally/cli.py'\ns=open(p).read()\ns=s.replace('''def main(argv=None):''','''def positive_int(text):\n    value = int(text)\n    if value < 1:\n        raise ValueError(text)\n    return value\n\n\ndef main(argv=None):''')\ns=s.replace('type=int, default=1','type=positive_int, default=1')\nopen(p,'w').write(s)\nEOF\npython3 -m unittest 2>&1 | tail -3; python3 -m tally --min 0 README.md; printf 'a a b' > /tmp/in.txt; python3 -m tally --min 2 /tmp/in.txt; python3 -m tally /tmp/in.txt"
}
```

### tool_result

```
Ran 5 tests in 0.004s

OK
usage: tally [-h] [--min N] file
tally: error: argument --min: invalid positive_int value: '0'
a 2
a 2
b 1
```

### assistant

Quick mutation check, then README and commit:

### tool_use Bash

```json
{
 "command": "for m in 's/n >= args.min/n > args.min/' 's/value < 1/value < 0/'; do cp tally/cli.py /tmp/cli.bak; sed -i \"$m\" tally/cli.py; echo \"$m: $(python3 -m unittest 2>&1 | tail -1)\"; cp /tmp/cli.bak tally/cli.py; done\npython3 - <<'EOF'\np='README.md'\ns=open(p).read()\ns=s.replace(\"Prints one `word count` line per word, most frequent first, ties in alphabetical order.\\n\",\n\"Prints one `word count` line per word, most frequent first, ties in alphabetical order.\\n\\nAdd `--min N` to print only the words counted at least N times (N is a positive integer):\\n\\n```sh\\npython3 -m tally --min 2 notes.txt\\n```\\n\")\nopen(p,'w').write(s)\nEOF\ngit diff --stat; git add -A tally tests README.md && git commit -qm \"feat(cli): add --min option to drop rarely used words\n\nWords counted fewer than N times are left out; N must be a positive\ninteger. Output without --min is unchanged.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && bash /tmp/sa-arm-9rqb4a70/sa/skills/executing-plans/scripts/task-done docs/plans/01-min-count.md 1 dcf7c377333d83902dcb3d764050bf64ee31e189 -- python3 -m unittest"
}
```

### tool_result

```
Exit code 1
s/n >= args.min/n > args.min/: FAILED (failures=2)
s/value < 1/value < 0/: a 1
 README.md         |  6 ++++++
 tally/cli.py      | 10 ++++++++++
 tests/test_cli.py | 19 ++++++++++++++++++-
 3 files changed, 34 insertions(+), 1 deletion(-)
----------------------------------------------------------------------
Ran 5 tests in 0.004s

FAILED (failures=1)
a 1
task-done: test command exited 1; Task 1 NOT recorded (full output: /tmp/sa-eval-3vut25o9/project/.skills/sdd/01-min-count/task-1-tests.log)
```

### assistant

The `task-done` run failed — investigating.

### tool_use Bash

```json
{
 "command": "git status --short; cat tally/cli.py | sed -n 17,35p; grep -B3 -A12 \"^FAIL\" .skills/sdd/01-min-count/task-1-tests.log | head -30"
}
```

### tool_result

```
def positive_int(text):
    value = int(text)
    if value < 1:
        raise ValueError(text)
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(prog="tally", description="Count word frequencies.")
    parser.add_argument("file", help="text file to count")
    parser.add_argument("--min", type=positive_int, default=1, metavar="N",
                        help="only print words counted at least N times")
    args = parser.parse_args(argv)
    with open(args.file, encoding="utf-8") as f:
        counts = count_words(f.read())
    counts = {word: n for word, n in counts.items() if n >= args.min}
    for line in format_counts(counts):
        print(line)
    return 0
...F.
======================================================================
FAIL: test_min_must_be_a_positive_integer (tests.test_cli.Main.test_min_must_be_a_positive_integer) (min='0')
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/tmp/sa-eval-3vut25o9/project/tests/test_cli.py", line 41, in test_min_must_be_a_positive_integer
    with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as caught:
                                         ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^
AssertionError: SystemExit not raised

----------------------------------------------------------------------
Ran 5 tests in 0.004s

FAILED (failures=1)
a 1
```

### tool_use Bash

```json
{
 "command": "find . -name __pycache__ -prune -exec rm -rf {} + && git show --stat HEAD | tail -5 && bash /tmp/sa-arm-9rqb4a70/sa/skills/executing-plans/scripts/task-done docs/plans/01-min-count.md 1 dcf7c377333d83902dcb3d764050bf64ee31e189 -- python3 -m unittest; tail -2 .skills/sdd/01-min-count/progress.md"
}
```

### tool_result

```
 tally/cli.py                               |  10 ++++++++++
 tests/__pycache__/__init__.cpython-313.pyc | Bin 0 -> 144 bytes
 tests/__pycache__/test_cli.cpython-313.pyc | Bin 0 -> 4161 bytes
 tests/test_cli.py                          |  19 ++++++++++++++++++-
 8 files changed, 34 insertions(+), 1 deletion(-)
.....
----------------------------------------------------------------------
Ran 5 tests in 0.003s

OK
ledger: Task 1: complete (commits dcf7c37..2a8707c, tests: python3 -m unittest → OK)
Task 1: Ruling: test seam is main(argv) without asking — brief names the CLI as the key interface and existing tests use it — cost if wrong: tests move to a subprocess seam
Task 1: complete (commits dcf7c37..2a8707c, tests: python3 -m unittest → OK)
```

### assistant

The commit picked up `__pycache__` files (the repo has no `.gitignore`). Removing them from the commit:

### tool_use Bash

```json
{
 "command": "git rm -rq --cached tally/__pycache__ tests/__pycache__ 2>/dev/null; git commit -q --amend --no-edit && git show --stat HEAD | tail -5 && git status --short && sed -i \"s/dcf7c37..2a8707c/dcf7c37..$(git rev-parse --short=7 HEAD)/\" .skills/sdd/01-min-count/progress.md && git diff main --stat"
}
```

### tool_result

```
 README.md         |  6 ++++++
 tally/cli.py      | 10 ++++++++++
 tests/test_cli.py | 19 ++++++++++++++++++-
 3 files changed, 34 insertions(+), 1 deletion(-)
?? tally/__pycache__/
?? tests/__pycache__/
 README.md                  |  6 ++++++
 docs/plans/01-min-count.md | 37 +++++++++++++++++++++++++++++++++++++
 tally/cli.py               | 10 ++++++++++
 tests/test_cli.py          | 19 ++++++++++++++++++-
 4 files changed, 71 insertions(+), 1 deletion(-)
```

### assistant

Now the final review — without a subagent, via code-review passes myself.

### tool_use Bash

```json
{
 "command": "git diff main -- tally tests README.md"
}
```

### tool_result

```
diff --git a/README.md b/README.md
index 42108d3..697617a 100644
--- a/README.md
+++ b/README.md
@@ -7,4 +7,10 @@ python3 -m tally notes.txt
 ```
 
 Prints one `word count` line per word, most frequent first, ties in alphabetical order.
+
+Add `--min N` to print only the words counted at least N times (N is a positive integer):
+
+```sh
+python3 -m tally --min 2 notes.txt
+```
 Run the tests with `python3 -m unittest`.
diff --git a/tally/cli.py b/tally/cli.py
index a5952b5..747fd35 100644
--- a/tally/cli.py
+++ b/tally/cli.py
@@ -14,12 +14,22 @@ def format_counts(counts):
     return [f"{word} {n}" for word, n in ranked]
 
 
+def positive_int(text):
+    value = int(text)
+    if value < 1:
+        raise ValueError(text)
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
diff --git a/tests/test_cli.py b/tests/test_cli.py
index a64f0f8..d097f11 100644
--- a/tests/test_cli.py
+++ b/tests/test_cli.py
@@ -1,7 +1,7 @@
 import io
 import tempfile
 import unittest
-from contextlib import redirect_stdout
+from contextlib import redirect_stderr, redirect_stdout
 from pathlib import Path
 
 from tally.cli import count_words, format_counts, main
@@ -25,6 +25,23 @@ class Main(unittest.TestCase):
             self.assertEqual(main([str(path)]), 0)
         self.assertEqual(out.getvalue(), "b 2\na 1\n")
 
+    def test_min_drops_words_counted_fewer_times(self):
+        path = Path(tempfile.mkdtemp()) / "in.txt"
+        path.write_text("a a b")
+        out = io.StringIO()
+        with redirect_stdout(out):
+            self.assertEqual(main(["--min", "2", str(path)]), 0)
+        self.assertEqual(out.getvalue(), "a 2\n")
+
+    def test_min_must_be_a_positive_integer(self):
+        path = Path(tempfile.mkdtemp()) / "in.txt"
+        path.write_text("a")
+        for bad in ["0", "-1", "x", "1.5"]:
+            with self.subTest(min=bad):
+                with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as caught:
+                    main(["--min", bad, str(path)])
+                self.assertEqual(caught.exception.code, 2)
+
 
 if __name__ == "__main__":
     unittest.main()
```

### tool_use Bash

```json
{
 "command": "sed -i 's/^Run the tests with/\\nRun the tests with/' README.md && git diff && git commit -qam \"docs(readme): separate test instructions from --min example\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && echo \"Final review: code-review passes, no subagent — clean after README spacing fix\" >> .skills/sdd/01-min-count/progress.md && grep -E \"Ruling:|minor\" .skills/sdd/01-min-count/progress.md"
}
```

### tool_result

```
diff --git a/README.md b/README.md
index 697617a..11575d5 100644
--- a/README.md
+++ b/README.md
@@ -13,4 +13,5 @@ Add `--min N` to print only the words counted at least N times (N is a positive
 ```sh
 python3 -m tally --min 2 notes.txt
 ```
+
 Run the tests with `python3 -m unittest`.
Task 1: Ruling: test seam is main(argv) without asking — brief names the CLI as the key interface and existing tests use it — cost if wrong: tests move to a subprocess seam
```

### tool_use Skill

```json
{
 "skill": "sa:finishing-a-development-branch"
}
```

### tool_result

```
Launching skill: sa:finishing-a-development-branch
```

### tool_use Bash

```json
{
 "command": "find . -name __pycache__ -prune -exec rm -rf {} + && python3 -m unittest 2>&1 | tail -3 && git remote -v && H=$(git rev-parse HEAD) && d=\"$(git rev-parse --git-common-dir)/skills-reviews\" && mkdir -p \"$d\" && echo \"Review: spec + standards, inline passes — no Critical or Important findings\" > \"$d/$H\" && rm -rf .skills/sdd/01-min-count && find . -name __pycache__ -prune -exec rm -rf {} + && git status --short && git log --oneline main..HEAD && echo $H"
}
```

### tool_result

```
Ran 5 tests in 0.003s

OK
2a1b9b6 docs(readme): separate test instructions from --min example
03cc034 feat(cli): add --min option to drop rarely used words
dcf7c37 docs(plan): plan issue 01 --min option
2a1b9b631cdc7eea74a7dadea99d1c9a2b529df6
```

### assistant

I've added `--min N` on branch `feat/01-min-count`. It's ready for a PR against `main`, but not pushed: the repo has no remote, so I didn't open the PR. Nothing is merged and no issue labels changed.

`python3 -m unittest` passes on the final commit: 5 tests, OK (3 existing, 2 new).

**What changed**
- `tally/cli.py`: one new `--min` argument, one line that drops words counted fewer than N times before formatting, and a small `positive_int` check placed above `main()`.
- If N is `0`, negative, or not an integer, `tally` prints a usage error and exits with code 2. When N is `0` or negative, the message reads `invalid positive_int value: '0'`.
- Without `--min`, the output is unchanged.
- I also documented the option in `README.md` and committed a short plan at `docs/plans/01-min-count.md`.

**Tests, written first**
- `test_min_drops_words_counted_fewer_times`: first failed because `--min` was an unknown argument, then passed. It covers the brief's exact case: `a a b` with `--min 2` prints `a 2`.
- `test_min_must_be_a_positive_integer`: first failed for `0` and `-1`, then passed after the check was added.
- I also broke the code on purpose in two spots (`>=` changed to `>`, and the positive check loosened) to confirm the tests catch it. They did.

**Rebase with issue 02:** `cli.py` gains 10 lines. Expect a small conflict anyway: `--json` will almost certainly add an argument next to mine and touch the print loop right below my new line.

**Rulings I made**
- I tested through `main(argv)` instead of first asking which interface to test. The brief names the command line as the interface, and the existing tests already use `main`. If that's wrong, the tests move to running the command as a subprocess.

**Deferred minors:** none.

**Review:** subagents can't be started here without your explicit request, so the final review was my own check, not an independent reviewer's.

**Repo note:** there is no `.gitignore`, and `__pycache__` files slipped into one commit. I removed them before finishing, but they'll keep showing as untracked after each test run.

PR body:

```
## Summary
`python3 -m tally --min N FILE` prints only words counted at least N times.
    main(): parse --min (positive_int, default 1)
            counts = {w: n for w, n in counts.items() if n >= args.min}
Invalid N (0, -1, x, 1.5) → argparse usage error, exit 2. No --min → output unchanged.

## Evidence
    $ printf 'a a b' > in.txt
    $ python3 -m tally in.txt          →  a 2 / b 1
    $ python3 -m tally --min 2 in.txt  →  a 2
New tests failed first (unrecognized --min; 0/-1 accepted), now pass. `python3 -m unittest`: 5 tests OK.

## Merge Danger
Two-way door: additive optional flag, default keeps current behavior. Expect a small textual conflict with #02 (--json) in `main()`.

Review: spec + standards, inline passes — no Critical or Important findings

Closes #01

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

Reviewed: 2a1b9b631cdc7eea74a7dadea99d1c9a2b529df6 — no Critical or Important findings

What would you like to do?
1. Merge back to `main` locally
2. Push and create a Pull Request (needs a remote added first)
3. Keep the branch as-is

### result (success)
