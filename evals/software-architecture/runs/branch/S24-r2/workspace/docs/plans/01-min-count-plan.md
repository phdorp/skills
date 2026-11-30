# Plan: issue 01 — `--min N` drops rarely used words

Spec: `docs/issues/01-min-count.md` (Agent Brief).

## Global Constraints

- Issue 02 (`--json`) changes `tally/cli.py` in parallel: keep the diff there minimal and away
  from the print loop (filter right after counting, before formatting/printing).
- Without `--min`, output is unchanged.

## Seam

`tally.cli.main(argv)` — the CLI invocation, as the existing `Main` tests use it. Catches the
user-visible output and argument validation; misses nothing the brief asks for.

## Task 1: `--min N` option

1. RED: `test_min_drops_words_counted_fewer_times` — file `a a b`, `main(["--min", "2", path])`
   prints exactly `a 2\n`. Run `python3 -m unittest`. Expected: fails (argparse rejects `--min`).
2. GREEN: add `--min` (default 1) and keep only counts `>= args.min`.
   Run `python3 -m unittest`. Expected: all pass.
3. RED: `test_min_rejects_non_positive` — `main(["--min", "0", path])` exits with status 2.
   Expected: fails (no SystemExit).
4. GREEN: `--min` type that rejects integers < 1. Expected: all pass.
5. Commit: `feat(cli): add --min option to drop rarely used words`.
