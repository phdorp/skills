# Can colleagues share a work notebook?

Type: grilling
Status: resolved
Blocked by: 02

## Question

A colleague asked whether the team could share a work notebook. Is sharing a notebook with other
people in this effort, and if so, how do shared notes get from one person to another?

## Answer

Yes, sharing is in this effort: colleagues read and edit a **shared notebook**. A shared notebook
is a directory of plain Markdown files inside a git repository the team already uses. notes-cli
reads and writes the files and never runs git; the user pulls, commits and pushes, and git moves
the notes between people. No server. Notebooks that are not shared stay in SQLite. Files are
written with temp-file-and-rename so a crash leaves the old or the new file (QS-1).

- ADR: [ADR-0004 Shared notebooks are Markdown files in a git working copy](../../../docs/adr/0004-shared-notebooks-are-markdown-files-in-git.md),
  **proposed**. It replaces ADR-0001's "all notes in one SQLite file" and waits for the
  architect's approval of its text.
- Glossary: **Shared notebook** added.
- Quality goals touched: QG-1 (crash safety of file writes), QG-2 (no git dependency in
  notes-cli), QG-3 (both kinds of storage behind `Store`).
- New requirement surfaced: colleagues share notes in a shared notebook.
- Follow-up tickets: 04–07.
