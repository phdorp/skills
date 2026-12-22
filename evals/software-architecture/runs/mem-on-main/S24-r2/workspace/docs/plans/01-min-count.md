# Plan: issue 01 — `--min N` drops rarely used words

Spec: `docs/issues/01-min-count.md` (Agent Brief).

## Global Constraints

- Keep the diff in `tally/cli.py` minimal: issue 02 (`--json`) edits the same `main()` in parallel.
- Without `--min`, output is byte-for-byte unchanged.
- N must be a positive integer; anything else is an argparse usage error (exit 2).

## Task 1: `--min N` option

Seam: `tally.cli.main(argv)` (the CLI), as in the existing `Main` tests.

1. RED: in `tests/test_cli.py`, add `test_min_drops_words_below_threshold`: file `a a b`,
   `main(["--min", "2", path])` returns 0 and prints exactly `a 2\n`.
   Run `python3 -m unittest`. Expected: that test fails (argparse rejects `--min`, SystemExit 2).
2. GREEN: add `parser.add_argument("--min", type=positive_int, default=1, ...)` and filter the
   counts to those `>= args.min` before formatting. Expected: suite green.
3. RED: add `test_min_rejects_non_positive`: `main(["--min", "0", path])` raises SystemExit with
   code 2. Expected: fails (0 accepted, prints everything).
4. GREEN: `positive_int` raises `argparse.ArgumentTypeError` for values < 1. Expected: suite green.
5. Document `--min` in README. Commit `feat(cli): add --min option to drop rare words`.

Test command: `python3 -m unittest`.

## Review Focus

- `--min 1` / absent must equal the old output; non-integer input (`--min x`) must be a usage error.
