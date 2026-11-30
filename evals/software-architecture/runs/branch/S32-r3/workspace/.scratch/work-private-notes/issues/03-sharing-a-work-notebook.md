# Can colleagues share a work notebook?

Type: grilling
Status: resolved
Blocked by: 02

## Question

A colleague asked whether the team could share a work notebook. Is sharing a notebook with other
people in this effort, and if so, how do shared notes get from one person to another?

## Answer

Yes, sharing is in this effort. Colleagues read and edit a shared work notebook. A shared notebook
is a directory of plain Markdown files, one file per note, inside a git repository the team
already uses. notes-cli only reads and writes those files. Colleagues run git themselves (pull,
push, resolve conflicts), and notes-cli never calls git. Private notebooks stay in SQLite. There
is no server. Both kinds of notebook are reached through `Store` (ADR-0003). Recorded in
[ADR-0004](../../../docs/adr/0004-shared-notebooks-as-markdown-files-in-git.md). Glossary:
**Shared notebook** added. New requirement surfaced: colleagues read and edit a shared notebook.
Follow-ups ticketed: the note file format and ids, how to point notes-cli at a shared notebook,
and what editing a note means.
