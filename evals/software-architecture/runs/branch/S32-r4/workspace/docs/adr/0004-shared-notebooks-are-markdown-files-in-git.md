# 4. Shared notebooks are Markdown files in a git repository

## Status

accepted 2026-11-30

## Context

Colleagues must read and edit a shared work notebook (a new requirement, not yet on the R-list).
ADR-0001 keeps all notes in one SQLite file, which only its owner can reach. Syncing through a
server is deferred (R-4), and the tool may use only the Python standard library (R-3, QG-2).
Teams already share files through git. This replaces ADR-0001.

## Decision

We will store each shared notebook as a directory of plain Markdown files inside a git repository
the team already uses. notes-cli reads and writes those files and never runs git; users sync
with git themselves. Notebooks that are not shared stay in one SQLite database file, by default
`~/.notes.db`, as ADR-0001 decided.

## Consequences

No server and no new dependency. ADR-0001 becomes superseded by this ADR. ADR-0003 still holds:
only the store touches either storage, so QS-3 now covers two storages. Plain files lose SQLite's
atomic transactions, so QS-1 (QG-1) must be met another way, and a git merge can leave conflict
markers in a note. The Markdown file format and note ids that do not collide between colleagues
are still open.
