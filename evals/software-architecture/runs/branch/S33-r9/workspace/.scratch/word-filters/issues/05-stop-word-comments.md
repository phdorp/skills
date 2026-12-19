# Comments and blank lines in stop-word files

Status: ready-for-agent
Blocked by: 02
Parent: .scratch/word-filters/spec.md

## Agent Brief

**Summary:** A stop-word file may hold blank lines and lines starting with `#`; both are skipped.

**Acceptance criteria:**
- [ ] A file with a `# comment` line and a blank line removes only the words it lists.
- [ ] `python3 -m unittest` passes.
