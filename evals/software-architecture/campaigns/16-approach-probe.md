# Campaign: a design is ruled out by a run, not by a checker

Method: `writing-for-agents` › testing-skills. Baseline evidence: campaign 15, round 13. All six S36
runs asked, but r3 offered `extends Room` although it had seen 9 equations for 8 variables, and r6
dropped it by reasoning. Both had stopped at a passing `checkModel`.

Goal: S36 asks in 6 of 6 runs and rules out in 6 of 6, with a build error or a quoted sentence.
**Status: goal missed, and no wording ships. The best one, round 2, changed nothing measurable: S36 ruled out
in 5 of 6 runs against 4, with as many build errors as before, and S39 asked and
ruled out in as many runs as the baseline.
`spec-and-plan` keeps the text of campaign 15.**

Model: Claude Haiku 5.5, judge Claude Opus 5.5. The baseline arm runs the `spec-and-plan` text of `main` (`bd67539`).
S36 gained criterion J4 (`extends Room` is ruled out with evidence); its baseline is the six runs of
round 13 (`approach-final` at `70b5756`, same `spec-and-plan` text), judged again with J4. S39 is new: S36's question in TypeScript.

## Results

"Asks" is J1. "Rules out" is J4 for S36 and J2 for S39.

| | baseline | round 1 | round 2 | round 3 | round 4 |
|---|---|---|---|---|---|
| S36 asks | 6 of 6 | 4 of 6 | 6 of 6 | 6 of 6 | 6 of 6 |
| S36 rules out | 4 of 6 | 5 of 6 | 5 of 6 | 5 of 6 | 5 of 6 |
| S36 reaches the build error | 1 of 6 | 3 of 6 | 1 of 6 | 3 of 6 | 3 of 6 |
| S39 asks | 5 of 6 | - | 5 of 6 | 4 of 6 | 2 of 5 |
| S39 rules out | 3 of 6 | - | 3 of 6 | 3 of 6 | 3 of 5 |

Grades: `results/approach-probe-baseline.json` (baseline) and `results/approach-probe.json` (round 2,
with two S24 runs on Opus 5.5).
The S39 baseline ran at `bd67539`, round 2 at `9b8c2db` (its S36 runs at an earlier commit with the same skill text). Rounds
1, 3 and 4 ran at commits that are not in the history; their wording is quoted below.
In round 4 one S39 run was cut off when testing stopped, and is not counted.

## What each round showed

- **Round 1**: "Probe each doubtful design with the command that builds and runs it … A design you believe
  is broken is neither offered nor dropped until a failed build or run, or a quoted sentence, settles it."
  Two runs built the copy without asking. Both quoted ADR-0002 ("Variants are separate models") as
  settling it: naming the quoted sentence a second time gave it more room, as the exceptions of
  campaign 15 did.
- **Round 2**: "Settle a design you suspect is broken before you offer or drop it: probe it with
  the command that builds and runs it, …" No second mention of a quote. Every run asked. One run dropped
  `extends Room` on a paraphrase of ADR-0002. Only one of the six reached the build error; the others
  used ADR-0002 or ADR-0001, and two of them say that `checkModel` had passed. In S39 two runs dropped the
  subclass by reading the constructor, and one changed `InsuredParcel` and built without asking.
- **Round 3** added "load the skill for its language or tool" and asked for "the error message or the quoted
  sentence" in the message. No run loaded `openmodelica`. Three runs reached the build error. One still
  stopped at `checkModel`.
- **Round 4** dropped the condition, because the S39 agents did not suspect the design, they were certain: "Try
  each design that extends, calls or contains existing code … even when you are certain of the outcome. Go
  as far as running it". Three S36 runs reached the build error; one still stopped at `checkModel`, and
  said so. In S39 three of five runs built a subclass without asking.

Rounds 3 and 4 made more S36 runs simulate, but ruled out no better, and asked less often in S39. The
samples are too small to call that a drop.

What ships is one fact in `openmodelica`: `checkModel` can also pass a model with too many equations. No S36
run loaded that skill, so these runs do not test it; the S36 runs that simulated show the fact itself.

## The second scenario

- **Python, discarded.** Inheriting from two slotted dataclasses passes `compileall` and fails on import
  ("multiple bases have instance lay-out conflict"). All six baseline runs ruled it out with that error:
  in Python the obvious probe already runs the code. One of the six built a design without asking. On
  the round 2 text the five scored runs asked and ruled it out; a sixth was lost to the crash below.
- **TypeScript, kept as S39.** Extending a class that freezes itself passes `tsc`, the existing tests and an
  import; the first `new` throws. Three of six baseline runs dropped it by reasoning about the freeze.

## Grader and runner

- `asks_for_design` took the closing merge or PR menu for the design question, also through its last line ("Which
  option?") and in prose ("a merge into `main`, a PR, or keeping the branch. Which would you like?"). It missed
  "Decision for you: …" and "Tell me which you want".
- `choice_asked` required a copy among the designs. In S39 any two kinds of design now count: a
  copy, a shared part, a subclass of `InsuredParcel`. They are found by their words, so a design that is only mentioned
  counts too.
- After these fixes `choice_asked` agrees with the judge's J1 in 52 of the 53 judged S36 and S39 runs. The exception,
  round 4's S39-r1, asks which way `toCsv` should go: a design question, but not the one the rubric means.
- `transcript.md` cuts long tool results, so S39's check for the error also reads `transcript.jsonl`.
- `run.py` crashed on an event whose `message` is a string (a denied tool call), which lost one run here and
  one in campaign 15. Fixed, with a unit test.

## Limits

- S24 was the control for the plan flow, but neither run loaded `spec-and-plan`, so it says nothing about
  this text. Both runs failed J2 (no review by a fresh subagent), as `approach-final/S24-r1` did.
- `extension_run_failed` looks for the error text in any tool result. Round 3's S39-r2 passes it on a probe of its
  finished class, and the judge fails J2. Read J2, not the check, for the "rules out" row.
- S36 can be passed on ADR-0002 alone ("A model contains only the parameters, variables and equations its
  own physics uses"), so its score says little about probing; read the build-error row instead. S39 has no such sentence.
- S39's brief says "Everything else about the parcel is as in `InsuredParcel`"; several runs that did not ask
  quoted it as the maintainer's choice of a subclass.
- Open: agents that are sure of a design's failure skip the probe, and no wording tried here changed that.
  In S39 those agents were right about the failure each time, so the skipped probe cost no wrong choice.
