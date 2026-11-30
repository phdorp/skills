# How are shared notes laid out as files, and how is a shared note identified?

Type: grilling
Status: open
Blocked by: 03

## Question

A shared notebook is a directory of Markdown files, one per note (ADR-0004). What is a note
file's name and content: where do the id and creation time live? How is a note identified when
today's integer ids would collide between colleagues adding notes at the same time? How do
`list` and `search` show ids from both kinds of notebook? This is the on-disk format, a central
decision under ADR-0002.
