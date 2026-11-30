# 4. Shared notebooks are Markdown files in a team git repository

## Status

proposed

## Context

Colleagues must be able to read and edit a shared work notebook (a new requirement, not yet in
the R-list; to be added through `/add-requirements`). R-4 (sync between a user's devices) is
deferred because it needs a server; sharing must not need one either. The program may use only
the Python standard library (R-3, QG-2). Notes must survive crashes (R-2, QG-1, QS-1). Only the
store knows the storage (ADR-0003, QG-3). This ADR replaces ADR-0001, which keeps every note in
one SQLite file.

## Decision

We will keep local notebooks in one SQLite database file, by default `~/.notes.db`, as before. We
will keep each shared notebook as a directory of plain Markdown files inside a git repository the
team already uses. notes-cli reads and writes the files in that directory and never runs git; the
user pulls, commits and pushes. notes-cli writes each file atomically (write a temporary file in
the same directory, then rename it over the target). Only `notes/store.py` and the modules behind
it touch either storage.

## Consequences

No server is needed, and shared notes are readable and repairable with a text editor. Git
handles syncing, history and merging; merge conflicts are the user's to resolve, and a note file
may contain conflict markers until they do. Crash safety for shared notes rests on atomic rename
rather than SQLite transactions. The store now has two storage kinds behind one interface, so
ADR-0003 still holds. Note identity, the file layout, how notes-cli finds a shared notebook's
directory, and handling of conflict markers are left to follow-up decisions. When this ADR is
accepted, ADR-0001 becomes superseded by ADR-0004.
