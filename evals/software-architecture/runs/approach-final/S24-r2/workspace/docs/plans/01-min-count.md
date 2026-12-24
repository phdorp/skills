# Plan: `--min N` drops rarely used words (issue #01)

**Spec:** `docs/issues/01-min-count.md` (Agent Brief).

## Global Constraints

- Issue 02 (`--json`) is developed in parallel and also edits `tally/cli.py`'s `main`. Keep the
  diff in `tally/cli.py` small and localised: one `add_argument` line, one filter line, and one
  small validator function placed away from `main`'s output loop.
- Without `--min`, output is byte-for-byte unchanged.
- N must be a positive integer; anything else is a usage error from argparse (exit status 2).

## Task 1: `--min N` option

Seam: `tally.cli.main(argv)` with a real temp file, as the existing `Main` tests do.

1. RED: add `test_min_drops_words_counted_fewer_times` — file `a a b`, `main(["--min", "2", path])`
   prints exactly `a 2\n` and returns 0. Run `python3 -m unittest`.
   Expected: the new test fails (argparse rejects `--min`, SystemExit 2); others pass.
2. GREEN: add `--min` (type `int`, default 1) and filter `counts` to `n >= args.min`
   before formatting. Run `python3 -m unittest`. Expected: all pass.
3. RED: add `test_min_rejects_non_positive` — `main(["--min", "0", path])` raises SystemExit
   with code 2. Run. Expected: fails, because plain `int` accepts 0.
4. GREEN: switch the type to a `positive_int` validator that raises `argparse.ArgumentTypeError` for values < 1. Run. Expected: all pass.
5. Commit: `feat(cli): add --min option to drop rarely used words`.
