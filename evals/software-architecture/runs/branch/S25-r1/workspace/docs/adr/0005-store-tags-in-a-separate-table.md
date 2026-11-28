# 5. Store tags in a separate table

## Status

proposed

## Context

Issue 02 lets a note carry any number of tags and `notes list` filter by one (R-1). That
changes the on-disk format, which ADR-0002 reserves for the architect. A store written by the
current version must still open (R-2, QG-1), only the standard library may be used (R-3,
QG-2), and the storage stays swappable behind `notes/store.py` (ADR-0003, QG-3, QS-3).

Options:

1. A table `tags (note_id INTEGER NOT NULL REFERENCES notes(id), tag TEXT NOT NULL,
   PRIMARY KEY (note_id, tag))`, created with `CREATE TABLE IF NOT EXISTS`.
2. A column `tags TEXT` on `notes` holding a delimited or JSON list, added with
   `ALTER TABLE` when missing.

## Decision

Recommended, awaiting the architect: option 1. We will keep tags in a separate `tags` table
keyed by note id and tag, created on open if missing. The `notes` table is unchanged.

## Consequences

Old stores open without a migration step: the new table is simply added, and their notes
have no tags. Filtering is an indexed join, and a tag cannot contain a delimiter problem.
`add` writes the note and its tags in one transaction, so QS-1 still holds. Option 2 would
need a schema check on every open and string parsing for filtering. Older versions of the
program still open a store that has a `tags` table; they ignore it.
