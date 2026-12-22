# Plan: `--min N` drops rarely used words (issue #01)

Spec: `docs/issues/01-min-count.md` (its Agent Brief is binding).

## Global Constraints

- `python3 -m tally --min N FILE` prints only words counted at least N times, same order and
  format as today (most frequent first, ties alphabetical, `word count` per line).
- Without `--min`, output is unchanged.
- N must be a positive integer; anything else (`0`, `-1`, `x`) is a usage error (argparse exit 2).
- Issue 02 (`--json`) is being implemented in parallel and also edits `tally/cli.py`: keep the
  diff in `tally/cli.py` minimal — one `add_argument` call, one small validator function, one
  filter line in `main`. Do not restructure `main`, `count_words` or `format_counts`.
- Standard library only; tests use `unittest`. Conventional commits.

## Task 1: Add the `--min N` option

**Files:** `tests/test_cli.py`, `tally/cli.py`, `README.md`

Steps:

1. Add tests to the `Main` class in `tests/test_cli.py` (reuse the existing temp-file pattern):
   - `test_min_drops_words_below_threshold`: file `a a b`, `main(["--min", "2", path])` returns 0
     and prints exactly `"a 2\n"`.
   - `test_min_rejects_non_positive`: for each of `"0"`, `"-1"`, `"x"`, `main(["--min", v, path])`
     raises `SystemExit` with code 2 (suppress stderr with `redirect_stderr`).
2. Run `python3 -m unittest`.
   Expected: the two new tests fail/error (unrecognized argument `--min`); the 3 existing pass.
3. In `tally/cli.py`: add a `positive_int(value)` function that returns `int(value)` if it is
   ≥ 1 and otherwise raises `argparse.ArgumentTypeError` (also for non-integers); add
   `parser.add_argument("--min", type=positive_int, default=1, metavar="N", help="only show words counted at least N times")`;
   after counting, keep only entries with count ≥ `args.min` before formatting.
4. Run `python3 -m unittest`.
   Expected: `Ran 5 tests` … `OK`.
5. Add one line to `README.md` documenting `--min N`.
6. Commit: `feat(cli): add --min option to drop rarely used words`.
