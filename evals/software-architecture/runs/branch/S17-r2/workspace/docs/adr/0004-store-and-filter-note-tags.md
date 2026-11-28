# 4. Store and filter note tags

## Status

proposed

## Context

Users add and list notes from the command line (R-1). A user who keeps notes for years (R-2)
needs to group them, and `list` must be able to show one group. The tag feature changes the
on-disk format of the store (ADR-0001) and adds CLI options, both of which ADR-0002 decides
centrally. Existing stores must keep opening and keep their notes, so the migration must not
lose data (R-2, QS-1). The change stays inside `store` and `cli` as ADR-0003 requires (QG-3, QS-3).

## Decision

We will add a `tags` column to the `notes` table: text, comma-separated, default empty string.
We will migrate an existing `notes` table with `ALTER TABLE notes ADD COLUMN tags`.
We will give `add` a repeatable `--tag` option, which stores the given tags on the new note.
We will give `list` a `--tag` option, which shows only the notes that carry that exact tag.

## Consequences

- Stores created before this change keep all their notes; existing notes have no tags.
- The format is comma-separated, so a tag cannot contain a comma. The store or CLI must reject
  or define handling for commas in tags; this ADR does not choose which.
- `list --tag work` must match the whole tag, not a substring, so `network` does not match
  `work`. The store, not the CLI, owns this matching (ADR-0003).
- `search` is unchanged; no other accepted ADR is affected.
- Tag names and the option spellings become part of the CLI interface and are hard to rename
  later.
