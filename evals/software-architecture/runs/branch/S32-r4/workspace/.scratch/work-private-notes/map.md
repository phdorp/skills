# Map: separate work and private notes

Label: wayfinder:map

## Destination

A decision on how a user keeps work notes apart from private notes, and whether colleagues can
share work notes, clear enough that the work can be planned.

## Notes

Domain: the `notes` command-line tool. Consult `design-dialogue` and `domain-modeling` on
grilling tickets.

## Decisions so far

- [How do other note tools separate notes?](issues/01-how-other-tools-separate-notes.md):
  notebooks (one note, one notebook) are the common model; tags are used for cross-cutting
  topics, not for separation.
- [Notebooks or tags?](issues/02-notebooks-or-tags.md): notebooks. Every note belongs to exactly
  one notebook; `private` is the default notebook. Tags are out of this effort.
- [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md): yes. A shared
  notebook is a directory of Markdown files in the team's git repository; users run git
  themselves; unshared notebooks stay in SQLite; no server (ADR-0004).

## Not yet specified

- What notes-cli does when a git merge leaves conflict markers in a note file.
- Turning an existing notebook into a shared one (moving its notes out of SQLite).
- How `list` and `search` cover notebooks in both storages.

## New requirements

- Colleagues read and edit a shared notebook, synced through a git repository they already use;
  no server. (Surfaced by: [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md))

## Out of scope

- Tags for cross-cutting topics: a separate effort, if ever.
