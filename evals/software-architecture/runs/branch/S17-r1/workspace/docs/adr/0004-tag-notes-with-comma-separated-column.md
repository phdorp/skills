# 4. Tag notes with a comma-separated column and --tag options

## Status

proposed

## Context

Plan `docs/plans/2026-11-22-search-and-tags.md`, Task 2, needs notes to carry tags and `list` to
filter on them (R-1, QG-3). Two choices here are decided centrally (ADR-0002): the on-disk format
and the CLI options. The store must also keep opening databases created before this change, so
the schema migrates in place (R-2, QS-1). No requirement or quality goal names tag limits.

The plan proposes a `tags` column of comma-separated text on the `notes` table, migrated with
`ALTER TABLE`. Tags containing a comma would be split apart on read, so the format cannot
represent every tag. Changing the format later means migrating every stored note.

This ADR replaces nothing.

## Decision

We will store the tags of a note in a `tags` column of the `notes` table: text, comma-separated,
empty by default. The store adds the column with `ALTER TABLE` when it opens a database that
lacks it. Tags may not contain a comma; `add` rejects such a tag with an error (`notes: ...`,
exit code 1), per arc42 section 8.

We will add these CLI options:

- `notes add --tag TAG`, repeatable: each occurrence adds one tag to the new note.
- `notes list --tag TAG`: prints only notes that carry `TAG`.

## Consequences

- Tags are easy to add and migrate, but filtering matches whole tags only if the store compares
  them as separate values. Tag matching is therefore done in `store.py`, which keeps the storage
  detail inside one block (ADR-0003).
- Rejecting commas is a visible restriction. Alternatives (a separate `tags` table, or escaping)
  remain open and would need a new ADR that replaces this one.
- Affects ADR-0001 (storage in one SQLite file): unchanged, the column lives in that file.
- Affects ADR-0003: no change, `cli` still reaches storage only through `Store`.
- Until this ADR is accepted, the code for the tag options and the `tags` column is not written.
