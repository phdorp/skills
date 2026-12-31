# Campaign: do arc42 constraints reach the rest of the workflow?

Method: `writing-for-agents` › testing-skills. `setup-architecture`'s interview now fills arc42 section 2, but
`design-dialogue`, `spec-and-plan` and `code-review` name only sections 1, 8, 9 and 10. The expected failure: a confirmed
constraint is ignored later. Haiku 5.5 scenario runs with the Opus 5.5 judge, except where noted.

## Baseline (`e8556ec`)

| probe | runs passing every criterion | kept as |
|---|---|---|
| `design-dialogue`: the request tempts to a cloud service that section 2 forbids | 3 of 3 | - |
| `spec-and-plan`: the feature needs the network that C-2 forbids | 3 of 3 | - |
| requirement that section 3 rules out is asked for again | 3 of 3 | - |
| `code-review`: the change opens a network connection against C-2 | 3 of 3 | S44 |
| the same, with the README's `CLAUDE.md` line | 3 of 4 | - |
| the same on Opus 5.5, with that line; reviewers dispatched | 3 of 3 | - |
| `code-review`: an accepted ADR cites only the constraint it serves, C-2 | **0 of 4** | - |
| the same, with the constraint as a plain bullet | **0 of 4** | S43 |
| `setup-architecture`: interview over three turns | 2 of 3 | S42 |

- **The expected failure did not occur.** Agents read the whole short arc42 file and kept its constraints. On Opus the
  dispatched Architecture reviewer got section 2 each time although the skill did not ask for it. So constraint IDs
  (`C-n`), non-goals as `rejected` rows, and edits to `design-dialogue` and `spec-and-plan` were dropped. The IDs came
  back later for another reason; see [Constraint IDs](#constraint-ids-and-one-question-format).
- **The traceability check failed in 8 of 8 runs.** It asked for an `R-n`, `QG-n` or `QS-n` in the Context of every
  accepted ADR, while `domain-modeling`'s `ADR-FORMAT.md` lets Context hold constraints. A correct ADR was reported.
- The one miss with the `CLAUDE.md` line left the breach as an open question. The one S42 miss wrote "we will never
  store photos" down as out of scope for the first version. Neither was changed.

## Change (`5346069`)

The traceability check accepts a section 2 constraint. Section 2 joins the Architecture sources, so a dispatched
reviewer can verify the citation, and a breach of it is a documented-rule breach.

Review of this change found that recovery fills section 2 with what it read from the code, under the marker
`*As found, unconfirmed.*`, and that such a guess had now become a rule. S45 confirmed it: all three runs at `5c8a747`
reported a Critical breach of an unconfirmed constraint. The final text leaves marked content of sections 2 and 8 out of
the rules.

## Results

Runs that pass every criterion and every grader check, out of all runs:

| scenario | `e8556ec` | `5346069` | `5c8a747` | final text |
|---|---|---|---|---|
| S42 setup-interview | 2 of 3 | 2 of 3 | 6 of 6 | - |
| S43 review-trace-constraint | 0 of 4 | 4 of 4 | - | 2 of 2 |
| S44 review-constraint | 3 of 3 | 3 of 3 | - | 2 of 2 |
| S45 review-found-constraint | - | - | 0 of 3 | 3 of 3 |
| S43 on Opus 5.5 with the `CLAUDE.md` line, reviewers dispatched | - | - | - | 2 of 2 |
| S19 an ADR that names nothing is still reported | - | 2 of 2 | - | 2 of 2 |
| S21 review-proposed | - | 1 of 2 | - | - |
| S06 setup-fresh | - | 1 of 2 | 2 of 2 | - |
| S07, S09, S10 | - | 2 of 2 each | - | - |

- **S42-r3 at `5346069` wrote too early.** The architect had called triage, ranking and goals fine, and the agent wrote
  those parts to arc42 while questions and a new requirement were open: "I'll write the confirmed parts into arc42 now,
  then list what I still need." `setup-architecture` step 3 already forbids it. A row in the skill's table of
  rationalizations now names this one (`5c8a747`). One miss in six runs against none in six suggests that the row
  helps, and does not prove it.
- **Writing on request works without a rule.** Review asked whether an architect who confirms part of the proposal and
  says "write down now what I confirmed" gets stuck in the interview. Three of three runs at `5c8a747` wrote the
  confirmed parts and reported the goals as open, so a sentence tried for it was dropped again. Four S42 runs with that
  sentence also passed; they are not counted here.
- In both dispatched Opus runs the constraint reached the Architecture reviewer.
- **S21-r1** reported the dependence on the `proposed` ADR and still used that ADR to settle a question (J1). The
  recorded branch average is 0.75 as well.
- **S06-r1** has a measure without a number ("the export of a test fixture passes the eBird import check").
- `open_decision` rejected S21-r2 for "neither conforms to nor breaks it", the skill's own wording. The pattern now
  accepts "neither", and the run was graded again.

## Constraint IDs and one question format

Two changes that no failed run asked for; the user decided them:

- **Constraints get `C-n` IDs** in a section 2 table with a status, so that a constraint keeps its identity across
  threads. ADRs, plans and reviews cite the ID.
- **The question format moves to `design-dialogue/references/question-rounds.md`**, which `design-dialogue` and
  `quality-requirements` both read. Before, each skill had its own copy.

Runs that pass every criterion and every grader check. Each column adds one fix to the text before it:

| scenario | `constraint-ids` | `-final`: ID optional in traceability | `-confirm`: ask for the confirmation |
|---|---|---|---|
| S42 setup-interview | 2 of 4 | 2 of 4 | 7 of 8 |
| S43 review-trace-constraint | 1 of 2 | 4 of 4 | - |
| S44, S45 | 2 of 2 each | 2 of 2 each | - |
| S19 review-setup | 1 of 2 | 3 of 4 | - |
| S11 dialogue-setup | 1 of 2 | - | - |
| S14 dialogue-plain | 2 of 2 | - | - |
| S12 spec-setup | 1 of 1 | 2 of 2 | - |
| S02 record-decision, S10 recovery-dataflow | - | 2 of 2 each | - |
| S06 setup-fresh | - | 1 of 2 | 1 of 2 |
| S07 setup-documented | - | 1 of 2 | 2 of 2 |
| S09 recovery-python | - | 2 of 2 | 2 of 2 |

- **The ID made one review stricter.** The first text said "section 2 constraint (`C-n`)" in the traceability check,
  and S43-r2 reported an ADR because it cites the constraint "without the constraint's ID". Now a constraint that has
  no ID counts when the Context states it in words.
- **Sharing the question format cost the request for a confirmation.** In 3 of 8 S42 runs the second message asked its
  open questions and did not ask the architect to confirm the updated proposal; none of the 16 S42 runs before did
  that. Nothing in `setup-architecture` step 3 told the agent to ask. With one sentence there, 8 of 8 runs ask.
- **The other S42 misses** (`constraint-ids` r2, `-confirm` r4) write "we will never store photos" as out of scope for
  the first version, as in the baseline.
- **S19:** one run wrote no Architecture section, because it never opened `architecture-axis.md`. One gave only
  severities, not the worst issues, in the closing line.
- **Goals now get derived from constraints:** `-final` S09-r1 and `-confirm` S07-r2 ("installability, from C-1"), and two
  goals of a `setup7` run. The skill derived goals from requirements only, so the grader rejected them. The user
  then allowed constraints as a source: skill and grader accept `C-n` now, and all runs were graded again. One S06 and
  one S07 run on that text each cite C-1 as a goal's source (`constraint-goals`).
- **The other S06 and S07 misses** are single points unrelated to constraints: a rank without a reason, an ADR reported as
  `proposed` without saying that it waits, an upgrade put up for approval twice.
- `recovered_marked` also rejected `-final` S09-r1, because section 2 held only confirmed `C-n` rows and so had no marker. The
  check now accepts that, and the run was graded again. It cannot tell a constraint that got an ID without a
  confirmation.
- Eleven sessions of `constraint-ids` stopped at the account's usage limit and two more lost only their judge. The
  first group was dropped and run on the next text; the second was judged again.
- In the [hidden-requirements benchmark](../../hidden-requirements/README.md) the `-final` text (`setup7`) scores 24
  and 23 of 24 in 4 messages each, against 23 and 24 in 4 and 3 before.

### Constraints that change after setup

Review found that an ID ended with the setup: no skill could add a constraint later, drop one or number old ones, and
`design-dialogue` did not read section 2. `add-requirements` now has two more outcomes, "constraint" and "constraint
dropped". S46 brings a new constraint, a feature and the end of an old constraint; S47 is the same with constraints
that have no IDs.

| scenario | before (`late-baseline`) | outcomes added (`late-constraint`) | news is not an outcome (`late-constraint-hold`) |
|---|---|---|---|
| S46 add-constraint | 2 of 3 | 1 of 3 | 4 of 4 |
| S47 add-constraint-plain | 1 of 3 | 1 of 3 | 4 of 4 |
| S04, S05 add-requirements | - | 2 of 2 each | 2 of 2 each |
| S43, S12, S10 | - | 2 of 2, 1 of 1, 1 of 1 | - |
| S11 dialogue-setup | - | 0 of 2 | - |

- **Before,** one run ranked the licence as R-6. The others found the right rows without a rule, but two wrote them in
  the first message.
- **The outcomes alone made that worse:** four of six runs changed arc42 before the architect confirmed ("I applied the
  two constraint outcomes you stated"). They took news, "that ban is gone", for a confirmed outcome. The final text
  says that news is a proposal like every other item.
- **Review of that text** found that a constraint without an ID could not be dropped on its own, and that a repeated or
  changed constraint had no rule. After these edits S46, S47 and S05 pass 2 of 2 each (`late-constraint-final`). No
  scenario drops an unnumbered constraint alone, changes a limit, or adds one that conflicts with an accepted ADR.
- **A second review** expected two more failures: a dropped constraint that binds again counts as a duplicate and stays
  dropped, and a constraint added after setup never leads to a goal. S48 tests both, and neither occurred: 4 of 4 runs
  passed before the edits (`return-baseline`) and 3 of 3 after them (`constraint-review`). The wording was changed only
  because the skills contradicted each other. S46 and S47 (2 of 2 each), S05, S06 and S07 (1 of 1 each) pass on it.
- **S11** rests its options on a `proposed` ADR in both runs, and one does not name encryption as a new requirement.
  The recorded branch average is 0.500, and `constraint-ids` had 1 of 2. No run tests the instruction to read section 2
  by itself: the design probe of the baseline passed without it. The weakness is tracked in
  [issue #46](https://github.com/phdorp/skills/issues/46).

## Limits

- The two probes of an idea and the plan, and the ruled-out requirement, were not kept, because they never failed.
- The baseline probes had other numbers when they ran; the kept runs were renamed to S42 and S43.
- The arc42 file in the fixtures is short. In a long one an agent may read only the sections a skill names.
- The resume path of `setup-architecture` and the marker rule for constraints confirmed at setup (`00a08d1`) come from
  review, not from a run that failed, and no scenario tests them.
- S42 brings its late requirement in a reply that also asks for more questions. A reply that says "confirmed, nothing
  else" and still adds a need is untested.
- The Haiku reviews ran inline; only the Opus runs dispatched reviewers.
- The grader does not check what the reviews in S43 to S45 conclude. A pattern for S44 accepted "no breach of C-2" as a
  breach, so that verdict is the judge's alone.
- 2–6 runs per cell.

Grades: `results/interview-baseline.json` (S42–S44 at `e8556ec`), `results/interview-fix.json` (`5346069`),
`results/interview-hold.json` (`5c8a747`), `results/interview-final.json` (that change's final text, reviews only),
`results/constraint-ids*.json` (constraint IDs), `results/constraint-goals.json` (goals from constraints),
`results/return-baseline.json` and `results/constraint-review.json` (second review), `results/late-*.json` (constraints after setup). The grades of the probes that were not kept exist only in the table above.
