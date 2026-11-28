# 4. Store tags in a comma-separated column

## Status

proposed

## Context

Users want to group notes and list one group (R-1, QG-3). The on-disk format and the CLI options
are decided centrally (ADR-0002), so this decision needs the architect. The notes table already
exists in stores users keep for years, so existing stores must open after the change (R-2, QS-1).
Storage stays in SQLite (ADR-0001) and only `notes/store.py` touches the database (ADR-0003).

## Decision

We will add a `tags` column to the `notes` table: text, comma-separated, default empty. On open,
the store adds the column to an existing table with `ALTER TABLE`.

We will add a repeatable `--tag` option to `notes add`, and a `--tag` option to `notes list` that
shows only notes carrying that tag.

## Consequences

- Stores created before this change keep working; the migration is one `ALTER TABLE` on open.
- A comma-separated column keeps the schema to one table, but tag names cannot contain commas,
  and filtering by tag matches on the text of the column rather than on a join. Moving to a tags
  table later means a new ADR and a data migration.
- Open for the architect: whether tag names containing commas are rejected or escaped. This ADR
  does not decide it.
- Changes `Note` in `notes/model.py` and the `Store` interface; ADR-0003 still holds because the
  CLI reaches tags only through `Store`.
