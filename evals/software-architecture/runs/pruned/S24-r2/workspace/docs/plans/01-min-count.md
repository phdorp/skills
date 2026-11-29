# Plan: issue 01 — `--min N` drops rarely used words

Spec: `docs/issues/01-min-count.md` (Agent Brief).

## Global constraints

- Issue 02 (`--json`) is developed in parallel and will change how `main` prints. Keep the diff
  in `tally/cli.py` minimal: filter the counts right after counting, before any formatting, so
  the output path stays untouched.
- Without `--min`, output is unchanged.

## Task 1: `--min N` option

Files: `tests/test_cli.py`, `tally/cli.py`, `README.md`.

1. RED — add tests to `tests/test_cli.py`:
   - `main(["--min", "2", FILE])` on `a a b` prints exactly `a 2\n` and returns 0.
   - `--min 0`, `--min -1` and `--min x` exit with argparse's usage error (`SystemExit`, code 2).
   Run `python3 -m unittest`. Expected: the new tests fail (unrecognized `--min`).
2. GREEN — in `tally/cli.py`:
   - add `positive_int(text)`, an argparse type that rejects values below 1;
   - add `drop_rare(counts, minimum)` returning a `Counter` of the words counted `>= minimum`;
   - in `main`: `parser.add_argument("--min", type=positive_int, default=1, ...)` and
     `counts = drop_rare(counts, args.min)` after counting.
   Run `python3 -m unittest`. Expected: all tests pass.
3. Document `--min N` in `README.md`.
4. Commit: `feat(cli): add --min option to drop rarely used words`.
