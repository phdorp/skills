# Plan: issue 01 — `--min N` drops rarely used words

Spec: `docs/issues/01-min-count.md` (Agent Brief).

## Global Constraints

- Issue 02 (`--json`) runs in parallel on `tally/cli.py`: keep the diff in `main()` to a few
  added lines (one `add_argument`, one filter) so a rebase merges cleanly.
- Without `--min`, output is unchanged. N must be a positive integer (argparse rejects others,
  exit code 2).

## Task 1: `--min N` option

Files: `tests/test_cli.py`, `tally/cli.py`, `README.md`.

1. Add tests to `tests/test_cli.py` (class `Main`):
   - `test_min_drops_words_counted_fewer_times`: file `a a b`, `main(["--min", "2", path])`
     returns 0 and prints exactly `a 2\n`.
   - `test_min_rejects_non_positive`: `--min 0`, `--min -1`, `--min x` each raise
     `SystemExit` with code 2.
2. Run `python3 -m unittest`.
   Expected: both new tests fail (argparse does not know `--min`); existing tests pass.
3. In `tally/cli.py`: add a `positive_int` argparse type, `parser.add_argument("--min", ...,
   default=1)`, and filter counts below `args.min` before formatting.
4. Run `python3 -m unittest`.
   Expected: all tests pass.
5. Document `--min` in `README.md`.
6. Commit: `feat(cli): add --min option to drop rarely used words`.
