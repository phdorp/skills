# SDD ledger — plan: docs/plans/2026-12-22-weekly-report.md
Mode: 1 — harness allows subagents only on request
Copies: none
Preflight: Tasks 1, 2 and 3 share `main` in tally/cli.py; each adds its own option — no conflict
Task 1: Ruling: `--min` counts after lower-casing, so `The` and `the` add up to one word — the text output already does — if wrong, the filter moves before `text.lower()`
Task 1: minor (deferred): the tests leave their temp directories behind
Task 1: complete (tests: python3 -m unittest → OK)
Paused: Task 2 — waits for the maintainer (extract the ranking into tally/report.py, or write the sort a second time in cli.py?)
Paused: Task 3 — waits for the maintainer (offer the comparison as `--compare OLD FILE` or as a subcommand?)
Task 2: complete (tests: python3 -m unittest → OK)
