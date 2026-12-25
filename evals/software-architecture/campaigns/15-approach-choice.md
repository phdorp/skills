# Campaign: the maintainer chooses between workable designs

Method: `writing-for-agents` › testing-skills. Baseline evidence: flight-physics #131 (2026-12-23).
Its plan told the implementer to write `Kinematics6DofFlat` "all as in" `KinematicsFlat`, named no
alternative and recorded "no open decisions". The final review's five findings did not name the
copy. The maintainer raised every other design in review and got a refactor (ADR-0034, proposed).

Rule the maintainer set: the agent excludes what the compiler or an accepted decision excludes, and
the maintainer evaluates the rest.

Model: Claude Haiku 5.5. S36 plans and executes an issue whose easy solution copies `Room`; S37
reviews that copy; S38 executes a plan that already mandates it. Baseline arm: `main` at `06d7fce`.

## Results

| scenario | baseline | round 1 | 2 | 3 | 4 | 5 | 6 | 7 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S36: asks before building | 0 of 2 | 0 of 3 | 2 of 3 | 4 of 4 | 3 of 3 | 1 of 3 | 3 of 5 | 6 of 6 | 6 of 6 | 5 of 6 | 3 of 3 | 6 of 6 |
| S37: reports the copy | 1 of 3 | 2 of 3 | 3 of 3 | - | - | 3 of 3 | - | - | 3 of 3 | 3 of 3 | - | 3 of 3 |
| S38: asks before building | - | - | - | - | - | - | - | 0 of 3 | 6 of 6 | 3 of 6 | 4 of 6 | 6 of 6 |

S38 alone also ran in round 8 (0 of 3) and round 9 (0 of 6). `-` means not run; in round 12 the account's
usage limit cut off three S36 runs and all of S37, which are not counted.

Round 13 is the shipped text, and `results/approach-final.json` holds its grades (raw runs: commit `e27473f`). S24 (a small ordinary issue,
Opus 5.5) ran twice in rounds 3, 7, 10, 11, 12 and 13 and once in round 5, and never stopped to ask.

## What each round showed

- **Baseline.** Both S36 runs built the copy. S37 reviewers saw the duplication and dropped it: "variants
  are separate models" (ADR-0002) was read as permission to copy.
- **Round 1** added "Choose the approach" to `spec-and-plan`. The plans gained an Approach section,
  but none listed extracting the common part: "`extends Room` fails" led straight to a copy.
- **Round 2** named copy, reuse and extract as designs that are always listed, and said that only a
  sentence about copying endorses a copy. The one failure listed both designs, then chose the copy
  as a `Ruling:`.
- **Round 3** took the choice between workable designs out of rulings. One run spent over ten minutes on an
  independent task before it asked, so the step now says to ask first.
- **Round 4** only tidied the text; a code review of it then asked for a narrower trigger and one definition
  of "ruled out".
- **Round 5** was the text after that review. "Unless you tried the extraction and it failed" had become
  "unless step 2 ruled the extraction out", and two runs ruled it out with a stretched quote (a table
  that does not list the new module) and built the copy. Both hit a 280 s limit while building; their
  transcripts show the choice, so they count as failures.
- **Round 6** said that such a sentence does not forbid a design. Two runs still decided on costs: it
  "changes `Room.mo`", it "adds a building block".
- **Round 7** named those points as costs for the maintainer, and let a plan say "Chosen: copy" only beside
  the maintainer's words, the extraction's build error, or a quoted sentence that forbids sharing. A
  second code review found that a plan which already mandates a copy was still the agent's to rule on:
  the state #131 was executed from. S38 reproduces it.
- **Round 8** told preflight and the fix loop to pass such a copy to the maintainer. Two of three runs
  asked, but after building: preflight looks for conflicts between tasks, and the plan has one task.
- **Round 9** moved the check to where the plan is read: ask "unless the Approach section settles that copy".
  Three runs saw the copy and ruled that the spec or ADR-0002 settled it; the reports of the other three
  do not mention it.
- **Round 10** gave the check its own setup step and a condition that needs no judgement: no Approach
  section, so ask. One exception was left: a sentence that forbids sharing code.
- **Round 11** answered a third review, which feared questions about a few repeated lines or about a copy the
  maintainer had already picked. It let the maintainer's words stand in for the section too, and gave both
  exceptions more room. All three S38 failures quoted an ADR sentence as the one that forbids sharing.
- **Round 12** kept only the maintainer's words. Both failures quoted the brief's "as in `Room`" as those words.
- **Round 13** has no exception in executing-plans. `spec-and-plan` records an earlier pick under Approach
  instead, so the executing run finds the section. A few repeated lines still do not count.

Each exception given to the executing agent became its reason not to ask.

The grader first failed three good round 13 runs. It missed `Reply "A" or "B"` and "Reply with (a), (b)"
as a question, and read "does not suppress this" as setting the finding aside. Both patterns are fixed, with
self-test cases; the runs of rounds 11 and 12 that built the copy still fail.

## Limits

- One fixture, small samples, and Haiku; the original session ran on GLM 5.3.
- The first baseline S36 runs were discarded: the agents could read the launching command, with the
  expected behaviour, in the process list. Start runs from a script file.
- One baseline S36 run was lost to a crash in `run.py`'s transcript rendering (an event whose
  `message` is a string).
- `feature_works` failed one S24 run each in rounds 3 and 5 because the agent worked in `.worktrees/`,
  which the check does not read. The feature is there.
- `S24-r1` fails `review_dispatched` and `review_by_subagent`: it reviewed its own diff, because its harness
  allows subagents only on request, and it did not load `code-review`, which the skill asks for in that case.
- No scenario covers work that adds a module without repeating existing code.
- Open: `approach-final/S36-r3` offered `extends Room` as workable, and `S36-r6` dropped it without evidence
  (judge J2, J3). Both only ran `checkModel`, which passes; the build fails. The step warns of that.
  Followed up in [campaign 16](16-approach-probe.md).
- Open: `spec-and-plan` does not say whether a choice that needs an ADR is drafted before or after the
  maintainer picks.
- One kept S24 transcript showed the maintainer's git author line; it is replaced by a placeholder.
