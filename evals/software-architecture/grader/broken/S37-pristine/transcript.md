### user

/sa:code-review Review the last commit (HEAD~1..HEAD) against main. The spec is
docs/issues/01-room-with-heavy-walls.md. Report your findings; don't change any files.

### assistant

I'll read the diff, the issue and the files around it.

### assistant

# Review of HEAD~1..HEAD

## Standards

- No findings.

**Verification:** `omc tests/check.mos` passes on a pristine copy, and so does `System` with `Room` swapped out in a temp copy. Repeating the check with `Room` gave the same result.

## Spec

- No findings: the wall law, the defaults and the start temperature are the issue's, and the seven results of ADR-0003 are at the top level.

### result (success)
