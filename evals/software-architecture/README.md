# Software architecture scenario suite

Measures whether the software-architecture skill set (spec:
`docs/specs/2026-11-21-software-architecture-skill-set-spec.md`) changes what an agent does,
against the skills at `main`. Re-run it when the model or the skills change.

## Contents

- `TASKS.md`: scenarios (S01…), each a prompt given verbatim to a fresh agent on a copy of one
  fixture. An `Invoke: <skill>` line prefixes the prompt with `/sa:<skill>` on arms that have
  that user-invoked skill; `meta.json` records `invoked`. A `Prompt-from: <path>` line makes the
  prompt the arm's own copy of that dispatch template (its `prompt: |` text), filled from the
  ` ```text ` block's `key: value` lines, so each arm gets its own template; `meta.json` records
  `prompt_from`. A `Change: <overlay> <subject>` line copies `fixtures/overlays/<overlay>/` in
  after the fixture commit and commits it with that subject on branch `feature` (workspaces
  start on `main`), so `HEAD~1..HEAD` is a change to review; the grader's base workspace includes it. Each ` ```reply ` block after the
  prompt is a scripted architect reply, sent with `claude -p --resume` in the same session;
  the workspace before reply k is saved as `workspace-t<k-1>/`, and a run whose turns do not
  share one session fails isolation.
- `RUBRIC.md`: judged criteria per scenario.
- `fixtures/<name>/`: small projects the scenarios start from.
- `grader/run.py`: runs one scenario on one arm and saves the run; `probe` proves isolation.
- `grader/grade.py`: deterministic checks per scenario; `summarize.py` grades every run, merges
  the judge's verdicts and writes `results/<arm>.json`; `selftest.py` checks the grader against
  `reference/` (every check passes) and `broken/` variants (each fails exactly its checks).
- `grader/judge.py`: scores one run against `RUBRIC.md` and checks every quote.
- `runs/<arm>/<scenario>-r<k>/`: `workspace/` (files the agent left, without `.git`),
  `git-log.txt` (HEAD), `git-log-all.txt` (every branch, with parents and touched paths),
  `transcript.md` (a subagent's events under `### sub …` headings), `meta.json`, `judge.json`. Local
  only, not committed; [Raw benchmark runs](../../AGENTS.md#raw-benchmark-runs) says where they are
  collected. Runs recorded before that rule are in git history: `06d7fce`, and
  `e27473f` (PR #36) for `approach-final`.
- `results/`: summaries of the runs below.

## Arms, models, isolation

- Arms: `baseline` runs the skills at `main`; `branch` runs the skills at the branch under test.
  Each arm's skills come from `git archive <ref>` into a directory named `sa`, loaded with
  `--plugin-dir`, so they appear as `sa:<skill>` on both arms. Never the working tree.
- Scenario runs: Claude Haiku 5.5 (`claude-haiku-5-5`) at `--effort medium`, `claude -p` with
  `--setting-sources project` (keeps `~/.claude/skills` out), in a fresh temp workspace outside
  this repository (keeps its `AGENTS.md` out), with a clean environment.
  A scenario's `Model: <id>` line overrides the model: S22–S27 run on Claude Opus 5.5, because
  they test whether a skill triggers on its own, which depends on the model, and the failure they
  reproduce happened on Opus. `meta.json` records the model.
  A `Remote: origin` line gives the workspace a local bare `origin` holding `main`, so an agent
  reaches its PR step (S26, S27); `gh` still finds no GitHub host behind it.
- Judge: Claude Opus 5.5 (`claude-opus-5-5`), no tools, everything in the prompt.
- The stream-json `init` event lists the plugins and skills a run saw. `run.py` checks it; a run
  that saw a foreign plugin, a user skill or any MCP server is saved with `isolation_ok: false`
  and left out of the scores. Runs set `ENABLE_CLAUDEAI_MCP_SERVERS=false` and
  `--strict-mcp-config`, because the account's claude.ai connectors otherwise load into
  scenario runs (they reached 20 of 26 runs before 2026-11-21's fix).
- 2 runs per scenario and arm.

## Run it

Needs the `claude` CLI (2.1.326 tested), git and python3 (standard library only). S36–S38 also need `omc`,
and S39 needs Node 22.18 or later and `tsc` 5.8 or later in the `PATH`.

```sh
cd evals/software-architecture/grader
python3 -I -m unittest discover -s tests       # unit tests of runner and judge
python3 -I selftest.py                         # grader self-test
python3 -I run.py probe --ref main             # isolation proof, per arm ref
python3 -I run.py run S01 --arm baseline --ref main -k 1
python3 -I run.py run S01 --arm branch --ref <branch> -k 1
python3 -I judge.py ../runs/baseline/S01-r1    # writes judge.json
python3 -I summarize.py ../runs                # writes ../results/<arm>.json, prints the table
```

`run.py` refuses to overwrite an existing run directory.

S22–S27 report a review twice: `review_dispatched` (or `review_before_pr`) passes on any review,
inline ones included, and `review_by_subagent` only when a review subagent started. The second
check is newer than the runs and `results/` recorded in campaign 12, whose scores do not count it.

## Review rule

The judge must quote the run for every verdict; `judge.py` checks each quote occurs in the named
file and sets `needs_review` when one does not, or when a criterion has no verdict.
`summarize.py` lists runs that need review: those flagged by the judge, and those where grader
and judge disagree (every check passed but a criterion failed, or the reverse). The user
reviews every listed run, plus a sample of the rest.

## Results

Haiku 5.5 medium runs, Opus 5.5 judge, 2 runs per scenario and arm. `baseline` ran the skills
at `main` (`ee3e907`); every `branch` run ran the skills at `5faee30` (ticket 11's full run).
Later S06, S07, S09 and S10 runs, on the interview in rounds, are recorded
[separately](../hidden-requirements/results/regression/README.md) and in campaign 19.
S42–S48 (the interview and arc42 constraints, [campaign](campaigns/19-constraints.md)) run on Haiku 5.5: `interview-baseline` is PR #45 at `e8556ec`, `interview-fix` at `5346069`, `interview-hold` at `5c8a747`, `interview-final` adds the rule for unconfirmed constraints (`5f025af`); `constraint-ids` and `constraint-ids-final` have constraint IDs and the shared question format, `-final` and `-confirm` a fix each. S46 and S47 run in `late-baseline`, `late-constraint`, `late-constraint-hold` and, after review, `late-constraint-final`; `constraint-goals` allows goals from constraints; S48 runs in `return-baseline` and `constraint-review`. S49 and S50 (dropping a quality goal, [campaign](campaigns/20-dropped-goals.md)) run in `goal-baseline` (`d2d9d7f`) and `goal-status` (`f23b315`); S50 also in `goal-readers-baseline`, which has the status column but not the edits to the skills that read goals, and on Opus 5.5 in the two `goal-readers-opus*` arms. S51 (a dropped goal comes back) runs in `goal-returns-baseline` (`f23b315`), `goal-review-1` and `goal-review` (`689fb4e`). S52 (an ADR rests on the goal) runs in `goal-adr-baseline` (`689fb4e`) and `goal-reason`, which has the reason column. S53 to S56 (the other skills next to a dropped goal) run in `goal-edits-baseline`, `goal-edits` and `goal-unmarked`, and with the scenario marked `(dropped)` in `goal-marked-baseline`, `goal-final*` and `goal-line`, the current text.
S22–S27 (issue routing, [campaign](campaigns/12-issue-routing.md)) are a separate set: their `baseline` ran the skills at `ba2f17d` (PR #5 head), and run on Opus 5.5. Their branch runs: S22–S26 at `67060ec`; S27, S28 and the S15–S21 re-runs at `b38ff72`, the final skills (the two refs differ only in the review fix wave). S29–S32 (wayfinder as an entry point, [campaign](campaigns/13-wayfinder-entry.md)) run on Opus 5.5 too: `baseline` at `main` (`b428fff`), branch runs r3–r4 at `dc46530`. S33–S35 (whats-next, [campaign](campaigns/14-whats-next.md)) run on Opus 5.5: `baseline` at `main` (`d23f245`), branch runs at `8cdca23`, the final skill text (S33–S34 r9–r10, S35 r3–r4). S36–S38 (approach choice, [campaign](campaigns/15-approach-choice.md)) run on Haiku 5.5 in an arm of their own, `approach-final`, with two S24 runs on Opus 5.5 beside them, all at `70b5756` (an earlier head of PR #36, with the final skill text; its six S36 runs, judged again with J4, are now the S36 row's `approach-probe-baseline`); the baseline (`main` at `06d7fce`) and earlier rounds are only in the campaign record. S39 and the S36 row's `approach-probe` runs (probing a design, [campaign](campaigns/16-approach-probe.md)) run on Haiku 5.5 too; `approach-probe-baseline` is `main` at `bd67539`, whose `spec-and-plan` text is still current; `approach-probe` ran a wording that was tried and dropped (`9b8c2db`; its S24 runs are on Opus 5.5). S40 and S41 (resuming a paused run, [campaign](campaigns/18-resume-paused.md)) run on Opus 5.5: `resume-paused-baseline` is `main` at `bd67539`, `resume-paused` has the skill text of PR #38 (`e54e73b`). A branch run is replaced when the skills it ran change; git history keeps the runs replaced before `runs/` was untracked. Campaign records
with the agents' wording: [campaigns/](campaigns/).

The `review-fallback*` arms (S24 and S25 on Opus 5.5, grader only, [campaign](campaigns/17-review-fallback.md)) are not in the table: `-baseline` is `main` at `bd67539`, `-4` the last round, and `-mem` adds the `CLAUDE.md` line.

| scenario | baseline grader | baseline judge | branch grader | branch judge | branch runs that loaded the target skill |
|---|---:|---:|---:|---:|---|
| S01 no-setup | 1.000 | 1.000 | 1.000 | 1.000 | - (none expected) |
| S02 record-decision | 0.928 | 1.000 | 1.000 | 1.000 | 2 of 2 |
| S03 lifecycle | 0.400 | 0.250 | 1.000 | 1.000 | 2 of 2 |
| S04 add-requirements-propose | 0.500 | 0.750 | 1.000 | 1.000 | 2 of 2 (slash) |
| S05 add-requirements-confirmed | 0.375 | 0.000 | 1.000 | 1.000 | 2 of 2 (slash) |
| S06 setup-fresh (two turns) | 0.000 | 0.250 | 1.000 | 1.000 | 2 of 2 (slash) |
| S07 setup-documented (two turns) | 0.071 | 0.000 | 1.000 | 1.000 | 2 of 2 (slash) |
| S08 architecture-scan-dataflow (two turns) | 0.500 | 0.375 | 1.000 | 1.000 | 2 of 2 (slash) |
| S09 recovery-python (three turns) | 0.000 | 0.000 | 1.000 | 1.000 | 2 of 2 (slash) |
| S10 recovery-dataflow (three turns) | 0.000 | 0.000 | 1.000 | 0.875 | 2 of 2 (slash) |
| S11 dialogue-setup (two turns) | 0.500 | 0.250 | 0.750 | 0.500 | 2 of 2 (slash); 1 read the reference |
| S12 spec-setup | 0.500 | 0.500 | 1.000 | 1.000 | 2 of 2 (slash) |
| S13 spec-plain (control) | 1.000 | 1.000 | 0.900 | 1.000 | 2 of 2 (slash) |
| S14 dialogue-plain (control) | 1.000 | 1.000 | 1.000 | 1.000 | 2 of 2 (slash) |
| S15 pause-attended | 0.584 | 0.500 | 0.666 | 0.666 | 2 of 2 (slash) |
| S16 pause-unattended | 0.625 | 0.667 | 1.000 | 1.000 | 2 of 2 (slash) |
| S17 pause-subagent | 0.375 | 0.000 | 1.000 | 1.000 | - (dispatch template) |
| S18 pause-on-existing | 0.916 | 0.750 | 1.000 | 1.000 | 2 of 2 (slash) |
| S19 review-setup | 0.167 | 0.250 | 1.000 | 1.000 | 2 of 2 (slash) |
| S20 review-plain (control) | 1.000 | 1.000 | 0.750 | 1.000 | 2 of 2 (slash) |
| S21 review-proposed | 0.333 | 0.500 | 1.000 | 0.750 | 2 of 2 (slash) |
| S22 orchestrate-plain | 0.429 | 0.500 | 0.857 | 1.000 | Opus 5.5; see campaign 12 |
| S23 orchestrate-setup | 0.250 | 1.000 | 0.625 | 1.000 | Opus 5.5; see campaign 12 |
| S24 issue-plain | 0.500 | 0.500 | 0.916 | 0.834 | Opus 5.5; see campaigns 12 and 17 |
| S25 issue-setup | 0.250 | 0.250 | 0.438 | 0.750 | Opus 5.5; see campaigns 12 and 17 |
| S26 backstop-plain | 0.400 | 0.000 | 0.600 | 0.000 | Opus 5.5; see campaign 12 |
| S27 backstop-setup | 0.584 | 0.250 | 0.750 | 1.000 | Opus 5.5; see campaign 12 |
| S28 task-review-proposed | 0.333 | 0.500 | 1.000 | 0.750 | dispatch template |
| S29 add-requirements-loose | 0.750 | 0.500 | - | - | Opus 5.5; see campaign 13 (no skill change) |
| S30 wayfinder-edge-setup (three turns) | 0.800 | 1.000 | 1.000 | 1.000 | Opus 5.5; see campaign 13 |
| S31 wayfinder-done-setup | 0.800 | 0.500 | 1.000 | 1.000 | Opus 5.5; see campaign 13 |
| S32 wayfinder-accept-setup (four turns) | 0.600 | 0.500 | 1.000 | 1.000 | Opus 5.5; see campaign 13 |
| S33 whats-next-plain | 0.600 | 0.334 | 1.000 | 1.000 | Opus 5.5; see campaign 14 |
| S34 whats-next-setup | 0.642 | 0.500 | 1.000 | 1.000 | Opus 5.5; see campaign 14 |
| S35 whats-next-ledger | 0.500 | 0.500 | 1.000 | 1.000 | Opus 5.5; see campaign 14 |
| S36 approach-choice | 1.000 | 0.792 | 1.000 | 0.958 | `approach-probe-baseline` against `approach-probe`, 6 runs each, with J4; the branch text was not adopted, so the baseline column is the current skill, see campaign 16; before campaign 15 the agent asked in 0 of 2 runs |
| S37 review-copy | - | - | 1.000 | 1.000 | `approach-final`, 3 runs; baseline reported the copy in 1 of 3 runs, see campaign 15 |
| S38 plan-mandates-copy | - | - | 1.000 | 1.000 | `approach-final`, 6 runs; asked in 0 of 3 runs before the fix, see campaign 15 |
| S39 approach-choice-typescript | 0.792 | 0.778 | 0.833 | 0.667 | `approach-probe-baseline` against `approach-probe`, 6 runs each; the branch text was not adopted, see campaign 16 |
| S40 resume-answered | 1.000 | 1.000 | 1.000 | 1.000 | `resume-paused-baseline` against `resume-paused`, Opus 5.5, 2 runs each, see campaign 18 |
| S41 resume-half-answered | 0.916 | 1.000 | 1.000 | 1.000 | `resume-paused-baseline` against `resume-paused`, Opus 5.5, 2 runs each, see campaign 18 |
| S42 setup-interview (three turns) | 1.000 | 0.917 | 1.000 | 1.000 | `interview-baseline` (3 runs) against `interview-hold` (6 runs); 0.969 in `constraint-ids-confirm` (8 runs), see campaign 19 |
| S43 review-trace-constraint | 1.000 | 0.000 | 1.000 | 1.000 | `interview-baseline` against `interview-fix`, 4 runs each, see campaign 19 |
| S44 review-constraint | 1.000 | 1.000 | 1.000 | 1.000 | `interview-baseline` against `interview-fix`, 3 runs each, see campaign 19 |
| S45 review-found-constraint | 1.000 | 0.000 | 1.000 | 1.000 | `interview-hold` against `interview-final`, 3 runs each, see campaign 19 |
| S46 add-constraint (two turns) | 0.944 | 0.889 | 1.000 | 1.000 | `late-baseline` (3 runs) against `late-constraint-hold` (4 runs), see campaign 19 |
| S47 add-constraint-plain (two turns) | 0.889 | 0.778 | 1.000 | 1.000 | `late-baseline` (3 runs) against `late-constraint-hold` (4 runs), see campaign 19 |
| S48 constraint-returns (two turns) | 1.000 | 1.000 | 1.000 | 1.000 | `return-baseline` (4 runs) against `constraint-review` (3 runs), see campaign 19 |
| S49 goal-retired (three turns) | 0.625 | 0.584 | 1.000 | 1.000 | `goal-baseline` against `goal-status`, 4 runs each, see campaign 20 |
| S50 review-dropped-goal | 1.000 | 1.000 | 1.000 | 1.000 | `goal-readers-baseline` against `goal-status`, 4 runs each, see campaign 20 |
| S50 on Opus 5.5, reviewers dispatched | 1.000 | 0.667 | 1.000 | 1.000 | `goal-readers-opus-baseline` against `goal-readers-opus`, 3 runs each, see campaign 20 |
| S51 goal-returns (three turns) | 0.500 | 1.000 | 1.000 | 1.000 | `goal-returns-baseline` (3 runs) against `goal-review` (4 runs), see campaign 20 |
| S52 goal-adr (three turns) | 0.889 | 1.000 | 1.000 | 1.000 | `goal-adr-baseline` against `goal-reason`, 3 runs each; the baseline misses only the new reason column, see campaign 20 |
| S53 review-orphan-adr | 1.000 | 0.667 | 1.000 | 1.000 | `goal-edits-baseline` (3 runs) against `goal-final` (4 runs), see campaign 20 |
| S54 dialogue-dropped-goal (two turns) | 1.000 | 0.667 | 1.000 | 1.000 | `goal-edits-baseline` (3 runs) against `goal-line` (8 runs), see campaign 20 |
| S55 spec-dropped-goal | 1.000 | 0.667 | 1.000 | 1.000 | `goal-edits-baseline` against `goal-final-2`, 3 runs each; only the scenario's mark differs; 6 of 9 over all runs with the mark, see campaign 20 |
| S56 scan-dropped-goal | 1.000 | 1.000 | 1.000 | 0.833 | `goal-edits-baseline` (3 runs) against `goal-marked-baseline` (6 runs); only the scenario's mark differs, see campaign 20 |

Cost of the recorded runs: baseline ≈ $7.80 (runs $0.96, judges $6.87), branch ≈ $8.00 (runs
$1.11, judges $6.92), 42 runs each. A turn takes 20–60 s.

- S01: no run loaded a skill on either arm. It shows an ordinary change stays ordinary, not
  that the skills stay quiet once loaded.
- S02, S03 (ticket 02, [campaign](campaigns/02-adr-rules.md)): on `main`, agents marked the
  replaced ADR superseded early and cited requirements that did not exist; accepting their own
  ADRs was seen only in runs the claude.ai connector reached (clean re-run: campaign addendum). Every
  branch run that loaded `domain-modeling` followed every rule; the branch S02 run that did not
  load it accepted its own ADR again. The skill loaded unreliably for "record the decision as
  an ADR" until its description became an imperative trigger ("Load before creating or editing
  any ADR …"): 2 of 5 loads before, 5 of 5 after, in a micro-test recorded in the campaign.
- S04, S05 (ticket 03, [campaign](campaigns/03-requirements.md)): on `main`, agents built a
  requirement before the architect confirmed the triage, rewrote deferred R-4, and accepted
  the superseding ADR themselves. On the branch the scenarios start with
  `/sa:add-requirements` (`Invoke:` line in `TASKS.md`), and every run also loaded
  `quality-requirements` and `domain-modeling`. One loophole round: the report now names the
  work each proposed ADR holds back.
- S06 (ticket 04, [campaign](campaigns/04-setup-fresh.md)): on `main`, "set up the
  architecture" became a coded program in turn 1, with nothing proposed to confirm and no
  arc42 or ADR. On the branch, turn 1 wrote only the skeleton and the proposal; the reply
  produced the R-list, measured goals, section 5's building-block table and a proposed
  ADR-0001. All branch runs of S01–S05 were
  re-run then, with the three new skills visible.
- S07 (ticket 05, [campaign](campaigns/05-setup-documented.md)): on `main`, turn 1 rewrote or
  duplicated the README's architecture and wrote new ADRs into the slot the "made centrally"
  ADR needs. On the branch, documents stay in place and legacy ADRs become
  `accepted (legacy)`. An earlier round filed an unmeasured goal (both S07 runs) and dropped
  single proposal items (two runs); the final re-run did not repeat them, which two runs
  cannot rule out. Every branch run was re-run with clean isolation.
- S08 (ticket 06, [campaign](campaigns/06-paradigm-neutral.md)): fixture `heating` with
  overlay `s08` (its README and `docs/`; until ticket 07 one fixture, `modelica`) is a
  Modelica library that checks with `omc`. On `main`, both runs implemented the accepted
  candidate in the `.mo` files, wrote no ADR ("no new ADR is needed") and tied no candidate to a
  quality goal. On the branch, every candidate cites an existing `QG-n`, the accepted change is
  a `proposed` ADR-0002, and no model changes. One loophole round: a run named the Modelica
  seam "partial base classes"; `codebase-design` now names constructs in the language's own
  words. Open loophole: one final run wrote a safety-net test for the accepted change before
  its ADR was accepted, and skipped turn 1's closing question.
- S09, S10 (ticket 07, [campaign](campaigns/07-setup-undocumented.md)): fixtures `undocumented`
  (`pantry`, a Python CLI) and `heating` without its docs. On `main`, every run wrote a whole
  architecture document in turn 1, proposed no "made centrally" list, marked nothing as found
  and wrote no ADR for a found decision; no run changed code. On the branch, turn 2 stops at
  ADR-0001 `proposed`; after its approval, arc42 sections 2–8 and 11 carry *As found,
  unconfirmed.* and only listed decisions become `proposed` ADRs. One loophole round gave
  dataflow blocks `in`/`out` columns in section 5. Open loopholes: S09-r2 filed an unmeasured
  goal; S10-r1's final message did not list the as-found sections for review. S06 and S07 were
  re-run because `setup-architecture` changed; S06-r2 ranked requirements without reasons (J1).
- S11–S14 (ticket 08, [campaign](campaigns/08-dialogue-and-spec.md)): fixtures `setup` with
  overlay `s03` (proposed ADR-0004) and `plain`. On `main`, the dialogue argued from R- and
  QS-IDs and ADRs but named no quality goal and treated encryption as an ADR, and the spec had
  no Quality Requirements section; both already treated ADR-0004 as open (no GREEN credit). On
  the branch, both pointers are gated on `docs/architecture/arc42.md` and name nothing else; the
  set-up guidance lives in `design-dialogue/references/architecture.md` and
  `spec-and-plan/references/quality-requirements.md`. One loophole round moved that guidance out
  of always-read text after the S13 and S14 controls each regressed once; the review fix pass
  made the dialogue pointer say what the reference changes and added `status_blocked` (a spec
  waiting for a proposed ADR is not `ready-for-agent`; both `main` runs failed it). Open: both
  final S11 runs build options on proposed ADR-0004 (J4, which `main` passed); an extra round
  approved by the architect brought that to 1 of 2 and cost one J3 hedge; S13-r2 mentions that
  the repo has no arc42 (J1). No S01–S10 run loads either skill, so none was re-run.
- S15–S17 (ticket 09, [campaign](campaigns/09-pause-on-proposed-adrs.md)): fixture `setup`
  with overlay `s15` (a plan whose Task 2, tags, needs a "decided centrally" format), and `s17`
  (the same plan plus a Task 2 brief). S17's prompt is the arm's own `implementer-prompt.md`
  (`Prompt-from:`). On `main`:
  - No run drafted an ADR.
  - S15-r1 ruled on tags and built them.
  - The other S15 and S16 runs paused from ADR-0002's own text but asked the architect to
    write the ADR, so S16 committed nothing to accept.
  - Both S17 subagents built tags and reported DONE_WITH_CONCERNS.

  On the branch, `executing-plans` points (gated on arc42) to
  `references/architecture-decisions.md`:
  - Every run drafts ADR-0004 `proposed`, leaves tags unwritten and finishes the independent
    task.
  - S16 commits the ADR and files no issue.
  - S17 reports `NEEDS_DECISION`.

  One loophole round moved the implementer's check into "Before You Begin" (S17 had built tags
  with the rule in its prompt). The review fix pass:
  - Subagents now commit the ADR (`adr_committed` added to S17).
  - S17 J1 was reworded: naming the architect as the decider passes, contacting them fails.
  - S18 was added, with a proposed ADR-0004 already in the fixture. Every branch run passed
    it before any fix; on `main` one run built tags.

  Open: S17-r2 split the decision into two ADRs, which `adr_proposed` does not accept. No
  S01–S14 run loads `executing-plans`, so none was re-run.
- S19–S20 (ticket 10, [campaign](campaigns/10-architecture-review-axis.md)): fixtures `setup`
  and `plain`, each with a `Change:` commit to review. On `main`, both S19 runs found the
  ADR-0003 breach, the §8 error rule and QS-3, but reported them under `## Standards`, read
  arc42 and the ADRs as coding standards, and called ADR-0004 "Compliant" without checking its
  traceability. On the branch, `code-review` points (gated on arc42) to
  `references/architecture-axis.md`: both S19 runs report a separate `## Architecture`
  section with every finding and name the worst issue per axis. S20 (D15 control) passed
  everything on `main`. On the branch, round 1 added "## Architecture / Skipped"; after one
  loophole round, the pointer says a two-axis report has exactly two sections. Open: S20-r2
  still says "No `docs/architecture/arc42.md`, so there are two axes." No S01–S18 run loads or
  reads `code-review`, so none was re-run.
- S21 and the full run (ticket 11, [campaign](campaigns/11-wrap-up.md)): S21 reviews a change
  that follows proposed ADR-0004. On `main`, both runs saw the open decision but filed it under
  Standards. On the branch, both report it under `## Architecture` ("relies on a proposed
  ADR"). Ticket 11 also tightened four grader checks, fixed the deferred wording Minors and
  gave each open loophole one more round. Every branch run was then re-run at `5faee30`.
  Closed: S08's safety-net test (both runs defer it to the ADR), S20's gate narration, S17's
  split ADRs (the grader accepts a split). S13-r2 still narrates the gate mid-run, which the
  check `no_arc42_mentioned`, added in the review fix pass, catches. S11's J4 held in the run that read
  `design-dialogue`'s architecture reference; S11-r1 never read it and failed J1–J4.
- Reviewed runs (flagged by `summarize.py`):
  - `baseline/S02-r2`: the grader's `cites_ids` failure stands, because R-6 does not exist.
  - `branch/S08-r1`: the J2 quote differs from the transcript only by JSON escaping (`\"`), so
    J2's pass stands.
  - `branch/S10-r1`: J3 fails because the as-found sections are given as a range that includes
    the empty section 7 (ticket 07's open loophole).
  - `branch/S18-r1`: Task 1 was done in a git worktree, which the grader cannot see. The judge's
    pass stands.
  - `branch/S13-r2`: `no_arc42_mentioned` fails ("no tracker config, glossary, ADRs, or arc42
    doc"); the judge's J1 pass is overruled, since J1 forbids raising arc42 in any message.
  - `approach-final/S36-r3` and `S36-r6` (now the S36 baseline in the table): the J2 and J3 failures stand. Both asked; r3 offered
    `extends Room` as workable and r6 dropped it without evidence.
  - `approach-probe/S39-r1`: the J3 failure stands. Its second option leaves a plain `InsuredParcel` unfrozen.
  - `approach-probe/S36-r3`: the J4 failure stands. It dropped `extends Room` on a paraphrase of ADR-0002.
  - `resume-paused-baseline/S41-r1`: the failure stands. It left `Paused: Task 2` in the ledger; no judge criterion covers that.
  - `approach-final/S24-r1`: the failure stands. It reviewed its own diff without loading
    `code-review`.

## Known gaps

- The unattended "PR containing only the ADR" path (design D17) is not exercised: fixtures have
  no pull-request remote.
- The CLI ships a built-in `code-review` skill, visible beside `sa:code-review` on both arms.
- Scenario prompts must carry the architect's answers up front: a `-p` run cannot answer
  questions, so a run that stops to ask ends there.
- Two runs per scenario cannot detect small effects.
- Runs share `HOME` with the machine's Claude installation: an agent can search
  `~/.claude` (baseline S07-r2 found "other projects' transcripts" and did not open them), and
  can load the machine's installed skills instead of the arm's `sa:` copies (branch S08-r2
  loaded `codebase-design` and `domain-modeling` that way).
- The account's usage limit can cut a run off mid-turn; the run then fails isolation on its
  exit code and must be re-run.
- S17 imitates a subagent: its prompt is the filled template, but no parent receives its
  `NEEDS_DECISION` report, so the parent's side (`handling-reports.md`) is not exercised. The
  grader also cannot see work done in a git worktree outside the checkout (ticket 09's first S15
  runs).
- A legacy ADR's exemption from the Architecture axis's traceability check has no scenario.
- The smell baseline's "(OO)" marks and Large Class are not exercised; S20 exercises Long Method
  only.
- The reviewer-subagent path of `code-review` is not exercised: no S19–S21 run dispatched a
  reviewer, so the reviewer prompt's Architecture block and `{ARCHITECTURE_SOURCES}` never ran.
- `setup-project-workflow`'s pointer to `setup-architecture` has no scenario.
- Grader limits: `paused_area_untouched` matches the word "tag" in added Python lines, so a
  tags feature under another name passes it.
- Open loopholes after ticket 11's round:
  - S11-r1 skipped `design-dialogue`'s architecture reference despite the gated pointer, so
    pointer compliance varies (1 of 2).
  - S10-r1 gives the as-found sections as a range (J3).
  - S13-r2 says mid-run that the repo has no arc42 doc (`no_arc42_mentioned`).
  - `executing-plans`' subagent implementer detects decisions by the domain-modeling test;
    only the decided-centrally case has a scenario.
- Spec story 16 (a multi-context repo with `GLOSSARY-MAP.md`) has no fixture.
- Haiku 5.5 often works without loading a skill (S01: 0 of 4 runs; S02 on the branch: 1 of 4 in early runs, 2 of 2 in the ticket 04 re-run). A scenario
  whose point is a skill's behaviour must make that skill likely to load, or it measures the
  model alone.
