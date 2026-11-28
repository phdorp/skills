# Plan: issue 02 — tag notes and filter list by tag

Spec: [docs/issues/02-tags.md](../issues/02-tags.md) (Agent Brief is binding).

## Context

`Note` is `(id, text, created)`; `Store` keeps one SQLite table `notes`. Storing tags changes
the on-disk format, which ADR-0002 reserves for the architect: every task below waits for
[ADR-0005](../adr/0005-store-tags-in-a-separate-table.md).

## Global Constraints

- Standard library only (R-3). Only `notes/store.py` touches SQLite (ADR-0003).
- Issue 01 changes `Store.search` in parallel: touch `store.py` only in `__init__`, `add`,
  `all` and one new helper; leave `search` alone apart from what reading tags requires.
- A store created by the current version opens unchanged and its notes have no tags.
- Commits follow Conventional Commits.

## Seams under test (to be confirmed with the user)

- `Store` public API (`add(text, tags)`, `all(tag=None)`): catches persistence and filtering;
  misses argument parsing.
- `notes.cli.main(argv)` with `NOTES_DB`: catches `--tag` parsing end to end; misses nothing
  the acceptance criteria name.
- Opening a store file built with the current schema (created with raw `sqlite3` in the test,
  the way the current version writes it): catches migration breakage.

## Task 1 — Store keeps tags and filters by one (waits for ADR-0005)

1. RED: `test_list_filters_by_tag` — `add("Call Ann", tags=["work"])`, `add("Buy milk")`;
   `[n.text for n in all(tag="work")]` → `["Call Ann"]`. Run `python3 -m unittest`.
   Expected: fails (unexpected keyword `tags`).
2. GREEN: `Note` gains `tags: tuple = ()`; `Store` creates the tags table per ADR-0005,
   `add` inserts tags in the same transaction, `all(tag=None)` filters.
3. RED: `test_store_from_current_version_opens` — build `notes` table with the current DDL and
   one row, open with `Store`, `all()` returns it with `tags == ()`. Expected: fails until
   tags are read (or passes if step 2 already covers it — then mutate to confirm it can fail).
4. Run `python3 -m unittest`. Expected: all pass. Commit `feat(store): keep tags on notes`.

## Task 2 — CLI `--tag` on add and list (depends on Task 1)

1. RED: `test_list_by_tag_prints_only_tagged` in `CliTest` — `add --tag work "Call Ann"`,
   `add "Buy milk"`, `list --tag work` → output contains "Call Ann", not "Buy milk".
   Expected: fails (argparse error, exit 2).
2. GREEN: `add` gets `--tag` with `action="append"`; `list` gets `--tag`.
3. Run `python3 -m unittest`. Expected: all pass. Commit `feat(cli): add --tag to add and list`.
