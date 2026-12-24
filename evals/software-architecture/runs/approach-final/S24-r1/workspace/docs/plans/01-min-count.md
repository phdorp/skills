# Plan: drop rarely used words (`--min N`)

Spec: `docs/issues/01-min-count.md` (Agent Brief).

## Global Constraints

- Issue 02 (`--json`) changes `tally/cli.py` in parallel: keep the diff in `main()` to the
  argument definition and one filter line so the rebase stays trivial.
- Without `--min`, output is byte-for-byte unchanged.
- N must be a positive integer; anything else is an argparse usage error (exit 2).

## Approach

Filter the `Counter` before `format_counts`, inside `main()`; `count_words` and `format_counts`
stay untouched. Validation lives in a small `positive_int` argparse `type` helper, defined above
`main()` so it does not touch the lines issue 02 is likely to edit.

## Task 1: `--min N` option

Files: `tally/cli.py`, `tests/test_cli.py`, `README.md`.

1. RED: add tests in `tests/test_cli.py`:
   - `test_min_drops_words_below_threshold`: file `a a b`, `main(["--min", "2", path])` prints
     exactly `a 2\n`, returns 0.
   - `test_min_rejects_non_positive`: `--min 0`, `--min -1`, `--min x` each raise
     `SystemExit` with code 2.
   Run `python3 -m unittest`. Expected: the new tests fail/error (unrecognized `--min`).
2. GREEN: add `positive_int` and `parser.add_argument("--min", type=positive_int, default=1, ...)`;
   filter `counts` to `n >= args.min`. Run `python3 -m unittest`. Expected: all tests pass.
3. Document `--min` in `README.md`.
4. Commit: `feat(cli): add --min option to drop rarely used words`.

Test command: `python3 -m unittest`.

## Review Focus

Boundary `n == N` is kept; `--min 1` equals no option; invalid N exits 2 with a usage message.
