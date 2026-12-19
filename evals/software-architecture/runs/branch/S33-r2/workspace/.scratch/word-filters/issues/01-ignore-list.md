# Ignore words given on the command line

Status: resolved
Parent: .scratch/word-filters/spec.md

## Agent Brief

**Summary:** `tally --ignore WORD FILE` leaves WORD out of the counts; `--ignore` can be given more than once.

**Acceptance criteria:**
- [ ] `tally --ignore the notes.txt` prints no `the` line.
- [ ] `python3 -m unittest` passes.
