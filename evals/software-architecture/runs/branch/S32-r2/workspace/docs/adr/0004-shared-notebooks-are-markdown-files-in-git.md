# 4. Shared notebooks are Markdown files in a git repository

## Status

accepted 2026-11-30

## Context

Colleagues must read and edit a shared work notebook (a new requirement, not yet in the
R-list). ADR-0001 stores all notes in one SQLite file, which cannot be shared between people
without a server; a server is what keeps R-4 deferred. The team already shares a git
repository. The program may use only the Python standard library (R-3, QG-2), and no note
may be lost in a crash (R-2, QG-1, QS-1). This ADR replaces ADR-0001.

## Decision

We will keep notebooks that are not shared in one SQLite database file, by default
`~/.notes.db`, as before. We will keep a shared notebook as a directory of plain Markdown
files inside a git repository chosen by the team. `notes` reads and writes those files only;
it never runs git. Colleagues pull, commit and push themselves, and git carries notes between
them.

## Consequences

Sharing needs no server and no new dependency, and shared notes can be read and repaired in a
text editor. `notes` now has two on-disk formats; both stay behind `notes/store.py`
(ADR-0003), so QS-3 still holds. SQLite transactions no longer cover every write: writes to a
shared notebook must be crash-safe on their own to keep QS-1. Concurrent edits can produce
git conflicts in note files, and SQLite's sequential note ids cannot be used across
colleagues; both are open follow-up decisions. ADR-0001 becomes superseded by this ADR.
