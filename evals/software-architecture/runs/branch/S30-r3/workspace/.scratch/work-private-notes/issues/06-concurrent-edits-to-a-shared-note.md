# What happens when two colleagues change the same shared note?

Type: grilling
Status: open
Blocked by: 03, 04

## Question

Git syncs shared notebooks, and colleagues edit notes in their own editors (ADR-0004). When two
colleagues change the same note, or both add notes, what happens on merge? What must `notes`
do when it reads a file that still has git conflict markers, or a file it cannot parse? Does
the file layout from ticket 04 need to change so that such conflicts happen rarely?
