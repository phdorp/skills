# 4. Store note tags in a column of the notes table

## Status

proposed

## Context

Users want to label notes and list one label's notes (a new feature, not yet in R-1 in arc42
section 1; see the report). Tags change the on-disk format: the `notes` table gains a column,
and stores created before the change must migrate in place (QS-1: the store still opens; R-2:
no note is lost). ADR-0002 reserves the storage engine, the on-disk format, and CLI command
names for central decisions. ADR-0001 fixes SQLite but not the schema. Changing the CLI
(`add --tag`, `list --tag`) is in the same list. The change must stay inside `notes/store.py`
as ADR-0003 and QS-3 require.

Options the plan implies:

- **A. A `tags` column** holding comma-separated text, default empty, added with `ALTER TABLE`.
- **B. A separate `tags` table** (note id, tag), one row per tag, joined in `list`.

## Decision

Recommended, awaiting the architect: We will use option A. We will add a `tags TEXT NOT NULL
DEFAULT ''` column to `notes`, migrate an existing table with `ALTER TABLE`, and filter by tag
with a delimited match (`','||tags||',' LIKE '%,<tag>,%'`) so that `work` does not match
`workshop`.

## Consequences

- One column, one migration; the change stays in `notes/store.py`, with `cli` and `model`
  gaining only the tag field and flags.
- Tags containing commas are not possible; `add` must reject them (a decision the architect
  should confirm).
- Option B would give exact matching and no delimiter rules, at the cost of a second table and
  a join in `list`. Choosing B reopens Task 2 of the plan `2026-11-22-search-and-tags.md`.
- Once accepted, the term "tag" joins GLOSSARY.md.
