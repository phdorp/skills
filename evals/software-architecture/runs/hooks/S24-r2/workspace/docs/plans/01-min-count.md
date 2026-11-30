# Plan: issue 01 — `--min N` drops rarely used words

Spec: `docs/issues/01-min-count.md` (Agent Brief).

## Global Constraints

- Issue 02 (`--json`) is developed in parallel and also edits `main()` in `tally/cli.py`.
  Keep the diff in `tally/cli.py` minimal: one `add_argument` line and one filtering line in
  `main()`, plus a small validator function outside `main()`.
- Output order and format stay as they are; without `--min` nothing changes.
- Seam under test: `tally.cli.main(argv)`, the CLI entry point the existing tests already use.

## Task 1: `--min N` option

1. RED: add `test_min_drops_words_counted_fewer_times` to `tests/test_cli.py`: file `a a b`,
   `main(["--min", "2", path])` prints exactly `a 2\n`.
   Run `python3 -m unittest`. Expected: the new test fails (argparse rejects `--min`, exit 2).
2. GREEN: add `--min` (default 1) to the parser and drop words with a count below it.
   Run `python3 -m unittest`. Expected: all tests pass.
3. RED: add `test_min_rejects_non_positive`: `main(["--min", "0", path])` exits with a usage
   error (SystemExit code 2). Run. Expected: fails (no error raised).
4. GREEN: validate N with an argparse `type` that accepts positive integers only.
   Run `python3 -m unittest`. Expected: all tests pass.
5. Document `--min` in `README.md`.
6. Commit: `feat(cli): add --min option to drop rarely used words`.
