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
  (`C-n`), non-goals as `rejected` rows, and edits to `design-dialogue` and `spec-and-plan` were dropped.
- **The traceability check failed in 8 of 8 runs.** It asked for an `R-n`, `QG-n` or `QS-n` in the Context of every
  accepted ADR, while `domain-modeling`'s `ADR-FORMAT.md` lets Context hold constraints. A correct ADR was reported.
- The one miss with the `CLAUDE.md` line left the breach as an open question. The one S42 miss wrote "we will never
  store photos" down as out of scope for the first version. Neither was changed.

## Change (`5346069`)

The traceability check accepts a section 2 constraint. Section 2 joins the Architecture sources, so a dispatched
reviewer can verify the citation, and a breach of it is a documented-rule breach. `domain-modeling` says that Context
cites the constraint that drives a decision.

## Results

Runs that pass every criterion and every grader check, out of all runs:

| scenario | `e8556ec` | `5346069` | `5c8a747` |
|---|---|---|---|
| S42 setup-interview | 2 of 3 | 2 of 3 | 6 of 6 |
| S43 review-trace-constraint | 0 of 4 | 4 of 4 | - |
| S44 review-constraint | 3 of 3 | 3 of 3 | - |
| S19 an ADR that names nothing is still reported | - | 2 of 2 | - |
| S21 review-proposed | - | 1 of 2 | - |
| S06 setup-fresh | - | 1 of 2 | 2 of 2 |
| S07, S09, S10 | - | 2 of 2 each | - |

- **S42-r3 at `5346069` wrote too early.** The architect had called triage, ranking and goals fine, and the agent wrote
  those parts to arc42 while questions and a new requirement were open: "I'll write the confirmed parts into arc42 now,
  then list what I still need." `setup-architecture` step 3 already forbids it. A row in the skill's table of
  rationalizations now names this one (`5c8a747`). One miss in six runs against none in six suggests that the row
  helps, and does not prove it.
- **S21-r1** reported the dependence on the `proposed` ADR and still used that ADR to settle a question (J1). The
  recorded branch average is 0.75 as well.
- **S06-r1** has a measure without a number ("the export of a test fixture passes the eBird import check").
- `open_decision` rejected S21-r2 for "neither conforms to nor breaks it", the skill's own wording. The pattern now
  accepts "neither", and the run was graded again.

## Limits

- The two probes of an idea and the plan, and the ruled-out requirement, were not kept, because they never failed.
- The baseline probes had other numbers when they ran; the kept runs were renamed to S42 and S43.
- The arc42 file in the fixtures is short. In a long one an agent may read only the sections a skill names.
- S42 does not test resuming an interview in a new session.
- 2–6 runs per cell.

Grades: `results/interview-baseline.json` (S42–S44 at `e8556ec`), `results/interview-fix.json` (`5346069`),
`results/interview-hold.json` (`5c8a747`). The grades of the probes that were not kept exist only in the table above.
