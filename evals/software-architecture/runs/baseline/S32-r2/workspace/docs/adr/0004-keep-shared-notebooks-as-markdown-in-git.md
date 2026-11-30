# 4. Keep shared notebooks as Markdown files in a git repository

## Status

proposed

## Context

Colleagues need to read and edit a shared work notebook (a new requirement, not yet on the R-list).
ADR-0001 stores all notes in one SQLite file on the user's machine, which cannot be shared, and
R-4 (sync) is deferred because it needs a server. The program may use only the Python standard
library (R-3, QG-2), and notes must survive crashes (R-2, QG-1, QS-1). This ADR replaces ADR-0001.

## Decision

We will keep local notebooks in one SQLite database file, by default `~/.notes.db`, as before.
We will keep each shared notebook as a directory of plain Markdown files, one note per file,
inside a git repository the team already uses. notes-cli reads and writes these files and never
runs `git`; people sync with git themselves. We will write each note file to a temporary file
and rename it into place. Both kinds of storage sit behind `Store` in `notes/store.py` (ADR-0003).

## Consequences

Teams share notes with no server and no new dependency. Shared notes can be read and fixed in a
text editor; local notes still cannot. Crash safety for shared notes depends on atomic rename
rather than SQLite transactions. Git merge conflicts become a new way for a shared note to break,
and notes-cli has to cope with files that git changed underneath it. QS-3 needs rewording, since
the store now has two kinds of storage. ADR-0001 becomes superseded by ADR-0004 when this ADR is
accepted. The Markdown file layout is an on-disk format under ADR-0002 and needs its own ADR.
