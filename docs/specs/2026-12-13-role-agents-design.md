# Role Agents: a Model per Role for Claude Code

Agreed 2026-12-13. Base: `origin/main` at `ce4fd22`, branch `feat/role-agents`.

## Intent and why

The maintainer works on a Claude Pro plan and runs out of the rolling 5-hour usage window, not the
weekly cap. Most wayfinder planning sessions and most implementation sessions in modelica-tools do
not fit into one window today.

The usage goes to Opus. In the 17 local Claude Code transcripts of modelica-tools (2026-11-13 to
2026-12-13), 320 main-session replies and 190 subagent replies ran on Opus 5.5; Haiku and Sonnet
together produced 17 replies, all in the main session. Every one of the 6 dispatches in those
sessions (research, review, a wayfinder thread) omitted the model, so each inherited the session's
Opus at high effort. `executing-plans` already has a provider-neutral tier table ("cheapest
sufficient tier", "turn count beats token price") and its prompt templates demand a model, but no
skill names a concrete one, and `code-review`, `research`, `finishing-a-development-branch`,
`design-dialogue` and `dispatching-parallel-agents` say nothing about the model at all.

This change fixes each subagent role to a model and effort chosen for price against capability,
so future sessions spend the window where judgement pays and nowhere else. If nothing is built,
every subagent keeps inheriting the orchestrator's Opus.

The maintainer built the same idea for OpenCode in flight-physics (`chore/opencode-agent-models`:
an orchestrator plus `implementer`/`-hard`, `reviewer`/`-precise`, `researcher`/`-deep` agents with
pinned models). This is the Claude Code counterpart, built into the shared skills collection.

## Goals

- Every subagent the skills dispatch in Claude Code runs on its role's model and effort, not on the
  inherited session model. Observable: in a session transcript, each dispatch names a role agent
  (or a model), and the subagent's replies carry the role's model id.
- A Claude Code `Agent` call that names neither a role agent nor a model is denied with a reason
  that lists the roles, so the omission cannot recur silently.
- The README tells a maintainer which model to start the orchestrating session on, per kind of
  work, and why each role has its model.
- The skills stay provider-agnostic: no skill text names a Claude model, Claude Code agent file, or
  any other provider's product.

## Non-goals

- OpenCode. `opencode.example.jsonc`, `hooks/opencode.js` and OpenCode agent definitions are
  untouched; the new hook rule must not fire for OpenCode's `task` tool.
- Enforcing models on T3 `delegate_task`, `t3_thread_launch` or `create_threads`. Their options
  format belongs to T3.
- Choosing the orchestrator's model mechanically. T3 starts each thread with `--model`, so no
  repo file can set it; the README advises instead.
- Fable 5.2. Its capability and price could not be verified; no role uses it.
- The modelica-tools side (submodule bump, `.claude/agents` link, hook registration in
  `.claude/settings.json`). It is a follow-up PR in that repo, after this branch merges.

## Anti-goals

- Skills that work only in Claude Code. A skill that says "dispatch the reviewer role" must still
  read correctly in a harness without role agents.
- A second copy of the role-to-model mapping inside skill text that can drift from the agent files.
- Cheaper models on judgement work that then cost more turns than they save: the final
  whole-branch review and the fix-loop escalation stay on Opus.
- A hook that blocks legitimate read-only or fork dispatches, or OpenCode sessions.

## Constraints

- Repo rules in `AGENTS.md`: each meaning lives in one place; descriptions say when to use a
  skill; a mechanical rule belongs in a hook; a change is earned by an observed failure and tested
  red-then-green with `writing-for-agents`; `python3 scripts/validate-skills.py` passes before
  every commit; update `README.md` when a skill's location or description changes.
- Claude Code subagent frontmatter supports `model` (alias `sonnet`, `opus`, `haiku`, a full id,
  or `inherit`), `effort`, `tools` and `disallowedTools`. Agents loaded from a plugin ignore
  `hooks`, `mcpServers` and `permissionMode`
  ([docs](https://code.claude.com/docs/en/sub-agents)). Whether `effort` is honoured for plugin
  agents is not stated in the docs; the builder verifies it (see below).
- Plugin agents are namespaced: an agent `reviewer` in plugin `phdorp-skills` (the `name` in
  `plugin.json`) is addressed as `phdorp-skills:reviewer`. Agents reached through a project's
  `.claude/agents` link are addressed by their bare name.
- The env var `CLAUDE_CODE_SUBAGENT_MODEL`, if set, overrides every agent's model. The README says
  not to set it alongside the role agents.
- `hooks/launch-gate.py` already handles `Agent|Task|mcp__*__(delegate_task|t3_thread_launch|create_threads)`
  and only edits prompts (`updatedInput`). `hooks/opencode.js` maps OpenCode's `task` tool to the
  Claude Code name `Task` before calling it. Its `READ_ONLY_AGENTS` set is
  `Explore, Plan, claude-code-guide, web-fetch, explore`.
- Price ratio per token (December 2026): Opus 5.5 is about twice Sonnet 5.5; Sonnet 5.5 is about
  20 times Haiku 5.5. Sonnet 5.5 is within a few benchmark points of Opus 5.5 on most tasks. Exact
  Pro-plan weighting per model is not published; `/usage` is the ground truth.

## Approaches

**A. Role agents plus skills that name roles (picked).** Six Claude Code agent definitions in the
repo's top-level `agents/` fix model and effort per role. Skills dispatch by role name. A
`launch-gate` rule denies an `Agent` call with neither model nor role. As a plugin, Claude Code
discovers `agents/` itself; a project using the submodule install links `.claude/agents` to it.
Trade-off: six skills, one hook and the README change, and role names must agree across the hook,
the skills and both install modes.

**B. One environment variable.** `CLAUDE_CODE_SUBAGENT_MODEL=sonnet` in user settings, no skill
change. Trade-off: one line, but it overrides every agent's own model: no Opus final review, no
Haiku for mechanical work, no per-role effort; and it would block A later. Rejected because it only
flattens the subagent spend.

Ruled out: writing Claude model names into the skills' tier table (breaks provider neutrality),
and generating agent files from one role table with a script (pays off only with a second harness,
and OpenCode is out of scope).

The maintainer picked A because the window goes to subagents inheriting Opus and to an Opus
orchestrator after the plan exists; A fixes the first with real role differences and the README
covers the second.

## Decisions

### The maintainer's

1. **Roles, models and effort:**

   | Role | Model | Effort | Used for |
   |---|---|---|---|
   | `implementer` | `sonnet` | medium | default implementer; issue implementers |
   | `implementer-light` | `haiku` | medium | transcription tasks (plan holds the full code); the merger |
   | `implementer-hard` | `opus` | high | fix-loop escalation, "at least one tier above" |
   | `reviewer` | `sonnet` | high | task reviews and scoped re-reviews |
   | `reviewer-final` | `opus` | high | the whole-branch review |
   | `researcher` | `sonnet` | medium | the `research` background agent |

   Repo lookups keep using the harness's built-in read-only explorer.
2. **Issue implementers** (`executing-plans/references/issue-sets.md` launches) move from "most
   capable available" to the standard tier, `implementer`: a `ready-for-agent` issue already has a
   clear brief.
3. **The choices live in the skills repo.** The agent files are the only place a model and effort
   are written down.
4. **Skills are provider-agnostic.** They name roles, keep the existing tier words, and never name
   a model or a provider's file. A dispatch that does not go through a role-agent tool (a delegated
   task, a new thread, another harness) uses "the role's agent definition where the harness has
   one, otherwise its tier". `spec-and-plan` gets no recommendation to switch models or threads.
5. **Model aliases, not version ids**, so the roles move to each family's newest model without
   edits. The README records the reasoning and its date.
6. **Reviewer roles are read-only**: `disallowedTools: Edit, Write` (and `NotebookEdit`). Other
   roles are unrestricted: the researcher commits its note, implementers and the merger edit.
7. **Enforcement in `launch-gate`**: deny a Claude Code `Agent` call that names neither a `model`
   nor a role agent, with a reason listing the roles. Read-only built-in agents and forks pass.
8. **Orchestrator advice goes in the README**, phrased project-agnostically: start on Opus while no
   plan exists and the spec is diffuse (design-dialogue, wayfinder, spec-and-plan); run a laid-out
   plan with a Sonnet orchestrator.
9. **Proof**: red-then-green on at least one dispatch site, and unit tests for the hook rule in
   `hooks/tests/`.
10. **OpenCode is out of scope.**

### Mine, with reasons

- **Location `agents/` at the repo root.** It is where Claude Code discovers a plugin's agents, and
  a project link (`.claude/agents -> skills-src/agents`) works the same way `.claude/skills` does.
- **The hook rule matches only the tool name `Agent`**, not `Task`. `opencode.js` maps OpenCode's
  `task` to `Task`, and OpenCode is out of scope; current Claude Code names its tool `Agent`.
- **A role agent is recognised by bare name or by any `<plugin>:<role>` prefix**, so both install
  modes pass without hard-coding the plugin name in the hook.
- **Exempt from the rule**: `subagent_type` in `READ_ONLY_AGENTS` (these built-ins carry their own
  model defaults or are cheap lookups) and `fork` (a fork always runs on the parent's model by
  design and is only started on the user's request). An explicit `model` on any call passes, so a
  maintainer can still override.
- **The rule denies; it does not inject a model.** The dispatcher picks the role; the hook only
  refuses to let the choice be skipped. Deny output uses the PreToolUse `permissionDecision:
  "deny"` with a `permissionDecisionReason`. A call that both hands out an issue and lacks a role
  is denied (the deny wins; the dispatcher retries with a role, and the existing launch-line edit
  applies on the retry).
- **Agent bodies are short**: one paragraph saying the dispatch prompt carries the task and
  procedure, and the role's one standing rule (reviewers: report, never edit; implementers: stay
  in scope, never dispatch subagents). The skills' prompt templates stay the source of procedure.
- **Dispatch sites mapped to roles**:
  - `executing-plans`: `implementer-prompt.md` → `implementer` or `implementer-light` per the tier
    table; `task-reviewer-prompt.md` and `re-review-prompt.md` → `reviewer`; `merger-prompt.md` →
    `implementer-light`; the final review in `references/inline.md`, `references/subagent.md` and
    `references/final-review.md` → `reviewer-final`; fix-loop escalation in
    `references/fix-loop.md` → `implementer-hard`; issue implementers in
    `references/issue-sets.md` → `implementer`. The "Model Selection" section becomes a role table
    that keeps its tier words and its "turn count beats token price" reasoning.
  - `code-review` subagents dispatched for `finishing-a-development-branch` → `reviewer-final` for a
    whole-branch review, `reviewer` otherwise.
  - `research` background agent → `researcher`.
  - `design-dialogue` builder check (`references/builder-check-prompt.md`) → `reviewer`; its
    explorer stays the built-in read-only explorer.
  - `dispatching-parallel-agents` examples → `implementer`.
  - `handoff` mode 2 is out: it seeds a continuation session, an orchestrator, not a role.
- **README sections**: a "Models per role (Claude Code)" section with the table above, the price
  and benchmark reasoning dated 2026-12-13, the orchestrator advice, the install note for
  `.claude/agents`, and the warning about `CLAUDE_CODE_SUBAGENT_MODEL`.
- **The baseline for red-then-green** is the transcript evidence above (6 of 6 dispatches
  inherited the model). The scenario: an agent following `executing-plans` subagent mode dispatches
  a task review; red on `ce4fd22` (no role, model inherited), green on the branch (dispatch names
  `reviewer`).

### Settled after the builder check (mine)

- **How skill text names a role without naming a provider.** The dispatch templates replace
  `Subagent (general-purpose):` and the `model:` line with a `role:` line (`role: reviewer`). One
  rule, stated once in `executing-plans`' role section (today's "Model Selection") and linked from
  every other dispatching skill: "Dispatch a role as the agent type of that name the harness lists,
  with whatever prefix it shows; where none is listed, a general-purpose agent on the role's tier."
  The role section keeps a tier column (cheapest / standard / most capable), so a harness without
  role agents still has the old guidance. Claude Code lists plugin agents with their prefix in its
  agent-type list, so the dispatcher copies the listed name; the skills never spell a prefix.
- **How the hook knows the roles.** It reads the role names from the `agents/*.md` files next to
  its own script (`<hook dir>/../agents`), so the agent files stay the single source and plugin and
  submodule installs resolve the same way. A `subagent_type` passes when its last `:`-separated
  segment is one of those names.
- **When the role agents are not installed** (hook registered, no `.claude/agents` link), the deny
  reason reads "name one of the role agents (<list>) or pass `model`", so a dispatcher can always
  proceed. The hook does not probe the session's installed agents.
- **Plugin manifest.** The root `plugin.json` targets the agent-plugins.org schema; there is no
  `.claude-plugin/plugin.json`. Claude Code discovers `agents/` by convention either way and may
  derive the namespace from the directory name, which is why the hook accepts any prefix and the
  skills copy the listed name. Adding a Claude Code manifest is not part of this change.
- **Review scaling stays.** Task reviews and scoped re-reviews go to `reviewer`; the dispatcher may
  send a high-risk task review to `reviewer-final`, as the current "scale to the diff's size,
  complexity, and risk" allows. The whole-branch review is always `reviewer-final`.
- **Read-only reviewers are safe.** No reviewer template writes a file: the controller runs
  `scripts/review-package` and passes its path; reviewers read the brief, report and package, and
  `code-review/references/reviewer-prompt.md` already makes the review read-only (another revision
  goes in a temporary worktree via `git`, which `disallowedTools` does not block).
- **Tool name.** The rule matches `Agent` only. Current Claude Code dispatches through `Agent` (the
  maintainer's transcripts show only `Agent`); `Task` stays in the existing matcher for the
  launch-line edit and for OpenCode's shim, untouched.
- **Red-then-green evidence** is a recorded manual run, summarised in the PR body with the
  dispatch's `subagent_type` and the subagent's model id from each transcript. It is not committed;
  `evals/` has no dispatch harness today.

## What is left to the builder

- Exact wording of the skill edits and agent bodies, within the repo's writing rules.
- Which dispatch site the red-then-green run uses, as long as the red and green transcripts show
  the dispatch's `subagent_type` and the subagent's model.
- Verifying that `effort` in agent frontmatter takes effect for plugin agents and for linked
  project agents. If it does not for one mode, keep the field and note the gap in the README.
- Whether reviewer roles also need `tools` narrowed beyond `disallowedTools`, provided no reviewer
  template needs to write a file (none does today).

Come back to the maintainer if: a role needs a different model or effort than decided; a skill
cannot name a role without naming a provider; the hook rule would block a dispatch the skills
themselves make; or the change starts to touch OpenCode or T3 tool formats.
