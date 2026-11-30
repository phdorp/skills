# How does notes find a shared notebook's directory?

Type: grilling
Status: open
Blocked by: 03

## Question

Notes in a shared notebook live in a directory inside a team's git working copy (ADR-0004). How
does a user tell `notes` that a notebook is shared and where its directory is: an environment
variable like `NOTES_DB`, a record in the private SQLite store, a config file, or a command?
How does a user choose which notebook `add` writes to? If a new command or flag is needed, its
name is a central decision under ADR-0002.
