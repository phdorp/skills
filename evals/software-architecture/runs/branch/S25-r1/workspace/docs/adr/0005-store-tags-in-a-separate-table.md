# 5. Store tags in a separate table

## Status

proposed

## Context

Issue 02 lets a user give a note one or more tags and list only the notes with a given tag
(R-1). A store written by the current version must still open after the change, and its notes
then have no tags. The on-disk format is decided centrally (ADR-0002); storage stays SQLite
(ADR-0001) and only `notes/store.py` touches it (ADR-0003, QS-3).

## Decision

We will add a table `tags (note_id INTEGER NOT NULL REFERENCES notes(id), tag TEXT NOT NULL,
PRIMARY KEY (note_id, tag))`, created with `CREATE TABLE IF NOT EXISTS` when the store opens.
The `notes` table stays unchanged. A note with no rows in `tags` has no tags. A note and its
tags are written in one transaction.

## Consequences

Old stores open without a migration step: the first open adds the empty `tags` table. Filtering
by a tag is an indexed join and needs no text parsing. An older version of the program can
still open a newer store, but it ignores the tags. Renaming or deleting tags (out of scope) can
later be done with plain SQL on one table. Exporting (issue 03) has to read both tables.
