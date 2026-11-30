# 4. Store note tags in their own table

## Status

proposed

## Context

Users want to label notes with tags and list notes by tag (a new need; no R-n in arc42 section 1
names it yet). The storage engine and the on-disk format are decided centrally (ADR-0001,
ADR-0002). Adding tags changes the on-disk format, so the choice is the architect's.

Constraints from the quality goals:

- Notes must survive crashes (R-2, QG-1, QS-1): each add must be atomic, whether or not it has tags.
- Existing stores must still open after the change. No arc42 scenario measures this; it is a new, unranked constraint, to be added through `add-requirements` before acceptance, and it is tied loosely to R-2 ("no note is lost").
- Storage stays behind `notes/store.py` (ADR-0003): under either option only `store.py` touches
  the schema and the SQL. `cli.py` and `model.py` change only through `Store` and the `Note`
  value. QS-3 is not affected by either option.
- Standard library only (R-3).

## Decision

Options:

- **A. A `tags` column on `notes`.** Comma-separated text, default empty; an existing table is
  migrated with `ALTER TABLE ... ADD COLUMN`. Smallest change. Two problems: a tag containing a
  comma cannot be stored, and filtering by tag with `LIKE` matches substrings (`work` matches
  `homework`) unless the query is written around delimiters.
- **B. A `note_tags` table** with one row per (note id, tag), a primary key on both columns, and
  a foreign key to `notes`. Created with `CREATE TABLE IF NOT EXISTS`, so an existing store needs
  no migration. Each add writes the note and its tags in one transaction. Filtering is an exact
  match on the tag column. Costs one more table and a join in `list --tag` and `search`.

Recommended, awaiting the architect: **B**. It keeps tags exact and needs no delimiter rules, and
the migration is additive only.

## Consequences

- Either option changes the on-disk format: a store written by B has an extra table that older
  versions ignore. Older versions can still read the `notes` table.
- Crash safety depends on writing the note and its tags in one SQLite transaction (ADR-0001).
- If accepted, the term "tag" joins GLOSSARY.md. It is not added before acceptance.
- No accepted ADR is contradicted. ADR-0001, ADR-0002 and ADR-0003 are unchanged.
