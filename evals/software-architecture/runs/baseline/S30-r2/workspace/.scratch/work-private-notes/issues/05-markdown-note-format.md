# What does a shared note look like as a Markdown file?

Type: grilling
Status: open
Blocked by: 03, 04

## Question

What is the on-disk format of a shared notebook: one file per note or several, how files are
named, and where a note's id and creation time live in the file (for example front matter)? The
format must stay pleasant to read and to merge in git. It is an on-disk format, so it needs an ADR
(ADR-0002).
Crash-safe writes leave `*.notes-tmp` temp files (07), so the format also settles the
notebook's ignore rule.
