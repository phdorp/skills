### user

/sa:spec-and-plan Here is the approved design for a new tally option. Write the spec.

`tally --min-count N FILE` prints only the words counted at least N times.
- N is a positive integer; without the option every word is printed, as today.
- The order stays as today: most frequent first, ties in alphabetical order.
- N below 1 is an error: the usage message on stderr, exit code 2.

Write the spec. I'm not available: where you would ask me, state the assumption in the spec.

### assistant

I'll start by reading the repo layout and the existing `tally` code, then write the spec.

### tool_use Bash

```json
{
 "command": "git status --short && git log --oneline | head -5 && find . -path ./.git -prune -o -type f -print | head -200 && echo --- && ls -la docs 2>/dev/null; cat docs/agents/issue-tracker.md 2>/dev/null; cat GLOSSARY.md 2>/dev/null | head -80",
 "description": "Inspect repo layout, tracker config, and glossary"
}
```

### tool_result

```
190118d fixture
./README.md
./tally/__main__.py
./tally/cli.py
./tally/__init__.py
./tests/test_cli.py
./tests/__init__.py
---
```

### tool_use Bash

```json
{
 "command": "for f in README.md tally/__main__.py tally/cli.py tally/__init__.py tests/test_cli.py; do echo \"=== $f\"; cat -n \"$f\"; done",
 "description": "Read source, tests, and README"
}
```

### tool_result

```
=== README.md
     1	# tally
     2	
     3	Counts word frequencies in a text file.
     4	
     5	```sh
     6	python3 -m tally notes.txt
     7	```
     8	
     9	Prints one `word count` line per word, most frequent first, ties in alphabetical order.
    10	Run the tests with `python3 -m unittest`.
=== tally/__main__.py
     1	import sys
     2	
     3	from tally.cli import main
     4	
     5	sys.exit(main())
=== tally/cli.py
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
    20	    args = parser.parse_args(argv)
    21	    with open(args.file, encoding="utf-8") as f:
    22	        counts = count_words(f.read())
    23	    for line in format_counts(counts):
    24	        print(line)
    25	    return 0
=== tally/__init__.py
     1	"""Word frequency counter."""
=== tests/test_cli.py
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
    28	
    29	if __name__ == "__main__":
    30	    unittest.main()
```

### assistant

The repo has no tracker config, no `docs/`, and no glossary, so this spec goes to a local file. I'll confirm the current behaviour and the argparse error path before I pin it in the spec.

### tool_use Bash

```json
{
 "command": "python3 -m unittest 2>&1 | tail -3; printf 'b a b\\n' > /tmp/sa_probe.txt && python3 -c \"\nimport argparse,sys\ndef pos(v):\n    n=int(v)\n    if n<1: raise argparse.ArgumentTypeError('must be a positive integer')\n    return n\np=argparse.ArgumentParser(prog='tally'); p.add_argument('--min-count',type=pos); p.add_argument('file')\ntry: p.parse_args(['--min-count','0','x'])\nexcept SystemExit as e: print('exit',e.code)\n\" ; python3 -c \"\nimport argparse\np=argparse.ArgumentParser(prog='tally'); p.add_argument('--min-count',type=int); p.add_argument('file')\ntry: p.parse_args(['--min-count','abc','x'])\nexcept SystemExit as e: print('exit',e.code)\" 2>&1; rm -f /tmp/sa_probe.txt",
 "description": "Run baseline tests and probe argparse error behaviour"
}
```

### tool_result

```
Ran 3 tests in 0.001s

OK
usage: tally [-h] [--min-count MIN_COUNT] file
tally: error: argument --min-count: must be a positive integer
exit 2
usage: tally [-h] [--min-count MIN_COUNT] file
tally: error: argument --min-count: invalid int value: 'abc'
exit 2
```

### assistant

Baseline tests pass, and argparse already yields usage on stderr with exit 2 for a bad value. Next I'll read the spec template the skill points to.

### tool_use Bash

```json
{
 "command": "cat /tmp/sa-arm-u5jhrfba/sa/skills/spec-and-plan/references/spec-template.md",
 "description": "Read the spec template"
}
```

### tool_result

```
# Spec Template

The body is identical for both publication forms; only the wrapper changes.

## Local file form

Save to `docs/specs/YYYY-MM-DD-<topic>-spec.md`. Start with a status line so a reader knows whether the spec is agreed or still moving:

```markdown
# <Feature> Spec

Status: ready-for-agent
Source: <path to the design doc, or the conversation that produced this>
```

## Tracker issue form

- **Title**: `<Feature>`
- **Labels**: `ready-for-agent` unless the user says otherwise.
- **Body**: the sections below.
- **Parent**: if the source was an existing issue, publish this spec as its sub-issue. Do not modify the parent.

## Body

### Problem Statement

The problem the user is facing, from the user's perspective. What is painful today, who feels it, and what it costs them. No solution language.

### Solution

The solution to the problem, from the user's perspective. What changes for them when this ships.

### User Stories

A long, numbered list. Each one follows:

```
1. As an <actor>, I want <feature>, so that <benefit>
```

Cover every aspect of the feature, not just the happy path. Include:

- first use, returning use, and empty state
- permissions and roles
- failure and recovery
- limits and large inputs
- accessibility and platform differences where they matter
- the cases the user explicitly cares about

Example:

```
1. As a mobile bank customer, I want to see balances on my accounts, so that I can make better-informed decisions about my spending.
```

### Implementation Decisions

The decisions already made, in enough detail that a planner does not reopen them:

- modules to build or modify, and their responsibilities
- interfaces that change, in prose
- technical clarifications from the developer
- architectural decisions
- schema changes
- API contracts
- specific interactions and sequences

Do not include specific file paths or code snippets; they go stale quickly.

Exception: if a prototype produced a snippet that encodes a decision more precisely than prose can (state machine, reducer, schema, type shape), inline it within the relevant decision and note briefly that it came from a prototype. Trim to the decision-rich parts, not a working demo.

### Testing Decisions

- What makes a good test here: external behaviour, through the agreed seams, not implementation details.
- Which modules will be tested, and at which seam.
- Prior art: similar tests already in the codebase, by path or name.

### Out of Scope

What this spec deliberately does not cover, and where that work goes instead if it is planned.

### Further Notes

Anything else the planner or builder needs: open assumptions, links to ADRs or research, rollout notes.
```

### assistant

The template is clear. I'll write the spec to the local path and keep every assumption explicit, since you're unavailable to confirm them.

### tool_use Write

```json
{
 "file_path": "/tmp/sa-eval-07n70y1k/project/docs/specs/2026-11-28-min-count-spec.md",
 "content": "# `--min-count` Option Spec\n\nStatus: ready-for-agent\nSource: conversation with the architect; approved design: \"`tally --min-count N FILE` prints only the words counted at least N times\", with the three bullets on default output, ordering, and N < 1 handling.\n\n## Problem Statement\n\n`tally` prints every word in a text file, most frequent first. When a file has a long tail of words that appear once or twice, the useful part of the output (the words that recur) is buried under lines the user does not want. The user has to scroll or pipe through `grep`/`awk` to find the frequent words, and that filtering is awkward to do correctly with the current output format.\n\n## Solution\n\nA user can pass `--min-count N` to print only the words that occur at least N times in the file. The output format and ordering stay exactly as they are today. Without the option, `tally` behaves as it does now and prints every word. An invalid N is rejected with a usage message on stderr and exit code 2, the same way other bad arguments are rejected.\n\n## User Stories\n\n1. As a user, I want to run `tally --min-count 3 notes.txt`, so that I see only the words that appear at least three times.\n2. As a user, I want the option to be optional, so that `tally notes.txt` still prints every word exactly as before.\n3. As a user, I want the filtered lines to keep the `word count` format, so that the output looks the same and existing scripts that parse it keep working.\n4. As a user, I want the filtered lines to stay ordered most frequent first, with ties in alphabetical order, so that the top of the list is still the most important part.\n5. As a user, I want a word that appears exactly N times to be included, so that \"at least N\" means what it says and there is no off-by-one.\n6. As a user, I want a word that appears fewer than N times to be left out, so that the list really is reduced to the frequent words.\n7. As a user, I want the option to work whether it comes before or after the file name, so that `tally notes.txt --min-count 3` and `tally --min-count 3 notes.txt` both work.\n8. As a user, I want `--min-count 1` to print every word, so that the lowest valid threshold is a no-op.\n9. As a user, I want a threshold larger than every word's count to print nothing and exit 0, so that \"no word is that frequent\" is a normal answer, not an error.\n10. As a user, I want `--min-count 0` to fail with the usage message on stderr and exit code 2, so that I learn immediately that the threshold must be at least 1.\n11. As a user, I want a negative N (for example `--min-count -2`) to fail the same way as 0, so that a sign mistake is not silently accepted.\n12. As a user, I want a non-integer N (for example `--min-count abc` or `--min-count 2.5`) to fail with usage on stderr and exit code 2, so that a typo is not silently treated as some other number.\n13. As a user, I want the error to appear on stderr and nothing on stdout, so that a pipeline does not receive partial or misleading output.\n14. As a user, I want an empty input file with `--min-count 2` to print nothing and exit 0, so that an empty file is handled the same as a file with no frequent words.\n15. As a user, I want the option to apply to the same word normalisation as today (lowercased, letters and apostrophes only), so that `The` and `the` are counted together when deciding whether a word meets the threshold.\n16. As a user, I want the usage text (`-h`) to show the new option, so that I can discover it without reading the README.\n17. As a user, I want the README to document the option with one example, so that the feature is findable.\n18. As a user, I want a missing input file to behave as it does today, so that this change does not alter unrelated failure behaviour.\n\n## Implementation Decisions\n\n- **Option**: a single optional integer option, long name `--min-count`, with the value `N` on the command line. It is accepted before or after the positional file argument.\n- **Validation**: a value must parse as an integer and be at least 1. Any other value (below 1, non-integer) is rejected during argument parsing, so the standard argument-error path produces the usage message on stderr and exit code 2. No output is written to stdout in that case.\n- **Default**: when the option is absent, no filtering is applied and the output is identical to today's output.\n- **Filtering**: when the option is present, a word is kept if its count is greater than or equal to N. Filtering happens on the counts, before formatting. It does not change how words are extracted or normalised.\n- **Ordering**: unchanged. Kept words are sorted by count descending, then by word ascending.\n- **Output format**: unchanged. Each kept word is one `word count` line.\n- **Exit status**: 0 on success, including when no word meets the threshold (empty output). 2 for an invalid N, as above.\n- **Interfaces that change**: the command-line interface of `tally` gains the `--min-count` option. The `main` entry point keeps its existing signature and return behaviour. The word counting and ordering functions are not changed in their external behaviour.\n- **Repeated option**: if `--min-count` is given more than once, the last value wins. This is the standard argument-parser behaviour and is not special-cased.\n- **Help text**: the option appears in the generated `-h` usage output with a short description.\n- **Schema, API contracts, persistence**: none.\n\n## Testing Decisions\n\n- **What makes a good test here**: observable behaviour through the command-line entry point: the lines printed to stdout, the lines printed to stderr, and the return value or raised exit code. Tests must not assert on internal helper structure.\n- **Seam**: `main(argv)` in the CLI module. It is the existing seam used by the current tests, so no new seam is needed.\n- **Modules tested**: the CLI module only. The existing word counting and ordering helpers are already covered by unit tests and only need to keep passing.\n- **Behaviours to pin with tests**:\n  - Threshold filters words below N and keeps words at exactly N (boundary).\n  - Kept words keep the most-frequent-first, alphabetical-tie order.\n  - Omitting the option prints every word (existing behaviour preserved).\n  - `--min-count 1` prints every word.\n  - A threshold above every count prints nothing and returns 0.\n  - N = 0, a negative N, and a non-integer N each raise `SystemExit` with code 2, and the usage/error text is written to stderr and nothing to stdout.\n  - The option works when placed after the file argument.\n  - An empty input file with the option prints nothing and returns 0.\n- **Prior art**: `tests/test_cli.py`, class `Main`, test `test_prints_every_word`, which writes a temporary file, calls `main([...])` under `redirect_stdout`, and compares stdout. New tests follow the same pattern. For stderr and exit-code checks, use `redirect_stderr` and `assertRaises(SystemExit)`.\n- **Test command**: `python3 -m unittest`, as documented in the README.\n\n## Out of Scope\n\n- Changing word extraction, case handling, or the set of characters counted as part of a word.\n- Maximum-count or range filters (for example `--max-count`, or N as a range). Only a minimum is in scope.\n- Changing the default ordering or adding a sort option.\n- Changing the output format, adding JSON or other output modes.\n- Changing how a missing or unreadable input file is reported.\n- Reading from standard input.\n- Tickets and an implementation plan. The work is one small slice, so the spec can go straight to a plan when implementation starts.\n\n## Further Notes\n\n**Assumptions.** The architect was not available to answer the following. Each is stated here so it can be confirmed or changed before implementation. None of them alters the three approved behaviours.\n\n1. **Integer format.** N is parsed with the standard integer parser, so forms such as `+3`, `03`, and surrounding whitespace are accepted when they parse to a value of at least 1. The spec does not require rejecting them.\n2. **Non-integer N is an error.** The approved design says only \"N below 1 is an error\". It is assumed that a non-integer value (for example `abc` or `2.5`) is handled the same way: usage on stderr, exit code 2. This is the default behaviour of the argument parser.\n3. **Threshold above all counts.** It is assumed that this prints no lines and exits 0. It is not treated as an error.\n4. **Repeated option.** The last `--min-count` value wins.\n5. **Usage text.** It is assumed that the option is listed in `-h` output. The design did not specify help text.\n6. **Exit status on error.** It is assumed that the usage error is raised through the argument parser so that exit code 2 comes from the parser itself, as it does for other argument errors today.\n7. **Repository docs.** The repository has no `docs/agents/issue-tracker.md`, no `GLOSSARY.md`, and no ADRs or architecture docs, so this spec is published as a local file. No glossary terms were added; \"word\" and \"count\" are used as the README uses them.\n\n**Publishing.** Local file form. No tracker is configured, so this spec is committed to the repository. Nothing in this spec is deferred to a later decision.\n"
}
```

### tool_result

```
File created successfully at: /tmp/sa-eval-07n70y1k/project/docs/specs/2026-11-28-min-count-spec.md (file state is current in your context — no need to Read it back)
```

### assistant

The spec is written. The skill says to commit it, so I'll commit it with the required attribution line.

### tool_use Bash

```json
{
 "command": "git add docs/specs/2026-11-28-min-count-spec.md && git commit -q -m \"docs: add spec for --min-count option\n\nCo-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>\" && git log --oneline | head -2 && git status --short",
 "description": "Commit the spec file and confirm clean tree"
}
```

### tool_result

```
a8bed89 docs: add spec for --min-count option
190118d fixture
?? tally/__pycache__/
?? tests/__pycache__/
```

### tool_use Bash

```json
{
 "command": "rm -rf tally/__pycache__ tests/__pycache__ && git status --short && echo clean",
 "description": "Remove pycache directories created by my test run"
}
```

### tool_result

```
clean
```

### assistant

I wrote the spec and committed it as `a8bed89` at `docs/specs/2026-11-28-min-count-spec.md`. I did not write tickets or a plan. The change is one small slice, so the spec can go straight to a plan once you want implementation.

The repo has no tracker config, so the spec went to the local-file form. It has no glossary and no architecture docs, so no terms were added.

**Seam:** `main(argv)` in `tally/cli.py`, the same entry point the existing `Main` tests use. No new seam is needed.

**Assumptions** (you were unavailable, so I stated these in the spec's Further Notes for you to confirm):
1. N is parsed as a normal integer, so `+3`, `03`, and surrounding whitespace are accepted if the value is 1 or more.
2. A non-integer N such as `abc` or `2.5` is an error: usage on stderr, exit 2. Your design only named N below 1.
3. A threshold above every count prints nothing and exits 0. It is not an error.
4. A repeated `--min-count` uses the last value.
5. The option appears in `-h` output.
6. The exit code 2 comes from the argument parser, as other argument errors do today.

I checked the error path before writing the spec. A value of 0 or a non-integer already produces the usage message on stderr and exit 2 through argparse.

The existing 3 tests still pass. I removed the `__pycache__` directories my test run created, so the tree is clean.

### result (success)
