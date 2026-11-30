# How is a note in a shared notebook named and identified?

Type: grilling
Status: open
Blocked by: 03

## Question

Today a note's id is a SQLite integer (1, 2, 3…), and two colleagues adding notes at the same
time would produce the same id. In a shared notebook (one Markdown file per note, per ADR-0004),
what is a note's id, how is its file named, and what does `notes list` show for it, so that
colleagues never collide without coordinating?
