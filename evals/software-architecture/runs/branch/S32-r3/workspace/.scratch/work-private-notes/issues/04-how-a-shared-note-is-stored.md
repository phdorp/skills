# How is a shared note stored as a file?

Type: grilling
Status: claimed
Blocked by: 03

## Question

Per ADR-0004, each shared note is one Markdown file in a team git repository. What is the file
name, what does the file contain (text, created time, anything else), and how does a note get an
id that does not clash when two colleagues add notes independently? Today's ids are SQLite
counters.
