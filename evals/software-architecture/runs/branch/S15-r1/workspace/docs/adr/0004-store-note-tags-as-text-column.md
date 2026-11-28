# 4. Store note tags as a text column on the notes table

## Status

proposed

## Context

Users want to tag notes and filter `list` by tag (R-1, the core use). The storage engine and
the on-disk format are decided centrally (ADR-0001, ADR-0002), so the tags representation is
the architect's decision. Existing stores hold notes without tags and must still open after the
change (R-2, QS-1). Tags are a plan item in `docs/plans/2026-11-22-search-and-tags.md`, Task 2.

Options:

- **A. Text column (plan).** Add a `tags` column to `notes`: comma-separated text, default
  empty, added to an existing table with `ALTER TABLE`.
- **B. Join table.** Add a `tags` table and a `note_tags` link table; `list --tag` joins.

## Decision

Recommended, awaiting the architect: **A**. We will add a `tags` text column to the `notes`
table, holding comma-separated tag names, default empty, migrated with `ALTER TABLE`. Tag names
may not contain commas; `add --tag` rejects one with exit code 1.

## Consequences

Simpler schema, one table, one migration; `list --tag` filters on the column. Tags cannot
contain commas, and tag filtering matches whole names only if the query is written with
delimiters. B would make tag names free-form and filtering exact, at the cost of a second table
and a join. The new columns change the on-disk format, so a store written with tags is not
readable by the previous version of the program. Affects no other accepted ADR; ADR-0003 holds
because all access goes through `Store`.
