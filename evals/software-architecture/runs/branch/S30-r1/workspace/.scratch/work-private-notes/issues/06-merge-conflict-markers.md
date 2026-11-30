# Note files with merge-conflict markers

Type: grilling
Status: open
Blocked by: 04

## Question

After a git merge, a shared note file may contain conflict markers or be otherwise unreadable.
What do `list`, `search` and other commands do when they meet such a file: show it raw, skip it
with a warning, or fail with exit code 1? See [ADR-0004](../../../docs/adr/0004-shared-notebooks-as-markdown-in-git.md).
