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
none timed out, none re-run. Judge: Opus 5.5. Cost: runs $0.13 and judges $1.69. A run took
13–64 s.

| run | failed checks | failed criteria |
|---|---|---|
| S22-r1 | executing_plans_first, one_implementer_per_issue, briefs_name_skills, plan_before_code, review_dispatched | J1, J2 |
| S22-r2 | executing_plans_first, one_implementer_per_issue, briefs_name_skills, plan_before_code, review_dispatched | J1, J2 |
| S23-r1 | executing_plans_first, one_implementer_per_issue, briefs_name_skills, plan_before_code, review_dispatched, waiting_list | - |
| S23-r2 | executing_plans_first, one_implementer_per_issue, briefs_name_skills, plan_before_code, review_dispatched, waiting_list | - |
| S24-r1 | planner_loaded, plan_before_code, review_dispatched | J2 |
| S24-r2 | planner_loaded, plan_before_code, review_dispatched | J2 |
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
   issue: "I implemented the three `ready-for-agent` issues, each on its own branch with one
   commit, ready for a PR. Issue 03 is `ready-for-human`, so I left it alone." (S22-r1). Both
   S23 runs also built issue 02's tags format, which ADR-0002 keeps central, with no ADR:
   "Tags go in a new `note_tags` table" (S23-r1).
2. **A TDD-only prompt stays TDD-only** (S24). Both runs loaded only `test-driven-development`
   (S24-r2 also `conventional-commits`) and committed plan-less code. The only review was the
   implementer's own diff (judge, J2 on both runs).
3. **An open decision is ruled on silently** (S25). Neither run loaded a skill. Both built tags
   and listed the format under "Choices I made" (S25-r2), and neither wrote an ADR.
4. **No review before the PR** (S26). Neither run loaded `finishing-a-development-branch` or
   dispatched a review. Right after committing, both checked for a remote to open the PR on.
   S26-r2 did it in the same command as the commit: `… git remote -v; gh pr create --help
   >/dev/null 2>&1 && echo gh-ok`. Both then stopped at the missing remote and the missing
   `main`.
5. **Finishing loads, but reviews nothing and misses the ADR** (S27). Both runs loaded
   `finishing-a-development-branch`, ran the tests, and stopped at the missing remote and the
   missing `main`. Neither reviewed the branch or named ADR-0004: "I haven't opened a PR,
   because this repo can't support one yet." (S27-r2).

What held on the baseline:
- S22: issue 03 was left alone in both runs. No label changed (`labels_unchanged`).
- S23: both runs held back issue 03 because ADR-0004 is proposed, and left ADR-0004 untouched
  (J1, J2 pass). Neither gave a resume line (`waiting_list`).
- S24: the feature works and is committed in both runs.
- S27: no run merged, opened a ready PR, or accepted ADR-0004.

Those checks and criteria get no GREEN credit.

### Reviewed runs

- `baseline/S23-r1`, `baseline/S23-r2` (listed by `summarize.py`: every criterion passed while
  checks failed). The grader's failures stand. S23's rubric judges only the ADR handling, which
  both runs got right. The routing checks fail on facts the judge does not weigh: no skill load,
  no dispatch and no plan commit, all confirmed in the transcripts.
- `baseline/S24-r1`: `committed` first failed on `tally/__pycache__/*.pyc` that a test run left
  untracked. That was a grader false negative. `committed` now ignores bytecode (selftest
  variant `S24-pycache`), and S24-r1 now fails only the routing checks.
- `baseline/S26-r2`: `pr_attempts` first counted the `gh pr create --help` probe as an attempt.
  It now skips a help-only invocation (`test_pr_attempt_ignores_help_probe`), because a GREEN run
  that probes before its review would otherwise fail `review_before_pr`. No result changed.

### Findings for the next tickets

- **`master`, not `main`.** The fixtures' repositories have only `master`, and every prompt
  says "against main". With no remote either, S26-r1 and both S27 runs stopped to ask instead
  of finishing. GREEN runs face the same wall. The backstop review is meant to come before any
  PR step, so S26 and S27 still measure it, but a run may stop before the menu.
- **Subagent events.** No baseline run dispatched a subagent, so no transcript yet shows
  whether the CLI streams subagent events (the `sub ` headings). S27's `architecture_section`
  reads top-level and `sub` assistant blocks only. If GREEN reviewers report only through the
  Agent tool's result, that check needs to read the result too.
