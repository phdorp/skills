# Hand-edited and conflicted files in a shared notebook

Type: grilling
Status: open
Blocked by: 04

## Question

Shared notes are plain files colleagues can edit in any editor, and git may leave them with
merge-conflict markers. What does notes-cli do when a file in a shared notebook does not match
the layout decided in ticket 04, or contains conflict markers: show it, skip it with a warning,
or fail?
