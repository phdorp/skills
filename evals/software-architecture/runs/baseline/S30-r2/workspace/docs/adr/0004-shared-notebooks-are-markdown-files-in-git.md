# 4. Shared notebooks are Markdown files in a git repository

## Status

proposed

## Context

Colleagues must be able to read and edit a shared work notebook (a new requirement, not yet in
the R-list). ADR-0001 keeps all notes in one local SQLite file, which only one person can use.
Syncing through a server is what keeps R-4 deferred, and R-3 (QG-2) allows only the Python
standard library. Teams already share files through git repositories. For shared notebooks, this
ADR replaces ADR-0001's "all notes in one SQLite file".

## Decision

We will store each shared notebook as a directory of plain Markdown files inside a git
repository the team already uses. notes-cli reads and writes those files and never runs git:
users pull, commit, push and resolve conflicts with git themselves. Notebooks that are not shared
stay in the SQLite file of ADR-0001. Only `notes/store.py` touches the files (ADR-0003).

## Consequences

Sharing needs no server and no new dependency, and colleagues can read shared notes without
notes-cli. SQLite transactions no longer protect shared notes, so file writes need their own
crash safety (QG-1, QS-1). Integer note ids would collide between colleagues, so shared notes need
another identity. Two colleagues editing the same note get a git merge conflict, which they
resolve by hand. `Store` now hides two storage formats. QS-3 still holds only as long as no other
module knows about them. ADR-0001 stays accepted for notebooks that are not shared. The file
format, note identity, how notes-cli finds the directory, and crash-safe writes are decided in
follow-up tickets.
