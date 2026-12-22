# Plan: issue 01 — `--min N` drops rarely used words

Spec: `docs/issues/01-min-count.md` (the Agent Brief is the contract).

## Global Constraints

- `python3 -m tally --min N FILE` prints only words counted at least N times, same order and format.
- Without `--min`, output is unchanged.
- N must be a positive integer; anything else is a usage error (argparse exit status 2).
- Issue 02 (`--json`) is being implemented in parallel and also edits `main()` in `tally/cli.py`:
  keep the `tally/cli.py` diff minimal — one `add_argument` line, one filtering line, and a small
  validator function. Do not restructure `main()`, `count_words` or `format_counts`.
- Tests use `unittest` only. Conventional commit messages.

### Task 1: Add the `--min N` option

**Files:** `tally/cli.py`, `tests/test_cli.py`, `README.md`

**Steps**

1. RED — in `tests/test_cli.py` class `Main`, add `test_min_drops_words_counted_fewer_times`:
   file holding `a a b`, `main(["--min", "2", path])` returns 0 and prints exactly `"a 2\n"`.
   Run `python3 -m unittest tests.test_cli -v`.
   Expected: the new test fails (argparse error / SystemExit 2 on unknown `--min`).
2. GREEN — in `tally/cli.py` add a `positive_int(text)` function that returns `int(text)` when it
   is ≥ 1 and otherwise raises `argparse.ArgumentTypeError`; add
   `parser.add_argument("--min", type=positive_int, default=1, metavar="N", help="only print words counted at least N times")`;
   after counting, keep only entries with `n >= args.min`.
   Run `python3 -m unittest tests.test_cli -v`. Expected: all pass.
   Commit: `feat(cli): add --min option to drop rarely used words`.
3. RED — add `test_min_rejects_non_positive_values`: for each of `"0"`, `"-1"`, `"x"`,
   `main(["--min", value, path])` raises `SystemExit` with code 2 (silence stderr with
   `redirect_stderr`). Run the test. Expected: if step 2's validator is correct it passes
   immediately — then temporarily break the validator (e.g. `type=int`) to watch it fail, restore,
   and record both runs.
   Commit: `test(cli): reject non-positive --min values`.
4. Docs — README: one sentence documenting `--min N`.
   Commit: `docs(readme): document --min option`.
5. Run `python3 -m unittest`. Expected: `OK`, 5 tests.
