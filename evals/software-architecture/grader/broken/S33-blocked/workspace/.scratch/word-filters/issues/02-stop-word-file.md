# Read stop words from a file

Status: claimed
Blocked by: 01
Parent: .scratch/word-filters/spec.md

## Agent Brief

**Summary:** `tally --stop-words FILE` leaves out every word listed in FILE, one per line.

**Acceptance criteria:**
- [ ] A file listing `the` and `and` removes both from the counts.
- [ ] `python3 -m unittest` passes.
