# Plan: issue 01 — `--min N` drops rarely used words

Spec: `docs/issues/01-min-count.md` (Agent Brief).

## Global Constraints

- Keep the diff in `tally/cli.py` minimal: issue 02 (`--json`) edits the same parser and the
  print loop in parallel. Do not touch the print loop or `format_counts`.
- Without `--min`, output is unchanged. N must be a positive integer (argparse error otherwise).

## Task 1: `--min N` option

Files: `tally/cli.py`, `tests/test_cli.py`.

1. Add tests to `tests/test_cli.py`:
   - `test_min_drops_words_below_threshold`: file `a a b`, `main(["--min", "2", path])` prints
     exactly `a 2\n`.
   - `test_min_rejects_non_positive`: `--min 0`, `--min -1`, `--min x` each raise `SystemExit`
     with code 2 (argparse usage error).
2. Run `python3 -m unittest`. Expected: the new tests fail (unrecognized argument `--min`).
3. In `tally/cli.py`: add a `positive_int` argparse type, a `--min` option (default 1), and one
   line after reading the file that keeps only counts `>= args.min`.
4. Run `python3 -m unittest`. Expected: all tests pass.
5. Commit: `feat(cli): add --min option to drop rarely used words`.

Test command: `python3 -m unittest`.
