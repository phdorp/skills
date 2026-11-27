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
