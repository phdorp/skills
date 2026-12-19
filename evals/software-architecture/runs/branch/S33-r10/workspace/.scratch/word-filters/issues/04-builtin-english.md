# Built-in English stop-word list

Status: ready-for-agent
Blocked by: 02
Parent: .scratch/word-filters/spec.md

## Agent Brief

**Summary:** `tally --stop-words english FILE` uses a stop-word list shipped with `tally`.

**Acceptance criteria:**
- [ ] `--stop-words english` removes `the`, `and` and `of`.
- [ ] `python3 -m unittest` passes.
