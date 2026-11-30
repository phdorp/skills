# What does notes do with a conflicted note file?

Type: grilling
Status: open
Blocked by: 03

## Question

Colleagues sync a shared notebook with git themselves (ADR-0004). When a merge leaves a note
file with conflict markers or half-merged content, what do `list`, `search` and edits do with
it: show it, skip it with a warning, or refuse to run?
