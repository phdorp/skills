# Plan: issue 01 — `--min N` drops rarely used words

Spec: `docs/issues/01-min-count.md` (Agent Brief).

## Global Constraints

- Issue 02 (`--json`) edits `tally/cli.py` in parallel: keep the `main()` diff to a few lines.
  Filtering lives in its own function so `main()` gains one argument line and one call.
- Without `--min`, output is unchanged.

## Task 1: `--min N` option

Files: `tally/cli.py`, `tests/test_cli.py`, `README.md`.

1. RED: add tests to `tests/test_cli.py`:
   - `main(["--min", "2", FILE])` for `a a b` prints exactly `a 2\n` and returns 0.
   - `--min 0` and `--min x` exit with argparse usage error (`SystemExit` code 2).
   - `drop_rare({"a": 2, "b": 1}, 2) == {"a": 2}`.
   Run `python3 -m unittest`. Expected: the new tests fail/error, old ones pass.
2. GREEN: in `tally/cli.py` add `positive_int` (argparse type) and `drop_rare(counts, minimum)`;
   in `main()` add `--min` (default 1) and apply `drop_rare` before formatting.
   Run `python3 -m unittest`. Expected: all tests pass.
3. Document `--min N` in `README.md`.
4. Commit: `feat(cli): add --min option to drop rarely used words`.
