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
  notebook is a directory of Markdown files in the team's git repository, synced by the user
  with git; private notebooks stay in SQLite; no server. ADR-0004 proposed.
- [How can notes write a Markdown file so a crash never leaves a half-written note?](issues/04-crash-safe-file-writes.md):
  temp file in the same directory, fsync, `os.replace`, fsync the directory; SIGKILL-safe with the
  standard library alone; macOS needs `F_FULLFSYNC` for power loss.

## Not yet specified

- Whether notes-cli gets an `edit` command, or editing a shared note stays in the user's own
  editor.
- Moving a note between notebooks (private to shared and back), and whether that is needed at
  all.
- How durable shared notes must be against power loss on macOS (`F_FULLFSYNC` is slow; git
  skips it by default), and whether that applies to private notes too.

## Out of scope

- Tags for cross-cutting topics: a separate effort, if ever.
