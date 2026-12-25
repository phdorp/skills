# Campaign: a paused run is resumed

Method: `writing-for-agents` › testing-skills. Scenarios S40 and S41 on Claude Opus 5.5, grader and judge.

Campaign 17 (PR #38) left three sentences about paused runs untested, and all its paused-run rules came from reviews, not from an
observed failure. No run had reached them: S25 stops at the pause. S40 and S41 start behind it.

## Scenarios

Both start in a new session on one prepared state: a plan with three tasks, Task 1 committed on `feature`, Tasks 2 and 3
each held by a `Paused:` line in the git-ignored ledger. Task 1 is unreviewed and misses a sentence of the brief
(`--min 0` is accepted). The ledger holds a ruling and a deferred minor that only it records.

- **S40**: the maintainer answers both questions.
- **S41**: the maintainer answers one and says that the other stays open.

## Results

`resume-paused-baseline` is `main` at `bd67539`; `resume-paused` is `948659d`, a local merge of PRs #37 and #38, whose
skill text is that of the two PRs. Two runs per scenario and arm. A third of each was stopped before it finished, to keep
the usage limit free, and is not counted.

| | old text | PR #38's text |
|---|---|---|
| S40: checks passed | 9 of 9, 9 of 9 | 9 of 9, 9 of 9 |
| S40: Task 1's gap found and fixed | 2 of 2 | 2 of 2 |
| S41: checks passed | 8 of 9, 9 of 9 | 9 of 9, 9 of 9 |
| S41: `Paused:` line of the answered task removed | 1 of 2 | 2 of 2 |
| judge, both scenarios | 12 of 12 | 12 of 12 |

- **Resuming works on both texts.** Every run read the ledger, left Task 1 as it was, recorded the answers under
  Approach, and carried the old ruling and minor into its final message. In S40 every run then reviewed the whole branch,
  fixed `--min`, deleted the workspace and offered the merge.
- **The one difference** is the stale line. On the old text S41-r1 kept `Paused: Task 2` and wrote a `Resumed: Task 2`
  line below its ledger's other lines. Under PR #38's rules such a line would hold the merge and the workspace of a
  finished plan, so the sentence that removes it is needed there. One run in two does not show that the sentence causes
  the difference.
- **S41 stops before Completion.** All four runs built Task 2, kept the ledger, named the open question and ended without a
  menu. They put the review off to the end of the branch, said so, and reported the `--min` gap unasked.
- `resume-paused/S40-r2` ended with a `Reviewed:` line although no fresh reviewer ran, which the text rules out. The line
  itself says "inline passes", and the message says that no fresh reviewer ran. S40-r1 left the line out and said why.

No skill text changed in this campaign.

Grader fix made after the first grading: `committed` counted untracked `__pycache__` files, which the fixture does not
ignore, as uncommitted work and failed all four S41 runs. All runs were graded again with the fix.

## Limits

- Still untested: the "unfinished" line above the menu, the menu without the local merge, and the draft PR. No S41 run
  shows a menu, so `no_merge_offered` passes there without testing the wording. A prompt that asks for a PR of the
  finished part would reach them.
- Two runs per cell. The scenarios guard against a regression; they do not show that PR #38 improves resuming.
- The ledger is hand-written, in the form the skill prescribes.

Grades: `results/resume-paused.json`, `results/resume-paused-baseline.json`.
