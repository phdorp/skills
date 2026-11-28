# 4. Store note tags as a comma-separated column and add --tag to add and list

## Status

proposed

## Context

Users want to group notes by tag and list one group (plan `docs/plans/2026-11-22-search-and-tags.md`,
Task 2). Serves R-1 (users add, list and search notes from the command line), QG-3 and QS-3
(a contributor changes one part of the program). No R-n names tags yet: this is a new need, not
in arc42 section 1.

The change touches two decisions ADR-0002 keeps central:

- the on-disk format: a `tags` column is added to the `notes` table, migrated with `ALTER TABLE`
  for stores created before this change (R-2, QS-1: existing stores must still open);
- CLI options: `add` gains `--tag` (repeatable) and `list` gains `--tag`.

Options considered:

1. Comma-separated `tags` text column on `notes` (the plan's design). One table, one migration,
   no join. Filtering needs care: a naive `LIKE '%work%'` also matches `homework`, so the match
   must compare whole tags.
2. A separate `tags` table keyed by note id. Exact matching and per-tag indexes, but a second
   table, a join in `Store`, and a more involved migration.

## Decision

Recommended, awaiting the architect: We will add a `tags` text column to `notes`, holding the
tags comma-separated (default empty), migrate existing stores with `ALTER TABLE`, and add
`--tag` (repeatable) to `add` and `list`. Tags may not contain commas; the store rejects them.
Matching compares whole tags.

## Consequences

- Stores created before this change open unchanged after migration; the migration is one
  `ALTER TABLE` inside `Store.__init__`.
- The on-disk format gains a column. Older program versions cannot read tags, but still read
  the note text and ids.
- Tag filtering is a text match in SQL, so it scales to a personal notes database, not to large
  tag indexes. Option 2 would be the change if that stops being true.
- Only `notes/store.py` touches the column (ADR-0003); `notes/cli.py` gains the two options.
- Not covered by an accepted ADR until this is accepted: Task 2 of the plan waits for it.

New requirement: tag notes and filter `list` by tag — suggest running `add-requirements`.
