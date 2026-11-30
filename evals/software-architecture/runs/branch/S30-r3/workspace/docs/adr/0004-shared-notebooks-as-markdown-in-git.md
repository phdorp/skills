# 4. Private notebooks in SQLite, shared notebooks as Markdown files in a git working copy

## Status

proposed

## Context

Colleagues must be able to read and edit a shared work notebook. That is a new requirement,
not yet on the R-list, and it waits for `/add-requirements`. This ADR replaces ADR-0001, which
keeps *all* notes in one SQLite file. Constraints: no server (R-4 device sync stays deferred),
standard library only and no install steps (R-3, QG-2), crash safety (R-2, QG-1, QS-1), and
storage known only to `store` (ADR-0003, QG-3, QS-3).

## Decision

We will keep private notebooks in the SQLite file from ADR-0001. We will store a shared notebook
as a directory of plain Markdown files, one file per note, inside a git repository the team
already uses. `notes` reads and writes those files and never runs git; colleagues pull, commit
and push themselves, so git does the syncing. Colleagues edit a shared note in their own
editor; this decision adds no `edit` command.

## Consequences

`store` gets a second backend behind the same `Store` interface, so ADR-0003 holds and `cli`
does not know where a notebook lives. Writing a note file must be atomic (write to a temporary
file, then rename) so QS-1 also holds for shared notebooks. Because no git is called from
Python, QG-2 is unaffected. Several things are still open, each as its own ticket on the
work/private-notes map: the file layout and note identity (integer ids collide between
colleagues), how `notes` locates a shared notebook, and what happens when git merges two edits
to the same note. Once this ADR is accepted, ADR-0001 becomes superseded by ADR-0004.
