# Can colleagues share a work notebook?

Type: grilling
Status: resolved
Blocked by: 02

## Question

A colleague asked whether the team could share a work notebook. Is sharing a notebook with other
people in this effort, and if so, how do shared notes get from one person to another?

## Answer

Yes, sharing is in this effort: colleagues read and edit a **shared notebook**.

- A shared notebook is a directory of plain Markdown files, one note per file, inside a git
  repository the team already uses. Private notebooks stay in SQLite. No server.
- notes-cli only reads and writes the files. The user runs git (commit, pull, push) themselves;
  notes-cli never calls `git`, so R-3 (standard library only) holds.
- Colleagues may edit a note's file directly in their editor; notes-cli always reads what is in
  the files. Whether notes-cli also gets an `edit` command is left open.
- Notes in a shared notebook get ids that cannot collide across colleagues' checkouts; a note's
  file is named after its id.
- Merge conflicts are resolved by the user in git. Until then notes-cli shows the file as it is,
  conflict markers included, and does not fail.

Recorded as [ADR-0004 Keep shared notebooks as Markdown files in a git repository](../../../docs/adr/0004-shared-notebooks-as-markdown-in-git.md)
(proposed; replaces part of ADR-0001). Sharing between people is a new requirement the R-list
does not cover: the architect adds it with `/add-requirements`. Glossary: **Shared notebook**
added.
