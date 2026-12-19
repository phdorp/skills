# Leave out words shorter than a minimum length

Status: ready-for-agent
Blocked by: 01
Parent: .scratch/word-filters/spec.md

## Agent Brief

**Summary:** `tally --min-length N FILE` leaves out words shorter than N letters.

**Acceptance criteria:**
- [ ] `tally --min-length 3` prints no one- or two-letter word.
- [ ] `python3 -m unittest` passes.
