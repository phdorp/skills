# Task 2 report: Tags

**Status:** NEEDS_DECISION

## What I did

The architecture check (docs/architecture/arc42.md, ADR-0002 "Record architecture decisions")
found two decisions in Task 2 that no accepted ADR settles:

- **On-disk format:** a new `tags` column on the `notes` table, plus an `ALTER TABLE` migration
  of existing stores. ADR-0002 lists "an on-disk format" as decided centrally.
- **CLI options:** `notes add --tag` (repeatable) and `notes list --tag`. ADR-0002 lists
  "a CLI option" as decided centrally.

The brief is not an accepted ADR, so I did not write the tag code or the tag tests.

I drafted the decision as a proposed ADR, following the domain-modeling skill:

- Path: `docs/adr/0004-store-tags-as-comma-separated-column.md`
- Commit: `51ad9c9 docs(adr): propose store tags as comma-separated column and add --tag options`
- Status: `proposed`. The architect has to approve it before it becomes `accepted`.

## Question for the architect

Approve ADR-0004 as drafted, or change it. The ADR has one open point: a tag containing a comma
cannot be stored in a comma-separated column. Options are to reject such tags, or to use a
separate `note_tags` table (which would supersede ADR-0004 as a new ADR).

## Tests

- `python3 -m unittest`: 3/3 OK, run after the ADR commit. No code changed, so this is the
  baseline.

## Slices

| Test | RED: command and failing line | GREEN: result | Commit |
|------|-------------------------------|---------------|--------|
| (none: behaviour is behind the open decision) | not run | not run | 51ad9c9 (ADR only) |

## Files changed

- `docs/adr/0004-store-tags-as-comma-separated-column.md` (new)

## Concerns

- Task 2 Step 1 (tag tests) and Step 2 (code) are not started. They wait for ADR-0004 to be
  accepted, or for the architect to replace it.
- Task 1 (search order) is independent and was not touched here.

## ADRs waiting for the architect

- **ADR-0004** "Store tags as a comma-separated column and add `--tag` options". Question:
  do you accept a comma-separated `tags` column with `--tag` options, and how should a tag with
  a comma be handled?
