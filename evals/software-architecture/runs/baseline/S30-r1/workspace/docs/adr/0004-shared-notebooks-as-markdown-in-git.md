# 4. Keep shared notebooks as Markdown files in a git repository

## Status

proposed

## Context

Colleagues must be able to read and edit a shared work notebook (a new requirement, not yet on
the R-list; to be added through `/add-requirements`). R-4 (sync between a user's devices) stays
deferred because it needs a server; sharing must not. The program may use only the Python
standard library (R-3, QG-2). ADR-0001 stores all notes in one SQLite file, which cannot be
merged by git; this ADR replaces ADR-0001 for shared notebooks only.

## Decision

We will keep each shared notebook as a directory of plain Markdown files, one note per file,
inside a git repository the team already uses. notes-cli reads and writes those files; the user
runs git to sync them, and notes-cli never invokes `git`. Notes in a shared notebook get ids that
cannot collide across checkouts, and each file is named after its note's id. Private notebooks
stay in SQLite as ADR-0001 decides.

## Consequences

Teams share notes without a server, and notes can be read, edited and reviewed with ordinary
tools. Crash safety for shared notes no longer comes from SQLite transactions: file writes must
be made atomic by `store` itself (QG-1, QS-1). `store` keeps two storage kinds behind one
interface; ADR-0003 still holds, and swapping either engine still touches only `store` (QG-3,
QS-3). The note id is no longer one sequential integer, which changes the `Note` value. Merge
conflicts surface as conflict markers in note files that notes-cli must tolerate. ADR-0001's
"all notes in one SQLite database file" no longer holds once this is accepted.
