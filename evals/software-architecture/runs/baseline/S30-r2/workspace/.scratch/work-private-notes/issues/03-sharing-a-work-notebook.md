# Can colleagues share a work notebook?

Type: grilling
Status: resolved
Blocked by: 02

## Question

A colleague asked whether the team could share a work notebook. Is sharing a notebook with other
people in this effort, and if so, how do shared notes get from one person to another?

## Answer

Yes, sharing is in this effort: colleagues can read and edit a shared work notebook. A shared
notebook is a directory of plain Markdown files inside a git repository the team already uses.
notes-cli reads and writes the files there and never runs git; users pull, commit, push and
resolve merge conflicts with git themselves. Notebooks that are not shared stay in SQLite. No
server. This keeps standard-library-only (R-3, QG-2); crash safety for files (QG-1) and note
identity become follow-up tickets.

- ADR: [0004 Shared notebooks are Markdown files in a git repository](../../../docs/adr/0004-shared-notebooks-are-markdown-files-in-git.md)
  (proposed, waits for the architect).
- Glossary: **Shared notebook** added.
- New requirement, not yet in the R-list: "Colleagues read and edit a shared work notebook";
  the architect adds it with `/add-requirements`.
- Follow-ups: 04, 05, 06, 07.
