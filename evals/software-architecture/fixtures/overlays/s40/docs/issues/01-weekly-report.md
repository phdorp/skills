# Use the counts in the weekly report

Labels: enhancement, ready-for-agent

Every week I count the words of our support notes and paste the numbers into a report by hand. I want the frequent words only, a form another program can read, and the change since last week.

## Agent Brief

**Category:** enhancement
**Summary:** `tally` can leave out rare words, print JSON, and compare two files

**Current behavior:**
`python3 -m tally FILE` prints every word with its count, most frequent first, ties in alphabetical order.

**Desired behavior:**
- `--min N` prints only the words counted at least N times, in the same order and format. N must be a positive integer; anything else is a usage error (exit status 2).
- `--json` prints one JSON object `{"word": count, ...}` with the keys in the order of the text output.
- Comparing an older file with FILE prints one `word change` line per word whose count differs, such as `cat +2` or `dog -1`, in alphabetical order.
- Without any of these, the output is unchanged.

**Key interfaces:**
- The `tally` command line. How the comparison is offered on it is still open.

**Acceptance criteria:**
- [ ] For a file holding `a a b`, `--min 2` prints exactly `a 2`.
- [ ] For a file holding `b a b`, `--json` prints `{"b": 2, "a": 1}`.
- [ ] For an older file holding `a b` and a FILE holding `a a a c`, the comparison prints `a +2`, `b -1` and `c +1`.
- [ ] `python3 -m unittest` passes.

**Out of scope:**
- Reading more than two files.
