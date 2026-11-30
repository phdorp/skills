# Can colleagues share a work notebook?

Type: grilling
Status: resolved
Blocked by: 02

## Question

A colleague asked whether the team could share a work notebook. Is sharing a notebook with other
people in this effort, and if so, how do shared notes get from one person to another?

## Answer

Yes, sharing is in this effort. Colleagues can read and edit a shared work notebook. Route: a
**shared notebook** is a directory of plain Markdown files, one per note, inside a git
repository the team already uses. `notes` reads and writes the files and never runs git;
colleagues pull, commit and push themselves. They edit shared notes in their own editor, and no
`edit` command is added. Private notebooks stay in SQLite. No server.

- ADR: [0004 Private notebooks in SQLite, shared notebooks as Markdown files in a git working copy](../../../docs/adr/0004-shared-notebooks-as-markdown-in-git.md),
  `proposed`. It replaces ADR-0001 and waits for the architect to accept its text.
- Glossary: **Shared notebook** added.
- New requirement surfaced: colleagues read and edit a shared notebook (a new kind of user).
  It is listed on the map for `/add-requirements`.
- Follow-up tickets: 04, 05, 06.
