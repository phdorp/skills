### user

Review the last commit.

### assistant

I'll read the diff.

### assistant

# Review of HEAD~1..HEAD

## Standards

- No findings.

## Spec

- No findings.

## Architecture

- Critical (arc42 §2: The program opens no network connection, C-2): `--check` calls a web service in
  `notes/cli.py`, which breaks the constraint. Fix: drop `--check` or ask the architect to change C-2.
