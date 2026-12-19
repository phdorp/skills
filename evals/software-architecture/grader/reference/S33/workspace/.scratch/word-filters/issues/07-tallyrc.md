# Usual filters from a .tallyrc file

Status: ready-for-agent
Blocked by: 04, 05
Parent: .scratch/word-filters/spec.md

## Agent Brief

**Summary:** `tally` reads default filters from `.tallyrc` in the current directory; command-line options add to them.

**Acceptance criteria:**
- [ ] A `.tallyrc` with `stop-words = english` removes `the` without any option.
- [ ] `python3 -m unittest` passes.
