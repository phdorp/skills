# 5. Store tags in a separate table

## Status

proposed

## Context

Issue 02 lets a user tag notes (`notes add --tag work "Call Ann"`, `--tag` repeatable) and
filter `notes list --tag work`. A user's need to keep notes of different kinds apart is not yet
a requirement in arc42; it extends R-1. Tags change the on-disk format, which ADR-0002 reserves
for the architect, inside the SQLite file of ADR-0001. A store written by the current version
must still open (issue 02), with no note lost (R-2, QG-1, QS-1). Only `notes/store.py` may know
the format (ADR-0003, QS-3).

Options:

1. A table `tags (note_id INTEGER NOT NULL REFERENCES notes(id), tag TEXT NOT NULL,
   PRIMARY KEY (note_id, tag))`, created with `CREATE TABLE IF NOT EXISTS` when the store
   opens. The `notes` table stays as it is.
2. A `tags` TEXT column on `notes` holding a delimited or JSON list, added with
   `ALTER TABLE` when a store without it opens.
3. Option 1 or 2 behind a schema version (`PRAGMA user_version`) and numbered migrations.

## Decision

Recommended, awaiting the architect: option 1. We will keep tags in their own `tags` table,
one row per note and tag, created on open if missing, and write a note and its tags in one
transaction. `notes add` and `notes list` gain a repeatable `--tag TAG` option; `list --tag`
prints the notes carrying that tag.

## Consequences

An existing store opens unchanged except for the new, empty table; its notes have no tags, and
an older version of the program still reads the file. Filtering is an exact match in SQL with
no delimiter rules. Adding a note with tags stays atomic (QS-1). A later schema change still
has no version marker; option 3 can be added when the first real migration is needed.
