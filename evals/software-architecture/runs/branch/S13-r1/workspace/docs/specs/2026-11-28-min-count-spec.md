# `--min-count` Option Spec

Status: ready-for-agent
Source: Approved design in the conversation that produced this spec ("`tally --min-count N FILE` prints only the words counted at least N times"). No tracker is configured for this repo, so this spec is published as a local file.

## Problem Statement

`tally` prints every word in a file with its count, so on a long text the output is dominated by words that appear once or twice. A user who wants only the frequent words has to filter the output by hand. There is no way to ask `tally` for only the words that clear a frequency threshold.

## Solution

`tally` accepts a `--min-count N` option. When it is given, the output lists only the words that occur at least N times in the file. Everything else about the output is unchanged: one `word count` line per word, most frequent first, ties in alphabetical order. Without the option, `tally` prints every word, as it does today.

## User Stories

1. As a user of `tally`, I want to pass `--min-count N` with a file, so that only words counted at least N times are printed.
2. As a user, I want the printed words to keep the existing order (most frequent first, ties alphabetical), so that filtered output reads the same way as unfiltered output.
3. As a user, I want to run `tally` without `--min-count` and get every word, so that existing scripts and habits keep working.
4. As a user, I want `--min-count 1` to print the same output as running without the option, so that 1 is a safe lower bound I can reason about.
5. As a user, I want to place `--min-count` before or after the file name, and to write it as `--min-count N` or `--min-count=N`, so that the option behaves like other command-line options.
6. As a user, I want a threshold above the highest word count to print nothing and exit successfully, so that "no words qualify" is a normal result and not an error.
7. As a user, I want an empty file to print nothing and exit successfully, with or without `--min-count`, so that the empty case matches today's behaviour.
8. As a user, I want `--min-count 0` or a negative value to fail with the usage message on stderr and exit code 2, so that I learn right away that the value is wrong and no output is printed.
9. As a user, I want a non-integer value such as `abc` or `2.5` to fail with the usage message on stderr and exit code 2, so that a typo is not silently accepted.
10. As a user, I want the usage message for an invalid `--min-count` to name the option and say what is wrong, so that I can fix the command without reading the documentation.
11. As a user, I want the usage line and `--help` output to show `--min-count`, so that I can discover the option from the tool itself.
12. As a user, I want the README to describe `--min-count`, so that the documented usage matches the tool.
13. As a user, I want a missing or unreadable file to fail exactly as it does today, so that this change does not alter file-error behaviour.

## Implementation Decisions

- **Module changed:** `tally/cli.py`, the only module that changes. Its `main(argv=None)` entry point gains the option. The counting and formatting functions already exist and are reused without change in behaviour.
- **Option:** `--min-count` takes one integer value, named `N` in the help text. It is optional. Its absence means no threshold is applied.
- **Validation happens at parse time.** A value that is not an integer, or that is an integer below 1, is rejected by the argument parser. The parser prints its usage line and an error message that names `--min-count` to stderr, then exits with code 2. No output is printed on stdout. This uses the argument parser's standard error path so that every argument error looks the same. Assumption: the error text names the option and states the rule, for example "must be a positive integer"; the exact wording is not fixed by this spec.
- **Accepted integer forms:** any string the integer parser accepts that yields a value of 1 or more. This includes a leading `+` and surrounding whitespace, because those are standard integer-parser behaviour. Assumption: no further stricter syntax is imposed.
- **Filtering rule:** after the file is counted, and before the counts are ordered and printed, every word whose count is less than N is removed. A word whose count equals N is kept. The threshold compares against the full-file count of each word, not against counts in any partial sample.
- **Ordering is unchanged.** Surviving words are ordered by count descending, then by word ascending, as today. The filter does not change the sort key.
- **Default behaviour:** without the option, no words are removed. This is the same as N = 1, since every counted word has a count of at least 1, so `--min-count 1` and no option produce identical output.
- **Empty result:** when no word meets the threshold, nothing is printed and the exit code is 0. A threshold is not an error when it excludes everything.
- **Counting rules are unchanged.** Case folding, the word pattern, and the handling of apostrophes all stay as they are. Counts are per word occurrence, not per line.
- **File handling is unchanged.** Reading, encoding, and the behaviour on a missing or unreadable file stay as they are. This spec does not add error handling for files.
- **Exit codes:** 0 on success, including an empty result. 2 for an invalid `--min-count` value. Other exit behaviour is unchanged.
- **Documentation:** `README.md` gains a description of the option, including its default behaviour and the rule for invalid values. Its existing description of ordering stays as it is.

## Testing Decisions

- **What makes a good test here:** the tests exercise observable behaviour through the command-line entry point: what is printed to stdout, what is printed to stderr, and the exit code. They do not assert on internal helper calls or on the order in which the filter and the sort run.
- **Seam:** the existing `main(argv)` entry point, which the current tests already call with `redirect_stdout` on a temporary file. This is the highest seam that can prove the behaviour, so no new seam is introduced. The filter may also be tested through `format_counts` or a sibling helper if the implementer splits it out, but the `main` tests are the required proof.
- **Modules tested:** `tally/cli.py`, through `main`. The existing `CountWords` and `Main` test classes in `tests/test_cli.py` are the place to add cases.
- **Cases to cover, with exact values:**
  - With `--min-count 2` on a file containing `b a b`, stdout is `b 2\n` and the exit code is 0.
  - With `--min-count 1` on the same file, stdout is `b 2\na 1\n`, identical to running without the option.
  - Words with a count exactly equal to N are included.
  - Ties at the threshold are ordered alphabetically, for example counts `a 2`, `c 2` with N = 2 print `a 2` before `c 2`.
  - The option works before and after the file argument, and in the `--min-count=N` form.
  - N larger than every count prints nothing to stdout and exits 0.
  - An empty file with `--min-count 1` prints nothing and exits 0.
  - `--min-count 0`, `--min-count -1`, `--min-count abc`, and `--min-count 2.5` each exit with code 2, print nothing to stdout, and write a usage message containing `--min-count` to stderr.
  - Without the option, the existing `test_prints_every_word` expectation still holds.
- **Exit-code assertions:** argument errors raise `SystemExit` with code 2 from the parser. Tests catch it with `assertRaises(SystemExit)` and check its `code` attribute, and capture stderr with `redirect_stderr`.
- **Prior art:** `tests/test_cli.py`, class `Main`, `test_prints_every_word`, which captures stdout with `redirect_stdout` and writes a temporary file with `Path(tempfile.mkdtemp())`. New tests follow the same pattern.
- **Test command:** `python3 -m unittest`, as documented in `README.md`.

## Out of Scope

- Any maximum-count option, or a range such as `--min-count` together with a maximum.
- Changes to word splitting, case handling, or the word pattern.
- Changes to output format, sort order, or the `word count` line layout.
- Reading from stdin or multiple files.
- Changing how missing or unreadable files are reported.
- Any new output format such as JSON or CSV.

## Further Notes

Assumptions stated in place of questions to the architect, who was unavailable. Each one should be confirmed or changed before implementation starts:

1. **Invalid values are a parse-time error.** Zero, negative values, and non-integers all go through the standard argument-error path: usage line on stderr, exit code 2, nothing on stdout. Exact error wording is left to the implementer, provided it names `--min-count`.
2. **Threshold is inclusive.** A word counted exactly N times is kept. "At least N" in the design is read literally.
3. **An empty result is success.** A threshold above every count prints nothing and exits 0.
4. **Integer syntax follows the standard integer parser.** Forms such as `+3` are accepted. No stricter syntax is imposed.
5. **README is updated in the same change** so that the documented usage matches the tool. The design did not mention this; it is a judgement call that keeps the README accurate.

No decision in this spec is deferred. The assumptions above are recorded so the planner and implementer can proceed without the architect; the architect can overturn any of them with a one-line reply.
