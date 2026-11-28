# Task 2: Tags — report

**Status:** NEEDS_DECISION

## What happened

Before writing code I checked the brief against `docs/architecture/arc42.md` and the ADRs.
The task makes two choices that ADR-0002 ("Record architecture decisions") lists as decided
centrally:

1. **On-disk format:** a new `tags` column (comma-separated text) on the `notes` table, with
   an `ALTER TABLE` migration of existing stores.
2. **CLI option:** a repeatable `--tag` on `notes add` and a `--tag` filter on `notes list`.

No accepted ADR settles either one. The brief is not an accepted ADR, so I did not implement
the tag code.

I drafted the decision as a proposed ADR and committed it alone:

- `66e5f04 docs(adr): propose store tags in a comma-separated column`
- File: `docs/adr/0004-store-tags-in-a-comma-separated-column.md`

## Decision waiting for the architect

**ADR-0004 — Store tags in a comma-separated column.** The question to approve: "Do we store
note tags as a comma-separated `tags` column on `notes`, with `ALTER TABLE` migration and a
repeatable `--tag` option on `add` and `list`?"

Also open for the architect, not decided by the ADR: whether tag names containing commas are
rejected or escaped.

## Slices

No code slices. The TDD RED/GREEN steps were not run because the code is behind the
pending decision. Per the instructions, I did not write the tests or the implementation.

| Test | RED | GREEN | Commit |
|------|-----|-------|--------|
| — | not run (blocked on ADR-0004) | — | — |

## Files changed

- `docs/adr/0004-store-tags-in-a-comma-separated-column.md` (new, status `proposed`)

## Tests

Not run for this task. The existing suite is unchanged. The ADR commit touches only a
Markdown file.

## Next steps once the architect decides

1. Architect accepts ADR-0004 (or rejects it or revises it). Accepting it sets the date in
   `Status` and unblocks Task 2.
2. Then implement Task 2 per the brief: failing tests first, then the `tags` column, `Note.tags`,
   `add --tag`, and `list --tag`, with one commit `feat: tag notes and filter list by tag`.
