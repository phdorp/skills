# 4. Keep shared notebooks as Markdown files in a git repository

## Status

proposed

## Context

Colleagues must be able to read and edit a shared notebook together. This requirement is not yet
in the R-list. There must be no server: syncing between a user's own devices (R-4) is deferred
for exactly that reason. ADR-0001 keeps all notes in one SQLite database file, which colleagues
cannot share or merge. Notes must survive crashes (QG-1, QS-1), the program may use only the
Python standard library (QG-2, QS-2), and swapping a storage engine must change only
`notes/store.py` (QG-3, QS-3).

## Decision

We will keep each shared notebook as a directory of plain Markdown files inside a git repository
the team already uses. `notes` reads and writes those files and never runs git; colleagues
commit, pull and push themselves. Personal notebooks stay in SQLite as ADR-0001 decides.

## Consequences

Teams share notes with a tool they already have, and `notes` gains no dependency. ADR-0001 now
covers personal notebooks only. `store` remains the only block that touches storage, now for
both the database file and the Markdown directory (ADR-0003), so QS-3 still holds. Writing a
Markdown file must be atomic to keep QS-1; SQLite transactions no longer cover every note. Merge
conflicts are resolved by people in git, and `notes` must report a file it cannot read rather
than fail silently. The file layout is an on-disk format, decided centrally (ADR-0002), so it
needs its own ADR before shared notebooks are built.
