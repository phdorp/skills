# Can colleagues share a work notebook?

Type: grilling
Status: resolved
Blocked by: 02

## Question

A colleague asked whether the team could share a work notebook. Is sharing a notebook with other
people in this effort, and if so, how do shared notes get from one person to another?

## Answer

Yes, sharing is in this effort: colleagues read and edit a shared work notebook.

A **shared notebook** is a directory of plain Markdown files inside a git repository the team
already uses. `notes` reads and writes the files in that directory; colleagues run git
(pull, commit, push) themselves, and git carries notes from one person to another. `notes`
never calls git. Notebooks that are not shared stay in the SQLite store. No server.

Recorded in [ADR-0004 Shared notebooks are Markdown files in a git repository](../../../docs/adr/0004-shared-notebooks-are-markdown-files-in-git.md).
Glossary: **Shared notebook** added.

New requirement surfaced (for `/add-requirements`): colleagues read and edit a shared notebook.

Follow-up tickets: note files and ids in a shared notebook; conflicted note files after a git
merge; pointing `notes` at a shared notebook.
