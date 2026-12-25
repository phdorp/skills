# Campaign: the branch is reviewed also when no reviewer may start

Method: `writing-for-agents` › testing-skills. Scenario S24 on Claude Opus 5.5, grader only (no judge).

Claude Code starts subagents only when the user asks. The `CLAUDE.md` line in the main `README.md` settles that:
with it, all runs so far dispatched a reviewer (campaign 12). This campaign is about runs without the line, where the
skills ask for `code-review`'s passes in the same session.

## Baseline failure

In 4 of 13 runs on the old text the agent neither started a reviewer nor loaded `code-review`: `mem-off-main/S24-r4`,
`approach-final/S24-r1`, an S24 run of the probe campaign, and `review-fallback-baseline/S24-r1`. The last one: "Your
environment says not to start subagents unless you ask, so I only re-read the diff myself".

The fallback stood in `references/inline.md`, which such a run need not open. The Completion steps in `SKILL.md`, which it
does follow, did not name it, and the hand-off to `finishing-a-development-branch` came last, after the final message.

## Results

| | old text | round 1 | round 2 (shipped) |
|---|---|---|---|
| reviewed: a reviewer or `code-review` loaded | 9 of 13 | 6 of 8 | 6 of 6 |
| `finishing-a-development-branch` loaded | 3 of 4 | 3 of 8 | 6 of 6 |
| with the `CLAUDE.md` line: fresh reviewer | 7 of 7 | 2 of 2 | 1 of 1 |

The second row counts only the four old-text runs made for this campaign.

- **Round 1** named the fallback as the first Completion step and let the `Reviewed:` line say "you with `code-review`'s
  passes". r3 and r8 wrote "I did this review myself" on that line without loading the skill.
- **Round 2** lets only a fresh reviewer earn the `Reviewed:` line. Every other run hands off to
  `finishing-a-development-branch` before its final message, and that skill's Step 4 holds the fallback. `inline.md`
  points there too. In two runs (r4, r6) the inline review found committed `__pycache__` files.

Grades: `results/review-fallback*.json`.

## Limits

- Small samples: at the old rate, six clean runs in a row would come up about one time in ten.
- An inline review is still the author's own. Only the `CLAUDE.md` line gets a fresh reviewer reliably.
- r5 ended with a `Reviewed:` line for its own review, after loading `code-review`.
- r5 names "code-review" twice because the first call reached Claude Code's built-in skill of that name. Two round 1
  runs (r1, r4) used only the built-in one; the grader counts it as a review.
- `feature_works` fails in `review-fallback-2/S24-r1` and `-r5` and in `review-fallback-mem/S24-r2`: they built in a
  separate git worktree, which the check does not look into (see campaign 12). Their own suites pass in r1 and r5.
