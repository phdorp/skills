# 4. Shared notebooks are Markdown files in a git repository

## Status

accepted 2026-11-30

## Context

Colleagues must read and edit a shared work notebook. No requirement covers this yet; it is
listed for `/add-requirements`. ADR-0001 keeps all notes in one SQLite file, which cannot be
shared safely: SQLite locking over network filesystems is unreliable (QG-1), and a sync server
is what deferred R-4. Teams already share files through git. Only the Python standard library
may be used (R-3, QG-2), and git is not assumed to be installed.

## Decision

We will store each shared notebook as a directory of plain Markdown files, one file per note,
inside a git repository the team already uses. notes-cli reads and writes these files and never
runs git; colleagues pull, push and resolve conflicts themselves. Private notebooks stay in
SQLite (ADR-0001). Only `notes/store.py` touches either storage (ADR-0003).

## Consequences

Sharing needs no server and no new dependency. One file per note lets concurrent adds merge
without conflict; concurrent edits of the same note can still conflict, and a conflicted file
must not break reading the rest of the notebook. Plain file writes lack SQLite's atomic
transactions, so `store` must write each note to a temporary file and rename it to meet QS-1.
ADR-0001 now covers private notebooks only. The note file format, note ids that do not clash
between colleagues, and the CLI commands for shared notebooks (ADR-0002) are open decisions.
