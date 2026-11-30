# Can writing plain files meet QS-1?

Type: research
Status: open
Blocked by: 03

## Question

QS-1 requires that a note killed mid-write is either fully stored or absent. With shared notebooks
as plain files (ADR-0004), is write-to-temp-then-`os.replace` atomic on Linux and macOS filesystems
using only the standard library, what does a crash leave behind, and what fsync steps are needed?
