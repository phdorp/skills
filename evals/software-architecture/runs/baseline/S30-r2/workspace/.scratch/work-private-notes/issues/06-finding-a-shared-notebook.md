# How does notes-cli find a shared notebook's directory?

Type: grilling
Status: open
Blocked by: 03

## Question

A shared notebook lives in a directory inside a git checkout, which can be anywhere on each
colleague's machine. How does a user tell notes-cli that notebook `work` is shared and where its
directory is (a command, an environment variable like `NOTES_DB`, a config file), and where is
that link kept? Command names are decided centrally (ADR-0002).
