# 4. Shared notebooks are Markdown files in a git repository

## Status

proposed

## Context

Colleagues must read and edit a shared notebook (a new requirement, not yet in the R-list;
pending `/add-requirements`). ADR-0001, which this ADR replaces, stores all notes in one SQLite
file on the user's machine, so nothing reaches anyone else. A sync server is ruled out: R-4 was
deferred because it needs one. The tool must keep to the standard library (R-3, QG-2), keep
notes crash-safe (R-2, QG-1, QS-1) and keep storage behind one module (QG-3, QS-3, ADR-0003).

## Decision

We will keep private notebooks in one SQLite database file, by default `~/.notes.db`, as before.
We will keep each shared notebook as a directory of plain Markdown files inside a git repository
the team already uses. notes-cli reads and writes those files and never calls git; the user
commits, pulls and pushes. Writes to a shared notebook are atomic: write a temporary file, then
rename it. Only `notes/store.py` touches either kind of storage.

## Consequences

Colleagues share notes with a tool they already have, without a server, and can read or edit
notes in any editor. Merge conflicts are resolved in git, outside notes-cli. `Store` must handle
two kinds of storage. Note ids that are SQLite integers can collide between colleagues, so shared
notes need another id scheme; the file layout, how the CLI locates a shared notebook (command
names, ADR-0002) and handling of hand-edited or conflicted files are still open. When accepted,
ADR-0001 becomes superseded by ADR-0004; ADR-0003 is unchanged.
