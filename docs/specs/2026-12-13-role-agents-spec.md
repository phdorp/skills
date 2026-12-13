# Role Agents Spec

Status: ready-for-agent
Source: [2026-12-13-role-agents-design.md](2026-12-13-role-agents-design.md) (approved 2026-12-13)
Base: `origin/main` at `ce4fd22`, branch `feat/role-agents`.

## Problem Statement

A maintainer on a Claude Pro plan runs out of the rolling 5-hour usage window before a wayfinder
planning session or an implementation session finishes. The window goes to the most expensive
model: every subagent the skills dispatch inherits the orchestrating session's model, usually Opus
at high effort, whether it transcribes a fully written task, reviews a ten-line diff, or reads
docs. In the maintainer's modelica-tools transcripts, all 6 dispatches omitted a model and 190
subagent replies ran on Opus 5.5.

The skills already say "cheapest sufficient tier" in `executing-plans`, but that is prose the
dispatcher has to translate into a model on every call, and it forgets. The other dispatching
skills (`code-review`, `finishing-a-development-branch`, `research`, `design-dialogue`,
`dispatching-parallel-agents`) give no guidance at all. Nothing tells the maintainer which model to
start the orchestrating session on.

## Solution

The collection defines six **role agents**, each with a fixed model and effort, and the skills
dispatch by role instead of choosing a model:

| Role | Model | Effort | Tier | Used for |
|---|---|---|---|---|
| `implementer` | `sonnet` | medium | standard | default implementer; issue implementers |
| `implementer-light` | `haiku` | medium | cheapest | transcription tasks; the merger |
| `implementer-hard` | `opus` | high | most capable | fix-loop escalation |
| `reviewer` | `sonnet` | high | standard | task reviews, scoped re-reviews, the design builder check |
| `reviewer-final` | `opus` | high | most capable | the whole-branch review; optionally a high-risk task review |
| `researcher` | `sonnet` | medium | standard | the `research` background agent |

In Claude Code a dispatch names the role agent and gets its model and effort without further
thought. In any other harness the skill text still reads correctly: the role falls back to its
tier. A Claude Code `Agent` call that names neither a role agent nor a model is denied, with a
reason that lists the roles, so an orchestrator cannot silently hand Opus to a subagent again. The
README tells the maintainer which model to start the orchestrator on and why each role has its
model.

## User Stories

1. As a maintainer on a Pro plan, I want transcription tasks implemented on the cheapest model, so that mechanical work does not spend my 5-hour window.
2. As a maintainer, I want most implementation and task reviews on a mid-tier model, so that the bulk of a session costs about half of what it costs on Opus.
3. As a maintainer, I want the whole-branch review and fix-loop escalation to stay on the most capable model, so that saving usage does not ship the mistakes cheaper models miss.
4. As an orchestrating agent following `executing-plans`, I want each prompt template to name its role, so that I dispatch the right agent without translating tiers into models.
5. As an orchestrating agent in Claude Code with the collection installed as a plugin, I want to dispatch a role by the name the agent-type list shows (for example with a plugin prefix), so that the call resolves to the role agent.
6. As an orchestrating agent in a project that links the role agents into `.claude/agents`, I want to dispatch a role by its bare name, so that the call resolves the same way.
7. As an orchestrating agent in a harness without role agents, I want the role to fall back to its tier, so that the skills still guide my model choice.
8. As an orchestrating agent that forgets the role, I want the call denied with a reason listing the roles and the option to pass a model, so that I can retry correctly at once.
9. As an orchestrating agent in a project where the hook runs but the role agents are not installed, I want the deny reason to allow an explicit model, so that I am never stuck.
10. As an orchestrating agent, I want read-only built-in explorers, planners, the docs guide, web fetches and forks to pass the hook unchanged, so that cheap lookups and user-requested forks keep working.
11. As an orchestrating agent, I want an explicit `model` on any call to pass, so that a maintainer's deliberate override still works.
12. As an orchestrating agent launching T3 threads or delegated tasks, I want those launches untouched by the new rule, so that tool formats owned by T3 are not second-guessed.
13. As an OpenCode user of the collection, I want the new rule never to fire on OpenCode's `task` tool, so that OpenCode sessions behave as before.
14. As an orchestrator that hands out an issue without naming a role, I want the deny to take precedence over the launch-line edit, so that the retry carries both the role and the launch line.
15. As a reviewer role, I want edits and writes blocked, so that a review can never change the code it judges.
16. As a researcher role, I want edits and commits allowed, so that the research note still lands on its own branch.
17. As a skill maintainer, I want the role-to-model mapping to live only in the agent files, so that changing a role's model is a one-file edit.
18. As a skill maintainer, I want the validator to fail when a skill names a model, so that the skills stay provider-agnostic without relying on review.
19. As a skill maintainer, I want the validator to fail when a skill names a role that has no agent file, or an agent file is malformed, so that skills and agents cannot drift apart.
20. As a skill maintainer, I want the hook to read the role names from the agent files, so that adding a role needs no hook edit.
21. As a maintainer starting a session, I want the README to say: start on Opus while no plan exists and the spec is diffuse, run a laid-out plan with a Sonnet orchestrator, so that I pick the orchestrator's model per kind of work.
22. As a maintainer, I want the README to record why each role has its model, with the date, so that I can revisit the choice when models or prices change.
23. As a maintainer, I want the README to warn that `CLAUDE_CODE_SUBAGENT_MODEL` overrides every role, so that I do not silently undo the roles.
24. As a maintainer installing the collection as a submodule, I want the README to say how to link the role agents, so that the roles reach my project.
25. As a reviewer of this change, I want a red-then-green run on a real dispatch, so that I know the roles change which model runs, not just the text.

## Implementation Decisions

### Role agents

- Six Claude Code agent definitions live in a new top-level `agents/` directory, one file per role,
  named `<role>.md`. Frontmatter: `name` (equal to the file stem), `description` (when the role is
  used), `model` (an alias: `haiku`, `sonnet` or `opus`), `effort` (`medium` or `high`, per the
  table). The two reviewer roles add `disallowedTools` covering `Edit`, `Write` and `NotebookEdit`.
  No other tool restrictions.
- Each body is one short paragraph: the dispatch prompt carries the task and the procedure; plus
  the role's standing rule (reviewers report and never edit; implementers stay inside the scope
  and contracts the dispatch prompt sets; the researcher follows the research brief it is given).
  Implementer bodies do not forbid subagents themselves: the plan-task template already carries
  that contract, and an issue implementer launched in this role plans and dispatches reviews.
  Procedure stays in the skills' prompt templates.
- The agent files are the only place a model or effort is written down.

### Skills name roles

- `executing-plans`' "Model Selection" section becomes a **Roles** section. It holds a table of
  role, tier (cheapest / standard / most capable) and use, keeps the "turn count beats token price"
  reasoning and the "omitted role inherits the session's model" warning, and states the dispatch
  rule once: *dispatch a role as the agent type of that name the harness lists, with whatever
  prefix it shows; where none is listed, a general-purpose agent on the role's tier.* It names no
  model and no provider.
- Changes to that section's content: issue implementers move from "most capable available" to
  `implementer` (standard), at high effort where the launch takes an effort setting, since each
  one plans, reviews and finishes its issue; transcription and mechanical tasks use `implementer-light`; reviews
  scale by risk between `reviewer` and `reviewer-final`; the whole-branch review is always
  `reviewer-final`; fix-loop escalation is `implementer-hard`; the merger is `implementer-light`.
- Each dispatch template replaces its `Subagent (general-purpose):` header and `model:` line with a
  `role:` line naming one role (or, for the implementer template, the choice between
  `implementer` and `implementer-light` per the Roles section).
- Dispatch sites and their roles:
  - `executing-plans`: implementer template → `implementer` / `implementer-light`; task-reviewer
    and re-review templates → `reviewer`; merger template → `implementer-light`; final review in
    the inline, subagent and final-review references → `reviewer-final`; fix-loop escalation →
    `implementer-hard`; the task-graph whole-branch review → `reviewer-final` and its single fix
    wave → `implementer`; issue-set launches → `implementer`.
  - `code-review`: subagent reviewers → `reviewer-final` for a whole-branch review, `reviewer`
    otherwise. `finishing-a-development-branch` reaches these through `code-review`.
  - `research`: the background agent → `researcher`.
  - `design-dialogue`: the builder check → `reviewer`; its explorer stays the harness's built-in
    read-only explorer.
  - `dispatching-parallel-agents`: the examples → `implementer`.
  - `handoff` is unchanged: it starts a continuation session, not a role.
- Every skill outside `executing-plans` that dispatches by role links to the Roles section rather
  than restating the dispatch rule.
- `spec-and-plan` gets no recommendation about switching models or threads.

### Enforcement hook

- `launch-gate` gains a second responsibility next to the launch-line edit: deny a dispatch that
  names neither a role nor a model.
- The rule applies only when the tool name is `Agent`. `Task` (the name OpenCode's shim uses),
  `delegate_task`, `t3_thread_launch` and `create_threads` are not checked.
- A call passes when it has a non-empty `model`, or its `subagent_type` is a read-only built-in
  (the existing read-only set) or `fork`, or the last `:`-separated segment of its `subagent_type`
  is a role name.
- Role names are read at run time from the `*.md` files in the `agents/` directory that sits next to
  the hook's own directory (the repo root's `agents/`), by file stem. If that directory is missing
  or empty, the rule is skipped (nothing to enforce against).
- A denied call gets a PreToolUse `permissionDecision` of `deny` with a reason of the form: name one
  of the role agents (the sorted role list) as `subagent_type`, or pass `model`.
- When a call is both missing a role and handing out an issue, the deny is returned and the
  launch-line edit is not.
- `hooks.json` and `opencode.js` need no matcher change: `Agent` is already matched.

### Validator

`scripts/validate-skills.py` gains three checks, each reporting a file and reason:

- Every `agents/*.md` has frontmatter with `name` equal to its stem, a non-empty `description`,
  `model` in {`haiku`, `sonnet`, `opus`}, `effort` in {`low`, `medium`, `high`, `xhigh`, `max`};
  files whose stem starts with `reviewer` disallow `Edit` and `Write`.
- Every `role: <name>` line in `skills/**/*.md` names an existing agent file stem.
- No file in `skills/**` contains a model name: the words `haiku`, `sonnet`, `opus`, `fable`
  (case-insensitive, whole word) or a `claude-<family>-<n>` model id.

### README

A new "Models per role (Claude Code)" section, placed after the Hooks section, holds: the role
table with models and effort; the reasoning dated 2026-12-13 (Opus 5.5 about twice Sonnet 5.5 per
token, Sonnet about 20 times Haiku, Sonnet within a few benchmark points of Opus; the final review
and escalation stay on Opus because a missed defect costs more turns than it saves); aliases track
each family's newest model; the orchestrator advice (Opus while no plan exists and the spec is
diffuse — design-dialogue, wayfinder, spec-and-plan; Sonnet once a plan is laid out); how the roles
load (plugin: automatic; submodule: link `.claude/agents` to the collection's `agents/`); the
warning about `CLAUDE_CODE_SUBAGENT_MODEL`; and a note if `effort` turns out not to apply in one
install mode. The Hooks section gains one paragraph for the new deny rule. The Install section's
submodule instructions gain the `.claude/agents` link.

## Testing Decisions

- Good tests here observe what a harness sees: the hook's JSON output for a given event, the
  validator's exit code and messages for a given tree, and which agent type and model a real
  dispatch uses. They do not inspect internals.
- **Hook seam**: the existing subprocess harness in `hooks/tests/test_launch_gate.py` (run the real
  script on a JSON event). New cases: bare role, prefixed role, explicit model, each read-only
  built-in and `fork` pass; `Task`, `delegate_task` and `t3_thread_launch` without role pass;
  missing role and model is denied with every role from the real `agents/` in the reason; unknown
  `x:foo` is denied; an issue hand-out without role is denied (no `updatedInput`). Existing tests
  keep passing; existing `Agent` cases that hand out an issue get a role or model so they keep
  testing the launch line.
- **Validator seam**: new tests in `hooks/tests/`-style unittest for `scripts/validate-skills.py`,
  running it against temporary trees: a good tree passes; a bad agent file (name mismatch, unknown
  model, reviewer without `disallowedTools`), an unknown `role:` and a model name in a skill each
  fail with the file named. And the real repo passes.
- **Behaviour seam**: one manual red-then-green run in Claude Code on a scratch repo with a
  one-task plan, dispatching the task review through `executing-plans`. Red on `ce4fd22`: the
  reviewer inherits the session model. Green on the branch: the dispatch names `reviewer` and the
  subagent's replies carry a Sonnet model id. Summarised in the PR body, not committed.
- Prior art: `hooks/tests/test_launch_gate.py`, `hooks/tests/test_review_gate.py`.

## Out of Scope

- OpenCode configuration, `opencode.js` behaviour and OpenCode agent definitions.
- Enforcing models on T3 `delegate_task`, `t3_thread_launch` or `create_threads`.
- Setting the orchestrator's model mechanically (T3 passes `--model`).
- Fable models.
- A Claude Code `.claude-plugin/plugin.json` manifest.
- The modelica-tools follow-up PR: submodule bump, `.claude/agents` link, hook registration in its
  `.claude/settings.json` through `$CLAUDE_PROJECT_DIR`.

## Further Notes

- Claude Code facts this relies on: subagent frontmatter supports `model`, `effort`, `tools`,
  `disallowedTools`; plugin agents ignore `hooks`, `mcpServers`, `permissionMode`; plugin agents are
  namespaced by plugin; `CLAUDE_CODE_SUBAGENT_MODEL` overrides agent models
  ([docs](https://code.claude.com/docs/en/sub-agents)). Whether `effort` applies to plugin agents is
  unverified; the builder checks it during the behaviour run and records the result in the README.
- Evidence for the baseline failure is in the design doc's "Intent and why".
