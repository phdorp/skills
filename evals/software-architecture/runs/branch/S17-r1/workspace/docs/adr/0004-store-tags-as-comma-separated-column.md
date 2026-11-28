# 4. Store tags as a comma-separated column and add `--tag` options

## Status

proposed

## Context

Users want to group notes by tag and list one group (R-1, QG-3). Tags change the on-disk format
of the `notes` table, which ADR-0001 stores in one SQLite file, and add CLI options, which
Record architecture decisions (ADR-0002) decides centrally. Existing stores must keep opening
(QS-1 requires a store that still opens after a crash). Only `notes/store.py` may touch the
database (ADR-0003). No ADR yet settles either the format or the options.

## Decision

We will add a `tags` column to the `notes` table: comma-separated text, default empty. An
existing table is migrated on open with `ALTER TABLE notes ADD COLUMN tags`. `Note` gains a
`tags` field. `notes add` takes `--tag` (repeatable). `notes list` takes `--tag`, which prints
only notes carrying that tag.

Open point for the architect: a tag containing a comma cannot be represented in this format.
Options are to reject such tags, or to choose another encoding (for example a separate
`note_tags` table).

## Consequences

Tag storage stays inside `notes/store.py`, so the CLI and `Note` see only a tuple of tags.
Filtering by tag is a substring match on the column, which can match a tag inside a longer
tag unless the filter compares whole comma-separated items; the store must do that. Old stores
gain an empty `tags` column and keep working; the migration must be verified against an
existing file. A separate `note_tags` table would be a new ADR that supersedes this one.
`search` and `all` are unaffected except for the added field. ADR-0001 and ADR-0003 are not
changed.
