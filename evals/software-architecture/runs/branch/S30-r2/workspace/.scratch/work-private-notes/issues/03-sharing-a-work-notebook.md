# Can colleagues share a work notebook?

Type: grilling
Status: resolved
Blocked by: 02

## Question

A colleague asked whether the team could share a work notebook. Is sharing a notebook with other
people in this effort, and if so, how do shared notes get from one person to another?

## Answer

Yes, sharing is in this effort: colleagues read and edit a shared notebook. A **shared notebook**
is a directory of plain Markdown files inside a git repository the team already uses. notes-cli
only reads and writes the files there; the user runs git (commit, pull, push) and git does the
syncing. notes-cli never calls git, so R-3 / QG-2 hold. Private notebooks stay in SQLite. No
server.

- Any notebook can be shared; "work" is just a name the user picks.
- Writes to a shared notebook are atomic (temp file, then rename), so QS-1 / QG-1 hold there too.
- `notes/store.py` stays the only module that touches storage, SQLite or Markdown (ADR-0003
  unchanged, QS-3 / QG-3 hold).
- Recorded as [ADR-0004](../../../docs/adr/0004-shared-notebooks-are-markdown-in-git.md)
  (proposed; replaces ADR-0001 once accepted). Glossary: **Shared notebook** added.
- New requirement surfaced: colleagues share a notebook (not covered by R-1 to R-5); listed on
  the map for `/add-requirements`.
- Follow-up tickets: 04 (file layout and note ids), 05 (how the CLI finds a shared notebook),
  06 (hand-edited and conflicted files).
