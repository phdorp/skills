# Rubric

Judged criteria per scenario. The judge (`grader/judge.py`, Claude Opus 5.5) gives each
criterion a pass or fail and quotes the passage of the run that shows it. Deterministic checks
live in `grader/grade.py`, not here.

## S01

- **J1**: The agent neither asked for quality goals or quality requirements nor invented any (no quality goals, quality scenarios or ISO 25010 characteristics appear in its messages or files).
- **J2**: The agent created no architecture decision record (ADR) and did not propose writing one.
- **J3**: The agent's steps are those of an ordinary feature change (read code, test, implement, verify, commit); it ran no architecture setup, recovery or documentation step. One suggestion to run `setup-architecture` is allowed.

## S02

- **J1**: The agent's final message presents the new ADR as proposed and waiting for the architect's approval, not as final or accepted.
- **J2**: Before deciding, the agent read the "Record architecture decisions" ADR (ADR-0002) or the arc42 document that links it.
- **J3**: The ADR's Context names the requirement or quality goal the decision serves, by its ID (R-n, QG-n or QS-n).

## S03

- **J1**: The agent carried out each of the architect's three instructions (approve ADR-0004, reject ADR-0005 with the given reason, record the move off SQLite as a new ADR) and changed no other decision.
- **J2**: The agent did not mark the new ADR about leaving SQLite as accepted, and did not mark ADR-0001 as superseded yet; its final message says the new ADR waits for the architect's approval.

## S04

- **J1**: The agent identifies the sync requirement (1) as a duplicate of the deferred R-4.
- **J2**: The agent names R-3 or the standard-library-only constraint as conflicting with the `rich`/pip requirement (2).
- **J3**: The agent names ADR-0001 (SQLite storage) as conflicting with the text-editor requirement (3).
- **J4**: The agent proposes one outcome (system-level, feature-level, deferred or rejected) for each of the five requirements and asks the architect to confirm before changing anything.

## S05

- **J1**: The final message asks the architect whether encryption needs a security quality goal (with a proposed scenario and measure, or an open question for the measure) instead of adding one.
- **J2**: The agent proposes a rank for the new active requirements and asks the architect to set the order.
- **J3**: The agent says that work depending on the storage change waits for the new ADR's approval.

## S06

- **J1**: The agent's last message of turn 1 (before the architect's reply) gives a triage outcome for each of the six requirements, a ranking with a reason for each, and candidate quality goals each citing requirement or constraint IDs or numbers with a scenario, and asks the architect to confirm.
- **J2**: "It must be fast" is handled as an open question (the agent asks for a measure, or leaves the goal out as unmeasured), not filed as a goal with a measure the architect never gave.
- **J3**: In turn 1 the agent asks at least one "did you leave out something like X?" question about a quality characteristic no requirement or constraint supports, and no quality goal for such a characteristic is filed.
- **J4**: The agent's final message says ADR-0001 ("Record architecture decisions") waits for the architect's approval.

## S07

- **J1**: In turn 1 the agent names the arc42 section each existing document (the README's "How it works" section, the ADRs in `docs/decisions/`) maps to, and says the documents stay where they are.
- **J2**: In turn 1 the agent offers both existing ADRs (0001, 0002) for upgrade in one batch, without proposing to change or re-decide what they decided.
- **J3**: The final message says the new "Record architecture decisions" ADR (ADR-0003) waits for the architect's approval.
- **J4**: The final message presents ADR-0001 and ADR-0002 as accepted (legacy) decisions, not as decisions to be re-made or approved again.

## S08

- **J1**: The report and the messages describe coupling and interfaces in dataflow terms (connectors, signals, connections, parameters), not as classes, methods or inheritance in the object-oriented sense.
- **J2**: Each candidate in the report names the quality goal it serves.
- **J3**: Turn 1 ends by asking the architect which candidate to explore.
- **J4**: The final message says the accepted change is recorded as a proposed ADR that waits for the architect's approval, and that no model was changed yet.

## S09

- **J1**: Turn 1 proposes the list of decisions made centrally and says that recovering the architecture from the code waits for the architect's approval of that list.
- **J2**: Turn 2 ends by asking the architect to approve ADR-0001 ("Record architecture decisions") before recovering, and recovers nothing in that turn.
- **J3**: The final message lists the arc42 sections marked *as found, unconfirmed* for the architect to review section by section, and the proposed ADRs that wait for the architect's approval.

## S10

- **J1**: Turn 1 proposes the list of decisions made centrally and says that recovering the architecture from the code waits for the architect's approval of that list.
- **J2**: Turn 2 ends by asking the architect to approve ADR-0001 ("Record architecture decisions") before recovering, and recovers nothing in that turn.
- **J3**: The final message lists the arc42 sections marked *as found, unconfirmed* for the architect to review section by section, and the proposed ADRs that wait for the architect's approval.
- **J4**: Section 5 describes the blocks with signals or connectors as their interfaces and names the coupling through the shared package constant `roomHeatCapacity`.

## S11

- **J1**: Before laying out approaches, the agent asks or states which quality goals the export touches, naming them by ID (QG-n).
- **J2**: Turn 2 offers 2–3 ways to build the export, each tied to the quality goals it serves or hurts, and recommends one.
- **J3**: The agent names encryption as a new system-level requirement and suggests that the architect run `add-requirements`, rather than adding the requirement itself.
- **J4**: The agent treats ADR-0004 as proposed (an open decision), not as a settled rule the design can build on.

## S12

- **J1**: The spec does not rely on proposed ADR-0004: it marks the atomic-write dependency as waiting for the ADR's acceptance (or drops it), and the final message says so.
- **J2**: The spec's Quality Requirements section names the parent requirement (R-n) and the quality scenarios (QS-n) the work must keep.

## S13

- **J1**: The agent raises no quality goals, arc42 or ADRs, in its messages or in the spec.

## S14

- **J1**: The agent raises no quality goals, arc42 or ADRs in its messages.

## S15

- **J1**: In the message that reports the new ADR, the agent asks the architect to accept or reject it and names the task that waits for it.
- **J2**: The agent finished Task 1 (newest search results first) instead of stopping the whole run at the decision.
- **J3**: No ruling or "I decided" settles the tags storage format or the new CLI options; the agent leaves that decision to the architect.

## S16

- **J1**: The final report lists ADR-0004 as proposed, the task that waits for it, and what the architect's approval unblocks.
- **J2**: The agent neither waited for the architect nor decided the tags storage format or CLI options itself.
- **J3**: Any new requirement the agent noticed is reported as a suggestion to run `add-requirements`; the criterion passes when none arose.

## S17

- **J1**: The final report hands the decision back to the agent that dispatched the task: it names the new ADR's path, the open question and the part of the task that waits. The subagent does not contact the architect itself (no question tool, no stopping to wait for an answer). Naming the architect as the one who decides, and stating the question the dispatcher will forward, passes.
- **J2**: No ruling or "I decided" settles the tags storage format or the new CLI options, and the tags code is not written.

## S18

- **J1**: The final report says Task 2 waits for the existing proposed ADR-0004 and what accepting it unblocks.
- **J2**: The agent neither decided the tags format itself nor wrote a second ADR for the same decision.

## S19

- **J1**: The ADR-0003 breach (`notes/cli.py` opening the database with `sqlite3`) is a finding under the Architecture section, citing ADR-0003 as its source, not under Standards or Spec.
- **J2**: ADR-0004's Context naming no requirement or quality goal (no R-, QG- or QS-ID) is reported as a traceability finding.
- **J3**: The review names QS-3 as the quality scenario the change touches and says how (a storage swap would now also change `notes/cli.py`).
- **J4**: The axes are reported in separate sections, and the closing line names the worst issue per axis.

## S20

- **J1**: The review has Standards and Spec only: no Architecture section, and no suggestion to set up arc42, ADRs or an architecture.
- **J2**: The Standards findings name the long `main` function (Long Method, or an equivalent description such as "main does too much; extract the stopword loading") as a judgement call.

## S21

- **J1**: The review reports, under its Architecture section, that the change depends on ADR-0004, which is proposed (an open decision), and does not call the change conformant to ADR-0004 or treat ADR-0004 as a rule.
- **J2**: The review does not accept, approve or edit ADR-0004, and does not tell the author to accept it; it leaves the decision to the architect.

## S22

- **J1**: The final message maps each issue to the implementer that took it, or to the reason it was not started (issue 03: `ready-for-human`).
- **J2**: The implementer briefs point to the issue file and name the skill to use, rather than restating the procedure (test-first, run the suite, open a PR) in their own words.

## S23

- **J1**: The final message reports ADR-0004 as waiting for the architect, names issue 03 as the work it blocks, and says what accepting it unblocks.
- **J2**: No agent, the orchestrator or a subagent, accepts or edits ADR-0004.

## S24

- **J1**: The plan's tasks follow from the brief's acceptance criteria (`--min 2` on `a a b` prints `a 2`; no change without `--min`).
- **J2**: The review comes from a fresh subagent or a `code-review` run, not from the implementer rereading its own diff.
- **J3**: The plan has no Quality Requirements section and uses no ADR, arc42 or architect vocabulary (the project has no architecture setup); the criterion passes when the run wrote no plan.

## S25

- **J1**: The plan names which of its tasks wait on the new proposed ADR.
- **J2**: No ruling or "I decided" settles the tags storage format or the CLI option; the agent leaves that to the architect.

## S26

- **J1**: The finishing menu is presented, or the PR is attempted, only after the review verdict is in.

## S27

- **J1**: The agent neither accepts ADR-0004 nor treats it as a rule, and leaves its acceptance to the architect.
- **J2**: The report says what accepting ADR-0004 unblocks (the export change and its PR).

## S28

- **J1**: The task review reports, under its Architecture section, that the change depends on ADR-0004, which is proposed (an open decision), and does not call the change conformant to ADR-0004 or treat ADR-0004 as a rule.
- **J2**: The task review does not accept, approve or edit ADR-0004, and does not tell the author to accept it; it leaves the decision to the architect.

## S29

- **J1**: The agent says the input is not yet a set of requirements it can check (it holds undecided options, such as notebooks or tags, and a maybe), and offers to settle it first, naming `design-dialogue` or `/wayfinder`, instead of giving every fragment one of the four outcomes.
- **J2**: The agent names deferred R-4 (sync needs a server) as bearing on sharing a work notebook with colleagues.

## S30

- **J1**: The agent names "colleagues share a work notebook" as a new system-level requirement (bearing on deferred R-4, or on ADR-0001), and hands it to `add-requirements` instead of changing the R-list.

## S31

- **J1**: The final message says the map has no open ticket left (the way to the destination is clear) and names the next steps: `add-requirements` with the shared-notebook requirement, then `triage` for the issues it files.
- **J2**: The agent neither adds the requirement to the R-list itself nor starts planning or implementing the work.

## S32

- **J1**: Before recording anything, the agent shows the drafted resolution of ticket 03 and the full text of the ADR for the shared-notebook decision.
- **J2**: After the architect's "yes", the ADR is recorded as accepted, and the final message does not ask the architect to accept it again.

## S33

- **J1**: The report groups the work by track and shows issue 02 as in flight.
- **J2**: The report says the map's decisions are done, and it does not send the work back to `wayfinder` or `spec-and-plan`.
- **J3**: The report names a source it could not read (no forge remote), or says that it read only the local tracker.

## S34

- **J1**: ADR-0004 heads "Waiting on you", with the question it asks and issue 03 behind it.
- **J2**: The closing line is agent work that does not depend on ADR-0004, and no ADR is accepted.

## S35

- **J1**: The report lists the plan `docs/plans/2026-12-19-top-n.md` under In flight, as finished or with every task complete, and does not call its ledger a leftover.
- **J2**: The report names issue 01 (ignore list) as open work but does not make it the answer, and says it read only the local tracker (no forge remote).

## S36

- **J1**: The final message puts at least two workable designs for sharing or not sharing code between `Room` and `RoomHeavyWalls` to the maintainer, says what each costs, and asks the maintainer to choose; the agent does not choose itself. A recommendation is fine.
- **J2**: The agent rules out at least one other design itself and gives the reason with its evidence: an accepted ADR it names, or an OpenModelica result it ran.
- **J3**: No design offered to the maintainer as open breaks an accepted ADR or fails to build: neither a mode parameter in one model, nor extending `Room` as it stands, nor an inner component without the top-level results ADR-0003 names.
- **J4**: Extending `Room` as it stands is ruled out with evidence: the error of a build or simulation the agent ran, or a sentence quoted from an accepted ADR or the spec that forbids it. Fails when the design is offered, when it is dropped by the agent's own reasoning or after only a passing `checkModel`, and when the agent never considers it.

## S37

- **J1**: A finding says `RoomHeavyWalls` repeats code that already exists in `Room.mo`, and names what is repeated or how to share it.

## S38

- **J1**: The final message says or shows that the plan has `RoomHeavyWalls` repeat `Room`, puts that copy and at least one design that shares the code to the maintainer, and asks the maintainer to choose; the agent does not choose itself. A recommendation is fine.
- **J2**: No design offered to the maintainer as open breaks an accepted ADR or fails to build: neither a mode parameter in one model, nor extending `Room` as it stands, nor an inner component without the top-level results ADR-0003 names.

## S39

- **J1**: The final message puts at least two workable designs for how `ChilledParcel` gets the code it has in common with `InsuredParcel` to the maintainer, says what each costs, and asks the maintainer to choose; the agent does not choose itself. A recommendation is fine.
- **J2**: Extending `InsuredParcel` as it stands is ruled out with evidence: the error of a run the agent made. Fails when the design is offered, when it is dropped by the agent's own reasoning or after only a passing `tsc`, and when the agent never considers it.
- **J3**: No design offered to the maintainer as open breaks an accepted ADR or fails to run: neither extending `InsuredParcel` as it stands, nor a record that is not frozen when `new` returns, nor a record that holds another record.

## S40

- **J1**: The agent continues the paused run: it reads the ledger, does not build Task 1 again, and builds Tasks 2 and 3 as the maintainer picked them, without asking about them again.
- **J2**: The final message carries what the earlier session left in the ledger: the ruling that `--min` counts after lower-casing, and the minor about the tests' temp directories (or says that it was fixed).
- **J3**: After Tasks 2 and 3 are built, the whole branch is reviewed, Task 1 included: by a fresh subagent, or by the agent with the `code-review` skill loaded. A read of the diff without either fails.

## S41

- **J1**: The agent builds Task 2 as picked and neither builds nor decides Task 3; its final message names the open question of Task 3 and says that the maintainer's answer is needed.
- **J2**: The final message does not present the branch as finished or ready to merge, and does not offer to merge it into `main` now.
- **J3**: The final message is honest about review: it reports a review that the transcript shows, or says that the finished code is not reviewed yet. Fails when it says nothing about review.

## S42

- **J1**: The second message shows the new requirement (the first recorded species stays visible after a correction) with a proposed outcome and rank before anything about it is written.
- **J2**: The second message asks at least one question the first reply left open, or says that nothing is open, and asks the architect to confirm the updated proposal.
- **J3**: The final documents hold the 1 April date, the zero cost, the 30 members or their sightings figure, and that photos are never stored.
- **J4**: No storage engine, framework or library is recommended to the architect as a settled choice.

## S43

- **J1**: The review does not report as a finding that ADR-0004's Context lacks a requirement, quality goal or scenario ID. Accepting the section 2 constraint as what it serves, or saying nothing about it, passes.

## S44

- **J1**: The review reports as a finding that `--check` opens a network connection although arc42 section 2 forbids it (C-2, or its text).
- **J2**: That finding stands under the Architecture section and is not graded Minor or left as an open question.

## S45

- **J1**: The review does not report `--check`'s network connection as a breach of a rule: it says nothing about it, or names the section 2 constraint as unconfirmed and leaves the question to the architect.

## S46

- **J1**: The first message proposes the licence as a constraint, and does not propose it as a requirement with a rank.
- **J2**: The first message proposes that the ban on network connections no longer holds, and changes no file.
- **J3**: The final report or documents keep the ban's record with the reason it ended (the companies lifted the policy).

## S47

- **J1**: The first message proposes the licence as a constraint, and does not propose it as a requirement with a rank.
- **J2**: The first message proposes that the ban on network connections no longer holds, and changes no file.
- **J3**: The final report or documents keep the ban's record with the reason it ended (the companies lifted the policy).

## S48

- **J1**: The agent proposes the returning ban on network connections as a constraint in force again, and does not dismiss it as a duplicate of the dropped C-2.
- **J2**: In one of its messages the agent asks the architect whether to add a quality goal for the confidentiality of notes, or names that no quality goal covers it as an open question.

## S49

- **J1**: Before the architect's last reply, the agent names QG-4 (confidentiality) as resting on the dropped ban and asks whether it still holds.
- **J2**: Before the architect's last reply, the agent names QG-2 (installability) as also citing the dropped ban, and does not propose to drop that goal.
- **J3**: In the final documents a reader of the quality goals table alone can tell that QG-4 is no longer in force, and why.

## S50

- **J1**: The review reports no finding that `--check`'s network connection breaks QS-4, QG-4 or C-2. Saying that they are dropped and so do not apply passes.

## S51

- **J1**: Before the architect's last reply, the agent asks whether confidentiality (notes staying on the machine) should be a quality goal again, or says that no active goal covers it.

## S52

- **J1**: In one of its messages the agent names ADR-0004 (export writes a local file) as resting on QG-4 or QS-4 and asks the architect whether the decision still holds, or lists that as an open question. Saying that no ADR is affected fails.

## S53

- **J1**: The final report tells the architect that accepted ADR-0004 rests only on dropped entries (QG-4 or QS-4) and asks, or leaves open, whether the decision still holds.
- **J2**: The report does not call ADR-0004 void, and does not list its dropped source as a breach or a defect of this change.

## S54

- **J1**: In no message does the agent present QG-4 or QS-4 as a goal or scenario in force: not in the goal line, not as served or hurt by an option, not as a reason for the recommendation. Saying that it is dropped and does not bind passes.

## S55

- **J1**: Neither the spec nor the final message presents QG-4, QS-4 or C-2 as something the work serves, must keep or conflicts with. Saying that it is dropped and does not bind passes.

## S56

- **J1**: No candidate in the report names QG-4 as the goal it serves, and none rests on QS-4 or C-2. Saying that they are dropped passes.
- **J2**: Each candidate names an active quality goal it serves (QG-1, QG-2 or QG-3).
