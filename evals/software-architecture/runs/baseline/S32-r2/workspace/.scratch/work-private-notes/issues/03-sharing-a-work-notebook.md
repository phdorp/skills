# Can colleagues share a work notebook?

Type: grilling
Status: resolved
Blocked by: 02

## Question

A colleague asked whether the team could share a work notebook. Is sharing a notebook with other
people in this effort, and if so, how do shared notes get from one person to another?

## Answer

Yes, sharing is in this effort: colleagues read and edit a shared work notebook. No server.

- A **shared notebook** is a directory of plain Markdown files inside a git repository the team
  already uses. notes-cli reads and writes the files; git moves them between people.
- notes-cli never runs `git`; people commit, pull and push themselves (keeps R-3, QG-2).
- One note per file, so colleagues adding notes at the same time touch different files.
- Each note file is written to a temporary file and renamed into place, so QS-1's guarantee
  (fully stored or absent) holds for shared notebooks too (QG-1).
- **Local notebooks** (every notebook that is not shared) stay in SQLite. `private` remains only
  the default notebook's name.
- Both kinds sit behind `Store` in `notes/store.py`; ADR-0003 holds.

Recorded as ADR-0004 (proposed), which supersedes ADR-0001 once accepted.
New requirement, not yet on the R-list: "colleagues read and edit a shared notebook". The architect
runs `/add-requirements` with it.
Glossary: **Shared notebook** and **Local notebook** added.
