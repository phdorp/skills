# Plan: issue 01 — `--min N` drops rarely used words

Spec: `docs/issues/01-min-count.md` (Agent Brief).

## Global constraints

- Issue 02 (`--json`) is implemented in parallel and also edits `tally/cli.py`: keep the diff
  there small, and leave the print loop and `format_counts` untouched.
- Seam under test: the CLI entry point `tally.cli.main(argv)`, as in the existing `Main` tests.

## Task 1: `--min N` filters words counted fewer than N times

1. RED: in `tests/test_cli.py`, test that `main(["--min", "2", FILE])` on `a a b` prints exactly
   `a 2\n`. Run `python3 -m unittest`. Expected: fails (argparse rejects `--min`).
2. GREEN: add `--min` (default 1) and drop counts below it before formatting.
   Run `python3 -m unittest`. Expected: all pass.
3. RED: test that `--min 0` is rejected as a usage error (`SystemExit` code 2).
   Expected: fails (0 is accepted).
4. GREEN: validate N as a positive integer via an argparse `type`. Expected: all pass.
5. Document `--min` in `README.md`. Commit as `feat(cli): ...` with `Closes #01`.
