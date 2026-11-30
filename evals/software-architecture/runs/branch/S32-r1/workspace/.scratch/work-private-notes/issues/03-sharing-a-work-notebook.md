# Can colleagues share a work notebook?

Type: grilling
Status: resolved
Blocked by: 02

## Question

A colleague asked whether the team could share a work notebook. Is sharing a notebook with other
people in this effort, and if so, how do shared notes get from one person to another?

## Answer

Yes, sharing is in this effort: colleagues read and edit a shared work notebook.

- A **shared notebook** is a directory of plain Markdown files inside a git repository the team
  already uses. notes-cli reads and writes the files; each colleague syncs with git themselves
  (`git pull` / `git push`). notes-cli never calls git, and there is no server.
- Private notebooks stay in SQLite.
- Colleagues edit shared notes by opening the Markdown files in their own editor; this effort
  adds no `edit` command, and notes-cli must cope with hand-edited files.
- The storage change is recorded as ADR-0004 (replaces ADR-0001).
- Follow-ups graduated to tickets: the file layout and note ids of a shared notebook, how a
  notebook is registered as shared, and crash-safe writes to shared notes (QG-1).
- New requirement surfaced (not in the R-list): colleagues share a notebook, reading and editing
  it. For the architect to add with `/add-requirements`.

Glossary: **Shared notebook** and **Private notebook** added.
