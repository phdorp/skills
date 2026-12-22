# Traceback when the file does not exist

Labels: bug, ready-for-agent

`python3 -m tally missing.txt` prints a Python traceback ending in `FileNotFoundError`.

## Agent Brief

**Category:** bug
**Summary:** A missing input file gets a one-line error instead of a traceback

**Current behavior:**
`python3 -m tally missing.txt`, where `missing.txt` does not exist, prints a `FileNotFoundError` traceback.

**Desired behavior:**
It prints `tally: missing.txt: no such file` to stderr, nothing to stdout, and exits with status 1. The message names the path as the user typed it.

**Key interfaces:**
- The `tally` command line: its exit status and stderr for an unreadable input path.

**Acceptance criteria:**
- [ ] `python3 -m tally missing.txt` exits 1 with stderr exactly `tally: missing.txt: no such file`.
- [ ] stdout is empty in that case.
- [ ] `python3 -m unittest` passes.

**Out of scope:**
- Other I/O errors such as permission denied.
