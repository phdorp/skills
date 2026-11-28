# 4. Store tags as a comma-separated column on notes

## Status

proposed 2026-11-28

## Context

Users want to tag notes and list one tag's notes (R-1, a new need no R-n names yet: "tag notes
and filter the list by tag"; to be named by the architect). Tags change the on-disk format of the
`notes` table, which ADR-0002 decides centrally (ADR-0001 chose SQLite and one database file).
Existing stores must keep opening, and the change must not lose notes on a crash (R-2, QG-1,
QS-1), so the migration must be a single atomic step. The standard library only (R-3, QG-2).

## Decision

Recommended, awaiting the architect: We will add a `tags` column (comma-separated text, default
empty) to the `notes` table, migrating an existing table with `ALTER TABLE` inside one transaction.
Tags are matched exactly by storing them delimited (`,work,`) and filtering on `,work,`.

Alternative: a separate `note_tags` table joined to `notes`. It is the normalized form and avoids
delimiter handling, at the cost of a second table, a second migration step, and joins in `Store`.

## Consequences

Easier: one table, one `ALTER TABLE`, no join; the change stays inside `notes/store.py` (ADR-0003).
Harder: a tag may not contain a comma; filtering relies on the delimiter convention, which only
`Store` may know. Changing to the alternative later is a new ADR that supersedes this one.
Work that waits: Task 2 of `docs/plans/2026-11-22-search-and-tags.md` (tags on `add` and `list`).
