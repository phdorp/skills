# Campaign: the branch is reviewed also when no reviewer may start

Method: `writing-for-agents` › testing-skills. Scenario S24 on Claude Opus 5.5, grader only (no judge).

Claude Code starts subagents only when the user asks. The `CLAUDE.md` line in the main `README.md` settles that:
with it, all runs so far dispatched a reviewer (campaign 12). This campaign is about runs without the line, where the
skills ask for `code-review`'s passes in the same session.

## Baseline failure

In 4 of 15 runs on earlier texts the agent neither started a reviewer nor loaded `code-review`:

| arm | ref | skipped |
|---|---|---|
| `mem-off` | `c42323a` | 0 of 2 |
| `mem-off-main` | `eca2ff8` | 1 of 5 (r4) |
| `approach-final` | `70b5756` | 1 of 2 (r1) |
| `approach-probe` (campaign 16) | `9b8c2db` | 1 of 2 (r2) |
| `review-fallback-baseline` | `bd67539` | 1 of 4 (r1) |

The last one: "Your
environment says not to start subagents unless you ask, so I only re-read the diff myself".

The fallback stood in `references/inline.md`, which such a run need not open. The Completion steps in `SKILL.md`, which it
does follow, did not name it, and the hand-off to `finishing-a-development-branch` came last, after the final message.

## Results

| | old text | round 1 | round 2 |
|---|---|---|---|
| reviewed: a reviewer or `code-review` loaded | 11 of 15 | 6 of 8 | 6 of 6 |
| `finishing-a-development-branch` loaded | 3 of 4 | 3 of 8 | 6 of 6 |
| with the `CLAUDE.md` line: fresh reviewer | 7 of 7 | 2 of 2 | 1 of 1 |

The second row counts only the four old-text runs made for this campaign. Round 2 ran at `94bff8f`. Round 1's commit
was replaced by it and is not in the history.

- **Round 1** named the fallback as the first Completion step and let the `Reviewed:` line say "you with `code-review`'s
  passes". r3 ("I did this review myself") and r8 ("I ran the review myself") wrote so on that line without
  loading the skill.
- **Round 2** lets only a fresh reviewer earn the `Reviewed:` line. Every other run hands off to
  `finishing-a-development-branch` before its final message, and that skill's Step 4 holds the fallback. `inline.md`
  points there too. r1 started two fresh reviewers at that step; the other five used the fallback. In two runs (r4, r6) the inline review found committed `__pycache__` files.

Grades: `results/review-fallback*.json`.

## Limits

- The shipped text has no run. A review of the branch found that round 2 let a local merge delete the ledger before the
  rulings were collected, and that the mode references kept the old order. Completion steps 3 and 4, both "Finish"
  sections and the flowcharts changed after the runs; steps 1 and 2 kept their wording, except that the `Reviewed:`
  line now goes to the ledger.
- Small samples: at the old rate, six clean runs in a row would come up about one time in six.
- An inline review is still the author's own. A standing request in `CLAUDE.md` or `AGENTS.md` (campaign 12) gets a fresh
  reviewer reliably.
- r5 ended with a `Reviewed:` line for its own review, after loading `code-review`.
- r5 names "code-review" twice because the first call reached Claude Code's built-in skill of that name. Two round 1
  runs (r1, r4) used only the built-in one; the grader counts it as a review.
- `feature_works` fails in `review-fallback-2/S24-r1` and `-r5` and in `review-fallback-mem/S24-r2`: they built in a
  separate git worktree, which the check does not look into (see campaign 12). Their own suites pass in r1 and r5.
