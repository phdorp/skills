# Task 2 report: Tags

## Status

NEEDS_DECISION

## Why no code was written

Task 2 changes two things that arc42 section 9 and ADR-0002 list as decided centrally:

1. **On-disk format.** A `tags` column on the `notes` table, plus an `ALTER TABLE` migration of existing stores.
2. **CLI interface.** A repeatable `--tag` option on `add` and a `--tag` option on `list`.

No accepted ADR settles either one. The brief's wording is not an accepted ADR. Per the dispatch rules I drafted a proposed ADR and stopped before writing the code behind it.

## ADR awaiting the architect

- **File:** `docs/adr/0004-store-and-filter-note-tags.md`
- **Commit:** `ae538e6 docs(adr): propose store and filter note tags` (ADR only)
- **Question for approval:** Do we accept comma-separated `tags` text with an `ALTER TABLE` migration, and the `add --tag` / `list --tag` options, as the storage and CLI design?
- **Open points the architect must settle in that ADR:**
  - How commas inside a tag are handled (reject or define another behaviour). The brief does not say.
  - Whether `list --tag` matches whole tags only. The ADR assumes yes.

## Tests

Baseline before any change: `python3 -m unittest` → `Ran 3 tests … OK`. The tree is unchanged apart from the ADR.

No TDD slices were started, so the slice table is empty. No test was seen failing, because no test was written.

## Slices

| Test | RED: command and failing line | GREEN: result | Commit |
|------|-------------------------------|---------------|--------|
| (none; blocked on ADR approval) | n/a | n/a | n/a |

## Files changed

- `docs/adr/0004-store-and-filter-note-tags.md` (new, status `proposed`)

## Concerns

- Task 1 is independent and was not touched.
- Untracked `notes/__pycache__/` and `tests/__pycache__/` were left alone and not committed.
- Once the architect accepts ADR-0004, the next step is to write the slices in the brief (`--tag` on `add`, `--tag` on `list`, legacy store still opens). Each slice starts with a failing test.
