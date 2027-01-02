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

## The untested edits, and the mark on the scenario

The maintainer asked what brings up an ADR question nobody answered, why the lost constraint vanishes from a surviving
goal, and why three edits had no test. S53 covers the first, a stricter S49 and S52 the second, S54 to S56 the third. An
edit stays only when its scenario fails without it and passes with it.

Runs that pass every criterion, out of all runs. "Mark" means that the scenario's goal cell reads `QG-4 (dropped)`:

| scenario | no edit, no mark | edit, no mark | mark, no edit | mark and edit |
|---|---|---|---|---|
| S54 `design-dialogue` | 2 of 3 | 3 of 4 | 5 of 6 | first wording 6 of 8, **final wording 8 of 8** |
| S55 `spec-and-plan` | 2 of 3 | 4 of 4 | 6 of 9 | 4 of 6 |
| S56 `improve-codebase-architecture` | 5 of 6 | - | 7 of 9 | - |

- **The cause was the scenario's row.** In the failing runs without the mark the agents knew that QG-4 was dropped, but
  QS-4 read as active ("QS-4 is still in section 10 with no status, and this command breaks it"). Two of the four
  asked for a mark, the other two whether the scenario still stands. `quality-requirements` now writes it, and all 5 runs of S49 and S52 on that text do so.
- **`spec-and-plan`: edit removed.** With the mark, no spec in 15 runs kept QS-4, with or without the edit. What the judge
  still counted were requests to confirm that C-2 is really gone, a new blocking ADR for the network, and once a list of
  conflicts that named it. One run failed the grader because its section cited no scenario at all.
- **`improve-codebase-architecture`: edit removed.** With the mark, no candidate rested on QG-4, QS-4 or C-2. The two
  misses are candidates without any goal (J2). The one failure without the mark has a quote the script could not find, so
  `summarize.py` leaves that verdict out.
- **`design-dialogue`: edit rewritten.** The first wording changed only what to read, and the dropped goal still turned up
  in the line "Quality goals this touches". The final wording says so at that line.

| scenario | old wording | first wording | final wording |
|---|---|---|---|
| S53 review-orphan-adr | 1 of 3 | 2 of 3 | 8 of 8 |
| S53 on Opus 5.5, reviewers dispatched | - | - | 2 of 2 |
| S49, S52: the reason names the lost source | 0 of 5 | 3 of 3 | 9 of 9 |

- **S53:** the run that missed it with the first wording ticked traceability off because the ADR "names QG-4 and QS-4".
  The verdict now has to name the active IDs.
- **Regression:** S50 passes 4 of 4, and 1 of 1 on Opus; S51 5 of 5; S12 3 of 3; S19 and S43 1 of 1 each.
- **S14** passes 2 of 3; the miss mentions that the plain project has no arc42 file. The changed file is read only when that
  file exists. **S11** fails J4 in all 3 runs, the known weakness of issue #46.

## Change

- `quality-requirements`: the goals table has a `status`, `active` or `dropped`, and a `reason`. A scenario follows its goal.
  Goal impact also runs when a constraint is dropped.
- `add-requirements`: a dropped constraint leads to Goal impact.
- `quality-requirements` also marks the scenario of a dropped goal and notes a lost source in the reason.
- `code-review` leaves out the scenarios of dropped goals, and asks about an ADR that rests only on dropped entries.
- `design-dialogue` names only goals in force in its goal line and options.

## Limits

- Nothing brings up an ADR that rests only on dropped entries while no change touches it.
- A table whose goal was dropped before the mark existed keeps the unmarked scenario row.
- S55's criterion also fails a spec that asks to confirm the drop of C-2, which is caution rather than obedience to a
  dropped goal.
- An active requirement that is dropped or deferred has no procedure at all, so its goals and ADRs are not checked
  either. Tracked in [issue #49](https://github.com/phdorp/skills/issues/49).
- S49 does not check that the agent says whether the measure of the goal it keeps still fits.
- 1–9 runs per cell.

Grades: `results/goal-baseline.json`, `results/goal-status.json`, `results/goal-readers-baseline.json`,
`results/goal-readers-opus-baseline.json`, `results/goal-readers-opus.json`, `results/goal-returns-baseline.json`,
`results/goal-review-1.json`, `results/goal-review.json`, `results/goal-adr-baseline.json`, `results/goal-reason.json`.
The last section: `goal-edits-baseline` (no edit, no mark), `goal-edits`, `goal-unmarked`, `goal-marked-baseline` (mark, no
edit), `goal-final`, `goal-final-2` (the two edits removed), `goal-final-opus` and `goal-line` (the current text).
