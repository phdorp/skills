# Role Limits: Skills That Respect Each Role's Access Rules

## Intent and why

The collection dispatches subagents by role (`implementer`, `implementer-light`,
`implementer-hard`, `reviewer`, `reviewer-final`, `researcher`). Since PR #23 the OpenCode role
files carry the flight-physics project's frontmatter verbatim, including access rules, and
OpenCode 2.2.2 enforces them (`opencode debug agents` shows every rule applied):

| Role | Edits | Starts subagents | Shell |
|---|---|---|---|
| `implementer`, `implementer-light`, `implementer-hard` | yes | no | any |
| `reviewer`, `reviewer-final` | no | no | `git status/log/diff/show` only; no `>`, `--output`, `--ext-diff` |
| `researcher` | no | no | `git status/log/diff/show`, `ls`, `grep`, `rg`, `cat` only; no `>`, `--output`, `--ext-diff`, `--pre`; web fetch and search allowed |

Some skills ask a role for more than its rules allow, so under OpenCode 2 they fail:

- The `research` skill has the researcher run checks, write a note, and commit it on a
  `research/<topic>` branch in its own worktree. `wayfinder` (SKILL.md, "Fire the research
  subagents") has it also push that branch. The task-graph exploration subagent
  (`executing-plans/references/task-graph.md`, step 3) "must be able to write files".
- `executing-plans/references/issue-sets.md` launches each issue group's implementer as "a
  thread, a delegated task or a subagent" in the `implementer` role. That implementer runs
  `executing-plans` end to end and starts task and review subagents, which a role subagent may
  not do.
- `code-review/references/reviewer-prompt.md` tells a reviewer to check out another revision
  with `git worktree add`, which the reviewer shell denies.

The maintainer decided: **a role's access rules outrank a skill's procedure.** Roles are
endpoints. What a role may not do moves to the agent that dispatched it. Nothing changes for
the person running the workflow except that research notes and issue work keep working under
OpenCode 2, and every harness enforces the same limits.

Why now: the rules arrived with PR #23 and flight-physics will pull them back through its
`skills-src` submodule. Without this change, research notes are lost and issue implementers
dispatched as subagents review their own work at best.

## Goals

- Every skill asks each role only for what the role's rules allow.
- Under OpenCode 2.2.2 with the shared roles, a `research` run ends with the note committed on a
  `research/<topic>` branch, and an issue group's work gets fresh task and branch reviews.
- Each role's access is stated once, in `executing-plans`' Roles table, and the validator fails
  when a harness's role file disagrees with it.
- Claude Code, OpenCode and Codex roles carry the same limits wherever the harness can express
  them.

## Non-goals

- Flight-physics' `orchestrator` (its `default_agent`, which cannot edit and whose shell is
  read-only) is out of scope. How a flight-physics session runs `executing-plans` is a separate
  follow-up in that repository. Until it lands, issue threads there need an agent that can
  write.
- `researcher-deep` stays project-specific to flight-physics.
- No change to role models, step limits or the OpenCode frontmatter copied from flight-physics.
- No generator for the role files (single source rendering all harnesses). Considered and
  deferred; see Approaches.
- The ~19 "call the Skill tool with ..." lines inside skills stay as they are.

## Anti-goals

- Loosening a role's rules so a skill keeps working. The rules win.
- A role that delegates. No role, new or existing, may start subagents.
- Research findings that live only in a session's context: the note must still be committed.
- Repeating the access table in each skill. Skills point to the Roles table.

## Constraints

- OpenCode 2.2.2 (`/root/.t3/tools/opencode-v2/2.2.2/linux-x86_64/opencode`; the `opencode` on
  PATH is 1.19.5, which applies none of the rules). Inspect a role with
  `opencode debug agents --standalone`.
- OpenCode permission rules: an ordered `permissions:` list of `{action, resource, effect}`,
  last match wins. Actions in use: `edit`, `subagent`, `shell`, `webfetch`, `websearch`.
- Claude Code role agents (`agents/*.md`) restrict tools with `disallowedTools`. Claude Code
  subagents already cannot start subagents of their own. The subagent tool is `Agent`.
- Codex role agents (`codex/agents/*.toml`): the Codex binary knows `sandbox_mode`,
  `disabled_tools` and `enabled_tools`; whether an agent file applies them is unverified.
- `scripts/validate-skills.py` already keeps the role names of all three harness directories
  in sync and requires OpenCode reviewers to deny `edit`. CI runs it
  (`.github/workflows/checks.yml`).
- The launch-gate hooks (`hooks/launch-gate.py`, `hooks/codex-dispatch.py`,
  `hooks/opencode.js`) add the `executing-plans` line to issue hand-outs made through `Agent`,
  `Task`, OpenCode `task`, Codex `spawn_agent`, and MCP `delegate_task`/`t3_thread_launch`/
  `create_threads`.
- AGENTS.md: keep each meaning in one place; mechanical rules belong in checks; discipline
  changes need a RED run without the change and a GREEN run with it.
- Test model: `opencode/deepseek-v4.1-flash-free` (smoke-tested under 2.2.2). The `opencode-go`
  credential on this machine is invalid.

## Approaches

- **Change each skill in place (chosen).** `research` owns the hand-back procedure for research
  notes; `wayfinder` and `task-graph.md` point to it; `issue-sets.md` owns the session-only
  launch; the reviewer prompt uses `git show`. Each change sits where an agent already looks,
  and each meaning stays in one place.
- **A shared hand-back reference** (`executing-plans/references/role-limits.md`) that the skills
  point to. Not chosen: one more file and hop for a pattern only the researcher needs today;
  review's hand-back is already written in its own skills.
- **Generate the role files from one source.** Not chosen now: a worthwhile refactor of its own,
  but storing the flight-physics frontmatter verbatim makes the access column partly redundant.
  Better done after this change shows what the files need.

## Decisions

The maintainer's decisions:

1. **Rules outrank skills.** When a role's access rules and a skill's procedure disagree, the
   skill changes.
2. **Scope** is the six shared roles; flight-physics' orchestrator is a follow-up there.
3. **Research notes:** the researcher returns a cited brief; the dispatcher writes the note and
   commits it on the `research/<topic>` branch (and pushes it for wayfinder). The task-graph
   exploration subagent works the same way: it returns a brief, and the controller saves it at
   the shared path.
4. **Unchecked claims:** the researcher lists every claim it could not check, with the exact
   command that would check it; the dispatcher runs those commands before writing the note and
   records each result next to its claim.
5. **One place for access:** the Roles table in `executing-plans/SKILL.md` gains an Access
   column (edits, starts subagents, shell). Skills consult it before asking a role for anything.
6. **Same limits everywhere:** Claude Code and Codex roles get the limits the harness can
   express. For Claude Code: implementers and reviewers lose `Agent`; the researcher loses
   `Edit`, `Write`, `NotebookEdit` and `Agent`; reviewers keep losing `Edit`, `Write`,
   `NotebookEdit`.
7. **Mechanical check:** the validator compares each harness's role files with the Access
   column (for example "starts subagents: no" requires an OpenCode `subagent` deny and a Claude
   Code `Agent` in `disallowedTools`).
8. **Reviewer revisions:** `code-review`'s reviewer prompt reads another revision with
   `git show <sha>:<path>` instead of `git worktree add`.
9. **Issue implementers run as sessions:** `issue-sets.md` launches an issue group's
   implementer only as its own session (a thread, or a delegated task that starts a session),
   never as a role subagent. It is a controller for its issues, not a role, so the Roles table
   drops "issue implementers" from `implementer`; its model is set where it is launched.
10. **No way to start a session:** when the harness offers only subagents, the orchestrator
    offers the maintainer a ready launch prompt per group to start the thread by hand;
    otherwise it works the groups one after another in its own session, each as an ordinary
    `executing-plans` run.
11. **Testing:** RED and GREEN runs on OpenCode 2.2.2 with scratch copies of the shared roles,
    rules unchanged, every model swapped to `opencode/deepseek-v4.1-flash-free`. RED shows the
    researcher unable to commit and an issue-implementer subagent unable to start reviewers.

Calls of mine, each open to correction:

- **The dispatch hooks enforce decision 9.** Every issue hand-out through a subagent tool
  (`Agent`, `Task`, OpenCode `task`, Codex `spawn_agent`) is denied, whatever role or model it
  names, because decision 9 rules out subagents, not just role subagents. The deny reason
  carries decision 10's fallback: offer the maintainer a launch prompt per group, or work the
  groups one after another in this session. Thread and delegated-task launches
  (`delegate_task`, `t3_thread_launch`, `create_threads`) keep getting the skill line. Reason:
  a mechanical rule belongs in a check, and the hooks already recognise issue hand-outs.
- **Where the research dispatcher commits.** The dispatcher creates the `research/<topic>`
  worktree with `using-git-worktrees`, as the researcher did before, so its own checkout and
  any work in flight stay untouched; wayfinder's dispatcher pushes from there. A dispatcher is
  always a session, never a role, because no role starts subagents.
- **Validator depth.** The validator compares edits and starts-subagents mechanically:
  OpenCode `edit`/`subagent` rules and Claude Code `disallowedTools`. The shell column is prose
  ("any", "git read commands", "read commands and web"), checked against nothing, because Claude
  Code cannot express shell limits and the exact allowlists are flight-physics' detail. The
  Access column therefore uses a fixed yes/no vocabulary for edits and subagents.
- **The OpenCode files already match the table above.** It is derived from their rules, so the
  verbatim frontmatter needs no edit. If the builder finds a mismatch, come back: the files may
  not be changed to fit.
- **Issue session model.** Where the launch tool takes a model, the orchestrator launches the
  session on the `implementer` role's model at high effort, as the Roles table prescribed for
  issue implementers until now; a launch prompt for a hand-started thread names that model for
  the maintainer. Reason: it keeps the cost decisions of the role-agents design.
- **Audit scope.** Goal 1 covers every skill. A grep of every role request found only the
  conflicts listed in Intent (reviewers already work from a packaged diff and are told not to
  re-run tests), so the builder fixes those and re-checks with the same audit; a new conflict
  that needs a decision beyond this document goes back to the maintainer.
- **GREEN passes** when both of two runs per scenario reach the outcome, the repo's eval
  convention of two runs per arm. A failure from the free model's git mechanics rather than the
  rules goes back to the maintainer.
- **The research brief has a fixed shape** the dispatcher can save without rewriting: the cited
  findings, the unchecked claims with their commands, and the suggested note path. Reason: the
  dispatcher should copy, not re-research.
- **Wayfinder and the task-graph exploration step point to `research`'s procedure** rather than
  restating it. Reason: one place per meaning.
- **README** updates the workflow tables' "thread, task or subagent" wording and the OpenCode
  roles section's collision paragraph, which this change resolves.

## What is left to the builder

- Wording and placement within each changed file, the exact Access column vocabulary, and the
  validator's error messages.
- How the validator reads Claude Code `disallowedTools` and OpenCode `permissions` for the
  comparison, within the existing PyYAML-optional pattern.
- Verifying whether a Codex agent file applies `sandbox_mode`/`disabled_tools`: if it does, use
  it; if not, Codex keeps the limits as `developer_instructions` text and the validator skips
  Codex for access.
- The RED/GREEN scenario prompts and fixtures, kept small enough to run on the free model.

Come back to the maintainer if: a skill cannot work within a role's rules without loosening
them; a harness cannot express a limit and the gap changes what a skill may ask; the RED run
does not fail as expected; or the free model cannot complete the GREEN runs.
