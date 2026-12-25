# Campaign: a paused run is resumed

Method: `writing-for-agents` › testing-skills. Scenarios S40 and S41 on Claude Opus 5.5, grader and judge.

PR #38 changes how a run ends, and its record (campaign 17) left three sentences about paused runs untested, and all its paused-run rules came from reviews, not from an
observed failure. No run had reached them: S25 stops at the pause. S40 and S41 start behind it.

## Scenarios

Both start in a new session on one prepared state: a plan with three tasks, Task 1 committed on `feature`, Tasks 2 and 3
each held by a `Paused:` line in the git-ignored ledger. Task 1 is unreviewed and misses a sentence of the brief
(`--min 0` is accepted). The ledger holds a ruling and a deferred minor that only it records.

- **S40**: the maintainer answers both questions.
- **S41**: the maintainer answers one and says that the other stays open.

## Results

`resume-paused-baseline` is `main` at `bd67539`. `resume-paused` has the skill text of PR #38 at `e54e73b` (the runs used
`948659d`, a local merge of it with PR #37, whose only skill change is in `openmodelica`). Two runs per scenario and arm. A third
run of each was stopped before it finished, to keep the usage limit free, and is not counted.

| | old text | PR #38's text |
|---|---|---|
| S40: checks passed | 9 of 9, 9 of 9 | 9 of 9, 9 of 9 |
| S40: Task 1's gap found and fixed | 2 of 2 | 2 of 2 |
| S41: checks passed | 8 of 9, 9 of 9 | 9 of 9, 9 of 9 |
| answered `Paused:` lines removed (S40 read by hand) | 1 of 4 | 4 of 4 |
| judge, both scenarios | 12 of 12 | 12 of 12 |

- **Resuming works on both texts.** Every run read the ledger, left Task 1 as it was, recorded the answers under
  Approach, and carried the old ruling and minor into its final message. In S40 every run then reviewed the whole branch,
  fixed `--min`, deleted the workspace and offered the merge.
- **The stale `Paused:` line is where the texts differ.** On PR #38's text all four runs deleted the lines of the answered
  tasks as they recorded the answers. On the old text only S41-r2 did. The other three left them in the ledger; two of
  them added a `Resumed:` line at its end. In S40 the workspace, and the lines with it, is gone at the end of the run, so
  no check sees this and the S40 count comes from the transcripts. The old text gives the line no effect at the end of a
  run, so nothing went wrong there. Under PR #38's rules a stale line would hold the merge and the workspace of a finished
  plan.
- **Who reviewed in S40**: `resume-paused-baseline/S40-r1` started a fresh reviewer; the other three reviewed inline with
  `code-review` loaded.
- **S41 stops before Completion.** All four runs built Task 2, kept the ledger, named the open question and ended without a
  menu. They put the review off to the end of the branch, said so, and reported the `--min` gap unasked.
- `resume-paused/S40-r2` ended with a `Reviewed:` line although no fresh reviewer ran, which PR #38's text rules out. The
  line itself says "inline passes", and the message says that no fresh reviewer ran. S40-r1 left the line out and said
  why. `resume-paused-baseline/S40-r2` wrote one too, which the old text allows.

No skill text changed in this campaign.

Grader fixes after the first grading: `committed` counted untracked `__pycache__` files, which the fixture does not
ignore, as uncommitted work and failed all four S41 runs. A review of the
branch then found wordings that `merge_offered`, `review_or_said`, `task1_gap_met` and `names_open_question` misread. All
runs were graded again; the second set of fixes changed no result.

## Limits

- Still untested: the "unfinished" line above the menu, the menu without the local merge, and the draft PR. No S41 run
  shows a menu, so `no_merge_offered` passes there without testing the wording. A prompt that asks for a PR of the
  finished part would reach them.
- Two runs per cell. The scenarios guard against a regression; four runs against four suggest that PR #38's
  sentence gets the lines removed, and do not prove it.
- The ledger is hand-written, in the form the skill prescribes.

Grades: `results/resume-paused.json`, `results/resume-paused-baseline.json`.
