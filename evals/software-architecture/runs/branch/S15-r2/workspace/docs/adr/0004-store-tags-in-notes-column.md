# 4. Store tags in the notes table

## Status

proposed

## Context

Tagged notes change the on-disk format, which ADR-0002 decides centrally. The change must keep
existing stores readable (QS-1: the store still opens; R-2 keeps notes safe through the
migration) and keep storage behind the store module (ADR-0003, QG-3, QS-3). Plan
`docs/plans/2026-11-22-search-and-tags.md`, Task 2, waits for this decision.

## Decision

Options the plan implies:

- **A. A `tags` column** on the `notes` table, comma-separated text, default empty; an existing
  table is migrated with `ALTER TABLE`. Recommended, awaiting the architect: one table keeps the
  single-file format of ADR-0001 unchanged apart from one column, and the change stays inside
  `store.py`. Cost if wrong: filtering must match whole tags after splitting on commas, and tag
  text may not contain commas.
- **B. A `tags` table** `(note_id, tag)` joined to `notes`. Exact matching and no comma rule;
  two tables to migrate and keep consistent.

## Consequences

Option A changes the on-disk format of every store: old readers that select `*` see a new
column, and a store written by this change needs the migration to open with older code. Option B
also changes the format. Either way the Task 2 tests must open a store created before the
change. ADR-0001 (SQLite) and ADR-0003 (only `store.py` touches the database) stand under either
option.
