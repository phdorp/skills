# Plan: issue 01 — `--min N` drops rarely used words

Spec: `docs/issues/01-min-count.md` (Agent Brief).

## Global constraints

- Issue 02 (`--json`) changes `tally/cli.py` in parallel: keep the diff there minimal (one
  argument, one filter), no restructuring of `main`.
- Seam under test: the command line, through `tally.cli.main(argv)` (the brief's key interface).
  `count_words` and `format_counts` stay unchanged.

## Task 1 — `--min N` filters words counted fewer than N times

1. RED: test in `tests/test_cli.py`: file `a a b`, `main(["--min", "2", path])` prints exactly
   `a 2\n`. Expected: fails (argparse rejects `--min`, exit 2).
2. GREEN: add `--min` (int, default 1) and filter counts before formatting.
   Expected: `python3 -m unittest` passes, all tests.

## Task 2 — N must be a positive integer

1. RED: `main(["--min", "0", path])` exits with a usage error (`SystemExit` code 2).
   Expected: fails (0 accepted, prints every word).
2. GREEN: an argparse `type` that rejects values < 1. Expected: full suite passes.

Commit each task with a conventional commit.
