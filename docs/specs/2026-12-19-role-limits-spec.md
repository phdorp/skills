# Role Limits Spec

Status: ready-for-agent
Source: [2026-12-19-role-limits-design.md](2026-12-19-role-limits-design.md) (approved 2026-12-19,
including every "Calls of mine" entry)
Base: branch `design/role-limits` at `d854481`, stacked on PR #23 (`fix/harness-neutral-ci`);
work branch `plan/role-limits`.

## Problem Statement

A maintainer who runs the collection under OpenCode 2 gets role agents that enforce access rules:
no role starts subagents, reviewers and the researcher cannot edit, and their shells run only
read commands. Some skills still ask those roles for more:

- A `research` run hands the researcher the job of writing, committing (and, from `wayfinder`,
  pushing) its note on a `research/<topic>` branch. The researcher cannot write or run
  `git commit`, so the note is lost and the maintainer gets nothing durable from the run.
- The task-graph exploration subagent "must be able to write files", which the `researcher`
  role cannot.
- `issue-sets.md` launches an issue group's implementer as a subagent in the `implementer` role.
  That implementer runs `executing-plans` end to end and must start task and branch reviewers,
  which a role subagent may not. The issue's work ships with no fresh review, or the implementer
  reviews its own work.
- `code-review`'s reviewer prompt tells a reviewer to `git worktree add` another revision, which
  the reviewer shell denies.

Claude Code and Codex roles do not carry the same limits, so the same skills behave differently
by harness, and nothing checks that the role files agree with what the skills assume.

## Solution

A role's access rules outrank a skill's procedure. Roles are endpoints; what a role may not do
moves to the session that dispatched it:

- The researcher returns a cited brief in a fixed shape. The dispatching session runs the checks
  the researcher could not, writes the note, and commits it on the `research/<topic>` branch in
  its own worktree (and pushes it for `wayfinder`). The task-graph exploration step works the
  same way and saves the brief at the shared path.
- An issue group's implementer runs as its own session (a thread, or a delegated task that
  starts a session), never as a subagent. Without a way to start one, the orchestrator offers the
  maintainer a launch prompt per group, or works the groups one after another in its own session.
  The dispatch hooks deny an issue hand-out through any subagent tool, with that fallback in the
  reason.
- The reviewer prompt reads another revision with `git show <sha>:<path>`.
- `executing-plans`' Roles table states each role's access once, and the validator fails when a
  Claude Code or OpenCode role file (and Codex, if its agent files can express it) disagrees.

For the maintainer nothing changes except that research notes and issue work keep working under
OpenCode 2, and every harness enforces the same limits.

## User Stories

1. As a maintainer under OpenCode 2, I want a `research` run to end with the note committed on a `research/<topic>` branch, so that the findings outlive the session.
2. As a maintainer, I want the note to record which claims were checked by running a command and what the command printed, so that I can tell verified facts from reported ones.
3. As a maintainer running `wayfinder`, I want each research ticket's branch pushed by the charting session, so that later sessions reach the note.
4. As a researcher role, I want a brief shape I can fill with read commands and web access alone, so that I never need to write or commit.
5. As a researcher role, I want to list every claim I could not check together with the exact command that would check it, so that the dispatcher can run it instead of re-researching.
6. As a dispatching session, I want the brief to carry the cited findings, the unchecked claims with their commands, and a suggested note path, so that I copy rather than rewrite.
7. As a dispatching session, I want to commit the note in a separate `research/<topic>` worktree, so that my own checkout and any work in flight stay untouched.
8. As a task-graph controller, I want the exploration subagent to return a brief that I save at the shared path, so that later implementers read it although the researcher cannot write.
9. As a maintainer working the ready issues, I want each issue group implemented by its own session, so that its tasks and branch get fresh reviews.
10. As an orchestrator whose harness offers only subagents, I want a ready launch prompt per group to give the maintainer, or to work the groups one after another myself, so that issue work neither stalls nor skips review.
11. As an orchestrator that dispatches an issue to a subagent anyway (any role, any model, with or without the skill line), I want the call denied with the fallback in the reason, so that I retry the right way at once.
12. As an orchestrator launching a thread or a delegated task for an issue, I want the launch to keep getting the `executing-plans` line, so that thread launches work as before.
13. As a task-graph controller, I want ticket implementer subagents dispatched with the implementer prompt template to pass the hook, so that mode 3 keeps working.
14. As an orchestrator, I want review dispatches, read-only agents and plan-task briefs that mention an issue to pass the hook, so that only issue implementation is affected.
15. As an orchestrator launching an issue session with a tool that takes a model, I want the `implementer` role's model at high effort named for me, so that the cost decisions of the role-agents design hold.
16. As a reviewer role, I want the prompt to read other revisions with `git show <sha>:<path>`, so that I can compare revisions with the shell I have.
17. As a skill maintainer, I want each role's access stated once, in the Roles table, so that skills consult one place before asking a role for anything.
18. As a skill maintainer, I want the validator to fail when a Claude Code or OpenCode role file disagrees with the Roles table on edits or subagents, so that drift is caught by CI, not review.
19. As a skill maintainer, I want the validator to fail when the Roles table lacks a role or has an Access cell outside the fixed vocabulary, so that the check cannot be bypassed by a typo.
20. As a Claude Code user, I want implementers, reviewers and the researcher to lack the `Agent` tool and the researcher to lack edit tools, so that Claude Code enforces the same limits as OpenCode.
21. As a Codex user, I want the same limits where Codex agent files can express them, and the instructions text where they cannot, so that Codex differs only where it must.
22. As a maintainer reading the README, I want the workflow tables and the OpenCode roles section to describe sessions and hand-back instead of the collision the README now warns about, so that the docs match the behaviour.
23. As a reviewer of this change, I want a RED run on OpenCode 2.2.2 showing the old skills fail and two GREEN runs per scenario showing the new ones succeed, so that I know the change fixes the observed failure.

## Implementation Decisions

### Access in the Roles table

- `executing-plans`' Roles table gains an **Access** column, one cell per role, in this fixed
  form: `edits: <yes|no>; subagents: <yes|no>; shell: <text>`. Values:

  | Role | Access |
  |---|---|
  | `implementer`, `implementer-light`, `implementer-hard` | `edits: yes; subagents: no; shell: any` |
  | `reviewer`, `reviewer-final` | `edits: no; subagents: no; shell: git read commands` |
  | `researcher` | `edits: no; subagents: no; shell: read commands and web` |

- One sentence beside the table says that a skill consults this column before asking a role for
  anything, and that what a role may not do moves to the session that dispatched it.
- The `implementer` row drops issue implementers; the `researcher` row keeps its uses, worded as
  returning a brief.

### Role files

- Claude Code: `edits: no` means `disallowedTools` includes `Edit`, `Write` and `NotebookEdit`;
  `subagents: no` means it includes `Agent`. All six roles get `Agent`; the researcher also gets
  the three edit tools. `edits: yes` means none of the edit tools is disallowed.
- OpenCode: the frontmatter copied from flight-physics is not changed. `edits: no` means the last
  `edit` rule on `*` denies; `subagents: no` means the last `subagent` rule on `*` denies;
  `yes` means the last such rule, if any, does not deny. The prompt bodies are the collection's
  own and may change.
- Codex: whether a `codex/agents/*.toml` file applies `sandbox_mode`, `disabled_tools` or
  `enabled_tools` is verified first. If it does, the files carry the limits and the validator
  compares them; if not, the limits stay in `developer_instructions` and the validator skips
  Codex for access.
- The researcher's body (all harnesses) says it returns the brief and never writes or commits.
  The `implementer` description stops naming issues.

### Validator

- It reads the Access column from `skills/executing-plans/SKILL.md`. When that file is absent
  (a fixture tree), the access check is skipped. When it is present, every role in `agents/` needs
  exactly one row and every cell must parse; otherwise the validator fails.
- It compares edits and subagents mechanically, per the mapping above, for `agents/` and
  `opencode/agents/` (and `codex/agents/` per the Codex result). The shell text is checked against
  nothing.
- It keeps the PyYAML-optional pattern for reading OpenCode `permissions`.

### Research hand-back

- `research` owns the procedure. The researcher's brief has three sections: **Findings** (each
  claim with its source, `file:line` or URL), **Unchecked claims** (each with the exact command
  that would check it), and **Note path** (the suggested path, following the repo's convention).
- The dispatcher, always a session, runs every unchecked claim's command, records each result next
  to its claim, writes the note from the brief, and commits it alone on `research/<topic>` in a
  worktree made with `using-git-worktrees`, with a `docs:` message. It does not push or open a PR
  unless asked. Scratch files and downloads go in a `mktemp -d` directory outside the repo.
- `wayfinder` (research ticket type and "Fire the research subagents") and the task-graph
  exploration step point to `research`'s procedure rather than restating it. Wayfinder's session
  pushes the branch. The task-graph controller saves the exploration brief at the shared path
  outside the repository instead of committing it.

### Issue sessions

- `issue-sets.md` launches each group's implementer only as its own session: a thread, or a
  delegated task that starts a session. It is a controller for its issues, not a role. Where the
  launch tool takes a model, it is the `implementer` role's model at high effort; a launch prompt
  for a hand-started thread names that model for the maintainer.
- With no tool that starts a session, the orchestrator offers the maintainer one launch prompt per
  group, or works the groups one after another in its own session, each as an ordinary
  `executing-plans` run.
- The launch-gate hook denies every issue hand-out through a subagent tool (`Agent`, `Task`,
  OpenCode `task`, Codex `spawn_agent`), whatever role or model it names and whether or not the
  prompt already names `executing-plans`. The reason names the session launch and decision 10's
  fallback. This deny takes precedence over the role check. Thread and delegated-task launches
  (`delegate_task`, `t3_thread_launch`, `create_threads`) keep getting the skill line.
- What counts as an issue hand-out stays as the hook defines it today (an issue reference plus an
  implement verb; not a review, a read-only agent or a plan-task brief), plus one more exemption:
  a prompt built from `executing-plans`' implementer prompt template, which is how task-graph
  ticket implementers are dispatched (assumption; see Further Notes).
- The OpenCode adapter turns a launch-gate deny into a thrown error, as it already does for the
  review gate. The Codex adapter passes the deny through.

### Reviewer prompt

- The reviewer prompt's global constraint reads another revision with `git show <sha>:<path>`
  and no longer mentions `git worktree add`.

### README

- The workflow tables say an issue group's implementer is a session (thread or delegated task).
- The hooks section describes the subagent deny and its reason; the sentence that a denied hand-out
  gets the skill line on retry goes.
- The OpenCode roles section's collision paragraph is replaced by one sentence pointing to the
  Roles table's Access column; the Claude Code section says which tools each role lacks.

## Testing Decisions

A good test here drives the artifact from outside: the validator as a CLI on a fixture tree, a
hook as a process fed one JSON event, and a skill as an OpenCode 2.2.2 session following it.
These are the seams, all existing ones, as the approved design fixes them (decisions 7 and 11
and the hooks call):

- **Validator CLI** (`validate-skills.py ROOT`), with fixture trees in the existing validator
  test module. Proves the Access comparison per harness, the missing-row and bad-cell failures,
  and that the real repo passes.
- **Hook processes** (`launch-gate.py`, `codex-dispatch.py` on stdin) and the OpenCode adapter
  under `node --test`, in the existing hook test modules. Proves the subagent deny for every
  subagent tool, the exemptions, and unchanged thread launches.
- **OpenCode 2.2.2 sessions** for the skill text, on scratch copies of the six roles with rules
  unchanged and every model swapped to `opencode/deepseek-v4.1-flash-free`. RED on the skills at
  `d854481`: the researcher cannot commit its note, and an issue-implementer subagent cannot start
  a reviewer. GREEN on the changed skills: the note lands on its branch with the checked claim's
  result recorded, and the issue's work gets a reviewer dispatched from a session, never from a
  subagent. GREEN passes when both of two runs per scenario reach the outcome.
- **Audit**: the grep of every role request in `skills/` that found the conflicts in the Problem
  Statement is re-run after the change and finds none.

Prior art: `scripts/tests/test_validate_skills.py` (fixture trees, `run(root)`),
`hooks/tests/test_launch_gate.py` (`gate`, `denied`, `edited`), `hooks/tests/test_codex_dispatch.py`,
`hooks/tests/test_opencode.mjs`, and the RED/GREEN campaign format in
`skills/writing-for-agents/references/testing-skills.md`.

## Out of Scope

- Flight-physics' `orchestrator` and `researcher-deep`; how a flight-physics session runs
  `executing-plans` is a follow-up in that repository.
- Any change to role models, step limits or the OpenCode frontmatter copied from flight-physics,
  and any file in the flight-physics repository.
- A generator that renders the role files for all harnesses.
- The "call the Skill tool with ..." lines inside skills.
- Pushing the branch or opening a PR; the maintainer decides.

## Further Notes

- **Assumption (task-graph ticket briefs).** Mode 3 dispatches a ticket implementer as a role
  subagent with the implementer prompt template. Its prompt names a ticket and says "implement",
  so the new deny would block mode 3. The spec exempts prompts carrying the template's fixed line
  `Read your task brief first:`. This is the smallest reading of decision 9 that keeps mode 3
  working; the maintainer confirms or corrects it at plan approval.
- **Assumption (Claude Code role frontmatter).** "Do not change the role frontmatter" is read as
  the OpenCode frontmatter copied from flight-physics. Decision 6 changes Claude Code
  `disallowedTools`, and decision 9 changes the `implementer` description in `agents/` and
  `codex/agents/`; the maintainer confirms at plan approval.
- Wording within each file, the validator's error messages and the scenario prompts were left to
  the builder by the design; the plan pins what a test depends on.
- Come back to the maintainer if a skill cannot work within a role's rules without loosening
  them, a harness cannot express a limit and the gap changes what a skill may ask, the RED run does
  not fail as expected, the free model cannot complete the GREEN runs for a reason other than the
  rules, or an OpenCode file does not match the Access column.
