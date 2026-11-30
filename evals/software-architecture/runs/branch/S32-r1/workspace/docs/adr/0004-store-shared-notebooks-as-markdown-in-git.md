# 4. Store shared notebooks as Markdown files in a git repository

## Status

accepted 2026-11-30

## Context

Colleagues must read and edit a shared work notebook (a new requirement, not yet in the R-list).
ADR-0001 stores all notes in one SQLite database file, which a team cannot share without a server,
and a server is out (R-4 is deferred for that reason). The team already uses a git repository.
The program may use only the Python standard library (R-3, QG-2). Notes must survive crashes
(R-2, QG-1, QS-1). Contributors must be able to change storage in one module (QG-3, QS-3).
This ADR replaces ADR-0001.

## Decision

We will store each private notebook in the SQLite database file, by default `~/.notes.db`, as
ADR-0001 decided. We will store each shared notebook as a directory of plain Markdown files
inside a git repository the team already uses. notes-cli reads and writes those files; users
sync them with git themselves. notes-cli does not call git and adds no dependency.

## Consequences

Teams share notes without a server, and shared notes can be read, edited and repaired in a text
editor. Shared notes get no SQLite transactions: crash safety for them must come from how files
are written, still to be decided against QS-1. notes-cli must accept hand-edited files and notes
created by colleagues, so note ids can no longer be SQLite integers alone; the file layout and id
scheme need their own ADR. ADR-0003 still holds: `notes/store.py` stays the only module that
touches either the database or the notebook files, and it now has two backends. Merge conflicts
are resolved in git, outside notes-cli.
