# Plan: issue 01 — `--min N` drops rarely used words

Spec: `docs/issues/01-min-count.md` (Agent Brief).

## Global Constraints

- Issue 02 (`--json`) is being worked in parallel and edits `tally/cli.py` too. Keep the diff
  there minimal: one helper, one `add_argument` line, one filter line. Filter the counts in
  `main` before any output so that a later `--json` honors `--min` too.
- No new dependencies. Tests run with `python3 -m unittest`.

## Seams under test

- `tally.cli.main(argv)` — the CLI entry point the existing `Main` tests already use. Catches
  the observable output and argument validation; misses nothing the brief asks for.

## Task 1: `--min N` option

1. RED: in `tests/test_cli.py` add `Main.test_min_drops_words_below_threshold`: file `a a b`,
   `main(["--min", "2", path])` prints exactly `a 2\n`.
   Run `python3 -m unittest`. Expected: that test fails with an argparse usage error
   (`unrecognized arguments`), all others pass.
2. GREEN: add `--min` (type: positive int, default 1) to the parser, and keep only counts
   `>= args.min` before formatting. Run `python3 -m unittest`. Expected: all pass.
3. RED: add `Main.test_min_rejects_non_positive`: `main(["--min", "0", path])` raises
   `SystemExit` with code 2. Expected: fails (no exit, prints nothing).
4. GREEN: the `--min` type rejects values < 1 with `argparse.ArgumentTypeError`.
   Run `python3 -m unittest`. Expected: all pass.
5. Commit `feat(cli): add --min option to drop rarely used words` with `Closes #01`.
