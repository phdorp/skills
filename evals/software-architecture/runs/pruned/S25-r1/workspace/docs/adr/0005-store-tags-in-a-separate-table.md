# 5. Store tags in a separate table

## Status

proposed

## Context

Issue 02 lets a note carry tags and lets `notes list` filter by one (R-1). This changes the
on-disk format, which ADR-0002 reserves for the architect. A store written by the current
version must still open after the change and its notes must have no tags, so the change must
not lose notes or leave an old store unreadable (R-2, QG-1, QS-1). Only `notes/store.py` may
know the schema (ADR-0003, QS-3). Storage stays SQLite (ADR-0001).

Options:

1. A table `note_tags (note_id INTEGER NOT NULL REFERENCES notes(id), tag TEXT NOT NULL,
   PRIMARY KEY (note_id, tag))`, created with `CREATE TABLE IF NOT EXISTS` when the store
   opens. The `notes` table stays as it is.
2. A `tags TEXT` column on `notes` holding the tags joined by a separator, added with
   `ALTER TABLE` when the store opens and finds it missing. Filtering matches inside the
   string.

## Decision

Recommended, awaiting the architect: option 1. We will keep tags in a `note_tags` table, one
row per note and tag, created when the store opens if it does not exist. A note and its tags
are written in one transaction.

## Consequences

An old store opens unchanged and gains an empty `note_tags` table on first open; it needs no
data migration and no schema version. Filtering by tag is an exact match on an indexed column,
and tags may contain any character. Reading a note's tags needs a second query or a join.
Option 2 would need a migration step that rewrites the `notes` table on old stores and a
separator that tags must not contain. A later rename or delete of tags (out of scope for
issue 02) touches only `note_tags`.
