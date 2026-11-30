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
- [Can colleagues share a work notebook?](issues/03-sharing-a-work-notebook.md): yes; a shared
  notebook is a directory of Markdown files in the team's git repository, synced by git, never by
  `notes`. Personal notebooks stay in SQLite. ADR-0004 (proposed).

## Not yet specified

- Git merge conflicts in a shared notebook: what `notes` does with a file a merge left
  unreadable or half-resolved.
- Moving a note between a personal and a shared notebook, and whether that is in this effort.

## Out of scope

- Tags for cross-cutting topics: a separate effort, if ever.
