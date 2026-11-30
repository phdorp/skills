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
  notebook is a directory of Markdown files in a team git repo; notes-cli never runs git; other
  notebooks stay in SQLite. ADR-0004 proposed.
- [How can a note file be written so a crash never leaves it half-written?](issues/07-crash-safe-file-writes.md):
  temp file in the same directory, fsync, `os.replace`, fsync the directory; ignore leftover
  `*.notes-tmp` files in git; macOS power-loss durability needs `F_FULLFSYNC`.

## Not yet specified

- The notebook command surface: how a user picks the notebook on `add`, `list` and `search`, and
  whether `list` spans notebooks. Waits on how shared notebooks are found.
- Moving a note between notebooks, especially from a non-shared notebook into a shared one.
- How notes-cli reads a shared note file that holds unresolved git conflict markers. Waits on the
  file format.

## Out of scope

- Tags for cross-cutting topics: a separate effort, if ever.
