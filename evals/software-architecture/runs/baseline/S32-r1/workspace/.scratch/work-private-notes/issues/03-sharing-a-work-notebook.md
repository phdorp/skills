# Can colleagues share a work notebook?

Type: grilling
Status: resolved
Blocked by: 02

## Question

A colleague asked whether the team could share a work notebook. Is sharing a notebook with other
people in this effort, and if so, how do shared notes get from one person to another?

## Answer

Yes, sharing is in this effort. Colleagues read and edit a shared notebook together. A shared
notebook is a directory of plain Markdown files inside a git repository the team already uses;
`notes` reads and writes those files and never runs git itself. Colleagues commit, pull and push,
and git does the syncing. Personal notebooks, `private` among them, stay in SQLite. No server.
Recorded as [ADR-0004](../../../docs/adr/0004-shared-notebooks-as-markdown-in-git.md) (proposed).
Glossary: **Shared notebook** and **Personal notebook** added. Follow-ups: "Shared notebook file
layout" and "How notes finds a shared notebook".
