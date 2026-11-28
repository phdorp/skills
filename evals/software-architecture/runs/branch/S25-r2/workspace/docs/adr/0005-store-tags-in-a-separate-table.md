# 5. Store note tags in a separate table

## Status

proposed

## Context

Issue 02 lets a note carry tags and `notes list` filter by one (R-1). That changes the on-disk
format, which ADR-0002 reserves for the architect. A store written by the current version must
still open, with its notes untagged (R-2, QG-1). Only the standard library is allowed (R-3), so
there is no migration framework. Only `notes/store.py` may know the schema (ADR-0003, QS-3).
Issue 01 is changing `Store.search` at the same time, so whatever changes `notes` queries makes
the two changes harder to merge.

Options:

- A. A new table `tags (note_id INTEGER NOT NULL REFERENCES notes(id), tag TEXT NOT NULL,
  PRIMARY KEY (note_id, tag))`, created with `CREATE TABLE IF NOT EXISTS` when the store opens.
  The `notes` table stays as it is.
- B. A `tags TEXT` column on `notes` (for example comma-separated), added to old stores with
  `ALTER TABLE` when the store opens.

## Decision

Recommended, awaiting the architect: option A. We will keep tags in a separate `tags` table
keyed by note id and tag, created when the store opens if it is missing. The `notes` table and
its rows are not changed.

## Consequences

Old stores open with no migration step. Their notes have no tags until a new note is added with
tags. A tag can contain any text, commas included. `add` writes the note and its tags in one
transaction, so a crash leaves either both or neither (QS-1). An older build ignores the `tags`
table, so a store can be opened again by the previous version. Filtering by tag needs a join
or a subquery. Option B would have changed every `notes` query and conflicted with issue 01.
Nothing replaces ADR-0001 or ADR-0003; both still hold.
