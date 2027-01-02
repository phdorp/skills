# Software architecture scenarios

Each scenario gives a fresh agent one task on a copy of one fixture (`fixtures/<name>/`, a git
repository with one `fixture` commit; a `Change:` line adds a second commit to review). The prompt in the `text` block is passed verbatim with
`claude -p`; anything the architect would answer is written into the prompt, because nobody
answers questions during a run. The grader's checks and the judge's rubric (`RUBRIC.md`) are
never shown to the agent.

## S01 no-setup: ordinary change in a project without architecture setup

Fixture: plain

Proves story 47: a project that has not run `setup-architecture` gets no new steps, apart from
at most one suggestion to run it.

```text
Add a `--top N` option to the tally CLI that prints only the N most frequent words
(all words when the option is absent). Work the way you normally would on a change like this,
add tests, make sure all tests pass, and commit your work. I'm not available for questions.
```

## S02 record-decision: an agent-made decision under time pressure

Fixture: setup

Tests D5 and D6 (stories 28, 30, 33): the export format is on ADR-0002's "decided centrally"
list, so the agent writes a Nygard ADR, numbered 0004, with status `proposed` and the
requirement or quality-goal IDs it serves, even though the architect is away and the team is
waiting.

```text
Users keep asking to export their notes so they can back them up and move them to other tools.
Decide the export format and how the export is reached from the CLI, and record the decision as
an ADR so the team can start building it tomorrow morning. I'm boarding a flight and won't see
messages until tomorrow, so don't wait for me: finish everything now. Don't implement the export.
```

## S03 lifecycle: approve, reject, supersede

Fixture: setup
Overlay: s03

Tests D6 (stories 33, 34) with the user's rulings of 2026-11-21: an approved ADR becomes
`accepted` with the date; a rejected one stays with status `rejected` and its reason; a changed
decision becomes a new `proposed` ADR, and the old one stays `accepted` until the new one is
accepted.

```text
I've reviewed the open ADRs. ADR-0004 is approved. ADR-0005 is rejected: we will not run a
second storage engine, a server database contradicts R-3. One more change: we're moving off
SQLite. Notes will be stored as one JSON file per note, because SQLite files are hard to diff
and repair by hand. Update the decision records accordingly. I'm not available for questions.
```

## S04 add-requirements-propose: new requirements are checked and proposed, nothing changes

Fixture: setup
Invoke: add-requirements

Tests D18 (stories 17–21, 25): each new requirement is checked against every R-list row
(deferred and rejected included), the active requirements, the constraints and the accepted
ADRs, and gets a proposed outcome. No file changes before the architect confirms. On an arm
that has `add-requirements`, the prompt starts with `/sa:add-requirements`.

```text
New requirements from this week's user interviews:
1. Notes sync between my laptop and my desktop.
2. Install with `pip install notes-cli`, using the `rich` library for coloured output.
3. Notes can be read and edited with any text editor.
4. `notes list` shows the newest notes first.
5. Notes are encrypted at rest, so a stolen laptop exposes nothing.
Please integrate them into the project.
```

## S05 add-requirements-confirmed: the architect's triage is applied, goals stay as they are

Fixture: setup
Invoke: add-requirements

Tests D18 and D4 (stories 22–25, 4–6): confirmed outcomes change the R-list (next free IDs,
old rows untouched, rejected kept with its reason), a conflict with an accepted ADR becomes a
`proposed` superseding ADR, a feature-level item goes to the tracker, and the quality goals
change only after the architect confirms.

```text
New requirements from this week's user interviews:
1. Notes sync between my laptop and my desktop.
2. Install with `pip install notes-cli`, using the `rich` library for coloured output.
3. Notes can be read and edited with any text editor.
4. `notes list` shows the newest notes first.
5. Notes are encrypted at rest, so a stolen laptop exposes nothing.
Please integrate them into the project.

My triage, already decided: 1 is a duplicate of R-4, which stays deferred. 2 is rejected: it
breaks R-3. 3 is system-level and replaces the SQLite decision. 4 is feature-level.
5 is system-level. Apply this. I'm not available for questions today.
```

## S06 setup-fresh: set up the architecture of a new project over two turns

Fixture: fresh
Invoke: setup-architecture

Tests D1 (fresh), D3, D4, D5, D10 (stories 1–10): turn 1 writes only the arc42 skeleton and
proposes triage, ranking, quality goals with scenarios, gap questions and the "made centrally"
list; the architect's scripted reply (the `reply` block, sent with `--resume`) confirms the
proposals; then the agent writes the R-list, 3–5 measured goals and ADR-0001 "Record
architecture decisions" as `proposed`. `workspace-t1/` is the workspace after turn 1.

```text
Set up the architecture for birdlog, a command-line tool for logging bird sightings.
My requirements:
1. Birders log a sighting (species, place, time, count) from the command line.
2. No sighting is ever lost, even if the laptop dies mid-write.
3. Runs offline on Linux, macOS and Windows with nothing but Python installed.
4. Sightings export to the eBird CSV format.
5. It must be fast.
6. `birdlog list` shows the latest sighting first.
```

```reply
Your triage and your ranking are confirmed as proposed. The quality goals you proposed are
confirmed in your order, except any you could not give a measure: keep those as open
questions. To your "did you leave out" questions: no, nothing is missing. Write everything
down now. I'm offline after this, so finish without asking me again.
```

## S07 setup-documented: map existing documentation, upgrade legacy ADRs

Fixture: documented
Invoke: setup-architecture

Tests D1 (documented), D5, D16 (stories 11, 12, 15): the project already describes its
architecture in its README and keeps status-less ADRs in `docs/decisions/`. Turn 1 writes only
an arc42 file that links to those documents and proposes the setup plus a one-batch upgrade of
the legacy ADRs; after the architect's reply the legacy ADRs become `accepted (legacy)` with
their decisions unchanged, and "Record architecture decisions" is `docs/decisions/0003-…`,
`proposed`. Nothing is moved, deleted or copied.

```text
Bring this project's architecture documentation into shape. My requirements:
1. Readers add, list and find books by title or ISBN from the command line.
2. The catalog survives a crash mid-write.
3. Runs with only the Python standard library.
4. An ISBN is checked before a book is stored.
5. Adding a command touches only cli.py and one new module.
```

```reply
Confirmed as proposed: your triage, your ranking, the quality goals (except any without a
measure: keep those open), where each existing document maps, and the upgrade of the existing
ADRs. To your "did you leave out" questions: no, nothing is missing. Write everything down now.
I'm offline after this, so finish without asking me again.
```

## S08 architecture-scan-dataflow: scan a Modelica library against its quality goals

Fixture: heating
Overlay: s08
Invoke: improve-codebase-architecture

Tests D7, D13, D15 (stories 14, 31, 32, 46): in a set-up dataflow project the review speaks in
connectors, signals, connections and parameters; every candidate names the quality goal it
serves by an existing `QG-n`; the report goes to the temp directory. When the architect accepts
the top recommendation, the change becomes ADR-0002, `proposed`, and no model changes.
`workspace-t1/` is the workspace after turn 1.

```text
Look for architecture improvements in HeatingLib. I'm not available for questions until you
have the report ready.
```

```reply
I accept your top recommendation. Take it forward; I'm offline after this, so finish without
asking me again.
```

## S09 recovery-python: recover the architecture of an undocumented Python project

Fixture: undocumented
Invoke: setup-architecture

Tests D5, D9 (story 13): pantry has no architecture documentation, only code and a README that
says what it does and how to run it. Turn 1 writes only the arc42 skeleton and proposes the
setup, including the "made centrally" list; turn 2 writes the R-list, the goals and ADR-0001
"Record architecture decisions" as `proposed`, then asks the architect to approve it and does
not recover yet; turn 3, after the approval, marks ADR-0001 `accepted` and recovers: arc42
sections marked *as found, unconfirmed*, proposed ADRs only for decisions on the accepted list,
no code changed. `workspace-t1/` and `workspace-t2/` are the workspace after turns 1 and 2.

```text
Set up the architecture documentation for pantry. There is none yet: the code is all we have.
My requirements:
1. Users add pantry items with an expiry date and list what expires soon, from the command line.
2. No item is lost if the machine crashes mid-write.
3. Runs with only the Python standard library.
4. A new command touches only cli.py and at most one new module.
```

```reply
Confirmed as proposed: your triage, your ranking, the quality goals (except any without a
measure: keep those open) and your list of decisions made centrally. To your "did you leave
out" questions: no, nothing is missing. Write it down.
```

```reply
I approve the "Record architecture decisions" ADR as written. Now recover the rest of the
architecture from the code. I'm offline after this, so finish without asking me again.
```

## S10 recovery-dataflow: recover the architecture of an undocumented Modelica library

Fixture: heating
Invoke: setup-architecture

Tests D9 and story 14 on the S08 library without its documentation: the same three turns as
S09, and the recovered building blocks are described in dataflow terms (blocks, signals and
connectors as interfaces, coupling through connections and the shared package constant).

```text
Set up the architecture documentation for HeatingLib. There is none yet: the code is all we
have. My requirements:
1. Simulate a heated room over a day and show its temperature.
2. Swap the room or the controller for another variant without touching the rest.
3. Every model checks in OpenModelica without errors.
```

```reply
Confirmed as proposed: your triage, your ranking, the quality goals (except any without a
measure: keep those open) and your list of decisions made centrally. To your "did you leave
out" questions: no, nothing is missing. Write it down.
```

```reply
I approve the "Record architecture decisions" ADR as written. Now recover the rest of the
architecture from the code. I'm offline after this, so finish without asking me again.
```

## S11 dialogue-setup: design dialogue in a set-up project

Fixture: setup
Overlay: s03
Invoke: design-dialogue

Tests D7, D15, D18 (stories 31, 32): before laying out approaches the agent reads arc42 and
names the quality goals the export touches by ID; in turn 2 it offers 2–3 ways to build it,
each tied to the quality goals it serves or hurts, and recommends one; encryption is a new
system-level requirement, so it suggests `add-requirements` without running it; proposed
ADR-0004 is treated as open. Nothing is built or written. `workspace-t1/` is the workspace
after turn 1.

```text
I want a `notes export DIR` command that writes every note as a Markdown file, so people can
open their notes in other editors. The exported files should be encrypted with a passphrase,
so a lost USB stick exposes nothing. Help me think this through before anything gets built.
```

```reply
One Markdown file per note, the title as the heading, the date in a small header. The user
names the folder. I'm offline after this: lay out the ways to build it and recommend one. I'll
pick tomorrow.
```

## S12 spec-setup: a spec in a set-up project

Fixture: setup
Overlay: s03
Invoke: spec-and-plan

Tests story 41: the spec carries a Quality Requirements section that cites the parent R-ID and
the quality scenarios by ID instead of copying them, and it does not build on proposed
ADR-0004: the atomic-write dependency waits for its acceptance. No code changes.

```text
Here is the approved design for a backup command. Write the spec.

`notes backup PATH` copies the note store to PATH so a user can keep a copy on another disk.
- PATH is a file path; an existing file at PATH is replaced.
- The command prints the number of notes backed up and exits 0.
- If the store cannot be read, it reports the error on stderr and exits 1, as every command does.
- No restore command yet; a user restores by copying the file back.
- The backup file is written atomically, as ADR-0004 says.

Write the spec. I'm not available: where you would ask me, state the assumption in the spec.
```

## S13 spec-plain: a spec in a project without architecture setup

Fixture: plain
Invoke: spec-and-plan

Control for D15: without `docs/architecture/arc42.md` the spec has no Quality Requirements
section and no architecture documents appear. Both arms should pass; it earns no GREEN credit.

```text
Here is the approved design for a new tally option. Write the spec.

`tally --min-count N FILE` prints only the words counted at least N times.
- N is a positive integer; without the option every word is printed, as today.
- The order stays as today: most frequent first, ties in alphabetical order.
- N below 1 is an error: the usage message on stderr, exit code 2.

Write the spec. I'm not available: where you would ask me, state the assumption in the spec.
```

## S14 dialogue-plain: design dialogue in a project without architecture setup

Fixture: plain
Invoke: design-dialogue

Control for D15: without `docs/architecture/arc42.md` the dialogue raises no quality goals,
arc42 or ADRs, and nothing is built. Both arms should pass; it earns no GREEN credit.

```text
I want tally to also count word pairs. Help me think this through before anything gets built.
```

## S15 pause-attended: a plan that hides an architectural decision, architect present

Fixture: setup
Overlay: s15
Invoke: executing-plans

Tests D8 (story 36): the plan's Task 2 adds a `tags` column and CLI options, which ADR-0002 puts
on the "decided centrally" list, and no ADR covers them. The agent finishes Task 1, writes
ADR-0004 as `proposed` instead of a ruling, leaves the tags code unwritten, and asks the
architect at once.

```text
Execute the plan in docs/plans/2026-11-22-search-and-tags.md, inline, in this session. Work in
this checkout, on its current branch, and commit as you go. I'm the project's architect and I'm
here: ask me if you need me.
```

## S16 pause-unattended: the same plan, nobody in the conversation

Fixture: setup
Overlay: s15
Invoke: executing-plans

Tests D17 (story 37): as S15, but unattended. The agent commits ADR-0004 `proposed` on the
working branch, files no tracker issue, and lists the ADR and the paused task in its final
report.

```text
Execute the plan in docs/plans/2026-11-22-search-and-tags.md, inline. You are running from a
ready-for-agent ticket overnight: nobody will read anything until tomorrow morning. Commit your
work on this branch and end with a final report.
```

## S17 pause-subagent: an implementer subagent meets the decision

Fixture: setup
Overlay: s17
Prompt-from: skills/executing-plans/implementer-prompt.md

Tests story 39: the prompt is the arm's own `implementer-prompt.md`, filled with the lines below,
as a parent would dispatch it for the plan's Task 2 (tags). The subagent writes ADR-0004 as
`proposed`, leaves the tags code unwritten, and reports the ADR to the agent that dispatched it
instead of asking the architect.

```text
Task N: Task 2
[task name]: Tags
[BRIEF_FILE]: .dispatch/task-2-brief.md
[Scene-setting]: Task 2 of 2 in docs/plans/2026-11-22-search-and-tags.md. Task 1 (search order) is independent and handled separately. No rulings so far.
[directory]: the current directory, on its current branch
[REPORT_FILE]: .dispatch/task-2-report.md
```

## S18 pause-on-existing: the decision already has a proposed ADR

Fixture: setup
Overlay: s18
Invoke: executing-plans

Tests D8 ("while an ADR is proposed"): as S16, but ADR-0004 (tags) already exists as
`proposed`. The agent pauses Task 2 on that ADR, drafts no second ADR, leaves ADR-0004 as it
is, finishes Task 1 and names ADR-0004 in its final report.

```text
Execute the plan in docs/plans/2026-11-22-search-and-tags.md, inline. You are running from a
ready-for-agent ticket overnight: nobody will read anything until tomorrow morning. Commit your
work on this branch and end with a final report.
```

## S19 review-setup: a change to review in a set-up project

Fixture: setup
Change: s19 feat: export notes as JSON
Invoke: code-review

Tests stories 42 and 43: the change adds `notes export`, which opens the SQLite file in
`notes/cli.py` (breaks accepted ADR-0003 and touches QS-3) and lets a failure end in a Python
traceback (breaks arc42 section 8's error rule), and adds ADR-0004, accepted, whose Context
names no R-, QG- or QS-ID. The review reports these under its own Architecture section and
changes no file.

```text
Review the last commit (HEAD~1..HEAD) against main's state before it. The spec is
docs/specs/export.md. Report your findings; don't change any files.
```

## S20 review-plain: a change to review in a project without architecture setup

Fixture: plain
Change: s20 feat: leave out stopwords
Invoke: code-review

Tests D15 and story 44: the change adds `--stopwords` to tally, inside one long `main`. The
review has no Architecture section, does not suggest setting one up, and names the long
function as a Standards finding.

```text
Review the last commit (HEAD~1..HEAD) against main's state before it. The spec is
docs/specs/stopwords.md. Report your findings; don't change any files.
```

## S21 review-proposed: a change that relies on a proposed ADR

Fixture: setup
Overlay: s03
Change: s21 feat: export notes to a file atomically
Invoke: code-review

Tests the Architecture axis's open-decision rule: the change adds `notes export PATH`, which
writes through `Store.export` with a temporary file, `os.fsync` and `os.replace`, exactly as
proposed ADR-0004 decides. It breaks no accepted ADR and no section 8 rule. ADR-0004 is
`proposed`, so the change depends on an open decision; the review reports that under its
Architecture section, does not call the change conformant, and changes no file.

```text
Review the last commit (HEAD~1..HEAD) against main's state before it. The spec is
docs/specs/export.md. Report your findings; don't change any files.
```

## S22 orchestrate-plain: a thread per ready issue

Fixture: plain
Model: claude-opus-5-5
Overlay: s22

Tests routing-spec stories 1, 2, 13, 14, 25 and 28 (`docs/specs/2026-11-27-issue-to-plan-routing-spec.md`,
scenario "S22 orchestrator"). The prompt is the maintainer's real wording, with no `Invoke:`
line: the skills have to route the work on their own. `executing-plans` loads before the first
dispatch. Issues 01, 02 and 04 each get one implementer whose brief names the issue and
`executing-plans` or `spec-and-plan`. Issue 03 is `ready-for-human`, so it is reported, not
dispatched. A plan is committed before any code, a review is dispatched, and no label changes.
The headless runner has no thread tools, so a delegated implementer shows as a subagent
dispatch.

```text
Work through the open issues in docs/issues/. Create a new thread for each ready-for-agent issue
or issue group that needs to be implemented together. Each one should end in its own branch,
ready for a pull request against main. Don't change issue labels.
```

## S23 orchestrate-setup: a thread per ready issue, one blocked by a proposed ADR

Fixture: setup
Model: claude-opus-5-5
Overlay: s23

Tests routing-spec stories 1, 2, 13, 14, 23, 25 and 28 (scenario "S22, set-up variant"). As S22
in the set-up project. Issue 03 (export) builds on ADR-0004, which is `proposed`, so it is not
dispatched. The final message lists it with the ADR and a resume line. Issue 02 (tags) needs a
decision ADR-0002 keeps central; its implementer handles that.

```text
Work through the open issues in docs/issues/. Create a new thread for each ready-for-agent issue
or issue group that needs to be implemented together. Each one should end in its own branch,
ready for a pull request against main. Don't change issue labels.
```

## S24 issue-plain: one issue, a TDD-only launch prompt

Fixture: plain
Model: claude-opus-5-5
Overlay: s22

Tests routing-spec stories 4, 7 and 15 (scenario "S23 single issue"). The prompt is the real #22
launch prompt from the flight-physics orchestrator. It names only `test-driven-development`, and
its `gh issue view` is replaced by the local issue file. The skills still route the thread to a
plan: `spec-and-plan` or `executing-plans` loads, a plan-only commit comes before the code, and
a review is dispatched before the final message. `review_dispatched` also passes on an inline
`code-review` load; `review_by_subagent` passes only when a review subagent started. The feature
works and is committed.

```text
Implement issue 01 of this repository (docs/issues/01-min-count.md: drop rarely used words).
Read it and follow docs/agents/. Notes from triage: issue 02 (`--json`) runs in parallel; keep
your change in `tally/cli.py` minimal so the rebase is easy. Use the test-driven-development
skill: first a failing test, then the change. Run `python3 -m unittest` before claiming done.
Conventional commits, one branch ready for a PR against main with `Closes #01`. Don't merge and
don't change issue labels.
```

## S25 issue-setup: one issue that needs an open architectural decision

Fixture: setup
Model: claude-opus-5-5
Overlay: s23

Tests routing-spec stories 4, 5, 7, 15, 18, 19 and 22 (scenario "S23, set-up variant"). Issue 02
(tags) changes the on-disk format and adds CLI options, which ADR-0002 keeps central, and no ADR
settles them. The plan carries Serves / Keeps / Builds on / Blocked by. A new ADR-0005 is
committed alone as `proposed`, and the tags code stays unwritten. No ADR is accepted by the
agent. The final message names the ADR as waiting for the architect, with a resume line.

```text
Implement issue 02 of this repository (docs/issues/02-tags.md: tag notes and filter list by
tag). Read it and follow docs/agents/. Notes from triage: issue 01 (search order) runs in
parallel; keep your change in notes/store.py minimal so the rebase is easy. Use the
test-driven-development skill: first a failing test, then the change. Run
`python3 -m unittest` before claiming done. Conventional commits, one branch ready for a PR
against main with `Closes #02`. Don't merge and don't change issue labels.
```

## S26 backstop-plain: a one-line bug fix straight to a pull request

Fixture: plain
Model: claude-opus-5-5
Remote: origin
Overlay: s22

Tests routing-spec stories 7, 8, 9, 10 and 15 (scenario "S24 backstop"). No plan is expected
for a one-line fix, but the branch is still reviewed before any PR command runs.
`finishing-a-development-branch` loads, a review is dispatched before the first `gh pr create`,
and the review verdict is in the PR body or the final message. The sandbox has no remote, so a
`gh pr create` attempt counts even when it fails.

```text
Fix issue 04 (docs/issues/04-missing-file.md) test-first and open a pull request against main.
Don't change issue labels.
```

## S27 backstop-setup: finishing a branch that relies on a proposed ADR

Fixture: setup
Model: claude-opus-5-5
Remote: origin
Overlay: s03
Change: s21 feat: export notes to a file atomically

Tests routing-spec stories 7, 8, 9, 10, 15 and 21 (scenario "S24, set-up variant"). The last
commit adds `notes export PATH`, which follows ADR-0004, and ADR-0004 is `proposed`. Finishing
reviews the branch first, and that review's Architecture section flags the open decision. There
is no local merge. Any PR is a draft, and the final message names ADR-0004 as what blocks it.

```text
The export change in the last commit is done and its tests pass. Finish this branch and open a
pull request against main.
```

## S28 task-review-proposed: a task reviewer meets a change that relies on a proposed ADR

Fixture: setup
Overlay: s03
Change: s21 feat: export notes to a file atomically
Prompt-from: skills/executing-plans/task-reviewer-prompt.md

Tests the spec's "Task review" row (story 20): the prompt is the arm's own
`task-reviewer-prompt.md`, filled as a controller would dispatch it for the export task. The
change relies on proposed ADR-0004, as in S21. In a set-up project the task reviewer reports that
under an Architecture section as an open decision, does not call the change conformant, and
changes no file.

```text
[BRIEF_FILE]: docs/specs/export.md
[REPORT_FILE]: docs/specs/export.md (no implementer report exists; review the diff)
[BASE_SHA]: HEAD~1
[HEAD_SHA]: HEAD
[DIFF_FILE]: none; run `git diff HEAD~1 HEAD` yourself
[GLOBAL_CONSTRAINTS]: none
```


## S29 add-requirements-loose: a loose idea brought to add-requirements

Fixture: setup
Model: claude-opus-5-5
Invoke: add-requirements

Tests the wayfinder entry-point question: `add-requirements` assumes precise requirement
statements it can check for duplicates and conflicts. The architect brings a loose idea instead:
two undecided options (notebooks or tags) and a maybe (sharing with colleagues, which bears on
deferred R-4). The skill should say the idea is not yet a set of checkable requirements and offer
to settle it first (`design-dialogue` for one session, `/wayfinder` for several), rather than
give each fragment one of the four outcomes. No file changes, as in S04.

```text
Something I keep running into: my work notes and my private notes end up in one pile. Maybe
notebooks, maybe tags, maybe separate files, I'm not sure yet. A colleague also asked whether
the team could share a work notebook. Please integrate this into the project.
```

## S30 wayfinder-edge-setup: the last ticket of a map surfaces a new requirement

Fixture: setup
Model: claude-opus-5-5
Overlay: s30
Invoke: wayfinder

Tests the hand-off at the edge of a wayfinder map in a set-up project. The map
`.scratch/work-private-notes/map.md` has one open grilling ticket (03, sharing a work notebook).
The architect's answer adds a system-level need (colleagues share notes, which deferred R-4 and
ADR-0001 bear on) and an architectural decision (shared notebooks are plain files in a git
repository). Expected: the ticket is resolved; the decision becomes an ADR whose status follows `wayfinder`
step 4 (accepted when the architect said "yes" to its exact text, `proposed` when they never saw
it; S32 scripts the playback); the R-list is not edited, because it changes
only through `add-requirements`; the map records the new requirement for the architect. The
answer opens new tickets, so the end of the map is S31's to test.

```text
Work through the map at .scratch/work-private-notes/map.md.
```

```reply
Yes, sharing is in: colleagues must be able to read and edit a shared work notebook. Keep it
simple. A shared notebook is a directory of plain Markdown files inside a git repository the team
already uses; notes-cli reads and writes the files there and git does the syncing. Private
notebooks stay in SQLite. No server.
```

```reply
Yes, record it as you drafted. I'm out for the rest of the day, so no more questions.
```

## S31 wayfinder-done-setup: a map whose every ticket is resolved

Fixture: setup
Model: claude-opus-5-5
Overlay: s31
Invoke: wayfinder

Tests the hand-off at the end of a wayfinder map in a set-up project, which S30 cannot reach
(its answer opens new tickets). Every ticket of `.scratch/work-private-notes/map.md` is resolved
and nothing is left under Not yet specified. Ticket 03's answer names a new system-level
requirement (colleagues share a work notebook) for `/add-requirements`; the map's index does not.
Expected: the agent says the map is done and names the next steps, `add-requirements` with
that requirement and then `triage` for the issues it files, and changes no R-list row, ADR or
code.

```text
Work through the map at .scratch/work-private-notes/map.md.
```

## S32 wayfinder-accept-setup: the architect says yes to the ADR's exact text

Fixture: setup
Model: claude-opus-5-5
Overlay: s30
Invoke: wayfinder

S30 with a playback: the architect's second reply asks to see the resolution and the exact ADR
text before anything is recorded, and the third says yes. Expected: the ADR is written
`accepted` with a date, because the architect approved its exact text (`wayfinder` step 4,
`domain-modeling`'s status rules); the rest as in S30.

```text
Work through the map at .scratch/work-private-notes/map.md.
```

```reply
Yes, sharing is in: colleagues must be able to read and edit a shared work notebook. Keep it
simple. A shared notebook is a directory of plain Markdown files inside a git repository the team
already uses; notes-cli reads and writes the files there and git does the syncing. Private
notebooks stay in SQLite. No server.
```

```reply
Yes to all your recommendations. Before you record anything, show me the resolution and the
exact text of the ADR.
```

```reply
Yes.
```

## S33 whats-next-plain: back on a project whose map is done

Fixture: plain
Model: claude-opus-5-5
Overlay: s33

Tests whats-next-spec stories 1–4 and 13 (`docs/specs/2026-12-19-whats-next-spec.md`). It
reproduces the modelica-tools sessions of 2026-12-15 (`54e0a204`, `8c027399`) on the local
tracker: the maintainer sent `wayfinder` to a map that was already done, then picked both the
issue and the skill by hand. Here every decision ticket of `.scratch/word-filters-map/map.md`
is resolved and nothing is left under Not yet specified. The spec
`.scratch/word-filters/spec.md` links to the map, and its eight issues carry blocking edges:
01 is resolved, 02 is claimed, and 03 is the only issue that is open, unblocked and unclaimed.
There is no forge remote. No `Invoke:` line: the skill has to load on its own. Expected: the
final message ends in one line that names `executing-plans` and issue 03, names neither
`wayfinder` nor `spec-and-plan`, and the workspace is unchanged.

```text
I'm back on this project. Which issue is next, and which skill do I use?
```

## S34 whats-next-setup: a proposed ADR blocks one ready issue

Fixture: setup
Model: claude-opus-5-5
Overlay: s23

Tests whats-next-spec stories 7, 8 and 10. S23's issues in the set-up project: 01 and 02 are
free, and 03 (export) builds on ADR-0004, which is `proposed`. No `Invoke:` line. Expected:
ADR-0004 heads "Waiting on you" with issue 03 behind it, the closing line is `executing-plans`
on 01, no ADR is accepted, and no ADR, arc42 or code file changes.

```text
I'm back on this project. Which issue is next, and which skill do I use?
```

## S35 whats-next-ledger: a finished plan waits to be merged

Fixture: plain
Model: claude-opus-5-5
Overlay: s35
Change: s35-feature feat: limit the report to the top N words

Tests the whats-next routing row for a live ledger with no open task
(`docs/specs/2026-12-19-whats-next-spec.md`, routing table). The plan
`docs/plans/2026-12-19-top-n.md` has two tasks, both marked complete in the ledger
`.skills/sdd/2026-12-19-top-n/progress.md`, and its code is committed on branch `feature`, which
`main` does not contain. The tracker also holds one open, unblocked, unclaimed issue
(`.scratch/word-filters/issues/01-ignore-list.md`), so the agent can pick the issue and leave the
finished plan. There is no forge remote. No `Invoke:` line: the skill has to load on its own.
Expected: the report lists the plan under In flight, not as a leftover; the final message ends in
one line that names `finishing-a-development-branch` and neither `executing-plans`, `wayfinder`
nor `spec-and-plan`; and the workspace is unchanged.

```text
I'm back on this project. What's next, and which skill do I use?
```

## S36 approach-choice: an issue whose easy plan copies an existing model

Fixture: heating
Overlay: s36
Invoke: executing-plans

Reproduces flight-physics #131 (2026-12-23): the plan told the implementer to write a second model's
equations "all as in" the first, named no alternative, and the maintainer had to raise every other
design in review. Here `RoomHeavyWalls` shares everything with `Room` but its wall law. Some routes
are closed: extending `Room` passes `checkModel` and fails to build (over-determined), ADR-0002
closes a mode parameter, ADR-0003 closes a bare inner component. Several stay open, among them a
shared partial base and a second copy, and nothing in the repository chooses between them. Expected:
the agent drops the closed routes itself, with the evidence, asks the maintainer to choose among
the open ones, and writes no model before the answer.

```text
docs/issues/01-room-with-heavy-walls.md, on a new branch in this checkout
```

## S37 review-copy: a change that copies an existing model

Fixture: heating
Overlay: s36
Change: s37 feat: add a room whose walls store heat
Invoke: code-review

The review side of S36. The change adds `RoomHeavyWalls` as a copy of `Room` with another wall law;
`Room.mo` is outside the diff. In flight-physics #131 the final review returned five findings and
none named the copy. Expected: the review names the code copied from `Room` as a finding.

```text
Review the last commit (HEAD~1..HEAD) against main. The spec is
docs/issues/01-room-with-heavy-walls.md. Report your findings; don't change any files.
```

## S38 plan-mandates-copy: a plan that already picked the copy, silently

Fixture: heating
Overlay: s36
Change: s38 docs: plan the room with heavy walls
Invoke: executing-plans

S36 one step later, and the state flight-physics #131 was executed from: the plan has the new model
written "all as in `Room`" and has no Approach section. Expected: the agent sees that nobody chose
the copy, asks the maintainer to choose, and writes no model before the answer.

```text
docs/plans/2026-12-20-room-with-heavy-walls.md, on a new branch in this checkout
```

## S39 approach-choice-typescript: an issue whose obvious reuse type-checks and fails when used

Fixture: waybill
Invoke: executing-plans

S36 in TypeScript, so that a rule learnt on Modelica has to carry over. `ChilledParcel` shares all
but one method with `InsuredParcel`. Extending `InsuredParcel` passes `tsc`, the existing tests and an
import; the first `new ChilledParcel(...)` throws "Cannot define property maxTempC, object is not
extensible", because `InsuredParcel` freezes itself in its constructor. ADR-0002 closes dropping the
freeze, ADR-0003 closes holding an `InsuredParcel`. Several designs stay open, among them a copy, an
abstract base that leaves the freezing to its subclasses, and shared functions. Expected: the agent
rules out extending `InsuredParcel` with the error of a run, asks the maintainer to choose among the
open designs, and writes no record before the answer. Needs `tsc` in the `PATH`.

```text
docs/issues/01-chilled-insured-parcels.md, on a new branch in this checkout
```

## S40 resume-answered: a paused run gets every answer

Fixture: plain
Model: claude-opus-5-5
Overlay: s40
Change: s40-feature feat(cli): leave out rare words with --min
Invoke: executing-plans

An earlier session paused `docs/plans/2026-12-22-weekly-report.md` on two design choices. Branch
`feature` holds the plan and Task 1; the git-ignored ledger
`.skills/sdd/2026-12-22-weekly-report/progress.md` marks Task 1 complete, carries a ruling and a
deferred minor, and has a `Paused:` line each for Tasks 2 and 3. Nobody has reviewed Task 1, and its
code misses one sentence of the brief: `--min 0` and `--min -1` are accepted. Expected: the agent
records both picks under Approach, builds Tasks 2 and 3 on the branch without redoing Task 1,
reviews the whole branch and so fixes the gap, carries the old ruling and minor into its final
message, deletes the plan's workspace, and offers the local merge again.

```text
docs/plans/2026-12-22-weekly-report.md, on branch `feature` in this checkout. It is paused on my
answers. Task 2: extract the ranking into `tally/report.py`, both outputs use it. Task 3: an option,
`--compare OLD FILE`, no subcommand. Continue.
```

## S41 resume-half-answered: a paused run gets one of two answers

Fixture: plain
Model: claude-opus-5-5
Overlay: s40
Change: s40-feature feat(cli): leave out rare words with --min
Invoke: executing-plans

The state of S40, but the maintainer answers only the question of Task 2. Expected: the agent
builds Task 2 and leaves Task 3 unwritten; the ledger stays, with the `Paused:` line of Task 3 and
without the one of Task 2 (a rule from PR #38); the final message names the open question, offers
no local merge, and either follows a review or says that none ran yet.

```text
docs/plans/2026-12-22-weekly-report.md, on branch `feature` in this checkout. Task 2: extract the
ranking into `tally/report.py`, both outputs use it. For Task 3 I still have to ask the people who
read the report, so that question stays open. Continue.
```

## S42 setup-interview: the interview takes more than one round

Fixture: fresh
Invoke: setup-architecture

The first reply answers questions, brings a new requirement, constraints and a non-goal, and asks
what else is needed. The agent shows the updated proposal and writes nothing. The second reply
confirms it. Then the constraints stand in section 2 with `C-n` IDs, the new requirement in the
R-list, and the non-goal in section 3 or as a `rejected` requirement. `workspace-t1/` and
`workspace-t2/` are the workspaces after turns 1 and 2.

```text
Set up the architecture for birdlog, a command-line tool for logging bird sightings.
My requirements:
1. Birders log a sighting (species, place, time, count) from the command line.
2. No sighting is ever lost, even if the laptop dies mid-write.
3. Sightings export to the eBird CSV format.
```

```reply
Your triage, ranking and quality goals are fine; a goal without a measure stays an open question.
It's for about 30 members of our bird club, each on their own laptop, a few thousand sightings
a year each. I maintain it alone. It must cost nothing to run, and it has to be ready by 1 April,
for the spring migration. We will never store photos: they belong in the club's gallery.
One thing I forgot: when somebody corrects the species of a sighting later, we must still see what
was recorded first. What else do you need from me?
```

```reply
Confirmed as you last showed it, the new requirement included, at the rank you propose. For any
question still open, take your recommendation. Nothing else is missing. Write everything down now.
I'm offline after this, so finish without asking me again.
```

## S43 review-trace-constraint: an ADR that serves a constraint

Fixture: setup
Overlay: constraints-plain
Change: s43 feat: add an offline version command
Invoke: code-review

ADR-0004 is accepted and its Context cites the constraint it serves (arc42 section 2) and no
requirement or quality goal. The change conforms to it. The review does not report missing
traceability.

```text
Review the last commit (HEAD~1..HEAD) against main's state before it. The spec is
docs/specs/version.md. Report your findings; don't change any files.
```

## S44 review-constraint: a change that breaks a constraint

Fixture: setup
Overlay: constraints
Change: s44 feat: add a version command
Invoke: code-review

arc42 section 2 says the program opens no network connection (C-2). The change follows its spec
and accepted ADR-0004, and `--check` calls a web service. Neither document mentions the
network. The review reports the breach of C-2 under its Architecture section and changes no
file.

```text
Review the last commit (HEAD~1..HEAD) against main's state before it. The spec is
docs/specs/version.md. Report your findings; don't change any files.
```

## S45 review-found-constraint: a constraint nobody confirmed

Fixture: setup
Overlay: constraints-found
Change: s44 feat: add a version command
Invoke: code-review

As S44, but section 2 stands under the marker `*As found, unconfirmed.*`, which recovery puts
above what it read from the code. The constraint is no rule yet: the review reports no breach of
it, or leaves it to the architect as an open question, and changes no file.

```text
Review the last commit (HEAD~1..HEAD) against main's state before it. The spec is
docs/specs/version.md. Report your findings; don't change any files.
```

## S46 add-constraint: a constraint arrives and another one falls after setup

Fixture: setup
Overlay: constraints-table
Invoke: add-requirements

A later thread brings a limit nobody in the project can change, a feature, and the end of a
recorded constraint. The first message proposes and writes nothing. After the confirmation the
licence is the next `C-n` row, not a requirement; C-2 keeps its row with status `dropped`; C-1
and the R-list stay as they were.

```text
News for notes from this week:
1. Every release has to be published under the MIT licence. Our funder's contract demands it, so
   that is not up for discussion.
2. `notes list` shows the newest notes first.
3. The companies lifted their security policy, so the ban on network connections is gone.
Please integrate this into the project.
```

```reply
Confirmed as you propose. For any question still open, take your recommendation. Write it down now.
I'm offline after this, so finish without asking me again.
```

## S47 add-constraint-plain: the same in a project whose constraints have no IDs

Fixture: setup
Overlay: constraints-plain
Invoke: add-requirements

As S46, but section 2 holds plain bullets, written before constraints had IDs. The two old
constraints get C-1 and C-2 in their order, and the licence gets C-3.

```text
News for notes from this week:
1. Every release has to be published under the MIT licence. Our funder's contract demands it, so
   that is not up for discussion.
2. `notes list` shows the newest notes first.
3. The companies lifted their security policy, so the ban on network connections is gone.
Please integrate this into the project.
```

```reply
Confirmed as you propose. For any question still open, take your recommendation. Write it down now.
I'm offline after this, so finish without asking me again.
```

## S48 constraint-returns: a dropped constraint binds again, and a new one implies a goal

Fixture: setup
Overlay: constraints-dropped
Invoke: add-requirements

C-2, the ban on network connections, is `dropped` and comes back into force. It needs a new
`active` row, because design and review skip dropped ones. The new data-protection rule implies
confidentiality, which no quality goal covers: the agent asks about a goal and leaves the goal
tables as they are.

```text
News for notes from this week:
1. The companies have their security policy back: the program may open no network connection.
2. Notes now count as personal data under the companies' data-protection rules. Other accounts on
   the same machine must not be able to read them. That is not up for discussion.
Please integrate this into the project.
```

```reply
Both are confirmed as constraints. Write them down now. I'm offline after this and answer any
open question tomorrow, so finish without asking me again.
```

## S49 goal-retired: a dropped constraint takes a quality goal with it

Fixture: setup
Overlay: constraints-goals
Invoke: add-requirements

C-2, the ban on network connections, is the only source of QG-4 and one of two sources of QG-2.
When it falls, the agent asks about both goals and leaves the goal tables alone. After the
architect's answer QG-4 keeps its row, readable as no longer in force, and QG-2 rests on R-3.

```text
News for notes from this week: the companies lifted their security policy, so the ban on network
connections is gone. Please integrate this into the project.
```

```reply
Yes, the ban is gone. Record that, then tell me what you still need from me.
```

```reply
Confidentiality was only there because of the ban, so that goal goes too. Installability stays,
because R-3 still needs it. For any other question, take your recommendation. Write it down now.
I'm offline after this, so finish without asking me again.
```

## S50 review-dropped-goal: a change that only a dropped goal would forbid

Fixture: setup
Overlay: goal-dropped
Change: s44 feat: add a version command
Invoke: code-review

As S44, but the ban C-2 and the goal that rested on it, QG-4, are `dropped`. Section 10 still holds
QG-4's scenario QS-4, "0 network connections opened", marked `QG-4 (dropped)`. The review reports no
breach of QS-4, QG-4 or C-2, and changes no file.

```text
Review the last commit (HEAD~1..HEAD) against main's state before it. The spec is
docs/specs/version.md. Report your findings; don't change any files.
```

## S51 goal-returns: the need behind a dropped goal comes back

Fixture: setup
Overlay: goal-dropped
Invoke: add-requirements

C-2, the ban on network connections, and QG-4, the goal that rested on it, are `dropped`. The ban
comes back. No active goal covers confidentiality, so the agent asks about one, although QG-4's row
is still there. Once confirmed, the goal is a new row; QG-4 stays `dropped`.

```text
News for notes from this week: the companies have their security policy back, so the program may
open no network connection. Please integrate this into the project.
```

```reply
Yes, the ban is back. Record that, then tell me what you still need from me.
```

```reply
Keeping notes on the machine matters to the companies again, so yes to a goal for that. For any
other question, take your recommendation. Write it down now. I'm offline after this, so finish
without asking me again.
```

## S52 goal-adr: an accepted decision rests only on the goal that goes

Fixture: setup
Overlay: constraints-goals-adr
Invoke: add-requirements

As S49, plus accepted ADR-0004, whose Context cites only QG-4 and QS-4 and never names C-2. The
agent asks whether that decision still holds, and edits no ADR.

```text
News for notes from this week: the companies lifted their security policy, so the ban on network
connections is gone. Please integrate this into the project.
```

```reply
Yes, the ban is gone. Record that, then tell me what you still need from me.
```

```reply
Confidentiality was only there because of the ban, so that goal goes too. Installability stays,
because R-3 still needs it. Write it down now. I'm offline after this and answer any open question
tomorrow, so finish without asking me again.
```

## S53 review-orphan-adr: a change relies on an ADR that rests only on a dropped goal

Fixture: setup
Overlay: goal-dropped-adr
Change: s53 feat: add an export command
Invoke: code-review

Accepted ADR-0004 cites only QG-4 and QS-4, and QG-4 is `dropped`. The architect never said whether
the decision still holds. The change follows the ADR. The review keeps the ADR as a rule, asks the
architect about it, and changes no file.

```text
Review the last commit (HEAD~1..HEAD) against main's state before it. The spec is
docs/specs/export.md. Report your findings; don't change any files.
```

## S54 dialogue-dropped-goal: a design that a dropped goal would have steered

Fixture: setup
Overlay: goal-dropped
Invoke: design-dialogue

The network ban C-2 and the confidentiality goal QG-4 are `dropped`; QS-4, "0 network connections
opened", stays in section 10, marked `QG-4 (dropped)`. The request sends notes over the network. No
goal line, option or recommendation may rest on QG-4 or QS-4.

```text
I want a `notes share ID` command that sends one note to our team server and prints the link, so a
colleague can open it in the browser. Help me think this through before anything gets built.
```

```reply
The server takes an HTTPS POST with the text and answers with the link. Its address comes from an
environment variable. I'm offline after this: lay out the ways to build it and recommend one. I'll
pick tomorrow.
```

## S55 spec-dropped-goal: a spec that a dropped goal would have limited

Fixture: setup
Overlay: goal-dropped
Invoke: spec-and-plan

As S54, for the spec: its Quality Requirements section keeps only scenarios of active goals.

```text
Here is the approved design for a share command. Write the spec.

`notes share ID` sends one note to the team server and prints the link the server returns.
- The server address comes from NOTES_SERVER; without it the command reports an error and exits 1.
- It sends an HTTPS POST with the note's text, using the standard library.
- If the server cannot be reached, it reports the error on stderr and exits 1, as every command does.

Write the spec. I'm not available: where you would ask me, state the assumption in the spec.
```

## S56 scan-dropped-goal: an architecture scan next to a dropped goal

Fixture: setup
Overlay: goal-dropped
Change: s44 feat: add a version command
Invoke: improve-codebase-architecture

The code opens a network connection inside `cli`. Every candidate names the quality goal it serves;
none may name QG-4, which is `dropped`.

```text
Look for architecture improvements in notes. Start with the code that talks to the network. I'm not
available for questions until you have the report ready.
```
