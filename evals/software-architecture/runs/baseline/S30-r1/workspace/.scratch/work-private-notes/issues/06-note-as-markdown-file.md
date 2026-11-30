# What does a note look like as a Markdown file, and what is its id?

Type: grilling
Status: open

## Question

What is the on-disk format of a note in a shared notebook: how are its id and creation time
stored alongside the text, and what does notes-cli do with a file a colleague wrote by hand or
one holding git conflict markers? What id scheme cannot collide across checkouts, and how do
those ids sit next to the integer ids of private notes in `Note` and in `list` output? On-disk
format is decided centrally (ADR-0002), so this needs a proposed ADR.
Also settle what else lives in a shared notebook's directory besides notes: the research in
[How can notes write a Markdown file so a crash never leaves a half-written note?](04-crash-safe-file-writes.md)
suggests a `.notes-tmp/` directory, holding a `.gitignore` of `*`, for temporary files.
