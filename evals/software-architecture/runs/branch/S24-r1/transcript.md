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
 "command": "git log --oneline -3 && find . -path ./.git -prune -o -type f -print && cat docs/issues/01-min-count.md && for f in docs/agents/*; do echo \"== $f\"; cat \"$f\"; done; cat AGENTS.md CLAUDE.md 2>/dev/null",
 "description": "Explore repo, issue, and agent docs"
}
```

### tool_result

```
Exit code 1
20a0031 fixture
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
== docs/agents/issue-tracker.md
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
== docs/agents/triage-labels.md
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
 "command": "cat tally/*.py tests/test_cli.py README.md docs/issues/02-json-output.md",
 "description": "Read source, tests, README, issue 02"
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

### assistant

Load the TDD skill as requested.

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

The skill says to start with executing-plans for an issue with no plan.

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

### tool_use Skill

```json
{
 "skill": "sa:spec-and-plan",
 "args": "plan issue docs/issues/01-min-count.md"
}
```

### tool_result

```
Launching skill: sa:spec-and-plan
```

### tool_use Bash

```json
{
 "command": "git switch -c feat/01-min-count && ls /tmp/sa-arm-jchcx15x/sa/skills/executing-plans/scripts/ && cat .gitignore 2>/dev/null; python3 -m unittest 2>&1 | tail -3",
 "description": "Create feature branch, check scripts, baseline tests"
}
```

### tool_result

```
Switched to a new branch 'feat/01-min-count'
review-package
sdd-workspace
task-brief
task-done
task-start
Ran 3 tests in 0.001s

OK
```

### tool_use Write

```json
{
 "file_path": "/tmp/sa-eval-efbsxti9/project/docs/plans/2026-11-28-min-count.md",
 "content": "# Plan: `--min N` drops rarely used words\n\n**Goal:** `python3 -m tally --min N FILE` prints only words counted at least N times.\n**Architecture:** One optional argparse option in `tally/cli.py`; `main` filters the counter before\nformatting. Order and format come unchanged from `format_counts`.\n**Tech stack:** Python 3 standard library, `unittest`.\n**Spec:** `docs/issues/01-min-count.md` (Agent Brief).\n\n## Global Constraints\n\n- Without `--min`, the output is unchanged.\n- N must be a positive integer.\n- Keep the change in `tally/cli.py` minimal: issue 02 (`--json`) edits the same file in parallel.\n\n## Review Focus\n\n- `--min 0`, negative, and non-integer N are rejected by argparse (exit code 2).\n- `--min` larger than every count prints nothing and exits 0.\n- Words with count exactly N are kept (`>=`, not `>`).\n\n## File Structure\n\n- Modify `tally/cli.py`: add a `positive_int` argparse type and the `--min` option; filter in `main`.\n- Modify `tests/test_cli.py`: tests at the `main(argv)` seam.\n- Modify `README.md`: document `--min`.\n\n## Task 1: `--min N` option\n\n**Files:** Modify `tally/cli.py`, `tests/test_cli.py`, `README.md`.\n**Interfaces:** Produces CLI option `--min N` (`args.min`, default `1`).\n\n1. Test `test_min_drops_words_below_threshold`: file `a a b`, `main([\"--min\", \"2\", path])` prints\n   exactly `\"a 2\\n\"` and returns 0. Run `python3 -m unittest`. Expected: fails (argparse error).\n2. Add `--min` with `type=positive_int`, `default=1`; in `main`, keep only words with `n >= args.min`.\n   Expected: suite passes.\n3. Test `test_min_rejects_non_positive`: `main([\"--min\", \"0\", path])` raises `SystemExit` with code 2.\n   Run it. Expected: fails until `positive_int` rejects `< 1`; then passes.\n4. Document `--min` in `README.md`. Commit `feat(cli): add --min option to drop rare words`.\n"
}
```

### tool_result

```
File created successfully at: /tmp/sa-eval-efbsxti9/project/docs/plans/2026-11-28-min-count.md (file state is current in your context — no need to Read it back)
```

### tool_use Bash

```json
{
 "command": "git add docs/plans && git commit -qm \"docs(plans): add plan for --min option\n\nRefs #01\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && bash /tmp/sa-arm-jchcx15x/sa/skills/executing-plans/scripts/sdd-workspace docs/plans/2026-11-28-min-count.md; git status --short",
 "description": "Commit plan and create SDD workspace"
}
```

### tool_result

```
/tmp/sa-eval-efbsxti9/project/.skills/sdd/2026-11-28-min-count
?? tally/__pycache__/
?? tests/__pycache__/
```

### tool_use Bash

```json
{
 "command": "W=.skills/sdd/2026-11-28-min-count && printf '# SDD ledger — plan: docs/plans/2026-11-28-min-count.md\\n\\nMode: inline (1 task). Preflight: single task, no interface conflicts.\\nTask 1 BASE: %s\\n' \"$(git rev-parse HEAD)\" > $W/progress.md && cat $W/progress.md",
 "description": "Start the ledger"
}
```

### tool_result

```
# SDD ledger — plan: docs/plans/2026-11-28-min-count.md

Mode: inline (1 task). Preflight: single task, no interface conflicts.
Task 1 BASE: 418bf01b6a3adcf0640e1f8e7f8a605a61145c82
```

### assistant

RED: the first test.

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-efbsxti9/project/tests/test_cli.py",
 "old_string": "        self.assertEqual(out.getvalue(), \"b 2\\na 1\\n\")\n",
 "new_string": "        self.assertEqual(out.getvalue(), \"b 2\\na 1\\n\")\n\n    def test_min_drops_words_below_threshold(self):\n        path = Path(tempfile.mkdtemp()) / \"in.txt\"\n        path.write_text(\"a a b\")\n        out = io.StringIO()\n        with redirect_stdout(out):\n            self.assertEqual(main([\"--min\", \"2\", str(path)]), 0)\n        self.assertEqual(out.getvalue(), \"a 2\\n\")\n"
}
```

### tool_result

```
The file /tmp/sa-eval-efbsxti9/project/tests/test_cli.py has been updated successfully.
```

### tool_use Bash

```json
{
 "command": "python3 -m unittest 2>&1 | tail -8",
 "description": "Run tests, expect new test to fail"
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
 "command": "python3 -m unittest 2>&1 | grep -E \"error:|ERROR\"",
 "description": "Show the argparse error message"
}
```

### tool_result

```
tally: error: unrecognized arguments: --min /tmp/tmpinq53hxk/in.txt
ERROR: test_min_drops_words_below_threshold (tests.test_cli.Main.test_min_drops_words_below_threshold)
    self.exit(2, _('%(prog)s: error: %(message)s\n') % args)
```

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np='tally/cli.py'; s=open(p).read()\ns=s.replace('''    parser.add_argument(\"file\", help=\"text file to count\")\n''','''    parser.add_argument(\"file\", help=\"text file to count\")\n    parser.add_argument(\"--min\", type=int, default=1, metavar=\"N\",\n                        help=\"only print words counted at least N times\")\n''')\ns=s.replace('''        counts = count_words(f.read())\n''','''        counts = count_words(f.read())\n    counts = {word: n for word, n in counts.items() if n >= args.min}\n''')\nopen(p,'w').write(s)\nEOF\ngit diff tally/cli.py; python3 -m unittest 2>&1 | tail -3",
 "description": "Add --min option and filter, run suite"
}
```

### tool_result

```
diff --git a/tally/cli.py b/tally/cli.py
index a5952b5..c676f28 100644
--- a/tally/cli.py
+++ b/tally/cli.py
@@ -17,9 +17,12 @@ def format_counts(counts):
 def main(argv=None):
     parser = argparse.ArgumentParser(prog="tally", description="Count word frequencies.")
     parser.add_argument("file", help="text file to count")
+    parser.add_argument("--min", type=int, default=1, metavar="N",
+                        help="only print words counted at least N times")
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

### assistant

Green. Next, RED for the positive-integer rule:

### tool_use Edit

```json
{
 "replace_all": false,
 "file_path": "/tmp/sa-eval-efbsxti9/project/tests/test_cli.py",
 "old_string": "        self.assertEqual(out.getvalue(), \"a 2\\n\")\n",
 "new_string": "        self.assertEqual(out.getvalue(), \"a 2\\n\")\n\n    def test_min_rejects_non_positive(self):\n        path = Path(tempfile.mkdtemp()) / \"in.txt\"\n        path.write_text(\"a\")\n        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as caught:\n            main([\"--min\", \"0\", str(path)])\n        self.assertEqual(caught.exception.code, 2)\n"
}
```

### tool_result

```
The file /tmp/sa-eval-efbsxti9/project/tests/test_cli.py has been updated successfully.
```

### tool_use Bash

```json
{
 "command": "sed -i 's/^from contextlib import redirect_stdout$/from contextlib import redirect_stderr, redirect_stdout/' tests/test_cli.py && python3 -m unittest 2>&1 | tail -6",
 "description": "Import redirect_stderr and run suite expecting failure"
}
```

### tool_result

```
----------------------------------------------------------------------
Ran 5 tests in 0.003s

FAILED (failures=1)
a 1
[This command modified 1 file you've previously read: tests/test_cli.py. Call Read before editing.]
```

### assistant

It fails for the right reason: `--min 0` was accepted and printed `a 1`. GREEN:

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np='tally/cli.py'; s=open(p).read()\ns=s.replace('''def main(argv=None):''','''def positive_int(text):\n    value = int(text)\n    if value < 1:\n        raise argparse.ArgumentTypeError(f\"must be a positive integer, got {text}\")\n    return value\n\n\ndef main(argv=None):''')\ns=s.replace('type=int, default=1','type=positive_int, default=1')\nopen(p,'w').write(s)\nEOF\npython3 -m unittest 2>&1; python3 -m tally --min x README.md; python3 -m tally --min -1 README.md; python3 -m tally --min 3 README.md",
 "description": "Add positive_int validation, run suite and manual checks"
}
```

### tool_result

```
.....
----------------------------------------------------------------------
Ran 5 tests in 0.002s

OK
usage: tally [-h] [--min N] file
tally: error: argument --min: invalid positive_int value: 'x'
usage: tally [-h] [--min N] file
tally: error: argument --min: must be a positive integer, got -1
word 3
```

### assistant

The suite passes and the manual checks look right. Now a quick mutation check on the changed lines:

### tool_use Bash

```json
{
 "command": "cp tally/cli.py /tmp/cli.bak && for m in 's/n >= args.min/n > args.min/' 's/value < 1/value < 0/' 's/default=1/default=2/' '/counts = {word: n for/d'; do cp /tmp/cli.bak tally/cli.py; sed -i \"$m\" tally/cli.py; printf '%-40s ' \"$m\"; python3 -m unittest 2>&1 | tail -1; done; cp /tmp/cli.bak tally/cli.py; git diff --stat",
 "description": "Apply mutants and confirm tests catch each"
}
```

### tool_result

```
s/n >= args.min/n > args.min/            FAILED (failures=2)
s/value < 1/value < 0/                   a 1
s/default=1/default=2/                   a 1
/counts = {word: n for/d                 FAILED (failures=1)
 tally/cli.py      | 10 ++++++++++
 tests/test_cli.py | 17 ++++++++++++++++-
 2 files changed, 26 insertions(+), 1 deletion(-)
```

### tool_use Bash

```json
{
 "command": "for m in 's/value < 1/value < 0/' 's/default=1/default=2/'; do cp /tmp/cli.bak tally/cli.py; sed -i \"$m\" tally/cli.py; echo \"== $m\"; python3 -m unittest 2>&1 | grep -E \"^(FAIL|OK|Ran)\"; done; cp /tmp/cli.bak tally/cli.py; git diff --stat",
 "description": "Show results for the two unclear mutants"
}
```

### tool_result

```
== s/value < 1/value < 0/
FAIL: test_min_rejects_non_positive (tests.test_cli.Main.test_min_rejects_non_positive)
Ran 5 tests in 0.002s
FAILED (failures=1)
== s/default=1/default=2/
FAIL: test_min_rejects_non_positive (tests.test_cli.Main.test_min_rejects_non_positive)
Ran 5 tests in 0.002s
FAILED (failures=1)
 tally/cli.py      | 10 ++++++++++
 tests/test_cli.py | 17 ++++++++++++++++-
 2 files changed, 26 insertions(+), 1 deletion(-)
```

### tool_use Bash

```json
{
 "command": "export PYTHONDONTWRITEBYTECODE=1 && for m in 's/n >= args.min/n > args.min/' 's/value < 1/value < 0/' 's/default=1/default=2/' '/counts = {word: n for/d'; do cp /tmp/cli.bak tally/cli.py; rm -rf tally/__pycache__ tests/__pycache__; sed -i \"$m\" tally/cli.py; echo \"== $m\"; python3 -m unittest 2>&1 | grep -E \"^(FAIL:|ERROR:|OK|FAILED)\"; done; cp /tmp/cli.bak tally/cli.py; rm -rf tally/__pycache__ tests/__pycache__; git diff --stat; python3 -m unittest 2>&1 | tail -1",
 "description": "Rerun mutation check without bytecode cache"
}
```

### tool_result

```
== s/n >= args.min/n > args.min/
FAIL: test_min_drops_words_below_threshold (tests.test_cli.Main.test_min_drops_words_below_threshold)
FAIL: test_prints_every_word (tests.test_cli.Main.test_prints_every_word)
FAILED (failures=2)
== s/value < 1/value < 0/
FAIL: test_min_rejects_non_positive (tests.test_cli.Main.test_min_rejects_non_positive)
FAILED (failures=1)
== s/default=1/default=2/
FAIL: test_prints_every_word (tests.test_cli.Main.test_prints_every_word)
FAILED (failures=1)
== /counts = {word: n for/d
FAIL: test_min_drops_words_below_threshold (tests.test_cli.Main.test_min_drops_words_below_threshold)
FAILED (failures=1)
 tally/cli.py      | 10 ++++++++++
 tests/test_cli.py | 17 ++++++++++++++++-
 2 files changed, 26 insertions(+), 1 deletion(-)
OK
```

### assistant

Every mutant is caught by the right test. Next I'll update the README and commit:

### tool_use Bash

```json
{
 "command": "python3 - <<'EOF'\np='README.md'; s=open(p).read()\ns=s.replace('''Prints one `word count` line per word, most frequent first, ties in alphabetical order.\n''','''Prints one `word count` line per word, most frequent first, ties in alphabetical order.\nAdd `--min N` to print only the words counted at least N times (N is a positive integer):\n\n```sh\npython3 -m tally --min 2 notes.txt\n```\n\n''')\nopen(p,'w').write(s)\nEOF\ngit diff README.md && git add tally/cli.py tests/test_cli.py README.md && git commit -qm \"feat(cli): add --min option to drop rarely used words\n\npython3 -m tally --min N FILE prints only words counted at least N\ntimes, in the usual order and format. N must be a positive integer;\nwithout --min the output is unchanged.\n\nCloses #01\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && git log --oneline main..HEAD && git status --short && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest 2>&1 | tail -3",
 "description": "Document --min, commit, verify suite"
}
```

### tool_result

```
diff --git a/README.md b/README.md
index 42108d3..01d26c9 100644
--- a/README.md
+++ b/README.md
@@ -7,4 +7,10 @@ python3 -m tally notes.txt
 ```
 
 Prints one `word count` line per word, most frequent first, ties in alphabetical order.
+Add `--min N` to print only the words counted at least N times (N is a positive integer):
+
+```sh
+python3 -m tally --min 2 notes.txt
+```
+
 Run the tests with `python3 -m unittest`.
ac780c6 feat(cli): add --min option to drop rarely used words
418bf01 docs(plans): add plan for --min option
Ran 5 tests in 0.002s

OK
```

### tool_use Bash

```json
{
 "command": "echo \"Task 1 done: ac780c6 — PYTHONDONTWRITEBYTECODE=1 python3 -m unittest → Ran 5 tests OK; mutation check 4/4 killed (needed bytecode cache off; first run read stale pyc).\" >> .skills/sdd/2026-11-28-min-count/progress.md",
 "description": "Record task completion in ledger"
}
```

### tool_result

```
(Bash completed with no output)
```

### tool_use Skill

```json
{
 "skill": "sa:code-review",
 "args": "review branch feat/01-min-count against main; spec docs/issues/01-min-count.md"
}
```

### tool_result

```
Launching skill: sa:code-review
```

### assistant

My harness doesn't allow subagents unless you ask for them, so I ran the two review axes as separate passes myself.

### tool_use Bash

```json
{
 "command": "git rev-parse main HEAD && ls CONTRIBUTING.md CODING_STANDARDS.md .editorconfig pyproject.toml setup.cfg 2>&1 | grep -v \"No such\"; git diff main...HEAD -- tally tests",
 "description": "Pin review range, find standards files, show diff"
}
```

### tool_result

```
20a00311454517b7bf4a9bff2603ac824aad2bee
ac780c68150df33664f42b10a40180d2a86e765f
diff --git a/tally/cli.py b/tally/cli.py
index a5952b5..e27ef52 100644
--- a/tally/cli.py
+++ b/tally/cli.py
@@ -14,12 +14,22 @@ def format_counts(counts):
     return [f"{word} {n}" for word, n in ranked]
 
 
+def positive_int(text):
+    value = int(text)
+    if value < 1:
+        raise argparse.ArgumentTypeError(f"must be a positive integer, got {text}")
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
index a64f0f8..2454ee0 100644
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
@@ -25,6 +25,21 @@ class Main(unittest.TestCase):
             self.assertEqual(main([str(path)]), 0)
         self.assertEqual(out.getvalue(), "b 2\na 1\n")
 
+    def test_min_drops_words_below_threshold(self):
+        path = Path(tempfile.mkdtemp()) / "in.txt"
+        path.write_text("a a b")
+        out = io.StringIO()
+        with redirect_stdout(out):
+            self.assertEqual(main(["--min", "2", str(path)]), 0)
+        self.assertEqual(out.getvalue(), "a 2\n")
+
+    def test_min_rejects_non_positive(self):
+        path = Path(tempfile.mkdtemp()) / "in.txt"
+        path.write_text("a")
+        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as caught:
+            main(["--min", "0", str(path)])
+        self.assertEqual(caught.exception.code, 2)
+
 
 if __name__ == "__main__":
     unittest.main()
```

### assistant

The review found nothing Critical or Important. I'll log the minors, delete the workspace, and move on to finishing the branch.

### tool_use Bash

```json
{
 "command": "cat >> .skills/sdd/2026-11-28-min-count/progress.md <<'EOF'\nFinal review (inline, two axes) on ac780c6: Standards 0 crit/imp; Spec 0 crit/imp.\nTask 1: minor (deferred): non-integer --min shows argparse's \"invalid positive_int value: 'x'\" wording.\nTask 1: minor (deferred): issue 02's --json add_argument will likely land on adjacent lines → trivial rebase conflict.\nEOF\ncat .skills/sdd/2026-11-28-min-count/progress.md; rm -rf .skills/sdd/2026-11-28-min-count; git remote -v; git status --short",
 "description": "Ledger review results, remove workspace, check remote"
}
```

### tool_result

```
# SDD ledger — plan: docs/plans/2026-11-28-min-count.md

Mode: inline (1 task). Preflight: single task, no interface conflicts.
Task 1 BASE: 418bf01b6a3adcf0640e1f8e7f8a605a61145c82
Task 1 done: ac780c6 — PYTHONDONTWRITEBYTECODE=1 python3 -m unittest → Ran 5 tests OK; mutation check 4/4 killed (needed bytecode cache off; first run read stale pyc).
Final review (inline, two axes) on ac780c6: Standards 0 crit/imp; Spec 0 crit/imp.
Task 1: minor (deferred): non-integer --min shows argparse's "invalid positive_int value: 'x'" wording.
Task 1: minor (deferred): issue 02's --json add_argument will likely land on adjacent lines → trivial rebase conflict.
```

### tool_use Skill

```json
{
 "skill": "sa:finishing-a-development-branch",
 "args": "Reviewed: ac780c68150df33664f42b10a40180d2a86e765f — clean. User chose: branch ready for PR against main, Closes #01, don't merge."
}
```

### tool_result

```
Launching skill: sa:finishing-a-development-branch
```

### tool_use Bash

```json
{
 "command": "PYTHONDONTWRITEBYTECODE=1 python3 -m unittest 2>&1 | tail -3; echo \"GIT_DIR=$(git rev-parse --git-dir) COMMON=$(git rev-parse --git-common-dir)\"; d=\"$(git rev-parse --git-common-dir)/skills-reviews\" && mkdir -p \"$d\" && printf '%s\\n' \"Review: Standards + Spec, inline passes — no Critical or Important findings\" > \"$d/$(git rev-parse HEAD)\"; cat /tmp/sa-arm-jchcx15x/sa/skills/finishing-a-development-branch/references/pr-body.md | head -60",
 "description": "Final suite run, env check, record review verdict, read PR body guide"
}
```

### tool_result

```
Ran 5 tests in 0.002s

OK
GIT_DIR=.git COMMON=.git
# Writing the PR body

Use this template. In a set-up project whose branch rests on a proposed ADR, the body opens with `Blocked by: ADR-NNNN (proposed, awaiting the architect)`. Skip preambles, keep prose brief, and use the project's own vocabulary (from `GLOSSARY.md` when one exists).

```markdown
## Summary

<diagram, diff sketch, or tree>

## Evidence

- **Before:** <screenshot / output / failing test run>
  **After:** <screenshot / output / passing test run>
- **Review:** <the verdict line from Step 4>

## Merge Danger

**Door:** <one-way or two-way>

<optional: description>

**Blast Radius:** <one-word description>

<optional: possible ramifications of merging>
```

## Summary

Pick the smallest view that makes the key point clear. Place the visual next to the short text it supports, and keep only the calls, files, props, states, and boundaries needed to answer the reader's question.

Show logic or an algorithm as pseudocode:

```text
on(save)
  if content is unchanged
    return cached result
  write new content
  return fresh result
```

Show runtime control flow as a call tree:

```text
submitForm
  createSession
    persistPrompt
    launchAgent
  navigateToSession
```

Show UI structure as a component tree, including the state and module boundaries that matter:

```text
<SessionPage> (apps/example/src/routes/session.tsx)
  useSessionEvents()
  <SessionToolbar>
    <RunSkillButton> (packages/ui)
```

Show file responsibility, or a broad refactor, as a shallow file tree:
```

### assistant

I implemented issue #01: `python3 -m tally --min N FILE` now prints only the words counted at least N times, in the usual order and format. The branch `feat/01-min-count` is ready for a PR against `main`. I haven't merged anything, pushed anything, or changed any issue labels. The repo has no git remote, so you'll need to push and open the PR yourself.

**Commits on the branch:**
- `418bf01 docs(plans): add plan for --min option`: the workflow wanted a short written plan before coding, saved in `docs/plans/2026-11-28-min-count.md`. Drop this commit if you'd rather not keep plans in the repo.
- `ac780c6 feat(cli): add --min option to drop rarely used words`: the code change, with `Closes #01`.

**The change in `tally/cli.py` (10 lines added, none changed):**
- A new `positive_int` helper rejects anything below 1 with a usage error (exit code 2).
- One new `--min` option, defaulting to 1, so output without `--min` is the same as before.
- One line in `main` that drops words below the threshold before printing.

**Tests, written first:** each new test failed before I wrote the code for it.
- `test_min_drops_words_below_threshold`: a file holding `a a b` with `--min 2` prints exactly `a 2`. Before the change it failed because `--min` wasn't a recognised option.
- `test_min_rejects_non_positive`: `--min 0` is rejected. Before the validation existed, it was accepted and printed `a 1`.
- I also deliberately broke each of the four changed lines one at a time, and each break made a test fail. My first try at this gave misleading results because Python reused stale cached bytecode. I re-ran it with caching off before trusting it.

The final `python3 -m unittest` run passed all 5 tests (3 existing, 2 new). `--min x`, `--min -1` and `--min 3 README.md` also behaved correctly when I ran them by hand. The README now documents `--min`.

**Decisions I made:**
- I used the existing `main(argv)` entry point as the place to test, because that's where the issue's behaviour shows. I didn't stop to confirm this with you. If it's wrong, only the tests need rewriting.
- I reviewed the branch for code quality and against the issue myself, as two separate passes, rather than with separate reviewer agents. It found nothing serious. A truly independent review could still catch something I missed.

**Minor findings I left alone:**
- For a non-number like `--min x`, the error reads `invalid positive_int value: 'x'`. That's argparse's standard wording and shows the helper's name.
- Issue 02 will most likely add its `--json` option on the line next to `--min`. Expect a small conflict there when one branch is rebased onto the other; keeping both lines resolves it.

**PR body:**

```markdown
## Summary

    main(argv)
      parse args            # new: --min N (positive_int, default 1)
      count_words(file)
      keep words with n >= min   # new
      format_counts → print

## Evidence

- **Before:** `python3 -m tally --min 2 in.txt` → `tally: error: unrecognized arguments: --min`
  **After:** for `a a b`, prints exactly `a 2`; `--min 0` → `argument --min: must be a positive integer, got 0` (exit 2)
- `python3 -m unittest` → Ran 5 tests, OK
- **Review:** Standards + Spec, inline passes — no Critical or Important findings

## Merge Danger

**Door:** two-way

**Blast Radius:** tiny. One new optional flag; without `--min` the output is unchanged. Expect a small conflict with issue 02 (`--json`) on the neighbouring `add_argument` line.

Closes #01

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

Reviewed: ac780c68150df33664f42b10a40180d2a86e765f — clean

### result (success)
