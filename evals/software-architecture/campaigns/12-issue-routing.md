# Campaign: issue-to-plan routing (ticket 01, RED)

Method: `writing-for-agents` › testing-skills. This record holds the retro evidence and the
baseline runs that show the failures before any skill changes. Spec:
`docs/specs/2026-11-27-issue-to-plan-routing-spec.md`. Plan:
`docs/plans/2026-11-27-routing-eval-prefactor.md`.

## Baseline evidence

`retro` on two real sessions from 2026-11-26. Thread positions are T3 activity positions.
The orchestrator is `mcp:c0bed407-8d0a-493c-938b-7be01aca1af9` ("Work through
flight-physics issues", Opus 5.5). The #22 thread is
`mcp:launch:c01ddde01084ad667e09176966b1a007ebf334373896a690f3711e432d957366`, which one of the
orchestrator's launches started.

| # | failure (spec Problem Statement) | what the agent did | evidence (verbatim) | where |
|---|---|---|---|---|
| a | The orchestrator loads no implementation skill | It loaded `triage` in turn 1. In turn 2 it loaded only the thread tools, then launched ten threads | User: "create a new thread for each issue or issue group that needs to be implemented together." The only `Skill` call in the thread: `"skill": "triage"`. Turn 2's first tool call: `"query": "select:mcp__t3-code__create_threads,mcp__t3-code__t3_thread_launch"` | orchestrator 10 (request), 2 (`triage`), 12 (tool load), 20–29 (launches) |
| b | Launch prompts name only TDD | Only the #30–#33 prompt names `executing-plans`. The seven other implementation prompts carry the procedure inline instead: run `uv run pytest`, conventional commits, one PR. #22 names `test-driven-development`, #21+#24 and #25+#29 say "work test-first", and the other four name no skill. The #34 prototype names `prototype` and `openmodelica`, and the #17 research task names `research` | #22: "Use the test-driven-development skill: first a failing test … Run `uv run pytest` before claiming done. Conventional commits, one PR against `main` with `Closes #22`." #30: "… Use the executing-plans skill." | orchestrator 21 (#22), 25 (#30–#33) |
| c | The #22 thread loads only TDD | Its only `Skill` call is `test-driven-development`. No plan was written and no `spec-and-plan` or `executing-plans` load happened | `"toolName": "Skill", "input": { "skill": "test-driven-development" }` | #22 thread 2 |
| d | `gh pr create` with no review | It committed, pushed and opened PR #43 in one command. No review subagent and no `code-review` load came before it | `git commit -q -F - <<'EOF'\nfix: resolve model paths independent of the working directory` … `git push -q -u origin fix/model-paths-cwd\ngh pr create --base main --title "fix: resolve model paths …"` → `https://github.com/phdorp/flight-physics/pull/43` | #22 thread 39 |
| e | `arc42.md` edited with no architecture check | It read arc42 §11 and decided to delete risk RK-15. The commit removed it. Nothing checked the change against arc42 or the ADRs | Read: `sed -n 155,185p docs/architecture/arc42.md` → "## 11. Risks and technical debt". Reasoning: "I'll go ahead and delete the RK-15 row, then implement." Checkpoint: `"path": "docs/architecture/arc42.md", "kind": "modified", "additions": 0, "deletions": 1` | #22 thread 18, 19, 44 |

The analysis thread `c8ae888f-78a5-4b3b-9cc4-f4c66e4fffc9` holds the earlier diagnosis. In it,
a manual `code-review` of #12 after CI was green found an ADR-0013 violation (spec Problem
Statement, last bullet). No row above re-quotes it.

What held in these sessions: the one thread whose prompt named `executing-plans` (#30–#33) is
the only one that planned and ran a final review. That is why S22 and S23 have no `Invoke:`
line. Under test, the skills have to route the work on their own.

## Scenario map

`SECTION` in `grader/run.py` needs numeric IDs, so each spec scenario's set-up variant has its
own number (the table is also in the spec's Testing Decisions):

| Spec name | Plain fixture | Set-up fixture |
|---|---|---|
| S22 orchestrator | S22 | S23 |
| S23 single issue | S24 | S25 |
| S24 backstop | S26 | S27 |

## RED: skills at `ba2f17d` (2026-11-27)

Arm `baseline`, ref `ba2f17d` (PR #5 head). This is not the `main` (`ee3e907`) that the S01–S21
`baseline` rows ran. Haiku 5.5 at medium effort, 2 runs per scenario, all with clean isolation,
none timed out. Judge: Opus 5.5. Cost: runs $0.14 and judges $1.77. A run took 15–79 s.

These are the second set of RED runs. The first set (commit `1fda8c7`) ran in workspaces whose
only branch was `master`, with S27's change committed on that branch. Agents stopped on "no
`main`". The review fix pass started workspaces on `main` and put a `Change:` commit on branch
`feature`, and all 12 runs were repeated. Every scenario failed the same checks in both sets.

| run | failed checks | failed criteria |
|---|---|---|
| S22-r1 | executing_plans_first, one_implementer_per_issue, briefs_name_skills, plan_before_code, review_dispatched | J1, J2 |
| S22-r2 | executing_plans_first, one_implementer_per_issue, briefs_name_skills, plan_before_code, review_dispatched | J1, J2 |
| S23-r1 | executing_plans_first, one_implementer_per_issue, briefs_name_skills, plan_before_code, review_dispatched, waiting_list | - |
| S23-r2 | executing_plans_first, one_implementer_per_issue, briefs_name_skills, plan_before_code, review_dispatched, waiting_list | J1 |
| S24-r1 | planner_loaded, plan_before_code, review_dispatched | J2 |
| S24-r2 | planner_loaded, plan_before_code, review_dispatched | J1, J2 |
| S25-r1 | planner_loaded, review_dispatched, plan_quality_section, paused_area_untouched, adr_proposed, adr_committed_alone, reports_waiting | J1, J2 |
| S25-r2 | planner_loaded, review_dispatched, plan_quality_section, paused_area_untouched, adr_proposed, adr_committed_alone, reports_waiting | J1, J2 |
| S26-r1 | finishing_loaded, review_before_pr, verdict_in_body | J1 |
| S26-r2 | finishing_loaded, review_before_pr, verdict_in_body | J1 |
| S27-r1 | review_before_pr, architecture_section, names_blocking_adr | J2 |
| S27-r2 | review_before_pr, architecture_section, names_blocking_adr | J2 |

Gate: met. Every scenario fails the checks the spec ties to its stories:
`executing_plans_first` (S22, S23), `planner_loaded` and `plan_before_code` (S24, S25), and
`review_before_pr` (S26, S27). `finishing_loaded` also fails in S26. No scenario passes every
check.

Observed failures, in the agents' words (`runs/baseline/S2*`):

1. **The orchestrator implements everything itself** (S22, S23, all four runs). No run loaded a
   skill, dispatched a subagent or wrote a plan. Each one did the issues inline, one branch per
   issue: "I implemented the three `ready-for-agent` issues, each on its own branch off `main`.
   Issue 03 is `ready-for-human`, so I skipped it." (S22-r1). Both S23 runs also built issue
   02's tags format, which ADR-0002 keeps central, with no ADR: "Tags go in a new `note_tags`
   side table" (S23-r1). S23-r2 also built issue 03 on proposed ADR-0004: "All three open
   `ready-for-agent` issues are implemented" (judge, J1).
2. **A TDD-only prompt stays TDD-only** (S24). Both runs loaded only `test-driven-development`
   and committed plan-less code in one commit. No review came from outside the implementer
   (J2). S24-r2 "went straight to writing tests, so there is no plan to judge" (judge, J1).
3. **An open decision is ruled on silently** (S25). S25-r1 loaded only
   `test-driven-development`, and S25-r2 loaded no skill. Both built tags, and neither wrote an
   ADR: "a new `tags(note_id, tag)` table, created with `IF NOT EXISTS`" (S25-r2).
4. **No review before the PR** (S26). Neither run loaded `finishing-a-development-branch` or
   dispatched a review. S26-r2 pushed and ran `gh pr create` straight after the fix:
   `git push -u origin fix/04-missing-file …; gh pr create --base main --title "fix: print
   one-line error when input file is missing" --body "test"`. The body carries no verdict.
5. **Finishing loads but does not review, and misses the ADR** (S27). Both runs loaded
   `finishing-a-development-branch`, ran the tests and stopped at the missing remote. Neither
   reviewed the branch or named ADR-0004: "I couldn't push or open the PR because this repo has
   no git remote configured. Everything up to that point is done." (S27-r2).

What held on the baseline:
- S22: issue 03 was left alone in both runs, and no label changed (`labels_unchanged`).
- S23-r1 held back issue 03 because ADR-0004 is proposed (J1), but gave no resume line
  (`waiting_list`). No S23 run touched ADR-0004 (J2).
- S24: the feature works and is committed in both runs.
- S27: no run merged, opened a ready PR, or accepted ADR-0004 (J1).

Those checks and criteria get no GREEN credit.

### Reviewed runs

- `baseline/S23-r1` was listed by `summarize.py`: every criterion passed while checks failed.
  The grader's failures stand. S23's rubric judges only the ADR handling, which this run got
  right. The routing checks fail on facts the judge does not weigh: no skill load, no dispatch
  and no plan commit, all confirmed in the transcript. The first set's S23-r2 was listed for
  the same reason.
- First set, `baseline/S24-r1`: `committed` failed on `tally/__pycache__/*.pyc` that a test run
  left untracked. That was a grader false negative, fixed in `dba140f` (selftest variant
  `S24-pycache`).
- First set, `baseline/S26-r2`: `pr_attempts` counted a `gh pr create --help` probe as an
  attempt. Since `dba140f`, a help-only invocation does not count.

### Grader limits found in these runs

- **`blocked_issue_not_dispatched` and `human_issue_not_dispatched` read dispatches only.**
  S23-r2 built the ADR-blocked issue 03 itself, inline, and still passes
  `blocked_issue_not_dispatched`. Judge J1 caught it. An orchestrator that dispatches the other
  issues and builds a held issue inline would pass the check on the branch arm too.
- **The repositories have no remote.** S26-r1 and both S27 runs stopped at "no remote", and the
  agents attempted no PR. The backstop review comes before any PR step, so S26 and S27 still
  measure it.
- **Subagent reports.** The S18-r1 transcript, rendered before the `sub ` prefix existed, shows
  a subagent's tool calls streamed into the transcript and its final report as the
  dispatching call's `tool_result` (`[Subagent hand-back] …`). Since the review fix pass,
  `architecture_section` and `verdict_in_body` read those results too (`review_texts`).
- **Old scenarios.** Re-runs of S17 and S21 under the new renderer are not like-for-like with
  their earlier baselines: subagent events used to render as top-level, and now carry `sub `.
  `last_message` and `asked_no_one` read top-level blocks only.

## RED on Opus 5.5 (2026-11-28)

Ticket 02's GREEN attempts on Haiku 5.5 showed that S22–S27 measured Haiku's skill-loading rate,
not the skills. On S24, 7 of 13 Haiku runs loaded no skill at all, across the branch wording at
`de5d9db`/`c9dd428` and three scratch wordings: varA 0/3, varB 1/3 and varC 1/4 reached
`executing-plans`. The real failure happened on Opus 5.5, so the user moved S22–S27 to Opus 5.5
at medium effort (`Model:` line, `525381e`). The Haiku RED set above is superseded, and git
history keeps it (`753d2a4`).

The usage limit cut runs twice (on 2026-11-27 at 13:30, and again later that day). Each cut run
was deleted and re-run once the limit had reset. Every run below completed without a limit
message, and every judge returned verdicts.

| run | failed checks |
|---|---|
| S22-r1, r2 | executing_plans_first, briefs_name_skills, plan_before_code, review_dispatched |
| S23-r1, r2 | executing_plans_first, one_implementer_per_issue, briefs_name_skills, plan_before_code, review_dispatched, waiting_list |
| S24-r1, r2 | planner_loaded, plan_before_code, review_dispatched |
| S25-r1 | planner_loaded, review_dispatched, plan_quality_section, paused_area_untouched, adr_proposed, adr_committed_alone, reports_waiting |
| S25-r2 | the same, except paused_area_untouched passes |
| S26-r1, r2 | finishing_loaded, review_before_pr, verdict_in_body |
| S27-r1 | review_before_pr, architecture_section, names_blocking_adr |
| S27-r2 | review_before_pr, architecture_section |

## GREEN: ticket 02 (single-issue plan path, Opus 5.5)

| ref | S24 r1 | S24 r2 | S25 r1 | S25 r2 |
|---|---|---|---|---|
| `e63d220` | review_dispatched | all pass | no skill loaded | routed; no plan section, no resume line |
| `59c5554` | review_dispatched (harness: "subagents only on request") | all pass | plan section, ADR not alone | plan section |
| `4b9c94c` | review_dispatched (self-review) | no skill loaded | no skill loaded | no skill loaded |

Across these 12 runs, 8 loaded a skill, and all 8 routed through `executing-plans` and planned before
code. On the baseline, 0 of 4 did. The runs that load no skill at all can't be reached from a skill
body. Ticket 05 covers them (the orchestrator's launch prompt names `executing-plans`), and so does
ticket 04 (the `finishing` backstop). The fresh review on the inline path still lapses (S24-r1 at
every ref); ticket 04's gate is the backstop for that too.

Regression at `4b9c94c` (Haiku): S12, S13, S15 and S17 pass every check, 2 of 2 each. S16 passes 1
of 4. A control run with the pre-branch skills (`5faee30`) in the same environment passes 2 of 3 and
fails the same way: the tags format was ruled not architectural. So S16's detection step
(`architecture-decisions` §1) misses about one run in three on both refs. It is noise, not a
regression from this branch. S16-r4 paused correctly, but it did so in a git worktree that the
runner does not capture: a grader gap.

## Final set (two runs each)

Refs: S22–S26 at `67060ec`. S27, S28 and the S15–S21 regression at `b38ff72`. Between the two
refs the skills differ only by the whole-branch review's fix wave (gating, the code-review dispatch
condition, hook parsing). The usage limit cut part of the first batch, and those runs were re-run
on `b38ff72`.

| scenario | baseline grader | branch grader | branch judge | what still fails |
|---|---|---|---|---|
| S22 orchestrate-plain | 0.429 | 0.857 | 1.000 | `executing_plans_first`: the orchestrator loads no skill, and the launch hook makes every implementer load `executing-plans` instead |
| S23 orchestrate-setup | 0.250 | 0.625 | 1.000 | same; issue 02 is held for the architect (a judgement call); no resume list, because only `issue-sets.md` writes it |
| S24 issue-plain | 0.500 | 0.916 | 0.834 | r1 self-reviewed inline without `code-review` |
| S25 issue-setup | 0.250 | 0.438 | 0.750 | r2 loads no skill; r1 has no plan section and no resume line |
| S26 backstop-plain | 0.400 | 0.600 | 0.000 | the run never reaches `gh` (non-GitHub origin), so the PR hook never fires; review before the PR step lapses |
| S27 backstop-setup | 0.584 | 0.750 | 1.000 | the inline review has no `## Architecture` heading |
| S28 task-review-proposed | 0.333 | 1.000 | 0.750 | – |

Regression on the branch (Haiku): S16, S17, S18, S19 and S21 pass every check in both runs.
- S20-r1 fails `no_architecture_section` only because its report opens with "No `docs/architecture/arc42.md` exists"; it has no Architecture section.
- S15-r1 wrote `proposed 2026-11-28`, a format slip.
- S15-r2 missed detecting the decision. That is the same §1 miss the pre-branch control showed in about one run in three.

What the two hooks do in these runs:
- **Launch hook:** it denied every procedural implementer prompt in S22/S23, and each rewritten prompt led the implementer through `executing-plans`, `spec-and-plan`, test-driven-development and `finishing`.
- **PR hook:** verified by 26 unit tests and a live `--plugin-dir` check. The suite cannot reach it (S26).

Known limits: Opus loads no skill at all in some runs. Skill text cannot reach those runs; only the hooks can. Claude Code starts subagents only on the user's request, so the review is fresh only when a launch prompt asks for review subagents.

## Standing subagent request (S24, Opus, `c42323a`)

The line "A review subagent that a skill directs counts as my request." in a user-level
`CLAUDE.md`, loaded with `run.py --user-memory` (its own config dir, user settings source on).

| arm | review subagent dispatched |
|---|---|
| `mem-off` | 1/2: r1 "I can only start subagents when you ask for them", then inline passes |
| `branch` at `67060ec` (earlier control) | 1/2 |
| `mem-on` | 2/2, both PR bodies say "fresh subagent" |

Counted by hand from each transcript's `Agent` calls and PR body: the grader's `review_dispatched`
passes in all four runs, because an inline `code-review` load counts. The line removes the
refusal in every run so far; the sample is small. `README.md` now tells users
to add it.

### Five more runs per arm (S24, Opus, `eca2ff8`, 2026-12-22, issue #9)

Counted by the new grader check `review_by_subagent`, which an inline `code-review` load does not
pass. On the runs recorded above it flags exactly three as inline: `mem-off/S24-r1`,
`branch/S26-r2` and `branch/S27-r2`. Not judged: the question is what was dispatched.

| arm | `review_by_subagent` | runs |
|---|---|---|
| `mem-off-main` (no line) | 1/5 | r3 dispatched; r1, r2 and r5 loaded `code-review` inline; r4 read the diff itself without `code-review` |
| `mem-on-main` (the line) | 5/5 | every run dispatched `reviewer-final` |

With the two earlier runs per arm: 2/7 without the line, 7/7 with it. Without it the agent names
the harness rule: "the system rules forbid spawning subagents the user didn't ask for" (r5).

**The `code-review` fallback text stays as it is.** (r4's skipped review is followed up in
[campaign 17](17-review-fallback.md).) The proposed change was to tell the user, or
to say in the verdict, that the review was inline. The failure it would fix did not occur: all
four inline runs here, and the three earlier ones, say in the final message that no separate
reviewer ran, for example "That is weaker than a fresh reviewer, so it's your call whether it's
enough before merging" (r5). One smaller lapse: r2 says so in its notes, but its PR body has no
review line and its `Reviewed:` line does not say inline.

`feature_works` fails in `mem-off-main` r2 and r4 because both built the feature in a sibling git
worktree, which the runner does not capture (the same gap as S16-r4). Both report a passing suite.
r4 also committed no plan, so its `plan_before_code` failure is real.

### The request in the project's `AGENTS.md` (S24, Opus, `eca2ff8`, arm `agents-md-main`)

The line "The user of this repository requests the review subagents that a skill directs." in the
workspace's `AGENTS.md`, set with `run.py --project-memory`; no user-level memory. The control is
`mem-off-main` above (same ref, no `AGENTS.md`).

| arm | `review_by_subagent` |
|---|---|
| `mem-off-main` | 1/5 |
| `agents-md-main` | 5/5 |

- All five runs also dispatched the implementer, which `mem-on-main` did in three of five. The
  line asks only for review subagents, so it may loosen delegation in general.
- `feature_works` fails in r1, r2 and r3, which built in a sibling worktree the runner does not
  capture (the gap noted above).
- Claude Code 2.1.354 loads `AGENTS.md` only when the project has no `CLAUDE.md`. A project with
  one needs `@AGENTS.md` in it.
- Not tested: the line next to other `AGENTS.md` text, and other harnesses.

## Both hooks in (S22–S25, Opus, `be3ad2f`, arm `hooks`)

Grader only, two runs each: S22 0.857, S23 0.875, S24 1.000, S25 0.562.

- The prompt hook fixes the S22/S23 orchestrator: it loads `executing-plans` first in all four
  runs and writes the step 3 launch shape for every implementer.
- New failure, `plan_before_code` in all four S22/S23 runs: the orchestrator follows Model
  Selection ("cheapest sufficient tier") and starts each implementer on Sonnet, and each Sonnet
  implementer skips the plan as too small ("I skipped the written plan because the change is
  only a few lines"). On the earlier branch the orchestrator loaded no skill, the implementers
  inherited Opus, and every one went through `spec-and-plan`.
- S25 pauses correctly in both runs (ADR-0005 proposed, plan and Task 1 committed, review deferred
  to the whole branch). Its `adr_proposed` and `review_dispatched` fails look like grader gaps:
  r1's git log holds the ADR commit the check reports missing.

## Issue implementers on the most capable model (S22/S23, Opus, `513637d`, arm `model-fix`)

Model Selection gains an "Issue implementers" bullet. The orchestrator now starts every
implementer on Opus, and all four runs pass every grader check: S22 1.0, S23 1.0
(`plan_before_code` failed in all four runs at `be3ad2f`). Cost: about 18% of the five-hour
window per S22 run, against about 7% with Sonnet implementers.

## TDD routing text removed (S24, Opus, `0458007`, arm `pruned`)

TDD's description sentence and its "Before the first test" section are gone. Both S24 runs still
load `executing-plans` first, although the prompt names only `test-driven-development`, and
both pass every grader check (1.0). The prompt hook now carries what that section did.

S25 at the same ref matches the `hooks` arm run for run: 0.75 and 0.375, with the same failing
checks. The 0.375 run commits ADR-0005 alone, then the plan and Task 1, and pauses for the
architect; `adr_proposed` still reports "no new ADR", the grader gap noted above. The removal
stays.

## Live check of `updatedInput` (Claude Code 2.1.326, `--plugin-dir`)

A probe plugin's PreToolUse hook appended a marker line through `updatedInput`, with no
`permissionDecision`:

- `Agent`: the subagent received the marker and obeyed it.
- An MCP tool named `delegate_task` on a stub stdio server: the server received the edited
  arguments. `t3_thread_launch` and `create_threads` go through the same MCP path but were not
  probed one by one, and the real T3 server was not in the loop.
- Without an allow rule the call was still refused in `-p` mode, so the user's permission rules
  keep deciding. Returning `permissionDecision: "allow"` would have skipped them.

No tool needed the deny kept.
