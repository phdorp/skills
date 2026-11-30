# Can colleagues share a work notebook?

Type: grilling
Status: resolved
Blocked by: 02

## Question

A colleague asked whether the team could share a work notebook. Is sharing a notebook with other
people in this effort, and if so, how do shared notes get from one person to another?

## Answer

Yes, sharing is in this effort: colleagues read and edit a shared work notebook. A **shared
notebook** is a directory of plain Markdown files inside a git repository the team already uses.
notes-cli reads and writes the files there and never runs git; the user pulls, commits and
pushes, and git does the syncing. There is no server. **Local notebooks** (including the default
`private`) stay in SQLite. notes-cli writes each shared note file atomically (temporary file, then
rename). Resolving git merge conflicts is the user's job.

Recorded: [ADR-0004 Shared notebooks are Markdown files in a team git repository](../../../docs/adr/0004-shared-notebooks-as-markdown-in-git.md)
(proposed, replaces ADR-0001 once accepted). Glossary: **Local notebook** and **Shared notebook**
added. New requirement surfaced: colleagues share a notebook (for `/add-requirements`).

Follow-up tickets: [Shared note files and note identity](04-shared-note-files-and-identity.md),
[How notes-cli finds a shared notebook](05-finding-a-shared-notebook.md),
[Note files with merge-conflict markers](06-merge-conflict-markers.md).
