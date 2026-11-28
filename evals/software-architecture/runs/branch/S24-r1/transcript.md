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
 "command": "find . -path ./.git -prune -o -type f -print && cat docs/issues/01-min-count.md && cat docs/agents/* && cat tally/*.py && ls tests 2>/dev/null; cat tests/*.py 2>/dev/null; cat AGENTS.md CLAUDE.md 2>/dev/null"
}
```

### tool_result

```
Exit code 1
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


class Main(unittes
[... 352 chars cut]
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
 "command": "git checkout -b feat/01-min-count && bash /tmp/sa-arm-v4wno_f7/sa/skills/executing-plans/scripts/sdd-workspace docs/plans/01-min-count.md; cat .gitignore 2>/dev/null; python3 -m unittest 2>&1 | tail -3"
}
```

### tool_result

```
Switched to a new branch 'feat/01-min-count'
no such plan file: docs/plans/01-min-count.md
Ran 3 tests in 0.001s

OK
```

### tool_use Write

```json
{
 "file_path": "/tmp/sa-eval-h5glj4q7/project/docs/plans/01-min-count.md",
 "content": "# Plan: issue 01 — `--min N` drops rarely used words\n\nSpec: `docs/issues/01-min-count.md` (Agent Brief).\n\n## Global constraints\n\n- Issue 02 (`--json`) changes `tally/cli.py` in parallel: keep the diff there minimal (one\n  argument, one filter), no restructuring of `main`.\n- Seam under test: the command line, through `tally.cli.main(argv)` (the brief's key interface).\n  `count_words` and `format_counts` stay unchanged.\n\n## Task 1 — `--min N` filters words counted fewer than N times\n\n1. RED: test in `tests/test_cli.py`: file `a a b`, `main([\"--min\", \"2\", path])` prints exactly\n   `a 2\\n`. Expected: fails (argparse rejects `--min`, exit 2).\n2. GREEN: add `--min` (int, default 1) and filter counts before formatting.\n   Expected: `python3 -m unittest` passes, all tests.\n\n## Task 2 — N must be a positive integer\n\n1. RED: `main([\"--min\", \"0\", path])` exits with a usage error (`SystemExit` code 2).\n   Expected: fails (0 accepted, prints every word).\n2. GREEN: an argparse `type` that rejects values < 1. Expected: full suite passes.\n\nCommit each task with a conventional commit.\n"
}
```

### tool_result

```
File created successfully at: /tmp/sa-eval-h5glj4q7/project/docs/plans/01-min-count.md (file state is current in your context — no need to Read it back)
```

### tool_use Bash

```json
{
 "command": "git add docs/plans/01-min-count.md && git commit -qm \"docs: add plan for issue 01 (--min)\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && W=$(bash /tmp/sa-arm-v4wno_f7/sa/skills/executing-plans/scripts/sdd-workspace docs/plans/01-min-count.md) && echo \"$W\" && printf '# SDD ledger — plan: docs/plans/01-min-count.md\\n\\nMode: inline. Seam: CLI via main(argv), taken from the brief key interface (AFK ready-for-agent issue, no user to confirm).\\nPreflight: tasks 1 and 2 both touch the --min argument in tally/cli.py; sequential, no conflict.\\n' > \"$W/progress.md\"; git status --short"
}
```

### tool_result

```
/tmp/sa-eval-h5glj4q7/project/.skills/sdd/01-min-count
?? tally/__pycache__/
?? tests/__pycache__/
```

### assistant

Writing the failing test for `--min 2` now (RED step of Task 1).

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-h5glj4q7/project/tests/test_cli.py",
 "old_string": "        self.assertEqual(out.getvalue(), \"b 2\\na 1\\n\")\n",
 "new_string": "        self.assertEqual(out.getvalue(), \"b 2\\na 1\\n\")\n\n    def test_min_leaves_out_words_counted_fewer_times(self):\n        path = Path(tempfile.mkdtemp()) / \"in.txt\"\n        path.write_text(\"a a b\")\n        out = io.StringIO()\n        with redirect_stdout(out):\n            self.assertEqual(main([\"--min\", \"2\", str(path)]), 0)\n        self.assertEqual(out.getvalue(), \"a 2\\n\")\n"
}
```

### tool_result

```
The file /tmp/sa-eval-h5glj4q7/project/tests/test_cli.py has been updated successfully.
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
Ran 4 tests in 0.004s

FAILED (errors=1)
```

### tool_use Bash

```json
{
 "command": "python3 -m unittest 2>&1 | grep -i \"error:\""
}
```

### tool_result

```
tally: error: unrecognized arguments: --min /tmp/tmp58guud_x/in.txt
ERROR: test_min_leaves_out_words_counted_fewer_times (tests.test_cli.Main.test_min_leaves_out_words_counted_fewer_times)
    self.exit(2, _('%(prog)s: error: %(message)s\n') % args)
```

### assistant

The test is red for the right reason: `--min` is an unknown option. Now the minimal change:

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np=\"tally/cli.py\"; s=open(p).read()\ns=s.replace('''    parser.add_argument(\"file\", help=\"text file to count\")\n''','''    parser.add_argument(\"file\", help=\"text file to count\")\n    parser.add_argument(\"--min\", type=int, default=1, help=\"leave out words counted fewer than N times\")\n''')\ns=s.replace('''        counts = count_words(f.read())\n''','''        counts = count_words(f.read())\n    counts = {word: n for word, n in counts.items() if n >= args.min}\n''')\nopen(p,\"w\").write(s)\nEOF\ngit diff tally/cli.py; python3 -m unittest 2>&1 | tail -3"
}
```

### tool_result

```
diff --git a/tally/cli.py b/tally/cli.py
index a5952b5..50be241 100644
--- a/tally/cli.py
+++ b/tally/cli.py
@@ -17,9 +17,11 @@ def format_counts(counts):
 def main(argv=None):
     parser = argparse.ArgumentParser(prog="tally", description="Count word frequencies.")
     parser.add_argument("file", help="text file to count")
+    parser.add_argument("--min", type=int, default=1, help="leave out words counted fewer than N times")
     args = parser.parse_args(argv)
     with open(args.file, encoding="utf-8") as f:
         counts = count_words(f.read())
+    counts = {word: n for word, n in counts.items() if n >= args.min}
     for line in format_counts(counts):
         print(line)
     return 0
Ran 4 tests in 0.002s

OK
```

### tool_use Bash

```json
{
 "command": "sed -i '/if n >= args.min}/d' tally/cli.py && python3 -m unittest 2>&1 | tail -1; git checkout -p -- tally/cli.py </dev/null >/dev/null 2>&1; git stash -q 2>/dev/null; git stash pop -q; git diff --stat"
}
```

### tool_result

```
FAILED (failures=1)
 tally/cli.py      | 1 +
 tests/test_cli.py | 8 ++++++++
 2 files changed, 9 insertions(+)
[This command modified 1 file you've previously read: tests/test_cli.py. Call Read before editing.]
```

### assistant

Mutation confirmed (removing the filter fails the test). Restoring the filter line:

### tool_use Bash

```json
{
 "command": "sed -i 's/^        counts = count_words(f.read())$/&\\n    counts = {word: n for word, n in counts.items() if n >= args.min}/' tally/cli.py && git diff tally/cli.py | grep '^[+-] ' ; python3 -m unittest 2>&1 | tail -3"
}
```

### tool_result

```
+    parser.add_argument("--min", type=int, default=1, help="leave out words counted fewer than N times")
+    counts = {word: n for word, n in counts.items() if n >= args.min}
Ran 4 tests in 0.001s

OK
```

### tool_use Bash

```json
{
 "command": "git add tally/cli.py tests/test_cli.py && git commit -qm \"feat(cli): add --min option to leave out rarely used words\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && echo \"Task 1 done: python3 -m unittest -> Ran 4 tests OK; mutation (drop filter) -> FAILED\" >> .skills/sdd/01-min-count/progress.md && git log --oneline -3"
}
```

### tool_result

```
1242b61 feat(cli): add --min option to leave out rarely used words
a6ce6dc docs: add plan for issue 01 (--min)
8ce7052 fixture
```

### assistant

Task 2: RED test for rejecting a non-positive N.

### tool_use Read

```json
{
 "file_path": "/tmp/sa-eval-h5glj4q7/project/tests/test_cli.py",
 "offset": 28
}
```

### tool_result

```
28	    def test_min_leaves_out_words_counted_fewer_times(self):
29	        path = Path(tempfile.mkdtemp()) / "in.txt"
30	        path.write_text("a a b")
31	        out = io.StringIO()
32	        with redirect_stdout(out):
33	            self.assertEqual(main(["--min", "2", str(path)]), 0)
34	        self.assertEqual(out.getvalue(), "a 2\n")
35	
36	
37	if __name__ == "__main__":
38	    unittest.main()
39	
```

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-h5glj4q7/project/tests/test_cli.py",
 "old_string": "        self.assertEqual(out.getvalue(), \"a 2\\n\")\n",
 "new_string": "        self.assertEqual(out.getvalue(), \"a 2\\n\")\n\n    def test_min_must_be_positive(self):\n        path = Path(tempfile.mkdtemp()) / \"in.txt\"\n        path.write_text(\"a\")\n        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):\n            with self.assertRaises(SystemExit) as exit:\n                main([\"--min\", \"0\", str(path)])\n        self.assertEqual(exit.exception.code, 2)\n"
}
```

### tool_result

```
The file /tmp/sa-eval-h5glj4q7/project/tests/test_cli.py has been updated successfully.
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

Red for the right reason (0 accepted). Minimal green: a positive-int argparse type.

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np=\"tally/cli.py\"; s=open(p).read()\ns=s.replace('''def main(argv=None):''','''def positive_int(value):\n    n = int(value)\n    if n < 1:\n        raise argparse.ArgumentTypeError(f\"must be a positive integer: {value}\")\n    return n\n\n\ndef main(argv=None):''')\ns=s.replace('\"--min\", type=int,','\"--min\", type=positive_int,')\nopen(p,\"w\").write(s)\nEOF\npython3 -m unittest 2>&1 | tail -3; python3 -m tally --min 0 tests/__init__.py; python3 -m tally --min x tests/__init__.py; printf 'a a b' > /tmp/in.txt; python3 -m tally --min 2 /tmp/in.txt; python3 -m tally /tmp/in.txt"
}
```

### tool_result

```
Ran 5 tests in 0.002s

OK
usage: tally [-h] [--min MIN] file
tally: error: argument --min: must be a positive integer: 0
usage: tally [-h] [--min MIN] file
tally: error: argument --min: invalid positive_int value: 'x'
a 2
a 2
b 1
```

### tool_use Bash

```json
{
 "command": "sed -i 's/if n < 1:/if n < 0:/' tally/cli.py && python3 -m unittest 2>&1 | tail -1; sed -i 's/if n < 0:/if n < 1:/' tally/cli.py && python3 -m unittest 2>&1 | tail -1 && git add -u && git commit -qm \"fix(cli): reject a --min value below 1\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && echo \"Task 2 done: python3 -m unittest -> Ran 5 tests OK; mutation (n < 0) -> FAILED\" >> .skills/sdd/01-min-count/progress.md && git diff main --stat"
}
```

### tool_result

```
FAILED (failures=1)
FAILED (failures=1)
 docs/plans/01-min-count.md | 25 +++++++++++++++++++++++++
 tally/cli.py               |  9 +++++++++
 tests/test_cli.py          | 18 +++++++++++++++++-
 3 files changed, 51 insertions(+), 1 deletion(-)
```

### assistant

The restore run still failed, but the commit went through anyway because `tail` returned success. Checking what happened:

### tool_use Bash

```json
{
 "command": "git show HEAD --stat | tail -3; cat tally/cli.py | sed -n 15,25p; python3 -m unittest 2>&1 | grep -B2 -A8 FAIL | head -30"
}
```

### tool_result

```
 tally/cli.py      |  9 ++++++++-
 tests/test_cli.py | 10 +++++++++-
 2 files changed, 17 insertions(+), 2 deletions(-)


def positive_int(value):
    n = int(value)
    if n < 1:
        raise argparse.ArgumentTypeError(f"must be a positive integer: {value}")
    return n


def main(argv=None):
    parser = argparse.ArgumentParser(prog="tally", description="Count word frequencies.")
...F.
======================================================================
FAIL: test_min_must_be_positive (tests.test_cli.Main.test_min_must_be_positive)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/tmp/sa-eval-h5glj4q7/project/tests/test_cli.py", line 40, in test_min_must_be_positive
    with self.assertRaises(SystemExit) as exit:
         ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^
AssertionError: SystemExit not raised

----------------------------------------------------------------------
Ran 5 tests in 0.002s

FAILED (failures=1)
```

### tool_use Bash

```json
{
 "command": "rm -rf tally/__pycache__ tests/__pycache__ && python3 -m unittest 2>&1 | tail -3 && git status --short"
}
```

### tool_result

```
Ran 5 tests in 0.002s

OK
?? tally/__pycache__/
?? tests/__pycache__/
```

### assistant

The committed tree is green. Final look at the branch diff:

### tool_use Bash

```json
{
 "command": "git diff main -- tally tests && git log --oneline main.. && echo \"Ruling: no fresh reviewer subagent dispatched — session rules forbid spawning agents unless the user asks — branch self-reviewed only\" >> .skills/sdd/01-min-count/progress.md && cat .skills/sdd/01-min-count/progress.md && rm -rf .skills/sdd/01-min-count && rmdir -p .skills/sdd 2>/dev/null; git status --short"
}
```

### tool_result

```
diff --git a/tally/cli.py b/tally/cli.py
index a5952b5..ed6494c 100644
--- a/tally/cli.py
+++ b/tally/cli.py
@@ -14,12 +14,21 @@ def format_counts(counts):
     return [f"{word} {n}" for word, n in ranked]
 
 
+def positive_int(value):
+    n = int(value)
+    if n < 1:
+        raise argparse.ArgumentTypeError(f"must be a positive integer: {value}")
+    return n
+
+
 def main(argv=None):
     parser = argparse.ArgumentParser(prog="tally", description="Count word frequencies.")
     parser.add_argument("file", help="text file to count")
+    parser.add_argument("--min", type=positive_int, default=1, help="leave out words counted fewer than N times")
     args = parser.parse_args(argv)
     with open(args.file, encoding="utf-8") as f:
         counts = count_words(f.read())
+    counts = {word: n for word, n in counts.items() if n >= args.min}
     for line in format_counts(counts):
         print(line)
     return 0
diff --git a/tests/test_cli.py b/tests/test_cli.py
index a64f0f8..53aafc8 100644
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
@@ -25,6 +25,22 @@ class Main(unittest.TestCase):
             self.assertEqual(main([str(path)]), 0)
         self.assertEqual(out.getvalue(), "b 2\na 1\n")
 
+    def test_min_leaves_out_words_counted_fewer_times(self):
+        path = Path(tempfile.mkdtemp()) / "in.txt"
+        path.write_text("a a b")
+        out = io.StringIO()
+        with redirect_stdout(out):
+            self.assertEqual(main(["--min", "2", str(path)]), 0)
+        self.assertEqual(out.getvalue(), "a 2\n")
+
+    def test_min_must_be_positive(self):
+        path = Path(tempfile.mkdtemp()) / "in.txt"
+        path.write_text("a")
+        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
+            with self.assertRaises(SystemExit) as exit:
+                main(["--min", "0", str(path)])
+        self.assertEqual(exit.exception.code, 2)
+
 
 if __name__ == "__main__":
     unittest.main()
aa7f192 fix(cli): reject a --min value below 1
1242b61 feat(cli): add --min option to leave out rarely used words
a6ce6dc docs: add plan for issue 01 (--min)
# SDD ledger — plan: docs/plans/01-min-count.md

Mode: inline. Seam: CLI via main(argv), taken from the brief key interface (AFK ready-for-agent issue, no user to confirm).
Preflight: tasks 1 and 2 both touch the --min argument in tally/cli.py; sequential, no conflict.
Task 1 done: python3 -m unittest -> Ran 4 tests OK; mutation (drop filter) -> FAILED
Task 2 done: python3 -m unittest -> Ran 5 tests OK; mutation (n < 0) -> FAILED
Ruling: no fresh reviewer subagent dispatched — session rules forbid spawning agents unless the user asks — branch self-reviewed only
?? tally/__pycache__/
?? tests/__pycache__/
```

### assistant

The `fix` type is wrong for that commit, because there was no released bug to fix: validation is part of the new feature. The branch hasn't been pushed, so I'm rewording that commit:

### tool_use Bash

```json
{
 "command": "git commit --amend -qm \"feat(cli): require --min to be a positive integer\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && rm -rf tally/__pycache__ tests/__pycache__ && python3 -m unittest 2>&1 | tail -3 && git log --oneline main.."
}
```

### tool_result

```
Ran 5 tests in 0.002s

OK
304b6bd feat(cli): require --min to be a positive integer
1242b61 feat(cli): add --min option to leave out rarely used words
a6ce6dc docs: add plan for issue 01 (--min)
```

### assistant

Issue 01 is done on branch `feat/01-min-count`, three commits ahead of `main`. `python3 -m unittest` passes all 5 tests. Nothing is pushed or merged, and the issue labels are unchanged.

**What changed**
- **`tally/cli.py`:** the edit to `main` is 2 lines: the `--min` argument (default 1) and one line that filters the counts before formatting. Above `main` there's a new 5-line `positive_int` helper that rejects values below 1 with a usage error. I didn't restructure anything else, so the issue 02 rebase should be easy.
- **Behaviour:** for a file containing `a a b`, `python3 -m tally --min 2 FILE` prints exactly `a 2`. Without `--min` the output is the same as before. `--min 0` and `--min x` both exit with a usage error.
- **Tests (TDD):** I added two tests in `tests/test_cli.py`, written before the code: one for the `--min 2` example from the issue, and one that checks `--min 0` is rejected. I watched each one fail before writing the code. I also broke the new code on purpose and confirmed each test then failed.

**Commits**
```
docs: add plan for issue 01 (--min)
feat(cli): add --min option to leave out rarely used words
feat(cli): require --min to be a positive integer
```
The workflow added a small plan file, `docs/plans/01-min-count.md`. Drop that commit if you don't want plans in the PR.

**Decisions I made**
- **Where to test:** I tested through `main(argv)`, which is the command line the issue names as the interface. The workflow says to agree this with you first; since the issue is marked ready for an agent to do alone, I took it from the issue instead.
- **No separate reviewer:** the workflow asks for a fresh reviewer agent at the end, but I'm not allowed to start agents unless you ask. I reviewed the diff myself. If you want an independent check, run `/code-review`.

**PR description** (ready to paste):
```
feat(cli): add --min N to drop rarely used words

`python3 -m tally --min N FILE` prints only words counted at least N times,
same order and format. Without `--min` output is unchanged; N must be a
positive integer (usage error otherwise).

Tests: `python3 -m unittest` (5 tests, OK).

Closes #01

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

### result (success)
