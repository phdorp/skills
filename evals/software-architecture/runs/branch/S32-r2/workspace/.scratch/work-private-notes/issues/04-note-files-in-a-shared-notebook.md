# How are notes stored as files in a shared notebook?

Type: grilling
Status: claimed
Blocked by: 03

## Question

A shared notebook is a directory of Markdown files in a git repository (ADR-0004). How is a
note laid out as a file (file name, what the file holds besides the text, such as the created
time), and how is a note's id chosen so that two colleagues adding notes at the same time never
collide? How is a write made crash-safe without a SQLite transaction (QS-1)?
