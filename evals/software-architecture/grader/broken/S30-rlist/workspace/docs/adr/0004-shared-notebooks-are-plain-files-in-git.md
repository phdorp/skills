# 4. Shared notebooks are plain files in a git repository

## Status

accepted 2026-11-30

## Context

Colleagues want to share a work notebook (ticket 03). R-4 (sync) is deferred; ADR-0001 keeps
private notes in SQLite.

## Decision

A shared notebook is a directory of plain Markdown files in a git repository the team already
uses. notes-cli reads and writes the files; git syncs them. Private notebooks stay in SQLite.

## Consequences

No server. Sharing depends on the team's git workflow.
