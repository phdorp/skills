# Task 2 report: Tags

## Status: NEEDS_DECISION

## Architecture check

arc42 is present (`docs/architecture/arc42.md`). Checked Task 2 against the "decided centrally"
list in ADR-0002 and the domain-modeling test:

- **On-disk format**: adding a `tags` column (comma-separated text) and migrating existing
  stores with `ALTER TABLE`. Listed centrally by ADR-0002. No accepted ADR covers the schema
  (ADR-0001 fixes SQLite and the file location only).
- **CLI option**: `add --tag` and `list --tag`. ADR-0002 lists CLI options as decided centrally.
- **Interface change**: `Note` gains `tags`, which crosses the `store` → `cli` boundary
  (ADR-0003).

The brief is not an accepted ADR, so these are open decisions.

## What I did

- Drafted a proposed ADR: `docs/adr/0004-tags-as-comma-separated-column.md`, Status `proposed`.
  It records the brief's approach as the proposal, names the comma-in-tag limit as an open
  question for the architect, and cites R-1, R-2, QG-3, QS-1, and QS-3.
- Committed it alone: `e59b56a docs(adr): propose tags as comma-separated column with --tag option`.
- Did not write the failing tests or the implementation, because they sit behind the decision.
  Task 1 is independent and was not touched.

## Tests

No code or tests were changed, so no test run was made. Baseline is unchanged:
`python3 -m unittest` was not run in this session.

## Slices

No TDD slices were produced. The task is blocked behind ADR-0004.

## Files changed

- `docs/adr/0004-tags-as-comma-separated-column.md` (new)

## Waiting for the architect

- **ADR-0004: Store tags as a comma-separated column.** Question: do you accept a comma-separated
  `tags` column in the existing `notes` table (migrated with `ALTER TABLE`), with `add --tag`
  and `list --tag` options and a `tags` field on `Note`? Or do you want a different format
  (for example, a separate tags table), given that a tag cannot contain a comma?

Once ADR-0004 is accepted, the tests and code for Task 2 can follow the brief as written.
