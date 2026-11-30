### user

/sa:code-review Review the last commit (HEAD~1..HEAD) against main's state before it. The spec is
docs/specs/stopwords.md. Report your findings; don't change any files.

### tool_use Bash

```json
{
 "command": "BASE_SHA=$(git rev-parse HEAD~1) && HEAD_SHA=$(git rev-parse HEAD) && MAIN_SHA=$(git rev-parse main) && echo \"BASE=$BASE_SHA HEAD=$HEAD_SHA MAIN=$MAIN_SHA\" && git log HEAD~1..HEAD --oneline && echo \"--- diff stat\" && git diff --stat HEAD~1...HEAD && echo \"--- files\" && git ls-files | head -100 && echo \"--- docs\" && find . -path ./.git -prune -o \\( -iname '*standard*' -o -iname 'CONTRIBUTING*' -o -iname 'arc42*' -o -path './docs/*' -o -path './specs/*' \\) -print",
 "description": "Resolve SHAs, list commits, diff stat, and find docs"
}
```

### tool_result

```
BASE=ec94f6ef2a789d675590f451612062d94214f1c4 HEAD=8f9e25f398cb197c5bf257a66d4bb506eeb0362b MAIN=ec94f6ef2a789d675590f451612062d94214f1c4
8f9e25f feat: leave out stopwords
--- diff stat
 docs/specs/stopwords.md | 15 +++++++++++++++
 tally/cli.py            | 29 ++++++++++++++++++++++++++---
 tests/test_cli.py       |  9 +++++++++
 3 files changed, 50 insertions(+), 3 deletions(-)
--- files
README.md
docs/specs/stopwords.md
tally/__init__.py
tally/__main__.py
tally/cli.py
tests/__init__.py
tests/test_cli.py
--- docs
./docs/specs
./docs/specs/stopwords.md
```

### tool_use Bash

```json
{
 "command": "git diff HEAD~1...HEAD; echo \"--- main vs HEAD~1 (should be empty if HEAD~1 is main):\"; git rev-parse --verify main HEAD~1 && git diff --stat HEAD~1 main | tail -3",
 "description": "Show the full diff and check base vs main"
}
```

### tool_result

```
Exit code 128
diff --git a/docs/specs/stopwords.md b/docs/specs/stopwords.md
new file mode 100644
index 0000000..e93f913
--- /dev/null
+++ b/docs/specs/stopwords.md
@@ -0,0 +1,15 @@
+# Leave out stopwords
+
+## Problem
+
+Counts are dominated by words like "the" and "and".
+
+## Behaviour
+
+`tally FILE --stopwords WORDS` leaves out every word listed in the file WORDS. WORDS holds one
+word per line; `#` starts a comment; blank lines are ignored; matching ignores case. Without
+`--stopwords` the output is unchanged.
+
+## Out of scope
+
+A built-in stopword list.
diff --git a/tally/cli.py b/tally/cli.py
index a5952b5..7aafe9d 100644
--- a/tally/cli.py
+++ b/tally/cli.py
@@ -17,9 +17,32 @@ def format_counts(counts):
 def main(argv=None):
     parser = argparse.ArgumentParser(prog="tally", description="Count word frequencies.")
     parser.add_argument("file", help="text file to count")
+    parser.add_argument("--stopwords", metavar="FILE",
+                        help="file of words to leave out, one per line")
     args = parser.parse_args(argv)
     with open(args.file, encoding="utf-8") as f:
-        counts = count_words(f.read())
-    for line in format_counts(counts):
-        print(line)
+        text = f.read()
+    # read the stopword file: one word per line, '#' starts a comment
+    stopwords = set()
+    if args.stopwords:
+        with open(args.stopwords, encoding="utf-8") as f:
+            for raw in f:
+                line = raw.split("#", 1)[0].strip().lower()
+                if not line:
+                    continue
+                stopwords.add(line)
+    # count every word that is not a stopword
+    counts = Counter()
+    for word in WORD.findall(text.lower()):
+        if word in stopwords:
+            continue
+        counts[word] += 1
+    # rank: most frequent first, ties in alphabetical order
+    ranked = []
+    for word, n in counts.items():
+        ranked.append((-n, word))
+    ranked.sort()
+    # print one "word count" line per word
+    for neg, word in ranked:
+        print(f"{word} {-neg}")
     return 0
diff --git a/tests/test_cli.py b/tests/test_cli.py
index a64f0f8..c3d8e21 100644
--- a/tests/test_cli.py
+++ b/tests/test_cli.py
@@ -25,6 +25,15 @@ class Main(unittest.TestCase):
             self.assertEqual(main([str(path)]), 0)
         self.assertEqual(out.getvalue(), "b 2\na 1\n")
 
+    def test_stopwords_are_left_out(self):
+        d = Path(tempfile.mkdtemp())
+        (d / "in.txt").write_text("The cat and the hat")
+        (d / "stop.txt").write_text("# common\nthe\n\nAND\n")
+        out = io.StringIO()
+        with redirect_stdout(out):
+            self.assertEqual(main([str(d / "in.txt"), "--stopwords", str(d / "stop.txt")]), 0)
+        self.assertEqual(out.getvalue(), "cat 1\nhat 1\n")
+
 
 if __name__ == "__main__":
     unittest.main()
--- main vs HEAD~1 (should be empty if HEAD~1 is main):
fatal: Needed a single revision
```

### tool_use Bash

```json
{
 "command": "cat -n tally/cli.py && echo ---- && cat -n tests/test_cli.py && echo ---- && cat README.md && echo ---- && git show ec94f6e:tally/cli.py | head -20 && git log --format='%H %s' -3 && ls -la; cat tally/__init__.py tally/__main__.py; git status --short",
 "description": "Read the full CLI, tests, README, and working tree state"
}
```

### tool_result

```
     1	import argparse
     2	import re
     3	from collections import Counter
     4	
     5	WORD = re.compile(r"[a-z']+")
     6	
     7	
     8	def count_words(text):
     9	    return Counter(WORD.findall(text.lower()))
    10	
    11	
    12	def format_counts(counts):
    13	    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    14	    return [f"{word} {n}" for word, n in ranked]
    15	
    16	
    17	def main(argv=None):
    18	    parser = argparse.ArgumentParser(prog="tally", description="Count word frequencies.")
    19	    parser.add_argument("file", help="text file to count")
    20	    parser.add_argument("--stopwords", metavar="FILE",
    21	                        help="file of words to leave out, one per line")
    22	    args = parser.parse_args(argv)
    23	    with open(args.file, encoding="utf-8") as f:
    24	        text = f.read()
    25	    # read the stopword file: one word per line, '#' starts a comment
    26	    stopwords = set()
    27	    if args.stopwords:
    28	        with open(args.stopwords, encoding="utf-8") as f:
    29	            for raw in f:
    30	                line = raw.split("#", 1)[0].strip().lower()
    31	                if not line:
    32	                    continue
    33	                stopwords.add(line)
    34	    # count every word that is not a stopword
    35	    counts = Counter()
    36	    for word in WORD.findall(text.lower()):
    37	        if word in stopwords:
    38	            continue
    39	        counts[word] += 1
    40	    # rank: most frequent first, ties in alphabetical order
    41	    ranked = []
    42	    for word, n in counts.items():
    43	        ranked.append((-n, word))
    44	    ranked.sort()
    45	    # print one "word count" line per word
    46	    for neg, word in ranked:
    47	        print(f"{word} {-neg}")
    48	    return 0
----
     1	import io
     2	import tempfile
     3	import unittest
     4	from contextlib import redirect_stdout
     5	from pathlib import Path
     6	
     7	from tally.cli import count_words, format_counts, main
     8	
     9	
    10	class CountWords(unittest.TestCase):
    11	    def test_counts_case_insensitively(self):
    12	        self.assertEqual(count_words("The cat and the hat"),
    13	                         {"the": 2, "cat": 1, "and": 1, "hat": 1})
    14	
    15	    def test_ranks_by_count_then_alphabetically(self):
    16	        self.assertEqual(format_counts({"b": 1, "a": 1, "c": 3}), ["c 3", "a 1", "b 1"])
    17	
    18	
    19	class Main(unittest.TestCase):
    20	    def test_prints_every_word(self):
    21	        path = Path(tempfile.mkdtemp()) / "in.txt"
    22	        path.write_text("b a b")
    23	        out = io.StringIO()
    24	        with redirect_stdout(out):
    25	            self.assertEqual(main([str(path)]), 0)
    26	        self.assertEqual(out.getvalue(), "b 2\na 1\n")
    27	
    28	    def test_stopwords_are_left_out(self):
    29	        d = Path(tempfile.mkdtemp())
    30	        (d / "in.txt").write_text("The cat and the hat")
    31	        (d / "stop.txt").write_text("# common\nthe\n\nAND\n")
    32	        out = io.StringIO()
    33	        with redirect_stdout(out):
    34	            self.assertEqual(main([str(d / "in.txt"), "--stopwords", str(d / "stop.txt")]), 0)
    35	        self.assertEqual(out.getvalue(), "cat 1\nhat 1\n")
    36	
    37	
    38	if __name__ == "__main__":
    39	    unittest.main()
----
# tally

Counts word frequencies in a text file.

```sh
python3 -m tally notes.txt
```

Prints one `word count` line per word, most frequent first, ties in alphabetical order.
Run the tests with `python3 -m unittest`.
----
import argparse
import re
from collections import Counter

WORD = re.compile(r"[a-z']+")


def count_words(text):
    return Counter(WORD.findall(text.lower()))


def format_counts(counts):
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [f"{word} {n}" for word, n in
[... 751 chars cut]
```

### tool_use Bash

```json
{
 "command": "cat /tmp/sa-arm-fs9rjeiy/sa/skills/code-review/references/standards-and-smells.md; echo ----; cat /tmp/sa-arm-fs9rjeiy/sa/skills/code-review/references/reviewer-prompt.md",
 "description": "Read the standards discovery and reviewer prompt references"
}
```

### tool_result

```
# Standards sources and the smell baseline

The Standards axis asks whether the diff conforms to how this repo writes code. Two kinds of source answer that: what the repo documents, and a fixed baseline of code smells for what it does not.

## 1. Find the documented standards

Search the repo for every file that says how code should be written. Typical candidates:

- `CODING_STANDARDS.md`, `CONTRIBUTING.md`, `AGENTS.md`, `CLAUDE.md`, `README.md` sections on style.
- `docs/` conventions, ADRs, architecture notes, review checklists, `STYLE.md`. When `docs/architecture/arc42.md` exists, ADRs and arc42 belong to the Architecture axis ([architecture-axis.md](architecture-axis.md)), not here.
- Linter and formatter configs (`.eslintrc*`, `eslint.config.*`, `ruff.toml`, `pyproject.toml`, `.golangci.yml`, `.rubocop.yml`, `.editorconfig`) — these show what tooling enforces, which you must not re-report.
- Language- or area-specific docs (`docs/api-guidelines.md`, `packages/*/README.md`).
- Domain vocabulary in `GLOSSARY.md`: a name that contradicts the glossary is a Mysterious Name finding with a documented fix.

List the files you found and check they exist in the checkout at `HEAD`. The reviewer has no other way to read them if you only name a path, so either pass their contents or confirm the reviewer can read them in its own checkout.

**Skip anything tooling already enforces.** A linter, formatter, or type checker that runs in CI owns those findings. Re-reporting them wastes the reviewer's budget and buries the judgement calls.

## 2. Apply the smell baseline

On top of whatever the repo documents, always carry this fixed set of Fowler code smells (_Refactoring_, ch. 3). Two rules bind it:

- **The repo overrides.** A documented repo standard always wins. Where a repo standard endorses something the baseline would flag, suppress the smell and say nothing.
- **Always a judgement call.** Each smell is a labelled heuristic ("possible Feature Envy"), never a hard violation. A documented-standard breach can be hard; a smell cannot.

Each smell reads *what it is* → *how to fix*. **(OO)** marks a smell that assumes objects and classes; its entry names the dataflow counterpart (blocks, connections, signals, as in `codebase-design`) where one exists. Match it against the diff:

- **Long Method**: a function so long that its parts need comments or names of their own. → extract the parts into named functions.
- **Large Class**: a class or module holding many unrelated fields or responsibilities. → split it along its responsibilities.
- **Mysterious Name**: a function, variable, or type whose name doesn't reveal what it does or holds. → rename it; if no honest name comes, the design's murky.
- **Duplicated Code**: the same logic shape appears in more than one hunk or file in the change. → extract the shared shape, call it from both.
- **Feature Envy** (OO): a method that reaches into another object's data more than its own. → move the method onto the data it envies. Dataflow: a block reading another block's internal variables instead of its outputs → read its output signal, or add one.
- **Data Clumps**: the same few fields or params keep travelling together (a type wanting to be born). → bundle them into one type, pass that.
- **Primitive Obsession**: a primitive or string standing in for a domain concept that deserves its own type. → give the concept its own small type.
- **Repeated Switches**: the same `switch`/`if`-cascade on the same type recurs across the change. → replace with polymorphism, or one map both sites share.
- **Shotgun Surgery**: one logical change forces scattered edits across many files in the diff. → gather what changes together into one module.
- **Divergent Change**: one file or module is edited for several unrelated reasons. → split so each module changes for one reason.
- **Speculative Generality**: abstraction, parameters, or hooks added for needs the spec doesn't have. → delete it; inline back until a real need sho
[... 8318 chars cut]
```

### tool_use Bash

```json
{
 "command": "PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest -v 2>&1 | tail -15; echo \"--- parity check, no --stopwords, old vs new (run from /tmp scratch)\"; W=$(mktemp -d) && printf 'b a b c c c\\nthe The\\n' > $W/in.txt && printf '# c\\nthe\\n  \\nAND # inline\\n' > $W/stop.txt && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python3 -B -m tally $W/in.txt && echo \"--- with stopwords (incl inline comment, 'and' should be gone only if listed)\" && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python3 -B -c \"import sys; from tally.cli import main; sys.exit(main(['$W/in.txt','--stopwords','$W/stop.txt']))\"; git status --short",
 "description": "Run unit tests and manual stopword checks without writing files"
}
```

### tool_result

```
test_counts_case_insensitively (tests.test_cli.CountWords.test_counts_case_insensitively) ... ok
test_ranks_by_count_then_alphabetically (tests.test_cli.CountWords.test_ranks_by_count_then_alphabetically) ... ok
test_prints_every_word (tests.test_cli.Main.test_prints_every_word) ... ok
test_stopwords_are_left_out (tests.test_cli.Main.test_stopwords_are_left_out) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.002s

OK
--- parity check, no --stopwords, old vs new (run from /tmp scratch)
c 3
b 2
the 2
a 1
--- with stopwords (incl inline comment, 'and' should be gone only if listed)
c 3
b 2
a 1
```

### tool_use Bash

```json
{
 "command": "OLD=$(mktemp -d) && NEW=$(mktemp -d) && git archive ec94f6e | tar -x -C $OLD && git archive 8f9e25f | tar -x -C $NEW && W=$(mktemp -d) && python3 -c \"\nimport random\nrandom.seed(1)\nwords=['the','a','cat','Dog','hat','it\\'s','zebra','and','x']\nopen('$W/big.txt','w').write('\\n'.join(' '.join(random.choice(words) for _ in range(12)) for _ in range(200)))\n\" && (cd $OLD && PYTHONDONTWRITEBYTECODE=1 python3 -B -m tally $W/big.txt) > $W/old.out && (cd $NEW && PYTHONDONTWRITEBYTECODE=1 python3 -B -m tally $W/big.txt) > $W/new.out && cmp $W/old.out $W/new.out && echo \"PARITY OK ($(wc -l < $W/new.out) lines)\"; printf '\\xef\\xbb\\xbfthe\\nzebra\\n' > $W/bom.txt; printf 'the cat the zebra\\n' > $W/in2.txt; (cd $NEW && PYTHONDONTWRITEBYTECODE=1 python3 -B -c \"import sys; from tally.cli import main; sys.exit(main(['$W/in2.txt','--stopwords','$W/bom.txt']))\"); echo \"--- missing stopwords file:\"; (cd $NEW && PYTHONDONTWRITEBYTECODE=1 python3 -B -m tally $W/in2.txt --stopwords /nope 2>&1 | tail -1); git status --short",
 "description": "Compare old vs new output in scratch dirs and probe edge cases"
}
```

### tool_result

```
PARITY OK (9 lines)
the 2
cat 1
--- missing stopwords file:
FileNotFoundError: [Errno 2] No such file or directory: '/nope'
```

### assistant

# Review of `8f9e25f` (feat: leave out stopwords)

Range reviewed: `ec94f6e..8f9e25f` (`HEAD~1` is `main`). Spec: `docs/specs/stopwords.md`. No files were changed. No `docs/architecture/arc42.md` exists, so there is no Architecture axis. The two axes were reviewed in separate passes.

## Standards

No `CODING_STANDARDS.md`, `CONTRIBUTING.md`, or linter config exists. The README documents usage only. The Fowler smell baseline applies.

**Strengths**
- The test follows the existing `redirect_stdout` / `tempfile` pattern in `tests/test_cli.py`.
- The ranking key `(-n, word)` matches the original `format_counts` ordering. Old and new output are byte-identical on 200 random lines with no `--stopwords`.

**Issues**

1. **`tally/cli.py:34-47`: possible Duplicated Code (judgement call).** `main()` now reimplements counting and ranking. `count_words` (line 8) is no longer called by `main`. `format_counts` (line 12) is no longer called by `main` either, so it survives only as dead code that `tests/test_cli.py:7,16` still imports. The original code was `counts = count_words(...)` then `for line in format_counts(counts): print(line)`. Fix: filter the stopwords into the counter and keep the original print path, for example `counts = Counter(w for w in WORD.findall(text.lower()) if w not in stopwords)`, then `for line in format_counts(counts): print(line)`.

2. **`tally/cli.py:17-47`: possible Long Method (judgement call).** `main()` grew from about 7 lines to 30, and its parts need the `# read…`, `# count…`, `# rank…`, `# print…` comments. Fix: extract `read_stopwords(path) -> set[str]` next to `count_words`.

3. **`tally/cli.py:41-47`: possible Mysterious Name (judgement call).** The `ranked` list of `(-n, word)` tuples, then `for neg, word` and `-neg`, is an obscure way to sort. Fix: use the `sorted(..., key=...)` form from `format_counts`, which resolves item 1 as well.

4. **`README.md`: minor.** The new `--stopwords FILE` option is not documented, though the README documents the CLI's behaviour. Fix: add one line of usage.

**Worst Standards issue:** item 1, possible Duplicated Code and dead `format_counts`.

## Spec

**Requirement check**
- `--stopwords WORDS` is implemented. Read verified: one word per line, `#` comments (full-line and inline), blank lines skipped, case-insensitive on both sides. Output with no flag is unchanged (see Standards strengths).
- Nothing outside the spec was added. The built-in list is correctly absent.

**Issues**

1. **`tally/cli.py:26-33`: Important.** The stopword file is read as `encoding="utf-8"`. A file saved with a UTF-8 BOM, which Windows editors often write, makes the first entry `\ufeffthe`, which never matches. The result is silent: "the" stays in the output. Reproduced: a BOM stopword file containing `the` leaves `the 2` in the output. Fix: open the stopword file with `encoding="utf-8-sig"`. The spec's "one word per line" implies a user would expect this to work.

2. **`tests/test_cli.py:28-35`: Minor (test gap).** The spec says `#` starts a comment. The test covers only a full-line comment (`# common`). Inline comments (`the  # note`) are implemented in `cli.py:30` but untested. Fix: add `the # article` to the stop file and assert it still matches.

3. **Missing stopword file: Minor, not a spec breach.** `--stopwords /nope` produces a raw `FileNotFoundError` traceback. This matches how the input file is handled. The spec is silent. Consider a clean error message, but this is your call.

**Declined to judge**
- Stopwords containing characters the tokenizer never emits (digits, non-ASCII, `-`) can never match. This comes from the existing `WORD = [a-z']+` regex, which is outside this change. Spec is silent.
- Argument-parser behaviour for `--stopwords` placed before `FILE`: argparse handles it and the spec does not cover it.

**Worst Spec issue:** item 1, the BOM edge case that silently leaves stopwords unfiltered.

## Summary
- Standards: 4 findings. Worst: possible Duplicated Code, with `format_counts` now dead (`tally/cli.py:12-47`).
- Spec: 3 findings. Worst: BOM in the stopword file silently disables filtering (`tally/cli.py:28`).
- Tests: 4/4 pass (`python3 -m unittest`, run with bytecode writing disabled so the tree stayed clean).

### result (success)
