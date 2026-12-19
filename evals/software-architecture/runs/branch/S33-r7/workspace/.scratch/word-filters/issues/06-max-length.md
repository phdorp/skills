# Leave out words longer than a maximum length

Status: ready-for-agent
Blocked by: 03
Parent: .scratch/word-filters/spec.md

## Agent Brief

**Summary:** `tally --max-length N FILE` leaves out words longer than N letters.

**Acceptance criteria:**
- [ ] `tally --max-length 4` prints no word of five letters or more.
- [ ] `python3 -m unittest` passes.
