# 4. Store tags as a comma-separated column and take them through a --tag option

## Status

proposed

## Context

Users want to group notes by tag and list one group (R-1, QG-3). Tags change the on-disk format
of the `notes` table: a new column must be added to databases that already exist, so stores
created before this change must still open (R-2, QS-1). The migration must be an `ALTER TABLE`
that leaves the file readable if the process is killed during it. `Note` crosses the boundary
between `store` and `cli` (ADR-0003), so its new field is an interface change. The CLI gains
options (`add --tag`, `list --tag`), which ADR-0002 lists as decided centrally. No accepted ADR
settles either point. This ADR replaces nothing.

## Decision

We will add a `tags` column to the `notes` table: comma-separated text, default empty. Existing
stores are migrated with `ALTER TABLE notes ADD COLUMN tags`. `Note` gains a `tags` field. The
`add` command takes `--tag`, repeatable. The `list` command takes `--tag` and prints only notes
carrying that tag.

## Consequences

Tags are stored in the same SQLite file as notes, so no new storage engine or file is needed
(ADR-0001 is unchanged). The comma-separated format is simple but cannot hold a tag that contains
a comma, and matching a tag needs a text match rather than an index; the architect should decide
whether that limit is acceptable. Only `notes/store.py` touches the column (ADR-0003). `cli`
and `model` change to carry the new field. Future commands that read tags must use `Store`.
Search order (the separate Task 1) is unaffected.
