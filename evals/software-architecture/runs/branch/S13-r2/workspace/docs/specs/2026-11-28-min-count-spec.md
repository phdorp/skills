# `--min-count` Option Spec

Status: ready-for-agent
Source: conversation with the architect; approved design: "`tally --min-count N FILE` prints only the words counted at least N times", with the three bullets on default output, ordering, and N < 1 handling.

## Problem Statement

`tally` prints every word in a text file, most frequent first. When a file has a long tail of words that appear once or twice, the useful part of the output (the words that recur) is buried under lines the user does not want. The user has to scroll or pipe through `grep`/`awk` to find the frequent words, and that filtering is awkward to do correctly with the current output format.

## Solution

A user can pass `--min-count N` to print only the words that occur at least N times in the file. The output format and ordering stay exactly as they are today. Without the option, `tally` behaves as it does now and prints every word. An invalid N is rejected with a usage message on stderr and exit code 2, the same way other bad arguments are rejected.

## User Stories

1. As a user, I want to run `tally --min-count 3 notes.txt`, so that I see only the words that appear at least three times.
2. As a user, I want the option to be optional, so that `tally notes.txt` still prints every word exactly as before.
3. As a user, I want the filtered lines to keep the `word count` format, so that the output looks the same and existing scripts that parse it keep working.
4. As a user, I want the filtered lines to stay ordered most frequent first, with ties in alphabetical order, so that the top of the list is still the most important part.
5. As a user, I want a word that appears exactly N times to be included, so that "at least N" means what it says and there is no off-by-one.
6. As a user, I want a word that appears fewer than N times to be left out, so that the list really is reduced to the frequent words.
7. As a user, I want the option to work whether it comes before or after the file name, so that `tally notes.txt --min-count 3` and `tally --min-count 3 notes.txt` both work.
8. As a user, I want `--min-count 1` to print every word, so that the lowest valid threshold is a no-op.
9. As a user, I want a threshold larger than every word's count to print nothing and exit 0, so that "no word is that frequent" is a normal answer, not an error.
10. As a user, I want `--min-count 0` to fail with the usage message on stderr and exit code 2, so that I learn immediately that the threshold must be at least 1.
11. As a user, I want a negative N (for example `--min-count -2`) to fail the same way as 0, so that a sign mistake is not silently accepted.
12. As a user, I want a non-integer N (for example `--min-count abc` or `--min-count 2.5`) to fail with usage on stderr and exit code 2, so that a typo is not silently treated as some other number.
13. As a user, I want the error to appear on stderr and nothing on stdout, so that a pipeline does not receive partial or misleading output.
14. As a user, I want an empty input file with `--min-count 2` to print nothing and exit 0, so that an empty file is handled the same as a file with no frequent words.
15. As a user, I want the option to apply to the same word normalisation as today (lowercased, letters and apostrophes only), so that `The` and `the` are counted together when deciding whether a word meets the threshold.
16. As a user, I want the usage text (`-h`) to show the new option, so that I can discover it without reading the README.
17. As a user, I want the README to document the option with one example, so that the feature is findable.
18. As a user, I want a missing input file to behave as it does today, so that this change does not alter unrelated failure behaviour.

## Implementation Decisions

- **Option**: a single optional integer option, long name `--min-count`, with the value `N` on the command line. It is accepted before or after the positional file argument.
- **Validation**: a value must parse as an integer and be at least 1. Any other value (below 1, non-integer) is rejected during argument parsing, so the standard argument-error path produces the usage message on stderr and exit code 2. No output is written to stdout in that case.
- **Default**: when the option is absent, no filtering is applied and the output is identical to today's output.
- **Filtering**: when the option is present, a word is kept if its count is greater than or equal to N. Filtering happens on the counts, before formatting. It does not change how words are extracted or normalised.
- **Ordering**: unchanged. Kept words are sorted by count descending, then by word ascending.
- **Output format**: unchanged. Each kept word is one `word count` line.
- **Exit status**: 0 on success, including when no word meets the threshold (empty output). 2 for an invalid N, as above.
- **Interfaces that change**: the command-line interface of `tally` gains the `--min-count` option. The `main` entry point keeps its existing signature and return behaviour. The word counting and ordering functions are not changed in their external behaviour.
- **Repeated option**: if `--min-count` is given more than once, the last value wins. This is the standard argument-parser behaviour and is not special-cased.
- **Help text**: the option appears in the generated `-h` usage output with a short description.
- **Schema, API contracts, persistence**: none.

## Testing Decisions

- **What makes a good test here**: observable behaviour through the command-line entry point: the lines printed to stdout, the lines printed to stderr, and the return value or raised exit code. Tests must not assert on internal helper structure.
- **Seam**: `main(argv)` in the CLI module. It is the existing seam used by the current tests, so no new seam is needed.
- **Modules tested**: the CLI module only. The existing word counting and ordering helpers are already covered by unit tests and only need to keep passing.
- **Behaviours to pin with tests**:
  - Threshold filters words below N and keeps words at exactly N (boundary).
  - Kept words keep the most-frequent-first, alphabetical-tie order.
  - Omitting the option prints every word (existing behaviour preserved).
  - `--min-count 1` prints every word.
  - A threshold above every count prints nothing and returns 0.
  - N = 0, a negative N, and a non-integer N each raise `SystemExit` with code 2, and the usage/error text is written to stderr and nothing to stdout.
  - The option works when placed after the file argument.
  - An empty input file with the option prints nothing and returns 0.
- **Prior art**: `tests/test_cli.py`, class `Main`, test `test_prints_every_word`, which writes a temporary file, calls `main([...])` under `redirect_stdout`, and compares stdout. New tests follow the same pattern. For stderr and exit-code checks, use `redirect_stderr` and `assertRaises(SystemExit)`.
- **Test command**: `python3 -m unittest`, as documented in the README.

## Out of Scope

- Changing word extraction, case handling, or the set of characters counted as part of a word.
- Maximum-count or range filters (for example `--max-count`, or N as a range). Only a minimum is in scope.
- Changing the default ordering or adding a sort option.
- Changing the output format, adding JSON or other output modes.
- Changing how a missing or unreadable input file is reported.
- Reading from standard input.
- Tickets and an implementation plan. The work is one small slice, so the spec can go straight to a plan when implementation starts.

## Further Notes

**Assumptions.** The architect was not available to answer the following. Each is stated here so it can be confirmed or changed before implementation. None of them alters the three approved behaviours.

1. **Integer format.** N is parsed with the standard integer parser, so forms such as `+3`, `03`, and surrounding whitespace are accepted when they parse to a value of at least 1. The spec does not require rejecting them.
2. **Non-integer N is an error.** The approved design says only "N below 1 is an error". It is assumed that a non-integer value (for example `abc` or `2.5`) is handled the same way: usage on stderr, exit code 2. This is the default behaviour of the argument parser.
3. **Threshold above all counts.** It is assumed that this prints no lines and exits 0. It is not treated as an error.
4. **Repeated option.** The last `--min-count` value wins.
5. **Usage text.** It is assumed that the option is listed in `-h` output. The design did not specify help text.
6. **Exit status on error.** It is assumed that the usage error is raised through the argument parser so that exit code 2 comes from the parser itself, as it does for other argument errors today.
7. **Repository docs.** The repository has no `docs/agents/issue-tracker.md`, no `GLOSSARY.md`, and no ADRs or architecture docs, so this spec is published as a local file. No glossary terms were added; "word" and "count" are used as the README uses them.

**Publishing.** Local file form. No tracker is configured, so this spec is committed to the repository. Nothing in this spec is deferred to a later decision.
