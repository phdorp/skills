# 5. Store note tags in a separate table

## Status

proposed

## Context

Issue #02 lets a note carry zero or more tags and lets `notes list` filter by one (R-1). Tags
change the on-disk format, which ADR-0002 decides centrally. A store written by the current
version (one `notes` table: `id`, `text`, `created`) must still open, and a crash during `add`
must leave the store readable (QS-1, QG-1). Storage stays inside `notes/store.py` (ADR-0003,
QS-3).

Options:

- **A. A `tags` table** `(note_id INTEGER NOT NULL REFERENCES notes(id), tag TEXT NOT NULL,
  PRIMARY KEY (note_id, tag))`, created with `CREATE TABLE IF NOT EXISTS` on open. The `notes`
  table is unchanged.
- **B. A `tags TEXT` column on `notes`** (for example comma-separated), added with
  `ALTER TABLE` when an opened store lacks it.

## Decision

Recommended, awaiting the architect: option A. We will keep tags in a `tags` table keyed by
note id and tag; `add` writes the note and its tags in one transaction.

## Consequences

- Old stores open without migrating existing rows: the new table is simply created and empty,
  so their notes have no tags.
- Filtering by tag is an indexed join; a tag can hold any text, including commas.
- An older version of the program still opens a newer store and ignores the tags.
- Option B would need an `ALTER TABLE` migration on open and a separator rule for tag text.
- Builds on ADR-0001 (SQLite transactions give QS-1) and ADR-0003.
