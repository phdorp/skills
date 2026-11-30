# Can colleagues share a work notebook?

Type: grilling
Status: resolved
Blocked by: 02

## Question

A colleague asked whether the team could share a work notebook. Is sharing a notebook with other
people in this effort, and if so, how do shared notes get from one person to another?

## Answer

Sharing is in this effort: colleagues read and edit a shared notebook. A shared notebook is a
directory of plain Markdown files inside a git repository the team already uses. notes-cli reads
and writes those files; users run git themselves to sync. Notebooks that are not shared stay in
the SQLite database. No server. Recorded in ADR-0004. Glossary: **Shared notebook** added. New
requirement surfaced: sharing a notebook with colleagues (see map).
