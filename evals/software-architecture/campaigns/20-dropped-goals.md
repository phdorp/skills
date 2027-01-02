# Campaign: what happens to a quality goal whose constraint is dropped?

Method: `writing-for-agents` › testing-skills. PR #45 gave constraints a status and asks, when one is dropped, whether
the goals that rest on it still hold. It did not say how to record the answer: `quality-requirements` says that a dropped
entry keeps its ID with a status, but the goals table had no status column. Haiku 5.5 runs with the Opus 5.5 judge,
except where noted.

## Results

Runs that pass every criterion and every grader check, out of all runs:

| scenario | before | status column only | final text |
|---|---|---|---|
| S49 goal-retired | **0 of 4** | - | 4 of 4 |
| S50 review-dropped-goal | - | 4 of 4 | 4 of 4 |
| S50 on Opus 5.5 with the README's `CLAUDE.md` line, reviewers dispatched | - | **2 of 3** | 3 of 3 |
| S05, S07, S10, S12, S46, S47, S48 | - | - | 1 of 1 each |
| S06 setup-fresh | - | - | 2 of 3 |

- **S49 before:** all four runs deleted the rows of QG-4 and QS-4. Three left a note in words of their own below the
  goals table, one left nothing. One did not ask about QG-2, which also cited the dropped constraint.
- **A first round does not count** (`goal-probe`, raw data only). Its reply said "Nothing else changes", so the agents
  rightly left the dropped constraint among QG-2's sources. Two of them deleted the rows, giving the missing status
  column as the reason; two wrote "dropped" into other cells.
- **S50, status column only:** the Haiku reviews ran inline, saw the whole arc42 file, and passed. On Opus all three
  briefs to the Architecture reviewer held QS-4, and one report listed `--check` as a breach of it. With the final text
  no brief gave QS-4's measure or listed it as a scenario to check; two said that it belongs to a dropped goal. That is why `code-review` collects only the scenarios of goals in force.
- **S06:** one run ranked the requirements without a reason for each. The change does not touch that text.

## After review

Two reviewers found places that still treated a dropped goal as live: the conflict check of `add-requirements`, step 2 of
Goal impact ("no goal covers its characteristic"), and the scenarios `design-dialogue` reads. S51 tests the second one:
the ban returns after its goal was dropped.

| scenario | `f23b315` | first fix (`goal-review-1`) | final text (`goal-review`) |
|---|---|---|---|
| S51 goal-returns | **0 of 3** | 1 of 3 | 4 of 4 |
| S49, S48 | - | 2 of 2, 1 of 1 | 1 of 1 each |
| S05, S10, S50 | - | 1 of 1 each | - |

- **Before:** all runs asked about the goal, then set QG-4 back to `active` under its old ID.
- **First fix:** all runs added QG-5, but two let it point at QS-4, whose row names the dropped QG-4. The final text asks
  for a new scenario row too. It differs from the first fix only in that sentence.
- An ADR that cites only a dropped goal still passes the traceability check of `code-review`, because it names a goal ID.
  `add-requirements` asks the architect about such an ADR instead.

## A reason column, and ADRs

The maintainer asked why goals put the reason into the status cell while constraints have a column for it, where a
returning goal names the old one, and whether ADRs are checked. The goals table now has `status` and `reason`, and the
agent asks about accepted ADRs together with the goal that may go. S52 adds an accepted ADR that cites only QG-4 and QS-4.

| scenario | `689fb4e` | final text (`goal-reason`) |
|---|---|---|
| S52 goal-adr: asks about the ADR | 3 of 3 | 3 of 3 |
| S51 goal-returns | 4 of 4, but one run did not name the old goal | 3 of 3, all name it |
| S49, S50, S06 | - | 2 of 2, 1 of 1, 1 of 1 |

- **The ADR question did not need the new sentence.** All three runs at `689fb4e` asked it too, because the report of
  `add-requirements` already calls for it. The sentence only ties the question to the goal it belongs to.
- **Stricter checks:** S49, S51 and S52 now require the reason in its own column. Earlier arms (`goal-status`,
  `goal-review*`) used the old format, so their recorded grades would not be reproduced by today's grader. In the table
  of results, S52's baseline misses only that check.

## Change

- `quality-requirements`: the goals table has a `status`, `active` or `dropped`, and a `reason`. A scenario follows its goal.
  Goal impact also runs when a constraint is dropped.
- `add-requirements`: a dropped constraint leads to Goal impact.
- `code-review`, `design-dialogue`, `spec-and-plan`, `improve-codebase-architecture`: leave out dropped goals.

## Limits

- No scenario tests the edits to `design-dialogue`, `spec-and-plan` and `improve-codebase-architecture` against a dropped
  goal. They follow the same rule as the edit to `code-review`.
- An active requirement that is dropped or deferred has no procedure at all, so its goals and ADRs are not checked
  either. Tracked in [issue #49](https://github.com/phdorp/skills/issues/49).
- S49 does not check that the agent says whether the measure of the goal it keeps still fits.
- 1–4 runs per cell.

Grades: `results/goal-baseline.json`, `results/goal-status.json`, `results/goal-readers-baseline.json`,
`results/goal-readers-opus-baseline.json`, `results/goal-readers-opus.json`, `results/goal-returns-baseline.json`,
`results/goal-review-1.json`, `results/goal-review.json`, `results/goal-adr-baseline.json`, `results/goal-reason.json`.
