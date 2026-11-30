# 4. Shared notebooks are Markdown files in a git repository

## Status

accepted 2026-11-30

## Context

Colleagues want to share a work notebook (map "Separate work and private notes", ticket 03).
ADR-0001 keeps all notes in one SQLite file; R-4 (sync between a user's devices) is deferred
because it needs a server. R-3 allows only the standard library.

## Decision

A shared notebook is a directory of plain Markdown files inside a git repository the team
already uses. notes-cli reads and writes those files; the users run git. Private notebooks stay
in SQLite.

## Consequences

No server and no new dependency. `store` hides two storage formats (ADR-0003 still holds).
Crash safety for the Markdown files needs its own mechanism (QG-1).
