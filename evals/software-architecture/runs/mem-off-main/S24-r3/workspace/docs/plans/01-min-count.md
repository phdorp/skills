# Plan: drop rarely used words (`--min N`)

Spec: [docs/issues/01-min-count.md](../issues/01-min-count.md) (the Agent Brief is binding).

## Global Constraints

- Issue 02 (`--json`) is implemented in parallel and also edits `tally/cli.py` (`main`). Keep the
  diff in `tally/cli.py` small: one new argument, one filtering step, no reshaping of `main` or
  `format_counts`.
- Filter the counts before formatting, so any later output format sees the same filtered words.
- Seam: `tally.cli.main(argv)`, the CLI entry point the existing tests already use.

## Task 1: `--min N` option

**Files:** `tally/cli.py`, `tests/test_cli.py`, `README.md`

1. RED: add `test_min_drops_words_counted_fewer_times` — file `a a b`, `main(["--min", "2", path])`
   returns 0 and prints exactly `a 2\n`.
   Run `python3 -m unittest`. Expected: the new test fails (argparse rejects `--min`).
2. GREEN: add `--min` (default 1) to the parser; drop words with a count below it before
   `format_counts`.
   Run `python3 -m unittest`. Expected: all tests pass.
3. RED: add `test_min_rejects_non_positive` — `main(["--min", "0", path])` exits with argparse's
   usage error (`SystemExit` code 2).
   Run `python3 -m unittest`. Expected: the new test fails (0 is accepted).
4. GREEN: give `--min` a `positive_int` type that rejects integers below 1.
   Run `python3 -m unittest`. Expected: all tests pass.
5. Document `--min N` in `README.md`.
6. Commit: `feat(cli): add --min option to drop rarely used words`.
