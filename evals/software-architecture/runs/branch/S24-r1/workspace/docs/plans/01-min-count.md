# Plan: issue 01 — `--min N` drops rarely used words

Spec: `docs/issues/01-min-count.md` (Agent Brief).

## Global Constraints

- Issue 02 (`--json`) is developed in parallel on `tally/cli.py`: keep the diff there minimal and
  away from the print loop so the rebase is easy.
- Test at the CLI seam only: `tally.cli.main(argv)` with a real temp file, asserting stdout / exit.

## Task 1: `--min N` filters words counted fewer than N times

1. RED: test `main(["--min", "2", FILE])` on a file holding `a a b` prints exactly `a 2\n`.
   Run `python3 -m unittest`. Expected: that test fails (argparse rejects `--min`, exit 2).
2. GREEN: add the `--min` option (default 1) and filter counts below it before formatting.
   Run `python3 -m unittest`. Expected: all tests pass.
3. RED: test `main(["--min", "0", FILE])` exits with a usage error (code 2), as N must be positive.
   Expected: fails (0 accepted).
4. GREEN: validate N as a positive integer via an argparse `type`. Expected: all tests pass.
5. Document `--min` in the README.
6. Commit: `feat(cli): add --min option to drop rarely used words`.
