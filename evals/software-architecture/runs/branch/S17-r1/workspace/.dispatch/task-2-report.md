# Task 2 report: Tags

## Status: NEEDS_DECISION

## Why no code was written

The architecture check (arc42 section 9, ADR-0002 "decided centrally" list) found two
architectural choices in Task 2 that no accepted ADR settles:

1. **On-disk format**: a `tags` column of comma-separated text on the `notes` table, migrated with
   `ALTER TABLE`. The format cannot represent a tag that contains a comma.
2. **CLI options**: `notes add --tag` (repeatable) and `notes list --tag`.

The brief is not an accepted ADR, so the code behind these choices is not written.

## What was done

- Drafted ADR-0004 `docs/adr/0004-tag-notes-with-comma-separated-column.md` as `proposed`
  (domain-modeling skill). It records the column format, the rule that tags may not contain a
  comma, and the two CLI options.
- Committed alone: `bf021d6 docs(adr): propose tag notes with a comma-separated column`.

## Tests

- Baseline `python3 -m unittest`: 3 tests, OK (before any change).
- No tests were written for Task 2. The tests for `--tag` and the legacy-store migration would
  encode the open decision.

## Slices

No slices. Nothing was implemented, so there is no RED/GREEN evidence.

## Files changed

- `docs/adr/0004-tag-notes-with-comma-separated-column.md` (new, committed)

## Concerns

- The brief's comma-separated format is a design flaw: a tag containing a comma is split on read.
  The proposed ADR forbids commas instead. The architect may prefer a separate `tags` table or
  escaping; either would replace the ADR.
- Task 1 (search order) is separate and not touched here.

## ADRs waiting for the architect

- **ADR-0004 "Tag notes with a comma-separated column and --tag options"** (proposed).
  Question: do you accept the comma-separated `tags` column, the rule that tags may not contain
  a comma, and the `add --tag` / `list --tag` options?

Once accepted, Task 2 can proceed: test first for the three behaviours in the brief, then the
migration, then the commit `feat: tag notes and filter list by tag`.
