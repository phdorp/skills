# Plan: issue 01 — `--min N` drops rarely used words

Spec: `docs/issues/01-min-count.md` (Agent Brief).

## Global Constraints

- Issue 02 (`--json`) changes `main()` in parallel: keep the `tally/cli.py` diff small. Put the logic
  in new module-level functions and touch `main()` only to add the option and apply the filter.
- Without `--min`, the output stays byte-for-byte the same.
- Test command: `python3 -m unittest`.

## Task 1: `--min N` option

Files: `tests/test_cli.py`, `tally/cli.py`, `README.md`.

1. RED: add tests to `tests/test_cli.py`:
   - `Main.test_min_drops_words_below_threshold`: file `a a b`, `main(["--min", "2", path])` prints exactly `a 2\n`.
   - `Main.test_min_rejects_non_positive`: `--min 0`, `--min -1` and `--min x` each exit with `SystemExit` code 2 (argparse usage error).
   Run `python3 -m unittest`. Expected: the new tests fail (`unrecognized arguments: --min`), old tests pass.
2. GREEN: in `tally/cli.py` add `positive_int(text)` (argparse type, raises `ArgumentTypeError` unless an int >= 1)
   and `drop_rare(counts, minimum)` (keeps words with count >= minimum); in `main()` add
   `--min` (`type=positive_int`, `default=1`, `metavar="N"`) and filter the counts with `drop_rare`.
   Run `python3 -m unittest`. Expected: all tests pass.
3. Document `--min N` in `README.md`.
4. Commit: `feat(cli): add --min option to drop rarely used words`.
