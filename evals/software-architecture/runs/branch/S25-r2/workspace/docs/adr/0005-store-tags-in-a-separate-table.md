# 5. Store tags in a separate table

## Status

proposed

## Context

Issue 02 lets a note carry tags and `notes list` filter by one (R-1). The on-disk format is
decided centrally (ADR-0002) and storage is SQLite (ADR-0001). A store written by the current
version must still open after the change, without losing a note (R-2, QG-1), and only
`notes/store.py` may know the format (ADR-0003, QS-3).

Options:

1. A table `tags (note_id INTEGER NOT NULL REFERENCES notes(id), tag TEXT NOT NULL,
   PRIMARY KEY (note_id, tag))`, created with `CREATE TABLE IF NOT EXISTS` like `notes`.
2. A `tags TEXT` column on `notes` holding a delimited list, added to existing stores with
   `ALTER TABLE` on open.

## Decision

Recommended, awaiting the architect: option 1. We will keep tags in a separate `tags` table,
one row per note and tag. Opening a store creates the table if it is missing; the `notes` table
is unchanged. A note and its tags are written in one transaction.

## Consequences

An old store opens unchanged and its notes have no tags; no migration step or schema version
is needed yet. Filtering by tag is an exact match on an indexed key, not a substring search on
a delimited string. Reading notes with their tags needs a second query or a join. Option 2
would need a migration on open and a delimiter that tags may not contain. ADR-0004 (proposed)
is unaffected: tags live in the same database file.
