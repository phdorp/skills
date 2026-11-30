# Shared notebook file layout and note ids

Type: grilling
Status: open
Blocked by: 03

## Question

Inside a shared notebook's directory, how is a note laid out as a Markdown file (one file per
note? file name? where the creation time lives?), and how does a note get an id that cannot
collide between colleagues writing at the same time, given that private notes have SQLite
integer ids? This is the on-disk format, decided centrally (ADR-0002); builds on ADR-0004.
