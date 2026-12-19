# Leave out words from an ignore list

Status: ready-for-agent
Parent: .scratch/word-filters/spec.md

## Agent Brief

**Summary:** `tally --ignore WORD[,WORD…] FILE` leaves the listed words out of the counts.

**Acceptance criteria:**
- [ ] `tally --ignore the,and` prints neither word.
- [ ] `python3 -m unittest` passes.
