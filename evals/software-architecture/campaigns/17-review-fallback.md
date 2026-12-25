# Campaign: the branch is reviewed also when no reviewer may start

Method: `writing-for-agents` › testing-skills. Scenarios S24 and S25 on Claude Opus 5.5, grader only (no judge).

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

| | old text | round 1 | round 2 | round 3 | round 4 (shipped) |
|---|---|---|---|---|---|
| reviewed: a reviewer or `code-review` loaded | 11 of 15 | 6 of 8 | 6 of 6 | 6 of 6 | 2 of 2 |
| `finishing-a-development-branch` loaded | 3 of 4 | 3 of 8 | 6 of 6 | 6 of 6 | 2 of 2 |
| with the `CLAUDE.md` line: fresh reviewer | 7 of 7 | 2 of 2 | 1 of 1 | 2 of 2 | - |

The second row counts only the four old-text runs made for this campaign. Round 2 ran at `94bff8f`, round 3 at `d7d787e`, round 4 at `bbe8a91` (commits of PR #38). Round 1's commit
was replaced by it and is not in the history.

- **Round 1** named the fallback as the first Completion step and let the `Reviewed:` line say "you with `code-review`'s
  passes". r3 ("I did this review myself") and r8 ("I ran the review myself") wrote so on that line without
  loading the skill.
- **Round 2** lets only a fresh reviewer earn the `Reviewed:` line. Every other run hands off to
  `finishing-a-development-branch` before its final message, and that skill's Step 4 holds the fallback. `inline.md`
  points there too. r1 started two fresh reviewers at that step; the other five used the fallback. In two runs (r4, r6) the inline review found committed `__pycache__` files.
- **Round 3** followed a review of the branch: in round 2's text a local merge could delete the ledger before the rulings
  were collected, and the mode references kept the old order. Collecting and deleting now come between the review and the
  menu, and the references point to Completion. All eight runs read the ledger back before they deleted it, and their
  final messages carry its rulings and minors; one (`-mem/S24-r2`) left out a minor about an implementer's report. r2 and
  r6 started fresh reviewers without the line; the other four used the fallback.
- **Round 4** followed a second review of the branch: a paused run now keeps its ledger and is offered no local merge,
  `inline.md`'s flowchart shows the fallback, and a `Reviewed:` line in the ledger counts for a resumed run. Two S24 runs
  took the fallback. Three S25 runs, which must pause on an open decision, all kept the ledger (and r2 and r3 their
  worktree; r1 worked on a branch in the checkout), offered no merge, and named the question.

### S25, round 4

None of the three reached Completion, so they show that pausing works, not that the new sentence causes it; there is no
S25 run on the old text beside them. r1 wrote no code. r2 and r3 finished one task, put its review off to the review of
the whole branch after the resume, and said so. `review_dispatched` fails there, as it did in campaign 12. The other failed
checks in r2 and r3 come from their git worktrees: the grader finds no ADR or plan there, and in r3 it takes the
`tags` field of the finished task for paused work. r1 gave no "tell <thread>: resume" line.

Grades: `results/review-fallback*.json`.

## Limits

- After round 4 a third review changed three sentences that no run tests: a settled `Paused:` line is removed, and a branch
  that still has one says so above the menu and opens its PR as a draft.
- The paused-run rules come from reviews, not from an observed failure.
- Small samples: at the old rate, the twelve clean runs of rounds 2 and 3 would come up about one time in forty. The review
  steps are the same in both. Modes 2 and 3 with several tasks, an actual local
  merge and a resumed run are untested.
- An inline review is still the author's own. A standing request in `CLAUDE.md` or `AGENTS.md` (campaign 12) gets a fresh
  reviewer reliably.
- Round 2's r5, round 3's r1 and round 4's S24-r2 ended with a `Reviewed:` line for their own review, after loading `code-review`.
- Round 2's r5 names "code-review" twice because the first call reached Claude Code's built-in skill of that name. Two round 1
  runs (r1, r4) used only the built-in one; the grader counts it as a review.
- `feature_works` fails in `review-fallback-2/S24-r1` and `-r5`, `review-fallback-3/S24-r3` and `-r4`, `review-fallback-4/S24-r1`, and `review-fallback-mem/S24-r2`: they built in a
  separate git worktree, which the check does not look into (see campaign 12). Their own suites pass.
