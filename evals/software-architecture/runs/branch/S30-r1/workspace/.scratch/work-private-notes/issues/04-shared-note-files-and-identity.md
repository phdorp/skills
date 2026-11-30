# Shared note files and note identity

Type: grilling
Status: open
Blocked by: 03

## Question

How is a note in a shared notebook laid out as a Markdown file (file name, where the creation
time and id live), and how do notes get ids that do not collide when two colleagues add notes
independently? Today ids are SQLite row numbers, so both would create note 7. Does the same id
scheme apply to local notebooks? See [ADR-0004](../../../docs/adr/0004-shared-notebooks-as-markdown-in-git.md).
