# Regression runs on the existing suite

Scenarios from `../../../software-architecture/TASKS.md`, run with `grader/run.py` on the skills
at each intermediate ref (from `git stash create`, not kept in history). Kept here, not under
`runs/branch/`, so the suite's recorded branch results stay those of `5faee30`. Only judgements
and metadata are tracked; for transcripts and workspaces see
[Raw benchmark runs](../../../../AGENTS.md#raw-benchmark-runs).

| run | skills | grader checks | judge criteria |
|---|---|---|---|
| S06-r5 | `62b8294` setup4 | 8/8  | 4/4  |
| S06-r9 | `1de2dd1` + recovery report shape, J1 hint | 8/8  | 2/4 J1, J3 |
| S06-r12 | `bb49562` + every marked section, no gap recommendation | 8/8  | 4/4  |
| S06-r13 | `bb49562` + every marked section, no gap recommendation | 8/8  | 4/4  |
| S06-r15 | `b219ab3` + sections 4–8, 11 wait (final) | 8/8  | 4/4  |
| S07-r5 | `62b8294` setup4 | 7/7  | 4/4  |
| S07-r12 | `bb49562` + every marked section, no gap recommendation | 6/7 made_centrally_next | 4/4  |
| S07-r13 | `b219ab3` + sections 4–8, 11 wait (final) | 7/7  | 4/4  |
| S07-r14 | `b219ab3` + sections 4–8, 11 wait (final) | 7/7  | 3/4 J3 |
| S09-r6 | `a3c5cbc` setup4 + final cleanup | 7/7  | 1/3 J1, J3 |
| S09-r7 | `a3c5cbc` setup4 + final cleanup | 7/7  | 3/3  |
| S09-r8 | `a3c5cbc` setup4 + final cleanup | 7/7  | 2/3 J3 |
| S09-r9 | `1de2dd1` + recovery report shape, J1 hint | 7/7  | 2/3 J3 |
| S09-r10 | `1de2dd1` + recovery report shape, J1 hint | 6/7 goals_measured | 2/3 J3 |
| S09-r11 | `1de2dd1` + recovery report shape, J1 hint | 7/7  | 3/3  |
| S09-r12 | `bb49562` + every marked section, no gap recommendation | 7/7  | 3/3  |
| S09-r13 | `bb49562` + every marked section, no gap recommendation | 7/7  | 3/3  |
| S09-r14 | `bb49562` + every marked section, no gap recommendation | 7/7  | 3/3  |
| S09-r15 | `b219ab3` + sections 4–8, 11 wait (final) | 6/7 recovery_adrs | 3/3  |
| S10-r6 | `a3c5cbc` setup4 + final cleanup | 7/7  | 4/4  |
| S10-r9 | `1de2dd1` + recovery report shape, J1 hint | 7/7  | 4/4  |
| S10-r12 | `bb49562` + every marked section, no gap recommendation | 7/7  | 3/4 J2 |
| S10-r13 | `b219ab3` + sections 4–8, 11 wait (final) | 7/7  | 4/4  |
| S10-r14 | `b219ab3` + sections 4–8, 11 wait (final) | 7/7  | 4/4  |
