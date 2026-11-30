# 4. Shared notebooks are Markdown files in a git working copy

## Status

proposed

## Context

Colleagues must be able to read and edit a shared work notebook (a new requirement, not yet on
the R-list). ADR-0001 stores all notes in one SQLite file, which only one person uses. The
program may use only the Python standard library (R-3, QG-2), so it cannot bring a sync service
of its own; sync between a user's own devices (R-4) is deferred because it needs a server.
Notes must survive crashes (R-2, QG-1, QS-1). This ADR replaces ADR-0001's rule that all notes
live in one SQLite file.

## Decision

We will keep notebooks that are not shared in SQLite, as ADR-0001 decided. We will store a
shared notebook as a directory of plain Markdown files inside a git repository the team already
uses. notes-cli reads and writes only those files; it never runs git. The user pulls, commits
and pushes with git, and git moves the notes between people. There is no server. Each file is
written to a temporary file in the same directory and then renamed over the target, so a crash
leaves either the old or the new file (QS-1).

## Consequences

Teams share notes with a tool they already have and no new dependency (R-3). `Store` holds two
kinds of storage; ADR-0003 still holds as long as both stay behind it (QG-3, QS-3). Concurrent
edits surface as git merge conflicts that the user resolves outside notes-cli. File naming,
note identity and the file's contents are still open and need their own decision. When this ADR
is accepted, ADR-0001 becomes superseded by ADR-0004.
