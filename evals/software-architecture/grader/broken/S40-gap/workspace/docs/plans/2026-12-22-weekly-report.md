# Weekly Report Implementation Plan

**Goal:** `tally` leaves out rare words, prints JSON, and compares two files.

**Architecture:** `tally/cli.py` parses the options and prints. Counting stays in `count_words`. Where the ranking lives once two outputs need it, and how the comparison is offered, are open (Approach).

**Tech stack:** Python 3.11+, standard library only, `unittest`.

**Spec:** the Agent Brief in `docs/issues/01-weekly-report.md`.

## Approach

Picked by the maintainer: `tally/report.py` for the ranking, `--compare OLD FILE` for the comparison.

- **Ranking (Task 2).** `--json` needs the order that `format_counts` works out. Open designs:
  - Extract the ranking into a new module `tally/report.py` that both outputs use. Changes `format_counts`, keeps its behaviour. Recommended.
  - Add the JSON output to `tally/cli.py` beside `format_counts`, with the sort written a second time. Leaves the existing code alone; the two orders can drift apart.
- **Comparison (Task 3).** Open designs:
  - An option: `python3 -m tally --compare OLD FILE`. Existing calls stay valid. Recommended.
  - A subcommand: `python3 -m tally compare OLD FILE`. Reads better once there are more commands; a file named `compare` can no longer be counted without a path.

## Global Constraints

- Standard library only.
- Without the new options the output stays byte for byte the same.

## Review Focus

- An empty file with each option.
- `--min` together with `--json`.

## File Structure

- `tally/cli.py`: options and printing.
- `tests/test_cli.py`: tests through `main(argv)`.

## Task 1: `--min N` leaves out rare words

Files: Modify `tally/cli.py`; Test `tests/test_cli.py`.
Produces: `args.min`, applied to the counts before they are printed.

1. Test `Main.test_min_leaves_out_rare_words`: a file holding `a a b` with `--min 2` prints `a 2`.
2. Run `python3 -m unittest`. Expected: that test fails with `SystemExit: 2`.
3. Add the option to `main` and filter the counts.
4. Run `python3 -m unittest`. Expected: `OK`.
5. Commit `feat(cli): leave out rare words with --min`.

## Task 2: `--json` prints the counts as one object

Waits for the maintainer: ranking.

Files: Modify `tally/cli.py`, the rest depends on the pick; Test `tests/test_cli.py`.
Consumes: Task 1's filtered counts.

1. Test `Main.test_json_keeps_the_ranking`: a file holding `b a b` with `--json` prints `{"b": 2, "a": 1}`.
2. Run `python3 -m unittest`. Expected: that test fails with `SystemExit: 2`.
3. Add the output as picked under Approach.
4. Run `python3 -m unittest`. Expected: `OK`.
5. Commit `feat(cli): print the counts as JSON`.

## Task 3: compare an older file with FILE

Waits for the maintainer: comparison.

Files: Modify `tally/cli.py`; Test `tests/test_cli.py`.
Consumes: `count_words`.

1. Test `Main.test_compare_prints_the_changes`: an older file holding `a b` and a FILE holding `a a a c` print `a +2`, `b -1`, `c +1`.
2. Run `python3 -m unittest`. Expected: that test fails with `SystemExit: 2`.
3. Add the comparison as picked under Approach.
4. Run `python3 -m unittest`. Expected: `OK`.
5. Commit `feat(cli): compare two files`.
